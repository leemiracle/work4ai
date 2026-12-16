<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Multivariate and Covariate Inputs · fetched 2026-11-24 -->

# Multivariate and Covariate Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [src/timesfm3/torch/timesfm3_forecaster.py](src/timesfm3/torch/timesfm3_forecaster.py)

</details>



## Purpose and Scope
This section details the input contract for TimesFM 3.0 as implemented in `src/timesfm3/torch/timesfm3_forecaster.py`. TimesFM 3.0 natively supports both univariate (1D) and multivariate (`num_variates, context`) time series, alongside auxiliary dynamic covariates partitioned into past-only (`past_only_covariates`) and past-and-future (`past_future_covariates`) streams. We examine how these inputs are represented, aligned, truncated, padded, and mapped to structured quantile outputs via `ForecastOutput`.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:37-118]()`

---

## 1. Input Contract: 1D vs Multivariate `(num_variates, context)` Arrays
TimesFM 3.0 accepts time-series inputs dynamically depending on their dimensionality:
- **Univariate Inputs**: Represented as a 1D `np.ndarray` of shape `(context_length,)`. Internally, the forecaster promotes these to 2D using `np.atleast_2d` within the `_Query` representation class `[src/timesfm3/torch/timesfm3_forecaster.py:190-201]()`.
- **Multivariate Inputs**: Represented as a 2D `np.ndarray` of shape `(num_variates, context_length)`, where `num_variates` denotes the number of distinct channels or variates being forecasted jointly, and `context_length` is the historical lookback window.

```mermaid
graph TD
    subcode["User Input Space"]
    Input1["1D Univariate Array (context_length,)"]
    Input2["2D Multivariate Array (num_variates, context_length)"]

    subcode2["Code Entity Space: src/timesfm3/torch/timesfm3_forecaster.py"]
    QueryClass["_Query Dataclass"]
    AtLeast2D["np.atleast_2d()"]
    Evaluator["TimesFM3Evaluator.predict_batch()"]

    Input1 --> AtLeast2D
    Input2 --> AtLeast2D
    AtLeast2D --> QueryClass
    QueryClass --> Evaluator

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Input dimension mapping from user space to the `_Query` internal representation.*

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:190-202]`, `[src/timesfm3/torch/timesfm3_forecaster.py:211-224]()`

---

## 2. Covariate Categories: `past_only_covariates` vs `past_future_covariates`
TimesFM 3.0 categorizes auxiliary covariates into two distinct types to handle scenarios where future exogenous variables are either unknown or known in advance:

1. **`past_only_covariates`**: Exogenous variables that are only observed during the historical context window. Their shape aligns with the context, typically `(num_variates, context_length)` or broadcastable. These are modeled as historical context features.
2. **`past_future_covariates`**: Exogenous variables that are known or forecasted across both the historical context and the future prediction horizon. Their shape extends across the entire timeline, spanning `(num_variates, context_length + horizon)`.

These arrays are encapsulated alongside target sequences inside the `_Query` dataclass structure before tensor conversion and forwarding to the transformer stack `[src/timesfm3/torch/timesfm3_forecaster.py:190-197]()`.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:190-197]()`

---

## 3. Alignment, Padding, and Truncation of Covariate Windows
When queries enter the forecaster, their dimensions must conform to the model's expected context constraints and patch configurations. The method `_Query.format()` handles alignment, left-padding, or right-truncation:

```mermaid
graph TD
    subcode["Covariate Alignment Pipeline"]
    RawQuery["_Query(targets, past_only_covariates, past_future_covariates)"]
    CheckLen{"context_length > context_len?"}
    Truncate["Truncate to context_len (Keep Rightmost)"]
    Pad["Left-Pad with Zeros/NaNs to context_len"]
    FormatOut["Formatted NumPy Tensors"]

    RawQuery --> CheckLen
    CheckLen -- "Yes" --> Truncate
    CheckLen -- "No" --> Pad
    Truncate --> FormatOut
    Pad --> FormatOut

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Covariate and target window adjustment workflow during `_Query.format()`.*

- If `self.context_length > context_len`, the sequence is truncated to retain the most recent history (`[src/timesfm3/torch/timesfm3_forecaster.py:225-]()`).
- If shorter than `context_len`, padding routines ensure uniform tensor shapes across batch dimensions.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:190-225]()`

---

## 4. Quantile Outputs and Structured Results
Model inference yields structured outputs encapsulated in the `ForecastOutput` dataclass `[src/timesfm3/torch/timesfm3_forecaster.py:107-118]()`. 

```python
@dataclasses.dataclass(frozen=True)
class ForecastOutput:
  ts_id: str | None = None
  forecast: np.ndarray | None = None
  quantiles: np.ndarray | None = None
```

- **`forecast`**: Point predictions corresponding to the median quantile index configured in `ModelConfig` (default index `4`, mapping to the 0.5 quantile), shaped as `(horizon,)` for univariate or `(num_variates, horizon)` for multivariate series.
- **`quantiles`**: Full probabilistic outputs containing predictions across all requested quantile levels (e.g., `[0.1, 0.2, ..., 0.9]`), shaped as `(horizon, num_quantiles)` or `(num_variates, horizon, num_quantiles)`.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:107-118]()`

---

