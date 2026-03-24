#!/usr/bin/env python3
"""
搜索微信公众号账号
通过微信搜一搜API根据关键词搜索公众号

用法:
    python search_account.py "公众号名称"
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
    print(json.dumps({"error": " urllib is required"}, ensure_ascii=False))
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


def search_accounts(keyword: str) -> dict:
    """
    搜索微信公众号账号

    Args:
        keyword: 搜索关键词

    Returns:
        包含账号列表的字典
    """
    if not keyword or not keyword.strip():
        return {
            "success": False,
            "error": "关键词不能为空",
            "accounts": []
        }

    app_id, app_secret = get_config()

    try:
        # 使用微信搜一搜API进行搜索
        # 这里使用一个通用的搜索接口
        search_url = "https://mp.weixin.qq.com/cgi-bin/searchbiz"

        query_params = {
            "action": "search_biz",
            "query": keyword.strip(),
            "limit": 20,
            "lang": "zh_CN"
        }

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        # 如果有app_id和app_secret，尝试使用access_token
        if app_id and app_secret:
            access_token = get_access_token(app_id, app_secret)
            if access_token:
                query_params["access_token"] = access_token

        # 构建请求URL
        url = f"{search_url}?{urllib.parse.urlencode(query_params)}"

        req = urllib.request.Request(url, headers=headers)

        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

            if result.get("base_resp", {}).get("ret") == 0:
                accounts = []
                for item in result.get("list", []):
                    accounts.append({
                        "name": item.get("nickname", ""),
                        "biz": item.get("biz", ""),
                        "intro": item.get("signature", ""),
                        "alias": item.get("alias", ""),
                        "service_type": item.get("service_type", 0)
                    })

                return {
                    "success": True,
                    "keyword": keyword,
                    "count": len(accounts),
                    "accounts": accounts,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "error": result.get("base_resp", {}).get("errmsg", "搜索失败"),
                    "accounts": []
                }

    except urllib.error.HTTPError as e:
        return {
            "success": False,
            "error": f"HTTP错误: {e.code}",
            "accounts": []
        }
    except urllib.error.URLError as e:
        return {
            "success": False,
            "error": f"网络错误: {str(e.reason)}",
            "accounts": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"搜索异常: {str(e)}",
            "accounts": []
        }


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


def main():
    parser = argparse.ArgumentParser(description="搜索微信公众号账号")
    parser.add_argument("keyword", nargs="?", help="搜索关键词")
    parser.add_argument("--json", action="store_true", help="输出JSON格式")

    args = parser.parse_args()

    keyword = args.keyword

    if not keyword:
        # 如果没有命令行参数，尝试从stdin读取
        try:
            keyword = sys.stdin.read().strip()
        except Exception:
            pass

    if not keyword:
        result = {
            "success": False,
            "error": "请提供搜索关键词"
        }
    else:
        result = search_accounts(keyword)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["success"]:
            print(f"\n=== 搜索结果: '{result['keyword']}' ===")
            print(f"找到 {result['count']} 个公众号:\n")
            for i, account in enumerate(result["accounts"], 1):
                print(f"{i}. {account['name']}")
                print(f"   BIZ: {account['biz']}")
                print(f"   简介: {account['intro']}")
                print()
        else:
            print(f"搜索失败: {result['error']}", file=sys.stderr)

    # 返回适当的退出码
    sys.exit(0 if result.get("success") else 1)


if __name__ == "__main__":
    main()
