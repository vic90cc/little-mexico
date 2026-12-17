"""Resumen de registros de Netlify Forms (D-037) con datos SINTÉTICOS."""
import csv
import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ls", ROOT / "tools/analytics/leads_summary.py")
ls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ls)

ROWS = [
    {"email": "SYN-a@familia.test-lm.net", "utm_content": "LA14-A-reel", "lang": "en", "msg": "roots", "worlds": "world_a,world_b", "pay_pref": "singles", "ip": "1.2.3.4"},
    {"email": "syn-a@familia.test-lm.net ", "utm_content": "LA14-A-reel", "lang": "en", "msg": "roots"},          # duplicado
    {"email": "SYN-b@familia.test-lm.net", "utm_content": "LA14-B-reel", "lang": "es", "msg": "spanish", "worlds": "world_a", "pay_pref": "bundle"},
    {"email": "yo@familia.test-lm.net", "utm_content": "LA14-C-reel", "lang": "es"},                                  # conocido
    {"email": "prueba@example.com", "utm_content": "prueba-fundador", "lang": "es"},                                  # prueba
]


def test_counts_dedup_known_and_tests_without_emails(tmp_path):
    s = ls.summarize(ROWS, {ls.hkey("YO@familia.test-lm.net")})
    assert s["registros_en_archivo"] == 5 and s["duplicados_mismo_correo"] == 1
    assert s["conocidos_excluidos"] == 1 and s["pruebas_excluidas"] == 1
    assert s["hogares_registrados_independientes"] == 2
    assert s["por_utm_content"] == {"LA14-A-reel": 1, "LA14-B-reel": 1}
    assert s["por_worlds"] == {"world_a": 2, "world_b": 1}
    assert s["por_pay_pref"] == {"singles": 1, "bundle": 1}
    out = json.dumps(s)
    assert "@" not in out and "1.2.3.4" not in out


def test_cli_reads_netlify_csv(tmp_path, capsys):
    f = tmp_path / "beta-padres.csv"
    with f.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["email", "utm_content", "lang", "msg", "worlds", "pay_pref", "ip"])
        w.writeheader()
        for r in ROWS:
            w.writerow({k: r.get(k, "") for k in w.fieldnames})
    assert ls.main([str(f)]) == 0
    out = capsys.readouterr().out
    assert '"hogares_registrados_independientes": 3' in out and "@" not in out
