# 06 · lib/render.py — 输出契约执行者与渲染全家

## 角色定位
1779 行（全仓最大 lib 模块）：把 schema.Report 翻译成人与宿主 LLM 都能消费的文本。它不只是"格式化器"——SKILL.md:107 的 OUTPUT CONTRACT（BADGE+LAW 1-7）在引擎侧的执法者就是这里：首行徽章、规范输出边界、降级横幅、预研警告全部由本文件产出。上游 pipeline.run 返回的 Report 与 last30days.py 的 --emit 选择，下游 stdout/保存文件/HTML 简报。

## 内部结构
徽章与安全层：`_skill_version`（:14，从 SKILL.md 头抽版本保一致性）、`_render_badge`（:48，契约强制首行徽章）、`_assistant_safety_lines`（:88）；四口径渲染：`render_compact`（:95，簇优先证据簇视图，默认口径）、`render_full`（:788，全量）、`render_context`（:932，上下文精简）、`render_for_html`（:190）/`render_for_html_comparison`（:222）；边界与警告：`_render_canonical_boundary`（:352，END-OF-CANONICAL-OUTPUT 边界）、`_is_pre_research_eligible`（:389）、`_render_pre_research_warning`（:421）、`_render_degraded_run_warning`（:455）；对比脚手架：`_parse_comparison_entities`（:512）、`_render_comparison_scaffold`（:528）、`render_comparison_multi`（:574）、`render_comparison_multi_context`（:754）、`_render_resolved_entities_block`（:662）、`_render_entity_evidence_block`（:708）；辅助 `_format_item_engagement`（:918）、`_format_volume_short`（:1008）、HTML 元数据/质量注/页脚（:283-344）。

## 外部连接
被 last30days.py emit_output/save_output（:129/:98）与 html 链路调用；读 Report 全家字段+bundle.artifacts["plan_source"]（pipeline.py:271-273 埋点）判降级；`render_for_html` 接 `--synthesis-file`（last30days.py:249）把宿主写的综合嵌进 HTML；`collect_html_warnings`（:253）供 HTML 顶部质量条。

## 数据流
Report 进 → 按 emit 分流：compact 走"簇→代表候选→源足迹→统计块"自上而下；full 逐候选展开 engagement 格式化（:918）；context 只留簇摘要+首候选；对比模式先 `_parse_comparison_entities` 拆实体，`_render_comparison_scaffold` 给宿主一个"每实体一节+Head-to-Head+Bottom Line"的骨架（对应 SKILL.md:1263-1304 的模板），`_render_entity_evidence_block` 逐实体给证据。所有口径顶部徽章+底部边界配对，中间按需插预研/降级横幅。

## 设计决策
① **契约内建而非事后校验**：徽章/边界/横幅由渲染器强制产出，宿主 LLM 想忘都忘不掉——v3.0.6/3.0.7 的教训（SKILL.md:1353 自述）是纯 prompt 契约会因上下文滚动被遗忘，执法下沉到代码才可靠；② **DEGRADED 横幅三条件联动**（:455 读 plan_source）：确定性计划+无预研旗标+具名实体话题才触发，避免误报狼来了；③ **簇优先叙事**（compact :95）：证据按故事聚簇呈现而非按源罗列，宿主综合时天然拿到"多方佐证"结构；④ `_skill_version`（:14）动态抽 SKILL.md 版本而非硬编码，防双处漂移。

## 新人提示
改输出格式先重读 SKILL.md:107-211（契约正文）——徽章/边界/LAW 是宿主解析的锚点，动一个字都可能破坏下游；新增 emit 口径要同步 last30days.py:241 的 choices 与 test_render_v3.py。查"为什么有 DEGRADED 横幅"沿 plan_source 反查 pipeline.py:236-240 的 plan_source 判定链。
