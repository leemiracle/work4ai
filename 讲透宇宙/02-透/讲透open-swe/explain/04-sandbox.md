# 04 · 沙箱子系统：五族 Provider 注册表与可移植路径解析

## 角色定位

open-swe 要替用户在真实代码仓里跑命令、改文件、装依赖，这些动作绝不能发生在部署 agent 的服务器上。沙箱子系统就是这个"远程工作台"：所有 shell 命令与文件读写都发生在按 thread 生命周期的隔离容器里。设计目标三个：后端可插拔（LangSmith/Daytona/Modal/Runloop/本地五族切换）；会话可恢复（断线后凭 sandbox_id 重连同一台沙箱）；路径可移植（各家云沙箱可写目录约定不同，须运行时探测）。

## 内部结构

三个 utils 文件加一个 integrations 包，构成两层分发结构。

**注册表层**（agent/utils/sandbox.py）。`SANDBOX_FACTORIES` 字典（agent/utils/sandbox.py:9）把五个字符串键映射到五个工厂函数：langsmith/daytona/modal/runloop/local。入口 `create_sandbox(sandbox_id)` 读 `SANDBOX_TYPE` 环境变量（默认 "langsmith"，agent/utils/sandbox.py:30）查表分发；键不存在抛 ValueError 并列出全部合法值（:34），配错环境变量得到可读报错而非堆栈迷宫。

**Provider 层**（agent/integrations/）。langsmith.py 是唯一的"重实现"：定义 `SandboxProvider` 抽象基类（agent/integrations/langsmith.py:144，抽象方法 get_or_create/delete）与 `LangSmithProvider` 实现（:172），覆盖模板解析（默认模板 open-swe-new/python:3，:168）、模板缺失自动创建（:254）、创建后轮询 `echo ready` 探活（:219，超时自动删沙箱防泄漏）。其余四族是薄适配器：daytona.py/modal.py/runloop.py 各 20-30 行，把第三方 SDK 对象包成 deepagents 的 SandboxBackendProtocol。勘误：`from daytona import ...`（agent/integrations/daytona.py:3）与 `import modal`（modal.py:3）导入的是 PyPI 同名第三方包，不是本仓文件——图谱阶段的假自环边已剔除。local.py 直白得多：返回 `LocalShellBackend`，docstring 用 WARNING 明示"零隔离、命令直接跑在宿主机上，仅限 human-in-the-loop 调试"（agent/integrations/local.py:9），根目录可用 LOCAL_SANDBOX_ROOT_DIR 覆盖（:21）。

**状态层**（agent/utils/sandbox_state.py）。模块级字典 `SANDBOX_BACKENDS`（:16）缓存 thread_id→backend；`get_sandbox_backend`（:29）先查缓存，miss 时经 `get_sandbox_id_from_metadata`（:19）从 metadata 取 sandbox_id，再 `asyncio.to_thread(create_sandbox, sandbox_id)` 重连回填。

**路径层**（agent/utils/sandbox_paths.py）。`resolve_repo_dir`（:20）= work_dir + repo_name 拼接；核心是 `resolve_sandbox_work_dir`（:34）：候选链为 provider 的 get_work_dir() → `pwd` 探测 → get_user_home_dir()/get_user_root_dir() → `$HOME`（:58），每个候选用 `test -d && test -w` 实测可写（:145），命中即缓存到 backend 对象（:149），全败抛 RuntimeError 列出已试路径。

## 外部连接

上游：agent/server.py 导入 create_sandbox（agent/server.py:63），`_create_sandbox_with_proxy`（:175）是每个新 thread 的沙箱出生点；agent/middleware/open_pr.py:43 与 agent/tools/commit_and_open_pr.py:31 都经 sandbox_state 取 backend。下游：所有 provider 返回的对象都实现 deepagents 的 SandboxBackendProtocol（execute/cwd 等），整个 agent 的 shell 工具面架在其上；LangSmithProvider 还调用 langsmith SDK 的 SandboxClient 与模板 API。横向：sandbox_paths 只依赖 protocol 类型注解，与具体 provider 解耦。

## 数据流

新 thread 首跑：server.py 解析出 GitHub token 后调 create_sandbox → LangSmithProvider.get_or_create 创建沙箱 → `_update_thread_sandbox_metadata`（langsmith.py:106）把 sandbox_id 写回 thread metadata → 若是新建沙箱且带 github_token，`_configure_github_proxy`（:37）调 LangSmith proxy-config API 配置请求头注入。后续轮次：工具调 get_sandbox_backend，缓存命中直接用；进程重启后缓存清空，凭 metadata 里的 sandbox_id 重连原沙箱。shell 操作前 resolve_repo_dir 读取缓存的 work_dir 拼仓库绝对路径。

## 设计决策

**①注册表+环境变量分发，而非类继承。** 新增 provider 只需写一个 `create_xxx_sandbox(sandbox_id)` 函数并加一行注册表，不碰现有代码；SANDBOX_TYPE 部署期切换、运行期只读，"同一镜像、不同云"成为运维操作而非代码变更。代价是五族工厂签名只靠约定对齐，ABC（SandboxProvider）只约束 langsmith 一族——这是刻意的：薄适配器不值得强接口。

**②git 认证走代理注入而非落盘。** `_configure_github_proxy` 把 GitHub token base64 成 Basic auth（langsmith.py:54），PATCH 到沙箱的 proxy_config，让所有 github.com 流量（clone/pull/push）由平台代理注入 Authorization 头。好处：token 永不进沙箱文件系统，沙箱内 `git push` 零凭据，沙箱被攻破也拿不到凭据；重连已有沙箱时跳过配置（:108），天然幂等。

**③路径探测而非路径配置。** 云沙箱镜像五花八门（root/非 root 用户、/home vs /root vs /tmp），与其要求每个 provider 正确上报可写目录，不如运行时实测——`_is_writable_directory` 用 shell 的 test -w 是最诚实的裁判，比任何元数据可靠。它同时用 shlex.quote 包路径（:144），因为候选目录来自不可全信的探测链。

## 新人提示

- 改 provider bug 前先确认 SANDBOX_TYPE 实际值；local 模式的"沙箱"就是宿主机，agent 跑 `rm -rf` 是真的删——先读 local.py 的 WARNING。
- daytona/modal 的 import 报错九成是 PyPI 包没装（langchain-daytona/langchain-modal 等），不是本仓文件丢失。
- 沙箱"不见了"先查 thread metadata 的 sandbox_id 是否还在（云沙箱有平台侧生命周期）——重启后 SANDBOX_BACKENDS 为空是预期，metadata 才是持久层。
- resolve_sandbox_work_dir 结果缓存在 backend 实例属性上（sandbox_paths.py:16）；单测 mock backend 若报 "Failed to resolve"，多半是 mock 没实现 execute()。
