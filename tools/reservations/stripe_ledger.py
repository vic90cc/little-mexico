#!/usr/bin/env python3
"""Registro de reservas de US$5 confirmado por el PROCESADOR (Stripe), no por la URL (D-028).

- Verifica la firma de los webhooks de Stripe (cabecera `Stripe-Signature: t=…,v1=…`, HMAC-SHA256 de "t.payload").
- Aplica eventos de forma idempotente (el mismo `event.id` dos veces no cuenta dos veces).
- **Rechaza eventos `livemode: true`:** los cobros reales están deshabilitados hasta la aprobación A5,
  la revisión legal y fiscal, los términos bilingües y la política de reembolso.
- Agrupa por hogar con un hash del correo del pagador (el correo nunca se guarda ni se imprime).
- Las reservas reembolsables NO son ingresos: `revenue_recognized_usd` siempre es 0 en esta fase.

Uso (conciliación con datos de Stripe en modo test, exportados por el fundador):
  python3 tools/reservations/stripe_ledger.py private/stripe_events.json   # lista de eventos (JSON de la API / Stripe CLI)
Imprime solo agregados (sin correos).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import pathlib
import sys
import time

AMOUNT_CENTS = 500  # US$5: business/catalog/catalog.json → reservation.amount_usd
TOLERANCE_S = 300


class SignatureError(ValueError):
    pass


def sign(payload: bytes, secret: str, t: int | None = None) -> str:
    """Firma al estilo Stripe (solo para pruebas locales y el servidor de prueba)."""
    t = int(time.time()) if t is None else t
    mac = hmac.new(secret.encode(), f"{t}.".encode() + payload, hashlib.sha256).hexdigest()
    return f"t={t},v1={mac}"


def verify_signature(payload: bytes, header: str, secret: str, tolerance: int = TOLERANCE_S, now: int | None = None) -> dict:
    """Devuelve el evento si la firma es válida y reciente; si no, lanza SignatureError."""
    if not secret:
        raise SignatureError("falta el secreto del webhook")
    parts = dict(p.split("=", 1) for p in (header or "").split(",") if "=" in p)
    try:
        t = int(parts["t"])
    except (KeyError, ValueError):
        raise SignatureError("cabecera de firma inválida") from None
    sigs = [v for k, v in (p.split("=", 1) for p in header.split(",") if "=" in p) if k == "v1"]
    expected = hmac.new(secret.encode(), f"{t}.".encode() + payload, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, s) for s in sigs):
        raise SignatureError("firma no coincide")
    if abs((int(time.time()) if now is None else now) - t) > tolerance:
        raise SignatureError("firma vencida (posible repetición)")
    return json.loads(payload)


def household_key(email: str | None) -> str | None:
    if not email:
        return None
    return hashlib.sha256(email.strip().lower().encode()).hexdigest()[:16]


class Ledger:
    """Estado de las reservas derivado SOLO de eventos del procesador."""

    def __init__(self):
        self.seen: set[str] = set()
        self.sessions: dict[str, dict] = {}   # checkout session id → registro
        self.by_payment: dict[str, str] = {}  # payment_intent → session id
        self.rejected: list[str] = []

    def apply(self, event: dict) -> str:
        eid, etype = event.get("id"), event.get("type", "")
        if not eid:
            self.rejected.append("evento sin id")
            return "rejected"
        if eid in self.seen:
            return "duplicate_event"
        if event.get("livemode"):
            self.rejected.append(f"{eid}: livemode=true (cobros reales deshabilitados)")
            return "rejected_live"
        self.seen.add(eid)
        obj = (event.get("data") or {}).get("object") or {}
        if etype.startswith("checkout.session."):
            sid = obj.get("id")
            rec = self.sessions.setdefault(sid, {"status": "open", "household": None, "amount": 0, "refunded": 0,
                                                 "payment_intent": None, "utm_content": None})
            details = obj.get("customer_details") or {}
            rec["household"] = household_key(details.get("email") or obj.get("customer_email")) or rec["household"]
            rec["payment_intent"] = obj.get("payment_intent") or rec["payment_intent"]
            rec["utm_content"] = (obj.get("metadata") or {}).get("utm_content") or obj.get("client_reference_id") or rec["utm_content"]
            if rec["payment_intent"]:
                self.by_payment[rec["payment_intent"]] = sid
                orphan = self.sessions.pop("pi:" + rec["payment_intent"], None)  # fallo recibido antes que la sesión
                if orphan and rec["status"] == "open":
                    rec["status"] = orphan["status"]
            if etype in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
                if obj.get("payment_status") == "paid":
                    rec["status"], rec["amount"] = "paid", int(obj.get("amount_total") or 0)
                elif rec["status"] != "paid":
                    rec["status"] = "pending"
            elif etype == "checkout.session.async_payment_failed":
                rec["status"] = "failed"
            elif etype == "checkout.session.expired" and rec["status"] in ("open", "pending"):
                rec["status"] = "cancelled"
            return "applied"
        if etype == "payment_intent.payment_failed":
            sid = self.by_payment.get(obj.get("id"))
            if sid and self.sessions[sid]["status"] != "paid":
                self.sessions[sid]["status"] = "failed"
            else:
                self.sessions.setdefault("pi:" + str(obj.get("id")), {"status": "failed", "household": None, "amount": 0,
                                                                     "refunded": 0, "payment_intent": obj.get("id"), "utm_content": None})
            return "applied"
        if etype == "charge.refunded":
            sid = self.by_payment.get(obj.get("payment_intent"))
            if not sid:
                self.rejected.append(f"{eid}: reembolso de un pago desconocido")
                return "rejected"
            rec = self.sessions[sid]
            rec["refunded"] = int(obj.get("amount_refunded") or 0)
            if rec["refunded"] >= rec["amount"] > 0:
                rec["status"] = "refunded"
            return "applied"
        return "ignored"

    def status(self, session_id: str) -> str:
        """Estado para mostrar al adulto. «duplicate» = pago vigente de un hogar que ya tenía otro (se reembolsa)."""
        rec = self.sessions.get(session_id)
        if not rec:
            return "unknown"
        if rec["status"] == "paid" and rec["household"]:
            for sid, other in self.sessions.items():  # el orden de inserción es el orden de los eventos
                if other["status"] == "paid" and other["household"] == rec["household"]:
                    return "paid" if sid == session_id else "duplicate"
        return rec["status"]

    def summary(self, ad_spend_usd: float | None = None) -> dict:
        recs = list(self.sessions.values())
        paid = [r for r in recs if r["status"] == "paid"]
        households: dict[str, int] = {}
        for r in paid:
            households[r["household"] or "sin_correo"] = households.get(r["household"] or "sin_correo", 0) + 1
        verified = len([h for h in households if h != "sin_correo"])
        out = {
            "fuente": "eventos del procesador (Stripe), verificados; no parámetros de URL",
            "hogares_con_reserva_vigente": verified,
            "pagos_vigentes": len(paid),
            "pagos_duplicados_mismo_hogar": sum(n - 1 for h, n in households.items() if h != "sin_correo"),
            "reembolsados": sum(1 for r in recs if r["status"] == "refunded"),
            "fallidos": sum(1 for r in recs if r["status"] == "failed"),
            "cancelados_o_vencidos": sum(1 for r in recs if r["status"] == "cancelled"),
            "pendientes": sum(1 for r in recs if r["status"] in ("open", "pending")),
            "cobrado_test_usd": round(sum(r["amount"] for r in recs) / 100, 2),
            "reembolsado_test_usd": round(sum(r["refunded"] for r in recs) / 100, 2),
            "ingreso_reconocido_usd": 0.0,
            "nota_ingreso": "Las reservas son reembolsables: se registran como depósitos, no como ingresos.",
            "por_anuncio": {},
            "eventos_rechazados": len(self.rejected),
            "gate_vertical_slice_5_hogares": verified >= 5,
        }
        for r in paid:
            k = r["utm_content"] or "sin_utm"
            out["por_anuncio"][k] = out["por_anuncio"].get(k, 0) + 1
        if ad_spend_usd is not None:
            out["cac_por_hogar_usd"] = round(ad_spend_usd / verified, 2) if verified else None
        return out


def load_events(path: pathlib.Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    events = data.get("data", data) if isinstance(data, dict) else data
    return sorted(events, key=lambda e: e.get("created", 0))


def main(argv=None) -> int:
    args = (argv if argv is not None else sys.argv[1:])
    if not args:
        print(__doc__)
        return 2
    spend = float(args[1]) if len(args) > 1 else None
    led = Ledger()
    for e in load_events(pathlib.Path(args[0])):
        led.apply(e)
    print(json.dumps(led.summary(spend), ensure_ascii=False, indent=2))
    for r in led.rejected:
        print("rechazado:", r, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
