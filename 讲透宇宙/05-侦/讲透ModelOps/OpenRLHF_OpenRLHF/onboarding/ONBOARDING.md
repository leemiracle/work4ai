# OpenRLHF ONBOARDING（commit 2649449 / v0.11.3）

> 知识源：本仓 understand 图谱（395 节点 / 673 边 / 15 层 / 16 步 tour，`/usr-data/data2/aiplus/rl/repos/OpenRLHF/OpenRLHF/.understand-anything/knowledge-graph.json`）＋ 源码逐行核实。所有行号锚已按 `nl -ba` 口径验证。仓内有 45 个文件（tests/ 16 个测试、examples/scripts/ 18 个启动脚本、docs/、dockerfile/ 等）被图谱有意裁掉、未入图，本文提到时会注明。

## 1. 这是什么项目

OpenRLHF 自我定位（README.md:31）：**首个把 Ray + vLLM 分布式架构与统一 agent 范式结合的高性能、生产级开源 RLHF 框架**。它把一条 RLHF 流水线拆成四类模型进程（Policy / Reference / Critic / Reward）加一组 vLLM 推理引擎，用 Ray 做调度（README.md:92-93 明说 Ray 把 Actor/Reward/Reference/Critic 分到不同 GPU）、用 DeepSpeed ZeRO 做训练侧显存优化（README.md:100）、用 vLLM 吃掉「RLHF 训练 80% 的时间花在采样生成上」这个瓶颈（README.md:97-98）。

算法谱系分两线：

- **RL 线**：PPO / REINFORCE++ / GRPO / RLOO 及其变体——见 `openrlhf/trainer/ppo_trainer.py:452` 的类 docstring（"Trainer for PPO / REINFORCE++ / GRPO / RLOO and their variants. Single Controller with Multiple ActorGroups"）。优势估计器在 `openrlhf/trainer/ppo_utils/experience_maker.py:268-275` 分派：rloo / reinforce_baseline / dr_grpo / group_norm / flash_reinforce（另有 gae / reinforce 走 `:325` 附近分支）。
- **监督线**：SFT（packing 支持）、RM、DPO 及 IPO / cDPO 变体（`openrlhf/cli/train_dpo.py:240` 的 `--model.ipo_enable`、`:243-244` 的 `--model.label_smoothing` 注释即 cDPO）。

之上还有 **Agent RL 多轮范式**：单轮模式是默认（README.md:212 "Single-Turn Mode (Default - 99% of use cases)"），多轮靠 `--train.agent_func_path` 挂用户自定义执行器（README.md:221），可以配 OpenAI 兼容服务执行器（README.md:222）与异步流水线 `--train.async_enable`（README.md:223）。

成熟度：v0.11.3（`version.txt:1` 单行，版本号单一来源）。有 16 个测试文件但**未入图**（`tests/test_agent.py` 等，见 §6），CI/规约见仓根 `AGENTS.md`。注意 README.md:35 顶部横幅推荐的是 NVIDIA Molt——**别的框架的推荐挂在自家 README 顶部**（勘误条目，见 §7）。

## 2. 五分钟架构

两条训练路径，入口命令完全不同：

**① 单线（单进程 deepspeed 启动）**：`deepspeed --module openrlhf.cli.train_sft`（README.md:357-358；RM 是 `:395-396`）。装配链：CLI 装配（`openrlhf/cli/train_sft.py:12` 的 `train(args)`：get_strategy → 建模型 → 建数据集）→ `openrlhf/datasets/`（SFT/Reward/Prompt 三种 Dataset）→ `openrlhf/models/`（Actor 封装 + 损失族）→ `openrlhf/trainer/{sft,rm,dpo}_trainer.py` 的 `fit` 循环（`train_sft.py:144` 调 `trainer.fit`）→ `openrlhf/utils/deepspeed/` 的 `DeepspeedStrategy` 承接一切 DeepSpeed 细节。

**② Ray 线（分布式 PPO）**：`ray job submit … -- python3 -m openrlhf.cli.train_ppo_ray`（README.md:447-449）。`openrlhf/cli/train_ppo_ray.py` 建 placement group（`:49`，strategy="PACK"）与四组模型 actor——Policy / Reference / Critic / Reward（README.md:92-93；Policy 组在 `train_ppo_ray.py:84-87`）＋ vLLM 引擎组（`:66` `create_vllm_engines`）→ 按 `--train.async_enable` 二选一训练器（`:145-148`：异步 `PPOTrainerAsync as PPOTrainer`，否则同步 `PPOTrainer`）→ 真正干活的进程侧是 `openrlhf/trainer/ray/ppo_actor.py`（PolicyModelActor 内嵌 ActorPPOTrainer）与 `ppo_critic.py`（CriticModelActor）→ 经验流转全在 `openrlhf/trainer/ppo_utils/`（经验制造、回放、KL 控制、长度惩罚）。

```mermaid
flowchart LR
  subgraph 单线["单线（deepspeed --module）"]
    A[cli/train_sft·rm·dpo] --> B[datasets/]
    A --> C[models/ Actor+Loss]
    A --> D[trainer/{sft,rm,dpo}_trainer]
  end
  D --> E[utils/deepspeed<br/>DeepspeedStrategy]
  subgraph Ray线["Ray 线（python3 -m cli.train_ppo_ray）"]
    F[train_ppo_ray.py<br/>placement group+四组 actor+vLLM 引擎] --> G{async_enable?}
    G -->|同步| H[ppo_trainer.py<br/>PPOTrainer]
    G -->|异步| I[ppo_trainer_async.py<br/>PPOTrainerAsync]
    H & I --> J[ray/ppo_actor.py<br/>PolicyModelActor]
    H & I --> K[ray/ppo_critic.py<br/>CriticModelActor]
    F --> L[ray/vllm_engine.py<br/>RolloutRayActor]
  end
  J & K --> M[ppo_utils/<br/>经验·回放·KL·长度惩罚]
  M --> E
```

README 自己的架构图 `docs/openrlhf_architecture.svg` **未入图**（.understandignore 裁掉了 docs/ 目录的图片）。

## 3. 目录地图

图谱 15 层归并成五组：

| 组 | 覆盖图谱层 | 代表文件锚 |
|---|---|---|
| **项目总览** | 项目总览与打包 | `README.md:82`（Architecture Foundation 节）、`setup.py:75-82`（依赖与 extras）、`version.txt:1` |
| **单线训练** | CLI 训练入口＋数据集层＋模型层＋单线训练器 | `openrlhf/cli/train_sft.py:12`、`openrlhf/datasets/reward_dataset.py:48`、`openrlhf/models/actor.py:54`、`openrlhf/trainer/sft_trainer.py:13` |
| **分布式基础设施** | DeepSpeed 策略层＋Ray 基座与 vLLM 引擎＋通用/数学工具 | `openrlhf/utils/deepspeed/deepspeed.py:37`、`openrlhf/trainer/ray/launcher.py:202`、`openrlhf/trainer/ray/vllm_engine.py:34`、`openrlhf/utils/math_utils.py:411` |
| **PPO 主干** | 同步/异步 PPO 训练器＋ppo_utils＋Ray PPO 进程侧 | `openrlhf/trainer/ppo_trainer.py:450`、`openrlhf/trainer/ppo_utils/experience.py:29`、`openrlhf/trainer/ray/ppo_actor.py:494` |
| **工具、Agent 与示例、服务** | Agent RL 执行器框架＋示例＋服务与小工具 | `openrlhf/utils/agent.py:32`、`examples/python/reward_func.py:4`、`openrlhf/cli/serve_rm.py:16`、`openrlhf/cli/lora_combiner.py:10` |

一组一句话：总览层回答「怎么装怎么跑」；单线三层是「数据→模型→训练器」的经典三段式；分布式基础设施是全仓复用的 DeepSpeed 唯一桥＋Ray/vLLM 引擎基座；PPO 主干把 RLHF 主循环切成训练器（编排）与进程侧（干活）；工具/Agent/示例层是自定义奖励与多轮环境的扩展面。

## 4. 核心子系统深读

**① DeepspeedStrategy——全仓训练侧与 DeepSpeed 的唯一桥**（`openrlhf/utils/deepspeed/deepspeed.py:37`，752 行）。所有训练器（单线与 Ray 进程侧）都经 `get_strategy` 拿到它。`setup_distributed`（`:82`）里 `deepspeed.init_distributed` 后建 3D device mesh：dp/sp/tp 三维（`:102-108`，sp 是 ring attention 维、tp 是 AutoTP 维）。检查点管理是它最精细的部分：`save_ckpt`（`:685`，默认 `max_num=3` `:690`）按 `metric.json`（`:42` 常量）做轮换逐出——best 目录受保护不计数（`:699` 判 is_best、`:709` rmtree 旧 best），regular 目录按「无 metric 优先删→metric 最差→最旧」排序（`:739-740`），且 metric 文件在存盘成功后才写（`:760-762`，防孤儿 metric）。EMA 权重平均在 `moving_average`（`:503`，beta=0.992）。

**② PPO 经验流水线**。`SamplesGenerator`（`openrlhf/trainer/ppo_utils/samples_generator.py:40`）从 dataloader 抽 prompt 批，`_dispatch_prompts_to_vllm` 用**最小堆按各引擎未完成请求数做负载均衡分发**（`:213-214` engine_heap + heapq.heapify）；vLLM 生成后进 `RemoteExperienceMaker`（`openrlhf/trainer/ppo_utils/experience_maker.py:19`）——持 actor/critic/reward/initial 四个 RayActorGroup 异步四路 forward（`make_experience` `:113`），再做奖励整形与优势估计（`:268-275` 按 estimator 名分派）；经验落 `NaiveReplayBuffer`（`openrlhf/trainer/ppo_utils/replay_buffer.py:17`），`setup_dynamic_batch`（`:91`）跨 DP 用 all_reduce（MIN/MAX/SUM，`:105/:130/:161`）对齐步数并借 seqlen 均衡分桶，产出四张预算表（`:174-177`：dynamic_sample_loss_scale / dynamic_batch_num_tokens / dynamic_global_batch_size / dynamic_optimizer_step）；最后 `ActorPPOTrainer.training_step`（`openrlhf/trainer/ray/ppo_actor.py:259`）/`CriticPPOTrainer.training_step`（`ppo_critic.py:121`）消费。

**③ Ray actor 基座与 vLLM 权重广播**。`RayActorGroup`（`openrlhf/trainer/ray/launcher.py:202`）起 master/worker actor 链、提供 `async_run_method*` 批量派发；静态模型 worker 是 `ReferenceModelActor`（`:104-105`）与 `RewardModelActor`（`:157-158`），均 `@ray.remote(num_gpus=1)`。vLLM 侧 `RolloutRayActor`（`openrlhf/trainer/ray/vllm_engine.py:33-34`）暴露 generate/update_weight/sleep/wake_up；权重同步两条路：`update_weight`（`:115`，broadcast）与 `update_weight_cuda_ipc`（`:121`，IPC handle）。真正的接收端 `WorkerWrap`（`openrlhf/trainer/ray/vllm_worker_wrap.py:1`）是**以点分字符串挂进 vLLM `worker_extension_cls` 的**（`vllm_engine.py:267`）——所以它在图谱里没有常规 import 入边，但它是真代码。

**④ 同步 vs 异步拆分**。同步线：`PPOTrainer`（`openrlhf/trainer/ppo_trainer.py:449-450`，@ray.remote）串行跑 `train_step`（`:213`：make_experience_batch→ppo_train）→`ppo_train`（`:266`）→`broadcast_to_vllm`（`:300`）。异步线（`openrlhf/trainer/ppo_trainer_async.py`）把「生成」与「训练」拆成两个子 actor：`GenerateSamplesActor`（`:37-38`）＋`TrainingActor`（`:167-168`，继承 BasePPOTrainer），`PPOTrainerAsync`（`:268-269`）只做编排（Queue＋rollout_slots 信号量背压）；`VLLMLock`（`:19-20`，跨 actor 互斥锁）保证生成与权重广播不在同一批引擎上重叠。对应 README 性能表的 Async 模式（README.md:738「Highest throughput」）。

**⑤ Agent RL 执行器框架**（`openrlhf/utils/agent.py`）。两个 ABC 定契约：`AgentExecutorBase`（`:13`，单抽象方法 execute）与 `AgentInstanceBase`（`:19`，reset/step 协议）——「执行器＝episode 循环、实例＝环境」。`MultiTurnAgentExecutor`（`:32`）每个 prompt new 一个实例（`:39` **同步构造** `self.agent_instance_cls()`）跑 obs→generate→step→feedback 循环；`SingleTurnAgentExecutor`（`:188`）单轮生成＋双通道奖励：`.py` 文件走 importlib 加载 `reward_func`（`:202` spec_from_file_location）或 HTTP 远程 RM。由 `vllm_engine.py` 按 `--train.agent_func_path` 动态加载（README.md:221）。

## 5. 新人第一周路线

按 tour 16 步压缩成 5 天：

- **第 1 天（总览）**：读 `README.md` 全文（重点 `:82-101` 三支柱、`:357-358`/`:447-449` 两类启动命令、`:729-739` 性能调优表）；读 `AGENTS.md`（31 行，工程硬规约）；跑通安装：`pip install -e .`（`setup.py:75` install_requires＋`:77` `extras_require["vllm"]`）。tour 第 1-2 步。
- **第 2 天（单线）**：精读 `openrlhf/cli/train_sft.py`（336 行）＋`datasets/sft_dataset.py`＋`trainer/sft_trainer.py`，对照 `cli/train_rm.py`（看 `:152-155` 把 value_head_prefix 写进 config）与 `cli/train_dpo.py`（看 `:42` ref_model 与 `:240/:243-244` IPO/cDPO 参数）。命令用 README.md:357-358（**需要 GPU 与模型权重**，`deepspeed` 启动单机多卡即可）。tour 第 3、5 步。
- **第 3 天（模型＋策略）**：`models/actor.py`（LoRA/QLoRA/4bit/Liger 旋钮）、`models/loss.py`（PolicyLoss 的 clip 与 DPOLoss）、`models/utils.py`（Schulman k1/k2/k3 KL）；然后 `utils/deepspeed/deepspeed.py` 通读 `__init__`/`setup_distributed`/`save_ckpt`。tour 第 6、8 步。
- **第 4 天（同步 PPO）**：`trainer/ppo_trainer.py` 的 `train_step→ppo_train→broadcast_to_vllm` 主循环；`ppo_utils/` 五件套（experience/experience_maker/samples_generator/replay_buffer/kl_controller＋length_penalty）。**需要 Ray 集群（本地 `ray start --head` 即可）＋多卡＋vLLM 引擎**（README.md:447-449 的 ray job submit 形式）。tour 第 9、10 步。
- **第 5 天（异步＋Agent）**：`ppo_trainer_async.py` 的三 actor 拆分；`cli/train_ppo_ray.py` 总装配（`:145-148` 的同步/异步分叉）；Agent 线读 `utils/agent.py`＋`examples/python/agent_func.py`（72 行最小示例）＋`agent_func_openai_server_executor.py`（README.md:703-705 命令）。**gem 示例 `agent_func_gem_multiturn.py` 按原样跑不起来**（见 §7 坑③）。tour 第 11-16 步。

## 6. 构建与测试

- **环境**：Python ≥ 3.10（`setup.py:82`）；核心依赖以 `requirements.txt` 29 行为准——四项精确 pin：`deepspeed==0.19.6`（`:5`）、`flash-attn==2.8.3`（`:7`）、`ray[default]==2.55.0`（`:19`）、`transformers==5.15.0`（`:26`）。可选 extras（`setup.py:76-80`）：`vllm`（==0.29.0）、`vllm_latest`（>=0.29.0）、`ring`（ring_flash_attn）、`liger`（liger_kernel）。
- **打包**：`pyproject.toml` 只有 `[build-system]`（`:1-7`，build-backend=setuptools.build_meta）与 isort/black/ruff/pytest 工具配置，**包元数据全在 `setup.py`**（92 行）；版本号单一来源 `version.txt:1`（0.11.3），nightly 分支由 `OPENRLHF_BUILD_MODE` 环境变量驱动（`setup.py:9`、`:12`）。平台 tag 硬编码 `manylinux1_x86_64`（`setup.py:52-53`）。
- **测试与验证**（AGENTS.md:30-31）：`python -m compileall -q openrlhf examples tests`、`python -m pytest -q`；shell 脚本 `bash -n`。`tests/` 16 个文件**未入图**——例如 `tests/test_agent.py:46` 用 httpx 假服务器测 `SingleTurnAgentExecutor`、`:132` 测 `MultiTurnAgentExecutor(Environment)`；其余覆盖 actor entropy、KL 梯度、损失聚合、经验、samples generator、SFT trainer 等。
- **代码规约**：pre-commit 四组钩子（`.pre-commit-config.yaml`：`:10` pre-commit-hooks、`:20` autoflake、`:26` isort、`:33` black）；`CONTRIBUTING.md:3-7` 只讲装 pre-commit。AGENTS.md 的硬规则见 §7。

## 7. 设计哲学与坑

**设计哲学**（AGENTS.md 是正式规约）：

- **Human readability first，coding-agent 可追溯是最低闸**（AGENTS.md:5-8）——「人一遍能读懂；agent 能从 CLI flag 追到执行分支/张量/metric/测试而不需要重构隐藏控制流」。
- **过度复杂即 bug**（AGENTS.md:10），**helper 需 ≥3 个真实调用点**（AGENTS.md:12-13），**不得以简为名删功能/性能旋钮**（AGENTS.md:14-15），**在已发布 recipe 下触发不了的 bug 不值得修**（AGENTS.md:16）。
- **import 卫生**：`openrlhf/trainer/__init__.py:1` 一行注释钉死「No implicit imports of deepspeed here to avoid vllm environment gets comtaminated」（原文拼写 comtaminated 即此）——vLLM 进程环境不能被 deepspeed import 污染；`openrlhf/trainer/ray/__init__.py:1` 同一句，且只再导出 vllm_engine 的两个函数（`:2`）。（推断）这就是为什么 `openrlhf/__init__.py` 是 0 字节空文件、`get_strategy` 把 deepspeed import 延迟到函数体内。
- **RM 的 `value_head_prefix` 写进模型 config**（`openrlhf/cli/train_rm.py:152-155`）：（推断）推理侧（如 `cli/serve_rm.py:26` 消费 `args.ds.value_head_prefix`）加载 RM 时需要知道价值头挂在哪个属性名下，写进 config 让权重自描述。
- **`serve_rm.py` 的 `app = FastAPI()` 建在 `__main__` 里**（`cli/serve_rm.py:126`，main 守卫在 `:74`）：（推断）路由闭包要捕获解析后的 args 与 RewardModelProxy 实例，模块级建 app 做不到。

**坑／勘误清单**：

1. **README 顶部推荐 Molt**（README.md:35）：NVIDIA Molt 是另一个 RL 框架的推荐横幅挂在 OpenRLHF 旗舰 README 顶部——读文档时别把它当成本仓组件。
2. **serve_rm 只能 `python -m` 起**：`app = FastAPI()` 在 `__main__` 块内（`cli/serve_rm.py:126`），没有模块级 `app`——`uvicorn openrlhf.cli.serve_rm:app` 起不来，只能 `python -m openrlhf.cli.serve_rm`（`uvicorn.run` 在 `:137`）。
3. **gem 多轮示例按原样跑不起来**（`examples/python/agent_func_gem_multiturn.py`）：坑 a——`:37-42` `TEMPLATE_FACTORY` 整段被注释且引用全文件未定义的 `apply_code_template`，三个模板函数（`:17/:25/:29`）在文件内零消费（死资产）；坑 b——`:49` `async def __init__` 会让 `AgentInstance()` 直接抛 `TypeError: __init__() should return None, not 'coroutine'`，而 `utils/agent.py:39` 正是同步构造；坑 c——`:44` `import time` 写在文件中段、`:7` 依赖外部包 `gem`（抄自 axon-rl/gem 的 train_openrlhf 分支，`:1-2`）。
4. **assert 文案与真实 flag 名不符**：`cli/train_ppo_ray.py:720-724` `--eval_dataset` 的校验文案写 `--remote_rm_url`/`--agent_func_path`，但真实参数名是 `--reward.remote_url`（`:80` 消费）/`--train.agent_func_path`（`:79` 消费）——照文案抄 flag 会报 unrecognized argument。
5. **vllm_worker_wrap.py 没有常规 import 入边**：`vllm_engine.py:267` 以点分字符串 `"openrlhf.trainer.ray.vllm_worker_wrap.WorkerWrap"` 挂进 vLLM 配置——静态分析找不到它的消费者，但它是权重广播的真接收端（`vllm_worker_wrap.py:32` update_weight / `:52` update_weight_cuda_ipc）。
6. **异步训练稳定性 WARNING**（README.md:685-686）：Asynchronous training may affect training stability——README 自己的告诫，异步模式只在吞吐关键且收敛已验证时用。
7. （新发现，详见回执）**onboard-input.json 图谱层摘要的行号普遍差 1**（如 requirements.txt 四项 pin 摘要记成第 6/8/20/27 行，实际 `nl -ba` 口径是 `:5/:7/:19/:26`）——用图谱摘要的行号前先 `nl -ba` 对齐，本仓锚一律以 `nl -ba` 为准。

## 8. 深入索引

explain 八篇（`../explain/`，每篇六节、≥25 个行号锚）：

| 篇 | 覆盖 |
|---|---|
| explain-01-overview-and-packaging.md | 项目总览与打包（README/AGENTS/setup.py/requirements 等 9 文件） |
| explain-02-cli-entries-and-datasets.md | CLI 训练入口＋数据集层 |
| explain-03-models.md | 模型层（Actor/loss/model 工厂/utils/ring_attn） |
| explain-04-single-line-trainers-and-serving.md | 单线训练器 SFT/RM/DPO＋serve_rm/lora_combiner |
| explain-05-deepspeed-and-utils.md | DeepSpeed 策略层＋通用/分布式/数学/序列/多模态工具 |
| explain-06-ppo-trainers-and-ppo-utils.md | 同步/异步 PPO 训练器＋ppo_utils 七件套 |
| explain-07-ray-vllm-and-ppo-actors.md | Ray 基座与 vLLM 引擎＋Ray PPO 进程侧＋train_ppo_ray 深读 |
| explain-08-agent-framework-and-examples.md | Agent RL 执行器框架＋examples/python 六示例 |

图谱：`/usr-data/data2/aiplus/rl/repos/OpenRLHF/OpenRLHF/.understand-anything/knowledge-graph.json`；精简输入（layers/tour/hubs）：同目录 `onboard-input.json`；批产物：`intermediate/batch-*.json`。
