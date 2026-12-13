#!/usr/bin/env bash
# E7.1 脚本：支付通道全流程（regtest 容器形态）+ 无 docker 替代（承诺事务结构解析）
# 用法：
#   bash labs/scripts/t7-openchannel.sh                     # 容器全流程〔需扩展环境〕
#   bash labs/scripts/t7-openchannel.sh --parse-tx <txid|rawhex>   # 纯本机替代（curl+python3/bitcoin-cli）
# 容器名可用环境变量覆盖：BITCOIND / ALICE / BOB（默认 bitcoind / alice / bob）
set -euo pipefail
BITCOIND="${BITCOIND:-bitcoind}"; ALICE="${ALICE:-alice}"; BOB="${BOB:-bob}"

LN() { docker exec "$1" lncli --network=regtest "${@:2}"; }
BC()  { docker exec "$BITCOIND" bitcoin-cli -regtest "$@"; }

MINER_ADDR=""
miner_addr() {  # bitcoind 新版需先建钱包
  if [ -z "$MINER_ADDR" ]; then
    MINER_ADDR="$(BC getnewaddress 2>/dev/null || { BC createwallet miner >/dev/null 2>&1 || true; BC getnewaddress; })"
  fi
  echo "$MINER_ADDR"
}
mine() { BC generatetoaddress "$1" "$(miner_addr)"; }

J() { python3 -c "import json,sys; d=json.load(sys.stdin); print($1)"; }

# ---------- 替代模式：解析承诺事务输出结构（无需 docker）----------
parse_tx() {
  local arg="$1" hex=""
  # 参数恰好 64 个 hex 字符 → 视为 txid，从公开浏览器 API 拉取 raw hex（raw tx 远长于 64 字符，不会误判）
  if [[ "$arg" =~ ^[0-9a-fA-F]{64}$ ]]; then
    echo "# txid=$arg  经 blockstream.info 获取 raw hex（失败可换 https://mempool.space/api/tx/$arg/hex）"
    hex="$(curl -fsSL "https://blockstream.info/api/tx/${arg}/hex" || curl -fsSL "https://mempool.space/api/tx/${arg}/hex")"
    hex="$(echo "$hex" | tr -d '[:space:]')"
  else
    hex="$(echo "$arg" | tr -d '[:space:]')"
  fi
  if command -v bitcoin-cli >/dev/null 2>&1; then
    echo "# 解码器：bitcoin-cli decoderawtransaction"
    bitcoin-cli decoderawtransaction "$hex" | python3 -c '
import json,sys
d=json.load(sys.stdin)
print("txid:", d.get("txid"))
print("locktime:", d.get("locktime"), "  (非零=承诺序号编码处)")
for i,v in enumerate(d.get("vout",[])):
    sp=v["scriptPubKey"]; typ=sp.get("type","?")
    tag="?"
    if typ=="witness_v0_keyhash": tag="to_remote? P2WPKH（立即可花）"
    elif typ=="witness_v0_scripthash": tag="to_local?/HTLC? P2WSH（CSV 藏在脚本里，只见哈希）"
    print(f"  vout[{i}] value={v['value']} type={typ} {tag}")
print("解读：单输入花 funding 的 P2WSH + 输出含 P2WPKH 与 P2WSH → 典型承诺事务；")
print("      输出数=2+每个在途 HTLC 一个（B1#10）；funding 本身则是单个 P2WSH 输出。")'
  else
    echo "# 解码器：python3（bitcoin-cli 不可用时的纯手工解析）"
    TXHEX="$hex" python3 - <<'EOF'
import os
b = bytes.fromhex(os.environ["TXHEX"].strip())
def varint(b,i):
    n=b[i]; i+=1
    if n<253: return n,i
    if n==253: return int.from_bytes(b[i:i+2],'little'), i+2
    if n==254: return int.from_bytes(b[i:i+4],'little'), i+4
    return int.from_bytes(b[i:i+8],'little'), i+8
i=0
ver=int.from_bytes(b[i:i+4],'little'); i+=4
segwit = b[i]==0 and b[i+1]==1
if segwit: i+=2                      # marker+flag
n_in,i=varint(b,i)
for _ in range(n_in):                # 跳过输入：txid(32)+vout(4)+len+script+seq(4)
    i+=36; l,i=varint(b,i); i+=l+4
n_out,i=varint(b,i)
print(f"version={ver} segwit={segwit} inputs={n_in} outputs={n_out}")
for k in range(n_out):
    val=int.from_bytes(b[i:i+8],'little'); i+=8
    l,i=varint(b,i); sc=b[i:i+l]; i+=l
    if sc[:2]==b'\x00\x14': tag="P2WPKH（to_remote：对方立即可花）"
    elif sc[:2]==b'\x00\x20': tag="P2WSH（to_local/HTLC：CSV 藏在脚本哈希后）"
    else: tag=f"其他脚本 {sc[:4].hex()}..."
    print(f"  vout[{k}] value={val} sat script={l}B {tag}")
if segwit:                            # 跳过 witness：每输入 1 个 varint 长度前缀的字段组
    for _ in range(n_in):
        m,i=varint(b,i)
        for _ in range(m):
            l,i=varint(b,i); i+=l
locktime=int.from_bytes(b[i:i+4],'little')
print(f"locktime={locktime}  (非零=承诺序号编码处)")
print("解读：输出数=2+在途 HTLC 数；funding 事务则只有 1 个 P2WSH 输出。")
EOF
  fi
}

case "${1:-}" in
  --parse-tx) shift; [ $# -ge 1 ] || { echo "用法: $0 --parse-tx <txid|rawhex>" >&2; exit 2; }; parse_tx "$1"; exit 0 ;;
esac

# ---------- 容器全流程〔需扩展环境〕----------
echo "== 0. 环境自检 =="
docker info >/dev/null 2>&1 || { echo "MISSING: docker 未运行（用 --parse-tx 替代路径）" >&2; exit 1; }
LN "$ALICE" getinfo >/dev/null    || { echo "MISSING: 容器 $ALICE 的 lncli 不通" >&2; exit 1; }
echo "OK: $ALICE / $BOB / $BITCOIND"

echo "== 1. 水龙头注资（先挖 101 块给矿工钱包成熟 coinbase，再注资 bob 10 BTC、alice 1 BTC）=="
BOB_ADDR=$(LN "$BOB" newaddress p2wkh | J 'd["address"]')
AL_ADDR=$(LN "$ALICE" newaddress p2wkh | J 'd["address"]')
mine 101 >/dev/null                       # 顺序不能反：fresh regtest 的 bitcoind 钱包先要有币
BC sendtoaddress "$BOB_ADDR" 10 >/dev/null
BC sendtoaddress "$AL_ADDR" 1  >/dev/null
mine 6 >/dev/null
echo "alice 链上余额: $(LN "$ALICE" walletbalance | J 'd["confirmed_balance"]') sat"

echo "== 2. connect + openchannel（funding=第 1 笔链上事务）=="
BOB_KEY=$(LN "$BOB" getinfo | J 'd["identity_pubkey"]')
LN "$ALICE" connect "$BOB_KEY@${BOB}:9735" >/dev/null 2>&1 || true
FUNDING=$(LN "$ALICE" openchannel --node_key="$BOB_KEY" --local_amt=5000000)
FUND_TX=$(echo "$FUNDING" | J 'd["funding_txid"]')
echo "funding_txid=$FUND_TX（2-of-2 多签，观察 B1#6）"
mine 6 >/dev/null
echo "通道: $(LN "$ALICE" listchannels | python3 -c 'import json,sys; d=json.load(sys.stdin); c=d["channels"][0]; print("chan_id=%s capacity=%s local=%s remote=%s" % (c["chan_id"], c["capacity"], c["local_balance"], c["remote_balance"]))')"

echo "== 3. 发票支付（通道内第 1 笔：链下，零上链）=="
INV=$(LN "$BOB" addinvoice --amt=100000)
PAY_REQ=$(echo "$INV" | J 'd["payment_request"]')
echo "发票前缀（lnbcrt+金额编码，观察 B1#19）: ${PAY_REQ:0:24}..."
LN "$ALICE" payinvoice "$PAY_REQ" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("支付哈希:", d.get("payment_hash")); print("原像:  ", d.get("payment_preimage"))'

echo "== 4. 余额对比（此消彼长、链上无新交易）=="
LN "$ALICE" listchannels | python3 -c 'import json,sys; c=json.load(sys.stdin)["channels"][0]; print("支付后 local=%s remote=%s（差 100000 msat）" % (c["local_balance"], c["remote_balance"]))'

echo "== 5. 合作关闭（closing=第 2 笔链上事务）=="
OUT_IDX=$(LN "$ALICE" listchannels | J 'd["channels"][0]["chan_point"].split(":")[1]')
# closechannel 会流式等待关闭交易被确认——须在后台跑、边挖块边等，否则死等超时
( LN "$ALICE" closechannel --funding_txid="$FUND_TX" --output_index="$OUT_IDX" >/tmp/t7-close.txt 2>&1 \
  || LN "$ALICE" closechannel "$FUND_TX" "$OUT_IDX" >/tmp/t7-close.txt 2>&1 ) &
CLOSE_PID=$!
sleep 3
mine 6 >/dev/null
wait "$CLOSE_PID" || true
echo "完成：N 笔链下支付 → 2 笔链上事务（funding + closing），B1#5 实证。"
echo "变体：--parse-tx $FUND_TX 可解析 funding（单 P2WSH 输出）与承诺事务结构差异。"
