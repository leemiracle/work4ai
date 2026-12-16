#!/bin/bash
# 节点13 GPT-SoVITS 修复 v3：官方 ModelScope zip 直链（XXXXRT/GPT-SoVITS-Pretrained）
set -x
LOG=/root/mxenv/fix3.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export is_half=false
B=https://www.modelscope.cn/models/XXXXRT/GPT-SoVITS-Pretrained/resolve/master
cd /root/mxenv

# 1. 两个 zip（pretrained_models 必需 + G2PW 中文必需）
[ -f pm.zip ] || timeout 1800 curl -sL --retry 3 -o pm.zip "$B/pretrained_models.zip"
[ -f g2pw.zip ] || timeout 1200 curl -sL --retry 3 -o g2pw.zip "$B/G2PWModel.zip"
ls -la pm.zip g2pw.zip | awk '{print $5, $9}'

# 2. 就位
cd /root/mxenv/GPT-SoVITS
rm -rf GPT_SoVITS/pretrained_models && mkdir -p GPT_SoVITS/pretrained_models
unzip -q -o /root/mxenv/pm.zip -d /root/mxenv/pm_tmp
# zip 内可能是 pretrained_models/ 顶层或散文件——两种都兼容
if [ -d /root/mxenv/pm_tmp/pretrained_models ]; then cp -r /root/mxenv/pm_tmp/pretrained_models/. GPT_SoVITS/pretrained_models/; else cp -r /root/mxenv/pm_tmp/. GPT_SoVITS/pretrained_models/; fi
unzip -q -o /root/mxenv/g2pw.zip -d /root/mxenv/g2pw_tmp
if [ -d /root/mxenv/g2pw_tmp/G2PWModel ]; then cp -r /root/mxenv/g2pw_tmp/G2PWModel GPT_SoVITS/text/; else mv /root/mxenv/g2pw_tmp GPT_SoVITS/text/G2PWModel; fi
ls GPT_SoVITS/pretrained_models/ | head -8
du -sh GPT_SoVITS/pretrained_models GPT_SoVITS/text/G2PWModel 2>/dev/null

# 3. 起 API
pkill -f api_v2.py 2>/dev/null; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/api3.log 2>&1 &
API_PID=$!
for i in $(seq 1 90); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -4 /root/mxenv/api3.log

# 4. 合成
[ -f /root/mxenv/ref.wav ] || $PY -c "
import numpy as np, wave
sr=32000; t=np.linspace(0,3,sr*3)
x=(0.5*np.sin(2*np.pi*220*t)+0.3*np.sin(2*np.pi*440*t)).astype(np.float32)
w=wave.open('/root/mxenv/ref.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()"
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d '{"text":"数字镜像记忆体，弹药库验证成功。","text_lang":"zh","ref_audio_path":"/root/mxenv/ref.wav","prompt_text":"","prompt_lang":"zh","streaming_mode":false,"media_type":"wav"}' \
  -o /root/mxenv/tts_out.bin --max-time 900
echo "TTS_CURL_RC=$?"
file /root/mxenv/tts_out.bin; ls -la /root/mxenv/tts_out.bin | awk '{print $5}'
if file /root/mxenv/tts_out.bin | grep -qiE 'wave|audio|riff|mpeg'; then
  echo "VERIFY4_RESULT: PASS"
else
  echo "VERIFY4_RESULT: FAIL"; tail -15 /root/mxenv/api3.log
fi
kill $API_PID 2>/dev/null
date
