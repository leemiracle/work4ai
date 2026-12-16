<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Self-Supervised Pre-training · fetched 2026-11-19 -->

# Self-Supervised Pre-training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/prompt.json](tasks/AutoTSF/prompt.json)

</details>



## Purpose and Scope

This page documents the self-supervised pre-training methodology used in AutoTSF's PatchTST approach. Self-supervised pre-training enables the model to learn robust temporal representations from large unlabeled datasets, which can then be transferred to smaller target datasets through fine-tuning. This capability is particularly valuable for time series forecasting tasks where labeled data may be limited.

For information about the core patching mechanism that enables efficient pre-training, see [Patching: From Points to Subseries](#5.1.1). For details on the channel-independent architecture that processes each series independently during pre-training, see [Channel-Independent Architecture](#5.1.2).

---

## Masked Autoencoding Strategy

AutoTSF employs a masked autoencoding pre-training strategy inspired by BERT (for NLP) and MAE (for computer vision). The approach masks a portion of input patches and trains the model to reconstruct the masked content, forcing it to learn meaningful temporal representations.

### Masking Mechanism

The masking process operates at the patch level rather than the point level:

- **Masking Ratio:** 40% of non-overlapping patches are randomly masked during pre-training
- **Masking Granularity:** Entire patches are masked as atomic units, preserving the semantic subseries structure established by patching
- **Reconstruction Target:** The model learns to reconstruct the original values of masked patches from surrounding context

**Diagram: Masked Autoencoding Process**

```mermaid
graph TB
    subgraph "Input Time Series"
        TS["Multivariate Time Series<br/>x^(i)_1:L for each channel i"]
    end
    
    subgraph "Patch Generation"
        Patching["Patching Operation<br/>Divide into N patches<br/>P=patch_len, S=stride"]
        Patches["Patch Sequence<br/>[p1, p2, p3, ..., pN]"]
    end
    
    subgraph "Masking Strategy"
        MaskGen["Random Mask Generator<br/>40% masking ratio<br/>non-overlapping selection"]
        MaskedPatches["Masked Patch Sequence<br/>[p1, [MASK], p3, [MASK], p5, ...]"]
        MaskInfo["Mask Positions<br/>{2, 4, 7, 9, ...}"]
    end
    
    subgraph "Model Processing"
        Embedding["Patch Embedding<br/>W_p * x_p + W_pos"]
        Transformer["Transformer Encoder<br/>Multi-head self-attention<br/>Channel-independent"]
        Reconstruction["Reconstruction Head<br/>Linear projection<br/>back to patch dimension"]
    end
    
    subgraph "Loss Computation"
        Target["Target Patches<br/>Original values at<br/>masked positions"]
        Predicted["Reconstructed Patches<br/>Model predictions"]
        Loss["Reconstruction Loss<br/>MSE(predicted, target)<br/>computed only on masked patches"]
    end
    
    TS --> Patching
    Patching --> Patches
    Patches --> MaskGen
    MaskGen --> MaskedPatches
    MaskGen --> MaskInfo
    
    MaskedPatches --> Embedding
    Embedding --> Transformer
    Transformer --> Reconstruction
    
    Patches --> Target
    MaskInfo --> Target
    Reconstruction --> Predicted
    Target --> Loss
    Predicted --> Loss
    
    Loss -.->|"Backpropagation<br/>Update weights"| Transformer
```

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

### Reconstruction Objective

The pre-training objective minimizes the reconstruction error on masked patches:

$$
\mathcal{L}_{\text{pretrain}} = \frac{1}{|M|} \sum_{n \in M} \| \hat{\mathbf{x}}_n - \mathbf{x}_n \|^2
$$

Where:
- $M$ is the set of masked patch indices
- $\hat{\mathbf{x}}_n$ is the reconstructed patch at position $n$
- $\mathbf{x}_n$ is the original patch at position $n$
- $|M|$ is the number of masked patches

The key insight is that by reconstructing masked patches, the model must learn to:
1. **Extract temporal patterns** from unmasked context patches
2. **Model inter-patch dependencies** to infer missing information
3. **Capture periodicity and trends** that persist across masked regions

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

## Transfer Learning and Fine-tuning

The primary advantage of self-supervised pre-training is the ability to transfer learned representations to downstream forecasting tasks with limited data.

### Pre-training and Transfer Workflow

**Diagram: Transfer Learning Pipeline**

```mermaid
graph LR
    subgraph "Phase 1: Pre-training"
        LargeDS["Large Dataset<br/>e.g., Electricity<br/>321 channels<br/>26,304 timesteps"]
        Pretrain["Self-Supervised<br/>Pre-training<br/>Masked autoencoding<br/>40% masking"]
        PretrainedModel["Pre-trained Weights<br/>Transformer encoder<br/>Patch embeddings<br/>Attention weights"]
    end
    
    subgraph "Phase 2: Fine-tuning"
        SmallDS["Target Dataset<br/>e.g., ETTh1<br/>7 channels<br/>14,400 timesteps"]
        Finetune["Supervised<br/>Fine-tuning<br/>Full forecasting objective<br/>MSE loss on pred_len"]
        FinetunedModel["Task-Specific Model<br/>Adapted to target<br/>distribution"]
    end
    
    subgraph "Benefits"
        Performance["Improved Accuracy<br/>Better generalization<br/>Reduced overfitting"]
        Efficiency["Sample Efficiency<br/>Faster convergence<br/>Less labeled data needed"]
    end
    
    LargeDS --> Pretrain
    Pretrain --> PretrainedModel
    PretrainedModel --> Finetune
    SmallDS --> Finetune
    Finetune --> FinetunedModel
    
    FinetunedModel --> Performance
    FinetunedModel --> Efficiency
```

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

### Transfer Learning Benefits

Self-supervised pre-training on large datasets enables:

| Benefit | Description | Evidence |
|---------|-------------|----------|
| **Robust Representations** | Pre-trained models learn general temporal patterns (periodicity, volatility, trends) that transfer across domains | Pre-trained on Electricity dataset achieved SOTA on multiple smaller datasets |
| **Sample Efficiency** | Fine-tuning requires less labeled data than training from scratch | Effective even when target dataset is significantly smaller than pre-training dataset |
| **Reduced Overfitting** | Pre-trained initialization provides better inductive bias, preventing overfitting to small target datasets | Channel-independent architecture prevents learning spurious cross-channel correlations |
| **Faster Convergence** | Fine-tuning converges faster than random initialization | Pre-trained weights provide better starting point in optimization landscape |

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

## Implementation Considerations

While the AutoTSF methodology specification describes the self-supervised pre-training approach, the implementation details would typically involve:

**Diagram: Code Architecture for Pre-training**

```mermaid
graph TB
    subgraph "Data Pipeline"
        DataLoader["data_provider/data_loader.py<br/>Dataset classes with<br/>masking augmentation"]
        MaskingUtil["utils/masking.py<br/>TriangularCausalMask<br/>ProbMask classes"]
    end
    
    subgraph "Model Components"
        ModelDef["experiment.py<br/>Model class definition<br/>Transformer encoder"]
        PatchEmbed["Patch Embedding Layer<br/>W_p projection<br/>Positional encoding"]
        ReconHead["Reconstruction Head<br/>Linear layer<br/>Output dimension = P"]
    end
    
    subgraph "Training Infrastructure"
        PretrainScript["pretrain.py<br/>(hypothetical)<br/>Pre-training loop<br/>Masked reconstruction"]
        FinetuneScript["exp/exp_main.py<br/>Exp_Main.train()<br/>Supervised fine-tuning"]
        CheckpointMgmt["Checkpoint Management<br/>Save pre-trained weights<br/>Load for fine-tuning"]
    end
    
    subgraph "Loss Functions"
        ReconLoss["Reconstruction Loss<br/>MSE on masked patches<br/>Used in pre-training"]
        ForecastLoss["Forecasting Loss<br/>MSE on predictions<br/>Used in fine-tuning"]
    end
    
    DataLoader --> PretrainScript
    MaskingUtil --> PretrainScript
    ModelDef --> PretrainScript
    PatchEmbed --> ModelDef
    
    PretrainScript --> ReconLoss
    PretrainScript --> CheckpointMgmt
    
    CheckpointMgmt --> FinetuneScript
    ModelDef --> FinetuneScript
    FinetuneScript --> ForecastLoss
    
    ReconHead -.->|"Only used during<br/>pre-training"| PretrainScript
```

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

### Integration with Existing Components

The pre-training capability would integrate with existing AutoTSF components:

- **Masking Utilities:** The existing `utils/masking.py` module provides mask implementations that could be adapted for patch-level masking during pre-training
- **Model Architecture:** The same Transformer encoder defined in `experiment.py` would be used for both pre-training and fine-tuning, with only the output head changing
- **Data Pipeline:** Dataset classes in `data_provider/data_loader.py` would need augmentation to support masked patch generation during pre-training
- **Training Loop:** The `Exp_Main` class in `exp/exp_main.py` handles supervised training and could be extended or paralleled with a pre-training loop

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

## Performance and Advantages

### Empirical Performance Gains

The methodology specification reports significant performance improvements from self-supervised pre-training:

| Training Mode | Dataset | MSE | Improvement |
|---------------|---------|-----|-------------|
| **Supervised (from scratch)** | Traffic | 0.367 | Baseline |
| **Self-supervised pre-training** | Traffic | 0.349 | **4.9% better** |
| **Transfer from Electricity** | Multiple small datasets | SOTA | Achieved state-of-the-art |

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

### Why Self-Supervised Learning Works for Time Series

The success of masked autoencoding for time series can be attributed to several factors:

**Diagram: Learning Mechanisms in Pre-training**

```mermaid
graph TB
    subgraph "Temporal Patterns Learned"
        Periodicity["Periodicity Detection<br/>Daily, weekly cycles<br/>Seasonal patterns"]
        Trends["Trend Modeling<br/>Long-term directions<br/>Momentum patterns"]
        Volatility["Volatility Understanding<br/>Amplitude variations<br/>Noise characteristics"]
    end
    
    subgraph "Architectural Advantages"
        Attention["Self-Attention<br/>Learns patch dependencies<br/>Context aggregation"]
        ChannelIndep["Channel Independence<br/>Per-series specialization<br/>Avoids spurious correlations"]
        Patching["Semantic Patches<br/>Local patterns preserved<br/>Efficient computation"]
    end
    
    subgraph "Pre-training Objective"
        Masking["40% Patch Masking<br/>Forces robust learning<br/>Prevents memorization"]
        Reconstruction["Patch Reconstruction<br/>Requires understanding<br/>temporal structure"]
    end
    
    subgraph "Transfer Capability"
        GeneralRep["General Representations<br/>Domain-agnostic patterns<br/>Reusable across datasets"]
        Adaptation["Fast Adaptation<br/>Few-shot fine-tuning<br/>Sample efficient"]
    end
    
    Masking --> Reconstruction
    Reconstruction --> Attention
    Attention --> Periodicity
    Attention --> Trends
    Attention --> Volatility
    
    ChannelIndep --> Attention
    Patching --> Attention
    
    Periodicity --> GeneralRep
    Trends --> GeneralRep
    Volatility --> GeneralRep
    
    GeneralRep --> Adaptation
```

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

### Key Insights

1. **Transformers Excel at Temporal Abstractions:** Masked pre-training outperformed supervised training on large datasets, suggesting that Transformers are particularly effective at learning abstract temporal patterns when given appropriate objectives

2. **Patch-Level Masking Preserves Semantics:** Unlike point-wise masking, patch-level masking forces the model to reason about meaningful subseries segments, leading to more robust representations

3. **Foundation Model Potential:** The transfer learning capabilities position PatchTST as a building block for time series foundation models that can be pre-trained once and fine-tuned for multiple downstream tasks

4. **Synergy with Channel Independence:** The channel-independent architecture enables pre-training on datasets with different numbers of channels, as each channel is processed independently through shared weights

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

## Relationship to Other Methodology Components

Self-supervised pre-training builds upon and complements the other core methodological innovations:

| Component | Interaction with Pre-training |
|-----------|------------------------------|
| **Patching** ([5.1.1](#5.1.1)) | Patches serve as the atomic units for masking; patch-level reconstruction preserves local semantic patterns |
| **Channel Independence** ([5.1.2](#5.1.2)) | Enables pre-training on datasets with different channel counts; prevents learning dataset-specific cross-channel spurious correlations |
| **Model Architecture** ([5.2](#5.2)) | Same Transformer encoder used for both pre-training and forecasting; only output heads differ |
| **Training Loop** ([5.4.2](#5.4.2)) | Pre-trained weights provide initialization for supervised fine-tuning in `Exp_Main.train()` |

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

