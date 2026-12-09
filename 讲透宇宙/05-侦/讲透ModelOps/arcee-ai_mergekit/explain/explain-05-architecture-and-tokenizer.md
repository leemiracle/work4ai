# explain-05 · 架构定义与 tokenizer 对齐（图谱层「架构定义层」＋「tokenizer 层」）

覆盖文件：`mergekit/architecture/`（`__init__.py` 103 行、`base.py` 159 行、`json_definitions.py` 188 行、`auto.py` 304 行、`conversion.py` 185 行、`moe_defs.py` 107 行）＋ `mergekit/tokenizer/`（`__init__.py` 15 行、`build.py` 301 行、`config.py` 40 行、`embed.py` 195 行、`normalization.py` 121 行、`truncate.py` 39 行）＋ `mergekit/vocabulary.py`（26 行）。数据面还有 `mergekit/_data/architectures/` 下 **62 个 JSON 架构定义**（63 项减 `__init__.py`）。

## 1 角色定位

mergekit 不实例化模型——它需要的是「这个架构有哪些权重张量、每个张量的名字/词表轴/可选性」这份**清单**。architecture 子包就是清单系统：`base.py` 定义清单的抽象词汇（WeightInfo/ModuleArchitecture/ModelArchitecture 四层配置包装），`json_definitions.py` 从 `_data/architectures/*.json` 加载 62 份声明式清单并做模板替换，`moe_defs.py` 为两个需要运行时计算的 MoE 架构（AFMOE/GLM4-MoE）提供程序化清单，`auto.py` 在三者都查不到时**从 checkpoint 实际张量名反推清单**，`conversion.py` 借 transformers v5 的改名注册表把非标准 checkpoint 键折算到模型布局。

tokenizer 子包解决合并的另一半前提：不同模型的词表不同，直接合并嵌入矩阵会行错位。`build.py` 构造输出 tokenizer＋每个模型的「新 id→旧 id」置换表，`embed.py` 的 PermutedVocabulary 任务按置换重排嵌入张量、为缺词生成默认嵌入，`normalization.py` 把 ▁/Ġ 前缀与特殊 token 归一化成可比较的形态（供 tokensurgeon 使用）。`vocabulary.py` 是两包共享的词表轴视图工具。

## 2 内部结构

**base.py 的四层词汇**：`WeightInfo :14-36`（name＋vocabulary_axis `:32` ge=0＋optional `:33`＋aliases `:34`＋force_dtype `:35`＋tied_names `:36`，frozen＋extra=forbid）；`ModuleArchitecture(ABC) :51-84` 三抽象方法 pre/layer/post_weights＋`num_layers_config_key :69-71`（默认 `"num_hidden_layers"`）＋`all_weights :77-84`（pre＋逐层＋post 拼接）；`ConfiguredModuleArchitecture :87-119` 绑定 config 并用 `_prefix_weight :39-48` 给名字加模块前缀；`ModelArchitecture :128-140`（modules 字典＋architectures＋`model_type` 别名 `:131`＋tagalong_files＋vocab_size_config_key）与 `ConfiguredModelArchitecture :143-155`。`model_rebuild() :158-159` 处理前向引用。

**json_definitions.py 的声明式加载**：`JsonModuleArchDef :27-34`（model_type/pre_weights/layer_templates/post_weights＋num_layers_config_key＋`override_num_layers :34`）；`JsonModuleArchitecture :37-93` 实现 ModuleArchitecture，核心是 `_substitute :41-64`——把 WeightInfo 各字段里的字符串模板换算后重建；`TemplateWithArithmetic :111-112` 扩展 string.Template 的 idpattern 认 `${layer_index+1}` 这类算术；`_template_substitution :115-136` 提供六个替换键（num_layers±1/layer_index±1）；`_load_architecture_json :139-168` 按 `kind` 字段分 module/modular 两形态（modular 支持多模块＋weight_prefix/subfolder，`:102-108`）；`_load_all_architectures :171-188` 用 `importlib.resources` 遍历包内 JSON（`:175-178`）构建 `NAME_TO_ARCH :188`（架构名→候选列表）。

**moe_defs.py 的两个程序化架构**：`AfmoeModuleArchitecture :19-52`——复用 `_AfmoePartialForCausalLM` 的 JSON 清单（`:15-16`），`layer_weights :39-52` 动态追加 `num_experts` 个专家的 up/gate/down 权重（optional=True）；`Glm4MoeModuleArchitecture :59-107`——`first_k_dense_replace :84` 前的层走 dense 模板，之后的层返回 fused 命名（`gate_up_proj/down_proj/gate.weight/e_score_correction_bias :87-91`）＋共享专家 `:93-97`，并从 dense 模板里剔除 `.mlp.` 项 `:103-106`。

**auto.py 的架构推断**：`infer_vocabulary_axes :37-57` 只认 `get_input_embeddings/get_output_embeddings` 的 weight 与 bias（docstring `:38-42`：位置/视觉嵌入不算词表语义），按参数 id 记轴后在 `named_parameters(remove_duplicate=False)` 里找别名；`get_model_tensor_names :60-64` 走 lazy_loader 读索引零加载；`get_transformers_info :67-124` 用 meta 设备＋no_init_weights 实例化模型（`:81-85`，失败降级 from_pretrained meta `:93-99`），随后 `tie_weights() :109`（注释 `:107-108`：no_init_weights 会抑制 tie，必须手工恢复才能按参数身份识别别名）＋`_get_tied_weight_keys :118`；`infer_architecture_info :177-304` 主推断（`@lru_cache(128)`）：收集全部张量名 `:183-186`、`RE_LAYER_INDEX = \.(\d+)\. :32` 扫出模块前缀/层数/层模板 `:210-222`、单前缀归一为 default 模块 `:224-230`、松散权重归前缀 `:234-240`、`_wi :253-274` 生成 WeightInfo（不在所有模型在场或命中 tied_keys → optional `:266-269`；词表轴从 vocabulary_axes 查 `:273`）、组装 JsonModuleArchitecture＋`override_num_layers :292`。

**conversion.py 的键折算**：`convert_checkpoint_tensors :74-125`（docstring `:79-83`：Transformers v5 拥有转换注册表，本助手让 mergekit 的张量加载独立于注册表的有状态 loader 协议）——按 natural sort 迭代 `:37-47`，WeightRenaming 只改名 `:96-98`，其余 transform 收集目标键后 `convert :116-120`；`can_convert_checkpoint_keys :128-185` 是布尔探测版（auto.py 的 `_target_present_in_all_models :127-142` 用它判断「推断架构的模板是否可从该模型的 checkpoint 键折算出来」）。通配符完整性检查 `_has_complete_wildcard_group :70-71`。

**tokenizer/config.py**：`TokenizerConfig :37-40`（source: union/base/ModelReference，默认 union；tokens 字典；pad_to_multiple_of）；`ModelTokenEmbedding :13-25`（model_token 源，token_id/token 二选一校验 `:19-25`）；`ZeroEmbedding :28-30`；`TokenEmbeddingConfig :32-34`（source＋force）。

**tokenizer/build.py**：`get_vocab_size :23-38` 优先用架构清单的 vocab_size_config_key `:33`；`get_stripped_tokenizer :41-103` 剥掉 id≥vocab_size 的 padding 词表（BPE only `:73-77`，added_tokens/vocab/merges 三处过滤 `:79-101`）；`build_union_tokenizer :106-169` 取并集（越界 token 警告跳过 `:124-129`、added token 设置冲突取第一个 `:142-150`、tempdir 存取避免污染 base `:152-157` HACK 注释）；`build_tokenizer :178-281` 主入口——三路 tokenizer_source `:218-232`、add_tokens 追加 `:234-239`、构造 per-model 置换表 `p[new_idx]=orig_idx`（缺词 -1 `:261-262`、越界警告跳过 `:265-269`）；`BuildTokenizer :284-301` 是零依赖图任务包装。

**tokenizer/embed.py 的 PermutedVocabulary :21-116**：`execute` 先 `vocabulary_views :43` 借视图把词表轴转到 0、算 pad 后的 vocab_size `:48-51`、dtype promote `:54-56`；`assign_embedding_sources :118-153` 给「只在单一模型出现的 token」配 donor（`:135-138`）、「谁都没有的」配零向量 `:140-145`、「基座有的」配基座 `:147-150`、其余进平均集合 `:152`；主循环 `:64-87` 只为需要默认嵌入的 token 计算（全模型在场且不 force 则跳过 `:67-70`）；`compute_default_embedding :155-195` 支持零向量/模型借词（按 token 名或 id `:179-190`）；重排循环 `:89-114`——有映射且不 force 拷旧行 `:101-102`、否则用默认嵌入 `:103-104`、都没有则 error 日志留零行 `:105-108`；`pad_to_multiple_of` 多出的行填全部真词的平均嵌入 `:110-113`（注释引 Stanford vocab-expansion 建议 `:111`）；`movedim :114` 把词表轴转回原位。

**tokenizer/normalization.py**：`TokenMarker :11-14`（SPECIAL/WORD_START）；`normalize_token :19-35`（▁ 前缀剥成 marker `:27-28`、特殊 token 归到类型 `:30-34`）；`token_prefixes :46-64` 倒序产出前缀（特殊 token 无前缀 `:54-56`）；`normalized_vocabulary :67-121` 按 tokenizer 类族选词首前缀——GPT2/Qwen2 系用 Ġ `:75-100`、Llama/T5/Gemma 系用 ▁ `:85-109`，其中 `:105-107` 是「deepseek tokenizer 的 Ġ 特例」硬编码（注释自称 dumb special case）。

**tokenizer/truncate.py**：`TruncatedVocabulary :18-39` 图适配器，execute 把收集到的张量组装 TensorGroup 后转手 `truncate_vocabulary`（merge_methods/preprocessing.py）再拆回字典。触发条件在 plan.py:227-233：**没配 tokenizer 节**且带 `--unsafe-truncate-embeddings` 选项、权重又有词表轴时才走这条低配路线（UNSAFE 语义见 explain-03 §2）。

**vocabulary.py**：`vocabulary_views :11-26` 唯一函数——movedim 把词表轴挪到 0，校验轴界内 `:16-17`、词表非空 `:19-20`、**非词表维度必须一致** `:21-25`。embed.py:43 与 preprocessing.py:10 两处消费。

## 3 外部连接

- **上游主链路**：merge.py:42 `get_architecture_info`（architecture/__init__.py:70-92）——全部模型命中 JSON/moe 清单时取第一个（混架构需 `--allow-crimes` `:82-87`），否则 `infer_architecture_info` 兜底 `:91`；`arch_info_for_config :33-67` 是单模型查表入口（afmoe `:38-44`/glm4_moe `:45-51` 两个特判在 NAME_TO_ARCH 之前）。
- **WeightInfo 的下游**：plan.py 为每个 WeightInfo 生成 gather→merge→save 任务链；`vocabulary_axis` 直接喂给 base.py:194-207 的 TensorMetadata 与 io/tasks.py 的词表相关任务；`optional` 决定 gather 的容错。
- **tokenizer 任务链**：plan.py 构造 `BuildTokenizer`（build.py:284）→ 每个带词表轴的权重挂 `PermutedVocabulary`（embed.py:21）或 `TruncatedVocabulary`（truncate.py:18）→ 输出进 `ExecuteMergeMethodTask` 的输入 union（task_adapter.py:27-28）。tokenizer 来源配置从 config.py 的 `TokenizerConfig`（user_yaml 的 `tokenizer:` 节）注入。
- **transformers 依赖面**：PretrainedConfig（base.py:9）、`AutoConfig/AutoTokenizer`（build.py:25/49）、meta 设备实例化（auto.py:81）、`_get_tied_weight_keys`（auto.py:27-30，ImportError 容错）、v5 转换注册表 `get_checkpoint_conversion_mapping/WeightRenaming`（conversion.py:9-10）。
- **normalization 的消费方**：不在本层——tokensurgeon/subword.py 用它做子词前缀推理（explain-06）；tokenizer 合并本身不经过归一化。
- **数据包**：`_data/architectures/__init__.py`（空壳标记包）＋62 个 JSON；pyproject.toml 的包数据配置让它们随 wheel 发布（explain-01 §3）。

## 4 数据流

**架构发现流**（merge 最初的 30 秒）：`run_merge` → `get_architecture_info(config, options)` → 每个 referenced_model 加载 PretrainedConfig → `arch_info_for_config` 查 NAME_TO_ARCH（62 JSON）→ 命中：返回声明式清单；未命中：`infer_architecture_info`——加载全部模型的张量名集合（lazy 索引，零张量 IO）＋基座的 transformers meta 实例（拿 tied_keys/ignore_on_save/vocabulary_axes/权威张量名）→ 正则扫层号归模板 → 每个 WeightInfo 标注 optional/vocabulary_axis → 产出一份「运行时清单」。plan.py 拿 `arch_info.all_weights(config)` 开始规划。

**tokenizer 流**（与张量任务并行）：`BuildTokenizer.execute` → 基座 `get_stripped_tokenizer`（剥 padding 词）→ 逐模型加载 tokenizer（失败当同基座 `:208-213`）→ union/base/指定模型三路构造输出 tokenizer → 置换表 `p[新 id]=旧 id`（tokenizers 的 vocab 是 token→id 字典，直接对齐 token 字符串）。

**词表重排流**（每个带词表轴的权重一次）：GatherTensors 收齐各模型该权重的张量 → PermutedVocabulary：movedim 视图 → 按 p 逐 token 拷行（旧 id 行→新 id 行）→ 缺词填默认嵌入（donor/零/平均）→ pad 行填平均 → movedim 回原轴 → ExecuteMergeMethodTask 看到的是**已对齐的多模型同形张量**，内核零感知词表差异。

**截断流**（另一条低配路线）：TruncatedVocabulary 不建输出 tokenizer，直接 `vocabulary_views` 取各输入最小行数做 narrow——只在「所有模型词表前缀兼容」时安全（故 UNSAFE，见 preprocessing.py:31-40 的警告）。

## 5 设计决策

- **清单声明式优先**：62 个 JSON 覆盖主流架构，模板 `${layer_index}` 让 100 层模型一份清单搞定——新增架构**通常不需要写 Python**，复制一份 JSON 改字段即可（CONTRIBUTING 流程）。程序化（moe_defs.py）只留给「层数/专家数在 config 里、张量名要运行时展开」的两个 MoE 特例。
- **auto.py 兜底而不是报死**：未知架构直接推断使 mergekit 对新模型「尽力可用」——代价是推断清单没有 force_dtype/别名信息，tied 权重只能靠 transformers meta 实例的 tied_keys 识别 `:266-269`。`lru_cache(128)` `:177` 缓存整组模型元组的推断结果，同一 merge 会话只算一次。
- **tie_weights 手工恢复**（auto.py:107-109）：`no_init_weights` 会连 weight tying 一起抑制——不恢复的话 `infer_vocabulary_axes` 按参数 id 找别名就会漏掉 lm_head 与 embed_tokens 的共享，重排后两者不同步。注释把这条坑写得很清楚。
- **vocabulary_views 的「非词表维度必须一致」**（vocabulary.py:21-25）：词表轴允许不同（对齐是本层职责），其他维度不同说明根本不是同类权重——提前失败比在合并内核里报形状错更可诊断（错误信息带上 vocabulary_axis 与全部形状）。
- **union tokenizer 的 HACK 注释**（build.py:152-157）：临时目录存取只为避免改动 base_tok——直接在 base 上 add_tokens 会污染调用方的对象。作者宁可多一次磁盘往返也不共享可变状态。
- **置换表用 -1 哨兵**（build.py:261-262）：token 在该模型不存在时 `p[new_idx]=-1`，embed.py 用 `<0` 判断走默认嵌入——比缺键异常更省一次 dict 查询，且强制调用方显式处理缺失。
- **pad 行填平均嵌入**（embed.py:110-113）：padding 行若留零，会被某些内核当成「有效零向量」参与球面插值（slerp/multislerp 对零向量敏感，见 explain-04）；填平均行让 pad 行语义接近真实 token，引用注释直接给出 Stanford 的经验来源。
- **normalization 的 deepseek 特例**（normalization.py:105-107）：Llama 系 tokenizer 却用 Ġ 前缀——按词表内容嗅探而非按类判断。这类「dumb special case」是子词外科（explain-06）跨 tokenizer 族对齐的现实代价。

## 6 新人提示

1. **加新架构的正确姿势**：先看 `_data/architectures/` 有没有近亲（llama.json 改 qwen 的起点）；JSON 里 `${layer_index}`/`${num_layers}` 模板可用 ±1 算术（json_definitions.py:111-136）；改完无需注册——`_load_all_architectures` 导入期自动收。跑 `mergekit-yaml` 时 `No JSON architecture found for X` 警告即走 auto 推断，日志会打印推断出的模块/层数/模板数（auto.py:247-251）。
2. **查某架构清单一行命令**：读 JSON 的 `pre_weights/layer_templates/post_weights` 三段即可；MoE 的 AFMOE/GLM4 要看 moe_defs.py 的 layer_weights（专家张量是运行时展开的）。
3. **tokenizer 对齐排错**：`Unable to load tokenizer for X. Assuming same as base`（build.py:210-212）意味着该模型被当作与基座同词表——若实际不同，置换表会大量 -1、日志刷 `No embedding for token`（embed.py:106-108）。此时显式设 `tokenizer: {source: union}` 或指定 source 模型。
4. **force 标志的语义**（config.py:34）：tokens 配置里 `force: true` 让该 token 即使有映射也用指定源重算（embed.py:97-104）——适合「词表里有但训练时几乎没用过」的 token 想换个更好的初始化。
5. **混架构合并**：不同 model_type 的模型合并要 `--allow-crimes`（__init__.py:82-87）——名字就是作者的态度：能跑不代表结果有意义，权重名对不上会大面积 optional 缺失。
6. **conversion.py 只服务 transformers v5**：`get_checkpoint_conversion_mapping` 是 v5 的 API；老版本 transformers 装机上 auto 推断的 `use_transformers_layout` 分支（auto.py:264）不可用，推断退回原始 checkpoint 键匹配。requirements 的 transformers 版本约束（pyproject.toml）因此不是随便降的。
7. **别在推断清单上指望 force_dtype**：WeightInfo.force_dtype 只有 JSON 清单才会填（如 tied embeddings 的 int8 场景）；auto 推断一律 None——需要 dtype 约束的架构请补 JSON。
8. **图谱对应**：本篇＝图谱层「架构定义层」（6 文件）＋「tokenizer 层」（6 文件）＋ vocabulary.py（共享基础工具层）；词表轴从 WeightInfo 一路流到合并内核的路径串起 explain-03（TensorMetadata）与 explain-02（GatherTensors 任务链）。
