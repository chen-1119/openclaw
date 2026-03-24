#!/usr/bin/env python3
"""
搜索竞品公众号文章
通过搜索引擎查找公众号发布的公开文章

用法:
    python search_articles.py "竞品公众号名称"
"""

import json
import sys
import os
import argparse
import urllib.request
import urllib.parse
import re
from datetime import datetime


def build_search_url(keyword: str, page: int = 1) -> str:
    """构建搜索引擎URL"""
    # 使用百度搜索 (Baidu) 搜索微信公众号文章
    query = f"site:mp.weixin.qq.com {keyword}"
    encoded_query = urllib.parse.quote(query)

    # 百度搜索
    if page == 1:
        return f"https://www.baidu.com/s?wd={encoded_query}&pn=0"
    else:
        pn = (page - 1) * 10
        return f"https://www.baidu.com/s?wd={encoded_query}&pn={pn}"


def build_bing_url(keyword: str, page: int = 1) -> str:
    """构建Bing搜索URL"""
    query = f"site:mp.weixin.qq.com {keyword}"
    encoded_query = urllib.parse.quote(query)
    first = (page - 1) * 10 + 1
    return f"https://www.bing.com/search?q={encoded_query}&first={first}"


def extract_article_info(url: str, title: str = "", snippet: str = "") -> dict:
    """从搜索结果中提取文章信息"""
    article_info = {
        "title": title,
        "link": url,
        "source": "baidu" if "baidu" in url else "bing",
        "publish_time": "",
        "digest": snippet[:200] if snippet else ""
    }

    # 从URL中提取__biz和mid
    biz_match = re.search(r'__biz=([^&]+)', url)
    if biz_match:
        article_info["biz"] = biz_match.group(1)

    mid_match = re.search(r'/([^/]+)\?*.*$', url)
    if mid_match:
        article_info["mid"] = mid_match.group(1)

    return article_info


def parse_baidu_results(html: str) -> list:
    """解析百度搜索结果"""
    articles = []

    # 百度搜索结果中的文章链接模式
    # <h3 class="c-title"><a href="...">标题</a></h3>
    # <div class="c-summary">摘要...</div>

    # 提取标题和链接
    title_pattern = re.compile(r'<h3[^>]*class="c-title"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>([^<]+)</a>', re.DOTALL | re.IGNORECASE)
    summary_pattern = re.compile(r'<div[^>]*class="c-summary"[^>]*>([^<]+)', re.DOTALL | re.IGNORECASE)

    titles = title_pattern.findall(html)
    summaries = summary_pattern.findall(html)

    for i, (url, title) in enumerate(titles):
        title = re.sub(r'<[^>]+>', '', title).strip()
        snippet = summaries[i] if i < len(summaries) else ""
        snippet = re.sub(r'<[^>]+>', '', snippet).strip()

        if "mp.weixin.qq.com" in url and title:
            articles.append(extract_article_info(url, title, snippet))

    return articles


def parse_bing_results(html: str) -> list:
    """解析Bing搜索结果"""
    articles = []

    # Bing搜索结果中的文章链接模式
    # <li class="b_algo"><h2><a href="...">标题</a></h2><p>摘要...</p></li>

    # 更通用的模式
    pattern = re.compile(r'<li[^>]*class="b_algo"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>([^<]+)</a>.*?<p[^>]*>([^<]+)</p>', re.DOTALL | re.IGNORECASE)

    matches = pattern.findall(html)

    for url, title, snippet in matches:
        title = re.sub(r'<[^>]+>', '', title).strip()
        snippet = re.sub(r'<[^>]+>', '', snippet).strip()

        if "mp.weixin.qq.com" in url and title:
            articles.append(extract_article_info(url, title, snippet))

    return articles


def search_articles(keyword: str, max_results: int = 10) -> dict:
    """
    搜索公众号文章

    Args:
        keyword: 搜索关键词（竞品公众号名称）
        max_results: 最大结果数

    Returns:
        包含文章列表的字典
    """
    if not keyword or not keyword.strip():
        return {
            "success": False,
            "error": "关键词不能为空",
            "articles": []
        }

    articles = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
    }

    try:
        # 先尝试百度搜索
        page = 1
        while len(articles) < max_results:
            url = build_search_url(keyword, page)

            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as response:
                # 处理响应编码
                content = response.read()
                try:
                    html = content.decode('utf-8')
                except UnicodeDecodeError:
                    try:
                        html = content.decode('gbk', errors='replace')
                    except:
                        html = content.decode('latin1', errors='replace')

            page_articles = parse_baidu_results(html)
            if not page_articles:
                # 如果百度没有结果，尝试Bing
                break

            articles.extend(page_articles)
            page += 1

            if page > 5:  # 最多翻5页
                break

        # 如果百度结果不够，尝试Bing
        if len(articles) < max_results:
            page = 1
            while len(articles) < max_results:
                url = build_bing_url(keyword, page)

                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=30) as response:
                    content = response.read()
                    try:
                        html = content.decode('utf-8')
                    except UnicodeDecodeError:
                        try:
                            html = content.decode('gbk', errors='replace')
                        except:
                            html = content.decode('latin1', errors='replace')

                page_articles = parse_bing_results(html)
                if not page_articles:
                    break

                # 去重
                existing_links = set(a['link'] for a in articles)
                for article in page_articles:
                    if article['link'] not in existing_links:
                        articles.append(article)

                page += 1
                if page > 3:
                    break

        # 去重
        seen = set()
        unique_articles = []
        for article in articles:
            if article['link'] not in seen:
                seen.add(article['link'])
                unique_articles.append(article)

        articles = unique_articles[:max_results]

        return {
            "success": True,
            "keyword": keyword,
            "count": len(articles),
            "articles": articles,
            "timestamp": datetime.now().isoformat()
        }

    except urllib.error.HTTPError as e:
        return {
            "success": False,
            "error": f"HTTP错误: {e.code}",
            "articles": []
        }
    except urllib.error.URLError as e:
        return {
            "success": False,
            "error": f"网络错误: {str(e.reason)}",
            "articles": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"搜索异常: {str(e)}",
            "articles": []
        }


def main():
    parser = argparse.ArgumentParser(description="搜索竞品公众号文章")
    parser.add_argument("keyword", nargs="?", help="竞品公众号名称")
    parser.add_argument("--count", "-c", type=int, default=10, help="最大结果数，默认10")
    parser.add_argument("--json", "-j", action="store_true", help="输出JSON格式")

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
        result = search_articles(keyword, args.count)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["success"]:
            print(f"\n=== 搜索结果: '{result['keyword']}' ===")
            print(f"找到 {result['count']} 篇相关文章:\n")
            for i, article in enumerate(result["articles"], 1):
                print(f"{i}. {article['title']}")
                print(f"   链接: {article['link']}")
                if article.get('digest'):
                    print(f"   摘要: {article['digest'][:100]}...")
                print()
        else:
            print(f"搜索失败: {result['error']}", file=sys.stderr)

    sys.exit(0 if result.get("success") else 1)


if __name__ == "__main__":
    main()
