---
unit: unit-art
title: ART ONBOARDING（@691f253）
type: audit
source: ../trusted-ai_adversarial-robustness-toolbox/onboarding/ONBOARDING.md
level: 工程
topics: [对抗鲁棒性, 逃逸攻击, 投毒攻击, 成员推理, 认证防御, AdversarialTrainer, BPDA 梯度近似, 能力撮合架构, 红队蓝队]
related: [card-04-safety-compliance, doc-00-overview]
---
# Trusted-AI/adversarial-robustness-toolbox：攻防「能力撮合」工具箱的图谱单元
ART v1.20.1（HEAD 691f253，LF AI & Data 托管）的 understand 图谱 ONBOARDING（八节）。要做对抗攻防、模型安全评测或认证鲁棒性时先读这里；「攻击-估计器能力撮合」契约与六条读代码实证的上游 bug 都在本单元。

## 根本价值
解决「四类对抗威胁的攻防评估一个库全覆盖」：Evasion／Poisoning／Extraction／Inference，红队蓝队两用（L7）。独特之处：把「攻击声明需求、估计器 Mixin 自证、运行时撮合」的插件式契约拆到源码行（L19-28）；跨框架漂移与「梯度是估计值」语义有实证提醒（L84-86）。

## 关键结论
- 定位：Linux Foundation AI & Data 托管的 ML 安全 Python 库，支持 TensorFlow/Keras/PyTorch/scikit-learn/XGBoost 等框架与分类、检测、语音、生成、认证等任务（L7）。
- 版本与入口：`art/__init__.py` 一行聚合六大子包（attacks、defences、estimators、evaluations、metrics、preprocessing），`__version__ = "1.20.1"` 是全仓版本单一来源（L11）；install_requires 只有六项，各框架走 14 个 extras 桶按需安装（L14）。
- 核心抽象只有两个：Attack 与 Estimator，以「能力声明」解耦（L19）；估计器侧 BaseEstimator 定五项参数白名单，LossGradients/NeuralNetwork/DecisionTree 三个 Mixin 按能力扩展，分类再叠四个组合类——「类型即能力集」（L21）；攻击侧构造时校验估计器资格（抛 EstimatorError），`_estimator_requirements` 声明需求、is_estimator_valid 按 MRO 检查，九族攻击骨架核心方法全 raise NotImplementedError（L22）。
- 一句话架构：攻击声明「我要什么能力的模型」，估计器用 Mixin 组合自证能力，ART 做运行时撮合——170+ 攻击类 × 70+ 估计器类无需互相认识即可组合（L28）。
- BPDA 语义：梯度回传 `_apply_preprocessing_gradient` 逆序遍历预处理器调 estimate_gradient——防御与梯度近似（BPDA）挂在这条链上（L25）；`estimate_gradient` 默认恒等返回，torch 版走三分支——梯度是估计值，攻击方读代码别当解析梯度用（L84）。
- 跨框架漂移：同一攻击多框架各写各的——PGD 三实现由门面按 `all_framework_preprocessing` 分派，adversarial_patch 三实现的随机贴图算法各不相同；读跨框架结论务必确认实现文件（L86）。
- 上游 bug（读代码实证、未运行验证）：ClassLabels 多分类分支整列索引、批量下输出不是 one-hot；NeuralCleanse keras 版 loss_gradient/class_gradient 自调用无限递归；KerasRegressor 只支持图模式、PyTorchRegressor 的 fit_generator 对回归标签做 argmax；get_models 硬编码 44 个 vit_* 模型名（L88）。
- 副本漂移：三份搬入文件带双 MIT 头——识别上游代码的直接线索；对抗训练示例的 ResNet 定义互不一致，复现前先 diff（L90）。
- 覆盖边界：tests/ 251 文件未入图谱、本文锚不含 tests/（L78、L99）；README 无可执行命令（L66）。

## 去哪查
- L1-3 文首：HEAD／图谱 2500 节点 4130 边／锚口径
- L5-16 §1 这是什么项目：四类威胁定位＋工程事实速览
- L17-29 §2 五分钟架构：两抽象契约＋数据面＋前后处理＋一句话撮合
- L30-45 §3 目录地图：16 层归并六组（攻击/估计器/防御/预处理评测/示例）
- L46-63 §4 核心子系统深读：八块（攻击契约/mixin/分类器/逃逸/投毒推理/防御/认证/评测）
- L64-73 §5 新人第一周路线：5 天路线，Day1 契约、Day5 认证与评测
- L74-79 §6 构建与测试：打包、Docker 版本代差、run_tests.sh
- L80-93 §7 设计哲学与坑：撮合代价、BPDA 近似、框架漂移、上游 bug、副本漂移
- L94-99 §8 深入索引：12 篇 explain 主题＋图谱位置＋未入图清单
- 篇目与图谱位置：`explain/` 12 篇（工程配置／攻击基类契约／逃逸两类／投毒推理／分类器三框架／认证／回归检测语音生成／预处理器防御／预处理库／后处理训练器／评测示例 MLOps）；图谱在本地克隆 `.understand-anything/knowledge-graph.json`（validator 0 issues，L97）

## 何时来查
- 问「对模型做对抗评测／红队攻击用什么工具、攻防怎么组合」→ 本 digest → L19-28 契约撮合＋L68-72 一周路线
- 问「某攻击在某框架的行为、防御的梯度语义」→ L84-86（BPDA 近似＋跨框架漂移）
- 问「上游已知 bug、搬入代码怎么识别」→ L88-90
- 问「对抗鲁棒性在安全合规族的位置」→ 本 digest → card-04-safety-compliance

## 局限与勘误
- 自述锚按 HEAD 现读 `nl -ba` 口径（L3）；tests/（251 py）、notebooks/（94）、docs/（65）等未入图、本文锚不覆盖这些目录（L99）；repo-docs 快照只作背景（L98）。
- §7 上游 bug 清单自述「读代码实证，未运行验证」（L88）。
- 单元 README 验收：755 个「文件:行」锚全界内 0 坏；同名文件极多、约 30 处短路径锚已补全目录；DOCS 文字修正多处（explain-04 更正 22 处最重）；merge 前 E3 pending 清零是硬步骤（见单元 README）。
- 单元 README 覆盖缺口：同名多定义只建首个节点；小函数不建节点；85 个 `__init__.py` 节点名改目录名；复核覆盖有上限——ART-B/E 等批次只抽样验收（见单元 README）。
