#!/usr/bin/env bash
# E5.1 脚本化：mTLS 双向认证三连测（成功/无客户端证书/客户端不信任CA）。
# 用法：bash labs/scripts/t5-mtls.sh [端口]   （无需 root）
set -euo pipefail
PORT="${1:-9501}"
DIR=$(mktemp -d /tmp/t5-pki.XXXXXX)

cd "$DIR"
# 1) 迷你 PKI：根 CA + 服务器证书(SAN) + 客户端证书（全部有效期 1 天）
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 1 \
  -subj "/CN=T5 Lab Root CA" >/dev/null 2>&1
openssl req -new -newkey rsa:2048 -nodes -keyout server.key -out server.csr \
  -subj "/CN=localhost" >/dev/null 2>&1
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 1 \
  -out server.crt -extfile <(printf 'subjectAltName=DNS:localhost,IP:127.0.0.1') >/dev/null 2>&1
openssl req -new -newkey rsa:2048 -nodes -keyout client.key -out client.csr \
  -subj "/CN=t5-client" >/dev/null 2>&1
openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 1 \
  -out client.crt >/dev/null 2>&1

# 2) 服务端：-Verify 大写 = 要求并验证客户端证书（mTLS）
timeout 15 openssl s_server -accept "$PORT" -cert server.crt -key server.key \
  -CAfile ca.crt -Verify 1 -tls1_2 -quiet >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 1

echo "=== 用例1：持客户端证书（应成功，Verify return code: 0） ==="
printf 'hello mTLS\n' | timeout 3 openssl s_client -connect "127.0.0.1:$PORT" \
  -CAfile ca.crt -cert client.crt -key client.key 2>/dev/null \
  | grep -E "Verify return code|subject=|issuer=" || true

echo "=== 用例2：无客户端证书（应被服务端拒绝：alert certificate required） ==="
OUT2=$(printf 'x\n' | timeout 3 openssl s_client -connect "127.0.0.1:$PORT" -CAfile ca.crt 2>&1 || true)
echo "$OUT2" | grep -iE "alert|error|fail" | head -3 || echo "(未见 alert——检查 s_server 是否用了大写 -Verify)"

echo "=== 用例3：客户端不信任 CA（Verify return code 非 0，常见 19/20/21） ==="
printf 'x\n' | timeout 3 openssl s_client -connect "127.0.0.1:$PORT" \
  -cert client.crt -key client.key 2>/dev/null \
  | grep -E "Verify return code" || true

echo "=== PKI 工件目录：$DIR（openssl x509 -noout -text -in server.crt 可查 SAN/有效期；用后可删） ==="
