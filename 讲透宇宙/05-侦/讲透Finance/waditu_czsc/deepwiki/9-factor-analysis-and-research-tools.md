<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 9 Factor Analysis and Research Tools · fetched 2026-11-12 -->

# Factor Analysis and Research Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/eda.py](czsc/eda.py)
- [czsc/sensors/utils.py](czsc/sensors/utils.py)
- [czsc/traders/__init__.py](czsc/traders/__init__.py)
- [test/test_eda.py](test/test_eda.py)
- [test/test_rs.py](test/test_rs.py)
- [test/test_trader_sig.py](test/test_trader_sig.py)

</details>



This page covers czsc's quantitative factor analysis and exploratory data analysis (EDA) capabilities. The primary module is `czsc/eda.py`, which provides functions for constructing factor-based portfolios, evaluating factor quality, labeling market conditions, and managing portfolio weights.

For feature engineering utilities (normalization, ranking, layering of individual factors), see page [9.1](#9.1). For cross-sectional IC computation and statistical tests, see page [9.4](#9.4). For performance metrics like drawdowns and Sharpe ratios, see page [9.3](#9.3).

---

## Module Layout

The research tooling is spread across two locations, with `czsc/eda.py` being the primary entry point:

**Function groups by responsibility (czsc/eda.py)**

| Group | Functions | Purpose |
|---|---|---|
| Price utilities | `vwap`, `twap` | Aggregate price computation |
| Factor evaluation | `judge_factor_direction`, `monotonicity`, `rolling_layers`, `tsf_type` | Assess factor validity and structure |
| Factor computation | `cal_symbols_factor`, `make_price_features`, `cal_trade_price` | Batch factor calculation across symbols |
| Portfolio construction | `cross_sectional_strategy`, `remove_beta_effects` | Build long/short portfolios |
| Weight management | `weights_simple_ensemble`, `unify_weights`, `limit_leverage` | Combine and control position weights |
| Market labeling | `mark_cta_periods`, `mark_volatility`, `mark_v_reversal` | Label historical regime types |
| Diagnostics | `turnover_rate`, `cal_yearly_days` | Portfolio analysis utilities |

Sources: [czsc/eda.py:1-50]()

---

## Factor Research Workflow

The typical factor research pipeline in czsc follows this sequence:

**Factor Research Data Flow**

```mermaid
flowchart TD
    A["Raw K-line data\n(dfk: dt, symbol, OHLCV)"] --> B["cal_symbols_factor\n(factor_function, factor_params)"]
    B --> C["Factor DataFrame\n(dt, symbol, F#name, n1b, price)"]
    C --> D["judge_factor_direction\n(pearson/kendall/spearman corr)"]
    D --> E["factor_direction: positive / negative"]
    C --> F["rolling_layers\n(window, min_periods, n)"]
    F --> G["Layered DataFrame\n(factor分层: 第01层...第N层)"]
    G --> H["tsf_type\n(layer return ranking)"]
    H --> I["Layer ordering string\n(第01层->第02层->...)"]
    C --> J["remove_beta_effects\n(Ridge/Lasso/Linear)"]
    J --> K["Beta-neutralized factor"]
    K --> L["cross_sectional_strategy\n(long, short, norm, window)"]
    L --> M["Weight DataFrame\n(dt, symbol, weight)"]
    M --> N["weights_simple_ensemble\n(mean/vote/sum_clip)"]
    N --> O["Combined weight column"]
```

Sources: [czsc/eda.py:87-169](), [czsc/eda.py:172-195](), [czsc/eda.py:223-272](), [czsc/eda.py:305-379](), [czsc/eda.py:545-594]()

---

## Factor Computation: `cal_symbols_factor`

`cal_symbols_factor` applies a user-supplied factor function across all symbols in a multi-symbol K-line DataFrame.

**Key contract**: the factor function must return a DataFrame with exactly one column whose name starts with `F#`. That column must have no `NaN`, `inf`, or zero-variance values.

```
cal_symbols_factor(dfk, factor_function, **kwargs)
```

| Parameter | Default | Description |
|---|---|---|
| `factor_function` | required | Callable; must produce a `F#...` column |
| `min_klines` | 300 | Skip symbols with fewer bars |
| `price_type` | `"close"` | `"close"` or `"next_open"` |
| `strict` | `True` | Raise exceptions instead of skipping |
| `timeout` | 300 | Abort after N seconds |
| `sort` | `True` | Sort by `symbol, dt` before processing |

The function auto-computes an `n1b` column (next-bar return relative to `price`) for each symbol [czsc/eda.py:353-353]().

Sources: [czsc/eda.py:305-379]()

---

## Factor Evaluation

### Direction Assessment: `judge_factor_direction`

Determines whether a factor is positively or negatively correlated with a return target.

```
judge_factor_direction(df, factor, target="n1b", by="symbol", method="pearson")
```

- `by="symbol"`: time-series correlation per symbol (requires `dt.nunique() >= 2`)
- `by="dt"`: cross-sectional correlation per date (requires `symbol.nunique() >= 2`)

Returns `"positive"` or `"negative"`.

Sources: [czsc/eda.py:172-195]()

---

### Quantile Layering: `rolling_layers`

Assigns each row of a single-symbol time series to one of `n` quantile buckets using a rolling window.

```
rolling_layers(df, factor, n=5, window=600, min_periods=300, mode="loose")
```

Two modes are available:

| Mode | Method | Note |
|---|---|---|
| `loose` | `rolling().rank(pct=True)` then `pd.cut` | Slightly leaks future information |
| `strict` | `rolling().apply(pd.qcut)` | No lookahead; significantly slower |

Output column name: `{factor}分层` (e.g., `第01层` through `第N层`; `第00层` marks rows without enough history).

Sources: [czsc/eda.py:223-272]()

---

### Time-Series Factor Type: `tsf_type`

Calls `rolling_layers` per symbol, then computes the cumulative sum of `target` within each layer to rank layers by total return.

```
tsf_type(df, factor, n=5, window=600, min_periods=300, target="n1b")
```

Returns a string like `"第05层->第04层->第03层->第02层->第01层"` showing the return ordering of layers.

Sources: [czsc/eda.py:545-594]()

---

## Portfolio Construction

### Cross-Sectional Strategy: `cross_sectional_strategy`

Selects the top `long` and bottom `short` symbols by factor value at each timestamp.

```
cross_sectional_strategy(df, factor, weight="weight", long=0.3, short=0.3, **kwargs)
```

| Parameter | Description |
|---|---|
| `long` | Float in [0, n_symbols]; values < 1 treated as proportion, ≥ 1 as count |
| `short` | Same as `long` |
| `factor_direction` | `"positive"` (default) or `"negative"` — negates factor before ranking if negative |
| `norm` | If `True`, normalizes long weights to sum to 0.5, short to -0.5 |
| `window` | Rolling window to smooth weights over time |

Overlapping long/short symbols are silently removed [czsc/eda.py:140-150]().

Sources: [czsc/eda.py:87-169]()

---

### Beta Removal: `remove_beta_effects`

Fits a linear model (Ridge by default) of the factor on a set of beta columns, then replaces the factor with the residual.

```
remove_beta_effects(df, factor=..., betas=[...], linear_model="ridge", linear_model_params={})
```

Operates cross-sectionally: a model is fit separately at each `dt` group. Requires `sklearn`.

Sources: [czsc/eda.py:35-84]()

---

## Weight Management Utilities

**Weight Management Relationships**

```mermaid
flowchart LR
    A["Per-strategy weight columns\n[w1, w2, w3, ...]"] -->|"weights_simple_ensemble\n(mean / vote / sum_clip)"| B["Combined weight column\n'weight'"]
    B -->|"limit_leverage\n(window, min_periods, leverage)"| C["Leverage-capped weight"]
    C -->|"unify_weights\n(mean / sum_clip)"| D["Unified cross-symbol weight"]
    D -->|"sma_long_bear / dif_long_bear"| E["Regime-filtered weight"]
```

Sources: [czsc/eda.py:382-496](), [czsc/eda.py:597-647](), [czsc/eda.py:499-542]()

### `weights_simple_ensemble`

| `method` | Behavior |
|---|---|
| `mean` | Arithmetic mean of weight columns |
| `vote` | `sign(sum(weights))` — majority direction |
| `sum_clip` | Sum then clip to `[clip_min, clip_max]` |

The `only_long` flag zeroes out any negative combined weight [czsc/eda.py:382-425]().

### `limit_leverage`

Applies a rolling-window adjustment ratio to keep effective leverage below a ceiling. Operates per symbol. Two `method` options: `abs_mean` (rolling mean of abs weight) and `abs_max` (rolling max).

### `unify_weights`

Collapses all symbols' weights at each `dt` into a single scalar (via `mean` or `sum_clip`) and broadcasts it back to all symbols. Used for macro timing overlays on multi-symbol strategies.

### `sma_long_bear` / `dif_long_bear`

Filter weights by bull/bear regime:
- `sma_long_bear`: uses `close > SMA(window)` as the bull condition
- `dif_long_bear`: uses MACD DIF > 0 as the bull condition

In a bull regime, only long weights survive; in a bear regime, only short weights survive.

Sources: [czsc/eda.py:499-542]()

---

## Market Condition Labeling

These functions label historical periods for regime-conditional analysis. **They all use future information and must not be used in live trading.**

**Labeling Functions Overview**

```mermaid
flowchart TD
    subgraph "mark_cta_periods"
        MA["CZSC / format_standard_kline\n(30分钟 bars)"] --> MB["bi_list extraction\n(power_price, rsq, power_volume)"]
        MB --> MC["Rolling rank per bi metric\n(window=100, min_periods=10)"]
        MC --> MD["score = sum of 3 ranks"]
        MD --> ME["best_periods (rank <= q1)\nworst_periods (rank > 1-q2)"]
        ME --> MF["Label columns:\nis_best_period, is_best_up_period,\nis_best_down_period, is_worst_period,\nis_worst_up_period, is_worst_down_period,\nis_normal_period"]
    end
    subgraph "mark_volatility"
        VA["pct_change().rolling(window).std()"] --> VB["Rolling rank\n(kind=ts: per symbol)\n(kind=cs: per dt)"]
        VB --> VC["is_max_volatility\nis_min_volatility\nis_mid_volatility"]
    end
    subgraph "mark_v_reversal"
        RA["bi_list"] --> RB["Consecutive bi pairs\n(direction check, power_score,\nretracement_ratio, speed_ratio)"]
        RB --> RC["is_v_reversal_up\nis_v_reversal_down\nis_v_reversal"]
    end
```

Sources: [czsc/eda.py:717-843](), [czsc/eda.py:1011-1111](), [czsc/eda.py:845-1009]()

### `mark_cta_periods`

Identifies the easiest and hardest periods for CTA strategies by scoring each Chan theory `bi` on three dimensions: price power (`power_price`), R-squared (`rsq`), and volume power (`power_volume`). The top `q1` fraction of bi by combined score become `is_best_period`; the bottom `q2` fraction become `is_worst_period`.

Parameters: `q1=0.15`, `q2=0.4` by default. Internally uses `CZSC` on 30-minute bars.

### `mark_volatility`

Two modes:
- `kind="ts"`: rolling std of returns per symbol, then rolling rank per symbol
- `kind="cs"`: rolling std per symbol, then cross-sectional rank at each date

### `mark_v_reversal`

Identifies consecutive bi pairs where the second bi retraces at least `min_retracement` of the first and moves at least `min_speed_ratio` faster. Uses `rs_czsc` by default (`rs=True`), falls back to `czsc.core.CZSC` if `rs=False`.

---

## Trade Price Computation: `cal_trade_price`

`cal_trade_price` enriches a 1-minute K-line DataFrame with multiple execution price approximations for transaction cost analysis:

| Column | Description |
|---|---|
| `TP_CLOSE` | Current bar close |
| `TP_NEXT_OPEN` | Next bar open |
| `TP_NEXT_CLOSE` | Next bar close |
| `TP_TWAPn` | TWAP over next `n` bars |
| `TP_VWAPn` | VWAP over next `n` bars |

Default windows: `(5, 10, 15, 20, 30, 60)`. NaN values are filled with current close.

Sources: [czsc/eda.py:650-714]()

---

## Portfolio Diagnostics

### `turnover_rate`

Computes one-way turnover from a `(dt, symbol, weight)` DataFrame:

1. Pivots to a `dt × symbol` weight matrix
2. Takes `diff().abs().sum(axis=1)` per date
3. Corrects the first date's entry to use the absolute initial weight

Returns a dict with keys: `单边换手率`, `日均换手率`, `最大单日换手率`, `最小单日换手率`, `日换手详情`.

Sources: [czsc/eda.py:1153-1205]()

### `cal_yearly_days`

Estimates the number of trading days in a year from a list of timestamps. Falls back to 252 if the span is under one year.

Sources: [czsc/eda.py:275-302]()

### `make_price_features`

Generates past (`B{n}收益`) and future (`F{n}收益`) return and volatility features for each window size in `windows=(1,2,3,5,8,13,21,34)`. Useful for event-study and short-term return decomposition.

Sources: [czsc/eda.py:1114-1150]()

---

## Data Conventions

All functions in `czsc/eda.py` expect DataFrames with a consistent schema:

| Column | Type | Description |
|---|---|---|
| `dt` | `datetime` | Bar timestamp |
| `symbol` | `str` | Asset identifier |
| `weight` | `float64` | Strategy weight (positive = long, negative = short) |
| `price` | `float` | Execution price |
| `n1b` | `float` | Next-bar return (auto-computed by `cal_symbols_factor`) |

Factor columns produced by user functions must be named with the prefix `F#` (e.g., `F#RSI#14`).

---

## Subpage Navigation

| Page | Topic |
|---|---|
| [9.1 Feature Engineering Pipeline](#9.1) | `czsc/utils/features.py`, `czsc/utils/cross.py`: normalization, ranking, layering |
| [9.2 Cross-Sectional Analysis and EDA](#9.2) | Detailed coverage of `czsc/eda.py` cross-sectional strategy functions |
| [9.3 Performance Analytics](#9.3) | `daily_performance`, `top_drawdowns`, `mark_cta_periods` usage patterns |
| [9.4 Statistical Tools](#9.4) | IC analysis, PSI, normality testing, `czsc.stats` module |

---

