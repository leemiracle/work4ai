# explain-02 · Validator 协议与基础类型

覆盖：`guardrails/types/`×9、`guardrails/classes/__init__.py`、`classes/input_type.py`、`classes/output_type.py`、`classes/schema/`×2、`guardrails/validator_base.py`、`guardrails/validators/__init__.py`、`utils/validator_utils.py`、`utils/on_fail.py`、`utils/args.py`、`utils/kwargs.py`、`utils/__init__.py`、`utils/polyfills.py`。对应图谱层 3（基础类型与轻量助手）＋层 6（校验器核心与执行服务）的协议半边。

## 1. 角色定位

这一组定义了整个框架的「契约层」：校验器长什么样（`validator_base.py`）、失败后能做什么（`types/on_fail.py`）、RAIL 标签与 JSON 类型的词汇表（`types/rail.py`、`types/simple.py`）、以及把字符串形式的校验器引用变成实例的装配工具（`utils/validator_utils.py`）。Hub 生态里几百个第三方校验器包，实现的都是这里的 `Validator` 基类；本仓执行链上的每一步都在消费这里定义的类型。

`Validator` 基类在 `guardrails/validator_base.py:92`，文件顶部挂着四行 TODO（`guardrails/validator_base.py:1-4`）提示这套协议仍在演化。失败动作 `OnFailAction`（`guardrails/types/on_fail.py:6`）八个值（`guardrails/types/on_fail.py:24-31`）：REASK / FIX / FILTER / REFRAIN / NOOP / EXCEPTION / FIX_REASK / CUSTOM——docstring 逐个解释语义（`guardrails/types/on_fail.py:11-21`）。

## 2. 内部结构

**Validator 基类**（`guardrails/validator_base.py:92-507`）：
- `__init__`（`guardrails/validator_base.py:102-162`）接收 `on_fail` 参数并立即调 `_set_on_fail_method`（`guardrails/validator_base.py:164-174`）把失败动作绑定成实例方法——所以 `validator.validate` 之外还有 `validator.reask` / `validator.fix` 等动态方法。
- 子类实现面：`validate`（`guardrails/validator_base.py:206-214`）与 `async_validate`（`guardrails/validator_base.py:216-227`）两个入口；流式校验器实现 `validate_stream`（`guardrails/validator_base.py:266-341`），逐片段消费、在流结束时给出结论。
- 托管推理残留：`_inference`（`guardrails/validator_base.py:230-252`）与 `_hub_inference_request`（`guardrails/validator_base.py:352-387`）——即已停运的 Guardrails 托管远程模型调用（背景见 `HUB_UPDATE.md:42`）；`guardrails/validator_base.py:28` 从 `guardrails/remote_inference` 导入开关。
- 提示词渲染：`to_prompt`（`guardrails/validator_base.py:389-412`）把校验要求写进自然语言提示；`to_xml_attrib`（`guardrails/validator_base.py:415-432`）反向渲染成 RAIL XML 属性——上方挂着未解决 TODO（`guardrails/validator_base.py:414`）。
- 小件：`with_metadata`（`guardrails/validator_base.py:497-500`）、`to_runnable`（`guardrails/validator_base.py:502-507`）。
- 文件顶部还有两个分句工具（为 NLP 类校验器服务）：`split_sentence_str`（`guardrails/validator_base.py:39-44`）与 `split_sentence_word_tokenizers_jl`（`guardrails/validator_base.py:47-87`，内部用 postproc_splits，`guardrails/validator_base.py:79`）。

**注册体系**：`register_validator` 装饰器（`guardrails/validator_base.py:527-567`）把「名字→类」写进模块级 `validators_registry`（`guardrails/validator_base.py:511`）；`get_validator_class`（`guardrails/validator_base.py:581-596`）反查；`validator_factory`（`guardrails/validator_base.py:515-524`）与 `try_to_import_from_hub`（`guardrails/validator_base.py:570-577`）是辅助。Hub 校验器经 `guardrails/validators/__init__.py:1-8` 再导出六个名字（`__all__` 在 `guardrails/validators/__init__.py:10-16`）。

**types/ 九文件**：`on_fail.py` 见上，`get` 静态方法容错解析（`guardrails/types/on_fail.py:33-45`）。`rail.py` 的 `RailTypes`（`guardrails/types/rail.py:5`）是 RAIL XML 内建标签枚举，13 个值（`guardrails/types/rail.py:25-37`：STRING/INTEGER/FLOAT/BOOL/DATE/TIME/DATETIME/PERCENTAGE/ENUM/LIST/OBJECT/CHOICE/CASE），`get`（`guardrails/types/rail.py:39-44`）按键取值失败返回 None。`simple.py` 的 `SimpleTypes`（`guardrails/types/simple.py:4`）是 JSON Schema 七型（`guardrails/types/simple.py:7-13`）。`primitives.py` 的 `PrimitiveTypes`（`guardrails/types/primitives.py:4`）取其中四型并给 `is_primitive`（`guardrails/types/primitives.py:11-16`）。`validator.py` 纯类型别名集：`PydanticValidatorTuple`（`guardrails/types/validator.py:4`）、`UseManyValidatorTuple`（`guardrails/types/validator.py:8-12`）、`ValidatorMap`（`guardrails/types/validator.py:15`）等。`validator_registry.py` 是注册表持久化模型：`ValidatorRegistryEntry`（`guardrails/types/validator_registry.py:7`，字段 import_path/exports/installed_at/package_name `:8-11`）与 `ValidatorRegistry`（`guardrails/types/validator_registry.py:14`）。`pydantic.py` 三个模型联合类型（`guardrails/types/pydantic.py:6-12`）。`inputs.py` 只有一行 `MessageHistory`（`guardrails/types/inputs.py:6`）。`types/__init__.py` 33 行再导出 13 名（`guardrails/types/__init__.py:1-10` 起头）。

**classes 侧轻件**：`classes/__init__.py` 再导出 RC/ErrorSpan/InputType/OT/ValidationResult/PassResult/FailResult/ValidationOutcome（`guardrails/classes/__init__.py:1-21`）。`classes/input_type.py` 的 `InputType = TypeVar("InputType", str, BaseMessage)`（`guardrails/classes/input_type.py:5`）——**注意它 import 了 langchain_core 的 BaseMessage**（`guardrails/classes/input_type.py:3`），核心类型层对 LangChain 有硬依赖。`classes/output_type.py` 的 `OT = TypeVar("OT", str, List, Dict)`（`guardrails/classes/output_type.py:6`）与历史遗留 `OutputTypes`（`guardrails/classes/output_type.py:11`，两处 TODO 自述该搬到 types，`guardrails/classes/output_type.py:1`、`:9-10`）。`classes/schema/processed_schema.py` 的 `ProcessedSchema` dataclass（`guardrails/classes/schema/processed_schema.py:9-19`）装五元组 output_type/validators/validator_map/json_schema/exec_opts——RAIL 与 Pydantic 两条构造路径的共同产物；它的 `Validator` 类型来自**外部包** `guardrails_ai.types`（`guardrails/classes/schema/processed_schema.py:3`），是 Hub 迁移后的新依赖形态。

**轻量助手**：`utils/on_fail.py` 的 `ON_FAIL_TYPES` Literal 八值（`guardrails/utils/on_fail.py:3-5`）＋ `on_fail` 构造器（`guardrails/utils/on_fail.py:8-11`）；`utils/args.py:4` 与 `utils/kwargs.py:4` 两个一行函数；`utils/polyfills.py:1` 的 `anext`——这三件（args/kwargs/on_fail）仓内零调用方，仅 `guardrails/utils/__init__.py:1-5` 再导出，属公共 API 表面。

## 3. 外部连接

- **上游消费者**：`guardrails/guard.py` 的 `use` 按名取校验器；`guardrails/run/runner.py` 与 `guardrails/validator_service/` 调 `validate`/`async_validate`；`guardrails/schema/rail_schema.py` 用 `RailTypes` 识别 XML 标签、用 `to_xml_attrib` 反向序列化。
- **装配工具** `utils/validator_utils.py`（195 行）：`parse_rail_arguments`（`guardrails/utils/validator_utils.py:19-44`）解析 RAIL 属性串——FIXME 自述「incredibly insecure!」因为用了 `literal_eval`（`guardrails/utils/validator_utils.py:32-38`）；`parse_rail_validator`（`:47-79`）；`get_validator`（`:111-162`）从 registry 或动态导入取类并实例化；`verify_metadata_requirements`（`:174-184`）；`parse_validator_reference`（`:187-195`）。
- **生态边界**：`register_validator` 的注册名是 `guardrails/<name>` 形态（`HUB_UPDATE.md:34` 说明注册名跨迁移不变）；`ValidatorRegistryEntry`（`guardrails/types/validator_registry.py:7`）的 import_path/package_name 字段对应 Hub 安装器写入 `.guardrails/hub_registry.json` 的条目（消费方见 `guardrails/hub/registry.py`）。
- **类型依赖三方**：pydantic（`guardrails/types/validator_registry.py:1` 起）、langchain_core（`guardrails/classes/input_type.py:3`）、外部类型包 `guardrails_ai.types`（`guardrails/classes/schema/processed_schema.py:3`）。

## 4. 数据流

一次校验器装配：`Guard().use(RegexMatch(...))` 传入实例（`UseValidatorSpec`，`guardrails/types/validator.py:7`）或 RAIL 里 `format="guardrails/regex-match"` 字符串 → `get_validator`（`guardrails/utils/validator_utils.py:111`）查 `validators_registry`（`guardrails/validator_base.py:511`）→ 未命中则走 hub shim 动态导入 → `Validator.__init__`（`guardrails/validator_base.py:102`）绑定 on_fail → `_set_on_fail_method`（`guardrails/validator_base.py:164`）生成失败方法 → 实例进 `ProcessedSchema.validator_map`（`guardrails/classes/schema/processed_schema.py:17`）。

一次校验执行：runner 调 `validate(value, metadata)`（`guardrails/validator_base.py:206`）→ 子类返回 `PassResult`/`FailResult`（再导出于 `guardrails/validators/__init__.py:2-7`）→ 失败时校验服务查 `OnFailAction`（`guardrails/types/on_fail.py:24-31`）分派八种处置。RAIL 解析侧：`rail_string_to_schema` 遇到标签先查 `RailTypes.get`（`guardrails/types/rail.py:39`），校验器属性经 `parse_rail_arguments`（`guardrails/utils/validator_utils.py:19`）转成 kwargs。

## 5. 设计决策

- **失败动作绑定成方法**（`guardrails/validator_base.py:164-174`）而非 switch 分派——推断：让 `perform_correction` 只需调用统一方法名，新增动作不改服务层。
- **validate 与 async_validate 双轨**（`guardrails/validator_base.py:206`、`:216`）而非默认 async——推断：同步路径是主流（CLI、简单集成），避免强制事件循环；代价是同步服务遇到纯 async 校验器要抛错（见 `guardrails/validator_service/sequential_validator_service.py:41`）。
- **`to_xml_attrib` 与 `to_prompt` 成对**（`guardrails/validator_base.py:389`、`:415`）：同一校验器既能进 RAIL XML 也能进自然语言提示——双表示是该框架「RAIL 与 prompt 同源」哲学的落点。
- **类型别名集中在 types/**（`guardrails/types/validator.py` 全是 Union/Tuple 别名）：给校验器规格三种书写形态（实例/元组/字符串）提供统一的静态类型表达。
- **`ProcessedSchema` 从外部包导 Validator 类型**（`guardrails/classes/schema/processed_schema.py:3`）：Hub 迁移后校验器协议的「真身」逐步挪向独立类型包 `guardrails-ai-types`（依赖声明在 `pyproject.toml:45`），本仓 `validator_base.py` 是运行时实现——类型与实现分离的过渡态。
- **literal_eval 解析 RAIL 参数**（`guardrails/utils/validator_utils.py:32-38`）：作者自知不安全仍用——RAIL 文件被视为可信输入；若接受用户提供的 RAIL 需自行评估。

## 6. 新人提示

- 写新校验器：继承 `Validator`（`guardrails/validator_base.py:92`）、加 `@register_validator(name=..., data_type="string")`、实现 `validate`；流式场景再实现 `validate_stream`（`guardrails/validator_base.py:266`）。
- `OnFailAction.get`（`guardrails/types/on_fail.py:33`）吞一切异常返回 default——排查「on_fail 没生效」先看传入字符串拼写。
- `RailTypes` 与 `SimpleTypes` 是两套词汇（RAIL 标签 vs JSON Schema 类型），`PrimitiveTypes`（`guardrails/types/primitives.py:4`）只覆盖后者四型，别混用。
- `classes/output_type.py` 的 TODO（`:1`、`:9-10`）说明 OT/OutputTypes 位置是历史包袱，新代码应从 `guardrails/types/` 引类型。
- `utils/args.py`、`utils/kwargs.py`、`utils/on_fail.py` 无仓内消费者——它们是给用户写 RAIL/配置时用的便利函数，改动它们不影响执行链。
- 读 `validator_base.py` 时跳过 `_inference`/`_hub_inference_request`（`guardrails/validator_base.py:230`、`:352`）不影响理解主链——那是已停运的托管推理路径。
