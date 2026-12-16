#!/bin/bash
set -x
LOG=/root/mxenv/go.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false
cd /root/mxenv/GPT-SoVITS
pkill -f "api_v2[.]py" 2>/dev/null; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/apiG.log 2>&1 &
for i in $(seq 1 90); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -3 /root/mxenv/apiG.log
S=$(date +%s)
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d '{"text":"数字镜像记忆体，弹药库验证成功。","text_lang":"zh","ref_audio_path":"/root/mxenv/ref.wav","prompt_text":"","prompt_lang":"zh","streaming_mode":false,"media_type":"wav"}' \
  -o /root/mxenv/tts_out.bin --max-time 1500
echo "TTS_CURL_RC=$? ELAPSED=$(( $(date +%s) - S ))s"
SZ=$(stat -c%s /root/mxenv/tts_out.bin 2>/dev/null || echo 0)
echo "TTS_SIZE=$SZ"
if [ "$SZ" -gt 50000 ] && head -c 4 /root/mxenv/tts_out.bin | grep -q "RIFF"; then echo "VERIFY4_RESULT: PASS"; else echo "VERIFY4_RESULT: FAIL"; tail -15 /root/mxenv/apiG.log; fi
date
