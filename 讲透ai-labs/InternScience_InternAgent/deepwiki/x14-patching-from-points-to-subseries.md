<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Patching: From Points to Subseries · fetched 2026-11-19 -->

# Patching: From Points to Subseries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/prompt.json](tasks/AutoTSF/prompt.json)

</details>



## Purpose and Scope

This page provides a detailed technical explanation of the **patching mechanism** used in the AutoTSF task. Patching transforms individual time points into subseries-level patches, which serve as semantic tokens for the Transformer model. This document covers the mathematical formulation, complexity reduction analysis, and implementation details of the patching transformation.

For the broader methodology context and design rationale, see [AutoTSF Methodology](#5.1). For the channel-independent processing that operates on these patches, see [Channel-Independent Architecture](#5.1.2). For model architecture details, see [Model Architecture](#5.2).

---

## The Problem with Point-wise Tokens

Traditional Transformer-based time series forecasting models treat individual time steps as tokens, analogous to words in NLP. However, this approach has fundamental limitations:

| Issue | Description | Impact |
|-------|-------------|--------|
| **Lack of Semantic Meaning** | Single time points contain minimal contextual information, unlike words in language | Suboptimal attention patterns and poor feature extraction |
| **Quadratic Complexity** | Attention mechanism scales as O(L²) where L is sequence length | Cannot process long look-back windows efficiently |
| **Information Fragmentation** | Local temporal patterns are split across multiple tokens | Model must learn to reconstruct patterns from scattered information |

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

## Patching Mechanism

### Mathematical Formulation

Given a univariate time series x^(i)_{1:L} of length L for channel i, the patching operation divides it into N non-overlapping or overlapping subseries segments called **patches**.

```mermaid
graph LR
    subgraph "Input Time Series"
        TS["x^(i)_{1:L}<br/>L time points"]
    end
    
    subgraph "Patching Parameters"
        P["P: Patch Length<br/>(subseries size)"]
        S["S: Stride<br/>(step size)"]
    end
    
    subgraph "Patched Representation"
        Patch1["Patch 1<br/>x_{1:P}"]
        Patch2["Patch 2<br/>x_{S+1:S+P}"]
        PatchDots["..."]
        PatchN["Patch N<br/>x_{(N-1)S+1:(N-1)S+P}"]
    end
    
    TS --> Patch1
    TS --> Patch2
    TS --> PatchDots
    TS --> PatchN
    
    P -.->|defines| Patch1
    S -.->|determines spacing| Patch2
    
    Patch1 --> Output["N patches<br/>(N ≈ L/S)"]
    Patch2 --> Output
    PatchDots --> Output
    PatchN --> Output
```
**Diagram: Transformation from point-wise sequence to patch-based representation**

The number of patches N is computed as:

```
N = ⌊(L - P) / S⌋ + 2
```

Where:
- **L**: Input sequence length (look-back window)
- **P**: Patch length (number of time steps per patch)
- **S**: Stride (spacing between consecutive patches)
- The "+2" accounts for padding to ensure full coverage

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

### Patch Embedding Transformation

Once the time series is segmented into patches, each patch is projected into a d-dimensional embedding space:

```
x^(i)_d = W_p · x^(i)_p + W_pos
```

Where:
- **x^(i)_p**: Raw patch values (P-dimensional vector)
- **W_p ∈ ℝ^(D×P)**: Learnable projection matrix
- **W_pos**: Positional encoding vector
- **x^(i)_d**: Patch embedding (D-dimensional vector)

```mermaid
graph TB
    subgraph "Patch n for Channel i"
        RawPatch["x^(i)_p<br/>[p₁, p₂, ..., p_P]<br/>Shape: (P,)"]
    end
    
    subgraph "Embedding Layer"
        WpMatrix["W_p<br/>Projection Matrix<br/>Shape: (D, P)"]
        WposVector["W_pos<br/>Positional Encoding<br/>Shape: (D,)"]
    end
    
    subgraph "Patch Embedding"
        Embedded["x^(i)_d<br/>Embedded Patch<br/>Shape: (D,)"]
    end
    
    RawPatch --> MatMul["Matrix Multiplication<br/>W_p · x^(i)_p"]
    WpMatrix --> MatMul
    MatMul --> Add["Addition<br/>+ W_pos"]
    WposVector --> Add
    Add --> Embedded
    
    Embedded --> Transformer["Transformer Encoder<br/>(Self-Attention Layers)"]
```
**Diagram: Patch embedding and projection pipeline**

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Complexity Reduction Analysis

### Attention Complexity Comparison

The patching mechanism achieves significant computational savings by reducing the number of tokens processed by the Transformer:

| Configuration | Token Count | Attention Complexity | Relative Cost |
|--------------|-------------|---------------------|---------------|
| **Point-wise (baseline)** | L | O(L²) | 1.0× |
| **Patched (stride S)** | N ≈ L/S | O((L/S)²) | 1/S² |

**Example:** For L=336, P=16, S=8:
- N = ⌊(336-16)/8⌋ + 2 = 42 patches
- Complexity reduction: (336²)/(42²) ≈ 64× reduction
- Observed training speedup: up to 22× on Traffic dataset

```mermaid
graph TB
    subgraph "Scenario Comparison"
        Config1["Point-wise Tokens<br/>L=336 points<br/>Complexity: O(336²) = O(112,896)"]
        Config2["Patched Tokens<br/>N=42 patches<br/>Complexity: O(42²) = O(1,764)"]
    end
    
    subgraph "Performance Impact"
        Memory1["Memory Usage:<br/>~64× reduction"]
        Compute1["Compute Time:<br/>~22× faster (empirical)"]
        Accuracy1["Forecasting Accuracy:<br/>MSE: 0.397 → 0.367<br/>(8.1% improvement)"]
    end
    
    Config1 -.->|patching transforms| Config2
    Config2 --> Memory1
    Config2 --> Compute1
    Config2 --> Accuracy1
```
**Diagram: Computational benefits of patching**

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Semantic Preservation

### Local Pattern Retention

Unlike point-wise tokens, patches preserve **local semantic information** within each subseries segment. This addresses the fundamental mismatch between time series data and traditional NLP tokenization:

| Aspect | Point-wise Tokens | Patch-based Tokens |
|--------|-------------------|-------------------|
| **Semantic Content** | Individual values lack context | Subseries captures local patterns (trends, seasonality) |
| **Pattern Representation** | Multi-step patterns fragmented | Patterns contained within patches |
| **Attention Target** | Learns relationships between isolated points | Learns relationships between meaningful subseries |

```mermaid
graph TB
    subgraph "Single Point Token"
        Point["Time t<br/>Value: v_t<br/><br/>Limited semantic meaning"]
    end
    
    subgraph "Patch Token (P=16)"
        Patch["Subseries t to t+15<br/>Values: [v_t, v_{t+1}, ..., v_{t+15}]<br/><br/>Contains:<br/>- Local trend<br/>- Short-term seasonality<br/>- Pattern context"]
    end
    
    subgraph "Semantic Features Captured"
        Trend["Trend Direction<br/>(increasing/decreasing)"]
        Season["Seasonal Pattern<br/>(daily/hourly cycles)"]
        Volatility["Volatility Level<br/>(variance within patch)"]
        Shape["Pattern Shape<br/>(peaks, troughs)"]
    end
    
    Point -.->|lacks| Trend
    Point -.->|lacks| Season
    Point -.->|lacks| Volatility
    Point -.->|lacks| Shape
    
    Patch --> Trend
    Patch --> Season
    Patch --> Volatility
    Patch --> Shape
```
**Diagram: Semantic content comparison between point-wise and patch-based tokens**

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Empirical Performance Impact

### Look-back Window Extension

Patching enables the use of **longer look-back windows** without prohibitive computational costs, which directly improves forecasting accuracy:

| Configuration | Look-back L | MSE (Traffic) | Training Time Relative to Baseline |
|--------------|-------------|---------------|-----------------------------------|
| Downsampled | 380 | 0.447 | 1.0× |
| Point-wise (full) | 336 | 0.397 | ~22× slower |
| **Patched (P=16, S=8)** | **336** | **0.367** | **1.0×** |

**Key Findings:**
- Patching achieves **8.1% MSE reduction** (0.397 → 0.367) compared to point-wise tokens
- Maintains **22× speedup** while using full-resolution data
- Longer context (L=336 vs L=380 downsampled) improves forecasting despite shorter nominal length

```mermaid
graph LR
    subgraph "Experimental Results"
        Baseline["Downsampled<br/>L=380<br/>MSE: 0.447"]
        Pointwise["Point-wise<br/>L=336<br/>MSE: 0.397<br/>22× slower"]
        Patched["Patched<br/>L=336, P=16, S=8<br/>MSE: 0.367<br/>1× baseline speed"]
    end
    
    Baseline -.->|accuracy loss| Improvement1["11.2% worse MSE"]
    Pointwise -.->|too slow| Problem["Impractical training time"]
    Patched --> Success1["Best Accuracy<br/>8.1% better than point-wise"]
    Patched --> Success2["Efficient Training<br/>Same speed as downsampled"]
    
    Success1 --> Conclusion["Patching enables<br/>accuracy + efficiency"]
    Success2 --> Conclusion
```
**Diagram: Performance comparison across tokenization strategies**

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Design Rationale and Inspiration

The patching approach draws inspiration from successful tokenization strategies in computer vision and natural language processing:

| Domain | Analogous Technique | Key Insight |
|--------|-------------------|------------|
| **Computer Vision** | ViT (Vision Transformer) image patches | Pixels are too fine-grained; patches capture local visual structure |
| **Natural Language** | Subword tokenization (BPE, WordPiece) | Character-level is too granular; subwords balance vocabulary and semantics |
| **Time Series (PatchTST)** | Subseries patching | Points are too atomic; subseries capture local temporal patterns |

The adaptation to time series required careful consideration:
- Unlike images, time series have temporal ordering (patches must respect causality)
- Unlike language, time series are continuous (patch boundaries are arbitrary)
- Stride parameter S controls overlap, enabling flexible context sharing

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Implementation Considerations

### Padding Strategy

The "+2" term in the patch count formula accounts for padding:
- **Start padding**: Ensures the first patch begins at t=1
- **End padding**: Ensures the last patch covers the final time steps

Without padding, the formula would be `N = ⌊(L - P) / S⌋ + 1`, potentially losing information from boundary regions.

### Parameter Selection Guidelines

| Parameter | Typical Range | Selection Criteria |
|-----------|---------------|-------------------|
| **Patch Length (P)** | 12-24 | Should capture meaningful local patterns (e.g., daily cycles for hourly data) |
| **Stride (S)** | P/2 to P | Smaller S → more overlap → better local continuity; larger S → more efficiency |
| **Look-back (L)** | 96-336 | Determined by domain requirements; patching enables longer windows |

**Trade-offs:**
- Larger P: More semantic content per patch, but fewer patches (less granularity)
- Smaller S: More patches, higher computational cost, but better temporal resolution
- Longer L: More historical context, but requires efficient patching to remain tractable

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Integration with Channel-Independence

Patching operates **independently on each channel** in multivariate time series. For a dataset with C channels, each channel x^(i) is patched separately, producing N patches per channel:

```mermaid
graph TB
    subgraph "Multivariate Input (C channels)"
        Ch1["Channel 1<br/>x^(1)_{1:L}"]
        Ch2["Channel 2<br/>x^(2)_{1:L}"]
        ChDots["..."]
        ChC["Channel C<br/>x^(C)_{1:L}"]
    end
    
    subgraph "Parallel Patching"
        Patch1["Patching<br/>(P=16, S=8)"]
        Patch2["Patching<br/>(P=16, S=8)"]
        PatchDots["..."]
        PatchC["Patching<br/>(P=16, S=8)"]
    end
    
    subgraph "Patched Representations"
        Out1["N patches<br/>for channel 1"]
        Out2["N patches<br/>for channel 2"]
        OutDots["..."]
        OutC["N patches<br/>for channel C"]
    end
    
    Ch1 --> Patch1 --> Out1
    Ch2 --> Patch2 --> Out2
    ChDots --> PatchDots --> OutDots
    ChC --> PatchC --> OutC
    
    Out1 --> Transformer["Shared Transformer<br/>(processes each channel independently)"]
    Out2 --> Transformer
    OutDots --> Transformer
    OutC --> Transformer
```
**Diagram: Per-channel patching in multivariate time series**

This channel-independent patching enables:
- **Weight sharing**: Same projection matrix W_p for all channels
- **Scalability**: Computational cost scales linearly with C, not quadratically
- **Generalization**: Model learns channel-agnostic temporal patterns

For details on why channel-independence is beneficial, see [Channel-Independent Architecture](#5.1.2).

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

## Summary

The patching mechanism is the foundational innovation that enables efficient and accurate Transformer-based time series forecasting:

1. **Transforms** individual time points into subseries-level patches (P consecutive points)
2. **Reduces** attention complexity from O(L²) to O((L/S)²), achieving up to 22× speedup
3. **Preserves** local semantic patterns within each patch, unlike point-wise tokens
4. **Enables** longer look-back windows (L=336+) that improve forecasting accuracy
5. **Projects** patches into embeddings via learnable matrix W_p and positional encoding

The empirical validation shows consistent improvements: 8.1% MSE reduction on Traffic dataset while maintaining computational efficiency. This design choice reframes time series modeling to align with the semantic granularity requirements of Transformer architectures.

**Sources:** [tasks/AutoTSF/prompt.json:5-5]()

---

