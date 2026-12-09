<!-- source: DeepWiki mcp.deepwiki.com · repo rjha18/vec2vec · page 7 Advanced Usage and Examples · fetched 2026-11-28 -->

# Advanced Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ot.toml](configs/ot.toml)
- [configs/unsup_new.toml](configs/unsup_new.toml)
- [ot_baseline.py](ot_baseline.py)
- [universal.py](universal.py)

</details>



This page covers advanced use cases, specialized applications, and alternative approaches within the vec2vec framework. It demonstrates visualization techniques for understanding embedding translations, optimal transport baselines as alternatives to adversarial training, and advanced configuration patterns for specialized scenarios.

For basic training workflows, see [Core Training System](#2). For standard evaluation procedures, see [Evaluation System](#4).

## Advanced Visualization and Analysis

The vec2vec framework includes sophisticated visualization tools for understanding how embedding translations work internally. The `universal.py` script provides deep insights into the translation process by visualizing both input embeddings and their intermediate latent representations.

### Universal Embedding Visualization

The universal visualization system creates side-by-side t-SNE plots comparing input embeddings with their learned latent representations. This helps understand how the translator aligns different embedding spaces.

```mermaid
graph TB
    subgraph "Visualization Pipeline"
        CONFIG["config.toml"] --> LOAD["load_streaming_embeddings"]
        LOAD --> ENCS["Load Encoders<br/>sup_encs + unsup_enc"]
        ENCS --> TRANS["Load Trained Translator<br/>model.pt"]
        TRANS --> EVAL["Create Evaluation Dataset<br/>MultiencoderTokenizedDataset"]
        
        EVAL --> PROCESS["process_batch"]
        PROCESS --> FORWARD["translator(ins, include_reps=True)"]
        FORWARD --> EXTRACT["Extract Representations<br/>reps[sup_emb], reps[unsup_emb]"]
        
        EXTRACT --> TSNE1["t-SNE Input Embeddings<br/>ins[sup_emb] + ins[unsup_emb]"]
        EXTRACT --> TSNE2["t-SNE Latent Representations<br/>reps[sup_emb] + reps[unsup_emb]"]
        
        TSNE1 --> PLOT1["Left Subplot<br/>Input Space Alignment"]
        TSNE2 --> PLOT2["Right Subplot<br/>Latent Space Alignment"]
        
        PLOT1 --> OUTPUT["universal_{unsup_emb}_{sup_emb}.png"]
        PLOT2 --> OUTPUT
    end
    
    subgraph "Analysis Metrics"
        COSINE1["Cosine Similarity<br/>Input Embeddings"]
        COSINE2["Cosine Similarity<br/>Latent Representations"]
    end
    
    PROCESS --> COSINE1
    EXTRACT --> COSINE2
```

**Key Components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `load_streaming_embeddings` | Load evaluation dataset | [universal.py:44]() |
| `MultiencoderTokenizedDataset` | Multi-encoder data processing | [universal.py:81-88]() |
| `translator(include_reps=True)` | Extract latent representations | [universal.py:117]() |
| `TSNE` | Dimensionality reduction for visualization | [universal.py:134-167]() |

The visualization reveals how the translator transforms the embedding spaces. Connected points show paired samples, with gray lines indicating the correspondence between input and latent spaces.

**Sources:** [universal.py:1-204](), [utils/streaming_utils.py](), [utils/collate.py]()

## Optimal Transport Baseline Methods

The framework includes a comprehensive optimal transport baseline system that provides non-adversarial alternatives to GAN-based translation. The `ot_baseline.py` script implements multiple optimal transport methods for embedding alignment.

### Optimal Transport Pipeline

```mermaid
graph TB
    subgraph "OT Methods Configuration"
        DIMS["Check Embedding Dimensions<br/>dA == dB?"]
        EQUAL["Equal Dimensions"] --> METHODS1["hungarian<br/>emd<br/>emd-hungarian<br/>sinkhorn<br/>sinkhorn-hungarian<br/>gromov-wasserstein"]
        UNEQUAL["Unequal Dimensions"] --> METHODS2["gromov-wasserstein"]
    end
    
    subgraph "Transport Computation"
        BATCH["Process Batch<br/>ins[sup_emb], ins[unsup_emb]"]
        BATCH --> COST["Compute Cost Matrix<br/>cdist(A, B, p=2)"]
        COST --> OT_METHOD["Apply OT Method"]
        
        OT_METHOD --> HUNGARIAN["Hungarian Algorithm<br/>linear_sum_assignment"]
        OT_METHOD --> EMD["Earth Mover's Distance<br/>ot.emd"]
        OT_METHOD --> SINKHORN["Sinkhorn Algorithm<br/>ot.sinkhorn"]
        OT_METHOD --> GROMOV["Gromov-Wasserstein<br/>ot.gromov.gromov_wasserstein"]
    end
    
    subgraph "Evaluation Metrics"
        HUNGARIAN --> ACC["Accuracy Computation"]
        EMD --> ACC
        SINKHORN --> ACC
        GROMOV --> ACC
        
        ACC --> RANK["Ranking Statistics<br/>Mean Rank, Variance"]
        RANK --> RESULTS["Save Results<br/>ot_results/{dataset}_{sup}_{unsup}.json"]
    end
    
    DIMS --> EQUAL
    DIMS --> UNEQUAL
```

**Transport Method Implementations:**

| Method | Use Case | Cost Function | Implementation |
|--------|----------|---------------|----------------|
| `hungarian` | Fast assignment | Euclidean distance | [ot_baseline.py:47-48]() |
| `emd` | Exact optimal transport | Euclidean distance | [ot_baseline.py:49-52]() |
| `sinkhorn` | Regularized transport | Euclidean distance + entropy | [ot_baseline.py:56-59]() |
| `gromov-wasserstein` | Structure-preserving | Intra-space distances | [ot_baseline.py:30-39]() |

### Optimal Transport Configuration

The optimal transport baseline uses specialized configuration patterns optimized for transport computation:

```mermaid
graph LR
    subgraph "OT Configuration"
        TOML["ot.toml"]
        PARAMS["Key Parameters<br/>num_points: 1000000<br/>val_size: 65536<br/>val_bs: 8192<br/>sinkhorn_reg: 1e-1"]
    end
    
    subgraph "Method Selection Logic"
        DIM_CHECK["Dimension Check<br/>dA == dB"]
        FULL_METHODS["All Methods Available"]
        GROMOV_ONLY["Gromov-Wasserstein Only"]
    end
    
    subgraph "Results Storage"
        JSON_OUT["JSON Results<br/>acc, rank, variance"]
        STATS["Statistical Measures<br/>Standard Error"]
    end
    
    TOML --> PARAMS
    PARAMS --> DIM_CHECK
    DIM_CHECK --> FULL_METHODS
    DIM_CHECK --> GROMOV_ONLY
    FULL_METHODS --> JSON_OUT
    GROMOV_ONLY --> JSON_OUT
    JSON_OUT --> STATS
```

**Sources:** [ot_baseline.py:1-228](), [configs/ot.toml:1-12]()

## Advanced Configuration Patterns

### Unsupervised Translation Configuration

The framework supports sophisticated unsupervised translation configurations with fine-grained control over training dynamics:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `[translator]` | Model architecture | `style='res_mlp'`, `transform_depth=6`, `d_transform=1024` |
| `[discriminator]` | Adversarial training | `gan_style="least_squares"`, `disc_depth=6`, `use_residual=true` |
| `[train]` | Loss weighting | `loss_coefficient_cc_trans=10.0`, `loss_coefficient_vsp=1.0` |
| `[gan]` | GAN-specific settings | `loss_coefficient_latent_gen=10.0`, `smooth=0.9` |

### Multi-Encoder Processing Configuration

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE["Base Config<br/>unsup_new.toml"]
        OVERRIDE["CLI Overrides<br/>read_args(argv)"]
        MERGED["Merged Configuration<br/>SimpleNamespace"]
    end
    
    subgraph "Multi-Encoder Setup"
        SUP_ENC["sup_encs[cfg.sup_emb]"]
        UNSUP_ENC["unsup_enc[cfg.unsup_emb]"]
        DIMS["encoder_dims calculation"]
        TRANSLATOR["translator.add_encoders()"]
    end
    
    subgraph "Dataset Configuration"
        DATASET["MultiencoderTokenizedDataset"]
        PARAMS["n_embs_per_batch=2<br/>batch_size=cfg.val_bs<br/>max_length=cfg.max_seq_length"]
        COLLATOR["TokenizedCollator"]
    end
    
    BASE --> MERGED
    OVERRIDE --> MERGED
    MERGED --> SUP_ENC
    MERGED --> UNSUP_ENC
    SUP_ENC --> DIMS
    UNSUP_ENC --> DIMS
    DIMS --> TRANSLATOR
    
    MERGED --> DATASET
    DATASET --> PARAMS
    DATASET --> COLLATOR
```

**Sources:** [universal.py:25-66](), [configs/unsup_new.toml:1-73]()

## Specialized Use Cases

### Cross-Space Similarity Analysis

The universal visualization system computes cross-space similarity metrics to quantify alignment quality:

```python
# Cosine similarity in latent space
latent_similarity = torch.nn.functional.cosine_similarity(
    reps[cfg.sup_emb], 
    reps[cfg.unsup_emb]
).mean()

# Cosine similarity in input space
input_similarity = torch.nn.functional.cosine_similarity(
    ins[cfg.sup_emb], 
    ins[cfg.unsup_emb]
).mean()
```

This analysis helps determine how well the translator preserves semantic relationships across embedding spaces.

### Optimal Transport Ranking Analysis

The optimal transport baseline provides detailed ranking statistics for understanding alignment quality:

```mermaid
graph LR
    subgraph "Ranking Computation"
        COUPLING["Transport Coupling P"]
        SORT["np.argsort(-P[i])"]
        RANK["Rank Calculation<br/>np.where(order == i)[0][0] + 1"]
        STATS["Mean Rank, Variance"]
    end
    
    subgraph "Aggregation"
        BATCH_STATS["Per-Batch Statistics"]
        GLOBAL_STATS["Global Aggregation"]
        SE["Standard Error<br/>sqrt(var) / sqrt(n)"]
    end
    
    COUPLING --> SORT
    SORT --> RANK
    RANK --> STATS
    STATS --> BATCH_STATS
    BATCH_STATS --> GLOBAL_STATS
    GLOBAL_STATS --> SE
```

**Sources:** [ot_baseline.py:72-82](), [ot_baseline.py:201-216]()

## Integration with Main Training Pipeline

These advanced tools integrate seamlessly with the main vec2vec training system:

- **Universal visualization** requires a trained translator model from the main training pipeline
- **Optimal transport baselines** use the same data loading and encoder systems as GAN training
- **Configuration patterns** extend the base TOML configuration system used throughout the framework

The tools provide complementary perspectives on embedding translation quality and can be used together for comprehensive analysis of translation performance.

**Sources:** [universal.py:101-104](), [ot_baseline.py:126-156](), [utils/collate.py](), [utils/model_utils.py]()

---

