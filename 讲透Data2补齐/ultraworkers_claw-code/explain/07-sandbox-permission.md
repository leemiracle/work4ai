# 07 · 沙箱与权限执行双支柱：runtime/src/sandbox.rs + permission_enforcer.rs

## 角色定位

这两个文件是 claw-code 安全模型的执行层双柱，同住 `rust/crates/runtime/src/`，由 runtime barrel 开门（runtime/src/lib.rs:39 `pub mod sandbox`、runtime/src/lib.rs:31 `pub mod permission_enforcer`）。分工一句话：**sandbox.rs 管"命令跑在什么隔离环境里"（OS 级），permission_enforcer.rs 管"这个工具调用允不允许发生"（策略级）**。二者互不引用：sandbox.rs 的 import 段（sandbox.rs:1-5）只有 `std` 与 `serde`，**零项目内依赖**；permission_enforcer.rs 只引 `crate::permissions`（permission_enforcer.rs:9）。知识图谱生产期这是一次甄别案例：分析工人拒绝为 sandbox.rs 发任何项目内邻接边——按 import 证据它确实是自包含模块，"它应该依赖 config/bash"的边都是邻接幻觉。

体量上两者均中等（sandbox.rs 499 行、permission_enforcer.rs 738 行）但测试极密：sandbox.rs 末 126 行（sandbox.rs:374-499）4 个测试；permission_enforcer.rs 后 397 行（permission_enforcer.rs:342-738）20 个测试，其中两段是带编号的"加固回归测试"（permission_enforcer.rs:446 `#2: read-only bypasses`、permission_enforcer.rs:496 `#1: workspace path traversal`）——两块逻辑都吃过真实绕过漏洞。

## 内部结构

**sandbox.rs 三层**：数据层（配置/请求/状态三态结构体）→ 探测层（容器与 unshare 能力探测）→ 构造层（拼 unshare 命令）。

- 数据层：`FilesystemIsolationMode`（sandbox.rs:9-14）三档 Off / **WorkspaceOnly（默认 L11-12）** / AllowList，kebab-case serde（sandbox.rs:8）；`SandboxConfig`（L28-34）全字段 `Option`；`SandboxRequest`（L37-43）为解析后确定态。`resolve_request`（L85-106）给出"缺省即安全"默认：enabled **true**（L96）、namespace **true**（L97-98）、network **false**（L99）。
- 探测层：`detect_container_environment_from`（sandbox.rs:120-153）四路收容器标记——`/.dockerenv`（L124）、`/run/.containerenv`（L127）、环境变量 container/docker/podman/kubernetes_service_host（L132-135）、`/proc/1/cgroup` 里 docker/containerd/kubepods/podman/libpod 关键词（L141）。`unshare_user_namespace_works`（L363-372）用进程级 `OnceLock` 缓存探测，注释点名 GitHub Actions"二进制存在但用户命名空间被限制导致静默失败"（L361-362）。
- 构造层：`build_linux_sandbox_command`（sandbox.rs:211-261）产出 `LinuxSandboxCommand{program:"unshare", args, env}`。env 重定向是隔离关键一手：HOME→`cwd/.sandbox-home`（L238）、TMPDIR→`.sandbox-tmp`（L239），再注入 `CLAWD_SANDBOX_FILESYSTEM_MODE` 与 `CLAWD_SANDBOX_ALLOWED_MOUNTS`（L243-250）供内层文件系统门禁消费。

探测精髓在 `UNSHARE_MAPPING_CANDIDATES`（sandbox.rs:311-331）：两个完整参数形态按优先级排列——候选 0 `--user --map-root-user --mount --ipc --pid --uts --fork`（L312-320），候选 1 多插 `--map-auto`（L321-330）。候选 1 存在的原因（L284-294 注释）：加固容器与部分 seccomp 配置封锁 `/proc/self/uid_map` 非特权写入，此时 util-linux 委托 setuid 的 newuidmap/newgidmap（uidmap 包）且要求 `/etc/subuid`/`/etc/subgid` 有区间。更狠的约束（L296-304）：**每个候选都是启动器会用的完整形态，探针逐字跑一遍**——探针成功蕴含启动成功；AppArmor 限制挂载传播的 CI runner 上探针失败则整个沙箱保持禁用，而非激活一个必错的启动器。`--net` 刻意排除在探针外（L306-310）：拿它探会误杀禁止网络命名空间的宿主（Docker 默认 seccomp 正是如此）。

**permission_enforcer.rs 两段**：判定 API + 两个启发式纯函数。

- `EnforcementResult`（permission_enforcer.rs:12-24，serde tag="outcome"）两态：`Allowed` / `Denied{tool, active_mode, required_mode, reason}`，拒绝负载四字段齐整（测试 L567-591 专断其值）。
- `check`（L39-61）有个反直觉分支：**Prompt 模式直接返回 Allowed**（L42-44）——enforcer 自身没有 prompter，交互确认由调用方负责，硬拒会把"需要确认"错杀成"禁止"。
- `check_with_required_mode`（L70-100）用序比较 `active_mode >= required_mode`（L85）；能这么写因 `PermissionMode` 在 permissions.rs:8 派生 `PartialOrd/Ord`，枚举声明序（permissions.rs:9-15：ReadOnly < WorkspaceWrite < DangerFullAccess < Prompt < Allow）即权限序。
- `check_file_write`（L108-142）按模式分派；`check_bash`（L145-173）是 ReadOnly 下唯一放行通道：`is_read_only_command` 启发式（L241-340）。
- `is_within_workspace`（L183-199）先**词法归一化再前缀比较**（L190-198），配 `lexically_normalize`（L204-222）栈式折叠（`..` 弹栈 L210-212，越过绝对根钳在 `/` L202-203），把 `/workspace/../../etc` 挡在字符串前缀匹配之前。归一化刻意不碰文件系统——目标路径写入时可能尚不存在（L181-182）。
- `is_read_only_command` 防御纵深：shell 元字符 `;|&$\`><(){}\n` 整行否决（SHELL_METACHARS L245，挡 `cat x; rm -rf y`/`cat x | sh`/`$(...)`/重定向）；git 只放行 11 个非变更子命令（L254-269：status/log/diff/show/branch/rev-parse/ls-files/blame/describe/tag/remote）；find 带 `-exec/-execdir/-delete/-ok/-fprintf` 否决（L273-281）；解释器与构建驱动明确不视为只读（L231-233 注释 + 回归测试 L461-471）；全令牌允许表（L283-337）再排除 `-i `/`--in-place`（L338-339）。

## 外部连接

- **runtime/bash.rs 是 sandbox 唯一执行侧消费者**：bash.rs:13-14 引入三符号；每次 Bash 调用先 `sandbox_status_for_input`（bash.rs:74）再 `prepare_command`（bash.rs:77）决定是否包 unshare；`BashCommandInput` 带 `dangerously_disable_sandbox` 逃生门（bash.rs:28），输出回带 `sandbox_status`（bash.rs:67-68）。
- **runtime/config.rs 是配置入口**：config.rs:37 引入类型，`parse_optional_sandbox_config`（config.rs:2053）解析 settings.sandbox 节（L2057-2065），`Config::sandbox()` 两处取用（config.rs:899、config.rs:996）。
- **enforcer 消费者横跨三 crate**：tools/src/lib.rs:22 引入，`GlobalToolRegistry` 持 `enforcer: Option<PermissionEnforcer>`（tools/src/lib.rs:116）经 `with_enforcer`（tools/src/lib.rs:191）注入；claw-analog（claw-analog/src/lib.rs:24、main.rs、doctor.rs）复用同一 enforcer；tools/tests/path_scope_enforcement.rs 专测路径域执法。
- **permissions.rs 是策略底座**：`PermissionPolicy::authorize`（permission_enforcer.rs:46 调用）与 `with_tool_requirement`（测试 L369 可见用法）都在那边——enforcer 是壳，policy 是芯。

## 数据流

一次 Bash 工具调用的安全流水线（两柱并行但独立）：

1. config.rs 解析 `settings.sandbox` → `SandboxConfig`（全 Option）。
2. `resolve_request`（sandbox.rs:85-106）折叠成 `SandboxRequest`。
3. `resolve_sandbox_status_for_request`（sandbox.rs:162-208）跑双探测产出 `SandboxStatus`——`active` 是与逻辑（L186-188：enabled 且各隔离项要么没要求要么被支持），不满足项沉淀进 `fallback_reason`（L168-184 三种降级理由：unshare 不可用/网络隔离不可用/AllowList 空挂载表）。
4. `build_linux_sandbox_command`（L211-261）定最终 argv 与 env；`sh -lc`（L234-236）承载原命令。
5. 并行地，工具分发层 `enforce_permission_check`（tools/src/lib.rs:1349-1361）调 enforcer——bash 走 `check_bash`（permission_enforcer.rs:145）、文件写走 `check_file_write`（L108）；Denied 负载的 reason 即喂给模型的拒绝文案（L94-99 组装）。

## 设计决策

- **探测即契约**：所有能力（unshare、映射形态、网络命名空间）经真实子进程探针验证并 OnceLock 缓存（sandbox.rs:349-358），宁可禁用也不激活必错的隔离——CI 兼容性的血泪选择。
- **enforcer 无 prompter 是刻意架构**：Prompt 模式的"允许"语义是"交给上层交互流"（L40-44 注释），人机交互从纯策略层剥离，enforcer 因此是无 IO 纯函数簇，测试零打桩。
- **词法而非物理路径检查**：边界判断不 `canonicalize`（那要求路径存在且解析符号链接），纯字符串折叠换确定性与写前可用性；符号链接逃逸不在该层防御，由 sandbox 的 OS 级隔离兜底——两柱互补的又一体现。
- **诚实缺口**：doc 注释直说 sed 的 `w`/`e` 命令与 awk 的 `system()` 仍可能变异状态（L237-240），注明需专用解析器、作为后续跟踪——启发式边界被文档化而非掩盖。
- **HOME/TMPDIR 重定向**（L238-239）：把进程的"家"钉进工作区隐藏目录，代理掉大多数工具写 `~` 的习惯性越界，比枚举禁写路径便宜得多。

## 新人提示

- 改 `is_read_only_command` 允许表前先跑 L446 起的两段加固回归——历史上 ReadOnly 的绕过（命令链洗白/解释器/git 子命令/find 动作）全有对应断言（L449-494），新增放行项极易踩雷。
- `PermissionMode` 的序比较依赖枚举声明序（permissions.rs:9-15），**调序会静默改变 check_with_required_mode 语义**——隐式契约，动它要全量跑 enforcer 测试。
- sandbox.rs 探针有真实副作用（真的 fork `unshare true`），受限环境首跑有延迟属正常；结果按进程缓存不重复探测。
- 别给 sandbox.rs 加项目内依赖：零依赖自包含是它测试友好的根因，也是图谱期"工人拒绝发边"的依据——要接配置请像 config.rs 那样从外面引它。
- `CLAWD_SANDBOX_FILESYSTEM_MODE`/`CLAWD_SANDBOX_ALLOWED_MOUNTS`（L244-250）是沙箱内外层握手协议，改名要全仓搜消费点。
