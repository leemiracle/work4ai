# 讲透 claude-code（队列 driver #11 · 2026-11-21）

> anthropics/claude-code @2282079d（2026-09-29）· 153878★ · 官方 mods/插件生态仓（四 mod+13 插件 marketplace）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 两轮 1406→1095 文件（tests/fixtures/telemetry tests 裁掉；四 mod 全官方核心不可再裁） | `.understandignore` |
| prepare | ✅ 81 批/1095 文件 | batches.json |
| 批分析 | ✅ 22 组 worker 零事故 | 81 批产物 |
| merge | ✅ 1486n/2851e 零 drop | assembled-graph.json |
| layers/tour | ✅ 16 层/15 步/1096 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 1095@2282079d | knowledge-graph.json |
| onboarding | ✅ 8 节 11124 字符/112 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 62526 字符/523 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 25 条（a6/b5/c4/d4/e6）+**9/10 直列 7（并列最多）** | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单（精选）

1. **README "5 parallel Sonnet agents" 双重勘误**：实为 4 并行（2 Sonnet+2 Opus）+3 前置（feature-dev.md:41/78/106 实证）
2. **状态文件路径两说**：真值 `.claude/ralph-loop.local.md`（setup:140/stop-hook:13/cancel:3 三处一致）vs help.md:49/69 错说带双点
3. plugin-dev 是 13 插件唯一无 `.claude-plugin/plugin.json` 仍被收录——违反自家 plugins/README.md:66-70 Contributing 第 3 条
4. sec-default docstring 三重陈旧："two Haiku analyses"→实 claude-opus-4-7（llm.py:64）+第二分析 disabled（:1860）+dual_or 默认关（llm.py:537）
5. create-plugin "all 7 phases" 口径错（实八 Phase）；commit-push-pr 双拷贝 diff 仅一行空行；两代 code-reviewer（sonnet/red 五档置信度 vs opus/green 区间制）
6. **生成残留三连**：三个 agent 文件各一个孤立 ``` 围栏（:174/:182/:182）+plugin-validator 尾部会话告别语泄漏（"Excellent work!...all 6 skills"——双重陈旧：技能数实为 7）
7. **NodeNext 双盲区实测 882 `.js` 后缀导入+425 `from '.'` 自引用**→图谱 301 条 depends_on 补录（grep 一行可复现）
8. 流水线自身实录：**cat -n 跨文件连续编号致 9 错锚**（grep 独立校准修正）/Write 含 `..` 报成功未落盘（batch-62 首写丢失）

## 深读发现精选

- **Stop 钩子 decision:block 实现会话内 while-true**（stop-hook.sh:167-174 原始 prompt 回喂——ralph 循环核心机制）
- **「一常量一文件」极粒度纯函数层**+X/X.ts+index.ts barrel+自引用 default 三件套=mods 系统性规范
- **BackendProbe「null 不治理」VCS 扩展点协议**（第三方 git 后端接入点）
- **sanitize-line Unicode 三属性正则**（\p{Cc}\p{Cf}\p{Default_Ignorable}——bidi 攻击防护核心闸）
- **「读代理写主线」工具白名单隔离**（三 agent 全只读——explorer/architect/reviewer 编排）
- OIDC Workload Identity 四 vars 零静态凭据；hookify 手写 YAML 子集解析器（零 PyYAML）
- claude-code.d.ts 13186 行=CC 2.1.277 插件 API 权威声明（declare module 根）
