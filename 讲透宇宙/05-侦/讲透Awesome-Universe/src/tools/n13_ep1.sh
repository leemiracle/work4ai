#!/bin/bash
# n13：《破铁》第一集 13 句台词批量 TTS（4 音色）
set -x
LOG=/root/mxenv/ep1.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cd /root/mxenv/GPT-SoVITS

# 新增 2 ref：来使（低沉男声）/护士（清亮女声）；岳母/江辰 ref 已在
$PY -c "
import numpy as np, wave
def mk(path, f0, tilt, trem):
    sr=32000; t=np.linspace(0,3,sr*3)
    x=(0.6*np.sin(2*np.pi*f0*t)+tilt*0.3*np.sin(2*np.pi*f0*2*t)+0.1*np.sin(2*np.pi*70.0*t)).astype(np.float32)
    x*=(0.75+0.25*np.sin(2*np.pi*trem*t))
    w=wave.open(path,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()
mk('/root/mxenv/ref_laishi.wav', 95, 0.8, 1.2)
mk('/root/mxenv/ref_hushi.wav', 345, 0.45, 6.5)
print('refs ok')"

pkill -f "api_v2" ; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/apiEP.log 2>&1 &
for i in $(seq 1 60); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  [ "$code" != "000" ] && { echo "API_UP"; break; }
done

mkdir -p /root/mxenv/ep1
tts() { # $1=ref $2=text $3=out
  [ -s "$3" ] && head -c 4 "$3" | grep -q RIFF && { echo "SKIP $3"; return; }
  for t in 1 2 3 4 5; do
    curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
      -d "{\"text\":\"$2\",\"text_lang\":\"zh\",\"ref_audio_path\":\"$1\",\"prompt_text\":\"啊\",\"prompt_lang\":\"zh\",\"streaming_mode\":false,\"media_type\":\"wav\",\"speed_factor\":1.1}" \
      -o "$3" --max-time 600
    if [ -s "$3" ] && head -c 4 "$3" | grep -q RIFF; then echo "OK $3 $(stat -c%s "$3")"; return; fi
    echo "RETRY$t $3"; sleep 10
  done
  echo "FAIL $3"
}
Y=/root/mxenv/ref_yuemu.wav; J=/root/mxenv/ref_jiangchen.wav; L=/root/mxenv/ref_laishi.wav; H=/root/mxenv/ref_hushi.wav
# 01-03 已有（multi/）跳过；04 起新造
tts $Y "入赘五年连张工资卡都挣不到，也配戴军牌？" /root/mxenv/ep1/line04.wav
tts $L "北境三十万将士，恭迎统帅归位！" /root/mxenv/ep1/line05.wav
tts $J "礼，先收着。现在去办一件事，查我妻子这五年的药单，一张都不能漏。" /root/mxenv/ep1/line06.wav
tts $L "是，统帅！" /root/mxenv/ep1/line07.wav
tts $L "统帅，全查到了。五年药单，每张末尾都多一味药，不治病，专门让心脏停跳！" /root/mxenv/ep1/line08.wav
tts $L "签字开药的医生，今晚就在这栋楼里值班。" /root/mxenv/ep1/line09.wav
tts $J "几楼？" /root/mxenv/ep1/line10.wav
tts $L "七楼。" /root/mxenv/ep1/line11.wav
tts $H "三床心跳骤停！快叫医生！" /root/mxenv/ep1/line12.wav
tts $J "站住！" /root/mxenv/ep1/line13.wav
pkill -f "api_v2"
ls -la /root/mxenv/ep1/ | awk '{print $5, $9}'
date
