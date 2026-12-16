# pm-skills ONBOARDING（phuryn/pm-skills @d384f0c9）

> 产品经理 skills 集市：9 个 Claude Code/Cowork 插件、68 技能、42 命令，把结构化产品管理方法论装进 AI 助手。作者 Paweł Huryn（The Product Compass Newsletter）。

## 1. 一句话定位

pm-skills 是一个 **Claude Code marketplace 形态的知识仓库**：它几乎没有代码（全仓唯一 Python 文件是 507 行的校验器 `validate_plugins.py`），核心资产是 110 个 markdown「组件」——68 个 SKILL.md（名词：框架知识，按话题自动加载）+ 42 个 command（动词：斜杠命令，编排技能跑工作流）。它卖的不是功能，是**结构化的 PM 方法论**：从发现→战略→执行→上市→增长→AI 交付治理的全流程框架，每个框架一个 SKILL.md。

## 2. 规模账本（文件系统 vs 官方口径，已真跑对账）

- `marketplace.json:5` 的 description 自述「68 skills, 42 commands, 9 plugins」；真跑 `python3 validate_plugins.py` 输出 Summary：**Plugins: 9 / Skills: 68 / Commands: 42 / Total: 110 components / ALL CHECKS PASSED (0 warnings)**——三方（manifest 自述、README badge `README.md:8`、文件系统实测）完全一致，零漂移。
- 图谱口径：159 节点/252 边（146 个文件级节点 + 11 个 validate_plugins.py 的函数/类子节点 + 2 张图片资源节点）。9 插件规模排序：pm-execution（16 技能+11 命令，全仓最大）> pm-product-strategy（12+5）> pm-product-discovery（13+5）> pm-market-research（7+3）> pm-go-to-market（6+3）> pm-marketing-growth（5+2）> pm-toolkit（4+5）> pm-data-analytics（3+3）> pm-ai-shipping（2+5）。
- 版本纪律：`marketplace.json` 与全部 9 个 `plugin.json` 一律 2.0.0，无独立版本线（`CLAUDE.md:72-74` 明文：动任何一个必须全量同步 bump）。

## 3. 三级架构：marketplace → plugin → skill/command

- **L1 根 manifest**：`.claude-plugin/marketplace.json:11` 的 plugins 数组注册 9 插件，全部 `category: product-management`，`source` 指向同仓子目录——这是「一个 GitHub 仓库 = 一个集市」的极简形态。
- **L2 插件**：每个 `pm-*/` 目录自带 `.claude-plugin/plugin.json`（name 必须等于目录名，校验器 L139 强制）、README、skills/、commands/。插件是**安装单元**——用户可只装一个，故设计上禁止跨插件硬引用（`CLAUDE.md:50`）。
- **L3 组件**：`skills/{name}/SKILL.md`（frontmatter 必填 name+description，name 必须等于目录名）与 `commands/{name}.md`（必填 description+argument-hint，单一 `$ARGUMENTS` 占位符接参）。渐进披露：frontmatter 常驻上下文、正文按需加载（`CLAUDE.md:56`）。

## 4. 五条设计铁律（CLAUDE.md Key Design Rules，校验器逐条对应）

1. **Skills=名词，Commands=动词**（`CLAUDE.md:48-49`）：lean-canvas 是知识，/write-prd 是动作。命名即架构。
2. **无跨插件引用**（`CLAUDE.md:50`）：插件独立安装，硬引用会断链；后继动作只允许自然语言建议（"Want me to design growth loops?"）。
3. **同插件 Uses 引用自由**（`CLAUDE.md:51`）：command 正文以 `**skill-name** skill` 格式声明依赖，因为同插件必然同装。
4. **frontmatter 契约**（`CLAUDE.md:53-54`）：技能 name+description、命令 description+argument-hint；技能 name=目录名（agentskills.io 规范）。
5. **版本全同步**（`CLAUDE.md:72-74`）：9+1 个 manifest 版本永远一致。
   ⚠️ 微妙差异：`CLAUDE.md:53` 说命令 argument-hint「required」，但校验器代码 `validate_plugins.py:41` 把它放在 RECOMMENDED_COMMAND_FIELDS（缺失只 WARN 不 FAIL）——文档口径比代码更严。

## 5. 命令层组织模式（42 命令三种形态）

- **多技能长链编排**：`/discover`（`pm-product-discovery/commands/discover.md`）7 步工作流串 7 个技能——L35/L45/L69 按 existing/new 双轨分派 brainstorm-ideas、identify-assumptions、brainstorm-experiments 三对技能 + L58 prioritize-assumptions，中间 3 个 checkpoint 留人工重定向口。
- **子模式分派**：`/sprint`（`pm-execution/commands/sprint.md:8`）一条命令三模式：plan→sprint-plan 技能（L39，70% 理论产能经验系数）、retro→retro 技能（L106，Start/Stop/Continue、4Ls、Sailboat 三格式）、release-notes→release-notes 技能（L158）。
- **质量门流水线**：pm-ai-shipping 的 `/ship-check`（`pm-ai-shipping/commands/ship-check.md:20-44`）六步序列（document→agent context→security→performance→test map→packet），L34 明确用 **intended-vs-implemented** 技能对照 permissions/flows/architecture 三文档审「意图 vs 实现」偏差。
- 其余多为单技能薄命令或纯文档命令（如 pm-toolkit 的 /proofread 直连 grammar-check）。

## 6. 治理闭环：validator + 操作规程

`validate_plugins.py` 是全仓唯一可执行物：L31-44 定义契约常量；L62-81 手写平面 YAML 解析（零依赖）；validate_manifest(L116)/validate_skill(L182)/validate_command(L232)/validate_readme(L268)/validate_cross_references(L289-310) 五段校验。交叉引用段 L305 用正则 `\*\*(\w[\w-]+)\*\*\s+skill` 提取命令的技能引用并查同插件技能名表——正是 CLAUDE.md「无跨插件引用」铁律的机器执法。L483-486 靠「目录含 .claude-plugin/」自动发现插件（新插件零注册即被校验）；L503 exit code 非 0 即失败，可直接挂 CI。`CLAUDE.md:85-93` 的操作规程（改完跑校验器→更新 README 计数→同步 marketplace 计数→bump 版本）与其构成人机双闸。

## 7. 可见性矩阵与文档分面

同一知识有四个暴露面（`CLAUDE.md:58-68`）：marketplace description（集市一屏）→ plugin.json description（插件列表）→ SKILL.md frontmatter description（自动加载判定，需含触发词）→ command description+argument-hint（敲 / 时提示）。根 README 是纯人读门面（runtime 不加载），但与 plugin.json description 文本对齐是纪律。`AGENTS.md:3` 只做一件事：把非 Claude 代理指回 CLAUDE.md（单一事实源，防双头维护）。README 尾部三节值得一看：L492-496 「Compose with PM Brain」（作者另一产品，本地 markdown 二脑，引用了 `.docs/images/pm-brain-pm-skills.webp`）、L502-521 Windows 已知问题（CoworkVMService 计划任务监视器 PowerShell 片段，声称解决 90% 启动问题）、L483 致谢节（Strategyzer 等方法论出处）。

## 8. 图谱视角与上手路径

图谱 159n/252e/14 层/16 步 tour（validator 0 issues，fingerprints 146 文件基线）。14 层 = 治理骨架 3 层（marketplace+根配置 / 四根文档 / 校验器）+ 职能分组 9 层（发现与规划×3：discovery/market-research/product-strategy；交付执行×3：execution/ai-shipping/data-analytics；增长治理×2：go-to-market/marketing-growth；写作×1：toolkit）+ 命令入口层（42 命令横切）+ 孤儿与流水线自引用层。252 条边主体是 42 条 command→skill depends_on + 122 条 documents 结构边。

**新人 60 分钟路径**：① 读 `CLAUDE.md`（109 行，架构宪法）→ ② 真跑 `python3 validate_plugins.py` 看五段报告 → ③ tour 顺序走：marketplace.json → opportunity-solution-tree SKILL.md（技能标准形态：Domain Context 知识+Instructions 流程+Further Reading 中性链接）→ discover.md（编排范本）→ sprint.md（子模式范本）→ ship-check.md（质量门范本）。**改仓三问**：要不要跑校验器？要不要改 README/marketplace 计数？要不要 bump 全部 10 个 manifest 版本？（`CLAUDE.md:103-109`）

## 勘误与观察（源码实证）

1. `.docs/images/add-marketplace.webp` 全仓 grep 零引用（README 实际引用的是 plugins.png/examples.png/pm-skills-install.gif/pm-brain webp 四张）——真孤儿资源。
2. 图谱吞入了 9 个 `pm-*/.understand-anything/config.json`（本流水线自身产物），非仓库原生内容，已隔离入 L14 层。
3. argument-hint「required」仅存在于文档口径，代码只 WARN（见 §4 铁律 5）。
4. pm-marketing-growth 只有 2 条命令（north-star/market-product），是 9 插件中命令最少的；pm-ai-shipping 反差最大（2 技能配 5 命令——命令重技能轻，因其价值在流程编排而非知识）。
