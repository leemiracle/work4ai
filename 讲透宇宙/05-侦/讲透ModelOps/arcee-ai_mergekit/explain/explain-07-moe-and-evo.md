# explain-07 · MoE 上变换与进化式合并（图谱层「MoE 上变换」＋「进化式合并 evo」）

覆盖文件：`mergekit/moe/` 十文件——`__init__.py`（26 行）、`arch.py`（41 行）、`common.py`（124 行）、`config.py`（86 行）、`router.py`（186 行）、`mixtral.py`（188 行）、`deepseek.py`（182 行）、`qwen.py`（194 行）、`qwen3.py`（164 行）——加上其 CLI 消费方 `mergekit/scripts/moe.py` 的 build 主流程；`mergekit/evo/` 七文件——`config.py`（86 行）、`genome.py`（371 行）、`helpers.py`（118 行）、`actors.py`（353 行）、`strategy.py`（315 行）、`monkeypatch.py`（96 行）、`__init__.py`（空）——加上入口 `mergekit/scripts/evolve.py`（431 行）。

## 1 角色定位

这两个子包是 mergekit 的两条「衍生产品线」，都不走主合并的任务图（explain-02 的 DAG 执行器在这里完全不出现）：

**MoE 上变换**回答的问题是「我有一堆同架构 dense 微调模型，能不能拼成一个 MoE 模型」——不是合并权重，而是**结构性重组**：基座模型贡献注意力与嵌入等非 MLP 权重，每个 expert 模型的 MLP 被搬进 `mlp.experts.{i}` 槽位，路由器权重则从每个 expert 的正/负提示词**算出来**（router.py）。输出架构有四个实现（Mixtral/DeepSeek/Qwen/Qwen3），能力矩阵各异——是否支持共享专家、是否融合 gate/up 权重、是否要求特定输入族。

**evo 进化式合并**回答「合并参数本身怎么选」——把 20 个合并方法的参数空间（权重/密度/插值系数）编码成基因型张量，用 CMA-ES 在 benchmark 分数上做黑箱优化。gene→merge config→merge→lm-eval 评分→进化循环，ray actor 池并行评估。入口 `mergekit-evolve` 已挂 DeprecationWarning（evolve.py:151-155），但实现完整保留。

## 2 内部结构

**MoE 的三件套骨架**。`arch.py` 的 `MoEOutputArchitecture` ABC `:13-41` 只立三个抽象方法：`name :14-17`、`supports_config :19-29`（explain=True 时把不支持的原因 log 出来）、`write_model :31-41`（参数表里 `shared_router_weights :38` 是共享专家的路由权重，可选）。`config.py` 定义输入侧词汇：`Expert :12-22`（source_model＋positive/negative_prompts＋noise_scale/residual_scale）、`MoEMergeConfig :25-42`（gate_mode 默认 "hidden" `:32-38`，四值语义写在注释里——hidden 用逐层隐状态、cheap_embed 用词嵌入均值、random 纯随机、uniform_random 匹配 nn.Linear 默认初始化；experts_per_token 默认 2 `:40`；shared_experts `:41`；architecture 可指定输出架构前缀 `:42`）。`is_bad_config :45-86` 是防呆闸：experts 数不得少于 experts_per_token `:50-52`、所有 expert 提示词完全相同直接判死刑（注释 "let's just nip this trend in the bud" `:65-74`）、全部 expert 同一模型要求显式 `--i-understand-this-is-not-useful-without-training` 类旗语（`allow_all_same` 参数 `:76-86`）。

**router.py——路由器权重的三种来源**。`get_gate_params :72-152` 按 mode 分发：random `:88-91` 与 uniform_random `:92-102`（后者用 `sqrt(1/in_features)` 缩放 `:93-94` 对齐 nn.Linear 初始化）不需要模型；cheap_embed `:103-114` 只取 `model.embed_tokens.weight` 一个张量（`:104-106`），one-hot 矩阵乘嵌入后按 attention_mask 求和归一化（`get_cheap_embedding :40-58`，norm 钳 1e-8 下限 `:55-57`，最后 repeat 到 num_layers `:58`）；hidden/hidden_avg/hidden_last `:116-139` 完整加载模型（可选 4/8bit 量化 `:118-125`，bfloat16＋device_map `:126-134`），`get_hidden_states :18-37` 前向拿全部隐状态（hidden_avg 按 mask 平均 `:30-33`，hidden_last 取末 token `:34-36`，最后对 batch 维求均值 `:37`）。公共后处理 `:141-152`：负提示词的隐状态**做减法** `:144-147`、单位化（钳 1e-8）`:149`、stack 后 permute 成 `(num_layers, num_experts, hidden_size)` `:151-152`。`warn_degenerate_gates :155-186` 对每层算 `torch.linalg.cond` 条件数，超 5.0 `:155-161` 即警告「提示词太相似，某些 expert 会吃不到 token」。

**common.py——四输出架构共享的 IO 与搬运**。`initialize_io :19-43` 给基座＋全部 expert 各 warm 一个 LazyTensorLoader `:26-32`，建 TensorWriter `:35-41`；`select_dtype :46-57` config 显式 dtype 优先、否则基座 torch_dtype；`noise_and_scale :60-68` 给 expert 张量加可选噪声、down_proj（残差路径）额外乘 residual_scale；`copy_tensor_out :71-104` 单张量搬运——非 optional 权重把 tied_names 并进 aliases `:81-84`，取不到且 optional 则静默跳过 `:92-94`，否则 KeyError `:95-96`；`convert_and_save_checkpoint_tensors :107-124` 借 architecture/conversion.py 的 v5 改名注册表把多个源张量折算成单个目标张量（fused 权重的生成器）。

**四个输出架构的能力矩阵**（supports_config 的差异即产品语义）：

| 架构 | 共享专家 | 输入族 | 专家权重形态 |
|---|---|---|---|
| MixtralMoE（mixtral.py:26） | 不支持 `:36-39` | llama/mistral `:52-57` | fused gate_up_proj＋down_proj `:162-177` |
| DeepseekMoE（deepseek.py:20） | ≤1 个且不给提示词 `:30-46` | llama/mistral `:63-68` | 逐专家独立 w1/w2/w3 `:135-149` |
| QwenMoE（qwen.py:24） | **恰好 1 个且必须给提示词** `:34-45` | qwen2/llama/mistral `:62-67` | 逐专家独立＋共享专家 `:125-150` |
| Qwen3MoE（qwen3.py:26） | 不支持 `:36-39` | 仅 qwen3 `:47-50` | fused（qwen3_moe 注册表）`:138-153` |

四个 `write_model` 的共同骨架：生成输出 config → 拷基座非 MLP 权重（mixtral `:121-134` 跳过 `.mlp.`；qwen3 `:96-116` 同）→ 逐层逐专家搬 MLP → 写路由权重 → `writer.finalize()`。差异点：Mixtral 的专家张量映射 `("gate_proj","w1")/("down_proj","w2")/("up_proj","w3")` `:142-146` 后按 down/gate_up 分两桶 `:157-160`，用 `convert_and_save_checkpoint_tensors("mixtral", ...)` 产出 fused `experts.gate_up_proj` 与 `experts.down_proj` `:162-177`；DeepSeek 的 `_generate_config` 返回 dict 而非 PretrainedConfig `:71-99`，直接 `json.dump` 写 config `:121-123`，并注入 `auto_map` 远程代码引用（指向 deepseek-ai/deepseek-moe-16b-base 的 modeling 类）`:94-98`，还有 `experts_per_tok` 在有共享专家时默认 1 `:88`；Qwen 独有 **attention bias 补零**——qwen2_moe 要 q/k/v/o 的 bias，输入 llama/mistral 没有，缺什么补什么形状的零张量（head_dim 反推 `:157-168`，k/v 用 num_key_value_heads `:160-167`），且共享专家目录名是单数 `shared_expert` `:147`、路由也多一个 `shared_expert_gate.weight` `:188-192`；Qwen3 与 Mixtral 同为 fused 但走 `"qwen3_moe"` 注册表 `:139/147`。两个非 2 的幂专家数警告「llama.cpp 用不了」出现在三个架构（mixtral.py:84-88、qwen.py:87-91、qwen3.py:67-71）。注册侧 `__init__.py`：Mixtral＋Deepseek 无条件注册 `:7`，Qwen/Qwen3 包在 try/except ImportError 里 `:9-21`——qwen.py:11-13 的注释明说是为了「transformers 版本太老时在上游抓住错误」，老环境自动少两个输出架构而不崩。

**CLI 消费方 scripts/moe.py**：`build :20-84`——is_bad_config 闸 `:30-31` → `select_output_arch :87-110+`（architecture 前缀过滤 `:93-98`，逐个 supports_config，verbose 时打印各架构拒绝理由）→ tokenizer 左 padding＋pad=bos `:39-42` → 共享专家有提示词才进 need_gates `:45-52` → get_gate_params `:54-64` → 路由权重按 experts/shared 切片 `:65-67` → 退化警告 `:68` → `write_model` `:70-78`。

**evo 的基因层 genome.py**：`METHOD_PARAM_MAPS :16-22` 圈定五个可进化方法（linear/task_arithmetic=[weight]、ties/dare_ties=[weight,density]、slerp=[t]）；`ModelGenomeDefinition :29-53` 校验配置（slerp 不许配 smooth/filters `:47-51`）；`ModelGenome :56+` 把基因型张量解释为四维结构 [层组×模型×参数集×参数]——`initial_genotype :76-95`（weight 初始 1/n_models `:91`、density 初始 1 `:94`）、`genotype_merge_config :97-154` 把基因翻回 MergeConfiguration（density 钳 [0,1] `:119-121`、权重取绝对值 `:122-126`、normalize 对 ties/dare_ties/linear 默认开 `:138-140`、int8_mask True＋输出 bfloat16 `:146-150`）；`_slerp_slices :259-316` 处理 slerp 的「每层组一个 t」：取该层组前两大 |t| 的模型做双模型 slerp、softmax(t) 归一系数 `:290-292`，docstring 自述「统一 N 路 slerp 太难了我不想做」`:265`。

**evo 的评估层**：`helpers.py` 的 `evaluate_model :50-89`（lm-eval 评分，vllm 分支参数 `:69-73`，finally 里 rmtree 临时目录 `:88-89`）与 ray remote 封装 `evaluate_model_ray :92`/`merge_model_ray :113-118`（max_retries=3、只重试 ConnectionError）；`actors.py` 两类 actor——`OnDiskMergeEvaluator :78-121`（`@ray.remote(num_cpus=1, num_gpus=1.0)`，先 gc+empty_cache `:93-97`、merge 到磁盘 `:99-104`、再独立进程评估 `:110-121`）与 `InMemoryMergeEvaluator :124-353`（docstring 自嘲 "dark sorcery tampering with the internals of lm-eval, transformers, and vLLM" `:132-133`）：`_maybe_init_model :150-256` 只在 config 真变了才重建模型（逐键 diff `:160-179`），vllm 分支还得先把初始化模型存盘再让 vLLM 加载（注释 "oh i hate this" `:203`，max_model_len 超 8192 强制裁剪 `:229-231`，cuda/xpu 时 mem_util 降到 0.7 给合并留显存 `:233-236`）；`evaluate :258-347` 用 `plan_in_memory` 拿任务、对 vLLM 引擎一路剥到裸 model（`model_executor.worker`/`driver_worker` `:281-288`）、`stacked_mapping :291-298` 把 q/k/v_proj 映射到 vLLM 打包的 qkv_proj（gate/up→gate_up_proj 同理），逐张量 `param_dict[name].data.copy_()` 热替换 `:314-336`。`strategy.py` 三种调度：`ActorPoolEvaluationStrategy :59-102`（每 GPU 一个 actor 的池，map 并行）、`BufferedRayEvaluationStrategy :207-238`（单 actor＋异步队列，`process_queue :138-201` 把 merging→merged→evaluating 三阶段流水线化，`ray.wait(timeout=1) :178-183` 轮询；不支持 in_memory `:215-216`）、`SerialEvaluationStrategy :283-315`（每个基因型现建 STRICT_PACK 放置组 `:253-256`）。`monkeypatch.py` 三个补丁：shuffle 数据集防过拟合 `:8-32`、lm-eval vLLM 的 AUTO_MODEL_CLASS 崩溃修复 `:90-96`、tqdm_ray 进度条 `:35-87`——第三个在 actors.py:74 被**注释掉未启用**。

**入口 evolve.py**：`@click.command("mergekit-evolve") :43`，关键选项——`--max-fevals 100 :45`、`--strategy pool/buffered/serial :47-53`、`--sigma0 1/6 :72`（CMA-ES 初始步长）、防刷榜旗语 `--i-understand-the-depths-of-the-evils-i-am-unleashing :82-88`、`--reshard :95-100`（默认开：把输入模型重打成单 shard safetensors 加速后续几百次合并）、`--load-in-8bit/4bit :107-118`（评估时量化，与 vllm/in-memory 互斥 `:163-170`）。主流程：DeprecationWarning `:151-155` → naughty 检查 `:161` → reshard（`_reshard_model :385-427`，bfloat16 `:410`、单 shard 上限一万亿字节 `:413-415`、tokenizer 失败仅警告 `:424-425`）→ 建 genome 与 strategy → `x0 = genome.initial_genotype().view(-1).numpy()` `:272` → `cma.fmin2(None, parallel_objective=parallel_evaluate, ...)` `:355-362`。`parallel_evaluate :309-349` 逐代评估并把分数取负（lm-eval 分数最大化=CMA-ES 最小化代价）`:349`；`progress_callback :276-307` 每代把当前最优基因写成 `best_config.yaml` `:299-302`（最优合并配方随时可取走）＋可选 wandb 表格日志；收尾用**原始模型引用**（非 reshard 路径）重建 genome 打印最终配方 `:374-378`，`--save-final-model` 时 run_merge 出最终模型 `:380-382`。

## 3 外部连接

- **CLI 注册**：`mergekit-moe = mergekit.scripts.moe:main` 与 `mergekit-evolve = mergekit.scripts.evolve:main`（pyproject.toml:46 / :49）。
- **架构层依赖**：mixtral/qwen/qwen3 直接取 `NAME_TO_ARCH["...ForCausalLM"][0]`（mixtral.py:23、qwen.py:21、qwen3.py:23）用 JSON 清单遍历基座权重；deepseek 走 `arch_info_for_config(base_cfg)`（deepseek.py:130，含 auto 兜底）；fused 权重折算全靠 conversion.py 的 v5 注册表（common.py:107-124 桥接）。
- **IO 层复用**：LazyTensorLoader/TensorWriter（common.py:14）、LoaderCache（actors.py:63-64）——与主合并同一套 out-of-core 设施；但**没有任务图**：moe 的 write_model 是普通 for 循环，evo 的每次合并才走完整 run_merge（helpers.py 的 merge_model 内部调 run_merge）。
- **evo 对主链路的复用**：genotype_merge_config 产出标准 MergeConfiguration → InMemory 路径用 MergePlanner.plan_in_memory（actors.py:274，主链路 plan.py 的内存变体）＋ Executor 直接跑任务；OnDisk 路径干脆整个 run_merge。优化收敛后的最终模型也是 run_merge 出的（evolve.py:380-382）。
- **lm-eval / vLLM / ray / cma / wandb**：全部是 evo 独有的重依赖（evolve.py:12-24 的 import 块），moe 只需要 transformers。
- **MoE 输出的下游**：产出的模型是标准 HF 格式（DeepSeek 带 auto_map 远程代码，deepseek.py:94-98），可直接被 transformers/vLLM 加载；文档层面 README 的 MoE 章节给了示例 YAML。

## 4 数据流

**MoE 流**（一次 `mergekit-moe` 调用）：

1. **路由权重生成**（scripts/moe.py:54-68）：每个 expert 的正提示词 → tokenize（bos 前置，router.py:61-69）→ hidden 模式下前向得逐层隐状态均值、减去负提示词的对应量、单位化 → `(num_layers, num_experts, hidden)` 张量。这个张量**直接就是每层 router Linear 的权重矩阵**——行向量=该 expert 提示词方向的单位向量，路由 logit=h·w_e，输入语义离提示词越近 logit 越大。条件数检查兜底。
2. **结构搬运**（write_model）：输出 config 生成（四架构各自的字段拼装）→ 非 MLP 权重从基座照抄（aliases/tied 处理在 copy_tensor_out）→ 每层每个 expert 的 gate/up/down 从各自模型搬进 experts 槽位（noise_and_scale 在此注入）→ 路由权重逐层写出。
3. **fused 分支**：Mixtral/Qwen3 把各 expert 的 w1/w3 收进 dict，交给 conversion 注册表折算成一个 gate_up_proj 大张量（common.py:107-124）——即「先收集后融合」两步。

**evo 流**（一次 `mergekit-evolve` 调用）：

reshard 预处理（一次性）→ CMA-ES 每代产出一批基因型向量 → parallel_evaluate → strategy 按 GPU 数分发给 actor → actor 内：基因型→MergeConfiguration（genome）→ 合并（OnDisk：merge 到磁盘临时目录；InMemory：plan_in_memory＋热替换权重）→ lm-eval 评分（可选 vLLM/量化）→ 分数取负回传 → CMA-ES 更新分布 → progress_callback 落盘 best_config.yaml。评估失败/无效基因返回 `{"score": None}`（actors.py:104/263），parallel_evaluate 会在 wandb 分支过滤 None（evolve.py:327），但非 wandb 路径 `-x["score"]` 对 None 会炸——实践上 CMA-ES 需要有限值，失败基因是该路径的已知脆弱点。

## 5 设计决策

- **路由权重=提示词方向的几何直觉**：不训练路由器，而是承认「router 就是在隐空间里做最近邻匹配」——把 expert 的提示词均值方向直接放进行向量，softmax top-k 路由自然把类似输入送给它。负提示词做减法（router.py:144-147）等价于把「反例方向」的 logit 压低。代价是提示词必须真正代表 expert 的特长，is_bad_config 的三个防呆检查（无提示词/全同/退化条件数）都在守这条底线。
- **ABC 三方法的最小契约**：输出架构的全部差异被压缩进 name/supports_config/write_model 三方法——新增一个输出架构（比如未来加 Llama4-MoE）不需要动 moe 包任何既有文件，`__init__.py` 追加一行注册即可；supports_config 的 explain 参数让 CLI 能打印「为什么不支持」而不是无声失败（scripts/moe.py 的 verbose 路径）。
- **ImportError 降级注册**（__init__.py:9-21）：Qwen/Qwen3 输出架构依赖较新的 transformers config 类，老环境少两个架构比直接崩好——代价是用户要读日志才知道为什么选不上 Qwen。
- **DeepSeek 选 dict＋auto_map 而非 PretrainedConfig**：目标 DeepSeek MoE 格式的 config 字段（n_routed_experts/first_k_dense_replace/moe_layer_freq）当年不在 transformers 稳定类里，远程代码引用是唯一保真途径；代价是加载输出模型需要 trust_remote_code。
- **Qwen 的 attention bias 补零**（qwen.py:151-172）：qwen2_moe 架构要 bias 而 llama/mistral 输入没有——与其拒绝，不如承认「bias 全零=行为等价于无 bias」，把形状补齐让权重集完整。head_dim 用 hidden_size//num_heads 反推、k/v 用 KV 头数，是「从 config 重建缺失张量形状」的范本。
- **evo 的 OnDisk/InMemory 权衡**：OnDisk 简单可靠可并行（每 actor 独占一 GPU），但每代每基因都要全量写盘＋重载；InMemory 用 copy_ 热替换省掉 IO，但单 actor 串行、且要手动处理 vLLM 引擎的打包张量（stacked_mapping）。docstring 的 "dark sorcery" 是诚实的风险评估——依赖 lm-eval/vLLM 内部结构，上游一改就碎。
- **reshard 默认开**（evolve.py:95-100）：进化要跑几百次合并，输入模型从多 shard 加载的开销乘以评估次数不可忽视；一次性重打单 shard（bfloat16）把后续每次加载都变成最廉价的形态。`out_shard_size=1_000_000_000_000`（注释 "one trillion bytes!" evolve.py:200）同思路——输出永远单 shard。
- **best_config.yaml 每代落盘**（evolve.py:299-302）：优化中途被杀（timeout/KeyboardInterrupt 都有处理 `:364-365`）也不丢当前最优配方——中断后用户可以拿 YAML 直接走 `mergekit-yaml` 复现。
- **防刷榜的道德设计**：NAUGHTY_PREFIXES 13 个基准前缀（config.py:35-49）默认拒绝把这些任务当优化目标——用进化直接优化 eval 分数就是过拟合基准；旗语全文 `--i-understand-the-depths-of-the-evils-i-am-unleashing` 让「我知道我在干什么」成为一个显式动作（config.py:62-65）。`_train` 后缀豁免（`:69-74`）放行训练集版任务。

## 6 新人提示

1. **moe 不是 merge**：没有 YAML 方法配置、没有任务图、没有合并方法参与——它是「把 N 个 dense 模型装配成一个 MoE」的结构手术。想调专家贡献比例请回主合并线；moe 里每个 expert 的 MLP 是**原样搬运**（只受 noise_scale/residual_scale 影响）。
2. **选输出架构的决策树**：要共享专家→Qwen（恰好 1 个，要提示词）或 DeepSeek（≤1 个，不给提示词、不给路由）；纯 llama/mistral 且要 llama.cpp 兼容→Mixtral（记得专家数取 2 的幂）；输入已是 qwen3→只有 Qwen3MoE。不指定 `architecture:` 时按注册顺序逐个 supports_config，第一个通过的胜出。
3. **提示词质量决定路由质量**：hidden 模式建议每 expert 给 4-8 条覆盖面广的正提示词；`warn_degenerate_gates` 的警告别忽略——条件数>5 意味着某些 expert 基本收不到路由权重，模型变成「带 MoE 开销的 dense」。cheap_embed 快一个数量级但所有层共享同一个门向量（repeat 到 num_layers），适合快速试验。
4. **`--i-understand-this-is-not-useful-without-training`**（is_bad_config 的 allow_all_same 旗语，config.py:76-86）：全部 expert 指向同一模型时输出在数学上等于基座＋冗余专家——只有「先拼结构再继续训练」的场景有意义（比如先造 MoE 骨架再蒸馏）。
5. **evo 已弃用**（evolve.py:151-155）：新任务建议直接手写 YAML＋少量手动迭代；但 genome.py 的「参数空间→MergeConfiguration」编码和 InMemory 评估的热替换技术仍是可复用的资产（任何「优化合并超参」的需求都可以抄这条管线）。
6. **evo 的显存账**：InMemory+vllm 模式下 mem_util 自动降到 0.7 给合并留头寸（actors.py:233-236）；`--load-in-8bit` 只作用于评估端且与 vllm/in_memory 互斥（evolve.py:163-170）。GPU 不够先降 strategy 到 serial 或用 OnDisk。
7. **monkeypatch 是全局副作用**：monkeypatch_lmeval_shuffle/vllm 在 MergeActorBase 构造时打上（actors.py:71-75），patch 的是 lm_eval 类本身——同一进程里再跑别的 lm-eval 评估也会被 shuffle。`_monkey_patched` 哨兵字段（monkeypatch.py:12-13/31）防重复打补丁，但**没有卸载机制**。
8. **图谱对应**：本篇＝图谱层「MoE 上变换」（10 文件）＋「进化式合并 evo」（7 文件）；scripts/moe.py 与 scripts/evolve.py 名义上属「CLI 脚本层」（explain-08 覆盖其 CLI 形态），本篇给的是它们的完整业务深读。与主合并的接壤点：architecture/conversion（fused 权重折算）、io（loader/writer）、plan_in_memory＋Executor（InMemory 评估通道）。
