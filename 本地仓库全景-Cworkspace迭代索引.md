---
card_id: WS-PANORAMA
title: "本地仓库全景：C:\\workspace 79 行账本（55 磁盘 + 24 墓碑）"
universe: 元理论
burke:
  scene: "C:\\workspace 56 个顶层条目（含 work4ai）——同一双手在 2026 年 6–12 月用 AI 批量生产的知识生态；07–08 爆发期与 09–10 RL 域脉冲期均已冻结，11 月活跃集中于 ai 书库消化与 math / essence 新仓"
  agent: "把整个 workspace 当复杂系统治理的架构师"
  agency: "v2 流水线（inventory.tsv → outline → render_prompt → 分批 agent → validate_cards → build_panorama）+ 用例卡方法"
  act: "79 条目账本：活的刷新、死的立碑、缺的补齐、非资产归档列名"
  purpose: "盘点姊妹目录资产、建立互链网络、识别风险（未提交/虚标/腐烂）"
  tension: "资产已存在，缺的是边——More Is Different，网络价值在连接"
  arc: [总表, 横断结论, 合并清单, 风险, 复现, 历史去向, 刷新日志]
  status: done
  refs:
    - "账本: .research/workspace-repos/inventory-2026-12.tsv（79 行 = 55 磁盘 + 24 墓碑）+ inventory-meta.yaml（分类真值）+ ghosts-2026-12.tsv（15 个已消失名字去向）"
    - "卡片: .research/workspace-repos/results/*.json × 73（37 新 full + 12 diff 刷新 + 24 墓碑）"
    - "流水线: build_inventory.py → build_outline.py → render_prompt.py（prompts/）→ validate_cards.py → build_panorama.py"
    - "设计: docs/superpowers/specs/2026-12-01-workspace全景v2刷新-design.md；计划: docs/superpowers/plans/2026-12-01-workspace全景v2刷新.md"
    - "姊妹篇: 复杂系统迭代work4ai.md（网络治理理论）、用例库/、Agent框架案例/deepseek-harness插件化框架"
updated: 2026-12-01
---

# 🗺 本地仓库全景：C:\workspace 79 行账本

> **2026-12-01 v2 刷新**：v1（2026-08-15）20 仓快照 → 79 行账本 = 55 磁盘条目（A12/B16/C13/D8/E6，以 inventory.tsv 为准）+ 24 墓碑。v1 卡刷新 12 张 diff、新登 37 张 full、墓碑 24 张立碑、E 层 6 条附录列名。
> 账本真值：`.research/workspace-repos/inventory-2026-12.tsv`；卡片：`results/*.json` × 73（validate_cards.py --strict exit 0）。§6 六仓收编备案原文保留。

> ⭐ **2026-09-10 收编落地**：本文件点名的 16 个源（csdiy/essence/neo-os/paper-os/math/math-expert-pro/leemiracle/LLVM项目研究/llvm_experiments/infoq×2/deepseek-harness/ML-Interviews/fastisslow/economy 等）已整体收编进 [`code领域/`](code领域/README.md)（九区总宇宙，~46,000 文件入库，逐源对账，原文件夹已删除；csdiy github-repos 21G、LLVM monorepo 2.14GiB、两批 PDF 按用户决策留索引卡不迁）。本文的下表对这 16 源而言已是**历史快照**；其余 5 仓（growth-hub/ai-atlas/mips-sim/world-ai4sci-math/gongwen-mastery 等）状态不变。

> **2026-08-15 全量深读完成**：A 层（自有 AI 项目）5 + B 层（自有知识库）8 + C 层（外部参考库）7 = 20 仓，每仓一张结构化用例卡（七大类字段 + 证据锚点），另加今日已合并的 deepseek-harness 共 21 仓。
> 原始卡片：`.research/workspace-repos/results/*.json`（本文件是唯一入库入口，孤儿率为零）。

## 0. 一句话总纲

**C:\workspace 不是 20 个孤立文件夹，是一个"AI 辅助知识生产实验室"的化石层**：几乎每个库都是 1-4 天单日冲刺的爆发产物，work4ai 是其中被显式依赖的方法论 hub——资产已经存在，缺的是边。

**2026-12-01 温度曲线补读**：v1 索引点名的 07–08 月爆发期四仓——ai-atlas（末次提交 2026-07-14）/ growth-hub（07-16）/ ai-os-dd（07-22）/ agi-venture（非 git，mtime 07-29）——至今冻结、零迭代；同列的 essence 已非 v1 所指（旧仓 2026-09-10 入 `code领域/08-世界本质/essence/`，现仓为 2026-10-25 新建，末次提交 2026-11-17、活跃）。09–10 月的 RL 研究域脉冲（rl 非 git、末次修改取 mtime 10-11 / rl-v2 末次提交 10-17 / model 与 model-v2 末次提交 09-29）至 12-01 均已越 30 天线转为冻结。按账本，55 磁盘条目中 status=活跃 仅 9（full 7：ai / network / math / essence / master-equivalent + C 层外部仓 cracking-the-data-science-interview / aima-experiments；appendix 2：_archive-2026-12 / AGENTS.md），full 卡 49 张中冻结 34、冻结(有未提交) 8。work4ai 的 hub 地位经六仓 / 16 源两次收编强化，但出边仍只在仓内——本文件是唯一系统性回链。

## 1. 总表（79 条目 × 本质 × 动作 × 状态）

<!-- table:start -->
| 层 | 条目 | 一句话本质 | 建议动作 | 状态 |
|---|---|---|---|---|
| **A · 自有 AI/研究项目** | | | | |
| A | **rl** | 2026-09 单月脉冲式爆发的『RL 文献工程 × 论文机制 toy 复现实验战役』工作区：以 2.46 万篇论文全文 + 525 个仓库语料（_collected/，约 29GB）为口粮，向上长出 rsi_lab（RSI 三篇 NAA… | 桥接互链 + 精选合并（组合）。理由：rl 是 C:\workspace 中唯一有实质实验产出与论文级资产的自有 A … | 冻结 |
| A | **ai-os** | 一个由 ECC（Everything Claude Code）多 agent 流水线在 2026-05-29~06-06 一周内批量生产的『AI 平台研究总壳』：9 个子项目各配一篇 20–50 KB 的 RESEARCH_REPORT.… | 仅索引 + 桥接互链 + 精选合并（组合）。理由：(a) 17.6 GB / 20 万文件主体为上游克隆与构建产物，w… | 冻结 |
| A | **rl-v2** | 用户 RL 研究的『主战场』工作区：以 CS329A 17 讲逐论文深读（papers-deep-dive 106 件）+ 1,155 张 agentic-search/RL 语料卡为知识底座，用『假设账本 H1-H18 → 预登记可证伪… | 桥接互链 + 精选合并（组合），learning/ 外部克隆与 62MB 语料仅索引、不合并。理由：①rl-v2 是用… | 冻结(有未提交) |
| A | **ai** | 一个以『AI agent 舰队逐本消化本地书库』为主战役的个人研究工作仓：三条书库战役线（math-series 105 本收官 / math-lib 3875 件·74 本完工 / physics-series 1950 件·10 本完… | 桥接互链 + 精选合并（组合）。理由：(1) 本仓是 A 层活跃研究仓（末提交 11-29、OCR 批处理仍在产出、多… | 活跃 |
| A | **model** | 模型域个人创新研究的『双主线作战账本』：A 线 Byte-Matryoshka（冻结嵌入模型每向量字节预算 B=d·b/8 下的维度×位宽联合选择，e01–e09 + D/O 系列全部在本机 4060 跑完，英文论文 draft v1.4… | 桥接互链为主 + 精选合并（组合），不整体收编。理由：①本仓是活跃度冻结但成熟度高的研究仓，带嵌套独立 git（硬约束… | 冻结 |
| A | **model-v2** | 模型域个人研究工作区的 v2 本位（2026-09-22 从 C:\workspace\model 全量迁入）：把 work4ai 的 17 个讲透/前沿目录冻结为参考语料，围绕「Byte-Matryoshka——每向量字节 B=d·b/… | 仅索引 + 精选桥接互链（组合），且合并面面向主线 C:\workspace\model 而非本目录。理由：①本目录已… | 冻结 |
| A | **sci-os** | 四层本体（数理化生）知识图谱的个人基础科学基础设施：vault/ 中 52 个 Markdown+YAML 节点以 depends_on 构成受层级偏序约束的 DAG（66 边、4 根），sci CLI 把三条本体假设（数学=通用语言→层… | 精选合并 + 桥接互链 + 仅索引（组合）。理由：①精选合并——chemistry/biology 20 节点是 wo… | 冻结 |
| A | **ai-atlas** | 以00-11编号模块组织的AI学习'总入口'全景知识库——用知识图谱+分级资源索引+前沿雷达+选型决策树覆盖'学AI/用AI/追前沿/选方向'四条路径，是work4ai讲透系列（深度型）的广度型姊妹库，由ai-mentor辅助在三天内批量… | 部分合并+互链组合。理由：两库同工作区、同生态，主题重叠高但定位互补——work4ai讲透X是深度层（单主题拆成5-1… | 冻结(有未提交) |
| A | **AI编译器研究** | 『飞腾三件套』之三：用 19 专家 × 7 异质透镜 × 7 第二期专题把 AI 编译器全栈（PyTorch/JAX/TF → MLIR/StableHLO/TVM/Mojo → CUDA/ROCm/国产 NPU/移动端 → IREE/O… | 精选合并 + 桥接互链 + 仅索引（组合）。理由：(a) 本仓是 C:\workspace 中唯一系统覆盖 AI 编译… | 冻结 |
| A | **Paper2Agent** | 斯坦福 James Zou / Jonathan Pritchard 组发表于 Nature 2026（DOI 10.1038/s41586-026-11044-y）的『论文→AI Agent』框架的开源实现：以 Claude Code … | 仅索引 + 精选桥接互链（组合），不合并源码、不改克隆。理由：①这是外部项目（github.com/jmiao24/P… | 冻结 |
| A | **ai-os-dd** | 单人AI×OS深潜研究仓：从'个人能不能做AI-Native Linux发行版'的商业尽调（针对银河麒麟aarch64用户画像）出发，深挖到attention×OS同构与Lean4形式化Linux（FormalLinux），最终收敛为78… | 桥接互链为主+精选单篇合并。理由：ai-os-dd本质是研究/尽调项目仓而非学习知识库，主体资产（FormalLinu… | 冻结(有未提交) |
| A | **AI基础设施研究** | 『飞腾五件套』收官之作：按七层 AI 基础设施价值链（算力→互联→存储→调度→训练→推理→MLOps）铺开 23 个专家视角 + 7 个异质透镜 + 6 个第二期专题的『系统工程整合层 + 国产全栈』全景地图——分工宪法与准入测试写得一流… | 桥接互链 + 精选合并（组合），不做整体收编。理由：①本库独有价值是『七层价值链分工宪法 + 特异性测试』与『调度/容… | 冻结 |
| **B · 自有知识库** | | | | |
| B | **network** | 以 15 本网络/Unix 经典书为底座、经『审计→读厚→实验』三段式工程化打磨的五层网络知识体系（书籍层→T1–T8 主题层→前沿精读层→十年论文地图→RFC 解析层）加一个 36 实验纯 stdlib 协议实验集与一篇 System-… | 桥接互链 + 精选合并（组合）。理由：①仓活跃（末次 2026-11-14、951 commits、论文在投），不应整… | 活跃 |
| B | **sci** | 一个以『B站课程 → 转写真值源(raw/) → 深度笔记(study-notes/) → 方法论蒸馏(methodology-distilled v1.3)』为流水线的科研技能学习库：把 7 个 B站/Stanford 课程（约 250… | 桥接互链 + 精选合并（组合），不整体收编。理由：①sci 是『技能学习域』工作区且与 rl-v2 显式分工（ai-r… | 冻结 |
| B | **政治** | 一个扁平、无 README、无索引、无笔记的个人政治学电子书库：73 本以 Z-Library 批量下载为主（21 本文件名带 z-lib 标记）的 PDF/EPUB/MOBI 原典，核心是政治学教材+中国政治史+政治哲学三大簇（约 40… | 仅索引 + 桥接互链（组合，不合并）。理由：①硬约束——work4ai/.gitignore 第 136 行 `*.p… | 冻结 |
| B | **math** | 2026-10-25 新建的『数学双轨工作区』（D13 裁定，README.md:3）：深耕轨 math-analysis 用 40 张『教材图谱卡』把阿黑波夫/Rudin 三部曲/张筑生/Apostol/汪林反例/变分三态等分析学经典按… | 桥接互链为主 + 精选合并（组合）。理由：①本仓处于活跃生产期（194 commits/2 月，工作树有在途 GTM1… | 活跃 |
| B | **essence** | 『全机学习内容直觉化流水线』的控制面：一份方法论（METHOD.md 三件套=第一性原理/费曼/3b1b 分镜 × 知识类型学 × 费曼协议 × 3b1b 五问）+ 一个零依赖 checker（节头检测→LEDGER.tsv/DASHBO… | 桥接互链 + 仅索引（组合），不合并代码与账本。理由：①本仓是『活的方法论+判定器』控制面，正以 roots.json… | 活跃 |
| B | **growth-hub** | 一个以「单一真相源 + 可验证」为设计原则的个人成长知识库：用模板化写入、全局索引登记制和 arxiv/World Bank API 验证脚本，把收藏夹变成可被 opencode/ai-mentor 检索增强的第二大脑 | 桥接互链 + 治理借鉴（组合）：内容不合并（领域为个人成长，与 AI 不重叠且深度不及 work4ai 专精单元）；但… | 冻结(有未提交) |
| B | **agent-guide** | 一套用智谱 GLM-5.2（coding-plan 端点）实测跑通的 AI Agent 开发者教程：9 课渐进（mock ReAct→真实 LLM→Function Calling→记忆→规划→MCP→多 Agent→评估护栏→生产化）+… | 桥接互链 + 精选合并（组合），源目录保留原位。理由：①本仓对 work4ai 的独特增量集中在三块——GLM 推理模… | 冻结 |
| B | **master-equivalent** | 一个考试倒逼、后被 essence『三件套』整体重铸的个人备考知识库：4 月用真题统计驱动的 md 计划+知识点打掉英语与计算机统考，7 月进化出『扫描教材→PaddleOCR 全书解析→章节切分→闪卡/摘要/模拟卷自动生成』的知识加工流… | 仅索引 + 考古参考（组合）。理由：领域跨界（申硕统考+政治校内课）内容对 AI 学习知识库无直接养分，整体合并无意义… | 活跃 |
| B | **exam** | 一份面向『同等学力申硕全国统考』（英语 + 计算机科学与技术两科）的 30 天冲刺个人备考知识库：用 2012-2025 真题频率把考点压成星级优先级表与逐日任务清单（约 6000 词 / 700 词组分日背诵、六科知识点详解、必考大题模… | 仅索引 + 精选桥接互链（组合）。理由：①这是面向『同等学力申硕』这一特定考试的个人备考库，英语部分与 work4ai… | 冻结 |
| B | **社科** | 一台『从未点火过的认知引擎』：以 T0-T4 分层把 30 个社科学科 + 因果推断方法 + 中国/全球议题 + 自我实现工具熔成 763 篇 md 的个人认知系统，2 天内由 ai-mentor 批量生成到 746 文件，再用一份极诚实… | 仅索引 + 精选桥接（组合）。理由：①主体 763 篇是 2 天内批量生成的遍历卡，自审评分 1.0-4.0/5、自认… | 冻结 |
| B | **自然科学** | 一套由 ai-mentor + Hermes 双 agent 在 2026-07-26/27 两天内批量生成的『自然科学全景认知系统』：以 T0-T4 五级学科分层 + 四阶段闭环（遍历→深入→综合→反思）为骨架，600 篇 md/10 … | 桥接互链 + 精选合并 + 仅索引（组合）。理由：①主体学科层（00 / 10 / 90 / 91 / 92 / 93… | 冻结 |
| B | **harness-meta** | 用户 agent 工作元规则的唯一权威源：把 walkinglabs《Learn Harness Engineering》中文站 27 页（14 讲 + 4 篇 harness 设计拆解 + 8 个项目页）整站抓成 HTML、抽成纯文本（… | 桥接互链 + 仅索引（组合），不合并。理由：①概念层重叠高——walkinglabs 14 讲已被 harness工程… | 冻结 |
| B | **gongwen-mastery** | 用「本质→操作→实战」三层架构把公文/申论/遴选应试知识重构为治理逻辑体系的知识库：以 essence 治理框架为理论地基、费曼自测为质量门、四索引为导航；内容质量与结构纪律真实可信，但 README 的规模宣传（163 万字/1000 … | 仅索引 + 桥接互链（组合）：不合并内容（公文/申论领域与 AI 无重叠）；①登记为「知识工程实践样本」——三层讲解模… | 冻结(有未提交) |
| B | **ai-lab-landscape** | 一座用 CSRankings 量化数据 + 三档 delegate prompt 模板在单日内人机协同量产 155 篇全球 AI 实验室档案与综述的『批量调研工厂』——比结论更值钱的是它把『防幻觉纪律 + 分层投入 + 证伪式预测』工程化… | 桥接互链为主 + 数据资产定点合并。理由：①B 层自有调研产出且单日冻结，全量并入会让 work4ai 背上 3.3M… | 冻结 |
| B | **AI学习路线_深度版** | 一份把 AI/ML 学习路线从『资源列表』改写成『为什么』的 14 篇单文件长文集：每篇用『定位五问→§0 导言→核心机制→学习路径→常见误区→参考资源→第一性原理/费曼/3b1b』的固定骨架，对一个 AI 子领域做 3,600~6,70… | 合并 + 桥接互链（组合）。理由：①体量小（261 KB / 15 文件）、零代码、零外链、纯 md，整目录迁入成本低… | 冻结 |
| B | **agi-venture** | 一份『以变现为终』的 AGI 个人战略操作手册骨架：用 NORTH_STAR 三曲线（就业/赚钱/创业）×五阶段路线图，把本地已有的 7+ 个学习仓库编排成变现导向行动计划——决策框架层写得极精（选型树/机会矩阵/方法论矩阵），但一次性生… | 桥接互链 + 精选合并（组合）。理由：agi-venture 的独特价值是『决策框架层』——agent-pattern… | 冻结 |
| **C · 外部参考库** | | | | |
| C | **kylinos** | 作者 2021–2022 年在银河麒麟 KylinCloud 云平台产品线的工作目录快照：106 个从内网 Gerrit（dev.kylincloud.me:29418）克隆的仓库——过半是 OpenStack Queens 系（kc/q… | 仅索引 + 精选摘录（组合）。理由：①体量 3.5 GB/20 万+文件（FILE_CAP 截断）、约 95% 为上游… | 冻结 |
| C | **android-os** | 一个『AOSP NNAPI 源码阅读工作区』：并排克隆了 Android 神经网络栈的 5 个上游仓（现行主线模块 packages/modules/NeuralNetworks、旧位置 frameworks/ml、HAL 接口定义 ha… | 仅索引 + 桥接互链，外加一次小规模精选合并（组合）。理由：①99% 内容是上游生产代码，不是知识资产，重新克隆即可得… | 冻结 |
| C | **CNTK** | 微软 2015 年开源的 C++ 深度学习框架——用有向计算图 + CPU/GPU 双引擎矩阵抽象把内部语音识别基础设施泛化成通用 DL 工具包，2019 年让位 ONNX/PyTorch 生态主动退役，是第一代深度学习框架大战（2015… | 考古参考 + 仅索引（C 层不合并）。2026 年去留评估：考古价值真实但高度集中于约 5 处文件（README Di… | 冻结 |
| C | **phytium** | 飞腾（Phytium）ARMv8 国产平台的『厂商资料落地包』而非 SDK：主体是 D3000M NPU（FTN300，INT8 3.2TOPS）与嵌入式软件栈的中文厂商手册 PDF（65 份）、NPU 推理 runtime 的 aarc… | 仅索引 + 精选蒸馏（组合），不做源码合并、不搬 PDF、不改原目录。理由：①1.4GB 中约 45% 是 Arm 上… | 冻结 |
| C | **cracking-the-data-science-interview** | 一位高产数据科学博主2019-2020年间把'面试备考+读书工程'整个外化的个人学习仓库——表面是DS面试题库，实质是cheatsheet速查+按来源平台聚合的带公司标注题目+九本数据科学书籍官方代码仓库的整体拷贝（vendoring）三… | 索引+三件套层选题回收+上游考古参考（vendored部分不合并、不桥接）。理由：①时效：上游主体内容2019-202… | 活跃 |
| C | **Foundations-of-LLMs** | 浙大团队 2024 年出品的中文《大模型基础》系统教材仓库——六章 PDF 教材（语言模型→架构→Prompt→PEFT→模型编辑→RAG）+ 按章节组织的 238 条经典论文列表 + 12 期 60 篇 Arxiv 周报中文解读，本质是… | 仅索引 + 桥接互链（富化笔记）+ 先补备份。理由：①C 层外部教材且上游为 2024 年知识快照，work4ai 对… | 冻结 |
| C | **图形学** | 两个上游开源仓的 gitee 镜像快照，零自著内容：gltut 是 Jason L. McKesson《Learning Modern 3D Graphics Programming》全书——1.35 MB DocBook XML 教材正… | 桥接互链 + 仅索引（组合，不做代码合并）。理由：①本目录零自著内容，两子仓均为上游镜像（gltut/LICENSE … | 冻结 |
| C | **earthly** | '像 Dockerfile 和 Makefile 生了个孩子'（README 自述）——把 Make 的 target 复用模型嫁接到 BuildKit 的 LLB 层缓存执行引擎上，用 Earthfile 一份声明同时跑通本机与任意 C… | 仅索引 + 考古参考（C 层不合并）。2026 年去留评估：51.5MB 磁盘成本极低（约为 CNTK 的 1/10）… | 冻结 |
| C | **aima-experiments** | 作者自建的 AIMA 4e《人工智能：现代方法》全书『逐算法逐示例』学习实验工厂：先用两本 PDF 抽取 + 30 个子代理校对出 1090 条目清单（514 算法 + 576 示例）当骨干，再按『DESIGN 十四节 + run.py … | 桥接互链 + 仅索引（组合），不合并。理由：①本仓是进行中的自建学习项目（SP1 21/42，27 章未开始，断点台账… | 活跃 |
| C | **qiubaiying.github.io** | 第三方个人博客『柏荧的博客 / BY Blog』（qiubaiying）的 GitHub Pages 源码：基于 Hux 主题二次改造的 Jekyll 博客模板 v1.7.0（MIT，README.md:13），正文是 2016-2021… | 仅索引 + 考古参考（组合）。理由：①内容层（iOS/ObjC/Swift 博文）与 work4ai 的 AI/LLM… | 冻结(有未提交) |
| C | **mips-sim** | 以 MIPS 为线索横跨 MARS→qemu-user→TCG→gem5→qemu-system→KVM→Unicorn→Renode 八级工具栈的自建学习宇宙——表面是实验仓，实质是『63 章自著 CPU 教材 + 100 结构化视角 … | 桥接互链 + 选择性合并（并建议先做 git 收尾）。理由：这是 C 层中罕见的自有自著项目（63 章教材+100 视… | 冻结(有未提交) |
| C | **gluon-api** | 2017 年 10 月一次性公开发布的 Gluon 深度学习 API『纯规范、零实现』文档包——9 份 reStructuredText 接口参考 + 1 份 30 函数的 C 后端头文件，定义了 Block/HybridBlock『命令… | 考古参考 + 仅索引（组合）。理由：①无代码可跑、无可合并的实质知识——九份 rst 是 MXNet 已退役 API … | 冻结 |
| C | **tvm-test** | 一个 11 分钟即夭折的 TVM Relax 上手实验：唯一 notebook 在第 1 行 `import tvm` 就因 TVM 自身 FFI 绑定引用已被 NumPy 2.0 移除的 `np.float_` 而崩溃，手写的 784→… | 跳过（主）+ 仅索引（次）。理由：零知识产出（代码从未运行、无文档、无数据），不具备合并或桥接互链的价值——桥接互链需… | 冻结 |
| **D · 基建/工具/工作目录** | | | | |
| D | **k8s** | 一个自建的『CNCF Landscape 知识库本地镜像』：把 139 个云原生经典仓库浅克隆 + kubernetes.io 全量文档（en/zh-cn）+ 免费经典书（SRE/SWE at Google 合订本+EPUB）+ 规范性文… | 桥接互链 + 精选合并（组合），不整体收编。理由：①15.9G 中 >99% 是可重建镜像（139 浅克隆 + doc… | 冻结(有未提交) |
| D | **aiplugin-starkylin** | 麒麟（KylinOS）系统端侧 AI 插件框架 AICore 的工作正本仓：Android 宿主 Service 通过 AIDL 动态加载 ASR/TTS/Vision 插件 APK，自研 .aimodel「模型即包」格式（RSA 验签 … | 桥接互链 + 考古参考（组合），不合并。理由：①本仓是公司 GitLab（gitlab.kylincloud.org:… | 冻结 |
| D | **tools** | Lean 4.33.1 官方 Windows 独立发行版（x86_64-w64-windows-gnu）的本机解压副本：lean/lake/leanc 可执行 + 预编译 core 库（Init/Lean/Lake 三包，无 Mathli… | 仅索引 + 桥接互链（组合）。理由：tools/ 是外部工具发行版，不含自有知识，不可'合并'；其价值是①为 work… | 冻结 |
| D | **compute-network** | 一个『网络与内核可观测性』的工作目录，实质是两个上游仓的 clone（eunomia-bpf/bpf-developer-tutorial 与 wireshark/wireshark）外加 2026-10-11 一天内两次 harness… | 仅索引 + 精选合并（组合）。理由：容器 99% 体积是可再生的上游代码（两个公开仓、已知 commit），合并进 w… | 冻结 |
| D | **诚泰--工程部** | 一份 2014 年 7 月『诚泰』工程部的工作文件夹快照：98% 体积是 2014-07-10 单日连拍的 125 张物资清点照片（火村-蚌湖物资），其余为『广州交通信息化投资』项目的 9 张公交专用道/视频监控系统图与两张 Excel … | 跳过（不入库、不桥接，仅由全景账本列名）。理由：①零知识文本——136 文件中 134 张图片 + 2 张业务表，无 … | 冻结 |
| D | **hpc** | 名不副实的目录：名为 hpc，实为『Intel Hyperscan（高性能多正则匹配库 v5.4.2）源码浅克隆 + 两篇带精确行号坐标、经三方核查的中文深读（原理详解/知识图谱）』——是 CPU 侧 SIMD 性能工程与『正则编译器』的… | 合并（选粹档：仅 2 篇 md）+ 桥接互链（自动机理论 / XGrammar / tinyregex / 编译原理 … | 冻结 |
| D | **jetbra** | ja-netfilter 的 Windows 安装态副本：一个以 -javaagent 注入 JetBrains IDE 进程、用字节码改写替换 RSA 公钥并拦截授权校验请求的 Java agent 破解工具；它不是参考资料而是本机正在… | 跳过（不合并）+ 仅索引。理由：①零知识重叠、零文档、71% 二进制，没有任何可吸收的内容；②它是活跃的环境依赖而非归… | 冻结 |
| D | **script-tools** | 一次未成功的博客抓取残留：98 行 Python 脚本 kexue-fm.py 想把科学空间（kexue.fm）数学分类全站抓成 md+pdf，但两份产物均为空（md 0 字节、pdf 0 页）——脚本晚于产物 9 分钟的末次调试后再未成… | 跳过 + 仅索引（组合）。理由：①3 文件 4.3 KB、两产物为空、脚本 98 行可在十分钟内重写，没有任何值得合并… | 冻结 |
| **墓碑 · 已收编 / 已删除 / 去向不明** | | | | |
| 墓碑 | **math-expert-pro** | 一套「时间主轴×概念横切×数学家/从业者双透镜」的三维数学训练矩阵——把6-8年从AI速成者到研究级应用数学家的成长路径，工程化为18个编号模块+三重索引+多维进度追踪的自我训练操作系统 | → code领域/04-数学基础/math-expert-pro/（2803→2803 对账全平，2026-09-10 删源；main 侧 b77bb377a） | 已收编 |
| 墓碑 | **neo-os** | 通用复杂软件可解释性基础设施——用四层栈（L1 eBPF 事件本体 + L2 commit 蒸馏世界模型 + L2.5 Lean4 形式化规则 + L3 英文三层讲解）把 OS/浏览器/编译器/GPU/数据库的运行时行为翻译成可证明、可证… | → code领域/07-软件可解释性/neo-os/（87→87 对账全平，2026-09-10 删源；main 侧 b77bb377a） | 已收编 |
| 墓碑 | **tech-insight** | [v1 未登记] | → code-projects/tech-insight/（全量，2026-09-09） | 已收编 |
| 墓碑 | **world-ai4sci-math** | 一份约 133 万字、1152 个 arXiv 引用全部一手核实的『世界大模型 × AI4Science × AI4Math』全景深度调研卷，配 118 个可运行实验、约 50 个研究课题、10 条学习路径与统一 Thesis——不是笔记… | → code-projects/世界模型与AI4Sci调研/（选粹 29.8%，2026-09-09） | 已收编 |
| 墓碑 | **economy** | 一个『幽灵项目』的档案壳：本地只有README交付物总索引+CHANGELOG编年史+AI项目记忆卡三件元文档，却完整记录了远端本体 ~/ai/economy（git，30 commits，42文件=33md+9py，~55K词）『五域调… | → code领域/09-投资与经济/economy/（3→2，.opencode 缓存豁免，2026-09-10 删源；main 侧 b77bb377a） | 已收编 |
| 墓碑 | **political-studies** | [v1 未登记] | → code-projects/政治学研修/（全量，2026-09-09） | 已收编 |
| 墓碑 | **social-laws** | 按『子领域』而非『方法』组织的社科规律实验室：把弱连带、合作涌现、帕累托不平等、革命相变、Arrow不可能、文化演化、城市标度等每条社会规律，逐条写成『历史→直觉→数学→可运行Python→批判』五段式规律卡，再用21篇CSSCI真实顶刊… | → code-projects/社会规律计算实验室/（选粹，2026-09-09） | 已收编 |
| 墓碑 | **Machine-Learning-Interviews** | 一位手握Meta/Google/Amazon/Apple/Roku多个offer的ML工程师（前Meta ML Specialist方向）把自身面试备考经验结构化成的'五模块ML面试指南'——真正的核心资产不是题库而是MLSD章节：一套9… | → code领域/05-系统与ML工程/Machine-Learning-Interviews/（51→51 对账全平，2026-09-10 删源；main 侧 b77bb377a） | 已收编 |
| 墓碑 | **csdiy** | 表面是 PKUFlyingPig/cs-self-learning（74.9k stars 的 CS 自学指南）的 22GB 离线镜像仓，实质是在其上自建的『程序员能力转化管道』——在 L0 原始课程层之上加工出 L1-L5 五层自著资产… | → code领域/01-学习路线/csdiy/（自有+索引卡 885；github-repos 21G/books PDF 用户豁免，2026-09-10 删源；main 侧 b77bb377a） | 已收编 |
| 墓碑 | **trending-repos** | [v1 未登记] | → code-projects/GitHub热门仓分析/（蒸馏，2026-09-09） | 已收编 |
| 墓碑 | **体系结构** | [v1 未登记] | → code-projects/体系结构实验室/（双库选收，2026-09-09） | 已收编 |
| 墓碑 | **analytics** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **android-battery** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **android-logs** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **android-performance** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **android-screenshots** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **cache** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **codegen** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **collaboration** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **conda.html** | [v1 未登记] 69.6MB 网页存档（conda-forge/linux-aarch64 目录列表页，来源日期 2025-02-20） | → _archive-2026-12/conda.html（物理收编③ Tier S2，2026-12-01；README 带 md5） | 已迁移 |
| 墓碑 | **custom-templates** | [v1 未登记] 空目录 | → [2026-12-01 物理收编③ Tier S2 删除空目录] | 已删除 |
| 墓碑 | **opencode-upgrade-2026-07-25.md** | [v1 未登记] 4.6KB OpenCode 升级总结笔记（2026-07-25，1.17.13→1.18.5） | → _archive-2026-12/opencode-upgrade-2026-07-25.md（物理收编③ Tier S2，2026-12-01；README 带 md5） | 已迁移 |
| 墓碑 | **project-doc.md** | [v1 未登记] 5.8KB workspace 项目总览旧档（2026-06-06，49 项目口径） | → _archive-2026-12/project-doc.md（物理收编③ Tier S2，2026-12-01；README 带 md5） | 已迁移 |
| 墓碑 | **storyshi.ab** | [v1 未登记] 47B Android 备份文件（.ab，仅 ANDROID BACKUP 文件头，无有效载荷） | → _archive-2026-12/storyshi.ab（物理收编③ Tier S2，2026-12-01；README 带 md5） | 已迁移 |
<!-- table:end -->

E 层非资产与已消失目录见 §7a 附录。墓碑一行一条，→ 后为去向。

## 2. 横断结论（跨 79 条目综合）

1. **单日冲刺生态的终局**：v1 诊断的"12/20 仓为 1–4 天冲刺产物"在 v2 得到终局 confirmation——这些仓至今零迭代；账本 49 张 full 卡中 status=活跃 仅 7，冻结 34，冻结(有未提交) 8。workspace 温度曲线是脉冲式的，且脉冲后无负反馈固化。注意 7 张活跃中 2 张是 C 层外部仓（cracking-the-data-science-interview 末次 2026-11-03 / aima-experiments 2026-11-29）——「活跃」在此仅意为末次提交/同步在近 30 天内，很可能是上游同步而非本人维护；自有仓真活跃仅 5（ai / network / math / essence / master-equivalent）。
2. **work4ai 是方法论 hub，出边仍缺**：v1 后六仓 / 16 源两次收编把 A 层多数资产吸入 work4ai（见墓碑区：A 层墓碑 4 / B 层 3 / C 层 4），hub 入度进一步集中；但 25/49 张卡的重叠度首判为中/高（中 19 + 高 6；另 4 张为分层判定 model / exam / aiplugin-starkylin / tvm-test，其一侧亦为中或高），对应的桥接互链仅 v1 Top10 执行了 6 条（§3a：#3/#4/#6/#7/#8/#9 ✅，#5 仅互链成、单篇未成，#1/#2/#10 ❌）——**补边仍是第一优先级，优先于搬内容**。rl / rl-v2 / model 三卡实测 work4ai 内对其 0 提及（卡内 grep 0 命中）。
3. **三大风险 2026-12 现状**：①未提交——14 条：status=冻结(有未提交) 8（rl-v2 / ai-atlas / ai-os-dd / growth-hub / gongwen-mastery / qiubaiying.github.io / mips-sim / k8s）+ status=活跃但 note 带 ⚠ 6（ai / network / math / essence / master-equivalent / cracking-the-data-science-interview）；mips-sim 实测 `git status --porcelain` 53 文件未提交（§3a #1，v1 首要动作仍未执行）；②虚标——gongwen-mastery v1 实测 121 万字 < 宣称 163 万（diff 卡复核结论：实测 121.3 万字符 / 269.3 万字节 < 宣称 163 万字，scripts/stats.py 以 st_size 字节数冒充字数、口径天然虚高；公基题宣称 840 vs 实数 650），v2 新卡中 uncertain 含"虚标/宣称/口径"的 26 张——其中自述与实测不符的 9 张（gongwen-mastery / ai-atlas README 265+ 篇 vs 实测 447 / ai-lab-landscape README 143 vs 165 / agent-guide「全部 GLM-5.2 实测」/ mips-sim 61 vs 100 视角 / 自然科学 progress.md 自述 / rl-v2 README 头注 vs PROGRESS / ai-os「11 子项目」vs 实测 9+2 幽灵 / phytium project-doc「armnn」），其余 17 张为口径说明（文件数含 .git、MB/MiB 换算等）而非虚标；③快照腐烂——C 层 last_commit 早于 2025 的 4 条：CNTK 停 2022-09-23、qiubaiying.github.io 停 2022-03-30、gluon-api 停 2018-02-26、earthly 停 2024-09-05；Foundations-of-LLMs 于 2026-10-31 复活（v1 卡"停 2025-01"已修正）。
4. **动作分布**：合并 49 / 桥接 44 / 仅索引 34 / 考古 13 / 跳过 7（49 张 full 卡建议动作的子串组合计数；「合并」含"不整体合并/合并前"等否定语境，故为上界）——与 v1 同构，大部分价值在**网络连接**而非内容搬运，恰是《复杂系统迭代》"补桥"优先于"搬内容"的治理建议。
5. **RL 研究域（v2 新增）**：rl（重叠度中：与 讲透RL / 讲透Agent / 讲透DeepRL生态 同题互补，work4ai 内 0 指向链接 → 桥接互链 + 精选合并）/ rl-v2（中：主题高度重叠、层次互补、当前零互链；RL-series / repo-series 可补讲透RL 论文级粒度、填讲透DeepResearch 空位 → 桥接互链 + 精选合并）/ model（双层：reference/ 1,443 md 为 work4ai 陈旧快照=高，Byte-Matryoshka 等原创层=低互补 → 桥接互链为主 + 精选合并，不整体收编）/ model-v2（高镜像 + 低原创；仅索引 + 精选桥接，合并面面向主线 model）——四仓 status 均=冻结（rl 非 git，末次修改取 mtime 2026-10-11；rl-v2 末次提交 2026-10-17；model / model-v2 末次提交 2026-09-29），rl-v2 另带未提交增量；与 讲透RL、cuda-lab README、实验纪律（cuda-lab/README.md）的接口是本账本最重要的新增边。

## 3. 合并清单：v1 Top10 执行状态 + v2 新增候选

### 3a. v1 Top10 逐条核销（2026-12-01）

核查命令：`git -C C:/workspace/mips-sim status --porcelain | wc -l`（#1）；`grep -rl "<仓名>" --include=*.md . | grep -v '^./.research' | grep -v '^./本地仓库全景' | wc -l`（#4/#7/#8/#9）；`grep -rl "ai-os-dd" --include=*.md 讲透*`（#5）；`command ls 前沿与媒体/13*` + `grep -rl ai-lab-landscape 前沿与媒体/13*`（#10）。✅/❌ 按命令输出判，结果原样记录。

| # | v1 动作 | 状态 | 证据 / 备注 |
|---|---|---|---|
| 1 | mips-sim 未提交内容 git 提交 | ❌ 53 文件未提交 | `git status --porcelain` 53 行（2026-12-01） |
| 2 | neo-os 双向回链 + 用例库立卡 | ❌ 失效（源目录已消失） | 墓碑：→ code领域/07-软件可解释性/neo-os/（87→87 对账全平，2026-09-10 删源；main 侧 b77bb377a）；整仓入 work4ai 后「双向回链」失去对象（仓内 137 个 md 提及 neo-os），「用例库立卡」未执行（用例库/ 0 命中） |
| 3 | top-20-insights + ten-lessons → 前沿与媒体/ | ✅ | 前沿与媒体/15-AI for Science 专题.md:128 回链两篇（→ code-projects/世界模型与AI4Sci调研/docs/），commit 44e435c2f |
| 4 | ai-atlas 选型/职业/术语/技能图谱 | ✅ 回链 32 | 仓内引用 ai-atlas 的 md 32 个（排除 .research 与本文件） |
| 5 | ai-os-dd M14/M18/M12 讲透单篇 | ✅ 互链 13 / ❌ 单篇未成 | 讲透* 内引用 ai-os-dd 的 md 13 个（讲透Lean4数学 ×8 / DeepWiki 深读卡 ×3 / 讲透图 ×1 / 讲透分析 ×1）；但 讲透KV Cache、讲透形式化验证 均 0 处引用 ai-os-dd，M14/M18/M12 单篇未落成 |
| 6 | social-laws 五段式体例借鉴 | ✅ 随收编 | 社会规律计算实验室 已入 code-projects/（选粹 113 文件） |
| 7 | growth-hub L1-L4 可验证架构互链 | ✅ 回链 15 | 仓内引用 growth-hub 的 md 15 个 |
| 8 | essence entropy 卡互链 | ✅ 回链 16（路径口径）/ 719（裸词口径） | 提及 `workspace/essence` 或 `08-世界本质/essence` 的 md 16 个；裸词「essence」719 个多为英文常用词，不作证据 |
| 9 | agi-venture agent-patterns 精选 | ✅ 回链 16 | 仓内引用 agi-venture 的 md 16 个 |
| 10 | ai-lab-landscape CSV → 前沿与媒体/13 | ❌ CSV 未合入 | 前沿与媒体/13-AI学术圈与PhD招聘专题.md 存在，但 0 处提及 ai-lab-landscape / CSRankings / .csv |

小计：6 ✅（#3/#4/#6/#7/#8/#9）/ 1 半核销（#5）/ 3 ❌（#1/#2/#10）。#7/#8 两仓的 v1 卡已按 2026-12 实况刷新（essence 为 2026-10-25 新建仓，v1 所指旧仓已入 code领域/08-世界本质/essence/）。

### 3b. v2 新增候选（只列不执行；执行属子项目②「收编入库」）

由 results/*.json 的「与work4ai关系.可合并资产」机器汇总（2026-12-01）：49 张 full 卡中 48 张有候选，共 274 条——38 张新卡为 {源, 目标} 字典 221 条；4 张 v1 刷新卡（CNTK / Foundations-of-LLMs / ai-lab-landscape / earthly）为 {源, 去向} 字典 19 条（「去向」即「目标」，提取时取 `目标 or 去向`；v2 首稿曾因此漏成 19 个空格，fix round 1 补回）；6 张 v1 刷新卡（ai-atlas / ai-os-dd / cracking-the-data-science-interview / gongwen-mastery / growth-hub / mips-sim）为「源 → 目标」字符串 34 条，按首个 → 拆列；诚泰--工程部 仅记结构、无候选。单元格内 `|` 已转义为 ｜，长句未截断。

<!-- assets:start -->
| 条目 | 源 | 建议目标 |
|---|---|---|
| AI基础设施研究 | 改造蓝图_AIInfra.md（§0.2 特异性测试 / §1 七层价值链 / §8 五件套分工表） | work4ai\讲透GPU与系统级\ 或 讲透高性能计算\（新增『AI 基础设施七层价值链与跨仓分工宪法』总览篇，并与 code-projects\体系结构实验室\README.md 互链为『飞腾五件套』续篇） |
| AI基础设施研究 | Expert_16_断点续训容错/README.md + Lenses/Lens_05_Reliability.md | work4ai\讲透分布式AI系统\（新增『容错与断点续训』章，补 04-Ray调度/06-通信优化 之外的故障恢复维度；Lens_05 三件套可整段复用） |
| AI基础设施研究 | Expert_13_HPC调度/README.md + Expert_12_Kubernetes调度/README.md + Expert_14_弹性多租户/README.md | work4ai\讲透高性能计算\（该目录仅 README 骨架，可承接调度层三篇作首批正文；需先补真实引证并校准） |
| AI基础设施研究 | Expert_08_跨中心互联/README.md + Expert_07_机间网络/README.md + Second_Phase/S5_通信拓扑.md | work4ai\讲透GPU与系统级\05-并行通信.md（作『机间/跨 DC 网络层』背景附录）并与 讲透DeepEP/讲透DualPipe 互链 |
| AI基础设施研究 | Second_Phase/S1_AI工厂.md + S6_TCOnomics.md + Lenses/Lens_03_Business_Analyst.md + Lens_07_VC_Investor.md | work4ai\前沿与媒体\（并入 40-AI算力市场与集群调度专题 或 12-AI硬件与算力专题 的『产业经济/投资视角』深读卡；Stargate/Colossus 等数字需按 2026-12 校准） |
| AI基础设施研究 | Second_Phase/S4_国产全栈.md + Expert_03_国产训练NPU/README.md + Lenses/Lens_04_China_Localization.md | work4ai\前沿与媒体\12-AI硬件与算力专题.md（国产全栈小节）或 讲透GPU与系统级（昇腾/HCCS 对照 NVIDIA 的系统层补充） |
| AI学习路线_深度版 | 整库 15 文件（含 README） | work4ai\讲透公开课\AI学习路线_深度版\（整目录迁入，作 04-全领域学习路径总览.md 的『领域导论/为什么』姊妹层：04:5 自述『不收资源，只做路线图』，本库恰补每领域的『为什么学/学到什么程度/误区』） |
| AI学习路线_深度版 | 09_DL_Systems_深度.md（§6 学习路径 :136 + §7 职业路径与技能栈表 :178-210 + §7 常见误区 :147） | work4ai\讲透GPU与系统级\（新建 00-导论与学习路径.md 或并入其 README；:214-225 的 E01-E19/S1-S7 映射改指 work4ai 内 讲透TVM/讲透Triton/讲透PyTorch源码 与 code领域 编译器单元） |
| AI学习路线_深度版 | 10_AI_Agent_深度.md（§2 四大核心能力 :40 + §7 评估方法论 :202 + §8 技术栈 :231） | work4ai\讲透Agent\（与 Agent工程实战Checklist-2026-08.md / Agent设计总纲-2026-08.md 互链，作『入门导论』入口） |
| AI学习路线_深度版 | 01_数学基础_深度.md（各分支『学到什么程度够用』三级 + §6 四阶段路径 :280-318） | work4ai\讲透数学\README.md（『学到什么程度』深度预算节）或 讲透公开课\04 的『自我诊断』节 |
| AI学习路线_深度版 | 08_GNN_深度.md（全篇） | work4ai\讲透数学\讲透图\（挂『GNN 导论』子页）或新建 讲透模型\讲透GNN\——填补 work4ai 唯一空白领域 |
| AI学习路线_深度版 | 07_强化学习_深度.md（§7 工程实践 :142 + §10 工具链 :204） | work4ai\讲透模型\讲透RL\ 或 讲透DeepRL生态\README（入门导论互链） |
| AI学习路线_深度版 | 12_AI安全对齐_深度.md（§8 可解释性 :166 + §10 实践工具 :212）、13_MLOps_深度.md（§2 核心组件 :35 + §9 工具链选择 :194） | 前沿与媒体\49-AI神经网络可解释性深化专题.md、107-Anthropic可解释性研究深读.md、37-AI MLOps与工程化专题.md（互链作『学习路径』补充） |
| AI编译器研究 | AI编译器深度综合_全景Roadmap.md + AI编译器完整生态深度图谱.md | work4ai\讲透GPU与系统级\（新增『AI 编译器全景』总纲两篇）或新建 讲透AI编译器\ 单元作为编译器栈入口 |
| AI编译器研究 | Expert_01_PyTorch_Compiler/README.md + JIT技术深度综合_全景Roadmap.md + JIT技术深度补充_StepByStep.md | work4ai\讲透PyTorch源码\（torch.compile/Dynamo/Inductor 专家篇 + JIT 专项两篇，与 重要文件讲解/04-Dynamo-eval_frame 互链） |
| AI编译器研究 | Expert_06_TVM_Relay/README.md；Expert_13_IREE_Runtime/README.md + Expert_12_Mobile_Edge/README.md | work4ai\讲透TVM\；work4ai\讲透MLC-LLM\（端侧/可移植部署编译对照篇） |
| AI编译器研究 | Second_Phase/S7_GPU_Kernel_DSL.md + Expert_17_Operator_Fusion/README.md + Expert_19_Auto_Scheduling/README.md | work4ai\讲透Triton\ / 讲透TileKernels\ / 讲透TIRx\（kernel DSL 生态、融合规则、自动调度篇） |
| AI编译器研究 | Expert_16_LLM_Inference_Engine/README.md + Second_Phase/S1_LLM_Inference_Optimization.md | work4ai\讲透vLLM\ 与 讲透SGLang\（推理引擎三国杀决策矩阵篇） |
| AI编译器研究 | Miscompilation深度专题.md + Lenses/Lens_05_Safety_Reliability.md | work4ai\讲透形式化验证\（『编译器验证为何 0 采用 + 数学专家登陆点』篇）与 讲透GPU与系统级\（正确性篇） |
| AI编译器研究 | Expert_11_China_NPU/README.md + Second_Phase/S5_China_AI_Chips_Ecosystem.md + Lenses/Lens_04_China_Localization.md | work4ai\前沿与媒体\（挂 12-AI硬件与算力/17-AI芯片设计/24-AI地缘政治 三专题）或 讲透GPU与系统级\国产编译器栈篇 |
| AI编译器研究 | Expert_04_MLIR_Infrastructure/README.md + Expert_05_StableHLO/README.md | work4ai\code领域\02-编译器与LLVM\LLVM项目研究\ 旁（MLIR/StableHLO 专家篇），并修复 17 处 ../../LLVM项目研究 死链指向该落点 |
| AI编译器研究 | 领域资源库_AICompiler.md | work4ai\前沿与媒体\（『AI 编译器信息源/顶会地图』专题卡） |
| AI编译器研究 | Lenses/Lens_01~07 + Expert_18 + Second_Phase/S2 + 两篇教学 StepByStep | 视角库\（编译器 × 商业/地缘/教育镜片应用案例，仅索引）/ 端侧AI压缩技术\（量化篇互链）/ 讲透分布式AI系统\（训练编译器篇互链）/ 原位索引 |
| CNTK | README.md:47-65（Disclaimer 退场宣言）+ :75-130（2.4-2.7 版本演化史） | 讲透PyTorch/框架演化史单元（一手史料直接引用） |
| CNTK | Source/Math/Matrix.h:35-100（双引擎抽象）+ Source/ComputationNetworkLib/ComputationNode.h:294-325,1254（节点体系）关键代码段摘录 | 讲透PyTorch/（'前世今生对比盒'：与 torch.Tensor 设备语义、autograd 图对照） |
| CNTK | Source/CNTK/BrainScript/（Parser/Evaluator 结构 + 一个 .cntk 配置示例） | 讲透PyTorch/ 或 工程化手册库（'框架该不该自研 DSL'决策卡） |
| CNTK | Source/1BitSGD/ + Source/SGDLib/IDistGradAggregator.h + README.md:283-286 | 讲透分布式AI系统/（梯度量化通信考古证据） |
| CNTK | Documentation/CNTK-TechReport/（lyx 源） | 讲透AI历史/（仅索引，不搬运） |
| Foundations-of-LLMs | 大模型经典论文列表/readme.md（30 小节经典论文地图） | 讲透基础模型/讲透微调/讲透RAG/讲透Prompt 各 README 增设『外部教材配套论文列表』互链条目（仅链接，不搬运 987 行） |
| Foundations-of-LLMs | 《大模型基础》教材/第5章 模型编辑.pdf | work4ai 若建『讲透模型编辑』新单元时的首发外部参考（当前仅索引占位，挂在 讲透基础模型/ README 相关参考） |
| Foundations-of-LLMs | Arxiv 一周进展报告（2024Q4~2025Q1 60 篇，2026-10 已全部三件套富化） | 双路：①前沿与媒体/77-AI全景总索引.md 或 03-模态专题 作『2024Q4 前沿考古时间胶囊』参考条目；②60 篇富化 md 可按主题桥接互链到对应讲透单元（RL 偏好对齐/RAG/Agent 等，逐篇映射待定），仅链接不搬运；因富化层无远端备份，搬运或互链前先决定是否整仓镜像入 work4ai 可追踪位置 |
| Foundations-of-LLMs | 根 readme.md 章节目录表 | work4ai/.research/ 外部教材索引卡（记录上游快照 2025-01-14 / 本地富化 2026-10-31，提示以 GitHub 最新版为准） |
| Paper2Agent | skills/paper2agent/paper2mcp/references/orchestration.md + references/workflow-state.md（+ scripts/verify_workflow.py:12-21） | work4ai\工程化手册库\MCP工程手册\（新增『论文代码仓→MCP：多 Agent 流水线与阶段门』案例卡）+ 讲透Agent\Agent编排案例\（实现者-验证器分离的工业级契约样本，与全局规则 3 互证） |
| Paper2Agent | skills/paper2agent/paper2mcp/references/tool-selection-and-wrapping.md + references/agents/test-verifier-improver.md + skills/paper2agent/SKILL.md | work4ai\工程化手册库\skills工程手册\（新增 08-案例-paper2agent：路由式组合 skill + 角色提示词分层 + 校验脚本内置） |
| Paper2Agent | skills/paper2agent/paper2agent-paper/references/supplement.md（§2 系统对比表、§3 Step 0-3 Prompt 与 Algorithm 1、§8 对抗执行评估、§10 维护 Agent、§11 agentification 范围）+ references/paper.md（Overview of Paper2Agent、Large-scale evaluation、Discussion） | work4ai\前沿与媒体\（Nature 2026『论文即 Agent』范式深读卡：对比表 + 提示词原文 + 对抗评估结论，中文蒸馏并回链 supplement.md 精确标题） |
| Paper2Agent | README.md:209-212 三个 HF 托管 MCP 端点 + scripts/connect_remote_mcp.sh | work4ai\工程化手册库\MCP工程手册\README.md（『现成可连接的科学 MCP 端点』小节） |
| Paper2Agent | ~/.claude/skills/paper2agent/paper2skill/scripts/reading_package.py:423 本地 Windows 补丁（diff 实测仅此一处分叉） | work4ai\notes\ 或 工程化手册库\skills工程手册\（Windows 路径兼容坑登记）；并建议把该补丁回写到本地克隆，消除安装副本与仓库分叉 |
| agent-guide | README.md §3（L84-110 九大坑表）+ 02-real-llm-react/react_real.py + 09-production/agent.py | work4ai\工程化手册库\Inference工程手册\（新增『智谱推理模型 Agent 接入九坑实测卡』）并在 讲透Agent\02-工具调用工程.md 加互链 |
| agent-guide | docs/critical-lens.md | work4ai\讲透Agent\（新增『Agent 批判性视角-七层21问.md』，与 实践阶梯\07-批判收尾.md 和 Agent设计总纲-2026-08.md 互链） |
| agent-guide | docs/reality-landing.md + docs/reality-cases.md | work4ai\讲透Agent\Agent架构模式参考\（『该不该用 Agent』决策树 + ML 调试决策树）或 实例\用例库\（5 个落地案例作为『反例/取舍』视角批次） |
| agent-guide | 08-eval-guardrails/agent.py + advanced-3-eval/eval.py + advanced-7-rag-webapp/（server/test/Dockerfile/compose/DEPLOY.md）+ advanced-4-langgraph-advanced/main.py | work4ai\讲透Agent\实践阶梯\（新增 L0『云端 API 版最小 Agent』与 L3b『HiL + 可部署 RAG』两档可跑代码），或按 code-projects 收录三档原则以『选粹』档入 work4ai\code-projects\agent-guide选粹\（只收 08/adv3/adv4/adv7/adv8 五个有生产价值的单元 + 六篇 docs，弃收 01-07/其余进阶的入门代码） |
| agent-guide | opencode.json（7 命令模板）+ AGENTS.md（ai-mentor 项目事实层） | work4ai\工程化手册库\harness工程手册\ 或 skills工程手册（『学习型项目的 agent 配置范例』：命令模板即行为规格、project 记忆块隔离、兄弟项目桥接规则） |
| agent-guide | docs/papers.md | work4ai\讲透Agent\01-经典Agent范式对比.md（附录互链即可，不搬正文） |
| agi-venture | phase-4-agent-opportunities/agent-patterns.md | work4ai\讲透Agent\（补充『模式选型与生产化清单』一章）或 Agent架构模式参考\ |
| agi-venture | phase-2-aicoding/methodologies.md | work4ai\工程化手册库（AI Coding 方法论卡，可与 skills工程手册 互链） |
| agi-venture | phase-4-agent-opportunities/startup-ideas.md + phase-3-ai-opportunities/money-plays.md | work4ai\用例库（新增『AI 创业方向库/变现项目清单』机会视角批次）或 前沿与媒体（产业判断） |
| agi-venture | NORTH_STAR.md（三曲线量化框架） | work4ai\视角库（个人战略视角参考卡，可选） |
| agi-venture | phase-5-algorithm-atlas/selection-guide.md | work4ai\algorithms 或 讲透统计学习理论（算法选型决策树） |
| ai-atlas | 08-stack/整体（selection-guide.md/hardware-cost.md/licenses.md/templates/） | work4ai无对应单元，建议新建'选型与成本手册'或并入讲透GPU与系统级 |
| ai-atlas | 09-directions/整体（roadmap.md角色路线图/decision/interview-questions.md/paper-reproduction.md） | 并入讲透AI for 职业或新建'方向与职业'单元 |
| ai-atlas | 00-index/skill-map.md技能图谱 | 作为work4ai总索引的技能导航层，把82+技能映射到各讲透单元 |
| ai-atlas | 11-glossary/200+术语表 | work4ai顶层工具书 |
| ai-atlas | 07-frontier/models/landscape.md与release-notes.md | 并入前沿与媒体（需时效核验，数据截至2026-07） |
| ai-atlas | 05-application/industry-chains/（18文件） | 并入讲透AI应用全景或用例库 |
| ai-atlas | tools/validate_links.py+health-check CI机制 | work4ai可直接复用的维护基建 |
| ai-atlas | 10-practice/source-reading/57篇 | 与Karpathy经典代码精读及各讲透单元去重后择优搬入（同题以work4ai深度版为准） |
| ai-atlas | courses/_anki与_video-scripts的课程配套结构 | 可作为讲透公开课的组件化改造模板 |
| ai-lab-landscape | data/institutions-*.csv（4 份排名底表） | work4ai/.research/ 或 前沿与媒体/13-AI学术圈与PhD招聘专题.md 的数据附录（引用为机构排名底表，标注 2026-07-17 快照） |
| ai-lab-landscape | synthesis/99-executive-summary.md（十大趋势+Top20 实验室榜） | 前沿与媒体/13-AI学术圈与PhD招聘专题.md 增设互链条目『机构全景速览（外部姊妹库）』 |
| ai-lab-landscape | synthesis/topic-18-lean-deep-analysis.md（Lean 技术本质/生态/人物/AI 革命 10 维度） | 讲透Lean4数学/ README 外部参考互链（不搬正文） |
| ai-lab-landscape | _prompt-template-tier{1,2,3}.md + methodology.md（三档调研协议+趋势判定/预测证伪标准） | work4ai/前沿与媒体/05-AI研究工作流与学术工具专题.md 或 skills 工程手册（作为『批量机构调研方法论』被引案例） |
| ai-lab-landscape | reports/ 内 PhD 招聘相关档案（如 stanford.md §7 资源流向、各校 PI 档案） | 前沿与媒体/13 专题按需点名引用（原地索引，不搬 3.3MB 正文） |
| ai-os-dd | M14-attention-os-isomorphism.md | 讲透KV Cache（深化02-PagedAttention深挖.md：块表=OS页表视角）或讲透Transformer |
| ai-os-dd | M18-transformers-deep.md | 讲透Transformer/讲透KV Cache（22个量化后端+双层Cache+continuous batching的源码实证） |
| ai-os-dd | M12-arch-linux-ai/12章+每章demo | 讲透GPU与系统级（体系结构地基）或讲透公开课（课程型内容+可运行demo） |
| ai-os-dd | deep-dive/mit65940-lab01-companion/（lab01-lab05共5个py） | 端侧AI压缩技术（剪枝/量化/NAS/LLM压缩/部署的实验代码，直接对应该单元01-07各篇） |
| ai-os-dd | blog/8篇Lean4形式化Linux草稿 | 讲透形式化验证（从入门到OS实例的进阶阅读链） |
| ai-os-dd | 00-research-summary.md的反幻觉DBLP核实方法学（第1节'整个调研的方法学'） | 前沿与媒体或研究方法类单元的尽调范式 |
| ai-os-dd | papers/FORMALLINUX-VS-SEL4.md | 讲透形式化验证（两大形式化OS对比） |
| ai-os | agent/RESEARCH_REPORT.md | work4ai\讲透Agent\Agent记忆系统案例\（新增『Agent 感知 KV cache 内存管理』案例卡：模块表 / 配置默认值 / 性能声明三表直接可用，注明为自述数字） |
| ai-os | agent/agentmem/（源码 + tests/ + benchmarks/ + examples/ + docs/，剔除 agentmem.egg-info/ 与 __pycache__） | work4ai\code-projects\（新建 agentmem 选粹条目 + README 入库说明；原创件无 .git，搬前须先 git init 保历史） |
| ai-os | agent/agent-memory-system/（含 benchmark_results/ 与 report/） | 同上条目内作第二实现并列（关系核清后再定主次） |
| ai-os | sglang/RESEARCH_REPORT.md | work4ai\讲透SGLang\onboarding\（第三方入门概览互链，注明 2026-05-29 版本与上游 commit ec075d8bc） |
| ai-os | aiplugin-starkylin/RESEARCH_REPORT.md | work4ai\端侧AI压缩技术\06-端侧推理引擎对比.md 案例侧 或 实例\（Android AIDL + LiteRT + ONNX 插件化架构实例）——须以顶层 C:\workspace\aiplugin-starkylin 正本（D 层独立卡）核对版本后再搬，避免搬旧版 |
| ai-os | phytium-device-perf-kit/README.md + RESEARCH_REPORT.md | work4ai\讲透GPU与系统级\ 或 端侧AI架构参考.md（飞腾 D3000M NPU / Mali glmark2 实测入口指针，只挂链接不搬 demo 二进制） |
| ai-os | ocr/RESEARCH_REPORT_V2.md | work4ai\讲透DeepSeek-OCR-2\（PaddleOCR / MinerU / GOT-OCR2.0 外部对照段） |
| ai-os | face/RESEARCH_REPORT.md + face/paper_technical_summary.md | work4ai\讲透模型\（可选：人脸识别 TensorRT 部署栈对照） |
| ai-os | sglang/ 全量克隆（13,295 commits，2026-05-29）与 vllm/ 浅克隆 | 不搬：仅在 code领域\03-论文OS\README 登记『本机更新版源码在 C:\workspace\ai-os\sglang（ec075d8bc）』作指针，供 讲透SGLang / 讲透vLLM 读源时跳转 |
| ai | math-series/books/*/analysis/chNN.md + verify/（105 本） | work4ai\讲透数学\ 新建『现代数学基础丛书逐章精读』子目录（选粹：优先与现有 38 家族对应的书，如 011 测度论基础 / 016 辛几何引论 / 032 代数拓扑与示性类 / 024 递归论 / 023 模型论基础） |
| ai | math-lib/books/<id>/analysis/（74 本完工者） | work4ai\讲透数学\ 『研究生教材逐章验证库』（优先 Simon 五部曲 0007-0011 / 0054 最优传输 / 0035 高阶 Fourier / 0021 An Epsilon of Room / 0018 Miranda 曲线 / 0046 Markov Chains） |
| ai | physics-series/books/{001,002,003,007,008,016,042,045,048}/analysis/（10 本 done） | work4ai\讲透物理学\ 经典力学 / 热力学 / 统计力学 家族 |
| ai | agentic-rl平台-调研与架构设计.md | work4ai\讲透DeepRL生态\（verl/rllm/slime 选型对比 + 七层参考模型 + 两层硬件映射，与 Search-R1/Agent-R1/MiroRL 精读互链） |
| ai | routecode/reports/novelty-scan.md + skill_library/MANIFEST.md + DECISIONS.md D1–D10 | work4ai\讲透Context\ 或 讲透Agent\（skill 路由型 meta-skill 研究设计与 hook 隔离实验） |
| ai | aima/survey-foundations-2026.md + survey-agents-2026.md + experiments/*.py | work4ai\讲透Agent\（AIMA 4e 基础综述 + 28 个零依赖实验） |
| ai | math-lib/PROGRESS.md 失败登记节 + physics-series/PROGRESS.md 事故记录 + 根 DECISIONS.md D10 | work4ai\工程化手册库\（『并行 agent 舰队编排手册』：额度熔断谱系 / 死序跳号 / 换人判据 / 所有权闸 / 原子替换 / hook 隔离配方） |
| ai | 应对人工智能的革命.md | work4ai\前沿与媒体\ 或 讲透AI历史\（四次技术革命→AI 应对框架） |
| ai | self-cpu/老三论/{系统论,控制论,信息论}.md + 方法论与课程笔记.md | work4ai\讲透系统论\ / 讲透控制论\ / 讲透信息科学与系统科学\（课程笔记视角补充） |
| ai | sys-series/计算机系统课件代码详解与运行总结.md | work4ai\code领域\（CSAPP 类课程代码复盘） |
| aima-experiments | inventory/ALGORITHMS.md + inventory/EXAMPLES.md（1090 条目清单；或先只收 inventory/curated/ch03.md） | work4ai\讲透计算机科学技术\讲透人工智能\讲透人工智能理论\——新增『AIMA 4e 全书算法与示例索引』桥接页，只收 ID / 名称 / 等级 / 中英页码表，不收 inventory/raw/text/ 教材抽取文本 |
| aima-experiments | experiments/ch03_search/A3.7_best_first_search/RESULTS.md + DESIGN.md §形式化（含 §3.4.5 双向搜索勘误） | work4ai\讲透计算机科学技术\讲透人工智能\讲透人工智能理论\——『A* 可采纳性 / 一致性的可执行验证』小节，承接 README.md:22-23 的一行不等式，回链本仓 run.py |
| aima-experiments | docs/PLAYBOOK.md（两套子代理提示词模板 + 主线程验收流程）+ DECISIONS.md D-08（并发 2–3 实证）+ PROGRESS.md『失败→层 登记』表 | work4ai\工程化手册库\ 或 docs/superpowers/——『教材→实验』多子代理流水线手册与 harness 失败归因案例（与 work4ai 自身 brainstorm→spec→plan SDD 流程同源） |
| aima-experiments | aimax/core/search.py + aimax/worlds/romania.py（与伪代码一一对应的参考实现） | work4ai\讲透计算机科学技术\讲透人工智能\experiments\（目前仅 perceptron_xor_demo.py 一个文件，可作书侧参考实现的挂载点） |
| aima-experiments | experiments/ch03_search/E3.x1_zeno_zero_cost/CARD.md（思想实验卡模板） | work4ai\费曼学习法\ 或 故事化学习法\——『不可做实验的概念性示例如何写成可审阅的卡』的格式样本 |
| aiplugin-starkylin | DESIGN-ARCHITECTURE.md + AIMODEL-ARCHITECTURE.md + DESIGN-SCHEDULER.md（脱敏摘要，不含源码/包名/模型文件名） | work4ai\端侧AI架构参考.md（新增「插件化宿主 + 模型即包 + 优先级调度器」三节，与既有 5 工程模式互链） |
| aiplugin-starkylin | ModelPackageManager.kt:542-652 OTA 回滚闭环 + ImageFeatureStore.kt:2915-3036 refreshWithSwap 原子换库（机制摘要卡） | work4ai\工程化手册库\Inference工程手册\（「端侧模型热更新与回滚」「向量库原子替换」两张机制卡） |
| aiplugin-starkylin | inference-engine/docs/06-performance-tuning.md + mnn_precision_policy.h + feat_model_f32_to_fp16 分支（fp16 精度策略实证） | work4ai\端侧AI压缩技术\06-端侧推理引擎对比.md 或 02-数值量化.md（补充「双后端 + 按模型选精度」端侧案例） |
| aiplugin-starkylin | IMAGE_CLASSIFICATION_RULES.md（三头分类+人脸+OCR 7 阶段协同判定规则） | work4ai\端侧AI架构参考.md 场景分类域案例（脱敏后） |
| aiplugin-starkylin | .codebuddy/skills/aiplugin-starkylin-arch/SKILL.md + references/（项目架构 skill 写法） | work4ai\工程化手册库\skills工程手册（仅索引为范例，不复制） |
| android-os | interfaces/neuralnetworks_analysis.md（468 行，已提交未推送） | work4ai\端侧AI压缩技术\（新增『NNAPI HAL 接口逐版本解析』一篇，与 06-端侧推理引擎对比.md 互链）或未来 讲透NNAPI/讲透Android 单元首篇；合并前需对照原始 .hal 校核（文中代码块为加中文注释的改写摘录） |
| android-os | ml/PROJECT_SUMMARY.md（239 行，未跟踪） | 同上目录，作为『NNAPI 运行时架构总览』；须加注『描述的是 2020-11 旧布局 frameworks/ml，现行代码在 packages/modules/NeuralNetworks/common/cpu_operations』 |
| android-os | ml/nn 9 个文件的中文 Doxygen 文件头（git diff +394 行，未提交） | 抽取为 work4ai\端侧AI压缩技术\『NNAPI 核心文件导读』一篇（Manager/ExecutionBuilder/ModelBuilder/CpuExecutor/Conv2D/DepthwiseConv2D/LSTM 各节），不搬源码 |
| android-os | NeuralNetworks/runtime/ExecutionPlan.cpp:2135 分区器、runtime/include/NeuralNetworks.h、tools/test_generator/、hvxservice/1.0/Device.cpp | 仅作外部指针：在 06-端侧推理引擎对比.md 或 用例库 增一条『NNAPI 源码参考』链接指向 C:\workspace\android-os（已由 LOCAL_ASSETS.md:105 索引，可补到 work4ai 侧） |
| android-os | NeuralNetworks/ interfaces/ ndk/ hvxservice/ 上游源码本体（约 1.6G） | 不合并——可随时从 android.googlesource.com 重新克隆，入 work4ai 只会复制上游 |
| compute-network | bpf-developer-tutorial/PROGRESS.md + DECISIONS.md | work4ai\code领域\ 新建『eBPF 可观测性实验线』单元（或与 code-projects\体系结构实验室\kernel-opt-lab 并列入 code-projects\）——22 实验账本 + WSL 5.15 边界表 + libbpf 0.5 API 断层 patch 清单 + common/ 基础设施说明，约 137 行独有内容 |
| compute-network | wireshark/understanding/{README,KNOWLEDGE,ARCHITECTURE,TOUR,VERIFICATION,GRAPH}.md + knowledge-graph.json | work4ai\code领域\ 新建『Wireshark 源码导读』单元（讲透式四件套已具雏形：事实卡/架构/阅读路线/核验），可与 02-编译器与LLVM 下 LLVM项目研究 的 Expert/Lens 结构互链 |
| compute-network | wireshark/deepwiki-docs/README.md（中文索引 + 本地实测口径表 + 诚实边界） | 同上单元的附录；raw/ 40 页与 manifest.json 为 DeepWiki 可再生镜像，可只挂 manifest 不搬原文 |
| compute-network | wireshark/ 1.9G 与 bpf-developer-tutorial/ 61M 上游代码 | 不合并——记录 clone URL + 基准 commit（wireshark master@79c9341105 / bpf 110b91f）与 README.md:20-128 课程目录链接即可，需要时 git clone 再生 |
| cracking-the-data-science-interview | （可直接搬，仅限三件套层）120个md文末的'## 第一性原理/## 费曼/## 3b1b'三节（2717行中文、作者luowenzhuo、无第三方版权） | 讲透AI for 职业/面试节或讲透统计学习理论/讲透数据的直觉例题池；搬运时只取三节、题面须自写改写（英文Problem/Solution仍是第三方平台内容） |
| cracking-the-data-science-interview | （vendored部分无直接可搬内容——vendored书代码与PDF涉及第三方版权，work4ai应直接引用上游官方仓库：Jake VanderPlas/Python-DataScience-Handbook、amueller/introduction_to_ml_with_python、CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers等，而非本库快照） | —（无直接可搬内容） |
| cracking-the-data-science-interview | （索引级）Question-Bank/Interview-Query（39张，README索引38）+Data-Science-Prep（38）共77道带公司标注题目，均已带中文三件套 | 顶级专家资源库/09-奖学金与求职.md或讲透AI for 职业 面试节的'传统DS面试题样本库'引用条目 |
| cracking-the-data-science-interview | （索引级）Case-Studies/Exercises.md的27题 | 与MLI库mlsd场景清单合并为一份'系统设计面试题目池'外部索引 |
| cracking-the-data-science-interview | （方法论参考）Lean-Analytics笔记的'整本书→一份带TOC的可检索笔记'做法 | 与work4ai讲透公开课的读书笔记形态互鉴（仅参考不搬内容） |
| earthly | docs/caching/caching-in-earthfiles.md（220 行，三层缓存模型 + COPY 粒度最佳实践） | 工程化手册库/构建与缓存专题（可直搬或深度桥接） |
| earthly | docs/earthfile/earthfile.md（Earthfile 语法规范）+ docs/basics/（入门） | 工程化手册库/构建工具横评（Make/Bazel/Nx/Earthly 对照卡的基础材料） |
| earthly | Earthfile（根，1012 行自举样本，重点 :29-84 deps→code 缓存分层与跨 target 引用） | 工程化手册库/最佳实践案例卡（'一个真实工程的 Earthfile 长什么样'） |
| earthly | earthfile2llb/converter.go:68-120（命令枚举与 Converter 结构）+ ast/ast.go（ANTLR 解析入口） | 工程化手册库/'DSL 编译到中间表示'模式卡（代码证据） |
| earthly | examples/monorepo + examples/multirepo + examples/multiplatform | 工程化手册库（仅索引，按需查阅） |
| essence | METHOD.md | work4ai\故事化学习法\06-三件套方法论-第一性原理×费曼×3b1b.md（与故事化五模板并列，形成『叙事/机制/动画』三条直觉化路径） |
| essence | METHOD-PHYSICS.md | work4ai\top-physics-courses\（物理学习方法论卡：六工具+诺特/量纲落点，挂到课程地图的学习方法区） |
| essence | tools/check_enrichment.py + tools/test_check_enrichment.py | work4ai\工程化手册库（『完成判定外部化』范例卡：288 行零依赖 checker + 32 tests，展示 mtime 增量账本与三态退出码） |
| essence | PROGRESS.md:76-81 波记 + DECISIONS.md DE3/DE5 | work4ai\工程化手册库 或 docs（并行 agent 失败模式复盘：证据跨状态拼接/MSYS grep-CR/节头唯一性盲点/评估者分离实证 ch12 后验 1.9%） |
| essence | manim/derivative_difference_quotient.py | work4ai\讲透数学（导数单元的动画分镜脚本，50 行自含，头注释即五问分镜表） |
| essence | skill/SKILL.md | work4ai\.claude\skills\essence\（仅当 work4ai 要在讲透系列上批量富化时复制；注意 SKILL.md:3,8 硬编码真值源路径 C:\workspace\essence\，需保留原仓存在） |
| exam | master-equivalent/计算机/复习计划.md | work4ai\讲透计算机科学技术\（新增『同等学力考纲视角：真题频率考点地图』参考卡，并在 讲透计算机科学技术/README.md 接口节挂链）——真题频率优先级表是 work4ai 缺少的考试数据视角 |
| exam | master-equivalent/计算机/知识点补充/05_人工智能原理.md | work4ai\讲透符号主义\（作为 01-一阶逻辑与归结 / 03-专家系统与Prolog 的『考试级速查 + 已富化三件套』附录卡，与讲透深讲层互链） |
| exam | master-equivalent/计算机/知识点补充/01_离散数学与组合数学.md（含工作区未提交的三件套块） | work4ai\讲透数学\讲透离散数学\ 与 讲透组合数学\（考纲速查附录）；前置条件：先在源仓提交，否则该三件套仅存于工作区 |
| exam | master-equivalent/计算机/知识点补充/04_软件工程.md + 03_计算机网络.md + 02_计算机系统结构.md | work4ai\讲透计算机科学技术\讲透软件工程\ / 讲透计算机基础\ / 讲透计算机系统结构\（考试速查附录，可选，优先级低于前三项） |
| exam | exam-wave-22-eval-report.md | C:\workspace\essence\（wave-22 评估记录归档）或 work4ai\费曼学习法\ 作为方法论执行案例证据——不建议进讲透正文 |
| gluon-api | docs/gluon_api.h（30 函数 C 后端规范）+ commit cc1a0c9→7dc82d3→a5df608 的设计对话迁移史 | 讲透模型/讲透PyTorch/HISTORY.md §12.1 作『一手证据』脚注：Gluon 规范 2017-10 一次成型、2018-02 后冻结，印证『API 不稳定 + 规范先于生态』的败因叙事 |
| gluon-api | docs/gluon.rst:26,133-140（HybridBlock/hybridize 双模机制）+ gluon_api.h:221-308（Symbol→CachedOp 底层路径） | 讲透模型/讲透PyTorch 的 torch.jit.script/trace 章节：『2017 年 Gluon hybridize 与 TorchScript 同一思路』对照盒 |
| gluon-api | docs/model_zoo.rst:50-59（预训练权重从 torchvision 转换） | 讲透模型/讲透PyTorch/HISTORY.md 框架战争叙事佐证（早期权重互转证据） |
| gluon-api | 本卡 JSON（含 Gluon 消歧注记） | 本地仓库全景-Cworkspace迭代索引.md §1 总表 C 层新增一行；讲透Triton/deepwiki/2.6-gluon-experimental-frontend.md 头部加一行『非 MXNet Gluon』消歧互链（可选） |
| gongwen-mastery | 07-工具与资源/00-AI辅助写作的本质.md 的「AI 味 = 概率平均→套路化」与「AI 起草框架/人类注入判断」边界论证 | work4ai 讲透 LLM/讲透 Prompt 单元的旁证引文（互链不搬运，其 RLHF≈对齐类比与中文房间论证是好素材） |
| gongwen-mastery | AGENTS.md 的知识库 Git 工作流（中文 Conventional Commits + scope 对照 + wip 分支 + 月度 tag 快照 + AI 不主动 commit） | work4ai 仓库治理可借鉴的成熟约定 |
| gongwen-mastery | 四索引分工体系（README 身份分流/INDEX 概念依赖图/SUPER-INDEX 四维映射/STUDY-GUIDE 路径） | work4ai 索引体系设计的外部参照 |
| gongwen-mastery | 12-AI治理范文 + 5步分析-AI治理 | work4ai 前沿与媒体类单元的互链素材（治理视角的 AI 叙事样本） |
| growth-hub | 06-insights/2026-07-13-verifiable-knowledge-base.md（L1-L4 可验证四层架构） | work4ai 治理方法论：知识腐烂=熵增、验证脚本=负熵注入的独立旁证，建议作为互链用例而非搬运 |
| growth-hub | 06-insights/2026-07-12-ai-notes-vs-internalization.md（L1/L2/L3 + 行动项桥） | 迭代质量门-费曼闭环（F1-F4）的跨库旁证：其 L3 内化检验 ≈ F2 卡壳硬门 |
| growth-hub | AGENTS.md 可验证原则 + 反幻觉条款 | work4ai 写入规范可直接借鉴（arxiv ID 强制、链接验证日期、「待核实」标注、禁止无判断的纯链接堆砌） |
| growth-hub | 02-roadmaps/llm-application.md | 讲透系列的外部对照路径，仅索引不搬内容 |
| harness-meta | META-RULES.md（R1–R64 全文） | work4ai\工程化手册库\harness工程手册\——推荐仅在 README 顶部加『元规则速查（R1–R64）：C:\workspace\harness-meta\META-RULES.md』指针；备选新增 15-元规则速查R1-R64.md 逐条搬入并在 README 文件导航挂行（见建议动作的反对理由）；R61–R64 含个人供应商/硬件信息，按 AGENTS.md:47-50 公开仓脱敏规范只链不搬 |
| harness-meta | txt/harness-designs-{claude-code,codex,deepseek,pi}-.txt（4 篇） | work4ai\讲透Agent\讲透Harness\11-活案例.md（扩为 Claude Code / Codex / DeepSeek / pi 四案例对照表，每案五子系统映射）或 14-生态工具带2026.md；讲透Harness/README.md 篇目表同步更新（AGENTS.md:44 目录宪法） |
| harness-meta | META-RULES.md §K/§L（R43–R52）+ §M（R57–R60） | work4ai\讲透Loop\00-从Prompt到Context到Loop.md 与 讲透Agent\讲透Graph\ 的『操作规则对照』节（10+4 条压缩结论，带 R 号回指） |
| harness-meta | txt/projects-project-01…08-*.txt（8 项目页的验证标准与迭代设计） | work4ai\讲透Agent\实践阶梯\02-L2harness四文件.md（挂『课程 8 项目进阶路径』清单，代码指针指向 rl-v2 克隆的 projects/） |
| harness-meta | txt/lectures-13/14 中文全文 | 仅索引：讲透Loop/ 与 讲透Graph/ 各挂一行『中文原文底本』指针——不搬全文，因 rl-v2 克隆 docs/zh/lectures/ 已有同一 14 讲的 markdown 原版（含每讲 code/），比 txt 抽取版更完整 |
| hpc | Hyperscan-原理详解.md | work4ai\讲透高性能计算\11-Hyperscan原理详解.md（或 讲透高性能计算\案例\Hyperscan\原理详解.md），作为 04-SIMD 章的工业案例延伸；合并时须把 :4 的绝对路径 C:\workspace\hpc\hyperscan 改为源码指针（上游 intel/hyperscan@809f09b，经 gh-proxy 可重克隆） |
| hpc | Hyperscan-知识图谱.md | 同目录姊妹篇（保留互链，相对路径随落点更新；其 §10 源码目录地图与 §12 核查记录是索引型参考的范式样本） |
| hpc | Hyperscan-原理详解.md §10 性能工程十诫 + §12 源码阅读路线图 | work4ai\讲透高性能计算\README.md 篇目表追加一行索引（指向合并后的两篇） |
| hpc | hyperscan/（15 MB / 891 文件上游浅克隆） | 不入库——上游公开可重克隆（remote 已是 gh-proxy 镜像），仅在入库说明记 commit 809f09b 与构建依赖（Ragel/Boost/Python/OpenSSL/PCRE 8） |
| hpc | 原理详解 §4.2/§6.3/§6.4 ↔ 讲透自动机理论 README；原理详解 §4.3 ↔ 讲透XGrammar\explain\xgrammar-fsm.md；原理详解 §1 ↔ tinyregex-README.md | 双向互链（理论侧 自动机理论 → 工业实践 Hyperscan → LLM 约束解码 XGrammar → 玩具引擎 tinyregex 四级对照） |
| jetbra | （整体目录） | 不合并——二进制授权规避工具，与 work4ai 知识库定位无关，且不宜收录或再分发其 jar 与替换公钥 |
| jetbra | scripts/install-all-users.vbs:1-4（4 行自提权 runas 惯用法）与 :29-41（先清 USER 级再写 SYSTEM 级环境变量） | top-cs-projects/CS必学工具箱.md（可选：作为 Windows 环境变量/提权脚本的最小样例，仅给一行路径引用，不搬内容） |
| jetbra | 本卡'基本信息/亮点发现'中的 SYSTEM 环境变量绑定事实 | 本地仓库全景-Cworkspace迭代索引.md 新增一行 jetbra 条目：'本机 JetBrains IDE 启动依赖（17 个 SYSTEM 级 *_VM_OPTIONS 指向此处），勿移动/改名；解除依赖先跑 scripts/uninstall-all-users.vbs' |
| k8s | knowledge/（README.md + 01-12-*.md + learning-paths.md + repo-map/G1-G6） | work4ai\讲透分布式AI系统\ 新增『云原生基础设施地图』子目录，或 code领域\ 新建 讲透云原生\ 单元（15 文件约 300KB，纯自产地图与导读，无版权问题） |
| k8s | papers/k8s-topvenue-papers.md + papers/pop/{population.jsonl, gaps.md, draft/synthesis.md, draft/interpretations.md, research/deep-reads/} | work4ai\高效AI前沿-2025-2026顶会精选.md 旁新增『k8s 系统顶会论文种群（2021-2026）』子页，或 前沿与媒体\；population/gaps/RQ 预注册模板可反哺 papers2agent skill |
| k8s | landscape/report-top-projects.md + gap_analysis.py + top_report.py + repo_guide.py + full.json（3.7MB） | work4ai\GitHub生态索引\ 新增 CNCF 全景分区（数据 + 可重跑脚本） |
| k8s | projects/k8s-event-triage/（triage/ + tests/ + deploy/ + config.yaml + pyproject.toml + README.md，剔 .pytest_cache/__pycache__） | work4ai\code-projects\k8s-event-triage\（三档原则『全量』候选：体积小、56 tests 可跑、有 SDD 规格与账本） |
| k8s | books/00-INDEX.md + README.md 书单表 + DECISIONS.md D1/D5/D18 版权边界与书单核验漏斗 | work4ai\top-cs-projects\ 或 讲透高性能计算\ 作『云原生免费合法书单指针卡』（只收索引与方法，不收书体/EPUB/PDF） |
| k8s | PROGRESS.md + DECISIONS.md（Windows 大仓实操坑 D8-D10/D16、合并口径 D19、外部化验证教训） | work4ai\工程化手册库\（Windows 十万级文件仓管理与克隆台账实践卡） |
| kylinos | 麒麟经验/工作/cuda/（ncu.md、优化方法.md、算子.md、指标.csv） | work4ai\讲透高性能计算\（当前仅 README.md，可作『作者早期 CUDA 工作笔记选粹』一节，与 讲透GPU与系统级\06-CUDA-kernel.md 互链） |
| kylinos | 麒麟经验/工作/mindspore源代码情景分析/（ai编译/编程接口/计算图/设计目标/数据处理框架/模型部署/硬件加速器/分布式训练 8 主题） | work4ai\讲透TVM\ 或 讲透分布式AI系统\ 的『国产框架对照』附录（work4ai 当前无 MindSpore 单元，按需新建） |
| kylinos | 麒麟经验/想法/（2024.md、2025.md、2026.md、ai工程化.md、机器学习和人工智能.md + 5 份数学书单） | work4ai\视角库\（作者问题演化史：云平台→AI 编译）与 top-math-courses\（俄罗斯教材/名著译丛书单对照） |
| kylinos | khatch/README.md:8-13 + khatch/specs/template.md + 3 份代表性 spec（data_protection.md、scheduler_affinity.md、quota_manager.md） | work4ai\工程化手册库\（『规格驱动开发的工业样本卡』，与 AGENTS.md 的 brainstorm→spec→plan→SDD 链互证） |
| kylinos | releases/README.rst + docs/SUMMARY.md + releases-doc/SUMMARY.md（三份发行版工程文档，合计 <10 KB） | work4ai\实例\用例库\（『OpenStack 私有云发行版工程』产业用例卡，一页纸，不搬代码） |
| master-equivalent | 新中特/ocr/ 的『扫描教材→OCR→章节切分→闪卡/摘要/模拟卷』流水线（方法论+脚本组织方式，不搬代码） | work4ai\工程化手册库 或 复杂系统迭代：新增一张『批量知识加工流水线』方法卡/索引入口 |
| master-equivalent | 计算机/复习计划.md 的『题型分值×出题频率×优先级』备考工程学模板 | work4ai 索引：作为个人知识工程案例的方法论参考（可复用于任何认证/备考类知识组织） |
| master-equivalent | 计算机/知识点补充/05_人工智能原理.md（经典 AI 考点：归结推理/A*/BP/专家系统，按真题年份标注） | 与 work4ai\讲透符号主义 桥接互链（考点速查视角补充） |
| master-equivalent | master-equivalent-breakpoint.md 的『载体登记→跨仓排撞→评估击落→自动化检查建议』闭环（≈137 个类比载体台账 + 5 条可自动化检查 + 政治承诺地板三档纪律） | work4ai essence 方法论侧：作为跨仓载体查重与富化断点台账的实战样本（与 check_enrichment.py 配套的流程证据） |
| math | math-analysis/analysis-family-map.md（+ abstract-analysis-map.md / textbook-sources.md） | work4ai\讲透数学\讲透分析\（挂为『分析学家族地图』伴读页，与 00-体系结构.md 互链；textbook-sources 的网络源索引与死链台账作附录） |
| math | gtm/books/GTM001-140/*/analysis.md（132 张） | work4ai\讲透数学\ 对应分支（按 GTM 主题分流：代数→讲透代数学、拓扑→讲透代数拓扑/讲透拓扑学、分析→讲透分析各子目录、数论→讲透数论 等）作『GTM xx 分析卡』伴读；或先仅索引——gtm/INDEX.md 的 270 行书目表→top-math-courses/TEXTBOOK_LIBRARY.md |
| math | bibpipe/README.md 通道矩阵 + 7 条契约 + channels.py | work4ai\code-projects\tech-insight\（采集管线事故契约互鉴）或 工程化手册库（新增『书目/网页采集管线通道矩阵与事故契约』卡） |
| math | pcm/INDEX.md（288 篇索引 + 三卷映射 + 拉动计数机制） | work4ai\top-math-courses\TEXTBOOK_LIBRARY.md 互链（PCM 从书单级提及升为逐篇索引指针）；DA1-DA3 决策可入 视角库（『地图优先』读法） |
| math | modeling-graphics-map.md（建模·模型·图形图像四层漏斗图） | work4ai\讲透数学建模\（『数学供给侧→建模方法论→模型谱系』跨轨俯瞰页） |
| math | notes/ 中文书系聚合（现代数学基础丛书 105 册 / 华罗庚文集 / 布尔巴基 / 斯米尔诺夫 / 普里瓦洛夫 / 哈工大刘培杰 等目录） | work4ai\top-math-courses\ 或 讲透数学\GB-T13745全景.md 旁（中文教材目录层，work4ai 侧无对应物；注意 39 本 [W] 扫描件目录缺口） |
| mips-sim | docs/cpu-book/（63 章教材） | 讲透GPU与系统级 的体系结构子库（或独立桥接页），是 work4ai 体系结构线的现成骨架 |
| mips-sim | GPU_MODE_INDEX.md + GPU_MODE_CROSSWALK.md | 讲透GPU与系统级 索引层，直接复用其对 gpu-mode 50+ 讲座的逐讲映射 |
| mips-sim | Perspectives/ 100 视角 | 视角库 的『体系结构/模拟器视角包』 |
| mips-sim | 02-tcg/notes/ 四篇 | 讲透GPU与系统级/DBT-TCG 原理笔记（讲透GPU与系统级 的 TCG 底层支撑） |
| mips-sim | REALITY_CASES.md + REAL_PROJECTS.md | 用例库/体系结构真实案例锚定 |
| model-v2 | research/01-模型创新全景调研.md + research/02-模型创新全景调研-迭代版.md | work4ai\讲透MRL（新增「字节预算格点：查新与定位」延伸阅读卡）或 前沿与媒体（33 篇一手核验的 2026-09 模型创新全景深读卡，保留 [V]/[W] 分级标注） |
| model-v2 | papers-drafts/paper-E-budget-elastic-grid.md | work4ai\讲透MRL（作为「从讲透到研究」实例篇：讲透MRL\06 谱系 → 字节格点实验 → 论文稿全链路样本） |
| model-v2 | innovations/00-创新方向提案.md + innovations/e01-report.md + experiments/e01_byte_matryoshka.py | work4ai\讲透MRL\experiments（e01 纯 numpy MRL+量化网格脚本可作教学实验；提案 §4.1 的 To-MRL/MIC/MatQuant 三处勘误应回写讲透MRL\06 谱系章） |
| model-v2 | research-ideas-ledger.md | work4ai\视角库 或 本地仓库全景-Cworkspace迭代索引.md 挂载（研究 idea 台账范本：机制线×可证伪假设×成本×现状） |
| model-v2 | DECISIONS.md「是什么/为什么/否决了什么」三栏决策表 + verify.py 三段校验 + INDEX.md 硬约束节 | work4ai\工程化手册库（harness 范式卡：决策账本与完成判定外部化的自洽样本） |
| model-v2 | model-v2/MASTER-INDEX.md + model-v2/llm-innovation-research/pivot-toy-falsification-lab.md | work4ai\讲透Agent 或 强化学习视角-总入口.md 挂载（agentic RL 机制 toy 证伪实验室方法论索引；注意应取主线 C:\workspace\model 的 141/141 版本而非本目录 113/113 快照） |
| model-v2 | paper1-agent/（skill/ + mcp/src + mcp/USAGE.md + paper1-agent-mcp.zip） | work4ai\code-projects（Paper2Agent 交付范例；必须排除 mcp/exp-suite-env venv 698M、tmp/、.pytest_cache，只收 dist/zip + src + USAGE.md + reports/expected-mcp-tools.json） |
| model-v2 | （不建议搬运）reference/ 全部、_session-output-2026-10/、experiments/*.npy 与 *_stdout.txt、.git/ | 留原位——reference 为 work4ai 陈旧镜像（回流会把 09-22 前旧版讲透文件覆盖回去）；实测工件是复现证据应随 git 保留；硬约束 16 要求 model-v2 保持 git 仓库，不删源 |
| model | paper-population/draft/paper-draft-v1.4.md + experiments/e04~e07、o3/o4 的 .py 与 _stdout.txt | work4ai\讲透MRL\（新增「08-字节前沿：维度×位宽联合选择实验线」章 + experiments/ 下复现脚本；与 05-端侧部署工程 互链） |
| model | research-ideas-ledger.md（12 机制线×H-B1–H-B17）+ innovations/00-创新方向提案.md | work4ai\讲透MRL\06 附录或 前沿与媒体\（『可证伪假设台账』卡，给讲透MRL 读者一张研究缺口地图） |
| model | model-v2/papers/paper1-toy-falsification-lab/draft-v2.md + exp_suite/lab/__init__.py（ToyAgent）+ llm-innovation-research/pivot-toy-falsification-lab.md | work4ai\讲透DeepRL生态\（『toy 证伪实验室』案例：std 归一化吞没 σ²、γ 双效应、格式坍缩三规律 + 可跑 toy 复现）或 强化学习视角-总入口.md 挂卡 |
| model | model-v2/llm-innovation-research/*.md（14 份 E1–E67 实验设计与语料挖掘笔记） | work4ai\讲透DeepRL生态\（LLM-RL 实验设计库，按 E 编号索引） |
| model | model-v2/papers-population/deep-reads/ 中『接口』档（各批接口率约 13–22%，估 900–1,400 篇，需按 ledger 标签筛） | work4ai\前沿与媒体\（RL 对齐论文深读卡批次；『无关』档约一半不搬） |
| model | experiments/DEFINITION-OF-DONE.md + RUNBOOK.md + 预注册/中断批恢复/磁盘核验纪律（PROGRESS.md:27,31） | work4ai\工程化手册库（『个人研究实验纪律』手册：预注册判据 / DoD 缺口编号 / 负结果入库 / verify 外部化） |
| model | paper1-agent/（Paper2Agent skill + MCP server + zip） | work4ai\code-projects\（与上游 C:\workspace\Paper2Agent 同档收录，作为『论文→skill+MCP』实例） |
| model | reference/（1,443 md） | 不合并——是 work4ai 的快照；建议在 model/INDEX.md 改为指针链回 work4ai 真值源，防止双向陈旧 |
| network | knowledge/rfc/synthesis/tcp-patch-archaeology.md + SUMMARY.md + t-domain-map.md | work4ai\讲透计算机科学技术\讲透计算机系统结构\讲透计算机网络\（新建『RFC 补丁史观与 TCP 设计解剖』深读篇，补厚单文件骨架） |
| network | knowledge/topics/T1–T8（8 篇双区 9 节）+ knowledge/books/10-taoup.md | 讲透计算机网络\（T1/T2/T3/T5/T6/T7/T8）与 讲透计算机科学技术\讲透计算机软件\（T4 Unix 设计哲学 + TAOUP） |
| network | knowledge/frontier/SYNTHESIS-ai-cluster-topology.md + SYNTHESIS-llm-engineering-paths.md + LLM-x-NETWORKING.md + CCF-A-decade.md | work4ai\前沿与媒体\（AI×网络前沿综述卡）并与 讲透分布式AI系统\06-通信优化 互链；decade/ 143 篇仅搬 decade/README.md 作索引 |
| network | labs/py/（36 实验 + run_all.py）+ labs/T1–T8 md + RUN-LOG.md | work4ai\network-systems\（与 mini_tcp.py 同栈纯 stdlib，扩为 38 实验；run_all 自验、零链检负担） |
| network | research/sys1-decision-plane/paper/DRAFT.md + OUTLINE.md + RESPONSE-v0.1.md | work4ai\实例\（『System-1 决策平面 + LLM 级联』案例卡）或 讲透Agent\ |
| network | audits/AUDIT-REPORT.md + audits/books/ 审计范式（生成者/评估者分离、[V]/[R]/[W] 标注、回书核对） | work4ai\工程化手册库\（知识库审计方法论卡，与全局规则 3/15 同源） |
| phytium | d3000m-npu-docs-0815/docs/D3000M NPU软件栈介绍.pdf（8 页） | work4ai\端侧AI压缩技术\（新增『国产 NPU 软件栈案例：飞腾 D3000M FTN300』一节，蒸馏为 md：双路径图 + 硬指标 + 硬限制四条；PDF 按版权页『未经同意不得复制、翻译、摘抄』仅本地留不入库） |
| phytium | soft/onnxruntime_npu_ftn300_demo.tar.gz!demos/yolov5/yolov5s_phynpu_unspported_nodes.txt + D3000M NPU基于定制onnxruntime的模型部署使用手册.pdf | work4ai\讲透TVM\ 或 端侧AI压缩技术\06-端侧推理引擎对比.md（追加『厂商定制 ORT EP 接 NPU』机制卡：支持/不支持节点清单与运行时编译回退路径） |
| phytium | npu_ftn300_benchmark/bechmark/yolov5_multi.py + classify_multi.py（剥离图片/模型二进制，仅留脚本） | work4ai\code-projects\（新增 phytium-npu-benchmark 小节：TVM 四件套模型格式 + createExecutor/execute/get_res API 用法）或 仅在 code-projects/README 项目一览加索引行 |
| phytium | 旧资料/飞腾平台_perf_性能分析优化工具.pdf + 旧资料/FT-2000A_2_高性能通用微处理器软件编程手册.pdf | work4ai\讲透高性能计算\ 或 code-projects\体系结构实验室\（蒸馏『ARM PMU armv8-pmuv3 在国产 FT-2000+/64 上的 perf 内核配置与 7 counters 限制』一页卡） |
| phytium | phytium-embedded-docs/optee/README.md（手册版本×验证平台表）+ linux/ 手册清单 | work4ai\前沿与媒体\（新增『飞腾嵌入式软件栈全景』索引条目：手册清单 + Gitee 源链接，不搬 PDF） |
| phytium | armnn/src/backends/README.md（可插拔 backend 开发指南） | work4ai\讲透GPU与系统级\03-推理引擎.md（追加『Arm NN 可插拔 backend 架构』对照小节）；armnn/ 与 Tool-Solutions/ 其余源码不搬——公开仓可随时 git clone，且已 legacy |
| qiubaiying.github.io | sw.js | work4ai\GitHub生态索引\（新增『GitHub Pages 静态站工程样板』卡：Service Worker stale-while-revalidate + GH Pages 404 修复 + cache-busting 三机制摘录，仅摘机制与注释，不搬整文件） |
| qiubaiying.github.io | _config.yml + .travis.yml + Gruntfile.js（合为一张『Jekyll 博客最小工程链』卡） | work4ai\GitHub生态索引\（同上卡第二、三节：Liquid 模板继承与 site.* 配置注入 / Grunt Less 构建 / Travis jekyll build 冒烟） |
| qiubaiying.github.io | _posts/2017-12-19-为博客添加-Gitalk-评论插件.md | work4ai\GitHub生态索引\（Gitalk 接入要点 5 行摘要，作为静态站评论方案对比条目） |
| qiubaiying.github.io | _posts/ 其余 55 篇 iOS 博文 | 不合并（ObjC 时代入门级内容，与 work4ai AI 主线无关；如未来设『移动端/端侧开发』单元再评估） |
| rl-v2 | papers-deep-dive/RL-series-01..23（+ L06-train-time-scaling-rl.md、L09-post-training-evolution.md） | work4ai\讲透模型\讲透RL\（新建子目录『逐论文深读卡\』或在 07-2026最新研究全景 增『逐论文层』链接节）——与 03/05 互链，补讲透RL 缺的论文级粒度 |
| rl-v2 | papers-deep-dive/repo-series-01..38 + lists-deep-dive/rl-agentic-search、search-agent 两目录（精选 _progress 账 + 高价值卡） | work4ai\讲透Agent\讲透DeepResearch\（当前仅 README，可作首批实质内容：仓库级深读 38 篇 + 语料索引） |
| rl-v2 | research-ideas-ledger-verdicts.md + smoke-stability-matrix.md + experiment-roadmap.md + research-ideas-ledger.md | work4ai\工程化手册库\（新卡『RL 机制研究方法论：假设账本 / 预登记判据 / 噪声带裁决 / 棘轮迭代』）或 讲透模型\讲透RL\experiments 旁『研究方法论』节——四件合计 ~90KB，可整体收录 |
| rl-v2 | cuda-lab/exp60_index_budget_noise_amplification.py（r 范式参考实现）+ exp71_multiquery_coverage_redundancy.py + verify.py + iteration/exp71-ratchet.tsv、exp71-iteration-log.md | work4ai\讲透模型\讲透RL\experiments\（蒸馏为教学版：保留 docstring 四段 + fail3/仪器门/CRN 骨架，剥离 1300 行实现；与 08_bellman_and_deadly_triad.py 并列） |
| rl-v2 | paper-v3-plan/manuscript.pdf + draft-v1.1.md + citation-evidence.md + M-C0-VERDICT.md；papers-drafts/paper-A-noise-band-adjudication.md | work4ai\实例\用例库\（新增『自有研究用例』：Paper 3 投稿级全链复盘）+ 前沿与媒体（paper-A 方法论篇） |
| rl-v2 | INCIDENT-2026-09-24-rlv2-wipe.md + LOST-ASSETS-REGISTRY.md + PROGRESS.md『运行期事故登记』节 | work4ai\工程化手册库\（事故复盘卡：备份纪律 / 并发实验内存门 / 流水线与实验线分根目录） |
| rl-v2 | venue-corpus-2016-2026/README.md + INDEX.md + stats.json（不含 62MB corpus.jsonl.gz 与 raw/） | work4ai\前沿与媒体\（仅收录采集口径说明 + 索引，作为 2016-2026 全谱书目的查询入口） |
| rl | rl-v2/experiment-roadmap.md（§4 跨实验综合发现 5 条 + §1 树域×语料覆盖矩阵 + §0 优先级公式 P=T×N÷C） | work4ai\讲透模型\讲透RL\（新增『toy 实验跨实验综合发现与实验路线图方法』卡）或 前沿与媒体\ |
| rl | rl-v2/research-ideas-ledger-verdicts.md + research-ideas-ledger.md（18 假设判词账 v2.4） | work4ai\讲透模型\讲透RL\experiments\（诚实负结果库，与讲透RL 现有 experiments/ 互链） |
| rl | rl-v2/awesome-rl-for-agents/papers/（402 篇权威版深读 + INDEX.md，git 管理） | work4ai\code-projects\awesome-rl-for-agents\（按三档原则选粹或全量；与 讲透Agent 双向互链） |
| rl | meta-rules/README.md（十条核心元规则）+ batch1-4 全文 + AGENTS.md（工作区总纲） | work4ai\工程化手册库\（harness 工程元规则卡 + 会话纪律模板） |
| rl | _collected/RL_PANORAMA_v1.md、REWARD_MODEL_FAMILY_v1.md、repos_papers_linkage.md、_collected/papers_panorama_report.md | work4ai\前沿与媒体\（RL 论语全景与奖励模型家族报告） |
| rl | rl-v2/INCIDENT-2026-09-24-rlv2-wipe.md + LOST-ASSETS-REGISTRY.md + PROGRESS.md 事故登记节 | work4ai\notes\ 或 工程化手册库\（『并行 agent 文件名空间争用 / 无 remote 工作区清空』事故案例与备份纪律卡） |
| rl | rsi_lab/docs/papers/ 三篇 NAACL 全稿 + rl-v2/papers-drafts/ 7 篇 | 仅索引：work4ai\本地仓库全景-Cworkspace迭代索引.md §1 总表追加 rl 行 + 论文清单指针（正文留原位） |
| sci-os | vault/chemistry/（10 节点）+ vault/biology/（10 节点） | work4ai\讲透化学\ / work4ai\讲透生物\（新建两宇宙，每节点自带三件套可直接成卡）；或先挂 code领域\08-世界本质\essence\01-natural-sciences\chemistry,biology 作为概念级补充 |
| sci-os | tools/sci/（8 模块 884 行）+ tools/tests/（137 用例）+ lean/（6 个 .lean）+ vault/ 全量 + README/PROGRESS/DECISIONS/LEARNING/RESEARCH | work4ai\code-projects\sci-os\（全量收编，按 code-projects/README 三档原则剔除 .venv 98M/2844 文件、lean/.lake 4.3M、index.db 1.1M、.superpowers 54 文件后约 1MB）——『知识图谱+检查器+MCP』范式对 work4ai 自身 linkcheck / essence check_enrichment.py 有直接参考价值 |
| sci-os | vault/math + vault/physics 32 节点的 `## 第一性原理` 与 `## 3b1b` 段 | 讲透数学 / 讲透物理学 对应家族的『直觉三节』补充源（可选；需逐节点比对避免与既有 essence 富化重复） |
| sci-os | vault/materials/ 12 素材锚点（author/type/url 结构化） | top-math-courses/TEXTBOOK_LIBRARY.md、top-physics-courses/RESOURCES/ 的结构化条目补充 |
| sci-os | RESEARCH.md 猜想五态循环 + DECISIONS.md D8/D3 + vault/conjectures/euler-prime.md（负结果协议首例） | top-math-courses/PROPOSAL-数学重发现系统/（猜想状态机 + refuted 入库协议的参考实现） |
| sci-os | LEARNING.md mastery 0-4 分级 + 习题证据门禁（graph.py:105-123） | 费曼学习法/（『能教才算懂』的机器可查实现：mastery=4 必须有非空费曼段） |
| sci | study-notes/methodology-distilled.md（含 §4 同构映射表 / §7 一页清单 / §8 冲突调和） | work4ai 新建 讲透科研写作\（总纲篇）——work4ai 唯一缺失的『科研技能』层，整篇入库并保留 [V]/[R] 溯源标记与 §9 版本注记 |
| sci | study-notes/paper-reading-method.md + study-notes/templates/paper-note-template.md + study-notes/ai-research-craft.md | work4ai\讲透公开课\（『AI 论文精读方法论 + 模板』与『AI 科研方式论』两卡，与 06-CS336论文精读、Karpathy经典代码精读 并列互链） |
| sci | study-notes/task5-李沐论文精读-60分P.md + study-notes/task6-斯坦福SCI写作课-54分P.md + study-notes/task7-带读AI经典论文100篇-101P.md | work4ai\讲透公开课\（三份课程深读笔记：李沐/Yannic 互为中西读法对照，Sainani 补英文句法级写作；与 前沿与媒体\23 互链） |
| sci | study-notes/paper-reading-{dqn,ppo,sac,trpo,ddpg,rainbow,instructgpt,dpo}.md + paper-reading-era12-genealogy.md + paper-reading-era3-genealogy.md + sutton-barto-notes.md | work4ai\讲透模型\讲透RL\（新增『论文精读附册』子目录，与 01/02/03/08 各篇双向互链；谱系台账与 08 的 Actor-Critic/SAC 篇对照） |
| sci | study-notes/task2-麦博士的学术干货-44视频全集.md + task3-宇凡聊学术-4合集72集.md + task1-科研第一课-啥都会一点的研究生.md + craft-of-research.md + schimel-writing-science.md + glasman-deal.md + day-gastel.md | work4ai\讲透科研写作\（经管/社科/CS 三学科方法论对照 + 四本经典书精读；三本 [R] 笔记须保留标记与复核清单） |
| sci | study-notes/frontier-digest/2026-10.md（例程与判读方法部分） | work4ai\前沿与媒体\（新增『HF daily papers 月度判读例程』卡，与 01-AI顶级信息源实时清单 / 02-后训练信息源专题 互链） |
| sci | study-notes/bookshelf.md + study-notes/ai-rl-track.md（两份策展真值源） | work4ai\讲透公开课\04-全领域学习路径总览.md（作为『科研方法书单』与『AI/RL 学习轨』外部指针行，不搬正文） |
| script-tools | Mathematics_Articles.md / Mathematics_Articles.pdf | 不合并——两产物为空壳，没有任何可搬运内容 |
| script-tools | kexue-fm.py 的目标源指针（https://kexue.fm/category/Mathematics） | work4ai\前沿与媒体\01-AI顶级信息源实时清单.md（新增『科学空间 kexue.fm｜中文数学/ML 博客』一条，与 讲透模型\讲透Transformer\12-权威资源库.md:125 的既有登记互链）——这是本目录唯一对 work4ai 有正向价值的部分 |
| script-tools | kexue-fm.py（作为反面案例，非作为工具） | （可选）work4ai\notes 或 harness 教学材料引用其 :98『全部完成！』假完成信号；不建议作为工具并入 code-projects\tech-insight——若要复活 kexue 源，应以 tech-insight\src\collectors\rss_collector.py:33-37（feedparser + XML fallback）为模板重写 |
| tools | lean-4.33.1-windows/src/lean/Init/Prelude.lean（+ Init/Tactics.lean、Init/Grind.lean、Init/Omega.lean、Lean/Elab/*） | work4ai\讲透Lean4数学（'读 Lean 源码'章节的一手引用源：引路径+行号，不复制源码） |
| tools | lean-4.33.1-windows/include/lean/lean.h:92-150（对象模型/RC/标签表） | work4ai\讲透Lean4数学 或 讲透形式化验证（新增'Lean 运行时与 Prop 擦除'卡） |
| tools | share/lean/lean.mk（单文件构建管道）+ 本卡记录的用法（lean.exe X.lean 退出码 0；#print axioms 输出仅 propext/Quot.sound 或无公理为洁净） | work4ai\CS必学工具箱.md 或 讲透形式化验证\experiments\env_check.py 旁（'本机 Lean 4.33.1 工具链速查'小节） |
| tools | lean-windows.zip | 无（建议删除以回收 803 MiB，归档与解压目录内容等价冗余） |
| tvm-test | tvm-exp.ipynb cell 0 outputs[0] 报错栈 | work4ai\讲透TVM\deepwiki\INDEX.md 勘误区追加一行（『旧版 TVM 遇 NumPy 2.0：import 即崩于 tvm/_ffi/runtime_ctypes.py:88 np.float_，修法升级 TVM 或 numpy<2』）或新建踩坑卡——唯一有真实价值的资产，因 DeepWiki 快照缺真实环境踩坑 |
| tvm-test | tvm-exp.ipynb cell 0 第 6-17 行 MLP 类定义 | work4ai\讲透TVM\deepwiki\4.4-nn.module-frontend.md 最小示例（可选，价值极低，该页已有更完整的官方示例） |
| tvm-test | .ipynb_checkpoints/tvm-exp-checkpoint.ipynb | 不合并（空壳） |
| 图形学 | gltut/Documents/Tutorials.xml + Outline.xml + Basics/Positioning/Illumination/Texturing.xml 的逐章 Concepts 清单 | work4ai\讲透计算机科学技术\讲透计算机应用\讲透计算机图形学\（README.md '教材锚' 节追加 McKesson《Learning Modern 3D Graphics Programming》：本地路径 C:\workspace\图形学\gltut\Documents\ + 在线版 paroj.github.io/gltut；并把 Outline.xml 的逐章 Concepts 蒸馏为'OpenGL 管线概念清单'子文件，供'光栅化'与'GPU 管线'两章取材） |
| 图形学 | gltut/Documents/History of Graphics Hardware.xml（11 节） | work4ai\讲透GPU与系统级\（新增'PC 显卡硬件史'索引卡：Voodoo→GPU Divide→Rise of the Compilers→Modern Unification 时间线 + 本地 XML 路径指针）或 讲透AI历史\ 硬件篇 |
| 图形学 | gltut/Documents/Optimization.xml（顶点格式/状态切换/瓶颈三分法） | work4ai\讲透GPU与系统级\ 或 讲透高性能计算\（'图形管线性能工程'参考卡：Fragment/Vertex/CPU 瓶颈定位与测量方法） |
| 图形学 | stb/docs/stb_howto.txt（7 条单文件库守则）+ docs/why_public_domain.md | work4ai\工程化手册库\（新增'C 单文件库设计守则'方法论卡：7 条逐条中文转述 + 公有领域/MIT 许可策略讨论） |
| 图形学 | stb/stb_image.h 头部文档（:1-150 版本史/贡献者/用法）及 stb_image_write.h、stb_image_resize2.h 对应头 | work4ai\讲透Llamafile\deepwiki\15.2-sqlite-and-media-libraries.md（stb_image 段落追加本地源码路径指针，供 llamafile 依赖深读时跳转） |
| 图形学 | gltut/Tut 01 Hello Triangle/Tut1.cpp（177 行最小 OpenGL 通路）+ Tut 05 Objects in Depth/ 六步递进 | work4ai\讲透计算机科学技术\讲透计算机应用\讲透计算机图形学\（'光栅化'章的可运行参考代码指针；只链路径不复制源码，保留上游 MIT 许可） |
| 政治 | 73 个文件的元数据（书名/作者/格式/页数/文字层/下载批次） | work4ai\code-projects\政治学研修\docs\原典书库索引.md（新建：按 7 簇分组、标注 13 本↔精读笔记映射、4 本零覆盖稀缺书、3 本未完成下载、44 本需 OCR、本地绝对路径）——只搬元数据不搬文件 |
| 政治 | 本库 13 本原典 PDF ↔ 政治学研修 13 本精读笔记（books/*.md） | 反向桥接：在各 books/*.md 头部加『原典：C:\workspace\政治\<文件名>（<页数>p/<文字版｜扫描>）』指针，并在 政治学研修/入库说明.md 补一节『原典书库位置』 |
| 政治 | 吴思：潜规则 / 吴思：血酬定律 / 金观涛-刘青峰：兴盛与危机 / 杨继绳：中国当代社会各阶层分析（work4ai 零覆盖） | code-projects\政治学研修\04-chinese-politics\books\ 新增精读笔记（需阅读后撰写，属内容工作非搬运） |
| 政治 | 22 本有文字层 PDF 的全文（政治学通识/政治学（第三版）/国家为什么会失败/亨廷顿/西方政治思想史/中国历代政治得失 等） | code领域\08-世界本质\essence\data\political-books-extracted\（沿用既有 filename/md5/pages/toc/full_text JSON 格式；注意 .gitignore ≥10MB 红线，大书 JSON 需分卷或仅本地保留） |
| 政治 | 群书治要译注(套装共10册).epub、读通鉴论（套装共5册）.epub | 讲透历史学/讲透政治学 中国原典侧的文本来源（epub 抽取产物沿用 essence epub_*.json 惯例，该类大 JSON 已被 .gitignore 第 154/162 行排除） |
| 政治 | 经济金融 11 本 + 学术写作 8 本（偏题） | 不迁动；仅在索引中标注重叠单元（讲透经济学 / 前沿与媒体 / 视角库），供日后按需取用 |
| 社科 | 118-falsifiability-tracker/README.md（60 条可证伪预测注册表） | work4ai\实例\用例库\（新增『社科议题可证伪预测台账』）或 前沿与媒体\（社会议题专题的可证伪附录）；机制本身可推广为讲透宇宙通用『预测台账』模板 |
| 社科 | 100-fallacy-examples/（12 文件谬误库）+ 80-meta/statistics-traps.md | work4ai\讲透统计学\讲透社会统计学\ 或 讲透社会学\讲透社会学方法\（『社科论证谬误库』一章） |
| 社科 | 92-data/（13 个因果推断/面板/网络/文本分析代码骨架） | work4ai\code-projects\社会规律计算实验室\（新增 08-causal-inference/ 子目录，与现有 ABM/博弈论 py 互补）或 讲透统计学\ |
| 社科 | 104-essence-distillation/（5×10 条核心洞察）+ 115-classic-debates/（6 场经典对决） | work4ai\讲透社会学\讲透社会学理论\ 与 讲透经济学\（作为『十问十答/经典对决』入口卡，需先核验溯源） |
| 社科 | 110-network-graphs/README.md（反向索引层设计 + 复现 SQL）+ notes/2026-07-27-comprehensive-audit.md（批量生成后审计方法论） | work4ai\docs\ 或 本地仓库全景-Cworkspace迭代索引.md 的方法论附录（『大库如何自审计/如何建反链』参考）；同时在该索引文件补一行 C:\workspace\社科 指针 |
| 社科 | MASTER-INDEX.md 五条阅读路径的『角色驱动选课』模式 + 108-personal-curriculum/ | work4ai\讲透社会学\ 等 README 的『阅读路径』节（形式参考，内容不搬） |
| 自然科学 | 109-scientific-pitfalls/（24 文件） | work4ai\讲透科学的现代性\ 新增『科学方法论陷阱库』子目录，与 02-可重复性危机.md、讲透统计学 互链 |
| 自然科学 | 108-non-western-science/（14 文件） | work4ai\讲透科学技术史\讲透科学思想史\ 作为『非西方科学传统』分支 |
| 自然科学 | 105-equations-archive/（29）+ 106-classic-experiments/（30） | work4ai\讲透物理学\讲透物理学史\ 或 top-physics-courses\ 作为『核心方程档案 / 经典实验复现』参考层（带 Python 复现，需先跑通验证） |
| 自然科学 | 80-meta/math-physics-verification-report.md | work4ai\讲透物理学\ 作为『数值验证报告』方法范例，与 essence 方法论的完成判定思想互证 |
| 自然科学 | 95-key-data/natsci-knowledge-index.db + 80-meta/knowledge-graph-query-cookbook.md | work4ai\code-projects\ 作为『md 知识库 → SQLite + FTS5 索引』管线样例（与 tech-insight 同类），须附『快照陈旧 + 54% 死链』警示 |
| 自然科学 | 20-practice/frame-reverse-engineering.md + omitted-variables.md + cross-dimension-matrix.md（3 方法模板） | work4ai\视角库\ 或 故事化学习法\ 作为『框架逆向工程』方法卡 |
| 自然科学 | 110-frontiers-2026/04-ai4science-paradigm.md | work4ai\实例\讲透AIfor各学科\README.md 或 code-projects\世界模型与AI4Sci调研\ 作为互链入口 |
| 自然科学 | 10-disciplines/_master-index.md（学科依赖矩阵） | work4ai\讲透数学\GB-T13745全景.md 旁作为『自然科学 T0-T4 学科依赖矩阵』单页参考 |
<!-- assets:end -->

## 4. 网络治理呼应

本索引是《[复杂系统迭代work4ai.md](./前沿与媒体/55-AI复杂系统与涌现专题.md)》可证伪预测的第一次系统实践：
- **补桥**：本文件 + 用例库映射行，把 5 个"孤儿引用"姊妹库接入 work4ai 网络；
- **温度诊断**：workspace 整体处于"高 T 探索后未降温"态，建议进入固化期（执行合并清单、补回链、提交未入库资产）；
- **hub 检查**：work4ai 入度来源已从"内部讲透系列互引"扩展为"外部项目方法论依赖"——hub 地位成立，单点风险可控（方法论已外化为 neo-os 契约层副本）。
- **2026-12 温度诊断**：活跃 7/49（full 卡；磁盘口径 9/55，含 2 条 C 层外部仓同步），workspace 已从 v1 诊断的"高 T 探索后未降温"进入"多仓冻结、脉冲间无负反馈固化"的分相态——07–08 爆发期与 09–10 RL 域脉冲期均已冻结，11 月仍活跃的自有仓仅 ai / network / math / essence / master-equivalent 5 个；下一步固化动作 = 执行 §3a 未核销项（#1 mips-sim 53 文件提交 / #2 用例库立卡 / #5 单篇 / #10 CSV）+ 子项目②收编。

## 5. 数据与复现

```
.research/workspace-repos/
  inventory-meta.yaml        # 79 条目分类真值（layer/depth/status/fate/note）
  inventory-2026-12.tsv      # build_inventory.py 度量 × 分类 → 79 行（55 磁盘 + 24 墓碑）
  ghosts-2026-12.tsv         # 15 个已消失名字去向（find 取证：10 已收编 / 5 去向不明 [不确定]）
  outline.yaml               # build_outline.py：79 items + 批次 T1/D1-D3/F1-F12
  fields.yaml                # v2：v1 七大字段组 + status/depth_tier/fate
  prompts/{full,diff,tombstone}.md   # render_prompt.py 渲染 → 每 agent 一卡
  results/*.json             # 73 卡 = 49 full + 24 tombstone；validate_cards.py --strict exit 0
  build_panorama.py          # TSV + ghosts + results → 总表/附录/去向，按 <!-- xx:start/end --> 标记幂等拼入本文件
方法: build_inventory → build_outline → render_prompt → 分批 general-purpose agent → validate_cards → build_panorama（幂等）
```

📌 **下一步**：§3a 未核销项（#1 mips-sim 53 文件提交保护 → #2 用例库立卡 / #5 ai-os-dd 单篇 / #10 CSV 合入）→ 子项目②「收编入库」按 §3b 清单执行；v1 建议顺序（1 数据安全 → 2/5 桥接 → 3/4/10 内容合并 → 6/7/8/9 借鉴互链）仍适用。

## 6. 增补：2026-09-09 六仓收编（code-projects/）

本索引之后 workspace 又新增四个仓（political-studies / tech-insight / trending-repos / 体系结构），连同已列的 world-ai4sci-math、social-laws 共六仓，于 2026-09-09 按用户指令「集成合并、不保留原文件夹、转成 code 领域」一次性收编入 [`code-projects/`](./code-projects/README.md)：

| 仓 | 收录档 | 去向 |
|---|---|---|
| political-studies | 全量（233 文件，讲透政治学仅 GB/T 骨架无正文重合） | code-projects/政治学研修/ |
| 体系结构 | 双库选收（剔 .opencode×2/gpu-mode-resources ~170MB） | code-projects/体系结构实验室/ |
| tech-insight | 全量（83 文件，仓库唯一自动采集管线） | code-projects/tech-insight/ |
| world-ai4sci-math | 选粹 29.8%（见总表 A 行） | code-projects/世界模型与AI4Sci调研/ |
| social-laws | 选粹（见总表 B 行） | code-projects/社会规律计算实验室/ |
| trending-repos | 蒸馏（8 报告收 6 弃 2；453 仓克隆 177 万文件不入库） | code-projects/GitHub热门仓分析/ |

六源目录收编验收后删除，workspace 收敛为单 hub。

## 7. 根目录旧档处置（已执行记录——由 agent-map 并行会话于 2026-12-01 执行，本刷新未动手）

`C:\workspace\project-doc.md`（2026-06-06，49 项目口径）已于 2026-12-01 迁入 `C:\workspace\_archive-2026-12\`（物理收编③ Tier S2；该目录 README 带 md5 与恢复法 `mv _archive-2026-12/<file> .`，work4ai 另有备份提交 47b2d1f22）；`C:\workspace\AGENTS.md` 于 2026-12-01 01:50 由同一会话重写为指针（真值源 `work4ai/.research/agent-map/inventory-2026-12.tsv`，旧版 49 项目 / 「META-RULES 52 条」口径已被其标为过期；实际 `harness-meta/meta-rules.md` 为 R1-R64）。两者均在账本：AGENTS.md 为 E 层 appendix，project-doc.md 为 E 层墓碑「已迁移」。spec D3 原则不变——仓库外文件无 git 保护，本刷新不触碰根文件；project-doc 记载但已不在顶层的名字见 §7a「历史目录去向」；其从未记录的 20+ 目录（RL 域 rl / rl-v2 / model / model-v2，sci / 政治 / 社科 / 自然科学 / exam，harness-meta，agent-guide，AI编译器研究 / AI基础设施研究 等）现已全部在 §1 总表。另注：AGENTS.md 的真值源 `agent-map/inventory-2026-12.tsv`（55 行）的层切分为 A16 / B15 / C14 / D3 / E7，与本文件 A12 / B16 / C13 / D8 / E6 不同——两账本分层口径各异（agent-map 面向 opencode 会话加载的工作区分层；本文件分层来自 `inventory-meta.yaml`，单列 D 层基建/工具/工作目录与 E 层非资产），磁盘条目集两边一致（均 55，名字集零差），差异只在层归属（14 条层不同，如 agent-guide A↔B、k8s/hpc B↔D、android-os D↔C、gpu D↔E）；本文件数字一律以 `workspace-repos/inventory-2026-12.tsv` 为准。

## 7a. 附录

### E 层非资产（零 agent）

<!-- appendix:start -->
| 条目 | kind | 规模 | 说明 |
|---|---|---|---|
| `_archive-2026-12` | dir | 66.4M / 5 文件 | 根目录非资产隔离区（agent-map 物理收编③）；4 文件 + README；用户确认后可 rm -rf；command ls 复核 README.md … |
| `AGENTS.md` | file | 11.0K / 1 文件 | opencode 自动加载；2026-12-01 01:50 已由 agent-map 并行会话重写（真值源 work4ai/.research/agent-… |
| `.pytest_cache` | dir | 1.3K / 4 文件 | pytest 缓存，4 文件 |
| `.mcp-data` | dir | 0B / 0 文件 | 0 文件 |
| `ProgramData` | dir | 0B / 0 文件 | 0 字节 0 文件 |
| `gpu` | dir | 0B / 0 文件 | 0 文件 0 条目空目录 → D 改 E；2026-12-01 01:49 物理收编③ Tier S2 删空目录时未动，command ls 复核仍在磁盘（0… |
<!-- appendix:end -->

### 历史目录去向（project-doc.md（2026-06）与 v1 卡引用过、现已不在顶层的名字）

<!-- ghosts:start -->
| 已消失名字 | 去向 | 证据 |
|---|---|---|
| neo-os | 已收编 → code领域/07-软件可解释性/neo-os/ | find 1 命中 /c/workspace/work4ai/code领域/07-软件可解释性/neo-os；code领域/迁移完成报告 §二 对账 87→8… |
| math-expert-pro | 已收编 → code领域/04-数学基础/math-expert-pro/ | find 1 命中 /c/workspace/work4ai/code领域/04-数学基础/math-expert-pro；对账 2803→2803 全平；2… |
| economy | 已收编 → code领域/09-投资与经济/economy/ | find 1 命中 /c/workspace/work4ai/code领域/09-投资与经济/economy；对账 3→2（.opencode 缓存用户豁免）… |
| Machine-Learning-Interviews | 已收编 → code领域/05-系统与ML工程/Machine-Learning-Interviews/ | find 1 命中 /c/workspace/work4ai/code领域/05-系统与ML工程/Machine-Learning-Interviews；对账… |
| csdiy | 已收编 → code领域/01-学习路线/csdiy/ | find 2 命中：work4ai/code领域/01-学习路线/csdiy（原件；对账 48,630→885 自有+索引卡，github-repos 21G… |
| Awesome-ML-SYS-Tutorial | 已收编 → code领域/05-系统与ML工程/leemiracle/Awesome-ML-SYS-Tutorial/ | 首轮 -type d/-maxdepth 4 为 0（落点深度 5）；文件+变体补查（-maxdepth 5）命中 1：…/leemiracle/Awesom… |
| linux | 去向不明 → [不确定] | find 18 命中全为无关：ai/physics-series/books 三本 Linux 书名、ai-os-dd/formal_linux 等 4、ky… |
| llvm | 已收编 → code领域/02-编译器与LLVM/ | find 3 命中均在 work4ai/code领域/02-编译器与LLVM（本目录+llvm_experiments+LLVM项目研究）；code领域/RE… |
| rust-work | 去向不明 → [不确定] | find -type d 0 命中；文件+变体补查（*rust*work*）仅 讲透SGLang/explain/sglang-rust-worker_man… |
| leemiracle | 已收编 → code领域/05-系统与ML工程/leemiracle/ | find 1 命中 /c/workspace/work4ai/code领域/05-系统与ML工程/leemiracle；对账 252→252 全平；2026-… |
| trending-repos | 已收编 → code-projects/GitHub热门仓分析/ | find -type d 0 命中（克隆目录未入库）；code-projects/GitHub热门仓分析/INDEX.md 自述"源：C:\workspace… |
| learning | 去向不明 → [不确定] | find 37 命中均为他项目内 learning/ 子目录（ai-atlas/rl/growth-hub/gongwen-mastery/aiplugin-… |
| SatellinkALG | 去向不明 → [不确定] | find -type d 0 命中；*satellink* 变体补查亦 0；project-doc L73 "Satellite comms + ML vis… |
| fastisslow | 已收编 → code领域/09-投资与经济/fastisslow索引.md（仅索引卡） | find -type d 0 命中；文件检索命中 work4ai/code领域/09-投资与经济/fastisslow索引.md；对账 16→0+索引卡（11… |
| 彭于斌 | 去向不明 → [不确定] | find 0 命中（含文件与变体补查）；project-doc L91 "OpenGL slides"；不在 16 源对账表与删源记录 |
<!-- ghosts:end -->

## 7b. 增补：2026-12-01 GitHub 生态索引（`GitHub生态索引/`）

> 非 C:\workspace 外部仓，是本仓库**新建**的生成型资产：13 个 GitHub topic 种子抓取 → 47 赛道归类 → 对接 55 讲透宇宙覆盖实测 → agent 查询 CLI。入口 [`GitHub生态索引/README.md`](GitHub生态索引/README.md)；设计 [`spec`](docs/superpowers/specs/2026-12-01-GitHub生态索引-design.md)。

## 8. 2026-12-01 刷新日志（v1 → v2）

| 项 | 值 |
|---|---|
| 范围 | 56 顶层条目（含 work4ai；`command ls -A` 复核 55 + work4ai）→ 账本 79 行（55 磁盘 + 24 墓碑） |
| 分层 | 磁盘 A12 / B16 / C13 / D8 / E6（appendix）；墓碑 24 = A4 / B3 / C4 / E13（D 层 0） |
| 卡片 | results × 73：新 full 37 + diff 刷新 12（v1 13 − essence）+ 墓碑 24；appendix 6 零卡 |
| 批次 | 16 批 = T1（24 墓碑）/ D1–D3（12）/ F1–F12（37），每批 `validate_cards.py --strict --only` exit 0；终验 full `--strict` exit 0 |
| 验证 | pytest 20 passed（含 build_panorama 2 测）；build_panorama.py 两次运行输出一致（幂等）；linkcheck 0 死链 |
| 待补 | 卡内勘误已全部修完（终审修复波，2026-12-01）：FoLL 卡 2e643ae「波6」→波7 / 「三载体」→2 载体；rl-v2 卡日分桶 6/7→5/8、learning/ porcelain 标记 ?→ M、INDEX 7.6KB→7,054 B；essence 卡「13 个 root 100%」→12（一句话本质 + 完成度两处）；csdiy 卡 growth-hub csdiy-*-complete.md 8 篇→7、分支误注 math-universe→github-eco-index；k8s 卡 scale 勘误已修（c40a899ca）。仍遗留（风格项，非事实错）：fresh 卡 key_files 绝对路径 vs diff 卡相对路径 |
| 账本勘误候选（下轮盘点翻转） | Paper2Agent A→C：remote `github.com/jmiao24/Paper2Agent`、HEAD 作者 Jiacheng Miao（Stanford）、LICENSE 版权人同、README 引 Nature 2026（DOI 10.1038/s41586-026-11044-y）——证据一致指向外部项目浅克隆；本轮账本仍记 A（TSV 为唯一真值），证据见 results/Paper2Agent.json uncertain[0] |
| 去向修正 | math-expert-pro / neo-os / economy / Machine-Learning-Interviews / csdiy → code领域（已收编，main 侧 b77bb377a）；project-doc.md / conda.html / opencode-upgrade-2026-07-25.md / storyshi.ab → _archive-2026-12/；9 个空 E 目录已删；其余见 §7a |
| 规模修正 | v1「20 仓」→ 21（+deepseek-harness）；探索期曾报 65+ / 67 / 68 / 74 / 78，2026-12-01 物理收编③ 后精确 55 磁盘 + 24 墓碑 = 79 行 |
| 执行 | 计划 docs/superpowers/plans/2026-12-01-workspace全景v2刷新.md（Task 1–9）；本提交父链含 b77bb377a（csdiy 实例合 main 已落地） |
