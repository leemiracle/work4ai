<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [figures/logo.png](figures/logo.png)
- [figures/overview.png](figures/overview.png)

</details>



Kronos is the first open-source foundation model for financial candlestick (K-line) forecasting, pre-trained on data from over 45 global exchanges [README.md:46-47](). The system implements a two-stage architecture consisting of a specialized tokenizer and a decoder-only transformer model [README.md:61-63](). This page provides a high-level introduction to the Kronos ecosystem, its architecture, and available model variants.

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "Core Model Components"
        Tokenizer["KronosTokenizer<br/>Hybrid Quantization<br/>BSQuantizer"]
        Model["Kronos<br/>Decoder-only Transformer<br/>Hierarchical Tokens"]
        Predictor["KronosPredictor<br/>Prediction Interface"]
    end
    
    subgraph "Model Zoo"
        Mini["Kronos-mini<br/>4.1M params"]
        Small["Kronos-small<br/>24.7M params"]
        Base["Kronos-base<br/>102.3M params"]
        Large["Kronos-large<br/>499.2M params"]
    end
    
    subgraph "Fine-tuning Systems"
        CSV["CSV Fine-tuning<br/>train_sequential.py<br/>Custom datasets"]
        Qlib["Qlib Fine-tuning<br/>Chinese A-share<br/>Backtesting"]
    end
    
    subgraph "User Interfaces"
        WebUI["Web UI<br/>Flask + Plotly<br/>Interactive Predictions"]
        Examples["Example Scripts<br/>Batch Prediction<br/>CN Markets"]
    end
    
    HF["Hugging Face Hub"] -->|"Download"| Tokenizer
    HF -->|"Download"| Model
    
    Tokenizer --> Predictor
    Model --> Predictor
    
    Mini -.->|"Variants"| Model
    Small -.->|"Variants"| Model
    Base -.->|"Variants"| Model
    Large -.->|"Variants"| Model
    
    Predictor --> CSV
    Predictor --> Qlib
    Predictor --> WebUI
    Predictor --> Examples
    
    CSV -->|"Fine-tuned Models"| HF
    Qlib -->|"Fine-tuned Models"| HF
```

**Sources:** [README.md:46-82](), [examples/prediction_batch_example.py:5-46]()

## What is Kronos

Kronos is a family of decoder-only foundation models pre-trained specifically for the "language" of financial markets—K-line sequences [README.md:61](). Unlike general-purpose time series models, Kronos is designed to handle the unique, high-noise characteristics of financial data through a novel two-stage framework [README.md:61-63]().

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| Architecture | Decoder-only transformer with hierarchical token embedding [README.md:61-63]() |
| Tokenization | Specialized tokenizer converts OHLCV to hierarchical discrete tokens [README.md:61-62]() |
| Training Data | 45+ global exchanges spanning multiple asset classes [README.md:46-47]() |
| Data Format | OHLCV (Open, High, Low, Close, Volume, Amount) sequences [README.md:127]() |
| Interface | Unified `KronosPredictor` API for forecasting [README.md:119-122]() |

For details, see [What is Kronos](#1.1).

**Sources:** [README.md:46-63](), [README.md:127]()

## Two-Stage Architecture

Kronos implements a two-stage pipeline that separates data quantization from sequence modeling. This design enables efficient training and flexible fine-tuning for domain-specific financial data [README.md:61-63]().

**Two-Stage Processing Pipeline**

```mermaid
graph LR
    subgraph "Input Layer"
        CSV["CSV Data<br/>OHLCV Time Series"]
        DF["pd.DataFrame"]
    end
    
    subgraph "Stage 1: KronosTokenizer"
        Encode["encode()"]
        BSQ["BSQuantizer<br/>quantize()"]
        Tokens["s1_tokens + s2_tokens<br/>Hierarchical Discrete Tokens"]
        
        Encode --> BSQ
        BSQ --> Tokens
    end
    
    subgraph "Stage 2: Kronos Model"
        Embed["HierarchicalEmbedding<br/>TemporalEmbedding"]
        Trans["TransformerBlock<br/>Multi-Head Self-Attention<br/>RoPE"]
        Head["DualHead<br/>s1_head + s2_head"]
        Logits["s1_logits + s2_logits"]
        
        Embed --> Trans
        Trans --> Head
        Head --> Logits
    end
    
    subgraph "Output Layer"
        Decode["decode()"]
        Pred["Forecasted OHLCV<br/>pd.DataFrame"]
    end
    
    CSV --> DF
    DF --> Encode
    Tokens --> Embed
    Logits --> Decode
    Decode --> Pred
```

The `KronosPredictor` class orchestrates the complete pipeline, handling data preprocessing, normalization, and inverse normalization [README.md:97](). For details, see [Two-Stage Architecture](#1.2).

**Sources:** [README.md:61-63](), [README.md:97-122](), [examples/prediction_batch_example.py:67-72]()

## Model Zoo

Kronos provides a family of pre-trained models with varying capacities, all distributed via Hugging Face Hub [README.md:74-75](). Each model is paired with a specific tokenizer optimized for its context length [README.md:77-82]().

**Available Pre-trained Models**

| Model | Hugging Face Path | Tokenizer | Context Length | Params | Open-source |
|-------|------------------|-----------|----------------|--------|-------------|
| `Kronos-mini` | `NeoQuasar/Kronos-mini` | `Kronos-Tokenizer-2k` | 2048 | 4.1M | ✅ |
| `Kronos-small` | `NeoQuasar/Kronos-small` | `Kronos-Tokenizer-base` | 512 | 24.7M | ✅ |
| `Kronos-base` | `NeoQuasar/Kronos-base` | `Kronos-Tokenizer-base` | 512 | 102.3M | ✅ |
| `Kronos-large` | - | `Kronos-Tokenizer-base` | 512 | 499.2M | ❌ |

**Loading Models from Hugging Face Hub**

```python
from model import Kronos, KronosTokenizer, KronosPredictor

# Load tokenizer and model
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")

# Initialize predictor
predictor = KronosPredictor(model, tokenizer, max_context=512)
```

For details, see [Model Zoo](#1.3).

**Sources:** [README.md:74-82](), [README.md:107-122]()

## Data Processing Pipeline

The `KronosPredictor.predict()` method handles the end-to-end forecasting flow [README.md:97]().

**KronosPredictor.predict() Method Flow**
```mermaid
flowchart TD
    subgraph "Input Specification"
        DF["df: pd.DataFrame<br/>open, high, low, close"]
        XT["x_timestamp: pd.Series"]
        YT["y_timestamp: pd.Series"]
    end
    
    subgraph "predict() Implementation"
        NORM["Normalization<br/>Preprocessing"]
        ENC["tokenizer.encode()<br/>OHLCV → Tokens"]
        GEN["model.generate()<br/>Autoregressive Prediction"]
        DEC["tokenizer.decode()<br/>Tokens → OHLCV"]
        DENORM["Inverse Normalization<br/>Post-processing"]
    end
    
    subgraph "Output"
        PRED["prediction_df<br/>Forecasted OHLCV"]
    end
    
    DF --> NORM
    XT --> NORM
    YT --> DENORM
    NORM --> ENC
    ENC --> GEN
    GEN --> DEC
    DEC --> DENORM
    DENORM --> PRED
```

**Key Requirements:**
- Input `df` must include columns `['open', 'high', 'low', 'close']` [README.md:127]().
- `max_context` for `Kronos-small` and `Kronos-base` is **512** [README.md:99]().

**Sources:** [README.md:97-145](), [examples/prediction_batch_example.py:49-72]()

## Getting Started

To begin using Kronos for financial forecasting:

1. **Installation**: Install dependencies via `pip install -r requirements.txt` [README.md:92]().
2. **Model Loading**: Load pre-trained models from Hugging Face Hub [README.md:107-113]().
3. **Basic Usage**: Use `KronosPredictor` for end-to-end forecasting [README.md:119-122]().
4. **Examples**: See working examples in `examples/prediction_batch_example.py` [examples/prediction_batch_example.py:41-72]().

**Sources:** [README.md:92-122](), [examples/prediction_batch_example.py:41-72]()

---

