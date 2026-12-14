# explain-12 · 融合 kernel、量化与运维脚本（图谱层 15＋16，46 文件）

## 1. 角色定位

本篇合并图谱最后两层。层 15（26 文件）在 `verl/workers/kernel/` 与 `verl/workers/qat/`：前者是严格模型无关的融合线性交叉熵（LCE）kernel 三后端分发器——logits 不物化、直接从 hidden 算交叉熵，是百 B 模型训练的显存生命线；后者是量化感知训练（QAT）工具集。层内互引 23 条，被层 11 Megatron 系 5 条 import（融合前向与 real_nvfp4 链）、层 9 配置 2 条（`resolve_fused_kernel_backend` 在 `verl/workers/config/model.py:57`）、层 12 rollout 2 条（权重量化器分发）消费。层 16（20 文件）是 `verl/workers/engine_workers.py`（trainer 与引擎的接缝）加 `scripts/` 下 18 个运维件，向下散取层 3 工具 14 条、层 2 协议 10 条、层 5 分布式 6 条、层 8 训练线 5 条。两层的共同命题：**把「性能关键路径的数学」与「人的运维动作」从训练主干里剥离**。

## 2. 内部结构

**LCE 分发器**：`linear_cross_entropy`（`verl/workers/kernel/linear_cross_entropy/__init__.py:56`）按 impl_backend（默认 "triton"，`verl/workers/kernel/linear_cross_entropy/__init__.py:66`）分发到三后端，不认识的后端在 `verl/workers/kernel/linear_cross_entropy/__init__.py:185` 报错并列出合法值。liger 的容量预配置走 `configure_liger_flsce`（`verl/workers/kernel/linear_cross_entropy/__init__.py:25`，内部 lazy import）。「严格模型无关」是写进消费方注释的纪律——`verl/workers/engine/fused_lm_head.py:17` 明文钉住这条边界。

**三后端同构**：triton（门面 `LinearCrossEntropy` autograd.Function 在 `verl/workers/kernel/linear_cross_entropy/triton/lce_kernel.py:51`，`_get_backend_kernels` 在 `verl/workers/kernel/linear_cross_entropy/triton/lce_kernel.py:28` 按 device_type 选 cuda/asc 变体——`lce_cuda.py` 2006 行、`lce_asc.py` 1492 行）、tilelang（同构三件 525＋1460＋1234 行）、liger（`verl/workers/kernel/linear_cross_entropy/liger/lce_kernel.py:110` 的 thin wrapper，运行时守卫 `_require_liger_runtime` 在 `verl/workers/kernel/linear_cross_entropy/liger/lce_kernel.py:29`，配置入口 `configure_liger_flsce` 在 `verl/workers/kernel/linear_cross_entropy/liger/lce_kernel.py:59`）。README（`verl/workers/kernel/README.md`）给三硬件（SM90/SM100、昇腾 910/950、MI355X）统一基准口径，Eager 基线还区分了 FSDP（TP=1）与 Megatron（TP=4）两条生产路径。

**QAT 工具集**：`quant_config.py` 是量化方案表——`MOE_TARGET`（`verl/workers/qat/quant_config.py:41`）用 `re:` 正则圈 MoE 专家；`DEFAULT_IGNORE`（`verl/workers/qat/quant_config.py:73`）全部是 re: 形态（注释 `verl/workers/qat/quant_config.py:71` 钉明原因：vLLM 的 WeightsMapper 会改写普通点名，正则才活得下来）；`_scheme_for_preset`（`verl/workers/qat/quant_config.py:117`）解析预设——**MXFP4 是 verl 私有组合**「MXFP4 权重＋动态 MXFP8 输入」，不是上游 W4A4 预设（`verl/workers/qat/quant_config.py:49` 注释原文）。`modelopt.py`（444 行）注册 ModelOpt 量化后端（`verl/workers/qat/modelopt.py:29` 的 `register_quant_backend`），内含五个 FakeQuant autograd 节点（fp8／mxfp4／分组 fp8／分组 mxfp4／nvfp4，首见 `verl/workers/qat/modelopt.py:39`）并做五次 `register_quant_backend` 注册；`compressed_tensors.py`（583 行）的 `CompressedTensorsWeightQuantizer`（`verl/workers/qat/compressed_tensors.py:214`）做权重压缩伪量化；kernel 子包按 fp8（`verl/workers/qat/kernel/fp8.py:66` 的 `fp8_grouped_fake_quant`、`verl/workers/qat/kernel/fp8.py:124` 的 `fp8_quant`）/fp4/nvfp4（纯 triton e2m1 编解码族，`verl/workers/qat/kernel/nvfp4.py:46` 起）——fp8 与 fp4 各三件（通用＋cuda＋asc），加 nvfp4 一件，共七个文件。低精度层选择器 `bf16_layers_at_start_end`（`verl/workers/qat/low_precision.py:36`）与 `real_nvfp4_enabled`（`verl/workers/qat/low_precision.py:59`）是消费最广的两个小函数。

**engine_workers 接缝**：`TrainingWorker`（`verl/workers/engine_workers.py:111`）是 v1 训练线的 worker 骨架（混合 Worker＋DistProfilerExtension），`ActorRolloutRefWorker`（`verl/workers/engine_workers.py:490`）与 `DetachActorWorker`（`verl/workers/engine_workers.py:947`）覆盖 actor/ref 组合与分离部署；顶层第 59 行就 import QAT 的两个选择器（`verl/workers/engine_workers.py:59`）——量化决策在 worker 构造期就介入。`engine_workers_tinker.py`（205 行）是全仓零消费方的 Tinker 实验面。

**运维脚本**：配置展平链——`scripts/generate_trainer_config.sh` 的 CONFIG_SPECS 四条（`scripts/generate_trainer_config.sh:7` 起，每条三栏 `配置名:产出文件:配置参数`，首条参数为空）分别生成默认/megatron/veomni/torchtitan 四份 `_generated_ppo_*` 快照，每份头部写明「Do not modify this file directly」，实际展开由 `print_cfg.py` 完成。LoRA 合并脚本有上游真 bug：`scripts/megatron_merge_lora.py:58` 的 `self.actor.to(device="device", ...)` 把字面量字符串 "device" 当设备名传——param offload 开启时 MegatronEngine.to 的断言必失败。检视工具 `rollout_viewer.py`（565 行）是 Textual TUI（`scripts/rollout_viewer.py:129` 的 `JsonLineViewer(App)`，命令入口 `scripts/rollout_viewer.py:555`，版本钉 textual==0.52.1）；另有检查点布局迁移（248 行）、HF→mcore 转换（121 行）、VeOmni MoE 合并/拆分（`scripts/veomni/moe_merge.py` 121 行＋`scripts/veomni/moe_split.py` 96 行）、两个 NPU 安装脚本等。

## 3. 外部连接

- 层 11 Megatron 系 5 条 import 消费 LCE：融合前向 `verl/workers/engine/megatron/models/model_forward_fused.py:52` 直接 import 分发器，real_nvfp4 链取 QAT 的校验工具。
- 层 10 FSDP 系经 `verl/workers/engine/fused_lm_head.py:358` lazy import 分发器——融合 LM 头把 logits 计算整体让渡给 kernel 层。
- 层 9 配置的 `resolve_fused_kernel_backend`（`verl/workers/config/model.py:57`）把用户配置解析成三后端之一，是 kernel 选择的唯一正门。
- 层 12 rollout 2 条：推理侧权重加载时按量化方案分发量化器（DEFAULT_IGNORE 的正则形态就是为 vLLM 改写行为设计的）。
- 层 16 的 worker 是层 8 四个 trainer 文件的直接依赖：`verl/trainer/sft_trainer_ray.py:43`（TrainingWorker）与 `verl/trainer/ppo/v1/trainer_separate_async.py:33`（DetachActorWorker）只是两例。
- `scripts/generate_trainer_config.sh` 生成的四份快照落回层 7 Hydra 配置目录——生成物与手写配置同层共存，靠头部注释区分。

## 4. 数据流

融合 LCE 流：前向 hidden（TP 分片的 weight）→ 分发器选后端 → kernel 内完成 hidden×Wᵀ 与交叉熵/熵/topk logprob 的融合计算（logits 不落显存）→ 输出 fp32 的 logprob/entropy。反向在 TP 下产生 rank 本地部分和——docstring 钉明 hidden 梯度必须由调用方 all-reduce（liger 后端例外，`verl/workers/kernel/linear_cross_entropy/__init__.py:95` 一带）。QAT 流：训练配置带量化预设 → `resolve_fused_kernel_backend`/`_scheme_for_preset` 解析 → worker 构造期 `bf16_layers_at_start_end` 决定首尾保持 bf16 的层数 → 前向路径上 FakeQuant 节点按方案伪量化（fp8/fp4/nvfp4 kernel）→ 权重导出时 `CompressedTensorsWeightQuantizer` 按同一方案表压缩 → 推理侧（层 12）用同一套正则点名加载。运维流：改了 Hydra 配置源 → 跑 generate_trainer_config.sh 刷新四份快照（diff 即配置漂移检测）→ 训练完成后按引擎选 megatron_merge_lora/converter_hf_to_mcore/moe_merge 处理产物 → rollout_viewer 离线检视轨迹。

## 5. 设计决策

- **「严格模型无关」是契约不是风格**：kernel 层不 import 任何模型定义，消费方注释（`verl/workers/engine/fused_lm_head.py:17`）把这条写成显式约束——一旦 kernel 认识 Qwen，三后端×两设备就要乘模型数，维护面爆炸。
- **私有量化组合敢与上游分叉**：MXFP4 语义故意偏离上游 W4A4（`verl/workers/qat/quant_config.py:49` 注释直说 deliberately）——W4A4 输入也 4bit 在 RL 训练里不稳，verl 保输入 MXFP8 动态量化；命名借上游但语义自立门户，读上游文档时不能直接套用。
- **正则点名是对抗性设计**：DEFAULT_IGNORE 全用 re: 前缀不是洁癖——vLLM WeightsMapper 会重写普通点分名字，正则是唯一能在重写后仍命中的形态；给新模型加豁免层照抄 re: 形式。
- **TP 梯度语义交给调用方**：三后端里两个都只出部分和、把 all-reduce 留给上层——kernel 保持薄，Megatron/FSDP 各自的通信编排不被 kernel 越俎代庖；代价是每个新调用点都要记得这件事（docstring 已警告）。
- **运维脚本与生成物分离**：四份 `_generated_ppo_*` 快照是「可再生的参考物」，头部注释＋专用生成脚本构成自洽回路——手改快照会在下次生成时被无声覆盖。
- **Tinker 实验面留着不删**：`engine_workers_tinker.py` 零消费方仍进主干——实验线的存档价值大于洁癖，与层 14 的 experimental/ 同一哲学。

## 6. 新人提示

1. 新增融合 kernel 消费点三查：后端是否支持你需要的 reduction/topk 组合（分发器 docstring 列了各后端能力差异）；TP 下 hidden 梯度谁 all-reduce（除 liger 都要自己来，`verl/workers/kernel/linear_cross_entropy/__init__.py:95`）；device_type 是否有对应变体（cuda/asc 各有实现文件）。
2. LoRA 合并脚本开 param offload 必炸：`scripts/megatron_merge_lora.py:58` 的 device="device" 字面量 bug 还在——用前先改脚本或关掉 offload。
3. 量化预设对不上上游文档是正常的：先查 `verl/workers/qat/quant_config.py:117` 的 `_scheme_for_preset` 实际产出（尤其 MXFP4 是权重 4bit＋输入 fp8 组合），再对照 compressed_tensors 的压缩行为。
4. 给新模型写量化豁免清单：模仿 `verl/workers/qat/quant_config.py:73` 的 DEFAULT_IGNORE——全 re: 正则、锚定层类型而非模块实例名，否则 vLLM 改写后失效。
5. 改 Hydra 配置后记得重新生成快照：`scripts/generate_trainer_config.sh` 一条命令刷四份，PR 里带上快照 diff 让审阅者直接看到配置语义变化。
6. 轨迹调试用 TUI：`scripts/rollout_viewer.py` 支持 JSONL 逐行高亮检视（钉死 textual==0.52.1，装新版本会 ImportError，`scripts/rollout_viewer.py:48`）。
7. 昇腾问题两条线分流：kernel 层看 `*_asc.py` 变体（triton/lce_asc.py 与 tilelang/lce_asc.py 是两套独立实现），环境层看 `scripts/install_*_npu.sh`——「算得慢」查前者，「装不上」查后者。
