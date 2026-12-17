"""Pruebas del servidor LOCAL de prueba (formulario y reserva simulada)."""
import importlib.util
import json
import pathlib
import threading
import urllib.error
import urllib.request

import pytest
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("server", ROOT / "tools/test_server/server.py")
sys.path.insert(0, str(ROOT / "tools/reservations"))
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

GOOD = {"email": "ana@example.com", "interest": "roots", "worlds": ["mexican_kitchen", "xochimilco"], "pay_pref": "singles",
        "adult": True, "privacy": True, "news": False, "msg": "roots", "offer": "single",
        "utm_campaign": "lm_val_la_a", "lang": "es"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


@pytest.fixture()
def srv(tmp_path):
    s = server.build_server(0, None, tmp_path, quiet=True)
    t = threading.Thread(target=s.serve_forever, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{s.server_address[1]}"
    yield base, tmp_path
    s.shutdown()
    s.server_close()


def req(base, path, data=None, ctype="application/json", method=None):
    body = None
    if data is not None:
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
    r = urllib.request.Request(base + path, data=body, method=method, headers={"Content-Type": ctype} if body is not None else {})
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(r) as resp:
            return resp.status, resp.read().decode(), dict(resp.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), dict(e.headers)


def leads(tmp):
    f = tmp / "test_leads.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def test_lead_created_with_consent_version_and_no_extra_data(srv):
    base, tmp = srv
    code, body, h = req(base, "/api/lead", GOOD)
    assert code == 201
    assert h["X-Content-Type-Options"] == "nosniff"
    [rec] = leads(tmp)
    assert rec["env"] == "test" and rec["confirmed"] is False
    assert rec["consent_version"].startswith("aviso-")
    assert set(rec) == {"id", "env", "email", "interest", "worlds", "pay_pref", "news", "msg", "offer", "utm_campaign",
                        "utm_content", "lang", "consent_version", "created_at", "confirmed", "token"}
    assert rec["worlds"] == ["mexican_kitchen", "xochimilco"]


def test_duplicate_is_idempotent(srv):
    base, tmp = srv
    req(base, "/api/lead", GOOD)
    code, body, _ = req(base, "/api/lead", {**GOOD, "email": "ANA@example.com"})
    assert code == 200 and "already_registered" in body
    assert len(leads(tmp)) == 1


@pytest.mark.parametrize("override,code", [
    ({"email": "real.person@gmail.com"}, 422),          # solo dominios de prueba
    ({"email": "no-es-correo"}, 400),
    ({"adult": False}, 400),
    ({"privacy": "true"}, 400),                          # debe ser booleano True
    ({"interest": "otro"}, 400),
    ({"msg": "c"}, 400),
    ({"offer": "gratis"}, 400),
    ({"pay_pref": "loot"}, 400),
    ({"worlds": ["magical_village"]}, 400),             # el mundo gratuito no se "elige" para comprar
    ({"worlds": ["atlantis"]}, 400),
    ({"worlds": ["xochimilco", "xochimilco"]}, 400),
    ({"worlds": ["xochimilco", "maya_jungle", "little_market", "monarch_forest"]}, 400),  # máximo 3
    ({"worlds": "xochimilco"}, 400),
    ({"utm_campaign": "<script>"}, 400),
    ({"utm_content": "<script>"}, 400),
    ({"child_name": "x"}, 400),                          # campos fuera de lista blanca
    ({"child_age": 3}, 400),
])
def test_lead_validation(srv, override, code):
    base, tmp = srv
    c, _, _ = req(base, "/api/lead", {**GOOD, **override})
    assert c == code
    assert leads(tmp) == []


def test_rejects_non_json_and_big_bodies(srv):
    base, _ = srv
    assert req(base, "/api/lead", b"email=a@example.com", ctype="application/x-www-form-urlencoded")[0] == 415
    assert req(base, "/api/lead", b"{" + b" " * 5000 + b"}")[0] == 413
    assert req(base, "/api/lead", b"{malo")[0] == 400


def test_double_opt_in_and_deletion(srv):
    base, tmp = srv
    req(base, "/api/lead", GOOD)
    token = leads(tmp)[0]["token"]
    assert req(base, "/api/confirm?token=nope")[0] == 404
    assert req(base, f"/api/confirm?token={token}")[0] == 200
    assert leads(tmp)[0]["confirmed"] is True
    code, body, _ = req(base, "/api/lead/delete", {"email": "ana@example.com"})
    assert code == 200 and json.loads(body)["deleted"] == 1
    assert leads(tmp) == []


def test_summary_has_no_emails(srv):
    base, _ = srv
    req(base, "/api/lead", GOOD)
    code, body, _ = req(base, "/api/test-summary")
    assert code == 200 and "@" not in body
    j = json.loads(body)
    assert j["leads_by_msg"] == {"roots": 1} and j["leads_by_offer"] == {"single": 1}
    assert j["world_selections"] == {"mexican_kitchen": 1, "xochimilco": 1}
    assert j["pay_pref"] == {"singles": 1}


def test_landing_served_in_test_mode(srv):
    base, _ = srv
    _, page, _ = req(base, "/")
    assert "connect-src 'self'" in page and "connect-src 'none'" not in page
    _, cfg, _ = req(base, "/config.js")
    assert '"mode": "test"' in cfg and '"/checkout/test"' in cfg


FORM = "application/x-www-form-urlencoded"


def pay(base, card="4242", email="padre@example.com", result="pay", utm="LA14-A-reel"):
    body = f"result={result}&lang=es&msg=roots&offer=single&card={card}&email={email}&utm_content={utm}".encode()
    code, _, h = req(base, "/checkout/test/complete", body, ctype=FORM)
    assert code == 303, code
    loc = h["Location"]
    assert "reserva=return&session_id=cs_test_" in loc and "reserva=ok" not in loc  # la URL no confirma nada
    return loc.split("session_id=")[1].split("#")[0]


def status(base, sid):
    return json.loads(req(base, f"/api/reservation/status?session_id={sid}")[1])["status"]


def summary(base):
    return json.loads(req(base, "/api/test-summary")[1])["reservations"]


def test_checkout_page_is_a_labeled_simulation(srv):
    base, _ = srv
    _, page, _ = req(base, "/checkout/test?lang=en&msg=spanish&offer=bundle3&utm_content=LA14-B-reel")
    assert "PROCESSOR SIMULATION" in page and "US$5" in page and "4000 0000 0000 0002" in page


def test_success_is_confirmed_by_processor_event_not_url(srv):
    base, tmp = srv
    sid = pay(base)
    assert status(base, sid) == "paid"
    assert status(base, "cs_test_inventado123") == "unknown"  # URL falsificada: no confirma nada
    events = (tmp / "test_stripe_events.jsonl").read_text()
    assert "checkout.session.completed" in events and '"livemode": false' in events
    s = summary(base)
    assert s["hogares_con_reserva_vigente"] == 1 and s["ingreso_reconocido_usd"] == 0.0 and s["por_anuncio"] == {"LA14-A-reel": 1}
    assert "padre@example.com" not in json.dumps(s)


def test_declined_card_fails_without_charge(srv):
    base, _ = srv
    sid = pay(base, card="0002")
    assert status(base, sid) == "failed"
    s = summary(base)
    assert s["fallidos"] == 1 and s["hogares_con_reserva_vigente"] == 0 and s["cobrado_test_usd"] == 0


def test_cancelled_checkout(srv):
    base, _ = srv
    sid = pay(base, result="cancel")
    assert status(base, sid) == "cancelled"
    assert summary(base)["cancelados_o_vencidos"] == 1


def test_duplicate_payment_same_household_counts_once(srv):
    base, _ = srv
    first, second = pay(base), pay(base, email="PADRE@example.com")
    assert status(base, first) == "paid" and status(base, second) == "duplicate"
    s = summary(base)
    assert s["hogares_con_reserva_vigente"] == 1 and s["pagos_duplicados_mismo_hogar"] == 1
    assert req(base, "/api/reservation/refund", {"session_id": second})[0] == 200  # se reembolsa el duplicado
    s = summary(base)
    assert s["pagos_duplicados_mismo_hogar"] == 0 and s["reembolsados"] == 1 and s["hogares_con_reserva_vigente"] == 1


def test_refund_removes_household_and_cannot_repeat(srv):
    base, _ = srv
    sid = pay(base)
    assert req(base, "/api/reservation/refund", {"session_id": sid})[0] == 200
    assert req(base, "/api/reservation/refund", {"session_id": sid})[0] == 404  # no doble reembolso
    assert status(base, sid) == "refunded"
    s = summary(base)
    assert s["hogares_con_reserva_vigente"] == 0 and s["reembolsado_test_usd"] == 5.0


def test_webhook_rejects_bad_signature_and_livemode(srv):
    import stripe_ledger
    base, _ = srv
    evt = {"id": "evt_x1", "type": "checkout.session.completed", "livemode": False, "created": 1,
           "data": {"object": {"id": "cs_test_forged01", "payment_status": "paid", "amount_total": 500}}}
    body = json.dumps(evt).encode()
    r = urllib.request.Request(base + "/api/stripe/webhook", data=body, headers={"Content-Type": "application/json",
                               "Stripe-Signature": stripe_ledger.sign(body, "whsec_otro_secreto")})
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(r)
    assert e.value.code == 400
    assert status(base, "cs_test_forged01") == "unknown"


def test_reservation_bad_params_and_non_test_emails(srv):
    base, _ = srv
    assert req(base, "/checkout/test/complete", b"result=pay&lang=xx&msg=roots&offer=none&card=4242&email=a@example.com", ctype=FORM)[0] == 400
    assert req(base, "/checkout/test/complete", b"result=pay&lang=es&msg=<b>&offer=none&card=4242&email=a@example.com", ctype=FORM)[0] == 400
    assert req(base, "/checkout/test/complete", b"result=pay&lang=es&msg=roots&offer=none&card=9999&email=a@example.com", ctype=FORM)[0] == 400
    assert req(base, "/checkout/test/complete", b"result=pay&lang=es&msg=roots&offer=none&card=4242&email=real@gmail.com", ctype=FORM)[0] == 422
    _, page, _ = req(base, "/checkout/test?lang=<script>&msg=<script>&offer=zz&utm_content=<x>")
    assert "<script>" not in page and "<x>" not in page


def test_only_stripe_test_links_accepted(tmp_path):
    with pytest.raises(SystemExit):
        server.build_server(0, "https://buy.stripe.com/live123", tmp_path)
    with pytest.raises(SystemExit):
        server.build_server(0, "https://evil.example/test_abc", tmp_path)
    s = server.build_server(0, "https://buy.stripe.com/test_abc123", tmp_path, quiet=True)
    s.server_close()


def test_binds_localhost_only(tmp_path):
    s = server.build_server(0, None, tmp_path, quiet=True)
    assert s.server_address[0] == "127.0.0.1"
    s.server_close()


def test_unknown_methods_and_paths(srv):
    base, _ = srv
    assert req(base, "/api/lead", GOOD, method="PUT")[0] == 405
    assert req(base, "/api/nada")[0] == 404
