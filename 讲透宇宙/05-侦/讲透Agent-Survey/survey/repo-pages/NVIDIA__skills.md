# NVIDIA/skills（仓一页）

> ★ 3785 · 深度 B · 图谱 829 节点／791 边 · 知识层 28 页 · 克隆 shallow
> **一句话定位**：NVIDIA 官方 Agent Skills 的**发布目录（catalog）+能力治理框架公开实现**（markdown 技能库非代码仓，双许可 Apache-2.0/CC-BY-4.0）——394 个技能目录是产品仓的每日镜像（禁止手改），外面套四层信任管线：SkillSpector 扫描→SkillEvaluator 三层评测→OMS 分离式签名→技能卡；`npx skills add nvidia/skills` 一条命令安装（onboarding/ONBOARDING.md L8-L10；README.md L3）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **技能供应链治理的标杆实现**：把「技能自述」换成「评审者可核验的证据」——扫描（68 漏洞模式×17 类，接 OSV.dev 活查）+评测+签名+技能卡四层协同，SkillSpector 是 SkillEvaluator 的 Tier 1 而非并列工具（onboarding/ONBOARDING.md L27-L29）。
- **评测方法论有金句有负例**：Tier 3 沙箱内真 agent 带技能/不带技能双跑，差值即实测贡献——「A skill can pass every security check and still make an agent worse. Tier 3 is where that shows up」；评测任务集必须含负例（agent 正确行为是不用该技能）（onboarding/ONBOARDING.md L30）。
- **诚实面**：12 个非 PASS（11 FAIL+1 INCOMPLETE）全部保留在目录带 BENCHMARK.md，tour 第 16 步专门带人巡礼；19 个无结果技能显式列在 benchmarks.json（onboarding/ONBOARDING.md L77、L19）。
- **FAIL 语义活教材 hsb-flash**：codex 侧 Correctness +49pp/Effectiveness +69pp/Efficiency +28pp 全正，却被 Tier 2 查重抓出 references 内六段重复内容的 HIGH DUPLICATE 主导判决——FAIL 可由文档质量问题与 uplift 数据背离，读 BENCHMARK 不能只看 verdict 行（onboarding/ONBOARDING.md L80）。

## 2 · 关键机制
- **三本账+例外清单**（全在仓根）：versions.json（393 技能五键账本，content_digest sha256 支撑增量校验）；benchmarks.json（3660 结果行，PASS 381/FAIL 11/INCOMPLETE 1）；skills.sh.json（18 分组面向浏览）；catalog-exceptions.yml（仅 2 条例外；执法=不在 components.d/manual 清单/例外清单三处的目录每小时同步直接剪除）（onboarding/ONBOARDING.md L18-L23）。
- **SkillEvaluator 三层**：Tier 1 确定性校验（schema/license/PII/Unicode+安全，可一票否决）；Tier 2 语义查重防同能力双名发布（advisory）；Tier 3 双跑差值五维度打分（security/correctness/discoverability/effectiveness/efficiency，格式 baseline→with skill (change)）（onboarding/ONBOARDING.md L30）。
- **签名链实测**：skill.oms.sig（每技能）→nv-agent-root-cert.pem=ECDSA P-384/SHA-384 自签 CA，CA:TRUE，有效期 2026-04-01→9999-12-31（事实永不过期，仓内无轮换策略；README.md L30）；同步管线丢弃缺五件强制工件（SKILL.md+skill-card+sig+Tier-3 数据集+BENCHMARK.md）的技能（onboarding/ONBOARDING.md L31）。
- **插件分发三市场**：plugins.d/ 源定义→build-plugins.py 生成→Claude/Codex/Cursor 三个官方市场；nvidia-skills 插件只捆绑 nvidia-skill-finder 路由器（触发面覆盖 GPU/JetPack/CUDA/NIM/NeMo/Omniverse 等全产品词，自称「stable routing lens, not a full skill catalog」）（onboarding/ONBOARDING.md L38-L42）。
- **components.d 注册制+防孤儿手术**：上游产品团队 49 个 yml 注册技能来源；prune-orphans.sh 自述历史坑「Teams consistently assume deregistration removes the catalog copy」——设双保险：解析失败整轮跳过剪枝、超 PRUNE_CAP 全不删仅告警（onboarding/ONBOARDING.md L71-L73）。

## 3 · 已知问题与边界
- **图谱白名单三件套口径**：.understandignore 只保留每技能 SKILL.md/BENCHMARK.md/README.md——references/evals/assets/scripts 全裁在图外（394×2+仅 3 个 README=791 文件）；引用技能深层资产必须回仓核实（onboarding/ONBOARDING.md L88；README.md L23）。
- **bundled 提取器缺失**：skill-card-generator 的捆绑脚本（discover_assets.py 32.6KB 等）在盘存在但不在扫描集——图谱对「技能自带脚本」零覆盖（README.md L24）。
- **393 vs 394**：账本与目录数差 1=cuopt-developer 例外（在目录不入账是设计行为）；18 个 skills.sh 分组、图谱 14 层、README 产品表是三套正交分类，混用会数不清（onboarding/ONBOARDING.md L23、L90）。
- **related 边族偏置**：图谱 380 条 related 边中 347 条（91%）是同族前缀内连接——做跨域分析勿把族内链式当跨域信号（onboarding/ONBOARDING.md L91）。
- **杂项**：CHANGELOG [0.3.0] 标 2025-05-21 早于 [0.2.0] 的 2026-03-31（日期倒挂笔误）；manual-components.yml 自注 TEMPORARY—remove after Computex 2026（Physical AI 源仓私有防泄）（README.md L32、L34）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透NVIDIA/skills/onboarding/ONBOARDING.md（8 节 52 锚：三本账/信任管线/九大族版图/FAIL 巡礼/口径陷阱） |
| 治理总纲 | 仓内 docs/agent-skill-trust-pipeline.mdx |
| 技能工程范本 | 仓内 skills/tao-launch-workflow/SKILL.md（四动词契约+发射门） |
| 路由透镜 | 仓内 plugins/nvidia-skills/skills/nvidia-skill-finder/references/taxonomy-routing.md |
| FAIL 语义 | 仓内 skills/hsb-flash/BENCHMARK.md |
| 九大族分册 | 同目录 explain/02-TAO训练生态.md、03-DOCA网络栈.md、04-NeMo-Nemotron训练线.md、06-医疗长尾与FAIL巡礼.md |
| 勘误总账 | 同目录 README.md §勘误（14 条） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透NVIDIA/skills/{README.md、onboarding/ONBOARDING.md}（全读；explain 篇名经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内文件锚（如 `skills/hsb-flash/BENCHMARK.md:55-61`）系原写手源文件核实（2026-11-13），本页照抄未重验。转述声明：未重跑任何基准。
