<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 2 Environment System · fetched 2026-12-07 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [btgym/__init__.py](btgym/__init__.py)
- [btgym/envs/__init__.py](btgym/envs/__init__.py)
- [btgym/server.py](btgym/server.py)
- [docs/.doctrees/btgym.envs.doctree](docs/.doctrees/btgym.envs.doctree)
- [docs/.doctrees/btgym.strategy.doctree](docs/.doctrees/btgym.strategy.doctree)
- [docs/_modules/btgym/algorithms/launcher.html](docs/_modules/btgym/algorithms/launcher.html)
- [docs/_modules/btgym/envs/backtrader.html](docs/_modules/btgym/envs/backtrader.html)
- [docs/_modules/btgym/strategy/base.html](docs/_modules/btgym/strategy/base.html)
- [docs/_modules/btgym/strategy/observers.html](docs/_modules/btgym/strategy/observers.html)
- [docs/btgym.envs.html](docs/btgym.envs.html)
- [docs/btgym.strategy.html](docs/btgym.strategy.html)
- [examples/README.md](examples/README.md)
- [examples/img/2017-02-08 16-52-45.JPG](examples/img/2017-02-08 16-52-45.JPG)

</details>



This page describes the overall architecture of the BTgym environment system: how `BTgymEnv` implements the OpenAI Gym interface, how it spawns and communicates with `BTgymServer`, and the lifecycle of an episode from `reset()` through `step()` to `close()`.

For details on individual components, see the child pages:
- Action and observation space types: [Action and Observation Spaces](#2.3)
- `BTgymEnv` constructor parameters and methods: [BTgymEnv: Gym Interface](#2.1)
- `BTgymServer` internals and state machine: [BTgymServer: Backtrader Process](#2.2)
- The data pipeline that feeds episode data into the server: [Data Feed System](#3)
- Strategy-level state/reward/done logic: [Strategy System](#4)

---

## Purpose and Scope

The environment system is the primary interface between a reinforcement learning agent and the Backtrader backtesting engine. It hides the complexity of multi-process execution and network communication behind the standard `gym.Env` API (`reset`, `step`, `render`, `close`). All RL training code interacts only with `BTgymEnv`; the Backtrader simulation runs in a separate OS process.

---

## Component Overview

The environment system spans three Python files and three cooperating processes at runtime.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `BTgymEnv` | `btgym/envs/base.py` | Gym `gym.Env` subclass; client-side API shell |
| `MultiDiscreteEnv` | `btgym/envs/multidiscrete.py` | `BTgymEnv` subclass for discrete multi-asset actions |
| `PortfolioEnv` | `btgym/envs/portfolio.py` | `BTgymEnv` subclass for continuous portfolio actions |
| `BTgymServer` | `btgym/server.py` | `multiprocessing.Process`; runs Backtrader Cerebro |
| `_BTgymAnalyzer` | `btgym/server.py` | `bt.Analyzer` injected into Cerebro; handles per-step comms |
| `BTgymDataFeedServer` | `btgym/dataserver.py` | Separate process serving episode data samples |

The environment is registered with Gym as `backtrader-v0000` [btgym/__init__.py:33-36]().

---

## Process Architecture

**Process and communication topology:**

```mermaid
graph LR
  subgraph "Main Process"
    A["BTgymEnv\n(gym.Env)"]
  end
  subgraph "BTgymServer Process"
    B["BTgymServer\n(multiprocessing.Process)"]
    C["_BTgymAnalyzer\n(bt.Analyzer)"]
    D["bt.Cerebro + BTgymBaseStrategy"]
  end
  subgraph "BTgymDataFeedServer Process"
    E["BTgymDataFeedServer\n(multiprocessing.Process)"]
  end

  A -- "ZMQ REQ/REP\ntcp port (e.g. 5500)" --> B
  B -- "ZMQ REQ/REP\ntcp port (e.g. 4999)" --> E
  B -- "injects" --> C
  C -- "runs inside" --> D
```

Sources: [btgym/server.py:225-290](), [btgym/server.py:506-519]()

- `BTgymEnv` holds a ZMQ `REQ` socket and connects to the `BTgymServer`'s `REP` socket.
- `BTgymServer` holds a second ZMQ `REQ` socket and connects to `BTgymDataFeedServer`'s `REP` socket.
- All sockets are configured with send/receive timeouts to prevent deadlocks.
- The `data_master` flag on `BTgymEnv` controls whether it is responsible for starting and stopping `BTgymDataFeedServer`. In a distributed training setup, only the first worker environment (`task=0`) sets `data_master=True`.

---

## BTgymServer State Machine

`BTgymServer` operates in two sequential modes during its `run()` loop [btgym/server.py:481-738]():

**Control Mode → Episode Mode state machine:**

```mermaid
stateDiagram-v2
  [*] --> ControlMode : "run() starts"
  ControlMode --> ControlMode : "_getstat / _render / _get_data / _get_info"
  ControlMode --> EpisodeMode : "_reset received"
  EpisodeMode --> ControlMode : "episode done (early_stop called)"
  ControlMode --> [*] : "_stop received"
```

**Control Mode** [btgym/server.py:549-610]():

The server sits in a `recv_pyobj()` loop, accepting the following `ctrl` keys:

| `ctrl` key | Server action |
|---|---|
| `_reset` | Break out of control loop, start episode |
| `_stop` | Send final message, close socket, exit process |
| `_getstat` | Send `episode_result` dict |
| `_render` | Render and send image for given mode |
| `_get_data` | Send current trial sample (for slave envs) |
| `_get_info` | Send dataset statistics |

**Episode Mode** [btgym/server.py:611-738]():

On `_reset`, the server:
1. Deep-copies the `cerebro` template.
2. Injects the ZMQ socket, logger, and renderer references into `cerebro`.
3. Requests a trial sample from `BTgymDataFeedServer` via `get_trial()`.
4. Requests an episode sample from the trial via `trial_sample.sample()`.
5. Adds auxiliary observers (`DrawDown`, `Reward`, `Position`, `NormPnL`) and `_BTgymAnalyzer`.
6. Converts the episode sample to a Backtrader feed and calls `cerebro.run()`.

The call to `cerebro.run()` blocks until the episode ends. Communication with `BTgymEnv` during this period is handled entirely by `_BTgymAnalyzer.next()`.

Sources: [btgym/server.py:549-738]()

---

## _BTgymAnalyzer: In-Episode Communication Bridge

`_BTgymAnalyzer` is a `bt.Analyzer` subclass [btgym/server.py:38-219]() that is programmatically added to `cerebro` before each episode run. It is the only component that can communicate with `BTgymEnv` while the Backtrader engine is executing.

**Responsibilities:**
- Calling `strategy._get_done()` each step to check episode termination conditions.
- Enforcing the `skip_frame` cadence: only communicating with the env every `skip_frame` Backtrader steps.
- Receiving the agent action from the env socket and storing it in `strategy.action`.
- Sending the `(state, reward, done, info)` tuple back to the env.
- Broadcasting the global timestamp to `BTgymDataFeedServer` when authorized (`can_broadcast=True`).
- Calling `early_stop()` when an episode is done, which calls `strategy.env.runstop()` to terminate the Cerebro run and return the server to Control Mode.

**`_BTgymAnalyzer.next()` logic flow** [btgym/server.py:134-220]():

```mermaid
flowchart TD
  A["next() called by Cerebro"] --> B["_get_done()"]
  B --> C["append to info_list"]
  C --> D{"iteration % skip_frame == 0\nor is_done?"}
  D -- No --> Z["increment iteration"]
  D -- Yes --> E{"respond_pending?"}
  E -- Yes --> F["send_env_response(is_done)"]
  F --> G{"is_done?"}
  G -- Yes --> H["early_stop()"]
  G -- No --> I["recv_pyobj() — wait for message"]
  E -- No --> I
  I --> J{"ctrl key in message?"}
  J -- Yes --> K["handle ctrl: _render / _done / _get_data / _get_info"]
  K --> I
  J -- No --> L["store action in strategy.action"]
  L --> M["set respond_pending = True"]
  M --> Z
```

Sources: [btgym/server.py:38-219]()

---

## Episode Lifecycle: End-to-End

**Full episode sequence (reset → step × N → done):**

```mermaid
sequenceDiagram
  participant Agent
  participant BTgymEnv
  participant BTgymServer
  participant _BTgymAnalyzer
  participant BTgymDataFeedServer

  Agent->>BTgymEnv: reset(**kwargs)
  BTgymEnv->>BTgymServer: send {'ctrl': '_reset', 'kwargs': ...}
  BTgymServer->>BTgymDataFeedServer: get_trial / get_broadcast_message
  BTgymDataFeedServer-->>BTgymServer: trial_sample, dataset_stat
  BTgymServer-->>BTgymEnv: 'Preparing new episode...'
  BTgymServer->>BTgymServer: cerebro.run() [blocking]
  Note over BTgymServer,_BTgymAnalyzer: _BTgymAnalyzer.next() runs each bar
  _BTgymAnalyzer->>BTgymEnv: send (state, reward, done=False, info)
  BTgymEnv-->>Agent: initial observation

  loop Each step
    Agent->>BTgymEnv: step(action)
    BTgymEnv->>_BTgymAnalyzer: send {'action': action}
    _BTgymAnalyzer->>_BTgymAnalyzer: strategy executes action
    Note over _BTgymAnalyzer: waits skip_frame bars
    _BTgymAnalyzer->>BTgymEnv: send (state, reward, done, info)
    BTgymEnv-->>Agent: obs, reward, done, info
  end

  _BTgymAnalyzer->>_BTgymAnalyzer: early_stop() when done=True
  Note over BTgymServer: cerebro.run() returns
  BTgymServer->>BTgymServer: return to Control Mode loop
```

Sources: [btgym/server.py:481-738](), [btgym/server.py:94-133]()

---

## ZMQ Message Protocol

All communication uses Python object serialization via `send_pyobj` / `recv_pyobj` over ZMQ `REQ/REP` sockets. The REQ/REP pattern strictly alternates: every send must be followed by a receive.

**Messages from `BTgymEnv` to `BTgymServer`:**

| Direction | Message format | When |
|---|---|---|
| Env → Server | `{'ctrl': '_reset', 'kwargs': {...}}` | `env.reset()` |
| Env → Server | `{'ctrl': '_stop'}` | `env.close()` |
| Env → Server | `{'ctrl': '_getstat'}` | `env.get_stat()` |
| Env → Server | `{'ctrl': '_render', 'mode': mode}` | `env.render()` |
| Env → Server | `{'action': action_dict}` | `env.step(action)` |

**Messages from `BTgymServer` / `_BTgymAnalyzer` to `BTgymEnv`:**

| Message format | When |
|---|---|
| String acknowledgement | Response to `_reset` |
| `(state, reward, done, info)` tuple | After each `step()` or at episode start |
| `episode_result` dict | Response to `_getstat` |
| RGB image array | Response to `_render` |

The helper `_comm_with_timeout()` [btgym/server.py:297-338]() is used on both sides to wrap send/receive with ZMQ timeout handling, returning a status dict with keys `status`, `message`, and `time`.

---

## `data_master` and Multi-Worker Setup

In distributed training (see [Distributed Training: Launcher and Worker](#5.5)), multiple `BTgymEnv` instances run in parallel. Only one environment, designated the **data master**, starts and controls `BTgymDataFeedServer`. All others are **data slaves** that receive their trial data from the master environment's `BTgymServer`.

```mermaid
graph TD
  W0["Worker 0\nBTgymEnv\ndata_master=True"] -- "starts / stops" --> DS["BTgymDataFeedServer"]
  W0 -- "ZMQ" --> S0["BTgymServer_0"]
  S0 -- "ZMQ" --> DS

  W1["Worker 1\nBTgymEnv\ndata_master=False"] -- "ZMQ" --> S1["BTgymServer_1"]
  S1 -- "ZMQ (ctrl: _get_data)" --> S0

  W2["Worker 2\nBTgymEnv\ndata_master=False"] -- "ZMQ" --> S2["BTgymServer_2"]
  S2 -- "ZMQ (ctrl: _get_data)" --> S0
```

When a slave `BTgymServer` needs episode data, it sends `{'ctrl': '_get_data'}` to the master `BTgymServer` (not directly to `BTgymDataFeedServer`). The master's `get_trial_message()` method [btgym/server.py:414-435]() responds with the currently loaded trial sample.

Sources: [btgym/server.py:414-435](), [btgym/server.py:587-597]()

---

## Environment Variants

Three environment classes are exported from `btgym/envs/` [btgym/__init__.py:29-31]():

| Class | File | Action space type |
|---|---|---|
| `BTgymEnv` | `btgym/envs/base.py` | Configurable (default discrete) |
| `MultiDiscreteEnv` | `btgym/envs/multidiscrete.py` | Multi-discrete (multiple assets, each with discrete actions) |
| `PortfolioEnv` | `btgym/envs/portfolio.py` | Continuous portfolio weights |

All three share the same `BTgymServer` / `_BTgymAnalyzer` backend. The differences are in how actions are encoded before being sent to the server and how the strategy interprets them. See [Action and Observation Spaces](#2.3) for details.

---

