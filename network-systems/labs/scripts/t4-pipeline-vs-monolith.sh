#!/usr/bin/env bash
# E4.1 脚本化：管道组合 vs C 单体——代码量/耗时/可调试性三维对照。
# 用法：bash t4-pipeline-vs-monolith.sh [行数]   （默认 100000）
# 纪律：本机(WSL2)结论止于行为观察级——耗时只看数量级，不作生产性能结论。
set -euo pipefail

N="${1:-100000}"
WORK=/tmp/t4-pipeline
mkdir -p "$WORK"
cd "$WORK"

# ---------- 1. 生成合成日志（固定种子，可复现；IP 服从 Zipf 型分布） ----------
awk -v n="$N" 'BEGIN{
  srand(42);
  split("10.0.0.1 10.0.0.2 10.0.0.3 192.168.1.4 172.16.0.5 10.0.0.6 10.0.0.7 10.0.0.8 10.0.0.9 10.0.0.10 10.0.0.11 10.0.0.12", ip, " ");
  for(i=0;i<n;i++){
    r=rand();
    if(r<0.30) k=1; else if(r<0.50) k=2; else if(r<0.60) k=3; else if(r<0.68) k=4;
    else if(r<0.74) k=5; else if(r<0.79) k=6; else if(r<0.83) k=7;
    else if(r<0.87) k=8; else if(r<0.91) k=9; else if(r<0.95) k=10;
    else if(r<0.98) k=11; else k=12;
    printf "%s - - [23/Sep/2026:10:00:00] \"GET /item/%d HTTP/1.1\" 200 %d\n", ip[k], (i%97)+1, 100+(i%900);
  }
}' > access.log
echo "=== 日志生成: $(wc -l < access.log) 行, 唯一 IP 数: $(grep -oE '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | sort -u | wc -l) ==="

# ---------- 2. C 单体版（现场生成并编译） ----------
cat > monolith.c <<'EOF'
/* monolith.c — Top-10 客户端 IP 统计的单体实现：解析+哈希计数+排序+截断全在手 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define HASHSZ 4096
typedef struct ent { char ip[16]; long cnt; struct ent *next; } ent;
static ent *tab[HASHSZ];

static unsigned hash(const char *s){ unsigned h=2166136261u; while(*s) h=(h^(unsigned char)*s++)*16777619u; return h%HASHSZ; }

static void add(const char *ip){
  unsigned h=hash(ip); ent *p=tab[h];
  for(;p;p=p->next) if(!strcmp(p->ip,ip)){ p->cnt++; return; }
  p=malloc(sizeof(ent)); strncpy(p->ip,ip,15); p->ip[15]='\0'; p->cnt=1;
  p->next=tab[h]; tab[h]=p;
}

static int cmp(const void *a,const void *b){
  const ent *x=*(ent* const*)a,*y=*(ent* const*)b;
  if(y->cnt!=x->cnt) return (y->cnt>x->cnt)?1:-1;
  return strcmp(x->ip,y->ip);
}

int main(int argc,char **argv){
  if(argc<2){ fprintf(stderr,"usage: %s FILE\n",argv[0]); return 2; }   /* 补救原则：失败大声 */
  FILE *f=fopen(argv[1],"r"); if(!f){ perror(argv[1]); return 1; }
  char line[512];
  while(fgets(line,sizeof line,f)){
    char *sp=strchr(line,' '); if(!sp) continue;                        /* 解析：首字段到空格 */
    *sp='\0'; if(strchr(line,'.')) add(line);                           /* 粗验形似 IP 才计数 */
  }
  fclose(f);
  size_t n=0; for(unsigned i=0;i<HASHSZ;i++) for(ent *p=tab[i];p;p=p->next) n++;
  ent **all=malloc(n*sizeof(ent*)); size_t k=0;
  for(unsigned i=0;i<HASHSZ;i++) for(ent *p=tab[i];p;p=p->next) all[k++]=p;
  qsort(all,n,sizeof(ent*),cmp);
  for(size_t i=0;i<n && i<10;i++) printf("%7ld %s\n",all[i]->cnt,all[i]->ip);
  free(all); for(unsigned i=0;i<HASHSZ;i++){ ent *p=tab[i]; while(p){ ent *q=p->next; free(p); p=q; } }
  return 0;
}
EOF
gcc -O2 -o monolith monolith.c

# ---------- 3. 对拍 + 三维对照 ----------
PIPE_CMD="grep -oE '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | LC_ALL=C sort | LC_ALL=C uniq -c | LC_ALL=C sort -rn | head -10"

eval "$PIPE_CMD" | awk '{printf "%7d %s\n",$1,$2}' > top.pipe.txt
./monolith access.log > top.c.txt
if diff -q top.pipe.txt top.c.txt >/dev/null; then echo "=== 对拍: 两版 Top-10 一致 ==="; else echo "!!! 对拍不一致，先查解析"; diff top.pipe.txt top.c.txt | head; exit 1; fi
echo "--- Top-10 预览（两版相同）---"; head -3 top.pipe.txt

t_pipe=0; t_c=0
for i in 1 2 3; do
  t0=$(date +%s%N); eval "$PIPE_CMD" >/dev/null; t1=$(date +%s%N)
  t0c=$(date +%s%N); ./monolith access.log >/dev/null; t1c=$(date +%s%N)
  t_pipe=$(( (t_pipe + (t1-t0)/1000000) ))
  t_c=$((   (t_c   + (t1c-t0c)/1000000) ))
done

echo
echo "================= 三维对照（3 轮合计 ms） ================="
printf "%-14s %-10s %s\n" "维度" "管道五件套" "C 单体"
printf "%-14s %-10s %s\n" "代码量"      "1 行"                       "$(wc -l < monolith.c) 行"
printf "%-14s %-10s %s\n" "耗时(3轮)"   "${t_pipe} ms"               "${t_c} ms"
printf "%-14s %-10s %s\n" "中间产物观察" "逐级可截流(head -3)"        "无（需改码/上 gdb）"
echo "=========================================================="

# ---------- 4. 可调试性演示：管道逐级截流 ----------
echo "--- 逐级截流：第 1 级 grep 后 ---"
grep -oE '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | head -3
echo "--- 第 3 级 uniq -c 后 ---"
grep -oE '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | LC_ALL=C sort | LC_ALL=C uniq -c | head -3
echo "（C 单体要看到这些中间形态，只能加 printf 或上 gdb）"
echo "=== 完成。工件在 $WORK ==="
