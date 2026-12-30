#!/usr/bin/env bash
# Açık kaynak tasarım paketlerini ve Python bağımlılıklarını beceriye özel klasöre kurar (sürümler sabittir).
# Sistem Python'una dokunmaz. Tekrar çalıştırmak zararsızdır.
set -euo pipefail
D="${EDUMAT_HOME:-$HOME/.cache/educational-materials}"
for k in node npm python3; do command -v "$k" >/dev/null || { echo "HATA: $k bulunamadı; önce kurun (Node.js 20+ ve Python 3.10+)." >&2; exit 1; }; done
mkdir -p "$D"; cd "$D"
if [ ! -f .ok-2 ]; then
  [ -f package.json ] || echo '{"name":"educational-materials-assets","private":true}' > package.json
  npm i --no-audit --no-fund --silent --ignore-scripts \
    @ibm/plex-sans@2.0.0 \
    @carbon/colors@11.64.0 @carbon/pictograms@12.90.0 @carbon/charts@1.27.28 \
    katex@0.19.5 vega@6.4.6 vega-lite@6.5.0 openmoji@17.0.0 world-atlas@2.0.2
  if ! python3 -c 'import playwright, pypdfium2, pypdf, PIL' 2>/dev/null; then
    python3 -m pip install -q --disable-pip-version-check --upgrade --target "$D/py" playwright pypdfium2 pypdf pillow
  fi
  touch .ok-2
fi
echo "hazır: $D"
