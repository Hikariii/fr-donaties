// Locate the Playwright-managed Chrome binaries (installed with `npx playwright-core install chromium`).
const fs = require('fs');
const os = require('os');
const path = require('path');

const CACHE = path.join(os.homedir(), 'Library', 'Caches', 'ms-playwright');

function newest(prefix, rel) {
  if (!fs.existsSync(CACHE)) return null;
  const dirs = fs.readdirSync(CACHE)
    .filter((d) => d.startsWith(prefix + '-'))
    .sort((a, b) => Number(b.split('-').pop()) - Number(a.split('-').pop()));
  for (const d of dirs) {
    const p = path.join(CACHE, d, rel);
    if (fs.existsSync(p)) return p;
  }
  return null;
}

module.exports = {
  headed: () => newest('chromium', 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'),
  headless: () => newest('chromium_headless_shell', 'chrome-headless-shell-mac-arm64/chrome-headless-shell'),
};

if (require.main === module) console.log(module.exports[process.argv[2] || 'headed']() || '');
