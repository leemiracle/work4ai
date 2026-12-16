#!/bin/bash
# 节点13 GPT-SoVITS CPU 全链验证（awesome-universe verify/4）
set -x
LOG=/root/mxenv/sovits-verify.log
exec > "$LOG" 2>&1
date
cd /root/mxenv/GPT-SoVITS || exit 1

# 1. venv + 依赖（torch CPU 自动从清华源来）
if [ ! -d /root/mxenv/sovits-env ]; then
  /root/miniconda3/bin/python -m venv /root/mxenv/sovits-env || exit 1
fi
PIP=/root/mxenv/sovits-env/bin/pip
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
$PIP install -q -r requirements.txt || $PIP install -r requirements.txt || exit 1
$PIP install -q modelscope || exit 1
echo "ENV_OK $($PIP show torch 2>/dev/null | grep -i version)"

# 2. 模型（modelscope 直连）
if [ ! -d /root/mxenv/models ]; then
  cd /root/mxenv && git clone --depth 1 https://www.modelscope.cn/RVC-Boss/GPT-SoVITS.git models 2>&1 | tail -2
fi
ls /root/mxenv/models | head -20
# 模型就位到仓期望路径（configs/tts_infer.yaml 引用 GPT_SoVITS/pretrained_models/...）
mkdir -p /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models
for d in /root/mxenv/models/*/; do
  ln -sfn "$d" /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models/$(basename "$d")
done
ls /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models/ | head

# 3. 参考音频：模型仓 find wav，fallback 合成 3s 音
REF=$(find /root/mxenv/models -name '*.wav' | head -1)
if [ -z "$REF" ]; then
  $PIP install -q numpy || true
  /root/mxenv/sovits-env/bin/python -c "
import numpy as np, wave
sr=32000; t=np.linspace(0,3,sr*3)
x=(0.5*np.sin(2*np.pi*220*t)+0.3*np.sin(2*np.pi*440*t)).astype(np.float32)
w=wave.open('/root/mxenv/ref.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767*0.3).astype(np.int16).tobytes()); w.close()"
  REF=/root/mxenv/ref.wav
fi
echo "REF=$REF"

# 4. CPU 模式起 api_v2
cd /root/mxenv/GPT-SoVITS
export is_half=false
nohup /root/mxenv/sovits-env/bin/python api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/api.log 2>&1 &
API_PID=$!
echo "API_PID=$API_PID"

# 等 server 就绪（最多 8min）
for i in $(seq 1 96); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done

# 5. 合成一句话
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d "{\"text\":\"数字镜像记忆体，弹药库验证成功。\",\"text_lang\":\"zh\",\"ref_audio_path\":\"$REF\",\"prompt_text\":\"\",\"prompt_lang\":\"zh\",\"streaming_mode\":false}" \
  -o /root/mxenv/tts_out.json --max-time 600
echo "TTS_CURL_RC=$?"
ls -la /root/mxenv/tts_out.json; head -c 200 /root/mxenv/tts_out.json
# 非流式返回 wav 二进制
file /root/mxenv/tts_out.json
if file /root/mxenv/tts_out.json | grep -qi 'wave\|audio'; then
  cp /root/mxenv/tts_out.json /root/mxenv/verify4_output.wav
  echo "VERIFY4_RESULT: PASS (wav produced)"
else
  echo "VERIFY4_RESULT: FAIL"
fi
kill $API_PID 2>/dev/null
date
