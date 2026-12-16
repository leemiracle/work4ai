# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page covers the steps required to install BTgym from source, the Python and library version requirements declared in `setup.py`, and known compatibility issues. For information about running BTgym inside a Docker container, see [Docker Environment](#1.2). For a tour of the included example notebooks, see [Example Notebooks](#1.3).

---

## Prerequisites

| Requirement | Constraint | Notes |
|---|---|---|
| Python | `>= 3` (3.5 / 3.6 tested) | Not tested below 3.5 |
| TensorFlow | `>= 1.5, < 2` | TF 2.x is not supported |
| Matplotlib | `<= 2.0.2` | Version 2.1+ causes rendering failures |
| `lsof` OS utility | Must be present on the system | May not be installed by default on some Linux distributions |
| OS | Linux or macOS | Windows support is partial and not fully working |

Sources: [setup.py:54-68](), [README.md:77-84](), [README.md:170-184]()

---

## Installation Steps

BTgym is installed directly from its Git repository using pip's editable mode.

**Clone the repository:**

```
git clone https://github.com/Kismuz/btgym.git
cd btgym
```

**Install the package and all dependencies:**

```
pip install -e .
```

**To update to the latest version:**

```
cd btgym
git pull
pip install --upgrade -e .
```

The `setup.py` `install_requires` list specifies all Python dependencies. They are installed automatically by pip.

Sources: [README.md:58-75](), [setup.py:54-68]()

---

## Python Dependencies

The following packages are declared in `setup.py` [setup.py:54-68]() and installed automatically:

| Package | Declared Constraint | Role in BTgym |
|---|---|---|
| `tensorflow` | `>=1.5, <2` | Neural network training (algorithms package) |
| `opencv-python` | any | Image processing for rendering |
| `gym[atari]` | any | OpenAI Gym interface and Atari environments |
| `backtrader` | any | Backtesting engine |
| `pyzmq` | any | ZMQ inter-process communication |
| `matplotlib` | `<=2.0.2` | Plotting and rendering |
| `pillow` | any | Image rendering output |
| `numpy` | any | Array operations |
| `scipy` | any | Scientific computing (synthetic data, models) |
| `pandas` | any | Data manipulation and CSV loading |
| `ipython` | any | Notebook integration |
| `psutil` | any | Process and port management |
| `logbook` | any | Logging (replaces standard `logging`) |

Sources: [setup.py:54-68]()

---

## Dependency and Module Structure

The diagram below maps the major BTgym subsystems to the installed packages they depend on most directly.

**Dependency graph: BTgym subsystems → Python packages**

```mermaid
graph TD
  A["btgym.envs\n(BTgymEnv, BTgymServer)"] --> B["backtrader"]
  A --> C["pyzmq"]
  A --> D["logbook"]
  E["btgym.datafeed\n(BTgymBaseData, BTgymDataDomain)"] --> F["pandas"]
  E --> G["numpy"]
  E --> H["scipy"]
  I["btgym.algorithms\n(BaseAAC, A3C, PPO, Unreal)"] --> J["tensorflow >= 1.5, < 2"]
  I --> G
  K["btgym.rendering\n(BTgymRendering)"] --> L["matplotlib <= 2.0.2"]
  K --> M["pillow"]
  K --> N["opencv-python"]
  A --> O["psutil"]
  I --> P["gym[atari]"]
```

Sources: [setup.py:54-68]()

---

## Package Registration

The `setup.py` explicitly excludes `btgym.research` from the installed package list due to syntax errors in that sub-package:

```python
packages = list(filter(lambda p: not p.startswith('btgym.research'), packages))
```

[setup.py:23]()

This means `btgym.research` components (meta-learning, model-based research) must be used directly from the cloned source tree and are not registered as an installed package.

Sources: [setup.py:22-23]()

---

## Known Compatibility Issues

| Issue | Detail |
|---|---|
| Matplotlib version | Must be exactly `2.0.2`. Version 2.1 causes failures. Downgrade with: `pip install matplotlib==2.0.2` |
| Matplotlib backend warning | Importing `pyplot` with `%matplotlib inline` before importing `btgym` causes a backend conflict. Always import `backtrader` and `btgym` first. |
| `lsof` not found | Some Linux distributions do not include `lsof` by default. Install via package manager (e.g. `apt install lsof`). |
| Python < 3.5 | Not tested; likely to fail. |
| Windows | Partially functional; known issues with process management and ZMQ sockets. Not fully supported. |
| TensorFlow 2.x | Not supported. Pin to `>=1.5,<2`. |

Sources: [README.md:170-184](), [README.md:77-84](), [setup.py:54-56]()

---

## Verifying the Installation

After installation, you can verify the environment is working by constructing a minimal `BTgymEnv` instance. This requires a CSV data file (a sample is included in `examples/data/`):

```python
from btgym import BTgymEnv

MyEnvironment = BTgymEnv(filename='../examples/data/DAT_ASCII_EURUSD_M1_2016.csv')
```

Successful instantiation spawns a `BTgymServer` subprocess and a data server subprocess. If there are ZMQ port conflicts or missing `lsof`, errors will surface here. For a more detailed explanation of the environment system, see [Environment System](#2).

Sources: [README.md:86-110]()

---

## Installation Flow Summary

**Installation sequence and what each step produces**

```mermaid
flowchart TD
  step1["git clone\nhttps://github.com/Kismuz/btgym.git"] --> step2["cd btgym"]
  step2 --> step3["pip install -e ."]
  step3 --> dep1["Installs: tensorflow, backtrader,\npyzmq, gym, pandas, numpy,\nscipy, matplotlib==2.0.2,\npillow, opencv-python, logbook, psutil"]
  step3 --> dep2["Registers btgym package\n(excludes btgym.research)"]
  dep1 --> verify["from btgym import BTgymEnv\nBTgymEnv(filename='...')"]
  dep2 --> verify
  verify --> ok["BTgymServer subprocess started\nData server subprocess started\nEnvironment ready"]
```

Sources: [README.md:58-84](), [setup.py:22-72]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/cpu/Dockerfile](docker/cpu/Dockerfile)
- [docker/cpu/README.md](docker/cpu/README.md)
- [docker/cpu/conf.d/chromium.conf](docker/cpu/conf.d/chromium.conf)
- [docker/cpu/conf.d/fluxbox.conf](docker/cpu/conf.d/fluxbox.conf)
- [docker/cpu/conf.d/websockify.conf](docker/cpu/conf.d/websockify.conf)
- [docker/cpu/conf.d/x11vnc.conf](docker/cpu/conf.d/x11vnc.conf)
- [docker/cpu/conf.d/xterm.conf](docker/cpu/conf.d/xterm.conf)
- [docker/cpu/conf.d/xvfb.conf](docker/cpu/conf.d/xvfb.conf)
- [docker/cpu/docker-compose.yml](docker/cpu/docker-compose.yml)
- [docker/cpu/entrypoint.sh](docker/cpu/entrypoint.sh)

</details>



This page covers how to build and run the BTgym CPU Docker container, what services it provides, how ports are mapped, and how the process lifecycle is managed by `supervisord`. For installation outside Docker (native Python dependencies), see [Installation and Setup](#1.1).

---

## Purpose

The Docker image at `docker/cpu/` packages BTgym and all its dependencies into a self-contained environment. On startup it provides three user-facing services:

| Service | URL | Port |
|---|---|---|
| Jupyter Notebook | `http://127.0.0.1:8888` | 8888 |
| noVNC web desktop | `http://127.0.0.1:8080/vnc.html` | 8080 |
| TensorBoard | `http://127.0.0.1:6006` | 6006 |

---

## Building and Running

**Build the image** (from `docker/cpu/`):

```sh
sudo docker image build -t btgym .
```

**Run the container**:

```sh
docker container run -p 8080:8080 -p 6006:6006 -p 8888:8888 btgym
```

**Mount a local directory** (optional):

```sh
docker container run -p 8080:8080 -p 6006:6006 -p 8888:8888 \
  -v /local_dir:/container_dir btgym
```

**Use a local copy of BTgym instead of the auto-cloned one**: comment out the `git clone` line in [docker/cpu/entrypoint.sh:18]().

Sources: [docker/cpu/README.md:1-28]()

---

## Base Image and Installed Packages

The `Dockerfile` is based on `debian:stretch` ([docker/cpu/Dockerfile:1]()).

**System packages installed** ([docker/cpu/Dockerfile:4-26]()):

| Package | Role |
|---|---|
| `supervisor` | Process manager |
| `xvfb` | Virtual framebuffer (headless X11) |
| `x11vnc` | VNC server attached to Xvfb |
| `novnc`, `websockify` | Browser-accessible VNC client |
| `fluxbox` | Lightweight window manager |
| `xterm` | Terminal inside the desktop |
| `chromium` | Opens Jupyter auth page on startup |
| `git` | Repository cloning |
| `python3`, `python3-pip`, `python3-tk` | Python runtime |

**Python packages installed** ([docker/cpu/Dockerfile:28]()):

| Package | Pinned Version |
|---|---|
| `tensorflow` | 1.12.0 |
| `gym` | 0.10.11 |
| `backtrader` | 1.9.74.123 |
| `pyzmq` | 17.1.2 |
| `numpy` | 1.16.4 |
| `scipy` | 1.3.0 |
| `pandas` | 0.23.4 |
| `matplotlib` | 2.0.2 |
| `opencv-python` | 3.4.4.19 |
| `ipython` | 7.2.0 |
| `psutil` | 5.4.8 |
| `logbook` | 1.4.1 |
| `jupyter`, `jupyter_http_over_ws` | ≥0.0.1a3 |

Sources: [docker/cpu/Dockerfile:1-43]()

---

## Startup Sequence

`entrypoint.sh` is the container's `CMD` ([docker/cpu/Dockerfile:42]()). It runs the following steps in order:

**Startup sequence (`entrypoint.sh`):**

```
1. Conditionally remove fluxbox.conf / xterm.conf based on env vars
2. git clone https://github.com/Kismuz/btgym.git /workspace  (background)
3. x11vnc -storepasswd "btgym" /app/x11vnc.pass              (background)
4. jupyter serverextension enable --py jupyter_http_over_ws   (background)
5. tensorboard --logdir=/workspace/btgym/logdir               (background)
6. jupyter notebook --notebook-dir=/workspace/ --ip 0.0.0.0   (background)
7. supervisord -c /app/supervisord.conf                        (foreground)
```

Steps 2–6 are backgrounded with `&`. `supervisord` is the foreground process that keeps the container alive and manages the remaining system services.

Sources: [docker/cpu/entrypoint.sh:1-23]()

---

## Process Architecture

**Process tree inside the container:**

```mermaid
graph TD
  entrypoint["entrypoint.sh"]
  supervisord["supervisord\n(/app/supervisord.conf)"]
  jupyter["jupyter notebook\n(port 8888)"]
  tensorboard["tensorboard\n(--logdir /workspace/btgym/logdir)"]
  gitclone["git clone btgym\n(/workspace)"]

  subgraph "supervisord-managed"
    xvfb["[xvfb]\nXvfb :0 1800x900x24"]
    fluxbox["[fluxbox]\nwindow manager"]
    xterm["[xterm]\nterminal"]
    x11vnc["[x11vnc]\nVNC server :5900"]
    websockify["[websockify]\nport 8080 -> :5900"]
    chromium["[chromium]\nopens Jupyter auth"]
  end

  entrypoint --> gitclone
  entrypoint --> jupyter
  entrypoint --> tensorboard
  entrypoint --> supervisord
  supervisord --> xvfb
  supervisord --> fluxbox
  supervisord --> xterm
  supervisord --> x11vnc
  supervisord --> websockify
  supervisord --> chromium
```

Sources: [docker/cpu/entrypoint.sh:1-23](), [docker/cpu/conf.d/xvfb.conf:1-3](), [docker/cpu/conf.d/fluxbox.conf:1-3](), [docker/cpu/conf.d/xterm.conf:1-3](), [docker/cpu/conf.d/x11vnc.conf:1-3](), [docker/cpu/conf.d/websockify.conf:1-3](), [docker/cpu/conf.d/chromium.conf:1-3]()

---

## supervisord-Managed Programs

Each file in `docker/cpu/conf.d/` defines a `[program:...]` block loaded by `supervisord`. All programs have `autorestart=true`.

| Config file | Program name | Command |
|---|---|---|
| `xvfb.conf` | `xvfb` | `Xvfb :0 -screen 0 1800x900x24 -listen tcp -ac` |
| `fluxbox.conf` | `fluxbox` | `fluxbox` |
| `xterm.conf` | `xterm` | `xterm` |
| `x11vnc.conf` | `x11vnc` | `x11vnc -forever -shared -rfbauth /app/x11vnc.pass` |
| `websockify.conf` | `websockify` | `websockify --web /usr/share/novnc 8080 localhost:5900` |
| `chromium.conf` | `chromium` | `chromium --no-sandbox file:///root/.local/share/jupyter/runtime/` |

`fluxbox` and `xterm` can be disabled at runtime by setting the environment variables `RUN_FLUXBOX=no` or `RUN_XTERM=no` respectively. The entrypoint removes the corresponding `.conf` files before starting `supervisord` ([docker/cpu/entrypoint.sh:4-17]()).

Sources: [docker/cpu/conf.d/xvfb.conf:1-3](), [docker/cpu/conf.d/fluxbox.conf:1-3](), [docker/cpu/conf.d/xterm.conf:1-3](), [docker/cpu/conf.d/x11vnc.conf:1-3](), [docker/cpu/conf.d/websockify.conf:1-3](), [docker/cpu/conf.d/chromium.conf:1-3](), [docker/cpu/entrypoint.sh:4-17]()

---

## Port and Service Map

**How the noVNC desktop chain works:**

```mermaid
flowchart LR
  browser["Browser\nhttp://host:8080/vnc.html"]
  websockify["websockify\n(container :8080)"]
  x11vnc["x11vnc\n(container :5900)"]
  xvfb["Xvfb\n(display :0)"]
  fluxbox["fluxbox\n+ xterm"]

  browser -->|"WebSocket"| websockify
  websockify -->|"RFB/VNC"| x11vnc
  x11vnc -->|"X11"| xvfb
  xvfb --- fluxbox
```

```mermaid
flowchart LR
  hostjup["Host :8888"]
  hostvnc["Host :8080"]
  hosttb["Host :6006"]

  contjup["Jupyter Notebook\n(container :8888)"]
  contws["websockify\n(container :8080)"]
  conttb["TensorBoard\n(container :6006)"]

  hostjup -->|"HTTP"| contjup
  hostvnc -->|"WebSocket"| contws
  hosttb -->|"HTTP"| conttb
```

> **Note:** The `Dockerfile` `EXPOSE` directive lists ports `8888 8080 6007` ([docker/cpu/Dockerfile:43]()), but TensorBoard defaults to port `6006` and the README documents `-p 6006:6006` ([docker/cpu/README.md:7]()). The `6007` in `EXPOSE` appears to be a documentation inconsistency.

Sources: [docker/cpu/README.md:7-12](), [docker/cpu/conf.d/websockify.conf:1-3](), [docker/cpu/Dockerfile:43]()

---

## Environment Variables

The following environment variables are set in the `Dockerfile` and can be overridden at `docker run` time:

| Variable | Default | Effect |
|---|---|---|
| `DISPLAY` | `:0.0` | X11 display used by all GUI processes |
| `DISPLAY_WIDTH` | `1800` | Xvfb framebuffer width (pixels) |
| `DISPLAY_HEIGHT` | `900` | Xvfb framebuffer height (pixels) |
| `RUN_FLUXBOX` | `yes` | Set to `no` to skip the window manager |
| `RUN_XTERM` | `yes` | Set to `no` to skip the terminal |
| `LANG` / `LC_ALL` | `en_US.UTF-8` / `C.UTF-8` | Locale settings |

Sources: [docker/cpu/Dockerfile:31-40](), [docker/cpu/entrypoint.sh:4-17](), [docker/cpu/conf.d/xvfb.conf:1-3]()

---

## VNC Password

The VNC password is hardcoded to `btgym` and written to `/app/x11vnc.pass` during startup ([docker/cpu/entrypoint.sh:19]()). The file is made world-readable (`chmod a+r`) so `x11vnc` can access it ([docker/cpu/conf.d/x11vnc.conf:2]()). Change this before deploying to any network-accessible host.

---

## Google Colab Integration

Jupyter is started with `--NotebookApp.allow_origin='https://colab.research.google.com'` ([docker/cpu/entrypoint.sh:22]()) and the `jupyter_http_over_ws` server extension is enabled ([docker/cpu/entrypoint.sh:20]()). This allows Google Colab to connect to the containerized Jupyter kernel over HTTP.

Sources: [docker/cpu/entrypoint.sh:20-22](), [docker/cpu/README.md:22]()

---

# Page: Example Notebooks

# Example Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [btgym/__init__.py](btgym/__init__.py)
- [btgym/envs/__init__.py](btgym/envs/__init__.py)
- [btgym/rendering/__init__.py](btgym/rendering/__init__.py)
- [btgym/rendering/plotter.py](btgym/rendering/plotter.py)
- [btgym/rendering/renderer.py](btgym/rendering/renderer.py)
- [examples/README.md](examples/README.md)
- [examples/img/2017-02-08 16-52-45.JPG](examples/img/2017-02-08 16-52-45.JPG)
- [examples/rendering_howto.ipynb](examples/rendering_howto.ipynb)
- [examples/setting_up_environment_basic.ipynb](examples/setting_up_environment_basic.ipynb)
- [examples/setting_up_environment_full.ipynb](examples/setting_up_environment_full.ipynb)
- [setup.py](setup.py)

</details>



This page surveys the Jupyter notebooks in the `examples/` directory, describes what each one demonstrates, and recommends a progression for working through them. The notebooks are purely illustrative; they do not define production code. For documentation of the underlying systems these notebooks exercise, see the relevant wiki sections: environment configuration ([2](#2)), data feeds ([3](#3)), strategies ([4](#4)), and algorithms ([5](#5)).

---

## Overview

The `examples/` directory contains notebooks organized roughly from introductory to research-level. They serve as the primary hands-on documentation for BTgym. All notebooks assume a working installation (see [1.1](#1.1)) and, for async training notebooks, the Docker environment described in [1.2](#1.2).

The sample data file referenced by most basic notebooks is:

```
examples/data/DAT_ASCII_EURUSD_M1_2016.csv
```

This is a one-year, one-minute bar dataset for EUR/USD from HistData.com, used by default in most environment examples.

---

## Notebook Inventory

| Notebook | Path | Topic Area |
|---|---|---|
| Very basic setup | `examples/very_basic_env_setup.ipynb` | Environment basics |
| Setting up environment [basic] | `examples/setting_up_environment_basic.ipynb` | Environment configuration |
| Setting up environment [full] | `examples/setting_up_environment_full.ipynb` | Custom strategy & Cerebro |
| Rendering howto | `examples/rendering_howto.ipynb` | Visualization |
| New Datafeed API | `examples/data_domain_api_intro.ipynb` | Data sampling hierarchy |
| Observation state preprocessing | `examples/state_signal_scaling.ipynb` | Signal scaling |
| BTgym async training setup | `examples/async_btgym_workers.ipynb` | Async multi-worker setup |
| A3C Stacked LSTM | `examples/unreal_stacked_lstm_strat_4_11.ipynb` | UNREAL/Stacked LSTM agent |
| Guided A3C | `examples/guided_a3c.ipynb` | Expert-guided policy search |
| Model-based stat arb | `examples/model_based_stat_arb/` | Research: model-based RL |

Sources: [examples/README.md](), [README.md]()

---

## Recommended Learning Progression

**Progression diagram: notebooks to code entities**

```mermaid
flowchart TD
    A["very_basic_env_setup.ipynb"] --> B["setting_up_environment_basic.ipynb"]
    B --> C["setting_up_environment_full.ipynb"]
    C --> D["rendering_howto.ipynb"]
    C --> E["data_domain_api_intro.ipynb"]
    D --> F["async_btgym_workers.ipynb"]
    E --> F
    F --> G["unreal_stacked_lstm_strat_4_11.ipynb"]
    G --> H["guided_a3c.ipynb"]
    H --> I["model_based_stat_arb/"]

    A -.->|"BTgymEnv"| A
    B -.->|"BTgymEnv kwargs"| B
    C -.->|"BTgymBaseStrategy\nBTgymDataset\nbt.Cerebro"| C
    D -.->|"BTgymRendering\nrender modes"| D
    E -.->|"BTgymRandomDataDomain\nBTgymSequentialDataDomain"| E
    F -.->|"BTgymDataFeedServer\nLauncher"| F
    G -.->|"StackedLstmPolicy\nBaseAAC"| G
    H -.->|"GuidedAAC"| H
    I -.->|"OUpAAC\nBivariateTSModel"| I
```

Sources: [examples/README.md](), [README.md]()

---

## Notebook Descriptions

### 1. Very Basic Setup
**File:** `examples/very_basic_env_setup.ipynb`

The recommended first notebook. Creates a `BTgymEnv` instance with the minimum required argument (`filename`) and runs a random agent for a small number of steps. Demonstrates the basic episode loop:

```
env.reset() → env.step(action) → env.render() → env.close()
```

Covers: server auto-start on first `reset()` call, the structure of the `(obs, reward, done, info)` tuple, and `get_stat()`.

---

### 2. Setting Up Environment [Basic]
**File:** `examples/setting_up_environment_basic.ipynb`

Covers the full set of keyword arguments that can be passed directly to `BTgymEnv` without subclassing anything. Demonstrates the `under_the_hood()` utility pattern for inspecting `env.params`.

**Key parameter groups shown:**

| Group | Example kwargs |
|---|---|
| Dataset / episode | `start_weekdays`, `episode_duration`, `start_00`, `time_gap` |
| Broker | `start_cash`, `broker_commission`, `fixed_stake`, `drawdown_call` |
| RL / observation | `state_shape`, `skip_frame`, `portfolio_actions` |
| Network | `port`, `data_port` |
| Rendering | `render_size_human`, `render_dpi`, `render_plotstyle` |

Also shows OpenAI Gym registration via `gym.envs.register` and `gym.make()`.

Sources: [examples/setting_up_environment_basic.ipynb]()

---

### 3. Setting Up Environment [Full]
**File:** `examples/setting_up_environment_full.ipynb`

Covers three levels of `BTgymEnv` configuration:

**Configuration levels diagram:**

```mermaid
flowchart LR
    L1["Level 1: kwargs only\n(BTgymEnv kwargs)"] --> L2["Level 2: custom strategy\n(BTgymBaseStrategy subclass\n+ BTgymDataset)"]
    L2 --> L3["Level 3: full throttle\n(bt.Cerebro + addstrategy\n+ BTgymDataset)"]
```

- **Level 1 (Light):** Pass kwargs to `BTgymEnv` directly, as in the basic notebook.
- **Level 2 (3/4):** Subclass `BTgymBaseStrategy` and override `get_state()` and `get_reward()`. Pass via the `strategy` kwarg. Optionally instantiate `BTgymDataset` and pass via the `dataset` kwarg.
- **Level 3 (Full throttle):** Create a `bt.Cerebro` instance, call `addstrategy()`, configure broker via `MyCerebro.broker.setcash()` / `setcommission()`, add analyzers and sizers, then pass the configured cerebro to `BTgymEnv` via the `engine` kwarg.

The notebook also documents the **kwargs override hierarchy**: when `engine` is provided, strategy-related kwargs are ignored; when `dataset` is provided, dataset-related kwargs are ignored.

The example `MyStrategy` subclass overrides `get_price_gradients_state()` (following the `get_[modality]_state` naming convention) and `get_reward()`.

Sources: [examples/setting_up_environment_full.ipynb]()

---

### 4. Rendering Howto
**File:** `examples/rendering_howto.ipynb`

Demonstrates all three render modes and how to display them in a Jupyter notebook using PIL/IPython. The core pattern:

```python
rgb_array = env.render(mode)           # returns numpy array (H, W, 3)
Display.display(Image.fromarray(rgb_array))
```

**Render modes and what they show:**

| Mode | Content | Updated |
|---|---|---|
| `human` | OHLC price lines with info box | Each step |
| `raw` / custom state key | Featurized agent observation (image or line plot) | Each step |
| `episode` | Full backtrader `Cerebro.plot()` summary | End of episode |

The notebook covers:
- `render_state_as_image` toggle (image vs. line plot for agent state)
- `render_size_human`, `render_size_state`, `render_size_episode` sizing kwargs
- The fact that initial renderings before `reset()` return random noise placeholder arrays

Internally, episode rendering is handled by `DrawCerebro`, which runs Backtrader's `Cerebro.plot()` in a subprocess to avoid matplotlib memory leaks, communicating back through a `multiprocessing.Pipe`.

Sources: [examples/rendering_howto.ipynb](), [btgym/rendering/renderer.py:432-463](), [btgym/rendering/plotter.py:48-91]()

---

### 5. New Datafeed API
**File:** `examples/data_domain_api_intro.ipynb`

Introduces the three-tier data abstraction: `Domain → Trial → Episode`. This is prerequisite knowledge for understanding how BTgym avoids data leakage in train/test splits and how it supports meta-learning workflows.

Topics covered:
- `BTgymRandomDataDomain` (random sampling)
- `BTgymSequentialDataDomain` (sequential / sliding-window)
- `DataSampleConfig` and `EnvResetConfig` for controlling sampling behavior per `reset()` call
- The `global_timestamp` mechanism shared across workers

For full documentation of these classes, see [3.1](#3.1) and [3.2](#3.2).

Sources: [README.md:313-316](), [btgym/__init__.py:25-26]()

---

### 6. Observation State Preprocessing: Scaling
**File:** `examples/state_signal_scaling.ipynb`

Covers practical signal normalization for the `state_ext_scale` parameter and related preprocessing choices. Topics include:

- Scalar vs. vector `state_ext_scale`
- Standard-deviation normalization
- Tanh saturation effects on signal distributions
- Visual analysis of scaled signal quality

This notebook is relevant to strategy subclass design. See [4.3](#4.3) for the underlying documentation.

Sources: [examples/README.md:10-10](), [README.md:246-249]()

---

### 7. BTgym Setup for Asynchronous Training
**File:** `examples/async_btgym_workers.ipynb`

Demonstrates running multiple `BTgymEnv` instances concurrently as required for A3C-style algorithms. Covers:

- The `data_master=True` flag on one environment instance to designate it as the `BTgymDataFeedServer` owner
- Explicit `port` and `data_port` assignment to avoid conflicts
- Starting multiple worker environments that share the same data server process

**Multi-process communication diagram:**

```mermaid
flowchart LR
    DataServer["BTgymDataFeedServer\n(data_master env)"]
    W1["BTgymServer worker 1\n(BTgymEnv, port=5000)"]
    W2["BTgymServer worker 2\n(BTgymEnv, port=5001)"]
    W3["BTgymServer worker 3\n(BTgymEnv, port=5002)"]
    Agent["RL Agent\n(A3C workers)"]

    DataServer -->|"ZMQ data_port=4999"| W1
    DataServer -->|"ZMQ data_port=4999"| W2
    DataServer -->|"ZMQ data_port=4999"| W3
    Agent -->|"ZMQ"| W1
    Agent -->|"ZMQ"| W2
    Agent -->|"ZMQ"| W3
```

This is the prerequisite for the algorithm notebooks that follow. See [2.1](#2.1) for `BTgymEnv` and [3.2](#3.2) for `BTgymDataFeedServer`.

Sources: [examples/README.md:23-23](), [README.md:386-388]()

---

### 8. A3C Stacked LSTM
**File:** `examples/unreal_stacked_lstm_strat_4_11.ipynb`

Practical usage of the `StackedLstmPolicy` agent with the UNREAL algorithm variant. Demonstrates:

- Configuring `Launcher` with `cluster_spec` for distributed TensorFlow
- `save_secs` and `purge_previous` options for checkpoint management
- `episode_train_test_cycle` kwarg for alternating train and test episodes
- TensorBoard summary integration including action distribution, value function, and LSTM state renderings

Requires a running `BTgymDataFeedServer` (set up as in notebook 7). See [5](#5) and [5.5](#5.5) for algorithm documentation.

Sources: [README.md:319-323](), [README.md:237-239]()

---

### 9. Guided A3C
**File:** `examples/guided_a3c.ipynb`

Demonstrates the `GuidedAAC` framework for speeding up training using expert-provided action signals. Topics:

- Providing an expert policy alongside the RL policy
- `guided_lambda` annealing over `guided_decay_steps`
- TensorBoard visualizations: action distributions, value function, LSTM state

See [7.2.1](#7.2.1) for `GuidedAAC` documentation.

Sources: [examples/README.md:7-7](), [README.md:290-292]()

---

### 10. Model-Based Statistical Arbitrage
**Directory:** `examples/model_based_stat_arb/`

A collection of notebooks covering the research-grade model-based pairs trading framework. Includes an "Introduction to analytic data model" notebook added as of February 2019.

Topics span:
- `OUProcess` and `BivariateTSModel` for stochastic process modeling
- `SSA` (Singular Spectrum Analysis) for market data decomposition
- `PairSpreadStrategy_0` / `PairSpreadStrategy_1` for synthetic spread construction
- `OUpAAC` reinforcement learning framework

See [7.1](#7.1) and its subpages for detailed documentation.

Sources: [README.md:215-218](), [examples/README.md:4-4]()

---

## Summary Diagram: Notebooks to Code Entities

```mermaid
flowchart TD
    subgraph "Introductory"
        NB1["very_basic_env_setup.ipynb"]
        NB2["setting_up_environment_basic.ipynb"]
        NB3["setting_up_environment_full.ipynb"]
    end
    subgraph "Intermediate"
        NB4["rendering_howto.ipynb"]
        NB5["data_domain_api_intro.ipynb"]
        NB6["state_signal_scaling.ipynb"]
    end
    subgraph "Advanced"
        NB7["async_btgym_workers.ipynb"]
        NB8["unreal_stacked_lstm_strat_4_11.ipynb"]
        NB9["guided_a3c.ipynb"]
    end
    subgraph "Research"
        NB10["model_based_stat_arb/"]
    end

    NB1 -->|"uses"| BTgymEnv["BTgymEnv"]
    NB2 -->|"uses"| BTgymEnv
    NB3 -->|"uses"| BTgymBaseStrategy["BTgymBaseStrategy"]
    NB3 -->|"uses"| BTgymDataset["BTgymDataset"]
    NB3 -->|"uses"| Cerebro["bt.Cerebro"]
    NB4 -->|"uses"| BTgymRendering["BTgymRendering\nDrawCerebro"]
    NB5 -->|"uses"| DataDomain["BTgymRandomDataDomain\nBTgymSequentialDataDomain"]
    NB6 -->|"uses"| Strategy["BTgymBaseStrategy\nstate_ext_scale"]
    NB7 -->|"uses"| DataServer["BTgymDataFeedServer"]
    NB8 -->|"uses"| StackedLSTM["StackedLstmPolicy\nLauncher\nBaseAAC"]
    NB9 -->|"uses"| GuidedAAC["GuidedAAC"]
    NB10 -->|"uses"| OUpAAC["OUpAAC\nBivariateTSModel\nPairSpreadStrategy_0"]
```

Sources: [examples/README.md](), [btgym/__init__.py](), [README.md]()

---

# Page: Environment System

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

# Page: BTgymEnv: Gym Interface

# BTgymEnv: Gym Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [btgym/__init__.py](btgym/__init__.py)
- [btgym/envs/__init__.py](btgym/envs/__init__.py)
- [btgym/strategy/base.py](btgym/strategy/base.py)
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
- [examples/unreal_stacked_lstm_strat_4_11.ipynb](examples/unreal_stacked_lstm_strat_4_11.ipynb)

</details>



## Purpose and Scope

This page documents the `BTgymEnv` class — the OpenAI Gym-compatible interface that serves as the primary entry point for RL agents interacting with BTgym. It covers the constructor parameters, method behaviors, the `data_master` coordination flag, ZMQ-based communication with `BTgymServer`, and environment registration.

For details on the server process that `BTgymEnv` spawns and communicates with, see [BTgymServer: Backtrader Process](#2.2). For the action and observation space definitions, see [Action and Observation Spaces](#2.3). For the data pipeline that feeds episodes, see the [Data Feed System](#3).

---

## Class Overview

`BTgymEnv` is defined in [btgym/envs/base.py]() and extends `gym.Env`. It acts as a thin client: the actual Backtrader simulation runs in a separate `BTgymServer` process. `BTgymEnv` communicates with that server over ZMQ sockets, translating Gym API calls (`reset`, `step`, `render`, `close`) into control messages and data exchanges.

It is exported from the package root in [btgym/__init__.py:29-36]() and registered with Gym under the id `backtrader-v0000`.

```python
register(
    id='backtrader-v0000',
    entry_point='btgym.envs:BTgymEnv',
)
```

Two derived environment classes add specialized action-space handling:

| Class | Module | Purpose |
|---|---|---|
| `BTgymEnv` | `btgym/envs/base.py` | Base class; general-purpose |
| `MultiDiscreteEnv` | `btgym/envs/multidiscrete.py` | Multi-asset discrete action space |
| `PortfolioEnv` | `btgym/envs/portfolio.py` | Continuous portfolio allocation |

Sources: [btgym/__init__.py:29-36](), [btgym/envs/__init__.py:20-21]()

---

## Architecture

**Process and communication architecture**

```mermaid
graph TD
    Agent["RL Agent"]
    BTgymEnv["BTgymEnv\n(btgym/envs/base.py)"]
    ZMQ1["ZMQ socket\nport=5500 (default)"]
    BTgymServer["BTgymServer\n(btgym/server.py)"]
    Cerebro["bt.Cerebro\n+ BTgymBaseStrategy"]
    ZMQ2["ZMQ socket\ndata_port=4999 (default)"]
    DataServer["BTgymDataFeedServer\n(btgym/dataserver.py)"]
    Dataset["BTgymDataset /\nBTgymDataDomain"]

    Agent -->|"step(action)\nreset()\nrender()\nclose()"| BTgymEnv
    BTgymEnv <-->|"ZMQ REQ/REP"| ZMQ1
    ZMQ1 <-->|"_reset, _done\n_stop, _render\naction dict"| BTgymServer
    BTgymServer --> Cerebro
    BTgymServer <-->|"ZMQ"| ZMQ2
    ZMQ2 <-->|"_get_data\n_get_info"| DataServer
    DataServer --> Dataset
```

Sources: [docs/btgym.envs.html:192-311](), [btgym/__init__.py:24-36]()

---

## Constructor Parameters

`BTgymEnv.__init__` accepts all arguments as keyword arguments. The constructor applies a precedence-based merging logic for engine, strategy, and dataset configuration.

### Parameter Reference

| Parameter | Type | Default | Description |
|---|---|---|---|
| `filename` | `str` or `list` | `None` | Path(s) to CSV data file(s) |
| `**datafeed_args` | any | — | Passed through to the default datafeed class |
| `dataset` | `BTgymDataDomain` | `None` | Overrides `filename` and all datafeed kwargs |
| `strategy` | `BTgymBaseStrategy` subclass | `None` | Strategy class to add to `engine` |
| `engine` | `bt.Cerebro` | `None` | Fully configured Cerebro instance; overrides `strategy` and engine kwargs |
| `network_address` | `str` | `'tcp://127.0.0.1:'` | Address for BTgymServer ZMQ socket |
| `port` | `int` | `5500` | Port for BTgymEnv ↔ BTgymServer communication |
| `data_master` | `bool` | `True` | If `True`, this env controls the data server lifecycle |
| `data_network_address` | `str` | `'tcp://127.0.0.1:'` | Address for BTgymDataFeedServer |
| `data_port` | `int` | `4999` | Port for BTgymServer ↔ BTgymDataFeedServer communication |
| `connect_timeout` | `int` | `60` | Seconds to wait for server connection |
| `render_enabled` | `bool` | `True` | Enable/disable all rendering |
| `render_modes` | `list` | `['human', 'episode']` | Active render modes |
| `**render_args` | any | — | Passed through to `BTgymRendering` |
| `verbose` | `int` | `0` | Log verbosity: 0=WARNING, 1=INFO, 2=DEBUG |
| `log_level` | `int` or `None` | `None` | Logbook level; overrides `verbose` |
| `log` | `logbook.Logger` | `None` | External logger; overrides both above |
| `task` | `int` | `0` | Environment instance ID (used in distributed setups) |
| `random_seed` | `int` | `None` | NumPy random seed |

Sources: [docs/btgym.envs.html:199-231]()

### Kwarg Resolution Logic

When constructing the environment, kwargs are applied according to this precedence:

```mermaid
flowchart TD
    A["__init__ called"]
    B{"engine kwarg\nprovided?"}
    C["Use provided engine as-is\nIgnore strategy kwarg\nIgnore engine-related kwargs"]
    D["Use default engine\nApply engine-related kwargs"]
    E{"strategy kwarg\nprovided?"}
    F["Use provided strategy\nApply any strategy kwargs"]
    G["Use default strategy\nApply any strategy kwargs"]
    H{"dataset kwarg\nprovided?"}
    I["Use provided dataset\nIgnore datafeed kwargs"]
    J["Use default dataset\nApply datafeed kwargs"]
    K["Apply all other kwargs directly"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    D --> E
    E -->|"Yes"| F
    E -->|"No"| G
    H -->|"Yes"| I
    H -->|"No"| J
    A --> H
    A --> K
```

Sources: [docs/btgym.envs.html:232-263]()

---

## The `data_master` Flag

In a single-environment setup, one `BTgymEnv` instance both owns the `BTgymDataFeedServer` process and connects `BTgymServer` to it. In distributed training (e.g., A3C with multiple workers), each worker has its own `BTgymEnv`, but only **one** of them should own the data server.

| `data_master` value | Behavior |
|---|---|
| `True` (default) | This env spawns `BTgymDataFeedServer`, manages its lifecycle, shuts it down on `close()` |
| `False` | This env connects to an existing `BTgymDataFeedServer` at `data_network_address:data_port`; does not spawn or shut down the server |

In the `Launcher`-based distributed setup (see [Distributed Training](#5.5)), one worker is designated as data master and given `data_master=True` while all others use `data_master=False` with the same `data_port`.

Sources: [docs/btgym.envs.html:211-214](), [docs/_modules/btgym/envs/backtrader.html:229-236]()

---

## ZMQ Communication

`BTgymEnv` does not call into Backtrader directly. All interaction happens through ZMQ `REQ/REP` sockets using the `_comm_with_timeout` static method.

**`BTgymEnv._comm_with_timeout(socket, message)`**

- Sends `message` over the given `socket`
- Waits for a reply within the timeout configured via `zmq.RCVTIMEO` and `zmq.SNDTIMEO`
- Returns a dictionary with keys `status` (`'ok'` or error), `message` (the reply or `None`), and `time` (response latency)

Control messages sent to `BTgymServer` are drawn from the tuple:

```
ctrl_actions = ('_done', '_reset', '_stop', '_getstat', '_render')
```

**Communication flow per Gym method call:**

```mermaid
sequenceDiagram
    participant Env as "BTgymEnv"
    participant Server as "BTgymServer"
    participant DataSrv as "BTgymDataFeedServer"

    Note over Env,Server: reset()
    Env->>Server: send '_reset' (+ EnvResetConfig)
    Server->>DataSrv: request episode data
    DataSrv-->>Server: episode data
    Server-->>Env: initial observation dict

    Note over Env,Server: step(action)
    Env->>Server: send action dict
    Server-->>Env: (observation, reward, done, info)

    Note over Env,Server: render(mode)
    Env->>Server: send '_render'
    Server-->>Env: render data

    Note over Env,Server: close()
    Env->>Server: send '_stop'
    Server-->>Env: acknowledgment
    Env->>DataSrv: shutdown (if data_master=True)
```

Sources: [docs/btgym.envs.html:279-311](), [docs/_modules/btgym/envs/backtrader.html:254-258]()

---

## Key Methods

### `reset(**kwargs)`

Sends a `_reset` control message to `BTgymServer`. The server samples a new episode from the dataset and begins execution. Returns the initial observation dictionary matching `observation_space`.

Optional `kwargs` may include an `EnvResetConfig` (imported from `btgym.datafeed`) to influence episode sampling — for example, to request a train or test episode, or to specify a particular trial.

### `step(action)`

Sends an action to `BTgymServer`. The action must be a member of `action_space`. Returns the standard Gym tuple:

```
(observation, reward, done, info)
```

- `observation`: dict conforming to `observation_space`
- `reward`: float
- `done`: bool — `True` when the episode has terminated
- `info`: dict — may be a list of per-skipped-frame info dicts (see `skip_frame` in [BTgymBaseStrategy](#4.1))

### `render(mode='human', close=False)`

Sends a `_render` message to `BTgymServer`. The `mode` argument selects from the modes listed in `render_modes`. Available modes include:

| Mode | Description |
|---|---|
| `'human'` | Renders the raw OHLCV `raw_state` as a human-readable plot |
| `'episode'` | Plots the full episode P&L, position, and reward history |
| `'agent'` | Renders arbitrary observation space keys as images |

Rendering is delegated to `BTgymRendering` (see [Rendering and Monitoring](#6.1)).

### `close()`

Sends `_stop` to `BTgymServer`, closes the ZMQ socket and context. If `data_master=True`, also terminates the `BTgymDataFeedServer` process.

### `_seed(seed=None)`

Sets the NumPy random seed for this environment instance.

Sources: [docs/btgym.envs.html:265-311]()

---

## Environment Instantiation Diagram

**From constructor arguments to running processes**

```mermaid
flowchart LR
    subgraph "User Process"
        BTgymEnv_init["BTgymEnv.__init__\n(btgym/envs/base.py)"]
    end

    subgraph "Spawned Processes"
        BTgymServer_proc["BTgymServer\nprocess"]
        DataFeedServer_proc["BTgymDataFeedServer\nprocess\n(only if data_master=True)"]
    end

    subgraph "Configuration Inputs"
        engine_arg["engine: bt.Cerebro"]
        dataset_arg["dataset: BTgymDataDomain"]
        port_arg["port: int"]
        data_port_arg["data_port: int"]
        render_arg["render_modes: list"]
    end

    engine_arg --> BTgymEnv_init
    dataset_arg --> BTgymEnv_init
    port_arg --> BTgymEnv_init
    data_port_arg --> BTgymEnv_init
    render_arg --> BTgymEnv_init

    BTgymEnv_init -->|"multiprocessing.Process"| BTgymServer_proc
    BTgymEnv_init -->|"multiprocessing.Process\nif data_master=True"| DataFeedServer_proc
    BTgymServer_proc <-->|"ZMQ REQ/REP\nport"| BTgymEnv_init
    DataFeedServer_proc <-->|"ZMQ REQ/REP\ndata_port"| BTgymServer_proc
```

Sources: [docs/_modules/btgym/envs/backtrader.html:224-258](), [btgym/__init__.py:24-31]()

---

## Environment Registration

`BTgymEnv` is registered with the OpenAI Gym registry in [btgym/__init__.py:33-36]():

```python
register(
    id='backtrader-v0000',
    entry_point='btgym.envs:BTgymEnv',
)
```

This allows instantiation via `gym.make('backtrader-v0000')`, though in practice the class is typically instantiated directly to pass the detailed kwargs that Backtrader configuration requires.

Sources: [btgym/__init__.py:33-36]()

---

## Typical Usage Pattern

From [examples/unreal_stacked_lstm_strat_4_11.ipynb](), a representative configuration:

```python
env_config = dict(
    class_ref=BTgymEnv,
    kwargs=dict(
        dataset=MyDataset,       # BTgymDataset instance
        engine=MyCerebro,        # bt.Cerebro with strategy added
        render_modes=['episode', 'human', 'internal'],
        render_state_as_image=True,
        render_size_episode=(12, 8),
        render_dpi=75,
        port=5000,               # BTgymServer port
        data_port=4999,          # BTgymDataFeedServer port
        connect_timeout=90,
        verbose=0,
    )
)
```

In distributed training, this config dict is passed to `Launcher`, which creates multiple `BTgymEnv` instances with different `port` values and assigns `data_master=True` to exactly one of them.

Sources: [examples/unreal_stacked_lstm_strat_4_11.ipynb:126-143]()

---

# Page: BTgymServer: Backtrader Process

# BTgymServer: Backtrader Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/server.py](btgym/server.py)

</details>



## Purpose and Scope

This page documents `BTgymServer`, the Backtrader simulation process, and `_BTgymAnalyzer`, the in-episode communication bridge. Together they form the server side of the BTgym environment. The server runs as a separate OS process and communicates with `BTgymEnv` via ZMQ sockets.

This page covers:
- The multiprocessing architecture and ZMQ socket layout
- The control-mode state machine and its recognized commands
- How `_BTgymAnalyzer` is injected into Backtrader and handles per-step communication
- The full episode preparation and execution sequence

For details on the Gym-facing client that connects to this server, see [BTgymEnv: Gym Interface](#2.1). For the data server that supplies trial and episode data to `BTgymServer`, see [BTgymDataFeedServer](#3.2). For the Backtrader strategy that runs inside the episode, see [BTgymBaseStrategy](#4.1).

---

## Architecture Overview

`BTgymServer` runs as a child of `multiprocessing.Process`. When started, it owns two ZMQ sockets:

| Socket | Type | Bound/Connected | Peer |
|--------|------|-----------------|------|
| `self.socket` | `zmq.REP` | Bound to `network_address` | `BTgymEnv` (REQ) |
| `self.data_socket` | `zmq.REQ` | Connected to `data_network_address` | `BTgymDataFeedServer` (REP) |

The strict REQ/REP pattern means every send must be paired with a receive on both sides.

**Process relationship diagram:**

```mermaid
graph TD
    EnvProcess["BTgymEnv\n(Gym client process)"]
    ServerProcess["BTgymServer\n(Backtrader process)"]
    DataProcess["BTgymDataFeedServer\n(data process)"]

    EnvProcess -- "zmq.REQ → network_address" --> ServerProcess
    ServerProcess -- "zmq.REP ← network_address" --> EnvProcess
    ServerProcess -- "zmq.REQ → data_network_address" --> DataProcess
    DataProcess -- "zmq.REP ← data_network_address" --> ServerProcess
```

Sources: [btgym/server.py:506-519]()

---

## Key Classes

### `BTgymServer`

Defined in [btgym/server.py:225-738](). Extends `multiprocessing.Process`.

**Constructor parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cerebro` | `bt.Cerebro` subclass | Backtrader engine template, deep-copied each episode |
| `render` | render class instance | Passed into cerebro for rendering |
| `network_address` | `str` | ZMQ address for env communication (e.g. `tcp://127.0.0.1:5500`) |
| `data_network_address` | `str` | ZMQ address to reach `BTgymDataFeedServer` |
| `connect_timeout` | `int` | Seconds before socket operations time out |
| `log_level` | `int` | Logbook log level |
| `task` | `int` | Worker task index, used in logger naming |

**Key methods:**

| Method | Description |
|--------|-------------|
| `run()` | Entry point for the spawned process; owns the control loop and episode loop |
| `get_trial(**reset_kwargs)` | Sends `_get_data` to data server, returns `(trial_sample, trial_stat, dataset_stat, origin, timestamp)` |
| `get_trial_message()` | Packages current `trial_sample` for serving to slave environments |
| `get_dataset_stat()` | Sends `_get_info` to data server, returns dataset statistics |
| `get_global_time()` | Sends `_get_global_time` to data server, returns POSIX timestamp |
| `get_broadcast_message()` | Sends `_get_broadcast_message`, returns `(timestamp, broadcast_message)` |
| `_comm_with_timeout(socket, message)` | Static helper; sends a message and waits for response, returns `dict(status, message)` |

Sources: [btgym/server.py:260-480]()

---

### `_BTgymAnalyzer`

Defined in [btgym/server.py:38-220](). Extends `bt.Analyzer`.

This class is injected into the Backtrader `cerebro` instance at the start of every episode via `cerebro.addanalyzer(_BTgymAnalyzer, _name='_env_analyzer')`. Its `next()` method is called by Backtrader on every bar, and it handles the entire ZMQ communication loop during an episode.

**Initialization** (inherits from `cerebro` attributes set by `BTgymServer`):

| Attribute | Source |
|-----------|--------|
| `self.log` | `strategy.env._log` |
| `self.socket` | `strategy.env._socket` |
| `self.data_socket` | `strategy.env._data_socket` |
| `self.render` | `strategy.env._render` |
| `self.get_current_trial` | `strategy.env._get_data` |
| `self.get_dataset_info` | `strategy.env._get_info` |
| `self.can_broadcast` | `strategy.can_broadcast` |
| `self.get_timestamp` | `strategy._get_timestamp` |
| `self.get_broadcast_info` | `strategy._get_broadcast_info` |

**Key methods:**

| Method | Description |
|--------|-------------|
| `next()` | Called every bar; handles `skip_frame` logic, receives actions, flags `respond_pending` |
| `send_env_response(is_done)` | Assembles and sends `(state, reward, done, info)` tuple; optionally broadcasts timestamp |
| `early_stop()` | Renders final state, calls `strategy.close()`, calls `env.runstop()` to stop Cerebro |
| `prenext()` | No-op; required by Backtrader analyzer interface |
| `stop()` | No-op; required by Backtrader analyzer interface |

Sources: [btgym/server.py:38-220]()

---

## State Machine: Control Mode vs. Episode Mode

The server alternates between two modes. The outer `for episode_number in itertools.count(0)` loop governs this.

**Control Mode** — the inner `while True` loop at [btgym/server.py:551-609]() — blocks on `socket.recv_pyobj()` and dispatches on the `ctrl` key:

| `ctrl` value | Server action | Response |
|---|---|---|
| `_stop` | Close sockets, return (process exits) | `'Exiting.'` |
| `_reset` | Break out of control loop, prepare episode | `'Preparing new episode...'` |
| `_getstat` | Return last `episode_result` dict | `episode_result` dict |
| `_render` | Call `render.render(mode)` | rendered image data |
| `_get_data` | Call `get_trial_message()` (for slave envs) | trial message dict |
| `_get_info` | Call `get_dataset_stat()` | dataset stat dict |
| *(anything else)* | Log warning | hint message dict |

**Episode Mode** — handled by `_BTgymAnalyzer.next()` — runs inside `cerebro.run()` at [btgym/server.py:713]():

| `ctrl` / `action` key | Analyzer action | Response |
|---|---|---|
| `ctrl: _render` | Call `render.render(mode)` | rendered image data |
| `ctrl: _done` | Set `is_done=True`, call `early_stop()` | `'_DONE SIGNAL RECEIVED'` |
| `ctrl: _get_data` | Call `get_current_trial()` | trial message dict |
| `ctrl: _get_info` | Call `get_dataset_info()` | dataset stat dict |
| `action: <agent_action>` | Store in `strategy.action`, set `respond_pending=True` | *(deferred: next `send_env_response`)* |

**State transition diagram:**

```mermaid
stateDiagram-v2
    [*] --> ControlMode : "run() starts"
    ControlMode --> ControlMode : "_getstat / _render / _get_data / _get_info"
    ControlMode --> EpisodePrep : "ctrl == _reset"
    EpisodePrep --> EpisodeRunning : "cerebro.run()"
    EpisodeRunning --> EpisodeRunning : "action received (skip_frame logic)"
    EpisodeRunning --> ControlMode : "is_done == True (early_stop)"
    ControlMode --> [*] : "ctrl == _stop"
```

Sources: [btgym/server.py:549-738]()

---

## Episode Preparation Sequence

When `_reset` is received, the server exits the control loop and prepares a fresh Backtrader run. The sequence is:

```mermaid
sequenceDiagram
    participant Env as "BTgymEnv"
    participant Srv as "BTgymServer"
    participant DS as "BTgymDataFeedServer"
    participant Cerebro as "cerebro.run()"

    Env->>Srv: "{'ctrl': '_reset', 'kwargs': sample_config}"
    Srv->>Env: "'Preparing new episode...'"
    Srv->>DS: "{'ctrl': '_get_broadcast_message'}"
    DS->>Srv: "{timestamp, broadcast_message}"
    Srv->>DS: "{'ctrl': '_get_data', 'kwargs': trial_config}"
    DS->>Srv: "{sample, stat, origin, timestamp}"
    Note over Srv: "trial_sample.sample(episode_config)"
    Srv->>Srv: "copy.deepcopy(self.cerebro)"
    Note over Srv: "inject _socket, _data_socket, _log, _render into cerebro"
    Note over Srv: "cerebro.addobserver(DrawDown, Reward, Position, NormPnL)"
    Note over Srv: "cerebro.addanalyzer(_BTgymAnalyzer)"
    Note over Srv: "cerebro.adddata(episode_sample.to_btfeed())"
    Srv->>Cerebro: "cerebro.run(stdstats=True, preload=False)"
    Note over Cerebro: "episode runs; _BTgymAnalyzer.next() handles per-step comms"
    Cerebro->>Srv: "episode object returned"
    Note over Srv: "render.render('just_render', cerebro=cerebro)"
    Note over Srv: "collect episode_result dict"
    Srv->>Srv: "return to Control Mode"
```

Sources: [btgym/server.py:611-735]()

### Data injection into Cerebro

After deep-copying the cerebro template, `BTgymServer.run()` attaches the ZMQ sockets and other communication handles directly as attributes on the cerebro instance before `cerebro.run()` is called:

[btgym/server.py:613-621]()

The `_BTgymAnalyzer` then reads these from `self.strategy.env` (Backtrader makes the cerebro instance accessible to strategies and analyzers as `strategy.env`).

### Strategy parameter injection

Episode and trial statistics are written directly into the strategy parameter list before running:

[btgym/server.py:692-698]()

This gives the strategy access to `trial_stat`, `trial_metadata`, `dataset_stat`, `episode_stat`, `metadata`, and `broadcast_message` via `self.p.*`.

---

## Per-Step Communication in `_BTgymAnalyzer.next()`

The `next()` method is the heart of the in-episode protocol. It runs every Backtrader bar.

**`skip_frame` logic:** The analyzer only communicates every `strategy.p.skip_frame` bars (or when `is_done` is `True`). Between communication steps, it sets `strategy.action['_skip_this'] = True` so the strategy does not emit orders.

**`respond_pending` flag:** After receiving an action, the flag is set. On the *next* communication step, the response `(state, reward, done, info)` is sent before the new action is received. This ensures the response corresponds to the state *after* the previous action has been applied.

**Step flow inside `next()`:**

```mermaid
flowchart TD
    A["_BTgymAnalyzer.next() called"] --> B{"iteration % skip_frame == 0\nor is_done?"}
    B -- "No" --> Z["increment iteration, return"]
    B -- "Yes" --> C{"respond_pending?"}
    C -- "Yes" --> D["send_env_response(is_done)"]
    D --> E{"is_done?"}
    E -- "Yes" --> F["early_stop() → runstop()"]
    E -- "No" --> G["socket.recv_pyobj()"]
    C -- "No" --> G
    G --> H{"'ctrl' in message?"}
    H -- "Yes" --> I["dispatch: _render / _done / _get_data / _get_info"]
    I --> G
    H -- "No" --> J{"'action' in message?"}
    J -- "Yes" --> K["strategy.action = message['action']\nrespond_pending = True"]
    K --> Z
    J -- "No" --> L["raise AssertionError"]
```

Sources: [btgym/server.py:134-220]()

---

## `send_env_response` Detail

[btgym/server.py:94-132]()

This method:
1. Calls `strategy.get_raw_state()` and `strategy.get_state()` to collect observations
2. Calls `strategy.get_reward()` for the reward signal
3. Sends `(state, reward, is_done, [info_list[-1]])` via `socket.send_pyobj()`
4. If `can_broadcast` is `True`, sends the current timestamp and broadcast info to the data server via `data_socket` using `_set_broadcast_message`
5. Stores `({'human': raw_state}, state, reward, is_done, info_list)` in `self.step_to_render` for deferred rendering
6. Resets `self.info_list` and increments `strategy.env_iteration`

The `can_broadcast` flag on the strategy controls whether this environment instance is authoritative for advancing the global clock. Only the data master environment (see [BTgymEnv: Gym Interface](#2.1)) sets this flag.

Sources: [btgym/server.py:94-132]()

---

## Observer Registration

Before running an episode, `BTgymServer` ensures a set of auxiliary Backtrader observers are attached to cerebro. The set depends on whether rendering is enabled:

| `render.enabled` | Observers added |
|---|---|
| `True` | `bt.observers.DrawDown`, `Reward`, `Position`, `NormPnL` |
| `False` | `bt.observers.DrawDown` only |

The check avoids duplicate observers:

[btgym/server.py:541-630]()

`Reward`, `Position`, and `NormPnL` are imported from `btgym.strategy.observers` and are documented in [Strategy Observers](#4.2).

---

## Episode Result Collection

After `cerebro.run()` returns, the server collects results into `episode_result`:

[btgym/server.py:725-733]()

| Key | Value |
|-----|-------|
| `episode` | Episode number (from `itertools.count`) |
| `runtime` | `timedelta` of wall-clock time |
| `length` | Number of bars (`len(episode.data.close)`) |
| `<analyzer_name>` | Output of each non-`_env_analyzer` analyzer's `get_analysis()` |

This dict is returned in response to a `_getstat` control message.

---

## Trial Reuse Logic

`BTgymServer` caches `self.trial_sample` between episodes. On each `_reset`, it checks `sample_config['trial_config']['get_new']`. If `False` and a previous trial exists, the trial is reused and only a new episode is sampled from it via `trial_sample.sample(episode_config)`. If `True` or no trial has been sampled yet, a fresh trial is fetched from the data server.

[btgym/server.py:659-672]()

This avoids unnecessary data server traffic during training when the same trial window should span multiple episodes.

---

## Slave Environment Data Serving

When a "slave" `BTgymEnv` (one that is not the data master) sends `_get_data` or `_get_info` to the server, the server responds from its local cache rather than forwarding to the data server:

- `_get_data` → `get_trial_message()` returns `self.trial_sample` packaged with `dataset_stat` and origin `'master_environment'`
- `_get_info` → `get_dataset_stat()` forwards the request to the actual data server

This allows multiple environment workers to share the same trial data without each contacting the data server independently. For more on this multi-environment setup, see [BTgymDataFeedServer](#3.2).

Sources: [btgym/server.py:414-435](), [btgym/server.py:340-355]()

---

# Page: Action and Observation Spaces

# Action and Observation Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/algorithms/policy/meta.py](btgym/algorithms/policy/meta.py)
- [btgym/datafeed/casual.py](btgym/datafeed/casual.py)
- [btgym/datafeed/test_casual_data.py](btgym/datafeed/test_casual_data.py)
- [btgym/research/casual/__init__.py](btgym/research/casual/__init__.py)
- [btgym/research/casual/aac.py](btgym/research/casual/aac.py)
- [btgym/research/encoder_test/aac.py](btgym/research/encoder_test/aac.py)
- [btgym/research/encoder_test/networks.py](btgym/research/encoder_test/networks.py)
- [docs/.doctrees/btgym.algorithms.doctree](docs/.doctrees/btgym.algorithms.doctree)
- [docs/.doctrees/environment.pickle](docs/.doctrees/environment.pickle)
- [docs/btgym.algorithms.html](docs/btgym.algorithms.html)
- [docs/genindex.html](docs/genindex.html)
- [docs/objects.inv](docs/objects.inv)
- [docs/searchindex.js](docs/searchindex.js)
- [examples/multi_discrete_setup_intro.ipynb](examples/multi_discrete_setup_intro.ipynb)
- [examples/portfolio_setup_BETA.ipynb](examples/portfolio_setup_BETA.ipynb)
- [setup.py](setup.py)

</details>



This page covers how BTgym structures the interface between the RL agent and the trading environment: the observation space (what the agent sees) and the action space (what the agent can do). It documents `DictSpace`, `ActionDictSpace`, the multi-modal observation layout, and the two action space regimes—discrete (`MultiDiscreteEnv`) and continuous portfolio (`PortfolioEnv`).

For the broader environment lifecycle (reset/step/close), see [BTgymEnv: Gym Interface](#2.1). For how the strategy populates each observation sub-space from raw price data, see [BTgymBaseStrategy](#4.1).

---

## Core Space Classes

Both the observation space and the action space in BTgym are represented as dictionaries of simpler spaces rather than flat tensors. Two classes in `btgym/spaces.py` implement this:

| Class | Inherits from | Purpose |
|---|---|---|
| `DictSpace` | `gym.Space` | Shallow or one-level-nested dictionary of `gym.Space` objects |
| `ActionDictSpace` | `DictSpace` | Extension with `encode`, `decode`, `one_hot_encode`, and `get_initial_action` methods |

`DictSpace` holds the observation space. `ActionDictSpace` holds the action space in multi-asset setups and provides the conversions between naming conventions used at different layers of the system.

**Diagram: Class Relationships**

```mermaid
classDiagram
    class "gym.Space" {
    }
    class "DictSpace" {
        +spaces: dict
        +sample()
        +contains()
    }
    class "ActionDictSpace" {
        +encode()
        +decode()
        +one_hot_encode()
        +get_initial_action()
    }
    class "BTgymEnv" {
        +observation_space: DictSpace
        +action_space: ActionDictSpace or Discrete
    }
    class "MultiDiscreteEnv" {
        +action_space: ActionDictSpace
    }
    class "PortfolioEnv" {
        +action_space: ActionDictSpace
    }
    "gym.Space" <|-- "DictSpace"
    "DictSpace" <|-- "ActionDictSpace"
    "BTgymEnv" <|-- "MultiDiscreteEnv"
    "BTgymEnv" <|-- "PortfolioEnv"
    "BTgymEnv" --> "DictSpace" : "observation_space"
    "MultiDiscreteEnv" --> "ActionDictSpace" : "action_space"
    "PortfolioEnv" --> "ActionDictSpace" : "action_space"
```

Sources: `btgym/spaces.py`, `btgym/envs/base.py`, `btgym/envs/multidiscrete.py`, `btgym/envs/portfolio.py`

---

## Observation Space

The observation space is always a `DictSpace`. Each key maps to a sub-space that holds a specific kind of signal. The strategy populates these sub-spaces at each time step and the environment forwards them to the agent.

### Standard Sub-Spaces

| Key | Type | Content | Shape Example |
|---|---|---|---|
| `raw` | `spaces.Box` | Raw OHLC price data | `(time_dim, 4)` |
| `external` | `spaces.Box` or `DictSpace` | Preprocessed/engineered features | `(time_dim, 1, num_features)` |
| `internal` | `spaces.Box` | Broker statistics (cash, PnL, position, etc.) | `(time_dim, num_broker_features)` |
| `datetime` | `spaces.Box` | Encoded timestamp features | `(time_dim, num_time_features)` |
| `metadata` | `DictSpace` | Episode metadata (type, trial type, etc.) | varies |

The `external` sub-space may itself be a `DictSpace` in multi-asset setups, with one `Box` per data line (asset or exogenous stream).

### Multi-Asset Observation Space

When using `BTgymMultiData` with `MultiDiscreteEnv` or `PortfolioEnv`, the `external` sub-space becomes a nested `DictSpace` keyed by data-line name:

```
DictSpace({
    'raw':      Box(shape=(128, 4)),
    'external': DictSpace({
        'eurusd': Box(shape=(128, 1, num_features)),
        'eurgbp': Box(shape=(128, 1, num_features)),
        'eurchf': Box(shape=(128, 1, num_features)),
        'eurgpy': Box(shape=(128, 1, num_features)),
    }),
    'internal': Box(shape=(...)),
    'datetime': Box(shape=(...)),
    'metadata': DictSpace({...}),
})
```

**Diagram: Observation Space Composition**

```mermaid
graph TD
    obs["observation: DictSpace"]
    raw["'raw'\nBox(time_dim, 4)\nOHLC prices"]
    ext_single["'external'\nBox(time_dim, 1, F)\nsingle-asset features"]
    ext_multi["'external'\nDictSpace\nmulti-asset features"]
    ext_asset1["'eurusd': Box(time_dim, 1, F)"]
    ext_asset2["'eurgbp': Box(time_dim, 1, F)"]
    ext_assetN["... : Box(time_dim, 1, F)"]
    internal["'internal'\nBox(...)\nbroker stats"]
    dt["'datetime'\nBox(...)\ntime features"]
    meta["'metadata'\nDictSpace\nepisode info"]

    obs --> raw
    obs --> ext_single
    obs --> ext_multi
    ext_multi --> ext_asset1
    ext_multi --> ext_asset2
    ext_multi --> ext_assetN
    obs --> internal
    obs --> dt
    obs --> meta

    style ext_single stroke-dasharray: 5 5
```

*Dashed node applies to single-asset; solid `DictSpace` applies to multi-asset.*

Sources: [examples/multi_discrete_setup_intro.ipynb:149-171](), [examples/portfolio_setup_BETA.ipynb:62-130](), `btgym/strategy/base.py`

---

## Action Space: Discrete (`MultiDiscreteEnv`)

`MultiDiscreteEnv` (in `btgym/envs/multidiscrete.py`) models the case where the agent issues independent discrete orders for each asset. The action space is an `ActionDictSpace` keyed by asset name, where each value is `gym.spaces.Discrete(N)`.

### Default Base Actions

The set of per-asset actions is controlled by `strategy.params.portfolio_actions` (default: `('hold', 'buy', 'sell', 'close')`), giving `N = 4`.

| Integer | String name | Description |
|---|---|---|
| `0` | `hold` | Do nothing |
| `1` | `buy` | Open/increase long position |
| `2` | `sell` | Open/increase short position |
| `3` | `close` | Close current position |

### Action Encoding Layers

There are four representations of the same action, used at different layers of the system:

| Layer | Representation | Example (4 assets, 4 actions) |
|---|---|---|
| Strategy (Backtrader) | Dict of string names | `{'eurusd': 'hold', 'eurgbp': 'buy', 'eurchf': 'hold', 'eurgpy': 'close'}` |
| Environment (`step()`) | Dict of integers | `{'eurusd': 0, 'eurgbp': 1, 'eurchf': 0, 'eurgpy': 3}` |
| Policy (categorical) | Tuple of integers | `(0, 1, 0, 3)` |
| Policy (scalar) | Single integer | `0 * 64 + 1 * 16 + 0 * 4 + 3 = 19` |
| Policy (binary) | Bit string | `00000001 00000011` |

The cardinality of the full action space is `N^K` (e.g., 4 assets × 4 base actions = 256 total actions). This grows exponentially, limiting practical use to `K ≤ 4` assets.

**Diagram: Action Encoding Flow**

```mermaid
flowchart LR
    Policy["Policy Network\none_hot or binary vector"]
    ADS["ActionDictSpace\n.decode()"]
    IntDict["Dict of integers\n{name: int, ...}"]
    StrDict["Dict of strings\n{name: action_name, ...}"]
    Strategy["BTgymBaseStrategy\nexecutes broker orders"]
    ADS2["ActionDictSpace\n.encode()"]

    Policy -->|"decode()"| ADS
    ADS --> IntDict
    IntDict -->|"strategy-level decode"| StrDict
    StrDict --> Strategy
    Strategy -->|"encode()"| ADS2
    ADS2 --> Policy
```

Sources: [examples/multi_discrete_setup_intro.ipynb:85-148](), `btgym/spaces.py`, `btgym/envs/multidiscrete.py`

### `ActionDictSpace` Encoding Methods

| Method | Input → Output | Description |
|---|---|---|
| `encode(action_dict)` | `{name: int}` → scalar int | Encodes the full joint action as a single integer (positional encoding) |
| `decode(action_int)` | scalar int → `{name: int}` | Inverts `encode` |
| `one_hot_encode(action_int)` | scalar int → binary array | Produces a one-hot vector over all `N^K` actions |
| `get_initial_action()` | — → `{name: int}` | Returns the default/initial action (all `hold`) |

Sources: `btgym/spaces.py`

---

## Action Space: Continuous Portfolio (`PortfolioEnv`)

`PortfolioEnv` (in `btgym/envs/portfolio.py`) models the continuous portfolio optimization problem. Short selling is not permitted.

### Action Contract

- Each action is a `K+1` dimensional real vector where each component `a[i] ∈ [0, 1]` and `Σ a[i] = 1`.
- Component `a[0]` corresponds to the cash (riskless) asset; `a[1]...a[K]` correspond to risky assets.
- Interpreted as: allocate `a[i] × 100%` of portfolio value to the `i`-th asset.

The single-step action as seen by the strategy is a dictionary:

```
{
    cash_name:     a[0],
    asset_name_1:  a[1],
    ...
    asset_name_K:  a[K],
}
```

### Action Space Definition

The `action_space` of `PortfolioEnv` is an `ActionDictSpace` where each entry is `spaces.Box(low=0, high=1, shape=(1,))`. The policy must produce a Dirichlet-distributed (simplex-constrained) sample.

| Dimension | Name | Constraint |
|---|---|---|
| 0 | `cash_name` | `a[0] ∈ [0,1]` |
| 1 | `asset_name_1` | `a[1] ∈ [0,1]` |
| ... | ... | ... |
| K | `asset_name_K` | `a[K] ∈ [0,1]` |
| — | Simplex constraint | `Σ a[i] = 1` |

Sources: [examples/portfolio_setup_BETA.ipynb:44-130](), `btgym/envs/portfolio.py`

---

## Environment Variants Summary

**Diagram: Environment Type to Space Type Mapping**

```mermaid
flowchart TD
    BTgymEnv["BTgymEnv\nbtgym/envs/base.py\nsingle-asset base"]
    MDE["MultiDiscreteEnv\nbtgym/envs/multidiscrete.py"]
    PE["PortfolioEnv\nbtgym/envs/portfolio.py"]

    OBS_SINGLE["observation_space:\nDictSpace with Box 'external'"]
    OBS_MULTI["observation_space:\nDictSpace with DictSpace 'external'"]

    ACT_SINGLE["action_space:\ngym.spaces.Discrete(N)"]
    ACT_MULTI_D["action_space:\nActionDictSpace\nof Discrete(N) per asset"]
    ACT_MULTI_C["action_space:\nActionDictSpace\nof Box(0,1) per asset + cash"]

    BTgymEnv --> OBS_SINGLE
    BTgymEnv --> ACT_SINGLE
    MDE --> OBS_MULTI
    MDE --> ACT_MULTI_D
    PE --> OBS_MULTI
    PE --> ACT_MULTI_C

    BTgymEnv -.->|"subclasses"| MDE
    BTgymEnv -.->|"subclasses"| PE
```

| Environment | Assets | `observation_space` | `action_space` | Action type |
|---|---|---|---|---|
| `BTgymEnv` | 1 | `DictSpace` (flat `external`) | `gym.spaces.Discrete(N)` | Single integer |
| `MultiDiscreteEnv` | K | `DictSpace` (nested `external`) | `ActionDictSpace` of `Discrete(N)` | Dict of integers |
| `PortfolioEnv` | K | `DictSpace` (nested `external`) | `ActionDictSpace` of `Box(0,1)` | Dict of floats (simplex) |

Sources: `btgym/envs/base.py`, `btgym/envs/multidiscrete.py`, `btgym/envs/portfolio.py`, [README.md:114-143]()

---

## Practical Notes

- **Multi-discrete scalability**: With K assets and N base actions, the scalar action space has `N^K` values. For `K=4, N=4` this is 256. For `K=5` it becomes 1024. This limits `MultiDiscreteEnv` to small portfolios.
- **Observation nesting depth**: As of the January 2019 update, both `internal` and `external` sub-spaces may be one-level-nested `DictSpace` objects, and each declared sub-space gets its own separate convolution encoder in `StackedLstmPolicy`. See [Policy Networks](#5.2).
- **`metadata` sub-space**: Contains episode-level metadata (trial type, episode type) used by runners to determine train vs. test classification. See [Runners and Experience Collection](#5.3).
- **`state_shape` parameter**: On `BTgymEnv`, the `state_shape` constructor argument (a `dict`) directly sets the observation space layout, and the strategy's `get_state()` method must return tensors matching those shapes. See [BTgymBaseStrategy](#4.1).

Sources: [README.md:260-289](), [examples/multi_discrete_setup_intro.ipynb:74-148](), `btgym/spaces.py`

---

# Page: Data Feed System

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

# Page: Data Hierarchy: Dataset, Domain, Trial, Episode

# Data Hierarchy: Dataset, Domain, Trial, Episode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/datafeed/base.py](btgym/datafeed/base.py)
- [btgym/datafeed/derivative.py](btgym/datafeed/derivative.py)
- [btgym/datafeed/multi.py](btgym/datafeed/multi.py)
- [btgym/datafeed/stateful.py](btgym/datafeed/stateful.py)
- [btgym/datafeed/test_data.py](btgym/datafeed/test_data.py)
- [btgym/dataserver.py](btgym/dataserver.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents the three-tier data abstraction used by BTgym to organize historical price data for RL training: **Domain → Trial → Episode**. It covers the class hierarchy, how each level is sampled from the one above, train/test splitting at each level, and the three sampling strategies (random, sequential, sliding/expanding window).

This page focuses on the data classes themselves and how sampling works. For the server process that wraps these classes and serves them to multiple workers over ZMQ, see [BTgymDataFeedServer](#3.2). For multi-asset synchronized data feeds and causal sampling, see [Multi-Asset and Casual Data Feeds](#3.3). For synthetic data generators, see [Synthetic Data Generators](#3.4).

---

## Conceptual Overview

BTgym structures time-series data as a three-level nested hierarchy. Each level can be sampled from the level above, and only the innermost level (`Episode`) is fed into the Backtrader engine.

**Domain** holds the entire dataset and produces **Trials**. A **Trial** is a time-bounded window of data, and it produces **Episodes**. An **Episode** is the actual contiguous sequence of bars consumed by one run of a Backtrader strategy.

**Data Sampling Pipeline**

```mermaid
flowchart LR
    CSV["CSV file(s) / pd.DataFrame"]
    Domain["BTgymRandomDataDomain\nor BTgymSequentialDataDomain"]
    Trial["BTgymDataTrial"]
    Episode["BTgymEpisode"]
    BT["bt.feeds.PandasDirectData\n(via to_btfeed())"]
    Strategy["BTgymBaseStrategy"]

    CSV -->|"read_csv()"| Domain
    Domain -->|"sample()"| Trial
    Trial -->|"sample()"| Episode
    Episode -->|"to_btfeed()"| BT
    BT --> Strategy
```

Sources: [btgym/datafeed/derivative.py:111-252](), [btgym/datafeed/base.py:505-536]()

---

## Class Hierarchy

**Class inheritance and roles**

```mermaid
classDiagram
    class BTgymBaseData {
        +filename
        +data: pd.DataFrame
        +train_interval
        +test_interval
        +global_timestamp
        +is_ready: bool
        +sample_num: int
        +read_csv()
        +reset()
        +sample()
        +_sample_interval()
        +_sample_random()
        +to_btfeed()
        +describe()
    }

    class BTgymEpisode {
        -reset() raises RuntimeError
        -sample() raises RuntimeError
    }

    class BTgymDataTrial {
        +trial_params
        +sample()
    }

    class BTgymRandomDataDomain {
        +trial_class_ref
        +episode_class_ref
        +sample()
    }

    class BTgymSequentialDataDomain {
        +total_samples: int
        +sample_stride: int
        +sample_num: int
        +expanding: bool
        +sample()
        +reset()
        +_sample_sequential()
        +_get_interval()
    }

    class BTgymDataset {
        <<DEPRECATED>>
    }

    class BTgymDataset2 {
    }

    BTgymBaseData <|-- BTgymEpisode
    BTgymBaseData <|-- BTgymDataTrial
    BTgymBaseData <|-- BTgymRandomDataDomain
    BTgymRandomDataDomain <|-- BTgymSequentialDataDomain
    BTgymRandomDataDomain <|-- BTgymDataset
    BTgymRandomDataDomain <|-- BTgymDataset2
```

Sources: [btgym/datafeed/base.py:58-276](), [btgym/datafeed/derivative.py:25-461](), [btgym/datafeed/stateful.py:27-326]()

---

## Base Class: `BTgymBaseData`

`BTgymBaseData` ([btgym/datafeed/base.py:58-276]()) is the shared foundation for all data classes. It is not used directly.

### Responsibilities

- Loads CSV files (or a `pd.DataFrame`) into a pandas DataFrame via `read_csv()`.
- Maintains `train_interval` and `test_interval` as `[first_row, last_row]` integer pairs into the DataFrame, computed from the `test_period` parameter at reset time.
- Provides `sample()` → `_sample_interval()` to draw a contiguous slice with a configurable start position drawn from a **beta distribution**.
- Provides `to_btfeed()` to convert the held DataFrame into a `bt.feeds.PandasDirectData` instance.
- Tracks `global_timestamp`, `start_timestamp`, and `final_timestamp` as Unix epoch floats.

### Key Parameters

| Parameter | Type | Description |
|---|---|---|
| `filename` | `str` or `list[str]` | CSV file(s). Multiple files are concatenated in order. |
| `dataframe` | `pd.DataFrame` | Alternative to `filename`; overrides CSV loading. |
| `sample_duration` | `dict` | Max duration of one sample: `{'days': N, 'hours': N, 'minutes': N}` |
| `time_gap` | `dict` | Max tolerated data gap within a sample (e.g. weekend). Samples exceeding this gap are rejected. |
| `test_period` | `dict` or `None` | How much of the dataset tail is reserved for test. If `None`, no test split. |
| `start_weekdays` | `list[int]` | Which weekdays (0=Mon) are valid sample start points. |
| `start_00` | `bool` | Snap sample start to the first bar of the day. |
| `expanding` | `bool` | Used by sequential domain: fix start at dataset origin and grow interval rightward. |
| `b_alpha`, `b_beta` | `float` | Beta-distribution shape parameters for biased start-position sampling. Default `(1.0, 1.0)` = uniform. |

Sources: [btgym/datafeed/base.py:70-244](), [btgym/datafeed/base.py:325-414]()

### Train/Test Splitting

After `reset()`, the DataFrame is partitioned at a breakpoint determined by `test_period`:

```
[0 ................... break_point .................. total_rows]
|<----------- train_interval ----------->|<-- test_interval -->|
```

- `train_interval = [0, break_point]`
- `test_interval = [break_point - backshift, total_rows]`

`sample(sample_type=0)` draws from `train_interval`. `sample(sample_type=1)` draws from `test_interval` using uniform beta parameters regardless of the passed `b_alpha`/`b_beta`.

Sources: [btgym/datafeed/base.py:363-414](), [btgym/datafeed/base.py:541-645]()

### Beta-Distribution Sampling

Train episode start positions within an interval are drawn from a beta distribution:

```
first_row = interval[0] + int(
    (interval[-1] - interval[0] - sample_num_records) * random_beta(a=b_alpha, b=b_beta)
)
```

Setting `b_alpha=10, b_beta=0.8` skews sampling toward the recent end of the interval — useful for curriculum-style training. The default `b_alpha=1, b_beta=1` is uniform.

Sources: [btgym/datafeed/base.py:762-900]()

---

## `BTgymEpisode`

`BTgymEpisode` ([btgym/datafeed/derivative.py:25-61]()) is the leaf node of the hierarchy. It holds exactly one episode's worth of data (a `pd.DataFrame` slice) and is read-only:

- `reset()` raises `RuntimeError` — episodes cannot be reloaded.
- `sample()` raises `RuntimeError` — episodes cannot produce sub-samples.
- `to_btfeed()` (inherited) converts the DataFrame to a `bt.feeds.PandasDirectData` dict.

An `BTgymEpisode` instance is never instantiated directly by user code; it is produced by `BTgymDataTrial.sample()`.

Sources: [btgym/datafeed/derivative.py:25-61]()

---

## `BTgymDataTrial`

`BTgymDataTrial` ([btgym/datafeed/derivative.py:63-108]()) is the intermediate level. It:

- Holds a time-bounded slice of the full dataset (populated by the parent Domain).
- Has its own `train_interval` / `test_interval` within that slice (defined by the `test_period` key of `episode_params` passed from the Domain).
- Produces `BTgymEpisode` instances via `sample()`.

A trial must call `reset()` before `sample()` can be used. After reset, repeatedly calling `sample(sample_type=0)` draws training episodes from the trial's train portion; `sample(sample_type=1)` draws test episodes.

**Temporal layout of a single Trial**

```mermaid
gantt
    title "BTgymDataTrial internal layout"
    dateFormat X
    axisFormat %s

    section "Trial data window"
    "train portion (episode_params.test_period excluded)" : 0, 80
    "test portion (episode_params.test_period)" : 80, 100
```

Sources: [btgym/datafeed/derivative.py:63-108](), [btgym/datafeed/stateful.py:36-78]()

---

## Domain Classes

Domain classes sit at the top of the hierarchy. They hold the full dataset and produce `BTgymDataTrial` instances.

### `BTgymRandomDataDomain`

[btgym/datafeed/derivative.py:111-251]()

The primary domain class. Randomly samples `BTgymDataTrial` instances from the dataset. The domain itself has a `test_period` (called `target_period` in the constructor) that splits the full dataset into a **source domain** (train) and **target domain** (test) at the top level.

**Constructor parameters of note:**

| Parameter | Description |
|---|---|
| `trial_params` | Dict of trial-level sampling params: `sample_duration`, `time_gap`, `start_00`, `start_weekdays`, `test_period` (for episode-level split), `expanding` |
| `episode_params` | Dict of episode-level sampling params: `sample_duration`, `time_gap`, `start_00`, `start_weekdays` |
| `target_period` | Top-level test (target domain) period. If `None`, no top-level split. If `-1`, only target data (no source). |
| `use_target_backshift` | If `True`, shifts the target domain back by the trial train duration, allowing some training near the split boundary. |
| `frozen_time_split` | Explicit datetime to fix the source/target split point. |

The `trial_params['test_period']` key is extracted and re-applied as the **episode-level** test period inside each trial, so the naming is a one-level shift: what you set as `trial_params.test_period` becomes the `BTgymDataTrial`'s internal train/test split for episodes.

Sources: [btgym/datafeed/derivative.py:111-251]()

### `BTgymSequentialDataDomain`

[btgym/datafeed/stateful.py:27-326]()

A sequential iterator over an ordered sequence of `BTgymDataTrial` objects. Designed for sliding-window or expanding-window training.

**How it works:**

1. On `reset()`, it computes the cardinality (total number of trials) from `data.shape[0]`, `trial.sample_duration`, and `trial.test_period`.
2. The **stride** is equal to the trial's test period duration in rows (`sample_stride = trial_test_range_row`).
3. Each call to `sample()` returns the next trial in sequence (position increments by 1).
4. Returns `False` when the sequence is exhausted.

**Sliding window** (default, `expanding=False`):

```
Trial #0: [row_0        ...      row_N]
Trial #1:      [row_stride ... row_N+stride]
Trial #2:           [row_2*stride ... row_N+2*stride]
```

Train periods overlap; test periods form a non-overlapping partition.

**Expanding window** (`expanding=True`):

```
Trial #0: [row_0 ...  row_N]
Trial #1: [row_0 ... row_N+stride]
Trial #2: [row_0 ... row_N+2*stride]
```

The start is fixed at the dataset origin; each trial is longer than the last.

`reset()` accepts `global_step` and `total_steps` to resume mid-sequence (e.g., after checkpoint reload). `sample_num` is initialized to `int(total_samples * global_step / total_steps)`.

Sources: [btgym/datafeed/stateful.py:27-294]()

---

## Sampling Strategy Comparison

| Strategy | Class | Trial Selection | Data Efficiency | Overfitting Risk | Notes |
|---|---|---|---|---|---|
| **Random** | `BTgymRandomDataDomain` | Random beta-distributed draw | High | Higher | Most common for initial training |
| **Sequential (sliding)** | `BTgymSequentialDataDomain` | Sequential, stride = test period | Low | Low | Reality-like; train periods overlap |
| **Expanding window** | `BTgymSequentialDataDomain` (expanding=True) | Sequential, origin fixed | Medium | Low | Trial grows each step |

Sources: [README.md:144-157](), [btgym/datafeed/stateful.py:36-78]()

---

## `DataSampleConfig` and `EnvResetConfig`

Two standard dict templates are defined in [btgym/datafeed/base.py:33-55]() and re-exported from `btgym/datafeed/__init__.py`:

**`DataSampleConfig`** — passed to `data.sample()`:

```python
DataSampleConfig = dict(
    get_new=True,      # True: produce new sample; False: return last sample
    sample_type=0,     # 0=train, 1=test
    timestamp=None,    # used by causal domains to enforce time ordering
    b_alpha=1,         # beta distribution alpha
    b_beta=1           # beta distribution beta
)
```

**`EnvResetConfig`** — passed to `env.reset()`, nests two `DataSampleConfig` dicts:

```python
EnvResetConfig = dict(
    episode_config=copy.deepcopy(DataSampleConfig),
    trial_config=copy.deepcopy(DataSampleConfig),
)
```

The environment's `reset()` method forwards `trial_config` to the domain's `sample()` call and `episode_config` to the trial's `sample()` call. This allows RL algorithms to explicitly request train vs. test episodes at both levels.

Sources: [btgym/datafeed/base.py:33-55]()

---

## The `_config_stack` Mechanism

The Domain→Trial→Episode class hierarchy is wired together through a `_config_stack` passed down through constructors. It is a list of dicts, each containing a `class_ref` and `kwargs` for the child level.

**Configuration stack wiring in `BTgymRandomDataDomain.__init__`**

```mermaid
flowchart TB
    Domain["BTgymRandomDataDomain.__init__()"]
    EC["episode_config dict\n(class_ref=BTgymEpisode,\nkwargs=episode_kwargs)"]
    TC["trial_config dict\n(class_ref=BTgymDataTrial,\nkwargs=trial_kwargs,\n_config_stack=[episode_config])"]
    Base["BTgymBaseData.__init__()\n_config_stack=[episode_config, trial_config]"]

    Domain --> EC
    Domain --> TC
    Domain --> Base
    Base -->|"pop() from stack"| TC
    TC -->|"nested_class_ref=BTgymDataTrial\nnested_params=trial_kwargs"| Sampling
    Sampling["sample() creates BTgymDataTrial\nwith _config_stack=[episode_config]"]
    Sampling -->|"Trial.pop() from stack"| EC
    EC --> Episode["Episode created by\nBTgymDataTrial.sample()"]
```

When `BTgymBaseData.__init__` runs, it pops the top entry from `_config_stack` and stores the `class_ref` and `kwargs` as `self.nested_class_ref` and `self.nested_params`. The `_config_stack` remainder is forwarded to the child's `kwargs`, so the chain continues one level deeper.

Sources: [btgym/datafeed/base.py:245-266](), [btgym/datafeed/derivative.py:215-251]()

---

## Simplified Dataset Classes

### `BTgymDataset` (deprecated)

[btgym/datafeed/derivative.py:254-375]()

A convenience subclass of `BTgymRandomDataDomain` where Trial and Episode are effectively the same object (`Trial = Episode`). The inner `BTgymSimpleTrial` always samples from `sample_type=0` (train portion) internally, while propagating the requested `sample_type` as metadata. Prints a deprecation warning on construction.

### `BTgymDataset2`

[btgym/datafeed/derivative.py:378-460]()

The replacement for `BTgymDataset`. Accepts `dataframe` input in addition to CSV filenames. Otherwise behaves identically: `trial_params == episode_params`, effectively collapsing Trial and Episode into one level.

**Typical constructor call for `BTgymDataset2`:**

```python
BTgymDataset2(
    filename='data/EURUSD_M1_2016.csv',
    episode_duration={'days': 0, 'hours': 23, 'minutes': 55},
    time_gap={'days': 0, 'hours': 6},
    start_weekdays=[0, 1, 2, 3, 4],
    start_00=False,
    target_period={'days': 30, 'hours': 0, 'minutes': 0},
)
```

Sources: [btgym/datafeed/derivative.py:254-460]()

---

## Full Level-by-Level Sampling Flow

**Sampling call sequence: Domain → Trial → Episode**

```mermaid
sequenceDiagram
    participant Env as "BTgymEnv / DataFeedServer"
    participant Domain as "BTgymRandomDataDomain"
    participant Trial as "BTgymDataTrial"
    participant Episode as "BTgymEpisode"
    participant BT as "bt.feeds.PandasDirectData"

    Env->>Domain: "sample(get_new, sample_type, b_alpha, b_beta)"
    Domain->>Domain: "_sample_interval(train/test_interval)"
    Domain-->>Trial: "new BTgymDataTrial(data=sliced_df, _config_stack=[episode_config])"
    Env->>Trial: "reset()"
    Env->>Trial: "sample(get_new, sample_type, b_alpha, b_beta)"
    Trial->>Trial: "_sample_interval(train/test_interval)"
    Trial-->>Episode: "new BTgymEpisode(data=sliced_df)"
    Env->>Episode: "to_btfeed()"
    Episode-->>BT: "{data_name: PandasDirectData}"
    BT-->>Env: "feeds injected into bt.Cerebro"
```

Sources: [btgym/datafeed/base.py:538-645](), [btgym/datafeed/derivative.py:63-108](), [btgym/datafeed/base.py:505-536]()

---

## Metadata Propagation

Each sampled object carries a `metadata` dict. After any `sample()` call, the returned object's metadata is populated:

| Key | Value |
|---|---|
| `sample_num` | Sequential counter of samples produced by this instance |
| `type` | `0` (train) or `1` (test) |
| `parent_sample_num` | `sample_num` of the parent object |
| `parent_sample_type` | `type` of the parent object |
| `first_row` | Start row index in parent DataFrame |
| `last_row` | End row index in parent DataFrame |

This metadata propagates through the hierarchy and is accessible from the episode level, allowing the RL algorithm to distinguish train vs. test contexts.

Sources: [btgym/datafeed/base.py:635-639](), [btgym/datafeed/base.py:730-737]()

---

## Related Systems

- **BTgymDataFeedServer** ([BTgymDataFeedServer](#3.2)): Runs the Domain object in a subprocess, serves `sample()` results to multiple BTgymEnv workers over ZMQ, and manages `global_timestamp`.
- **BTgymMultiData** ([Multi-Asset and Casual Data Feeds](#3.3)): Wraps multiple `BTgymBaseData` streams, synchronizing their time indices before sampling.
- **BTgymCasualDataDomain / BTgymCasualTrial** ([Multi-Asset and Casual Data Feeds](#3.3)): Enforce strict time ordering using `global_timestamp` to prevent data leakage in multi-worker setups.

---

# Page: BTgymDataFeedServer

# BTgymDataFeedServer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/datafeed/base.py](btgym/datafeed/base.py)
- [btgym/datafeed/derivative.py](btgym/datafeed/derivative.py)
- [btgym/datafeed/multi.py](btgym/datafeed/multi.py)
- [btgym/datafeed/stateful.py](btgym/datafeed/stateful.py)
- [btgym/dataserver.py](btgym/dataserver.py)
- [btgym/server.py](btgym/server.py)

</details>



## Purpose and Scope

`BTgymDataFeedServer` is the shared data-serving subprocess that isolates dataset management from the Backtrader simulation workers. A single instance holds the loaded dataset, performs trial sampling, maintains a global simulation timestamp, and serves any number of concurrent `BTgymServer` workers over ZMQ.

This page covers:
- The internal run-loop and ZMQ command protocol
- The `_get_data` and `_get_info` request/response contracts
- Global timestamp tracking and the broadcast message mechanism
- How multiple `BTgymServer` workers coordinate through a single data server

For how the dataset hierarchy (Domain → Trial → Episode) works, see page [3.1](#3.1). For how `BTgymServer` uses the Backtrader Cerebro engine and the `_BTgymAnalyzer`, see page [2.2](#2.2). For multi-asset data and the casual (time-leakage-safe) variant, see page [3.3](#3.3).

---

## Deployment Context

`BTgymDataFeedServer` is started once per training run. All `BTgymServer` workers (one per parallel environment) connect to it as REQ clients. The environment-facing side (`BTgymEnv` → `BTgymServer`) is completely separate from the data-facing side (`BTgymServer` → `BTgymDataFeedServer`).

**Process topology diagram**

```mermaid
graph TD
    envA["BTgymEnv (worker 0)"]
    envB["BTgymEnv (worker 1)"]
    envN["BTgymEnv (worker N)"]
    srvA["BTgymServer (worker 0)\nREP socket on network_address_0"]
    srvB["BTgymServer (worker 1)\nREP socket on network_address_1"]
    srvN["BTgymServer (worker N)\nREP socket on network_address_N"]
    dfs["BTgymDataFeedServer\nREP socket on data_network_address"]
    dataset["dataset\nBTgymBaseData subclass"]

    envA -->|"ZMQ REQ"| srvA
    envB -->|"ZMQ REQ"| srvB
    envN -->|"ZMQ REQ"| srvN
    srvA -->|"ZMQ REQ"| dfs
    srvB -->|"ZMQ REQ"| dfs
    srvN -->|"ZMQ REQ"| dfs
    dfs --- dataset
```

Sources: [btgym/dataserver.py:28-57](), [btgym/server.py:260-300]()

---

## Class Overview

`BTgymDataFeedServer` is defined in [btgym/dataserver.py:28-257]() and extends `multiprocessing.Process`.

| Attribute | Type | Description |
|---|---|---|
| `dataset` | `BTgymBaseData` subclass | The loaded domain dataset; holds all price data and sampling logic |
| `network_address` | `str` | ZMQ bind address, e.g. `tcp://127.0.0.1:5557` |
| `broadcast_message` | `any` | Arbitrary metadata value broadcast to all workers alongside the timestamp |
| `dataset_stat` | `pd.DataFrame` | Summary statistics computed once at startup via `dataset.describe()` |
| `local_step` | `int` | Count of samples served since last reset |
| `log_level` | `int` | logbook level |
| `task` | `int` | Instance identifier used in log names |

Constructor signature [btgym/dataserver.py:37-57]():

```python
BTgymDataFeedServer(
    dataset=None,          # BTgymBaseData (or subclass) instance
    network_address=None,  # ZMQ REP bind address
    log_level=None,
    task=0
)
```

---

## Run-Loop and Startup

`run()` ([btgym/dataserver.py:103-257]()) is the process entry point, called automatically when `server.start()` is invoked. On startup it:

1. Configures a `logbook` logger.
2. Creates a ZMQ `REP` socket and binds it to `network_address`.
3. Calls `dataset.read_csv()` if data has not yet been loaded.
4. Calls `dataset.describe()` to compute and cache `dataset_stat`.
5. Enters the main dispatch loop, blocking on `socket.recv_pyobj()`.

```mermaid
flowchart TD
    start["run()"]
    init["bind ZMQ REP socket\nread_csv()\ndescribe() -> dataset_stat"]
    recv["socket.recv_pyobj()"]
    check["'ctrl' key present?"]
    dispatch["dispatch on service_input['ctrl']"]
    unknown["send control-key hint"]
    no_ctrl["send error message"]

    start --> init --> recv
    recv --> check
    check -->|"yes"| dispatch
    check -->|"no"| no_ctrl
    no_ctrl --> recv
    dispatch --> recv
```

Sources: [btgym/dataserver.py:103-132]()

---

## ZMQ Command Protocol

All messages are Python objects serialized with `send_pyobj` / `recv_pyobj`. The server uses a strict REQ/REP pattern: every received message must be paired with exactly one reply before the next message is read.

Every request must be a `dict` containing a `'ctrl'` key. Responses vary per command.

### Command Reference

| `ctrl` value | Sent by | Description | Response |
|---|---|---|---|
| `_stop` | `BTgymServer` / env teardown | Shut down the server process | `{'ctrl': 'Exiting.'}` then socket close |
| `_reset_data` | `BTgymEnv` (data master) | Reset dataset with optional `kwargs` | `{'ctrl': 'Reset with kwargs: ...'}` |
| `_get_data` | `BTgymServer.get_trial()` | Sample a Trial from the dataset | `{'sample': …, 'stat': …, 'origin': 'data_server', 'timestamp': …}` or "not ready" dict |
| `_get_info` | `BTgymServer.get_dataset_stat()` | Retrieve dataset metadata | `{'dataset_stat': …, 'dataset_columns': …, 'pid': …, 'dataset_is_ready': …, 'data_names': …}` |
| `_set_broadcast_message` | `_BTgymAnalyzer.send_env_response()` | Advance global timestamp and set broadcast payload | status string |
| `_get_global_time` | `BTgymServer.get_global_time()` | Query current global timestamp | `{'timestamp': <float POSIX>}` |
| `_get_broadcast_message` | `BTgymServer.get_broadcast_message()` | Query timestamp + broadcast payload | `{'timestamp': …, 'broadcast_message': …}` |
| anything else | — | Unknown command | `{'ctrl': 'waiting for control keys: ...'}` |

Sources: [btgym/dataserver.py:134-257]()

### `_get_data` Response Structure

When the dataset is ready, [btgym/dataserver.py:174-191]() returns:

```python
{
    'sample':    <BTgymDataTrial instance>,   # ready-to-use Trial object
    'stat':      <pd.DataFrame>,              # dataset_stat
    'origin':    'data_server',
    'timestamp': <float>,                     # dataset.global_timestamp at sample time
}
```

When the dataset has not yet been reset, the server returns:

```python
{'ctrl': 'Dataset not ready, waiting for control key <_reset_data>'}
```

`BTgymServer.get_trial()` detects this condition and retries for up to `wait_for_data_reset` seconds (default 300 s) with a random backoff [btgym/server.py:366-403]().

### `_get_info` Response Structure

[btgym/dataserver.py:194-205]():

```python
{
    'dataset_stat':     <pd.DataFrame>,
    'dataset_columns':  list(dataset.names),
    'pid':              <int>,
    'dataset_is_ready': <bool>,
    'data_names':       dataset.data_names,
}
```

---

## `get_data()` Method

[btgym/dataserver.py:63-101]() is the internal sampling helper, called by the `_get_data` handler.

Key behavior:

- If `sample_config` is `None`, samples with `default_sample_config` at the current `global_timestamp`.
- If `sample_config['timestamp']` is `None`, it is set to `0`.
- If the provided timestamp is **earlier** than `dataset.global_timestamp`, it is silently replaced with the current global value — this prevents sampling from the past.
- Increments `local_step` on each successful sample.
- Returns `None` if the dataset is not ready.

```mermaid
flowchart TD
    enter["get_data(sample_config)"]
    ready{"dataset.is_ready?"}
    none["return None"]
    has_config{"sample_config\nprovided?"}
    ts_none{"timestamp\nis None?"}
    ts_old{"timestamp <\nglobal_timestamp?"}
    set0["set timestamp = 0"]
    refresh["set timestamp =\ndataset.global_timestamp"]
    sample["dataset.sample(**sample_config)"]
    default["dataset.sample(**default_sample_config\nwith global_timestamp)"]
    incr["local_step += 1\nreturn sample"]

    enter --> ready
    ready -->|"no"| none
    ready -->|"yes"| has_config
    has_config -->|"yes"| ts_none
    has_config -->|"no"| default
    ts_none -->|"yes"| set0
    ts_none -->|"no"| ts_old
    set0 --> ts_old
    ts_old -->|"yes"| refresh
    ts_old -->|"no"| sample
    refresh --> sample
    sample --> incr
    default --> incr
```

Sources: [btgym/dataserver.py:63-101]()

---

## Global Timestamp Management

`dataset.global_timestamp` is a POSIX `float` that represents how far in simulated time the training run has progressed. It serves as a lower bound on where new episodes may begin, preventing workers from sampling data that has already been "seen" by the leading worker.

### How the Timestamp Advances

Only one `BTgymServer` worker is designated as the **broadcaster** (`can_broadcast = True` on its strategy). After each environment step, `_BTgymAnalyzer.send_env_response()` [btgym/server.py:94-132]() sends a `_set_broadcast_message` command to the data server:

```python
self.data_socket.send_pyobj({
    'ctrl': '_set_broadcast_message',
    'timestamp': global_timestamp,       # from strategy._get_timestamp()
    'broadcast_message': broadcast_info, # from strategy._get_broadcast_info()
})
```

The data server processes this in [btgym/dataserver.py:208-228]():

- If the incoming timestamp is **earlier** than `dataset.global_timestamp`, the update is **rejected** — the server logs a warning and does not change its state. This enforces forward-only time progression.
- Otherwise, `dataset.global_timestamp` and `self.broadcast_message` are both updated atomically.

### Timestamp Propagation to New Samples

When `BTgymServer` calls `get_trial()`, it first retrieves the current broadcast message and timestamp via `get_broadcast_message()`, then passes the timestamp into `sample_config['trial_config']` and `sample_config['episode_config']` [btgym/server.py:638-681](). The `get_data()` method on the server side then enforces this constraint as described above.

```mermaid
sequenceDiagram
    participant strat as "Strategy (broadcaster)"
    participant analyzer as "_BTgymAnalyzer"
    participant srv as "BTgymServer"
    participant dfs as "BTgymDataFeedServer"
    participant ds as "dataset"

    strat->>analyzer: "step completes"
    analyzer->>dfs: "_set_broadcast_message {timestamp, broadcast_message}"
    dfs->>ds: "dataset.global_timestamp = timestamp"
    dfs-->>analyzer: "ack"

    Note over srv: "next episode reset"
    srv->>dfs: "_get_broadcast_message"
    dfs-->>srv: "{timestamp, broadcast_message}"
    srv->>dfs: "_get_data {kwargs with timestamp}"
    dfs->>ds: "dataset.sample(**config)"
    ds-->>dfs: "trial sample"
    dfs-->>srv: "{sample, stat, origin, timestamp}"
```

Sources: [btgym/server.py:94-132](), [btgym/server.py:636-664](), [btgym/dataserver.py:208-242]()

---

## Broadcast Message

`broadcast_message` is an opaque payload stored alongside `global_timestamp`. It is populated by `strategy._get_broadcast_info()` and passed down from the broadcaster worker. Non-broadcasting workers retrieve it via `get_broadcast_message()` before each episode reset and inject it into the cerebro strategy parameters [btgym/server.py:653-654]():

```python
sample_config['trial_config']['broadcast_message'] = current_broadcast_message
sample_config['episode_config']['broadcast_message'] = current_broadcast_message
```

This allows the leading worker to communicate arbitrary state (e.g. curriculum difficulty, domain shift signals) to all parallel workers at episode boundaries, without direct inter-worker communication.

Sources: [btgym/server.py:459-479](), [btgym/server.py:638-654](), [btgym/dataserver.py:235-241]()

---

## How BTgymServer Clients Use the Data Server

`BTgymServer` communicates with `BTgymDataFeedServer` through its `data_socket` — a ZMQ `REQ` socket. Helper methods encapsulate each command:

| `BTgymServer` method | Command sent | Purpose |
|---|---|---|
| `get_trial(**reset_kwargs)` | `_get_data` | Sample a new Trial; handles "not ready" retry loop |
| `get_dataset_stat()` | `_get_info` | Fetch dataset metadata for strategy params |
| `get_global_time()` | `_get_global_time` | Fetch current simulation clock |
| `get_broadcast_message()` | `_get_broadcast_message` | Fetch clock + broadcast payload before episode start |
| `_BTgymAnalyzer.send_env_response()` | `_set_broadcast_message` | Advance the clock after each step (broadcaster only) |

The static method `BTgymServer._comm_with_timeout()` [btgym/server.py:297-338]() wraps every data-server exchange with send/receive timeouts, returning a status dict rather than raising immediately.

Connection establishment at startup [btgym/server.py:521-536]():

```
BTgymServer sends: {'ctrl': 'ping!'}
BTgymDataFeedServer replies: control-key hint message
```

Sources: [btgym/server.py:340-479](), [btgym/server.py:521-536]()

---

## Slave Environment Data Path

When `data_master=False` in `BTgymEnv`, the environment connects to a master `BTgymServer` rather than directly to `BTgymDataFeedServer`. In this case the master `BTgymServer` handles `_get_data` and `_get_info` requests itself by forwarding its own cached `trial_sample` and `dataset_stat` [btgym/server.py:414-435](), [btgym/server.py:586-597]():

```mermaid
flowchart LR
    slave["BTgymEnv (slave)\ndata_master=False"]
    master_srv["BTgymServer (master)\nacts as data proxy"]
    dfs["BTgymDataFeedServer"]
    ds["dataset"]

    slave -->|"_get_data / _get_info"| master_srv
    master_srv -->|"_get_data (on trial reset)"| dfs
    dfs --- ds
    master_srv -->|"get_trial_message()\ncached trial_sample"| slave
```

Sources: [btgym/server.py:414-435](), [btgym/server.py:586-597]()

---

## `_reset_data` Lifecycle

Before any sampling can occur, the dataset must be reset. `BTgymEnv` (the data master) sends `_reset_data` with optional kwargs that are forwarded directly to `dataset.reset()`. The `global_timestamp` on `dataset` is set during this reset call, typically to the start of the dataset or a frozen split point.

[btgym/dataserver.py:152-171]():

```
Receive: {'ctrl': '_reset_data', 'kwargs': {...}}
Call:    self.dataset.reset(**kwargs)
Log:     initial global_time set to <datetime> / stamp <float>
Reset:   self.local_step = 0
Send:    {'ctrl': 'Reset with kwargs: ...'}
```

Until this happens, any `_get_data` request returns the "Dataset not ready" response.

Sources: [btgym/dataserver.py:152-171](), [btgym/datafeed/base.py:314-414]()

---

# Page: Multi-Asset and Casual Data Feeds

# Multi-Asset and Casual Data Feeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/policy/meta.py](btgym/algorithms/policy/meta.py)
- [btgym/datafeed/base.py](btgym/datafeed/base.py)
- [btgym/datafeed/casual.py](btgym/datafeed/casual.py)
- [btgym/datafeed/derivative.py](btgym/datafeed/derivative.py)
- [btgym/datafeed/multi.py](btgym/datafeed/multi.py)
- [btgym/datafeed/stateful.py](btgym/datafeed/stateful.py)
- [btgym/datafeed/test_casual_data.py](btgym/datafeed/test_casual_data.py)
- [btgym/dataserver.py](btgym/dataserver.py)
- [btgym/research/casual/__init__.py](btgym/research/casual/__init__.py)
- [btgym/research/casual/aac.py](btgym/research/casual/aac.py)
- [btgym/research/encoder_test/aac.py](btgym/research/encoder_test/aac.py)
- [btgym/research/encoder_test/networks.py](btgym/research/encoder_test/networks.py)
- [examples/multi_discrete_setup_intro.ipynb](examples/multi_discrete_setup_intro.ipynb)
- [examples/portfolio_setup_BETA.ipynb](examples/portfolio_setup_BETA.ipynb)

</details>



This page documents two specialized data feed subsystems: **`BTgymMultiData`** for synchronized multi-stream asset data, and **`BTgymCasualDataDomain`** / **`BTgymCasualTrial`** for time-aware sampling that prevents data leakage during training. These two mechanisms are independent but are commonly combined together in multi-asset setups.

For a general explanation of the single-stream `Domain → Trial → Episode` hierarchy, see [3.1](#3.1). For the data server that delivers samples to workers, see [3.2](#3.2).

---

## BTgymMultiData

`BTgymMultiData` ([btgym/datafeed/multi.py:16-251]()) is a container that wraps multiple single-stream data feeds and keeps them synchronized during sampling. It does not inherit from `BTgymBaseData`; instead it holds an `OrderedDict` of single-stream instances and delegates operations to them.

### Construction

```
BTgymMultiData(
    data_class_ref=BTgymCasualDataDomain,
    data_config=data_config,       # OrderedDict: name → {filename, config}
    trial_params=...,
    episode_params=...,
    **shared_kwargs
)
```

The `data_config` argument is an `OrderedDict` mapping each data line name (e.g. `'USD'`, `'GBP'`) to a dictionary containing at least `filename` and optionally `config` for per-stream overrides. All shared keyword arguments (e.g. `trial_params`, `episode_params`) are applied to every stream uniformly.

| Parameter | Description |
|---|---|
| `data_class_ref` | Class to instantiate per stream (e.g. `BTgymCasualDataDomain`, `BTgymRandomDataDomain`) |
| `data_config` | `OrderedDict` of `{stream_name: {filename: ..., [config: {...}]}}` |
| `data_names` | Optional explicit list of stream names; inferred from `data_config` keys if `None` |
| `**kwargs` | Shared params forwarded to every stream instance |

Streams can be marked with `base: True` in their config entry to designate them as the **master stream**. If no stream is flagged, the first key in `data_config` becomes master.

Sources: [btgym/datafeed/multi.py:16-128]()

### Temporal Alignment via Index Intersection

`BTgymMultiData` enforces that all streams share the same timestamps. Both `read_csv()` and `reset()` compute the intersection of all stream indexes and truncate each stream's `data` DataFrame to only the shared records.

**`read_csv()`** flow [btgym/datafeed/multi.py:158-173]():
1. Call `stream.read_csv()` for each stream.
2. Compute `idx_intersected = indexes[0] ∩ indexes[1] ∩ ... ∩ indexes[n]`.
3. Truncate each `stream.data` to `idx_intersected`.

**`reset()`** flow [btgym/datafeed/multi.py:175-203]() performs the same intersection and additionally:
- Selects `master_data` if not already set.
- Propagates `global_timestamp` from `master_data`.

Sources: [btgym/datafeed/multi.py:158-203]()

### Synchronized Sampling

The core of `BTgymMultiData.sample()` [btgym/datafeed/multi.py:215-240]() is a two-phase approach:

1. **Sample master**: call `master_data.sample(**kwargs)` to get the canonical interval via `metadata['first_row']` and `metadata['last_row']`.
2. **Force-sample all streams**: for every stream (including master), call `stream.sample(interval=interval, force_interval=True, **kwargs)`.

This guarantees all streams return data for exactly the same row range. The returned object is a new `BTgymMultiData` instance whose `data` dict maps stream names to sampled `BTgymBaseData` instances.

**Diagram: BTgymMultiData class structure and sampling flow**

```mermaid
flowchart TD
    BMD["BTgymMultiData\n(btgym/datafeed/multi.py)"]
    DC["data: OrderedDict\nname → BTgymBaseData"]
    MD["master_data\n(first key or 'base' flag)"]
    BMD --> DC
    BMD --> MD

    subgraph "sample(**kwargs)"
        S1["master_data.sample(**kwargs)\n→ master_sample"]
        S2["extract interval\n[first_row, last_row]"]
        S3["for each stream:\nstream.sample(interval=interval,\nforce_interval=True)"]
        S4["return BTgymMultiData\nwith populated .data dict"]
        S1 --> S2 --> S3 --> S4
    end

    subgraph "reset(**kwargs)"
        R1["stream.reset() for all streams"]
        R2["compute index intersection"]
        R3["truncate stream.data to shared index"]
        R4["set global_timestamp from master_data"]
        R1 --> R2 --> R3 --> R4
    end
```

Sources: [btgym/datafeed/multi.py:215-251]()

### to_btfeed()

`BTgymMultiData.to_btfeed()` [btgym/datafeed/multi.py:242-251]() returns an `OrderedDict` of `{stream_name: bt.datafeed}`. Each entry is created by calling `stream.to_btfeed()` on the per-stream sample, then re-keying the result by the `data_config` name. The Backtrader `Cerebro` engine receives each entry as a separate named data line.

Sources: [btgym/datafeed/multi.py:242-251]()

---

## Casual Data Feeds

The "casual" (causal) data feed classes simulate an **online streaming** environment by maintaining a sliding `global_timestamp`. This prevents data leakage: the agent trains only on data that would have been available at a given point in time, and evaluates on data that follows it.

There are two classes:

| Class | File | Role |
|---|---|---|
| `BTgymCasualDataDomain` | `btgym/datafeed/casual.py` | Top-level domain; manages `global_timestamp` and source/target trial split |
| `BTgymCasualTrial` | `btgym/datafeed/casual.py` | Intermediate trial; uses `global_timestamp` to determine exact train/test episode intervals |

### Conceptual Model

At any moment, the dataset is logically divided by `global_timestamp` into:

- **Source domain** (past): all data strictly before `global_timestamp`. Trials sampled here are used for training and may be sampled repeatedly.
- **Target domain** (future): the trial whose test period starts at or after `global_timestamp`. This is the single "current" trial for evaluation.

As the agent evaluates target episodes, `global_timestamp` is advanced to reflect newly observed data, progressively expanding the source domain.

**Diagram: Data partitioning by global_timestamp in BTgymCasualDataDomain**

```mermaid
timeline
    title "Dataset timeline with global_timestamp"
    section "Source (Train) Domain"
        "data_start" : "Trials sampled freely for training"
    section "Target (Test) Domain"
        "global_timestamp" : "Test episode starts here"
        "data_end" : "Future data"
```

Sources: [btgym/datafeed/casual.py:234-254]()

### BTgymCasualDataDomain

`BTgymCasualDataDomain` [btgym/datafeed/casual.py:234-545]() extends `BTgymRandomDataDomain` and overrides:
- `trial_class_ref = BTgymCasualTrial` (uses time-aware trial instead of `BTgymDataTrial`)
- `_reset()` — sets `start_timestamp` and `final_timestamp` relative to `sample_num_records`
- `set_global_timestamp()` — enforces monotonicity; no backward time movement is allowed
- `get_global_index()` — returns the data row index corresponding to `global_timestamp`
- `get_intervals()` — computes source/target sampling intervals from `global_timestamp`
- `sample()` — dispatches to source or target interval based on `sample_type`

#### Constructor

```
BTgymCasualDataDomain(
    filename,
    trial_params,
    episode_params,
    frozen_time_split=None,   # dict: {year, month, day} to fix global_timestamp
    name='TimeDataDomain',
    data_names=('default_asset',),
    **kwargs
)
```

The constructor passes `target_period=episode_params['sample_duration']` to the parent, making each "target" trial span exactly one episode duration. `trial_params['start_00']` is forced to `False`.

Sources: [btgym/datafeed/casual.py:258-320]()

#### `_reset()` specifics

Unlike the base class, `BTgymCasualDataDomain._reset()` [btgym/datafeed/casual.py:420-474]() computes boundaries differently:

```
start_timestamp = data.index[sample_num_records]       # first valid start (needs full trial in past)
final_timestamp = data.index[-test_num_records]        # last valid start (needs full test ahead)
```

This ensures every sampled trial can always produce a complete train and test episode.

Sources: [btgym/datafeed/casual.py:448-451]()

#### `get_intervals()` logic

[btgym/datafeed/casual.py:370-418]()

```
current_index = get_global_index()  # row at global_timestamp

# Source (train) domain:
if expanding:
    train_interval = [0, current_index]
else:
    train_interval = [current_index - sample_num_records, current_index]

# Target (test) domain:
test_interval = [current_index - train_num_records, current_index + test_num_records]
```

The test interval is centred around `global_timestamp` such that the test period starts at or after current time.

#### `set_global_timestamp()` enforcement

[btgym/datafeed/casual.py:323-354]()

- If `frozen_split_timestamp` is set, `global_timestamp` is pinned to that value.
- Otherwise, `global_timestamp` can only increase: if `timestamp < global_timestamp`, the update is silently ignored.
- Attempting to set `timestamp > final_timestamp` raises `AssertionError`.

Sources: [btgym/datafeed/casual.py:323-418]()

### BTgymCasualTrial

`BTgymCasualTrial` [btgym/datafeed/casual.py:11-231]() extends `BTgymDataTrial` and adds time-awareness at the trial level. It is used as the nested `trial_class_ref` inside `BTgymCasualDataDomain`.

Key method overrides:

| Method | Behaviour |
|---|---|
| `set_global_timestamp(timestamp)` | Validates timestamp is within data bounds; respects `frozen_split_timestamp` |
| `get_global_index()` | Returns row index for `global_timestamp` using `backfill` search |
| `get_intervals()` | For **target** trial: `train=[0, current_index]`, `test=[current_index+1, total-1]`; for **source** trial: standard split |
| `sample(...)` | Computes intervals via `get_intervals()`, then calls `_sample_aligned_interval()` for test episodes when trial is target |

For target trial test episodes, `align_left=True` means the episode is placed **as close to `global_timestamp` as possible** — i.e., it starts at the earliest permissible point after the current time.

Sources: [btgym/datafeed/casual.py:11-231]()

### frozen_time_split

Both `BTgymCasualDataDomain` and `BTgymCasualTrial` support a `frozen_time_split` parameter (a `dict` of `{year, month, day}`). When set, `global_timestamp` is locked to that date after `reset()`, creating a fixed train/test boundary. This is useful for deterministic backtesting without the sliding window behaviour.

```python
dataset = BTgymMultiData(
    ...
    frozen_time_split={'year': 2017, 'month': 3, 'day': 1},
)
```

Sources: [btgym/datafeed/casual.py:452-458](), [examples/multi_discrete_setup_intro.ipynb:252-253]()

---

## Class Relationships

**Diagram: Full class hierarchy for multi-asset and casual data feeds**

```mermaid
classDiagram
    class BTgymBaseData {
        +global_timestamp
        +set_global_timestamp(timestamp)
        +reset()
        +sample()
        +to_btfeed()
    }
    class BTgymRandomDataDomain {
        +trial_class_ref
        +episode_class_ref
        +_sample_interval()
    }
    class BTgymDataTrial {
        +sample()
    }
    class BTgymEpisode {
        +to_btfeed()
    }
    class BTgymCasualDataDomain {
        +trial_class_ref = BTgymCasualTrial
        +global_timestamp
        +set_global_timestamp()
        +get_global_index()
        +get_intervals()
        +_reset()
        +sample(sample_type, timestamp)
    }
    class BTgymCasualTrial {
        +set_global_timestamp()
        +get_global_index()
        +get_intervals()
        +sample(sample_type, timestamp, align_left)
    }
    class BTgymMultiData {
        +data: OrderedDict
        +master_data
        +data_names
        +global_timestamp
        +read_csv()
        +reset()
        +sample()
        +to_btfeed()
        +set_global_timestamp()
    }

    BTgymBaseData <|-- BTgymRandomDataDomain
    BTgymBaseData <|-- BTgymDataTrial
    BTgymBaseData <|-- BTgymEpisode
    BTgymRandomDataDomain <|-- BTgymCasualDataDomain
    BTgymDataTrial <|-- BTgymCasualTrial
    BTgymMultiData o-- BTgymCasualDataDomain : "data[key]"
    BTgymCasualDataDomain ..> BTgymCasualTrial : "trial_class_ref"
    BTgymCasualTrial ..> BTgymEpisode : "nested_class_ref"
```

Sources: [btgym/datafeed/multi.py:16-100](), [btgym/datafeed/casual.py:11-313](), [btgym/datafeed/derivative.py:25-110]()

---

## How the Two Systems Work Together

In practice, `BTgymMultiData` is configured with `BTgymCasualDataDomain` as its `data_class_ref`. This creates one `BTgymCasualDataDomain` instance per data line, all sharing the same `trial_params` and `episode_params`.

**Diagram: Request flow from BTgymDataFeedServer through BTgymMultiData to individual streams**

```mermaid
sequenceDiagram
    participant DS as "BTgymDataFeedServer"
    participant BMD as "BTgymMultiData"
    participant MAS as "master_data\n(BTgymCasualDataDomain)"
    participant S1 as "stream[USD]\n(BTgymCasualDataDomain)"
    participant SN as "stream[CHF]\n(BTgymCasualDataDomain)"

    DS->>BMD: "sample(sample_type, timestamp)"
    BMD->>MAS: "sample(sample_type, timestamp)"
    MAS-->>BMD: "master_sample (with first_row, last_row)"
    BMD->>S1: "sample(interval=[first_row,last_row],\nforce_interval=True)"
    S1-->>BMD: "episode_USD"
    BMD->>SN: "sample(interval=[first_row,last_row],\nforce_interval=True)"
    SN-->>BMD: "episode_CHF"
    BMD-->>DS: "BTgymMultiData sample\n{USD: episode_USD, CHF: episode_CHF}"
```

Sources: [btgym/datafeed/multi.py:215-240](), [btgym/dataserver.py:63-101]()

---

## global_timestamp Propagation

`global_timestamp` flows through the system as follows:

1. **`BTgymDataFeedServer`**: holds a reference to the dataset and tracks `dataset.global_timestamp`. On `_set_broadcast_message`, it updates `dataset.global_timestamp` only if the new value is strictly greater [btgym/dataserver.py:208-227]().
2. **`BTgymCasualDataDomain.set_global_timestamp()`**: validates and updates; no backward time [btgym/datafeed/casual.py:323-354]().
3. **`BTgymMultiData.set_global_timestamp()`**: delegates to all individual streams [btgym/datafeed/multi.py:206-210]().
4. **`BTgymCasualTrial.set_global_timestamp()`**: further validates at trial level for target trials [btgym/datafeed/casual.py:36-70]().

The training algorithm (e.g. `CA3C` in [btgym/research/casual/aac.py:194]()) reads `global_timestamp` from completed episode metadata and sends it back to the data server, which then advances the domain's clock forward.

Sources: [btgym/dataserver.py:208-227](), [btgym/datafeed/casual.py:323-354](), [btgym/datafeed/multi.py:206-210]()

---

## Sampling Interval Summary

The table below summarises what each class returns for `sample_type=0` (train) and `sample_type=1` (test):

| Class | `sample_type=0` | `sample_type=1` |
|---|---|---|
| `BTgymRandomDataDomain` | Random interval in `train_interval` | Random interval in `test_interval` |
| `BTgymCasualDataDomain` | Interval in past (before `global_timestamp`) | Interval overlapping `global_timestamp` on the right |
| `BTgymCasualTrial` | Uniform sample from `[0, current_index]` | Left-aligned sample starting at or after `global_timestamp` |

Sources: [btgym/datafeed/casual.py:476-545](), [btgym/datafeed/casual.py:143-231]()

---

## Configuration Example

From [examples/multi_discrete_setup_intro.ipynb:226-253]():

```python
data_config = OrderedDict([
    ('USD', {'filename': './data/DAT_ASCII_EURUSD_M1_2017.csv'}),
    ('GBP', {'filename': './data/DAT_ASCII_EURGBP_M1_2017.csv'}),
    ('JPY', {'filename': './data/DAT_ASCII_EURJPY_M1_2017.csv'}),
    ('CHF', {'filename': './data/DAT_ASCII_EURCHF_M1_2017.csv'}),
])

dataset = BTgymMultiData(
    data_class_ref=BTgymCasualDataDomain,
    data_config=data_config,
    trial_params=dict(
        start_weekdays={0, 1, 2, 3, 4, 5, 6},
        sample_duration={'days': 30, 'hours': 0, 'minutes': 0},
        start_00=False,
        time_gap={'days': 15, 'hours': 0},
        test_period={'days': 7, 'hours': 0, 'minutes': 0},
        expanding=True,
    ),
    episode_params=dict(
        start_weekdays={0, 1, 2, 3, 4, 5, 6},
        sample_duration={'days': 2, 'hours': 23, 'minutes': 55},
        start_00=False,
        time_gap={'days': 2, 'hours': 15},
    ),
    frozen_time_split={'year': 2017, 'month': 3, 'day': 1},
)
```

This creates four `BTgymCasualDataDomain` instances (one per currency pair), each with a 30-day trial window and 7-day test period, frozen at 2017-03-01. Because `USD` is the first key, it becomes `master_data` by default.

The resulting `dataset` is passed directly to `MultiDiscreteEnv` or `PortfolioEnv` as its `dataset` argument. These environments know how to call `dataset.reset()` and `dataset.sample()` and forward the result to the Backtrader engine via `dataset.to_btfeed()`.

Sources: [examples/multi_discrete_setup_intro.ipynb:226-253](), [examples/portfolio_setup_BETA.ipynb:182-199]()

---

# Page: Synthetic Data Generators

# Synthetic Data Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/misc_utils.py](btgym/research/misc_utils.py)
- [btgym/research/model_based/datafeed/ou.py](btgym/research/model_based/datafeed/ou.py)
- [btgym/research/model_based/model/__init__.py](btgym/research/model_based/model/__init__.py)
- [btgym/research/strategy_gen_5/base.py](btgym/research/strategy_gen_5/base.py)

</details>



## Purpose and Scope

This page documents the synthetic data generation subsystem in `btgym/research/model_based/datafeed/`, which produces procedurally generated price trajectories for use as training data. The generators in this subsystem all follow the same structural pattern: synthetic data is served during training episodes while real historical CSV data is served during test episodes.

This subsystem lives entirely within the `btgym.research` package, which has experimental status. For documentation on the underlying real-data feed hierarchy (domains, trials, episodes), see [Data Hierarchy: Dataset, Domain, Trial, Episode](#3.1). For synchronized multi-asset feeds backed by real data only, see [Multi-Asset and Casual Data Feeds](#3.3). For the stochastic process models themselves (OUProcess, BivariateTSModel, SSA), see [Stochastic Process Models](#7.1.1).

---

## Architecture Overview

The synthetic generator classes wrap two data sources behind a single `sample()` interface. Callers request a sample with `sample_type=0` (train) or `sample_type=1` (test); the generator selects the appropriate backend.

**Class hierarchy and data-flow diagram**

```mermaid
graph TD
    BaseCombinedDataSet["BaseCombinedDataSet\n(datafeed/base.py)"]
    BasePairCombinedDataSet["BasePairCombinedDataSet\n(datafeed/base.py)"]
    BasePairDataGenerator["BasePairDataGenerator\n(datafeed/base.py)"]

    UniformOUGenerator["UniformOUGenerator"]
    LogUniformOUGenerator["LogUniformOUGenerator"]
    OUGenerator["OUGenerator"]
    PairWaveModelDataSet["PairWaveModelDataSet"]

    PairOUDataSet["PairOUDataSet"]
    PairWaveModelGenerator["PairWaveModelGenerator"]

    BaseCombinedDataSet --> UniformOUGenerator
    BaseCombinedDataSet --> LogUniformOUGenerator
    BaseCombinedDataSet --> OUGenerator
    BaseCombinedDataSet --> PairWaveModelDataSet

    BasePairCombinedDataSet --> PairOUDataSet
    BasePairDataGenerator --> PairWaveModelGenerator

    ou_fn["ornshtein_uhlenbeck_process_fn\n(model/stochastic.py)"]
    weiner_fn["weiner_process_fn\n(model/stochastic.py)"]
    wave_fn["coupled_wave_pair_generator_fn\n(model/stochastic.py)"]

    UniformOUGenerator --> ou_fn
    LogUniformOUGenerator --> ou_fn
    OUGenerator --> ou_fn
    PairOUDataSet --> ou_fn
    PairOUDataSet --> weiner_fn
    PairWaveModelGenerator --> wave_fn
    PairWaveModelDataSet --> PairWaveModelGenerator
```

Sources: [btgym/research/model_based/datafeed/ou.py:1-31]()

---

## Stochastic Process Functions

All generators delegate actual trajectory generation to functions defined in `btgym/research/model_based/model/stochastic.py`. These are plain functions (not classes) and are injected into generator objects at construction time.

| Function | Generator fn | Parameters fn (uniform) | Parameters fn (log-uniform) |
|---|---|---|---|
| Ornstein-Uhlenbeck | `ornshtein_uhlenbeck_process_fn` | `ornshtein_uhlenbeck_uniform_parameters_fn` | `ornshtein_uhlenbeck_log_uniform_parameters_fn` |
| Wiener process | `weiner_process_fn` | `weiner_process_uniform_parameters_fn` | — |
| Coupled wave pair | `coupled_wave_pair_generator_fn` | `base_random_uniform_parameters_fn` | — |

Parameters functions return a dictionary of keyword arguments that are forwarded to the corresponding generator function. Each can accept either a fixed float or a `[low, high]` interval; when an interval is given, a value is drawn from the specified distribution before each episode.

Sources: [btgym/research/model_based/datafeed/ou.py:25-28]()

---

## Single-Asset OU Generators

These three classes generate a single synthetic price line using the Ornstein-Uhlenbeck (OU) process. All inherit from `BaseCombinedDataSet`.

### `UniformOUGenerator`

[btgym/research/model_based/datafeed/ou.py:33-68]()

Parameters `mu`, `lambda`, `sigma`, and `x0` are each drawn **uniformly** from the supplied interval on every training episode.

**Constructor parameters:**

| Parameter | Type | Description |
|---|---|---|
| `ou_mu` | float or [float, float] | Mean (attractor) of the OU process |
| `ou_lambda` | float or [float, float] | Mean-reversion rate |
| `ou_sigma` | float or [float, float] | Volatility |
| `ou_x0` | float or [float, float] or None | Starting value |

### `LogUniformOUGenerator`

[btgym/research/model_based/datafeed/ou.py:71-107]()

Identical to `UniformOUGenerator`, except the `lambda` (mean-reversion rate) parameter is drawn from a **log-uniform** distribution instead of a uniform one. This is useful when `lambda` spans several orders of magnitude.

Uses `ornshtein_uhlenbeck_log_uniform_parameters_fn` for parameter sampling.

### `OUGenerator`

[btgym/research/model_based/datafeed/ou.py:110-142]()

A lower-level variant that accepts a caller-supplied `generator_parameters_fn` callable. The callable must accept no arguments and return a dict with keys `l`, `mu`, `sigma`. This is useful for custom parameter distributions not covered by the uniform or log-uniform variants.

---

## Paired-Asset Generators

These classes generate **two correlated synthetic price lines** simultaneously, intended for pairs trading research.

### `PairOUDataSet`

[btgym/research/model_based/datafeed/ou.py:145-212]()

Constructs a paired dataset where the two synthetic price lines are derived from two independent stochastic processes combined additively:

```
line1 = Wiener_trajectory + 0.5 * OU_trajectory
line2 = Wiener_trajectory - 0.5 * OU_trajectory
```

This produces a cointegrated pair: both lines share a common stochastic trend (Wiener) while the spread between them is mean-reverting (OU).

**Constructor parameters:**

| Parameter | Type | Description |
|---|---|---|
| `assets_filenames` | dict of str→str | Test data filenames (exactly two) |
| `ou_mu`, `ou_lambda`, `ou_sigma` | float or interval | OU process parameters |
| `weiner_delta` | float or interval | Wiener process speed |
| `x0` | float or interval | Wiener starting value |
| `spread_alpha`, `spread_beta` | float | Beta distribution shape for OHLC spread |
| `spread_min`, `spread_max` | float | Range of OHLC high-low spread |

Internally, two `process_config` dicts are assembled and forwarded to `BasePairCombinedDataSet`:

- `process_1_config`: Wiener process via `weiner_process_fn` + `weiner_process_uniform_parameters_fn`, with OHLC spread generated by `base_spread_generator_fn`
- `process_2_config`: OU process via `ornshtein_uhlenbeck_process_fn` + `ornshtein_uhlenbeck_uniform_parameters_fn`

Sources: [btgym/research/model_based/datafeed/ou.py:145-212]()

---

### `PairWaveModelGenerator`

[btgym/research/model_based/datafeed/ou.py:215-353]()

A more realistic OHLC model. Uses a single call to `coupled_wave_pair_generator_fn` to produce **two correlated OHLC trajectories** at once. The output is shaped `[2, 4, num_points]` and mapped directly to OHLC columns for each asset.

**OHLC column mapping:**

| Raw output field | OHLC columns |
|---|---|
| `mean` | `open`, `mid` |
| `maximum` | `high`, `ask` |
| `minimum` | `low`, `bid` |
| `last` | `close` |

[btgym/research/model_based/datafeed/ou.py:241-249]()

The `generate_data` method [btgym/research/model_based/datafeed/ou.py:251-285]() calls the generator function, splits the output into two DataFrames, and assigns the appropriate DatetimeIndex from the underlying real data object (so timestamps remain valid even for synthetic data).

The `sample()` method [btgym/research/model_based/datafeed/ou.py:287-353]() overrides the base implementation to call `generate_data` using a single shared parameter draw, ensuring the two synthetic asset lines are generated from the same stochastic model instance.

### `PairWaveModelDataSet`

[btgym/research/model_based/datafeed/ou.py:356-441]()

A `BaseCombinedDataSet` subclass that wires `PairWaveModelGenerator` (for train) against `BTgymMultiData` backed by CSV files (for test). Accepts the `coupled_wave_pair_generator_fn` parameter set directly in its constructor.

**Constructor parameters:**

| Parameter | Type | Description |
|---|---|---|
| `assets_filenames` | dict | Two-entry dict mapping asset names to CSV file paths |
| `drift_sigma` | float | Stochastic drift sigma |
| `ou_sigma`, `ou_lambda`, `ou_mu` | float | Base OU process parameters |
| `spread_sigma_1`, `spread_sigma_2` | float | Hi-Lo spread generating sigmas |
| `spread_mean_1`, `spread_mean_2` | float | Hi-Lo spread generating means |
| `bias` | float | Process starting point |
| `train_episode_duration` | dict | `{days, hours, minutes}` |
| `test_episode_duration` | dict | `{days, hours, minutes}` |

Sources: [btgym/research/model_based/datafeed/ou.py:356-441]()

---

## Train/Test Switching Pattern

All generators in this subsystem implement the same pattern for separating train and test data:

```mermaid
flowchart TD
    caller["caller: sample(sample_type=N)"]
    check{"sample_type == 0?"}
    syn["Generate synthetic trajectory\nusing stochastic process fn"]
    real["Load slice from real\nhistoric CSV data"]
    episode["Return episode sample\n(pandas DataFrame)"]

    caller --> check
    check -->|"yes (train)"| syn
    check -->|"no (test)"| real
    syn --> episode
    real --> episode
```

The `BaseCombinedDataSet` base class manages this branch. Concrete subclasses only need to supply the `generator_fn` and `generator_parameters_fn`; the switching logic is inherited.

Sources: [btgym/research/model_based/datafeed/ou.py:62-68](), [btgym/research/model_based/datafeed/ou.py:101-107]()

---

## Class Roles Summary

```mermaid
classDiagram
    class BaseCombinedDataSet {
        +generator_fn
        +generator_parameters_fn
        +generator_parameters_config
        +sample(sample_type)
    }
    class UniformOUGenerator {
        +ou_mu
        +ou_lambda
        +ou_sigma
        +ou_x0
    }
    class LogUniformOUGenerator {
        +ou_mu
        +ou_lambda
        +ou_sigma
        +ou_x0
    }
    class OUGenerator {
        +generator_parameters_fn
    }
    class PairWaveModelDataSet {
        +assets_filenames
        +drift_sigma
        +ou_sigma
        +ou_lambda
    }
    class BasePairCombinedDataSet {
        +process1_config
        +process2_config
        +sample(sample_type)
    }
    class PairOUDataSet {
        +ou_mu
        +ou_lambda
        +ou_sigma
        +weiner_delta
        +spread_alpha
        +spread_beta
    }
    class BasePairDataGenerator {
        +generator_fn
        +generator_parameters_fn
        +generate_data(params, sample_type)
        +sample(sample_type)
    }
    class PairWaveModelGenerator {
        +columns_map
        +generate_data(generator_params, sample_type)
        +sample(sample_type, broadcast_message)
    }

    BaseCombinedDataSet <|-- UniformOUGenerator
    BaseCombinedDataSet <|-- LogUniformOUGenerator
    BaseCombinedDataSet <|-- OUGenerator
    BaseCombinedDataSet <|-- PairWaveModelDataSet
    BasePairCombinedDataSet <|-- PairOUDataSet
    BasePairDataGenerator <|-- PairWaveModelGenerator
```

Sources: [btgym/research/model_based/datafeed/ou.py:33-441]()

---

## Integration with Downstream Components

Once a generator produces a sample, the resulting `pandas.DataFrame` is consumed by the Backtrader engine via the same path as any other BTgym data feed. The metadata dict attached to each sample records the generator parameters used, making it possible to condition policies or diagnostic tools on the generating process.

For the strategy and RL algorithm that consume this data in a pairs-trading context, see [Model-Based Strategies and OUpAAC](#7.1.3). For the broader model-based data feed hierarchy that these generators plug into, see [Model-Based Data Feeds](#7.1.2).

---

# Page: Strategy System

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

# Page: BTgymBaseStrategy

# BTgymBaseStrategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/misc_utils.py](btgym/research/misc_utils.py)
- [btgym/research/strategy_gen_5/base.py](btgym/research/strategy_gen_5/base.py)
- [btgym/strategy/base.py](btgym/strategy/base.py)
- [docs/.doctrees/btgym.envs.doctree](docs/.doctrees/btgym.envs.doctree)
- [docs/.doctrees/btgym.strategy.doctree](docs/.doctrees/btgym.strategy.doctree)
- [docs/_modules/btgym/algorithms/launcher.html](docs/_modules/btgym/algorithms/launcher.html)
- [docs/_modules/btgym/envs/backtrader.html](docs/_modules/btgym/envs/backtrader.html)
- [docs/_modules/btgym/strategy/base.html](docs/_modules/btgym/strategy/base.html)
- [docs/_modules/btgym/strategy/observers.html](docs/_modules/btgym/strategy/observers.html)
- [docs/btgym.envs.html](docs/btgym.envs.html)
- [docs/btgym.strategy.html](docs/btgym.strategy.html)
- [examples/unreal_stacked_lstm_strat_4_11.ipynb](examples/unreal_stacked_lstm_strat_4_11.ipynb)

</details>



## Purpose and Scope

This page documents `BTgymBaseStrategy`, the Backtrader strategy subclass that implements the RL environment loop inside BTgym's simulation engine. It covers the class's constructor parameters, observation state composition, reward function, episode termination logic, and action dispatch — the complete interface contract between the Backtrader engine and the RL agent.

`BTgymBaseStrategy` sits between two major subsystems: it is executed inside `BTgymServer` (see [2.2](#2.2)) and its output is consumed by the RL algorithms (see [5](#5)). For documentation on the observer classes that attach to this strategy, see [4.2](#4.2). For signal scaling and state preprocessing used in derived strategies, see [4.3](#4.3).

---

## Role in the System

`BTgymBaseStrategy` is a `bt.Strategy` subclass. It is registered with a `bt.Cerebro` instance and is driven forward bar-by-bar by the Backtrader engine inside `BTgymServer`. On each `next()` call it executes one environment step: it processes the action supplied by the agent, updates broker statistics, and makes the `(state, reward, done, info)` tuple available for `_BTgymAnalyzer` to relay back to the gym environment.

**Diagram: BTgymBaseStrategy in the system context**

```mermaid
flowchart LR
    GymEnv["BTgymEnv\n(gym interface)"]
    Server["BTgymServer\n(bt.Cerebro process)"]
    Analyzer["_BTgymAnalyzer\n(bt.Analyzer)"]
    Strategy["BTgymBaseStrategy\n(bt.Strategy)"]
    DataFeed["BTgymDataFeedServer\n(data process)"]

    GymEnv -- "action via ZMQ" --> Server
    Server -- "injects" --> Analyzer
    Analyzer -- "sets self.action,\nreads state/reward/done" --> Strategy
    Strategy -- "next() per bar" --> Strategy
    DataFeed -- "episode data" --> Server
    Analyzer -- "state/reward/done/info via ZMQ" --> GymEnv
```

Sources: [btgym/strategy/base.py:35-48]()

---

## Class Declaration

`BTgymBaseStrategy` is defined in [btgym/strategy/base.py:35-48]() and inherits directly from `bt.Strategy`.

```
class BTgymBaseStrategy(bt.Strategy)
```

Key class-level attributes set before `params`:

| Attribute | Default | Meaning |
|---|---|---|
| `time_dim` | `4` | Time embedding window length |
| `skip_frame` | `1` | Steps skipped per agent interaction |
| `avg_period` | `time_dim` | Window over which broker stats are averaged |
| `gamma` | `0.99` | Discount factor for reward shaping |
| `reward_scale` | `1.0` | Reward multiplier |
| `portfolio_actions` | `('hold','buy','sell','close')` | Discrete action set |

Sources: [btgym/strategy/base.py:50-68]()

---

## Constructor Parameters (`params` dict)

All strategy arguments follow the Backtrader convention: they must be placed inside the `params` class-level dictionary or passed as kwargs via `bt.Cerebro.addstrategy()`.

### Core Parameters

| Parameter | Default | Description |
|---|---|---|
| `state_shape` | see below | Dict of `gym.Space` objects defining observation |
| `cash_name` | `'default_cash'` | Name of the cash data line |
| `asset_names` | `['default_asset']` | Names of tradeable asset data lines |
| `start_cash` | `None` | Initial broker cash; `None` keeps Cerebro default |
| `commission` | `None` | Broker commission fraction (.01 = 1%) |
| `leverage` | `1.0` | Broker leverage |
| `order_size` | `None` | Dict or scalar stake per asset |
| `drawdown_call` | `10` | Episode ends when drawdown exceeds this percent |
| `target_call` | `10` | Episode ends when profit exceeds this percent |
| `portfolio_actions` | `('hold','buy','sell','close')` | Valid discrete actions |
| `skip_frame` | `1` | Steps to skip between agent observations |
| `gamma` | `0.99` | MDP discount, used in reward shaping |
| `reward_scale` | `1.0` | Global reward multiplier |
| `dataset_stat` | `None` | Dataset-wide statistics; injected by server |
| `episode_stat` | `None` | Per-episode statistics; injected by server |
| `metadata` | `{}` | Episode provenance metadata; injected by server |

Sources: [btgym/strategy/base.py:69-143]()

---

## Initialization (`__init__`)

The `__init__` method [btgym/strategy/base.py:145-368]() performs the following setup sequence:

**Diagram: `__init__` execution sequence**

```mermaid
flowchart TD
    A["read time_dim from state_shape['raw']"]
    B["configure broker: setcash, setcommission"]
    C["compute broker_value_normalizer\ntarget_value"]
    D["resolve order_size from params\nor from bt.Cerebro addsizer"]
    E["initialize broker stat deques\n(broker_stat dict)"]
    F["call set_datalines()"]
    G["build collection_get_state_methods\nfrom state_shape keys"]
    H["build collection_get_broker_stat_methods\nfrom broker_datalines list"]
    I["choose next_process_fn:\n_next_discrete or _next_target_percent"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

### `broker_stat` deques

During init, a `collections.deque` of length `avg_period` is created for each entry in `broker_datalines`:

```
cash, value, exposure, drawdown, pos_direction,
pos_duration, realized_pnl, unrealized_pnl,
min_unrealized_pnl, max_unrealized_pnl
```

Each deque is populated each bar by calling the corresponding `get_broker_<name>()` method from `collection_get_broker_stat_methods`.

### `can_broadcast` flag

Set to `True` when the episode is a test episode from the target domain (`metadata['type'] AND metadata['trial_type']`). This allows the episode to advance the global timestamp used by `BTgymDataFeedServer`.

Sources: [btgym/strategy/base.py:197-368]()

---

## Observation Space

The default `state_shape` defines two observation components:

**Diagram: Default observation space composition**

```mermaid
flowchart LR
    State["self.state dict"]
    Raw["'raw'\nspaces.Box\nshape=(time_dim, 4)\nOHLC price matrix"]
    Meta["'metadata'\nDictSpace\n6 scalar fields"]

    State --> Raw
    State --> Meta

    Meta --> type_["type: uint32\ntrain=0 / test=1"]
    Meta --> trial_num["trial_num: uint32"]
    Meta --> trial_type["trial_type: uint32"]
    Meta --> sample_num["sample_num: uint32"]
    Meta --> first_row["first_row: uint32"]
    Meta --> timestamp["timestamp: float64\nPOSIX timestamp"]
```

### `raw` state

Produced by `get_raw_state()` [btgym/strategy/base.py:583-605](). Returns a `(time_dim, 4)` numpy array where columns are `[open, high, low, close]` for the last `time_dim` bars. The array is assigned to `self.raw_state`, which is also used by the renderer.

### `metadata` state

Produced by `get_metadata_state()` [btgym/strategy/base.py:619-622](). Returns the `self.metadata` dict with the current POSIX timestamp updated on each call.

### `internal` state (derived strategies)

`get_internal_state()` [btgym/strategy/base.py:607-617]() stacks all `broker_stat` deques into a `(avg_period, 1, num_broker_lines)` numpy array. This method is available for subclasses that include `'internal'` in their `state_shape`.

### State collection mechanism

`get_state()` [btgym/strategy/base.py:653-676]() iterates `collection_get_state_methods` — a dict built at init from `state_shape` keys — calling `get_<key>_state()` for each key. Adding a new observation modality requires only adding an entry to `state_shape` and implementing the corresponding `get_<key>_state()` method.

Sources: [btgym/strategy/base.py:69-122](), [btgym/strategy/base.py:583-676]()

---

## Broker Statistics

`update_broker_stat()` [btgym/strategy/base.py:410-423]() is called every bar (including skipped ones) from `prenext()` and `next()`. It dispatches to each `get_broker_<name>()` method and appends the result to the corresponding deque in `broker_stat`.

| Method | Returns |
|---|---|
| `get_broker_value` | Normalized portfolio value relative to drawdown/target range |
| `get_broker_cash` | Normalized available cash |
| `get_broker_exposure` | Position size / (starting cash × leverage) |
| `get_broker_pos_direction` | +1.0 (long) / -1.0 (short) / 0.0 (flat) |
| `get_broker_drawdown` | Raw drawdown value from `bt.observers.DrawDown` |
| `get_broker_pos_duration` | Number of bars current position has been open |
| `get_broker_realized_pnl` | Normalized P&L from most recently closed trade (0 if none) |
| `get_broker_unrealized_pnl` | Normalized open P&L relative to last realized value |
| `get_broker_max_unrealized_pnl` | Normalized running max of open P&L |
| `get_broker_min_unrealized_pnl` | Normalized running min of open P&L |

Normalization uses `norm_value()` and `decayed_result()` from `btgym.strategy.utils`. The base constant `broker_value_normalizer` equals `1 / start_cash / (drawdown_call + target_call) * 100`.

Sources: [btgym/strategy/base.py:410-573]()

---

## Reward Function

`get_reward()` [btgym/strategy/base.py:678-735]() implements potential-based reward shaping as described by Ng et al. (1999):

```
F(s, a, s') = γ · Φ(s') − Φ(s)
```

where the potential `Φ` is the normalized unrealized P&L of the current open position.

**Diagram: Reward calculation**

```mermaid
flowchart TD
    A["read broker_stat['unrealized_pnl'] deque"]
    B{"current_pos_duration == 0?"}
    C["f1 = 0\n(no open position)"]
    D{"pos_duration < skip_frame?"}
    E["fi_1 = 0, fi_1_prime = avg of last pos_duration steps"]
    F{"pos_duration < 2*skip_frame?"}
    G["fi_1 = avg of steps -(skip+dur) to -skip_frame\nfi_1_prime = avg of last skip_frame steps"]
    H["fi_1 = avg of steps -2*skip_frame to -skip_frame\nfi_1_prime = avg of last skip_frame steps"]
    I["f1 = gamma * fi_1_prime - fi_1"]
    J["realized_pnl = sum(broker_stat['realized_pnl'][-skip_frame:])"]
    K["reward = (10*f1 + 10*realized_pnl) * reward_scale"]
    L["clip reward to [-reward_scale, +reward_scale]"]

    A --> B
    B -- yes --> C
    B -- no --> D
    D -- yes --> E --> I
    D -- no --> F
    F -- yes --> G --> I
    F -- no --> H --> I
    I --> J --> K --> L
```

The final reward is the sum of the potential shaping term and the realized P&L, both scaled by 10.0 and then by `reward_scale`, clipped to `±reward_scale`.

Sources: [btgym/strategy/base.py:678-735]()

---

## Episode Termination

Two methods collaborate on termination:

### `get_done()` (overridable)

[btgym/strategy/base.py:758-767]() — Returns `(False, '-')` by default. Subclasses override this to add custom termination conditions. It is called by `_get_done()` on every step.

### `_get_done()` (internal, not overridable)

[btgym/strategy/base.py:769-831]() — Checks four base conditions:

| Condition | Trigger |
|---|---|
| End of data | `iteration >= numrecords - inner_embedding - skip_frame - steps_till_is_done` |
| Drawdown call | `stats.drawdown.maxdrawdown[0] >= drawdown_call` |
| Target reached | `broker.get_value() > target_value` |
| Custom signal | `get_done()` returns `(True, message)` |

When any condition fires, the strategy enters a **termination countdown**:

1. `is_done_enabled` is set to `True`.
2. A `close()` order is issued.
3. `steps_till_is_done` (default: 2) counts down each bar.
4. When it reaches 0, `is_done = True` is set and the episode ends.

This countdown ensures the final close order is executed and a correct last reward is computed before `is_done` is signaled to the outer environment.

Sources: [btgym/strategy/base.py:758-831]()

---

## Action Dispatch

During `__init__`, the strategy determines whether actions are discrete or continuous and assigns `self.next_process_fn`:

**Diagram: Action mode selection and dispatch**

```mermaid
flowchart TD
    Init["__init__"]
    Check{"portfolio_actions is None\nor empty set?"}
    ContPath["Continuous mode\nbroker.set_checksubmit(False)\nnext_process_fn = _next_target_percent\nnum_action_repeats = 2"]
    DiscPath["Discrete mode\nbroker.set_checksubmit(True)\nnext_process_fn = _next_discrete\nnum_action_repeats = 0"]

    Init --> Check
    Check -- yes --> ContPath
    Check -- no --> DiscPath

    Next["next() called by Backtrader"]
    Skip{"'_skip_this' in action?"}
    RepeatCheck{"action_repeated < num_action_repeats?"}
    CallRepeat["next_process_fn(action_to_repeat)\naction_repeated++"]
    CallNew["next_process_fn(action)\naction_repeated = 0\naction_to_repeat = action"]

    Next --> Skip
    Skip -- yes --> RepeatCheck
    RepeatCheck -- yes --> CallRepeat
    RepeatCheck -- no --> PassThrough["pass (do nothing)"]
    Skip -- no --> CallNew
```

### `_next_discrete(action)`

[btgym/strategy/base.py:866-888]() — Iterates over the action dict. For each asset key, maps `'hold'` → no-op, `'buy'` → `self.buy(data=key, size=order_size[key])`, `'sell'` → `self.sell(data=key, size=order_size[key])`, `'close'` → `self.close(data=key)`.

### `_next_target_percent(action)`

[btgym/strategy/base.py:892-905]() — For each asset, calls `order_target_percent(data=asset, target=float(action[asset]) * 0.9)`. The 0.9 factor reserves a 10% margin. Intended for continuous portfolio allocation actions summing to 1.0 across all assets.

> **Note:** Continuous mode requires `skip_frame > 1`. Actions are repeated `num_action_repeats` times (2) during skip-frame steps.

Sources: [btgym/strategy/base.py:342-367](), [btgym/strategy/base.py:376-397](), [btgym/strategy/base.py:866-905]()

---

## `next()` and `prenext()` Lifecycle

```mermaid
sequenceDiagram
    participant Cerebro as "bt.Cerebro engine"
    participant Strategy as "BTgymBaseStrategy"
    participant Analyzer as "_BTgymAnalyzer"

    Cerebro ->> Strategy: prenext() [warm-up bars]
    Strategy ->> Strategy: update_broker_stat()

    Cerebro ->> Strategy: nextstart() [first full bar]
    Strategy ->> Strategy: record inner_embedding

    loop "per episode bar"
        Analyzer ->> Strategy: set self.action
        Cerebro ->> Strategy: next()
        Strategy ->> Strategy: update_broker_stat()
        Strategy ->> Strategy: next_process_fn(action)
        Analyzer ->> Strategy: get_state(), get_reward(), _get_done(), get_info()
        Analyzer -->> Cerebro: relay response to BTgymEnv
    end
```

`prenext()` [btgym/strategy/base.py:369-370]() is called for warm-up bars before the SMA indicator is ready. `nextstart()` [btgym/strategy/base.py:372-374]() captures `inner_embedding` — the buffer length at the first fully valid bar — which is used by termination logic.

`notify_trade()` [btgym/strategy/base.py:399-408]() sets `trade_just_closed = True` and records `trade_result` when a trade closes. `notify_order()` [btgym/strategy/base.py:833-864]() updates `broker_message` for completed, failed, or cancelled orders.

Sources: [btgym/strategy/base.py:369-397]()

---

## `get_info()`

[btgym/strategy/base.py:737-756]() returns a dict with: `step`, `time`, `action`, `broker_message`, `broker_cash`, `broker_value`, `drawdown`, `max_drawdown`. These values are assembled into the `info` field of the gym `step()` response.

---

## Extension Points

The class is designed to be subclassed. Override these methods to customize behavior without touching the core loop:

| Method | What to override for |
|---|---|
| `set_datalines()` | Add custom Backtrader indicators and data lines |
| `get_<key>_state()` | Add or replace an observation modality matching a `state_shape` key |
| `get_reward()` | Replace the reward function entirely |
| `get_done()` | Add custom episode termination conditions |
| `get_info()` | Customize the info dict content |
| `get_broker_<name>()` | Replace individual broker statistic calculations |

The dispatch dictionaries `collection_get_state_methods` and `collection_get_broker_stat_methods` are built at `__init__` time by reflection (`getattr(self, 'get_{}_state'.format(key))`), so new methods are picked up automatically when `state_shape` or `broker_datalines` are extended.

Sources: [btgym/strategy/base.py:297-335](), [btgym/strategy/base.py:575-581]()

---

# Page: Strategy Observers

# Strategy Observers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/strategy_gen_7/__init__.py](btgym/research/strategy_gen_7/__init__.py)
- [btgym/research/strategy_gen_7/base.py](btgym/research/strategy_gen_7/base.py)
- [btgym/strategy/observers.py](btgym/strategy/observers.py)
- [btgym/strategy/utils.py](btgym/strategy/utils.py)

</details>



This page documents the three Backtrader observer classes defined in `btgym/strategy/observers.py`: `Reward`, `Position`, and `NormPnL`. These observers attach to a running strategy instance, sample per-bar metric values, and make those values available to Backtrader's plotting subsystem and BTgym's rendering pipeline.

This page covers the observer classes themselves and their coupling to strategy state. For the strategy attributes that observers read (e.g. `reward`, `broker_stat`, `positions`), see [BTgymBaseStrategy](#4.1). For how the recorded data is rendered into episode plots, see [Rendering and Monitoring](#6).

---

## What a Backtrader Observer Does

In Backtrader, an `Observer` is a lightweight object that attaches to a strategy and runs its `next()` method on every bar, alongside the strategy's own `next()`. Each observer declares one or more named **lines** — time-series arrays — which Backtrader maintains throughout the episode. These lines are automatically included when Backtrader renders the strategy's chart via `cerebro.plot()`.

BTgym's three observers each read a specific subset of strategy state and push that value into the appropriate line at every bar.

**Observer lifecycle diagram:**

```mermaid
sequenceDiagram
    participant "bt.Cerebro" as Cerebro
    participant "bt.Strategy" as Strategy
    participant "Reward / Position / NormPnL" as Observer

    Cerebro->>Strategy: "next() called per bar"
    Strategy->>Strategy: "update reward, broker_stat, positions"
    Cerebro->>Observer: "next() called (same bar)"
    Observer->>Strategy: "reads _owner.reward / broker_stat / positions"
    Observer->>Observer: "writes to own lines[]"
    Cerebro->>Observer: "lines[] accumulated across episode"
```

Sources: [btgym/strategy/observers.py:1-83]()

---

## Observer Class Reference

### `Reward`

[btgym/strategy/observers.py:4-13]()

| Property | Value |
|---|---|
| Superclass | `bt.observer.Observer` |
| Lines declared | `reward` |
| Plot subplot | `'Reward'` |
| Marker style | `markersize=4.0`, `color='darkviolet'`, `fillstyle='full'` |

**`next()` logic:** Reads `self._owner.reward` and writes it into `self.lines.reward[0]`.

`self._owner` is the strategy instance the observer is attached to. The `reward` attribute is computed each interaction step by `get_reward()` and stored as a float on the strategy before `next()` is called. In `BaseStrategy7`, this value is the sum of the potential-based shaping term and the realized PnL term, clipped to `[-1e3, 1e3]`.

---

### `Position`

[btgym/strategy/observers.py:16-28]()

| Property | Value |
|---|---|
| Superclass | `bt.observer.Observer` |
| Lines declared | `abs_sum_exposure` |
| Plot subplot | `'Position'` |
| Marker style | `marker='.'`, `markersize=1.0`, `color='blue'` |

**`next()` logic:** Iterates over `self._owner.positions.values()` and writes the sum of absolute position sizes into `self.lines.abs_sum_exposure[0]`:

```
abs_sum_exposure = sum(abs(pos.size) for pos in strategy.positions.values())
```

`positions` is a Backtrader broker attribute that maps data feed objects to `Position` instances. This observer collapses all open positions (across all traded assets) into a single scalar per bar, giving a view of total exposure without sign.

There is a commented-out `MultiPosition` class in the same file that attempted per-asset position tracking; it was abandoned because of Backtrader's constraint that observer lines must be declared statically at class definition time.

---

### `NormPnL`

[btgym/strategy/observers.py:51-82]()

| Property | Value |
|---|---|
| Superclass | `bt.observer.Observer` |
| Lines declared | `realized_pnl`, `unrealized_pnl`, `max_unrealized_pnl`, `min_unrealized_pnl` |
| Plot subplot | `'Normalized PnL'` |
| Y-axis margin | `plotymargin=0.05` |

**Line styles:**

| Line | Marker | Color |
|---|---|---|
| `realized_pnl` | `'o'`, size 4.0 | `blue` |
| `unrealized_pnl` | `'.'`, size 1.0 | `grey` |
| `max_unrealized_pnl` | `'.'`, size 1.0 | `c` |
| `min_unrealized_pnl` | `'.'`, size 1.0 | `m` |

**`next()` logic:** Reads the rolling statistics from `self._owner.broker_stat`, a dict of numpy arrays maintained by the strategy's `update_broker_stat()` method. Each access uses the last element (`[-1]`) of the relevant array:

- `realized_pnl`: Only written if `broker_stat['realized_pnl'][-1] != 0`, otherwise skipped (leaves previous value).
- `unrealized_pnl`: Written unconditionally with fallback to `0.0` on `IndexError`.
- `max_unrealized_pnl` / `min_unrealized_pnl`: Written with fallback to `0.0` on either `IndexError` or `KeyError`, since these keys are not present in all strategy generations.

The values in `broker_stat` are already normalized by the strategy before being stored, so `NormPnL` plots dimensionless quantities relative to asset price volatility.

Sources: [btgym/strategy/observers.py:51-83](), [btgym/research/strategy_gen_7/base.py:543-550](), [btgym/research/strategy_gen_7/base.py:412-463]()

---

## Coupling to Strategy State

The observers depend on two distinct parts of the strategy interface:

**Diagram: Observer-to-Strategy attribute mapping**

```mermaid
classDiagram
    class Reward {
        +lines: reward
        +next() reads _owner.reward
    }
    class Position {
        +lines: abs_sum_exposure
        +next() reads _owner.positions
    }
    class NormPnL {
        +lines: realized_pnl
        +lines: unrealized_pnl
        +lines: max_unrealized_pnl
        +lines: min_unrealized_pnl
        +next() reads _owner.broker_stat
    }
    class BaseStrategy7 {
        +reward: float
        +positions: dict
        +broker_stat: dict
        +update_broker_stat()
        +get_reward()
    }

    Reward --> BaseStrategy7 : "_owner.reward"
    Position --> BaseStrategy7 : "_owner.positions"
    NormPnL --> BaseStrategy7 : "_owner.broker_stat"
```

Sources: [btgym/strategy/observers.py:12-13](), [btgym/strategy/observers.py:27-28](), [btgym/strategy/observers.py:64-82](), [btgym/research/strategy_gen_7/base.py:203-204](), [btgym/research/strategy_gen_7/base.py:308-310]()

### `broker_stat` Keys Used by `NormPnL`

`broker_stat` is a dict of 1-D numpy arrays, each of length `avg_period`, maintained as a rolling window by `BaseStrategy7.update_broker_stat()`. The keys that `NormPnL` reads are:

| Key | Set by | Notes |
|---|---|---|
| `realized_pnl` | `get_broker_realized_pnl()` | Non-zero only when a filled order reduced exposure |
| `unrealized_pnl` | `get_broker_unrealized_pnl()` | Differential unrealized PnL from price change since last bar |
| `max_unrealized_pnl` | Strategy subclass (optional) | Not in `BaseStrategy7` default; `NormPnL` handles `KeyError` |
| `min_unrealized_pnl` | Strategy subclass (optional) | Not in `BaseStrategy7` default; `NormPnL` handles `KeyError` |

Sources: [btgym/research/strategy_gen_7/base.py:543-550](), [btgym/research/strategy_gen_7/base.py:582-613](), [btgym/strategy/observers.py:64-82]()

---

## Data Flow Through the Episode

**Diagram: Per-bar data flow from strategy to observer lines**

```mermaid
flowchart TD
    A["bt.Cerebro\n(bar tick)"] --> B["BaseStrategy7.next()"]
    B --> C["update_broker_stat()"]
    C --> D["broker_stat dict\n(rolling numpy arrays)"]
    B --> E["get_reward()\nsets self.reward"]

    A --> F["Reward.next()"]
    F --> G["lines.reward[0]\n= _owner.reward"]

    A --> H["Position.next()"]
    H --> I["lines.abs_sum_exposure[0]\n= sum(abs(pos.size))"]

    A --> J["NormPnL.next()"]
    D --> J
    J --> K["lines.realized_pnl[0]"]
    J --> L["lines.unrealized_pnl[0]"]
    J --> M["lines.max_unrealized_pnl[0]"]
    J --> N["lines.min_unrealized_pnl[0]"]

    G --> O["cerebro.plot()\n/ DrawCerebro rendering"]
    I --> O
    K --> O
    L --> O
    M --> O
    N --> O
```

Sources: [btgym/strategy/observers.py:1-83](), [btgym/research/strategy_gen_7/base.py:385-406](), [btgym/research/strategy_gen_7/base.py:735-774]()

---

## Integration with the Rendering System

Backtrader accumulates each observer's lines across the full episode into an internal time-series buffer. When `cerebro.plot()` is called at the end of an episode, the observers' `plotinfo` and `plotlines` metadata dictate how these series appear on the episode chart:

- Each observer renders as a **separate subplot** below the main price panel (controlled by `plotinfo = dict(plot=True, subplot=True, ...)`).
- The subplot title comes from the `plotname` field.
- Individual line rendering (marker shape, size) is controlled per-line via `plotlines`.

In BTgym, `cerebro.plot()` is invoked by `DrawCerebro` inside `BTgymRendering` when the environment is asked to render in `'episode'` mode. The resulting matplotlib figure includes the observer subplots automatically, without any additional wiring needed. For full details of how the figure is constructed and piped to the environment, see [Rendering and Monitoring](#6.1).

Sources: [btgym/strategy/observers.py:9-10](), [btgym/strategy/observers.py:20-22](), [btgym/strategy/observers.py:56-61]()

---

# Page: Signal Scaling and State Preprocessing

# Signal Scaling and State Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/state_signal_scaling.ipynb](examples/state_signal_scaling.ipynb)

</details>



## Purpose and Scope

This page documents how raw observation signals are scaled and normalized before being delivered to the RL policy network in BTgym. It covers the `state_ext_scale` and `state_int_scale` parameters, how they interact with `tanh` saturation, the later-introduced std-normalization approach, and how to evaluate scaling quality through signal distribution analysis.

This page is narrowly focused on the *preprocessing transform applied to observation values*. For the broader composition of the observation space (what fields are in the observation dict, how `external`, `internal`, and `metadata` states are assembled), see [BTgymBaseStrategy](#4.1). For how observations are consumed by the policy network, see [Policy Networks](#5.2).

---

## Why Scaling Matters

BTgym strategies compose observations from raw financial time-series data. Price values, price differences, and technical indicator outputs exist on wildly different numeric scales (e.g., raw EUR/USD prices near 1.10 versus MACD differences near 0.0001). Policy networks using neural networks are sensitive to input magnitudes: inputs that are too large saturate activation functions; inputs that are too small carry negligible gradient signal.

The canonical preprocessing pipeline in BTgym strategies applies a **scale-then-saturate** transform:

```
preprocessed = tanh(raw_signal * state_ext_scale)
```

This maps unbounded raw values into `[-1, 1]` via `tanh`, but only if the scale factor is chosen so that the *typical* raw magnitude after multiplication falls in a useful regime of `tanh` (roughly `[-3, 3]`).

**Diagram: Scale-Then-Saturate Pipeline**

```mermaid
flowchart LR
    A["Raw OHLCV / Indicator Values"] --> B["Multiply by state_ext_scale"]
    B --> C["tanh(x)"]
    C --> D["Clipped to [-1, 1]"]
    D --> E["Policy Network Input"]
```

Sources: [examples/state_signal_scaling.ipynb:95-103]()

---

## Manual Scaling: `state_ext_scale`

### Scalar vs. Vector Forms

The `state_ext_scale` parameter is passed directly to the strategy constructor. It can take two forms:

| Form | Type | Effect |
|------|------|--------|
| Scalar | `float` | Same multiplier applied to all observation channels |
| Vector | `np.ndarray` of shape `(num_channels,)` | Per-channel multipliers |

The vector form allows independent calibration of each channel. For example, a strategy with 6 observation channels may need a large scale factor for near-zero difference signals (e.g., tick-level OHLC diffs) and a smaller one for already-normalized indicators.

From the example notebook:

```python
# Vector: linearly decaying weights across 6 channels
state_ext_scale = np.linspace(3e3, 1e3, num=6)

# Scalar: uniform weight for all channels
# state_ext_scale = 3e3
```

[examples/state_signal_scaling.ipynb:102-103]()

### Relationship to `state_int_scale` and `reward_scale`

Analogous parameters exist for the `internal` observation component and for reward normalization:

| Parameter | Target | Typical Value |
|-----------|--------|---------------|
| `state_ext_scale` | `external` observation channels | `1e3`–`5e3` (scalar or vector) |
| `state_int_scale` | `internal` observation channels | `1.0` (often left at default) |
| `reward_scale` | Per-step reward | `1.0`–`10.0` |

`state_int_scale` is often left at `1.0` because internal state signals (e.g., portfolio value, drawdown fraction) are typically already in a normalized range. The `reward_scale` parameter is documented in [BTgymBaseStrategy](#4.1).

Sources: [examples/state_signal_scaling.ipynb:106-118]()

---

## Tanh Saturation Regimes

The behavior of the `tanh` function creates three qualitatively distinct scaling outcomes:

**Diagram: Tanh Saturation Regimes and Scaling States**

```mermaid
flowchart TD
    I["Input magnitude after scaling"] --> A{"Typical |x|?"}
    A -->|"<< 1 (underscaled)"| B["tanh(x) ≈ x\nLinear regime\nLow contrast between values"]
    A -->|"~1 to 3 (well-scaled)"| C["tanh(x) in useful range\nGradient flows well\nGood value discrimination"]
    A -->|">> 3 (overscaled)"| D["tanh(x) ≈ ±1\nSaturation\nGradient vanishes"]
```

Sources: [examples/state_signal_scaling.ipynb:179-188]()

The notebook provides reference images for each regime:

- **Properly scaled**: distribution of `tanh`-transformed values spread across `[-1, 1]` with bulk mass away from `±1`
- **Overscaled**: bimodal spike at `±1`, most values saturated
- **Underscaled**: tight cluster near `0`, effectively discarding the dynamic range of the activation

---

## Std-Normalization: The Recommended Approach

As noted in the notebook update (9 December 2018), manual calibration of `state_ext_scale` proved fragile across different price regimes and volatility levels. A more robust approach based on **running standard deviation normalization** was subsequently developed:

```
preprocessed = (raw_signal - running_mean) / running_std
```

This requires no manual tuning: the normalization tracks the local statistical properties of the signal within each episode window, making the preprocessed values approximately unit-normal regardless of the absolute price level.

The reference implementation is in [btgym/research/model_based/strategy.py:189]().

**Diagram: Manual vs. Std-Normalization Preprocessing**

```mermaid
flowchart LR
    subgraph "Manual (state_ext_scale)"
        R1["raw signal"] --> M1["× state_ext_scale"] --> T1["tanh"] --> O1["obs channel"]
    end
    subgraph "Std-Normalization"
        R2["raw signal"] --> M2["subtract running_mean"] --> M3["÷ running_std"] --> O2["obs channel"]
    end
```

Sources: [examples/state_signal_scaling.ipynb:7-12]()

---

## Evaluating Scaling Quality

The notebook `examples/state_signal_scaling.ipynb` provides a reusable analysis workflow. The key steps are:

1. Instantiate a `BTgymEnv` with the strategy and scaling parameters under test.
2. Use the `SignalProvider` helper class to collect a batch of observations by stepping through random actions.
3. Extract the `external` observation array and reshape it to `(N, num_channels)`.
4. Plot a histogram of values per channel.

**Diagram: Scaling Evaluation Workflow (Code Entities)**

```mermaid
sequenceDiagram
    participant NB as "state_signal_scaling.ipynb"
    participant SP as "SignalProvider"
    participant ENV as "BTgymEnv"
    participant STR as "DevStrat_4_12"
    NB->>SP: "get_batch(batch_size)"
    SP->>ENV: "env.reset()"
    ENV->>STR: "start episode"
    SP->>ENV: "env.step(action_space.sample())"
    ENV-->>SP: "obs['external']"
    SP-->>NB: "batch_ext list"
    NB->>NB: "reshape to (N, num_channels)"
    NB->>NB: "plt.hist per channel"
```

Sources: [examples/state_signal_scaling.ipynb:49-73](), [examples/state_signal_scaling.ipynb:143-161]()

### The `SignalProvider` Helper

`SignalProvider` (defined in the notebook) wraps a `BTgymEnv` instance and manages episode boundaries automatically. Its `get_batch(batch_size)` method accumulates `batch_size` observation frames across as many episodes as needed, returning separate lists for `external`, `internal`, and `reward` values.

[examples/state_signal_scaling.ipynb:49-73]()

---

## Configuration Example

Below is a representative strategy and environment setup from the notebook, showing how `state_ext_scale` is passed through the strategy constructor:

```python
state_ext_scale = np.linspace(3e3, 1e3, num=6)  # vector, one weight per channel

engine.addstrategy(
    DevStrat_4_12,
    drawdown_call=10,
    target_call=10,
    skip_frame=10,
    gamma=0.99,
    reward_scale=10.0,
    state_ext_scale=state_ext_scale,
)
```

[examples/state_signal_scaling.ipynb:102-131]()

The `num=6` in `np.linspace` must match the number of channels in the strategy's `external` observation space. `DevStrat_4_11` uses 5 channels; `DevStrat_4_12` uses 6.

---

## Summary of Scaling Parameters

| Parameter | Location | Scalar OK | Vector OK | Applied via |
|-----------|----------|-----------|-----------|-------------|
| `state_ext_scale` | Strategy constructor | Yes | Yes (per-channel) | `tanh(raw × scale)` |
| `state_int_scale` | Strategy constructor | Yes | Yes | `tanh(raw × scale)` |
| `reward_scale` | Strategy constructor | Yes | No | `reward × scale` |

For the preferred std-normalization approach, no external scale parameter is needed — normalization is computed internally from running statistics. See [btgym/research/model_based/strategy.py:189]() for the reference implementation.

Sources: [examples/state_signal_scaling.ipynb:95-131]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/algorithms/__init__.py](btgym/algorithms/__init__.py)
- [btgym/algorithms/aac.py](btgym/algorithms/aac.py)
- [btgym/algorithms/memory.py](btgym/algorithms/memory.py)
- [btgym/algorithms/worker.py](btgym/algorithms/worker.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the `btgym.algorithms` package: its module structure, the `BaseAAC` trainer framework, the algorithm variants built on top of it (`A3C`, `PPO`, `Unreal`), and how the distributed training architecture connects everything at runtime.

For detailed documentation of individual subsystems referenced here, see:
- [BaseAAC Framework](#5.1)
- [Policy Networks](#5.2)
- [Runners and Experience Collection](#5.3)
- [Rollouts and Replay Memory](#5.4)
- [Distributed Training: Launcher and Worker](#5.5)
- [Neural Network Building Blocks](#5.6)

---

## Package Structure

The `btgym.algorithms` package is the RL training layer of BTgym. It operates entirely outside the Backtrader process and communicates with environments only through the standard Gym interface (`reset`, `step`, `close`).

**Package root exports** ([btgym/algorithms/__init__.py:1-26]()):

| Exported symbol | Source module | Role |
|---|---|---|
| `BaseAAC` | `aac.py` | Core trainer base class |
| `A3C` | `aac.py` | A3C algorithm subclass |
| `PPO` | `aac.py` | PPO algorithm subclass |
| `Unreal` | `aac.py` | UNREAL algorithm subclass |
| `Launcher` | `launcher/base.py` | Distributed cluster orchestrator |
| `Worker` | `worker.py` | Per-process training process |
| `RunnerThread` | `runner/threadrunner.py` | Async experience collection thread |
| `BaseAacPolicy` | `policy/` | Base policy network |
| `StackedLstmPolicy` | `policy/` | Stacked LSTM policy network |
| `AacStackedRL2Policy` | `policy/` | RL² meta-learning policy |
| `Aac1dPolicy` | `policy/` | 1D convolution policy |

The package also contains `rollout.py` (rollout and frame storage), `memory.py` (replay buffer), `nn/` (TF building blocks), `math_utils.py`, and `utils.py`.

Sources: [btgym/algorithms/__init__.py:1-26]()

---

## Algorithm Variants

Three concrete algorithm classes are derived from `BaseAAC`. They share all infrastructure (runner, memory, optimizer, summaries) and differ only in their loss function configuration and a small number of flags.

**Algorithm comparison:**

| Class | Loss function | Key flags | Auxiliary tasks |
|---|---|---|---|
| `A3C` | `aac_loss_def` | defaults | None by default |
| `PPO` | `ppo_loss_def` | `_use_target_policy=True`, `pi_prime_update_period` | None by default |
| `Unreal` | `aac_loss_def` | `use_off_policy_aac`, `use_value_replay`, `use_reward_prediction`, `use_pixel_control` | VR, RP, PC |

All three are instantiated identically; the only difference is what `BaseAAC.__init__` receives for `on_policy_loss`, `off_policy_loss`, and auxiliary task flags.

Sources: [btgym/algorithms/aac.py:38-111](), [btgym/algorithms/__init__.py:21]()

---

## BaseAAC Framework

`BaseAAC` is the single class that wires together all training concerns: TF graph construction, loss composition, runner management, and the per-step `process()` loop.

### Responsibilities

**Diagram: BaseAAC internal structure**

```mermaid
flowchart TD
    BAAC["BaseAAC"]
    BAAC --> GRAPH["TF Graph Construction"]
    BAAC --> LOSS["Loss Composition"]
    BAAC --> TRAIN["Train Op"]
    BAAC --> RUNNERS["Runner Management"]
    BAAC --> PROCESS["process() loop"]

    GRAPH --> GLOBAL["global network\n(parameter server)"]
    GRAPH --> LOCAL["local network\n(worker)"]
    GRAPH --> TARGET["local_network_prime\n(PPO target)"]

    LOSS --> ONPOL["on_policy_loss\naac_loss_def / ppo_loss_def"]
    LOSS --> OFFPOL["off_policy_loss\naac_loss_def"]
    LOSS --> AUX["aux losses:\nvr_loss, rp_loss, pc_loss"]

    RUNNERS --> RT["RunnerThread\n(per env instance)"]
    RT --> ENV["BTgymEnv instances"]

    PROCESS --> ROLLOUT["get rollout\nfrom data_getter"]
    PROCESS --> MEMORY["Memory\n(replay buffer)"]
    PROCESS --> SYNC["sync weights\nfrom global"]
    PROCESS --> APPLY["apply_gradients\nto global"]
```

Sources: [btgym/algorithms/aac.py:38-489]()

### Constructor Parameters (Key Groups)

**Diagram: BaseAAC constructor parameter groups**

```mermaid
graph LR
    INIT["BaseAAC.__init__()"]

    INIT --> ENV_PARAMS["Environment\nenv, test_mode"]
    INIT --> POLICY_PARAMS["Policy\npolicy_config\npolicy_class, policy_kwargs"]
    INIT --> LOSS_PARAMS["Losses\non_policy_loss\noff_policy_loss\nvr_loss, rp_loss, pc_loss"]
    INIT --> OPT_PARAMS["Optimizer\nopt_learn_rate\nopt_max_env_steps\nopt_decay_steps\nopt_end_learn_rate"]
    INIT --> ROLLOUT_PARAMS["Rollout\nrollout_length\ntime_flat\nmodel_gamma\nmodel_gae_lambda\nmodel_beta"]
    INIT --> AUX_PARAMS["Auxiliary Tasks\nuse_off_policy_aac\nuse_value_replay\nuse_reward_prediction\nuse_pixel_control\nreplay_memory_size"]
    INIT --> CYCLE_PARAMS["Train/Test Cycle\nepisode_train_test_cycle"]
    INIT --> DIST_PARAMS["Distributed\ntask\ncluster_spec\nrandom_seed"]
```

Sources: [btgym/algorithms/aac.py:55-111]()

### Loss Composition

The total loss is built incrementally in `_make_base_loss()`. Each component is conditionally included based on its flag:

```
loss = on_policy_loss(...)

if use_off_policy_aac:
    loss += off_aac_lambda * off_policy_loss(...)

if use_pixel_control:
    loss += pc_lambda * pc_loss(...)

if use_value_replay:
    loss += vr_lambda * vr_loss(...)

if use_reward_prediction:
    loss += rp_lambda * rp_loss(...)
```

Loss weight parameters (`off_aac_lambda`, `rp_lambda`, `pc_lambda`, `vr_lambda`) each accept either a scalar or a `[high, low]` pair for log-uniform sampling at construction time.

Sources: [btgym/algorithms/aac.py:496-600]()

### Training Op

`_make_train_op()` creates an `AdamOptimizer`, clips gradients by global norm (clip value 40.0), and applies them to the **global** (parameter server) network. It also defines the sync op that copies global weights to the local network before each update.

[btgym/algorithms/aac.py:602-656]()

---

## Replay Memory

`Memory` in `memory.py` is a deque-backed experience store used for off-policy auxiliary tasks.

**Sampling modes:**

| Method | Behavior |
|---|---|
| `sample_uniform(sequence_size)` | Uniform random start position; stops at terminal |
| `sample_priority(size, exact_size, skewness)` | Rebalanced replay: with probability `1/skewness`, samples a sequence ending in a non-zero-reward frame |

The `use_priority_sampling` constructor flag routes `sample_priority` to the real implementation or a no-op `_sample_dummy`.

Sources: [btgym/algorithms/memory.py:1-270]()

---

## Distributed Training Architecture

The full training system spans multiple OS processes. `Launcher` (see [Distributed Training: Launcher and Worker](#5.5)) builds a `cluster_spec` and spawns one `Worker` per entry. Each `Worker` is a `multiprocessing.Process`.

**Diagram: Distributed training process topology**

```mermaid
flowchart TD
    LAUNCHER["Launcher\nlauncher/base.py"]
    LAUNCHER -->|"spawns"| PS["Worker\njob_name=ps\n(parameter server)"]
    LAUNCHER -->|"spawns"| W0["Worker\ntask=0\n(chief)"]
    LAUNCHER -->|"spawns"| W1["Worker\ntask=1"]
    LAUNCHER -->|"spawns"| WN["Worker\ntask=N"]

    PS -->|"tf.Server"| PSSERVER["tf parameter server\n/job:ps"]

    W0 -->|"tf.Server"| TFSERVER0["tf worker server\n/job:worker/task:0"]
    W0 -->|"instantiates"| TRAINER0["BaseAAC / A3C / PPO / Unreal\ntask=0"]
    W0 -->|"opens"| ENV0["BTgymEnv list\nport_list"]
    TRAINER0 -->|"spawns"| RUNNER0["RunnerThread\nper env"]
    RUNNER0 -->|"step/reset"| ENV0

    W1 -->|"tf.Server"| TFSERVER1["tf worker server\n/job:worker/task:1"]
    W1 -->|"instantiates"| TRAINER1["BaseAAC / A3C / PPO / Unreal\ntask=1"]
    W1 -->|"opens"| ENV1["BTgymEnv list"]
    TRAINER1 -->|"spawns"| RUNNER1["RunnerThread\nper env"]
    RUNNER1 -->|"step/reset"| ENV1

    TRAINER0 -->|"async gradient push"| PSSERVER
    TRAINER1 -->|"async gradient push"| PSSERVER
    TRAINER0 -->|"sync pull"| PSSERVER
    TRAINER1 -->|"sync pull"| PSSERVER
```

Sources: [btgym/algorithms/worker.py:48-404](), [btgym/algorithms/aac.py:372-482]()

### Worker Lifecycle

Within `Worker.run()`:

1. `tf.train.ClusterSpec` is created from the shared `cluster_spec` dict.
2. A `tf.train.Server` starts for this job/task.
3. `BTgymEnv` instances are created from `env_config`, one per port in `port_list`.
4. The trainer (`BaseAAC` subclass) is instantiated — this builds the TF graph.
5. A `tf.train.SessionManager` manages session initialization and recovery.
6. If `initial_ckpt_dir` is set, `FastSaver._restore_model_params()` loads pre-trained weights.
7. `trainer.start(sess, summary_writer)` starts runner threads.
8. The main loop calls `trainer.process(sess)` until `global_step >= max_env_steps`.
9. The chief worker (`task == 0`) saves checkpoints every `save_secs` seconds via `FastSaver`.

`FastSaver` subclasses `tf.train.Saver` with `write_meta_graph=False` to avoid the freeze caused by meta-graph serialization on every save.

Sources: [btgym/algorithms/worker.py:184-404]()

---

## Data Flow: Environment to Gradient Update

**Diagram: Per-step data flow inside a single Worker**

```mermaid
sequenceDiagram
    participant RT as "RunnerThread\n(runner/)"
    participant ENV as "BTgymEnv"
    participant DG as "data_getter\n(rollout queue)"
    participant MEM as "Memory\n(memory.py)"
    participant BAAC as "BaseAAC.process()"
    participant TF as "TF Session\n(global network)"

    RT->>ENV: "step(action)"
    ENV-->>RT: "obs, reward, done, info"
    RT->>DG: "put Rollout on queue"
    BAAC->>DG: "get_data() -> Rollout"
    BAAC->>MEM: "add_rollout(rollout)"
    BAAC->>TF: "sync local <- global"
    BAAC->>TF: "run train_op with rollout"
    TF-->>BAAC: "gradients applied to global"
    BAAC->>MEM: "sample_uniform() for off-policy"
    BAAC->>TF: "run aux task losses"
```

Sources: [btgym/algorithms/aac.py:38-730](), [btgym/algorithms/memory.py:97-165](), [btgym/algorithms/worker.py:370-399]()

---

## Configuration Pattern

All three public classes follow the same configuration pattern used throughout BTgym: a `class_config_dict` with keys `class_ref` and `kwargs`.

```python
# Typical trainer_config passed to Launcher / Worker:
trainer_config = {
    'class_ref': A3C,   # or PPO, Unreal, BaseAAC
    'kwargs': {
        'rollout_length': 20,
        'episode_train_test_cycle': (1, 0),
        'model_gamma': 0.99,
        'opt_learn_rate': 1e-4,
        'use_off_policy_aac': False,
    }
}
```

The same pattern applies to `policy_config` (pointing to e.g. `StackedLstmPolicy`) and `env_config` (pointing to `BTgymEnv`).

Sources: [btgym/algorithms/worker.py:56-110](), [btgym/algorithms/aac.py:237-244]()

---

## Summary of Class Responsibilities

| Class | File | Responsibility |
|---|---|---|
| `BaseAAC` | `aac.py` | TF graph build, loss composition, train/process loop |
| `A3C` | `aac.py` | `BaseAAC` with `aac_loss_def` |
| `PPO` | `aac.py` | `BaseAAC` with `ppo_loss_def`, target policy |
| `Unreal` | `aac.py` | `BaseAAC` with auxiliary tasks enabled |
| `Worker` | `worker.py` | OS process: env setup, session management, checkpoint I/O |
| `FastSaver` | `worker.py` | `tf.train.Saver` without meta-graph writes |
| `Memory` | `memory.py` | Replay buffer with rebalanced priority sampling |
| `Launcher` | `launcher/base.py` | Cluster config, process spawning |
| `RunnerThread` | `runner/threadrunner.py` | Async rollout collection thread |
| `BaseAacPolicy` | `policy/` | Policy network (logits + value head) |
| `StackedLstmPolicy` | `policy/` | Multi-modal stacked LSTM policy |

---

# Page: BaseAAC Framework

# BaseAAC Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/__init__.py](btgym/algorithms/__init__.py)
- [btgym/algorithms/aac.py](btgym/algorithms/aac.py)
- [btgym/algorithms/memory.py](btgym/algorithms/memory.py)
- [btgym/algorithms/worker.py](btgym/algorithms/worker.py)
- [docs/.doctrees/btgym.doctree](docs/.doctrees/btgym.doctree)
- [docs/_modules/btgym/algorithms/aac.html](docs/_modules/btgym/algorithms/aac.html)
- [docs/_modules/btgym/algorithms/envs.html](docs/_modules/btgym/algorithms/envs.html)
- [docs/_modules/btgym/algorithms/worker.html](docs/_modules/btgym/algorithms/worker.html)
- [docs/_modules/btgym/datafeed.html](docs/_modules/btgym/datafeed.html)
- [docs/_modules/btgym/dataserver.html](docs/_modules/btgym/dataserver.html)
- [docs/_modules/btgym/rendering/plotter.html](docs/_modules/btgym/rendering/plotter.html)
- [docs/_modules/btgym/rendering/renderer.html](docs/_modules/btgym/rendering/renderer.html)
- [docs/_modules/btgym/server.html](docs/_modules/btgym/server.html)
- [docs/_modules/btgym/spaces.html](docs/_modules/btgym/spaces.html)
- [docs/btgym.html](docs/btgym.html)

</details>



## Purpose and Scope

This page documents the `BaseAAC` class ([btgym/algorithms/aac.py:38-843]()) — the central training framework in `btgym.algorithms`. It covers how `BaseAAC` constructs TensorFlow computation graphs, composes loss functions, manages on-policy rollouts and off-policy replay, implements auxiliary control tasks, and how the concrete algorithm variants `A3C`, `PPO`, and `Unreal` are derived from it.

- For the policy networks that `BaseAAC` instantiates, see [5.2](#5.2).
- For the runner and rollout collection logic, see [5.3](#5.3) and [5.4](#5.4).
- For the distributed `Launcher` and `Worker` that drive `BaseAAC.process()`, see [5.5](#5.5).
- For the individual loss function definitions, see [5.6](#5.6).

---

## Overview

`BaseAAC` is a configurable Asynchronous Advantage Actor-Critic (A3C) framework. It builds TensorFlow graphs for:

- **On-policy** training using rollouts from one or more environment runners.
- **Off-policy** training from a replay memory buffer.
- **Auxiliary tasks**: value function replay (VR), reward prediction (RP), and pixel control (PC), drawn from the UNREAL architecture.

It is designed to be subclassed or directly parameterized to produce `A3C`, `PPO`, and `Unreal` algorithm instances.

**File:** `btgym/algorithms/aac.py`  
**Exported from:** `btgym/algorithms/__init__.py`

```
from .aac import BaseAAC, Unreal, A3C, PPO
```

---

## Algorithm Variants

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class BaseAAC {
        +on_policy_loss
        +off_policy_loss
        +vr_loss
        +rp_loss
        +pc_loss
        +_make_loss()
        +_make_train_op()
        +_make_runners()
        +process()
        +start()
    }
    class A3C {
        uses aac_loss_def
        _use_target_policy=False
    }
    class PPO {
        uses ppo_loss_def
        _use_target_policy=True
        clip_epsilon
        num_epochs
        pi_prime_update_period
    }
    class Unreal {
        use_reward_prediction=True
        use_pixel_control=True
        use_value_replay=True
        use_off_policy_aac=True
    }
    BaseAAC <|-- A3C
    BaseAAC <|-- PPO
    BaseAAC <|-- Unreal
```

All three variants are defined in [btgym/algorithms/aac.py]() and exported via [btgym/algorithms/__init__.py:21]().

| Variant | Loss Function | Target Policy | Auxiliary Tasks |
|---|---|---|---|
| `A3C` | `aac_loss_def` | No | No |
| `PPO` | `ppo_loss_def` | Yes (`pi_prime`) | Optional |
| `Unreal` | `aac_loss_def` | No | VR + RP + PC |

Sources: [btgym/algorithms/aac.py:38-111](), [btgym/algorithms/__init__.py:21]()

---

## Constructor Parameters

`BaseAAC.__init__` accepts a large number of keyword arguments that control all aspects of training. They are grouped below by concern.

### Policy and Environment

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | instance or list | — | Environment instance(s); multiple → vectorized (PAAC-like) |
| `task` | int | — | Worker task ID |
| `policy_config` | dict | — | `{'class_ref': PolicyClass, 'kwargs': {...}}` |
| `runner_config` | dict or None | None | `{'class_ref': RunnerClass, 'kwargs': {...}}`; defaults to `RunnerThread` |
| `runner_fn_ref` | callable | `BaseEnvRunnerFn` | Runner logic if `runner_config` not set |

### Optimization

| Parameter | Type | Default | Description |
|---|---|---|---|
| `opt_learn_rate` | float or [hi, lo] | `1e-4` | Start learning rate; [hi, lo] samples log-uniformly |
| `opt_end_learn_rate` | float or None | None | Final learning rate for polynomial decay |
| `opt_decay_steps` | int or None | None | Decay steps in env steps; defaults to `opt_max_env_steps` |
| `opt_max_env_steps` | int | `10**7` | Total env steps before stopping |
| `model_gamma` | float | `0.99` | Discount factor |
| `model_gae_lambda` | float | `1.00` | GAE lambda |
| `model_beta` | float or [hi, lo] | `0.01` | Entropy regularization coefficient |
| `rollout_length` | int | `20` | On-policy rollout length (Truncated BPTT depth) |
| `time_flat` | bool | `False` | If True, forces TBPTT depth=1 (not recommended) |
| `num_epochs` | int | `1` | SGD passes per train step (>1 useful for PPO) |

### Replay Memory and Off-Policy

| Parameter | Type | Default | Description |
|---|---|---|---|
| `replay_memory_size` | int | `2000` | Frames stored per runner |
| `replay_batch_size` | int or None | None | Off-policy mini-batch size; defaults to `len(env_list)` |
| `replay_rollout_length` | int or None | None | Off-policy rollout length; defaults to `rollout_length` |
| `use_off_policy_aac` | bool | `False` | Apply full AAC loss off-policy |
| `use_value_replay` | bool | `False` | Value function replay auxiliary task |
| `use_reward_prediction` | bool | `False` | Reward prediction auxiliary task |
| `use_pixel_control` | bool | `False` | Pixel control auxiliary task |

### Auxiliary Task Weights

| Parameter | Type | Default | Description |
|---|---|---|---|
| `off_aac_lambda` | float or [hi, lo] | `1` | Weight on off-policy AAC loss |
| `vr_lambda` | float or [hi, lo] | `1.0` | Weight on value replay loss |
| `rp_lambda` | float or [hi, lo] | `1.0` | Weight on reward prediction loss |
| `pc_lambda` | float or [hi, lo] | `1.0` | Weight on pixel control loss |
| `rp_reward_threshold` | float | `0.1` | Absolute reward threshold for RP priority sampling |
| `rp_sequence_size` | int | `3` | Sample size for reward prediction |

### PPO-Specific

| Parameter | Type | Default | Description |
|---|---|---|---|
| `clip_epsilon` | float | `0.1` | Surrogate L-clip epsilon |
| `pi_prime_update_period` | int | `1` | Steps between `pi` → `pi_prime` sync |
| `_use_target_policy` | bool | `False` | Enable delayed target policy |

### Episode Train/Test Cycling

| Parameter | Type | Default | Description |
|---|---|---|---|
| `episode_train_test_cycle` | tuple | `(1, 0)` | `(N_train, N_test)` episode cycle pattern |
| `episode_summary_freq` | int | `2` | Write episode summary every N episodes |
| `env_render_freq` | int | `10` | Write render summary every N episodes |
| `model_summary_freq` | int | `100` | Write model summary every N train steps |

Sources: [btgym/algorithms/aac.py:55-187]()

---

## TensorFlow Graph Construction

`__init__` builds the complete TF graph during construction. The key steps are illustrated below.

**Graph Construction Sequence**

```mermaid
flowchart TD
    A["BaseAAC.__init__()"] --> B["_make_step_counters()\nglobal_step, global_episode"]
    B --> C{"use_global_network?"}
    C -->|Yes| D["_make_policy('global')\non PS device"]
    C -->|No| E["_make_dummy_policy()"]
    D --> F["_make_policy('local')\non worker device"]
    E --> F
    F --> G{"use_target_policy?"}
    G -->|Yes| H["_make_policy('local_prime')"]
    G -->|No| I["_make_dummy_policy()"]
    H --> J["_make_loss(pi, pi_prime)"]
    I --> J
    J --> K["_make_train_op(pi, pi_prime, pi_global)"]
    K --> L["_combine_summaries()"]
    L --> M["_make_runners(policy=pi)"]
    M --> N["data_getter list"]
```

Sources: [btgym/algorithms/aac.py:404-482]()

### Policy Network Instances

Each `BaseAAC` worker maintains up to four policy instances:

| Name | Attribute | Scope | Location | Purpose |
|---|---|---|---|---|
| Global (PS) | `self.network` / `pi_global` | `global` | Parameter server | Shared weights; receives gradient updates |
| Local (behavioral) | `self.local_network` / `pi` | `local` | Worker device | Runs environment; computes loss |
| Global prime | `self.network_prime` | `global_prime` | Parameter server | Target policy on PS (PPO) |
| Local prime | `self.local_network_prime` / `pi_prime` | `local_prime` | Worker device | Delayed target policy (PPO) |

Policy instances are created via `_make_policy(scope)` ([btgym/algorithms/aac.py:827-843]()) which calls `self.policy_class(**self.policy_kwargs)` inside the named variable scope.

Sources: [btgym/algorithms/aac.py:406-435]()

---

## Loss Function Composition

`_make_base_loss` ([btgym/algorithms/aac.py:496-600]()) builds the total loss as a weighted sum. Each component is optional and gated by a flag.

**Loss Composition Diagram**

```mermaid
flowchart TD
    on["on_policy_loss()\naac_loss_def or ppo_loss_def"] --> total["total loss"]
    
    subgraph "Off-policy (use_off_policy_aac)"
        off["off_policy_loss()\naac_loss_def"] -->|"* off_aac_lambda"| total
    end

    subgraph "Aux Tasks (from replay memory)"
        pc["pc_loss()\npc_loss_def"] -->|"* pc_lambda"| total
        vr["vr_loss()\nvalue_fn_loss_def"] -->|"* vr_lambda"| total
        rp["rp_loss()\nrp_loss_def"] -->|"* rp_lambda"| total
    end

    total --> optimizer["AdamOptimizer\n→ apply_gradients to pi_global"]
```

### On-Policy Loss Placeholders

These placeholders are attached to `pi` and fed per train step:

| Placeholder | Shape | Description |
|---|---|---|
| `pi.on_pi_act_target` | `[None, one_hot_depth]` | One-hot encoded actions taken |
| `pi.on_pi_adv_target` | `[None]` | Computed GAE advantages |
| `pi.on_pi_r_target` | `[None]` | Discounted returns |

### Auxiliary Task Placeholders

| Placeholder | Shape | Condition |
|---|---|---|
| `pi.pc_action` | `[None, action_tensor_shape]` | `use_pixel_control` |
| `pi.pc_target` | `[None, None, None]` | `use_pixel_control` |
| `pi.vr_target` | `[None]` | `use_value_replay` |
| `pi.rp_target` | `[None, 3]` | `use_reward_prediction` (3-class: neg/zero/pos) |

> **Note:** If `use_off_policy_aac=True`, `use_value_replay` is forced to `False` since they are redundant. See [btgym/algorithms/aac.py:342-345]().

Sources: [btgym/algorithms/aac.py:496-600]()

---

## Training Operation

`_make_train_op` ([btgym/algorithms/aac.py:602-656]()) constructs the gradient update pipeline.

**Key behaviors:**

- **Optimizer:** `tf.train.AdamOptimizer` with per-worker parameters, learning rate driven by `train_learn_rate` (a polynomial decay that also freezes during test episodes via `pi.train_phase`).
- **Gradient clipping:** `tf.clip_by_global_norm(..., 40.0)` applied to `tf.gradients(self.loss, pi.var_list)`.
- **Global step increment:** `inc_step` increments `global_step` by the batch size (number of observations in a rollout), not by 1.
- **Sync ops:**
  - `self.sync` / `self.sync_pi`: copies weights `pi_global → pi` (local sync before each training step).
  - `self.sync_pi_prime`: copies weights `pi → pi_prime` (for PPO target policy, every `pi_prime_update_period` steps).

```
grads_and_vars = zip(clipped_grads, pi_global.var_list)
train_op = optimizer.apply_gradients(grads_and_vars)
```

Sources: [btgym/algorithms/aac.py:602-656]()

---

## Runner and Replay Memory Setup

`_make_runners` ([btgym/algorithms/aac.py:740-792]()) creates one `RunnerThread` (or configured runner class) per environment in `env_list`.

**Runner Configuration Diagram**

```mermaid
flowchart LR
    env_list["env_list\n[env_0, env_1, ...]"] --> loop["for each env"]
    loop --> runner["RunnerThread(\n  env, policy=pi,\n  rollout_length,\n  memory_config\n)"]
    runner --> queue["runner.queue"]
    queue --> getter["make_data_getter(queue)\n→ data_getter[i]"]
```

When auxiliary tasks are enabled (`use_any_aux_tasks` or `use_off_policy_aac`), each runner is given a `Memory` configuration:

| `Memory` parameter | Source |
|---|---|
| `history_size` | `replay_memory_size` |
| `max_sample_size` | `replay_rollout_length` |
| `priority_sample_size` | `rp_sequence_size` |
| `reward_threshold` | `rp_reward_threshold` |
| `use_priority_sampling` | `use_reward_prediction` |

When `runner_config['class_ref'] == RunnerThread`, `make_data_getter` wraps the runner's queue as a blocking getter. For synchronous runners, `runner.get_data` is called directly. See [btgym/algorithms/aac.py:474-481]().

Sources: [btgym/algorithms/aac.py:740-792](), [btgym/algorithms/memory.py:13-55]()

---

## The `process()` Training Loop

`process(sess)` is the method called by `Worker.run()` on every iteration ([btgym/algorithms/worker.py:378-380]()). Its high-level logic is:

**Training Step Diagram**

```mermaid
sequenceDiagram
    participant W as "Worker.run()"
    participant T as "BaseAAC.process(sess)"
    participant R as "RunnerThread / data_getter"
    participant M as "Memory"
    participant TF as "TensorFlow Session"

    W->>T: process(sess)
    T->>TF: sync (pi_global → pi)
    T->>R: data_getter() → on-policy rollout
    T->>T: compute GAE advantages + returns
    T->>TF: feed on-policy placeholders\nrun train_op + inc_step
    alt use_off_policy_aac or use_any_aux_tasks
        T->>M: sample_uniform() → off-policy rollout
        T->>TF: feed off-policy placeholders\nrun train_op
    end
    alt use_reward_prediction
        T->>M: sample_priority() → RP batch
        T->>TF: feed rp_target\nrun train_op
    end
    alt use_pixel_control
        T->>M: sample_uniform() → PC batch
        T->>TF: feed pc_action, pc_target\nrun train_op
    end
    alt episode ended
        T->>TF: run ep_summary ops
    end
    alt model_summary_freq reached
        T->>TF: run model_summary_op
    end
```

### Train/Test Episode Cycling

The `episode_train_test_cycle=(N_train, N_test)` parameter controls whether the environment is queried in train or test mode. The runner receives a flag that determines which data split is used. The model's `train_learn_rate` is zeroed during test episodes via `pi.train_phase`, so no gradient updates happen during evaluation.

Sources: [btgym/algorithms/aac.py:283-298](), [btgym/algorithms/worker.py:375-381]()

---

## Summaries

`_combine_summaries` ([btgym/algorithms/aac.py:658-738]()) produces two sets of summary ops:

### Model-Wide Summaries (`model_summary_op`)

Emitted every `model_summary_freq` train steps:

- `model/grad_global_norm` — gradient norm after clipping
- `model/learn_rate` — current decayed learning rate
- `model/total_loss` — scalar total loss
- `model/var_global_norm` — parameter norm
- All loss-specific summaries from the individual loss function callables

### Episode Summaries (`ep_summary`)

Emitted every `episode_summary_freq` episodes. In BTGym mode:

- Rendered images for each of `env.render_modes + aux_render_modes`
- `episode_train/total_reward`
- `episode_train/cpu_time_sec`
- `episode_train/final_value`
- `episode_train/env_steps`
- Separate `episode_test/*` scalars for test episodes

Sources: [btgym/algorithms/aac.py:658-738]()

---

## Key Internal Attributes

| Attribute | Type | Description |
|---|---|---|
| `self.local_network` / `pi` | policy instance | The behavioral (local) policy |
| `self.local_network_prime` / `pi_prime` | policy instance | Target policy for PPO |
| `self.network` / `pi_global` | policy instance | Shared weights on parameter server |
| `self.runners` | list | One `RunnerThread` per environment |
| `self.data_getter` | list of callables | One per runner; returns completed rollouts |
| `self.global_step` | `tf.Variable` | Global env step counter (shared across workers) |
| `self.global_episode` | `tf.Variable` | Global episode counter |
| `self.sync` | TF op | Copies global → local weights |
| `self.train_op` | TF op | Applies gradient update to global network |
| `self.loss` | TF tensor | Total composite loss |
| `self.grads` | list of TF tensors | Clipped gradients |
| `self.learn_rate_decayed` | TF tensor | Polynomial decay schedule |

Sources: [btgym/algorithms/aac.py:396-482]()

---

## Relationship to Other Components

**Component Interaction Diagram**

```mermaid
flowchart TD
    Launcher["Launcher\n(btgym/algorithms/launcher/base.py)"] -->|"spawns"| Worker["Worker\n(btgym/algorithms/worker.py)"]
    Worker -->|"instantiates"| BaseAAC["BaseAAC / A3C / PPO / Unreal\n(btgym/algorithms/aac.py)"]
    BaseAAC -->|"_make_policy()"| PolicyNet["BaseAacPolicy / StackedLstmPolicy\n(btgym/algorithms/policy/)"]
    BaseAAC -->|"_make_runners()"| RunnerThread["RunnerThread\n(btgym/algorithms/runner/threadrunner.py)"]
    RunnerThread -->|"runs"| BTgymEnv["BTgymEnv\n(btgym/envs/)"]
    RunnerThread -->|"stores to"| Memory["Memory\n(btgym/algorithms/memory.py)"]
    Memory -->|"sample_uniform()\nsample_priority()"| BaseAAC
    RunnerThread -->|"rollout queue"| DataGetter["make_data_getter()\n(btgym/algorithms/rollout.py)"]
    DataGetter -->|"on-policy rollouts"| BaseAAC
    BaseAAC -->|"summaries"| SummaryWriter["tf.summary.FileWriter"]
```

Sources: [btgym/algorithms/aac.py:38-482](), [btgym/algorithms/worker.py:295-380](), [btgym/algorithms/__init__.py:20-25]()

---

# Page: Policy Networks

# Policy Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/launcher/base.py](btgym/algorithms/launcher/base.py)
- [btgym/algorithms/nn/networks.py](btgym/algorithms/nn/networks.py)
- [btgym/algorithms/policy/base.py](btgym/algorithms/policy/base.py)
- [btgym/algorithms/policy/stacked_lstm.py](btgym/algorithms/policy/stacked_lstm.py)
- [btgym/algorithms/runner/base.py](btgym/algorithms/runner/base.py)
- [btgym/algorithms/runner/synchro.py](btgym/algorithms/runner/synchro.py)
- [btgym/algorithms/runner/threadrunner.py](btgym/algorithms/runner/threadrunner.py)
- [btgym/research/casual_conv/networks.py](btgym/research/casual_conv/networks.py)
- [btgym/research/casual_conv/strategy.py](btgym/research/casual_conv/strategy.py)
- [btgym/research/gps/strategy.py](btgym/research/gps/strategy.py)
- [btgym/research/mldg/aac.py](btgym/research/mldg/aac.py)
- [btgym/research/mldg/memory.py](btgym/research/mldg/memory.py)
- [btgym/research/strategy_gen_4.py](btgym/research/strategy_gen_4.py)
- [docs/_modules/btgym/research/casual_conv/strategy.html](docs/_modules/btgym/research/casual_conv/strategy.html)

</details>



This page documents the policy network classes in `btgym.algorithms.policy`: `BaseAacPolicy` and `StackedLstmPolicy`, including their multi-modal observation encoding, recurrent state management, output heads, and auxiliary task networks. These classes define the TensorFlow computation graph used during both on-policy and off-policy training.

For the training algorithms that consume these policies, see [BaseAAC Framework](#5.1). For the runner classes that call `policy.act()` and `policy.get_initial_features()`, see [Runners and Experience Collection](#5.3). For the individual neural network layer functions (`conv_2d_network`, `lstm_network`, etc.), see [Neural Network Building Blocks](#5.6).

---

## Class Hierarchy

**Policy class diagram showing inheritance and file locations:**

```mermaid
classDiagram
    class BaseAacPolicy {
        "btgym/algorithms/policy/base.py"
        +ob_space: DictSpace
        +ac_space: ActionDictSpace
        +on_state_in: nested_placeholders
        +off_state_in: nested_placeholders
        +rp_state_in: nested_placeholders
        +on_logits
        +on_vf
        +on_lstm_init_state
        +on_lstm_state_out
        +get_initial_features()
        +act()
        +get_value()
        +get_pc_target()
        +get_sample_config()
    }

    class Aac1dPolicy {
        "btgym/algorithms/policy/base.py"
        +1D signal variant
    }

    class StackedLstmPolicy {
        "btgym/algorithms/policy/stacked_lstm.py"
        +lstm_layers: tuple(256 256)
        +share_encoder_params: bool
        +static_rnn: bool
        +shared_p_v: bool
        +on_lstm_1_init_state
        +on_lstm_2_init_state
        +get_initial_features()
    }

    class AacStackedRL2Policy {
        "btgym/algorithms/policy/stacked_lstm.py"
        +lstm_2_init_period: int
        +current_trial_num: int
        +get_initial_features()
    }

    BaseAacPolicy <|-- Aac1dPolicy
    BaseAacPolicy <|-- StackedLstmPolicy
    StackedLstmPolicy <|-- AacStackedRL2Policy
```

Sources: [btgym/algorithms/policy/base.py:22-447](), [btgym/algorithms/policy/stacked_lstm.py:10-749]()

---

## BaseAacPolicy

Defined in [btgym/algorithms/policy/base.py:22-396]().

`BaseAacPolicy` builds a single-LSTM advantage actor-critic graph that handles multi-modal observation spaces, on-policy and off-policy paths, and three auxiliary task heads (pixel control, value replay, reward prediction).

### Constructor Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `ob_space` | `DictSpace` | required | Observation space; must be `btgym.spaces.DictSpace` |
| `ac_space` | `ActionDictSpace` | required | Action space; must be `btgym.spaces.ActionDictSpace` |
| `rp_sequence_size` | int | required | Number of frames for reward prediction input |
| `lstm_class` | class | `BasicLSTMCell` | TF RNN cell class |
| `lstm_layers` | tuple | `(256,)` | Sizes of LSTM layers |
| `action_dp_alpha` | float | `200.0` | Temperature for DP action sampling (continuous spaces) |
| `aux_estimate` | bool | `False` | If True, registers `pixel_change` callback |

### Network Graph

The constructor wires a three-stage computation graph inline (no separate `build()` call):

**BaseAacPolicy computation graph:**

```mermaid
flowchart TD
    A["on_state_in['external']"] --> B["conv_2d_network()"]
    B --> C["reshape to [batch, time, depth]"]
    D["on_last_a_in"] --> E["reshape"]
    F["on_last_reward_in"] --> G["reshape"]
    H["on_state_in['internal']"] --> I["reshape (optional)"]
    C --> J["concat: stage2_input"]
    E --> J
    G --> J
    I --> J
    J --> K["lstm_network()\nlstm_layers"]
    K --> L["reshape to [batch*time, depth]"]
    L --> M["dense_aac_network()\non_logits, on_vf, on_sample"]

    N["off_state_in['external']"] --> O["conv_2d_network(reuse=True)"]
    O --> P["lstm_network(reuse=True)"]
    P --> Q["dense_aac_network(reuse=True)\noff_logits, off_vf"]

    R["rp_state_in['external']"] --> S["conv_2d_network(reuse=True)"]
    S --> T["dense_rp_network()\nrp_logits"]

    P --> U["duelling_pc_network()\npc_q"]
```

Sources: [btgym/algorithms/policy/base.py:112-253](), [btgym/algorithms/nn/networks.py:18-302]()

### Placeholders and Key Tensors

| Tensor / Attribute | Shape | Description |
|---|---|---|
| `on_state_in` | nested dict | On-policy observation input placeholders |
| `off_state_in` | nested dict | Off-policy observation input placeholders |
| `rp_state_in` | nested dict | Reward prediction observation placeholders |
| `on_last_a_in` | `[None, ac_space.encoded_depth]` | Previous action (encoded) |
| `on_last_reward_in` | `[None]` | Previous reward scalar |
| `on_batch_size` | scalar int32 | RNN batch dimension |
| `on_time_length` | scalar int32 | RNN time dimension |
| `on_logits` | `[batch*time, ac_space.one_hot_depth]` | Policy action logits |
| `on_vf` | `[batch*time]` | Value function estimate |
| `on_lstm_init_state` | nested tuple | Zero-filled LSTM initial state |
| `on_lstm_state_out` | nested tuple | LSTM context output |
| `on_lstm_state_pl_flatten` | list of placeholders | Feed placeholders for LSTM state |
| `off_logits` | `[batch*time, ...]` | Off-policy logits (shared weights) |
| `off_vf` | `[batch*time]` | Off-policy value (shared weights) |
| `vr_value` | alias of `off_vf` | Value replay target |
| `rp_logits` | `[rp_batch, 3]` | Reward prediction 3-class logits |
| `pc_q` | `[None, H, W, ac_size]` | Pixel control Q-values |
| `var_list` | list | Trainable + moving average variables |

Sources: [btgym/algorithms/policy/base.py:75-262]()

### Policy Methods

**`get_initial_features(state=None, context=None)`**  
Runs `sess.run(self.on_lstm_init_state)` to return a zero-state LSTM context tuple. Called by the runner at the start of each episode.

[btgym/algorithms/policy/base.py:268-277]()

**`act(observation, lstm_state, last_action, last_reward, deterministic=False)`**  
Runs a forward pass through the on-policy path. Feeds `on_state_in`, `on_lstm_state_pl_flatten`, `on_last_a_in`, `on_last_reward_in`, `on_batch_size=1`, `on_time_length=1`. Returns `(action_pack, logits, value, next_context)`.

- `action_pack` is a dict with keys `environment`, `encoded`, `one_hot`
- For discrete action spaces, samples from `softmax(logits)` via `np.random.multinomial` (or argmax if deterministic)
- For continuous action spaces, uses `sample_dp(logits, alpha=self.action_dp_alpha)`

[btgym/algorithms/policy/base.py:279-341]()

**`get_value(observation, lstm_state, last_action, last_reward)`**  
Runs forward pass returning only `on_vf`. Used by the runner to bootstrap returns at rollout boundaries.

[btgym/algorithms/policy/base.py:343-369]()

**`get_pc_target(state, last_state)`**  
Estimates pixel-change targets by running `pixel_change_2d_estimator` on two consecutive `external` states.

[btgym/algorithms/policy/base.py:371-386]()

---

## StackedLstmPolicy

Defined in [btgym/algorithms/policy/stacked_lstm.py:10-675]().

`StackedLstmPolicy` replaces the single-LSTM architecture with two stacked LSTMs and adds multi-stream observation encoding. It follows the NAV A3C architecture from Mirowski et al. (2016) and Wang et al. (2016).

### Constructor Arguments

| Argument | Default | Description |
|---|---|---|
| `state_encoder_class_ref` | `conv_2d_network` | Callable used to encode each observation mode |
| `lstm_class_ref` | `LayerNormBasicLSTMCell` | RNN cell class (LayerNorm by default, unlike base) |
| `lstm_layers` | `(256, 256)` | Size of LSTM_1 and LSTM_2 |
| `linear_layer_ref` | `noisy_linear` | Linear layer used in output heads |
| `share_encoder_params` | `False` | If True, reuse encoder weights across streams |
| `dropout_keep_prob` | `1.0` | Dropout probability for encoder |
| `static_rnn` | `True` | Use `tf.nn.static_rnn` vs `tf.nn.dynamic_rnn` |
| `shared_p_v` | `False` | If True, LSTM_2 produces both policy logits and value |

### Two-LSTM Architecture

The key structural change versus `BaseAacPolicy` is the separation of inputs across two LSTM layers:

**StackedLstmPolicy data flow:**

```mermaid
flowchart TD
    EXT["on_state_in['external']"] --> ENC["state_encoder_class_ref\nper stream, concat"]
    INT["on_state_in['internal']"] --> IENC["state_encoder_class_ref\nper stream, concat"]

    ENC --> LSTM1_IN["concat:\nexternal_encoded + last_reward"]
    LSTM1_IN --> LSTM1["lstm_network('lstm_1')\nlstm_layers[0]"]
    LSTM1 --> LOGITS["dense_aac_network('aac_dense_pi')\non_logits (if not shared_p_v)"]

    LSTM1 --> LSTM2_IN
    ENC --> LSTM2_IN["concat:\nexternal_encoded + last_action\n+ internal_encoded + lstm1_out"]
    IENC --> LSTM2_IN
    ACT["on_last_a_in"] --> LSTM2_IN
    LSTM2_IN --> LSTM2["lstm_network('lstm_2')\nlstm_layers[-1]"]
    LSTM2 --> VF["dense_aac_network('aac_dense_vfn')\non_vf"]
    LSTM2 --> BOTH["dense_aac_network('aac_dense_pi_vfn')\non_logits + on_vf (if shared_p_v)"]
```

Sources: [btgym/algorithms/policy/stacked_lstm.py:148-383]()

**Input routing summary:**

| Input | Feeds Into |
|---|---|
| Encoded `external` + last reward | LSTM_1 |
| Encoded `external` + last action + encoded `internal` + LSTM_1 output | LSTM_2 |
| LSTM_1 output | Policy logits (if `shared_p_v=False`) |
| LSTM_2 output | Value function (always); also logits if `shared_p_v=True` |

### Multi-Modal Observation Encoding

The `modes_to_encode` list is `['external', 'internal']`. For each mode:

- If the mode's value in `on_state_in` is a **dict** (e.g. multi-asset `external`): each stream is encoded separately using `state_encoder_class_ref`, then all encoded streams are concatenated along the last axis.
- If the mode's value is a **tensor** (single stream): it is encoded directly.

Parameter sharing across streams within a mode is controlled by `share_encoder_params` / `reuse_encoder_params`. The off-policy path always uses `reuse=True` to share with the on-policy encoder.

[btgym/algorithms/policy/stacked_lstm.py:148-192](), [btgym/algorithms/policy/stacked_lstm.py:385-422]()

### LSTM State Management

Each LSTM has its own set of state tensors. They are combined into unified tuples for the runner interface:

| Attribute | Content |
|---|---|
| `on_lstm_1_init_state` | Zero state for LSTM_1 |
| `on_lstm_1_state_out` | Output context from LSTM_1 |
| `on_lstm_1_state_pl_flatten` | Feed placeholders for LSTM_1 context |
| `on_lstm_2_init_state` | Zero state for LSTM_2 |
| `on_lstm_2_state_out` | Output context from LSTM_2 |
| `on_lstm_2_state_pl_flatten` | Feed placeholders for LSTM_2 context |
| `on_lstm_init_state` | `(lstm_1_init, lstm_2_init)` tuple |
| `on_lstm_state_out` | `(lstm_1_out, lstm_2_out)` tuple |
| `on_lstm_state_pl_flatten` | `lstm_1_pl_flatten + lstm_2_pl_flatten` list |

The off-policy path defines its own `off_lstm_1_state_pl_flatten` and `off_lstm_2_state_pl_flatten`, which are concatenated into `off_lstm_state_pl_flatten`.

[btgym/algorithms/policy/stacked_lstm.py:381-383](), [btgym/algorithms/policy/stacked_lstm.py:562-564]()

### Dropout

A `train_phase` boolean placeholder controls dropout. At inference (e.g. during `act()`), the feeder sets `train_phase=False`, which sets `keep_prob=1.0` via:

```
self.keep_prob = 1.0 - (1.0 - self.dropout_keep_prob) * tf.cast(self.train_phase, tf.float32)
```

[btgym/algorithms/policy/stacked_lstm.py:119-130]()

---

## AacStackedRL2Policy

Defined in [btgym/algorithms/policy/stacked_lstm.py:678-748]().

`AacStackedRL2Policy` extends `StackedLstmPolicy` to implement RL² (Duan et al., 2016). The only behavioral change is in `get_initial_features()`, which controls whether LSTM_2's context is reset between episodes.

### Context Reset Logic

```
get_initial_features(state, context)
```

- **LSTM_1** is always reset to zero at every episode boundary.
- **LSTM_2** is reset if **any** of these conditions hold:
  - `state['metadata']['trial_num']` changed (new training trial)
  - `context is None` (initial call)
  - `state['metadata']['type']` is non-zero (test episode)
  - `self.current_ep_num % lstm_2_init_period == 0`
- Otherwise, LSTM_2 context is carried over from the previous episode's output.

This allows LSTM_2 to function as a slow meta-learning memory across episodes within a trial, while LSTM_1 resets each episode.

[btgym/algorithms/policy/stacked_lstm.py:698-748]()

**Context reset decision table:**

| Condition | LSTM_1 reset | LSTM_2 reset |
|---|---|---|
| New trial (`trial_num` changed) | ✓ | ✓ |
| First call (`context is None`) | ✓ | ✓ |
| Test episode (`type != 0`) | ✓ | ✓ |
| Every `lstm_2_init_period` episodes | ✓ | ✓ |
| Same trial, same type, within period | ✓ | ✗ (carried over) |

---

## Auxiliary Task Heads

All three auxiliary tasks defined in `BaseAacPolicy` are present in `StackedLstmPolicy`, though pixel control is disabled in `StackedLstmPolicy` (wrapped in `if False:` block).

**Auxiliary task wiring in StackedLstmPolicy:**

```mermaid
flowchart LR
    OFF["off-policy\nLSTM_2 output"] --> VR["vr_value\n= off_vf"]
    OFF --> PC["pc_q via\nduelling_pc_network\n(DISABLED)"]
    RP_EXT["rp_state_in['external']\nencoded (reuse=True)"] --> RP["dense_rp_network()\nrp_logits"]

    VR --> VR_LOSS["Value Replay Loss\n(BaseAAC)"]
    RP --> RP_LOSS["Reward Prediction Loss\n(BaseAAC)"]
    PC --> PC_LOSS["Pixel Control Loss\n(BaseAAC, disabled)"]
```

| Task | Key Tensors | Notes |
|---|---|---|
| Value Replay | `vr_value` = `off_vf` | Fully shared with off-policy pass; no extra params |
| Reward Prediction | `rp_state_in`, `rp_logits` | Encoder shared; 3-class classifier after `dense_rp_network` |
| Pixel Control | `pc_q`, `pc_change_state_in` | Present in `BaseAacPolicy`; disabled in `StackedLstmPolicy` |

Sources: [btgym/algorithms/policy/stacked_lstm.py:566-675](), [btgym/algorithms/policy/base.py:204-252]()

---

## Network Building Block Functions

These functions from [btgym/algorithms/nn/networks.py]() are called by policy constructors to wire the graph:

| Function | Stage | Output |
|---|---|---|
| `conv_2d_network(x, ob_space, ac_space, ...)` | 1 | Encoded feature tensor from 2D input |
| `lstm_network(x, lstm_sequence_length, lstm_class, lstm_layers, ...)` | 2 | `(outputs, init_state, state_out, state_pl_flatten)` |
| `dense_aac_network(x, ac_space_depth, ...)` | 3 | `(logits, vf, sample)` |
| `dense_rp_network(x, ...)` | 3 | `rp_logits` (3-class) |
| `pixel_change_2d_estimator(ob_space, ...)` | util | `(state_in, last_state_in, target)` |
| `duelling_pc_network(x, ac_space, ...)` | 3 | `pc_q` tensor `[None, H, W, ac_size]` |

`dense_aac_network` applies layer normalization to the logits output and uses `normalized_columns_initializer` for both action and value heads. By default it uses `noisy_linear` as the linear layer.

Sources: [btgym/algorithms/nn/networks.py:18-302]()

---

## Observation Space Compatibility

Policies enforce that `ob_space` is a `DictSpace` and `ac_space` is an `ActionDictSpace`. The `StackedLstmPolicy` further requires that keys `external` and `internal` exist at the top level of `ob_space`.

The `datetime` key is optionally supported: if present in `on_state_in`, it is reshaped and was originally intended as additional input to one of the LSTM layers (code exists but is commented out in the current version).

[btgym/algorithms/policy/stacked_lstm.py:62-69](), [btgym/algorithms/policy/stacked_lstm.py:148-153](), [btgym/algorithms/policy/stacked_lstm.py:263-273]()

---

## Variable Collections

At the end of each policy constructor, `var_list` is assembled for checkpointing and gradient computation:

```python
self.var_list = tf.get_collection(tf.GraphKeys.TRAINABLE_VARIABLES, tf.get_variable_scope().name)
self.var_list += moving_var_list + renorm_var_list
```

This captures trainable weights plus batch normalization moving averages under the current variable scope.

[btgym/algorithms/policy/stacked_lstm.py:663-665]()

---

# Page: Runners and Experience Collection

# Runners and Experience Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/__init__.py](btgym/algorithms/__init__.py)
- [btgym/algorithms/aac.py](btgym/algorithms/aac.py)
- [btgym/algorithms/launcher/base.py](btgym/algorithms/launcher/base.py)
- [btgym/algorithms/memory.py](btgym/algorithms/memory.py)
- [btgym/algorithms/policy/base.py](btgym/algorithms/policy/base.py)
- [btgym/algorithms/runner/base.py](btgym/algorithms/runner/base.py)
- [btgym/algorithms/runner/synchro.py](btgym/algorithms/runner/synchro.py)
- [btgym/algorithms/runner/threadrunner.py](btgym/algorithms/runner/threadrunner.py)
- [btgym/algorithms/worker.py](btgym/algorithms/worker.py)
- [btgym/research/mldg/aac.py](btgym/research/mldg/aac.py)

</details>



This page describes how rollout data is collected from BTgym environments and delivered to the training algorithm. It covers `BaseSynchroRunner`, `VerboseSynchroRunner`, `RunnerThread`, and `BaseEnvRunnerFn` — the components responsible for stepping through episodes, constructing experience tuples, managing replay memory population, and distinguishing test from train episodes.

For details on what is done with collected rollouts after they arrive at the trainer (GAE computation, replay sampling), see [Rollouts and Replay Memory](#5.4). For how `BaseAAC` uses runner data in the training loop, see [BaseAAC Framework](#5.1). For the policy `act()` and `get_value()` methods called by runners, see [Policy Networks](#5.2).

---

## Runner Variants

Two distinct runner designs exist in the codebase, selectable via `runner_config` when constructing `BaseAAC`.

| Class | File | Concurrency | Data delivery |
|---|---|---|---|
| `RunnerThread` | `btgym/algorithms/runner/threadrunner.py` | Daemon thread | `queue.Queue` (async) |
| `BaseSynchroRunner` | `btgym/algorithms/runner/synchro.py` | In-process | `.get_data()` call (sync) |
| `VerboseSynchroRunner` | `btgym/algorithms/runner/synchro.py` | In-process | `.get_data()` call (sync) |

`RunnerThread` is the legacy default for `BaseAAC`. `BaseSynchroRunner` is the standard for research algorithms like `AMLDG` that need direct control over when and how data is collected.

Sources: [btgym/algorithms/runner/threadrunner.py:14-120](), [btgym/algorithms/runner/synchro.py:12-21](), [btgym/algorithms/aac.py:247-256]()

---

## Architecture Overview

**Diagram: Runner variants and their relationships to training components**

```mermaid
flowchart TD
    BaseAAC["BaseAAC._make_runners()"]

    subgraph "Async path"
        RT["RunnerThread\n(threading.Thread)"]
        BERF["BaseEnvRunnerFn\n(generator)"]
        Q["queue.Queue(5)"]
        DG["make_data_getter(queue)"]
        RT -->|"runs"| BERF
        BERF -->|"yield data"| Q
        Q -->|"read"| DG
    end

    subgraph "Sync path"
        BSR["BaseSynchroRunner"]
        VSR["VerboseSynchroRunner"]
        GD["runner.get_data()"]
        VSR -->|"extends"| BSR
        BSR --> GD
    end

    BaseAAC -->|"runner_config class_ref=RunnerThread"| RT
    BaseAAC -->|"runner_config class_ref=BaseSynchroRunner"| BSR
    DG -->|"data_getter[i]"| BaseAAC
    GD -->|"data_getter[i]"| BaseAAC

    BSR -->|"calls"| ENV["BTgymEnv\n.reset() / .step()"]
    RT -->|"BERF calls"| ENV
    BSR -->|"calls"| POL["policy.act()\npolicy.get_value()"]
    RT -->|"BERF calls"| POL
    BSR -->|"add(experience)"| MEM["Memory\n(replay buffer)"]
    RT -->|"add(experience)"| MEM
```

Sources: [btgym/algorithms/aac.py:471-482](), [btgym/algorithms/runner/threadrunner.py:88-119](), [btgym/algorithms/runner/synchro.py:427-563](), [btgym/algorithms/runner/base.py:1-315]()

---

## RunnerThread

`RunnerThread` [btgym/algorithms/runner/threadrunner.py:14-120]() is a daemon `threading.Thread`. Once started via `start_runner(sess, summary_writer)`, it runs indefinitely in the background.

Its `_run()` method calls `BaseEnvRunnerFn` (or another function provided via `runner_fn_ref`) as a Python generator. Each `next()` call on the generator yields one data dictionary. The thread puts each yielded item onto a `queue.Queue(5)`.

The trainer reads from this queue via a `make_data_getter` wrapper [btgym/algorithms/aac.py:477](), which calls `queue.get(timeout=...)` to block until data is ready.

### BaseEnvRunnerFn

`BaseEnvRunnerFn` [btgym/algorithms/runner/base.py:7-315]() is the default generator function executed inside `RunnerThread`. It:

1. Resets the environment using `policy.get_sample_config()` for data sampling control.
2. Iterates up to `rollout_length` steps, calling `policy.act()` and `env.step()` each iteration.
3. After each step, creates an experience dictionary and bootstraps the previous one with the current `value_` estimate.
4. On terminal: resets the environment and collects episode statistics.
5. When `memory.is_full()`, yields the accumulated data dict and clears per-episode stats.

Only non-test experiences are added to `Memory`. Test detection is done by checking `state['metadata']['type']` [btgym/algorithms/runner/base.py:178-186]().

Sources: [btgym/algorithms/runner/base.py:75-314](), [btgym/algorithms/runner/threadrunner.py:99-119]()

---

## BaseSynchroRunner

`BaseSynchroRunner` [btgym/algorithms/runner/synchro.py:12-563]() does not run in a background thread. The caller explicitly calls `get_data()` to collect one rollout. This gives the trainer precise control over the collection policy (e.g., to synchronize parameter updates between rollouts).

### Initialization

Key constructor parameters:

| Parameter | Type | Purpose |
|---|---|---|
| `env` | BTgymEnv | Environment to step through |
| `policy` | policy object | Policy to execute |
| `rollout_length` | int | Steps per `get_data()` call |
| `memory_config` | dict or None | Replay memory configuration |
| `test_conditions` | dict or None | State sub-dict pattern that marks an experience as a test experience |
| `test_deterministic` | bool | If True, use deterministic actions during test episodes |
| `episode_summary_freq` | int | Emit episode stats every N episodes |
| `env_render_freq` | int | Emit render images every N episodes |

If `test_conditions` is `None`, the default is:

```
{
  'state': {
    'metadata': {
      'type': 1,
      'trial_type': 1
    }
  }
}
```

This means an episode is considered a test episode only when both `metadata['type'] == 1` and `metadata['trial_type'] == 1`.

Sources: [btgym/algorithms/runner/synchro.py:23-161]()

### `start()`

[btgym/algorithms/runner/synchro.py:175-197]()

Initializes the runner by:
1. Running `get_init_experience()` to get the first state.
2. If a `memory_config` was provided, calling `get_data()` in a loop until `memory.is_full()`.

### `get_init_experience()`

[btgym/algorithms/runner/synchro.py:199-288]()

Starts a new episode. Calls `env.reset(**data_sample_config)`, determines `is_test` by checking the initial state against `test_conditions`, resets the RNN context, and takes one step to produce the first (incomplete) experience.

### `get_experience()`

[btgym/algorithms/runner/synchro.py:290-343]()

Advances the episode by one step. Calls `policy.act()` then `env.step()`. Returns an incomplete experience (missing bootstrapped `r`).

### `get_data()`

[btgym/algorithms/runner/synchro.py:427-563]()

The primary data collection method. Collects one rollout of up to `rollout_length` experiences.

**Diagram: `get_data()` state machine inside BaseSynchroRunner**

```mermaid
stateDiagram-v2
    [*] --> "Check terminal_end"
    "Check terminal_end" --> "get_init_experience()" : "terminal_end or force_new_episode"
    "Check terminal_end" --> "Collect loop" : "continuing episode"
    "get_init_experience()" --> "Collect loop"

    "Collect loop" --> "pre_experience is terminal?" : "rollout.size < rollout_length-1"
    "pre_experience is terminal?" --> "Finalize terminal" : "yes"
    "pre_experience is terminal?" --> "get_experience()" : "no"

    "Finalize terminal" --> "get_train_stat()"
    "Finalize terminal" --> "get_test_stat()"
    "Finalize terminal" --> "get_ep_render()"
    "Finalize terminal" --> "rollout.add(pre_experience)"
    "get_train_stat()" --> "Push to Memory if not is_test"
    "rollout.add(pre_experience)" --> "Exit loop"

    "get_experience()" --> "Bootstrap pre_experience.r from next value"
    "Bootstrap pre_experience.r from next value" --> "rollout.add(pre_experience)"
    "rollout.add(pre_experience)" --> "Push to Memory if not is_test"
    "Push to Memory if not is_test" --> "Collect loop"

    "Exit loop" --> "Bootstrap final if not terminal"
    "Bootstrap final if not terminal" --> "Build data dict"
    "Build data dict" --> [*]
```

Sources: [btgym/algorithms/runner/synchro.py:427-563]()

### `get_batch()`

[btgym/algorithms/runner/synchro.py:565-649]()

Collects `size` or more rollouts, optionally requiring at least one terminal rollout (`require_terminal=True`) and optionally restricting all episodes to a single trial (`same_trial=True`). Returns a list of `get_data()` dictionaries plus a list of terminal RNN contexts.

---

## VerboseSynchroRunner

`VerboseSynchroRunner` [btgym/algorithms/runner/synchro.py:652-765]() extends `BaseSynchroRunner` with additional per-episode visualizations. It overrides `get_ep_render()` to also generate plots from accumulated episode data (action probabilities, value function, LSTM hidden states).

Implemented auxiliary render modes:

| Mode key | Content |
|---|---|
| `action_prob` | Softmax of action logits over the episode |
| `value_fn` | Value function estimate over the episode |
| `lstm_1_h` | First LSTM layer hidden state heatmap |
| `lstm_2_h` | Second LSTM layer hidden state heatmap |

It also overrides `start()` to call `self.env.renderer.initialize_pyplot()` before data collection begins [btgym/algorithms/runner/synchro.py:741-764]().

These modes must be passed as `aux_render_modes` to `BaseAAC` and are stored in `ep_accum` during `get_init_experience()` and `get_experience()` calls.

Sources: [btgym/algorithms/runner/synchro.py:652-765]()

---

## Experience Dictionary Structure

Each experience collected by a runner is a Python dict with the following keys:

| Key | Content |
|---|---|
| `position` | `{'episode': int, 'step': int}` — position in local episode |
| `state` | Observation dict from `env.reset()` or `env.step()` |
| `action` | One-hot encoded action vector |
| `reward` | Scalar reward from environment |
| `value` | Policy value estimate at this state |
| `terminal` | Bool, whether this is the last step of the episode |
| `context` | RNN state (LSTM tuple) used to produce this action |
| `last_action` | Encoded action from the previous step |
| `last_reward` | Reward from the previous step |
| `r` | Bootstrapped return (set after the next experience is collected, or 0 at terminal) |
| `info` | Last info dict returned by `env.step()` |

Additional keys can be added by `policy.callback` entries (e.g., `pixel_change` for pixel control auxiliary task).

Sources: [btgym/algorithms/runner/synchro.py:258-288](), [btgym/algorithms/runner/base.py:88-103]()

---

## Data Dictionary Returned by `get_data()`

`BaseSynchroRunner.get_data()` returns a dict with the following fields:

| Key | Type | Content |
|---|---|---|
| `on_policy` | `Rollout` | The freshly collected on-policy rollout |
| `terminal` | bool | Whether the rollout ended an episode |
| `off_policy` | `Rollout` or `None` | Uniform sample from replay `Memory` |
| `off_policy_rp` | `Rollout` or `None` | Priority (rebalanced) sample from `Memory` for reward prediction |
| `ep_summary` | dict or `{}` | Train episode statistics (total_r, cpu_time, final_value, steps) |
| `test_ep_summary` | dict or `{}` | Test episode statistics |
| `render_summary` | dict or `None` | Rendered images keyed by render mode string |
| `is_test` | bool | Whether the rollout came from a test episode |

Sources: [btgym/algorithms/runner/synchro.py:553-563]()

---

## Test vs. Train Episode Tracking

Runners track whether the current episode is a test episode via the `is_test` flag, set once at episode start and held constant for the duration of the episode.

**Diagram: `is_test` determination and downstream effects**

```mermaid
flowchart LR
    reset["env.reset(data_sample_config)"]
    init_state["init_state\n(observation dict)"]
    check["is_subdict(test_conditions,\n state: init_state)"]
    is_test_true["is_test = True"]
    is_test_false["is_test = False"]
    deterministic["policy.act(deterministic=True)"]
    stochastic["policy.act(deterministic=False)"]
    skip_mem["Memory.add() skipped"]
    add_mem["Memory.add(experience)"]
    test_stat["get_test_stat() fills\ntest_ep_summary"]
    train_stat["get_train_stat() fills\nep_summary"]

    reset --> init_state --> check
    check -->|"match"| is_test_true
    check -->|"no match"| is_test_false
    is_test_true --> deterministic
    is_test_false --> stochastic
    is_test_true --> skip_mem
    is_test_false --> add_mem
    is_test_true --> test_stat
    is_test_false --> train_stat
```

The `test_conditions` dict is checked using `is_subdict()` from `btgym/algorithms/utils.py`, which returns `True` if the condition dict is a strict sub-dictionary of the state dict.

Sources: [btgym/algorithms/runner/synchro.py:229-231](), [btgym/algorithms/runner/synchro.py:522-527](), [btgym/algorithms/runner/synchro.py:345-398]()

---

## How BaseAAC Creates and Uses Runners

`BaseAAC._make_runners()` [btgym/algorithms/aac.py:740-792]() creates one runner per environment in `self.env_list`. Each runner gets:

- The shared `policy` (local worker network)
- A `memory_config` dict (if auxiliary tasks or off-policy AAC is enabled)
- Episode summary TF placeholders (`ep_summary`)
- `rollout_length`, `episode_summary_freq`, `env_render_freq` from the trainer config

After creating runners, `BaseAAC.__init__()` selects the appropriate data getter method [btgym/algorithms/aac.py:475-480]():

```
if runner_config['class_ref'] == RunnerThread:
    self.data_getter = [make_data_getter(runner.queue) for runner in self.runners]
else:
    self.data_getter = [runner.get_data for runner in self.runners]
```

This means `self.data_getter[i]()` always returns the same dict structure regardless of which runner type is in use.

**Diagram: Runner instantiation inside BaseAAC**

```mermaid
flowchart TD
    BAAC["BaseAAC.__init__()"]
    MR["_make_runners(policy)"]
    BAAC --> MR

    MR -->|"for env in env_list"| RC{"runner_config\nclass_ref?"}
    RC -->|"RunnerThread"| RT2["RunnerThread(\nenv, policy, task,\nrollout_length,\nmemory_config, ...)"]
    RC -->|"BaseSynchroRunner"| BSR2["BaseSynchroRunner(\nenv, policy, task,\nrollout_length,\nmemory_config, ...)"]

    RT2 --> DG1["make_data_getter(runner.queue)"]
    BSR2 --> DG2["runner.get_data"]
    DG1 --> DATAGETTER["self.data_getter[i]"]
    DG2 --> DATAGETTER

    DATAGETTER -->|"called each train step"| PROCESS["BaseAAC.process(sess)"]
```

Sources: [btgym/algorithms/aac.py:740-792](), [btgym/algorithms/aac.py:471-481]()

---

## Runner Startup Sequence

Both runner types must be started before the training loop begins. `BaseAAC.start()` calls `_start_runners()`, which calls either `runner.start_runner(sess, summary_writer)` (for `RunnerThread`) or `runner.start(sess, summary_writer, ...)` (for `BaseSynchroRunner`).

For `RunnerThread`, startup launches the daemon thread which immediately begins collecting into the queue [btgym/algorithms/runner/threadrunner.py:77-87]().

For `BaseSynchroRunner`, startup resets the environment once and pre-fills the replay memory if configured [btgym/algorithms/runner/synchro.py:175-197]().

Sources: [btgym/algorithms/runner/threadrunner.py:77-87](), [btgym/algorithms/runner/synchro.py:175-197](), [btgym/algorithms/aac.py:844-900]()

---

# Page: Rollouts and Replay Memory

# Rollouts and Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/__init__.py](btgym/algorithms/__init__.py)
- [btgym/algorithms/aac.py](btgym/algorithms/aac.py)
- [btgym/algorithms/memory.py](btgym/algorithms/memory.py)
- [btgym/algorithms/rollout.py](btgym/algorithms/rollout.py)
- [btgym/algorithms/worker.py](btgym/algorithms/worker.py)

</details>



This page documents the data structures used to collect, store, and sample experience in btgym's asynchronous training loop: the `Rollout` class (experience accumulation and return computation) and the `Memory` class (replay buffer with rebalanced sampling). For how runners collect experiences and populate these structures, see [Runners and Experience Collection](#5.3). For how `BaseAAC` consumes processed batches to compute losses, see [BaseAAC Framework](#5.1).

---

## Overview

Each worker's runner thread produces a stream of *experience frames* — one per environment step. These frames are grouped into *rollouts* for on-policy training and deposited into a *replay memory* for off-policy auxiliary tasks. Two classes handle this:

| Class | File | Role |
|---|---|---|
| `Rollout` | `btgym/algorithms/rollout.py` | Accumulates frames; computes GAE returns and reward-prediction targets |
| `Memory` | `btgym/algorithms/memory.py` | Circular buffer; serves uniform and priority (rebalanced) samples |
| `_DummyMemory` | `btgym/algorithms/memory.py` | No-op placeholder when auxiliary tasks are disabled |
| `make_data_getter` | `btgym/algorithms/rollout.py` | Queue-based rollout consumer factory |

---

## Experience Frame Schema

The constant `ExperienceConfig` in `btgym/algorithms/rollout.py` names the fields stored per environment step:

[btgym/algorithms/rollout.py:17-18]()

| Field | Description |
|---|---|
| `position` | Dict with episode number and step index |
| `state` | Multi-modal observation dict from the environment |
| `action` | Action taken |
| `reward` | Scalar reward received |
| `value` | Policy value estimate `V(s)` |
| `terminal` | Boolean episode-done flag |
| `r` | Bootstrapped return (set at rollout end) |
| `context` | LSTM hidden state at this step |
| `last_action_reward` | Concatenated previous action and reward (auxiliary input) |
| `pixel_change` | Per-channel pixel difference (for pixel-control task) |

---

## Rollout Class

**File:** `btgym/algorithms/rollout.py`

`Rollout` extends `dict`. Its values are lists (one element per time step), where each element is a numpy array, tuple, or `LSTMStateTuple`. Nested observation dicts are mirrored as nested `dict` of lists.

### Rollout lifecycle diagram

**Rollout accumulation and processing flow**

```mermaid
flowchart TD
    ENV["BTgymEnv.step()"] --> FRAME["experience frame dict"]
    FRAME --> ADD["Rollout.add(values)"]
    ADD --> ROLL["Rollout (dict of lists)"]
    ROLL --> PROC["Rollout.process(gamma, gae_lambda)"]
    PROC --> BATCH["processed batch dict\n(np.arrays, ready for feed_dict)"]
    ROLL --> PROCRP["Rollout.process_rp(reward_threshold)"]
    PROCRP --> RPBATCH["batch with rp_target one-hot"]
    ROLL --> MEMFEED["Memory.add_rollout(rollout)"]
    MEMFEED --> MEM["Memory._frames deque"]
    MEM --> USAMP["Memory.sample_uniform(sequence_size)"]
    MEM --> PSAMP["Memory._sample_priority(size)"]
    USAMP --> OFFROLL["off-policy Rollout"]
    PSAMP --> OFFROLL
    OFFROLL --> PROC
```

Sources: `btgym/algorithms/rollout.py`, `btgym/algorithms/memory.py`

---

### Adding Frames

`Rollout.add(values)` [btgym/algorithms/rollout.py:47-95]() recursively walks the value dict and appends each leaf to the corresponding list in the rollout dict. It handles:

- Plain `dict` → recurse
- `tuple` → element-wise recurse
- `LSTMStateTuple` → recurse into `c` and `h`
- Scalar/array → append to list

`Rollout.size` is incremented on each top-level call.

`add_memory_sample(sample)` [btgym/algorithms/rollout.py:97-103]() is a convenience wrapper that builds a rollout from a list of frame dicts returned by memory sampling.

---

### Processing: GAE and Return Computation

`Rollout.process(gamma, gae_lambda, size, time_flat)` [btgym/algorithms/rollout.py:105-165]() converts the accumulated lists into arrays and computes:

**Discounted return (`r`):**

```
rewards_plus_v = rewards + [V_bootstrap]
batch['r'] = discount(rewards_plus_v, gamma)[:-1]
```

**Generalized Advantage Estimate (`advantage`)**, implementing equation (16) from the [GAE paper (arXiv 1506.02438)](https://arxiv.org/abs/1506.02438):

```
delta_t = r_t + gamma * V(s_{t+1}) - V(s_t)
batch['advantage'] = discount(delta_t, gamma * gae_lambda)
```

The `discount` function is defined in `btgym/algorithms/math_utils.py`.

**Output shape depends on `time_flat`:**

| `time_flat` | `batch['context']` | Array shape |
|---|---|---|
| `False` | Single LSTM state for rollout start | `[1, time_steps, depth]` |
| `True` | LSTM state per frame | `[batch_size, 1, depth]` where `batch_size = time_steps` |

If `size` is given and `time_flat=False`, arrays are zero-padded to `size` via `batch_pad` from `btgym/algorithms/utils.py`.

---

### Processing for Reward Prediction

`Rollout.process_rp(reward_threshold)` [btgym/algorithms/rollout.py:167-199]() prepares a sample for the reward-prediction auxiliary task:

1. Pops the last frame.
2. Calls `process(gamma=1)` on the remaining frames.
3. Classifies the last frame's reward into three classes and produces a one-hot `rp_target`:

| Condition | Class | One-hot |
|---|---|---|
| `r > reward_threshold` | positive | `[0, 1, 0]` |
| `r < -reward_threshold` | negative | `[0, 0, 1]` |
| `|r| <= reward_threshold` | zero | `[1, 0, 0]` |

Result is stored in `batch['rp_target']` with shape `[1, 3]`.

---

### Frame Extraction and Mutation

| Method | Description |
|---|---|
| `get_frame(idx)` | Returns a shallow copy of experience at position `idx` as a nested dict |
| `pop_frame(idx)` | Same as `get_frame` but removes the frame from each list in-place |
| `as_array(struct)` | Recursively converts lists to `np.ndarray` |

[btgym/algorithms/rollout.py:201-278]()

---

### make_data_getter

`make_data_getter(queue)` [btgym/algorithms/rollout.py:21-35]() returns a closure that calls `queue.get(timeout=600.0)`. This is used by `BaseAAC._make_runners()` to attach a consumer to each `RunnerThread`'s output queue:

[btgym/algorithms/aac.py:475-480]()

```python
self.data_getter = [make_data_getter(runner.queue) for runner in self.runners]
```

For synchronous runners, `runner.get_data` is used directly instead.

---

## Memory Class

**File:** `btgym/algorithms/memory.py`

`Memory` is a fixed-capacity circular buffer of experience frames, with two indexed pools to support rebalanced replay.

### Internal Structure

```mermaid
classDiagram
    class Memory {
        +deque _frames
        +deque _zero_reward_indices
        +deque _non_zero_reward_indices
        +int _top_frame_index
        +int _history_size
        +int max_sample_size
        +int priority_sample_size
        +float reward_threshold
        +bool use_priority_sampling
        +add(frame)
        +add_rollout(rollout)
        +is_full()
        +sample_uniform(sequence_size)
        +_sample_priority(size, exact_size, skewness, sample_attempts)
        +sample_priority(...)
    }
    class _DummyMemory {
        +add(frame)
        +sample_uniform()
        +sample_priority()
        +is_full()
    }
    class Rollout {
        +add(values)
        +add_memory_sample(sample)
        +process(gamma, gae_lambda)
        +process_rp(reward_threshold)
    }
    Memory --> Rollout : "sample_uniform/priority returns"
    Memory --> _DummyMemory : "placeholder when aux tasks off"
```

Sources: `btgym/algorithms/memory.py`, `btgym/algorithms/rollout.py`

---

### Constructor Parameters

[btgym/algorithms/memory.py:20-54]()

| Parameter | Default | Description |
|---|---|---|
| `history_size` | — | Total capacity of the circular buffer (`deque maxlen`) |
| `max_sample_size` | — | Maximum sequence length that can be sampled (= off-policy rollout length) |
| `priority_sample_size` | — | Fixed size used by `_sample_priority()` (= `rp_sequence_size`) |
| `reward_threshold` | `0.1` | Absolute reward value above which a frame is "non-zero" |
| `use_priority_sampling` | `False` | If `True`, `sample_priority` dispatches to `_sample_priority`; otherwise a no-op |
| `task` | `-1` | Parent worker id, used in log messages |

`BaseAAC._make_runners()` configures `Memory` as follows:

[btgym/algorithms/aac.py:751-763]()

```python
memory_config = dict(
    class_ref=Memory,
    kwargs=dict(
        history_size=self.replay_memory_size,       # default 2000
        max_sample_size=self.replay_rollout_length,
        priority_sample_size=self.rp_sequence_size,
        reward_threshold=self.rp_reward_threshold,
        use_priority_sampling=self.use_reward_prediction,
        ...
    )
)
```

---

### Adding Experiences

**`add(frame)`** [btgym/algorithms/memory.py:56-95]():

- Discards consecutive terminal frames (logs a warning).
- Appends `frame` to `_frames`.
- Classifies the frame's index into `_zero_reward_indices` or `_non_zero_reward_indices` based on `|reward| <= reward_threshold`, but only if the frame is at least `max_sample_size - 1` steps from the start (so that a full sequence ending at this frame can always be sampled).
- When the buffer is full, removes the oldest index from whichever index pool would go out of range.

**`add_rollout(rollout)`** [btgym/algorithms/memory.py:97-121]():

- Checks episode continuity with the last stored frame (same episode, successive step). If discontinuous, marks the last stored frame as terminal.
- Calls `add(frame)` for each step via `rollout.get_frame(i)`.

---

### Sampling

**Memory sampling flow**

```mermaid
flowchart TD
    UNIFORM["Memory.sample_uniform(sequence_size)"] --> RANDSTART["random start_pos in _frames"]
    RANDSTART --> SKIP["skip if _frames[start_pos].terminal"]
    SKIP --> ITER["iterate up to sequence_size\nstop at terminal"]
    ITER --> ROLL1["Rollout()"]

    PRIORITY["Memory._sample_priority(size, exact_size, skewness)"] --> COIN["skewed coin flip:\np_nonzero = 1/skewness"]
    COIN --> NONZERO["sample end_frame_index\nfrom _non_zero_reward_indices"]
    COIN --> ZERO["sample end_frame_index\nfrom _zero_reward_indices"]
    NONZERO --> WINDOW["frame window:\n[end - size + 1 .. end]"]
    ZERO --> WINDOW
    WINDOW --> CHECK["check no terminal inside\n(except last frame)"]
    CHECK --> RETRY["retry up to sample_attempts\ntimes if exact_size=True"]
    RETRY --> ROLL2["Rollout()"]
```

Sources: `btgym/algorithms/memory.py:144-246`

#### `sample_uniform(sequence_size)` [btgym/algorithms/memory.py:144-166]()

- Picks a random start position in `[0, history_size - sequence_size - 1]`.
- Shifts by 1 if the start frame is terminal (avoiding leading terminals).
- Collects up to `sequence_size` frames, stopping early at a terminal frame.
- Returns a `Rollout` instance.

#### `_sample_priority(size, exact_size, skewness, sample_attempts)` [btgym/algorithms/memory.py:168-246]()

Implements **rebalanced replay**: frames with non-zero reward are overrepresented relative to their frequency.

- With probability `1/skewness`, selects an end frame index from `_non_zero_reward_indices`.
- Otherwise selects from `_zero_reward_indices`.
- Falls back to the non-empty pool if the other is empty.
- Extracts `size` frames ending at the selected index.
- If `exact_size=True`: re-samples up to `sample_attempts` times to avoid terminal frames in the interior of the sequence (needed for reward prediction where the label comes from the last frame).
- Returns a `Rollout` instance.

**Skewness effect on sampling probabilities:**

| `skewness` | `p(non-zero end frame)` | `p(zero end frame)` |
|---|---|---|
| 1 | 1.0 | 0.0 |
| 2 | 0.5 | 0.5 |
| 3 | 0.33 | 0.67 |

#### `sample_priority` dispatch

[btgym/algorithms/memory.py:50-54]()

If `use_priority_sampling=True`, `self.sample_priority` points to `_sample_priority`; otherwise it points to `_sample_dummy` which always returns `None`. This avoids branching inside the training loop.

---

### _DummyMemory

[btgym/algorithms/memory.py:253-271]()

`_DummyMemory` provides the same interface as `Memory` but all methods are no-ops. `is_full()` always returns `True`. Used internally when auxiliary tasks are disabled (`use_memory=False` in `BaseAAC`).

---

## Integration with BaseAAC

**Data flow from environment step to training batch**

```mermaid
sequenceDiagram
    participant Runner as "RunnerThread\n(btgym/algorithms/runner/)"
    participant ENV as "BTgymEnv"
    participant ROLL as "Rollout"
    participant MEM as "Memory"
    participant QUEUE as "runner.queue"
    participant AAC as "BaseAAC.process()"

    Runner->>ENV: step(action)
    ENV-->>Runner: obs, reward, done, info
    Runner->>ROLL: add(frame)
    Runner->>MEM: add_rollout(rollout)
    Runner->>ROLL: process(gamma, gae_lambda)
    ROLL-->>QUEUE: processed batch dict
    AAC->>QUEUE: make_data_getter() pull
    QUEUE-->>AAC: on-policy batch
    AAC->>MEM: sample_uniform(replay_rollout_length)
    MEM-->>AAC: off-policy Rollout
    AAC->>MEM: sample_priority(rp_sequence_size)
    MEM-->>AAC: reward-prediction Rollout
```

Sources: `btgym/algorithms/aac.py:740-792`, `btgym/algorithms/rollout.py`, `btgym/algorithms/memory.py`

`BaseAAC` holds one `Memory` instance per runner (one per environment instance). Memory is not shared across workers; each worker process maintains its own independent buffer. As noted in `btgym/algorithms/worker.py`:

> If `memory_size=2000`, `num_workers=4`, `num_envs=4` → total replay capacity = 32,000 frames.

[btgym/algorithms/worker.py:95-103]()

---

## Key Parameters Summary

| `BaseAAC` Parameter | Maps to | Effect |
|---|---|---|
| `replay_memory_size` (default 2000) | `Memory.history_size` | Buffer capacity |
| `replay_rollout_length` | `Memory.max_sample_size` | Max off-policy rollout length |
| `rp_sequence_size` (default 3) | `Memory.priority_sample_size` | Reward prediction sample length |
| `rp_reward_threshold` (default 0.1) | `Memory.reward_threshold` | Boundary between zero/non-zero reward buckets |
| `use_reward_prediction` | `Memory.use_priority_sampling` | Enables `_sample_priority`; otherwise `sample_priority` is a no-op |
| `rollout_length` (default 20) | `Rollout.size` limit | On-policy rollout length passed to runner |
| `model_gamma` (default 0.99) | `Rollout.process(gamma=...)` | Discount factor for return computation |
| `model_gae_lambda` (default 1.0) | `Rollout.process(gae_lambda=...)` | GAE smoothing parameter |

[btgym/algorithms/aac.py:55-111](), [btgym/algorithms/aac.py:316-326]()

---

# Page: Distributed Training: Launcher and Worker

# Distributed Training: Launcher and Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/__init__.py](btgym/algorithms/__init__.py)
- [btgym/algorithms/aac.py](btgym/algorithms/aac.py)
- [btgym/algorithms/launcher/base.py](btgym/algorithms/launcher/base.py)
- [btgym/algorithms/memory.py](btgym/algorithms/memory.py)
- [btgym/algorithms/policy/base.py](btgym/algorithms/policy/base.py)
- [btgym/algorithms/runner/base.py](btgym/algorithms/runner/base.py)
- [btgym/algorithms/runner/synchro.py](btgym/algorithms/runner/synchro.py)
- [btgym/algorithms/runner/threadrunner.py](btgym/algorithms/runner/threadrunner.py)
- [btgym/algorithms/worker.py](btgym/algorithms/worker.py)
- [btgym/research/mldg/aac.py](btgym/research/mldg/aac.py)
- [docs/.doctrees/btgym.envs.doctree](docs/.doctrees/btgym.envs.doctree)
- [docs/.doctrees/btgym.strategy.doctree](docs/.doctrees/btgym.strategy.doctree)
- [docs/_modules/btgym/algorithms/launcher.html](docs/_modules/btgym/algorithms/launcher.html)
- [docs/_modules/btgym/envs/backtrader.html](docs/_modules/btgym/envs/backtrader.html)
- [docs/_modules/btgym/strategy/base.html](docs/_modules/btgym/strategy/base.html)
- [docs/_modules/btgym/strategy/observers.html](docs/_modules/btgym/strategy/observers.html)
- [docs/btgym.envs.html](docs/btgym.envs.html)
- [docs/btgym.strategy.html](docs/btgym.strategy.html)

</details>



## Purpose and Scope

This page documents the distributed training infrastructure in `btgym.algorithms`: the `Launcher` class that configures and launches training clusters, and the `Worker` class that runs in each process. It covers cluster specification composition, per-process environment and trainer setup, parameter server coordination, session management, and checkpoint saving via `FastSaver`.

For the training algorithm that runs inside a worker, see [BaseAAC Framework](#5.1). For the runners that collect experience inside each worker, see [Runners and Experience Collection](#5.3).

---

## Architectural Overview

BTgym uses distributed TensorFlow (parameter server architecture) to run multiple workers in parallel. Each worker holds a local policy and pushes gradients to a shared parameter server. A single `Launcher` instance coordinates all of this from one Python process.

**Distributed Training Architecture**

```mermaid
graph TD
    L["Launcher\n(launcher/base.py)"]
    L -->|"spawns"| PS["Worker (ps, task=0)\nblocks on server.join()"]
    L -->|"spawns"| W0["Worker (worker, task=0)\nchief, data_master, saves ckpt"]
    L -->|"spawns"| W1["Worker (worker, task=1)"]
    L -->|"spawns"| Wn["Worker (worker, task=N)"]

    W0 -->|"gradient push"| TFCluster["tf.train.ClusterSpec\nps: host:port\nworker: host:port, ..."]
    W1 -->|"gradient push"| TFCluster
    Wn -->|"gradient push"| TFCluster
    PS -->|"serves params"| TFCluster

    W0 -->|"data_master=True"| DS["BTgymDataFeedServer\n(ZMQ)"]
    W1 -->|"data_master=False"| DS
    Wn -->|"data_master=False"| DS
```

Sources: [btgym/algorithms/launcher/base.py:43-400](), [btgym/algorithms/worker.py:48-403]()

---

## The `Launcher` Class

**File:** [btgym/algorithms/launcher/base.py:43-400]()

`Launcher` is the entry point for starting a distributed training run. It is constructed with four configuration dictionaries, performs log directory housekeeping, builds the TF cluster spec, and calls `run()` to spawn all subprocesses.

### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env_config` | dict | see below | Environment class and kwargs |
| `cluster_config` | dict | see below | TF cluster topology |
| `policy_config` | dict | `BaseAacPolicy` + `lstm_layers=(256,)` | Policy class and kwargs |
| `trainer_config` | dict | `A3C` + `{}` | Trainer class and kwargs |
| `max_env_steps` | int | `100 * 10**6` | Total env steps before exit |
| `save_secs` | int | `600` | Checkpoint interval in seconds |
| `root_random_seed` | int/None | `None` | Seeds numpy and per-worker RNG |
| `purge_previous` | int | `1` | `0`=keep, `1`=ask, `2`=remove prior logs |
| `render_last_env` | bool | `True` | Render only last env per worker |
| `verbose` | int | `0` | `0`=WARNING, `1`=INFO, `2`=DEBUG |
| `log_level` | int/None | `None` | Overrides `verbose` if set |

### `cluster_config` Keys

| Key | Default | Description |
|---|---|---|
| `host` | `'127.0.0.1'` | Address for all TF servers |
| `port` | `12222` | Starting port for ps/worker servers |
| `num_workers` | `1` | Number of worker processes |
| `num_ps` | `1` | Number of parameter server processes |
| `num_envs` | `1` | Parallel environments per worker |
| `log_dir` | `'./tmp/btgym_aac_log'` | TensorBoard summaries and checkpoints |
| `log_ckpt_subdir` | `'/current_train_checkpoint'` | Subdir under `log_dir` for current ckpts |
| `initial_ckpt_dir` | `None` | Pre-trained model to load at start |

### `env_config` Structure

`env_config` is a `class_config_dict` with two required keys:

```
{
    'class_ref': <BTgymEnv subclass>,
    'kwargs': {
        'port': 5000,       # starting BTgym communication port
        'data_port': 4999,  # BTgymDataFeedServer port
        ...
    }
}
```

The `dataset` instance is extracted from `env_config['kwargs']` and assigned only to the chief worker's environment [btgym/algorithms/launcher/base.py:223-225]().

### Cluster Spec Construction

`_make_cluster_spec()` builds a dict of server addresses consumed by `tf.train.ClusterSpec`. Starting from `cluster_config['port']`, it sequentially allocates one port per PS, then one per worker, and clears any existing processes on those ports via `clear_port()`.

**Cluster Spec Composition**

```mermaid
flowchart LR
    CC["cluster_config\nhost, port, num_ps, num_workers"]
    CC --> PS_addr["ps: [host:port, ...]"]
    CC --> W_addr["worker: [host:port+N, ...]"]
    PS_addr --> CS["cluster_spec dict\npassed to every Worker"]
    W_addr --> CS
```

Sources: [btgym/algorithms/launcher/base.py:271-293]()

### Worker Configuration

`_make_workers_spec()` iterates the cluster spec and produces one config dict per entry. Key assignments per worker:

- **task=0 worker**: `data_master=True`, `render_enabled=True`, `dataset=dataset_instance`
- **task>0 workers**: `data_master=False`, `render_enabled=False`
- Each worker gets a list of `num_envs` consecutive ports starting after the previous worker's allocation
- Each worker gets a unique random seed derived from `root_random_seed`

[btgym/algorithms/launcher/base.py:208-268]()

### `run()` Method

Spawns all `Worker` processes. Handles `SIGINT` by terminating all workers and parameter servers cleanly. The chief worker (`task=0`) is started last to give PS processes time to initialize.

[btgym/algorithms/launcher/base.py:334-400]()

---

## The `Worker` Class

**File:** [btgym/algorithms/worker.py:48-403]()

`Worker` is a `multiprocessing.Process` subclass. All training logic runs in `run()`, which is called automatically when the process starts. Constructed by `Launcher._make_workers_spec()`.

### Constructor Parameters

| Parameter | Description |
|---|---|
| `env_config` | Environment class and kwargs (includes port lists) |
| `policy_config` | Policy class and kwargs |
| `trainer_config` | Trainer class and kwargs |
| `cluster_spec` | Full cluster spec dict from `Launcher` |
| `job_name` | `'ps'` or `'worker'` |
| `task` | Integer task index; `0` = chief worker |
| `log_dir` | Base log directory |
| `log_ckpt_subdir` | Subdir for current checkpoints |
| `initial_ckpt_dir` | Pre-trained checkpoint to load |
| `save_secs` | Checkpoint save interval (chief only) |
| `log_level` | Logbook level |
| `max_env_steps` | Training step limit |
| `random_seed` | Per-worker numpy/TF seed |
| `render_last_env` | If True, only last env renders |
| `test_mode` | If True, use Atari gym instead of BTgym |

### `run()` Execution Flow

**Worker.run() Sequence**

```mermaid
sequenceDiagram
    participant W as "Worker.run()"
    participant TF as "tf.train.Server"
    participant Env as "BTgymEnv instances"
    participant Trainer as "BaseAAC (trainer)"
    participant SM as "tf.train.SessionManager"
    participant Ckpt as "FastSaver"

    W->>TF: "create ClusterSpec + Server"
    alt "job_name == ps"
        W->>TF: "server.join() [blocks forever]"
    else "job_name == worker"
        W->>Env: "instantiate env_list from port_list"
        W->>Trainer: "trainer_class(env=env_list, task=task, ...)"
        W->>W: "partition global vs local variables"
        W->>Ckpt: "FastSaver(var_list=variables_to_save)"
        W->>SM: "SessionManager.prepare_session()"
        SM->>Ckpt: "_restore_model_params(initial_ckpt_dir)"
        SM->>Ckpt: "_restore_model_params(current_ckpt_dir)"
        W->>Trainer: "trainer.start(sess, summary_writer)"
        loop "global_step < max_env_steps"
            W->>Trainer: "trainer.process(sess)"
            W->>Ckpt: "_save_model_params() [chief only, every save_secs]"
        end
        W->>Env: "env.close() for each env"
    end
```

Sources: [btgym/algorithms/worker.py:184-403]()

### Environment Instantiation

The `run()` method unpacks the port lists from `env_kwargs` and creates one `BTgymEnv` instance per port:

```
port_list       = env_kwargs.pop('port')         # list of ints
data_port_list  = env_kwargs.pop('data_port')    # list of ints
data_master     = env_kwargs.pop('data_master')  # bool
render_enabled  = env_kwargs.pop('render_enabled')
```

Only the first environment in the list (`index=0`) gets `data_master=True`. The `render_last_env` flag controls which environment has rendering enabled.

[btgym/algorithms/worker.py:226-293]()

### Variable Partitioning

Variables are split into two groups before session setup:

```
variables_to_save = [v for v in tf.global_variables() if not 'local' in v.name]
local_variables   = [v for v in tf.global_variables() if 'local' in v.name]
                  + tf.local_variables()
```

Only `variables_to_save` (global/shared, i.e. PS-hosted variables) are given to `FastSaver`. Local worker network variables are initialized separately and never checkpointed.

[btgym/algorithms/worker.py:311-315]()

### Device Placement

`BaseAAC.__init__()` sets up device placement before graph construction:

- **Parameter server (global) network**: `tf.train.replica_device_setter(1, worker_device="/job:worker/task:N/cpu:0")`
- **Local worker network**: `tf.device("/job:worker/task:N/cpu:0")`

[btgym/algorithms/aac.py:372-421]()

### Session Management

A `tf.train.SessionManager` is used instead of `tf.train.Supervisor` (the older approach). It coordinates distributed initialization:

```
sess_manager = tf.train.SessionManager(
    local_init_op=local_init_op,
    ready_for_local_init_op=tf.report_uninitialized_variables(variables_to_save),
    recovery_wait_secs=90,
)
```

The `recovery_wait_secs=90` parameter makes non-chief workers wait up to 90 seconds for the chief to initialize global variables.

[btgym/algorithms/worker.py:337-349]()

### Checkpoint Restoration Priority

The worker applies checkpoints in this order of precedence:

1. **`initial_ckpt_dir`** — pre-trained model; if restored, global step is reset to 0
2. **`current_ckpt_dir`** — current run's latest checkpoint, tried only if (1) was not available
3. **Fresh start** — if neither checkpoint is found, parameters are initialized from scratch

[btgym/algorithms/worker.py:351-363]()

---

## The `FastSaver` Class

**File:** [btgym/algorithms/worker.py:22-45]()

`FastSaver` is a minimal subclass of `tf.train.Saver` that forces `write_meta_graph=False` on every call to `save()`. Writing the meta-graph can freeze the process for several seconds and is only useful when the graph definition changes, which does not happen during normal training.

```
class FastSaver(tf.train.Saver):
    def save(self, sess, save_path, global_step=None, ...):
        super().save(..., write_meta_graph=False)
```

The saver is configured with `max_to_keep=1`, keeping only the most recent checkpoint.

[btgym/algorithms/worker.py:333]()

Checkpoints are saved to:
```
{log_dir}{log_ckpt_subdir}/model_parameters-{global_step}
```

---

## Summary Statistics and Logging

Each worker writes TensorBoard summaries to a per-worker subdirectory:

```
{log_dir}/worker_{task}/
```

The chief worker (`task=0`) additionally prints a training speed estimate (environment steps/second) each time it saves a checkpoint.

[btgym/algorithms/worker.py:126-127](), [btgym/algorithms/worker.py:382-393]()

---

## Key Relationships at a Glance

**Component Relationships**

```mermaid
graph TD
    Launcher["Launcher\nlauncher/base.py"]
    Launcher -->|"_make_cluster_spec()"| ClusterSpec["cluster_spec dict\n{ps: [...], worker: [...]}"]
    Launcher -->|"_make_workers_spec()"| WorkerCfg["workers_config_list\nlist of dicts"]
    Launcher -->|"run() spawns"| WorkerProc["Worker\nworker.py\nmultiprocessing.Process"]
    WorkerProc -->|"job_name==ps"| PSServer["tf.train.Server\n[blocks]"]
    WorkerProc -->|"job_name==worker"| EnvList["env_list\n[BTgymEnv, ...]"]
    WorkerProc -->|"instantiates"| TrainerInst["BaseAAC / A3C / PPO\naac.py"]
    WorkerProc -->|"uses"| FastSaverInst["FastSaver\nworker.py"]
    WorkerProc -->|"uses"| SessManager["tf.train.SessionManager"]
    TrainerInst -->|"graph ops on"| GlobalNet["global policy\n/job:ps/..."]
    TrainerInst -->|"graph ops on"| LocalNet["local policy\n/job:worker/task:N/..."]
    GlobalNet -.->|"sync op"| LocalNet
```

Sources: [btgym/algorithms/launcher/base.py:43-400](), [btgym/algorithms/worker.py:48-403](), [btgym/algorithms/aac.py:372-421]()

---

## Typical Usage

A minimal distributed training launch looks like:

```
from btgym.algorithms import Launcher, A3C, BaseAacPolicy
from btgym.envs import BTgymEnv

launcher = Launcher(
    env_config=dict(
        class_ref=BTgymEnv,
        kwargs=dict(
            port=5000,
            data_port=4999,
            dataset=my_dataset,
        )
    ),
    cluster_config=dict(
        num_workers=4,
        num_envs=2,
        log_dir='./logs/run_01',
    ),
    policy_config=dict(class_ref=BaseAacPolicy, kwargs=dict(lstm_layers=(256,))),
    trainer_config=dict(class_ref=A3C, kwargs=dict()),
    max_env_steps=10**7,
    save_secs=300,
    purge_previous=2,
)
launcher.run()
```

This spawns 1 PS process, 4 worker processes, and 8 BTgymEnv instances total (2 per worker). The chief worker (task=0) controls the data server and saves checkpoints every 5 minutes.

---

# Page: Neural Network Building Blocks

# Neural Network Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/math_utils.py](btgym/algorithms/math_utils.py)
- [btgym/algorithms/nn/ae.py](btgym/algorithms/nn/ae.py)
- [btgym/algorithms/nn/layers.py](btgym/algorithms/nn/layers.py)
- [btgym/algorithms/nn/losses.py](btgym/algorithms/nn/losses.py)
- [btgym/research/gps/policy.py](btgym/research/gps/policy.py)

</details>



This page documents the reusable neural network primitives and loss function definitions in `btgym/algorithms/nn/`. These components are the lowest-level building blocks consumed by the policy network implementations (see [Policy Networks](#5.2)) and the BaseAAC training framework (see [BaseAAC Framework](#5.1)).

The scope here is limited to individual layer functions, encoder/decoder architectures, autoencoder variants, filter visualization utilities, and all named loss functions. For how these components are assembled into full policies, see [Policy Networks](#5.2).

---

## Module Layout

```
btgym/algorithms/nn/
├── layers.py      # Primitive layer functions and initializers
├── ae.py          # Convolutional encoder, decoder, autoencoder, KernelMonitor
└── losses.py      # All loss function definitions
```

`btgym/algorithms/math_utils.py` holds entropy and divergence utilities consumed by the loss functions.

---

## Primitive Layers (`layers.py`)

[btgym/algorithms/nn/layers.py:1-178]()

All layer functions operate as plain TensorFlow graph builders. They accept an input tensor and return an output tensor. Variable scoping is handled internally with `tf.variable_scope`.

### Initializer

| Function | Description |
|---|---|
| `normalized_columns_initializer(std)` | Returns an initializer that produces weight matrices with columns normalized to a given standard deviation. Used widely in linear layers. |

### Linear Layers

| Function | Signature | Notes |
|---|---|---|
| `linear` | `(x, size, name, initializer, bias_init, reuse)` | Standard dense layer. No activation applied. |
| `noisy_linear` | `(x, size, name, bias, activation_fn, reuse)` | NoisyNet layer using factorised Gaussian noise. Implements learnable `w_mu`, `w_sigma`, `b_mu`, `b_sigma` parameters. |

`noisy_linear` implements the factorised noise variant from the NoisyNets paper (arxiv 1706.10295). The noise `w_epsilon` is constructed as the outer product of two independent noise samples `f_p` and `f_q` where `f(x) = sign(x) * |x|^0.5`. This allows exploration to be driven by the network's own parameters rather than an external epsilon schedule. It is used as a drop-in replacement for `linear` in policy heads via the `linear_layer_ref` parameter in policy constructors.

### Convolutional Layers

| Function | Signature | Notes |
|---|---|---|
| `conv2d` | `(x, num_filters, name, filter_size, stride, pad, dtype, collections, reuse)` | Standard 2D conv with Xavier weight init and bias. |
| `deconv2d` | `(x, output_channels, name, filter_size, stride, dtype, collections, reuse)` | Transposed 2D convolution (`conv2d_transpose`) for upsampling. Output shape computed from input dims and stride. |
| `conv1d` | `(x, num_filters, name, filter_size, stride, pad, dtype, collections, reuse)` | 1D convolution using `tf.nn.conv1d`. |
| `conv2d_dw` | `(x, num_filters, name, filter_size, stride, pad, dtype, collections, reuse)` | Depthwise separable 2D conv. Marked slow in source, not recommended for production use. |

### Sampling Utility

`categorical_sample(logits, depth)` converts policy logits to a one-hot encoded sample by calling `tf.multinomial` and then `tf.one_hot`. Returns shape `[batch_dim, depth]`.

**Diagram: Primitive Layer Functions**

```mermaid
graph TD
    A["layers.py"]
    A --> B["linear\n(dense layer)"]
    A --> C["noisy_linear\n(NoisyNet, factorised Gaussian)"]
    A --> D["conv2d\n(2D convolution)"]
    A --> E["deconv2d\n(transposed conv / upsample)"]
    A --> F["conv1d\n(1D convolution)"]
    A --> G["conv2d_dw\n(depthwise conv, deprecated)"]
    A --> H["normalized_columns_initializer"]
    A --> I["categorical_sample"]
    C --> J["w_mu, w_sigma\nb_mu, b_sigma\n(learnable noise params)"]
```

Sources: [btgym/algorithms/nn/layers.py:1-178]()

---

## Autoencoders (`ae.py`)

[btgym/algorithms/nn/ae.py:1-458]()

This module builds convolutional autoencoders from the primitives in `layers.py`. The shared pattern is a `layer_config` tuple that specifies the encoder stack; the decoder is always constructed symmetrically.

### `layer_config` Format

Each entry is a 3-tuple: `(num_filters, filter_size, stride)`.

Example:
```
layer_config = (
    (32, (3, 1), (2, 1)),
    (32, (3, 1), (2, 1)),
    (32, (3, 1), (2, 1)),
)
```

### Encoder: `conv2d_encoder`

[btgym/algorithms/nn/ae.py:9-55]()

Applies a sequence of `conv2d` + `layer_norm` + `elu` blocks. Returns:
- A list of activation tensors, one per layer (outer to inner).
- A list of shape tuples, starting with the input shape (used to guide the decoder).

### Decoder: `conv2d_decoder`

[btgym/algorithms/nn/ae.py:58-122]()

Reconstructs the signal by reversing the layer config. For each layer, it first upsamples using `tf.image.resize_images` (default: `BILINEAR`) to match the corresponding encoder shape, then applies a `conv2d` + `elu`. A final `conv2d` without activation produces the output `y_hat` with channel count matching the original input.

### `conv2d_autoencoder`

[btgym/algorithms/nn/ae.py:125-188]()

Combines encoder and decoder with a fully-connected bottleneck:

1. `conv2d_encoder` produces the spatial feature map.
2. The feature map is flattened (`batch_flatten`) and passed through a `linear` (or `noisy_linear`, configurable via `linear_layer_ref`) dense layer of the same size.
3. The dense output is reshaped back to the spatial dims and fed to `conv2d_decoder`.

Returns `(encoder_layers, z, decoder_layers, y_hat, None)`. The last element is `None` (no KL term).

### `beta_var_conv2d_autoencoder`

[btgym/algorithms/nn/ae.py:276-392]()

Variational autoencoder (VAE) variant. Implements the β-VAE formulation (arxiv 1312.6114, 1606.05908, matthey 2017).

Key differences from `conv2d_autoencoder`:
- Two dense layers map the flattened encoding to `2 * size_z` values, then split into `mu` and `log_sigma`.
- Reparameterization: `z_sampled = mu + exp(log_sigma / 2) * eps` where `eps ~ N(0, I)`.
- KL divergence is estimated elementwise: `d_kl = 0.5 * (exp(log_sigma) + mu² - 1 - log_sigma)`.
- A separate dense layer maps `z_sampled` back to spatial dims before the decoder.
- Returns `(encoder_layers, z_sampled, decoder_layers, y_hat, d_kl)`.

The `max_batch_size` parameter pre-allocates the noise tensor `eps` to avoid dynamic shape issues in the TF graph.

### `cw_conv2d_autoencoder`

[btgym/algorithms/nn/ae.py:191-273]()

Channel-wise variant: applies a separate `conv2d_autoencoder` to each input channel independently, then concatenates the hidden states. Documented as painfully slow; not intended for production use.

**Diagram: Autoencoder Data Flow**

```mermaid
flowchart LR
    inputs["inputs\n[batch, H, W, C]"]
    enc["conv2d_encoder\n(conv2d + layer_norm + elu)"]
    flat["batch_flatten"]
    dense["linear / noisy_linear\n(bottleneck)"]
    reshape["reshape\n[-1, h, w, c]"]
    dec["conv2d_decoder\n(resize + conv2d + elu)"]
    yhat["y_hat\n[batch, H, W, C]"]

    inputs --> enc
    enc --> flat
    flat --> dense
    dense --> reshape
    reshape --> dec
    dec --> yhat

    subgraph VAEonly["beta_var only"]
        mu["mu"]
        logsig["log_sigma"]
        eps["eps ~ N(0,I)"]
        zs["z_sampled"]
        dkl["d_kl"]
        mu --> zs
        logsig --> zs
        eps --> zs
        logsig --> dkl
        mu --> dkl
    end

    dense -.->|"VAE: split"| mu
    dense -.->|"VAE: split"| logsig
    zs -.->|"VAE path"| reshape
```

Sources: [btgym/algorithms/nn/ae.py:125-392]()

### `KernelMonitor`

[btgym/algorithms/nn/ae.py:395-457]()

A diagnostic class for visualizing what input pattern maximally activates a given convolution filter.

| Method | Description |
|---|---|
| `__init__(conv_input, layer_output)` | Stores input/output tensors. Builds `vis_loss` (mean activation of filter `idx`) and `vis_grads` (normalized gradient of loss w.r.t. input). |
| `_iterate(sess, signal, kernel_index)` | Single gradient evaluation step. |
| `fit(sess, kernel_index, step, num_steps)` | Gradient ascent loop: starts from random noise, runs `num_steps` ascent steps with step size `step`. Returns the learnt input signal as a `np.array`. |

The gradient normalization in `__init__` is: `vis_grads /= (sqrt(mean(vis_grads²)) + 1e-5)`.

---

## Loss Functions (`losses.py`)

[btgym/algorithms/nn/losses.py:1-292]()

All loss functions follow the same calling convention: they accept TensorFlow tensors as arguments, build the loss subgraph inside a named scope, and return `(loss_tensor, summaries_list)`. The `verbose` flag controls whether extended TensorBoard summaries are included.

Math primitives `cat_entropy` and `kl_divergence` are defined in `btgym/algorithms/math_utils.py` and imported by `losses.py`.

### Loss Function Reference

| Function | Paper / Method | Primary Inputs | Returns |
|---|---|---|---|
| `aac_loss_def` | A3C (arxiv 1602.01783) | `pi_logits`, `pi_vf`, `adv_target`, `r_target`, `act_target` | Policy loss + value loss − entropy regularization |
| `ppo_loss_def` | PPO L^CLIP (arxiv 1707.06347) | `pi_logits`, `pi_prime_logits`, `pi_vf`, `adv_target`, `r_target`, `epsilon` | Clipped surrogate loss + value loss − entropy |
| `value_fn_loss_def` | Value replay (MSE) | `r_target`, `pi_vf` | MSE between target return and value output |
| `pc_loss_def` | Pixel control (arxiv 1611.05397) | `actions`, `targets`, `pi_pc_q` | Sum of squared Q-value errors |
| `rp_loss_def` | Reward prediction (arxiv 1611.05397) | `rp_targets`, `pi_rp_logits` | Softmax cross-entropy over {negative, zero, positive} reward classes |
| `ae_loss_def` | Reconstruction (MSE) | `targets`, `logits`, `alpha` | `alpha * MSE(targets, logits)` |
| `beta_vae_loss_def` | β-VAE | `targets`, `logits`, `d_kl`, `alpha`, `beta` | `alpha * MSE + beta * mean(d_kl)` |

### `aac_loss_def` Detail

[btgym/algorithms/nn/losses.py:6-55]()

```
pi_loss  = mean(cross_entropy(pi_logits, act_target) * adv_target)
vf_loss  = 0.5 * MSE(r_target, pi_vf)
entropy  = mean(cat_entropy(pi_logits))
loss     = pi_loss + vf_loss - entropy_beta * entropy
```

### `ppo_loss_def` Detail

[btgym/algorithms/nn/losses.py:58-121]()

Implements the pessimistic clipped surrogate:
```
pi_ratio  = exp(log_prob(new) - stop_gradient(log_prob(old)))
surr1     = pi_ratio * adv_target
surr2     = clip(pi_ratio, 1-epsilon, 1+epsilon) * adv_target
pi_loss   = -mean(min(surr1, surr2))
loss      = pi_loss + MSE(r_target, pi_vf) - entropy_beta * entropy
```

`pi_prime_logits` (old policy logits) are used only to compute `pi_old_log_prob` and are wrapped in `tf.stop_gradient`.

### `pc_loss_def` Detail

[btgym/algorithms/nn/losses.py:150-189]()

Pixel control uses a Q-value feature map `pi_pc_q` of shape `[batch, h, w, num_actions]`. The loss selects the slice corresponding to the action taken and computes a spatial squared error against the pseudo-reward target map.

```
pc_q_action = sum(pi_pc_q * action_broadcast, axis=-1)   # [batch, h, w]
loss = sum((targets - pc_q_action)²) / batch_size
```

### Math Utilities

[btgym/algorithms/math_utils.py:38-54]()

| Function | Definition |
|---|---|
| `cat_entropy(logits)` | Categorical entropy computed in a numerically stable way: `sum(p * (log(Z) - a))` where `a = logits - max(logits)`. |
| `kl_divergence(logits_1, logits_2)` | KL(p1 ∥ p2) between two categorical distributions given their logits. |

**Diagram: Loss Function Inputs and Outputs**

```mermaid
graph LR
    subgraph OnPolicy["On-Policy Losses"]
        AAC["aac_loss_def\n(A3C)"]
        PPO["ppo_loss_def\n(PPO L^CLIP)"]
    end
    subgraph Auxiliary["Auxiliary Task Losses"]
        VR["value_fn_loss_def\n(value replay)"]
        PC["pc_loss_def\n(pixel control)"]
        RP["rp_loss_def\n(reward prediction)"]
    end
    subgraph Reconstruction["Reconstruction Losses"]
        AE["ae_loss_def\n(MSE autoencoder)"]
        BVAE["beta_vae_loss_def\n(beta-VAE)"]
    end

    pi_logits["pi_logits"] --> AAC
    pi_logits --> PPO
    pi_prime_logits["pi_prime_logits\n(old policy)"] --> PPO
    adv_target["adv_target"] --> AAC
    adv_target --> PPO
    r_target["r_target"] --> AAC
    r_target --> PPO
    r_target --> VR
    act_target["act_target"] --> AAC
    act_target --> PPO
    pi_vf["pi_vf"] --> AAC
    pi_vf --> PPO
    pi_vf --> VR
    epsilon["epsilon"] --> PPO

    pc_actions["actions"] --> PC
    pc_targets["pc_targets"] --> PC
    pi_pc_q["pi_pc_q"] --> PC

    rp_targets["rp_targets"] --> RP
    pi_rp_logits["pi_rp_logits"] --> RP

    ae_targets["targets"] --> AE
    ae_logits["logits\n(y_hat)"] --> AE

    bvae_targets["targets"] --> BVAE
    bvae_logits["logits\n(y_hat)"] --> BVAE
    d_kl["d_kl"] --> BVAE
```

Sources: [btgym/algorithms/nn/losses.py:1-292](), [btgym/algorithms/math_utils.py:38-54]()

---

## How These Components Are Used

The `linear_layer_ref` pattern allows the policy constructor to swap `linear` for `noisy_linear` at the call site without changing the architecture code. For example, `GuidedPolicy_0_0` in [btgym/research/gps/policy.py:1-35]() passes `linear_layer_ref=noisy_linear` to enable NoisyNet exploration in its heads.

Autoencoders are used as auxiliary reconstruction tasks in the training loop. The `ae_loss_def` and `beta_vae_loss_def` functions take `y_hat` (returned by `conv2d_autoencoder` or `beta_var_conv2d_autoencoder`) as their `logits` argument and the original observation tensor as `targets`.

The on-policy loss (`aac_loss_def` or `ppo_loss_def`), auxiliary losses (`pc_loss_def`, `rp_loss_def`, `value_fn_loss_def`), and reconstruction losses are all composed into a single gradient update by `BaseAAC`. The specific weights and which losses are active are configured at the framework level — see [BaseAAC Framework](#5.1) for details.

**Diagram: Component Assembly into Policy Training**

```mermaid
flowchart TD
    subgraph layers_py["layers.py"]
        conv2d_fn["conv2d"]
        linear_fn["linear"]
        noisy_linear_fn["noisy_linear"]
        deconv2d_fn["deconv2d"]
    end

    subgraph ae_py["ae.py"]
        enc["conv2d_encoder"]
        dec["conv2d_decoder"]
        base_ae["conv2d_autoencoder"]
        vae["beta_var_conv2d_autoencoder"]
        km["KernelMonitor"]
    end

    subgraph losses_py["losses.py"]
        aac["aac_loss_def"]
        ppo["ppo_loss_def"]
        pc["pc_loss_def"]
        rp["rp_loss_def"]
        ae_l["ae_loss_def"]
        bvae_l["beta_vae_loss_def"]
        vr["value_fn_loss_def"]
    end

    subgraph math_utils["math_utils.py"]
        cat_ent["cat_entropy"]
        kl_div["kl_divergence"]
    end

    conv2d_fn --> enc
    conv2d_fn --> dec
    linear_fn --> base_ae
    noisy_linear_fn --> base_ae
    enc --> base_ae
    dec --> base_ae
    enc --> vae
    dec --> vae

    cat_ent --> aac
    cat_ent --> ppo
    kl_div --> ppo

    base_ae -->|"y_hat"| ae_l
    vae -->|"y_hat, d_kl"| bvae_l

    aac --> BaseAAC["BaseAAC\ntotal_loss"]
    ppo --> BaseAAC
    pc --> BaseAAC
    rp --> BaseAAC
    vr --> BaseAAC
    ae_l --> BaseAAC
    bvae_l --> BaseAAC
```

Sources: [btgym/algorithms/nn/layers.py:1-178](), [btgym/algorithms/nn/ae.py:1-458](), [btgym/algorithms/nn/losses.py:1-292](), [btgym/algorithms/math_utils.py:1-103]()

---

# Page: Rendering and Monitoring

# Rendering and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/monitor/tensorboard.py](btgym/monitor/tensorboard.py)
- [btgym/rendering/__init__.py](btgym/rendering/__init__.py)
- [btgym/rendering/plotter.py](btgym/rendering/plotter.py)
- [btgym/rendering/renderer.py](btgym/rendering/renderer.py)
- [examples/rendering_howto.ipynb](examples/rendering_howto.ipynb)
- [examples/setting_up_environment_basic.ipynb](examples/setting_up_environment_basic.ipynb)
- [examples/setting_up_environment_full.ipynb](examples/setting_up_environment_full.ipynb)

</details>



This page describes the two observability subsystems in BTgym: the **environment rendering** subsystem (visualizing observations and episode results as RGB images) and the **TensorBoard monitoring** subsystem (logging scalars, images, histograms, and text during training).

For the environment that calls rendering, see [BTgymEnv: Gym Interface](#2.1). For the strategy observers (Reward, Position, NormPnL) whose data appears in episode plots, see [Strategy Observers](#4.2). For how distributed training integrates monitoring, see [Distributed Training: Launcher and Worker](#5.5).

---

## Rendering Subsystem

The rendering subsystem converts environment state observations and Backtrader episode results into RGB numpy arrays. All rendering is driven by either `BTgymRendering` or the drop-in no-op replacement `BTgymNullRendering`, both defined in [btgym/rendering/renderer.py]().

### Render Modes

BTgym supports three categories of render mode:

| Mode name | What it renders | How triggered |
|---|---|---|
| `human` | Raw OHLC price lines for the current step | Via `step_to_render` arg in `render()` |
| Custom (e.g. `agent`, `price_gradients`) | Featurized agent observation state, either as a line plot or image | Via `step_to_render` arg in `render()` |
| `episode` | Full episode Backtrader chart (via `cerebro.plot()`) | Via `cerebro` arg in `render()` |

The available modes are determined at construction time and stored in `BTgymRendering.render_modes`. Each mode has a corresponding slot in `BTgymRendering.rgb_dict`, initialized to a random noise "plug" image via `rgb_empty()`.

### BTgymRendering

**File:** [btgym/rendering/renderer.py:26-463]()

The main renderer class. Constructed with a list of render mode names and optional keyword arguments for plot styling.

**Key class-level defaults:**

```
render_state_as_image = True      # image heatmap vs. line plot for agent state
render_state_channel = 0          # which channel to display for 2D state inputs
render_size_human = (6, 3.5)
render_size_state = (7, 3.5)
render_size_episode = (12, 8)
render_dpi = 75
render_plotstyle = 'seaborn'
render_cmap = 'PRGn'
```

All of these can be overridden at construction via `kwargs`.

**Important requirement:** `initialize_pyplot()` must be called before the first `render()` call. This is expected to happen inside the already-running server process. It sets up the matplotlib backend and creates a `multiprocessing.Pipe` used for episode rendering.

**Diagram: BTgymRendering internal structure**

```mermaid
classDiagram
    class BTgymRendering {
        +rgb_dict: dict
        +render_modes: list
        +params: dict
        +enabled: bool
        +ready: bool
        +plt: module
        +out_pipe, in_pipe: Pipe
        +initialize_pyplot()
        +render(mode_list, cerebro, step_to_render, send_img)
        +parse_response(state, mode, reward, info, done)
        +draw_plot(data, ...)
        +draw_image(data, ...)
        +draw_episode(cerebro)
        +rgb_empty()
        +to_string(dictionary, excluded)
    }
    class BTgymNullRendering {
        +enabled: bool
        +params: dict
        +render_modes: list
        +initialize_pyplot()
        +render(mode_list)
        +draw_plot()
        +draw_image()
        +draw_episode()
    }
    class DrawCerebro {
        +cerebro
        +plotter: BTgymPlotter
        +width, height, dpi: float
        +result_pipe: Connection
        +run()
    }
    class BTgymPlotter {
        +savefig(fig, filename, ...)
    }
    BTgymRendering --> DrawCerebro : "spawns for episode render"
    DrawCerebro --> BTgymPlotter : "uses"
```

Sources: [btgym/rendering/renderer.py:26-503](), [btgym/rendering/plotter.py:1-92]()

---

### render() Method Logic

The `render()` method [btgym/rendering/renderer.py:202-311]() dispatches work based on which optional arguments are supplied:

**Diagram: render() dispatch logic**

```mermaid
flowchart TD
    A["render(mode_list, cerebro, step_to_render)"] --> B{"cerebro\nprovided?"}
    B -- Yes --> C["draw_episode(cerebro)\n→ updates rgb_dict['episode']"]
    B -- No --> D{"step_to_render\nprovided?"}
    D -- Yes --> E{"mode == 'human'?"}
    E -- Yes --> F["parse_response(raw_state)\ndraw_plot()\n→ updates rgb_dict['human']"]
    E -- No --> G{"render_state_as_image?"}
    G -- Yes --> H["parse_response(state, mode)\ndraw_image()\n→ updates rgb_dict[mode]"]
    G -- No --> I["parse_response(state, mode)\ndraw_plot()\n→ updates rgb_dict[mode]"]
    D -- No --> J["Return dict of stored\nrgb_dict entries"]
    F --> K["return rgb_dict"]
    H --> K
    I --> K
```

Sources: [btgym/rendering/renderer.py:202-311]()

---

### parse_response()

`parse_response()` [btgym/rendering/renderer.py:145-200]() converts a raw environment step response into plottable form:

- Accepts `state` (a dict keyed by mode name), `mode`, `reward`, `info`, `done`.
- Handles state tensors of rank ≤ 3. For rank-3 inputs with `shape[1] == 1`, all channels are rendered; otherwise only `render_state_channel` is used.
- Extracts the current step from `info` (falls back to `'--'` if absent).
- Returns `(state_array, title_string, box_text_string)`.

---

### draw_plot() and draw_image()

Both methods produce RGB numpy arrays via matplotlib's Agg canvas.

| Method | Visualization style | Suitable for |
|---|---|---|
| `draw_plot()` | Line chart, one line per column | OHLC prices, 1D feature vectors |
| `draw_image()` | `imshow` heatmap with colorbar | 2D observation tensors |

Each creates a `plt.figure`, draws into it, calls `fig.canvas.draw()`, and extracts bytes via `fig.canvas.tostring_rgb()` before closing the figure. [btgym/rendering/renderer.py:313-430]()

---

### Episode Rendering: DrawCerebro

Because Backtrader's `cerebro.plot()` combined with matplotlib creates memory leaks when called in the main server process, episode rendering is isolated in a separate subprocess.

**File:** [btgym/rendering/plotter.py:48-92]()

`DrawCerebro` is a `multiprocessing.Process` subclass:

1. `BTgymRendering.draw_episode()` creates a `DrawCerebro` instance, passing the `cerebro` object and `in_pipe` end of a pipe.
2. `draw_process.start()` forks the process.
3. Inside `DrawCerebro.run()`, `cerebro.plot()` is called with a `BTgymPlotter` instance, producing a matplotlib `Figure`.
4. The figure is converted to an RGB numpy array and sent over `result_pipe`.
5. The parent process blocks on `out_pipe.recv()`, then terminates the child.

**Diagram: Episode rendering subprocess flow**

```mermaid
sequenceDiagram
    participant R as "BTgymRendering"
    participant P as "DrawCerebro (subprocess)"
    participant C as "cerebro.plot()"
    R->>P: "start() with cerebro + in_pipe"
    P->>C: "cerebro.plot(plotter=BTgymPlotter, ...)"
    C-->>P: "fig (matplotlib Figure)"
    P->>P: "fig.canvas.draw()\nnp.fromstring(tostring_rgb())"
    P->>R: "result_pipe.send(rgb_array)"
    R->>R: "out_pipe.recv() → rgb_array"
    R->>P: "terminate() + join()"
```

Sources: [btgym/rendering/plotter.py:48-92](), [btgym/rendering/renderer.py:432-463]()

`BTgymPlotter` [btgym/rendering/plotter.py:26-46]() extends Backtrader's `Plot_OldSync`. Its `savefig()` override skips file I/O and only sets figure dimensions and calls `fig.canvas.draw()`.

---

### BTgymNullRendering

**File:** [btgym/rendering/renderer.py:466-503]()

A drop-in replacement for `BTgymRendering` that disables all rendering. Used when compute resources are constrained. All render methods return a fixed random noise plug image. `enabled = False` signals downstream consumers that rendering is off.

```python
# Selecting renderer in BTgymEnv (conceptual):
if render_enabled:
    renderer = BTgymRendering(render_modes, **render_kwargs)
else:
    renderer = BTgymNullRendering()
```

---

### Configuring Rendering in BTgymEnv

Rendering parameters are passed as keyword arguments when constructing `BTgymEnv`. Any key matching an entry in `BTgymRendering.params` is forwarded to the renderer.

| Parameter | Default | Effect |
|---|---|---|
| `render_modes` | `['episode', 'human']` | Which modes to initialize |
| `render_state_as_image` | `True` | Use heatmap vs. line plot for agent state |
| `render_state_channel` | `0` | Channel index for 2D state rendering |
| `render_size_human` | `(6, 3.5)` | Figure size for `human` mode |
| `render_size_state` | `(7, 3.5)` | Figure size for agent state modes |
| `render_size_episode` | `(12, 8)` | Figure size for `episode` mode |
| `render_dpi` | `75` | Dots per inch for all figures |
| `render_plotstyle` | `'seaborn'` | Matplotlib style |
| `render_cmap` | `'PRGn'` | Colormap for `draw_image()` |
| `render_ylabel` | `'Value'` | Y-axis label |
| `render_xlabel` | `'Relative timesteps'` | X-axis label |

Sources: [btgym/rendering/renderer.py:36-56](), [examples/setting_up_environment_full.ipynb:556-570]()

Custom render modes (beyond `episode` and `human`) must also have corresponding entries in the strategy's `state_shape`. For example:

```python
env = BTgymEnv(
    render_modes=['episode', 'human', 'price_gradients'],
    render_state_as_image=False,
    render_ylabel='Price Gradient',
    ...
)
```

Sources: [examples/setting_up_environment_full.ipynb:436-456]()

---

### Retrieving Rendered Images

`env.render(mode)` returns an RGB numpy array of shape `[height, width, 3]` with `dtype=uint8`. To display inline in a notebook:

```python
import PIL.Image as Image
import IPython.display as Display

def show_rendered_image(rgb_array):
    Display.display(Image.fromarray(rgb_array))

show_rendered_image(env.render('human'))
show_rendered_image(env.render('episode'))  # after episode ends
```

Sources: [examples/rendering_howto.ipynb:66-80](), [examples/setting_up_environment_basic.ipynb:234-241]()

---

## TensorBoard Monitoring Subsystem

**File:** [btgym/monitor/tensorboard.py]()

Two classes handle TensorBoard integration: `BTgymMonitor` for writing summaries, and `Tensorboard` for managing the TensorBoard server process.

### BTgymMonitor

`BTgymMonitor` [btgym/monitor/tensorboard.py:37-124]() is a thin wrapper around TensorFlow summaries that exposes a dictionary-driven write interface. Requires TensorFlow to be installed.

**Constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `scalars` | `set` / list of `str` | Names of scalar values to log |
| `images` | `set` / list of `str` | Names of image values to log |
| `histograms` | `set` / list of `str` | Names of histogram values to log |
| `text` | `set` / list of `str` | Names of text values to log |
| `logdir` | `str` | Base TensorBoard log directory |
| `subdir` | `str` | Subdirectory under `logdir` for this monitor |
| `purge_previous` | `bool` | Delete existing logs in `logdir/subdir` on start |

On construction, the monitor:
1. Optionally purges old log files using `psutil`.
2. Resets the TF default graph and opens a `tf.Session`.
3. Creates `tf.placeholder` for each named entry and registers it as a TF summary op.
4. Merges all summaries into a single `self.summary` op.

**Diagram: BTgymMonitor and Tensorboard class relationships**

```mermaid
classDiagram
    class BTgymMonitor {
        +feed_holder: dict
        +summary: tf.Tensor
        +sess: tf.Session
        +writer: tf.summary.FileWriter
        +write(feed_dict, global_step)
        +close()
    }
    class Tensorboard {
        +port: int
        +logdir: str
        +process: Popen
        +start_string: list
        +start()
        +stop()
    }
    BTgymMonitor --> Tensorboard : "owns instance"
    BTgymMonitor --> "tf.summary.FileWriter" : "writes to"
    Tensorboard --> "psutil.Popen" : "manages tensorboard subprocess"
```

Sources: [btgym/monitor/tensorboard.py:37-168]()

---

### write()

`BTgymMonitor.write(feed_dict, global_step)` [btgym/monitor/tensorboard.py:101-121]() logs one time step of data.

- `feed_dict`: a Python dict mapping each registered name (from `scalars`, `images`, etc.) to its value.
- `global_step`: integer step counter, used as the X-axis in TensorBoard.

The method builds a TF feed dict mapping each placeholder to its value, runs `self.summary`, and calls `self.writer.add_summary()` followed by `self.writer.flush()`.

**Required shape for each data type:**

| Category | Placeholder dtype | Expected shape |
|---|---|---|
| scalar | `tf.float32` | scalar |
| image | `tf.uint8` | `[batch, height, width, 3]` |
| histogram | `tf.float32` | `[None, None]` |
| text | `tf.string` | scalar |

---

### Tensorboard

`Tensorboard` [btgym/monitor/tensorboard.py:126-168]() manages the TensorBoard server process.

**Constructor:** accepts `logdir`, `port` (default `6006`), and `reload` (page refresh interval in seconds, default `30`).

**Methods:**

- `start()` — Kills any existing process on the target port via `lsof` + `kill`, then starts TensorBoard as a subprocess using `psutil.Popen`.
- `stop()` — Terminates the TensorBoard subprocess.

`BTgymMonitor.__init__()` automatically creates a `Tensorboard` instance and passes through any extra `kwargs` to it.

---

### Integrating Monitoring with a Training Loop

The following pattern shows how `BTgymMonitor` is used alongside environment steps:

```python
monitor = BTgymMonitor(
    scalars={'reward', 'portfolio_value'},
    images={'observation'},
    logdir='./tb_log',
    subdir='/train',
    purge_previous=True,
    port=6006,
)

for step in range(total_steps):
    obs, reward, done, info = env.step(action)
    monitor.write(
        feed_dict={
            'reward': reward,
            'portfolio_value': info[-1]['broker_value'],
            'observation': obs['raw'][None, ..., None],  # shape [1, H, W, 3]
        },
        global_step=step,
    )

monitor.close()
```

The `Tensorboard` instance inside `BTgymMonitor` can be used directly to control the server:

```python
monitor.tensorboard.start()   # opens localhost:6006
# ... training ...
monitor.tensorboard.stop()
```

Sources: [btgym/monitor/tensorboard.py:37-168]()

---

## Package Layout

```mermaid
graph TD
    subgraph "btgym/rendering/"
        A["__init__.py"]
        B["renderer.py\n(BTgymRendering,\nBTgymNullRendering)"]
        C["plotter.py\n(BTgymPlotter,\nDrawCerebro)"]
    end
    subgraph "btgym/monitor/"
        D["tensorboard.py\n(BTgymMonitor,\nTensorboard)"]
    end
    A --> B
    A --> C
    B --> C
```

Sources: [btgym/rendering/__init__.py](), [btgym/rendering/renderer.py:1-25](), [btgym/rendering/plotter.py:1-25](), [btgym/monitor/tensorboard.py:1-35]()

---

# Page: BTgymRendering

# BTgymRendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/rendering/__init__.py](btgym/rendering/__init__.py)
- [btgym/rendering/plotter.py](btgym/rendering/plotter.py)
- [btgym/rendering/renderer.py](btgym/rendering/renderer.py)
- [examples/rendering_howto.ipynb](examples/rendering_howto.ipynb)
- [examples/setting_up_environment_basic.ipynb](examples/setting_up_environment_basic.ipynb)
- [examples/setting_up_environment_full.ipynb](examples/setting_up_environment_full.ipynb)

</details>



## Purpose and Scope

This page documents the rendering subsystem used by BTgym to produce visualizations of environment state and episode results. It covers `BTgymRendering`, `BTgymNullRendering`, `BTgymPlotter`, and `DrawCerebro`, including how they are initialized, what rendering modes exist, and how the multiprocessing pipe is used to work around matplotlib memory leaks.

This page covers visualization only. For the environment that calls `render()`, see [BTgymEnv: Gym Interface](#2.1). For the strategy-side observers that produce the metrics shown in plots, see [Strategy Observers](#4.2). For TensorBoard metric logging, see [TensorBoard Monitoring](#6.2).

---

## Overview

The rendering system converts environment step responses and completed backtrader episodes into RGB numpy arrays. These arrays follow the OpenAI Gym convention: a call to `env.render(mode)` returns a `uint8` array of shape `[height, width, 3]`.

There are two concrete renderer classes:

| Class | File | `enabled` | Purpose |
|---|---|---|---|
| `BTgymRendering` | `btgym/rendering/renderer.py` | `True` | Full rendering with matplotlib |
| `BTgymNullRendering` | `btgym/rendering/renderer.py` | `False` | No-op renderer returning random noise images |

The null renderer has the same public interface as the full renderer, so `BTgymEnv` can swap between them without branching logic.

Sources: [btgym/rendering/__init__.py:1-23](), [btgym/rendering/renderer.py:26-503]()

---

## Render Modes

Each renderer instance maintains a dictionary `rgb_dict` that stores the most recently rendered image for each mode. The default modes are `['episode', 'human']`, but additional custom modes can be added via the `render_modes` kwarg.

| Mode | Trigger | Visual Content | Draw Method |
|---|---|---|---|
| `episode` | `cerebro` arg passed to `render()` | Full backtrader Cerebro plot (price, equity, trades) | `draw_episode()` via `DrawCerebro` subprocess |
| `human` | `step_to_render` with `'human'` in mode list | Raw OHLC price lines, reward, done flag | `draw_plot()` |
| *custom* (e.g. `agent`, `price_gradients`) | `step_to_render` with custom mode name | Agent-facing processed observation, as image or line plot | `draw_image()` or `draw_plot()` depending on `render_state_as_image` |

Before any actual rendering occurs, each mode slot in `rgb_dict` is pre-filled with a random noise image via `rgb_empty()`, so `render()` always returns a valid array even before the first episode starts.

Sources: [btgym/rendering/renderer.py:33-36](), [btgym/rendering/renderer.py:105-108](), [btgym/rendering/renderer.py:202-311]()

---

## Class Hierarchy and Relationships

**Class and module structure:**

```mermaid
classDiagram
    class BTgymRendering {
        +enabled: bool
        +ready: bool
        +render_modes: list
        +rgb_dict: dict
        +params: dict
        +plt: module
        +out_pipe: Pipe
        +in_pipe: Pipe
        +initialize_pyplot()
        +render(mode_list, cerebro, step_to_render, send_img)
        +parse_response(state, mode, reward, info, done)
        +draw_plot(data, ...)
        +draw_image(data, ...)
        +draw_episode(cerebro)
        +rgb_empty()
        +to_string(dictionary, excluded)
    }

    class BTgymNullRendering {
        +enabled: bool
        +plug: ndarray
        +render_modes: list
        +params: dict
        +initialize_pyplot()
        +render(mode_list)
        +draw_plot()
        +draw_image()
        +draw_episode()
    }

    class DrawCerebro {
        +cerebro
        +plotter: BTgymPlotter
        +width: int
        +height: int
        +dpi: int
        +result_pipe: Pipe
        +run()
    }

    class BTgymPlotter {
        +savefig(fig, filename, width, height, dpi, tight)
    }

    BTgymRendering --> DrawCerebro : "spawns for episode render"
    DrawCerebro --> BTgymPlotter : "uses as plotter"
    BTgymPlotter --|> Plot_OldSync : "extends"
    DrawCerebro --|> Process : "extends"
```

Sources: [btgym/rendering/renderer.py:26-503](), [btgym/rendering/plotter.py:26-92]()

---

## Initialization

`BTgymRendering.__init__()` accepts rendering configuration as keyword arguments. Any key matching the `params` dict is applied. After initialization, the renderer is **not yet ready** to render — `initialize_pyplot()` must be called first.

```mermaid
sequenceDiagram
    participant Env as "BTgymEnv"
    participant Renderer as "BTgymRendering"
    participant Server as "BTgymServer (subprocess)"

    Env->>Renderer: "__init__(render_modes, **kwargs)"
    Note over Renderer: "params applied, rgb_dict pre-filled with noise"
    Env->>Server: "spawn server subprocess"
    Server->>Renderer: "initialize_pyplot()"
    Note over Renderer: "matplotlib imported with Agg backend"
    Note over Renderer: "multiprocessing.Pipe() created: out_pipe, in_pipe"
    Note over Renderer: "ready = True"
```

**Why `initialize_pyplot()` is deferred:** Matplotlib must be imported inside the server subprocess, not the parent process, to avoid fork-safety issues. The multiprocessing `Pipe` is also created here.

Sources: [btgym/rendering/renderer.py:110-125](), [btgym/rendering/renderer.py:60-108]()

---

## Configuration Parameters

All parameters can be passed as kwargs to `BTgymRendering.__init__()` or, more commonly, as kwargs to `BTgymEnv`.

| Parameter | Default | Effect |
|---|---|---|
| `render_state_as_image` | `True` | Custom modes use `draw_image()` (heatmap); if `False`, uses `draw_plot()` |
| `render_state_channel` | `0` | For 3D tensors with HWC layout, which channel to display |
| `render_size_human` | `(6, 3.5)` | Figure size in inches for `human` mode |
| `render_size_state` | `(7, 3.5)` | Figure size in inches for custom state modes |
| `render_size_episode` | `(12, 8)` | Figure size in inches for `episode` mode |
| `render_rowsmajor_episode` | `1` | Rows-major layout for Cerebro plot |
| `render_dpi` | `75` | DPI for all renders |
| `render_plotstyle` | `'seaborn'` | Matplotlib style string |
| `render_cmap` | `'PRGn'` | Colormap for `draw_image()` |
| `render_xlabel` | `'Relative timesteps'` | X-axis label |
| `render_ylabel` | `'Value'` | Y-axis label |
| `render_title` | `'local step: {}, state observation min: {:.4f}, max: {:.4f}'` | Title format string |
| `render_boxtext` | `dict(fontsize=12, ...)` | kwargs for the info text box |
| `plt_backend` | `'Agg'` | Matplotlib backend (note: hardcoded in `initialize_pyplot`) |

Sources: [btgym/rendering/renderer.py:36-56]()

---

## The `render()` Method

`render()` is the central dispatch method. Its behavior depends on which optional arguments are provided.

**Render decision logic:**

```mermaid
flowchart TD
    A["render(mode_list, cerebro, step_to_render, send_img)"] --> B{"cerebro\n is not None?"}
    B -- "Yes" --> C["draw_episode(cerebro)"]
    C --> D["rgb_dict['episode'] updated"]
    B -- "No" --> E{"step_to_render\n is not None?"}
    E -- "Yes" --> F["unpack: raw_state, state, reward, done, info"]
    F --> G{"for each mode\n in mode_list"}
    G --> H{"mode in render_modes\n and not 'episode'/'human'?"}
    H -- "Yes" --> I{"render_state_as_image?"}
    I -- "True" --> J["draw_image(agent_state)"]
    I -- "False" --> K["draw_plot(agent_state)"]
    J --> L["rgb_dict[mode] updated"]
    K --> L
    G --> M{"'human' in mode?"}
    M -- "Yes" --> N["parse_response(raw_state, ...)"]
    N --> O["draw_plot(human_state, line_labels=['Open','High','Low','Close'])"]
    O --> P["rgb_dict['human'] updated"]
    H -- "No" --> G
    M -- "No" --> G
    E -- "No (episode end)" --> Q["return dict of requested modes from rgb_dict"]
    L --> R{"send_img?"}
    P --> R
    R -- "True" --> S["return rgb_dict"]
```

Sources: [btgym/rendering/renderer.py:202-311]()

---

## parse_response

`parse_response()` transforms a raw environment step tuple into arrays and strings suitable for plotting.

**Input:** `state` (observation dict), `mode` (key into state), `reward`, `info`, `done`

**Output:** `(state_array, title_str, box_text_str)`

**State tensor handling:**

| Shape rank | Interpretation | Result |
|---|---|---|
| ≤ 2 | 1D signal | used as-is |
| 3, shape[1] == 1 | 1D signal with fake height dim | sliced to `[:, 0, :]` to get all channels |
| 3, shape[1] > 1 | 2D HWC input | sliced to `[:, :, render_state_channel]` for single channel |
| > 3 | not supported | raises `NotImplementedError` |

The `info` dict is normalized across several formats (list of dicts, plain dict), then augmented with `reward` and `is_done`. The `step` key is extracted for the title and excluded from the box text.

Sources: [btgym/rendering/renderer.py:145-200]()

---

## Episode Rendering: DrawCerebro and the Subprocess Pipe

Rendering a full Backtrader episode with `cerebro.plot()` causes known matplotlib memory leaks. To contain this, `draw_episode()` spawns a `DrawCerebro` subprocess for every episode render.

**Episode render flow:**

```mermaid
sequenceDiagram
    participant R as "BTgymRendering"
    participant DC as "DrawCerebro (new Process)"
    participant BTP as "BTgymPlotter"
    participant CB as "cerebro"

    R->>R: "draw_episode(cerebro)"
    R->>DC: "DrawCerebro(cerebro, width, height, dpi, in_pipe)"
    R->>DC: "start()"
    DC->>CB: "cerebro.plot(plotter=BTgymPlotter, savefig=True, iplot=False, ...)"
    CB->>BTP: "savefig(fig, ...)"
    BTP->>BTP: "set_size_inches, set_dpi, canvas.draw() — no disk write"
    DC->>DC: "fig.canvas.tostring_rgb() → rgb_array"
    DC->>R: "result_pipe.send(rgb_array)"
    R->>R: "out_pipe.recv() → rgb_array"
    DC->>DC: "terminate + join"
```

`BTgymPlotter` ([btgym/rendering/plotter.py:26-46]()) overrides `savefig()` from `Plot_OldSync` so it does not write to disk — it only calls `canvas.draw()` to populate the canvas buffer, from which `DrawCerebro.run()` extracts the RGB string.

If the pipe receive fails (e.g. subprocess crash), `draw_episode()` falls back to `rgb_empty()`.

Sources: [btgym/rendering/renderer.py:432-463](), [btgym/rendering/plotter.py:48-92]()

---

## draw_plot and draw_image

Both methods produce an RGB numpy array from a 2D data array using matplotlib's `Agg` backend (non-interactive).

### `draw_plot()`

Renders a multi-line time series. Data shape: `[num_timesteps, num_lines]`.

- X-axis is labeled as reversed relative timesteps (0 = current, −N = past).
- Every 5th tick label is shown.
- An info text box is drawn at `(0, data.min())`.
- Lines are labeled either by provided `line_labels` or auto-numbered.

### `draw_image()`

Renders the data transposed as a heatmap using `plt.imshow()`.

- Colormap is `render_cmap` (default `'PRGn'`).
- A colorbar is added.
- Info text box is drawn at `(0, data.shape[1] - 1)`.

Both methods close the figure after converting to array to prevent memory accumulation.

Sources: [btgym/rendering/renderer.py:313-430]()

---

## BTgymNullRendering

`BTgymNullRendering` ([btgym/rendering/renderer.py:466-503]()) is used when rendering is disabled (e.g. in distributed training workers where rendering overhead is not acceptable).

- `enabled = False`
- `initialize_pyplot()` is a no-op.
- `render()`, `draw_plot()`, `draw_image()`, `draw_episode()` all return a single pre-generated random noise image stored in `self.plug`.
- `render_modes = []` — no modes are advertised.
- `params = {'rendering': 'disabled'}`.

`BTgymEnv` can detect which renderer is active by checking `renderer.enabled`.

Sources: [btgym/rendering/renderer.py:466-503]()

---

## Configuring Rendering in BTgymEnv

Rendering is configured at `BTgymEnv` construction time. Relevant kwargs:

```python
env = BTgymEnv(
    filename='data.csv',
    # Which modes to support:
    render_modes=['episode', 'human', 'price_gradients'],
    # State visualization style:
    render_state_as_image=False,       # use line plot instead of heatmap
    render_ylabel='Price Gradient',
    # Figure sizes:
    render_size_human=(8, 3.5),
    render_size_state=(10, 3.5),
    render_size_episode=(12, 8),
    render_dpi=75,
    render_plotstyle='ggplot',
)
```

To disable rendering entirely, pass a `BTgymNullRendering` instance via the `renderer` kwarg (the exact kwarg name depends on the `BTgymEnv` version).

**Calling render:**

```python
# Returns a uint8 RGB array of shape [H, W, 3]:
rgb = env.render('human')
rgb = env.render('episode')   # only meaningful after episode ends
```

Sources: [examples/setting_up_environment_full.ipynb:440-574](), [examples/rendering_howto.ipynb:130-143]()

---

## Data Flow Summary

```mermaid
flowchart LR
    subgraph "BTgymServer subprocess"
        S["BTgymBaseStrategy\n.next()"] --> |"step response"| A["BTgymRendering\n.render(step_to_render=...)"]
        CB["cerebro\n(episode end)"] --> |"cerebro object"| A
    end

    subgraph "BTgymRendering"
        A --> B["parse_response()"]
        B --> C["draw_plot()\nor draw_image()"]
        A --> D["draw_episode(cerebro)"]
        D --> E["DrawCerebro\n(Process)"]
        E --> |"result_pipe.send(rgb)"| D
        C --> F["rgb_dict[mode]"]
        D --> F
    end

    subgraph "BTgymEnv (caller)"
        F --> |"out_pipe.recv()\nor direct dict"| G["env.render(mode)\nreturns rgb array"]
    end
```

Sources: [btgym/rendering/renderer.py:202-311](), [btgym/rendering/plotter.py:48-92]()

---

# Page: TensorBoard Monitoring

# TensorBoard Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/monitor/tensorboard.py](btgym/monitor/tensorboard.py)

</details>



This page covers the two classes in `btgym/monitor/tensorboard.py` that handle metric logging and TensorBoard process management: `BTgymMonitor` and `Tensorboard`. These are standalone utilities that can be used independently of the training algorithms.

For information about how training metrics are collected during rollout execution, see [Runners and Experience Collection](#5.3). For information about the Docker environment that pre-configures TensorBoard as a managed service, see [Docker Environment](#1.2).

---

## Architecture Overview

**Diagram: Class Relationships in `btgym/monitor/tensorboard.py`**

```mermaid
classDiagram
    class BTgymMonitor {
        +dict feed_holder
        +tf.Session sess
        +tf.summary.FileWriter writer
        +tf.summary summary
        +Tensorboard tensorboard
        +__init__(scalars, images, histograms, text, logdir, subdir, purge_previous)
        +write(feed_dict, global_step)
        +close()
    }

    class Tensorboard {
        +int port
        +str logdir
        +psutil.Process process
        +str pid
        +list start_string
        +__init__(logdir, port, reload)
        +start()
        +stop()
    }

    BTgymMonitor --> Tensorboard : "instantiates internally"
    BTgymMonitor --> "tf.summary.FileWriter" : "writes summaries to"
```

Sources: [btgym/monitor/tensorboard.py:37-168]()

---

## `BTgymMonitor`

`BTgymMonitor` is a thin wrapper around TensorFlow's summary API. On construction it builds a fixed TensorFlow graph with one placeholder per tracked metric, merges them into a single `tf.summary.merge` op, and writes all values in a single `sess.run` call per step.

### Constructor

[btgym/monitor/tensorboard.py:40-99]()

| Parameter | Type | Default | Description |
|---|---|---|---|
| `scalars` | iterable of `str` | `{}` | Names for scalar summary entries |
| `images` | iterable of `str` | `{}` | Names for image summary entries (uint8 NHWC) |
| `histograms` | iterable of `str` | `{}` | Names for histogram summary entries |
| `text` | iterable of `str` | `{}` | Names for text summary entries |
| `logdir` | `str` | `'./tb_log'` | Root log directory |
| `subdir` | `str` | `'/'` | Subdirectory appended to `logdir` for this monitor's files |
| `purge_previous` | `bool` | `True` | If `True`, deletes existing files under `logdir+subdir` at startup |
| `**kwargs` | — | — | Forwarded to the internal `Tensorboard` instance |

**Initialization sequence:**

1. Instantiates a `Tensorboard` object (starts the server process).
2. Optionally purges existing log files with `rm -R`.
3. Calls `tf.reset_default_graph()` and opens a new `tf.Session`.
4. Creates a `tf.summary.FileWriter` pointed at `logdir+subdir`.
5. For each name in each category, creates a typed `tf.placeholder` stored in `self.feed_holder[name]` and a corresponding summary op.
6. Merges all summary ops into `self.summary`.

**Placeholder types by category:**

| Category | Placeholder dtype | Shape |
|---|---|---|
| `scalars` | `tf.float32` | scalar |
| `images` | `tf.uint8` | `[None, None, None, 3]` |
| `histograms` | `tf.float32` | `[None, None]` |
| `text` | `tf.string` | scalar |

> **Note:** The `text` category currently uses `tf.summary.histogram` instead of `tf.summary.text` — this is a known quirk in the implementation ([btgym/monitor/tensorboard.py:97]()).

### `write(feed_dict, global_step)`

[btgym/monitor/tensorboard.py:101-121]()

Runs the merged summary op and writes the result to the event file.

- `feed_dict` must contain a key for **every** name registered at construction. A missing key raises `AssertionError` with a diff of received vs expected keys.
- `global_step` is the integer x-axis value recorded in TensorBoard.
- The writer is flushed immediately after each call (`self.writer.flush()`).

### `close()`

[btgym/monitor/tensorboard.py:123-124]()

Closes the `tf.summary.FileWriter`. Does not terminate the `Tensorboard` server process; call `BTgymMonitor.tensorboard.stop()` separately if needed.

---

## `Tensorboard`

`Tensorboard` manages the lifecycle of the `tensorboard` command-line process.

[btgym/monitor/tensorboard.py:126-168]()

### Constructor

| Parameter | Type | Default | Description |
|---|---|---|---|
| `logdir` | `str` | `'./btgym_log'` | Directory passed to `--logdir` |
| `port` | `int` | `6006` | Port passed to `--port` |
| `reload` | `int` | `30` | Page refresh interval in seconds (`--reload_interval`) |

The constructor only assembles the `start_string` command list; it does not launch the process.

The fixed flag `--purge_orphaned_data` is always appended to the command.

### `start()`

[btgym/monitor/tensorboard.py:151-162]()

1. Runs `lsof -i:<port> -t` via `psutil.Popen` to find any process already bound to the target port.
2. If a PID is found, sends `kill <pid>` to free the port.
3. Spawns the assembled `tensorboard` command as a `psutil.Popen` subprocess and stores it in `self.process`.

### `stop()`

[btgym/monitor/tensorboard.py:164-167]()

Calls `self.process.terminate()` if a process was previously started.

---

## Data Flow

**Diagram: Write Path from User Code to TensorBoard**

```mermaid
sequenceDiagram
    participant UserCode as "User / Training Loop"
    participant Monitor as "BTgymMonitor.write()"
    participant Session as "tf.Session"
    participant Writer as "tf.summary.FileWriter"
    participant TBProcess as "Tensorboard process"
    participant Browser as "Browser (localhost:port)"

    UserCode->>Monitor: "write(feed_dict, global_step)"
    Monitor->>Monitor: "build feeder from feed_holder"
    Monitor->>Session: "sess.run(self.summary, feed_dict=feeder)"
    Session-->>Monitor: "evaluated summary bytes"
    Monitor->>Writer: "add_summary(evaluated, global_step)"
    Monitor->>Writer: "flush()"
    Writer-->>TBProcess: "event file on disk (reload_interval)"
    TBProcess-->>Browser: "HTTP response"
```

Sources: [btgym/monitor/tensorboard.py:101-121]()

---

## Integration Example

The following pattern shows how `BTgymMonitor` is used in a training loop. No new code is generated here; this describes the intended usage based on the API.

1. **Declare metrics at construction.** All metric names must be known up front.
2. **Call `write` once per training step** with a `feed_dict` that supplies a value for every declared name and a monotonically increasing `global_step`.
3. **Call `close`** when training ends.

```
monitor = BTgymMonitor(
    scalars=['episode_reward', 'loss'],
    images=['observation'],
    logdir='./tb_log',
    subdir='/train',
    port=6006,
    reload=10,
    purge_previous=True,
)
monitor.tensorboard.start()

# Inside training loop:
monitor.write(
    feed_dict={
        'episode_reward': 0.42,
        'loss': 1.23,
        'observation': image_array,   # shape [N, H, W, 3], dtype uint8
    },
    global_step=step_number,
)

monitor.close()
monitor.tensorboard.stop()
```

Sources: [btgym/monitor/tensorboard.py:37-168]()

---

## Summary of Responsibilities

| Class | Responsibility |
|---|---|
| `BTgymMonitor` | Builds and runs a static TF summary graph; writes event files |
| `Tensorboard` | Manages the `tensorboard` OS process (start, port clearing, stop) |

Both classes live in [btgym/monitor/tensorboard.py]() and require TensorFlow to be importable. If the import fails, `BTgymMonitor` is replaced with an empty stub class and the module exits with code 1 ([btgym/monitor/tensorboard.py:25-34]()).

---

# Page: Research Components

# Research Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/research/__init__.py](btgym/research/__init__.py)
- [setup.py](setup.py)

</details>



The `btgym.research` package is an **experimental RnD-grade subpackage** that lives alongside the core BTgym library. It contains forward-looking research directions: model-based trading strategies, advanced meta-learning algorithms, and strategy generations that explore more sophisticated observation preprocessing and training regimes. None of the code in this package should be treated as stable — it is explicitly excluded from the installed package distribution.

> **Scope of this document:** This page provides an overview of the `btgym/research/` directory, its status, internal organization, and the high-level research directions it contains. Detailed documentation of each subsystem is covered in child pages: for model-based data feeds and stochastic process models, see [Model-Based Components](#7.1). For algorithm extensions such as GuidedAAC and AMLDG, see [Advanced Algorithm Research](#7.2).

---

## Status and Stability

The `btgym/research/__init__.py` file opens with an explicit disclaimer:

[btgym/research/__init__.py:1-6]()

```
# This package contains RnD-grade code.
# Can be unstable, buggy, poor performing and generally is subject to change.
```

Reflecting this, `setup.py` explicitly excludes `btgym.research` from the distribution package list:

[setup.py:22-23]()

```python
packages = list(filter(lambda p: not p.startswith('btgym.research'), packages)) # removing due to syntax errors
```

This means `btgym.research` must be used directly from a cloned repository and is not installable via `pip install btgym`. Users of this package must clone the repo and import from the local checkout.

Sources: [btgym/research/__init__.py:1-6](), [setup.py:22-23]()

---

## Position in the Overall Architecture

The research package is layered on top of the stable core systems. It consumes and extends core components without modifying them.

**Research Components package dependency diagram:**

```mermaid
graph TD
  core_env["btgym.envs (BTgymEnv, PortfolioEnv)"]
  core_data["btgym.datafeed (BTgymDataDomain, BTgymMultiData)"]
  core_algo["btgym.algorithms (BaseAAC, BaseAacPolicy)"]
  core_strat["btgym.strategy (BTgymBaseStrategy)"]

  research["btgym.research (RnD package)"]

  model_based["btgym.research.model_based"]
  strat_gens["btgym.research.strategy_gen_5\nbtgym.research.strategy_gen_6"]
  guided["btgym.research.GuidedAAC\nbVAENA3C"]
  amldg["btgym.research.AMLDG"]
  ou_eval["btgym.research.ou_params_space_eval"]

  core_data --> research
  core_algo --> research
  core_strat --> research
  core_env --> research

  research --> model_based
  research --> strat_gens
  research --> guided
  research --> amldg
  research --> ou_eval
```

Sources: [README.md:241-248](), [setup.py:22-23]()

---

## Research Directions Overview

The research package covers three broad directions, each building on different parts of the core library.

| Direction | Subpackage(s) | Extends | Wiki Page |
|---|---|---|---|
| Model-based trading | `model_based`, `ou_params_space_eval` | `btgym.datafeed.synthetic`, `BTgymBaseStrategy` | [7.1](#7.1) |
| Strategy generations | `strategy_gen_5`, `strategy_gen_6` | `BTgymBaseStrategy`, data feeds | [7.1.3](#7.1.3) |
| Guided policy search | `GuidedAAC`, `bVAENA3C`, `GuidedPolicy_0_0` | `BaseAAC`, `BaseAacPolicy` | [7.2.1](#7.2.1) |
| Meta-learning | `AMLDG`, `MetaSubPolicy` | `BaseAAC`, data domain hierarchy | [7.2.2](#7.2.2) |

Sources: [README.md:200-248]()

---

## Research Direction 1: Model-Based Components

This direction introduces explicit probabilistic models of asset price dynamics (primarily Ornstein-Uhlenbeck processes) and uses them to generate synthetic training data and as additional inputs to trading policies. The goal is to reduce the amount of real historical data required by generating statistically faithful synthetic episodes.

Key sub-components (detailed in [7.1](#7.1)):

- **Stochastic process models** — `OUProcess`, `BivariateTSModel`, incremental statistics estimators, SSA (Singular Spectrum Analysis). See [7.1.1](#7.1.1).
- **Model-based data feeds** — `BivariateGenerator`, `BivariateDataSet` produce synthetic OHLC data for training alongside real test data. See [7.1.2](#7.1.2).
- **Pairs trading strategies and OUpAAC** — `PairSpreadStrategy_0`, `PairSpreadStrategy_1`, the `OUpAAC` framework. See [7.1.3](#7.1.3).
- **Parameter space evaluation** — `ou_params_space_eval` subpackage for exploring OU process hyperparameter sensitivity.

From the README, the model-based approach went through several development milestones:

> _11.12.2018:_ "combined model-based/model-free approach package in early development stage is added to `btgym.research`"
> _18.01.2019:_ "data model classes are under active development: common statistics incremental estimator classes, incremental Singular Spectrum Analysis, two-factor state-space model for a pair of asset prices"

Sources: [README.md:218-236]()

---

## Research Direction 2: Advanced Algorithm Research

This direction extends `BaseAAC` (see [5.1](#5.1)) with two major ideas:

### Guided Policy Search (GuidedAAC)

`GuidedAAC` adds an **expert imitation loss** alongside the standard RL loss. A teacher policy provides action labels, and a `guided_lambda` weight is annealed over `guided_decay_steps`, transitioning from imitation to pure RL over the course of training. Extensions include:

- `VerboseGuidedAAC` — additional logging
- `GuidedPolicy_0_0` — a compatible policy network variant
- `bVAENA3C` — beta-VAE state encoder combined with RL² style meta-learning context resets

See [7.2.1](#7.2.1) for full details.

### Meta-Learning: AMLDG

`AMLDG` (Asynchronous Meta-Learning for Domain Generalization) implements a meta-training loop where gradient updates computed on meta-train episodes are evaluated against held-out meta-test episodes before being applied. Components include:

- `SubAAC` — inner-loop training unit
- `MetaSubPolicy` — handles hyperparameter adaptation
- `trial_source_target_cycle` — manages the alternating meta-train/meta-test episode schedule

See [7.2.2](#7.2.2) for full details.

Sources: [README.md:200-202](), [README.md:290-293]()

---

## Strategy Generation Subpackages

The research package also contains progressive generations of trading strategies, labeled `strategy_gen_5` and `strategy_gen_6`. These are not algorithm variants but rather `BTgymBaseStrategy` subclasses that experiment with more sophisticated observation construction and preprocessing:

| Generation | Notable Features |
|---|---|
| `strategy_gen_5` | Parameter-free signal preprocessing, efficient feature normalization |
| `strategy_gen_6` | SSA decomposition of market data, data model state as policy input, variance-based normalization for broker statistics |

From the README:

> _17.11.2018:_ "new `btgym.research.strategy_gen_5` subpackage: efficient parameter-free signal preprocessing implemented"
> _18.01.2019:_ "`strategy_gen_6` data handling and pre-processing has been redesigned: market data SSA decomposition; data model state as additional input to policy"

Sources: [README.md:243-236]()

---

## Component Interaction Overview

The following diagram maps the research package's internal components to the core library interfaces they depend on.

**Research package: class-to-core-interface mapping:**

```mermaid
graph LR
  subgraph "btgym.research.model_based"
    OUProcess["OUProcess"]
    BivariateTSModel["BivariateTSModel"]
    BivariateGenerator["BivariateGenerator"]
    PairSpreadStrategy["PairSpreadStrategy_0/1"]
    OUpAAC["OUpAAC"]
  end

  subgraph "btgym.research (algorithms)"
    GuidedAAC["GuidedAAC"]
    bVAENA3C["bVAENA3C"]
    AMLDG["AMLDG"]
    SubAAC["SubAAC"]
  end

  subgraph "btgym.research (strategies)"
    StratGen5["strategy_gen_5"]
    StratGen6["strategy_gen_6"]
  end

  BaseAAC["btgym.algorithms.BaseAAC"]
  BaseAacPolicy["btgym.algorithms.BaseAacPolicy"]
  BTgymBaseStrategy["btgym.strategy.BTgymBaseStrategy"]
  BTgymMultiData["btgym.datafeed.BTgymMultiData"]
  SyntheticData["btgym.datafeed.synthetic"]

  OUProcess --> BivariateGenerator
  BivariateTSModel --> BivariateGenerator
  BivariateGenerator --> SyntheticData
  PairSpreadStrategy --> BTgymBaseStrategy
  OUpAAC --> GuidedAAC

  GuidedAAC --> BaseAAC
  bVAENA3C --> GuidedAAC
  AMLDG --> BaseAAC
  SubAAC --> AMLDG

  StratGen5 --> BTgymBaseStrategy
  StratGen6 --> BTgymBaseStrategy
  StratGen6 --> BivariateTSModel

  GuidedAAC --> BaseAacPolicy
  AMLDG --> BTgymMultiData
```

Sources: [README.md:200-248](), [btgym/research/__init__.py:1-6]()

---

## Roadmap Context

Several items on the project roadmap directly correspond to work housed in `btgym.research`:

| Roadmap Item | Status | Research Component |
|---|---|---|
| `RL^2 / MAML / DARLA adaptations` | In progress | `AMLDG`, `policy_rl2` |
| `learning from demonstrations` | Partially done | `GuidedAAC` |
| `risk-sensitive agents` | Not started | — |
| `multiple instruments trading` | Done (in core) | `strategy_gen_5/6` consume it |

Sources: [README.md:200-208]()

---

## Using Research Code

Because `btgym.research` is excluded from installed packages, it must be imported from a local clone:

```bash
git clone https://github.com/Kismuz/btgym.git
cd btgym
pip install -e .
```

After this, Python can import from `btgym.research` directly since the package is installed in editable mode and the source directory is on the path — even though `setup.py` does not register the subpackage.

> **Warning:** Syntax errors may exist in parts of `btgym.research`. The `setup.py` comment "removing due to syntax errors" confirms this. Import individual submodules with care and verify compatibility before use.

Sources: [setup.py:22-23](), [README.md:58-75]()

---

# Page: Model-Based Components

# Model-Based Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/research/model_based/aac.py](btgym/research/model_based/aac.py)
- [btgym/research/model_based/model/bivariate.py](btgym/research/model_based/model/bivariate.py)
- [btgym/research/model_based/model/rec.py](btgym/research/model_based/model/rec.py)
- [btgym/research/model_based/model/stochastic.py](btgym/research/model_based/model/stochastic.py)
- [btgym/research/model_based/model/univariate.py](btgym/research/model_based/model/univariate.py)
- [btgym/research/model_based/model/utils.py](btgym/research/model_based/model/utils.py)
- [btgym/research/model_based/strategy.py](btgym/research/model_based/strategy.py)
- [btgym/research/strategy_gen_6/base.py](btgym/research/strategy_gen_6/base.py)
- [btgym/research/strategy_gen_6/utils.py](btgym/research/strategy_gen_6/utils.py)

</details>



## Purpose and Scope

This page provides an overview of the model-based research subsystem located in `btgym/research/model_based/`. It covers the structure of the stochastic process models, how they connect to the data feed and strategy systems, and the reinforcement learning frameworks that operate over them.

The subsystem is experimental (under `btgym/research/`) and targets **pairs trading**: two correlated price streams are decomposed into a mean (P) and spread (S) component, each modeled as an Ornstein-Uhlenbeck (OU) process. Synthetic data generated from these fitted models trains the RL agent; real data corrects for model bias.

For details on the individual parts:
- Stochastic estimators and models: see [Stochastic Process Models](#7.1.1)
- Data generators built on these models: see [Model-Based Data Feeds](#7.1.2)
- Strategy classes and the RL training framework: see [Model-Based Strategies and OUpAAC](#7.1.3)

For the base algorithm that `OUpAAC` extends, see [Guided Policy Search (GuidedAAC)](#7.2.1).

---

## Component Map

**Model-Based Subsystem: File and Class Layout**

```mermaid
graph TD
    subgraph "btgym/research/model_based/"
        subgraph "model/"
            stochastic["stochastic.py\n(process generators)"]
            rec["rec.py\n(recursive estimators)"]
            utils["utils.py\n(OU utilities)"]
            univariate["univariate.py\n(OUProcess, TimeSeriesModel)"]
            bivariate["bivariate.py\n(BivariateTSModel, BivariatePriceModel, BPM)"]
        end
        strategy["strategy.py\n(PairSpreadStrategy_0,1 / SSAStrategy_0)"]
        aac["aac.py\n(OUpAAC, AMLDG)"]
        runner["runner.py\n(OUpRunner)"]
    end

    stochastic --> univariate
    rec --> univariate
    rec --> bivariate
    univariate --> bivariate
    utils --> strategy
    bivariate --> strategy
    strategy --> aac
    runner --> aac
```

Sources: [btgym/research/model_based/model/stochastic.py:1-10](), [btgym/research/model_based/model/rec.py:1-10](), [btgym/research/model_based/model/univariate.py:1-10](), [btgym/research/model_based/model/bivariate.py:1-10](), [btgym/research/model_based/strategy.py:1-14](), [btgym/research/model_based/aac.py:1-10]()

---

## Bivariate Model Architecture

The central idea is a two-factor decomposition of a correlated price pair `[X1, X2]` into a **P** (average) component and an **S** (spread/difference) component, each independently modeled as an OU process.

**Decomposition and Model Hierarchy**

```mermaid
graph TD
    RawPair["\"[X1, X2] price pair\""]
    Zscore_stat["Zscore\n(stat tracker for [X1, X2])"]
    Decompose["BivariateTSModel._decompose()\nu_decomp = [[0.5, 0.5],[0.5, -0.5]]"]
    P["P component\n(average of normalized X1, X2)"]
    S["S component\n(difference of normalized X1, X2)"]
    TSM_P["TimeSeriesModel (P)\nOUProcess + SSA"]
    TSM_S["TimeSeriesModel (S)\nOUProcess + SSA"]
    Cov["Covariance\n(ps_stat: P-S residual covariance)"]
    State["BivariateTSModelState\n(p, s, stat, ps_stat)"]
    Generate["generate_bivariate_trajectory_fn()\n-> synthetic [X1, X2]"]

    RawPair --> Zscore_stat
    RawPair --> Decompose
    Zscore_stat --> Decompose
    Decompose --> P
    Decompose --> S
    P --> TSM_P
    S --> TSM_S
    TSM_P --> Cov
    TSM_S --> Cov
    TSM_P --> State
    TSM_S --> State
    Zscore_stat --> State
    Cov --> State
    State --> Generate
```

Sources: [btgym/research/model_based/model/bivariate.py:13-95](), [btgym/research/model_based/model/bivariate.py:147-176](), [btgym/research/model_based/model/bivariate.py:412-468]()

### Decomposition Matrix

| Matrix | Values | Purpose |
|--------|--------|---------|
| `u_decomp` | `[[0.5, 0.5], [0.5, -0.5]]` | Projects `[X1, X2]` → `[P, S]` |
| `u_recon` | `[[1.0, 1.0], [1.0, -1.0]]` | Reconstructs `[X1, X2]` from `[P, S]` |

The decomposition first Z-scores the raw pair using stored `stat` (mean, variance), then applies `u_decomp`. Reconstruction applies `u_recon` and then un-normalizes.

Sources: [btgym/research/model_based/model/bivariate.py:27-30](), [btgym/research/model_based/model/bivariate.py:147-201]()

---

## Recursive Estimator Stack

All parameter tracking is done online using exponentially decayed recursive estimators. These form the foundation that everything else builds on.

**Estimator Dependency Chain**

```mermaid
graph BT
    Zscore["Zscore\n(mean, variance)\nrec.py"]
    Covariance["Covariance\n(wraps Zscore)\nrec.py"]
    OUEstimator["OUEstimator\n(mu, log_theta, log_sigma)\nrec.py"]
    STEstimator["STEstimator\n(student-t df fit)\nrec.py"]
    EMA["EMA\n(exponential mean)\nrec.py"]
    SSA["SSA\n(Singular Spectrum Analysis)\nrec.py"]
    OUProcess["OUProcess\n(OUEstimator + Covariance filter + STEstimator)\nunivariate.py"]
    TimeSeriesModel["TimeSeriesModel\n(OUProcess + SSA)\nunivariate.py"]
    BivariateTSModel["BivariateTSModel\n(2x TimeSeriesModel + Zscore + Covariance)\nbivariate.py"]
    BivariatePriceModel["BivariatePriceModel\n(log-space wrapper)\nbivariate.py"]
    BPM["BPM\n(lightweight, no SSA)\nbivariate.py"]

    Zscore --> Covariance
    Covariance --> OUEstimator
    Covariance --> OUProcess
    OUEstimator --> OUProcess
    STEstimator --> OUProcess
    SSA --> TimeSeriesModel
    OUProcess --> TimeSeriesModel
    TimeSeriesModel --> BivariateTSModel
    Zscore --> BivariateTSModel
    Covariance --> BivariateTSModel
    BivariateTSModel --> BivariatePriceModel
    BivariatePriceModel --> BPM
```

Sources: [btgym/research/model_based/model/rec.py:18-310](), [btgym/research/model_based/model/univariate.py:14-448](), [btgym/research/model_based/model/bivariate.py:496-702]()

### Key State Named Tuples

| Named Tuple | Fields | Defined In |
|---|---|---|
| `ZscoreState` | `mean`, `variance` | `rec.py` |
| `CovarianceState` | `covariance`, `mean`, `variance` | `rec.py` |
| `OUEstimatorState` | `mu`, `log_theta`, `log_sigma` | `rec.py` |
| `SSAState` | `window`, `max_length`, `grouping`, `alpha`, `covariance`, `u`, `singular_values`, `mean`, `variance` | `rec.py` |
| `OUProcessState` | `observation`, `filtered`, `driver_df` | `univariate.py` |
| `TimeSeriesModelState` | `process`, `analyzer` | `univariate.py` |
| `BivariateTSModelState` | `p`, `s`, `stat`, `ps_stat` | `bivariate.py` |

Sources: [btgym/research/model_based/model/rec.py:12-16](), [btgym/research/model_based/model/rec.py:312-313](), [btgym/research/model_based/model/rec.py:452](), [btgym/research/model_based/model/rec.py:536-537](), [btgym/research/model_based/model/univariate.py:11](), [btgym/research/model_based/model/univariate.py:326](), [btgym/research/model_based/model/bivariate.py:10]()

---

## Strategy Layer

Three strategy classes in `btgym/research/model_based/strategy.py` implement pairs trading using two Backtrader data streams:

| Class | External State | Uses `BivariatePriceModel` |
|---|---|---|
| `PairSpreadStrategy_0` | Combined spread EMA features `[time_dim, 1, num_features*2]` | No |
| `PairSpreadStrategy_1` | Separate EMA features per asset `{'asset1', 'asset2'}` | No |
| `SSAStrategy_0` | SSA decomposition features `[time_dim, 1, num_features]` | Yes |

All three inherit from `BaseStrategy6` (in `btgym/research/strategy_gen_6/base.py`) and share the same virtual spread position management: `long_spread()`, `short_spread()`, `close_spread()`.

**Spread position** is a synthetic concept — it is the simultaneous long of one asset and short of the other, sized by `SpreadSizer` (from `btgym/research/strategy_gen_6/utils.py`), which balances order sizes by volatility ratio.

The `SSAStrategy_0` instantiates a `BivariatePriceModel` object at `__init__` and calls it during `get_external_state()` / `get_internal_state()` to embed model-derived features into the observation.

Sources: [btgym/research/model_based/strategy.py:16-593](), [btgym/research/model_based/strategy.py:782-948](), [btgym/research/strategy_gen_6/utils.py:50-129]()

---

## RL Training Framework

### OUpAAC

`OUpAAC` in `btgym/research/model_based/aac.py` subclasses `GuidedAAC` (see [Guided Policy Search](#7.2.1)). Its sole extension is the addition of OU parameter scalars (`ou_lambda`, `ou_sigma`, `ou_mu`) to TensorBoard episode summaries, which it reads from the runner.

Default configuration:
- `aac_lambda = 1.0`
- `guided_lambda = 0.0` (imitation term off by default)
- `runner_config` defaults to `OUpRunner`

Sources: [btgym/research/model_based/aac.py:10-113]()

### AMLDG

`AMLDG` implements a model-bias compensation training loop based on the MLDG objective (Da Li et al., 2018). It maintains two `OUpAAC` sub-trainers:

| Sub-trainer | Name | Data | Role |
|---|---|---|---|
| `actor_aac` | `actor` | Synthetic (mode 0) | Optimizes RL objective on model-generated trajectories |
| `critic_aac` | `critic` | Real (mode 1) | Corrects for model bias on real historical data |

**AMLDG Training Step Flow**

```mermaid
sequenceDiagram
    participant AMLDG
    participant actor_aac
    participant critic_aac
    participant GlobalPolicy as "Global Policy (parameter server)"

    AMLDG->>actor_aac: "sync_pi (global -> local actor)"
    AMLDG->>critic_aac: "sync_pi (global -> local critic)"
    AMLDG->>actor_aac: "get_data(mode=0, synthetic)"
    actor_aac-->>AMLDG: "actor_rollout"
    AMLDG->>actor_aac: "compute actor_grads"
    AMLDG->>critic_aac: "update_critic_op (apply actor_grads to critic)"
    AMLDG->>critic_aac: "get_data(mode=1, real)"
    critic_aac-->>AMLDG: "critic_rollout"
    AMLDG->>critic_aac: "compute critic_grads"
    AMLDG->>GlobalPolicy: "train_op: tau*actor_grads + (1-tau)*critic_grads"
```

The final gradient sent to the parameter server is a convex combination controlled by `tau`:

```
final_grad = tau * actor_grad + (1 - tau) * critic_grad
```

`TrainAMLDG` and `TestAMLDG` are convenience wrappers that fix `train_phase=True` and `train_phase=False` respectively.

Sources: [btgym/research/model_based/aac.py:115-530]()

---

## Utility Functions

`btgym/research/model_based/model/utils.py` provides standalone OU parameter estimation and helper functions:

| Function | Purpose |
|---|---|
| `ou_mle_estimator(data)` | Max. log-likelihood OU parameter estimation over batch of trajectories |
| `ou_lsr_estimator(data)` | Least-squares OU parameter estimation |
| `ou_variance(l, sigma)` | True OU stationary variance: `sigma² / (2*lambda)` |
| `ou_log_likelihood(mu, l, sigma, data)` | OU log-likelihood evaluation |
| `log_uniform(lo_hi, size)` | Log-uniform random sampling |
| `cov2corr(cov)` | Covariance matrix → correlation matrix |
| `log_stat2stat(log_mean, log_variance)` | Convert log-space statistics to original space |
| `multivariate_t_rvs(mean, cov, df, size)` | Multivariate Student-t random samples |
| `batch_covariance(x)` | Batched covariance estimation over 3D arrays |

Sources: [btgym/research/model_based/model/utils.py:1-256]()

---

## End-to-End Data Flow Summary

**From Real Prices to RL Training**

```mermaid
flowchart TD
    RealData["\"Real OHLC price pair [X1, X2]\""]
    LogTransform["np.log() in BivariatePriceModel"]
    ZscoreFit["Zscore.reset() / update()\n(stat: mean, variance of log prices)"]
    Decompose["BivariateTSModel.decompose()\nP = avg(norm_X1, norm_X2)\nS = diff(norm_X1, norm_X2)"]
    OUFit_P["OUEstimator.reset/update(P)\nfit mu, log_theta, log_sigma"]
    OUFit_S["OUEstimator.reset/update(S)\nfit mu, log_theta, log_sigma"]
    SSAFit_P["SSA.reset/update(P)\ncovariance -> SVD"]
    SSAFit_S["SSA.reset/update(S)\ncovariance -> SVD"]
    GetState["BivariateTSModel.get_state()\n-> BivariateTSModelState"]
    Generate["BivariatePriceModel.generate()\n-> synthetic [X1, X2] batch"]
    Actor["actor_aac: train on synthetic data"]
    Critic["critic_aac: train on real data"]
    GlobalUpdate["AMLDG: combined gradient -> GlobalPolicy"]

    RealData --> LogTransform
    LogTransform --> ZscoreFit
    LogTransform --> Decompose
    ZscoreFit --> Decompose
    Decompose --> OUFit_P
    Decompose --> OUFit_S
    Decompose --> SSAFit_P
    Decompose --> SSAFit_S
    OUFit_P --> GetState
    OUFit_S --> GetState
    SSAFit_P --> GetState
    SSAFit_S --> GetState
    GetState --> Generate
    Generate --> Actor
    RealData --> Critic
    Actor --> GlobalUpdate
    Critic --> GlobalUpdate
```

Sources: [btgym/research/model_based/model/bivariate.py:242-278](), [btgym/research/model_based/model/bivariate.py:496-571](), [btgym/research/model_based/aac.py:397-508]()

---

# Page: Stochastic Process Models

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

# Page: Model-Based Data Feeds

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

# Page: Model-Based Strategies and OUpAAC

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

# Page: Advanced Algorithm Research

# Advanced Algorithm Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/launcher/base.py](btgym/algorithms/launcher/base.py)
- [btgym/algorithms/policy/base.py](btgym/algorithms/policy/base.py)
- [btgym/algorithms/runner/base.py](btgym/algorithms/runner/base.py)
- [btgym/algorithms/runner/synchro.py](btgym/algorithms/runner/synchro.py)
- [btgym/algorithms/runner/threadrunner.py](btgym/algorithms/runner/threadrunner.py)
- [btgym/research/b_vae_a3c.py](btgym/research/b_vae_a3c.py)
- [btgym/research/gps/aac.py](btgym/research/gps/aac.py)
- [btgym/research/mldg/aac.py](btgym/research/mldg/aac.py)

</details>



This page covers the research-grade reinforcement learning algorithm extensions found in the `btgym/research/` package. These implementations go beyond the standard `BaseAAC` framework (see [BaseAAC Framework](#5.1)) by adding guided policy search, variational autoencoder integration, and meta-learning for domain generalization. The components here are experimental and intended as a research platform rather than production-ready tooling.

For details on individual algorithms, see:
- [Guided Policy Search (GuidedAAC)](#7.2.1)
- [Meta-Learning (AMLDG)](#7.2.2)

For the model-based research subsystem that uses `GuidedAAC` as a base, see [Model-Based Strategies and OUpAAC](#7.1.3).

---

## Overview

The research package contains three distinct algorithm families, each extending or wrapping `BaseAAC` in a different way:

| Class | File | Extends | Purpose |
|---|---|---|---|
| `GuidedAAC` | `btgym/research/gps/aac.py` | `BaseAAC` | Adds expert imitation loss |
| `VerboseGuidedAAC` | `btgym/research/gps/aac.py` | `GuidedAAC` | Adds extra visualisation summaries |
| `bVAENPolicy` | `btgym/research/b_vae_a3c.py` | `AacStackedRL2Policy` | Beta-VAE encoder + RL² context reset |
| `bVAENA3C` | `btgym/research/b_vae_a3c.py` | `BaseAAC` | AAC trainer with beta-VAE auxiliary loss |
| `SubAAC` | `btgym/research/mldg/aac.py` | `GuidedAAC` | Sub-trainer component for AMLDG |
| `AMLDG` | `btgym/research/mldg/aac.py` | *(wrapper)* | Asynchronous meta-learning for domain generalization |

Sources: [btgym/research/gps/aac.py:1-151](), [btgym/research/b_vae_a3c.py:1-549](), [btgym/research/mldg/aac.py:1-640]()

---

## Class Hierarchy

**Class inheritance and composition relationships among research algorithms:**

```mermaid
classDiagram
    class BaseAAC {
        +_make_loss()
        +process()
        +get_data()
    }
    class GuidedAAC {
        +expert_loss
        +aac_lambda
        +guided_lambda
        +guided_decay_steps
        +_make_loss()
    }
    class VerboseGuidedAAC {
        +runner_config VerboseSynchroRunner
    }
    class SubAAC {
        +trial_source_target_cycle
        +num_episodes_per_trial
        +get_sample_config()
        +process() stub
    }
    class bVAENA3C {
        +ae_loss
        +ae_alpha
        +ae_beta
    }
    class AMLDG {
        +train_aac SubAAC
        +test_aac SubAAC
        +fast_opt GradientDescentOptimizer
        +optimizer AdamOptimizer
        +_make_train_op()
        +process()
    }
    class AacStackedRL2Policy {
        +get_initial_features()
    }
    class bVAENPolicy {
        +encoder_class_ref beta_var_conv2d_autoencoder
        +lstm_2_init_period
        +on_vae_d_kl_ext
        +get_initial_features()
    }

    BaseAAC <|-- GuidedAAC
    GuidedAAC <|-- VerboseGuidedAAC
    GuidedAAC <|-- SubAAC
    BaseAAC <|-- bVAENA3C
    AacStackedRL2Policy <|-- bVAENPolicy
    AMLDG *-- SubAAC : "train_aac + test_aac"
```

Sources: [btgym/research/gps/aac.py:8-150](), [btgym/research/mldg/aac.py:12-44](), [btgym/research/mldg/aac.py:107-248](), [btgym/research/b_vae_a3c.py:14-548]()

---

## GuidedAAC: Guided Policy Search

`GuidedAAC` is located in [btgym/research/gps/aac.py:8-125]() and extends `BaseAAC` by adding an imitation loss term derived from expert action demonstrations. This is loosely inspired by the GPS (Guided Policy Search) approach.

### Loss Function

The combined loss is:

```
L = aac_lambda * L_a3c + guided_lambda * L_imitation
```

The `_make_loss()` method in [btgym/research/gps/aac.py:84-124]() calls `_make_base_loss()` to get the standard A3C loss, then applies the expert loss function (default: `guided_aac_loss_def_0_3`) computed over `on_logits` vs `expert_actions` tensors on the local policy network.

### Lambda Annealing

`guided_lambda` can be annealed to zero over `guided_decay_steps` steps using `tf.train.polynomial_decay`. This allows guided training to bootstrap learning early and then fade out, leaving the agent to learn from the RL signal alone. During test episodes, the guided lambda is forced to zero to prevent expert action information from leaking into evaluation.

[btgym/research/gps/aac.py:95-107]()

### Key Constructor Parameters

| Parameter | Type | Description |
|---|---|---|
| `expert_loss` | callable | Loss function computing imitation loss; default `guided_aac_loss_def_0_3` |
| `aac_lambda` | float | Weight for the standard A3C loss component |
| `guided_lambda` | float | Initial weight for the imitation loss component |
| `guided_decay_steps` | int or None | Steps over which `guided_lambda` decays to 0; no decay if None |
| `runner_config` | dict | Runner class and kwargs; defaults to `BaseSynchroRunner` |

### VerboseGuidedAAC

`VerboseGuidedAAC` [btgym/research/gps/aac.py:127-150]() swaps in `VerboseSynchroRunner` [btgym/algorithms/runner/synchro.py:652-765]() as the runner, which generates additional per-episode image summaries: action probability distributions, value function traces, and LSTM hidden state heatmaps (`lstm_1_h`, `lstm_2_h`).

Sources: [btgym/research/gps/aac.py:1-151]()

---

## bVAENA3C: Beta-VAE Augmented A3C

`bVAENA3C` and its paired policy `bVAENPolicy` are defined in [btgym/research/b_vae_a3c.py:14-549]().

### bVAENPolicy

`bVAENPolicy` replaces the standard convolutional feature extractor with a beta-Variational AutoEncoder (`beta_var_conv2d_autoencoder`), producing:
- Encoded state features fed into the two-layer LSTM
- Decoded state reconstruction `on_state_decoded_ext` for computing VAE reconstruction loss
- KL-divergence output `on_vae_d_kl_ext` for the beta-VAE regularisation term

Additionally, `bVAENPolicy` implements RL²-style RNN context management in its `get_initial_features()` method [btgym/research/b_vae_a3c.py:442-497]():

- **LSTM\_1** (lower) is always reset at episode boundaries.
- **LSTM\_2** (upper) is carried across episodes within the same trial, enabling the agent to accumulate trial-level context. It resets when:
  - A new trial starts (detected via `trial_num` in episode metadata)
  - The episode is a test episode (`metadata['type'] != 0`)
  - The `lstm_2_init_period` cycle counter elapses
  - No previous context is provided

### bVAENA3C Trainer

`bVAENA3C` [btgym/research/b_vae_a3c.py:500-548]() inherits from `BaseAAC` and augments the loss with VAE reconstruction terms after calling `super().__init__()`. The extra loss terms are computed inside the `local` variable scope:

```
total_loss = base_aac_loss + ae_alpha * L_reconstruction + ae_beta * L_KL
```

If `encode_internal_state=True`, a separate encoder and VAE loss are also added for the `internal` observation modality.

**Key Constructor Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `ae_loss` | `beta_vae_loss_def` | Callable producing VAE reconstruction + KL loss |
| `ae_alpha` | `1.0` | Reconstruction loss weight |
| `ae_beta` | `1.0` | KL divergence loss weight (beta in β-VAE) |

Sources: [btgym/research/b_vae_a3c.py:1-549]()

---

## AMLDG: Asynchronous Meta-Learning for Domain Generalization

`AMLDG` is defined in [btgym/research/mldg/aac.py:107-639]() and implements an asynchronous variant of the MLDG algorithm. It is a **wrapper class**, not a subclass of `BaseAAC`. It manages two `SubAAC` trainer instances that share global network parameters but operate on separate data streams.

### SubAAC

`SubAAC` [btgym/research/mldg/aac.py:12-104]() extends `GuidedAAC` with trial sampling logic. Its `get_sample_config()` method [btgym/research/mldg/aac.py:45-104]() manages a state machine controlling which trial domain (source or target) is sampled and when to request a new trial, based on `trial_source_target_cycle` and `num_episodes_per_trial` parameters.

| Parameter | Description |
|---|---|
| `trial_source_target_cycle` | `(N_source, N_target)` tuple: how many consecutive trials to draw from each domain |
| `num_episodes_per_trial` | Episodes to run before requesting a new trial |

The `process()` method is intentionally a stub; the meta-trainer `AMLDG` drives the training loop instead.

### AMLDG Structure

`AMLDG` requires exactly two environments. It instantiates:
- `train_aac` (`SubAAC`) bound to `env_list[0]` — the **meta-train** environment (source domain, train episodes)
- `test_aac` (`SubAAC`) bound to `env_list[1]` — the **meta-test** environment (target domain, test episodes)

Three distinct policy copies are involved:

| Symbol | Description |
|---|---|
| `pi` | Local meta-train policy (`train_aac.local_network`) |
| `pi_prime` | Local meta-test policy (`test_aac.local_network`) |
| `pi_global` | Shared global policy (`train_aac.network`) |

[btgym/research/mldg/aac.py:249-350]()

### AMLDG Training Operations

**AMLDG training flow for one process() call:**

```mermaid
sequenceDiagram
    participant PS as "GlobalNetwork(pi_global)"
    participant Train as "train_aac(pi)"
    participant Test as "test_aac(pi_prime)"
    participant Env1 as "MetaTrainEnv"
    participant Env2 as "MetaTestEnv"

    PS->>Train: "sync_pi: pi <- pi_global"
    PS->>Test: "sync_pi: pi_prime <- pi"
    Train->>Env1: "get_data(train_data_config)"
    Train->>Train: "process_data -> feed_dict"
    loop "until meta-test episode done"
        Train->>Test: "train_op: pi_prime <- fast_grad(pi, train_data)"
        Test->>Env2: "get_data(test_data_config)"
        Test->>PS: "meta_train_op: pi_global <- meta_grad(pi,pi_prime)"
        PS->>Train: "sync_pi: pi <- pi_global"
        Train->>Test: "sync_pi: pi_prime <- pi"
        Train->>Env1: "get_data(train_data_config)"
    end
```

Sources: [btgym/research/mldg/aac.py:249-350](), [btgym/research/mldg/aac.py:463-639]()

### Gradient Flow

The `_make_train_op()` method [btgym/research/mldg/aac.py:249-349]() defines three gradient-based operations:

| Op | Optimizer | What it updates | Source gradients |
|---|---|---|---|
| `train_op` | `fast_opt` (GD, `fast_opt_learn_rate`) | `pi_prime` params | Gradients of `train_aac.loss` w.r.t. `pi` vars |
| `meta_train_op` | `optimizer` (Adam, decaying `opt_learn_rate`) | `pi_global` params | Average of `pi.grads` and `pi_prime.grads` |
| `sync_pi` | assignment | `pi_prime` params | Copies from `pi` |

The meta-gradient sent to the parameter server is the elementwise average:

```
meta_g = (g_pi + g_pi_prime) / 2.0
```

[btgym/research/mldg/aac.py:293-303]()

### Data Integrity Checks

The `process()` method [btgym/research/mldg/aac.py:463-639]() includes explicit checks to catch data sampling logic faults:
- `assert_trial_type()` — verifies train data comes from source trials and test data from target trials
- `assert_same_trial()` — verifies both data streams come from the same trial (via `trial_num` checksum)
- `assert_episode_type()` — verifies train episodes have `type=0` and test episodes have `type=1`

These assertions log warnings rather than raising hard errors, since minor mismatches can occur at episode boundaries and can often be corrected by forcing a new episode.

[btgym/research/mldg/aac.py:401-461]()

---

## Runner Integration

All research trainers use `BaseSynchroRunner` from [btgym/algorithms/runner/synchro.py:12-563]() by default. `VerboseGuidedAAC` substitutes `VerboseSynchroRunner` [btgym/algorithms/runner/synchro.py:652-765]() for richer auxiliary summaries.

`AMLDG` starts two runners independently via `train_aac._start_runners()` and `test_aac._start_runners()`, one bound to master mode (`data_sample_config={'mode': 1}`) and one to slave mode (`data_sample_config={'mode': 0}`).

[btgym/research/mldg/aac.py:363-399]()

---

## Summary of Research Algorithm Variants

```mermaid
flowchart TD
    BaseAAC["BaseAAC\n(btgym/algorithms/aac.py)"]
    GuidedAAC["GuidedAAC\n(btgym/research/gps/aac.py)\n+ expert imitation loss\n+ guided_lambda annealing"]
    VerboseGuidedAAC["VerboseGuidedAAC\n(btgym/research/gps/aac.py)\n+ VerboseSynchroRunner"]
    SubAAC["SubAAC\n(btgym/research/mldg/aac.py)\n+ trial sampling state machine\n+ process() stub"]
    bVAENA3C["bVAENA3C\n(btgym/research/b_vae_a3c.py)\n+ beta-VAE reconstruction loss\n+ KL divergence loss"]
    AMLDG["AMLDG\n(btgym/research/mldg/aac.py)\n+ train_aac / test_aac pair\n+ fast local adaptation\n+ meta-gradient update"]

    BaseAAC --> GuidedAAC
    GuidedAAC --> VerboseGuidedAAC
    GuidedAAC --> SubAAC
    BaseAAC --> bVAENA3C
    SubAAC --> AMLDG
    SubAAC --> AMLDG
```

Sources: [btgym/research/gps/aac.py:1-151](), [btgym/research/mldg/aac.py:1-640](), [btgym/research/b_vae_a3c.py:500-549]()

---

# Page: Guided Policy Search (GuidedAAC)

# Guided Policy Search (GuidedAAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/math_utils.py](btgym/algorithms/math_utils.py)
- [btgym/algorithms/nn/ae.py](btgym/algorithms/nn/ae.py)
- [btgym/algorithms/nn/layers.py](btgym/algorithms/nn/layers.py)
- [btgym/algorithms/nn/losses.py](btgym/algorithms/nn/losses.py)
- [btgym/research/b_vae_a3c.py](btgym/research/b_vae_a3c.py)
- [btgym/research/gps/aac.py](btgym/research/gps/aac.py)
- [btgym/research/gps/policy.py](btgym/research/gps/policy.py)

</details>



## Purpose and Scope

This page covers the `GuidedAAC` family of algorithms in `btgym/research/gps/`, which extend the base actor-critic framework with an expert imitation (guided policy search) loss term. It also documents `GuidedPolicy_0_0`, the associated policy class, and `bVAENA3C` / `bVAENPolicy` from `btgym/research/b_vae_a3c.py`, which integrate a beta-variational autoencoder into the same architectural family.

For the base `BaseAAC` framework that `GuidedAAC` extends, see page [5.1](#5.1). For the `AacStackedRL2Policy` that `GuidedPolicy_0_0` wraps, see page [5.2](#5.2). For the `OUpAAC` extension used in model-based pair trading, see page [7.1.3](#7.1.3).

---

## Class Hierarchy

**Class hierarchy diagram: GuidedAAC and related classes**

```mermaid
classDiagram
    class BaseAAC {
        +_make_base_loss()
        +_make_loss()
    }
    class GuidedAAC {
        +expert_loss
        +aac_lambda
        +guided_lambda
        +guided_decay_steps
        +guided_lambda_decayed
        +train_guided_lambda
        +_make_loss()
    }
    class VerboseGuidedAAC {
        +runner_config: VerboseSynchroRunner
        +aux_render_modes
    }
    class AacStackedRL2Policy {
        +get_initial_features()
        +on_state_in
        +on_logits
    }
    class GuidedPolicy_0_0 {
        +expert_actions
        +conv_2d_layer_config
        +lstm_layers: (256, 256)
        +lstm_2_init_period: 50
        +linear_layer_ref: noisy_linear
    }
    class bVAENPolicy {
        +encoder_class_ref
        +encode_internal_state
        +on_vae_d_kl_ext
        +on_state_decoded_ext
        +get_initial_features()
    }
    class bVAENA3C {
        +ae_loss
        +ae_alpha
        +ae_beta
    }

    BaseAAC <|-- GuidedAAC
    GuidedAAC <|-- VerboseGuidedAAC
    AacStackedRL2Policy <|-- GuidedPolicy_0_0
    AacStackedRL2Policy <|-- bVAENPolicy
    BaseAAC <|-- bVAENA3C
```

Sources: [btgym/research/gps/aac.py:1-151](), [btgym/research/gps/policy.py:1-35](), [btgym/research/b_vae_a3c.py:1-549]()

---

## GuidedAAC

### Overview

`GuidedAAC` ([btgym/research/gps/aac.py:8-124]()) augments the standard A3C actor-critic loss with an expert imitation term. The combined loss is:

```
L_total = aac_lambda * L_a3c + train_guided_lambda * L_im
```

The approach is loosely inspired by guided policy search (Levine & Abbeel), where a per-episode oracle estimates a distribution over advised actions conditioned on external (price) observations, and the agent is trained to match it.

The expert does **not** supply full state-action trajectories. It provides an "advised" categorical distribution over actions derived from external state observations only.

### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `expert_loss` | callable | `guided_aac_loss_def_0_3` | Returns `(loss_tensor, summaries)` for the imitation term |
| `aac_lambda` | float | `1.0` | Weight on the base A3C loss |
| `guided_lambda` | float | `1.0` | Initial weight on the imitation loss |
| `guided_decay_steps` | int or None | `None` | Steps over which `guided_lambda` is annealed to zero; if `None`, no annealing |
| `runner_config` | dict | `BaseSynchroRunner` | Runner class and kwargs |
| `aux_render_modes` | tuple or None | `None` | Auxiliary render modes for the runner |
| `name` | str | `'GuidedA3C'` | TF name scope |

Sources: [btgym/research/gps/aac.py:35-82]()

### Loss Construction

The `_make_loss` method ([btgym/research/gps/aac.py:84-124]()) overrides the base class to:

1. Call `_make_base_loss()` to compute the standard AAC loss.
2. Build a decayed version of `guided_lambda` (see below).
3. Zero the guided lambda during test episodes to prevent leakage.
4. Call `self.expert_loss(pi_actions, expert_actions, ...)` to compute `L_im`.
5. Return `aac_lambda * L_a3c + guided_loss`.

The expert actions are fed from `self.local_network.expert_actions`, which is wired to the `'expert'` key of the policy's `on_state_in` dictionary in `GuidedPolicy_0_0`.

**Loss computation flow diagram**

```mermaid
flowchart TD
    A["_make_base_loss()"] --> B["aac_loss"]
    C["guided_lambda (init)"] --> D["polynomial_decay\n(power=1, to 0.0)"]
    D --> E["guided_lambda_decayed"]
    E --> F["* cast(train_phase, float32)"]
    F --> G["train_guided_lambda\n(0 during test)"]
    G --> H["expert_loss(\n  pi_actions=on_logits,\n  expert_actions=expert_actions\n)"]
    H --> I["guided_loss"]
    B --> J["aac_lambda * aac_loss + guided_loss"]
    I --> J
    J --> K["total loss"]
```

Sources: [btgym/research/gps/aac.py:84-124]()

### Lambda Annealing

When `guided_decay_steps` is set, `guided_lambda` is linearly annealed to zero using `tf.train.polynomial_decay` with `power=1`:

```
guided_lambda_decayed = polynomial_decay(
    guided_lambda,
    global_step + 1,
    guided_decay_steps,
    end_learning_rate=0.0,
    power=1,
    cycle=False
)
```

This is applied to `global_step`, so annealing is shared across all workers in a distributed setup. If `guided_decay_steps=None`, `guided_lambda_decayed` equals the initial `guided_lambda` constant for the entire run.

The final `train_guided_lambda` is then:

```
train_guided_lambda = guided_lambda_decayed * cast(local_network.train_phase, float32)
```

This ensures the guided loss is exactly zero during test-mode rollouts, preventing the expert signal from leaking into evaluation.

Sources: [btgym/research/gps/aac.py:95-115]()

### Imitation Loss Variants

Three loss callables are defined in `btgym/research/gps/loss.py` and imported in `aac.py`:

| Symbol | Notes |
|---|---|
| `guided_aac_loss_def_0_0` | First variant |
| `guided_aac_loss_def_0_1` | Second variant |
| `guided_aac_loss_def_0_3` | Default in `GuidedAAC.__init__` |

All three accept `(pi_actions, expert_actions, name, verbose, guided_lambda)` and return `(loss_tensor, summaries)`.

Sources: [btgym/research/gps/aac.py:4]()

---

## VerboseGuidedAAC

`VerboseGuidedAAC` ([btgym/research/gps/aac.py:127-150]()) is a thin wrapper around `GuidedAAC` that replaces the default `BaseSynchroRunner` with `VerboseSynchroRunner` and enables additional auxiliary render modes:

```
aux_render_modes = ('action_prob', 'value_fn', 'lstm_1_h', 'lstm_2_h')
```

It does not alter the loss function or network architecture. Use this class when extended TensorBoard visualizations of LSTM activations and action distributions are desired during development.

Sources: [btgym/research/gps/aac.py:127-150]()

---

## GuidedPolicy_0_0

`GuidedPolicy_0_0` ([btgym/research/gps/policy.py:6-34]()) is a configuration wrapper around `AacStackedRL2Policy` with fixed architectural defaults suited for the guided learning setup.

### Architecture Defaults

| Parameter | Value |
|---|---|
| `conv_2d_layer_config` | `((32,(3,1),(2,1)), (32,(3,1),(2,1)), (64,(3,1),(2,1)), (64,(3,1),(2,1)))` |
| `lstm_class_ref` | `tf.contrib.rnn.LayerNormBasicLSTMCell` |
| `lstm_layers` | `(256, 256)` |
| `lstm_2_init_period` | `50` |
| `linear_layer_ref` | `noisy_linear` |

The 1D-shaped convolution filters (`(3,1)` filter, `(2,1)` stride) are appropriate for time-series signals with a single spatial dimension.

### Expert Actions Binding

The critical line in `__init__` is:

```python
self.expert_actions = self.on_state_in['expert']
```

[btgym/research/gps/policy.py:33]()

This binds the `expert_actions` attribute to the `'expert'` key of the on-policy observation placeholder dictionary. `GuidedAAC._make_loss` reads `self.local_network.expert_actions` when constructing the imitation loss, so the environment must populate the `'expert'` key in its observation space for this policy to function correctly.

Sources: [btgym/research/gps/policy.py:1-35]()

---

## bVAENA3C and bVAENPolicy

These classes ([btgym/research/b_vae_a3c.py]()) form an independent research variant that adds a beta-VAE reconstruction objective to the standard AAC training loop. They are placed in `btgym/research/` and are not part of the `gps/` sub-package, but share the same design lineage.

### bVAENPolicy

`bVAENPolicy` ([btgym/research/b_vae_a3c.py:14-497]()) replaces the convolutional encoder of `AacStackedRL2Policy` with `beta_var_conv2d_autoencoder`. The network output includes:

| Attribute | Description |
|---|---|
| `on_state_decoded_ext` | Reconstructed external state from decoder |
| `on_vae_d_kl_ext` | Per-sample KL divergence from encoder |
| `on_state_decoded_int` | Reconstructed internal state (if `encode_internal_state=True`) |
| `on_vae_d_kl_int` | KL divergence for internal encoder |

The policy duplicates all encoder paths for `on_policy`, `off_policy`, and `rp` (reward prediction) streams, sharing weights via `reuse=True`.

#### RL² Context Management

`get_initial_features` ([btgym/research/b_vae_a3c.py:442-497]()) inherits from `AacStackedRL2Policy` the RL²-style selective LSTM reset:

- **LSTM-1** resets at every episode boundary.
- **LSTM-2** resets when: a new trial starts, it is a test episode, `lstm_2_init_period` episodes have elapsed since last reset, or no previous context exists.
- Otherwise, LSTM-2 carries its context forward across episodes within the same trial, enabling fast adaptation.

The episode metadata fields `trial_num` and `type` in the observation's `'metadata'` key drive this logic.

Sources: [btgym/research/b_vae_a3c.py:442-497]()

### bVAENA3C

`bVAENA3C` ([btgym/research/b_vae_a3c.py:500-548]()) wraps `BaseAAC` and appends a `beta_vae_loss_def` reconstruction term after the parent's `__init__` completes.

**Architecture flow diagram: bVAENA3C loss composition**

```mermaid
flowchart TD
    A["BaseAAC.__init__()"] --> B["self.loss (standard AAC loss)"]
    B --> C["+ on_vae_loss_ext\nbeta_vae_loss_def(\n  targets=on_state_in['external'],\n  logits=on_state_decoded_ext,\n  d_kl=on_vae_d_kl_ext\n)"]
    C --> D{"encode_internal_state?"}
    D -- "Yes" --> E["+ on_vae_loss_int\nbeta_vae_loss_def(\n  targets=on_state_in['internal'],\n  logits=on_state_decoded_int,\n  d_kl=on_vae_d_kl_int\n)"]
    D -- "No" --> F["final self.loss"]
    E --> F
    F --> G["tf.clip_by_global_norm(gradients, 40.0)"]
    G --> H["optimizer.apply_gradients()"]
    H --> I["self.train_op (overridden)"]
```

Sources: [btgym/research/b_vae_a3c.py:500-548]()

#### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `ae_loss` | callable | `beta_vae_loss_def` | VAE loss function |
| `ae_alpha` | float | `1.0` | Reconstruction loss weight |
| `ae_beta` | float | `1.0` | KL divergence loss weight |

After appending the VAE loss, `bVAENA3C` recomputes gradients with `tf.clip_by_global_norm(..., 40.0)` and rebuilds `self.train_op` and `self.model_summary_op` to include the new terms.

Sources: [btgym/research/b_vae_a3c.py:500-548]()

---

## Component Interaction Summary

**System wiring diagram: GuidedAAC training setup**

```mermaid
flowchart LR
    subgraph "Environment"
        ENV["BTgymEnv\n(obs includes 'expert' key)"]
    end
    subgraph "Runner"
        R["BaseSynchroRunner\nor VerboseSynchroRunner"]
    end
    subgraph "Policy: GuidedPolicy_0_0"
        P1["on_state_in['external']"]
        P2["on_state_in['expert']\n= expert_actions"]
        P3["on_logits"]
    end
    subgraph "GuidedAAC._make_loss"
        L1["_make_base_loss()\n-> aac_loss"]
        L2["expert_loss(\n  pi_actions=on_logits,\n  expert_actions=expert_actions,\n  guided_lambda=train_guided_lambda\n)"]
        L3["aac_lambda*aac_loss + guided_loss"]
    end
    ENV -->|"rollout"| R
    R -->|"on_policy batch"| P1
    R -->|"expert obs"| P2
    P3 --> L2
    P2 --> L2
    L1 --> L3
    L2 --> L3
```

Sources: [btgym/research/gps/aac.py:84-124](), [btgym/research/gps/policy.py:33](), [btgym/algorithms/runner/synchro.py]()

---

## Summary Table

| Class | File | Base Class | Key Addition |
|---|---|---|---|
| `GuidedAAC` | `btgym/research/gps/aac.py` | `BaseAAC` | Expert imitation loss with annealed `guided_lambda` |
| `VerboseGuidedAAC` | `btgym/research/gps/aac.py` | `GuidedAAC` | `VerboseSynchroRunner`, extra summaries |
| `GuidedPolicy_0_0` | `btgym/research/gps/policy.py` | `AacStackedRL2Policy` | Binds `expert_actions` to `on_state_in['expert']` |
| `bVAENPolicy` | `btgym/research/b_vae_a3c.py` | `AacStackedRL2Policy` | `beta_var_conv2d_autoencoder` encoder + VAE outputs |
| `bVAENA3C` | `btgym/research/b_vae_a3c.py` | `BaseAAC` | Adds `beta_vae_loss_def` reconstruction term |

---

# Page: Meta-Learning (AMLDG)

# Meta-Learning (AMLDG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/launcher/base.py](btgym/algorithms/launcher/base.py)
- [btgym/algorithms/policy/base.py](btgym/algorithms/policy/base.py)
- [btgym/algorithms/policy/meta.py](btgym/algorithms/policy/meta.py)
- [btgym/algorithms/runner/base.py](btgym/algorithms/runner/base.py)
- [btgym/algorithms/runner/synchro.py](btgym/algorithms/runner/synchro.py)
- [btgym/algorithms/runner/threadrunner.py](btgym/algorithms/runner/threadrunner.py)
- [btgym/datafeed/casual.py](btgym/datafeed/casual.py)
- [btgym/datafeed/test_casual_data.py](btgym/datafeed/test_casual_data.py)
- [btgym/research/casual/__init__.py](btgym/research/casual/__init__.py)
- [btgym/research/casual/aac.py](btgym/research/casual/aac.py)
- [btgym/research/encoder_test/aac.py](btgym/research/encoder_test/aac.py)
- [btgym/research/encoder_test/networks.py](btgym/research/encoder_test/networks.py)
- [btgym/research/mldg/aac.py](btgym/research/mldg/aac.py)
- [examples/multi_discrete_setup_intro.ipynb](examples/multi_discrete_setup_intro.ipynb)
- [examples/portfolio_setup_BETA.ipynb](examples/portfolio_setup_BETA.ipynb)

</details>



## Purpose and Scope

This page documents the **AMLDG** (Asynchronous Meta-Learning for Domain Generalization) algorithm implemented in `btgym/research/mldg/aac.py`. It covers the `SubAAC` and `AMLDG` classes, how they coordinate two environment streams to perform meta-train/meta-test gradient updates, the `trial_source_target_cycle` sampling logic, and the `MetaSubPolicy` component for cross-worker hyperparameter adaptation.

AMLDG is implemented on top of `GuidedAAC`. For documentation of `GuidedAAC` and its guided loss, see [7.2.1](#7.2.1). For the base `BaseAAC` framework, see [5.1](#5.1). For the `BaseSynchroRunner` that collects rollouts, see [5.3](#5.3).

---

## Conceptual Overview

AMLDG is an asynchronous adaptation of the MLDG algorithm (Da Li et al., "Learning to Generalize: Meta-Learning for Domain Generalization"). The goal is to learn a policy that quickly adapts to new market domains (trials) after a single episode of exposure — one-shot adaptation.

The key idea: for each meta-step, the algorithm:

1. Collects a **meta-train rollout** from a source (training) episode using the current local policy `pi`.
2. Adapts `pi` into a "fast-adapted" policy `pi_prime` using a single gradient descent step on the meta-train loss.
3. Collects a **meta-test rollout** from a test episode using the adapted `pi_prime`.
4. Computes a **meta-gradient** as the average of gradients from both streams, and sends it to the global parameter server.

This encourages the policy to reach a parameter initialization point that is rapidly adaptable.

**Papers referenced in the implementation:**

- Da Li et al., "Learning to Generalize: Meta-Learning for Domain Generalization" — https://arxiv.org/abs/1710.03463
- Maruan Al-Shedivat et al., "Continuous Adaptation via Meta-Learning in Nonstationary and Competitive Environments" — https://arxiv.org/abs/1710.03641

Sources: [btgym/research/mldg/aac.py:107-126]()

---

## Component Architecture

**AMLDG class hierarchy and composition:**

```mermaid
classDiagram
    class "GuidedAAC" {
        +process(sess)
        +get_data()
        +process_data()
        +process_summary()
        +local_network
        +network
        +loss
        +sync_pi
    }
    class "SubAAC" {
        +num_source_trials
        +num_target_trials
        +num_episodes_per_trial
        +current_trial_mode
        +current_source_trial
        +current_target_trial
        +current_episode
        +get_sample_config(mode)
        +process() [no-op]
    }
    class "AMLDG" {
        +train_aac SubAAC
        +test_aac SubAAC
        +fast_opt GradientDescentOptimizer
        +optimizer AdamOptimizer
        +train_op
        +meta_train_op
        +grads
        +_make_train_op()
        +process(sess)
        +start(sess, summary_writer)
        +assert_trial_type()
        +assert_same_trial()
        +assert_episode_type()
    }
    class "AMLDG_2" {
        [FAILED - do not use]
    }
    GuidedAAC <|-- SubAAC
    AMLDG *-- "train_aac" SubAAC
    AMLDG *-- "test_aac" SubAAC
    AMLDG <|-- AMLDG_2
```

Sources: [btgym/research/mldg/aac.py:12-648]()

---

## SubAAC: Lower-Level Trainer

`SubAAC` extends `GuidedAAC` and is instantiated twice within `AMLDG` — once for the meta-train stream and once for the meta-test stream. Its `process()` method is intentionally a no-op; the outer `AMLDG` controls training logic.

[btgym/research/mldg/aac.py:12-104]()

### Trial Sampling State Machine

`SubAAC.get_sample_config(mode)` manages a stateful counter to cycle between **source** (training domain) and **target** (test domain) trials.

| Parameter | Meaning |
|---|---|
| `trial_source_target_cycle` | Tuple `(num_source, num_target)` — how many of each trial type to run before switching |
| `num_episodes_per_trial` | Episodes sampled from each trial before requesting a new one (default: 1 = one-shot) |
| `mode=1` | Master runner — updates counters, decides trial type |
| `mode=0` | Slave runner — always requests a new trial (`new_trial=1`) |

**Sampling state transitions (mode=1):**

```mermaid
stateDiagram-v2
    [*] --> "source_mode"
    "source_mode" --> "target_mode" : "current_source_trial >= num_source_trials"
    "target_mode" --> "source_mode" : "current_target_trial >= num_target_trials"
    "source_mode" --> "source_mode" : "increment current_source_trial"
    "target_mode" --> "target_mode" : "increment current_target_trial"
```

The resulting `sample_config` dict is compatible with `btgym.datafeed.base.EnvResetConfig` and contains:

```python
{
    'episode_config': {'get_new': True, 'sample_type': int(not mode), ...},
    'trial_config':   {'get_new': new_trial, 'sample_type': current_trial_mode, ...}
}
```

Sources: [btgym/research/mldg/aac.py:45-104]()

---

## AMLDG: Meta-Trainer

### Constructor

`AMLDG.__init__()` requires exactly **two** environment instances in `env`:

```
env[0]   → train_aac  (master runner, mode=1, samples source episodes)
env[-1]  → test_aac   (slave runner,  mode=0, samples test  episodes)
```

Both `SubAAC` instances share global step and episode counters, routed through `train_aac`:

[btgym/research/mldg/aac.py:126-247]()

| AMLDG Parameter | Role |
|---|---|
| `opt_learn_rate` | Meta-optimizer (Adam) learning rate — decays over training |
| `fast_opt_learn_rate` | Fast inner-adaptation optimizer (SGD) learning rate — constant |
| `trial_source_target_cycle` | Passed to both `SubAAC` instances |
| `num_episodes_per_trial` | One-shot by default (`1`) |
| `aac_lambda` | Loss weight for AAC component |
| `guided_lambda` | Loss weight for guided imitation component |

---

### Gradient Flow: `_make_train_op()`

This method wires three policy network references and constructs all training operations.

**Policy network roles:**

| Variable | Network | Description |
|---|---|---|
| `pi` | `train_aac.local_network` | Local meta-train policy |
| `pi_prime` | `test_aac.local_network` | Local meta-test / adapted policy |
| `pi_global` | `train_aac.network` | Global parameter server policy |

**Sync operations defined:**

| Operation | Direction | When Used |
|---|---|---|
| `test_aac.sync_pi` | `pi_global → pi_prime` | Initialization and after each rollout |
| `train_aac.sync_pi` | `pi_global → pi` | After meta-gradient applied |
| `train_aac.sync_pi_local` | `pi_prime → pi` | (defined, used internally) |

**Training operations:**

```mermaid
flowchart TD
    subgraph "inner adaptation"
        A["train_data loss\n(pi.grads)"] -->|"apply via fast_opt SGD"| B["pi_prime parameters"]
    end
    subgraph "meta-optimisation"
        C["pi.grads"] --> E["meta_grads = mean(pi.grads, pi_prime.grads)"]
        D["pi_prime.grads\n(from test_data loss)"] --> E
        E -->|"apply via optimizer Adam"| F["pi_global parameters"]
    end
    B -->|"collect test rollout"| D
```

Sources: [btgym/research/mldg/aac.py:249-349]()

**Fast adaptation optimizer:**

```python
self.fast_opt = tf.train.GradientDescentOptimizer(self.fast_opt_learn_rate)
self.train_op = self.fast_opt.apply_gradients(train_grads_and_vars)  # pi.grads -> pi_prime
```

**Meta-optimisation optimizer:**

```python
self.learn_rate_decayed = tf.train.polynomial_decay(self.opt_learn_rate, ...)
self.optimizer = tf.train.AdamOptimizer(self.learn_rate_decayed, epsilon=1e-5)
self.meta_train_op = self.optimizer.apply_gradients(meta_grads_and_vars)  # meta_grads -> pi_global
```

Both gradient sets are clipped with `tf.clip_by_global_norm(..., 40.0)`.

Sources: [btgym/research/mldg/aac.py:281-347]()

---

### `process(sess)`: Main Training Loop

A single call to `process()` runs one complete meta-test episode. The loop structure:

```mermaid
sequenceDiagram
    participant "AMLDG.process()"
    participant "train_aac"
    participant "test_aac"
    participant "pi_global"

    "AMLDG.process()" ->> "pi_global": "sync_pi: pi_global → pi"
    "AMLDG.process()" ->> "pi_global": "sync_pi: pi_global → pi_prime"
    "AMLDG.process()" ->> "train_aac": "get_sample_config(mode=1) [trial counters updated]"
    "AMLDG.process()" ->> "test_aac":  "get_sample_config(mode=0)"
    "AMLDG.process()" ->> "train_aac": "get_data(train_data_config, force_new_episode=True)"
    "AMLDG.process()" ->> "train_aac": "process_data → feed_dict"

    loop "until meta-test episode terminal"
        "AMLDG.process()" ->> "AMLDG.process()": "sess.run(train_op): pi.grads → pi_prime"
        "AMLDG.process()" ->> "test_aac":  "get_data(test_data_config)"

        alt "is_target == False (source trial)"
            "AMLDG.process()" ->> "test_aac": "process_data → feed_dict update"
            "AMLDG.process()" ->> "pi_global": "sess.run(meta_train_op): meta_grads → pi_global"
            "AMLDG.process()" ->> "pi_global": "sync_pi: pi_global → pi"
        else "is_target == True (target trial)"
            "AMLDG.process()" ->> "AMLDG.process()": "no meta-gradient update (evaluation only)"
        end

        "AMLDG.process()" ->> "AMLDG.process()": "sync_pi: pi → pi_prime"
        "AMLDG.process()" ->> "train_aac": "get_data(train_data_config) [same trial]"
    end
```

**Key data consistency enforcement:** after collecting the initial rollouts, the master trial config has `get_new` set to `0` to prevent the master runner from drifting to a new trial mid-episode:

```python
train_data_config['trial_config']['get_new'] = 0
```

Sources: [btgym/research/mldg/aac.py:463-638]()

---

### Data Integrity Assertions

`AMLDG` performs three runtime assertions on episode metadata to detect data sampling logic faults and prevent information leakage:

| Method | Check |
|---|---|
| `assert_trial_type(data, type)` | Verifies `metadata['trial_type']` matches expected domain |
| `assert_same_trial(train_data, test_data)` | Verifies both streams have same `trial_num` checksum |
| `assert_episode_type(data, type)` | Verifies `metadata['type']` matches expected episode type |

Failures issue logged warnings rather than raising exceptions, allowing training to continue while flagging likely bugs.

Sources: [btgym/research/mldg/aac.py:401-461]()

---

### Episode Type Contract

The two data streams must satisfy this episode type contract at all times during `process()`:

| Stream | Runner Mode | Trial type | Episode type |
|---|---|---|---|
| `train_aac` (meta-train) | master (`mode=1`) | source or target | `type=0` (train episode) |
| `test_aac` (meta-test) | slave (`mode=0`) | same as train_aac | `type=1` (test episode) |

This is enforced by the `sample_type` field in the episode config:

```python
episode_config = dict(
    get_new=True,
    sample_type=int(not mode),  # mode=1 → sample_type=0 (train), mode=0 → sample_type=1 (test)
    ...
)
```

Sources: [btgym/research/mldg/aac.py:88-104]()

---

## MetaSubPolicy

`MetaSubPolicy` in `btgym/algorithms/policy/meta.py` is a separate, independent component for **cross-worker hyperparameter adaptation**. It is not part of the AMLDG gradient flow.

[btgym/algorithms/policy/meta.py:7-128]()

### Purpose

`MetaSubPolicy` is hosted inside a behavioral policy instance and maintains a running statistic (e.g., episode reward) averaged across all workers. It then uses a small network to decide whether to take another training step.

### Interface

| Method | Description |
|---|---|
| `__init__(task, num_host_policies, learn_rate)` | Allocates TF variables for cluster-wide averages |
| `update(input_stat)` | Incremental update of running average for this worker's slot |
| `act()` | Sample from Bernoulli distribution — returns bool "take another step?" |
| `reset()` | Resets cluster average slot to zero |

**Internal TF variables:**

- `cluster_averages_slot`: shape `[2, num_host_policies]` — row 0 is iteration count, row 1 is running average
- `next_step_prob`: output of a two-layer dense network applied over cluster averages
- `distribution`: `tf.distributions.Bernoulli(probs=reduce_max(next_step_prob))`

**Integration via `CasualMetaPolicy`:**

`CasualMetaPolicy` extends `CasualConvPolicy_0_0` and attaches a `MetaSubPolicy` instance, adding it to the `var_list` so it is checkpointed with the policy:

```python
class CasualMetaPolicy(CasualConvPolicy_0_0):
    def __init__(self, task=None, cluster_spec=None, **kwargs):
        super().__init__(**kwargs)
        if task is not None and cluster_spec is not None:
            self.meta = MetaSubPolicy(
                task=task,
                num_host_policies=len(cluster_spec['worker']),
                learn_rate=1e-3
            )
            self.var_list += self.meta.var_list
```

Sources: [btgym/algorithms/policy/meta.py:7-148]()

---

## Configuration Summary

The following table summarizes the complete constructor parameters for `AMLDG`:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `list` | required | Pair of BTgym environments: `[train_env, test_env]` |
| `task` | `int` | required | Worker task index |
| `aac_class_ref` | `class` | `SubAAC` | Sub-trainer class to instantiate |
| `opt_learn_rate` | `float` | `1e-4` | Meta-optimizer (Adam) learning rate |
| `fast_opt_learn_rate` | `float` | `1e-3` | Fast inner adaptation (SGD) learning rate |
| `opt_end_learn_rate` | `float` | `None` | Final LR after decay; defaults to `opt_learn_rate` |
| `opt_decay_steps` | `int` | `None` | LR decay horizon; defaults to `opt_max_env_steps` |
| `opt_max_env_steps` | `int` | `10**7` | Total training steps |
| `aac_lambda` | `float` | `1.0` | Weight on AAC loss component |
| `guided_lambda` | `float` | `1.0` | Weight on guided imitation loss component |
| `rollout_length` | `int` | `20` | Steps per rollout |
| `trial_source_target_cycle` | `tuple` | `(1, 0)` | `(num_source, num_target)` trial cycle |
| `num_episodes_per_trial` | `int` | `1` | Episodes before requesting new trial |

Sources: [btgym/research/mldg/aac.py:126-178]()

---

## Relationship to Other Components

```mermaid
flowchart LR
    subgraph "btgym/research/mldg/aac.py"
        subAAC["SubAAC\n(extends GuidedAAC)"]
        AMLDG["AMLDG\n(wrapper)"]
        AMLDG2["AMLDG_2\n[FAILED]"]
    end
    subgraph "btgym/research/gps/aac.py"
        GuidedAAC["GuidedAAC"]
    end
    subgraph "btgym/algorithms"
        BaseAAC["BaseAAC"]
        BaseSynchroRunner["BaseSynchroRunner"]
    end
    subgraph "btgym/algorithms/policy/meta.py"
        MetaSubPolicy["MetaSubPolicy"]
        CasualMetaPolicy["CasualMetaPolicy"]
    end
    subgraph "btgym/datafeed/casual.py"
        BTgymCasualDataDomain["BTgymCasualDataDomain"]
    end

    BaseAAC --> GuidedAAC
    GuidedAAC --> subAAC
    AMLDG -- "contains two" --> subAAC
    AMLDG -- "extends" --> AMLDG2
    BaseSynchroRunner -- "used by" --> subAAC
    MetaSubPolicy -- "composed into" --> CasualMetaPolicy
    BTgymCasualDataDomain -- "provides trial sampling for" --> AMLDG
```

Sources: [btgym/research/mldg/aac.py:1-10](), [btgym/algorithms/policy/meta.py:131-148]()