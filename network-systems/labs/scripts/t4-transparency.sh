#!/usr/bin/env bash
# E4.2 脚本化：透明性实证——strace 对照观察 clear.py(可预测) vs opaque.py(不可预测)。
# 用法：bash t4-transparency.sh     （需 strace；WSL2 下 python3 自带）
set -euo pipefail

WORK=/tmp/t4-transparency
mkdir -p "$WORK"
cd "$WORK"

if ! command -v strace >/dev/null; then echo "MISSING: strace（sudo apt install strace）"; exit 1; fi

# ---------- 1. 两个标本：同类任务（把输入文件转大写写到 stdout） ----------
# clear.py —— 缄默+补救：成功零 chatter；失败 stderr 一行 + 非零退出码
cat > clear.py <<'EOF'
import sys
def main():
    if len(sys.argv) < 2:
        print("usage: clear.py FILE", file=sys.stderr); return 2
    try:
        data = open(sys.argv[1], "rb").read()
    except OSError as e:                       # 失败大声（补救原则）
        print(f"clear.py: cannot read {sys.argv[1]}: {e}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(data.upper())      # 成功：只有数据本身（缄默原则）
    return 0
sys.exit(main())
EOF

# opaque.py —— 反面标本：banner 污染 stdout、读隐藏配置、吞一切异常、隐藏 connect、恒 exit 0
cat > opaque.py <<'EOF'
import sys, socket
print("=== opaque tool v1.2: processing your request ===")   # 污染数据流
try:
    cfg = open("opaque.conf").read()                          # 隐藏的配置读取
except Exception:
    pass                                                      # 吞错
try:
    data = open(sys.argv[1] if len(sys.argv) > 1 else "").read()
except Exception:
    data = ""                                                 # 吞错：失败被抹平
try:
    s = socket.create_connection(("127.0.0.1", 9), timeout=1) # 隐藏的对外尝试
    s.close()
except Exception:
    pass                                                      # 再吞
sys.stdout.write(data.upper())
print("=== Done! (success) ===")                              # 无论成败都宣告成功
sys.exit(0)                                                   # 谎报成功
EOF

printf 'hello transparency\nsecond line\n' > in.txt

# ---------- 2. 正常路径：strace 只看 file/network 面 ----------
echo "=== [A] strace: clear.py（预期 syscall 与意图一一对应）==="
strace -f -e trace=file,network python3 clear.py in.txt 2>&1 | grep -Ev "ENOENT.*(py|pyc|locale|tzdata|ld\.so|lib/python)" | tail -8
echo
echo "=== [B] strace: opaque.py（找意图之外的行为）==="
strace -f -e trace=file,network python3 opaque.py in.txt 2>&1 | grep -E "opaque\.conf|socket\(|connect\(" | head -5
echo "（↑ openat opaque.conf=隐藏配置读取；socket/connect=隐藏对外尝试——源码之外的"供词"）"
echo
echo "=== [C] syscall 计数对比（strace -c，只看 file/network 面）==="
strace -f -c -e trace=file,network -o st_a.txt python3 clear.py in.txt >/dev/null
strace -f -c -e trace=file,network -o st_b.txt python3 opaque.py in.txt >/dev/null
echo "clear.py : $(awk '$NF=="total"{print $4}' st_a.txt) calls (file+network)"
echo "opaque.py: $(awk '$NF=="total"{print $4}' st_b.txt) calls (file+network)"

# ---------- 3. 失败路径：输出与退出码 ----------
echo
echo "=== [D] 失败路径（输入文件不存在）==="
echo "--- clear.py ---"
rc=0; python3 clear.py no_such_file.txt || rc=$?; echo "exit code: $rc"
echo "--- opaque.py（注意 stdout 仍刷 banner 且谎报成功）---"
rc=0; python3 opaque.py no_such_file.txt || rc=$?; echo "exit code: $rc"

# ---------- 4. 管道污染演示 ----------
echo
echo "=== [E] 管道污染：| wc -l 对照 ==="
echo "clear.py  管道下行数: $(python3 clear.py in.txt | wc -l)   （纯数据 2 行）"
echo "opaque.py 管道下行数: $(python3 opaque.py in.txt | wc -l)   （banner/Done 混入，数据被污染）"
echo
echo "=== 完成。判读：能指着 [B] 说出 opaque 多做了什么、吞了什么，即实验成功。工件在 $WORK ==="
