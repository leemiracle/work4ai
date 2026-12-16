# 06 · hooks 与 CI 域——354 行调度表、27 脚本运行时与自包含校验器

## 一、角色定位

hooks 是 ECC 从"配置聚合"升级为"运行时系统"的事件面：`hooks/hooks.json`（354 行）按 7 类事件调度 28 条命令、去重引用 27 个脚本（scripts/hooks/ 共 48 个实现文件）；Claude Code v2.1+ 自动加载插件根的该文件（README.md:973 钉版，勿拷进 settings.json）。CI 域（scripts/ci/ 13 校验器）是契约守门人，挂 package.json:348 test 链。本篇讲清"调度表→bootstrap→分发器→实现脚本"四级链路与 CI 自包含实证。

## 二、内部结构

### 2.1 hooks.json 总表：7 类 28 条 27 脚本

事件分布实测：PreToolUse 8/PostToolUse 10/Stop 6/PreCompact 1/SessionStart 1/PostToolUseFailure 1/SessionEnd 1=28 条命令，去重脚本 27 个。每条带语义化 id（hooks.json:14 `pre:bash:dispatcher`、:272 `stop:format-typecheck`、:296 `stop:session-end`…），Stop 六条=format-typecheck/check-console-log/session-end/evaluate-session/cost-tracker/desktop-notify——收尾面（格式类型检查/console 清理/会话落盘/评估/成本/通知）。

### 2.2 inline 命令两形态与改名兼容

每条 command 都是内嵌 `node -e` 脚本，实测两种形态：

1. **bootstrap 注入式**（hooks.json:10 Bash matcher、:228 post:ecc-metrics-bridge）：inline 只做插件根探测——枚举 `~/.claude` 下两代安装位 `['ecc'],['ecc@ecc'],['marketplaces','ecc']` 与旧代 `['everything-claude-code']…`，再扫 `plugins/cache/{ecc,everything-claude-code}` 缓存，找到含 scripts/lib/utils.js 者设 CLAUDE_PLUGIN_ROOT，argv 注入 plugin-hook-bootstrap.js 再分发（如 pre-bash-dispatcher.js）。这是改名史第三处证据（01 篇）。
2. **完整自包含式**（hooks.json:267/:279/:290 的 Stop 三条）：inline 自带全套根解析+spawnSync 调 run-with-flags.js（带 `[Stop] ERROR/WARNING` 兜底），约 2KB——姊妹仓勘误#2"bash `!` history expansion 只修 SessionStart、Stop 6+SessionEnd 1 仍 inline"在 v2 依旧成立：Stop 三条还是 2KB 级 inline，只是换成自包含写法。

**run-with-flags.js 是统一 runner**：两形态最终都 spawn 它执行真脚本，首参=hook id、次参=脚本路径、末参=档位（`minimal,standard,strict` 三档，hooks.json:228/:267）——同一 hook 按安装 profile 决定执行强度。

### 2.3 分发器与代表脚本

pre-bash-dispatcher.js 仅 24 行：stdin 读入（1MB 上限 :7-14）→ `runPreBash(raw)`（真逻辑在 bash-hook-dispatcher.js）→ stderr/stdout/exitCode 透传。plugin-hook-bootstrap.js（188 行）提供跨平台根归一（:35）与 spawnNode/spawnShell 双通道（:86/:103，都注入 CLAUDE_PLUGIN_ROOT）。质量门代表：block-no-verify.js（546 行拦 `--no-verify`）、gateguard-fact-force.js（971 行，hooks.json:96，强制"先调查后动手"）。

### 2.4 memory-persistence：参考契约 5 脚本

`hooks/memory-persistence/hooks.json`（47 行）：:2 自述 "**Reference** lifecycle hook definitions... **The production hook graph is hooks/hooks.json**"——记忆持久化生命周期的**参考文档非生产配置**。6 事件条目引用 **5 个脚本**（:7 session-start-bootstrap、:14 pre-compact、:21/:28 observe-runner 双挂、:35 session-activity-tracker、:42 session-end），全在主表 27 脚本集内。审计口径在 harness-audit.js:526-553（Memory Persistence 类目三检查：目录 :530、start/end 脚本 :533、continuous-learning-v2 技能 :546）——README.md:120 的宣传由这套背书。

### 2.5 CI 域：13 校验器自包含

scripts/ci/ 13 文件：check-unicode-safety/validate-agents/validate-commands/validate-rules/validate-skills/validate-hooks/validate-install-manifests/validate-no-personal-paths/catalog/generate-command-registry/scan-supply-chain-iocs/supply-chain-advisory-sources/validate-workflow-security。test 链（package.json:348）串联 8 校验器+catalog:check+command-registry:check+tests/run-all.js。**自包含实证**：grep 全域非内置 require 仅 3 处——validate-hooks.js:8 `vm`（内置）+:9 Ajv、validate-install-manifests.js:10 Ajv（npm 包）；**对项目内 lib 的 require 为零**——校验器不依赖 scripts/lib，各自读文件自带逻辑。

validate-hooks.js（239 行）三段式：:13-14 指向 hooks/hooks.json 与 schemas/hooks.schema.json；:127-140 Ajv schema 校验；:143 起事件白名单（:15-32 **VALID_EVENTS 18 种**全集，含本仓未用的 UserPromptSubmit/WorktreeCreate 等）+ type 白名单（:34 command/http/prompt/agent）+ :79 用 `vm.Script` 把 command 里 `node -e "..."` 的 inline JS 解转义后**语法编译检查**——CI 阶段静态保证每条 hook 可解析，是对 2.2 节 inline 脆弱性的直接补偿。

## 三、外部连接

- 上游 Claude Code：v2.1+ 自动加载 hooks/hooks.json（README.md:973），18 种事件全集以 validate-hooks.js:15-32 为仓内权威口径。
- 下游 SQLite：ecc-metrics-bridge/ecc-context-monitor/session-activity-tracker 等遥测脚本把 hook 事件写入 state-store（ecc2 Rust 侧同库，03 篇）。
- CI 链与安装器联动：validate-install-manifests.js:16-18 加载三张 install schema（04 篇），Ajv 是 ci 域唯一外部依赖。
- harness-audit 的 Memory Persistence 类目（harness-audit.js:11/:526-553）消费本域脚本存在性做评分。

## 四、数据流

```
Claude Code 事件 (7 类) → hooks/hooks.json 匹配 (28 条)
  → command: node -e 根探测(CLAUDE_PLUGIN_ROOT→~/.claude→plugins/{ecc|everything-claude-code})
     形态A: 注入 plugin-hook-bootstrap.js → 目标脚本
     形态B: 自包含 spawnSync run-with-flags.js <id> <script> <flags 三档>
  → 实现脚本(48 个): 读 stdin JSON → 检查/拦截(exit 2)/透传 → 遥测写 state-store
CI: npm test(package.json:348) → validate-hooks.js 三关(schema:127/白名单:143/vm:79)
```

## 五、设计决策

1. **调度表集中+实现分散**：354 行 hooks.json 是唯一注册点（validate-hooks 把关），48 个实现脚本自由增删不碰表——注册与实现分离。
2. **双代路径探测内联**：兼容层塞进每条 command 的 node -e（hooks.json:10/:267）——代价是每条膨胀 2KB 且姊妹仓已证有 bash `!` 展开事故史，收益是零外部依赖任意安装形态可用；v2 用 vm 语法检查（validate-hooks.js:79）补偿。
3. **run-with-flags 三档**：同一 hook 按安装 profile 决定强度。
4. **memory-persistence 参考件与生产表分离**（hooks/memory-persistence/hooks.json:2 自述）：声明哪份是权威，避免两份配置漂移。
5. **CI 零项目内依赖**：13 校验器不 require scripts/lib（实测零引用，仅 2 Ajv+1 vm）——校验器与被校验物解耦。
6. **事件白名单超集**：VALID_EVENTS 18 种覆盖未用事件，挡拼写错误又留扩展。

## 六、新人提示

1. 加 hook 四步：scripts/hooks/ 写实现 → hooks/hooks.json 对应事件加条目（照抄任一 bootstrap 式 command 改目标脚本名）→ 跑 `node scripts/ci/validate-hooks.js`（schema+白名单+vm 三关）→ 实测 stdin 喂样例 JSON。别学 Stop 三条的自包含式（长且难维护），用 bootstrap 式。
2. 调试单条 hook：手动 `echo '{"tool_name":"Bash",...}' | node scripts/hooks/pre-bash-dispatcher.js`，看 exitCode（2=block）与 stderr。
3. inline command 改动必过 vm 检查（validate-hooks.js:79 只验语法不验逻辑）——逻辑错误 CI 抓不住，本地喂 stdin 是唯一防线。
4. 档位不生效先查 run-with-flags 的 flags 参数是否含当前安装档（hooks.json 里是硬编码字符串如 `standard,strict`）。
5. memory-persistence/hooks.json 是参考件（:2 自述），改记忆持久化行为要改主表+脚本，别只改参考件。
6. 找"某事件有哪些 hook"用 hooks.json 的 id 前缀检索（pre:/post:/stop:/session:），语义前缀就是索引。
