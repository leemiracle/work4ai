# explain-11 · 提示学习、前缀缓存与注入族

> 覆盖图谱层 13 共 24 文件：`prompt_tuning` 3、`p_tuning` 3、`prefix_tuning` 3、`multitask_prompt_tuning` 3、`adaption_prompt` 5、`cartridge` 4、`cpt` 3。

## 1. 角色定位

这一族不在权重矩阵上动手。prompt_tuning 把可学习软提示直接当嵌入训（`src/peft/tuners/prompt_tuning/model.py:25`）；p_tuning 与 prefix_tuning 在嵌入之上再加一层重参数化网络（MLP/LSTM 或投影 MLP），论文上即 P-Tuning 与 P-tuning v2（`src/peft/tuners/prefix_tuning/model.py:15` 注释自认基于 THUDM/P-tuning-v2 重构）；multitask_prompt_tuning 在共享提示之上叠加每任务低秩乘性调制（`src/peft/tuners/multitask_prompt_tuning/model.py:118`）；cartridge 干脆把前缀 KV cache 本身参数化（`src/peft/tuners/cartridge/model.py:22`）；cpt 训的是嵌入的受限球内 delta 加专用损失（`src/peft/tuners/cpt/model.py:85`）；adaption_prompt 是唯一在注意力内部插旁路的异类（`src/peft/tuners/adaption_prompt/layer.py:142`）。共同注册形态：七方法里六个的 `model_cls` 直接是编码器而非 BaseTuner 子类（`src/peft/tuners/prompt_tuning/__init__.py:23`、`src/peft/tuners/cartridge/__init__.py:23`、`src/peft/tuners/cpt/__init__.py:24`）。

## 2. 内部结构

**prompt_tuning（软提示）。**`PromptEmbedding` 只做初始化一件事：建 `num_virtual_tokens × num_transformer_submodules` 的嵌入表（`src/peft/tuners/prompt_tuning/model.py:66`），SAMPLE_VOCAB 分支从词表 `randint` 采样 token 向量起步（`src/peft/tuners/prompt_tuning/model.py:71`）；TEXT 分支加载分词器前显式 `tokenizer_kwargs.pop("trust_remote_code", None)` 防代码执行风险（`src/peft/tuners/prompt_tuning/model.py:85`）。初始化枚举 TEXT/SAMPLE_VOCAB/RANDOM（`src/peft/tuners/prompt_tuning/config.py:23`）。

**p_tuning（重参数化编码器）。**`PromptEncoder` 在嵌入之上建编码头，且 `if not config.inference_mode:` 才建（`src/peft/tuners/p_tuning/model.py:84`）——推理态只留查表。两个头不对称：LSTM 的 `mlp_head` 是两层 Linear 夹一个 ReLU（`src/peft/tuners/p_tuning/model.py:98`）；MLP 头固定三层夹两 ReLU（`src/peft/tuners/p_tuning/model.py:111`），`encoder_num_layers` 非默认值只 warn 不改结构（`src/peft/tuners/p_tuning/model.py:105`）。默认 MLP、`encoder_num_layers` 2、dropout 0.0（`src/peft/tuners/p_tuning/config.py:41`）。

**prefix_tuning（P-tuning v2）。**`PrefixEncoder` 输出扁平布局 `[num_virtual_tokens, num_layers*2*token_dim]`——每层 K/V 各一份。`prefix_projection=True` 且非推理态走 embedding＋Linear→Tanh→Linear 重参数化（`src/peft/tuners/prefix_tuning/model.py:66`，`init_weights="zero"` 时末层 weight/bias 零初始化 `src/peft/tuners/prefix_tuning/model.py:75-77`）；否则一张 embedding 直接出全量前缀（`src/peft/tuners/prefix_tuning/model.py:79`，`init_weights="zero"` 时 weight 零初始化 `src/peft/tuners/prefix_tuning/model.py:80-81`）。`init_weights` 类型是 `Literal["zero"] | None`——整个字段默认 None、可选值仅 `"zero"`（`src/peft/tuners/prefix_tuning/config.py:34`）。`load_prompt_embeddings`（`src/peft/tuners/prefix_tuning/model.py:91`）是外部预置前缀的入口。

**multitask_prompt_tuning（多任务提示）。**论文 2303.02861、MIT-IBM Watson 出品（`src/peft/tuners/multitask_prompt_tuning/model.py:24`）。forward 在共享提示之上乘性调制 `task_cols @ task_rows` 逐任务低秩（`src/peft/tuners/multitask_prompt_tuning/model.py:118`）。三路源任务初始化 AVERAGE_SOURCE_TASKS/EXACT_SOURCE_TASK/ONLY_SOURCE_SHARED 都要求 `prompt_tuning_init_state_dict_path`（`src/peft/tuners/multitask_prompt_tuning/model.py:59`）。

**cartridge（参数化前缀 KV cache）。**跳过「嵌入→每层投影」两步，直接把扁平 KV 前缀当参数训——布局与 `PrefixEncoder` 输出同构，这是 `cartridge/utils.py` 互转器的基石。`num_frozen_tokens` 默认 1 作 attention sink（`src/peft/tuners/cartridge/config.py:53`），编码器按它切两段：frozen 段 `requires_grad=False`（`src/peft/tuners/cartridge/model.py:52`）、trainable 段随 `inference_mode`（`src/peft/tuners/cartridge/model.py:57`），forward 直接 `cat` 两段（`src/peft/tuners/cartridge/model.py:82`）；内嵌 `_Proxy` 模块兼容 `.embedding.weight` 式访问（`src/peft/tuners/cartridge/model.py:67`）。utils 提供 legacy cache 与扁平布局互转（`src/peft/tuners/cartridge/utils.py:31`、`src/peft/tuners/cartridge/utils.py:48`）、从现成 cache 预填充（`src/peft/tuners/cartridge/utils.py:101`）与从文本预填充的便捷入口（`src/peft/tuners/cartridge/utils.py:133`）；互转限定 batch=1（`src/peft/tuners/cartridge/utils.py:70`）。

**cpt（Context-aware Prompt Tuning，上下文感知提示）。**论文 2410.17222（`src/peft/tuners/cpt/config.py:25`）。双通道：冻结 `embedding` 加可训 `delta_embedding`（零初始化 fp32，`src/peft/tuners/cpt/model.py:60`、`src/peft/tuners/cpt/model.py:61`），forward 返回两者之和（`src/peft/tuners/cpt/model.py:85`）。核心约束在 `get_projection`（`src/peft/tuners/cpt/model.py:126`）：每次前向 `no_grad` 覆写 `delta_embedding.weight.data = self.get_projection()`（`src/peft/tuners/cpt/model.py:81`）——超半径向量投影回 epsilon 欧氏球（`src/peft/tuners/cpt/model.py:138`），球内不变。训练侧 `set_updated_tokens`（`src/peft/tuners/cpt/model.py:87`）按 type mask `%4` 余数挂梯度 hook（`src/peft/tuners/cpt/model.py:102`）；损失侧 `calculate_loss`（`src/peft/tuners/cpt/model.py:145`）对 `%4==0` 的标签位（`src/peft/tuners/cpt/model.py:187`）用 `torch.flip` 反向累积指数衰减（`src/peft/tuners/cpt/model.py:192`）。配置三列表字段 `cpt_token_ids/cpt_mask/cpt_tokens_type_mask`（`src/peft/tuners/cpt/config.py:37`、`src/peft/tuners/cpt/config.py:41`）加损失权重与投影半径（`src/peft/tuners/cpt/config.py:54`）。

**adaption_prompt（注意力旁路，族内异类）。**LLaMA/Mistral 与 GPT2 两个变体不对称：`AdaptedAttentionGPT` 经 `c_attn` 融合投影 split 取 k/v（`src/peft/tuners/adaption_prompt/layer.py:106`）、adapter 输出直接加 `attn_output` 不过 o_proj（`src/peft/tuners/adaption_prompt/layer.py:132`）；`AdaptedAttention` 用 `factor = k_proj.in_features // out_features` 配 `repeat_interleave` 适配 GQA（`src/peft/tuners/adaption_prompt/layer.py:171`、`src/peft/tuners/adaption_prompt/layer.py:196`）、o_proj 可选（`src/peft/tuners/adaption_prompt/layer.py:215`），显式拒绝 `output_attention=True`（`src/peft/tuners/adaption_prompt/layer.py:161`）。模型层最特殊的是**物理换入换出**多适配器：非活动适配器的 `AdaptedAttention` 模块被移出模型存进 `_cached_adapters`——docstring 自认缓存态下既不能保存也不能加载（`src/peft/tuners/adaption_prompt/model.py:128`），取权重须经 `_temporarily_active` 临时换入（`src/peft/tuners/adaption_prompt/model.py:237`）；`self.forward = self.model.forward` 直连基座（`src/peft/tuners/adaption_prompt/model.py:58`）；三个 classmethod 镜像 BaseTuner 序列化钩子而不继承它（`src/peft/tuners/adaption_prompt/model.py:229`）；`add_adapter` 取 `parents[-adapter_layers:]` 最后 N 层（`src/peft/tuners/adaption_prompt/model.py:81`）。`target_modules` 类型是 `str` 非 list——全族唯一（`src/peft/tuners/adaption_prompt/config.py:28`）。utils 的存在理由是 transformers 注意力 forward 不返回 query states、必须重算（`src/peft/tuners/adaption_prompt/utils.py:63`）；含历史 bug：`position_ids` 与 `past_key_value` 双 None 时 `new_cache_positions` 从 `q_len` 起 arange 而非从 0 起（`src/peft/tuners/adaption_prompt/utils.py:105`）；docstring 把模型名写成 `GPT@`（`src/peft/tuners/adaption_prompt/utils.py:133`）。

## 3. 外部连接

- **BasePromptEncoder**（`src/peft/tuners/tuners_utils.py:1654`）是六包共同基类：状态活在编码器自身而非注入层，加载走实例方法而非 `model.load_state_dict`；`_get_adapter_state_dict` 在推理态取 `embedding.weight`、训练态调 `get_prompt_embedding_to_save`。
- **消费点在 peft_model.py**：`_setup_prompt_encoder` 把各适配器编码器挂进 `ModuleDict`（`src/peft/peft_model.py:660`、`src/peft/peft_model.py:663`）。两个上游缺陷：`_cpt_forward` 硬编码 `self.peft_config["default"]`，非 default 适配器名取错配置或 KeyError（`src/peft/peft_model.py:2241`）；`generate` 的 PROMPT_TUNING/P_TUNING/MULTITASK_PROMPT_TUNING 分支在 `try:` 内直接 return，跳过 `else:` 不恢复 `prepare_inputs_for_generation` 备份（`src/peft/peft_model.py:2613`、`src/peft/peft_model.py:2619`）。
- **扁平布局双消费者**：`[num_virtual_tokens, num_layers*2*token_dim]` 是 PrefixEncoder 与 CartridgeEncoder 的公共接口——cartridge 的 utils 互转器同时服务 CARTRIDGE/PREFIX_TUNING 两方法。
- **安全防线**：`trust_remote_code` 只在 prompt_tuning TEXT 分支显式 pop（multitask 继承同路径），其余包没有等价防线。

## 4. 数据流

训练态：虚拟 token 侧 p_tuning 先查表再过编码头、prefix_tuning 过投影或直出，在 `get_prompt_embedding_to_save` 汇成扁平张量；推理态 `inference_mode=True` 时编码器退化为查表、重参数化网络整个不建。cartridge 反向：不训嵌入、直接把扁平 KV 前缀当参数，推理时展开回每层 cache；预填充路径是「文本 → 基座 forward → cache → 扁平张量 → adapter 参数」（`src/peft/tuners/cartridge/utils.py:101`）。cpt 带反馈环：forward 投影回球、梯度 hook 只放行选中 token、`calculate_loss` 反向遍历标签算衰减加权。adaption_prompt 完全旁路：每层注意力 forward 内部现场算 adapter k/v（`src/peft/tuners/adaption_prompt/layer.py:106`）。

## 5. 设计决策

- **「训什么」的四级阶梯**：训嵌入（prompt_tuning）→ 训重参数化网络（p_tuning/prefix_tuning）→ 直接训 KV 前缀（cartridge）→ 训嵌入 delta 加约束（cpt）。越往下层数耦合越深：cartridge 参数形状绑定 `num_layers*2*token_dim`，换层深即失效。
- **inference_mode 的语义分岔**：p_tuning 推理态不建头（`src/peft/tuners/p_tuning/model.py:84`）、prefix_tuning 投影分支同样跳过、cartridge trainable 段冻结（`src/peft/tuners/cartridge/model.py:57`）、adaption_prompt 拒绝推理态换适配器（`src/peft/tuners/adaption_prompt/model.py:153`）——同一开关四种行为，不能互推。
- **物理换入换出的代价**：adaption_prompt 为省显存把非活动适配器移出模型树，换来「缓存态不可存取」的硬限制与 `_temporarily_active` 补丁——多适配器语义全族最弱。
- **cpt 的约束放 forward 而非 loss**：每步覆写投影保证参数恒在球内、比 loss 惩罚更硬；代价是 optimizer 动量与实际参数有一步偏差。
- **已知缺陷**：adaption_prompt 的 arange 起点 bug 与 GPT@ 笔误（`src/peft/tuners/adaption_prompt/utils.py:105`、`src/peft/tuners/adaption_prompt/utils.py:133`）；peft_model 侧 generate 的 try-return 跳过 else（`src/peft/peft_model.py:2613`）；p_tuning 默认 MLP 模式下 `encoder_num_layers` 配了不生效只 warn（`src/peft/tuners/p_tuning/model.py:105`，LSTM 模式才生效）。

## 6. 新人提示

选型：最简上手选 prompt_tuning（SAMPLE_VOCAB 比 RANDOM 稳）；要涨点选 prefix_tuning（`prefix_projection` 默认 False、开了参数量翻几倍）；多任务共享选 multitask（三路初始化都吃 checkpoint 路径）；前缀 KV 直接可控选 cartridge（文本预填充入口最实用）；上下文学习提示微调选 cpt（球投影是硬约束）；GPT2/老 LLaMA 注意力内旁路选 adaption_prompt（支持 GQA repeat 适配，`src/peft/tuners/adaption_prompt/layer.py:171`）。排障：多适配器存档报缺 key？adaption_prompt 缓存态不可存（`src/peft/tuners/adaption_prompt/model.py:128`）；cpt 第二个适配器取配置错？`_cpt_forward` 只认 default（`src/peft/peft_model.py:2241`）；generate 后行为异常？try-return 没恢复 hook 备份（`src/peft/peft_model.py:2613`）；MLP 模式下 `encoder_num_layers` 没反应？设计如此（`src/peft/tuners/p_tuning/model.py:105`）。读码顺序：prompt_tuning → prefix_tuning → cartridge → multitask → adaption_prompt → cpt 单独读损失。
