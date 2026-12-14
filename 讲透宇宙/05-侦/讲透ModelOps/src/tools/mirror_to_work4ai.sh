#!/usr/bin/env bash
# mirror_to_work4ai.sh — 语料根 $R → work4ai 组目录 $G 镜像同步（幂等；只动镜像副本）。
#
# 步骤：
#   1.（可选 --regen-readme）先跑 w4_readme.py 重组组 README
#   2. src 白名单（目录 --delete 排除 __pycache__/*.pyc；单文件与 glob）
#   3. _kb 整树（--delete，排除 _progress/）
#   4. 镜像副本路径前缀改写：../../../..~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/ → ../
#   5. 镜像副本脱敏：按 $R/tools/mirror-redact.tsv 替换表逐条字面替换
#      $G/src 与 $G/_kb 下 .md/.tsv/.py/.sh/.cjs/.txt/.json（grep -Il '' 限定文本文件）
#   5b. 组目录一方文档同表脱敏：$G/README.md、$G/UNDERSTAND.md、$G/*/README.md、
#       $G/*/onboarding/*.md、$G/*/explain/*.md（--no-group-docs 跳过；
#       绝不碰任何 deepwiki/ 与 repo-docs/ 子树）
#   6. 镜像内 kb_tool index + check（末行须为 CHECK result=PASS FAIL=0…）
#   7. 末行汇总 MIRROR src_files=<n> src_bytes=<b> digests=<d> check=PASS
#
# 用法：bash mirror_to_work4ai.sh [--dry-run] [--regen-readme] [--no-group-docs]
#   --dry-run 只打印将做什么，不写任何文件；正式执行由主会话决定。
set -euo pipefail

# ---------- 路径变量（全部集中于此） ----------
R="${R:-/usr-data/data1/aiplus/model-ops}"
W="${W:-~/ai/work4ai}"
G="${G:-$W/讲透宇宙/05-侦/讲透ModelOps}"
SRC_DEST="$G/src"
KB_SRC="$R/_kb"
KB_DEST="$G/_kb"
KB_TOOL="${KB_TOOL:-/usr-data/data1/aiplus/tools/kb_tool.py}"
PY="${PY:-python3}"

# 路径前缀改写（步骤 4）：图谱单元源件在镜像里位于 src/ 的上一级
PREFIX_OLD='../../../..~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/'

# 脱敏替换表（步骤 5）：制表符分隔「原文<TAB>替换」，# 开头为注释，按文件顺序逐条字面应用
REDACT_TABLE="$R/tools/mirror-redact.tsv"
PY_REDACT='
import sys
# 字面替换（replace），不做正则；surrogateescape 保底非 UTF-8 字节原样往返
table_path, target = sys.argv[1], sys.argv[2]
pairs = []
with open(table_path, "rb") as fh:
    for raw in fh.read().decode("utf-8", "surrogateescape").split("\n"):
        line = raw.rstrip("\r")
        if line.strip() == "" or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 2 or parts[0] == "":
            continue
        pairs.append((parts[0], parts[1]))
with open(target, "rb") as fh:
    text = fh.read().decode("utf-8", "surrogateescape")
new = text
for a, b in pairs:
    new = new.replace(a, b)
if new != text:
    with open(target, "wb") as fh:
        fh.write(new.encode("utf-8", "surrogateescape"))
'

# src 白名单（步骤 2）
DELETE_DIRS=(research experience tools)
PLAIN_FILES=(模型操作手册.md README.md PROGRESS.md catalog.tsv ERRATA-FORMAL.md
  PROPOSAL-D-understand-queue.md TASKBOOK-D-GATE-ADDENDUM.md
  TASKBOOK-D-REVERIFY.md TASKBOOK-EXPERIENCE.md TASKBOOK-KB-TOOLS.md)

DRY=0
REGEN=0
NO_GROUP_DOCS=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    --regen-readme) REGEN=1 ;;
    --no-group-docs) NO_GROUP_DOCS=1 ;;
    *)
      echo "unknown arg: $arg (usage: $0 [--dry-run] [--regen-readme])" >&2
      exit 2
      ;;
  esac
done

say() { printf '%s\n' "$*"; }

# dry-run 只打印命令、不执行
do_run() {
  if [ "$DRY" = 1 ]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

# ---------- 步骤 1：可选重组 README ----------
if [ "$REGEN" = 1 ]; then
  say "== step1 regen group README"
  do_run "$PY" -B "$R/tools/w4_readme.py"
fi

# ---------- 步骤 2：src 白名单 ----------
say "== step2 src whitelist -> $SRC_DEST"
if [ "$DRY" = 1 ]; then
  printf '[dry-run] mkdir -p %s\n' "$SRC_DEST"
else
  mkdir -p "$SRC_DEST"
fi
for d in "${DELETE_DIRS[@]}"; do
  if [ -d "$R/$d" ]; then
    do_run rsync -a --delete --exclude '__pycache__/' --exclude '*.pyc' \
      "$R/$d/" "$SRC_DEST/$d/"
  else
    say "WARN skip (missing dir): $R/$d"
  fi
done
shopt -s nullglob
FILE_ITEMS=("${PLAIN_FILES[@]}" "$R"/PLAN-*.md "$R"/NOTES-D-*-merge-*.md)
shopt -u nullglob
for f in "${FILE_ITEMS[@]}"; do
  base="${f#"$R"/}"
  if [ -e "$R/$base" ]; then
    do_run rsync -a "$R/$base" "$SRC_DEST/$base"
  else
    say "WARN skip (missing file): $R/$base"
  fi
done

# ---------- 步骤 3：_kb 整树 ----------
say "== step3 _kb tree -> $KB_DEST"
do_run rsync -a --delete --exclude '_progress/' "$KB_SRC/" "$KB_DEST/"

# ---------- 步骤 4：路径前缀改写（只动镜像副本） ----------
say "== step4 rewrite prefix in mirror: ${PREFIX_OLD} -> ../"
if [ "$DRY" = 1 ]; then
  printf '[dry-run] sed -i s|<prefix>|../|g on %s/units.tsv + %s/digest/*.md\n' \
    "$KB_DEST" "$KB_DEST"
else
  sed -i "s|$PREFIX_OLD|../|g" "$KB_DEST/units.tsv"
  for f in "$KB_DEST"/digest/*.md; do
    if [ -f "$f" ]; then
      sed -i "s|$PREFIX_OLD|../|g" "$f"
    fi
  done
fi

# ---------- 步骤 5：脱敏（只动镜像副本，按替换表字面替换） ----------
say "== step5 redact by table under $SRC_DEST and $KB_DEST"
if [ "$DRY" = 1 ]; then
  if [ -f "$REDACT_TABLE" ]; then
    N_PAIRS="$(grep -cv -e '^[[:space:]]*#' -e '^[[:space:]]*$' "$REDACT_TABLE" || true)"
    printf '[dry-run] apply %s literal pair(s) from %s to *.md *.tsv *.py *.sh *.cjs *.txt *.json (grep -Il text files)\n' \
      "$N_PAIRS" "$REDACT_TABLE"
  else
    printf '[dry-run] WARN no redact table %s (would skip)\n' "$REDACT_TABLE"
  fi
else
  if [ ! -f "$REDACT_TABLE" ]; then
    say "WARN no redact table: $REDACT_TABLE (skip step5)"
  else
    while IFS= read -r -d '' f; do
      if grep -Il '' "$f" >/dev/null 2>&1; then
        "$PY" -c "$PY_REDACT" "$REDACT_TABLE" "$f"
      fi
    done < <(find "$SRC_DEST" "$KB_DEST" -type f \( -name '*.md' -o -name '*.tsv' \
      -o -name '*.py' -o -name '*.sh' -o -name '*.cjs' -o -name '*.txt' \
      -o -name '*.json' \) -print0)
  fi
fi

# ---------- 步骤 5b：组目录一方文档同表脱敏（绝不碰 deepwiki/ 与 repo-docs/ 子树） ----------
if [ "$NO_GROUP_DOCS" = 1 ]; then
  say "== step5b group-docs redact SKIPPED (--no-group-docs)"
else
  say "== step5b redact group-side docs under $G (README/UNDERSTAND/onboarding/explain)"
  shopt -s nullglob
  GROUP_DOCS=("$G/README.md" "$G/UNDERSTAND.md"
    "$G"/*/README.md "$G"/*/onboarding/*.md "$G"/*/explain/*.md)
  shopt -u nullglob
  N_GROUP_DOCS=0
  for f in "${GROUP_DOCS[@]}"; do
    [ -f "$f" ] || continue
    case "$f" in
      */deepwiki/*|*/repo-docs/*) continue ;;   # 双保险：glob 深度本就够不到，再显式排除
    esac
    N_GROUP_DOCS=$((N_GROUP_DOCS + 1))
    if [ "$DRY" != 1 ]; then
      if grep -Il '' "$f" >/dev/null 2>&1; then
        "$PY" -c "$PY_REDACT" "$REDACT_TABLE" "$f"
      fi
    fi
  done
  if [ "$DRY" = 1 ]; then
    printf '[dry-run] step5b would redact %s group doc file(s) by %s\n' \
      "$N_GROUP_DOCS" "$REDACT_TABLE"
  else
    say "step5b redacted $N_GROUP_DOCS group doc file(s)"
  fi
fi

# ---------- 步骤 6：镜像内复算与校验 ----------
say "== step6 kb_tool index + check inside mirror"
if [ "$DRY" = 1 ]; then
  printf '[dry-run] %s index --root %s --units %s --out %s\n' \
    "$KB_TOOL" "$SRC_DEST" "$KB_DEST/units.tsv" "$KB_DEST/INDEX.tsv"
  printf '[dry-run] %s check --root %s --units %s\n' \
    "$KB_TOOL" "$SRC_DEST" "$KB_DEST/units.tsv"
else
  "$PY" "$KB_TOOL" index --root "$SRC_DEST" --units "$KB_DEST/units.tsv" \
    --out "$KB_DEST/INDEX.tsv"
  CHECK_OUT="$("$PY" "$KB_TOOL" check --root "$SRC_DEST" \
    --units "$KB_DEST/units.tsv")" || true
  CHECK_LAST="$(printf '%s\n' "$CHECK_OUT" | tail -n 1)"
  case "$CHECK_LAST" in
    "CHECK result=PASS FAIL=0"*)
      say "$CHECK_LAST"
      ;;
    *)
      printf '%s\n' "$CHECK_OUT"
      say "MIRROR aborted: check last line is not CHECK result=PASS FAIL=0"
      exit 1
      ;;
  esac
fi

# ---------- 步骤 7：末行汇总 ----------
if [ "$DRY" = 1 ]; then
  say "MIRROR dry-run check=SKIPPED"
else
  SRC_FILES="$(find "$SRC_DEST" -type f | wc -l)"
  SRC_BYTES="$(find "$SRC_DEST" -type f -printf '%s\n' | awk '{s+=$1} END{print s+0}')"
  DIGESTS="$(find "$KB_DEST/digest" -maxdepth 1 -type f -name '*.md' | wc -l)"
  say "MIRROR src_files=$SRC_FILES src_bytes=$SRC_BYTES digests=$DIGESTS check=PASS"
fi
