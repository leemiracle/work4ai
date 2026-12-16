# 06 · guiders/guider_utils.py + classifier_free_guidance.py：BaseGuidance——采样旋钮的统一协议

> 源码：`src/diffusers/guiders/guider_utils.py`（396 行）+ `classifier_free_guidance.py`（156 行）｜图谱：guider_utils 无独立文件节点（子系统新近入图），classifier_free_guidance 入边 3/出边 5，tour t08 首站。

## 一、角色定位

引导（guidance）是免重训提质量的采样期技巧：同一模型跑条件/无条件两次前向，把差值放大掺回预测。diffusers 把这族技巧从各管线的 `guidance_scale` 硬编码抽成**可插拔对象**——`guiders/` 目录 12 个策略文件（CFG/PAG/APG/auto/STG/TCFG/FDG/MAG/SEG/APG-mix/cfg-zero-star/ltx2 专用），全部继承 `guider_utils.py:38` 的 `BaseGuidance`。**重要架构事实**：guider 目前只接入 **modular_pipelines 新范式**（ltx2/ltx/wan/z_image/anima 的 `denoise.py` 通过 `prepare_inputs_from_block_state` 消费；经典管线如 `pipeline_flux.py` grep 不到 guider，仍走自己的 guidance_scale 逻辑）——它是"未来统一入口"，实验性标记就在 `__init__` 的 warning（L46-48）。`BaseGuidance` 混 `ConfigMixin+PushToHubMixin`（L38）：引导器与调度器一样是**可配置可序列化的无权重组件**。

## 二、内部结构

**BaseGuidance（guider_utils.py）生命周期五段式**：

1. *构造与状态（L45-151）*：`__init__`（L45）先打实验性 warning（L46），存 `start/stop/enabled` 并校验取值域（L59-62）；`_step/_num_inference_steps/_timestep` 循环状态（L52-54）；`_input_predictions` 类属性（L42/L64-67）强制子类声明"需要哪些预测输入"（CFG 声明 `["pred_cond","pred_uncond"]`）。`new()`（L69）走 `from_config` 复制自身；`set_state`（L100）每步由管线回填；`get_state`（L106）+ 多行感知 `__repr__`（L128-151）方便调试。
2. *批量准备（L202-289）*：`_prepare_batch`（L202）与 `_prepare_batch_from_block_state`（L245）把 `(cond, uncond)` 元组按 `tuple_index` 拆成独立 `BlockState`（延迟 import 防 circular，L221/L265），并打上 `__guidance_identifier__` 隐键（L43/L232/L286）——`__call__` 靠它把乱序输入对号入座。
3. *子类契约（L153-201）*：`prepare_models`（L153，`_count_prepared` 自动计数）/`cleanup_models`（L160）/`prepare_inputs`（L168）/`forward`（L186）/`is_conditional`（L190）/`num_conditions`（L198）——后四个纯 raise，子类必填。
4. *分发（L176-184）*：`__call__` 校验每份数据有 `noise_pred`（L177）且份数= `num_conditions`（L179），按 identifier 组 kwargs 调 `forward`（L183-184）。
5. *序列化（L291-366）*：`from_pretrained`（L291）+`save_pretrained`（L350）——配置存 `guider_config.json`（L41），复用 02 篇 config 协议。

**ClassifierFreeGuidance（classifier_free_guidance.py）**——协议的标准实现：docstring（L37-79）讲清两代 CFG 公式分野；`_input_predictions`（L80）声明两输入；`prepare_inputs`（L96）按 `num_conditions` 拆 1 或 2 份批；核心 `forward`（L114-128）六行：未启用直接透传（L119），否则 `shift = pred_cond - pred_uncond`（L120）、`pred = pred_uncond + scale*shift`（diffusers 默认，Imagen 式）或 `pred_cond + scale*shift`（`use_original_formulation` 原论文式，L121-122）、`guidance_rescale>0` 时过 `rescale_noise_cfg`（L125）。`_is_cfg_enabled`（L140-156）是完整启用判定：enabled ∧ step∈[start,stop)（L150-153）∧ scale 不等于中性值（默认式中性 1.0、原式 0.0，L155-158 用 `math.isclose`）。`num_conditions`（L134）动态变 1 或 2——管线据此决定前向跑一次还是两次。

**配套件**：`GuiderOutput`（L368-371，pred/pred_cond/pred_uncond 三字段）与 `rescale_noise_cfg`（L374-396，过曝修复：按 std 比重缩放再按系数混合）。

## 三、外部连接（图谱实证）

- **classifier_free_guidance 入边 3**：`guiders/__init__.py` 导出+文件内；**出边 5**：→ `BaseGuidance`（继承）、→ `configuration_utils.py`（ConfigMixin 链）。
- 真正消费方在 modular 层：`modular_pipelines/ltx2/denoise.py:22` import `LTX2Guidance`，其 L218-249 的 `guider_input_fields` 把 transformer 参数映射到 block-state 属性（4 元组按 guidance pass 索引，L223-227），"每个 pass 的条件由 guider 组装、video guider 与 audio guider 的 pass 取并集"（L246-249）——LTX2 双模态（视频+音频各一 guider）是这套协议最复杂的用户。
- `modular_pipeline.py:2137`（`update_components(guider=...)`）与 L2378 文档把 guider 与 scheduler 并列为"无权重 ConfigMixin 组件"。

## 四、数据流：一步去噪里 guider 做什么

以 ltx2 家族 denoise block 为例（`modular_pipelines/ltx2/denoise.py`）：管线 `set_state`（L100）喂当前 step → block 调 `guider.prepare_inputs_from_block_state(input_fields, block_state)`（L171）→ 按 `num_conditions`（CFG 启用=2）产出两份 BlockState：索引 0 取条件侧、1 取无条件侧 → 各跑一次 transformer 前向得各自 `noise_pred` → `guider(data_list)`（L176）按 identifier 组 kwargs 调 `forward`（CFG L114）→ `GuiderOutput.pred` 即本步最终预测 → 交调度器 `step()`（05 篇 L423）。start/stop 区间外 `_is_cfg_enabled` 返回 False、`num_conditions` 变 1，管线只跑条件侧——**引导开关直接改变前向次数**，是 guider 对吞吐的最大杠杆。

## 五、设计决策

1. **identifier 反射分发（L43/L183）**：输入列表的顺序由子类的 `_input_predictions` 声明决定，`__call__` 按隐键重组 kwargs——换 guider 不改管线代码，协议稳住 12 种策略。
2. **`num_conditions` 动态化（CFG L134）**：把"要不要跑无条件前向"从管线判断挪进 guider 自治——skip-CFG（start>0）策略下后期步骤自动省一半计算，管线零感知。
3. **两代 CFG 公式共存（L121-122）**：`x_uncond + s·(x_c-x_u)`（Imagen）与 `x_c + s·(x_c-x_u)`（原论文）数学等价但插值直觉不同，diffusers 默认前者并留开关——教科书级 API 兼容示范。
4. **guidance_rescale 混合而非替换（L390-395）**：纯重缩放防过曝但图像发"平"，按系数混合两版保留多样性——论文技巧的忠实工程化。
5. **实验性 warning（L46-48）而非稳定发布**：API 明言会 breaking change，同时用 ConfigMixin 序列化提前铺好存取路——激进功能与谨慎承诺并行。

## 六、新人提示

- **勘误（重要）**：任务书候选清单里的 `guiders/guidance_utils.py` **不存在**，实际文件名是 `guider_utils.py`（BaseGuidance 所在）；图谱也未给 guider_utils 建文件节点——引用时别写错文件名。
- 读码顺序：`BaseGuidance.__call__`（L176-184）→ CFG `forward`（L114-128）→ CFG `_is_cfg_enabled`（L140-156）→ 需要再读 `_prepare_batch_from_block_state`（L245）。
- 经典管线（SD/Flux 的 `pipeline_*.py`）不走 guider 抽象——在那边找 guidance 逻辑请看 `guidance_scale` 参数与 `rescale_noise_cfg` 函数（同名函数在多个管线文件有 "# Copied from" 副本）。
- 坑：`guidance_scale=1.0`（默认式）会被 `math.isclose` 判为"关闭 CFG"（L156-158）只跑单前向——期望弱引导请用 1.01 而非 1.0。
- 12 个策略文件里 `perturbed_attention_guidance.py`（PAG）/`skip_layer_guidance.py`（STG）自带 `prepare_models` 钩子操作注意力/层跳过——它们是"guider 也能改模型内部行为"的范例，配合 07 篇 hooks 对照读。
- 自己写 guider：声明 `_input_predictions`、实现四个契约方法即可，`modular_pipelines/ltx2/denoise.py` 的 `guider_input_fields`（L218）是接入侧最完整的参考实现。
