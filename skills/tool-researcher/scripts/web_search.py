#!/usr/bin/env python3
"""
联网搜索脚本 — tool-researcher 专用
支持通过 Gemini API (grounding) 或 Google Custom Search API 获取最新信息

用法：
    python web_search.py --query "最新AI工具 2025" --days 7
    python web_search.py --query "kimi chat 最新动态" --sources zhihu,sspai
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta


def search_with_gemini_grounding(query: str, days: int = 7) -> dict:
    """
    使用 Gemini API + Google Search grounding 获取最新信息。
    需要设置环境变量 GEMINI_API_KEY
    """
    try:
        import google.generativeai as genai
    except ImportError:
        return {
            "success": False,
            "error": "请先安装 google-generativeai: pip install google-generativeai",
        }

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        # 也支持 GOOGLE_API_KEY
        api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return {"success": False, "error": "请设置环境变量 GEMINI_API_KEY 或 GOOGLE_API_KEY"}

    genai.configure(api_key=api_key)

    # 使用 Gemini 2.0 Flash 的 Google Search grounding
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash-exp",
        tools="google_search_retrieval",
    )

    # 加入时间限定
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y年%m月%d日")
    today_str = datetime.now().strftime("%Y年%m月%d日")
    full_query = f"""
！！极端重要：今天是 {today_str}。我需要你搜索以下主题的【最新、最前沿】信息（必须是 {cutoff} 之后的内容，最好是最近两天的爆发性热点）：
{query}

请返回：
1. 最新的热点事件和动态（**必须**注明绝对具体的发布日期和信息来源，例如：2025年x月x日，来自少数派。不要出现虚假日期）
2. 核心功能/亮点总结
3. 适合做内容的角度建议
4. 用户评价/讨论热度
"""

    try:
        response = model.generate_content(full_query)
        return {
            "success": True,
            "query": query,
            "result": response.text,
            "source": "gemini-grounding",
            "searched_at": datetime.now().isoformat(),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_with_custom_search(query: str, days: int = 7) -> dict:
    """
    使用 Google Custom Search API（需要 GOOGLE_API_KEY 和 GOOGLE_CSE_ID）
    """
    try:
        import requests
    except ImportError:
        return {"success": False, "error": "请安装 requests: pip install requests"}

    api_key = os.environ.get("GOOGLE_API_KEY")
    cse_id = os.environ.get("GOOGLE_CSE_ID")

    if not api_key or not cse_id:
        return {
            "success": False,
            "error": "请设置 GOOGLE_API_KEY 和 GOOGLE_CSE_ID 环境变量",
        }

    # 时间限定（过去 N 天）
    date_restrict = f"d{days}"  # Google Search 的日期限制参数

    params = {
        "key": api_key,
        "cx": cse_id,
        "q": query,
        "dateRestrict": date_restrict,
        "num": 10,
        "lr": "lang_zh-CN",  # 优先中文结果
    }

    try:
        resp = requests.get(
            "https://www.googleapis.com/customsearch/v1", params=params, timeout=15
        )
        data = resp.json()

        items = data.get("items", [])
        results = [
            {
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet"),
            }
            for item in items
        ]

        return {
            "success": True,
            "query": query,
            "results": results,
            "source": "google-custom-search",
            "searched_at": datetime.now().isoformat(),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def format_search_results(result: dict) -> str:
    """格式化搜索结果为 Markdown 情报报告"""
    if not result["success"]:
        return f"❌ 搜索失败：{result['error']}"

    output = [f"## 🔍 搜索情报报告"]
    output.append(f"**查询**：{result['query']}")
    output.append(f"**时间**：{result.get('searched_at', '未知')}")
    output.append(f"**来源**：{result.get('source', '未知')}")
    output.append("")

    if "result" in result:
        # Gemini grounding 的结果
        output.append(result["result"])
    elif "results" in result:
        # Custom Search API 的结果
        for i, item in enumerate(result["results"], 1):
            output.append(f"### {i}. {item['title']}")
            output.append(f"🔗 {item['link']}")
            output.append(f"{item['snippet']}")
            output.append("")

    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description="AI 工具号联网搜索工具")
    parser.add_argument("--query", required=True, help="搜索关键词")
    parser.add_argument("--days", type=int, default=7, help="只看最近 N 天的内容（默认7天）")
    parser.add_argument(
        "--method",
        choices=["gemini", "google"],
        default="gemini",
        help="搜索方式（gemini=Gemini grounding，google=Custom Search API）",
    )
    parser.add_argument("--json-output", action="store_true", help="输出 JSON 格式")
    args = parser.parse_args()

    print(f"🔍 搜索：{args.query}（最近 {args.days} 天）", file=sys.stderr)

    if args.method == "gemini":
        result = search_with_gemini_grounding(args.query, args.days)
    else:
        result = search_with_custom_search(args.query, args.days)

    if args.json_output:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_search_results(result))

    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
