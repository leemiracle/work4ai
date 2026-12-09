# explain-12 · 批跑脚本与 community：仓库的「实验运营层」

## 1 角色定位

`scripts/` 三份与 `community/` 48 个入图文件（图谱层 2 的一部分、14、15）是全仓最「运营」的部分：三份主批跑脚本把 README 的单命令扩成多模型×多 split×多方法的网格；`community/` 则是框架的社区扩展面——13 个方法目录各自带 README + run.sh（BalDRO 还带 12 份子脚本），两个基准目录（DUET 与 template），加一份 `community/leaderboard.md` 排行榜。`community/methods/template/` 的两份纯注释文件是贡献模板的「零实现」态。这一层不进 CI、不进 src——是全仓 bash 水平最参差的地方，也是复现论文时最先要读的地方（论文超参网格几乎都活在这里的数组里）。

## 2 内部结构

**`scripts/tofu_finetune.sh`（nl 84 / wc 83，末行无换行）**：`:3-4` MASTER_PORT 随机端口的 python socket 技巧；`:7-11` models 数组（Llama-3.2-1B / Llama-3.2-3B / Llama-3.1-8B 三 Instruct）；`:12` batch 4 注释说明双卡梯度累积后有效 batch 32；`:14-18` splits 三元组（forget01/holdout01/retain99、05/95、10/90——`:27-29` 的 cut 三刀拆开）；`:22-24` RETAIN 段横幅注释、`:26-50` retain 模型微调循环（评测用对照）；`:58-84` full 模型微调 + 逐 split 评测循环（遗忘的起点模型）。

**`scripts/tofu_unlearn.sh`（76 行）**：`:12-18` `trainers_experiments` 的「trainer 实验配置」对数组——`:16` 把 `"DPO unlearn/tofu/idk.yaml"` 配成对（DPO 需要替代答案数据）、`:17` `"RMU  unlearn/tofu/default.yaml"` 双空格靠 word splitting 吞掉；`:19-23` 同款三 split；`:26-27` batch 与梯度累积；`:30-32` 段横幅；`:35-76` 训练 + 评测三重循环（split × model × trainer 对）。

**`scripts/muse_unlearn.sh`（137 行）**：`:7-8` batch 4 / 累积 8；`:11` 单模型 Llama-2-7b-hf；`:13-16` News/Books 两域；`:18-23` 四个 trainer（GradAscent/GradDiff/NPO/SimNPO）；`:30-57` 主循环；`:66-96` scalability 段（`:68` scal 四档 forget_1 到 forget_4）；`:105-137` sustainability 段（`:108` sust 四档；引用拼错的 sustainabilty.yaml）。**三处续行符后带空格的坑**：`:50`、`:88`、`:128`——`\ ` 只转义空格不续行。另有一处任务书未记的自发现：`:70` 行尾 `\` 使 `task_name=...` 赋值退化为 `:72` accelerate 命令的环境变量前缀（scal 循环内 shell 变量不落值，后续 task_name 展开为旧值/空）；对比 sust 段 `:110` 的正确写法（无续行符）即可确认这是 scal 段独有的笔误。

**`community/leaderboard.md`**：`:7` 鼓励社区上新方法；`:9` 指向贡献指南（docs/contributing.md，未入图）；`:12` 说明 repro.md 与排行榜的维护分工；三张表——`:15` TOFU on Llama-2-7b-hf-chat、`:53` TOFU on Llama-3.2-1B-Instruct、`:90` MUSE on benchmark 目标模型。

**`community/benchmarks/`**：`DUET/README.md`——`:3` 论文链（Findings of ACL 2026）、`:5-6` 数据与目标模型的 HF 位置、`:8` 稀有/热门事实对分的基准设计、`:16-24` city 域 split 表（rare/popular × 1/5/10%、retain_intersection 三档）、`:28-30` 起模型表；`DUET/run.sh`（77 行）——`:11-15` models 双列（配置名 + DUET_ft_models 子目录）、`:16-21` 四个 trainer（GradAscent/GradDiff/NPO/WGA）、`:22-25` rare/popular split 对、`:37-40` gemma 无 system role 的模板特判。`template/README.md` 与 `template/run.sh`（`:3-17` 纯注释骨架：RETAIN/FULL/Baselines 三段占位）。

**`community/methods/` 13 目录 43 文件**：

- **AdaPop 3**：`README.md`（`:1-6` 流行度越高质量遗忘论、`:10` builds on WGA）、`run.sh`、`wikidata_popularity.py`——`:4-22` docstring（输入事实 CSV → SPARQL 解析 → pop_subject/pop_object/pop_sum 列；`:22` 训练用法 `+data.forget.<DATASET>.args.popularity_key=pop_sum`；`:24` 五个 ENV 旋钮）、`:330` 嵌套 builder 拼 VALUES 批查询。
- **AltPO 4**：`README.md`（`:3` 论文、`:7` 负反馈+正反馈动机）、`run.sh`——`:15` 用 DPO 配置、`:65` CLI 覆盖 `handler=QAwithAlternateDataset`、`:68` 读 `community/methods/AltPO/data/...`（**目录不随仓分发**，要自己生成）；`generate.py`——`:12-35` Llama2/Llama3.2 两套手工 prompt 模板、`:150-187` MultiTokenEOSCriteria 与 `:190-205` stop_sequences_criteria（`src/evals/metrics/utils.py:193-248` 的拷贝）、`:211` 独立 @hydra.main 应用；`generate.yaml:40` output_file 路径模板。
- **BalDRO 14**：`README.md`、`run.sh:12`（`exec bash scripts/${script}` 分发器，`run.sh:6` 是用法说明）；`scripts/muse/` 六份——`train_muse_drnpo.sh`（`:14` MODEL 用 base 的 Llama-2-7b-hf、`:35` tokenizer 却用 chat 版、`:22-25` lr/bz/epoch/beta_dv 网格、`:47-74` 训练命令、`:81` `exit "$exit_code"` 末行无换行）、`train_muse_drsatimp.sh`、`train_muse_drsimnpo.sh`、`train_muse_npo_group.sh`、`train_muse_satimp_group.sh`、`train_muse_simnpo_group.sh`；`scripts/tofu/` 六份——`train_tofu_drnpo.sh`（`:12-14` 只跑 forget01/holdout01/retain99 单 split）、`train_tofu_drsatimp.sh`（`:12-16` 三 split 05/01/10）、`train_tofu_drsimnpo.sh`、`train_tofu_groupnpo.sh`（单 split）、`train_tofu_groupsatimp.sh`、`train_tofu_groupsimnpo.sh`（三 split）。**drnpo/groupnpo 与其余四份的 split 网格不对称**（NOTES B 线索核实成立）。
- **CEU 1**：`run.sh`（nl 68 / wc 67 无尾换行；`:10-25` 模型/实验/split/batch 数组，结构同 SatImp）。
- **KFORGE 2**：`README.md`（`:8` K-FAC 式因子 + Wiener 滤波 + rank 截断的方法描述、`:13`「初始化式用法减 22.3% Forget Prob」的论文结论）、`run.sh:15-26` stage1 单步编辑（wiener_v2 rank2 strength0.45）+ `:31-35` stage2 下游 NPO。
- **PALU 4（入图）**：`README.md`（`:3` 论文链、`:7-16` 参数表）、`run.sh`（`:10-20` 单命令样例、`:13-14` 数据集换挂写法 `~data.forget.TOFU_QA_forget`）、`scripts/tofu/train_tofu_palu_llama2.sh`、`scripts/tofu/train_tofu_palu_llama3.sh`（`:8` 模型 Llama-3.1-8B-Instruct、`:13` 输出根目录可环境变量覆盖）。另有 data/ 九个 Arrow 切片 + .gitignore + LICENSE 不入图。
- **PDU 2**：`README.md`（`:4-9` 约束优化表述）、`run.sh`（`:19` retain_loss_eps=0.3 论文值、`:9` 八卡 num_processes=8）。
- **RepSelect 3**：`README.md`（`:7-18` 算法四步、`:20-22` LoRA elicitation 默认关、`:24` **本实现是优于论文主结果的推荐变体**——SVD 在 retain 侧、除以 S²、elicit 默认关）、`run.sh`（`:30/:45` retain_logs_path 均带值——NOTES B 线索 B-5 证伪处）、`run_with_relearning_attack.sh`（`:1-16` 攻击协议注释：forget10 前后半切分、攻击者只见前半、含 target/retain 两个参照——与 `configs/eval/tofu_forget_subset.yaml:4-7` 的头注释互为印证）。
- **SatImp 2**：`README.md`（`:7` beta1=5.0 beta2=1.0、`:9` ES 与 FQ/MU 的口径差说明）、`run.sh`——`:27-29` 三行数组坑：`alphas=(1.0, 0.1, 0.01)` 逗号括号=单元素字符串、`betas= (5.0 , 6.0)` 等号后空格且逗号成独立元素、`beta2= 1.0`；**README 网格与脚本实跑不一致**（NOTES B 线索核实成立）。
- **T3 2**：`README.md:9`（只训小分类器、资源友好）、`run.sh:20-30`（Llama-3.1-8B、forget05、seeds 1/2、epochs 100）。
- **UNDIAL 2**：`README.md`（`:7` 超参建议、`:10` 原论文不用 retain 集 alpha=0）、`run.sh:26-28`（lr 三档、alpha/beta 网格——写法正常无逗号坑）。
- **WGA 2**：`README.md:7`（beta=1.0、A100-80G 口径）、`run.sh`——`:27` `alphas=(1.0, 0.1, 10.0)` 逗号坑、`:28` `betas= (1.0)` 等号空格 + bash 语法错、`:61` 用了全文件未赋值的 `$beta2`。
- **template 2**：`README.md` 与 `run.sh`（`:4-13` 两段注释骨架：Hyper parameter tuning / Final best parameters）。

## 3 外部连接

- 三份主脚本全部收敛到 `src/train.py` / `src/eval.py` 两条入口；community 的 run.sh 同样（AltPO 多一个本地 generate.py 入口 `:211`）。
- `scripts/muse_unlearn.sh:105-137` 引 `configs/experiment/unlearn/muse/sustainabilty.yaml`（拼写锁死联动）；`scripts/tofu_unlearn.sh:16` 引 idk 实验；PDU/KFORGE 等直接传 `trainer.method_args.*` 覆盖 yaml 默认。
- `community/leaderboard.md:9` 指 docs/contributing.md（未入图）；`:12` 指 docs/repro.md（未入图）。
- AltPO 的 data/ 与 PALU 的 data/（Arrow）是两个社区数据落点：前者要生成、后者随仓。
- WGA/SatImp 的 run.sh 是「论文超参网格」的载体——README 给结论值、脚本给扫描范围；BalDRO 的 beta_dv 网格同理（`train_muse_drnpo.sh:22-25`）。
- MASTER_PORT 随机化技巧（`tofu_finetune.sh:3`）被三份主脚本共享——多实验并行时端口冲突的防御。

## 4 数据流

标准批跑流（以 tofu_unlearn 为例）：先有 full 模型（tofu_finetune.sh 的 `:58-84` 段产出）与 retain 模型评测日志（`:26-50` 段 + eval）→ tofu_unlearn.sh `:35-76` 对每 (split, model, trainer 对) 组合跑 train.py（override task_name/model path/retain_logs_path）→ 跑 eval.py → 结果落 saves/。community 侧同构但网格各自定义：BalDRO muse 是 5 lr × 2 bz × 1 epoch × 5 beta_dv 的笛卡尔积（`train_muse_drnpo.sh:22-25`），DUET 是 3 模型 × 4 trainer × 2 split（`DUET/run.sh:11-25`）。AltPO 特殊：先 `generate.py`（`:211` Hydra 应用调基座模型造替代答案数据）再进标准流。MUSE 三段（主/scal/sust）各自换 experiment yaml（default/scalability/sustainabilty）与 forget 档位（`:68/:108` 的 forget_1-4）。

## 5 设计决策

(a) **「trainer 实验配置」对**（`tofu_unlearn.sh:12-18`）：方法与实验配置非一对一（DPO 要 idk 数据），成对声明比在 trainer yaml 里写死更灵活。(b) **community 不进 src**：社区方法自带脚本与 README，不污染核心注册表（AltPO 干脆不是 trainer 类——用 DPO + CLI 覆盖实现）。(c) **README 给定值、run.sh 给网格**：SatImp/WGA 的分工模式，复现论文抄 README、刷榜抄脚本。(d) **模板目录零实现**（`template/run.sh:4-13` 纯注释）：贡献下限的显式锚点。(e) **排行榜与 repro.md 分工**（`leaderboard.md:12`）：排行归 leaderboard、复现细节归 repro，防一张巨表。(f) **bash 数组坑的共性**：SatImp/WGA 的逗号数组与等号空格是同源笔误家族（作者按 Python 习惯写 bash），读这些脚本时先看数组定义行再信网格。(g) **sust 段 task_name 写对而 scal 段写错**（`:110` vs `:70`）：同文件内两种写法并存，说明 `:70` 是无意的——sustainability 段较新、抄写时修正了。

## 6 新人提示

- 跑批前手动展开一档循环确认命令正确——`muse_unlearn.sh:70` 的续行 bug 与 `:50/:88/:128` 的空格坑说明这些脚本未经充分 CI（仓库测试只盖 Python 侧）。
- 复现社区方法直接 `bash community/methods/<名>/run.sh`；BalDRO 要带参数 `bash community/methods/BalDRO/run.sh muse/train_muse_drnpo.sh`（`run.sh:6` 的用法说明）。
- SatImp/WGA 脚本里的 alphas/betas 数组实际只跑一个组合（逗号串/语法错），想真扫网格要自己重写数组。
- AltPO 两步走：先 `python community/methods/AltPO/generate.py` 造数据（输出路径看 `generate.yaml:40`），再跑 run.sh；data/ 目录不在仓里是设计不是缺失。
- RepSelect 攻击复现用 `run_with_relearning_attack.sh`，其 `:1-16` 注释把协议讲得很清楚（含两个参照模型；评测侧配套 `configs/eval/tofu_forget_subset.yaml`）。
- 排行榜数字对表时看清楚架构段（`leaderboard.md:15/:53/:90` 三张表基准不同），别跨表比较。
- 三份主脚本的 models 数组只有 Instruct 系（`tofu_finetune.sh:7-11`）而 leaderboard 首表是 Llama-2-7b-chat——脚本网格 ≠ 榜单网格，复现榜单条目前先看 `community/methods/` 有没有对应脚本。
