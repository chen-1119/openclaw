# -*- coding: utf-8 -*-
import json
import urllib.request
import urllib.parse
import sys

# 读取JSON数据
with open('draft_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

app_id = data['app_id']
app_secret = data['app_secret']
title = data['title']
content = data['content']
author = data.get('author', '')

# 获取access_token
def get_access_token(app_id, app_secret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"
    with urllib.request.urlopen(url, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
        if 'access_token' in result:
            return result['access_token']
        else:
            print(f"Error getting token: {result}")
            sys.exit(1)

# 尝试不传thumb_media_id创建草稿
def create_draft_no_cover(access_token, title, content, author):
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"
    
    # 不传thumb_media_id和show_cover_pic
    article = {
        "title": title,
        "author": author,
        "content": content
    }
    
    payload = {"articles": [article]}
    
    json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"Result: {result}")
            if 'media_id' in result:
                return result['media_id']
            return None
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"HTTP Error: {e.code}, {error_body}")
        return None

access_token = get_access_token(app_id, app_secret)
media_id = create_draft_no_cover(access_token, title, content, author)

if media_id:
    print(f"SUCCESS! media_id: {media_id}")
else:
    print("Failed - 微信公众号API要求必须有封面图片")
    print("需要生成一个封面图吗？")
