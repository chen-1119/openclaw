#!/usr/bin/env python3
"""
上传图片到微信公众号 - 使用urllib版本
"""

import sys
import argparse
import json
import urllib.request
import urllib.parse
import urllib.error
import os
from random import SystemRandom


def get_access_token(app_id, app_secret):
    """获取微信公众号access_token"""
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

    except Exception as e:
        raise Exception(f"获取access_token失败: {str(e)}")


def upload_image(app_id, app_secret, image_path):
    """上传图片到微信公众号素材库"""
    # 获取access_token
    access_token = get_access_token(app_id, app_secret)
    
    # 构建请求URL - 使用 media/upload (不是 uploadimg)
    # uploadimg 返回图片URL，用于文章内图
    # media/upload 返回 media_id，用于封面 thumb_media_id
    url = f"https://api.weixin.qq.com/cgi-bin/media/upload?access_token={access_token}&type=image"
    
    # 读取图片文件
    if not os.path.exists(image_path):
        raise Exception(f"图片文件不存在: {image_path}")
    
    # 获取文件扩展名
    _, ext = os.path.splitext(image_path)
    ext = ext.lower()
    
    # 根据扩展名确定MIME类型
    mime_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif',
        '.bmp': 'image/bmp'
    }
    mime_type = mime_types.get(ext, 'image/jpeg')
    
    # 读取图片数据
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # 构建multipart/form-data请求
    boundary = '----------' + str(SystemRandom().randint(1000000000, 9999999999))
    
    body = f'--{boundary}\r\n'.encode('utf-8')
    body += f'Content-Disposition: form-data; name="media"; filename="cover{ext}"\r\n'.encode('utf-8')
    body += f'Content-Type: {mime_type}\r\n\r\n'.encode('utf-8')
    body += image_data
    body += f'\r\n--{boundary}--\r\n'.encode('utf-8')
    
    try:
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                'Content-Type': f'multipart/form-data; boundary={boundary}',
                'Content-Length': str(len(body))
            },
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.loads(response.read().decode('utf-8'))

        errcode = data.get("errcode", 0)
        if errcode != 0:
            errmsg = data.get("errmsg", "未知错误")
            raise Exception(f"上传图片失败: 微信错误[{errcode}] {errmsg}")

        # media/upload 返回 media_id，uploadimg 返回 url
        media_id = data.get("media_id")
        url_result = data.get("url")

        return {
            "success": True,
            "url": url_result,
            "media_id": media_id
        }

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: 状态码 {e.code}, 响应内容: {e.read().decode('utf-8')}")
    except Exception as e:
        raise Exception(f"上传图片失败: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="上传图片到微信公众号素材库")
    parser.add_argument("--app_id", required=True, help="微信公众号AppID")
    parser.add_argument("--app_secret", required=True, help="微信公众号AppSecret")
    parser.add_argument("--image_path", required=True, help="图片文件路径")

    args = parser.parse_args()

    try:
        result = upload_image(args.app_id, args.app_secret, args.image_path)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0)

    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
