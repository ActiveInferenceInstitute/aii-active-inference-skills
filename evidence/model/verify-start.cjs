const assert = require("node:assert/strict");
const { readFile } = require("node:fs/promises");
const { chromium } = require("playwright");

async function main() {
  if (process.argv.length !== 3) {
    throw new Error("Usage: node verify-start.cjs /path/to/Start/examples/vfe/vfe-compiled.html");
  }

  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || undefined,
  });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.route(/^https?:/, (route) => route.abort());
    await page.setContent(await readFile(process.argv[2], "utf8"));
    await page.getByRole("heading", { name: "Variational Free Energy: Perception" }).waitFor();
    await page.getByRole("button", { name: /All Parameters/ }).click();
    const parameterPanel = page.getByRole("button", { name: /All Parameters/ }).locator("..");
    const sensoryPanel = page.getByRole("button", { name: /Sensory Input/ }).locator("..");
    const [observation, sensoryPrecision] = await sensoryPanel.getByRole("slider").all();
    const [priorMean, priorPrecision] = await page
      .getByRole("button", { name: /Prior Beliefs/ })
      .locator("..")
      .getByRole("slider")
      .all();
    assert.equal(await observation.inputValue(), "2");
    assert.equal(await priorMean.inputValue(), "0");
    assert.equal(await priorPrecision.inputValue(), "1");
    assert.equal(await sensoryPrecision.inputValue(), "2");

    async function read() {
      const text = await parameterPanel.innerText();
      const result = {};
      for (const [key, label] of [
        ["mean", "μᵩ"],
        ["sd", "σᵩ"],
        ["free_energy", "F"],
        ["surprise", "Surprise"],
      ]) {
        const match = text.match(new RegExp(`(?:^|\\n)${label} = ([0-9.]+)`));
        assert.ok(match, `Missing ${label} in model parameters`);
        result[key] = Number(match[1]);
      }
      return result;
    }

    const baseline = await read();
    await sensoryPrecision.fill("4");
    const higherPrecision = await read();
    await sensoryPrecision.fill("2");
    await page.getByRole("button", { name: /Manual Exploration/ }).click();
    await page.getByRole("checkbox", { name: "Override optimal belief" }).check();
    const shiftedBelief = await read();

    const close = (actual, expected) => {
      assert.ok(Math.abs(actual - expected) <= 0.0001, `${actual} differs from ${expected}`);
    };
    close(baseline.mean, 4 / 3);
    close(baseline.sd, 1 / Math.sqrt(3));
    close(higherPrecision.mean, 8 / 5);
    close(higherPrecision.sd, 1 / Math.sqrt(5));
    close(baseline.free_energy, baseline.surprise);
    close(higherPrecision.free_energy, higherPrecision.surprise);
    close(shiftedBelief.mean, 1);
    close(shiftedBelief.sd, baseline.sd);
    close(shiftedBelief.surprise, baseline.surprise);
    close(shiftedBelief.free_energy - shiftedBelief.surprise, 1 / 6);
    // The simulator can run offline even if its optional CDN styling is unavailable.
    assert.deepEqual(errors.filter((message) => message !== "tailwind is not defined"), []);
    console.log(JSON.stringify({
      baseline,
      higher_precision: higherPrecision,
      shifted_belief: shiftedBelief,
      page_warnings: errors,
    }, null, 2));
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
