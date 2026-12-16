# 讲透 Stable-Diffusion-WebUI-TensorRT（NVIDIA）

> NVIDIA SD-WebUI-TRT——**A1111 的 TensorRT 加速扩展**：五层插件（datastructures SD 版本枚举+ModelConfig →exporter `@swap_sdpa` 导出流水线 →model_helper UNet 动态批 →utilities optimum 改造基座）+model_manager 引擎注册表（cc 算力一级键）+ui_trt 编排+LoRA refit 权重合并+三个 Windows timing cache（11.2/12.0/11.7MB）。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**44n/88e/5 层/8 步 tour**，双 validate 0/0，fingerprints 14@b75f5604 |
| README（自含微仓口径） | ✅ 2026-11-17 | 本文件（14 文件微仓，NvPipe 先例） |

## 甄别精选（源码级实证）

1. **`trt_max_batch` 滑杆初值误用 `bs_min`**（ui_trt L457）
2. **install.py 钉 TensorRT 9.0.1.post11.dev4 pre-release 且 import 即执行**（launch 约定）
3. `ProfilePrests`/`diable_*` 上游拼写原样保留；"get_valid_models 无调用方"经 scripts/trt.py L152 证伪改写（worker 自纠）
4. exporter `@swap_sdpa` 装饰器临时摘掉 F.scaled_dot_product_attention 再导出；utilities 头部保留 HF optimum 溯源
5. ui_trt:647 运行时 open info.md（文档=代码依赖）；三 timing cache 为 ptrt magic 二进制（体积 ls 实测修正）

## 分层速览（5 层，14 文件节点）

治理文档(2) → 插件核心四层(4) → 引擎管理+UI(3) → 推理侧脚本(2) → 策略计时缓存(3)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 三连 IX）*
