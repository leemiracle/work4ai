<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 4 Strategy System · fetched 2026-12-07 -->

# Strategy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/server.py](btgym/server.py)
- [btgym/strategy/base.py](btgym/strategy/base.py)
- [examples/unreal_stacked_lstm_strat_4_11.ipynb](examples/unreal_stacked_lstm_strat_4_11.ipynb)

</details>



## Purpose and Scope

The Strategy System is the integration layer between Backtrader's backtesting engine and the OpenAI Gym RL interface. It runs inside the `BTgymServer` process and is responsible for executing one trading episode, computing observations, executing broker orders from agent actions, calculating rewards, and signaling episode termination.

The two primary components are:

- `BTgymBaseStrategy` — a `bt.Strategy` subclass that defines and computes the SARD (State, Action, Reward, Done) tuple each step.
- `_BTgymAnalyzer` — a `bt.Analyzer` injected into each episode's `cerebro`, acting as the ZMQ communication bridge.

For detailed documentation of `BTgymBaseStrategy` parameters and override methods, see [4.1 BTgymBaseStrategy](#4.1). For the observer classes that record per-step metrics, see [4.2 Strategy Observers](#4.2). For observation normalization, see [4.3 Signal Scaling and State Preprocessing](#4.3).

The outer environment wrapper and server process are covered in [2 Environment System](#2) and [2.2 BTgymServer](#2.2).

---

## Component Roles

| Class | Base Class | File | Role |
|---|---|---|---|
| `BTgymBaseStrategy` | `bt.Strategy` | `btgym/strategy/base.py` | Defines SARD interface; handles orders, reward, termination |
| `_BTgymAnalyzer` | `bt.Analyzer` | `btgym/server.py` | ZMQ communication bridge during episode execution |
| `Reward`, `Position`, `NormPnL` | `bt.Observer` | `btgym/strategy/observers.py` | Per-step metric recording for rendering |

`BTgymBaseStrategy` is the class users subclass to customize trading logic. `_BTgymAnalyzer` is internal infrastructure added automatically by `BTgymServer` before `cerebro.run()` and should not be modified directly.

---

## Architecture: Strategy System Within the Server

**Strategy System Component Diagram**

```mermaid
graph TD
    BTgymEnv["BTgymEnv"] -->|"ZMQ REQ/REP"| BTgymServer["BTgymServer\n(multiprocessing.Process)"]
    BTgymServer -->|"copy.deepcopy + cerebro.run()"| Cerebro["bt.Cerebro"]
    Cerebro -->|"addstrategy"| BTgymBaseStrategy["BTgymBaseStrategy\n(bt.Strategy)"]
    Cerebro -->|"addanalyzer\n_BTgymAnalyzer"| Analyzer["_BTgymAnalyzer\n(bt.Analyzer)"]
    Cerebro -->|"addobserver"| Observers["Reward, Position, NormPnL\n(bt.Observer)"]
    Analyzer -->|"get_state()\nget_reward()\n_get_done()\nget_info()"| BTgymBaseStrategy
    Analyzer -->|"socket.send_pyobj\n(state,reward,done,info)"| BTgymServer
    BTgymBaseStrategy -->|"buy/sell/close\norder_target_percent"| Broker["bt.Broker"]
```

Sources: [btgym/server.py:38-220](), [btgym/strategy/base.py:35-48](), [btgym/server.py:541-548]()

---

## Episode Execution Loop

Backtrader drives the per-bar loop. `_BTgymAnalyzer.next()` is called every bar and controls communication with the outer environment.

**Per-Step Communication Sequence**

```mermaid
sequenceDiagram
    participant Env as "BTgymEnv"
    participant Analyzer as "_BTgymAnalyzer.next()"
    participant Strategy as "BTgymBaseStrategy"

    Env->>Analyzer: "socket.send_pyobj({'action': ...})"
    Note over Analyzer: "stores action\nrespond_pending = True"
    loop "skip_frame bars pass"
        Note over Analyzer: "strategy.next() executes"
        Analyzer->>Strategy: "update_broker_stat()"
        Analyzer->>Strategy: "next_process_fn(action)"
    end
    Note over Analyzer: "iteration % skip_frame == 0\nor is_done"
    Analyzer->>Strategy: "get_raw_state()"
    Analyzer->>Strategy: "get_state()"
    Analyzer->>Strategy: "get_reward()"
    Analyzer->>Strategy: "_get_done()"
    Analyzer->>Strategy: "get_info()"
    Analyzer->>Env: "socket.send_pyobj((state, reward, done, info))"
    alt "is_done == True"
        Analyzer->>Analyzer: "early_stop() -> strategy.close() + runstop()"
    end
```

During skipped bars, `_BTgymAnalyzer.next()` sets `strategy.action = {'_skip_this': True}`. The strategy's `next()` method checks for this key and may repeat the last action up to `num_action_repeats` times.

Sources: [btgym/server.py:134-220](), [btgym/strategy/base.py:376-397]()

---

## SARD Interface Contract

Each component of the RL tuple is computed by a dedicated method on `BTgymBaseStrategy`. The `_BTgymAnalyzer.send_env_response()` assembles and transmits them.

| Component | Method | Return Type | Notes |
|---|---|---|---|
| **State** | `get_state()` | `dict` | Dispatches to per-mode `get_{key}_state()` methods |
| **Raw state** | `get_raw_state()` | `np.ndarray` | OHLC window; used for `human` render mode |
| **Reward** | `get_reward()` | `float` | Potential-based shaping + realized PnL |
| **Done** | `_get_done()` | `bool` | Base termination rules + user `get_done()` hook |
| **Info** | `get_info()` | `dict` | Step metadata: time, action, broker stats |

Sources: [btgym/server.py:94-132](), [btgym/strategy/base.py:653-757]()

---

## Observation State Composition

The observation space is defined by `params.state_shape`, a `dict` of `gym.spaces` objects. During `__init__()`, `BTgymBaseStrategy` registers a `get_{key}_state()` method for each key into `collection_get_state_methods`. Calling `get_state()` invokes all of them.

**State Dispatch Diagram**

```mermaid
graph LR
    get_state["get_state()"] -->|"for key in state_shape"| Dispatch["collection_get_state_methods[key]()"]
    Dispatch -->|"'raw'"| get_raw_state["get_raw_state()\nreturns ndarray shape (time_dim,4)"]
    Dispatch -->|"'internal'"| get_internal_state["get_internal_state()\nreturns broker_stat tensor"]
    Dispatch -->|"'metadata'"| get_metadata_state["get_metadata_state()\nreturns episode metadata dict"]
    Dispatch -->|"custom key"| custom["get_{key}_state()\n(user-defined)"]
    get_raw_state --> StateDict["state dict\nreturned to _BTgymAnalyzer"]
    get_internal_state --> StateDict
    get_metadata_state --> StateDict
    custom --> StateDict
```

The default `state_shape` defines two keys: `raw` (a `gym.spaces.Box` of shape `(time_dim, 4)`) and `metadata` (a `DictSpace`). Any key added to `state_shape` must have a matching `get_{key}_state()` method or `__init__` raises `NotImplementedError`.

`get_raw_state()` reads the last `time_dim` bars from `self.data.open`, `.high`, `.low`, `.close` using the Backtrader `.get(size=self.time_dim)` API and stacks them into a `[time_dim × 4]` array stored in `self.raw_state`.

Sources: [btgym/strategy/base.py:69-124](), [btgym/strategy/base.py:329-335](), [btgym/strategy/base.py:583-622]()

---

## Reward Calculation

`get_reward()` [btgym/strategy/base.py:678-735]() implements potential-based reward shaping (Ng et al., 1999):

```
reward = (10.0 * f1 + 10.0 * realized_pnl) * reward_scale
reward = clip(reward, -reward_scale, reward_scale)
```

- **`realized_pnl`** — sum of `broker_stat['realized_pnl']` over the last `skip_frame` steps; non-zero only when a trade closes.
- **`f1`** — shaping potential: `gamma * fi_1_prime - fi_1`, where `fi_1` and `fi_1_prime` are average unrealized PnL over successive `skip_frame`-sized windows.

When there is no open position, `f1 = 0`. The three cases for computing `fi_1` depend on `current_pos_duration` relative to `skip_frame`.

The `gamma` parameter should match the MDP discount factor used in the RL algorithm. The `reward_scale` multiplier controls gradient magnitude and is the primary tuning lever.

Sources: [btgym/strategy/base.py:678-735]()

---

## Episode Termination

`_get_done()` [btgym/strategy/base.py:769-831]() checks four base conditions, plus the user-defined `get_done()` hook:

| Rule | Condition |
|---|---|
| End of data | `iteration >= numrecords - inner_embedding - skip_frame - steps_till_is_done` |
| Drawdown call | `stats.drawdown.maxdrawdown[0] >= drawdown_call` (%) |
| Target reached | `broker.get_value() > target_value` |
| Custom hook | `get_done()` returns `(True, message)` |

When any condition is met, the strategy enters a **termination countdown**:

1. `is_done_enabled = True`
2. A `close()` order is issued to flatten all positions
3. `steps_till_is_done` (default: 2) additional bars are processed
4. Once `steps_till_is_done <= 0`, `is_done = True` is raised

This countdown ensures the final `close` order is executed and reflected in the reward before signaling done to the environment.

`_get_done()` should not be overridden. The extension point is `get_done()`, which must return a `(bool, str)` tuple.

Sources: [btgym/strategy/base.py:758-831]()

---

## Action Handling

At initialization, `BTgymBaseStrategy.__init__()` selects one of two execution functions based on `portfolio_actions`:

**Action Mode Selection**

```mermaid
graph TD
    Init["__init__()"] -->|"portfolio_actions is None\nor empty set"| ContMode["Continuous mode"]
    Init -->|"portfolio_actions has entries\ne.g. hold,buy,sell,close"| DiscMode["Discrete mode"]
    ContMode --> TgtPct["next_process_fn = _next_target_percent()\norder_target_percent(data, target)"]
    ContMode --> ContFlags["broker.set_checksubmit(False)\nnum_action_repeats = 2\nrequires skip_frame > 1"]
    DiscMode --> Discrete["next_process_fn = _next_discrete()\nbuy/sell/close/hold per asset"]
    DiscMode --> DiscFlags["broker.set_checksubmit(True)\nnum_action_repeats = 0"]
```

**Discrete mode** (`_next_discrete`): action is a `dict` mapping asset names to one of the strings in `portfolio_actions`. Orders use `self.buy()`, `self.sell()`, `self.close()` with the fixed `order_size` stake per asset.

**Continuous mode** (`_next_target_percent`): action is a `dict` mapping asset names to floats in `[0, 1]` representing target portfolio allocations (scaled by 0.9 to maintain a margin reserve). Uses `self.order_target_percent()`. Requires `skip_frame > 1`.

Sources: [btgym/strategy/base.py:342-367](), [btgym/strategy/base.py:866-905]()

---

## Broker Statistics

`update_broker_stat()` is called every bar (in `prenext()` and `next()`) and appends normalized values to `broker_stat`, a `dict` of `deque(maxlen=avg_period)`. These deques feed into both `get_internal_state()` and `get_reward()`.

| Key | Method | Description |
|---|---|---|
| `cash` | `get_broker_cash()` | Normalized available cash |
| `value` | `get_broker_value()` | Normalized total portfolio value |
| `exposure` | `get_broker_exposure()` | `position.size / (startingcash × leverage)` |
| `drawdown` | `get_broker_drawdown()` | Current drawdown value |
| `pos_direction` | `get_broker_pos_direction()` | `-1` short / `0` flat / `+1` long |
| `pos_duration` | `get_broker_pos_duration()` | Bars current position has been open |
| `realized_pnl` | `get_broker_realized_pnl()` | Normalized PnL of last closed trade |
| `unrealized_pnl` | `get_broker_unrealized_pnl()` | `(current_value - realized_broker_value) × normalizer` |
| `min_unrealized_pnl` | `get_broker_min_unrealized_pnl()` | Running min unrealized PnL since position opened |
| `max_unrealized_pnl` | `get_broker_max_unrealized_pnl()` | Running max unrealized PnL since position opened |

Custom statistics can be added by defining `get_broker_{name}()` and listing the key in `self.broker_datalines`.

Sources: [btgym/strategy/base.py:296-321](), [btgym/strategy/base.py:410-573]()

---

## Extending BTgymBaseStrategy

User strategies subclass `BTgymBaseStrategy` and override selected methods:

| Method | When to Override |
|---|---|
| `set_datalines()` | Define custom Backtrader indicators or auxiliary data lines |
| `get_{key}_state()` | Return a custom tensor for a named sub-space added to `state_shape` |
| `get_reward()` | Implement a custom reward function |
| `get_done()` | Add custom episode termination logic (returns `(bool, str)`) |
| `get_info()` | Add custom fields to the info dict |
| `next()` | Override the full per-bar logic (advanced) |

`set_datalines()` is called once during `__init__()` and is the correct place to attach `btind` indicators.

The `btgym/research/strategy_gen_4.py` module (e.g., `DevStrat_4_11`) provides examples of derived strategies with richer observation spaces and custom reward shaping used with the stacked LSTM agent.

Sources: [btgym/strategy/base.py:145-340](), [btgym/strategy/base.py:575-581]()

---

## Key Parameters Reference

Parameters are set via `cerebro.addstrategy(MyStrategy, param=value)` or defined in `BTgymBaseStrategy.params`:

| Parameter | Default | Description |
|---|---|---|
| `time_dim` | `4` | Historical bars in each observation window |
| `skip_frame` | `1` | Backtrader bars per RL step |
| `avg_period` | `time_dim` | Window length for sliding broker stat deques |
| `gamma` | `0.99` | Discount factor for potential-based shaping |
| `reward_scale` | `1.0` | Reward multiplier and clip bound |
| `drawdown_call` | `10` | Max % drawdown before episode ends |
| `target_call` | `10` | Max % profit before episode ends |
| `portfolio_actions` | `('hold','buy','sell','close')` | Discrete action set; `None` enables continuous mode |
| `order_size` | `None` | Fixed stake per asset (required if no `addsizer` is set) |
| `start_cash` | `None` | Initial broker cash |
| `commission` | `None` | Broker commission rate |
| `leverage` | `1.0` | Broker leverage |
| `state_shape` | `{'raw': Box(time_dim,4), 'metadata': DictSpace}` | Observation space definition |

Sources: [btgym/strategy/base.py:50-143]()

---

