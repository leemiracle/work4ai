# claw-code 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（1880n/3041e/16 层/16 步 tour@08106b0c，2026-08-16）+ ONBOARDING（47 锚）+ explain 01-12（940 锚，f22 线 anchor_verify 全好）。
> **图谱/onboard/explain 由 f22 线 2026-11-22 完成（Tai-e 协议第 7 例：本线采纳免重做，只补能力卡）**；产物在 `work4ai/讲透Data2补齐/ultraworkers_claw-code/`。
> **本卡锚证 2026-11-23 由 understand-queue 线独立回源码抽验 130+ 行级锚（28 个文件）全中**，并顺带核出 f22 产物两处勘误（工具计数 12→55、git 工具归位——见 b3、d4、e7）。
> 仓：ultraworkers/claw-code 194,966★——Claude Code 开源复刻：Rust 11 crate workspace（v0.1.3）+ Python 移植审计层。路径简写 `R/`=`rust/crates/`。

## a) 工程模式

### a1. barrel crate：可见性即 API 契约
- **本质**：47 个子模块塞一个 crate，`lib.rs` 用约 40 组 `pub use` 把公共类型整批搬到 crate 根；私有 `mod`+全量 re-export 把消费路径锁死在 `runtime::X`，子模块内部重组不影响外部。
- **锚证**：`R/runtime/src/lib.rs:7-54`（47 个 mod 声明，`pub mod`/私有两档）；`:56-199`（re-export 段；config 组 `:67-77` 一次导出 33 型、conversation 组 `:82-86` 四件套）；`:43`（`pub use session_control::SessionStore` 夹在 mod 声明中间——mod 与 pub use 交错排列，别按行号区间推结构）；`:201-207`（`test_env_lock` 用 `OnceLock<Mutex<()>>` 做进程级测试互斥）。
- **可迁移**：任何"子系统多、消费方单一"的库门面（我的 uccl/kccl 多栈门面、pipeline-bin 工具族）。三条纪律：改子模块公共类型必须同步 barrel（否则编译错误指向下游而非病灶）；`#[cfg(test)]` 符号不进正式面；图谱分析要穿透 barrel 看子模块（见 d5）。
- **去向**：武器库（Rust crate 门面设计）。

### a2. 封闭枚举分派+边缘协议翻译（而非中立抽象层）
- **本质**：供应商差异用 enum 三变体 match（穷尽性兜底）而非 `dyn Trait`；内部统一走 Anthropic 事件模型，OpenAI 兼容协议在边缘由 `StreamState` 翻译成 Anthropic 语义事件——省掉"第三种中立事件"抽象层。
- **锚证**：`R/api/src/client.rs:10-14`（`ProviderClient` 三变体 Anthropic/Xai/OpenAi）；`:21-56`（工厂四步：别名展开→探测→Anthropic 臂直构→OpenAi 臂两特例 OLLAMA_HOST `:37-41`/DASHSCOPE `:46-51`）；`R/api/src/providers/mod.rs:14-17`（`Provider` trait 标 `#[allow(dead_code)]`——诚实债）/`:18-30`（trait 仅关联类型 Stream+两方法）；`R/api/src/providers/openai_compat.rs:435-443`（带 StreamState 的 MessageStream）/`:468`（`state.ingest_chunk` 翻译点）/`:380-391`（`deserialize_null_as_empty_vec` 容忍 `"tool_calls": null`）。
- **可迁移**：多供应商 LLM 网关的 provider 层三选型（enum / trait object / 中立事件）。"选一家协议当通用语、边缘翻译"的判据=被翻译方的独有语义（thinking signature）可否模拟或丢弃。
- **去向**：武器库。

### a3. 探测即契约：能力探针逐字跑启动器形态
- **本质**：OS 隔离能力（unshare 用户命名空间/映射形态/网络 ns）不靠"二进制存在"判定，而是把**启动器将来要用的完整参数形态**逐字 fork 探针跑一遍、`OnceLock` 进程级缓存；探针失败则整个沙箱保持禁用并给 `fallback_reason`——宁禁用不激活必错的隔离。
- **锚证**：`R/runtime/src/sandbox.rs:311-331`（`UNSHARE_MAPPING_CANDIDATES` 两候选：`--user --map-root-user --mount --ipc --pid --uts --fork` / 多插 `--map-auto`）；`:284-304`（注释：加固容器封锁 uid_map 非特权写入→委托 setuid newuidmap+/etc/subuid；"每个候选都是启动器会用的完整形态"）；`:306-310`（`--net` 刻意排除探针——拿它探会误杀禁网络 ns 的宿主）；`:363-372`（`unshare_user_namespace_works` 缓存）；`:162-208`（`resolve_sandbox_status_for_request`：`active` 与逻辑+三种 `fallback_reason`）；`:120-153`（容器环境四路探测：`/.dockerenv`、`/run/.containerenv`、env、`/proc/1/cgroup`）。
- **可迁移**：一切"能力依赖运行环境"的功能开关（GPU/驱动可用性、嵌套容器、cgroup 版本、noexec 挂载如本机 data1/data2）。**探针必须与真实调用形态同构**，否则"探针过、启动炸"；`--net` 排除教训=探针维度要与判定维度对齐。
- **去向**：**skill 候选**（环境能力探测配方，并入 multivendor-gpu-comms 环境探测节）。

### a4. 无 IO 纯函数执法器+交互上移+三闸纵深
- **本质**：权限执法器不含 prompter——Prompt 模式直接返回 Allowed（"需要确认"交上层交互流，硬拒会把确认错杀成禁止）；边界判定用纯字符串词法归一化（不 `canonicalize`，目标路径写入时可能尚不存在）；同一信念在三层各挡一次。
- **锚证**：`R/runtime/src/permission_enforcer.rs:39-61`（`check`）/`:42-44`（Prompt→Allowed）/`:70-100`（`check_with_required_mode` 序比较）/`:183-199`+`:204-222`（`is_within_workspace`+`lexically_normalize` 栈式折叠 `..`）/`:241-340`（`is_read_only_command` 防御纵深；`:245` SHELL_METACHARS 整行否决）；三闸=`R/claw-analog/src/lib.rs:30-50`（非交互门禁：Danger 且 stdin 非 TTY 且未显式 opt-in 即拒）→ enforcer → 工具级路径监禁/rev-range 校验/输出截断。
- **可迁移**：任何带 bash 工具的 agent harness 的权限设计。"策略层无 IO"使测试零打桩；词法归一化 vs `canonicalize` 的取舍判据=路径是否已存在+符号链接逃逸由谁兜底（本仓由 OS 级 sandbox 兜底）。
- **去向**：**skill 候选**（agent 工具权限三闸配方，与讲透ClaudeCode-REA 06 册互证）。

### a5. 规格表驱动+parse/validate 与 execute 分层
- **本质**：140 条斜杠命令是一张 const 数据表，帮助/详情/resume 白名单/拼写建议四处行为全从表派生；commands crate 只做"解析校验全量+执行极小"，处理不了的命令用 or-pattern 统一返回 None——显式的"职责移交清单"。
- **锚证**：`R/commands/src/lib.rs:60`（`SLASH_COMMAND_SPECS`，现场计数 **140 条**）/`:46-52`（规格五字段含 `resume_supported`）；`:1910`（`resume_supported_slash_commands`）；`:1959`+`:1989`（levenshtein 拼写建议）；`:1304`（`validate_slash_command_input`）；`:5294`（`handle_slash_command`）/`:5311`（仅 /compact 落 `compact_session`）/`:5337-5396`（or-pattern `=> None`）。
- **可迁移**：CLI/skill 命令面设计（pipeline-bin 子命令族、agent 斜杠命令）——加命令=改一处数据；"我处理不了"要说出来而非静默吞。
- **去向**：武器库。

### a6. 会话 JSONL：增量追加+全量快照双模+原子写
- **本质**：写路径 O(1) 追加一行（失败回滚内存），全量快照走临时文件+rename；256KB 轮转留 3 份；字段 16KB 截断+敏感 redact；轮转期 ENOENT 包装成"并发修改"可判别信号；fork 副本 persistence 置 None 防误写父文件。
- **锚证**：`R/runtime/src/session.rs:279-293`（`push_message`）/`:628-642`（`append_persisted_message`）/`:231-261`（`save_to_path`）/`:1340-1349`（`write_atomic`）/`:14-18`（256KB/3 份/16KB/截断标记/redact 标记五常量）/`:234-244`（#112 ENOENT→concurrent modification）；`R/runtime/src/session_control.rs:512-520`（`workspace_fingerprint` FNV-1a 64 位→16 hex，非密码学分区键）/`:39`+`:63`（`canonicalize`：符号链接与 macOS `/tmp` 归一）/`:536`（`SessionHandle` 值对象）。
- **可迁移**：agent 会话持久化（我的长流水线台账 JSONL、watchdog 恢复点）——"追加+轮转+原子快照"三件套；workspace 指纹必须 `canonicalize` 后再哈希（等价路径同指纹）。
- **去向**：**skill 候选**（agent 会话存储配方，与讲透ClaudeCode-REA 10 册互证）。

### a7. lib+bin 双 target 混搭：子命令只属 bin
- **本质**：bin 用 `mod agents; mod config_cmd; mod doctor;` 把子模块编进二进制自己，同时以 `use claw_analog::…` 外部 crate 路径消费同 crate 库面——子命令共享 bin 内部函数而不污染库 API。
- **锚证**：`R/claw-analog/Cargo.toml:9-11`（`[lib] name = "claw_analog"`）/`:13-15`（`[[bin]]`）；`R/claw-analog/src/main.rs:3-5`（三 mod）/`:512`（调 `claw_analog::run`）；`R/claw-analog/src/lib.rs:239`（`NDJSON_SCHEMA` 事件协议常量）/`:1266-1282`（run_start 事件带 schema 字段）。
- **可迁移**：Rust 多子命令工具（我的 rea/reverse 工具链）——"这是库语义还是 CLI 语义"的强制思考；事件协议 schema 字符串常量化让消费者按版本解析。
- **去向**：武器库。

## b) 领域心智模型

### b1. "认布局、拒字段"：兼容性收窄是有意的范围声明
- **本质**：对上游生态（Claude Code 插件）不是兼容层——认目录布局（双定位 plugin.json），但在 serde 反序列化**之前**扫原始 JSON，命中上游专有字段即整体拒绝并给迁移指引；插件最小可信面=钩子+工具+生命周期命令，skills/agents/MCP 留给核心自己的发现机制。
- **锚证**：`R/plugins/src/lib.rs:1689-1745`（`detect_claude_code_manifest_contract_gaps` 五条规则：skills `:1698-1702`/mcpServers `:1703-1706`/agents `:1707-1710`/commands-glob `:1719-1727`/钩子白名单 `:1729-1742`）；`:1747-1763`（`plugin_manifest_path` 双定位——唯一"像兼容"处）；`:1670-1687`（`load_manifest_from_path` 三段闸第一道）；`R/plugins/src/hooks.rs:203-206`（退出码协议：0=Allow/2=Deny/其他=Failed）。
- **可迁移**：做"X 的开源替代/复刻"时的契约策略——**拒绝即指引**（每条拒绝带等价路径）比静默忽略或半兼容更诚实；hook 退出码协议可直接借鉴到我的 harness hooks 设计。
- **去向**：**skill 候选**（契约收窄+指引式报错配方）。

### b2. 宽容发现+严格使用
- **本质**：发现期坏插件进 failures 不阻塞启动，进入执行面的插件全过校验；校验错误累积一次性返回；shutdown 严格逆序。
- **锚证**：`R/plugins/src/lib.rs:775`（`PluginRegistry`）/`:808-816`（`aggregated_hooks`）/`:818-837`（`aggregated_tools` 跨插件重名即拒）/`:839-845`（initialize 顺序）/`:847-857`（shutdown 逆序）/`:1799-1801`（`if !errors.is_empty()` 累积返回）。
- **可迁移**：插件/skill 加载器（skill 生态、MCP server 装载）——"烂件不阻塞启动"与"执行面零容忍"的分界线。
- **去向**：武器库。

### b3. 工具=带权限元数据的数据（本线勘误：55 条非 12 条）
- **本质**：每个工具是一条 `ToolSpec{name, description, input_schema(serde_json::Value), required_permission}`——静态默认权限档+分类器动态升档（bash/路径类）；注册期三重防重名；分派=按名 match"分类→检查→执行"。
- **锚证**：`R/tools/src/lib.rs:105-110`（ToolSpec 四字段）/`:484-1346`（`mvp_tool_specs()` 863 行——**现场计数 55 条**：24 DangerFullAccess/24 ReadOnly/7 WorkspaceWrite；含 Task*/Worker*/Team*/Cron*/LSP/MCP/Git* 五族）/`:1369`（`execute_tool_with_enforcer`）/`:1374-1498`（分派 match，`"bash"` 臂 `:1376`、git 五臂 `:1493-1497`）/`:137-188`（名字冲突三重防）/`:39-73`（六个 `OnceLock` 全局注册表）/`:1505`（`maybe_enforce_permission_check_with_mode`）。
- **可迁移**：agent 工具注册表设计——"schema 即数据+权限元数据进 spec"；55 工具/50 臂的规模是"单文件 match 分派"的可维护上限样本。
- **去向**：武器库。

### b4. 配置=五层固定序深合并，BTreeMap 唯一真相源
- **本质**：discover 返回固定五层（用户遗留/用户 settings/项目遗留/项目 settings/本地 local），后者深覆盖前者；合并中间态保持 BTreeMap（深合并对任意嵌套通用），类型化推迟到最后一刻；报告直接告诉用户"哪些键赢了/被遮蔽"；schema error 硬失败 vs warning 软提示+进程级去重+JSON 模式静默。
- **锚证**：`R/runtime/src/config.rs:436-463`（`discover` 五层）/`:465-497`（`load` 每文件四步）/`:2564`（`deep_merge_objects`）/`:96`（`ConfigFileReport` wins_for_keys/shadowed_keys）/`:151-160`（`RuntimeFeatureConfig` 九视图）/`:504`+`:541`（collecting/inspect 变体）/`:10-34`（告警去重+JSON 静默）/`:472`（`check_unsupported_format` 拒 YAML/TOML）。
- **可迁移**：任何分层配置系统（pipeline-bin 配置、uccl 环境变量分层）——"可预测固定层序+逐键裁决报告"是排障利器；强类型化推迟到最后一步减少 schema 演进成本。
- **去向**：武器库。

### b5. "agent-managed exhibit"：治理账本与代码同等重要的展品仓
- **本质**：README 钉版本仓不是严肃产品而是 agent 管理的博物馆展品——8016 行 ROADMAP（pinpoint 台账）+`.omx/` 编排账本（ultragoal+cc2 看板）与 Rust 内核共生；配套巨石单文件哲学（五个最大文件合计 53679 行），牺牲人类 review 粒度换 agent 一次上下文导航整个子系统。
- **锚证**：`README.md:54-62`（"not the serious production project here… agent-managed exhibit"）；`ROADMAP.md` 8016 行（wc 现场计数）；`.omx/{cc2,ultragoal}`；`R/rusty-claude-cli/src/main.rs:330`（main）/`:995`（run）/`:1163`（CliAction）/`:1479`（parse_args）/`:7628`（impl LiveCli 44 方法）；行数现场计数 main.rs 19831/tools 10892/commands 7183/plugins 3863/config 3894。
- **可迁移**：读任何 agent 自动维护的仓库先定性（harness 驱动 vs 人驱动）——元数据占一半是信号；"巨石+AGENTS.md 行号地图"是 agent 可导航性的极端解，反例教材价值大于模仿价值。
- **去向**：纯认知（repo-scan skill 的"仓格定性"节素材）。

### b6. 增量幂等 ingest：三指纹+反向清账+相位自报
- **本质**：文件级 blake3+size+mtime 三同才跳过，变更先删旧块再插，收尾清掉"DB 有而本次没见到"的路径——反复跑结果收敛；每次查询自报存储相位（no-db/empty/sqlite/qdrant）免探测。
- **锚证**：`R/claw-rag-service/src/ingest.rs:58-76`（`file_is_unchanged`）/`:162-168`（blake3+变更重建）/`:196-204`（反向清账）/`:131`+`:209-219`（`repo_id:rel` 跨仓键）；`R/claw-rag-service/src/qdrant_index.rs:28`（already exists 吞错保幂等）/`:71-72`（查询不建集合）；`R/claw-rag-service/src/lib.rs:42-43`（phase 四值）。
- **可迁移**：我的知识库流水线（DeepWiki 抓取断点续传、understand fingerprints 增量）——"三指纹跳过+反向清账"是增量 harvest 的标准解；"相位字段"适用于任何有降级路径的服务。
- **去向**：武器库（增量 harvest 配方，与 pipeline-bin fingerprints 基线互证）。

## c) 工具配方

### c1. mock 上游服务做行为对等（零 API 烧钱）
- **本质**：手写 TCP 假 Anthropic 服务，从请求正文反扫 `PARITY_SCENARIO:` 标记路由 12 个脚本化场景，流式/非流式两套响应；被测 CLI 经 `ANTHROPIC_BASE_URL` 注入点指向它——先证"没跑偏"再扩张功能。
- **锚证**：`R/mock-anthropic-service/src/lib.rs:13`（`SCENARIO_PREFIX`）/`:90`（`enum Scenario`——现场枚举 12 变体）/`:244-250`（`detect_scenario` 从请求 token 反扫前缀）/`:333`+`:471`（stream/message 双响应）；`PARITY.md:11`（"12 scripted scenarios, 21 captured requests"）/`:31`（canonical 场景图 `rust/mock_parity_scenarios.json`）；`R/rusty-claude-cli/src/main.rs:12566-12583`（Anthropic 臂绕过统一工厂以套 `read_base_url()`）。
- **可迁移**：coding-plan-only 红线下测 agent 的 provider 层——本地假服务+场景标记路由是唯一零成本回归路径；我的 uccl/kccl 有同构需求（假 NCCL/MCCL 库做 dlopen 对拍）。**测量教训**：本线首测用 `grep 'PARITY_SCENARIO:xxx'` 只命中 3 个标签（标签字面量集中在 harness 测试文件，mock 服务内是 enum 变体名）——计数前先看数据是"字面量"还是"枚举/结构化"形态。
- **去向**：**skill 候选**（LLM 服务 mock parity 配方）。

### c2. 手写 790 行参数解析换错误文案控制权
- **本质**：不用 clap，while-match 状态机维护 15+ 局部状态，换来重复 flag 追踪、`-p` 短 prompt 捕获、未知选项近邻建议；错误输出本身是 API——JSON 模式 `status/error_kind/action/hint` 结构化、文本模式 `[error-kind: …]` 前缀。
- **锚证**：`R/rusty-claude-cli/src/main.rs:1479`（`parse_args`）/`:289-311`（`CLI_OPTION_SUGGESTIONS`）/`:1537-1543`（重复 flag `#468`）/`:437`（`classify_error_kind` 文案前缀→snake_case kind）/`:346-356`（JSON 错误信封）/`:413-426`（`[error-kind: …]`）。
- **可迁移**：CLI 产品"错误即接口"设计——机器可读 error_kind 让下游免正则刮散文；但 790 行手写是维护债，clap+自定义错误渲染是更稳解（同仓 claw-analog 即用 clap）。
- **去向**：武器库。

### c3. 进程隔离插件工具+CLAWD_* 握手协议
- **本质**：插件工具 fork 子进程执行——注入环境变量+stdin 喂工具输入 JSON、收集 stdout；崩溃不连坐宿主；沙箱内外层同理用 env 握手，并把进程的"家"钉进工作区隐藏目录。
- **锚证**：`R/plugins/src/lib.rs:270`（`impl PluginTool`）/`:307`（`pub fn execute`）/`:315-322`（`CLAWD_PLUGIN_ID`/`CLAWD_PLUGIN_NAME`/`CLAWD_TOOL_NAME`/`CLAWD_TOOL_INPUT` 四必注+`CLAWD_PLUGIN_ROOT` 条件注入；全仓 CLAWD_* 名字现场 grep 共 10 个）；`R/runtime/src/sandbox.rs:238-239`（HOME→`.sandbox-home`、TMPDIR→`.sandbox-tmp`）/`:243-250`（`CLAWD_SANDBOX_FILESYSTEM_MODE`/`CLAWD_SANDBOX_ALLOWED_MOUNTS` 内外层握手）。
- **可迁移**：MCP/skill 工具进程边界设计；HOME/TMPDIR 重定向代理掉大多数工具写 `~` 的习惯性越界，比枚举禁写路径便宜。
- **去向**：武器库。

### c4. 零依赖手写解析器族（PDF/frontmatter/TOML/JSON）
- **本质**：不引 pdf/toml crate——PDF 只认 BT/ET 间四个文本显示算子+FlateDecode；frontmatter 只抽字符串键值；会话 JSON 用自研 JsonValue（BTreeMap 字典序渲染，快照 diff 稳定）。
- **锚证**：`R/tools/src/pdf_extract.rs:22`（`extract_text_from_bytes`）/`:94`（`extract_bt_et_text`）；`R/commands/src/lib.rs:4206-4330`（`parse_toml_string`/`parse_skill_frontmatter`/`parse_agent_frontmatter`）；`R/runtime/src/session.rs:9`（自研 `crate::json::JsonValue`）。
- **可迁移**：编译面干净+行为完全可测的取舍——仅当需求子集极小（"就那几个字段"）才值得；真实扫描件/加密 PDF 不适用（doc 注释自认返回空串）。
- **去向**：纯认知。

### c5. RAG 线性扫描 MVP+feature 门控可选后端
- **本质**：向量存 SQLite BLOB（f32 小端裸字节流）线性扫描余弦，Qdrant 整条线收在 optional feature+env 双开关后，`default = []` 零向量库依赖；Dockerfile 钉 rust 版本（qdrant-client 需较新 stable）但"不用 qdrant 也照建"。
- **锚证**：`R/claw-rag-service/src/search.rs:11-79`（`query_index`：no-db→向量化→qdrant 先试→线性扫描 top_k≤64）；`R/claw-rag-service/src/embed.rs:14-29`（`from_env` 三级配置）/`:62-101`（`embed_batch`；`:67-72` `mock://` 短路）；`R/claw-rag-service/Cargo.toml:25-27`（`[features] default = []` / `qdrant-index = ["dep:qdrant-client"]`）。
- **可迁移**：MVP 存储选型——先线性扫描+预留回落路径，比一上来上向量库更可测；"feature+env 双开关"是可选重依赖的标准收纳法。
- **去向**：武器库。

## d) 方法论

### d1. 移植未完成态的诚实标注法
- **本质**：29 个子系统 1372 个 TS 模块全部用四常量占位桩而非逐个翻译——工作量锚定"结构对齐+可审计"，不假装功能对等；PORTING_NOTE 把"这是占位"写进运行时可见字符串；AGENTS.md 用三否定句划红线。
- **锚证**：`src/AGENTS.md:5-6`（"porting workspace… not imported by, built with, or shipped in"）；`src/_archive_helper.py:9-17`（`load_archive_metadata` 导入期读盘——"import 即校验"）；29 个 `src/*/__init__.py`（现场 `grep -l load_archive_metadata` 计数 29）；`src/parity_audit.py:8`（`ARCHIVE_ROOT` 指向不存在的 archive/——悬空引用）；`src/task.py:3`（`from .task import PortingTask` 自引用壳，导入即 ImportError）。
- **可迁移**：大规模迁移/移植项目的进度治理——"桩+账本"比"假装移植完"诚实；反面教训=桩的导入期副作用让任何 import 都有 IO，悬空路径引用要在 CI 里暴露。
- **去向**：武器库（迁移项目治理）。

### d2. 命名双轨对账：原名保真壳 ↔ 惯例名本体
- **本质**：TS 原名的 camelCase 薄壳（QueryEngine.py）与 Python 习惯 snake_case 本体（query_engine.py）成对存在——壳负责"与 TS 快照逐字对齐可对账"，本体负责真正实现；映射表是两轨间的官方翻译。
- **锚证**：`src/parity_audit.py:13`（`ARCHIVE_ROOT_FILES` 映射表起点）；`src/QueryEngine.py:7`（`class QueryEngineRuntime(QueryEnginePort)` 薄壳）；`src/query_engine.py:36`（协议本体 `QueryEnginePort`）。
- **可迁移**：任何跨语言移植/镜像仓的导航术——先判"壳还是本体"（文件头是否自称 placeholder+映射表里哪一轨）。
- **去向**：武器库（CAPABILITY-INDEX"别名链真身追溯"跨仓模式新例证）。

### d3. 同仓对照锚：同一流事件处理的两种索引策略
- **本质**：同仓两处消费同一 SSE 流——CLI 版用单 `Option<pending_tool>`，tools 版按 block index 索引 pending 工具，后者更耐乱序 content block；同仓对照比跨仓对比更有说服力。
- **锚证**：`R/tools/src/lib.rs:5234-5244`（`stream_with_provider`，按 block index）；`R/rusty-claude-cli/src/main.rs:12703`（单 Option）/`:12681-12871`（`consume_stream`）。
- **可迁移**：读"同一能力两份实现"的仓库时，把差异点当设计信号（哪份更新/更健壮）；我的双实例流水线产物互验同理。
- **去向**：纯认知（CAPABILITY-INDEX"上游真 bug 正误对照锚"模式同族）。

### d4. 纠错的双向验证：回执行号先对文件（本线实证）
- **本质**：f22 explain 09 新人提示 5 与 README 勘误 10 把批 17 回执"五 git 工具 ToolSpec 在 L1271-1331"判为"全 workspace 零命中不可复现"、改写为"git 工具真身在 claw-analog"——本线复核：**回执基本正确**。`R/tools/src/lib.rs` 的 `mvp_tool_specs()` 尾部确有 GitStatus/GitDiff/GitLog/GitShow/GitBlame 五条 spec，分派臂各接 `run_git_*`；写手查的是 `R/commands/src/lib.rs` 同区间（那里是 `slash_name` 映射表），把"行号属于哪个文件"张冠李戴。claw-analog 的 git_diff/git_log 是另一份 snake_case 独立实现，两者并存。
- **锚证**：`R/tools/src/lib.rs:1270-1346`（GitStatus…GitBlame 五条 spec 至函数闭合）/`:1493-1497`（五分派臂 `run_git_status`…`run_git_blame`）；`R/commands/src/lib.rs:1227-1333`（`slash_name` 映射表，写手误查处）；`R/claw-analog/src/lib.rs:956`/`:971`（另一份实现）/`:2156`/`:2216`（分派臂）。
- **可迁移**：understand 流水线"行号锚从源码核实"纪律的补充条款——**判一个锚不可复现前，先枚举同名文件（两个 lib.rs）与易混文件各查一遍**；"纠错"本身也是一次断言，同样要回源码、同样要写明查的是哪个文件。
- **去向**：**skill 候选**（升级 pipeline-bin DISPATCH-TEMPLATE 甄别条款："纠错须双向验证+写明被查文件"）。

### d5. 图谱中心性解读：barrel 指纹
- **本质**：barrel 文件入度高但全是符号汇聚（runtime lib.rs 70 条邻接边全仓第一梯队），真模块文件节点反而"孤悬"（config.rs 文件节点仅 1 边但 pagerank #3）——中心性要穿透 barrel 看子模块。
- **锚证**：`R/runtime/src/lib.rs:56-199`（re-export 段吸收了全部下游 import 边）；`R/runtime/src/config.rs`（消费方全经 `runtime::ConfigLoader`，main.rs 无一处 `config::`）。
- **可迁移**：understand 图谱 pagerank/layer 分析时的校正规则——门面文件（TS `index.ts` 桶导出/Python `__init__.py` re-export/Rust `lib.rs`）要降权或穿透。
- **去向**：武器库（图谱解读校正规则）。

## e) 反模式坑

### e1. crates.io 同名废弃 stub
- **本质**：`cargo install claw-code` 装到的是只打印改名提示的 stub；正名 `agent-code` 装出的二进制叫 `agent` 而非 `agent-code`。
- **锚证**：`README.md:117-119`（"installs the wrong thing… deprecated stub… renamed to agent-code… installs 'agent.exe' (Windows) / 'agent' (Unix)"）。
- **可迁移**：安装任何"改名过"的 Rust/Node/Python 包前先读 README 安装节；包名≠二进制名。
- **去向**：纯认知。

### e2. 声明依赖未接线+`#[allow(dead_code)]` 诚实债
- **本质**：Cargo.toml 声明的 path 依赖在 src 层零引用（构建图≠调用图）；四处死代码用属性显式承认而非删除。
- **锚证**：`R/runtime/Cargo.toml:11`（`plugins = { path = "../plugins" }`）——现场 `grep -rn 'plugins::' R/runtime/src/` **count=0**；`R/tools/src/lane_completion.rs:22`+`:75`（两函数 allow(dead_code)——休眠能力）；`R/claw-rag-service/src/db.rs:51`（`truncate_index`）；`R/api/src/providers/mod.rs:14-17`（Provider trait）。
- **可迁移**：依赖审计口径=清单声明面 vs 源码 `crate::` 引用面做差集；`#[allow(dead_code)]` 是"写了没接线"的可 grep 信号（休眠能力≠垃圾，激活前先找消费端）。
- **去向**：武器库（死资产三重判定法的 Rust 变体）。

### e3. 注释-实现口径漂移+重复实现
- **本质**：mock 向量 doc 注释宣称 1536 维，实现 `DIM=16`；`truncate_snippet` 在两文件逐字重复。
- **锚证**：`R/claw-rag-service/src/embed.rs:31`（注释 "1536 dims"）vs `:104`（`const DIM: usize = 16`）；`search.rs:81-87` 与 `qdrant_index.rs:171-177`（双实现）。
- **可迁移**：引用任何"维度/上限/默认值"数字以常量定义行为准；改重复实现前 grep 同名函数。
- **去向**：纯认知（"计数口径差家族"跨仓模式新例证）。

### e4. 同名异物：crate 根别名与 trait 撞车
- **本质**：`api::ApiClient` 是 `AnthropicClient` 的别名（同一类型），与 runtime `conversation.rs` 的 `ApiClient` trait 同名异物；`PluginManager` 上的 `aggregated_hooks/tools` 只是 Registry 版的纯转发。
- **锚证**：`R/api/src/lib.rs:22`（`AnthropicClient as ApiClient`）；`R/plugins/src/lib.rs:1169-1174`（Manager 转发 vs Registry `:808`/`:818`）。
- **可迁移**：读 Rust 仓见同名符号先看 use 语句来源与泛型位置（trait 作泛型参数 vs 具体类型作字段）；追实现进 Registry 版。
- **去向**：纯认知（"import 别名 vs 文件名歧义"跨仓模式同族）。

### e5. 隐式序契约：枚举声明序=权限序
- **本质**：`PermissionMode` 派生 `Ord`，声明序 ReadOnly<WorkspaceWrite<DangerFullAccess<Prompt<Allow 即权限序，支撑 enforcer 的 `>=` 判定——调序静默改语义。
- **锚证**：`R/runtime/src/permissions.rs:8-15`；消费点 `R/runtime/src/permission_enforcer.rs:85`（`active_mode >= required_mode`）。
- **可迁移**：任何靠 derive(Ordering) 表达业务序的枚举都是隐式契约——加注释钉版+专门测试；Prompt/Allow 排在 DangerFullAccess 之后并不直觉（Prompt 是"交上层"而非"更强"）。
- **去向**：纯认知。

### e6. 启发式安全判定的诚实缺口+逃生门语义混淆
- **本质**：`is_read_only_command` 是启发式——doc 注释自认 sed `w`/`e` 与 awk `system()` 仍可能变异状态；`--no-runtime-enforcer` 只弱化策略层，路径监禁仍在。
- **锚证**：`R/runtime/src/permission_enforcer.rs:237-240`（"Residual known gaps (documented, not yet closed)" 四行注释）；`R/claw-analog/src/main.rs:158-160`（帮助文本 "paths are still jailed; policy checks are weakened"）。
- **可迁移**：agent bash 工具的只读白名单永远有绕过面——必须配 OS 级沙箱兜底；"关掉某层检查"的开关要在帮助文本里写明另一层仍在。
- **去向**：武器库（agent 工具安全审计清单项）。

### e7. 只数前 N 条的计数口径（本线勘误）
- **本质**：f22 explain 08/10 三处写"12 个内建工具/12 件 mvp 集"，实为 55 条——写手数了前 12 条（恰是 bash…ToolSearch）就收笔；863 行规格表配 12 条的行密度本应是信号。另一处：explain 10 写 claw-analog "七件挂 ReadOnly"，`build_policy` 实列 **8 件 ReadOnly+1 件 WorkspaceWrite=9 件**（"9 个工具"的总数对）。
- **锚证**：`R/tools/src/lib.rs:484-1346` 现场计数 55 条 `name:`；`R/claw-analog/src/lib.rs:870-881`（`build_policy` 九条 `with_tool_requirement`）/`:886-1006`（`tool_definitions` 九名）/`:1967-2216`（九分派臂）。
- **可迁移**：**计数口径现场计数**纪律的又一例证——表驱动代码的条目数用结构化计数（`grep -c 'name:'`/数 match 臂）而非通读估计；行数/条目密度异常即复查信号。
- **去向**：纯认知（并入 CAPABILITY-INDEX"计数口径差家族"）。
