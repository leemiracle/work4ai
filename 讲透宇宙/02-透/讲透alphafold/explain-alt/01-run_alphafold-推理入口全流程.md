# 01 · run_alphafold.py：推理入口全流程编排

## 角色定位

整个仓库唯一把数据面、模型面、收尾面串成一条命令的文件（732 行）。用户给它 FASTA 序列与数据库路径，它交回带置信度的 PDB/mmCIF 结构。它自己几乎不含算法——算法分布在 `alphafold/` 包的各层，这里只做编排：flag 解析、按 preset 装配 DataPipeline 与 model runner、逐模型预测、落盘、可选 relax。

## 内部结构

文件按职责分四段。flag 区（`run_alphafold.py:57` 起）：`data_dir`（`run_alphafold.py:67`，数据库根）、`output_dir`、`model_preset`（monomer/multimer）、`db_preset`（full_dbs/reduced_dbs）、`models_to_relax`（`run_alphafold.py:214`，对应 `run_alphafold.py:51` 的 ModelsToRelax 枚举 all/best/none）。辅助函数区：`_jnp_to_np`（`run_alphafold.py:278`，JAX 数组转 numpy）、三个落盘器 `_save_confidence_json_file`（`run_alphafold.py:288`）/`_save_mmcif_file`（`run_alphafold.py:301`）/`_save_pae_json_file`（`run_alphafold.py:326`）。核心 `predict_structure`（`run_alphafold.py:345`）：外层 for 逐 model runner，内层完成预测-后处理-relax-落盘。总入口 `main()`（`run_alphafold.py:558`）：组装 pipeline、逐模型建 RunModel、调 predict_structure。

## 外部连接

向上消费 absl flags 与标准 FASTA；向下组装 `alphafold.data.pipeline.DataPipeline`（单聚体）或 `pipeline_multimer.DataPipeline`（多聚体），模型侧用 `model.RunModel`（`model.py:72`），relax 侧用 `relax.AmberRelaxation`。`_check_flag`（`run_alphafold.py:269`）做互斥校验（如 multimer preset 必须 UniProt 配对库）。

## 数据流

`predict_structure` 内部（`run_alphafold.py:345-556`）：`model_runner.process_features`（`run_alphafold.py:393`）对每个模型做 TF 预处理（ensemble 随机化在这里发生，同一模型不同 random_seed）→ `predict`（`run_alphafold.py:399`）跑 JAX 前向 → `get_confidence_metrics` 换算 pLDDT/pTM → 按 `ranking_confidence`（`run_alphafold.py:429`）排名写 `ranked_{i}.pdb`（排序在 `run_alphafold.py:477`） → 若 models_to_relax 命中，`amber_relaxer.process`（`run_alphafold.py:491`）松弛后写 `relaxed_` 前缀文件；未松弛结构、PAE 图（`pae_{model}.json`）、置信度 JSON（`confidence_{model}.json`）、mmCIF 全部落 output_dir。

## 设计决策

- **model_1..5 是同一网络的不同 ensemble 随机种子+config 微调**，不是五个独立模型——差异在 TF 输入管线随机化与 config 预设层，入口用 `model_random_seed` 显式控制。
- **relax 默认 best**：全部模型都松弛太耗时，`ModelsToRelax.BEST` 只弛豫排名最高者，是速度/质量折中。
- **落盘格式三件套**（PDB/mmCIF/JSON）一次写全，下游（AlphaFold DB 管线、可视化工具）各取所需。
- 编排全用局部函数+dict 传递，不引入 pipeline 框架——732 行保持单文件可读。

## 新人提示

读此文件的正确姿势是当"目录"读：每个 flag 对应一段下游能力，先跑 `--help` 看全量选项，再对照 `predict_structure` 逐行展开。调试数据问题时打印 `processed_feature_dict` 的 keys（特征字典是全仓通用货币）；调 GPU 显存问题看 `--num_multimer_predictions_per_model` 与 ensemble 数。坑：`data_dir` 下的子目录名（bfd/pdb70/uniref90...）必须与下载脚本产物一致，错位时错误会在子进程工具层爆出，信息很晦涩。


## 运行画像与排查

单序列单模型在 modern GPU 上数分钟级，大头在 MSA 搜索（CPU 密集）与 recycle 次数（`--num-recycle` 默认 3，自动早停）。timings dict（每步耗时）随结果落盘 timings.json，是性能排查的第一入口。常见三坑：数据库子目录名与下载脚本产物不一致（子进程层报晦涩错误）、多聚体忘了配 UniProt 配对库（`_check_flag` 在 `run_alphafold.py:269` 会拦）、GPU 内存不足（降 `--num_ensemble` 或用 reduced_dbs 预设换小 MSA 上限）。输出目录九类文件（ranked/unrelaxed/relaxed PDB、scores/ranking/confidence/pae JSON、msa of A3M、cif）一次写全，`ranking_debug.json` 记录各模型置信度原始值。
