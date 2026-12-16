# 02 ops.py：1370 行 43 算子分派中枢

## 角色定位

src/tilegym/ops/ops.py（1370 行）是全项目对外算子面——42 个 `@dispatch` 装饰的公开算子加 1 个不经分派的 get_fused_swiglu_module（ops.py:113），共 43 个公开算子。它只做三件事：定义算子签名与 docstring、经 dispatch() 把调用路由到当前后端注册表实现（dispatcher 机制见 01 篇）、在被装饰位置放 NotImplementedError 默认桩。测试（tests/ops/ 45 件）、基准（tests/benchmark/ 21 个 bench_*）与 transformers monkey-patch（monkey_patch.py）全消费这一入口——**改这里的签名等于改全仓 API**。

## 内部结构（带行号）

文件按算子族线性排布，每族一个或多个 @dispatch 块：

- **RoPE 双式**：get_apply_rope_func（ops.py:27，按 model 名返回布局变体，支持 llama/qwen2/qwen3_5/deepseek）与 apply_rope_base（ops.py:44，(B,H,S,D) 张量+partial_rotary_factor 部分旋转，ops.py:56-72），两者 fallback_backend="triton"。
- **SwiGLU 三态**：get_swiglu_module（ops.py:81，返回 nn.Module 类）、get_swiglu（ops.py:96，函数式 SiLU(a)*b）、get_fused_swiglu_module（ops.py:113，唯一不分派者——内部 PartiallyFusedSwiGLUMLP 自带后端分发，ops.py:129 直接 import fused_mlp）。
- **归一化三式**：rms_norm（ops.py:134）、layer_norm_legacy（ops.py:247）、persistent_layer_norm（ops.py:278）。
- **注意力族**（本仓最深的线）：fmha_variant（ops.py:313，fallback triton）、fmha_varlen（ops.py:357，变长序列）、fmha（ops.py:423）、fmha_decode（ops.py:456）；MLA 三式 mla/mla_decoding/mla_decoding_split_kv（ops.py:484/519/551）+sparse_mla（ops.py:581）；gemma_attention 及其 decode（ops.py:773/791）；attention_sink 及其 decode（ops.py:995/1041）；滑窗 swa_attention（ops.py:1244）。
- **GEMM 族**：matmul（ops.py:891）、w8a8_block_fp8_matmul（ops.py:920，权重 8bit 块量化）、group_gemm（ops.py:963）、bmm（ops.py:1092）、transpose（ops.py:1119）、splitk_reduce（ops.py:633，被多家 decode 算子复用的 LSE 归并）。
- **MoE 与融合**：moe_actgrad_bwd（ops.py:820）、fused_linear_cross_entropy（ops.py:739）、linear_gluact_linear（ops.py:1140）。
- **线性注意力**：recurrent_gated_delta_rule（ops.py:1181）与 chunk_gated_delta_rule（ops.py:1213）。
- **量化与 SSM**：nvfp4_quantize（ops.py:1285）；mamba2 前后向（ops.py:1326/1346）——注意其 fallback_backend="cutile"：mamba2 只有 cuTile 一套实现，fallback 指向自己实现里的检查路径，语义是「别的后端调用时明确失败」而非静默换路。

同包配套：activation.py（gelu/relu 等接口）、fused_mlp.py（PartiallyFusedSwiGLUMLP）、attn_interface.py/moe_interface.py（签名稳定接口，monkey_patch 消费）。ops/__init__.py 是注册的触发器：按 is_backend_available 条件导入 cutile（失败降 None 仅告警，ops/__init__.py:21-30）、triton（try-import，ops/__init__.py:33-40）、tilecpp（ops/__init__.py:43-44）、cutile_rs（失败时还会从 selector._AVAILABLE_BACKENDS discard 自己保持全局态同步，ops/__init__.py:47-58），最后 `from .ops import *` re-export 全部算子。

## 外部连接

上游三条消费线：①tests/ops/ 逐算子对照测试（如 test_mamba2.py 九组形状档+torch 参考）经 tilegym.ops.* 调用；②tests/benchmark/ 21 个 bench_* 脚本对同入口测性能；③transformers/monkey_patch.py 的 apply_tilegym_kernel_to_*（monkey_patch.py:25-556 十一族模型）把模型内 RoPE/RMSNorm/SwiGLU/Attention/MoE 换成 tilegym.ops 版本。下游是 dispatcher._REGISTRY：每个 @dispatch 名字对应 cutile/tilecpp/cutile-rs/triton 各后端的 register_impl 条目。backends 覆盖查询用 get_available_backends_for_op（dispatcher.py:144）——ops/__init__.py 的条件导入决定了「环境里没装的后端根本不注册」。

## 数据流

静态侧：import tilegym → ops/__init__.py 条件加载四后端子包 → 各子包模块执行 @register_impl 填表 → `from .ops import *` 把 43 算子挂上命名空间。动态侧一次调用：`tilegym.ops.mla(q,k,v,...)`（ops.py:484）→ dispatch wrapper 查 kwargs backend= →get_current_backend() →_REGISTRY["mla"][backend] →命中执行；未命中退该算子声明的 fallback_backend（注意力类多退 triton/pytorch，mamba2 类退 cutile 即报错路径）。实验时 `tilegym.ops.matmul(a,b,backend="tilecpp")` 可绕过全局态做单算子对照（dispatcher.py:76-79）。

## 设计决策

①**门面全知**：ops.py 把 43 算子集中一处而非按族拆包，牺牲文件长度换取「一眼看全算子面」——新人 grep 一个算子名就能看到签名、语义与 fallback 策略。②**fallback 按算子声明**：注意力族退 triton（transformers 生态默认在）、mamba2 退 cutile（只有一套真实现），退路是算子属性而非全局配置，这让「后端矩阵」可以渐进填格。③**默认桩 NotImplementedError 而非纯 torch 实现**：桩保证「没实现就大声失败」，防止测试在不知情时跑了一条从未验证的 torch 路径——对照实现必须显式注册为 "pytorch" 后端。④**get_fused_swiglu_module 的例外**：融合 MLP 需要整模块替换（多层线性+激活），函数级 dispatch 粒度不适用，故独立设计（ops.py:113-131）。

## 新人提示

加新算子的完整清单见 skills/tilegym-adding-cutile-kernel/SKILL.md；最小路径：ops.py 加 @dispatch 签名+桩 → cutile 子包写实现并 @register_impl → cutile/__init__.py 导入触发注册 → tests/ops/ 补 test_op+test_perf 双档 → tests/benchmark/ 补 bench。排查「算子走了哪个后端」先开 DISABLE_FALLBACK=1（dispatcher.py:25）让降级现形。读 ops.py 时对照 ops/cutile/__init__.py:10-60 的导入清单——那就是「哪些算子有 cutile 实现」的权威名单，比猜快得多。layer_norm_legacy（ops.py:247）这类带 legacy 后缀的算子是旧布局兼容线，新代码别用。
