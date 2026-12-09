# explain-01 · 项目总览、构建打包与包入口

覆盖：根目录 8 文件（`README.md`、`HUB_UPDATE.md`、`Makefile`、`pyproject.toml`、`pyrightconfig.json`、`test_spec.rail`、`guardrails-features-list.md`、`CLAUDE.md`）＋包入口 9 文件（`guardrails/__init__.py`、`version.py`、`logging_utils.py`、`logger.py`、`errors/__init__.py`、`constants/__init__.py`、`constants.xml`、`settings.py`、`classes/rc.py`）。对应图谱层 1（项目总览与构建打包）与层 2（包入口与运行配置）。

## 1. 角色定位

这一组是仓库的「门厅」：根文件回答「这是什么项目、怎么装、怎么构建」；包入口回答「`import guardrails` 时用户拿到什么、全局状态从哪来」。定位句在 `README.md:28`——「帮助构建可靠 AI 应用的 Python 框架」，两大功能：Input/Output Guards 检测、量化、缓解风险（`README.md:29`）；从 LLM 生成结构化数据（`README.md:30`）。风险检测器合集是 Guardrails Hub（`README.md:38`），多个 validator 组合成拦截 LLM 输入输出的 Guard（`README.md:40`）。安装从 `README.md:47` 起步（`pip install guardrails-ai`，`README.md:50`）。

构建元数据全在 `pyproject.toml`：包名与版本 `guardrails-ai` 0.11.0（`pyproject.toml:2-3`）、Apache License 2.0（`pyproject.toml:8`）、Python `>=3.10,<3.14`（`pyproject.toml:15`）、poetry-core 2.4.1 构建后端（`pyproject.toml:105`）、`[tool.poetry] package-mode = true`（`pyproject.toml:109`）、唯一控制台脚本 `guardrails = "guardrails.cli:cli"`（`pyproject.toml:102-103`）。`Makefile` 是开发任务入口：`autoformat`（`Makefile:3`）、pyright 类型检查（`Makefile:8`）、lint（`Makefile:11`）、test（`Makefile:15`）、带覆盖率门槛 80% 的 `test-cov`（`Makefile:23-24`）。

**时代背景（读一切文档的前提）**：2026-07-06 公告（`README.md:23`）——校验器迁往标准 PyPI 包 `pip` 直装、停托管远程推理、硬截止 2026-08-25（`HUB_UPDATE.md:1`，「What happens」一节从 `HUB_UPDATE.md:14` 起）。迁移进度 50/64（`HUB_UPDATE.md:32`）；注册名不变、只换 import 路径到 `guardrails_ai` namespace（`HUB_UPDATE.md:34`）；detect_pii / toxic_language 等曾依赖托管推理的校验器有两条出路（`HUB_UPDATE.md:42`）；对着已停运端点构造校验器会发 DeprecationWarning（`HUB_UPDATE.md:50`）。

## 2. 内部结构

**根文件八件**：`README.md` 233 行（News `README.md:22`、What is `README.md:26`、Installation `README.md:47`、Getting Started `README.md:54` 区、结构化输出例子 `README.md:129-132`、Guardrails Server `README.md:173`、FAQ `README.md:210`、Contributing `README.md:229`）；`HUB_UPDATE.md` 50 行迁移公告全文；`Makefile` 66 行（另见 `dev` `Makefile:32`、`full` `Makefile:36`、`install` `Makefile:39`、`docs-gen` `Makefile:42`、`all` `Makefile:48`、`precommit` `Makefile:50`、`refresh` `Makefile:56`）；`pyproject.toml` 190 行；`pyrightconfig.json` 3 行只开 `reportDeprecated`（`pyrightconfig.json:2`，末行无换行）；`test_spec.rail` 8 行最小 RAIL（`test_spec.rail:1` `<rail version="0.1">`，单个 string 字段 answer）；`guardrails-features-list.md` 308 行功能清单（`guardrails-features-list.md:7` 起 `## 1. CLI` 按模块罗列）；`CLAUDE.md` 41 行是贡献者/agent 协作指南——依赖策略声明「pyproject 保持宽范围、安全钉版在别处」（`CLAUDE.md:3-12`）＋三道门 lint/type/test（`CLAUDE.md:32-38`）。

**包入口九件**：`guardrails/__init__.py` 顶部注释就写明目标是让用户 `from guardrails import Guard, ...`（`guardrails/__init__.py:1`），`guardrails/__init__.py:3-14` 导入并再导出核心名字，`__all__` 16 个（`guardrails/__init__.py:16-33`）——注意 `PromptCallableBase` 的导出挂着 `# FIXME: Why is this being exported?`（`guardrails/__init__.py:19`）。`version.py` 用 importlib.metadata 从已装发行版读版本（`guardrails/version.py:3`）。`logging_utils.py` 的 `configure_logging`（`guardrails/logging_utils.py:5-7`）只是把配置转发给 logger，TODO 自述日志只存内存、缺 sink（`guardrails/logging_utils.py:7`）。`logger.py` 实现 scope 日志：`name = "guardrails-ai"`（`guardrails/logger.py:8`）、`base_scope` / `all_scopes`（`guardrails/logger.py:9-10`）、`ScopeHandler`（`guardrails/logger.py:13`）按 scope 收集 LogRecord。`errors/__init__.py` 两个异常：`ValidationError`（`guardrails/errors/__init__.py:1`，on_fail=EXCEPTION 时抛出）与 `UserFacingException`（`guardrails/errors/__init__.py:11`，包装后在 runner 里解包），`__all__` 在 `guardrails/errors/__init__.py:22`。`constants/__init__.py` 五个字面量：error/fail/pass/not run 四态（`guardrails/constants/__init__.py:3-6`）与 `hub` URI 前缀（`guardrails/constants/__init__.py:7`）。`constants.xml` 是提示词常量库（`<constants>` 容器 `guardrails/constants.xml:1`），30 余个命名标签如 `json_suffix_prompt`（`guardrails/constants.xml:4`）、`high_level_json_reask_prompt`（`guardrails/constants.xml:46`）、`json_suffix_prompt_examples`（`guardrails/constants.xml:189`）；`xml_suffix_prompt` 顶层双定义（`guardrails/constants.xml:8` 与 `guardrails/constants.xml:256`，后值覆盖前值）。

**全局配置两件**：`settings.py` 的 `Settings` 单例（`guardrails/settings.py:7`）——双检锁 `__new__`（`guardrails/settings.py:21-27`）、`rc` 属性惰性读配置（`guardrails/settings.py:36`）、模块级实例 `settings = Settings()`（`guardrails/settings.py:50`），还持有 `use_server` / `disable_tracing` 等全局开关。`classes/rc.py` 的 `RC` 读 `~/.guardrailsrc`：布尔键白名单 `BOOL_CONFIGS`（`guardrails/classes/rc.py:10`）、`exists`（`guardrails/classes/rc.py:21-24`）、`load`（`guardrails/classes/rc.py:26-77`）；末尾仍回填旧键 `no_metrics` 反写 `enable_metrics`（`guardrails/classes/rc.py:72`），注释 `TODO: remove in 0.6.0`（`guardrails/classes/rc.py:71`）——当前版本 0.11.0，TODO 超龄。

## 3. 外部连接

- PyPI：发行名 `guardrails-ai`（`pyproject.toml:2`）；依赖范围宽（lxml `pyproject.toml:18`、openai `pyproject.toml:19`、pydantic `pyproject.toml:21`、typer `pyproject.toml:22`、tiktoken `pyproject.toml:28`、litellm `pyproject.toml:29`、jsonschema `pyproject.toml:35`、pyjwt `pyproject.toml:40`、opentelemetry 三件 `pyproject.toml:41-43`、`guardrails-hub-types` / `guardrails-ai-types` `pyproject.toml:44-45`），extras 十一个（dev `pyproject.toml:51`、api `pyproject.toml:89` 等），另有 `# TODO - drop this!` 的 `pip>=26.1.2`（`pyproject.toml:37-38`）。
- 校验器生态：迁往 `guardrails-ai-<name>` 独立包（`HUB_UPDATE.md:34`），本仓入口 `guardrails/__init__.py:12` 仍再导出旧的 `install`（来自 `guardrails.hub.install`）。
- CLI：控制台入口指向 `guardrails.cli:cli`（`pyproject.toml:103`）；README 快速上手三步用 `pip install guardrails-ai`＋`guardrails configure`（`README.md:62-63`）、装校验器 `pip install guardrails-ai-regex-match`（`README.md:68`）、`from guardrails import Guard, OnFailAction`（`README.md:73`）与 `from guardrails_ai.regex_match import RegexMatch`（`README.md:74`）——最后这行正是新世界的 import 形态。
- 服务器模式：`README.md:173` 起四步（装包 `README.md:177`、`guardrails create` 仍用 `hub://` URI `README.md:179`、`guardrails start` `README.md:180`）；客户端开关 `gr.settings.use_server = True`（`README.md:186`）；README 自称 Flask（`README.md:175`）但服务器实现在另一包 `guardrails-api`，本仓不可证；生产建议 Docker+Gunicorn（`README.md:208`）。
- 工具链：liccheck Paranoid 级许可审计（`pyproject.toml:140` 起，`pyproject.toml:189` 拼写「Modified ELSSTIC」）；ruff select E4/E7/E9/F/E501（`pyproject.toml:119`）；pytest 主表 `testpaths=["tests"]`（`pyproject.toml:126`）＋第二张 `[pytest]` 表（`pyproject.toml:135`）并存。

## 4. 数据流

用户视角的一次「进门」：`pip install guardrails-ai` → import 时 `guardrails/__init__.py:3-14` 拉起 Guard/AsyncGuard/Validator/OnFailAction/ValidationOutcome 等公共 API，同时 `guardrails/__init__.py:11` 实例化 `settings`（`guardrails/settings.py:50`）→ 首次访问 `settings.rc` 时经 `RC.load`（`guardrails/classes/rc.py:26`）解析 `~/.guardrailsrc`（metrics 开关、token 等）→ 运行期 `configure_logging`（`guardrails/logging_utils.py:5`）配置 ScopeHandler 日志。校验失败一路抛 `ValidationError`（`guardrails/errors/__init__.py:1`）、面向用户的包装错误经 `UserFacingException`（`guardrails/errors/__init__.py:11`）传递。提示词常量在别处经 `ConstantsContainer` 从 `guardrails/constants.xml` 装载（文件由 `guardrails/classes/templating/constants_container.py:10` 的 `fill_constants` 读取），模板里 `${gr.xxx}` 占位符由 `guardrails/utils/constants.py:12` 的 `substitute_constants` 替换。版本号供 CLI 检查更新用（`guardrails/version.py:3`）。

构建视角：`make lint/type/test` 三道门（`CLAUDE.md:34-38`）；CI 跑 `make test-cov`（覆盖率 80%，`Makefile:24`）；`make refresh`（`Makefile:56`）重建 venv——CLAUDE.md 明确禁止装进系统 Python（`CLAUDE.md:40-41`）。

## 5. 设计决策

- **兼容与安全分离的依赖策略**（`CLAUDE.md:5-12`）：pyproject 宽范围表达兼容边界、不为 CVE 收窄；安全钉版在别处管理——这解释了为什么大量依赖只给 major 边界。
- **版本号不硬编码**：`guardrails/version.py:3` 从 importlib.metadata 取，避免发版改两处。
- **单例 Settings 用双检锁**（`guardrails/settings.py:21-27`）而非模块级 dict——推断：多线程 CLI/服务器场景下首次访问的初始化需要线程安全。
- **提示词常量放 XML 而非 Python**（`guardrails/constants.xml:1`）：常量要在模板字符串里以 `${gr.xxx}` 引用，XML 让非工程角色也能改文案；代价是要经 `fill_constants` 解析（实体解析关闭，见 `guardrails/classes/templating/constants_container.py:20-21`）。
- **`xml_suffix_prompt` 双定义**（`guardrails/constants.xml:8`、`guardrails/constants.xml:256`）：字典装载时后者覆盖前者——只陈述事实，改文案时务必意识到两处都要看。
- **迁移期入口保持旧名字**：`guardrails/__init__.py:12` 仍导出 `install`，README 三步走已换成 pip 直装（`README.md:62-68`）——新旧两套叙事并存是这个仓的常态，读文档先看日期。

## 6. 新人提示

- 先读 `README.md:23` 与 `HUB_UPDATE.md` 全文再读任何教程——网上旧资料大量基于 `guardrails hub install` 时代。
- `pyproject.toml:37-38` 的 pip 下限带 `# TODO - drop this!`，升级依赖时别顺手保留。
- 两张 pytest 配置表并存（`pyproject.toml:126` 与 `pyproject.toml:135`）——改 pytest 行为时两处都要检查哪个生效。
- `guardrails/__init__.py:19` 的 FIXME 提醒：`PromptCallableBase` 属公共 API 却无明确消费者，扩展它前先想清楚。
- `test_spec.rail`（`test_spec.rail:1-8`）是 tests 与文档共用的最小 RAIL 样本，调试 schema 解析时拿它当输入最快。
- `guardrails-features-list.md` 是人工维护的功能清单（`guardrails-features-list.md:3` 自述 comprehensive），滞后于代码时以源码为准；它放在仓根而非 docs/，别在 docs/ 里找。
- 日志默认只存内存（`guardrails/logging_utils.py:7` TODO），排障要持久日志得自己接 sink。
