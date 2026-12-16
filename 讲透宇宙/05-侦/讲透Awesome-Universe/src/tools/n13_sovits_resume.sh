#!/bin/bash
# 节点13 GPT-SoVITS 续跑（死机恢复版）：跳过 pip（已 466 包/torch 2.14.1 OK），从模型 clone 起
set -x
LOG=/root/mxenv/sovits-resume.log
exec > "$LOG" 2>&1
date
cd /root/mxenv/GPT-SoVITS || exit 1
PIP=/root/mxenv/sovits-env/bin/pip
PY=/root/mxenv/sovits-env/bin/python
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple

# 0. torch 完整性（若缺则重装 requirements）
$PY -c "import torch" 2>/dev/null || { $PIP install -r requirements.txt || exit 1; }
$PIP install -q modelscope 2>/dev/null || true

# 1. 模型（modelscope 直连）
if [ ! -d /root/mxenv/models ]; then
  cd /root/mxenv && timeout 1500 git clone --depth 1 https://www.modelscope.cn/RVC-Boss/GPT-SoVITS.git models 2>&1 | tail -2
fi
du -sh /root/mxenv/models 2>/dev/null
ls /root/mxenv/models | head -15
# 就位到仓期望路径
mkdir -p /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models
for d in /root/mxenv/models/*/; do ln -sfn "$d" /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models/$(basename "$d"); done
ls /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models/ | head -8

# 2. 参考音频（模型仓 wav → fallback 合成音）
REF=$(find /root/mxenv/models -name '*.wav' 2>/dev/null | head -1)
if [ -z "$REF" ]; then
  $PY -c "
import numpy as np, wave
sr=32000; t=np.linspace(0,3,sr*3)
x=(0.5*np.sin(2*np.pi*220*t)+0.3*np.sin(2*np.pi*440*t)).astype(np.float32)
w=wave.open('/root/mxenv/ref.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()"
  REF=/root/mxenv/ref.wav
fi
echo "REF=$REF"

# 3. CPU 模式起 api_v2
cd /root/mxenv/GPT-SoVITS
export is_half=false
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/api.log 2>&1 &
API_PID=$!
echo "API_PID=$API_PID"
for i in $(seq 1 96); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -5 /root/mxenv/api.log

# 4. 合成
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d "{\"text\":\"数字镜像记忆体，弹药库验证成功。\",\"text_lang\":\"zh\",\"ref_audio_path\":\"$REF\",\"prompt_text\":\"\",\"prompt_lang\":\"zh\",\"streaming_mode\":false,\"media_type\":\"wav\"}" \
  -o /root/mxenv/tts_out.bin --max-time 900
echo "TTS_CURL_RC=$?"
ls -la /root/mxenv/tts_out.bin
file /root/mxenv/tts_out.bin
head -c 200 /root/mxenv/tts_out.bin | strings | head -3
if file /root/mxenv/tts_out.bin | grep -qiE 'wave|audio|riff'; then
  echo "VERIFY4_RESULT: PASS"
else
  echo "VERIFY4_RESULT: FAIL"; tail -10 /root/mxenv/api.log
fi
kill $API_PID 2>/dev/null
date
