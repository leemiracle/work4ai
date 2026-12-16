<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · extra page Model-Based Data Feeds · fetched 2026-12-07 -->

# Model-Based Data Feeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/model_based/datafeed/bivariate.py](btgym/research/model_based/datafeed/bivariate.py)
- [btgym/research/model_based/datafeed/ou.py](btgym/research/model_based/datafeed/ou.py)
- [btgym/research/model_based/model/__init__.py](btgym/research/model_based/model/__init__.py)
- [btgym/research/strategy_gen_6/__init__.py](btgym/research/strategy_gen_6/__init__.py)

</details>



This page documents the synthetic data feed classes in `btgym/research/model_based/datafeed/`. These classes provide training data by generating price trajectories from stochastic models, while keeping real historical data as the test/validation path. The underlying mathematical models (OU process, BivariateTSModel, etc.) are documented in [Stochastic Process Models](#7.1.1). The strategies that consume these feeds are documented in [Model-Based Strategies and OUpAAC](#7.1.3). For the general data feed hierarchy (`BTgymBaseData`, `BTgymDataDomain`, etc.), see [Data Hierarchy: Dataset, Domain, Trial, Episode](#3.1).

---

## Design Pattern

All feeds in this module follow the same structural contract:

- **Train path** (`sample_type=0`): synthetic data generated on the fly from a parameterized stochastic model.
- **Test path** (`sample_type=1`): real historical OHLC data read from CSV files or `pandas.DataFrame` objects.

This allows a policy to train against unlimited, varied synthetic trajectories and then be evaluated against real market data.

---

## Class Hierarchy

**Class relationship diagram:**

```mermaid
classDiagram
    class BaseCombinedDataSet {
        +train_class_ref
        +test_class_ref
        +sample(sample_type)
    }
    class BasePairCombinedDataSet {
        +assets_filenames
    }
    class BasePairDataGenerator {
        +generator_fn
        +generator_parameters_fn
        +generator_parameters_config
        +generate_data(generator_params, sample_type)
        +sample(sample_type, broadcast_message)
    }

    BaseCombinedDataSet <|-- UniformOUGenerator
    BaseCombinedDataSet <|-- LogUniformOUGenerator
    BaseCombinedDataSet <|-- OUGenerator
    BaseCombinedDataSet <|-- PairWaveModelDataSet
    BaseCombinedDataSet <|-- BivariateDataSet
    BasePairCombinedDataSet <|-- PairOUDataSet
    BasePairDataGenerator <|-- PairWaveModelGenerator
    BasePairDataGenerator <|-- BivariateGenerator
    BivariateGenerator <|-- BivariateStateSetGenerator
    BivariateDataSet <|-- BivariateStateDataSet
```

Sources: [btgym/research/model_based/datafeed/bivariate.py:1-12](), [btgym/research/model_based/datafeed/ou.py:1-31]()

---

## Base Layer

The base classes are defined in `btgym/research/model_based/datafeed/base.py` and imported by both `ou.py` and `bivariate.py`.

| Base Class | Role |
|---|---|
| `BaseCombinedDataSet` | Top-level dataset coordinator; holds references to train and test class; routes `sample()` calls accordingly |
| `BasePairCombinedDataSet` | Variant of `BaseCombinedDataSet` for two-asset (pair) datasets backed by real files |
| `BasePairDataGenerator` | Generator that can produce two synchronized synthetic price series; subclassed to wire in a concrete stochastic model |
| `base_random_uniform_parameters_fn` | Utility: samples generator parameters uniformly from given intervals |
| `base_spread_generator_fn` | Utility: generates a bid-ask spread value for OHLC construction |

Sources: [btgym/research/model_based/datafeed/ou.py:23-28](), [btgym/research/model_based/datafeed/bivariate.py:9-10]()

---

## OU-Based Data Feeds

Located in [btgym/research/model_based/datafeed/ou.py]().

### Single-Asset OU Generators

These three classes all provide synthetic OU trajectory as train data and real historical data as test data. They differ only in how OU parameters are sampled.

| Class | Parameter Sampling Strategy | Parameter Function Used |
|---|---|---|
| `UniformOUGenerator` | Uniformly random from intervals | `ornshtein_uhlenbeck_uniform_parameters_fn` |
| `LogUniformOUGenerator` | Lambda log-uniform; Mu, Sigma uniform | `ornshtein_uhlenbeck_log_uniform_parameters_fn` |
| `OUGenerator` | Caller-provided no-args callable | supplied as `generator_parameters_fn` |

All three use `ornshtein_uhlenbeck_process_fn` as the trajectory generator and extend `BaseCombinedDataSet`.

**Constructor parameters (shared across all three):**

| Parameter | Type | Description |
|---|---|---|
| `ou_mu` | `float` or `[float, float]` | OU mean or interval |
| `ou_lambda` | `float` or `[float, float]` | Mean-reverting rate or interval |
| `ou_sigma` | `float` or `[float, float]` | Volatility or interval |
| `ou_x0` | `float` or `[float, float]` | Trajectory start value or interval |
| `filename` | `str` | Test data CSV file |
| `episode_duration_train` | `dict` | `{days, hours, minutes}` |
| `episode_duration_test` | `dict` | `{days, hours, minutes}` |

Sources: [btgym/research/model_based/datafeed/ou.py:33-142]()

---

### PairOUDataSet

[btgym/research/model_based/datafeed/ou.py:145-212]()

Extends `BasePairCombinedDataSet`. Generates two synthetic price lines composed from a single Wiener process (shared drift) and one OU process (mean-reverting spread):

```
line1 = Wiener_trajectory + 0.5 * OU_trajectory
line2 = Wiener_trajectory - 0.5 * OU_trajectory
```

This models two correlated assets sharing a common trend but exhibiting a mean-reverting spread — the canonical pairs trading setup.

**Constructor parameters (beyond base):**

| Parameter | Description |
|---|---|
| `assets_filenames` | `dict` of two `{asset_name: file_path}` for test data |
| `ou_lambda`, `ou_sigma`, `ou_mu` | OU spread process parameters (value or interval) |
| `weiner_delta` | Wiener process speed parameter (value or interval) |
| `x0` | Wiener trajectory start value |
| `spread_alpha`, `spread_beta` | Beta distribution shape for bid-ask spread |
| `spread_max`, `spread_min` | Bid-ask spread value range |

Sources: [btgym/research/model_based/datafeed/ou.py:145-212]()

---

### PairWaveModelGenerator and PairWaveModelDataSet

[btgym/research/model_based/datafeed/ou.py:215-440]()

`PairWaveModelGenerator` extends `BasePairDataGenerator` and uses `coupled_wave_pair_generator_fn` (from `btgym.research.model_based.model.stochastic`) to produce two asset trajectories with OHLC structure:

- Generated data is shaped `[2, 4, num_points]` — two assets, four OHLC values each.
- The `columns_map` dict maps OHLC column names (`open`, `high`, `low`, `close`, etc.) to statistical roles (`mean`, `maximum`, `minimum`, `last`).

`PairWaveModelDataSet` is the top-level dataset that wires `PairWaveModelGenerator` as the train class and `BTgymMultiData` as the test class.

**PairWaveModelDataSet constructor parameters:**

| Parameter | Description |
|---|---|
| `assets_filenames` | `dict` of two `{asset_name: file_path}` |
| `drift_sigma` | Stochastic drift sigma |
| `ou_sigma`, `ou_lambda`, `ou_mu` | Base OU process parameters |
| `spread_sigma_1`, `spread_sigma_2` | Hi-Lo spread generation sigmas |
| `spread_mean_1`, `spread_mean_2` | Hi-Lo spread generation means |
| `bias` | Process starting point |
| `train_episode_duration`, `test_episode_duration` | `{days, hours, minutes}` dicts |

Sources: [btgym/research/model_based/datafeed/ou.py:215-440]()

---

## Bivariate Model-Based Feeds

Located in [btgym/research/model_based/datafeed/bivariate.py](). These classes use the `BivariatePriceModel` (see [Stochastic Process Models](#7.1.1)) which models correlated two-asset price dynamics through a structured latent state.

### Generator Functions

Three module-level functions provide the stateless generation and parameter-sampling logic:

**`bivariate_generator_fn`** [btgym/research/model_based/datafeed/bivariate.py:13-26]()

Wraps `BivariatePriceModel.generate_bivariate_trajectory_fn`. Returns an array of shape `[1, 2, num_points]`.

```
bivariate_generator_fn(num_points, state, keep_decimals=6) -> np.ndarray[1, 2, num_points]
```

**`bivariate_random_state_fn`** [btgym/research/model_based/datafeed/bivariate.py:29-47]()

Calls `BivariatePriceModel.get_random_state()` and returns a dict containing the state plus summary scalar fields (`ou_mu`, `ou_lambda`, `ou_sigma`, `x0`) for TensorFlow summary logging.

**`bivariate_state_set_iterator_fn`** [btgym/research/model_based/datafeed/bivariate.py:50-69]()

Instead of sampling a fresh random state, picks one uniformly at random from a pre-built set (`states_set`). Returns the same dict shape as `bivariate_random_state_fn`.

| Function | State Source | Use Case |
|---|---|---|
| `bivariate_random_state_fn` | `BivariatePriceModel.get_random_state()` | Unlimited diversity during training |
| `bivariate_state_set_iterator_fn` | Caller-supplied fixed set | Reproducible or curated state distributions |

Sources: [btgym/research/model_based/datafeed/bivariate.py:13-69]()

---

### BivariateGenerator

[btgym/research/model_based/datafeed/bivariate.py:72-216]()

Extends `BasePairDataGenerator`. Uses `bivariate_generator_fn` and `bivariate_random_state_fn` by default.

**OHLC mapping:** Generated trajectories are flat (O=H=L=C) since the model currently does not separately generate intra-bar spread:

```
columns_map = {
    'open':   'mean',
    'high':   'maximum',
    'low':    'minimum',
    'close':  'last',
    'bid':    'minimum',
    'ask':    'maximum',
    'volume': 'nothing',
}
```

All price roles map to the same generated value; volume is set to zero.

**`generate_data(generator_params, sample_type)`** [btgym/research/model_based/datafeed/bivariate.py:108-146]()

Calls `generator_fn` to obtain a `[1, 2, num_points]` array, splits into two asset DataFrames. The index is taken from `train_index` or `test_index` of the underlying data object depending on `sample_type`.

**`sample(sample_type, broadcast_message)`** [btgym/research/model_based/datafeed/bivariate.py:148-216]()

1. Calls `generator_parameters_fn(**generator_parameters_config)` to get a model state.
2. Calls `generate_data(params, sample_type)` to produce two DataFrames.
3. Returns a new `BivariateGenerator` instance with `.data[asset_name].data` set to the generated DataFrames.

Sources: [btgym/research/model_based/datafeed/bivariate.py:72-216]()

---

### BivariateDataSet

[btgym/research/model_based/datafeed/bivariate.py:219-291]()

Top-level combined dataset. Extends `BaseCombinedDataSet`, wiring together:

- **Train class**: `BivariateGenerator` (synthetic data)
- **Test class**: `BTgymMultiData` backed by `BTgymDataset2` (real CSV data)

**Constructor parameters:**

| Parameter | Type | Description |
|---|---|---|
| `model_params` | `dict` | Kwargs for `BivariatePriceModel.get_random_state()` |
| `assets_filenames` | `dict` | `{asset_name: file_path}` for two assets (test data) |
| `assets_dataframes` | `dict` | `{asset_name: pd.DataFrame}` alternative to files |
| `train_episode_duration` | `dict` | `{days, hours, minutes}` |
| `test_episode_duration` | `dict` | `{days, hours, minutes}` |

Exactly two assets are required. `assets_dataframes` takes precedence over `assets_filenames` when both are provided.

Sources: [btgym/research/model_based/datafeed/bivariate.py:219-291]()

---

### BivariateStateSetGenerator and BivariateStateDataSet

[btgym/research/model_based/datafeed/bivariate.py:294-330]()

`BivariateStateSetGenerator` is a thin subclass of `BivariateGenerator` that overrides `generator_parameters_fn` with `bivariate_state_set_iterator_fn`. The caller must supply the set of states via `generator_parameters_config`.

`BivariateStateDataSet` is a thin subclass of `BivariateDataSet` that overrides `_train_class_ref` with `BivariateStateSetGenerator`.

| Class | `generator_parameters_fn` | State source |
|---|---|---|
| `BivariateGenerator` | `bivariate_random_state_fn` | Random from `BivariatePriceModel` |
| `BivariateStateSetGenerator` | `bivariate_state_set_iterator_fn` | Random pick from a fixed set |

Sources: [btgym/research/model_based/datafeed/bivariate.py:294-330]()

---

## Data Flow

**Train vs. test sampling path:**

```mermaid
flowchart TD
    caller["caller.sample(sample_type)"]
    caller -->|"sample_type=0 (train)"| trainpath["BaseCombinedDataSet\ntrain_class_ref"]
    caller -->|"sample_type=1 (test)"| testpath["BaseCombinedDataSet\ntest_class_ref"]

    trainpath --> paramfn["generator_parameters_fn\n(bivariate_random_state_fn\nor bivariate_state_set_iterator_fn)"]
    paramfn --> genfn["generator_fn\n(bivariate_generator_fn\nor ornshtein_uhlenbeck_process_fn\nor coupled_wave_pair_generator_fn)"]
    genfn --> synth["synthetic DataFrames\n(two assets, OHLC)"]
    synth --> outsample["BivariateGenerator\n/ PairWaveModelGenerator sample"]

    testpath --> realdata["BTgymMultiData\n/ BTgymDataset2"]
    realdata --> historical["historical OHLC DataFrames\nfrom CSV or pd.DataFrame"]
    historical --> outtest["BTgymMultiData sample"]
```

Sources: [btgym/research/model_based/datafeed/bivariate.py:148-216](), [btgym/research/model_based/datafeed/ou.py:287-353]()

---

**Bivariate model state resolution:**

```mermaid
flowchart LR
    config["generator_parameters_config\n(model_params dict)"]
    config -->|"fresh sample"| randomfn["BivariatePriceModel\n.get_random_state()"]
    config -->|"from set"| setfn["bivariate_state_set_iterator_fn\nrandom.choice(states_set)"]
    randomfn --> statedict["dict: state, ou_mu,\nou_lambda, ou_sigma, x0"]
    setfn --> statedict

    statedict --> genfn["bivariate_generator_fn"]
    genfn --> model["BivariatePriceModel\n.generate_bivariate_trajectory_fn"]
    model --> array["np.ndarray shape\n[1, 2, num_points]"]
    array --> df["pd.DataFrame pair\n(asset1, asset2)"]
```

Sources: [btgym/research/model_based/datafeed/bivariate.py:13-69](), [btgym/research/model_based/datafeed/bivariate.py:108-146]()

---

## Complete Class Reference

| Class | File | Extends | Train model | Test source |
|---|---|---|---|---|
| `UniformOUGenerator` | `ou.py` | `BaseCombinedDataSet` | OU, uniform params | Real CSV |
| `LogUniformOUGenerator` | `ou.py` | `BaseCombinedDataSet` | OU, log-uniform lambda | Real CSV |
| `OUGenerator` | `ou.py` | `BaseCombinedDataSet` | OU, caller-provided fn | Real CSV |
| `PairOUDataSet` | `ou.py` | `BasePairCombinedDataSet` | Wiener ± OU pair | Real CSV (2 files) |
| `PairWaveModelGenerator` | `ou.py` | `BasePairDataGenerator` | Coupled wave OHLC pair | — |
| `PairWaveModelDataSet` | `ou.py` | `BaseCombinedDataSet` | `PairWaveModelGenerator` | `BTgymMultiData` |
| `BivariateGenerator` | `bivariate.py` | `BasePairDataGenerator` | `BivariatePriceModel` (random state) | — |
| `BivariateStateSetGenerator` | `bivariate.py` | `BivariateGenerator` | `BivariatePriceModel` (set sample) | — |
| `BivariateDataSet` | `bivariate.py` | `BaseCombinedDataSet` | `BivariateGenerator` | `BTgymMultiData` |
| `BivariateStateDataSet` | `bivariate.py` | `BivariateDataSet` | `BivariateStateSetGenerator` | `BTgymMultiData` |

Sources: [btgym/research/model_based/datafeed/ou.py:33-440](), [btgym/research/model_based/datafeed/bivariate.py:72-330]()

---

## Key Invariants

- All combined datasets require **exactly two assets** in the pair configuration.
- The `sample()` method returns an instance of the same class, populated with generated or real DataFrames. This allows the result to be passed directly to Backtrader via the normal data pipeline.
- Generator parameter summaries (`ou_mu`, `ou_lambda`, `ou_sigma`, `x0`) are embedded in `metadata['generator']` and intended for TensorFlow `tf.summary` logging in the strategy layer.
- The `columns_map` dict in each generator class controls how statistical roles (`mean`, `maximum`, `minimum`, `last`) are assigned to OHLC column names. This is the extension point for more realistic intra-bar spread modeling.

Sources: [btgym/research/model_based/datafeed/bivariate.py:97-106](), [btgym/research/model_based/datafeed/bivariate.py:186-214](), [btgym/research/model_based/datafeed/ou.py:240-249]()

---

