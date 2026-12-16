#!/bin/bash
# ep1 v2：景别层——13 clip 按分镜 shot_type 施加 crop 模拟特写/中景/全景+跟镜
set -e
A=/usr-data/data2/aiplus/awesome-universe/verify/16-assets
cd $A
mkdir -p shots

# 景别→(裁剪比例, 中心偏移y)   [0.5=中心]
declare -A ZOOM=( [01]=0.45 [02]=0.75 [03]=0.60 [04]=0.45 [05]=0.60 [06]=0.45 [07]=0.75 [08]=0.45 [09]=0.75 [10]=0.60 [11]=0.72 [12]=0.45 [13]=0.85 )
declare -A OFFY=( [01]=-0.06 [02]=0 [03]=0 [04]=0 [05]=0.05 [06]=0.06 [07]=0 [08]=0 [09]=0 [10]=0 [11]=0 [12]=0 [13]=0 )

for i in $(seq -w 1 13); do
  z=${ZOOM[$i]}; oy=${OFFY[$i]}
  W=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 clip$i.mp4)
  H=$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 clip$i.mp4)
  cw=$(python3 -c "print(int($W*$z))"); ch=$(python3 -c "print(int($H*$z))")
  x=$(python3 -c "print(($W-$cw)//2)"); y=$(python3 -c "print(max(0,min($H-$ch,int(($H-$ch)//2+$H*$oy))))")
  # 跟镜(13)附加轻微 zoom 呼吸；俯视(01)快切入场
  EXTRA=""
  [ "$i" = "13" ] && EXTRA=",zoompan=z='min(zoom+0.0008,1.06)':d=1:s=${W}x${H}:fps=25"
  ffmpeg -y -i clip$i.mp4 -vf "crop=$cw:$ch:$x:$y,scale=$W:$H$EXTRA" -c:v libx264 -preset fast -an shots/shot$i.mp4 2>/dev/null
  echo "shot$i z=$z ok"
done

# 用原 clip 音轨回填
> list2.txt; for i in $(seq -w 1 13); do
  ffmpeg -y -i shots/shot$i.mp4 -i clip$i.mp4 -map 0:v -map 1:a -c:v copy -c:a copy shots/final$i.mp4 2>/dev/null
  echo "file '$A/shots/final$i.mp4'" >> list2.txt
done
ffmpeg -y -f concat -safe 0 -i list2.txt -c copy ep1_shots_raw.mp4 2>/dev/null

# 字幕+BGM 重合成（复用轴与 bgm）
CHAIN=$(cat drawtext_chain.txt)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ep1_shots_raw.mp4 | cut -d. -f1)
ffmpeg -y -i ep1_shots_raw.mp4 -i bgm.wav \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:weights=1 0.3[a];[0:v]fade=t=in:st=0:d=0.5,fade=t=out:st=$((DUR-1)):d=1,${CHAIN:0:7000}[v]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset fast -c:a aac -movflags +faststart poTie_ep1_v2_shots.mp4 2>/dev/null
ffprobe -v error -show_entries format=duration,size -of csv=p=0 poTie_ep1_v2_shots.mp4
echo V2_DONE
