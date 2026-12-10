# explain-05 · 推理引擎后端（图谱层 6，10 文件）

## 角色定位

这一层是「独立推理引擎的进程内后端」，共同特点是本地起引擎直接读 logits：vLLM（824 行，仓内最大引擎后端）、SGLang（533 行）、TensorRT-LLM（631 行）三大引擎，ONNX 系三变体（genai/ort/winml），以及走 llama-server HTTP 的 GGUF（307 行）。与层 5 的区别：不依赖 transformers 的 `generate`/前向，而是把请求翻译成引擎自己的 API（`LLM.generate`/`sgl.Engine`/`Generator`），批量调度交给引擎。全部继承 `TemplateLM`（`lm_eval/api/model.py:356`）或 `LM`，共用层 5 的标准件库 `lm_eval/models/utils.py`。

## 内部结构

- **`lm_eval/models/vllm_causallms.py`（824 行）**：`VLLM(TemplateLM)`（`lm_eval/models/vllm_causallms.py:59`）。文件头部 `lm_eval/models/vllm_causallms.py:37`-`lm_eval/models/vllm_causallms.py:48` 是按 vLLM 版本二选一的导入块（新 API 失败回落旧 API，PR 30200/29793 的过渡期产物）；数据并行由 `data_parallel_size`（`lm_eval/models/vllm_causallms.py:82`）触发，`lm_eval/models/vllm_causallms.py:127` 起检查 Ray 可用性并把引擎包成 actor；三大入口 `loglikelihood_rolling`（`lm_eval/models/vllm_causallms.py:478`）、`generate_until`（`lm_eval/models/vllm_causallms.py:547`）、以及打分结果解析 `_parse_logprobs`（`lm_eval/models/vllm_causallms.py:725`）。多模态变体 `VLLM_VLM(VLLM)`（`lm_eval/models/vllm_vlms.py:33`，装饰器注册名 `vllm-vlm` 在 `lm_eval/models/vllm_vlms.py:32`）。
- **`lm_eval/models/sglang_causallms.py`（533 行）**：`SGLangLM(TemplateLM)`（`lm_eval/models/sglang_causallms.py:34`），`__init__` 里直接进程内起引擎 `sgl.Engine(**self.model_args)`（`lm_eval/models/sglang_causallms.py:111`）；`loglikelihood_rolling` 在 `lm_eval/models/sglang_causallms.py:124`、`generate_until` 在 `lm_eval/models/sglang_causallms.py:193`。
- **`lm_eval/models/trtllm_causallms.py`（631 行）**：`TRTLLM(TemplateLM)`（`lm_eval/models/trtllm_causallms.py:37`），经 tensorrt_llm 的 runtime 跑编码器-打分器两段式。
- **ONNX 系**：lm-eval 侧逻辑（prompt 编码、循环打分、停止判据）全部收在 `_ONNXLMBase`（`lm_eval/models/_onnx_base.py:43`，311 行）；三个变体只换执行提供器——`onnxruntime_genai.py`（`lm_eval/models/onnxruntime_genai.py:43`，151 行，ONNX Runtime GenAI）、`onnxruntime_ort.py`（`lm_eval/models/onnxruntime_ort.py:71`，303 行，经典 ORT）、`winml.py`（`lm_eval/models/winml.py:25`，152 行，Windows ML）。
- **`lm_eval/models/gguf.py`（307 行）**：`GGUFLM(LM)`（`lm_eval/models/gguf.py:24`）不走本地前向，而是 HTTP 调 llama.cpp 的 llama-server；精确打分靠 `logit_bias` 把目标 token 概率顶满：常量 `_FORCE_TOKEN_BIAS = 100`（`lm_eval/models/gguf.py:20`），payload 组装在 `lm_eval/models/gguf.py:190`；三大入口 `loglikelihood`（`lm_eval/models/gguf.py:257`）、`generate_until`（`lm_eval/models/gguf.py:294`）、`loglikelihood_rolling`（`lm_eval/models/gguf.py:304`）。
- **`lm_eval/models/sglang_generate_API.py`（100 行）**：归层 6 的特例——它继承层 7 的 `LocalCompletionsAPI`（类定义 `lm_eval/models/sglang_generate_API.py:9`），走 SGLang 的 OpenAI 兼容服务接口而非进程内引擎；按「对接的引擎」归层。

## 外部连接

- **向上**：三大引擎后端实现 `TemplateLM` 的打分样板（`lm_eval/api/model.py:356`），被 `get_model`（`lm_eval/api/registry.py:613`）按 `vllm`/`sglang`/`trtllm` 等注册名取用。
- **横向共享**：`loglikelihood_rolling` 的窗口切分用 `get_rolling_token_windows`（`lm_eval/utils.py:335`）；生成参数合并走 `normalize_gen_kwargs`（`lm_eval/models/utils.py:657`）。
- **文档对接**：vLLM 快速开始 `README.md:456`、SGLang `README.md:480`、ONNX Runtime GenAI `README.md:505`、Windows ML `README.md:561`。
- **依赖边界**：引擎 import 全部在模块顶层 try 或延迟到 `__init__`——`pip install -e .` 内核不装引擎；vLLM 的版本分叉导入（`lm_eval/models/vllm_causallms.py:37`）是引擎 API 漂移的直接疤痕。

## 数据流

vLLM 线：`--model vllm --model_args pretrained=...,tensor_parallel_size=2` → `VLLM.__init__` 起 `LLM` 引擎（多卡时 Ray actor 化，`lm_eval/models/vllm_causallms.py:127`）→ 主循环发 Instance 批 → `generate_until`（`lm_eval/models/vllm_causallms.py:547`）转 `SamplingParams`（stop/max_tokens/temperature 从任务 YAML 与 CLI 合并）→ 引擎批量调度 → `_parse_logprobs`（`lm_eval/models/vllm_causallms.py:725`）把 prompt_logprobs 转成 `(logprob, is_greedy)`。打分线（loglikelihood）：`TemplateLM` 样板拼「上下文＋续写」→ 用 `prompt_logprobs=1` 跑一次「生成 0 token」的前向 → 取续写段的 logprob。GGUF 线不同：对每个候选续写发一次带 `logit_bias`（`lm_eval/models/gguf.py:190`）的请求，用被顶满的概率差还原 loglikelihood——精确但有网络往返成本。

## 设计决策

- **「引擎管批、harness 管语义」**：三引擎后端都不自建调度器，把整批请求交给引擎的连续批处理——评测吞吐的上限由引擎决定，harness 只保证语义（PPL 对齐、停止判据、seed）正确。
- **基类吸收差异**：ONNX 三变体的全部 lm-eval 逻辑在 `_ONNXLMBase`（`lm_eval/models/_onnx_base.py:43`），变体文件百行级——与层 5「子类薄、基类厚」同构。
- **GGUF 的 logit_bias 技巧**（`lm_eval/models/gguf.py:20`）：llama-server 不暴露 logits，用 +100 的 bias 强制目标 token 后读它的采样概率——把「不可观测」变成「近似可观测」，是接口受限下的务实解。
- **版本分叉导入**（`lm_eval/models/vllm_causallms.py:37`）：上游 vLLM API 变动频繁，try/except 双导入保兼容，代价是死代码分支与静态分析困难。
- **`sglang_generate_API.py` 双归**：同一家引擎既可进程内（层 6 的 `SGLangLM`）也可服务化（本文件走 OpenAI 兼容层）——图谱按对接方式分层，读者需注意这一语义。

## 新人提示

排「vLLM 打分与 HF 对不上」先看 `_parse_logprobs`（`lm_eval/models/vllm_causallms.py:725`）与 `TemplateLM` 的 token 边界——prompt_logprobs 的首 token 语义（无前文则 None）是最常见的错位点。多卡/多机数据并行读 `lm_eval/models/vllm_causallms.py:82` 的参数族与 `lm_eval/models/vllm_causallms.py:127` 的 Ray 检查，别与张量并行混淆（前者复制引擎分请求数，后者切分模型）。ONNX 三件选型：新硬件走 genai（`lm_eval/models/onnxruntime_genai.py:43`）、旧模型走 ort（`lm_eval/models/onnxruntime_ort.py:71`）、Windows 应用商店场景走 winml（`lm_eval/models/winml.py:25`）。GGUF 后端只适合小规模验证，N 请求×M 候选的 logit_bias 往返在高并发下极慢（`lm_eval/models/gguf.py:257`）。
