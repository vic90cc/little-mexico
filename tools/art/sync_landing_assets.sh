#!/usr/bin/env bash
# Copia el arte (fuente: content/art) y el lead magnet a la landing estática.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$ROOT/apps/landing/assets/art"
cp -r "$ROOT/content/art/characters" "$ROOT/content/art/mockups" "$ROOT/content/art/vocab" "$ROOT/apps/landing/assets/art/"
if [ -f "$ROOT/business/lead_magnet/loteria-de-milo.pdf" ]; then
  cp "$ROOT/business/lead_magnet/loteria-de-milo.pdf" "$ROOT/apps/landing/assets/loteria-de-milo.pdf"
fi
echo "assets sincronizados"
