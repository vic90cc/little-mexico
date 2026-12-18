import importlib.util
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("bn", ROOT / "tools/deploy/build_netlify.py")
bn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bn)
GOOD = {"controller": "SYN-X", "contact_email": "a@example.com", "site_url": "https://x.example.com",
        "privacy_version": "2026-12-17", "form_name": "beta-padres"}


def write(tmp_path, **kw):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({**GOOD, **kw}), encoding="utf-8")
    return p


def test_repo_config_is_left_blank_for_the_founder():
    cfg = json.loads((ROOT / "deploy/site.config.json").read_text(encoding="utf-8"))
    assert cfg["controller"] == "" and cfg["contact_email"] == "" and cfg["site_url"] == ""
    with pytest.raises(SystemExit):
        bn.load_config(ROOT / "deploy/site.config.json", preview=False)


@pytest.mark.parametrize("field,value", [("controller", " "), ("contact_email", "no-es-correo"),
                                         ("site_url", "http://inseguro.com"), ("site_url", "https://x.com/"),
                                         ("form_name", "Beta Padres")])
def test_invalid_config_is_rejected(tmp_path, field, value):
    with pytest.raises(SystemExit):
        bn.load_config(write(tmp_path, **{field: value}), preview=False)


def test_valid_config_and_preview(tmp_path):
    assert bn.load_config(write(tmp_path), preview=False)["controller"] == "SYN-X"
    assert "EJEMPLO" in bn.load_config(ROOT / "deploy/site.config.json", preview=True)["controller"]


def test_static_form_fields_match_app_payload():
    app = (ROOT / "apps/landing/app.js").read_text(encoding="utf-8")
    payload = app[app.index("var payload = {"):app.index("};", app.index("var payload = {"))]
    keys = {line.split(":")[0].strip() for line in payload.splitlines()[1:] if ":" in line}
    assert keys <= set(bn.FIELDS), keys - set(bn.FIELDS)


@pytest.mark.parametrize("field", ["reservation_url", "stripe_payment_link", "stripe_secret_key", "api_token"])
def test_payment_links_and_secrets_are_refused_d028(tmp_path, field):
    with pytest.raises(SystemExit) as e:
        bn.load_config(write(tmp_path, **{field: "https://buy.stripe.com/test_abc"}), preview=False)
    assert "D-028" in str(e.value)


def test_live_build_has_no_reservation(tmp_path):
    out = bn.build(bn.load_config(write(tmp_path), preview=False), preview=False, out=tmp_path / "site")
    assert "reservationUrl: null" in (out / "config.js").read_text(encoding="utf-8")
    assert json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))["reservation"]["enabled"] is False


# ---- Reserva en el sitio publicado (D-036): apagada por defecto, solo con A5 ----
def res(tmp_path, **kw):
    p = tmp_path / "r.json"
    p.write_text(json.dumps(kw), encoding="utf-8")
    return p


def test_reservation_is_off_by_default_and_the_example_has_no_link(tmp_path):
    out = bn.build(bn.load_config(write(tmp_path), preview=False), False, tmp_path / "site")
    assert "reservationUrl: null" in (out / "config.js").read_text(encoding="utf-8")
    ex = json.loads((ROOT / "deploy/reservation.config.example.json").read_text(encoding="utf-8"))
    assert ex["payment_link"] == "" and not (ROOT / "deploy/reservation.config.json").exists()


def test_test_payment_link_only_in_preview(tmp_path):
    p = res(tmp_path, payment_link="https://buy.stripe.com/test_SYN12345678")
    assert bn.load_reservation(p, preview=True)["payment_link"].endswith("test_SYN12345678")
    with pytest.raises(SystemExit):
        bn.load_reservation(p, preview=False)


def test_live_payment_link_requires_a5_legal_tax_and_final_terms(tmp_path):
    with pytest.raises(SystemExit):
        bn.load_reservation(res(tmp_path, payment_link="https://buy.stripe.com/SYN12345678"), preview=False)
    full = dict(payment_link="https://buy.stripe.com/SYN12345678", a5_approved_on="2027-01-05",
                legal_review_on="2027-01-04", tax_review_on="2027-01-04")
    # Hoy los términos están en BORRADOR: aunque haya fechas, no se habilita.
    assert "BORRADOR" in (ROOT / "docs/RESERVATION_TERMS.md").read_text(encoding="utf-8")
    with pytest.raises(SystemExit):
        bn.load_reservation(res(tmp_path, **full), preview=False)
    with pytest.raises(SystemExit):
        bn.load_reservation(res(tmp_path, **full, stripe_secret_key="sk_x"), preview=True)
    with pytest.raises(SystemExit):
        bn.load_reservation(res(tmp_path, payment_link="https://evil.example.com/pay"), preview=True)


def test_preview_build_with_test_link_sets_reservation_live_flag(tmp_path):
    r = bn.load_reservation(res(tmp_path, payment_link="https://buy.stripe.com/test_SYN12345678"), preview=True)
    out = bn.build(bn.load_config(write(tmp_path), preview=True), True, tmp_path / "site", r)
    cfg = (out / "config.js").read_text(encoding="utf-8")
    assert 'reservationUrl: "https://buy.stripe.com/test_SYN12345678", reservationQa: true' in cfg
    assert "reservationLive" not in cfg


def test_qa_build_d038(tmp_path):
    """Versión privada de QA: solo enlace TEST, formulario separado, banner, noindex y página de gracias."""
    qa = json.loads((ROOT / "deploy/reservation.qa.json").read_text(encoding="utf-8"))
    assert qa["payment_link"].startswith("https://buy.stripe.com/test_")
    assert not any(w in k.lower() for k in qa for w in ("secret", "key", "token"))
    r = bn.load_reservation_qa(ROOT / "deploy/reservation.qa.json")
    out = bn.build(bn.load_config(write(tmp_path), preview=False), False, tmp_path / "qa", r, qa=True)
    cfg = (out / "config.js").read_text(encoding="utf-8")
    assert "reservationQa: true" in cfg and "reservationLive" not in cfg
    assert 'formName: "beta-padres-qa"' in cfg
    html = (out / "index.html").read_text(encoding="utf-8")
    assert "QA PRIVADA" in html and 'name="beta-padres-qa"' in html
    assert "Disallow: /" in (out / "robots.txt").read_text(encoding="utf-8")
    assert "X-Robots-Tag: noindex, nofollow" in (out / "_headers").read_text(encoding="utf-8")
    assert (out / "gracias.html").exists() and "connect-src 'self'" in (out / "gracias.html").read_text(encoding="utf-8")


def test_qa_refuses_live_links(tmp_path):
    p = tmp_path / "qa.json"
    p.write_text(json.dumps({"payment_link": "https://buy.stripe.com/SYN12345678"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="modo TEST"):
        bn.load_reservation_qa(p)


def test_public_build_has_thanks_page_without_checkout(tmp_path):
    out = bn.build(bn.load_config(write(tmp_path), preview=False), False, tmp_path / "pub")
    assert "reservationUrl: null" in (out / "config.js").read_text(encoding="utf-8")
    g = (out / "gracias.html").read_text(encoding="utf-8")
    assert "no confirma pagos" in g and "stripe.com" not in g.lower().replace("stripe te", "")
