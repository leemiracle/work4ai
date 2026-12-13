"""E27 · Kademlia DHT:异或距离、k-bucket 与迭代查找
书锚: knowledge/books/14-lightning-network.md(网络层域: DHT 与 gossip 邻居发现)
知识点: T7 P2P;来源: Maymounkov & Mazières 2002(P2P 信息系统基于异或度量)

机制:Kademlia 把节点 ID 和键放进同一 ID 空间,距离定义为**按位异或**:d(a,b)=a⊕b。
异或是合法度量(自反/对称/三角不等式),且"高比特不同=远"——于是路由表按"与我的异或
前缀"分桶(k-bucket):越近的桶越深、越常联系、越难被逐出。查找是迭代的:问已知的
最近 α 个"你还知道谁离目标近",合并候选再问,直到收敛——没人再提供新信息为止。
8 位小空间上手算,160 位同一套数学。

用法: python e27_kademlia.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SPACE_BITS = 8
K = 2           # k-bucket 容量 / 返回条数
ALPHA = 2       # 每轮并发询问数

# 固定 8 节点网络(全互知——小空间里省去路由表维护叙事)
NETWORK = [0x00, 0x05, 0x21, 0x33, 0x40, 0x55, 0x60, 0xAA]


def xor_dist(a: int, b: int) -> int:
    return a ^ b


def bucket_index(self_id: int, contact: int) -> int:
    """接触者落在第几个 k-bucket: 异或值的最高位位置(0=最近档)。"""
    d = xor_dist(self_id, contact)
    if d == 0:
        raise ValueError("contact == self")
    return d.bit_length() - 1


def closest(ids: list[int], target: int, k: int = K) -> list[int]:
    return sorted(ids, key=lambda n: xor_dist(n, target))[:k]


def iterative_lookup(self_id: int, target: int, net: list[int]) -> dict:
    """FIND_NODE: 迭代问最近者, 直到无新候选。"""
    shortlist = set(n for n in net if n != self_id)
    queried: set[int] = set()
    rounds = 0
    while True:
        rounds += 1
        if rounds > 10:
            raise RuntimeError("查找不收敛")
        top = closest(list(shortlist), target, K)
        to_ask = [n for n in top[:ALPHA] if n not in queried]
        if not to_ask:
            break
        for n in to_ask:
            queried.add(n)
            # 被问者返回它视角下离 target 最近的 k 个(全互知网络);
            # 发起者自身不算候选(自己的状态不劳别人转告)
            shortlist |= set(x for x in closest([m for m in net if m != n],
                                                target, K) if x != self_id)
    return {"result": closest(list(shortlist), target, K), "rounds": rounds,
            "queried": sorted(queried)}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ck("异或距离: 0b101 ⊕ 0b011 = 6", xor_dist(0b101, 0b011) == 6)
    ck("度量性质: 自反 0 / 对称 / d(a,b)≤d(a,c)+d(c,b) 三角不等式",
       xor_dist(5, 5) == 0 and xor_dist(5, 3) == xor_dist(3, 5)
       and xor_dist(0x10, 0x01) <= xor_dist(0x10, 0x0F) + xor_dist(0x0F, 0x01))
    ck("桶号: self=0x00, 0x01→桶0(最近), 0x80→桶7(最远)",
       bucket_index(0x00, 0x01) == 0 and bucket_index(0x00, 0x80) == 7)
    r = iterative_lookup(0x00, 0x30, NETWORK)
    expect = closest([n for n in NETWORK if n != 0x00], 0x30)
    ck("查找 target=0x30: 收敛到独立排序的最近 k 个", r["result"] == expect)
    ck("8 位全互知网络: 2 轮内收敛", r["rounds"] <= 2)
    r2 = iterative_lookup(0x33, 0x22, NETWORK)
    expect2 = closest([n for n in NETWORK if n != 0x33], 0x22)
    ck("换起点换目标仍收敛(独立性)", r2["result"] == expect2)
    ck("被询问节点数 ≤ ALPHA×轮数(α 并发的预算感)",
       len(r["queried"]) <= ALPHA * r["rounds"])
    return c


def _demo() -> None:
    print("E27 · 迭代查找 target=0x30(节点 0x00 发起, 8 位空间)")
    r = iterative_lookup(0x00, 0x30, NETWORK)
    print(f"  网络节点: {[hex(n) for n in NETWORK]}")
    print(f"  异或距离: {sorted(((hex(n), n ^ 0x30) for n in NETWORK),
                             key=lambda x: x[1])}")
    print(f"  收敛结果(最近 {K} 个): {[hex(n) for n in r['result']]},"
          f" 用了 {r['rounds']} 轮, 问了 {[hex(n) for n in r['queried']]}")
    print("  要点: 距离=⊕;高比特定桶;查找=滚雪球式问最近的人;")
    print("        真网络 160 位, 每跳至少消一个比特 → log N 跳内收敛。")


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
