import importlib.util
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("analyze", ROOT / "business/analytics/analyze.py")
analyze = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analyze)

HEADER = ",".join(analyze.REQUIRED)


def write(tmp_path, *rows):
    p = tmp_path / "m.csv"
    p.write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf-8")
    return p


def test_real_csv_has_header_only_and_no_synthetic_rows():
    rows = analyze.load(analyze.REAL)
    assert rows == [], "experiment_metrics.csv debe contener solo datos reales; hoy no hay campañas"


def test_real_report_says_no_data():
    assert "No hay datos reales" in analyze.report([], "REALES")


def test_synthetic_totals():
    m = analyze.metrics(analyze.load(analyze.SYNTH))
    assert m["spend_usd"] == 400
    assert m["ctr"] == pytest.approx(950 / 95000)
    assert m["cpl"] == pytest.approx(8.0)
    assert m["cac"] == pytest.approx(100.0)
    assert m["net_revenue"] == pytest.approx(15.0)
    assert m["aov"] == pytest.approx(3.0)          # (20 - 5) / 5 pedidos
    assert m["arppu"] == pytest.approx(3.75)       # 15 / 4 compradores
    assert m["worlds_per_lead"] == pytest.approx(85 / 50)


def test_zero_division_is_none_not_zero():
    m = analyze.by(analyze.load(analyze.SYNTH), "creative_id")["SYN-B1"]
    assert m["cpc"] is None and m["cac"] is None
    assert analyze.fmt(None) == "n/d"


def test_synthetic_label_in_report():
    out = analyze.report(analyze.load(analyze.SYNTH), "SINTÉTICOS (no reales)")
    assert "SINTÉTICOS" in out and "| TOTAL |" in out


def test_missing_column_rejected(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("campaign_id,spend_usd\nX,1\n", encoding="utf-8")
    with pytest.raises(analyze.DataError):
        analyze.load(p)


@pytest.mark.parametrize("override,msg", [
    ({"spend_usd": "-1"}, "negativo"),
    ({"clicks": "10", "impressions": "5"}, "clicks > impressions"),
    ({"spend_usd": "abc"}, "no numérico"),
    ({"paid_households": "9", "visits": "1"}, "paid_households > visits"),
])
def test_invalid_rows_rejected(tmp_path, override, msg):
    base = dict(zip(analyze.REQUIRED, ["2026-01-01", "2026-01-02", "C", "K", "A", "roots", "OFR-SINGLE-499", "es", "US-LA",
                                        "10", "100", "5", "4", "1", "0", "0", "0", "0", "0", "0", "nota"]))
    assert len(base) == len(analyze.REQUIRED)
    base.update(override)
    p = write(tmp_path, ",".join(base[c] for c in analyze.REQUIRED))
    with pytest.raises(analyze.DataError, match=msg):
        analyze.load(p)


def test_synthetic_rows_are_labelled():
    for r in analyze.load(analyze.SYNTH):
        assert r["campaign_id"].startswith("SYN-")
        assert "SINTETICO" in r["attribution_notes"].upper()




# ---------- Escalera de evidencia y decisión (D-031) ----------
def test_evidence_ladder_clicks_and_leads_are_not_payment():
    assert analyze.evidence_level(500, 0, 0) == "interes_clics"
    assert analyze.evidence_level(500, 40, 0) == "intencion_registro"
    assert analyze.evidence_level(500, 40, 1) == "pago_o_reserva_verificada"


def test_insufficient_traffic_is_inconclusive_never_stop():
    d = analyze.decide([{"clicks": 30, "leads": 0, "verified_households": 0}, {"clicks": 40, "leads": 0, "verified_households": 0}])
    assert d["decision"] == "INCONCLUSO"


def test_five_households_only_allow_a_vertical_slice():
    d = analyze.decide([{"clicks": 300, "leads": 25, "verified_households": 5}])
    assert d["decision"] == "GO_VERTICAL_SLICE" and "13 mundos" in d["alcance"]


def test_pivot_and_stop():
    assert analyze.decide([{"clicks": 150, "leads": 30, "verified_households": 2}])["decision"] == "PIVOT"
    assert analyze.decide([{"clicks": 150, "leads": 3, "verified_households": 0}])["decision"] == "PIVOT"  # una sola prueba
    two = [{"clicks": 150, "leads": 3, "verified_households": 0}, {"clicks": 200, "leads": 5, "verified_households": 0}]
    assert analyze.decide(two)["decision"] == "STOP_O_PAUSA"
