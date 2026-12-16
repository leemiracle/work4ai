<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · extra page Stochastic Process Models · fetched 2026-12-07 -->

# Stochastic Process Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/model_based/model/bivariate.py](btgym/research/model_based/model/bivariate.py)
- [btgym/research/model_based/model/rec.py](btgym/research/model_based/model/rec.py)
- [btgym/research/model_based/model/stochastic.py](btgym/research/model_based/model/stochastic.py)
- [btgym/research/model_based/model/univariate.py](btgym/research/model_based/model/univariate.py)
- [btgym/research/model_based/model/utils.py](btgym/research/model_based/model/utils.py)
- [btgym/research/strategy_gen_6/utils.py](btgym/research/strategy_gen_6/utils.py)

</details>



## Purpose and Scope

This page documents the stochastic process modeling subsystem located in `btgym/research/model_based/model/`. It covers the mathematical building blocks used for time-series simulation and recursive parameter estimation: the `OUProcess`, `BivariateTSModel`, `BivariatePriceModel`, the `SSA` (Singular Spectrum Analysis) analyzer, and the recursive estimators `Zscore`, `Covariance`, and `OUEstimator`, along with utility functions for batch OU parameter estimation.

This subsystem is consumed by the model-based data feeds and strategies. For how these models are composed into data generators and datasets, see [Model-Based Data Feeds](#7.1.2). For how they integrate into the trading strategy and RL loop, see [Model-Based Strategies and OUpAAC](#7.1.3).

---

## Module Layout

The subsystem is split across four files.

**Class and function dependency diagram:**

```mermaid
graph TD
    subgraph "stochastic.py"
        wf["weiner_process_fn()"]
        oufn["ornshtein_uhlenbeck_process_fn()"]
        oubatch["ornshtein_uhlenbeck_process_batch_fn()"]
        outbatch["ou_process_t_driver_batch_fn()"]
        moubatch["multivariate_ou_process_t_driver_batch_fn()"]
        wavegen["coupled_wave_pair_generator_fn()"]
    end

    subgraph "utils.py"
        mle["ou_mle_estimator()"]
        lsr["ou_lsr_estimator()"]
        ouvar["ou_variance()"]
        ouloglik["ou_log_likelihood()"]
        multit["multivariate_t_rvs()"]
        cov2corr_fn["cov2corr()"]
        logunif["log_uniform()"]
    end

    subgraph "rec.py"
        Zscore["Zscore\nZscoreState"]
        Covariance["Covariance\nCovarianceState"]
        OUEstimator["OUEstimator\nOUEstimatorState"]
        SSA["SSA\nSSAState"]
        EMA["EMA"]
        STEstimator["STEstimator\nSTEstimatorState"]
    end

    subgraph "univariate.py"
        OUProcess["OUProcess\nOUProcessState"]
        TimeSeriesModel["TimeSeriesModel\nTimeSeriesModelState"]
        PriceModel["PriceModel\nPriceModelState"]
    end

    subgraph "bivariate.py"
        BivariateTSModel["BivariateTSModel\nBivariateTSModelState"]
        BivariatePriceModel["BivariatePriceModel"]
        BPM["BPM"]
    end

    Covariance --> Zscore
    OUEstimator --> Covariance
    OUEstimator --> Zscore
    SSA --> Covariance
    OUProcess --> OUEstimator
    OUProcess --> Covariance
    OUProcess --> STEstimator
    OUProcess --> Zscore
    OUProcess --> outbatch
    OUProcess --> moubatch
    TimeSeriesModel --> OUProcess
    TimeSeriesModel --> SSA
    PriceModel --> TimeSeriesModel
    BivariateTSModel --> TimeSeriesModel
    BivariateTSModel --> Zscore
    BivariateTSModel --> Covariance
    BivariatePriceModel --> BivariateTSModel
    BPM --> BivariatePriceModel
    moubatch --> multit
    moubatch --> cov2corr_fn
```

Sources: [btgym/research/model_based/model/stochastic.py:1-10](), [btgym/research/model_based/model/rec.py:1-10](), [btgym/research/model_based/model/univariate.py:1-10](), [btgym/research/model_based/model/bivariate.py:1-10]()

---

## Recursive Estimators (`rec.py`)

These are the low-level statistical primitives. Each class maintains an internal running estimate updated incrementally with exponential decay. All updates accept arbitrary-length batches of new observations, not just single points.

### `Zscore`

Tracks exponentially decayed mean and variance for a `dim`-dimensional series.

- **State:** `ZscoreState(mean, variance)` — both arrays of size `[dim]`
- **Key parameter:** `alpha` — decay factor; `alpha ≈ 1 / effective_window_length`
- When `alpha=None`, it falls back to an equal-weight running average

| Method | Input | Output |
|--------|-------|--------|
| `reset(init_x)` | `[dim, num_init_points]` | mean, variance `[dim]` |
| `update(x)` | `[dim, num_updating_points]` | mean, variance `[dim]` |
| `get_state()` | — | `ZscoreState` |

Sources: [btgym/research/model_based/model/rec.py:312-449]()

---

### `Covariance`

Wraps `Zscore` to additionally maintain a full covariance matrix using exponential decay.

- **State:** `CovarianceState(covariance, mean, variance)`
  - `covariance`: `[dim, dim]` matrix
  - `mean`, `variance`: `[dim]` each

`Covariance` is used internally by `OUEstimator` (for fitting LS regressions on `[x_t, x_{t+1}]` pairs) and by `OUProcess` (as the parameter Kalman filter).

Sources: [btgym/research/model_based/model/rec.py:452-533]()

---

### `OUEstimator`

Fits OU process parameters `(mu, log_theta, log_sigma)` recursively from data using a least-squares approach on successive pairs `(x_t, x_{t+1})`.

The process modeled is: `dX = -Theta * (X - Mu) dt + Sigma * dW`

- **State:** `OUEstimatorState(mu, log_theta, log_sigma)` — all scalars
- Uses `Covariance(2, alpha)` on `[x_t, x_{t+1}]` pairs to derive LS slope `a` and intercept `b`
- Converts LS parameters to OU parameters via:

| Formula | Code |
|---------|------|
| `theta = -log(a) / dt` | `fit_ou_estimate(a, b, err_var)` |
| `sigma = sqrt(err_var * -2*log(a) / (dt * (1 - a^2)))` | `fit_ou_estimate` |

- `disjoint=True` on `update()` discards the previously stored last point rather than using it as `x_prev`

Sources: [btgym/research/model_based/model/rec.py:536-684]()

---

### `SSA` (Singular Spectrum Analysis)

Implements recursive Toeplitz-variant SSA for decomposing a 1D signal into components. The SVD is computed on the exponentially decayed covariance of the lag-embedded trajectory.

- **State:** `SSAState(window, max_length, grouping, alpha, covariance, u, singular_values, mean, variance)`
- `window`: embedding lag dimension
- `grouping`: list of `[start, end]` slice pairs that group singular triplets into named components (e.g., trend, oscillation, noise)
- Returns component decompositions as `[num_groups, trajectory_length]`

| Method | Description |
|--------|-------------|
| `reset(init_trajectory)` | Initialize with `[num_points]` where `num_points > window` |
| `update(trajectory, disjoint)` | Incremental update; maintains embedded trajectory |
| `transform(x_embedded, state, size)` | Compute decomposition; uses stored state if `state=None` |
| `get_trajectory(size)` | Retrieve stored fragment of original series |

Internal flow: `_update_embed()` maintains the lag-embedded matrix `x_embedded` of shape `[window, num_kept_points]`. `_update_svd()` re-decomposes the covariance. `_transform()` applies projection using `U` eigenvectors grouped by `grouping`, then applies diagonal averaging via `_henkel_diag_average()` to recover 1D signal components.

Sources: [btgym/research/model_based/model/rec.py:12-309]()

---

### `STEstimator`

Fits Student-t distribution `(df, loc, scale)` to a sliding window of residuals. Used to characterize the heavy-tailed driver noise of the OU process.

- `window_size = int(0.5 // alpha)` — derived from alpha
- `fit(trajectory=None)` calls `scipy.stats.t.fit()` on the stored window; `df` is clipped to a minimum of 3
- Does not yet implement a true recursive update; updates just shift the stored window

Sources: [btgym/research/model_based/model/rec.py:801-900]()

---

## Univariate Models (`univariate.py`)

### `OUProcess`

Combines `OUEstimator`, a `Covariance`-based parameter filter, and `STEstimator` into a complete univariate model.

**State:** `OUProcessState(observation, filtered, driver_df)`

| Field | Type | Description |
|-------|------|-------------|
| `observation` | `OUEstimatorState` | Raw LS-fit OU parameters |
| `filtered` | `CovarianceState` | Smoothed parameter distribution (mean + covariance over 3 params) |
| `driver_df` | float | Student-t driver degrees of freedom |

**Key static methods** (callable without an instance):

| Method | Purpose |
|--------|---------|
| `get_random_state(mu, theta, sigma, driver_df, variance)` | Sample a random `OUProcessState` from parameter intervals |
| `sample_from_filtered(filter_state, size)` | Draw `OUEstimatorState` samples from smoothed Gaussian |
| `sample_naive_unbiased(state, size)` | Draw from observation mean with filtered covariance |
| `generate_trajectory_fn(batch_size, size, parameters, t_df)` | Generate `[batch_size, size]` univariate OU trajectories |
| `generate_multivariate_trajectory_fn(batch_size, size, parameters, t_df, covariance)` | Generate `[batch_size, size, dim]` correlated multivariate OU |

`generate_trajectory_fn` delegates to `ou_process_t_driver_batch_fn` in `stochastic.py`.

Sources: [btgym/research/model_based/model/univariate.py:14-323]()

---

### `TimeSeriesModel`

Wraps an `OUProcess` (for parameter fitting and generation) and an `SSA` (for trajectory analysis and decomposition) into a unified interface.

**State:** `TimeSeriesModelState(process, analyzer)`

| Field | Type |
|-------|------|
| `process` | `OUProcessState` |
| `analyzer` | `SSAState` |

The `process` and `analyzer` are independent components — `SSA` stores the raw trajectory; `OUProcess` models the underlying stochastic dynamics.

| Method | Description |
|--------|-------------|
| `reset(init_trajectory)` | Initialize both process and analyzer |
| `update(trajectory, disjoint)` | Feed new data to both |
| `transform(trajectory, state, size)` | SSA decomposition of `trajectory` w.r.t. `state` |
| `get_trajectory(size)` | Retrieve stored original series from SSA |
| `generate(batch_size, size, state, driver_df)` | Sample trajectories from the OU model |

Sources: [btgym/research/model_based/model/univariate.py:326-473]()

---

### `PriceModel`

Extends `TimeSeriesModel` for positive-valued (price) data by applying a log-normalization pipeline internally.

**State:** `PriceModelState(process, analyzer, stat)` where `stat` is `ZscoreState` of the log-space statistics.

The data flow is:

```mermaid
flowchart LR
    raw["raw price data"]
    log["log(data)"]
    norm["z-score normalize"]
    ou["OUProcess fit"]
    ssa["SSA analyze"]
    gen["generate()"]
    denorm["denormalize"]
    exp["exp()"]
    output["price trajectories"]

    raw --> log --> norm --> ou
    norm --> ssa
    gen --> denorm --> exp --> output
```

Sources: [btgym/research/model_based/model/univariate.py:476-679]()

---

## Bivariate Models (`bivariate.py`)

### `BivariateTSModel`

Models a pair of correlated time series `[X1, X2]` as two independent stochastic factors: **P** (average / long-term) and **S** (difference / mean-reverting spread).

The decomposition uses a fixed 2×2 matrix:

```
u_decomp = [[0.5,  0.5],
            [0.5, -0.5]]

u_recon  = [[1.,   1.],
            [1.,  -1.]]
```

The `P` component captures common variance (trend); `S` captures the spread and is expected to be more stationary.

**State:** `BivariateTSModelState(p, s, stat, ps_stat)`

| Field | Type | Description |
|-------|------|-------------|
| `p` | `TimeSeriesModelState` | P (average) component model |
| `s` | `TimeSeriesModelState` | S (difference) component model |
| `stat` | `ZscoreState(2)` | Bivariate series means and variances |
| `ps_stat` | `CovarianceState(2)` | Covariance between P and S process residuals |

**Bivariate model structure:**

```mermaid
flowchart TD
    X12["bivariate input [X1, X2]"]
    stat["Zscore(2) stat\ntrack means/variances"]
    decomp["_decompose()\nu_decomp matrix"]
    P["P component\nTimeSeriesModel"]
    S["S component\nTimeSeriesModel"]
    psstat["Covariance(2) ps_stat\ntrack P,S residual covariance"]
    genP["OUProcess.sample_naive_unbiased(p_state)"]
    genS["OUProcess.sample_naive_unbiased(s_state)"]
    genmulti["OUProcess.generate_multivariate_trajectory_fn()"]
    recon["_reconstruct()\nu_recon matrix"]
    output["generated [X1, X2] batch"]

    X12 --> stat
    X12 --> decomp
    decomp --> P
    decomp --> S
    P --> psstat
    S --> psstat
    psstat --> genmulti
    P --> genP
    S --> genS
    genP --> genmulti
    genS --> genmulti
    genmulti --> recon
    recon --> output
```

Sources: [btgym/research/model_based/model/bivariate.py:13-493]()

**Key methods:**

| Method | Description |
|--------|-------------|
| `reset(init_trajectory)` | Initialize from `[2, num_points]` array |
| `update(trajectory, disjoint)` | Incremental update with new `[2, num_points]` |
| `decompose(trajectory)` | Z-score then apply `u_decomp`; returns `(P, S)` 1D arrays |
| `reconstruct(p, s, mean, variance)` | Apply `u_recon` then un-normalize |
| `transform(trajectory, state, size)` | SSA decomposition of both P and S components |
| `get_trajectory(size)` | Return stored P, S, and reconstructed 2D trajectory |
| `generate(batch_size, size, state, reconstruct)` | Sample trajectories from fitted model |
| `get_random_state(p_params, s_params, mean, variance, ps_corrcoef)` | Sample a random model state |

**Two generation modes:**

| Method | Approach |
|--------|----------|
| `generate_trajectory_fn` | Samples P and S independently (`2*batch_size` univariate OU calls), then pairs them |
| `generate_bivariate_trajectory_fn` | Uses `generate_multivariate_trajectory_fn` with the estimated `ps_stat.covariance` to produce correlated P/S innovations |

The instance `generate()` method uses `generate_bivariate_trajectory_fn`.

Sources: [btgym/research/model_based/model/bivariate.py:355-493]()

---

### `BivariatePriceModel`

Subclass of `BivariateTSModel` for positive-valued data. Applies `np.log()` before all internal computations and `np.exp()` on generated output. The `get_random_state` method converts input `mean` and `variance` (in price space) into log-space equivalents using:

```
log_variance = log(variance / mean^2 + 1)
log_mean = log(mean) - 0.5 * log_variance
```

Sources: [btgym/research/model_based/model/bivariate.py:496-678]()

---

### `BPM`

Thin alias for `BivariatePriceModel` that forces `analyzer_window=[2, 2]` and `grouping=None`, effectively disabling the SSA analyzer. Used when state lightness and computation speed matter more than full trajectory analysis.

Sources: [btgym/research/model_based/model/bivariate.py:681-702]()

---

## Low-Level Trajectory Generators (`stochastic.py`)

These are standalone functions, not classes. They generate batched trajectory arrays directly and are the final computation kernels called by `OUProcess`.

| Function | Description | Output shape |
|----------|-------------|-------------|
| `weiner_process_fn(num_points, delta, x0, dt)` | Single Weiner process trajectory | `[num_points]` |
| `ornshtein_uhlenbeck_process_fn(num_points, mu, l, sigma, x0, dt)` | Single OU trajectory, Gaussian driver | `[num_points]` |
| `ornshtein_uhlenbeck_process_batch_fn(num_points, mu, l, sigma, x0, dt)` | Batch OU, Gaussian driver | `[batch_dim, num_points]` |
| `ou_process_t_driver_batch_fn(num_points, mu, l, sigma, df, x0, dt)` | Batch OU, Student-t driver | `[batch_dim, num_points]` |
| `multivariate_ou_process_t_driver_batch_fn(batch_size, num_points, mu, theta, sigma, cov, df, x0, dt)` | Multivariate OU, correlated t-driver | `[batch_size, num_points, dim]` |
| `coupled_wave_pair_generator_fn(...)` | Correlated OHLC pair via coupled-wave model | `[2, 4, num_points]` |

The OU recurrence used in all OU functions is the exact discretization:

```
x[i] = x[i-1] * exp(-l*dt)  +  mu * (1 - exp(-l*dt))  +  sigma * sqrt((1 - exp(-2*l*dt)) / (2*l)) * noise
```

`ornshtein_uhlenbeck_uniform_parameters_fn` and `ornshtein_uhlenbeck_log_uniform_parameters_fn` provide parameter sampling helpers that return dicts ready to unpack into the generator functions. The log-uniform variant samples `l` (mean reversion rate) from a log-uniform distribution using `log_uniform()` from `utils.py`.

`coupled_wave_pair_generator_fn` implements the "coupled wave model" from Sarkissian (2016) for generating High-Low spread values around the OU mid-price, producing realistic OHLC bars.

Sources: [btgym/research/model_based/model/stochastic.py:6-447]()

---

## Utility Functions (`utils.py`)

These are batch estimators and helpers, independent of the recursive estimator classes.

| Function | Description |
|----------|-------------|
| `ou_mle_estimator(data, dt, force_zero_mean)` | Batch MLE fit of OU params from `[num_traj, num_points]`; returns `(mu, lambda, sigma)` vectors |
| `ou_lsr_estimator(data, dt)` | Batch least-squares OU fit, same output format |
| `ou_variance(l, sigma)` | Analytical OU variance: `sigma^2 / (2*lambda)` |
| `ou_log_likelihood(mu, l, sigma, data)` | Log-likelihood `log P(mu, lambda, sigma | X)` |
| `batch_covariance(x)` | Batched covariance from `[batch, vars, obs]` → `[batch, vars, vars]` |
| `multivariate_t_rvs(mean, cov, df, size)` | Draw from multivariate Student-t; used by `multivariate_ou_process_t_driver_batch_fn` |
| `cov2corr(cov)` | Convert covariance to correlation matrix |
| `log_stat2stat(log_mean, log_variance)` | Convert log-space stats to original space: `mean = exp(log_mean + 0.5*log_var)` |
| `log_uniform(lo_hi, size)` | Draw from log-uniform distribution |

Both `ou_mle_estimator` and `ou_lsr_estimator` center each trajectory by subtracting its mean before fitting (making them robust to highly-biased data), then add the bias back to `mu`.

Sources: [btgym/research/model_based/model/utils.py:1-255]()

---

## State Tuple Reference

All classes expose their internal state through named tuples. This design enables stateless generation: any component can be run forward without side effects by passing a state tuple explicitly.

```mermaid
graph LR
    ZscoreState["ZscoreState\n(mean, variance)"]
    CovarianceState["CovarianceState\n(covariance, mean, variance)"]
    OUEstimatorState["OUEstimatorState\n(mu, log_theta, log_sigma)"]
    SSAState["SSAState\n(window, max_length, grouping,\nalpha, covariance, u,\nsingular_values, mean, variance)"]
    STEstimatorState["STEstimatorState\n(df, loc, scale)"]
    OUProcessState["OUProcessState\n(observation, filtered, driver_df)"]
    TimeSeriesModelState["TimeSeriesModelState\n(process, analyzer)"]
    PriceModelState["PriceModelState\n(process, analyzer, stat)"]
    BivariateTSModelState["BivariateTSModelState\n(p, s, stat, ps_stat)"]

    OUEstimatorState -- "observation" --> OUProcessState
    CovarianceState -- "filtered" --> OUProcessState
    OUProcessState -- "process" --> TimeSeriesModelState
    SSAState -- "analyzer" --> TimeSeriesModelState
    TimeSeriesModelState -- "p" --> BivariateTSModelState
    TimeSeriesModelState -- "s" --> BivariateTSModelState
    ZscoreState -- "stat" --> BivariateTSModelState
    CovarianceState -- "ps_stat" --> BivariateTSModelState
    ZscoreState -- "stat" --> PriceModelState
```

Sources: [btgym/research/model_based/model/rec.py:12-15](), [btgym/research/model_based/model/rec.py:312-313](), [btgym/research/model_based/model/rec.py:452-453](), [btgym/research/model_based/model/rec.py:536-537](), [btgym/research/model_based/model/rec.py:801-802](), [btgym/research/model_based/model/univariate.py:11](), [btgym/research/model_based/model/univariate.py:326-327](), [btgym/research/model_based/model/univariate.py:476-477](), [btgym/research/model_based/model/bivariate.py:10]()

---

