# DeepWiki 索引 — thunlp/DocRED

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-22
> 结构 17 页 · 全文 99198 字符

- [1 DocRED Overview](1-docred-overview.md)
  - [1.1 Project Background and Dataset](1.1-project-background-and-dataset.md)
  - [1.2 Repository Structure and Setup](1.2-repository-structure-and-setup.md)
- [2 Data Format and Preprocessing](2-data-format-and-preprocessing.md)
  - [2.1 JSON Data Schema](2.1-json-data-schema.md)
  - [2.2 Preprocessing Pipeline (gen_data.py)](2.2-preprocessing-pipeline-gen-data.py.md)
- [3 Baseline Model Architecture](3-baseline-model-architecture.md)
  - [3.1 Relation Extraction Models (CNN3, LSTM, BiLSTM, ContextAware)](3.1-relation-extraction-models-cnn3-lstm-bilstm-contextaware.md)
  - [3.2 Evidence Extraction Model (LSTM_SP)](3.2-evidence-extraction-model-lstm-sp.md)
- [4 Training and Inference Pipeline](4-training-and-inference-pipeline.md)
  - [4.1 Configuration System (Config and EviConfig)](4.1-configuration-system-config-and-eviconfig.md)
  - [4.2 Training Scripts (train.py and train_sp.py)](4.2-training-scripts-train.py-and-train-sp.py.md)
  - [4.3 Testing and Inference Scripts (test.py and test_sp.py)](4.3-testing-and-inference-scripts-test.py-and-test-sp.py.md)
- [5 Evaluation](5-evaluation.md)
  - [5.1 Evaluation Script (evaluation.py)](5.1-evaluation-script-evaluation.py.md)
  - [5.2 Metrics and Codalab Submission](5.2-metrics-and-codalab-submission.md)
- [6 Glossary](6-glossary.md)
