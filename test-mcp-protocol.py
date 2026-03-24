#!/usr/bin/env python3
"""Test MiniMax MCP Protocol"""
import json
import subprocess
import sys

env = {
    "MINIMAX_API_KEY": "sk-cp-uTdKubKkVnrbJDjyc1zsF1PYfWG01MOPD-qXE-7L7VAPr35ctvw6eVcVuuCtps9_0vG9cPjS6_L-u4ZpC5gNI9S7VK1VsCZmwA68PY_T6U---rMBGNUZr1I",
    "MINIMAX_API_HOST": "https://api.minimaxi.com",
}

proc = subprocess.Popen(
    ["C:\\Users\\ASUS\\.local\\bin\\uvx.exe", "minimax-coding-plan-mcp", "-y"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    env=env,
    text=True
)

# Send initialize request
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1.0.0"}
    }
}
proc.stdin.write(json.dumps(init_request) + "\n")
proc.stdin.flush()

# Send notifications
proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
proc.stdin.flush()

# Send listTools request
list_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}
proc.stdin.write(json.dumps(list_request) + "\n")
proc.stdin.flush()

# Read responses
import select
outputs = []
def read_stdout(timeout=5.0):
    import time
    start = time.time()
    while time.time() - start < timeout:
        if select.select([proc.stdout], [], [], 0.1)[0]:
            line = proc.stdout.readline()
            if line:
                outputs.append(line)
    return outputs

lines = read_stdout()
for line in lines:
    print(line.strip())

proc.terminate()
stdout, stderr = proc.communicate(timeout=3)
for line in stdout.splitlines():
    if line.strip():
        outputs.append(line)

print("=== All Output ===")
for o in outputs:
    print(o.strip())

if stderr:
    print("=== STDERR ===")
    print(stderr)