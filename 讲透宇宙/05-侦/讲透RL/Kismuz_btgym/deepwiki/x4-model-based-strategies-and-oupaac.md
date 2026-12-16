<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · extra page Model-Based Strategies and OUpAAC · fetched 2026-12-07 -->

# Model-Based Strategies and OUpAAC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/model_based/aac.py](btgym/research/model_based/aac.py)
- [btgym/research/model_based/strategy.py](btgym/research/model_based/strategy.py)
- [btgym/research/strategy_gen_6/base.py](btgym/research/strategy_gen_6/base.py)

</details>



## Purpose and Scope

This page documents the strategy classes and the RL training framework used for pairs trading in the model-based research subsystem. Specifically, it covers:

- `PairSpreadStrategy_0` and `PairSpreadStrategy_1`: Backtrader strategies that consume two data streams and construct a synthetic spread as a single tradeable asset.
- `SSAStrategy_0`: Extension that uses `BivariatePriceModel` SSA decomposition for external observation features.
- `OUpAAC`: RL training framework extending `GuidedAAC` with Ornstein-Uhlenbeck process-aware TensorBoard summaries.
- `AMLDG` / `TrainAMLDG` / `TestAMLDG`: Meta-learning framework combining synthetic and real data training.

For background on the data generators that produce synthetic OU-process price data, see [Model-Based Data Feeds](#7.1.2). For the stochastic process models themselves (`BivariatePriceModel`, `Zscore`, etc.), see [Stochastic Process Models](#7.1.1). For the base `GuidedAAC` class that `OUpAAC` extends, see [Guided Policy Search (GuidedAAC)](#7.2.1). For the base strategy class (`BaseStrategy6`) these strategies extend, see [BTgymBaseStrategy](#4.1).

---

## Strategy Class Hierarchy

**Strategy class diagram**

```mermaid
classDiagram
    class "BaseStrategy6" {
        +time_dim
        +avg_period
        +portfolio_actions
        +norm_stat_tracker
        +get_normalisation()
        +get_internal_state()
        +get_reward()
        +set_datalines()
        +update_broker_stat()
    }
    class "PairSpreadStrategy_0" {
        +time_dim=128
        +avg_period=64
        +num_features=6
        +spread_position_size
        +norm_stat_tracker_2
        +spread_sizer
        +kf
        +long_spread()
        +short_spread()
        +close_spread()
        +can_add_up()
        +get_order_sizes()
        +get_external_state()
        +get_reward()
        +_next_discrete()
    }
    class "PairSpreadStrategy_1" {
        +get_external_state()
        +set_datalines()
    }
    class "SSAStrategy_0" {
        +model_time_dim=16
        +num_features=4
        +data_model
        +external_model_state
        +get_external_ssa_state()
        +get_data_model_state()
        +get_internal_broker_state()
    }

    "BaseStrategy6" <|-- "PairSpreadStrategy_0"
    "PairSpreadStrategy_0" <|-- "PairSpreadStrategy_1"
    "PairSpreadStrategy_0" <|-- "SSAStrategy_0"
```

Sources: [btgym/research/model_based/strategy.py:1-100](), [btgym/research/strategy_gen_6/base.py:1-50]()

---

## PairSpreadStrategy_0

`PairSpreadStrategy_0` is defined in [btgym/research/model_based/strategy.py:16-593](). It is the primary strategy for synthetic spread pairs trading.

### Key Invariants

- Requires **exactly two input data streams** (`getdatanames()` must return a list of length 2).
- Requires **exactly one derivative spread asset name** in `asset_names`.
- The virtual spread position is tracked via `spread_position_size` (positive = long, negative = short, zero = flat) rather than through the broker's individual per-asset positions.

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `time_dim` | 128 | Length of the time-embedding window |
| `avg_period` | 64 | Sliding window for broker statistics |
| `features_parameters` | `(1, 4, 16, 64, 256, 1024)` | EMA periods for feature generation |
| `num_features` | 6 | Number of EMA features per asset |
| `norm_alpha` | 0.001 | Decay factor for spread normalisation tracker |
| `norm_alpha_2` | 0.01 | Decay factor for raw-price normalisation tracker |
| `drawdown_call` | 10 | Episode termination drawdown threshold (%) |
| `gamma` | 1.0 | Discount for potential-based reward shaping |
| `reward_scale` | 1 | Reward multiplier |
| `leverage` | 1.0 | Broker leverage |
| `position_max_depth` | 1 | Maximum spread position depth |

Sources: [btgym/research/model_based/strategy.py:21-139]()

### Observation Space

The `state_shape` parameter defines the multi-modal observation dictionary:

| Key | Space shape | Description |
|---|---|---|
| `external` | `(128, 1, 12)` | EMA features + gradients for the spread (6 EMAs × 2) |
| `internal` | `(64, 1, 5)` | Broker statistics sliding window |
| `expert` | `(4,)` | Expert action vector (unused, zeros by default) |
| `stat` | `(3, 1)` | Normalisation tracker state + current spread value |
| `metadata` | `DictSpace` | Episode metadata including OU generator parameters |

The `metadata` space contains a nested `generator` `DictSpace` with keys `mu`, `l`, `sigma`, `x0` — the OU parameters from the data generator. These are populated from `self.p.metadata['generator']` at init time, with key remapping from `ou_lambda` → `l`, `ou_mu` → `mu`, `ou_sigma` → `sigma`.

Sources: [btgym/research/model_based/strategy.py:34-109](), [btgym/research/model_based/strategy.py:155-174]()

### Datalines and Indicators

`set_datalines()` configures the following per-strategy indicators:

- `self.stat_asset = self.data.spread = SpreadConstructor()` — computes the virtual spread value; used as the normalisation reference asset.
- `self.reward_tracker = CumSumReward()` — cumulative reward monitoring.
- `self.data.std = btind.StdDev(self.data.spread, period=self.p.time_dim)` — spread rolling standard deviation used for feature scaling.
- `self.data.features` — list of `btind.EMA` instances over the spread, one per period in `features_parameters`.
- `self.data.dim_sma` — `SimpleMovingAverage` over `datas[0]` with `period = max(features_parameters) + time_dim`, used to ensure the indicator warmup period is satisfied before episode begins.

Sources: [btgym/research/model_based/strategy.py:206-221]()

### Normalisation

Two `Zscore` trackers run in parallel:

- `self.norm_stat_tracker` (inherited from `BaseStrategy6`) — tracks the synthetic spread values for normalisation of broker stats and reward.
- `self.norm_stat_tracker_2` (added by `PairSpreadStrategy_0`) — tracks the raw prices of both underlying assets, needed by `SpreadSizer` for order sizing.

`get_normalisation()` updates `norm_stat_tracker_2` with the latest raw prices, then feeds the spread into `norm_stat_tracker`, and returns a `NormalisationState` namedtuple using 99% confidence intervals.

Sources: [btgym/research/model_based/strategy.py:270-302]()

### Spread Position Management

**Spread operations**

```mermaid
flowchart TD
    A["_next_discrete(action)"] --> B{"action"}
    B -->|"hold"| C["pass"]
    B -->|"buy"| D["long_spread()"]
    B -->|"sell"| E["short_spread()"]
    B -->|"close"| F["close_spread()"]

    D --> G{"spread_position_size >= 0?"}
    G -->|"yes: can_add_up check"| H["buy(data=name1), sell(data=name2)\nspread_position_size += 1"]
    G -->|"== -1 short"| I["close_spread()"]

    E --> J{"spread_position_size <= 0?"}
    J -->|"yes: can_add_up check"| K["sell(data=name1), buy(data=name2)\nspread_position_size -= 1"]
    J -->|"== 1 long"| I

    F --> L["close(data=datas[0]), close(data=datas[1])\nspread_position_size = 0"]
```

`can_add_up()` computes the total operation cost (margin + commission) for both legs and returns `False` if the required funds exceed `broker.get_cash() * (1 - margin_reserve)`.

Order sizes for each leg are computed by `get_order_sizes()`, which calls `SpreadSizer.get_sizing()` with current portfolio value, spread mean, and spread variance from `norm_stat_tracker_2`.

Sources: [btgym/research/model_based/strategy.py:347-454]()

### Reward Function

`get_reward()` implements a potential-based shaping reward with three terms:

| Term | Formula | Description |
|---|---|---|
| `f1` | `γ · KF(pnl′) − KF(pnl)` | Potential on Kalman-filtered unrealised P&L |
| `f2` | `γ · Δtotal_pnl′ − Δtotal_pnl` | Potential on total portfolio delta |
| `realized_pnl` | `sum(broker_stat['realized_pnl'][-skip_frame:])` | Realized profit/loss for the skip-frame period |

The `KalmanFilter` (`self.kf`) is used to smooth the unrealised P&L signal before computing the potential. KF state is reset whenever `spread_position_size == 0`.

Final reward:
```
reward = (0.1 * f1 * f3 + 1.0 * realized_pnl) * reward_scale
reward = clip(reward, -1e3, 1e3)
```

The `f3` term is currently hardcoded to `1.0`.

Sources: [btgym/research/model_based/strategy.py:502-569]()

---

## PairSpreadStrategy_1

`PairSpreadStrategy_1`, defined at [btgym/research/model_based/strategy.py:595-779](), inherits from `PairSpreadStrategy_0` and changes the external state encoding: instead of concatenating features of both assets along the feature axis, it encodes each asset independently and returns them as a `DictSpace`.

### Changed Observation Space

The `external` space becomes:
```
'external': DictSpace({
    'asset1': spaces.Box(shape=(time_dim, 1, num_features), ...),
    'asset2': spaces.Box(shape=(time_dim, 1, num_features), ...),
})
```

Each asset's EMA features are normalised by its own rolling standard deviation (`std1`, `std2`) independently, and gradient is computed along the features axis per asset.

### Changed Datalines

`set_datalines()` overrides the parent to create separate indicator sets per asset:
- `self.data.features1` — EMA list over `datas[0]`
- `self.data.features2` — EMA list over `datas[1]`
- `self.data.std1`, `self.data.std2` — `StdDev` over each respective asset

Sources: [btgym/research/model_based/strategy.py:726-779]()

---

## SSAStrategy_0

`SSAStrategy_0`, defined at [btgym/research/model_based/strategy.py:782-1094](), replaces the EMA-based external features with SSA (Singular Spectrum Analysis) decomposition from `BivariatePriceModel`.

### Key Differences from Parent

| Attribute | `PairSpreadStrategy_0` | `SSAStrategy_0` |
|---|---|---|
| External features | EMA features over spread | SSA components via `BivariatePriceModel.s.transform()` |
| Internal state | Broker stats only | Broker stats + stochastic model state |
| `data_model` | None | `BivariatePriceModel` instance |
| `num_features` | 12 (6 × 2) | 4 (SSA components) |
| `model_time_dim` | n/a | 16 |

### Observation Spaces

```
'external': DictSpace({'ssa': Box(shape=(128, 1, 4))})

'internal': DictSpace({
    'broker': Box(shape=(16, 1, 5)),
    'model':  Box(shape=(16, 1, 9))  # mean(3) + variance(3) + cross_corr(3)
})
```

The `model` internal state accumulates a rolling window of the `BivariatePriceModel` filtered state over `model_time_dim=16` timesteps.

### Model State Composition

`get_data_model_state()` reads the stochastic model filtered state and assembles a 9-element vector per step:
- `state.filtered.mean.flatten()` — 3 elements
- `state.filtered.variance.flatten()` — 3 elements
- `cov2corr(state.filtered.covariance)[[0,0,1],[1,2,2]]` — 3 cross-correlation entries

These are appended to `self.external_model_state` as a rolling window.

Sources: [btgym/research/model_based/strategy.py:918-1094]()

---

## OUpAAC

`OUpAAC` is defined in [btgym/research/model_based/aac.py:10-112](). It extends `GuidedAAC` with two modifications:

1. **Default runner**: Uses `OUpRunner` instead of the default runner class.
2. **Extended summaries**: `_combine_summaries()` adds OU process parameter scalars to TensorBoard episode summaries.

### Constructor Parameters

| Parameter | Default | Description |
|---|---|---|
| `runner_config` | `{'class_ref': OUpRunner, 'kwargs': {}}` | Runner configuration |
| `aac_lambda` | 1.0 | Weight for on-policy AAC loss |
| `guided_lambda` | 0.0 | Weight for expert imitation loss (disabled by default) |
| `name` | `'OUpA3C'` | Scope name for TensorFlow variables |

Sources: [btgym/research/model_based/aac.py:10-34]()

### Added TensorBoard Summaries

`_combine_summaries()` adds the following episode-level scalar summaries beyond those in `GuidedAAC`:

| Summary name | Placeholder | Scope |
|---|---|---|
| `episode_train/ou_lambda` | `ep_summary['ou_lambda']` | Training episodes |
| `episode_train/ou_sigma` | `ep_summary['ou_sigma']` | Training episodes |
| `episode_train/ou_mu` | `ep_summary['ou_mu']` | Training episodes |

These placeholders are fed with values extracted from episode metadata by `OUpRunner`. The test summary (`test_btgym_stat_op`) only tracks `total_reward` and `final_value`.

Sources: [btgym/research/model_based/aac.py:36-112]()

---

## AMLDG Framework

`AMLDG` (Asynchronous Meta-Learning for Domain Generalization), defined at [btgym/research/model_based/aac.py:115-514](), implements a two-sub-trainer structure combining model-based synthetic data and real data training.

> The naming of "actor" and "critic" here is unrelated to actor-critic RL terminology. "Actor" refers to the sub-trainer that trains on synthetic (generated) data; "critic" refers to the sub-trainer that trains on real data. This maps to "generator" and "discriminator" concepts from adversarial training.

### Architecture

**AMLDG component and data-flow diagram**

```mermaid
flowchart LR
    subgraph "Environments"
        ENV_SYNTH["env_list[-1]\n(synthetic train data)"]
        ENV_REAL["env_list[0]\n(real train data)"]
    end

    subgraph "AMLDG"
        subgraph "actor_aac [OUpAAC]"
            ACT_NET["actor local_network\n(pi_actor)"]
            ACT_RUNNER["OUpRunner\nmode=0 synthetic"]
        end
        subgraph "critic_aac [OUpAAC]"
            CRIT_NET["critic local_network\n(pi_critic)"]
            CRIT_RUNNER["OUpRunner\nmode=1 real"]
        end
        GLOBAL["global network\n(pi_global)\n_use_global_network=True"]
        SYNC["sync_pi\nactor -> critic weights"]
        TRAIN_OP["train_op\napply_gradients to pi_global"]
        UPDATE_CRIT["update_critic_op\napply actor grads to pi_critic"]
    end

    ENV_SYNTH --> ACT_RUNNER
    ENV_REAL --> CRIT_RUNNER

    ACT_NET -->|"actor_grads"| UPDATE_CRIT
    ACT_NET -->|"actor_grads * tau"| TRAIN_OP
    CRIT_NET -->|"critic_grads * (1-tau)"| TRAIN_OP
    GLOBAL -->|"sync"| ACT_NET
    SYNC --> CRIT_NET
    TRAIN_OP --> GLOBAL
```

Sources: [btgym/research/model_based/aac.py:141-326]()

### Sub-Trainer Configuration

`__init__` constructs two `OUpAAC` instances with different configurations:

| | `actor_aac` | `critic_aac` |
|---|---|---|
| Environment | `env_list[-1]` (synthetic) | `env_list[0]` (real) |
| Runner mode | `data_sample_config={'mode': 0}` | `data_sample_config={'mode': 1}` |
| `_use_global_network` | `True` | `False` |
| `episode_train_test_cycle` | `(1, 0)` train only | `(0, 1)` always real |
| Global step ops | owns them | borrows from actor |

Sources: [btgym/research/model_based/aac.py:198-248]()

### Gradient Flow in `_make_train_op()`

The combined gradient update in [btgym/research/model_based/aac.py:260-326]() follows the MLDG procedure:

1. Actor gradients are computed from synthetic data rollouts.
2. Critic policy is updated with actor gradients via `update_critic_op`.
3. Critic gradients are computed from real data rollouts (using the updated critic policy).
4. Combined gradients are sent to the parameter server:

```
combined_grad = tau * actor_grad + (1 - tau) * critic_grad
```

The `tau` parameter (default `0.5`) controls the mixing ratio between synthetic and real data gradients.

### Training Loop (`process_train`)

**AMLDG training step sequence**

```mermaid
sequenceDiagram
    participant "AMLDG" as AMLDG
    participant "actor_aac" as ActorAAC
    participant "critic_aac" as CriticAAC
    participant "pi_global" as GlobalNetwork

    AMLDG->>GlobalNetwork: "sync_pi (global -> actor local)"
    AMLDG->>GlobalNetwork: "sync_pi (global -> critic local)"
    AMLDG->>ActorAAC: "get_data(mode=0, synthetic)"
    ActorAAC-->>AMLDG: "actor_rollout"
    AMLDG->>ActorAAC: "process_data() -> actor_feed_dict"
    AMLDG->>ActorAAC: "sess.run([grads, inc_step])"
    ActorAAC-->>AMLDG: "actor_grads_values"
    AMLDG->>CriticAAC: "sess.run(update_critic_op) [apply actor grads to critic]"
    AMLDG->>CriticAAC: "get_data(mode=1, real)"
    CriticAAC-->>AMLDG: "critic_rollout"
    AMLDG->>CriticAAC: "process_data() -> critic_feed_dict"
    AMLDG->>CriticAAC: "sess.run([grads])"
    CriticAAC-->>AMLDG: "critic_grads_values"
    AMLDG->>GlobalNetwork: "sess.run(train_op) [tau*actor + (1-tau)*critic -> global]"
    AMLDG->>ActorAAC: "process_summary()"
    AMLDG->>CriticAAC: "process_summary()"
```

Sources: [btgym/research/model_based/aac.py:397-508]()

### Convenience Wrappers

| Class | Inherits | `train_phase` | Default name |
|---|---|---|---|
| `TrainAMLDG` | `AMLDG` | `True` | `'TrainAMLDG'` |
| `TestAMLDG` | `AMLDG` | `False` | `'TestAMLDG'` |

Both are defined at [btgym/research/model_based/aac.py:517-530]() and simply call `super().__init__` with fixed `train_phase` values.

---

## Integration Overview

**Full system data flow**

```mermaid
flowchart TD
    subgraph "Data Layer"
        GEN["BivariateGenerator / PairOUDataSet\n(synthetic OU data)"]
        REAL["BTgymDataDomain\n(real market data)"]
    end

    subgraph "Environment Layer"
        ENV_S["BTgymEnv (synthetic)\n+ PairSpreadStrategy_0/1"]
        ENV_R["BTgymEnv (real)\n+ PairSpreadStrategy_0/1"]
    end

    subgraph "Strategy Layer"
        PSS0["PairSpreadStrategy_0\nSpreadConstructor + SpreadSizer"]
        PSS1["PairSpreadStrategy_1\nper-asset encoding"]
        SSA0["SSAStrategy_0\nBivariatePriceModel + SSA"]
    end

    subgraph "RL Layer"
        OUPAAC["OUpAAC\nextends GuidedAAC\nOUpRunner\nou_lambda/sigma/mu summaries"]
        AMLDG_BOX["AMLDG\nactor_aac (synthetic)\ncritic_aac (real)\ntau-weighted gradient merge"]
    end

    GEN --> ENV_S
    REAL --> ENV_R
    ENV_S --> PSS0
    ENV_S --> PSS1
    ENV_S --> SSA0
    ENV_R --> PSS0
    PSS0 --> OUPAAC
    OUPAAC --> AMLDG_BOX
    ENV_S --> AMLDG_BOX
    ENV_R --> AMLDG_BOX
```

Sources: [btgym/research/model_based/strategy.py:1-20](), [btgym/research/model_based/aac.py:1-50]()

---

## Referenced Papers

The reward shaping approach in `get_reward()` follows:

> Ng et al., *"Policy invariance under reward transformations: Theory and application to reward shaping"*, ICML 1999.

The `AMLDG` gradient combination procedure is based on:

> Da Li et al., *"Learning to Generalize: Meta-Learning for Domain Generalization"*, 2017. (https://arxiv.org/abs/1710.03463)

> Al-Shedivat et al., *"Continuous Adaptation via Meta-Learning in Nonstationary and Competitive Environments"*, 2017. (https://arxiv.org/abs/1710.03641)

Sources: [btgym/research/model_based/strategy.py:502-513](), [btgym/research/model_based/aac.py:119-140]()

---

