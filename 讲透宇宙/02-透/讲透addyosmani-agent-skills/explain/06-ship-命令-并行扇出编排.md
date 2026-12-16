# explain 06 · .claude/commands/ship.md——并行扇出编排

## 角色定位
.claude/commands/ship.md（72 行，7 个 slash 命令中最长）是三层编排宪法的活教材：它把 `/ship` 定义为 **fan-out orchestrator**（ship.md:5），在一个 assistant turn 里并发派出三个专家 persona、回收报告后在主上下文合并出 GO/NO-GO 裁决——AGENTS.md:78 唯一背书的多 persona 编排模式（"parallel fan-out with a merge step — used by `/ship`"）在此完整落地。它是"Commands=when/编排层"的极致样本。

## 内部结构
三阶段：**Phase A 并行扇出**（ship.md:9-27）——明确要求"Issue all three Agent tool calls in a single assistant turn so they execute in parallel — sequential calls defeat the purpose of this command"，依次派 code-reviewer（五轴评审：correctness/readability/architecture/security/performance，输出标准评审模板）、security-auditor（OWASP Top 10+secrets 处理+auth/authz+依赖 CVE，输出标准审计报告）、test-engineer（覆盖缺口四象限：happy path/edge cases/error paths/concurrency，输出覆盖分析）；无 Agent 工具的环境降级为顺序调用但"treat their outputs as if returned in parallel — the merge phase still works"（ship.md:19）。**Phase B 合并**（ship.md:28-37）——主 agent（非子 persona）聚合六域：Code Quality（reviewer 的 Critical/Important+失败测试/lint/build，跨评审者去重）、Security（auditor 的 Critical/High 直升 launch blocker，与 reviewer 安全轴交叉引用）、Performance（reviewer 性能轴+Core Web Vitals 核对）、Accessibility（无 persona 覆盖，主 agent 直接管或调 accessibility checklist）、Infrastructure（env vars/migrations/monitoring/feature flags）、Documentation（README/ADR/changelog）。**Phase C 裁决**（ship.md:39-64，回滚三要素模板 :55-58）——固定输出模板：Ship Decision: GO|NO-GO + Blockers + Recommended fixes + Acknowledged risks + **Rollback plan（触发条件/回滚步骤/RTO 三要素）**+三份完整报告附录。

## 外部连接
depends_on 三 persona（agents/code-reviewer.md、agents/security-auditor.md、agents/test-engineer.md）与 shipping-and-launch 技能（ship.md:5 首行 "Invoke the agent-skills:shipping-and-launch skill"）；related 到 references/orchestration-patterns.md（编排模式权威目录，AGENTS.md:80 与 ship.md:24 双双指向它）。Gemini 镜像 .gemini/commands/ship.toml 内容逐字对应且同样 related 到该 patterns 文档——双方言共享同一编排语义。

## 数据流
用户敲 /ship → 主 agent 读本命令+shipping-and-launch 技能 → 单 turn 三发 Agent 调用（各 persona 独立上下文窗口，只回报告不回过程，ship.md:23 "Each subagent gets its own context window and returns only its report"）→ 三报告回主上下文 → 六域合并去重 → GO/NO-GO+回滚计划一次成型。persona 间零共享状态、零顺序依赖——ship.md:7 "The personas operate independently — no shared state, no ordering — which is what makes parallel execution safe and useful here"。

## 设计决策
①**并行是硬约束不是优化**——Rules 第 1 条 "The three Phase A personas run in parallel — never sequentially"（ship.md:68）；②**persona 不互调、主上下文合并**（ship.md:69）——呼应 AGENTS.md:76 宪法与子代理不可嵌套的平台限制；③**回滚计划先于 GO**（ship.md:70 "The rollback plan is mandatory before any GO decision"）——把"能不能撤"变成"能不能上"的前置条件；④**Critical 发现默认 NO-GO**（ship.md:71）除非用户显式接受风险——把推翻裁决的成本交还给人类；⑤**扇出豁免条件极苛**（ship.md:72）：改动≤2 文件且 diff<50 行且不碰 auth/支付/数据访问/配置环境变量，三者同时成立才可跳——"when the blast radius is non-trivial, run the parallel review even if the diff looks small"；⑥**本地覆盖优先**（ship.md:26）：用户 .claude/agents/ 或 ~/.claude/agents/ 下的同名 persona 自动压过插件版，"plugin subagents sit at the bottom of Claude Code's scope priority table, so user-level definitions win by design"——开放定制而非锁死。

## 新人提示
看懂 ship.md 就看懂了本库对"编排"的全部立场：入口命令可以很薄，薄的命令+并行的专家+一个诚实的合并者。迁移这套模式时三件事别丢：单 turn 并发（否则扇出白改）、merge 必须回主上下文（persona 没有全局视野）、回滚计划强制（没有回滚方案的 GO 是赌注不是决策）。对照 .gemini/commands/ship.toml 可见跨方言移植策略：prompt 语义逐字保留、只换信封格式（toml 的 prompt 字符串块）——这也是全库 7 对命令镜像的统一做法，唯独 plan/planning 一对文件名漂移导致两平台命令名不同。
