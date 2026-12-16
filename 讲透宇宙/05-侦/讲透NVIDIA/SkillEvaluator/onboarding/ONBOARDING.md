# SkillEvaluator 深度导览（ONBOARDING）

> 仓：`NVIDIA/SkillEvaluator`（Apache-2.0）｜图谱 1172n/1870e/15 层｜锚均于 2026-11 快照核实

## 1. 定位：三层评测哲学

SkillEvaluator 是 NVIDIA 开源的 **AI agent 技能（SKILL.md）评测框架**，回答"技能能否安全有效地交给 agent 用"。原语是三层成本阶梯——**便宜的先跑，昂贵的后跑，沙箱最贵但最真**：

- **Tier 1（零 LLM）**：九项默认静态检查（schema/version/security/pii/license/code-integrity/unicode/quality/lint，`src/skillevaluator/tier1/commands.py:65`），gate 退出码；
- **Tier 2（付费语义）**：嵌入+聚类+LLM 复核的上下文去重（`src/skillevaluator/deduplication/intra_skill/intra_skill_validator.py:88`）；
- **Tier 3（沙箱实评）**：Harbor 双臂对照（with-skill vs baseline），驱动 claude-code/codex/opencode（`src/skillevaluator/tier3/harbor/__init__.py:50`），产 pass@k+Wilson 区间。

CLI 直达：`tier1/tier2/tier3 PATH`（`src/skillevaluator/cli.py:220/:228/:237`），总命令 `validate`（:1892）直通三层。三层是**漏斗**：静态不过不烧语义钱，重复未除不进沙箱。Tier 3 复用外部 Harbor 多 agent 框架做底座；extras 分层保证基础安装不拉 Harbor/K8s。

## 2. CLI 入口：cli.py 3305 行与分层命令调度

`src/skillevaluator/cli.py`（3305 行）最鲜明的特征是**函数体内惰性导入**：顶层只留 click/rich 轻依赖，重模块全部下沉函数体（实测函数级 import 80+ 条、39 个唯一模块，图谱口径记 26 个惰性目标；例 :1971/:3202）。基础安装 `--help` 秒启；付费依赖缺失报可行动错误而非裸 ImportError。

命令两层：①顶层专家命令——`quality-check`（:2396）、`security-scan`（:2435）、`similarity-check`（:2515）、`dedup-scan`（:2616）等单项直达；②Tier 组——`TierGroup`（`src/skillevaluator/tier_group.py:16`）继承 RichGroup，`parse_args`（:21）判首参是否路径，是则由 `invoke`（:34）转发组内 workflow——**"tier1 PATH"等价于工作流而不发明公共子命令**（`cli.py:2684/:2751`）。内容类型自动判定 `detect_content_type`（`cli_core.py:98`）四级：文件名（:37）→目录清单（:51）→路径段（:70）→嵌套（:82）。工作流复用层 `tier_workflows.py:66/:122`：Tier1 先验 LLM extra（:85）、Tier2 付费调用**前**本地校验 catalog。

## 3. 数据模型、配置契约与发布溯源

**Pydantic 真源** `src/skillevaluator/models/` 八件：`skill.py:34/:77/:197`（Metadata/Frontmatter/Manifest），字段边界（NAME_MAX_LENGTH/FORBIDDEN_SKILL_FIELDS/KEBAB_CASE）全来自 `src/skillevaluator/constants.py`（约 135 个规范常量的唯一定义点）；`result.py:23` Severity 五级/:247 ValidationResult 聚合器（severity 降级重算+扫描不完整标记）；plugin/rules/workflows 各有镜像（`plugin.py:181`）。**配置契约**外置六份 YAML（`src/skillevaluator/config/`：quality-default/pii_patterns/semgrep_rules/unicode_smuggle_patterns/license_config+profiles/external），可审计可 diff。

**发布溯源三件套**让报告可盖章防篡改：`publication_identity.py`（828 行）版本化源树摘要配方 v2（绑定归一路径/节点种类/可执行位/内容）；`publication_evidence.py` 标记 Tier 1/2 命令包装产出，**Tier 3 结果不可兼作静态证据**；`tier3/output_provenance.py` HMAC 签名绑定输出树。`spdx.py:11` 严格正则识别 SPDX 头，支撑 license 验证与 OSS 边界检查。

## 4. Tier 1：静态验证器 22 件

`src/skillevaluator/validators/` 22 文件。地基 `base.py:140` ValidatorBase：`_find_skill_manifest`（:183）大小写敏感发现 SKILL.md（`_is_lowercase_manifest`:190 专抓 Linux 上 skill.md 变体）；`_find_all_skills`（:201）跳过 evals/results/.versions 工件目录；`_validate_folder_or_skill`（:221）文件夹级模板方法。

九项映射（`run_validation`，`tier1/commands.py:173`）：schema/version→`schema.py:38`/`version.py:54`；security+pii→`security.py:553`（**全仓最大验证器 2910 行**：skillspector CLI 15+ 漏洞模式（:7；清单 :108-116）+自研 PII 正则+LLM 复核）；license→`license.py:80`；**code-integrity 三件套**：`code_risk.py:33`+`secrets.py:27`+`hygiene.py:29`；unicode/quality/lint→`unicode_smuggle.py:47`/`quality_score.py:125`/`script_lint.py:89`；dependency→`dependencies.py:30`。支撑件：`policy.py:52` ValidationPolicy（severity_overrides+作者邮箱域）；rules/workflows/plugin 专属 schema 分派（:139）；`similarity.py:33` 与 `rubric_eval.py:223` RubricJudge 是跨层公民，经 `validators/__init__.py:42-66` `__getattr__` 惰性再导出防 import cycle。每结果经 `_as_result`（`tier1/commands.py:106`）盖章：完整 lineup（**--checks 收窄无法冒充 Tier 1 认证**）。

## 5. Tier 2：语义嵌入与去重（embedding 5 件+deduplication 8 件）

**embedding**：`client.py:97` EmbeddingClient 是 OpenAI 兼容客户端——标题边界切分优先（`_split_by_headings`:352）+定长重叠回退（:374），多块平均池化（`_average_pool`:387），维度校验（:42）。`registry.py:171` EmbeddingRegistry 管 inter-skill 目录：`find_duplicates`（:279）、catalog 存取（:384/:431，指纹校验 :536）、`classify`（:115）分数→重复/复查/正常。`limits.py:9` 拦规模失控；`extractor.py:48` 统一抽取。

**deduplication** 编排核心 `intra_skill_validator.py:111` 六步流水线：①collect_files（`skill_collector.py` 643 行滤工件/链接）→②分块（超 `CONTENT_DEDUP_MAX_CHUNKS` 即 CRITICAL 终止）→③批量嵌入（标量预算超 `CONTENT_DEDUP_MAX_SCALAR_COMPARISONS` 也终止）→④聚类（`semantic_clustering.py:64` 用 `UnionFind`:34，阈值 0.80）→⑤每簇并发 LLM 分析（:283；`llm_analyzer.py:74/:96`）→⑥报告。三道预算闸+「LLM 挂≠内容重复」（:277-283 注释明言）。`utils/chunker.py` 语言分治：`chunk_markdown`:66、`chunk_python`:170（**AST 抽 docstring 与签名**）、`chunk_shell`:224。CLI 三入口全经 `src/skillevaluator/tier2/commands.py:20` `_guarded_result` 包装——意外异常降级"扫描不完整"，SDK 异常体不进日志。

## 6. Tier 3：评测引擎与 Harbor 沙箱（四巨文件）

顶层（`src/skillevaluator/tier3/`）**付费前准备**：`workflow.py:66` 安全快照；`generate_dataset.py`（1216 行）**四层渐进上下文**生成数据集（:19-23：L1 元数据→L2 正文→L3 EVAL.md→L4 Harbor 轨迹 --refine），工作流从 `_generate_simple`:293 到 `_refine_with_llm`:812；`evals_spec.py` 是 evals/ 唯一真源；服务边界 `evaluation/service.py:27`。

**Harbor 沙箱（`tier3/harbor/`）复杂度之巅，五巨文件有四在此**：

1. **`adapter.py`（6711 行）**：evals.json→双臂任务目录 `harbor-tasks/`（装技能）与 `harbor-tasks-baseline/`（docstring :5-13）。环境四级解析（:4113 起）：自定义 Dockerfile→base image（:1451）→scripts 依赖探测→默认 Dockerfile。**双臂纯净性红线**：baseline 不得混入被评技能（:906/:1018）。
2. **`runner.py`（5707 行）**：实时评估全编排——`run_harbor_eval`（:5660）包进度生命周期；`_harbor_launch_environment`:1394 **最小宿主环境**（无环境秘密）；`_BoundedHarborProcessResult`:790 有界子进程；`_validate_final_result_tree`:345 契约校验。
3. **`collector.py`（7086 行）**：`collect_harbor_results`（:6339）整合双臂为 per-agent 分数+lift+对比；`_wilson_score_interval`:4574 95% Wilson 区间；pass@k :4735/:4847。
4. **`templates/eval.py`（9226 行）**：**容器内评估核心副本**——standalone 读 ATIF trajectory+entry.json、写 reward.json（docstring :6-19）。自带判官（`DEFAULT_JUDGE_MODELS`:130；三判官共享 600s 预算 :1928-1932）、秘密擦洗（:242）。与宿主 `eval_core` 安全常量**靠漂移测试逐字节锁死**（`tests/tier3/test_harbor_template_secret_patterns.py:154/:177`）。

宿主确定性核心 `eval_core/checks.py`（5906 行）纯函数消费工具调用 dict：apply_patch 语义（:273）、**完整 shell 语义走查器**（引用标记 :454、变量展开 :601、`sh -c` 解包 :842、秘密变量 :1095）。判官三件套在 `llm_judge.py:600`；指标契约 `metrics.py:266`；安全族 secure_docker_environment.py（3580）/secure_copy.py（2484）/runtime_preflight.py（2049）。

## 7. 报告四格式与 Streamlit 仪表盘

`src/skillevaluator/reporting/` 基座 `base.py:2459` ReporterBase。**原子写防符号链接**：POSIX dir-fd 逐组件打开（`_open_posix_parent`:178）、拒绝 symlink/reparse 输出（`UnsafeReportPathError`:120）。四格式在 `src/skillevaluator/tier1/commands.py:88` REPORTERS 注册：HTML（`html.py:1283`，Jinja 模板）、Markdown（`markdown.py:161`）、JSON（`json_reporter.py:58`）、SARIF（`sarif_reporter.py:251`）。外围：`benchmark.py:124` 基准卡、`harbor_viewer.py`（`harbor-view`，`cli.py:3262`）。**Streamlit 仪表盘**（`dashboard_app.py:4`："Only normalized quantitative data is displayed or exported"）经 `dashboard` 命令（`cli.py:3160`）启动，数据一律来自 `dashboard_data.py` 归一化层——**展示层不碰原始轨迹**。

## 8. 陷阱勘误与上手路线

1. **"Tier 3 通过"不可当静态证据**（`publication_evidence.py` 契约），三层产物分别核验；
2. **22 件≠22 个验证器类**：5 件支撑件，ValidatorBase 子类 16+RubricJudge；
3. **templates/eval.py 是副本非 import**：改 `eval_core/checks.py` 安全常量必须同步副本，否则漂移测试失败（`tests/tier3/test_harbor_template_secret_patterns.py:154`）；
4. **SKILL.md 大小写敏感**：skill.md 非规范（`validators/base.py:190`）；case-insensitive 文件系统下报告用记录拼写（`cli.py:1959`）；
5. **付费前预检是硬纪律**：绕过入口直调 EmbeddingClient/LLMClient 失去 catalog 校验与三道预算闸；
6. **agent 名册封闭集**：{claude-code, codex, opencode}（`harbor/__init__.py:50`），`claude` 仅别名（:59）；先跑 `doctor`（`cli.py:3194`）；
7. **local 模式非沙箱**：黄框警告"use Docker for stronger isolation"（`cli.py:2951`）。

**上手路线（半天）**：①`tier1 <skill>` 跑通九项读报告→②`--checks schema,version` 体验收窄→③精读 `validators/base.py`+`tier1/commands.py:173`→④`tier2` 看三段日志→⑤`doctor`→`tier3`（先 local 后 docker）→`dashboard`→⑥精读 `adapter.py:5-13` 与 `templates/eval.py:6-24` docstring。

---
*写作：understand 流水线写手组 1，2026-11-17。源码只读未改。*
