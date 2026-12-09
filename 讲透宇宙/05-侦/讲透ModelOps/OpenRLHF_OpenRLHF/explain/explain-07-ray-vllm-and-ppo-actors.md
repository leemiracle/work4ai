# explain-07 · Ray 基座、vLLM 引擎与 PPO 进程侧（图谱层「Ray 基座与 vLLM 引擎」＋「Ray PPO 进程侧」＋`cli/train_ppo_ray.py` 深读）

覆盖文件：`openrlhf/trainer/ray/__init__.py`（7 行）、`launcher.py`（373 行）、`utils.py`（48 行）、`vllm_engine.py`（327 行）、`vllm_worker_wrap.py`（70 行）、`ppo_actor.py`（683 行）、`ppo_critic.py`（324 行）；`openrlhf/cli/train_ppo_ray.py`（771 行）。

## 1 角色定位

这一层是「**Ray 上的真进程**」：`launcher.py` 提供 actor 基座与分组管理——`RayActorGroup`（`openrlhf/trainer/ray/launcher.py:202`）把同类模型进程编成一组、统一异步派发；`ReferenceModelActor`（`:104-105`）与 `RewardModelActor`（`:157-158`）是静态前向 worker。`vllm_engine.py` 的 `RolloutRayActor`（`openrlhf/trainer/ray/vllm_engine.py:33-34`）把 vLLM 引擎包成 Ray actor，暴露 generate/update_weight/sleep 全套；`vllm_worker_wrap.py` 的 `WorkerWrap`（`:1`）是挂进 vLLM worker 侧的权重接收端。`ppo_actor.py` 的 `PolicyModelActor`（`openrlhf/trainer/ray/ppo_actor.py:493-494`）与 `ppo_critic.py` 的 `CriticModelActor`（`:186-187`）是真正持模型做训练的进程（均 `@ray.remote(num_gpus=1)`）。`train_ppo_ray.py` 是总装配入口（README.md:447-449 的 `python3 -m` 形式）。

## 2 内部结构

**launcher.py 三层基座**：`BaseDistributedActor`（`:17`）设 MASTER_ADDR/PORT/WORLD_SIZE/RANK/LOCAL_RANK 分布式环境（工具 `_get_current_node_ip` `:39-42` 剥 IPv6 括号、`_get_free_port` `:45-48`、`get_master_addr_port` `:50-51`）；`BaseModelActor`（`:54`）提供 `_setup_distributed`（`:55`，configure strategy＋`strategy.setup_distributed()`）、`init_model_from_pretrained`（`:60-61` 抛 NotImplementedError）、`empty_cache`（`:63-65`）、`execute_batch`（`:67`，按 start/end 切片逐条执行——前向分片的入口）。`RayActorGroup`（`:202`，docstring `:203-215` 说清 num_nodes/num_gpus_per_node/pg/num_gpus_per_actor<1.0 可共享 GPU）；`_initiate_actors`（`:240`，无 pg 时自建 bundles `:244-245`）；`async_init_model_from_pretrained`（`:292`）/`async_save_model`（`:304-310`，对每个 handler 发 `save_model.remote()`）/`async_run_method`（`:312-317`，逐 actor 派发收 refs）/`async_run_method_batch`（`:319-322`，docstring 注明 round-robin 分块＋同 ring/tp 组吃同一块）。

**vllm_engine.py**：模块层 `import vllm`（`:7`）——`ray/__init__.py:1` 的「不隐式 import deepspeed」注释就是为了这个模块不被污染；`_load_agent_executor`（`:19-30`）按路径 importlib 动态加载用户 AgentExecutor（断言必须继承 AgentExecutorBase `:29`）。`RolloutRayActor`（async `__init__` `:37`）：`_configure_device_env`（`:71-76`，backend=="ray" 时 pop CUDA_VISIBLE_DEVICES——注释自嘲「a hack to make the script work」）；`_configure_vllm_env`（`:90-96`，断言 vLLM>0.8.5，>=0.9.0 设 `VLLM_ALLOW_INSECURE_SERIALIZATION=1`）；`init_process_group`（`:107`）/`update_weight`（`:115`）/`update_weight_cuda_ipc`（`:121`）三个都走 `self.llm.collective_rpc`；`reset_prefix_cache`（`:127`）/`pause_generation`（`:130-131`，mode="keep"）/`resume_generation`（`:133`）/`sleep`（`:136`）/`wake_up`（`:139-140`，tags 支持 weights-only 粒度）；`generate`（`:153-158`，多模态时折叠连续 pad token 防双重展开——与 `vlm_utils.py:120` 同一语义）；`get_num_unfinished_requests`（`:179-181`，负载均衡的数据源）；`generate_responses`（`:183`，Agent 线入口）。工厂 `create_vllm_engines`（`:209`）在 LLM kwargs 里写死 `"worker_extension_cls": "openrlhf.trainer.ray.vllm_worker_wrap.WorkerWrap"`（`:267`）＋每引擎 seed+i（`:269`）；`batch_vllm_engine_call`（`:314`）同名方法群发。

**vllm_worker_wrap.py**（70 行单类）：`WorkerWrap`（`openrlhf/trainer/ray/vllm_worker_wrap.py:1`，无基类）的 `init_process_group`（`:2-7`）调 `stateless_init_process_group`（`distributed_util.py:13`）建数据面；`update_weight`（`:32`，broadcast 路径，assert dtype 一致 `:39`）与 `update_weight_cuda_ipc`（`:52`）是两条权重同步路径的接收端。

**ppo_actor.py 双类**：`ActorPPOTrainer`（`:37`）是进程内训练循环——`_init_vllm_sync_group`（`:108-115`，docstring 画了 rank 布局图：DS rank0＋各引擎 ranks 组一个进程组，ZeRO-1/2 从 rank0 广播）；`ppo_train`（`:153-160`，动态批每次重建 `:155-156`、ring/tp 时禁 shuffle `:158-160`）；`training_step`（`:259-266`，吃 Experience＋kl_ctl＋loss_batch_info）；`broadcast_to_vllm`（`:409-417`，开 prefix cache 先 reset `:412-415`）；`_broadcast_param`（`:421-429`，rank0 对每个引擎发 `update_weight.remote`）；`_handle_cuda_ipc`（`:439-445`，`reduce_tensor` 做 IPC handle＋按物理 GPU id 字典化）；`_gather_params_ctx`（`:468-472`，tp>1 用 GatherReplacedLayerParams、否则 ZeRO-3 GatheredParameters）。`PolicyModelActor(BaseModelActor)`（`:494`）的门面方法：`init_model_from_pretrained`（`:495`）、`fit`（`:598-604`，empty_cache→ppo_train→buffer.clear→empty_cache）、`forward`（`:618`，带 mm_train_inputs_list）、`broadcast_to_vllm`（`:646`）、`get_checkpoint_states`（`:649`）、`append`（`:652`）、`reload_states`/`offload_states`（`:655/:658`）、`save_checkpoint`（`:661`）。

**ppo_critic.py**：`CriticPPOTrainer`（`:26`）构造即建 `NaiveReplayBuffer`（`:52-56`）；`ppo_train`（`:65-70`，同款动态批重建）；`training_step`（`:121-127`，ValueLoss 回归）；`CriticModelActor`（`:186-187`）的 `forward`（`:260`）/`append`（`:280`）/`fit`（`:284-292`）/`save_model`（`:294`）。

**train_ppo_ray.py**：`train(args)`（`:19`）——ray.init 尊重用户环境变量（`:21-24`）；colocate 断言（`:56-64`：colocate_all 且非 async 时，actor GPU 数必须等于 engines×tp）；四组 actor（Policy `:84-87`/Reference `:94-97`/Critic `:120-123`/Reward `:133-136`）；`--train.async_enable`（`:293`，queue_size 默认 1 `:294`）；`--train.agent_func_path`（`:563`）；`hierarchize`（`:628-630`）后接校验链（`:632` 起：partial_rollout 依赖 async `:717-718`、eval_dataset 断言 `:720-724`、动态过滤 `:750-753`）。

## 3 外部连接

- **入口**：`cli/train_ppo_ray.py:8-15` 从 `openrlhf.trainer.ray` 导入 create_vllm_engines＋三个 launcher 类＋Policy/CriticModelActor——`ray/__init__.py:2` 只再导出 vllm_engine 的两个函数，actor 类走深层导入（deepspeed 卫生的另一半：ray/__init__ 不拉 launcher→不拉 DeepspeedStrategy）。
- **对上（训练器编排）**：`ppo_trainer.py` 的 `ppo_train`/`broadcast_to_vllm` 都落在本层的 `async_run_method` 派发；`experience_maker` 的四路 forward 落在 `execute_batch`。
- **对内（vLLM 数据面）**：`ppo_actor._init_vllm_sync_group`（`:108`）↔ `WorkerWrap.init_process_group`（`vllm_worker_wrap.py:2`）↔ `stateless_init_process_group`（`distributed_util.py:13`）——训练侧与推理侧不经全局 torch.distributed 的私有 NCCL 通道。
- **GPU 拓扑**：`ray/utils.py` 三件套——`get_bundle_indices`（`openrlhf/trainer/ray/utils.py:7`，placement group 同节点 bundle 连续分组）；`ray_noset_visible_devices`（`:20-26`，注释抄了 ray 源码四处行号：检测 RAY_EXPERIMENTAL_NOSET_*_VISIBLE_DEVICES 系环境变量）；`get_physical_gpu_id`（`:43-47`，cuda 设备属性取 PCI bus id——cuda_ipc 路径的 key）。
- **Agent 线挂点**：`create_vllm_engines` 的 agent_func_path/remote_rm_url（`train_ppo_ray.py:79-80`）传进 RolloutRayActor，`generate_responses`（`vllm_engine.py:183`）把生成委托给 AgentExecutor（explain-08）。

## 4 数据流

**权重同步流（每训练轮结束）**：训练器 `broadcast_to_vllm`（`ppo_trainer.py:300`）→ `async_run_method("broadcast_to_vllm")` → 进程侧 `ppo_actor.py:409`：可选 reset_prefix_cache（`:412-415`）→ 遍历参数（`_gather_params_ctx` `:468` 按 tp/zero3 上下文聚合分片）→ rank0 逐引擎 `update_weight.remote`（`:426-428`，broadcast 路径）或 `reduce_tensor` IPC handle（`:439-445`，cuda_ipc 路径）→ `WorkerWrap.update_weight`（`vllm_worker_wrap.py:32`）在 vLLM worker 侧收参写入。

**经验前向流（每训练轮）**：`experience_maker._dispatch_forward`（`experience_maker.py:100`）→ `async_run_method_batch("forward")`（`launcher.py:319`）→ 各 PolicyModelActor.forward（`ppo_actor.py:618`）/CriticModelActor.forward（`ppo_critic.py:260`）→ `execute_batch`（`launcher.py:67`）分片执行 → `_flatten_results`（`experience_maker.py:108`）去重回收。

**训练消费流**：训练器把 Experience `append`（`ppo_actor.py:652`）进进程侧 replay buffer → `fit(kl_ctl)`（`:598`）→ `ppo_train`（`:153`）动态批重建＋按预算表微批循环 training_step（`:259`，PolicyLoss＋kl_ctl）→ clear（`:603`）。

**生成流**：`SamplesGenerator` 堆均衡分发 → RolloutRayActor.generate（`vllm_engine.py:153`，token 级）或 generate_responses（`:183`，Agent 级）→ 响应封装回 Experience。

## 5 设计决策

- **WorkerWrap 字符串挂载**（`vllm_engine.py:267`）：vLLM 只接受 worker_extension_cls 的点分路径——这决定了 `vllm_worker_wrap.py` 在静态分析里没有 import 入边但确实是核心代码；写图谱/做依赖分析时必须特殊处理（本仓图谱通过 notes 标注解决）。
- **两条权重同步路径并存**：broadcast（NCCL 组内广播，稳）与 cuda_ipc（IPC handle 零拷贝，快）——`--vllm.sync_with_ray`（`ppo_actor.py:422`）等开关让用户按拓扑选；colocate（同 GPU）时 ipc 优势最大。
- **GPU 共享的分数化 num_gpus_per_actor**（`launcher.py:213-214` docstring、`train_ppo_ray.py:89` 的 0.2）：colocate 模式下四类模型＋vLLM 混住一组 GPU——Ray 的 fractional GPU scheduling 是 Hybrid Engine（README.md:95）的实现底座。
- **每引擎 seed+i**（`vllm_engine.py:269`）：多引擎并行采样时避免同一 seed 产出相同序列——多样性是 on-policy RL 的前提。
- **pop CUDA_VISIBLE_DEVICES 的 hack**（`vllm_engine.py:71-76`）：ray backend 时 Ray 自己管可见性，环境变量残留会干扰 vLLM worker 的设备选择——注释坦白「a hack to make the script work」（AGENTS.md:20-24 允许的 why 注释样本）。
- **进程侧自持优化器与 ckpt**：PolicyModelActor/CriticModelActor 各自 init 优化器、scheduler、save_checkpoint（`ppo_actor.py:661`）——单控制器只发「做什么」（fit/append/save），「怎么做」全在进程内，控制面与数据面彻底分离。
- **colocate 断言的强校验**（`train_ppo_ray.py:56-64`）：GPU 数量必须精确匹配才允许 colocate——错配会导致 vLLM 引擎与训练进程抢卡，fail fast 优于运行时 OOM。

## 6 新人提示

- 读 Ray 线从 `train_ppo_ray.py:19` 的 train() 顺着四组 actor 建立 → `ppo_trainer.fit` → 进程侧 `ppo_actor.py:598` 的 fit——这条线走通，整个「Single Controller + Multiple ActorGroups」模型就通了。
- 权重同步报 dtype mismatch，看 `vllm_worker_wrap.py:39` 的 assert——训练侧 param_dtype 与 vLLM 引擎 dtype 必须一致（`--ds.param_dtype`）。
- 排查「vLLM 生成用了旧权重」：同步线查 broadcast_to_vllm 是否被跳过；异步线查 VLLMLock 竞争（`ppo_trainer_async.py:255-259`）；partial_rollout 模式下「混权重」是**设计行为**（README.md:739）不是 bug。
- cuda_ipc 路径只在同节点有效（IPC handle 不过网络）——多机训练必走 broadcast；`get_physical_gpu_id`（`ray/utils.py:43`）的 key 语义在 `_handle_cuda_ipc`（`ppo_actor.py:445`）里消费。
- 改前向签名（forward）要同时改：`ppo_actor.py:618`、`ppo_critic.py:260`、launcher 的 execute_batch 分发、experience_maker 的 kwargs——四处是同一个协议的四半边。
- colocate_all 的 GPU 等式（`train_ppo_ray.py:58-59`）不满足时错误信息会把两边数量打出来——按它调整 `--vllm.num_engines` 或 actor GPU 数。
- `ray/__init__.py` 只导出两个函数是刻意的（`:1` 注释）：新代码若把 launcher 的类塞进这个 barrel，vLLM-only 的消费方（如 serve 线）会被迫 import deepspeed——破坏全仓 import 卫生。
