<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/era · extra page GIFT-Eval Config List and Model Versioning · fetched 2026-11-24 -->

# GIFT-Eval Config List and Model Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)
- [docs/172476116_diffs/172476116_1002_diff.html](docs/172476116_diffs/172476116_1002_diff.html)
- [docs/172476116_diffs/172476116_1003_diff.html](docs/172476116_diffs/172476116_1003_diff.html)
- [docs/172476116_diffs/172476116_1004_diff.html](docs/172476116_diffs/172476116_1004_diff.html)
- [docs/172476116_diffs/172476116_1005_diff.html](docs/172476116_diffs/172476116_1005_diff.html)
- [docs/172476116_diffs/172476116_1006_diff.html](docs/172476116_diffs/172476116_1006_diff.html)
- [docs/172476116_diffs/172476116_1007_diff.html](docs/172476116_diffs/172476116_1007_diff.html)
- [docs/172476116_diffs/172476116_1008_diff.html](docs/172476116_diffs/172476116_1008_diff.html)
- [docs/172476116_diffs/172476116_1009_diff.html](docs/172476116_diffs/172476116_1009_diff.html)

</details>



This page documents the `config_list` structure used in the GIFT-Eval time-series forecasting experiment. It details the evolution of forecasting strategies through `MODEL_VERSION` increments (v10 to v14) and the enforcement of the `MAX_CONFIGS` constraint during the Empirical Research Assistant (ERA) search process.

## The Config List Architecture

The `config_list` is a collection of dictionaries, where each entry defines a unique forecasting strategy for the `HybridDecompositionModel`. The ERA search process iteratively refines these configurations to maximize performance across diverse datasets while adhering to a strict complexity limit.

### Key Constraints and Parameters
*   **MAX_CONFIGS**: The system is limited to a maximum of 8 configurations to ensure the model generalizes effectively without overfitting to specific series [docs/172476116_diffs/172476116_1000_diff.html:143-146]().
*   **Diversity Requirement**: Each configuration is designed to be distinct, balancing robustness (e.g., naive methods) with complexity (e.g., additive decomposition with residual correction) [docs/172476116_diffs/172476116_1000_diff.html:143-146]().
*   **Components**: Configurations are composed of `base_level`, `trend`, `seasonal_primary`, `seasonal_secondary`, and `residual_correction` [docs/172476116_diffs/172476116_1000_diff.html:156-163]().

### Configuration Structure Diagram
This diagram maps the natural language forecasting strategies to the specific code entities within the `config_list`.

**Forecasting Strategy to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Strategy"
        S1["Robust Naive Baseline"]
        S2["Stable Multiplicative Growth"]
        S3["Reactive Additive Trend"]
    end

    subgraph "Code Entity Space (config_list)"
        C0["last_value_naive_0"]
        C1["multiplicative_const_trend_primary_seasonal_log_1"]
        C2["additive_reactive_trend_seasonal_rc_2"]
    end

    subgraph "Component Definitions"
        BL["base_level_method: 'last_value'"]
        TR["trend_method: 'constant_median_robust'"]
        RC["residual_correction_method: 'median'"]
    end

    S1 --> C0
    S2 --> C1
    S3 --> C2

    C0 --> BL
    C1 --> TR
    C2 --> RC
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:148-163](), [docs/172476116_diffs/172476116_1004_diff.html:153-159]()

## Model Versioning Evolution

The `MODEL_VERSION` variable tracks the lineage of the `HybridDecompositionModel` as ERA explores the solution space. Significant shifts in strategy occurred between v11 and v14.

### Version History Table

| Version | Focus | Key Changes |
| :--- | :--- | :--- |
| **v11** | Robustness Fixes | Replaced problematic multiplicative models with `constant_median_robust` trends to prevent extreme extrapolation [docs/172476116_diffs/172476116_1002_diff.html:154-156](). |
| **v12** | Validation | Refined `fit_and_predict_fn` and anchored seasonal components using `median_all_history` [docs/172476116_diffs/172476116_1000_diff.html:140-153](). |
| **v13** | Stability | Introduced `v2` of multiplicative log-models with improved stability on log-transformed data [docs/172476116_diffs/172476116_1004_diff.html:153-155](). |
| **v14** | Reactivity Tuning | Adjusted `seasonal_avg_window_multiplier` and reduced `k_window_size` for higher reactivity in dynamic series [docs/172476116_diffs/172476116_1007_diff.html:151-163](). |

Sources: [docs/172476116_diffs/172476116_1000_diff.html:140-153](), [docs/172476116_diffs/172476116_1002_diff.html:154-156](), [docs/172476116_diffs/172476116_1004_diff.html:153-155](), [docs/172476116_diffs/172476116_1007_diff.html:151-163]()

## Evolution of a Configuration (Config 1 Case Study)

Config 1 underwent significant transformation to handle exponential growth and decay patterns more reliably.

**Evolution of Config 1 Strategy**
```mermaid
sequenceDiagram
    participant v11 as Model v11
    participant v13 as Model v13
    participant v14 as Model v14

    v11->>v13: Replace 'linear_polyfit' with 'constant_median_robust'
    Note over v13: Goal: Improve stability on log-transformed data
    v13->>v14: Tune 'seasonal_avg_window_multiplier' from 5.0 to 4.0
    Note over v14: Goal: Increase seasonal reactivity
```
Sources: [docs/172476116_diffs/172476116_1002_diff.html:154-156](), [docs/172476116_diffs/172476116_1004_diff.html:153-155](), [docs/172476116_diffs/172476116_1007_diff.html:153-157]()

## Implementation of Named Configurations

Below are representative examples of the 8 configurations typically found in the final iterations of the search:

1.  **last_value_naive_0**: Ultra-robust fallback for short or erratic series [docs/172476116_diffs/172476116_1000_diff.html:148-149]().
2.  **multiplicative_constant_trend_primary_seasonal_log_1**: Designed for exponential growth with strong seasonality [docs/172476116_diffs/172476116_1004_diff.html:153-159]().
3.  **additive_reactive_trend_seasonal_rc_2**: Uses a 30-day median window and linear polyfit for dynamic series [docs/172476116_diffs/172476116_1000_diff.html:156-163]().
4.  **additive_long_term_linear_trend_primary_5**: Focuses on stable long-term trends using large window multipliers [docs/172476116_diffs/172476116_1001_diff.html:138-145]().
5.  **comprehensive_additive_seasonal_rc_7**: The most complex config, incorporating primary/secondary seasonality and damped residual correction [docs/172476116_diffs/172476116_1000_diff.html:138-145]().

Sources: [docs/172476116_diffs/172476116_1000_diff.html:148-163](), [docs/172476116_diffs/172476116_1004_diff.html:153-159](), [docs/172476116_diffs/172476116_1001_diff.html:138-145]()

---

