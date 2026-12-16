#!/bin/bash
set -x
LOG=/root/mxenv/g2pw.log
exec > "$LOG" 2>&1
date
cd /root/mxenv/GPT-SoVITS
if [ ! -d GPT_SoVITS/text/G2PWModel ]; then
  timeout 2400 curl -sL --speed-time 60 --speed-limit 30000 -C - -o /root/mxenv/g2pw.zip "https://www.modelscope.cn/models/XXXXRT/GPT-SoVITS-Pretrained/resolve/master/G2PWModel.zip"
  echo "ZIP_RC=$? SIZE=$(stat -c%s /root/mxenv/g2pw.zip 2>/dev/null)"
  unzip -q -o /root/mxenv/g2pw.zip -d /root/mxenv/g2pw_tmp
  if [ -d /root/mxenv/g2pw_tmp/G2PWModel ]; then mv /root/mxenv/g2pw_tmp/G2PWModel GPT_SoVITS/text/; fi
fi
ls GPT_SoVITS/text/G2PWModel | head -6
# 重跑终验
cd /root/mxenv && rm -f go.log && bash n13_go.sh
