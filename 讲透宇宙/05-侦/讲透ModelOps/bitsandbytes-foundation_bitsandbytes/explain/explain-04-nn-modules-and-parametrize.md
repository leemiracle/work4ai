# explain-04 · nn 层：量化模块、参数容器与 parametrize 路径

覆盖图谱层 6「nn 量化模块层」三件：`bitsandbytes/nn/__init__.py`（19 行）、`bitsandbytes/nn/modules.py`（1220 行）、`bitsandbytes/nn/parametrize.py`（206 行）。除注明外行号 `nl -ba` 实测。

## 1 角色定位

这一层是用户直接触碰的 API：`nn/__init__.py:5-19` 导出十三个名字——参数容器 `Params4bit`/`Int8Params`、线性层 `Linear4bit`/`LinearFP4`/`LinearNF4`/`Linear8bitLt`/`OutlierAwareLinear`、嵌入层 `Embedding`/`StableEmbedding`/`Embedding8bit`/`Embedding4bit`/`EmbeddingFP4`/`EmbeddingNF4`。设计核心是**「参数即容器」**：量化状态不住在模块里而住在 Parameter 子类里（`Params4bit` 挂 QuantState，`Int8Params` 挂 CB/SCB），模块的 `to()` 一触发参数搬运就完成量化——docstring 反复强调的「Quantization happens here」（`modules.py:533/:849/:897/:1046` 四处示例同款注释）。`parametrize.py` 是另一条较新的路：不改模块类，用 `torch.nn.utils.parametrize` 把任意 `nn.Module` 的任意参数换成「量化数据＋惰性反量化」，为 MoE 等非 Linear 结构服务（docstring `parametrize.py:80-81`）。

## 2 内部结构

**`Params4bit`（`modules.py:213`）**：`__new__`（`:214-242`）九个量化配置字段全部随参数走——**`:217` `requires_grad=False` 默认**（注释：量化权重应默认冻结）、`:230-231` blocksize 缺省 64、`:233` `torch.Tensor._make_subclass`、`:241` 反向引用 `module`（Linear4bit 自己）；`:244-259` 手写 pickle 协议 `__getstate__/__setstate__`。`:261-269` 一段关键注释：FSDP 的 `_get_fqns()` 用 `getattr(weight, "absmax")` 遍历点分键，**用 `@property` 而非 `__getattr__` 是为避免 torch.compile 图断裂（引 issue #1904）**；据此 `:271-318` 定义 absmax/code/quant_map/offset/state2/nested_absmax/nested_blocksize 七个 property，quant_state 缺失一律抛 AttributeError。`_quantize`（`:381-395`）：contiguous→上设备→`bnb.functional.quantize_4bit`（`:383-389`）→换 `self.data`→**`:392-393` 把 quant_state 回写给 `self.module`**（双向同步）→`:394` 置 `bnb_quantized=True`。`cuda()`/`xpu()`（`:400-408`）先撤销 CPU 打包布局再搬运；核心 `to()`（`:424-444`）：`torch._C._nn._parse_to` 解析（`:425`），**`:427-428` 未量化＋目标非 meta 设备＝就地量化，否则只搬 quant_state 并重建 Params4bit**（`:433-442`）；`__torch_function__`（`:446-484`）拦截 `torch.chunk`/`torch.split`（`:451`），保证切分结果仍是 Params4bit（LoRA 按块切权重的场景）。

**`Int8Params`（`:719`）**：与 Params4bit 同构但语义相反——**`:723` `requires_grad=True` 默认**（8-bit 可训练），`:724` `has_fp16_weights` 闸门。`_quantize`（`:737-748`）：`has_fp16_weights` 为真直接普通 `to`（`:738-739`）；否则 `int8_vectorwise_quant`（`:742-743`）后 CB/SCB 双存（`:744-746`，`self.data` 与 `self.CB` 同一张量）。`to()`（`:785-809`）用「data.dtype==int8」当已量化判据（`:788`），CPU→非 meta 才触发量化（`:790-793`）。

**`fix_4bit_weight_quant_state_from_module`（`:487`）**：state_dict 修复钩子——`:488-489` weight 已有 quant_state 即返回；`:491-494` 模块也没有就告警「先 .cuda()」；`:496-497` 注释点名 FSDP 转换会丢参数上的状态，因为模块注册在案所以能从模块侧找回；`:498` 断言 packed 形状 `[*, 1]`；`:499-501` 必要时把普通张量包成 Params4bit 再挂 `module.quant_state`。**每次 forward 第一行都调它**（`Linear4bit.forward` :610、`Embedding4bit.forward` :967）——廉价的恒稳守护。

**`Linear4bit`（`:504`）**：docstring `:506-511` 自我定位 QLoRA 基座＋「先 load fp16 权重、`.to(device)` 时量化」两步协议（示例 `:532-533`）。`__init__`（`:537-573`）：`:560-567` 把 nn.Linear 的 weight 换成 Params4bit（requires_grad=False、module=self）；`:571` 模块侧 `quant_state=None` 占位；**:573** `self.support_avx512bf16_for_cpu = has_avx512bf16()`——构造期就探测 CPU 能力。`set_compute_type`（`:575-591`）：fp32/bf16 输入直接切换 compute_dtype（`:576-579`）；fp16 输入＋compute_dtype 仍是默认 fp32 时告警「慢推理」（`:580-591`，单 batch 与批量两条文案）。`_save_to_state_dict`（`:593-607`）：`:598-603` 若处于 CPU 打包态先逆变换；**:605-607** 把 `quant_state.as_dict(packed=True)` 展开成 `weight.absmax`/`weight.quant_map` 等点分键塞进 state_dict（与 QuantState 十二键白名单对接）。**forward（`:609-637`）五步**：`:610` 修复钩子；**:613-620** CPU＋AVX512BF16＋推理＋输入无梯度＋尚未打包五个条件齐备才做 `_convert_weight_packed_for_cpu` 惰性重排；`:622-624` 首次调用定 compute_dtype；`:626-628` 输入升 compute_dtype；`:630-635` bias 手动 cast（注释 `:633` 自问「do we need to cast bias like this?」）；`:637` `bnb.matmul_4bit(x, weight, bias, quant_state)` 再转回输入原 dtype。**子类只改 quant_type**：`LinearFP4 :640`（super 传 "fp4"，`:670`）、`LinearNF4 :676`（docstring `:684-685` 指路 `create_normal_map`，链接却指向 TimDettmers 旧仓）。

**Embedding 家族**：`StableEmbedding :28`（docstring `:30`：为 NLP 训练稳定性设计，32-bit 优化器状态＋Xavier 初始化＋LayerNorm，forward 末端 `:131` `self.norm(emb)`）；`Embedding :134` 普通重导出。**`Embedding8bit`（`:833`）**：`:857` Int8Params 包权重；**`:859-860` `_save_to_state_dict` 直接 NotImplementedError（保存未实现）**；forward `:862-877` 纯 PyTorch：`F.embedding` 分别取 int8 行与行统计（`:872-873`），乘 `stats/127.0` 还原（`:875`）——不调任何原生内核。**`Embedding4bit`（`:880`）**：`:916` 构造传 `compress_statistics=None`（不是 False！）；`:924-928` embedding_dim 不整除 blocksize 时告警慢推理；**`_forward_with_partial_dequantize`（`:930-961`）是亮点**：先 `F.embedding` 只 gather 出要用的 packed 半行（`:933-938`）与对应 absmax 块（`:946-951`），deepcopy quant_state 换上 gather 后的 absmax（`:954-956`），再对**取出的子集**做 `dequantize_4bit`（`:958`）——「先查表后反量化」，大词表下省掉全量反量化；不可整除时退回全量反量化＋`F.embedding`（`:972-975`）；**`:963-964` 保存同样 NotImplementedError**。`EmbeddingFP4 :980`/`EmbeddingNF4 :999` 仍是 quant_type 薄壳。

**`Linear8bitLt`（`:1018`）**：`:1083` 建 `bnb.MatmulLtState`；`:1086-1090` threshold>0 且非 fp16 权重时开 `use_pool`（跨层离群池）；**:1092** `Int8Params(requires_grad=has_fp16_weights)`——梯度需求与权重形态绑定；`:1093` 注册 `maybe_rearrange_weight` 载入前钩子。`maybe_rearrange_weight :812`：`:815-816` LoRA 无权重场景放行；`:817` pop 出 `weight_format`；`:824-827` 数字编码经 `INVERSE_LINEAR_8BIT_WEIGHTS_FORMAT_MAPPING` 还原名；**:829-830` 现只支持 row**，其余格式 ValueError——col32/col_turing/col_ampere 都是历史遗物（映射表本体在 `bitsandbytes/utils.py:200-201`）。`_save_to_state_dict :1095-1117`：只额外存 SCB（注释 `:1098`：量化后的 CB 已经是 weight.data 本身）；`:1114/:1117` `weight_format=0`（row）仅为向后兼容而写。`_load_from_state_dict :1119-1157`：把 SCB 从 unexpected_keys 里捞回来（`:1140-1157`），未量化先加载则 `:1146-1149` RuntimeError「先 module.cuda() 再 load_state_dict」。`init_8bit_state :1159-1163` 把 CB/SCB 从参数搬进 state；forward（`:1180-1194`）：`:1181` 同步 is_training、`:1182-1183` weight 上有 CB 就搬家、`:1186-1187` bias 手动 cast、`:1189` `bnb.matmul`（设备分流总闸在 autograd 层）、**:1191-1192 推理末尾把 weight.data 指回 state.CB**。**`OutlierAwareLinear :1197`**：抽象基类半成品——`:1203-1207` 两个方法直接 NotImplementedError，`:1209-1220` forward 靠 `OutlierTracer`（utils.py）惰性找离群维再调子类的 quantize_weight。

**`parametrize.py`**：`Bnb4bitParametrization`（`:11`）持有 QuantState，`forward`（`:28-39`，`@torch.no_grad()`）就是 `F.dequantize_4bit`。两个入口：`replace_parameter_4bit_prequantized :42`（权重已量化，`:53` `QuantState.from_dict` 重建状态，`:56` `P.register_parametrization(..., unsafe=True)`）；`replace_parameter_4bit :62`（docstring `:80-81` 点名 MoE 场景「不改架构量化任意参数」，`:83` 实验性警告；`:111-116` 现场量化→**:119** 换成普通 `nn.Parameter(quantized_data, requires_grad=False)`→`:123` 注册参数化→`:126` 挂钩子）。`_register_parametrization_hooks :143`：`:145` `torch.__version__ >= (2, 5)` 才挂 state_dict 后钩子；**:157-165** 一段教科书注释——`always_call=True` 是性命攸关的：非重入 activation checkpointing 会在反向重算时中途抛异常提前终止 forward，普通 forward hook 会被跳过，导致 `parametrize._cache_enabled` 计数器每步泄漏一次，缓存永不清理＝**整个反量化模型常驻内存的泄漏（4 倍于 packed 体积）**；`:166-167` 成对挂 pre（`_enable :139` 加计数）与 post（`_disable :129`，`:134` 用 `max(0, ...)` 钳制防负数——注释 `:130-133` 解释负数是真值会永久停摆清理）。`_parametrized_state_dict_post_hook :170`：`:189-190` 把 `parametrizations.weight.original` 键改名回 `weight`；`:195-197` 从模块的参数化列表里找回 Bnb4bitParametrization；`:205-206` quant_state 各键以 `weight.<k>` 形式入 state_dict——与 Linear4bit 的序列化格式（`:605-607`）刻意对齐。

## 3 外部连接

- **对 functional/autograd**：量化入口 `bnb.functional.quantize_4bit`（`modules.py:383`）/`int8_vectorwise_quant`（`:743`）；forward 出口 `bnb.matmul_4bit`（`:637`）与 `bnb.matmul`（`:1189`）——即 autograd 层的 `matmul_4bit`/`matmul`（explain-03）；CPU 打包对 `_convert_weight_packed_for_cpu[_inverse]`（`:402/:407/:601/:620`）来自 functional.py。
- **对 QuantState 序列化契约**：`as_dict(packed=True)` 的十二键（modules.py:606、parametrize.py:205）与 `QuantState.valid_qs_keys`（functional.py:425-438）、utils.py 的 `pack_dict_to_tensor` 三方对齐；`fix_4bit_weight_quant_state_from_module` 负责加载侧闭环。
- **对 torch 内部 API**：`torch.Tensor._make_subclass`（`:233/:731`）、`torch._C._nn._parse_to`（`:425/:786/:1169`）、`torch.nn.utils.parametrize` 私有计数器 `P._cache_enabled`/`P._cache`（parametrize.py:134-136/:140）——两处踩进 PyTorch 未公开区域，版本升级风险点。
- **对生态**：transformers/accelerate 的 `load_in_4bit`/`bnb_4bit_compute_dtype` 参数最终落到 `Linear4bit(compute_dtype=...)`（`:575-591` 的告警文案直接使用 `bnb_4bit_compute_dtype` 字样）；`has_avx512bf16`（`:573`）经 functional.py:1798 探测 CPU 能力。
- **文档口径**：Linear4bit/Embedding4bit/Linear8bitLt docstring 的示例（`:532-533` 等）与 README 的三大特性描述一致；`LinearNF4:684-685` 的源码深链指向旧仓 TimDettmers/bitsandbytes（同 consts.py 的旧 URL 问题）。

## 4 数据流

**4-bit 推理冷启动**：`nn.Sequential(Linear4bit(...))` 构造（权重 fp16、Params4bit 未量化）→ `load_state_dict` 载入 fp16 权重 → `.to(0)` 触发 `Params4bit.to`（`:427-428`）→ `_quantize :381` → quantize_4bit 算子 → packed uint8 ＋ QuantState 双双落位，`module.quant_state` 同步（`:392-393`）。**首次 forward**：`fix_4bit :610`（通常空过）→ CPU 场景 `:613-620` 惰性打包 → compute_dtype 协商 `:622-628` → `matmul_4bit` → gemm_4bit 算子。**保存**：`_save_to_state_dict :593` 把 quant_state 展开成 `weight.absmax` 等键；**加载**：state_dict 的点分键由 PyTorch 物化成 weight 上的属性（Params4bit 的 property 层 `:271-318` 正是为此存在），quant_state 若在参数搬运中丢失则 `fix_4bit :487-501` 从模块侧修复。

**8-bit 训练（LLM.int8() 微调）**：`Linear8bitLt(has_fp16_weights=True)` → forward `:1189` `bnb.matmul` → MatMul8bitLt 边量化边算（explain-03）；`has_fp16_weights=False` 时 `.to(device)` 即量化（`Int8Params._quantize :737`），此后 SCB 随 checkpoint 往返（`:1095-1117` 存、`:1119-1157` 取）。

**parametrize 路径（MoE）**：`replace_parameter_4bit(experts.w1, "weight", quant_type="nf4")` → 就地量化＋换参数（`:111-119`）→ 访问 `experts.w1.weight` 时参数化自动 `dequantize_4bit`（`:39`）→ forward 前后钩子开关缓存（`:166-167`）→ 保存时后钩子把键名洗回标准格式（`:189-190`）——对宿主模型完全透明。

## 5 设计决策

- **状态住在参数里**：Params4bit/Int8Params 把量化配置与状态随身携带，模块 `.to()` 顺带完成量化——代价是要手写 pickle（`:244-259`）、deepcopy（Int8Params `:759-769`）、`__torch_function__`（`:446-484`）一整套 Tensor 子类协议；`module` 反向引用（`:241`）+ `fix_4bit` 钩子（`:487`）补偿「参数转换丢状态」的 FSDP 场景。
- **冻结与可训练的默认值分野**：Params4bit `requires_grad=False`（`:217`，QLoRA 冻结底座）vs Int8Params `requires_grad=True`（`:723`）vs Linear8bitLt 里 `requires_grad=has_fp16_weights`（`:1092`）——三个默认值各自对应一类用法，改默认前先想清楚语义。
- **两条 4-bit 路线并存**：Params4bit 子类路线（成熟，改模块类）与 parametrize 路线（实验，`parametrize.py:83` 自标 experimental，不动模块类）——后者序列化格式刻意与前者兼容（`:205-206` vs `modules.py:605-607`），为将来收敛留门。
- **惰性策略密集**：compute_dtype 首次 forward 才协商（`:622-624`）、CPU 打包首次推理才做（`:613-620`）、Embedding4bit 只反量化被 gather 的行（`:930-961`）、parametrize 缓存只在 forward 窗口内开（`:166-167`）——共同主题是把一次性开销推出构造期。
- **坑①（已核实）**：`Embedding8bit`/`Embedding4bit` 的 `_save_to_state_dict` 都 raise NotImplementedError（`:859-860/:963-964`）——量化嵌入层存不了盘，迁移工作流前必须知道。
- **坑②（已核实）**：`Embedding4bit` 构造传 `compress_statistics=None`（`:916`）而非 False——None 与 False 在 `quantize_4bit`（functional.py:889 `compress_statistics=False` 默认）里行为相同（都是假值），但语义上是个未收敛的痕迹。
- **坑③（已核实）**：`LinearNF4:685` 文档深链指向 TimDettmers 旧仓（同 `bitsandbytes/consts.py:11-12`、`functional.py` igemm 注释的旧域名家族）；`set_compute_type :633` 留有「TODO: do we need to cast bias like this?」的自问。
- **坑④（推断）**：`Linear8bitLt.forward` :1191-1192 推理时把 `weight.data` 指向 `state.CB`——同一张量双引用（`Int8Params._quantize :744-745` 的 self.data/self.CB 同款），任何对 weight.data 的原地写都会污染 state.CB，下游若不知情易踩。

## 6 新人提示

1. 读序：`Params4bit`（`:213-259` 子类协议→`:381-395` 量化→`:424-444` to 分流）→ `Linear4bit.forward :609-637` → `fix_4bit :487-501` → `Linear8bitLt :1018-1194` 对照两者差异 → 最后 `parametrize.py` 全文（最短，206 行，注释密度全仓最高）。
2. 「为什么我的 4-bit 层没量化」九成是没触发 `.to(device)`：查 `weight.bnb_quantized`（`:239`）；加载 checkpoint 报 SCB unexpected 也一样（`:1146-1149` 的报错文案就是标准答案：先 cuda 再 load）。
3. 排 fp16 推理慢：看 `set_compute_type :580-591` 的两条告警——compute_dtype 用 fp32 才慢，构造时传 `compute_dtype=torch.float16` 即消。
4. Embedding4bit 走了与 Linear4bit 不同的路：`_forward_with_partial_dequantize :930` 的「gather 后再反量化」是词表大、batch 小场景的省钱设计；调试维度不整除 blocksize 的问题先看 `:924-928` 告警是否出现过。
5. 想给自定义模块（非 Linear）加 4-bit：用 `parametrize.replace_parameter_4bit` 而不是自己包 Params4bit；务必确认 PyTorch ≥ 2.5（`:145` 的版本门）并读懂 `:157-165` 的缓存泄漏注释再用 activation checkpointing。
6. 序列化格式排查三入口：保存侧 `Linear4bit._save_to_state_dict :605-607` 与 `parametrize.py:189-206`、加载侧 `fix_4bit :487`；`weight.absmax` 点分键突然出现/消失都从这三处查起。
7. `OutlierAwareLinear :1197` 是未完成品（两个抽象方法 NotImplementedError），生产勿用；要复刻离群维度逻辑请直接看 `utils.py` 的 OutlierTracer 三件（explain-03 §2）。
