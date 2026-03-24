#!/usr/bin/env python3
"""
创建微信公众号文章草稿 - 使用urllib版本

功能：
- 调用微信公众号API创建文章草稿
- 支持单篇图文消息
- 返回草稿media_id

使用说明：
- 脚本接收app_id和app_secret作为参数
- 内部自动获取access_token
- 然后创建文章草稿
"""

import sys
import argparse
import json
import urllib.request
import urllib.parse
import urllib.error


def get_access_token(app_id, app_secret):
    """
    获取微信公众号access_token
    """
    url = "https://api.weixin.qq.com/cgi-bin/token"
    params = {
        "grant_type": "client_credential",
        "appid": app_id,
        "secret": app_secret
    }
    
    full_url = url + "?" + urllib.parse.urlencode(params)

    try:
        req = urllib.request.Request(full_url)
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))

        errcode = data.get("errcode", 0)
        if errcode != 0:
            errmsg = data.get("errmsg", "未知错误")
            raise Exception(f"获取access_token失败: 微信错误[{errcode}] {errmsg}")

        access_token = data.get("access_token")
        if not access_token:
            raise Exception("获取access_token失败: 响应中未找到access_token")

        return access_token

    except urllib.error.HTTPError as e:
        raise Exception(f"获取access_token失败: HTTP {e.code}, {e.read().decode('utf-8')}")
    except Exception as e:
        raise Exception(f"获取access_token失败: {str(e)}")


def create_draft(app_id=None, app_secret=None, title=None, content=None, digest=None, author=None, thumb_media_id=None, show_cover_pic=1):
    """
    创建微信公众号文章草稿
    """
    if not app_id or not app_secret:
        raise ValueError("缺少微信公众号配置，请提供 app_id 和 app_secret 参数")
    
    # 没有封面图片，输出文章内容而不发送请求
    if not thumb_media_id:
        return {
            "status": "no_cover",
            "message": "文章未发送：公众号文章必须有封面图片",
            "article": {
                "title": title,
                "content": content,
                "digest": digest,
                "author": author
            },
            "instruction": "请先生成封面图片，获取thumb_media_id后重新调用此脚本"
        }

    # 1. 获取access_token
    access_token = get_access_token(app_id, app_secret)

    # 2. 构建请求URL
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"

    # 3. 构建请求体数据结构
    articles = [{
        "title": title,
        "content": content,
        "thumb_media_id": thumb_media_id,
        "show_cover_pic": int(show_cover_pic)
    }]

    if digest:
        articles[0]["digest"] = digest
    if author:
        articles[0]["author"] = author

    request_data = {"articles": articles}
    json_data = json.dumps(request_data, ensure_ascii=False)

    # 4. 发起请求
    try:
        req = urllib.request.Request(
            url,
            data=json_data.encode('utf-8'),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))

        errcode = data.get("errcode", 0)
        if errcode != 0:
            errmsg = data.get("errmsg", "未知错误")
            error_msg = f"微信接口错误[{errcode}]: {errmsg}"
            raise Exception(error_msg)

        media_id = data.get("media_id")
        if not media_id:
            raise Exception("创建草稿失败: 未获取到media_id")

        return {
            "status": "success",
            "errcode": 0,
            "errmsg": "ok",
            "media_id": media_id
        }

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: 状态码 {e.code}, 响应内容: {e.read().decode('utf-8')}")
    except Exception as e:
        raise Exception(f"API调用失败: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="创建微信公众号文章草稿")
    parser.add_argument("--app_id", required=True, help="微信公众号AppID")
    parser.add_argument("--app_secret", required=True, help="微信公众号AppSecret")
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument("--content", required=True, help="文章HTML内容")
    parser.add_argument("--thumb_media_id", default=None, help="封面图片media_id（可选）")
    parser.add_argument("--digest", default=None, help="文章摘要")
    parser.add_argument("--author", default=None, help="作者名称")
    parser.add_argument("--show_cover_pic", type=int, choices=[0, 1], default=1, help="是否显示封面")

    args = parser.parse_args()

    try:
        result = create_draft(
            app_id=args.app_id,
            app_secret=args.app_secret,
            title=args.title,
            content=args.content,
            digest=args.digest,
            author=args.author,
            thumb_media_id=args.thumb_media_id,
            show_cover_pic=args.show_cover_pic
        )
        
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0)

    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
