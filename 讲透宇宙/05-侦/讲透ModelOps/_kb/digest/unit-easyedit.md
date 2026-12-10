---
unit: unit-easyedit
title: EasyEdit ONBOARDING（zjunlp/EasyEdit @4c10987）
type: audit
source: ../zjunlp_easyedit/onboarding/ONBOARDING.md
level: 工程
topics: [知识编辑, EasyEdit, ROME, MEMIT, steer 行为引导, 注册表分派, 多模态编辑, vendored 依赖, locate-then-edit]
related: [card-01a-peft-align-edit-unlearn, doc-00-overview]
---
# EasyEdit：知识编辑双包框架的图谱单元
zjunlp/EasyEdit @4c10987 的 understand 图谱 ONBOARDING（图谱 2653 节点/4682 边/16 层/16 步导览，L3）。要改模型里的某条知识或行为、选编辑方法、排查装不上或编辑后怪行为时先读这里。

## 根本价值
把「修改一个大模型里的某条知识（或某种行为）而不重训全模型」做成统一 Python API（L7）。独特之处：27 条算法注册表＋五步编辑主链＋steer 2.0 独立线都拆到源码行（L22-23、L28），且钉死了「不可安装／无 CLI」的工程形态与一批源码实证坑（L14、L79）。

## 关键结论
- 定位：浙大 ZJUNLP 的 LLM／LMM 知识编辑框架（L7）；方法分三类——Memory-based（SERAC/IKE/GRACE/MELO/WISE）、Meta-learning（MEND/InstructEdit/MALMEN）、Locate-then-edit（KN/ROME/MEMIT/PMET/DINM/R-ROME/EMMET）（L7）。
- 双包平行：`easyeditor/`（1.0，34 个算法目录）与 `steer/`（行为引导 2.0）零 import 依赖，2.0 按 `requirements_2.txt` 另建 conda 环境（L11-12）；两要点钉死——没有 CLI 入口（全部用法是 Python API＋examples 脚本）、没有 `setup.py`/`pyproject.toml`，靠仓根 cwd 运行解析、不能 pip 安装（L14）。
- 文本编辑主链五步：数据集产 batch → 读超参 `XHyperParams.from_hparams` → `BaseEditor` 分派（`ALG_DICT[hparams.alg_name]`）→ 算法改权重或挂适配器 → 评测 `compute_edit_quality` 四段（rewrite+rephrase+locality+portability）（L18-24）。
- 注册表体系：`ALG_DICT` 27 条＋多模态 `ALG_MULTIMODAL_DICT` 7 条＋人格线 `PER_ALG_DICT`＋四张数据集注册表＋`ALG_TRAIN_DICT` 4 条（L23）；yaml 的 `alg_name` 经 `normalize_alg_name` 后查 `ALG_DICT`（L59）。
- 编辑器真相：`BaseEditor` 之外五个专用编辑器（Multimodal/Per/Concept/Safety/Steer）都不继承它（L49）；定位编辑共享「compute_ks 取键表示→compute_z 解目标隐状态→写回 MLP」范式，解码期与 API 型不改本地权重（L51）；`nethook` 的 Trace/TraceDict 是全部定位编辑注入 delta 的共同基础（L47）。
- steer 线（2.0）：生成向量→施用→生成→复位四步（L28）；应用侧未注册方法 `return NotImplementedError(...)`——返回异常对象不抛，对照生成侧的 raise（L57）。
- 不可安装＋Docker 断：Dockerfile `COPY environment.yml` 后 `conda env create`，而 environment.yml 仓内不存在、构建在此失败（L71）；三份 requirements 分线——1.0（torch==2.9.1/transformers==5.5.4/peft==0.18.0）、2.0 全量锁死 313 行、colab 旧版（L72）。
- 高频坑（源码实证）：五处 `weights_copy = editor.reset_layer` 少调用括号——取到绑定方法、reset 逻辑不执行；`assert(…) or print` 惯用法先打印随后仍抛断言错误（L79）；examples 与 README 里八处坏命令（文件名／大小写／类名错）跑前先改（L67）。
- 测试现状：没有成建制测试目录；冒烟靠仓根 `edit.py`（93 个 `def test_` 函数、64 处 `pdb.set_trace`，`main()` 唯一活调用是 `test_deepedit_api()`）（L73）。

## 去哪查
- L1-3 文首：HEAD 钉版／图谱规模／锚口径
- L5-15 §1 这是什么项目：三类方法＋双包结构＋两要点
- L16-29 §2 五分钟架构：编辑五步＋恢复四分支＋steer 四步
- L30-44 §3 目录地图：16 层归并六组
- L45-60 §4 核心子系统深读：门面注册表／编辑器／算法族三分／训练器／数据集／steer／超参
- L61-68 §5 新人第一周路线：16 步排 5 天＋动手项与坏命令清单
- L69-74 §6 构建与测试：不可安装／三份 requirements／测试现状
- L75-82 §7 设计哲学与坑：四哲学＋高频坑＋图谱口径
- L83-87 §8 深入索引
- explain 12 篇覆盖「仓根→门面注册表→编辑器评测→定位族×2→训练式→记忆型终身→解码期 API→训练器→数据集→steer→examples 与 hparams」；图谱在本地克隆 `.understand-anything/knowledge-graph.json`。

## 何时来查
- 问「怎么做知识编辑／选哪种方法」→ 本 digest → L7 ＋ L23
- 问「为什么装不上／Docker 构建失败」→ L14、L71-72
- 问「编辑后行为怪、已知源码坑」→ L79（＋L67 坏命令）
- 问「知识编辑在 PEFT/对齐/编辑研究族的位置」→ 本 digest → card-01a-peft-align-edit-unlearn

## 局限与勘误
- 锚口径：仓相对路径:行号，行数是 `nl -ba` 口径（L3）。
- 图谱口径局限：vendored PEFT 的 tests/docs/docker 被裁；`hparams/Steer/experiment_hparams/` 158 份实验 yaml、`demo/`、`tutorial-notebooks/`、`figs/`、`.github/` 未入图——引用这些内容须注明「未入图」（L81）。
- 高频坑清单自述「源码实证，全文只列主会话回源核过的」（L79）。
- 既有 DeepWiki 单元（本目录 `deepwiki/`，18 页）是快照口径、早于本图谱若干版本，冲突时以源码为准（L87）。
