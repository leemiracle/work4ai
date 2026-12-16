#!/bin/bash
set -x
LOG=/root/mxenv/multi.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cd /root/mxenv/GPT-SoVITS

# 双音色 ref：yuemu=高频尖锐女声 / jiangchen=低频沉稳
$PY -c "
import numpy as np, wave
def mk(path, f0, tilt, trem):
    sr=32000; t=np.linspace(0,3,sr*3)
    x=(0.6*np.sin(2*np.pi*f0*t)+tilt*0.3*np.sin(2*np.pi*f0*2*t)+0.1*np.sin(2*np.pi*75.0*t)).astype(np.float32)
    x*= (0.75+0.25*np.sin(2*np.pi*trem*t))
    w=wave.open(path,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()
mk('/root/mxenv/ref_yuemu.wav', 320, 0.55, 5.5)   # 岳母：高频+快颤
mk('/root/mxenv/ref_jiangchen.wav', 105, 0.75, 2.0) # 江辰：低频+慢颤
print('refs ok')"

pkill -f "api_v2" ; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/apiM.log 2>&1 &
for i in $(seq 1 60); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  [ "$code" != "000" ] && { echo "API_UP"; break; }
done
mkdir -p /root/mxenv/e2e2
tts() {
  curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
    -d "{\"text\":\"$2\",\"text_lang\":\"zh\",\"ref_audio_path\":\"$1\",\"prompt_text\":\"啊\",\"prompt_lang\":\"zh\",\"streaming_mode\":false,\"media_type\":\"wav\",\"speed_factor\":1.1}" \
    -o "$3" --max-time 600
  echo "$3 $(stat -c%s "$3" 2>/dev/null)B RIFF=$(head -c 4 "$3" | grep -c RIFF)"
}
tts /root/mxenv/ref_yuemu.wav "签字。肾源我已经谈好了，就差你这个名字。" /root/mxenv/e2e2/line1.wav
tts /root/mxenv/ref_jiangchen.wav "她还在里面躺着。" /root/mxenv/e2e2/line2.wav
tts /root/mxenv/ref_yuemu.wav "所以才更要快。不签，明天就等着给她收尸。" /root/mxenv/e2e2/line3.wav
pkill -f "api_v2"
date
