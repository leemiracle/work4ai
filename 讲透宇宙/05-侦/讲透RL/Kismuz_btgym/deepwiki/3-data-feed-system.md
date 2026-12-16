<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 3 Data Feed System · fetched 2026-12-07 -->

# Data Feed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/datafeed/base.py](btgym/datafeed/base.py)
- [btgym/datafeed/derivative.py](btgym/datafeed/derivative.py)
- [btgym/datafeed/multi.py](btgym/datafeed/multi.py)
- [btgym/datafeed/stateful.py](btgym/datafeed/stateful.py)
- [btgym/dataserver.py](btgym/dataserver.py)
- [setup.py](setup.py)

</details>



This page describes the data pipeline that supplies historical price data to the BTgym reinforcement learning environment. It covers how raw data is ingested, how the Domain → Trial → Episode sampling hierarchy works, and how `BTgymDataFeedServer` serves data to multiple worker processes simultaneously.

For the detailed API of the data hierarchy classes, see [Data Hierarchy: Dataset, Domain, Trial, Episode](#3.1). For the shared data server process protocol, see [BTgymDataFeedServer](#3.2). For multi-asset feeds and causal sampling, see [Multi-Asset and Casual Data Feeds](#3.3). For synthetic data generation, see [Synthetic Data Generators](#3.4).

---

## Role in the System

The data feed system sits between raw CSV files (or pandas DataFrames) and the Backtrader engine. It is responsible for:

- Loading and parsing raw data
- Partitioning data into train and test subsets
- Sampling time-bounded windows at three levels of granularity: **Domain**, **Trial**, and **Episode**
- Converting sampled data into `bt.datafeed` objects consumable by Backtrader
- Serving data efficiently to multiple concurrent environment workers via a dedicated subprocess

**Pipeline summary diagram:**

```mermaid
flowchart LR
    CSV["CSV file(s) / pd.DataFrame"]
    BaseData["BTgymBaseData\n(read_csv)"]
    Domain["BTgymRandomDataDomain\nor BTgymSequentialDataDomain\n(Domain.sample)"]
    Trial["BTgymDataTrial\n(Trial.sample)"]
    Episode["BTgymEpisode\n(Episode.to_btfeed)"]
    BTfeed["bt.PandasDirectData\n(Backtrader feed)"]
    Strategy["BTgymBaseStrategy\n(Backtrader Cerebro)"]

    CSV --> BaseData
    BaseData --> Domain
    Domain --> Trial
    Trial --> Episode
    Episode --> BTfeed
    BTfeed --> Strategy
```

Sources: [btgym/datafeed/base.py:58-536](), [btgym/datafeed/derivative.py:25-461](), [btgym/datafeed/stateful.py:27-326]()

---

## Class Hierarchy

The data feed system is organised as an inheritance chain. Every class ultimately inherits from `BTgymBaseData`, which provides CSV parsing, interval sampling, and `bt.datafeed` conversion.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class BTgymBaseData {
        +filename
        +data : pd.DataFrame
        +train_interval
        +test_interval
        +global_timestamp
        +read_csv()
        +reset()
        +sample()
        +to_btfeed()
    }
    class BTgymEpisode {
        +reset() raises RuntimeError
        +sample() raises RuntimeError
    }
    class BTgymDataTrial {
        +nested_class_ref = BTgymEpisode
        +sample()
    }
    class BTgymRandomDataDomain {
        +trial_class_ref = BTgymDataTrial
        +episode_class_ref = BTgymEpisode
        +sample()
    }
    class BTgymSequentialDataDomain {
        +sample_stride
        +total_samples
        +sample_num
        +reset(global_step, total_steps)
        +sample()
    }
    class BTgymDataset2 {
        +episode_duration
        +time_gap
        +start_00
        +start_weekdays
    }
    class BTgymDataset {
        +DEPRECATED
    }
    class BTgymMultiData {
        +data : OrderedDict
        +master_data
        +read_csv()
        +reset()
        +sample()
        +to_btfeed()
    }

    BTgymBaseData <|-- BTgymEpisode
    BTgymBaseData <|-- BTgymDataTrial
    BTgymBaseData <|-- BTgymRandomDataDomain
    BTgymRandomDataDomain <|-- BTgymSequentialDataDomain
    BTgymRandomDataDomain <|-- BTgymDataset2
    BTgymRandomDataDomain <|-- BTgymDataset
```

Sources: [btgym/datafeed/base.py:58-276](), [btgym/datafeed/derivative.py:25-461](), [btgym/datafeed/stateful.py:27-145](), [btgym/datafeed/multi.py:16-251]()

---

## Three-Level Sampling Hierarchy

Data is consumed by strategies in a strict three-level hierarchy. Each level is an instance of a data class that can call `.sample()` to produce the next level down.

| Level | Class | Role | Can sample? | Can convert to bt.feed? |
|---|---|---|---|---|
| **Domain** | `BTgymRandomDataDomain` / `BTgymSequentialDataDomain` | Holds full dataset; manages train/test split | Yes → Trial | No |
| **Trial** | `BTgymDataTrial` | Time-bounded window within Domain; manages its own train/test split | Yes → Episode | No |
| **Episode** | `BTgymEpisode` | Contiguous price sequence for one RL episode | No | Yes |

The `.sample()` call on a Domain returns a `BTgymDataTrial` instance. Calling `.sample()` on that Trial returns a `BTgymEpisode`. Calling `.to_btfeed()` on the Episode returns a `dict` of `bt.PandasDirectData` objects, keyed by data-line name, ready for Backtrader.

Sources: [btgym/datafeed/derivative.py:25-251](), [btgym/datafeed/base.py:538-760]()

### Configuration Stack

The class hierarchy is wired together at construction time via a `_config_stack` parameter, which is a list of dicts. Each entry specifies the `class_ref` and `kwargs` for the next level of sampling. When a Domain samples a Trial, it pops the stack to obtain Trial construction parameters; the Trial then pops again for Episode parameters. This avoids hard-coded coupling between levels.

See [btgym/datafeed/base.py:245-266]() for where the stack is consumed.

---

## Data Ingestion

### Input Sources

`BTgymBaseData` accepts data from two sources:

- **`filename`** — a string or list of strings pointing to CSV files. Multiple files are concatenated in order.
- **`dataframe`** — a pre-built `pd.DataFrame`, which bypasses CSV parsing entirely.

The `read_csv()` method [btgym/datafeed/base.py:416-467]() handles loading, deduplication of timestamp index entries, and building the combined DataFrame.

### Default CSV Format

Out of the box, the parsing parameters are tuned for 1-minute Forex ASCII data from www.HistData.com:

| Parameter | Default | Notes |
|---|---|---|
| `sep` | `;` | Field separator |
| `header` | `0` | First row is header |
| `index_col` | `0` | Datetime column as index |
| `parse_dates` | `True` | Parse index as datetime |
| `names` | `['open','high','low','close','volume']` | Column names |
| `timeframe` | `1` | Minutes per bar |

These defaults can be overridden by passing a `parsing_params` dict.

Sources: [btgym/datafeed/base.py:145-169]()

### Train / Test Split

After loading, `BTgymBaseData._reset()` computes integer row indices for `train_interval` and `test_interval`. If a `test_period` dict is supplied, the last `test_period` worth of data is held out as the test subset. Train data always precedes test data chronologically.

```
[0 ................ train_interval ........... break_point ... test_interval ... last_record]
```

Sources: [btgym/datafeed/base.py:325-414]()

---

## Sampling Strategies

The Domain exposes a `.sample(sample_type=0|1, ...)` interface. `sample_type=0` draws from the train interval; `sample_type=1` draws from the test interval.

### Random Sampling (BTgymRandomDataDomain)

Episode start positions are drawn from a **Beta distribution** parameterised by `b_alpha` and `b_beta`. With defaults `b_alpha=1, b_beta=1`, this reduces to a uniform distribution. Skewed values can give more probability mass to recent data. See [btgym/datafeed/base.py:541-645]().

### Sequential / Sliding Window Sampling (BTgymSequentialDataDomain)

`BTgymSequentialDataDomain` [btgym/datafeed/stateful.py:27-326]() iterates over a sequence of non-overlapping Trials. Each call to `.sample()` advances an internal `sample_num` counter. The stride between successive Trials equals the Trial's test period duration, so:

- **Sliding window**: train interval slides forward by one test-period increment per Trial.
- **Expanding window**: train start is fixed at the dataset origin; train end expands forward per Trial. Controlled by the `expanding=True` parameter.

The total number of Trials (`total_samples`) is computed automatically from dataset size, Trial duration, and test period duration.

### Sampling Configuration Templates

Two convenience dicts are defined in `btgym/datafeed/base.py` for passing standardised sampling configs:

```python
DataSampleConfig = dict(
    get_new=True,
    sample_type=0,
    timestamp=None,
    b_alpha=1,
    b_beta=1
)

EnvResetConfig = dict(
    episode_config=copy.deepcopy(DataSampleConfig),
    trial_config=copy.deepcopy(DataSampleConfig),
)
```

`EnvResetConfig` is passed to `BTgymEnv.reset()`, which forwards `trial_config` and `episode_config` to the respective sampling calls. See [btgym/datafeed/base.py:33-55]().

---

## Conversion to Backtrader Feed

Once an `BTgymEpisode` is in hand, `to_btfeed()` [btgym/datafeed/base.py:505-536]() wraps it in a `bt.feeds.PandasDirectData` object. The return value is always a `dict` keyed by the data-line name (e.g., `{'default_asset': <PandasDirectData>}`). For multi-asset setups, `BTgymMultiData.to_btfeed()` returns an `OrderedDict` with one entry per asset. This dict is then passed directly to Backtrader's `Cerebro`.

---

## BTgymDataFeedServer

In single-environment usage, the environment constructs the data object directly and calls `.reset()` and `.sample()` in-process. When running **multiple worker environments** (e.g., A3C with several parallel workers), a shared data server process is used to avoid data duplication and manage a consistent global clock.

**Process communication diagram:**

```mermaid
sequenceDiagram
    participant W1 as "BTgymEnv Worker 1"
    participant W2 as "BTgymEnv Worker 2"
    participant DS as "BTgymDataFeedServer\n(ZMQ REP socket)"
    participant DD as "BTgymRandomDataDomain\n(dataset)"

    W1->>DS: "_reset_data" (ZMQ)
    DS->>DD: dataset.reset()
    DS-->>W1: "Reset with kwargs: ..."

    W1->>DS: "_get_data" {sample_config}
    DS->>DD: dataset.sample(**sample_config)
    DS-->>W1: {sample, stat, origin, timestamp}

    W2->>DS: "_get_data" {sample_config}
    DS->>DD: dataset.sample(**sample_config)
    DS-->>W2: {sample, stat, origin, timestamp}

    W1->>DS: "_set_broadcast_message" {timestamp, message}
    DS->>DD: dataset.global_timestamp = timestamp
    DS-->>W1: "global_time set to: ..."

    W2->>DS: "_get_broadcast_message"
    DS-->>W2: {timestamp, broadcast_message}
```

Sources: [btgym/dataserver.py:28-256]()

### Control Protocol

`BTgymDataFeedServer` listens on a ZMQ `REP` socket. Clients send dicts with a `'ctrl'` key. Supported commands:

| Command | Action |
|---|---|
| `_reset_data` | Calls `dataset.reset(**kwargs)` |
| `_get_data` | Calls `dataset.sample(**kwargs)`, returns `{sample, stat, origin, timestamp}` |
| `_get_info` | Returns dataset statistics, column names, PID, `data_names` |
| `_set_broadcast_message` | Advances `global_timestamp`; stores a broadcast payload |
| `_get_global_time` | Returns current `global_timestamp` |
| `_get_broadcast_message` | Returns `{timestamp, broadcast_message}` |
| `_stop` | Shuts down the server process |

Note: The server **enforces monotonic time**. Setting a `timestamp` earlier than `dataset.global_timestamp` is rejected with a warning. See [btgym/dataserver.py:207-228]().

### Global Timestamp

`dataset.global_timestamp` is a Unix timestamp that tracks how far through the dataset the workers have progressed. When a worker requests a sample, it may supply a `timestamp` in `sample_config`. The server will clamp any outdated timestamp up to the current global value before sampling [btgym/dataserver.py:80-93](). This prevents workers from sampling data that has already "passed" in wall-clock time, which is important for causal consistency in meta-learning setups.

---

## Multi-Asset Feeds

`BTgymMultiData` [btgym/datafeed/multi.py:16-251]() wraps multiple single-asset data streams. Each stream is an independent `BTgymBaseData`-derived instance. On `.reset()`, all streams are aligned to their **intersection of timestamps**, so every bar in the resulting dataset has a record in every stream. One stream is designated the `master_data` (either by setting `'base': True` in `data_config`, or by defaulting to the first key). Sampling is driven by the master stream's sampled interval, with all other streams forced to the same row range via `force_interval=True`.

The `to_btfeed()` method returns an `OrderedDict` of `bt.datafeed` objects, one per asset, keyed by data-line name.

Sources: [btgym/datafeed/multi.py:158-251]()

---

## Key Parameter Reference

| Parameter | Level | Description |
|---|---|---|
| `filename` | All | CSV source file(s) |
| `dataframe` | All | Pre-built pd.DataFrame input |
| `sample_duration` | Domain, Trial | Max duration of samples drawn from this level |
| `time_gap` | Domain, Trial | Max allowed gap within a sample before rejection |
| `test_period` | Domain, Trial | Duration reserved for test subset |
| `start_weekdays` | Domain, Trial | Restrict sample starts to these weekdays |
| `start_00` | Domain, Trial | Align sample starts to 00:00 of the chosen day |
| `target_period` | Domain | Top-level source/target separation (like train/test at domain level) |
| `expanding` | Domain | If True, use expanding window instead of sliding window |
| `b_alpha`, `b_beta` | Sampling call | Beta-distribution shape for train sample start positions |
| `global_timestamp` | Domain | Unix timestamp tracking furthest sampled time |
| `_config_stack` | Internal | Stack of child class configurations for cascaded sampling |

Sources: [btgym/datafeed/base.py:70-282](), [btgym/datafeed/derivative.py:126-251](), [btgym/datafeed/stateful.py:116-292]()

---

