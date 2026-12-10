# P4b · ZJU-REAL GUI-Agent 训练与评测线（前沿模式卡）

> 状态：已完成。任务书：`projects/PROMPT-p4b.md`。
> 证据口径三档：深读档=源码行号锚（亲自 Read/grep 核实）；文档档=README 级（标 `(README)`）；基准档=README 行锚。

## 0. 头部：这条线构成什么图景

浙大 ZJU-REAL 组（联合百度/阿里/蚂蚁/美团）把「agent 该怎么练」拆成流水线上的可替换件，GUI agent 是最重要的产品线。整条线是一台四冲程发动机：

- **骨架（verl-agent）**：全族训练仓共享同一套多轮 RL 骨架（rollout loop / environments 包 / GiGPO）。对拍实证：`ClawGUI/clawgui-rl/gigpo/core_gigpo.py` 与 `Agent-G2/gigpo/core_gigpo.py` 逐字节相同（md5），decision-agents 同形。骨架不变，换零件发论文。
- **信用分配（曲轴）**：outcome reward → 步级信号的四条路线——GiGPO 锚态分组、BEACON 里程碑切段、GraphGPO 图距离、decision-agents 的 Teacher 打分。
- **探索引导与蒸馏（进排气）**：Agent-G2 的 GMSV 高斯调度管"开局喂多少专家示范"；SDAR/Relay-OPD/PaperGym 管"在线把强者行为蒸进策略"；SkillZero→AgentOPSD 管技能从上下文迁进权重。
- **评测与部署（飞轮）**：ClawGUI 把训练动作/评测判分/部署执行通道（Shizuku）锁进同一契约；Awesome-GUI-Agents 维护领域地图；自建基准把"模型还不会什么"钉成考题，考题反推下一篇论文。

读法：ClawGUI 为经（贯通训练→评测→部署）、Agent-G2 为纬（机制密度峰值）、decision-agents 收尾。

### 覆盖清单

- 深读档（3）：ClawGUI（d990d3e）、Agent-G2（e065918）、decision-agents（824b394）
- 文档档（15）：SkillZero、SDAR、BEACON、GUI-RCPO、EasySteer、Relay-OPD、TTPO、Mind-the-Gap、Self-Braking-Tuning、TimeHC-RL、InftyThink、SpatialEvo、SpatialLadder、PaperGym、Code-A1
- 基准档（8）：KnowU-Bench、Awesome-GUI-Agents、ViewSpatial-Bench、OmniEmbodied、SVGenius、GSM8K-V、UI-Zoomer、GUI-G2

---

## 1. 深读档机制卡 · ClawGUI（d990d3e，1,375★）

**定位**：GUI-Agent 全栈框架——RL 训练（clawgui-rl）→ 评测（clawgui-eval）→ 部署（clawgui-agent + clawgui-app）→ 免训练技能进化（clawgui-skills），arXiv:2604.11784；端到端产物 ClawGUI-2B（MobileWorld SR 17.1 vs baseline 11.1）(README)。

### 1.1 架构分层与衔接

- 训练：clawgui-rl 基于 verl（Ray + FSDP + vLLM rollout），环境为并行 Docker Android（MobileWorld）或真机同 API；checkpoint 经 convert 转 HF 格式 (README)。
- 评测：clawgui-eval 双后端（本地 transformers / OpenAI 兼容 API），与部署同协议。
- 部署：clawgui-agent 消费同一 OpenAI 兼容 API（`ClawGUI/clawgui-agent/main.py:23,408,415`，默认 base_url 与模型 `autoglm-phone-9b`）。
- 轨迹：部署期每任务由 tracer 落成结构化 episode（截图 base64 + 模型原始输出 + 动作 + finished，`ClawGUI/clawgui-agent/phone_agent/agent.py:700-707`）——部署→训练的反哺通道。

**衔接物就三样：OpenAI 兼容模型服务、episode 轨迹、技能包目录（skill_store）。**

### 1.2 部署期 agent loop（clawgui-agent）

每步（`ClawGUI/clawgui-agent/phone_agent/agent.py:357-723` `_execute_step`）：截图+当前应用→组消息→调模型→解析动作→执行→记录。

- 感知：**纯截图 + 前台应用包名，无无障碍树**（`ClawGUI/clawgui-agent/phone_agent/agent.py:364-366`）；文本观测只拼 screen info（`ClawGUI/clawgui-agent/phone_agent/agent.py:456-466`）。
- 模型适配：`ModelType ∈ {AUTOGLM, UITARS, QWENVL, MAIUI, GUIOWL}` 自动探测（`ClawGUI/clawgui-agent/phone_agent/agent.py:202-218`）；非 AutoGLM 走 adapter 专用 handler（`ClawGUI/clawgui-agent/phone_agent/agent.py:107-136`）。图片历史按家族裁剪：QwenVL/GUI-Owl 留 1 张、MAI-UI 留 3 张、UI-TARS 留 5 张（`ClawGUI/clawgui-agent/phone_agent/agent.py:424-438`）——**上下文预算是部署工程的一等参数**。
- 动作空间：handlers 表 14 个键，键名照源码原样——Launch / Tap / Type / Type_Name（Type 的别名）/ Swipe / Back / Home / Double Tap / Long Press / Wait / Take_over / Note / Call_API / Interact（`ClawGUI/clawgui-agent/phone_agent/actions/handler.py:92-107`，各 handler 实现在 `:143-281`）；其中 Note、Call_API 是只返回成功的占位实现（`:266-276`），Interact 只带回「User interaction required」（`:278-281`）；坐标 0-1000 归一化（`ClawGUI/clawgui-agent/phone_agent/actions/handler.py:110`）。
- 人工确认：仅带 `message` 的 tap（发消息类）走 `confirmation_callback`，拒绝即终止（`ClawGUI/clawgui-agent/phone_agent/actions/handler.py:165-173,346-351`）；type/swipe 直接执行——确认门很窄。
- 防御解析：`parse_action` 剥 markdown 围栏、剥 `<think>/<answer>` 残留、兜底 `<tool_call>` JSON（`ClawGUI/clawgui-agent/phone_agent/actions/handler.py:357-420`）——多模型格式噪声在解析层统一吸收。
- 设备通道：`DeviceType ∈ {ADB, HDC, IOS}`（`ClawGUI/clawgui-agent/phone_agent/device_factory.py:7,15`）；iOS 走 libimobiledevice + WebDriverAgent（`ClawGUI/clawgui-agent/main.py:62-98,233-254`）；中文输入靠 ADB Keyboard（`ClawGUI/clawgui-agent/main.py:196-228`）。
- 记忆：规则式 MemoryManager（联系人/应用偏好/成功模式），首步 `build_personalized_prompt` 注入 system prompt（`ClawGUI/clawgui-agent/phone_agent/agent.py:443-448,688-694`）。
- 技能注入：首步 `skill_runtime.prepare(task, app, screenshot)` 追加到首条消息（`ClawGUI/clawgui-agent/phone_agent/agent.py:378-399`、`ClawGUI/clawgui-agent/phone_agent/skills_runtime.py:104-127`）。

### 1.3 纯手机端部署（clawgui-app，87 个 .kt）

- **执行通道=Shizuku shell，不是无障碍服务**：Manifest 无任何 AccessibilityService；权限=INTERNET + Shizuku API_V23 + 前台服务(specialUse) + 悬浮窗 + QUERY_ALL_PACKAGES + CAMERA/RECORD_AUDIO（`ClawGUI/clawgui-app/app/src/main/AndroidManifest.xml:5-23,78-85`）。动作靠 UserService（AIDL `IShellService`）跑 `input tap/swipe`、`screencap`（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/shizuku/DeviceController.kt:29-37,54-63,169-185`）；特权按 Shizuku uid 分 ADB/ROOT（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/shizuku/DeviceController.kt:109-123`）。
- 中文输入三级降级：自家 IME（`ClawNgIME`）广播→剪贴板粘贴→`input text`（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/shizuku/DeviceController.kt:194-205`）。
- 双 agent：BrainRuntime 对话/规划（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/llm/BrainRuntime.kt:19-77`）+ PhoneAgent 屏幕/动作（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/phone/PhoneAgent.kt:35-413`）。
- `<plan>` 协议：模型可输出 `<plan>{"ops":[...]}`（init/update/insert_after/remove 四种编辑）；**坏块不致命、计划 UI 纯装饰、永不阻塞执行**（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/phone/PlanProtocol.kt:14-36`）；`checkStuck()` 用动作指纹检测死循环（`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/phone/PhoneAgent.kt:349-397`）。

### 1.4 训练核心（clawgui-rl）

- 环境接口：`reset/step` 返回观测三元组 `{'text','image','anchor'}`——**anchor 是去掉历史/hint 的裸观测，专为 GiGPO 锚态分组准备**（`ClawGUI/clawgui-rl/agent_system/environments/base.py:48-97`）；success 默认看末步 `info['won']`（`ClawGUI/clawgui-rl/agent_system/environments/base.py:114-145`）。
- MobileWorld：HTTP 服务化——`POST /step`（30/60/90s 三级重试），**只在 answer/terminate/max_step 才调 `GET /task/eval` 判分**，其余步 reward=0（`ClawGUI/clawgui-rl/agent_system/environments/env_package/mobileworld/envs.py:431-530`）；备援服务器轮换（`ClawGUI/clawgui-rl/agent_system/environments/env_package/mobileworld/envs.py:126`）。
- rollout：`vanilla_multi_turn_loop` 每步 vLLM 生成→`envs.step(text_actions)`；同任务 n 条共享 `uid`（episode 组），每条另有 `traj_uid`（`ClawGUI/clawgui-rl/agent_system/multi_turn_rollout/rollout_loop.py:372-387`）。
- **GiGPO advantage**（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py`）：episode 级按任务组均值归一（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py:174-240`）；锚态分组把 anchor 相同（`to_hashable` 精确或 `SequenceMatcher`≥0.95 相似）的步聚子组（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py:243-331`）；子组内折扣回报再归一（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py:87-132,334-384`）；合成 `A = A_episode + step_advantage_w·A_step`（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py:138-171`）——**不用 critic 拿到步级信用分配，代价是同任务必须并行采样 n 份**。
- **PRM 步级判分**：VLM-as-judge 看动作前后截图（前图按动作坐标画红点）+ 近 5 步历史，出 0/1 分；API 失败乐观兜底=1（`ClawGUI/clawgui-rl/agent_system/environments/env_package/mobileworld/judge.py:221-320`）。
- 观测构造按模型分派（GUI-Owl/MAI-UI 专用路径、老图按 `history_length` 隐藏，`ClawGUI/clawgui-rl/agent_system/environments/env_manager.py:694-780,501`（`_hide_history_images`））——训练期上下文构造与部署期 adapter 同构。

### 1.5 评测（clawgui-eval）

三段管线 Infer→Judge→Metric (README)：inference/ 12 个 per-model inferencer（`INFERENCER_REGISTRY` 12 项，`ClawGUI/clawgui-eval/inference/__init__.py:18-31`）；**judge 是规则不是模型**——grounding 判"预测点落进 GT bbox"（`ClawGUI/clawgui-eval/judge/grounding_judge.py:426-441` 的 `x1<=x<=x2 and y1<=y<=y2`），AndroidControl 按 click 点/text F1/scroll 方向匹配（`ClawGUI/clawgui-eval/judge/androidcontrol_judge.py:20-65,407-434`），grounding 侧 9 个 `*_parse` 解析函数（`ClawGUI/clawgui-eval/judge/grounding_judge.py:13-443`）+ 按模型分派（`ClawGUI/clawgui-eval/judge/grounding_judge.py:400-424`，guiowl15 复用 qwen3vl 解析、uivenus 复用 guig2 解析，支持表 11 个模型、不含 gemini）；metric 按 platform/group/application/text-icon 切片（`ClawGUI/clawgui-eval/metric/screenspotpro_metric.py:85-181`）。6 基准（ScreenSpot-Pro/V2、UIVision、MMBench-GUI、OSWorld-G、AndroidControl），官方结果复现率 95.8% (README)。

### 1.6 技能包（clawgui-skills）

- 格式：`skill_store/<slug>/meta_info.json + docs/{plan,backup,recover}.md + failure_examples/ + versions/ + edits.jsonl + runs.jsonl`（`ClawGUI/clawgui-skills/clawgui_skills/package.py:13-21`）。
- 检索：metadata-first，标签召回为主，低于阈值 0.35 不注入（`ClawGUI/clawgui-skills/clawgui_skills/retriever.py:38-97`）；注入预算 6000 字符、只取 top-1 (README)。
- 进化：失败后隔离 verifier 诊断，`refine` 把诊断映射为定向文件编辑（分 plan/grounding/recovery 三类，`ClawGUI/clawgui-skills/clawgui_skills/evolution.py:33,141,165-215`）；有修订立即重试整个任务（`ClawGUI/clawgui-agent/phone_agent/agent.py:347-354`，最多 2 次，`ClawGUI/clawgui-agent/main.py:555-559`）。四模式 off/trace/reuse/evolve，默认 off (README)。

### 1.7 与本线其他仓的关系

`ClawGUI/clawgui-rl/gigpo/core_gigpo.py` 与 Agent-G2、decision-agents 同源（verl-agent/NTU，Apache-2.0 头 `ClawGUI/clawgui-rl/gigpo/core_gigpo.py:1-14`）——**这一族仓共享同一套多轮 RL 骨架，ClawGUI 是把它装进手机 GUI 环境的那个**。部署壳建立在 HKUDS nanobot（12+ 聊天平台桥）之上（README 致谢链）。

## 2. 深读档机制卡 · Agent-G2（e065918，110★）

**定位**：EMNLP 2026 Main「Gaussian Guidance for Agentic Reinforcement Learning」（arXiv:2608.23318）。解决**长程 agentic RL 奖励稀疏**：hint-based RL 在 rollout 前重放专家轨迹前缀，让策略从更接近成功的状态出发；关键是"引导深度"（留多少前缀）。已有方法把它当确定性标量（全局调度或逐样本探针），G2 把有用深度建模成一个带——每任务从 N(μ,σ) 采样，μ/σ 从已采 rollout 统计**在线估计**，零探针开销。主结果：ALFWorld 95.3%/98.4%（Qwen2.5-1.5B/7B）、WebShop 92.3 (README)。

### 2.1 与 ClawGUI 的同构关系

`Agent-G2/gigpo/core_gigpo.py` 与 ClawGUI 的**逐字节相同**（md5 对拍）；`agent_system/{environments,memory,reward_manager,multi_turn_rollout}` 同构，diff 只是分支增量——G2 加 `SimpleMemory.store_selected`（前缀只重放给子集环境，`Agent-G2/agent_system/memory/memory.py:58-68`），ClawGUI 加 `MobileWorldMemory`（多模态记忆）。**「这一族仓复用同一套多轮 RL 骨架（verl-agent）」成立**。环境差异：G2 是 alfworld/appworld/gym_cards/search/sokoban/webshop **纯文本环境**（`Agent-G2/agent_system/environments/env_package/` 下六个包目录：alfworld / appworld / gym_cards / search / sokoban / webshop；ALFWorld 的文本观测模板在 `Agent-G2/agent_system/environments/env_manager.py:282-300`）——骨架的"文本生态位 + hint 调度研究田"。

### 2.2 多轮 rollout 与前缀重放（hint 的物理实现）

- **前缀不是塞进 prompt 的文本，是把专家动作真在环境里执行到指定步**：`replay_prefix_plans` 取 `plan.prefix_actions[step_idx]` 调 `envs.step_selected(...)` 快进环境状态（`Agent-G2/agent_system/environments/env_manager.py:173-252`）；期间顺带收 SFT 对与 anchor 记录（`Agent-G2/agent_system/environments/env_manager.py:216-221,250`）。策略从快进后的状态继续 on-policy。
- rollout loop 注册 8 种前缀 runtime 且互斥（`Agent-G2/agent_system/multi_turn_rollout/rollout_loop.py:60-123`：8 个 `enable` 开关在 `:60-67`，同启两个在 `:82-83` 直接 raise「Only one prefix runtime can be enabled」，随后按开关挂 runtime `:84-123`）：gmsv/binary_search/enumerate_hint/cosine_hint/liner_hint/fix_step_hint/fix_acc_hint/trapo。ClawGUI 自己的 loop 里没有这套前缀 runtime（`ClawGUI/clawgui-rl/agent_system/multi_turn_rollout/rollout_loop.py` 全文 0 处 `gmsv`/`trapo`/`prefix_runtime`，G2 同名文件 63 处）。
- 训练挂钩：trainer 在算 advantage 前调 `prefix_runtime.update_after_train_batch(...)` 刷新调度（`Agent-G2/verl/trainer/ppo/ray_trainer.py:1282-1285`）；另有 invalid action penalty（`Agent-G2/verl/trainer/ppo/ray_trainer.py:1287-1292`）。
- 奖励：`EpisodeRewardManager`——有 rm_scores 直接用，否则按 episode 成功填零奖励张量（`Agent-G2/agent_system/reward_manager/episode.py:28-40`）；终局信号经 `episode_rewards` 进 GMSV（`Agent-G2/gmsv/alfworld.py:470`）。

### 2.3 GiGPO（同 ClawGUI，简述）

同 §1.4 不赘；文本环境的 anchor=裸文本观测，`SequenceMatcher`≥0.95 近似匹配开口子（`Agent-G2/gigpo/core_gigpo.py:72-85`）。

### 2.4 GMSV 核心：高斯调度的数学

难度组 k 按专家轨迹长度分 5 组（分界点组合搜索，`Agent-G2/gmsv/alfworld.py:71-124`）：

- **中心**：`μ_k = clip(μ_global + λ·(0.5 − A_k), 0, 1)`，A_k=组成功率 EMA（`Agent-G2/gmsv/alfworld.py:294-297`）——组低于 0.5 就加深引导；
- **展宽**：`σ_k = max(σ_min, γ·V_k)`，V_k=组内成功率方差 EMA（α=0.2）（`Agent-G2/gmsv/alfworld.py:288-292,422-439`；代码默认 `sigma_mode="fixed_sigma"`、恒为 0.25，`max(σ_min, γ·V_k)` 只在 `dynamic_sigma` 下生效，论文训练脚本显式设了它——`Agent-G2/examples/gmsv_trainer/run_alfworld.sh:65`、`Agent-G2/examples/gmsv_trainer/run_webshop.sh:68`）——组内越分化探索带越宽；
- **采样**：`ratio ~ N(μ_k, σ_k)` 截断 [0, max_length]（`Agent-G2/gmsv/alfworld.py:299-305`）；
- **全局自整定**：批成功率 <0.4 则 μ_global += 0.1、>0.6 则 −= 0.1（带状控制器，`Agent-G2/gmsv/alfworld.py:441-456`）；
- **更新时机**：只用终局 episode 奖励（`Agent-G2/gmsv/alfworld.py:458-537`）——同一批终端奖励既更新策略又更新引导分布；
- **持久化**：μ_global+scoreboard 存 checkpoint 可续训（`Agent-G2/gmsv/alfworld.py:323-412`）。

### 2.5 六个 hint 目录：调度器全家福

| 目录 | 深度策略 | 锚 |
|---|---|---|
| `liner_hint` | 线性退火 start→end | `Agent-G2/liner_hint/alfworld.py:271-289` |
| `cosine_hint` | 余弦退火（同结构） | `Agent-G2/cosine_hint/alfworld.py` |
| `fix_step_hint` / `fix_acc_hint` | 固定步数 / 目标准确率阈值递增 | `Agent-G2/fix_acc_hint/alfworld.py:163-173` |
| `binary_search` / `enumerate_hint` | 探针式二分 / 枚举（要额外 rollout） | `Agent-G2/binary_search/search.py:28-49,119-153` |
| `stephint/` | StepHint 论文复现 | `Agent-G2/stephint/patch.py` |

**liner/cosine 是全局时间表，fix_* 是常数或阈值，binary/enumerate 要探针 rollout，gmsv 用已采 rollout 的在线统计做到每任务高斯采样且零探针**。

### 2.6 trapo 与 recipe

`Agent-G2/trapo/runtime.py` 复用 GMSV 的专家库，但前缀长度来自 **micro-group 控制器**——把一个 rollout 大组切成微组、每组不同 ratio 并行探索（`Agent-G2/trapo/runtime.py:52-60,132-146`）；`Agent-G2/trapo/search.py` 提供按索引选环境的 step/reset/replay 三件套（`Agent-G2/trapo/search.py:28-94`）。**同一 batch 内并行试验多个引导深度，用组内成功率验证哪个好。**

`Agent-G2/recipe/{dapo,hgpo,prime,r1,spin,sppo}` 每目录=core_x.py+env_manager+trainer+脚本一套自足插件。hgpo 是 G2 独有 recipe：Hierarchy-of-Groups（ICLR 2026）——按历史上下文把状态分进多层级的组、自适应权重聚合各层 advantage（`Agent-G2/recipe/hgpo/README.md`、`Agent-G2/recipe/hgpo/core_hgpo.py:66-99`）。

### 2.7 与本线其他仓的关系

README Citation 把 Skill0/SDAR 列为姊妹工作；对 ClawGUI 共享骨架、G2 留在文本环境，对 decision-agents 见 §3.4。

## 3. 深读档机制卡 · decision-agents（824b394，50★）

**定位**：「Actor, Judge, or Teacher? Understanding Decision Models in Long-Horizon Agents」（arXiv:2611.17167，浙大×百度）。研究**带类型输出的决策模型**的三种用法：(a) **Actor** 从合法候选选下一动作；(b) **Judge** 给轨迹打分（Value=会不会成 / Progress=步有没有贡献 × Prefix=只见前缀 / Hindsight=见全轨迹，2×2）；(c) **Teacher** 给 RL rollout 逐步打分、组中心化增强 GRPO。核心发现：**演不好的决策模型可以教得好**——Hindsight 评判能看见"行动必须预判的后果"；问"任务会不会成"导致轨迹内分数趋同，问"每步有没有贡献"才分开好坏步。主结果：JEV 当 Teacher 把 Qwen2.5-1.5B 从 GRPO 72.8% 提到 82.9%（ALFWorld）、56.8%→71.4%（WebShop）(README Abstract/Findings)。

### 3.1 类型化输出与三种用法的入口

- **类型契约**（`decision-agents/decision_model/types.py`，670 行 frozen dataclass）：`AnswerSpec`=kind+scale+choices（`decision-agents/decision_model/types.py:349-378`）——choice（actor，选项=环境可执行命令）与 score（judge/teacher，[0,1]）；`DecisionRequest` 的 request_id 由四段百分号转义拼成、单射可逆（`decision-agents/decision_model/types.py:466-553,556-563`）；`DecisionResult` 显式 ok/error，**失败绝不落成 0 分**（`decision-agents/decision_model/types.py:586-604`）。
- **Actor**（`decision-agents/decision_model/actor.py:53-105`）：候选必须是 snapshot 已捕获的可执行命令（越权即 error，`decision-agents/decision_model/actor.py:68-70`）；返回精确命令串或显式失败，从不兜底（docstring `decision-agents/decision_model/actor.py:31-37`）。
- **Judge**（`decision-agents/decision_model/judge.py`）：`expand_positions` 是唯一展开点——all_steps/all_boundaries/single/trajectory（`decision-agents/decision_model/judge.py:39-84`）；`EvaluationBatch` 聚合并分离 ok/failure（`decision-agents/decision_model/judge.py:151-206`）。
- **Runner**（`decision-agents/decision_model/runner.py:66-114`）：`run_episode(env, actor)` 最小闭环——环境只需 `reset/step(action)→EnvironmentStep{observation,candidates,reward,done}`；错误即停。
- **Runtime**（`decision-agents/decision_model/runtime.py:36-60`）：有界并发（4 线程）+ LRU 结果缓存 + opt-in JSONL 归档（不记 header/密钥）。
- 模型后端：原生 `/decisions` 协议（typed answers，`decision-agents/decision_model/models/decisions_api.py:64-196`）＋ prompted ＋ constrained ＋ fake 四类。

### 3.2 Teacher：组中心 advantage 桥进 GRPO

`decision-agents/decision_model/training/bridge.py:109-137` TrainingBridge：`enabled_for` 门=`adv_estimator=="grpo"`——**只增强 GRPO，不碰 GiGPO 的步级机制**；`score_rollout` 在组过滤之前打分。`decision-agents/decision_model/advantage/group_centered.py:25-79`：同 `uid`（同任务组）内成功且有效的行取均值、逐行减均值（无 std 缩放）——**把 teacher 分数变成组内相对分**再并进 outcome advantage；`decision-agents/decision_model/advantage/direct.py` 是直通版。registry 把 advantage/模型/提示全做成可插拔注册件（`decision-agents/decision_model/registry.py`、`decision-agents/decision_model/advantage/group_centered.py:82`）。

### 3.3 GraphGPO：更进一步的信用分配

`decision-agents/recipe/GraphGPO/`（arXiv:2605.26684，第三方 recipe）：把 rollout 状态转移建成图，从 goal 反向 Dijkstra 算每个观测态距离 d，**步回报 = 10×γ^d**（γ 默认 0.10，远陡于 GiGPO 的 0.95）；可选 normalize_distance 改奖励"距离缩短量"；态合并用文本相似度≥0.95（`decision-agents/recipe/GraphGPO/README.md`）。**GiGPO 的"同态分组"升级为"图上距离回报"。**

### 3.4 与 Agent-G2 是否同形：是，且分叉点清晰

gigpo 与 G2 **逐字节相同**（md5）；`agent_system/` 完全同形（同六环境包）。rollout_loop diff 输出 870 行（增删 822 行、32 个 hunk），方向说明分叉：decision-agents 的 loop **没有** G2 的 8 个前缀 runtime，只多一个 `decision_bridge` 参数（`decision-agents/agent_system/multi_turn_rollout/rollout_loop.py:30-42` vs `Agent-G2/agent_system/multi_turn_rollout/rollout_loop.py:30-58`）；memory 少 `store_selected`。**两仓都从同一上游（verl-agent）独立分叉、共享骨架，各挂各的扩展点——G2 挂前缀引导调度，decision-agents 挂决策模型桥。**

### 3.5 与本线其他仓的关系

ClawGUI 的 PRM（VLM 步级 0/1）正是 Judge/Teacher 的 GUI 特例，本仓把它抽象成系统研究（问题形式/上下文/聚合哪个最好）；对 G2：G2 管探索起点，本仓管信用分配。

## 4. 文档档速写（15 仓，README 级证据）

**训练目标类**

- **SkillZero**（391★，arXiv:2604.02268）：SKILL0——技能以 in-context 形式注入上下文做 RL，把外部技能库逐步内化进策略 (README)。目录与深读三仓同形；News 栏即族谱：Skill0→Skill1→SDAR→OPID→SEED→SkillRise→AgentOPSD (README News)。
- **SDAR**（382★，arXiv:2605.15155+RetireOPD 2609.20784）：Self-Distilled Agentic RL with **gating**——同一策略在"检索技能参考（学生态）/自主行动（RL 态）"间门控切换 (README)。自称首个统一 Agentic RL 与 OP(S)D 的开源代码基，README 列 21 个衍生工作——OPSD 小家族都从这份代码长出。
- **BEACON**（56★，arXiv:2605.06078）：Milestone-Guided——环境定义的里程碑指示器 Φ 把轨迹切段，段内塑形 r_t=R_ms·γ^(t_k−t)，双层优势 A=A_traj+λ·A_seg（单一超参跨环境）(README Method)。ALFWorld-Long 92.9% vs GRPO 53.5% (README)。与 GiGPO 同一问题空间：BEACON 用环境里程碑、GiGPO 用锚态分组。核心在 `migpo/`。
- **Relay-OPD**（63★，arXiv:2607.26057）：修 on-policy 蒸馏的**前缀失败**——label-free 换手触发器（teacher top-1 是反思 token 而学生 top-K 没有），teacher 接力 L 段再交还（预算 M,L）；单投机解码引擎（学生 draft/teacher target），学生连 relay token 一起学 (README)。+5.73% over OPD，轨迹长度砍半。G2 前缀引导的蒸馏侧对偶。
- **TTPO**（75★，arXiv:2608.27448）：label-free **test-time** policy optimization——非对称目标：一致 rollouts 蒸馏、不一致里对"自信错误"分组 RL 惩罚；直接在无标签测试题上训练 (README)。
- **Code-A1**（39★，arXiv:2603.15611）：对抗共演化——Code LLM 与 Test LLM 目标相反地联合 RL；Test LLM 白盒看候选实现生成针对性对抗测试（避免自博弈 self-collusion），Mistake Book 回放历史失败，复合奖励平衡有效性与难度 (README)。**把验证者本身变成被训练的对手。**
- **PaperGym**（75★，arXiv:2608.31119）：从论文抽取评审 rubric 一份用两次——先当自蒸馏 teacher 的特权上下文、再当 GRPO 奖励（teach–explore）(README)。20k 实例，criterion 泄漏率 3.7%（低 3-9 倍）；Qwen3-8B 在 ResearchQA 73.48 超 Kimi K2.6 (README)。**专家评分表=环境的奖励函数。**

**推理期行为类**

- **GUI-RCPO**（70★，AAAI 2026，arXiv:2508.05615）：GUI-RC 对多次采样定位做空间投票找共识区域（零训练 +2-3%）；GUI-RCPO 把区域一致性转成自监督奖励，无标签测试时 RL 再 +4-5% (README)。**grounding 置信度可从采样一致性免费挖出。**
- **EasySteer**（319★，EMNLP 2026 Demo，arXiv:2509.25175）：vLLM fork 上的统一 steering——推理期往隐状态加 steering vector 改行为不动权重，连续批处理/CUDA graph 兼容，快 10.8-22.3× (README)。组件：vllm-steer 引擎+8 域预计算向量+OpenAI 兼容 steering API (README Components)。**权重/上下文之外的第三条行为控制通道。**
- **Self-Braking-Tuning**（56★，NeurIPS 2025，arXiv:2505.14604）：专用数据构造+训练让 LRM 自发终止冗余推理，不靠外部控制 (README)。数据构造框架可套用任何长链数据——对手机端 agent 即步数预算意识。

**数据与上下文类**

- **Mind-the-Gap**（46★，NeurIPS 2025，arXiv:2505.14684）：CoT 的 Thought Leap（专家省略"显然"步骤的断链）——Bridge 任务自动检测补全；ScaleQM+ + CoT-Bridge 模型；bridged 数据提升推理与 RL 冷启动 (README)。**蒸馏源轨迹同样有动作级 leap。**
- **InftyThink**（59★，ICLR 2026，arXiv:2503.06692）：单体长推理切成多段短推理+段间摘要维持连贯（人类工作记忆式），压二次复杂度；附数据重构管线 (README)。与 ClawGUI 裁剪图片历史同属"上下文预算-记忆压缩"问题空间。

**领域能力类（空间智能一线）**

- **SpatialEvo**（89★，arXiv:2604.14144）：首个 3D 空间推理自演化框架——**DGE 把无标注 3D 资产（点云+位姿）程序化解析成零噪声在线奖励**，16 类任务；单模型轮流当 Questioner/Solver，按历史正确率采样弱项（自动课程）(README)。**确定性环境即完美奖励，绕开模型投票伪标签。**
- **SpatialLadder**（105★，ICLR 2026，arXiv:2510.08531）：三阶渐进——物体定位（感知）→多维空间任务（理解）→可验证奖励 RL（推理）；SpatialLadder-26k+SPBench；3B 平均 +23.4% 超 GPT-4o 20.8% (README Abstract)。监督渐进课程，与 SpatialEvo 的自演化课程互补。
- **TimeHC-RL**（48★，arXiv:2505.24500）：Temporal-aware Hierarchical Cognitive RL for Social Intelligence（时间感知分层认知 RL）(README 标题)。README 仅标题/作者/结果图（论文仓，见勘误 #5）。

## 5. 基准档表（8 仓）

| 基准/仓 | 评什么 | 规模 | 打分方式 | 锚 |
|---|---|---|---|---|
| **KnowU-Bench** | 个性化+主动性 mobile agent：隐藏 profile 推断（profile 锁定只给日志）、多轮澄清、何时行动/求确认/沉默并尊重拒绝 | 23 app（基准口径；README 第 92 行称本 checkout 的任务注册表实际引用 17 个 app 标识）、192 任务（42 通用+86 个性化+64 主动）、9 内置 agent | 程序化验证（文本答案+DB+本地存储+回调）+LLM-as-Judge+LLM 用户模拟器 | `KnowU-Bench/README.md:63-64,85-92` |
| **ViewSpatial-Bench** | 多视角空间定位：egocentric（相机）vs allocentric（画面中人），5 类任务 | 5,700+ QA、1,000+ 3D 场景（ScanNet+COCO） | 准确率；GPT-4o 34.98% 仅略高于"随机"26.33% | `ViewSpatial-Bench/README.md:20,32` |
| **OmniEmbodied/EAR-Bench** | 具身推理：物理属性→动作、工具动态获取（无预定义工具集）、隐式协作 | 1,500 场景；另发 1,982 专家 SFT 轨迹 | 成功率分层：显式指令 85-96% vs 工具推理 56-85% vs 隐式协作 63-85%；复合任务失败 >50% | `OmniEmbodied/README.md:26-27,32` |
| **SVGenius** | SVG 理解/编辑/生成三阶 | 24 域、8 任务类、18 指标、22 模型 | 复杂度分层（Easy/Medium/Hard）多指标 | `SVGenius/README.md:24` |
| **GSM8K-V** | 多图像视觉数学：与文本 GSM8K 同题跨模态对照 | 1,319 题/5,343 图 | 准确率：Gemini-2.5-Pro 文本 95.22% vs 视觉 46.93% | `GSM8K-V/README.md:61` |
| **UI-Zoomer** | （方法仓）grounding 测试时自适应放大 | 评测于 ScreenSpot-Pro/v2、UI-Vision | training-free：共识+token 置信度门控、方差分解定 crop；+13.4%/+4.2%/+10.3% | `UI-Zoomer/README.md:39,100` |
| **GUI-G2** | （方法仓）grounding 高斯密集奖励 | GUI-G2-3B/7B（inclusionAI） | Gaussian Point+Coverage Reward、自适应方差；平滑梯度优于二值奖励 | `GUI-G2/README.md:80-89` |
| **Awesome-GUI-Agents** | 清单仓：全领域分类法 | 主清单+每周清单+AAAI26/ICLR26 收录分析 | 不打分；分类法见下 | `Awesome-GUI-Agents/README.md:108` |

**Awesome 分类法**：四模块 = **perception / exploration / planning / interaction**（`Awesome-GUI-Agents/README.md:108`）；paper list 另按前沿主题设节：R1-Style、Online RL、Reward Model、World Model、Memory、Test-Scaling 等（`Awesome-GUI-Agents/README.md:116-512`）——这个组把"领域地图"本身当研究资产维护。

**GUI-G2 与 ClawGUI 的 arXiv 同号核实（任务书点名项）**：**不是同一工作的项目主页**。GUI-G2 是独立论文 arXiv:2507.15846（badge `GUI-G2/README.md:10-12`）；README 里的 2604.11784 是 News 区 2026-04-15 对同组后续工作 ClawGUI 的交叉宣传（`GUI-G2/README.md:32`）。另注意 **GUI-G2（grounding 奖励）≠ Agent-G2（hint 引导 RL）**，仅同组同"高斯"审美。

## 6. 前沿版图：按能力维度归并

**(a) 多轮信用分配**：公共问题=outcome 一刀切、好步被终局连坐。四条解法：GiGPO 锚态分组（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py:138-240`）、BEACON 里程碑切段 (README)、GraphGPO 图距离（`decision-agents/recipe/GraphGPO/README.md`）、Teacher 逐步打分组中心化（`decision-agents/decision_model/training/bridge.py:109-137`）。信息源从轨迹结构走向外部评判者；ClawGUI PRM 是 GUI 合体（`ClawGUI/clawgui-rl/agent_system/environments/env_package/mobileworld/judge.py:221-320`）。

**(b) 自蒸馏与门控**：SDAR 门控是母题 (README)；Relay-OPD 接力蒸馏、PaperGym teach–explore (README)；G2 前缀重放顺带收 SFT 对（`Agent-G2/agent_system/environments/env_manager.py:173-300`）。趋势：蒸馏从离线阶段变成**在线交织在 RL rollout 里的运行时机制**。

**(c) 技能内化**：SkillZero 起，经 SDAR/OPID/SEED/SkillRise/AgentOPSD 演化；ClawGUI 把同型机制带上部署端（training-free 技能包+失败后诊断修订，`ClawGUI/clawgui-agent/phone_agent/skills_runtime.py`）。技能从"训练期脚手架"变成"部署期常驻资产+在线进化"。

**(d) 探索引导（hint 即上下文工程）**：GMSV 高斯调度引导深度（`Agent-G2/gmsv/alfworld.py:288-340`），liner/cosine/fix_*/binary/enumerate/TRAPO 各是一种引导曲线。本质是**把 curriculum 从数据侧搬到上下文侧：不动权重不动环境，只动"开局看多少专家示范"**。GUI-RCPO/UI-Zoomer 的采样一致性是同哲学的推理期化身。

**(e) 测试时自提升**：GUI-RCPO（一致性→自监督奖励→无标签测试时 RL）、TTPO（非对称目标）、UI-Zoomer（共识门控放大）(README)。与 (d) 的区别：(d) 花算力换精度，(e) 花算力换**权重更新**。

**(f) 空间与具身**：SpatialEvo（DGE 零噪声奖励）、SpatialLadder（三阶课程）；ViewSpatial/GSM8K-V/SVGenius/EAR-Bench 四条评测线钉住视角转换/多图推理/矢量理解/具身协作 (README)。grounding 不只是 bbox——ClawGUI 的 anchor 观测通道（`ClawGUI/clawgui-rl/agent_system/environments/base.py`）是 GUI RL 里的接口位。

**(g) 训练-部署全链工程**：ClawGUI 独挑——训练动作/部署解析/评测判分同构；KnowU-Bench 把评测从"任务完成"推到"懂不懂用户" (README)。

## 7. 横向对照表：深读三仓 × D1-D14

| 维度 | ClawGUI | Agent-G2 | decision-agents |
|---|---|---|---|
| D1 定位 | 全栈：训练+评测+部署（手机） | 多轮 RL：hint 引导调度 | 决策模型三用法对照 |
| D2 模型推理 | per-model adapter+图片历史裁剪 `ClawGUI/clawgui-agent/phone_agent/agent.py:424-438` | verl hybrid engine（FSDP+vLLM） | 后端可插拔（/decisions、prompted、constrained）`decision-agents/decision_model/models/decisions_api.py:64-120` |
| D3 Loop | 部署 `_execute_step` `ClawGUI/clawgui-agent/phone_agent/agent.py:357-723`；训练 vanilla loop `ClawGUI/clawgui-rl/agent_system/multi_turn_rollout/rollout_loop.py:346-470` | +8 前缀 runtime 互斥 `Agent-G2/agent_system/multi_turn_rollout/rollout_loop.py:45-123` | run_episode `decision-agents/decision_model/runner.py:66-114`+decision_bridge `decision-agents/agent_system/multi_turn_rollout/rollout_loop.py:30-42` |
| D4 工具层 | 动作空间+防御解析 `ClawGUI/clawgui-agent/phone_agent/actions/handler.py:143-281`；Shizuku 通道 `ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/shizuku/DeviceController.kt:29-37` | 六环境包即工具 | 候选必须属环境可执行集 `decision-agents/decision_model/actor.py:68-70` |
| D5 记忆 | MobileWorldMemory+图片预算裁剪 `ClawGUI/clawgui-rl/agent_system/environments/env_manager.py:694-780` | +store_selected（前缀状态） | G2 版去 store_selected |
| D6 规划 | `<plan>` 装饰性协议 `ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/phone/PlanProtocol.kt:14-36` | 引导深度=分解粒度在线控制 `Agent-G2/gmsv/alfworld.py:288-340` | Position 体系形式化"在哪评判" `decision-agents/decision_model/judge.py:39-84` |
| D7 多 agent | 无（单 agent+端侧执行器） | 无（单 policy 多组） | 单模型三角色，非多 agent 通信 |
| D8 安全信任 | confirmation_callback `ClawGUI/clawgui-agent/phone_agent/actions/handler.py:165-173`；权限清单 `ClawGUI/clawgui-app/app/src/main/AndroidManifest.xml:5-23` | invalid action penalty `Agent-G2/verl/trainer/ppo/ray_trainer.py:1287-1292` | 失败永不记 0 分 `decision-agents/decision_model/types.py:586-604`；不记密钥 |
| D9 数据底座 | 技能包格式 `ClawGUI/clawgui-skills/clawgui_skills/package.py:13-21` | 前缀计划=专家轨迹再利用 `Agent-G2/agent_system/environments/env_manager.py:173-252` | Snapshot 不变量+request_id 单射 `decision-agents/decision_model/types.py:466-553` |
| D10 开发流程 | 四子包 monorepo+API 拉通 | recipe=算法即配置 `Agent-G2/recipe/hgpo/README.md` | registry 全可插拔 `decision-agents/decision_model/registry.py` |
| D11 评测 | Infer/Judge/Metric 规则判分 `ClawGUI/clawgui-eval/judge/grounding_judge.py:426-441` | EMA scoreboard 驱动 μ_global `Agent-G2/gmsv/alfworld.py:441-456` | Judge 2×2 配置 `decision-agents/decision_model/judge.py:151-206` |
| D12 框架 | verl vendored+MobileWorld 层 | verl vendored+前缀 runtime+gmsv | verl vendored+decision_bridge；gigpo 逐字节同 G2 |
| D13 部署 | API server+Android app `ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/phone/PhoneAgent.kt:35-413` | 无部署层 | EvaluationRuntime 有界并发+缓存 `decision-agents/decision_model/runtime.py:36-60` |
| D14 落地 | 真机手机助手（无无障碍依赖） | 论文复现消融（6 文本环境） | 论文复现+决策 API 评测 |

## 8. 对 Agent 设计的启示（14 条）

1. **训练与部署共享同一个动作空间契约是全链的第一根轴**：ClawGUI 训练动作集与部署 parse_action 一一对应（`ClawGUI/clawgui-rl/agent_system/environments/base.py` vs `ClawGUI/clawgui-agent/phone_agent/actions/handler.py:143-281`），评测判分又作用在同一动作语言上。"训练动作≠部署动作"的 agent 都在为 sim-to-real 付利息。
2. **组归一+锚态分组是免 critic 步级信用分配的最小实现**：GiGPO 两层归一全用组内统计量（`ClawGUI/clawgui-rl/gigpo/core_gigpo.py:138-240`），可平移到任何多轮工具调用 agent；代价是同任务并行采样 n 份。
3. **引导深度是可调度的资源**：GMSV 把"看多少专家示范"建模成 N(μ_k,σ_k)，μ 随组成功率带状升降、σ 随组方差收缩（`Agent-G2/gmsv/alfworld.py:288-456`）。全作用在上下文——探索太难时先调上下文供给曲线，不是改 loss。
4. **hint 的物理实现必须是真实执行**：前缀在环境里真跑（`Agent-G2/agent_system/environments/env_manager.py:173-252`），学生从引导后的合法状态继续。只贴 prompt 会让学生学着复读前缀而非恢复任务进度——状态偏移比文本模仿重要。
5. **决策能力的三种商品形态**：同一模型当 Actor/Judge/Teacher 只是提问与上下文窗口不同（`decision-agents/decision_model/actor.py:53-105`、`decision-agents/decision_model/training/bridge.py:109-137`）。买不起强 policy 先买强 Judge——"演不好但教得好"是 1.5B 的普遍现实 (README Findings)。
6. **问对问题比换模型更能救判分**：问"任务会不会成"导致轨迹内分数趋同；问"这步有没有贡献"才分开好坏步 (README Findings；配置见 `decision-agents/decision_model/judge.py`)。设计 LLM-as-Judge rubric 先检查"同一轨迹内的方差"够不够。
7. **失败要显式建模，禁止静默折算成 0 分**：DecisionResult error 路径永不进均值（`decision-agents/decision_model/types.py:586-604`）；ClawGUI PRM 走乐观兜底=1（`ClawGUI/clawgui-rl/agent_system/environments/env_package/mobileworld/judge.py:221-320`）。judge/model 调用都要三态，fail 数据进奖励会毒化 advantage。
8. **算法即配置**：recipe/{hgpo,dapo,prime,r1,spin,sppo} 全挂同一 trainer（`Agent-G2/recipe/hgpo/core_hgpo.py:66-99`），decision-agents 用 registry 同效。把 advantage/奖励塑形/采样调度做成可注册件——21 个 OPSD 衍生工作长在同一代码基上 (SDAR README) 就是证据。
9. **评测维度反推能力设计**：KnowU-Bench 把"懂用户"拆成可程序化验证的三件事（`KnowU-Bench/README.md:85-92`）；OmniEmbodied 发现给完整环境信息反而降协作 (README Abstract)。不知道 agent 该练什么时，读这个组的基准 README——未解能力先被做成考题。
10. **采样一致性是免费的置信度**：GUI-RC 空间投票 (README)、UI-Zoomer 共识门控放大（`UI-Zoomer/README.md:39`）。任何输出坐标/选择的步骤都可零标注获得自评估信号，再路由计算预算。
11. **上下文预算是部署期一等公民**：ClawGUI 按模型家族裁图片历史（`ClawGUI/clawgui-rl/agent_system/environments/env_manager.py:501`），InftyThink 段间摘要压工作记忆 (README)。"记什么丢什么何时摘要"值得像设计奖励一样设计。
12. **技能是部署期资产而非训练期脚手架**：技能包带 plan/backup/recover+failure_examples，失败后隔离诊断、定向修订、立即重试（`ClawGUI/clawgui-skills/clawgui_skills/package.py:13-21`、`ClawGUI/clawgui-agent/phone_agent/skills_runtime.py`）——经验成为可版本化、可回滚的制品。
13. **执行通道的权限形态决定安全边界**：ClawGUI 弃无障碍服务选 Shizuku shell（`ClawGUI/clawgui-app/app/src/main/AndroidManifest.xml` 无 AccessibilityService；`ClawGUI/clawgui-app/app/src/main/kotlin/com/clawgui/ng/runtime/shizuku/DeviceController.kt:29-37`），敏感 tap 走人工确认（`ClawGUI/clawgui-agent/phone_agent/actions/handler.py:165-173`）。权限最小化+动作级确认门是端侧 agent 上架前提。
14. **确定性环境是终极奖励模型**：SpatialEvo 用 DGE 从点云+位姿解析零噪声真值 (README)，GraphGPO 用图距离塑形（`decision-agents/recipe/GraphGPO/README.md`）。先找环境里天生可验证的量（几何/编译/单测/DB 状态），比学 reward model 便宜且不漂移。

## 9. 勘误与版本差清单

1. **「GUI-G2 是 ClawGUI 项目主页」为误读**（任务书点名核实项）：GUI-G2 是独立论文 arXiv:2507.15846；README 出现 2604.11784 是 News 区对后续同组工作的交叉宣传（`GUI-G2/README.md:10-12` badge vs `GUI-G2/README.md:32` News）。
2. **GUI-G2 ≠ Agent-G2**：前者 grounding 高斯奖励，后者 hint 引导 RL 调度；引用不可合并。
3. **UI-Zoomer 与 GUI-G2 实为方法仓**，任务书把它们列进基准档；基准档真基准是 KnowU/ViewSpatial/EAR-Bench/SVGenius/GSM8K-V 五个+一个清单仓+两个方法仓。
4. **decision-agents 的 rollout loop 不是从 Agent-G2 复制**：diff 输出 870 行（增删 822 行），无 G2 的 8 个前缀 runtime、只多 decision_bridge（`decision-agents/agent_system/multi_turn_rollout/rollout_loop.py:30-42`）——两仓是共同上游 verl-agent 的独立分叉，gigpo 逐字节同是同源证据非拷贝方向证据。
5. **TimeHC-RL 是论文仓**：README 仅标题/作者/结果图，无代码（figures+README.md）。
6. **ClawGUI PRM 的 API 失败走乐观兜底=1 分**（`ClawGUI/clawgui-rl/agent_system/environments/env_package/mobileworld/judge.py:221-320`）——引用 PRM 数字应知此设计。
7. **OmniEmbodied 三名并存**：仓名 OmniEmbodied、框架 OmniEAR、基准 EAR-Bench（`OmniEmbodied/README.md:26-27`）。
8. **ViewSpatial 的"random chance 26.33%"** 非朴素 1/K（五选一应为 20%），README 未说明构成——引用注意。
9. 三深读仓 README 与源码无实质声称冲突（目录/机制/规模与实测一致）。

## 10. 未覆盖项

- vendored `verl/` 内部实现（按约定只记调用，一处锚 `Agent-G2/verl/trainer/ppo/ray_trainer.py:1282-1285`）。
- ClawGUI `nanobot/`、`ClawGUI/clawgui-agent/ios.py`、`ClawGUI/clawgui-agent/webui.py`：只在清单层确认存在，未读源码。
- clawgui-eval 的 inference/metric 其余文件未逐文件（读了 judge 两件+metric 一件）。
- 数据文件一律未读（OmniEmbodied 1.5 万 json、parquet/npy、权重、锁文件）。
- 文档档 15 仓只读 README+目录；与深读三仓"同形"系目录名推断，未 md5 对拍。
- 任务书清单外的 Easel/Polaris/HugAgentOS/ageval 未读；Awesome 的 AAAI/ICLR 分析文档与 GUI-G2 两份 PDF 未读。

---

## 回执

- **仓数**：深读档 3 + 文档档 15 + 基准档 8 = 26 仓（HEAD 见头部覆盖清单）。
- **字数**：全文 `wc -m` 29656；去代码块/行号锚/不计空格的正文 17991。
- **锚**：行号锚 152 处、涉及 64 个文件（深读档全部亲自 Read/grep 核实；文档档/基准档为 README 行锚）。
- **三深读仓最有价值的机制各一**：ClawGUI——观测三元组里的 `anchor` 通道（裸观测专为锚态分组准备，`ClawGUI/clawgui-rl/agent_system/environments/base.py:48-97`），把信用分配的需求下沉到环境接口层；Agent-G2——GMSV 把引导深度建模成按任务在线估计的 N(μ_k,σ_k) 带（`Agent-G2/gmsv/alfworld.py:288-456`），零探针的上下文课程控制器；decision-agents——"问 Progress 不问 Value、看 Hindsight 不看 Prefix"的 Judge 设计律（README Findings）。
- **文档档最值得单独深读的 3 仓**：BEACON（`migpo/` 与 GiGPO 同题异解，同骨架可直接对拍）；SDAR（21 个衍生工作的母代码基，OPSD 家族的事实标准实现）；EasySteer（唯一非 RL 行为控制通道，vLLM 工程可复用性最强）。
- **勘误**：8 条（GUI-G2 身份/命名混淆两条为任务书点名核实项）。
- **未覆盖项**：见 §10。
- **纪律声明**：全程零网络调用（无 urllib/requests/curl/wget/WebSearch/WebFetch/git/pip）、零子代理、未运行仓内任何代码、未读任何数据文件；唯一写入的文件即本文件（`projects/p4b-zju-gui-agent-rl.md`），未新建/修改任何其他文件。

## 验收记录（主会话 glm-5.4，2026-11-27）

- **锚扫描**：行号锚 151 个 / 52 个文件，越界 0、文件不存在 0；省略号锚 1 个已补全为完整路径（扫描器另报 2 处卡片自身的文档路径，不是源码锚）。更正后复扫：157 锚 / 55 文件，新增锚全部命中。
- **独立复核**（主会话重读源码与 README，不采信回执自报）：GiGPO `core_gigpo.py` 在 ClawGUI / Agent-G2 / decision-agents 三处 md5 相同；两份 rollout_loop 的 `diff` 输出 870 行 = 增删 822 行 + 32 个 hunk 头；深读三仓的逐项机制（动作表、uid 分组、PRM、技能包、三段评测、8 个前缀 runtime 互斥、GMSV、trapo、GraphGPO / JEV、类型化输出）逐项对到行；文档档 15 仓与基准档 8 仓的 arXiv 号、会议与关键数字逐条对 README。
- **就地更正（行号为更正前的卡片行号）**：
  1. L44 动作空间：原写 13 个 snake_case 名；源码 handlers 表是 14 个键（漏了 `Type_Name` 别名，键名大小写与空格照源码）。补注 Note / Call_API 是占位实现、Interact 只回提示。
  2. L62 `traj_uid` 锚 `372-381` → `372-387`。
  3. L69 inferencer 13 → 12（`INFERENCER_REGISTRY`）；grounding 判定锚 `426-440` → `426-441`（L238 D11 行同锚同步）；「每模型一个输出解析器」不准确，改为 9 个 `*_parse` + 按模型分派（guiowl15、uivenus 复用别家解析，支持表不含 gemini）。
  4. L73 技能包常量锚 `13-19` → `13-21`（edits.jsonl / runs.jsonl 在 20-21 行；L236、L256 同锚同步）。
  5. L87 六个纯文本环境：原锚只指向 ALFWorld 文本观测模板，改为环境包目录 + 模板双锚。
  6. L92 一仓的机制安到了另一仓名下：8 个前缀 runtime 及互斥 raise 在 Agent-G2 的 loop，不在 ClawGUI 的 loop（后者全文 0 处相关标识）；锚改为 `Agent-G2/agent_system/multi_turn_rollout/rollout_loop.py:60-123`。
  7. L105 σ_k：代码默认 `fixed_sigma`（0.25），动态式只在 `dynamic_sigma` 下生效，论文训练脚本显式设置——已补注。
  8. L156 省略号锚补全；「diff 870 行」补口径（增删 822 行、32 个 hunk），L265 同步。
  9. L195 KnowU 锚 `85-88` → `63-64,85-92`（9 内置 agent 在第 90 行，验证手段在第 92 行；L253 同锚改 `85-92`）；补注 README 第 92 行称本 checkout 实际引用 17 个 app 标识（与第 85 行的基准口径 23 并存）。
  10. L196 ViewSpatial 锚 `20` → `20,32`（34.98% / 26.33% 在第 32 行）。
- **未改、仅记录**：(a) `core_gigpo.py` 第 259 行 docstring 写默认阈值 1.0，代码默认是 0.95，卡片按代码写；(b) 克隆目录里任务书外的 4 仓（ageval / Easel / HugAgentOS / Polaris）未读，卡片 §10 已声明。
- **纪律扫描**：卡片里没有网络调用、下载、子代理、凭据的痕迹；「任务书」字样只出现在头部状态行与核实项说明里。
- **篇幅**：去锚正文 17,856 字（不计空格、去行号锚；更正前测得），在 12,000-18,000 目标内。
