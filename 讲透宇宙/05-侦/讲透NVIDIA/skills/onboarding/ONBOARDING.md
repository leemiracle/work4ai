# NVIDIA/skills Onboarding（Agent Skills 生态库）

> 图谱基线：829 节点 / 791 边 / 14 层 / 16 步 tour / validator 0 issues / fingerprints 829 文件 @ git 392ab8ab。
> 仓形态：markdown 技能库（非代码仓）。锚格式 `文件:行号`，全部经源文件核实（2026-11-13）。

## 1. 这个仓库是什么：一面目录，两面治理

NVIDIA/skills 不是普通的 skill 集合，而是 **NVIDIA 官方 Agent Skills 的发布目录（catalog）+ 能力治理框架的公开实现**。README 第一句定义："Skills are portable instruction sets that teach AI agents how to use NVIDIA software optimally"（`README.md:20`），并明确仓库性质是"catalog：技能维护在各自产品仓，每日由自动化同步管线镜像到此"（`README.md:23`）。也就是说 `skills/` 下 394 个目录是**产品仓的镜像**，禁止手改——"Do not hand-edit generated product folders here"（`skills/README.md:26`）。这一镜像事实还有一个第三方证据：hsb-flash 的 BENCHMARK 报告里引用的源路径是 `team-skills/holoscan/holoscan-sensor-bridge/hsb-flash/SKILL.md`（`skills/hsb-flash/BENCHMARK.md:71`），评测跑在产品仓树上，报告随镜像进来。

安装面极度简化：`npx skills add nvidia/skills` 一条命令走 vercel-labs 的 skills CLI（`README.md:26`），浏览/单技能安装见 `skills/README.md:14-22`。仓遵循 Agent Skills 规范（agentskills.io）：目录根必须有 SKILL.md、YAML frontmatter 必须含 name 与 description、渐进披露模型（`README.md:349-355`）。双许可：代码 Apache-2.0、文档/技能内容 CC-BY-4.0（`README.md:360-362`）。

治理的雄心写在 Roadmap 里：公开目录、每日同步、全量安全扫描、全量签名、统一评测标准、技能卡、同步时合规门（签名漂移+工件缺失即拦截）、多市场分发——八项全打勾，唯一未完成项是"更多 MCP hub 与伙伴渠道"（`README.md:266-276`）。

## 2. 治理四件套之一：catalog 账本（三本账 + 一份例外清单）

机器可读数据面共四件，全在仓库根：

- **versions.json**：393 个（目录内）技能的版本账本，每条五键 `name/path/content_digest/last_commit/last_modified`，content_digest 是 sha256 全目录内容摘要，支撑增量校验（`versions.json` skills[0]：accelerated-computing-cudf，digest sha256:df67c5…）。由 `.github/scripts/generate_versions.py` 生成。
- **benchmarks.json**：评测聚合账。`skill_count: 393`、`result_row_count: 3660`，verdict 分布 **PASS 381 / FAIL 11 / INCOMPLETE 1**；另有 `skills_without_results` 显式列出 **19 个无评测结果技能**（含全部 mcore-* 五件、dynamo 四件、rag 三件、earth2studio 三件等）。
- **skills.sh.json**：Skills.sh 平台展示配置，`groupings` 18 个分组——Vision AI 87 / Training AI 72 / Physical AI 44 / Networking 58 / Robotics 14 / Inference AI 23 / GPU Development 18 / Infrastructure 16 / Decision Optimization 8 / Conversational AI 7 / Simulation and Modeling 9 / Data Science 3 / AI Storage 3 / Quantum Computing 2 / Gaming 2 / Cybersecurity 1 / Agentic AI 21 / Robotics Simulation 5，未分组沉底（`notGrouped: bottom`）。注意这 18 组与图谱 14 层是**两套正交分类**：前者面向用户浏览，后者面向架构理解。
- **catalog-exceptions.yml**：收录例外，仅两条——`cuopt-developer`（"Contributor-facing skill, intentionally uncataloged, per cuOpt team 2026-06-01"，owner rgsl888prabhu）与 `nvidia-skill-finder`（"Catalog infrastructure router skill; maintained via direct PR"，owner jdudash）（`catalog-exceptions.yml:12-21`）。文件头注释说明执法机制：skills/ 下任何目录若不在 components.d 注册、不在 manual-components.yml 手工清单、也不在本例外清单，**每小时同步会直接剪除**（`catalog-exceptions.yml:1-10`）。

账本口径注意：`ls skills/` = 394 目录（含 cuopt-developer），而 versions/benchmarks 都只记 393——例外技能"在目录但不入账"是设计行为，不是数据丢行。

## 3. 治理四件套之二/三/四：信任管线四层证据 + 签名链 + 技能卡

docs/ 九篇文档（挂 docs.nvidia.com/skills，Fern 实例 `fern/docs.yml:3-5` custom-domain）讲一个完整信任框架。总纲 `agent-skill-trust-pipeline.mdx` 的立论：技能是新的供应链攻击面（"a skill can ask an agent to run commands, read files, call tools…"，`docs/agent-skill-trust-pipeline.mdx:6-7`），管线的存在就是为了**把技能自述换成评审者可核验的证据**（:10），五段问答表把证据钉死（:12-17）。四层协同：

1. **扫描（SkillSpector）**：68 个漏洞模式 × 17 类（prompt 注入/数据外泄/提权/供应链/过度代理/memory poisoning/MCP 工具投毒等，`docs/scanning-agent-skills.mdx:15-33`），支持 Git 仓/URL/zip/目录/单文件五种目标（:11），接 OSV.dev 活查依赖漏洞（:35）。关键架构事实：**SkillSpector 是 SkillEvaluator 的 Tier 1，不是并列工具**（`docs/agent-skill-trust-pipeline.mdx:21-22`）。
2. **评测（SkillEvaluator 三层）**：Tier 1 确定性校验（schema/license/PII/Unicode+安全扫描，可一票否决）；Tier 2 语义查重防同能力双名发布（advisory）；Tier 3 沙箱内真 agent 带技能/不带技能双跑任务集，差值即技能的实测贡献（`docs/evaluating-agent-skills.mdx:16-20`）。金句："A skill can pass every security check and still make an agent worse. Tier 3 is where that shows up."（`docs/agent-skill-trust-pipeline.mdx:30`）。五维度打分：security/correctness/discoverability/effectiveness/efficiency，格式 `baseline → with skill (change)`（`docs/evaluating-agent-skills.mdx:33-36`）；PASS 定义 = 每个配置维度在至少一个受支持 agent 上通过（:38）。评测任务集必须随技能发布在 `evals/evals.json`（兼容 `evals/*.json`、`eval/*.json`、`benchmark/evals.json`），且**必须包含负例**（agent 正确行为是不用该技能）（:23-28）。
3. **签名（OMS 分离式）**：采用 OpenSSF Model Signing 格式，扩展 Sigstore bundle 到目录树级（`docs/signing-agent-skills.mdx:7-9`）；签名文件 `skill.oms.sig` 放技能目录顶层（:11-19），签名后加文件严格校验应失败——"That is the point"（:23）。验证三输入：技能目录 + skill.oms.sig + 根证书（:26-30）。信任锚 `nv-agent-root-cert.pem` 实测解码：**ECDSA P-384 / SHA-384 自签 CA**，Subject=Issuer=`CN=NVIDIA Agent Capabilities CA, O=NVIDIA Corporation`，`CA:TRUE`，有效期 **2026-04-01 → 9999-12-31（事实永不过期）**。消费端验证命令在 `README.md:249-256`：`model_signing verify certificate SKILL_DIR --signature ... --certificate_chain nv-agent-root-cert.pem --ignore_unsigned_files`。同步管线会丢弃缺工件的技能（`README.md:241-247`：SKILL.md + skill-card.md + skill.oms.sig + Tier-3 数据集 + BENCHMARK.md 五件强制）。
4. **技能卡（Skill Card）**：人类可读的接受面——"A scan report tells reviewers what automated checks found. A signature tells users whether the artifact changed. A skill card tells humans what they are accepting."（`docs/skill-cards.mdx:5-7`）。11 节最小模板（Description/Owner/License/Use case/Deployment geography/Risks/Skill output/Ethical considerations 等，:13-25）。发布检查清单 `release-checklist.mdx` 给出 Tier 1 的精确扫描范围：evals//results//__pycache__ 等树整体跳过（:28-33），skill.oms.sig/skill-card.md/benchmark.md 的单文件 finding 被过滤（:35-37），"Only findings inside this scope are release-gate findings"（:39）——即独立跑 skillspector 比发布门更宽，复现门控行为要用 SkillEvaluator。

把"生成技能卡"本身技能化的 meta 操作也存在：`skills/skill-card-generator` 用捆绑脚本 discover_assets.py→render_card.py→validate_submission.py 三步出卡（`skills/skill-card-generator/SKILL.md:62-66`）。

## 4. 插件与多市场分发：目录如何变成产品

分发线三段：**plugins.d/ 源定义 → build-plugins.py 生成 → 三平台市场清单**。plugins/README 明确"每个子目录都是由 plugins.d/ 的源定义经 build 脚本生成的自包含插件"（`plugins/README.md:3-5`），除 curated 模式外全部每次构建重生成（:18-21）——而 curated 模式（目录内自带 .skills-manifest.yml）**当前无人使用**，nvidia-skills 插件是 catalog 驱动、源自 `plugins.d/nvidia-skills.yml`（版本 1.4.0），同时发 Claude/Codex/Cursor 三个官方市场（:29-33）。

nvidia-skills 插件本体只捆绑一个技能——nvidia-skill-finder 的独立副本（含自己的 SKILL.md、skill-card.md、skill.oms.sig、18 条路由评测 evals.json、taxonomy-routing.md 分类路由参考、openai.yaml 接口定义，见 `plugins/nvidia-skills/skills/nvidia-skill-finder/` 全套 7 文件）。仓库根三个 marketplace.json（`.claude-plugin/`、`.cursor-plugin/`、`.agents/plugins/`）都叫 **nvidia-official** 市场，plugins[0] 指向 `./plugins/nvidia-skills`（`.claude-plugin/marketplace.json:2-17`）。

nvidia-skill-finder 是全仓的路由器：触发面覆盖 GPU/Jetson/JetPack/CUDA/NIM/NeMo/Omniverse/Isaac/RAPIDS/cuOpt/Dynamo/Holoscan/TensorRT/DeepStream/VSS/TAO/NGC 全产品词（`skills/nvidia-skill-finder/SKILL.md:3-5`），SKILL 主体分 Purpose/When to Use/Implicit Invocation Constraints/When NOT to Use/Instructions/Recommendation Format/Confidence Rules 七节（:14-169）。它的路由参考自我限定："It is a stable routing lens, not a full skill catalog. Always check the live catalog before naming a specific skill to install."（`plugins/nvidia-skills/skills/nvidia-skill-finder/references/taxonomy-routing.md:3-5`），内含 Stable Catalog Lanes（:7）/Matching Heuristic（:58）/False-Positive Checks（:72）三节。

## 5. 九大技能族：394 技能的版图

图谱 L05-L14 十层覆盖 393 目录技能 + 1 例外，按产品前缀精确计数（ls 实测）：

| 族 | 数量 | 一句话 |
|---|---|---|
| TAO 视觉训练 | 75 | 31 个 train-* 模型 + 7 finetune + DEFT 数据飞轮 + AutoML + 5 运行平台 |
| DOCA 网络栈 | 60 | BlueField DPU/NIC 全家：部署 13 + 数据面库 30 + 服务工具 17（`README.md:141` DOCA 行全列） |
| NeMo 训练工程 | 49 | mbridge 20 + relay 10 + automodel 4 + rl 4 + fabric 2 + retriever 2 + mcore 5 + nemoclaw 1 + launch-nemo-rl 1 |
| Nemotron 语音+NVFlare 联邦 | 15 | 语音 6（原 Riva）+ 联邦 9 |
| Jetson 边缘 | 38 | 问卷→set-target→BSP 链→烧写→9 个 customize + derive-carrier→LLM/视频服务 |
| Holoscan/Isaac/HSB 实时 | 17 | Holoscan 安装 5+setup、HoloHub 3、Isaac 1、HSB 7（含 SystemVerilog IP 线） |
| 医疗影像+生命科学 | 37 | BioNeMo NIM 10 + KerMT 蛋白训练 8 + 临床影像 nv-* 10 + DICOM 3 + 临床 ASR 飞轮 4 + medtech 证据导出 1 + 其余 |
| 视频分析 | 28 | DeepStream 6 + VSS 15（v3.2.x）+ RTVI 3 + AMC 标定 4 |
| 物理 AI 仿真 | 31 | i4h 机器人飞轮 14 + PAIDF 6 + physical-ai 6 + FoundationPose 2 + Omniverse 3 |
| 长尾 16 小族 | 43 | Earth2Studio 7/cuOpt 7/TileGym 7/Dynamo 4/RAG 3/Warp 3/CUDA-Q 2/PhysicsNeMo 2/cuDF/DALI/Data Designer/G-Assist/RTX Remix/portfolio/skill-finder/card-generator |

（医疗 37 的构成 ls 实测：bionemo- 19 + nv- 10 + dicom- 3 + digital-health- 4 + medtech 1。）几条主线走读：

**TAO 工厂**：`tao-setup` 是会话入口——"Run this first when the TAO skills were installed individually"（`skills/tao-setup/SKILL.md:3`）；`tao-launch-workflow` 是一切副作用操作的强制预发射门，定义 submit/status/logs/cancel 四动词契约（`skills/tao-launch-workflow/SKILL.md:3-13`，Non-Negotiable Launch Gate 节 :36，Four-Verb 节 :75）；`tao-list-capabilities` 从打包的 manifest 回答"Skill Bank 能干什么"（`skills/tao-list-capabilities/SKILL.md:3-7`）。运行平台五选：k8s Job（`skills/tao-run-on-kubernetes/SKILL.md:3`）、SLURM+Pyyx/Enroot+Lustre（`skills/tao-run-on-slurm/SKILL.md:3`）、Brev 实例（`skills/tao-run-on-brev/SKILL.md:3`）、本地 virtualenv 免容器（`skills/tao-run-on-virtualenv/SKILL.md:3`）、docker。

**DOCA 栈**：`doca-flow` 主数据面——match/action pipe 硬件编程，且立了"交付物必须用 DOCA Flow 而非内核 tc/iptables"的不可协商条款（`skills/doca-flow/SKILL.md:25`）与"每个 API 名都要对安装头文件核验"的地规（:67）；`doca-dpa` 讲 DPA 主核编程（DPACC 镜像、DPA 线程、kernel_launch、comm vs verbs 选型，`skills/doca-dpa/SKILL.md:4-16`）；`doca-gpunetio` 把 CUDA kernel 直接接 NIC 队列。技能普遍带"Example questions/Audience/When to load/What this provides/What it deliberately does not ship/Loading order"的强结构（如 `skills/doca-dpa/SKILL.md:51-329`）。

**Jetson 设备线**：`jetson-quick-start` 一个点选问卷收敛需求（`skills/jetson-quick-start/SKILL.md:3-4`）→ set-target 切目标平台 YAML（`skills/jetson-set-target/SKILL.md:3`）→ flash-image 经 flash.sh 烧 RCM 模式 DUT（`skills/jetson-flash-image/SKILL.md:3`）；硬件定制 9 个 customize-*（camera/clocks/fan/mgbe/nvpmodel/pcie/pinmux/uphy/usb，`skills/jetson-customize-nvpmodel/SKILL.md:3-4` 为例）+ jetson-derive-carrier；服务侧 `jetson-llm-serve` 在 Thor/Orin JP7.2+ 拉上游 vLLM、老 Orin 用 NVIDIA-AI-IOT 分支（`skills/jetson-llm-serve/SKILL.md:3`），`jetson-speculative-decoding` 加 EAGLE-3 推测解码治 TPOT 瓶颈（`skills/jetson-speculative-decoding/SKILL.md:3`），`jetson-memory-audit` 量 DRAM/NvMap（`skills/jetson-memory-audit/SKILL.md:3`）。

## 6. 同步管线：components.d 注册制与防孤儿手术

上游产品团队在 `components.d/`（49 个 yml）注册自己的技能来源——如 `components.d/cudf.yml`：name=cuDF、repo=rapidsai/cudf、skills 映射到 catalog 目录。Physical AI 团队是特例：源仓私有、"pull 会泄未发布材料"，所以妥协为直接向本仓提 PR，登记在 `manual-components.yml`，文件头赫然写着"TEMPORARY — remove after Computex 2026"（`.github/scripts/manual-components.yml:5-16`）。

同步管线有个被注释钉死的历史坑：sync 只写 components.d 声明的目录、从不删除注销目录——"Teams consistently assume deregistration removes the catalog copy (Dynamo, TAO/tao-run-on-lepton, and cuOpt all hit this)"（`.github/scripts/prune-orphans.sh:7-15`）。prune-orphans.sh 就是把这个假设变真：components.d 解析失败则整轮跳过剪枝（防误删）、单轮超 PRUNE_CAP 则全不删只告警（:22-27）。

## 7. 诚实面：12 个非 PASS、19 个无结果、FAIL 巡礼

目录不隐藏失败：12 个非 PASS 技能（11 FAIL + 1 INCOMPLETE）全部保留在目录、带 BENCHMARK.md 与图谱 eval-exception 标签（12 节点），tour 第 16 步专门带人巡礼。两种 FAIL 形态要区分：

- **缺证据型 FAIL（6 个）**：dynamo-recipe-runner/dynamo-troubleshoot/earth2studio-create-prognostic/rag-blueprint/rag-eval/physical-ai-infrastructure-setup-and-resilient-scaling——报告里明写"Tier 3 live agent evaluation: not available in this report"（如 `skills/rag-blueprint/BENCHMARK.md:12-13`），它们同时也在 19 个 skills_without_results 清单里。
- **真 findings 型 FAIL（5 个）**：tilegym 三件（`skills/tilegym-cutile-python/BENCHMARK.md:16-17`："Skill owners should address the applicable findings below and rerun NVSkills-Eval"）、earth2studio-data-fetch、hsb-flash。hsb-flash 最有意思：codex 侧 Correctness +49pp / Effectiveness +69pp / Efficiency +28pp（`skills/hsb-flash/BENCHMARK.md:55-61`），却被 Tier 2 查重抓出 references/phase-details.md 内部六段重复内容的 HIGH DUPLICATE（:82-95）——**FAIL 判决可以由文档质量问题主导，与 uplift 数据背离**，读 BENCHMARK 不能只看 verdict 行。
- **INCOMPLETE（1 个）**：accelerated-computing-cudf，"Required evidence is missing"（`skills/accelerated-computing-cudf/BENCHMARK.md:3`），双层证据未跑完不具发布完备性。

## 8. 新人上手路径与图谱口径陷阱

**推荐路径**（=tour 顺序）：①README+skills/README 建立目录观（step-01）→ ②三本账+例外清单（step-02）→ ③④信任管线四层+签名链（step-03/04）→ ⑤⑥文档站+插件分发（step-05/06）→ ⑦skill-finder 路由透镜（step-07）→ ⑧-⑮按需进九大族 → ⑯FAIL 巡礼收尾。

**口径陷阱四条**：
1. **白名单三件套**：本图谱 `.understandignore` 只保留每技能 SKILL.md/BENCHMARK.md/README.md（`/.understandignore`），references/evals/assets/scripts 全裁——实测仅 3 个技能带 README.md（deepstream-import-vision-model、deepstream-profile-pipeline、hsb-ip-def），故技能文件面=394×2+3=791。引用技能深层资产必须回仓核实。
2. **bundled 提取器缺失**：skill-card-generator 的捆绑脚本（discover_assets.py 32.6KB、render_card.py、validate_submission.py）在盘上存在（`skills/skill-card-generator/scripts/`）但不在图谱扫描集内——图谱对"技能自带脚本"零覆盖，这是白名单口径的代价，不是仓库缺件。
3. **393 vs 394**：账本（versions/benchmarks）与目录数差 1 = cuopt-developer 例外；18 个 skills.sh 分组、图谱 14 层、README 产品表（`README.md:113` 起）是三套正交分类，混用会数不清。
4. **related 边的族偏置**：图谱 380 条 related 边中 347 条（91%）是同族前缀内连接（TAO 连 TAO、DOCA 连 DOCA），跨族协作关系主要靠根目录数据面连接表达——做跨域分析时别把族内链式当跨域信号。

**先看五个文件**：`README.md`（目录总览+验证命令）、`docs/agent-skill-trust-pipeline.mdx`（治理总纲）、`skills/tao-launch-workflow/SKILL.md`（技能工程的范本：四动词契约+发射门）、`plugins/nvidia-skills/skills/nvidia-skill-finder/references/taxonomy-routing.md`（全产品路由透镜）、`skills/hsb-flash/BENCHMARK.md`（评测报告结构与 FAIL 语义的活教材）。
