#!/usr/bin/env python3
"""Evidencia reproducible de la reserva en MODO TEST (D-028), sin red ni cuentas.

Levanta tools/test_server en una carpeta temporal, recorre los flujos (éxito, tarjeta rechazada,
cancelación, pago duplicado, reembolso, URL falsificada, webhook con firma inválida y evento livemode)
y escribe docs/evidence/stripe-test/flujos.json. Solo correos de example.com; no se guardan correos.
Uso: python3 tools/reservations/evidence_test_mode.py
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/reservations"))
import stripe_ledger  # noqa: E402

spec = importlib.util.spec_from_file_location("server", ROOT / "tools/test_server/server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
OUT = ROOT / "docs/evidence/stripe-test/flujos.json"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def call(base, path, data=None, headers=None):
    r = urllib.request.Request(base + path, data=data, headers=headers or {})
    try:
        with urllib.request.build_opener(NoRedirect).open(r) as resp:
            return resp.status, resp.read().decode(), dict(resp.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), dict(e.headers)


def main() -> int:
    tmp = pathlib.Path(tempfile.mkdtemp())
    srv = server.build_server(0, None, tmp, quiet=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    status = lambda sid: json.loads(call(base, f"/api/reservation/status?session_id={sid}")[1])["status"]

    def pay(card="4242", email="familia.uno@example.com", result="pay"):
        body = f"result={result}&lang=es&msg=roots&offer=single&card={card}&email={email}&utm_content=LA14-A-reel".encode()
        code, _, h = call(base, "/checkout/test/complete", body, form)
        loc = h.get("Location", "")
        return code, loc, loc.split("session_id=")[1].split("#")[0]

    flows = []

    def record(name, expected, got, extra=None):
        flows.append({"flujo": name, "esperado": expected, "obtenido": got, "ok": expected == got, **(extra or {})})

    code, loc, ok_sid = pay()
    record("1. pago exitoso (tarjeta 4242)", "paid", status(ok_sid),
           {"redireccion_sin_confirmacion_en_url": "reserva=ok" not in loc and "reserva=return" in loc})
    _, _, fail_sid = pay(card="0002", email="familia.dos@example.com")
    record("2. tarjeta rechazada (4000…0002)", "failed", status(fail_sid))
    _, _, cancel_sid = pay(result="cancel")
    record("3. checkout cancelado", "cancelled", status(cancel_sid))
    _, _, dup_sid = pay(email="FAMILIA.UNO@example.com")
    record("4. pago duplicado del mismo hogar", "duplicate", status(dup_sid))
    rc = call(base, "/api/reservation/refund", json.dumps({"session_id": dup_sid}).encode(), {"Content-Type": "application/json"})[0]
    record("5a. reembolso del duplicado", 200, rc)
    record("5b. estado después del reembolso", "refunded", status(dup_sid))
    rc2 = call(base, "/api/reservation/refund", json.dumps({"session_id": dup_sid}).encode(), {"Content-Type": "application/json"})[0]
    record("5c. segundo reembolso del mismo pago", 404, rc2)
    record("6. URL falsificada (session_id inventado)", "unknown", status("cs_test_inventado99"))
    evt = {"id": "evt_forjado", "type": "checkout.session.completed", "livemode": False, "created": 1,
           "data": {"object": {"id": "cs_test_forjado01", "payment_status": "paid", "amount_total": 500}}}
    body = json.dumps(evt).encode()
    bad = call(base, "/api/stripe/webhook", body, {"Content-Type": "application/json",
                                                   "Stripe-Signature": stripe_ledger.sign(body, "whsec_secreto_incorrecto")})[0]
    record("7. webhook con firma inválida", 400, bad)
    live = {**evt, "id": "evt_live", "livemode": True}
    lbody = json.dumps(live).encode()
    lv = call(base, "/api/stripe/webhook", lbody, {"Content-Type": "application/json",  # firma válida, pero livemode
                                                   "Stripe-Signature": stripe_ledger.sign(lbody, srv.store.webhook_secret)})[0]
    record("8. evento livemode=true (cobro real) rechazado", 400, lv)
    summary = json.loads(call(base, "/api/test-summary")[1])["reservations"]
    srv.shutdown()
    srv.server_close()
    report = {"_nota": "Evidencia generada por tools/reservations/evidence_test_mode.py. Simulación local del procesador; "
                       "no es Stripe real. La prueba con Stripe en modo test la hace el fundador (docs/STRIPE_TEST_MODE.md).",
              "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "todos_ok": all(f["ok"] for f in flows), "flujos": flows, "resumen_del_registro": summary}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{'OK' if report['todos_ok'] else 'FALLA'} · {sum(f['ok'] for f in flows)}/{len(flows)} flujos · {OUT.relative_to(ROOT)}")
    return 0 if report["todos_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
