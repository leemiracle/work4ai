# explain 03 · scripts/validate-skills.js——校验器执法设计

## 角色定位
scripts/validate-skills.js（220 行、零依赖、`#!/usr/bin/env node`）是技能内容契约的执法者：把 docs/skill-anatomy.md 的规范翻译成机器可判的硬错误（挡 CI）与软警告（不挡）。它是 CI 第一个 job 的全部内容（test-plugin-install.yml:22 一行 `node scripts/validate-skills.js`），也是本库"流程纪律产品化"主张的具象——连技能库自身的内容质量都有验证门。实测输出：`23 skills checked — 0 error(s), 0 warning(s) — PASSED`（exit 0），其中 idea-refine 与 using-agent-skills 两行带 `(section checks exempt)` 后缀。

## 内部结构
四函数极简分层：`parseFrontmatter`（validate-skills.js:74-87，正则剥 `---` 块+逐行冒号切键值+去引号——容忍 `---` 尾随空白与 CRLF）；`extractSkillReferences`（validate-skills.js:94-105，跑十个全局正则收集跨技能引用集合，手动重置 lastIndex 防全局正则状态泄漏）；`validateSkill`（validate-skills.js:109-179，单技能五类检查主逻辑，返回 errors/warnings/exempt 三元组）；`main`（validate-skills.js:183-218，枚举 skills/ 目录→组装 knownSkills 集合→逐目录校验→按 ✓/✗/⚠ 打印→PASSED/WITH WARNINGS/FAILED 三态退出码）。顶部三个常量即全部策略：MAX_DESCRIPTION_LENGTH=1024（validate-skills.js:29）、REQUIRED_SECTIONS 五节（validate-skills.js:34-40：Overview/When to Use/Common Rationalizations/Red Flags/Verification——每项是"可接受标题数组"，为 canonical+legacy 别名留了扩展位，当前五个都只有单一形态）、SECTION_EXEMPT_SKILLS 豁免名单（validate-skills.js:46-49）。

## 外部连接
上游被 CI 第一 job triggers（.github/workflows/test-plugin-install.yml 的 validate-skills step）；规范源头 docs/skill-anatomy.md 与它 related 互指（validate-skills.js:5 注释明言 "Validates every skill in skills/ against the rules in docs/skill-anatomy.md"）；服务对象是 skills/ 全部 23 目录——knownSkills 即目录名集合，技能 frontmatter 的 name 必须与之精确相等（validate-skills.js:131-133），这保证了"目录名=技能名=引用键"三位一体。

## 数据流
main 入口 `fs.readdirSync(SKILLS_DIR)` 按字母序列举目录（validate-skills.js:189-191）→ 每目录读 SKILL.md 原文 → parseFrontmatter 切元数据 → 五类硬错误（缺文件 validate-skills.js:115/坏 frontmatter :124/name≠目录 :131/缺 name/description 字段 :129-136/描述超 1024 :137-142/缺必需节 :161-167）→ 豁免守卫 :148-156 → extractSkillReferences 提引用 :170-171 → 引用不在 knownSkills 记 warning :172-175 → 汇总打印 :198-215。错误才 exit 1（:217），warning 不影响。

## 设计决策
①**豁免权收归校验器**（validate-skills.js:42-45 注释："Exemptions live HERE, not in skill frontmatter, so contributors cannot bypass the validator by editing their own skill file"）——每条豁免强制写明理由，idea-refine 的理由还挂了 issue 跟踪链接；配合 :148-156 的 fail loud：技能 frontmatter 私自声明 `type: meta`/`exempt: sections` 而不在白名单者直接报错并指引"Add an entry to scripts/validate-skills.js with a documented reason"，堵死"自己给自己发通行证"；②**十正则只认显式引用形态**（validate-skills.js:54-65，"use the `X` skill"/"──→ X" ASCII 箭头/"see `X`" 等十种）且注释言明"generic backtick strings in code blocks are intentionally excluded"——用高查准率换低查全率，死引用只警告不拦 CI；③**1024 上限的真实理由写进错误消息**（validate-skills.js:139-141 "(agents inject this into the system prompt)"）——错误消息本身在教贡献者为什么，这是全库"执法即教育"风格的缩影；④零依赖（只 require fs/path）——CI 里不需要 npm install，校验器自身先做到它要求的简洁。

## 新人提示
已知盲区要心中有数：Quick Reference 类**表格里的裸技能名**（无反引号无箭头）不匹配任何正则，"只出现在表格中的死引用"检不出来——当前元技能的 22 技能引用恰好都有 flowchart 箭头形态兜底（`──→ skill-name` 被 validate-skills.js:63 正则覆盖）所以全绿；但给表格加新引用形态时别指望校验器兜底，务必在流程图或正文反引号形态也留一份。改 REQUIRED_SECTIONS 记得用别名数组兼容旧节名。跑法零门槛：仓库根 `node scripts/validate-skills.js`。
