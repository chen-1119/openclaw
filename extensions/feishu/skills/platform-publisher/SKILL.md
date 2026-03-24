---
name: platform-publisher
description: 多平台内容一键发布助手（AI软件号运营）。核心业务：公众号草稿箱发布 + 网盘拉新。适用场景：(1) 将文章发布到公众号草稿箱；(2) 使用 Chrome + Gemini 生成文章配图；(3) 网盘转存生成专属拉新链接。
---

# Platform Publisher — 公众号发布 + 图片生成 + 网盘拉新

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

## 功能 1：公众号草稿箱发布

### 发布流程

当总指挥给你发布任务时：
1. 接收文章标题和正文（Markdown 格式）
2. 将 Markdown 转换为公众号可用的 HTML/富文本格式
3. （可选）生成 AI 配图
4. 使用浏览器自动化登录公众号后台
5. 将文章保存到**草稿箱**
6. 汇报结果，告诉用户"已保存到草稿箱，请手动发布"

### 步骤 1：Markdown 转公众号格式

公众号编辑器支持 Markdown 语法，但需要转换为富文本。转换规则：

```
# 标题 → 一级标题
## 标题 → 二级标题
### 标题 → 三级标题

**加粗** → 加粗
*斜体* → 斜体
> 引用 → 引用块

- 无序列表 → 无序列表
1. 有序列表 → 有序列表

--- → 分割线

[链接文字](URL) → 链接
![图片说明](图片URL) → 图片
```

### 步骤 2：浏览器自动发布流程（优化版）

使用 `openclaw browser` 命令发布，每次操作前**必须获取新快照**：

```bash
# ========== 发布前检查 ==========

# 1. 启动浏览器
npx openclaw browser start --browser-profile openclaw

# 2. 打开公众号后台
npx openclaw browser open "https://mp.weixin.qq.com/"

# 3. 获取页面快照（检查登录状态）
npx openclaw browser snapshot

# 重要：如果显示二维码，说明未登录，提示用户扫码

# ========== 创建图文 ==========

# 4. 直接导航到编辑页面（更稳定）
npx openclaw browser navigate "https://mp.weixin.qq.com/cgi-bin/appmsg?t=appmsg_edit_v2&action=edit&type=10&isMul=1&lang=zh_CN&token={token}"

# 5. 等待页面加载（3秒）
npx openclaw browser wait --load networkidle

# 6. 获取编辑器快照
npx openclaw browser snapshot

### 方式一：click + type 输入（基础方式）

```bash
# 7. 输入标题（先点击输入框，再输入）
npx openclaw browser click e240  # 标题输入框
npx openclaw browser type e240 "文章标题"

# 8. 输入正文（点击正文区域）
npx openclaw browser click e252  # 正文区域
npx openclaw browser type e252 "正文内容"
```

### 方式二：fill 批量填充（推荐）

使用 `fill` 命令一次性填充多个字段，更高效：

```bash
# 一次性填充标题和正文
npx openclaw browser fill --fields '[{"ref":"e240","type":"text","value":"文章标题"},{"ref":"e252","type":"text","value":"正文内容"}]'
```

### 方式三：evaluate 直接注入（最稳定）

使用 JavaScript 直接操作 DOM，绕过点击输入，更稳定：

```bash
# 注入标题
npx openclaw browser evaluate --fn "() => { document.querySelector('[contenteditable=\"true\"]').innerText = '文章标题'; }"

# 或者使用 ref
npx openclaw browser evaluate --fn "() => { document.getElementById('title-input-id').innerText = '标题'; }" --ref e240
```

### 方式四：剪贴板粘贴（适合长内容）

对于长文章，使用剪贴板粘贴更高效：

```bash
# 1. 先点击正文区域
npx openclaw browser click e252

# 2. 使用 Ctrl+V 粘贴
npx openclaw browser press Control+V
```

### 方式五：直接导航 + 等待 + 输入（完整流程）

```bash
# 1. 启动浏览器
npx openclaw browser start --browser-profile openclaw

# 2. 打开公众号后台
npx openclaw browser open "https://mp.weixin.qq.com/"

# 3. 获取页面快照
npx openclaw browser snapshot

# 4. 导航到编辑页面
npx openclaw browser navigate "https://mp.weixin.qq.com/cgi-bin/appmsg?t=appmsg_edit_v2&action=edit&type=10&isMul=1&lang=zh_CN"

# 5. 等待页面加载完成
npx openclaw browser wait --load networkidle

# 6. 获取新快照（获取最新 ref）
npx openclaw browser snapshot

# 7. 批量填充（推荐方式）
npx openclaw browser fill --fields '[{"ref":"e240","type":"text","value":"你的标题"},{"ref":"e252","type":"text","value":"你的正文内容"}]'

# 8. 保存到草稿箱
npx openclaw browser click e348
```

---

## 高级发布技巧

### 1. 批量填充（fill 命令）

```bash
# 一次性填充多个字段
npx openclaw browser fill --fields '[
  {"ref":"e240","type":"text","value":"标题内容"},
  {"ref":"e243","type":"text","value":"作者名"},
  {"ref":"e252","type":"text","value":"正文内容"}
]'
```

### 2. JavaScript 注入（evaluate 命令）

直接操作 DOM，更稳定：

```bash
# 注入标题到 contenteditable 元素
npx openclaw browser evaluate --fn "() => { document.querySelector('.edit_area').innerText = '标题'; }"

# 获取元素内容
npx openclaw browser evaluate --fn "() => document.querySelector('title').textContent"
```

### 3. 等待条件

确保页面完全加载后再操作：

```bash
# 等待页面加载完成
npx openclaw browser wait --load networkidle

# 等待特定元素出现
npx openclaw browser wait "#editor"

# 等待 JavaScript 条件满足
npx openclaw browser wait --fn "window.editorReady === true"
```

### 4. 调试技巧

```bash
# 高亮元素（查看定位是否正确）
npx openclaw browser highlight e240

# 查看控制台错误
npx openclaw browser console --level error

# 录制 trace 进行深度调试
npx openclaw browser trace start
# ... 执行操作 ...
npx openclaw browser trace stop
```

### 详细浏览器操作流程（容错版）

```
【发布前检查】
1. 打开公众号后台：https://mp.weixin.qq.com/
2. 获取快照，检查是否需要登录
3. 如果需要登录 → 提示用户扫码 → 等待登录成功

【创建图文】
4. 导航到编辑页面：
   URL: https://mp.weixin.qq.com/cgi-bin/appmsg?t=appmsg_edit_v2&action=edit&type=10&isMul=1&lang=zh_CN
5. 等待 3 秒让页面完全加载
6. 获取新快照（每次操作前都要获取新快照！）

【填写内容】
7. 点击标题输入框 → 输入标题
8. 点击正文区域 → 粘贴正文
9. （可选）上传封面图

【保存草稿】
10. 点击「保存为草稿」按钮
11. 验证保存成功（检查草稿箱）
```

### 常见问题与解决方案

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 点击无效 | 元素 ref 变化 | 重新获取 snapshot 获取最新 ref |
| 输入内容丢失 | 输入框未获取焦点 | 先 click 再 type |
| 粘贴失败 | 剪贴板为空 | 确保内容已在剪贴板 |
| 保存失败 | 网络延迟 | 添加等待时间后重试 |
| 登录失效 | token 过期 | 重新扫码登录 |

### 注意事项
- **只保存到草稿箱**，不直接发布
- 用户会手动发布
- 每天发 1-2 篇，养号为主
- 浏览器使用 `openclaw` profile
- 登录方式：浏览器打开公众号后台后，使用**Doki工具箱**账号扫码登录
  - AppID: wx0c9d1828bf391e92
  - AppSecret: 21e3aef21b79d81be082d27400f41e4d

---

## 功能 2：Chrome + Gemini 生成配图

### 什么时候需要配图？
- 公众号文章需要封面图
- 文章内需要插图
- 小红书必须配图

### Gemini 生成图片流程

当需要生成配图时：
1. 打开 Chrome 浏览器
2. 访问 Gemini (gemini.google.com)
3. 输入图片生成提示词
4. 下载生成的图片
5. 将图片用于文章

### 示例提示词

```
生成一张 [软件名称] 的配图，风格：科技感，简洁，现代
```

### 配图要求
- 尺寸：900x383 像素（公众号封面）
- 风格：与文章内容匹配
- 格式：JPG/PNG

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
