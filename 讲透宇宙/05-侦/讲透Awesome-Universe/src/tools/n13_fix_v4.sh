#!/bin/bash
# 节点13 GPT-SoVITS 修复 v4：hf-mirror（n13 直连已验通）+ huggingface_hub 精准下载
set -x
LOG=/root/mxenv/fix4.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
PIP=/root/mxenv/sovits-env/bin/pip
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
export is_half=false
export HF_ENDPOINT=https://hf-mirror.com
cd /root/mxenv/GPT-SoVITS

# 1. hf_hub 精准下载（v2 底模 2 件 + hubert + roberta 及 configs）
$PIP install -q -U huggingface_hub 2>&1 | tail -1
$PY - <<'PYEOF'
import os
from huggingface_hub import snapshot_download
p = snapshot_download(
    repo_id="lj1995/GPT-SoVITS",
    allow_patterns=[
        "gsv-v2final-pretrained/*",
        "chinese-hubert-base/*.json", "chinese-hubert-base/*.bin",
        "chinese-roberta-wwm-ext-large/*.json", "chinese-roberta-wwm-ext-large/*.bin",
        "chinese-roberta-wwm-ext-large/*.txt", "chinese-roberta-wwm-ext-large/*.model",
    ],
    local_dir="/root/mxenv/hf_dl",
    max_workers=4)
print("DL_PATH:", p)
PYEOF
echo "DL_RC=$?"
find /root/mxenv/hf_dl -type f -size +10M -exec ls -la {} \; | awk '{print $5, $9}' | head -8

# 2. 就位
PM=$PWD/GPT_SoVITS/pretrained_models
mkdir -p "$PM"
cp -r /root/mxenv/hf_dl/gsv-v2final-pretrained "$PM/" 2>/dev/null
cp -r /root/mxenv/hf_dl/chinese-hubert-base "$PM/"
cp -r /root/mxenv/hf_dl/chinese-roberta-wwm-ext-large "$PM/"
ls "$PM/gsv-v2final-pretrained" 2>/dev/null
du -sh "$PM"

# 3. 起 API
pkill -f api_v2.py 2>/dev/null; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/api4.log 2>&1 &
API_PID=$!
for i in $(seq 1 90); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -4 /root/mxenv/api4.log

# 4. 合成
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
  echo "VERIFY4_RESULT: FAIL"; tail -15 /root/mxenv/api4.log
fi
kill $API_PID 2>/dev/null
date
