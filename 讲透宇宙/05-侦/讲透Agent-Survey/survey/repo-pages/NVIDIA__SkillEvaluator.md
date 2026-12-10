# NVIDIA/SkillEvaluator（仓一页）

> ★ 612 · 深度 B · 图谱 1172 节点／1870 边 · 知识层 29 页 · 克隆 shallow
> **一句话定位**：NVIDIA 开源的 AI agent 技能（SKILL.md）**评测框架**，回答「技能能否安全有效地交给 agent 用」——三层成本阶梯：Tier1 零 LLM 静态验证（22 件）→Tier2 付费嵌入+语义去重→Tier3 Harbor 双臂沙箱实评（with-skill vs baseline，驱动 claude-code/codex/opencode，产 pass@k+Wilson 区间）；「便宜的先跑，昂贵的后跑，沙箱最贵但最真」，三层是漏斗——静态不过不烧语义钱，重复未除不进沙箱（onboarding/ONBOARDING.md L7-L13）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **技能评测方法论的可运行实现**：与 NVIDIA/skills（发布目录）、SkillSpector（扫描器）同生态——本仓 security.py 2910 行（全仓最大验证器）内嵌 skillspector CLI 15+ 漏洞模式，是三层治理的评测层（讲透宇宙/05-侦/讲透NVIDIA/skills/onboarding/ONBOARDING.md L29）。
- **四巨文件即 Harbor 双臂的物理形态**：templates/eval.py 9226 行是容器内评估核心副本（standalone 读 ATIF trajectory+entry.json、写 reward.json），与宿主 eval_core 靠漂移测试逐字节锁死（onboarding/ONBOARDING.md L48）。
- **发布溯源三件套防篡改**：publication_identity.py（828 行）版本化源树摘要配方 v2；publication_evidence.py 标记 Tier1/2 命令包装产出；tier3/output_provenance.py HMAC 签名绑定输出树——报告可盖章（onboarding/ONBOARDING.md L25）。
- **安全工程密度高**：OSS 边界防护 11 条 DENY_RULES+AST/shell 反混淆双引擎+锚点级过期白名单（README.md L22）；报告原子写防符号链接（POSIX dir-fd 逐组件打开、拒绝 symlink/reparse 输出）（onboarding/ONBOARDING.md L54）。

## 2 · 关键机制
- **Tier1 九项默认静态检查**（commands.py:65：schema/version/security/pii/license/code-integrity/unicode/quality/lint，gate 退出码）；code-integrity 是三件套（code_risk+secrets+hygiene）；每结果经 _as_result 盖章完整 lineup——**--checks 收窄无法冒充 Tier 1 认证**（onboarding/ONBOARDING.md L9）。
- **Tier2 六步流水线**：collect_files→分块（超限 CRITICAL 终止）→批量嵌入（标量预算超限也终止）→聚类（semantic_clustering.py:64 用 UnionFind，阈值 0.80）→每簇并发 LLM 分析→报告——三道预算闸+「LLM 挂≠内容重复」（onboarding/ONBOARDING.md L37）。
- **Tier3 Harbor 沙箱**：adapter.py（6711 行）把 evals.json 转双臂任务目录 harbor-tasks/（装技能）与 harbor-tasks-baseline/——**baseline 不得混入被评技能是纯净性红线**（:906/:1018）；runner.py（5707 行）最小宿主环境（无环境秘密）+有界子进程；collector.py（7086 行）整合双臂为 per-agent 分数+lift+95% Wilson 区间（onboarding/ONBOARDING.md L45-L47）。
- **宿主确定性核心 eval_core/checks.py（5906 行）**：纯函数消费工具调用 dict——apply_patch 语义、**完整 shell 语义走查器**（引用标记/变量展开/`sh -c` 解包/秘密变量）（onboarding/ONBOARDING.md L50）。
- **数据集生成四层渐进上下文**：generate_dataset.py（1216 行）L1 元数据→L2 正文→L3 EVAL.md→L4 Harbor 轨迹 --refine；evals_spec.py 是 evals/ 唯一真源（onboarding/ONBOARDING.md L41）。
- **CLI 惰性导入架构**：cli.py 3305 行顶层只留 click/rich 轻依赖，重模块全下沉函数体（图谱口径记 26 个惰性目标）——基础安装 `--help` 秒启，付费依赖缺失报可行动错误（onboarding/ONBOARDING.md L17）。
- **报告四格式+仪表盘**：HTML/Markdown/JSON/SARIF 在 REPORTERS 注册；Streamlit 仪表盘数据一律来自 dashboard_data.py 归一化层——「Only normalized quantitative data is displayed or exported」，展示层不碰原始轨迹（onboarding/ONBOARDING.md L54）。

## 3 · 已知问题与边界
- **「Tier 3 通过」不可当静态证据**：publication_evidence.py 契约明定，三层产物须分别核验（onboarding/ONBOARDING.md L58）。
- **22 件≠22 个验证器类**：5 件是支撑件，ValidatorBase 子类 16+RubricJudge（onboarding/ONBOARDING.md L59）。
- **副本同步陷阱**：templates/eval.py 是容器内副本非 import——改 eval_core/checks.py 安全常量必须同步副本，否则漂移测试失败（onboarding/ONBOARDING.md L60）。
- **使用纪律两条**：付费前预检是硬纪律——绕过入口直调 EmbeddingClient/LLMClient 会失去 catalog 校验与三道预算闸；SKILL.md 大小写敏感（validators/base.py:190 专抓 Linux 上小写变体），case-insensitive 文件系统下报告用记录拼写（onboarding/ONBOARDING.md L61-L62）。
- **agent 名册是封闭集**：{claude-code, codex, opencode}（harbor/__init__.py:50），`claude` 仅别名（:59）；local 模式非沙箱，黄框警告 "use Docker for stronger isolation"（onboarding/ONBOARDING.md L63-L64）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透NVIDIA/SkillEvaluator/onboarding/ONBOARDING.md（8 节 60 锚，含半天上手路线） |
| 三层哲学+CLI | 同 ONBOARDING §1-§2 |
| Tier1 验证器 | 仓内 src/skillevaluator/validators/base.py（从 _find_skill_manifest 往下） |
| Tier2 去重流水线 | 仓内 src/skillevaluator/deduplication/intra_skill/intra_skill_validator.py |
| Harbor 双臂 | 仓内 src/skillevaluator/tier3/harbor/adapter.py（:5-13 docstring 讲双臂布局） |
| 容器内评估 | 仓内 src/skillevaluator/tier3/templates/eval.py（:6-24 docstring） |
| 报告与仪表盘 | 同 ONBOARDING §7 |
| 勘误陷阱 | 同 ONBOARDING §8（七条） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透NVIDIA/SkillEvaluator/{README.md、onboarding/ONBOARDING.md}（全读）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `adapter.py:906`）系原写手 2026-11 快照核实，本页照抄未重验。转述声明：未重跑任何评测。
