#!/usr/bin/env bash
# Print the paper and the slides to PDF with headless Chrome.
# A local web server is used because Chrome does not load fonts from file:// pages.
# Usage: tools/build-pdf.sh   (run from anywhere)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHROME="${CHROME:-$(command -v google-chrome || command -v chromium || command -v chromium-browser)}"
PORT="${PORT:-$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')}"
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT" >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT
for _ in $(seq 20); do curl -s -o /dev/null "http://127.0.0.1:$PORT/" && break; sleep 0.3; done
kill -0 $SERVER 2>/dev/null || { echo "web server did not start"; exit 1; }
print() {
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
    --virtual-time-budget=15000 --run-all-compositor-stages-before-draw \
    --print-to-pdf="$ROOT/$2" "http://127.0.0.1:$PORT/$1" 2>/dev/null
  echo "wrote $2"
}
print "paper/index.html" "paper/paper.pdf"
print "slides/index.html" "slides/slides.pdf"
