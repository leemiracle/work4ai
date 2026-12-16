# 讲透 SkillEvaluator（NVIDIA）

> NVIDIA SkillEvaluator——**技能评测框架（三层评测哲学）**：Tier1 静态验证 22 件（零 LLM）→Tier2 语义去重（embedding+deduplication）→Tier3 Harbor 双臂沙箱实评（**四巨文件**：templates/eval.py 9227 行容器内副本+collector 7087+adapter 6712+runner 5708+eval_core/checks 5907）+cli.py 3305 行 26 惰性导入+报告四格式+Streamlit 仪表盘+OSS 边界防护+五步发布溯源。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**1172n/1870e/15 层/14 步 tour**，双 validate 0/0，fingerprints 453@d9fa4b40 |
| onboarding | ✅ 2026-11-17 | `onboarding/ONBOARDING.md`（8 节 6984 字不计空格，60 锚） |
| explain 12 篇 | ✅ 2026-11-17 | `explain/01-12` 合计 **61918 字符**（双组 349 锚；组 1 死于终抛光期产物全落盘主会话直验通过——六节 12/12） |

## 战况（28 批 44 件，跨 1308×2+冻结窗 SIGSTOP 零损失）

453 文件 imports 452 条 1:1 全对账；五巨文件按 docstring+AST 结构真读；cli.py 26 惰性导入 AST_EXTRA 捕获为 depends_on；4 条 pipeline 三段 ID"悬空"系校验脚本误判（step 节点实存）。

## 甄别精选（源码级实证）

1. **templates/eval.py（9227 行）是容器内副本，与宿主 eval_core 逐字节同步**——Harbor 双臂的物理形态
2. **三层评测哲学**：Tier1 零 LLM 静态 →Tier2 付费嵌入+语义去重 →Tier3 沙箱实评；测试目录三面镜像 src 分层（`_structured` 后缀命名学）
3. 参考技能五件"标样兼范本"双职+`expected_script: null` 的诚实设计（不预设脚手架答案）
4. **OSS 边界防护**：11 条 DENY_RULES+AST/shell 反混淆双引擎+锚点级过期白名单（check_oss_boundary.py:122）
5. ReporterBase 原子写盘+双评估取保守（四格式一致性）；Streamlit 回环锁定+lift 配对严格性（never_activated→inconclusive）
6. 五步发布溯源链（publication_identity.py:33 算法名入摘要的不动点性质）；词法遍历铁律
7. provider_config 872 行 LLM 判定层；模型目录（model_catalog）

## 分层速览（15 层，453 文件节点）

治理文档(43) → 构建与边界(12) → CLI(12) → 数据模型契约(23) → 安全基座(10) → Tier1(22) → Tier2(13) → LLM 判定(15) → Tier3 引擎(20) → Harbor 沙箱(29) → 参考技能(19) → 报告仪表盘(17) → 测试×3(57/67/94)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 冻结窗恢复夜战）*
