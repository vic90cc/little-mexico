import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("mv", ROOT / "business/muse/validate.py")
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)

HDR = ["date", "world_id", "selections", "paid_reservations", "sales", "evidence_type", "source", "notes"]


def row(**kw):
    r = {"date": "2027-01-10", "world_id": "mexican_kitchen", "selections": "12", "paid_reservations": "0",
         "sales": "0", "evidence_type": "signup", "source": "landing", "notes": ""}
    r.update(kw)
    return r


def test_all_templates_are_valid():
    files = list((ROOT / "business/muse/templates").glob("*.csv")) + list((ROOT / "business/muse/templates").glob("*.json"))
    assert len(files) >= 8
    assert all(mv.validate_file(f) == [] for f in files)


def test_valid_row_passes():
    assert mv.validate_rows([row()], HDR, "t") == []


def test_unknown_evidence_type_rejected():
    assert mv.validate_rows([row(evidence_type="feeling")], HDR, "t")


def test_paid_counts_require_paid_evidence():
    errs = mv.validate_rows([row(paid_reservations="3", evidence_type="intent")], HDR, "t")
    assert any("paid_reservation" in e for e in errs)
    assert mv.validate_rows([row(paid_reservations="3", evidence_type="paid_reservation")], HDR, "t") == []


def test_child_and_personal_columns_rejected():
    for col in ("child_age", "kid_name", "email", "parent_phone"):
        assert any("prohibida" in e for e in mv.validate_rows([], HDR + [col], "t"))


def test_emails_and_phones_in_cells_rejected():
    assert mv.validate_rows([row(notes="escribir a mamá@correo.com")], HDR, "t")
    assert mv.validate_rows([row(notes="llamar al +1 (213) 555-0100")], HDR, "t")


def test_unknown_world_and_synthetic_rejected():
    assert mv.validate_rows([row(world_id="atlantis")], HDR, "t")
    assert mv.validate_rows([row(source="SYN-001")], HDR, "t")


def test_recommendation_requires_evidence_and_approval():
    good = json.loads((ROOT / "business/muse/templates/product_recommendation.json").read_text(encoding="utf-8"))
    assert mv.validate_json(good, "r") == []
    assert mv.validate_json(dict(good, evidence=[]), "r")
    assert mv.validate_json(dict(good, requires_founder_approval=False), "r")
    assert mv.validate_json(dict(good, affected={"product_ids": ["bundle_everything_forever"]}), "r")
