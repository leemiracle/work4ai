<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 11 Glossary · fetched 2026-11-12 -->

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