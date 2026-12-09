<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 5 Evaluation and Analysis · fetched 2026-11-28 -->

# Evaluation and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sae_lens/evals.py](sae_lens/evals.py)
- [sae_lens/training/sae_trainer.py](sae_lens/training/sae_trainer.py)
- [scripts/wandb_to_hf.ipynb](scripts/wandb_to_hf.ipynb)
- [tests/_comparison/sae_lens_old/load_model.py](tests/_comparison/sae_lens_old/load_model.py)
- [tests/test_evals.py](tests/test_evals.py)
- [tests/training/test_sae_trainer.py](tests/training/test_sae_trainer.py)
- [tutorials/basic_loading_and_analysing.ipynb](tutorials/basic_loading_and_analysing.ipynb)
- [tutorials/evaluating_saes_with_sae_lens_evals.ipynb](tutorials/evaluating_saes_with_sae_lens_evals.ipynb)
- [tutorials/logits_lens_with_features.ipynb](tutorials/logits_lens_with_features.ipynb)
- [tutorials/test_loading_llama_8b_distill.ipynb](tutorials/test_loading_llama_8b_distill.ipynb)
- [tutorials/training_a_gated_sae.ipynb](tutorials/training_a_gated_sae.ipynb)
- [tutorials/training_a_sparse_autoencoder.ipynb](tutorials/training_a_sparse_autoencoder.ipynb)
- [tutorials/tutorial_2_0.ipynb](tutorials/tutorial_2_0.ipynb)
- [tutorials/using_an_sae_as_a_steering_vector.ipynb](tutorials/using_an_sae_as_a_steering_vector.ipynb)

</details>



This page covers the evaluation and analysis systems in SAE Lens for assessing SAE quality and understanding learned features. The evaluation system provides quantitative metrics to measure reconstruction quality, sparsity, and model behavior preservation. The analysis tools help interpret what features represent and how they affect model behavior.

For details on specific metrics and their interpretation, see [Evaluation Metrics](#5.1). For step-by-step instructions on running evaluations, see [Running Evaluations](#5.2). For feature interpretation techniques, see [Feature Interpretation](#5.3).

## System Overview

The evaluation and analysis system consists of two main subsystems:

1. **Quantitative Evaluation**: Computing numerical metrics to assess SAE quality across multiple dimensions (reconstruction, sparsity, downstream effects)
2. **Qualitative Analysis**: Tools for understanding and interpreting individual features through visualization, statistical analysis, and causal interventions

These systems are used throughout the SAE lifecycle - during training for monitoring progress, after training for quality assessment, and during research for understanding feature behavior.

```mermaid
graph TB
    subgraph "Evaluation System"
        EvalConfig["EvalConfig<br/>[sae_lens/evals.py:62-83]"]
        run_evals["run_evals()<br/>[sae_lens/evals.py:108-289]"]
        get_downstream["get_downstream_reconstruction_metrics()<br/>[sae_lens/evals.py:315-381]"]
        get_sparsity["get_sparsity_and_variance_metrics()<br/>[sae_lens/evals.py:384-597]"]
    end
    
    subgraph "Analysis Tools"
        LogitLens["Logit Weight Analysis<br/>[tutorials/logits_lens_with_features.ipynb]"]
        TSEA["Token Set Enrichment Analysis<br/>[sae_lens/tutorial/tsea.py]"]
        MaxAct["Max Activating Examples<br/>[sae_dashboard integration]"]
    end
    
    subgraph "Inputs"
        SAE["SAE Model"]
        Model["HookedRootModule"]
        ActStore["ActivationsStore"]
        Scaler["ActivationScaler"]
    end
    
    subgraph "Outputs"
        ScalarMetrics["Scalar Metrics<br/>(L0, MSE, CE Loss, etc.)"]
        FeatureMetrics["Feature-wise Metrics<br/>(density, encoder norms, etc.)"]
        Dashboards["Feature Dashboards"]
    end
    
    SAE --> run_evals
    Model --> run_evals
    ActStore --> run_evals
    Scaler --> run_evals
    EvalConfig --> run_evals
    
    run_evals --> get_downstream
    run_evals --> get_sparsity
    
    get_downstream --> ScalarMetrics
    get_sparsity --> ScalarMetrics
    get_sparsity --> FeatureMetrics
    
    SAE --> LogitLens
    SAE --> TSEA
    SAE --> MaxAct
    
    LogitLens --> Dashboards
    TSEA --> Dashboards
    MaxAct --> Dashboards
```

**Evaluation System Architecture**

Sources: [sae_lens/evals.py:1-289](), [tutorials/evaluating_saes_with_sae_lens_evals.ipynb:1-100]()

## Core Components

### EvalConfig

The `EvalConfig` dataclass [sae_lens/evals.py:62-83]() controls which metrics are computed during evaluation. All metrics are disabled by default, allowing fine-grained control over computation:

| Configuration Field | Purpose | Default |
|-------------------|---------|---------|
| `batch_size_prompts` | Batch size for evaluation prompts | None (uses store default) |
| `n_eval_reconstruction_batches` | Batches for reconstruction metrics | 10 |
| `compute_kl` | KL divergence between original and reconstructed outputs | False |
| `compute_ce_loss` | Cross-entropy loss comparison | False |
| `n_eval_sparsity_variance_batches` | Batches for sparsity/variance metrics | 1 |
| `compute_l2_norms` | L2 norm preservation metrics | False |
| `compute_sparsity_metrics` | L0 and L1 sparsity | False |
| `compute_variance_metrics` | Explained variance and MSE | False |
| `compute_featurewise_density_statistics` | Per-feature activation density | False |
| `compute_featurewise_weight_based_metrics` | Encoder/decoder weight statistics | False |

To enable all metrics, use `get_eval_everything_config()` [sae_lens/evals.py:85-104]():

```python
eval_config = get_eval_everything_config(
    batch_size_prompts=16,
    n_eval_reconstruction_batches=10,
    n_eval_sparsity_variance_batches=200
)
```

Sources: [sae_lens/evals.py:62-104](), [tests/test_evals.py:48-54]()

### run_evals Function

The main entry point for evaluation is `run_evals()` [sae_lens/evals.py:108-289](), which orchestrates all metric computation:

```python
def run_evals(
    sae: SAE[Any],
    activation_store: ActivationsStore,
    model: HookedRootModule,
    activation_scaler: ActivationScaler,
    eval_config: EvalConfig = EvalConfig(),
    model_kwargs: Mapping[str, Any] = {},
    exclude_special_tokens: Iterable[int] | bool = True,
    verbose: bool = False,
) -> tuple[dict[str, Any], dict[str, Any]]:
```

The function returns two dictionaries:
1. **Scalar metrics** grouped by category (model behavior preservation, reconstruction quality, shrinkage, sparsity, token stats)
2. **Feature-wise metrics** as lists indexed by feature (density, encoder norms, cosine similarity)

Sources: [sae_lens/evals.py:108-289](), [tests/test_evals.py:163-178]()

## Metric Categories

Metrics are organized into six categories [sae_lens/evals.py:137-144]():

```mermaid
graph LR
    subgraph "Metric Categories"
        ModelBehavior["model_behavior_preservation<br/>(KL divergence)"]
        ModelPerf["model_performance_preservation<br/>(CE loss)"]
        ReconQual["reconstruction_quality<br/>(explained variance, MSE, cossim)"]
        Shrinkage["shrinkage<br/>(L2 norm preservation)"]
        Sparsity["sparsity<br/>(L0, L1)"]
        TokenStats["token_stats<br/>(evaluation scale)"]
    end
    
    ReconMetrics["get_downstream_reconstruction_metrics()"]
    SparsityMetrics["get_sparsity_and_variance_metrics()"]
    WeightMetrics["get_featurewise_weight_based_metrics()"]
    
    ReconMetrics --> ModelBehavior
    ReconMetrics --> ModelPerf
    
    SparsityMetrics --> ReconQual
    SparsityMetrics --> Shrinkage
    SparsityMetrics --> Sparsity
    
    WeightMetrics --> FeatureWise["feature_metrics dict"]
```

**Metric Category Mapping**

### Model Behavior Preservation

These metrics [sae_lens/evals.py:165-173]() measure how much the SAE affects the model's output distribution:

- **kl_div_with_sae**: KL divergence between original and SAE-reconstructed logits
- **kl_div_with_ablation**: KL divergence when ablating the activations (baseline)
- **kl_div_score**: `(kl_with_ablation - kl_with_sae) / kl_with_ablation` - higher is better

The computation [sae_lens/evals.py:732-755]() uses the standard KL divergence formula where the SAE-reconstructed distribution is compared to the original.

Sources: [sae_lens/evals.py:165-174](), [sae_lens/evals.py:732-755](), [tutorials/evaluating_saes_with_sae_lens_evals.ipynb:225-232]()

### Reconstruction Quality

These metrics [sae_lens/evals.py:238-249]() measure how well the SAE reconstructs the original activations:

- **explained_variance**: `1 - residual_variance / total_variance` using correct formula [sae_lens/evals.py:582-588]()
- **explained_variance_legacy**: Older formula for backward compatibility [sae_lens/evals.py:543]()
- **mse**: Mean squared error between input and reconstruction [sae_lens/evals.py:536]()
- **cossim**: Cosine similarity between normalized input and output [sae_lens/evals.py:558-564]()

The explained variance computation properly accounts for variance across the entire evaluation set rather than per-batch.

Sources: [sae_lens/evals.py:238-249](), [sae_lens/evals.py:531-588](), [tests/test_evals.py:585-643]()

### Sparsity Metrics

These metrics [sae_lens/evals.py:230-236]() quantify how sparse the SAE feature activations are:

- **l0**: Average number of active features per token [sae_lens/evals.py:526-529]()
- **l1**: Average sum of feature activation magnitudes [sae_lens/evals.py:527-529]()

L0 is computed as the count of non-zero activations. For sparse tensors, the code properly handles conversion to dense [sae_lens/evals.py:478-479]().

Sources: [sae_lens/evals.py:230-236](), [sae_lens/evals.py:525-529]()

## Evaluation Workflow

```mermaid
graph TB
    Start["Start Evaluation"]
    Setup["Configure EvalConfig"]
    
    CheckRecon{"Compute<br/>reconstruction<br/>metrics?"}
    ReconLoop["Loop over n_eval_reconstruction_batches"]
    GetTokens1["activation_store.get_batch_tokens()"]
    ReconMetrics["get_recons_loss()<br/>Compute KL/CE for batch"]
    AggRecon["Aggregate reconstruction metrics"]
    
    CheckSparsity{"Compute<br/>sparsity/variance<br/>metrics?"}
    SparsityLoop["Loop over n_eval_sparsity_variance_batches"]
    GetTokens2["activation_store.get_batch_tokens()"]
    RunModel["model.run_with_cache()"]
    Extract["Extract activations at hook_name"]
    EncDec["sae.encode() -> sae.decode()"]
    CalcMetrics["Calculate L0, L1, MSE, variance, etc."]
    AggSparsity["Aggregate sparsity/variance metrics"]
    
    CheckWeight{"Compute<br/>weight<br/>metrics?"}
    WeightMetrics["get_featurewise_weight_based_metrics()<br/>Encoder/decoder norms & cosine sim"]
    
    Combine["Combine all metrics into output dicts"]
    Return["Return (scalar_metrics, feature_metrics)"]
    
    Start --> Setup
    Setup --> CheckRecon
    
    CheckRecon -->|Yes| ReconLoop
    ReconLoop --> GetTokens1
    GetTokens1 --> ReconMetrics
    ReconMetrics --> AggRecon
    AggRecon --> CheckSparsity
    CheckRecon -->|No| CheckSparsity
    
    CheckSparsity -->|Yes| SparsityLoop
    SparsityLoop --> GetTokens2
    GetTokens2 --> RunModel
    RunModel --> Extract
    Extract --> EncDec
    EncDec --> CalcMetrics
    CalcMetrics --> AggSparsity
    AggSparsity --> CheckWeight
    CheckSparsity -->|No| CheckWeight
    
    CheckWeight -->|Yes| WeightMetrics
    WeightMetrics --> Combine
    CheckWeight -->|No| Combine
    
    Combine --> Return
```

**Evaluation Execution Flow**

The evaluation system processes batches sequentially, computing metrics for each batch and aggregating results. Special token handling [sae_lens/evals.py:118-122]() allows filtering BOS/EOS/PAD tokens from metrics. The `activation_store` is reset after reconstruction metrics [sae_lens/evals.py:190]() to ensure independent sampling.

Sources: [sae_lens/evals.py:108-289](), [tests/test_evals.py:163-246]()

## Command-Line Interface

The evaluation system includes a CLI for batch evaluation across multiple SAEs [sae_lens/evals.py:789-906]():

```python
# Evaluate SAEs matching regex patterns
python -m sae_lens.evals "gpt2-small-res-jb" "blocks.10.*" \
    --batch_size_prompts 16 \
    --n_eval_reconstruction_batches 20 \
    --n_eval_sparsity_variance_batches 200 \
    --output_dir "eval_results"
```

The `multiple_evals()` function [sae_lens/evals.py:789-881]() handles:
- SAE discovery via regex patterns [sae_lens/evals.py:772-782]()
- Model loading and caching (reuses model across SAEs for the same model_name)
- Dataset configuration (multiple datasets and context lengths)
- Results output in JSON and CSV formats [sae_lens/evals.py:919-951]()

Results are saved with filenames like `{sae_release}-{sae_id}_{context_size}_{dataset}.json` for individual SAEs and aggregated in `all_eval_results.json` and `all_eval_results.csv`.

Sources: [sae_lens/evals.py:789-951](), [tutorials/evaluating_saes_with_sae_lens_evals.ipynb:58-126](), [tests/test_evals.py:669-704]()

## Analysis Tools Overview

Beyond quantitative metrics, SAE Lens provides several analysis tools for understanding feature behavior:

### Logit Weight Analysis

Analysis of how SAE features project onto the unembedding matrix to understand their effect on model outputs. The tutorial [tutorials/logits_lens_with_features.ipynb:160-169]() demonstrates computing projection statistics:

```python
W_U_stats_df, dec_projection_onto_W_U = get_W_U_W_dec_stats_df(
    W_dec, model, cosine_sim=False
)
```

Key statistics computed include mean, standard deviation, skewness, and kurtosis of logit weight distributions [tutorials/logits_lens_with_features.ipynb:113-133]().

Sources: [tutorials/logits_lens_with_features.ipynb:9-203]()

### Token Set Enrichment Analysis (TSEA)

Statistical method adapted from Gene Set Enrichment Analysis to identify token sets enriched in a feature's top activating tokens. The tutorial [tutorials/logits_lens_with_features.ipynb:360-433]() shows defining token sets and computing enrichment scores:

```python
df_enrichment_scores = get_enrichment_df(
    dec_projection_onto_W_U,  # feature projections
    features_ordered_by_skew,  # features to analyze
    token_set_selected,  # predefined token sets
)
```

Token sets can be defined by regex patterns, part-of-speech tags, or custom lists. Enrichment scores indicate whether a feature's top logits are statistically enriched for tokens in a given set.

Sources: [tutorials/logits_lens_with_features.ipynb:360-741](), [sae_lens/tutorial/tsea.py]()

### Feature Visualization

Integration with Neuronpedia allows viewing pre-generated feature dashboards with max activating examples, logit distributions, and automated interpretations. See [Neuronpedia Integration](#6) for details on generating and uploading visualizations.

Sources: [tutorials/tutorial_2_0.ipynb:1-100](), [sae_lens/analysis/neuronpedia_integration.py]()

## Integration with Training

During training, the `SAETrainer` class [sae_lens/training/sae_trainer.py:389-408]() periodically runs evaluations:

```python
if (self.n_training_steps + 1) % (
    self.cfg.logger.wandb_log_frequency
    * self.cfg.logger.eval_every_n_wandb_logs
) == 0:
    eval_metrics = self.evaluator(
        self.sae, 
        self.data_provider, 
        self.activation_scaler
    )
    wandb.log(eval_metrics, step=self.n_training_steps)
```

The `LLMSaeEvaluator` wrapper [sae_lens/llm_sae_training_runner.py]() adapts the evaluation system for use during training with configurable batch sizes and metric selection.

Sources: [sae_lens/training/sae_trainer.py:389-408](), [tests/training/test_sae_trainer.py:59-78]()

## Special Considerations

### Hook Z Reshaping

For SAEs trained on attention head outputs (`hook_z`), the evaluation system temporarily disables reshaping mode [sae_lens/evals.py:131-135]() to ensure correct activation dimensions, then restores the original state [sae_lens/evals.py:262-267]().

### Sparse Tensor Support

The code handles sparse feature activations (used by TopK SAEs) by converting to dense when necessary [sae_lens/evals.py:478-479](), [sae_lens/evals.py:298-299]().

### Activation Scaling

The `ActivationScaler` [sae_lens/training/activation_scaler.py]() is applied consistently in evaluation to match training behavior when `normalize_activations` is configured [sae_lens/evals.py:470-471](), [sae_lens/evals.py:482]().

Sources: [sae_lens/evals.py:131-135](), [sae_lens/evals.py:262-267](), [sae_lens/evals.py:470-482]()

---

