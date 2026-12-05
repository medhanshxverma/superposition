import { chromium } from "playwright";
import AxeBuilder from "@axe-core/playwright";
import assert from "node:assert/strict";
import fs from "node:fs/promises";
const root = process.env.SITE_URL || "http://127.0.0.1:8080/superposition/";
const dir = "browser-evidence";
await fs.mkdir(dir, { recursive: true });
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext();
const page = await context.newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
const layouts = [],
  routes = [],
  axe = [],
  timing = [];
const ids = [
  "physics",
  "split",
  "observe",
  "phase",
  "noise",
  "map",
  "optimizer",
  "ensemble",
  "tomography",
  "circuits",
  "regime",
  "timeline",
  "forecast",
  "uncertainty",
  "three",
  "time",
  "engine",
  "archive",
  "notebook",
];
try {
  for (const width of [320, 390, 768, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: width < 600 ? 844 : 940 });
    await page.goto(root);
    await page.locator("#hero-sphere svg").waitFor();
    await page.evaluate(() => document.fonts.ready);
    for (const light of [false, true]) {
      await page.evaluate((light) => {
        if (document.documentElement.classList.contains("light") !== light)
          document.querySelector("#theme").click();
      }, light);
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      );
      layouts.push({ width, light, overflow });
      assert.equal(overflow, false, "Home overflow " + width);
      if ([390, 1440].includes(width))
        await page.screenshot({
          path:
            dir +
            "/home-" +
            width +
            "-" +
            (light ? "quartz" : "obsidian") +
            ".png",
          fullPage: true,
        });
    }
  }
  await page.locator("#theme").click();
  await page.setViewportSize({ width: 1440, height: 940 });
  await page.locator("#play").click();
  await page.waitForTimeout(650);
  await page.locator("#play").click();
  await page.locator("#reset").click();
  assert.equal(await page.locator("#hero-step").inputValue(), "0");
  await page.keyboard.press("Control+k");
  await page.locator("#search").fill("Split");
  await page.locator("#choices a").first().click();
  await page.locator("#display table").first().waitFor();
  for (const id of ids) {
    await page.goto(root + "#" + id);
    await page.waitForFunction(
      () =>
        document.querySelector("#workspace").hidden === false &&
        document.querySelector("#display").innerText.length > 6 &&
        !document
          .querySelector("#display")
          .innerText.includes("Loading instrument"),
    );
    await page.waitForFunction((id) => location.hash === "#" + id, id);
    const content = await page.locator("#display").innerText();
    assert.ok(
      !content.includes("could not load") && !content.includes("NaN"),
      id,
    );
    routes.push(id);
    if (id === "split") {
      assert.ok(content.includes("13.36%") && content.includes("28.07%"));
      await page.screenshot({
        path: dir + "/split-desktop.png",
        fullPage: true,
      });
      await page.getByRole("button", { name: "Save experiment" }).click();
    }
    if (id === "observe") {
      const before = await page.locator("#control-history").inputValue();
      await page.getByText("Append Bear", { exact: true }).click();
      assert.equal(
        await page.locator("#control-history").inputValue(),
        before + "D",
      );
    }
    if (id === "notebook") {
      for (const type of ["JSON", "CSV", "SVG", "Markdown"]) {
        const dl = page.waitForEvent("download");
        await page.getByText("Export " + type, { exact: true }).click();
        assert.ok((await dl).suggestedFilename().startsWith("superposition-"));
      }
      await page.getByText("Restore configuration", { exact: true }).click();
      assert.ok(page.url().includes("#split?"));
    }
  }
  for (const id of [
    "overview",
    "physics",
    "split",
    "observe",
    "map",
    "forecast",
    "archive",
  ]) {
    await page.goto(root + "#" + id);
    await page.waitForTimeout(300);
    const findings = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      .analyze();
    axe.push({
      id,
      violations: findings.violations.map((v) => ({
        id: v.id,
        impact: v.impact,
        nodes: v.nodes.map((n) => n.target),
      })),
    });
    await page.setViewportSize({ width: 320, height: 800 });
    assert.equal(
      await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      ),
      false,
      "Small viewport overflow " + id,
    );
    await page.setViewportSize({ width: 1440, height: 940 });
  }
  for (let i = 0; i < 3; i++) {
    await page.goto(root);
    await page.locator("#hero-sphere svg").waitFor();
    const measure = await page.evaluate(() => {
      const start = performance.now();
      let s = document.querySelector("#hero-step");
      s.value = 5;
      s.dispatchEvent(new Event("input"));
      return {
        domContentLoaded:
          performance.getEntriesByType("navigation")[0]
            .domContentLoadedEventEnd,
        slider_update_ms: performance.now() - start,
      };
    });
    timing.push(measure);
  }
  await page.goto(root + "paper.html");
  assert.ok((await page.locator("math").count()) > 0);
  assert.ok((await page.request.get(root + "working-paper.pdf")).ok());
  assert.deepEqual(errors, []);
  console.log("Browser checks passed", layouts.length, routes.length);
} finally {
  await fs.writeFile(
    dir + "/report.json",
    JSON.stringify(
      { browser: browser.version(), layouts, routes, axe, timing, errors },
      null,
      2,
    ),
  );
  await browser.close();
}
