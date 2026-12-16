# 讲透宇宙 · 02-透 ——「讲透」产品线仓级知识库群组级索引

「讲透宇宙」五层（01-学 / 02-透 / 03-查 / 04-研 / 05-侦）中的深度层：对 104 个上游仓库逐仓建成的深度知识库群，覆盖推理引擎、Agent 框架、RL 库、GPU 通信/算子、静态分析、Android 样板、skill 生态等品类。每仓四类产物形态——**deepwiki/**：DeepWiki 全站中文镜像（按章节组织的 wiki 抓取，MCP 通道产物）；**understand 图谱**：中文知识图谱（节点/边/层/导览步，正本多在源仓 `.understand-anything/knowledge-graph.json`，部分仓在本目录留副本）；**onboarding/**：8 节新人上手指南；**explain/**：核心文件六节结构精讲（角色定位/内部结构/外部连接/数据流/设计决策/新人提示，行号锚全源码核实）。补充形态：paper/ 论文精读、code-annotated/ 逐行注释版、refresh-*.md 版本刷新、infra-quant/ 量化分析。

## 总索引表（104 仓，按目录名排序；2026-12-07 对账补登 livekit-agents／speech-to-speech 两仓）

产物形态缩写：DW=deepwiki 镜像；图谱=understand 知识图谱（n=节点/e=边）；OB=onboarding；EX=explain。规模数字优先取各仓 README 自述（「抓取仍在进行」者以盘上 md 计数为准）。

| 目录 | 一句话定位 | 产物形态 | 规模 |
|---|---|---|---|
| 讲透A2A | a2aproject/A2A（AAIF 托管）：agent 互操作开放标准——AgentCard 发现/JSON-RPC/任务生命周期 | DW+图谱+OB+EX | DW 36 页；图谱 183n/352e；EX 6 |
| 讲透addyosmani-agent-skills | Addy Osmani 的 Claude Code 技能插件包：23 技能+7 命令+hooks，交付纪律产品化范本 | 图谱+OB+EX | 图谱 84n/192e；EX 6 |
| 讲透agent-lightning | 微软 RL 驱动 agent 训练框架：三平面架构（服务/控制/训练），算法挂 verl | 图谱+OB+EX | 图谱 495n/773e；EX 6 |
| 讲透Agent-Reach | 17 平台信息渠道工具集+路由器：「给 AI Agent 装上互联网之眼」 | 图谱+OB+EX（图谱副本在本目录） | 图谱 192n/419e；EX 6 |
| 讲透alphafold | AlphaFold2 官方推理实现（JAX/Haiku v2.3.2）：MSA→EvoFormer+IPA→置信度与 Amber 松弛 | 图谱+OB+EX×2 组（含 explain-alt/） | 图谱 542n/1217e；EX 6+6 |
| 讲透AlphaFold | **重复目录（裁决 2026-11-20：小写版=权威超集，本版无独有物，建议整目录删除——待用户确认后执行）** | 图谱+OB+EX | 图谱 542n/1217e（与小写版同 md5）；EX 6 |
| 讲透android-arch-samples | Google 官方架构示范 todoapp 主线：Compose+MVVM+Hilt+Room+Navigation | 图谱+OB+EX（图谱副本在本目录） | 图谱 198n/379e；EX 6 |
| 讲透android-uamp | Google 官方音频媒体样本：一份代码服务手机/Auto/Wear/TV/Cast 七形态 | 图谱+OB+EX（图谱副本在本目录） | 图谱 242n/349e；EX 6 |
| 讲透anomalib | 工业异常检测库（v2.7.0）：模型组件/引擎/Web 前后端全栈 | 图谱+OB+EX | 图谱 3235n/7721e；EX 12 |
| 讲透Anthropic-Skills | Anthropic 官方 Agent Skills 仓（docx/pdf/skill-creator/mcp-builder 等） | 图谱+OB+EX（**无 README**） | 图谱 615n/803e；EX 6 |
| 讲透awesome-deepseek-integration | DeepSeek 官方集成案例清单：五语言根索引+93 工具专页 | 图谱+OB+EX | 图谱 155n/312e；EX 6 |
| 讲透baselines | openai/baselines：OpenAI 官方 RL 基线算法库（TF1，SB3 直系祖先） | 图谱+OB+EX（OB 平铺于仓根） | 图谱 561n/1424e；EX 6 |
| 讲透BitNet | 微软 bitnet.cpp：1-bit LLM CPU 推理（mad 直算+LUT 查表双内核+GPU int8×int2 线） | 图谱+OB+EX（图谱副本在本目录） | 图谱 265n/457e；EX 6 |
| 讲透blader-humanizer | Claude Code/OpenCode 双端「去 AI 味」写作 skill 包：30 编号模式+声纹校准 | 图谱+OB+EX | 图谱 3n/3e（层薄步厚范式）；EX 6 |
| 讲透chatgpt-retrieval-plugin | ChatGPT 检索插件官方后端参照系：FastAPI+20 向量库 provider 生态 | 图谱+OB+EX | 图谱 246n/476e；EX 6 |
| 讲透Chromium | Chromium 超级代码库（本机最大图谱实践）：多进程浏览器引擎全量分析 | 图谱+OB+EX+repo-docs+docs-online | 图谱 40412n/102182e；repo-docs 1818 篇；EX 12 |
| 讲透crawl4ai | AI 友好网页爬取 agent 库（87.5k★）：async 爬取/双引擎/内容剪裁/智能分块/LLM 抽取/深度爬取 | 图谱+OB+EX+CAP | 图谱 490n/1108e@cae74b2；EX 12（2069 锚 0 真坏）；CAP 34 条 |（2026-11-20 新入）
| 讲透clearml | MLOps 实验追踪 SDK（v2.1.3 系）：Backend API/_bindings/自动化三线 | 图谱+OB+EX | 图谱 1944n/4435e；EX 12 |
| 讲透CloakBrowser | 反检测浏览器自动化：源码级隐身 Chromium 补丁+Python/JS 双 wrapper | 图谱+OB+EX（图谱副本在本目录） | 图谱 350n/701e；EX 6 |
| 讲透codex-plugin-cc | OpenAI Codex 的 Claude Code 插件桥：/codex:review 等八命令驱动 Codex | 图谱+OB+EX（图谱副本在本目录） | 图谱 213n/373e；EX 6 |
| 讲透DeepChat | ThinkInAIXYZ/DeepChat 跨平台 AI 聊天客户端（Electron+Vue3+Pinia） | DW+图谱+OB+EX | DW 56 页；图谱 7093n/16655e；EX 12 |
| 讲透DeepEP | DeepSeek MoE 专家并行通信库：NVLink+RDMA 的 all-to-all dispatch/combine 内核 | DW+图谱+OB+EX | DW 37 页；图谱 290n/552e；EX 4 |
| 讲透DeepGEMM | DeepSeek 核心算子 CUDA 内核库：FP8/FP4/BF16 GEMM+融合 MoE，JIT 编译 | DW+图谱+OB+EX | DW 32 页；图谱 571n/1117e；EX 4 |
| 讲透DeepResearch | 阿里通义 Deep Research agent 聚合仓：ReAct 主线+WebAgent 十余子项目演进谱系 | 图谱+OB+EX（OB/EX 部分⏳） | 图谱 500n/856e；EX 6 |
| 讲透DeepSeek-Harness | DeepSeek 开源 Agent Harness（dsh）：everything-is-a-plugin+50+ packages | DW+图谱+OB+EX+两轮版本刷新 | DW 39 页；图谱 3368n/5160e；EX 14 |
| 讲透DeepSeek-V3 | DeepSeek 第三代 671B MoE 旗舰：MLA+aux-loss-free+MTP+FP8，$5.576M 成本核算标杆 | DW+图谱+论文精读 | DW 33 页；图谱 46n/77e；paper 精读 1 |
| 讲透DeepSeek-V3.2-Exp | 通往下一代架构的中间实验步：首个可训练细粒度稀疏注意力 DSA | DW+图谱+论文精读 | DW 18 页；图谱 43n/82e；paper 精读 1 |
| 讲透devika | 2024 初代「开源 Devin」：Planner→Researcher→Coder→Runner 流水线 | 图谱+OB+EX | 图谱 238n/441e；EX 6 |
| 讲透DreamCraft3D | 层级化 3D 内容生成：几何雕刻+纹理增强，BSD 一致性核心贡献 | DW+图谱+OB+论文精读 | DW 21 页；图谱 795n/1933e；paper 精读 1（无 EX，OB 承担） |
| 讲透DRL-robot-navigation-IR-SIM | 红外仿真机器人导航 DRL：TD3/SAC/PPO 等单体+attention-marlTD3 多智能体 | DW+逐行注释版（图谱/OB/EX 待做） | DW 24 页；code-annotated 45 文件 |
| 讲透DualPipe | DeepSeek-V3 双向流水线并行算法：前向-反向计算与通信完全重叠 | DW+图谱+OB+EX | DW 16 页；图谱 40n/92e；EX 2 |
| 讲透e2b-awesome-ai-agents | e2b 维护的 AI Agent 精选清单：5591 行单文件+215 条目编目 | 图谱+OB+EX | 图谱 5n/2e（层少步多范式）；EX 6 |
| 讲透EPLB | DeepSeek 专家并行负载均衡器：冗余专家+启发式打包 | DW+图谱+OB | DW 10 页；图谱 8n/12e（微型库，无 EX） |
| 讲透excelize | Go 编写的 Excel 读写库（XLSX 全家）：File 部件模型+公式格式双核心 | 图谱+OB+EX | 图谱 2037n/3484e；EX 6 |
| 讲透fastai | PyTorch 快速训练框架：Learner+DataBlock+Callback 事件协议+四应用层 | 图谱+OB+EX | 图谱 1125n/2501e；EX 6 |
| 讲透FlashMLA | DeepSeek MLA/DSA 解码优化内核库（含 2026-09-30 breaking 刷新） | DW+图谱+OB+EX+刷新记录 | DW 45 页（盘上）；图谱 273n/442e；EX 4 |
| 讲透frontend-slides | Claude Code skill 仓：讲稿→零依赖 HTML 幻灯片工厂（34 套模板五维路由） | 图谱+OB+EX | 图谱 185n/260e；EX 6 |
| 讲透google-skills | Google 官方 agent skills 集：24 技能目录三件套（SKILL.md+references+scripts） | 图谱+OB+EX（OB 平铺于仓根） | 图谱 141n/194e；EX 6 |
| 讲透goose | Block 出品 Rust AI agent 全家桶：crates 架构+桌面端+CLI+ACP+Recipes | DW+图谱+OB+EX | DW 51 页；图谱 4437n/9220e；EX 12 |
| 讲透gpt-oss | OpenAI 开放权重模型官方推理 cookbook：多后端+Metal C 运行时+Responses API | 图谱+OB+EX | 图谱 481n/870e；EX 6 |
| 讲透Gymnasium | RL 环境标准 API 事实规范：Env/Wrapper/Spaces/VectorEnv/注册体系 | DW+图谱+OB+EX | DW 37 页；图谱 1153n/2819e；EX 12 |
| 讲透huggingface-skills | HF Agent Skills 官方技能库：25 技能×四客户端分发+生成物总装流水线 | 图谱+OB+EX | 图谱 376n/439e；EX 6 |
| 讲透Jev-Mem | System-One 控制的 Agentic Memory（arXiv 2609.23986）：高频决策交轻控制器 | DW+图谱+OB+EX | DW 26 页；图谱 307n/641e；EX 39（含分册） |
| 讲透KNighter | SOSP'25：LLM 合成静态分析检查器（arXiv 2503.09002，UIUC） | 论文全解+研究态势+逐行注释版 | 全解 13 节+态势 1 篇；code-annotated 41 文件 |
| 讲透KTransformers | 清华 KVCache.AI MoE 单机异构推理：Attention GPU+experts CPU/DISK | DW+图谱+OB+EX | DW 65 页；图谱 2482n/4766e；EX 6 |
| 讲透last30days-skill | 30 天趋势追踪 skill：17 路数据源+RRF 融合+LLM 重排聚类 | 图谱+OB+EX | 图谱 1067n/1751e；EX 6 |
| 讲透learn-claude-code | Claude Code 逆向学习仓：12 个渐进式 Python 会话+三语讲义+可视化站 | 图谱+OB+EX | 图谱 328n/612e；EX 6 |
| 讲透Llamafile | Mozilla 单文件 LLM 分发：Cosmopolitan Libc+APE 打包跨平台可执行 | DW+图谱+OB+EX | DW 56 页；图谱 1994n/3051e；EX 5 |
| 讲透livekit-agents | LiveKit 官方 Python 实时语音／多模态 agent 框架：AgentServer 经房间收发音视频，AgentSession／AgentActivity 驱动「VAD/STT→LLM→TTS」回合管线＋作业生命周期＋插件生态 | DW+图谱+OB+EX | DW 44 页；图谱 3237n/7202e（20 层/18 步，2026-12-01 全量档）；EX 12｜（2026-12-07 补登；speech-asr 线） |
| 讲透LocalAI | 自托管 OpenAI 兼容本地推理服务：Go+gRPC 桥接 40+ 后端 | 图谱+OB+EX（DeepWiki 未收录） | 图谱 10637n/103809e；EX 12 |
| 讲透LocalDeepResearch | OpenAI Deep Research 开源本地替代：搜索→阅读→综合循环+30+ 搜索引擎 | DW+图谱+OB+EX | DW 52 页；图谱 3879n/7187e；EX 6 |
| 讲透localGPT | 本地文档问答（Agentic RAG 双后端）：Ollama+LanceDB+Next.js | 图谱+OB+EX+graph/ 副本 | 图谱 313n/592e；EX 6 |
| 讲透LPLB | DeepSeek 线性规划动态负载均衡器：GPU 上内点法解最优 token 分配 | DW+图谱+OB+EX | DW 35 页（盘上）；图谱 47n/79e；EX 3 |
| 讲透MLC-LLM | 基于 Apache TVM 的通用 LLM 部署引擎（编译器视角的 llama.cpp） | DW+图谱+OB+EX | DW 28 页；图谱 1950n/4011e；EX 5 |
| 讲透modelcontextprotocol | MCP 协议规范+SDK 仓（Anthropic 发起）：JSON-RPC/传输/生命周期权威源 | DW+图谱+OB+EX | DW 46 页；图谱 633n/1800e；EX 12 |
| 讲透MoneyPrinterTurbo | AI 短视频一键生成：LLM 文案+多引擎 TTS+素材+字幕+MoviePy 合成 | 图谱+OB+EX | 图谱 264n/562e；EX 6 |
| 讲透nanobrowser | Chrome AI 浏览器 agent 扩展（v0.1.13）：多 agent 协作网页自动化 | 图谱+OB+EX | 图谱 436n/673e；EX 6 |
| 讲透NCCL | NVIDIA 集合通信库上游基座（v2.32.3），服务于麒麟 KCCL 二次开发（03-查） | DW+图谱+OB+EX+infra 量化 | DW 58 页；图谱 4306n/7631e；EX 12 |
| 讲透old-photos-revival | 微软亚研 CVPR 2020 老照片修复：三子线（全图/划痕/人脸）×四阶段管线 | 图谱+OB+EX | 图谱 237n/489e；EX 6 |
| 讲透OpenAI-Whisper | 鲁棒语音识别官方 PyTorch 实现：68 万小时弱监督+滑窗温度回退 | 图谱+OB+EX | 图谱 130n/306e；EX 6 |
| 讲透Open-LLM-VTuber | 开源虚拟主播/数字人后端：ASR+LLM+TTS+Live2D 全链提供方全插拔 | 图谱+OB+EX | 图谱 445n/851e；EX 6 |
| 讲透open-r1 | HuggingFace 的 R1 复现框架：配方 YAML+训练入口+集群作业三构件 | 图谱+OB+EX | 图谱 184n/367e；EX 6 |
| 讲透open-swe | LangChain 官方开放式软件工程 agent：三路 webhook→云沙箱改码开草稿 PR | 图谱+OB+EX | 图谱 321n/580e；EX 6 |
| 讲透owl | CAMEL-AI 多 agent 任务自动化（GAIA 开源第一 69.09）：camel 上的薄应用层 | 图谱+OB+EX | 图谱 424n/717e；EX 6 |
| 讲透page-agent | 阿里「活在网页里的 GUI Agent」：文本 DOM+自带 LLM+内置 Panel | 图谱+OB+EX | 图谱 431n/695e；EX 6 |
| 讲透PINA | 物理信息神经网络库（v0.3.2）：方程/条件/求解器三层抽象 | 图谱+OB+EX | 图谱 1326n/2581e；EX 12 |
| 讲透pm-skills | 产品经理 skills 集市：9 插件/68 技能/42 命令的知识组件编目 | 图谱+OB+EX | 图谱 159n/252e；EX 6 |
| 讲透REA | 统一逆向工程 MCP server+CLI（v6.5）：二进制/JS/.NET/网站/APK 全域 | DW+图谱+OB+EX+v6.5 同步 | DW 51 页；图谱 7060n/16505e；EX 13 |
| 讲透RelationalStore | OpenHarmony 关系型数据库部件：SQLite 内核+四路语言出口 | DW+图谱+OB+EX | DW 31 页；图谱 2284n/4001e；EX 15 |
| 讲透RLBaselines3Zoo | SB3 官方训练基建：超参 YAML 矩阵+Optuna+CLI（train/enjoy） | DW+图谱+OB+EX | DW 26 页；图谱 201n/389e；EX 12 |
| 讲透SGLang | SGLang 推理引擎全量知识库（DW+图谱+精讲+终报） | DW+图谱+OB+EX | DW 110 页；图谱 5652n/12950e（json 已从真源仓恢复 2026-11-20）；EX 18 |
| 讲透shap-e | OpenAI 文生/图生 3D 潜空间扩散：transmitter+条件扩散双阶段（arXiv 2305.02463） | 图谱+OB+EX | 图谱 294n/659e；EX 6 |
| 讲透smallpond | DeepSeek 3FS+DuckDB 轻量数据处理框架：Python 声明式计算图 | DW+图谱+OB+EX | DW 34 页（盘上）；图谱 356n/898e；EX 4 |
| 讲透smolagents | HF 极简 agent 框架：「Agents that think in code」，AST 解释器+四档沙箱 | 图谱+OB+EX | 图谱 703n/1520e；EX 6 |
| 讲透spinningup | OpenAI 深度 RL 教育库：六算法×双后端（PyTorch/TF1）+教程练习体系 | 图谱+OB+EX | 图谱 278n/555e；EX 6 |
| 讲透StableBaselines3 | PyTorch 单文件可读 RL 算法库：PPO/DQN/SAC/TD3+Policy/Buffer/VecEnv 三层 | DW+图谱+OB+EX | DW 40 页；图谱 634n/1681e；EX 12 |
| 讲透storm | 斯坦福长文写作 agent：STORM/Co-STORM 多视角检索成文（NAACL/ACL'24） | 图谱+OB+EX（OB 平铺于仓根） | 图谱 236n/590e；EX 6 |
| 讲透sunflower | Google 官方 Jetpack 架构示范园：Compose+Room+WorkManager+Paging 全家桶 | 图谱+OB+EX | 图谱 233n/381e；EX 6 |
| 讲透speech-to-speech | HuggingFace speech-to-speech 语音级联管线：VAD→STT→LLM→TTS 四段各一线程以带类型队列串联＋26 个后端登记＋OpenAI Realtime 兼容服务 | DW+图谱+OB+EX | DW 52 页；图谱 995n/1903e（12 层/14 步，最省档）；EX 12｜（2026-12-07 补登；speech-asr 线） |
| 讲透Superpowers | obra/superpowers：「Claude Code 进程技能库」品类定义者（v5.1.0） | 图谱+OB+EX（**无 README**） | 图谱 195n/297e；EX 6 |
| 讲透Tai-e | 南大现代 Java 静态分析框架：World→自研 IR→指针分析→污点分析 | DW+图谱+OB+EX+coderead | DW 34 页；图谱 2723n/9073e；EX 12 |
| 讲透terryum-awesome-dl-papers | 2012-2016 最常被引 DL 论文 top-100 冻结经典清单（2017 停更） | 图谱+OB+EX（图谱副本在本目录） | 图谱 8n/11e；EX 6 |
| 讲透TileKernels | DeepSeek TileLang DSL GPU 内核库：MoE 门控等算子逼近硬件极限 | DW+图谱+OB+EX+mhc 论文 | DW 56 页（盘上）；图谱 503n/1151e；EX 4 |
| 讲透TIRx | mlc-ai GPU kernel 合集与调度库：TIR 统一注册调度多上游 kernel 源 | 图谱+OB+EX（DeepWiki 未收录） | 图谱 2973n/4865e；EX 12 |
| 讲透torchio | PyTorch 医学影像 IO/预处理库（v2.0.0a2）：Subject/Image/Transform 体系 | 图谱+OB+EX | 图谱 969n/1827e；EX 12 |
| 讲透TorchJD | PyTorch Jacobian 工具库：Aggregator/Weighting 孪生体系+<< DSL | 图谱+OB+EX | 图谱 590n/1687e；EX 12 |
| 讲透torchsurv | PyTorch 生存分析工具箱：Cox/IPCW/Brier 全指标族 | 图谱+OB+EX | 图谱 236n/452e；EX 12 |
| 讲透TradingAgents | LLM 多 Agent 股票交易框架：分析员/辩手/交易员/风险分层（LangGraph） | 图谱+OB+EX | 图谱 189n/416e；EX 6 |
| 讲透trae-agent | 字节 Trae AI 编程 agent：CLI+七 provider+CKG 代码知识图+Docker 沙箱 | 图谱+OB+EX | 图谱 270n/598e；EX 6 |
| 讲透TransformerLens | 机制可解释性 Transformer 逆向工程库：70+ 架构统一钩子+ActivationCache | DW+图谱+OB+EX | DW 43 页；图谱 4507n/10361e；EX 5 |
| 讲透Transformers | huggingface/transformers 2026 新代图谱全链（tokenization 双后端重构+lazy barrel） | DW+图谱+OB+EX（README 名为 README-图谱版.md） | DW 57 页；图谱 17789n/55394e（副本在本目录）；EX 12 |
| 讲透Triton | GPU Kernel 语言与编译器：Python→TTIR/TTGIR→LLVM→PTX 四级 IR | DW+图谱+OB+EX | DW 54 页；图谱 2793n/5559e；EX 6 |
| 讲透turbovec | Google TurboQuant 开源实现（Rust/Python 双轨）：随机旋转+标量量化+SIMD 位平面 | 图谱+OB+EX | 图谱 309n/483e；EX 6 |
| 讲透Understand-Anything | 代码图谱插件引擎（本流水线源头·自举轮）：core 引擎+dashboard+三宿主插件形态 | 图谱+OB+EX+CAP | 图谱 571n/1027e@fb1356a；EX 12；CAP 24 条 |（2026-11-20 自举轮） |
| 讲透UCCL | 多厂商 GPU 统一集合通信库（NVIDIA/沐曦/天数/海光四栈）：域内直转+跨域 xplane | 图谱+OB+EX+实践记录 | 图谱 266n/626e（@30cd98a 二轮）；EX 12 |
| 讲透ui-ux-pro-max-skill | 面向 18 平台的 UI/UX 设计 skill 包：14 域 CSV+BM25 检索+设计系统生成器 | 图谱+OB+EX | 图谱 455n/595e；EX 6 |
| 讲透unsloth | LLM 高效微调库：Triton kernel+MoE grouped GEMM+4/8bit 量化 | 图谱+OB+EX | 图谱 700n/1505e；EX 6 |
| 讲透Vide | 南大 Verilog/SystemVerilog IDE（rust-analyzer 范式）：Salsa+VFS+HIR 三层 | DW+图谱+OB+EX | DW 47 页；图谱 3191n/6490e；EX 12 |
| 讲透vLLM | vLLM 推理引擎三层数据源知识库（2026-10-31 增量手术合并） | DW+图谱+OB+EX+终报 | DW 74 页；图谱 14454n/41124e（副本在本目录）；EX 19 |
| 讲透WebLLM | 浏览器内原生 LLM 推理引擎：WebGPU+TVM 的 MLC 技术栈 | DW+图谱+OB+EX | DW 25 页；图谱 395n/574e；EX 5 |
| 讲透WeKnora | 腾讯企业级 LLM 知识管理框架：RAG 问答+ReAct Agent+Wiki 模式三能力 | DW+图谱+OB+EX | DW 90 页；图谱 12951n/112010e；EX 12 |
| 讲透x1xhlol-system-prompts | 30 余家 AI 产品真实系统提示词汇编（docs 型仓，无代码） | 图谱+OB+EX（图谱副本在本目录） | 图谱 137n/103e；EX 6 |
| 讲透XGrammar | 语法引导生成库：EBNF/JSON Schema→per-rule FSM+adaptive token mask | DW+图谱+OB+EX | DW 64 页；图谱 1305n/1788e；EX 6 |
| 讲透Xinference | 分布式推理平台（区别于引擎）：多引擎后端可插拔+xoscar actor 集群 | DW+图谱+OB+EX | DW 51 页；图谱 5301n/10685e；EX 6 |

## 异常盘点（2026-11-20 实测）

1. **大小写重复目录**：`讲透alphafold`（mtime 11-18 13:15）与 `讲透AlphaFold`（11-18 18:22，更晚）。实证：两目录 `knowledge-graph.json` md5 相同（4eab032d…）、同为 542n/1217e@c77e5d2a；`explain/` 6 篇文件名完全一致；小写版多 `explain-alt/` 6 篇+`ONBOARDING-extended.md`，README 4.4KB 更全；大写版 README 仅 774B，内容为小写版子集（同日二次归档）。裁决建议：以小写版为准，大写版待合并后清理。
2. **无 README 仓 3 个**：`讲透Anthropic-Skills`、`讲透Superpowers`（均有 explain 6 篇+onboarding，图谱基线记在各自 ONBOARDING.md 头部：615n/803e@8a1541c4 / 195n/297e@f2cbfbef）；`讲透Transformers` 有 README 但名为 `README-图谱版.md`（非标准名）。
3. ~~图谱 json 本地缺失~~ **已恢复（2026-11-20）**：真源 ~/ai/sglang/.understand-anything/knowledge-graph.json 完好（5652n/12950e 与 README 记载一致），已拷回本目录 knowledge-graph/。
4. **非全绿仓**：`讲透DeepResearch`（onboarding/explain 组 2 标 ⏳ 进行中）；`讲透DRL-robot-navigation-IR-SIM`（understand 图谱/OB/EX 明确待做，现役=deepwiki+逐行注释版）。
5. **特殊形态仓（无标准四件套）**：`讲透KNighter`（论文全解+研究态势+code-annotated，无图谱/OB/EX）；`讲透EPLB`（无 explain）；`讲透DreamCraft3D`（无 explain，onboarding 承担精讲）；`讲透baselines`/`讲透google-skills`/`讲透storm` 的 ONBOARDING.md 平铺于仓根而非 onboarding/ 子目录。
6. **README 数字滞后**：FlashMLA（README 记 DW 28 页/盘上 45 md）、TileKernels（25→56）、smallpond（29→34）、LPLB（34→35）——README 自注「抓取仍在进行，以目录为准」，本表已按盘上计数。

## 使用说明

- **找仓**：目录名即仓名（本机 ls 排序不区分大小写）；先在本表按名字或品类定位，再入仓读其 README 状态表（全链产物索引+勘误清单）。
- **按需选层**：要 wiki 系统读物→DW（先看 INDEX.md）；要架构全景→图谱（正本多在源仓 `.understand-anything/`，标「副本在本目录」者可直接用）；要快速上手→OB；要抠核心源码→EX（六节结构+行号锚）。
- **质量特性**：EX 精讲行号锚全部源码核实并经终验；各仓 README 的「源码级实证勘误」节是上游文档/直觉印象的差集，引用结论前优先查勘误。
- **跨仓专题速查**：DeepSeek 全家桶（DeepEP/DeepGEMM/FlashMLA/DualPipe/EPLB/LPLB/smallpond/TileKernels/DeepSeek-V3/V3.2-Exp/DeepSeek-Harness）；RL 库（Gymnasium/StableBaselines3/RLBaselines3Zoo/baselines/spinningup/open-r1）；推理引擎（vLLM/SGLang/MLC-LLM/Xinference/KTransformers/LocalAI）；静态分析与 IDE（Tai-e/Vide/KNighter/REA）。
