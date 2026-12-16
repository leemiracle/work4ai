# explain 05 · skills/using-agent-skills/SKILL.md——元技能路由器

## 角色定位
skills/using-agent-skills/SKILL.md（186 行）是全库路由中枢：被 SessionStart hook 注入每个会话后，它回答"这个任务该用哪个技能"。图谱中它有 **22 条 related 边**指向其余全部技能（全图最大出度之一），还有 README.md/CONTRIBUTING.md/plugin.json/命令文件多条入边——入库即在场，零发现成本。frontmatter description 自我声明（using-agent-skills/SKILL.md:3）："This is the meta-skill that governs how all other skills are discovered and invoked."

## 内部结构
五大块：①**Skill Discovery ASCII 流程图**（using-agent-skills/SKILL.md:12-41）——按任务形态分流 22 问："不知道要什么→interview-me"、"有粗概念要变体→idea-refine"、"新项目→spec-driven-development"、"有 spec 要任务→planning-and-task-breakdown"、"实现中→incremental-implementation"（下分 UI/API/上下文/文档核验/高风险五支）……直到"提交→git-workflow"、"CI/CD→ci-cd"、"弃用迁移→deprecation"、"写文档→documentation"、"上线→shipping-and-launch"；②**Core Operating Behaviors 六条**（using-agent-skills/SKILL.md:43-110）：Surface Assumptions（:47-59 显式列假设模板+"Correct me now or I'll proceed with these"，"最常见失败模式是揣着错误假设狂奔"）、Manage Confusion Actively（:61-71 遇矛盾四步：STOP→命名困惑→给 tradeoff→等裁决，坏例" silently picking one interpretation"好例"I see X in the spec but Y in the code"）、Push Back When Warranted（:73-82 "You are not a yes-machine"，谄媚是失败模式，量化反对——"this adds ~200ms latency"而非"this might be slower"）、Enforce Simplicity（:84-93 "If you build 1000 lines and 100 would suffice, you have failed"）、Maintain Scope Discipline（:95-106 五条 Do NOT——不清未知注释/不顺手清理/不侧翼重构/不擅自删码/不加规格外功能，"surgical precision, not unsolicited renovation"）、Verify Don't Assume（:108-110 "Seems right is never sufficient"——必须有测试/构建/运行时数据证据）；③十条 Failure Modes（:112-125）；④四条 Skill Rules（:127-135，"Skills are workflows, not suggestions. Follow the steps in order. Don't skip verification steps."）；⑤15 步 Lifecycle Sequence（:137-157）+Quick Reference 表（:161-187，Phase×Skill×一句话 22 行）。

## 外部连接
出边 22 条 related 全覆盖 lifecycle 技能；入边来自 README.md（documents）、CONTRIBUTING.md、plugin.json（插件 skills 目录声明）、hooks/session-start.sh（depends_on 注入链）。idea-refine 虽在校验器豁免名单（legacy 节结构，validate-skills.js:48），但仍被本元技能正常引用——豁免只免节检查，不免被路由。spec-driven-development 有自己的下游三角（related 到 context-engineering/incremental-implementation/test-driven-development），路由器把流量送进去后由技能间边接力完成链式传递。

## 数据流
任务到达 → agent 对照流程图问句分流（:14 "identify the development phase and apply the corresponding skill"）→ 命中技能加载 SKILL.md 全文 → 执行期间六条操作行为全程在场合（跨技能常驻约束）→ 多技能串联（:133 示例完整链：idea-refine→spec→planning→incremental→TDD→review→simplify→ship）→ 复杂度守恒：bugfix 只需 debugging→TDD→review 三步（:159 "Not every task needs every skill"）；拿不准就先写 spec（:134-135 Rule 4）。

## 设计决策
①**流程图用问句而非关键词**——"Don't know what you want yet?"（:19）比正则触发更贴近任务语义，给 agent 明确自省锚点；②**六条行为放元技能而非各技能**——它们是横切关注点（任何技能执行中都该假设显式/反谄媚/守范围），集中一处避免 22 份重复漂移；③**"Skills are workflows, not suggestions"**（:131）——措辞上就拒绝"参考参考"式执行，配合 AGENTS.md:20 的 MUST invoke 条款构成双保险；④15 步 lifecycle 与 Quick Reference 表双形态冗余（:137 流程序列 vs :161 速查表）——同一信息两种检索路径：执行时看序列、选型时看表格；⑤反谄媚条款直接给量化话术模板（:78）——不空喊"要诚实"而教"怎么诚实地说"。

## 新人提示
这是读全库的最佳第一文件：读完流程图等于拿到 22 技能的索引卡片。注意它的 `(section checks exempt)` 身份（validate-skills.js:47 特批）——作为路由文档没有 When-to-Use/Verification 语义。引用形态有讲究：流程图箭头 `──→ skill-name` 能被校验器正则识别（validate-skills.js:63）形成死引用防护，而 Quick Reference 表格（:161-187）里的裸技能名不在检测范围——往表格加新技能引用时，确保流程图或正文反引号形态也留一份，否则校验器无法帮你盯死链。
