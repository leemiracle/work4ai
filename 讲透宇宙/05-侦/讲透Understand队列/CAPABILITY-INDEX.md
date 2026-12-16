# Understand 队列能力索引（CAPABILITY-INDEX.md）· 首版 2026-11-20

> 用户补漏令 2026-11-20：每仓 done 前能力卡为必过关卡（CAPABILITY.md 五类萃取+CAPABILITY-SKILL-CANDIDATES.md 9/10 直列）。本索引=组级模式清单+频次统计框架，跨仓复现的模式在此升格。
> 格式源头：讲透UCCL/CAPABILITY.md（能力工厂首例）。

## 仓位完成状态

| # | 仓 | 图谱 | CAPABILITY.md | SKILL-CANDIDATES | 条数（a/b/c/d/e） | 9/10 直列 |
|---|---|---|---|---|---|---|
| 1 | openclaw | 4646n/8293e/16L | ✅ | ✅ | 25（9/6/2/4/4） | 4 |
| 2 | everything-claude-code | 1524n/2126e/16L | ✅ | ✅ | 25（6/5/4/5/5） | 6 |
| 3 | ECC | 1836n/2770e/16L | ✅ | ✅ | 25（6/5/4/4/6） | 5 |
| 4 | hermes-agent | 4329n/7720e/16L | ✅ | ✅ | 23（7/4/3/4/5） | 6 |
| 5 | opencode (sst) | 2473n/6501e/15L | ✅ | ✅ | 22（6/5/3/3/5） | 5 |
| 6 | opencode (anomalyco fork) | 3688n/8395e/16L | ✅ | ✅ | 22（6/4/3/4/5） | 6 |
| 7 | firecrawl | 3135n/7400e/16L | ✅ | ✅ | 25（6/5/4/4/6） | 9 |
| 8 | ponytail | 184n/307e/12L | ✅ | ✅ | 18（5/3/3/3/4） | 4 |
| 9 | AutoGPT | 6285n/14331e/16L | ✅ | ✅ | 25（6/5/4/4/6） | 4 |
| 10 | prompts.chat | 2176n/5025e/16L | ✅ | ✅ | 25（6/5/4/4/6） | 5 |
| 11 | claude-code (官方 mods 仓) | 1486n/2851e/16L | ✅ | ✅ | 25（6/5/4/4/6） | 7 |
| 12 | tensorflow | 7921n/22286e/16L | ✅ | ✅ | 22（6/5/3/3/5） | 6 |
| 13 | claw-code（采纳线：图谱/onboard/explain=f22 线 11-22，本线 11-23 抽验+能力卡） | 1880n/3041e/16L | ✅ | ✅ | 29（7/6/5/5/7） | 6 |

## 跨仓复现模式（频次统计框架）

**≥2 仓复现即升格入此表；3+ 仓复现考虑蒸馏 skill。**

| 模式 | 仓证 | 频次 | 备注 |
|---|---|---|---|
| **Date 月份 0 基陷阱**（Date.UTC(m, d) 的 m 从 0 数） | openclaw e2（Sonnet 5 价格九月切换）+ecc a6 正样本（session-manager round-trip 校验） | 2 | 一正一反同源：JS Date API 的跨语言直觉地雷 |
| **tree-sitter 导出识别盲区**（CJS module.exports 全盲/闭集词表） | openclaw（巨型 handlers 分派表 fn=0）+ecc（CJS module.exports exports=0） | 2 | understand 流水线派发模板 SPECIAL 条款常客；C/C++ 七类盲区（UCCL e1）同族 |
| **文档宣称 vs 实现差集审计法** | ecc d2（三源清单：帮助文本/注释/SKILL.md vs 代码）+openclaw（persist 在 delivery 前反直觉）+claw-code（e3：embed.rs:31 注释"1536 dims" vs :104 `DIM=16`；main.rs:12704 起中文注释） | **3（升格）** | 候选方法论 skill：宣称-实现差集审计；注释也是"宣称"的一种 |
| **复制粘贴适配器的漂移维护债** | ecc a1（codebuddy/cursor 四行差异）+ecc 镜像漂移（fal 参数两代并存） | 2（同仓两形态） | 跨仓观察中 |
| **计数口径差家族**（全文件 vs 单函数行数/宣传数 vs 实测数/多源口径打架） | openclaw e4+ecc（181/156/142 三口径）+ECC（"83 独有"实 82+x-api/4 倍实 2.5/7 命令实 6/VALID_EVENTS 18 非 17/healthcare manifest-ignore 分裂） +claw-code（e7：内建工具"12 个"实 55 条 ToolSpec——863 行÷12 密度异常即复查信号；claw-rag 注释 1536 维 vs `DIM=16`；"七件挂 ReadOnly"实 8） | **4（升格）** | **skill 候选：数字口径现场计数审计法**（awk/wc/python 现场实证+sed 切片丢首行坑+多源对账+结构化计数 `grep -c 'name:'`/数 match 臂）——ECC explain 组1 十处+组2 七处+能力卡四处修正实证；claw-code 三处由采纳线抽验核出 |
| **假匹配拦截家族**（名字命中≠引用：commit 示例/GitHub URL/仓库名/清单数据值/指引文本/环境变量） | ecc（ecc-tools 技能目录/VERSION 环境变量/XDG 运行时）+ECC（五例拦截+消费链实证法）+claw-code（d4：五个 crate 各有 `src/lib.rs`，"纠错"按行号查了 `commands/` 那份判回执不可复现，真身在 `tools/src/lib.rs:1270`；`GIT_TOOLS` 常量名 grep 零命中≠功能不存在，真名是 PascalCase spec） | **3（升格）** | 甄别条款：`default_prompt $skill` 调用语/install 委托/读写调用才是真链；**纠错须双向验证+写明被查文件全路径**（枚举同名文件→逐候选核内容→grep 模式的命名风格）；skill 候选（claw-code 9/10 #6） |
| **跨 harness/镜像副本世代差**（.agents/.claude/.cursor 多副本漂移） | ecc（镜像 md5 漂移 10+2）+ECC（442 行 diff 28 行/mle-workflow 仅 1 行——系统性） | 2 | related 锚定 canonical 树+languageNotes 记漂移 |
| **复制粘贴副本族量化**（私有 parseArgs/runCommand 语义分叉） | ecc（codebuddy/cursor 四行差异）+ECC（parseArgs 32 文件/runCommand 6 处 null vs throw） | 2 | 公共库存在未被复用=组织记忆失效信号 |
| **前缀错位 config:/file: 手术回补**（同文件被不同批建为不同前缀节点，边端点错配悬空） | ecc（eslint.config.js）+hermes（pyproject.toml） | 2 | merge drop 归因先查前缀错位再判真缺失 |
| **LLM 容错两件套**（402 自动降级链+401 OAuth 四步恢复+needs_reauth 防幻觉） | hermes（auxiliary_client/mcp_oauth_manager） | 1 | 9/10 直列——待第二仓复现 |
| **持久层防 LLM 捏造**（HallucinatedCardsError 拒绝幻觉 ID） | hermes（kanban_db.py:3058） | 1 | 9/10 直列——agent 写数据库场景通用 |
| **死资产三重判定法**（零 import+权限名/引用残留+硬编码外部路径化石） | opencode（copilot-gpt-5/plan-enter 四处残留/aidencline 路径）+hermes（kanban daemon 留壳）+ecc（镜像漂移）+claw-code（e2：runtime/Cargo.toml:11 声明 plugins path 依赖、源码 `plugins::` 零引用；test_isolation.rs 零消费；`#[allow(dead_code)]` truncate_index） | **4（升格）** | 零消费判定+残留痕迹+路径化石三重证据链；Rust 变体=清单声明面 vs 源码引用面差集 |
| **硬编码开发者路径化石**（拷贝模板未清理/配置残留） | opencode（/Users/aidencline+/home/thdxr 两处）+anomalyco fork（同两处渡十周海被继承） | 2 | fork 继承链放大化石寿命——安全卫生检查项 |
| **TS workspace 包名 scanner 全盲**（@scope/* 桶导出 imports 解析失败） | openclaw（967 文件 1 边）+sst opencode（427 条补）+anomalyco（691/1286 非空但 @opencode-ai=0——2/159 极端值） | **3（升格）** | **skill 候选：TS monorepo workspace exports 映射 AST 重扫**（package.json exports named/wildcard 双试+`'.'+rest` 差点陷阱+@/ 别名）——AST 唯一可靠来源三仓实证 |
| **死资产 fork 继承链**（上游化石渡海进 fork） | sst→anomalyco（四枚全中：copilot-gpt-5/plan-reminder/plan-enter/dfdf） | 2 仓 | fork 审计先抄上游死资产清单 |
| **宣传/文档/实测三口径**（README 徽章 vs INSTALL 文档 vs 现场枚举） | firecrawl（redis 三重叙事脱节）+ponytail（宿主 20 vs 29 vs 26） | 2 | 可复核枚举为准——README 徽章是营销口径 |
| **机器锁 vs 纯约定治理配比**（内容风险分级：字节锁/版本锁/无锁） | ponytail（规则字节锁+版本七锁+i18n 无锁对照）+firecrawl（GHSA 钉版+12h 冷却） | 2 | canonical 三档锁分级 9/10 候选 |
| **WIP 定性三分法**（纯注释零语义/有实差/import 被删不可导入——git diff 定量+AST 终审） | AutoGPT（161 修改 9674+/3794-→"汉化带"误判 fork 血统的修正链） | 1 | 9/10 直列——克隆仓必做第一步 |
| **上游真 bug 正误对照锚**（同文件正确写法 vs 错误写法坐实） | AutoGPT（watchdog :34 vs :60）+opencode sst（authorization alternatives 注释钉版） | 2 | 同文件对照=最强证据形态 |
| **声明-消费差集审计法**（配置声明 vs 实际消费——yml model/DO NOT EDIT 无命令族） | prompts.chat（六 yml `.model` 零消费+三 DO NOT EDIT 无再生命令）+ecc（SKILL.md 三步流 vs 零提取）+hermes（文档 Draft vs 已实现）+claw-code（Cargo 依赖声明 vs 源码引用 e2；`__all__`/re-export 面差集见 d2） | **4（升格）** | **skill 候选已直列**（prompts.chat 9/10）——grep 声明面+grep 消费面+差集定性 |
| **数据集双形态漂移**（md 折叠块 vs csv 导出条目数） | prompts.chat（2960 vs 2925）+ECC（磁带两代命名 45 枚） | 2 | 导出管线丢条目检测 |
| **两说必有一错真值仲裁**（多源口径冲突→以实现侧三处一致为准） | claude-code（ralph 状态路径 setup 三处 vs help 两处）+AutoGPT（LlmModel 101 vs 108 宽窄口径） | 2 | 实现侧多数一致=真值启发式 |
| **生成残留/泄漏甄别**（围栏配平+会话尾句+双重陈旧计数） | claude-code（三连围栏+"all 6 skills"实 7） | 1 | 9/10 直列——LLM 生成资产质检 |
| **docstring 误写甄别**（模块 docstring 与函数名交叉验证） | tensorflow（take 写 skip+directed_interleave 写 shuffle 双例） | 1 | 大仓 API 文档质检法 |
| **别名链真身追溯**（N 行壳→re-export→真定义文件） | tensorflow（def_function 28 行→polymorphic_function:453）+opencode sst（门面 re-export→真实定义）+hermes（Layer shim→legacy_tf_layers）+claw-code（d2：`api::ApiClient` 是 AnthropicClient 别名 lib.rs:22≠runtime 的 ApiClient trait；PluginManager 双定义=Registry 纯转发 L1169-1174） | **4（升格）** | **skill 候选：壳文件识别三步法**（行数<50+单一 re-export+grep 全仓消费） |
| **import 别名 vs 文件名歧义**（training_lib 是别名非文件——按名搜必扑空） | tensorflow（training_lib/training_v1 双向别名） | 1 | 搜索前先判别名 |
| **门面/barrel 高入度≠逻辑汇聚**（图谱中心性落在转发壳上，读图须沿壳下钻真身） | tensorflow（a3：pybind 壳与真身分离）+claw-code（d5/a1：11 crate barrel `lib.rs` 高入度指纹） | 2 | 图谱分析/layers 归层的校正规则；第三仓复现→进图谱分析工具 |

## 待观察（1 仓出现，等待复现）

- fail-closed 能力树合同闸（openclaw d1，9/10 直列）
- fd3 凭据传输+HMAC 指纹+零填充销毁（openclaw a7，9/10 直列）
- LLM 判卷骨架 `claude -p` 四步（ecc c1，9/10 直列）
- stream-json tool_use/tool_result 双流配对（ecc c2，9/10 直列）
- 唯一活口径文件模式（WORKING-CONTEXT Current Truth，ecc d1）
- TS Compiler API AST 重扫+NodeNext .js→.ts 映射（openclaw c1/c2，流水线资产）
- 环境能力探测即契约（claw-code a3，9/10 直列——探针逐字跑真实启动参数，`UNSHARE_MAPPING_CANDIDATES`）
- agent 工具权限三闸+无 IO 执法器（claw-code a4+e6，9/10 直列——与 REA 06 册对读）
- LLM 服务 mock parity：请求正文自描述场景路由（claw-code c1，9/10 直列——零 API 烧钱回归）
- agent 会话存储 JSONL 追加+轮转+原子快照（claw-code a6，9/10 直列——与 REA 10 册对读）
- 契约收窄+指引式拒绝（claw-code b1+b2，9/10 直列——"认布局、拒字段"）
- 增量幂等 ingest 三件套（claw-code b6，8/10 留档）、配置五层固定序深合并（b4，8/10）、移植未完成态诚实标注（d1，8/10，半反例）

## 统计口径

- 条数按 CAPABILITY.md 实际落条计；频次按"仓数"计（同仓多形态不重复计仓）
- 9/10 直列总数：13 仓合计 73 条（4+6+5+6+5+6+9+4+4+5+7+6+6）；首版时仅 openclaw 4+ecc 6=10 条
- 升格规则：频次≥2 入跨仓表；频次≥3 且配方完整 → 蒸馏 skill 候选（进各仓 SKILL-CANDIDATES 落点）
