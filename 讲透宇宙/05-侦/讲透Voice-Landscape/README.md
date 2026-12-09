# 讲透Voice-Landscape · 人声 13 族仓群的 DeepWiki 知识层（2026-12-09 建组）

> **来源**：人声大名单（`voice-landscape`，122 唯一仓，台账 `/usr-data/data2/aiplus/voice-landscape/`）里「只有克隆、没有任何知识产物」的 66 仓——名单取自 [讲透Voice-Survey](../讲透Voice-Survey/README.md) 的 `REPOS.tsv`。用户令（2026-12-09）「补充、优化、改善…迁移到 work4ai」→ 全量档补知识层。
> **怎么来的**：`~/ai/pipeline-bin/deepwiki/dw_fetch_mcp.py`（DeepWiki MCP 通道，10 并发，一次跑完）+ `dw_reconcile_dir.py --write` 全层级终判；未收录的仓走 repo-docs 兜底（仓内 README / docs 原文，`_filelist.txt` 非空判真）。克隆根 `/usr-data/data2/repos/voice-landscape/<族>/<owner>__<repo>`；单元目录名 = `<owner>__<repo>`。
> **怎么用**：某仓有没有知识层看下表「知识层」列；页数口径 = `deepwiki/` 下内容页 `.md` 现数（不含 `INDEX.md` / `_coverage-check.md` / `wiki_full.md` / `_` 前缀件）。查「某仓本地有没有、研究过没」请回总入口的 `REPOS.tsv`。

## 状态表（66 仓：DeepWiki 60 / repo-docs 5 / 无文档 1）

| 仓（owner__repo） | 栈层 | 知识层 | 页数 / 件数 |
|---|---|---|---:|
| `microsoft__VibeASR.cpp` | 识别 ASR | DeepWiki TRUE_100 | 24 |
| `ddlBoJack__emotion2vec` | 唤醒/VAD/情绪/音频事件 | DeepWiki（exit 1 假阴性） TRUE_100 | 15 |
| `LAION-AI__CLAP` | 唤醒/VAD/情绪/音频事件 | DeepWiki TRUE_100 | 22 |
| `qiuqiangkong__audioset_tagging_cnn` | 唤醒/VAD/情绪/音频事件 | DeepWiki TRUE_100 | 14 |
| `voicute__onnx-wakeword` | 唤醒/VAD/情绪/音频事件 | DeepWiki TRUE_100 | 20 |
| `YuanGongND__ast` | 唤醒/VAD/情绪/音频事件 | DeepWiki TRUE_100 | 11 |
| `Anjok07__ultimatevocalremovergui` | 分离/增强/AEC | DeepWiki TRUE_100 | 19 |
| `asteroid-team__asteroid` | 分离/增强/AEC | DeepWiki（exit 1 假阴性） TRUE_100 | 37 |
| `breizhn__DTLN` | 分离/增强/AEC | DeepWiki TRUE_100 | 15 |
| `deezer__spleeter` | 分离/增强/AEC | DeepWiki TRUE_100 | 21 |
| `facebookresearch__demucs` | 分离/增强/AEC | DeepWiki TRUE_100 | 15 |
| `haoheliu__voicefixer` | 分离/增强/AEC | DeepWiki TRUE_100 | 19 |
| `modelscope__ClearerVoice-Studio` | 分离/增强/AEC | DeepWiki TRUE_100 | 25 |
| `resemble-ai__resemble-enhance` | 分离/增强/AEC | DeepWiki TRUE_100 | 15 |
| `ZFTurbo__Music-Source-Separation-Training` | 分离/增强/AEC | DeepWiki TRUE_100 | 33 |
| `allvoicelab__AllVoiceLab-MCP` | 变声/歌声合成 | DeepWiki TRUE_100 | 13 |
| `bshall__knn-vc` | 变声/歌声合成 | repo-docs | 1 件 |
| `hayeong0__Diff-HierVC` | 变声/歌声合成 | repo-docs | 1 件 |
| `IAHispano__Applio` | 变声/歌声合成 | DeepWiki TRUE_100 | 47 |
| `jasonppy__VoiceCraft` | 变声/歌声合成 | DeepWiki TRUE_100 | 25 |
| `liusongxiang__diffsvc` | 变声/歌声合成 | repo-docs | 4 件 |
| `MoonInTheRiver__DiffSinger` | 变声/歌声合成 | DeepWiki TRUE_100 | 16 |
| `nnsvs__nnsvs` | 变声/歌声合成 | DeepWiki TRUE_100 | 47 |
| `open-mmlab__Amphion` | 变声/歌声合成 | DeepWiki TRUE_100 | 30 |
| `openutau__OpenUtau` | 变声/歌声合成 | DeepWiki TRUE_100 | 37 |
| `Plachtaa__seed-vc` | 变声/歌声合成 | DeepWiki TRUE_100 | 22 |
| `RVC-Project__Retrieval-based-Voice-Conversion-WebUI` | 变声/歌声合成 | DeepWiki TRUE_100 | 23 |
| `svc-develop-team__so-vits-svc` | 变声/歌声合成 | DeepWiki TRUE_100 | 32 |
| `yxlllc__DDSP-SVC` | 变声/歌声合成 | DeepWiki TRUE_100 | 22 |
| `bytedance__SALMONN` | 语音对话 LLM/Agent | DeepWiki TRUE_100 | 11 |
| `FlashLabs-AI-Corp__FlashLabs-Chroma` | 语音对话 LLM/Agent | DeepWiki（exit 1 假阴性） TRUE_100 | 45 |
| `stepfun-ai__Step-Audio` | 语音对话 LLM/Agent | DeepWiki TRUE_100 | 24 |
| `zai-org__GLM-4-Voice` | 语音对话 LLM/Agent | DeepWiki TRUE_100 | 22 |
| `jaywalnut310__vits` | 合成 TTS | DeepWiki TRUE_100 | 15 |
| `OpenMOSS__MOSS-TTS` | 合成 TTS | DeepWiki（exit 1 假阴性） TRUE_100 | 49 |
| `rsxdalv__TTS-WebUI` | 合成 TTS | DeepWiki TRUE_100 | 25 |
| `shivammehta25__Matcha-TTS` | 合成 TTS | DeepWiki TRUE_100 | 16 |
| `yl4579__StyleTTS2` | 合成 TTS | DeepWiki TRUE_100 | 16 |
| `descriptinc__descript-audio-codec` | 神经编解码/声码器 | DeepWiki TRUE_100 | 15 |
| `facebookresearch__encodec` | 神经编解码/声码器 | DeepWiki TRUE_100 | 19 |
| `gemelo-ai__vocos` | 神经编解码/声码器 | DeepWiki TRUE_100 | 18 |
| `hubertsiuzdak__snac` | 神经编解码/声码器 | DeepWiki TRUE_100 | 15 |
| `jik876__hifi-gan` | 神经编解码/声码器 | DeepWiki TRUE_100 | 23 |
| `jishengpeng__WavTokenizer` | 神经编解码/声码器 | DeepWiki TRUE_100 | 15 |
| `lucidrains__audiolm-pytorch` | 神经编解码/声码器 | DeepWiki TRUE_100 | 14 |
| `wesbz__SoundStream` | 神经编解码/声码器 | DeepWiki TRUE_100 | 8 |
| `ZhangXInFD__SpeechTokenizer` | 神经编解码/声码器 | DeepWiki TRUE_100 | 22 |
| `AI-S2-Lab__RDD-ADD` | 反欺骗/水印 | repo-docs | 1 件 |
| `asvspoof-challenge__2021` | 反欺骗/水印 | DeepWiki TRUE_100 | 16 |
| `clovaai__aasist` | 反欺骗/水印 | DeepWiki TRUE_100 | 17 |
| `facebookresearch__audioseal` | 反欺骗/水印 | DeepWiki TRUE_100 | 17 |
| `Speech-ADD__RDD-ADD-demo` | 反欺骗/水印 | 无文档 | — |
| `Speech-Arena__speech_df_arena` | 反欺骗/水印 | DeepWiki（exit 1 假阴性） TRUE_100 | 18 |
| `swagshaw__verispoof` | 反欺骗/水印 | repo-docs | 1 件 |
| `wavmark__wavmark` | 反欺骗/水印 | DeepWiki TRUE_100 | 21 |
| `chirlu__sox` | 对齐/工具链 | DeepWiki TRUE_100 | 24 |
| `FFmpeg__FFmpeg` | 对齐/工具链 | DeepWiki（exit 1 假阴性） TRUE_100 | 81 |
| `jianfch__stable-ts` | 对齐/工具链 | DeepWiki TRUE_100 | 29 |
| `librosa__librosa` | 对齐/工具链 | DeepWiki TRUE_100 | 35 |
| `MontrealCorpusTools__Montreal-Forced-Aligner` | 对齐/工具链 | DeepWiki TRUE_100 | 26 |
| `readbeyond__aeneas` | 对齐/工具链 | DeepWiki TRUE_100 | 32 |
| `resemble-ai__Resemblyzer` | 对齐/工具链 | DeepWiki TRUE_100 | 15 |
| `smacke__ffsubsync` | 对齐/工具链 | DeepWiki（exit 1 假阴性） TRUE_100 | 28 |
| `ace-step__ACE-Step` | 音乐生成 | DeepWiki TRUE_100 | 38 |
| `facebookresearch__audiocraft` | 音乐生成 | DeepWiki TRUE_100 | 25 |
| `riffusion__riffusion-hobby` | 音乐生成 | DeepWiki（exit 1 假阴性） TRUE_100 | 20 |

## 汇总（盘上现算，2026-12-09 10:5x）

- **DeepWiki**：60 仓 / 1,433 内容页 / 约 37 MB；终判全部 TRUE_100（首跑 52 仓 DONE，另 8 仓见下）。其中 8 仓 `dw_fetch_mcp.py` 报 exit 1，是三级页假阴性（导航清单只数到二级页），由 `dw_reconcile_dir.py` 终判翻正（52 + 8 = 60），各目录 `_coverage-check.md` 带终判行。
- **repo-docs 兜底**：5 仓（DeepWiki 未收录）——`bshall__knn-vc`（1 件）、`hayeong0__Diff-HierVC`（1 件）、`liusongxiang__diffsvc`（4 件）、`AI-S2-Lab__RDD-ADD`（1 件）、`swagshaw__verispoof`（1 件）。
- **无文档**：1 仓——`Speech-ADD__RDD-ADD-demo`（仓内没有任何 README / docs）。
- **批抓台账**：`/usr-data/data2/aiplus/voice-agent-synthesis/_work/dw-batch/`（每仓 `status/` 状态文件、`logs/` 全量日志、`SUMMARY.md`）；worker / driver 脚本在 `voice-agent-synthesis/_tools/`。

## 与相邻组的关系

- **总入口**：[讲透Voice-Survey](../讲透Voice-Survey/README.md)——结论、证据表、合并版 `REPOS.tsv`、`PLAYBOOKS.md`（智能体操作手册）、`LEARNING-PATH.md`（学习路径）、`detail/`（详版分册）；路由 skill `voice-stack`（本地）。
- [讲透EdgeSpeech](../讲透EdgeSpeech/README.md)：同一片仓群里按「端侧 / 本地优先」筛出的 25 slug，做过 DeepWiki + sherpa-onnx 的 understand 全链；本组是 13 族全量的知识层，两者互补。
- **understand**：未做（本组 66 仓均未建图谱）。

## 维护

- 重抓某仓或补新仓：按总入口 `PLAYBOOKS.md` PB-6（`--out` 必须带 `/deepwiki` 后缀；exit 1 先用 `dw_reconcile_dir.py` 终判再定性）。
- 本页表格由 `voice-agent-synthesis/_tools/` 的批抓产物现算；改了知识层后重算本页与总入口 `REPOS.tsv` 的对应行，不手改数字。
