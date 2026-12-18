// Shared settings for all steps. Override with environment variables, never edit per task.
const os = require('os');
const fs = require('fs');
const path = require('path');

const WORK_DIR = process.env.FR_WORK_DIR || path.join(os.homedir(), '.cache', 'forerunner-website');
fs.mkdirSync(WORK_DIR, { recursive: true });

module.exports = {
  // Squarespace admin origin (the editor and the Pages panel live here)
  admin: process.env.FR_ADMIN || 'https://sjoerd-vannoort-cmlt.squarespace.com',
  // Public site
  site: 'https://www.forerunner.nl',
  // Chrome DevTools port of the browser started by start.sh
  cdp: process.env.FR_CDP || 'http://127.0.0.1:9333',
  // The one global footer section; a save is refused when the page shows anything else outside <main>
  footerSectionId: process.env.FR_FOOTER_ID || '68dcf3f354575a8b1381c88b',
  // Browser UA for public checks with curl or fetch
  userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36',
  workDir: WORK_DIR,
  // Path of a working file (screenshot, json) in the work dir
  out: (name) => path.join(WORK_DIR, name),
};
