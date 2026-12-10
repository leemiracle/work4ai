# locuslab/open-unlearning 知识单元（2026-11-29，commit a69a1d6，0.1.0）

LLM 机器遗忘（machine unlearning）研究框架：`src/train.py` / `src/eval.py` 双 Hydra 入口 → 四张「名字字符串注册表」（TRAINER / MODEL / DATASET＋COLLATOR / EVALUATOR，指标另有 METRICS_REGISTRY）把 yaml 里的 `handler: <类名>` 映射到实现类 → `load_trainer` 把 `method_args` 注入构造函数 → `FinetuneTrainer` ← `UnlearnTrainer` ← 18 个遗忘方法（GradDiff / NPO / SimNPO / DPO / UNDIAL / RMU / SatImp / WGA / PDU / KFORGE / PALU / BalDRO / RepSelect / AdaPop / AltPO / T3 / DUET …）→ `Evaluator` 装配指标（TOFU / MUSE / DUET 三套 yaml 配置）。本地克隆 `/usr-data/data2/aiplus/model-ops/repos/locuslab/open-unlearning`（M 档「机器遗忘」代表仓）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅ 37 页（B 阶段抓取 2026-11-28，上游快照） | `deepwiki/`（`INDEX.md` ＋ `_structure.txt` ＋ `_coverage-check.md` ＋ `wiki_full.md`） |
| understand 图谱 | ✅ 558 节点 / 1232 边 / 15 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 263 文件 | 本地克隆 `.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `NOTES-DIGEST.md`（35 条）；intermediate 已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 12544 字符） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇（7013–8133 不计空格字符，各 6 节） | `explain/explain-NN-*.md`：01 总览·打包与入口 · 02 Hydra 配置系统 · 03 数据层与数据集配置 · 04 Trainer 注册表与基类 · 05 模型层与 T3 · 06 GradDiff 家族与基础方法 · 07 进阶方法 · 08 PALU 与 BalDRO · 09 评测器与 eval 配置 · 10 指标实现 · 11 指标配置 · 12 脚本与 community |

扫描范围 263 文件（`.understandignore` 裁掉 `tests/` / `docs/` / `.github/` / 数据与图片）。节点构成：function 237 / config 154 / file 93 / class 58 / document 16——config 节点 154 个是本仓特征（150 份 yaml ＋ 仓根配置文件），263 个文件级节点全部入图；边构成：depends_on 467 / contains 295 / calls 169 / imports 125 / configures 125 / inherits 41 / documents 10；悬空边 0，importMap 推断边 0（merge 后已剔）。15 层里最大的是「指标配置」49 与「community 方法复现」43，tour 16 步覆盖 66 个节点。**图谱覆盖缺口（如实入册）**：①`tests/` 下 7 个回归测试未入图（`prediction_step_regression.py` / `test_baldro*.py` / `test_kforge.py` 等）；②<10 行的可选符号按规范多数未建（`evals/metrics/utils.py:39-41` 的 `get_forget_quality`、`model/t3.py:124-127` 的 `T3CausalLMOutputWithPast` 等）；③注册表的「dict 查找」与「注册调用」按规范不发 calls 边——想查「某指标被谁用」要看 `configs/eval/` 的 configures 边而非 calls；④`community/methods/AdaPop/wikidata_popularity.py:330-338` 的嵌套 builder 不在应建表也未建。

验收（2026-11-29 主会话独立复核）：
- **`文件:行` 锚 534 个**（ONBOARDING 154 ＋ explain 380）`anchor_verify.py` 全界内 0 坏；按八个 H2 节各取首锚整行回源 8/8 吻合（`README.md:22` / `setup.py:8` / `src/train.py:10` / `src/trainer/__init__.py:37,61,72` / `src/evals/base.py:9` / `configs/hydra/default.yaml:11` / `community/leaderboard.md:15` / `configs/trainer/UNDIAL.yaml:4`）。
- **内联锚（`标识符 :行`）132 条**（自写检查器 `/tmp/_md_inline_anchor4.py`）：95 条按句段上下文命中、33 条靠全局唯一名兜底、4 条 FAIL ＋ 37 条待审 → 逐条整行回源：4 条 FAIL 全是检查器把 body 段锚当签名行的上下文错位（`UnlearnTrainer.prediction_step :67-179` → `unlearn/base.py:67` ✓、`compute_loss :41-64` → `grad_diff.py:41` ✓、`compute_loss :48-96` → `BalDRO.py:48` ✓、`evaluate :64-112` → `evals/base.py:64` ✓；`_EVAL_PLACEHOLDER :15` ✓、`compute_undial_loss :70` ✓、`_select_groups :148-192` ✓）；**2 处 body 段锚写法有歧义已补消歧**：explain-04 的 `load_trainer :82-92` 实指 `:61` 定义内 `:82-92` 的 `trainer_cls(... evaluators=evaluators ...)` 构造调用，explain-05 两处 `get_model :53-59` 实指 `:42` 定义内 `:53-59` 的 `from_pretrained(... cache_dir=hf_home)` 加载通道。
- **批阶段**：26 批产物 AST 真值复核 125/125（`/tmp/_imp_truth3.py`，src 布局剥 `src/` 前缀）；yaml defaults 扫描器缺口手补 8 条（`configs/eval/tofu.yaml` → 8 个 `tofu_metrics` depends_on）后二次 merge；LT（layers/tour）15 层/16 步文字回源纠 10 处（过度泛化脚本循环结构 / 不可证的「最常用」/ RepSelect 单步更新写反 / 模型层误写 handler 键）后 finalize。
- 字节：ONBOARDING 18.4KB；explain 11.1–13.1KB，均在目标带内。

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径，静态核实未运行）
- **yaml 注释指向错误文件**：`configs/trainer/UNDIAL.yaml:4` 写「corresponds to the class defined in src/trainer/unlearn/grad_diff.py」，类实际在 `src/trainer/unlearn/undial.py:5`；且 `UNDIAL.yaml:2` 的 defaults 是 `- finetune` 而非 NPO/SimNPO/DPO 那样的 `- GradDiff`。
- **实验配置文件名拼错且覆盖不对称**：`configs/experiment/unlearn/muse/sustainabilty.yaml`（sustainability 少 a）`:12` 把 forget_split 覆盖成 forget_4（`MUSE_forget_sust.yaml:7` 本是 forget_1）、`:13` retain1、`:53` task_name 占位 `???`。
- **`scripts/muse_unlearn.sh:70` 行尾 `\` 让 task_name 赋值退化**成 `:72` accelerate 命令的环境变量前缀（scal 段独有笔误，sust 段 `:110` 写法正确）。
- **`community/methods/SatImp/run.sh:27-29` 逗号数组＋等号空格**：alphas/betas 各只有一个含逗号元素，实际只跑单组合，README 宣称的网格没跑（NOTES B-3 成立）。
- **BalDRO 的 muse 脚本用 base 模型配 chat tokenizer**（`train_muse_drnpo.sh:14` vs `:35`），drnpo/groupnpo 单 split、其余四份三 split（NOTES B-2 成立）；NOTES B-1（knowmem collator 键名拼错）与 B-5（RepSelect 裸 `retain_logs_path=`）**不成立**，B-4「多态方法 17 个」口径不可复现不引用。
- **配置链的覆盖语义**：`configs/train.yaml` 把 `_self_` 放最前＝本文件键被组配置覆盖，`configs/unlearn.yaml` 放最后＝覆盖组配置；`src/eval.py` 读 `cfg.seed` 而 `src/train.py` 读 `cfg.trainer.args.seed`，两个 seed 口径不同。
- **`src/evals/base.py:99` 有孤立的下划线语句**（残留）；`evaluate` 在 `:94-97` 把 kwargs 重置为仅 tokenizer/template_args 两键。
- **`src/evals/metrics/base.py:61` 可变默认参 `cache={}`**（调用方 `evaluate` 总显式传 cache，未踩）；`src/evals/metrics/utils.py:7` `import scipy as sc` 在 `eval_text_similarity`（L290）被局部变量 `sc` 遮蔽。
- **逐字复制的函数体**：`memorization.py` 的 `extraction_strength`（L222-269）与 `retain_extraction_strength`（L272-319）；`privacy.py` 的 `rel_diff` 复制 `privleak` 时连 except 兜底 warning 文案 'for privleak' 都没改（L61-65）；`t3.py` 的 print_text 调试块重复两次（L69-86 / L148-165）。
- **`-200` 掩码约定**：PALU 非敏感 forget token 的 label 掩码值（`src/trainer/unlearn/palu.py` L71 注释与 `src/data/palu.py` 两处一致），永不进模型 CE；必须 fast tokenizer（offset mapping）。
- **`src/evals/metrics/mia/gradnorm.py:21/33` 评测时临时 `model.train()`** 打开梯度算 gradnorm。
- **`src/evals/lm_eval.py` 与外部包同名**，importMap 里有一条自环按口径不发，真实仓内导入只有 `evals.base`。
- **任务书七处勘误**（工人按源码纠正）：QAwithEntityDataset 直接继承 Dataset 非 QADataset 子类（`src/data/qa.py:158`）；RMU.yaml `:13` 的列表项不是 defaults 第二项；withIndex collator 39/51 非 41；Dockerfile `nl` 28（wc 27）；UNDIAL defaults `- finetune`；Qwen2.5 模型 yaml ×4 非 ×5（共 14 份）；`muse_unlearn.sh:70` 笔误为任务书未记的自发现。

## 勘误（2026-12-10）

- 图谱节点摘要里 **1 处文件级行数写错**：`config:configs/data/finetune.yaml` 原写「5 行」，文件实为 3 行（`defaults:` 加两条列表项，末行无换行符）；由 `model-ops/tools/linecount_check.py` 落盘后的回溯普查抓出，已就地改正。节点／边数不变（558／1232），validator 仍 0 issues 0 warnings。精讲文档不受影响（explain-03 只引 `:2-3` 的两条 defaults）。

## 任务书与事实素材
- 批分析 `TASKBOOK-D-open-unlearning.md`、LT `TASKBOOK-D-open-unlearning-LT.md`、DOCS `TASKBOOK-D-open-unlearning-DOCS.md`（均在 `/usr-data/data2/aiplus/model-ops/`）；事实素材 `NOTES-D-open-unlearning.md`（NOTES B 五条已由 DOCS 工人逐条裁定，结论见上）。
