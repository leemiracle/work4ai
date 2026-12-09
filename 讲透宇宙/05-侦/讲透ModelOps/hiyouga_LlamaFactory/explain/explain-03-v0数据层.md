# explain-03 · v0 数据层：模板、数据集与处理器（图谱层 3：17 文件）

> 覆盖 17 个文件级节点：`src/llamafactory/data/` 十文件（template/tool_utils/formatter/converter/parser/loader/data_utils/mm_plugin/collator/__init__）＋ `data/processor/` 七文件。这一层回答：**一条原始样本如何变成可训练的 input_ids/labels**。

## 1. 角色定位

数据层是 v0 训练管线的「进料系统」。它在模型见到数据之前完成四件事：登记（dataset_info.json 条目解析成 `DatasetAttr`）、取数（HF/ModelScope/OpenMind/脚本/本地文件五路来源）、对齐（三大格式统一成 `_system/_q/_a` 消息结构）、编码（按对话模板 tokenize 成张量）。四件事分别由 parser→loader→converter→processor 四组文件承担，template 与 tool_utils 提供模型方言，mm_plugin 处理多模态，collator 在最后组 batch。它是全仓与 `data/dataset_info.json` 唯一真正对接的代码层（explain-01 第 3 节的消费者在这里落地）。

## 2. 内部结构

**登记与取数**：

- `src/llamafactory/data/parser.py`：`DatasetAttr`（`src/llamafactory/data/parser.py:27`）是 dataset_info.json 单条目的强类型映射——`load_from` 五值 Literal（`:31`）＋`formatting` 四值 Literal `alpaca/sharegpt/openai/gs1`（`:33`）＋列名映射字段（system/tools/images/videos/audios `:41-45`、chosen/rejected/kto_tag `:47-49`）。`get_dataset_list`（`:93`）支持三种注册表来源：dict 直传（`:98-99`）、`REMOTE:` 前缀从 HF hub 拉 dataset_info.json（`:103-104`）、默认本地 `os.path.join(dataset_dir, DATA_CONFIG)`（`:106`）。
- `src/llamafactory/data/loader.py`（336 行）：`_load_single_dataset`（`src/llamafactory/data/loader.py:51`）按 `load_from` 五分支定路径——hub 类三分支（`:60-63`）、script（`:65-68`）、cloud_file（`:70-71`）、file（`:73-89`，目录则列全部文件、扩展名查 `FILEEXT2TYPE` 白名单且要求同目录同类型 `:88-89`）。ms_hub 分支（`:93-110`）现场 `check_version("modelscope>=1.14.0")` 并把 `MsDataset` 转成 HF Dataset（`:109-110`）。上层：`_get_merged_dataset`（`:164`）合并多数据集、`_get_dataset_processor`（`:189`）选处理器、`_get_preprocessed_dataset`（`:229`）套 process_fn、`get_dataset`（`:276`）总入口。两条快路：`tokenized_data` 直接 `get_dataset_module`（`:291`）、dict 形式直通（`:336`）。
- `src/llamafactory/data/data_utils.py`（203 行）：`Role` StrEnum 五值 USER/ASSISTANT/SYSTEM/FUNCTION/OBSERVATION（`src/llamafactory/data/data_utils.py:38-43`）；`DatasetModule` TypedDict（`:46`）；`merge_dataset`（`:51`）带 interleave 权重、`split_dataset`（`:85`）按 val_size 切分；`get_dataset_module`（`:134`）把 Dataset/DatasetDict 包成统一模块；云路径读取 `setup_fs`（`:158`）＋`read_cloud_json`（`:183`）走 fsspec。

**对齐与格式**：

- `src/llamafactory/data/converter.py`（425 行）：`DatasetConverter` 基类（`src/llamafactory/data/converter.py:39`，`_find_medias` `:43` 把本地媒体相对路径拼上 `media_dir`）；三个内置实现 `AlpacaDatasetConverter`（`:85`）、`SharegptDatasetConverter`（`:135`）、`OpenAIDatasetConverter`（`:231`）；注册表 `DATASET_CONVERTERS`＋`register_dataset_converter`（`:377`，重名直接 ValueError）＋`get_dataset_converter`（`:385`）；`align_dataset`（`:393`）是总入口，对 IterableDataset 走 `.map` 流式分支。
- `src/llamafactory/data/formatter.py`（159 行）：`Formatter` ABC（`src/llamafactory/data/formatter.py:27`）只有一个 `apply` 方法返回 SLOTS；四个实现——`EmptyFormatter`（`:45`）、`StringFormatter`（`:61`，`{{query}}` 占位替换）、`FunctionFormatter`（`:91`，把函数调用文本压成模型方言）、`ToolFormatter`（`:144`，`:146` `get_tool_utils(self.tool_format)` 现场取工具方言）。
- `src/llamafactory/data/tool_utils.py`（1,202 行）：`FunctionCall` NamedTuple（`src/llamafactory/data/tool_utils.py:26`）＋`ToolUtils` ABC（`:152`，两个方法：`parse` 工具调用文本→FunctionCall、`extract` 生成文本里找工具调用）＋18 个方言实现：`DefaultToolUtils`（`:177`）、`Gemma4ToolUtils`（`:241`）、`GLM4ToolUtils`（`:401`）、`Llama3ToolUtils`（`:439`）、`MiniMaxM1ToolUtils`（`:477`）、`MiniMaxM2ToolUtils`（`:524`）、`MiniCPM5ToolUtils`（`:582`）、`MistralToolUtils`（`:648`）、`QwenToolUtils`（`:682`）、`Qwen35ToolUtils`（`:727`）、`Qwen38ToolUtils`（`:778`）、`GLM4MOEToolUtils`（`:792`）、`GLM5NextToolUtils`（`:824`）、`Xing4ToolUtils`（`:862`）、`SeedToolUtils`（`:942`）、`LingToolUtils`（`:992`）、`LFM2ToolUtils`（`:1006`）、`Exaone45ToolUtils`（`:1133`）。

**模板与多模态**：

- `src/llamafactory/data/template.py`（2,795 行）：`Template` dataclass（`src/llamafactory/data/template.py:41`）17 个字段——七个 Formatter 槽位（format_user/format_assistant/format_system/format_function/format_observation/format_tools/format_prefix `:42-48`）＋`default_system`/`stop_words`/`thought_words`/`tool_call_words`（`:49-52`）＋五个行为开关（efficient_eos/replace_eos/replace_jinja_template/enable_thinking/preserve_thinking `:53-57`）＋`mm_plugin`（`:58`）。核心方法 `encode_oneturn`（`:60`）与 `encode_multiturn`（`:76`）、token 化 `_convert_elements_to_ids`（`:113`）与 `_encode`（`:132`）。子类八个：`Glm5NextTemplate`（`:343`）、`MossVLTemplate`（`:410`）、`Llama2Template`（`:454`，加 BOS 处理）、`ReasoningTemplate`（`:524`，思考链截断）及其方言 `Qwen38ReasoningTemplate`（`:593`）/`Glm47ReasoningTemplate`（`:667`）/`Xing4ReasoningTemplate`（`:679`）/`Exaone45Template`（`:735`）。`get_template_and_fix_tokenizer`（`:895`）按 `data_args.template` 查表并给 tokenizer 打补丁（加 stop words、修 pad token）；`register_template`（`:757`）＋文件尾 **129 个注册调用**（首 `:946`，尾 `:2788`，`grep -c` 现数）构成模板注册表——这就是 `template: qwen3` 这类 YAML 值的全部合法取值来源。
- `src/llamafactory/data/mm_plugin.py`（3,502 行）：`MMPluginMixin`（`src/llamafactory/data/mm_plugin.py:142`）提供 processors/tokenizer 探测与公共工具；`BasePlugin`（`:421`）定义 `process_messages`/`get_mm_inputs` 接口；**26 个插件类**（另有基类 `MMPluginMixin`，全文件 27 个 class）覆盖 `Qwen2VLPlugin`（`:2257`）与 `Qwen3VLPlugin`（`:2607`，继承前者）、`Llama4Plugin`（`:1362`）、`Gemma3Plugin`（`:876`）、`InternVLPlugin`（`:1180`）、`MiniCPMVPlugin`（`:1560`）、`MllamaPlugin`（`:2013`）、`PixtralPlugin`（`:2133`）、`Qwen2AudioPlugin`（`:2202`）、`Glm5NextPlugin`（`:2781`）、`GLM4VPlugin`（`:2988`）等；`register_mm_plugin`（`:3483`）＋`get_mm_plugin`（`:3491`）收口。
- `src/llamafactory/data/collator.py`（644 行）：四个 collator——`MultiModalDataCollatorForSeq2Seq`（`src/llamafactory/data/collator.py:137`，继承 transformers `DataCollatorForSeq2Seq`，额外搬 `_features` 多模态特征）、`SFTDataCollatorWith4DAttentionMask`（`:506`，packing/FA2 场景产 4D attention mask）、`PairwiseDataCollatorWithPadding`（`:578`，DPO/RM 双样本）、`KTODataCollatorWithPadding`（`:604`，带 kto_tag 标签）。

**processor/ 七文件**：`processor_utils.py` 的 `DatasetProcessor` ABC（`src/llamafactory/data/processor/processor_utils.py:29`）以 `preprocess_dataset`（`:38`）为唯一抽象入口（map 到样本的 token 级函数在各类内部闭包）；六个实现按训练阶段分流——`supervised.py` 的 `SupervisedDatasetProcessor`（`src/llamafactory/data/processor/supervised.py:51`）＋`PackedSupervisedDatasetProcessor`（`:146`，packing 产物带 `PackingParams` 元数据：`sequence_boundaries` 累积边界＋三类 mm 的 subseq 索引＋`right_padding_length`，字段表 `:34-47`）；`src/llamafactory/data/processor/pairwise.py:30`（成对编码 chosen/rejected）、`src/llamafactory/data/processor/pretrain.py:26`（纯文本续训、labels 不掩 loss）、`src/llamafactory/data/processor/feedback.py:30`（KTO 标签）、`src/llamafactory/data/processor/unsupervised.py:30`（PT 互补的非监督式）；`src/llamafactory/data/processor/__init__.py:15-20` 统一 re-export 七类、`__all__`（`:23-31`）七项。

## 3. 外部连接

- **上游**：`src/llamafactory/train/tuner.py` 的 `run_exp` 调 `get_dataset`（`src/llamafactory/data/loader.py:276`）；`src/llamafactory/chat/chat_model.py`、eval、WebUI 预览都经 `get_template_and_fix_tokenizer`（`src/llamafactory/data/template.py:895`）取模板。
- **下游**：processor 产出的 tokenized dataset 交给 `train/` 各 workflow；collator 由 `src/llamafactory/train/sft/workflow.py`（`get_train_dataset` 附近）与 `train/ppo/workflow.py` 消费。
- **横向**：`tool_utils` 只被 `formatter.py`（ToolFormatter）与 `template.py` 引用——工具方言是格式层内部细节；`mm_plugin` 被 `template.py` 与 `processor/supervised.py` 两处消费；`constants.py` 的 `DATA_CONFIG`（explain-02）在 `src/llamafactory/data/parser.py:106` 落地，`IGNORE_INDEX`（`src/llamafactory/extras/constants.py:50`）在 processor 掩码 labels 时全程使用。
- v1 对照：`src/llamafactory/v1/core/data_engine.py` 是另一套数据引擎（YAML 描述＋converter 注册表），与这层并行、互不 import——`grep` 实证 `v1/` 目录不 import `data/loader.py`。

## 4. 数据流

一条 alpaca 样本的完整旅程：`dataset: alpaca_en_demo` → `get_dataset_list`（`src/llamafactory/data/parser.py:93`）从 `data/dataset_info.json` 读条目构造 `DatasetAttr`（hf_hub_url 字段→`load_from="hf_hub"`）→ `_load_single_dataset`（`src/llamafactory/data/loader.py:51`）经 `load_dataset` 取远程数据 → `align_dataset`（`src/llamafactory/data/converter.py:393`）选 `AlpacaDatasetConverter`，产出 `{"_system": "", "_q": [instruction+input], "_a": [output]}` → `get_template_and_fix_tokenizer`（`src/llamafactory/data/template.py:895`）按模板名取 Template → `SupervisedDatasetProcessor`（`src/llamafactory/data/processor/supervised.py:51`）在 map 里调 `template.encode_oneturn`（`src/llamafactory/data/template.py:60`）得 input_ids/labels（非 assistant 段掩成 IGNORE_INDEX）→ 可选 packing 换 `PackedSupervisedDatasetProcessor`（`src/llamafactory/data/processor/supervised.py:146`；选型点在 `src/llamafactory/data/loader.py:201-215`）→ `split_dataset`（`src/llamafactory/data/data_utils.py:85`）切 train/val → 训练循环里 `MultiModalDataCollatorForSeq2Seq`（`src/llamafactory/data/collator.py:137`）组 batch。多模态样本在 `_encode` 处由 `mm_plugin.process_messages` 把 `IMAGE_PLACEHOLDER` 换成真实 token 并收集 `_features`。

## 5. 设计决策

- **注册表三连**：模板（`register_template` `src/llamafactory/data/template.py:757`）、转换器（`register_dataset_converter` `src/llamafactory/data/converter.py:377`）、多模态插件（`register_mm_plugin` `src/llamafactory/data/mm_plugin.py:3483`）同构——名字查表、重名报错、装饰器式扩展。新加模型支持＝一个注册调用，不动分发逻辑。
- **方言外置**：模型间的工具调用差异收进 `tool_utils.py` 的 18 个类、思考链差异收进 `ReasoningTemplate` 家族（`src/llamafactory/data/template.py:524` 起）——`Template` 本体只管「格式槽位」，不硬编码任何模型特例（Llama2 加 BOS 是例外，`:454`）。
- **processor 按阶段分流而不是 if-else**：六个 processor 类对应 PT/SFT/偏好/反馈/非监督五种数据形态，`_get_dataset_processor`（`src/llamafactory/data/loader.py:189`）按 `training_args.stage`＋`ranking`/`kto_tag` 选型——新增阶段加文件，符合开闭原则。
- **`PackingParams` 显式携带子序列边界**（`src/llamafactory/data/processor/supervised.py:34-47`）：packing 后多条样本挤进一个序列，attention mask 与 mm 特征对位全靠这份数据——元数据跟数据走，而不是训练侧反推。
- **ms_hub 分支的懒检查**：`check_version("modelscope>=1.14.0")` 只在真用到 ModelScope 时触发（`src/llamafactory/data/loader.py:94`）——可选依赖不在 import 期爆炸，与 extras/packages 的探测哲学一致。
- 勘误钉版：模板注册数是 **129**（`grep -c '^register_template('` 现数，`src/llamafactory/data/template.py:946-2788`），不是某些文档口口相传的「上百个模板」的模糊数；`formatting` 在代码里有第四个合法值 `gs1`（`src/llamafactory/data/parser.py:33`），而 `data/README.md` 只写 `{alpaca, sharegpt}`（`data/README.md:14`）——文档落后于代码。

## 6. 新人提示

- 排「数据没对齐」类 bug 的顺序：先查 `dataset_info.json` 条目字段名（对照 `src/llamafactory/data/parser.py:31-50` 的 DatasetAttr），再查 `formatting` 与 `columns` 匹配，最后才看模板——九成问题在前两步。
- 想知道某个模板到底长什么样：`grep -n 'name="qwen3"' src/llamafactory/data/template.py` 直接跳到注册调用处，参数就是 format_user/slot 内容原文。
- 自定义数据集最快路径：本地 jsonl＋`file_name` 登记（explain-01 第 2 节字段表），`load_from="file"` 分支（`src/llamafactory/data/loader.py:73`）零网络依赖；注意目录下**扩展名必须一致**（`:88-89` 会硬报错）。
- 调试 processor 时用 `max_samples: 16` 截断数据集再看 tokenize 结果，比读 3,000 行 mm_plugin 快得多；`PackingParams`（`src/llamafactory/data/processor/supervised.py:34`）的字段注释是理解 packing 实现的最佳入口。
- 18 个 ToolUtils 方言（`src/llamafactory/data/tool_utils.py:177-1133`）读三个就懂模式：Default（`:177` 基线）、Qwen（`:682`、`Qwen35` `:727` 微调差）、Mistral（`:648`、完全不同的话）——其余都是这三类的变奏。
