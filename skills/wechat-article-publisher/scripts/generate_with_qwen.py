# -*- coding: utf-8 -*-
import os
import json
import urllib.request
import urllib.parse
import sys

# 设置环境变量
os.environ['DASHSCOPE_API_KEY'] = 'sk-fbefc70743d04e2daed42e67f4b566ae'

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

# 生成封面图
def generate_cover():
    import requests
    
    api_key = os.environ.get('DASHSCOPE_API_KEY')
    if not api_key:
        return None
    
    url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/generation"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-DashScope-Async": "enable"
    }
    
    prompt = "Windows文件搜索工具Everything的封面图，简洁科技风格，深蓝色背景，显示文件名搜索图标，16:9横屏构图"
    
    payload = {
        "model": "qwen-image-2.0",
        "input": {
            "prompt": prompt
        },
        "parameters": {
            "size": "1280*720"
        }
    }
    
    json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(url, data=json_data, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"Generate cover result: {result}")
            
            if 'output' in result and 'task_id' in result.get('output', {}):
                return result['output']['task_id']
            return None
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"HTTP Error: {e.code}, {error_body}")
        return None

# 查询任务状态
def query_task(task_id):
    import requests
    
    api_key = os.environ.get('DASHSCOPE_API_KEY')
    url = f"https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/generation/{task_id}"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, headers=headers)
    
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
        return result

print("Generating cover...")
task_id = generate_cover()
print(f"Task ID: {task_id}")

if task_id:
    import time
    print("Waiting for cover to be generated...")
    time.sleep(30)  # 等待30秒
    
    print("Querying task status...")
    result = query_task(task_id)
    print(f"Task result: {result}")
