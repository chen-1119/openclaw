# 浏览器自动化发布指南

## 技术选型

使用 **Playwright**（OpenClaw 已内置），支持 Chromium / Firefox / WebKit。

```python
from playwright.sync_api import sync_playwright

def publish_with_browser(platform, title, content, headless=True):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        # 加载已保存的 cookies（避免重复登录）
        page.context.add_cookies(load_cookies(platform))
        # ... 具体操作
        browser.close()
```

---

## 公众号草稿箱发布（OpenClaw Browser）

### 使用 OpenClaw Browser CLI

```bash
# 1. 启动浏览器
npx openclaw browser start --browser-profile openclaw

# 2. 打开公众号后台
npx openclaw browser open "https://mp.weixin.qq.com/"

# 3. 获取页面快照
npx openclaw browser snapshot

# 4. 等待登录（如果需要扫码）
# 提示用户扫码登录公众号

# 5. 点击"新的创作"
npx openclaw browser click [ref]

# 6. 选择"图文消息"
npx openclaw browser click [ref]

# 7. 输入标题
npx openclaw browser type [ref] "文章标题"

# 8. 输入正文（粘贴）
npx openclaw browser click [ref]  # 点击正文区域
# 使用 paste 命令粘贴内容
npx openclaw browser evaluate --fn "() => { navigator.clipboard.writeText(document.querySelector('.xxx').innerText); }"

# 9. 保存到草稿箱
npx openclaw browser click [ref]  # 点击保存按钮
npx openclaw browser click [ref]  # 选择"保存到草稿箱"
```

### 详细操作流程

1. **打开公众号平台**
   - URL: https://mp.weixin.qq.com/
   - 等待二维码加载

2. **扫码登录**
   - 用户使用微信扫码确认登录
   - 等待登录成功

3. **创建图文消息**
   - 点击顶部「新的创作」
   - 选择「图文消息」

4. **填写内容**
   - 标题输入框：ref 通常是 `e10` 或类似
   - 正文编辑区域：点击后可以粘贴内容
   - 封面图：点击上传按钮选择图片

5. **保存草稿**
   - 点击「保存」按钮
   - 选择「保存到草稿箱」

6. **确认完成**
   - 验证文章已保存
   - 汇报结果

---

## 知乎发布

```python
def publish_to_zhihu(page, title, content):
    page.goto("https://zhuanlan.zhihu.com/write")
    page.wait_for_load_state("networkidle")

    # 填写标题
    page.click(".WriteIndex-titleInput")
    page.fill(".WriteIndex-titleInput", title)

    # 填写正文（富文本编辑器）
    page.click(".DraftEditor-editorContainer")
    page.keyboard.type(content)

    # 发布
    page.click("button:has-text('发布')")
    page.wait_for_selector(".PublishPanel")
    page.click(".PublishPanel button:has-text('发布')")
```

---

## 贴吧发布

```python
def publish_to_tieba(page, bar_name, title, content):
    page.goto(f"https://tieba.baidu.com/f?kw={bar_name}")
    page.click(".j-btn-default:has-text('发帖')")
    page.fill("#ueditor_1 .ke-edit-iframe", content)
    page.fill("input[name='title']", title)
    page.click("input[value='发表']")
```

---

## Cookie 管理

### 保存 Cookie
```python
import json

def save_cookies(page, platform):
    cookies = page.context.cookies()
    with open(f"cookies/{platform}.json", "w") as f:
        json.dump(cookies, f)

def load_cookies(platform):
    try:
        with open(f"cookies/{platform}.json") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
```

### 首次登录（手动扫码/输入验证码）
```python
# headless=False 让用户手动操作登录
browser = p.chromium.launch(headless=False)
page = browser.new_page()
page.goto("https://www.zhihu.com/signin")
input("请登录后按回车继续...")
save_cookies(page, "zhihu")
```

---

## 反爬注意事项

- **小红书**：强反爬，建议降低自动化程度，使用真实浏览器（headless=False）
- **B站**：专栏发布反爬较弱，但视频投稿需要官方渠道
- **通用**：设置合理的等待时间（`page.wait_for_timeout(1000-3000ms)`）
- **IP**：长期大量操作建议使用代理或家庭网络
