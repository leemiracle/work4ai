# DeepWiki 索引 — voicute/onnx-wakeword

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-12-09
> 结构 20 页 · 全文 126593 字符

- [1 Project Overview](1-project-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Repository Structure](1.2-repository-structure.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 Audio Processing Pipeline](2.1-audio-processing-pipeline.md)
  - [2.2 Inference Engine](2.2-inference-engine.md)
  - [2.3 Detection Logic (L1–L5 Filtering)](2.3-detection-logic-l1-l5-filtering.md)
- [3 Platform Implementations](3-platform-implementations.md)
  - [3.1 Web (Browser) Implementation](3.1-web-browser-implementation.md)
  - [3.2 Android Implementation](3.2-android-implementation.md)
  - [3.3 Python / Linux Implementation](3.3-python-linux-implementation.md)
  - [3.4 ESP32 / Embedded Implementation](3.4-esp32-embedded-implementation.md)
  - [3.5 TFLite Inference on 32-bit ARM (Raspberry Pi)](3.5-tflite-inference-on-32-bit-arm-raspberry-pi.md)
- [4 Models and Configuration](4-models-and-configuration.md)
  - [4.1 model_info.json Schema](4.1-model-info.json-schema.md)
  - [4.2 Pre-trained Wake Word Models](4.2-pre-trained-wake-word-models.md)
- [5 Testing and Evaluation](5-testing-and-evaluation.md)
  - [5.1 False Alarm Benchmarking (bench_fa.py)](5.1-false-alarm-benchmarking-bench-fa.py.md)
  - [5.2 Layer-Specific Testing (test_l2_fa.py) and mic_test.py](5.2-layer-specific-testing-test-l2-fa.py-and-mic-test.py.md)
- [6 Glossary](6-glossary.md)
