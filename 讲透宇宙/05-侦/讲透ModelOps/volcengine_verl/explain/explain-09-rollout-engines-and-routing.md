# explain-09 · rollout 引擎与路由（图谱层 12，44 文件）

## 1. 角色定位

`verl/workers/rollout/`（44 文件）是推理侧的统一入口：训练循环要生成 rollout 时，本层按 `(engine, mode)` 二元组从字符串注册表取出推理后端适配器，把请求交给 vLLM/SGLang/TensorRT-LLM 三个引擎包，并负责多副本生命周期、负载路由与权重热更新协议。层内互引 54 条，向下取图谱层 5 的设备与平台探测 32 条（本层最大外部依赖——NPU 上打 patch、CUDA 上开特性都要先问平台）、图谱层 9 配置 11 条、图谱层 3 工具 10 条；与图谱层 13 权重同步线是双向协作（本层 3 条 import 取权重传输协议、对方 3 条指回）。这一层的命题：**三个进化速度极快的推理引擎，用最薄的适配层接进同一个训练循环**——引擎版本月抛 API，所以路由与补丁全走字符串解耦。

## 2. 内部结构

**注册表**：`BaseRollout`（`verl/workers/rollout/base.py:76`）是 ABC；`_ROLLOUT_REGISTRY`（`verl/workers/rollout/base.py:140`）只有三键且全是 async 模式——`("vllm","async")` 等键的值是 FQDN 字符串（如 `verl.workers.rollout.vllm.ServerAdapter`），`get_rollout_class`（`verl/workers/rollout/base.py:147`）按需 import 解析，`verl/workers/rollout/base.py:157` 的断言先查 (rollout_name, mode) 在不在表里。`RolloutLayout`（`verl/workers/rollout/base.py:31`）描述副本的布局参数。**同步 rollout 没进注册表**——想加第四个引擎或 sync 模式，键值对都要自己补。

**三个 ServerAdapter**：vLLM 的（`verl/workers/rollout/vllm/vllm_rollout.py:51`）、SGLang 的（`verl/workers/rollout/sglang/sglang_rollout.py:70`）、TRT-LLM 的（`verl/workers/rollout/trtllm/trtllm_rollout.py:268`）。三处同名类是刻意的——注册表的 FQDN 字符串靠 `verl/workers/rollout/vllm/__init__.py` 这类包门面转发，`vllm/__init__.py` 里还有 import 副作用：`apply_npu_vllm_patches()`（`verl/workers/rollout/vllm/__init__.py:21`）在昇腾环境 import 期就打上补丁。

**路由器**：`RequestLoadBalancer`（`verl/workers/rollout/router.py:32`）是 Protocol，十个方法全是 docstring 签名无实现体；`get_status`（`verl/workers/rollout/router.py:102`）的 docstring 说返回三键、实际实现返回四键——以实现为准。默认实现 `GlobalRequestLoadBalancer`（`verl/workers/rollout/router.py:133`）双策略：常规模式 LRU 粘性＋最小在飞请求数（prefix cache 友好），`full_determinism` 模式改纯哈希取模——`server_id = list(self._servers)[hash(request_id) % len(self._servers)]`（`verl/workers/rollout/router.py:197`）；外部 YAML 可指定自定义路由器，`_resolve_router_class`（`verl/workers/rollout/router.py:345`）做字符串到类的解析，插件 YAML 必须自带 `router_class` 键且不能走 Hydra defaults 块。

**副本基类**：`RolloutReplica`（`verl/workers/rollout/replica.py:84`）抽象多副本生命周期；`prefix_cache_salt`（`verl/workers/rollout/replica.py:39`）给前缀缓存生成盐避免跨 epoch 命中脏 KV；`init_hybrid_colocated`（`verl/workers/rollout/replica.py:159`）是混合部署初始化。睡眠档位：`wake_up`（`verl/workers/rollout/replica.py:298`）与 `sleep`（`verl/workers/rollout/replica.py:302`）——注意三后端实现里 wake_up 对 HYBRID 模式抛 ValueError，睡/醒能力不对称，排布迁移只能单向。四个实现：`vLLMReplica`（`verl/workers/rollout/vllm/vllm_async_server.py:1718`，1943 行的巨型文件）、`SGLangReplica`（`verl/workers/rollout/sglang/async_sglang_server.py:1031`，1173 行）、`TRTLLMReplica`（`verl/workers/rollout/trtllm/trtllm_async_server.py:527`，673 行）、PD 分离专用的 `SGLangPDReplica`（`verl/workers/rollout/sglang/sglang_pd_replica.py:39`，229 行——1 个 prefill＋N 个 decode、允许不对称 TP、MVP 约束整副本钉单节点）。

**客户端与管理器**：`LLMServerClient`（`verl/workers/rollout/llm_server.py:43`）、`FullyAsyncLLMServerClient`（`verl/workers/rollout/llm_server.py:172`）、`LLMServerManager`（`verl/workers/rollout/llm_server.py:372`，584 行）负责和各 server 进程通信与请求转发。

**补丁族**：vLLM 侧 `vllm/patch/lora_patch.py`（263 行，劫持 `LRUCacheWorkerLoRAManager._load_adapter`）、`model_patch.py`（208 行）、`quant_patch.py`（325 行）、`npu_patch.py`（329 行，五族补丁合一——其中 sched_yield／FIA decode mask／DeepSeek-V4 权重加载三族仅 vLLM 0.30.x 生效）、`nvfp4_per_token_patch.py`（302 行）、`reload_patch.py`（188 行）、`rocm_patch.py`（122 行）；SGLang 侧重载补丁三件 `quant_refit_patch.py`（122 行）/`fp4_refit_patch.py`（158 行）/`fp8_refit_patch.py`（186 行）。工具族：`vllm/utils/bucketed_weight_transfer.py`（387 行，ZMQ 桶式权重传输协议）、`sglang/utils/delta_loader.py`（228 行，进程内稀疏 delta 加载）、`sglang/http_server_engine.py`（1030 行）。

## 3. 外部连接

- 训练线（图谱层 8）经 trainer 的 transfer_queue 与本层 ServerAdapter 对接——主入口（`verl/trainer/main_ppo.py:176` 强制 transfer_queue）的约束在这里兑现。
- 权重同步线（图谱层 13）把训练引擎导出的分片 delta 送进本层：`bucketed_weight_transfer.py` 的 ZMQ 桶式协议是两层的握手点，SGLang 侧经 `delta_loader.py` 落地。
- 图谱层 5 的设备平台探测是本层被引用最多的外部依赖（32 条）——NPU patch 的启停全靠它判断。
- workers 配置（图谱层 9）的 `RolloutConfig` 被本层消费：`prefix_cache_salt` 直接收 `RolloutConfig` 实例。
- LoRA/量化补丁与图谱层 15（融合 kernel 与量化）的工具链共用词汇——本层管推理侧重载，那层管量化配方。

## 4. 数据流

生成请求从训练循环进入 → 路由器按策略（LRU 粘性或全池哈希）选一个 server → `LLMServerClient` 转发 → 对应引擎的 async server 生成 → token 流回训练侧组 batch。多副本流：trainer 创建 N 个 `RolloutReplica` → 各自 `init_hybrid_colocated` 或独立启动 → 状态机在 wake/sleep 间迁移（混合部署下迁移受限）→ 请求按副本粒度路由。权重热更新流：训练步结束 → 权重同步引擎（图谱层 13）取分片 delta → 桶式 ZMQ 通道推给各 server → SGLang 侧 `delta_loader` 进程内稀疏应用或 vLLM 侧全量重载（LoRA 场景走 `lora_patch` 劫持的 `_load_adapter`）→ 副本报告就绪 → 路由器把流量放回。前缀缓存治理：`prefix_cache_salt` 随 epoch 换盐，旧 KV 自然失效，配合路由器的粘性策略提高帧内命中率。

## 5. 设计决策

- **注册表值用 FQDN 字符串而非类引用**：三个引擎包 import 成本高且互相冲突（vLLM 与 SGLang 的依赖树常互斥），字符串让「注册」与「加载」解耦——没被选中的引擎永远不会被 import。代价是新引擎要自己维护包门面转发。
- **路由双策略默认粘性**：LRU＋最小在飞让相邻请求落在同一 server 吃满 prefix cache；`full_determinism` 牺牲命中率换完全可复现——实验对照跑批时才值得开。
- **Protocol 定义「合同」而非「基类」**：`RequestLoadBalancer` 十方法零实现，外部引擎（如自研推理服务）实现协议即可接入，不需要继承 verl 的类——这解释了为什么插件 YAML 必须显式给 `router_class`。
- **巨型 server 文件不拆**：`vllm_async_server.py` 1943 行、`async_sglang_server.py` 1173 行仍保持单文件——server 进程内聚度高（准入屏障、睡眠档位、abort 传播、PD 腿全在一处），拆文件的收益抵不过跨文件追状态的成本。
- **补丁按引擎×主题分文件**：vllm 的 patch/ 七件按 lora/model/quant/npu/nvfp4/reload/rocm 分主题，NPU 合一而其余拆分——昇腾的改动天然跨主题（模型结构＋算子＋调度都要碰），拆了反而要互相 import。
- **PD 分离做在 Replica 子类**：`SGLangPDReplica` 只 229 行就撑起 prefill/decode 分离——把「1P＋ND 副本组」当一种新的副本类型而非新引擎，路由与权重协议全部复用。

## 6. 新人提示

1. 加新推理后端的三件套：`base.py` 注册表加键（FQDN 字符串）→ 包 `__init__.py` 做门面转发 → 写自己的 `ServerAdapter`（参考 `verl/workers/rollout/sglang/sglang_rollout.py:70` 的最小实现）。sync 模式当前没有注册表先例，要同时动 `get_rollout_class`。
2. 排「请求路由不均」先看两件事：路由器是不是 `full_determinism`（哈希取模对短 id 分布敏感）、LRU 粘性窗口内副本有没有 sleep/wake 抖动——`verl/workers/rollout/replica.py:302` 的 sleep 不会迁移在飞请求。
3. `get_status` 的键数以实现为准（docstring 三键实返四键，`verl/workers/rollout/router.py:102`）——监控面板按 docstring 写会漏一个键。
4. 权重不生效的经典三查：桶式传输的 ZMQ 端点通不通、SGLang `delta_loader` 是否报了应用成功、LoRA 场景是否走了 `vllm/patch/lora_patch.py` 劫持的路径（原版 `_load_adapter` 不会同步 delta）。
5. NPU 环境的 rollout 行为异常先确认 `apply_npu_vllm_patches()` 是否执行——它是 import 副作用（`verl/workers/rollout/vllm/__init__.py:21`），绕过包门面直接 import 子模块会跳过补丁。
6. PD 分离排障记住不对称性：`SGLangPDReplica` 允许 P 腿与 D 腿不同 TP，但 MVP 要求整副本在单节点内——跨节点 PD 要等后续版本。
7. 前缀缓存命中率突降先查 `prefix_cache_salt` 是否换盐（`verl/workers/rollout/replica.py:39`）——这是刻意设计不是 bug。
