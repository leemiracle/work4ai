# explain-07 · LLM 提供方适配、提示对象与输出格式器

覆盖：`guardrails/llm_providers.py`、`guardrails/formatters/`×3（`base_formatter.py`、`json_formatter.py`、`__init__.py`）、`guardrails/prompt/`×5（`base_prompt.py`、`prompt.py`、`instructions.py`、`messages.py`、`__init__.py`）。对应图谱层 4（LLM 适配与提示构建）。

## 1. 角色定位

执行链问 LLM 的那一行 `api_fn(messages=...)`（`guardrails/run/runner.py:430`）背后有整整一层适配：llm_providers.py 是「万物皆可调用」的翻译器——不管用户传的是 litellm 的 completion、Manifest 客户端、HuggingFace 模型/管线还是任意函数，统一包成返回 `LLMResponse` 的 callable。prompt/ 是提示的三个一等对象（Prompt/Instructions/Messages），把 schema 渲染、变量替换、常量注入收进对象方法。formatters/ 是输出格式器——目前唯一的实战成员 JsonFormatter 用 jsonformer 库把 JSON Schema 喂进 HuggingFace 模型的解码约束。

三者的关系：prompt 造消息 → llm_providers 发消息 → formatters 在特定引擎上改变生成方式本身。共同点是对上层（Runner）暴露统一形状：`PromptCallableBase`（真身在 `guardrails/classes/llm/prompt_callable.py:14`，本文件 import 于 `guardrails/llm_providers.py:20-24`）。

## 2. 内部结构

**llm_providers.py（913 行）两半结构**：`### Synchronous wrappers`（`guardrails/llm_providers.py:35-37`）与 `### Async wrappers`（`:602-604`）各一套。开头的三个纯函数是提示整形：`nonchat_prompt`（`:40-44`，instructions 前置拼接）、`chat_prompt`（`:47`）、`litellm_messages`（`:69`）。

同步五 Callable：`ManifestCallable`（`guardrails/llm_providers.py:88`，Manifest 客户端）、`LiteLLMCallable`（`:145`，litellm completion——README 主推路径）、`HuggingFaceModelCallable`（`:259`，绑定 `GenerationMixin.generate`，`:260` 起 `_invoke_llm`）、`HuggingFacePipelineCallable`（`:364`，text-generation 管线）、`ArbitraryCallable`（`:434`，兜底：任意函数，`__init__` 在 `:435`、`_invoke_llm` 在 `:450`）。

**分派器 `get_llm_ask`**（`guardrails/llm_providers.py:505-599`）按序探测：①温度缺省——非 gpt-5 模型补 `temperature=0` 并发 DeprecationWarning，宣告 v0.8.x 起移除（`:510-521`）；②litellm 命中条件 `llm_api == completion` 或「无 api 但有 model 参数」（`:523-527`）；③GuardrailsEngine 特判——`__self__.__class__.__name__ == "GuardrailsEngine"` 且 `__name__ == "engine_api"` 的绑定方法走 ArbitraryCallable（`:531-539`）；④Manifest（`:541-547`）；⑤transformers 模型（`:549-582`）——注意 v4/v5 兼容的三段防御性 import（TF/Flax 变体在 v5 已删，`:555-570`），只收 `GenerationMixin.generate`（`:574-579`），其余抛「Only text generation models are supported」（`:580`）；⑥transformers Pipeline（`:584-595`，task 必须是 text-generation）；⑦最终兜底「Let the user pass in an arbitrary callable」（`:597-599`）。

**异步四件**：`AsyncPromptCallableBase`（`guardrails/llm_providers.py:607`）继承同步基类、`invoke_llm`（`:608`）与 `__call__`（`:615`）改 async；`AsyncLiteLLMCallable`（`:633`）、`AsyncManifestCallable`（`:746`）、`AsyncArbitraryCallable`（`:814`，`__init__` `:815`、`invoke_llm` `:830`）。`get_async_llm_ask`（`:879`）是异步版分派器；`model_is_supported_server_side`（`:902`）判断模型能否托管在服务器侧。

**prompt/ 五件**：`BasePrompt`（`guardrails/prompt/base_prompt.py:14`）是核心——`__init__`（`:17`）收 source 与 output_schema/xml_output_schema 两份渲染；`variable_names`（`:52`）与 `get_prompt_variables`（`:74`）提取 `{{var}}` 占位符；`format`（`:77`）填参；`substitute_constants`（`:59`）把 `${gr.xxx}` 换成 constants.xml 里的常量；`format_instructions`（`:56`）与 `get_format_instructions_idx`（`:85`）处理格式说明段；`make_vars_optional`（`:80`）在 reask 时放宽必填；`escape`（`:117`）与 `_to_request`（`:123`）面向请求序列化。子类两件极薄：`Prompt`（`guardrails/prompt/prompt.py:10`）只覆盖 `format`（`:19`）与相等判定；`Instructions`（`guardrails/prompt/instructions.py:10`，`format` `:28`）同样。`Messages`（`guardrails/prompt/messages.py:13`）是多轮消息容器：`__iter__`/`__next__`（`:46`、`:50`）让它可迭代，`format`（`:58`）批量填参，`substitute_constants`（`:80`）批量换常量。`prompt/__init__.py` 再导出三名（`guardrails/prompt/__init__.py:1-9`）。

**formatters/ 三件**：`BaseFormatter`（`guardrails/formatters/base_formatter.py:10`）抽象基类定两方法 `wrap_callable`（`:19`）与 `wrap_async_callable`（`:22`）；`PassthroughFormatter`（`:27`）原样放行（`:28`、`:31`）。`get_formatter`（`guardrails/formatters/__init__.py:9-18`）按名取件：`"jsonformer"` 返回 JsonFormatter（`:12-15`，未装 transformers 时直接抛 ValueError `:13-14`）、`"none"` 返回 Passthrough（`:16-17`）、其余名字抛 Unrecognized（`:18`）；JsonFormatter 的 import 本身裹在 try/except 里降级为 None（`:3-6`）——可选依赖的惰性形态。`json_formatter.py` 三件套：`_deref_schema_path`（`guardrails/formatters/json_formatter.py:12`）解 `$ref` 引用、`_jsonschema_to_jsonformer`（`:28`）把 JSON Schema 转 jsonformer 树、`JsonFormatter`（`:89`）的 `wrap_callable`（`:96`）与 `wrap_async_callable`（`:153`）把被包的 callable 替换成受约束生成。

## 3. 外部连接

- **上游**：`Guard._execute` 把 llm_api 交给 Runner 前，`guardrails/guard.py:624` 调 `get_llm_ask(llm_api, *args, **kwargs)` 完成包装；`AsyncGuard` 走 `get_async_llm_ask`（`guardrails/llm_providers.py:879`）。
- **下游消费**：Runner.call 拿包装后的 api 调用（`guardrails/run/runner.py:418-432`）；`supports_base_model` 探测（`:421`）对应 `PromptCallableBase` 子类的可选能力。
- **schema 侧输入**：BasePrompt 的两份 schema 渲染来自 Runner 构造期（`guardrails/run/runner.py:106-111` 的 prompt_content_for_schema 与 json_schema_to_rail_output）；常量池来自 `guardrails/constants.xml`，经 `ConstantsContainer`（`guardrails/classes/templating/constants_container.py:5`）装载。
- **可选依赖网**：litellm（`guardrails/llm_providers.py:524`）、manifest（`:542`）、transformers（`:550`、`:585`）全部 try-import 探测——装了哪个适配哪个，全没装只剩 ArbitraryCallable 一条路。
- **遥测**：`trace_llm_call`/`trace_operation`（import `:31`）给每次调用打 OTel span。
- **formatter 的消费端**：`get_formatter` 在 GuardExecutionOptions 场景下按名字取用，产物包住 callable 后仍走 Runner 正常链路。

## 4. 数据流

一次包装：`Guard(..., llm_api=..., model=...)` → `get_llm_ask`（`guardrails/llm_providers.py:505`）逐级 isinstance/等值探测 → 命中即返回对应 Callable 实例（如 `LiteLLMCallable(*args, **kwargs)` `:527`）→ Runner 持有它作为 `self.api`。

一次调用：Runner.call → `api_fn(messages=messages_source(messages))`（`guardrails/run/runner.py:430`）→ callable 内部 `_invoke_llm` 真正打 SDK → 统一返回 `LLMResponse` → Runner.parse 接手。提示在到达前的旅程：原始字符串/Prompt 对象在 Runner 构造期已 deepcopy 并注入双 schema（`guardrails/run/runner.py:113-124`）→ `prepare` 阶段 `Messages.format`（`guardrails/prompt/messages.py:58`）填变量 → `substitute_constants`（`:80`）换常量 → `litellm_messages`（`guardrails/llm_providers.py:69`）规整为 SDK 形状。

jsonformer 路径：`get_formatter("jsonformer")`（`guardrails/formatters/__init__.py:12`）→ `wrap_callable`（`guardrails/formatters/json_formatter.py:96`）先 `_deref_schema_path`（`:12`）拍平 $ref、`_jsonschema_to_jsonformer`（`:28`）转树 → 模型生成被 schema 约束 → 产出的字符串天然接近合法 JSON。

## 5. 设计决策

- **探测式分派而非注册表**（`get_llm_ask` 的七连 if/try，`:505-599` 共 95 行）：新增后端只需加一段探测，不必改任何现有类——代价是顺序敏感（ArbitraryCallable 永远兜底，放错位置会吞掉特判）与可读性。
- **可选依赖 try-import 成网**（litellm/manifest/transformers 三处）：核心包只依赖 openai/litellm 等少数（`pyproject.toml:19` 起），HuggingFace 生态按需安装——ImportError 静默通过（`:528-529` 等）意味着「装了但不匹配」与「没装」在分派器眼里等价。
- **temperature=0 的弃用预告**（`:516-520`）：显式声明未来行为变化并给出版本号 v0.8.x——比静默改默认值诚实，但 0.11.0 已过该版本仍未删（迁移期债务）。
- **transformers v4/v5 兼容用三层 try-import**（`:555-570`）：上游删了 TF/Flax 基类，这里防御性探测保持双向兼容——依赖宽范围策略（`CLAUDE.md:3-12`）的下游代价。
- **Prompt 对象持有双 schema**（`guardrails/prompt/base_prompt.py:17`）：字符串版给普通模型读、XML 版给 RAIL 语义——同一消息按引擎能力取用，避免运行期反复重渲染。
- **formatter 可选到 import 层**（`guardrails/formatters/__init__.py:3-6`）：JsonFormatter 缺依赖时符号为 None、取用时才报错——把「装没装」的判定推迟到最晚时点。
- **ArbitraryCallable 兜底语义**（`:597-599` 注释自述）：任何 callable 都能用——框架对 LLM 后端零绑架，代价是返回类型不合规时错误要到 parse 阶段才暴露。

## 6. 新人提示

- 「我的 llm_api 被包成了什么」：在 `get_llm_ask`（`guardrails/llm_providers.py:505`）各 return 前打断点或看返回类名；绑定方法（如 `client.chat.completions.create`）会落到 ArbitraryCallable。
- 想要确定性输出：现在显式传 `temperature=0`，别依赖缺省——`:516` 的 DeprecationWarning 说默认值路线要变。
- 提示里 `${gr.xxx}` 不生效：查常量名是否真在 `guardrails/constants.xml`（32 个命名常量），替换发生在 `BasePrompt.substitute_constants`（`guardrails/prompt/base_prompt.py:59`）与 `Messages.substitute_constants`（`guardrails/prompt/messages.py:80`）两处。
- HuggingFace 模型报「Only text generation models are supported」：这是 `:580` 的显式边界——非 `GenerationMixin.generate`（`:577`）形态不支持，换 pipeline 或换 callable。
- jsonformer 报 ValueError（`guardrails/formatters/__init__.py:14`）：先 `pip install transformers`；schema 太复杂时看 `_deref_schema_path`（`guardrails/formatters/json_formatter.py:12`）是否处理了你的 $ref 形态。
- `Messages` 是迭代器（`__iter__`/`__next__`，`messages.py:46/:50`）——遍历一次后即耗尽，排障时想看两次内容先 `list()` 固化。
- 写自定义 api 包装：实现 `_invoke_llm` 返回 `LLMResponse`（参照 `guardrails/llm_providers.py:450` 的 ArbitraryCallable 版），不要直接继承 PromptCallableBase 重写 `__call__`——异常包装与失败后缀逻辑（`guardrails/classes/llm/prompt_callable.py:4` 的 CALLABLE_FAILURE_SUFFIX）在基类里。
