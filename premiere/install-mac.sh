#!/bin/bash
# FreeCap - install the Premiere Pro panel (macOS).
# Symlinks the panel into Adobe's CEP extensions folder and enables debug mode
# so the unsigned panel loads. Run once, then restart Premiere.
set -e

EXT_DIR="$HOME/Library/Application Support/Adobe/CEP/extensions"
SRC="$(cd "$(dirname "$0")" && pwd)"
LINK="$EXT_DIR/com.unholy.freecap"

mkdir -p "$EXT_DIR"
rm -rf "$LINK"
ln -sfn "$SRC" "$LINK"

# unsigned panels need PlayerDebugMode on every CSXS version Premiere might use
for v in 10 11 12; do
  defaults write com.adobe.CSXS.$v PlayerDebugMode 1
done

echo "FreeCap panel installed: $LINK -> $SRC"
echo
echo "Next steps:"
echo "  1. pip3 install faster-whisper   (if you haven't yet)"
echo "  2. Restart Premiere Pro"
echo "  3. Window > Extensions > FreeCap"
