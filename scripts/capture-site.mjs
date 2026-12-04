import fs from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const browser = await chromium.launch({
  headless: true,
  executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
});

const qaDirectory = fileURLToPath(new URL("../research/qa/", import.meta.url));
await fs.mkdir(qaDirectory, { recursive: true });

for (const capture of [
  { name: "desktop", width: 1440, height: 1000 },
  { name: "mobile", width: 390, height: 844 },
]) {
  const page = await browser.newPage({ viewport: { width: capture.width, height: capture.height } });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("http://127.0.0.1:4173/", { waitUntil: "networkidle" });
  await page.screenshot({
    path: fileURLToPath(new URL(`../research/qa/lead-well-${capture.name}.png`, import.meta.url)),
    fullPage: true,
  });
  await page.close();
}

await browser.close();
console.log("Saved desktop and mobile QA screenshots to research/qa.");
