# explain-01 · 项目门面、配方语言与共享工具（图谱层「项目总览与打包」＋「配方 schema 与全局选项」＋「共享基础工具」）

覆盖文件：`README.md`（438 行）、`CONTRIBUTING.md`（161 行）、`pyproject.toml`（95 行）、`.pre-commit-config.yaml`（22 行）、`mergekit/__init__.py`（0 字节）；`mergekit/config.py`（219 行）、`mergekit/options.py`（230 行）、`mergekit/parameter_resolver.py`（66 行）；`mergekit/common.py`（425 行）、`mergekit/sparsify.py`（199 行）。

## 1 角色定位

这一层是仓库的「门面＋词汇表」：README.md 是 438 行的主文档，承载定位句、方法总览表与六个专题工具节；pyproject.toml 是**包元数据唯一所在**（本仓没有 setup.py，纯 pyproject 打包），注册 10 个 console 脚本入口与 12 个包；CONTRIBUTING.md 规定 CLA＋uv venv＋pre-commit 的贡献流程。`mergekit/__init__.py` 是 0 字节空文件——包门面无内容，消费方一律深层导入（如 `from mergekit.common import ModelReference`），`import mergekit` 零副作用。

对外定位一句话（README.md:7）：**mergekit 是合并预训练语言模型的工具包，用 out-of-core 方法在资源受限环境下完成复杂合并——可纯 CPU 跑，或最少 8GB VRAM 加速**。合并 vs 集成的核心卖点在 README.md:42：「merged models maintain the same inference cost as a single model」——合并不像 ensemble 要同时跑多个模型。

配方语言三件套（config.py / options.py / parameter_resolver.py）与共享工具两件套（common.py / sparsify.py）是后面所有层的地基：任何 YAML 配方、任何命令行 flag、任何方法内核都建立在这五个文件的类型与函数之上。

## 2 内部结构

**README.md 骨架**（按 TOC README.md:9-30）：Why Merge Models（`:32`，五条好处列表 `:36-40`）→ Features（`:44`）→ Installation（`:60`，git clone＋`pip install -e .`，附 pip<21.3 的 editable 报错解法 `:69-76`）→ Community & Support（`:78`，Issues/Discord/FrankensteinAI 托管平台 `:89`）→ Usage（`:91`）→ Merge Configuration（`:139`，含 Parameter Specification `:166`、Tokenizer Configuration `:184`、Unsafe truncation `:294`、Chat Template `:316`）→ Merge Methods（`:334`）→ 六个专题工具节（LoRA `:366` / MoE `:376` / Evolutionary `:380` / Multi-Stage `:384` / Raw PyTorch `:390` / Tokenizer Transplantation `:402`）→ Citation（`:410`，EMNLP 2024 Industry Track 论文 bibtex，题目行在 `:416` "Arcee's MergeKit"）。

**Features 列表**（README.md:44-58）九条：`:48` 支持的架构族（Llama、Mistral、GPT-NeoX、StableLM 等）、`:49` 多合并方法、`:50` GPU 或 CPU、`:51` 惰性加载省内存、`:52` 参数插值梯度（灵感来自 Gryphe 的 BlockMerge_Gradient）、`:53` Frankenmerging 层级拼装、`:54` MoE 合并、`:55` LoRA 抽取、`:56` 进化式合并、`:57` 多阶段合并、`:58` 裸 PyTorch 合并。

**方法总览表**（README.md:340-364）：`:342-343` 表头，`:344-358` 共 15 行——Linear（`:344`）/ SLERP（`:345`）/ NuSLERP（`:346`）/ Multi-SLERP（`:347`）/ Karcher Mean（`:348`）/ Task Arithmetic（`:349`）/ TIES（`:350`）/ DARE（`:351`，`dare_linear`＋`dare_ties`）/ DELLA（`:352`）/ Model Breadcrumbs（`:353`）/ SCE（`:354`）/ Model Stock（`:355`）/ Nearswap（`:356`）/ Arcee Fusion（`:357`）/ Passthrough（`:358`）。表后 `:360-364` 解释 Base Model 列的 ✓（必需）/*（可选）/-（无效）三符号。**勘误：这张表漏了 `ram` 与 `ramplus_tl`**——两者在 `mergekit/merge_methods/registry.py:19` 被导入并在 `ram.py` 注册，`docs/merge_methods.md:281`（未入图）有文档，README 全文 grep `ram` 只命中 "parameter" 子串。

**pyproject.toml**：`:9` 许可证 LGPL-3.0-only、`:10` 版本 0.1.5、`:12` Python >= 3.10。`:13-30` 17 项依赖（torch>=2.0、transformers>=5.0<6.0、pydantic>=2.10.6、immutables、peft>=0.18.0、click、safetensors、scipy、datasets 等）。`:32-35` 三组 extras：`dev`（ruff==0.14.2＋pre-commit）、`test`（pytest）、`evolve`（ray/cma/lm_eval/wandb——进化式合并的运行前提）。`:41-51` 十个入口脚本：`mergekit-yaml :42` 主入口、`mergekit-legacy :43`、`mergekit-layershuffle :44`、`bakllama :45`（唯一无 `mergekit-` 前缀）、`mergekit-moe :46`、`mergekit-tokensurgeon :47`、`mergekit-extract-lora :48`、`mergekit-evolve :49`、`mergekit-pytorch :50`、`mergekit-multi :51`。`:54-67` 显式列出 12 个包（含 `_data`/`_data.architectures`/`_data.chat_templates` 三个数据包），`:68-73` 声明 package-data（`*.json`＋`*.jinja`）——没有这两段，装出来的包里没有架构定义和聊天模板。**勘误：`:38` repository URL 还写着旧 org `https://github.com/cg123/mergekit`**，而 README.md:4 徽章已是 `arcee-ai/mergekit`。

**config.py 的类型阶梯**：`ScalarParameter:13`（bool/int/float/str）→ `ScalarOrGradient:14`（标量或标量列表，即梯度）→ `ConditionalParameter:17`（value＋可选 filter，按张量名过滤）→ `ParameterSetting:22`（三者的 union）。四个 Definition 类：`InputSliceDefinition :76`（model＋layer_range＋parameters）、`InputModelDefinition :82`、`OutputSliceDefinition :87`（sources＋base_model＋residual_weight）、`OutputModuleDefinition :94`——它的 `validate_inputs :100-103` 校验 slices 与 models 二选一。`MergeConfiguration :106` 是配方根（modules/slices/models 三选一，`validate_inputs :144-158` 数 set_ct 必须恰为 1；`validate_tokenizer :160-164` 禁止同时写 `tokenizer_source` 与 `tokenizer`），`referenced_models :122-142` 收集配方引用的全部模型（含 LoRA 分支里的）。`evaluate_setting :27-73` 是参数解析核心：标量直接 validate；数值列表按 `t` 做线性插值（`:53-59`）；布尔/字符串列表做离散阶梯选择（`:52`）；ConditionalParameter 列表按 `cond.filter in tensor_name` 首个命中（`:61-70`）。`ConfigReader :173` 是运行期视图（base_model 属性 `:180` 优先取 slice 级覆盖；`parameter_sources :194-206` 按从高到低的优先级 yield 各层 parameter dict 而不解析）。`ConfigYamlDumper :209` 让纯数值列表以 flow style（`[0.25, 0.75]`）输出，配方回写更紧凑。

**options.py 的「单源双用」结构**：`MergeOptions :18`（frozen pydantic 模型）是全局选项的唯一权威定义，24 个字段（`:19-42`：allow_crimes、cuda、device、lazy_unpickle、out_shard_size 默认 `parse_kmb("5B")`、write_model_card 默认 True、safe_serialization 默认 True 等）。两个 model_validator 做预处理：`handle_gpu_rich :60-67` 把 `gpu_rich` 展开成 cuda＋low_cpu_memory＋read_to_gpu＋multi_gpu 四连；`handle_device_setting :69-89` 在 device 未设时按 cuda 推断、`auto` 时探测 cuda/xpu/cpu。`add_merge_options :156-209` 用反射遍历 `MergeOptions.model_fields` **反向生成 click 参数**：bool 字段变 `--x/--no-x` 开关（`:184-185`），verbosity 特判成 `-v` 计数（`:190-192`），out_shard_size 用 `ShardSizeParamType :147`（经 `parse_kmb` 接受 `5B` 这类写法）。`PrettyPrintHelp :212` 重写 `format_options`，按 `OPTION_CATEGORIES :119-144` 把参数分组渲染（Storage/Output Settings/Performance/Dangerous Options/Miscellaneous）。

**parameter_resolver.py**（66 行，模块 docstring `:4` 自述「Resolve parameter filters, gradients, and defaults in descending precedence」）：`resolve_parameter :19-39` 沿 settings 序列找第一个含该参数名的 scope，交给 `evaluate_setting` 解析；required 参数缺失时抛 RuntimeError 并带 `model.tensor_name` 定位（`:34-38`）。`resolve_parameters :42-66` 分两路：shared 参数用 `sources(None)`（`:51-55`），per-input 参数逐模型解析且**跳过 base model 的非 INPUT scope 参数**（`:64` `if model != base_model or p.scope == ParameterScope.INPUT`）。

**common.py 的三块**：①config 存取——`set_config_value :35`/`get_config_value :48` 按 `.` 分段 walk PretrainedConfig；②模型引用词汇——`ModelPath :61`（path＋revision，字符串形态 `path@rev` 由 `validate_string :65-76` 解析，多 `@` 报错）、`ModelReference :91`（model＋lora＋override_architecture；字符串形态 `model+lora` 由 `:193-202` 解析）。`merged :100-140` 把 LoRA 合进基座：`peft.PeftModel.from_pretrained :132` 加载适配器→`merge_and_unload :136`→落盘到 `lora_merge_cache` 下以 `_unique_id`（`:83-88`，basename＋crc32）命名的目录。`local_path :152-180` 对远端仓做 `snapshot_download`，且按「仓里有没有 .safetensors」决定下载 pattern（`:162-172`）；③torch 环境——`dtype_from_name :228`（认 torch. 前缀＋五种 dtype，其余 RuntimeError）、`parse_kmb :248`（k/m/b 后缀）、`ImmutableMap :267`（把 `immutables.Map` 接入 pydantic，`__get_pydantic_core_schema__ :274-288`）、`ARCH_NAME_TO_AUTO_CLS :309-349`（从 transformers 的 10 个 MODEL_*_MAPPING_NAMES 表反查架构名→Auto 类）、`get_auto_cls :368-385`（查表未中再按后缀名猜，默认 AutoModelForCausalLM）、`get_torch_accelerator_module :388` / `get_torch_accelerator_count :400` / `get_torch_accelerator_type :417` 三个加速器探测工具。

**sparsify.py**：`SparsificationMethod :10-14` 四值（magnitude/random/magnitude_outliers/della_magprune），`RescaleNorm :17-20` 三范数。四个实现共享 `rescaled_masked_tensor :23-53`（mask 后按 l1/l2/linf 范数补偿缩放，`:51-52` 防零除）。`magnitude :56-78` 保留 top-k 绝对值（`:68` `k = max(1, ...)` 保证非空张量至少留一个元素）；`magnitude_outliers :81-115` 先剔 gamma 比例最大值再保密度（`:112` 取排序后 `[n_bot : n_bot+target_n]` 中段）；`bernoulli :118-134`（random 的真身，`:124-128` CPU float16 无 bernoulli 实现时上抛 float32）；`della_magprune :137-174` 按行内排名归一生成 `(density-epsilon)+rank*2ε` 的概率再做 bernoulli（`:164-171`，DELLA 的 MagPrune）。`sparsify :177-198` 是分派器。

## 3 外部连接

- **PyPI 安装链**：pyproject.toml `[build-system] :1-3`（setuptools.build_meta）→ 依赖 `:13-30` → extras `:32-35`。`pip install -e ".[test,dev]"` 是贡献者装法（CONTRIBUTING.md:63）；`mergekit-evolve` 用户必须另装 evolve extra（pyproject.toml:35）。
- **CLI 消费链**：十个 console script（pyproject.toml:41-51）全部落到 `mergekit.scripts.*`（详见 explain-02/06/07/08）。所有脚本的公共参数由 `add_merge_options`（options.py:156）注入——一个装饰器喂全家。
- **配置生态**：`MergeConfiguration` 与 examples/ 目录的 6 个示例 yml（未入图：linear.yml、ties.yml、arcee_fusion.yml、bio-merge.yml、gradient-slerp.yml、orcamini-platy-44layer.yml）构成配方方言；README.md:332 明确指向 examples/。README.md:294-308 描述 `--unsafe-truncate-embeddings`（对应 options.py:20 的 `unsafe_truncate_embeddings` 字段）；README.md:310-314 说明 Python 直调者可用 `mergekit.merge_methods.preprocessing.truncate_vocabulary`。
- **transformers/peft/huggingface_hub 依赖面**：common.py:132（peft 加载 LoRA）、common.py:164/174（hub list_repo_files＋snapshot_download）、common.py:309-349（transformers auto 映射表反射）、options.py:55（`transformers.trainer_utils.set_seed`）。
- **贡献流程**：CONTRIBUTING.md:20-23 要求签 CLA（`CLA.md` 未入图）；`:44-57` 推荐 uv venv；`:68-74` pre-commit install。`.pre-commit-config.yaml` 两个 repo：pre-commit-hooks v5.0.0（check-yaml 带 `--allow-multiple-documents`，`:6-7`——multimerge 的多文档 YAML 依赖这一点；check-added-large-files/check-json/check-ast）＋ ruff-pre-commit v0.14.2（ruff-check --fix ＋ ruff-format，`:13-16`）；`:18-22` 第二段 pre-commit-hooks 加 trailing-whitespace＋end-of-file-fixer。
- **同名异物警告**：`InputModelDefinition` 在 `mergekit/scripts/merge_raw_pytorch.py:29` 还有一个**不同的类**（裸 PyTorch 合并线的本地 schema，字段带 dtype 等），与本层 config.py:82 的同名类无继承关系——读代码时必须看 import 来源。
- docs/ 目录 6 篇 md（create_a_merge_method/evolve/merge_methods/moe/multimerge/tokensurgeon）**未入图**，README 大量内链指向它们（README.md:338、:378、:382、:388、:404）；CONTRIBUTING.md:161 也指向 docs/create_a_merge_method.md。

## 4 数据流

这一层没有运行时「张量流」，它的数据流是**配置数据从 YAML 文本到方法参数的四级流水**：

1. **文本进**：用户写 `config.yml`（merge_method、slices/models/modules、parameters 三层嵌套）→ click 入口读文件 → `MergeConfiguration` pydantic 校验（三选一互斥校验 config.py:144-158、tokenizer 互斥 :160-164）。
2. **选项合流**：CLI flag 经 `add_merge_options`（options.py:156-169）从 kwargs 里抠出 MergeOptions 字段名集合，构造 frozen 的 `MergeOptions` 传入。注意 `:160-162` 是从 kwargs pop——命令行处理与 pydantic 字段定义之间**靠字段名字符串对齐**，改名必须两头同步。
3. **参数解析**：`ConfigReader.parameter_sources`（config.py:194-206）把 slice 级→module 级→config 级（可选叠 model 级）的 parameter dict 按优先级排成序列 → `resolve_parameters`（parameter_resolver.py:42）对方法的每个 ParameterSpec 沿序列取第一个命中 → `evaluate_setting`（config.py:27）做 filter 匹配＋梯度插值 → 得到 per-tensor、per-model 的具体数值。
4. **共享词汇下行**：`ModelReference.merged()`（common.py:100）在需要时把 `model+lora` 落成纯基座引用；`sparsify()`（sparsify.py:177）在任务算术族内核里被逐张量调用，输入 task vector、输出稀疏化后的 task vector。

out_shard_size 的流值得一提：默认值 `parse_kmb("5B")`（options.py:27）在**类定义时**（导入期）就已求值成整数——pydantic 字段默认值是求值后的 50 亿，不是延迟计算。

## 5 设计决策

- **frozen pydantic 做配置载体**：`MergeOptions`（options.py:18）与 `ModelReference`/`ModelPath`（common.py:91/:61）都是 `BaseModel, frozen=True`——配置对象在整个合并流程中被多方传递（planner、executor、io 任务），不可变避免任何一方悄悄改选项；哈希可用（可进 set/dict，referenced_models 就靠 set 去重，config.py:123）。
- **选项定义单源化**：`add_merge_options` 反射 `model_fields` 生成 click 参数（options.py:171-207），加一个选项只改 MergeOptions＋OPTION_HELP＋OPTION_CATEGORIES 三处 dict，不用碰任何 CLI 文件。代价是 bool 的 `--x/--no-x`、`-v` 计数、`--gpu-rich` 等**特例散落在装饰器循环里**（`:184-197`），新特例容易漏。
- **参数优先级链外置成 generator**：`parameter_sources` 只 yield 不解析（config.py:197 docstring 明说 "without resolving them"），把「有哪些来源」与「怎么选」拆开——resolve 侧（parameter_resolver.py:27-33）只认「第一个含参数名的 scope」，这让 base model 跳过逻辑（`:64`）之类策略可以独立演化。
- **registry 之外的一切都晚绑定**：本层从 merge_methods 只 import 类型（parameter_resolver.py:10-14 的 `MergeMethodSpec/ParameterScope/ParameterSpec`），不触发方法注册——`from mergekit import merge_methods` 的循环导入风险被推迟到 task_adapter/api 的函数体内（详见 explain-03）。
- **sparsify 的 random→bernoulli 命名错位**：枚举值叫 `random`（sparsify.py:12）但实现函数叫 `bernoulli`（`:118`）——分派器 `:187-188` 是唯一的映射点。推断：保留 `bernoulli` 是因为它是数学真名，`random` 是 YAML 面向用户的词。
- **ruff 只开 isort**：`[tool.ruff.lint] select = ["I"]`（pyproject.toml:80-81）——格式交给 ruff-format（pre-commit），lint 只管 import 排序，风格约束极轻。pytest 的 `filterwarnings :85-90` 静音四类噪声（两条 huggingface_hub 弃用、"Attempting Automatic Merge" 与 "No architecture config available" 的 UserWarning——后两条正是 auto.py/conversion.py 推断路径的常态输出，见 explain-05）。
- **pyproject 勘误是历史层**：`:38` 的 cg123 旧地址与 `card.py:20` 模板里写死的旧地址（见 explain-08）同源——项目从个人仓（chargoddard/cg123）迁到 arcee-ai org 后元数据没清干净，但徽章（README.md:4）与 clone 命令（README.md:63）已是新地址。

## 6 新人提示

1. **先跑通一条最小合并**：`mergekit-yaml path/to/config.yml ./out [--cuda] [--lazy-unpickle] [--allow-crimes]`（README.md:96）。合并需要基座模型权重——本地路径或 HF 仓（ModelReference 两种都吃，common.py:160-179）。不装 evolve extra 就跑 `mergekit-evolve` 会直接 ImportError（pyproject.toml:35）。
2. **读任何 yml 前先背下优先级链**（README.md:177-183）：slice source 级 > slice 级 > model 级（或 input_model_parameters）> 顶层 catchall。梯度的语义（README.md:172-175）：数值端点按层位置 `t` 插值，布尔/字符串按阶梯选。
3. **方法表不是全集**：README.md:344-358 只有 15 行 18 个方法值，注册表实际有 20 个（ram 与 ramplus_tl 缺席，见 `mergekit/merge_methods/registry.py:19` 与 explain-04）；`mergekit-yaml --help`（README.md:101）与 `merge_methods/__init__.py` 的 `__all__` 才是权威。
4. **dtype 语义**：配方级 `dtype` 是输入转换、`out_dtype` 是输出转换，两者独立（README.md:149-154）；未指定时 bfloat16+float16 会提升到 float32，float64 保留。架构级强制 dtype 优先于这两个字段（README.md:163-164）。
5. **`--allow-crimes` 名字是认真的**：它允许混架构合并（options.py:93 help 文案 "Allow mixing architectures"）；`--unsafe-truncate-embeddings`（options.py:94）默认关、且与 `--allow-crimes` 互相独立（README.md:302）——这两个都在 Dangerous Options 分类（options.py:135-137），动之前读 README.md:294-308 的 UNSAFE 段。
6. **贡献起步**：fork→uv venv→`uv pip install -e ".[test,dev]"`→`pre-commit install`（CONTRIBUTING.md:27-74）；第一次 PR 要过 CLA Assistant（`:22-23`）。写新方法看 CONTRIBUTING.md:161 指向的 docs/create_a_merge_method.md（未入图）。
7. **调试配方**：`MergeConfiguration.to_yaml()`（config.py:166-170）可以把校验后的配置回写成规范化 YAML——对比输入文件能快速发现拼写错的字段（pydantic 默认不忽略未知字段，会直接报错）。
8. 本层与图谱的对应：图谱层「项目总览与打包」（5 文件）、「配方 schema 与全局选项」（3 文件）、「共享基础工具」（2 文件）合成这篇；mergekit/_data 下的架构 JSON 与 jinja 模板虽然被本层文件（common.py 不读，json_definitions.py 读）消费，但属于图谱层「model card 与数据包」，见 explain-08。
