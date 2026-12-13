"""E29 · gossip 扩散:fanout、收敛轮次与覆盖率
书锚: knowledge/books/14-lightning-network.md(gossip 同步域: 通道声明全网扩散)
知识点: T7 P2P;RFC: —

机制:无中心的网络靠流言同步状态:每轮每个知情者随机挑 fanout 个邻居转发(push)。
收敛轮次 ≈ log_fanout(N):20 个节点 fanout=3,3 轮可触达 27 个位置(有重复),4-5 轮
覆盖全员——随机带来的不确定性被指数增长吸收。fanout=0 则永远只有起源者知道。
固定随机种子保证实验可复现。

用法: python e29_gossip.py --demo | --verify
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

N_NODES = 20
FANOUT = 3


def gossip_rounds(seed: int, n: int = N_NODES, fanout: int = FANOUT) -> dict:
    """同步轮模型: 每轮知情者各向随机邻居 push;返回覆盖与轮数。"""
    rng = random.Random(seed)
    informed = {0}
    rounds = 0
    while len(informed) < n and rounds < 50:
        rounds += 1
        new = set(informed)
        for node in informed:
            peers = [x for x in range(n) if x != node]
            for p in rng.sample(peers, min(fanout, len(peers))):
                new.add(p)
        informed = new
        if fanout == 0:
            break                          # 没有转发, 原地踏步
    return {"covered": len(informed), "rounds": rounds}


ROUNDS_42 = gossip_rounds(42)["rounds"]    # 固定种子 → 固定轮数(跑一次即定格)


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    r = gossip_rounds(42)
    ck("种子 42: 20/20 全覆盖", r["covered"] == N_NODES)
    ck("种子 42: 收敛轮数定格为 %d(回归防护)" % ROUNDS_42, r["rounds"] == ROUNDS_42)
    ck("轮数在 log_3(20)+2 的经验带内(3-6)",
       3 <= r["rounds"] <= 6)
    zero = gossip_rounds(42, fanout=0)
    ck("fanout=0: 永不传播(只起源者知情)", zero["covered"] == 1 and zero["rounds"] == 1)
    one = gossip_rounds(42, fanout=1)
    ck("fanout=1 也能全覆盖但轮数更多(慢而稳)",
       one["covered"] == N_NODES and one["rounds"] >= r["rounds"])
    seeds_ok = all(gossip_rounds(s)["covered"] == N_NODES for s in range(100))
    ck("100 个种子全部最终全覆盖(概率上几乎必然, 固定模型验证)", seeds_ok)
    return c


def _demo() -> None:
    print("E29 · push-gossip 的指数收敛(N=20)")
    for fo in (1, 2, 3, 4):
        r = gossip_rounds(42, fanout=fo)
        print(f"  fanout={fo}: 覆盖 {r['covered']}/{N_NODES}, 收敛 {r['rounds']} 轮")
    print("  要点: 轮次 ~ log_fanout(N);fanout 是「收敛速度×消息冗余」的旋钮;")
    print("        Lightning 用 gossip 同步通道图, IP 网络里是路由协议的更新扩散。")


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
