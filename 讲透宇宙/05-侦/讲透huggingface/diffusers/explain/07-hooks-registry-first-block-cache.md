# 07 · hooks/hooks.py + first_block_cache.py：钩子地基与首块缓存——前向内部跳什么

> 源码：`src/diffusers/hooks/hooks.py`（345 行）+ `hooks/first_block_cache.py`（258 行）｜图谱：hooks.py 8 节点/入边 58/出边 16，first_block_cache 6 节点/入边 12/出边 18，t09 首站。

## 一、角色定位

调度器定时间步（05 篇）、引导器定每步跑几次（06 篇），**钩子定前向内部跳什么**——第三个正交切面。`hooks/hooks.py` 是 18 个 hook 文件的地基：`ModelHook`（L95）定义七个回调位，`HookRegistry`（L195）把钩子包进 module 的 forward 链。其上长出两族应用：**缓存族**（FBC/SeaCache/FasterCache/MagCache/TaylorSeer——跳过"变化不大"的前向）与**卸载/并行族**（group_offloading 的 CPU↔GPU 换入换出、tensor/context parallel）。`first_block_cache.py` 是缓存族最简代表（ONBOARDING 推荐入门件），也是 `models/cache_utils.py:40` `enable_cache()` 分发的七种缓存之一（L97 路由到 `apply_first_block_cache`）。

## 二、内部结构

**hooks.py 四层建筑**：

1. *状态层（L28-93）*：`BaseState`（L28，仅约定 `reset`）；`CacheContext`（L36-48，frozen dataclass）——管线把"本次去噪调用"元信息（name/step_index/timestep/sigma）挂给钩子，`name`（通常 `"cond"`/`"uncond"`）做每上下文分键；`StateManager`（L63-92）按 `context.name` 惰性建状态（L80-82），`context` property 无上下文时 raise（L73-77）；`_set_cache_context`（L50）递归把 context 灌进所有 stateful 钩子（L52-60）。
2. *`ModelHook`（L95-169）*：七个回调默认直通——`initialize_hook`（L105）/`deinitalize_hook`（L115）/`pre_forward`（L125）/`post_forward`（L142）/`detach_hook`（L156）；`_is_stateful` 旗标（L100）标记需跨步状态者（`reset_state` L166 强制覆写）。
3. *`HookFunctionReference`（L172-192）*：持有 `pre_forward/post_forward/forward/original_forward` 四个可变引用——钩子链增删靠**改引用**而非重建整条链。
4. *`HookRegistry`（L195-345）*：每 module 一份。`register_hook`（L205-245）核心 40 行：拒重名（L206）→ `initialize_hook`（L212）→ 闭包 `create_new_forward`（L214-220）生成 `pre→forward→post` 三段包裹 → 建 fn_ref（L224-227）→ 钩子自带 `new_forward` 时替换 `fn_ref.forward` 并保留 `original_forward`（L229-233）→ **`functools.update_wrapper` 从原 forward 拷签名**（L238-240，注释解释：否则 `inspect.signature` 看到泛型签名，会炸 `torch.export`）。`remove_hook`（L250-269）是引用链删除法：有 original 用 original（L257-259），末钩子直接还原 module.forward（L261-262），否则把后一个 fn_ref 的 forward 指过去（L264）——中间抽走一段其余序不变。

**first_block_cache.py 四件套**（FBC，源自 ParaAttention、构建于 TeaCache 之上，L196 注释）：

- `FirstBlockCacheConfig`（L32-48）：单参数 `threshold=0.05`（阈值高→跳得多→快但质量降）。
- `FBCSharedBlockState`（L51-62）：首块输出/首块残差/尾块残差 + `should_compute` 旗标。
- `FBCHeadBlockHook`（L65-142，`_is_stateful=True`）：挂**首块**。`new_forward`（L78-127）跑真前向（L81）→ 算首块残差（L85-87）→ `_should_compute_remaining_blocks`（L134-142，带 `@torch.compiler.disable`）比较当前与缓存残差的 **absmean 相对差**（L139-141）：`diff ≤ threshold` 判定"后面块不用算"，直接返回 `尾块残差+首块输出` 拼接（L94-116）；否则缓存新首块输出/残差（L118-125）。`TransformerBlockRegistry.get`（L75）按类取块签名元数据——FBC 通用适配多模型的秘密：元数据注册制而非硬编码。
- `FBCBlockHook`（L145-189）+ `apply_first_block_cache`（L193-258）：普通块钩子在 `should_compute=False` 时把输入原样当输出返回（L183-189，跳过计算）；tail 块多算一份相对首块的残差存共享状态（L169-180）。入口遍历 `named_children` 找 `_ALL_TRANSFORMER_BLOCK_IDENTIFIERS` 命名的 ModuleList（L229-230），头尾各挂一钩、中间挂普通钩，共享同一 StateManager。

## 三、外部连接（图谱实证）

- **hooks.py 入边 58**：pyramid_attention_broadcast/context_parallel/faster_cache/first_block_cache/group_offloading 等全部具体钩子的继承+引用边——地基被 18 个文件踩。
- **出边 16**：→ `utils/logging`、`utils/torch_utils` + 文件内 contains。
- **first_block_cache 入边 12**：`models/cache_utils.py`（分发注册）+ `hooks/__init__.py`；**出边 18**：→ `hooks.py:ModelHook`/`BaseState`、→ `_common.py`/`_helpers.py`（TransformerBlockRegistry 元数据注册表所在）。
- 上游消费：`pipe.transformer.enable_cache(FirstBlockCacheConfig(threshold=0.2))`（L218 示例）一行启用；`components_manager.py` 的 `CustomOffloadHook` 也继承本文件 ModelHook（11 篇）。

## 四、数据流：一次去噪循环里 FBC 发生什么

启动期：`apply_first_block_cache(pipe.transformer, config)`（L193）识别两个 ModuleList，注册三类钩子（首/中/尾）。推理期每步：管线用 `model.cache_context(name="cond", step_index=i, ...)` 包住去噪调用 → `_set_cache_context`（hooks.py L50）灌进 StateManager → FBC 首块钩子照常计算并算残差 → 与上一步缓存残差比 absmean 相对差（L141）→ 若 `diff ≤ 0.05`：`should_compute=False`，**后面几十个块的注意力/FFN 全被跳过**（普通块钩子把 hidden_states 直通，L184），首块直接返回"旧尾残差+新首块输出"重组结果；否则全部真算，尾块刷新残差缓存。cond/uncond 各有独立 `FBCSharedBlockState`（按 name 分键，L80-82）互不污染。对 57 块的 Flux，跳一步省约 56/57 主干计算。

## 五、设计决策

1. **forward 链改写而非 torch 原生 hook**：torch 的 `register_forward_hook` 只能旁观不能改执行序；diffusers 自建 `new_forward` 闭包链（L214-240）让钩子能整个替换 forward，FBC 才可能"跳过"整块。
2. **可变引用链（HookFunctionReference）**：删中间钩子只改相邻 fn_ref 的 forward 指向（L264），O(1) 不重建——多次装卸不积累开销。
3. **签名透传（L238-240）**：`update_wrapper` 保住 `__wrapped__`——`torch.export`/`inspect` 生态依赖签名，编译兼容的暗功。
4. **状态按 context 分键而非全局**（L80-82）：cond/uncond 序列各自演化，缓存比较才公平；这就是"必须包 cache_context"的原因（L73-77 直接 raise）。
5. **块元数据注册制**（`TransformerBlockRegistry`，L75/L154）：各家族 transformer 块的参数名/返回序差异声明化——FBC 一套逻辑吃下 CogVideoX/Flux/QwenImage 全家，`_get_parameter_from_args_kwargs`（L79）按名取参避免签名漂移。

## 六、新人提示

- 读码顺序：`ModelHook`（L95-169）→ `register_hook`（L205-245）→ FBC 的 `FBCHeadBlockHook.new_forward`（L78-127）与判定函数（L134-142）。
- 坑：stateful 钩子忘包 `cache_context` 会在 L73 炸 ValueError——报错文案已指路。
- `_should_compute_remaining_blocks` 挂 `@torch.compiler.disable`（L133）：`.item()` 触发同步+动态分支会碎编译图，显式禁编译是自保。
- ONBOARDING 口径：`enable_cache`（cache_utils.py:40）分发**七种**缓存、五大新式（FasterCache/FirstBlock/MagCache/SeaCache/TaylorSeer）；`sea_cache.py` 1095 行最重，读懂 FBC 再去看（同一地基、更复杂策略）。
- 阈值从 0.05 起步上调；视频模型（CogVideoX/Wan）收益最大，静态图收益小——FBC 场景本是长序列。
- 写新钩子：无状态覆写 `pre/post_forward`；要跳步/换执行序就提供 `new_forward` 并遵守 fn_ref 协议（L229-233 是接线范本）。
