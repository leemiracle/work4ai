# DeepWiki 索引 — FireRedTeam/FireRedTTS3

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-12
> 结构 24 页 · 全文 151253 字符

- [1 FireRedTTS3 Overview](1-fireredtts3-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Supported Languages and Dialects](1.2-supported-languages-and-dialects.md)
- [2 System Architecture](2-system-architecture.md)
  - [2.1 RedAE: Audio Autoencoder](2.1-redae-audio-autoencoder.md)
  - [2.2 LLM Backbone: Autoregressive Generation](2.2-llm-backbone-autoregressive-generation.md)
  - [2.3 DiT: Diffusion Transformer Decoder](2.3-dit-diffusion-transformer-decoder.md)
  - [2.4 PatchEncoder and Rotary Embeddings](2.4-patchencoder-and-rotary-embeddings.md)
- [3 CAM++ Speaker Embedding](3-cam-speaker-embedding.md)
  - [3.1 CAMPPlus Model Architecture](3.1-campplus-model-architecture.md)
  - [3.2 CamppEmbedding Inference Interface](3.2-camppembedding-inference-interface.md)
- [4 Public API: Core Pipeline](4-public-api-core-pipeline.md)
  - [4.1 FireRedTTS3 Base: Zero-Shot Voice Cloning](4.1-fireredtts3-base-zero-shot-voice-cloning.md)
  - [4.2 FireRedTTS3Instruct: Instruction-Driven Tasks](4.2-fireredtts3instruct-instruction-driven-tasks.md)
- [5 Text Frontend Pipeline](5-text-frontend-pipeline.md)
  - [5.1 Text Cleaning and Segmentation](5.1-text-cleaning-and-segmentation.md)
  - [5.2 LLM-Based Text Normalization](5.2-llm-based-text-normalization.md)
  - [5.3 LLM TN Language Templates](5.3-llm-tn-language-templates.md)
  - [5.4 WeText Rule-Based Normalizer and Tokenizer](5.4-wetext-rule-based-normalizer-and-tokenizer.md)
- [6 ChatML Prompt Formatting](6-chatml-prompt-formatting.md)
- [7 Utilities and Infrastructure](7-utilities-and-infrastructure.md)
  - [7.1 Project Layout and Configuration](7.1-project-layout-and-configuration.md)
  - [7.2 Dependencies and Hardware Requirements](7.2-dependencies-and-hardware-requirements.md)
- [8 Glossary](8-glossary.md)
