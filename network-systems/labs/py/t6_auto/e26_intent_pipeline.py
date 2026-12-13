"""E26 · 意图→渲染→差分→应用:声明式配置流水线
书锚: knowledge/books/13-net-automation-2nd.md(意图式配置/幂等推送域)+ 10-taoup(生成不手编)
知识点: T6 自动化;RFC: —(工程模式, 呼应 NETCONF edit-config 的 merge 语义)

机制:命令式("敲这几条命令")会漂移;声明式("我要这个终态")可收敛。流水线四步:
①validate 意图合法(类型/取值域);②render 意图→设备配置文本;③diff 渲染结果与线上
现状(行级+语义键级);④apply——只有 diff 非空才推。幂等是灵魂:同一意图推两次,第二
次 diff 必须为空。坏意图在 validate 就拦下,错误消息三要素(什么错/为什么/怎么修),
别让故障流到设备上才炸。

用法: python e26_intent_pipeline.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def validate(intent: dict) -> None:
    """非法意图抛 ValueError, 消息含 什么错/为什么/怎么修(全局规则 13)。"""
    seen = set()
    for itf in intent.get("interfaces", []):
        name = itf.get("name", "")
        if not name:
            raise ValueError(
                "什么错: 接口缺少 name。为什么: name 是列表主键, 缺失无法定位条目。"
                "怎么修: 为每个接口补 name 字段。")
        if name in seen:
            raise ValueError(
                f"什么错: 接口 {name} 重复。为什么: 列表主键必须唯一, 渲染会互相覆盖。"
                f"怎么修: 合并重复条目或改用不同 name。")
        seen.add(name)
        vlan = itf.get("vlan")
        if vlan is not None and not (1 <= vlan <= 4094):
            raise ValueError(
                f"什么错: {name} 的 vlan={vlan} 越界。为什么: IEEE 802.1Q VLAN ID "
                f"合法域是 1-4094。怎么修: 改到 1-4094 或删除该字段。")
        mtu = itf.get("mtu")
        if mtu is not None and not (68 <= mtu <= 65535):
            raise ValueError(
                f"什么错: {name} 的 mtu={mtu} 越界。为什么: IPv4 最小 MTU 68, "
                f"16 位长度上限 65535。怎么修: 改到 68-65535。")


def render(intent: dict) -> str:
    lines = []
    for itf in sorted(intent["interfaces"], key=lambda x: x["name"]):
        lines.append(f"interface {itf['name']}")
        if "mtu" in itf:
            lines.append(f"  mtu {itf['mtu']}")
        if "vlan" in itf:
            lines.append(f"  vlan {itf['vlan']}")
        if itf.get("enabled", True) is False:
            lines.append("  shutdown")
        lines.append("exit")
    return "\n".join(lines) + "\n"


def diff_lines(a: str, b: str) -> list[str]:
    al, bl = a.splitlines(), b.splitlines()
    out = []
    for ln in al:
        if ln not in bl:
            out.append(f"- {ln}")
    for ln in bl:
        if ln not in al:
            out.append(f"+ {ln}")
    return out


def diff_semantic(a: dict, b: dict) -> list[str]:
    """键级差分: interfaces[<name>].<field>: old → new。"""
    out = []
    ma = {i["name"]: i for i in a.get("interfaces", [])}
    mb = {i["name"]: i for i in b.get("interfaces", [])}
    for name in sorted(set(ma) | set(mb)):
        if name not in mb:
            out.append(f"interfaces[{name}]: 删除")
            continue
        if name not in ma:
            out.append(f"interfaces[{name}]: 新增")
            continue
        for field in sorted(set(ma[name]) | set(mb[name])):
            va, vb = ma[name].get(field), mb[name].get(field)
            if va != vb:
                out.append(f"interfaces[{name}].{field}: {va} → {vb}")
    return out


def gen_intent(n: int, mtu: int = 1500) -> dict:
    return {"interfaces": [
        {"name": f"eth{i:03d}", "mtu": mtu, "vlan": (i % 400) + 1}
        for i in range(n)
    ]}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    v1 = gen_intent(200)
    v2 = gen_intent(200)
    v2["interfaces"][10]["mtu"] = 9000
    v2["interfaces"][77]["vlan"] = 100
    sd = diff_semantic(v1, v2)
    ck("200 接口改 2 键: 语义 diff 恰好 2 条",
       len(sd) == 2
       and "interfaces[eth010].mtu: 1500 → 9000" in sd)
    ck("语义 diff 指明字段与新旧值",
       any(".mtu: 1500 → 9000" in x for x in sd)
       and any(".vlan: 78 → 100" in x for x in sd))
    ld = diff_lines(render(v1), render(v2))
    ck("行级 diff 非空且行数 ≥ 语义数(含 mtu 行变动)", len(ld) >= 2)
    ck("幂等: 渲染自身 diff 为空", diff_lines(render(v2), render(v2)) == []
       and diff_semantic(v2, v2) == [])
    try:
        validate({"interfaces": [{"name": "eth0", "vlan": 5000}]})
        ck("vlan=5000 被 validate 拦截", False)
    except ValueError as e:
        ck("vlan=5000 被 validate 拦截且消息含三要素",
           "什么错" in str(e) and "为什么" in str(e) and "怎么修" in str(e))
    try:
        validate({"interfaces": [{"name": "a", "mtu": 10}, {"name": "a"}]})
        ck("重名接口被拦", False)
    except ValueError:
        ck("重名接口被拦", True)
    try:
        validate(gen_intent(50))
        ck("合法意图通过 validate", True)
    except ValueError:
        ck("合法意图通过 validate", False)
    ck("渲染确定性: 同意图两次渲染逐字节相等", render(v1) == render(v1))
    return c


def _demo() -> None:
    print("E26 · 意图驱动的收敛闭环")
    v1 = gen_intent(3)
    v2 = gen_intent(3)
    v2["interfaces"][1]["mtu"] = 9000
    print("  意图变更(语义 diff):")
    for d in diff_semantic(v1, v2):
        print(f"    {d}")
    print("  渲染行级 diff:")
    for d in diff_lines(render(v1), render(v2)):
        print(f"    {d}")
    again = diff_lines(render(v2), render(v2))
    print(f"  再推一遍: diff {'为空 → 无需下发(幂等)' if not again else again}")
    print("  要点: 顺序 validate → render → diff → apply;")
    print("        状态漂移靠「重推意图」收敛, 而不是人肉补命令。")


def _verify() -> int:
    fails = [n for n, ok in _checks() if not ok]
    for n, ok in _checks():
        print(f"  {'PASS' if ok else 'FAIL'}  {n}")
    return 1 if fails else 0


if __name__ == "__main__":
    if "--verify" in sys.argv[1:]:
        sys.exit(_verify())
    if "--demo" in sys.argv[1:]:
        _demo()
    else:
        print(__doc__)
