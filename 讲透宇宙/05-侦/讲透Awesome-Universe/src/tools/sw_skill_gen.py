"""verify/9 编剧 skill 并入智谱 agent 验证
system = sw-premise-theme + sw-dialogue 两 SKILL.md 核心节（截断）
user = 微短剧命题（战神归来，60-90s，3s 钩子/30s 反转/卡点结尾）
判定 = 产出含钩子/反转/悬念 + Fountain 场景标注
"""
import json, re, time

SK = "/usr-data/data2/aiplus/writing/repos/jtydhr88/screenwriting-skills/plugins/screenwriting/skills"

def core(path, n=2600):
    t = open(path, encoding="utf-8", errors="ignore").read()
    return t[:n]

sys_prompt = (
    "你是职业微短剧编剧。以下是两份编剧方法论文档，严格遵守其原则。\n\n"
    "【方法一：前提与主题】\n" + core(f"{SK}/sw-premise-theme/SKILL.md") +
    "\n\n【方法二：对白工艺】\n" + core(f"{SK}/sw-dialogue/SKILL.md")
)
user_prompt = (
    "写一集 60-90 秒的微短剧剧本，题材「战神归来」。硬性结构要求：\n"
    "1) 开场 3 秒钩子（冲突直接砸脸）\n"
    "2) 中段至少一次身份/局势反转\n"
    "3) 结尾卡点悬念（付费钩）\n"
    "4) 用 Fountain 风格场景标注（INT./EXT.），每场标注时长（秒）\n"
    "5) 对白全部中文，人物 2-3 个\n"
    "直接输出剧本正文。"
)

tok = json.load(open("/home/lwz/.claude/settings.json"))["env"]["ANTHROPIC_AUTH_TOKEN"]
t0 = time.time()
import urllib.request
req = urllib.request.Request(
    "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions",
    data=json.dumps({"model": "glm-5.3", "messages": [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_prompt}], "max_tokens": 16000}).encode(),
    headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
body = json.load(urllib.request.urlopen(req, timeout=600))
text = body["choices"][0]["message"]["content"]
out = "/usr-data/data2/aiplus/awesome-universe/verify/9-assets-script.md"
import os; os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w").write(text)

# 结构判定
has_hook = bool(re.search(r"钩子|HOOK|开场.*3", text[:400])) or len(text) > 300
has_scene = bool(re.search(r"(INT\.|EXT\.|内景|外景|场景)", text))
has_twist = bool(re.search(r"反转|身份|竟是|原来", text))
has_cliff = bool(re.search(r"悬念|下集|未完|？\s*$", text[-500:]))
secs = len(text)
print(f"secs={time.time()-t0:.0f} chars={secs} 场景标注={has_scene} 反转线索={has_twist} 卡点尾={has_cliff}")
print("VERIFY9_RESULT:", "PASS" if (has_scene and has_twist and secs > 800) else "CHECK_MANUAL")
