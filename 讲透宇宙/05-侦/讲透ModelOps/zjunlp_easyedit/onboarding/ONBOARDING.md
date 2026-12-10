# EasyEdit（zjunlp/EasyEdit）ONBOARDING

> 对象：`/usr-data/data2/repos/ai-labs/EasyEdit`，HEAD `4c109870`（2026-10-04 克隆钉版）。图谱：`.understand-anything/knowledge-graph.json`（2653 节点／4682 边／16 层／16 步导览；文件级节点 758）。本文锚一律「仓相对路径:行号」，行数是 `nl -ba` 口径。

## 1. 这是什么项目

EasyEdit 是浙大 ZJUNLP 的 **LLM／LMM 知识编辑框架**：把「修改一个大模型里的某条知识（或某种行为）而不重训全模型」这件事做成统一 Python API。主 README（`README.md:1238` 行）在 `README.md:304`-`README.md:306` 把支持的方法分成三类——Memory-based（SERAC/IKE/GRACE/MELO/WISE）、Meta-learning（MEND/InstructEdit/MALMEN）、Locate-then-edit（KN/ROME/MEMIT/PMET/DINM/R-ROME/EMMET）；`README.md:296` 给出「Editor（BaseEditor／MultimodalEditor）＋ Method ＋ Dataset」的模块划分。

仓里实际是**两个平行的顶层包**：

- `easyeditor/`（知识编辑 1.0）：34 个算法目录在 `easyeditor/models/` 下，编辑器在 `easyeditor/editors/`，评测在 `easyeditor/evaluate/`，数据集在 `easyeditor/dataset/`，训练器在 `easyeditor/trainer/`。门面 `easyeditor/__init__.py:1`-`easyeditor/__init__.py:6` 六行星号 re-export。
- `steer/`（行为引导 2.0，EasyEdit2/steering 线）：与 easyeditor 零 import 依赖。主 README 是 `README_2.md`（620 行），`README_2.md:111`-`README_2.md:113` 明说要按 `requirements_2.txt` 另建 conda 环境（`README_2.md:130` 的快速上手命令是 `python steering.py`）。

两个要点先钉死：①**没有 CLI 入口**——全部用法是 Python API（`README.md:763` 的 `from easyeditor import MENDHyperParams` 起步）加 examples 脚本；②**没有 `setup.py`／`pyproject.toml`**（仓根 `ls` 实证不存在），两个包靠「在仓根 cwd 下运行」解析，不能 pip 安装。

## 2. 五分钟架构：一次编辑的旅程

文本编辑主链（1.0）五步：

1. **数据集产 batch**：如 `easyeditor/dataset/counterfact.py:14` 的 `CounterFactDataset`，`__init__` 加载 json、`easyeditor/dataset/counterfact.py:64` 的 `collate_fn` 组装 edit_inner/edit_rephrase/loc/cond 四组张量（GPT 系走 `easyeditor/dataset/counterfact.py:142` 的 `collate_gpt_fn`）。
2. **读超参**：`XHyperParams.from_hparams('./hparams/X/model.yaml')`——基类在 `easyeditor/util/hparams.py:9`，`load_hparams_config` 在 `easyeditor/util/hparams.py:36`，`normalize_alg_name` 在 `easyeditor/util/hparams.py:54`（兼容旧键 `alg`）。
3. **编辑器分派**：`easyeditor/editors/editor.py:98` 的 `BaseEditor`，构造时 `easyeditor/editors/editor.py:108` 取 `self.apply_algo = ALG_DICT[hparams.alg_name]`；`easyeditor/editors/editor.py:199` 的 `edit` → `easyeditor/editors/editor.py:317` 的 `edit_requests` → `easyeditor/editors/editor.py:278` 调 `self.apply_algo(...)`。
4. **算法改权重或挂适配器**：`ALG_DICT`（`easyeditor/util/alg_dict.py:31`，27 条）把 `'ROME'` 映到 `easyeditor/models/rome/rome_main.py:17` 的 `apply_rome_to_model` 这类函数；MEND/SERAC/ULTRAEDIT 是 Executor 绑定方法（`easyeditor/util/alg_dict.py:38`、`easyeditor/util/alg_dict.py:39`、`easyeditor/util/alg_dict.py:54`）。多模态另走 `ALG_MULTIMODAL_DICT`（`easyeditor/util/alg_dict.py:74`，7 条）、人格线 `PER_ALG_DICT`（`easyeditor/util/alg_dict.py:84`）；数据集注册表 `DS_DICT`（`easyeditor/util/alg_dict.py:89`）／`MULTIMODAL_DS_DICT`（`easyeditor/util/alg_dict.py:94`）／`PER_DS_DICT`（`easyeditor/util/alg_dict.py:99`）／`Safety_DS_DICT`（`easyeditor/util/alg_dict.py:102`）。训练侧是 `easyeditor/util/alg_train_dict.py:14` 的 `ALG_TRAIN_DICT`（4 条）。
5. **评测**：`easyeditor/evaluate/evaluate.py:44` 的 `compute_edit_quality` 是 rewrite+rephrase+locality+portability 四段总入口（`easyeditor/evaluate/evaluate.py:106`／`:168`／`:200` 各段）。

编辑后恢复由 `easyeditor/editors/utils.py:32` 的 `restore_after_edit` 按算法族四分支处理：`CALLABLE_RESTORE_ALGS`／`PEFT_RESTORE_ALGS`／`KEEP_EDITED_MODEL_ALGS` 三个集合常量在 `easyeditor/editors/utils.py:13`-`easyeditor/editors/utils.py:15`，其余走 `weights_copy` 回填。批量断言用 `easyeditor/editors/batch_editor.py:4` 的 `class BatchEditor(Enum)`（15 个成员，`is_batchable_method` 在 `easyeditor/editors/batch_editor.py:23`）。

steer 线（2.0）是另一条「**生成向量 → 施用 → 生成 → 复位**」链，最小演示 `steering.py:30`-`steering.py:46` 四步俱全：`BaseVectorGenerator.generate_vectors`（`steering.py:31`）→ `BaseVectorApplier.apply_vectors`（`steering.py:38`）→ `generate`（`steering.py:43`）→ `model.reset_all()`（`steering.py:46`）。配置由 `steer/utils/load_hparams.py:51` 的 `load_generate_vector_hparams`（读 `steer_train_hparam_paths`）与 `steer/utils/load_hparams.py:92` 的 `load_apply_vector_hparams`（读 `apply_steer_hparam_paths`）两加载器分治——`hparams/Steer/config.yaml:13` 配生成 yaml、`hparams/Steer/config.yaml:22` 配应用 yaml。

## 3. 目录地图（16 图谱层归并成 6 组）

图谱 16 层、758 个文件级节点。归并成六组读：

| 组 | 图谱层（文件数） | 一句话 | 代表锚 |
|---|---|---|---|
| 仓根 | 图谱层 1 仓根配置、说明与开发草稿（8 文件） | 两个 README、三份 requirements、Dockerfile 与三个开发草稿 | `README.md:1`、`edit.py:1` |
| 编辑主干 | 图谱层 2 编辑器与评测入口（19）＋图谱层 3 基础工具、注册表与包门面（14） | 分派心脏＋四类编辑器＋四套评测 | `easyeditor/editors/editor.py:98`、`easyeditor/util/alg_dict.py:31` |
| 算法族 | 图谱层 4 定位编辑族（84）＋图谱层 5 训练式、记忆型与终身编辑族（62）＋图谱层 6 解码期与 API 型编辑（41） | 34 个算法目录按机理三分 | `easyeditor/models/rome/rome_main.py:17`、`easyeditor/models/memit/memit_main.py:216` |
| 训练器 | 图谱层 7 训练器核心、训练超参与多模态模型件（29）＋图谱层 8 训练算法实现 trainer/algs（12） | MEND/SERAC/MALMEN 本体与 blip2 多模态件 | `easyeditor/trainer/BaseTrainer.py:36`、`easyeditor/trainer/algs/MEND.py:156` |
| 数据集 | 图谱层 9 文本数据集（18）＋图谱层 10 多模态数据集与处理器（10） | 16 个注册数据集＋多模态处理器 | `easyeditor/dataset/counterfact.py:14` |
| steer＋配置 | 图谱层 11-13 steer 三层（41＋41＋33）＋图谱层 14 examples（60）＋图谱层 15 hparams（250）＋图谱层 16 hparams/Steer（36） | 2.0 全线＋示例与超参 | `steer/__init__.py:9`、`hparams/ROME/llama-7b.yaml:1` |

图谱层 4／图谱层 5 内部再分：层 4＝ROME 系（rome 9／r_rome 6／memit 5／memit_FE 5／pmet 5／alphaedit 5／core 5／dinm 3）＋知识神经元与其他（SPHERE 5／simie 5／unke 4／unke_ARE 4／eamet 5／emmet 5／kn 13）；层 5＝训练式（ft 3／ft_uns 3／lora 4／lora_uns 3／qlora 3／dpo 3／ike 4／ultraedit 4）＋记忆型与终身（mend 5／serac 4／malmen 3／grace 6／defer 6／wise 11）；层 6＝deco 4／dola 4／melo 27（含 vendored peft_egg）／ft_api 3／deepedit_api 3。

## 4. 核心子系统深读

**①包门面与注册表**：`easyeditor/models/__init__.py:1`-`easyeditor/models/__init__.py:30` 30 条 `from .X import *` 聚合 34 个算法目录中的 30 个——`core/eamet/emmet/ft_api` 四个不在门面（经 `easyeditor/util/alg_dict.py:1`-`easyeditor/util/alg_dict.py:28` 的 from-import 直接进注册表）。`easyeditor/util/hparams.py:15` 的 `from_json` 是 `cls(**data)` 直构，`easyeditor/util/hparams.py:21` 的科学计数法转换对字符串值逐个试 float。钩子底座 `easyeditor/util/nethook.py`（506 行）的 Trace/TraceDict 是全部定位编辑注入 delta 的共同基础。

**②编辑器分派**：`BaseEditor` 之外五个专用件**都不继承它**：`easyeditor/editors/multimodal_editor.py:139` 的 `MultimodalEditor`（走 `edit_dataset`，`easyeditor/editors/multimodal_editor.py:506`）、`easyeditor/editors/per_editor.py:41` 的 `PerEditor`、`easyeditor/editors/concept_editor.py:55` 的 `ConceptEditor`（`easyeditor/editors/concept_editor.py:54` 留有被注释的继承行）、`easyeditor/editors/safety_editor.py:50` 的 `SafetyEditor`（同款注释行在 `:49`）、`easyeditor/editors/steer_editor.py:54` 的 `SteerEditor`——后者不改权重，`easyeditor/editors/steer_editor.py:137`／`easyeditor/editors/steer_editor.py:147` 把 `transformers.generation.utils.GenerationMixin.generate` 整体替换成 dola/deco 的 fork 实现。

**③算法族三分**：定位编辑共享「compute_ks 取键表示 → compute_z 解目标隐状态 → 写回 MLP」范式（ROME 在 `easyeditor/models/rome/rome_main.py:59` 的 `execute_rome`；MEMIT 的残差分摊在 `easyeditor/models/memit/memit_main.py:216`）；训练式与记忆型见 ⑥⑦；解码期（deco/dola）与 API 型（ft_api/deepedit_api）不改本地权重。

**④训练器**：`easyeditor/trainer/BaseTrainer.py:36` 用 `ALG_TRAIN_DICT[config.alg.upper()]` 选算法包成 `self.model`（表在 `easyeditor/util/alg_train_dict.py:14`，四键 MEND／SERAC／SERAC_MULTI／MALMEN——`hparams/TRAINING/KE/` 的 3 份 yaml 有配置但表里没有 KE）；`easyeditor/trainer/BaseTrainer.py:154`-`:156` 的 `run()` 挂 `RunningStatAverager`／`EarlyStopper`。`easyeditor/trainer/EditTrainer.py:36` 的 `edit_step` 完成「no_grad 取 base_logits → model.edit → l_edit+l_loc → safe_backward」。多模态底座在 `easyeditor/trainer/blip2_models/`（13 个入图文件，缓存目录硬编码 `'./hugging_cache'`，见 `easyeditor/trainer/blip2_models/blip2.py:54`）。

**⑤数据集层**：`easyeditor/dataset/__init__.py:1`-`easyeditor/dataset/__init__.py:16` 是 16 条**具名**导入（不是星号）；`adsedit/HalluEditBench/tfidf_stats/knowns/attr_snippets` 五个模块不在导出之列。已知家族病：`easyeditor/dataset/MQuAKE.py:104`-`easyeditor/dataset/MQuAKE.py:107` 的 collate 读 `cond/locality_prompt/locality_ground_truth` 三键不在自家产物键里（缺的是**三个**键不是四个）；`easyeditor/dataset/adsedit.py:13` 导入不存在的 `llava_ov_processors`（磁盘文件名是 `llavaov_processors.py`）。

**⑥⑦steer 入口与生成/应用**：`steer/__init__.py:9`-`steer/__init__.py:16` 的 `_try_star_import` 用 `__import__`（`steer/__init__.py:11`）动态装六个子包，缺依赖静默 pass；`steer/__init__.py:19`-`steer/__init__.py:24` 六次调用。生成侧 `steer/vector_generators/vector_generators.py:4` 的 `REQUIRED_DATASET_METHODS` 列 7 个方法名、`steer/vector_generators/vector_generators.py:20` 的 `generate_vectors` 分派、未注册方法在 `steer/vector_generators/vector_generators.py:58` 是 `raise`；应用侧 `steer/vector_appliers/vector_applier.py:8` 的 `BaseVectorApplier` 懒加载模型，未注册方法在 `steer/vector_appliers/vector_applier.py:44` 写的是 `return NotImplementedError(...)`（**返回异常对象不抛**，对照生成侧的 raise）；`steer/vector_appliers/vector_applier.py:104` 的 `generate` 分 vLLM 批量（`steer/vector_appliers/vector_applier.py:123` 起）与常规逐条两路。vLLM 挂钩 `steer/vllm_hooks.py`（457 行）与 HF 装载 `steer/models/model_wrapper.py`（921 行）覆盖两条引擎路径。

**⑧超参配置**：`hparams/` 下 36 个目录＝34 个算法目录（含 `KE/`）＋`TRAINING/`＋`Steer/`，另有 `config.yaml`；磁盘 yaml 共 430 份（其中 `Steer/` 193 份）、json 5 份（FT_uns/LoRA_uns/UnKE×2/UnKE_ARE）。yaml 的 `alg_name` 经 `normalize_alg_name` 后查 `ALG_DICT`；TRAINING 目录用旧键 `alg` 查 `ALG_TRAIN_DICT`；Steer 目录生成/应用分治（`hparams/Steer/config.yaml:13`／`:22` 两清单逐行对应）。多模态 yaml 由 `*Multimodal*` 超参类加载（`multimodal_edit.py:26` 起四个入口、`examples/run_adsedit.py:30`／`:67` 两处）。用 json 的超参目录是**四个**（FT_uns/LoRA_uns/UnKE/UnKE_ARE）。

## 5. 新人第一周路线（16 步导览排 5 天）

图谱 16 步导览的排法：**Day1** T01-T02（`README.md` 全读＋`easyeditor/util/alg_dict.py` 注册表）；**Day2** T03-T05（`BaseEditor` 分派链→ROME→定位族近亲）；**Day3** T06-T08（训练式→记忆型/终身→解码期）；**Day4** T09-T11（训练器→多模态线→数据集族）；**Day5** T12-T16（steer 全线＋三张配置网收尾）。

动手项（README 里真有的命令）：装环境 `README.md:683`-`README.md:687`（git clone→conda create→pip install -r requirements.txt）；跑通 `README.md:738` 起的 BaseEditor 七步示例（`README.md:763` import 超参、`README.md:788` `BaseEditor.from_hparams`）；2.0 线 `README_2.md:111`-`README_2.md:113` 建环境后 `README_2.md:130` `python steering.py`。

注意**文档里的坏命令**（跑前先改）：`examples/run_AlphaEdit_editing.sh:1` 调不存在的 `run_AlphaEdit_llama3.py`（实际是 `run_AlphaEdit_editing.py`）；`examples/run_ultraedit_editing.sh:3` 写 `hparams/ULTRAEDIT/`（实际目录大小写是 `hparams/UltraEdit/`）；`examples/run_wise_editing.sh:3` 写 `llama-3-8b.yaml`（实际 `llama3-8b.yaml`）；`examples/run_SPILT.sh:92` 全文件唯一未注释命令调不存在的 `run_SPLIT.py`（实际 `run_SPILT.py`）；`examples/PersonalityEdit.md:65` 的 `python run_personality.py`（实际 `run_personality_editing.py`）；`examples/SafeEdit.md:185` 的 `test_detoxify_generate.py`（实际 `test_detoxify_generate_for_NLPCC.py`）；`examples/KnowEdit.md:310`／`examples/KnowEdit.md:324` 写 `KnoweEitDataset`（类名是 `KnowEditDataset`）；`README_2.md:318` 引用不存在的 `vector_applier.yaml`（实际 `vector_apply.yaml`）。

## 6. 构建与测试

- **不可安装**：无 `setup.py`／`pyproject.toml`，两个顶层包靠仓根 cwd 解析；Docker 路径也断——`Dockerfile:32` 是 `git clone` 上游而非 COPY 本仓，`Dockerfile:36`-`Dockerfile:37` `COPY environment.yml` 后 `conda env create`，而 environment.yml 仓内不存在，构建在此失败；`Dockerfile:47` 装 requirements.txt、`Dockerfile:54` `EXPOSE 8888`。
- **三份 requirements 差别**：`requirements.txt`（33 行，1.0 线：`requirements.txt:1` torch==2.9.1、`requirements.txt:19` transformers==5.5.4、`requirements.txt:23` peft==0.18.0）；`requirements_2.txt`（313 行，2.0 线全量锁死，含 vllm/transformer-lens/sae-lens）；`colab_requirements.txt`（11 行，旧版依赖：`colab_requirements.txt:1` datasets==1.18.3、`colab_requirements.txt:7` openai==0.27.9——与 ft_api 的 openai 0.x 写法同代）。
- **没有成建制测试目录**：`easyeditor/models/kn/knowledge_neurons/tests/tests.py:3` 起是 print 对照的手工脚本（零 assert）；`steer/vector_generators/caa/utils/test_helpers.py` 三个 test 函数带真断言但无 `__main__` 守卫（docstring 教直跑、导入即执行）。`.github/` 未入图谱。冒烟靠仓根 `edit.py`（3119 行，93 个 `def test_` 函数、64 处 `pdb.set_trace`），`edit.py:3020` 的 `main()` 里唯一活调用是 `edit.py:3116` 的 `test_deepedit_api()`。

## 7. 设计哲学与坑

**哲学**：①一切算法是「注册表的一个条目」——`ALG_DICT` 字典分派让 27 个算法共享一个 `BaseEditor`；②yaml 驱动、超参类即文档；③2.0 与 1.0 彻底分环境（两份 requirements、两个包根）；④vendored 依赖保运行（`easyeditor/models/melo/peft_egg/` 的定制 PEFT、`easyeditor/models/kn/knowledge_neurons/` 整树、`easyeditor/trainer/algs/patch.py` 的 higher 库拷贝）。

**高频坑**（源码实证，全文只列主会话回源核过的）：①`assert (…) or print(...)` 惯用法（如 `easyeditor/models/kn/kn_hparams.py:32`）在条件不成立时**先打印、随后仍抛断言错误**，不是「只打印不抛」；②五处 `weights_copy = editor.reset_layer` 少调用括号（`easyeditor/models/wise/wise_main.py:36`／`easyeditor/models/wise/wise_main.py:70`、`easyeditor/models/defer/defer_main.py:34`、`easyeditor/models/grace/grace_main.py:30`／`easyeditor/models/grace/grace_main.py:53`）——取到绑定方法，reset 逻辑不执行；③`easyeditor/models/pmet/pmet_main.py:210` 循环体末尾无条件 `break`，配双 module template 即崩；④报错文案沿用 MEMIT（`easyeditor/models/pmet/pmet_main.py:309` 等）；⑤`easyeditor/models/melo/melo_main.py:22` 注释自认 only support single edit；⑥`hparams/EMMET/llama3.2-3b.yaml:27` model_name 指 llama-2-7b、`hparams/FT/chatglm4-9b.yaml:13` 拼写 `promptz_last`、`hparams/MEMIT-FE/llama3.2-3b.yaml:1` `alg_name: "MEMIT"`（运行时派发到 MEMIT）、`hparams/Steer/multimodal_config.yaml:56` Python 表达式致 yaml 解析失败、`hparams/Steer/config_test_reps.yaml:13`／`:22` 指向不存在的目录；⑦`edit.py` 的 `KEHyperParams.from_hparams` 是死代码（仓内没有 KEHyperParams 类）。

**图谱口径局限**：vendored PEFT 的 tests/docs/docker 被裁（`src/peft/**` 在图）；`hparams/Steer/experiment_hparams/` 158 份实验 yaml 未入图；`demo/`、`tutorial-notebooks/`、`figs/`、`.github/` 未入图——引用这些内容须注明「未入图」。

## 8. 深入索引

- **explain 12 篇**（`explain/explain-01` 至 `explain-12`）：01 仓根与草稿／02 门面与注册表／03 编辑器与评测／04 定位族 I／05 定位族 II／06 训练式／07 记忆型与终身／08 解码期与 API＋vendored PEFT／09 训练器／10 数据集／11 steer 子框架／12 examples 与 hparams。
- **图谱**：`/usr-data/data2/repos/ai-labs/EasyEdit/.understand-anything/knowledge-graph.json`（2653 节点／4682 边／16 层／16 步）；精简版 `onboard-input.json`；批产物（107 片 batch JSON 等 442 件）已于 2026-12-11 归档到 `/usr-data/data2/aiplus/model-ops/_raw/accept-scripts-20261130/easyedit-understand-intermediate-20261211.tar.gz`，`intermediate/` 只留 `scan-result.json`。
- **既有 DeepWiki 单元**：本目录 `deepwiki/`（18 页，快照口径，早于本图谱若干版本，冲突时以源码为准）。
