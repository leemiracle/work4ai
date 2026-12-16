---
unit: verify-13-end-to-end
title: 验证 13：端到端成片管线（shortdrama 首战）
type: record
source: verify/13-end-to-end.md
level: 工程
topics: [验证记录, shortdrama 线, 破铁, 端到端成片, 一句话到一段片, 全链组件表, GPT-SoVITS, Wav2Lip, 双 ref 分轨, 基频分离度, ffmpeg concat, bash 变量展开陷阱, 三地协同]
related: [verify-12-h2-huobao-text-pipeline, verify-04-gpt-sovits-cpu, verify-08-wav2lip, verify-16-episode1, verify-18-portrait-ep3, verify-03-torch-maca, card-shortdrama]
---
# 验证 13：已验组件零新依赖串成「文本→TTS→口型→拼接」，10 分钟出一段 10 秒成片，判 PASS——四线首个全链闭环（30 行）
2026-11-17 01:4x 的 Phase 3 首战（L1、L3）：《破铁》S01「逼签协议」段三句台词做成口型成片，同日升档出带字幕与 BGM 的 v1.1，另有双音色的 v1.2（L6-8、L21）。对 agent 的用处：一是全链组件表——每环用什么、验证来源是哪份、本轮耗时多少（L12-18）；二是「边界逐条消除」的记法与一条 bash 长链内联的坑（L20-23、L26）。

## 根本价值
回答「前面分开验过的件，串起来能不能出片」（L3、L30）。独特之处是 100% 复用已验件、零新依赖（L10），且三地协同（智谱端点做文本、节点13 做 TTS、本机做 Wav2Lip 与 ffmpeg）全程 CPU（L30）。

## 关键结论
- 状态：PASS——四线首个「一句话到一段片」全链闭环（L3）。
- 产出：`verify/13-assets/poTie_S01_final.mp4`（h264 25fps + aac，10.236s，252 帧，216KB），《破铁》S01「逼签协议」段三句台词口型成片；时长与台词音轨（5.64+1.62+2.84=10.1s）精确吻合（L6）。
- v1.1（同日升档）`poTie_S01_v11.mp4`（10.108s，248KB）：+三段硬字幕（Noto Serif CJK，时间轴逐句对齐）+BGM 混音（D 小调低音铺垫 amix 0.35 权重）+首尾 fade（L8）。
- 组件表·文本两环：小说→剧本＝huobao script-rewriter SKILL × glm-5.3，82s（已存）；剧本→分镜＝huobao storyboard-breaker SKILL × glm-5.3，167s（已存）；来源均为 verify/12（L14-15）。
- 组件表·语音环：台词→语音＝GPT-SoVITS CPU（节点13，speed 1.1），来源 verify/4，3 句 ~4min（L16）。
- 组件表·口型与拼接：语音→口型视频＝Wav2Lip gan（本机 CPU ×3 连跑），3 段 ~3min；拼接成片＝ffmpeg concat+faststart，10s（L17-18）。
- 边界消除·单音色：v1.2 `multi/poTie_S01_v12_dualvoice.mp4` 11.752s，双 ref 分轨岳母/江辰，基频分离度客观验证 291Hz vs 209Hz=82Hz PASS（L21）。
- 音色口径：synthetic ref 音色是管线证明，换真人 ref 即成品音色（L21）。
- 未消除的边界：单一静态人脸图（astronaut 测试脸）——立绘层由 T2I 供给，节点13 容器是 shortdrama 会话活跃资产、I2V 任务在跑，避让待协同（L22）。
- 坑：bash 双引号内 `clip$i.mp4` 写文件正常，但 heredoc→nohup bash -c 长链里 `$i_RC`/`$PWD` 组合展开陷阱——变量名与下划线粘连（`$i_RC`=变量 `i_RC`）+ cwd 漂移；长脚本一律落 .sh 文件再跑，不内联（L26）。
- 坑：Wav2Lip 产物 mp4 自带音轨，concat demuxer `-c copy` 直拼即可（无需换轨）（L27）。
- 终判：「一句话到一段片」成立——智谱端点（文本三连）+节点13（TTS）+本机（Wav2Lip/ffmpeg）三地协同，全 CPU 管线 10 分钟内一段成片；shortdrama 线 47 缺片镜的生产路径全部打通，放大到全集=工程迭代（多音色/立绘/字幕/BGM/景别），无未验证的技术风险（L30）。

## 去哪查
- L1-4 文首：日期（2026-11-17 01:4x）与状态行
- L5-9 产出：v1 成片与 v1.1 升档
- L10-19 全链组件：五环的组件、验证来源、本轮耗时
- L20-24 当前边界（诚实记录）：单音色／测试脸／字幕 BGM 三条
- L25-28 钉版（本轮新坑）：bash 展开陷阱／concat 直拼
- L29-30 终判

## 何时来查
- 问「文本→语音→口型→成片每一环用哪个已验件、各多久」→ 先读本 digest，再读 L10-19
- 问「怎么客观证明两个角色音色真的分开了」→ 读 L21
- 问「bash 长链后台跑出诡异结果怎么办」→ 读 L26

## 局限与勘误
- 源件自带的边界记录（L20-23）：成片只有 10 秒级的三句台词段（L6）；测试脸边界在本件未消除（L22），其后的 verify-16-episode1、verify-18-portrait-ep3 才处理画面层。
- 终判写「无未验证的技术风险」（L30），而本件边界里立绘层仍是「避让待协同」的待办（L22）——这两句并读时以边界记录为准。
- 双音色用的是 synthetic ref（合成参考音），只证明 ref 音色能传导到合成语音（L21）；真人 ref 的效果本件未验。
- 源件未见验收 caveat。
