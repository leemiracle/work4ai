"""verify #11(H4) + #12(H2)：writing 长文×智谱 + huobao 双 skill 文字环节
H4：智谱 OpenAI 兼容端点生成网文章节 ≥1000 字（webnovel-craft 方法论为 system）
H2：huobao script-rewriter + storyboard-breaker 双 SKILL 注入，一章小说→剧本+分镜 JSON
"""
import json, time, re, os

TOK = json.load(open("/home/lwz/.claude/settings.json"))["env"]["ANTHROPIC_AUTH_TOKEN"]
EP = "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions"

def chat(sys_p, user_p, mt=30000):
    import urllib.request
    req = urllib.request.Request(EP, data=json.dumps({
        "model": "glm-5.3",
        "messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": user_p}],
        "max_tokens": mt}).encode(),
        headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
    body = json.load(urllib.request.urlopen(req, timeout=1500))
    return body["choices"][0]["message"]["content"], body["usage"]["total_tokens"]

OSD = "/usr-data/data2/aiplus/awesome-universe/verify"
os.makedirs(OSD, exist_ok=True)

# ============ H4：writing 长文 Agent × 智谱 ============
t0 = time.time()
try:
    wc = open("/home/lwz/.claude/skills/webnovel-craft/SKILL.md", encoding="utf-8", errors="ignore").read()[:3000]
except FileNotFoundError:
    wc = "你是资深网文作者，遵循黄金开篇（3 行内冲突）与爽点节拍（每 300 字一个反馈）。"
h4_text, h4_tok = chat(wc, "续写《破铁》第二章，1200 字左右：江辰拦住白大褂医生，抢救室生死一线，岳母林秀琴在门外听见玄医使称他「统帅」。留付费钩结尾。")
h4_chars = len(h4_text)
open(f"{OSD}/11-assets-chapter2.md", "w").write(h4_text)
h4_pass = h4_chars >= 1000
print(f"H4: chars={h4_chars} tokens={h4_tok} secs={time.time()-t0:.0f} → {'PASS' if h4_pass else 'FAIL'}")

# ============ H2：huobao 文字环节（剧本改写→分镜） ============
SK = "/usr-data/data2/aiplus/shortdrama/repos/chatfire-AI/huobao-drama/backend/workspace/skills"
sr = open(f"{SK}/script-rewriter/SKILL.md", encoding="utf-8", errors="ignore").read()
sb = open(f"{SK}/storyboard-breaker/SKILL.md", encoding="utf-8", errors="ignore").read()
NOVEL = "《破铁》第一章梗概：入赘女婿江辰被岳母逼签离婚协议换肾源，军牌被扔。深夜北境来使向江辰敬礼「恭迎统帅归位」。江辰下令查妻子五年药单，发现最后一味药专门让心脏停跳，签字医生就在楼里。病房心跳骤停，江辰冲向走廊尽头的白大褂背影。"
t1 = time.time()
script, s_tok = chat(sr[:1800], NOVEL + "\n\n按规范把以上改写为 60-90 秒短剧剧本（场景/人物/对白/动作指示）。")
open(f"{OSD}/12-assets-script.md", "w").write(script)
s_ok = len(script) > 500
print(f"H2a 剧本改写: chars={len(script)} tokens={s_tok} secs={time.time()-t1:.0f} → {'PASS' if s_ok else 'FAIL'}")

t2 = time.time()
board, b_tok = chat(sb[:4800], "以下是已改写剧本：\n" + script[:4000] + "\n\n按分镜拆解规范输出 JSON 数组：每段含 scene_id/duration_sec(8-15)/subshots(2-4 个，各含 shot_type/描述/秒数)。只输出 JSON。")
open(f"{OSD}/12-assets-storyboard.json", "w").write(board)
try:
    m = re.search(r"\[.*\]", board, re.S)
    arr = json.loads(m.group(0))
    segs = len(arr)
    dur_ok = all(8 <= s.get("duration_sec", 0) <= 15 for s in arr if isinstance(s, dict))
    subs = sum(len(s.get("subshots", [])) for s in arr if isinstance(s, dict))
    b_pass = segs >= 3 and dur_ok and subs >= segs
    print(f"H2b 分镜拆解: segments={segs} subshots={subs} durations_ok={dur_ok} tokens={b_tok} secs={time.time()-t2:.0f} → {'PASS' if b_pass else 'FAIL'}")
except Exception as e:
    print(f"H2b JSON 解析失败: {e}；raw 长度 {len(board)}")
    b_pass, segs = False, 0

print(f"VERIFY_H4: {'PASS' if h4_pass else 'FAIL'} | VERIFY_H2: {'PASS' if (s_ok and b_pass) else 'FAIL'}")
