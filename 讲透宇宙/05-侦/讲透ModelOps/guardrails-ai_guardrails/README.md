# guardrails-ai/guardrails 知识单元（2026-11-29，commit 06d0ff2c，0.11.0）

LLM 输出的结构化校验与护栏框架：`Guard` / `AsyncGuard` 门面 → Validator 协议（校验器类＋`@register_validator` 名称注册）→ `ValidatorService`（流式分片、合并、修复）→ `ReAsk` 迭代 → `ValidationOutcome`；结构化输出有四条路（RAIL/XML、JSON Schema、Pydantic、OpenAI 函数调用）；LLM 提供方与提示格式化器把各家 API 抹平；Hub 校验器按 pip 包安装（`guardrails-ai-<name>`）并写进站点的 `guardrails.hub` 命名空间；另有 typer CLI、server 客户端、遥测/追踪与 langchain / llama_index / dspy 等集成。本地克隆 `/usr-data/data2/aiplus/model-ops/repos/guardrails-ai/guardrails`（S 档「护栏」代表仓）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅ 36 页（B 阶段抓取 2026-11-28，上游快照） | `deepwiki/`（`INDEX.md` ＋ `_structure.txt` ＋ `_coverage-check.md` ＋ `wiki_full.md`） |
| understand 图谱 | ✅ 859 节点 / 1687 边 / 15 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 190 文件 | 本地克隆 `.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `NOTES-DIGEST.md`（57 条）；intermediate 已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 17996 字符） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇（7034–9151 不计空格字符，各 6 节） | `explain/explain-NN-*.md`：01 总览·打包与入口 · 02 Validator 协议与核心类型 · 03 ReAsk 动作与 ValidatorService · 04 Guard 门面 · 05 Schema（RAIL/Pydantic）· 06 Runner 与执行引擎 · 07 LLM 提供方与提示格式化器 · 08 History/Outcome 与通用数据类 · 09 utils · 10 Hub 与 CLI · 11 遥测与追踪 · 12 第三方集成与检索类应用 |

扫描范围 190 文件＝`guardrails/` 包内 182 ＋ 仓根配置/文档 8（`.understandignore` 裁掉 `tests/`（257 个）/ `docs/`（73 个）/ `.github/` / `server_ci/` / 锁文件 / 图片）。节点构成：function 552 / class 117 / file 179 / config 7 / document 4；边构成：contains 669 / imports 592 / calls 363 / inherits 46 / depends_on 8 / documents 6 / configures 3；悬空边 0，importMap 推断边 0。15 层覆盖 190/190 文件级节点（CLI 层 29 个最大），tour 16 步覆盖 49 个节点，其余靠层浏览。**图谱覆盖缺口（如实入册）**：①结果类型 `ValidationResult` / `PassResult` / `FailResult` 的基类来自外部包 `guardrails_ai.types`（`guardrails/classes/validation/validation_result.py:5-10`、`guardrails/validator_base.py:24`），仓内无定义，不发 inherits 边；②赋值型符号（`guardrails/constants/__init__.py` 的 Literal 常量、`guardrails/version.py`、`guardrails/utils/constants.py:7` 的 `constants = ConstantsContainer()` 单例、`guardrails/merge.py:6` 的 `DIFFER = diff_match_patch()`）按规范不建节点；③Hub 校验器是 pip 安装的外部包，模板生成的校验器代码（`cli/hub/create_validator.py` 的 `${class_name}` 字符串）也不是节点——想查「某个校验器怎么写」只能去 Hub 包里看；④同名嵌套闭包 `JsonFormatter.wrap_callable.fn` 两个里只建了第一个（[103,119]，`HuggingFacePipelineCallable` 分支），`HuggingFaceModelCallable` 分支的第二个（`guardrails/formatters/json_formatter.py` L129-145，17 行）没有自己的节点（方法节点 [96,151] 覆盖整段；2026-11-29 12:4x 主会话 AST 复核补记）。

验收（2026-11-29 主会话独立复核）：
- **`文件:行` 锚 965 个**（ONBOARDING 221 ＋ explain 744）`anchor_verify.py` 全界内 0 坏；整行抽验约 30 处（iteration.py / stack.py / serializeable.py / outputs.py / validation_result.py / hub_client.py / v1.py / embedding.py / validator_service_base.py / llama_index 两个引擎 / text2sql / stream_runner / validator_package_service）全部吻合。
- **内联锚（`标识符 :行`）与裸 `:行` 锚**：按「锚到前一个锚之间的句段」切上下文核对 367 条 → 28 条可疑 → 整行回源 **3 条真错全是归属错位**，已修：explain-03 把 `run_validators_stream_noop` 的 `:259` 写成裸锚（补成 `sequential_validator_service.py:259`）；explain-06 把 `is_last_chunk`（`:241`）/ `parse`（`:313`）写成 Runner 侧，实际在 `guardrails/run/stream_runner.py`；explain-10 的 `get_validator_id`（`:263`）/ `get_manifest_and_site_packages`（`:78`）/ `rewrite_stub_file`（`:132`）补上 `validator_package_service.py` 归属。其余 25 条是启发式误报（锚指日志行/注释行，标识符在邻句）。
- **LT（layers/tour）文字回源**：finalize 前抽核 22 条事实断言 → 3 真错 2 不精（把 version / telemetry / logger 助手写成顶层命令；把 `ValidationOutcome` 五元组解包写成二元组；把 `guardrails watch` 的消费端写成 `guardrails logger`），对 `layers.json` / `tour.json` 原文精确替换后复解析再 finalize。
- 语义门：`imports_truth.py` MISSING 0；calls 审计真错 0（假阳性三型：装饰器用法 / 别名调用 / 泛型下标）。
- 字节：ONBOARDING 25.2KB；explain 10.5–13.3KB，均在目标带内。

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径，静态核实未运行）
- **RAIL 的 `allOf` 合并疑似没生效**：`guardrails/schema/rail_schema.py:693-707` 纯 `allOf` 分支先把子 schema 的属性并成 `factored_schema`（`:697`），递归时传的却仍是原 `json_schema`（`:700`），`factored_schema` 只被 pop 掉 `allOf` 就丢下。
- **CLI 生成的配置模板用着自己已废弃的导入**：`guardrails/cli/create.py:208-211` 让新项目写 `from guardrails.hub import …`，而 `guardrails/hub/__init__.py:6` / `:79` 已把它声明为 deprecated（PEP 562 `__getattr__` 转发到 pip 包并一次性告警）。
- **`get_llm_ask` 靠字符串认上下文**：`guardrails/llm_providers.py:536-537` 用类名 `== "GuardrailsEngine"` 和函数名 `== "engine_api"` 判断是否走 `ArbitraryCallable`，任一侧改名即静默换分支。
- **Hub token 双份维护**：`guardrails/hub_token/token.py:40` 与 `guardrails/cli/server/hub_client.py:91` 各有一份 `get_jwt_token`，`token.py:10-33` 的过期/无效文案与三个异常类也和 `hub_client.py` 重复；`guardrails/hub_token` 是目录不是模块。
- **安装链的真实位置**：`guardrails hub install` 的落盘逻辑全在 `guardrails/hub/validator_package_service.py`（`get_manifest_and_site_packages` :78 / `rewrite_stub_file` :132 / `register_validator` :150 / `add_to_hub_inits` :216 / `get_validator_id` :263 / `run_post_install` :288），`cli/hub/install.py:13-17` 的注释说明函数改名就是为了防用户绕过 CLI 直接 import。
- **Runner 名存实亡**：`guardrails/run/runner.py:77-80` 的 TODO 写「≥0.6.x 移除本类、改为函数式执行 Guard」，现版本 0.11.0 仍在，执行循环已搬到 `guard.py` / `async_guard.py`（`_execute` / `_exec`）。
- **异步流式其实消费的是同步生成器**：`guardrails/async_guard.py:482-494` `_stream_server_call` 标注 `AsyncIterator`，`:485-486` 的 TODO 自认服务端支持异步流之前只能 `yield` 同步生成器，`:494` 直接 `for fragment in response`。
- **流式累积块双通道**：`guardrails/validator_base.py:320-325` 有 `context_vars` 时写上下文变量，否则写实例字段——两条路径互斥，实例字段在上下文路径下不更新。
- **`extract_validators` 会原地改用户模型**：`guardrails/schema/pydantic_schema.py:189-191` NOTE 自述用 `pop` 取 `json_schema_extra` 是因为类类型无法拷贝。
- **`PipProcessError` 消息缺 `f` 前缀**：`guardrails/cli/hub/utils.py:44-45` 第二段字面量不插值，`{returncode}` 原样输出；同文件 `:14-15` 与 `:19-20` 把 `json_format` / `string_format` 定义了两次。
- **拼写遗留（公开 API，不能改）**：`extract_json_from_ouput`（`guardrails/utils/parsing_utils.py:75`）、`Page.cordinates`（`guardrails/document_store.py:43`）、`get_pages_for_for_indexes`（`document_store.py:213`）、`Guard._configure_hub_telemtry`（`guardrails/guard.py:233` 的方法名）；`guardrails/utils/structured_data_utils.py:33-35` minimum 分支的告警文案仍写 maximum。
- **注释掉的重复语句**：`guardrails/validator_service/sequential_validator_service.py:199` 与 `:198` 同一条 `multi_merge`。
- **常量表**：`guardrails/constants.xml` 顶层常量元素 33 个，`xml_suffix_prompt` / `xml_suffix_prompt_v2` / `xml_suffix_prompt_v2_wo_none` 各出现两次（内容逐字相同）；`guardrails/utils/constants.py:5` / `:10` 两条 TODO 待迁移合并。
- **`split_sentences` 的默认分隔符是哨兵串** `"abcdsentenceseperatordcba"`（`guardrails/utils/tokenization_utils.py:200`）。
- **五个 0 字节 `__init__.py`**：`guardrails/schema` / `hub_telemetry` / `integrations` / `integrations/langchain` / `applications`。
- **faiss 封装三处源码自问**：`guardrails/vectordb/faiss.py:77-78` / `:88-89` / `:102-103` 的 FIXME 怀疑 `search` / `range_search` / `add` 参数用法不对。
- **Text2SQL 示例**：`guardrails/applications/text2sql.py:73-78` 可变默认参（只读不改）；`:195-199` 显式拒绝 async `llm_api`。
- **`pyproject.toml:126` `[tool.pytest.ini_options]` 与 `:135` `[pytest]` 双段并存**，旧节名仍是有效配置源。
- **任务书三处勘误**（工人按 `batches.json` 纠正）：`guardrails/merge.py` 在包根（不在 `guardrails/schema/`）；`guardrails-features-list.md` 在仓根不在 `docs/`，`## 1. CLI` 在 `:7`；`constants.xml` 常量数 33（任务书写 22）。
