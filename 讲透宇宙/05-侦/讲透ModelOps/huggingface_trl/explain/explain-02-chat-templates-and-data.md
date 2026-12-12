# explain-02 · 聊天模板与数据处理（图谱层 3，66 文件）

## 1. 角色定位

数据进仓第一站：把 conversational／standard 两种原始格式变成 trainer 可吃的 token 序列。本层 66 件＝`trl/chat_templates/` 下 63 个 jinja 模板（34 原版＋29 训练版）＋`trl/chat_templates/README.md`（320 行）＋`trl/chat_template_utils.py`（1307 行，模板加载与探测中枢）＋`trl/data_utils.py`（1027 行，提示抽取／模板应用／序列打包）。所有七个 trainer 都 import `trl/data_utils.py`（其中四个还直接 import `trl/chat_template_utils.py`）；模板正确性直接决定 loss mask 的边界——`{% generation %}` 块标错位置，监督信号就落在错误 token 上。

## 2. 内部结构

**模板资产（63 个 jinja）**在 import 时全量读成模块级常量：34 个原版常量在 `trl/chat_template_utils.py:581-650`，29 个训练版常量在 `trl/chat_template_utils.py:955-1029`（都是 `(_CHAT_TEMPLATES_DIR / "xxx.jinja").read_text(...)`，名字长的换行写）。两用途（README 自述）：①identity comparison——与模型出厂模板比对，追踪上游变化；②training patches——加 `{% generation %}` 掩码与 prefix-preserving 性质。覆盖 Qwen 全家（qwen2_5／qwen3／qwen3_5 think/nothink／qwen3_6／qwen3_8／VL 版／instruct_2507）、Llama 3 系、Gemma 系（含 diffusion_gemma）、DeepSeek（r1_distill／v3）、GLM4-MoE、GPT-OSS、Nemotron 3 三档（nano／super／ultra）与 Nemotron 3.5 Lightning、Cohere／Cohere2、Phi3／Phi3.5、LFM2 系（lfm2／lfm2_2_5／lfm2_2_5_vl）、idefics3、llava_next、muse_glimmer。**无训练版的 5 个原版**：gemma4／lfm2_2_5／lfm2_2_5_vl／llama3_1／llama3_2——其中 lfm2_2_5 系原版自带 `{% generation %}`，无需变体。

**`trl/chat_template_utils.py` 关键函数**：`get_training_chat_template`（`trl/chat_template_utils.py:1032`）按**原版模板字符串相等**匹配、命中才换训练版，模板已满足两性质则返回 None；`processing_class` 与废弃别名 `tokenizer` 同时传抛 TypeError（`trl/chat_template_utils.py:1090-1091`）。`supports_tool_calling`（`trl/chat_template_utils.py:759`）用 4 个哨兵串渲染探测工具调用全链路——基础 Llama 3 模板只读 `message['content']` 吞掉 `tool_calls`、Cohere2/Phi3 吞 tool 消息，都判 False（docstring 在 `trl/chat_template_utils.py:763-767`）。`is_chat_template_prefix_preserving`（`trl/chat_template_utils.py:825`）探「前缀不受后继消息影响」性质，对 VLM 处理器塞 8×8 dummy image 再渲染比对。`parse_response`（`trl/chat_template_utils.py:1240`）解析生成序列为结构化响应，含对错误追加 EOS 的 `removesuffix` 热修（transformers#42249）与 tool_calls 字段校验。版本开关 `_SUPPORTS_RESPONSE_TEMPLATE`（`trl/chat_template_utils.py:34`）＝transformers>=5.13.0.dev0——新式 transformers 原生认 `response_template`，旧版走 legacy `*_schema` 字典＋`add_response_schema`（`trl/chat_template_utils.py:656`，注释 `trl/chat_template_utils.py:328`）。

**`trl/data_utils.py` 关键函数**：`extract_prompt` 从 chosen/rejected 对中抽公共前缀（`trl/data_utils.py:632-636`）——首个不等位前一元素是空格则 `idx-=1`，**idx=0 时负索引回绕取末元素**，单字符 prompt 边界隐患；`pack_dataset`（`trl/data_utils.py:846`）按 `seq_length` 打包，三策略 `bfd`／`bfd_split`／`wrapped`；`_pack_wrapped`（`trl/data_utils.py:829`）必须用 `flatten()` 而非 `values`——后者忽略数组自身 offset，而批式 `map` 里除首批外每个 table 都是切片（注释 `trl/data_utils.py:833-834`）。公共 API 还含 `apply_chat_template`／`is_conversational`／`maybe_*` 惰性版／`unpair_preference_dataset`／`prepare_multimodal_messages`（VLM 消息归一）等 12 个（`trl/__init__.py:35-48`）。

## 3. 外部连接

- 消费方是全部七个 trainer：都 import `trl/data_utils.py`，其中 SFT／Reward／GRPO／Distillation 四个还直接 import `trl/chat_template_utils.py`（DPO／KTO／RLOO 不直接用）；`trl/__init__.py:29-48` 把 4＋12 个 API 挂上包门面。
- 上游是 transformers 的 jinja 渲染器与 tokenizer 的 `apply_chat_template`；`_SUPPORTS_RESPONSE_TEMPLATE`（`trl/chat_template_utils.py:34`）直接以版本号切换 response_template/response_schema 两条路径。
- 下游是 `trl/trainer/grpo_trainer.py` 的 `_tokenize_prompts`（模板渲染后 tokenize）与 `parse_response`（生成结果解析回工具调用）。
- jinja 资产随包分发（`MANIFEST.in:6-7`），用户装 trl 即得全部模板，不依赖 Hub 在线获取。

## 4. 数据流

conversational 样本（`[{"role":..,"content":..},...]`）→ `maybe_apply_chat_template` 按 processing_class 的模板渲染（或训练时先经 `get_training_chat_template` 换训练版）→ 文本＋`{% generation %}` 掩码 → tokenize 成 input_ids／completion_mask → 偏好数据经 `extract_prompt` 抽公共 prompt、`unpair_preference_dataset` 拆 chosen/rejected 成两行 → 需要长序列时 `pack_dataset` 按 BFD 装箱（`bfd_split` 允许跨箱拆分样本，`wrapped` 无视序列边界、从中间截断以填满每箱）。GRPO 在线生成则反向走：completion token ids → `parse_response` 还原成消息结构（含 tool_calls），供奖励函数按消息打分。

## 5. 设计决策

- **模块导入时全量读 63 个模板**而非按需读盘：模块级常量换来 O(1) 匹配（`get_training_chat_template` 靠字符串相等），代价是 358,722 字节文本常驻（63 个 jinja 合计）——`import trl` 本身因惰性加载不触发，首次访问 `trl.data_utils`／`trl.chat_template_utils`（任一 trainer 都会）才读；与惰性加载哲学（explain-01）不冲突，因为读文件不 import 重依赖。
- **训练版不改正文只动掩码**：如 glm4moe_training.jinja（全目录唯一 CRLF 换行）除加生成块外，把下一回合角色头（`<|observation|>` 等）改由 assistant 回合末尾发出并落在掩码内；deepseekv3_training 给 `arguments` 加 `| tojson`（原版裸字符串拼接遇 dict 会崩）但保留 `</think>` split。
- **模板内防御式 `raise_exception` 是常态**：gptoss.jinja 对 content/thinking 里的 `<|channel|>` 标签、muse_glimmer.jinja 对非 mapping 的 `tool_call.function.arguments` 都直接抛错——HF jinja 沙箱解析不了就 fail fast，不静默产出坏训练样本。
- **家族分叉要逐版对读**：llama3_2.jinja（93 行）相对 llama3_1.jinja（109 行）删掉内置工具线（无 `builtin_tools` 声明、无 `<|python_tag|>`／`<|eom_id|>` 分支）；qwen3_8.jinja 的 `preserve_thinking` 默认真（`trl/chat_templates/qwen3_8.jinja` 第 116 行，`is undefined or is true`）而 qwen3_6.jinja 默认假（`trl/chat_templates/qwen3_6.jinja` 第 100 行，`is defined and is true`）——同族不同代语义漂移的实例。
- **已知模板级坑**：deepseek_r1_distill.jinja 的 tool_calls 收尾记号只写在 else（第二条及以后）分支——一条消息恰一个 tool call 时不输出收尾；cohere.jinja 有永假分支 `{% elif false == true %}`（内含 23 语言 Aya 默认系统提示，死代码但保留）；README 正文完全未提及 4 个模板（diffusion_gemma、diffusion_gemma_training、qwen3_instruct_2507、qwen3_instruct_2507_training），对账以目录为准。
- **qwen3_8.jinja 的 `reasoning_effort`**（`trl/chat_templates/qwen3_8.jinja` 第 45-48 行）默认 `xhigh`、合法值 xhigh/medium/low，越界 `raise_exception`——与 gptoss.jinja 的三 kwarg（builtin_tools／model_identity 缺省 "You are ChatGPT, a large language model trained by OpenAI."／reasoning_effort 默认 medium）对照，可见各厂把推理预算参数放模板层的设计趋同。

## 6. 新人提示

- 排查「loss 掩码错位」先看两件事：模板是否被换成训练版（打印 `tokenizer.chat_template` 前后对照）、`{% generation %}` 是否覆盖且只覆盖 assistant 正文。
- 加新模型支持＝在 `trl/chat_templates/` 放一对 `xxx.jinja`＋`xxx_training.jinja`，再到 `trl/chat_template_utils.py:581-650`（原版段）与 `trl/chat_template_utils.py:955-1029`（训练版段）各加一个常量，并在 `get_training_chat_template` 的相等判断链里加一条分支（`trl/chat_template_utils.py:1109-1199`）；漏了分支就落到函数末尾的 ValueError（`trl/chat_template_utils.py:1196-1199`）。
- debug 渲染问题时 `enable_thinking`／`preserve_thinking`／`reasoning_effort` 这些模板 kwarg 要显式传：qwen3_5 的 think 与 nothink 版只差 generation prompt 分支方向（`trl/chat_templates/qwen3_5_think.jinja:149-152`，两版 diff 共 9 行全在此处）。
- `pack_dataset` 选策略：`bfd` 保序列边界但超长部分丢弃 token（SFT／对话数据）、`bfd_split` 把溢出部分拆进别的样本（预训练／长文档）、`wrapped` 更快但从中间截断；切片 table 的 offset 陷阱（`trl/data_utils.py:833`）提醒你别在下游自己写 pyarrow 列操作。
- 改模板后跑 identity comparison（README 的用途①）：与模型出厂模板 diff，确认只动了掩码相关行。
