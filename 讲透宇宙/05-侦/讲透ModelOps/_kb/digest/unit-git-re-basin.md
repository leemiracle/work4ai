---
unit: unit-git-re-basin
title: git-re-basin ONBOARDING（@ef40098）
type: audit
source: ../samuela_git-re-basin/onboarding/ONBOARDING.md
level: 工程
topics: [模型合并, 置换对称性, Git Re-Basin, weight matching, 线性模式连通, PermutationSpec, straight-through estimator, JAX Flax, MergeMany]
related: [card-02-mapping-family, unit-vec2vec, unit-sn-net, unit-mergekit]
---
# git-re-basin：按置换对称性对齐独立训练模型的官方实验仓图谱
《Git Re-Basin: Merging Models modulo Permutation Symmetries》官方代码的 understand 图谱单元。要理解或复现「模型合并前先做置换对齐」、评估线性模式连通实验时先读这里；11 条坑清单把「哪些实验脚本现在跑不起来」逐条钉死。

## 根本价值
解决「独立训练的两个模型能否无损线性插值」：利用神经网络置换对称性把一方单元对齐到另一方、落入同一损失盆地。独特之处是算法心脏 weight_matching 只有 249 行且被逐行拆解（PermutationSpec→LAP 迭代→apply），且给出 MNIST/CIFAR-10/100/ImageNet 四条实验线的完整可循路线——这是「模型合并」谱系里可读性最好的原始参照。

## 关键结论
- 定位：论文官方实验代码，把独立训练的两个模型按置换对称性对齐到同一损失盆地、从而可无损线性插值（L7）；论文 arXiv 2209.04836，链接只在 README.md:5 出现、ID 以此为准（L7）。
- 论文主张：损失景观计入隐单元全部置换对称性后近似只有一个盆地；三个对齐算法＝weight matching／activation matching／straight-through estimator（L9）；实验上首次演示 CIFAR-10/100 独立训练 ResNet 间的零屏障线性模式连通（L9）。
- 成熟度：科研实验仓——src/ 下 56 个平铺 Python 脚本、无包结构、无 setup.py/pyproject/requirements、无 tests 目录（L11）；部分脚本因悬空导入或被注释的入口当前不可直接运行（L11）。
- 算法心脏 weight_matching 主循环：每轮按随机顺序取一个置换、在其余轴置换已固定的前提下堆代价矩阵 A += w_a @ w_b.T、用 scipy linear_sum_assignment 最大化、直到一轮内无改进（L48）；PermutationSpec 内置 mlp/vgg16/resnet20/resnet50 四种规格（L48）。
- 复用范式 make_stuff：每个训练脚本定义模型并打包 batch_eval/step/dataset_loss_and_accuracy 成字典，下游实验脚本裸 import 即复用整条评估流水线（L50）；模型经 wandb Artifact 拉回（L50）。
- STE 可微置换：把置换松弛为双随机矩阵、用 Sinkhorn-Knopp 投影＋straight-through 估计器端到端学习（L54）；MergeMany 把两模型对齐推广到 32 个模型求置换重心 barycenter（L56）。
- 坑（全部源码实证）：plot_all_the_things.sh 调用的 cifar10_mlp_plot.py 不存在、图表生产线第一条即 FileNotFoundError（L80）；resnet.py:12 from common import 指向不存在的文件、该文件及下游 ImageNet 脚本当前不可直接运行（L81）；四处悬空 from mnist_mlp_run import、import 即 ImportError（L82）；activation matching 作者自注「everything here is broken!!!!」、引用需谨慎（L83）。
- 设计取舍（标「推断」者为源件从代码形态推断）：整体最优是 NP 难的 QAP，逐置换解 LAP 是贪心坐标上升、每步有 scipy 现成精确解，随机化迭代顺序提供去局部最优手段（L95）；「一个脚本＝一张论文图」的组织方式代价是机制代码被复制而非抽象复用（L96）。
- 环境由 shell.nix 固定（nixpkgs pin 到 556ce9a40abd），仓内没有 setup 文件、安装即 nix-shell（L72）；没有测试目录，只有 9 个散落源文件的 test_* 自测函数（L73）。
- 新人路线全部无需 GPU/wandb/数据集（L62）；源件明确「不要尝试运行任何训练脚本」——它们依赖 wandb 登录、tfds 数据集与 GPU（L68）。

## 去哪查
- L1-3 文首：图谱基座（291 节点/520 边/13 层/16 步 tour，锚均回源码核实）
- L5-12 §1 这是什么项目：定位／论文主张／成熟度
- L13-30 §2 五分钟架构：数据流 mermaid（训练→匹配→插值→出图）
- L31-45 §3 目录地图：13 层归并 10 组、四条实验线文件清单
- L46-61 §4 核心子系统深读：算法库／make_stuff／两基线／STE／MergeMany／绘图线／机制分析
- L62-69 §5 新人第一周路线：tour 16 步排 5 天、全程无需 GPU
- L70-75 §6 构建与测试：shell.nix／散落自测函数／运行方式
- L76-98 §7 设计哲学与坑：11 条坑清单＋4 条设计取舍（最重要）
- L99-108 §8 深入索引：explain 六篇与图谱入口
- explain/ 6 篇（核心库／MNIST 训练与匹配／MNIST 基线与 STE／CIFAR-10 线／CIFAR-100 与 ImageNet／绘图·机制·环境）；图谱＝本地克隆 `.understand-anything/knowledge-graph.json`；另有 `repo-docs/` 上游快照

## 何时来查
- 问「模型合并前怎么做置换对齐、weight matching 算法细节」→ 先读本 digest，再读 L48（主循环）＋L94（PermutationSpec 设计动机）
- 问「线性模式连通实验怎么复现」→ L28（lerp 25 点插值）＋L66（Day3 主实验链）
- 问「这个仓哪些脚本跑不起来」→ L80-90（坑清单 1-11）
- 问「多模型合并（不只两个）」→ L56（MergeMany barycenter）

## 局限与勘误
- 见单元 README：624 个行号锚全部界内（anchor_verify.py：ONBOARDING 112＋explain 512），主会话另抽 24 条源码级结论回源码整行核对全中；文档纠正任务书 3 处（行号偏移与 repo-docs 位置）。
- 该仓 DeepWiki 未收录、走 repo-docs 兜底（见单元 README）。
- 源件自标可信度：设计取舍节「推断」标注者为从代码形态推断（L92-96）；坑清单标注「全部源码实证」（L78）。
