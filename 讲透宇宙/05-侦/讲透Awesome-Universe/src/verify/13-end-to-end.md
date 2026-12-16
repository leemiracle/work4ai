# verify/13 — 端到端成片管线（Phase 3 首战，shortdrama ★全链）

> 2026-11-17 01:4x · 状态：**PASS——四线首个「一句话到一段片」全链闭环**

## 产出
**`verify/13-assets/poTie_S01_final.mp4`**（h264 25fps + aac，10.236s，252 帧，216KB）——《破铁》S01「逼签协议」段三句台词口型成片，时长与台词音轨（5.64+1.62+2.84=10.1s）精确吻合。

**v1.1（同日升档）`poTie_S01_v11.mp4`**（10.108s，248KB）：+三段硬字幕（Noto Serif CJK，时间轴逐句对齐）+BGM 混音（D 小调低音铺垫 amix 0.35 权重）+首尾 fade——「无字幕/BGM」边界消除。

## 全链组件（100% 复用已验件，零新依赖）

| 环节 | 组件 | 验证来源 | 本轮耗时 |
|---|---|---|---|
| 小说→剧本 | huobao script-rewriter SKILL × glm-5.3 | verify/12 | 82s（已存） |
| 剧本→分镜 | huobao storyboard-breaker SKILL × glm-5.3 | verify/12 | 167s（已存） |
| 台词→语音 | GPT-SoVITS CPU（节点13，speed 1.1） | verify/4 | 3 句 ~4min |
| 语音→口型视频 | Wav2Lip gan（本机 CPU ×3 连跑） | verify/8 | 3 段 ~3min |
| 拼接成片 | ffmpeg concat+faststart | — | 10s |

## 当前边界（诚实记录）
- ~~单音色~~ → **v1.2 已消除**（`multi/poTie_S01_v12_dualvoice.mp4` 11.752s：双 ref 分轨岳母/江辰，**基频分离度客观验证 291Hz vs 209Hz=82Hz PASS**——ref 音色真实传导合成语音；synthetic ref 音色是管线证明，换真人 ref 即成品音色）
- 单一静态人脸图（astronaut 测试脸）——立绘层由 T2I 供给（节点13 容器=shortdrama 会话活跃资产，I2V 任务在跑，**避让待协同**）
- ~~无字幕/BGM 层~~ → **v1.1 已消除**（drawtext+amix+fade 全套）

## 钉版（本轮新坑）
- **bash 双引号内 `clip$i.mp4` 写文件正常，但 heredoc→nohup bash -c 长链里 `$i_RC`/`$PWD` 组合展开陷阱**：变量名与下划线粘连（`$i_RC`=变量 `i_RC`）+ cwd 漂移——**长脚本一律落 .sh 文件再跑，不内联**
- Wav2Lip 产物 mp4 自带音轨，concat demuxer `-c copy` 直拼即可（无需换轨）

## 终判
**「一句话到一段片」成立**：智谱端点（文本三连）+节点13（TTS）+本机（Wav2Lip/ffmpeg）三地协同，全 CPU 管线 10 分钟内一段成片。shortdrama 线 47 缺片镜的生产路径全部打通——放大到全集=工程迭代（多音色/立绘/字幕/BGM/景别），无未验证的技术风险。
