# 03 · 会话持久化双子：runtime/src/session.rs + session_control.rs

## 角色定位

这是任务书钦点的"互引对"：`rust/crates/runtime/src/session.rs`（1961 行）定义**单个会话**的内存模型与 JSONL 落盘格式；`rust/crates/runtime/src/session_control.rs`（1517 行）定义**会话仓库**——按 workspace 指纹分目录的存储布局、引用解析与列表/删除/fork 管理。两者经 session_control.rs:8 的 `use crate::session::{…}` 单向引用（control 依赖 session，反向为零），一个管"记录格式"，一个管"文件系统编排"。

背景动因写在 Session 结构体文档（session.rs:108-115）：全局会话仓库被多个 `opencode serve` 实例共享时，并行 lane 会竞争写入并把成功上报到错误 CWD——"幻影完成"（phantom completions，ROADMAP #41）。这套双子设计是对该事故的工程回应。

## 内部结构

**session.rs 三段**：

- 类型层（session.rs:22-106）：`MessageRole` 四角色（System/User/Assistant/Tool，L24）；`ContentBlock` 四变体（Text/Thinking 带签名/ToolUse/ToolResult 带 is_error，L33-52）——与 Anthropic wire 格式同构但为持久化而设；`ConversationMessage`（L56）、`SessionCompaction`（L64，记录第 N 次压缩）、`SessionFork`（L72，父会话 id+分支名）、`SessionPromptEntry`（L79）、`SessionHeartbeat`/`SessionLiveness`（L92-106，Healthy/Stalled/TransportDead/Unknown 四态）。
- `Session` 本体（session.rs:117-133）：13 字段。关键字段 `workspace_root`（L125，绑定创建时的 worktree）、`persistence: Option<SessionPersistence>`（L132，私有，落盘路径的唯一持有者）。
- 持久化层（session.rs:231-703 + 1301-1382）：读写原语族，详见数据流节。

**session_control.rs 三段**：

- `SessionStore`（session_control.rs:20-26 仅两私有字段：sessions_root+workspace_root）。两个构造器：`from_cwd`（L33，canonicalize 后拼 `<cwd>/.claw/sessions/<hash>/`）与 `from_data_dir`（L55，`--data-dir` 显式覆盖）。两者都先 `fs::canonicalize`（L39、L63，#151：符号链接与 macOS `/tmp` vs `/private/tmp` 归一，等价路径必须产出同指纹）。
- 引用解析与仓库操作：`resolve_reference`（L95）支持三种引用——`latest/last/recent` 别名（L533）、绝对/相对文件路径（L116-121 按扩展名或组件数判别）、裸 session id 走 `resolve_managed_path`（L138，jsonl/json 双扩展名探测）。`list_sessions`/`latest_session`/`delete_session`/`fork_session`（L161/L171/L221/L288）覆盖仓库 CRUD；`scan_global_sessions`（L324）兜底扫全局根。
- 顶层自由函数与类型：`workspace_fingerprint`（L512-520，**FNV-1a 64 位**逐字节哈希出 16 位十六进制——不是密码学哈希，只是稳定分区键）；`SessionHandle`（L536，id+path 二元组，是 CLI 层流通的会话货币，main.rs:7141 `LiveCli.session` 即此类型）；`ManagedSessionSummary`（L542，列表行投影）；扩展名常量 `jsonl`/`json` 与 `latest` 别名（L529-531，与 main.rs:282-288 的同名常量遥相镜像）。

## 外部连接

- **main.rs**：`SessionHandle` 经 session_control barrel（runtime lib.rs:41-43）进入 LiveCli；`resume_session`/`run_session_list`/`run_export`（main.rs:9270/9424/11715）直接调 `SessionStore` 方法；`/resume latest` 落在 `resolve_reference_excluding`（session_control.rs:102，排除当前会话使"上一个"语义成立）。
- **compact.rs**：压缩后经 `Session::record_compaction`（session.rs:328）回写摘要元数据；`SessionCompaction::count` 累计压缩代数。
- **conversation.rs**：循环内 `push_message`（session.rs:279）逐条落账。
- **lane_events.rs / worker 体系**：`SessionHeartbeat`（session.rs:101）的 liveness 分类被 lane 看护逻辑消费。
- **config.rs**：`global_sessions_root`（session_control.rs:525-526）依赖 `default_config_home()`——会话目录根跟随 `$CLAW_CONFIG_HOME`，配置系统是存储布局上游。

## 数据流

**写路径（增量优先）**：`push_message`（session.rs:279-293）先 push 进内存，再调 `append_persisted_message`（L628-642）：文件不存在或为空时先做全量 bootstrap（`save_to_path`），否则 `OpenOptions::append` 只写一行 `message` 记录——O(1) 追加而非每次全量重写，长会话写放大被压到常数级。失败则回滚内存（L288-291 pop），内存与磁盘不脱钩。

**全量快照（save_to_path，session.rs:231-261）**：`render_jsonl_snapshot`（L608-626）按固定序渲染——首行 `session_meta`（L663-698：version/session_id/时间戳/fork/workspace_root/model）、可选 compaction 行、prompt_history 行、全部 message 行。写入走 `write_atomic`（L1340-1349：临时文件+rename，崩溃安全）；写前 `rotate_session_file_if_needed`（L1362）在文件超 `ROTATE_AFTER_BYTES=256KB`（L14）时轮转，`cleanup_rotated_logs`（L1382）只留 `MAX_ROTATED_FILES=3` 份（L15）。#112 专项：轮转/写入中撞 ENOENT 被包装成"并发修改"错误而非裸 IO 错（L234-244），给上层可判别的信号。

**读路径（load_from_path，session.rs:263-277）**：内容先试 JSON 对象解析（含 `messages` 键走 `from_json` 旧格式），否则 `from_jsonl`（L485-591）逐行按 `type` 字段分发四类记录（session_meta/message/compaction/prompt_history，未知类型报错拒绝），错误带行号（L502-508）。旧格式兼容双保险：`created_at_ms` 缺失时从 session_id 文本里解析（L574-576，对应测试 L1567）。

**JSONL 卫生**：`MAX_JSONL_FIELD_CHARS=16KB`（L16）超限截断打 `… [truncated for session JSONL]` 标记（L17），敏感字段替换 `[redacted]`（L18）——落盘文件不承诺全保真。

**fork 流**：`Session::fork`（session.rs:339-358）深拷贝全部消息+压缩史，换新 id（`generate_session_id` L1334-1338：`session-{毫秒}-{进程内计数器}`，AtomicU64 保证多线程唯一），父 id 进 `SessionFork`；persistence 置 None——fork 副本必须显式重新绑定路径才能落盘，防误写父文件。

## 设计决策

- **JSONL 而非单 JSON**：追加友好 + 逐行可校验 + 流式可读（`tail -f` 即实时观察会话）。代价是 meta 行可能被追加行"过期"（updated_at_ms 漂移），读路径以 meta 为准容忍这种弱一致。
- **FNV-1a 做分区键**（session_control.rs:509 注释自认"非密码学"）：16 hex 字符目录名，碰撞概率对单机 workspace 数量级可忽略；强调的是稳定非安全。
- **双扩展名共存**（jsonl 主/json 遗留）：迁移期设计——`resolve_managed_path`（L138-140）与 `load_from_path` 双格式都认，旧用户会话不丢。
- **SessionHandle 而非裸 Path**：把"id 与路径可能不同步"封装进值对象，路径解析的歧义（别名/路径/id 三态）只在 `resolve_reference` 一处消化。
- **故意的手写 JSON**：session.rs 用自研 `crate::json::JsonValue`（L9）而非 serde_json 直接序列化——为完全控制记录形状与字段顺序（BTreeMap 字典序渲染，快照 diff 稳定）。

## 新人提示

1. 改消息结构先跑 session.rs:1520 起的遗留格式测试（`loads_legacy_session_json_object`）：旧 JSON 会话文件的兼容是硬约束。
2. `Session.persistence` 是私有字段且 `PartialEq` 手写跳过它（session.rs:135-148）——两个内容相同的会话可指向不同文件，比较语义别想当然。
3. 调试会话文件直接看 JSONL 首行 meta：`workspace_root` 字段能立刻告诉你这个会话属于哪个仓。
4. `latest` 别名解析带排除参数（session_control.rs:102）：`/resume latest` 语义是"最近的**其他**会话"，测试时别用当前会话自证。
5. 写并发场景测试时记住 #112 的语义：删文件+写文件交错应产出"concurrent modification"错误而非 panic——这是设计好的可恢复路径。
