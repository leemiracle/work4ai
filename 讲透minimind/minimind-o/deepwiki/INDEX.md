# DeepWiki 索引 — jingyaogong/minimind-o

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-26
> 结构 19 页 · 全文 128824 字符

- [1 MiniMind-O Overview](1-minimind-o-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Project Structure and Conventions](1.2-project-structure-and-conventions.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 MiniMind Base LLM (model_minimind.py)](2.1-minimind-base-llm-model-minimind.py.md)
  - [2.2 MiniMind-O Omni Extension (model_omni.py)](2.2-minimind-o-omni-extension-model-omni.py.md)
  - [2.3 Tokenizer, Config, and Speaker Assets](2.3-tokenizer-config-and-speaker-assets.md)
- [3 Training Pipeline](3-training-pipeline.md)
  - [3.1 Dataset: OmniDataset](3.1-dataset-omnidataset.md)
  - [3.2 Training Script and Stages (train_sft_omni.py)](3.2-training-script-and-stages-train-sft-omni.py.md)
  - [3.3 Trainer Utilities (trainer_utils.py)](3.3-trainer-utilities-trainer-utils.py.md)
- [4 Inference and Evaluation](4-inference-and-evaluation.md)
  - [4.1 CLI Inference (eval_omni.py)](4.1-cli-inference-eval-omni.py.md)
  - [4.2 Evaluation Dataset (dataset/eval_omni/)](4.2-evaluation-dataset-dataset-eval-omni.md)
  - [4.3 Web Demo Interfaces](4.3-web-demo-interfaces.md)
- [5 Model Export and Deployment](5-model-export-and-deployment.md)
  - [5.1 Weight Conversion (convert_omni.py)](5.1-weight-conversion-convert-omni.py.md)
  - [5.2 Streaming and Real-Time Interaction](5.2-streaming-and-real-time-interaction.md)
- [6 Glossary](6-glossary.md)
