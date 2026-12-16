<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Evaluator and Variate Chunking · fetched 2026-11-19 -->

# Evaluator and Variate Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/evaluator.py](src/timesfm3/evaluator.py)
- [src/timesfm3/timesfm3_forecaster.py](src/timesfm3/timesfm3_forecaster.py)
- [src/timesfm3/torch/evaluator.py](src/timesfm3/torch/evaluator.py)

</details>



## Purpose and Scope
This section documents the `TimesFM3Evaluator` class defined in `[src/timesfm3/torch/evaluator.py:32-44]`, which extends `TimesFM3Forecaster` (`[src/timesfm3/torch/timesfm3_forecaster.py]()`) to specialize inference for zero-shot benchmark evaluations. It covers benchmark-locked defaults, univariate unrolling, covariate subsampling, variate chunking when inputs exceed `_MAX_VARIATES_PER_FORWARD` `[src/timesfm3/torch/evaluator.py:29-29]`, and result concatenation.

---

## Benchmark-Locked Defaults

`TimesFM3Evaluator` overrides `predict_batch` to lock down configurations typically required for standardized benchmark evaluation in TimesFM 3.0 `[src/timesfm3/torch/evaluator.py:46-60]`. Unlike general-purpose inference, the evaluator enforces specific parameter defaults to ensure reproducible comparison against benchmark suites:

*   `return_quantiles=True`: Always computes prediction intervals/quantiles `[src/timesfm3/torch/evaluator.py:53-53]`.
*   `use_symmetric_averaging=True`: Applies symmetric averaging across patch variants `[src/timesfm3/torch/evaluator.py:54-54]`.
*   `make_positive=True`: Clamps outputs to non-negative values when appropriate `[src/timesfm3/torch/evaluator.py:55-55]`.
*   `sort_quantiles=True`: Sorts predicted quantiles monotonically `[src/timesfm3/torch/evaluator.py:56-56]`.
*   `use_znorm=False`: Disables Z-normalization by default `[src/timesfm3/torch/evaluator.py:57-57]`.
*   `padding_mode="none"`: Disables padding manipulation in favor of explicit handling `[src/timesfm3/torch/evaluator.py:58-58]`.

```mermaid
graph TD
    UserCall["UserCall: predict_batch()"] --> TimesFM3Evaluator["TimesFM3Evaluator"]
    TimesFM3Evaluator --> Check{"univariate == True?"}
    Check -->|Yes| UnivariatePath["Univariate Unrolling Path"]
    Check -->|No| MultivariatePath["Multivariate / Covariate Path"]
    MultivariatePath --> CheckLimit["Check total_variates > _MAX_VARIATES_PER_FORWARD"]
    CheckLimit -->|Exceeds Limit| CovariateSubsampling["Covariate Subsampling"]
    CovariateSubsampling --> TargetChunking["Target Variate Chunking"]
    CheckLimit -->|Within Limit| DirectForward["Direct Forward Pass"]
    
    Sources: "[src/timesfm3/torch/evaluator.py:46-141]()"
```

Sources: `[src/timesfm3/torch/evaluator.py:46-141]()`

---

## Univariate Unrolling

When `univariate=True` is passed to `TimesFM3Evaluator.predict_batch()`, multi-channel inputs or batches of mixed dimensionality are unrolled into independent univariate series before forwarding `[src/timesfm3/torch/evaluator.py:70-122]`.

The unrolling procedure follows these steps:
1. Iterates through each context in `contexts` and converts it via `np.atleast_2d()` `[src/timesfm3/torch/evaluator.py:75-84]`.
2. Extracts each channel/variate as an independent 1D time series, appending them to a flattened `flat_contexts` list `[src/timesfm3/torch/evaluator.py:83-85]`.
3. Invokes the base `TimesFM3Forecaster.predict_batch()` on the flattened batch `[src/timesfm3/torch/evaluator.py:86-99]`.
4. Recombines the resulting univariate forecasts and quantiles back into their original container structure (preserving 1D vs 2D shapes per series item) `[src/timesfm3/torch/evaluator.py:100-121]`.

Sources: `[src/timesfm3/torch/evaluator.py:70-122]()`

---

## Covariate Subsampling and Variate Chunking

To handle high-dimensional multivariate datasets where the total number of variates exceeds the transformer model capacity, `TimesFM3Evaluator` enforces a strict variate upper bound defined by `_MAX_VARIATES_PER_FORWARD = 32` `[src/timesfm3/torch/evaluator.py:29-29]`.

### Total Variate Calculation
The total variate count is computed as the sum of target variates, past-future covariates (`pf`), and past-only covariates (`po`) `[src/timesfm3/torch/evaluator.py:136-139]`:
$$\text{total\_variates} = \text{num\_targets\_in} + \text{num\_pf} + \text{num\_po}$$

### Subsampling Strategy
If `total_variates > 32`, covariate subsampling is triggered using a deterministic random number generator (`np.random.default_rng(42)`) `[src/timesfm3/torch/evaluator.py:141-142]`:
1. **Future Covariates Subsampling**: Future covariates are subsampled first down to at most `_MAX_VARIATES_PER_FORWARD - 1` slots `[src/timesfm3/torch/evaluator.py:143-151]`.
2. **Past-Only Covariates Subsampling**: Past-only covariates are subsampled to fit the remaining available slots: `_MAX_VARIATES_PER_FORWARD - 1 - num_pf` `[src/timesfm3/torch/evaluator.py:152-160]`.

### Chunking Targets
Once covariates are capped, the remaining slots are allocated to target variates (`targets_per_chunk = _MAX_VARIATES_PER_FORWARD - num_pf - num_po`) `[src/timesfm3/torch/evaluator.py:161-162]`. Target inputs are then split into $N$ chunks where $N = \lceil \text{num\_targets\_in} / \text{targets\_per\_chunk} \rceil$ `[src/timesfm3/torch/evaluator.py:163-166]`. If a chunk is smaller than `targets_per_chunk`, it is padded by repeating rows to maintain a uniform shape across forward passes `[src/timesfm3/torch/evaluator.py:175-181]`.

```mermaid
graph TD
    InputVariates["Input Variates (Targets + Covariates)"] --> CheckTotal{"total_variates > 32?"}
    CheckTotal -->|Yes| SubsamplePf["Subsample pf covariates to max_pf"]
    SubsamplePf --> SubsamplePo["Subsample po covariates to max_po"]
    SubsamplePo --> ComputeChunkSize["Compute targets_per_chunk = 32 - num_pf - num_po"]
    ComputeChunkSize --> SplitTargets["Split targets into math.ceil(num / targets_per_chunk) chunks"]
    CheckTotal -->|No| ExecuteForward["Execute single forward pass via TimesFM3Forecaster"]
    SplitTargets --> IterateChunks["Iterate over chunks and pad short chunks if needed"]
    IterateChunks --> ExecuteForward
    
    Sources: "[src/timesfm3/torch/evaluator.py:136-181]()"
```

Sources: `[src/timesfm3/torch/evaluator.py:136-181]()`

---

## Result Concatenation

When variate chunking divides a multivariate query into multiple forward passes, `TimesFM3Evaluator` collects the partial `ForecastOutput` objects from each chunk and concatenates their predictions along the variate axis `[src/timesfm3/torch/evaluator.py:168-181]`. The concatenated forecasts and quantiles match the original input variate dimensions before being yielded back to the evaluation harness.

Sources: `[src/timesfm3/torch/evaluator.py:168-181]()`

---

