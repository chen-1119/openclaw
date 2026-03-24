# -*- coding: utf-8 -*-
import os
os.environ['DASHSCOPE_API_KEY'] = 'sk-fbefc70743d04e2daed42e67f4b566ae'

from dashscope import ImageSynthesis

# 调用图像生成API - 使用可用的模型
response = ImageSynthesis.call(
    model=ImageSynthesis.Models.wanx_v1,
    prompt='Windows文件搜索工具Everything的封面图，简洁科技风格，深蓝色背景，显示文件名搜索图标，16:9横屏构图',
    size='1280*720'
)

print(f"Status code: {response.status_code}")

if response.status_code == 200:
    result = response.output
    print(f"Result: {result}")
    if result and 'results' in result:
        for item in result['results']:
            print(f"Image URL: {item.get('url')}")
else:
    print(f"Error: {response.code}, {response.message}")
    print(f"Full response: {response}")
