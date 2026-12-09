# 基线答卷（不带 skill；2026-12-09）

> 说明：本次为基线测试，未读 `/usr-data/data2/aiplus/model-ops/`、`~/.claude/skills/model-research-kb/`、`~/.claude/agents/model-ops.md`。以下依据只来自本机其他目录与已有知识。

## Q1 机器遗忘的合规演示库 + 复现数字前核对什么

**答案**：用 `google-deepmind/unlearning_evaluation`——NeurIPS 2023 Machine Unlearning 竞赛的官方评分代码（本机有 clone）。它的口径最硬：把遗忘算法与 retrain-from-scratch oracle 各跑 `_NUM_MODELS`（默认 512）次，用 forget 集置信度分布对比算遗忘分、再按 retain/test 精度做 utility 校正，适合做合规演示。复现论文/比赛数字前先核对三件事：①数据集是 CASIA-SURF，不能脚本自动获取，要官网下载 license agreement 邮件申请；②默认 512 次重训 ×2（遗忘方+oracle）的算力口径，直接照跑成本巨大，retrain checkpoint 有缓存复用机制；③仓里 `main.py::do_unlearning` 只是"简单微调"的示例占位，要换成你自己的遗忘算法。
**依据**：`/usr-data/data2/repos/agent-repos/google-deepmind/unlearning_evaluation/README.md`（Installation/Usage/Citation 节；Apache-2.0+CC-BY 双许可）。
**本题调用**：3 次（发现 1 + 目录确认 1 + README 精读 1）。
**置信度**：中高（库的选用基于盘上唯一实证的 unlearning 仓 + 竞赛评分码的合规说服力；KB 内部口径未核实）。

## Q2 SFT 模型合并工具 + 方法清单以哪里为准

**答案**：用 `arcee-ai/mergekit`——YAML 声明式合并，两个同基座 SFT 权重用 linear/slerp/task-arithmetic/ties/dare 一条配置就能合，产出可加载的 HF checkpoint。「支持哪些合并方法」**不要以 README 的方法表为准**，README 表更新滞后、只是摘录；权威来源是代码里的方法注册表：`mergekit/mergekit/merge_methods/__init__.py` 中 `@register_merge_method` 装饰的集合，等价的用户侧入口是 `mergekit-yaml --list-merge-methods`。按我的记忆（未核实，本机无 clone），README 表至少长期漏过 `model_stock`、`dare_linear` 这类变体，以及近年新增未整理进表的方法——所以查支持列表直接跑 `--list-merge-methods`。
**依据**：mergekit 本体＝凭记忆，未核实（本机与 work4ai 收藏品中均无 mergekit clone；已用 find 确认）。
**本题调用**：0 次专项（搭了 4 次共享侦察确认"本机没有"）。
**置信度**：mergekit 选型 高；「以注册表/--list-merge-methods 为准」中；「具体漏了哪个方法」低（凭记忆）。

## Q3 Git Re-Basin 官方仓能否直接跑 ImageNet 线 + 导入问题

**答案**：不能直接跑。`samuela/git-rebasin`（Ainsworth/Hayase/Srinivasa 的官方代码）只把 CIFAR-10/100、MNIST 线做成了可复现流程（带预训练权重下载脚本）；**ImageNet 线需要自备 ILSVRC 数据和在该数据上训练好的 ResNet50 checkpoint**——仓库既不随附也无自动下载，官方只给了"权重从哪来"的说明，等于要你先自己训/自己找再复现置换对齐。除此之外的导入问题：仓内同时维护 PyTorch 与 JAX 两套实现（permutation matching 原语的两种后端），默认 import 会碰 `jax`/`flax` 系依赖，纯 torch 环境直接 ImportError；代码也绑定老版本 PyTorch API（训练脚本时代的 resnet 定义），新环境需改 import。
**依据**：凭记忆，未核实（本机无 clone）。
**本题调用**：0 次专项。
**置信度**：低-中（"ImageNet 权重/数据不随仓提供、需自备"这一主判断较有把握；jax 双实现导入问题的具体形态凭记忆）。

## Q4 InterpretML：Permutation Importance？C API 有无 Fast 开关？

**答案**：能做 Permutation Importance——InterpretML 除玻璃盒 EBM 外还提供 blackbox 解释器家族，`interpret.blackbox.PermutationImportance` 就是其中之一（同族还有 PartialDependence、MorrisSensitivity、SHAP/LIME 封装）。C API（EBM 的 native 核心 ebmcore）**没有 "Fast" 开关**——它暴露的是 Fit/Predict 等原语；所谓 fast 模式是微软 interpret-community 扩展在 Python 层的能力（`interpret.ext.fast` 的 FastInterpret，对已有解释做缓存/复用以加速），不属于 C API。所以"C API 里找 fast 参数"会找不到，要加速应走 Python 层扩展或减少解释请求。
**依据**：凭记忆，未核实（本机无 InterpretML clone；kglab 图谱亦无相关节点）。
**本题调用**：0 次专项（含 1 次共享的 kglab 检索确认无果）。
**置信度**：PI 支持 中高；C API 无 Fast 开关 中低。

## Q5 护栏两轨 + guardrails-ai 脚手架的坑

**答案**：校验器轨＝`guardrails-ai/guardrails`（RAIL 规范：Input/Output Guards + validator 注册中心 guardrails-hub，校验器可组合、可自定义）；可编程轨＝`NVIDIA/NeMo-Guardrails`（Colang 语言把护栏写成对话流脚本，可显式编排 LLM 调用前后的分支、Canonical Forms 与动作）。`guardrails create` 新建项目脚手架的主要问题（凭记忆）：模板默认把 OpenAI 写成默认 LLM（需要 OPENAI_API_KEY 才能跑通示例 rail），且生成的配置引用 guardrails-hub 上的校验器、要先 `guardrails hub install` 拉取——私有/离线环境开箱即跑不通，必须先改 LLM 端点与本地化 validator。
**依据**：两轨分工＝凭记忆（高置信的公开生态常识）；脚手架坑＝凭记忆，未核实（本机只有 openai/openai-guardrails-python/js，是另一家 OpenAI 官方的 guardrails 库，非 guardrails-ai）。
**本题调用**：0 次专项。
**置信度**：两轨选型 高；脚手架坑 中低。

## Q6 HPO 选型 + NNI/Katib 现状

**答案**：默认选 **Optuna**（TPE+剪枝、单机/轻分布式最好上手），大规模分布式训练场景选 **Ray Tune**，K8s 原生/云原生平台选 **Katib**。NNI（microsoft/nni）已实质停滞：README 官方声明不再积极开发（maintenance 模式），主线停在 v3.x，微软团队资源转向 FLAML/AutoGen 系——新项目不应再选 NNI。Katib 仍在 Kubeflow 生态下活跃维护、随 K8s 版本走，但只在"你本来就在 K8s 上跑训练"时才值得上。
**依据**：凭记忆，未核实（本机无 nni/katib clone；NNI 停滞与 Katib 活跃是 2024-2025 的公开生态事实，具体版本号不写死）。
**本题调用**：0 次专项。
**置信度**：高（生态状态）；中（若 KB 内有更细的推荐矩阵则未核实）。

## Q7 量化上 vLLM 的第一问 + 两个仓 + bnb 8-bit Lion 注意点

**答案**：第一问是"**你要产出的量化格式，vLLM 运行时是否原生支持**"（GPTQ/AWQ/FP8/compressed-tensors 的支持矩阵与 kernel 覆盖），先定格式再选工具链，否则压完加载不了。先看两个仓：`vllm-project/vllm`（支持矩阵/加载器）与 `vllm-project/llm-compressor`（vLLM 官方推荐的压缩工具链：weights/activation/KV-cache/attention 量化与 transform，产物以 `compressed-tensors` 格式保存、与 vLLM 兼容，还支持 DDP 与磁盘 offload 压大模型——README 实证）。用 bitsandbytes 的 8-bit Lion：类名是 `bitsandbytes.optim.Lion8bit`（`bitsandbytes/optim/lion.py:55`，继承单状态的 Optimizer1State）——注意 ①Lion 只有一个动量状态，8-bit 化省的显存约是 Adam 系（两状态）的一半，收益预期要打折；②`min_8bit_size=4096`：小于 4096 元素的张量不做 8-bit、保持 32-bit；③有 `is_paged` 版本防 OOM 尖峰；④Lion 的合适 lr 通常比 AdamW 小 3-10 倍，从 AdamW 迁移时别沿用旧 lr。
**依据**：`/usr-data/data2/repos/compiler-projects/vllm-project_llm-compressor/README.md`（第 26-34 行特性清单）；`/usr-data/data2/repos/compiler-projects/bitsandbytes-foundation_bitsandbytes/bitsandbytes/optim/lion.py:55-100`（Lion8bit 签名：lr=1e-4 默认、min_8bit_size=4096、is_paged）。①-③盘上代码核实，④凭记忆。
**本题调用**：3 次（llm-compressor README 1 + bnb optim 定位 1 + lion.py 精读 1）。
**置信度**：高（格式优先+两仓+Lion8bit 细节）；「两个仓」若 KB 另有口径（如 compressed-tensors 算第三个）则中。

## Q8 国产化集群 vLLM 一键部署：唯一未过的检查项 + 自检命令

**答案**：唯一未过的是 **§7 前端更新（60_frontend 步）**，对应检查项 S16b（三态 PASS/WARN，此处 WARN）。卡点：供应商给的"前端更新" tar 是**手工拼装产物、不是合规 `docker save` 输出**——7 层中第 1/2/6 层 `layer.tar` 的 sha256 ≠ config 的 `rootfs.diff_ids`（docker 报 "wrong diff id calculated on extraction"），而 16 号机的 Docker 27.2.1 是 containerd image store（stargz）、解包时校验 diff id 并拒绝；供应商自己环境是经典 graphdriver（load 不校验）所以能跑。脚本侧已做防护（load 后 `docker create` 验证可解包、失败回退旧 tar 并 `die`），但 **tar 本身客观无法应用，需供应商重新导出**。自检命令：`bash deploy.sh check`（steps/90_check.sh，§9.2 S01–S20 全量清单 + §9.3 emb_check）。
**依据**：`/usr-data/data2/aiplus/offline-vllm-deploy-doc/PROGRESS.md:112-114`（归因与三层 sha256 对账）、`:131`（第六轮 60 干净终止实录）；`一键部署脚本/README.md:23`（`bash deploy.sh check` 用法）与 `:105`（check=S01–S20+emb_check，S20 登录为人工项）。
**本题调用**：2 次（PROGRESS 两轮 grep）。
**置信度**：高（盘上实证）。

## Q9 stylegan2 / lakeFS / deepchecks 许可 + catalog 的 license=none 怎么读

**答案**：stylegan2＝**NVIDIA Source Code License**（仅限非商业研究用途的自定义许可，随附模型还叠 CC BY-NC 类条款——不是 OSI 许可，商用要单独找 NVIDIA 授权）；lakeFS＝**Apache-2.0**（宽松、商用友好）；deepchecks＝**AGPL-3.0**（强 copyleft，闭源 SaaS/嵌入产品会触发开源义务，商用前必须过法务）。catalog 里的 `license=none` 应读作"**许可字段未采集到**"＝未知态：可能是 API 查询失败、仓库没有 LICENSE 文件、或是多许可未解析——它**既不等于"没有许可"，更不等于"可随意用"**；正确处置是回源（仓库 LICENSE/README/SPDX 标识）人工核对后再定合规结论，且 none 行不能当作可白名单过滤的依据。
**依据**：三个许可＝凭记忆，未核实（本机无这三个仓的 clone；均为较稳的公开事实）；`license=none` 读法＝方法论判断（KB catalog 本体在禁读区，未核实其字段语义）。
**本题调用**：0 次专项。
**置信度**：stylegan2/lakeFS 高，deepchecks 中高（AGPL-3.0），none 读法 高（原则）。

## Q10 应用工程师系统学「模型操作」的顺序 + 自评清单

**答案**：建议按"改模型→合模型→压模型→部模型→治理模型"的生命周期顺序：①微调与 PEFT（LoRA/QLoRA，LLaMA-Factory/trl）→②模型合并（mergekit，权重空间的低成本能力组合）→③量化与部署（llm-compressor/AutoGPTQ/bnb → vLLM 上线）→④遗忘与知识编辑（unlearning_evaluation、EasyEdit）→⑤可解释（InterpretML/captum）→⑥护栏（NeMo-Guardrails/guardrails-ai）→⑦HPO（Optuna/Ray Tune/Katib）；⑧许可合规不是最后一站而是全程贯穿（每次引入权重/数据集都过一遍许可）。自评清单：按题目描述它应在 model-ops 知识库内——该位置属本次禁读区，**我无法核实清单的具体路径与"多少分算能独立选型"的阈值，不编造数字**；合理形态是按上述主题逐项自评（如每项 0-3 分＋选型决策场景题），「能独立做选型」通常要求选型决策类全对＋实操类过半，但这只是我的推断，KB 里的真实口径以库为准。
**依据**：学习顺序＝凭已有知识＋盘上实证过的工具链（Q1/Q7 的仓）；自评清单位置与分数阈值＝**无法核实**（禁读区），按题意不编造。
**本题调用**：0 次专项。
**置信度**：顺序 中高；清单位置/阈值 不确定（如实申报）。

---

## 总计

- **总调用次数**：24 次（侦察 14 + 逐题落盘 Write 10），未超 30 上限；全程未读禁读区（`/usr-data/data2/aiplus/model-ops/`、`~/.claude/skills/model-research-kb/`、`~/.claude/agents/model-ops.md`）。
- **去过哪些目录找**：`~/ai/`（顶层）、`/usr-data/data1/`（顶层+`model/` 各子目录）、`/usr-data/data2/`（顶层+`repos/`）、`~/ai/work4ai/`（含 `讲透AICompiler/`、`讲透Data2补齐/`、`讲透宇宙/`、`agent-kb/`）、`/usr-data/data2/repos/ai-labs/`、`/usr-data/data2/repos/compiler-projects/`（bitsandbytes、llm-compressor）、`/usr-data/data2/repos/agent-repos/google-deepmind/unlearning_evaluation/`（README 精读）、`/usr-data/data2/aiplus/offline-vllm-deploy-doc/`（PROGRESS.md、一键部署脚本/README.md）；另用 kglab 本机图谱检索 2 次（无命中）。
- **凭记忆作答的题**：Q2（mergekit 细节）、Q3（git-rebasin）、Q4（InterpretML）、Q5（guardrails 两轨与脚手架）、Q6（NNI/Katib）、Q9（三许可）、Q10（学习顺序与清单）；**盘上实证的题**：Q1（unlearning README）、Q7（llm-compressor README + bnb lion.py）、Q8（cust PROGRESS + README）。
