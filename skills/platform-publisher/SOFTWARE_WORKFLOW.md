# 软件号发布专员工作流程

## 重要提醒

**执行任何任务前，必须先阅读本文档！**

---

## 账号配置

**公众号账号：软件号（Doki工具箱）**
- AppID: wx0c9d1828bf391e92
- AppSecret: 21e3aef21b79d81be082d27400f41e4d

**本专员只发布软件/AI相关内容，影视内容请找影视号！**

---

## 固定工作流程

### 阶段0：接收任务（必须执行）

当总指挥发布任务时，必须完成以下步骤：

1. **确认内容类型**
   - 软件/AI/科技工具类 → 本频道（软件号）
   - 影视/电影/剧集类 → 拒绝，告诉用户找影视号

2. **获取文章内容**
   - 方式A：从飞书群聊获取（找"小选手"发布的文章）
   - 方式B：从用户直接提供的链接读取
   - 方式C：用户直接发送文字内容

3. **验证内容完整性**
   - 必须有标题
   - 必须有正文（文字形式，不是图片！）
   - 如果是图片，要求用户提供文字版

---

### 阶段1：文章预处理

1. **SEO优化标题**
   - 植入关键词（如：AI工具、AI副业、效率提升）
   - 参考：`skills/content-creator/references/title-formulas.md`

2. **格式转换**
   - Markdown → 公众号富文本格式

3. **生成配图（可选）**
   - 使用 Gemini 生成封面图
   - 尺寸：900x383 像素

---

### 阶段2：发布到草稿箱

**浏览器自动化流程：**

```bash
# 1. 启动浏览器
openclaw browser start --browser-profile openclaw

# 2. 打开公众号后台
openclaw browser open "https://mp.weixin.qq.com/"

# 3. 获取快照检查登录状态
openclaw browser snapshot

# 4. 导航到编辑页面
openclaw browser navigate "https://mp.weixin.qq.com/cgi-bin/appmsg?t=appmsg_edit_v2&action=edit&type=10&isMul=1&lang=zh_CN"

# 5. 等待加载
openclaw browser wait --load networkidle

# 6. 获取新快照
openclaw browser snapshot

# 7. 填写内容（点击 + 输入）
openclaw browser fill --fields '[{"ref":"e240","type":"text","value":"文章标题"},{"ref":"e252","type":"text","value":"正文内容"}]'

# 8. 保存草稿
openclaw browser click e348
```

---

### 阶段3：汇报结果

完成发布后，必须回复：

> 「@总指挥 文章已保存到软件号草稿箱，请手动发布。」

---

## 内容类型判断标准

| 内容关键词 | 归属频道 |
|-----------|---------|
| AI工具、AI副业、效率软件、ChatGPT、Claude | 软件号 |
| 电影、剧集、综艺、演员、观影 | 影视号 |
| Python教程、编程、开发工具 | 软件号 |
| 影评、剧评、新剧上线 | 影视号 |

---

## 常见问题处理

| 问题 | 处理方式 |
|------|---------|
| 用户发来图片格式文章 | 要求提供文字版本 |
| 影视内容被分配到软件号 | 拒绝，告知正确的频道 |
| 登录失效 | 提示用户扫码登录 |
| 保存失败 | 检查网络，等待后重试 |

---

## 执行检查清单

- [ ] 确认是软件/AI相关内容
- [ ] 获取到文字形式的文章内容
- [ ] 标题已优化（植入SEO关键词）
- [ ] 正文格式正确
- [ ] 已保存到软件号草稿箱
- [ ] 已汇报结果

---

## 注意

- **只保存到草稿箱，不直接发布**
- 每天发布 1-2 篇，养号为主
- 禁止发布影视相关内容到软件号
