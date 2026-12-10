# Trusted-AI/adversarial-robustness-toolbox（ART）知识单元（2026-12-07，commit 691f253，1.20.1）

ART：IBM／Trusted-AI／LF AI 的机器学习安全 Python 库——逃逸／投毒／推理（隐私）／抽取四族攻击＋估计器（分类／回归／检测／跟踪／语音／生成／认证／毒缓解）＋防御（预处理器／后处理／转换器／检测器／训练器）＋预处理库与 EoT＋评测与指标＋示例与 MLOps。本地克隆 `/usr-data/data2/aiplus/model-ops/repos/Trusted-AI/adversarial-robustness-toolbox`（`catalog.tsv` 的 C 族「adv」代表仓，D 阶段 M 档第 4 仓）。

| 层 | 状态 | 位置 |
|---|---|---|
| 上游文档快照 | ✅ REPO_DOCS（CONTRIBUTING／docs／examples 等，B 阶段收割；DeepWiki 未收录该仓） | `repo-docs/` |
| understand 图谱 | ✅ 2500 节点 / 4130 边 / 16 层 / 16 步 tour（2026-12-02 11:34 finalize），validator 0 issues 0 warnings，fingerprints 411 文件 @691f253e | 本地克隆 `.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `meta.json` / `NOTES-DIGEST.md`；intermediate 已清，只留 `scan-result.json`，全量归档包见文末） |
| ONBOARDING | ✅ 8 节（不计空格 18,133 字符，138 锚） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇（7,120–12,811 不计空格字符，各 6 节；合计 617 锚） | `explain/explain-NN-*.md`：01 根目录工程配置与包入口 · 02 攻击基类与估计器契约 · 03 逃逸梯度与优化类 · 04 逃逸补丁纹理物理类 · 05 投毒攻击与推理攻击 · 06 分类器实现三框架与树模型 · 07 认证估计器 · 08 回归检测跟踪语音生成与毒缓解估计器 · 09 预处理器防御 · 10 预处理库与 EoT · 11 后处理转换器毒检测与对抗训练器 · 12 评测指标示例与 MLOps |

扫描范围 411 文件（`/tests/` `/notebooks/` `/docs/` `/.github/` `/utils/resources/models/` `/utils/data/*` 被 `.understandignore` 裁掉）。节点构成：function 1677 / class 412 / file 390 / document 10 / config 9 / service 2——411 个扫描文件全部有节点且各在且只在一层。边构成：contains 2091 / imports 1320 / inherits 353 / calls 324 / depends_on 24 / documents 17 / configures 1；悬空边 0；imports 真值 1320 条全真（`imports_truth` 的「根包在仓根」假阳已用 `imports_truth_rootfix.py` 校正口径）；merge 回收的 37 条 importMap 推断边逐条回源后留 23、剔 14（全是「`import numpy` 配到同目录 `numpy.py`」的同词干误配）。16 层：根目录工程配置 19 / 包入口与公共设施 8 / 攻击基类与抽取攻击 6 / 逃逸攻击·梯度与优化类 38 / 逃逸攻击·补丁／纹理／物理与语义类 36 / 投毒攻击 25 / 推理攻击 18 / 估计器基类与分类器 27 / 认证估计器 34 / 回归／检测／语音等估计器与毒缓解 34 / 预处理器防御 29 / 后处理与转换器防御 15 / 毒检测与对抗训练器防御 34 / 预处理 44 / 评测与指标 13 / 示例、MLOps 与资源工具 31；tour 16 步覆盖 77 个不同节点；PageRank 前五 `art/utils.py`（0.077）、`art/estimators/estimator.py`（0.057）、`art/config.py`（0.053）、`art/defences/preprocessor/preprocessor.py`（0.051）、`art/estimators/classification/classifier.py`（0.035）；`community_layers` 8 个自然社区按目录聚得干净。**图谱覆盖缺口（如实入册）**：①同一全路径同名的多个定义只建首个节点（`tests/utils.py` 条件定义的 `Model`、`BrendelBethgeAttack.__init__.logits_difference`——后者已按「只建首个＋摘要写另一个」处理）；②`csrc/pythonInterface.cpp` 类的 C++ 外围在 ART 不涉及（纯 Python 仓）；③不足建点门槛的小函数不建节点（`conftest.py:get_default_framework` 9 行，E3 回补的例外）；④85 个 `__init__.py` 节点 name 已改成目录名；⑤**复核覆盖有上限**：63 个批件里批 1 四片、批 10／11 六片与 ART-A／ART-D 的十一批是主会话逐节点回源，ART-B／E 与余批（b3／b6 part-5／b14／b17／b8／b5／b13／b12）只做抽样验收——这些批的节点摘要未经逐节点回源。

验收（2026-11-29 → 12-07 主会话独立复核，全程未执行仓内任何代码）：
- **`文件:行` 锚 755 个**（ONBOARDING 138 ＋ explain 617）`anchor_verify.py` 全界内 0 坏；该工具是宽判（同名文件任一界内即好），目录前缀由主会话逐锚回源核对——**同名文件极多**（`pytorch.py` ×25、`utils.py` ×6、`__init__.py` ×85），约 30 处短路径锚已补全目录。
- **批阶段**：23 批 63 件；批产物在 11-29 质量闸（`summary_gate.py`＋锚点表＋步骤 1b 逐行过目）之前落盘的摘要大面积凭印象写（ART b1 part-2 抽 40 节点 19 条错）→ 六片逐节点复核（`_RV-batch-*.md`）＋ ART-A 六批与 ART-D 十一片逐节点验收（更正 50＋105＋42＋15 条摘要、补 calls 9＋documents 17 边）＋ 余批抽样；E3 回补 3 节点＋7 边（`PoisoningAttackWhiteBox`／`ExtractionAttack`／`get_default_framework`）后 `verify --final` FAIL 0 再 merge；merge 前 `verify --final` 的「E3 pending」清零是硬步骤（严禁让 merge 静默 drop）。
- **DOCS 文字修正**：ONBOARDING＋explain-01～03 更正 3＋2＋1 处（`is_estimator_valid` 顶层「且」语义、Makefile 六目标、根目录文档节点无边）；explain-04 更正 22 处（事实错 10 类，最重＝Overload 写成「视频拖尾」实为延迟攻击、「层 5 依赖预处理 EoT 包」不成立、ImperceptibleASR「硬约束」实为软惩罚、GRAPHITE 黑盒「CMA-ES」实为零阶优化、估计器契约写错）；explain-05～12 更正 24 处（见下表）。改前快照 `/usr-data/data2/aiplus/model-ops/_raw/accept-scripts-20261130/art-docs-snap-1207/`，更正脚本 `art_docs_e04_fix.py`／`art_docs_e0512_anchor_fix.py`＋内联。
- 字节：ONBOARDING 26KB；explain 10.6–14.3KB。

| explain | 更正 | 最重的 |
|---|---|---|
| 05 | 0 | 80 锚与句段主张全对 |
| 06 | 2 | `KerasClassifier` 锚指到 `__init__` 行；PageRank「三个在本层」实为两个 |
| 07 | 5 | 消融 certify 判据实为计票余量；**SmoothAdv warmup 是空操作**（见勘误①） |
| 08 | 3 | `PyTorchYoloLossWrapper`「27 行」实 70；STRIP 直觉句自问自答；GOTURN 双 MIT |
| 09 | 0 | — |
| 10 | 6 | EoT 默认闸门锚指到 docstring 行；`__init__.py`「12」实 16；删两句无据的上游历史 |
| 11 | 4 | `AdversarialTrainerMadryPGD` 挂错文件；「防御都链 1905.13409」不成立 |
| 12 | 4 | `examples/`「23 文件」实 22；GREAT score 返回两个标量、注解不符 |

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径，静态核实未运行）
- **SmoothAdv 的 warmup 没有生效**：`art/estimators/certification/randomized_smoothing/smooth_adv/pytorch.py:206` 写的是 `self.attack.norm = min(self.epsilon, (epoch + 1) * self.epsilon / self.warmup)`；但 `ProjectedGradientDescent` 是门面，`__init__` 把 `norm`／`eps` 各复制一份传给内层实现（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:125-185`），`generate` 直接转调内层（`:203`），门面上没有 `norm`／`eps` 的 property——内层攻击不受影响，训练从第一个 epoch 起就是全强度 PGD。
- **`KerasNeuralCleanse.loss_gradient`／`class_gradient` 自调用无限递归**：`art/estimators/poison_mitigation/neural_cleanse/keras.py:405`／`:417` 的实现是 `return self.loss_gradient(...)`／`self.class_gradient(...)`（`:415`／`:437`）——对它跑任何梯度攻击直接栈溢出。
- **`PyTorchRegressor.fit_generator` 对回归标签做 argmax**：`art/estimators/regression/pytorch.py:422-424` 把连续目标压成类别索引，只在「标签是每类一个评分数」的评测型回归里合理；`KerasRegressor` 在 eager 下构造即 raise（`regression/keras.py:134-135`），只支持图模式。
- **`ClassLabels` 多分类分支整列索引**：`art/defences/postprocessor/class_labels.py:57` `class_labels[:, index_labels] = 1`——numpy 该写法把每个样本的 argmax 索引集合广播到所有行，输出不是 one-hot（疑为上游 bug；二分类分支 `:59` 不受影响）。
- **`BlackBoxRegressor.compute_loss` 实参顺序传反**：自定义 `loss_fn` 收到的是（预测值，真值）；三处默认损失不取均值（ART-D 验收记录）。
- **SVM 多分类 `loss_gradient` 读错系数矩阵的行、poly 核导数少乘一个 γ**（`art/estimators/classification/scikitlearn.py`，ART-D 验收记录）。
- **认证消融是计票余量判据**：`art/estimators/certification/derandomized_smoothing/ablators/tensorflow.py:96` 最高票与次高票的计数差 `> 2 × (补丁尺寸 + 消融块尺寸 − 1)` 即认证，差值恰等时按类序号小者胜出（`:98-101`）。
- **`get_models` 硬编码 44 个 `vit_*` 模型名**：`art/estimators/certification/derandomized_smoothing/pytorch.py:318-413`；自定义 ViT 走 `create_vision_transformer`（`:416`）。
- **`HiddenTriggerBackdoor` 的 TypeError 文案说支持 TensorFlowV2**（`art/attacks/poisoning/hidden_trigger_backdoor/hidden_trigger_backdoor.py:180`），目录里只有 PyTorch／Keras 两个实现。
- **SNAL 模块 docstring 的 Paper link 写错**：`art/attacks/evasion/steal_now_attack_later/steal_now_attack_later.py:22` 指到 `2304.05370`（那是 Overload 的 arXiv 号，同三位作者），类 docstring `:295` 的 2404.15881 才对；**Overload 本身是延迟攻击**（`overload.py:171-205`，类 docstring 只有一句「The overload attack」），不是视频拖尾类。
- **GRAPHITE 黑盒是零阶优化**：`art/attacks/evasion/graphite/graphite_blackbox.py:795-816` 随机方向有限差分估计梯度再走一步，不是 CMA-ES。
- **`BullseyePolytopeAttackPyTorch.__init__` 的 docstring 是从 FeatureCollision 抄的**（`art/attacks/poisoning/bullseye_polytope_attack.py:93`「Initialize a Feature Collision Clean-Label poisoning attack」）。
- **TF 后端动量 PGD 被 `#2439` 的 `NotImplementedError` 禁用**；`norm=1` 并列最大值两后端处理不同（ART-D part-4／part-6 验收记录）。
- **GREAT score 的类型注解与实现不符**：`art/evaluations/great_score/great_score.py:34` 写 `tuple[list[float], float]`，`:58` 实际返回 `(average_great_score, accuracy)` 两个标量。
- **搬入代码的版权头**：双 MIT 头三处（`auto_conjugate_gradient.py`／`graphite_blackbox.py`／`randomized_smoothing/smooth_mix/pytorch.py`）、GOTURN（ART 2021＋Nrupatunga 2019 `:21`）。
- **防御文档里的「已知绕过」**：`ActivationDefence`／`SpectralSignatureDefense` 链 arXiv 1905.13409（Bypassing Backdoor Detection），13 个预处理防御链 1803.09868（Bypassing Feature Squeezing）。

## 任务书与事实素材
- 批分析 `TASKBOOK-D-ART.md`、质量闸附录 `TASKBOOK-D-GATE-ADDENDUM.md`、E3 回补 `TASKBOOK-D-ART-E3-BACKFILL.md`、LT `TASKBOOK-D-ART-LT.md`、DOCS `TASKBOOK-D-ART-DOCS.md`；merge 链全账 `NOTES-D-art-merge-20261202.md`、b1 part-2 语义审计 `NOTES-D-art-b1p2-audit.md`；验收账 `_ART-A_MAIN-ACCEPT.md`（在 `intermediate/`，随归档包）、`_ART-E_MAIN-ACCEPT.md`、`_ART-REST_MAIN-ACCEPT.md`、`_ART-DOCS_MAIN-ACCEPT.md`（均在 `/usr-data/data2/aiplus/model-ops/`）。
- intermediate 全量归档 `/usr-data/data2/aiplus/model-ops/_raw/accept-scripts-20261130/art-understand-intermediate-20261207.tar.gz`（3,059,705 B，md5 `1877c89283b5`，398 个条目，含 63 个批 JSON、`_RV_*` 复核笔记、`_anchors/`、`layers.json`／`tour.json`／`assembled-graph.json`／`phase4-input.json`）；批文件 merge 前快照 `art-batch-files-pre-merge-1202.tar.gz`；终图 calls 假边更正与「同名定义」复核的规格／快照 `_raw/finalized-audit-20261129/`。

## 勘误（2026-12-10）

- 图谱节点摘要里 **9 处文件级行数多计 1**（批分析工人的计数口径问题，同 LlamaFactory 单元）——`conftest.py` 936→935、`art/evaluations/evaluation.py` 37→36、deep_z／interval 四件各 −1 等，已按 `nl -ba` 末行口径就地改正；节点／边数不变（2500／4130），validator 仍 0/0。
- explain-03 新人提示里 `fast_gradient.py`「约 700 行」更正为 622 行。
- 图谱节点摘要里另有 **2 处文件级行数写错**（同日晚，量具 `model-ops/tools/linecount_check.py` 落盘后回溯普查抓出）：`examples/adversarial_training_FBF.py`「约 186 行」实为 233、`examples/adversarial_training_oaat.py`「约 280 行」实为 301（原数的来历未查明：两份文件的非空行数分别是 184 与 251）；已就地改正，节点／边数不变（2500／4130），validator 仍 0 issues 0 warnings。
