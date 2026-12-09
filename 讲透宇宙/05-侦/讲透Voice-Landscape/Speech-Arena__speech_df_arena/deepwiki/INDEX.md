# DeepWiki 索引 — Speech-Arena/speech_df_arena

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-12-09
> 结构 15 页 · 全文 102743 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Requirements & Specification](1.2-requirements-specification.md)
- [2 Evaluation Pipeline](2-evaluation-pipeline.md)
  - [2.1 CLI Entry Point (evaluate.py)](2.1-cli-entry-point-evaluate.py.md)
  - [2.2 Evaluation Orchestrator (evaluation_helper.py)](2.2-evaluation-orchestrator-evaluation-helper.py.md)
  - [2.3 Metrics Engine (metrics.py)](2.3-metrics-engine-metrics.py.md)
- [3 Data Layer](3-data-layer.md)
  - [3.1 DataModule & Dataset](3.1-datamodule-dataset.md)
  - [3.2 Protocol Files](3.2-protocol-files.md)
  - [3.3 Audio Augmentation](3.3-audio-augmentation.md)
- [4 Model Zoo](4-model-zoo.md)
  - [4.1 Raw-Waveform Models](4.1-raw-waveform-models.md)
  - [4.2 SSL-Based Models](4.2-ssl-based-models.md)
- [5 Glossary](5-glossary.md)

## 附：结构清单外的页
- [Noise Augmentation](x1-noise-augmentation.md)
- [Perturbation Augmentation](x2-perturbation-augmentation.md)
- [VoIP Augmentation](x3-voip-augmentation.md)
