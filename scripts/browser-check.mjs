import assert from 'node:assert/strict';
import { readFile, mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { chromium } from 'playwright';

const output = 'training/runs/browser';
await mkdir(output, { recursive: true });
const args = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--enable-unsafe-swiftshader'];
if (process.env.PLANT_CAMERA_FIXTURE) args.push('--use-file-for-fake-video-capture=' + resolve(process.env.PLANT_CAMERA_FIXTURE));
const context = await chromium.launchPersistentContext('', {
  executablePath: process.env.PLANT_BROWSER,
  args,
  permissions: ['camera'],
  acceptDownloads: true
});
const url = process.env.PLANT_TEST_URL ?? 'http://127.0.0.1:4200/';
const page = context.pages()[0] ?? await context.newPage();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
try {
  await page.goto(url);
  await page.getByRole('heading', { name: 'Live Scanner' }).waitFor();
  await page.getByRole('button', { name: 'Overview' }).click();
  await page.getByRole('heading', { name: 'Healthy Plant vs. Thirsty Plant' }).waitFor();
  if (process.env.PLANT_GENERATE_ICONS) {
    for (const size of [192, 512]) {
      await page.goto(url + 'plant.svg');
      await page.locator('svg').evaluate((element, width) => {
        element.setAttribute('width', String(width));
        element.setAttribute('height', String(width));
      }, size);
      await page.locator('svg').screenshot({ path: 'public/plant-' + size + '.png', omitBackground: false });
    }
    await page.goto(url + '#dashboard');
  }
  await page.screenshot({ path: join(output, 'dashboard.png') });
  await page.getByRole('button', { name: 'Start Experiment' }).click();
  await page.getByRole('button', { name: 'Start camera' }).click();
  await page.waitForFunction(() => document.querySelector('video')?.videoWidth > 0);
  if (!process.env.PLANT_UI_ONLY) {
    assert.ok(await page.getByRole('button', { name: 'Record result' }).isDisabled(),
      'The live scanner must wait for its initial stabilization window');
    await page.waitForFunction(() => !document.querySelector('.predictions button')?.disabled);
    assert.ok(await page.locator('progress').isVisible(), 'Fixture video should produce a confidence score');
  }
  await page.screenshot({ path: join(output, 'scanner.png'), fullPage: true });
  await page.getByRole('button', { name: 'Stop camera' }).click();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: join(output, 'mobile.png') });
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Mobile shell overflow');
  if (!process.env.PLANT_UI_ONLY) {
    const rows = JSON.parse(await readFile('training/runs/predictions.json', 'utf8'));
    const low = rows.find(row => !row.accepted) ?? rows[0];
    const high = rows.find(row => row.accepted && row.actual === row.rawPrediction);
    assert.ok(high, 'A correct accepted test sample is required');
    await page.locator('input[type=file]').setInputFiles(join('training/data', low.path));
    if (!low.accepted) await page.getByText('Unable to classify', { exact: true }).waitFor();
    await page.locator('input[type=file]').setInputFiles(join('training/data', high.path));
    await page.getByText(high.rawPrediction, { exact: true }).waitFor();
    await page.getByRole('button', { name: 'Record result' }).click();
    await page.getByText(/Test 1 recorded/).waitFor();
    await page.getByRole('navigation').getByRole('button', { name: 'Results', exact: true }).click();
    await page.getByRole('combobox', { name: 'Actual condition for test 1' }).selectOption(high.actual);
    await page.getByText(/100% experiment accuracy/).waitFor();
    await page.getByRole('textbox', { name: 'Notes for test 1' }).fill('Verified during browser QA');
    await page.getByRole('textbox', { name: 'Notes for test 1' }).press('Tab');
    await page.waitForTimeout(300);
    await page.reload();
    assert.equal(await page.getByRole('textbox', { name: 'Notes for test 1' }).inputValue(), 'Verified during browser QA');
    await page.getByRole('searchbox', { name: 'Search tests' }).fill('no such record');
    await page.getByText('No matching tests.').waitFor();
    await page.getByRole('searchbox', { name: 'Search tests' }).fill('');
    await page.getByRole('combobox', { name: 'Filter' }).selectOption('Unverified');
    await page.getByText('No matching tests.').waitFor();
    await page.getByRole('combobox', { name: 'Filter' }).selectOption('All');
    const download = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Export CSV' }).click();
    const file = await download;
    assert.match(await readFile(await file.path(), 'utf8'), /Verified during browser QA/);
    await page.evaluate(() => { window.print = () => { document.body.dataset.printRequested = 'yes'; }; });
    await page.getByRole('button', { name: 'Print report' }).click();
    assert.equal(await page.locator('body').getAttribute('data-print-requested'), 'yes');
    await page.pdf({ path: join(output, 'experiment.pdf') });
    await page.emulateMedia({ media: 'print' });
    assert.ok(await page.locator('.print-only').isVisible());
    await page.emulateMedia({ media: 'screen' });
    await page.getByRole('button', { name: 'Overview' }).click();
    await page.getByText('Ready for offline use', { exact: true }).waitFor();
    const cdp = await context.newCDPSession(page);
    const installability = await cdp.send('Page.getInstallabilityErrors');
    assert.deepEqual(installability.installabilityErrors, []);
    await context.setOffline(true);
    await page.reload();
    await page.getByRole('button', { name: 'Start Experiment' }).click();
    await page.waitForFunction(() => !document.querySelector('.predictions')?.textContent.includes('Loading local model'));
    await page.locator('input[type=file]').setInputFiles(join('training/data', high.path));
    await page.getByText(high.rawPrediction, { exact: true }).waitFor();
    await page.getByRole('button', { name: 'Record result' }).click();
    await page.getByText(/Test 2 recorded/).waitFor();
    await page.getByRole('navigation').getByRole('button', { name: 'Results', exact: true }).click();
    await page.getByRole('button', { name: 'Delete test 2' }).click();
    await page.getByRole('button', { name: 'Confirm deletion' }).click();
    await page.getByRole('button', { name: 'Delete test 2' }).waitFor({ state: 'detached' });
    await page.getByRole('button', { name: 'Clear experiment' }).click();
    await page.getByRole('button', { name: 'Confirm deletion' }).click();
    await page.getByText('No tests recorded yet.').waitFor();
    const nonLeaf = rows.find(row => row.accepted && row.rawPrediction === 'Not a Leaf' && row.actual === 'Not a Leaf');
    assert.ok(nonLeaf, 'An accepted non-leaf test sample is required');
    await page.getByRole('button', { name: 'Live Scanner' }).click();
    await page.locator('input[type=file]').setInputFiles(join('training/data', nonLeaf.path));
    await page.getByText('No leaf detected', { exact: true }).waitFor();
    assert.ok(await page.getByRole('button', { name: 'Record result' }).isDisabled());
    await page.getByRole('checkbox', { name: 'Allow non-leaf test records' }).check();
    await page.getByRole('button', { name: 'Record result' }).click();
    await page.getByText(/Test 3 recorded/).waitFor();
  }
  const nav = page.getByRole('navigation');
  const destinations = [
    ['Live Scanner', 'Live Scanner'], ['Overview', 'Healthy Plant vs. Thirsty Plant'],
    ['Results', 'Experiment Results'], ['Science Guide', 'Science Guide'], ['Model Information', 'Model Information']
  ];
  for (const width of [320, 375, 390, 768, 1024, 1366, 1920]) {
    await page.setViewportSize({ width, height: width >= 1024 ? 768 : 844 });
    for (const [label, heading] of destinations) {
      await nav.getByRole('button', { name: label, exact: true }).click();
      await page.getByRole('heading', { name: heading, exact: true }).waitFor();
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
        `${label} overflows at ${width}px`);
      if (width >= 1024 && label === 'Live Scanner') {
        assert.ok(await page.evaluate(() => document.documentElement.scrollHeight <= innerHeight),
          `Desktop scanner scrolls at ${width}px`);
      }
    }
    await nav.getByRole('button', { name: 'Live Scanner', exact: true }).click();
    await page.screenshot({ path: join(output, `scanner-${width}.png`), fullPage: true });
  }
  assert.deepEqual(errors, []);
  console.log('Browser checks passed', process.env.PLANT_UI_ONLY ? '(UI and fixture camera)' : '(fixture camera, local model, results, print, CSV, and offline)');
} finally {
  await context.close();
}

