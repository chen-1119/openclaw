# -*- coding: utf-8 -*-
import os
os.environ['DASHSCOPE_API_KEY'] = 'sk-fbefc70743d04e2daed42e67f4b566ae'

import json
import urllib.request

api_key = os.environ.get('DASHSCOPE_API_KEY')

# 使用正确的 qwen-image-2.0 API (同步接口)
url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# 使用 qwen-image-2.0-pro 模型（推荐，有免费额度）
payload = {
    "model": "qwen-image-2.0-pro",
    "input": {
        "messages": [
            {
                "role": "user",
                "content": [
                    {"text": "Windows文件搜索工具Everything的封面图，简洁科技风格，深蓝色背景，显示文件名搜索图标，16:9横屏构图"}
                ]
            }
        ]
    },
    "parameters": {
        "size": "1280*720",
        "watermark": False,
        "prompt_extend": True
    }
}

print(f"Using qwen-image-2.0-pro model (free tier)...")
json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
req = urllib.request.Request(url, data=json_data, headers=headers)

try:
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode('utf-8'))
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('output') and result['output'].get('choices'):
            choices = result['output']['choices']
            if choices and choices[0].get('message'):
                content = choices[0]['message'].get('content', [])
                if content and content[0].get('image'):
                    image_url = content[0]['image']
                    print(f"\n=== SUCCESS ===")
                    print(f"Image URL: {image_url}")
except Exception as e:
    print(f"Error: {e}")
