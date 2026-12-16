# 04 · hermes_cli/config.py + hermes_constants.py —— 配置中枢与全仓最底座

## 一、角色定位

这两文件是配置双塔，也是图谱 pagerank 冠亚军：hermes_constants.py 以 156 条入边居首、hermes_cli/config.py 以 139 条紧随（gateway/config.py 45 条为网关侧卫星）；全仓 161 个文件 import 前者、146 个 import 后者——几乎所有延迟 import 链的终点都在这里。

分工：**hermes_constants.py（471 行）是"路径与环境感知"的无依赖底座**；**hermes_cli/config.py（6416 行、77 个顶层定义）管 config.yaml/.env 的读取-校验-迁移-写出全生命周期**。前者必须先于一切加载，后者加载时工具栈还未就绪——这决定了两者的一切设计。

## 二、内部结构

**hermes_constants.py**：模块 docstring 第一句就是宪法——"Import-safe module with no dependencies — can be imported from anywhere without risk of circular imports"（hermes_constants.py:1-3）。内容三类：
- **HERMES_HOME 体系**：contextvar 覆盖槽 `_HERMES_HOME_OVERRIDE`（hermes_constants.py:16）+ set/reset/get 三件套（:21、31、36）——注释强调"per-task scoping，故意不写 os.environ（那是全进程共享）"；平台默认路径 `_get_platform_default_hermes_home`（:44，win32 走 LOCALAPPDATA 否则 ~/.hermes）；解析链 `get_hermes_home`（:53）→ `get_default_hermes_root`（:111）；新旧目录兼容 `get_hermes_dir`（:224）；展示脱敏 `display_hermes_home`（:245）。
- **环境探测**：`is_termux`（hermes_constants.py:332）、`is_wsl`（:345）、`is_container`（:366）、`apply_ipv4_preference`（:420）。
- **跨模块常量**：`VALID_REASONING_EFFORTS`（hermes_constants.py:311，含 "xhigh"）与 `parse_reasoning_effort`（:314）、`PARTIAL_STREAM_STUB_ID`（:465）、`FINISH_REASON_LENGTH`（:467）、`OPENROUTER_BASE_URL`（:470）。

**hermes_cli/config.py** 六大功能区：
1. **损坏防御**：`_backup_corrupt_config`（hermes_cli/config.py:42）+ `_warn_config_parse_failure`（:96）——解析炸了先备份再报警。
2. **安装形态感知**：`get_managed_system`（hermes_cli/config.py:310）、`is_managed`（:325）、`detect_install_method`（:348）、`is_uv_tool_install`（:398）、`recommended_update_command`（:444）——Docker/uv/managed 给不同升级指引；`_reject_denylisted_env_var`（hermes_cli/config.py:202）拦危险变量。
3. **HOME 引导**：`get_config_path`（hermes_cli/config.py:595）、`get_env_path`（:599）、`get_project_root`（:603）；权限加固 `_resolve_hermes_uid_gid`（hermes_cli/config.py:607）、`_secure_dir`（:666）、`_secure_file`（:723）；巨无霸 `ensure_hermes_home`（hermes_cli/config.py:750，纵贯约 2800 行，内嵌 `_ensure_hermes_home_managed` hermes_cli/config.py:777）——首次运行时生成整个 ~/.hermes 骨架。
4. **读取管线**：`read_raw_config`（hermes_cli/config.py:5078）→ `load_config`（:5116，按 mtime_ns+size 缓存、返回 deepcopy）→ `load_config_readonly`（:5133，免深拷贝热路径版）；实现统一在 `_load_config_impl`（:5244，`want_deepcopy` 分叉）；合并 `_deep_merge`（:4866）、环境变量展开 `_expand_env_vars`（:4886）、模板保真 `_preserve_env_ref_templates`（:4921，防 ${VAR} 写回固化成明文）；键归一 `_normalize_root_model_keys`（:4985）、`_normalize_max_turns_config`（:5015）。
5. **校验与迁移**：`ConfigIssue`（hermes_cli/config.py:4051）、`validate_config_structure`（:4059）、`print_config_warnings`（:4203）、`warn_deprecated_cwd_env_vars`（:4225）、600 行的 `migrate_config`（hermes_cli/config.py:4270）。
6. **env 与写出**：`load_env`（hermes_cli/config.py:5422，带缓存与 `_sanitize_env_lines` hermes_cli/config.py:5499）、`invalidate_env_cache`（:5487）、`save_config`（:5378）、`apply_terminal_config_to_env`（:5201）（配置→子进程环境桥）。

## 三、外部连接

- **被全仓延迟 import 消费**：agent_init.py 的 `cfg_get`、credential_pool.py 的 `load_env` 是典型；tools/__init__.py docstring 明说"不准急载工具栈，若干子系统在 config 初始化期就加载工具"。
- **cfg_get（hermes_cli/config.py:5031）是配置读取的通用语**：docstring 自述为全仓 50+ 处 `cfg.get("X", {}).get("Y")` 模式的正典替代，收编三大坑（中间键缺失/中间值非 dict/cfg 为 None）；命名避开 `cfg_path`——那个局部变量名在 gateway/run.py、cron/scheduler.py 等处泛滥。
- **profiles 体系**：profile 切换 HERMES_HOME，缓存按 `str(config_path)` 分键防串（hermes_cli/config.py:5122 docstring）。
- **向上游反馈**：`apply_terminal_config_to_env`（hermes_cli/config.py:5201）把 terminal 段映射成环境变量供子进程继承——配置权威在 yaml，env 只是投影。

## 四、数据流

启动期：import hermes_constants（零成本）→ `get_hermes_home`（hermes_constants.py:53）解析 override→profile→平台默认三级 → `load_config`（hermes_cli/config.py:5116）：ensure 骨架 → 读取 → 损坏检测（备份+降级）→ deep merge 默认 → 展开 ${ENV}（记模板）→ 键归一 → 校验出 ConfigIssue 列表 → 缓存 (mtime_ns,size) → deepcopy 返回。

运行期：读热点走 `load_config_readonly`（hermes_cli/config.py:5133，docstring 点名 `get_provider_request_timeout` 每 API 回合调一次）；写路径 `save_config`（:5378）后靠 mtime 变化自然击穿缓存；.env 走 `load_env` 独立缓存，`invalidate_env_cache`（:5487）显式失效。迁移场景：`detect_install_method`（:348）定形态 → `migrate_config`（:4270）搬字段 → `check_config_version`（:3992）把关。

## 五、设计决策

1. **无依赖底座 + ContextVar 覆盖**：constants 只 import 标准库；HERMES_HOME 覆盖用 contextvar——并行 agent 的 profile 隔离靠它，注释明说避免污染进程级 os.environ，这是多 profile 并存的地基。
2. **缓存键 = (mtime_ns, size)** 而非内容哈希：配置就几 KB，stat 比读+哈希便宜一个量级；代价是同 mtime 同 size 的写入不可见——工程上接受。
3. **deepcopy 默认开、readonly 显式选**：因为"多数调用点拿到就改再 save"，共享缓存 dict 会被意外污染；热路径有实名出口。
4. **${VAR} 模板保真**（hermes_cli/config.py:4921）：读时展开、写时还原模板——敏感引用不被读写回合固化成明文，与 redaction 默认开（#17691）立场一致。
5. **损坏配置的第一反应是备份**：`_backup_corrupt_config`（hermes_cli/config.py:42）先把坏文件挪走再谈降级——用户手改 YAML 打错缩进时不丢原稿。

## 六、新人提示

- **读配置永远用 `cfg_get`**（hermes_cli/config.py:5031），别再手写 `.get().get()` 链——它的 docstring 就是三个真实事故模式的清单。
- **改常量的位置判据**：import 时就要的（路径、环境探测）→ constants；要读 config.yaml 才能定的 → config.py 读取侧；混放破坏"无依赖"铁律，161 个 importer 跟着遭殃。
- **热路径检查**：agent 循环里调 `load_config()` 的新代码改 `load_config_readonly()`——docstring 已有判例。
- **排障入口**：配置不生效三查——profiles 切换是否换了 config_path（缓存按路径分键）、env 缓存是否需失效、操作是否落在了另一个 HOME。
- 相关阅读：第 5 篇（check_fn 30s TTL 与配置驱动的工具可用性）、第 6 篇（custom providers 如何进配置）。
