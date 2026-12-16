#!/bin/bash
# 《破铁》第一集组装：13 句 wav → Wav2Lip ×13 → concat → 字幕(实测时长自动轴)+BGM
set -e
A=/usr-data/data2/aiplus/awesome-universe/verify/16-assets
W=/usr-data/data2/aiplus/shortdrama/repos/Rudrabha/Wav2Lip
F=/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc
mkdir -p $A $A/temp && cd $A

# 1. Wav2Lip 逐句（已有 clip 跳过）
for i in $(seq -w 1 13); do
  [ -s clip$i.mp4 ] && { echo "skip clip$i"; continue; }
  ~/aiplus-venvs/wav2lip/bin/python $W/inference.py --checkpoint_path $W/checkpoints/wav2lip_gan.pth \
    --face /usr-data/data2/aiplus/awesome-universe/verify/8-assets/face.jpg \
    --audio line$i.wav --outfile clip$i.mp4 --static True --wav2lip_batch_size 8 2>&1 | tail -1
  echo "CLIP$i done $(stat -c%s clip$i.mp4)"
done

# 2. concat（保流直拼）
> list.txt; for i in $(seq -w 1 13); do echo "file '$A/clip$i.mp4'" >> list.txt; done
ffmpeg -y -f concat -safe 0 -i list.txt -c copy ep1_raw.mp4 2>/dev/null

# 3. 字幕轴：按各 wav 实测时长（python 生成 drawtext 链）
python3 - <<'PYEOF'
import subprocess, os
A = "/usr-data/data2/aiplus/awesome-universe/verify/16-assets"
subs = {
 1:"签字。肾源我已经谈好了，就差你这个名字。", 2:"她还在里面躺着。",
 3:"所以才更要快。不签，明天就等着给她收尸。", 4:"入赘五年连张工资卡都挣不到，也配戴军牌？",
 5:"北境三十万将士，恭迎统帅归位！", 6:"礼，先收着。现在去办一件事，查我妻子这五年的药单，一张都不能漏。",
 7:"是，统帅！", 8:"统帅，全查到了。五年药单，每张末尾都多一味药，不治病，专门让心脏停跳！",
 9:"签字开药的医生，今晚就在这栋楼里值班。", 10:"几楼？", 11:"七楼。",
 12:"三床心跳骤停！快叫医生！", 13:"站住！",
}
chains, t = [], 0.0
gap = 0.25
for i in range(1, 14):
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","csv=p=0",f"{A}/line{i:02d}.wav"]).strip())
    txt = subs[i].replace("'", "").replace(":", "").replace("?", "").replace("!", "")
    chains.append(f"drawtext=fontfile=/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc:text='{txt}':fontcolor=white:fontsize=30:borderw=2:bordercolor=black:x=(w-text_w)/2:y=h-110:enable='between(t,{t:.2f},{t+d-gap:.2f})'")
    t += d
print(f"TOTAL {t:.2f}s")
open(f"{A}/drawtext_chain.txt","w").write(",".join(chains))
PYEOF

# 4. BGM（紧张低频，按总长）
python3 - <<'PYEOF'
import subprocess, numpy as np, wave
A = "/usr-data/data2/aiplus/awesome-universe/verify/16-assets"
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{A}/ep1_raw.mp4"]).strip())
sr=44100; t=np.linspace(0,dur,int(sr*dur),False)
x=(0.32*np.sin(2*np.pi*65.4*t)+0.18*np.sin(2*np.pi*98.0*t)+0.08*np.sin(2*np.pi*130.8*t))
env=np.minimum(1,t/1.2)*np.minimum(1,(dur-t)/1.5)
w=wave.open(f"{A}/bgm.wav","w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*env*0.16*32767).astype(np.int16).tobytes()); w.close()
print("bgm", dur)
PYEOF

# 5. 合成终片
CHAIN=$(cat drawtext_chain.txt)
ffmpeg -y -i ep1_raw.mp4 -i bgm.wav \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:weights=1 0.3[a];[0:v]fade=t=in:st=0:d=0.5,fade=t=out:st=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ep1_raw.mp4 | cut -d. -f1 | awk '{print $1-0.8}'):d=0.8,${CHAIN:0:7000}[v]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset fast -c:a aac -movflags +faststart poTie_ep1_final.mp4 2>&1 | tail -1
ffprobe -v error -show_entries format=duration,size -of csv=p=0 poTie_ep1_final.mp4
echo "EP1_DONE"
