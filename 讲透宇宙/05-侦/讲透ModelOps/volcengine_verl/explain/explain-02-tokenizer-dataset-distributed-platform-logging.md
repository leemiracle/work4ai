# explain-02 · 分词器与数据集＋分布式、平台抽象与日志（图谱层 4＋5，35 文件）

## 1. 角色定位

这两层是 verl 的数据入口与运行环境抽象：图谱层 4（15 文件）负责把 parquet 数据集变成训练可用的批——`RLHFDataset`（`verl/utils/dataset/rl_dataset.py:72`）、`RMDataset`（`verl/utils/dataset/rm_dataset.py:40`）、多轮 SFT 渲染与分词器封装；图谱层 5（20 文件）负责设备判定、进程组、跨芯片平台抽象与日志——`verl/utils/distributed/`、`verl/plugin/platform/`、`verl/utils/logger/`。与图谱层 3 并列为全仓被依赖最重的两层：图谱层 5 被其余 12 层共 140 条 imports 指向（rollout 线 32 条最多），层内互引 23 条；图谱层 4 层内互引 15 条、另取层 3 工具 8 条。

## 2. 内部结构

**数据集**：`RLHFDataset` 是 RL 训练主数据集，`split`（`verl/utils/dataset/rl_dataset.py:514`）不能整除时丢弃余数并 warning（非报错），且每片都经 `__init__` 完整重跑下载与读入过滤——多卡切分对不上数先怀疑这里。断点恢复契约在 `verl/utils/dataset/dataloader.py:38` 的 `StatefulPromptDataLoader`（Protocol，`state_dict`/`load_state_dict` 两方法）：实施数据加载器按 duck-typing 实现该契约即可被训练器保存恢复，不必继承。多轮对话逐轮独立渲染在 `verl/utils/dataset/multiturn_sft_dataset.py:72` 的 `MultiTurnSFTDataset`——sanity check 用 `torch.equal` 比对整串渲染，不等时可降级 warning（报错文案点名 Qwen Thinking 系列给末轮加 think 标签的场景）。

**分词器**：`verl/utils/tokenizer/tokenizer.py:152` 的 `hf_tokenizer` 带 eos/pad 修正（对 gemma-2-2b-it 做的是 eos 修正、钉 `<end_of_turn>`，非 pad）。系统提示与轮分隔符的初始化是「渲染两次求差」技巧：`verl/utils/tokenizer/chat_template.py:13` 用一条空 user 消息与两条的长度差切片得到 system prompt；`verl/utils/tokenizer/chat_template.py:42` 取空正文与非空正文两次渲染的最长公共尾部段再剥收尾 eos 得到 turn separator——都不依赖分词器能力探测。多模态位置编码在 `verl/utils/dataset/vision_utils.py:134` 的 `get_rope_index`。

**分布式与平台**：`verl/utils/distributed/device.py` 是 `verl.plugin.platform` 的向后兼容门面（`verl/utils/distributed/device.py:27` 直接 `from verl.plugin.platform import get_platform`），全仓 80+ 消费点。平台抽象核心 `PlatformBase`（`verl/plugin/platform/platform_base.py:20`）以 34 方法契约（22 abstract＋12 default）拉平三内置平台：`PlatformCUDA` 注册名 `nvidia`（`verl/plugin/platform/platform_cuda.py:18`；探测方法 `is_platform_available` 在 `verl/plugin/platform/platform_cuda.py:41`）、`PlatformNPU` 注册名 `huawei`（`verl/plugin/platform/platform_npu.py:37`）、`PlatformROCm` 注册名 `amd`（`verl/plugin/platform/platform_rocm.py:20`；继承 CUDA 版仅覆写 4 方法、device_name 刻意留 `cuda` 走 hipify）；单例管理 `get_platform`（`verl/plugin/platform/platform_manager.py:140`）全仓 162 行提到 `get_platform`（主代码加 `scripts/` 60 行）。决定性工具链：`enable_full_determinism`（`verl/utils/distributed/determinism.py:31`，写 6 个环境变量并 setdefault 第 7 个 `VERL_DISABLE_FLASH_ATTN_CE=1`，因 flash-attn Triton CE 归约不吃官方开关）与 `enable_batch_invariance`（`verl/utils/distributed/determinism.py:65`）。网络小件在 `verl/utils/distributed/net_utils.py:73` 的 `get_free_port`（绑 0 端口由内核分配，`with_alive_sock=True` 时保持占用做端口预约防 NCCL/uvicorn 绑定前被抢）。Ray 侧 `auto_await`（`verl/utils/distributed/ray_utils.py:100`）让协程函数三种调用形态都安全，`NCCLIDStore`（`verl/utils/distributed/ray_utils.py:158`）是存 NCCL id 的微型 actor。

**日志**：`verl/utils/logger/tracking.py:40` 的 `Tracking` 聚合 wandb/mlflow 等多种后端（mlflow 初始化 3 次睡 5s 降级而 log 3 次不睡，防阻塞训练步）；rollout 追踪 `rollout_trace_op`（`verl/utils/logger/rollout_trace.py:364`）支持 weave/mlflow 两后端；指标聚合 `verl/utils/logger/metric.py:25` 的 `reduce_metrics` 与 `Metric` 类（`verl/utils/logger/metric.py:72`）。

## 3. 外部连接

- 图谱层 4 被图谱层 8 训练线 9 条、图谱层 10／12／14 各 4 条 import；`rl_dataset.py` 另有一条指向图谱层 14 的 tool_registry（agent loop 数据侧挂钩）。
- 图谱层 5 是 rollout 线最大依赖（32 条）；训练线 19 条、引擎线（图谱层 10／11）各 10–16 条、权重线（图谱层 13）16 条。
- checkpoint_engine 各引擎的 zmq/会合点选口公共依赖是 `get_free_port`（含 `is_valid_ipv6_address` 的变体校验，`verl/utils/distributed/net_utils.py:65`）。
- `verl/plugin/platform/__init__.py` 重导出 PlatformBase/PlatformRegistry/get_platform/set_platform——single_controller、trainer、rollout replica、profiler 全从这里取 `get_platform`。

## 4. 数据流

数据侧：parquet → `RLHFDataset.__init__` 下载过滤 → 分词（chat template 渲染，多轮由 `MultiTurnSFTDataset` 逐轮 `apply_chat_template` 再拼接）→ `SFTTensorCollator.collate_variable_batch`（`verl/utils/dataset/dataset_utils.py:52`）组批 → trainer。RM 数据集读入阶段只抽三列不分词（分词延迟到 `__getitem__`），`_pad_to_length` 用 0 补齐而非 pad_token_id，返回字典仅 input_ids/attention_mask 两键。环境侧：训练启动时 `initialize_global_process_group_ray`（`verl/utils/distributed/distributed.py:89`）拉起进程组（假设 Ray 下 LOCAL_RANK 恒 0）；昇腾上 `set_numa_affinity`（`verl/utils/distributed/distributed.py:36`）直接 return（注释留待 e2e_ascend 镜像补 libnuma）。日志流：训练指标经 `reduce_metrics` 归约 → `Tracking` 按后端分发；rollout 轨迹经 `rollout_trace_op` 包装（token2text 只在 async 包装器生效）。

## 5. 设计决策

- **平台探测的诚实失败**：`verl/plugin/platform/platform_cuda.py:41` 的 `is_platform_available` 在找不到 `nvidia-smi` 时实际返回 False（`verl/plugin/platform/platform_cuda.py:66-67`）——注释（`verl/plugin/platform/platform_cuda.py:51`）声称「torch.cuda 构建可作充分证据」与实现相反；ROCm 版（`verl/plugin/platform/platform_rocm.py:56`）才返回 True。跨平台写探测逻辑时以代码为准。
- **Protocol 而非基类**：数据加载器契约用 `typing.Protocol`（`verl/utils/dataset/dataloader.py:38`），实现方零耦合——代价是拼错方法名要到运行期才暴露。
- **注册名用厂商名**：三内置平台以 `nvidia`/`huawei`/`amd` 注册，`PlatformRegistry` docstring（`verl/plugin/platform/platform_manager.py:32`）示例却写 `cuda`/`npu`——照 docstring 抄注册名会查无此类。
- **get_rope_index 的维度坑**：docstring 约定 `input_ids` 为去 batch 维的 1D 张量，但无 grid 且无 attention_mask 的分支仍按 `input_ids.shape[1]` 取值（2D 上游复制遗留），1D 输入必 `IndexError`——上游真 bug。
- **组批并集陷阱**：`collate_variable_batch`（`verl/utils/dataset/dataset_utils.py:52`）对样本键取并集后直接用首样本判型，某键仅存在于后续样本时 `KeyError`。
- **决定性优先于性能**：`enable_batch_invariance` 调 vLLM `init_batch_invariance()` 后立即恢复原 `torch.bmm`（vLLM 0.29-0.31 会换成无 autograd 的 kernel launch），并回滚其写入的 NCCL profile 环境变量再回写 `BATCH_INVARIANT_ENV` 防节流训练通信器——环境变量级的借与还都要成对。

## 6. 新人提示

1. 多卡数据对不上先查 `RLHFDataset.split`（`verl/utils/dataset/rl_dataset.py:514`）的丢余数行为——告警在日志里，不抛错。
2. 想知道「我在什么硬件上」一律用 `get_platform()`（`verl/plugin/platform/platform_manager.py:140`）而不是自己探测；device.py 只是门面。
3. 追踪后端初始化失败是降级而非报错（`Tracking` 逐后端 try），日志缺数据先查后端是否被静默降级。
4. 视觉模型的 rope index 调试，先确认输入维度与是否有 grid/attention_mask，避开 `get_rope_index`（`verl/utils/dataset/vision_utils.py:134`）的 1D 分支雷区。
5. 写自定义数据加载器实现断点恢复，按 `verl/utils/dataset/dataloader.py:38` 的两方法契约来即可，加载器构造助手用 `getattr` 探测（`verl/utils/dataset/dataloader.py:171`）而非 isinstance 判断。
