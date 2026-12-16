# 讲透minimind-panorama（组索引）

MiniMind「从零训练 LLM」同类项目全景：38 个对照单元（karpathy 教学线 / 工业训练框架线 / 推理引擎与部署线 / 中文小模型线 / 多模态线）。2026-11-26 随 Agentic 方法论战役 P9 建组抓取。

## 总账

- **38 单元 = 34 仓 DeepWiki 全量（合计 1,109 页，逐仓 `deepwiki/_coverage-check.md` 100% 记录）+ 4 仓未收录走 repo-docs 兜底**（smolvlm / SmolLM2 / phi-4 / amber-train，README 或 HF 模型卡级）。
- 抓取日期全部 2026-11-26。本组为**知识快照层**：除 minimind 本体三仓（在 `../讲透minimind/`，已克隆）外均未克隆源码，slug 现状（改名/归档/404）以 P9 卡 §0 对照表为准。

## 状态表

| 单元目录 | GitHub slug | DeepWiki | repo-docs | 备注 |
|---|---|---|---|---|
| NVIDIA__Megatron-LM | NVIDIA/Megatron-LM | ✅ 86 页 | — | 工业训练框架，组内最大 |
| THUDM__slime | THUDM/slime | ✅ 86 页 | — | RL 后训练框架 |
| ollama__ollama | ollama/ollama | ✅ 63 页 | — | 推理引擎/部署 |
| huggingface__trl | huggingface/trl | ✅ 57 页 | — | 后训练库 |
| ggml-org__llama.cpp | ggml-org/llama.cpp | ✅ 53 页 | — | 推理引擎 |
| hiyouga__LLaMA-Factory | hiyouga/LLaMA-Factory | ✅ 53 页 | ✅ | 微调框架 |
| karpathy__nanochat | karpathy/nanochat | ✅ 53 页 | ✅ | 教学线最新作 |
| pytorch__executorch | pytorch/executorch | ✅ 52 页 | — | 端侧部署 |
| OpenBMB__MiniCPM | OpenBMB/MiniCPM | ✅ 42 页 | ✅ | 中文小模型 |
| OpenRLHF__OpenRLHF | OpenRLHF/OpenRLHF | ✅ 42 页 | ✅ | RL 后训练框架 |
| karpathy__nanoGPT | karpathy/nanoGPT | ✅ 36 页 | ✅ | 教学线 |
| microsoft__onnxruntime-genai | microsoft/onnxruntime-genai | ✅ 36 页 | — | 端侧部署 |
| QwenLM__Qwen2.5-VL | QwenLM/Qwen2.5-VL | ✅ 33 页 | ✅ | 多模态 |
| lmstudio-ai__lms | lmstudio-ai/lms | ✅ 29 页 | ✅ | 部署工具 |
| allenai__OLMo | allenai/OLMo | ✅ 28 页 | — | 开放训练全流程 |
| OpenBMB__MiniCPM-V | OpenBMB/MiniCPM-V | ✅ 27 页 | ✅ | 多模态 |
| huggingface__smollm | huggingface/smollm | ✅ 24 页 | ✅ | 小模型配方 |
| vikhyat__moondream | vikhyat/moondream | ✅ 24 页 | ✅ | 小型多模态 |
| huggingface__nanoVLM | huggingface/nanoVLM | ✅ 23 页 | — | 教学级多模态 |
| karpathy__llama2.c | karpathy/llama2.c | ✅ 22 页 | ✅ | 教学线 |
| QwenLM__Qwen3 | QwenLM/Qwen3 | ✅ 21 页 | ✅ | |
| DLLXW__baby-llama2-chinese | DLLXW/baby-llama2-chinese | ✅ 21 页 | ✅ | 中文小模型 |
| karpathy__llm.c | karpathy/llm.c | ✅ 20 页 | ✅ | 教学线 |
| google__gemma_pytorch | google/gemma_pytorch | ✅ 19 页 | ✅ | 已归档仓 |
| jzhang38__TinyLlama | jzhang38/TinyLlama | ✅ 19 页 | ✅ | 已归档仓 |
| charent__ChatLM-mini-Chinese | charent/ChatLM-mini-Chinese | ✅ 18 页 | ✅ | 中文小模型 |
| meta-llama__llama-models | meta-llama/llama-models | ✅ 17 页 | ✅ | |
| multimodal-art-projection__MAP-NEO | multimodal-art-projection/MAP-NEO | ✅ 17 页 | ✅ | 开放训练 |
| facebookresearch__MobileLLM | facebookresearch/MobileLLM | ✅ 15 页 | ✅ | 端侧小模型 |
| EleutherAI__pythia | EleutherAI/pythia | ✅ 14 页 | ✅ | 解释性基座 |
| meta-llama__llama | meta-llama/llama | ✅ 14 页 | ✅ | |
| karpathy__makemore | karpathy/makemore | ✅ 13 页 | ✅ | 教学线 |
| karpathy__micrograd | karpathy/micrograd | ✅ 13 页 | ✅ | 教学线 |
| huggingface__picotron | huggingface/picotron | ✅ 19 页 | — | 教学级预训练 |
| huggingface__smolvlm | huggingface/smolvlm | ❌ 未收录 | ✅ 模型卡 | |
| HuggingFaceTB__SmolLM2 | HuggingFaceTB/SmolLM2 | ❌ 未收录 | ✅ 模型卡 | |
| microsoft__phi-4 | microsoft/phi-4 | ❌ 未收录 | ✅ 模型卡 | |
| LLM360__amber-train | LLM360/amber-train | ❌ 未收录 | ✅ README | 开放训练全流程 |

- understand 图谱/onboarding/explain 全组未做；按战役口径（组级提炼卡，不逐仓审计、不克隆新仓），待用户裁决是否升级。

## 提炼卡

| 卡 | 内容 | 路径 |
|---|---|---|
| P9 | 全景对照卡（证据分级 A-E；§0 目录短名→仓→本机证据形态对照表＝本组权威索引） | `/usr-data/data2/aiplus/agentic-books/projects/p9-minimind-panorama.md` |
| P8 | minimind 本体三仓深析 | `/usr-data/data2/aiplus/agentic-books/projects/p8-minimind-deepdive.md` |
