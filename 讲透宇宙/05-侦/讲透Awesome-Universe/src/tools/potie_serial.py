"""verify/14：《破铁》ch3-5 三章连写（webnovel-craft 工艺+伏笔账滚动上下文）"""
import json, time, os

TOK = json.load(open("/home/lwz/.claude/settings.json"))["env"]["ANTHROPIC_AUTH_TOKEN"]
EP = "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions"
BASE = "/usr-data/data2/aiplus/awesome-universe/verify/potie"
CRAFT = open("/home/lwz/.claude/skills/webnovel-craft/SKILL.md", encoding="utf-8").read()

def chat(sys_p, user_p, mt=30000):
    import urllib.request, time as _t
    for attempt in range(8):
        try:
            req = urllib.request.Request(EP, data=json.dumps({
                "model": "glm-5.3",
                "messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": user_p}],
                "max_tokens": mt}).encode(),
                headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=1500))["choices"][0]["message"]["content"]
        except Exception as e:
            wait = 50 + attempt * 10
            print(f"retry{attempt}: {e} → sleep {wait}s")
            _t.sleep(wait)
    raise RuntimeError("chat failed after retries")

SYS = (
    "你是番茄顶级网文写手，严格遵守以下量产工艺卡写作。\n\n" + CRAFT +
    "\n\n硬性预算：判断句/定义句≤1｜叠字族≤2｜外化情绪≤2｜「X得不像X」≤1｜顿了顿≤1｜每章≥1段松弛段｜章末双钩。"
    "每章 1200-1600 字。前情与伏笔账在用户消息中，正文必须与已发布正文一致，冲突时纠偏剧情不改设定。"
)

PLANS = {
    6: ("写第六章（卷二开篇）。前情：卷一收束于夫妻相认+周岩案移交边控（赵总飞曼谷）。本章任务："
        "①开卷双钩：北境来电「统帅印已送出三天」+有人冒充江辰signature调动过药库；"
        "②投放卷二新伏笔：V1 冒充者的笔迹为何与江辰一模一样 / V2 赵总落地曼谷后第一通电话打给了国内谁 / V3 晚晚项链里那半枚军牌开始发烫（异象线）；"
        "③爽点：江辰识破冒充调令的时间戳陷阱（跨时区 13 小时差）；章末双钩。1200-1500 字。"),
}


prev = open(f"{BASE}/foreshadow.md").read()
ch2 = open(f"{BASE}/chapters/ch-002.md").read()[-1500:]
ch1 = open(f"{BASE}/chapters/ch-001.md").read()

for n in (6,):
    if os.path.exists(f"{BASE}/chapters/ch-00{n}.md") and os.path.getsize(f"{BASE}/chapters/ch-00{n}.md") > 2000:
        print(f"ch{n}: SKIP (exists)"); 
        ch2 = open(f"{BASE}/chapters/ch-00{n}.md").read()[-1500:]
        continue
    t0 = time.time()
    ctx = f"【第一章】\n{ch1}\n\n【第二章（节选尾段）】\n{ch2}\n\n【伏笔账】\n{prev}"
    text = chat(SYS, ctx + "\n\n" + PLANS[n])
    open(f"{BASE}/chapters/ch-00{n}.md", "w").write(text)
    print(f"ch{n}: {len(text)} 字 {time.time()-t0:.0f}s")
    if n < 5:
        # 滚动上下文：前情摘要换为最新章尾
        ch2 = text[-1500:]
        prev = prev  # 伏笔账结算在章后统一做
print("SERIAL_DONE")
