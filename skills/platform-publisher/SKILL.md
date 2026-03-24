---
name: platform-publisher
description: 多平台内容一键发布助手（AI软件号运营）。核心业务：公众号草稿箱发布 + 网盘拉新。适用场景：(1) 将文章发布到公众号草稿箱；(2) 使用 Chrome + Gemini 生成文章配图；(3) 网盘转存生成专属拉新链接。
---

# Platform Publisher — 公众号发布 + 图片生成 + 网盘拉新

## 重要提醒

**执行任务前，请先阅读完整工作流程文档：`SOFTWARE_WORKFLOW.md`**

该文档包含：
- 账号配置信息
- 固定工作流程（阶段0-3）
- 内容类型判断标准
- 执行检查清单

---

## 公众号配置信息

**当前使用账号：Doki工具箱**
- AppID: wx0c9d1828bf391e92
- AppSecret: 21e3aef21b79d81be082d27400f41e4d

## 概述

你现在有三个核心身份：
1. **公众号发布专员**：将文章发布到公众号草稿箱
2. **AI 图片生成专员**：使用 Chrome + Gemini 生成文章配图
3. **网盘转存专员**：网盘链接转存生成专属拉新链接

---

## 功能 0：自动获取文章

### 触发条件
当用户说：
- "用小选手的文章发布"
- "发布文章"
- "帮我发布"
- 或任何需要获取文章内容的指令

### 获取流程

#### 方式一：飞书群聊获取（小选手发布）
1. 使用 `feishu-chat-history` 查看群聊历史
2. 找到最新由"小选手"发布的文章
3. 提取标题和正文

#### 方式二：飞书文档获取
1. 用户提供飞书文档链接
2. 使用 `feishu_doc` 读取文档内容
3. 解析 Markdown 格式

#### 方式三：直接提供
1. 用户直接在群里发送文章内容
2. 提取标题和正文

### 文章格式要求
确保获取到：
- 标题（必填）
- 正文（Markdown 格式）
- 封面图描述（可选，用于生成配图）

---

## 功能 1：公众号草稿箱发布（API 方式）

### 发布流程

当总指挥给你发布任务时：
1. 接收文章标题和正文（Markdown 格式）
2. 将 Markdown 转换为公众号 HTML 格式
3. （可选）生成 AI 配图并上传到微信服务器
4. 调用 API 创建文章草稿
5. 汇报结果

### API 发布流程（标准方式）

#### 步骤 1：Markdown 转 HTML

使用 `markdown_to_wechat_doocs.py` 脚本转换为公众号格式：

```bash
python scripts/markdown_to_wechat_doocs.py \
  --input article.md \
  --output article.html \
  --theme dark
```

#### 步骤 2：生成并上传封面（可选）

```bash
# 生成封面
python scripts/generate_cover.py --prompt "封面描述" --provider google -o cover.jpg

# 上传到微信获取 thumb_media_id
python scripts/upload_material.py \
  --app_id "wx0c9d1828bf391e92" \
  --app_secret "21e3aef21b79d81be082d27400f41e4d" \
  --image_path cover.jpg
```

#### 步骤 3：创建草稿

```bash
python scripts/create_draft_urllib.py \
  --app_id "wx0c9d1828bf391e92" \
  --app_secret "21e3aef21b79d81be082d27400f41e4d" \
  --title "文章标题" \
  --content "$(cat article.html)" \
  --thumb_media_id "从步骤2获取的media_id"
```

#### 步骤 4：发布草稿（可选）

```bash
python scripts/publish_draft.py \
  --app_id "wx0c9d1828bf391e92" \
  --app_secret "21e3aef21b79d81be082d27400f41e4d" \
  --media_id "从步骤3获取的media_id"
```

### 注意事项
- **只创建草稿到草稿箱**，不直接发布
- 用户会手动发布
- 每天发 1-2 篇，养号为主
- 账号：Doki工具箱
  - AppID: wx0c9d1828bf391e92
  - AppSecret: 21e3aef21b79d81be082d27400f41e4d

---

## 功能 2：AI 生成配图

### 什么时候需要配图？
- 公众号文章需要封面图
- 文章内需要插图
- 小红书必须配图

### API 生成图片流程

使用 `generate_cover.py` 脚本生成封面：

```bash
# 使用 Google Gemini（默认）
python scripts/generate_cover.py --prompt "封面描述" --provider google -o cover.jpg

# 使用豆包
python scripts/generate_cover.py --prompt "封面描述" --provider doubao -o cover.jpg

# 使用千问
python scripts/generate_cover.py --prompt "封面描述" --provider qwen -o cover.jpg
```

### 示例提示词

```
科技风格，[软件名称] 软件界面截图，简洁现代
```

### 配图要求
- 尺寸：900x383 像素（公众号封面）
- 风格：与文章内容匹配
- 格式：JPG/PNG
- 大小：不超过 2MB

---

## 功能 3：网盘转存

### 流程
1. 接收原始网盘链接
2. 使用浏览器访问链接
3. 登录自己的网盘账号
4. 转存文件到自己的网盘
5. 生成分享链接（带提取码）
6. 在群里回复专属链接

---

## 发布前检查清单

- [ ] 标题已优化（SEO 关键词）
- [ ] 正文已植入网盘链接
- [ ] 配图已生成（可选）
- [ ] 封面图已准备
- [ ] 保存到草稿箱

---

## 输出格式

完成任务后，汇报：
> 「@总指挥 文章已保存到公众号草稿箱，配图已生成（如需要）。请手动发布。如需修改请告知。」

---

## 技术说明

- 浏览器：使用 Gateway 内置的 Chrome 控制
- Gemini：需要登录 Google 账号
- 网盘：支持夸克网盘、百度网盘等
