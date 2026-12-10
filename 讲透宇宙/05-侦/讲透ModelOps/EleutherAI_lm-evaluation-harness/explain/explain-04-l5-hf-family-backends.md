# explain-04 · HF 系与厂商加速后端（图谱层 5，14 文件）

## 角色定位

这一层是「基于 transformers 与厂商框架的本地后端」：`HFLM`（1,782 行的 `lm_eval/models/huggingface.py`）是全仓最重的单一后端，也是其余本地后端的模板；八个直接子类覆盖多模态/音频/状态空间模型/转向生成等变体；optimum 三件（Habana/OpenVINO/IPEX）与 megatron/nemo/neuron 是各硬件线特化。全部经 `@register_model`（`lm_eval/api/registry.py:587`）注册、由主循环按 `--model` 名实例化。共用底座是 `lm_eval/models/utils.py`（987 行）与 `lm_eval/models/utils_hf.py`（129 行）的「标准件库」——`lm_eval/models` 下十七个文件导入其一。

## 内部结构

- **`lm_eval/models/huggingface.py`（1,782 行）**：`HFLM(TemplateLM)`（`lm_eval/models/huggingface.py:62`，装饰器注册名 `hf-auto`/`hf`/`huggingface` 在 `lm_eval/models/huggingface.py:61`）。骨架：`__init__`（`lm_eval/models/huggingface.py:72`）处理 pretrained/device/dtype/修订版加载；`tok_encode`（`lm_eval/models/huggingface.py:1040`）统一 tokenize（含 add_special_tokens 双态）；`_model_call`（`lm_eval/models/huggingface.py:1111`）单批前向；三大入口 `loglikelihood`（`lm_eval/models/huggingface.py:1214`）、`loglikelihood_rolling`（`lm_eval/models/huggingface.py:1226`）、`generate_until`（`lm_eval/models/huggingface.py:1574`）。
- **八个直接子类**：`HFMultimodalLM`（`lm_eval/models/hf_vlms.py:30`，750 行模块，多模态 VLM 线）、`HFAUDIOLMQWEN`（`lm_eval/models/hf_audiolm.py:22`，音频）、`SteeredModel`（`lm_eval/models/hf_steered.py:67`，激活转向）、`MambaLMWrapper`（`lm_eval/models/mamba_lm.py:10`，状态空间模型改连续 PPL）、`Mistral3LM`（`lm_eval/models/mistral3.py:33`）、`HabanaLM`（`lm_eval/models/optimum_habana.py:18`）、`IPEXLM`（`lm_eval/models/optimum_ipex.py:13`）、`OptimumLM`（`lm_eval/models/optimum_lm.py:14`）。共同模式：只覆写与父类不同的少量方法（如 tokenizer 行为或生成参数），其余全靠 `HFLM`。
- **直系 LM 两件**：`MegatronLMEval`（`lm_eval/models/megatron_lm.py:134`，1,350 行）与 `NeMoLM`（`lm_eval/models/nemo_lm.py:168`，548 行）不走 TemplateLM，直接继承 `LM`——它们的推理入口是框架内 mcore/nemo 的生成器，自带 batch 管理。
- **神经元线**：`NEURON_HF`（`lm_eval/models/neuron_optimum.py:126`，685 行模块）基于 optimum-neuron；注意 `lm_eval/models/neuron_optimum.py:23` 的 `from optimum.neuron import NeuronModelForCausalLM`（导入失败时 `lm_eval/models/neuron_optimum.py:27` 设成 `object`）。
- **标准件库 `lm_eval/models/utils.py`（987 行）**：`Collator`（`lm_eval/models/utils.py:238`）拼不定长批；`configure_pad_token`（`lm_eval/models/utils.py:506`）自动补 pad token；停止判据 `handle_stop_sequences`（`lm_eval/models/utils.py:641`）与 `normalize_gen_kwargs`（`lm_eval/models/utils.py:657`）；截断三向 `truncate_tokens`（`lm_eval/models/utils.py:851`）/`maybe_truncate`（`lm_eval/models/utils.py:870`）；`postprocess_generated_text`（`lm_eval/models/utils.py:943`）收尾清洗。`lm_eval/models/utils_hf.py`：`pad_and_concat`（`lm_eval/models/utils_hf.py:8`）、`get_dtype`（`lm_eval/models/utils_hf.py:64`）、`stop_sequences_criteria`（`lm_eval/models/utils_hf.py:114`，HF `StoppingCriteria` 封装）。

## 外部连接

- **向上**：继承 `TemplateLM`（`lm_eval/api/model.py:356`），实现三大方法（`lm_eval/api/model.py:40`/`lm_eval/api/model.py:58`/`lm_eval/api/model.py:100`）；被 `get_model`（`lm_eval/api/registry.py:613`）按名取用。
- **横向**：`loglikelihood_rolling` 的窗口切分共用 `get_rolling_token_windows`（`lm_eval/utils.py:335`）；停止序列生成共用 `lm_eval/models/utils.py:641`。
- **注册通道**：装饰器（`lm_eval/models/huggingface.py:61`）之外还有 `MODEL_MAPPING` 37 条惰性路径（`lm_eval/models/__init__.py:26`-`lm_eval/models/__init__.py:62`）——但其中三条失配：`hf-audiolm-qwen`（`lm_eval/models/__init__.py:33`）与 `ipex`（`lm_eval/models/__init__.py:38`）指向不存在的类名，实例化即 `AttributeError`（惰性路径解析落点 `lm_eval/api/registry.py:115` 的 `getattr(importlib.import_module(...), ...)`）；`neuronx`（`lm_eval/models/__init__.py:47`）能解析但拿到的是 `lm_eval/models/neuron_optimum.py:23` 导入的上游 optimum 类而非 `NEURON_HF` 包装。
- **README 对接**：transformers 快速开始在 `README.md:118`，Habana 支持矩阵行在 `README.md:627`。

## 数据流

以 `--model hf --model_args pretrained=gpt2` 为例：`get_model("hf")` → `HFLM.__init__`（`lm_eval/models/huggingface.py:72`）用 `AutoModel`/`AutoTokenizer` 加载权重 → 评测循环发来 `Instance` 批 → `loglikelihood`（`lm_eval/models/huggingface.py:1214`）把「上下文＋续写」交给 `TemplateLM` 的样板拼成单前向（teacher-forced，续写位置取 logprob）→ `_model_call`（`lm_eval/models/huggingface.py:1111`）出 logits → `(logprob, is_greedy)` 回填。`generate_until` 线（`lm_eval/models/huggingface.py:1574`）则走 HF `generate`：`Collator`（`lm_eval/models/utils.py:238`）拼批→`stop_sequences_criteria`（`lm_eval/models/utils_hf.py:114`）管停止→`maybe_truncate`（`lm_eval/models/utils.py:870`）截到 `max_gen_toks`。多卡时 `world_size>1` 由主循环分片（`lm_eval/evaluator.py:671`）。

## 设计决策

- **HFLM 是「参考实现」而非「最优实现」**：1,782 行里塞了 GPTQ/PEFT/修订版/多后端 dtype 全部开关，任何引擎后端（层 6）都以它为行为基准对照。
- **子类薄、基类厚**：`lm_eval/models/mistral3.py`（96 行）这类子类只调 tokenizer 与生成参数——变体成本被压到百行级。
- **厂商线各自独立文件**而非条件分支：Habana/IPEX/OpenVINO/Neuron/Megatron/NeMo 各一文件（`lm_eval/models/optimum_habana.py:18` 等），依赖缺失时 try-import 降级（`lm_eval/models/neuron_optimum.py:27` 的 `object` 兜底是代表）。
- **标准件下沉**：截断/停止/批拼等 17 个文件共用的逻辑收在 `lm_eval/models/utils.py`，避免后端各自实现漂移。
- **`hf-auto` 注册名**：映射表里直指 `HFLM`（`lm_eval/models/__init__.py:34`），`HFLM` 的 `backend` 参数（`lm_eval/models/huggingface.py:75`，Literal `"default"/"causal"/"seq2seq"`）默认按模型 config 自动判定 decoder-only（causal）或 encoder-decoder（seq2seq）（判定逻辑 `lm_eval/models/huggingface.py:342`），是 README 推荐的默认入口。

## 新人提示

读 `HFLM` 先跳过 `__init__`（`lm_eval/models/huggingface.py:72` 起约 430 行、到 `lm_eval/models/huggingface.py:505` 都是构造与参数预处理），直接从 `lm_eval/models/huggingface.py:1214` 的 `loglikelihood` 入，配合 `TemplateLM._encode_pair` 理解「上下文＋续写」的 token 边界问题（这是 PPL 对齐 bug 的高发区）。改生成行为先查 `lm_eval/models/utils.py:657` 的 `normalize_gen_kwargs`——`until`/`max_gen_toks` 在 CLI、任务 YAML、后端三层都可设，最终值在这里合并。用 `--model hf-audiolm-qwen` 或 `ipex` 前先看 `lm_eval/models/__init__.py:33` 的失配条目（实例化即报错，需改映射或用装饰器注册名）。多模态走 `lm_eval/models/hf_vlms.py:30` 且后端只认 `hf-multimodal`/`vllm-vlm`（`lm_eval/evaluator.py:531`）。
