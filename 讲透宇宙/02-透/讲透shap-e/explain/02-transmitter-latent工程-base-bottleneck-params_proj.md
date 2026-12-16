# 02 · transmitter 三件套 — 契约(base)与 latent 工程(bottleneck/params_proj)

## 角色定位
`shap_e/models/transmitter/` 是 Shap-E 论文第一阶段「3D 资产↔latent」的全部实现，其中三个文件构成骨架：`base.py` 定义类型契约与组合体，`bottleneck.py` 负责 latent 的数值整形，`params_proj.py` 负责 latent→模型参数的投影。三者合起来回答一个问题：**如何把一个 3D 世界压成一个向量数组，并且让这个向量数组能被扩散模型建模、又能还原回 3D 模型**。`channels_encoder.py`（另见第 3 篇）是实现主体，本篇三文件是它的契约与两端。

## 内部结构
**base.py**（约 200 行）：`Encoder`(:14)→`VectorEncoder`(:32)→`ChannelsEncoder`(:82) 三级抽象——Vector 输出单向量 latent，Channels 输出 latent 通道数组（Shap-E 的实际选择）；`Transmitter`(:131) 组合 encoder+bottleneck+warp，其 `forward` 只有两行：`encode_to_bottleneck` 后 `bottleneck_to_params`（transmitter/base.py:58-59）；解码侧 `VectorDecoder`(:145)/`ChannelsDecoder`(:176) 对称。
**bottleneck.py**：`LatentWarp`(:23) 抽象 warp/unwarp 双向映射；`Tan2LatentWarp`(:47) 实现 `warp = tan(tan(x)*c1)/scale`、`unwarp = arctan(arctan(x*scale)/c1)`（scale 由 `np.tan(np.tan(1.0)*coeff1)` 归一化）；`LatentBottleneck`(:12) 家族含 `ClampDiffusionNoiseBottleneck`(:81)——tanh 压缩后仅在 training 态加 `noise_scale` 噪声。
**params_proj.py**：`ParamsProj`(:21) 抽象；`LinearParamsProj`/`MLPParamsProj` 输出单套参数；`ChannelsParamsProj`(:138) 内持 `ChannelsProj`(:92)，对 latent 的每个 token 各投影一份参数字典。

## 外部连接
上游：`data_util.load_or_create_multimodal_batch`（util/data_util.py:19）喂进 encoder；下游：`ChannelsParamsProj` 输出的参数字典直接喂 MetaModule 系模型（nn/meta.py:82）的 forward；解码出的模型交给 `NeRSTFRenderer`（nerstf/renderer.py:19）渲染。配置侧全部经 `configs.py:38 model_from_config` 的 `latent_bottleneck`/`latent_warp` 字段分发（transmitter/base.py:44-47 给了 identity 默认值）。`bottleneck.py` 尾部的 `latent_bottleneck_from_config`/`latent_warp_from_config` 是工厂函数。

## 数据流
编码：batch（点云+多视角）→ encoder 输出原始 latent → `LatentWarp.warp`（tan² 有界化）→ 扩散训练在此 latent 上进行。加噪前 `ClampDiffusionNoiseBottleneck` 再钳一次。解码：扩散生成的 latent → `LatentWarp.unwarp` → `ChannelsParamsProj` → `{参数名: [batch, ...]}` 字典 → `MLPNeRSTFModel(params=...)`。注意 warp 是**可逆**的——编码 warp、解码 unwarp，双向对称才能保证 latent 空间的生成结果能还原。

## 设计决策
（1）**为什么 tan² 而不是 tanh**：tanh 有饱和死区，梯度在两端消失；双重 tan（`tan(tan(x)*c1)`）在中段近似线性、两端增长受控，unwarp 用 arctan 完全可逆——这是把无界 encoder 输出驯化为扩散友好分布的低成本方案。
（2）**为什么 latent 是通道数组而非单向量**：单向量（Point-E 的路线）信息瓶颈太窄；`(1024, 1024)` 的通道数组保留 token 结构，让扩散 transformer 能按 token 处理，也让 `ChannelsProj` 能逐 token 生成参数（等效于「每个 latent token 负责模型的一部分」）。
（3）**identity 默认值**：transmitter/base.py:44-47 显式给 bottleneck/warp 留 identity 后门——论文消融需要对比「无整形」基线，工程上也方便复用 encoder 做其它任务。

## 新人提示
读代码顺序建议：base.py 全文（不到 200 行）→ bottleneck.py 的 Tan2LatentWarp（15 行）→ params_proj.py 的 ChannelsProj.forward（核心 30 行）。**易混点**：`LatentWarp` 与 `LatentBottleneck` 是两个正交概念——warp 管数值范围（可逆映射），bottleneck 管训练期噪声注入（单向），config 里是两个独立字段。验证理解：跑 `encode_model.ipynb` 时在 `encode_to_bottleneck` 前后打印 latent 的 min/max，观察 tan² 有界化的实际效果。
