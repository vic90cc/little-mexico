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
    assert s["cac_por_hogar_usd"] == 15.0
    assert s["gate_vertical_slice_5_hogares"] is False
    assert s["eventos_rechazados"] == 1                     # livemode=true
    assert "@" not in json.dumps(s)                         # sin correos


def test_cli_prints_only_aggregates(capsys):
    assert sl.main([str(FIX), "30"]) == 0
    out = capsys.readouterr()
    assert '"hogares_con_reserva_vigente": 2' in out.out and "@" not in out.out
