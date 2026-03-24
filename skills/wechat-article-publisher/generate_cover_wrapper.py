# -*- coding: utf-8 -*-
import json
import subprocess
import sys

# 读取prompt
with open('cover_prompt.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    prompt = data['prompt']

print(f"Generating cover with prompt: {prompt}")

# 调用generate_cover.py
result = subprocess.run(
    [sys.executable, 'scripts/generate_cover.py', '--prompt', prompt, '--provider', 'google'],
    capture_output=True,
    text=True,
    encoding='utf-8'
)

print("STDOUT:", result.stdout)
print("STDERR:", result.stderr)
print("Return code:", result.returncode)
