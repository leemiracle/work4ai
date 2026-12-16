<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 9 Advanced Topics · fetched 2026-11-12 -->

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

