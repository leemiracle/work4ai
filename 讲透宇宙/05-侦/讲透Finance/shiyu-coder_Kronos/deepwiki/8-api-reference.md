<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 8 API Reference · fetched 2026-11-12 -->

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

