---
unit: unit-vec2vec
title: vec2vec ONBOARDING（rjha18/vec2vec @5efb3c0）
type: audit
source: ../rjha18_vec2vec/onboarding/ONBOARDING.md
level: 工程
topics: [嵌入空间翻译, GAN 对抗训练, vec2vec, 无监督跨模型对齐, TransformTranslator, MuonW 优化器, fMRI 被试间翻译, OT 基线, 科研代码工程化]
related: [card-02-mapping-family, unit-git-re-basin, unit-sn-net]
---
# vec2vec：GAN 做嵌入模型间潜空间翻译的官方代码图谱
《Harnessing the Universal Geometry of Embeddings》官方仓的 understand 图谱单元。要评估「嵌入翻译／跨模型空间对齐」的工程可行性、或复用 GAN 翻译框架时先读这里；坑清单密度高，是典型科研代码的避雷图。

## 根本价值
解决「无监督模型嵌入如何获得有监督嵌入的检索效用」：训练 GAN 在无配对样本约束下跨潜空间翻译。与其他对齐单元相比的独特之处是 N 向枢纽架构（O(N) 复杂度）与四判别器设计，且把「哪些代码路径真的能跑」逐条钉死——8 种翻译器 style 只有 3 种可装配这类事实只有这里查得到。

## 关键结论
- 定位：论文《Harnessing the Universal Geometry of Embeddings》（Jha, Zhang, Shmatikov, Morris 2025）官方代码，训练 GAN 在不同嵌入模型的潜空间间做翻译并保持语义关系（L7）；典型场景是无监督模型（如 GTE）嵌入翻译成有监督模型（如 GTR）嵌入（L7）；arXiv 2505.12540 抄自 README、未独立核实（L7）。
- 数据流一条线：语料加载→双编码器→N 向翻译器→四判别器→多路损失→评测（L16）；sup 批与 unsup 批是不相交文本切片且有断言、同一文本从不同时过两个编码器——「无监督」体现在这里（L34）；实际损失＝重构+反向重构+VSP+cc 系列+四路 GAN 生成损失（L34）。
- N 向枢纽架构：所有空间经 in_adapter 汇入共享潜空间、共享 transform、再由 out_adapter 投回（L83）；加一个编码器只加一对适配器、复杂度 O(N²)→O(N)（L83）；「通用几何论点的架构化身」是源件标注的推断（L83）。
- 翻译器 8 种 style 只有 identity/linear/res_mlp 三种能装配，其余 5 种构造即 AttributeError（L53）；随仓 6 份配置恰好只用这 3 种（L89）。
- GAN 引擎三族：Vanilla／LeastSquares／Relativistic（L55）；所有随仓配置都用 gan_style = "least_squares"（L55）；RelativisticGAN 必炸——判别器步返回三元组而 step() 按四元组解包（L95）。
- 死代码群：latent/similarity 判别器的 RMSprop 被同变量名 Adam 覆盖（L57）；对比损失 contrastive_loss_fn 零消费者（L34、L97）。
- environment.yml 三重失真：作者机器 prefix＋CPU 版 torch＋真依赖（wandb/POT/accelerate/diffusers/sentence-transformers/beir/vec2text 等）全部 0 命中，直接 conda env create 大概率失败（L75）；无 tests、无 setup.py/pyproject（L9、L76）。
- configs/fmri_trial.toml 不是合法 TOML（已实测）：tomllib 报 TOMLDecodeError，train.py fmri_trial 起不来，fmri_avg 正常（L78、L91）。
- eval 是直推式切片：eval 的 unsupset 与训练 unsup 切片重叠、评测文本训练期见过（单编码器侧）；无配对故不构成监督泄漏，但报告数字时须知不是全新文本（L102）。
- OT 基线 ot_baseline.py 完全绕开训练，用 POT 求熵正则 Gromov-Wasserstein 加 emd/sinkhorn 做免训练对照（L61）；Procrustes/OT 被降级为对照组（L84）。

## 去哪查
- L1-3 文首：图谱基座（181 节点/403 边/14 层/14 步 tour，锚均以 nl -ba 核实）
- L5-13 §1 这是什么项目：定位／成熟度／入口命令
- L14-35 §2 五分钟架构：数据流 mermaid＋「无监督」的实现机制
- L36-50 §3 目录地图：14 层归并 8 组代表锚
- L51-64 §4 核心子系统深读：8 style／GAN 引擎／主循环／数据编码器／评测／fMRI
- L65-72 §5 新人第一周路线：tour 14 步排 5 天
- L73-79 §6 构建与测试：environment.yml 失真＋自建清单＋无 tests
- L80-104 §7 设计哲学与坑：4 条设计取舍＋15 条坑清单（最重要）
- L105-114 §8 深入索引：explain 与图谱入口
- explain/ 6 篇（翻译器家族／GAN 引擎／主循环／数据编码器／评测与 OT／fMRI 与外围）；图谱＝本地克隆 `.understand-anything/knowledge-graph.json`；另有 `../deepwiki/` 上游快照

## 何时来查
- 问「嵌入模型间翻译怎么实现、vec2vec 能不能复用」→ 先读本 digest，再读 L14-35＋L51-64，坑先看 L89（style 装配）
- 问「GAN 做无监督对齐的损失怎么配」→ L34＋L83-86（VSP 动机与无监督性）
- 问「跑通环境要准备什么」→ L73-79＋L100

## 局限与勘误
- 见单元 README：804 个行号锚全部界内（anchor_verify.py），主会话另抽 11 条源码级结论回源码整行核对全中。
- 源件自标可信度：arXiv ID 未独立核实（L7）；设计取舍中「推断」标注者为源件从代码与 README 推断、论文未在代码内自证（L82-83）。
- 源件标注「已实测」的项：fmri_trial.toml 非 TOML（L91）；其余坑为源件本轮新发现（L88）。
