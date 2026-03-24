$env:MINIMAX_API_KEY = "sk-cp-uTdKubKkVnrbJDjyc1zsF1PYfWG01MOPD-qXE-7L7VAPr35ctvw6eVcVuuCtps9_0vG9cPjS6_L-u4ZpC5gNI9S7VK1VsCZmwA68PY_T6U---rMBGNUZr1I"
$env:MINIMAX_API_HOST = "https://api.minimaxi.com"
$env:UV_NO_CACHE = "1"

# Test running minimax-coding-plan-mcp in stdin/stdout mode (MCP protocol)
# This simulates what the SDK does
Write-Host "=== Testing MCP Server ==="
Write-Host "API_HOST: $env:MINIMAX_API_HOST"
Write-Host "API_KEY set: $($env:MINIMAX_API_KEY.Length > 0)"

# Run with timeout - MCP servers read from stdin
$proc = Start-Process -FilePath "C:\Users\ASUS\.local\bin\uvx.exe" -ArgumentList "minimax-coding-plan-mcp","-y" -PassThru -NoNewWindow -RedirectStandardInput -RedirectStandardOutput "$env:TEMP\mcp_stdout.txt" -RedirectStandardError "$env:TEMP\mcp_stderr.txt"

Start-Sleep 3

if ($proc.HasExited) {
    Write-Host "Process exited with code: $($proc.ExitCode)"
    Write-Host "STDERR: $(Get-Content '$env:TEMP\mcp_stderr.txt' -Raw)"
    Write-Host "STDOUT: $(Get-Content '$env:TEMP\mcp_stdout.txt' -Raw)"
} else {
    Write-Host "Process is running (PID: $($proc.Id))"
    Stop-Process $proc.Id -Force -EA SilentlyContinue
}

# Try a simpler test - just run with JSON-RPC initialize
Write-Host "=== Simple Test ==="
$testOutput = & "C:\Users\ASUS\.local\bin\uvx.exe" minimax-coding-plan-mcp -y 2>&1
Write-Host "Output: $testOutput"