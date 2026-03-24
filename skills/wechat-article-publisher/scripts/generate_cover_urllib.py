#!/usr/bin/env python3
"""
生成微信公众号文章封面图片 - 使用urllib和Google Gemini
"""

import sys
import argparse
import json
import base64
import urllib.request
import urllib.parse
import urllib.error
import os


def generate_cover_google(prompt: str, api_key: str, model: str = "gemini-2.0-flash-exp") -> dict:
    """使用 Google Gemini 生成封面图片"""
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    params = {"key": api_key}

    request_data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "responseModalities": "image"
        }
    }

    print(f"正在使用 Google Gemini 生成封面图片...", file=sys.stderr)

    json_data = json.dumps(request_data).encode('utf-8')
    
    try:
        req = urllib.request.Request(
            url + "?" + urllib.parse.urlencode(params),
            data=json_data,
            headers={"Content-Type": "application/json"},
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=180) as response:
            data = json.loads(response.read().decode('utf-8'))

        if data.get("error"):
            error_info = data["error"]
            raise Exception(f"Google API错误: {error_info.get('message', '未知错误')}")

        # 解析响应
        candidates = data.get("candidates", [])
        if not candidates:
            raise Exception("生成图片失败: 响应中未找到候选结果")

        content = candidates[0].get("content", {})
        parts = content.get("parts", [])

        # 查找图片数据
        image_data = None
        mime_type = "image/png"
        for part in parts:
            if "inlineData" in part:
                inline_data = part["inlineData"]
                image_data = inline_data.get("data")
                mime_type = inline_data.get("mime_type", "image/png")
                break

        if not image_data:
            raise Exception("生成图片失败: 响应中未找到图片数据")

        return {
            "success": True,
            "provider": "google",
            "model": model,
            "image_data": image_data,
            "mime_type": mime_type
        }

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: 状态码 {e.code}, 响应内容: {e.read().decode('utf-8')}")
    except Exception as e:
        raise Exception(f"生成图片失败: {str(e)}")


def save_image(image_data: str, output_path: str, mime_type: str):
    """保存base64图片到文件"""
    # 解码base64
    image_bytes = base64.b64decode(image_data)
    
    # 根据mime类型确定扩展名
    ext_map = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp"
    }
    ext = ext_map.get(mime_type, ".png")
    
    # 如果没有指定扩展名，自动添加
    if not output_path.endswith(ext):
        output_path = output_path + ext
    
    # 保存图片
    with open(output_path, 'wb') as f:
        f.write(image_bytes)
    
    return output_path


def main():
    parser = argparse.ArgumentParser(description="生成公众号文章封面图片")
    parser.add_argument("--prompt", "-p", required=True, help="图片提示词")
    parser.add_argument("--api_key", required=True, help="Google API Key")
    parser.add_argument("--output", "-o", required=True, help="输出图片路径")
    parser.add_argument("--model", default="gemini-2.0-flash-exp", help="Gemini模型")

    args = parser.parse_args()

    try:
        # 生成图片
        result = generate_cover_google(args.prompt, args.api_key, args.model)
        
        # 保存图片
        output_path = save_image(result["image_data"], args.output, result["mime_type"])
        
        file_size = os.path.getsize(output_path) / 1024
        print(f"封面图片已保存到: {output_path}", file=sys.stderr)
        print(f"图片大小: {file_size:.1f}KB", file=sys.stderr)
        
        # 输出结果
        print(json.dumps({
            "success": True,
            "local_path": output_path,
            "file_size_kb": file_size,
            "mime_type": result["mime_type"]
        }, ensure_ascii=False, indent=2))
        
        sys.exit(0)

    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
