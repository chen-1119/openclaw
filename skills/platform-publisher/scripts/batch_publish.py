#!/usr/bin/env python3
"""
批量多平台内容发布脚本
用途：将一篇文章分发到多个内容平台

用法：
    python batch_publish.py --title "文章标题" --content content.md --platforms zhihu,csdn
    python batch_publish.py --title "标题" --content content.md --platforms all --headless false

支持平台：zhihu, csdn, weixin, tieba
"""

import argparse
import json
import os
import sys
from pathlib import Path

SUPPORTED_PLATFORMS = ["zhihu", "csdn", "weixin", "tieba"]


def load_content(content_path: str) -> str:
    """读取文章内容（支持 .md 和 .txt）"""
    path = Path(content_path)
    if not path.exists():
        print(f"[ERROR] 文件不存在: {content_path}")
        sys.exit(1)
    return path.read_text(encoding="utf-8")


def load_cookies(platform: str) -> list:
    """加载平台登录 Cookie"""
    cookie_file = Path(f"cookies/{platform}.json")
    if cookie_file.exists():
        with open(cookie_file, encoding="utf-8") as f:
            return json.load(f)
    return []


def publish_to_csdn(title: str, content: str, tags: str) -> dict:
    """通过 Cookie API 发布到 CSDN"""
    import requests

    cookie = os.environ.get("CSDN_COOKIE", "")
    if not cookie:
        return {"success": False, "error": "请设置环境变量 CSDN_COOKIE"}

    headers = {
        "Cookie": cookie,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "x-requested-with": "XMLHttpRequest",
        "Content-Type": "application/json",
    }
    data = {
        "title": title,
        "content": content,
        "markdowncontent": content,
        "tags": tags,
        "categories": "",
        "type": "original",
        "status": 0,  # 0=发布，1=草稿
        "read_type": 0,
        "is_new_blog": True,
    }
    try:
        url = "https://bizapi.csdn.net/blog-console-api/v3/mdeditor/saveArticle"
        resp = requests.post(url, json=data, headers=headers, timeout=15)
        result = resp.json()
        if result.get("code") == 200:
            return {"success": True, "platform": "csdn", "data": result}
        return {"success": False, "error": str(result)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def publish_to_browser_platform(
    platform: str, title: str, content: str, tags: str, headless: bool = True
) -> dict:
    """使用 Playwright 浏览器自动化发布（知乎、贴吧等）"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return {
            "success": False,
            "error": "请安装 playwright: pip install playwright && playwright install chromium",
        }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()

        # 加载已保存的 cookies
        cookies = load_cookies(platform)
        if cookies:
            context.add_cookies(cookies)
        else:
            print(f"[WARNING] {platform} 未找到登录 Cookie，可能需要手动登录")

        page = context.new_page()

        try:
            if platform == "zhihu":
                return _publish_zhihu(page, title, content)
            elif platform == "tieba":
                return _publish_tieba(page, title, content)
            else:
                return {"success": False, "error": f"不支持的平台: {platform}"}
        finally:
            # 每次发布后保存最新 cookies
            _save_cookies(context, platform)
            browser.close()


def _publish_zhihu(page, title: str, content: str) -> dict:
    """知乎专栏发布"""
    page.goto("https://zhuanlan.zhihu.com/write")
    page.wait_for_load_state("networkidle", timeout=15000)

    # 填写标题
    title_input = page.locator(".WriteIndex-titleInput")
    title_input.click()
    title_input.fill(title)

    # 填写正文
    editor = page.locator(".DraftEditor-editorContainer")
    editor.click()
    page.keyboard.type(content[:5000])  # 限制长度避免超时

    page.wait_for_timeout(1000)

    # 点击发布
    page.click("button:has-text('发布')")
    page.wait_for_timeout(2000)

    # 确认发布对话框
    confirm = page.locator("button:has-text('确认发布'), button:has-text('发布')")
    if confirm.count() > 0:
        confirm.first.click()
        page.wait_for_timeout(2000)

    return {"success": True, "platform": "zhihu"}


def _publish_tieba(page, title: str, content: str) -> dict:
    """贴吧发帖（需先在命令行指定吧名）"""
    # 注意：贴吧需要指定发到哪个吧，此处需要额外参数，暂返回提示
    return {
        "success": False,
        "error": "贴吧发布需要指定贴吧名称，请手动操作或扩展此脚本",
    }


def _save_cookies(context, platform: str):
    """保存 Cookie 到本地文件"""
    Path("cookies").mkdir(exist_ok=True)
    cookies = context.cookies()
    with open(f"cookies/{platform}.json", "w", encoding="utf-8") as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description="多平台内容批量发布工具")
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument("--content", required=True, help="文章内容文件路径（.md 或 .txt）")
    parser.add_argument(
        "--platforms",
        default="csdn",
        help=f"目标平台，逗号分隔，或 all。支持: {', '.join(SUPPORTED_PLATFORMS)}",
    )
    parser.add_argument("--tags", default="AI工具,效率,副业", help="文章标签（逗号分隔）")
    parser.add_argument(
        "--headless",
        default="true",
        choices=["true", "false"],
        help="浏览器是否无头模式（false=显示浏览器窗口）",
    )
    args = parser.parse_args()

    # 解析平台
    if args.platforms == "all":
        platforms = SUPPORTED_PLATFORMS
    else:
        platforms = [p.strip() for p in args.platforms.split(",")]

    # 验证平台
    invalid = [p for p in platforms if p not in SUPPORTED_PLATFORMS]
    if invalid:
        print(f"[ERROR] 不支持的平台: {', '.join(invalid)}")
        print(f"支持的平台: {', '.join(SUPPORTED_PLATFORMS)}")
        sys.exit(1)

    content = load_content(args.content)
    headless = args.headless.lower() == "true"

    print(f"\n🦞 批量发布开始")
    print(f"   标题: {args.title}")
    print(f"   内容: {args.content} ({len(content)} 字)")
    print(f"   平台: {', '.join(platforms)}")
    print()

    results = []
    for platform in platforms:
        print(f"→ 正在发布到 {platform}...")
        if platform == "csdn":
            result = publish_to_csdn(args.title, content, args.tags)
        elif platform == "weixin":
            print("  [INFO] 微信公众号需要配置 AppID/AppSecret，详见 references/publish-apis.md")
            result = {"success": False, "error": "请参考 publish-apis.md 配置微信接口"}
        else:
            result = publish_to_browser_platform(platform, args.title, content, args.tags, headless)

        status = "✅ 成功" if result["success"] else f"❌ 失败: {result.get('error', '未知错误')}"
        print(f"  {status}")
        results.append({"platform": platform, **result})

    # 汇总结果
    success_count = sum(1 for r in results if r["success"])
    print(f"\n发布完成：{success_count}/{len(platforms)} 个平台成功")

    return 0 if success_count > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
