# open-r1 ONBOARDING（huggingface/open-r1 @1416fa0c）

> 图谱基线：184 节点 / 367 边 / 13 层 / 14 步 tour，fingerprints 76 文件。本手册所有行号锚均经源码逐条核实（2026-11-18）。

## 一、这个仓库是谁：R1 复现的工程化答案

open-r1 是 HuggingFace 对 DeepSeek-R1 的开源复现框架。它不重造训练库，而是把「复现 R1」拆成三件可组合的工程构件：**配方 YAML（recipes/）+ 训练入口（src/open_r1/）+ 集群作业（slurm/）**。README.md:34-36 钉出三步计划：Step 1 蒸馏复刻 R1-Distill（README.md:44 宣告 2025/05/26 完成，产出 Mixture-of-Thoughts 350k 与 OpenR1-Distill-7B）；Step 2 复刻 R1-Zero 纯 RL 管线；Step 3 base 到 RL 的多阶段训练。全仓 76 个源文件里 Python 只占 43 个，其余是 YAML 配方与 sbatch 脚本——「配置即复现」是第一性设计。

## 二、五分钟地图：13 层图谱怎么读

图谱按依赖深度分 13 层：layer-1 工程根与 CI → layer-2 包基座与参数中心（configs.py+utils 桶）→ layer-3 训练入口与奖励引擎（sft/grpo/generate/rewards）→ layer-4 代码沙箱执行 → layer-5 竞赛评测子包 → layer-6 基准评测与上传 → layer-7 训练数据工程 → layer-8/9/10 三组 sbatch（训练作业/推理服务/Piston 舰队）→ layer-11 配方矩阵 12 份 YAML → layer-12 文档 → layer-13 测试。**核心依赖链只有一条**：`配方 YAML → train.slurm → grpo.py/sft.py → configs.py + rewards.py → code_providers/competitive_programming`，抓住它就抓住全仓 80% 控制流。

## 三、参数数据中心：configs.py 的 dataclass 继承术

src/open_r1/configs.py（331 行）是全仓参数中枢，采用「继承 trl 官方类再叠私货」策略：`ScriptArguments(trl.ScriptArguments)`（configs.py:43）把 `dataset_name` 改为可选并新增 `dataset_mixture`，其 `__post_init__`（configs.py:78-120）把 YAML 字典升格为 `DatasetMixtureConfig` 并强制各子集**列名一致**（configs.py:113-120，不一致直接 ValueError）。`GRPOConfig(trl.GRPOConfig)`（configs.py:125）与 `SFTConfig(trl.SFTConfig)`（configs.py:170）补 benchmarks/callbacks/wandb/hub_revision 扩展；`GRPOScriptArguments`（configs.py:209）再叠奖励参数。三个值得记的默认值：`reward_funcs` 默认 `["accuracy","format","tag_count"]`（configs.py:234-239）；`max_completion_len=16384` 与 `soft_punish_cache=4096`（configs.py:324-331）构成超长软惩罚工作区；`parallel_code_exec_per_proc=2` 的 help 明说「适配 E2B Free Hobby 档 + 8 卡训练」（configs.py:286-291）。配合 trl 的 `TrlParser`（grpo.py:179-181 三元组 `parse_args_and_config`），同一份参数既能 CLI 又能 YAML 驱动。数据侧 utils/data.py:38-39 的 mixture 采样是 `shuffle(seed).select(range(int(len*weight)))`——按权重截断而非重复采样。

## 四、训练双入口：SFT 蒸馏线与 GRPO 强化线

sft.py 与 grpo.py 共享同一骨架：set_seed→日志→checkpoint 探测→wandb→装数据/tokenizer/模型→Trainer→保存推 hub。差异点有三：① grpo.py:91-101 的 `make_conversation` 把 `dataset_prompt_column` 列组装成对话（system_prompt 可注入），再喂 GRPOTrainer（grpo.py:112-121）；② 奖励函数来自 `get_reward_funcs(script_args)`（grpo.py:88），配置里的 `reward_funcs` 列表直接决定 RL 信号；③ 保存时都做 eos 对齐（grpo.py:145 / sft.py:133，防 pipeline() 无界生成）。SFT 主配方 recipes/OpenR1-Distill-7B/sft/config_distill.yaml：Qwen2.5-Math-7B-RoPE-300k 底座（yaml:3）对 Mixture-of-Thoughts 蒸馏 5 epochs（yaml:36）、lr 4e-5（yaml:25）、max_length 32768（yaml:34）、packing 关闭；无 chat_template 时 sft.py:94-96 回落 `setup_chat_format(chatml)`。

## 五、奖励引擎：rewards.py 的 13 键注册表

src/open_r1/rewards.py（707 行）是 GRPO 的心脏，`REWARD_FUNCS_REGISTRY`（rewards.py:646-706）注册 13 个键。数学侧：`accuracy_reward`（rewards.py:40-82）用 math_verify 的 parse/verify 做二值判分，**金标不可解析返回 None 跳过该样本**而非给 0——避免污染组内基线。格式侧：`format_reward` 的 `<think>/<answer>` 锚定正则（rewards.py:87）与 `tag_count_reward` 的 0.25×4 计分（rewards.py:99-108）。长度侧三件：Kimi 1.5 的 `len_reward`（rewards.py:132）、`get_cosine_scaled_reward`（rewards.py:205-282，错答时交换 min/max 使「长而错」罚得轻）、DAPO Eq.13 的 `soft_overlong_punishment`（rewards.py:620-643）。代码侧五件：`code_reward` 把内嵌评测脚本模板塞沙箱跑（rewards.py:529-567，:552 的 TODO 承认目前只做逐行字符串精确匹配）、`binary_code_reward` 0.99 阈值二值化（rewards.py:499）、`ioi_code_reward`/`cf_code_reward` 走 Piston/Morph（rewards.py:367/420）。组装机关在 `get_reward_funcs`：`partial+update_wrapper`（rewards.py:663-696）把 script_args 参数烘焙进函数——**改 YAML 即改奖励组合**。

## 六、沙箱执行与竞赛评测：可验证奖励的后端

代码奖励的执行后端在 utils/code_providers.py：`CodeExecutionProvider` ABC（code_providers.py:46-60）定义 `execute_scripts` 契约，E2B/Morph 双实现各有直连与路由两模式。三个设计细节：① 条件 import 由 `is_e2b_available/is_morph_available` 探针守门（code_providers.py:25-43），未装包时符号置 None 而非崩 import；② 直连模式三段超时 SANDBOX_TIMEOUT=30/REQUEST=28/ASYNCIO=32（code_providers.py:141-144），数值来自 benchmark_e2b.py 实测；③ 失败一律回落 0.0 保证训练不崩。**勘误**：configs.py:312 声明 code_provider choices 含 `"local"`，但 `get_provider`（code_providers.py:339-366）只实现 e2b/morph，选 local 会 ValueError。并发超配额时走路由模式：scripts/e2b_router.py 与 morph_router.py 是对偶 FastAPI 服务（/execute_batch、semaphore 挂 app.state、--max_num_sandboxes 默认 20，e2b_router.py:151-155）。竞赛题的严肃评分在 utils/competitive_programming/ 子包：ioi_scoring.py 的 SubtaskResult 聚合、morph_client.py（742 行全仓最大）把 Piston 协议移植到 MorphCloud；自托管路径见 slurm/piston/README.md（rewards.py:383 注释点名）。

## 七、集群作业与评测自动化：slurm 层的机关

train.slurm 是配方与代码的汇合点：`--model/--task/--config/--accelerator` 四参拼出 `recipes/$MODEL/$TASK/config_$CONFIG.yaml`（train.slurm:95），再用 grep 从 YAML 抠出模型名与梯度累积（train.slurm:96-111）。最精巧的一段在 train.slurm:123-136：检测 `use_vllm: true` 时**把最后一个节点专职 `trl vllm-serve`**（WORLD_SIZE 相应减 8），其余节点照常 accelerate 多机训练——生成与训练同作业共存。容错三件套：`NCCL_ASYNC_ERROR_HANDLING=1`（train.slurm:139）、`--wait=60 --kill-on-bad-exit=1`（train.slurm:167-173）、sbatch 头部的 `--requeue`。评测也是自动的：callbacks.py:43-77 的 `PushToHubRevisionCallback.on_save` 把每个 checkpoint 异步推 Hub 分支（hub.py:39-67 的 `run_as_future=True`），Slurm 环境下用 `future.add_done_callback` 链式触发 `run_benchmark_jobs`——**checkpoint 推完即自动发射评测 sbatch**（evaluation.py:54-59 注册六任务；evaluation.py:79-83 有个诚实注释：非 30B+ 模型硬编码 num_gpus=2，「Hack while cluster is full」）。

## 八、数据工程·测试·上手路线

数据生产线三件套：generate_reasoning.py 用 aiohttp+uvloop 直连 SGLang/R1 批量生成（generate_reasoning.py:23-42 的 retry_budget=10 退避）；decontaminate.py 按 s1 论文方法用 8-gram 词级重叠对五个评测集建倒排剔污染（decontaminate.py:100-111）；compute_pass_rate.py **复用 GRPO 的参数与奖励注册表**对候选数据打 pass_rate，按 0.1-0.9 区间过滤出难度合适的训练子集（compute_pass_rate.py:38-45）。**怪味预警**：compute_pass_rate.py:19 写着 `from git import Optional`——typing 的 Optional 从 GitPython 侧通道导入，setup.py 未声明该依赖，裸环境直接 ImportError。测试三层：tests/test_rewards.py（568 行）守奖励纯逻辑、tests/utils/test_data.py 七场景守数据装载、tests/slow/ 真实打沙箱。新人三步：① 读 README.md:34-44 建立三步复现心智模型；② 跑 Qwen2.5-1.5B demo 配方；③ 想懂 RL 信号精读 rewards.py 注册表，想懂集群精读 train.slurm 的 vLLM 节点复用段。
