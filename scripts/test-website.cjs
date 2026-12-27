// Run with Node.js, Playwright and its Chromium binary already installed.
//   node scripts/test-website.cjs
// All responses come from docs/. The browser stays offline and sharing is simulated.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");

const root = "https://eg5or.github.io/northwake/";
const docs = fs.realpathSync(path.resolve(__dirname, "../docs"));
const releases = path.resolve(__dirname, "../releases");
const topics = [
  "subscription", "protocols", "iphone", "android", "redirects", "mac-switch",
  "startup", "recovery", "tv-transfer", "limitations", "privacy"
];
const widths = [320, 360, 375, 390, 428, 600, 768, 900, 1024, 1200, 1280, 1440];

function readVersions() {
  // Individual clients can be newer than the latest shared snapshot.
  const table = fs.readFileSync(path.join(releases, "README.md"), "utf8");
  const tags = /\[(\d+\.\d+\.\d+)\]\(https:\/\/github\.com\/eg5or\/northwake-(macos|ios|android)\/releases\/tag\/v\1\)/g;
  const versions = {};
  for (const [, version, app] of table.matchAll(tags)) {
    if (versions[app]) assert.equal(versions[app], version);
    versions[app] = version;
  }
  assert.deepEqual(Object.keys(versions).sort(), ["android", "ios", "macos"]);
  const snapshots = [...table.matchAll(/\[(\d+\.\d+\.\d+) snapshot\]\(\1\/\)/g)];
  assert.ok(snapshots.length, "Missing shared release");
  for (const [, version] of snapshots) {
    const notes = fs.readFileSync(path.join(releases, version, "README.md"), "utf8");
    for (const app of Object.keys(versions)) {
      assert.ok(notes.includes(`northwake-${app}/releases/tag/v${version})`), `${version} tag for ${app}`);
    }
    assert.ok(notes.includes("SHA256SUMS"), `Missing checksum link for ${version}`);
  }
  return { versions, shared: snapshots[0][1] };
}

// Runs before site scripts, including on subsequent navigations.
function mockShare() {
  const mode = new URLSearchParams(location.search).get("mock");
  const log = window.fixture = { writes: [], shares: [], denyCopy: true };
  Object.defineProperties(navigator, {
    clipboard: { value: { writeText: async url => {
      log.writes.push(url);
      if (log.denyCopy) throw new DOMException("fixture", "NotAllowedError");
    } } },
    canShare: { value: () => {
      if (mode === "throws") throw new TypeError("fixture");
      return true;
    } },
    share: { value: mode === "missing" ? undefined : async data => {
      log.shares.push(data);
      if (mode === "cancel") throw new DOMException("fixture", "AbortError");
      if (mode === "denied") throw new DOMException("fixture", "NotAllowedError");
    } }
  });
}

async function checkCopy(page, lang) {
  const canonical = lang === "ru" ? root + "ru/" : root;
  const button = page.locator("#share");
  const input = page.locator("#share-url");
  for (const mode of ["success", "cancel", "denied", "missing", "throws"]) {
    await page.goto(`${canonical}?lang=${lang}&mock=${mode}&marker=synthetic#privacy`);
    assert.equal(await page.getByRole("status").count(), 1);
    assert.equal(await page.locator("#share-status").getAttribute("aria-atomic"), "true");
    assert.equal(await input.isVisible(), false);
    if (["success", "cancel", "denied"].includes(mode)) {
      await button.press("Enter");
      assert.deepEqual(await page.evaluate(() => window.fixture.shares), [{ url: canonical }]);
      assert.deepEqual(await page.evaluate(() => window.fixture.writes), []);
      if (mode !== "denied") {
        assert.equal(await page.locator("#share-status").textContent(), "");
        continue;
      }
    }
    const label = lang === "ru" ? "Скопировать ссылку" : "Copy site link";
    assert.equal((await button.innerText()).trim(), label);
    await button.press("Enter");
    await page.waitForSelector("#share-url:focus");
    assert.equal(await input.inputValue(), canonical);
    assert.ok(await input.evaluate(el =>
      el.readOnly && el.selectionStart === 0 && el.selectionEnd === el.value.length));
    assert.ok(await page.locator("#share-status").isVisible());
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await page.evaluate(() => { window.fixture.denyCopy = false; });
    await button.press("Space");
    assert.deepEqual(await page.evaluate(() => window.fixture.writes), [canonical, canonical]);
    assert.equal(await input.isVisible(), false);
    const copied = lang === "ru" ? "Ссылка на сайт скопирована." : "Site link copied.";
    assert.equal(await page.locator("#share-status").textContent(), copied);
  }
  console.log("PASS", lang, "canonical share, cancellation, denied permissions, manual and keyboard copy");
}

async function checkKeyboard(page, lang) {
  const base = lang === "ru" ? root + "ru/" : root;
  await page.goto(`${base}?lang=${lang}&fixture=keyboard`);
  await page.keyboard.press("Tab");
  await page.waitForSelector(".skip:focus");
  await page.keyboard.press("Enter");
  await page.waitForSelector("#main:focus");
  await page.keyboard.press("Tab");
  await page.waitForSelector(".hero .button:focus");
  const ids = await page.locator("#faq details").evaluateAll(nodes => nodes.map(q => q.id));
  assert.deepEqual(ids, topics);
  for (const id of ["subscription", "protocols", "tv-transfer", "limitations"]) {
    const summary = page.locator(`#${id} summary`);
    await summary.press("Space");
    await page.waitForFunction(id => document.querySelector("#language").href.endsWith("#" + id), id);
    assert.ok(await page.locator(`#${id}[open] p`).first().isVisible());
    assert.equal(new URL(page.url()).hash, "#main");
    if (id !== "limitations") {
      await summary.press("Enter");
      await page.waitForFunction(() => document.querySelector("#language").href.endsWith("#faq"));
    }
  }
  const next = await page.locator("#language").evaluate(a => a.href);
  await page.locator("#language").press("Enter");
  await page.waitForURL(next);
  await page.waitForSelector("#limitations[open] summary:focus");
  assert.equal(await page.locator("html").getAttribute("lang"), lang === "en" ? "ru" : "en");
  await page.goto(`${base}?lang=${lang}#privacy`);
  await page.waitForSelector("#privacy[open] summary:focus");
  console.log("PASS", lang, "skip link, native FAQ keys, language switch with summary focus");
}

async function checkDownloads(page, lang, { versions, shared }) {
  const guide = lang === "ru" ? "START.ru.md" : "START.md";
  const guideLink = page.locator('#start a[href="https://github.com/eg5or/northwake/blob/main/' + guide + '"]');
  assert.equal(await guideLink.count(), 1);
  assert.ok(await guideLink.isVisible());
  const title = lang === "ru" ? "Версия" : "Release";
  const platforms = { macos: "Mac", ios: "iPhone", android: "Android" };
  assert.equal(await page.locator("#redirects a").count(), 3);
  assert.equal(await page.locator('.client-links a[href*="/releases/tag/"]').count(), 3);
  for (const [app, version] of Object.entries(versions)) {
    const base = `https://github.com/eg5or/northwake-${app}/`;
    const redirect = page.locator(`#redirects a[href^="${base}"][href*="/v${version}"]`);
    assert.equal(await redirect.count(), 1);
    const card = page.locator(`.client-links a[href="${base}releases/tag/v${version}"]`);
    assert.deepEqual((await card.innerText()).match(/\d+\.\d+\.\d+/g), [version]);
    const name = new RegExp(title + " " + version.replaceAll(".", "[.]") + ".*" + platforms[app]);
    assert.equal(await page.locator(".client-links").getByRole("link", { name }).count(), 1);
  }
  const hub = page.locator(`small a[href="https://github.com/eg5or/northwake/releases/tag/v${shared}"]`);
  assert.deepEqual((await hub.innerText()).match(/\d+\.\d+\.\d+/g), [shared]);
  const anchor = lang === "ru" ? "ru" : "android-and-tv";
  for (const [section, suffix] of [
    ["recovery", `northwake-macos/releases/tag/v${versions.macos}`],
    ["iphone", `northwake-ios/releases/tag/v${versions.ios}`],
    ["iphone", `northwake-ios/tree/v${versions.ios}#signing-for-an-iphone-or-ipad`],
    ["android", `northwake-android/releases/tag/v${versions.android}`],
    ["android", `northwake/blob/v${shared}/TESTING.md#${anchor}`]
  ]) {
    assert.equal(await page.locator(`#${section} a[href$="${suffix}"]`).count(), 1, suffix);
  }
}

async function checkNavigation(page, lang, releases) {
  const base = lang === "ru" ? root + "ru/" : root;
  async function visit(topic) {
    await page.goto(root + "#" + topic);
    await page.waitForURL(base + "#" + topic);
    await page.locator(`#${topic}[open] p`).first().waitFor();
  }
  await visit("redirects");
  assert.equal(await page.locator("html").getAttribute("lang"), lang);
  assert.ok(await page.evaluate(() => [...document.images].every(img => img.complete && img.naturalWidth > 0)));
  await checkDownloads(page, lang, releases);
  for (const topic of topics) {
    await page.evaluate(id => { location.hash = id; }, topic);
    await page.waitForSelector(`#${topic}[open] summary`);
    await page.waitForFunction(id => document.querySelector("#language").href.endsWith("#" + id), topic);
  }
  for (const topic of ["iphone", "android"]) {
    await page.evaluate(id => { location.hash = id; }, topic);
    await page.waitForFunction(id => document.querySelector("#language").href.endsWith("#" + id), topic);
    for (const expected of [lang === "en" ? "ru" : "en", lang]) {
      const next = await page.locator("#language").evaluate(a => a.href);
      assert.ok(next.endsWith("#" + topic));
      await page.locator("#language").click();
      await page.waitForURL(next);
      await page.locator(`#${topic}[open] p`).first().waitFor();
      assert.equal(await page.locator("html").getAttribute("lang"), expected);
    }
  }
  for (const width of widths) {
    await page.setViewportSize({ width, height: 820 });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
              `Overflow in ${lang} at ${width}px`);
  }
  for (const topic of ["mac-switch", "iphone", "android"]) await visit(topic);
  console.log("PASS", lang, "release cards, FAQ, language links and", widths.length, "widths");
}

async function checkLocale(browser, locale, catalog) {
  const context = await browser.newContext({ locale, offline: true, serviceWorkers: "block" });
  context.setDefaultTimeout(7000);
  await context.addInitScript(mockShare);
  const errors = [];
  let count = 0;
  if (context.routeWebSocket) {
    await context.routeWebSocket("**/*", socket => {
      errors.push("Unexpected WebSocket");
      return socket.close();
    });
  }
  await context.route("**/*", async route => {
    const request = route.request();
    const url = request.url().split(/[?#]/)[0];
    try {
      assert.ok(url.startsWith(root) && request.method() === "GET", "Unexpected request");
      const name = url.slice(root.length) + (url.endsWith("/") ? "index.html" : "");
      const file = fs.realpathSync(path.resolve(docs, name));
      assert.ok(file.startsWith(docs + path.sep), "Path outside docs");
      await route.fulfill({ path: file });
      count++;
    } catch (error) {
      errors.push(error.message);
      await route.abort();
    }
  });
  const page = await context.newPage();
  page.on("pageerror", error => errors.push(error.message));
  const lang = locale.slice(0, 2);
  try {
    await checkNavigation(page, lang, catalog);
    await checkKeyboard(page, lang);
    await page.setViewportSize({ width: 320, height: 820 });
    await checkCopy(page, lang);
    assert.ok(count > 0);
    assert.deepEqual(errors, []);
    console.log("PASS", lang, count, "local responses");
  } finally {
    await context.close();
  }
}

async function main() {
  const catalog = readVersions();
  const browser = await chromium.launch({
    headless: true,
    args: ["--disable-background-networking", "--disable-sync", "--host-resolver-rules=MAP * ~NOTFOUND"]
  });
  try {
    for (const locale of ["ru-RU", "en-US"]) await checkLocale(browser, locale, catalog);
  } finally {
    await browser.close();
  }
}
main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
