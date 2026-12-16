# 01 · gaussian_diffusion.py — 扩散数学引擎

## 角色定位
`shap_e/diffusion/gaussian_diffusion.py` 是全仓最大的单文件之一（1143 行），从 OpenAI improved-diffusion 整体移植而来，承担 Shap-E 第二阶段（latent 扩散）的全部数学：噪声调度、前向加噪、反向去噪、训练损失与似然计算。它不关心 latent 的语义——对它而言 latent 只是一个形状为 `(batch, 1024*1024)` 的张量。整个仓的「扩散」二字，实现都在这一份文件里，`diffusion/` 包的另外两个文件（k_diffusion.py/sample.py）只是它的采样器外壳与 API 包装。

## 内部结构
文件分四段：
- **工厂与调度**（前 174 行）：`diffusion_from_config`(:14) 从 YAML dict 建 SpacedDiffusion 实例——notebook 里 `load_config("diffusion")` 后第一个调用的函数；`get_beta_schedule`(:45) 支持 linear/cosine（`betas_for_alpha_bar` 的余弦形态）等调度族；`space_timesteps` 把连续时间步重采样成离散子集。
- **GaussianDiffusion 主体**（:175-1003）：`q_sample` 前向加噪、`p_mean_variance`/`p_sample` 反向单步、`p_sample_loop`(:499) DDPM 全循环、`ddim_sample`(:598)/`ddim_sample_loop`(:686) DDIM 变体、`training_losses`(:810) 训练损失（含 L1/L2 与 discretized_gaussian_log_likelihood 的 vb 项）、normal_kl/discretized_gaussian_log_likelihood 两个数学工具函数。
- **SpacedDiffusion**（:1004 起）：子类，把整数时间步映射到重采样后的 timestep 序列，是 diffusion_from_config 实际返回的类。
- **辅助**：`_WrappedModel`/`_extract_into_tensor` 等内部工具。

## 外部连接
上游消费它的有三人：`diffusion/sample.py:31 sample_latents`（推理走 `p_sample_loop` 或转交 Karras）、`k_diffusion.py` 的 `GaussianToKarrasDenoiser`（把 GaussianDiffusion 的模型适配进 Karras σ 域）、训练侧 `training_losses`。它输出的 samples 唯一去处是 `ChannelsDecoder`——latent 不再回到本文件。依赖侧只有 torch 与 AttrDict（util/collections.py:8），零仓内向下耦合。

## 数据流
训练时：`x_start`（warp 后的 latent）→ `q_sample` 加噪得 `x_t` → model 预测 eps → `training_losses` 算 MSE（预测目标由 `learn_sigma` 决定 eps 或 x0，learn_sigma=True 时输出翻倍通道预测方差）。推理时：纯噪声起手 → `p_sample_loop` 循环调 `p_sample`（每步一次模型前向+重参数化采样）→ 干净 latent。DDPM 与 DDIM 的差别在 `p_sample` 是否引入随机性。

## 设计决策
（1）**移植而非重写**：文件头注释明示来自 improved-diffusion，意味着 Shap-E 的扩散超参、损失形式与 GLIDE/Point-E 完全同构——跨项目迁移实验成本极低，也继承了 improved-diffusion 的全部已知行为。
（2）**learn_sigma 双通道**：预测方差是 OpenAI 系扩散标配，配合 `SplitVectorDiffusion`（latent_diffusion.py:7）断言输出通道翻倍——eps 与 var 各占一半，这个契约横跨 diffusion 与 generation 两包。
（3）**采样器不在本文件**：Karras/Heun/DPM 等现代采样器全部放 k_diffusion.py，本文件只保留 DDPM/DDIM 经典对——新旧两代采样体系解耦，`sample_latents` 的 `use_karras` 开关分流。

## 新人提示
读这份文件建议自底向上：先看 `normal_kl` 与 `_extract_into_tensor`（10 行内的小工具），再看 `q_sample`（一行：`sqrt(alpha_bar)*x0 + sqrt(1-alpha_bar)*noise`），最后啃 `p_mean_variance`（反向过程的核心，注意 clip_denoised 对 x0 的钳制）。调试时直接用 `diffusion_from_config(load_config("diffusion"))` 建实例打 `timestep_map` 看 SpacedDiffusion 的重采样结果。**注意 Shap-E 仓不含训练脚本**，`training_losses` 的真实调用方在 OpenAI 内部——本仓视角下它是「文档化代码」。
