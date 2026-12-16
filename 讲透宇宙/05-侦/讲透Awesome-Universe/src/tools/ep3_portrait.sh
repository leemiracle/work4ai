#!/bin/bash
# ep3 立绘版：13 句×4 角色立绘 Wav2Lip→拼接→复用 ep1 字幕链+BGM
set -e
A1=/usr-data/data2/aiplus/awesome-universe/verify/16-assets
A3=/usr-data/data2/aiplus/awesome-universe/verify/18-assets
W=/usr-data/data2/aiplus/shortdrama/repos/Rudrabha/Wav2Lip
cd $A3
declare -A FACE=( [01]=yuemu [02]=jiangchen [03]=yuemu [04]=yuemu [05]=xuanlao [06]=jiangchen [07]=xuanlao [08]=xuanlao [09]=xuanlao [10]=jiangchen [11]=xuanlao [12]=wanwan [13]=jiangchen )
for i in $(seq -w 1 13); do
  [ -s clip$i.mp4 ] && continue
  ~/aiplus-venvs/wav2lip/bin/python $W/inference.py --checkpoint_path $W/checkpoints/wav2lip_gan.pth \
    --face $A3/char_${FACE[$i]}.png --audio $A1/line$i.wav --outfile clip$i.mp4 --static True --wav2lip_batch_size 8 2>&1 | tail -1
  echo "P$i ${FACE[$i]} $(stat -c%s clip$i.mp4 2>/dev/null || echo MISS)"
done
> list.txt; for i in $(seq -w 1 13); do echo "file '$A3/clip$i.mp4'" >> list.txt; done
ffmpeg -y -f concat -safe 0 -i list.txt -c copy ep3_raw.mp4 2>/dev/null
CHAIN=$(cat $A1/drawtext_chain.txt)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ep3_raw.mp4 | cut -d. -f1)
ffmpeg -y -i ep3_raw.mp4 -i $A1/bgm.wav \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:weights=1 0.3[a];[0:v]fade=t=in:st=0:d=0.5,fade=t=out:st=$((DUR-1)):d=1,${CHAIN:0:7000}[v]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset fast -c:a aac -movflags +faststart poTie_ep3_portrait.mp4 2>/dev/null
ffprobe -v error -show_entries format=duration,size -of csv=p=0 poTie_ep3_portrait.mp4
echo EP3_DONE
