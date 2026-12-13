#!/usr/bin/env bash
# E5.5 脚本化：摘要长度对照 + 截断摘要的生日碰撞直觉（无需 root）。
# 用法：bash labs/scripts/t5-hash-coll.sh
set -euo pipefail

echo "=== 同一输入的三个摘要（十六进制字符数 = 摘要 bit / 4） ==="
for h in md5sum sha1sum sha256sum; do
  d=$(printf 'hello' | "$h" | cut -d' ' -f1)
  printf "%-10s len=%2d  %s\n" "$h" "${#d}" "$d"
done

echo "=== 雪崩效应：改一个字符，摘要整体翻转 ==="
a=$(printf 'hello' | sha256sum | cut -d' ' -f1)
b=$(printf 'hellp' | sha256sum | cut -d' ' -f1)
echo "hello: $a"
echo "hellp: $b  ← 无前缀延续性，长度不变"

echo "=== 输入变长、摘要定长 ==="
BIG=$(mktemp /tmp/t5-big.XXXXXX.bin)
head -c 1048576 /dev/urandom > "$BIG"
for f in /dev/null /etc/hostname "$BIG"; do
  d=$(sha256sum "$f" | cut -d' ' -f1)
  printf "%-28s size=%8s B  摘要len=%d\n" "$f" "$(stat -c%s "$f")" "${#d}"
done
rm -f "$BIG"

echo "=== 生日碰撞直觉：截断摘要首次碰撞代价（每 +4bit 截断 ≈ ×4 次数） ==="
python3 - <<'EOF'
import hashlib, time
def first_collision(bits):
    seen, i, t0 = {}, 0, time.perf_counter()
    while True:
        t = hashlib.sha256(str(i).encode()).digest()[:bits // 8]
        if t in seen and seen[t] != i:
            return i, time.perf_counter() - t0
        seen[t] = i; i += 1
for bits in (16, 20, 24):
    n, dt = first_collision(bits)
    print(f"{bits:>2}-bit 截断：{n:>6} 次哈希后碰撞，耗时 {dt:.3f}s（理论量级 ~2^{bits//2}）")
EOF
echo "→ 外推：128bit 摘要的生日碰撞需 ~2^64 次（暴力不可行）；"
echo "→ 但 MD5 的 2004 碰撞是构造算法击穿——判级看“碰撞可否实际制造”（已破/弱化/现行）"
