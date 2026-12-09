# explain-10 · Hub 安装体系与 CLI 命令面

覆盖：`guardrails/hub/`×4（`__init__.py`、`install.py`、`registry.py`、`validator_package_service.py`）＋`guardrails/hub_token/token.py`＋`guardrails/cli/`×10＋`cli/db/`×4＋`cli/hub/`×12＋`cli/server/`×3。对应图谱层 9-11（Hub 生态、CLI 与服务器客户端）。

## 1. 角色定位

Hub 体系是迁移公告（`README.md:23`）的落地现场：旧世界 `guardrails hub install hub://guardrails/regex_match` 在这里完整保留但已挂弃用警告（`guardrails/cli/hub/deprecation.py:27`），新世界是 `pip install guardrails-ai-regex-match`＋`guardrails.hub` 动态 shim。运行时侧：`hub/__init__.py` 的模块级 `__getattr__` 让 `from guardrails.hub import RegexMatch` 在新包结构下继续工作；`validator_package_service.py`（431 行）是安装/注册的机械师——manifest 探测、site-packages 定位、stub 文件改写。CLI 侧：`guardrails` 命令（typer 应用，`guardrails/cli/guardrails.py:3`）挂 configure/start/validate/create/watch/version 六个直属命令＋hub/db 两个子应用（装配在 `guardrails/cli/__init__.py:11-15`）。`hub_token/token.py` 与 `cli/server/hub_client.py` 负责与 guardrailsai.com 的认证对话。

## 2. 内部结构

**hub/__init__.py（117 行，迁移核心）**：四层解析——`_build_export_map`（`guardrails/hub/__init__.py:25`）从注册表建「校验器名→import 路径」映射；`_get_export_map`（`:40`）带缓存；`_resolve_from_namespace`（`:48`）从已装 `guardrails_ai` namespace 解析；`_warn_namespace_shim_once`（`:73`）只警告一次的 DeprecationWarning。总闸 `__getattr__`（`:88-111`）：注册表命中则 importlib 动态导入并缓存进 globals（`:93-96`）；失败消息直接教用户装包——"Try installing it: pip install guardrails-ai-<validator>"（`:98-102`）；未命中回退 namespace shim（`:104-109`）。`__dir__`（`:114`）把导出表并进补全。

**hub/install.py（226 行）**：`install`（`guardrails/hub/install.py:37-63`，docstring 三个 doctest 示例演示 hub:// URI 与版本约束）收 package_uri/install_local_models/quiet/upgrade；`LocalModelFlagNotSet`（`:18`）与 `default_local_models_confirm`（`:30`）、`do_nothing_context`（`:23`）处理本地模型下载的交互确认；`install_multiple`（`:194`）批量版。流程从 `RC.exists()`（`:69`）与 `ValidatorPackageService.get_validator_id` 起步。

**hub/validator_package_service.py（431 行）**：静态方法集合类 `ValidatorPackageService`（`:60`）——五个自定义异常（`:40-56`，从 FailedPackageInspection 到 InvalidHubInstallURL）；`detect_installer`（`:62`）识别 pip/uv；manifest 探测 `get_manifest_and_site_packages`（`:78`）与 `get_validator_from_manifest`（`:109`）；`reload_module`（`:88`）用 `ValidatorModuleType`（`:36`）热重载；注册双写 `register_validator`（`:150`）与 `unregister_validator`（`:191`）；**stub 改写** `rewrite_stub_file`（`:132`）与 `add_to_hub_inits`（`:216`）——安装后改写 guardrails.hub 的桩文件让 import 生效；URI 解析 `get_validator_id`（`:263`）与 `get_normalized_package_name`（`:339`）、`get_import_path_from_validator_id`（`:353`）；`run_post_install`（`:288`）执行包的 post-install 钩子；总装 `install_hub_module`（`:361`）。

**hub/registry.py（23 行）**：`get_registry_path`（`guardrails/hub/registry.py:9`）定位 `.guardrails/hub_registry.json`，`get_registry`（`:14`）读写 `ValidatorRegistry`（类型定义 `guardrails/types/validator_registry.py:14`）。

**hub_token/token.py（51 行）**：三个文案常量（`FIND_NEW_TOKEN` `guardrails/hub_token/token.py:8`、过期/无效消息 `:10-15`）；异常四件（`:18-30`）；`get_jwt_token`（`:40-51`）——jwt.decode 只验 exp 不验签名（`:46`），过期抛 ExpiredTokenError、格式坏抛 InvalidTokenError。

**cli 骨架**：`cli/__init__.py`（19 行）装配——import 六命令模块（`guardrails/cli/__init__.py:1-8`）、`add_typer(hub_command, name="hub")`（`:11-13`）、`add_typer(db_command, name="db")`（`:15`）。`cli/hub/__init__.py`（6 行）注册五子命令（`guardrails/cli/hub/__init__.py:1-5`）＋`hub_command`（来自 3 行的 `cli/hub/hub.py`）。`cli/logger.py`（17 行）CLI 专属日志配置；`cli/telemetry.py` 的 `trace_if_enabled`（`guardrails/cli/telemetry.py:7`）给命令包 OTel span。

**cli 直属命令**：`configure`（`guardrails/cli/configure.py:57-75`）三选项（metrics/token/remote_inferencing）交互式写 `~/.guardrailsrc`，`save_configuration_file`（`:22`）与 `_get_default_token`（`:49`）辅助。`start`（`guardrails/cli/start.py:23`）——先查 `api_is_installed`（`:13`），未装自动 pip 安装（`:49-51`），然后委派给 guardrails-api 包的 `start_api`（import `:53`）。`validate`（`guardrails/cli/validate.py:20`）离线校验一条输出（`validate_llm_output` `:11`）。`create_command`（`guardrails/cli/create.py:20`）生成 Guard 配置文件——`generate_config_file`（`:200`）产出的模板**用弃用的 `from guardrails.hub import ...` 导入**（`:208-211`）；`split_and_install_validators`（`:152`）顺路装包；`check_filename`（`:134`）防路径逃逸。`watch_command`（`guardrails/cli/watch.py:17`）tail 历史日志（`_wait_for_logfile` `:54`、rich 渲染 `_print_fancy` `:66`）。`version`（`guardrails/cli/version.py`）的 `get_guardrails_version`（`:11`）与升级警告（`:15`）。

**cli/hub 子应用**：`install_cli`（`guardrails/cli/hub/install.py:20`）包装 hub.install；`uninstall`（`guardrails/cli/hub/uninstall.py:58`）三步 `remove_line`（`:21`）→`remove_from_hub_inits`（`:31`）→`uninstall_hub_module`（`:48`）；`list`（`guardrails/cli/hub/list.py:9`）；`submit`（`guardrails/cli/hub/submit.py:16`）投稿新校验器；`create_validator`（`guardrails/cli/hub/create_validator.py:152`）从模板生成校验器骨架（模板内含 `${class_name}` 类壳 `:35` 与成对测试 `:132-139`），`get_template`（`guardrails/cli/hub/template.py:7`）配合 `template_config.py.template`。弃用警告：`pip_name_for_uri`（`guardrails/cli/hub/deprecation.py:15`）把 hub:// URI 译成 pip 名，`warn_hub_cli_deprecated`（`:27`）提示改用 pip。

**cli/hub/utils.py（239 行，pip 机械）**：`json_format`/`string_format` 定义了两遍——带 Literal 的（`guardrails/cli/hub/utils.py:14-15`）与无类型的（`:19-20`）；`PipProcessError`（`:23`）；`pip_process_with_custom_exception`（`:52`）核心封装；`installer_process`（`:104`）与 `pip_process`（`:178`）；`:44-45` 有 f-string 缺 f 前缀的 bug（占位符原样输出）。

**cli/db×4 与 cli/server×3**：`upgrade_db`（`guardrails/cli/db/upgrade.py:9`）与 `downgrade_db`（`guardrails/cli/db/downgrade.py:9`）包 Alembic 式迁移，`db.py` 3 行壳。`module_manifest.py` 的六个 Serializeable 模型（`Contributor` `guardrails/cli/server/module_manifest.py:13`、`Repository` `:19`、`ModuleTags` `:25`、`ModelAuth` `:33`、`ModuleManifest` `:40`，`from_dict` `:58`）描述 Hub 上的包元数据。`hub_client.py`（207 行）是 guardrailsai.com 的 HTTP 客户端：异常四件（`:35-47`）；`fetch`（`:52`）带头部 `x-guardrails-version`（`:56-60`）；`fetch_module_manifest`（`:80`）、`fetch_module`（`:105`）、`fetch_template`（`:112`）、`get_guard_template`（`:124`）、`get_validator_manifest`（`:143`）、`get_auth`（`:165`）、`post_validator_submit`（`:182`）；**`:91` 还有一个同名 `get_jwt_token`——与 `guardrails/hub_token/token.py:40` 的实现重复**（两份几乎相同的函数）。

## 3. 外部连接

- **运行时链**：`guardrails/__init__.py:12` 再导出 `install`（来自 `guardrails.hub.install`）——README 快速上手第一步 `guardrails configure`（`README.md:62`）写的 token 就存在这里读的 rc 里。
- **注册表双消费**：`hub/__init__.py` 的 export_map 与 `validator_base` 的 `validators_registry`（`guardrails/validator_base.py:511`）是两张不同的表——前者管 import 路由，后者管名字→类；`get_validator`（`guardrails/utils/validator_utils.py:111`）未命中后者时会走 hub shim 动态导入。
- **服务器生态**：`guardrails start` 委派 guardrails-api（`guardrails/cli/start.py:53`）；db 迁移服务 SQLite 追踪库（`guardrails/call_tracing/sqlite_trace_handler.py:63` 的 CREATE_COMMAND 建表）。
- **Hub 网站**：hub_client 全部指向 guardrailsai.com 域；token 获取指引 `https://guardrailsai.com/hub/keys`（`guardrails/hub_token/token.py:8`）。
- **安装器生态**：`detect_installer`（`guardrails/hub/validator_package_service.py:62`）适配 pip/uv 两世界；`installer_process`（`guardrails/cli/hub/utils.py:104`）跑子进程。

## 4. 数据流

旧式安装一次：`guardrails hub install hub://guardrails/regex_match` → `warn_hub_cli_deprecated`（`guardrails/cli/hub/deprecation.py:27`）打警告＋给出 pip 等价命令（`pip_name_for_uri` `:15` 翻译）→ 仍继续 `install`（`guardrails/hub/install.py:37`）→ `get_validator_id`（`guardrails/hub/validator_package_service.py:263`）解析 URI → pip/uv 装包（`pip_process_with_custom_exception`，`guardrails/cli/hub/utils.py:52`）→ `get_manifest_and_site_packages`（`validator_package_service.py:78`）探测新装模块 → `register_validator`（`:150`）写 `.guardrails/hub_registry.json`（路径 `guardrails/hub/registry.py:9`）→ `validator_package_service.py` 的 `rewrite_stub_file`（`:132`）＋`add_to_hub_inits`（`:216`）让 `from guardrails.hub import RegexMatch` 立即可用 → `run_post_install`（`:288`）下载模型等收尾。

运行时 import 一次：`from guardrails.hub import RegexMatch` → `__getattr__`（`guardrails/hub/__init__.py:88`）查 export_map → 命中 `guardrails_ai.regex_match` → importlib 导入并缓存 globals（`:93-95`）→ 返回类。用户没装包时 ImportError 文案直接给 pip 命令（`:98-102`）。

新世界等价路径：`pip install guardrails-ai-regex-match`（`README.md:68`）→ `from guardrails_ai.regex_match import RegexMatch`（`README.md:74`）——不经过本仓任何代码，shim 只是兼容层。

## 5. 设计决策

- **模块级 `__getattr__` 兼容层**（`guardrails/hub/__init__.py:88`）：PEP 562 的教科书用法——旧 import 路径零成本续命，代价是 IDE 静态分析看不见这些符号（`__dir__` `:114` 只是部分缓解）。
- **注册表落盘而非内存**（`hub_registry.json`）：跨会话/跨进程的安装状态必须持久；uninstall 逆序三步清理（`guardrails/cli/hub/uninstall.py:21-48`）说明注册痕迹是多处的（json＋stub＋inits）。
- **jwt 只验过期不验签名**（`guardrails/hub_token/token.py:46`）：token 是身份凭据而非安全边界——服务端才做真实验证，客户端验签无意义；省掉公钥管理。
- **CLI 弃用不删除**（`warn_hub_cli_deprecated`）：硬截止 2026-08-25 已过（`HUB_UPDATE.md:1`）但命令仍在——推断：企业用户脚本兼容的宽容期未结束。
- **create 生成的模板用旧导入**（`guardrails/cli/create.py:208-211`）：生成器自身落后于迁移叙事——新工具产出旧式代码，用户第一步就收到 DeprecationWarning。
- **`get_jwt_token` 双实现**（`guardrails/hub_token/token.py:40` 与 `guardrails/cli/server/hub_client.py:91`）：复制粘贴而非复用——小规模腐化的典型样本。
- **pip/uv 双安装器适配**（`detect_installer` `:62`）：2026 年 uv 已成主流，硬编码 pip 会掉用户；代价是 utils 层两套进程封装。

## 6. 新人提示

- 新项目直接用 pip 装校验器（`README.md:68`），别碰 `guardrails hub install`——那条路的每一步都在给你发弃用警告。
- `from guardrails.hub import X` 报 ImportError 时读错误文案（`guardrails/hub/__init__.py:98-102`）——它已经告诉你该 pip install 什么。
- token 过期报错的三条出路都在文案里（`guardrails/hub_token/token.py:8-15`）：`guardrails configure` 换新或去网站拿 key。
- 改 `cli/create.py` 的模板时记得 `:208-211` 的导入形态是待修债务——若顺手改成 `guardrails_ai` namespace，记得同时处理 `:226` 生成的 `guard.use(...)` 行。
- `guardrails watch` 显示的历史来自 SQLite 库（`guardrails/cli/watch.py:54` 等文件出现）——`guardrails db upgrade`（`guardrails/cli/db/upgrade.py:9`）没跑过就没有库可看。
- 卸载不干净时手动查三处：`.guardrails/hub_registry.json`、site-packages 里的 stub、hub inits 行（清理函数 `guardrails/cli/hub/uninstall.py:31` 的名字就是清单）。
- `cli/hub/utils.py:44-45` 的 f-string 缺 f——读这段代码时输出里的 `{package}` 是字面量不是插值，别误以为有魔法。
- 提交校验器到 Hub（`guardrails/cli/hub/submit.py:16`）走的是 hub_client 的 `post_validator_submit`（`guardrails/cli/server/hub_client.py:182`）——需要 token，匿名只能查询不能投稿。
