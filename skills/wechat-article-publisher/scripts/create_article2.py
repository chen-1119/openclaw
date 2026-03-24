# -*- coding: utf-8 -*-
import json
import urllib.request
import sys

app_id = "wx0c9d1828bf391e92"
app_secret = "21e3aef21b79d81be082d27400f41e4d"

# Article 2: 腾讯QClaw
title2 = "腾讯出手！微信就能遥控电脑干活，这款\"龙虾\"太强了"
content2 = open('article2.html', 'r', encoding='utf-8').read()
thumb_media_id2 = "BsMhPOjoOKaNBMICB-Glq5WJ7u9whRAnP6pi_4Qaq0HfWU_XgsqhEYosAVlEGYqp"
author = "Doki工具箱"

# Get access token
def get_access_token(app_id, app_secret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"
    with urllib.request.urlopen(url, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
        if 'access_token' in result:
            return result['access_token']
        else:
            print(f"Error getting token: {result}")
            sys.exit(1)

# Create draft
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
            print(json.dumps(result, indent=2, ensure_ascii=False))
            if 'media_id' in result:
                return result['media_id']
            return None
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"HTTP Error: {e.code}, {error_body}")
        return None

access_token = get_access_token(app_id, app_secret)
print(f"Token: {access_token[:20]}...")

media_id = create_draft(access_token, title2, content2, thumb_media_id2, author)

if media_id:
    print(f"\n=== Article 2 SUCCESS ===")
    print(f"media_id: {media_id}")
else:
    print("\n=== Article 2 FAILED ===")
