# 02 · generate_agents.py：生成物总装器与发布流水线

## 角色定位
`scripts/generate_agents.py`（384 行）是仓库"单一事实源"策略的执行引擎：把 25 个 SKILL.md 的 frontmatter 聚合渲染成四处产物——agentsmd/AGENTS.md、内部 marketplace、README 技能表、外部清单校验。它与 publish.sh、plugin_versions.py、generate_cursor_plugin.py 一起构成 L03 构建层（11 节点），是 CI 五重校验的对象。

## 内部结构
四个关键件：L21 `TEMPLATE_PATH` 指向 `scripts/AGENTS_TEMPLATE.md`（Mustache 风格 `{{#skills}}` 循环渲染全部技能的 name/description/path）；L41 `parse_frontmatter` 自写极简 YAML 解析器——零依赖、只认本仓 frontmatter 子集，避免为 25 个文件引入 PyYAML；`collect_skills()` 扫 skills/ 目录；main()（L354 起）依次渲染、写内部 marketplace（L361）、校验内外清单（不一致即 exit 1）、更新 README 技能表（L380）。兄弟脚本 `build_skills_index.py`（465 行）把 SKILL.md 切 section/chunk 建可检索目录，检索质量由 `scripts/skills_index_queries.json` 的 query→expectedSkill 评测集守护；`build_skill_distribution.py`（348 行）装配 SEP-2640 分发制品。

## 外部连接
上游：25 个 SKILL.md 的 frontmatter。下游四个消费端：Codex（AGENTS.md）、`hf skills add`（内部 marketplace→bucket）、Claude/Cursor 市场（外部清单校验）、README 读者（技能表）。CI 侧 `.github/workflows/generate-agents.yml` 在 PR 上跑 `--check` 模式五重校验生成物是否与源同步；`publish.sh:25-26` 先跑两个生成器、L42 `plugin_versions.py bump-if-needed` 以 origin/main 为基线决定版本号，L75-76 是本地 check 入口。

## 数据流
一次完整发布：改 SKILL.md → publish.sh 生成 → plugin_versions 比对决定 bump → 提 PR → generate-agents.yml 校验（生成物 stale 即红）→ 合并 → sync-skills-to-bucket.yml（触发路径 L8-14 恰好覆盖 skills/**、两份清单、两个构建脚本）重建索引与制品 → `hf b`（bucket 同步）发布。AGENTS.md 全文仅 65 行——它是目录不是手册，正文都留在各 SKILL.md 里渐进披露。

## 设计决策
①"生成物必须是生成物"：AGENTS.md/Cursor 插件/两份清单全部可重生成、禁止手编，CI 用 check 模式把漂移挡在 PR；②版本自动化：bump-if-needed 让人只管改内容、版本号由 diff 决定，三份版本化清单（plugin/marketplace/gemini-extension）由 plugin_versions.py 统一裁决；③检索质量测试化：skills_index_queries.json 把"用户 query→应命中哪个技能"固化为评测集，索引构建不是黑盒。

## 质量防线
构建层有三件"自检武器"构成金字塔：`scripts/skills_index_queries.json` 是检索评测集——一组 query→expectedSkill 期望对（如 dataset viewer SQL 类查询应命中 huggingface-datasets），索引重建后跑一遍防召回退化；`scripts/run_skills_help.py` 是运行时巡检——找出 skills/ 下全部 Python 程序逐个 `uv run --help`（30s 超时），报告成功/失败，SKILL.md 宣称的脚本必须真的能启动；`scripts/test_build_skill_distribution.py` 是单测（unittest，importlib 动态加载被测模块），守分发制品的装配正确性。加上 generate-agents.yml 的五重校验，"文档宣称"与"实际可用"四层兜底。

## 新人提示
贡献技能的标准动作是"改完必跑 generate_agents.py"（UV_RULES.md 规定一律 `uv run`，禁 python/pip 直调、禁文档写 pip install）；CI 红了先 diff 生成物——九成是忘了跑生成器。想让 Cursor/Gemini 也看到新技能，不需要碰它们的配置文件，它们全部从同一事实源派生。给索引加新技能后顺手往 skills_index_queries.json 添一条该技能的典型 query，防线才跟着扩张。
