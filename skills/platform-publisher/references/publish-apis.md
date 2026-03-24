# 平台 API 发布指南

## 微信公众号

### 前置条件
- 认证服务号（订阅号 API 权限有限）
- 获取 AppID 和 AppSecret
- 设置环境变量：`WX_APP_ID` / `WX_APP_SECRET`

### 发布流程
1. 获取 access_token
2. 上传封面图（素材接口）
3. 新建草稿（draft/add）
4. 发布草稿（freepublish/submit）

```python
import requests

def get_wx_token(app_id, app_secret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"
    return requests.get(url).json()["access_token"]

def create_draft(token, title, content, thumb_media_id):
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"
    data = {
        "articles": [{
            "title": title,
            "content": content,
            "thumb_media_id": thumb_media_id,
            "author": "",
            "need_open_comment": 1
        }]
    }
    return requests.post(url, json=data).json()
```

### 注意事项
- access_token 有效期 7200 秒，注意缓存
- 图文内容中的图片必须先上传到微信素材库
- 发布频率建议：每天不超过 4 条

---

## CSDN

### Cookie 方式（推荐）
1. 浏览器登录 CSDN，F12 获取 Cookie
2. 设置环境变量：`CSDN_COOKIE`

```python
import requests

def publish_csdn(title, content, tags, cookie):
    headers = {
        "Cookie": cookie,
        "User-Agent": "Mozilla/5.0...",
        "x-requested-with": "XMLHttpRequest"
    }
    data = {
        "title": title,
        "content": content,  # Markdown 格式
        "tags": tags,        # 逗号分隔
        "categories": "",
        "type": "original",
        "status": 0          # 0=发布，1=草稿
    }
    url = "https://bizapi.csdn.net/blog-console-api/v3/mdeditor/saveArticle"
    return requests.post(url, json=data, headers=headers).json()
```

---

## 掘金（扩展参考）

```python
# 掘金 API，需 x-auth-token
headers = {
    "x-auth-token": "YOUR_TOKEN"
}
# POST https://api.juejin.cn/content_api/v1/article/publish
```
