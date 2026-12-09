---
unit: unit-open-unlearning
title: open-unlearning ONBOARDING（@a69a1d6）
type: audit
source: ../locuslab_open-unlearning/onboarding/ONBOARDING.md
level: 工程
topics: [机器遗忘, machine unlearning, TOFU, MUSE, WMDP, Hydra 配置, trainer 注册表, NPO, GradDiff, MIA 攻击, LLaMA-Factory 血统]
related: [card-01a-peft-align-edit-unlearn, doc-00-overview]
---
# locuslab/open-unlearning：LLM 机器遗忘基准框架的图谱单元
open-unlearning 0.1.0（HEAD a69a1d6，MIT）的 understand 图谱 ONBOARDING（八节）。要在 TOFU/MUSE/WMDP 上复现或对比遗忘方法、或给框架加新方法时先读这里；「五张名字字符串注册表＋Trainer 类体系」的架构认知与十余条配置/脚本实证坑都在本单元。

## 根本价值
解决「遗忘方法论文→可复现命令行」的工程化：同一套 Hydra 配置树＋Trainer 注册表覆盖 18 个遗忘方法、十余个指标、五个以上数据集、七个以上模型家族（L7）。独特之处：把「配置树镜像类继承」的规律及其例外钉清；结构 inspired from LLaMA-Factory（L7）解释了整体气质。

## 关键结论
- 定位：locuslab（Casrus lab）维护的 LLM 机器遗忘研究框架，自述为 TOFU/MUSE/WMDP 基准上「高效、精简」的遗忘方法实现集合（L7）；Benchmarks 表四行除 TOFU/MUSE/WMDP 外还有 DUET（L7）；结构 inspired from LLaMA-Factory（L7）；MIT 许可、Python ≥3.11（L9）。
- 护栏：`tests/` 7 个回归测试，BalDRO/KFORGE/PALU/RepSelect/T3 五个较新方法有回归护栏（L9）。
- 主链：`src/train.py` 全 69 行，`@hydra.main` 挂 `configs/train.yaml`，按固定顺序组装 get_model→get_data→get_collators→get_evaluators→load_trainer→do_train→do_eval（L15）；`src/eval.py` 是同一套组装去掉 trainer（L15）。
- 核心机制：五张名字字符串注册表（TRAINER/MODEL/DATASET＋COLLATOR/EVALUATOR/METRICS），整个项目没有 Hydra `_target_` 实例化，yaml 里全是 `handler: <类名>`（L17）；TRAINER_REGISTRY 共 24 次注册（L21）。
- Trainer 类体系：`FinetuneTrainer`←`UnlearnTrainer`←`GradDiff`（gamma/alpha/retain_loss_type 三参数）←十一个子类，另五个方法直连 `UnlearnTrainer`；BalDRO 走双 mixin 派生六个子类（L44）。
- 取舍：trainer yaml 的 defaults 链刻意镜像类继承，但有例外——AdaPop 类继承 GradDiff 而其 yaml 直接 defaults 到 finetune，UNDIAL/CEU/GradAscent/KFORGE/T3/RepSelect 也直连 finetune（L72）；MIA 用攻击器类家族而非函数表，higher score = less likely member（L72）；`community/` 与 `src/` 边界清晰、社区方法不被 src 导入（L72）。
- 实证坑：`UNDIAL.yaml:4` 注释说类在 grad_diff.py、实际在 `undial.py:5`（L74）；`muse_unlearn.sh:70` 行尾 `\` 使 task_name 赋值退化为 accelerate 命令的环境变量前缀（源件注明「静态阅读新发现，任务书未记」）（L74）；SatImp 的 README 声称 beta1=5.0 beta2=1.0、run.sh 的 betas 却写成三元素数组——网格描述与脚本不一致（NOTES B 线索核实成立）（L74）。
- 更多坑：AltPO 的 run.sh 读仓里不存在的 data/ 目录（L74）；`ProbedLlamaForCausalLM` 全仓零消费者（L74）；模型 yaml 无 handler 键且全仓无一处设置 `model_handler`，注册的 T3CausalLM 没有配置能选到（L42）。

## 去哪查
- L1-3 文首：HEAD 与图谱规模（558 节点/1232 边/15 层/16 步）、锚口径
- L5-12 §1 这是什么项目：定位、方法/指标/数据集计数、LLaMA-Factory 血统
- L13-28 §2 五分钟架构：主链组装顺序＋五张注册表＋两条核心命令
- L29-39 §3 目录地图：15 层按文件数、归并六组
- L40-53 §4 核心子系统深读：注册表／Trainer 类体系／损失工具／评测器／数据集家族／T3
- L54-63 §5 新人第一周路线：tour 16 步排 5 天，含 setup_data.py 空跑陷阱
- L64-69 §6 构建与测试：requirements 钉版、Dockerfile 路线、Makefile 矛盾
- L70-75 §7 设计哲学与坑：七条取舍＋坑清单（全部源码核实）
- L76-91 §8 深入索引：12 篇 explain 逐篇主题＋图谱与 DeepWiki 口径
- 篇目与图谱位置：`explain/` 12 篇（overview/Hydra/数据层/注册表/模型层/GradDiff 家族/进阶方法/PALU·BalDRO/评测器/指标实现/指标配置/脚本与 community）；图谱在本地克隆 `.understand-anything/knowledge-graph.json`（fingerprints 263 文件基线）

## 何时来查
- 问「在 TOFU/MUSE/WMDP 上跑某个遗忘方法怎么配命令」→ 本 digest → L27 命令结构＋L62 第 5 天路线
- 问「给框架加新方法要走哪条路」→ L17 注册表＋L44 类体系＋L72 取舍（defaults 镜像继承）
- 问「配置/脚本跑不起来先查什么坑」→ L74 坑清单＋L59 setup_data.py 空跑陷阱
- 问「机器遗忘该看哪个仓」→ 本 digest → card-01a-peft-align-edit-unlearn

## 局限与勘误
- 自述所有行号锚为 `nl -ba` 口径、已逐条回源码核实（L3）；`tests/` 与 `.github/` 有 CI 但被图谱有意裁掉未入图、Makefile 测试目标只看文件名不臆断内容（L9、L68）；DeepWiki 快照 36 页可能滞后、不作事实来源（L91）。
- §7 坑清单自述「全部源码核实」（L74）。
- 单元 README 验收：534 个「文件:行」锚全界内 0 坏、八节首锚整行回源 8/8 吻合；内联锚歧义 2 处已补消歧；26 批 AST 真值复核 125/125（见单元 README）。
- 单元 README 覆盖缺口：7 个回归测试未入图；<10 行可选符号多数未建节点；注册表 dict 查找/注册调用不发 calls 边——查「某指标被谁用」要看 `configs/eval/` 的 configures 边（见单元 README）；NOTES B-1/B-5 裁定不成立、B-4 口径不可复现不引用（见单元 README）。
