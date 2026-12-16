# 讲透 AutoGPT（队列 driver #9 · 2026-11-21）

> Significant-Gravitas/AutoGPT @ef477ae4（2026-04-09）+161 未提交 WIP · 187819★ · 自主 agent 平台双代（block 图平台+classic 经典）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 2611→1464 文件（frontend 1343 Next.js+direct_benchmark 114+.github 裁掉留待增补轮） | `.understandignore` |
| prepare | ✅ 70 批/1464 文件 | batches.json |
| 批分析 | ✅ 21 组 worker 零事故 | 70 批产物 |
| merge | ✅ 6285n/14331e 零 drop+recovery 107（**队列最大图谱**） | assembled-graph.json |
| layers/tour | ✅ 16 层/16 步/1610 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 1464@ef477ae4 | knowledge-graph.json |
| onboarding | ✅ 8 节 12553 字符/68 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 55414 字符/566 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 25 条（a6/b5/c4/d4/e6）+9/10 直列 4 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单（精选）

1. **⚠️ 本地工作树 161 个未提交修改（最高优先级警示）**："汉化带"实为本地增补（9674+/3794-），非上游 fork 血统——AST 终审：138 纯注释+23 实差+**14 个文件 import 被删但仍在用（本地不可导入）**；copilot 目录零 WIP 同基线
2. **watchdog.py 上游真 bug**：`:60 self.big_brain = True` 设错对象（组件属性非 config），`:34` 正确写法同文件对照——"切 SMART_LLM 重想"上游从未生效
3. **creds_manager 双同名类**：`:98` 中文副本是被 `:606` 英文原版覆盖的死代码（HEAD 仅 372 行单类——WIP 注入形态）
4. **scanner 双盲区**：跨包根三映射（autogpt/forge/backend）191 条+假边五型谱系（SDK 自环/TYPE_CHECKING/stdlib 撞名四域/外部包同名/init 双解析）
5. twitter DM 两文件整文件注释僵尸（228/228+177/177 行）；forge Dockerfile 双损（COPY 不存在+CMD 错路径）；AGENTS.md:69 ticket 粘贴残句；6 个 .j2 死模板拖活依赖
6. 口径修正族：compose 19 非 20/Copilot 工具 38 非 76/OAuth 44/8/Sheets Block 36 非 41/frontend 1343 非 991/孤儿快照 13 非 4（git 考古 #10039/#10215）/GPT_3_MODEL 实指 gpt-4o-mini
7. LICENSE 双许可（platform=PolyForm Shield/classic=MIT）且 LICENSE:16-17 引用路径已不存在（滞后）

## 深读发现精选

- **AgentMeta 元类自动拓扑装配组件**（base.py:113-120）+run_pipeline 双层重试耗尽静默回滚
- **子代理预算三件套**：max_subtasks=3+file-ref 1M chars+压缩阶梯（execution_context WIP）
- **多套迁移体系分离**：业务 prisma migrate（Dockerfile COPY）vs Supabase infra DDL（compose 挂载）不发跨体系 related
- keysmith Scrypt 双轨验证+zset 滑窗限流+SDKAwareHandlersDict 开放注册表
- prompt 博物馆：7 策略工厂三处注册（original 活化石层）
