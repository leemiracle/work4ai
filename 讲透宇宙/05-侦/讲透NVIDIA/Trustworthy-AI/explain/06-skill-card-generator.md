# 06 skill-card-generator：治理卡自动化与 sigstore 签名

## 角色定位

把 05 篇的治理理念延伸到 agent skill 世界的自动化工具：一个 Claude 技能，输入一个已存在的 skill 目录，产出一填好草稿的 NVIDIA 治理 Skill Card 加人工审查表。它自身就是最好的示范——仓库里带着它自己的卡（Skill Card Generator Card）、评测报告（BENCHMARK.md:5-24：2026-06-30 经 NVSkills-Eval 三层评测，11 任务、claude-code 与 codex 双 agent，总评 PASS）和 sigstore 签名。定位边界在 SKILL.md:26-33 写得很硬：只做"生成/更新治理卡"，不做解释列举技能、不造卡外资产、不替代人审批。

## 内部结构（带行号）

**SKILL.md（131 行）** 是编排层：YAML frontmatter 的 permissions 段声明最小权限——读仅 target_skill_directory+references/+scripts/，写仅目标目录+/tmp/，shell 仅三个白名单脚本（SKILL.md:14-22）；Instructions 十步走（SKILL.md:57 起），关键约束是"禁读 .env/凭据文件/隐藏 auth 目录"（SKILL.md:61）与"credential 分类必须锚定 SKILL.md 散文档而非仅看脚本"（SKILL.md:64）。

**scripts/discover_assets.py（1018 行，27 个顶层函数——任务简报称 18，实测 27）**：给定技能目录，上溯仓库根（find_repo_root，discover_assets.py:267，REPO_ROOT_MARKERS 找 .git/pyproject/package.json）采集有界脱敏信号。风格极有辨识度：全部常量以 `int("...")` 字面量集中声明（discover_assets.py:26-60，如 FILE_CHAR_LIMIT/ TOTAL_CHAR_LIMIT=14000）；敏感防御三件套——路径跳过 should_skip_path（discover_assets.py:245）、敏感文件名/前后缀黑名单（discover_assets.py:181-210）、敏感值正则替换为 [REDACTED]（discover_assets.py:165、259）；git_info 3 秒超时取 describe/SHA/remote（discover_assets.py:404）；URL 按 Build.NVIDIA/GitHub/HF/NGC 平台分组并剔除法务链接（discover_assets.py:445-466）；MCP 引用与约束抽取（discover_assets.py:498-520）；categorize_skill_dir 把目录文件按 Skill 定义/文档/参考/脚本/配置归类（discover_assets.py:528）；SKILL.md 定义文件全文提取不受预算限制（SKILL_DEF_FULL，discover_assets.py:60），其余内容共享 14000 字符上限；emit_signal_summary 输出结构化摘要+read-next 指引（discover_assets.py:727、895）。

**scripts/render_card.py（420 行）**：先校验后渲染。校验覆盖 schema/枚举/嵌套（validate 入口 render_card.py:105）：usage_posture 三枚举（render_card.py:63）、owner.kind 双值（render_card.py:64）、凭据四状态 yes/no/optional/not specified（render_card.py:65）与类型受控词表（render_card.py:66）；凭据字段额外过六类密文正则，发现"像值的描述"即拒绝（render_card.py:223-229）——从源头防止把真凭据渲染进卡。渲染用 Jinja2 StrictUndefined（render_card.py:31）：缺字段直接失败而非静默空串。

**references/skill-card.md.j2（144 行）**：确定性模板。usage_posture 三分支发布声明（skill-card.md.j2:26-32）；owner 双形态——NVIDIA 或第三方，推断值裹红 span+`<!-- VERIFY -->` 注释逼人确认（skill-card.md.j2:34-47）；license 未原文提取时同样裹 VERIFY（skill-card.md.j2:51-56）；凭据需求区渲染状态+类型列表（skill-card.md.j2:66-67）。配套 style-guide.md（303 行）给每个 context 字段的填写法，catalog/limitations.json 与 risks.json 提供可剪裁的罐头条目。

**scripts/validate_submission.py**：提交门禁。四组正则模式表扫渲染产物（validate_submission.py:45-74）：残留 VERIFY 注释、开/闭 SELECT 标记、蓝色 span；findall 非短路一次报全所有未决标记（validate_submission.py:93），不挤牙膏。

**skill.oms.sig（单行 JSON）**：sigstore bundle v0.3——mediaType `application/vnd.dev.sigstore.bundle.v0.3+json`，DSSE in-toto 载荷（predicateType model_signing/signature/v1.0）对 13 个资源（SKILL.md、三脚本、模板、目录、卡）逐文件 sha256 摘要后签名；tlogEntries 为空=未上透明日志，但 x509 证书链（NVIDIA Agent Capabilities ICA 01 ← NVIDIA Agent Capabilities CA，ECDSA）离线可验，有效期 2026-04-01 起。CI 闭环在 .github/workflows/team-request.yml:11-22：PR 评论 /nvskills-ci 或 nv-skills-ci[bot] 签名 push 触发，以只读权限转发 NVSKILLS_CI_DISPATCH 到 NVIDIA/skills 仓的复用工作流——签名与 CI 正是"卡不可被静默篡改"的两道锁。

## 外部连接

- 输入侧：任意含 SKILL.md/skill.md 的技能目录；仓库根信号（LICENSE/pyproject/package.json/CHANGELOG/git）。
- 输出侧：目标目录里的技能卡 markdown + /tmp/ 的 context JSON；消费方是 NVIDIA skill 发布流程（NVSkills-Eval→签名→CI）。
- 评测资产：evals/evals.json（11 个任务含 ground_truth 行为描述）、BENCHMARK.md:7-24 的评测结论。

## 数据流

discover_assets.py 产结构化信号摘要（脱敏+限长）→ agent 按 style-guide 逐字段填 context JSON（不确定处填 HUMAN-REQUIRED）→ render_card.py 校验+StrictUndefined 渲染 → 人审：逐个清 VERIFY 确认、剪 SELECT 罐头条目 → validate_submission.py 确认零标记 → 卡随 skill 走 sigstore 签名与 CI 门。四段里只有第二段需要智能，其余全是确定性代码——这个"把 LLM 塞进最小决策面"的切分是可复用的架构模式。

## 设计决策

1. **推断必标记**：模板层用红 span+HTML 注释给每个推断值留痕（skill-card.md.j2:34-47），validate_submission.py 再用正则门禁兜底——治理文档的默认假设是"机器说的都不可信"。
2. **凭据双保险**：字段级受控词表+六类密文正则（render_card.py:66、223-229），因为卡是要公开发布的，凭据泄漏不可撤回。
3. **常量 int("...") 写法**：discover_assets.py:26-60 全部魔法数集中可见，评审一眼扫完所有预算与阈值，代价是初看怪异。
4. **离线可验的签名取舍**：不上透明日志换取内部 CA 链验证（tlogEntries 空），适合企业内分发；外发场景应补 tlog。

## 新人提示

完整跑一遍自举是最快入门：对本技能目录自身执行 discover→构造 context→render→validate，对照 Skill Card Generator Card 看成品；预算不够时先读 discover 摘要里的 read-next 指引（discover_assets.py:895）再定向读源文件，别全量吞；填 credential_requirements 记住两字段（SKILL.md:49）且永远不写环境变量名原文；validate 报错清单是全量的，按序清完再跑；改模板后先本地渲染自举卡验证无未闭合分支。
