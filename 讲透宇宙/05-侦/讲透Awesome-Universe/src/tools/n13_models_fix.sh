#!/bin/bash
# 节点13 模型修复+验证收尾（modelscope SDK 精准下载）
set -x
LOG=/root/mxenv/models-fix.log
exec > "$LOG" 2>&1
date
PY=/root/mxenv/sovits-env/bin/python
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
export is_half=false

# 1. 清垃圾 symlink 与空 models
cd /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models 2>/dev/null && ls -la
find /root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models -maxdepth 1 -type l -delete
rm -rf /root/mxenv/models /root/mxenv/modelscope_dl

# 2. SDK 精准下载（yaml 引用三件）
$PY - <<'PYEOF'
from modelscope import snapshot_download
p = snapshot_download('RVC-Boss/GPT-SoVITS', cache_dir='/root/mxenv/modelscope_dl',
    allow_patterns=['*chinese-hubert-base*', '*chinese-roberta-wwm-ext-large*', '*gsv-v2final-pretrained/*'])
print('DL_PATH:', p)
PYEOF
echo "DL_RC=$?"
find /root/mxenv/modelscope_dl -maxdepth 4 -name '*.ckpt' -o -name '*.pth' -o -name '*.pt' 2>/dev/null | head -8

# 3. 就位（真目录优先，copy 不 symlink 以防相对路径问题）
PM=/root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models
mkdir -p "$PM"
for name in chinese-hubert-base chinese-roberta-wwm-ext-large gsv-v2final-pretrained; do
  src=$(find /root/mxenv/modelscope_dl -maxdepth 5 -type d -name "$name" | head -1)
  [ -n "$src" ] && rm -rf "$PM/$name" && cp -r "$src" "$PM/$name" && echo "PLACED: $name"
done
ls -la "$PM"; du -sh "$PM"

# 4. 起 API（v2 默认 yaml=中文底模路径应齐）
cd /root/mxenv/GPT-SoVITS
pkill -f api_v2.py 2>/dev/null; sleep 1
nohup $PY api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml > /root/mxenv/api2.log 2>&1 &
API_PID=$!
for i in $(seq 1 90); do
  sleep 5
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9880/ 2>/dev/null)
  if [ "$code" != "000" ]; then echo "API_UP http=$code after $((i*5))s"; break; fi
done
tail -4 /root/mxenv/api2.log

# 5. 合成（ref=合成音，管线验证口径）
curl -s -X POST http://127.0.0.1:9880/tts -H 'Content-Type: application/json' \
  -d '{"text":"数字镜像记忆体，弹药库验证成功。","text_lang":"zh","ref_audio_path":"/root/mxenv/ref.wav","prompt_text":"","prompt_lang":"zh","streaming_mode":false,"media_type":"wav"}' \
  -o /root/mxenv/tts_out.bin --max-time 900
echo "TTS_CURL_RC=$?"
file /root/mxenv/tts_out.bin; ls -la /root/mxenv/tts_out.bin
if file /root/mxenv/tts_out.bin | grep -qiE 'wave|audio|riff|mpeg'; then
  echo "VERIFY4_RESULT: PASS"
else
  echo "VERIFY4_RESULT: FAIL"; tail -12 /root/mxenv/api2.log
fi
kill $API_PID 2>/dev/null
date
