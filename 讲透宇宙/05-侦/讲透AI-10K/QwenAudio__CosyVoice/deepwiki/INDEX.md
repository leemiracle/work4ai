# DeepWiki 索引 — QwenAudio/CosyVoice

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-19
> 结构 24 页 · 全文 172482 字符

- [1 CosyVoice Overview](1-cosyvoice-overview.md)
  - [1.1 Getting Started & Quick Inference](1.1-getting-started-quick-inference.md)
  - [1.2 Inference Modes & API Reference](1.2-inference-modes-api-reference.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 Frontend & Text/Audio Preprocessing](2.1-frontend-text-audio-preprocessing.md)
  - [2.2 LLM: Speech Token Generation](2.2-llm-speech-token-generation.md)
  - [2.3 Flow Matching: Acoustic Feature Generation](2.3-flow-matching-acoustic-feature-generation.md)
  - [2.4 HiFiGAN Vocoder: Waveform Synthesis](2.4-hifigan-vocoder-waveform-synthesis.md)
  - [2.5 Transformer Building Blocks](2.5-transformer-building-blocks.md)
  - [2.6 Tokenizer & Special Tokens](2.6-tokenizer-special-tokens.md)
- [3 Inference Orchestration & Streaming](3-inference-orchestration-streaming.md)
  - [3.1 CosyVoiceModel: Threaded Pipeline & Cache Management](3.1-cosyvoicemodel-threaded-pipeline-cache-management.md)
  - [3.2 Optimization Backends: JIT, TensorRT & vLLM](3.2-optimization-backends-jit-tensorrt-vllm.md)
- [4 Serving Runtimes](4-serving-runtimes.md)
  - [4.1 Python Runtimes: FastAPI & gRPC](4.1-python-runtimes-fastapi-grpc.md)
  - [4.2 Triton Inference Server & TensorRT-LLM Runtime](4.2-triton-inference-server-tensorrt-llm-runtime.md)
- [5 Training & Fine-Tuning](5-training-fine-tuning.md)
  - [5.1 Data Pipeline & Preparation](5.1-data-pipeline-preparation.md)
  - [5.2 Training Execution & Configuration](5.2-training-execution-configuration.md)
  - [5.3 DPO & GRPO Reinforcement Learning Fine-Tuning](5.3-dpo-grpo-reinforcement-learning-fine-tuning.md)
- [6 Infrastructure & DevOps](6-infrastructure-devops.md)
  - [6.1 Docker & Container Setup](6.1-docker-container-setup.md)
  - [6.2 CI/CD, Utilities & Third-Party Dependencies](6.2-ci-cd-utilities-third-party-dependencies.md)
- [7 Glossary](7-glossary.md)
