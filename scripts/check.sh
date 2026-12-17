#!/usr/bin/env bash
# Verificación completa: regenera derivados y ejecuta todas las pruebas.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/art/assets.py check
python3 tools/landing/build_catalog_js.py
git diff --quiet -- apps/landing/catalog.js 2>/dev/null || echo "AVISO: catalog.js cambió; revisa y haz commit"
python3 tools/campaign/build_campaign.py   # LA14: valida campaign.json (fuente única, D-035) y regenera CONFIG.md y derivados
python3 tools/reservations/evidence_test_mode.py   # reserva en modo test: 10 flujos confirmados por eventos del procesador (D-028)
python3 -m pytest -q tests/python
node --test tests/landing/*.test.js
python3 business/analytics/analyze.py
python3 business/finops/scenarios.py >/dev/null
if command -v dart >/dev/null 2>&1; then
  (cd packages/little_commerce && dart pub get >/dev/null && dart analyze && dart test)
else
  echo "AVISO: dart no está instalado; se omiten las pruebas de packages/little_commerce"
fi
python3 tools/muse/build_kit.py >/dev/null && echo "MUSE_CAMPAIGN_KIT armado en dist/"
python3 tools/muse/build_la14_kit.py   # kit ligero y definitivo de LA14 (D-035)
