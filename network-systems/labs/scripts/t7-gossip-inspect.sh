#!/usr/bin/env bash
# E7.3 脚本：gossip 消息结构与费率观察（regtest 容器形态）+ 无 docker 替代（--parse-update 解析 BOLT#7 样例）
# 用法：
#   bash labs/scripts/t7-gossip-inspect.sh                  # 容器路径〔需扩展环境〕
#   bash labs/scripts/t7-gossip-inspect.sh --parse-update   # 纯本机替代：按 BOLT#7 逐字段解析 channel_update
# 字段表（BOLT #7）：type(2B)=0x0102 | chain_hash(32B) | short_channel_id(8B) | timestamp(4B)
#   | flags(2B) | cltv_expiry_delta(2B) | htlc_minimum_msat(8B) | fee_base_msat(4B)
#   | fee_proportional_millionths(4B) | htlc_maximum_msat(8B,可选) | signature(64B)
set -euo pipefail
ALICE="${ALICE:-alice}"; BITCOIND="${BITCOIND:-bitcoind}"
LN() { docker exec "$1" lncli --network=regtest "${@:2}"; }

parse_update() {
python3 - <<'EOF'
# 自造样例（结构教学用；签名 64B 为占位，不可验签）。构造 → hex → 逐字段解码。
import struct
chain_hash  = b"\x00" * 32                       # 主网实为比特币创世块哈希（占位）
scid        = struct.pack(">Q", (800_000 << 40) | (10 << 16) | 1)   # 块高|交易序号|vout
timestamp   = struct.pack(">I", 1_700_000_000)
flags       = struct.pack(">H", 0x0001)          # bit0=方向（node1→node2）
cltv_delta  = struct.pack(">H", 40)
min_htlc    = struct.pack(">Q", 1_000)
fee_base    = struct.pack(">I", 1_000)           # 1000 msat 固定费
fee_prop    = struct.pack(">I", 2_500)           # 百万分之 2500 = 0.25%
max_htlc    = struct.pack(">Q", 100_000_000_000) # 可选字段（feature-gated）
sig         = b"\xAA" * 64                       # 占位签名
msg = struct.pack(">H", 0x0102) + chain_hash + scid + timestamp + flags \
    + cltv_delta + min_htlc + fee_base + fee_prop + max_htlc + sig

print(f"channel_update 样例 hex（{len(msg)}B）: {msg.hex()[:96]}...")
b, off = msg, 0
def take(n, fmt=None, label=""):
    global off
    raw = b[off:off+n]; off += n
    val = struct.unpack(fmt, raw)[0] if fmt else None
    print(f"  [{off-n:3d}..{off-1:3d}] {label:<34} {raw.hex() if val is None else val}")
    return val
take(2,  ">H", "type（0x0102=channel_update）")
take(32, None, "chain_hash（占位；主网=创世块哈希）")
v = take(8, ">Q", "short_channel_id（原始 8B）")
blk, tx, out = (v >> 40) & 0xFFFFFF, (v >> 16) & 0xFFFFFF, v & 0xFFFF
print(f"          ↳ 拆解: 块高 {blk} | 交易序号 {tx} | vout {out}  → 对应 funding 的 chan_point")
take(4,  ">I", "timestamp")
take(2,  ">H", "flags（bit0=方向）")
take(2,  ">H", "cltv_expiry_delta（B1#11）")
take(8,  ">Q", "htlc_minimum_msat")
take(4,  ">I", "fee_base_msat（固定费）")
take(4,  ">I", "fee_proportional_millionths（比例费）")
take(8,  ">Q", "htlc_maximum_msat（可选字段）")
take(64, None, "signature（占位，不可验签）")
print("解读：费率两字段就长在拓扑通告里——『拓扑通告与定价表合一』（A3 样本一）；")
print("      同一通道另一方向是另一条 channel_update（有向图，B1#16）。")
EOF
}

case "${1:-}" in
  --parse-update) parse_update; exit 0 ;;
esac

# ---------- 容器路径〔需扩展环境〕----------
docker info >/dev/null 2>&1 || { echo "MISSING: docker 未运行（用 --parse-update 替代路径）" >&2; exit 1; }
LN "$ALICE" getinfo >/dev/null || { echo "MISSING: 容器 $ALICE 的 lncli 不通" >&2; exit 1; }

echo "== 1. 取一条通道的 chan_id =="
CHAN_ID=$(LN "$ALICE" listchannels | python3 -c 'import json,sys; print(json.load(sys.stdin)["channels"][0]["chan_id"])')
echo "chan_id=$CHAN_ID"

echo "== 2. getchaninfo：两个方向各一条 policy（channel_update 的解码视图，B1#15）=="
(LN "$ALICE" getchaninfo --chan_id="$CHAN_ID" 2>/dev/null || LN "$ALICE" getchaninfo "$CHAN_ID") | python3 -c '
import json,sys
d=json.load(sys.stdin)
print("capacity:", d.get("capacity"))
for side in ("node1_policy","node2_policy"):
    p=d.get(side) or {}
    print(f"{side}: time_lock_delta={p.get(\"time_lock_delta\")} fee_base_msat={p.get(\"fee_base_msat\")} "
          f"fee_rate_msat={p.get(\"fee_rate_msat\")} min_htlc={p.get(\"min_htlc\")} disabled={p.get(\"disabled\")}")'

echo "== 3. describegraph：节点数与边数（公开通道=2 条有向边，B1#16）=="
LN "$ALICE" describegraph | python3 -c 'import json,sys; d=json.load(sys.stdin); print(f"nodes={len(d[\"nodes\"])} edges={len(d[\"edges\"])}（edges≈2x公开通道数）")'

echo "== 4. 变体提示：updatechanpolicy 独立改一侧费率，再回到第 2 步对比 =="
echo "  lncli --network=regtest updatechanpolicy --base_fee_msat 5000 --fee_rate 5000 --time_lock_delta 60 --chan_id $CHAN_ID"
echo "  → 同一通道、两个方向、可独立修改的费率——『市场化 LSA』的直接证据。"
