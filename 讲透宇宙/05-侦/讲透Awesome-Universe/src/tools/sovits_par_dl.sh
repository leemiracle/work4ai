#!/bin/bash
# 本机并行下载 GPT-SoVITS v2 必需模型（hf-mirror→huggingface 走 clash，4 流并行+断点续传+重试）
D=/tmp/sovits-dl
B=https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main
mkdir -p $D/gsv-v2final-pretrained $D/chinese-hubert-base $D/chinese-roberta-wwm-ext-large
dl() { # $1=相对路径 $2=重试上限
  local rel="$1" tries=${2:-200}
  [ -f "$D/$rel.ok" ] && return 0
  for i in $(seq 1 $tries); do
    curl -sL --speed-time 30 --speed-limit 30000 -C - -o "$D/$rel" "$B/$rel"
    if [ $? -eq 0 ]; then touch "$D/$rel.ok"; echo "DONE $rel $(stat -c%s "$D/$rel")"; return 0; fi
    sleep 2
  done
  echo "GIVEUP $rel"
}
dl gsv-v2final-pretrained/s2G2333k.pth &
dl gsv-v2final-pretrained/s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt &
dl chinese-hubert-base/pytorch_model.bin &
dl chinese-hubert-base/config.json &
wait
dl chinese-roberta-wwm-ext-large/pytorch_model.bin &
dl chinese-roberta-wwm-ext-large/config.json &
dl chinese-roberta-wwm-ext-large/tokenizer_config.json &
dl chinese-roberta-wwm-ext-large/vocab.txt &
dl chinese-roberta-wwm-ext-large/tokenizer.json &
wait
echo ALL_DONE $(date)
du -sh $D
