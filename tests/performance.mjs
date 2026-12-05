// Run only on the Linux validation runner.
import { chromium } from "playwright";
import lighthouse from "lighthouse";
import { launch } from "chrome-launcher";
import fs from "node:fs/promises";
const results = [];
for (let i = 0; i < 3; i++) {
  const chrome = await launch({
    chromePath: chromium.executablePath(),
    chromeFlags: ["--headless", "--no-sandbox", "--disable-dev-shm-usage"],
  });
  try {
    const { lhr } = await lighthouse("http://127.0.0.1:8080/superposition/", {
      port: chrome.port,
      output: "json",
      onlyCategories: ["performance"],
      logLevel: "error",
    });
    results.push({
      version: lhr.lighthouseVersion,
      score: lhr.categories.performance.score,
      lcp_ms: lhr.audits["largest-contentful-paint"].numericValue,
      cls: lhr.audits["cumulative-layout-shift"].numericValue,
      throttling: lhr.configSettings.throttlingMethod,
      formFactor: lhr.configSettings.formFactor,
    });
  } finally {
    await chrome.kill();
  }
}
await fs.writeFile(
  "browser-evidence/lighthouse.json",
  JSON.stringify(results, null, 2),
);
