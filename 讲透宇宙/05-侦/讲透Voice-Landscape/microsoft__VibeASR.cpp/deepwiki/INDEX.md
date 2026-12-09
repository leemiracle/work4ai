# DeepWiki 索引 — microsoft/VibeASR.cpp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-12-09
> 结构 24 页 · 全文 142428 字符

- [1 VibeASR.cpp Overview](1-vibeasr.cpp-overview.md)
  - [1.1 System Architecture and Design Principles](1.1-system-architecture-and-design-principles.md)
  - [1.2 Getting Started: Build and Setup](1.2-getting-started-build-and-setup.md)
- [2 Inference Pipeline](2-inference-pipeline.md)
  - [2.1 Batch Inference: asr_infer](2.1-batch-inference-asr-infer.md)
  - [2.2 Streaming Server: asr_stream_server](2.2-streaming-server-asr-stream-server.md)
  - [2.3 Gradio Web Demo](2.3-gradio-web-demo.md)
- [3 VAE Audio Encoder](3-vae-audio-encoder.md)
  - [3.1 VAE Model Architecture and C++ API](3.1-vae-model-architecture-and-c-api.md)
  - [3.2 VAE SIMD Kernels (I8_S MAD)](3.2-vae-simd-kernels-i8-s-mad.md)
- [4 Language Model Decoder](4-language-model-decoder.md)
  - [4.1 LM SIMD Kernels (I2_S MAD)](4.1-lm-simd-kernels-i2-s-mad.md)
  - [4.2 Prompt Construction and Multimodal Prefill](4.2-prompt-construction-and-multimodal-prefill.md)
  - [4.3 BitNet Integration and llama.cpp Backend](4.3-bitnet-integration-and-llama.cpp-backend.md)
- [5 Model Conversion and Quantization Pipeline](5-model-conversion-and-quantization-pipeline.md)
  - [5.1 VAE Conversion: convert_vae_to_gguf.py](5.1-vae-conversion-convert-vae-to-gguf.py.md)
  - [5.2 LM Conversion: convert_lm_to_gguf.py and convert-ms-to-gguf-bitnet.py](5.2-lm-conversion-convert-lm-to-gguf.py-and-convert-ms-to-gguf-bitnet.py.md)
- [6 Utilities and Platform Portability](6-utilities-and-platform-portability.md)
  - [6.1 Audio I/O: audio_io.h and dr_wav.h](6.1-audio-i-o-audio-io.h-and-dr-wav.h.md)
  - [6.2 Platform Compatibility: time_compat.h](6.2-platform-compatibility-time-compat.h.md)
- [7 Project Governance and Community](7-project-governance-and-community.md)
  - [7.1 Contributing and Support](7.1-contributing-and-support.md)
  - [7.2 License](7.2-license.md)
- [8 Glossary](8-glossary.md)
