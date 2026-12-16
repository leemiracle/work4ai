# claw-code 技能候选（自评 9/10 直列）

> 用户令：单仓完成即写技能候选节，自评 9/10 的模式直接列（完整配方+为什么+落点）；8/10 观察留档。
> 素材底账见同目录 CAPABILITY.md（29 条，锚证 2026-11-23 现场核实；图谱/onboard/explain 由 f22 线完成，本卡由 understand-queue 线补写）。

## 9/10 直列

### 1. 环境能力探测即契约（源自 a3）
- **完整配方**：任何"依赖运行环境能力"的功能开关（OS 隔离/驱动/容器内设备）——①把**真实启动器将使用的完整参数形态**写成候选表（本仓 `UNSHARE_MAPPING_CANDIDATES` 两候选，第二候选多一个 `--map-auto` 应对封锁 uid_map 的加固容器）；②逐候选 fork 探针**逐字跑一遍**，成功即记住该候选（探针成功蕴含启动成功）；③结果进 `OnceLock` 进程级缓存，首跑有真实副作用属正常；④任一候选不过→功能整体保持禁用，并在状态结构体里沉淀 `fallback_reason`（本仓三种降级理由），不要激活一个必错的启动器；⑤探测维度与判定维度对齐——不该用于探测的旗标（`--net`：拿它探会误杀禁网络 ns 的宿主）显式排除；⑥环境识别多源并用（`/.dockerenv`、`/run/.containerenv`、env 变量、`/proc/1/cgroup` 关键词四路）。
- **为什么 9/10**：我的工作机恰好满是这类条件（data1/data2 noexec 挂载、容器内 GPU 可见性、cgroup v1/v2、nested 容器），过去踩过的"探针过、启动炸"（xargs 直接执行 worker.sh 权限不够）正是探针与真实调用形态不同构；本仓把这条经验写成 20 行注释+两候选表，是最干净的参考实现；与 multivendor-gpu-comms 的 ABI 陷阱节同族可合并。
- **落点**：multivendor-gpu-comms skill 新增"环境探测即契约"节；harness-engineering MR-7（完成判定外部化）可引为"环境前置条件探测"范例。

### 2. agent 工具权限三闸+无 IO 执法器（源自 a4+e6）
- **完整配方**：给带 bash/文件工具的 agent harness 设计权限层——①**策略层做成无 IO 纯函数簇**：输入（工具名/参数/当前模式）→输出 `Allowed | Denied{tool, active_mode, required_mode, reason}`，`Denied.reason` 直接是喂给模型的拒绝文案；策略层**不持有 prompter**——需交互确认的模式返回 Allowed 并交上层交互流（硬拒会把"需要确认"错杀成"禁止"）；②路径边界用**词法归一化**（栈式折叠 `..`、越绝对根钳在 `/`）再前缀比较，不 `canonicalize`（目标路径写前可能不存在、符号链接逃逸交给 OS 级沙箱兜底）；③只读命令白名单做多层否定：shell 元字符整行否决、git 仅放行非变更子命令、find 带 `-exec/-delete` 否决、解释器/构建驱动不视为只读、全令牌允许表再排除 `-i/--in-place`；**已知缺口写进 doc 注释**（sed `w`/`e`、awk `system()`）而非掩盖；④三闸纵深：非交互门禁（危险档+stdin 非 TTY+未显式 opt-in→拒）→ 执法器 → 工具级路径监禁/参数校验/输出截断，单层失守不致全域沦陷；⑤"关掉某层"的开关在帮助文本里写明另一层仍在；⑥枚举靠 derive(Ordering) 表达权限序时加注释钉版（调序静默改语义）。
- **为什么 9/10**：我自己的 agent 工具链（pipeline-bin 派发器、uccl/kccl 验证脚本、任何让模型跑 bash 的 harness）都需要这套；讲透ClaudeCode-REA 06 册逆向出的权限六模式/沙箱层是"黑盒观察"，本仓是**同构的可读实现**，两者对读即可得到设计级理解；启发式缺口的诚实文档化是安全审计清单的直接素材。
- **落点**：独立武器库卡 agent-tool-permission-gates；harness-engineering 的"五子系统"里执行子系统的安全节可引。

### 3. LLM 服务 mock parity：零 API 烧钱的 provider 层回归（源自 c1）
- **完整配方**：①手写 TCP 假服务实现上游线协议（本仓假 Anthropic `/v1/messages`，流式 SSE+非流式两套响应，request-id 双 header 兼容）；②**场景路由靠请求正文自描述**——测试在 prompt 里埋 `PARITY_SCENARIO:<name>` 标记，假服务从请求 token 反扫前缀、`enum Scenario::parse` 路由到 12 个脚本化响应（含"读上一次 tool_result 再决定回复"的 roundtrip 场景）；③被测客户端保留一个 base_url 注入点（本仓 Anthropic 臂绕过统一工厂以套 `read_base_url()`），测试把它指向假服务；④场景清单落 canonical JSON（`mock_parity_scenarios.json`），CI 脚本对账"清单×实际跑过"输出 PASS/MAPPED/MISSING；⑤治理文档（PARITY.md 9 lane）记录"先证没跑偏再扩张功能"的里程碑。
- **为什么 9/10**：红线约束下（只用智谱 coding plan）任何 agent provider 层的回归测试都不能烧真 API；本仓方案把"场景"从测试代码里解耦到请求正文标记，加场景不改假服务路由逻辑；我的 uccl/kccl 有同构需求（假 NCCL/MCCL 库做 dlopen 对拍）；测量教训一并带走——计数前先看数据是字面量还是 enum 变体（regex 首测 3 vs 真值 12）。
- **落点**：独立武器库卡 llm-service-mock-parity；pipeline-bin/understand 派发模板"禁止烧 API"条款可引为范例。

### 4. agent 会话存储：追加+轮转+原子快照（源自 a6）
- **完整配方**：会话/对话日志落盘——①格式选 JSONL（追加友好、逐行可校验、`tail -f` 可观察），首行 `session_meta`（version/session_id/时间戳/fork/workspace_root/model），其后 message/compaction/prompt_history 三类记录按 `type` 字段分发，未知类型报错拒绝、错误带行号；②写路径**增量优先**：先 push 内存再 append 一行，失败回滚内存（内存与磁盘不脱钩）；文件不存在/为空才全量 bootstrap；③全量快照走临时文件+rename（崩溃安全），写前按 256KB 轮转、只留 3 份；④卫生：单字段 16KB 截断带标记、敏感字段 `[redacted]`（落盘不承诺全保真）；⑤并发语义：轮转/写入中撞 ENOENT 包装成"concurrent modification"可判别错误而非裸 IO 错；⑥workspace 分区键=`canonicalize` 后 FNV-1a 64 位 16 hex（等价路径必须同指纹；非密码学、只是稳定分区）；⑦会话句柄用值对象（id+path）而非裸 Path，引用解析三态（别名/路径/id）只在一处消化；fork 副本的 persistence 置 None，必须显式重绑路径才能落盘（防误写父文件）。
- **为什么 9/10**：我的长流水线台账/恢复点（watchdog 恢复、断点续跑）正是同一问题域，过去靠"cat >> 追加"硬扛、没有轮转/截断/原子快照；本仓把 7 个细节各配一行号，照抄即可得到一个可恢复的会话存储；讲透ClaudeCode-REA 10 册（上下文持久化/autocompact）是黑盒侧对照。
- **落点**：独立武器库卡 agent-session-store；与 Claude Code 逆向册 10 互引。

### 5. 契约收窄+指引式拒绝（源自 b1+b2）
- **完整配方**：做"X 的替代/复刻"而不打算全兼容时——①**认布局、拒字段**：上游的目录结构可以兼容（降低迁移门槛），但上游专有语义字段在反序列化**之前**扫原始 JSON 即整体拒绝（不让半解析状态流入）；②每条拒绝都是**可操作指引**：错误文案写明"本仓改从哪里来"（如 skills 的五个本地根路径），不是裸 reject；③把支持面收成最小可信集（本仓插件=三钩子+工具+生命周期命令）并让核心自己的发现机制接管其余；④三段闸：raw JSON 甄别→Raw manifest 反序列化→build 校验（错误累积一次性返回，作者一次修完）；⑤发现期宽容（坏件进 failures 不阻塞启动）、执行面严格（进入 Registry 的全过校验、跨插件重名即拒）；⑥initialize 顺序/shutdown 逆序严格镜像；⑦hook 退出码协议（0=Allow/2=Deny/其他=Failed）。
- **为什么 9/10**："半兼容"是复刻项目最常见的死法——用户运行半路神秘失效；本仓用"拒绝即指引"把差异前置到装载期，且 README/PHILOSOPHY 把范围声明写成产品立场；我的 skill/MCP 生态设计、任何对外契约（配置文件格式、插件 manifest）都适用；与 tensorflow a2 的 QUARANTINED 围栏弃用是同一哲学的两端（那边管"自家旧 API"，这边管"别家生态契约"）。
- **落点**：harness-engineering 新增"契约收窄"节（与清洁交接/围栏弃用互引）；superpowers 的 API 设计类 skill 可引。

### 6. 纠错的双向验证：回执行号先对文件（源自 d4，本线实证）
- **完整配方**：understand 流水线里判"任务书/批回执的行号锚不可复现"之前——①**枚举候选文件**：锚里的裸文件名（`lib.rs`/`__init__.py`/`index.ts`）在全仓可能多命中，先 `find -name` 列全（本例 tools/commands/plugins/runtime/api 五个 crate 都有 `src/lib.rs`）；②对每个候选在该行号区间做内容核对，命中即止（本例回执"五 git 工具 ToolSpec L1271-1331"在 `tools/src/lib.rs:1270-1346` 命中，写手只查了 `commands/src/lib.rs` 同区间见到的却是 `slash_name` 映射表）；③纠错结论必须**写明被查文件全路径**与"全仓 grep 用了什么模式"（`GIT_TOOLS` 常量名 grep 零命中≠功能不存在——真身是 `GitStatus` 等 PascalCase spec 名）；④同仓对照：另一处若有独立实现（claw-analog 的 snake_case `git_diff/git_log`），写"两者并存"而非"真身在 X"；⑤回执计数同样双向验证——写手说"12 个工具"时用 `grep -c 'name:'` 结构化计数复核（真值 55），行数/条目密度异常（863 行÷12）即复查信号。
- **为什么 9/10**：这是本线对 f22 线产出的**纠错被再纠错**实录——"行号锚从源码核实"铁律管"锚在不在"，管不了"查的是哪个文件"；一条错误纠错会污染 README 勘误清单与 explain 新人提示两处并被下游引用；升级成本极低（DISPATCH-TEMPLATE 加两条）而收益是消除一类系统性误判。
- **落点**：pipeline-bin/understand/DISPATCH-TEMPLATE.md 甄别条款新增"纠错须双向验证+写明被查文件"；CAPABILITY-INDEX 新增跨仓行（与"假匹配拦截家族"互引）。

## 8/10 观察（未达直列，留档）

- **增量幂等 ingest 三件套（b6）**：三指纹跳过（hash+size+mtime）+变更先删后插+收尾反向清账+查询相位自报。配方完整，但与 pipeline-bin 现有 fingerprints 基线/DW 断点续传高度重叠，先作为对照样本留档；若 DeepWiki 抓取器需要重写"反向清账"再升级。
- **宽容发现+严格使用（b2）**：发现期 failures 收集、执行面零容忍的分界线清晰，但它是 skill 候选 5 的子条目，不单列。
- **配置五层固定序深合并（b4）**：可预测层序+逐键裁决报告（wins_for_keys/shadowed_keys）是排障利器；单仓样本，等第二个分层配置仓复现再蒸馏。
- **移植未完成态诚实标注（d1）**："桩+账本"治理法有价值，但本仓的桩带导入期 IO 副作用+悬空 ARCHIVE_ROOT，是半反例；留档待第二个迁移仓对照。
- **零依赖手写解析器族（c4）**：取舍判据（需求子集极小才值得）清晰，属纯认知。
- **声明依赖差集审计（e2）**：Cargo 清单声明面 vs 源码引用面差集=死资产三重判定法的 Rust 变体，已并入 CAPABILITY-INDEX 对应行，不单列。
- **barrel 指纹图谱解读（d5+a1）**：门面文件高入度≠逻辑汇聚的校正规则，与 tensorflow a3（pybind 壳与真身分离）合成跨仓模式"门面高入度≠逻辑汇聚"（频次 2），等第三仓复现再蒸馏进图谱分析工具。
