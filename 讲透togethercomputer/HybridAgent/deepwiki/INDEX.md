# DeepWiki 索引 — togethercomputer/HybridAgent

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-12-02
> 结构 24 页 · 全文 156288 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 Concepts: Latent Mode, Text Mode and Working Memory](1.2-concepts-latent-mode-text-mode-and-working-memory.md)
- [2 hybrid_agent Core Package](2-hybrid-agent-core-package.md)
  - [2.1 Model and HybridLink](2.1-model-and-hybridlink.md)
  - [2.2 Hybrid Generation Engine](2.2-hybrid-generation-engine.md)
  - [2.3 Tooling Subsystem](2.3-tooling-subsystem.md)
  - [2.4 System Prompt and Trajectory Format](2.4-system-prompt-and-trajectory-format.md)
- [3 Batch Inference](3-batch-inference.md)
  - [3.1 run_batch CLI and Options](3.1-run-batch-cli-and-options.md)
  - [3.2 Multi-GPU Sharding and Output Records](3.2-multi-gpu-sharding-and-output-records.md)
- [4 HybridSFT Training](4-hybridsft-training.md)
  - [4.1 Data Pipeline and Tokenization](4.1-data-pipeline-and-tokenization.md)
  - [4.2 Training Stages and Trainer](4.2-training-stages-and-trainer.md)
  - [4.3 Distributed Configs and Launcher](4.3-distributed-configs-and-launcher.md)
- [5 HybridRL Training](5-hybridrl-training.md)
  - [5.1 Rollout and Trajectory Collection](5.1-rollout-and-trajectory-collection.md)
  - [5.2 Rewards and Advantages](5.2-rewards-and-advantages.md)
  - [5.3 Policy Update: Exact Rollout Replay](5.3-policy-update-exact-rollout-replay.md)
  - [5.4 Distributed Training Loop and Launch](5.4-distributed-training-loop-and-launch.md)
- [6 Interpretable Latent Mode](6-interpretable-latent-mode.md)
  - [6.1 Trace Capture API](6.1-trace-capture-api.md)
  - [6.2 HTML and Terminal Rendering](6.2-html-and-terminal-rendering.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Latent Readout and Answer Extraction](x1-latent-readout-and-answer-extraction.md)
- [Sampling and KV-Cache Fan-out](x2-sampling-and-kv-cache-fan-out.md)
