#!/bin/bash
# 节点13 GPT-SoVITS 修复 v5：纯 curl 逐文件下载（防 stall：--speed-time 30s 强杀+断点续传+无限重试）
set -x
LOG=/root/mxenv/fix5.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false
B=https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main
PM=/root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models
mkdir -p "$PM/gsv-v2final-pretrained" "$PM/chinese-hubert-base" "$PM/chinese-roberta-wwm-ext-large"

FILES=(
  "gsv-v2final-pretrained/s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt"
  "gsv-v2final-pretrained/s2G2333k.pth"
  "chinese-hubert-base/pytorch_model.bin"
  "chinese-hubert-base/config.json"
  "chinese-roberta-wwm-ext-large/pytorch_model.bin"
  "chinese-roberta-wwm-ext-large/config.json"
  "chinese-roberta-wwm-ext-large/tokenizer_config.json"
  "chinese-roberta-wwm-ext-large/vocab.txt"
  "chinese-roberta-wwm-ext-large/tokenizer.json"
)
cd /root/mxenv/GPT-SoVITS
for f in "${FILES[@]}"; do
  dst="$PM/$f"
  [ -f "$dst.done" ] && { echo "SKIP $f"; continue; }
  for try in 1 2 3 4 5 6 7 8; do
    curl -sL --retry 2 --speed-time 30 --speed-limit 20000 -C - -o "$dst" "$B/$f"
    rc=$?
    if [ $rc -eq 0 ]; then touch "$dst.done"; echo "OK($try) $f $(stat -c%s "$dst")"; break; fi
    echo "RETRY($try rc=$rc) $f"
    sleep 3
  done
done
echo "== 全部尺寸 =="
find "$PM" -type f -exec stat -c "%s %n" {} \;

# 起 API
pkill -f api_v2.py 2>/dev/null; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/api5.log 2>&1 &
API_PID=$!
for i in $(seq 1 90); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -4 /root/mxenv/api5.log

# 合成
[ -f /root/mxenv/ref.wav ] || $PY -c "
import numpy as np, wave
sr=32000; t=np.linspace(0,3,sr*3)
x=(0.5*np.sin(2*np.pi*220*t)+0.3*np.sin(2*np.pi*440*t)).astype(np.float32)
w=wave.open('/root/mxenv/ref.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()"
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d '{"text":"数字镜像记忆体，弹药库验证成功。","text_lang":"zh","ref_audio_path":"/root/mxenv/ref.wav","prompt_text":"","prompt_lang":"zh","streaming_mode":false,"media_type":"wav"}' \
  -o /root/mxenv/tts_out.bin --max-time 1200
echo "TTS_CURL_RC=$?"
SZ=$(stat -c%s /root/mxenv/tts_out.bin 2>/dev/null || echo 0)
echo "TTS_SIZE=$SZ"
if [ "$SZ" -gt 50000 ] && head -c 4 /root/mxenv/tts_out.bin | grep -q "RIFF"; then
  echo "VERIFY4_RESULT: PASS"
else
  echo "VERIFY4_RESULT: FAIL"; tail -15 /root/mxenv/api5.log
fi
kill $API_PID 2>/dev/null
date
