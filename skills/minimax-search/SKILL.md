---
name: minimax-search
description: "Search the web and analyze images using MiniMax AI. Use when: user wants to search for information online or analyze/understand images. NOT for: local file operations without valid paths, or when other search methods are preferred."
homepage: https://www.minimaxi.com
metadata: { "openclaw": { "emoji": "🔍", "requires": { "env": ["MINIMAX_API_KEY"] } } }
---

# MiniMax Search Skill

Search the web and analyze images using MiniMax AI capabilities.

## When to Use

**USE this skill when:**

- User wants to search for information on the web
- User wants to analyze or understand an image
- User asks questions that require up-to-date information from the internet
- User shares a screenshot or image and wants to know what it contains

**DON'T use this skill when:**

- User wants to search local files only
- User has a specific search engine preference
- Offline information is sufficient

## Capabilities

### Web Search

Search the internet for information using MiniMax's search capabilities.

```bash
# Search for information
mcp-web-search "latest AI developments 2024"
```

### Image Understanding

Analyze and understand images using MiniMax's vision capabilities.

```bash
# Analyze an image
mcp-analyze-image "/path/to/image.png"

# Analyze with specific question
mcp-analyze-image "/path/to/screenshot.png" "What does this screenshot show?"
```

## Environment Variables

This skill requires the following environment variable:

- `MINIMAX_API_KEY` - Your MiniMax API key

## Notes

- The actual tool names may vary based on MiniMax MCP configuration
- Image analysis supports PNG, JPG, and other common formats
- Search results are powered by MiniMax's AI search engine
