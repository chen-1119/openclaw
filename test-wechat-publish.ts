import { chromium } from 'playwright';

async function testWeChatPublish() {
  console.log('Starting Chrome with remote debugging...');

  // Start Chrome with debugging on a custom port
  const browser = await chromium.launch({
    headless: false,
    args: [
      '--remote-debugging-port=9223',
      '--user-data-dir=C:\\Users\\ASUS\\AppData\\Local\\Google\\Chrome\\User Data\\openclaw-test'
    ]
  });

  const context = browser.contexts()[0];
  const page = context.newPage();

  console.log('Opening WeChat MP...');
  await page.goto('https://mp.weixin.qq.com/');

  // Wait for page to load
  await page.waitForLoadState('networkidle');
  console.log('Page title:', await page.title());
  console.log('Current URL:', page.url());

  // Take screenshot
  await page.screenshot({ path: 'wechat-mp.png', fullPage: true });
  console.log('Screenshot saved!');

  // Wait for user to interact
  console.log('Please log in to WeChat MP manually...');
  console.log('Press Enter when ready to continue...');

  // Keep browser open
  await new Promise(resolve => process.stdin.once('data', resolve));

  await browser.close();
}

testWeChatPublish().catch(console.error);
