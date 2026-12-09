# explain-05 · Schema 子系统：RAIL 解析、Pydantic 抽取与三方合并

覆盖：`guardrails/schema/`×7（`rail_schema.py`、`pydantic_schema.py`、`generator.py`、`parser.py`、`validator.py`、`primitive_schema.py`、`__init__.py`）＋包根 `guardrails/merge.py`。对应图谱层 5（Schema 转换与示例生成）。

## 1. 角色定位

Guard 的四种构造来源里，三种要先变成同一种内部表示才能进执行链：RAIL XML 文件/字符串、Pydantic 模型、裸原始类型。这条转换流水线就是 schema 子系统——产出一律是 `ProcessedSchema`（`guardrails/classes/schema/processed_schema.py:9`，五元组 output_type/validators/validator_map/json_schema/exec_opts）。

分工：`rail_schema.py`（922 行，子系统最大）把 RAIL XML 树逐元素转成 JSON Schema 并顺路抽走校验器（`parse_element`，`guardrails/schema/rail_schema.py:105`）；`pydantic_schema.py` 从 pydantic BaseModel 抽 JSON Schema 与校验器（`pydantic_model_to_schema`，`guardrails/schema/pydantic_schema.py:289`）；`primitive_schema.py` 处理最简单的「一个字符串＋几个校验器」形态（`primitive_to_schema`，`guardrails/schema/primitive_schema.py:11`）。之后两件工具配合运行期：`generator.py` 按 schema 反向生成示例值喂给 few-shot 提示（`generate_example`，`guardrails/schema/generator.py:345`）；`parser.py` 在 reask 时按 JSON path 读写局部值（`get_value_from_path`，`guardrails/schema/parser.py:9`）。`validator.py` 用 jsonschema 库做输出合规检查；`merge.py` 是从 three-merge 项目引入的三方文本合并（文件头 SOURCE 注释 `guardrails/merge.py:1`），供校验服务把 fix 后的局部补丁并回整体输出——**它在包根而非 schema/ 目录**（`guardrails/validator_service/validator_service_base.py:14` 的 import 是 `from guardrails.merge import merge`）。

`schema/__init__.py` 是 0 字节空文件——schema 下的模块全部按全路径引用，不做包级再导出。

## 2. 内部结构

**rail_schema.py 的三段**。入口段：`rail_string_to_schema`（`guardrails/schema/rail_schema.py:338`）与 `rail_file_to_schema`（`:405`）都收束到同一套元素遍历。解析段：`parse_element`（`:105-107`）签名收 `_Element`＋`ProcessedSchema`＋json_path 缺省 `"$"`——`output` 标签的 type 属性决定根类型（`guardrails/schema/rail_schema.py:113-114`，缺省 OBJECT），STRING_TAGS 命中一律归一为 STRING（`:111-112`）；每元素的校验器属性就地抽进 processed_schema（`:118` 起）。构造段：`build_element`（`:809`）按标签分派到 `build_object_element`（`:653`）、`build_string_element`（`:756`）、choice 的两个变体——`build_choice_case_element_from_if`（`:516`）与 `build_choice_case_element_from_discriminator`（`:609`）；object 的 allOf 合并在 `:693-707`，先浅拷贝 properties（`:694`）再带着 json_schema 递归（`:700`）。

**format 解析器**：RAIL 的 `format` 属性（如 `date: %Y-%m-%d; custom-hint`）由 `Format`（`guardrails/schema/rail_schema.py:413-419`）承载三字段（internal_type/internal_format_attr/custom_format），`extract_internal_format`（`:422`）按 `"; "` 与 `": "` 两级切分。反向出口是 `json_schema_to_rail_output`（`:903`），把 JSON Schema 变回 RAIL XML 输出块。

**pydantic_schema.py 的抽取链**：别名先行——`_resolve_alias`（`guardrails/schema/pydantic_schema.py:30`）与 `_collect_aliases`（`:43`）处理 pydantic Field 的 alias 映射；类型判定 `is_base_model_type`（`:76`）与 `get_base_model`（`:84`）；Union 成员抽取 `extract_union_member`（`:134`）；核心是 `extract_validators`（`:167-269`）遍历模型字段，把 pydantic 校验器转成统一 Validator 结构——其中 `:209` 调 `safe_get_validator`（import 在 `:26`，来自 `guardrails/utils/validator_utils.py`）。收尾 `pydantic_to_json_schema`（`:272`）＋`pydantic_model_to_schema`（`:289-304`）装出 ProcessedSchema。`try_get_base_model`（`:122`）是容错版类型探测。

**generator.py 的示例工厂**：`generate_example`（`guardrails/schema/generator.py:345`）顶层入口，`_generate_example`（`:306`）按类型分派——`gen_num`（`:52`）、`gen_string`（`:125`）、`gen_array`（`:150`）、`gen_object`（`:181`）；结构语义由三个求值器支撑：`evaluate_if_block`（`:236`）处理 RAIL 的条件可见、`pick_sub_schema`（`:264`）处理 choice 选支、`evaluate_all_of`（`:277`）处理合并模式。

**parser.py 的路径读写**：`get_value_from_path`（`guardrails/schema/parser.py:9`）按点分路径取值，list 索引由 `fill_list`（`:34`）辅助；`write_value_to_path`（`:42`）对称写回——reask 合并时定位「只重问的那个字段」全靠这两个；`get_all_paths`（`:138`）枚举全部叶子路径（内部递归 `_get_all_paths`，`:73`）。

**validator.py（113 行）**：`SchemaValidationError`（`guardrails/schema/validator.py:10`）带 fields 字典（`__init__` 在 `:13`）；`validate_against_schema`（`:18-38`）遍历 jsonschema 的 iter_errors 收集 json_path→messages（`validate_subschema=True` 时放行「缺必填」错误，`:27-30`），有错即抛；`validate_json_schema`（`:41`）校验 schema 本身合乎 Draft 2020-12 元模式；`validate_payload`（`:61`）与 `schema_validation`（`:92`）是面向调用方的组合入口。

**primitive_schema.py（36 行）**：`primitive_to_schema`（`guardrails/schema/primitive_schema.py:11-16`）收校验器列表＋SimpleTypes 缺省 STRING，硬编 output_type 为 STRING（TODO 自述「等支持其他原始类型再改」，`:19-20`）。它也从外部类型包引协议（`Validator as ValidatorReference, JSONSchema`，`guardrails/schema/primitive_schema.py:3`）——与 `ProcessedSchema`（`guardrails/classes/schema/processed_schema.py:3`）、`ReAsk`（`guardrails/actions/reask.py:5`）同一形态。

**merge.py（298 行）**：常量 `DIFFER = diff_match_patch()`（`guardrails/merge.py:6`）带两参数调优（Diff_Timeout 0.1 `:7`、Diff_EditCost 4 `:8`）；三态常量 PRESERVED/DELETION/ADDITION（`:9-11`）；主体 `merge(source, target, base)`（`:14-16`）——三方逐段对齐合并，任一入参 None 直接返回 None（`:17-18`），主循环按 PRESERVED/DELETION/ADDITION 九种组合搬运文本（`:37` 起 while）。

## 3. 外部连接

- **上游唯一大户是 Guard 四工厂**：`for_rail`/`for_rail_string` 走 `rail_string_to_schema`（RAIL 解析的 import 挂在 `guardrails/guard.py:53`）；`for_pydantic` 走 `pydantic_model_to_schema`；`for_string` 及 Guard 默认构造落到 `primitive_to_schema` 或内联最小 schema（`guardrails/guard.py:136` 的 `{"type": "string"}` 兜底）。
- **runner 侧消费**：`prepare` 步骤用 `generator.generate_example` 产出 few-shot 示例（拼进提示的常量在 `guardrails/constants.xml:189` 的 json_suffix_prompt_examples）；`introspect`/`do_loop` 用 `parser` 的路径读写定位 reask 字段；流式修正用 `merge`（活跃调用 `guardrails/validator_service/sequential_validator_service.py:198`，另有 `guardrails/run/async_stream_runner.py:233`、`:269`）。
- **协议依赖**：jsonschema Draft202012Validator（`guardrails/schema/validator.py:41` 起）；pydantic BaseModel 全家（`guardrails/schema/pydantic_schema.py` 顶部）；lxml `_Element`（rail_schema 遍历的对象）；外部类型包 `guardrails_ai.types`（primitive_schema `:3`）。
- **与 reask 的回路**：`get_reask_subschema`（`guardrails/actions/reask.py:69`）裁出的子树就是「下一轮只需要这段 schema」——本质是 schema 子系统的下游裁剪器；`merge_reask_output`（`guardrails/actions/reask.py:584`）则把新值按路径写回（内部用 parser 的写路径能力）。

## 4. 数据流

RAIL 路径一次：`.rail` 文本 → `rail_string_to_schema`（`guardrails/schema/rail_schema.py:338`）lxml 解析成 XML 树 → 逐元素 `parse_element`（`:105`）：先 `extract_internal_format`（`:422`）拆 format 属性，再把校验器属性抽进 validators/validator_map（经 `guardrails/utils/validator_utils.py:19` 的 parse_rail_arguments）→ `build_element`（`:809`）组装 JSON Schema → ProcessedSchema 出门。

运行期一轮：runner `prepare` → `generate_example`（`generator.py:345`）沿 schema 递归造示例（object 层经 `evaluate_all_of` `:277` 合并约束、choice 层经 `pick_sub_schema` `:264` 选支）→ 示例进提示 → LLM 输出 → 合规检查用 `validate_against_schema`（`schema/validator.py:18`）→ 失败字段定位用 `get_value_from_path`（`parser.py:9`）→ 流式 fix 的合并用 `merge`（`merge.py:14`）：base 是上一轮共识文本，source/target 是两路修改，三方 diff 拼回。

Pydantic 路径一次：`Guard.for_pydantic(Model)` → `_collect_aliases`（`pydantic_schema.py:43`）建别名表 → `extract_validators`（`:167`）逐字段转换（`safe_get_validator` `:209`）→ `pydantic_to_json_schema`（`:272`）→ 与 RAIL 路径汇入同一 ProcessedSchema，此后执行链无差别。

## 5. 设计决策

- **统一中间表示**：三种输入（XML/Pydantic/primitive）三种解析器，出口只有一个 ProcessedSchema——执行链（runner/校验服务/遥测）对来源完全无感。新增第五种来源（如 JSON Schema 直传）只需再写一个适配器。
- **merge 三方算法而非逐字段覆盖**（`guardrails/merge.py:14`）：流式场景里 fix 只改局部，整串覆盖会丢掉同时段的其他修正——三方合并保留两路各自的改动。代价是引入 298 行带 SOURCE 注释的引子代码（`:1`），维护责任外移。
- **format 属性自带 DSL**（`rail_schema.py:422` 的 `"; "`/`": "` 两级切分）：类型、格式串、自定义提示挤在一个属性里——省了 XML 子元素，代价是解析器对分隔符敏感、没有转义机制。
- **`validate_subschema` 放行缺必填**（`schema/validator.py:27-30`）：reask 时子树本来就可以不完整，若按完整 schema 校验会永远失败——校验语义跟着 reask 语义走。
- **示例生成与校验共用同一棵 schema 树**（generator 的分派与 build_element 的分派同构）：schema 是唯一事实源，few-shot 示例不会与真实约束漂移。
- **primitive_to_schema 硬编 STRING**（`primitive_schema.py:19-20` 的 TODO）：int/bool 等原始形态实际由 Guard 默认构造的内联 schema 承担——这个模块只服务「带校验器的字符串」这一种主流场景，未完成的泛化被 TODO 显式记账。

## 6. 新人提示

- 找「RAIL 标签到底支持哪些」：入口在 `guardrails/types/rail.py:5` 的 RailTypes（13 值），rail_schema 里 STRING_TAGS（`rail_schema.py:111`）是归一化白名单，两处对着看。
- 改 object/choice 嵌套解析：`build_object_element` 的 allOf 分支（`rail_schema.py:693-707`）与 `build_choice_case_element_from_discriminator`（`:609`）是复杂度最高的两处，先写单测再动。
- `SchemaValidationError` 的 fields 是 `Dict[str, List[str]]`（json_path → 消息列表，`schema/validator.py:13`）——捕获方按路径聚合展示，别只取第一条。
- 调「生成的示例不对」：从 `generate_example`（`generator.py:345`）往里断点，`evaluate_if_block`（`:236`）的条件求值是常见翻车点（表达式里引用了别的字段路径）。
- `merge.py` 别改——头部 SOURCE 注释（`guardrails/merge.py:1`）指明它来自 three-merge 项目，本地补丁应尽量上游化；调用侧语义见 `guardrails/validator_service/sequential_validator_service.py:198`。
- `schema/__init__.py` 是空的：import 必须写全 `from guardrails.schema.rail_schema import ...`，指望包级快捷名会 ImportError。
- parser 的路径语法是点分＋数字索引（`parser.py:9` 的实现即文档），没有 JSONPath 全集——`$[0].name` 形态之外的通配/过滤器都不支持。
