#!/bin/bash
set -x
LOG=/root/mxenv/e2e.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cd /root/mxenv/GPT-SoVITS
pkill -f "api_v2" ; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/apiE2E.log 2>&1 &
for i in $(seq 1 60); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  [ "$code" != "000" ] && { echo "API_UP after $((i*5))s"; break; }
done
mkdir -p /root/mxenv/e2e
tts() { # $1=text $2=outfile
  curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
    -d "{\"text\":\"$1\",\"text_lang\":\"zh\",\"ref_audio_path\":\"/root/mxenv/ref.wav\",\"prompt_text\":\"啊\",\"prompt_lang\":\"zh\",\"streaming_mode\":false,\"media_type\":\"wav\",\"speed_factor\":1.1}" \
    -o "$2" --max-time 600
  echo "$2 → $(stat -c%s "$2" 2>/dev/null) B $(head -c 4 "$2" | grep -c RIFF)"
}
tts "签字。肾源我已经谈好了，就差你这个名字。" /root/mxenv/e2e/line1.wav
tts "她还在里面躺着。" /root/mxenv/e2e/line2.wav
tts "所以才更要快。不签，明天就等着给她收尸。" /root/mxenv/e2e/line3.wav
pkill -f "api_v2"
date
