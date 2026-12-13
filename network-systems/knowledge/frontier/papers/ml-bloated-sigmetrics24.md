# ML 系统臃肿与漏洞（SIGMETRICS'24）——精读笔记

## 元信息

- **论文**：Machine Learning Systems are Bloated and Vulnerable
- **作者**：Huaifeng Zhang、Fahmi Abdulqadir Ahmed、Dyako Fatih、Philipp Leitner、Ahmed Ali-Eldin（Chalmers University of Technology）、Akayou Kitessa（Addis Ababa University）、Mohannad Alhanahnah（FitStack，即 LMCAS 作者）
- **venue**：ACM SIGMETRICS 2024，正式发表于 PACMNET（*Proceedings of the ACM on Measurement and Analysis of Computing Systems*），DOI 10.1145/3639032（卷期号未载于本库元数据〔V〕）；收割时引用数 Crossref 9 / S2 13
- **本地 PDF**：`data/venues/pdf/sigmetrics/2024/0285-machine-learning-systems-are-bloated-and-vulnerable.pdf`——arXiv:2212.09437v3 预印本版式（26 页，2024-01-25）；pypdf 全文通读，抽取质量良好（数字直接读自正文 Table 2/4/5/6/9 与附录 Table 7/8/10/11）
- **工件**：MMLB 框架开源（github.com/ChalmersMASS/MMLB，约 3,300 行 Python；与 Cimplifier 原作者团队协作重新开源）
- **读法**：测量型论文——重点读操作化定义（Def.3.1–3.6）、RQ1–RQ6 的数字证据与 threats to validity；图表数值均落在正文表格，无幅值估读

## 一句话与向外行解释

- **一句话**：对 15 个 TF/PyTorch/Nvidia 官方 ML 容器做首个系统性 bloat 测量——按"单任务运行时实际访问的文件集"定义臃肿，量出 bloat 占容器体积最高 **80%**、拖慢 provisioning 最高 **3.7×（+370%）**、贡献已登记 CVE 最高 **99%**；臃肿主体是 ML/GPU 包的巨型共享库，而 CVE 主体竟是 generic OS 包。
- **外行版**：官方"AI 工具箱"集装箱里八成东西是你这次活儿用不上的（备用零件、整箱说明书、隔壁工种的设备）——船运更慢、仓库更贵，而且箱里从不运转的老旧零件照样被安检逐一登记在案。按"本次要干的活"重装箱子：活儿干得一样好（loss/精度/耗时不变），提货快 3.7 倍、安检清单薄 99%。

## 测量设计（对象/方法/规模矩阵）

- **对象矩阵（Table 1，15 容器）**：
  - 框架：TensorFlow 2.4/2.6、PyTorch 1.11/1.12——按 DockerHub 拉取量选双寡头（TF 官方镜像 >75.6M 次、PT >9.9M 次，2024-01-04 API 口径）
  - 任务：training / tuning / serving（serving 用 TF Serving 与 TorchServe）
  - 模型域：NLP（BERT、Transformer）、Image Classification（ResNet、EfficientNet）、Image Segmentation（MaskRCNN）
  - 镜像源：TF/PT 官方镜像 + Nvidia GPU Cloud（NGC）；模型取自 TF Model Garden、PyTorch Examples、Fairseq、Nvidia DLExamples
- **环境**：AWS EC2 g4dn.xlarge（4 vCPU / 16GB / Tesla T4），Ubuntu 18.04 + Docker 20.10.9；provisioning 实验重复 10 次取中位数，镜像托管于 Amazon ECR；作者称换 GPU 型号结果无差异
- **bloat 操作化定义**：
  - Def.3.1：容器 bloat Bc = 原容器文件集 Fc − debloat 后文件集 Fc′；Cimplifier 以**系统调用日志**判定"工作负载访问过的文件"= 必需，其余全删
  - Def.3.2：容器 bloat 度 dc = (sc−sc′)/sc；Def.3.3：包 bloat 度 dp = size(Fp∩Bc)/size(Fp)（dp=1 即整包未用，dp=0 即整包必用）
- **工具选型的实测依据**：DockerSlim 会删掉必需的动态链接 GPU 库、直接把 ML 容器搞坏；Cimplifier 原版解析不了复杂工作负载的 syscall 日志，作者改造后才可用——文件级工具在 ML 域的适配本身是贡献之一
- **语言无关性论证**：源码/二进制级工具依赖单一语言，ML 系统是 C++/Python 混合体 → 只剩文件级工具可用；这是方法边界，也是"文件级工具触不到库内 bloat"发现的伏笔
- **漏洞分析**：Grype + Trivy 双扫描器（SBOM 驱动、只测**已知** CVE；两者计数相近，报告取更高的 Grype）；自建组件核对"CVE 关联文件是否确被删除"以保证 debloat 后计数正确
- **依赖分析（Def.3.4–3.6）**：包属性图 G=(P,E)，以 dp<1 的"直接访问包"为源做 BFS；定义包深度 D、依赖集 PD(p)、可达集 PR(p)（沿用 Zimmermann et al. 2019 口径）；Conda 包因 dp 全=1 被排除出图分析
- **单工作负载定义的合法性辩护**：ML 部署惯例"一容器一功能"（训练容器不做推理、反之亦然），故按单一负载生成 debloat 版在本域成立——但见批判节第 3 条

## 核心发现（编号列出，每条带数字证据）

1. **bloat 普遍且量大（RQ1，Table 2）**：
   - 13/15 容器 dc>0.5；最大 dc=0.80（c2，PyTorch tune BERT：8.52GB→1.74GB），最小 0.36（c14，TF train MaskRCNN）
   - 体积范围 4.49–15.10GB；最大者 c3（NGC BERT）15.10GB→3.28GB（dc=0.78）
2. **与 generic 容器对照（Table 3 + Fig.5）**：
   - Cimplifier 原文测的 generic 容器 33MB–985MB、dc 0.15–0.95——**bloat 比例相近但绝对体量差一个数量级**
   - 保留文件形态差异是根因：generic 容器 debloat 后 ~20 个 2–33MB 文件即占 80% 体积（多为 OS 文件）；ML 容器要 ~40 个 **200MB–1.2GB** 文件才占 80%，且全部是 ML 包的共享库 → 文件级工具对库内部无能为力
3. **背景测量（Fig.2/3）**：
   - TF/PyTorch 年均新增 0.5M/0.4M LoC（Git-of-Theseus；存量代码大多不朽，TF 2.0 发布曾一次性删码、PyTorch 2018 并入 Caffe2 跳增）
   - ML 容器比 generic 容器大至少一个数量级（DockerHub top-100 CDF）；基础 ML 镜像五年体积翻倍（nginx/mysql 仅微增）
   - tensorflow:2.11.0-gpu 达 39 层 / 2.67GB 压缩——**分层文件系统让底层 bloat 被所有上层继承**
4. **debloat 不伤运行时（RQ2，Table 4）**：三容器全对齐——
   - c2（SQuAD tune 2 epoch）：loss 1.72/acc 84%/232min → 230min
   - c10（ResNet/ImageNet 60 epoch）：loss 2.84/acc 66%/13 天，不变
   - c13（serving）：acc 75%/1.1s，不变
5. **provisioning 提速最高 3.7×（RQ3，Fig.6）**：
   - c3 从 216s→59s；阶段分解：收益几乎全在 **pulling**（体积决定），creation time 或高或低（受脏页/带宽等无关因素影响），startup 不变
   - 即摘要 "+370%" 的来源是纯下载/存储开销；作者推论：带宽/能源浪费 + TinyML 等边缘场景不可部署
6. **bloat 来源=包，尤其 ML/GPU 包（RQ4，Table 5 + Fig.7–11）**：
   - 按管理器：APT 1,051 包（均值 dp=0.86，Q1 已达 0.96）/ PIP 538 包（均值 0.79）/ **Conda 203 包 dp 全=1.0（整体未用）**；三类包合计占容器体积 72–99%、占 bloat 体积 >50%（除 c9）
   - 按功能：ML 包占容器 53–97%、占 bloat 31–96%；**bloat 体积 top-30 包全是 ML 包、27/30 是 GPU 相关**（pytorch-conda 2,570MB、cudatoolkit 1,569MB、nvidia-dali 1,013MB、mkl 820MB、libcudnn8 762MB…）
   - dp 分布双峰：大多数包要么 0.9≤dp≤1（几乎没用）要么 0≤dp<0.2（重度使用）；dp≥0.9 的包贡献所有容器 ≥32% 的 bloat 体积
   - **libcudnn 案例**：1.55GB 的 APT 包，在 c1/c3/c4/c6/c7 中只用一个 155KB 的 shim 文件（libcudnn.so.8.*，应用层与 cuDNN 代码间的垫片）——dp>0.99
7. **CVE 消减 66–99%（RQ5，Table 6/7/8）**：
   - c6/c13 最佳（887→8 条，99%）；c4/c15 最低（2,611→897 / 2,641→900，66%）
   - **dc 与 CVE 消减不相关**（c13 dc 仅 0.53 却砍 99%）——因为 **CVE 主体是 generic 包**：c13 的 CVE 大户 linux-libc-dev 单包 462 条（才 4.9MB）、libssl1.1 18 条
   - ML 包报得极少：tensorflow 2.6 共 218 条（2 critical/59 high）；torch 1.12.1 仅 1 critical；transformers 1 条 medium。论文自己点破：ML 包 CVE 少，究竟是真安全还是**没人细审**？
8. **依赖图：APT 比 PIP 更密更毒（RQ6，Table 9 + Fig.14–16）**：
   - APT 包的 |PD|/|PR| 上限均高于 PIP（依赖图更密更复杂），且其依赖更多落在高 bloat 度、高 CVE 的包上
   - PIP 有 Cor(D,|PD|)=−0.57（越靠近直接访问层的包依赖越多），APT 无此模式——APT 生态的 bloat/漏洞沿依赖链放大

## 批判性评估（Reviewer#2 视角）

- **样本时代错位与代表性**：TF 2.4（2020）/PT 1.11–1.12（2022）+ BERT/ResNet/MaskRCNN 模型谱系，测量时点（2024-01）已是被 transformers 生态/vLLM 部分替代的旧世界；"ML systems are bloated"的生态级推断只由 15 容器 + DockerHub top-100 体积 CDF 支撑——标题的普遍性超出证据半径（threats 节只辩了多样性、未辩时效）。
- **CVE 归因是"登记面积"不是"可达攻击面"**：Grype/Trivy 按版本字符串/SBOM 数 CVE——**已装未被调用≠实际暴露**；headline 的 "99% vulnerabilities" 应严格读作"99% 已登记 CVE 条目随文件消失"。论文引用的 Brown & Pande（"Is less really more?"）正是该指标批判，却未在其上做可达性分析。且 ML 包 CVE 稀少很可能部分是**扫描器盲区**（无 CPE 映射的 C++ 闭源 GPU 库）——"ML 包更安全/更危险"任何方向的结论都立不住。
- **bloat 定义的单工作负载脆弱性**：正确性只在 3/15 容器上以端到端指标验证（c2/c10/c13）；训练后期阶段、罕见错误路径、后续换数据集复跑所需的文件可能被 syscall 日志漏掉（Cimplifier 本就因此坏过容器，靠作者打补丁续命）。功能等价检查的覆盖面（3）与结论面（15）不匹配。
- **部署收益的语境缺失**：3.7× 是同区 ECR→g4dn 的单机拉取收益；跨区/WAN/边缘（论文自己点名 TinyML 作为动机）未测；debloat 破坏层共享——多部署共享 base layer 的 registry 缓存红利未入账，集群语境净收益可能小于单容器乘法；creation time 反而可能变差（论文承认与脏页/带宽有关）。

## 与知识库关联

- **verisafe-mobicom25.md**：正交补面——VeriSafe 管 agent **行为侧**护栏（事前逻辑验证拦动作），本文管 **供应链/依赖侧**护栏（attack surface 从镜像里长出来）；两者合起来才是 agent 系统安全的完整象限：运行时验证 × 部署物最小化。
- **melting-point-mobicom24.md**：同属"测量基准"方法论家族——MELT 量端侧推理的能耗/热/吞吐底牌，本文量 ML 部署物的体积/CVE/时延底牌；共同纪律：先操作化定义再上仪表、诚实的 threats-to-validity、结论止于测量覆盖面。
- **agentic-ai-tutorial-jsac26.md（§VI 挑战·安全面）**：综述列 agent 安全面挑战时缺"部署物供应链"这一层，本文可作该节的具体证据锚点（99% CVE 来自从不执行的代码）。
- **TOPICS T6**：论文呼吁的"更聪明的容器生态——动态重建+测试、不让人拉到带已知 CVE 的镜像"正是 T6 的 NaC 纪律（变更=流水线+可回滚）映射到镜像供应链：registry 当 SoT、CVE 披露触发自动重建。
- **TOPICS T8**：bloat 主体是 GPU 栈（top-30 中 27 个 GPU 包；libcudnn 1.55GB 用 155KB）——"深度学习是体系结构的胜利"的**软件面暗价**：吞吐换延迟的硬件栈拖着 GB 级多语言共享库，端侧/嵌入式语境直接不可部署（与 MELT 的端侧约束呼应）。

## snowball 待读清单

1. Rastogi et al., *Cimplifier: Automatically Debloating Containers*（ESEC/FSE'17）——工具与方法基座，backward 必读。
2. Sculley et al., *Hidden Technical Debt in Machine Learning Systems*（NeurIPS'15）——"ML 系统只有小部分代码在做 ML"论点源头，本文 Fig.1 的思想祖先。
3. Brown & Pande, *Is Less Really More? Towards Better Metrics for Measuring Security Improvements Realized through Software Debloating*（USENIX CSET'19）——CVE 计数作为 debloat 收益指标的批判，直接支撑本笔记批判节第 2 条。
4. Kuo et al., *On the Practicality of OS Kernel Debloating*（POMACS'20）——同刊同方法族的"更底层"样本，看 bloat 测量如何下探到内核配置面。
5. forward：以 DOI 10.1145/3639032 查 S2 引用图（收割时 13 条）中 LLM 时代镜像/SBOM/供应链方向的后继测量〔V，未逐一核验〕。

## 实验扩展设计（挂 labs，E 级草案）

### 草案 A（挂 labs/T5-security-labs.md，E5 家族候选）· 现役 ML 镜像的 CVE 面积与真实文件访问集

- **假设 H1**：2026 年的官方 PyTorch/NGC 镜像中，(a) 已登记 CVE 的多数仍来自 generic OS 包而非 ML 包；(b) 单次推理任务运行期间，generic 包的大多数文件从未被 open()。
- **方法**：`docker pull` 现行官方镜像 → Trivy/Grype 扫出 CVE×包分布 → 容器内 `strace -f -e trace=%file` 跑一次标准推理负载 → 文件访问集 vs 包文件集求 per-包"触碰率"，得 dp 的文件数口径近似。
- **判据与证伪**：ML 包 CVE 占比 >50% 则 H1(a) 证伪；generic 包文件触碰率 >50% 则 H1(b) 证伪。结论止于行为观察级（CVE 计数随扫描器 DB 版本漂移，须记录版本）。
- **与原文差异**：这是"扫描+访问集"轻量复刻，不跑 Cimplifier 全流程删文件——规避损坏容器风险，也回避功能等价验证的负担。

### 草案 B（挂 labs/T8-hardware-labs.md，与 T6 交叉）· GPU 共享库的文件级 bloat 天花板

- **假设 H2**：单一 CPU 推理工作负载（`import torch` + 一次前向，无 CUDA 路径）下，GPU 链共享库（libtorch_cuda.so 等）仍整库保留/加载，即文件级 debloat 对 GPU 栈的库内 bloat 无能为力。
- **方法**：venv 分别装 CPU/GPU 两版 torch，各自 strace 文件访问集 + `ldd` 加载表对比；量出"被保留但从未 mmap 的 .so"体积占比——复刻论文发现 2/6（文件级工具触不到库内部）的最小验证。
- **判据与证伪**：若 GPU 版环境下 GPU 库被进程 mmap/dlopen（如初始化即全家桶加载），则"整库=纯 bloat"过强、H2 弱化为"部分 bloat"；若 CPU 负载完全未触碰且该类库体积占比 >50%，直接坐实天花板论断。
- **边界**：本机 NVIDIA GPU 可用性决定走 GPU 分支还是纯 CPU 对照（全局规则 12：小规模仪器验证级，不构成生态结论）。
