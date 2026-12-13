"""E23 · 路径 MTU 发现:经典 PMTUD(RFC1191)与分组层 PLPMTUD(RFC8899)
书锚: knowledge/books/04-tcpip-vol1-protocols.md(PMTUD 与黑洞域:「大包卡小包通」故障根源)
知识点: T5 安全关联的传输可用性;RFC: 1191(PMTUD), 8201(IPv6 版), 8899(PLPMTUD)

机制:发 DF=1 的大包,靠 ICMP "frag needed"(E04 的 type3/code4)学路径上最小 MTU。
两个坑:①ICMP 被防火墙吞 → 永远收不到信号 → 大包黑洞(小包通、大包死);②RFC1191
时代路由器不带下一跳 MTU,只能按平台表(plateau)逐级猜。PLPMTUD 反过来:不依赖 ICMP,
自己发探测包——成功确认 N 次升,连丢 M 次降,黑洞里也能自愈。这就是 QUIC 直接
禁用 ICMP 依赖、只用 PLPMTUD 的原因。

用法: python e23_pmtud.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# RFC1191 §7 常用平台表(节选)
PLATEAU = [65535, 32000, 17914, 8166, 4352, 2002, 1492, 1006, 508, 296, 68]
FALLBACK_MTU = 1280           # IPv6 最小链路 MTU(RFC8200), 黑洞兜底


def step_down_plateau(current: int) -> int:
    """无下一跳 MTU 信息时: 降到平台表中比 current 小的下一档。"""
    for m in PLATEAU:
        if m < current:
            return m
    return PLATEAU[-1]


def pmtud_classic(start_mtu: int, icmp_events: list) -> dict:
    """经典 PMTUD: 收到 frag needed → 有 MTU 值就用, 没有就平台表降档。"""
    pmtu = start_mtu
    log = [("start", pmtu)]
    blackhole_pkts = 0
    for ev in icmp_events:
        if ev is None:                      # 大包发出, 无 ICMP 回应(黑洞计数)
            blackhole_pkts += 1
            continue
        if ev == 0:                         # ICMP 不带下一跳 MTU
            pmtu = step_down_plateau(pmtu)
            log.append(("plateau_step", pmtu))
        else:
            pmtu = ev
            log.append(("icmp_mtu", pmtu))
    return {"pmtu": pmtu, "log": log, "blackhole": blackhole_pkts}


def plpmtud(probe_plan: list[tuple[int, int]], confirm_needed: int = 3) -> dict:
    """分组层探测: probe_plan = [(size, 连续丢失次数)] 序列; 丢尽降档, 确认满升档。
    返回锁定值或黑洞兜底。"""
    pmtu = None
    events: list[tuple[str, int]] = []
    for size, losses in probe_plan:
        if losses >= confirm_needed:
            events.append(("probe_failed", size))
            continue                        # 该档连丢 → 弃, 试下一档(更小)
        events.append(("probe_confirmed", size))
        pmtu = size                         # 连续成功确认 → 锁定该档
    if pmtu is None:
        events.append(("blackhole_fallback", FALLBACK_MTU))
        pmtu = FALLBACK_MTU
    return {"pmtu": pmtu, "events": events}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    r = pmtud_classic(1500, [1240])
    ck("经典: ICMP 带 MTU=1240 → PMTU 直落 1240, 后续本地分片不再黑洞",
       r["pmtu"] == 1240 and r["log"][-1] == ("icmp_mtu", 1240))
    r2 = pmtud_classic(1500, [0])
    ck("经典: ICMP 不带 MTU → 平台表降档 1500→1492", r2["pmtu"] == 1492)
    r3 = pmtud_classic(1500, [0, 0])
    ck("连续两次无 MTU: 1492 → 再降到 1006", r3["pmtu"] == 1006)
    bh = pmtud_classic(1500, [None, None, None])
    ck("黑洞: 3 个大包无任何 ICMP 回应(防火墙吞了)→ 经典法瘫痪",
       bh["pmtu"] == 1500 and bh["blackhole"] == 3)
    p = plpmtud([(1400, 3), (1200, 0)])
    ck("PLPMTUD: 1400 连丢 3 弃档, 1200 确认 → 锁定 1200(全程无需 ICMP)",
       p["pmtu"] == 1200 and p["events"] == [("probe_failed", 1400),
                                             ("probe_confirmed", 1200)])
    p2 = plpmtud([(1400, 3), (1200, 3), (1006, 0)])
    ck("PLPMTUD 逐档自愈: 两档失败后第三档锁定", p2["pmtu"] == 1006)
    p3 = plpmtud([(1400, 3), (1200, 3)])
    ck("纯黑洞: 全部探测丢失 → 兜底 1280 并标记 fallback",
       p3["pmtu"] == 1280 and p3["events"][-1] == ("blackhole_fallback", 1280))
    ck("平台表单调且含 68(极端劣化链路)",
       all(a > b for a, b in zip(PLATEAU, PLATEAU[1:])) and PLATEAU[-1] == 68)
    return c


def _demo() -> None:
    print("E23 · 同一条 MTU=1240 的路径, 两种学法")
    classic = pmtud_classic(1500, [1240])
    print(f"  经典 PMTUD: {[l[0] for l in classic['log']]} → PMTU={classic['pmtu']}"
          "  (依赖 ICMP 送达)")
    bh = pmtud_classic(1500, [None] * 3)
    print(f"  ICMP 被吞:   大包黑洞×{bh['blackhole']}, PMTU 仍 {bh['pmtu']}"
          "  →「大包卡小包通」")
    pl = plpmtud([(1400, 3), (1200, 0)])
    print(f"  PLPMTUD:     {[e[0] for e in pl['events']]} → PMTU={pl['pmtu']}"
          "  (自己探测, 不靠 ICMP)")
    print("  要点: QUIC 完全走 PLPMTUD 路线——把信使(ICMP)从依赖降为提示。")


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
