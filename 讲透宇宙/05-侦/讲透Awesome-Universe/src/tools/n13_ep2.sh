#!/bin/bash
set -x
LOG=/root/mxenv/ep2.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cd /root/mxenv/GPT-SoVITS
pkill -f "api_v2" ; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/apiEP2.log 2>&1 &
for i in $(seq 1 60); do sleep 5; code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null); [ "$code" != "000" ] && { echo API_UP; break; }; done
mkdir -p /root/mxenv/ep2
tts() {
  for t in 1 2 3 4 5; do
    curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
      -d "{\"text\":\"$2\",\"text_lang\":\"zh\",\"ref_audio_path\":\"$1\",\"prompt_text\":\"啊\",\"prompt_lang\":\"zh\",\"streaming_mode\":false,\"media_type\":\"wav\",\"speed_factor\":1.05}" \
      -o "$3" --max-time 600
    if [ -s "$3" ] && head -c 4 "$3" | grep -q RIFF; then echo "OK $3"; return; fi
    sleep 10
  done; echo "FAIL $3"
}
J=/root/mxenv/ref_jiangchen.wav; L=/root/mxenv/ref_laishi.wav
tts $L "统帅。印，三天前从北境送出去了。" /root/mxenv/ep2/line1.wav
tts $L "我知道。因为有人替您签收了。" /root/mxenv/ep2/line2.wav
tts $L "今晚清库，三号库少了四十箱心脏类管制药。签发人，还是您。" /root/mxenv/ep2/line3.wav
tts $J "调单原件传过来。" /root/mxenv/ep2/line4.wav
tts $J "写这个时间的人，表比北京慢十三个小时。他落笔那会儿是早上八点四十七，北京时间晚上九点四十七，和入网记录一秒不差。" /root/mxenv/ep2/line5.wav
tts $J "别人的事。" /root/mxenv/ep2/line6.wav
pkill -f "api_v2"
date
