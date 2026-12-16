# catalog: shortdrama — 弹药目录

> 消费方：`../../shortdrama/`（AI 制作短剧）。全量候选池=`shortdrama/manifest-drama.tsv`（96 仓，6 分类，star 列 2026-11-12 实测）；本文件按需求条目精选+评级。
> 评级口径同 gameai.md（三真指标·初判·Phase 2 升格）。
> 硬约束（2026-11-13 修订）：本机 JM9100 无 CUDA，但**节点 13 沐曦 C500×4（64G×4 全闲）+1TB 内存硬件就位**（`../../tools/gpu-nodes.md`）——TTS/推理短期 CPU 先行（内存充裕），视频生成 GPU 适配（torch-maca 官方渠道）**本线先行实测**，结论共享四线。智谱 cogvideox-3/flash 已验证可用但**钱包另扣**（~¥23 实证）+flash 免费档 1305 拥堵——API=备用非主路径。

## S1 一站式短剧平台（dcat1，45 仓——赛道拥挤的信号本身是情报）

**层判定**：45 个平台仓 star 从 34k 到 <100 长尾分布，绝大多数是 **2025-2026 新生仓（三真普遍弱：无被微调生态、无被接入证据）**——这层的价值不是「选一个用」而是**拆解它们的管线模板**。精选头部门：

| 项目 | ★ | 三真(微/接/协) | 结论 | 验证 | 接入建议 |
|---|---:|---|---|---|---|
| HKUDS/ViMax | 12.9k | 强·中·弱 | ★ | **已有全链知识**（讲透HKUDS：509 节点图谱+explain 12 篇） | 剧本→分镜→配音→字幕→合成全流程参考实现；直接读图谱省 80% 摸索 |
| chatfire-AI/huobao-drama | 17.2k | 弱·中·无 | ● | 未验证 | 「一句话到成片」中文产品化最完整；拆其管线模板 |
| Anil-matcha/Open-Generative-AI | 34.2k | 弱·中·无 | ● | 未验证 | star 最高但泛生成 AI 大杂烩（兼 dcat4）——甄别其短剧部分成色 |
| ArcReel/ArcReel | 6.4k | 弱·中·无 | ● | 未验证 | 出剪映草稿+费用追踪——**本地剪辑落地的巧路径**（剪映生态=中文视频工具协议层） |
| xuanyustudio/LocalMiniDrama | 2.4k | 弱·弱·无 | ○ | 未验证 | 完全本地离线——与无 CUDA 本机对撞，验证 CPU 管线可行性样本 |
| ATH-MaaS/Pixelle-Video | 30k | 弱·中·无 | ○ | 未验证 | Apache-2.0，新仓证据不足 |
| HBAI-Ltd/Toonflow-app / waooAI/waoowaoo / dramaclaw / printfilm / Jellyfish | 2-21k | 弱·弱·无 | ○ | 未验证 | 模板拆解样本池 |
| zenstory-ai/drama-skills / eternityspring/shuohao-skills | 4-6k | 弱·中·弱 | ● | 未验证 | **skill 合集形态**（Claude Code/Codex）——与我们智谱单通道的 agent 生态最兼容，改造成本最低 |
| alibaba/lumenx | 1.5k | 弱·中·无 | ○ | 未验证 | 大厂出品，跟踪 |
| Tencent/workrally | 192 | 弱·弱·无 | ○ | 未验证 | 腾讯编排器，小而新 |
| UnderleveledBuilder/awesome-short-drama-skills | 2.2k | — | ●(索引) | — | 本赛道索引清单=发现新仓的入口 |

## S2 数字人/说话头（dcat2）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| Rudrabha/Wav2Lip | 13.3k | 强·强·中 | ★ | 唯一 CPU 有希望跑通的说话头；短剧口型基线 |
| KlingAIResearch/LivePortrait | 19.5k | 强·中·中 | ○ | 肖像驱动头部；GPU 依赖→可灵 API 口径 |
| OpenTalker/SadTalker | 14.2k(停更) | 强·中·弱 | ○ | 经典参考 |
| meituan-longcat/LongCat-Video | 9.4k | 中·弱·无 | ○ | 13.6B 统一架构，本地不可跑 |
| TMElyralab/MuseTalk | 6.9k | 中·弱·弱 | ○ | 实时说话头（唇形） |
| bytedance/LatentSync | 6.3k | 中·弱·弱 | ○ | 字节唇形同步 |
| GVCLab/PersonaLive | 4.1k | 弱·弱·无 | ○ | CVPR2026 论文仓 |
| AIGC-Audio/AudioGPT / Kedreamix/Linly-Talker / andyhuo520/digital-human-koubo / Henry-23/VideoChat | 1-10k | 弱·弱·无 | ○ | 长尾参考 |

**层判定**：数字人整层「重 GPU」——**短剧 MVP 建议跳过数字人实拍路线**，用「AI 图+口型（Wav2Lip CPU）或纯 TTS+字幕」结构规避。

## S3 TTS/声音克隆（dcat3，26 仓——供给最厚的层）

| 项目 | ★ | 三真 | 结论 | 验证 | 接入建议 |
|---|---:|---|---|---|---|
| RVC-Boss/GPT-SoVITS | 64.8k | 强·强·中 | ★ | 未验证 | **中文声音克隆事实标准**；5 秒克隆；CPU 推理慢但存在（Phase 2 验证项） |
| 2noise/ChatTTS | 40k | 强·中·中 | ★ | 未验证 | 中文对话式 TTS 表现力头部；短剧对白主力 |
| fishaudio/fish-speech | 33.7k | 强·中·中 | ● | 未验证 | AGPL 注意商用许可 |
| OpenBMB/VoxCPM | 42.3k | 中·弱·弱 | ● | 未验证 | 清系新仓（star 增速快） |
| microsoft/VibeVoice | 57.1k | 中·中·弱 | ● | 未验证 | 长格式多说话人叙事——**短剧旁白场景对口**；微软背书 |
| QwenLM/Qwen3-TTS | 14.4k | 中·中·弱 | ● | 未验证 | 通义系，盯 API 可用性（与智谱通道同核思路：走 API 绕 GPU） |
| coqui-ai/TTS | 46.2k | 强·强·中 | ● | 未验证 | 英文生态为主 XTTS；公司已散但社区接盘 |
| deppalash/VoiceStudio | 108.4k | 弱·中·无 | ○ | 未验证 | star 异常高（10.8 万）——**star 通胀甄别对象**，验货再信 |
| CorentinJ/Real-Time-Voice-Cloning | 60.2k | 强·中·弱 | ○ | 未验证 | 老牌英文克隆，技术底座参考 |
| OpenVoice(myshell) / MockingBird / ChatTTS 系长尾（20+） | 1-38k | — | ○/× | 未验证 | myshell OpenVoice MIT●；MockingBird 老化○ |
| DrewThomasson/ebook2audiobook | 20.5k | 弱·中·弱 | ● | 未验证 | 文本→有声书全管线——**writing 线跨用资产** |

## S4 AI 视频生成（dcat4）——整层「本地不可跑，接入=在线 API」

Wan-Video/Wan2.2(18.6k★开源 T2V 最强系·S2V 统一入口) · zai-org/CogVideo(13.2k★·对应智谱 CogVideoX——**若 coding plan 端点可用则是零成本接入**) · Tencent-Hunyuan/HunyuanVideo(12.8k★) · Waver/ConsisID/World-R1/Wan-Alpha(○研究向)
**判定**：三者=开源系视频生成「三强」，13B+ 模型需数据中心级 GPU。**执行路径三层**（2026-11-13 修订）：①**节点 13 沐曦 C500×4（256G 显存）自部署**——torch-maca 适配是关键未知，本线 Phase 2 首战役；②智谱 cogvideox-3 已验证可用但钱包另扣（按量付费，flash 免费档拥堵）——短平快样品用；③厂系 API（Wan=可灵、Hunyuan=混元）兜底。

## S5 图像/3D 资产（dcat5）

Tencent-Hunyuan/Hunyuan3D-2(15.4k○·图生 3D 走在线) · VAST-AI-Research/TripoSR(7.4k○) · Anning01/novelvids(○·小说→视频垂直)
**缺口**：**T2I 立绘/插画生成在 drama 线无候选**（分镜图生成是短剧管线刚需）——与 gameai G 缺口同源：智谱 CogView 端点验证 or 外求 SD 系仓（本地不可跑，纯 API 口径）。

## S6 ComfyUI 工作流（dcat6）

AIMixer/ComfyUI_MiniMaxH3_Director(2.8k) · Songssx/ComfyUI-MiniMaxH3-TimelineDirector(767) · JGRFW/comfyui-AICG3D 系(145-516) · SwotAtmk/infinite-creation(322)
**层判定**：× 全层前提=本地 ComfyUI（GPU）——**本机不可用**。价值仅剩「工作流 JSON 模板」（节点图=可移植的生成配方），给云端 ComfyUI 服务用时再回来看。

## S7 剪辑合成/字幕（manifest 缺口，外求钉版）

BRIEF 点名的 FFmpeg/autosub/MoviePy/whisper 类**均不在 manifest**：
1. FFmpeg/MoviePy——系统包/PyPI 直接装，无需 clone（管线胶水层）
2. whisper 系（openai/whisper、faster-whisper）——**补 clone 候选**（CPU 可跑 medium 以下模型，字幕环节刚需）
3. 剪映草稿生态（ArcReel 已证明该路径）——**中文短视频落地协议层**

## 本线缺口汇总（外求清单）

1. **torch-maca 获取渠道**（沐曦官方 dev.metax-tech.com 注册/光盘）+ SD 类模型在 MACA 的适配实测——**本线 Phase 2 首战役**（节点 13 C500×4），结论共享四线
2. **whisper/faster-whisper**（CPU 字幕）补 clone
3. **T2I 立绘**：国产卡自部署为主路径（同 1），智谱 CogView 钱包另扣为快样品路径
4. 短剧平台**分成政策/AI 标识合规**数据源（Phase 1 RESEARCH 范畴，非仓库）

> S6 ComfyUI 层（×本机不可用）随国产卡适配进度重评——MACA 版 ComfyUI 若通，dcat6 工作流全部解冻。
