# AutoGPT 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列。CAPABILITY.md 是完整五类 25 条底账，本文件只收可落地为 skill/流水线条款的头部候选。

## 9/10 直列

### 1. 多包根仓的 scanner 双盲区清洗配方（源自 e3+e4）
- **完整配方**：①先读 `pyproject.toml` 的 `packages = [{include, from}]` 建包根映射表（import 根≠目录根）；②import 归属判定按根表解析而非目录树；③假边五型逐条甄别——外部 SDK 同名自环 / `TYPE_CHECKING` 导入降级为弱边 / stdlib 同名碰撞（自有 `json`/`logging` 模块）/ 外部包名=本地文件名 / 包 init 双重解析；④跨根边单列统计（本仓 200 条：original→forge 191 + backend→libs 9）。
- **为什么 9/10**：AutoGPT（三根+桥接第四根）、poetry monorepo 仓普遍同构；本仓图谱 200 条跨根边全靠此配方救回，五型假边每型有现场锚（anthropic.py:14 / watchdog.py:11 / forge/json/ / gtts.py:7 / prompt.py:10，全部 2026-11-21 复跑命中）；与 UCCL 轮 e1"tree-sitter C/C++ 盲区七类"并列，补齐 Python 侧盲区清单。
- **落点**：pipeline-bin DISPATCH-TEMPLATE.md 的 SPECIAL 占位符 Python 默认值（与 C/C++ 条款并列）；understand 流水线派发模板硬条款。

### 2. AST 级 WIP 终审三分法（源自 c3，e2 是动机故事）
- **完整配方**：`git status --porcelain` 圈定修改面 → 每文件剥 docstring 后 AST dump 对比 HEAD → 三桶分流（纯注释=可读工作树 / AST 差异=逐个看 / import 被删但仍在用=不可导入，跑测前必须 checkout 回 HEAD）→ 加顶层双同名定义检测（Python 静默覆盖零告警）+ import 使用对账（AST 名字使用 vs import 表）。本仓一次跑出 138/23/14 硬结论+6 个成对重复符号。
- **为什么 9/10**：批量注释工具/AI 汉化 pass/格式化机器人的破坏是静默的（双同名类覆盖、丢 import），无此安检直接引用=WIP 注入死代码当设计写进文档（本仓 creds_manager 前 560 行死代码实例）；一条 `git show HEAD:<path>` 对照就能定罪或脱罪（watchdog 上游真 bug vs creds WIP 注入的分水岭）。
- **落点**：repo-scan skill 新增"工作树安检"节；understand 流水线 onboard 前置步（先定层再引用）。

### 3. agent 组件系统范式：元类装配+双层重试（源自 a1+a2）
- **完整配方**：能力=可排序协议组合——元类 `__call__` 后自动 `_collect_components()`（反射 dir+按 `_run_after` DFS 拓扑排序），组件用 `.run_after(X)` 链式声明偏序；执行走 `run_pipeline`：`ComponentEndpointError` 原地重试同组件、`EndpointPipelineError` 回滚 `original_args` 整管重启，参数 `_selective_copy` 选择性拷贝保失败可回滚；错误即回滚信号（watchdog rewind 事件历史后 raise 重启管道）。批判面随身：重试耗尽静默 return 是要改的反面（加 re-raise）。
- **为什么 9/10**：这是"组件化 agent SDK"的最小完整实现（装配/排序/执行/容错/配置穿透五件全），forge 394 行 base.py 可直接当参考实现读；与 deepseek-agent-design 的 Router-Worker 编排、harness-engineering 的 loop 三要素互证。
- **落点**：agent-development skill（本地 30+ LangChain 项目库）新增"组件化 agent"节；与 deepseek-agent-design skill 交叉引用。

### 4. 子代理资源预算三件套（源自 a6）
- **完整配方**：防失控最小完备集三闸——①并发槽位：`max_subtasks=3` 槽位预约/释放成对，超限 deny 带原因；②上下文展开预算：单引用 200K 字符+总量 1M 字符，耗尽注入占位文本不硬失败；③压缩阶梯：首次失败 LLM 摘要压缩 transcript → 再失败整体丢弃仅从 DB 重建（降级不崩溃）。配套深度预算克隆法：子代理继承预算时 depth−1（forge `execution_context.py:71`）。
- **为什么 9/10**：治理目标选"同时跑几个"而非"嵌套多深"的洞察可直接迁移（spawn 并发才是资源压力真实来源，深度另由嵌套上限兜底）；三闸各管一个资源维度（并发/上下文/会话体积），本仓 classic 与 platform 双实现同型互证（execution_context.py:50-57 vs security_hooks.py:161）。
- **落点**：aib-agent-runtime-capacity skill 实例节；agent-development 子代理治理节。

## 8/10 观察（未达直列，留档）

- **SDKAwareHandlersDict 开放注册表**（a3）：dict 子类+惰性 import 的轻量插件面配方完整，但 keys()/迭代语义不一致的税要手写五处重载——通用化需先解决可见性问题，暂留仓内参考。
- **keysmith Scrypt 双轨验证**（a4）：安全升级不破坏存量的标准解法，但属密码工程常识层，网上成熟资料多，增量有限；恒时比较+前缀锻造层拒绝是好细节。
- **Redis zset 滑窗限流**（a5）：教科书级实现（四连发 pipeline 原子执行），但同步 Redis 套 async 壳的坑（e6）说明此模块写得仓促——抄配方别抄这处。
- **FOR UPDATE 计费论证注释化**（b3）："把架构决策写成代码注释"的示范极佳，但行级锁选型属 PostgreSQL 常识，配方可减配进写作纪律（d4 已吸收）。
- **快照全名对账+git 考古**（c4/d2）：pytest-snapshot 特化场景，方法可泛化但触发面窄；孤儿检测脚本价值在本仓一次性兑现。
- **双 LICENSE 血统治理**（b2）：monorepo 商业切割认知模型清晰，但属个案法律架构，无操作配方可蒸馏——纯认知保留。
- **prompt 策略博物馆**（b5）：七策略谱系（含 rewoo 跳 LLM 的异常携带提案技法）学习价值高，但 2023-2024 资产复用价值衰减，留作 agent-development 的历史参照即可。
- **进程角色裁剪六入口**（app.py:31/:106-115 同代码库裁多进程）：单代码库多进程部署的干净样本，但 FastAPI 社区已有成熟模式（工厂函数），增量有限。

## 汇报线

四条 9/10 候选的落地动作已列（DISPATCH-TEMPLATE Python 条款/repo-scan 安检节/agent-development 组件节/aib 三闸节）；CAPABILITY.md 是完整五类 25 条底账（skill 候选 6 / 武器库 15 / 纯认知 4）。
