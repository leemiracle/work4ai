---
line: impersonator
line_root: /usr-data/data2/aiplus/impersonator
status: 五轮收官（v8 未收）
updated: 2026-12-09
sources: [PROGRESS.md, README.md, docs/DESIGN.md, docs/PRACTICE-RECORD.md, docs/GRPO-NEXT.md]
---
# 经验卡 · 端云模仿游戏路由系统：三层赢法＋准入阶梯＋7 分钟教育回路（impersonator）

> 读法：结论后挂线内锚〔文件:L行〕（相对 line_root）；数字照台账原文；节点用别名（节点 .13），内网地址不写。glm-5.3 工人提炼，主会话逐锚回源抽验。

## 1. 目标与约束

- 立项＝11-20 用户令「基于图灵等经典论文设计 agent」〔docs/DESIGN.md:L3〕；问题句：云端固定不可改，端侧小模型如何靠冒充准入＋本地接地＋持续教育使接管率持续上升〔docs/PRACTICE-RECORD.md:L12〕。
- 三层赢法：L0 快／L1 冒充（Turing 模仿游戏＝车道准入测试）〔docs/DESIGN.md:L11〕／L2 回答更好（Searle 反转：云端才是本地世界的中文屋）〔docs/DESIGN.md:L12〕。
- 北极星 5 指标全部外部化 ledger 落盘（takeover/local_win/impersonation/latency/adoption——adoption＝防 Goodheart 锚：骗不过真实采纳）〔docs/DESIGN.md:L14-19〕。
- 纪律：云端唯一出口＝智谱 coding plan（红线）〔docs/DESIGN.md:L124〕；freeze 窗不跑重活、GPU 一卡一线登记 GPU-COORDINATION.md〔docs/DESIGN.md:L125-126〕。

## 2. 模型与引擎（用了什么、为什么）

- 端侧＝节点 .13（4×MetaX C500 64G）vLLM 容器，Qwen2.5-7B-Instruct（v0）〔docs/DESIGN.md:L57, L59〕（内网地址／registry 名见源件 L57-58）；MoE kernel hidden4096 崩溃史→端侧只用 dense〔docs/DESIGN.md:L61〕。
- 云端＝glm-5.3（重）／glm-5.3-flash（轻）按模型路由；裁判＝云端 glm-5.3 匿名 A/B、独立于端侧〔docs/DESIGN.md:L60, L38〕。
- 模型池终态：8100＝v0 基座／8101＝qwen-v5（local_facts+repo_nav auto）／8102＝qwen-v7（file_edit auto）〔PROGRESS.md:L9〕；adapters v0-v7 全存〔PROGRESS.md:L19〕。
- 教育回路＝build_sft/build_dpo→LoRA→merge→swap→eval→晋升裁决，全周期 ~7 分钟/版本（train 49s＋merge 3min＋serve 3min）〔docs/DESIGN.md:L96〕。

## 3. 关键决策

1. A+C+B 架构：A 准入阶梯（off/observe/auto 三态，最近 N 样本过阈才迁移）〔docs/DESIGN.md:L37〕＋C 竞争记账（observe 双跑盲评＋账本）〔docs/DESIGN.md:L38〕＋B 高危批准（端侧起草、云端批准才执行）〔docs/DESIGN.md:L39〕。
2. 手写 trl-free 训练栈：GAN 对离散 token 不可导＝死路→「GAN 思想＋RL 工具」；DPO 手写 loss（disable_adapter 当参考）〔PROGRESS.md:L58, L57〕。
3. 接地优先于参数量：记忆层只进端侧，v1.0 检索 0/8→v1.1（三路关键词＋特异度排序＋三文档常驻）反超首证 3/8〔PROGRESS.md:L85〕；repo_nav 文件指针接地 0/8→6/10〔PROGRESS.md:L14〕。
4. 版本晋升门＝admission 纪律复用到模型层：v3 大剂量回退被拦回滚〔PROGRESS.md:L48〕；v6/v7 held-out 下行被预注册门两次拦截、v5 保持现役〔PROGRESS.md:L16〕。
5. 可验证类用世界判分、裁判退位：file_edit 准入＝沙箱马赛 v7 20/22(90.9%) 胜 v5 19/22(86.4%) 双过 0.75 阈〔PROGRESS.md:L6〕；auto 后仍加执行护栏（烟测守门，不过即升级云端）——90.9%≠单次保证〔PROGRESS.md:L7〕。
6. 公共基准只当温度计、永不进路由/训练决策（防 Goodheart）〔docs/DESIGN.md:L118〕。
7. 记忆层、路由器、准入度量三者必须同步演化（每加一类接地就同步问路由和度量）〔PROGRESS.md:L8〕。

## 4. 结果与证据

- 首夜 73 任务：base 胜率 2%／延迟 3.3×（2583/8428ms）、memory 臂 local_facts 38%；三理论现形——L0 无条件兑现、Searle 反转成立（接地是胜率的开关）、child machine 需规模〔docs/DESIGN.md:L85-96〕。
- 版本线 v0-v4（终账 187 任务/182 判例）：冒充率 3→20→30→10→40%、胜率 2→30%；v4 local 60% 破半数；温度计 GSM8K 88/90/93/87/87、MATH 40/40/36/38/44 无遗忘〔PROGRESS.md:L42〕。
- 三车道全 auto：local_facts 胜 75%/冒充 62.5% 双过阈、takeover 1/232 破零→repo_nav 62%/62%→file_edit 90.9%；终态 takeover 5/315〔PROGRESS.md:L33, L14, L6, L9〕。
- 跷跷板（第四轮核心发现）：v7 hard 集 8/12→10/12 泛化实证，但 held-out 4→3→2 下行＝执行特化×通用手笔〔PROGRESS.md:L16〕；compact 臂负结果（短手笔救不了知识差 1/12，但延迟中位 906ms＝最快档）〔PROGRESS.md:L17〕；结论＝单模型教育到顶、双模型池成必然〔PROGRESS.md:L18〕。
- GRPO-lite（零 trl）：11 梯度组/9 退化组正确跳过（方差组才训）；难题探针 8/12→9/12、MATH 38→42〔PROGRESS.md:L23〕。
- 最大意外：云端 local_facts 幻觉（编造字段名）比拒答更常见——云端冒充不了端侧的实证来得比预期快〔PROGRESS.md:L68〕。

## 5. 坑与教训

- vllm-metax 0.11.0 LoRA 运行时原生 bug（infer_schema）→合并权重绕行〔PROGRESS.md:L69〕。
- 裁判匿名性泄漏：端侧答「根据你提供的文档」/云端答「我没有上下文」→身份可识别、冒充判定有偏〔PROGRESS.md:L51〕；旧裁判 0.5 系泄漏虚高、破门批 0/12 证伪〔PROGRESS.md:L42〕；有效性闸＝任一方 <40 字符判 invalid〔PROGRESS.md:L99〕。
- coding plan glm-5.3 默认 reasoning 吃光 max_tokens（content 空）→cloud_chat 必带 `thinking:{type:disabled}`〔PROGRESS.md:L98〕。
- 批次运行期间禁改被批次 import 的模块（语法窗＝整批秒死零落账）〔PROGRESS.md:L102〕；bash -c 内层单引号闭合事故 24 空任务行→驱动一律脚本文件〔PROGRESS.md:L51〕。
- 节点时钟慢 ~4.4h→账本时间戳一律本机〔PROGRESS.md:L94〕；docker exec 必 `bash -lc`〔PROGRESS.md:L101〕；gpu-memory-utilization 0.30 对 7B+16k 不够→0.45〔PROGRESS.md:L100〕。
- L0×L1 张力：风格教学答案长度 321→665 字（+107%）、延迟优势 3.2×→1.0×——「写得像」的代价是「变慢」〔PROGRESS.md:L25, L34〕。

## 6. 可复用资产

- imp/ 八模块（router/judge/memory/admission/ledger 等）＋scripts 训练全家桶（train_lora/dpo/grpo、build_sft/dpo、bestofn、exec_reward、bench_public）〔PROGRESS.md:L80, L57〕。
- 语料池 266 任务账本（四轮收割 96+ 云答 SFT 池）〔PROGRESS.md:L26〕。
- 车道迁移三步模式「接地修复→窗口过阈→判官开门」钉版可复制〔PROGRESS.md:L14〕。
- 规律候选三条：风格先于实质收敛（蒸馏早期信号）；失败模式阶梯（批发幻觉→零售失真＝教育进度仪表）；版本晋升门防「教育必进步」幻觉〔docs/PRACTICE-RECORD.md:L85〕。
- 盲评裁判三件套（盲评＋匿名＋理由）＝「本系统最被低估的组件」值得复用〔PROGRESS.md:L71〕；exec_reward 沙箱可直接当 reward function〔docs/GRPO-NEXT.md:L7〕。

## 7. 未决与边界

- v8（GRPO＋replay）两说：PR「训练中，结果未见」〔docs/PRACTICE-RECORD.md:L3〕 vs PROGRESS「未做——下轮主菜」〔PROGRESS.md:L10〕——共同事实＝结果未见；判据已预注册（held-out ≥4/10 且 exec ≥9/12→通吃）〔docs/PRACTICE-RECORD.md:L5〕。
- 台账小矛盾：v0 冒充率 3%（PROGRESS 终账）〔PROGRESS.md:L42〕 vs 5%（DESIGN 两表）〔docs/DESIGN.md:L89, L106〕——采信 PROGRESS（更新）。
- general 类天花板：五版本 general 胜率恒 0；若永不迁移→「本地专家＋云端通才」双活架构＝合理终态〔docs/PRACTICE-RECORD.md:L51〕。
- 裁判校准空白：胜率依赖单一裁判、与人类一致率未测〔docs/PRACTICE-RECORD.md:L27〕；冒充率爬升未做风格/实质分解〔docs/PRACTICE-RECORD.md:L28〕。
- 准入检验功效：N=8 在 p=0.5 处 95% CI ±35pp——门槛实际很松（诚实记录）〔docs/PRACTICE-RECORD.md:L54〕。
- 真 GRPO 首战目标 file_edit、当前首候选即中率 10/12〔docs/GRPO-NEXT.md:L9-10〕。
