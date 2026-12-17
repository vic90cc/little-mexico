#!/usr/bin/env python3
"""Servidor LOCAL de prueba para la landing de Little México (modo "test").

- Solo escucha en 127.0.0.1. No es para producción ni para publicar.
- Sirve apps/landing con config en modo test y CSP connect-src 'self'.
- POST /api/lead: registro de adulto con validación estricta (lista blanca de campos)
  y SOLO correos de dominios de prueba (example.com/.org/.net, *.test, *.example).
- GET  /api/confirm?token=...: simula el doble opt-in (el enlace se imprime en consola).
- POST /api/lead/delete: derecho de supresión (borra el registro).
- GET  /checkout/test: checkout SIMULADO de la reserva (no cobra, no pide tarjeta).
- POST /api/reservation/refund: reembolso simulado.
- GET  /api/test-summary: conteos agregados, sin correos.
- Datos en private/ (ignorado por git) o en LM_PRIVATE_DIR.

Uso:
  python3 tools/test_server/server.py [--port 8787] [--reservation-url https://buy.stripe.com/test_...]
"""
from __future__ import annotations

import argparse
import html
import json
import os
import pathlib
import re
import secrets
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = pathlib.Path(__file__).resolve().parents[2]
LANDING = ROOT / "apps/landing"
CATALOG = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
EXPERIMENTS = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))
PREMIUM_WORLDS = {w["world_id"] for w in CATALOG["worlds"] if w["tier"] == "premium"}
MESSAGES = set(EXPERIMENTS["messages"])
OFFERS = set(EXPERIMENTS["offers"])
PAY_PREFS = {"singles", "bundle", "subscription", "unsure"}
MAX_WORLDS = 3
CONSENT_VERSION = "aviso-borrador-2026-12-17"

ALLOWED_LEAD_KEYS = {"email", "interest", "worlds", "pay_pref", "adult", "privacy", "news", "msg", "offer", "utm_campaign", "utm_content", "lang"}
EMAIL_RE = re.compile(r"^[^\s@]{1,64}@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}$")
TEST_DOMAIN_RE = re.compile(r"@(?:[A-Za-z0-9-]+\.)*(example\.(com|org|net)|[A-Za-z0-9-]+\.(test|example))$", re.I)
UTM_RE = re.compile(r"^[A-Za-z0-9_-]{0,80}$")
STRIPE_TEST_LINK_RE = re.compile(r"^https://buy\.stripe\.com/test_[A-Za-z0-9]+$")
MAX_BODY = 2048
RATE_LIMIT = 30  # peticiones POST por minuto por IP


class Store:
    """Almacenamiento JSONL mínimo con candado (datos de prueba)."""

    def __init__(self, directory: pathlib.Path):
        directory.mkdir(parents=True, exist_ok=True)
        self.leads = directory / "test_leads.jsonl"
        self.reservations = directory / "test_reservations.jsonl"
        self.lock = threading.Lock()

    @staticmethod
    def _read(path):
        if not path.exists():
            return []
        return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]

    @staticmethod
    def _write(path, rows):
        tmp = path.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        tmp.replace(path)

    def update(self, which, fn):
        path = self.leads if which == "leads" else self.reservations
        with self.lock:
            rows = self._read(path)
            result, rows = fn(rows)
            self._write(path, rows)
            return result

    def read(self, which):
        with self.lock:
            return self._read(self.leads if which == "leads" else self.reservations)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def validate_lead(data) -> tuple[dict | None, str | None]:
    if not isinstance(data, dict):
        return None, "cuerpo inválido"
    extra = set(data) - ALLOWED_LEAD_KEYS
    if extra:
        return None, f"campo no permitido: {sorted(extra)[0]}"
    email = str(data.get("email", "")).strip().lower()
    if len(email) > 254 or not EMAIL_RE.match(email):
        return None, "correo inválido"
    if not TEST_DOMAIN_RE.search(email):
        return None, "modo prueba: solo correos de dominios de prueba (example.com, .test)"
    if data.get("interest") not in ("roots", "spanish", "both"):
        return None, "interés inválido"
    if data.get("adult") is not True or data.get("privacy") is not True:
        return None, "se requiere confirmar mayoría de edad y aviso de privacidad"
    if not isinstance(data.get("news", False), bool):
        return None, "news debe ser booleano"
    worlds = data.get("worlds", [])
    if not isinstance(worlds, list) or len(worlds) > MAX_WORLDS or len(set(worlds)) != len(worlds) \
            or any(w not in PREMIUM_WORLDS for w in worlds):
        return None, "selección de mundos inválida"
    if data.get("pay_pref", "unsure") not in PAY_PREFS:
        return None, "preferencia de pago inválida"
    if data.get("msg") not in MESSAGES:
        return None, "mensaje inválido"
    if data.get("offer", "none") not in OFFERS:
        return None, "oferta inválida"
    utm = str(data.get("utm_campaign", ""))
    if not UTM_RE.match(utm):
        return None, "utm_campaign inválido"
    utm_content = str(data.get("utm_content", ""))
    if not UTM_RE.match(utm_content):
        return None, "utm_content inválido"
    if data.get("lang", "es") not in ("es", "en"):
        return None, "idioma inválido"
    return {"email": email, "interest": data["interest"], "worlds": worlds, "pay_pref": data.get("pay_pref", "unsure"),
            "news": data.get("news", False), "msg": data["msg"], "offer": data.get("offer", "none"),
            "utm_campaign": utm, "utm_content": utm_content, "lang": data.get("lang", "es")}, None


def make_handler(store: Store, reservation_url: str, quiet: bool = False):
    hits: dict[str, list[float]] = {}
    hits_lock = threading.Lock()

    class Handler(SimpleHTTPRequestHandler):
        server_version = "LittleMexicoTest"
        sys_version = ""

        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(LANDING), **kw)

        def log_message(self, fmt, *args):  # no registrar cuerpos ni correos
            if not quiet:
                sys.stderr.write("[test-server] %s %s\n" % (self.command, urlparse(self.path).path))

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        # ---------- utilidades ----------
        def _json(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _html(self, code, text):
            body = text.encode()
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _rate_limited(self):
            ip = self.client_address[0]
            t = time.time()
            with hits_lock:
                q = [x for x in hits.get(ip, []) if t - x < 60]
                q.append(t)
                hits[ip] = q
                return len(q) > RATE_LIMIT

        def _body(self, kind="json"):
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                return None, (413, "cuerpo demasiado grande")
            raw = self.rfile.read(n)
            if kind == "json":
                if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                    return None, (415, "se requiere application/json")
                try:
                    return json.loads(raw or b"null"), None
                except ValueError:
                    return None, (400, "JSON inválido")
            return parse_qs(raw.decode(errors="replace")), None

        # ---------- GET ----------
        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path == "/config.js":
                cfg = {"mode": "test", "leadEndpoint": "/api/lead", "reservationUrl": reservation_url}
                body = ("window.LM_CONFIG = " + json.dumps(cfg) + ";\n").encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/javascript; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if u.path in ("/", "/index.html"):
                page = (LANDING / "index.html").read_text(encoding="utf-8")
                page = page.replace("connect-src 'none'", "connect-src 'self'")
                self._html(200, page)
                return
            if u.path == "/api/confirm":
                token = (q.get("token") or [""])[0]

                def confirm(rows):
                    for r in rows:
                        if r["token"] == token and not r["confirmed"]:
                            r["confirmed"], r["confirmed_at"] = True, now()
                            return True, rows
                    return False, rows
                ok = bool(token) and store.update("leads", confirm)
                self._html(200 if ok else 404, "<p>Correo confirmado (PRUEBA).</p>" if ok else "<p>Enlace inválido.</p>")
                return
            if u.path == "/api/test-summary":
                leads, res = store.read("leads"), store.read("reservations")
                by = lambda rows, k: {v: sum(1 for r in rows if r.get(k) == v) for v in sorted({r.get(k) for r in rows})}
                picks: dict[str, int] = {}
                for lead in leads:
                    for w in lead.get("worlds", []):
                        picks[w] = picks.get(w, 0) + 1
                self._json(200, {"env": "test", "leads": len(leads), "confirmed": sum(r["confirmed"] for r in leads),
                                 "leads_by_msg": by(leads, "msg"), "leads_by_offer": by(leads, "offer"),
                                 "pay_pref": by(leads, "pay_pref"), "world_selections": dict(sorted(picks.items())),
                                 "reservations_by_status": by(res, "status")})
                return
            if u.path == "/checkout/test":
                lang = (q.get("lang") or ["es"])[0]
                lang = lang if lang in ("es", "en") else "es"
                msg = (q.get("msg") or ["roots"])[0]
                msg = msg if msg in MESSAGES else "roots"
                offer = (q.get("offer") or ["none"])[0]
                offer = offer if offer in OFFERS else "none"
                amt = CATALOG["reservation"]["amount_usd"]
                es = lang == "es"
                self._html(200, f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Checkout de PRUEBA</title>
<style>body{{font-family:system-ui,sans-serif;background:#FFF4DC;color:#3A2A3E;display:grid;place-items:center;min-height:100vh;margin:0}}
main{{background:#fff;padding:28px;border-radius:20px;max-width:440px;margin:16px;box-shadow:0 10px 30px #0002}}
.warn{{background:#3A2A3E;color:#FFE7A3;padding:10px;border-radius:10px;font-weight:800}}
button{{font:700 1rem system-ui;padding:12px 18px;border-radius:99px;border:0;margin:6px 4px;cursor:pointer;min-height:48px}}
.pay{{background:#0E7C78;color:#fff}} .cancel{{background:#eee}}</style></head><body><main>
<p class="warn">{"SIMULACIÓN · no es un cobro real · no se piden datos de tarjeta" if es else "SIMULATION · not a real charge · no card data requested"}</p>
<h1>{"Reserva de Familia Fundadora" if es else "Founding Family reservation"}</h1>
<p>{"Monto" if es else "Amount"}: <strong>US${html.escape(str(amt))}</strong> · {"reembolsable" if es else "refundable"}</p>
<form method="post" action="/checkout/test/complete">
<input type="hidden" name="lang" value="{lang}"><input type="hidden" name="msg" value="{msg}"><input type="hidden" name="offer" value="{offer}">
<button class="pay" name="result" value="paid">{"Simular pago exitoso" if es else "Simulate successful payment"}</button>
<button class="cancel" name="result" value="cancel">{"Cancelar" if es else "Cancel"}</button>
</form></main></body></html>""")
                return
            if u.path.startswith("/api/") or u.path.startswith("/checkout"):
                self._json(404, {"error": "no encontrado"})
                return
            super().do_GET()

        # ---------- POST ----------
        def do_POST(self):
            u = urlparse(self.path)
            if self._rate_limited():
                self._json(429, {"error": "demasiadas peticiones"})
                return
            if u.path == "/api/lead":
                data, err = self._body()
                if err:
                    self._json(err[0], {"error": err[1]})
                    return
                lead, msg = validate_lead(data)
                if msg:
                    self._json(422 if "modo prueba" in msg else 400, {"error": msg})
                    return

                def add(rows):
                    if any(r["email"] == lead["email"] for r in rows):
                        return None, rows
                    rec = {"id": "lead_" + secrets.token_hex(6), "env": "test", **lead,
                           "consent_version": CONSENT_VERSION, "created_at": now(),
                           "confirmed": False, "token": secrets.token_urlsafe(16)}
                    return rec, rows + [rec]
                rec = store.update("leads", add)
                if rec:
                    host = self.headers.get("Host", "127.0.0.1")
                    sys.stderr.write(f"[test-server] doble opt-in (simulado): http://{host}/api/confirm?token={rec['token']}\n")
                self._json(201 if rec else 200, {"status": "created" if rec else "already_registered"})
                return
            if u.path == "/api/lead/delete":
                data, err = self._body()
                if err:
                    self._json(err[0], {"error": err[1]})
                    return
                email = str((data or {}).get("email", "")).strip().lower()

                def delete(rows):
                    keep = [r for r in rows if r["email"] != email]
                    return len(rows) - len(keep), keep
                self._json(200, {"deleted": store.update("leads", delete)})
                return
            if u.path == "/checkout/test/complete":
                form, err = self._body("form")
                if err:
                    self._json(err[0], {"error": err[1]})
                    return
                result = (form.get("result") or [""])[0]
                lang = (form.get("lang") or ["es"])[0]
                msg = (form.get("msg") or ["roots"])[0]
                offer = (form.get("offer") or ["none"])[0]
                if result not in ("paid", "cancel") or lang not in ("es", "en") or msg not in MESSAGES or offer not in OFFERS:
                    self._json(400, {"error": "parámetros inválidos"})
                    return
                rec = {"id": "res_" + secrets.token_hex(6), "env": "test", "created_at": now(),
                       "amount_usd": CATALOG["reservation"]["amount_usd"],
                       "status": "paid_test" if result == "paid" else "cancelled_test", "lang": lang, "msg": msg, "offer": offer}
                store.update("reservations", lambda rows: (None, rows + [rec]))
                self.send_response(303)
                self.send_header("Location", f"/?lang={lang}&msg={msg}&offer={offer}&reserva={'ok' if result == 'paid' else 'cancel'}#reserva")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if u.path == "/api/reservation/refund":
                data, err = self._body()
                if err:
                    self._json(err[0], {"error": err[1]})
                    return
                rid = str((data or {}).get("id", ""))

                def refund(rows):
                    for r in rows:
                        if r["id"] == rid and r["status"] == "paid_test":
                            r["status"], r["refunded_at"] = "refunded_test", now()
                            return True, rows
                    return False, rows
                ok = store.update("reservations", refund)
                self._json(200 if ok else 404, {"refunded": ok})
                return
            self._json(404, {"error": "no encontrado"})

        def do_PUT(self):
            self._json(405, {"error": "método no permitido"})

        do_DELETE = do_PATCH = do_PUT

    return Handler


def build_server(port: int, reservation_url: str | None, private_dir: pathlib.Path, quiet=False):
    if reservation_url and not STRIPE_TEST_LINK_RE.match(reservation_url):
        raise SystemExit("Solo se aceptan Payment Links de Stripe en MODO TEST (https://buy.stripe.com/test_...).")
    url = reservation_url or "/checkout/test"
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(Store(private_dir), url, quiet))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--reservation-url", default=None, help="Payment Link de Stripe en modo test (opcional)")
    a = ap.parse_args()
    private = pathlib.Path(os.environ.get("LM_PRIVATE_DIR", ROOT / "private"))
    srv = build_server(a.port, a.reservation_url, private)
    print(f"MODO PRUEBA → http://127.0.0.1:{a.port}/?lang=es&msg=roots   (datos en {private}; Ctrl+C para salir)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
