# RunModel 全流程：AlphaFold 推理的总装车间

## ① 角色定位

alphafold/model/model.py 是推理管线的总装车间：上游特征管线产出 FeatureDict，权重躺在 params npz 里，RunModel（alphafold/model/model.py:72）把"配置 + 参数 + Haiku 网络 + 特征"拧成一次 jitted 前向。本仓没有训练循环——v2.3.2 是纯推理视角，process_features/predict 就是模型的全部对外 API。

## ② 内部结构

RunModel.__init__（alphafold/model/model.py:75）按 multimer_mode 二选一构造 _forward_fn：multimer 走 modules_multimer.AlphaFold（alphafold/model/model.py:87），单聚体走 modules.AlphaFold 且固定 is_training=False、ensemble_representations=True（alphafold/model/model.py:92-99），再经 hk.transform 产出 init/apply 两个 jitted 函数（alphafold/model/model.py:101-102）。Haiku transform 要求纯函数，模块在 _forward_fn 内每次重建、参数靠 apply 注入——RunModel 只持句柄不持网络。

四个方法：init_params（alphafold/model/model.py:104）没参数时随机初始化并 warning；process_features（alphafold/model/model.py:122）单聚体调 features.np_example_to_features，multimer 原样返回（alphafold/model/model.py:136-137）——多聚体预处理已全部在 NumPy 层完成，是两代管线最显眼的分水岭；eval_shape（alphafold/model/model.py:143）用 jax.eval_shape 干跑取形状不占显存；predict（alphafold/model/model.py:153）执行 apply → block_until_ready 同步保 benchmark 计时准确（alphafold/model/model.py:179）→ 叠加置信度。get_confidence_metrics（alphafold/model/model.py:31）：multimer 的 ranking_confidence=0.8*iptm+0.2*ptm（alphafold/model/model.py:59-61），单聚体用 mean pLDDT（alphafold/model/model.py:65）。

配套层：get_model_haiku_params（alphafold/model/data.py:25）拼出 params/params_{model_name}.npz 路径（alphafold/model/data.py:28），交给 utils.flat_params_to_haiku——按 `//` 分隔符把扁平 key 拆成 Haiku 的 {scope: {name: array}} 嵌套（alphafold/model/utils.py:112-119）。np_example_to_features（alphafold/model/features.py:45）用 TF1 图跑预处理：按 make_data_config 筛出的 feature_names 转 tensor（alphafold/model/features.py:63-65）后跑 input_pipeline.process_tensors_from_config（alphafold/model/features.py:67），末尾滤掉 dtype=='O' 字符串特征（alphafold/model/features.py:76）。

## ③ 外部连接

调用侧锚在 run_alphafold.py：main 逐 model_name 调 get_model_haiku_params 加 RunModel 组装 model_runners（run_alphafold.py:677-680），multimer 再复制多份各持不同种子（run_alphafold.py:681-682）。predict_structure（run_alphafold.py:345）是完整调用链：data_pipeline.process 出 feature_dict（run_alphafold.py:369）→ 逐模型 process_features（run_alphafold.py:393）再 predict（run_alphafold.py:399）→ protein.from_prediction 转 Protein 对象（run_alphafold.py:452）→ 按 ranking_confidences 排序写 ranked_*.pdb（run_alphafold.py:474-479）。

## ④ 数据流

输入 raw_features 是 FeatureDict（str→np.ndarray），核心键 msa [N_seq,N_res]、deletion_matrix_int、template_* 系列。process_features 后（单聚体）新增 target_feat、msa_feat、seq_mask、pseudo_beta、全零 prev_pos 等网络直消费键，msa 已按 max_msa_clusters 采样（TF 侧 ensembled 变换表，alphafold/model/tf/input_pipeline.py:64），deletion_matrix_int 改名转 float32（alphafold/model/features.py:55-58）。输出 predict 返回嵌套 dict——structure_module.final_atom_positions [N_res,37,3]、plddt [N_res] 等加置信度键；单聚体输出带 ensemble 维（from_prediction 传 remove_leading_feature_dimension 剥掉，run_alphafold.py:456）。

## ⑤ 设计决策

三个取舍。其一，TF1 预处理加 JAX 推理的双栈并存：数据变换在 TF 图里保证与训练时一致，网络在 JAX 里享受 XLA；代价是单聚体必须装 tensorflow，multimer 搬去 NumPy/JAX 后 process_features 变直通。其二，ensemble_representations 固定 True：casp14 的 8 个 ensemble 在 TF 侧扩好 batch 维，网络内 while_loop 累加再平均（alphafold/model/modules.py:183-209），且 MSA 表征不参与平均（alphafold/model/modules.py:177-180）——表征平均而解码只跑一次，精度与算力的经典折中。其三，init_params"没参数就随机初始化"是调试陷阱：忘传参数不报错，只得到垃圾输出。

## ⑥ 新人提示

阅读顺序：run_alphafold.py:345-460 调用链 → model.py 全文 184 行 → features.py 加 input_pipeline.py 的 ensembled/nonensembled 变换表（alphafold/model/tf/input_pipeline.py:34 与 alphafold/model/tf/input_pipeline.py:64，组合入口 alphafold/model/tf/input_pipeline.py:130）→ 最后进 modules.py。易混点：RunModel.process_features 与 DataPipeline.process 是两个层次（后者跑数据库搜索是小时级，前者是毫秒级张量整形）；multimer_mode 下 process_features 是 no-op；predict 的 random_seed 单聚体只影响预处理采样，multimer 还控制网络内 MSA 重采样（alphafold/model/model.py:163-165）。
