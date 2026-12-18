// Headless browser for PUBLIC-site checks (no login). In a step:
//   const { launchHeadless } = require('./lib/headless.js'); const b = await launchHeadless();
// Uses the headless shell that matches playwright-core; falls back to the newest one installed.
const { chromium } = require('playwright-core');
const chrome = require('./chrome.js');

exports.chromium = chromium;
exports.launchHeadless = () =>
  chromium.launch({ headless: true }).catch(() => chromium.launch({ headless: true, executablePath: chrome.headless() }));
