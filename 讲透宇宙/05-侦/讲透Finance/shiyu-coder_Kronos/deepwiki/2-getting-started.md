<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 2 Getting Started · fetched 2026-11-12 -->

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

