# -*- coding: utf-8 -*-
import urllib.request
import urllib.parse
import json
import sys

# 获取access_token
def get_access_token(app_id, app_secret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            if 'access_token' in data:
                return data['access_token']
            else:
                print(f"Error: {data}")
                sys.exit(1)
    except Exception as e:
        print(f"Error getting access_token: {e}")
        sys.exit(1)

# 创建草稿
def create_draft(app_id, app_secret, title, content, author=None, digest=None, thumb_media_id=None, show_cover_pic=1):
    access_token = get_access_token(app_id, app_secret)
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"
    
    articles = [{
        "title": title,
        "author": author or "",
        "content": content,
        "digest": digest or "",
        "thumb_media_id": thumb_media_id or "",
        "show_cover_pic": show_cover_pic
    }]
    
    data = {
        "articles": articles
    }
    
    json_data = json.dumps(data, ensure_ascii=False).encode('utf-8')
    
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            if 'media_id' in result:
                return result['media_id']
            else:
                print(f"Error: {result}")
                sys.exit(1)
    except Exception as e:
        print(f"Error creating draft: {e}")
        sys.exit(1)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--app_id', required=True)
    parser.add_argument('--app_secret', required=True)
    parser.add_argument('--title', required=True)
    parser.add_argument('--content', required=True)
    parser.add_argument('--author', default='')
    parser.add_argument('--digest', default='')
    parser.add_argument('--thumb_media_id', default='')
    parser.add_argument('--show_cover_pic', type=int, default=1)
    
    args = parser.parse_args()
    
    media_id = create_draft(args.app_id, args.app_secret, args.title, args.content, 
                           args.author, args.digest, args.thumb_media_id, args.show_cover_pic)
    print(f"media_id: {media_id}")
