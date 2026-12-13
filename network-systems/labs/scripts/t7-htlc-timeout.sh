#!/usr/bin/env bash
# E7.2 脚本：HTLC 成功/超时（失败）双路径（regtest 容器形态）+ 无 docker 替代（--sim 合约分支模拟）
# 用法：
#   bash labs/scripts/t7-htlc-timeout.sh            # 容器路径〔需扩展环境〕（复用/重建 E7.1 的通道）
#   bash labs/scripts/t7-htlc-timeout.sh --sim      # 纯本机替代：python 模拟 HTLC 双分支（B1#10/#11/#12）
#   挂起变体（手工选做）：docker stop $BOB 后重跑，再 docker start $BOB —— 观察 in-flight 与失败回传
# 提示：lncli sendpayment 的旗标/单位随 lnd 版本略有差异（--amt 在新版为 msat），先看 sendpayment --help。
set -euo pipefail
BITCOIND="${BITCOIND:-bitcoind}"; ALICE="${ALICE:-alice}"; BOB="${BOB:-bob}"
LN() { docker exec "$1" lncli --network=regtest "${@:2}"; }
BC() { docker exec "$BITCOIND" bitcoin-cli -regtest "$@"; }
J() { python3 -c "import json,sys; d=json.load(sys.stdin); print($1)"; }

sim_htlc() {
python3 - <<'EOF'
# HTLC 合约分支模拟：语义等价观察（B1#10 两分支 / B1#12 原子性）
# 教学简化版 Bitcoin Script（BOLT#3 实际脚本另含 revocation 分支与多签细节）：
#   OP_IF
#       OP_SHA256 <payment_hash> OP_EQUALVERIFY <收款方> OP_CHECKSIG   # 成功分支：原像
#   OP_ELSE
#       <cltv_expiry> OP_CLTV OP_DROP <付款方> OP_CHECKSIG             # 超时分支：退款
#   OP_ENDIF
import hashlib
H = lambda p: hashlib.sha256(p).digest()

AMOUNT_MSAT   = 100_000
CLTV_EXPIRY   = 800_040          # 绝对块高（末端跳的到期高度）
PREIMAGE      = b"coffee-42"
PAYMENT_HASH  = H(PREIMAGE)

class Chain:
    def __init__(self, h): self.h = h
    def mine(self, n): self.h += n; print(f"  [挖 {n} 块] 当前块高 {self.h}")

def try_success(preimage, h):
    if H(preimage) == PAYMENT_HASH and h < CLTV_EXPIRY:
        return f"success: 收款方出示原像 → +{AMOUNT_MSAT} msat（原像反向传播的终点）"
    return None

def try_timeout(h):
    if h >= CLTV_EXPIRY:
        return f"timeout: 块高 {h} ≥ cltv {CLTV_EXPIRY} → 退回付款方 {AMOUNT_MSAT} msat"
    return None

print("== 时间线 A：到期前出示原像（成功分支）==")
c = Chain(800_000); c.mine(30)
r = try_success(PREIMAGE, c.h);  print(" ", r or "分支不成立")
r = try_timeout(c.h);            print(" ", r or "超时分支不成立（尚未到期）")

print("== 时间线 B：到期仍无原像（超时分支——失败路径的链上形态）==")
c = Chain(800_000); c.mine(45)
r = try_success(b"wrong", c.h);  print(" ", r or "原像不匹配：成功分支不成立（谁也拿不走钱）")
r = try_timeout(c.h);            print(" ", r or "超时分支不成立")

print("== 每跳扣减（B1#11）：同一路径首跳/末跳的绝对到期高度 ==")
delta = 40                        # 每跳 cltv_expiry_delta（≥18 块下限论证见主题 A2）
final = 800_040
hop_n = 3
for k in range(hop_n, 0, -1):
    print(f"  第 {k} 跳（离终点还 {k} 跳）绝对到期 = {final + k*delta}")
print("  → 首跳最远、末跳最近；delta 给转发节点留上链超时窗口。")
EOF
}

case "${1:-}" in
  --sim) sim_htlc; exit 0 ;;
esac

# ---------- 容器路径〔需扩展环境〕----------
docker info >/dev/null 2>&1 || { echo "MISSING: docker 未运行（用 --sim 替代路径）" >&2; exit 1; }
MINER_ADDR="$(BC getnewaddress 2>/dev/null || { BC createwallet miner >/dev/null 2>&1 || true; BC getnewaddress; })"
mine() { BC generatetoaddress "$1" "$MINER_ADDR" >/dev/null; }
BOB_KEY=$(LN "$BOB" getinfo | J 'd["identity_pubkey"]')

echo "== 0. 确保通道存在（复用 E7.1，无则新建）=="
if [ "$(LN "$ALICE" listchannels | J 'len(d["channels"])')" = "0" ]; then
  echo "（未发现通道，走 E7.1 开通道流程）"
  BOB_ADDR=$(LN "$BOB" newaddress p2wkh | J 'd["address"]')
  AL_ADDR=$(LN "$ALICE" newaddress p2wkh | J 'd["address"]')
  mine 101                                # 顺序不能反：矿工钱包先有成熟 coinbase
  BC sendtoaddress "$BOB_ADDR" 10 >/dev/null; BC sendtoaddress "$AL_ADDR" 1 >/dev/null; mine 6
  LN "$ALICE" connect "$BOB_KEY@${BOB}:9735" >/dev/null 2>&1 || true
  LN "$ALICE" openchannel --node_key="$BOB_KEY" --local_amt=5000000 >/dev/null
  mine 6
fi
CHAN=$(LN "$ALICE" listchannels | python3 -c 'import json,sys; c=json.load(sys.stdin)["channels"][0]; print("chan_id=%s local=%s remote=%s" % (c["chan_id"], c["local_balance"], c["remote_balance"]))')
echo "通道: $CHAN"

echo "== 1. 成功路径：bob 发票 → alice 支付（preimage 揭示，B1#10 成功分支）=="
INV=$(LN "$BOB" addinvoice --amt=50000)
LN "$ALICE" payinvoice "$(echo "$INV" | J 'd["payment_request"]')" \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print("  payment_hash:", d.get("payment_hash")); print("  preimage    :", d.get("payment_preimage"))'
LN "$BOB" listinvoices | python3 -c 'import json,sys; inv=json.load(sys.stdin)["invoices"][-1]; print("  bob 侧发票状态:", inv["state"])'

echo "== 2. 失败路径：随机 payment_hash（无人知晓原像 → 必败 HTLC，即 probing 的机制基础 B1#20）=="
RAND_HASH=$(openssl rand -hex 32)
echo "  随机 payment_hash=$RAND_HASH"
if LN "$ALICE" sendpayment --dest="$BOB_KEY" --payment_hash="$RAND_HASH" --amt=50000 --final_cltv_delta=40 --timeout=20s 2>&1 | tee /tmp/t7-sendpay.txt; then
  echo "  [意外] SUCCEEDED：随机哈希撞上真实发票？重跑换随机数。"
else
  echo "  → 预期 FAILED（错误码含 INCORRECT_OR_UNKNOWN_PAYMENT_DETAILS），余额无损（B1#12 整体退款）。"
fi
LN "$ALICE" listchannels | python3 -c 'import json,sys; c=json.load(sys.stdin)["channels"][0]; print("  失败后通道余额: local=%s remote=%s（应与支付前一致）" % (c["local_balance"], c["remote_balance"]))'

echo "== 3. 挂起变体（手工选做）：docker stop $BOB → 重跑第 2 步 → listpayments 见 pending → docker start $BOB 观察失败回传 =="
echo "提示：完整链上超时需 force-close 后等 CSV，超出行为观察级，见实验文件判读节。"
