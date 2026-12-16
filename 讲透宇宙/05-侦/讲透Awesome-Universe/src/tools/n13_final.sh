#!/bin/bash
set -x
LOG=/root/mxenv/final.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false
P=/root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models
rm -rf "$P"; mkdir -p "$P"
cp -r /root/mxenv/models_push/* "$P/"
ls "$P"; du -sh "$P"
cd /root/mxenv/GPT-SoVITS
pkill -f api_v2.py 2>/dev/null; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/apiF.log 2>&1 &
API_PID=$!
for i in $(seq 1 90); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -3 /root/mxenv/apiF.log
[ -f /root/mxenv/ref.wav ] || $PY -c "
import numpy as np, wave
sr=32000; t=np.linspace(0,3,sr*3)
x=(0.5*np.sin(2*np.pi*220*t)+0.3*np.sin(2*np.pi*440*t)).astype(np.float32)
w=wave.open('/root/mxenv/ref.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()"
S=$(date +%s)
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d '{"text":"数字镜像记忆体，弹药库验证成功。","text_lang":"zh","ref_audio_path":"/root/mxenv/ref.wav","prompt_text":"","prompt_lang":"zh","streaming_mode":false,"media_type":"wav"}' \
  -o /root/mxenv/tts_out.bin --max-time 1500
echo "TTS_CURL_RC=$? ELAPSED=$(( $(date +%s) - S ))s"
SZ=$(stat -c%s /root/mxenv/tts_out.bin 2>/dev/null || echo 0)
echo "TTS_SIZE=$SZ"
head -c 4 /root/mxenv/tts_out.bin | grep -q "RIFF" && echo "WAV_MAGIC_OK"
if [ "$SZ" -gt 50000 ] && head -c 4 /root/mxenv/tts_out.bin | grep -q "RIFF"; then
  echo "VERIFY4_RESULT: PASS"
else
  echo "VERIFY4_RESULT: FAIL"; tail -20 /root/mxenv/apiF.log
fi
date
