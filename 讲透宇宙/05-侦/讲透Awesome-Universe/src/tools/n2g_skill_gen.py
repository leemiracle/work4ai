"""verify #7 novel-to-game 跨线桥最小验证
system = novel-game-analyze + game-concept 两 SKILL.md 核心
user = 测试小说一章（精简版武逆开局）→ 按 skill 方法论产出自包含 HTML 文字冒险游戏
判定 = 产出为合法 HTML（含 <html>/<script>/选择按钮/结局判定）
"""
import json, time, re, os

SK = "/usr-data/data2/aiplus/writing/repos/zenstory-ai/novel-to-game/skills"

def core(path, n=3200):
    return open(path, encoding="utf-8", errors="ignore").read()[:n]

sys_prompt = (
    "你是小说改编游戏的总设计师。严格遵守以下两份方法论。\n\n"
    "【方法论一：小说游戏性分析】\n" + core(f"{SK}/novel-game-analyze/SKILL.md") +
    "\n\n【方法论二：游戏概念设计】\n" + core(f"{SK}/game-concept/SKILL.md")
)
NOVEL = """《破铁》第一章。江辰入赘林家五年，妻子林晚晚重病昏迷。岳母林秀琴把《离婚协议书》砸在他脸上：药王集团出三千万换肾源，条件是女儿改嫁。江辰不签。岳母扯下他胸前的半枚旧军牌扔进垃圾桶骂它是破铁。当夜，北境来使玄医使率黑衣人到医院大厅，向江辰敬礼："北境九军医疗总署，奉令恭迎统帅归位。"岳母笑容僵住。玄医使拾回军牌双手奉还："五年前您为夫人封剑。今夜起，北境三百家军医院听您调遣。"江辰第一道令：查妻子五年的药单。药单查到：最后一味药不治心脏——专门让心脏停。签字的医生，就在这栋楼里。病房里心电监护长鸣，江辰冲向走廊尽头那个白大褂背影。"""
user_prompt = (
    "以上是一部微小说的第一章。请按方法论完成改编：\n"
    "1) 先给 30 字游戏性分析与玩法选型理由（一个玩法方向）\n"
    "2) 然后直接产出一个**自包含单文件 HTML 文字冒险游戏**：纯 HTML+内嵌 CSS+JS，无外部依赖，含标题界面、至少 6 个剧情节点、至少 3 处玩家选择分支、至少 2 个不同结局（含坏结局）、重启功能。选 C 风格界面，中文。\n"
    "只输出一个代码块，代码块内是完整 HTML。"
)

tok = json.load(open("/home/lwz/.claude/settings.json"))["env"]["ANTHROPIC_AUTH_TOKEN"]
t0 = time.time()
import urllib.request
req = urllib.request.Request(
    "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions",
    data=json.dumps({"model": "glm-5.3", "messages": [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": NOVEL + "\n\n" + user_prompt}], "max_tokens": 30000}).encode(),
    headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
body = json.load(urllib.request.urlopen(req, timeout=1200))
text = body["choices"][0]["message"]["content"]
print(f"secs={time.time()-t0:.0f} chars={len(text)} usage={body['usage']['total_tokens']}")

os.makedirs("/usr-data/data2/aiplus/awesome-universe/verify/7-assets", exist_ok=True)
open("/usr-data/data2/aiplus/awesome-universe/verify/7-assets/raw.md", "w").write(text)
# 抽取代码块
m = re.search(r"```(?:html)?\s*\n(.*?)```", text, re.S)
ok = False
if m:
    html = m.group(1)
    open("/usr-data/data2/aiplus/awesome-universe/verify/7-assets/game.html", "w").write(html)
    has_html = "<html" in html.lower() or "<!doctype" in html.lower()
    has_js = "<script" in html.lower()
    has_choice = ("选择" in html) or ("button" in html.lower()) or ("分支" in html)
    has_end = ("结局" in html)
    n_nodes = len(re.findall(r"(?:scene|node|case\s+'\w+'|id:\s*'[ns]\d+')", html))
    print(f"html={has_html} js={has_js} 选择/按钮={has_choice} 结局={has_end} 节点痕迹~{n_nodes} size={len(html)}")
    ok = has_html and has_js and has_choice and has_end
print("VERIFY7_RESULT:", "PASS" if ok else "FAIL")
