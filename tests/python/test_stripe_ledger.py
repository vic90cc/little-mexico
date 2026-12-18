"""Registro de reservas confirmado por el procesador (D-028), con eventos SINTÉTICOS al estilo Stripe."""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/reservations"))
import stripe_ledger as sl  # noqa: E402

FIX = ROOT / "tests/fixtures/stripe_events_SYN.json"


def test_signature_valid_tampered_expired():
    body = b'{"id":"evt_SYN_1"}'
    h = sl.sign(body, "whsec_SYN", t=1_000)
    assert sl.verify_signature(body, h, "whsec_SYN", now=1_010)["id"] == "evt_SYN_1"
    with pytest.raises(sl.SignatureError):
        sl.verify_signature(body + b" ", h, "whsec_SYN", now=1_010)
    with pytest.raises(sl.SignatureError):
        sl.verify_signature(body, h, "whsec_otro", now=1_010)
    with pytest.raises(sl.SignatureError):
        sl.verify_signature(body, h, "whsec_SYN", now=1_000 + 301)  # repetición tardía
    with pytest.raises(sl.SignatureError):
        sl.verify_signature(body, "basura", "whsec_SYN")


def test_synthetic_export_reconciles_all_flows():
    led = sl.Ledger()
    results = [led.apply(e) for e in sl.load_events(FIX)]
    assert "duplicate_event" in results and "rejected_live" in results
    s = led.summary(ad_spend_usd=30.0)
    assert s["hogares_con_reserva_vigente"] == 2          # A y B; C reembolsó; el duplicado de A no suma
    assert s["pagos_duplicados_mismo_hogar"] == 1
    assert s["reembolsados"] == 1 and s["fallidos"] == 1 and s["cancelados_o_vencidos"] == 1
    assert s["ingreso_reconocido_usd"] == 0.0               # depósitos reembolsables, no ingresos
    assert s["cac_por_hogar_usd"] is None                   # pagos de PRUEBA: no hay hogares independientes
    assert s["hogares_independientes_verificados"] == 0 and s["clasificacion"]["prueba"] == 2
    assert s["origen"] == {"stripe_test": sum(s["origen"].values())}
    assert s["gate_vertical_slice_5_hogares"] is False
    assert s["eventos_rechazados"] == 1                     # livemode=true
    assert "@" not in json.dumps(s)                         # sin correos


def test_cli_prints_only_aggregates(capsys):
    assert sl.main([str(FIX), "--spend-usd", "30"]) == 0
    out = capsys.readouterr()
    assert '"hogares_con_reserva_vigente": 2' in out.out and "@" not in out.out


def _paid(i, email, live=True, ref="LA14-A-reel__en", created=1_000):
    return [{"id": f"evt_L{i}", "type": "checkout.session.completed", "livemode": live, "created": created,
             "data": {"object": {"id": f"cs_live_{i}", "payment_intent": f"pi_L{i}", "amount_total": 500,
                                 "client_reference_id": ref, "payment_status": "paid", "created": created,
                                 "customer_details": {"email": email}}}}]


def test_live_requires_allow_live_and_counts_only_independent_households_d034():
    evs = []
    for i in range(6):
        evs += _paid(i, f"familia{i}@mail.com")
    evs += _paid(9, "familia0@mail.com")                                     # duplicado del hogar 0
    evs += _paid(10, "yo@mail.com")                                          # el fundador (conocido)
    evs += [{"id": "evt_R1", "type": "charge.refunded", "livemode": True, "created": 2_000,
             "data": {"object": {"payment_intent": "pi_L5", "amount_refunded": 500}}}]
    blocked = sl.Ledger()
    assert all(blocked.apply(e) == "rejected_live" for e in evs)
    led = sl.Ledger(allow_live=True, known={sl.household_key("YO@mail.com ")})
    for e in evs:
        led.apply(e)
    s = led.summary(ad_spend_usd=28.0, now=1_000 + 5 * sl.DAY)
    c = s["clasificacion"]
    assert c["independiente"] == 5 and c["duplicado"] == 1 and c["conocido"] == 1 and c["reembolsado"] == 1
    assert s["hogares_independientes_verificados"] == 5 and s["gate_vertical_slice_5_hogares"] is True
    assert s["cac_por_hogar_usd"] == 5.6
    assert s["por_idioma"]["en"] >= 5 and s["por_anuncio_independientes"] == {"LA14-A-reel": 5}
    assert s["depositos_live_vigentes_usd"] == 35.0 and s["ingreso_reconocido_usd"] == 0.0
    e = s["embudo_live"]   # D-038: bruto, reembolsos, comisiones estimadas, neto, CPA
    assert e["pagos_confirmados"] == 8 and e["familias_unicas_que_pagaron"] == 5
    assert e["ingreso_bruto_usd"] == 40.0 and e["reembolsado_usd"] == 5.0
    assert e["comisiones_stripe_estimadas_usd"] == 3.56 and e["neto_estimado_usd"] == 31.44
    assert s["cpa_por_pago_usd"] == 3.5
    assert "@" not in json.dumps(s)


def test_refund_deadline_warnings():
    led = sl.Ledger(allow_live=True, deadline_days=120)
    for e in _paid(1, "a@example.com", created=0) + _paid(2, "b@example.com", created=100 * sl.DAY):
        led.apply(e)
    d = led.summary(now=110 * sl.DAY)["reembolsos"]
    assert d == {"plazo_reembolso_dias": 120, "por_vencer_14_dias": 1, "vencidas_sin_reembolso": 0}
    assert led.summary(now=125 * sl.DAY)["reembolsos"]["vencidas_sin_reembolso"] == 1


def test_simulated_events_are_labeled_and_never_count():
    led = sl.Ledger(allow_live=True)
    e = _paid(1, "a@example.com", live=False)[0]
    e["x_source"] = "local_simulation"
    led.apply(e)
    s = led.summary()
    assert s["origen"] == {"simulacion_local": 1} and s["hogares_independientes_verificados"] == 0


def test_cli_merges_overlapping_exports_and_known_list(tmp_path, capsys):
    known = tmp_path / "known.txt"
    known.write_text("# conocidos\nfamilia.a@example.com\n", encoding="utf-8")
    assert sl.main([str(FIX), str(FIX), "--known", str(known)]) == 0
    out = capsys.readouterr().out
    assert '"hogares_con_reserva_vigente": 2' in out and "@" not in out and '"conocido": 1' in out


def test_live_qa_references_and_example_emails_are_test_d038():
    led = sl.Ledger(allow_live=True)
    for e in _paid(1, "qa-exitoso@example.com") + _paid(2, "real1@gmail.test.invalid", ref="QA-humo__es") + _paid(3, "familia@mail.com"):
        led.apply(e)
    c = led.summary()["clasificacion"]
    assert c.get("prueba") == 2 and c.get("independiente") == 1
