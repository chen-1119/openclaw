# -*- coding: utf-8 -*-
import json
import urllib.request
import sys

app_id = "wx0c9d1828bf391e92"
app_secret = "21e3aef21b79d81be082d27400f41e4d"
title = "Windows文件搜索神器！用Everything，3秒找到任何文件"

# New cover from qwen-image-2.0-pro
new_thumb_media_id = "BsMhPOjoOKaNBMICB-GlqzIvTHlDTvfXVnKDwbyJF_Xplp-PsFNUdEDTzpEsoWJg"

# Content with optimized hook and QR code
content = """<section style="padding: 16px; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;">
<h1 style="margin: 30px 8px 20px; padding: 0; font-size: 24px; font-weight: 600; line-height: 1.4; color: #2c3e50; text-align: center;">Windows文件搜索神器！用Everything，3秒找到任何文件</h1>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">你是不是经常遇到这种情况：电脑上文件太多，找半天都找不到？反正我之前每次找文件都要在文件夹里翻好几分钟，直到发现了<strong style="color: #00bcd4; font-weight: 600;">Everything</strong>，真的彻底傻眼了。</p>
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">这玩意儿有多快？</h2>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">你输入「报告」两个字，结果瞬间就出来了。不是夸张，是真的就在你敲完字的那一瞬间，匹配的文件全部列好队等你检阅。</p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">我专门测试了一下：我电脑上将近100G的文件、十几万个文件，Everything只用了十几秒就建立完索引。传统Windows自带的搜索要等好几分钟建索引，完了还得等它慢慢搜。</p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;"><strong style="color: #00bcd4; font-weight: 600;">这差距，简直了！</strong></p>
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">为什么这么快？</h2>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">原理很简单——它直接读取NTFS文件系统的MFT表，不像传统搜索工具那样需要先扫描整个硬盘。所以它不需要等待索引过程，打开就能用，搜的就是这么快。</p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">我用了大半年了，后台一直挂着，内存占用才十几MB，几乎感觉不到它的存在。关键是——<strong style="color: #00bcd4; font-weight: 600;">完全免费，没有任何广告</strong>，这年头找一款干净的软件太难了。</p>
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">核心功能介绍</h2>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• <strong style="color: #00bcd4; font-weight: 600;">秒级搜索</strong> - 输入即所得，真正的实时搜索</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• <strong style="color: #00bcd4; font-weight: 600;">体积超小</strong> - 安装包不到2MB，绿色免安装</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• <strong style="color: #00bcd4; font-weight: 600;">占用极低</strong> - 12万文件仅需14MB内存</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• <strong style="color: #00bcd4; font-weight: 600;">高级搜索</strong> - 支持通配符、布尔运算，正则表达式</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• <strong style="color: #00bcd4; font-weight: 600;">局域网共享</strong> - 可以建HTTP/FTP服务器分享文件</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• <strong style="color: #00bcd4; font-weight: 600;">实时监控</strong> - 文件变化自动更新索引</p>
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">进阶玩法</h2>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 搜同类型文件：输入 <code style="padding: 2px 6px; background-color: #f0f9ff; border-radius: 3px; color: #00bcd4; font-family: Consolas, Monaco, monospace; font-size: 14px;">*.pdf</code> 找到所有PDF</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 指定文件夹：输入 <code style="padding: 2px 6px; background-color: #f0f9ff; border-radius: 3px; color: #00bcd4; font-family: Consolas, Monaco, monospace; font-size: 14px;">\\Downloads\\游戏</code></p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 组合搜索：<code style="padding: 2px 6px; background-color: #f0f9ff; border-radius: 3px; color: #00bcd4; font-family: Consolas, Monaco, monospace; font-size: 14px;">报告 2024 ext:pdf</code>（找名称含「报告」和「2024」的PDF）</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 按大小筛选：<code style="padding: 2px 6px; background-color: #f0f9ff; border-radius: 3px; color: #00bcd4; font-family: Consolas, Monaco, monospace; font-size: 14px;">size:>100mb</code>（找大于100MB的文件）</p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">1.5版本还支持拼音搜索和全文搜索，功能越来越强大了。</p>
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">需要注意</h2>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 仅支持NTFS格式硬盘（大多数电脑都是）</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 首次使用需要以管理员身份运行</p>
<p style="margin: 4px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">• 搜索的是文件名，不支持文件内容搜索（想要全文搜索可以用AnyTXT Searcher）</p>
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">适合谁？</h2>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">程序员、设计师、办公族…任何文件多到找不到的人，都该装一个。我现在已经完全离不开它了，每次帮同事装电脑，第一件事就是装Everything。</p>
<hr style="margin: 24px 8px; border: none; border-top: 1px solid #d1ecf1;" />
<h2 style="margin: 28px 8px 16px; padding: 0 0 8px; font-size: 20px; font-weight: 600; line-height: 1.4; color: #2c3e50; border-bottom: 2px solid #00bcd4;">如何获取软件：</h2>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;"><strong style="color: #00bcd4; font-weight: 600;">【关注我们，获取更多实用工具推荐】</strong></p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">点击下方名片关注我</p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">回复关键词「<strong style="color: #00bcd4; font-weight: 600;">工具</strong>」获取软件</p>
<p style="margin: 16px 8px; text-align: center;"><img src="http://mmbiz.qpic.cn/sz_mmbiz_jpg/xcVvPgTMkVsO8OA648iaMDFkvmia9QXfFDd1HXriajN2mjIO0icQD83kIibUicvvj3Z6HtAiaicaq34zmYzUqw9wJrXQnMAI65VRjRo1UAgfDKdCMNw/0?wx_fmt=jpeg" style="width: 200px; height: auto; display: inline-block;" /></p>
<hr style="margin: 24px 8px; border: none; border-top: 1px solid #d1ecf1;" />
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">免费获取软件 | 获取资源前记得点击在看和点赞呀！</p>
<p style="margin: 12px 8px; font-size: 15px; line-height: 1.8; color: #2c3e50; text-align: justify; word-wrap: break-word;">喜欢本期分享的小伙伴，记得点个「<strong style="color: #00bcd4; font-weight: 600;">在看</strong>」和「<strong style="color: #00bcd4; font-weight: 600;">赞</strong>」支持一下哦！这是我持续更新的动力！</p>
<hr style="margin: 24px 8px; border: none; border-top: 1px solid #d1ecf1;" />
<p style="margin: 12px 8px; font-size: 13px; line-height: 1.6; color: #999999; text-align: justify; word-wrap: break-word;">免责声明：以上资源来源于免费分享，仅供用户交流学习与研究使用，版权归属原版权方所有，若有侵权请联系我们删除。</p>
</section>"""

author = "Doki工具箱"

# Get access token
def get_access_token(app_id, app_secret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"
    with urllib.request.urlopen(url, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
        if 'access_token' in result:
            return result['access_token']
        else:
            print(f"Error getting token: {result}")
            sys.exit(1)

# Create draft
def create_draft(access_token, title, content, thumb_media_id, author):
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"
    
    article = {
        "title": title,
        "author": author,
        "content": content,
        "thumb_media_id": thumb_media_id,
        "show_cover_pic": 1
    }
    
    payload = {"articles": [article]}
    
    json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(json.dumps(result, indent=2, ensure_ascii=False))
            if 'media_id' in result:
                return result['media_id']
            return None
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"HTTP Error: {e.code}, {error_body}")
        return None

access_token = get_access_token(app_id, app_secret)
print(f"Token: {access_token[:20]}...")

media_id = create_draft(access_token, title, content, new_thumb_media_id, author)

if media_id:
    print(f"\n=== SUCCESS ===")
    print(f"media_id: {media_id}")
else:
    print("\n=== FAILED ===")
