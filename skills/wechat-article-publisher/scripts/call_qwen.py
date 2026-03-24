# -*- coding: utf-8 -*-
import os
import sys

# 设置环境变量
os.environ['DASHSCOPE_API_KEY'] = 'sk-fbefc70743d04e2daed42e67f4b566ae'

# 导入并调用generate_cover_qwen
sys.path.insert(0, 'D:\\openclaw\\skills\\wechat-article-publisher\\scripts')

# 直接调用
from generate_cover import generate_cover_qwen

try:
    result = generate_cover_qwen(
        prompt="Windows文件搜索工具Everything的封面图，简洁科技风格，深蓝色背景，显示文件名搜索图标，16:9横屏构图",
        size="1280*720"
    )
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
