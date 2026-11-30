#!/usr/bin/env bash
# Publica la entrega (video y PDF) en un release de GitHub con enlace fijo:
#   https://github.com/edgarcoroneln/moka-project/releases/tag/entrega-practica-1
#
# También sube el modelo entregado (models/moka_cnn.pt y models/config.json, fuera de git) para que la app corra
# en otra computadora sin volver a entrenar.
#
# Si el release no existe, lo crea sobre la punta de main; si ya existe, reemplaza los archivos.
# Los archivos se suben con nombre fijo (moka_video.<ext> y Moka_reporte.pdf) para que sus enlaces no cambien.
# Un release acepta archivos de hasta 2 GB; el video no va al repositorio (límite de 100 MB por archivo).
#
# Uso:
#   scripts/publicar_entrega.sh <video.mov|mp4> <reporte.pdf>
set -euo pipefail

ETIQUETA="entrega-practica-1"
TITULO="Entrega de la Práctica 1: Moka"

video="${1:?Falta el video (mov o mp4)}"
pdf="${2:?Falta el PDF del reporte}"
for f in "$video" "$pdf"; do
  [[ -f "$f" ]] || { echo "No existe: $f" >&2; exit 1; }
done
ext="${video##*.}"; ext="$(echo "$ext" | tr '[:upper:]' '[:lower:]')"
[[ "$ext" == "mov" || "$ext" == "mp4" ]] || { echo "El video debe ser .mov o .mp4" >&2; exit 1; }
[[ "$ext" == "mov" ]] || echo "Aviso: el README enlaza moka_video.mov; con .$ext cambia ese enlace." >&2
[[ "${pdf##*.}" == "pdf" ]] || { echo "El reporte debe ser .pdf" >&2; exit 1; }
tam=$(stat -f%z "$video" 2>/dev/null || stat -c%s "$video")
(( tam < 2000000000 )) || { echo "El video pesa más de 2 GB: expórtalo a 1080p en QuickTime" >&2; exit 1; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
cp "$video" "$tmp/moka_video.$ext"
cp "$pdf" "$tmp/Moka_reporte.pdf"
raiz="$(cd "$(dirname "$0")/.." && pwd)"
for f in moka_cnn.pt config.json; do
  [[ -f "$raiz/models/$f" ]] || { echo "Falta models/$f" >&2; exit 1; }
done
archivos=("$tmp/moka_video.$ext" "$tmp/Moka_reporte.pdf" "$raiz/models/moka_cnn.pt" "$raiz/models/config.json")

notas="Práctica 1 de ITI5513 Inteligencia Artificial (Universidad Anáhuac).

- **Video** (3 a 5 minutos): \`moka_video.$ext\`, abajo en *Assets*.
- **Reporte** (PDF): \`Moka_reporte.pdf\`, abajo en *Assets*.
- **Modelo entregado**: \`moka_cnn.pt\` y \`config.json\` (van en \`models/\`; con ellos corre la app sin entrenar).
- **Código**: este repositorio; ver el README para correr la app (\`uv run python app/app.py\`)."

if gh release view "$ETIQUETA" >/dev/null 2>&1; then
  gh release upload "$ETIQUETA" "${archivos[@]}" --clobber
else
  gh release create "$ETIQUETA" "${archivos[@]}" \
    --target main --title "$TITULO" --notes "$notas"
fi

repo="$(gh repo view --json url -q .url)"
echo "Release: $repo/releases/tag/$ETIQUETA"
echo "Video:   $repo/releases/download/$ETIQUETA/moka_video.$ext"
echo "PDF:     $repo/releases/download/$ETIQUETA/Moka_reporte.pdf"
