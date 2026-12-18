#!/usr/bin/env python3
"""Registro de reservas de US$5 confirmado por el PROCESADOR (Stripe), no por la URL (D-028).

- Verifica la firma de los webhooks de Stripe (cabecera `Stripe-Signature: t=…,v1=…`, HMAC-SHA256 de "t.payload").
- Aplica eventos de forma idempotente (el mismo `event.id` dos veces no cuenta dos veces).
- **Rechaza eventos `livemode: true`** salvo con `--allow-live` (solo tras la aprobación A5, la revisión legal y fiscal,
  los términos bilingües y la política de reembolso; docs/RESERVATIONS_LIVE.md).
- Distingue el ORIGEN de cada reserva: simulación local (servidor de prueba), Stripe en modo test o Stripe live.
- Clasifica (D-034): independiente verificada · conocida (lista privada) · prueba · duplicada · reembolsada · fallida/cancelada.
  Solo las independientes, live, vigentes y no duplicadas cuentan para el gate de 5 hogares.
- Calcula la fecha límite de reembolso (catalog.json → reservation.refund_deadline_days) y avisa de las que vencen.
- Agrupa por hogar con un hash del correo del pagador (el correo nunca se guarda ni se imprime).
- Las reservas reembolsables NO son ingresos: `revenue_recognized_usd` siempre es 0 en esta fase.

Uso (conciliación con eventos exportados de Stripe por el fundador; ver docs/STRIPE_TEST_MODE.md §3):
  python3 tools/reservations/stripe_ledger.py private/stripe/*.json [--spend-usd 28.7] [--known private/known.txt] [--allow-live]
  --known: archivo privado (nunca en git) con un correo o un hash por línea: familia, amistades y el propio fundador.
Imprime solo agregados (sin correos).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import pathlib
import sys
import time

DAY = 86400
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

    def __init__(self, allow_live: bool = False, known: set[str] | None = None, deadline_days: int = 120):
        self.allow_live = allow_live
        self.known = set(known or ())        # hashes de hogar conocidos (household_key)
        self.deadline_days = deadline_days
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
        if event.get("livemode") and not self.allow_live:
            self.rejected.append(f"{eid}: livemode=true (cobros reales deshabilitados)")
            return "rejected_live"
        self.seen.add(eid)
        origin = "simulacion_local" if event.get("x_source") == "local_simulation" else ("stripe_live" if event.get("livemode") else "stripe_test")
        obj = (event.get("data") or {}).get("object") or {}
        if etype.startswith("checkout.session."):
            sid = obj.get("id")
            rec = self.sessions.setdefault(sid, {"status": "open", "household": None, "amount": 0, "refunded": 0,
                                                 "payment_intent": None, "utm_content": None, "lang": None,
                                                 "origin": origin, "created": None})
            rec["origin"] = origin
            if rec.get("created") is None:
                rec["created"] = obj.get("created", event.get("created"))
            details = obj.get("customer_details") or {}
            _em = (details.get("email") or obj.get("customer_email") or "").strip().lower()
            if _em.endswith("@example.com") or _em.endswith(".test"):
                rec["test_email"] = True   # correos de prueba: nunca cuentan (D-038); no se guarda el correo
            rec["household"] = household_key(details.get("email") or obj.get("customer_email")) or rec["household"]
            rec["payment_intent"] = obj.get("payment_intent") or rec["payment_intent"]
            ref = (obj.get("metadata") or {}).get("utm_content") or obj.get("client_reference_id")
            if ref:
                utm, _, lang = str(ref).partition("__")  # la landing envía <utm_content>__<lang>
                rec["utm_content"], rec["lang"] = utm or rec["utm_content"], (lang or rec.get("lang"))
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
                                                                     "refunded": 0, "payment_intent": obj.get("id"), "utm_content": None,
                                                                     "lang": None, "origin": origin, "created": event.get("created")})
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

    def classify(self, session_id: str) -> str:
        """Categoría para el conteo (D-034): independiente · conocido · prueba · duplicado · reembolsado · fallido · cancelado · pendiente."""
        rec = self.sessions[session_id]
        st = self.status(session_id)
        if st in ("refunded", "failed", "cancelled"):
            return {"refunded": "reembolsado", "failed": "fallido", "cancelled": "cancelado"}[st]
        if st in ("open", "pending", "unknown"):
            return "pendiente"
        if st == "duplicate":
            return "duplicado"
        if rec["household"] in self.known:
            return "conocido"
        ref = str(rec.get("utm_content") or "")
        if rec["origin"] != "stripe_live" or rec.get("test_email") or ref.startswith(("QA-", "prueba")):
            return "prueba"   # modo test, simulación, correo de prueba o referencia QA-/prueba (D-038)
        return "independiente" if rec["household"] else "sin_correo"

    def deadlines(self, now: int | None = None) -> dict:
        now = int(time.time()) if now is None else now
        due_soon, overdue = 0, 0
        for sid, rec in self.sessions.items():
            if self.status(sid) not in ("paid", "duplicate") or rec.get("created") is None:
                continue
            left = rec["created"] + self.deadline_days * DAY - now
            overdue += left < 0
            due_soon += 0 <= left < 14 * DAY
        return {"plazo_reembolso_dias": self.deadline_days, "por_vencer_14_dias": due_soon, "vencidas_sin_reembolso": overdue}

    def summary(self, ad_spend_usd: float | None = None, now: int | None = None) -> dict:
        recs = list(self.sessions.values())
        paid = [r for r in recs if r["status"] == "paid"]
        households: dict[str, int] = {}
        for r in paid:
            households[r["household"] or "sin_correo"] = households.get(r["household"] or "sin_correo", 0) + 1
        verified = len([h for h in households if h != "sin_correo"])
        cats: dict[str, int] = {}
        for sid in self.sessions:
            k = self.classify(sid)
            cats[k] = cats.get(k, 0) + 1
        independent = cats.get("independiente", 0)
        origins: dict[str, int] = {}
        for r in recs:
            origins[r.get("origin", "stripe_test")] = origins.get(r.get("origin", "stripe_test"), 0) + 1
        out = {
            "fuente": "eventos del procesador (Stripe), verificados; no parámetros de URL",
            "origen": origins,
            "clasificacion": cats,
            "hogares_independientes_verificados": independent,
            "hogares_con_reserva_vigente": verified,
            "pagos_vigentes": len(paid),
            "pagos_duplicados_mismo_hogar": sum(n - 1 for h, n in households.items() if h != "sin_correo"),
            "reembolsados": sum(1 for r in recs if r["status"] == "refunded"),
            "fallidos": sum(1 for r in recs if r["status"] == "failed"),
            "cancelados_o_vencidos": sum(1 for r in recs if r["status"] == "cancelled"),
            "pendientes": sum(1 for r in recs if r["status"] in ("open", "pending")),
            "cobrado_test_usd": round(sum(r["amount"] for r in recs if r.get("origin") != "stripe_live") / 100, 2),
            "reembolsado_test_usd": round(sum(r["refunded"] for r in recs if r.get("origin") != "stripe_live") / 100, 2),
            "depositos_live_vigentes_usd": round(sum(r["amount"] - r["refunded"] for r in paid if r.get("origin") == "stripe_live") / 100, 2),
            "ingreso_reconocido_usd": 0.0,
            "nota_ingreso": "Las reservas son reembolsables: se registran como depósitos, no como ingresos.",
            "por_anuncio": {},
            "por_idioma": {},
            "reembolsos": self.deadlines(now),
            "eventos_rechazados": len(self.rejected),
            "gate_vertical_slice_5_hogares": independent >= 5,
            "nota_gate": "Solo cuentan hogares independientes: Stripe live, vigentes, sin duplicados, fuera de la lista de conocidos.",
        }
        out["por_anuncio_independientes"] = {}
        for sid, r in self.sessions.items():
            if self.status(sid) != "paid":
                continue
            k = r["utm_content"] or "sin_utm"
            out["por_anuncio"][k] = out["por_anuncio"].get(k, 0) + 1
            lg = r.get("lang") or "sin_idioma"
            out["por_idioma"][lg] = out["por_idioma"].get(lg, 0) + 1
            if self.classify(sid) == "independiente":
                out["por_anuncio_independientes"][k] = out["por_anuncio_independientes"].get(k, 0) + 1
        # Embudo y dinero (D-038). Solo Stripe LIVE cuenta como comercial; test y simulaciones quedan fuera.
        live = [r for r in recs if r.get("origin") == "stripe_live"]
        live_charged = [r for r in live if r["status"] in ("paid", "refunded")]
        gross = sum(r["amount"] for r in live_charged) / 100
        refunded = sum(r["refunded"] for r in live_charged) / 100
        fees = sum(0.029 * r["amount"] / 100 + 0.30 for r in live_charged)  # ESTIMACIÓN: tarifa EUA 2.9% + US$0.30; Stripe no devuelve la comisión al reembolsar
        out["embudo_live"] = {
            "reservas_iniciadas_clics_en_cta": len(live),   # cada clic en el CTA abre una sesión de checkout en Stripe
            "pagos_confirmados": len(live_charged),
            "familias_unicas_que_pagaron": independent,
            "ingreso_bruto_usd": round(gross, 2),
            "reembolsado_usd": round(refunded, 2),
            "comisiones_stripe_estimadas_usd": round(fees, 2),
            "neto_estimado_usd": round(gross - refunded - fees, 2),
            "nota": "Bruto/neto de depósitos reembolsables, no ingreso reconocido. Comisiones = ESTIMACIÓN; la cifra real está en Stripe → Balance.",
        }
        if ad_spend_usd is not None:
            out["cac_por_hogar_usd"] = round(ad_spend_usd / independent, 2) if independent else None
            out["cpa_por_pago_usd"] = round(ad_spend_usd / len(live_charged), 2) if live_charged else None
        return out


def load_known(path: pathlib.Path) -> set[str]:
    """Correos o hashes (uno por línea). Los correos se convierten a hash en memoria y nunca se imprimen."""
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.add(household_key(line) if "@" in line else line.lower())
    return out


def load_events(path: pathlib.Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    events = data.get("data", data) if isinstance(data, dict) else data
    return sorted(events, key=lambda e: e.get("created", 0))


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=pathlib.Path, help="exportaciones JSON de eventos (lista o {data: [...]})")
    ap.add_argument("--spend-usd", type=float, default=None, help="gasto en anuncios (USD) para el CAC")
    ap.add_argument("--known", type=pathlib.Path, default=None, help="lista privada de conocidos (correo o hash por línea)")
    ap.add_argument("--allow-live", action="store_true", help="acepta eventos livemode (solo con A5 aprobada)")
    a = ap.parse_args(argv)
    try:
        days = json.loads((pathlib.Path(__file__).resolve().parents[2] / "business/catalog/catalog.json").read_text(encoding="utf-8"))["reservation"]["refund_deadline_days"]
    except (OSError, KeyError, ValueError):
        days = 120
    led = Ledger(allow_live=a.allow_live, known=load_known(a.known) if a.known else set(), deadline_days=days)
    events = {}
    for f in a.files:
        for e in load_events(f):
            events.setdefault(e.get("id"), e)  # las exportaciones semanales se solapan: idempotente por id
    for e in sorted(events.values(), key=lambda e: e.get("created", 0)):
        led.apply(e)
    print(json.dumps(led.summary(a.spend_usd), ensure_ascii=False, indent=2))
    for r in led.rejected:
        print("rechazado:", r, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
