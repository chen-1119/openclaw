#!/usr/bin/env python3
"""
从飞书群获取消息，查找movie-writer发布的公众号版本文章
"""
import json
import os
import sys
import urllib.request

# 尝试从多个位置加载飞书凭证
def load_feishu_config():
    """尝试加载飞书配置"""
    possible_paths = [
        os.path.expanduser('~/.openclaw-autoclaw/openclaw.json'),
        os.path.expanduser('~/.openclaw/openclaw.json'),
        'D:/openclaw/workspace/.openclaw/openclaw.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            try:
                with open(path) as f:
                    data = json.load(f)
                    # 尝试不同的结构
                    if 'channels' in data and 'feishu' in data['channels']:
                        feishu = data['channels']['feishu']
                        if 'appId' in feishu and 'appSecret' in feishu:
                            return feishu['appId'], feishu['appSecret']
                        if 'accounts' in feishu:
                            for account_id, account in feishu['accounts'].items():
                                if account and 'appId' in account:
                                    return account['appId'], account['appSecret']
            except Exception as e:
                print(f"尝试 {path} 失败: {e}", file=sys.stderr)
                continue
    return None, None

app_id, app_secret = load_feishu_config()
if not app_id or not app_secret:
    print("错误: 无法找到飞书配置")
    print("尝试的位置:")
    print("  - ~/.openclaw-autoclaw/openclaw.json")
    print("  - ~/.openclaw/openclaw.json")
    print("  - D:/openclaw/workspace/.openclaw/openclaw.json")
    sys.exit(1)

print(f"找到飞书配置: app_id={app_id[:10]}...")

# 获取 token
req = urllib.request.Request(
    'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal',
    data=json.dumps({'app_id': app_id, 'app_secret': app_secret}).encode(),
    headers={'Content-Type': 'application/json'}
)
try:
    resp = urllib.request.urlopen(req)
    token_data = json.loads(resp.read())
    token = token_data.get('tenant_access_token')
    if not token:
        print("错误: 无法获取 tenant_access_token")
        sys.exit(1)
except Exception as e:
    print(f"错误: 获取 token 失败 - {e}")
    sys.exit(1)

print(f"获取到 token: {token[:20]}...")

# 获取群消息
chat_id = 'oc_f5f241910af8f8fd9e8caa4a85e405d1'
url = f'https://open.feishu.cn/open-apis/im/v1/messages?container_id_type=chat&container_id={chat_id}&page_size=50'

req2 = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
try:
    resp2 = urllib.request.urlopen(req2)
    data = json.loads(resp2.read())
except Exception as e:
    print(f"错误: 获取消息失败 - {e}")
    sys.exit(1)

messages = data.get('data', {}).get('items', [])
print(f"获取到 {len(messages)} 条消息")

# 查找 movie-writer 发送的内容
for msg in messages:
    sender_id = msg.get('sender', {}).get('id', '')
    sender_type = msg.get('sender', {}).get('sender_type', '')
    msg_type = msg.get('msg_type', '')
    create_time = msg.get('create_time', '')
    
    content_str = msg.get('body', {}).get('content', '{}')
    try:
        content = json.loads(content_str)
    except:
        content = {'text': content_str}
    
    text = ''
    if msg_type == 'text':
        text = content.get('text', '')
    elif msg_type == 'post':
        title = content.get('title', '')
        text_parts = []
        for row in content.get('content', []):
            for item in row:
                if item.get('tag') == 'text':
                    text_parts.append(item.get('text', ''))
        text = title + ' | ' + ''.join(text_parts)
    
    # 查找包含"公众号"关键词的消息，或者来自 movie-writer 的消息
    if 'movie-writer' in sender_id.lower() or '公众号' in text or 'article' in text.lower():
        print(f"\n=== 找到可能相关文章 ===")
        print(f"sender_id: {sender_id}")
        print(f"type: {msg_type}")
        print(f"time: {create_time}")
        print(f"content: {text[:500]}")
        print()
