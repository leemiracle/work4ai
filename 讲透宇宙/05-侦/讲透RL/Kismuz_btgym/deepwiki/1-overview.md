<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [btgym/__init__.py](btgym/__init__.py)
- [btgym/envs/__init__.py](btgym/envs/__init__.py)
- [docs/.doctrees/btgym.algorithms.doctree](docs/.doctrees/btgym.algorithms.doctree)
- [docs/.doctrees/environment.pickle](docs/.doctrees/environment.pickle)
- [docs/btgym.algorithms.html](docs/btgym.algorithms.html)
- [docs/genindex.html](docs/genindex.html)
- [docs/objects.inv](docs/objects.inv)
- [docs/searchindex.js](docs/searchindex.js)
- [examples/README.md](examples/README.md)
- [examples/img/2017-02-08 16-52-45.JPG](examples/img/2017-02-08 16-52-45.JPG)
- [setup.py](setup.py)

</details>



This page introduces BTgym: what it is, its purpose, its major subsystems, and how they are connected. It is the starting point for understanding the codebase as a whole.

For installation steps, see [Installation and Setup](#1.1). For the Docker container, see [Docker Environment](#1.2). For worked examples, see [Example Notebooks](#1.3).

---

## What BTgym Is

BTgym is a Python framework for running reinforcement learning experiments in algorithmic trading environments. It wraps [Backtrader](http://github.com/mementum/backtrader) (a backtesting engine) with the [OpenAI Gym](http://github.com/openai/gym) interface, so that any RL algorithm that works with Gym can be applied to historical price data.

> **Disclaimer:** This is a research-grade codebase. It is not a ready-made trading system or a guaranteed-to-converge RL solution. Setting up meaningful experiments requires programming experience and background in RL theory.

The package is registered as a Gym environment at ID `backtrader-v0000` and exports its primary classes from `btgym/__init__.py` [btgym/__init__.py:20-36]().

---

## Problem Formulations

BTgym models trading as a discrete-time, finite-horizon, partially observable Markov decision process. Two action-space variants are supported:

| Variant | Action per Asset | Class |
|---|---|---|
| **Discrete** | `{0: hold, 1: buy, 2: sell, 3: close}` | `MultiDiscreteEnv` |
| **Continuous (portfolio)** | `a[i] ∈ [0,1]`, `Σa[i] = 1` | `PortfolioEnv` |

In both cases:
- The agent receives a multi-modal observation (time-embedded price and feature tensors) at each step.
- The episode terminates on drawdown breach or max duration.
- Transaction costs are modelled as broker commission.
- Short selling is allowed in the discrete setup; not in the continuous setup.

---

## Major Subsystems

The codebase is organized into six major subsystems:

**System-to-Module Map**

```mermaid
graph TD
    ENV["Environment System"]
    DATA["Data Feed System"]
    STRAT["Strategy System"]
    ALGO["Algorithms"]
    RENDER["Rendering & Monitoring"]
    RESEARCH["Research Components"]

    ENV -->|"uses"| DATA
    ENV -->|"runs"| STRAT
    ALGO -->|"wraps"| ENV
    STRAT -->|"produces observations for"| ENV
    ENV -->|"feeds frames to"| RENDER
    ALGO -->|"logs to"| RENDER
    RESEARCH -->|"extends"| ALGO
    RESEARCH -->|"extends"| DATA
    RESEARCH -->|"extends"| STRAT
```

Sources: `btgym/__init__.py`, `README.md`

| Subsystem | Key Classes | Package |
|---|---|---|
| Environment | `BTgymEnv`, `BTgymServer`, `DictSpace`, `ActionDictSpace` | `btgym/envs/`, `btgym/server.py`, `btgym/spaces.py` |
| Data Feed | `BTgymBaseData`, `BTgymDataFeedServer`, `BTgymMultiData` | `btgym/datafeed/`, `btgym/dataserver.py` |
| Strategy | `BTgymBaseStrategy`, `Reward`, `Position`, `NormPnL` | `btgym/strategy/` |
| Algorithms | `BaseAAC`, `A3C`, `PPO`, `Unreal`, `Launcher`, `Worker` | `btgym/algorithms/` |
| Rendering | `BTgymRendering`, `BTgymMonitor`, `Tensorboard` | `btgym/rendering/`, `btgym/monitor/` |
| Research | `GuidedAAC`, `AMLDG`, model-based components | `btgym/research/` |

Sources: `btgym/__init__.py`, `setup.py`, `docs/searchindex.js`

---

## Multi-Process Architecture

BTgym runs as three cooperating OS processes. This design allows multiple environment instances to share a single data source (critical for asynchronous RL training like A3C).

**Process Architecture and ZMQ Communication**

```mermaid
graph LR
    subgraph "Caller Process (RL Agent / Notebook)"
        BTgymEnv["BTgymEnv\nbtgym/envs/base.py"]
        Launcher["Launcher + Worker\nbtgym/algorithms/worker.py"]
    end

    subgraph "BTgymServer Process"
        BTgymServer["BTgymServer\nbtgym/server.py"]
        Cerebro["bt.Cerebro"]
        BTgymAnalyzer["_BTgymAnalyzer"]
        BTgymBaseStrategy["BTgymBaseStrategy\nbtgym/strategy/base.py"]
    end

    subgraph "BTgymDataFeedServer Process"
        BTgymDataFeedServer["BTgymDataFeedServer\nbtgym/dataserver.py"]
        DataHierarchy["BTgymBaseData\nDomain / Trial / Episode"]
    end

    BTgymEnv <-->|"ZMQ REQ/REP\nreset / step / render / close"| BTgymServer
    BTgymServer --> Cerebro
    Cerebro --> BTgymAnalyzer
    BTgymAnalyzer <--> BTgymBaseStrategy
    BTgymServer <-->|"ZMQ REQ/REP\n_get_data / _get_info"| BTgymDataFeedServer
    BTgymDataFeedServer --> DataHierarchy
    Launcher -->|"spawns multiple"| BTgymEnv
```

Sources: `btgym/server.py`, `btgym/dataserver.py`, `btgym/envs/base.py`, `README.md`

### Process Roles

| Process | Class | Responsibility |
|---|---|---|
| **Caller** | `BTgymEnv` | Implements `gym.Env`. Sends commands to `BTgymServer` via ZMQ. Spawns and owns the server process. |
| **BTgymServer** | `BTgymServer` | Runs `bt.Cerebro` with `BTgymBaseStrategy`. Receives actions, advances the simulation, returns observations and rewards. |
| **DataFeedServer** | `BTgymDataFeedServer` | Manages data sampling (Domain → Trial → Episode hierarchy). Serves data to one or many `BTgymServer` workers. |

A `BTgymEnv` marked as `data_master=True` also owns and manages the lifecycle of the `BTgymDataFeedServer`. Other environments (workers) connect to that shared server without starting their own.

---

## Episode Lifecycle

Each RL episode follows this sequence:

```mermaid
sequenceDiagram
    participant Agent
    participant BTgymEnv
    participant BTgymServer
    participant BTgymDataFeedServer

    Agent->>BTgymEnv: "env.reset()"
    BTgymEnv->>BTgymDataFeedServer: "_get_data (sample episode)"
    BTgymDataFeedServer-->>BTgymServer: "broadcast episode data"
    BTgymServer-->>BTgymEnv: "initial observation"
    BTgymEnv-->>Agent: "observation"

    loop "Episode Steps"
        Agent->>BTgymEnv: "env.step(action)"
        BTgymEnv->>BTgymServer: "action via ZMQ"
        BTgymServer->>BTgymServer: "bt.Cerebro advances one bar"
        BTgymServer-->>BTgymEnv: "observation, reward, done, info"
        BTgymEnv-->>Agent: "observation, reward, done, info"
    end

    Agent->>BTgymEnv: "env.close()"
    BTgymEnv->>BTgymServer: "_stop"
```

Sources: `btgym/envs/base.py`, `btgym/server.py`, `README.md`

---

## Data Sampling Strategies

BTgym supports three modes for selecting time windows for each episode, all implemented within `btgym/datafeed/`:

| Mode | Description | Class |
|---|---|---|
| **Random** | Samples a random contiguous window from the training subset each episode. Most data-efficient. | `BTgymRandomDataDomain` |
| **Sequential** | Feeds the full dataset in order, episode by episode. Most realistic, least efficient. | `BTgymSequentialDataDomain` |
| **Sliding window** | Samples randomly from a short window that slides from oldest to newest data. Reduces overfitting vs. pure random. | `BTgymCasualDataDomain` |

The data hierarchy (Domain → Trial → Episode) is described in detail in [Data Hierarchy: Dataset, Domain, Trial, Episode](#3.1).

---

## Algorithms Package

The `btgym/algorithms/` package contains distributed RL algorithms built on top of the `BaseAAC` class:

| Class | Description |
|---|---|
| `BaseAAC` | Core advantage actor-critic training loop with on-policy, off-policy, and auxiliary task support |
| `A3C` | Asynchronous Advantage Actor-Critic (extends `BaseAAC`) |
| `PPO` | Proximal Policy Optimization (extends `BaseAAC`) |
| `Unreal` | UNREAL auxiliary task framework (extends `BaseAAC`) |
| `Launcher` | Configures the distributed TensorFlow cluster and spawns workers |
| `Worker` | Per-process wrapper that runs policy gradient training |

The policy networks (`BaseAacPolicy`, `StackedLstmPolicy`) process multi-modal `DictSpace` observations through convolutional encoders and LSTM layers. See [Algorithms](#5) and [BaseAAC Framework](#5.1) for detail.

---

## Key Dependencies

| Library | Role |
|---|---|
| `backtrader` | Backtesting engine; provides `bt.Cerebro`, `bt.Strategy`, data feeds |
| `gym` | Defines the `gym.Env` interface that `BTgymEnv` implements |
| `pyzmq` | Inter-process communication between `BTgymEnv`, `BTgymServer`, and `BTgymDataFeedServer` |
| `tensorflow >=1.5, <2` | Neural network definitions and training in `btgym/algorithms/` |
| `matplotlib ==2.0.2` | Episode and state rendering (exact version required) |
| `pandas` | CSV data loading in `BTgymBaseData` |
| `logbook` | Logging throughout the package |

Sources: `setup.py:54-68`()

---

