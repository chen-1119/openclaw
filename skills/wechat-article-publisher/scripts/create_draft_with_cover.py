# -*- coding: utf-8 -*-
import json
import urllib.request
import urllib.parse
import sys

# 读取JSON数据
with open('draft_with_cover.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

app_id = data['app_id']
app_secret = data['app_secret']
title = data['title']
content = data['content']
thumb_media_id = data['thumb_media_id']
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

# 创建草稿
def create_draft(access_token, title, content, thumb_media_id, author):
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"
    
    article = {
        "title": title,
        "author": author,
        "content": content,
        "thumb_media_id": thumb_media_id,
        "show_cover_pic": 1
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
print(f"Token: {access_token[:20]}...")

media_id = create_draft(access_token, title, content, thumb_media_id, author)

if media_id:
    print(f"✅ 成功！media_id: {media_id}")
else:
    print("❌ 创建草稿失败")
