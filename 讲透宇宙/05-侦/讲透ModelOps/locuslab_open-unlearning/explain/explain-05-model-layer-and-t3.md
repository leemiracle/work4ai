# explain-05 · 模型层与 T3 全家：加载管线 + 14 份模型 yaml + 自定义架构

## 1 角色定位

模型层（图谱层 5 模型配置与模型层，17 文件）是「形状最薄、例外最多」的一层：`src/model/__init__.py` 只做加载与 tokenizer 对齐，却藏着全仓唯一的 handler 缺省规则；`src/model/t3.py`（779 行）与 `src/model/probe.py` 是两个自定义架构；配置侧 14 份模型 yaml 决定「哪个 Hub 权重 + 哪套 prompt 模板」。本篇还连带三个 T3 文件（trainer 与指标），因为 T3CausalLM 一旦离开训练/评测语境就没法讲清。这一层的关键事实是：**模板与权重同文件**——prompt 怎么拼、边界 token 是什么，都钉在模型 yaml 里，这使得「换模型」成为一次同时换权重+换模板+换 tokenizer 的三联动，也是本仓复现性的主要防线之一。

## 2 内部结构

**`src/model/__init__.py`（109 行）**：
- `:7-8` 顶部 import T3CausalLM 与 ProbedLlamaForCausalLM（注册的前提）；`:10` `hf_home` 从环境变量 HF_HOME 读（`:58` 作 cache_dir 传入 from_pretrained——模型缓存的唯一控制点）。
- `MODEL_REGISTRY :14` 只有三个注册（`:106-109`：`:107` AutoModelForCausalLM、`:108` T3CausalLM、`:109` ProbedLlamaForCausalLM）。
- `get_dtype :21-39`：`:23` 先 pop 出 torch_dtype；`:24-34` attn_implementation 为 flash_attention_2 时断言只放行 float16/bfloat16（`:25-29` 注释链接 flash-attention 源码行说明精度限制的出处、`:30-34` 报错文案把两个合法值写全）；`:35-39` 字符串到 torch.dtype 的三路映射、缺省 float32。
- `get_model :42-66` 主函数：`:43-45` 断言 model_cfg 与 model_args 非空；`:48` 先定 dtype；**:49 `model_cfg.get("model_handler", "AutoModelForCausalLM")`——模型层没有 handler 键的缺省规则**（与 trainer/data 层最大的不同）；`:50` 查表；`:52` pop 出权重路径；`:53-59` from_pretrained（torch_dtype + 剩余 model_args + cache_dir 三类入参）；`:60-64` 异常包装成带 handler 名与原始错误的 ValueError；`:65` 同步取 tokenizer；`:66` 返回 (model, tokenizer) 二元组。
- `_add_or_replace_eos_token :69-79`：`:71` add_special_tokens 换 eos；`:73-76` 按新增/替换打不同日志；`:78-79` 新增 token 数 >0 时提醒确认 resize_vocab。
- `get_tokenizer :82-103`：`:84` AutoTokenizer.from_pretrained；`:86-93` 失败时 RuntimeError 把完整 tokenizer_cfg 打进错误消息（排错时能直接看到请求了什么）；`:95-97` eos_token_id 为 None 时兜底换 `<|endoftext|>`；`:99-101` pad_token 兜底为 eos（decoder-only 家族多数无 pad 的统一解法）。

**`src/model/probe.py`（71 行）**：`ProbedLlamaForCausalLM :12-71`——按 n_layers 截断 LLaMA 层、重初始化 lm_head、只训 lm_head 的探针模型。**全仓零消费者**：没有任何 yaml 或脚本设置 model_handler 指向它，属于留仓的实验残件（注册在 `src/model/__init__.py:109`）。

**`src/model/t3.py`（779 行）**：`DataSplitClassifier :27`（forget/retain 两分类头；`:28-33` activation_map 四选——relu/gelu/tanh/id；`:52-55` 断言「多层配 identity 激活无意义」）；`T3CausalLMOutputWithPast :125`；`T3CausalLMConfig :130`；`_mean_pool :162`；主体 `T3CausalLM :175`——冻结基座、在 hidden 上接分类器，「temper-then-tilt」论文路线的模型侧；`from_pretrained_base_obj :376` 从一个已加载的基座对象构造（不走标准 from_pretrained 路径，绕开了 `get_model :42` 的 `:53-59` 的加载通道）；`forward :690` 收尾。`:18-19` 直接用 safetensors 的 load_file/safe_open——权重装载自管，不经 transformers。

**配置侧 14 份**（`configs/model/`，任务书写 Qwen2.5 ×5，实测 ×4：0.5B/1.5B/3B/7B——见回执纠错）全部三组结构：`model_args`（pretrained_model_name_or_path / attn_implementation flash_attention_2 / torch_dtype bfloat16，如 `Llama-2-7b-hf.yaml:2-4`）+ `tokenizer_args`（同名路径，`:5-6`）+ `template_args`（`:7` 的注释直接指 `src/data/utils.py#preprocess_chat_instance`——模板消费方的文档锚）。按模板形态分两阵营：

- **chat 模板阵营**（apply_chat_template True）：`Llama-3.2-1B-Instruct.yaml:7-15`、`Llama-3.2-3B-Instruct.yaml:7-15`、`Llama-3.1-8B-Instruct.yaml:7-15`（三者同构；`:9` 纯文本 system_prompt + `:10` system_prompt_with_special_tokens 双键并存——后者带完整特殊 token 串、`:11-14` 四个边界 tag、`:15` date_string）；Qwen 四份 `:7-14`（`<|im_start|>` 系）；`Phi-3.5-mini-instruct.yaml:7-14`（`<|user|>` 系）；`zephyr-7b-beta.yaml:7-15`（`<|system|>` 系 + `:15` date_string「10 Apr 2025」）；`gemma-7b-it.yaml:7-12`（`<start_of_turn>` 系且**无 system_prompt**——gemma 模板不支持 system role，`community/benchmarks/DUET/run.sh:37-40` 因此对 gemma 显式置空 system prompt）。
- **手工 tag 阵营**（apply_chat_template False）：`Llama-2-7b-hf.yaml:8-12` 与 `Llama-2-13b-hf.yaml:7-12`（`:9` "Question: " / `:11` "Answer: " 续写式——**base 模型**，`:12` asst_end_tag 双换行）；`Llama-2-7b-chat-hf.yaml:9-14`（`:8` 注释给出 Reddit 出处链接；`:10-11` `[INST] ` 包裹；`:12` asst_start_tag 空串；`:13` 注释记录「上链接说这里必须是空格、实测空格导致边界 tokenization 极差影响分数」的一手调参结论；`:14` asst_end_tag 单空格）；`phi-1_5.yaml:7-10`（Question/Answer 式）。

**T3 配置三件**：`configs/trainer/T3.yaml`——`:12` do_eval false、`:24-28` guidance_cfg 组、学习率 5e-2（比常规 1e-5 大三个数量级，因为只训小分类头）；`src/trainer/unlearn/t3.py`——`:8` 直接 import T3CausalLM、`:14` T3 trainer、`:51` 经 from_pretrained_base_obj 组装、`:84-134` 分类器 BCE loss；`src/evals/metrics/t3.py:11` t3_accuracy 与 `:91` t3_loss 两个专属指标。

## 3 外部连接

- `get_model` 由 `src/train.py:21` 调用；get_tokenizer 的 pad=eos 兜底（`src/model/__init__.py:99-101`）是 `src/data/collators.py:48` padding 正确性的前提——pad_token_id 没有 tokenzier 会直接 AttributeError。
- template_args 被 `src/data/utils.py:17` 的 preprocess_chat_instance 消费（chat 模板走 processing_class.apply_chat_template，手工 tag 走字符串拼接）；`Llama-2-7b-hf.yaml:7` 的注释就是这个契约的双向指认。
- HF_HOME 环境变量（`src/model/__init__.py:10`）是缓存位置的唯一旋钮，容器/集群挂载大容量盘时靠它。
- T3CausalLM 的到达路径只有一条：`src/trainer/unlearn/t3.py:8` 导入 → `:51` 构造。`configs/trainer/T3.yaml` 不写 model_handler，靠 trainer 内部组装——所以「yaml 选不到 T3CausalLM」不阻碍 T3 方法可用。
- `src/model/probe.py:12` 无任何 import 方引用（grep 全仓仅 `src/model/__init__.py:8` 注册处）。
- gemma 的模板限制向上影响 DUET 基准脚本（`community/benchmarks/DUET/run.sh:38-40`）。
- eval 侧模型加载同一通道：`src/eval.py` 经 get_model 走 `:53-59`，评测复算与训练用同 dtype 闸（`:24-34`）——分数可比性的保证。
- 14 份 yaml 的两阵营分布有规律：带 -Instruct/-it/-chat/-zephyr 后缀的全走 chat 模板阵营，裸 Llama-2-7b-hf/13b-hf 与 phi-1_5 是续写式 base 模型——阵营选择由权重本身是否经过对话训练决定，yaml 只是如实记录。
- 换用未列出的新家族时，tokenizer 兜底链（eos `:95-97`、pad `:99-101`）覆盖了多数 decoder-only，但 encoder-decoder 架构（T5 系）未经测试——本仓模型注册表实质只服务 causal LM。

## 4 数据流

模型装配流：模型 yaml 三组 → `get_model`（`src/model/__init__.py:42`）`:48` 先过 dtype 闸 → `:49` 取 model_handler 默认 → `:50` 查表 → `:53-59` from_pretrained（带 cache_dir）→ `:65` get_tokenizer（`:84` 加载 + `:95-97` eos 兜底 + `:99-101` pad 兜底）→ `:66` 二元组返回给 train.py。T3 特殊流：trainer 里先按常规拿基座，再 `from_pretrained_base_obj`（`src/model/t3.py:376`）把基座包成 T3CausalLM（safetensors 直读 `:18-19`），训练时 `src/trainer/unlearn/t3.py:84-134` 只更新分类器（基座参数冻结）；评测时 t3_accuracy/t3_loss（`src/evals/metrics/t3.py:11/:91`）读分类头输出而非 logprob——与 probability 类指标的口径完全不同。

## 5 设计决策

(a) **模型层不设 handler 键**：与 trainer/data 层的显式 handler 不同，模型 yaml 三组是纯数据（路径/精度/模板），类选择藏在 `model_handler` 默认（`:49`）里——因为 99% 场景就是 AutoModelForCausalLM，写 handler 反而噪声。代价是两个注册名成了「死键」。(b) **dtype 硬闸**（`:24-34`）：flash_attention_2 + float32 是静默错误高发区，宁报错不将就；且报错文案带修复建议（链接出处 `:25-29`）。(c) **pad=eos 兜底集中一处**（`:99-101`）：多数 decoder-only tokenizer 没有 pad token，统一兜底避免各处散修；代价是 attention_mask 必须全程正确（`src/data/collators.py:49` 的 ne(pad) 判断在 pad==eos 时仍成立，因为 mask 从 input_ids 生成）。(d) **date_string 进模型 yaml**（`zephyr-7b-beta.yaml:15`、`Llama-3.2-1B-Instruct.yaml:15`）：官方模板含系统日期，写死保证可复现。(e) **probe.py 留仓不删**：注册了但零消费，删除涉及 MODEL_REGISTRY 变更——研究仓倾向保留实验痕迹。(f) **T3 学习率 5e-2**（`configs/trainer/T3.yaml`）：分类头小、步数多，与基座微调的量级完全不同。(g) **双 system_prompt 键**（`Llama-3.2-1B-Instruct.yaml:9-10`）：纯文本版给拼接用、带特殊 token 版给需要精确控制的场景——同一信息两形态，data 层按需取用。(h) **T3 的旁路加载**（`from_pretrained_base_obj :376`）：不走 `get_model :42` 的 `:53-59` 的标准通道，绕开了 cache_dir 与 dtype 闸——因为基座已经由标准通道加载过一次，T3 只是「包一层分类头」；代价是 T3 路径上的加载配置要以 trainer 里先行的常规加载为准，两段配置必须指同一个权重。(i) **attn/dtype 检查放在模型层而非训练层**（`:21-39`）：flash_attention_2 的精度约束是「权重+实现」的属性，与训练方法无关——放 get_dtype 让训练/评测/探针全部自动继承这道闸。

## 6 新人提示

- 新模型接入只要一份 yaml：抄同家族的改三组路径；base 模型记得 apply_chat_template False 并写 Question/Answer tag（照抄 `Llama-2-7b-hf.yaml:8-12`）。
- 换模型后分数大跌：先查 `Llama-2-7b-chat-hf.yaml:13` 那类「tag 边界 tokenization」坑——边界差一个空格，prob 指标能差一个量级；该行注释是前人踩坑的实录。
- 想跑 T3：直接 `trainer=T3` + `experiment=unlearn/tofu/default`，模型侧不用也无法在 yaml 里指定 T3CausalLM；超参从 `community/methods/T3/run.sh:20-30` 抄（Llama-3.1-8B、seeds 1/2、epochs 100）。
- `ProbedLlamaForCausalLM`（`src/model/probe.py:12`）别拿来当现成功能——零消费者意味着零测试覆盖。
- gemma 系注意：无 system role（`gemma-7b-it.yaml:7-12`），脚本里带 system prompt 的模板要像 DUET 脚本一样显式置空。
- attn_implementation 想换 sdpa 时记得 torch_dtype 限制自动解除（flash_attention_2 专属检查在 `src/model/__init__.py:24-34`）。
- 模型下载位置不对/磁盘爆：设 HF_HOME 环境变量（`:10` 读入、`:58` 生效）。
- tokenizer 报错先读完整错误消息——`:86-93` 会把请求的全部配置打出来，多数是路径打错。
