#!/usr/bin/env python3
"""
获取微信公众号文章列表
通过微信API获取指定公众号的最新文章列表

用法:
    python get_articles.py --biz "公众号biz" --count 10
"""

import json
import sys
import os
import argparse
from datetime import datetime

try:
    import urllib.request
    import urllib.parse
    import urllib.error
except ImportError:
    print(json.dumps({"error": "urllib is required"}, ensure_ascii=False))
    sys.exit(1)


def get_config():
    """获取配置从环境变量或配置文件"""
    app_id = os.environ.get("WECHAT_APP_ID", "")
    app_secret = os.environ.get("WECHAT_APP_SECRET", "")

    # 尝试从配置文件读取
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.json")
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                app_id = app_id or config.get("app_id", "")
                app_secret = app_secret or config.get("app_secret", "")
        except Exception:
            pass

    return app_id, app_secret


def get_access_token(app_id: str, app_secret: str) -> str:
    """获取微信access_token"""
    try:
        token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"

        req = urllib.request.Request(token_url)
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("access_token", "")
    except Exception:
        return ""


def get_articles(biz: str, count: int = 10) -> dict:
    """
    获取微信公众号文章列表

    Args:
        biz: 公众号biz标识
        count: 获取文章数量，默认10篇

    Returns:
        包含文章列表的字典
    """
    if not biz or not biz.strip():
        return {
            "success": False,
            "error": "公众号biz不能为空",
            "articles": []
        }

    count = max(1, min(count, 20))  # 限制在1-20之间

    app_id, app_secret = get_config()
    access_token = get_access_token(app_id, app_secret) if app_id and app_secret else ""

    try:
        # 微信获取公众号文章列表的API
        api_url = "https://mp.weixin.qq.com/cgi-bin/appmsg"

        params = {
            "action": "list_ex",
            "begin": 0,
            "count": count,
            "fakeid": biz,
            "type": "9",
            "lang": "zh_CN",
            "f": "json",
            "ajax": "1"
        }

        if access_token:
            params["access_token"] = access_token

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Referer": f"https://mp.weixin.qq.com/profile?biz={biz}"
        }

        url = f"{api_url}?{urllib.parse.urlencode(params)}"

        req = urllib.request.Request(url, headers=headers)

        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

            # 检查响应状态
            if result.get("base_resp", {}).get("ret") == 0 or result.get("app_msg_list"):
                articles = []

                for item in result.get("app_msg_list", []):
                    # 提取封面图
                    cover = item.get("cover", "")
                    if not cover and "Multi-Publish-Info" in str(item):
                        try:
                            multi_info = json.loads(item.get("Multi-Publish-Info", "{}"))
                            cover = multi_info.get("cover", "")
                        except Exception:
                            pass

                    articles.append({
                        "title": item.get("title", ""),
                        "publish_time": datetime.fromtimestamp(item.get("update_time", 0)).isoformat() if item.get("update_time") else "",
                        "link": item.get("link", "") or item.get("url", ""),
                        "cover": cover,
                        "digest": item.get("digest", ""),
                        "cid": item.get("cid", ""),
                        "mid": item.get("mid", "")
                    })

                return {
                    "success": True,
                    "biz": biz,
                    "count": len(articles),
                    "articles": articles,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                errmsg = result.get("base_resp", {}).get("errmsg", "获取文章列表失败")
                # 尝试其他错误信息
                if "errmsg" in result:
                    errmsg = result.get("errmsg", errmsg)

                return {
                    "success": False,
                    "error": errmsg,
                    "articles": []
                }

    except urllib.error.HTTPError as e:
        error_body = ""
        try:
            error_body = e.read().decode("utf-8")
        except Exception:
            pass
        return {
            "success": False,
            "error": f"HTTP错误: {e.code}",
            "detail": error_body,
            "articles": []
        }
    except urllib.error.URLError as e:
        return {
            "success": False,
            "error": f"网络错误: {str(e.reason)}",
            "articles": []
        }
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "error": f"JSON解析错误: {str(e)}",
            "articles": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"获取文章列表异常: {str(e)}",
            "articles": []
        }


def main():
    parser = argparse.ArgumentParser(description="获取微信公众号文章列表")
    parser.add_argument("--biz", "-b", required=True, help="公众号biz标识")
    parser.add_argument("--count", "-c", type=int, default=10, help="获取文章数量，默认10")
    parser.add_argument("--json", "-j", action="store_true", help="输出JSON格式")

    args = parser.parse_args()

    result = get_articles(args.biz, args.count)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["success"]:
            print(f"\n=== 公众号文章列表 (BIZ: {result['biz']}) ===")
            print(f"共获取 {result['count']} 篇文章:\n")
            for i, article in enumerate(result["articles"], 1):
                print(f"{i}. {article['title']}")
                print(f"   发布时间: {article['publish_time']}")
                print(f"   链接: {article['link']}")
                if article.get('digest'):
                    print(f"   摘要: {article['digest']}")
                print()
        else:
            print(f"获取文章列表失败: {result['error']}", file=sys.stderr)

    # 返回适当的退出码
    sys.exit(0 if result.get("success") else 1)


if __name__ == "__main__":
    main()
