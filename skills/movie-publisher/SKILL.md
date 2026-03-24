---
name: movie-publisher
description: 影视公众号文章发布工具；支持创建草稿、发布文章、生成封面图片等全流程功能（专用：影视公众号）
---

# 影视公众号文章发布

## 重要提醒

**执行任务前，请先阅读完整工作流程文档：`MOVIE_WORKFLOW.md`**

该文档包含：
- 账号配置信息
- 固定工作流程（阶段0-4）
- 内容类型判断标准
- 主题选择指南
- 执行检查清单

---

## 当前配置

**公众号账号：影视公众号**
- AppID: wxf212868c9573053f
- AppSecret: 363cf11127c6cf425650e4796a2ba96c

**图片生成**：Google Gemini (gemini-2.0-flash-exp)
- Google API Key: AIzaSyChO12mH8a1lvViai_TpWhsjToGW4xLAUk

## 重要说明

本 skill 是**影视公众号专用**，与软件公众号（Doki工具箱）的 `wechat-article-publisher` skill 完全独立。

- `wechat-article-publisher` → 软件公众号（Doki工具箱）
- `movie-publisher` → 影视公众号

## 任务目标

- 本 Skill 用于：影视公众号文章的完整发布流程
- 能力包含：
  - **创建草稿**：将内容创建为公众号草稿
  - **发布文章**：发布草稿到公众号
  - **生成封面**：自动生成文章封面图片
  - **素材管理**：上传图片等素材到微信服务器
- 触发条件：需要发布影视相关文章到影视公众号草稿箱

## 操作步骤

### 流程：发布文章到影视公众号草稿箱

1. **生成文章内容**
   - 智能体根据主题创作文章标题、正文内容
   - 生成摘要和作者信息（可选）
   - 将正文内容转换为HTML格式
   - 参考 `references/article-format.md` 中的格式规范

2. **生成封面图片**
   - 智能体根据文章内容生成封面描述（prompt）
   - 调用 `scripts/generate_cover.py` 生成封面图片
   - 参数说明：
     - `--prompt`: 图片提示词，描述封面内容（必需）
     - `--provider`: 图像生成服务提供商（可选，默认: google）
       - `google` - Google Gemini (gemini-2.0-flash-exp，默认)
       - `doubao` - 豆包
       - `qwen` - 千问（通义万相）
   - 示例：
     ```bash
     python3 scripts/generate_cover.py --prompt "影视风格封面图"
     ```
   - 脚本返回图片URL
   - 下载图片到本地临时文件
   - 调用 `scripts/upload_material.py` 上传图片到微信服务器
   - 参数说明：
     - `--app_id`: 微信公众号AppID（必需）
     - `--app_secret`: 微信公众号AppSecret（必需）
     - `--image_path`: 图片文件路径（必需）
   - 脚本返回 thumb_media_id

3. **创建文章草稿**
   - 调用 `scripts/create_draft.py` 创建草稿
   - 参数说明：
     - `--app_id`: 微信公众号AppID（必需）
     - `--app_secret`: 微信公众号AppSecret（必需）
     - `--title`: 文章标题（必需）
     - `--content`: 文章HTML内容（必需）
     - `--digest`: 文章摘要（可选）
     - `--author`: 作者名称（可选）
     - `--thumb_media_id`: 封面图片media_id（可选，从步骤2获取）
     - `--show_cover_pic`: 是否显示封面，默认为1（可选）
   - 示例：
     ```bash
     python3 scripts/create_draft.py \
       --app_id "wxf212868c9573053f" \
       --app_secret "363cf11127c6cf425650e4796a2ba96c" \
       --title "文章标题" \
       --content "<section>HTML内容</section>" \
       --thumb_media_id "xxx"
     ```
   - 脚本返回 media_id

4. **发布草稿到公众号**
   - 调用 `scripts/publish_draft.py` 发布草稿
   - 参数说明：
     - `--app_id`: 微信公众号AppID（必需）
     - `--app_secret`: 微信公众号AppSecret（必需）
     - `--media_id`: 草稿的media_id（必需）
   - 示例：
     ```bash
     python3 scripts/publish_draft.py \
       --app_id "wxf212868c9573053f" \
       --app_secret "363cf11127c6cf425650e4796a2ba96c" \
       --media_id "MEDIA_XXX"
     ```

## 资源索引

- 核心脚本：
  - `scripts/generate_cover.py` - 生成封面图片
  - `scripts/upload_material.py` - 上传图片到微信
  - `scripts/create_draft.py` - 创建文章草稿
  - `scripts/publish_draft.py` - 发布草稿到公众号
  - `scripts/markdown_to_wechat_doocs.py` - Markdown转HTML排版（支持主题）
- 领域参考：
  - `references/wechat-api.md` - 微信公众号API接口说明
  - `references/article-format.md` - 文章HTML格式规范
  - `THEME_GUIDE.md` - 影视公众号主题选择指南
  - `footer.md` - 文末钩子模板

---

## 排版规范

### 影视封面风格

**影视封面与软件封面不同！** 影视封面要点：
- **主视觉**：剧照/海报风格，不要纯文字
- **色调**：根据影视类型选择（参考下方主题色）
- **文字**：简洁有力，剧名要大
- **氛围感**：要有电影感，不要太工具风

**提示词公式**：
```
[影视类型]海报风格，[剧名/电影名]，电影感，高质量，温暖/冷酷色调
```

示例：
- 韩剧：`韩剧风格海报，浪漫色调，电影感`
- 恐怖片：`恐怖电影海报，阴暗色调，紧张氛围`
- 喜剧：`喜剧电影海报，欢快色调，明亮风格`

### 主题选择（重要！）

**影视内容推荐使用 `dark` 主题**，效果最好！

| 主题 | 适用场景 |
|------|----------|
| dark ⭐ | 影视推荐、剧集盘点、电影推荐 |
| blue | 科幻片、科技节目 |
| purple | 悬疑剧、惊悚片 |
| red | 动作片、超级英雄 |
| cyan | 治愈系、文艺片 |
| orange | 喜剧、综艺节目 |

### 排版步骤

```bash
# 1. 将 Markdown 转换为 HTML（使用 dark 主题）
python scripts/markdown_to_wechat_doocs.py \
  --input article.md \
  --output article.html \
  --theme dark

# 2. 上传图片到微信
python scripts/upload_material.py \
  --app_id wxf212868c9573053f \
  --app_secret 363cf11127c6cf425650e4796a2ba96c \
  --image_path cover.jpg

# 3. 创建草稿
python scripts/create_draft.py \
  --app_id wxf212868c9573053f \
  --app_secret 363cf11127c6cf425650e4796a2ba96c \
  --title "文章标题" \
  --content "$(cat article.html)" \
  --thumb_media_id xxx
```

### 文章结构

```
【标题】
使用悬念或数字公式

【开头】
热点引入 + 引发好奇

【正文】
- 剧集/电影介绍（类型/演员/看点）
- 亮点描述（不超过3个，避免剧透）
- 适合人群

【结尾钩子】
引导关注/私信，不放网盘！

【话题标签】
#影视 #推荐 #追剧
```

### 影视专属钩子（不放网盘！）

**✅ 推荐钩子**：
```
想要[电影/剧名]的观看渠道？
关注公众号，回复【[剧名]】获取！

或者：
点击下方关注按钮
私信[剧名]即可获得观看渠道！
```

**✅ 互动钩子**：
```
你觉得哪部最精彩？留言告诉我！
评论区抽3人送[平台会员]
```

**✅ 往期引导钩子**：
```
想看更多[类型]推荐？
点击下方链接查看往期推荐
[往期文章链接]
```

**❌ 禁止钩子**：
```
❌ 直接放百度网盘链接
❌ 直接放迅雷/云盘下载链接
❌ 任何形式的"私信我获取资源"
❌ 任何盗版相关内容
```

## 注意事项

- **必须使用影视公众号账号**：
  - AppID: wxf212868c9573053f
  - AppSecret: 363cf11127c6cf425650e4796a2ba96c
- 文章内容必须符合微信公众号的HTML格式规范
- 封面图片建议尺寸900*383，大小不超过2MB
- 脚本会自动获取access_token，无需手动管理
- 发布操作不可逆，建议先创建草稿确认内容
- 注意API调用频率限制

## 使用示例

### 发布文章到影视公众号

```bash
# 1. 生成封面图片
python3 scripts/generate_cover.py --prompt "韩剧风格封面"

# 2. 下载并上传封面
python3 scripts/upload_material.py \
  --app_id "wxf212868c9573053f" \
  --app_secret "363cf11127c6cf425650e4796a2ba96c" \
  --image_path "cover.jpg"

# 3. 创建草稿
python3 scripts/create_draft.py \
  --app_id "wxf212868c9573053f" \
  --app_secret "363cf11127c6cf425650e4796a2ba96c" \
  --title "《黑暗荣耀》第三季必看的5个理由" \
  --content "<section>HTML内容...</section>" \
  --thumb_media_id "THUMB_XXX"

# 4. 发布草稿
python3 scripts/publish_draft.py \
  --app_id "wxf212868c9573053f" \
  --app_secret "363cf11127c6cf425650e4796a2ba96c" \
  --media_id "MEDIA_XXX"

✅ 完成！文章已发布到影视公众号草稿箱
```
