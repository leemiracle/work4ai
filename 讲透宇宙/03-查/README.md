# 讲透宇宙 · 03-查 —— 泛查询层仓级知识库群组级索引

「讲透宇宙」五层（01-学 / 02-透 / 03-查 / 04-研 / 05-侦）中的泛查询层：对 134 个上游仓库/专题建成的知识库群，主体是 **DeepWiki 全站中文镜像**（MCP 通道抓取，`deepwiki/INDEX.md`+按章节 md 页），覆盖 PyTorch 生态全家桶（训练/量化/RL/领域库）、LLM 训推基建（DeepSpeed/verl 系/KV 缓存/推理引擎）、MIT-Han-Lab 压缩与高效模型线、逆向工程专题（ghidra/CUDA 栈/国产 GPU 栈）与国产基础软件（KCCL/FlagGems/RDMA 组/Termux 组）。少数重量级专题另附图谱/精读/报告形态（PyTorch源码/KCCL/RDMA/Termux/eBPF 等）。数学名目录（讲透图/讲透优化等）为预留空壳。

## 总索引表（134 项，按目录名排序；2026-12-07 对账补登 讲透speech-projects）

产物形态缩写：DW=deepwiki 镜像（规模取 INDEX.md 自述「结构 N 页」）；组=多仓组级知识库。无说明者均为纯 DW。

| 目录 | 一句话定位 | 产物形态 | 规模 |
|---|---|---|---|
| 讲透分析进阶 | **空壳**（仅 exercises/ 空目录，数学题解预留位） | 无 | 0 文件 |
| 讲透国产GPU栈逆向 | 四厂商 GPU 通信栈血统链逆向（天数/沐曦/海光/NV 对照） | 4 份 REPORT+README | 4 报告（2026-11-11） |
| 讲透实分析 | **空壳**（exercises/ 空目录） | 无 | 0 文件 |
| 讲透图 | **空壳**（图论笔记预留位） | 无 | 0 文件 |
| 讲透优化 | **空壳**（优化笔记预留位） | 无 | 0 文件 |
| 讲透academic-research-skills | 学术流水线 skill 集：管线编排/深研/论文/审稿四件 | DW | 83 页 |
| 讲透accelerate | huggingface/accelerate 分布式训练加速（Accelerator 核心） | DW | 65 页 |
| 讲透ao | pytorch/ao 量化训练（QAT/Float8/PT2E） | DW | 66 页 |
| 讲透AReaL | 异步 RL 训练系统：训练+推理引擎+rollout | DW | 44 页 |
| 讲透Artin抽代 | **空壳**（exercises/ 空目录） | 无 | 0 文件 |
| 讲透audio | pytorch/audio 音频处理（transforms/模型/IO） | DW | 27 页 |
| 讲透AutoGPT | Significant-Gravitas/AutoGPT 自主 agent（平台+经典版） | DW | 35 页 |
| 讲透awesome-deepseek-coder | DeepSeek Coder 生态清单（变体/量化/工具接入） | DW+README | 15 页 |
| 讲透awesome-deepseek-integration | DeepSeek 集成生态清单（聊天/工具/IDE 插件） | DW+README | 30 页（02-透 有同名全链仓） |
| 讲透Awesome-RL-for-LRMs | LLM 强化学习论文分类清单（TsinghuaC3I） | DW | 8 页 |
| 讲透Awesome-System2-Reasoning-LLM | System 2 推理研究全景清单 | DW | 23 页 |
| 讲透bevfusion | 多模态 BEV 融合感知（MIT-Han-Lab，含 CUDA 算子） | DW | 19 页 |
| 讲透botorch | pytorch/botorch 贝叶斯优化（模型/采集函数） | DW | 27 页 |
| 讲透captum | pytorch/captum 模型归因可解释 | DW | 21 页 |
| 讲透chainerrl | Chainer 生态 RL 库（已停维护，历史参照） | DW | 21 页 |
| 讲透ColossalAI | 大模型并行训练系统（Booster/ShardFormer） | DW | 36 页 |
| 讲透CUDA-Agent | 字节-清华 CUDA 扩展 agent（agent_workdir 工作区） | DW | 11 页 |
| 讲透CUDA-Stack-RE | CUDA 软件栈逆向分析（七轮：fatbin/libcuda/SASS/devcode） | REPORT+台账 | v1.7（2026-11-06） |
| 讲透d3rlpy | 离线 RL 库（算法/数据/模型全栈） | DW | 23 页 |
| 讲透data | pytorch/data（StatefulDataLoader+nodes 框架） | DW | 15 页 |
| 讲透data-efficient-gans | DiffAugment 数据高效 GAN（MIT-Han-Lab） | DW | 14 页 |
| 讲透deepinv | 成像逆问题 PyTorch 库（模型动物园+学习框架） | DW | 19 页 |
| 讲透DeepRL | ShangtongZhang《深度强化学习》教材配套代码 | DW | 26 页 |
| 讲透DeepSpeed | 微软大模型训练/推理优化（ZeRO/流水线/通信层） | DW | 80 页 |
| 讲透diffusers | huggingface 扩散模型库（管线/scheduler/training） | DW | 59 页 |
| 讲透eBPF | awesome-ebpf 288 条资源全量消化知识库 | digests+docs+INVENTORY | 288 条（2026-11-07 归档） |
| 讲透efficientvit | 高效视觉+扩散模型（MIT-Han-Lab，深度压缩自编码器） | DW | 29 页 |
| 讲透einops | 张量重排 DSL（rearrange/reduce/repeat） | DW | 35 页 |
| 讲透everything-claude-code | Claude Code 资源全集（组件/hooks/会话管理） | DW | 106 页 |
| 讲透fastai | fastai 快速训练框架（Learner/DataBlock） | DW | 20 页（02-透 有同名全链仓） |
| 讲透feast | 开源特征存储（数据集成/在线服务） | DW | 46 页 |
| 讲透fiftyone | 数据集构建/可视化/curation（voxel51） | DW | 35 页 |
| 讲透Firefox-Android | mozilla-central Firefox Android 版（Fenix 等） | DW+analysis | DW 20 页 |
| 讲透FlagGems | FlagOpen 国产算子库（多硬件后端） | DW | 29 页 |
| 讲透flower | adap/flower 联邦学习框架 | DW | 32 页 |
| 讲透F-Stack | 高性能用户态网络协议栈（DPDK 系） | 知识文档+understand | understand 图谱在源仓 |
| 讲透gan-compression | GAN 压缩（MIT-Han-Lab，通道剪枝） | DW | 23 页 |
| 讲透ghidra | NSA 逆向工程平台（反编译器/调试器/脚本） | DW | 57 页 |
| 讲透gpytorch | 高斯过程库（模型/核/可扩展推断） | DW | 29 页 |
| 讲透helion | pytorch/helion Triton GPU kernel 编写器 | DW | 40 页 |
| 讲透hydra | facebookresearch 配置管理框架（组合式） | DW | 21 页 |
| 讲透ignite | pytorch/ignite 训练循环引擎（Engine/Metrics） | DW | 42 页 |
| 讲透intel-extension-for-pytorch | IPEX：Intel CPU/GPU 优化+量化 | DW | 27 页 |
| 讲透ivy | 统一 ML 框架转译器（前端/后端互联） | DW | 30 页 |
| 讲透JARVIS | microsoft/JARVIS=HuggingGPT 官方本体（LLM 控制器+模型社区执行器） | 单篇讲透.md | 1 篇 |
| 讲透KCCL | 麒麟多厂商 GPU 统一集合通信库（本目录最全链仓） | 图谱+OB+EX×12+infra-quant | 图谱 219n/463e |
| 讲透kornia | 可微计算机视觉库（颜色/几何/增强） | DW | 47 页 |
| 讲透kubetorch | run-house 分布式 GPU 任务编排（K8s） | DW | 46 页 |
| 讲透learn | 学习清单双仓：DL 论文 top 清单+数学书单 | DW×2 | 12+10 页 |
| 讲透lightly | 自监督学习数据 curation（lightly-ai） | DW | 28 页 |
| 讲透litgpt | Lightning-AI 轻量 LLM 训推（微调/预训练） | DW | 33 页 |
| 讲透LitServe | Lightning-AI 模型服务框架（高速推理 API） | DW | 27 页 |
| 讲透llm-awq | AWQ 激活感知量化+TinyChat 推理（MIT-Han-Lab） | DW | 21 页 |
| 讲透LMCache | KV 缓存分层存储引擎（服务引擎集成） | DW | 78 页 |
| 讲透LocalDeepResearch-upstream | local-deep-research 上游主仓镜像（02-透 有下游 Fork 版） | DW | 50 页 |
| 讲透miles | radixark/miles 模型训练+推理系统 | DW | 68 页 |
| 讲透MONAI | 医学影像 PyTorch（transform/数据/模型） | DW | 26 页 |
| 讲透Mooncake | kvcache-ai 传输引擎+KV 存储（训推分离基石） | DW | 71 页 |
| 讲透NeMo | NVIDIA 多模态训练框架（ASR/NLP/TTS） | DW | 25 页 |
| 讲透neural-compressor | Intel 神经网络压缩（量化为主） | DW | 28 页 |
| 讲透neuraloperator | 神经算子库（PDE 求解，FNO 系） | DW | 34 页 |
| 讲透once-for-all | 一次训练多部署 NAS（MIT-Han-Lab） | DW | 19 页 |
| 讲透onnx | onnx/onnx 模型交换格式（算子/IR） | DW | 44 页 |
| 讲透onnxruntime | microsoft 跨平台推理引擎（EP 体系） | DW | 71 页 |
| 讲透opacus | pytorch/opacus 差分隐私训练 | DW | 23 页 |
| 讲透Open-AutoGLM | 智谱 AutoGLM 深度研究报告+docs 快照 | 研究报告+docs | 1 报告 |
| 讲透openchamber | 闭卷考试平台（桌面/Web/VSCode 扩展三形态） | DW | 36 页 |
| 讲透opencompass | 大模型评测体系（数据集/模型/方法） | DW | 44 页 |
| 讲透open-infra-index | DeepSeek 基建索引（V3/R1 推理+3FS+DeepEP） | DW | 12 页 |
| 讲透openwork | different-ai agent 工作台（桌面+服务端+Den 控制面） | DW | 59 页 |
| 讲透optuna | 超参优化框架（采样算法+study） | DW | 23 页 |
| 讲透passt | passt 无特权 TCP 连接转换器（passt.top 活体克隆） | 知识文档+understand | 唯一结构化知识源 |
| 讲透pennylane | 量子机器学习库（量子抽象/编译/设备） | DW | 35 页 |
| 讲透PerforatedAI | GPU 神经网络内存管理（研究库） | DW | 19 页 |
| 讲透physicsnemo | NVIDIA 物理 ML 框架（原 Modulus，PDE/数据驱动） | DW | 56 页 |
| 讲透profile-data | DeepSeek 训练/推理 profile 数据集（trace 分析） | DW | 17 页 |
| 讲透project-proposals | AAIF 项目提案流程仓（模板+生命周期治理） | repo-docs | 5 文件全量收割 |
| 讲透proxylessnas | 免 proxy NAS（MIT-Han-Lab，含 ProxylessGaze） | DW | 22 页 |
| 讲透pykale | 多模态机器学习库（pipeline API/域适应） | DW | 35 页 |
| 讲透PyPOTS | 时序缺失数据插补工具箱（WenjieDu） | DW | 27 页 |
| 讲透PyTorch源码 | PyTorch 源码深度学习专区（本目录最全链专题） | DW+图谱+OB+精读 | DW 80 页；图谱 4730n；精读 10 篇 |
| 讲透pytorch_geometric | 图神经网络库（消息传递/数据结构） | DW | 44 页 |
| 讲透pytorch-lightning | Lightning-AI 训练框架（LightningModule 体系） | DW | 32 页 |
| 讲透ray | 分布式计算全家桶（Core/Data/Serve/RLlib） | DW | 36 页 |
| 讲透RDMA | RDMA/网络栈 42 仓组（deepwiki 全量+图谱） | 组：DW×42+图谱 | DW 25 仓 INDEX；台账在源仓 |
| 讲透rl | pytorch/rl=TorchRL（tensordict 生态 RL） | DW | 63 页 |
| 讲透rl-baselines-zoo | SB3 官方训练 zoo（超参配置矩阵） | DW | 18 页 |
| 讲透RLinf | RL 基础设施（配置/编排/多后端） | DW | 52 页 |
| 讲透rlpyt | 研究型 RL 库（astooke，单文件可读） | DW | 26 页 |
| 讲透rl-tools | C++ 模板 RL 库（嵌入式友好） | DW | 40 页 |
| 讲透safetensors | huggingface 安全张量序列化格式 | DW | 19 页 |
| 讲透SimpleVLA-RL | VLA 模型 PPO 训练（PRIME-RL） | DW | 33 页 |
| 讲透skorch | sklearn×PyTorch 桥（fit/.score 接口） | DW | 45 页 |
| 讲透skrl | 简化 RL 库（IsaacGym/IsaacLab 生态） | DW | 22 页 |
| 讲透slang | SystemVerilog 语言服务器/编译器前端（MikePopoloski） | DW | 31 页 |
| 讲透smg | smg-project LLM 服务网关（路由/worker/协议解析） | DW | 42 页 |
| 讲透smoothquant | W4A8 平滑量化（MIT-Han-Lab） | DW | 15 页 |
| 讲透speech-projects | **空壳**（speech-asr 线 2026-11-23 建的 8 个语音清单子目录：awesome-voice-agents／awesome-ai-voice／audio-ai-hub 等，全空未抓取） | 无 | 0 文件（8 空子目录） |
| 讲透streaming-llm | 注意力 Sink 流式推理（mit-han-lab） | DW | 17 页 |
| 讲透streaming-vlm | 流式视频 LLM（训练+推理系统） | DW | 35 页 |
| 讲透systemd | systemd init 系统（网络/启动/容器） | DW | 42 页 |
| 讲透temporal-shift-module | TSM 视频识别（时间位移模块） | DW | 23 页 |
| 讲透tensordict | pytorch/tensordict 张量字典数据结构 | DW | 47 页 |
| 讲透tensorly | 张量分解库（CP/Tucker） | DW | 30 页 |
| 讲透TensorRT | pytorch/TensorRT（Dynamo/TorchScript 前端→TRT） | DW | 52 页 |
| 讲透Termux | termux org 63 仓组（Android 终端环境） | 组：DW+图谱+EX | DW 24 仓；四仓图谱 4495n；EX 48 |
| 讲透tianshou | thu-ml 国产 RL 库（策略/收集/训练器） | DW | 48 页 |
| 讲透tiatoolbox | 组织病理图像分析（TIA） | DW | 27 页 |
| 讲透tinyml | TinyML 研究（TinyTL 设备端学习/NetAug） | DW | 6 页 |
| 讲透tokenspeed | lightseekorg 推理加速组件族（kernel/MLA/scheduler） | DW | 39 页 |
| 讲透torchdistill | 知识蒸馏框架（yoshitomo-matsubara） | DW | 18 页 |
| 讲透torchgeo | 地理空间 ML（数据集/预训练权重） | DW | 35 页 |
| 讲透torchmetrics | Lightning-AI 指标库（分类/回归/图像） | DW | 51 页 |
| 讲透torchquantum | 量子计算库（MIT-Han-Lab，电路构建） | DW | 29 页 |
| 讲透torchrec | 推荐系统 Embedding（分布式训练） | DW | 23 页 |
| 讲透torchsparse | 点云稀疏卷积（MIT-Han-Lab） | DW | 26 页 |
| 讲透torchtitan | pytorch Llama 级预训练（并行策略/模型系统） | DW | 69 页 |
| 讲透trainer | kubeflow 训练控制器（K8s CRD+SDK） | DW | 42 页 |
| 讲透TTRL | Test-Time RL 无奖励强化学习（PRIME-RL） | DW | 26 页 |
| 讲透TVM | apache/tvm 编译器（旧架构快照+大清洗勘误） | DW（旧代）+勘误 | 44 页（@旧快照） |
| 讲透uni-agent | verl-project agent 网关+沙箱（RL 训练用） | DW | 34 页 |
| 讲透unsloth | unslothai 高效微调库（性能优化） | DW | 80 页（02-透 有同名全链仓） |
| 讲透verl | volcengine/verl RL 训练框架（PPO+Ray） | DW | 87 页 |
| 讲透verl-omni | 扩散模型 RL 训练（verl 系） | DW | 35 页 |
| 讲透verl-tool | 工具 agent 训练（TIGER-AI-Lab，verl 系） | DW | 51 页 |
| 讲透vision | pytorch/vision=torchvision（transforms/模型） | DW | 26 页 |
| 讲透visualtorch | 模型结构可视化（willyfh） | DW | 24 页 |
| 讲透xla | pytorch/xla（XLA 设备+SPMD） | DW | 29 页 |
| 讲透zeus | ml-energy GPU 能耗测量与优化 | DW | 41 页 |

## 异常盘点（2026-11-20 实测）

1. **空壳目录 5 个**：`讲透分析进阶`/`讲透实分析`/`讲透Artin抽代`（各含一个空的 exercises/ 子目录）、`讲透图`/`讲透优化`（完全空）。均为数学笔记预留位，无任何文件。**第 6 个（2026-12-07 对账补记）**：`讲透speech-projects`（2026-11-23 建，8 个语音清单子目录全空，0 文件；speech-asr 线的占位组，同名本地克隆集群在 `/usr-data/data2/repos/speech-projects/`，其主力仓 livekit/agents 已在 02-透 全链）。
2. **跨层同名仓 4 个（与 02-透 重复）**：`讲透awesome-deepseek-integration`（02-透 版含图谱+OB+EX，本目录版 DW 30 页）、`讲透fastai`（02-透 全链 vs 本目录 DW 20 页）、`讲透unsloth`（02-透 全链 vs 本目录 DW 80 页）、`讲透LocalDeepResearch-upstream`（上游 LearningCircuit 主仓镜像，02-透 的 讲透LocalDeepResearch 为下游版）。引用时按需选层：要 wiki 读本层，要图谱/精讲读 02-透。
3. **无 README 的 DW 仓约 100 个**：本层绝大多数为纯 deepwiki 镜像（目录内仅 deepwiki/），定位信息以 `deepwiki/INDEX.md` 头部 slug+章节清单为准——本表定位列即从中提炼。
4. **旧快照仓**：`讲透TVM` 的 DW 基于旧架构期快照（relay/TE schedule/AutoTVM 已在上游删除），INDEX.md 头部自带 2026-09-07 八条勘误，引用前必读。
5. **组级仓**：`讲透RDMA`（42 仓）、`讲透Termux`（63 仓）、`讲透learn`（2 清单仓）为组目录，内部再按仓分子目录；状态表/台账在各自 README。
6. **非 DW 形态仓**：`讲透国产GPU栈逆向`（4 报告）、`讲透CUDA-Stack-RE`（逆向 REPORT v1.7）、`讲透eBPF`（288 条资源消化）、`讲透JARVIS`（单篇讲透.md）、`讲透Open-AutoGLM`（研究报告）、`讲透project-proposals`（repo-docs 兜底）、`讲透F-Stack`/`讲透passt`（知识文档+understand，图谱在源仓）。

## 使用说明

- **找仓**：目录名即仓名（本机 ls 排序不区分大小写）；先按本表品类定位，纯 DW 仓直接进 `deepwiki/INDEX.md` 按章节导航。
- **查 slug**：各仓 INDEX.md 第一行即上游 `org/repo` 全名，与 02-透/05-侦 跨层对账时以 slug 为准。
- **跨层分工**：02-透=深度全链层（图谱/OB/EX），03-查=泛查询层（以 DW 广度为主），同名仓两层产物互补不冲突。
- **跨仓专题速查**：PyTorch 官方系（PyTorch源码/vision/audio/data/rl/tensordict/ao/xla/ignite/torchtitan）；RL 全家（verl/verl-omni/verl-tool/uni-agent/AReaL/RLinf/TTRL/tianshou/skrl/rlpyt/rl-tools/d3rlpy/chainerrl/DeepRL）；MIT-Han-Lab 线（llm-awq/smoothquant/once-for-all/proxylessnas/bevfusion/efficientvit/tinyml/torchsparse/torchquantum/streaming-* /gan-compression/data-efficient-gans/temporal-shift-module）；KV 缓存线（LMCache/Mooncake/profile-data）。
