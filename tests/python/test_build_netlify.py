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
