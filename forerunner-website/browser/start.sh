#!/bin/zsh
# Start the headed Chrome that all steps connect to (CDP on 127.0.0.1:9333).
# The owner logs in to Squarespace (and Google, Bing, Ahrefs) in this window. Never type in a login form.
# The profile keeps the sessions; it lives in the work dir, not in /tmp, so a reboot does not log you out.
#   browser/start.sh [start-url]
set -e
HERE=${0:A:h}
WORK=${FR_WORK_DIR:-$HOME/.cache/forerunner-website}
mkdir -p "$WORK/profile" "$WORK/windows"
if curl -s -m 2 http://127.0.0.1:9333/json/version >/dev/null; then
  echo "Browser already running on port 9333"; exit 0
fi
CHROME=$(node "$HERE/lib/chrome.js" headed)
if [ -z "$CHROME" ]; then
  echo "No Chrome for Testing found. Run: (cd $HERE && npm install && npx playwright-core install chromium chromium-headless-shell)"; exit 1
fi
URL=${1:-https://sjoerd-vannoort-cmlt.squarespace.com/config/pages}
# caffeinate keeps the Mac awake while the browser runs; a locked screen still stops the browser.
nohup caffeinate -dis "$CHROME" --remote-debugging-port=9333 --remote-debugging-address=127.0.0.1 \
  --user-data-dir="$WORK/profile" --no-first-run --no-default-browser-check \
  --window-size=1440,1000 "$URL" >"$WORK/chrome.log" 2>&1 &
for i in {1..20}; do
  sleep 0.5
  curl -s -m 1 http://127.0.0.1:9333/json/version >/dev/null && { echo "Browser started (log: $WORK/chrome.log). Ask the owner to log in."; exit 0; }
done
echo "Browser did not answer on 9333; see $WORK/chrome.log"; exit 1
