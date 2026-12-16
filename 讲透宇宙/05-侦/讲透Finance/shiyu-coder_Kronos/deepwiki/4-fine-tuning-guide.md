<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 4 Fine-tuning Guide · fetched 2026-11-12 -->

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/train_predictor.py](finetune/train_predictor.py)
- [finetune/train_tokenizer.py](finetune/train_tokenizer.py)
- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)

</details>



This guide covers the process of adapting pre-trained Kronos models to custom financial datasets. Fine-tuning allows you to specialize the foundation model on domain-specific data, improving prediction accuracy for your particular market or instrument.

Kronos supports two fine-tuning pathways:
- **CSV-based fine-tuning**: For custom datasets in CSV format with OHLCV time-series data.
- **Qlib-based fine-tuning**: For Chinese A-share market data using the Qlib library.

Both pathways follow a two-stage training process: first fine-tuning the `KronosTokenizer` for efficient data representation, then fine-tuning the `Kronos` transformer model for prediction. For detailed information on the core model architecture, see [Core Architecture](#3). For basic model usage without fine-tuning, see [Getting Started](#2).

**Sources:** [finetune_csv/README.md:1-121](), [finetune/train_tokenizer.py:17-21](), [finetune/train_predictor.py:14-18]()

## Fine-tuning Pathways

Kronos provides two distinct fine-tuning workflows depending on your data source and requirements.

### Pathway Comparison

| Aspect | CSV Fine-tuning | Qlib Fine-tuning |
|--------|----------------|------------------|
| **Primary Script** | `train_sequential.py` | `train_tokenizer.py`, `train_predictor.py` |
| **Data Source** | Any CSV file with OHLCV columns | Qlib data provider (A-share markets) |
| **Data Format** | Manual CSV preparation required | Automatic data loading via Qlib |
| **Markets Supported** | Any financial instrument | 45+ Chinese exchanges |
| **Preprocessing** | `CSVDataset` class | `QlibDataset` class |
| **Training Mode** | Sequential or individual components | Individual components only |
| **Backtesting** | Custom implementation | `qlib_test.py` with TopkDropoutStrategy |
| **Configuration** | YAML config files in `configs/` | `config.py` with instrument-specific settings |

**Sources:** [finetune_csv/README.md:52-80](), [finetune/train_tokenizer.py:20-21](), [finetune/train_predictor.py:17-18]()

### Training Components

Both pathways train two components sequentially:

1. **KronosTokenizer**: Learns to encode OHLCV data into discrete tokens using Binary Spherical Quantization (BSQ). During training, it optimizes reconstruction loss (MSE) and BSQ loss [finetune/train_tokenizer.py:141-144]().
2. **Kronos Model** (basemodel): Learns to predict future token sequences autoregressively. It uses the fine-tuned tokenizer to encode input data on-the-fly [finetune/train_predictor.py:100-101]().

The tokenizer must be trained before the predictor, as the predictor depends on the tokenizer's learned representation space.

**Sources:** [finetune_csv/README.md:52-80](), [finetune/train_tokenizer.py:137-144](), [finetune/train_predictor.py:99-105]()

## High-Level Workflow

The following diagram bridges the natural language concepts of "Fine-tuning" to the specific code entities used in the pipeline.

### System Entity Map: Data to Training

```mermaid
graph TB
    subgraph "Data Preparation Space"
        CSV["CSV File<br/>(OHLCV + timestamps)"]
        QLIB["Qlib Data Provider"]
        CSV_DS["CSVDataset<br/>(finetune_csv/dataset.py)"]
        QLIB_DS["QlibDataset<br/>(finetune/dataset.py)"]
    end
    
    subgraph "Code Execution Space"
        SEQ["train_sequential.py"]
        FT_TOK["finetune_tokenizer.py"]
        FT_BASE["finetune_base_model.py"]
        TR_TOK["train_tokenizer.py"]
        TR_PRED["train_predictor.py"]
    end

    subgraph "Model Entity Space"
        KT["KronosTokenizer<br/>(model/kronos.py)"]
        KM["Kronos<br/>(model/kronos.py)"]
    end

    CSV --> CSV_DS
    QLIB --> QLIB_DS
    
    CSV_DS --> SEQ
    CSV_DS --> FT_TOK
    CSV_DS --> FT_BASE
    
    QLIB_DS --> TR_TOK
    QLIB_DS --> TR_PRED
    
    SEQ -- calls --> FT_TOK
    SEQ -- calls --> FT_BASE
    
    FT_TOK -- optimizes --> KT
    TR_TOK -- optimizes --> KT
    
    FT_BASE -- optimizes --> KM
    TR_PRED -- optimizes --> KM
    
    KT -- provides tokens for --> KM
```

**Sources:** [finetune_csv/README.md:52-80](), [finetune/train_tokenizer.py:18-21](), [finetune/train_predictor.py:15-18]()

## Key Training Scripts

### CSV Fine-tuning Scripts

| Script | Location | Purpose |
|--------|----------|---------|
| `train_sequential.py` | `finetune_csv/` | Orchestrates sequential training of tokenizer then predictor. Recommended entry point [finetune_csv/README.md:52-58](). |
| `finetune_tokenizer.py` | `finetune_csv/` | Trains only the `KronosTokenizer` component. |
| `finetune_base_model.py` | `finetune_csv/` | Trains only the `Kronos` model component. Requires fine-tuned tokenizer [finetune_csv/README.md:78-79](). |

### Qlib Fine-tuning Scripts

| Script | Location | Purpose |
|--------|----------|---------|
| `train_tokenizer.py` | `finetune/` | Fine-tunes tokenizer on Qlib-sourced data using `QlibDataset` [finetune/train_tokenizer.py:45](). |
| `train_predictor.py` | `finetune/` | Fine-tunes predictor on Qlib data. Encodes tokens on-the-fly [finetune/train_predictor.py:101](). |

**Sources:** [finetune_csv/README.md:52-90](), [finetune/train_tokenizer.py:1-45](), [finetune/train_predictor.py:1-101]()

## Training Process Flow

This diagram illustrates the internal logic of the training loops, specifically how the `KronosTokenizer` and `Kronos` model interact during the prediction training phase.

### Code Entity Space: Training Logic

```mermaid
graph LR
    subgraph "Stage 1: Tokenizer Training (train_tokenizer.py)"
        T_IN["batch_x"] --> T_FWD["KronosTokenizer.forward"]
        T_FWD --> T_LOSS["Loss = (recon_loss + bsq_loss) / 2"]
        T_LOSS --> T_OPT["AdamW.step()"]
    end

    subgraph "Stage 2: Predictor Training (train_predictor.py)"
        P_IN["batch_x"] --> P_ENC["KronosTokenizer.encode"]
        P_ENC --> P_TOK["token_seq_0, token_seq_1"]
        P_TOK --> P_FWD["Kronos.forward"]
        P_FWD --> P_LOSS["Kronos.head.compute_loss"]
        P_LOSS --> P_OPT["AdamW.step()"]
    end

    T_OPT -- saves --> T_CKPT["best_model/model.safetensors"]
    T_CKPT -- loaded by --> P_ENC
```

**Sources:** [finetune/train_tokenizer.py:137-154](), [finetune/train_predictor.py:100-116]()

## Command-Line Interface

### CSV Sequential Training
The `train_sequential.py` script provides flags to control the pipeline:
```bash
# Complete training
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml

# Skip tokenizer if already trained
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-tokenizer
```

### Multi-GPU Training
Distributed Data Parallel (DDP) is supported via `torchrun`. The `DIST_BACKEND` environment variable selects the communication backend [finetune_csv/README.md:87-89]().
```bash
DIST_BACKEND=nccl torchrun --standalone --nproc_per_node=8 train_sequential.py --config configs/config_ali09988_candle-5min.yaml
```

**Sources:** [finetune_csv/README.md:52-90](), [finetune/train_tokenizer.py:8-13](), [finetune/train_predictor.py:6-10]()

## Training Output Structure

Fine-tuning generates structured output directories for both components:
- **Tokenizer**: `{base_save_path}/{exp_name}/tokenizer/best_model/` [finetune_csv/README.md:97]().
- **Predictor**: `{base_save_path}/{exp_name}/basemodel/best_model/` [finetune_csv/README.md:98]().

## Configuration Parameters

Key parameters in the YAML configuration [finetune_csv/README.md:37-47]():
- `lookback_window`: Historical data points (e.g., 512).
- `predict_window`: Future points to predict (e.g., 48).
- `tokenizer_learning_rate`: LR for Stage 1 [finetune/train_tokenizer.py:100]().
- `predictor_learning_rate`: LR for Stage 2 [finetune/train_predictor.py:73]().

## Next Steps

- **[CSV Fine-tuning Overview](#4.1)**: Introduction to CSV-based fine-tuning workflow.
- **[Data Format and Preparation](#4.2)**: Required CSV format and windowing concepts.
- **[Configuration System](#4.3)**: Complete guide to YAML configuration structure.
- **[Sequential Training Pipeline](#4.4)**: Detailed walkthrough of `train_sequential.py`.
- **[Training Tokenizer](#4.5)**: Tokenizer fine-tuning process and hyperparameters.
- **[Training Predictor](#4.6)**: Predictor fine-tuning and optimization.
- **[Distributed Training with DDP](#4.7)**: Multi-GPU training setup.
- **[Qlib Integration](#4.8)**: Qlib-based fine-tuning for A-share markets.
- **[Backtesting with Qlib](#4.9)**: Trading strategy evaluation.

**Sources:** [finetune_csv/README.md:1-121](), [finetune/train_tokenizer.py:74-172](), [finetune/train_predictor.py:60-161]()

---

