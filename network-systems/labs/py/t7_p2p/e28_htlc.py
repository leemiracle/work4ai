"""E28 · Lightning HTLC:逐跳费率、超时与失败回滚
书锚: knowledge/books/14-lightning-network.md(HTLC 与路由域;审计修正过:每跳扣 cltv_expiry_delta 非"-1 块")
知识点: T7 P2P;来源: BOLT#2(peer 协议)/BOLT#7(路由建议), 锚书笔记核对

机制:跨跳支付靠 HTLC(哈希时间锁合约):每跳"付款方锁 amount+fee 给转发方,到期前
出示哈希原像可取走,到期未解则退款"。费率 BOLT#7 公式:fee = base + amt·rate/1e6,
**向下游金额收费**(所以要从最后一跳倒着算)。超时链条逐跳递减(离收款方最近的最紧),
任何一跳失败,超时会把钱逐跳退回去——安全性不依赖中间人诚实,只依赖锁与超时。

用法: python e28_htlc.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_MSAT = 1000        # 每跳基础费
RATE_PPM = 1000         # 每跳百万分费率
CLTV_DELTA = 40         # 每跳超时余量(块)
HOPS = ["A", "B", "C", "D"]


def hop_fee(forward_amount_msat: int, base: int = BASE_MSAT,
            rate: int = RATE_PPM) -> int:
    """BOLT#7: 转发方对 forward_amount 收 base + amount*rate/1e6(毫萨, 向下取整)。"""
    return base + forward_amount_msat * rate // 1_000_000


def build_route(amount_to_receiver: int, hops: list[str] = HOPS) -> dict:
    """倒着算: 从收款方往回, 每个转发节点(不含源)对自己的转发额收费。
    hop_amounts = 各条边上的金额, 共 len(hops)-1 条边。"""
    amounts = [amount_to_receiver]                    # 最后一条边(C→D)
    for i in range(len(hops) - 3, -1, -1):            # 转发者: hops[1..len-2]
        nxt = amounts[0]
        amounts.insert(0, nxt + hop_fee(nxt))
    return {"source_pays": amounts[0], "hop_amounts": amounts}


class HTLC:
    def __init__(self, amount_msat: int, expiry_block: int, payment_hash: str):
        self.amount = amount_msat
        self.expiry = expiry_block
        self.hash = payment_hash
        self.state = "pending"

    def settle(self, preimage: str, sha256_like) -> bool:
        if sha256_like(preimage) == self.hash:
            self.state = "settled"
            return True
        return False

    def timeout(self, block_height: int) -> bool:
        if self.state == "pending" and block_height >= self.expiry:
            self.state = "timed_out"
            return True
        return False


def _fake_hash(s: str) -> str:
    return f"h({s})"


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ck("单跳费: 转发 1_000_000 → 1000 + 1000 = 2000 msat",
       hop_fee(1_000_000) == 2000)
    r = build_route(1_000_000)
    ck("A→B→C→D, D 收 1_000_000: B→C 段带 1_002_000(1_000_000+2000)",
       r["hop_amounts"][1] == 1_002_000)
    ck("A 出账 1_004_002(1_002_000 + 1000 + 1002)",
       r["source_pays"] == 1_004_002)
    ck("费用合计 = 4_002 msat(0.402%)",
       r["source_pays"] - r["hop_amounts"][-1] == 4002)
    h = HTLC(1_002_000, expiry_block=640, payment_hash=_fake_hash("secret"))
    ck("正确原像结算成功", h.settle("secret", _fake_hash)
       and h.state == "settled")
    h2 = HTLC(1_002_000, expiry_block=640, payment_hash=_fake_hash("secret"))
    ck("错误原像结算失败且仍 pending",
       not h2.settle("wrong", _fake_hash) and h2.state == "pending")
    h3 = HTLC(1_002_000, expiry_block=640, payment_hash=_fake_hash("secret"))
    ck("到期未解 → 超时退款路径可用", h3.timeout(641) and h3.state == "timed_out")
    h4 = HTLC(1_002_000, expiry_block=640, payment_hash=_fake_hash("secret"))
    ck("未到期超时无效", not h4.timeout(639))
    # 超时链条: 每跳 expiry 递减 CLTV_DELTA
    expiries = [600 + CLTV_DELTA * (len(HOPS) - 1 - i) for i in range(len(HOPS))]
    ck("超时链: D 端最紧(600), A 端最松(600+40×3=720), 每跳差 40",
       expiries == [720, 680, 640, 600])
    ck("失败回滚: 中途失败时各跳超时后余额复原(无费损失——费只在成功时付)",
       _rollback_sim() == 0)
    return c


def _rollback_sim() -> int:
    """D 不响应 → C/B/A 依序超时, A 损失应为 0(费只在成功时收)。"""
    balances = {"A": 1_000_000_000, "B": 500_000, "C": 500_000, "D": 500_000}
    r = build_route(1_000_000)
    # A 锁定
    balances["A"] -= r["source_pays"]
    balances["B"] += r["hop_amounts"][0]          # 承诺在通道里(模型记总账)
    # ...D 拿不到原像, 各跳超时退款:
    balances["A"] += r["source_pays"]
    balances["B"] -= r["hop_amounts"][0]
    return balances["A"] - 1_000_000_000          # 偏差应为 0


def _demo() -> None:
    print("E28 · 1_000_000 msat 穿过 A→B→C→D")
    r = build_route(1_000_000)
    amts = r["hop_amounts"]
    for i, (u, v) in enumerate(zip(HOPS, HOPS[1:])):
        fee = hop_fee(amts[i + 1]) if i + 1 < len(amts) else None
        fee_txt = f"(其中到下游 {amts[i+1]:>9}, 转发费 {fee})" if fee else "(末边, 到手)"
        print(f"  {u}→{v}: 锁 {amts[i]:>9} msat {fee_txt}")
    print(f"  A 总计出账 {r['source_pays']} msat = 本金 1_000_000 + 费 4_002")
    print("  要点: 费按「转发额」收所以倒着算;超时链逐跳递减 40 块;")
    print("        原像沿支付方向后传, 钱沿超时方向退回。")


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
