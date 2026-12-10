---
unit: card-p10b-liquid-cookbook-leapsdk
title: P10b Liquid4All 应用与端侧三仓深读
type: card
source: projects/p10b-liquid-cookbook-leapsdk.md
level: 工程
topics: [Liquid4All, localcowork, 端侧 agent, MCP servers, Tauri, 人在回路, GRPO 微调, LeapSDK, 语音多模态, 许可风险]
related: [card-p10a-liquid-finetune-antidoom, doc-agent-methodology]
---
# Liquid4All 应用与端侧三仓：localcowork＋LeapSDK＋liquid-audio
cookbook（LFM 示例/微调大本营，含桌面 agent localcowork）＋LeapSDK-Examples（端侧 SDK 示例，LeapKoogAgent＝Koog×LFM 的 Android agent）＋liquid-audio（语音模型训练/推理库），共同回答「小模型 1B-24B 怎么在端侧做成能调工具的 agent」（L7）。

## 根本价值
回答「端侧小模型 agent 的 harness 怎么写」。独特之处＝**localcowork 523 文件的 Tauri 桌面 agent 全量开源**：10 篇 ADR（L177-192）＋五层测试（L196）＋harness 防线（L137、L416）全部可回源码核验；三仓许可差异（MIT／无许可／$10M 门槛）给改代码的人划清法律边界（L368-376）。

## 关键结论
- 许可三档错位：cookbook 仓根无 LICENSE 但 localcowork 子目录自带 MIT（L100）；LeapSDK-Examples 是三仓唯一 MIT（L373）；liquid-audio 为 LFM Open License——年营收 ≥$10M 法人商用「not licensed」（L350）；工程最重的 localcowork 恰在无许可仓里，法律风险与代码质量错位（L376）。
- localcowork＝Tauri 2.0 桌面应用：Rust 后端＋React 前端＋15 个 MCP server 子进程（实测 15，README 说 14）（L106、L126）；选 Tauri 因要塞约 14GB 本地模型、shell ~20MB vs Electron 100+MB（L124）。
- 单模型 loop 六重防线全住 harness：MAX_TOOL_ROUNDS=10（L130）；纯文本即退出——与 Claude Code 同构，记下启发式二次猜测害大于利的教训（L135）；two-pass 类目选择 TWO_PASS_MIN_TOOLS=30（L136）；重复调用拦截／连续错误轮／单工具熔断≥3／6000 字符截断（L137）。
- 双模型 orchestrator（默认关闭）：1.2B router 单步 78%、多步链 8%——「参数量限制，提示工程救不了」（L145）；planner 用 bracket 不用 JSON（JSON 失败率 94%）（L144）；F6 参数覆盖＝1.2B「选工具 100% 但参数从训练数据背出来」，路径类键永远用 context 值覆盖（L146）。
- 确认流真相：README:95 称「not yet wired」与源码不符——ToolRouter 确未接线（L154、L156），但 chat.rs 有内联、真正在跑的五档确认（含参数级 EditedAndConfirmed）（L157、L159）；缺口：双模型路径直通 mcp.call_tool 绕过确认流（L161）。
- ADR-010 工具预筛：67 工具全量喂 1.2B 只有 36% 选对，embedding 预筛 K=15 到 68%、加提示工程到 78%（L190）；embedding 取自 router 模型自己的 /embeddings 端点（L145）。
- Known Limitations：1-2 步可靠、4+ 步退化（多步完成率 26%）、跨 server 转换是全模型普遍障碍（L202-204）；benchmark 有报告与脚本、无入库原始数据（L198）。
- finetuning/ 含金量篇：GRPO-for-tool-calling 环境＝静态 gold 调用（108 工具 schema 全量进 prompt）、奖励逐参数比对（L277）；反偏斜三件套＝15% no_tool 样本双份重采样＋部分信用＋beta=0.04 KL 锚定（L277、L420）；FTPO notebook 是 antidoom 管线消费端（L280）。
- LeapKoogAgent：用 LFM2-1.2B-Tool（localcowork 标 legacy 的 bracket 模型）（L306）；ExitTool 把「结束对话」做成显式工具，与「文本即退出」两种退出哲学（L312）；与 cookbook AndroidAgent 同包名两代——自研循环 vs Koog 框架天然 A/B（L318）。
- liquid-audio：单 token 流＋modality_flag 三态（L338）；音频输入走 Conformer 连续 embedding、输出侧 Depthformer 把 1 个 hidden 展开成 8 codebooks（L338、L340）；sequential（token 自主切模态）vs interleaved（6 文本+12 音频帧轮转）（L343-344）；微调全参数无 LoRA（L354）；三仓闭环＝liquid-audio 训练栈＋cookbook voice-assistant 实战（音频直进函数调用）＋llama.cpp 端侧运行时（L354）。
- 反生成式路线 telco-triage-ios：LFM 只出 9 个分类头、Swift 策略选路、确定性 composer 出带引用答案——「先问任务是否封闭，再问要不要生成」（L230、L423）。

## 去哪查
- L1-26 §0 头部：定位与版本口径
- L28-75 §1 生态总览：五仓分工、模型族取证表
- L77-100 §2 cookbook 画像：目录地图、成熟度、许可
- L102-207 §3 localcowork 深读（重点）：loop、HITL、ADR、测试
- L208-238 §4 其他 agent 示例七件
- L240-283 §5 finetuning/ 矩阵：25 notebook＋八条观察
- L285-328 §6 LeapSDK-Examples（重点）：LeapKoogAgent、AGENTS.md
- L330-354 §7 liquid-audio：音频 token 流水线、LICENSE、微调入口
- L356-384 §8 横向观察：复用关系、许可差异、活跃度
- L386-407 §9 D1-D14 定位表
- L409-438 §10 方法论启示：机制／反模式／局限
- L442-454 未覆盖清单＋网络调用披露
- L459-479 验收记录

## 何时来查
- 问「端侧小模型 agent 的 loop／工具预筛／确认流怎么写」→ L102-207
- 问「GRPO 教工具调用的奖励与环境怎么设计」→ L240-283
- 问「LFM 音频模型流水线／音频怎么进函数调用」→ L330-354、L234
- 问「三仓哪个能合法 fork」→ L368-376

## 局限与勘误
- 验收（L459-479）：245 锚全部界内（2 个 OOB 系扫描器假阳）；就地更正 43 处（如「78% 任务单步直答」改 router 单步准确率）；去锚正文 52,029 超上限按证据密度收案（L461）。
- 全卡静态判断、未运行任何代码，demo 实际表现以 README 自述为准未独立复测（L438、L450）。
- 未覆盖（L442-450）：21/25 notebook 未逐格读、多数示例仅 README 级、git 历史与 issue 未考古。
