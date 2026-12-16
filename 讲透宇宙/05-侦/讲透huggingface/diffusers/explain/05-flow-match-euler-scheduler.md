# 05 · scheduling_flow_match_euler_discrete.py：FlowMatch Euler——新一代模型的去噪引擎

> 源码：`src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py`（653 行）｜图谱：3 节点/入边 8/出边 11，tour t07 第五站（调度器三代之新范式代表）。

## 一、角色定位

调度器回答一个问题：**从噪声到图像的路径怎么走**。diffusers 调度器三代演进——DDPM/DDIM 的离散马尔可夫链、DPM-Solver 的 ODE 高阶解算器、再到**流匹配（Flow Matching）**：把扩散看成从噪声分布到数据分布的速度场，模型直接预测速度 v，采样就是沿直线场积分。`FlowMatchEulerDiscreteScheduler`（L48）是第三代的主力：SD3、Flux、Wan、LTX2 全用它（或其变体），是当前 49 个调度器模块里事实上的"默认引擎"。它与管线完全解耦——`SchedulerMixin+ConfigMixin` 双继承（L48）、`step()` 签名统一（ONBOARDING：管线无感换调度器），文件只有 653 行、两个类，是读调度器的最佳入门。

## 二、内部结构

**1. `FlowMatchEulerDiscreteSchedulerOutput`（L35）**：单字段 `prev_sample` 的 dataclass，全族调度器输出协议。

**2. `FlowMatchEulerDiscreteScheduler`（L48-653）**，按数据流顺序：

- *构造（L92-144）*：`@register_to_config`（L91）自动登记 14 个参数。核心是三行初始化：`timesteps = linspace(1, 1000)[::-1]`（L127，倒序 1→1000 变 1000→1）；`sigmas = timesteps/num_train_timesteps`（L130，归一到 (0,1]）；**静态 shift 变换**（L133，`shift*σ/(1+(shift-1)*σ)`，把 sigma 网格往高噪声端挤压——shift 越大越多步花在高噪声）。`sigmas.to("cpu")`（L142）注释明说防 CPU/GPU 通信过量——sigma 表是小张量，留 CPU。校验有两条：beta sigmas 需 scipy（L109）、三种 sigma 风格互斥（L111-123）。
- *索引状态（L153-186）*：`step_index`/`begin_index` 两个 property + `set_begin_index`（L168，img2img 从中间起跳的入口）+ `set_shift`（L178）。`_step_index=None` 哨兵（L137）标记"还没进循环"。
- *`scale_noise`（L188-236）*：前向加噪，训练与 img2img 共用。公式在 L234：`sample = σ·noise + (1-σ)·sample`——**流匹配的插值式加噪**，与 DDPM 的 `√ᾱ·x₀+√(1-ᾱ)·ε` 不同，这正是两代调度器的数学分野。三分支取 step_indices（L221-228）覆盖训练/首步前/循环中三种调用时机。
- *时间扭曲（L241-281）*：`time_shift`（L241）按 `time_shift_type` 分流到 `_time_shift_exponential`（L646，`exp(μ)/(exp(μ)+(1/t-1)^σ)`，SD3 论文的 resolution-dependent shifting）或 `_time_shift_linear`（L649）；`stretch_shift_to_terminal`（L262，仿 LTX-Video rf.py，保证末端精确落在 `shift_terminal`）。
- *`set_timesteps`（L283-382）*：采样前的六步编排。①默认 sigma 生成（L334-344，支持用户直传 sigmas/timesteps 覆盖并校验长度一致 L312-324）；②shift：动态（`time_shift(mu, 1.0, sigmas)`，L349）或静态（L351）；③`shift_terminal` 拉伸（L354）；④可选 Karras/exponential/beta 风格转换（L358-363，`_convert_to_karras` L525 起三兄弟）；⑤转 tensor（L366）；⑥**尾部补 sigma**（L377 添 0；`invert_sigmas` 时 L372-375 取 1-σ 并补 1，注释言明只有 Mochi 需要）。收尾重置两个索引（L381-382）。
- *`index_for_timestep`（L384-413）*：`(schedule_timesteps == timestep).nonzero()`（L405）查表；L407-411 的注释解释一个微妙约定：重复命中取**第二个**索引（pos=1），防止 img2img 中起跳时意外跳过一个 sigma。
- *`step`（L423-522）*：每步调用的心脏。入口防御：整数 timestep 直接 raise（L467-478，防 `enumerate(timesteps)` 惯性传错）；`_init_step_index`（L480-481）；上浮 float32 保精度（L484）。核心两分支：**常规路径**（L498-504）取 `σᵢ/σᵢ₊₁`，`dt = σᵢ₊₁-σᵢ`，一步更新就是 `prev = sample + dt·model_output`（L511）——欧拉法沿速度场积分，一行即是流匹配采样的全部；**per-token 路径**（L486-496）为每个 token 独立查下一个更小的 sigma（L489-492 的 mask+max），服务 LTX2 的 per-token timestep 特性。`stochastic_sampling=True` 时改走概率式（L506-509：先解出 x₀=(sample-σ·v)，再以 next_σ 重新加噪）。收尾 `_step_index += 1`（L514）+ 回 cast（L517）。

## 三、外部连接（图谱实证）

- **入边 8**：`schedulers/__init__.py` 导出 + `pipelines/stable_audio_3/` 三个管线 import（音频线也用它）。
- **出边 11**：→ `SchedulerMixin`（scheduling_utils.py）与 `ConfigMixin`（configuration_utils.py）双继承、→ `utils/torch_utils`（randn_tensor）、→ `utils/logging`。`_convert_to_karras` 注释（L539）自认从 `EulerDiscreteScheduler` 复制——"# Copied from" 家族的常规成员。
- 消费方在图谱外另有 Flux/LTX2/Wan 等家族（管线文件 import 图谱已记入各家族边）；`pipelines/ltx2/pipeline_ltx2.py:106` 的 `calculate_shift`（"# Copied from pipeline_flux"）按图像序列长度插值 μ 后回传给本调度器的 `set_timesteps(mu=...)`。

## 四、数据流：一次 28 步采样经过这里什么

Flux 管线启动：`set_timesteps(28)`（L283）——linspace 生成 28 个 sigma、静态或动态 shift、尾部补 0，`self.timesteps = sigmas*1000`（L367）供管线遍历。循环第 i 步：管线 `scheduler.step(noise_pred, t, latent)`（L423）——`_init_step_index` 查表定位（L415）、取 `σᵢ/σᵢ₊₁`（L499-500）、`dt=σᵢ₊₁-σᵢ`（L504）、`latent = latent + dt·v`（L511）、`_step_index+=1`。最后一步 σᵢ₊₁=0（L377 补的），latent 收敛到数据流形，管线送 VAE decode（03 篇）。img2img 变奏：管线先 `scale_noise`（L188）把真图按 begin_index 处的 σ 掺噪，再进同一条循环。整个生命周期调度器只被"set_timesteps 一次 + step N 次 + （可选）scale_noise/set_begin_index"，无任何模型调用——纯数学器件。

## 五、设计决策

1. **sigma 而非 timestep 作为第一公民**：流匹配里 t 与 σ 线性同构（L130/L135/L367 三处 `*num_train_timesteps` 互转），存储用 σ、接口用 t 是兼容 DDPM 系管线的桥——`retrieve_timesteps` 类工具函数不感知代差。
2. **shift 双轨（静态 L133 vs 动态 L349）**：静态 shift 是训练期定死的网格扭曲；动态 shift（`use_dynamic_shifting`）在 `set_timesteps` 才按 μ 现算——SD3 论文发现高分辨率需要更多高噪声步，μ 由管线按序列长度插值（`calculate_shift`），调度器只留接口。
3. **尾部补 0（L377）**：让欧拉积分的最后一步 dt 精确落到 σ=0，省掉管线特判"最后一步没有 σᵢ₊₁"。
4. **整数 timestep 拒收（L467）**：三代调度器共用管线代码，`enumerate(timesteps)` 的索引恰好长得像 timestep，宁可 raise 也不静默错积分——防御式接口设计。
5. **`_convert_to_*` 三兄弟可选化（L358-363）**：Karras 网格（2/3 幂间隔，中段更细）本属 EulerDiscrete 的 DPM 系遗产，做成开关让 FlowMatch 用户白捡社区调参经验；互斥校验（L111）防叠加出鬼网格。

## 六、新人提示

- 读码顺序：`step` 常规分支（L498-511，五行看懂流匹配）→ `__init__` 三行 sigma 链（L127-135）→ `set_timesteps` 六步（L328-377，注释带编号）→ 对照 `scheduling_ddim.py` 感受代差。
- 坑：`s_churn/s_tmin/s_tmax/s_noise` 四参（L428-431）在本类**已不生效**（无祖先采样逻辑），签名保留只为跨调度器兼容——传了也是摆设。
- 换步数只需重调 `set_timesteps`；但 `step_index` 不会自动复位除非重跑 set（L381）——手写循环中途改步数是常见翻车点。
- ONBOARDING 勘误口径：调度器全仓是 **49 模块/54 类**；`scheduling_utils.py:34` 的 KarrasDiffusionSchedulers 枚举仅 15 成员，别拿枚举数当调度器总数。
- `sigmas` 留 CPU（L142）是有意为之：每步 step 里 `.to(device)` 的开销小于反向搬运——自己写调度器别"优化"这行。
- 调参直觉：shift↑=更多步在高噪声（细节更丰富但易糊）、shift↓=更多步在低噪声（结构稳）；分辨率越高管线给的 μ 越大，动态 shift 自动加码。
