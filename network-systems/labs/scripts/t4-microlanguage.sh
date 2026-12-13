#!/usr/bin/env bash
# E4.3 脚本化：微语言案例——make 声明式流水线 vs Python 命令式（含手写增量逻辑）。
# 用法：bash t4-microlanguage.sh
set -euo pipefail

WORK=/tmp/t4-micro
rm -rf "$WORK"; mkdir -p "$WORK"
cd "$WORK"

# ---------- 1. 原始数据：1000 行 name,value ----------
awk 'BEGIN{srand(7); split("alpha beta gamma delta epsilon zeta",n," ");
  for(i=0;i<1000;i++) printf "%s,%d\n", n[(i%6)+1], (i*7919)%5000}' > raw.txt

# ---------- 2. 声明式版：Makefile（规则=数据，make=解释器） ----------
cat > Makefile <<'EOF'
FILTER ?= 2500
.PHONY: all clean
all: report.txt

filtered.txt: raw.txt
	@echo "[step] filter (>$(FILTER))"
	awk -F, -v th=$(FILTER) '$$2 > th' raw.txt > filtered.txt

agg.dat: filtered.txt
	@echo "[step] aggregate"
	awk -F, '{s[$$1]+=$$2} END{for(k in s) print s[k]","k}' filtered.txt | sort -rn > agg.dat

report: agg.dat
	@echo "[step] report"
	head -5 agg.dat | awk -F, '{printf "%-10s %8d\n", $$2, $$1}' > report
EOF

# ---------- 3. 命令式版：Python 手写控制流 + mtime 增量判断 ----------
cat > pipeline.py <<'EOF'
import os, sys, subprocess
TH = int(sys.argv[sys.argv.index("--th")+1]) if "--th" in sys.argv else 2500

def newer(dep, tgt):            # 手写 make 免费提供的脏检查
    return (not os.path.exists(tgt)) or os.path.getmtime(dep) > os.path.getmtime(tgt)

def step(deps, tgt, mkfile_fn):
    if any(newer(d, tgt) for d in deps):
        print(f"[step] rebuild {tgt}")
        with open(tgt + ".tmp", "w") as f: mkfile_fn(f)
        os.replace(tgt + ".tmp", tgt)
    else:
        print(f"[skip] {tgt} up to date")

def do_filter(f):
    for line in open("raw.txt"):
        name, val = line.strip().split(",")
        if int(val) > TH: f.write(f"{name},{val}\n")

def do_agg(f):
    s = {}
    for line in open("filtered.txt"):
        name, val = line.strip().split(",")
        s[name] = s.get(name, 0) + int(val)
    for k, v in sorted(s.items(), key=lambda kv: -kv[1]):
        f.write(f"{v},{k}\n")

def do_report(f):
    for line in open("agg.dat").readlines()[:5]:
        v, k = line.strip().split(",")
        f.write(f"{k:<10s} {int(v):8d}\n")

step(["raw.txt"], "filtered.txt", do_filter)
step(["filtered.txt"], "agg.dat", do_agg)
step(["agg.dat"], "report", do_report)
EOF

echo "=== 代码量对照 ==="
echo "Makefile      : $(wc -l < Makefile) 行（依赖=数据，控制流=0）"
echo "pipeline.py   : $(wc -l < pipeline.py) 行（其中增量脏检查为手写）"

# ---------- 4. 首次构建与增量性对照 ----------
echo; echo "=== [A] make 首次构建 ==="
make report
echo; echo "=== [B] make 第二次（增量：零工作）==="
make report
echo; echo "=== [C] python 第二次（增量：应为 skip）==="
python3 pipeline.py

# ---------- 5. 部分失效：只重跑下游 ----------
echo; echo "=== [D] touch filtered.txt 后 make（只重跑 aggregate+report）==="
sleep 1                          # 保证 mtime 严格变新（避开亚秒粒度）
touch filtered.txt
make report
echo "（↑ 不再出现 [step] filter——只重建被-touch 文件的下游）"

# ---------- 6. 引擎赠品：dry-run 与并行 ----------
echo; echo "=== [E] make -n（dry-run 预演，-n 惯例现场教学）==="
rm -f report                     # 目标缺失=确定性的"脏"，dry-run 必有输出
make -n report | head -4
echo; echo "=== [F] 变量改阈值=改数据不改代码 ==="
rm -f filtered.txt agg.dat report
make report FILTER=4000 > f.out   # 整段捕获再截取，避免管道 SIGPIPE 误伤子进程
head -2 f.out
head -3 report

# ---------- 7. 对拍 ----------
echo; echo "=== [G] 对拍（make 版 vs python 版产物）==="
rm -f filtered.txt agg.dat report && make -s report
cp report report.make.txt
rm -f filtered.txt agg.dat report && python3 pipeline.py >/dev/null
diff -q report.make.txt report >/dev/null && echo "两版产物一致" || { echo "!!! 不一致"; diff report.make.txt report; exit 1; }
echo "=== 完成。工件在 $WORK ==="
