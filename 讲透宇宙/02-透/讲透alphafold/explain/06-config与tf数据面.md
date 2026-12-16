# 配置系统与 TF 数据面（config / base_config / model/tf）

## ① 角色定位

这是"训练与推理共用一套代码"的粘合层。`alphafold/model/config.py`（1151 行）定义全部超参：`data`+`model` 巨树（`config.py:136`）加 CASP14 五模型差异表 `CONFIG_DIFFS`（`config.py:56`）；`base_config.py` 是 dataclass 基座。`model/tf/` 是 TF1 图模式数据面：`data_transforms.py` 26 个算子（MSA 采样/聚类/掩码/裁剪/定长），`input_pipeline.py` 编排，`protein_features.py` 特征注册表，`shape_placeholders.py` 字符串占位运行时维度；推理时在 JAX 之前的 TF 图里跑一遍。

## ② 内部结构

**配置双轨**：老轨 `model_config(name)`（`config.py:994`）deepcopy CONFIG 再打扁平差异补丁；新轨 `get_model_config`（`config.py:1008`）用 `AlphaFoldConfig` dataclass + `_apply_model_N_diff`（`config.py:1024`），带 `lru_cache` 与冻结。差异浓缩论文 Table 5：model_1/2 开模板、model_1/3/4 用 `max_extra_msa=5120`、model_5 全默认、multimer_v3 差异在 `fuse_projection_weights`（`config.py:124`）。`BaseConfig`（`base_config.py:132`）靠元类 `ConfigMeta`（`base_config.py:70`）合成的 `__post_init__` 把嵌套 dict 递归转 Config 实例（`base_config.py:94`），`__setattr__` 拦截冻结后写入（`base_config.py:168`）。

**数据算子**（全 `curry1` 柯里化，`data_transforms.py:68`）：`sample_msa`（`data_transforms.py:173`）保留首条、其余打乱抽 `max_seq`，落选挪 `extra_*`；`nearest_neighbor_clusters`（`data_transforms.py:222`）按加权 Hamming 把 extra 序列分给最近采样序列；`make_masked_msa`（`data_transforms.py:355`）造 BERT 式信号（uniform/profile/same/mask 四路概率），输出 `bert_mask`/`true_msa`/污染 `msa`；`random_crop_to_size`（`data_transforms.py:489`）用 `SeedMaker` 保证 ensemble 各次裁剪一致；`make_fixed_size`（`data_transforms.py:390`）按 schema 换占位符再 pad+`set_shape`。**编排**：`nonensembled_map_fns`（`input_pipeline.py:34`）跑确定性变换；`ensembled_map_fns`（`input_pipeline.py:64`）按序 sample_msa → masked_msa（先于聚类防泄漏，`input_pipeline.py:81`）→ 聚类 → crop extra → `make_msa_feat` → 裁剪+定长。

## ③ 外部连接

`run_alphafold.py` 构建 runners 时逐模型调 `model_config`，按 preset 设 `num_ensemble`（monomer_casp14 为 8）后实例化 `RunModel`（`run_alphafold.py:672`）。`FEATURES` 注册表（`protein_features.py:41`）给 TFRecord 读写提供 dtype+shape 契约，`FeatureType` 四分类（`protein_features.py:25`）；`shape_placeholders` 四常量（`shape_placeholders.py:17`）贯穿 config feat 表（`config.py:171`）与 `make_fixed_size` 的 pad 映射——"shape 先声明、运行时落实"。`num_recycle=3`（`config.py:146`）同时被 model 侧回收循环消费。

## ④ 数据流

推理路径：`data_pipeline.process` 出原始特征 → `process_features`（`run_alphafold.py:393`）→ monomer 走 `np_example_to_features`（`features.py:45`）：在 `/device:CPU:0` 的 TF1 图里 `np_to_tensor_dict` → `process_tensors_from_config`（`features.py:67`）→ `sess.run` 取 NumPy。`process_tensors_from_config`（`input_pipeline.py:130`）先 nonensembled（`input_pipeline.py:142`），再按 `num_ensemble` 用 `tf.map_fn` 展开（`input_pipeline.py:150`）；`resample_msa_in_recycling=True` 时 batch 乘 `num_recycle+1` 配独立重采样（`input_pipeline.py:146`）。multimer 直通（`model.py:137`）预处理在 JAX 侧；之后 JAX 接管，`is_training=False` 硬编码（`model.py:88`）。

## ⑤ 设计决策

- **训练随机化在推理的分级关停**：dropout 类靠 `is_training=False`；`randomly_replace_msa_with_unknown` 推理时比例传 0.0 但保留在管线里——注释明说为不扰动 RNG 流（`input_pipeline.py:42`）；`masked_msa_replace_fraction` 推理仍是 0.15（`config.py:232`），因为 BERT 式污染是模型输入分布的一部分，推理也必须造。
- **crop_size=num_res**：推理时裁剪尺寸设成序列全长（`features.py:40`），`random_crop_to_size` 退化为不裁；`subsample_templates=False` 用 top 模板（`config.py:231`）。
- **占位符 shape 与配置冻结**：声明式 schema 让同一套算子适配任意长度、统一 pad 对 TPU 友好；dataclass 轨道 `freeze()` 防运行中被改（`base_config.py:186`）。
- **ensemble 靠数据面展开**：CASP14 的 8 ensemble 不在模型循环而在 `tf.map_fn` 维度，重采样维度显式乘进 num_ensemble。

## ⑥ 新人提示

查超参先分清两棵树：`data.common`/`data.eval` 管数据面，`model.*` 管网络；五模型差异全在 `CONFIG_DIFFS`。三个易踩点：(1) 两套 API 并存——`model_config` 返回 ConfigDict（run_alphafold 在用），`get_model_config` 返回冻结 dataclass；(2) `sample_msa` 永远保留第 0 条（查询序列），shuffle 只作用其余（`data_transforms.py:186`）；(3) 排查"推理结果每次不同"先查 `random_seed`、`resample_msa_in_recycling`、masked MSA 污染——最后一个不是 bug，重跑有微小波动是设计使然。
