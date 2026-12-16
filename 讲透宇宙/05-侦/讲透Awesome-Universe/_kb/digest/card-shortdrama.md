---
unit: card-shortdrama
title: 弹药目录：shortdrama 线
type: card
source: catalog/shortdrama.md
level: 工程
topics: [弹药目录, shortdrama 线, AI 短剧, 三真指标, ViMax, huobao-drama, Wav2Lip, GPT-SoVITS, Wan2.2, torch-maca, 沐曦 C500, 执行路径三层]
related: [card-gameai, card-rating, verify-03-torch-maca, verify-04-gpt-sovits-cpu, verify-08-wav2lip, verify-12-h2-huobao-text-pipeline, verify-18-portrait-ep3, verify-19-i2v-ep4]
---
# shortdrama 线弹药目录：96 仓候选池按 S1-S7 七层精选评级，★ 七件、缺口四条（85 行）
shortdrama 线（AI 制作短剧）的弹药目录（L3）：候选池 `shortdrama/manifest-drama.tsv`（96 仓，6 分类，star 列 2026-11-12 实测），按需求条目精选＋评级（L3）。对 agent 的用处：问「短剧某环节拿哪个开源件」先看七层的 ★ 与层判定，再去验证记录核后续；本件是验证之前的快照。

## 根本价值
解决「做短剧各环节有哪些开源件、能不能投产」。独特之处是把「本机无 CUDA」写成硬约束并给了替代结构：TTS/推理短期 CPU 先行，视频生成的 GPU 适配由本线先行实测、结论共享四线（L5）；MVP 建议跳过数字人实拍路线，用「AI 图+口型（Wav2Lip CPU）或纯 TTS+字幕」规避（L38）。

## 关键结论
- 评级口径同 gameai.md（三真指标·初判·Phase 2 升格）（L4）；图例与三真定义不在本件，见 card-gameai。
- 硬约束（2026-11-13 修订）：本机 JM9100 无 CUDA，节点 13 沐曦 C500×4（64G×4 全闲）+1TB 内存就位；视频生成 GPU 适配（torch-maca 官方渠道）本线先行实测，结论共享四线（L5）。
- 智谱 cogvideox-3/flash 已验证可用但钱包另扣（~¥23 实证），flash 免费档 1305 拥堵——API=备用非主路径（L5）。
- S1 层判定：45 个平台仓 star 从 34k 到 <100 长尾分布，绝大多数是 2025-2026 新生仓（三真普遍弱）——价值是拆解管线模板而非「选一个用」（L9）。
- S1 ★＝HKUDS/ViMax（12.9k）：已有全链知识（509 节点图谱+explain 12 篇），全流程参考实现（L13）。
- S1 两家 ● 均标未验证：huobao-drama（17.2k）＝「一句话到成片」中文产品化最完整（L14）；Open-Generative-AI（34.2k）star 最高但泛生成 AI 大杂烩——甄别其短剧部分成色（L15）。
- S2 ★＝Rudrabha/Wav2Lip（13.3k）：唯一 CPU 有希望跑通的说话头；短剧口型基线（L29）；层判定＝数字人整层「重 GPU」，跳过实拍路线（L38）。
- S3 两个 ★ 都标未验证：GPT-SoVITS（64.8k）＝中文声音克隆事实标准，5 秒克隆，CPU 推理慢但存在（L44）；ChatTTS（40k）＝短剧对白主力（L45）。
- S3 风险行：fish-speech 是 AGPL，注意商用许可（L46）；VoiceStudio（108.4k）star 异常高，验货再信（L51）。
- S4：Wan2.2／CogVideo／HunyuanVideo＝开源系视频生成「三强」，13B+ 模型需数据中心级 GPU（L58-59）；执行路径三层＝①节点 13 C500×4（256G 显存）自部署，torch-maca 适配是关键未知；②智谱 cogvideox-3 钱包另扣，样品用；③厂系 API（Wan=可灵、Hunyuan=混元）兜底（L59）。
- S5 缺口：T2I 立绘/插画生成在 drama 线无候选（L64）——智谱 CogView 端点验证 or 外求 SD 系仓（L64）；S6 整层 ×：前提是本地 ComfyUI（GPU），本机不可用，价值仅剩「工作流 JSON 模板」（L69）。
- S7：BRIEF 点名的 FFmpeg/autosub/MoviePy/whisper 类均不在 manifest（L73）；FFmpeg/MoviePy 走系统包/PyPI（L74），whisper 系是补 clone 候选（L75），剪映草稿生态＝中文短视频落地协议层（L76）。
- 缺口汇总四条：torch-maca 获取渠道＋SD 类模型的 MACA 适配实测（L80）；whisper/faster-whisper 补 clone（L81）；T2I 立绘以国产卡自部署为主路径（L82）；平台分成政策/AI 标识合规属 Phase 1 RESEARCH 范畴（L83）。

## 去哪查
- L1-6 文首：候选池、评级口径、硬约束
- L7-24 S1 一站式短剧平台（dcat1，45 仓）：层判定＋精选表
- L25-39 S2 数字人/说话头（dcat2）：Wav2Lip ★＋层判定
- L40-55 S3 TTS/声音克隆（dcat3，26 仓）：两个 ★＋风险行
- L56-60 S4 AI 视频生成（dcat4）：三强＋执行路径三层
- L61-65 S5 图像/3D 资产（dcat5）：清单＋T2I 缺口
- L66-70 S6 ComfyUI 工作流（dcat6）：整层 ×
- L71-77 S7 剪辑合成/字幕：三条外求
- L78-85 本线缺口汇总：四条＋尾注

## 何时来查
- 问「没有 GPU，短剧的口型和配音拿什么做」→ 先读本 digest，再读 L25-55 与 verify-08-wav2lip、verify-04-gpt-sovits-cpu
- 问「短剧平台仓选哪个、star 高的能不能信」→ 读 L7-24，再读 verify-12-h2-huobao-text-pipeline
- 问「视频生成、立绘在国产卡上走哪条路」→ 读 L5、L56-65、L78-85，再读 verify-03-torch-maca、verify-18-portrait-ep3、verify-19-i2v-ep4

## 局限与勘误
- 本件是验证之前的快照：huobao-drama、Open-Generative-AI（L14-15）与 GPT-SoVITS、ChatTTS（L44-45）的「验证」列都写「未验证」。
- 其后已改判：huobao 文字环节已验、Open-Generative-AI 验货失败降格营销壳（见 verify-12-h2-huobao-text-pipeline）；GPT-SoVITS 与 Wav2Lip 升「已验证」（见 verify-04-gpt-sovits-cpu、verify-08-wav2lip）。
- S4 整层标题写「本地不可跑，接入=在线 API」（L56）；verify-19-i2v-ep4 记的是 Wan2.2 I2V 在 C500 上自部署跑通。
- S5 把 T2I 立绘记为无候选、纯 API 口径（L64）；verify-18-portrait-ep3 记的是 SD-Turbo 立绘在 C500 上出图。
- ★ 计数：表格「结论」列为 ★ 的是四行（L13、L29、L44-45）；S4 一行清单里三个名字后也带 ★（L58）。
- S6 解冻条件＝MACA 版 ComfyUI 跑通（L85）；本语料验证记录里没有这一项。
- 源件未见验收 caveat。
