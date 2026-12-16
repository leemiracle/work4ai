#!/bin/bash
# 10 并发派发器（bash worker.sh < slug；noexec 挂载用解释器派发）
B=/usr/usershare  # placeholder guard, real path below
B=~/aiplus/awesome-universe/ai-10k/deepwiki-batch
echo "$(date +%H:%M:%S) driver start: $(wc -l < $B/worklist.tsv) slugs" >> "$B/driver.log"
xargs -P 10 -n1 bash "$B/dw_worker.sh" < "$B/worklist.tsv"
echo "$(date +%H:%M:%S) driver done" >> "$B/driver.log"
