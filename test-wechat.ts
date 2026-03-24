import { chromium } from 'playwright';

async function testWeChatPublish() {
  // Connect to existing Chrome on port 9222
  const browser = await chromium.connectOverCDP('http://localhost:9222');
  const context = browser.contexts()[0];
  const page = context.newPage();

  // Open WeChat MP
  await page.goto('https://mp.weixin.qq.com/');
  await page.waitForLoadState('networkidle');

  console.log('Page title:', await page.title());
  console.log('Page URL:', page.url());

  // Get screenshot to see current state
  await page.screenshot({ path: 'wechat-mp.png' });
  console.log('Screenshot saved to wechat-mp.png');

  await browser.close();
}

testWeChatPublish().catch(console.error);
