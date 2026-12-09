# explain-08 · CLI 脚本层与 model card（图谱层「CLI 脚本层」＋「model card 与数据包」）

覆盖文件：`mergekit/scripts/` 下七个此前未深读的 CLI——`run_yaml.py`（39 行）、`legacy.py`（130 行）、`layershuffle.py`（132 行）、`bakllama.py`（73 行）、`multimerge.py`（257 行）、`merge_raw_pytorch.py`（273 行）、`fill_missing_params.py`（396 行）、`extract_lora.py`（572 行）——加上 `mergekit/card.py`（222 行，model card 生成）与 `mergekit/_data/` 下三个零行 `__init__.py`（`_data/`、`architectures/`、`chat_templates/`，包数据标记）。moe.py/evolve.py/tokensurgeon.py 三个脚本的完整业务深读分别在 explain-07 与 explain-06。

## 1 角色定位

CLI 层是 mergekit 的用户界面，形态分三档：

**纯薄壳**（run_yaml/legacy/bakllama/layershuffle）：click 参数→构造 `MergeConfiguration`→`run_merge` 一行收工，全部合并逻辑复用主链路。其中 legacy 与 bakllama 是**兼容层**——legacy 复刻 mergekit 前身脚本的命令行风格（`--merge/--density/--weight/--method`），bakllama 直接吃旧 bakllama 工具的 YAML 格式；layershuffle 则是随机层拼接的配方生成器。

**自建任务图**（multimerge/extract_lora/merge_raw_pytorch）：不复用 plan.py 的 MergePlanner，而是**直接用 graph.Executor＋io.tasks 的积木搭自己的 DAG**——multimerge 把多个 merge 配方组织成依赖图，extract_lora 把「加载→减基座→SVD→保存」做成图任务，merge_raw_pytorch 绕过架构层把方法内核直接套在裸张量名并集上。这三个脚本证明了任务图/IO 基础设施可以脱离 HF 模型语义独立复用。

**工具型**（fill_missing_params）：张量级缝合器——把子模型权重填回大模型的骨架（典型场景：VLM 中语言子模型合并后回填），**甚至没有注册进 pyproject 入口**（`[project.scripts]` pyproject.toml:41-51 十个入口里没有它），只能 `python -m mergekit.scripts.fill_missing_params` 调用。

card.py 服务于所有出口：run_merge 收尾时生成 HF 风格的 README.md 模型卡（merge.py:99-109），extract_lora 生成 LoRA 卡。`_data` 三个 `__init__.py` 是纯包标记（0 字节），让 `importlib.resources` 能把 62 份架构 JSON 与 5 份 chat jinja 当包数据发布。

## 2 内部结构

**run_yaml.py**——主入口 `mergekit-yaml`：`@click.command("mergekit-yaml", cls=PrettyPrintHelp)` `:13`，参数就 config_file＋out_path `:14-16`，`add_merge_options` 挂全部全局选项 `:16`；执行体只有「读文件→model_validate→run_merge（透传 config_source 供模型卡引用）」`:22-35`。PrettyPrintHelp 是 options.py 提供的美化 help 类。

**legacy.py**——`mergekit-legacy`：选项组 `:16-66`（`--merge` 多值模型列表、`--density/--weight` 多值、`--method` 默认 ties `:36`、`--naive-count` `:55-60`、`--print-yaml` `:61-66`）。翻译逻辑 `:83-117`：InputModelDefinition 列表 `:83`、density/weight 单值广播到全部模型 `:89-103`、slerp 特判（恰一个权重、进全局参数 t）`:95-97`、naive_count→consensus_method="count" `:107-108`。`--print-yaml` 打印生成的配置 `:119-120`——legacy 姿态与 YAML 姿态的互转桥梁。

**bakllama.py**——入口名就叫 `bakllama`（**十个安装入口里唯一没有 mergekit- 前缀的**，pyproject.toml:45）。本地 pydantic 词汇：`LayerSlice :19-23`（model/start/end/scale）、`BakllamaConfig :26-29`（layer_slices＋embedding/lm_head_source——这两个字段读进来后**并没有被消费**）。翻译 `:53-68`：scale 转成 `ConditionalParameter(value, filter="down_proj")` `:56-59`（只缩放残差路径的 down_proj——与 explain-07 moe 的 is_residual 同一语义），层片直通 `InputSliceDefinition`，最后 `merge_method="passthrough"` `:67`——bakllama 本质是 passthrough 切片合并的历史名。

**layershuffle.py**——`mergekit-layershuffle`：两种模式 `:72-107`。默认模式逐输出层 `random.choices(models, weights=weight)` 选源 `:90-91`，相邻层同源则合并 layer_range `:92-96`（输出切片尽量少）；`--full-random` 模式按权重比例分配层数、层索引也随机、最后全量 shuffle `:72-88`（同层可重复出现——`--clone-tensors` 选项在 bakllama 有、这里靠 MergeOptions 的 clone_tensors 兜）。配方仍走 passthrough `:108-110`；`--print-yaml/--write-yaml/--dry-run` `:112-122` 支持只出配方不跑合并。层数从架构层拿：`arch_info.num_layers(m0_cfg)` `:66-68`。

**multimerge.py**——`mergekit-multi`（注意 click 命令名是 `mergekit-multimerge` `:63`，与安装名 mergekit-multi 不同名）。多文档 YAML（每文档一个 merge 配方＋可选 `name` 字段）组织成依赖图：`load_config :215-253` 用 `yaml.safe_load_all` 拆文档 `:229`、重名/多匿名配置拒绝 `:236-242`、`patched_config :124-168` 递归遍历配置树把「模型路径恰是某中间合并名」的引用改写为 intermediate_dir 下的实际路径 `:141-168`（dict 形态与字符串形态的 ModelReference 都认）并顺手收集依赖集 `used`；`make_tasks :171-212` 递归建 `MergeModelTask`（touched 集合检测循环依赖 `:186-189`，注释明示 None 键代表无名最终合并 `:190-194`）。`MergeModelTask :28-60` 是 Task[str] 子类：arguments 声明对中间合并的依赖 `:36-37`，execute 里 **lazy 短路**——输出目录已有 config.json＋任一权重文件名（MODEL_CHECK_FILENAMES 四选一 `:20-25`）就跳过重算 `:40-49`，否则 run_merge `:54-58`。顶层再起一个 Executor（cpu/cpu，注释「inner executors will handle accelerator」`:118-121`）执行整张配方图。

**merge_raw_pytorch.py**——`mergekit-pytorch`：**本地定义了与 config.py 同名的 `InputModelDefinition`**（`:29-31`，frozen，parameters 是 `Optional[Dict[str, ParameterSetting]]`——与 mergekit/config.py 的同名类字段兼容但独立，本文件不 import 那个）。`RawPyTorchMergeConfig :34-40` 是无 slices 版的合并配方。核心 `plan_flat_merge :87-194`：拿注册方法 `:94`、手工 validate_inputs `:105-107`、用 `SimpleLoaderCache :43-59`（自建单例，不经过 LoaderCache）扫全部模型张量名并集 `:111-114`；逐张量名建任务链——`SimpleLoadTensor :62-84`（raise_on_missing=False、dtype 只允许浮点 `:78-83`，注释「Cast before transfer…preserving checkpoint buffers」`:81`）→ 缺张量三分支 `:142-155`（intersection 跳过/union 容忍/默认报错并列出谁缺谁有）→ `ExecuteMergeMethodTask` 直接复用 `:174-184`（method_name＋TensorDictWrapper＋WeightInfo(name=tensor_name) 裸构造）→ SaveTensor＋FinalizeModel `:185-194`。参数经 `construct_param_dicts :197-221` 走 **parameter_resolver.resolve_parameters**（`:215-221`，与主链路同一参数解析器；注释 `:211-213` 强调隐式基座也要吃到 INPUT 作用域的默认参数）。

**fill_missing_params.py**——未注册入口。主函数 `copy_and_fill_missing_params :50-180`（docstring `:56-97` 详述 VLM 子模型回填场景，typo "fascilitating" `:66`）：输出目录缺省 `{base_stem}--{sub_stem}` `:99-104`；先拷基座全部非权重文件 `:109-123`；断言基座参数严格多于子模型 `:130-133`；`ParameterNamesUtils :203-396` 是静态工具集——`find_prefix :227-250` 在基座首段前缀里穷举（含空前缀），找让子模型名字匹配数最大的那个（子模型张量可能带 `language_model.` 之类模块前缀）；`find_common_ordered_names :252-261` 求保序交集；主循环 `:153-178` 遍历**基座**全部张量——名字在交集内则用子模型张量替换（尺寸不符仅警告 `:167-170`）、否则保留基座张量，逐张量写出。工具集里还有 `remove_size_conflicts :264-303`、`report_names_similarity :333-387`（给出「X% 参数在基座中/顺序是否保持/缺失清单」的诊断文案）、`tensor_shape :389-396`（safe_open get_slice 免载全量）。注意 `remove_size_conflicts/are_common_params_ordered/ordered_sublist/report_names_similarity` 在本文件内**零调用**——是给外部（或未来）诊断用的库存 API。

**extract_lora.py**——`mergekit-extract-lora`：把「微调模型−基座」的任务向量 SVD 分解成 LoRA A/B 矩阵。任务链三件套：`TaskVectorTask :262-278`（`model - base`）、`TaskVectorDecompositionTask :221-259`（float32 上 `torch.linalg.svd` `:236-238`、rank=min(max_rank, s 数) `:239`、`sv_epsilon` 阈值再裁 `:240-241`、**distribute_scale 默认 True 把奇异值平方根均摊给 A/B** `:242-248`，False 则 A 全量 B 单位阵 `:246-248`、nn.Embedding 走 transpose 分支 `:233-234`）、`LoRAModuleSaveTask :281-314`（按 PEFT 命名写 `base_model.model.<name>.lora_A/B.weight`，embedding 是 `lora_embedding` 且无 `.weight` 后缀 `:300-307`；optional 权重无分解则跳过 `:294-299`；priority 1000 压轴 `:310-311`）。规划 `plan_extraction :348-476`：`_make_dummy_model :328-339` 用 meta 设备实例化拿模块树（embeddings 形状对比 `:376-387`——词表不等时强制放弃 embed_lora 改全秩保存）；遍历 named_modules 分类 `:398-468`——embed 且未开 embed_lora → 追加进 modules_to_save 全秩保存 `:418-432`；Linear/Conv1d/Conv2d/Embedding → SVD 分解 `:438-452`；其他类型 → 默认也进 modules_to_save（`--skip-undecomposable` 才跳过）`:453-468`；include/exclude regex 过滤 `:391-396`。收尾 `main :160-193`：从分解结果统计各模块真实秩 `:160-167`、写 adapter_config.json（`make_config_dict :196-218`——r=lora_alpha=最大真实秩 `:211-212`，per-module 差异秩进 rank_pattern/alpha_pattern `:203/213-214`）、用 card.generate_card_lora 写 README `:181-191`。`--multi-gpu` 时换 MultiGPUExecutor `:147-150`。

**card.py**：两张模板 `CARD_TEMPLATE :15-39`（merge 卡：YAML front matter＋方法链接＋模型清单＋完整 YAML 配置）与 `CARD_TEMPLATE_LORA :41-59`。辅助函数链：`is_hf :62-76`（首字符 /~ 或多斜杠判本地路径 `:69-70`、本地不存在则假定 HF repo `:71-72`、再 `repo_exists(token=False)` 确认 `:73-76`）、`extract_hf_paths :79-91`（含 lora 路径）、`method_md :94-109`（从注册表拿 reference_url/pretty_name 生成 `[名字](论文链接)`，未注册方法原样返回 `:101-104`）、`maybe_link_hf/modelref_md :112-137`。`generate_card :140-185`：slerp 特判不写 base（注释 "curse my past self" `:160-162`——slerp 的 base 在 YAML 语义里只是插值端点不是基座）、base 不重复列进清单 `:168-174`、front matter 的 base_model 数组＋tags `:176-179`。`generate_card_lora :188-222`：词表尺寸变化时追加 `[!WARNING]` callout 提醒先 `resize_token_embeddings` 才能加载 `:207-213`。

**_data 三枚 `__init__.py`**（`_data/`、`_data/architectures/`、`_data/chat_templates/` 各一，均 0 字节）：纯包标记，配合 pyproject 的包数据配置（explain-01 §3）让两类资源随 wheel 分发——`architectures/*.json` 由 json_definitions.py 的 `importlib.resources` 遍历（explain-05 §2）；`chat_templates/` 下五份 jinja 模板（alpaca/chatml/exaone/llama3/mistral）被 merge.py 的 chat_template 解析消费：配置里写的短名（如 `chatml`，长度 <256、无换行无花括号）会先到这个目录找 `<name>.jinja` 展开成全文（merge.py:188-198），找不到且不像模板原文才报错 `:200-201`——`chat_template: auto` 的多数投票选择在 `:185-186`。

## 3 外部连接

- **入口注册表**（pyproject.toml:41-51，十项）：mergekit-yaml/run_yaml:main、mergekit-legacy、mergekit-layershuffle、bakllama、mergekit-moe、mergekit-tokensurgeon、mergekit-extract-lora、mergekit-evolve、mergekit-pytorch、mergekit-multi。README.md 的工具索引与之基本对应，但 **fill_missing_params 既不在入口表也不在 README**（grep 实证零命中）。
- **对主链路的依赖**：四个薄壳只碰 config/merge/options 三模块；merge_raw_pytorch 深挖到 merge_methods.get＋task_adapter.ExecuteMergeMethodTask＋parameter_resolver（`:13-26` 的 import 块是 CLI 层里最重的）；extract_lora 依赖 architecture（arch_info_for_config＋WeightInfo 兜底构造 `:403-414`）、io.tasks、card、multigpu_executor。
- **card.py 的消费方**：merge.py:17 import、:103-109 在 `--write-model-card`（默认开）时写 README.md＋:111-113 顺手存 mergekit_config.yml；extract_lora.py:183-191 是第二个消费方。模板里的仓链接一张指 cg123/mergekit（CARD_TEMPLATE `:20`）一张指 arcee-ai/mergekit（CARD_TEMPLATE_LORA `:46`）——**两代 org 并存**，与 pyproject.toml:38 repository 仍指 cg123 同源（explain-01 勘误）。
- **multimerge 对 Executor 的嵌套**：外层 Executor 调度 MergeModelTask，每个 task 的 execute 内部又跑完整 run_merge（内层自建 Executor）——两层图嵌套，外层只管依赖与 lazy 短路。
- **merge_raw_pytorch 与 HF 生态解耦**：输入是磁盘上的 .pt/.safetensors（SimpleLoaderCache 直接 ShardedTensorIndex.from_file `:56-58`），没有 config/tokenizer/架构层参与——README.md:390-397 明说「not necessarily Hugging Face Transformers」。
- **测试面**：tests/ 有 extract_lora/multimerge 的回归（未入图）；fill_missing_params 的 ParameterNamesUtils 工具被设计成可独立测试的纯函数集。

## 4 数据流

**薄壳流**（四脚本同构）：click args → （可选的 pydantic 本地配置解析）→ MergeConfiguration 构造（legacy 的参数广播/bakllama 的 ConditionalParameter/layershuffle 的随机切片）→ run_merge → 主链路接管。`--print-yaml` 分支在 run_merge 之前短路。

**multimerge 流**：多文档 YAML → load_config（名字去重＋路径改写＋依赖收集）→ make_tasks（递归＋环检测）→ Executor 逐任务执行：依赖的中间模型全部就位后才跑本配方；lazy 模式下已有产物的节点直接返回路径（断点续跑语义）。无名文档落到 --out-path，其余落 intermediate_dir/<name>。

**merge_raw_pytorch 流**：配置 → 扫张量名并集 → 逐名字 [SimpleLoadTensor(每模型) → ExecuteMergeMethodTask(直接内嵌 gather) → SaveTensor] → FinalizeModel。与主链路的差别：没有架构层（WeightInfo 只带名字）、没有 tokenizer/词表对齐、没有层切片——「平铺合并」。

**extract_lora 流**：meta 模型实例 → 模块分类规划 → 每模块 [LoadTensor(base)+LoadTensor(ft) → TaskVectorTask(减法) → SVD 分解 → LoRAModuleSaveTask(A/B)]，modules_to_save 模块走 [LoadTensor → SaveTensor] 全秩链 → 真实秩统计 → adapter_config.json＋README.md。输出是 PEFT 可直接加载的 adapter 目录。

**fill_missing_params 流**：基座非权重文件全拷 → 名字对齐（前缀穷举＋保序交集）→ 遍历基座张量逐个「替换或保留」→ TensorWriter 写出。单遍顺序 IO，无图。

## 5 设计决策

- **薄壳与厚壳分层**：越「配置翻译」越薄（run_yaml 39 行），越「自主编排」越厚（extract_lora 572 行）。分界线是「是否需要 MergePlanner 之外的任务形状」——需要时就直接用 Executor 积木，而不是给 plan.py 加特例。这让 plan.py 保持「HF 模型合并」的单一职责。
- **legacy/bakllama 的兼容哲学**：旧工作流不迁移就进来（legacy 命令行风格、bakllama YAML 格式都在门口翻译成标准 MergeConfiguration），内部只认一种配置。bakllama 保留无前缀入口名是同样的迁就。`--print-yaml` 是官方给的迁移路径——把旧格式转成新 YAML 后就可以抛弃兼容层。
- **ConditionalParameter(filter="down_proj")**（bakllama.py:56-59）：层片 scale 只作用于残差分支——直接编码了「缩放输出投影会破坏残差流恒等」的经验，与 moe 层 residual_scale 只乘 down_proj（explain-07）、任务向量族 lambda 不碰基座同一思想：**对残差路径特殊对待**是这个仓的一贯数值直觉。
- **multimerge 的 lazy 短路**（:40-49）：多阶段合并常在中途失败重跑；「输出目录有 config.json＋任一权重文件就跳过」是廉价的幂等性——不校验完整性（部分写入的烂模型也会被跳过），但配合 TensorWriter 的原子索引 finalize 足够实用。这是工程妥协而非严谨设计，重跑前最好手动清可疑目录。
- **merge_raw_pytorch 复用 ExecuteMergeMethodTask 而非重写内核调用**：方法内核的参数解析/dtype 契约/批打包全部继承，只换掉 gather 层——「框架可复用的是任务协议，不是具体任务」的实证。同名 InputModelDefinition 的局部重定义（`:29`）则是对 config.py 的谨慎绕开：raw 合并的模型是路径而非 HF 引用语义，作者选择不复用而非冒险共享。
- **SVD 的 scale 分配**（extract_lora.py:242-248）：ΔW=USVᙩ，LoRA 是 A@B。distribute_scale=True 时 A=√S·V、B=U·√S——两矩阵范数均衡，数值上比 A=SV、B=U（scale 全压一边）更不容易爆；lora_alpha=r 的设定（`:211-212`）让缩放因子 alpha/r=1，分解即最终权重，无额外缩放。
- **卡模板的论文链接自动化**（card.py:94-109）：方法注册表里的 reference_url（explain-04 各内核的 @merge_method 参数）最终流进用户可见的模型卡——注册元数据与用户文档的闭环；未注册方法优雅降级为纯文本。
- **fill_missing_params 不注册入口**：VLM 回填是低频专家操作，作者没打算把它暴露成一级 CLI；但 ParameterNamesUtils 的名字对齐工具（前缀穷举/保序子列/相似度报告）写得很完整——「先写成库，入口以后再说」。

## 6 新人提示

1. **入口名对照表有坑**：安装名 mergekit-multi ↔ click 命令名 mergekit-multimerge（multimerge.py:63）——`pip show -f` 与 `--help` 看到的名字不一致；bakllama 无前缀；fill_missing_params 根本没装入口，要用 `python -m mergekit.scripts.fill_missing_params`。
2. **merge_raw_pytorch 的同名类不是 bug**：scripts/merge_raw_pytorch.py:29 的 InputModelDefinition 与 mergekit/config.py 的同名类是两个独立定义（字段集不同源）。读代码时看到 `from mergekit.config import InputModelDefinition` 的才是主链路那个；本文件的局部版本故意不共享（frozen＋参数类型更宽）。
3. **multimerge 的 lazy 不是事务**：跳过判据只查文件存在（:40-49），部分写入的坏目录会被当成已完成。中断重跑前 `ls intermediate_dir/*/` 检查有没有缺 index 的目录，宁可删掉重算。
4. **extract_lora 的 rank 语义**：adapter_config.json 的 r 是**全模型最大真实秩**（:167），各模块实际秩可能更低并记录在 rank_pattern——PEFT 加载时会按 pattern 覆盖，别看到 r=128 就以为每个模块都是 128。词表不等时嵌入自动转全秩保存（:381-386），README 会有 WARNING callout 提醒 resize。
5. **layershuffle 的两种模式语义完全不同**：默认模式层索引保序（只是选源随机），full_random 层索引也乱（可能重复/跳层）——后者输出的模型大概率不可用，是研究/娱乐用途；`--dry-run --print-yaml` 先看配方再决定。
6. **card.py 的 is_hf 判定有边界**：本地不存在 + 形如 org/name → 假定 HF repo（:71-72）——离线环境下本地相对路径打错字会被当成 HF 名字，报错信息会有误导性；repo_exists(token=False) 还会发网络请求，纯离线生成卡时注意。
7. **模板链接的两代 org**：CARD_TEMPLATE 指向 cg123/mergekit（:20）、CARD_TEMPLATE_LORA 指向 arcee-ai/mergekit（:46）、pyproject.toml:38 也是 cg123——发布于仓改姓前后不同时期的痕迹，改模板时统一成 arcee-ai 即可（上游已知债务）。
8. **图谱对应**：本篇＝图谱层「CLI 脚本层」（scripts/ 全部 11 文件中本篇深读 8 个＋moe/evolve/tokensurgeon 三篇另述）＋「model card 与数据包」（card.py＋_data 两标记）。任务图复用模式（multimerge/extract_lora/merge_raw_pytorch 三例）是理解 graph.Executor 通用性的最好教材，与 explain-02 的主链路任务形状对照阅读。
