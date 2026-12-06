import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { chromium, firefox, webkit } from "playwright";

const scores = JSON.parse(await readFile("evidence/v02/historical.json"));
const root = "http://127.0.0.1:8080/superposition/";
const results = [];
for (const [name, engine] of Object.entries({ chromium, firefox, webkit })) {
  const browser = await engine.launch();
  try {
    for (const width of [390, 1280]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      async function go(hash, text) {
        await page.goto(root + "#" + hash);
        await page
          .locator("#display")
          .getByText(text, { exact: false })
          .first()
          .waitFor();
      }
      await go("split", "13.36%");
      await page.getByText("Inspect each evolution step").click();
      await page.locator("#control-measure").selectOption("Every step");
      assert.match(await page.locator("#display").innerText(), /55.37%/);
      await go("map?o=0.7&d=0.6", "Resonant companion");
      const pair = page.locator("#display table tbody tr");
      assert.ok(
        Math.abs(
          Number(await pair.nth(0).locator("td").last().innerText()) -
            Number(await pair.nth(1).locator("td").last().innerText()),
        ) < 1e-10,
      );
      await go("observe?eta=0&horizon=5", "Intermediate measurements");
      assert.match(await page.locator("#display").innerText(), /0\.500000/);
      await page.getByRole("button", { name: "Append Bear" }).click();
      assert.equal(await page.locator("#control-history").inputValue(), "BDBD");
      await go("forecast?edition=v02", "Constant 50%");
      await page.locator("#control-series").selectOption("US-equity");
      await page.locator("#control-distance").selectOption("Middle");
      const expected = scores["US-equity-1"].scores.find(
        (r) => r.model === "Instrument" && r.h === 2,
      );
      assert.ok(
        (await page.locator("#display").innerText()).includes(
          expected.logloss.toFixed(6),
        ),
      );
      await page.getByText("Inspect an individual forecast").click();
      await page.getByLabel("Forecast origin").waitFor();
      await page.getByLabel("Forecast origin").focus();
      await page.getByLabel("Forecast origin").press("End");
      assert.match(
        await page.locator("#origin-record").innerText(),
        /target 2015-12-31/,
      );
      await go(
        "uncertainty?series=JPY&lag=5&distance=Farthest",
        "Multiplicity sensitivity",
      );
      assert.ok(
        (await page.locator("#display").innerText()).includes(
          scores["JPY-5"].uncertainty[2].delta.toFixed(6),
        ),
      );
      await page.locator("#control-platform").selectOption("Linux");
      await page.locator("#control-series").selectOption("GBP");
      await page.locator("#control-lag").selectOption("1");
      await page.locator("#control-distance").selectOption("Nearest");
      assert.match(
        await page.locator("#display").innerText(),
        /-0.001321 to -0.000029/,
      );
      await page.getByText("Inspect optimizer starts").click();
      await page.getByRole("link", { name: "Open the v0.1 study" }).click();
      await page.locator("#control-dataset").waitFor();
      assert.equal(
        await page.evaluate(
          () => document.documentElement.scrollWidth > innerWidth,
        ),
        false,
      );
      await go("optimizer", "accepted optimizer iterates");
      await page.locator("#control-method").selectOption("Stable SLSQP");
      await page.locator("#control-start").selectOption("3");
      await page.getByText("Inspect recorded iterates").click();
      assert.ok((await page.locator("#display details tbody tr").count()) > 2);
      await go("engine", "160-digit diagonal recurrence");
      assert.match(
        await page.locator("#display").innerText(),
        /284.71099669130/,
      );
      await page.locator("#control-platform").selectOption("Linux");
      await go("map?view=profile", "Lowest training NLL");
      await page.locator("#control-grid").focus();
      await page.locator("#control-grid").press("End");
      await go("forecast?asset=BTC", "Frozen 2025 evaluation");
      await page.locator("#control-platform").selectOption("Linux");
      const fresh = JSON.parse(
        await readFile("evidence/v03/linux/historical.json"),
      );
      assert.ok(
        (await page.locator("#display").innerText()).includes(
          fresh.BTC.delta.toFixed(7),
        ),
      );
      assert.equal(
        await page.evaluate(
          () => document.documentElement.scrollWidth > innerWidth,
        ),
        false,
      );
      await go("optimizer?view=budget", "Computational budget and convergence");
      await page.locator("#control-axis").selectOption("Seconds");
      await page.locator("#control-states").selectOption("0");
      await page.locator("#control-budget").selectOption("ms10");
      assert.match(await page.locator("#display").innerText(), /L-BFGS-B/);
      await go(
        "optimizer?view=words",
        "Predictive equivalence across observable words",
      );
      await page.locator("#control-word").selectOption("1011");
      const projection = JSON.parse(
        await readFile("evidence/v04/macos/projection.json"),
      );
      assert.ok(
        (await page.locator("#display").innerText()).includes(
          projection.strong.Oracle.depth4[11].toFixed(7),
        ),
      );
      await go("engine?view=factor", "Numerical stability by representation");
      await page
        .locator("#control-scenario")
        .selectOption("impossible after reset");
      assert.match(await page.locator("#display").innerText(), /Infinity/);
      await go("forecast?view=eth", "Frozen ETH evaluation");
      assert.match(
        await page.locator("#display").innerText(),
        /180 common targets/,
      );
      assert.equal(
        await page.evaluate(
          () => document.documentElement.scrollWidth > innerWidth,
        ),
        false,
      );
      assert.deepEqual(errors, []);
      results.push({
        name,
        version: browser.version(),
        width,
        routes: [
          "split",
          "map",
          "observe",
          "forecast",
          "uncertainty",
          "optimizer",
          "engine",
          "v0.4 budget, word, factor and historical views",
        ],
        errors,
      });
      await page.close();
    }
  } finally {
    await browser.close();
  }
}
await writeFile("browser-review.json", JSON.stringify(results, null, 2) + "\n");
console.log(results);
