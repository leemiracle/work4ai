# 03 · pm-product-discovery：产品发现插件（13 技能 + 5 命令）

## 角色定位

发现与规划职能的旗舰插件：全仓第二大技能群（13 技能），覆盖从想法发散到实验验证的完整发现链路。它实现的是 Teresa Torres《Continuous Discovery Habits》一脉的现代产品发现方法论：不问「建什么」，先问「哪些假设值得赌」。manifest 自述（`pm-product-discovery/.claude-plugin/plugin.json:4`）：ideation, experiments, assumption testing, feature prioritization, and customer interview synthesis。图谱 L04 层 15 节点。

## 内部结构

13 技能呈镜像对称的 existing/new 双轨架构：brainstorm-ideas-existing/new、brainstorm-experiments-existing/new、identify-assumptions-existing/new 三对（六技能），差异在前提——existing 轨面向有真实用户的在营产品（可用 A/B、假门、原型、数据分析），new 轨面向未验证需求的新品（XYZ 假设、pretotype、落地页、concierge MVP，Alberto Savoia 一脉），且 new 轨的假设识别扩到 8 类风险（含 Go-to-Market/Strategy/Team，见 README.md:148）。非对称补充：prioritize-assumptions（Impact×Risk 矩阵排「信仰之跃」假设）、prioritize-features、analyze-feature-requests、opportunity-solution-tree、interview-script、summarize-interview、metrics-dashboard。5 命令：/discover（总编排）、/brainstorm、/interview、/setup-metrics、/triage-requests。

## 外部连接

/discover 是全仓最长的工作流命令（131 行），7 步串 7 技能：L35 brainstorm-ideas-{existing,new} → L45 identify-assumptions-{existing,new} → L58 prioritize-assumptions → L69 brainstorm-experiments-{existing,new}，外加 Step1 上下文判定与 Step6 计划文档、Step7 后继建议——这构成 7 条 depends_on 边的主体。跨插件边界只以自然语言衔接（discover.md:119-122 建议建 PRD/面试脚本/指标，分别指向 pm-execution 的能力但绝不硬引用）。方法论出处的横向引用密集：OST 技能 `pm-product-discovery/skills/opportunity-solution-tree/SKILL.md:18` 引 Dan Olsen《The Lean Product Playbook》的 Opportunity Score=Importance×(1−Satisfaction) 归一化公式，`pm-product-discovery/skills/opportunity-solution-tree/SKILL.md:64` Further Reading 链回作者四篇 Product Compass 文章（含一条标注 video course 的 CPDM）。

## 数据流

典型发现流：/discover "<产品想法>" → Step1 判定 existing/new 轨并问三个上下文问题（探索什么/已知什么/决策影响什么，discover.md:27-29）→ 发散（每想法 PM/Designer/Engineer 三视角出 10 选 3-5，Step2 checkpoint）→ 假设识别（Value/Usability/Feasibility/Viability 四类+new 轨 GTM，Step3）→ Impact×Risk 排序（Step4 checkpoint）→ 每关键假设设计 1-2 实验（含成功判据/时限/工作量）→ 产出标准 Discovery Plan 文档（Step6 给出完整模板：假设表、实验表、时间线、决策框架 if-succeeds/fails）→ 保存 markdown 落盘。面试线独立成流：interview-script 生成 JTBD 探问脚本 → 访谈 → summarize-interview 转录归纳。

## 设计决策

三个鲜明取舍：①双轨而非单技能带参数——existing/new 的方法论差异大到值得独立 SKILL.md，避免单文件内 if-else 摊大饼，代价是技能数量翻倍（13 技能里 6 个是三对镜像）；②checkpoint 机制（discover.md:41/65）——每个关键步之后强制人类确认再继续，这是对 LLM 工作流失控的防御性设计；③OST 技能的「机会≠功能」原则（`pm-product-discovery/skills/opportunity-solution-tree/SKILL.md:27` "Never allow customers to design solutions"）直接编码进 Instructions——把方法论价值观写进 prompt 而非只写操作步骤。技能字数普遍数百词，全部低于校验器 3000 词警戒线（渐进披露自觉执行）。

## 新人提示

读这个插件的最佳入口不是技能列表而是 /discover 命令——它是「命令编排技能」的教科书样本，看它如何用 Step/checkpoint/文档模板三层结构驾驭 7 技能。然后读 opportunity-solution-tree/SKILL.md 学技能标准形态（frontmatter 触发词写法："Use when structuring discovery work..."）。改动注意：新增技能若被 /discover 引用，记得用 `**skill-name** skill` 字面格式（校验器 L305 正则只认这个格式），且 existing/new 成对出现时 README Available Plugins 清单要同步两行。作者的方法论立场（先发现后执行、机会优先于方案）贯穿全插件，理解立场比背技能清单更重要。
