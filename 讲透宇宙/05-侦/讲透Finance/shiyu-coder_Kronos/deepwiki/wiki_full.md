# Page: Overview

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

# Page: What is Kronos

# What is Kronos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [figures/overview.png](figures/overview.png)

</details>



## Purpose and Scope

This document introduces Kronos, its role as a foundation model for financial time series forecasting, and the scope of its pre-training data. For technical details on the two-stage architecture (tokenizer and transformer), see [Two-Stage Architecture](#1.2). For information about available model variants, see [Model Zoo](#1.3).

## Overview

**Kronos** is the first open-source foundation model specifically designed for financial candlestick (K-line) data. It is a family of decoder-only autoregressive transformers pre-trained on market data from over 45 global exchanges, covering diverse asset classes and trading frequencies [README.md:46-47]().

Unlike general-purpose time series foundation models (TSFMs), Kronos is purpose-built to handle the unique characteristics of financial markets:
- High volatility and noise.
- Multi-dimensional interdependencies (open, high, low, close, volume).
- Non-stationary distributions.
- Temporal patterns across different market regimes.

Kronos leverages a novel two-stage framework where a specialized tokenizer first quantizes continuous, multi-dimensional K-line data into hierarchical discrete tokens, followed by an autoregressive Transformer pre-trained on these tokens [README.md:61-63]().

Sources: [README.md:46-63]()

## What are K-lines (Candlesticks)?

K-line data, also known as candlestick data, represents price movements over fixed time intervals. Each candlestick encodes five essential dimensions collectively referred to as **OHLCV**:

| Dimension | Description | Role |
|-----------|-------------|------|
| **Open** | Opening price of the period | Starting point |
| **High** | Highest price reached | Upper bound |
| **Low** | Lowest price reached | Lower bound |
| **Close** | Closing price of the period | Ending point |
| **Volume** | Trading volume | Market activity |

The sixth dimension, **Amount** (total trading value), is optional in Kronos and can be included in the input DataFrame [README.md:127-128]().

```mermaid
graph LR
    subgraph "Raw Market Data"
        MD["Market Tick Data<br/>Trades, Orders, Quotes"]
    end
    
    subgraph "K-line Aggregation"
        AGG["Time-based Aggregation<br/>1min, 5min, 1day, etc."]
    end
    
    subgraph "OHLCV Representation"
        O["open"]
        H["high"]
        L["low"]
        C["close"]
        V["volume"]
        A["amount (optional)"]
    end
    
    MD --> AGG
    AGG --> O
    AGG --> H
    AGG --> L
    AGG --> C
    AGG --> V
    AGG --> A
    
    O & H & L & C & V & A --> KLINE["K-line Sequence<br/>T x 6 dimensional array"]
```

**Diagram: K-line Data Structure**

Kronos operates on sequences of these multi-dimensional K-lines, where each element represents a complete snapshot of market behavior during a specific time window.

Sources: [README.md:127-128](), [README.md:143]()

## Kronos as a Financial Foundation Model

### Foundation Model Paradigm

Kronos adopts the foundation model paradigm: **pre-train once on large-scale diverse data, then fine-tune for specific tasks**. This approach enables transfer learning from global markets to specific instruments and few-shot adaptation for diverse quantitative tasks [README.md:61-63]().

```mermaid
graph TB
    subgraph "Pre-training Phase"
        D1["Exchange 1<br/>BTC/USDT hourly"]
        D2["Exchange 2<br/>AAPL daily"]
        D3["Exchange 3<br/>SSE A-shares 5min"]
        DN["...45+ exchanges"]
        
        D1 & D2 & D3 & DN --> PT["Pre-trained Kronos<br/>Universal representation<br/>of market dynamics"]
    end
    
    subgraph "Fine-tuning Phase"
        PT --> FT1["Task 1: Price Forecasting<br/>train_sequential.py"]
        PT --> FT2["Task 2: Trading Signals<br/>Qlib Integration"]
        PT --> FT3["Task 3: Risk Prediction<br/>Custom Fine-tuning"]
    end
    
    FT1 --> APP1["Application 1<br/>Algorithmic Trading"]
    FT2 --> APP2["Application 2<br/>Portfolio Management"]
    FT3 --> APP3["Application 3<br/>Risk Analytics"]
```

**Diagram: Foundation Model Pre-training and Fine-tuning**

Sources: [README.md:61-63](), [README.md:54]()

## Pre-training Scope

### Global Exchange Coverage

Kronos is pre-trained on historical K-line data from **over 45 global exchanges**, spanning:

- **Asset Classes**: Cryptocurrencies, equities, futures, forex.
- **Geographies**: North America, Europe, Asia-Pacific, emerging markets.
- **Frequencies**: Tick-level aggregations to daily bars.
- **Time Span**: Multi-year historical data covering different market regimes.

### Model Families

Kronos is released in multiple scales to accommodate different computational budgets [README.md:74-82]():

| Model | Parameters | Context Length | Tokenizer |
|-------|-----------|----------------|-----------|
| `Kronos-mini` | 4.1M | 2048 | `Kronos-Tokenizer-2k` |
| `Kronos-small` | 24.7M | 512 | `Kronos-Tokenizer-base` |
| `Kronos-base` | 102.3M | 512 | `Kronos-Tokenizer-base` |
| `Kronos-large` | 499.2M | 512 | `Kronos-Tokenizer-base` |

Sources: [README.md:74-82](), [README.md:46-47]()

## Core Components Overview

Kronos consists of three primary Python classes defined in `model/__init__.py` that work together to provide end-to-end forecasting capabilities:

```mermaid
graph TB
    subgraph "User Interface"
        USER["User Application"]
    end
    
    subgraph "Core Classes Space"
        PRED["KronosPredictor<br/>model.KronosPredictor<br/>High-level prediction interface"]
        
        TOK["KronosTokenizer<br/>model.KronosTokenizer<br/>OHLCV → discrete tokens"]
        
        MODEL["Kronos<br/>model.Kronos<br/>Autoregressive Transformer"]
    end
    
    subgraph "Hugging Face Hub"
        HF_TOK["NeoQuasar/Kronos-Tokenizer-base"]
        HF_MODEL["NeoQuasar/Kronos-small<br/>NeoQuasar/Kronos-base"]
    end
    
    USER --> PRED
    PRED --> TOK
    PRED --> MODEL
    
    HF_TOK -.->|"KronosTokenizer.from_pretrained()"| TOK
    HF_MODEL -.->|"Kronos.from_pretrained()"| MODEL
```

**Diagram: Core Components and Code Entities**

### Component Responsibilities

1.  **`KronosTokenizer`**: Converts continuous OHLCV data into discrete tokens using a hierarchical quantization scheme.
    -   Key methods: `encode()`, `decode()`, `from_pretrained()` [README.md:111]().
2.  **`Kronos`**: The main transformer model that processes token sequences and generates future tokens.
    -   Architecture: Decoder-only autoregressive transformer.
    -   Key methods: `from_pretrained()`, `forward()`, `generate()` [README.md:112]().
3.  **`KronosPredictor`**: User-facing interface that orchestrates the full prediction pipeline including normalization and batch processing.
    -   Key methods: `predict()`, `predict_batch()` [README.md:121](), [examples/prediction_batch_example.py:67-72]().

Sources: [README.md:108-122](), [examples/prediction_batch_example.py:5-46]()

### Basic Usage Flow

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant P as "KronosPredictor"
    participant T as "KronosTokenizer"
    participant M as "Kronos Model"
    
    U->>P: predict(df, x_timestamp, y_timestamp)
    P->>P: Internal Data Normalization
    P->>T: encode(normalized_ohlcv)
    T->>P: Return discrete tokens
    P->>M: generate(tokens, pred_len)
    M->>M: Autoregressive next-token prediction
    M->>P: Return predicted tokens
    P->>T: decode(predicted_tokens)
    T->>P: Return OHLCV predictions
    P->>P: Denormalization
    P->>U: Return DataFrame with forecasts
```

**Diagram: Prediction Flow Through Code Entities**

This workflow allows users to go from raw data to forecasts in just a few lines of code, as seen in the `predict_batch` implementation which handles multiple time series simultaneously [examples/prediction_batch_example.py:67-72]().

Sources: [README.md:107-166](), [examples/prediction_batch_example.py:41-72]()

## Design Philosophy: Why Financial Markets Need Specialized Models

### Limitations of General TSFMs

General-purpose time series foundation models face fundamental challenges in finance:
- **Multi-dimensional constraints**: OHLC must satisfy strict bounds (e.g., `low` ≤ `open`, `close` ≤ `high`).
- **Heavy-tailed distributions**: Extreme price movements are common.
- **Non-stationarity**: Market regimes shift frequently.

### Tokenization as Domain Adaptation

Kronos addresses these challenges by treating financial time series as a discrete language [README.md:61-63]():
1.  **Continuous → Discrete**: Quantization makes the model robust to market noise.
2.  **Hierarchical Structure**: The tokenizer preserves the relationships between OHLCV dimensions.
3.  **Next-Token Prediction**: Applying the success of Large Language Models (LLMs) to the "language" of price movements.

Sources: [README.md:61-63]()

---

# Page: Two-Stage Architecture

# Two-Stage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



## Purpose and Scope

This page describes the fundamental two-stage architecture that enables Kronos to handle high-noise financial time series data. The architecture consists of a **tokenization stage** that converts continuous OHLCV data into discrete tokens, followed by a **prediction stage** that performs autoregressive generation on those tokens.

For details on the individual model components, see [3. Core Architecture](). For information on using the system for predictions, see [2. Getting Started]().

## Overview

Kronos employs a two-stage framework to address the unique challenges of financial market data:

1.  **Stage 1: Tokenization** — The `KronosTokenizer` [model/kronos.py:13-38]() converts continuous, multi-dimensional K-line data (Open, High, Low, Close, Volume, Amount) into hierarchical discrete tokens using Binary Spherical Quantization (BSQ) [model/module.py:39-50]().
2.  **Stage 2: Autoregressive Prediction** — The `Kronos` transformer model [model/kronos.py:180-205]() operates on these discrete tokens, performing autoregressive generation to predict future token sequences.

This separation enables efficient representation learning and allows the model to handle the high-variance, noisy characteristics of financial data by operating in a quantized latent space rather than directly on continuous values.

Sources: [README.md:61-63](), [model/kronos.py:13-329](), [model/module.py:39-50]()

## Architecture Components

### Component Mapping

The following table maps the architectural stages to their concrete implementations:

| Stage | Primary Class | File Location | Responsibility |
| :--- | :--- | :--- | :--- |
| Tokenization | `KronosTokenizer` | [model/kronos.py:13-178]() | Encode/decode between continuous OHLCV and discrete tokens |
| Quantization | `BSQuantizer` | [model/module.py:39-160]() | Binary spherical quantization with entropy regularization |
| Prediction | `Kronos` | [model/kronos.py:180-329]() | Autoregressive transformer for token sequence generation |
| Integration | `KronosPredictor` | [model/kronos.py:482-662]() | High-level API orchestrating both stages |

Sources: [model/kronos.py:13-662](), [model/module.py:39-160]()

## Stage 1: Tokenization

### KronosTokenizer Architecture

```mermaid
graph TB
    subgraph Input["Input Layer"]
        X["Continuous OHLCV<br/>(batch, seq_len, 6)"]
    end
    
    subgraph Encoder["Encoder Stage"]
        Embed["nn.Linear<br/>embed<br/>(d_in → d_model)"]
        EncBlocks["TransformerBlock × n_enc_layers"]
        QuantEmbed["nn.Linear<br/>quant_embed<br/>(d_model → codebook_dim)"]
    end
    
    subgraph Quantization["Quantization"]
        BSQ["BinarySphericalQuantizer<br/>tokenizer<br/>(s1_bits + s2_bits)"]
    end
    
    subgraph Decoder["Decoder Stage"]
        PostQuantPre["nn.Linear<br/>post_quant_embed_pre<br/>(s1_bits → d_model)"]
        PostQuant["nn.Linear<br/>post_quant_embed<br/>(codebook_dim → d_model)"]
        DecBlocks1["TransformerBlock × n_dec_layers<br/>(s1 path)"]
        DecBlocks2["TransformerBlock × n_dec_layers<br/>(full path)"]
        Head1["nn.Linear<br/>head<br/>(d_model → d_in)"]
        Head2["nn.Linear<br/>head<br/>(d_model → d_in)"]
    end
    
    subgraph Output["Output"]
        ZPre["Reconstructed (s1 only)<br/>(batch, seq_len, 6)"]
        ZFull["Reconstructed (full)<br/>(batch, seq_len, 6)"]
        Indices["Token Indices<br/>z_indices"]
    end
    
    X --> Embed
    Embed --> EncBlocks
    EncBlocks --> QuantEmbed
    QuantEmbed --> BSQ
    
    BSQ -->|"quantized[:,:,:s1_bits]"| PostQuantPre
    BSQ -->|"quantized (full)"| PostQuant
    BSQ --> Indices
    
    PostQuantPre --> DecBlocks1 --> Head1 --> ZPre
    PostQuant --> DecBlocks2 --> Head2 --> ZFull
```

Sources: [model/kronos.py:40-113](), [model/module.py:39-129]()

### Tokenization Process

The `KronosTokenizer.forward()` method [model/kronos.py:74-113]() performs the following operations:

1.  **Embedding**: Projects input from dimension `d_in` (typically 6 for OHLCV+volume+amount) to model dimension `d_model` via `self.embed` [model/kronos.py:89]().
2.  **Encoding**: Passes through `n_enc_layers - 1` `TransformerBlock` instances to extract contextual representations [model/kronos.py:91-92]().
3.  **Pre-Quantization Projection**: Maps the model dimension to the codebook dimension `s1_bits + s2_bits` via `self.quant_embed` [model/kronos.py:94]().
4.  **Quantization**: The `BinarySphericalQuantizer` [model/module.py:39]() converts continuous vectors to discrete tokens, producing `bsq_loss`, `quantized` bipolar bit vectors, and `z_indices` [model/kronos.py:96]().
5.  **Hierarchical Decoding**: Two parallel decoder paths exist:
    *   **s1 path**: Uses only the first `s1_bits` for coarse reconstruction [model/kronos.py:98-106]().
    *   **Full path**: Uses all `s1_bits + s2_bits` for fine reconstruction [model/kronos.py:101-111]().

Sources: [model/kronos.py:74-113](), [model/module.py:39-129]()

## Stage 2: Autoregressive Prediction

### Kronos Model Architecture

```mermaid
graph TB
    subgraph Input["Token Inputs"]
        S1["s1_ids<br/>(batch, seq_len)"]
        S2["s2_ids<br/>(batch, seq_len)"]
        Stamp["stamp<br/>(batch, seq_len, time_feats)"]
    end
    
    subgraph Embedding["Embedding Layer"]
        HierEmbed["HierarchicalEmbedding<br/>embedding<br/>Fuses s1 + s2 tokens"]
        TimeEmbed["TemporalEmbedding<br/>time_emb<br/>minute/hour/day/month"]
        TokenDrop["nn.Dropout<br/>token_drop"]
    end
    
    subgraph Transformer["Transformer Backbone"]
        TransBlocks["TransformerBlock × n_layers<br/>RoPE attention + SwiGLU FFN"]
        Norm["RMSNorm<br/>norm"]
    end
    
    subgraph S1Head["S1 Prediction Head"]
        DualHeadS1["DualHead<br/>head<br/>→ s1_logits"]
    end
    
    subgraph S2Head["S2 Prediction Head (Conditional)"]
        DepLayer["DependencyAwareLayer<br/>dep_layer<br/>Conditions on s1"]
        DualHeadS2["DualHead.cond_forward<br/>→ s2_logits"]
    end
    
    subgraph Output["Outputs"]
        S1Logits["s1_logits<br/>(batch, seq_len, 2^s1_bits)"]
        S2Logits["s2_logits<br/>(batch, seq_len, 2^s2_bits)"]
    end
    
    S1 --> HierEmbed
    S2 --> HierEmbed
    HierEmbed --> TokenDrop
    Stamp --> TimeEmbed
    TimeEmbed --> TokenDrop
    
    TokenDrop --> TransBlocks
    TransBlocks --> Norm
    
    Norm --> DualHeadS1 --> S1Logits
    Norm --> DepLayer
    S1Logits -.samples s1.-> DepLayer
    DepLayer --> DualHeadS2 --> S2Logits
```

Sources: [model/kronos.py:198-276](), [model/module.py:463-548]()

### Hierarchical Token Prediction

The `Kronos` model implements a dependency-aware prediction mechanism:

**S1 Token Prediction** [model/kronos.py:239-265]():
1.  `HierarchicalEmbedding` [model/module.py:463]() fuses s1 and s2 token embeddings via `self.embedding` [model/kronos.py:254]().
2.  Temporal features (minute, hour, day, month) are added from `self.time_emb` [model/kronos.py:255-257]().
3.  Context flows through `n_layers` `TransformerBlock` instances [model/kronos.py:260-261]().
4.  `DualHead` [model/module.py:534]() produces logits over the s1 vocabulary [model/kronos.py:265]().

**S2 Token Prediction (Conditional)** [model/kronos.py:267-275]():
1.  Either uses teacher-forced s1 targets or samples from s1 logits [model/kronos.py:267-272]().
2.  `DependencyAwareLayer` [model/module.py:513]() conditions on s1 embeddings to create s2-specific context [model/kronos.py:274]().
3.  `self.head.cond_forward` produces logits over the s2 vocabulary [model/kronos.py:275]().

Sources: [model/kronos.py:239-275](), [model/module.py:463-548]()

## Integration: End-to-End Data Flow

### Auto-Regressive Inference Pipeline

```mermaid
graph LR
    subgraph Preprocessing["Preprocessing"]
        RawData["Raw OHLCV DataFrame"]
        Normalize["calc_time_stamps<br/>in KronosPredictor"]
        NormData["Normalized arrays<br/>x, x_stamp, y_stamp"]
    end
    
    subgraph Stage1Encode["Stage 1: Tokenization"]
        Encode["KronosTokenizer.encode<br/>(x, half=True)"]
        Tokens["Token indices<br/>(s1_ids, s2_ids)"]
    end
    
    subgraph Stage2Generate["Stage 2: Autoregressive Generation"]
        Loop["auto_regressive_inference loop"]
        DecodeS1["Kronos.decode_s1<br/>→ s1_logits, context"]
        SampleS1["sample_from_logits<br/>(T, top_p, top_k)"]
        DecodeS2["Kronos.decode_s2<br/>(context, sampled_s1)<br/>→ s2_logits"]
        SampleS2["sample_from_logits<br/>(T, top_p, top_k)"]
        UpdateBuffer["Update sliding window"]
    end
    
    subgraph Stage1Decode["Stage 1: Detokenization"]
        Decode["KronosTokenizer.decode<br/>(generated_tokens, half=True)"]
        Continuous["Continuous predictions"]
    end
    
    subgraph Postprocessing["Postprocessing"]
        Denorm["Inverse normalize<br/>in KronosPredictor"]
        PredDF["Prediction DataFrame"]
    end
    
    RawData --> Normalize --> NormData
    NormData --> Encode --> Tokens
    Tokens --> Loop
    Loop --> DecodeS1 --> SampleS1 --> DecodeS2 --> SampleS2
    SampleS2 --> UpdateBuffer --> Loop
    UpdateBuffer --> Decode --> Continuous
    Continuous --> Denorm --> PredDF
```

Sources: [model/kronos.py:389-469](), [model/kronos.py:508-559]()

### KronosPredictor Orchestration

The `KronosPredictor` class [model/kronos.py:482]() provides a high-level interface that orchestrates both stages:

1.  **Data Validation**: Ensures required columns (`open`, `high`, `low`, `close`) exist [model/kronos.py:524-535]().
2.  **Timestamp Conversion**: Extracts temporal features via `calc_time_stamps()` [model/kronos.py:537-542]().
3.  **Normalization**: Computes per-series mean and standard deviation [model/kronos.py:544-547]().
4.  **Generation**: Calls `auto_regressive_inference()` [model/kronos.py:389-469]() which:
    *   Encodes input via `tokenizer.encode` [model/kronos.py:398]().
    *   Iteratively generates tokens using hierarchical sampling [model/kronos.py:420-454]().
    *   Maintains a sliding window buffer for long sequences [model/kronos.py:408-454]().
    *   Decodes final tokens back to continuous space via `tokenizer.decode` [model/kronos.py:464]().
5.  **Denormalization**: Restores original scale using stored mean/std [model/kronos.py:556]().

Sources: [model/kronos.py:482-661](), [model/kronos.py:389-469]()

## Design Rationale

### Why Two Stages?

The two-stage architecture addresses three key challenges in financial time series forecasting:

| Challenge | Single-Stage Limitation | Two-Stage Solution |
| :--- | :--- | :--- |
| **High Noise** | Direct regression on noisy continuous values leads to poor generalization. | Quantization creates a discrete latent space with reduced sensitivity to noise. |
| **Multi-Scale Patterns** | Difficult to capture both long-term trends and short-term fluctuations. | Hierarchical tokens (`s1`/`s2`) naturally separate coarse and fine patterns. |
| **Computational Efficiency** | Large continuous output spaces require complex heads. | Discrete vocabularies enable efficient categorical prediction. |

### Hierarchical Tokenization Benefits

The split into `s1_bits` and `s2_bits` [model/kronos.py:53-54]() provides:

1.  **Progressive Refinement**: The model first predicts coarse features (`s1`), then refines with fine details (`s2` conditioned on `s1`).
2.  **Reduced Complexity**: Smaller separate vocabularies ($2^{s1\_bits}$, $2^{s2\_bits}$) compared to a single massive vocabulary.
3.  **Interpretability**: `s1` tokens capture major market movements, while `s2` tokens capture volatility details.

Sources: [README.md:61-63](), [model/kronos.py:13-329]()

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)

</details>



This page lists the pre-trained Kronos models available from the Hugging Face Hub, their technical specifications, and loading patterns. For usage examples, see [Basic Usage](#2.2). For fine-tuning custom models, see [Fine-tuning Guide](#4).

## Available Models

Kronos provides four model variants with different parameter counts and context lengths. All models implement the two-stage architecture, requiring both a `KronosTokenizer` and a `Kronos` model instance for inference.

### Model Specifications

| Model | Hugging Face Model | Tokenizer | Context Length | Parameters | Availability |
|-------|-------------------|-----------|----------------|------------|--------------|
| `Kronos-mini` | [NeoQuasar/Kronos-mini](https://huggingface.co/NeoQuasar/Kronos-mini) | [Kronos-Tokenizer-2k](https://huggingface.co/NeoQuasar/Kronos-Tokenizer-2k) | 2048 | 4.1M | ✅ Open Source |
| `Kronos-small` | [NeoQuasar/Kronos-small](https://huggingface.co/NeoQuasar/Kronos-small) | [Kronos-Tokenizer-base](https://huggingface.co/NeoQuasar/Kronos-Tokenizer-base) | 512 | 24.7M | ✅ Open Source |
| `Kronos-base` | [NeoQuasar/Kronos-base](https://huggingface.co/NeoQuasar/Kronos-base) | [Kronos-Tokenizer-base](https://huggingface.co/NeoQuasar/Kronos-Tokenizer-base) | 512 | 102.3M | ✅ Open Source |
| `Kronos-large` | N/A | [Kronos-Tokenizer-base](https://huggingface.co/NeoQuasar/Kronos-Tokenizer-base) | 512 | 499.2M | ❌ Closed Source |

Sources: [README.md:77-82](), [webui/app.py:33-58]()

## Model Distribution and Loading Pipeline

**Hugging Face Hub to Application Layer**

```mermaid
graph TB
    subgraph HF["Hugging Face Hub - NeoQuasar Organization"]
        TOK2K["NeoQuasar/Kronos-Tokenizer-2k"]
        TOKBASE["NeoQuasar/Kronos-Tokenizer-base"]
        MINI["NeoQuasar/Kronos-mini<br/>4.1M params"]
        SMALL["NeoQuasar/Kronos-small<br/>24.7M params"]
        BASE["NeoQuasar/Kronos-base<br/>102.3M params"]
        LARGE["Kronos-large<br/>499.2M params<br/>Not Public"]
    end
    
    subgraph API["model/__init__.py exports"]
        TOKCLASS["KronosTokenizer class"]
        MODELCLASS["Kronos class"]
        FROMPT1["KronosTokenizer.from_pretrained()"]
        FROMPT2["Kronos.from_pretrained()"]
    end
    
    subgraph PRED["model/kronos_predictor.py"]
        PREDICTOR["KronosPredictor.__init__()<br/>Args: model, tokenizer, device, max_context"]
        PREDICT["KronosPredictor.predict()"]
        PREDICT_BATCH["KronosPredictor.predict_batch()"]
    end
    
    TOK2K --> FROMPT1
    TOKBASE --> FROMPT1
    MINI --> FROMPT2
    SMALL --> FROMPT2
    BASE --> FROMPT2
    LARGE -.->|Closed| FROMPT2
    
    FROMPT1 --> TOKCLASS
    FROMPT2 --> MODELCLASS
    
    TOKCLASS --> PREDICTOR
    MODELCLASS --> PREDICTOR
    PREDICTOR --> PREDICT
    PREDICTOR --> PREDICT_BATCH
```

Sources: [README.md:107-121](), [examples/prediction_batch_example.py:41-46](), [webui/app.py:18-30]()

## Model Loading Workflow

**Standard Loading Sequence**

```mermaid
graph TB
    IMPORT["from model import Kronos, KronosTokenizer, KronosPredictor"]
    
    STEP1["tokenizer = KronosTokenizer.from_pretrained(model_id)"]
    STEP2["model = Kronos.from_pretrained(model_id)"]
    STEP3["predictor = KronosPredictor(model, tokenizer, device, max_context)"]
    
    subgraph PARAMS["KronosPredictor.__init__ Parameters"]
        P1["model: Kronos - Transformer model instance"]
        P2["tokenizer: KronosTokenizer - BSQuantizer-based tokenizer"]
        P3["device: str - 'cuda:0' or 'cpu'"]
        P4["max_context: int - 512 or 2048"]
    end
    
    IMPORT --> STEP1
    IMPORT --> STEP2
    STEP1 --> STEP3
    STEP2 --> STEP3
    
    P1 --> STEP3
    P2 --> STEP3
    P3 --> STEP3
    P4 --> STEP3
```

Sources: [README.md:107-121](), [examples/prediction_batch_example.py:41-46](), [webui/app.py:33-58]()

## Model Parameter Constraints

### Context Length Requirements

The `max_context` parameter in `KronosPredictor.__init__()` must match the model's training configuration to avoid degraded performance.

| Model | Maximum `max_context` | Tokenizer | Recommended `lookback` |
|-------|----------------------|-----------|------------------------|
| `Kronos-mini` | 2048 | `Kronos-Tokenizer-2k` | ≤ 2048 |
| `Kronos-small` | 512 | `Kronos-Tokenizer-base` | ≤ 512 |
| `Kronos-base` | 512 | `Kronos-Tokenizer-base` | ≤ 512 |
| `Kronos-large` | 512 | `Kronos-Tokenizer-base` | ≤ 512 |

### Input Length Handling

- **Automatic Truncation**: `KronosPredictor.predict()` and `KronosPredictor.predict_batch()` automatically truncate input sequences exceeding `max_context`.
- **Performance Note**: For optimal performance, it is recommended that your input data length (`lookback`) does not exceed the `max_context` limit.
- **Predictor Logic**: The `KronosPredictor` will automatically handle truncation for longer contexts to ensure compatibility with the Transformer's attention mechanism.

Sources: [README.md:99-100](), [README.md:77-82](), [examples/prediction_batch_example.py:52-72]()

## Loading Code Examples

### Loading from Hugging Face Hub

```python
from model import Kronos, KronosTokenizer, KronosPredictor

# Kronos-small with 512 context
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")
predictor = KronosPredictor(model, tokenizer, device="cuda:0", max_context=512)

# Kronos-mini with 2048 context
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-2k")
model = Kronos.from_pretrained("NeoQuasar/Kronos-mini")
predictor = KronosPredictor(model, tokenizer, device="cuda:0", max_context=2048)
```

### Loading from Local Paths

```python
# Local model paths (as seen in batch examples)
tokenizer = KronosTokenizer.from_pretrained('/home/csc/huggingface/Kronos-Tokenizer-base/')
model = Kronos.from_pretrained("/home/csc/huggingface/Kronos-base/")
predictor = KronosPredictor(model, tokenizer, device="cuda:0", max_context=512)
```

Sources: [README.md:107-121](), [examples/prediction_batch_example.py:42-46]()

## Web UI Integration

The Web UI (`webui/app.py`) provides a pre-configured environment for these models. It maps human-readable names to the Hugging Face IDs:

- **`kronos-mini`**: `NeoQuasar/Kronos-mini` + `NeoQuasar/Kronos-Tokenizer-2k`
- **`kronos-small`**: `NeoQuasar/Kronos-small` + `NeoQuasar/Kronos-Tokenizer-base`
- **`kronos-base`**: `NeoQuasar/Kronos-base` + `NeoQuasar/Kronos-Tokenizer-base`

Sources: [webui/app.py:33-58]()

## Model Compatibility Matrix

| Kronos Model | Compatible Tokenizer | Context Limit | Use Case Priority |
|--------------|---------------------|---------------|-------------------|
| `Kronos-mini` | `Kronos-Tokenizer-2k` | 2048 | Lightweight, fast, long sequence |
| `Kronos-small` | `Kronos-Tokenizer-base` | 512 | Balanced performance and speed |
| `Kronos-base` | `Kronos-Tokenizer-base` | 512 | High prediction quality |
| `Kronos-large` | `Kronos-Tokenizer-base` | 512 | Maximum capacity (Internal) |

Sources: [README.md:77-82](), [webui/app.py:33-58]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a step-by-step guide to get you up and running with Kronos for financial forecasting. It covers installation, basic usage patterns, and your first prediction workflow. 

For detailed API documentation, see [API Reference](#8). For advanced training and fine-tuning procedures, see [Fine-tuning Guide](#4). For more comprehensive examples, see [Examples and Tutorials](#6).

## Overview

Kronos is a foundation model for financial K-line (candlestick) data that uses a two-stage architecture [README.md:61-63](). Getting started involves three main steps: installing dependencies, loading pre-trained models from Hugging Face Hub, and making predictions using the unified `KronosPredictor` interface [README.md:97-121]().

## Quick Start Workflow

The following diagram shows the essential components and workflow for making your first prediction:

### Kronos Prediction Workflow

```mermaid
graph TD
    A["Install Dependencies"] --> B["Load KronosTokenizer"]
    A --> C["Load Kronos Model"]
    B --> D["Create KronosPredictor"]
    C --> D
    D --> E["Prepare Input Data"]
    E --> F["DataFrame with OHLCV columns"]
    F --> G["predictor.predict()"]
    G --> H["Forecasted DataFrame"]
    
    B -.-> B1["KronosTokenizer.from_pretrained()"]
    C -.-> C1["Kronos.from_pretrained()"] 
    D -.-> D1["KronosPredictor(model, tokenizer)"]
    E -.-> E1["pandas DataFrame"]
    E1 -.-> E2["['open', 'high', 'low', 'close']"]
    E1 -.-> E3["Optional: ['volume', 'amount']"]
    G -.-> G1["predict(df, x_timestamp, y_timestamp)"]
```

Sources: [README.md:87-150]()

### Core Code Entities

```mermaid
graph LR
    subgraph "Hugging Face Hub Models"
        HF1["NeoQuasar/Kronos-Tokenizer-base"]
        HF2["NeoQuasar/Kronos-small"]
        HF3["NeoQuasar/Kronos-base"] 
        HF4["NeoQuasar/Kronos-mini"]
    end
    
    subgraph "Python Classes"
        KT["KronosTokenizer"]
        KM["Kronos"]
        KP["KronosPredictor"]
    end
    
    subgraph "Key Methods"
        M1["KronosTokenizer.from_pretrained()"]
        M2["Kronos.from_pretrained()"]
        M3["KronosPredictor.predict()"]
    end
    
    subgraph "Data Structures"
        D1["pandas.DataFrame"]
        D2["pandas.Series timestamps"]
    end
    
    HF1 --> M1
    HF2 --> M2
    HF3 --> M2
    HF4 --> M2
    M1 --> KT
    M2 --> KM
    KT --> KP
    KM --> KP
    KP --> M3
    D1 --> M3
    D2 --> M3
```

Sources: [README.md:77-82](), [README.md:107-113](), [README.md:121-121](), [README.md:148-150]()

## Installation

### System Requirements

- Python 3.10 or higher [README.md:89-89]()
- CUDA-compatible GPU (recommended for inference) [examples/prediction_batch_example.py:46-46]()
- At least 4GB of available memory for the smallest model

### Dependencies Installation

Install the required dependencies using pip:

```bash
pip install -r requirements.txt
```

The core dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | >=2.0.0 | Neural network framework |
| `pandas` | 2.2.2 | Data manipulation |
| `numpy` | Latest | Numerical computing |
| `huggingface_hub` | 0.33.1 | Model loading from Hub |
| `einops` | 0.8.1 | Tensor operations |

Sources: [requirements.txt:1-11](), [README.md:89-93]()

## Model Zoo

Kronos provides multiple pre-trained models with different parameter counts and context lengths:

| Model | Tokenizer | Context Length | Params | Hugging Face Path |
|-------|-----------|----------------|------------|-------------------|
| `Kronos-mini` | `Kronos-Tokenizer-2k` | 2048 | 4.1M | `NeoQuasar/Kronos-mini` |
| `Kronos-small` | `Kronos-Tokenizer-base` | 512 | 24.7M | `NeoQuasar/Kronos-small` |
| `Kronos-base` | `Kronos-Tokenizer-base` | 512 | 102.3M | `NeoQuasar/Kronos-base` |
| `Kronos-large` | `Kronos-Tokenizer-base` | 512 | 499.2M | ❌ (Internal) |

**Important**: For `Kronos-small` and `Kronos-base`, the maximum context length is 512 [README.md:99-99](). Input sequences longer than this will be automatically truncated by `KronosPredictor` [README.md:99-99]().

Sources: [README.md:77-82](), [README.md:99-99]()

## Basic Usage Example

### 1. Load Models

```python
from model import Kronos, KronosTokenizer, KronosPredictor

# Load tokenizer and model from Hugging Face Hub
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")
```

### 2. Initialize Predictor

```python
# Create unified prediction interface
predictor = KronosPredictor(
    model=model, 
    tokenizer=tokenizer, 
    max_context=512
)
```

### 3. Prepare Input Data

Your input data must be a pandas DataFrame with specific column requirements [README.md:126-127]():

**Required columns**: `['open', 'high', 'low', 'close']`  
**Optional columns**: `['volume', 'amount']`

```python
import pandas as pd

# Load your financial data
df = pd.read_csv("./data/XSHG_5min_600977.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

# Define prediction parameters
lookback = 400  # Historical context length
pred_len = 120  # Number of future periods to predict

# Prepare inputs
x_df = df.loc[:lookback-1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
x_timestamp = df.loc[:lookback-1, 'timestamps']
y_timestamp = df.loc[lookback:lookback+pred_len-1, 'timestamps']
```

### 4. Generate Predictions

```python
# Make predictions
pred_df = predictor.predict(
    df=x_df,
    x_timestamp=x_timestamp,
    y_timestamp=y_timestamp,
    pred_len=pred_len
)

print("Forecasted OHLCV data:")
print(pred_df.head())
```

The `predict()` method returns a pandas DataFrame with forecasted values for all OHLCV fields, indexed by the provided `y_timestamp`.

Sources: [README.md:107-150]()

## Data Format Requirements

```mermaid
graph TD
    subgraph "Required Columns"
        R1["'open'"]
        R2["'high'"] 
        R3["'low'"]
        R4["'close'"]
    end
    
    subgraph "Optional Columns"
        O1["'volume'"]
        O2["'amount'"]
    end
    
    subgraph "Timestamp Series"
        T1["x_timestamp: Historical periods"]
        T2["y_timestamp: Future periods to predict"]
    end
    
    DF["pandas.DataFrame"] --> R1
    DF --> R2
    DF --> R3 
    DF --> R4
    DF --> O1
    DF --> O2
    
    T1 --> PRED["predictor.predict()"]
    T2 --> PRED
    DF --> PRED
    PRED --> OUT["Forecasted DataFrame"]
```

Sources: [README.md:126-130]()

## Batch Prediction

For efficient processing of multiple time series, `KronosPredictor` provides the `predict_batch()` method that enables parallel prediction on multiple datasets simultaneously [examples/prediction_batch_example.py:67-72]().

### Batch Prediction Example

```python
# Prepare multiple datasets
df_list = [df1, df2, df3]  # List of DataFrames
x_timestamp_list = [x_ts1, x_ts2, x_ts3]  # List of historical timestamps
y_timestamp_list = [y_ts1, y_ts2, y_ts3]  # List of future timestamps

# Generate batch predictions
pred_df_list = predictor.predict_batch(
    df_list=df_list,
    x_timestamp_list=x_timestamp_list,
    y_timestamp_list=y_timestamp_list,
    pred_len=pred_len
)
```

The `predict_batch()` method leverages GPU parallelism for efficient processing and automatically handles normalization for each series independently.

Sources: [examples/prediction_batch_example.py:55-72]()

## Complete Working Example

For full, runnable examples that include data loading, prediction, and visualization, see the provided example scripts:

- **Batch prediction**: [`examples/prediction_batch_example.py`]()
- **Prediction UI**: [`prediction_new_GUI.py`]()

These examples demonstrate the complete workflow from raw CSV data to forecast visualization.

Sources: [examples/prediction_batch_example.py:1-73]()

## Next Steps

Once you have successfully run your first prediction, you can explore:

- **[Installation](#2.1)**: Detailed requirements and environment setup
- **[Basic Usage](#2.2)**: Detailed prediction parameters (temperature, top_p, etc.)
- **[Batch Prediction Example](#2.3)**: Advanced batch forecasting patterns
- **[Fine-tuning Guide](#4)**: Adapt Kronos to your own datasets

Sources: [README.md:54-55](), [README.md:150-155]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [finetune_csv/data/HK_ali_09988_kline_5min_all.csv](finetune_csv/data/HK_ali_09988_kline_5min_all.csv)
- [requirements.txt](requirements.txt)

</details>



This document describes the installation process for Kronos, including system requirements, core dependencies, and optional components for different use cases. For usage instructions after installation, see [Basic Usage](#2.2). For fine-tuning setup, see [CSV Fine-tuning Overview](#4.1) and [Qlib Integration](#4.8).

## System Requirements

Kronos requires Python 3.10 or higher. The system has been tested on Linux and macOS environments. GPU support via CUDA is recommended for inference and required for training/fine-tuning workflows.

**Hardware Recommendations:**

| Use Case | Minimum RAM | GPU Memory | Notes |
|----------|-------------|------------|-------|
| Inference (mini/small) | 8 GB | 4 GB | CPU inference possible but slower |
| Inference (base) | 16 GB | 8 GB | Recommended for production |
| Inference (large) | 32 GB | 24 GB | High-capacity model |
| Fine-tuning | 32 GB | 16 GB+ | Multi-GPU recommended |

Sources: [requirements.txt:3](), [.gitignore:62-70]()

## Installation Workflows

The installation process varies based on your intended use case. The following diagram illustrates the different installation pathways:

### Installation Pathways Diagram
```mermaid
graph TB
    Start["User"] -->|"wants to use"| UseCase{"Use Case"}
    
    UseCase -->|"Inference only"| CoreInst["Core Installation"]
    UseCase -->|"Fine-tuning"| FinetuneInst["Core + Fine-tuning"]
    UseCase -->|"Web UI"| WebInst["Core + Web UI"]
    UseCase -->|"Development"| DevInst["Core + Dev Tools"]
    
    CoreInst --> InstallPython["Install Python 3.10+"]
    FinetuneInst --> InstallPython
    WebInst --> InstallPython
    DevInst --> InstallPython
    
    InstallPython --> CloneRepo["Clone Repository<br/>git clone"]
    
    CloneRepo --> InstallCore["pip install -r requirements.txt"]
    
    InstallCore --> CoreComplete["Core Installation Complete<br/>KronosPredictor available"]
    
    InstallCore --> OptQlib["Optional: pip install pyqlib"]
    InstallCore --> OptFlask["Optional: pip install flask plotly"]
    InstallCore --> OptTest["Optional: pip install pytest"]
    
    OptQlib --> FinetuneComplete["Fine-tuning Ready"]
    WebComplete["Web UI Ready"]
    DevComplete["Testing Ready"]
    
    CoreComplete --> Verify["Verification:<br/>import model"]
    FinetuneComplete --> Verify
    WebInst --> WebComplete
    DevInst --> DevComplete
```
Sources: [requirements.txt:1-11]()

## Core Installation

### Step 1: Install Python

Ensure Python 3.10 or higher is installed on your system.

### Step 2: Clone the Repository

Clone the Kronos repository from GitHub:

```bash
git clone https://github.com/shiyu-coder/Kronos.git
cd Kronos
```

### Step 3: Install Core Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

This installs the following core dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | >= 2.0.0 | Deep learning framework, GPU acceleration |
| `numpy` | latest | Numerical computations |
| `pandas` | 2.2.2 | Data manipulation, OHLCV time series |
| `einops` | 0.8.1 | Tensor operations in Transformer layers |
| `huggingface_hub` | 0.33.1 | Model downloading via `from_pretrained` |
| `safetensors` | 0.6.2 | Efficient model weight serialization |
| `tqdm` | 4.67.1 | Progress bars during training/inference |
| `matplotlib` | 3.9.3 | Visualization in example scripts |

Sources: [requirements.txt:1-11]()

## Dependency Architecture

The following diagram shows how core dependencies are used by different Kronos components:

### Natural Language to Code Entity Space: Dependency Map
```mermaid
graph TB
    subgraph "Core Dependencies [requirements.txt]"
        Torch["torch>=2.0.0<br/>Neural network operations"]
        HF["huggingface_hub<br/>Model loading"]
        Pandas["pandas<br/>OHLCV DataFrames"]
        Numpy["numpy<br/>Numerical arrays"]
        Einops["einops<br/>Tensor reshaping"]
        SafeTensors["safetensors<br/>Weight files"]
    end
    
    subgraph "Model Components [model/]"
        KronosTok["KronosTokenizer"]
        KronosModel["Kronos"]
        Predictor["KronosPredictor"]
        TransBlock["TransformerBlock"]
        BSQ["BSQuantizer"]
    end
    
    subgraph "Data Space [finetune_csv/data/]"
        CSV["CSV Files<br/>(timestamps, open, close...)"]
    end
    
    Torch --> TransBlock
    Torch --> BSQ
    Torch --> KronosTok
    Torch --> KronosModel
    
    Einops --> TransBlock
    Einops --> BSQ
    
    HF -->|"from_pretrained"| KronosTok
    HF -->|"from_pretrained"| KronosModel
    
    SafeTensors -->|"loads"| KronosTok
    SafeTensors -->|"loads"| KronosModel
    
    KronosTok --> Predictor
    KronosModel --> Predictor
    
    Pandas -->|"input/output"| Predictor
    Numpy -->|"array ops"| Predictor
    CSV -->|"read_csv"| Pandas
```
Sources: [requirements.txt:1-11](), [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1]()

## Optional Dependencies

### Fine-tuning with Qlib

For fine-tuning on Chinese A-share market data using the Qlib integration, users must install `pyqlib`. This library provides access to A-share market data and the backtesting infrastructure.

### Web UI Components

For running the Flask-based web interface, users should install `flask` and `plotly`. These enable the HTTP server and interactive candlestick chart visualization.

### Testing and Development

For running regression tests and development work, `pytest` is recommended. The test suite validates output consistency and accuracy metrics.

## Installation Verification

After installation, verify that Kronos is correctly installed by importing the core classes.

### Testing Model Loading

Verify you can load pre-trained models. The first run will download model weights from Hugging Face Hub (cached locally for subsequent runs).

```python
import torch
# Example import logic for core entities
# from model import KronosTokenizer, Kronos

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
```

Sources: [requirements.txt:3]()

## Environment Variables

### Hugging Face Hub

Kronos uses `huggingface_hub` for model downloads. By default, models are cached in standard Hugging Face directories. To customize the cache location, set the `HF_HOME` environment variable.

### PyTorch CUDA

For GPU acceleration, ensure CUDA is properly configured. You can set `CUDA_VISIBLE_DEVICES` to manage GPU visibility for training or inference.

### Distributed Training

For multi-GPU fine-tuning, the distributed backend is typically configured via environment variables like `DIST_BACKEND` (e.g., `nccl` for NVIDIA GPUs).

Sources: [requirements.txt:6]()

## Troubleshooting

### Common Installation Issues

**Issue: `torch` installation fails**
- Ensure Python version is 3.10+
- For GPU support, install PyTorch with CUDA from the official PyTorch website.

**Issue: `ModuleNotFoundError` for core components**
- Ensure you are running scripts from the repository root directory.
- Verify the repository is in your `PYTHONPATH`.

**Issue: CSV Data Format Errors**
- Ensure your CSV files match the expected format: `timestamps,open,close,high,low,volume,amount`.
- Check for UTF-8 encoding (BOM is supported).

Sources: [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1]()

## Next Steps

After successful installation:
- **For inference:** See [Basic Usage](#2.2) for single-series prediction.
- **For batch processing:** See [Batch Prediction Example](#2.3).
- **For fine-tuning:** See [CSV Fine-tuning Overview](#4.1).
- **For web interface:** See [Running the Web UI](#5.2).

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [examples/prediction_example.py](examples/prediction_example.py)

</details>



This page describes how to perform inference with pre-trained Kronos models for financial time series forecasting. It covers loading models from Hugging Face Hub, preparing input data, and generating predictions using the `KronosPredictor` API.

For installation instructions, see [Installation](#2.1). For batch prediction on multiple time series, see [Batch Prediction Example](#2.3). For fine-tuning models on custom data, see [Fine-tuning Guide](#4).

---

## Overview of the Prediction Workflow

The basic prediction workflow consists of four steps: loading pre-trained models, instantiating a predictor, preparing data in the required format, and generating forecasts. The `KronosPredictor` class handles all data preprocessing, normalization, inference, and denormalization automatically.

```mermaid
graph LR
    subgraph "Step 1: Load Models"
        HF["Hugging Face Hub<br/>Pre-trained models"]
        LoadTok["KronosTokenizer.from_pretrained()"]
        LoadModel["Kronos.from_pretrained()"]
        
        HF --> LoadTok
        HF --> LoadModel
    end
    
    subgraph "Step 2: Initialize"
        Pred["KronosPredictor<br/>(model, tokenizer, max_context)"]
        
        LoadTok --> Pred
        LoadModel --> Pred
    end
    
    subgraph "Step 3: Prepare Data"
        RawData["pandas DataFrame<br/>OHLCV columns"]
        Timestamps["x_timestamp, y_timestamp<br/>datetime Series"]
        
        RawData --> DataPrep["Data Preparation"]
        Timestamps --> DataPrep
    end
    
    subgraph "Step 4: Predict"
        PredMethod["predictor.predict()<br/>T, top_p, sample_count"]
        Output["pandas DataFrame<br/>Forecast with timestamps"]
        
        DataPrep --> PredMethod
        Pred --> PredMethod
        PredMethod --> Output
    end
```

**Sources:** [README.md:101-166](), [model/kronos.py:482-560]()

---

## Loading Pre-trained Models

Kronos models and tokenizers are distributed through Hugging Face Hub and can be loaded using the `from_pretrained` method. Each model requires a compatible tokenizer.

### Model-Tokenizer Compatibility

| Model | Compatible Tokenizer | Context Length | Params |
|-------|---------------------|----------------|--------|
| `Kronos-mini` | `Kronos-Tokenizer-2k` | 2048 | 4.1M |
| `Kronos-small` | `Kronos-Tokenizer-base` | 512 | 24.7M |
| `Kronos-base` | `Kronos-Tokenizer-base` | 512 | 102.3M |
| `Kronos-large` | `Kronos-Tokenizer-base` | 512 | 499.2M |

### Loading from Hugging Face Hub

```python
from model import Kronos, KronosTokenizer

# Load tokenizer and model from Hugging Face
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")
```

The `from_pretrained` method is provided by `PyTorchModelHubMixin`, which both `KronosTokenizer` and `Kronos` inherit from. It automatically downloads model weights and configuration files.

**Sources:** [README.md:77-82](), [README.md:107-113](), [model/kronos.py:13](), [model/kronos.py:180]()

---

## Initializing KronosPredictor

The `KronosPredictor` class provides a high-level interface for making predictions. It handles device placement, data preprocessing, normalization, autoregressive inference, and denormalization.

### Constructor Parameters

```python
class KronosPredictor:
    def __init__(self, model, tokenizer, device=None, max_context=512, clip=5)
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model` | `Kronos` | Pre-trained Kronos model instance | Required |
| `tokenizer` | `KronosTokenizer` | Compatible tokenizer instance | Required |
| `device` | `str` or `None` | Device for inference (`"cuda:0"`, `"cpu"`, `"mps"`). Auto-detected if `None` | `None` |
| `max_context` | `int` | Maximum context window length (must match model capacity) | `512` |
| `clip` | `float` | Clipping threshold for normalized values | `5` |

### Device Selection

The predictor automatically selects an appropriate device if not specified:

```mermaid
graph TD
    Init["KronosPredictor.__init__()"]
    CheckCUDA{"torch.cuda.is_available()?"}
    CheckMPS{"torch.backends.mps.is_available()?"}
    UseCUDA["device = 'cuda:0'"]
    UseMPS["device = 'mps'"]
    UseCPU["device = 'cpu'"]
    
    Init --> CheckCUDA
    CheckCUDA -->|Yes| UseCUDA
    CheckCUDA -->|No| CheckMPS
    CheckMPS -->|Yes| UseMPS
    CheckMPS -->|No| UseCPU
```

### Example Initialization

```python
# Auto-detect device
predictor = KronosPredictor(model, tokenizer, max_context=512)

# Explicit device specification
predictor = KronosPredictor(model, tokenizer, device="cuda:0", max_context=512)
```

**Sources:** [README.md:118-122](), [model/kronos.py:484-506]()

---

## Data Preparation

The `predict` method requires three inputs: a DataFrame containing historical data, timestamps for historical data, and timestamps for prediction periods.

### Required Data Format

```mermaid
graph TB
    subgraph "Input DataFrame 'df'"
        ReqCols["Required Columns:<br/>['open', 'high', 'low', 'close']"]
        OptCols["Optional Columns:<br/>['volume', 'amount']"]
    end
    
    subgraph "Timestamp Series"
        XTime["x_timestamp<br/>pd.Series with datetime"]
        YTime["y_timestamp<br/>pd.Series with datetime"]
    end
    
    subgraph "Internal Processing"
        FillVol["Missing volume/amount<br/>filled with zeros"]
        CalcTime["Time features extracted:<br/>minute, hour, weekday, day, month"]
        Norm["Normalization:<br/>(x - mean) / std<br/>Clipping: [-5, 5]"]
    end
    
    ReqCols --> FillVol
    OptCols --> FillVol
    XTime --> CalcTime
    YTime --> CalcTime
    FillVol --> Norm
    CalcTime --> Norm
```

### DataFrame Column Requirements

**Required columns:**
- `open`: Opening price
- `high`: Highest price
- `low`: Lowest price
- `close`: Closing price

**Optional columns:**
- `volume`: Trading volume (filled with 0 if missing)
- `amount`: Trading amount (computed from volume × average price if missing)

### Timestamp Requirements

Both `x_timestamp` and `y_timestamp` must be pandas Series or DatetimeIndex objects. The predictor extracts temporal features using `calc_time_stamps`:

```python
# Extracted temporal features
time_features = ['minute', 'hour', 'weekday', 'day', 'month']
```

The function `calc_time_stamps` processes datetime objects into numerical features.

### Example Data Preparation

```python
import pandas as pd

# Load data
df = pd.read_csv("./data/XSHG_5min_600977.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

# Define lookback window and prediction length
lookback = 400
pred_len = 120

# Slice historical data
x_df = df.loc[:lookback-1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
x_timestamp = df.loc[:lookback-1, 'timestamps']

# Slice prediction timestamps
y_timestamp = df.loc[lookback:lookback+pred_len-1, 'timestamps']
```

**Sources:** [README.md:131-146](), [model/kronos.py:519-558](), [model/kronos.py:472-479](), [examples/prediction_example.py:48-57]()

---

## Making Predictions

The `predict` method performs single-series prediction with automatic preprocessing and postprocessing.

### Method Signature

```python
def predict(
    self, 
    df,              # pandas DataFrame with OHLCV data
    x_timestamp,     # Historical timestamps
    y_timestamp,     # Prediction timestamps
    pred_len,        # Number of steps to predict
    T=1.0,           # Sampling temperature
    top_k=0,         # Top-k filtering (0 = disabled)
    top_p=0.9,       # Nucleus sampling threshold
    sample_count=1,  # Number of samples to average
    verbose=True     # Show progress bar
)
```

### Prediction Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        ValCols["Validate columns"]
        FillMiss["Fill missing volume/amount"]
        CheckNaN["Check for NaN values"]
        ExtractTime["Extract time features<br/>calc_time_stamps()"]
        Normalize["Normalize & clip:<br/>mean, std per column"]
    end
    
    subgraph "Inference"
        AddBatch["Add batch dimension"]
        ToTensor["Convert to torch.Tensor"]
        CallGen["self.generate()<br/>auto_regressive_inference()"]
        Encode["tokenizer.encode()<br/>OHLCV → tokens"]
        ARLoop["Autoregressive loop:<br/>decode_s1 → decode_s2"]
        Decode["tokenizer.decode()<br/>tokens → OHLCV"]
        Average["Average samples"]
    end
    
    subgraph "Output Processing"
        RemoveBatch["Remove batch dimension"]
        Denorm["Denormalize:<br/>pred * std + mean"]
        ToDF["Convert to DataFrame<br/>indexed by y_timestamp"]
    end
    
    ValCols --> FillMiss
    FillMiss --> CheckNaN
    CheckNaN --> ExtractTime
    ExtractTime --> Normalize
    
    Normalize --> AddBatch
    AddBatch --> ToTensor
    ToTensor --> CallGen
    
    CallGen --> Encode
    Encode --> ARLoop
    ARLoop --> Decode
    Decode --> Average
    
    Average --> RemoveBatch
    RemoveBatch --> Denorm
    Denorm --> ToDF
```

### Sampling Parameters

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `T` (temperature) | Controls randomness in sampling. Higher = more random | `T=1.0` standard, `T>1.0` more diverse, `T<1.0` more deterministic |
| `top_k` | Keep only top-k highest probability tokens | `top_k=0` disables filtering |
| `top_p` | Nucleus sampling: keep tokens with cumulative probability ≤ `top_p` | `top_p=0.9` recommended balance |
| `sample_count` | Number of prediction paths generated and averaged | Higher count reduces variance |

The sampling logic is implemented using `top_k_top_p_filtering` and `sample_from_logits`.

### Example Prediction Call

```python
# Generate predictions
pred_df = predictor.predict(
    df=x_df,
    x_timestamp=x_timestamp,
    y_timestamp=y_timestamp,
    pred_len=pred_len,
    T=1.0,          # Standard temperature
    top_p=0.9,      # Nucleus sampling
    sample_count=1  # Single sample path
)

print("Forecasted Data:")
print(pred_df.head())
```

The returned `pred_df` is a pandas DataFrame with columns `['open', 'high', 'low', 'close', 'volume', 'amount']` indexed by `y_timestamp`.

**Sources:** [README.md:148-166](), [model/kronos.py:519-559](), [examples/prediction_example.py:59-69]()

---

## Autoregressive Inference Process

The core prediction logic uses autoregressive inference implemented in `auto_regressive_inference`. This function generates future tokens one step at a time, using previously generated tokens as context.

### Inference Flow

```mermaid
graph TB
    subgraph "Initialization"
        ClipInput["Clip input to [-5, 5]"]
        RepeatSamp["Repeat data by sample_count"]
        EncodeInit["tokenizer.encode(x, half=True)<br/>→ [s1_ids, s2_ids]"]
        InitBuffer["Initialize pre_buffer, post_buffer<br/>with last max_context tokens"]
    end
    
    subgraph "Autoregressive Loop (i = 0 to pred_len)"
        PrepWindow["Prepare sliding window:<br/>last max_context tokens"]
        PrepStamp["Prepare timestamps:<br/>context_start to context_end"]
        DecS1["model.decode_s1()<br/>→ s1_logits, context"]
        SampS1["sample_from_logits()<br/>T, top_p → sample_pre"]
        DecS2["model.decode_s2(context, sample_pre)<br/>→ s2_logits"]
        SampS2["sample_from_logits()<br/>T, top_p → sample_post"]
        UpdateBuf["Update buffers:<br/>append new tokens, slide window"]
    end
    
    subgraph "Finalization"
        ConcatTok["Concatenate generated tokens"]
        FinalDec["tokenizer.decode()<br/>→ continuous values"]
        ReshapeBatch["Reshape by sample_count"]
        MeanSamp["Average across samples"]
    end
    
    ClipInput --> RepeatSamp
    RepeatSamp --> EncodeInit
    EncodeInit --> InitBuffer
    
    InitBuffer --> PrepWindow
    PrepWindow --> PrepStamp
    PrepStamp --> DecS1
    DecS1 --> SampS1
    SampS1 --> DecS2
    DecS2 --> SampS2
    SampS2 --> UpdateBuf
    UpdateBuf --> PrepWindow
    
    UpdateBuf --> ConcatTok
    ConcatTok --> FinalDec
    FinalDec --> ReshapeBatch
    ReshapeBatch --> MeanSamp
```

### Key Implementation Details

1. **Sliding Window Management**: The function maintains circular buffers (`pre_buffer`, `post_buffer`) to store the most recent `max_context` tokens. When the context exceeds `max_context`, the buffers roll using `torch.roll`.

2. **Two-Stage Token Generation**: For each step, the model first predicts coarse tokens (s1) using `decode_s1`, then predicts fine tokens (s2) using `decode_s2` conditioned on the sampled s1 tokens.

3. **Multi-Sample Averaging**: When `sample_count > 1`, the input is replicated, inference runs in parallel for all samples, and results are averaged to reduce prediction variance.

4. **Context Management**: The function dynamically handles contexts shorter than `max_context` and ensures proper indexing when the sequence length grows beyond the maximum context window.

**Sources:** [model/kronos.py:389-469](), [model/kronos.py:508-517]()

---

## Context Length Constraints

The `max_context` parameter defines the maximum sequence length the model can process. This is determined by the model architecture and must be respected during inference.

### Model Context Limits

| Model | max_context | Recommendation |
|-------|-------------|----------------|
| `Kronos-mini` | 2048 | Can handle longer lookback windows |
| `Kronos-small` | 512 | Standard lookback ≤ 512 |
| `Kronos-base` | 512 | Standard lookback ≤ 512 |

### Automatic Truncation

The `KronosPredictor` automatically handles cases where input length exceeds `max_context`. The autoregressive inference function uses a sliding window approach:

- If `initial_seq_len ≤ max_context`: Uses all available context.
- If `initial_seq_len > max_context`: Uses only the last `max_context` tokens.

This behavior is implemented where the buffer is initialized with the most recent tokens.

**Sources:** [README.md:99](), [model/kronos.py:408-454]()

---

## Complete Usage Example

The following diagram shows a complete end-to-end example workflow combining all steps:

```mermaid
graph TB
    Start["Start"]
    
    subgraph "Load Models"
        L1["KronosTokenizer.from_pretrained()<br/>'NeoQuasar/Kronos-Tokenizer-base'"]
        L2["Kronos.from_pretrained()<br/>'NeoQuasar/Kronos-small'"]
    end
    
    subgraph "Initialize Predictor"
        Init["KronosPredictor(model, tokenizer,<br/>device='cuda:0', max_context=512)"]
    end
    
    subgraph "Load & Prepare Data"
        LoadCSV["pd.read_csv('data.csv')"]
        ParseTime["pd.to_datetime(df['timestamps'])"]
        SliceX["x_df = df[:lookback-1]<br/>x_timestamp = timestamps[:lookback-1]"]
        SliceY["y_timestamp = timestamps[lookback:lookback+pred_len-1]"]
    end
    
    subgraph "Predict"
        Call["predictor.predict(df, x_timestamp,<br/>y_timestamp, pred_len,<br/>T=1.0, top_p=0.9)"]
        Return["Returns: pd.DataFrame<br/>columns: [open, high, low, close, volume, amount]<br/>index: y_timestamp"]
    end
    
    Start --> L1
    L1 --> L2
    L2 --> Init
    Init --> LoadCSV
    LoadCSV --> ParseTime
    ParseTime --> SliceX
    SliceX --> SliceY
    SliceY --> Call
    Call --> Return
```

A complete runnable example is provided in `examples/prediction_example.py`. For batch prediction of multiple time series, see `examples/prediction_batch_example.py`.

**Sources:** [README.md:101-166](), [examples/prediction_example.py:1-81](), [examples/prediction_batch_example.py:1-73]()

---

# Page: Batch Prediction Example

# Batch Prediction Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [examples/prediction_example.py](examples/prediction_example.py)

</details>



This page demonstrates the batch prediction capabilities of Kronos. While the standard `predict` method handles single time-series sequences, the `predict_batch` interface allows for efficient parallel processing of multiple financial instruments or different time windows simultaneously.

## Purpose and Scope

The batch prediction workflow is designed to optimize inference throughput when forecasting for a portfolio of assets. It leverages GPU parallelism by grouping multiple input sequences into a single tensor operation. This section covers:
- Loading larger model variants (e.g., `Kronos-base`).
- Preparing lists of DataFrames and timestamps for batching.
- Utilizing the `predict_batch` method in `KronosPredictor`.

## Batch Prediction Workflow

The batch prediction process extends the basic usage by wrapping multiple historical windows into Python lists. The `KronosPredictor` then handles the internal padding and batching logic required by the underlying Transformer model.

### Batch Processing Logic

```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw CSV Data"] --> B["Split into N Windows"]
        B --> C["df_list: [df1, df2, ... dfN]"]
        B --> D["x_timestamp_list: [xt1, xt2, ... xtN]"]
        B --> E["y_timestamp_list: [yt1, yt2, ... ytN]"]
    end

    subgraph "KronosPredictor.predict_batch"
        C & D & E --> F["Internal Batching"]
        F --> G["Batch Tokenization"]
        G --> H["Parallel Transformer Inference"]
        H --> I["Batch De-tokenization"]
        I --> J["Inverse Normalization"]
    end

    subgraph "Output"
        J --> K["pred_df: Concatenated Forecasts"]
    end
```
Sources: [examples/prediction_batch_example.py:48-72](), [README.md:95-97]()

## Implementation Example

The following example demonstrates how to perform batch inference using the `Kronos-base` model. It slices a single stock's historical data into five overlapping or sequential windows to predict them in one call.

### 1. Initialization
Load the `Kronos-base` model (102.3M parameters) and its corresponding tokenizer.

```python
from model import Kronos, KronosTokenizer, KronosPredictor

# Load Model and Tokenizer
tokenizer = KronosTokenizer.from_pretrained('/path/to/Kronos-Tokenizer-base/')
model = Kronos.from_pretrained("/path/to/Kronos-base/")

# Instantiate Predictor on GPU
predictor = KronosPredictor(model, tokenizer, device="cuda:0", max_context=512)
```
Sources: [examples/prediction_batch_example.py:41-46](), [README.md:77-82]()

### 2. Data Preparation for Batching
Input data must be organized into lists where each element corresponds to a single prediction task.

| Variable | Type | Description |
| :--- | :--- | :--- |
| `df_list` | `List[pd.DataFrame]` | List of historical OHLCV DataFrames. |
| `x_timestamp_list` | `List[pd.Series]` | List of historical timestamp series. |
| `y_timestamp_list` | `List[pd.Series]` | List of target future timestamp series. |

```python
import pandas as pd

df = pd.read_csv("./data/XSHG_5min_600977.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

lookback = 400
pred_len = 120

dfs, xtsp, ytsp = [], [], []

# Create 5 distinct windows for batch prediction
for i in range(5):
    start_idx = i * 400
    idf = df.loc[start_idx : start_idx + lookback - 1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
    i_x_timestamp = df.loc[start_idx : start_idx + lookback - 1, 'timestamps']
    i_y_timestamp = df.loc[start_idx + lookback : start_idx + lookback + pred_len - 1, 'timestamps']

    dfs.append(idf)
    xtsp.append(i_x_timestamp)
    ytsp.append(i_y_timestamp)
```
Sources: [examples/prediction_batch_example.py:48-65]()

### 3. Executing Batch Prediction
The `predict_batch` method is invoked with the prepared lists.

```python
pred_df = predictor.predict_batch(
    df_list=dfs,
    x_timestamp_list=xtsp,
    y_timestamp_list=ytsp,
    pred_len=pred_len,
)
```
Sources: [examples/prediction_batch_example.py:67-72]()

## Code Entity Mapping

The following diagram maps the high-level prediction concepts to the specific classes and methods implemented in the Kronos codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Batch Forecasting"]
        P2["Context Window"]
        P3["Target Horizon"]
    end

    subgraph "Code Entity Space (model/)"
        C1["KronosPredictor.predict_batch"]
        C2["max_context (int)"]
        C3["pred_len (int)"]
        C4["Kronos (Transformer)"]
        C5["KronosTokenizer"]
    end

    P1 --- C1
    P2 --- C2
    P3 --- C3
    C1 --> C4
    C1 --> C5
```
Sources: [examples/prediction_batch_example.py:5-46](), [README.md:108-122]()

## Comparison: Single vs. Batch Prediction

| Feature | `predict` | `predict_batch` |
| :--- | :--- | :--- |
| **Input Type** | Single `pd.DataFrame` | `List` of `pd.DataFrame` |
| **Throughput** | Lower (Sequential) | Higher (Parallel) |
| **Memory Usage** | Minimal | Higher (depends on batch size) |
| **Use Case** | Real-time single asset tracking | Portfolio analysis, Backtesting |

Sources: [examples/prediction_example.py:60-69](), [examples/prediction_batch_example.py:67-72]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/prediction_example.png](figures/prediction_example.png)
- [model/__init__.py](model/__init__.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document provides a detailed technical overview of the core architectural components that comprise the Kronos foundation model system. It covers the two-stage design consisting of the tokenizer, autoregressive model, and end-to-end predictor interface, along with their underlying neural network modules and data flow patterns.

For training and fine-tuning these components, see [Fine-tuning Guide](#4). For practical usage examples, see [Web UI](#5). For complete API documentation, see [Examples and Tutorials](#6).

## Two-Stage Architecture Overview

Kronos implements a novel two-stage architecture that separates the quantization of financial time series data from autoregressive generation. This design enables efficient tokenization of continuous OHLCV data while maintaining the expressive power of large language models for sequence modeling.

```mermaid
graph TB
    subgraph "Stage 1: Tokenization"
        [RawData] --> [KT]
        [KT] --> [Encoder]
        [Encoder] --> [BSQ]
        [BSQ] --> [Decoder]
        [Decoder] --> [Tokens]
        
        [RawData]["Raw K-line Data<br/>(OHLCV + Volume/Amount)"]
        [KT]["KronosTokenizer<br/>model/kronos.py:13-178"]
        [Tokens]["Hierarchical Tokens<br/>(s1_tokens, s2_tokens)"]
        
        subgraph "Tokenizer Components"
            [Encoder]["Encoder Transformers<br/>TransformerBlock"]
            [BSQ]["BSQuantizer<br/>Binary Spherical Quantization"]
            [Decoder]["Decoder Transformers<br/>TransformerBlock"]
        end
    end
    
    subgraph "Stage 2: Autoregressive Generation"
        [Tokens] --> [KM]
        [KM] --> [Predictions]
        
        [KM]["Kronos Model<br/>model/kronos.py:180-329"]
        [Predictions]["Token Predictions<br/>(s1_logits, s2_logits)"]
        
        subgraph "Model Components"
            [HE]["HierarchicalEmbedding<br/>model/module.py:424-453"]
            [TE]["TemporalEmbedding<br/>model/module.py:545-572"]
            [TB]["TransformerBlock Stack<br/>model/module.py:474-493"]
            [DH]["DualHead<br/>model/module.py:495-523"]
        end
        
        [KM] --> [HE]
        [KM] --> [TE]
        [HE] --> [TB]
        [TE] --> [TB]
        [TB] --> [DH]
    end
    
    subgraph "End-to-End Interface"
        [Predictions] --> [KP]
        [KP] --> [FinalOutput]
        
        [KP]["KronosPredictor<br/>model/kronos.py:454-522"]
        [FinalOutput]["Financial Forecasts<br/>OHLCV Predictions"]
    end
```

**Sources:** [model/kronos.py:1-522](), [model/module.py:1-578]()

## KronosTokenizer Architecture

The `KronosTokenizer` class implements the first stage of the Kronos architecture, converting continuous financial time series into discrete hierarchical tokens using a hybrid quantization approach. It utilizes a `BSQuantizer` [model/kronos.py:72]() to achieve binary spherical quantization.

```mermaid
graph LR
    subgraph "KronosTokenizer Forward Pass"
        [Input] --> [Embed]
        [Embed] --> [EncStack]
        [EncStack] --> [QuantEmbed]
        [QuantEmbed] --> [BSQ]
        [BSQ] --> [PostQuant]
        [PostQuant] --> [DecStack]
        [DecStack] --> [Head]
        [Head] --> [Output]
        
        [Input]["Input Tensor<br/>(B, T, d_in)"]
        [Embed]["Linear Embedding<br/>self.embed"]
        [EncStack]["Encoder Stack<br/>self.encoder"]
        [QuantEmbed]["Quantization Embedding<br/>self.quant_embed"]
        [BSQ]["BSQuantizer<br/>self.tokenizer"]
        [PostQuant]["Post-Quantization<br/>self.post_quant_embed"]
        [DecStack]["Decoder Stack<br/>self.decoder"]
        [Head]["Output Head<br/>self.head"]
        [Output]["Reconstructed Output<br/>(z_pre, z)"]
    end
    
    subgraph "BSQuantizer Components"
        [BSQ] --> [BinaryQuant]
        [BSQ] --> [EntropyLoss]
        [BSQ] --> [CommitLoss]
        
        [BinaryQuant]["Binary Quantization<br/>bits to {-1, +1}"]
        [EntropyLoss]["Entropy Regularization<br/>codebook_entropy"]
        [CommitLoss]["Commitment Loss<br/>beta parameter"]
    end
```

**Sources:** [model/kronos.py:40-113](), [model/module.py:39-221]()

### Key Methods and Components

| Method | Purpose | Input/Output |
|--------|---------|--------------|
| `forward()` | Full tokenization pipeline | Input: `(B, T, d_in)` → Output: `(z_pre, z), bsq_loss, quantized, z_indices` [model/kronos.py:74-113]() |
| `encode()` | Data to token conversion | Input: `(B, T, d_in)` → Output: `z_indices` [model/kronos.py:142-160]() |
| `decode()` | Token to data reconstruction | Input: `z_indices` → Output: `(B, T, d_in)` [model/kronos.py:161-178]() |
| `indices_to_bits()` | Index to bit representation | Input: `indices` → Output: `bipolar bits` [model/kronos.py:115-140]() |

The tokenizer uses hierarchical quantization with `s1_bits` and `s2_bits` parameters [model/kronos.py:53-54](), creating a total codebook dimension of `s1_bits + s2_bits`. For details, see [KronosTokenizer](#3.1).

**Sources:** [model/kronos.py:115-178](), [model/module.py:39-221]()

## Kronos Model Architecture  

The `Kronos` class implements the autoregressive transformer that operates on the hierarchical tokens produced by the tokenizer. It uses a sophisticated embedding scheme and dependency-aware decoding via the `DualHead` [model/module.py:495]() and `DependencyAwareLayer` [model/module.py:455]().

```mermaid
graph TB
    subgraph "Kronos Model Forward Pass"
        [TokenIds] --> [HierEmbed]
        [TempEmbed] --> [HierEmbed]
        [HierEmbed] --> [TokenDrop]
        
        [TokenIds]["Token IDs<br/>(s1_ids, s2_ids)"]
        [HierEmbed]["HierarchicalEmbedding<br/>self.embedding"]
        [TempEmbed]["TemporalEmbedding<br/>self.time_emb"]
        [TokenDrop]["Token Dropout<br/>self.token_drop"]
        
        subgraph "Transformer Stack"
            [TB1]["TransformerBlock 1"]
            [TB2]["TransformerBlock 2"] 
            [TBN]["TransformerBlock N"]
            [TB1] --> [TB2]
            [TB2] --> [TBN]
        end
        
        [TokenDrop] --> [TB1]
        [TBN] --> [Norm]
        [Norm]["RMSNorm<br/>self.norm"]
        
        subgraph "Dual Decoding"
            [Norm] --> [S1Head]
            [Norm] --> [DepLayer]
            [DepLayer] --> [S2Head]
            
            [S1Head]["S1 Head<br/>self.head"]
            [DepLayer]["DependencyAwareLayer<br/>self.dep_layer"]
            [S2Head]["S2 Conditional Head<br/>self.head.cond_forward"]
        end
        
        [S1Head] --> [S1Logits]
        [S2Head] --> [S2Logits]
        [S1Logits]["s1_logits"]
        [S2Logits]["s2_logits"]
    end
```

**Sources:** [model/kronos.py:239-276](), [model/module.py:424-572]()

### Hierarchical Token Processing

The model processes tokens through a two-level hierarchy:

1. **S1 Tokens**: Primary tokens representing coarse features.
2. **S2 Tokens**: Secondary tokens representing fine-grained details, predicted conditionally.

The `DependencyAwareLayer` [model/module.py:455]() enables S2 token generation to depend on S1 token embeddings. For details, see [Kronos Model](#3.2).

**Sources:** [model/module.py:455-472](), [model/kronos.py:267-275]()

## KronosPredictor Interface

The `KronosPredictor` class [model/kronos.py:454]() provides the end-to-end interface for making financial predictions, combining the tokenizer and model with data preprocessing and postprocessing.

```mermaid
graph LR
    subgraph "KronosPredictor.predict() Pipeline"
        [DataFrame] --> [Validate]
        [Validate] --> [TimeStamps]
        [TimeStamps] --> [Normalize]
        
        [DataFrame]["Input DataFrame<br/>OHLCV data"]
        [Validate]["Data Validation<br/>check columns & NaN"]
        [TimeStamps]["Timestamp Processing<br/>calc_time_stamps()"]
        [Normalize]["Instance Normalization<br/>(x - mean) / std"]
        
        subgraph "Generation Process"
            [ARInf] --> [Sample]
            [Sample] --> [MultiSample]
            
            [ARInf]["auto_regressive_inference()<br/>model/kronos.py:389-441"]
            [Sample]["Sampling Methods<br/>top_k, top_p, temperature"]
            [MultiSample]["Multiple Samples<br/>sample_count parameter"]
        end
        
        [Normalize] --> [ARInf]
        [MultiSample] --> [Denorm]
        
        subgraph "Output Processing"
            [Denorm] --> [OutputDF]
            
            [Denorm]["Denormalization<br/>restore original scale"]
            [OutputDF]["Output DataFrame<br/>predicted OHLCV"]
        end
    end
```

**Sources:** [model/kronos.py:454-522](), [model/kronos.py:389-441]()

### Auto-Regressive Inference

The prediction process uses `auto_regressive_inference()` [model/kronos.py:389]() with features such as:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Dynamic Context | Sliding window with `max_context` | Memory-efficient long sequences [model/kronos.py:404]() |
| Hierarchical Sampling | Separate s1/s2 token generation | Structured token dependencies [model/kronos.py:417-425]() |
| Temperature Scaling | Configurable `T` parameter | Control prediction randomness [model/kronos.py:331]() |
| Top-k/Top-p Filtering | `sample_from_logits()` | Quality control for sampling [model/kronos.py:331-387]() |

For details, see [KronosPredictor](#3.3).

**Sources:** [model/kronos.py:389-441](), [model/kronos.py:331-387]()

## Neural Network Modules

The core components are built using modular neural network blocks:
- **TransformerBlock**: Implements standard transformer layers with attention and FFN [model/module.py:474]().
- **MultiHeadAttention**: Uses Rotary Position Embeddings (RoPE) for temporal awareness [model/module.py:348]().
- **BSQuantizer**: Handles differentiable binary quantization [model/module.py:39]().

For details, see [Neural Network Modules](#3.4).

**Sources:** [model/module.py:39-572]()

---

# Page: KronosTokenizer

# KronosTokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



The `KronosTokenizer` is the first stage of the Kronos two-stage architecture, responsible for converting raw financial K-line data (OHLCV sequences) into discrete quantized tokens using Binary Spherical Quantization. This tokenization enables the autoregressive Kronos model to process financial time series data effectively by representing continuous numerical values as discrete hierarchical tokens.

## Architecture Overview

The `KronosTokenizer` implements a novel encoder-quantizer-decoder architecture that transforms continuous financial data into hierarchical binary tokens through a learned quantization process.

```mermaid
graph TB
    subgraph "KronosTokenizer Architecture [model/kronos.py]"
        A["Input K-line Data<br/>(B, T, d_in)"] --> B["embed: Linear(d_in, d_model)"]
        B --> C["encoder: ModuleList[TransformerBlock]"]
        C --> D["quant_embed: Linear(d_model, codebook_dim)"]
        D --> E["tokenizer: BSQuantizer"]
        E --> F["quantized<br/>(B, T, s1_bits + s2_bits)"]
        
        F --> G["post_quant_embed_pre: Linear(s1_bits, d_model)"]
        F --> H["post_quant_embed: Linear(codebook_dim, d_model)"]
        
        G --> I["decoder: TransformerBlock (s1 path)"]
        H --> J["decoder: TransformerBlock (full path)"]
        
        I --> K["head: Linear(d_model, d_in)"]
        J --> L["head: Linear(d_model, d_in)"]
        
        K --> M["z_pre (s1 reconstruction)"]
        L --> N["z (full reconstruction)"]
        
        E --> O["bsq_loss"]
        E --> P["z_indices"]
    end
```

**KronosTokenizer Data Flow Diagram**

Sources: [model/kronos.py:13-113](), [model/kronos.py:56-72]()

## Core Components

### KronosTokenizer Class

The main `KronosTokenizer` class inherits from `nn.Module` and `PyTorchModelHubMixin`, enabling both PyTorch integration and Hugging Face Hub distribution [model/kronos.py:13]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_in` | int | Input dimension (typically 6 for OHLCV + volume/amount) [model/kronos.py:43]() |
| `d_model` | int | Model hidden dimension [model/kronos.py:44]() |
| `n_heads` | int | Number of attention heads [model/kronos.py:45]() |
| `ff_dim` | int | Feed-forward network dimension [model/kronos.py:46]() |
| `n_enc_layers` | int | Number of encoder transformer layers [model/kronos.py:47]() |
| `n_dec_layers` | int | Number of decoder transformer layers [model/kronos.py:48]() |
| `s1_bits` | int | Number of bits for hierarchical token part 1 [model/kronos.py:53]() |
| `s2_bits` | int | Number of bits for hierarchical token part 2 [model/kronos.py:54]() |
| `beta` | float | Commit loss weight for BSQuantizer [model/module.py:53]() |
| `gamma0` | float | Per-sample entropy penalty weight [model/module.py:54]() |
| `gamma` | float | Codebook entropy penalty weight [model/module.py:55]() |
| `zeta` | float | Total entropy penalty weight [model/module.py:56]() |
| `group_size` | int | Group size for quantization approximation [model/module.py:60]() |

Sources: [model/kronos.py:40-72](), [model/module.py:39-66]()

### Binary Spherical Quantization (BSQuantizer)

The tokenizer uses a hierarchical quantization approach through the `BSQuantizer` (a wrapper around `BinarySphericalQuantizer`) [model/kronos.py:72]().

```mermaid
graph LR
    subgraph "BSQuantizer System [model/module.py]"
        A["Continuous Features<br/>(B, T, codebook_dim)"] --> B["quantize()"]
        B --> C["zq: Bipolar {-1, 1} vectors"]
        
        subgraph "Loss Calculation"
            D["commit_loss: β * mean((zq - z)² )"]
            E["soft_entropy_loss()"]
            F["entropy_penalty: γ₀*H_sample - γ*H_cb"]
        end
        
        C --> D
        A --> E
        E --> F
        
        G["Total bsq_loss: commit + ζ * entropy"]
        D --> G
        F --> G
    end
```

**Binary Spherical Quantization Process**

Sources: [model/module.py:82-129](), [model/module.py:131-155]()

## Quantization Process

### Forward Pass

The tokenizer's forward pass implements a dual-reconstruction strategy [model/kronos.py:74-113]():

1. **Encoding Phase**: Input data passes through `embed` and `encoder` transformer layers [model/kronos.py:89-92]().
2. **Quantization Phase**: Features are projected to `codebook_dim` and quantized using `BSQuantizer` [model/kronos.py:94-96]().
3. **Dual Decoding Phase**: Quantized features are decoded through two parallel paths:
   - **s1 path**: Uses only the first `s1_bits` for partial reconstruction (`z_pre`) [model/kronos.py:98-107]().
   - **Full path**: Uses complete `s1_bits + s2_bits` for full reconstruction (`z`) [model/kronos.py:101-111]().

Sources: [model/kronos.py:74-113]()

### Hierarchical Token Structure

The tokenizer produces hierarchical tokens with two levels:

- **s1_bits**: Coarse-grained bits (typically 8-10 bits) [model/kronos.py:53]().
- **s2_bits**: Fine-grained bits (typically 8-10 bits) [model/kronos.py:54]().
- **codebook_dim**: Total bits `s1_bits + s2_bits` [model/kronos.py:55]().

This hierarchical structure enables the autoregressive model to predict tokens in stages, first generating coarse tokens then conditioning fine tokens on the coarse predictions.

Sources: [model/kronos.py:53-55](), [model/kronos.py:98-101]()

## Key Methods

### Encode Method

The `encode` method converts input data to discrete token indices [model/kronos.py:142-160]():

```python
def encode(self, x, half=False):
    z = self.embed(x)
    for layer in self.encoder:
        z = layer(z)
    z = self.quant_embed(z)
    bsq_loss, quantized, z_indices = self.tokenizer(z, half=half, collect_metrics=False)
    return z_indices
```

Sources: [model/kronos.py:153-159]()

### Decode Method

The `decode` method reconstructs data from discrete token indices [model/kronos.py:161-177]():

```python
def decode(self, x, half=False):
    x = self.indices_to_bits(x, half=half)
    z = self.post_quant_embed(x)
    for layer in self.decoder:
        z = layer(z)
    z = self.head(z)
    return z
```

The decode process uses `indices_to_bits` to convert discrete indices back to bipolar quantized vectors [model/kronos.py:115-140]().

Sources: [model/kronos.py:171-177]()

## Integration with Kronos System

The `KronosTokenizer` integrates with the broader Kronos system through several interfaces:

```mermaid
graph TB
    subgraph "Kronos System Integration"
        A["Financial Data<br/>(OHLCV)"] --> B["KronosTokenizer.encode()"]
        B --> C["z_indices<br/>(Hierarchical Tokens)"]
        C --> D["Kronos Model<br/>(Autoregressive Predictor)"]
        D --> E["Predicted Tokens"]
        E --> F["KronosTokenizer.decode()"]
        F --> G["Predicted OHLCV"]
    end
```

**KronosTokenizer System Integration**

### Hugging Face Hub Distribution

The tokenizer supports loading from Hugging Face Hub using the `PyTorchModelHubMixin` [model/kronos.py:13]():

```python
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
```

Sources: [model/kronos.py:13]()

### Entropy Regularization

To ensure high codebook utilization, the `BinarySphericalQuantizer` uses a `DifferentiableEntropyFunction` [model/module.py:10-33](). This applies an entropy penalty during training to maximize the information content of the discrete tokens [model/module.py:110-116]().

Sources: [model/module.py:10-36](), [model/module.py:110-117]()

---

# Page: Kronos Model

# Kronos Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document covers the `Kronos` autoregressive transformer model, which is the core neural network component of the Kronos system. The Kronos model processes discrete tokens produced by the `KronosTokenizer` and generates predictions through hierarchical token generation. For information about the tokenization process, see [KronosTokenizer](#3.1). For the end-to-end prediction interface, see [KronosPredictor](#3.3).

## Architecture Overview

The `Kronos` model is an autoregressive transformer specifically designed for financial time series forecasting. It operates on hierarchical discrete tokens (s1 and s2 tokens) and generates predictions through a two-stage hierarchical decoding process.

```mermaid
graph TB
    subgraph "Input Processing"
        S1["s1_ids<br/>(Primary tokens)"] 
        S2["s2_ids<br/>(Secondary tokens)"]
        TS["stamp<br/>(Temporal stamps)"]
        HE["HierarchicalEmbedding<br/>embedding"]
        TE["TemporalEmbedding<br/>time_emb"] 
        TD["TokenDropout<br/>token_drop"]
    end
    
    subgraph "Transformer Backbone"
        TB1["TransformerBlock[0]<br/>transformer[0]"]
        TB2["TransformerBlock[1]<br/>transformer[1]"]
        TBN["TransformerBlock[n-1]<br/>transformer[n-1]"]
        NORM["RMSNorm<br/>norm"]
    end
    
    subgraph "Hierarchical Output"
        DH["DualHead<br/>head"]
        DAL["DependencyAwareLayer<br/>dep_layer"]
        S1L["s1_logits"]
        S2L["s2_logits"]
    end
    
    S1 --> HE
    S2 --> HE
    TS --> TE
    HE --> TD
    TE --> TD
    TD --> TB1
    TB1 --> TB2
    TB2 --> TBN
    TBN --> NORM
    NORM --> DH
    NORM --> DAL
    DH --> S1L
    DAL --> DH
    DAL --> S2L
```

**Architecture Components**
The `Kronos` model consists of hierarchical token embedding, temporal encoding, transformer backbone processing, and dependency-aware hierarchical decoding.

Sources: [model/kronos.py:180-223](), [model/kronos.py:239-276]()

## Input Processing

The model processes three types of inputs through specialized embedding layers that convert discrete tokens and temporal information into dense representations.

### Hierarchical Token Embedding

The `HierarchicalEmbedding` component processes s1 and s2 token IDs into unified embeddings:

| Component | Purpose | Vocabulary Size | Implementation |
|-----------|---------|-----------------|----------------|
| `emb_s1` | Primary token embedding | `2^s1_bits` | `nn.Embedding` [model/module.py:435]() |
| `emb_s2` | Secondary token embedding | `2^s2_bits` | `nn.Embedding` [model/module.py:436]() |
| `fusion_proj` | Combine embeddings | - | `nn.Linear(d_model*2, d_model)` [model/module.py:437]() |

The embedding process concatenates s1 and s2 embeddings, then projects them to the model dimension using a fusion layer [model/module.py:448-451]().

Sources: [model/module.py:424-452](), [model/kronos.py:214]()

### Temporal Embedding

The `TemporalEmbedding` component encodes time information from multiple temporal features:

```mermaid
graph LR
    subgraph "Temporal Features"
        MIN["minute (0-59)"]
        HOUR["hour (0-23)"]
        WEEK["weekday (0-6)"]
        DAY["day (1-31)"]
        MON["month (1-12)"]
    end
    
    subgraph "Embedding Layers"
        MINE["minute_embed"]
        HOURE["hour_embed"] 
        WEEKE["weekday_embed"]
        DAYE["day_embed"]
        MONE["month_embed"]
    end
    
    subgraph "Output"
        SUM["Additive Combination"]
        TEMB["time_embedding"]
    end
    
    MIN --> MINE
    HOUR --> HOURE
    WEEK --> WEEKE
    DAY --> DAYE
    MON --> MONE
    
    MINE --> SUM
    HOURE --> SUM
    WEEKE --> SUM
    DAYE --> SUM
    MONE --> SUM
    
    SUM --> TEMB
```

**Temporal Encoding Process**
The temporal embedding combines multiple time features through separate embedding layers and additive fusion [model/module.py:566-570]().

Sources: [model/module.py:545-571](), [model/kronos.py:215](), [model/kronos.py:255-257]()

## Transformer Backbone

The transformer backbone consists of multiple `TransformerBlock` modules that process the embedded inputs through self-attention and feed-forward layers.

### TransformerBlock Architecture

Each `TransformerBlock` implements the standard transformer architecture with RMSNorm and rotary positional encoding:

```mermaid
graph TB
    subgraph "TransformerBlock Components"
        INPUT["Input<br/>x"]
        NORM1["RMSNorm<br/>norm1"]
        ATTN["MultiHeadAttentionWithRoPE<br/>self_attn"]
        RES1["Residual Connection"]
        NORM2["RMSNorm<br/>norm2"] 
        FFN["FeedForward<br/>ffn"]
        RES2["Residual Connection"]
        OUTPUT["Output"]
    end
    
    INPUT --> NORM1
    NORM1 --> ATTN
    INPUT --> RES1
    ATTN --> RES1
    RES1 --> NORM2
    NORM2 --> FFN
    RES1 --> RES2
    FFN --> RES2
    RES2 --> OUTPUT
```

**Transformer Block Flow**
Each transformer block applies pre-normalization with residual connections around attention and feed-forward layers [model/module.py:488-491]().

The attention mechanism uses rotary positional encoding (RoPE) [model/module.py:365-368]() and causal masking for autoregressive generation [model/module.py:355-357]().

Sources: [model/module.py:474-492](), [model/module.py:339-377](), [model/kronos.py:216-218]()

## Hierarchical Token Generation

The model generates tokens hierarchically, first predicting s1 tokens, then using them to condition s2 token generation through a dependency-aware mechanism.

### Two-Stage Decoding Process

```mermaid
graph TB
    subgraph "Stage 1: s1 Generation"
        CTX["Context<br/>from transformer"]
        DH1["DualHead.forward<br/>head(x)"]
        S1LOG["s1_logits"]
        SAMP1["Sampling/Teacher Forcing"]
        S1EMB["s1 Embedding<br/>embedding.emb_s1"]
    end
    
    subgraph "Stage 2: s2 Generation"
        DAL["DependencyAwareLayer<br/>dep_layer"]
        DH2["DualHead.cond_forward<br/>head.cond_forward"]
        S2LOG["s2_logits"]
    end
    
    CTX --> DH1
    DH1 --> S1LOG
    S1LOG --> SAMP1
    SAMP1 --> S1EMB
    CTX --> DAL
    S1EMB --> DAL
    DAL --> DH2
    DH2 --> S2LOG
```

**Hierarchical Decoding Architecture**
The model first generates s1 tokens, then uses them to condition s2 token generation through cross-attention [model/kronos.py:265-275]().

The `DependencyAwareLayer` implements cross-attention between the transformer context and s1 embeddings to condition s2 generation [model/module.py:455-471]().

Sources: [model/kronos.py:265-275](), [model/module.py:455-471](), [model/module.py:495-522]()

### Inference Methods

The model provides specialized methods for efficient hierarchical inference:

| Method | Purpose | Returns | Use Case |
|--------|---------|---------|----------|
| `forward` | Full forward pass | `(s1_logits, s2_logits)` | Training [model/kronos.py:239-276]() |
| `decode_s1` | S1-only decoding | `(s1_logits, context)` | Inference stage 1 [model/kronos.py:278-308]() |
| `decode_s2` | S2 conditional decoding | `s2_logits` | Inference stage 2 [model/kronos.py:310-328]() |

The separate decoding methods enable efficient autoregressive generation by avoiding redundant computation of the transformer context.

Sources: [model/kronos.py:239-275](), [model/kronos.py:278-308](), [model/kronos.py:310-328]()

## Supporting Components

### DualHead Output Layer

The `DualHead` component provides separate projection heads for s1 and s2 token prediction:

```mermaid
graph LR
    subgraph "DualHead Structure"
        INPUT["Hidden State<br/>d_model"]
        PROJ1["proj_s1<br/>Linear(d_model, 2^s1_bits)"]
        PROJ2["proj_s2<br/>Linear(d_model, 2^s2_bits)"]
        OUT1["s1_logits"]
        OUT2["s2_logits"]
    end
    
    INPUT --> PROJ1
    INPUT --> PROJ2
    PROJ1 --> OUT1
    PROJ2 --> OUT2
```

**Dual Output Head Design**
Separate linear projections map hidden states to vocabularies for each token type [model/module.py:510-511]().

Sources: [model/module.py:495-522](), [model/kronos.py:222]()

### Weight Initialization

The model applies custom weight initialization in the `_init_weights` method [model/kronos.py:225-237]():

- Linear layers: Xavier normal initialization [model/kronos.py:229]()
- Embeddings: Normal distribution with std = `d_model^(-0.5)` [model/kronos.py:232]()
- LayerNorm/RMSNorm: Ones for weight, zeros for bias [model/kronos.py:234-236]()

Sources: [model/kronos.py:225-237]()

## Configuration Parameters

The `Kronos` model constructor accepts the following key parameters [model/kronos.py:198-212]():

| Parameter | Type | Purpose |
|-----------|------|---------|
| `s1_bits` | int | Primary token vocabulary size (2^s1_bits) |
| `s2_bits` | int | Secondary token vocabulary size (2^s2_bits) |
| `n_layers` | int | Number of transformer blocks |
| `d_model` | int | Model dimension |
| `n_heads` | int | Number of attention heads |
| `ff_dim` | int | Feed-forward network dimension |
| `*_dropout_p` | float | Various dropout probabilities |
| `learn_te` | bool | Whether to use learnable temporal embeddings |

Sources: [model/kronos.py:198-223]()

---

# Page: KronosPredictor

# KronosPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



The `KronosPredictor` class provides the end-to-end inference interface for the Kronos system. It combines the trained `KronosTokenizer` and `Kronos` model to perform financial time series forecasting with automatic data preprocessing, normalization, and post-processing.

For information about the core model components, see [Kronos Model](#3.2) and [KronosTokenizer](#3.1). For training these components, see [Sequential Training Pipeline](#4.4).

## Overview

The `KronosPredictor` serves as the primary user-facing interface for making predictions with Kronos models. It abstracts away the complexity of data preprocessing, tensor operations, and autoregressive generation, providing a simple API that accepts pandas DataFrames and returns prediction results.

**Key Responsibilities:**
- Data validation and preprocessing (handling missing columns like `volume` or `amount`).
- Instance normalization and clipping to handle high-noise financial data.
- Timestamp encoding for temporal embeddings (extracting minute, hour, weekday, etc.).
- Autoregressive inference coordination using hierarchical token prediction.
- Inverse normalization and result formatting back into OHLCV space.

Sources: [model/kronos.py:454-521](), [model/kronos.py:483-497]()

## Architecture

### Predictor Workflow

```mermaid
graph TD
    A["Input DataFrame"] --> B["validate_input()"]
    B --> C["calc_time_stamps()"]
    C --> D["normalize_data()"]
    D --> E["convert_to_tensors()"]
    E --> F["auto_regressive_inference()"]
    F --> G["inverse_normalize()"]
    G --> H["Output DataFrame"]
    
    subgraph "KronosPredictor Class"
        I["tokenizer: KronosTokenizer"]
        J["model: Kronos"]
        K["device: str"]
        L["max_context: int"]
        M["clip: float"]
    end
    
    F --> I
    F --> J
```

**Predictor Components Integration**

```mermaid
graph LR
    subgraph "KronosPredictor Logic"
        A["predict() / predict_batch()"] --> B["generate()"]
        B --> C["auto_regressive_inference()"]
        
        subgraph "Core Code Entities"
            D["tokenizer: KronosTokenizer"]
            E["model: Kronos"]
        end
        
        C --> D
        C --> E
        D --> F["encode() / decode()"]
        E --> G["decode_s1() / decode_s2()"]
    end
    
    subgraph "Generation Process"
        H["sample_from_logits()"]
        I["top_k_top_p_filtering()"]
        G --> H
        H --> I
    end
```

Sources: [model/kronos.py:454-521](), [model/kronos.py:389-441](), [model/kronos.py:523-565]()

## Core Methods

### Constructor

The `KronosPredictor` constructor initializes the prediction interface with required components:

```python
def __init__(self, model, tokenizer, device="cuda:0", max_context=512, clip=5)
```

**Parameters:**
- `model`: Trained `Kronos` transformer model [model/kronos.py:228]().
- `tokenizer`: Trained `KronosTokenizer` for data quantization [model/kronos.py:13]().
- `device`: Target device for inference (default: "cuda:0").
- `max_context`: Maximum context length for autoregressive generation (e.g., 512 for base models) [README.md:79-82]().
- `clip`: Clipping value for normalized data (default: 5).

**Column Mappings:**
- `price_cols`: `['open', 'high', 'low', 'close']`
- `vol_col`: `'volume'`
- `amt_vol`: `'amount'`
- `time_cols`: `['minute', 'hour', 'weekday', 'day', 'month']`

Sources: [model/kronos.py:456-468]()

### predict() and predict_batch()

The main prediction interfaces accept pandas DataFrames or lists of DataFrames for batch processing.

| Method | Description | Source |
| :--- | :--- | :--- |
| `predict()` | Predicts for a single time series sequence. | [model/kronos.py:481-521]() |
| `predict_batch()` | Efficiently predicts for multiple sequences in a single batch. | [model/kronos.py:523-565]() |

**Common Parameters:**
- `df / df_list`: Input DataFrame(s) with OHLCV data.
- `x_timestamp / x_timestamp_list`: Historical timestamps.
- `y_timestamp / y_timestamp_list`: Future timestamps for prediction.
- `pred_len`: Number of future steps to predict.
- `T`: Temperature for sampling (default: 1.0).
- `top_k`: Top-k filtering for token sampling.
- `top_p`: Nucleus sampling threshold (default: 0.9).
- `sample_count`: Number of prediction samples for averaging.

Sources: [model/kronos.py:481-565]()

## Data Processing Pipeline

### Input Validation and Preprocessing

```mermaid
graph TD
    A["Input DataFrame"] --> B{"Check OHLC Columns"}
    B -->|Missing| C["Raise ValueError"]
    B -->|Present| D{"Volume/Amount?"}
    D -->|Missing Volume| E["Fill with 0.0"]
    D -->|Missing Amount| F["Calculate: Volume * Close"]
    D -->|Both Present| G["Validate No NaN"]
    E --> G
    F --> G
    G -->|NaN Found| H["Raise ValueError"]
    G -->|Valid| I["Proceed to Normalization"]
```

**Data Requirements:**
- Required columns: `['open', 'high', 'low', 'close']`.
- If `volume` is missing, it is filled with zeros [model/kronos.py:492]().
- If `amount` is missing, it is estimated as `volume * close` [model/kronos.py:495]().
- No NaN values are permitted in the final input tensor [model/kronos.py:497]().

Sources: [model/kronos.py:483-497]()

### Timestamp Processing

The `calc_time_stamps()` function extracts temporal features from pandas datetime objects:

```python
def calc_time_stamps(x_timestamp):
    time_df = pd.DataFrame()
    time_df['minute'] = x_timestamp.dt.minute
    time_df['hour'] = x_timestamp.dt.hour
    time_df['weekday'] = x_timestamp.dt.weekday
    time_df['day'] = x_timestamp.dt.day
    time_df['month'] = x_timestamp.dt.month
    return time_df
```

These features are used by the model's `TemporalEmbedding` to provide seasonal/cyclical context.

Sources: [model/kronos.py:444-451]()

### Normalization Strategy

The predictor applies instance-based normalization to ensure robustness across different asset price scales:

1. **Compute Statistics:** `x_mean, x_std = np.mean(x, axis=0), np.std(x, axis=0)` [model/kronos.py:506-507]().
2. **Normalize:** `x = (x - x_mean) / (x_std + 1e-5)` [model/kronos.py:508]().
3. **Clip:** `x = np.clip(x, -self.clip, self.clip)` [model/kronos.py:509]().
4. **Inverse Transform:** After prediction, values are scaled back: `preds = preds * (x_std + 1e-5) + x_mean` [model/kronos.py:518]().

Sources: [model/kronos.py:506-518]()

## Autoregressive Inference

### Generation Process

```mermaid
graph TD
    A["auto_regressive_inference()"] --> B["Encode Context to Tokens"]
    B --> C["For Step in pred_len"]
    C --> D["Truncate to max_context"]
    D --> E["model.decode_s1()"]
    E --> F["sample_from_logits()"]
    F --> G["model.decode_s2(s1_token)"]
    G --> H["sample_from_logits()"]
    H --> I["Append new token to Sequence"]
    I --> J{"More Steps?"}
    J -->|Yes| C
    J -->|No| K["tokenizer.decode(full_sequence)"]
    K --> L["Average Samples"]
    L --> M["Return Denormalized Data"]
```

**Key Features:**
- **Context Management:** Maintains a sliding window of `max_context` length (typically 512) [model/kronos.py:401]().
- **Hierarchical Sampling:** Generates `s1` (coarse) bits first, then generates `s2` (fine) bits conditioned on `s1` [model/kronos.py:406-414]().
- **Stochasticity:** Supports temperature and nucleus sampling via `top_k_top_p_filtering` [model/kronos.py:331-386]().

Sources: [model/kronos.py:389-441](), [model/kronos.py:331-386]()

## Integration Points

### Usage Example

```python
from model import Kronos, KronosTokenizer, KronosPredictor

# 1. Load Components
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")

# 2. Instantiate Predictor
predictor = KronosPredictor(model, tokenizer, device="cuda:0", max_context=512)

# 3. Make Forecast
# df contains ['open', 'high', 'low', 'close', 'volume', 'amount']
predictions = predictor.predict(
    df=df_historical,
    x_timestamp=df_historical['timestamps'],
    y_timestamp=future_timestamps,
    pred_len=120,
    sample_count=5
)
```

Sources: [README.md:107-151](), [examples/prediction_batch_example.py:42-72]()

---

# Page: Neural Network Modules

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document details the low-level neural network building blocks used throughout the Kronos codebase. These modules are foundational components assembled by higher-level classes like `KronosTokenizer` [model/kronos.py:13-38]() and the `Kronos` model [model/kronos.py:194-222]().

The modules are organized into five categories:
- **Transformer Building Blocks**: Core attention and feedforward components
- **Binary Spherical Quantization**: Vector quantization for tokenization
- **Hierarchical Embeddings**: Multi-level token representations
- **Temporal Embeddings**: Time-based feature encoding
- **Dependency-Aware Layers**: Cross-attention mechanisms for hierarchical tokens

All modules are defined in [model/module.py:1-571]().

---

## Module Hierarchy

The following diagram shows how the modules compose into higher-level architectures:

```mermaid
graph TB
    subgraph "High-Level Models"
        KT["KronosTokenizer"]
        KM["Kronos Model"]
    end
    
    subgraph "Composite Modules"
        TB["TransformerBlock"]
        DAL["DependencyAwareLayer"]
        BSQ["BSQuantizer"]
        DH["DualHead"]
    end
    
    subgraph "Attention Modules"
        MHA["MultiHeadAttentionWithRoPE"]
        MHCA["MultiHeadCrossAttentionWithRoPE"]
        ROPE["RotaryPositionalEmbedding"]
    end
    
    subgraph "Core Components"
        FF["FeedForward"]
        RMS["RMSNorm"]
    end
    
    subgraph "Embedding Modules"
        HE["HierarchicalEmbedding"]
        TE["TemporalEmbedding"]
        FE["FixedEmbedding"]
    end
    
    subgraph "Quantization"
        BINSQ["BinarySphericalQuantizer"]
        DEF["DifferentiableEntropyFunction"]
    end
    
    KT --> TB
    KT --> BSQ
    KM --> TB
    KM --> DAL
    KM --> HE
    KM --> TE
    KM --> DH
    
    TB --> MHA
    TB --> FF
    TB --> RMS
    
    DAL --> MHCA
    DAL --> RMS
    
    MHA --> ROPE
    MHCA --> ROPE
    
    BSQ --> BINSQ
    BINSQ --> DEF
    
    HE --> DH
    TE --> FE
```

**Sources:** [model/module.py:1-571](), [model/kronos.py:13-113](), [model/kronos.py:194-297]()

---

## Transformer Building Blocks

### TransformerBlock

The `TransformerBlock` class implements a standard Transformer decoder block with pre-normalization (RMSNorm before attention and FFN) [model/module.py:465-483]().

**Architecture:**
```
Input → RMSNorm → Self-Attention → Residual → RMSNorm → FFN → Residual → Output
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `d_model` | int | Hidden dimension size |
| `n_heads` | int | Number of attention heads |
| `ff_dim` | int | Feedforward intermediate dimension (default: 1024) |
| `ffn_dropout_p` | float | Dropout probability in FFN |
| `attn_dropout_p` | float | Dropout probability in attention |
| `resid_dropout_p` | float | Dropout probability for residual connections |

**Forward Signature:**
```python
def forward(self, x, key_padding_mask=None)
```

**Data Flow:**

```mermaid
graph LR
    Input["x<br/>[B, L, D]"]
    N1["RMSNorm"]
    Attn["MultiHeadAttentionWithRoPE"]
    R1["Residual<br/>Connection"]
    N2["RMSNorm"]
    FFN["FeedForward"]
    R2["Residual<br/>Connection"]
    Output["output<br/>[B, L, D]"]
    
    Input --> N1
    N1 --> Attn
    Attn --> R1
    Input --> R1
    R1 --> N2
    N2 --> FFN
    FFN --> R2
    R1 --> R2
    R2 --> Output
```

**Sources:** [model/module.py:465-483]()

---

### RMSNorm

Root Mean Square Layer Normalization provides faster and more stable normalization than LayerNorm by normalizing based on RMS rather than mean and variance [model/module.py:257-268]().

**Formula:**
```
RMSNorm(x) = x / sqrt(mean(x²) + ε) * weight
```

**Implementation Details:**
- Operates on the last dimension (`dim=-1`) [model/module.py:267]()
- Learnable scaling parameter `weight` initialized to ones [model/module.py:261]()
- Default epsilon: `1e-5` [model/module.py:260]()
- Computation performed in float32 for numerical stability [model/module.py:265]()

**Sources:** [model/module.py:257-268]()

---

### MultiHeadAttentionWithRoPE

Implements multi-head self-attention with Rotary Position Embeddings (RoPE) for relative positional encoding [model/module.py:315-353]().

**Architecture Components:**
| Component | Purpose |
|-----------|---------|
| `q_proj`, `k_proj`, `v_proj` | Linear projections for Q, K, V |
| `out_proj` | Output projection |
| `rotary` | `RotaryPositionalEmbedding` instance |
| `resid_dropout` | Dropout on output |

**Forward Process:**

```mermaid
graph TB
    Input["x [B, L, D]"]
    QProj["q_proj"]
    KProj["k_proj"]
    VProj["v_proj"]
    Q["Q [B, H, L, D/H]"]
    K["K [B, H, L, D/H]"]
    V["V [B, H, L, D/H]"]
    RoPE["RotaryPositionalEmbedding"]
    QRot["Q_rot"]
    KRot["K_rot"]
    SDPA["scaled_dot_product_attention<br/>is_causal=True"]
    Reshape["Transpose & Reshape"]
    OutProj["out_proj"]
    Dropout["resid_dropout"]
    Output["output [B, L, D]"]
    
    Input --> QProj --> Q
    Input --> KProj --> K
    Input --> VProj --> V
    Q --> RoPE
    K --> RoPE
    RoPE --> QRot
    RoPE --> KRot
    QRot --> SDPA
    KRot --> SDPA
    V --> SDPA
    SDPA --> Reshape
    Reshape --> OutProj
    OutProj --> Dropout
    Dropout --> Output
```

**Key Features:**
- Causal masking (`is_causal=True`) for autoregressive generation [model/module.py:345]()
- Support for key padding mask [model/module.py:346]()
- Flash attention via `F.scaled_dot_product_attention` [model/module.py:344-348]()
- RoPE applied before attention computation [model/module.py:341-342]()

**Sources:** [model/module.py:315-353]()

---

### RotaryPositionalEmbedding

Rotary Position Embedding (RoPE) encodes position information by rotating query and key vectors in pairs of dimensions [model/module.py:284-312]().

**Initialization:**
```python
inv_freq = 1.0 / (10000 ** (torch.arange(0, dim, 2).float() / dim))
```
[model/module.py:290]()

**Rotation Mechanism:**
```python
def _rotate_half(self, x):
    x1, x2 = x.chunk(2, dim=-1)
    return torch.cat((-x2, x1), dim=-1)
```
[model/module.py:301-303]()

**Forward Application:**
```python
q_rot = (q * cos) + (_rotate_half(q) * sin)
k_rot = (k * cos) + (_rotate_half(k) * sin)
```
[model/module.py:311-312]()

**Caching:** Precomputes and caches `cos` and `sin` matrices for each sequence length to avoid redundant computation [model/module.py:294-299]().

**Sources:** [model/module.py:284-312]()

---

### FeedForward

Implements the SwiGLU feedforward network, which uses a gated linear unit with SiLU activation [model/module.py:271-281]().

**Architecture:**
```python
output = dropout(w2(silu(w1(x)) * w3(x)))
```
[model/module.py:281]()

This is the GLU variant where:
- `w1` and `w3` are parallel linear projections to `ff_dim` [model/module.py:274-275]()
- Element-wise multiplication gates the activation [model/module.py:281]()
- `w2` projects back to `d_model` [model/module.py:276]()

**Compared to Standard FFN:**
- Standard: `FFN(x) = w2(relu(w1(x)))`
- SwiGLU: `FFN(x) = w2(silu(w1(x)) * w3(x))`

**Parameters:**
| Parameter | Shape | Bias |
|-----------|-------|------|
| `w1` | `[d_model, ff_dim]` | No |
| `w3` | `[d_model, ff_dim]` | No |
| `w2` | `[ff_dim, d_model]` | No |

**Sources:** [model/module.py:271-281]()

---

## Binary Spherical Quantization

Binary Spherical Quantization (BSQ) enables efficient vector quantization by mapping continuous embeddings to binary codes on a hypersphere.

### BinarySphericalQuantizer

The core quantization module that converts continuous embeddings into binary codes with entropy regularization [model/module.py:39-223]().

**Key Concepts:**

| Concept | Description |
|---------|-------------|
| **Binary Codes** | Embeddings quantized to {-1, +1}^K [model/module.py:85-87]() |
| **Codebook Size** | 2^K possible codes for K-bit quantization [model/module.py:71]() |
| **Group Quantization** | Code divided into groups for efficient entropy computation [model/module.py:59-60]() |
| **Entropy Regularization** | Encourages uniform codebook usage [model/module.py:111]() |
| **Soft Entropy** | Differentiable approximation using softmax distances [model/module.py:110, 131-155]() |

**Quantization Process:**

```mermaid
graph TB
    Input["z [B, L, K]<br/>Continuous embeddings"]
    Quant["quantize()<br/>Binarize: z > 0 → +1, else -1"]
    STE["Straight-Through<br/>Estimator<br/>z + (zhat - z).detach()"]
    Scale["Scale by<br/>1/sqrt(K)<br/>if l2_norm"]
    CommitLoss["Commit Loss<br/>β * ||zq.detach() - z||²"]
    EntropyPen["Entropy Penalty<br/>γ₀*H_sample - γ*H_codebook"]
    TotalLoss["Total Loss"]
    Output["zq [B, L, K]<br/>Quantized codes"]
    
    Input --> Quant
    Quant --> STE
    STE --> Scale
    Scale --> Output
    
    Input --> CommitLoss
    Output --> CommitLoss
    STE --> EntropyPen
    
    CommitLoss --> TotalLoss
    EntropyPen --> TotalLoss
```

**Entropy Computation:**

The module computes two types of entropy:

1. **Per-Sample Entropy** (H_sample): Measures bit diversity within each sample [model/module.py:146-148]().
2. **Codebook Entropy** (H_codebook): Measures uniformity of code usage across batch [model/module.py:152-155]().

**Group-Based Approximation:**

For K=32 bits, computing entropy over 2^32 codes is infeasible. The implementation divides the K bits into groups of size `group_size` (e.g., 9) [model/module.py:135](), computing entropy separately for each group [model/module.py:138-155]().

**Sources:** [model/module.py:39-223]()

---

### BSQuantizer

Wrapper around `BinarySphericalQuantizer` that handles hierarchical token splitting [model/module.py:225-254]().

**Architecture:**

```mermaid
graph LR
    Input["z [B, L, s1_bits + s2_bits]"]
    Norm["F.normalize<br/>L2 normalize"]
    BSQ["BinarySphericalQuantizer"]
    Split["Optional Split<br/>if half=True"]
    S1["s1_bits<br/>Coarse tokens"]
    S2["s2_bits<br/>Fine tokens"]
    Indices["bits_to_indices"]
    Output["z_indices"]
    
    Input --> Norm
    Norm --> BSQ
    BSQ --> Split
    Split --> S1
    Split --> S2
    S1 --> Indices
    S2 --> Indices
    Indices --> Output
```

**Binary to Index Conversion:**
```python
indices = (bits >= 0).long() * self.basis[:bits.size(-1)]
return indices.sum(-1)
```
[model/module.py:241-242]()

**Sources:** [model/module.py:225-254]()

---

### DifferentiableEntropyFunction

Custom autograd function for differentiable entropy computation with respect to binary codes [model/module.py:10-36]().

**Forward Pass:**
1. Convert codes to binary indices [model/module.py:13-14]().
2. Count occurrences using `scatter_reduce` [model/module.py:15-19]().
3. Compute probability and entropy [model/module.py:20-21]().

**Backward Pass:**
Calculates the gradient for the discrete codes using the probabilities calculated in the forward pass to enable end-to-end training [model/module.py:27-32]().

**Sources:** [model/module.py:10-36]()

---

## Hierarchical Token Embeddings

### HierarchicalEmbedding

Embeds hierarchical tokens by fusing coarse (s1) and fine (s2) token embeddings [model/module.py:400-443]().

**Hierarchical Token Structure:**

```mermaid
graph TB
    Token["Composite Token ID<br/>Range: [0, 2^(s1_bits + s2_bits) - 1]"]
    Split["split_token()"]
    S1["s1_ids<br/>High bits<br/>token_id >> s2_bits"]
    S2["s2_ids<br/>Low bits<br/>token_id & mask"]
    E1["emb_s1"]
    E2["emb_s2"]
    S1Emb["s1_emb * sqrt(d_model)"]
    S2Emb["s2_emb * sqrt(d_model)"]
    Concat["Concatenate<br/>[s1_emb, s2_emb]"]
    Fusion["fusion_proj<br/>Linear: 2*d_model → d_model"]
    Output["output [B, L, d_model]"]
    
    Token --> Split
    Split --> S1
    Split --> S2
    S1 --> E1
    S2 --> E2
    E1 --> S1Emb
    E2 --> S2Emb
    S1Emb --> Concat
    S2Emb --> Concat
    Concat --> Fusion
    Fusion --> Output
```

**Token Splitting Logic:**
```python
s2_ids = x & ((1 << self.s2_bits) - 1)
s1_ids = x >> self.s2_bits
```
[model/module.py:421-422]()

**Sources:** [model/module.py:400-443]()

---

### DualHead

Prediction head that outputs separate logits for s1 and s2 tokens [model/module.py:486-513]().

**Architecture:**

```mermaid
graph TB
    Input["Hidden States<br/>[B, L, d_model]"]
    P1["proj_s1<br/>Linear: d_model → 2^s1_bits"]
    P2["proj_s2<br/>Linear: d_model → 2^s2_bits"]
    L1["s1_logits<br/>[B, L, 2^s1_bits]"]
    L2["s2_logits<br/>[B, L, 2^s2_bits]"]
    
    Input --> P1
    Input --> P2
    P1 --> L1
    P2 --> L2
```

**Loss Computation:**
The `compute_loss` method calculates cross-entropy for both token types, supporting padding masks [model/module.py:503-513]().

**Sources:** [model/module.py:486-513]()

---

## Temporal Embeddings

### TemporalEmbedding

Encodes temporal features (minute, hour, weekday, day, month) as embeddings [model/module.py:536-562]().

**Temporal Features:**
| Feature | Range | Vocab Size |
|---------|-------|------------|
| Minute | 0-59 | 60 |
| Hour | 0-23 | 24 |
| Weekday | 0-6 | 7 |
| Day | 1-31 | 32 |
| Month | 1-12 | 13 |

**Architecture:**
Features are embedded separately and summed together [model/module.py:557-562]().

**Sources:** [model/module.py:536-562]()

---

### FixedEmbedding

Sinusoidal position embedding (non-learnable) based on the original Transformer paper [model/module.py:516-533]().

**Sinusoidal Formula:**
Uses `sin` and `cos` patterns precomputed during initialization [model/module.py:521-526]().

**Sources:** [model/module.py:516-533]()

---

## Dependency-Aware Layers

### DependencyAwareLayer

Enables cross-attention between hierarchical tokens, allowing fine tokens (s2) to attend to coarse tokens (s1) [model/module.py:446-462]().

**Architecture:**

```mermaid
graph TB
    Hidden["hidden_states<br/>[B, L, d_model]<br/>(s1 representations)"]
    Sibling["sibling_embed<br/>[B, L, d_model]<br/>(s2 representations)"]
    CA["MultiHeadCrossAttentionWithRoPE<br/>Q=sibling, K=hidden, V=hidden"]
    Attn["attn_out"]
    Add["hidden + attn_out"]
    Norm["RMSNorm"]
    Output["output [B, L, d_model]"]
    
    Sibling --> CA
    Hidden --> CA
    CA --> Attn
    Hidden --> Add
    Attn --> Add
    Add --> Norm
    Norm --> Output
```

**Sources:** [model/module.py:446-462]()

---

### MultiHeadCrossAttentionWithRoPE

Cross-attention variant where queries and keys come from different sources [model/module.py:356-397]().

**Causal Behavior:**
Uses `self.training` as a flag to determine if causal masking should be applied [model/module.py:388]().

**Sources:** [model/module.py:356-397]()

---

## Summary Table

| Module | Type | Purpose | Used By |
|--------|------|---------|---------|
| `TransformerBlock` | Composite | Pre-norm transformer layer | `KronosTokenizer`, `Kronos` |
| `MultiHeadAttentionWithRoPE` | Attention | Self-attention with positional encoding | `TransformerBlock` |
| `MultiHeadCrossAttentionWithRoPE` | Attention | Cross-attention for dependency | `DependencyAwareLayer` |
| `RotaryPositionalEmbedding` | Positional | Rotary position encoding | Attention modules |
| `FeedForward` | FFN | SwiGLU feedforward network | `TransformerBlock` |
| `RMSNorm` | Normalization | Root mean square normalization | `TransformerBlock`, `DependencyAwareLayer` |
| `BinarySphericalQuantizer` | Quantization | Binary vector quantization with entropy | `BSQuantizer` |
| `BSQuantizer` | Quantization | Hierarchical quantization wrapper | `KronosTokenizer` |
| `HierarchicalEmbedding` | Embedding | Fused s1+s2 token embedding | `Kronos` |
| `TemporalEmbedding` | Embedding | Temporal feature encoding | `Kronos` |
| `FixedEmbedding` | Embedding | Sinusoidal positional embedding | `TemporalEmbedding` |
| `DependencyAwareLayer` | Composite | s2 conditioned on s1 | `Kronos` |
| `DualHead` | Output | Separate s1/s2 predictions | `Kronos` |
| `DifferentiableEntropyFunction` | Utility | Differentiable entropy computation | `BinarySphericalQuantizer` |

**Sources:** [model/module.py:1-571](), [model/kronos.py:13-297]()

---

# Page: Fine-tuning Guide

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

# Page: CSV Fine-tuning Overview

# CSV Fine-tuning Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)

</details>



## Purpose and Scope

This document provides a technical overview of the CSV-based fine-tuning system in Kronos. This system enables the adaptation of pre-trained Kronos models to custom financial datasets stored in CSV format. The CSV fine-tuning pipeline is designed for general-purpose financial time series data and provides a configuration-driven approach to model customization.

This page covers the high-level architecture, workflow, and components of the CSV fine-tuning system. For detailed information on specific aspects:
- CSV data format and preprocessing: see page 4.2 (Data Format and Preparation)
- Configuration file structure and parameters: see page 4.3 (Configuration System)
- Automated sequential training: see page 4.4 (Sequential Training Pipeline)
- Tokenizer training details: see page 4.5 (Training Tokenizer)
- Predictor training details: see page 4.6 (Training Predictor)
- Multi-GPU training setup: see page 4.7 (Distributed Training with DDP)
- Qlib-based fine-tuning for Chinese markets: see pages 4.8 (Qlib Integration) and 4.9 (Backtesting with Qlib)

## What is CSV Fine-tuning

CSV fine-tuning adapts pre-trained Kronos models to custom financial datasets. While Kronos models are pre-trained on broad global exchange data, fine-tuning on domain-specific data improves prediction accuracy for particular markets, assets, or specific trading intervals (e.g., 5-minute K-lines).

The CSV fine-tuning system provides:
- **Flexibility**: Works with any OHLCV time series data in CSV format [finetune_csv/README.md:10-17]().
- **Two-stage adaptation**: Separately fine-tunes the tokenizer and predictor to handle domain-specific data distributions [finetune_csv/README.md:52-68]().
- **Configuration-driven**: All parameters are controlled via YAML configuration files [finetune_csv/README.md:32-48]().
- **Multiple training modes**: Supports sequential automated training or individual component control [finetune_csv/README.md:52-80]().
- **Distributed training**: Multi-GPU support via PyTorch DDP and `torchrun` [finetune_csv/README.md:82-90]().

**Sources:** [finetune_csv/README.md:1-6](), [finetune_csv/README.md:10-17](), [finetune_csv/README.md:32-48](), [finetune_csv/README.md:52-90]()

## System Architecture

### CSV Fine-tuning System Components

The CSV fine-tuning system consists of three main layers: configuration, training scripts, and model artifacts.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["configs/config_ali09988_candle-5min.yaml<br/>Data paths<br/>Hyperparameters<br/>Model settings"]
        ConfigLoader["finetune_csv/utils/config.py<br/>ConfigLoader class<br/>CustomFinetuneConfig class<br/>Path resolution"]
    end
    
    subgraph "Training Scripts Layer"
        TrainSeq["finetune_csv/train_sequential.py<br/>Automated pipeline<br/>Tokenizer → Predictor<br/>Checkpoint management"]
        TrainTok["finetune_csv/finetune_tokenizer.py<br/>Tokenizer fine-tuning<br/>Reconstruction loss<br/>BSQuantizer adaptation"]
        TrainBase["finetune_csv/finetune_base_model.py<br/>Predictor fine-tuning<br/>MSE loss<br/>Autoregressive training"]
    end
    
    subgraph "Data Processing"
        CSVData["data/HK_ali_09988_kline_5min_all.csv<br/>OHLCV + timestamps<br/>Custom CSV format"]
        Dataset["finetune_csv/utils/dataset.py<br/>FinancialDataset class<br/>Sliding windows<br/>Normalization"]
        DataLoader["torch.utils.data.DataLoader<br/>Batching<br/>Shuffling<br/>DDP sampler"]
    end
    
    subgraph "Model Components"
        PretrainedTok["HF Hub: NeoQuasar/Kronos-Tokenizer-base<br/>KronosTokenizer.from_pretrained()"]
        PretrainedPred["HF Hub: NeoQuasar/Kronos-{mini/small/base/large}<br/>Kronos.from_pretrained()"]
        FinetunedTok["Fine-tuned KronosTokenizer<br/>Domain-adapted codebook<br/>Custom quantization"]
        FinetunedPred["Fine-tuned Kronos<br/>Custom dataset weights<br/>Improved predictions"]
    end
    
    subgraph "Output Artifacts"
        TokCheckpoint["{base_save_path}/{exp_name}/<br/>tokenizer/best_model/<br/>config.json<br/>pytorch_model.bin"]
        PredCheckpoint["{base_save_path}/{exp_name}/<br/>basemodel/best_model/<br/>config.json<br/>pytorch_model.bin"]
        Logs["{base_save_path}/logs/<br/>Training logs<br/>Validation metrics<br/>Loss curves"]
    end
    
    Config --> ConfigLoader
    ConfigLoader --> TrainSeq
    ConfigLoader --> TrainTok
    ConfigLoader --> TrainBase
    
    CSVData --> Dataset
    Dataset --> DataLoader
    DataLoader --> TrainTok
    DataLoader --> TrainBase
    
    PretrainedTok --> TrainTok
    PretrainedPred --> TrainBase
    
    TrainTok --> FinetunedTok
    FinetunedTok --> TrainBase
    TrainBase --> FinetunedPred
    
    TrainTok --> TokCheckpoint
    TrainBase --> PredCheckpoint
    TrainTok --> Logs
    TrainBase --> Logs
    
    TrainSeq -.->|"Orchestrates"| TrainTok
    TrainSeq -.->|"Orchestrates"| TrainBase
```

**Sources:** [finetune_csv/README.md:32-49](), [finetune_csv/README.md:52-80](), [finetune_csv/README.md:94-104]()

## Training Workflow

The CSV fine-tuning process follows a two-stage sequential workflow, where the tokenizer is adapted to the new data distribution before the predictor is trained on the resulting tokens.

```mermaid
graph LR
    subgraph "Stage 1: Tokenizer Fine-tuning"
        PreTok["Pre-trained<br/>KronosTokenizer"] --> TokTrain["Tokenizer Training<br/>Reconstruction loss<br/>(finetune_tokenizer.py)"]
        TokData["CSV Data<br/>OHLCV windows"] --> TokTrain
        TokTrain --> FineTok["Fine-tuned<br/>Tokenizer Checkpoint"]
    end
    
    subgraph "Stage 2: Predictor Fine-tuning"
        FineTok --> PredTrain["Predictor Training<br/>MSE loss<br/>(finetune_base_model.py)"]
        PrePred["Pre-trained<br/>Kronos Model"] --> PredTrain
        PredData["CSV Data<br/>Lookback/Predict windows"] --> PredTrain
        PredTrain --> FinePred["Fine-tuned<br/>Predictor Checkpoint"]
    end
    
    subgraph "Training Methods"
        Method1["Method 1:<br/>train_sequential.py<br/>Automated pipeline"]
        Method2["Method 2:<br/>Individual scripts<br/>Manual control"]
        Method3["Method 3:<br/>torchrun + DDP<br/>Multi-GPU"]
    end
    
    Method1 -.->|"Executes both stages"| TokTrain
    Method1 -.->|"Executes both stages"| PredTrain
    Method2 -.->|"Step 1"| TokTrain
    Method2 -.->|"Step 2"| PredTrain
    Method3 -.->|"Distributed execution"| TokTrain
    Method3 -.->|"Distributed execution"| PredTrain
```

**Sources:** [finetune_csv/README.md:52-90](), [finetune_csv/README.md:94-104]()

## File Structure

The CSV fine-tuning system is organized in the `finetune_csv/` directory with the following key files:

| File | Purpose | Key Components |
|------|---------|----------------|
| `finetune_csv/train_sequential.py` | Automated sequential training pipeline | Orchestrates tokenizer and predictor training with dependency management [finetune_csv/README.md:52-68]() |
| `finetune_csv/finetune_tokenizer.py` | Tokenizer fine-tuning script | Loads pre-trained `KronosTokenizer`, trains on reconstruction task [finetune_csv/README.md:75-76]() |
| `finetune_csv/finetune_base_model.py` | Predictor fine-tuning script | Loads fine-tuned tokenizer and pre-trained `Kronos` model, trains on prediction task [finetune_csv/README.md:78-80]() |
| `finetune_csv/configs/config_ali09988_candle-5min.yaml` | Example configuration file | Data paths, hyperparameters (`lookback_window`, `predict_window`), model settings [finetune_csv/README.md:37-48]() |
| `finetune_csv/data/HK_ali_09988_kline_5min_all.csv` | Example data file | Sample Hong Kong stock (Alibaba) 5-minute K-line data [finetune_csv/README.md:23-29]() |

**Sources:** [finetune_csv/README.md:23-30](), [finetune_csv/README.md:37-48](), [finetune_csv/README.md:52-80]()

## Two-Stage Training Process

The CSV fine-tuning system requires a two-stage approach due to the hierarchical architecture of Kronos models.

```mermaid
graph TB
    subgraph "Natural Language Space (Abstract Concepts)"
        DataDist["Custom Market Distribution<br/>(e.g. HK Stock Volatility)"]
        Task["Forecasting Task<br/>(Predict future OHLCV)"]
    end

    subgraph "Code Entity Space (Implementation)"
        Tokenizer["KronosTokenizer<br/>(finetune_tokenizer.py)"]
        Quantizer["BSQuantizer<br/>(Spherical Quantization)"]
        Predictor["Kronos Transformer<br/>(finetune_base_model.py)"]
        Dataset["FinancialDataset<br/>(utils/dataset.py)"]
    end

    DataDist -- "Adapted by" --> Tokenizer
    Tokenizer -- "Uses" --> Quantizer
    Dataset -- "Provides windows to" --> Tokenizer
    Dataset -- "Provides tokens to" --> Predictor
    Tokenizer -- "Outputs discrete tokens for" --> Predictor
    Predictor -- "Learns" --> Task

    style Tokenizer stroke-dasharray: 5 5
    style Predictor stroke-dasharray: 5 5
```

**Key insight:** The tokenizer must be adapted first because the predictor depends on the tokenizer's discrete representation. Training the predictor with a non-adapted tokenizer would learn patterns that don't match the domain-specific token distribution generated by the `BSQuantizer`.

**Sources:** [finetune_csv/README.md:73-80]()

## Training Methods

The CSV fine-tuning system provides three methods for training, each suited to different use cases.

### Method 1: Sequential Training (Recommended)

The `finetune_csv/train_sequential.py` script provides automated orchestration of both training stages.

**Usage:**
```bash
# Complete training (tokenizer + predictor)
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml

# Skip existing models (resume interrupted training)
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-existing

# Train only tokenizer
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-basemodel

# Train only predictor (requires existing fine-tuned tokenizer)
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-tokenizer
```

**Sources:** [finetune_csv/README.md:52-68]()

### Method 2: Individual Component Training

For fine-grained control, train each component separately using dedicated scripts.

**Usage:**
```bash
# Step 1: Train tokenizer
python finetune_tokenizer.py --config configs/config_ali09988_candle-5min.yaml

# Step 2: Train predictor (requires fine-tuned tokenizer from Step 1)
python finetune_base_model.py --config configs/config_ali09988_candle-5min.yaml
```

**Sources:** [finetune_csv/README.md:70-80]()

### Method 3: Distributed Training (DDP)

For faster training on multiple GPUs, use `torchrun` with PyTorch DDP.

**Usage:**
```bash
# Set communication backend (nccl for NVIDIA GPUs, gloo for CPU/mixed)
DIST_BACKEND=nccl \
torchrun --standalone --nproc_per_node=8 train_sequential.py --config configs/config_ali09988_candle-5min.yaml
```

**Sources:** [finetune_csv/README.md:82-90]()

## Data Requirements

The CSV fine-tuning system requires specific data format and structure to ensure the `FinancialDataset` can correctly generate training windows.

### Required Columns

| Column | Description | Can be zero? |
|--------|-------------|--------------|
| `timestamps` | DateTime stamps for each data point | No |
| `open` | Opening price | No |
| `high` | Highest price | No |
| `low` | Lowest price | No |
| `close` | Closing price | No |
| `volume` | Trading volume | Yes |
| `amount` | Trading amount | Yes |

**Reference dataset:** `data/HK_ali_09988_kline_5min_all.csv` provides a complete example of the proper data format [finetune_csv/README.md:29]().

**Sources:** [finetune_csv/README.md:8-29]()

## Output Artifacts

The training process generates structured outputs for model deployment and analysis.

| Artifact | Save Path | Contents |
|----------|-----------|----------|
| **Tokenizer** | `{base_save_path}/{exp_name}/tokenizer/best_model/` | Fine-tuned `KronosTokenizer` weights and config [finetune_csv/README.md:97]() |
| **Predictor** | `{base_save_path}/{exp_name}/basemodel/best_model/` | Fine-tuned `Kronos` weights and config [finetune_csv/README.md:98]() |
| **Logs** | `{base_save_path}/logs/` | Detailed logs and metrics [finetune_csv/README.md:102]() |

**Sources:** [finetune_csv/README.md:94-104]()

---

# Page: Data Format and Preparation

# Data Format and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [finetune/dataset.py](finetune/dataset.py)
- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)
- [finetune_csv/data/HK_ali_09988_kline_5min_all.csv](finetune_csv/data/HK_ali_09988_kline_5min_all.csv)

</details>



This document specifies the data format requirements and preparation procedures for fine-tuning Kronos models. It covers both CSV-based and Qlib-based data pipelines, including column specifications, validation rules, and windowing concepts used for time series segmentation.

For configuration of training parameters, see [4.3 Configuration System](). For the complete training workflow, see [4.4 Sequential Training Pipeline]().

## Purpose and Scope

This page details the technical requirements for input data used in Kronos fine-tuning:
- **CSV Format**: Column names, data types, and timestamp specifications.
- **Qlib Format**: Feature fields and data loading procedures used in the `QlibDataset` [finetune/dataset.py:9-21]().
- **Windowing**: Lookback and prediction window concepts used to segment time series [finetune/dataset.py:44-44]().
- **Normalization**: Pre-processing steps to ensure data stability during training [finetune/dataset.py:112-117]().

---

## CSV Data Format

### Required Columns

CSV files must contain exactly seven columns in the following order:

| Column Name | Data Type | Description | Required |
|-------------|-----------|-------------|----------|
| `timestamps` | DateTime | Timestamp for each data point | Yes |
| `open` | Float | Opening price | Yes |
| `high` | Float | Highest price | Yes |
| `low` | Float | Lowest price | Yes |
| `close` | Float | Closing price | Yes |
| `volume` | Float | Trading volume (can be 0) | Yes |
| `amount` | Float | Trading amount (can be 0) | Yes |

**Sources:** [finetune_csv/README.md:10-19](), [finetune_csv/README_CN.md:10-19]()

### Timestamp Format

Timestamps must follow the format: `YYYY/MM/DD H:MM` (e.g., `2019/11/26 9:35`). The timestamps should be:
- **Monotonically increasing** (sorted chronologically) [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:2-68]()
- **Regularly spaced** (consistent time intervals between consecutive records)
- **Complete** (no missing timestamps in the sequence)

### Example CSV Data

```csv
timestamps,open,close,high,low,volume,amount
2019/11/26 9:35,182.45215,184.45215,184.95215,182.45215,15136000,0
2019/11/26 9:40,184.35215,183.85215,184.55215,183.45215,4433300,0
2019/11/26 9:45,183.85215,183.35215,183.95215,182.95215,3070900,0
```

A complete reference dataset is available at `data/HK_ali_09988_kline_5min_all.csv`.

**Sources:** [finetune_csv/README.md:21-29](), [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-4]()

---

## Qlib Data Pipeline

### Feature Extraction

The `QlibDataset` class handles the extraction of financial features and time-based features from pre-processed pickle files [finetune/dataset.py:34-42]().

The system automatically generates the following time features from the `datetime` index:
- `minute`, `hour`, `weekday`, `day`, `month` [finetune/dataset.py:60-64]()

### Data Loading Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        DS["Financial Dataset"]
        FEAT["Market Features"]
        TIME["Temporal Context"]
    end

    subgraph "Code Entity Space"
        QLD["QlibDataset Class"]
        PKL["*.pkl Data Files"]
        DF["pandas.DataFrame"]
        IDX["self.indices (symbol, start_idx)"]
    end

    DS -- "represented by" --> PKL
    PKL -- "loaded into" --> DF
    FEAT -- "mapped to" --> DF
    TIME -- "extracted by" --> QLD
    QLD -- "manages" --> IDX
    IDX -- "points to" --> DF
```

**Sources:** [finetune/dataset.py:9-70]()

---

## Data Validation and Normalization

### Minimum Length Requirement

Symbols must have sufficient data points to support the configured window sizes. The total window length is calculated as `lookback_window + predict_window + 1` [finetune/dataset.py:44-44]().

```python
series_len = len(df)
num_samples = series_len - self.window + 1
if num_samples > 0:
    # Process symbol
```

**Sources:** [finetune/dataset.py:55-58]()

### Normalization and Clipping

To prevent data leakage, normalization parameters (mean and standard deviation) are calculated strictly on the `lookback_window` (past data) before being applied to the entire sequence [finetune/dataset.py:107-113]().

1. **Calculate Stats**: `x_mean = np.mean(past_x, axis=0)`, `x_std = np.std(past_x, axis=0)` [finetune/dataset.py:112-113]().
2. **Apply Scaling**: `x = (x - x_mean) / (x_std + 1e-5)` [finetune/dataset.py:116-116]().
3. **Robust Clipping**: `x = np.clip(x, -self.config.clip, self.config.clip)` [finetune/dataset.py:117-117]().

---

## Windowing Concepts

### Overview

Kronos uses a sliding window approach to convert continuous time series into training samples.

```mermaid
graph LR
    subgraph "Single Training Sample"
        LB["Lookback Window<br/>(Historical Context)"]
        PW["Prediction Window<br/>(Future Target)"]
    end
    
    LB -- "Size: lookback_window" --> PW
    PW -- "Size: predict_window" --> LB
```

**Sources:** [finetune_csv/README.md:41-43](), [finetune/dataset.py:44-44]()

### Key Parameters

| Parameter | Source | Description |
|-----------|--------|-------------|
| `lookback_window` | [finetune_csv/README.md:41]() | Historical data points used as model input (e.g., 512). |
| `predict_window` | [finetune_csv/README.md:42]() | Future points the model is tasked to forecast (e.g., 48). |
| `max_context` | [finetune_csv/README.md:43]() | Maximum sequence length for the Transformer attention mechanism. |

### Dataset Sampling

The `QlibDataset` pre-computes all valid `(symbol, start_index)` pairs [finetune/dataset.py:50-51](). During training, it uses a dedicated random number generator (`self.py_rng`) to sample these indices, ensuring that the number of iterations per epoch matches `n_samples` [finetune/dataset.py:31-39]().

```python
random_idx = self.py_rng.randint(0, len(self.indices) - 1)
symbol, start_idx = self.indices[random_idx]
```

**Sources:** [finetune/dataset.py:92-96]()

---

## Summary of Data Flow

```mermaid
graph TD
    CSV["CSV/PKL Raw Data"] --> PRE["Pre-computation<br/>(indices & features)"]
    PRE --> SAMP["Random Sampling<br/>(self.py_rng)"]
    SAMP --> WIN["Window Extraction<br/>(iloc[start:end])"]
    WIN --> NORM["Lookback-based Normalization<br/>(Mean/Std)"]
    NORM --> TEN["Torch Tensor Conversion"]
    TEN --> MODEL["Kronos Model Training"]
```

**Sources:** [finetune/dataset.py:50-123](), [finetune_csv/README.md:3-3]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/config.py](finetune/config.py)
- [finetune_csv/config_loader.py](finetune_csv/config_loader.py)
- [finetune_csv/configs/config_ali09988_candle-5min.yaml](finetune_csv/configs/config_ali09988_candle-5min.yaml)

</details>



The Configuration System manages all parameters for data processing, model training, and experiment tracking. It supports two primary workflows: a YAML-based system for custom CSV fine-tuning and a Python-based configuration for Qlib-integrated pipelines.

## System Architecture

The configuration system for CSV fine-tuning uses `ConfigLoader` to parse YAML files and `CustomFinetuneConfig` to provide a structured API for the training scripts.

**System Component Diagram**

```mermaid
graph TB
    subgraph "Configuration Files"
        YAML["YAML Config Files<br/>finetune_csv/configs/*.yaml"]
    end
    
    subgraph "Loading Layer"
        CL["ConfigLoader<br/>finetune_csv/config_loader.py"]
        CFC["CustomFinetuneConfig<br/>finetune_csv/config_loader.py"]
    end
    
    subgraph "Training Pipeline"
        TS["train_sequential.py"]
        TT["train_tokenizer_csv.py"]
        TP["train_predictor_csv.py"]
    end
    
    YAML -->|"yaml.safe_load()"| CL
    CL -->|"_resolve_dynamic_paths()"| CFC
    CFC --> TS
    TS --> TT
    TS --> TP
```

Sources: [finetune_csv/config_loader.py:6-118](), [finetune_csv/configs/config_ali09988_candle-5min.yaml:1-73]()

## Path Resolution Logic

A key feature of the `ConfigLoader` is dynamic path resolution. It automatically constructs full filesystem paths based on an experiment name (`exp_name`) and a base path.

**Path Resolution Flow**

```mermaid
graph TD
    subgraph "Input YAML"
        EN["exp_name: 'HK_ali_09988'"]
        BP["base_path: '/Kronos/finetuned/'"]
        BSP_IN["base_save_path: ''"]
    end

    subgraph "ConfigLoader._resolve_dynamic_paths"
        PROC["If value is empty OR contains {exp_name}"]
        TEMP["Template: base_path + exp_name"]
    end

    subgraph "Resolved Config"
        BSP_OUT["base_save_path: '/Kronos/finetuned/HK_ali_09988'"]
        FT_OUT["finetuned_tokenizer: '/Kronos/finetuned/HK_ali_09988/tokenizer/best_model'"]
    end

    EN --> PROC
    BP --> TEMP
    BSP_IN --> PROC
    PROC --> TEMP
    TEMP --> BSP_OUT
    TEMP --> FT_OUT
```

Sources: [finetune_csv/config_loader.py:25-49]()

## Key Parameters

### Data Parameters
These settings define how the time-series data is windowed and normalized.

| Parameter | Code Entity | Description |
|-----------|-------------|-------------|
| `lookback_window` | `self.lookback_window` | Number of historical steps (e.g., 512) provided to the model. [finetune_csv/config_loader.py:123]() |
| `predict_window` | `self.predict_window` | Number of future steps (e.g., 48) the model aims to forecast. [finetune_csv/config_loader.py:124]() |
| `max_context` | `self.max_context` | Maximum sequence length allowed by the Transformer architecture. [finetune_csv/config_loader.py:125]() |
| `clip` | `self.clip` | Value used to clip normalized K-line data to handle outliers. [finetune_csv/config_loader.py:126]() |

### Training Hyperparameters
Kronos uses different learning rates for the tokenizer (reconstruction task) and the predictor (forecasting task).

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `tokenizer_learning_rate` | `2e-4` | Learning rate for BSQuantizer and tokenizer layers. [finetune_csv/config_loader.py:146]() |
| `predictor_learning_rate` | `4e-5` | Learning rate for the main Transformer (basemodel). [finetune_csv/config_loader.py:147]() |
| `tokenizer_epochs` | `30` | Training iterations for the Tokenizer stage. [finetune_csv/config_loader.py:134]() |
| `basemodel_epochs` | `20` | Training iterations for the Predictor stage. [finetune_csv/config_loader.py:135]() |
| `accumulation_steps` | `1` | Steps for gradient accumulation to simulate larger batches. [finetune_csv/config_loader.py:151]() |

Sources: [finetune_csv/config_loader.py:132-151](), [finetune/config.py:44-67]()

## Qlib Configuration (finetune/config.py)

For A-share market fine-tuning, the `Config` class in `finetune/config.py` manages Qlib-specific integration, including data ranges and instrument selection.

**Qlib Data Configuration**

```mermaid
classDiagram
    class Config {
        +qlib_data_path: str
        +instrument: str
        +feature_list: list
        +train_time_range: list
        +backtest_time_range: list
        +backtest_n_symbol_hold: int
        +_set_benchmark(instrument)
    }
    Config : lookback_window = 90
    Config : predict_window = 10
    Config : feature_list = ['open', 'high', 'low', 'close', 'vol', 'amt']
```

| Parameter | Value | Context |
|-----------|-------|---------|
| `qlib_data_path` | `"~/.qlib/qlib_data/cn_data"` | Path to Qlib binary data. [finetune/config.py:13]() |
| `instrument` | `'csi300'` | Market index or universe for training. [finetune/config.py:14]() |
| `train_time_range`| `["2011-01-01", "2022-12-31"]` | Temporal split for training. [finetune/config.py:35]() |
| `backtest_benchmark`| `SH000300` | Benchmark index for performance evaluation. [finetune/config.py:120-131]() |

Sources: [finetune/config.py:9-39](), [finetune/config.py:110-131]()

## Implementation Details

### ConfigLoader Class
The `ConfigLoader` provides a nested retrieval mechanism using dot-notation (e.g., `loader.get('training.batch_size')`).

*   **`_load_config`**: Reads the YAML file using `yaml.safe_load` and triggers path resolution. [finetune_csv/config_loader.py:13-23]()
*   **`update_config`**: Allows runtime modification of parameters, which is useful for CLI overrides. [finetune_csv/config_loader.py:81-91]()
*   **`get_model_paths`**: Specifically extracts paths for `pretrained_tokenizer` and `pretrained_predictor`. [finetune_csv/config_loader.py:69-70]()

### CustomFinetuneConfig Class
This class acts as a wrapper around `ConfigLoader` to provide typed attributes and default values. It distinguishes between `tokenizer_epochs` and `basemodel_epochs` to allow for the two-stage training process.

Sources: [finetune_csv/config_loader.py:109-178]()

---

# Page: Sequential Training Pipeline

# Sequential Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)
- [finetune_csv/train_sequential.py](finetune_csv/train_sequential.py)

</details>



## Purpose and Scope

This document describes the sequential training pipeline provided by `train_sequential.py`, which automates the complete fine-tuning workflow by training the tokenizer followed by the predictor in a single command. This is the recommended approach for fine-tuning Kronos models on custom CSV datasets.

For details on the data format requirements, see [Data Format and Preparation](#4.2). For configuration setup, see [Configuration System](#4.3). For manual control over individual component training, see [Training Tokenizer](#4.5) and [Training Predictor](#4.6).

**Sources:** [finetune_csv/README.md:1-121]()

---

## Overview

The sequential training pipeline orchestrates the complete fine-tuning process by executing two training stages in order:

1. **Tokenizer Training**: Fine-tunes the `KronosTokenizer` [model/kronos_tokenizer.py:12-14]() to learn effective quantization of the target dataset's OHLCV data.
2. **Predictor Training**: Fine-tunes the `Kronos` transformer model [model/kronos.py:12-14]() using the newly trained tokenizer.

This automated approach ensures proper dependency handling, as the predictor requires a trained tokenizer to encode training data. The pipeline manages checkpoint paths, validates prerequisites, and provides options to skip completed stages via the `SequentialTrainer` class [finetune_csv/train_sequential.py:18-20]().

**Sources:** [finetune_csv/README.md:52-68](), [finetune_csv/train_sequential.py:18-148]()

---

## Training Workflow

The following diagram illustrates the sequential training process from configuration to final model checkpoints, highlighting the internal logic of `train_sequential.py`:

```mermaid
graph TB
    Config["CustomFinetuneConfig<br/>(config_loader.py)"]
    CLI["Command-Line Arguments<br/>(--skip-tokenizer, --skip-basemodel, --skip-existing)"]
    
    Start["SequentialTrainer<br/>train_sequential.py"]
    
    CheckTok["_check_existing_models()<br/>Path: tokenizer/best_model/"]
    TrainTok["train_tokenizer_phase()<br/>Calls finetune_tokenizer.py"]
    LoadTok["KronosTokenizer.from_pretrained()"]
    
    CheckPred["_check_existing_models()<br/>Path: basemodel/best_model/"]
    TrainPred["train_basemodel_phase()<br/>Calls finetune_base_model.py"]
    
    Output["Output Models<br/>Tokenizer + Predictor"]
    
    Config --> Start
    CLI --> Start
    
    Start --> CheckTok
    
    CheckTok -->|"Not Found or<br/>--skip-existing=False"| TrainTok
    CheckTok -->|"Found and<br/>--skip-existing=True"| LoadTok
    
    TrainTok --> LoadTok
    LoadTok --> CheckPred
    
    CheckPred -->|"Not Found or<br/>--skip-existing=False"| TrainPred
    CheckPred -->|"Found and<br/>--skip-existing=True"| Output
    
    TrainPred --> Output
    
    Start -.->|"--skip-tokenizer"| CheckPred
    Start -.->|"--skip-basemodel"| Output
```

**Sources:** [finetune_csv/README.md:52-80](), [finetune_csv/train_sequential.py:51-148]()

---

## Command-Line Interface

The `train_sequential.py` script accepts the following command-line arguments, parsed in the `main` block [finetune_csv/train_sequential.py:183-200]():

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--config` | str | Yes | - | Path to YAML configuration file specifying data paths and training hyperparameters |
| `--skip-existing` | flag | No | False | Skip training stages where checkpoints already exist. |
| `--skip-tokenizer` | flag | No | False | Skip tokenizer training and proceed directly to predictor training. |
| `--skip-basemodel` | flag | No | False | Train only the tokenizer and skip predictor training. |

### Usage Examples

```bash
# Complete training workflow (tokenizer + predictor)
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml

# Resume training, skip completed stages
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-existing

# Train only tokenizer
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-basemodel

# Train only predictor (assumes tokenizer exists)
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-tokenizer
```

**Sources:** [finetune_csv/README.md:54-68](), [finetune_csv/train_sequential.py:183-200]()

---

## Sequential Training Process

### Stage 1: Tokenizer Training

The pipeline first invokes `train_tokenizer_phase()` [finetune_csv/train_sequential.py:66-146](), which:

1. Loads the pretrained `KronosTokenizer` from `config.pretrained_tokenizer_path` [finetune_csv/train_sequential.py:85]().
2. If `pre_trained_tokenizer` is False, it initializes a new architecture from `config.json` [finetune_csv/train_sequential.py:93-110]().
3. Invokes `train_tokenizer()` from `finetune_tokenizer.py` [finetune_csv/train_sequential.py:132-138]().
4. Saves the best checkpoint to `{base_save_path}/{exp_name}/tokenizer/best_model/` [finetune_csv/README.md:97]().

### Stage 2: Predictor Training

After tokenizer training completes, the pipeline proceeds to `train_basemodel_phase()` [finetune_csv/train_sequential.py:148-181]():

1. Loads the fine-tuned tokenizer from `config.finetuned_tokenizer_path` [finetune_csv/train_sequential.py:154-155]().
2. Invokes `train_model()` from `finetune_base_model.py` [finetune_csv/train_sequential.py:168-173]().
3. Saves the best checkpoint to `{base_save_path}/{exp_name}/basemodel/best_model/` [finetune_csv/README.md:98]().

**Sources:** [finetune_csv/train_sequential.py:66-181](), [finetune_csv/README.md:96-99]()

---

## Output Structure

The sequential training pipeline generates the following directory structure:

```mermaid
graph TB
    Root["base_save_path<br/>(from config)"]
    
    Exp["exp_name/<br/>(experiment name)"]
    
    TokDir["tokenizer/"]
    TokBest["best_model/<br/>(KronosTokenizer checkpoint)"]
    
    PredDir["basemodel/"]
    PredBest["best_model/<br/>(Kronos checkpoint)"]
    
    Logs["logs/<br/>(training logs)"]
    
    Root --> Exp
    Root --> Logs
    
    Exp --> TokDir
    Exp --> PredDir
    
    TokDir --> TokBest
    PredDir --> PredBest
```

### Checkpoint Paths

| Component | Path | Contents |
|-----------|------|----------|
| **Tokenizer** | `{base_save_path}/{exp_name}/tokenizer/best_model/` | `config.json`, weights, and tokenizer artifacts [finetune_csv/README.md:97]() |
| **Predictor** | `{base_save_path}/{exp_name}/basemodel/best_model/` | `config.json`, `pytorch_model.bin` [finetune_csv/README.md:98]() |
| **Training Logs** | `{base_save_path}/logs/` | `tokenizer_training.log` and `predictor_training.log` [finetune_csv/README.md:102]() |

**Sources:** [finetune_csv/README.md:94-103]()

---

## Distributed Training Support

The sequential training pipeline supports distributed data parallel (DDP) training using PyTorch's `torchrun` launcher. The `SequentialTrainer` handles process group initialization via `_setup_distributed()` [finetune_csv/train_sequential.py:40-50]().

```bash
# Multi-GPU training with NCCL backend
DIST_BACKEND=nccl \
torchrun --standalone --nproc_per_node=8 train_sequential.py \
    --config configs/config_ali09988_candle-5min.yaml
```

### DDP Environment Variables

| Variable | Description |
|-----------|-------------|
| `DIST_BACKEND` | Communication backend: `nccl` (NVIDIA) or `gloo` (CPU) [finetune_csv/train_sequential.py:42]() |
| `RANK` / `WORLD_SIZE` | Automatic rank and size detection for process coordination [finetune_csv/train_sequential.py:22-23]() |

**Sources:** [finetune_csv/README.md:83-90](), [finetune_csv/train_sequential.py:40-50]()

---

## Code Entity Mapping

The following diagram maps the sequential training workflow to specific code entities:

```mermaid
graph LR
    subgraph "Execution Logic"
        Script["train_sequential.py"]
        ST["SequentialTrainer"]
    end
    
    subgraph "External Modules"
        FT["finetune_tokenizer.py<br/>train_tokenizer()"]
        FB["finetune_base_model.py<br/>train_model()"]
    end
    
    subgraph "Data & Models"
        KT["KronosTokenizer"]
        KM["Kronos (Predictor)"]
        CFG["CustomFinetuneConfig"]
    end
    
    Script --> ST
    ST --> CFG
    ST --> FT
    ST --> FB
    
    FT --> KT
    FB --> KM
    FB -.->|"uses"| KT
```

**Sources:** [finetune_csv/train_sequential.py:11-21](), [finetune_csv/train_sequential.py:132-173]()

---

# Page: Training Tokenizer

# Training Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/train_tokenizer.py](finetune/train_tokenizer.py)
- [finetune_csv/finetune_tokenizer.py](finetune_csv/finetune_tokenizer.py)

</details>



This page documents the tokenizer fine-tuning process, including loss functions, optimization strategy, and training mechanics. Tokenizer training is the first stage of the two-stage fine-tuning pipeline and adapts the `KronosTokenizer` to efficiently quantize domain-specific K-line data.

For information about the overall fine-tuning workflow, see [CSV Fine-tuning Overview](#4.1). For predictor training (the second stage), see [Training Predictor](#4.6). For the automated sequential training pipeline, see [Sequential Training Pipeline](#4.4).

---

## Purpose of Tokenizer Training

The `KronosTokenizer` uses a hybrid Binary Spherical Quantization (BSQ) approach to convert continuous OHLCV data into discrete hierarchical tokens (s1 and s2 tokens). Fine-tuning the tokenizer serves two critical purposes:

1. **Domain Adaptation**: Pre-trained tokenizers are optimized for general financial markets across 45+ exchanges. Fine-tuning adapts the quantization codebooks and reconstruction weights to the specific statistical properties of your target dataset (e.g., specific asset classes, time intervals, or market regimes).
2. **Reconstruction Quality**: Training minimizes reconstruction error between the original OHLCV data and the data reconstructed from quantized tokens, ensuring that critical price movement patterns are preserved through the quantization process.

The fine-tuned tokenizer is then used as input to predictor training, where it remains frozen while the transformer model learns to predict future token sequences.

**Sources:** [finetune_csv/finetune_tokenizer.py:19-21](), [finetune/train_tokenizer.py:21-22]()

---

## Training Architecture

The following diagram shows the complete tokenizer training pipeline, mapping high-level concepts to specific code entities:

### Tokenizer Training Pipeline
```mermaid
graph TB
    subgraph "Data Loading"
        CSV["CSV Data<br/>(timestamps, OHLCV)"]
        CustomKlineDataset["CustomKlineDataset<br/>finetune_base_model.py"]
        DataLoader["torch.utils.data.DataLoader<br/>batch_size from config"]
    end
    
    subgraph "Model"
        PretrainedTok["Pretrained KronosTokenizer<br/>from_pretrained()"]
        KronosTokenizer["KronosTokenizer<br/>encoder-decoder architecture"]
        BSQ["Binary Spherical Quantizer<br/>s1_bits, s2_bits"]
    end
    
    subgraph "Forward Pass - train_tokenizer:201"
        Forward["model(batch_x)"]
        Outputs["Returns:<br/>zs=(z_pre, z)<br/>bsq_loss<br/>indices<br/>embeddings"]
    end
    
    subgraph "Loss Computation - lines 204-207"
        ReconPre["recon_loss_pre<br/>F.mse_loss(z_pre, batch_x)"]
        ReconAll["recon_loss_all<br/>F.mse_loss(z, batch_x)"]
        BsqLoss["bsq_loss<br/>(entropy + commitment)"]
        TotalLoss["total_loss<br/>(recon + bsq) / 2"]
    end
    
    subgraph "Optimization - lines 159-172"
        AdamW["torch.optim.AdamW<br/>lr=tokenizer_learning_rate<br/>weight_decay"]
        OneCycleLR["OneCycleLR Scheduler<br/>pct_start=0.03<br/>div_factor=10"]
        GradClip["clip_grad_norm_<br/>max_norm=2.0"]
    end
    
    subgraph "Output"
        BestModel["best_model/<br/>saved by save_pretrained()"]
        Logs["logs/<br/>tokenizer_training_rank_X.log"]
    end
    
    CSV --> CustomKlineDataset
    CustomKlineDataset --> DataLoader
    
    PretrainedTok --> KronosTokenizer
    KronosTokenizer --> BSQ
    
    DataLoader --> Forward
    KronosTokenizer --> Forward
    
    Forward --> Outputs
    Outputs --> ReconPre
    Outputs --> ReconAll
    Outputs --> BsqLoss
    
    ReconPre --> TotalLoss
    ReconAll --> TotalLoss
    BsqLoss --> TotalLoss
    
    TotalLoss --> GradClip
    GradClip --> AdamW
    AdamW --> OneCycleLR
    
    OneCycleLR --> KronosTokenizer
    
    KronosTokenizer -.->|"best val loss"| BestModel
    KronosTokenizer -.->|"training metrics"| Logs
```

**Sources:** [finetune_csv/finetune_tokenizer.py:93-148](), [finetune_csv/finetune_tokenizer.py:151-278](), [finetune/train_tokenizer.py:74-171]()

---

## Loss Components

The tokenizer training objective combines three loss terms to balance reconstruction accuracy and quantization efficiency.

### Reconstruction Losses

The model performs two-stage reconstruction to ensure both the latent representation and the final quantized output remain faithful to the input.

### Reconstruction Flow
```mermaid
graph LR
    Input["Input OHLCV<br/>batch_x<br/>[B, L, 6]"]
    Encoder["Encoder"]
    Quantizer["BSQ Quantizer"]
    Decoder["Decoder"]
    
    ZPre["z_pre<br/>(pre-quantization)<br/>[B, L, 6]"]
    Z["z<br/>(post-quantization)<br/>[B, L, 6]"]
    
    Loss1["recon_loss_pre<br/>MSE(z_pre, batch_x)"]
    Loss2["recon_loss_all<br/>MSE(z, batch_x)"]
    Combined["recon_loss =<br/>recon_loss_pre +<br/>recon_loss_all"]
    
    Input --> Encoder
    Encoder --> ZPre
    Encoder --> Quantizer
    Quantizer --> Decoder
    Decoder --> Z
    
    ZPre --> Loss1
    Z --> Loss2
    Loss1 --> Combined
    Loss2 --> Combined
```

| Loss Term | Formula | Purpose | Code Location |
|-----------|---------|---------|---------------|
| `recon_loss_pre` | `F.mse_loss(z_pre, batch_x)` | Measures encoder's ability to extract features before quantization | [finetune_csv/finetune_tokenizer.py:204]() |
| `recon_loss_all` | `F.mse_loss(z, batch_x)` | Measures end-to-end reconstruction quality after quantization | [finetune_csv/finetune_tokenizer.py:205]() |
| `recon_loss` | `recon_loss_pre + recon_loss_all` | Combined reconstruction objective | [finetune_csv/finetune_tokenizer.py:206]() |

**Sources:** [finetune_csv/finetune_tokenizer.py:201-207](), [finetune/train_tokenizer.py:141-143]()

### BSQ Loss

The `bsq_loss` is returned by the tokenizer's forward pass and combines:
1. **Entropy Loss**: Encourages uniform utilization of codebook entries to prevent codebook collapse.
2. **Commitment Loss**: Encourages encoder outputs to stay close to codebook embeddings.

The BSQ loss is computed internally by the `KronosTokenizer` and controlled by hyperparameters in the model configuration.

**Sources:** [finetune_csv/finetune_tokenizer.py:201](), [finetune/train_tokenizer.py:137]()

### Combined Loss

The final loss function is:
`total_loss = (recon_loss + bsq_loss) / 2`

This equal weighting ensures the tokenizer balances reconstruction accuracy with effective quantization. The division by 2 normalizes the loss scale since `recon_loss` is already a sum of two MSE terms.

**Sources:** [finetune_csv/finetune_tokenizer.py:207](), [finetune/train_tokenizer.py:144]()

---

## Training Configuration

### Key Hyperparameters

The following table lists the primary hyperparameters for tokenizer training, configured via the YAML config file:

| Parameter | Config Field | Typical Value | Purpose |
|-----------|--------------|---------------|---------|
| Learning Rate | `tokenizer_learning_rate` | `0.0002` | Controls optimization step size |
| Epochs | `tokenizer_epochs` / `epochs` | `30` | Number of training passes over dataset |
| Batch Size | `batch_size` | `4` | Samples per gradient update per GPU |
| Weight Decay | `adam_weight_decay` | `0.01` | L2 regularization strength |
| Gradient Accumulation | `accumulation_steps` | `1` | Steps to accumulate before update |
| Lookback Window | `lookback_window` | `512` | Historical sequence length |

**Sources:** [finetune_csv/finetune_tokenizer.py:159-172](), [finetune/train_tokenizer.py:98-111]()

### Learning Rate Schedule

The training uses `OneCycleLR` scheduler with the following configuration:

```python
scheduler = torch.optim.lr_scheduler.OneCycleLR(
    optimizer,
    max_lr=config.tokenizer_learning_rate,
    steps_per_epoch=len(train_loader),
    epochs=config.tokenizer_epochs,
    pct_start=0.03,        # 3% of training for warmup
    div_factor=10          # Initial LR = max_lr / 10
)
```

**Sources:** [finetune_csv/finetune_tokenizer.py:165-172](), [finetune/train_tokenizer.py:104-111]()

### Gradient Clipping

Gradients are clipped to prevent training instability:
`torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=2.0)`

**Sources:** [finetune_csv/finetune_tokenizer.py:213](), [finetune/train_tokenizer.py:151]()

---

## Training Process

### Initialization

The training script follows this initialization sequence:

1. **Config Loading**: Loads YAML configuration using `CustomFinetuneConfig`.
2. **Seed Setting**: Calls `set_seed` for reproducibility across Python, NumPy, and PyTorch.
3. **Model Loading**: Loads pre-trained weights via `KronosTokenizer.from_pretrained()`.
4. **Data Prep**: Creates `CustomKlineDataset` and `DataLoader` with optional `DistributedSampler`.
5. **DDP Setup**: Wraps model in `DistributedDataParallel` if multi-GPU is detected.

**Sources:** [finetune_csv/finetune_tokenizer.py:24-33](), [finetune_csv/finetune_tokenizer.py:93-148](), [finetune_csv/finetune_tokenizer.py:304-350]()

### Gradient Accumulation

The training loop supports gradient accumulation to simulate larger batch sizes:

```python
for j in range(accumulation_steps):
    # Slice global batch into micro-batches
    start_idx = j * (ori_batch_x.shape[0] // accumulation_steps)
    end_idx = (j + 1) * (ori_batch_x.shape[0] // accumulation_steps)
    batch_x = ori_batch_x[start_idx:end_idx]
    
    # Forward pass and loss computation
    loss_scaled = loss / accumulation_steps
    loss_scaled.backward()

# Step after accumulation
optimizer.step()
```

**Sources:** [finetune_csv/finetune_tokenizer.py:196-216](), [finetune/train_tokenizer.py:131-155]()

---

## Running Tokenizer Training

### Standalone Training (CSV)

To train the tokenizer on custom CSV data:
`python finetune_tokenizer.py --config configs/custom_config.yaml`

**Sources:** [finetune_csv/finetune_tokenizer.py:281-285]()

### Distributed Training

For multi-GPU training using PyTorch DDP:

```bash
torchrun --standalone --nproc_per_node=8 \
    finetune_tokenizer.py --config configs/custom_config.yaml
```

The script uses `DistributedSampler` to partition data and `all_reduce` to synchronize validation metrics.

**Sources:** [finetune_csv/finetune_tokenizer.py:122-123](), [finetune_csv/finetune_tokenizer.py:250-255](), [finetune/train_tokenizer.py:49-50]()

---

## Training Outputs

### Model Checkpoints

The best model (based on validation loss) is saved using the `save_pretrained()` method. This ensures compatibility with Hugging Face's `from_pretrained()` for subsequent predictor training.

**Sources:** [finetune_csv/finetune_tokenizer.py:270-276](), [finetune/train_tokenizer.py:220-226]()

### Training Logs

Logs are handled via `logging.RotatingFileHandler` and, optionally, `comet_ml` for experiment tracking.
- **File Logs**: `tokenizer_training_rank_X.log` contains detailed step-by-step loss metrics.
- **Comet ML**: If configured, metrics like `train_tokenizer_loss_batch` and `tokenizer_learning_rate` are logged in real-time.

**Sources:** [finetune_csv/finetune_tokenizer.py:58-65](), [finetune/train_tokenizer.py:163-170]()

---

# Page: Training Predictor

# Training Predictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/train_predictor.py](finetune/train_predictor.py)
- [finetune/utils/training_utils.py](finetune/utils/training_utils.py)
- [finetune_csv/finetune_base_model.py](finetune_csv/finetune_base_model.py)

</details>



## Purpose and Scope

This document explains the process of fine-tuning the Kronos predictor model (also referred to as "basemodel" in the codebase) on custom datasets. The predictor is the core autoregressive transformer that generates future token sequences based on historical context. This training step **requires a pre-trained or fine-tuned tokenizer** to function, as it operates on discrete token representations rather than raw continuous values.

For information about training the tokenizer component, see [Training Tokenizer](#4.5). For the complete sequential training workflow, see [Sequential Training Pipeline](#4.4).

---

## Predictor Architecture Overview

The predictor is implemented as the `Kronos` model class [model/kronos.py:18](), which is a transformer-based architecture that performs autoregressive generation on hierarchical token sequences. The model predicts future states by conditioning on historical tokens encoded by the `KronosTokenizer` [model/kronos.py:18]().

```mermaid
graph TB
    subgraph "Predictor Training Context"
        TokenizerPretrained["Pre-trained/Fine-tuned<br/>KronosTokenizer"]
        HistoricalData["Historical OHLCV Data<br/>(lookback_window)"]
        FutureData["Future OHLCV Data<br/>(predict_window)"]
    end
    
    subgraph "Training Loop [train_predictor.py]"
        Encode["tokenizer.encode()<br/>Continuous → Discrete Tokens"]
        ModelForward["model.forward()<br/>Autoregressive Prediction<br/>s1_bits + s2_bits"]
        Loss["model.module.head.compute_loss()<br/>Cross-Entropy Loss"]
        Backward["Backpropagation<br/>Update Kronos Parameters"]
    end
    
    subgraph "Model Components [model/kronos.py]"
        HierEmbed["HierarchicalEmbedding<br/>s1 + s2 token fusion"]
        TempEmbed["TemporalEmbedding<br/>Time features"]
        TransLayers["Transformer Layers<br/>RoPE + SwiGLU"]
        DualHead["DualHead<br/>Separate s1/s2 logits"]
    end
    
    TokenizerPretrained -->|"frozen weights"| Encode
    HistoricalData --> Encode
    FutureData --> Encode
    
    Encode -->|"token sequences"| ModelForward
    ModelForward --> Loss
    Loss --> Backward
    Backward -->|"gradients"| ModelForward
    
    ModelForward --> HierEmbed
    ModelForward --> TempEmbed
    ModelForward --> TransLayers
    ModelForward --> DualHead
```

**Sources:** [finetune/train_predictor.py:101-109](), [finetune_csv/finetune_base_model.py:21](), [model/kronos.py:18]()

---

## Training Script and Workflow

The predictor is trained using the `finetune_base_model.py` script for CSV data or `train_predictor.py` for Qlib-based pipelines. These scripts implement the complete training loop including data loading, validation, and checkpointing.

### Basic Training Command

```bash
# Train predictor using configuration file
python finetune_base_model.py --config configs/config_ali09988_candle-5min.yaml
```

### Training Workflow

The training loop iterates through epochs, using a `DataLoader` with a `DistributedSampler` [finetune/train_predictor.py:46-56]() to feed data to the model.

```mermaid
graph TB
    ConfigFile["Configuration YAML<br/>CustomFinetuneConfig"]
    LoadConfig["Load Configuration<br/>config_loader.py"]
    
    LoadTokenizer["Load Fine-tuned Tokenizer<br/>KronosTokenizer.from_pretrained"]
    LoadPretrainedModel["Load Pre-trained Kronos Model<br/>Kronos.from_pretrained"]
    
    PrepareData["Prepare Training Data<br/>CustomKlineDataset"]
    
    CreateDataset["Create Dataset<br/>lookback_window + predict_window"]
    CreateDataLoader["Create DataLoader<br/>batch_size, DistributedSampler"]
    
    InitOptimizer["Initialize Optimizer<br/>AdamW [train_predictor.py:71]"]
    InitScheduler["Initialize Scheduler<br/>OneCycleLR [train_predictor.py:77]"]
    
    TrainingLoop["Training Loop<br/>for epoch in epochs:"]
    ForwardPass["Forward Pass<br/>model(token_in_0, token_in_1, stamps)"]
    ComputeLoss["Compute Loss<br/>compute_loss(logits, targets)"]
    BackwardPass["Backward Pass<br/>loss.backward()"]
    OptimStep["Optimizer Step<br/>optimizer.step()"]
    
    ValidationLoop["Validation Loop<br/>dist.all_reduce(val_loss)"]
    SaveCheckpoint{"Best Model?<br/>val_loss < best_val_loss"}
    SaveModel["Save Model<br/>model.module.save_pretrained()"]
    
    ConfigFile --> LoadConfig
    LoadConfig --> LoadTokenizer
    LoadConfig --> LoadPretrainedModel
    LoadConfig --> PrepareData
    
    PrepareData --> CreateDataset
    CreateDataset --> CreateDataLoader
    
    LoadPretrainedModel --> InitOptimizer
    InitOptimizer --> InitScheduler
    
    CreateDataLoader --> TrainingLoop
    LoadTokenizer --> TrainingLoop
    TrainingLoop --> ForwardPass
    ForwardPass --> ComputeLoss
    ComputeLoss --> BackwardPass
    BackwardPass --> OptimStep
    OptimStep --> ValidationLoop
    
    ValidationLoop --> SaveCheckpoint
    SaveCheckpoint -->|"Yes"| SaveModel
    SaveCheckpoint -->|"No"| TrainingLoop
    SaveModel --> TrainingLoop
```

**Sources:** [finetune/train_predictor.py:60-160](), [finetune_csv/finetune_base_model.py:181-200]()

---

## Key Configuration Parameters

The predictor training process is controlled by parameters in the YAML configuration file, managed by classes like `CustomFinetuneConfig` [finetune_csv/finetune_base_model.py:22]().

### Model Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pretrained_model` | Path or Hugging Face model ID for base Kronos model | Required |
| `pretrained_tokenizer` | Path to fine-tuned tokenizer | Auto-resolved |
| `lookback_window` | Number of historical points to use | 512 [finetune_csv/finetune_base_model.py:31]() |
| `predict_window` | Number of future points to predict | 48 [finetune_csv/finetune_base_model.py:32]() |

### Training Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `predictor_learning_rate` | AdamW learning rate for predictor | 1e-4 [finetune/train_predictor.py:73]() |
| `batch_size` | Training batch size per GPU | 32 [finetune/train_predictor.py:50]() |
| `epochs` | Total training epochs | 50-200 [finetune/train_predictor.py:87]() |
| `adam_weight_decay` | L2 regularization weight | 0.01 [finetune/train_predictor.py:75]() |
| `max_norm` | Gradient clipping threshold | 3.0 [finetune/train_predictor.py:114]() |

---

## Dependency on Tokenizer

The predictor training **critically depends** on having a trained tokenizer available. During training, raw data is encoded on-the-fly using `tokenizer.encode(batch_x, half=True)` [finetune/train_predictor.py:101]().

### Tokenizer Usage Pattern

```mermaid
sequenceDiagram
    participant Config
    participant Script as train_predictor.py
    participant Tokenizer as KronosTokenizer
    participant Model as Kronos Model (DDP)
    participant Data as QlibDataset
    
    Config->>Script: Load configuration
    Script->>Tokenizer: Load weights
    Note over Tokenizer: Used with torch.no_grad()
    
    Script->>Model: Load pretrained weights
    Script->>Data: Fetch batch (batch_x, stamps)
    
    loop Training Batch
        Data->>Script: raw_ohlcv_tensor
        Script->>Tokenizer: encode(raw_ohlcv_tensor)
        Tokenizer-->>Script: (token_seq_0, token_seq_1)
        Script->>Model: forward(token_in_0, token_in_1, stamps)
        Model-->>Script: (logits_0, logits_1)
        Script->>Model: head.compute_loss(logits, targets)
        Note over Script: Update Model parameters
    end
```

**Sources:** [finetune/train_predictor.py:95-115]()

---

## Distributed Training Support

The predictor training supports multi-GPU distributed training using PyTorch DDP. The `setup_ddp()` utility initializes the process group using the `nccl` backend [finetune/utils/training_utils.py:23]().

### DDP Implementation Details

1.  **Process Initialization**: Uses `dist.init_process_group(backend="nccl")` [finetune/utils/training_utils.py:23]().
2.  **Data Sharding**: Employs `DistributedSampler` to ensure each rank sees a unique subset of data [finetune/train_predictor.py:46-47]().
3.  **Model Wrapping**: The model is wrapped in `DistributedDataParallel` [finetune/train_predictor.py:10]().
4.  **Metric Reduction**: Validation losses are aggregated across ranks using `dist.all_reduce(tensor, op=dist.ReduceOp.SUM)` [finetune/train_predictor.py:156-157]().

**Sources:** [finetune/train_predictor.py:6-10](), [finetune/utils/training_utils.py:9-32]()

---

## Validation and Checkpointing Strategy

The training process implements automatic validation and model checkpointing based on validation loss.

### Validation Loop

During the validation phase, the model is set to `model.eval()` [finetune/train_predictor.py:135](). The validation loss is averaged across all processes in the distributed environment [finetune/train_predictor.py:159]().

### Checkpointing Behavior

- **Best model**: The master process (Rank 0) tracks the `best_val_loss` [finetune/train_predictor.py:83]().
- **Logging**: Metrics such as `train_predictor_loss_batch`, `train_S1_loss_each_batch`, and `train_S2_loss_each_batch` are logged via `comet_ml` or local logs [finetune/train_predictor.py:127-129]().
- **Timing**: Training and epoch durations are formatted using `format_time` [finetune/utils/training_utils.py:105-115]().

**Sources:** [finetune/train_predictor.py:118-132](), [finetune/train_predictor.py:162-167]()

---

# Page: Distributed Training with DDP

# Distributed Training with DDP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)

</details>



This page covers multi-GPU distributed training for Kronos fine-tuning using PyTorch's Distributed Data Parallel (DDP). Distributed training enables faster model convergence by parallelizing training across multiple GPUs on a single machine or across multiple nodes.

**Scope**: This page focuses on the distributed training infrastructure for fine-tuning workflows. For sequential training setup and configuration, see [Sequential Training Pipeline](#4.4). For individual component training details, see [Training Tokenizer](#4.5) and [Training Predictor](#4.6).

## Overview

Kronos fine-tuning supports PyTorch DDP for both tokenizer and predictor training. The implementation provides:

- **Data parallelism**: Automatic batch distribution across GPUs using `DistributedSampler`.
- **Gradient synchronization**: Automatic gradient averaging via `DistributedDataParallel`.
- **Validation aggregation**: Cross-GPU metric reduction using `all_reduce`.
- **Single-node training**: Optimized for multi-GPU training on a single machine using `torchrun`.

The DDP implementation is transparent to users—the same training scripts work for both single-GPU and multi-GPU scenarios.

**Sources**: [finetune_csv/README.md:82-90](), [finetune_csv/README_CN.md:80-88]()

## Launching Distributed Training

### Basic Command

Distributed training is launched using `torchrun`, which handles process spawning and environment setup:

```bash
DIST_BACKEND=nccl \
torchrun --standalone --nproc_per_node=8 train_sequential.py \
  --config configs/config_ali09988_candle-5min.yaml
```

### Command Parameters

| Parameter | Description |
|-----------|-------------|
| `DIST_BACKEND` | Communication backend: `nccl` (NVIDIA GPUs) or `gloo` (CPU/mixed environments) |
| `--standalone` | Single-node mode (no master node coordination) |
| `--nproc_per_node` | Number of processes (typically equals GPU count) |
| `train_sequential.py` | Training script (also works with `finetune_tokenizer.py` or `finetune_base_model.py`) |

### Backend Selection

The `DIST_BACKEND` environment variable determines the communication protocol used by `torch.distributed`.

```bash
# NVIDIA GPUs (recommended for best performance)
DIST_BACKEND=nccl torchrun --standalone --nproc_per_node=8 ...

# CPU or mixed GPU types
DIST_BACKEND=gloo torchrun --standalone --nproc_per_node=4 ...
```

**Sources**: [finetune_csv/README.md:86-90](), [finetune_csv/README_CN.md:84-88]()

## DDP Architecture

The following diagram shows how the distributed training components interact between the process manager and the underlying model entities.

**DDP Process and Entity Mapping**
```mermaid
graph TB
    subgraph "Process_Manager"
        torchrun["torchrun --standalone"]
    end
    
    subgraph "GPU_0_Rank_0"
        Process0["Python Process"]
        Model0["DistributedDataParallel(Kronos)"]
        Sampler0["DistributedSampler"]
        Dataset0["KronosDataset Shard 0"]
        
        Process0 --> Model0
        Process0 --> Sampler0
        Sampler0 --> Dataset0
    end
    
    subgraph "GPU_1_Rank_1"
        Process1["Python Process"]
        Model1["DistributedDataParallel(Kronos)"]
        Sampler1["DistributedSampler"]
        Dataset1["KronosDataset Shard 1"]
        
        Process1 --> Model1
        Process1 --> Sampler1
        Sampler1 --> Dataset1
    end
    
    subgraph "Comm_Backend"
        NCCL["NCCL / GLOO"]
        GradSync["Gradient AllReduce"]
    end
    
    torchrun --> Process0
    torchrun --> Process1
    
    Model0 <--> NCCL
    Model1 <--> NCCL
    NCCL --> GradSync
    
    Process0 --> Save["save_pretrained (Rank 0 Only)"]
```

**Sources**: [finetune_csv/README.md:82-90](), [finetune_csv/README_CN.md:80-88]()

## Code Implementation

### DDP Detection and Initialization

The training code (e.g., in `finetune_tokenizer.py` or `finetune_base_model.py`) detects whether DDP is active and retrieves process information using `torch.distributed`.

Key functions:
- `dist.is_initialized()`: Returns `True` if `torchrun` successfully initialized the process group.
- `dist.get_rank()`: Returns the unique identifier for the current process (0 to N-1).
- `dist.get_world_size()`: Returns the total number of processes involved in the training.

### Data Distribution

Data is distributed across GPUs using `DistributedSampler` to ensure each process sees a unique subset of the data per epoch.

```python
# Conceptual implementation in training scripts
if use_ddp:
    train_sampler = DistributedSampler(
        train_dataset, 
        num_replicas=dist.get_world_size(), 
        rank=dist.get_rank(), 
        shuffle=True
    )
```

The `DistributedSampler` ensures:
- Each GPU receives non-overlapping data shards.
- Training data is shuffled across epochs (via `set_epoch()`).
- Validation data maintains consistent ordering for metric calculation.

**Sources**: [finetune_csv/README.md:82-90](), [finetune_csv/README_CN.md:80-88]()

### Model Wrapping

The model (either `KronosTokenizer` or the base `Kronos` model) is wrapped in `DistributedDataParallel` after being moved to the specific GPU assigned to that process.

```python
# Wrapped model logic
if use_ddp:
    local_rank = int(os.environ.get("LOCAL_RANK", "0"))
    model = DDP(
        model, 
        device_ids=[local_rank], 
        output_device=local_rank, 
        find_unused_parameters=False
    )
```

When performing operations like saving checkpoints, the code must access the underlying module:
- `model.module.save_pretrained()`: Used when `model` is a `DistributedDataParallel` instance.

**Sources**: [finetune_csv/README.md:92-104](), [finetune_csv/README_CN.md:90-102]()

## Synchronization Patterns

### Gradient Synchronization

The following diagram illustrates the interaction between the `DistributedDataParallel` wrapper and the backend during the backward pass.

**Gradient Synchronization Flow**
```mermaid
sequenceDiagram
    participant P0 as "Process Rank 0"
    participant P1 as "Process Rank 1"
    participant BE as "NCCL Backend"
    
    Note over P0, P1: Forward Pass (Independent)
    P0->>P0: loss.backward()
    P1->>P1: loss.backward()
    
    Note over P0, P1: Hook: Gradient Ready
    P0->>BE: Push Local Gradients
    P1->>BE: Push Local Gradients
    
    Note over BE: AllReduce (Average)
    
    BE->>P0: Averaged Gradients
    BE->>P1: Averaged Gradients
    
    P0->>P0: optimizer.step()
    P1->>P1: optimizer.step()
```

Gradient synchronization is **automatic**. The DDP wrapper hooks into the backward pass and performs `all_reduce` operations on gradients, ensuring all processes have identical averaged gradients before the optimizer updates the weights.

### Validation Metric Aggregation

Unlike gradients, validation metrics (like total loss or MSE) must be **manually aggregated** across ranks to calculate a global average.

1. Each rank computes its local sum of losses and local sample count.
2. `dist.all_reduce(tensor, op=dist.ReduceOp.SUM)` is called to aggregate these values.
3. The global average is computed as `global_loss_sum / global_sample_count`.

**Sources**: [finetune_csv/README.md:100-104](), [finetune_csv/README_CN.md:98-102]()

## Rank-Specific Operations

To avoid file corruption and redundant output, certain operations are restricted based on the process rank.

| Operation | Rank Restriction | Reason |
|-----------|------------------|--------|
| **Model Saving** | Rank 0 only | Prevents multiple processes from writing to the same file simultaneously. |
| **Console Printing** | Rank 0 only | Prevents the terminal from being flooded with duplicate progress bars. |
| **Logging** | All Ranks | Each rank typically logs to a unique file (e.g., `rank_0.log`, `rank_1.log`) for debugging. |

Checkpoints are saved to the following paths by the master process:
- **Tokenizer**: `{base_save_path}/{exp_name}/tokenizer/best_model/`
- **Predictor**: `{base_save_path}/{exp_name}/basemodel/best_model/`

**Sources**: [finetune_csv/README.md:94-104](), [finetune_csv/README_CN.md:92-102]()

## Performance Optimization

### Communication vs. Computation

To maximize performance when using DDP:
1. **NCCL Backend**: Always use `nccl` for NVIDIA GPUs as it utilizes high-speed interconnects (NVLink).
2. **Batch Size**: Increase the `batch_size` in the YAML config to ensure GPUs are fully utilized and communication overhead is minimized relative to computation time.
3. **Non-blocking Transfers**: Ensure data transfers to GPU use `non_blocking=True` where possible.

### Configuration for DDP

The `data` section of the config file influences DDP performance through the window sizes:
- `lookback_window`: Affects the sequence length and memory consumption per GPU.
- `max_context`: Determines the maximum positional encoding range.

**Sources**: [finetune_csv/README.md:37-43](), [finetune_csv/README_CN.md:35-41]()

---

# Page: Qlib Integration

# Qlib Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/dataset.py](finetune/dataset.py)
- [finetune/qlib_data_preprocess.py](finetune/qlib_data_preprocess.py)

</details>



## Purpose and Scope

This page documents the integration between Kronos and the [Qlib](https://github.com/microsoft/qlib) quantitative investment platform. Qlib provides a standardized interface for loading financial market data, particularly for Chinese A-share markets. This integration enables fine-tuning Kronos models on A-share market data through a preprocessing pipeline that converts Qlib's data format into the structure expected by Kronos training scripts.

For the overall fine-tuning workflow, see [Fine-tuning Guide](#4). For the training scripts that consume this data, see [Training Tokenizer](#4.5) and [Training Predictor](#4.6). For evaluation of fine-tuned models, see [Backtesting with Qlib](#4.9).

## Qlib Overview

Qlib is Microsoft's AI-oriented quantitative investment platform that provides:
- Standardized data loading interfaces for multiple markets.
- Built-in support for Chinese A-share market data.
- Calendar-aware time series operations.
- Market factor calculations.

The Kronos integration specifically uses Qlib's `QlibDataLoader` [finetune/qlib_data_preprocess.py:8]() to access historical OHLCV data and the Qlib calendar system to ensure proper alignment of training/validation/test splits with actual trading days.

**Sources:** [finetune/qlib_data_preprocess.py:1-130]()

## Integration Architecture

The following diagram shows how Qlib components integrate with the Kronos fine-tuning pipeline:

### Data Flow from Qlib to Training
```mermaid
graph TB
    subgraph "Qlib Data Source"
        QlibProvider["qlib.init()<br/>provider_uri<br/>REG_CN region"]
        QlibDataLoader["QlibDataLoader<br/>Loads OHLCV fields"]
        QlibCalendar["D.calendar()<br/>Trading day calendar"]
    end
    
    subgraph "finetune/qlib_data_preprocess.py"
        QlibPreprocessor["QlibDataPreprocessor<br/>Main orchestration class"]
        InitQlib["initialize_qlib()<br/>Sets up Qlib environment"]
        LoadData["load_qlib_data()<br/>Fetches and processes raw data"]
        PrepareDataset["prepare_dataset()<br/>Creates train/val/test splits"]
    end
    
    subgraph "finetune/config.py"
        Config["Config class<br/>qlib_data_path<br/>instrument<br/>time ranges<br/>lookback/predict windows"]
    end
    
    subgraph "Output Artifacts"
        TrainPkl["train_data.pkl<br/>Dict[symbol, DataFrame]"]
        ValPkl["val_data.pkl<br/>Dict[symbol, DataFrame]"]
        TestPkl["test_data.pkl<br/>Dict[symbol, DataFrame]"]
    end
    
    subgraph "finetune/dataset.py"
        QlibDatasetClass["QlibDataset<br/>PyTorch Dataset Wrapper"]
    end
    
    Config -->|"Configuration"| QlibPreprocessor
    QlibPreprocessor --> InitQlib
    InitQlib --> QlibProvider
    
    QlibPreprocessor --> LoadData
    LoadData --> QlibDataLoader
    LoadData --> QlibCalendar
    
    QlibPreprocessor --> PrepareDataset
    PrepareDataset --> TrainPkl
    PrepareDataset --> ValPkl
    PrepareDataset --> TestPkl
    
    TrainPkl --> QlibDatasetClass
    ValPkl --> QlibDatasetClass
```

**Sources:** [finetune/qlib_data_preprocess.py:1-130](), [finetune/dataset.py:9-123]()

## QlibDataPreprocessor Class

The `QlibDataPreprocessor` class in [finetune/qlib_data_preprocess.py:14-122]() is the central component that orchestrates data loading and preparation. It encapsulates three main operations:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `initialize_qlib()` | Sets up Qlib environment | Calls `qlib.init()` with provider path and region [finetune/qlib_data_preprocess.py:25-28]() |
| `load_qlib_data()` | Loads and processes raw data | Fetches OHLCV data, pivots structure, calculates derived features [finetune/qlib_data_preprocess.py:30-83]() |
| `prepare_dataset()` | Creates train/val/test splits | Applies time-based masks, saves pickle files [finetune/qlib_data_preprocess.py:85-121]() |

### Initialization

The constructor initializes configuration and defines data fields [finetune/qlib_data_preprocess.py:19-23]():

```python
def __init__(self):
    self.config = Config()
    self.data_fields = ['open', 'close', 'high', 'low', 'volume', 'vwap']
    self.data = {}
```

The `data_fields` list specifies the raw fields to load from Qlib. The `self.data` dictionary stores processed DataFrames indexed by symbol.

**Sources:** [finetune/qlib_data_preprocess.py:19-23]()

## Data Processing Pipeline

The following diagram details the data transformation flow within `load_qlib_data()`:

### Preprocessing Logic
```mermaid
graph TB
    subgraph "Input Configuration"
        ConfigParams["Config parameters<br/>instrument<br/>dataset_begin_time<br/>dataset_end_time<br/>lookback_window<br/>predict_window"]
    end
    
    subgraph "Time Range Calculation"
        GetCalendar["D.calendar()<br/>Get trading calendar"]
        CalcIndices["Calculate indices<br/>searchsorted()<br/>Adjust for lookback/predict"]
        AdjustBounds["Boundary adjustment<br/>max(start - lookback, 0)<br/>min(end + predict, len-1)"]
        FinalRange["real_start_time<br/>real_end_time"]
    end
    
    subgraph "Data Loading"
        PrepareFields["Prepare field names<br/>Add '$' prefix"]
        QlibLoad["QlibDataLoader.load()<br/>instrument, start, end"]
        RawData["Multi-level DataFrame<br/>datetime x instrument x field"]
        Reshape["stack().unstack(level=1)<br/>Reshape to symbol columns"]
    end
    
    subgraph "Per-Symbol Processing"
        IterSymbols["Iterate over symbols<br/>trange(len(symbol_list))"]
        ExtractSymbol["Extract symbol DataFrame<br/>Filter by symbol column"]
        PivotTable["pd.pivot()<br/>datetime index<br/>field columns"]
        RenameColumns["Remove '$' prefix<br/>Rename to clean names"]
        CalcDerived["Calculate derived fields<br/>vol = volume<br/>amt = avg_price * vol"]
        SelectFeatures["Select feature_list<br/>From Config"]
        DropNA["dropna()<br/>Remove incomplete rows"]
        ValidateLength["Check length >=<br/>lookback + predict + 1"]
        StoreSymbol["Store in self.data[symbol]"]
    end
    
    ConfigParams --> CalcIndices
    GetCalendar --> CalcIndices
    CalcIndices --> AdjustBounds
    AdjustBounds --> FinalRange
    
    ConfigParams --> PrepareFields
    PrepareFields --> QlibLoad
    FinalRange --> QlibLoad
    QlibLoad --> RawData
    RawData --> Reshape
    
    Reshape --> IterSymbols
    IterSymbols --> ExtractSymbol
    ExtractSymbol --> PivotTable
    PivotTable --> RenameColumns
    RenameColumns --> CalcDerived
    CalcDerived --> SelectFeatures
    SelectFeatures --> DropNA
    DropNA --> ValidateLength
    ValidateLength -->|"Valid"| StoreSymbol
```

**Sources:** [finetune/qlib_data_preprocess.py:30-83]()

### Time Range Adjustment

The preprocessing script adjusts the requested time range to account for lookback and prediction windows [finetune/qlib_data_preprocess.py:40-55]():

1. **Calendar Loading**: Retrieves Qlib's trading calendar with `D.calendar()` [finetune/qlib_data_preprocess.py:37]().
2. **Index Search**: Uses `searchsorted()` to find start/end indices based on `dataset_begin_time` and `dataset_end_time` [finetune/qlib_data_preprocess.py:40-41]().
3. **Lookback Adjustment**: Subtracts `lookback_window` from start to ensure historical context [finetune/qlib_data_preprocess.py:44]().
4. **Prediction Adjustment**: Adds `predict_window` to end for ground truth [finetune/qlib_data_preprocess.py:54]().

### Per-Symbol Feature Engineering

For each stock symbol, the preprocessor performs the following [finetune/qlib_data_preprocess.py:70-76]():
- **Pivoting**: Reshapes the DataFrame so features are columns and datetime is the index [finetune/qlib_data_preprocess.py:70]().
- **Derived Features**: Calculates `amt` (amount) as the average price of OHLC multiplied by volume [finetune/qlib_data_preprocess.py:75]().
- **Filtering**: Filters columns to match `config.feature_list` and drops rows with missing values [finetune/qlib_data_preprocess.py:76-79]().

## QlibDataset and Sliding Windows

The `QlibDataset` class in [finetune/dataset.py:9-123]() implements the training-time logic for consuming preprocessed Qlib data.

### Sample Indexing
During initialization, the dataset pre-computes all valid starting indices for every symbol [finetune/dataset.py:51-70](). A valid index must allow for a full window of size `lookback_window + predict_window + 1` [finetune/dataset.py:44]().

### Window Normalization
When `__getitem__` is called, the dataset extracts the window and applies normalization [finetune/dataset.py:107-117]():
- **Mean/Std Calculation**: Computed strictly on the `lookback_window` portion of the sequence to prevent look-ahead bias [finetune/dataset.py:109-113]().
- **Z-Score Normalization**: Applied to the entire window (including the prediction target) using the lookback statistics [finetune/dataset.py:116]().
- **Clipping**: Values are clipped based on `config.clip` to handle outliers [finetune/dataset.py:117]().

### Time Features
The dataset automatically extracts temporal features from the datetime index [finetune/dataset.py:60-64]():
- Minute, Hour, Weekday, Day, and Month.
- These are returned as `x_stamp_tensor` [finetune/dataset.py:121-123]().

**Sources:** [finetune/dataset.py:9-123]()

## Dataset Splitting and Storage

The `prepare_dataset()` method [finetune/qlib_data_preprocess.py:85-121]() creates temporal splits based on configuration ranges (`train_time_range`, `val_time_range`, `test_time_range`).

| Split | Configuration Key | Usage |
|-------|-------------------|-------|
| **Train** | `train_time_range` | Model parameter optimization |
| **Validation** | `val_time_range` | Hyperparameter tuning and early stopping |
| **Test** | `test_time_range` | Final performance evaluation and backtesting |

Data is saved as pickle files containing `Dict[symbol, DataFrame]` at the path specified by `config.dataset_path` [finetune/qlib_data_preprocess.py:113-119]().

**Sources:** [finetune/qlib_data_preprocess.py:98-119]()

## Usage Example

To run the Qlib data preprocessing:

```bash
# 1. Ensure Qlib is installed and data is downloaded
# 2. Run preprocessing
python finetune/qlib_data_preprocess.py
```

The script will initialize the environment [finetune/qlib_data_preprocess.py:127](), load and clean data [finetune/qlib_data_preprocess.py:128](), and save the split pickle files [finetune/qlib_data_preprocess.py:129]().

**Sources:** [finetune/qlib_data_preprocess.py:124-129]()

---

# Page: Backtesting with Qlib

# Backtesting with Qlib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/backtest_result_example.png](figures/backtest_result_example.png)
- [finetune/qlib_test.py](finetune/qlib_test.py)

</details>



This page documents the backtesting pipeline for evaluating fine-tuned Kronos models on Chinese A-share market data using Qlib's quantitative finance infrastructure. The backtesting system generates trading signals from model predictions, simulates portfolio execution with realistic market constraints, and computes comprehensive risk-adjusted performance metrics.

For Qlib data preprocessing and model fine-tuning, see **4.8 Qlib Integration**. For general prediction usage, see [3.3 KronosPredictor]().

## Overview

The Qlib backtesting pipeline evaluates fine-tuned models by simulating realistic trading strategies on historical test data. The workflow is implemented in `finetune/qlib_test.py` and consists of three main stages:

1.  **Inference**: Load fine-tuned models and generate predictions on test data.
2.  **Signal Generation**: Extract trading signals from predictions (price change forecasts).
3.  **Portfolio Backtesting**: Simulate strategy execution with Qlib's backtesting framework.

### System Architecture and Data Flow

The following diagram maps the logical backtesting pipeline to specific code entities within the `finetune/qlib_test.py` script and the broader Kronos architecture.

**Backtesting Data Flow**
```mermaid
graph TB
    subgraph "Input Data Space"
        PKL["test_data.pkl<br/>Preprocessed test dataset"] 
        CKPT["Fine-tuned Models<br/>tokenizer & predictor checkpoints"]
    end
    
    subgraph "Inference Engine (Code Entity Space)"
        PKL --> QTD["QlibTestDataset<br/>Sliding window dataset"]
        QTD --> DL["DataLoader<br/>Batched inference"]
        CKPT --> LOAD["load_models<br/>Load tokenizer and model"]
        LOAD --> INF["auto_regressive_inference<br/>Generate predictions"]
        DL --> INF
        INF --> SIG["Signal Generation<br/>last, mean, max, min"]
    end
    
    subgraph "Backtesting Framework (Qlib Integration)"
        SIG --> QB["QlibBacktest<br/>Portfolio simulation"]
        QB --> STRAT["TopkDropoutStrategy<br/>Topk portfolio construction"]
        STRAT --> EXEC["SimulatorExecutor<br/>Trade simulation with costs"]
        EXEC --> RA["risk_analysis<br/>Performance metrics"]
        RA --> VIZ["Visualization<br/>Cumulative returns plot"]
    end
    
    CFG["Config<br/>config.py"] --> QTD
    CFG --> INF
    CFG --> QB
```

The backtesting system uses Qlib's `TopkDropoutStrategy` [finetune/qlib_test.py:120-125]() for portfolio construction and `SimulatorExecutor` [finetune/qlib_test.py:140-140]() for realistic trade simulation including Chinese A-share market constraints.

**Sources:** [finetune/qlib_test.py:1-360]()

## Test Dataset and Model Loading

### QlibTestDataset Implementation

The `QlibTestDataset` class [finetune/qlib_test.py:32-39]() prepares preprocessed test data for inference by creating sliding windows and applying instance-level normalization consistent with the training process.

The dataset loads from preprocessed pickle files and iterates through all possible sliding windows sequentially, providing metadata crucial for mapping predictions back to the original time series:

| Component | Description | Implementation |
| :--- | :--- | :--- |
| **Data Loading** | Loads preprocessed data from pickle dictionaries | [finetune/qlib_test.py:41-42]() |
| **Window Generation** | Creates overlapping sequences for inference | [finetune/qlib_test.py:61-65]() |
| **Time Feature Engineering** | Generates time features (minute, hour, weekday, day, month) | [finetune/qlib_test.py:54-59]() |
| **Instance Normalization** | Applies per-window mean/std normalization | [finetune/qlib_test.py:85-87]() |
| **Metadata Tracking** | Maintains symbol and timestamp for predictions | [finetune/qlib_test.py:64-65]() |

**Data Retrieval Flow**
```mermaid
graph LR
    subgraph "QlibTestDataset.__init__"
        PKL["test_data.pkl<br/>Dict of symbol -> DataFrame"] --> LOOP["Symbol iteration<br/>for symbol in symbols"]
        LOOP --> TF["Time feature generation<br/>dt.minute, dt.hour, etc."]
        TF --> IDX["Index building<br/>indices.append(symbol, i, timestamp)"]
    end
    
    subgraph "QlibTestDataset.__getitem__"
        IDX --> FETCH["Fetch window<br/>context + predict windows"]
        FETCH --> NORM["Instance normalization<br/>np.mean, np.std"]
        NORM --> CLIP["Value clipping<br/>np.clip"]
        CLIP --> TENS["Return Tensors<br/>x, x_stamp, y_stamp, symbol, timestamp"]
    end
```

The dataset constructor builds an index of all valid sliding windows across all symbols during initialization [finetune/qlib_test.py:61-65](), enabling efficient batch processing. Each item returns the normalized feature tensors along with the symbol and timestamp for result tracking [finetune/qlib_test.py:89-89]().

**Sources:** [finetune/qlib_test.py:32-90]()

### Model Loading and Configuration

The `load_models` function [finetune/qlib_test.py:207-213]() loads fine-tuned tokenizer and predictor models from checkpoint paths and prepares them for inference. It uses `KronosTokenizer.from_pretrained` and `Kronos.from_pretrained` to initialize weights.

The `collate_fn_for_inference` [finetune/qlib_test.py:216-236]() handles batching of heterogeneous data types (tensors, strings, timestamps) returned by `QlibTestDataset`, stacking feature tensors while preserving metadata lists for symbol names and timestamps.

**Sources:** [finetune/qlib_test.py:207-236]()

## Prediction Signal Generation

### Inference Configuration

The `generate_predictions` function [finetune/qlib_test.py:239-271]() orchestrates the inference process using `auto_regressive_inference` with configurable sampling parameters for probabilistic forecasting:

| Parameter | Purpose | Config Source |
| :--- | :--- | :--- |
| `T` | Temperature for sampling diversity | `inference_T` |
| `top_k` | Top-k tokens for sampling | `inference_top_k` |
| `top_p` | Nucleus sampling probability threshold | `inference_top_p` |
| `sample_count` | Number of prediction samples per input | `inference_sample_count` |
| `max_context` | Maximum context window size | `max_context` |

**Sources:** [finetune/qlib_test.py:239-271]()

### Signal Extraction from Predictions

The `generate_predictions` function extracts four types of trading signals from the close price predictions (index 3 in `feature_list`) [finetune/qlib_test.py:272-295](). Each signal represents a different aggregation strategy over the predicted horizon relative to the last known close price `last_day_close = x[:, -1, 3]`.

| Signal Type | Description | Calculation |
| :--- | :--- | :--- |
| `last` | Price change to final predicted close | `preds[:, -1, 3] - last_day_close` |
| `mean` | Average price change over horizon | `np.mean(preds[:, :, 3], axis=1) - last_day_close` |
| `max` | Maximum upside potential | `np.max(preds[:, :, 3], axis=1) - last_day_close` |
| `min` | Maximum downside risk | `np.min(preds[:, :, 3], axis=1) - last_day_close` |

The resulting DataFrames are pivoted to have `datetime` as the index and `instrument` codes as columns [finetune/qlib_test.py:291-292](), matching Qlib's expected format for signal series.

**Sources:** [finetune/qlib_test.py:272-295]()

## Backtesting with TopkDropoutStrategy

### QlibBacktest Class

The `QlibBacktest` class [finetune/qlib_test.py:96-201]() wraps Qlib's backtesting infrastructure. It initializes the environment using `qlib.init` with the `REG_CN` region [finetune/qlib_test.py:108-108]().

### Strategy and Execution

The `run_single_backtest` method [finetune/qlib_test.py:110-162]() configures the `TopkDropoutStrategy` and `SimulatorExecutor`:

*   **TopkDropoutStrategy**: Portfolio construction logic.
    *   `topk`: Number of symbols to hold [finetune/qlib_test.py:121]().
    *   `n_drop`: Number of symbols to drop per rebalance [finetune/qlib_test.py:122]().
    *   `hold_thresh`: Signal threshold for holding positions [finetune/qlib_test.py:123]().
*   **SimulatorExecutor**: Trade simulation with costs.
    *   `limit_threshold`: 0.095 (9.5% price limit) [finetune/qlib_test.py:137]().
    *   `deal_price`: "open" [finetune/qlib_test.py:137]().
    *   `open_cost`: 0.001 (0.1% commission) [finetune/qlib_test.py:138]().
    *   `close_cost`: 0.0015 (0.15% commission) [finetune/qlib_test.py:138]().

**Sources:** [finetune/qlib_test.py:96-162]()

## Risk Analysis and Performance Metrics

The `run_single_backtest` method computes performance metrics using Qlib's `risk_analysis` [finetune/qlib_test.py:148-151]().

### Metrics Calculation

The system evaluates excess returns both with and without transaction costs:
1.  **Excess Return (w/o cost)**: `report["return"] - report["bench"]` [finetune/qlib_test.py:149]().
2.  **Excess Return (w/ cost)**: `report["return"] - report["bench"] - report["cost"]` [finetune/qlib_test.py:150]().

The `risk_analysis` function generates standard quantitative metrics including Annualized Return, Information Ratio (IR), and Maximum Drawdown (MDD).

### Visualization

The `run_and_plot_results` method [finetune/qlib_test.py:164-201]() iterates through all generated signal types (`last`, `mean`, `max`, `min`), runs individual backtests, and plots cumulative return curves.

**Cumulative Return Plotting**
```mermaid
graph TB
    subgraph "Signal Comparison Loop"
        FOR["for signal_name in signals"] --> RUN["run_single_backtest(signal_series)"]
        RUN --> STORE["Store cum_return_w_cost & cum_ex_return_w_cost"]
    end
    
    subgraph "Matplotlib Visualization"
        STORE --> PLOT1["ax[0]: Cumulative Return (with cost)"]
        STORE --> PLOT2["ax[1]: Cumulative Excess Return (with cost)"]
        PLOT1 --> SAVE["plt.savefig('../figures/backtest_result_example.png')"]
    end
```

The output is saved as a multi-panel figure [finetune/qlib_test.py:199-199](), providing a visual comparison of the different signal extraction strategies.

**Sources:** [finetune/qlib_test.py:147-201](), [figures/backtest_result_example.png:1-10]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/README.md](webui/README.md)
- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)
- [webui/requirements.txt](webui/requirements.txt)
- [webui/start.sh](webui/start.sh)
- [webui/templates/index.html](webui/templates/index.html)

</details>



The Web UI provides an interactive, browser-based interface for running predictions with Kronos models. Built on Flask and Plotly.js, it enables users to load financial data, configure model parameters, execute predictions, and visualize results through interactive candlestick charts—all without writing code.

For information about the underlying prediction interface and model architecture, see [KronosPredictor](#3.3) and [Kronos Model](#3.2). For programmatic batch prediction workflows, see [Batch Prediction Tutorial](#6.1).

## Architecture Overview

The Web UI is a Flask-based web application that serves as a graphical frontend to the `KronosPredictor` API. It consists of a backend server (`app.py`) that handles model management, data loading, and prediction orchestration, along with a frontend that provides user interaction and visualization capabilities.

```mermaid
graph TB
    subgraph "Frontend (Browser)"
        HTML["index.html<br/>User Interface"]
        Plotly["Plotly.js<br/>Chart Rendering"]
    end
    
    subgraph "Backend (Flask Server)"
        App["app.py<br/>Flask Application<br/>Port 7070"]
        
        subgraph "API Routes"
            Index["GET /<br/>index()"]
            DataFiles["GET /api/data-files<br/>get_data_files()"]
            LoadData["POST /api/load-data<br/>load_data()"]
            LoadModel["POST /api/load-model<br/>load_model()"]
            Predict["POST /api/predict<br/>predict()"]
            ModelStatus["GET /api/model-status<br/>get_model_status()"]
            AvailModels["GET /api/available-models<br/>get_available_models()"]
        end
        
        subgraph "Processing Functions"
            LoadDataFile["load_data_file()<br/>CSV/Feather parsing"]
            CreateChart["create_prediction_chart()<br/>Plotly Figure generation"]
            SaveResults["save_prediction_results()<br/>JSON persistence"]
        end
        
        subgraph "Global State"
            GlobalTokenizer["tokenizer: KronosTokenizer"]
            GlobalModel["model: Kronos"]
            GlobalPredictor["predictor: KronosPredictor"]
        end
    end
    
    subgraph "Core Kronos Components"
        KronosTokenizer["KronosTokenizer<br/>from model.py"]
        KronosModel["Kronos<br/>from model.py"]
        KronosPred["KronosPredictor<br/>from model.py"]
    end
    
    subgraph "Data Layer"
        DataDir["data/<br/>CSV/Feather files"]
        ResultsDir["prediction_results/<br/>JSON output files"]
    end
    
    HTML --> Index
    HTML --> DataFiles
    HTML --> LoadData
    HTML --> LoadModel
    HTML --> Predict
    HTML --> ModelStatus
    
    LoadData --> LoadDataFile
    Predict --> CreateChart
    Predict --> SaveResults
    
    LoadModel --> KronosTokenizer
    LoadModel --> KronosModel
    LoadModel --> KronosPred
    
    KronosTokenizer --> GlobalTokenizer
    KronosModel --> GlobalModel
    KronosPred --> GlobalPredictor
    
    Predict --> GlobalPredictor
    
    LoadDataFile --> DataDir
    SaveResults --> ResultsDir
    CreateChart --> Plotly
```

**Sources**: [webui/app.py:1-709]()

## Child Pages
- [Web UI Overview](#5.1) — Introduce the web UI capabilities: model loading, data visualization, and prediction charts
- [Running the Web UI](#5.2) — Instructions for starting the Flask server and accessing the interface
- [API Endpoints](#5.3) — Document Flask API endpoints for data loading, model management, and prediction
- [Prediction Results Format](#5.4) — Explain prediction output structure, continuity analysis, and JSON format

## Starting the Web Server

The Web UI can be launched using three methods, all of which start the Flask server on port 7070.

### Method 1: Using run.py

The `run.py` script provides a convenient launcher.

### Method 2: Using start.sh

For Unix-based systems, a shell script is provided [webui/start.sh:1-41](). It checks for dependencies and installs them from `requirements.txt` if missing [webui/start.sh:21-32]().

### Method 3: Direct Flask Execution

The Flask application can be run directly [webui/app.py:700-708](). The server starts on `0.0.0.0:7070` with debug mode enabled. The application automatically adds the project root to `sys.path` to enable importing the `model` module [webui/app.py:14-15]().

For details, see [Running the Web UI](#5.2).

**Sources**: [webui/README.md:16-36](), [webui/app.py:700-708](), [webui/start.sh:1-41]()

## API Endpoints

The Web UI exposes a RESTful API with seven endpoints for managing models, data, and predictions. These endpoints are defined in `webui/app.py`.

| Endpoint | Method | Function | Purpose |
|----------|--------|----------|---------|
| `/` | GET | `index()` | Serve main HTML interface |
| `/api/data-files` | GET | `get_data_files()` | List available data files |
| `/api/load-data` | POST | `load_data()` | Load and validate data file |
| `/api/load-model` | POST | `load_model()` | Initialize Kronos model |
| `/api/predict` | POST | `predict()` | Execute prediction |
| `/api/model-status` | GET | `get_model_status()` | Check model availability |
| `/api/available-models` | GET | `get_available_models()` | List supported models |

For details, see [API Endpoints](#5.3).

**Sources**: [webui/app.py:330-671]()

## Data Flow Through Prediction

The prediction process follows a specific data flow from user input to chart visualization. The `predictor.predict()` call [webui/app.py:479-487]() is the central processing step, taking parameters like `temperature`, `top_p`, and `sample_count`.

```mermaid
graph LR
    subgraph "Input"
        FileSelect["User selects<br/>data file"]
        ParamSet["User sets<br/>lookback: 400<br/>pred_len: 120<br/>T, top_p, sample_count"]
        TimeWindow["User selects<br/>start_date (optional)"]
    end
    
    subgraph "Data Loading"
        LoadFile["load_data_file()<br/>Parse CSV/Feather"]
        ValidateCols["Validate columns<br/>open, high, low, close"]
        NormalizeTS["Normalize timestamps<br/>timestamps column"]
        DropNA["df.dropna()<br/>Clean data"]
    end
    
    subgraph "Window Extraction"
        ApplyMask["Apply time mask<br/>df[timestamps >= start_dt]"]
        ExtractX["Extract x_df<br/>first 400 rows<br/>OHLCV columns"]
        ExtractY["Extract y_timestamp<br/>rows 400-520"]
    end
    
    subgraph "Prediction"
        PredCall["predictor.predict(<br/>df=x_df,<br/>x_timestamp=x_timestamp,<br/>y_timestamp=y_timestamp,<br/>pred_len=120,<br/>T=T, top_p=top_p,<br/>sample_count=sample_count)"]
        PredDF["pred_df: DataFrame<br/>120 rows x OHLCV"]
    end
    
    subgraph "Comparison Data"
        ExtractActual["Extract actual_df<br/>rows 400-520 from<br/>original data"]
        FormatActual["Format as JSON<br/>actual_data list"]
    end
    
    subgraph "Visualization"
        CreateChart["create_prediction_chart()<br/>Build Plotly figure"]
        AddHistCandles["Add historical<br/>candlesticks<br/>400 points"]
        AddPredCandles["Add prediction<br/>candlesticks<br/>120 points"]
        AddActualCandles["Add actual<br/>candlesticks<br/>120 points"]
        SerializeChart["Serialize to JSON<br/>PlotlyJSONEncoder"]
    end
    
    subgraph "Persistence"
        SaveRes["save_prediction_results()<br/>prediction_results/ dir"]
        JSONFile["timestamp.json<br/>Complete results<br/>+ metadata"]
    end
    
    FileSelect --> LoadFile
    ParamSet --> PredCall
    TimeWindow --> ApplyMask
    
    LoadFile --> ValidateCols
    ValidateCols --> NormalizeTS
    NormalizeTS --> DropNA
    
    DropNA --> ApplyMask
    ApplyMask --> ExtractX
    ApplyMask --> ExtractY
    ApplyMask --> ExtractActual
    
    ExtractX --> PredCall
    ExtractY --> PredCall
    PredCall --> PredDF
    
    ExtractActual --> FormatActual
    
    PredDF --> CreateChart
    DropNA --> CreateChart
    FormatActual --> CreateChart
    
    CreateChart --> AddHistCandles
    AddHistCandles --> AddPredCandles
    AddPredCandles --> AddActualCandles
    AddActualCandles --> SerializeChart
    
    PredDF --> SaveRes
    FormatActual --> SaveRes
    SaveRes --> JSONFile
```

**Sources**: [webui/app.py:404-624](), [webui/app.py:78-123](), [webui/app.py:209-328]()

## Model Management

The Web UI maintains model state through global variables initialized at the module level [webui/app.py:27-30](). Three pre-defined configurations are available in `AVAILABLE_MODELS` [webui/app.py:33-58](), ranging from `kronos-mini` (4.1M params) to `kronos-base` (102.3M params).

### Model Loading Sequence

The loading sequence utilizes the `from_pretrained` methods of `KronosTokenizer` and `Kronos` [webui/app.py:645-646]().

```mermaid
sequenceDiagram
    participant User
    participant LoadModel as "/api/load-model<br/>load_model()"
    participant HF as "Hugging Face Hub"
    participant Global as "Global Variables"
    participant Predictor as "KronosPredictor"
    
    User->>LoadModel: POST {model_key, device}
    LoadModel->>LoadModel: Lookup model_key<br/>in AVAILABLE_MODELS
    
    LoadModel->>HF: KronosTokenizer.from_pretrained(<br/>tokenizer_id)
    HF-->>LoadModel: tokenizer instance
    
    LoadModel->>HF: Kronos.from_pretrained(<br/>model_id)
    HF-->>LoadModel: model instance
    
    LoadModel->>Predictor: KronosPredictor(<br/>model, tokenizer,<br/>device, max_context)
    Predictor-->>LoadModel: predictor instance
    
    LoadModel->>Global: Set global tokenizer
    LoadModel->>Global: Set global model
    LoadModel->>Global: Set global predictor
    
    LoadModel-->>User: {success, model_info}
```

**Sources**: [webui/app.py:17-30](), [webui/app.py:626-663](), [webui/app.py:33-58]()

## Prediction Results and Visualization

Predictions generated via the UI are visualized using Plotly [webui/app.py:209-328]() and persisted to JSON files in the `prediction_results/` directory [webui/app.py:125-135](). These files contain detailed metadata, input summaries, and continuity analysis comparing predicted points to actual data [webui/prediction_results/prediction_20250826_163800.json:1-171]().

For details, see [Prediction Results Format](#5.4).

**Sources**: [webui/app.py:125-207](), [webui/prediction_results/prediction_20250826_163800.json:1-171]()

---

# Page: Web UI Overview

# Web UI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)
- [webui/requirements.txt](webui/requirements.txt)
- [webui/start.sh](webui/start.sh)
- [webui/templates/index.html](webui/templates/index.html)

</details>



## Purpose and Scope

The Web UI provides an interactive, browser-based interface for making predictions with the Kronos model without requiring programming knowledge. It offers data visualization, model configuration, and real-time prediction capabilities through a Flask web application accessible at `http://localhost:7070`. This page covers the architecture, components, and features of the web interface.

For instructions on starting the web server, see [Running the Web UI](). For programmatic access to Kronos, see [KronosPredictor]().

**Sources:** [webui/app.py:1-26](), [webui/start.sh:35-37]()

---

## System Architecture

The Web UI is implemented as a Flask application that integrates with the Kronos prediction system. The application follows a client-server architecture with RESTful API endpoints for all user interactions.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser<br/>(HTML/CSS/JavaScript)"]
        PlotlyJS["Plotly.js<br/>Chart Rendering"]
    end
    
    subgraph "Flask Application (app.py)"
        Routes["Flask Routes<br/>@app.route"]
        API["API Endpoints<br/>/api/*"]
        Templates["Template Rendering<br/>render_template"]
    end
    
    subgraph "Backend Services"
        DataLoader["load_data_file()<br/>CSV/Feather Loading"]
        ModelMgr["Model Management<br/>load_model()"]
        PredEngine["predict()<br/>Prediction Execution"]
        ChartGen["create_prediction_chart()<br/>Plotly Figure Generation"]
    end
    
    subgraph "Kronos Integration"
        Predictor["KronosPredictor<br/>predictor.predict()"]
        Model["Kronos Model<br/>from_pretrained()"]
        Tokenizer["KronosTokenizer<br/>from_pretrained()"]
    end
    
    subgraph "Data Storage"
        DataFiles["data/<br/>CSV/Feather Files"]
        Results["prediction_results/<br/>JSON Results"]
    end
    
    Browser --> Routes
    PlotlyJS --> Browser
    Routes --> API
    API --> DataLoader
    API --> ModelMgr
    API --> PredEngine
    API --> ChartGen
    
    DataLoader --> DataFiles
    ModelMgr --> Model
    ModelMgr --> Tokenizer
    Model --> Predictor
    Tokenizer --> Predictor
    PredEngine --> Predictor
    PredEngine --> Results
    ChartGen --> PlotlyJS
```

**Sources:** [webui/app.py:17-31](), [webui/app.py:60-123](), [webui/app.py:330-708]()

---

## API Endpoint Structure

The Flask application exposes multiple REST API endpoints for different operations. All API endpoints use JSON for request and response payloads.

### API Route Mapping

| Endpoint | Method | Function | Purpose |
|----------|--------|----------|---------|
| `/` | GET | `index()` | Serve main HTML page |
| `/api/data-files` | GET | `get_data_files()` | List available data files |
| `/api/load-data` | POST | `load_data()` | Load and validate data file |
| `/api/load-model` | POST | `load_model()` | Load Kronos model |
| `/api/predict` | POST | `predict()` | Execute prediction |
| `/api/available-models` | GET | `get_available_models()` | List model configurations |
| `/api/model-status` | GET | `get_model_status()` | Check model load status |

**Sources:** [webui/app.py:330-698]()

### Detailed Endpoint Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Flask as "Flask (app.py)"
    participant DataLoader as "load_data_file()"
    participant Predictor as "KronosPredictor"
    participant Storage as "save_prediction_results()"
    
    User->>Browser: Select data file
    Browser->>Flask: POST /api/load-data
    Flask->>DataLoader: load_data_file(path)
    DataLoader->>DataLoader: Validate columns<br/>(open, high, low, close)
    DataLoader->>DataLoader: Process timestamps
    DataLoader-->>Flask: df, data_info
    Flask-->>Browser: {success, data_info}
    
    User->>Browser: Load model
    Browser->>Flask: POST /api/load-model
    Flask->>Flask: KronosTokenizer.from_pretrained()
    Flask->>Flask: Kronos.from_pretrained()
    Flask->>Flask: KronosPredictor(model, tokenizer)
    Flask-->>Browser: {success, model_info}
    
    User->>Browser: Start prediction
    Browser->>Flask: POST /api/predict
    Flask->>DataLoader: load_data_file(path)
    Flask->>Predictor: predictor.predict()
    Predictor-->>Flask: pred_df
    Flask->>Flask: create_prediction_chart()
    Flask->>Storage: save_prediction_results()
    Flask-->>Browser: {chart, prediction_results, actual_data}
```

**Sources:** [webui/app.py:78-123](), [webui/app.py:341-624](), [webui/app.py:626-663]()

---

## Model Configuration System

The Web UI supports multiple pre-trained Kronos model variants through the `AVAILABLE_MODELS` dictionary. Each model configuration specifies model identifiers, context lengths, and metadata.

### Model Registry Structure

```mermaid
graph LR
    subgraph "AVAILABLE_MODELS Dictionary"
        KM["kronos-mini"]
        KS["kronos-small"]
        KB["kronos-base"]
    end
    
    subgraph "Model Configuration"
        Name["name: Display name"]
        ModelID["model_id: HF Hub ID"]
        TokID["tokenizer_id: HF Hub ID"]
        Context["context_length: Max tokens"]
        Params["params: Model size"]
        Desc["description: Info text"]
    end
    
    subgraph "Hugging Face Hub"
        HFModel["NeoQuasar/Kronos-*"]
        HFTok["NeoQuasar/Kronos-Tokenizer-*"]
    end
    
    KM --> Name
    KS --> Name
    KB --> Name
    Name --> ModelID
    ModelID --> TokID
    TokID --> Context
    
    ModelID --> HFModel
    TokID --> HFTok
```

The model configurations defined in `webui/app.py`:

| Model Key | Model ID | Tokenizer ID | Context Length | Parameters | Description |
|-----------|----------|--------------|----------------|------------|-------------|
| `kronos-mini` | `NeoQuasar/Kronos-mini` | `NeoQuasar/Kronos-Tokenizer-2k` | 2048 | 4.1M | Lightweight model, fast prediction |
| `kronos-small` | `NeoQuasar/Kronos-small` | `NeoQuasar/Kronos-Tokenizer-base` | 512 | 24.7M | Balanced performance and speed |
| `kronos-base` | `NeoQuasar/Kronos-base` | `NeoQuasar/Kronos-Tokenizer-base` | 512 | 102.3M | Better prediction quality |

**Sources:** [webui/app.py:32-58]()

---

## Data Processing Pipeline

The Web UI handles multiple data formats and performs validation, preprocessing, and timestamp normalization before feeding data to the model.

### Data Loading and Validation

The `load_data_file()` function implements a robust data loading pipeline:

1. **Format Detection**: Supports `.csv` and `.feather` files [webui/app.py:81-84]().
2. **Column Validation**: Ensures required columns (`open`, `high`, `low`, `close`) exist [webui/app.py:89-91]().
3. **Timestamp Processing**: Handles multiple timestamp column names (`timestamps`, `timestamp`, `date`) and generates a range if none exist [webui/app.py:94-103]().
4. **Type Conversion**: Converts all price columns to numeric types [webui/app.py:106-107]().
5. **Missing Data Handling**: Drops rows containing NaN values [webui/app.py:118]().

```mermaid
graph TD
    Input["Data File<br/>(CSV/Feather)"]
    
    subgraph "load_data_file()"
        Read["Read file<br/>pd.read_csv() or<br/>pd.read_feather()"]
        ValidateCols["Validate columns<br/>Check: open, high, low, close"]
        ProcessTS["Process timestamps<br/>Handle: timestamps/timestamp/date"]
        ConvertTypes["Convert to numeric<br/>pd.to_numeric()"]
        DropNA["Remove NaN<br/>df.dropna()"]
    end
    
    Output["Validated DataFrame"]
    Error["Error Message"]
    
    Input --> Read
    Read --> ValidateCols
    ValidateCols -->|Missing columns| Error
    ValidateCols -->|Valid| ProcessTS
    ProcessTS --> ConvertTypes
    ConvertTypes --> DropNA
    DropNA --> Output
```

**Sources:** [webui/app.py:78-123]()

---

## Prediction Workflow

The prediction process involves data windowing, model inference, result generation, and visualization. The `predict()` endpoint orchestrates this entire workflow.

### Prediction Execution Flow

```mermaid
graph TB
    subgraph "predict() Endpoint"
        ParseReq["Parse request<br/>lookback, pred_len,<br/>T, top_p, sample_count"]
        LoadDF["load_data_file()<br/>Load and validate data"]
        SelectWindow["Time Window Selection<br/>Custom date or latest"]
        CheckLen["Validate data length<br/>len(df) >= lookback"]
    end
    
    subgraph "Data Preparation"
        ExtractX["Extract input window<br/>x_df = df.iloc[:lookback]"]
        ExtractTS["Extract timestamps<br/>x_timestamp, y_timestamp"]
    end
    
    subgraph "Model Inference"
        CallPredict["predictor.predict(<br/>df=x_df,<br/>x_timestamp=x_timestamp,<br/>y_timestamp=y_timestamp,<br/>pred_len=pred_len,<br/>T=temperature,<br/>top_p=top_p,<br/>sample_count=sample_count)"]
    end
    
    subgraph "Result Processing"
        ExtractActual["Extract actual data<br/>df.iloc[lookback:lookback+pred_len]"]
        GenChart["create_prediction_chart()<br/>Generate Plotly figure"]
        SaveResults["save_prediction_results()<br/>Write to JSON file"]
    end
    
    ParseReq --> LoadDF
    LoadDF --> SelectWindow
    SelectWindow --> CheckLen
    CheckLen --> ExtractX
    ExtractX --> ExtractTS
    ExtractTS --> CallPredict
    CallPredict --> ExtractActual
    ExtractActual --> GenChart
    GenChart --> SaveResults
```

**Sources:** [webui/app.py:404-624]()

### Prediction Quality Parameters

The Web UI exposes three key parameters that control prediction behavior:

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `temperature` | float | 0.1 - 2.0 | Controls randomness in sampling [webui/app.py:414]() |
| `top_p` | float | 0.1 - 1.0 | Nucleus sampling threshold [webui/app.py:415]() |
| `sample_count` | int | 1 - 5 | Number of prediction samples to generate [webui/app.py:416]() |

**Sources:** [webui/app.py:413-487]()

---

## Visualization System

The Web UI generates interactive candlestick charts using Plotly.js. The `create_prediction_chart()` function constructs multi-trace visualizations.

### Chart Generation Architecture

The chart generation at [webui/app.py:209-328]() creates three distinct candlestick traces:

1. **Historical Data**: Green/red candlesticks showing input context.
2. **Prediction Data**: Light green/orange candlesticks showing model output.
3. **Actual Data**: Orange/red candlesticks for comparison if the target window exists in the dataset.

**Sources:** [webui/app.py:209-328]()

---

## Result Persistence

Prediction results are automatically saved to JSON files in the `prediction_results/` directory.

### Result Schema

The `save_prediction_results()` function at [webui/app.py:125-207]() creates structured JSON files containing:

- `timestamp`: Generation time [webui/app.py:139]().
- `prediction_params`: Parameters used for the run [webui/app.py:142]().
- `input_data_summary`: Statistics and last values of input window [webui/app.py:143-158]().
- `prediction_results`: The predicted OHLCV values [webui/app.py:159]().
- `analysis.continuity`: Gap analysis between last historical point and first prediction/actual point [webui/app.py:171-204]().

**Sources:** [webui/app.py:125-207](), [webui/prediction_results/prediction_20250826_163800.json:1-46]()

---

## Global State Management

The Flask application maintains global state for loaded models to avoid redundant loading across requests.

```python
# Global variables (webui/app.py:27-30)
tokenizer = None  # KronosTokenizer instance
model = None      # Kronos model instance  
predictor = None  # KronosPredictor instance
```

The `get_model_status()` endpoint at [webui/app.py:673-698]() provides introspection into the current state:

- `available`: Whether Kronos library is importable.
- `loaded`: Whether a predictor instance exists.
- `current_model`: Metadata about the currently loaded model variant.

**Sources:** [webui/app.py:27-30](), [webui/app.py:673-698]()

---

## Error Handling and Validation

The Web UI implements comprehensive error handling at multiple layers:

### Data Validation Errors

- Missing required columns: [webui/app.py:89-91]()
- Unsupported file format: [webui/app.py:86]()
- Insufficient data length: [webui/app.py:426-427]()

### Model Loading Errors

- Unsupported model key: [webui/app.py:639-640]()
- Model library unavailable: [webui/app.py:632-633]()

### Prediction Errors

- Model not loaded: [webui/app.py:492]()
- Kronos prediction failures: [webui/app.py:489-490]()

**Sources:** [webui/app.py:86-492]()

---

# Page: Running the Web UI

# Running the Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/requirements.txt](webui/requirements.txt)
- [webui/run.py](webui/run.py)
- [webui/start.sh](webui/start.sh)
- [webui/templates/index.html](webui/templates/index.html)

</details>



## Purpose and Scope

This page documents the procedures for starting and running the Kronos Web UI server. It covers dependency installation, the three available startup methods, server configuration, and troubleshooting common startup issues. The Web UI is a Flask-based application designed to provide an interactive interface for financial time-series prediction using Kronos models.

---

## Prerequisites

The Web UI requires specific Python dependencies to handle web serving, data manipulation, and visualization.

| Dependency | Purpose |
|------------|---------|
| `flask` | Web server framework [webui/requirements.txt:1]() |
| `flask-cors` | Cross-origin resource sharing support [webui/requirements.txt:2]() |
| `pandas` | Data processing and manipulation [webui/requirements.txt:3]() |
| `numpy` | Numerical computing [webui/requirements.txt:4]() |
| `plotly` | Interactive chart generation [webui/requirements.txt:5]() |
| `torch` | Deep learning framework for model inference [webui/requirements.txt:6]() |
| `huggingface_hub`| Model weight management [webui/requirements.txt:7]() |

**Sources:** [webui/requirements.txt:1-7](), [webui/run.py:12-25](), [webui/start.sh:20-32]()

---

## Startup Methods

The Web UI provides three methods to start the server, each suited for different use cases and environments.

### Method Comparison

| Method | Command | Auto-checks Dependencies | Auto-opens Browser | Best For |
|--------|---------|-------------------------|-------------------|----------|
| Python Script | `python run.py` | ✅ Yes | ✅ Yes | Development, first-time setup |
| Shell Script | `./start.sh` | ✅ Yes | ❌ No | Linux/macOS automation |
| Direct Flask | `python app.py` | ❌ No | ❌ No | Advanced users, custom configurations |

**Sources:** [webui/run.py:38-89](), [webui/start.sh:1-41]()

### Startup Flow Diagram

The following diagram maps the startup logic to the specific functions and environment variables used in the code.

```mermaid
graph TD
    Start["User initiates startup"]
    
    Method1["run.py"]
    Method2["start.sh"]
    Method3["app.py directly"]
    
    Start --> Method1
    Start --> Method2
    Start --> Method3
    
    CheckDeps1["check_dependencies()"]
    CheckDeps2["python3 -c 'import flask...'"]
    
    Method1 --> CheckDeps1
    Method2 --> CheckDeps2
    
    InstallPrompt["Prompt user to install?"]
    AutoInstall["pip3 install -r requirements.txt"]
    
    CheckDeps1 -->|Missing| InstallPrompt
    CheckDeps2 -->|Missing| AutoInstall
    
    InstallPrompt -->|Yes| AutoInstall
    InstallPrompt -->|No| Abort["Exit with message"]
    
    CheckModel["Import Kronos, KronosTokenizer, KronosPredictor"]
    
    CheckDeps1 -->|OK| CheckModel
    CheckDeps2 -->|OK| StartFlask["python3 app.py"]
    AutoInstall -->|Success| CheckModel
    AutoInstall -->|Failure| Abort
    
    CheckModel -->|Success| SetEnv["Set FLASK_APP, FLASK_ENV"]
    CheckModel -->|Failure| SetEnv
    
    SetEnv --> StartFlask2["app.run(host='0.0.0.0', port=7070)"]
    
    Method3 --> StartFlask
    
    OpenBrowser["webbrowser.open('http://localhost:7070')"]
    
    StartFlask2 --> OpenBrowser
    StartFlask2 --> Listen["Listen on http://localhost:7070"]
    StartFlask --> Listen
    
    OpenBrowser --> Listen
```

**Sources:** [webui/run.py:38-87](), [webui/start.sh:1-41]()

---

## Method 1: Python Script (`run.py`)

The recommended startup method for most users, especially for first-time setup, as it handles dependency management and environment pathing automatically.

### Usage

```bash
cd webui
python run.py
```

### Startup Sequence

```mermaid
sequenceDiagram
    participant User
    participant RunPy as "run.py"
    participant Deps as "Dependency Check"
    participant Model as "model.py (Kronos)"
    participant Flask as "app.py"
    participant Browser
    
    User->>RunPy: Execute python run.py
    RunPy->>RunPy: Print banner
    RunPy->>Deps: check_dependencies()
    
    alt Dependencies missing
        Deps-->>RunPy: ImportError
        RunPy->>User: Auto-install? (y/n)
        User->>RunPy: y
        RunPy->>Deps: install_dependencies()
        Deps-->>RunPy: Success/Failure
    else Dependencies OK
        Deps-->>RunPy: All installed
    end
    
    RunPy->>Model: Import Kronos, KronosTokenizer, KronosPredictor
    
    alt Import successful
        Model-->>RunPy: Model available
    else Import failed
        Model-->>RunPy: Use simulated prediction
    end
    
    RunPy->>Flask: Set FLASK_APP, FLASK_ENV
    RunPy->>Flask: app.run(debug=True, port=7070)
    Flask-->>RunPy: Server started
    
    RunPy->>Browser: webbrowser.open('http://localhost:7070')
    Browser-->>User: Opens browser tab
    
    Flask-->>User: Serves index.html
```

**Sources:** [webui/run.py:38-89]()

### Key Features

The `run.py` script provides enhanced startup automation:

1. **Dependency Validation** ([webui/run.py:12-25]()): Attempts to import `flask`, `flask_cors`, `pandas`, `numpy`, and `plotly`.
2. **Interactive Installation** ([webui/run.py:44-51]()): Uses `subprocess.check_call` to run `pip install` if dependencies are missing.
3. **Model Availability Check** ([webui/run.py:54-61]()): Modifies `sys.path` to include the parent directory and attempts to import `Kronos`, `KronosTokenizer`, and `KronosPredictor`.
4. **Environment Configuration** ([webui/run.py:66-68]()): Configures `FLASK_APP='app.py'` and `FLASK_ENV='development'`.
5. **Auto-browser Launch** ([webui/run.py:77-79]()): Uses the `webbrowser` module to open the interface after a 2-second delay.
6. **Network Binding** ([webui/run.py:82]()): Configures the Flask app to listen on `0.0.0.0:7070`.

**Sources:** [webui/run.py:12-89]()

---

## Method 2: Shell Script (`start.sh`)

A streamlined startup method for Unix-like systems (Linux, macOS).

### Usage

```bash
cd webui
chmod +x start.sh
./start.sh
```

### Validation Steps

The shell script performs a series of environment checks before execution:

1. **Python Verification** ([webui/start.sh:9-12]()): Ensures `python3` is installed in the system environment.
2. **Directory Validation** ([webui/start.sh:15-18]()): Checks for the existence of `app.py` to ensure the user is in the correct working directory.
3. **Dependency Check** ([webui/start.sh:22]()): Runs a non-interactive Python command to verify critical packages.
4. **Auto-installation** ([webui/start.sh:24]()): Automatically executes `pip3 install -r requirements.txt` if imports fail.
5. **Server Launch** ([webui/start.sh:40]()): Executes `python3 app.py` to start the Flask server.

**Sources:** [webui/start.sh:1-41]()

---

## Method 3: Direct Flask Execution

For advanced users or production-like environments where dependencies are already managed (e.g., inside a Docker container).

### Usage

```bash
cd webui
python app.py
```

**Note**: This method does not perform `sys.path` manipulation or automatic dependency checks.

---

## Server Configuration

### Default Settings

The Web UI server is configured with the following defaults:

| Parameter | Value | Location |
|-----------|-------|----------|
| Host | `0.0.0.0` | [webui/run.py:82]() |
| Port | `7070` | [webui/run.py:82]() |
| Debug Mode | `True` | [webui/run.py:82]() |
| Environment | `development` | [webui/run.py:68]() |

### Access URL

After successful startup, the Web UI is accessible at:
`http://localhost:7070`

The server binds to `0.0.0.0`, making it accessible from other devices on the same local network using the host's IP address.

**Sources:** [webui/run.py:74-82](), [webui/start.sh:36]()

---

## Troubleshooting

### Common Startup Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Port Conflict** | Error: Port 7070 is occupied [webui/run.py:86]() | Terminate existing process on port 7070 or change the port in `app.run()` in `run.py` or `app.py`. |
| **Missing Modules** | `ImportError` [webui/run.py:23]() | Run `pip install -r requirements.txt` [webui/requirements.txt:1-7](). |
| **Wrong Directory** | Script exits: "Please run this script in the webui directory" [webui/start.sh:16]() | Ensure your terminal working directory is the `webui` folder. |
| **Model Not Found** | Warning: "Kronos model library not available" [webui/run.py:60]() | Ensure the `webui` folder is inside the main Kronos repository so that `sys.path.append` can find the `model` package. |

### Diagnostic Flow

```mermaid
graph TD
    Issue["Startup Failure"]
    
    Port["Port Already in Use"]
    Deps["Missing Dependencies"]
    ModelFail["Model Loading Failed"]
    DirWrong["Wrong Directory"]
    
    Issue --> Port
    Issue --> Deps
    Issue --> ModelFail
    Issue --> DirWrong
    
    Port --> Solution1["lsof -ti:7070 | xargs kill -9"]
    Deps --> Solution2["pip install -r requirements.txt"]
    ModelFail --> Solution3["Check sys.path logic in run.py"]
    DirWrong --> Solution4["cd webui"]
```

**Sources:** [webui/run.py:12-87](), [webui/start.sh:8-18]()

---

## Process Management

### Stopping the Server
To stop the server, use `Ctrl+C` in the terminal. This will trigger the Flask shutdown sequence.

### Running in Background
To run the server in the background on Linux/macOS:
```bash
nohup python3 app.py > webui.log 2>&1 &
```

**Sources:** [webui/run.py:75](), [webui/start.sh:37]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)

</details>



This page documents all Flask API endpoints exposed by the Kronos Web UI server. These REST endpoints enable programmatic interaction with the system for data management, model loading, and prediction generation. For information about running the web server and using the web interface, see [Running the Web UI](#5.2). For details on prediction output formats, see [Prediction Results Format](#5.4).

## Overview

The Flask application [webui/app.py:1-709]() provides seven HTTP endpoints organized into three functional categories:

1. **Data Management**: Loading and inspecting financial data files
2. **Model Management**: Loading pre-trained models and checking model status
3. **Prediction**: Generating forecasts using loaded models

All endpoints return JSON responses and use standard HTTP status codes (200 for success, 400/500 for errors).

Sources: [webui/app.py:1-709]()

## API Architecture

```mermaid
graph TB
    Client["Client Application<br/>(Browser/Script)"]
    
    subgraph "Flask Application (webui/app.py)"
        Root["GET /<br/>index()"]
        DataFiles["GET /api/data-files<br/>get_data_files()"]
        LoadData["POST /api/load-data<br/>load_data()"]
        Predict["POST /api/predict<br/>predict()"]
        LoadModel["POST /api/load-model<br/>load_model()"]
        AvailModels["GET /api/available-models<br/>get_available_models()"]
        ModelStatus["GET /api/model-status<br/>get_model_status()"]
    end
    
    subgraph "Helper Functions"
        LoadDataFiles["load_data_files()"]
        LoadDataFile["load_data_file()"]
        CreateChart["create_prediction_chart()"]
        SaveResults["save_prediction_results()"]
    end
    
    subgraph "Global State"
        Tokenizer["tokenizer<br/>(KronosTokenizer)"]
        Model["model<br/>(Kronos)"]
        Predictor["predictor<br/>(KronosPredictor)"]
    end
    
    subgraph "External Dependencies"
        HF["Hugging Face Hub<br/>Pre-trained models"]
        DataDir["data/<br/>CSV/Feather files"]
    end
    
    Client --> Root
    Client --> DataFiles
    Client --> LoadData
    Client --> Predict
    Client --> LoadModel
    Client --> AvailModels
    Client --> ModelStatus
    
    DataFiles --> LoadDataFiles
    LoadData --> LoadDataFile
    Predict --> LoadDataFile
    Predict --> CreateChart
    Predict --> SaveResults
    
    LoadModel --> Tokenizer
    LoadModel --> Model
    LoadModel --> Predictor
    LoadModel --> HF
    
    Predict --> Predictor
    
    LoadDataFiles --> DataDir
    LoadDataFile --> DataDir
    
    CreateChart --> Plotly["Plotly<br/>Chart generation"]
```

Sources: [webui/app.py:24-31, 330-698]()

## Endpoint Summary

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/` | GET | Serve web UI home page | None |
| `/api/data-files` | GET | List available data files | None |
| `/api/load-data` | POST | Load and validate data file | None |
| `/api/predict` | POST | Generate predictions | None |
| `/api/load-model` | POST | Load Kronos model | None |
| `/api/available-models` | GET | List available model configurations | None |
| `/api/model-status` | GET | Check current model status | None |

Sources: [webui/app.py:330-698]()

## Data Management Endpoints

### GET /api/data-files

Returns a list of available CSV and Feather files in the `data/` directory.

**Implementation**: [webui/app.py:335-339]()

**Helper Function**: [webui/app.py:60-76]()

**Response**:
```json
[
  {
    "name": "example.csv",
    "path": "/absolute/path/to/data/example.csv",
    "size": "1.5 MB"
  }
]
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Filename |
| `path` | string | Absolute file path |
| `size` | string | Human-readable file size |

Sources: [webui/app.py:60-76, 335-339]()

### POST /api/load-data

Loads a data file, validates its structure, and returns metadata about the dataset.

**Implementation**: [webui/app.py:341-402]()

**Helper Function**: [webui/app.py:78-123]()

**Request Body**:
```json
{
  "file_path": "/path/to/data/file.csv"
}
```

**Request Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file_path` | string | Yes | Absolute path to CSV or Feather file |

**Validation Logic** [webui/app.py:88-118]():
- Checks for required columns: `open`, `high`, `low`, `close` [webui/app.py:89-91]()
- Converts timestamp columns (`timestamps`, `timestamp`, or `date`) to datetime [webui/app.py:94-100]()
- Generates timestamps if none exist (1-hour intervals from 2024-01-01) [webui/app.py:102-103]()
- Coerces numeric columns and drops NaN rows [webui/app.py:106-118]()
- Detects time frequency by analyzing timestamp intervals [webui/app.py:377-384]()

**Success Response** (200):
```json
{
  "success": true,
  "data_info": {
    "rows": 10000,
    "columns": ["timestamps", "open", "high", "low", "close", "volume"],
    "start_date": "2023-01-01T00:00:00",
    "end_date": "2023-12-31T23:00:00",
    "price_range": {
      "min": 100.5,
      "max": 150.3
    },
    "prediction_columns": ["open", "high", "low", "close", "volume"],
    "timeframe": "1 hours"
  },
  "message": "Successfully loaded data, total 10000 rows"
}
```

**Error Response** (400/500):
```json
{
  "error": "Missing required columns: ['open', 'high', 'low', 'close']"
}
```

Sources: [webui/app.py:78-123, 341-402]()

## Model Management Endpoints

### POST /api/load-model

Loads a pre-trained Kronos model from Hugging Face Hub and initializes the `KronosPredictor`.

**Implementation**: [webui/app.py:626-663]()

**Global State Modified**: [webui/app.py:27-30]()

**Request Body**:
```json
{
  "model_key": "kronos-small",
  "device": "cuda"
}
```

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model_key` | string | No | `"kronos-small"` | Model identifier from `AVAILABLE_MODELS` |
| `device` | string | No | `"cpu"` | Device for inference: `"cpu"`, `"cuda"`, etc. |

**Available Models** [webui/app.py:33-58]():

| Key | Name | Model ID | Tokenizer ID | Context | Parameters |
|-----|------|----------|--------------|---------|------------|
| `kronos-mini` | Kronos-mini | `NeoQuasar/Kronos-mini` | `NeoQuasar/Kronos-Tokenizer-2k` | 2048 | 4.1M |
| `kronos-small` | Kronos-small | `NeoQuasar/Kronos-small` | `NeoQuasar/Kronos-Tokenizer-base` | 512 | 24.7M |
| `kronos-base` | Kronos-base | `NeoQuasar/Kronos-base` | `NeoQuasar/Kronos-Tokenizer-base` | 512 | 102.3M |

**Loading Process** [webui/app.py:644-649]():
1. Load tokenizer: `KronosTokenizer.from_pretrained(tokenizer_id)` [webui/app.py:644]()
2. Load model: `Kronos.from_pretrained(model_id)` [webui/app.py:646]()
3. Create predictor: `KronosPredictor(model, tokenizer, device, max_context)` [webui/app.py:649]()

**Success Response** (200):
```json
{
  "success": true,
  "message": "Model loaded successfully: Kronos-small (24.7M) on cuda",
  "model_info": {
    "name": "Kronos-small",
    "params": "24.7M",
    "context_length": 512,
    "description": "Small model, balanced performance and speed"
  }
}
```

**Error Response** (400/500):
```json
{
  "error": "Model loading failed: CUDA out of memory"
}
```

Sources: [webui/app.py:27-30, 33-58, 626-663]()

### GET /api/available-models

Returns the list of model configurations available for loading.

**Implementation**: [webui/app.py:665-671]()

**Response**:
```json
{
  "models": {
    "kronos-mini": {
      "name": "Kronos-mini",
      "model_id": "NeoQuasar/Kronos-mini",
      "tokenizer_id": "NeoQuasar/Kronos-Tokenizer-2k",
      "context_length": 2048,
      "params": "4.1M",
      "description": "Lightweight model, suitable for fast prediction"
    }
  },
  "model_available": true
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `models` | object | Dictionary of model configurations keyed by `model_key` |
| `model_available` | boolean | Whether Kronos model library is importable |

Sources: [webui/app.py:33-58, 665-671]()

### GET /api/model-status

Returns the current status of the loaded model.

**Implementation**: [webui/app.py:673-698]()

**Response (Model Loaded)**:
```json
{
  "available": true,
  "loaded": true,
  "message": "Kronos model loaded and available",
  "current_model": {
    "name": "Kronos",
    "device": "cuda:0"
  }
}
```

**Response (Model Not Loaded)**:
```json
{
  "available": true,
  "loaded": false,
  "message": "Kronos model available but not loaded"
}
```

**Response (Library Unavailable)**:
```json
{
  "available": false,
  "loaded": false,
  "message": "Kronos model library not available, please install related dependencies"
}
```

Sources: [webui/app.py:673-698]()

## Prediction Endpoint

### POST /api/predict

Generates financial predictions using the loaded Kronos model.

**Implementation**: [webui/app.py:404-624]()

**Request Body**:
```json
{
  "file_path": "/path/to/data.csv",
  "lookback": 400,
  "pred_len": 120,
  "temperature": 1.0,
  "top_p": 0.9,
  "sample_count": 1,
  "start_date": "2023-06-01T00:00:00"
}
```

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `file_path` | string | Yes | - | Path to data file |
| `lookback` | integer | No | 400 | Number of historical data points for context |
| `pred_len` | integer | No | 120 | Number of future points to predict |
| `temperature` | float | No | 1.0 | Sampling temperature (higher = more random) |
| `top_p` | float | No | 0.9 | Nucleus sampling threshold |
| `sample_count` | integer | No | 1 | Number of samples to generate and average |
| `start_date` | string | No | null | ISO datetime for custom time window selection |

**Prediction Modes** [webui/app.py:438-471]():

1. **Latest Data Mode** (`start_date` is null):
   - Uses first `lookback` rows from data file [webui/app.py:440-442]()
   - Compares with next `pred_len` rows if available [webui/app.py:444-446]()

2. **Custom Window Mode** (`start_date` provided):
   - Filters data starting from `start_date` [webui/app.py:456-458]()
   - Uses first `lookback` rows within filtered range [webui/app.py:461-463]()
   - Compares with next `pred_len` rows within filtered range [webui/app.py:465-467]()

**Prediction Process** [webui/app.py:479-487]():
1. Extract required columns: `open`, `high`, `low`, `close`, optionally `volume` [webui/app.py:479-481]()
2. Convert timestamps to `pd.Series` format to avoid attribute errors [webui/app.py:483-484]()
3. Call `predictor.predict(df, x_timestamp, y_timestamp, pred_len, T, top_p, sample_count)` [webui/app.py:487]()
4. Generate Plotly candlestick chart via `create_prediction_chart()` [webui/app.py:535]()
5. Save results to JSON file via `save_prediction_results()` [webui/app.py:538]()

**Success Response** (200):
```json
{
  "success": true,
  "prediction_type": "Kronos model prediction (latest data)",
  "chart": "{...plotly json...}",
  "prediction_results": [
    {
      "timestamp": "2023-12-01T00:00:00",
      "open": 145.2,
      "high": 147.8,
      "low": 144.1,
      "close": 146.5,
      "volume": 1000000,
      "amount": 0
    }
  ],
  "actual_data": [
    {
      "timestamp": "2023-12-01T00:00:00",
      "open": 145.5,
      "high": 148.0,
      "low": 144.0,
      "close": 146.8,
      "volume": 1050000,
      "amount": 0
    }
  ],
  "has_comparison": true,
  "message": "Prediction completed, generated 120 prediction points, including 120 actual data points for comparison"
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether prediction succeeded |
| `prediction_type` | string | Description of prediction mode and data range |
| `chart` | string | Plotly JSON for candlestick visualization |
| `prediction_results` | array | Predicted OHLCV values with timestamps |
| `actual_data` | array | Actual OHLCV values for comparison (if available) |
| `has_comparison` | boolean | Whether actual data exists for comparison |
| `message` | string | Human-readable status message |

**Error Responses**:

| Status | Condition | Example Error |
|--------|-----------|---------------|
| 400 | Missing file_path | `"File path cannot be empty"` |
| 400 | Insufficient data | `"Insufficient data length, need at least 400 rows"` |
| 400 | Model not loaded | `"Kronos model not loaded, please load model first"` |
| 500 | Prediction failure | `"Kronos model prediction failed: CUDA out of memory"` |

Sources: [webui/app.py:404-624]()

## Request/Response Flow Diagram

```mermaid
sequenceDiagram
    participant C as "Client"
    participant F as "Flask App<br/>(webui/app.py)"
    participant H as "load_data_file()<br/>Helper"
    participant M as "KronosPredictor<br/>(Global State)"
    participant P as "Plotly"
    participant S as "save_prediction_results()<br/>Helper"
    
    C->>F: POST /api/load-model<br/>{model_key, device}
    F->>F: KronosTokenizer.from_pretrained()
    F->>F: Kronos.from_pretrained()
    F->>F: Create KronosPredictor instance
    F-->>C: {success, model_info}
    
    C->>F: POST /api/load-data<br/>{file_path}
    F->>H: load_data_file(file_path)
    H->>H: Validate OHLCV columns
    H->>H: Parse timestamps
    H->>H: Detect timeframe
    H-->>F: DataFrame + metadata
    F-->>C: {success, data_info}
    
    C->>F: POST /api/predict<br/>{file_path, lookback, pred_len, ...}
    F->>H: load_data_file(file_path)
    H-->>F: DataFrame
    F->>F: Select time window<br/>(latest or custom)
    F->>M: predictor.predict(df, timestamps, ...)
    M-->>F: prediction DataFrame
    F->>P: create_prediction_chart(...)
    P-->>F: Plotly JSON
    F->>S: save_prediction_results(...)
    S-->>F: filepath
    F-->>C: {success, chart, prediction_results, actual_data}
```

Sources: [webui/app.py:341-624]()

## Chart Generation

The `create_prediction_chart()` function [webui/app.py:209-328]() generates interactive Plotly candlestick charts with three components:

1. **Historical Data** (green/red candlesticks): Shows `lookback` context points [webui/app.py:255-263]()
2. **Prediction Data** (light green/orange candlesticks): Shows forecasted OHLCV values [webui/app.py:277-285]()
3. **Actual Data** (orange/red candlesticks): Shows ground truth for comparison (if available) [webui/app.py:266-274]()

**Timestamp Continuity** [webui/app.py:240-250]():
- Prediction timestamps are computed by extending historical timestamps with detected frequency [webui/app.py:244-245]()
- Ensures seamless visual transition between historical and predicted data
- Uses `pd.date_range()` with calculated `time_diff` parameter [webui/app.py:248-250]()

Sources: [webui/app.py:209-328]()

## Prediction Results Persistence

All predictions are automatically saved to JSON files via `save_prediction_results()` [webui/app.py:125-207]().

**Save Location**: `webui/prediction_results/prediction_YYYYMMDD_HHMMSS.json` [webui/app.py:133-135]()

**Saved Data Structure** [webui/app.py:138-162]():
- **Metadata**: Timestamp, file path, prediction type, and parameters.
- **Input Summary**: Row count, price ranges, and last seen values.
- **Results**: Full predicted and actual OHLCV sequences.
- **Analysis**: Continuity and gap analysis.

**Continuity Analysis** [webui/app.py:166-196]():
- Compares last prediction point with first actual point [webui/app.py:168-169]()
- Calculates absolute gaps and percentage gaps for each OHLC value [webui/app.py:187-196]()
- Helps assess prediction quality and data continuity

Sources: [webui/app.py:125-207](), [webui/prediction_results/prediction_20250826_163800.json:1-46]()

## Error Handling

All endpoints follow consistent error handling patterns [webui/app.py:341-698]():

1. **Input Validation**: Check required parameters and file paths (400 errors) [webui/app.py:414-416]()
2. **Data Validation**: Verify column structure and data quality (400 errors) [webui/app.py:427-430]()
3. **Model Availability**: Ensure model is loaded before prediction (400 errors) [webui/app.py:408-410]()
4. **Exception Catching**: Wrap operations in try-except blocks (500 errors) [webui/app.py:618-624]()
5. **Descriptive Messages**: Return actionable error messages in JSON format

**Error Response Format**:
```json
{
  "error": "Descriptive error message"
}
```

Sources: [webui/app.py:341-624]()

## Server Configuration

The Flask application is configured to run on [webui/app.py:700-708]():

- **Host**: `0.0.0.0` (accepts external connections) [webui/app.py:707]()
- **Port**: `7070` [webui/app.py:707]()
- **Debug Mode**: `True` [webui/app.py:707]()
- **CORS**: Enabled via `flask_cors.CORS(app)` [webui/app.py:25]()

Sources: [webui/app.py:24-25, 700-708]()

---

# Page: Prediction Results Format

# Prediction Results Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)
- [webui/prediction_results/prediction_20250826_170831.json](webui/prediction_results/prediction_20250826_170831.json)

</details>



This page documents the structure and format of prediction results generated by the Web UI prediction system. Prediction results are returned in two forms: as JSON responses from the `/api/predict` endpoint, and as saved JSON files stored in the `webui/prediction_results/` directory for archival purposes.

For information about the prediction API endpoint itself, see [API Endpoints](#5.3). For details on using the Web UI interface, see [Web UI Overview](#5.1).

## Overview

The Web UI generates prediction results in a standardized format that includes:
- Model predictions for future OHLCV (Open, High, Low, Close, Volume) values.
- Optional actual data for comparison when available.
- Metadata about input data and prediction parameters.
- Continuity analysis measuring gaps between predictions and actuals.
- Interactive visualization data via Plotly JSON.

Results are structured differently depending on the context: API responses are optimized for immediate consumption by the web interface, while saved files include comprehensive metadata for analysis and audit purposes.

**Sources:** [webui/app.py:125-207](), [webui/app.py:404-624]()

## API Response Format

The `/api/predict` endpoint returns a JSON object containing prediction results and associated metadata. This response is consumed by the web frontend to display predictions and charts.

### Response Structure

```json
{
  "success": true,
  "prediction_type": "Kronos model prediction (latest data)",
  "chart": "<plotly_json_string>",
  "prediction_results": [...],
  "actual_data": [...],
  "has_comparison": true,
  "message": "Prediction completed, generated 120 prediction points, including 120 actual data points for comparison"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Indicates if prediction completed successfully. |
| `prediction_type` | string | Description of prediction mode and data range used. |
| `chart` | string | JSON-encoded Plotly figure for candlestick visualization. |
| `prediction_results` | array | Array of predicted OHLCV data points. |
| `actual_data` | array | Array of actual data points for comparison (if available). |
| `has_comparison` | boolean | True if actual data is available for comparison. |
| `message` | string | Human-readable status message. |

**Sources:** [webui/app.py:613-621]()

### Prediction Results Array

Each element in the `prediction_results` array contains:

```json
{
  "timestamp": "2025-08-03T22:45:00",
  "open": 113381.140625,
  "high": 113437.6171875,
  "low": 113326.859375,
  "close": 113379.7890625,
  "volume": 36.73231506347656,
  "amount": 4109972.25
}
```

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | string | ISO 8601 formatted timestamp for prediction point. |
| `open` | float | Predicted opening price. |
| `high` | float | Predicted high price. |
| `low` | float | Predicted low price. |
| `close` | float | Predicted closing price. |
| `volume` | float | Predicted trading volume. |
| `amount` | float | Predicted trading amount (calculated as price * volume). |

**Sources:** [webui/app.py:581-591](), [webui/prediction_results/prediction_20250826_163800.json:55]()

### Actual Data Array

When actual data is available (selected time window contains future data), the structure mirrors `prediction_results`:

```json
{
  "timestamp": "2025-08-03T22:45:00",
  "open": 113818.86,
  "high": 113818.87,
  "low": 113720.0,
  "close": 113778.65,
  "volume": 14.54254,
  "amount": 0
}
```

This allows direct comparison between predicted and actual values at corresponding timestamps.

**Sources:** [webui/app.py:494-536]()

## Saved File Format

Prediction results are automatically saved to JSON files in `webui/prediction_results/` with filenames following the pattern `prediction_YYYYMMDD_HHMMSS.json`. These files contain comprehensive metadata for analysis and auditing.

### File Structure Diagram

```mermaid
graph TB
    PredFile["prediction_YYYYMMDD_HHMMSS.json"]
    
    PredFile --> Metadata["Top-level Metadata"]
    PredFile --> InputSummary["input_data_summary"]
    PredFile --> PredResults["prediction_results[]"]
    PredFile --> ActualData["actual_data[]"]
    PredFile --> Analysis["analysis"]
    
    Metadata --> MetaFields["timestamp<br/>file_path<br/>prediction_type<br/>prediction_params"]
    
    InputSummary --> InputFields["rows<br/>columns[]<br/>price_range{}<br/>last_values{}"]
    
    PredResults --> PredItem["timestamp<br/>open/high/low/close<br/>volume<br/>amount"]
    
    ActualData --> ActualItem["timestamp<br/>open/high/low/close<br/>volume<br/>amount"]
    
    Analysis --> Continuity["continuity{}"]
    Continuity --> ContFields["last_prediction{}<br/>first_actual{}<br/>gaps{}<br/>gap_percentages{}"]
```

**Sources:** [webui/app.py:125-207](), [webui/prediction_results/prediction_20250826_163800.json:1-162]()

### Top-Level Metadata

```json
{
  "timestamp": "2025-08-26T16:38:00.302387",
  "file_path": "/path/to/data.feather",
  "prediction_type": "Kronos model prediction (within selected window...)",
  "prediction_params": {
    "lookback": 400,
    "pred_len": 120,
    "temperature": 1.0,
    "top_p": 0.9,
    "sample_count": 1,
    "start_date": "2025-08-02T13:24"
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | string | ISO 8601 timestamp when prediction was generated. |
| `file_path` | string | Full path to input data file. |
| `prediction_type` | string | Description of prediction mode and window. |
| `prediction_params` | object | All parameters used for prediction. |

**Sources:** [webui/app.py:138-142](), [webui/prediction_results/prediction_20250826_163800.json:2-12]()

### Input Data Summary

The `input_data_summary` section provides statistics about the input data used for prediction:

```json
{
  "input_data_summary": {
    "rows": 400,
    "columns": ["open", "high", "low", "close", "volume"],
    "price_range": {
      "open": {"min": 112046.9, "max": 114231.95},
      "high": {"min": 112200.0, "max": 114260.31},
      "low": {"min": 111920.0, "max": 114085.61},
      "close": {"min": 112046.9, "max": 114231.95}
    },
    "last_values": {
      "open": 113769.56,
      "high": 113852.6,
      "low": 113731.29,
      "close": 113818.87
    }
  }
}
```

| Field | Description |
|-------|-------------|
| `rows` | Number of input data points (lookback window size). |
| `columns` | List of data columns used. |
| `price_range` | Min/max values for each OHLC field. |
| `last_values` | Final OHLC values from input window (prediction starting point). |

**Sources:** [webui/app.py:143-158](), [webui/prediction_results/prediction_20250826_163800.json:13-46]()

## Continuity Analysis

When actual data is available for comparison, the system calculates continuity metrics that measure the gap between the last predicted value and the first actual value. This is useful for assessing prediction quality and detecting discontinuities.

### Continuity Structure

```json
{
  "analysis": {
    "continuity": {
      "last_prediction": {
        "open": 113381.140625,
        "high": 113437.6171875,
        "low": 113326.859375,
        "close": 113379.7890625
      },
      "first_actual": {
        "open": 113818.86,
        "high": 113818.87,
        "low": 113720.0,
        "close": 113778.65
      },
      "gaps": {
        "open_gap": 437.72,
        "high_gap": 381.25,
        "low_gap": 393.14,
        "close_gap": 398.86
      },
      "gap_percentages": {
        "open_gap_pct": 0.385,
        "high_gap_pct": 0.335,
        "low_gap_pct": 0.346,
        "close_gap_pct": 0.350
      }
    }
  }
}
```

### Gap Calculation Logic

```mermaid
graph LR
    LastPred["Last Prediction<br/>(t=lookback)"]
    FirstActual["First Actual<br/>(t=lookback+1)"]
    
    LastPred --> AbsGap["Absolute Gap<br/>abs(pred - actual)"]
    LastPred --> PctGap["Percentage Gap<br/>(gap / actual) × 100"]
    FirstActual --> AbsGap
    FirstActual --> PctGap
    
    AbsGap --> GapFields["open_gap<br/>high_gap<br/>low_gap<br/>close_gap"]
    PctGap --> PctFields["open_gap_pct<br/>high_gap_pct<br/>low_gap_pct<br/>close_gap_pct"]
```

The continuity analysis is calculated as:

```
gap = |predicted_value - actual_value|
gap_percentage = (gap / actual_value) × 100
```

For each of the four OHLC fields separately.

**Sources:** [webui/app.py:165-196]()

## Data Flow Diagram

The following diagram illustrates how the `webui/app.py` Flask server processes a prediction request and generates the output format.

```mermaid
graph TB
    PredictEndpoint["/api/predict endpoint<br/>(webui/app.py:404)"]
    
    LoadData["load_data_file()<br/>Parse CSV/Feather"]
    PredictorPredict["predictor.predict()<br/>Generate predictions"]
    PrepareResults["Prepare Results<br/>(lines 581-591)"]
    SaveResults["save_prediction_results()<br/>(lines 125-207)"]
    ResponseJSON["API Response JSON"]
    
    PredictEndpoint --> LoadData
    LoadData --> PredictorPredict
    PredictorPredict --> PrepareResults
    PrepareResults --> SaveResults
    PrepareResults --> ResponseJSON
    
    SaveResults --> JSONFile["prediction_YYYYMMDD_HHMMSS.json<br/>in webui/prediction_results/"]
    
    PrepareResults --> PredArray["prediction_results[]<br/>timestamp, OHLCV"]
    PrepareResults --> ActualArray["actual_data[]<br/>timestamp, OHLCV"]
    PrepareResults --> ChartData["Plotly chart JSON"]
    
    SaveResults --> Metadata["Metadata section"]
    SaveResults --> InputSummary["input_data_summary"]
    SaveResults --> Analysis["analysis/continuity"]
```

**Sources:** [webui/app.py:404-624](), [webui/app.py:125-207]()

## Timestamp Handling

Timestamps in prediction results are calculated based on the input data's time frequency:

1.  **Detecting Frequency**: The system calculates the time difference between consecutive input data points.
2.  **Generating Future Timestamps**: For predictions, timestamps continue from the last input timestamp with the same frequency.

```python
# Conceptual logic used in webui/app.py
last_timestamp = df['timestamps'].iloc[-1]
time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0]
future_timestamps = pd.date_range(
    start=last_timestamp + time_diff,
    periods=pred_len,
    freq=time_diff
)
```

3.  **Custom Time Windows**: When a `start_date` is specified in the request, timestamps are calculated relative to the selected window rather than the entire dataset.

**Sources:** [webui/app.py:550-577](), [webui/prediction_results/prediction_20250826_163800.json:49-58]()

## File Storage and Organization

Prediction result files are stored in the `webui/prediction_results/` directory with the following characteristics:

| Aspect | Details |
|--------|---------|
| **Location** | `webui/prediction_results/` relative to web UI root. |
| **Naming** | `prediction_YYYYMMDD_HHMMSS.json`. |
| **Format** | JSON with 2-space indentation, UTF-8 encoding. |
| **Auto-creation** | Directory is created automatically if it doesn't exist. |
| **Persistence** | Files are never automatically deleted by the system. |

The filename timestamp corresponds to when the prediction was generated, not the timestamp of the predicted data. This allows multiple predictions on the same dataset to be distinguished.

**Sources:** [webui/app.py:127-135](), [webui/prediction_results/prediction_20250826_163800.json:2]()

## Usage Examples

### Reading a Saved Prediction File

```python
import json

# Example loading a saved result from webui/prediction_results/
with open('webui/prediction_results/prediction_20250826_163800.json', 'r') as f:
    result = json.load(f)

# Access prediction parameters
lookback = result['prediction_params']['lookback']
temperature = result['prediction_params']['temperature']

# Access predicted values
for pred in result['prediction_results']:
    print(f"{pred['timestamp']}: Close={pred['close']}")

# Check continuity metrics
if 'analysis' in result and 'continuity' in result['analysis']:
    gaps = result['analysis']['continuity']['gaps']
    print(f"Close gap: {gaps['close_gap']}")
```

### Parsing API Response

```javascript
// Frontend JavaScript example for interacting with webui/app.py
fetch('/api/predict', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        file_path: '/path/to/data.csv',
        lookback: 400,
        pred_len: 120
    })
})
.then(response => response.json())
.then(data => {
    if (data.success) {
        // Render chart using Plotly
        Plotly.newPlot('chart-div', JSON.parse(data.chart));
        
        // Process predictions
        data.prediction_results.forEach(pred => {
            console.log(`${pred.timestamp}: ${pred.close}`);
        });
        
        // Compare with actuals if available
        if (data.has_comparison) {
            console.log("Comparison data available for validation");
        }
    }
});
```

**Sources:** [webui/app.py:404-624](), [webui/prediction_results/prediction_20250826_163800.json:1-12]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [examples/prediction_cn_markets_day.py](examples/prediction_cn_markets_day.py)
- [examples/prediction_example.py](examples/prediction_example.py)

</details>



This page provides an overview of practical examples and tutorials for using Kronos across different scenarios: from basic inference with pre-trained models to fine-tuning on custom datasets and production deployment. The examples demonstrate complete workflows including data preparation, model configuration, prediction generation, and performance evaluation.

## Tutorial Categories

Kronos examples are organized into several main categories:

| Category | Purpose | Key Examples |
|----------|---------|--------------|
| **Batch Prediction** | Efficient parallel prediction on multiple time series | [examples/prediction_batch_example.py:67-72]() |
| **Fine-tuning on Custom Data** | Adapting models to proprietary datasets via CSV pipeline | `finetune_csv/train_sequential.py` |
| **A-Share Market Prediction** | Working with Chinese market data using Qlib or AKShare | [examples/prediction_cn_markets_day.py:22-32]() |
| **Financial Data Handling** | Best practices for timestamps, normalization, and features | [examples/prediction_example.py:48-69]() |
| **Market Analysis Tools** | Multi-dimensional factor analysis and GUI interfaces | `prediction_new_GUI.py`, `run_backtest_kronos.py` |

Each category is covered in detail in the corresponding subsection of this chapter.

**Sources:** [README.md:85-150](), [examples/prediction_batch_example.py:1-72](), [examples/prediction_cn_markets_day.py:1-32]()

## Common Workflow Patterns

All Kronos prediction workflows follow a consistent architecture, regardless of the specific use case:

**Workflow Diagram: End-to-End Prediction Pipeline**

```mermaid
graph TD
    A["Load Pre-trained Models<br/>from Hugging Face"] --> B["Instantiate KronosPredictor"]
    B --> C["Prepare Input Data<br/>OHLCV + Timestamps"]
    C --> D["Generate Predictions<br/>Auto-regressive Inference"]
    D --> E["Post-process Results<br/>Denormalization / Price Limits"]
    E --> F["Evaluate/Visualize"]
    
    subgraph "Core Code Entities"
        G["KronosTokenizer.from_pretrained()"]
        H["Kronos.from_pretrained()"]
        I["KronosPredictor()"]
        J["predictor.predict() / predict_batch()"]
        K["apply_price_limits() / plot_result()"]
    end
    
    A --> G
    A --> H
    B --> I
    D --> J
    E --> K
```

**Sources:** [examples/prediction_example.py:41-69](), [examples/prediction_cn_markets_day.py:118-140](), [examples/prediction_batch_example.py:41-72]()

## Model Zoo and Pre-trained Models

Kronos provides four pre-trained model sizes, all available on Hugging Face Hub:

| Model Name | Parameters | Context Length | Tokenizer | Hugging Face Path |
|------------|------------|----------------|-----------|-------------------|
| `Kronos-mini` | 4.1M | 2048 | `Kronos-Tokenizer-2k` | `NeoQuasar/Kronos-mini` |
| `Kronos-small` | 24.7M | 512 | `Kronos-Tokenizer-base` | `NeoQuasar/Kronos-small` |
| `Kronos-base` | 102.3M | 512 | `Kronos-Tokenizer-base` | `NeoQuasar/Kronos-base` |
| `Kronos-large` | 499.2M | 512 | `Kronos-Tokenizer-base` | Not publicly available |

**Model Loading Pattern**

All examples use the same pattern to load models and instantiate the predictor:

```mermaid
graph LR
    A["KronosTokenizer.from_pretrained<br/>'NeoQuasar/Kronos-Tokenizer-base'"] --> C["KronosPredictor<br/>model, tokenizer, device, max_context"]
    B["Kronos.from_pretrained<br/>'NeoQuasar/Kronos-small'"] --> C
    C --> D["predict() or predict_batch()"]
```

The `max_context` parameter should match the model's context length specification (typically 512 for small/base models).

**Sources:** [README.md:74-82](), [examples/prediction_example.py:41-46](), [examples/prediction_batch_example.py:42-46]()

## Inference Modes

Kronos supports two primary inference modes for different use cases:

**Inference Mode Comparison**

```mermaid
graph TD
    subgraph "Single Series Prediction"
        A1["predictor.predict()"] --> A2["Input: 1 DataFrame"]
        A2 --> A3["Output: 1 DataFrame"]
        A3 --> A4["Use Case: Interactive forecasting"]
    end
    
    subgraph "Batch Prediction"
        B1["predictor.predict_batch()"] --> B2["Input: List of DataFrames"]
        B2 --> B3["GPU Parallel Processing"]
        B3 --> B4["Output: List of DataFrames"]
        B4 --> B5["Use Case: Large-scale backtesting"]
    end
```

### Single Prediction: `predictor.predict()`

Used for forecasting a single time series. Accepts these key parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `df` | pandas.DataFrame | Yes | Historical OHLCV data with columns `['open', 'high', 'low', 'close']`. [examples/prediction_example.py:55]() |
| `x_timestamp` | pandas.Series | Yes | Timestamps corresponding to historical data [examples/prediction_example.py:56]() |
| `y_timestamp` | pandas.Series | Yes | Future timestamps to predict [examples/prediction_example.py:57]() |
| `pred_len` | int | Yes | Number of future steps to forecast [examples/prediction_example.py:53]() |
| `T` | float | No | Temperature for sampling (default: 1.0) [examples/prediction_example.py:65]() |
| `top_p` | float | No | Nucleus sampling probability (default: 0.9) [examples/prediction_example.py:66]() |
| `sample_count` | int | No | Number of samples to generate and average (default: 1) [examples/prediction_example.py:67]() |

### Batch Prediction: `predictor.predict_batch()`

Used for parallel prediction on multiple time series. Requires:
- All series must have the same `lookback` length.
- All series must have the same `pred_len`.
- Input is provided as lists: `df_list`, `x_timestamp_list`, `y_timestamp_list`.
- Returns a list of prediction DataFrames in the same order.

**Sources:** [examples/prediction_example.py:52-69](), [examples/prediction_batch_example.py:67-72]()

## Data Requirements and Formats

### Required Data Format

All prediction methods expect pandas DataFrames with specific column structure:

**Mandatory Columns:**
- `open`, `high`, `low`, `close`: Standard price data.
- `volume`, `amount`: Trading activity (amount is auto-calculated if missing in some scripts). [examples/prediction_cn_markets_day.py:101-103]()

**Timestamps:**
- Must be provided separately as `x_timestamp` (historical) and `y_timestamp` (future).
- Should be pandas Series with datetime-like values.
- Typically parsed using `pd.to_datetime()`. [examples/prediction_example.py:50]()

### Data Preparation Workflow

**Data Loading and Windowing Process**

```mermaid
graph TD
    A["Raw CSV or AKShare<br/>ak.stock_zh_a_hist"] --> B["pd.read_csv() / fetch"]
    B --> C["Parse Timestamps<br/>pd.to_datetime()"]
    C --> D["Define Windows<br/>lookback=400, pred_len=120"]
    D --> E["Slice Historical Data<br/>x_df = df.iloc[-LOOKBACK:]"]
    E --> F["Slice Timestamps<br/>x_timestamp = df.iloc[-LOOKBACK:]['date']"]
    F --> G["Define Future Timestamps<br/>pd.bdate_range()"]
    G --> H["Call predictor.predict()"]
```

**Example Code Pattern:**

```python
# Load and parse data
df = pd.read_csv("./data/XSHG_5min_600977.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

# Define windows
lookback = 400
pred_len = 120

# Prepare inputs
x_df = df.loc[:lookback-1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
x_timestamp = df.loc[:lookback-1, 'timestamps']
y_timestamp = df.loc[lookback:lookback+pred_len-1, 'timestamps']
```

**Sources:** [examples/prediction_example.py:49-57](), [examples/prediction_cn_markets_day.py:112-116]()

## Market-Specific Logic

### A-Share Price Limits
For Chinese markets, the `apply_price_limits` function in `prediction_cn_markets_day.py` demonstrates how to clip predicted prices to a ±10% range relative to the previous close to maintain realistic forecasts.

**Sources:** [examples/prediction_cn_markets_day.py:118-140]()

## Visualization Patterns

Both examples include custom plotting functions that align predicted data with ground truth:

- `plot_prediction`: Standard comparison of Price and Volume. [examples/prediction_example.py:8-38]()
- `plot_result`: Historical vs Predicted line chart. [examples/prediction_cn_markets_day.py:143-157]()

## Summary of Tutorials

- **[Batch Prediction Tutorial](#6.1)**: Efficiently run inference on multiple symbols.
- **[Fine-tuning on Custom Data](#6.2)**: Adapt Kronos to your own CSV datasets.
- **[A-Share Market Prediction](#6.3)**: Use AKShare and price-limit logic for Chinese stocks.
- **[Working with Financial Data](#6.4)**: Handling OHLCV, volumes, and business day calendars.
- **[AKShare Integration and Market Analysis](#6.5)**: Advanced analysis using `EnhancedMarketFactorAnalyzer` and GUI tools.

**Sources:** [examples/prediction_batch_example.py:58-72](), [examples/prediction_cn_markets_day.py:159-198]()

---

# Page: Batch Prediction Tutorial

# Batch Prediction Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [examples/prediction_example.py](examples/prediction_example.py)

</details>



This tutorial demonstrates how to efficiently predict multiple time series simultaneously using the `predict_batch` method of `KronosPredictor`. Batch prediction leverages GPU parallelism to process multiple financial instruments or time windows in parallel, significantly improving throughput compared to sequential predictions.

For single time series prediction, see [Basic Usage](#2.2). For fine-tuning workflows with batch data processing, see [Fine-tuning on Custom Data](#6.2).

---

## Overview

The `KronosPredictor.predict_batch` method enables parallel inference on multiple time series datasets. This is particularly useful when:

- Forecasting multiple financial instruments simultaneously (e.g., portfolio-level predictions)
- Processing sliding windows across a long time series
- Generating predictions for backtesting scenarios with multiple test periods
- Conducting ensemble forecasts across different initialization points

The method automatically handles normalization and denormalization for each series independently while batching the actual model inference for computational efficiency.

**Sources:** [README.md:95-101](), [examples/prediction_batch_example.py:67-72]()

---

## Batch Prediction Data Flow

```mermaid
graph TB
    subgraph Input["Input Preparation"]
        DFList["df_list: List[pd.DataFrame]<br/>N time series<br/>[open, high, low, close, volume, amount]"]
        XTSList["x_timestamp_list: List[pd.Series]<br/>Historical timestamps for each series"]
        YTSList["y_timestamp_list: List[pd.Series]<br/>Future timestamps for each series"]
    end
    
    subgraph Preprocessing["KronosPredictor Preprocessing"]
        Validate["Validation<br/>Check lengths, columns<br/>Ensure batch consistency"]
        Normalize["Per-Series Normalization<br/>compute_norm_params()<br/>normalize_data()"]
        Batch["Batch Tensor Creation<br/>Stack N series<br/>Shape: [N, lookback, features]"]
    end
    
    subgraph Inference["Model Inference Pipeline"]
        Encode["KronosTokenizer.encode()<br/>Continuous -> Discrete tokens<br/>Batched encoding"]
        Generate["Kronos.generate()<br/>Autoregressive prediction<br/>s1_bits -> s2_bits"]
        Decode["KronosTokenizer.decode()<br/>Discrete tokens -> Continuous<br/>Batched decoding"]
    end
    
    subgraph Postprocessing["Output Processing"]
        Denorm["Per-Series Denormalization<br/>Restore original scale<br/>Using stored norm params"]
        Split["Split Batch Results<br/>Separate N predictions"]
        DFOut["Output: List[pd.DataFrame]<br/>N prediction DataFrames<br/>Indexed by y_timestamp"]
    end
    
    DFList --> Validate
    XTSList --> Validate
    YTSList --> Validate
    
    Validate --> Normalize
    Normalize --> Batch
    
    Batch --> Encode
    Encode --> Generate
    Generate --> Decode
    
    Decode --> Denorm
    Denorm --> Split
    Split --> DFOut
```

**Sources:** [examples/prediction_batch_example.py:41-73](), [README.md:126-153]()

---

## Requirements and Constraints

The `predict_batch` method enforces several consistency requirements across all input series:

| Requirement | Description | Rationale |
|------------|-------------|-----------|
| **Uniform Lookback Length** | All DataFrames in `df_list` must have identical row counts | Enables efficient batched tensor operations |
| **Uniform Prediction Length** | All series must use the same `pred_len` parameter | Single autoregressive generation loop for entire batch |
| **Required Columns** | Each DataFrame must contain `['open', 'high', 'low', 'close']` | Core OHLCV data for tokenization |
| **Optional Columns** | `volume` and `amount` are optional | Enhanced features if available |
| **Timestamp Consistency** | Each timestamp list must match its corresponding DataFrame length | Ensures proper temporal alignment |

**Important:** The `max_context` parameter (512 for `Kronos-small` and `Kronos-base`, 2048 for `Kronos-mini`) applies to each series individually. The `KronosPredictor` will automatically handle truncation for longer contexts.

**Sources:** [README.md:99-101](), [examples/prediction_batch_example.py:58-65]()

---

## Step-by-Step Tutorial

### Step 1: Load Model and Tokenizer

First, instantiate the core components. The tokenizer and model are loaded once and shared across all series in the batch.

```python
from model import Kronos, KronosTokenizer, KronosPredictor

# Load pre-trained models from Hugging Face or local paths
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")

# Create predictor with GPU acceleration
predictor = KronosPredictor(
    model=model, 
    tokenizer=tokenizer, 
    device="cuda:0", 
    max_context=512
)
```

**Key Classes:**
- `KronosTokenizer`: Handles continuous-to-discrete encoding and decoding.
- `Kronos`: Autoregressive transformer model for token sequence generation.
- `KronosPredictor`: High-level API wrapper managing data flow and normalization.

**Sources:** [examples/prediction_batch_example.py:42-46](), [README.md:108-122]()

---

### Step 2: Prepare Multiple Datasets

Construct lists of DataFrames and timestamps. Each list index corresponds to one time series in the batch.

```python
import pandas as pd

# Load raw data
df = pd.read_csv("./data/XSHG_5min_600977.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

# Configuration
lookback = 400  # Historical context length
pred_len = 120  # Future prediction length

# Prepare batch: 5 sliding windows from the same time series
dfs = []
xtsp = []
ytsp = []

for i in range(5):
    # Extract sliding window
    start_idx = i * 400
    end_idx = start_idx + lookback
    
    # Historical data
    idf = df.loc[start_idx:end_idx-1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
    i_x_timestamp = df.loc[start_idx:end_idx-1, 'timestamps']
    
    # Future timestamps
    i_y_timestamp = df.loc[end_idx:end_idx+pred_len-1, 'timestamps']
    
    dfs.append(idf)
    xtsp.append(i_x_timestamp)
    ytsp.append(i_y_timestamp)
```

**Data Structure:**
- `dfs`: Each element is a DataFrame with shape `[lookback, 6]` containing OHLCV+amount.
- `xtsp`: Historical timestamp Series for alignment.
- `ytsp`: Future timestamp Series to index predictions.

**Sources:** [examples/prediction_batch_example.py:49-65]()

---

### Step 3: Execute Batch Prediction

Call `predict_batch` with the prepared lists. The method returns predictions in the same order as inputs.

```python
# Generate batch predictions
pred_df_list = predictor.predict_batch(
    df_list=dfs,
    x_timestamp_list=xtsp,
    y_timestamp_list=ytsp,
    pred_len=pred_len
)

# Process results
for i, pred_df in enumerate(pred_df_list):
    print(f"\n=== Predictions for Series {i} ===")
    print(pred_df.head())
```

**Method Signature (Conceptual):**
```python
def predict_batch(
    df_list: List[pd.DataFrame],
    x_timestamp_list: List[pd.Series],
    y_timestamp_list: List[pd.Series],
    pred_len: int,
    **kwargs # T, top_p, sample_count, etc.
) -> List[pd.DataFrame]
```

**Sources:** [examples/prediction_batch_example.py:67-72]()

---

## Batch Prediction Architecture

```mermaid
graph TB
    subgraph API["KronosPredictor.predict_batch"]
        Entry["predict_batch()<br/>df_list, x_timestamp_list,<br/>y_timestamp_list, pred_len"]
        Validate["Internal Validation<br/>Check consistency:<br/>- Same lookback length<br/>- Same feature columns"]
        Loop["Per-series Normalization<br/>- compute_norm_params()<br/>- normalize_data()<br/>Store params for denormalization"]
        Stack["torch.stack()<br/>Create batched tensor<br/>Shape: [N, lookback, 6]"]
    end
    
    subgraph TokenizerModel["KronosTokenizer"]
        Encoder["encode(batch_tensor)<br/>Encoder blocks<br/>-> BSQuantizer<br/>-> Binary codes"]
        Codebook["BSQuantizer<br/>Binary Spherical Quantization"]
    end
    
    subgraph AutoregressiveModel["Kronos Model"]
        Generate["generate()<br/>Autoregressive loop<br/>s1_bits conditioning s2_bits"]
        HierEmbed["HierarchicalEmbedding<br/>Fuse s1 + s2 tokens"]
        TransLayers["Transformer Layers<br/>RoPE attention<br/>DependencyAwareLayer"]
    end
    
    subgraph Decoding["Token Decoding"]
        DecodeTokens["decode(predicted_tokens)<br/>Decoder blocks<br/>-> Continuous values"]
    end
    
    subgraph OutputProc["Output Processing"]
        Denorm["Per-series Denormalization<br/>- denormalize(pred[i], params[i])<br/>- Create DataFrame"]
        Return["Return List[pd.DataFrame]<br/>N prediction results"]
    end
    
    Entry --> Validate
    Validate --> Loop
    Loop --> Stack
    Stack --> Encoder
    Encoder --> Codebook
    Codebook --> Generate
    Generate --> HierEmbed
    HierEmbed --> TransLayers
    TransLayers --> DecodeTokens
    DecodeTokens --> Denorm
    Denorm --> Return
```

**Sources:** [README.md:61-63](), [examples/prediction_batch_example.py:67-72]()

---

## Complete Example Walkthrough

The following example demonstrates batch prediction with visualization. This code processes five overlapping sliding windows from the same time series.

### Code Structure

`examples/prediction_batch_example.py` contains a complete runnable example:

1. **Lines 1-5:** Import dependencies including `KronosPredictor`. [examples/prediction_batch_example.py:1-5]()
2. **Lines 8-38:** Define `plot_prediction()` helper function for visualization. [examples/prediction_batch_example.py:8-38]()
3. **Lines 41-46:** Load tokenizer and model, instantiate predictor. [examples/prediction_batch_example.py:41-46]()
4. **Lines 48-65:** Prepare batch data with 5 sliding windows. [examples/prediction_batch_example.py:48-65]()
5. **Lines 67-72:** Execute `predict_batch` and obtain results. [examples/prediction_batch_example.py:67-72]()

### Data Preparation Pattern

The example uses a sliding window approach to create multiple prediction scenarios:

```python
for i in range(5):
    # Offset by 400 steps for each window
    start_idx = i * 400
    
    # Extract lookback window
    idf = df.loc[start_idx:(start_idx+lookback-1), ['open', 'high', 'low', 'close', 'volume', 'amount']]
    i_x_timestamp = df.loc[start_idx:(start_idx+lookback-1), 'timestamps']
    
    # Define future prediction window
    i_y_timestamp = df.loc[(start_idx+lookback):(start_idx+lookback+pred_len-1), 'timestamps']
    
    # Append to batch lists
    dfs.append(idf)
    xtsp.append(i_x_timestamp)
    ytsp.append(i_y_timestamp)
```

**Sources:** [examples/prediction_batch_example.py:58-65]()

---

## Performance Considerations

### Computational Efficiency

Batch prediction provides significant speedup by:

1. **Parallel GPU Processing:** All series are processed simultaneously on the GPU, amortizing kernel launch overhead.
2. **Shared Model Weights:** The model and tokenizer are loaded once, reducing memory footprint.
3. **Optimized Normalization:** While normalization is per-series (independent statistics), the operations are vectorized during batch preparation.

### Memory Management

Batch size impacts GPU memory usage. For `Kronos-base` (102M params), a batch size of 32-64 is typically suitable for 16GB-24GB GPUs depending on the `lookback` length.

**Recommendations:**
- For `Kronos-base` on 16GB GPU: Batch size up to 32 series with `lookback=512`.
- For `Kronos-small` on 8GB GPU: Batch size up to 64 series with `lookback=512`.
- Monitor GPU memory and adjust batch size accordingly.

**Sources:** [README.md:77-82](), [README.md:99-101]()

---

## Troubleshooting

### Error: "All DataFrames must have the same length"

**Cause:** Input series in `df_list` have different lookback lengths.
**Solution:** Ensure all DataFrames in `df_list` have identical row counts to allow stacking into a single tensor.

### Warning: "Context truncated"

**Cause:** Lookback length exceeds `max_context` (512 for base/small models).
**Solution:** The `KronosPredictor` will automatically truncate the input to the last 512 steps. For longer context, use `Kronos-mini` which supports up to 2048 steps.

**Sources:** [README.md:99-101](), [README.md:77-82]()

---

## Summary

The `predict_batch` method provides an efficient interface for multi-series forecasting by:

1. **Enforcing Consistency:** Validates uniform lookback and prediction lengths across the batch.
2. **Independent Normalization:** Each series is normalized and denormalized using its own statistics.
3. **Parallel Inference:** Leverages GPU batching for computational efficiency.

**Sources:** [examples/prediction_batch_example.py:1-73]()

---

# Page: Fine-tuning on Custom Data

# Fine-tuning on Custom Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)
- [finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_073929.png](finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_073929.png)
- [finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_073944.png](finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_073944.png)
- [finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_074012.png](finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_074012.png)
- [finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_074042.png](finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_074042.png)
- [finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_074251.png](finetune_csv/examples/HK_ali_09988_kline_5min_all_historical_20250919_074251.png)

</details>



This tutorial provides an end-to-end guide for fine-tuning Kronos models on custom CSV datasets. We use Alibaba HK stock data (09988) as a demonstration case, but the workflow applies to any financial time series. The tutorial covers data preparation, configuration, training execution, and prediction generation.

## Prerequisites

Before starting, ensure you have:

- **Python environment** with Kronos dependencies installed.
- **GPU access** recommended for faster training (CPU training supported but slower).
- **Custom CSV data** in OHLCV format with timestamps.
- **Pre-trained models** from Hugging Face (automatically downloaded).

## Step 1: Data Preparation

### Required CSV Format

Your CSV file must contain these columns:

| Column | Type | Description | Can be Zero? |
|--------|------|-------------|--------------|
| `timestamps` | DateTime | Timestamp for each data point | No |
| `open` | Float | Opening price | No |
| `high` | Float | Highest price | No |
| `low` | Float | Lowest price | No |
| `close` | Float | Closing price | No |
| `volume` | Float | Trading volume | Yes |
| `amount` | Float | Trading amount | Yes |

**Note:** Volume and amount can be zero if not available, but all columns must be present. [finetune_csv/README.md:8-19]()

**Sources:** [finetune_csv/README.md:8-19]()

### Example Dataset Structure

We use Alibaba HK stock (code 09988) 5-minute candles as the demonstration dataset. [finetune_csv/README.md:21-29]()

```
timestamps,open,close,high,low,volume,amount
2019/11/26 9:35,182.45215,184.45215,184.95215,182.45215,15136000,0
2019/11/26 9:40,184.35215,183.85215,184.55215,183.45215,4433300,0
2019/11/26 9:45,183.85215,183.35215,183.95215,182.95215,3070900,0
```

**Sources:** [finetune_csv/README.md:21-29]()

### Data Validation

The training scripts automatically perform validation:

**Data Flow: CSV to Training Ready**
```mermaid
graph LR
    subgraph "Data Validation Pipeline"
        CSVFile["Custom CSV File"]
        
        CSVFile --> ColCheck["Column Name Validation"]
        ColCheck --> TypeCheck["Data Type Checking"]
        TypeCheck --> NaNCheck["Missing Value Detection"]
        NaNCheck --> TimeCheck["Timestamp Ordering"]
        TimeCheck --> RangeCheck["Value Range Validation"]
        RangeCheck --> Ready["Ready for Training"]
    end
    
    ColCheck -.fails.-> Error1["Error: Missing columns"]
    TypeCheck -.fails.-> Error2["Error: Invalid types"]
    NaNCheck -.fails.-> Error3["Error: NaN detected"]
    TimeCheck -.fails.-> Error4["Error: Unsorted timestamps"]
    RangeCheck -.fails.-> Error5["Warning: Unusual values"]
```

**Sources:** [finetune_csv/README.md:6-29]()

## Step 2: Configuration Setup

### Creating Your Configuration File

Create a YAML configuration file specifying data paths and training parameters. Use `configs/config_ali09988_candle-5min.yaml` as a reference. [finetune_csv/README.md:32-48]()

**Configuration File Structure**
```mermaid
graph TB
    subgraph "YAML Configuration File"
        ConfigFile["configs/config_ali09988_candle-5min.yaml"]
        
        ConfigFile --> DataSection["data:"]
        ConfigFile --> TokenizerSection["tokenizer_training:"]
        ConfigFile --> BasemodelSection["basemodel_training:"]
        ConfigFile --> SaveSection["save_paths:"]
    end
    
    subgraph "Data Configuration"
        DataSection --> DataPath["data_path:<br/>path/to/your/data.csv"]
        DataSection --> LookbackWin["lookback_window: 512<br/>(input context length)"]
        DataSection --> PredictWin["predict_window: 48<br/>(forecast horizon)"]
        DataSection --> MaxCtx["max_context: 512<br/>(model max)"]
    end
    
    subgraph "Tokenizer Training Settings"
        TokenizerSection --> TokPretrained["pretrained_model:<br/>Kronos-Tokenizer-base"]
        TokenizerSection --> TokEpochs["epochs: 30"]
        TokenizerSection --> TokLR["learning_rate: 0.0002"]
        TokenizerSection --> TokBatch["batch_size: 32"]
    end
    
    subgraph "Basemodel Training Settings"
        BasemodelSection --> BasePretrained["pretrained_model:<br/>Kronos-base"]
        BasemodelSection --> BaseEpochs["epochs: 20"]
        BasemodelSection --> BaseLR["learning_rate: 0.000001"]
        BasemodelSection --> BaseBatch["batch_size: 16"]
    end
    
    subgraph "Output Paths"
        SaveSection --> BaseSavePath["base_save_path:<br/>./experiments/"]
        SaveSection --> ExpName["exp_name:<br/>alibaba_5min"]
    end
```

**Sources:** [finetune_csv/README.md:32-48]()

### Key Parameter Explanations

| Parameter | Purpose | Recommended Value | Notes |
|-----------|---------|-------------------|-------|
| `lookback_window` | Historical context size | 512 | Must ≤ max_context. [finetune_csv/README.md:41]() |
| `predict_window` | Forecast horizon | 48 | Depends on use case. [finetune_csv/README.md:42]() |
| `tokenizer epochs` | Domain adaptation | 30 | Adaptation of BSQuantizer. [finetune_csv/README.md:48]() |
| `basemodel epochs` | Fine-tuning predictor | 20 | Fine-tunes Transformer weights. [finetune_csv/README.md:48]() |

**Sources:** [finetune_csv/README.md:35-48]()

## Step 3: Training Execution

### Training Pipeline Overview

The training follows a two-stage process: first adapting the `KronosTokenizer` and then the `Kronos` predictor model. [finetune_csv/README.md:3]()

**Two-Stage Training Flow**
```mermaid
graph TB
    subgraph "Inputs"
        CSVData["Custom CSV Data"]
        ConfigYAML["Configuration YAML"]
    end
    
    subgraph "Stage 1: Tokenizer Fine-tuning"
        LoadTok["Load KronosTokenizer"]
        TrainTok["finetune_tokenizer.py"]
        SaveTok["Save best_model/"]
    end
    
    subgraph "Stage 2: Basemodel Fine-tuning"
        LoadFTTok["Load Fine-tuned Tokenizer"]
        LoadBase["Load Kronos Model"]
        TrainBase["finetune_base_model.py"]
        SaveBase["Save best_model/"]
    end
    
    CSVData --> TrainTok
    ConfigYAML --> TrainTok
    TrainTok --> SaveTok
    
    SaveTok --> LoadFTTok
    LoadFTTok --> TrainBase
    CSVData --> TrainBase
    ConfigYAML --> TrainBase
    TrainBase --> SaveBase
```

**Sources:** [finetune_csv/README.md:52-80]()

### Method 1: Sequential Training (Recommended)

Use `train_sequential.py` to automate the entire pipeline. [finetune_csv/README.md:52-54]()

```bash
# Complete training (tokenizer → predictor)
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml

# Skip tokenizer if already trained
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-tokenizer

# Skip predictor if only retraining tokenizer
python train_sequential.py --config configs/config_ali09988_candle-5min.yaml --skip-basemodel
```

**Sources:** [finetune_csv/README.md:52-68]()

### Method 2: Individual Component Training

Train each stage separately for more control. [finetune_csv/README.md:70-72]()

```bash
# Stage 1: Fine-tune tokenizer
python finetune_tokenizer.py --config configs/config_ali09988_candle-5min.yaml

# Stage 2: Fine-tune predictor (requires completed Stage 1)
python finetune_base_model.py --config configs/config_ali09988_candle-5min.yaml
```

**Sources:** [finetune_csv/README.md:70-80]()

### Multi-GPU Distributed Training

Accelerate training with DDP (Distributed Data Parallel) using `torchrun`. [finetune_csv/README.md:82-90]()

```bash
# Set backend (nccl for NVIDIA GPUs)
DIST_BACKEND=nccl \
torchrun --standalone --nproc_per_node=8 \
    train_sequential.py --config configs/config_ali09988_candle-5min.yaml
```

**Sources:** [finetune_csv/README.md:82-90]()

## Step 4: Monitoring and Results

### Training Outputs

The training process generates several outputs:

1.  **Model Checkpoints**:
    *   Tokenizer: `{base_save_path}/{exp_name}/tokenizer/best_model/` [finetune_csv/README.md:97]()
    *   Predictor: `{base_save_path}/{exp_name}/basemodel/best_model/` [finetune_csv/README.md:98]()
2.  **Training Logs**:
    *   Console output and detailed log files in `{base_save_path}/logs/`. [finetune_csv/README.md:100-102]()

**Sources:** [finetune_csv/README.md:92-104]()

### Visualization Results

After fine-tuning on Alibaba (HK stock) data, the model can generate forecasts as shown in the examples. [finetune_csv/README.md:105-107]()

**Prediction Samples (Alibaba 5-min K-lines)**
![Result 1](examples/HK_ali_09988_kline_5min_all_historical_20250919_073929.png)
![Result 2](examples/HK_ali_09988_kline_5min_all_historical_20250919_073944.png)
![Result 3](examples/HK_ali_09988_kline_5min_all_historical_20250919_074012.png)
![Result 4](examples/HK_ali_09988_kline_5min_all_historical_20250919_074042.png)
![Result 5](examples/HK_ali_09988_kline_5min_all_historical_20250919_074251.png)

**Sources:** [finetune_csv/README.md:105-121]()

## Step 5: Generating Predictions

### Loading Fine-tuned Models

To use your fine-tuned models for inference, point `KronosPredictor` to the saved checkpoint paths.

**Inference Pipeline with Custom Models**
```mermaid
graph LR
    subgraph "Load Fine-tuned Checkpoints"
        TokPath["tokenizer/best_model/"]
        BasePath["basemodel/best_model/"]
        
        TokPath --> LoadTok["KronosTokenizer.from_pretrained"]
        BasePath --> LoadBase["Kronos.from_pretrained"]
    end
    
    subgraph "Initialize Predictor"
        LoadTok --> InitPred["KronosPredictor"]
        LoadBase --> InitPred
    end
    
    subgraph "Prepare Input Data"
        CSVLoad["Load CSV data"]
        CSVLoad --> SelectWindow["Extract lookback_window"]
    end
    
    subgraph "Inference Process"
        InitPred --> Predict["KronosPredictor.predict"]
        SelectWindow --> Predict
        Predict --> Decode["tokenizer.decode"]
    end
    
    subgraph "Output"
        Decode --> PredDF["Prediction DataFrame"]
    end
```

**Sources:** [finetune_csv/README.md:96-104]()

### Prediction Code Example

```python
from kronos_forecaster import KronosPredictor
import pandas as pd

# Load fine-tuned models
predictor = KronosPredictor(
    model_path="experiments/my_exp/basemodel/best_model",
    tokenizer_path="experiments/my_exp/tokenizer/best_model",
    device="cuda"
)

# Load historical data
data = pd.read_csv("path/to/your/data.csv")

# Generate forecast
predictions = predictor.predict(
    data=data,
    prediction_steps=48
)

print(predictions.head())
```

**Sources:** [finetune_csv/README.md:3-4]()

---

# Page: A-Share Market Prediction

# A-Share Market Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prediction_cn_markets_day.py](examples/prediction_cn_markets_day.py)
- [finetune/qlib_test.py](finetune/qlib_test.py)

</details>



## Purpose and Scope

This document describes the end-to-end workflow for using Kronos to predict Chinese A-share market movements using the Qlib quantitative investment platform. This example demonstrates how to fine-tune Kronos models on A-share data, generate prediction signals, and evaluate performance through backtesting.

For general fine-tuning concepts, see [4. Fine-tuning Guide](). For Qlib integration details, see [4.8 Qlib Integration](). For backtesting infrastructure, see [4.9 Backtesting with Qlib]().

**Important Disclaimer**: This pipeline is a demonstration to illustrate the fine-tuning and evaluation process. It is not a production-ready quantitative trading system. A robust quantitative strategy requires more sophisticated techniques such as portfolio optimization and risk factor neutralization to achieve stable alpha.

Sources: [finetune/qlib_test.py:96-163](), [examples/prediction_cn_markets_day.py:1-22]()

## Overview

The A-share market prediction workflow integrates Kronos with [Qlib](https://github.com/microsoft/qlib), Microsoft's open-source quantitative investment platform. This example uses Qlib to:

1. Access Chinese A-share market data from multiple exchanges.
2. Preprocess and split data into train/validation/test sets.
3. Fine-tune both the tokenizer and predictor models.
4. Generate prediction signals for backtesting.
5. Evaluate performance using Qlib's backtesting framework with risk analysis.

Additionally, the project provides a standalone script `prediction_cn_markets_day.py` for direct prediction using `akshare` data without a full Qlib setup.

Sources: [finetune/qlib_test.py:1-27](), [examples/prediction_cn_markets_day.py:5-22]()

## Complete Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Preparation"
        QlibData["Qlib Data Provider<br/>qlib_data_path"]
        Config["config.py<br/>Configuration"]
        Preprocess["qlib_data_preprocess.py<br/>Feature Engineering"]
        DataSplit["Train/Val/Test Split<br/>Pickle Files"]
        
        QlibData --> Preprocess
        Config --> Preprocess
        Preprocess --> DataSplit
    end
    
    subgraph "Model Fine-tuning"
        PreTok["Pre-trained Tokenizer<br/>pretrained_tokenizer_path"]
        PreModel["Pre-trained Predictor<br/>pretrained_predictor_path"]
        TrainTok["train_tokenizer.py<br/>DDP Training"]
        TrainPred["train_predictor.py<br/>DDP Training"]
        FTTok["Finetuned Tokenizer<br/>tokenizer_save_folder_name"]
        FTPred["Finetuned Predictor<br/>predictor_save_folder_name"]
        
        DataSplit --> TrainTok
        DataSplit --> TrainPred
        PreTok --> TrainTok
        PreModel --> TrainPred
        TrainTok --> FTTok
        FTTok --> TrainPred
        TrainPred --> FTPred
    end
    
    subgraph "Inference & Evaluation"
        TestData["test_data.pkl<br/>QlibTestDataset"]
        Inference["generate_predictions()<br/>auto_regressive_inference"]
        Signals["Prediction Signals<br/>last/mean/max/min"]
        Backtest["QlibBacktest<br/>TopkDropoutStrategy"]
        Report["Performance Report<br/>Risk Analysis"]
        
        DataSplit --> TestData
        TestData --> Inference
        FTTok --> Inference
        FTPred --> Inference
        Inference --> Signals
        Signals --> Backtest
        Backtest --> Report
    end
    
    Config -.configures.-> TrainTok
    Config -.configures.-> TrainPred
    Config -.configures.-> Inference
    Config -.configures.-> Backtest
```

Sources: [finetune/qlib_test.py:28-296](), [examples/prediction_cn_markets_day.py:159-200]()

## Data Preparation with QlibTestDataset

### Dataset Class Structure

The `QlibTestDataset` class handles test data for inference by creating sliding windows over time series data for all instruments. Unlike training datasets, this implementation preserves metadata (symbol and timestamp) for mapping predictions back to the original time series.

```mermaid
graph LR
    RawData["Raw Qlib Data<br/>dict[symbol: DataFrame]"]
    Dataset["QlibTestDataset<br/>__init__()"]
    Preprocess["Preprocessing<br/>Time Features"]
    Indices["Index Building<br/>symbol, start_idx, timestamp"]
    GetItem["__getitem__()<br/>Windowed Data"]
    Normalize["Instance Normalization<br/>x_mean, x_std"]
    Output["Tensors:<br/>x, x_stamp, y_stamp<br/>Metadata:<br/>symbol, timestamp"]
    
    RawData --> Dataset
    Dataset --> Preprocess
    Preprocess --> Indices
    Indices --> GetItem
    GetItem --> Normalize
    Normalize --> Output
```

Sources: [finetune/qlib_test.py:32-90]()

### Key Features

The dataset implementation includes:

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **Sliding Windows** | Sequential windows with `lookback_window + predict_window` | [finetune/qlib_test.py:44]() |
| **Time Features** | Extracts minute, hour, weekday, day, month | [finetune/qlib_test.py:54-58]() |
| **Instance Normalization** | Per-sample mean/std normalization consistent with training | [finetune/qlib_test.py:85-87]() |
| **Clipping** | Clips normalized values to `[-clip, +clip]` range | [finetune/qlib_test.py:87]() |
| **Metadata Tracking** | Preserves symbol and timestamp for each sample | [finetune/qlib_test.py:64-65]() |

Sources: [finetune/qlib_test.py:32-90]()

## Direct Market Prediction (Akshare)

For quick analysis of specific stocks without the Qlib infrastructure, `prediction_cn_markets_day.py` provides a standalone entry point.

### Data Flow for Direct Prediction

```mermaid
graph LR
    User["User Input<br/>--symbol"]
    Akshare["ak.stock_zh_a_hist<br/>Daily K-line"]
    LoadData["load_data()<br/>Cleanup & Numeric Fix"]
    Inputs["prepare_inputs()<br/>LOOKBACK window"]
    Predictor["KronosPredictor.predict()<br/>Auto-regressive"]
    PriceLimit["apply_price_limits()<br/>±10% A-share Rule"]
    Plot["plot_result()<br/>Historical vs Predicted"]
    
    User --> Akshare
    Akshare --> LoadData
    LoadData --> Inputs
    Inputs --> Predictor
    Predictor --> PriceLimit
    PriceLimit --> Plot
```

Sources: [examples/prediction_cn_markets_day.py:48-209]()

### Price Limit Application
In the Chinese A-share market, daily price movements are typically capped at ±10%. The `apply_price_limits` function enforces this constraint on predicted sequences to ensure realistic outputs.

```python
def apply_price_limits(pred_df, last_close, limit_rate=0.1):
    # ... logic to clip open/high/low/close based on previous day close
    limit_up = last_close * (1 + limit_rate)
    limit_down = last_close * (1 - limit_rate)
    # ...
```
Sources: [examples/prediction_cn_markets_day.py:118-140]()

## Inference Pipeline

### Model Loading and Configuration

The inference pipeline begins by loading fine-tuned models from configured paths:

```mermaid
graph LR
    ConfigDict["run_config dict<br/>device, paths, params"]
    LoadFunc["load_models()<br/>KronosTokenizer<br/>Kronos"]
    TokPath["tokenizer_path<br/>finetuned_tokenizer_path"]
    ModelPath["model_path<br/>finetuned_predictor_path"]
    Models["Loaded Models<br/>.eval() mode"]
    
    ConfigDict --> LoadFunc
    TokPath --> LoadFunc
    ModelPath --> LoadFunc
    LoadFunc --> Models
```

The `load_models()` function loads both the tokenizer and predictor model onto the specified device and sets them to evaluation mode [finetune/qlib_test.py:207-213]().

Sources: [finetune/qlib_test.py:207-213](), [examples/prediction_cn_markets_day.py:160-163]()

### Signal Generation Strategy

The inference loop generates four types of prediction signals based on the forecasted close prices:

| Signal Type | Calculation | Description |
|-------------|-------------|-------------|
| **last** | `preds[:, -1, 3] - last_day_close` | Difference between last predicted close and current close |
| **mean** | `np.mean(preds[:, :, 3], axis=1) - last_day_close` | Average predicted close minus current close |
| **max** | `np.max(preds[:, :, 3], axis=1) - last_day_close` | Maximum predicted close minus current close |
| **min** | `np.min(preds[:, :, 3], axis=1) - last_day_close` | Minimum predicted close minus current close |

Sources: [finetune/qlib_test.py:266-286]()

## Backtesting with QlibBacktest

### Backtest Class Architecture

The `QlibBacktest` class wraps Qlib's backtesting infrastructure to evaluate prediction signals using realistic trading simulations:

```mermaid
graph TB
    Config["Config<br/>Backtest Parameters"]
    QlibInit["initialize_qlib()<br/>provider_uri, region"]
    Signals["signal_series<br/>MultiIndex DataFrame"]
    Strategy["TopkDropoutStrategy<br/>topk, n_drop, hold_thresh"]
    Executor["SimulatorExecutor<br/>exchange_kwargs"]
    BacktestFunc["qlib.backtest()<br/>strategy, executor"]
    Portfolio["portfolio_metric_dict<br/>Returns, Costs"]
    RiskAnalysis["risk_analysis()<br/>Sharpe, Drawdown"]
    Report["Performance Report<br/>DataFrame"]
    
    Config --> QlibInit
    Signals --> Strategy
    Config --> Strategy
    Strategy --> BacktestFunc
    Config --> Executor
    Executor --> BacktestFunc
    BacktestFunc --> Portfolio
    Portfolio --> RiskAnalysis
    RiskAnalysis --> Report
```

Sources: [finetune/qlib_test.py:96-163]()

### Trading Simulation Parameters

The executor configuration defines realistic trading conditions for the A-share market:

```python
exchange_kwargs = {
    "freq": "day",              # Daily rebalancing
    "limit_threshold": 0.095,   # 9.5% price limit (A-share rule)
    "deal_price": "open",       # Execute at opening price
    "open_cost": 0.001,         # 0.1% opening transaction cost
    "close_cost": 0.0015,       # 0.15% closing transaction cost
    "min_cost": 5               # Minimum transaction cost (CNY)
}
```

Sources: [finetune/qlib_test.py:136-139]()

## Production Considerations

### From Demo to Real-World Trading

The A-share example is intentionally simplified. Production deployment requires additional sophistication:

| Aspect | Demo Implementation | Production Requirements |
|--------|-------------------|------------------------|
| **Signal Processing** | Raw price change predictions | Risk factor neutralization, alpha isolation |
| **Portfolio Construction** | Simple top-K selection | Optimization with constraints, position sizing |
| **Risk Management** | Basic cost modeling | Stop-loss, take-profit, exposure limits |
| **Transaction Costs** | Simplified fixed costs | Market impact modeling, slippage analysis |
| **Data Integrity** | Akshare/Qlib raw data | Real-time cleaning, handling of suspensions/delistings |

Sources: [examples/prediction_cn_markets_day.py:118-140](), [finetune/qlib_test.py:136-139]()

---

# Page: Working with Financial Data

# Working with Financial Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/get_akshare_date_2024-2025_x.py](examples/get_akshare_date_2024-2025_x.py)
- [examples/get_date_new.py](examples/get_date_new.py)
- [finetune_csv/data/HK_ali_09988_kline_5min_all.csv](finetune_csv/data/HK_ali_09988_kline_5min_all.csv)

</details>



This page documents best practices for preparing financial data for use with Kronos models, including timestamp handling, data validation, feature engineering, and format requirements. It covers both CSV-based workflows and Qlib integration approaches.

For complete fine-tuning workflows, see page 4. For prediction examples using prepared data, see page 6.

## Data Format Requirements

Kronos accepts financial K-line (candlestick) time series data in two primary formats: CSV files and Qlib data providers. Both require standardized OHLCV fields with proper temporal ordering.

### Required Columns

The minimum required columns for prediction are:

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| `open` | float | Yes | Opening price for the time period |
| `high` | float | Yes | Highest price during the period |
| `low` | float | Yes | Lowest price during the period |
| `close` | float | Yes | Closing price for the period |
| `volume` | float | Optional | Trading volume (can be omitted) |

Additional columns used in Qlib workflows or specific data fetchers:

| Column | Type | Calculation | Purpose |
|--------|------|-------------|---------|
| `vwap` | float | Market data | Volume-weighted average price |
| `vol` | float | Copy of `volume` | Standardized volume field |
| `amt` | float | `(open + high + low + close) / 4 * vol` | Transaction amount estimate |
| `amount` | float | Market data | Total transaction value |

Sources: [webui/app.py:89-91](), [webui/app.py:109-116](), [finetune/qlib_data_preprocess.py:22-23](), [finetune/qlib_data_preprocess.py:74-76](), [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-1]()

### File Format Support

```mermaid
graph LR
    subgraph "Supported Formats"
        CSV["CSV Files<br/>.csv extension"]
        Feather["Feather Files<br/>.feather extension"]
        Qlib["Qlib Provider<br/>Database backend"]
    end
    
    subgraph "Loading Functions"
        LoadCSV["pd.read_csv()"]
        LoadFeather["pd.read_feather()"]
        LoadQlib["QlibDataLoader.load()"]
    end
    
    CSV --> LoadCSV
    Feather --> LoadFeather
    Qlib --> LoadQlib
    
    LoadCSV --> Validation["load_data_file()<br/>Validation & Type Conversion"]
    LoadFeather --> Validation
    LoadQlib --> QlibProc["QlibDataPreprocessor<br/>Symbol-by-symbol processing"]
    
    Validation --> Output["DataFrame<br/>timestamps + OHLCV"]
    QlibProc --> Output
```

Sources: [webui/app.py:78-123](), [finetune/qlib_data_preprocess.py:30-83]()

## Timestamp Handling

Proper timestamp handling is critical for financial time series. Kronos expects a datetime-indexed column with consistent time intervals.

### Timestamp Column Detection

The system automatically detects and processes timestamp columns with multiple naming conventions (e.g., `timestamps`, `timestamp`, `date`, `日期`):

```mermaid
graph TD
    Input["Input DataFrame"] --> Check1{"'timestamps'<br/>column exists?"}
    Check1 -->|Yes| Convert1["pd.to_datetime(df['timestamps'])"]
    Check1 -->|No| Check2{"'timestamp'<br/>column exists?"}
    Check2 -->|Yes| Convert2["pd.to_datetime(df['timestamp'])<br/>Rename to 'timestamps'"]
    Check2 -->|No| Check3{"'date' or '日期'<br/>column exists?"}
    Check3 -->|Yes| Convert3["pd.to_datetime(df['date'])<br/>Rename to 'timestamps'"]
    Check3 -->|No| Generate["pd.date_range()<br/>Generate synthetic timestamps"]
    
    Convert1 --> Validated["Standardized<br/>'timestamps' column"]
    Convert2 --> Validated
    Convert3 --> Validated
    Generate --> Validated
```

Data fetchers like `get_stock_data_eastmoney` specifically map Chinese column names like `日期` to a datetime index for consistency.

Sources: [webui/app.py:94-103](), [examples/get_date_new.py:127-128](), [examples/get_akshare_date_2024-2025_x.py:135-136]()

### Time Frequency Detection

The `detect_timeframe()` function analyzes the dataset to determine its temporal resolution:

| Time Difference | Reported Frequency |
|-----------------|-------------------|
| < 1 minute | Seconds (e.g., "30 seconds") |
| < 1 hour | Minutes (e.g., "5 minutes") |
| < 1 day | Hours (e.g., "1 hours") |
| ≥ 1 day | Days (e.g., "1 days") |

The function samples the first 10 time intervals, calculates the average difference, and converts it to a human-readable format.

Sources: [webui/app.py:356-392]()

### Timestamp Continuity for Predictions

When generating future predictions, timestamps must maintain continuity with the input data:

```python
# Calculate prediction timestamps
last_timestamp = df['timestamps'].iloc[-1]
time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0]

future_timestamps = pd.date_range(
    start=last_timestamp + time_diff,
    periods=pred_len,
    freq=time_diff
)
```

This ensures prediction results have timestamps that logically extend the input time series without gaps or overlaps.

Sources: [webui/app.py:571-577](), [webui/app.py:244-250]()

## Data Validation and Type Conversion

Robust data validation prevents runtime errors during model inference and training.

### Column Validation

```mermaid
graph TD
    LoadFile["load_data_file(file_path)"] --> CheckCols{"All required<br/>columns present?"}
    CheckCols -->|No| Error["Return None, error message"]
    CheckCols -->|Yes| ConvertTypes["Type Conversion"]
    
    ConvertTypes --> ConvertOHLC["pd.to_numeric()<br/>open, high, low, close"]
    ConvertOHLC --> ConvertVol["pd.to_numeric(volume)<br/>if column exists"]
    ConvertVol --> ConvertAmt["pd.to_numeric(amount)<br/>if column exists"]
    
    ConvertAmt --> DropNA["df.dropna()<br/>Remove incomplete rows"]
    DropNA --> Success["Return DataFrame, None"]
    
    Error --> End["Caller handles error"]
    Success --> End
```

The validation pipeline:
1. Checks for required columns (`open`, `high`, `low`, `close`)
2. Converts all price columns to numeric type with error coercion
3. Handles optional columns (`volume`, `amount`) if present
4. Removes rows containing NaN values

Sources: [webui/app.py:88-123]()

### Type Conversion Best Practices

All numeric columns should be explicitly converted using `pd.to_numeric()` with `errors='coerce'`. This is observed both in the Web UI loading logic and in historical data fetchers like `get_stock_data_eastmoney_all_history`:

```python
# From EastMoney data fetcher
stock_data.append({
    '开盘价': float(items[1]),
    '收盘价': float(items[2]),
    '最高价': float(items[3]),
    '最低价': float(items[4]),
    '成交量': float(items[5])
})
```

Sources: [webui/app.py:106-116](), [examples/get_date_new.py:108-112]()

## Feature Engineering

Feature engineering transforms raw market data into model-ready inputs. Different workflows apply different feature calculations.

### Qlib Feature Engineering

The Qlib pipeline calculates derived features from OHLCV data:

```mermaid
graph LR
    Raw["Raw Market Data<br/>open, high, low<br/>close, volume, vwap"] --> Calc1["vol = volume"]
    Calc1 --> Calc2["amt = (O+H+L+C)/4 * vol"]
    Calc2 --> Select["Select features from<br/>config.feature_list"]
    Select --> Output["Final DataFrame"]
```

| Feature | Calculation | Interpretation |
|---------|-------------|----------------|
| `vol` | `volume` | Standardized volume column name |
| `amt` | `(open + high + low + close) / 4 * volume` | Approximate transaction amount using average price |

Sources: [finetune/qlib_data_preprocess.py:74-76]()

### Market-Specific Features

Data fetchers for the Chinese market often include additional technical indicators like:
- **振幅 (Amplitude)**: The range between high and low relative to previous close.
- **涨跌幅 (Change %)**: The percentage change in price.
- **换手率 (Turnover Rate)**: The percentage of shares traded.

Sources: [examples/get_date_new.py:114-117](), [examples/get_akshare_date_2024-2025_x.py:122-125]()

## CSV Data Loading Workflow

The Web UI provides a complete example of loading and validating CSV files for prediction.

### Loading Pipeline

```mermaid
graph TD
    Start["User selects file"] --> LoadFunc["load_data_file(file_path)"]
    LoadFunc --> DetectFormat{"File extension?"}
    
    DetectFormat -->|.csv| ReadCSV["pd.read_csv(file_path)"]
    DetectFormat -->|.feather| ReadFeather["pd.read_feather(file_path)"]
    DetectFormat -->|other| ErrorFormat["Return error:<br/>Unsupported format"]
    
    ReadCSV --> Validate["Validation Pipeline"]
    ReadFeather --> Validate
    
    Validate --> CheckRequired["Check required columns"]
    CheckRequired --> ProcessTimestamp["Process timestamp column"]
    ProcessTimestamp --> ConvertTypes["Convert to numeric types"]
    ConvertTypes --> HandleOptional["Handle optional columns"]
    HandleOptional --> RemoveNA["Remove NaN rows"]
    
    RemoveNA --> Success["Return DataFrame"]
    ErrorFormat --> End
    Success --> End
```

Sources: [webui/app.py:78-123]()

## Qlib Data Processing Pipeline

### QlibDataPreprocessor Workflow

```mermaid
graph TD
    A["Raw Market Data"] --> B["QlibDataPreprocessor.initialize_qlib()"]
    B --> C["QlibDataPreprocessor.load_qlib_data()"]
    C --> D["Symbol-by-Symbol Processing"]
    D --> E["Feature Engineering"]
    E --> F["Data Validation"]
    F --> G["QlibDataPreprocessor.prepare_dataset()"]
    G --> H["Time-based Splitting"]
    H --> I["train_data.pkl"]
    H --> J["val_data.pkl"] 
    H --> K["test_data.pkl"]
```

The `QlibDataPreprocessor` class handles the complete data preparation workflow, from raw market data to model-ready datasets.

Sources: [finetune/qlib_data_preprocess.py:14-121]()

### Buffer Windows for Temporal Context

When loading data from Qlib, the system automatically extends the time range to include buffer periods:

| Buffer | Purpose | Calculation |
|--------|---------|-------------|
| Lookback Buffer | Ensure sufficient history for first training window | `start_index - config.lookback_window` |
| Predict Buffer | Ensure sufficient future data for last training window | `end_index + config.predict_window` |

Sources: [finetune/qlib_data_preprocess.py:40-55]()

### Time-based Data Splitting

The Qlib pipeline uses strict temporal splitting to prevent data leakage by creating boolean masks based on `config.train_time_range`, `config.val_time_range`, and `config.test_time_range`.

Sources: [finetune/qlib_data_preprocess.py:89-110]()

## Data Acquisition (Market Data Fetchers)

The codebase includes specialized scripts for fetching Chinese A-share data from providers like EastMoney and AKShare.

### Market Identification

The `get_stock_market` function determines the exchange based on the stock code prefix:

| Prefix | Market | Code |
|--------|--------|------|
| 0, 2, 3 | Shenzhen (SZSE) | '0' |
| 6, 9 | Shanghai (SSE) | '1' |

Sources: [examples/get_date_new.py:10-20](), [examples/get_akshare_date_2024-2025_x.py:10-20]()

### Multi-Source Fallback

Data acquisition scripts often implement fallback logic, moving from EastMoney's API to AKShare if the primary source fails or returns malformed JSON.

```mermaid
graph TD
    Fetch["get_stock_data"] --> EastMoney["get_stock_data_eastmoney()"]
    EastMoney --> Success{Success?}
    Success -->|Yes| End["Return DataFrame"]
    Success -->|No| AKShare["get_stock_data_akshare()"]
    AKShare --> Success2{Success?}
    Success2 -->|Yes| End
    Success2 -->|No| Fail["Return None"]
```

Sources: [examples/get_date_new.py:23-210](), [examples/get_akshare_date_2024-2025_x.py:23-215]()

---

# Page: AKShare Integration and Market Analysis

# AKShare Integration and Market Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prediction_akshare_2024-2025.py](examples/prediction_akshare_2024-2025.py)
- [examples/prediction_new.py](examples/prediction_new.py)
- [examples/prediction_new_GUI.py](examples/prediction_new_GUI.py)
- [examples/run_backtest_kronos.py](examples/run_backtest_kronos.py)
- [examples/yuce/000021_comprehensive_analysis_report.json](examples/yuce/000021_comprehensive_analysis_report.json)
- [examples/yuce/historical_backtest.py](examples/yuce/historical_backtest.py)

</details>



This section documents the integration of the AKShare data library for real-time and historical financial data fetching, the `EnhancedMarketFactorAnalyzer` for multi-dimensional market sentiment analysis, and the suite of GUI and backtesting tools designed for end-user interaction and strategy validation.

## Data Fetching with AKShare

Kronos utilizes the **AKShare** library to bridge the gap between pre-trained models and live market data. The integration focuses on fetching Chinese A-share market data, standardizing it into the OHLCV format required by the `KronosPredictor`.

### Implementation Details
The `fetch_real_stock_data` function acts as the primary interface for retrieving historical K-line data. It performs automatic column mapping from Chinese headers to the internal standard:

| AKShare Original Column | Internal Standard Name |
| :--- | :--- |
| `日期` | `timestamps` |
| `开盘` | `open` |
| `收盘` | `close` |
| `最高` | `high` |
| `最低` | `low` |
| `成交量` | `volume` |

**Sources:** `[examples/prediction_new.py:38-87]()`, `[examples/prediction_akshare_2024-2025.py:44-75]()`

### Data Flow for Prediction
The following diagram illustrates the flow from AKShare data retrieval to the final Kronos prediction output.

**AKShare to Kronos Data Pipeline**
```mermaid
graph TD
    subgraph "Data Acquisition Space"
        A["ak.stock_zh_a_hist"] -- "Raw DataFrame" --> B["fetch_real_stock_data"]
        B -- "Rename Columns" --> C["Standardized DF"]
    end

    subgraph "Processing Space"
        C -- "CSV Cache" --> D["prepare_stock_data"]
        D -- "Normalization" --> E["KronosPredictor.predict"]
    end

    subgraph "Output Space"
        E -- "Sample Generation" --> F["pred_df"]
        F -- "Visualizing" --> G["plot_prediction_with_details"]
    end

    style A stroke-dasharray: 5 5
    style E stroke-width:4px
```
**Sources:** `[examples/prediction_new.py:38-87]()`, `[examples/prediction_new.py:226-270]()`, `[examples/prediction_akshare_2024-2025.py:152-223]()`

---

## Enhanced Market Analysis

The `EnhancedMarketFactorAnalyzer` provides a heuristic layer above the raw neural network predictions. It incorporates macro-economic cycles, sector momentum, and fundamental scores to adjust the model's raw output.

### Multi-Dimensional Factors
The analyzer generates a comprehensive report (stored as JSON) including:
1.  **Macro Analysis**: Tracks US rate cycles (e.g., "2025年9月降息25个基点") and domestic monetary policy `[examples/yuce/000021_comprehensive_analysis_report.json:22-49]()`.
2.  **Sector Resonance**: Evaluates if a stock belongs to a "Hot Sector" (e.g., AI, Chip, or Low-altitude economy) `[examples/yuce/000021_comprehensive_analysis_report.json:10-21]()`.
3.  **Adjustment Factor**: A scalar value (e.g., `1.04545`) applied to the `Kronos` model's price predictions to account for external sentiment `[examples/yuce/000021_comprehensive_analysis_report.json:59-59]()`.

**Sources:** `[examples/prediction_new_GUI.py:45-45]()`, `[examples/yuce/000021_comprehensive_analysis_report.json:1-60]()`

---

## Graphical Prediction Interface

The `StockPredictorGUI` class in `prediction_new_GUI.py` provides a Tkinter-based interface for users to interact with the Kronos model without writing code.

### Key Features
*   **Parameter Configuration**: Users can set `stock_code`, `pred_days` (default 60), and `history_years` (default 1) `[examples/prediction_new_GUI.py:51-58]()`.
*   **Asynchronous Execution**: Predictions run in a separate `threading.Thread` to prevent UI freezing during model inference `[examples/prediction_new_GUI.py:150-150]()`.
*   **Integrated Visualization**: Uses `FigureCanvasTkAgg` to embed Matplotlib charts directly into the application window `[examples/prediction_new_GUI.py:17-18]()`.

**Sources:** `[examples/prediction_new_GUI.py:35-186]()`

---

## Backtesting Frameworks

Kronos includes two distinct backtesting implementations for validating model performance.

### 1. KronosBacktester (`run_backtest_kronos.py`)
This class evaluates the profitability of signals generated by the model's actual predictions.

*   **Signal Logic**: Generates `BUY` signals when `pred_return > threshold` (default 2%) and `SELL` signals when `pred_return < -threshold` `[examples/run_backtest_kronos.py:132-156]()`.
*   **Execution Simulation**: Simulates full-position trading, tracking `capital`, `position`, and `portfolio_value` over time `[examples/run_backtest_kronos.py:162-225]()`.

### 2. HistoricalBacktester (`historical_backtest.py`)
This class focuses on statistical validation and "walk-forward" testing.

*   **Accuracy Metrics**: Calculates Mean Absolute Error Rate, Directional Accuracy (sign of change), and Correlation between predicted and actual prices `[examples/historical_backtest.py:104-118]()`.
*   **Performance Comparison**: Automatically compares strategy returns against a "Buy and Hold" benchmark `[examples/historical_backtest.py:196-203]()`.

**Backtesting Logic Mapping**
```mermaid
classDiagram
    class KronosBacktester {
        +data_dir: str
        +model_dir: str
        +load_historical_data(stock_code)
        +calculate_trading_signals(hist_df, pred_df)
        +run_backtest(combined_df)
    }
    class HistoricalBacktester {
        +initial_capital: int
        +simulate_model_prediction(df)
        +calculate_prediction_accuracy(results_df)
        +run_trading_strategy(results_df)
    }
    KronosBacktester ..> HistoricalBacktester : "Similar Metrics"
```
**Sources:** `[examples/run_backtest_kronos.py:16-33]()`, `[examples/historical_backtest.py:16-23]()`, `[examples/historical_backtest.py:104-118]()`

### Performance Metrics
Both backtesters calculate standard quantitative metrics:
*   **Annualized Return**: Normalized return over a 252-day trading year `[examples/historical_backtest.py:181-181]()`.
*   **Sharpe Ratio**: Risk-adjusted return assuming a 3% risk-free rate `[examples/historical_backtest.py:183-183]()`.
*   **Max Drawdown**: The largest peak-to-trough decline in portfolio value `[examples/historical_backtest.py:186-189]()`.

**Sources:** `[examples/run_backtest_kronos.py:230-245]()`, `[examples/historical_backtest.py:173-203]()`

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/generate_regression_output.py](tests/data/generate_regression_output.py)
- [tests/data/regression_input.csv](tests/data/regression_input.csv)
- [tests/data/regression_output_256.csv](tests/data/regression_output_256.csv)
- [tests/data/regression_output_512.csv](tests/data/regression_output_512.csv)
- [tests/test_kronos_regression.py](tests/test_kronos_regression.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure for the Kronos system, including regression tests, accuracy validation, and test data management. The testing suite ensures model output consistency and prediction accuracy across different configurations and model versions.

For information about backtesting trading strategies with Qlib, see [Backtesting with Qlib](#4.9). For general usage examples, see [Examples and Tutorials](#6).

---

## Testing Overview

The Kronos testing infrastructure consists of two primary validation mechanisms:

| Test Type | Purpose | Implementation | Key Metrics |
|-----------|---------|----------------|-------------|
| **Regression Tests** | Output consistency verification | `test_kronos_predictor_regression` | Relative tolerance (1e-5) |
| **MSE Validation Tests** | Prediction accuracy measurement | `test_kronos_predictor_mse` | Mean Squared Error |

Both test types use deterministic seeding and pinned model revisions to ensure reproducible results across test runs and environments. For details on implementation, see [Regression Tests](#7.1).

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Data Management"
        InputData["regression_input.csv<br/>520 rows of OHLCV data"]
        FixtureGen["generate_regression_output.py<br/>Creates reference outputs"]
        Fixtures["regression_output_512.csv<br/>regression_output_256.csv<br/>Expected predictions"]
    end
    
    subgraph "Test Suite (pytest)"
        RegTest["test_kronos_predictor_regression<br/>@pytest.mark.parametrize<br/>context_len=[512, 256]"]
        MSETest["test_kronos_predictor_mse<br/>@pytest.mark.parametrize<br/>context_len, expected_mse"]
    end
    
    subgraph "Shared Test Infrastructure"
        Seed["set_seed(SEED=123)<br/>Deterministic RNG"]
        Models["Pinned Model Revisions<br/>MODEL_REVISION=901c26c<br/>TOKENIZER_REVISION=0e01173"]
        Predictor["KronosPredictor<br/>device='cpu'<br/>max_context=512"]
    end
    
    subgraph "Validation Logic"
        RegValidation["np.testing.assert_allclose<br/>rtol=1e-5"]
        MSEValidation["MSE calculation<br/>tolerance=0.000001"]
    end
    
    InputData -->|used by| FixtureGen
    FixtureGen -->|generates| Fixtures
    
    InputData -->|test input| RegTest
    InputData -->|test input| MSETest
    Fixtures -->|reference| RegTest
    
    Seed -->|initializes| RegTest
    Seed -->|initializes| MSETest
    Models -->|loads| Predictor
    Predictor -->|inference| RegTest
    Predictor -->|inference| MSETest
    
    RegTest -->|compares| RegValidation
    MSETest -->|computes| MSEValidation
```

**Sources:** [tests/test_kronos_regression.py:1-141](), [tests/data/generate_regression_output.py:1-92]()

---

## Regression Tests

Regression tests verify that model predictions remain consistent across code changes, ensuring that refactoring or optimizations do not inadvertently alter model behavior. The suite uses a specific set of features: `open`, `high`, `low`, `close`, `volume`, and `amount` [tests/test_kronos_regression.py:20]().

For a deep dive into the regression suite and MSE validation, see [Regression Tests](#7.1).

### Test Execution Flow

```mermaid
graph TB
    Start["test_kronos_predictor_regression<br/>(context_len)"]
    
    SetSeed["set_seed(123)<br/>Fix random state"]
    LoadData["Load regression_input.csv<br/>Load regression_output_{context_len}.csv"]
    
    ExtractCtx["Extract context window<br/>df.iloc[:context_len]"]
    ExtractFuture["Extract future timestamps<br/>df.iloc[context_len:context_len+PRED_LEN]"]
    
    InitModels["Initialize tokenizer and model<br/>from_pretrained with pinned revisions"]
    CreatePredictor["KronosPredictor<br/>device='cpu', max_context=512"]
    
    Predict["predictor.predict<br/>T=1.0, top_k=1, top_p=1.0<br/>sample_count=1"]
    
    Compare["np.testing.assert_allclose<br/>obtained vs expected<br/>rtol=1e-5"]
    
    Pass["Test Pass"]
    Fail["Test Fail:<br/>Output differs from fixture"]
    
    Start --> SetSeed
    SetSeed --> LoadData
    LoadData --> ExtractCtx
    LoadData --> ExtractFuture
    ExtractCtx --> InitModels
    ExtractFuture --> InitModels
    InitModels --> CreatePredictor
    CreatePredictor --> Predict
    Predict --> Compare
    Compare -->|within tolerance| Pass
    Compare -->|exceeds tolerance| Fail
```

**Sources:** [tests/test_kronos_regression.py:45-89]()

---

## MSE Validation Tests

MSE (Mean Squared Error) tests measure the prediction accuracy of the model by comparing predicted values against actual future values in the test dataset. Unlike regression tests that check for output consistency, MSE tests validate that the model achieves expected accuracy levels.

The MSE test samples `MSE_SAMPLE_SIZE = 4` random positions [tests/test_kronos_regression.py:23]() and evaluates them over a prediction horizon of `MSE_PRED_LEN = 30` timesteps [tests/test_kronos_regression.py:26]().

### MSE Test Workflow

```mermaid
graph TB
    Start["test_kronos_predictor_mse<br/>(context_len, expected_mse)"]
    
    Init["set_seed(123)<br/>Load data"]
    Models["Load tokenizer and model<br/>Pinned revisions"]
    
    Sample["Sample MSE_SAMPLE_SIZE=4 random positions<br/>from valid_region<br/>using random_state=SEED"]
    
    Loop["For each sampled position"]
    
    ExtractCtx["Extract context:<br/>df[row_idx-context_len:row_idx]"]
    ExtractFuture["Extract ground truth:<br/>df[row_idx:row_idx+MSE_PRED_LEN]"]
    
    Predict["predictor.predict<br/>MSE_PRED_LEN=30 timesteps"]
    
    CalcMSE["Calculate MSE:<br/>mean((predicted - actual)²)<br/>for MSE_FEATURE_NAMES"]
    
    StoreResult["Append MSE to list"]
    
    CheckMore{More samples?}
    
    AvgMSE["Calculate average MSE<br/>across all samples"]
    
    Validate["Compare to expected_mse<br/>abs(diff) <= MSE_TOLERANCE"]
    
    Pass["Test Pass"]
    Fail["Test Fail:<br/>MSE outside tolerance"]
    
    Start --> Init
    Init --> Models
    Models --> Sample
    Sample --> Loop
    Loop --> ExtractCtx
    ExtractCtx --> ExtractFuture
    ExtractFuture --> Predict
    Predict --> CalcMSE
    CalcMSE --> StoreResult
    StoreResult --> CheckMore
    CheckMore -->|Yes| Loop
    CheckMore -->|No| AvgMSE
    AvgMSE --> Validate
    Validate -->|within tolerance| Pass
    Validate -->|exceeds tolerance| Fail
```

**Sources:** [tests/test_kronos_regression.py:90-141]()

---

## Test Data and Fixtures

### Input Data Structure

The regression test suite uses `regression_input.csv` [tests/test_kronos_regression.py:13]() as the primary test dataset. It contains minute-level financial time series data including `timestamps`, `open`, `high`, `low`, `close`, `volume`, and `amount` [tests/data/regression_input.csv:1]().

### Fixture Generation Process

Regression fixtures are pre-generated reference outputs (e.g., `regression_output_512.csv` [tests/data/regression_output_512.csv:1]()) that serve as ground truth. These are generated by `generate_regression_output.py` [tests/data/generate_regression_output.py:35-77]().

For detailed documentation on the data formats and how to generate new fixtures, see [Test Data and Fixtures](#7.2).

### Deterministic Testing Requirements

To ensure reproducibility, the testing infrastructure enforces several deterministic behaviors:

1. **Random Seed Control**: All RNG sources are initialized with `SEED=123` [tests/test_kronos_regression.py:36-42]().
2. **Model Version Pinning**: Specific Git revisions are hardcoded, such as `MODEL_REVISION = "901c26c1332695a2a8f243eb2f37243a37bea320"` [tests/test_kronos_regression.py:30]().
3. **Deterministic Sampling**: Prediction uses greedy decoding with `top_k=1` [tests/test_kronos_regression.py:77]().
4. **Fixed Device**: All tests run on CPU [tests/test_kronos_regression.py:34]() to avoid GPU non-determinism.

**Sources:** [tests/test_kronos_regression.py:30-43](), [tests/data/generate_regression_output.py:26-32]()

---

# Page: Regression Tests

# Regression Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/generate_regression_output.py](tests/data/generate_regression_output.py)
- [tests/data/regression_input.csv](tests/data/regression_input.csv)
- [tests/test_kronos_regression.py](tests/test_kronos_regression.py)

</details>



This page documents the regression testing infrastructure that validates the Kronos prediction system's output consistency and accuracy. These tests ensure that model predictions remain stable across code changes and meet expected performance benchmarks.

For information about using Kronos for predictions, see [Basic Usage](). For backtesting trading strategies, see [Backtesting with Qlib]().

## Purpose and Scope

The regression test suite serves two primary functions:

1.  **Output Consistency Validation**: Ensures that predictions from specific model checkpoints remain deterministic and unchanged when the codebase is modified.
2.  **MSE Accuracy Validation**: Verifies that prediction accuracy (measured by Mean Squared Error) meets expected performance thresholds.

The tests use the `pytest` framework and are located in the `tests/` directory.

## Test Architecture Overview

The regression testing system consists of three main components:

Title: Regression Test Architecture
```mermaid
graph TB
    subgraph "Test_Data"
        InputCSV["regression_input.csv<br/>OHLCV data"]
        OutputCSV512["regression_output_512.csv<br/>Expected predictions<br/>ctx_len=512"]
        OutputCSV256["regression_output_256.csv<br/>Expected predictions<br/>ctx_len=256"]
    end
    
    subgraph "Fixture_Generation"
        GenScript["generate_regression_output.py<br/>Creates expected outputs<br/>from fixed model revisions"]
    end
    
    subgraph "Test_Suite"
        RegTest["test_kronos_predictor_regression<br/>Compares predictions<br/>vs expected outputs"]
        MSETest["test_kronos_predictor_mse<br/>Validates prediction<br/>accuracy (MSE)"]
    end
    
    subgraph "Model_Loading"
        Tokenizer["KronosTokenizer<br/>revision: 0e01173"]
        Model["Kronos-small<br/>revision: 901c26c"]
        Predictor["KronosPredictor<br/>max_context=512"]
    end
    
    GenScript -->|"writes"| OutputCSV512
    GenScript -->|"writes"| OutputCSV256
    GenScript -->|"loads"| Tokenizer
    GenScript -->|"loads"| Model
    
    RegTest -->|"loads expected"| OutputCSV512
    RegTest -->|"loads expected"| OutputCSV256
    RegTest -->|"loads input"| InputCSV
    RegTest -->|"uses"| Predictor
    
    MSETest -->|"loads input+ground truth"| InputCSV
    MSETest -->|"uses"| Predictor
    
    Tokenizer -->|"used by"| Predictor
    Model -->|"used by"| Predictor
```

Sources: [tests/test_kronos_regression.py:1-141](), [tests/data/generate_regression_output.py:1-92]()

## Test Types

### Output Consistency Tests

The `test_kronos_predictor_regression` test validates that predictions remain byte-for-byte identical across code changes. This test is parametrized to run with multiple context lengths.

**Test Configuration:**

| Parameter | Value |
|-----------|-------|
| Context Lengths | `[512, 256]` [tests/test_kronos_regression.py:17]() |
| Prediction Length | 8 timesteps [tests/test_kronos_regression.py:18]() |
| Relative Tolerance | 1e-5 [tests/test_kronos_regression.py:19]() |
| Features Tested | `["open", "high", "low", "close", "volume", "amount"]` [tests/test_kronos_regression.py:20]() |
| Sampling Config | `T=1.0, top_k=1, top_p=1.0, sample_count=1` [tests/test_kronos_regression.py:75-79]() |

**Test Flow:**

Title: Consistency Test Sequence
```mermaid
sequenceDiagram
    participant Test as test_kronos_predictor_regression
    participant InputData as regression_input.csv
    participant Expected as regression_output_{ctx_len}.csv
    participant Predictor as KronosPredictor
    
    Test->>Test: set_seed(123)
    Test->>InputData: Load context_df (first ctx_len rows)
    Test->>Expected: Load expected predictions
    Test->>Predictor: Initialize with models
    Test->>Predictor: predict(context, future_timestamps)
    Predictor-->>Test: pred_df
    Test->>Test: np.testing.assert_allclose(pred, expected, rtol=1e-5)
    
    Note over Test: Test passes if predictions<br/>match expected within tolerance
```

The test performs the following steps:

1.  **Seed Initialization**: Sets deterministic seeds for `random`, `numpy`, and `torch` [tests/test_kronos_regression.py:36-43]().
2.  **Data Loading**: Loads input data and expected outputs from CSV files [tests/test_kronos_regression.py:49-51]().
3.  **Model Loading**: Loads `KronosTokenizer` and `Kronos` model from specific Hugging Face revisions [tests/test_kronos_regression.py:62-63]().
4.  **Prediction**: Generates predictions using `predictor.predict` with deterministic sampling [tests/test_kronos_regression.py:70-80]().
5.  **Comparison**: Uses `np.testing.assert_allclose` with relative tolerance [tests/test_kronos_regression.py:88]().

Sources: [tests/test_kronos_regression.py:45-89]()

### MSE Accuracy Tests

The `test_kronos_predictor_mse` test validates prediction accuracy against ground truth data by computing Mean Squared Error across multiple random samples.

**Test Configuration:**

| Parameter | Value |
|-----------|-------|
| Context Lengths | `[512, 256]` [tests/test_kronos_regression.py:24]() |
| Expected MSE | `[0.008979, 0.003741]` [tests/test_kronos_regression.py:25]() |
| Sample Size | 4 random windows [tests/test_kronos_regression.py:23]() |
| Prediction Length | 30 timesteps [tests/test_kronos_regression.py:26]() |
| MSE Tolerance | 1e-6 [tests/test_kronos_regression.py:27]() |
| Features Tested | `["open", "high", "low", "close"]` [tests/test_kronos_regression.py:28]() |

**Test Flow:**

Title: MSE Validation Flow
```mermaid
graph TB
    Test["test_kronos_predictor_mse"]
    
    Test -->|"1"| SetSeed["set_seed(123)"]
    SetSeed -->|"2"| LoadData["Load regression_input.csv"]
    LoadData -->|"3"| LoadModels["Load tokenizer + model"]
    LoadModels -->|"4"| Sample["Sample 4 random positions<br/>from valid region"]
    
    Sample -->|"5"| LoopStart["For each sample position"]
    
    subgraph "Prediction_Loop"
        LoopStart --> ExtractCtx["Extract context_slice<br/>(ctx_len rows before position)"]
        ExtractCtx --> ExtractFuture["Extract future_slice<br/>(30 rows from position)"]
        ExtractFuture --> Predict["predictor.predict()"]
        Predict --> ComputeMSE["Compute MSE<br/>between prediction<br/>and ground truth"]
        ComputeMSE --> LoopStart
    end
    
    LoopStart -->|"6"| AvgMSE["Compute average MSE<br/>across all samples"]
    AvgMSE -->|"7"| Assert["Assert avg_mse within<br/>tolerance of expected"]
```

The test performs the following operations:

1.  **Random Sampling**: Selects 4 random positions from the valid data region using `df.sample` [tests/test_kronos_regression.py:105-109]().
2.  **Sliding Window**: For each sample, extracts context and future windows [tests/test_kronos_regression.py:114-116]().
3.  **Prediction**: Generates 30-step predictions using `predictor.predict` [tests/test_kronos_regression.py:118-128]().
4.  **MSE Computation**: Calculates squared error for OHLC features only [tests/test_kronos_regression.py:130-132]().
5.  **Validation**: Verifies average MSE matches expected baseline within `MSE_TOLERANCE` [tests/test_kronos_regression.py:136-140]().

Sources: [tests/test_kronos_regression.py:90-141]()

## Fixture Generation

Expected outputs are generated using `generate_regression_output.py`, which creates deterministic prediction fixtures from specific model revisions.

**Generation Process:**

Title: Fixture Generation Workflow
```mermaid
graph LR
    Script["generate_regression_output.py"]
    
    Script -->|"1"| LoadData["Load regression_input.csv"]
    LoadData -->|"2"| SetSeed["set_seed(123)"]
    SetSeed -->|"3"| LoadModels["Load models from<br/>Hugging Face<br/>with fixed revisions"]
    
    LoadModels -->|"4"| Loop["For ctx_len in [512, 256]"]
    
    subgraph "For_Each_Context_Length"
        Loop --> Extract["Extract first ctx_len rows"]
        Extract --> Predict["predictor.predict()<br/>8 timesteps"]
        Predict --> Save["Save to<br/>regression_output_{ctx_len}.csv"]
    end
```

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MODEL_REVISION` | `"901c26c1332695a2a8f243eb2f37243a37bea320"` | Pins `Kronos-small` version [tests/data/generate_regression_output.py:19]() |
| `TOKENIZER_REVISION` | `"0e0117387f39004a9016484a186a908917e22426"` | Pins `KronosTokenizer` version [tests/data/generate_regression_output.py:20]() |
| `SEED` | `123` | Ensures reproducibility [tests/data/generate_regression_output.py:21]() |
| `DEVICE` | `"cpu"` | Consistent device for generation [tests/data/generate_regression_output.py:23]() |

The script performs validation to ensure:
- Context length does not exceed `MAX_CTX_LEN` (512) [tests/data/generate_regression_output.py:36-40]().
- Input data has sufficient rows [tests/data/generate_regression_output.py:84-88]().
- Prediction output has expected shape [tests/data/generate_regression_output.py:69-70]().

Sources: [tests/data/generate_regression_output.py:1-92]()

## Test Configuration

### Common Configuration

Both test types share the following configuration constants:

```python
# Device and Model Configuration
DEVICE = "cpu"
MODEL_REVISION = "901c26c1332695a2a8f243eb2f37243a37bea320"
TOKENIZER_REVISION = "0e0117387f39004a9016484a186a908917e22426"
MAX_CTX_LEN = 512
SEED = 123

# Model Loading
# Tokenizer: "NeoQuasar/Kronos-Tokenizer-base"
# Model: "NeoQuasar/Kronos-small"
```

Sources: [tests/test_kronos_regression.py:30-34]()

### Deterministic Seeding

The `set_seed` function ensures reproducible behavior across all random number generators:

1.  `random.seed(seed)`: Python random module [tests/test_kronos_regression.py:37]().
2.  `np.random.seed(seed)`: NumPy random state [tests/test_kronos_regression.py:38]().
3.  `torch.manual_seed(seed)`: PyTorch CPU/CUDA [tests/test_kronos_regression.py:39]().
4.  `torch.backends.cudnn.deterministic = True`: cuDNN determinism [tests/test_kronos_regression.py:41]().
5.  `torch.backends.cudnn.benchmark = False`: Disable cuDNN tuning [tests/test_kronos_regression.py:42]().

Sources: [tests/test_kronos_regression.py:36-43]()

### Prediction Parameters

All predictions use deterministic sampling configuration in `predictor.predict`:

- `T` (temperature): 1.0 (No temperature scaling) [tests/test_kronos_regression.py:75]().
- `top_k`: 1 (Select only highest probability token) [tests/test_kronos_regression.py:76]().
- `top_p`: 1.0 (No nucleus sampling) [tests/test_kronos_regression.py:77]().
- `sample_count`: 1 (Single prediction) [tests/test_kronos_regression.py:79]().

Sources: [tests/test_kronos_regression.py:70-80]()

## Code Entity Mapping

Title: Natural Language to Code Entity Space
```mermaid
graph TB
    subgraph "Test_Functions"
        RegFunc["test_kronos_predictor_regression()<br/>test_kronos_regression.py:46"]
        MSEFunc["test_kronos_predictor_mse()<br/>test_kronos_regression.py:91"]
    end
    
    subgraph "Test_Utilities"
        SeedFunc["set_seed()<br/>test_kronos_regression.py:36"]
    end
    
    subgraph "Fixture_Generator"
        GenFunc["generate_output()<br/>generate_regression_output.py:35"]
        GenMain["__main__ block<br/>generate_regression_output.py:79"]
    end
    
    subgraph "Core_Classes_Used"
        TokClass["KronosTokenizer<br/>from_pretrained()"]
        ModelClass["Kronos<br/>from_pretrained()"]
        PredClass["KronosPredictor<br/>predict()"]
    end
    
    subgraph "Test_Data_Files"
        Input["regression_input.csv"]
        Out512["regression_output_512.csv"]
        Out256["regression_output_256.csv"]
    end
    
    RegFunc -->|"calls"| SeedFunc
    RegFunc -->|"uses"| TokClass
    RegFunc -->|"uses"| ModelClass
    RegFunc -->|"creates"| PredClass
    RegFunc -->|"calls"| PredClass
    RegFunc -->|"loads"| Input
    RegFunc -->|"loads"| Out512
    RegFunc -->|"loads"| Out256
    
    MSEFunc -->|"calls"| SeedFunc
    MSEFunc -->|"uses"| TokClass
    MSEFunc -->|"uses"| ModelClass
    MSEFunc -->|"creates"| PredClass
    MSEFunc -->|"calls"| PredClass
    MSEFunc -->|"loads"| Input
    
    GenFunc -->|"calls"| SeedFunc
    GenFunc -->|"uses"| TokClass
    GenFunc -->|"uses"| ModelClass
    GenFunc -->|"creates"| PredClass
    GenFunc -->|"writes"| Out512
    GenFunc -->|"writes"| Out256
    
    GenMain -->|"calls"| GenFunc
    GenMain -->|"loads"| Input
```

Sources: [tests/test_kronos_regression.py:1-141](), [tests/data/generate_regression_output.py:1-92]()

## Test Execution

### Running Regression Tests

Execute the regression test suite using `pytest`:

```bash
# Run all regression tests
pytest tests/test_kronos_regression.py

# Run only consistency tests
pytest tests/test_kronos_regression.py::test_kronos_predictor_regression

# Run only MSE tests
pytest tests/test_kronos_regression.py::test_kronos_predictor_mse
```

### Test Data Requirements

The test suite expects `regression_input.csv` [tests/data/regression_input.csv:1-125]() with columns: `timestamps`, `open`, `high`, `low`, `close`, `volume`, `amount` [tests/test_kronos_regression.py:20]().

**Minimum Data Requirements:**
- Consistency tests: Sufficient rows for `context_len + PRED_LEN` [tests/test_kronos_regression.py:53-54]().
- MSE tests: Sufficient rows for `context_len + MSE_PRED_LEN` [tests/test_kronos_regression.py:95-96]().

Sources: [tests/test_kronos_regression.py:12-28](), [tests/data/regression_input.csv:1-125]()

## Interpreting Test Results

### Consistency Test Failures

If predictions differ from expected outputs, the test prints diagnostic information [tests/test_kronos_regression.py:84-86]():
- `Abs diff`: Maximum absolute difference.
- `Rel diff`: Maximum relative difference.

The test fails if the difference exceeds `REL_TOLERANCE` (1e-5) [tests/test_kronos_regression.py:88]().

### MSE Test Failures

MSE test failures print the computed average MSE and its difference versus the expected baseline [tests/test_kronos_regression.py:138](). The test fails if `abs(mse_diff) > MSE_TOLERANCE` (1e-6) [tests/test_kronos_regression.py:140]().

Sources: [tests/test_kronos_regression.py:82-88](), [tests/test_kronos_regression.py:134-141]()

---

# Page: Test Data and Fixtures

# Test Data and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/generate_regression_output.py](tests/data/generate_regression_output.py)
- [tests/data/regression_input.csv](tests/data/regression_input.csv)
- [tests/data/regression_output_256.csv](tests/data/regression_output_256.csv)
- [tests/data/regression_output_512.csv](tests/data/regression_output_512.csv)
- [tests/test_kronos_regression.py](tests/test_kronos_regression.py)

</details>



## Purpose and Scope

This document describes the test data files and fixtures used for regression testing of the Kronos prediction system. It covers the structure and format of test input data, the generated fixture files for multiple context lengths, and the fixture generation process that ensures reproducible test results.

For information about how these fixtures are used in the actual test execution and validation logic, see [7.1 Regression Tests]().

## Test Data Architecture

The test infrastructure consists of three primary components: an input data file containing historical OHLCV data, a fixture generator script that produces expected outputs, and multiple fixture files for different context lengths.

### Data Flow and Code Entity Association

The following diagram illustrates how the natural language concept of "Test Data" maps to specific code entities and files within the repository.

Title: Test Data Entity Mapping
```mermaid
graph TB
    subgraph "Input Data Space"
        InputCSV["regression_input.csv<br/>OHLCV time series"]
    end
    
    subgraph "Code Entity Space (Generation)"
        GenScript["generate_regression_output.py<br/>set_seed()<br/>generate_output()"]
        
        Config["Configuration Variables<br/>SEED: 123<br/>MAX_CTX_LEN: 512<br/>PRED_LEN: 8"]
    end
    
    subgraph "Model Entity Space"
        Tokenizer["KronosTokenizer<br/>NeoQuasar/Kronos-Tokenizer-base"]
        Model["Kronos<br/>NeoQuasar/Kronos-small"]
        Predictor["KronosPredictor<br/>predict()"]
    end
    
    subgraph "Fixture Output Space"
        Fix512["regression_output_512.csv"]
        Fix256["regression_output_256.csv"]
    end
    
    InputCSV --> GenScript
    Config --> GenScript
    Tokenizer --> Predictor
    Model --> Predictor
    Predictor --> GenScript
    
    GenScript -->|"ctx_len=512"| Fix512
    GenScript -->|"ctx_len=256"| Fix256
    
    Fix512 -->|"Validated by"| Tests["test_kronos_regression.py<br/>test_kronos_predictor_regression()"]
    Fix256 -->|"Validated by"| Tests
```

**Sources:** [tests/data/generate_regression_output.py:1-23](), [tests/test_kronos_regression.py:1-46]()

## Input Data File

The primary input data file is `regression_input.csv`, which contains a continuous time series of OHLCV (Open, High, Low, Close, Volume, Amount) data with timestamps.

### Data Format Requirements

| Property | Requirement |
|----------|-------------|
| **Minimum rows** | 520 rows (`MAX_CTX_LEN` + `PRED_LEN`) |
| **Timestamp format** | Pandas-parseable datetime strings |
| **Required columns** | `timestamps`, `open`, `high`, `low`, `close`, `volume`, `amount` |
| **Data types** | Timestamps: datetime, OHLCV: float32 |
| **Continuity** | Must be a continuous time series without gaps |

The input file must contain sufficient data to support:
- Maximum context length of 512 rows [tests/data/generate_regression_output.py:14]()
- Prediction length of 8 rows for regression tests [tests/data/generate_regression_output.py:16]()
- Additional rows for MSE validation tests (30 rows prediction length) [tests/test_kronos_regression.py:26]()

**Sources:** [tests/data/generate_regression_output.py:11-17](), [tests/test_kronos_regression.py:12-28](), [tests/data/regression_input.csv:1-125]()

## Fixture Files

Two fixture files are generated to test model behavior at different context lengths:

### regression_output_512.csv

Contains 8 rows of predicted OHLCV data generated using a context window of 512 historical observations. This tests the model's behavior at maximum context length.

**File structure:**
```csv
timestamps,open,high,low,close,volume,amount
2024-07-03 09:55:00,10.897451,10.931036,10.800024,10.917972,1545.1383,1665960.5
2024-07-03 10:00:00,10.900613,10.907957,10.871778,10.884289,719.9246,792042.7
...
```

### regression_output_256.csv

Contains 8 rows of predicted OHLCV data generated using a context window of 256 historical observations. This tests model behavior at reduced context length.

**File structure:**
```csv
timestamps,open,high,low,close,volume,amount
2024-06-25 14:05:00,10.766402,10.778437,10.755835,10.769899,463.83264,479256.5
2024-06-25 14:10:00,10.769841,10.7804785,10.75896,10.771648,415.90918,434510.62
...
```

**Sources:** [tests/data/regression_output_512.csv:1-10](), [tests/data/regression_output_256.csv:1-10]()

## Fixture Generation Process

The generation logic is encapsulated in `generate_regression_output.py`, ensuring that every developer can recreate the same test vectors given the same model weights.

Title: Generation Execution Logic
```mermaid
flowchart TD
    Start["Start: generate_regression_output.py"] --> SetSeed["set_seed(SEED=123)<br/>Deterministic RNG"]
    SetSeed --> LoadInput["Load regression_input.csv<br/>pd.read_csv()"]
    LoadInput --> ValidateRows{"Rows >= 520?"}
    ValidateRows -->|No| Error["ValueError:<br/>Insufficient data"]
    ValidateRows -->|Yes| Loop["For ctx_len in [512, 256]"]
    
    Loop --> SliceContext["context_df = df.iloc[:ctx_len]"]
    SliceContext --> SliceFuture["future_timestamps = df['timestamps'].iloc[ctx_len:ctx_len+8]"]
    SliceFuture --> LoadModels["KronosTokenizer.from_pretrained()<br/>Kronos.from_pretrained()"]
    LoadModels --> CreatePredictor["KronosPredictor(model, tokenizer)"]
    
    CreatePredictor --> Predict["predictor.predict()<br/>T=1.0, top_k=1, sample_count=1"]
    Predict --> Validate{"Shape == (8, 6)?"}
    Validate -->|No| Error2["ValueError:<br/>Unexpected shape"]
    Validate -->|Yes| AddTimestamps["Merge timestamps<br/>with pred_df"]
    AddTimestamps --> SaveCSV["output_df.to_csv()<br/>regression_output_{ctx_len}.csv"]
    
    SaveCSV --> MoreLengths{"More context<br/>lengths?"}
    MoreLengths -->|Yes| Loop
    MoreLengths -->|No| End["Complete"]
```

**Sources:** [tests/data/generate_regression_output.py:26-91]()

### Key Generation Parameters

The fixture generation process uses these critical parameters to ensure reproducibility:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MODEL_REVISION` | `901c26c1332695a2a8f243eb2f37243a37bea320` | Pins exact `Kronos-small` model version [tests/data/generate_regression_output.py:19]() |
| `TOKENIZER_REVISION` | `0e0117387f39004a9016484a186a908917e22426` | Pins exact `KronosTokenizer` version [tests/data/generate_regression_output.py:20]() |
| `SEED` | `123` | Ensures deterministic random number generation [tests/data/generate_regression_output.py:21]() |
| `DEVICE` | `cpu` | Ensures cross-platform consistency [tests/data/generate_regression_output.py:23]() |
| `MAX_CTX_LEN` | `512` | Maximum context window supported [tests/data/generate_regression_output.py:14]() |
| `PRED_LEN` | `8` | Number of future steps to predict [tests/data/generate_regression_output.py:16]() |

**Sources:** [tests/data/generate_regression_output.py:14-23]()

### Deterministic Execution

The `set_seed()` function in `generate_regression_output.py` ensures reproducibility across different environments by fixing the state of all relevant random number generators:

```python
def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.backends.cudnn.is_available():
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
```

**Sources:** [tests/data/generate_regression_output.py:26-32]()

### Prediction Configuration

The `predictor.predict()` call uses specific parameters to ensure deterministic, greedy predictions for regression matching:

| Parameter | Value | Effect |
|-----------|-------|--------|
| `T` | `1.0` | Temperature for sampling (no scaling) |
| `top_k` | `1` | Greedy decoding (always select top token) |
| `top_p` | `1.0` | No nucleus sampling filtering |
| `sample_count` | `1` | Single deterministic sample |
| `verbose` | `False` | Suppress progress output |

**Sources:** [tests/data/generate_regression_output.py:57-67]()

## Feature Specification

### Regression Test Features

The standard regression tests validate all six OHLCV features defined in `FEATURE_NAMES`:

```python
FEATURE_NAMES = ["open", "high", "low", "close", "volume", "amount"]
```

**Sources:** [tests/data/generate_regression_output.py:17](), [tests/test_kronos_regression.py:20]()

### MSE Test Features

MSE validation tests focus on a subset of features to evaluate price forecasting accuracy:

```python
MSE_FEATURE_NAMES = ["open", "high", "low", "close"]
```

**Sources:** [tests/test_kronos_regression.py:28]()

## Test Configuration Matrix

The regression test suite validates model behavior across multiple scenarios using the fixtures.

### Exact Regression Tests

| Test Case | Context Length | Prediction Length | Tolerance | Fixture File |
|-----------|----------------|-------------------|-----------|--------------|
| Full context | 512 | 8 | `1e-5` (relative) | `regression_output_512.csv` |
| Reduced context | 256 | 8 | `1e-5` (relative) | `regression_output_256.csv` |

**Sources:** [tests/test_kronos_regression.py:17-19](), [tests/test_kronos_regression.py:45-46]()

### MSE Validation Tests

These tests use statistical validation by comparing the mean squared error of predictions against pre-calculated expected values.

| Test Case | Context Length | Prediction Length | Expected MSE | Tolerance |
|-----------|----------------|-------------------|--------------|-----------|
| Full context MSE | 512 | 30 | `0.008979` | `0.000001` |
| Reduced context MSE | 256 | 30 | `0.003741` | `0.000001` |

**Sources:** [tests/test_kronos_regression.py:22-27](), [tests/test_kronos_regression.py:90-91]()

## File Paths and Organization

All test data files are organized within the `tests/data/` directory to keep the root test folder clean.

```text
tests/
├── test_kronos_regression.py           # Main test suite execution logic
└── data/
    ├── generate_regression_output.py    # Script to create expected outputs
    ├── regression_input.csv             # Raw input data for testing
    ├── regression_output_512.csv        # Expected result for 512 context
    └── regression_output_256.csv        # Expected result for 256 context
```

**Sources:** [tests/test_kronos_regression.py:12-16](), [tests/data/generate_regression_output.py:11-13]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/prediction_example.png](figures/prediction_example.png)
- [model/__init__.py](model/__init__.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document provides comprehensive API documentation for all public classes and functions in the Kronos system. It covers high-level interfaces for prediction, core model architectures, and internal neural network components.

For detailed implementation specifics, see the following child pages:
- [Core Classes](#8.1) — API reference for `KronosTokenizer`, `Kronos`, and `KronosPredictor`.
- [Model Components](#8.2) — API reference for `TransformerBlock`, `BSQuantizer`, embeddings, and attention modules.
- [Configuration Classes](#8.3) — Document configuration system and parameter classes.
- [Data Processing Utilities](#8.4) — API reference for data loading, preprocessing, and dataset classes.

## Overview

The Kronos API is organized into three main categories:

- **Core Classes**: High-level interfaces for tokenization, modeling, and prediction.
- **Model Components**: Low-level neural network modules and building blocks.
- **Utilities**: Helper functions for training, inference, and data processing.

### System Mapping

The following diagram bridges natural language concepts to their corresponding code entities within the `model/` directory.

```mermaid
graph TB
    subgraph "Core Classes"
        KT["KronosTokenizer<br/>model/kronos.py:13-178"]
        KM["Kronos<br/>model/kronos.py:180-329"]
        KP["KronosPredictor<br/>model/kronos.py:454-522"]
    end
    
    subgraph "Model Components"
        BSQ["BSQuantizer<br/>model/module.py:222-252"]
        TB["TransformerBlock<br/>model/module.py:474-493"]
        HE["HierarchicalEmbedding<br/>model/module.py:424-453"]
        DH["DualHead<br/>model/module.py:495-523"]
        TE["TemporalEmbedding<br/>model/module.py:545-572"]
    end
    
    subgraph "Utilities"
        ARG["auto_regressive_inference<br/>model/kronos.py:389-442"]
        SF["sample_from_logits<br/>model/kronos.py:373-387"]
        CT["calc_time_stamps<br/>model/kronos.py:444-452"]
    end
    
    KT --> BSQ
    KM --> TB
    KM --> HE
    KM --> DH
    KM --> TE
    KP --> KT
    KP --> KM
    KP --> ARG
    ARG --> SF
    KP --> CT
```

Sources: [model/kronos.py:1-522](), [model/module.py:1-578](), [model/__init__.py:1-18]()

## Core Classes

The core of Kronos consists of three primary classes that handle the transformation of continuous financial data into discrete tokens and back again.

- **`KronosTokenizer`**: Uses Binary Spherical Quantization (BSQ) to compress OHLCV data into discrete indices. It features a hierarchical bit-splitting approach (`s1_bits` and `s2_bits`) [model/kronos.py:13-178]().
- **`Kronos`**: The main Transformer-based model. It predicts future tokens autoregressively, utilizing a `DualHead` to handle the hierarchical token structure [model/kronos.py:180-329]().
- **`KronosPredictor`**: The primary user-facing class. It encapsulates the tokenizer and model to provide a simple `predict()` interface for `pandas.DataFrame` inputs [model/kronos.py:454-522]().

For details, see [Core Classes](#8.1).

Sources: [model/kronos.py:13-522]()

## Model Components

Kronos is built from modular neural network components designed for time-series and quantization tasks.

- **`BSQuantizer`**: Implements the official Binary Spherical Quantization logic, including entropy penalties to ensure codebook utilization [model/module.py:39-252]().
- **`TransformerBlock`**: A standard decoder-only block using `RMSNorm`, `MultiHeadAttentionWithRoPE` (Rotary Position Embeddings), and `FeedForward` with SwiGLU [model/module.py:474-493]().
- **`HierarchicalEmbedding`**: Fuses `s1` and `s2` token embeddings into a single latent vector [model/module.py:424-453]().

The interaction between these components allows Kronos to maintain a high signal-to-noise ratio in financial sequences.

```mermaid
flowchart LR
    subgraph "Quantization Space"
        Input["Input Features"] --> Enc["Encoder"]
        Enc --> BSQ["BSQuantizer"]
        BSQ --> Tokens["Discrete Tokens (s1, s2)"]
    end
    
    subgraph "Latent Space"
        Tokens --> HE["HierarchicalEmbedding"]
        HE --> TB["TransformerBlocks"]
        TB --> DH["DualHead"]
    end
    
    DH --> Prob["Token Probabilities"]
```

For details, see [Model Components](#8.2).

Sources: [model/module.py:39-523]()

## Configuration and Data Utilities

The API includes robust systems for managing model parameters and processing raw financial datasets.

- **Configuration**: Kronos uses a YAML-based configuration system to define model dimensions, quantization bits, and training hyperparameters.
- **`calc_time_stamps`**: A utility to extract temporal features (minute, hour, weekday, etc.) from raw timestamps to be used by the `TemporalEmbedding` [model/kronos.py:444-452]().
- **`auto_regressive_inference`**: The core logic for generating future sequences, supporting nucleus sampling (`top_p`) and temperature scaling [model/kronos.py:389-442]().

For details, see [Configuration Classes](#8.3) and [Data Processing Utilities](#8.4).

Sources: [model/kronos.py:389-452](), [model/module.py:545-572]()

---

# Page: Core Classes

# Core Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document provides comprehensive API reference documentation for the three primary classes that form the core of the Kronos system: `KronosTokenizer`, `Kronos`, and `KronosPredictor`. These classes implement the fundamental tokenization, modeling, and prediction capabilities of the Kronos foundation model for financial time series forecasting.

For architectural details and design patterns of these classes, see [Core Architecture](#3). For information about the low-level components used within these classes, see [Model Components](#8.2).

## Class Hierarchy and Relationships

The three core classes work together in a coordinated pipeline to transform financial K-line data into predictions through a two-stage tokenization and autoregressive generation process.

**Class Relationship Diagram**
```mermaid
graph TB
    subgraph "Core Classes"
        KT["KronosTokenizer<br/>model/kronos.py"]
        K["Kronos<br/>model/kronos.py"]
        KP["KronosPredictor<br/>model/kronos.py"]
    end
    
    subgraph "External Dependencies"
        HF["PyTorchModelHubMixin<br/>Hugging Face Integration"]
        PT["nn.Module<br/>PyTorch Base"]
        PD["pandas.DataFrame<br/>Data Interface"]
    end
    
    subgraph "Internal Components"
        BSQ["BinarySphericalQuantizer<br/>model/module.py"]
        TB["TransformerBlock<br/>model/module.py"]
        HE["HierarchicalEmbedding<br/>model/module.py"]
        TE["TemporalEmbedding<br/>model/module.py"]
        DAL["DependencyAwareLayer<br/>model/module.py"]
    end
    
    KT --> BSQ
    KT --> TB
    K --> HE
    K --> TE
    K --> TB
    K --> DAL
    KP --> KT
    KP --> K
    KP --> PD
    
    KT --> PT
    K --> PT
    KT --> HF
    K --> HF
```

**Sources:** [model/kronos.py:13-522](), [model/module.py:39-160]()

## KronosTokenizer

The `KronosTokenizer` class implements the first stage of the Kronos architecture, converting continuous OHLCV financial data into hierarchical discrete tokens using Binary Spherical Quantization (BSQ).

### Class Definition

```python
class KronosTokenizer(nn.Module, PyTorchModelHubMixin)
```

**Inheritance:** Inherits from `torch.nn.Module` for PyTorch integration and `PyTorchModelHubMixin` for Hugging Face Hub compatibility [model/kronos.py:13-13]().

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_in` | int | Input dimension (typically 6 for OHLCV + amount) [model/kronos.py:43-43]() |
| `d_model` | int | Model dimension for internal representations [model/kronos.py:44-44]() |
| `n_heads` | int | Number of attention heads in transformer blocks [model/kronos.py:45-45]() |
| `ff_dim` | int | Feed-forward network dimension [model/kronos.py:46-46]() |
| `n_enc_layers` | int | Number of encoder transformer layers [model/kronos.py:47-47]() |
| `n_dec_layers` | int | Number of decoder transformer layers [model/kronos.py:48-48]() |
| `s1_bits` | int | Number of bits for hierarchical level 1 tokens [model/kronos.py:53-53]() |
| `s2_bits` | int | Number of bits for hierarchical level 2 tokens [model/kronos.py:54-54]() |
| `beta`, `gamma0`, `gamma`, `zeta` | float | Hyperparameters for BSQuantizer loss and entropy [model/kronos.py:72-72]() |
| `group_size` | int | Group size parameter for BSQuantizer [model/kronos.py:72-72]() |

### Key Methods

#### `forward(x)`
Performs the complete tokenization pipeline including encoding, quantization, and decoding [model/kronos.py:74-113]().

**Parameters:**
- `x` (torch.Tensor): Input tensor of shape `(batch_size, seq_len, d_in)`

**Returns:**
- `tuple`: `(z_pre, z)` - Reconstructed outputs with s1_bits and full codebook
- `torch.Tensor`: `bsq_loss` - Quantization loss from `BSQuantizer`
- `torch.Tensor`: `quantized` - Quantized representation
- `torch.Tensor`: `z_indices` - Discrete token indices

#### `encode(x, half=False)`
Converts continuous data to discrete token indices using the encoder blocks and `BSQuantizer` [model/kronos.py:142-160]().

#### `decode(x, half=False)`
Converts discrete token indices back to continuous data by converting indices to bits and passing through decoder blocks [model/kronos.py:161-178]().

### Internal Architecture

**KronosTokenizer Internal Flow**
```mermaid
flowchart TD
    INPUT["x: (batch, seq_len, d_in)"]
    EMBED["self.embed: Linear(d_in, d_model)"]
    ENC["self.encoder: TransformerBlock[]"]
    QEMBED["self.quant_embed: Linear(d_model, codebook_dim)"]
    BSQ["self.tokenizer: BSQuantizer"]
    PQEMBED_PRE["self.post_quant_embed_pre: Linear(s1_bits, d_model)"]
    PQEMBED_FULL["self.post_quant_embed: Linear(codebook_dim, d_model)"]
    DEC_PRE["self.decoder: TransformerBlock[] (s1 path)"]
    DEC_FULL["self.decoder: TransformerBlock[] (full path)"]
    HEAD_PRE["self.head: Linear(d_model, d_in) (s1 path)"]
    HEAD_FULL["self.head: Linear(d_model, d_in) (full path)"]
    
    INPUT --> EMBED
    EMBED --> ENC
    ENC --> QEMBED
    QEMBED --> BSQ
    BSQ --> PQEMBED_PRE
    BSQ --> PQEMBED_FULL
    PQEMBED_PRE --> DEC_PRE
    PQEMBED_FULL --> DEC_FULL
    DEC_PRE --> HEAD_PRE
    DEC_FULL --> HEAD_FULL
```

**Sources:** [model/kronos.py:56-72](), [model/kronos.py:89-112]()

## Kronos

The `Kronos` class implements the core transformer model that operates on the discrete tokens produced by `KronosTokenizer`. It uses a hierarchical prediction strategy for s1 and s2 bits.

### Class Definition

```python
class Kronos(nn.Module, PyTorchModelHubMixin)
```

### Key Methods

#### `forward(s1_ids, s2_ids, stamp=None, padding_mask=None, use_teacher_forcing=False, s1_targets=None)`
Performs forward pass through the model with hierarchical token prediction [model/kronos.py:255-300](). It first predicts s1 tokens, then conditions s2 prediction on the predicted s1.

#### `decode_s1(s1_ids, s2_ids, stamp=None, padding_mask=None)`
Generates logits for the next s1 token and provides the transformer context required for the s2 prediction [model/kronos.py:302-320]().

#### `decode_s2(context, s1_ids, padding_mask=None)`
Predicts s2 tokens conditioned on transformer `context` and the chosen `s1_ids` using a `DependencyAwareLayer` [model/kronos.py:322-329]().

### Model Architecture Components

The Kronos model contains several specialized components defined in `model/module.py`:

- **`HierarchicalEmbedding`**: Combines embeddings for s1 and s2 bits [model/kronos.py:221-221]().
- **`TemporalEmbedding`**: Processes time-related features (minute, hour, etc.) [model/kronos.py:222-222]().
- **`DependencyAwareLayer`**: Allows s2 prediction to depend on the s1 token of the same time step [model/kronos.py:248-248]().
- **`DualHead`**: Contains separate linear layers for s1 and s2 logit projection [model/kronos.py:250-250]().

**Sources:** [model/kronos.py:180-329](), [model/module.py:383-437]()

## Utility Functions

Supporting logic for inference and data preparation:

### `auto_regressive_inference(...)`
Implements the sliding window inference loop. It handles the iterative prediction of s1 then s2 tokens, updates the context window, and decodes the final sequence [model/kronos.py:389-441]().

### `sample_from_logits(logits, ...)`
Applies `temperature` scaling, `top_k`, and `top_p` (nucleus) filtering to the model output before sampling the next token [model/kronos.py:373-386]().

### `calc_time_stamps(x_timestamp)`
Extracts cyclic time features from a pandas Series of timestamps [model/kronos.py:444-451]().

**Sources:** [model/kronos.py:373-451]()

## KronosPredictor

The `KronosPredictor` class provides a high-level API that orchestrates the complete prediction pipeline, handling data preprocessing, normalization, and post-processing.

### Class Definition

```python
class KronosPredictor
```

### Key Methods

#### `predict(df, x_timestamp, y_timestamp, pred_len, ...)`
The primary entry point for users. It validates the input `DataFrame`, performs instance normalization, runs autoregressive inference, and denormalizes the results [model/kronos.py:470-521]().

### Data Processing Pipeline

The `KronosPredictor` implements a data processing pipeline that ensures the model receives normalized, stationary inputs:

**Prediction Pipeline Flow**
```mermaid
flowchart TD
    INPUT_DF["df: pandas.DataFrame<br/>OHLCV data"]
    VALIDATE["Data Validation<br/>Check price_cols + volume"]
    NORMALIZE["Instance Normalization<br/>x = (x - mean) / (std + 1e-5)"]
    TOKENIZE["self.tokenizer.encode(x, half=True)<br/>model/kronos.py:142"]
    GENERATE["auto_regressive_inference()<br/>model/kronos.py:389"]
    DECODE["self.tokenizer.decode(tokens, half=True)<br/>model/kronos.py:161"]
    DENORMALIZE["preds * (std + 1e-5) + mean<br/>Restore original scale"]
    OUTPUT_DF["pd.DataFrame(preds)"]
    
    INPUT_DF --> VALIDATE
    VALIDATE --> NORMALIZE
    NORMALIZE --> TOKENIZE
    TOKENIZE --> GENERATE
    GENERATE --> DECODE
    DECODE --> DENORMALIZE
    DENORMALIZE --> OUTPUT_DF
```

### Required Data Columns
The predictor expects `open`, `high`, `low`, `close`. It can optionally handle `volume` and `amount`. If `volume` is missing, it is filled with 0.0 [model/kronos.py:486-491]().

**Sources:** [model/kronos.py:456-521]()

## Class Interaction Workflow

The following diagram shows how the three core classes interact during a typical prediction workflow:

**Complete Prediction Workflow**
```mermaid
sequenceDiagram
    participant User
    participant KP as KronosPredictor
    participant KT as KronosTokenizer
    participant K as Kronos
    
    User->>KP: predict(df, timestamps, ...)
    KP->>KP: normalize_data(df)
    KP->>KT: encode(normalized_data, half=True)
    KT-->>KP: token_indices [s1_ids, s2_ids]
    
    loop pred_len times
        KP->>K: decode_s1(s1_ids, s2_ids, timestamps)
        K-->>KP: s1_logits, context
        KP->>KP: sample_from_logits(s1_logits)
        KP->>K: decode_s2(context, sampled_s1)
        K-->>KP: s2_logits
        KP->>KP: sample_from_logits(s2_logits)
        KP->>KP: append_tokens([s1_sample, s2_sample])
    end
    
    KP->>KT: decode(generated_tokens, half=True)
    KT-->>KP: continuous_predictions
    KP->>KP: denormalize_predictions()
    KP-->>User: predicted_dataframe
```

**Sources:** [model/kronos.py:389-441](), [model/kronos.py:470-521]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This page provides API reference documentation for the neural network modules that serve as building blocks for the Kronos system. These components are implemented in [model/module.py]() and are used by both `KronosTokenizer` and the `Kronos` transformer model.

For documentation on how these components are assembled into complete models, see [Core Architecture](#3). For information on the quantization algorithm, see [Binary Spherical Quantization](#9.1). For details on the hierarchical token system, see [Hierarchical Token Architecture](#9.2).

## Module Hierarchy

The following diagram shows how low-level modules compose into higher-level components:

```mermaid
graph TB
    subgraph "Atomic Modules"
        RMSNorm["RMSNorm<br/>model/module.py:257-268"]
        RoPE["RotaryPositionalEmbedding<br/>model/module.py:284-312"]
        FFN["FeedForward<br/>model/module.py:271-281"]
    end
    
    subgraph "Attention Layers"
        MHSA["MultiHeadAttentionWithRoPE<br/>model/module.py:315-353"]
        CrossAttn["MultiHeadCrossAttentionWithRoPE<br/>model/module.py:356-397"]
        
        RoPE -->|"used by"| MHSA
        RoPE -->|"used by"| CrossAttn
    end
    
    subgraph "Composite Blocks"
        TransBlock["TransformerBlock<br/>model/module.py:465-483"]
        DepLayer["DependencyAwareLayer<br/>model/module.py:446-462"]
        
        RMSNorm -->|"used by"| TransBlock
        MHSA -->|"used by"| TransBlock
        FFN -->|"used by"| TransBlock
        
        CrossAttn -->|"used by"| DepLayer
        RMSNorm -->|"used by"| DepLayer
    end
    
    subgraph "Quantization"
        BSphere["BinarySphericalQuantizer<br/>model/module.py:39-222"]
        BSQ["BSQuantizer<br/>model/module.py:225-254"]
        
        BSphere -->|"wrapped by"| BSQ
    end
    
    subgraph "Embeddings"
        HierEmbed["HierarchicalEmbedding<br/>model/module.py:400-443"]
        TempEmbed["TemporalEmbedding<br/>model/module.py:536-562"]
        FixedEmbed["FixedEmbedding<br/>model/module.py:516-533"]
        
        FixedEmbed -->|"optional in"| TempEmbed
    end
    
    subgraph "Output Heads"
        DualHead["DualHead<br/>model/module.py:486-513"]
    end
    
    TransBlock -.->|"used in"| KTokenizer["KronosTokenizer<br/>model/kronos.py:13"]
    TransBlock -.->|"used in"| KModel["Kronos Model<br/>model/kronos.py:183"]
    BSQ -.->|"used in"| KTokenizer
    HierEmbed -.->|"used in"| KModel
    TempEmbed -.->|"used in"| KModel
    DepLayer -.->|"used in"| KModel
    DualHead -.->|"used in"| KModel
```

**Sources:** [model/module.py:1-571](), [model/kronos.py:1-183]()

## Quantization Modules

### BinarySphericalQuantizer

The `BinarySphericalQuantizer` class implements the Binary Spherical Quantization algorithm, which converts continuous embeddings into binary codes using straight-through estimation with entropy regularization.

**Class Definition:** [model/module.py:39-222]()

#### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `embed_dim` | int | Dimensionality of the embedding space (total bits) |
| `beta` | float | Loss weight for commitment loss |
| `gamma0` | float | Loss weight for per-sample entropy penalty |
| `gamma` | float | Loss weight for codebook entropy regularization |
| `zeta` | float | Loss weight for entire entropy penalty |
| `group_size` | int | Size of subgroups for entropy approximation |
| `soft_entropy` | bool | Whether to use soft (differentiable) entropy |
| `l2_norm` | bool | Whether to apply L2 normalization to codes |
| `inv_temperature` | float | Inverse temperature for soft quantization |

#### Methods

**`quantize(z)`** - Converts continuous values to binary codes {-1, +1}:
- Input: `z` of shape `[batch, seq_len, embed_dim]` [model/module.py:82-89]()
- Output: Quantized codes with straight-through gradient

**`forward(z, collect_metrics=True)`** - Main forward pass:
- Input: `z` of shape `[batch, seq_len, embed_dim]`
- Output: Tuple of `(zq, loss, metrics_dict)` [model/module.py:124-129]()
- Loss includes commitment loss and entropy penalties [model/module.py:119-126]()

**`codes_to_indexes(zhat)`** - Converts binary codes to integer indices:
- Input: Binary codes in {-1, +1}
- Output: Integer indices in range `[0, 2^embed_dim)` [model/module.py:164-168]()

**`indexes_to_codes(indices)`** - Inverse operation, converts indices to binary codes [model/module.py:170-174]()

**Sources:** [model/module.py:39-222]()

### BSQuantizer

The `BSQuantizer` class wraps `BinarySphericalQuantizer` and adds support for hierarchical tokenization with separate s1 (coarse) and s2 (fine) bit groups.

**Class Definition:** [model/module.py:225-254]()

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `s1_bits` | int | Number of bits for coarse tokens |
| `s2_bits` | int | Number of bits for fine tokens |
| `beta` | float | Commitment loss weight |
| `gamma0` | float | Per-sample entropy weight |
| `gamma` | float | Codebook entropy weight |
| `zeta` | float | Total entropy penalty weight |
| `group_size` | int | Size of quantization groups |

#### Methods

**`forward(z, half=False, collect_metrics=True)`**:
- Input: `z` of shape `[batch, seq_len, s1_bits+s2_bits]`, L2-normalized internally
- Output: Tuple of `(bsq_loss, quantized, z_indices)` [model/module.py:245-254]()
- If `half=True`, `z_indices` is a list `[s1_indices, s2_indices]` [model/module.py:246-249]()
- If `half=False`, `z_indices` is a single tensor of combined indices [model/module.py:251]()

**Sources:** [model/module.py:225-254]()

## Attention Mechanisms

### RotaryPositionalEmbedding

Implements Rotary Position Embeddings (RoPE) for encoding positional information directly into attention queries and keys.

**Class Definition:** [model/module.py:284-312]()

```mermaid
graph LR
    Q["Query<br/>[B, H, L, D]"] --> Rotate["RoPE Rotation<br/>_rotate_half + cos/sin"]
    K["Key<br/>[B, H, L, D]"] --> Rotate
    
    Rotate --> QR["Rotated Q<br/>[B, H, L, D]"]
    Rotate --> KR["Rotated K<br/>[B, H, L, D]"]
    
    SeqLen["Sequence Length"] --> Cache["Cache cos/sin<br/>_update_cos_sin_cache"]
    Cache --> Rotate
```

#### Methods

**`forward(q, k)`**:
- Input: Query and key tensors of shape `[batch, n_heads, seq_len, head_dim]` [model/module.py:307]()
- Output: Tuple of `(rotated_q, rotated_k)` with same shapes [model/module.py:312]()
- Caches `cos` and `sin` embeddings for efficiency [model/module.py:299-305]()

**Sources:** [model/module.py:284-312]()

### MultiHeadAttentionWithRoPE

Multi-head self-attention with RoPE positional encoding and causal masking.

**Class Definition:** [model/module.py:315-353]()

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_model` | int | Model dimension |
| `n_heads` | int | Number of attention heads |
| `attn_dropout_p` | float | Dropout probability for attention weights |
| `resid_dropout_p` | float | Dropout probability for residual connection |

#### Methods

**`forward(x, key_padding_mask=None)`**:
- Input: `x` of shape `[batch, seq_len, d_model]`
- Input (optional): `key_padding_mask` of shape `[batch, seq_len]` (1 = masked)
- Output: Attention output of shape `[batch, seq_len, d_model]` [model/module.py:353]()
- Uses `F.scaled_dot_product_attention` with causal masking [model/module.py:346-352]()

**Sources:** [model/module.py:315-353]()

### MultiHeadCrossAttentionWithRoPE

Multi-head cross-attention for attending to a different sequence (e.g., in dependency-aware layers).

**Class Definition:** [model/module.py:356-397]()

#### Methods

**`forward(query, key, value, key_padding_mask=None)`**:
- Input: `query` of shape `[batch, q_len, d_model]`
- Input: `key`, `value` of shape `[batch, kv_len, d_model]`
- Output: Cross-attention output of shape `[batch, q_len, d_model]` [model/module.py:397]()
- Uses causal masking only during training [model/module.py:390]()

**Sources:** [model/module.py:356-397]()

## Transformer Building Blocks

### TransformerBlock

Standard transformer block with pre-normalization, self-attention, and feed-forward layers.

**Class Definition:** [model/module.py:465-483]()

```mermaid
graph TB
    Input["x<br/>[B, L, D]"] --> Norm1["RMSNorm<br/>norm1"]
    Norm1 --> SelfAttn["MultiHeadAttentionWithRoPE<br/>self_attn"]
    SelfAttn --> Add1["Residual Add"]
    Input --> Add1
    
    Add1 --> Norm2["RMSNorm<br/>norm2"]
    Norm2 --> FFN["FeedForward<br/>ffn"]
    FFN --> Add2["Residual Add"]
    Add1 --> Add2
    
    Add2 --> Output["Output<br/>[B, L, D]"]
```

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_model` | int | - | Model dimension |
| `n_heads` | int | - | Number of attention heads |
| `ff_dim` | int | 1024 | Feed-forward hidden dimension |
| `ffn_dropout_p` | float | 0.0 | FFN dropout probability |
| `attn_dropout_p` | float | 0.0 | Attention dropout probability |
| `resid_dropout_p` | float | 0.0 | Residual dropout probability |

#### Methods

**`forward(x, key_padding_mask=None)`**:
- Input: `x` of shape `[batch, seq_len, d_model]`
- Output: Transformed `x` of same shape [model/module.py:483]()
- Applies: Norm → Attention → Residual → Norm → FFN → Residual [model/module.py:479-482]()

**Sources:** [model/module.py:465-483]()

### FeedForward

SwiGLU-style feed-forward network with gating mechanism.

**Class Definition:** [model/module.py:271-281]()

#### Architecture

The feed-forward layer implements: `Dropout(W2(SiLU(W1(x)) * W3(x)))` [model/module.py:281]()

This is a variant of the Gated Linear Unit (GLU) that uses the SiLU (Swish) activation function.

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_model` | int | Input/output dimension |
| `ff_dim` | int | Hidden layer dimension |
| `ffn_dropout_p` | float | Dropout probability |

#### Linear Layers

- `w1`: `d_model → ff_dim` (gate path) [model/module.py:275]()
- `w3`: `d_model → ff_dim` (value path) [model/module.py:276]()
- `w2`: `ff_dim → d_model` (output projection) [model/module.py:277]()

**Sources:** [model/module.py:271-281]()

### RMSNorm

Root Mean Square Layer Normalization, a simpler alternative to LayerNorm that normalizes using only the RMS statistic.

**Class Definition:** [model/module.py:257-268]()

#### Formula

For input `x`, computes: `x * rsqrt(mean(x^2) + eps) * weight` [model/module.py:267-268]()

Where:
- `rsqrt` is reciprocal square root
- `weight` is a learnable scaling parameter

#### Methods

**`forward(x)`**:
- Input: Any shape
- Output: Same shape as input, normalized [model/module.py:268]()

**Sources:** [model/module.py:257-268]()

## Embedding Modules

### HierarchicalEmbedding

Embeds hierarchical tokens (s1 and s2) and fuses them into a unified representation.

**Class Definition:** [model/module.py:400-443]()

```mermaid
graph TB
    Input["Token IDs<br/>[B, L]"] --> Split["split_token<br/>Extract s1/s2 bits"]
    
    Split --> S1["s1_ids<br/>Coarse tokens"]
    Split --> S2["s2_ids<br/>Fine tokens"]
    
    S1 --> Emb1["emb_s1<br/>Embedding(2^s1_bits, D)"]
    S2 --> Emb2["emb_s2<br/>Embedding(2^s2_bits, D)"]
    
    Emb1 --> Scale1["× sqrt(D)"]
    Emb2 --> Scale2["× sqrt(D)"]
    
    Scale1 --> Concat["Concatenate<br/>[B, L, 2D]"]
    Scale2 --> Concat
    
    Concat --> Proj["fusion_proj<br/>Linear(2D, D)"]
    
    Proj --> Output["Output<br/>[B, L, D]"]
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `s1_bits` | int | Number of bits for coarse tokens |
| `s2_bits` | int | Number of bits for fine tokens |
| `d_model` | int | Embedding dimension |

#### Methods

**`split_token(token_ids, s2_bits)`** - Static utility to split composite token IDs:
- Input: `token_ids` of shape `[batch, seq_len]`, values in `[0, 2^(s1_bits+s2_bits))`
- Output: Tuple of `(s1_ids, s2_ids)`, each of shape `[batch, seq_len]` [model/module.py:414-416]()
- Uses bitwise operations: `s2_ids = token_ids & ((1 << s2_bits) - 1)`
- And: `s1_ids = token_ids >> s2_bits`

**`forward(token_ids)`**:
- Input: Either a composite `token_ids` tensor or tuple `(s1_ids, s2_ids)` [model/module.py:423-428]()
- Output: Fused embedding of shape `[batch, seq_len, d_model]` [model/module.py:443]()

**Sources:** [model/module.py:400-443]()

### TemporalEmbedding

Embeds temporal features (minute, hour, weekday, day, month) for time series data.

**Class Definition:** [model/module.py:536-562]()

#### Architecture

Creates separate embeddings for five temporal granularities:

| Feature | Vocabulary Size | Description |
|---------|-----------------|-------------|
| Minute | 60 | Minute of the hour (0-59) |
| Hour | 24 | Hour of the day (0-23) |
| Weekday | 7 | Day of the week (0-6) |
| Day | 32 | Day of the month (1-31) |
| Month | 13 | Month of the year (1-12) |

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_model` | int | Embedding dimension for each temporal feature |
| `learn_pe` | bool | If True, uses learnable embeddings; if False, uses fixed sinusoidal embeddings |

#### Methods

**`forward(x)`**:
- Input: `x` of shape `[batch, seq_len, 5]` containing `[minute, hour, weekday, day, month]`
- Output: Sum of all temporal embeddings, shape `[batch, seq_len, d_model]` [model/module.py:562]()

**Sources:** [model/module.py:536-562]()

### FixedEmbedding

Non-learnable sinusoidal position embeddings, based on the Transformer original paper.

**Class Definition:** [model/module.py:516-533]()

#### Formula

For position `pos` and dimension `i`:
- `w[pos, 2i] = sin(pos / 10000^(2i/d_model))`
- `w[pos, 2i+1] = cos(pos / 10000^(2i/d_model))`

#### Methods

**`forward(x)`**:
- Input: Integer indices of shape `[batch, seq_len]`
- Output: Fixed embeddings of shape `[batch, seq_len, d_model]` [model/module.py:533]()
- Gradients are detached (no backpropagation) [model/module.py:532]()

**Sources:** [model/module.py:516-533]()

## Specialized Layers

### DependencyAwareLayer

Enables one token stream (e.g., s2) to attend to another token stream (e.g., s1) using cross-attention, implementing hierarchical dependency.

**Class Definition:** [model/module.py:446-462]()

```mermaid
graph LR
    Hidden["hidden_states<br/>Context (e.g., s1)<br/>[B, L, D]"] --> CrossAttn["MultiHeadCrossAttentionWithRoPE<br/>cross_attn"]
    Sibling["sibling_embed<br/>Query (e.g., s2)<br/>[B, L, D]"] --> CrossAttn
    
    CrossAttn --> Add["Residual Add"]
    Hidden --> Add
    
    Add --> Norm["RMSNorm<br/>norm"]
    Norm --> Output["Output<br/>[B, L, D]"]
```

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_model` | int | - | Model dimension |
| `n_heads` | int | 4 | Number of attention heads |
| `attn_dropout_p` | float | 0.0 | Attention dropout |
| `resid_dropout` | float | 0.0 | Residual dropout |

#### Methods

**`forward(hidden_states, sibling_embed, key_padding_mask=None)`**:
- Input: `hidden_states` (context) of shape `[batch, seq_len, d_model]`
- Input: `sibling_embed` (query) of shape `[batch, seq_len, d_model]`
- Output: Updated `hidden_states` of shape `[batch, seq_len, d_model]` [model/module.py:462]()
- The `sibling_embed` attends to `hidden_states` via cross-attention [model/module.py:460]()

**Usage Pattern:** In the Kronos model, this allows s2 (fine) tokens to condition on s1 (coarse) tokens during prediction.

**Sources:** [model/module.py:446-462]()

### DualHead

Output head that produces separate logits for s1 and s2 tokens, enabling hierarchical prediction.

**Class Definition:** [model/module.py:486-513]()

#### Architecture

```mermaid
graph TB
    Input["Hidden States<br/>[B, L, D]"] --> Proj1["proj_s1<br/>Linear(D, 2^s1_bits)"]
    Input --> Proj2["proj_s2<br/>Linear(D, 2^s2_bits)"]
    
    Proj1 --> Logits1["s1_logits<br/>[B, L, 2^s1_bits]"]
    Proj2 --> Logits2["s2_logits<br/>[B, L, 2^s2_bits]"]
    
    Logits1 --> Loss["compute_loss<br/>CE Loss"]
    Logits2 --> Loss
    Targets1["s1_targets<br/>[B, L]"] --> Loss
    Targets2["s2_targets<br/>[B, L]"] --> Loss
    
    Loss --> Output["Combined Loss"]
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `s1_bits` | int | Number of bits for coarse tokens (vocab_s1 = 2^s1_bits) |
| `s2_bits` | int | Number of bits for fine tokens (vocab_s2 = 2^s2_bits) |
| `d_model` | int | Input dimension |

#### Methods

**`forward(x)`** - Returns s1 logits:
- Input: `x` of shape `[batch, seq_len, d_model]`
- Output: `s1_logits` of shape `[batch, seq_len, vocab_s1]` [model/module.py:495]()

**`cond_forward(x2)`** - Returns s2 logits conditioned on s1:
- Input: `x2` of shape `[batch, seq_len, d_model]`
- Output: `s2_logits` of shape `[batch, seq_len, vocab_s2]` [model/module.py:498]()

**`compute_loss(s1_logits, s2_logits, s1_targets, s2_targets, padding_mask=None)`**:
- Computes cross-entropy loss for both token types [model/module.py:507-508]()
- Returns tuple: `(combined_loss, ce_s1, ce_s2)` [model/module.py:513]()
- Combined loss is the average of s1 and s2 losses [model/module.py:511]()
- Supports padding mask for variable-length sequences [model/module.py:503-504]()

**Sources:** [model/module.py:486-513]()

## Component Usage Map

The following table summarizes which components are used by each major model:

| Component | Used in KronosTokenizer | Used in Kronos Model | Purpose |
|-----------|-------------------------|----------------------|---------|
| `TransformerBlock` | ✓ (encoder/decoder) [model/kronos.py:61,66]() | ✓ (main layers) [model/kronos.py:228]() | Self-attention + FFN |
| `BSQuantizer` | ✓ (quantization) [model/kronos.py:72]() | ✗ | Tokenization |
| `HierarchicalEmbedding` | ✗ | ✓ [model/kronos.py:220]() | Input embedding |
| `TemporalEmbedding` | ✗ | ✓ [model/kronos.py:221]() | Time features |
| `DependencyAwareLayer` | ✗ | ✓ [model/kronos.py:234]() | s2 conditions on s1 |
| `DualHead` | ✗ | ✓ [model/kronos.py:238]() | Output prediction |
| `RMSNorm` | ✓ | ✓ | Normalization |
| `MultiHeadAttentionWithRoPE` | ✓ | ✓ | Self-attention |
| `FeedForward` | ✓ | ✓ | Point-wise FFN |

**Sources:** [model/module.py:1-571](), [model/kronos.py:1-250]()

## Differentiable Entropy Function

For advanced usage in quantization, the module provides `DifferentiableEntropyFunction` and `codebook_entropy` for computing entropy regularization with custom gradients.

**Class Definition:** [model/module.py:10-36]()

**Function:** `codebook_entropy(zq, basis, K, eps=1e-4)` - Computes entropy of the codebook distribution:
- Input: `zq` - Quantized codes in {-1, +1}
- Input: `basis` - Powers of 2 for index conversion
- Input: `K` - Number of bits
- Output: Scalar entropy value `H` [model/module.py:24]()
- Custom backward pass for gradient computation [model/module.py:27-32]()

This is used internally by `BinarySphericalQuantizer` for entropy-based regularization [model/module.py:115]().

**Sources:** [model/module.py:10-36]()

---

# Page: Configuration Classes

# Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/config.py](finetune/config.py)
- [finetune_csv/config_loader.py](finetune_csv/config_loader.py)
- [finetune_csv/configs/config_ali09988_candle-5min.yaml](finetune_csv/configs/config_ali09988_candle-5min.yaml)

</details>



This page provides API reference documentation for the configuration management classes used in Kronos fine-tuning workflows. These classes handle loading, parsing, and validating YAML configuration files, as well as computing derived paths and providing structured access to configuration parameters.

For a conceptual overview of the configuration system and its usage in fine-tuning workflows, see [Configuration System](#4.3). For the complete fine-tuning pipeline that uses these classes, see [Sequential Training Pipeline](#4.4).

## Overview

The configuration system consists of two primary classes that work together to manage fine-tuning parameters:

- **ConfigLoader**: A low-level utility for YAML parsing, nested dictionary access, and dynamic path template resolution.
- **CustomFinetuneConfig**: A high-level, typed interface that consumes `ConfigLoader` to provide specific attributes for data, training, and model paths.

The following diagram illustrates the relationship between configuration files, the loader classes, and the training scripts:

Title: Configuration System Entity Relationship
```mermaid
graph TB
    subgraph "Configuration Files"
        YAML["config.yaml<br/>YAML Configuration File"]
    end
    
    subgraph "Configuration Classes"
        ConfigLoader["ConfigLoader<br/>(finetune_csv/config_loader.py)<br/>Low-level YAML parser<br/>Path resolution"]
        CustomFinetuneConfig["CustomFinetuneConfig<br/>(finetune_csv/config_loader.py)<br/>High-level interface<br/>Typed attributes"]
        QlibConfig["Config<br/>(finetune/config.py)<br/>Hardcoded Qlib-specific settings"]
    end
    
    subgraph "Training Scripts"
        Sequential["train_sequential.py"]
        TokenizerTrain["Tokenizer Training"]
        BaseModelTrain["Basemodel Training"]
    end
    
    YAML -->|"yaml.safe_load()"| ConfigLoader
    ConfigLoader -->|"self.loader"| CustomFinetuneConfig
    CustomFinetuneConfig -->|"get_tokenizer_config()"| TokenizerTrain
    CustomFinetuneConfig -->|"get_basemodel_config()"| BaseModelTrain
    TokenizerTrain --> Sequential
    BaseModelTrain --> Sequential
```

Sources: [finetune_csv/config_loader.py:6-268](), [finetune/config.py:3-132]()

## ConfigLoader Class

The `ConfigLoader` class provides low-level YAML parsing and path template resolution. It is defined at [finetune_csv/config_loader.py:6-107]().

### Class Definition

**Class**: `ConfigLoader` [finetune_csv/config_loader.py:6-107]()

**Constructor**: `__init__(self, config_path: str)` [finetune_csv/config_loader.py:8-11]()

**Parameters**:
- `config_path`: Path to the YAML configuration file.

**Attributes**:
- `config_path`: Stored path to the configuration file.
- `config`: Parsed configuration dictionary with resolved paths.

### Key Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `_load_config()` | `Dict[str, Any]` | Loads YAML file and resolves dynamic paths. [finetune_csv/config_loader.py:13-23]() |
| `_resolve_dynamic_paths(config)` | `Dict[str, Any]` | Replaces `{exp_name}` templates and empty strings. [finetune_csv/config_loader.py:25-49]() |
| `get(key, default=None)` | `Any` | Gets nested config value using dot notation (e.g., `data.clip`). [finetune_csv/config_loader.py:51-61]() |
| `update_config(updates)` | `None` | Updates configuration with nested dictionary merge. [finetune_csv/config_loader.py:81-91]() |
| `save_config(save_path=None)` | `None` | Saves current configuration to YAML file. [finetune_csv/config_loader.py:93-99]() |

Sources: [finetune_csv/config_loader.py:6-107]()

### Path Resolution Algorithm

The path resolution mechanism handles two patterns to ensure experiment directories are structured consistently:

Title: Path Template Resolution Logic
```mermaid
graph LR
    subgraph "Input Patterns"
        Empty["Empty String: ''"]
        Template["Template: '/path/{exp_name}/model'"]
    end
    
    subgraph "Resolution Process"
        CheckEmpty{"Value == ''?"}
        CheckTemplate{"Contains {exp_name}?"}
        UseTemplate["Use default template"]
        ReplaceTemplate["Replace {exp_name}"]
    end
    
    subgraph "Output"
        FullPath["Resolved Full Path"]
    end
    
    Empty --> CheckEmpty
    Template --> CheckTemplate
    
    CheckEmpty -->|Yes| UseTemplate
    CheckEmpty -->|No| CheckTemplate
    
    CheckTemplate -->|Yes| ReplaceTemplate
    CheckTemplate -->|No| FullPath
    
    UseTemplate --> FullPath
    ReplaceTemplate --> FullPath
```

1. **Empty String Pattern**: If a path field is empty (`""`), the system generates a default path based on `base_path` and `exp_name`. [finetune_csv/config_loader.py:42-43]()
2. **Template Pattern**: If a path contains `{exp_name}`, it is replaced with the actual experiment name using `.format()`. [finetune_csv/config_loader.py:46-47]()

**Default Templates** [finetune_csv/config_loader.py:32-35]():
- `base_save_path`: `{base_path}/{exp_name}`
- `finetuned_tokenizer`: `{base_path}/{exp_name}/tokenizer/best_model`

Sources: [finetune_csv/config_loader.py:25-49](), [finetune_csv/configs/config_ali09988_candle-5min.yaml:44-51]()

## CustomFinetuneConfig Class

The `CustomFinetuneConfig` class provides a high-level, typed interface for accessing fine-tuning configuration. It is defined at [finetune_csv/config_loader.py:109-268]().

### Configuration Attributes

The class maps YAML sections to class attributes during initialization in `_load_all_configs()`. [finetune_csv/config_loader.py:119-183]()

#### Data Configuration Attributes
- `data_path`: Path to CSV data file. [finetune_csv/config_loader.py:122]()
- `lookback_window`: Number of historical time steps (default: 512). [finetune_csv/config_loader.py:123]()
- `predict_window`: Number of future time steps to predict (default: 48). [finetune_csv/config_loader.py:124]()
- `clip`: Value clipping threshold for normalization (default: 5.0). [finetune_csv/config_loader.py:126]()

#### Training Configuration Attributes
- `tokenizer_epochs` / `basemodel_epochs`: Training epochs for each stage. [finetune_csv/config_loader.py:134-135]()
- `tokenizer_learning_rate`: Default 2e-4. [finetune_csv/config_loader.py:146]()
- `predictor_learning_rate`: Default 4e-5. [finetune_csv/config_loader.py:147]()
- `accumulation_steps`: Gradient accumulation steps. [finetune_csv/config_loader.py:151]()

#### Model Path Attributes
- `pretrained_tokenizer_path`: Path to base tokenizer weights. [finetune_csv/config_loader.py:155]()
- `pretrained_predictor_path`: Path to base model weights. [finetune_csv/config_loader.py:156]()
- `finetuned_tokenizer_path`: Path to the tokenizer after Stage 1 fine-tuning. [finetune_csv/config_loader.py:160]()

Sources: [finetune_csv/config_loader.py:109-183](), [finetune_csv/configs/config_ali09988_candle-5min.yaml:4-32]()

### Training Interface Methods

The class provides methods to export dictionaries specifically for the Tokenizer and Predictor training phases:

- **get_tokenizer_config()**: Extracts parameters for tokenizer training, setting `epochs` to `tokenizer_epochs` and `learning_rate` to `tokenizer_learning_rate`. [finetune_csv/config_loader.py:192-216]()
- **get_basemodel_config()**: Extracts parameters for predictor training. Crucially, it sets `pretrained_tokenizer_path` to the value of `finetuned_tokenizer_path` to ensure the predictor uses the newly adapted tokenizer. [finetune_csv/config_loader.py:218-243]()

Sources: [finetune_csv/config_loader.py:192-243]()

## Qlib Configuration (finetune/config.py)

For the Qlib-based fine-tuning pipeline, a standalone `Config` class is used. Unlike the YAML-based `CustomFinetuneConfig`, this class typically uses hardcoded values and is designed for the A-share market data workflow.

### Key Qlib Parameters
- `qlib_data_path`: Path to Qlib binary data (e.g., `~/.qlib/qlib_data/cn_data`). [finetune/config.py:13]()
- `instrument`: Market index (e.g., `csi300`). [finetune/config.py:14]()
- `feature_list`: Columns used from Qlib (open, high, low, close, vol, amt). [finetune/config.py:26]()
- `backtest_n_symbol_hold`: Portfolio size for backtesting (default: 50). [finetune/config.py:112]()

### Inference Parameters
The Qlib config also defines sampling parameters used during the prediction phase of backtesting:
- `inference_T`: Temperature (0.6). [finetune/config.py:115]()
- `inference_top_p`: Top-p sampling (0.9). [finetune/config.py:116]()
- `inference_sample_count`: Number of samples per prediction (5). [finetune/config.py:118]()

Sources: [finetune/config.py:1-132]()

## YAML Configuration Structure

The YAML configuration file used by `ConfigLoader` is organized into several functional blocks:

Title: YAML Configuration Block Mapping
```mermaid
graph TB
    subgraph "config.yaml"
        Data["data:<br/>Window sizes, paths, clipping"]
        Training["training:<br/>Learning rates, epochs, batch size"]
        ModelPaths["model_paths:<br/>Pretrained & save locations"]
        Experiment["experiment:<br/>Flow control (train_tokenizer, etc.)"]
        Device["device:<br/>CUDA/DDP settings"]
    end

    Data --- Data_Code["CustomFinetuneConfig.data_path<br/>CustomFinetuneConfig.lookback_window"]
    Training --- Training_Code["CustomFinetuneConfig.tokenizer_learning_rate<br/>CustomFinetuneConfig.batch_size"]
    ModelPaths --- Model_Code["CustomFinetuneConfig.exp_name<br/>CustomFinetuneConfig.base_save_path"]
```

Sources: [finetune_csv/configs/config_ali09988_candle-5min.yaml:1-73](), [finetune_csv/config_loader.py:121-183]()

### Complete Configuration Template

A minimal valid configuration requires these sections as defined in the template:

```yaml
data:
  data_path: "/path/to/data.csv"
  lookback_window: 512
  predict_window: 48

training:
  tokenizer_epochs: 30
  basemodel_epochs: 20
  batch_size: 32
  tokenizer_learning_rate: 0.0002
  predictor_learning_rate: 0.000001

model_paths:
  pretrained_tokenizer: "/path/to/base_tok"
  pretrained_predictor: "/path/to/base_model"
  exp_name: "my_experiment"
  base_path: "/path/to/outputs"
```

Sources: [finetune_csv/configs/config_ali09988_candle-5min.yaml:1-73]()

---

# Page: Data Processing Utilities

# Data Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/dataset.py](finetune/dataset.py)
- [finetune/utils/__init__.py](finetune/utils/__init__.py)
- [finetune/utils/training_utils.py](finetune/utils/training_utils.py)

</details>



This page provides the API reference for the data loading, preprocessing, and utility modules used within the Kronos framework. These utilities handle the transformation of raw financial time series into normalized, windowed tensors suitable for training and inference.

## QlibDataset Class

The `QlibDataset` class is a specialized PyTorch `Dataset` designed for handling financial time series data formatted for the Qlib ecosystem. It implements a sliding window mechanism with strict temporal normalization to prevent data leakage.

### Implementation Details

The dataset pre-computes all valid starting indices for sliding windows across all available symbols during initialization [finetune/dataset.py:50-70](). This approach allows for efficient random sampling during training while ensuring that every sample contains a complete sequence of lookback and prediction windows.

```mermaid
graph TD
    subgraph "Initialization [__init__]"
        A["Load pickle data"] --> B["Iterate Symbols"]
        B --> C["Calculate Window Size"]
        C --> D["Pre-compute start_indices"]
        D --> E["Generate Time Features"]
    end

    subgraph "Item Retrieval [__getitem__]"
        F["Random Sample Index"] --> G["Extract Window df.iloc"]
        G --> H["Split Features & Stamps"]
        H --> I["Calculate Mean/Std on Lookback"]
        I --> J["Normalize & Clip Sequence"]
        J --> K["Return (x_tensor, x_stamp_tensor)"]
    end

    C -- "lookback + predict + 1" --> D
    I -- "Prevent Leakage" --> J
```

**Key Class Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `self.data` | `dict` | Mapping of symbol strings to DataFrames containing OHLCV and time features [finetune/dataset.py:41-42](). |
| `self.indices` | `list[tuple]` | A flat list of `(symbol, start_index)` pairs representing all valid windows [finetune/dataset.py:51-70](). |
| `self.window` | `int` | Total sequence length: `lookback_window + predict_window + 1` [finetune/dataset.py:44](). |
| `self.py_rng` | `random.Random` | Dedicated random number generator for sampling, initialized with a fixed seed [finetune/dataset.py:31-32](). |

### Normalization Logic

To ensure the model learns relative price movements rather than absolute values, `QlibDataset` applies Z-score normalization. Crucially, the mean and standard deviation are calculated **only** on the lookback portion of the window [finetune/dataset.py:107-113]().

1.  **Mean/Std Calculation**: Computed on `x[:lookback_window]` [finetune/dataset.py:112-113]().
2.  **Normalization**: `(x - x_mean) / (x_std + 1e-5)` applied to the full window [finetune/dataset.py:116]().
3.  **Clipping**: The normalized values are clipped using `config.clip` to mitigate the impact of extreme outliers [finetune/dataset.py:117]().

Sources: [finetune/dataset.py:9-123]()

## Distributed Training Utilities

The `training_utils.py` module provides essential functions for Distributed Data Parallel (DDP) environments, ensuring consistent state across multiple GPU processes.

### DDP Environment Setup

The `setup_ddp` function initializes the process group using the NCCL backend, which is optimized for NVIDIA GPUs.

```mermaid
sequenceDiagram
    participant Launcher as torchrun
    participant Process as setup_ddp()
    participant DDP as torch.distributed

    Launcher->>Process: Set ENV (RANK, WORLD_SIZE, LOCAL_RANK)
    Process->>DDP: init_process_group(backend="nccl")
    Process->>Process: torch.cuda.set_device(local_rank)
    Process-->>Launcher: Return (rank, world_size, local_rank)
```

**Function Reference:**

*   **`setup_ddp()`**: Initializes the distributed environment and sets the CUDA device for the local process [finetune/utils/training_utils.py:9-32]().
*   **`cleanup_ddp()`**: Safely destroys the process group upon training completion [finetune/utils/training_utils.py:35-39]().
*   **`reduce_tensor(tensor, world_size, op)`**: Aggregates tensors (e.g., loss values) across all distributed ranks using `all_reduce` [finetune/utils/training_utils.py:83-102]().

Sources: [finetune/utils/training_utils.py:9-102]()

## General Purpose Utilities

### Reproducibility
The `set_seed` function ensures deterministic behavior across `random`, `numpy`, and `torch`. It adjusts the seed based on the process `rank` to ensure that different DDP workers do not receive identical data samples while remaining reproducible as a collective [finetune/utils/training_utils.py:41-60]().

### Model Inspection
The `get_model_size` function provides a human-readable string (e.g., "1.2M", "500.0K") representing the total number of trainable parameters in a `torch.nn.Module` [finetune/utils/training_utils.py:62-80]().

### Data Flow from Raw to Tensor

The following diagram illustrates how raw data is processed through the utilities into the final format consumed by the Transformer.

```mermaid
graph LR
    subgraph "Natural Language / Domain Space"
        RAW["Raw CSV/Qlib Data"]
        NORM["Lookback Normalization"]
        WINDOW["Sliding Window"]
    end

    subgraph "Code Entity Space"
        RAW --> DS["QlibDataset.__init__"]
        DS --> PKL["pickle.load() [line 42]"]
        PKL --> GET["QlibDataset.__getitem__ [line 92]"]
        GET --> CALC["np.mean / np.std [line 112]"]
        CALC --> TENSOR["torch.from_numpy [line 120]"]
    end

    subgraph "Model Input"
        TENSOR --> X["x_tensor (Features)"]
        TENSOR --> XS["x_stamp_tensor (Time)"]
    end
```

Sources: [finetune/dataset.py:41-42](), [finetune/dataset.py:92-123](), [finetune/utils/training_utils.py:41-60]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This page covers advanced architectural concepts and implementation details for the Kronos system. It provides deep dives into the core technologies that enable high-fidelity financial time-series forecasting, including binary spherical quantization, hierarchical token structures, and specialized inference mechanisms.

For basic usage patterns and API reference, see [Getting Started](#2) and [API Reference](#8). For architectural details about the core components, see [Core Architecture](#3).

## Binary Spherical Quantization

Kronos utilizes **Binary Spherical Quantization (BSQuantizer)** to map continuous financial data into a discrete latent space. Unlike standard VQ-VAE approaches, BSQ maps vectors onto a hypersphere and uses binary codes, which significantly improves training stability and codebook utilization for noisy financial sequences.

The implementation features a differentiable entropy function to maintain high codebook entropy, ensuring that the model utilizes the full capacity of its discrete representations.

For details, see [Binary Spherical Quantization](#9.1).

### Quantization Logic and Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Continuous Input"]
        B["Binary Mapping"]
        C["Entropy Regularization"]
        D["Discrete Indices"]
    end

    subgraph "Code Entity Space"
        A --- E["x (torch.Tensor)"]
        E --> F["KronosTokenizer.encode()"]
        F --> G["BinarySphericalQuantizer.forward()"]
        G --> H["BinarySphericalQuantizer.quantize()"]
        H --- B
        G --> I["DifferentiableEntropyFunction"]
        I --- C
        G --> J["z_indices"]
        J --- D
    end
```
**Sources:** [model/kronos.py:13-178](), [model/module.py:10-156]()

## Hierarchical Token Architecture

To handle the multi-scale nature of financial markets, Kronos employs a **Hierarchical Token Architecture**. Instead of a single flat token, each time step is represented by a split bit-string ($s1$ and $s2$ bits). 

- **s1 bits**: Capture coarse-grained, structural information.
- **s2 bits**: Capture fine-grained, high-frequency details.

The model uses a dependency-aware prediction mechanism where $s2$ tokens are conditioned on the predicted $s1$ tokens of the same time step, mirroring the "coarse-to-fine" nature of market movements.

For details, see [Hierarchical Token Architecture](#9.2).

**Sources:** [model/kronos.py:53-55](), [model/kronos.py:98-113](), [model/kronos.py:183-201]()

## Auto-Regressive Inference

Inference in Kronos is performed auto-regressively, where the model predicts the next hierarchical token ($s1$, then $s2$) and appends it to the sequence for the next step. This process includes a sliding window mechanism to maintain context over long prediction horizons.

The inference loop is optimized for efficiency and supports batch processing of multiple time series simultaneously.

For details, see [Auto-Regressive Inference](#9.3).

**Sources:** [model/kronos.py:389-441]()

## Probabilistic Forecasting

Kronos is a probabilistic model. Instead of a single point estimate, it generates a distribution of possible futures. This is achieved through stochastic sampling from the predicted logits using techniques such as:
- **Temperature Scaling**: Controls the "creativity" or randomness of predictions.
- **Top-p (Nucleus) Sampling**: Filters the tail of the distribution to ensure valid token selection.
- **Ensemble Prediction**: Generating multiple paths (`sample_count`) to quantify uncertainty.

For details, see [Probabilistic Forecasting](#9.4).

### Forecasting Flow and Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Logit Scaling"]
        B["Nucleus Filtering"]
        C["Stochastic Sampling"]
        D["Path Aggregation"]
    end

    subgraph "Code Entity Space"
        A --- E["T (temperature)"]
        B --- F["top_p_top_k_filtering()"]
        C --- G["torch.multinomial()"]
        D --- H["sample_count"]
        
        I["auto_regressive_inference()"] --> J["sample_from_logits()"]
        J --> E
        J --> F
        F --> G
        I --> H
    end
```
**Sources:** [model/kronos.py:331-387](), [model/kronos.py:396-441]()

## Rotary Position Embeddings (RoPE)

Unlike standard Transformers that use absolute or relative position biases, Kronos implements **Rotary Position Embeddings (RoPE)** within its attention layers. RoPE encodes positional information by rotating the query and key representations, which allows the model to better generalize to sequence lengths beyond those seen during training and maintains relative distance relationships in time-series data.

For details, see [Rotary Position Embeddings](#9.5).

**Sources:** [model/module.py:541-576](), [model/module.py:615-635]()

---

# Page: Binary Spherical Quantization

# Binary Spherical Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



## Purpose and Scope

This page provides technical documentation for the Binary Spherical Quantization (BSQ) system used in Kronos for vector quantization. BSQ is the core quantization mechanism that converts continuous embedding vectors into discrete binary tokens, enabling efficient representation and transmission of financial time series data through the tokenizer-transformer pipeline.

For information about the overall tokenizer architecture that uses BSQ, see [KronosTokenizer](#3.1). For details on how quantized tokens are used in the transformer model, see [Kronos Model](#3.2).

**Sources:** [model/module.py:39-254](), [model/kronos.py:13-178]()

---

## Overview

Binary Spherical Quantization is a neural vector quantization technique that maps continuous embedding vectors to discrete binary codes on a hypersphere. The implementation in Kronos is based on the paper "Binary Spherical Quantization" (https://arxiv.org/pdf/2406.07548.pdf) and provides several key features:

- **Binary Codebook**: Each dimension is quantized to {-1, 1}, creating a codebook of size $2^K$ where $K$ is the embedding dimension.
- **Entropy Regularization**: Uses differentiable entropy computation to encourage codebook utilization.
- **Hierarchical Quantization**: Supports splitting into coarse (`s1`) and fine (`s2`) token representations.
- **L2 Normalization**: Optional normalization to project vectors onto a unit hypersphere.

**Sources:** [model/module.py:39-51](), [model/module.py:225-254]()

---

## System Architecture

```mermaid
graph TB
    Input["Continuous Embeddings<br/>(B, T, codebook_dim)"]
    
    subgraph "BinarySphericalQuantizer [model/module.py]"
        Quantize["quantize()<br/>Binarize to {-1, 1}"]
        SoftEntropy["soft_entropy_loss()<br/>Compute entropy penalties"]
        CodeToIdx["codes_to_indexes()<br/>Convert to integer indices"]
        IdxToCode["indexes_to_codes()<br/>Inverse mapping"]
    end
    
    subgraph "BSQuantizer [model/module.py]"
        Normalize["F.normalize()<br/>Project to unit sphere"]
        Split["Split into s1/s2 bits"]
        BitsToIdx["bits_to_indices()<br/>Binary to decimal"]
    end
    
    subgraph Outputs
        Quantized["Quantized Vectors<br/>Scaled binary codes"]
        Loss["BSQ Loss<br/>Commit + Entropy"]
        Indices["Token Indices<br/>[s1_ids, s2_ids]"]
    end
    
    Input --> Normalize
    Normalize --> Quantize
    Quantize --> SoftEntropy
    Quantize --> CodeToIdx
    Quantize --> Quantized
    SoftEntropy --> Loss
    CodeToIdx --> Split
    Split --> BitsToIdx
    BitsToIdx --> Indices
```

**Sources:** [model/module.py:39-254]()

---

## Class Hierarchy

```mermaid
graph TB
    Function["DifferentiableEntropyFunction [model/module.py]<br/>torch.autograd.Function"]
    BSQ["BinarySphericalQuantizer [model/module.py]<br/>nn.Module"]
    Wrapper["BSQuantizer [model/module.py]<br/>nn.Module"]
    Tokenizer["KronosTokenizer [model/kronos.py]<br/>nn.Module"]
    
    Function -->|"Used by"| BSQ
    BSQ -->|"Wrapped by"| Wrapper
    Wrapper -->|"Used in"| Tokenizer
    
    Function -.->|"codebook_entropy()"| FuncHelper["Helper function"]
    
    BSQ -->|"Internal buffers"| Basis["basis: 2^[K-1...0]<br/>group_basis: 2^[G-1...0]<br/>group_codebook"]
```

**Sources:** [model/module.py:10-36](), [model/module.py:39-223](), [model/module.py:225-254](), [model/kronos.py:40-72]()

---

## Key Parameters

The `BinarySphericalQuantizer` and `BSQuantizer` classes are configured with the following parameters:

| Parameter | Type | Purpose | Typical Value |
|-----------|------|---------|---------------|
| `embed_dim` / `s1_bits + s2_bits` | int | Total codebook dimension (K) | 9 (e.g., 5+4) |
| `s1_bits` | int | Coarse token bits | 5 (32 tokens) |
| `s2_bits` | int | Fine token bits | 4 (16 tokens) |
| `beta` | float | Commit loss weight | 0.25 |
| `gamma0` | float | Per-sample entropy penalty weight | 0.0 |
| `gamma` | float | Codebook entropy regularization weight | 1.0 |
| `zeta` | float | Overall entropy penalty scale | 1.0 |
| `group_size` | int | Subgroup size for entropy approximation | 9 |
| `l2_norm` | bool | Apply L2 normalization | True |
| `inv_temperature` | float | Softmax temperature for entropy | 1.0 |

**Sources:** [model/module.py:40-72](), [model/module.py:227-232]()

---

## Quantization Process

### Forward Pass Flow

```mermaid
graph LR
    Z["z: Continuous<br/>(B, T, K)"]
    
    subgraph "Quantization [quantize() method]"
        Threshold["Threshold at 0<br/>z > 0 → +1<br/>z ≤ 0 → -1"]
        STE["Straight-Through<br/>Estimator<br/>z + (zhat - z).detach()"]
    end
    
    subgraph Scaling
        Scale["Scale by<br/>1/sqrt(K)<br/>(if l2_norm=True)"]
    end
    
    subgraph Indexing
        Binary["Binary representation<br/>(zq + 1) / 2"]
        Basis["Dot with basis<br/>2^[K-1...0]"]
        Index["Integer index<br/>0 to 2^K-1"]
    end
    
    Z --> Threshold
    Threshold --> STE
    STE --> Scale
    Scale --> Binary
    Binary --> Basis
    Basis --> Index
    
    STE -.->|"zq"| Output["Quantized output"]
```

The quantization process in `BinarySphericalQuantizer.quantize()` implements:

1. **Binarization**: `zhat = sign(z)` where `sign(x) = 1` if `x > 0`, else `-1` [model/module.py:85-87]().
2. **Straight-Through Estimator (STE)**: `output = z + (zhat - z).detach()` to allow gradients to flow [model/module.py:88]().
3. **Scaling**: `zq = zhat / sqrt(K)` for normalized vectors [model/module.py:95-97]().
4. **Index Conversion**: `index = sum((zhat+1)/2 * 2^i)` to create integer token IDs [model/module.py:163-169]().

**Sources:** [model/module.py:82-88](), [model/module.py:163-169]()

---

## Hierarchical Token Split

The `BSQuantizer` wrapper provides hierarchical quantization by splitting the $K$-bit code into `s1` (coarse) and `s2` (fine) components:

```mermaid
graph TB
    Input["Normalized Embedding<br/>(B, T, s1_bits + s2_bits)"]
    BSQ["BinarySphericalQuantizer.forward()"]
    
    Input --> BSQ
    BSQ --> Quant["Quantized<br/>(B, T, K)"]
    
    Quant --> Split{"half=True?"}
    
    Split -->|Yes| S1["q_pre = quantized[:,:,:s1_bits]"]
    Split -->|Yes| S2["q_post = quantized[:,:,s1_bits:]"]
    
    S1 --> Idx1["bits_to_indices(q_pre)<br/>s1 token IDs"]
    S2 --> Idx2["bits_to_indices(q_post)<br/>s2 token IDs"]
    
    Split -->|No| Full["Full quantized vector"]
    Full --> IdxFull["bits_to_indices(quantized)<br/>Single token ID"]
    
    Idx1 --> Output["[s1_indices, s2_indices]"]
    Idx2 --> Output
    IdxFull --> OutputFull["Single index"]
```

**Implementation in `BSQuantizer.forward()`:**

```python
# Lines 245-254 in model/module.py
if half:
    q_pre = quantized[:, :, :self.s1_bits]
    q_post = quantized[:, :, self.s1_bits:]
    z_indices = [self.bits_to_indices(q_pre), self.bits_to_indices(q_post)]
else:
    z_indices = self.bits_to_indices(quantized)
```

**Sources:** [model/module.py:245-254](), [model/module.py:234-243]()

---

## Loss Functions

The BSQ training objective consists of three components:

### 1. Commit Loss

Forces encoder outputs to match the quantized representation:
$L_{commit} = \beta \cdot \mathbb{E}[||sg[z_q] - z||^2]$
where `sg` denotes stop-gradient and $z_q$ is the quantized output.

**Sources:** [model/module.py:119]()

### 2. Per-Sample Entropy Penalty

Encourages diverse bit usage within each sample (optional, controlled by `gamma0`):
$L_{persample} = \gamma_0 \cdot H_{persample}$
where $H_{persample}$ measures entropy of bit probabilities within each embedding.

**Sources:** [model/module.py:111](), [model/module.py:140-148]()

### 3. Codebook Entropy Regularization

Maximizes codebook utilization across the batch (controlled by `gamma`):
$L_{codebook} = -\gamma \cdot H_{codebook}$
where $H_{codebook}$ measures entropy of code usage across all samples.

**Sources:** [model/module.py:111](), [model/module.py:150-155]()

### Combined Loss

$L_{total} = L_{commit} + \zeta \cdot (L_{persample} + L_{codebook}) / temperature$

**Loss Computation Table:**

| Loss Component | Formula | Weight | Purpose |
|----------------|---------|--------|---------|
| Commit | `β * mean((zq.detach() - z)²)` | `beta=0.25` | Commitment to quantized values |
| Per-sample Entropy | `γ₀ * sum(H(p_i))` | `gamma0=0.0` | Bit diversity per sample |
| Codebook Entropy | `-γ * sum(H(p_group))` | `gamma=1.0` | Codebook utilization |
| Total | `commit + zeta * entropy / temp` | `zeta=1.0` | Combined objective |

**Sources:** [model/module.py:119](), [model/module.py:111](), [model/module.py:126]()

---

## Differentiable Entropy Computation

### Soft Entropy Approximation

The `soft_entropy_loss()` method provides a differentiable approximation of discrete entropy by:

1. **Group-wise Approximation**: Dividing the $K$-bit code into $G$ groups of size `group_size` [model/module.py:135]().
2. **Distance Computation**: Computing similarity to group codebooks via dot product [model/module.py:138]().
3. **Softmax Probabilities**: Converting distances to probabilities via temperature-scaled softmax [model/module.py:139]().
4. **Entropy Summation**: Summing entropy across groups [model/module.py:155]().

```mermaid
graph TB
    Input["Embedding z<br/>(B, T, K)"]
    
    subgraph Group["Group Division"]
        Reshape["Reshape to<br/>(B, T, G, group_size)"]
        Codebook["Group Codebook<br/>2^group_size codes"]
    end
    
    subgraph Distance["Distance Calculation"]
        Dot["Dot product<br/>z · codebook"]
        Temp["Temperature scaling<br/>-2 * dot * inv_temp"]
        Softmax["Softmax → probabilities"]
    end
    
    subgraph Entropy["Entropy Computation"]
        PerSample["Per-sample entropy<br/>H(p_i) per dimension"]
        Codebook_H["Codebook entropy<br/>H(avg_prob) per group"]
        Sum["Sum across groups"]
    end
    
    Input --> Reshape
    Reshape --> Dot
    Codebook --> Dot
    Dot --> Temp
    Temp --> Softmax
    Softmax --> PerSample
    Softmax --> Codebook_H
    PerSample --> Sum
    Codebook_H --> Sum
```

**Key Implementation Details:**

- **Group Size**: Typical value is 9, creating $2^9 = 512$ codes per group [model/module.py:76-78]().
- **Temperature**: Controls sharpness of probability distribution (default: 1.0) [model/module.py:46]().
- **Analytical Option**: For `persample_entropy_compute='analytical'`, uses sigmoid approximation instead of group-wise computation [model/module.py:140-146]().

**Sources:** [model/module.py:131-155](), [model/module.py:61-64]()

---

## Hard Entropy Computation

For non-differentiable (hard) entropy during evaluation, the `DifferentiableEntropyFunction` provides:

```mermaid
graph LR
    ZQ["Quantized codes<br/>{-1,1}^K"]
    
    subgraph Forward["Forward Pass [model/module.py:11-24]"]
        ToIndex["Convert to indices<br/>(zq+1)/2 · basis"]
        Count["Histogram counts<br/>scatter_reduce"]
        Prob["Probabilities<br/>(count + ε) / sum"]
        H["Entropy<br/>-Σ p·log(p)"]
    end
    
    subgraph Backward["Backward Pass [model/module.py:26-32]"]
        GradArray["grad = -∇H(log(p) + 1)<br/>/ (N · K)"]
        Reorder["Reorder by indices"]
        GradInput["grad_input = grad · zq"]
    end
    
    ZQ --> ToIndex
    ToIndex --> Count
    Count --> Prob
    Prob --> H
    
    H -.->|"Backprop"| GradArray
    GradArray --> Reorder
    Reorder --> GradInput
```

**Custom Autograd Function:**

The `DifferentiableEntropyFunction` implements custom forward and backward passes to propagate gradients through the discrete operation using the chain rule [model/module.py:10-32]().

**Sources:** [model/module.py:10-32](), [model/module.py:35-36](), [model/module.py:115]()

---

## Integration with KronosTokenizer

The BSQ quantizer is integrated into the `KronosTokenizer` pipeline:

```mermaid
graph TB
    Input["Raw OHLCV Data<br/>(B, T, d_in=6)"]
    
    subgraph "KronosTokenizer Architecture [model/kronos.py]"
        Embed["Linear Embedding<br/>d_in → d_model"]
        Encoder["Encoder Layers<br/>n_enc_layers TransformerBlocks"]
        QuantEmbed["Linear Projection<br/>d_model → codebook_dim"]
        BSQ["BSQuantizer<br/>s1_bits=5, s2_bits=4"]
        PostQuant["Post-quantization Embedding<br/>codebook_dim → d_model"]
        Decoder["Decoder Layers<br/>n_dec_layers TransformerBlocks"]
        Head["Output Head<br/>d_model → d_in"]
    end
    
    subgraph Outputs
        Recon["Reconstruction<br/>(z_pre, z)"]
        Loss["BSQ Loss"]
        Indices["Token Indices<br/>[s1, s2]"]
    end
    
    Input --> Embed
    Embed --> Encoder
    Encoder --> QuantEmbed
    QuantEmbed --> BSQ
    BSQ --> PostQuant
    PostQuant --> Decoder
    Decoder --> Head
    Head --> Recon
    
    BSQ --> Loss
    BSQ --> Indices
```

**Key Integration Points:**

1. **Initialization**: `self.tokenizer = BSQuantizer(...)` [model/kronos.py:72]().
2. **Forward Pass**: `bsq_loss, quantized, z_indices = self.tokenizer(z)` [model/kronos.py:96]().
3. **Encoding**: `z_indices = self.tokenizer(z, half=half, collect_metrics=False)` [model/kronos.py:158]().
4. **Decoding**: `quantized = self.indices_to_bits(x, half)` followed by linear mapping [model/kronos.py:162-177]().

**Sources:** [model/kronos.py:40-113](), [model/kronos.py:142-177]()

---

## Encoding and Decoding Methods

### Encoding: Data → Tokens

```python
# KronosTokenizer.encode() - Lines 142-159
def encode(self, x, half=False):
    z = self.embed(x)
    for layer in self.encoder:
        z = layer(z)
    z = self.quant_embed(z)
    bsq_loss, quantized, z_indices = self.tokenizer(z, half=half, collect_metrics=False)
    return z_indices
```

**Output Format:**
- If `half=True`: Returns `[s1_indices, s2_indices]` as a list of two tensors [model/module.py:245-254]().
- If `half=False`: Returns a single tensor of combined indices [model/module.py:254]().

### Decoding: Tokens → Data

```python
# KronosTokenizer.decode() - Lines 161-177
def decode(self, x, half=False):
    quantized = self.indices_to_bits(x, half)
    z = self.post_quant_embed(quantized)
    for layer in self.decoder:
        z = layer(z)
    z = self.head(z)
    return z
```

**Index to Bits Conversion (`indices_to_bits`):**
1. Convert integer indices to binary representation using bit masking [model/kronos.py:129-135]().
2. Convert binary {0,1} to bipolar {-1,1} [model/kronos.py:137]().
3. Scale by $1/\sqrt{K}$ for normalization [model/kronos.py:138-139]().

**Sources:** [model/kronos.py:115-177]()

---

## Code Mapping Reference

### Main Classes and Methods

| Code Entity | File Location | Purpose |
|-------------|---------------|---------|
| `BinarySphericalQuantizer` | [model/module.py:39-223]() | Core BSQ implementation |
| `BSQuantizer` | [model/module.py:225-254]() | Wrapper with hierarchical split |
| `DifferentiableEntropyFunction` | [model/module.py:10-32]() | Custom autograd for discrete entropy |
| `codebook_entropy()` | [model/module.py:35-36]() | Helper for hard entropy |
| `KronosTokenizer` | [model/kronos.py:13-178]() | Full tokenizer with BSQ |

### Key Methods

| Method | Location | Signature |
|--------|----------|-----------|
| `quantize()` | [model/module.py:82-88]() | `(z) → zq` with STE |
| `soft_entropy_loss()` | [model/module.py:131-155]() | `(z) → (H_sample, H_cb, prob)` |
| `codes_to_indexes()` | [model/module.py:163-169]() | `(zhat) → indices` |
| `indexes_to_codes()` | [model/module.py:179-185]() | `(indices) → zhat` |
| `bits_to_indices()` | [model/module.py:234-243]() | `(bits) → int_indices` |
| `indices_to_bits()` | [model/kronos.py:115-140]() | `(indices) → bipolar_bits` |

**Sources:** [model/module.py:39-254](), [model/kronos.py:13-178]()

---

## Usage Example Flow

```mermaid
sequenceDiagram
    participant Data as "OHLCV Data"
    participant Tokenizer as "KronosTokenizer"
    participant BSQ as "BSQuantizer"
    participant Model as "Kronos Model"
    
    Data->>Tokenizer: forward(x)
    Tokenizer->>Tokenizer: embed + encoder
    Tokenizer->>BSQ: forward(z)
    BSQ->>BSQ: normalize + quantize
    BSQ-->>Tokenizer: (quantized, loss, indices)
    Tokenizer->>Tokenizer: post_quant_embed + decoder
    Tokenizer-->>Data: (reconstruction, loss)
    
    Note over Data,Tokenizer: Training Phase
    
    Data->>Tokenizer: encode(x, half=True)
    Tokenizer->>BSQ: forward(z, half=True)
    BSQ-->>Tokenizer: [s1_indices, s2_indices]
    Tokenizer-->>Model: Token indices
    
    Note over Tokenizer,Model: Inference Phase
    
    Model-->>Tokenizer: decode(indices, half=True)
    Tokenizer->>Tokenizer: indices_to_bits
    Tokenizer->>Tokenizer: post_quant_embed + decoder
    Tokenizer-->>Data: Reconstructed OHLCV
```

**Sources:** [model/kronos.py:74-113](), [model/kronos.py:142-177](), [model/module.py:245-254]()

---

## Configuration in Practice

Typical configuration values used in Kronos models:

```python
# From KronosTokenizer initialization [model/kronos.py:72]
tokenizer = BSQuantizer(
    s1_bits=5,      # 2^5 = 32 coarse tokens
    s2_bits=4,      # 2^4 = 16 fine tokens  
    beta=0.25,      # Commit loss weight
    gamma0=0.0,     # Per-sample entropy (disabled)
    gamma=1.0,      # Codebook entropy weight
    zeta=1.0,       # Overall entropy scale
    group_size=9    # 2^9 = 512 codes per group
)
```

This creates:
- **Total codebook size**: $2^9 = 512$ unique binary vectors.
- **Hierarchical split**: $32 \times 16 = 512$ token combinations.
- **Efficient representation**: 9 bits per time step vs. continuous 6-dimensional vectors.

**Sources:** [model/kronos.py:72](), [model/module.py:227-232]()

---

# Page: Hierarchical Token Architecture

# Hierarchical Token Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document details the hierarchical token structure used in Kronos, focusing on the s1/s2 bit splitting mechanism, hierarchical embedding fusion, and dependency-aware prediction that enables coarse-to-fine forecasting.

For information about the tokenizer's quantization mechanism, see [Binary Spherical Quantization](#9.1). For the auto-regressive inference process that uses these tokens, see [Auto-Regressive Inference](#9.3).

## Overview

Kronos employs a two-level hierarchical token architecture that splits each token into coarse-grained (s1) and fine-grained (s2) components. This design enables multi-resolution prediction where the model first predicts coarse patterns, then refines them with fine details conditioned on the coarse predictions. The architecture consists of:

1.  **Token Splitting**: Dividing the quantized codebook into `s1_bits` (coarse) and `s2_bits` (fine).
2.  **Hierarchical Embedding**: Separate embedding and fusion of s1 and s2 tokens.
3.  **Dependency-Aware Prediction**: Sequential prediction where s2 is conditioned on s1 via cross-attention.
4.  **Dual-Head Output**: Separate prediction heads for s1 and s2 vocabularies.

## Two-Level Token Structure

### Codebook Dimension Splitting

The tokenizer divides its binary codebook into two segments: s1 (coarse) and s2 (fine). This splitting occurs during the quantization process in `BinarySphericalQuantizer`.

```mermaid
graph TB
    subgraph "KronosTokenizer Composition"
        Input["Continuous Vector<br/>(d_in dimensions)"]
        Encoder["encoder: nn.ModuleList<br/>TransformerBlock"]
        QuantEmbed["quant_embed: nn.Linear<br/>d_model → codebook_dim"]
        Quant["tokenizer: BinarySphericalQuantizer<br/>BSQuantizer"]
        
        Split["Split Quantized Output"]
        S1["quantized_pre: s1 Bits (Coarse)<br/>[:, :, :s1_bits]"]
        S2["s2 Bits (Fine)<br/>[:, :, s1_bits:]"]
        
        Input --> Encoder
        Encoder --> QuantEmbed
        QuantEmbed --> Quant
        Quant --> Split
        Split --> S1
        Split --> S2
    end
    
    subgraph "Vocabulary Sizes"
        V1["s1 vocabulary<br/>size = 2^s1_bits"]
        V2["s2 vocabulary<br/>size = 2^s2_bits"]
    end
    
    S1 -.defines.-> V1
    S2 -.defines.-> V2
```

**Diagram: Token splitting in the quantization process**

The `KronosTokenizer` maintains both bit counts and uses them to determine the total codebook dimension:

[model/kronos.py:53-55]()
```python
self.s1_bits = s1_bits
self.s2_bits = s2_bits
self.codebook_dim = s1_bits + s2_bits
```

During the forward pass of the tokenizer, the quantized output is split at the s1/s2 boundary to reconstruct coarse features separately:

[model/kronos.py:98-99]()
```python
quantized_pre = quantized[:, :, :self.s1_bits] # Extract the first part of quantized representation (s1_bits)
z_pre = self.post_quant_embed_pre(quantized_pre)
```

Sources: [model/kronos.py:40-72](), [model/kronos.py:89-113](), [model/module.py:39-80]()

### Token Index Representation

Each time step is represented by two discrete token IDs:
*   **s1_ids**: Integer in range `[0, 2^s1_bits - 1]` representing coarse information.
*   **s2_ids**: Integer in range `[0, 2^s2_bits - 1]` representing fine information.

These are extracted from the binary quantized representation through bit manipulation in the `codes_to_indexes` and `codes_to_group_indexes` methods:

[model/module.py:234-243]()

The `KronosTokenizer.encode` method returns these indices, which are then used as input for the `Kronos` model:

[model/kronos.py:142-160]()

Sources: [model/module.py:234-254](), [model/kronos.py:142-160](), [model/kronos.py:212]()

## Hierarchical Embedding

### Separate Embedding and Fusion

The `HierarchicalEmbedding` module creates distinct embedding tables for s1 and s2 tokens, then fuses them through a learned projection.

```mermaid
graph LR
    subgraph "Input Token IDs"
        S1_ID["s1_ids<br/>[batch, seq_len]<br/>range: 0 to 2^s1_bits-1"]
        S2_ID["s2_ids<br/>[batch, seq_len]<br/>range: 0 to 2^s2_bits-1"]
    end
    
    subgraph "HierarchicalEmbedding Tables"
        EMB_S1["emb_s1: nn.Embedding<br/>(2^s1_bits, d_model)"]
        EMB_S2["emb_s2: nn.Embedding<br/>(2^s2_bits, d_model)"]
    end
    
    subgraph "Scaled Embeddings"
        S1_EMB["s1_emb * sqrt(d_model)"]
        S2_EMB["s2_emb * sqrt(d_model)"]
    end
    
    subgraph "Fusion Mechanism"
        CONCAT["torch.cat<br/>[batch, seq_len, 2*d_model]"]
        PROJ["fusion_proj: nn.Linear<br/>(2*d_model, d_model)"]
        OUTPUT["Fused Embedding<br/>[batch, seq_len, d_model]"]
    end
    
    S1_ID --> EMB_S1
    S2_ID --> EMB_S2
    EMB_S1 --> S1_EMB
    EMB_S2 --> S2_EMB
    S1_EMB --> CONCAT
    S2_EMB --> CONCAT
    CONCAT --> PROJ
    PROJ --> OUTPUT
```

**Diagram: Hierarchical embedding fusion pipeline**

The embedding implementation in `HierarchicalEmbedding` scales indices before projection:

[model/module.py:400-443]()

Key components:
*   **Line 409-410**: Separate `nn.Embedding` modules for s1 and s2 vocabularies.
*   **Line 412**: `fusion_proj` linear layer that projects concatenated embeddings back to `d_model`.
*   **Line 441-442**: Embeddings are scaled by `sqrt(d_model)` before fusion.
*   **Line 443**: Concatenation and projection to produce the final hidden representation.

Sources: [model/module.py:400-443](), [model/kronos.py:214]()

### Embedding in the Model Pipeline

The `Kronos` model uses the hierarchical embedding at the start of its forward pass:

[model/kronos.py:254]()
```python
x = self.embedding([s1_ids, s2_ids])
```

Sources: [model/kronos.py:239-276]()

## Dependency-Aware Prediction

### Sequential Prediction Flow

The Kronos model predicts s1 tokens first, then uses those predictions to condition the s2 token predictions via the `DependencyAwareLayer`.

```mermaid
graph TB
    subgraph "Stage 1: Context Processing"
        INPUT["HierarchicalEmbedding([s1_ids, s2_ids])"]
        TIME["+ TemporalEmbedding"]
        TRANS["TransformerBlock Layers<br/>MultiHeadAttentionWithRoPE"]
        NORM["norm: RMSNorm"]
        CTX["Context Representation<br/>[batch, seq_len, d_model]"]
        
        INPUT --> TIME
        TIME --> TRANS
        TRANS --> NORM
        NORM --> CTX
    end
    
    subgraph "Stage 2: s1 Prediction"
        HEAD1["DualHead.forward<br/>proj_s1(context)"]
        S1_LOGITS["s1_logits"]
        SAMPLE_S1["Sampling / Teacher Forcing"]
        S1_PRED["s1 Token IDs"]
        S1_EMB["embedding.emb_s1(s1_pred)"]
        
        CTX --> HEAD1
        HEAD1 --> S1_LOGITS
        S1_LOGITS --> SAMPLE_S1
        SAMPLE_S1 --> S1_PRED
        S1_PRED --> S1_EMB
    end
    
    subgraph "Stage 3: s2 Prediction (Conditioned on s1)"
        DEPAWARE["DependencyAwareLayer<br/>MultiHeadCrossAttentionWithRoPE"]
        CTX2["Conditioned Context<br/>[batch, seq_len, d_model]"]
        HEAD2["DualHead.cond_forward<br/>proj_s2(ctx2)"]
        S2_LOGITS["s2_logits"]
        
        CTX --> DEPAWARE
        S1_EMB --> DEPAWARE
        DEPAWARE --> CTX2
        CTX2 --> HEAD2
        HEAD2 --> S2_LOGITS
    end
```

**Diagram: Hierarchical prediction flow with dependency awareness**

The forward pass in the `Kronos` model implements this logic:

[model/kronos.py:239-276]()

Key steps:
1.  **Lines 263-265**: Normalize context and predict s1 logits.
2.  **Lines 267-272**: Determine `sibling_embed` using either ground truth (teacher forcing) or predicted s1 tokens.
3.  **Line 274**: Pass the context and `sibling_embed` through `self.dependency_layer`.
4.  **Line 275**: Predict s2 logits using the updated context.

Sources: [model/kronos.py:239-276]()

### DependencyAwareLayer Implementation

The `DependencyAwareLayer` uses cross-attention to incorporate s1 information into the s2 prediction context:

[model/module.py:446-462]()

The module uses `MultiHeadCrossAttentionWithRoPE` where:
*   **Query**: Derived from `sibling_embed` (the s1 token embedding).
*   **Key/Value**: Derived from `hidden_states` (the output of the Transformer backbone).

[model/module.py:459-460]()
```python
attn_out = self.attn(self.norm1(sibling_embed), self.norm1(hidden_states))
hidden_states = hidden_states + attn_out
```

Sources: [model/module.py:446-462](), [model/module.py:356-397]()

### Separate Decode Methods

For efficient auto-regressive inference, the model provides separate decoding methods:

*   **decode_s1**: Processes context and returns s1 logits plus intermediate context. [model/kronos.py:278-308]()
*   **decode_s2**: Takes pre-computed context and s1 predictions to generate s2 logits. [model/kronos.py:310-328]()

Sources: [model/kronos.py:278-328]()

## Dual-Head Architecture

The `DualHead` module maintains separate linear projections for s1 and s2 vocabularies:

[model/module.py:486-513]()

Key features:
*   **Lines 489-492**: Separate `nn.Linear` layers (`proj_s1` and `proj_s2`) for each vocabulary size.
*   **Line 509-510**: `forward()` method returns s1 predictions.
*   **Line 512-513**: `cond_forward()` method returns s2 predictions.
*   **Lines 494-507**: Unified loss computation where `ce_s1` and `ce_s2` are averaged.

Sources: [model/module.py:486-513](), [model/kronos.py:222]()

## Hierarchical Architecture Benefits

### Multi-Resolution Modeling

The s1/s2 split enables the model to capture both:
1.  **Coarse patterns (s1)**: Major trends, direction changes, and volatility regimes.
2.  **Fine details (s2)**: Precise price levels and micro-structure.

### Computational Efficiency

The hierarchical structure reduces computational requirements during inference by allowing the model to compute the expensive backbone context once and then perform two smaller head projections and a single cross-attention layer to get the full token prediction.

### Configuration Parameters

Typical hierarchical token configurations in Kronos models:

| Model Size | s1_bits | s2_bits | Total Codebook | s1 Vocab | s2 Vocab |
| :--- | :--- | :--- | :--- | :--- | :--- |
| mini | 6 | 8 | 14 bits | 64 | 256 |
| small | 6 | 8 | 14 bits | 64 | 256 |
| base | 6 | 8 | 14 bits | 64 | 256 |
| large | 6 | 8 | 14 bits | 64 | 256 |

Sources: [model/kronos.py:40](), [model/kronos.py:198]()

---

# Page: Auto-Regressive Inference

# Auto-Regressive Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/qlib_test.py](finetune/qlib_test.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



## Purpose and Scope

This document explains the auto-regressive inference mechanism in Kronos, which generates future time series predictions one step at a time in a sequential, token-by-token manner. This process is the core prediction engine that enables the model to forecast multiple timesteps into the future based on historical context.

For information about the model architecture that this inference process operates on, see **3.2 Kronos Model**. For details about the tokenization that converts continuous values to discrete tokens, see **3.1 KronosTokenizer**. For probabilistic sampling techniques used during inference, see **9.4 Probabilistic Forecasting**.

**Sources:** [model/kronos.py:389-469]()

---

## Overview

Auto-regressive inference in Kronos is a sequential generation process where each predicted timestep depends on all previous timesteps (both historical and already-generated). The system maintains a sliding window of context tokens and generates predictions by:

1. Encoding historical OHLCV data into discrete tokens (s1 and s2 bits) using `KronosTokenizer.encode` [model/kronos.py:142-160]().
2. Iteratively generating future tokens one timestep at a time via `Kronos.decode_s1` and `Kronos.decode_s2` [model/kronos.py:278-328]().
3. Using each newly generated token as context for subsequent predictions.
4. Decoding the complete token sequence back to continuous OHLCV values via `KronosTokenizer.decode` [model/kronos.py:161-177]().

The process is implemented in the `auto_regressive_inference` function [model/kronos.py:389-469](), which coordinates the tokenizer and model to produce multi-step forecasts.

### System Architecture to Code Mapping

The following diagram bridges the high-level inference flow with the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["Input Financial Data"]
        Process["Sequential Generation"]
        Output["Multi-step Forecast"]
    end

    subgraph "Code Entity Space"
        Predictor["KronosPredictor.predict_batch"]
        InferenceFunc["auto_regressive_inference"]
        Tokenizer["KronosTokenizer"]
        Model["Kronos (Transformer)"]
        
        Input --> Predictor
        Predictor --> InferenceFunc
        InferenceFunc --> Tokenizer
        InferenceFunc --> Model
        Model --> InferenceFunc
        Tokenizer --> InferenceFunc
        InferenceFunc --> Predictor
        Predictor --> Output
    end

    style Input stroke-dasharray: 5 5
    style Output stroke-dasharray: 5 5
```

**Sources:** [model/kronos.py:389-469](), [model/kronos.py:519-661]()

---

## The Inference Loop

The main inference loop is implemented in `auto_regressive_inference`, which generates `pred_len` future timesteps. At each iteration `i`, the function performs the following steps:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Extract context window from `pre_buffer` and `post_buffer` | [model/kronos.py:422-434]() |
| 2 | Generate s1 token via `model.decode_s1` | [model/kronos.py:436-438]() |
| 3 | Generate s2 token via `model.decode_s2` conditioned on s1 | [model/kronos.py:440-442]() |
| 4 | Sample tokens using `sample_from_logits` | [model/kronos.py:373-386]() |
| 5 | Update sliding buffers with `torch.roll` if at `max_context` | [model/kronos.py:447-454]() |

The loop maintains two circular buffers (`pre_buffer` and `post_buffer`) of size `max_context` to store the most recent tokens. These buffers enable efficient context management without storing the entire sequence.

### Logic Flow Diagram

```mermaid
sequenceDiagram
    participant Loop as "auto_regressive_inference"
    participant Buffer as "pre_buffer / post_buffer"
    participant Model as "Kronos (Model)"
    participant Sample as "sample_from_logits"
    
    Note over Loop,Sample: Iteration i of pred_len
    
    Loop->>Buffer: Extract context (window_len)
    Buffer->>Model: input_tokens, current_stamp
    
    Model->>Model: decode_s1(input_tokens[0], input_tokens[1], stamp)
    Model->>Sample: s1_logits[:, -1, :]
    Sample->>Sample: Apply temperature, top_k, top_p
    Sample->>Model: sample_pre (sampled s1 token)
    
    Model->>Model: decode_s2(context, sample_pre)
    Model->>Sample: s2_logits[:, -1, :]
    Sample->>Sample: Apply temperature, top_k, top_p
    Sample->>Loop: sample_post (sampled s2 token)
    
    Loop->>Buffer: Append sample_pre, sample_post<br/>Update circular buffers via torch.roll
    
    Note over Loop,Sample: Repeat for next timestep
```

**Sources:** [model/kronos.py:420-454]()

---

## Sliding Window Context Management

Kronos uses a fixed-size sliding window to manage context efficiently. The `max_context` parameter (typically 512) limits the number of historical tokens considered at each generation step.

### Buffer Initialization
At the start of inference, the function initializes buffers and populates them with the most recent historical tokens [model/kronos.py:408-414]():
```python
buffer_len = min(initial_seq_len, max_context)
start_idx = max(0, initial_seq_len - max_context)
pre_buffer[:, :buffer_len] = x_token[0][:, start_idx:start_idx + buffer_len]
post_buffer[:, :buffer_len] = x_token[1][:, start_idx:start_idx + buffer_len]
```

### Buffer Update Strategy
During generation, the buffer update strategy depends on whether the total sequence length exceeds `max_context`:

| Condition | Strategy | Implementation |
|-----------|----------|----------------|
| `current_seq_len < max_context` | Direct append | `pre_buffer[:, current_seq_len] = sample_pre` [model/kronos.py:448-449]() |
| `current_seq_len >= max_context` | Circular shift | `torch.roll(pre_buffer, shifts=-1, dims=1)` [model/kronos.py:452-453]() |

**Sources:** [model/kronos.py:408-414](), [model/kronos.py:422-430](), [model/kronos.py:447-454]()

---

## Hierarchical Token Generation

Kronos generates tokens in a two-stage hierarchical process: coarse tokens (s1) are generated first, followed by fine tokens (s2) that are conditioned on the s1 tokens. This is facilitated by the `HierarchicalEmbedding` and `DependencyAwareLayer` components [model/module.py:377-434]().

### Two-Stage Generation Process
The model provides separate methods for each stage:
1. **`decode_s1`**: Generates s1 token logits and returns the transformer hidden state as context [model/kronos.py:278-306]().
2. **`decode_s2`**: Generates s2 token logits conditioned on the specific s1 token sampled in stage 1 [model/kronos.py:308-328]().

```mermaid
graph LR
    subgraph "Kronos.decode_s1"
        Input1["pre_buffer, post_buffer"]
        Embed1["HierarchicalEmbedding"]
        Trans1["TransformerBlock(s)"]
        Head1["DualHead (s1 output)"]
        
        Input1 --> Embed1
        Embed1 --> Trans1
        Trans1 --> Head1
    end
    
    subgraph "Kronos.decode_s2"
        Context["Hidden State (Context)"]
        S1Token["Sampled s1 Token"]
        DepLayer["DependencyAwareLayer"]
        Head2["DualHead (s2 output)"]
        
        Context --> DepLayer
        S1Token --> DepLayer
        DepLayer --> Head2
    end
    
    Head1 -.-> S1Token
```

**Sources:** [model/kronos.py:278-328](), [model/module.py:377-434]()

---

## Sampling Strategies

Kronos uses probabilistic sampling to generate tokens, enabling diverse predictions. The `top_k_top_p_filtering` function [model/kronos.py:331-371]() implements the logic for nucleus and top-k sampling.

### Temperature
Temperature (`T`) scales the logits before the softmax operation [model/kronos.py:378]().
- `T < 1.0`: Makes the distribution sharper (more deterministic).
- `T > 1.0`: Makes the distribution flatter (more random).

### Top-k and Top-p Filtering
- **Top-k**: Keeps only the `k` highest probability tokens [model/kronos.py:341-344]().
- **Top-p (Nucleus)**: Keeps the smallest set of tokens whose cumulative probability exceeds threshold `p` [model/kronos.py:346-356]().

**Sources:** [model/kronos.py:331-386]()

---

## Multi-Sample Ensemble

To improve forecast stability, Kronos supports generating multiple independent prediction samples per input series, which are then averaged. This is controlled by the `sample_count` parameter in `auto_regressive_inference` [model/kronos.py:389]().

### Process:
1. **Expansion**: The input batch is repeated `sample_count` times [model/kronos.py:394-396]().
2. **Independent Sampling**: Because sampling is stochastic, each repeated batch element generates a unique path.
3. **Aggregation**: After decoding, the predictions are reshaped and averaged using `np.mean(axis=1)` [model/kronos.py:464-467]().

**Sources:** [model/kronos.py:394-396](), [model/kronos.py:464-467]()

---

## Integration with KronosPredictor

The `KronosPredictor` class [model/kronos.py:472-661]() provides high-level interfaces like `predict()` and `predict_batch()` that wrap the auto-regressive inference process.

### Prediction Pipeline
1. **Preprocessing**: Normalizes input data using instance-level mean and standard deviation [model/kronos.py:537-541]().
2. **Tokenization**: Calls `tokenizer.encode` to convert normalized data to discrete tokens [model/kronos.py:403-406]().
3. **Generation**: Executes the `auto_regressive_inference` loop [model/kronos.py:416-460]().
4. **Post-processing**: Applies inverse normalization and converts results back to `pandas.DataFrame` [model/kronos.py:553-563]().

**Sources:** [model/kronos.py:519-661]()

---

# Page: Probabilistic Forecasting

# Probabilistic Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document explains how to use Kronos for probabilistic forecasting, which enables uncertainty quantification in financial time series predictions. Unlike deterministic forecasting that produces a single prediction path, probabilistic forecasting generates multiple possible futures and provides confidence estimates.

For basic prediction usage, see `KronosPredictor.predict` [model/kronos.py:481-521](). For understanding the underlying model architecture, see the `Kronos` class [model/kronos.py:183-207]().

## Overview

Kronos implements probabilistic forecasting through autoregressive sampling with configurable randomness controls. The system generates multiple prediction paths using temperature-controlled sampling and nucleus (top-p) filtering, then aggregates these paths to provide both point estimates and uncertainty measures.

The probabilistic forecasting capability is primarily controlled through three parameters in the `KronosPredictor.predict` method:
- `T` (temperature): Controls sampling randomness [model/kronos.py:381-381]().
- `top_p`: Implements nucleus sampling for diversity control [model/kronos.py:331-331]().
- `sample_count`: Number of prediction paths to generate and average [model/kronos.py:390-390]().

**Sources:** [model/kronos.py:331-331](), [model/kronos.py:381-381](), [model/kronos.py:390-390](), [model/kronos.py:481-521](), [README.md:129-141]()

## Sampling Architecture

The probabilistic generation process follows a hierarchical sampling approach that mirrors Kronos's two-stage token architecture. In each step of the autoregressive loop, the model first predicts the `s1` bits (pre-token) and then the `s2` bits (post-token) conditioned on the predicted `s1`.

```mermaid
graph TD
    subgraph "Autoregressive Generation Loop [model/kronos.py:389-441]"
        A["Context Tokens"] --> B["Kronos.decode_s1()"]
        B --> C["s1_logits"]
        C --> D["sample_from_logits(s1_logits, T, top_p)"]
        D --> E["sample_pre (s1 tokens)"]
        
        A --> F["Kronos.decode_s2(context, sample_pre)"]
        F --> G["s2_logits"] 
        G --> H["sample_from_logits(s2_logits, T, top_p)"]
        H --> I["sample_post (s2 tokens)"]
        
        E --> J["Update x_token[0]"]
        I --> K["Update x_token[1]"]
        J --> L["Next timestep"]
        K --> L
        L --> A
    end
    
    subgraph "Sample Path Generation"
        M["sample_count iterations"] --> N["Multiple prediction paths"]
        N --> O["np.mean(preds, axis=1)"]
        O --> P["Averaged predictions"]
    end
    
    L --> M
```

**Diagram: Probabilistic Sampling Flow in Autoregressive Generation**

**Sources:** [model/kronos.py:389-441](), [model/kronos.py:246-261](), [model/kronos.py:277-296]()

## Temperature and Top-P Implementation

The sampling strategy uses two complementary mechanisms implemented in the `sample_from_logits` and `top_k_top_p_filtering` functions.

```mermaid
graph LR
    subgraph "Logits Processing Pipeline [model/kronos.py:373-386]"
        A["Raw logits"] --> B["logits / T"]
        B --> C["top_k_top_p_filtering()"]
        C --> D["F.softmax(logits, dim=-1)"]
        D --> E["torch.multinomial(probs, 1)"]
    end
    
    subgraph "Top-P Filtering Details [model/kronos.py:331-371]"
        F["torch.sort(logits, descending=True)"] --> G["torch.cumsum(F.softmax())"]
        G --> H["cumulative_probs > top_p"]
        H --> I["sorted_indices_to_remove"]
        I --> J["logits[indices_to_remove] = -Inf"]
    end
    
    C --> F
```

**Diagram: Temperature and Nucleus Sampling Implementation**

The temperature parameter controls the "sharpness" of the probability distribution:
- `T = 1.0`: Normal sampling distribution [model/kronos.py:381-381]().
- `T < 1.0`: More confident, focused sampling.
- `T > 1.0`: More diverse, exploratory sampling.

Top-p (nucleus) sampling keeps only the most probable tokens whose cumulative probability exceeds the threshold `top_p`, ensuring diversity while avoiding low-probability "noise" tokens [model/kronos.py:331-371]().

**Sources:** [model/kronos.py:331-371](), [model/kronos.py:373-386]()

## Multi-Sample Path Generation

The `auto_regressive_inference` function implements multi-path generation by replicating the input tensors and processing multiple samples in parallel as a single batch.

| Parameter | Purpose | Default | Range |
|-----------|---------|---------|-------|
| `sample_count` | Number of prediction paths | 1 | 1-50+ |
| `T` | Temperature for sampling | 1.0 | 0.1-2.0 |
| `top_p` | Nucleus sampling threshold | 0.9 | 0.1-1.0 |

The implementation expands input tensors to handle multiple samples simultaneously:

```python
# From auto_regressive_inference function
# [model/kronos.py:396-398]
x = x.unsqueeze(1).repeat(1, sample_count, 1, 1).reshape(-1, x.size(1), x.size(2))
```

After generation, predictions are averaged across sample paths in `KronosPredictor.predict` to provide the final forecast [model/kronos.py:516-516]().

**Sources:** [model/kronos.py:396-398](), [model/kronos.py:516-516]()

## Context Window Management

Probabilistic forecasting must handle the model's context window constraints during autoregressive generation. The `get_dynamic_stamp` helper function and internal slicing logic manage the sliding window:

```mermaid
graph TD
    A["current_seq_len <= max_context - pred_step"] --> B["cat([x_stamp, y_stamp[:pred_step]])"]
    A --> C["current_seq_len > max_context - pred_step"] 
    C --> D["start_idx = max_context - pred_step"]
    D --> E["cat([x_stamp[-start_idx:], y_stamp[:pred_step]])"]
    
    F["current_seq_len <= max_context"] --> G["input_tokens = x_token"]
    F --> H["current_seq_len > max_context"]
    H --> I["input_tokens = x_token[:, -max_context:]"]
```

**Diagram: Dynamic Context Management During Generation**

This ensures that the model always operates within its trained `max_context` (e.g., 512 for base models) while maintaining temporal coherence in the probabilistic samples [model/kronos.py:402-408](), [model/kronos.py:417-420]().

**Sources:** [model/kronos.py:402-408](), [model/kronos.py:417-420]()

## Practical Usage Examples

### Conservative vs Exploratory Sampling

| Use Case | T | top_p | sample_count | Purpose |
|----------|---|-------|--------------|---------|
| Conservative | 0.8 | 0.8 | 10 | High confidence, low volatility |
| Balanced | 1.0 | 0.9 | 5 | Standard probabilistic forecasting |
| Exploratory | 1.5 | 0.95 | 20 | Capture tail risks, high uncertainty |

**Sources:** [README.md:132-141](), [examples/prediction_batch_example.py:67-72]()

## Integration with KronosPredictor

The `KronosPredictor.predict` method orchestrates the entire probabilistic forecasting pipeline:

1. **Data Preprocessing**: Normalization and timestamp conversion via `calc_time_stamps` [model/kronos.py:444-451]().
2. **Tensor Preparation**: Convert to tensors and move to device [model/kronos.py:494-500]().
3. **Generation**: Call `auto_regressive_inference` with probabilistic parameters [model/kronos.py:503-512]().
4. **Post-processing**: Denormalization and DataFrame creation [model/kronos.py:516-521]().

**Sources:** [model/kronos.py:444-451](), [model/kronos.py:481-521]()

## Performance Considerations

Probabilistic forecasting computational cost scales linearly with `sample_count`. Memory usage scales similarly due to tensor replication in the batch dimension.

- **Latency**: Each step of autoregressive inference must be performed `pred_len` times [model/kronos.py:410-413]().
- **Memory**: The effective batch size becomes `batch_size * sample_count` [model/kronos.py:396-398]().
- **Progress Tracking**: The `verbose` parameter in `auto_regressive_inference` enables progress tracking via `trange` for long generation sequences [model/kronos.py:410-410]().

**Sources:** [model/kronos.py:396-398](), [model/kronos.py:410-413]()

---

# Page: Rotary Position Embeddings

# Rotary Position Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This page explains the Rotary Position Embedding (RoPE) mechanism used in Kronos's attention layers. RoPE is a method for encoding positional information directly into the query and key vectors of attention mechanisms, providing better extrapolation to longer sequences than traditional position embeddings.

For information about the broader transformer architecture, see [Neural Network Modules](#3.4). For details on how attention mechanisms fit into the model, see [Kronos Model](#3.2).

---

## Overview

Rotary Position Embeddings (RoPE) encode positional information by rotating query and key vectors in a high-dimensional space. Unlike absolute position embeddings that are added to input tokens, RoPE operates directly within the attention mechanism, rotating the query and key representations based on their positions in the sequence.

In the Kronos codebase, RoPE is implemented in the `RotaryPositionalEmbedding` class [model/module.py:284-312]() and integrated into both self-attention and cross-attention mechanisms. This approach is particularly beneficial for financial time series prediction, as it provides strong position awareness while maintaining the ability to extrapolate to sequence lengths not seen during training.

**Sources:** [model/module.py:284-312]()

---

## Core RoPE Implementation

### RotaryPositionalEmbedding Class

The `RotaryPositionalEmbedding` class implements the RoPE algorithm with caching optimizations for efficiency.

```mermaid
graph TB
    subgraph "RotaryPositionalEmbedding_Class"
        Init["__init__(dim)<br/>model/module.py:285-291"]
        Cache["_update_cos_sin_cache()<br/>model/module.py:293-301"]
        Forward["forward(q, k)<br/>model/module.py:303-308"]
        Rotate["_rotate_half(x)<br/>model/module.py:310-312"]
    end
    
    subgraph "Internal_State"
        InvFreq["inv_freq_buffer<br/>1/10000^(2i/dim)"]
        CosSin["cos_cached_sin_cached<br/>Precomputed_rotation_matrices"]
        SeqLen["seq_len_cached<br/>Last_cached_length"]
    end
    
    Init --> InvFreq
    Forward --> Cache
    Cache --> CosSin
    Cache --> SeqLen
    Forward --> Rotate
    
    subgraph "Input_Output"
        QueryKey["Query_and_Key_tensors<br/>[batch, heads, seq_len, head_dim]"]
        RotatedQK["Rotated_Q_and_K<br/>Position-aware"]
    end
    
    QueryKey --> Forward
    Forward --> RotatedQK
```

**Diagram: RoPE Class Architecture and Data Flow**

**Sources:** [model/module.py:284-312]()

### Mathematical Foundation

The RoPE algorithm computes inverse frequencies and uses them to create rotation matrices:

| Component | Formula | Code Location |
|-----------|---------|---------------|
| Inverse Frequencies | `inv_freq = 1.0 / (10000 ** (torch.arange(0, dim, 2) / dim))` | [model/module.py:287]() |
| Position-Frequency Product | `freqs = t ⊗ inv_freq` where `t` is position index | [model/module.py:297]() |
| Rotation Embedding | `emb = concat(freqs, freqs)` | [model/module.py:298]() |
| Cos/Sin Matrices | `cos = emb.cos()`, `sin = emb.sin()` | [model/module.py:299-300]() |

The rotation is applied as:
- **Rotated vector** = `(x * cos) + (rotate_half(x) * sin)` [model/module.py:306-307]()

Where `rotate_half(x)` [model/module.py:310-312]() splits the vector in half and swaps the chunks with negation: `[-x2, x1]`.

**Sources:** [model/module.py:287-301](), [model/module.py:310-312]()

### Caching Mechanism

To avoid redundant computation, the `RotaryPositionalEmbedding` class caches precomputed cosine and sine matrices [model/module.py:289-291]():

```mermaid
sequenceDiagram
    participant Attn as "MultiHeadAttentionWithRoPE"
    participant RoPE as "RotaryPositionalEmbedding"
    participant Cache as "Cache (cos_cached/sin_cached)"
    
    Attn->>RoPE: forward(q, k)
    RoPE->>RoPE: Check if seq_len == seq_len_cached
    
    alt Cache Miss (seq_len changed)
        RoPE->>RoPE: Compute t = arange(seq_len)
        RoPE->>RoPE: Compute freqs = t ⊗ inv_freq
        RoPE->>RoPE: Compute emb = concat(freqs, freqs)
        RoPE->>Cache: Store cos_cached, sin_cached
        RoPE->>RoPE: Update seq_len_cached
    else Cache Hit
        RoPE->>Cache: Use cached cos/sin
    end
    
    RoPE->>RoPE: Apply rotation: (q*cos) + (rotate_half(q)*sin)
    RoPE->>RoPE: Apply rotation: (k*cos) + (rotate_half(k)*sin)
    RoPE->>Attn: Return (rotated_q, rotated_k)
```

**Diagram: RoPE Caching Flow**

The cache is updated only when the sequence length changes [model/module.py:294](), significantly improving performance during training and inference.

**Sources:** [model/module.py:289-301]()

---

## Integration with Attention Mechanisms

RoPE is integrated into two attention classes in Kronos:

### MultiHeadAttentionWithRoPE

Used for causal self-attention in transformer blocks [model/module.py:315-353]().

```mermaid
graph LR
    subgraph "MultiHeadAttentionWithRoPE_Flow"
        Input["x<br/>[batch, seq_len, d_model]"]
        QProjNode["q_proj<br/>Linear"]
        KProjNode["k_proj<br/>Linear"]
        VProjNode["v_proj<br/>Linear"]
        RoPENode["rotary.forward(q, k)<br/>model/module.py:343"]
        SDPA["F.scaled_dot_product_attention<br/>is_causal=True"]
        OutProj["out_proj<br/>Linear"]
        Output["output<br/>[batch, seq_len, d_model]"]
    end
    
    Input --> QProjNode
    Input --> KProjNode
    Input --> VProjNode
    
    QProjNode --> |"q [batch, heads, seq, head_dim]"| RoPENode
    KProjNode --> |"k [batch, heads, seq, head_dim]"| RoPENode
    
    RoPENode --> |"rotated_q, rotated_k"| SDPA
    VProjNode --> |"v"| SDPA
    
    SDPA --> OutProj
    OutProj --> Output
```

**Diagram: Self-Attention with RoPE Flow**

Key characteristics:
- **Causal masking**: `is_causal=True` ensures autoregressive property [model/module.py:345]().
- **RoPE applied before attention**: Query and key are rotated before computing attention scores [model/module.py:343]().
- **Value unchanged**: Only Q and K are rotated, not V [model/module.py:345]().

**Sources:** [model/module.py:315-353]()

### MultiHeadCrossAttentionWithRoPE

Used in the `DependencyAwareLayer` for modeling dependencies between s1 and s2 tokens [model/module.py:356-397]().

```mermaid
graph TB
    subgraph "MultiHeadCrossAttentionWithRoPE_Flow"
        QueryInput["query (sibling)<br/>[batch, q_len, d_model]"]
        KeyInput["key (hidden_states)<br/>[batch, seq_len, d_model]"]
        ValueInput["value (hidden_states)<br/>[batch, seq_len, d_model]"]
        
        QProj["q_proj"]
        KProj["k_proj"]
        VProj["v_proj"]
        
        RoPECross["rotary.forward(q, k)<br/>model/module.py:387"]
        
        CrossSDPA["F.scaled_dot_product_attention<br/>is_causal=training"]
        
        OutProjCross["out_proj + resid_dropout"]
        
        OutputCross["output<br/>[batch, q_len, d_model]"]
    end
    
    QueryInput --> QProj
    KeyInput --> KProj
    ValueInput --> VProj
    
    QProj --> RoPECross
    KProj --> RoPECross
    
    RoPECross --> CrossSDPA
    VProj --> CrossSDPA
    
    CrossSDPA --> OutProjCross
    OutProjCross --> OutputCross
```

**Diagram: Cross-Attention with RoPE Flow**

Key differences from self-attention:
- **Separate query and key sources**: Query comes from sibling embedding, key/value from hidden states [model/module.py:380-382]().
- **Conditional causality**: `is_causal=self.training` [model/module.py:389]().
- **Used in DependencyAwareLayer**: Enables s2 tokens to attend to s1 token context [model/module.py:446-462]().

**Sources:** [model/module.py:356-397](), [model/module.py:446-462]()

---

## Usage in Transformer Architecture

RoPE is instantiated and used in multiple transformer components:

| Component | RoPE Usage | Purpose |
|-----------|------------|---------|
| `TransformerBlock` | Via `MultiHeadAttentionWithRoPE` | Position-aware self-attention in encoder/decoder layers [model/module.py:465-483]() |
| `DependencyAwareLayer` | Via `MultiHeadCrossAttentionWithRoPE` | Position-aware cross-attention for s1→s2 conditioning [model/module.py:446-462]() |
| `KronosTokenizer` Encoder | In encoder transformer blocks | Position encoding during tokenization [model/kronos.py:60-63]() |
| `KronosTokenizer` Decoder | In decoder transformer blocks | Position encoding during de-tokenization [model/kronos.py:65-68]() |
| `Kronos` Model | In main transformer layers | Position encoding for sequence prediction [model/kronos.py:254-257]() |

**Sources:** [model/module.py:446-483](), [model/kronos.py:60-257]()

---

## Benefits for Financial Time Series

RoPE provides several advantages for financial time series forecasting:

### 1. Relative Position Encoding

RoPE naturally encodes relative positions between tokens. For financial K-line data, this means the model can understand temporal relationships like "5 candles ago" without explicit absolute position indices.

### 2. Length Extrapolation

Unlike absolute position embeddings, RoPE can extrapolate to sequence lengths longer than those seen during training [model/module.py:294-301](). This is valuable when inference sequences exceed training context windows.

### 3. No Added Parameters

RoPE adds no trainable parameters beyond the attention mechanism itself. The rotation frequencies are deterministic functions of position [model/module.py:287]().

### 4. Preserved Attention Properties

The rotation operation preserves dot-product attention semantics. Since rotation is an orthogonal transformation, it preserves the inner product relative to the rotation angle difference.

**Sources:** [model/module.py:284-312]()

---

## Implementation Details

### Frequency Computation

The inverse frequencies determine how fast different dimensions rotate:

```mermaid
graph LR
    subgraph "Frequency_Initialization"
        Dim["head_dim<br/>(e.g., 64)"]
        Range["arange(0, dim, 2)<br/>[0, 2, 4, ..., 62]"]
        Normalize["/ dim<br/>[0, 0.031, 0.062, ..., 0.969]"]
        Power["10000 ** x"]
        Inverse["1.0 / power"]
        InvFreqBuffer["inv_freq_buffer<br/>model/module.py:287"]
    end
    
    Dim --> Range
    Range --> Normalize
    Normalize --> Power
    Power --> Inverse
    Inverse --> InvFreqBuffer
```

**Diagram: Inverse Frequency Computation**

Lower-frequency dimensions (higher inverse frequency values) rotate slowly, capturing long-range dependencies. Higher-frequency dimensions rotate quickly, capturing fine-grained positional differences [model/module.py:287]().

**Sources:** [model/module.py:287]()

### Rotation Mechanism

The `_rotate_half` function [model/module.py:310-312]() implements the core rotation operation:

1. **Split**: Divide the vector into two halves along the last dimension.
2. **Negate and swap**: Create `[-x2, x1]` from `[x1, x2]`.
3. **Combine with sin/cos**: `(x * cos) + (rotate_half(x) * sin)` [model/module.py:306-307]().

This corresponds to a 2D rotation in each pair of dimensions where `θ = position * inv_freq[i]`.

**Sources:** [model/module.py:310-312]()

---

## Code Reference Summary

```mermaid
graph TB
    subgraph "Core_RoPE_Classes"
        RoPEClass["RotaryPositionalEmbedding<br/>model/module.py:284-312"]
        SelfAttn["MultiHeadAttentionWithRoPE<br/>model/module.py:315-353"]
        CrossAttn["MultiHeadCrossAttentionWithRoPE<br/>model/module.py:356-397"]
    end
    
    subgraph "Used_By"
        TransBlock["TransformerBlock<br/>model/module.py:465-483"]
        DepLayer["DependencyAwareLayer<br/>model/module.py:446-462"]
    end
    
    subgraph "Key_Methods"
        Init["__init__: Initialize inv_freq"]
        UpdateCache["_update_cos_sin_cache: Compute/cache cos/sin"]
        Forward["forward: Apply rotation to q, k"]
        RotateHalf["_rotate_half: Rotation helper"]
    end
    
    RoPEClass --> SelfAttn
    RoPEClass --> CrossAttn
    
    SelfAttn --> TransBlock
    CrossAttn --> DepLayer
    
    RoPEClass --> Init
    RoPEClass --> UpdateCache
    RoPEClass --> Forward
    RoPEClass --> RotateHalf
```

**Diagram: RoPE Code Entity Relationships**

**Sources:** [model/module.py:284-483]()

---

## Configuration and Usage

### Instantiation

RoPE is instantiated automatically when creating attention layers:
- **Head dimension**: RoPE operates on `head_dim = d_model // n_heads` [model/module.py:328]().
- **No hyperparameters**: The base frequency (10000) is hardcoded [model/module.py:287]().
- **Automatic device placement**: Buffers move with the module to GPU/CPU via `register_buffer` [model/module.py:287-291]().

### During Training

During training, RoPE:
1. Computes rotations for the current batch's sequence length [model/module.py:294-301]().
2. Caches cos/sin matrices for efficiency [model/module.py:301]().
3. Applies rotations before attention computation [model/module.py:343]().

### During Inference

During inference, RoPE:
1. Automatically extrapolates to new sequence lengths if they exceed the current cache [model/module.py:294]().
2. Maintains the same rotation frequencies for consistency.

**Sources:** [model/module.py:284-397]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [finetune_csv/data/HK_ali_09988_kline_5min_all.csv](finetune_csv/data/HK_ali_09988_kline_5min_all.csv)
- [requirements.txt](requirements.txt)

</details>



This page provides essential information for developers and contributors working with the Kronos codebase. It covers development environment setup, contribution workflows, testing procedures, and code organization principles for the foundation model for financial K-line sequences.

For detailed dependency information, see [Dependencies](#10.1). For project structure details, see [Project Structure](#10.2). For licensing information, see [License](#10.3).

## Development Environment Setup

### Prerequisites

Kronos requires Python 3.8+ with PyTorch 2.0.0 or higher. The complete dependency list is maintained in `requirements.txt`.

| Requirement | Version | Purpose |
|------------|---------|---------|
| `torch` | >=2.0.0 | Core neural network framework |
| `einops` | 0.8.1 | Tensor manipulation operations |
| `pandas` | 2.2.2 | Data processing and manipulation |
| `numpy` | (latest) | Numerical computations |
| `huggingface_hub` | 0.33.1 | Model loading and distribution |
| `safetensors` | 0.6.2 | Safe model serialization |
| `matplotlib` | 3.9.3 | Visualization |
| `tqdm` | 4.67.1 | Progress bars |

Sources: [requirements.txt:1-11]()

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/shiyu-coder/Kronos.git
cd Kronos
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. For GPU support, ensure CUDA is properly configured with PyTorch.

Sources: [requirements.txt:1-11]()

## Development Workflow

The Kronos development workflow follows a modular approach where different components can be developed and tested independently. The system bridges "Natural Language Space" (high-level concepts) to "Code Entity Space" (specific classes and files).

### System Architecture Mapping

The following diagram maps high-level system concepts to specific code entities within the repository.

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept_Tokenizer["Hierarchical Tokenizer"]
        Concept_Model["Transformer Foundation Model"]
        Concept_Predictor["Inference Engine"]
        Concept_Quantizer["Binary Spherical Quantization"]
    end

    subgraph "Code Entity Space"
        Entity_Tokenizer["KronosTokenizer<br/>kronos/tokenizer.py"]
        Entity_Model["Kronos<br/>kronos/model.py"]
        Entity_Predictor["KronosPredictor<br/>kronos/predictor.py"]
        Entity_Quantizer["BSQuantizer<br/>kronos/tokenizer.py"]
    end

    Concept_Tokenizer --> Entity_Tokenizer
    Concept_Model --> Entity_Model
    Concept_Predictor --> Entity_Predictor
    Concept_Quantizer --> Entity_Quantizer
```
Sources: [kronos/tokenizer.py:1-10](), [kronos/model.py:1-10](), [kronos/predictor.py:1-10]()

### Training and Fine-tuning Workflow

Developers working on model improvements interact with specific training scripts that utilize Distributed Data Parallel (DDP).

**Diagram: Training Pipeline Components**
```mermaid
graph LR
    subgraph "Data Input"
        CSV["CSV Data<br/>finetune_csv/data/"]
    end

    subgraph "Training Logic"
        TS["train_sequential.py"]
        TT["train_tokenizer.py"]
        TP["train_predictor.py"]
    end

    subgraph "Core Library"
        KL["kronos/"]
    end

    CSV --> TS
    TS --> TT
    TS --> TP
    TT --> KL
    TP --> KL
```
Sources: [finetune_csv/train_sequential.py:1-50](), [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-5]()

## Code Organization Principles

- **Modular Design**: Core components like `KronosTokenizer` and `Kronos` are decoupled to allow independent scaling and optimization.
- **Reproducibility**: Training parameters and configurations are centralized in YAML files or script arguments.
- **Distributed Training**: The codebase includes built-in support for `torchrun` and DDP to handle large-scale financial datasets.
- **Clean Interfaces**: The `KronosPredictor` class provides a high-level API that abstracts away the complexity of hierarchical tokenization and auto-regressive sampling.

For details on the directory layout, see [Project Structure](#10.2).

## Testing and Validation

Contributors are expected to validate changes using the following methods:

1. **Regression Tests**: Verify that model outputs remain consistent with baseline versions.
2. **Inference Examples**: Run `prediction_example.py` to ensure the high-level `KronosPredictor` still functions correctly.
3. **Data Pipeline Checks**: Validate that new data formats are correctly handled by the preprocessing logic in the `finetune_csv` directory.

Sources: [finetune_csv/train_sequential.py:1-100]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [webui/requirements.txt](webui/requirements.txt)
- [webui/start.sh](webui/start.sh)
- [webui/templates/index.html](webui/templates/index.html)

</details>



This document outlines the required dependencies and environment setup for the Kronos financial foundation model system. It covers runtime dependencies for inference, development dependencies for training, and specialized requirements for the Web UI.

## Core Dependencies

The Kronos system requires several essential Python packages to function. These are primarily managed through the root `requirements.txt` file.

### Runtime and Development Requirements

The primary dependencies support the two-stage Kronos architecture (Tokenizer and Transformer):

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | Latest | Numerical computing foundation |
| `pandas` | 2.2.2 | Financial data manipulation and time series |
| `torch` | >=2.0.0 | PyTorch deep learning framework |
| `einops` | 0.8.1 | Tensor dimension rearrangement operations |
| `huggingface_hub` | 0.33.1 | Model distribution and loading |
| `matplotlib` | 3.9.3 | Visualization and plotting |
| `tqdm` | 4.67.1 | Progress bar display |
| `safetensors` | 0.6.2 | Secure and fast model weight storage |

Sources: [requirements.txt:1-11]()

### Dependency Architecture

The following diagram shows how core dependencies map to the main system components:

```mermaid
graph TB
    subgraph "Core_Frameworks"
        torch["torch >=2.0.0"]
        numpy["numpy"]
        pandas["pandas == 2.2.2"]
        einops["einops == 0.8.1"]
    end
    
    subgraph "Model_Storage"
        hf_hub["huggingface_hub == 0.33.1"]
        safetensors["safetensors == 0.6.2"]
    end
    
    subgraph "Kronos_Core_Entities"
        KronosTokenizer["KronosTokenizer"]
        KronosModel["Kronos (Transformer)"]
        BSQuantizer["BSQuantizer"]
        KronosPredictor["KronosPredictor"]
    end
    
    subgraph "UI_Layer"
        flask["flask == 2.3.3"]
        plotly["plotly == 5.17.0"]
    end
    
    %% Core mapping
    torch --> KronosModel
    torch --> BSQuantizer
    einops --> KronosModel
    numpy --> KronosPredictor
    pandas --> KronosPredictor
    
    %% Storage mapping
    hf_hub --> KronosTokenizer
    hf_hub --> KronosModel
    safetensors --> KronosModel
    
    %% UI mapping
    flask --> webui_app["webui/app.py"]
    plotly --> webui_app
    pandas --> webui_app
```

Sources: [requirements.txt:1-11](), [webui/requirements.txt:1-7]()

## Web UI Dependencies

The Web UI component has its own set of dependencies located in `webui/requirements.txt`. These are required to run the Flask-based visualization server.

| Package | Version | Purpose |
|---------|---------|---------|
| `flask` | 2.2.3 | Web server framework |
| `flask-cors` | 4.0.0 | Cross-Origin Resource Sharing support |
| `plotly` | 5.17.0 | Interactive financial charting |
| `torch` | >=2.1.0 | Model inference backend for UI |

Sources: [webui/requirements.txt:1-7]()

### Web UI Startup Logic
The `webui/start.sh` script automates the dependency check and installation process for the UI.

```mermaid
graph TD
    start["webui/start.sh"] --> check_python["Check python3"]
    check_python --> check_deps["Check flask, plotly, etc."]
    check_deps -- "Missing" --> install["pip3 install -r requirements.txt"]
    check_deps -- "Present" --> run["python3 app.py"]
    install --> run
```

Sources: [webui/start.sh:21-32]()

## PyTorch Framework Dependencies

The core of Kronos relies heavily on PyTorch for all neural network operations. 

- **Autoregressive Generation**: The `Kronos` class uses PyTorch for the Transformer-based inference loop.
- **Quantization**: `BSQuantizer` utilizes PyTorch for differentiable binary spherical quantization.
- **safetensors**: Used for loading model weights securely, replacing the standard pickle-based `torch.load`.

Sources: [requirements.txt:3,10]()

## Data Processing Dependencies

Financial data processing requires specific versions to ensure consistency in time-series alignment:

- **pandas 2.2.2**: Essential for OHLCV (Open, High, Low, Close, Volume) data manipulation. It is used in the `KronosPredictor` for windowing and normalization.
- **numpy**: Used for underlying array transformations and as a requirement for `pandas`.

Sources: [requirements.txt:1,8](), [webui/requirements.txt:3-4]()

## Model Distribution Dependencies

The system integrates with Hugging Face Hub for model distribution:

- **huggingface_hub 0.33.1**: Enables `from_pretrained()` functionality for `KronosTokenizer` and `Kronos` models.
- **safetensors 0.6.2**: Ensures that downloaded weights are loaded efficiently and safely.

Sources: [requirements.txt:6,10](), [webui/requirements.txt:7]()

## Version Compatibility and Constraints

Specific version constraints are enforced to prevent breaking changes:

- **einops==0.8.1**: Pinned for stable tensor rearrangement operations (e.g., `rearrange`, `repeat`) used in the model architecture.
- **flask==2.3.3**: Required for the Web UI server logic in `webui/app.py`.
- **plotly==5.17.0**: Required for rendering the interactive K-line charts in `webui/templates/index.html`.

Sources: [requirements.txt:5](), [webui/requirements.txt:1,5]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [figures/prediction_example.png](figures/prediction_example.png)
- [finetune_csv/data/HK_ali_09988_kline_5min_all.csv](finetune_csv/data/HK_ali_09988_kline_5min_all.csv)
- [model/__init__.py](model/__init__.py)

</details>



This document provides a comprehensive overview of the Kronos repository organization, describing the purpose and contents of each major directory and file. It serves as a roadmap for developers and contributors to navigate the codebase effectively.

## Repository Layout

The Kronos repository follows a modular structure that separates core model implementation, training infrastructure, user-facing interfaces, and supporting resources. The top-level organization is designed to support multiple user personas: researchers fine-tuning models, developers integrating predictions, and end-users leveraging the web interface.

```mermaid
graph TB
    subgraph "Root Directory"
        Model["model/<br/>Core implementation"]
        Finetune["finetune_csv/<br/>Training pipeline"]
        Examples["examples/<br/>Usage examples"]
        Web["web/<br/>Flask UI"]
        Tests["tests/<br/>Test suite"]
        Figures["figures/<br/>Documentation assets"]
        Config["requirements.txt<br/>README.md<br/>LICENSE"]
    end
    
    Model --> |"imported by"| Examples
    Model --> |"imported by"| Finetune
    Model --> |"imported by"| Web
    Model --> |"tested by"| Tests
    
    Finetune --> |"reads"| Config
    
    style Model fill:#f9f9f9
    style Finetune fill:#f9f9f9
    style Examples fill:#f9f9f9
    style Web fill:#f9f9f9
    style Tests fill:#f9f9f9
```

**Sources:** [.gitignore:1-76](), [model/__init__.py:1-15]()

## Core Model Directory (`model/`)

The `model/` directory contains the fundamental components of the Kronos architecture. This directory implements the two-stage tokenizer-transformer pipeline that defines the system.

### Key Components

The directory exports three primary classes that form the public API through the `model_dict` mapping [model/__init__.py:3-7]().

| Class | Purpose | Code Identifier |
|-------|---------|-------------|
| `Kronos` | Main transformer model for autoregressive forecasting | `Kronos` |
| `KronosTokenizer` | Hybrid quantization with Binary Spherical Quantizer | `KronosTokenizer` |
| `KronosPredictor` | High-level prediction interface with normalization | `KronosPredictor` |

```mermaid
graph LR
    subgraph "model/ Package"
        Init["__init__.py<br/>Public API exports"]
        TokenizerMod["tokenizer.py<br/>KronosTokenizer<br/>BSQ implementation"]
        ModelMod["model.py<br/>Kronos class<br/>TransformerBlock<br/>TemporalEmbedding"]
        PredictorMod["predictor.py<br/>KronosPredictor<br/>Normalization logic"]
    end
    
    Init --> TokenizerMod
    Init --> ModelMod
    Init --> PredictorMod
```

### Import Pattern

The standard import pattern for using Kronos core components is defined in the package initialization file [model/__init__.py:1]():

```python
from model import Kronos, KronosTokenizer, KronosPredictor
```

**Sources:** [model/__init__.py:1-15]()

## Fine-tuning Infrastructure (`finetune_csv/`)

The `finetune_csv/` directory contains a complete training pipeline for domain adaptation using CSV datasets. It includes sample data such as 5-minute K-line sequences for Alibaba (HK:09988) [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-20]().

### Data Format

The fine-tuning pipeline expects CSV files with the following structure:
- **Columns**: `timestamps`, `open`, `close`, `high`, `low`, `volume`, `amount` [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1]().
- **Timestamps**: Formatted as `YYYY/MM/DD HH:MM` [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:2]().

**Sources:** [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-60]()

## Testing and Validation (`tests/`)

The testing infrastructure ensures model reproducibility and correctness. The repository includes specific regression outputs for different context lengths (e.g., 256 and 512) to validate model consistency across updates.

**Sources:** [.gitignore:47-56]()

## Data and Assets

### Figures Directory (`figures/`)

Stores documentation assets including sample prediction visualizations.
- `prediction_example.png`: A Matplotlib-generated visualization showing the model's forecasting performance [figures/prediction_example.png:3]().

**Sources:** [figures/prediction_example.png:1-10]()

## Root-Level Configuration Files

### .gitignore

Defines files and directories excluded from version control to maintain a clean repository:

| Category | Patterns | Purpose |
|----------|----------|---------|
| Python artifacts | `__pycache__/`, `*.py[cod]`, `*.egg-info/` | Ignore compiled Python files and metadata [.gitignore:2-19]() |
| Data files | `*.feather`, `*.parquet`, `*.h5` | Exclude large binary data formats [.gitignore:47-50]() |
| Model checkpoints | `*.pth`, `*.pt`, `*.ckpt`, `*.bin` | Exclude heavy weights/checkpoints [.gitignore:53-56]() |
| Logs | `*.log`, `logs/` | Ignore local execution logs [.gitignore:59-60]() |
| Environments | `.venv/`, `venv/`, `.env` | Exclude local virtual environments [.gitignore:63-69]() |

**Sources:** [.gitignore:1-76]()

## File-to-Component Mapping

This diagram maps high-level system components to their concrete file implementations, bridging conceptual understanding with code navigation:

```mermaid
graph TB
    subgraph "Conceptual Systems"
        TokenizerSys["Tokenizer System<br/>Binary Spherical Quantization"]
        ModelSys["Transformer System<br/>Decoder-only Architecture"]
        PredictorSys["Prediction Interface<br/>Normalization & Batching"]
        TrainSys["Training System<br/>CSV Fine-tuning Pipeline"]
    end
    
    subgraph "File Implementations"
        TokFile["model/tokenizer.py<br/>KronosTokenizer class"]
        ModelFile["model/model.py<br/>Kronos class"]
        PredFile["model/predictor.py<br/>KronosPredictor class"]
        DataFile["finetune_csv/data/...csv<br/>OHLCV Data"]
    end
    
    TokenizerSys --> TokFile
    ModelSys --> ModelFile
    PredictorSys --> PredFile
    TrainSys --> DataFile
```

**Sources:** [model/__init__.py:1-7](), [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-10]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms and conditions for the Kronos codebase. It explains the permissions, limitations, and obligations that apply to users and contributors of the Kronos project.

## License Type

The Kronos project is licensed under the **MIT License**, a permissive open-source license that allows broad usage rights with minimal restrictions.

**Sources:** [LICENSE:1-22]()

## Copyright Information

The copyright for the Kronos software is held by:

*   **Copyright Holder:** ShiYu
*   **Copyright Year:** 2025

**Sources:** [LICENSE:3]()

## License Overview Diagram

```mermaid
graph TB
    License["MIT License<br/>Kronos Project"]
    
    subgraph Permissions["Permissions Granted"]
        Use["Use<br/>Run the software for any purpose"]
        Copy["Copy<br/>Make copies of the software"]
        Modify["Modify<br/>Change and adapt the code"]
        Merge["Merge<br/>Combine with other software"]
        Publish["Publish<br/>Make publicly available"]
        Distribute["Distribute<br/>Share with others"]
        Sublicense["Sublicense<br/>Grant rights to others"]
        Sell["Sell<br/>Commercial distribution"]
    end
    
    subgraph Requirements["Requirements"]
        Notice["Include copyright notice<br/>and license text"]
    end
    
    subgraph Limitations["Limitations"]
        NoWarranty["No Warranty<br/>Provided AS IS"]
        NoLiability["No Liability<br/>Authors not responsible for damages"]
    end
    
    License --> Permissions
    License --> Requirements
    License --> Limitations
```

**Sources:** [LICENSE:1-22]()

## Permissions Granted

Under the MIT License, any person obtaining a copy of the Kronos software is granted the following rights **free of charge** and **without restriction**:

| Permission | Description |
| :--- | :--- |
| **Use** | Execute the software for any purpose, including commercial applications |
| **Copy** | Create copies of the software |
| **Modify** | Alter the source code to suit specific needs |
| **Merge** | Combine the software with other codebases |
| **Publish** | Make the software publicly available |
| **Distribute** | Share copies with others |
| **Sublicense** | Grant licenses to third parties |
| **Sell** | Distribute copies commercially for profit |

**Sources:** [LICENSE:5-9]()

## Conditions and Requirements

The MIT License imposes only one requirement on users:

**The copyright notice and permission notice must be included in all copies or substantial portions of the Software.**

This means that when you:

*   Distribute the Kronos codebase (modified or unmodified)
*   Include Kronos code in another project
*   Share derivative works based on Kronos

You must include both:

1.  The copyright notice: `Copyright (c) 2025 ShiYu`
2.  The full MIT License text

**Sources:** [LICENSE:11-13]()

## Limitations and Disclaimers

The MIT License explicitly limits the liability of the copyright holder:

### No Warranty

The software is provided **"AS IS"** without warranty of any kind, including but not limited to:

*   **Merchantability**: No guarantee that the software is suitable for sale or general use
*   **Fitness for a Particular Purpose**: No guarantee that the software meets specific requirements
*   **Non-infringement**: No guarantee that the software doesn't violate third-party rights

### No Liability

The authors and copyright holders are not liable for:

*   Claims arising from the software
*   Damages (direct, indirect, incidental, special, exemplary, or consequential)
*   Issues arising from the use of or inability to use the software
*   Contractual disputes
*   Tort claims
*   Other legal issues

**Sources:** [LICENSE:15-21]()

## Usage Scenarios

```mermaid
graph LR
    subgraph Academic["Academic Use"]
        Research["Research Projects"]
        Education["Educational Purposes"]
        Papers["Academic Papers"]
    end
    
    subgraph Commercial["Commercial Use"]
        Trading["Trading Systems"]
        Products["Commercial Products"]
        SaaS["SaaS Applications"]
    end
    
    subgraph OpenSource["Open Source"]
        Fork["Fork on GitHub"]
        Contribute["Contribute Back"]
        Distribute["Distribute Modified Versions"]
    end
    
    subgraph Private["Private Use"]
        Internal["Internal Tools"]
        Proprietary["Proprietary Systems"]
        NoPublish["No Public Distribution"]
    end
    
    Kronos["Kronos<br/>MIT Licensed"] --> Academic
    Kronos --> Commercial
    Kronos --> OpenSource
    Kronos --> Private
    
    Academic --> RequireNotice["Must Include License Notice"]
    Commercial --> RequireNotice
    OpenSource --> RequireNotice
    Private --> NoRequirement["No Distribution = No Requirement"]
```

**Sources:** [LICENSE:1-22]()

## Practical Implications for Different Users

### For End Users

If you are using Kronos for prediction or fine-tuning:

*   You can use it freely for any purpose, including commercial applications
*   No need to publish your modifications or share your trained models
*   No need to use the same license for your own work
*   Only requirement: keep the license file if you redistribute the code

### For Researchers

If you are using Kronos in research:

*   You can freely use, modify, and experiment with the code
*   You can publish results without restrictions
*   If you share modified code, include the original copyright notice
*   No requirement to share your modifications unless you choose to distribute them

### For Developers Building Products

If you are incorporating Kronos into commercial products:

*   You can build proprietary applications using Kronos
*   You can sell products that include Kronos
*   You can modify Kronos without sharing changes (if not distributing the code)
*   If you distribute Kronos code (modified or not), include the license notice
*   Your own code can use any license you choose

### For Contributors

If you are contributing to the Kronos project:

*   Your contributions will be under the MIT License
*   ShiYu retains copyright as the original author
*   By submitting pull requests, you agree to license your code under MIT
*   Other developers can use your contributions freely

**Sources:** [LICENSE:1-22]()

## Full License Text

The complete MIT License text for the Kronos project:

```text
MIT License

Copyright (c) 2025 ShiYu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-22]()

## Related Information

*   For information about project dependencies and their licenses, see [10.1 Dependencies]()
*   For information about the project organization, see [10.2 Project Structure]()

**Sources:** [LICENSE:1-22]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [finetune/qlib_test.py](finetune/qlib_test.py)
- [finetune_csv/README.md](finetune_csv/README.md)
- [finetune_csv/README_CN.md](finetune_csv/README_CN.md)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)
- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the Kronos project. It is designed to help onboarding engineers navigate the intersection of deep learning and quantitative finance.

## 1. K-Line and Data Terminology

Terms related to the input financial time series data.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **K-line / Candlestick** | A representation of price movement over a specific time interval, containing OHLCV data. | [README.md:46-47]() |
| **OHLCV** | Standard financial data format: Open, High, Low, Close, and Volume. | [model/kronos.py:127-130]() |
| **Lookback Window** | The number of historical data points (context) provided to the model to generate a forecast. | [finetune_csv/README.md:41-41]() |
| **Predict Window** | The number of future time steps the model is tasked to forecast. | [finetune_csv/README.md:42-42]() |
| **Max Context** | The maximum sequence length (typically 512 or 2048) the Transformer can process. | [webui/app.py:38-54]() |

**Sources:** `README.md`, `model/kronos.py`, `finetune_csv/README.md`, `webui/app.py`

---

## 2. Model Architecture Terms

Definitions for the specific neural network components that comprise the Kronos architecture.

### BSQuantizer (Binary Spherical Quantizer)
A specialized quantization module that maps continuous latent vectors into discrete binary codes. It uses a spherical constraint and entropy-based regularization to ensure high codebook utilization.
*   **s1/s2 bits**: The hierarchical bit split. `s1` bits represent the coarse-grained features (pre-token), while the full `s1+s2` bits represent the fine-grained reconstruction.
*   **Entropy Regularization**: Prevents codebook collapse by penalizing low-entropy distributions of token usage.

### Hierarchical Components
*   **HierarchicalEmbedding**: An embedding layer that handles the multi-part nature of the discrete tokens.
*   **DependencyAwareLayer**: Transformer layers designed to respect the dependency between the `s1` and `s2` prediction stages.

### Position and Normalization
*   **RoPE (Rotary Position Embedding)**: A method for encoding positional information that allows the model to generalize to varying sequence lengths better than absolute embeddings.
*   **RMSNorm**: Root Mean Square Layer Normalization, used for stabilizing training in deep Transformers.

### Model Mapping: Code Entities to Concepts

Title: Kronos Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input K-Lines"]
        B["Discrete Tokens"]
        C["Hierarchical Prediction"]
    end

    subgraph "Code Entity Space"
        A --> D["KronosPredictor.predict"]
        D --> E["KronosTokenizer.encode"]
        E --> F["BinarySphericalQuantizer"]
        F --> G["z_indices (s1, s2)"]
        G --> H["Kronos.forward"]
        H --> I["DependencyAwareLayer"]
        I --> J["TransformerBlock"]
    end
```
**Sources:** [model/kronos.py:13-113](), [model/module.py:39-129](), [model/kronos.py:255-275]()

---

## 3. Training and Distributed Concepts

Terms related to the optimization and scaling of Kronos models.

*   **DDP (Distributed Data Parallel)**: A PyTorch technique for training models across multiple GPUs by replicating the model and synchronizing gradients.
*   **NCCL**: The NVIDIA Collective Communications Library, used as the `DIST_BACKEND` for high-performance GPU-to-GPU communication.
*   **Sequential Training**: The recommended workflow where the `KronosTokenizer` is trained/fine-tuned first, followed by the `Kronos` (predictor) model.
*   **Validation Tracking**: The process of saving the "best" model based on the lowest validation loss during training.

**Sources:** [finetune_csv/README.md:52-90](), [finetune_csv/README.md:92-104]()

---

## 4. Financial and Quantitative Terms

Concepts related to the application of Kronos in trading and market analysis.

*   **Qlib**: An open-source AI-oriented quantitative investment platform used by Kronos for data processing and backtesting. [finetune/qlib_test.py:14-20]()
*   **TopkDropoutStrategy**: A trading strategy implemented in Qlib that holds the top $K$ predicted stocks and drops those that fall out of a specific threshold. [finetune/qlib_test.py:120-125]()
*   **Pure Alpha**: The excess return of an investment relative to the return of a benchmark index.
*   **Instance-level Normalization**: Normalizing each lookback window individually (Z-score) to handle non-stationary financial time series. [finetune/qlib_test.py:84-89]()

**Sources:** [finetune/qlib_test.py:14-162]()

---

## 5. Inference and Sampling Parameters

Parameters used during the `predict` phase to control the stochasticity and quality of the generated forecasts.

| Parameter | Description | Code Pointer |
|:---|:---|:---|
| **Temperature (T)** | Controls the "sharpness" of the probability distribution. Lower values make the model more confident/deterministic. | [webui/app.py:142-142]() |
| **Top-p (Nucleus)** | Samples from the smallest set of tokens whose cumulative probability exceeds $p$. | [webui/app.py:142-142]() |
| **Top-k** | Limits sampling to the $k$ most likely next tokens. | [model/kronos.py:380-385]() |
| **Sample Count** | The number of independent forecast paths to generate for probabilistic ensemble analysis. | [webui/app.py:142-142]() |

### Inference Flow: Data Processing to Result

Title: Inference Parameter Flow
```mermaid
sequenceDiagram
    participant User as "User/WebUI"
    participant KP as "KronosPredictor"
    participant K as "Kronos Model"
    
    User->>KP: predict(df, T, top_p, sample_count)
    KP->>KP: _preprocess(df) [Normalization]
    loop For sample_count
        KP->>K: auto_regressive_inference(T, top_p)
        K-->>KP: Predicted Token Indices
    end
    KP->>KP: _postprocess() [Inverse Normalization]
    KP-->>User: prediction_results (JSON/DF)
```
**Sources:** [model/kronos.py:440-480](), [webui/app.py:125-162](), [examples/prediction_batch_example.py:67-72]()