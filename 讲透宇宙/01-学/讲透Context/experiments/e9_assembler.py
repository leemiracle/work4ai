#!/usr/bin/env python3
"""E9 - 最小多源拼装器：优先级装配 + 冲突消解 + 溯源头（讲透Context 第 09 章）"""
TRUST = {"system": 5, "user": 4, "tool": 3, "memory": 3, "retrieval": 2, "history": 1}
SECTION = ["system", "memory", "retrieval", "tool", "history", "user"]  # 输出顺序学
# 注：user 的高信任属于"指令角色"；用户消息里粘贴的网页正文是数据，应降级走
# retrieval 档（CaMeL 的 policy/data 之分——信任属于信道，不属于人）。

class Assembler:
    def __init__(self, budget_tok):
        self.budget, self.items, self.t = budget_tok, [], 0
    def add(self, source, text, key=None):
        self.t += 1
        self.items.append(dict(src=source, text=text, key=key, ts=self.t,
                                trust=TRUST[source], tok=max(1, len(text)//4)))
    def resolve(self):
        """同 key 断言冲突：高信任胜；平信任新胜；败者进冲突报告（显式上台面）。"""
        seen, keep, report = {}, [], []
        for it in sorted(self.items, key=lambda x: (-x["trust"], -x["ts"])):
            if it["key"] and it["key"] in seen:
                w = seen[it["key"]]
                report.append(f"[冲突] {it['key']}: 采 {w['src']}@t{w['ts']} 的 "
                              f"『{w['text']}』，弃 {it['src']}@t{it['ts']} 的『{it['text']}』"
                              f"（信任 {w['trust']} vs {it['trust']}）")
            else:
                if it["key"]:
                    seen[it["key"]] = it
                keep.append(it)
        return keep, report
    def assemble(self):
        keep, report = self.resolve()
        keep.sort(key=lambda x: (-x["trust"], -x["ts"]))    # 高信任先装包；低信任最后来、装不下即被淘汰
        chosen, used = [], 0
        for it in keep:                                      # 贪心装包（预算淘汰）
            if it["src"] == "system" or used + it["tok"] <= self.budget:
                used += it["tok"]
                chosen.append(it)
        chosen.sort(key=lambda x: SECTION.index(x["src"]))   # 输出按分节模板排序
        out = [f"<{it['src']} ts={it['ts']}>{it['text']}</{it['src']}>" for it in chosen]
        head = "[冲突消解报告]\n" + "\n".join(report) if report else ""
        return (head + "\n\n" if head else "") + "\n".join(out), used

if __name__ == "__main__":
    a = Assembler(budget_tok=40)
    a.add("system", "你是配置审计员。只依据标记来源作答。")
    a.add("memory", "port=8080（memory.md，上月架构文档抄录）", key="port")
    a.add("retrieval", "官方 wiki 旧页：port=8080", key="port")
    a.add("tool", "实测 ss -tlnp：port=9090", key="port")
    a.add("history", "用户三天前提过喜欢 8080", key="port")
    a.add("retrieval", "论坛帖：内核参数调优十则（无关长文）" * 8)
    ctx, used = a.assemble()
    print(ctx)
    print(f"\n[账单] 装配 {used} tok / 预算 40；进 {len(a.items)} 条，收 {ctx.count('</')} 块")
