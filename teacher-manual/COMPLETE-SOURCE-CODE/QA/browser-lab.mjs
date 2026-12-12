import assert from 'node:assert/strict';
import { mkdir, readdir } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { chromium } from 'playwright';

const url = process.env.PLANT_TEST_URL ?? 'http://127.0.0.1:4200/';
const lesson = Number(process.argv[2]);
const directory = resolve(process.env.PLANT_SCREENSHOTS ?? 'verification-screenshots');
await mkdir(directory, { recursive: true });
const args = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--enable-unsafe-swiftshader'];
if (process.env.PLANT_CAMERA_FIXTURE) {
  args.push('--use-file-for-fake-video-capture=' + resolve(process.env.PLANT_CAMERA_FIXTURE));
}
const context = await chromium.launchPersistentContext('', {
  executablePath: process.env.PLANT_BROWSER, args, acceptDownloads: true, permissions: ['camera'],
  viewport: { width: 1180, height: 760 }
});
const page = context.pages()[0] ?? await context.newPage();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
const photograph = async name => {
  const folder = resolve('classroom-photos/test', name);
  const entries = await readdir(folder, { recursive: true });
  const image = entries.find(file => /\.(jpg|png)$/i.test(file));
  assert.ok(image, 'A sample is required for ' + name);
  return join(folder, image);
};
const capture = filename => page.screenshot({ path: join(directory, filename) });
const upload = async name => {
  await page.locator('input[type=file]').setInputFiles(await photograph(name));
};
try {
  await page.goto(url);
  if (lesson === 8) {
    await page.getByRole('button', { name: 'Begin' }).click();
    await page.getByText('The app is ready.').waitFor();
    await capture('08-first-page.png');
  } else if (lesson === 9) {
    await page.getByRole('button', { name: 'Start camera' }).click();
    await page.waitForFunction(() => document.querySelector('video')?.videoWidth > 0);
    await capture('09-camera.png');
    await page.getByRole('button', { name: 'Stop camera' }).click();
    await page.locator('video').waitFor({ state: 'hidden' });
    await upload('healthy');
    await page.getByAltText('Uploaded photo').waitFor();
  } else if (lesson === 10) {
    await page.getByText('Model ready', { exact: true }).waitFor();
    for (const name of ['healthy', 'dry-wilted', 'not-a-leaf']) {
      await upload(name);
      await page.getByAltText('Classified square').waitFor();
      const decision = page.getByText(/(Healthy Leaf|Dry\/Wilted Leaf|Not a Leaf|Uncertain \/ Rescan).*%/);
      await decision.waitFor();
      console.log(name, await decision.textContent());
      await capture(name === 'healthy' ? '10-inference.png' : '10-' + name + '.png');
    }
    await page.getByRole('button', { name: 'Start camera' }).click();
    await page.waitForFunction(() => document.querySelector('video')?.videoWidth > 0);
    await page.getByRole('button', { name: 'Scan one frame' }).click();
    await page.getByAltText('Classified square').waitFor();
  } else {
    await page.getByRole('heading', { name: 'Live Scanner' }).waitFor();
    if (lesson === 11) {
      await page.getByRole('button', { name: 'Start camera' }).click();
      await page.locator('progress').waitFor();
      await capture('11-live-practice.png');
      await page.getByRole('button', { name: 'Stop camera' }).click();
    }
    if (lesson === 13) {
      await page.getByText('Ready for offline use').waitFor();
      await context.setOffline(true);
      await page.reload();
    }
    await upload('healthy');
    await page.locator('progress').waitFor();
    if (lesson === 13) await capture('13-offline.png');
    await page.getByRole('checkbox', { name: 'Allow non-leaf test records' }).check();
    await page.getByRole('button', { name: 'Record result' }).click();
    await page.getByText(/Test 1 recorded/).waitFor();
    await page.getByRole('navigation').getByRole('button', { name: 'Results', exact: true }).click();
    await page.getByRole('combobox', { name: 'Actual condition for test 1' }).selectOption('Healthy Leaf');
    if (lesson >= 12) {
      await page.getByRole('textbox', { name: 'Notes for test 1' }).fill('Public practice photo');
      await page.getByRole('textbox', { name: 'Notes for test 1' }).press('Tab');
      const downloaded = page.waitForEvent('download');
      await page.getByRole('button', { name: 'Export CSV' }).click();
      assert.match((await downloaded).suggestedFilename(), /\.csv$/);
      await page.reload();
      assert.equal(await page.getByRole('textbox', { name: 'Notes for test 1' }).inputValue(), 'Public practice photo');
      if (lesson === 12) {
        await capture('12-results.png');
        await page.emulateMedia({ media: 'print' });
        assert.ok(await page.locator('.print-only').isVisible());
      }
    }
    if (lesson === 11) {
      for (const name of ['Overview', 'Live Scanner', 'Science Guide', 'Model Information']) {
        await page.getByRole('navigation').getByRole('button', { name, exact: true }).click();
      }
      await page.getByRole('heading', { name: 'Model Information' }).waitFor();
    }
  }
  assert.deepEqual(errors, []);
  console.log('Verified lesson', lesson);
} finally {
  await context.close();
}
