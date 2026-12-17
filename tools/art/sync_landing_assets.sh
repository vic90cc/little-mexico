#!/usr/bin/env bash
# Sincroniza el arte con la landing desde el manifiesto (D-022) y copia el lead magnet.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
python3 "$ROOT/tools/art/assets.py" sync
if [ -f "$ROOT/business/lead_magnet/loteria-de-milo.pdf" ]; then
  cp "$ROOT/business/lead_magnet/loteria-de-milo.pdf" "$ROOT/apps/landing/assets/loteria-de-milo.pdf"
fi
echo "assets sincronizados"
