# 讲透 AlphaFold（google-deepmind/alphafold）

AlphaFold2 官方开源推理实现（JAX/Haiku，v2.3.2）知识库：MSA 搜索与模板匹配数据面 → EvoFormer+IPA 结构模块网络面 → 置信度与 Amber 物理松弛收尾面。仓定位=推理专属（无训练代码）。

## 全链状态表

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 完成 | 仓内 `.understand-anything/knowledge-graph.json`（本目录有副本）：542 节点 / 1217 边 / 13 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 117 文件基线 @c77e5d2a |
| onboarding | ✅ 完成 | 仓内+本目录 `onboarding/ONBOARDING.md`：8 节 4990 字符（不计空格），28 行号锚全源码核实；另存 `ONBOARDING-extended.md`（前段会话版 6759 字符 29 锚，151 锚抽验 0 坏，作为扩展视角保留） |
| explain | ✅ 完成 | 仓内+本目录 `explain/` 6 篇（六节结构，3389-3496 字符），254 锚全量验证 0 坏（2 个 basename 歧义锚已修全路径）；另存 `explain-alt/` 6 篇（前段会话主题组，2160-2516 字符，151 锚 0 坏） |
| 归档 | ✅ 完成 | README 状态表 + onboarding + explain×2 组 + KG 副本 |

## explain 篇目（主线组，任务书主题）

1. `01-model-runmodel全流程.md` —— RunModel 容器：参数加载/Haiku transform/process_features/predict 全流程
2. `02-features-特征管线.md` —— pipeline/templates/parsers/msa_pairing：序列到特征字典
3. `03-evoformer-双轨.md` —— 单聚体 modules.py 与多聚体 modules_multimer.py 双版本、三角更新先验、模板旁路
4. `04-structure-module与全原子.md` —— IPA/FoldIteration/几何双轨（r3+quat_affine vs geometry 库）/FAPE/化学字典
5. `05-relax-amber后处理.md` —— cleanup 清洗→violation 检测→受限最小化→B 因子覆写
6. `06-config与tf数据面.md` —— config.py dataclass 树/CONFIG_DIFFS/26 个 data_transforms 算子/训练随机化的推理关停

## explain 篇目（扩展组 explain-alt/，前段会话主题）

1. `01-run_alphafold-推理入口全流程.md` —— 端到端编排：flag→pipeline→逐模型预测→落盘→relax
2. `02-modules-EvoFormer主干.md` —— 2340 行网络本体：三角更新/双轴耦合/输出头
3. `03-folding-结构模块与IPA.md` —— IPA 等变注意力、迭代精修、FAPE 损失族、recycling 分层
4. `04-templates-模板特征工厂.md` —— 预过滤四关、mmCIF 解析对齐、异常即控制流
5. `05-msa_pairing-多聚体配对引擎.md` —— 行=进化事件：配对/块对角/同源稠密化
6. `06-amber_minimize-Amber物理松弛.md` —— pdbfixer 清洗→违例检测→受限最小化迭代

## 图谱 13 层速览

L01 工程配置与文档 / L02 包门面与 notebooks / L03 推理入口与 Docker 部署 / L04 数据资产下载脚本 / L05 common 化学字典与蛋白质 IO / L06 data 特征管线主链 / L07 data/tools 外部比对工具封装 / L08 model 配置与运行骨架 / L09 EvoFormer 与结构模块网络 / L10 全原子表示与四元数仿射 / L11 geometry 刚体几何子库 / L12 TF 输入管线 / L13 relax 松弛与 Amber 最小化

## 源码级勘误（写手甄别，钉版）

- **输出头是六个非五个**：`alphafold/model/modules.py:219` head_factory 注册 masked_msa/distogram/structure_module/predicted_lddt/predicted_aligned_error/experimentally_resolved——直觉数"五个头"会漏掉 structure_module 本身。ONBOARDING 与 explain/03 均按源码写六。
- template_all_atom_masks（复数，单聚体侧）与多聚体侧改名单数 mask 的差异（`alphafold/data/pipeline_multimer.py:102`）是两代管线易踩点。

## 本轮钉版（工程坑）

- 前段会话（11:55-11:58）曾直接写归档但漏回写仓内 `.understand-anything/`——本段补齐仓内产物并以并集方式保留前段成果（ONBOARDING-extended+explain-alt），不重复不丢弃。
- 本机 python3.8 与 pipeline 脚本的 PEP 585/604 语法不兼容：`merge-batch-graphs.py` 加 `from __future__ import annotations`、`phase4_prep.py` 的 dict `|` 合并改 `dict(a, b=...)` 即可 3.8 兼容。
- 锚短路径（basename）验证必须先消歧（basename 仓内唯一匹配），否则全报 NOFILE 假阳性——本轮 05 篇 `utils.py:55/64` 两个歧义锚即此类，已修全路径。

生成于 2026-11-18，基线 commit c77e5d2a（v2.3.2）。
