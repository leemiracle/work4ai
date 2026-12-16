# Page: PettingZoo Overview

# PettingZoo Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [pettingzoo/__init__.py](pettingzoo/__init__.py)
- [pettingzoo/utils/__init__.py](pettingzoo/utils/__init__.py)
- [setup.py](setup.py)

</details>



PettingZoo is a Python library for conducting research in multi-agent reinforcement learning (MARL), functioning as a multi-agent counterpart to [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) [README.md:7-7](). It provides a standardized API and registration system for managing cooperative, competitive, and mixed-sum multi-agent environments [docs/index.md:65-75]().

For detailed installation instructions for environment families, see [Installation Guide](#1.1). For quick start guides on running simulation loops, see [Basic Usage](#1.2), and for internal registry mechanisms, see [Environment Registry and make()](#1.3).

## System Architecture & Core Concepts

PettingZoo decouples environment specification from execution via registration modules and two foundational environment interface classes: `AECEnv` and `ParallelEnv` [pettingzoo/__init__.py:5-14](). 

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 --> sub1

    A["Environment Initialization"] --> B["pettingzoo.make"]
    B --> C["pettingzoo.env_registry.registration.aec_registry"]
    B --> D["pettingzoo.env_registry.registration.parallel_registry"]
    
    C --> E["pettingzoo.utils.env.AECEnv"]
    D --> F["pettingzoo.utils.env.ParallelEnv"]

    E --> G["Sequential Agent Cycle Loop"]
    F --> H["Parallel Simultaneous Step Loop"]
```
*Figure 1: Architecture mapping high-level MARL concepts to entrypoints (`make`), registries (`aec_registry`, `parallel_registry`), and core classes (`AECEnv`, `ParallelEnv`).*

Sources: [pettingzoo/__init__.py:5-14](), [README.md:40-70]()

## Installation Guide (1.1)

PettingZoo supports modular installation groups corresponding to different environment families (such as `atari`, `classic`, `butterfly`, `sisl`, and `testing`) [README.md:20-27](). Because certain environment dependencies have complex native library requirements, users can install specific subsets or the entire collection via pip extras [README.md:20-28]().

For detailed instructions on dependency management, platform compatibility, and troubleshooting, see [Installation Guide](#1.1).

Sources: [README.md:20-28](), [docs/content/basic_usage.md:6-15]()

## Basic Usage (1.2)

Environments are instantiated using `make()` and iterated through either sequential agent loops (`agent_iter()` and `last()`) or parallel dictionaries [README.md:42-57](), [docs/api/parallel.md:27-36]().

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 --> sub1

    A["Environment Setup"] --> B["pettingzoo.make()"]
    B --> C["Reset Environment"] --> D["env.reset()"]
    D --> E["Iterate Agents"] --> F["env.agent_iter()"]
    F --> G["Fetch Agent State & Reward"] --> H["env.last()"]
    H --> I["Submit Action"] --> J["env.step()"]
```
*Figure 2: Basic interaction workflow linking high-level execution steps to methods like `env.reset()`, `env.agent_iter()`, `env.last()`, and `env.step()`.*

For complete code examples, configuration parameters, and action masking integration, see [Basic Usage](#1.2).

Sources: [README.md:42-57](), [docs/content/basic_usage.md:16-144]()

## Environment Registry and make()

Environment specs and module mappings are managed by the registry package located in `pettingzoo.env_registry.registration` [pettingzoo/__init__.py:5-13](). Functions such as `register()`, `spec()`, and `pprint_registry` allow dynamic registration of custom or third-party environments into `aec_registry` and `parallel_registry` [pettingzoo/__init__.py:5-13](), [docs/content/basic_usage.md:34-51]().

For detailed mechanics of environment lookup, versioning suffixes, and registry inspection, see [Environment Registry and make()](#1.3).

Sources: [pettingzoo/__init__.py:5-13](), [docs/content/basic_usage.md:34-51]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [pettingzoo/__init__.py](pettingzoo/__init__.py)
- [pettingzoo/test/state_test.py](pettingzoo/test/state_test.py)
- [pettingzoo/utils/__init__.py](pettingzoo/utils/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides detailed technical instructions for installing PettingZoo and its optional dependency groups (`atari`, `classic`, `butterfly`, `sisl`, `testing`) for different environment families.

## Purpose and Scope

The installation module configuration is anchored by `pyproject.toml` [pyproject.toml:1-66]() and package initialization logic in `pettingzoo/__init__.py` [pettingzoo/__init__.py:1-36](). This guide details how to set up the core Python environment, select appropriate optional dependency groups, handle platform-specific compilation tools (such as SWIG and CMake), and verify installation integrity using built-in test suites [pettingzoo/test/state_test.py:1-181]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    PT["pyproject.toml"] -->|Defines| OD["Optional Dependencies"]
    PZ["pettingzoo/__init__.py"] -->|Initializes| Reg["env_registry"]
    
    subsystem["System & Natural Language Space"]
    NL_Base["Base Library Installation"] --> PT
    NL_Groups["Environment Families (Atari, Classic, Butterfly, SISL)"] --> OD
    
    NL_Base -.-> PZ
```
Sources: [pyproject.toml:1-66](), [pettingzoo/__init__.py:1-36](), [README.md:20-28]()

## System Requirements

PettingZoo supports Python versions `>= 3.10` and `< 3.15` as declared in the package metadata [pyproject.toml:11](). Official support and maintenance target Linux and macOS platforms, while Windows execution is unofficial and may require manual compilation of dependencies like `box2d` or `multi_agent_ale_py` [README.md:28]().

| Parameter | Supported Range / Value |
|-----------|-------------------------|
| Python Version | `>= 3.10, < 3.15` [pyproject.toml:11]() |
| Core Dependencies | `numpy >= 1.21.0`, `gymnasium >= 1.0.0`, `typing-extensions >= 4.4.0` [pyproject.toml:27-31]() |
| Operating Systems | Linux, macOS (Official); Windows (Unofficial) [README.md:28]() |

Sources: [pyproject.toml:11-31](), [README.md:28]()

## Basic Installation

To install the core PettingZoo library without family-specific environment dependencies, run the standard pip installation command [README.md:22]():

```bash
pip install pettingzoo
```

The core library provisions the base interfaces (`AECEnv`, `ParallelEnv`) and registry machinery (`pettingzoo.env_registry.registration`) [pettingzoo/__init__.py:5-14]().

```mermaid
graph LR
    User["User Shell"] -->|pip install pettingzoo| CorePkg["pettingzoo package"]
    CorePkg --> Init["pettingzoo/__init__.py"]
    Init --> Reg["env_registry.registration"]
    Init --> BaseEnv["pettingzoo.utils.env (AECEnv, ParallelEnv)"]
```
Sources: [README.md:22](), [pettingzoo/__init__.py:5-14]()

## Optional Dependency Groups

PettingZoo partitions environment families into optional dependency groups defined under `[project.optional-dependencies]` in `pyproject.toml` [pyproject.toml:34-65](). Users can install individual groups or install all families simultaneously.

```mermaid
classDiagram
    class pyproject_toml {
        +atari: multi_agent_ale_py, pygame-ce
        +classic: chess, rlcard, pygame-ce, shimmy, open_spiel
        +butterfly: pygame-ce, pymunk
        +sisl: pygame-ce, pymunk, scipy, box2d
        +testing: pytest, AutoROM, pre-commit
        +all: atari, classic, butterfly, sisl, other
    }
    class OptionalDependencyGroups {
        +Install individual family
        +Install complete suite
    }
    pyproject_toml --> OptionalDependencyGroups
```
Sources: [pyproject.toml:34-65]()

### Installing Individual Environment Families

You can install specific dependency bundles using pip extra specifiers [README.md:25-27]():

```bash
# Atari environments (ALE and pygame-ce)
pip install 'pettingzoo[atari]'

# Classic board and card games (chess, rlcard, shimmy, open_spiel)
pip install 'pettingzoo[classic]'

# Butterfly graphical cooperative environments (pymunk physics)
pip install 'pettingzoo[butterfly]'

# SISL environments (Box2D physics and scipy)
pip install 'pettingzoo[sisl]'
```

The exact package requirements per group correspond to the configuration keys in `pyproject.toml`:
- **atari**: `multi_agent_ale_py>=0.1.11`, `pygame-ce>=2.3.0` [pyproject.toml:36]()
- **classic**: `chess>=1.9.4`, `rlcard>=1.0.5`, `pygame-ce>=2.3.0`, `shimmy>=1.2.0`, `open_spiel>=1.6.15` (Python `>= 3.11`) [pyproject.toml:37-43]()
- **butterfly**: `pygame-ce>=2.3.0`, `pymunk>=6.2.0` [pyproject.toml:44]()
- **sisl**: `pygame-ce>=2.3.0`, `pymunk>=6.2.0`, `scipy>=1.4.1`, `box2d==2.3.10` (Python `< 3.14`) or `box2d-py`, `swig` (Python `>= 3.14`) [pyproject.toml:45-52]()
- **testing**: `pynput>=1.7.6`, `pytest>=8.0.0`, `AutoROM>=0.6.1`, `pytest-cov`, `pytest-xdist`, `pre-commit`, `pytest-markdown-docs` [pyproject.toml:54-62]()

Sources: [README.md:25-27](), [pyproject.toml:34-65]()

### Installing All Dependencies

To install all environment families and utility extras (`other`), use the `all` extra group [README.md:26]():

```bash
pip install 'pettingzoo[all]'
```

This maps to `pettingzoo[atari, classic, butterfly, sisl, other]` in `pyproject.toml` [pyproject.toml:63-65]().

Sources: [README.md:26](), [pyproject.toml:63-65]()

## Platform-Specific Instructions

Certain dependencies (such as `swig` for Box2D or `cmake` for Arcade Learning Environment bindings) require native system packages.

- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo apt install cmake swig zlib1g-dev
  ```
- **macOS**:
  ```bash
  brew install cmake swig
  ```
- **Atari ROM Setup**:
  To initialize Atari ROMs required by `multi_agent_ale_py`:
  ```bash
  pip install AutoROM
  AutoROM -v
  ```

Sources: [README.md:28](), [pyproject.toml:34-65]()

## Verification and Testing

To verify that the installation is complete and functional, you can run a sample agent loop or execute the test suite (`pytest`) [README.md:51-57](), [pettingzoo/test/state_test.py:1-181]().

```python
from pettingzoo.butterfly import pistonball_v6

# Initialize environment instance
env = pistonball_v6.env()
env.reset()

# Step through agent iteration
for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    action = None if termination or truncation else env.action_space(agent).sample()
    env.step(action)
```

For comprehensive validation of environment compliance and state spaces, run pytest [pettingzoo/test/state_test.py:60-181]():

```bash
pytest -v
```

Sources: [README.md:51-57](), [pettingzoo/test/state_test.py:60-181]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/code_examples/aec_rps.py](docs/code_examples/aec_rps.py)
- [docs/code_examples/aec_rps_usage.py](docs/code_examples/aec_rps_usage.py)
- [docs/code_examples/parallel_rps.py](docs/code_examples/parallel_rps.py)
- [docs/code_examples/parallel_rps_usage.py](docs/code_examples/parallel_rps_usage.py)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [test/agents_done_test.py](test/agents_done_test.py)

</details>



This page serves as a quick start guide for PettingZoo, explaining how to install the library, initialize environments using `pettingzoo.make`, and interact with them using both the Agent Environment Cycle (AEC) and Parallel APIs. It details key functions like `agent_iter()` and `last()`, environment loops, and configuration options.

Sources: [docs/content/basic_usage.md:1-11](), [docs/index.md:74-97]()

---

## Installation

PettingZoo can be installed via pip:

```bash
pip install pettingzoo
```

To install optional dependency groups corresponding to different environment families:

```bash
pip install 'pettingzoo[atari]'
pip install 'pettingzoo[butterfly]'
pip install 'pettingzoo[classic]'
pip install 'pettingzoo[sisl]'
pip install 'pettingzoo[all]'
```

PettingZoo officially supports Python 3.10, 3.11, 3.12, 3.13, and 3.14 on Linux and macOS.

Sources: [docs/content/basic_usage.md:6-15]()

---

## Initializing Environments

Environments are initialized using the `pettingzoo.make()` function, passing either `"aec"` or `"parallel"` as the API mode along with the namespaced environment ID.

```python
from pettingzoo import make

# Initialize an AEC environment
env = make("aec", "butterfly/pistonball-v6")

# Initialize a Parallel environment
penv = make("parallel", "butterfly/pistonball-v6")
```

Environments accept keyword arguments for configuration at creation time:

```python
env = make(
    "aec",
    "butterfly/cooperative_pong-v6",
    ball_speed=18,
    left_paddle_speed=25,
    right_paddle_speed=25,
    cake_paddle=True,
    max_cycles=900,
    bounce_randomness=False,
)
```

You can check parallel registry support using `parallel_registry`:

```python
from pettingzoo import parallel_registry

"classic/chess-v6" in parallel_registry  # False — AEC-only
"butterfly/pistonball-v6" in parallel_registry  # True
```

Sources: [docs/content/basic_usage.md:16-41](), [docs/content/basic_usage.md:53-68]()

---

## Core API Architecture & Interaction Loops

PettingZoo provides two primary interaction paradigms: sequential turn-based execution (AEC API) and simultaneous multi-agent execution (Parallel API).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Make["pettingzoo.make()"]
        AECEnv["pettingzoo.AECEnv"]
        ParallelEnv["pettingzoo.ParallelEnv"]
        AgentIter["env.agent_iter()"]
        Last["env.last()"]
        StepAEC["env.step()"]
        StepPar["parallel_env.step()"]
    end

    subgraph "NaturalLanguageSpace"
        AEC["Agent Environment Cycle API"]
        Par["Parallel API"]
    end

    AEC --> AECEnv
    Par --> ParallelEnv
    Make --> AECEnv
    Make --> ParallelEnv
    AECEnv --> AgentIter
    AgentIter --> Last
    Last --> StepAEC
    ParallelEnv --> StepPar
```

Sources: [docs/api/aec.md:8-14](), [docs/api/parallel.md:8-15]()

### AEC API Loop (`agent_iter()` and `last()`)

In the AEC model, agents act sequentially. The loop utilizes `env.agent_iter()` to iterate through active agents and `env.last()` to fetch observations, rewards, terminations, truncations, and info for the currently selected agent.

```python
from pettingzoo import make

env = make("aec", "butterfly/cooperative_pong-v6", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    else:
        # Insert your policy here
        action = env.action_space(agent).sample()

    env.step(action)
env.close()
```

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Reset["env.reset()"]
        AgentIter["env.agent_iter()"]
        Last["env.last()"]
        Action["env.action_space(agent).sample()"]
        Step["env.step(action)"]
    end

    Reset --> AgentIter
    AgentIter --> Last
    Last -->|Terminated/Truncated| ActionNull["action = None"]
    Last -->|Active| Action
    ActionNull --> Step
    Action --> Step
    Step -->|Episode Running| AgentIter
```

Sources: [docs/content/basic_usage.md:78-95](), [docs/api/aec.md:22-42]()

### Parallel API Loop

In the Parallel API, all active agents act simultaneously in each step. The environment expects a dictionary mapping agent names to actions.

```python
from pettingzoo import make

parallel_env = make("parallel", "butterfly/pistonball-v6", render_mode="human")
observations, infos = parallel_env.reset(seed=42)

while parallel_env.agents:
    actions = {
        agent: parallel_env.action_space(agent).sample()
        for agent in parallel_env.agents
    }
    observations, rewards, terminations, truncations, infos = parallel_env.step(actions)
parallel_env.close()
```

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ResetPar["parallel_env.reset()"]
        CheckAgents["while parallel_env.agents"]
        SampleActions["action_space(agent).sample()"]
        StepPar["parallel_env.step(actions)"]
    end

    ResetPar --> CheckAgents
    CheckAgents -->|Agents Exist| SampleActions
    SampleActions --> StepPar
    StepPar --> CheckAgents
```

Sources: [docs/api/parallel.md:20-36]()

---

## Key Methods and Attributes

### AEC Core Attributes and Methods
- `agent_selection`: Attribute pointing to the currently active agent.
- `agents`: List of names of currently active agents.
- `num_agents`: Integer count of active agents.
- `last(observe=True)`: Returns `(observation, reward, termination, truncation, info)` for `agent_selection`.
- `observe(agent)`: Computes and returns the observation for a given agent.
- `step(action)`: Executes action for `agent_selection` and advances the internal state.

Sources: [docs/content/basic_usage.md:107-144]()

---

## Advanced Usage Patterns

### Action Masking
Classic environments often provide invalid action masks within observations or info dicts:

```python
env = make("aec", "classic/chess-v6", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    if termination or truncation:
        action = None
    else:
        mask = observation.get("action_mask", info.get("action_mask"))
        action = env.action_space(agent).sample(mask)
    env.step(action)
env.close()
```

Sources: [docs/api/aec.md:44-80]()

---

# Page: Environment Registry and make()

# Environment Registry and make()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pettingzoo/__init__.py](pettingzoo/__init__.py)
- [pettingzoo/env_registry/__init__.py](pettingzoo/env_registry/__init__.py)
- [pettingzoo/env_registry/exceptions.py](pettingzoo/env_registry/exceptions.py)
- [pettingzoo/env_registry/helpers.py](pettingzoo/env_registry/helpers.py)
- [pettingzoo/env_registry/registration.py](pettingzoo/env_registry/registration.py)
- [pettingzoo/env_registry/spec.py](pettingzoo/env_registry/spec.py)
- [pettingzoo/env_registry/types.py](pettingzoo/env_registry/types.py)
- [pettingzoo/sisl/all_modules.py](pettingzoo/sisl/all_modules.py)
- [pettingzoo/sisl/pursuit/manual_policy.py](pettingzoo/sisl/pursuit/manual_policy.py)
- [pettingzoo/sisl/pursuit/test_pursuit.py](pettingzoo/sisl/pursuit/test_pursuit.py)
- [pettingzoo/sisl/pursuit/utils/two_d_maps.py](pettingzoo/sisl/pursuit/utils/two_d_maps.py)
- [pettingzoo/sisl/pursuit_v6.py](pettingzoo/sisl/pursuit_v6.py)
- [pettingzoo/utils/__init__.py](pettingzoo/utils/__init__.py)
- [pettingzoo/utils/all_modules.py](pettingzoo/utils/all_modules.py)
- [setup.py](setup.py)
- [test/test_registry.py](test/test_registry.py)

</details>



This page documents the internal architecture of PettingZoo's environment registry system, explaining how environments are registered, stored, looked up, and instantiated via `pettingzoo.make()`, `register()`, `spec()`, and `pprint_registry`. It covers the `pettingzoo.env_registry` package, the distinction between `aec_registry` and `parallel_registry`, environment ID normalization, version resolution, and module listings (`all_modules.py`).

---

## 1. Registry Architecture and `EnvSpec`

PettingZoo manages built-in and custom environments using registry dictionaries inspired by Gymnasium. Environments are tracked in two separate registries depending on their API support: `aec_registry` for Agent Environment Cycle environments and `parallel_registry` for Parallel environments [pettingzoo/__init__.py:5-13]().

Each registered environment is represented by an immutable `EnvSpec` dataclass instance stored under its canonical ID [pettingzoo/env_registry/spec.py:25-36]().

```mermaid
graph TD
    A["User Environment ID (e.g. classic/rps-v2)"] --> B["_normalize_env_id"]
    B --> C["_parse_env_id"]
    C --> D["EnvSpec (frozen=True, slots=True)"]
    D --> E["aec_registry or parallel_registry"]

    style A fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space for Environment Registration*

Sources: `pettingzoo/__init__.py:5-13`, `pettingzoo/env_registry/spec.py:25-45`

The `EnvSpec` class defines the following attributes and methods:
* `id`: The normalized environment identifier string [pettingzoo/env_registry/spec.py:29]()
* `entry_point`: A callable or a string path (`module:attribute`) pointing to the environment constructor [pettingzoo/env_registry/spec.py:30]()
* `kwargs`: Default keyword arguments passed to the environment upon creation [pettingzoo/env_registry/spec.py:31]()
* `max_cycles`: Optional maximum cycle limit for the environment [pettingzoo/env_registry/spec.py:32]()
* `namespace`, `name`, `version`: Extracted automatically during `__post_init__` [pettingzoo/env_registry/spec.py:34-44]()
* `make(**kwargs)`: Merges default and runtime keyword arguments, loads the entry point via `_load_env_creator`, and instantiates the environment [pettingzoo/env_registry/spec.py:46-52]()

---

## 2. Environment ID Parsing and Version Normalization

Environment identifiers follow the format `[namespace/]EnvName-vN` or `[namespace/]EnvName_vN` [pettingzoo/env_registry/spec.py:56-60](). PettingZoo supports legacy underscore version suffixes (e.g. `butterfly/pistonball_v6`) and automatically normalizes them to Gymnasium-style hyphenated suffixes (`butterfly/pistonball-v6`) [pettingzoo/env_registry/spec.py:16-22]().

Normalization is handled by `_normalize_env_id()` using regular expressions:
```python
UNDERSCORE_NORMALIZATION = re.compile(r"_v(?=\d+$)")
```
[pettingzoo/env_registry/spec.py:16-22]()

When `_parse_env_id(env_id)` is invoked, it uses `ENV_ID_PARSING` to extract the namespace, base name, and version integer [pettingzoo/env_registry/spec.py:13-15]():
```python
ENV_ID_PARSING = re.compile(
    r"^(?:(?P<namespace>[\w.-]+)\/)?(?P<name>[\w:.-]+?)(?:-v(?P<version>\d+))?$"
)
```

Sources: `pettingzoo/env_registry/spec.py:13-74`

---

## 3. Built-in Environment Registration (`pettingzoo.env_registry`)

Importing `pettingzoo.env_registry` executes the package initialization script, which automatically populates `aec_registry` and conditionally populates `parallel_registry` for all built-in environment families: Atari, Butterfly, Classic, and SISL [pettingzoo/env_registry/__init__.py:1-122]().

For each environment, `register()` is called for the AEC API (`entry_point="{_module}:env"`). To determine whether a parallel API entry point exists without eagerly importing heavy dependencies (such as Atari ROMs or Pygame), `_maybe_register_parallel()` inspects the source code file using regex checks for `parallel_env` [pettingzoo/env_registry/__init__.py:28-40]():

```mermaid
graph TD
    A["pettingzoo.env_registry package init"] --> B["Iterate Atari/Butterfly/Classic/SISL"]
    B --> C["register(aec, env_id, entry_point)"]
    B --> D["_maybe_register_parallel"]
    D --> E["_module_source reads python file text"]
    E --> F{"Regex search for parallel_env"}
    F -- "Found" --> G["register(parallel, env_id, entry_point)"]
    F -- "Not Found" --> H["Skip parallel registration"]

    style A fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
```
*Diagram 2: Code Entity Space Data Flow for Built-in Registry Population*

Sources: `pettingzoo/env_registry/__init__.py:1-122`

---

## 4. Lookup and Version Resolution (`find_spec`)

When looking up an environment spec via `spec(api_type, env_id)` or `make(api_type, env_id, ...)`, PettingZoo uses `find_spec()` in `pettingzoo/env_registry/helpers.py` [pettingzoo/env_registry/helpers.py:13-54]().

The lookup strategy follows these rules:
1. **Exact Match**: If the normalized `env_id` exists directly in the target registry (`aec_registry` or `parallel_registry`), its `EnvSpec` is returned immediately [pettingzoo/env_registry/helpers.py:15-17]().
2. **Unversioned Resolution**: If no version is specified (e.g., `"classic/rps"`), `_find_highest_version()` searches the registry for all specs matching the namespace and base name, and returns the spec with the highest integer version [pettingzoo/env_registry/helpers.py:41-45, 67-80]().
3. **Error Handling**: If an explicit version cannot be found, a `VersionNotFound` exception is raised [pettingzoo/env_registry/helpers.py:21-28](). If the namespace does not exist, a `NamespaceNotFound` is raised [pettingzoo/env_registry/helpers.py:29-35](). Otherwise, a `NameNotFound` exception lists available environments [pettingzoo/env_registry/helpers.py:36-39, 51-54]().

Sources: `pettingzoo/env_registry/helpers.py:1-81`, `test/test_registry.py:132-170`

---

## 5. Instantiation via `make()`

The top-level `pettingzoo.make()` function acts as the primary user entry point for creating environment instances. It accepts an API type (`"aec"` or `"parallel"`), an environment identifier, and optional keyword arguments.

```python
def make(api_type: str, env_id: str, **kwargs: Any) -> AECEnv | ParallelEnv:
    registry = aec_registry if api_type == "aec" else parallel_registry
    env_spec = find_spec(registry, env_id)
    return env_spec.make(**kwargs)
```
[pettingzoo/env_registry/registration.py]()

The instantiation data flow proceeds as follows:
1. Selects either `aec_registry` or `parallel_registry` based on `api_type`.
2. Resolves `env_id` to an `EnvSpec` using `find_spec()`.
3. Invokes `EnvSpec.make(**kwargs)`, which merges spec-level `kwargs` with runtime arguments [pettingzoo/env_registry/spec.py:46-52]().
4. Resolves the `entry_point` string (e.g. `"pettingzoo.butterfly.pistonball.pistonball:env"`) into a callable constructor via `_load_env_creator()` using `importlib.import_module()` and `getattr()` [pettingzoo/env_registry/spec.py:76-94]().
5. Instantiates and returns the environment object.

Sources: `pettingzoo/env_registry/spec.py:46-94`, `pettingzoo/env_registry/helpers.py:13-54`

---

## 6. Registry Inspection and Module Consistency (`all_modules.py`)

PettingZoo provides inspection utilities to inspect registered environments:
* `pprint_registry()`: Pretty-prints all currently registered environments across registries [pettingzoo/__init__.py:5-13]().

Additionally, `pettingzoo/utils/all_modules.py` aggregates environment definitions from all subpackages (`atari`, `butterfly`, `classic`, `sisl`) and performs an assertion check at import time to ensure that every declared environment module is correctly registered in `aec_registry` [pettingzoo/utils/all_modules.py:1-30]():

```python
_declared_ids = {_normalize_env_id(env_id) for env_id in all_environments}
_missing_aec = _declared_ids - set(aec_registry.keys())
assert not _missing_aec, (
    f"Environments missing from AEC registry: {sorted(_missing_aec)}"
)
```
[pettingzoo/utils/all_modules.py:25-30]()

Sources: `pettingzoo/utils/all_modules.py:1-30`, `pettingzoo/__init__.py:5-13`

---

# Page: Core API Architecture

# Core API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)

</details>



This page provides a high-level overview of the core API architecture in PettingZoo, focusing on the two fundamental environment types—Agent Environment Cycle (AEC) and Parallel—and how they interact through conversion utilities. For installation instructions, see [Installation Guide](#1.1). For basic usage examples, see [Basic Usage](#1.2).

## Overview of Core API Design

PettingZoo's core architecture revolves around two primary API patterns for multi-agent reinforcement learning (MARL) environments:
1. **Agent Environment Cycle (AEC)** — For sequential turn-based environments.
2. **Parallel** — For simultaneous-action environments.

These two environment types form the foundation upon which all PettingZoo environments are built, providing standardized interfaces for agent interactions and extending through robust wrapper hierarchies.

```mermaid
classDiagram
    class "AECEnv[AgentID, ObsType, ActionType]" {
        +agents: list[AgentID]
        +possible_agents: list[AgentID]
        +agent_selection: AgentID
        +rewards: dict[AgentID, float]
        +terminations: dict[AgentID, bool]
        +truncations: dict[AgentID, bool]
        +reset(seed, options) None
        +step(action) None
        +observe(agent) ObsType|None
        +last() tuple
        +agent_iter() AECIterable
    }
    
    class "ParallelEnv[AgentID, ObsType, ActionType]" {
        +agents: list[AgentID]
        +possible_agents: list[AgentID]
        +reset(seed, options) tuple
        +step(actions) tuple
        +render() Any
        +close() None
    }
    
    class "BaseWrapper" {
        -env: AECEnv
        +__getattr__(name) Any
        +unwrapped AECEnv
    }
    
    class "BaseParallelWrapper" {
        -env: ParallelEnv
        +__getattr__(name) Any
        +unwrapped ParallelEnv
    }
    
    "BaseWrapper" --|> "AECEnv[AgentID, ObsType, ActionType]"
    "BaseParallelWrapper" --|> "ParallelEnv[AgentID, ObsType, ActionType]"
```

Sources: [pettingzoo/utils/env.py:27-255](), [pettingzoo/utils/env.py:281-395](), [pettingzoo/utils/wrappers/base.py:11-57](), [pettingzoo/utils/wrappers/base_parallel.py:9-53]()

## 2.1. AEC (Agent Environment Cycle) API

The AEC (Agent Environment Cycle) API models environments sequentially where agents take turns acting. This design allows PettingZoo to represent any general multi-agent problem, including turn-based games, variable agent counts, and asymmetric information. 

For detailed information on `AECEnv` methods, `agent_selection`, dead steps, handling terminations/truncations, and cumulative rewards, see [AEC (Agent Environment Cycle) API](#2.1).

Sources: [pettingzoo/utils/env.py:27-193]()

## 2.2. Parallel API

The Parallel API provides an interface where all agents act simultaneously in each step. This model corresponds to Partially Observable Stochastic Games (POSGs) and is frequently preferred by algorithms that process multi-agent trajectories in vector or tensor form.

For a detailed explanation of `ParallelEnv`, simultaneous stepping, dict-based observations/rewards, and agent lifecycles, see [Parallel API](#2.2).

Sources: [pettingzoo/utils/env.py:281-395]()

## 2.3. Converting Between APIs

PettingZoo provides utility functions and wrappers to convert between AEC and Parallel environments, allowing users to select the most appropriate execution model for their algorithms.

For detailed usage and explanations of `aec_to_parallel`, `parallel_to_aec`, `turn_based_aec_to_parallel`, and when to use each, see [Converting Between APIs](#2.3).

```mermaid
graph TD
    subgraph "Conversion Functions"
        A2P["aec_to_parallel(aec_env)"]
        P2A["parallel_to_aec(par_env)"]
        T2P["turn_based_aec_to_parallel(aec_env)"]
    end
    
    subgraph "Wrapper Classes"
        A2PW["aec_to_parallel_wrapper"]
        P2AW["parallel_to_aec_wrapper"]
        T2PW["turn_based_aec_to_parallel_wrapper"]
        OEW["OrderEnforcingWrapper"]
    end
    
    A2P -- "Uses" --> A2PW
    P2A -- "Uses" --> P2AW
    P2A -- "Wraps with" --> OEW
    T2P -- "Uses" --> T2PW
    
    A2PW -- "Checks" --> META["metadata['is_parallelizable']"]
```

Sources: [pettingzoo/utils/conversions.py:44-75](), [pettingzoo/utils/conversions.py:105-233]()

---

# Page: AEC (Agent Environment Cycle) API

# AEC (Agent Environment Cycle) API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)

</details>



## Purpose and Scope
This page provides a detailed technical explanation of the **Agent Environment Cycle (AEC)** API, the foundational sequential turn-based interface for multi-agent reinforcement learning in PettingZoo [docs/api/aec.md:7-11](). It covers the `AECEnv` base class implementation, agent selection mechanics, dead steps, termination and truncation handling, cumulative reward aggregation, action masking, conversion utilities, and wrapper architectures [pettingzoo/utils/env.py:27-254]().

Sources: [docs/api/aec.md:7-11](), [pettingzoo/utils/env.py:27-254]()

---

## Core Concepts

The AEC API models environments as turn-based systems where exactly one agent acts at a time [docs/api/aec.md:85-95](). This sequential design avoids race conditions inherent in simultaneous multi-agent setups and supports variable agent counts, complex turn orders, and asymmetric observations [docs/api/aec.md:86-104]().

### Natural Language to Code Entity Space: AEC Execution Flow

The diagram below bridges the conceptual agent environment cycle to the exact code entities and methods defined in `pettingzoo.utils.env.AECEnv`.

Title: "AEC Execution Flow and Code Entities"

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Reset Environment"] --> B["Select Current Agent"]
        B --> C["Inspect Agent Observation & Rewards"]
        C --> D["Choose Action"]
        D --> E["Execute Environment Step"]
    end

    subgraph CodeEntitySpace["Code Entity Space (`pettingzoo/utils/env.py`)"]
        AA["`AECEnv.reset(seed, options)`"] --> BB["`AECEnv.agent_iter()` / `agent_selection`"]
        BB --> CC["`AECEnv.last(observe=True)`"]
        CC --> DD["`env.action_space(agent).sample()`"]
        DD --> EE["`AECEnv.step(action)`"]
        EE --> BB
    end

    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
    E -.-> EE
```

Sources: [docs/api/aec.md:22-42](), [pettingzoo/utils/env.py:27-191]()

---

## `AECEnv` Class Architecture

The `AECEnv` class (Generic over `AgentID`, `ObsType`, and `ActionType`) defines the core abstract interface for all AEC environments [pettingzoo/utils/env.py:27-75]().

### Class Diagram: `AECEnv` and Methods

Title: "AECEnv Class Structure"

```mermaid
classDiagram
    class AECEnv {
        +dict metadata
        +list possible_agents
        +list agents
        +dict observation_spaces
        +dict action_spaces
        +dict terminations
        +dict truncations
        +dict rewards
        +dict _cumulative_rewards
        +dict infos
        +AgentID agent_selection
        +__init__()
        +step(action) -> None
        +reset(seed, options) -> None
        +observe(agent) -> ObsType
        +render() -> varied
        +state() -> np.ndarray
        +close() -> None
        +observation_space(agent) -> Space
        +action_space(agent) -> Space
        +agent_iter(max_iter) -> AECIterable
        +last(observe) -> tuple
        +_deads_step_first() -> AgentID
        +_was_dead_step(action) -> None
        +_clear_rewards() -> None
        +_accumulate_rewards() -> None
    }
```

Sources: [pettingzoo/utils/env.py:29-191]()

---

## Agent Lifecycle, Dead Steps, and Cumulative Rewards

### Agent Lifecycle States
In an AEC environment, agents transition through active, terminated, truncated, and removed states:

1. **Active**: The agent is present in `env.agents` and can take actions when selected.
2. **Terminated / Truncated**: An agent reaches a terminal condition (`terminations[agent] = True`) or times out (`truncations[agent] = True`).
3. **Dead Step**: Per PettingZoo convention, a terminated or truncated agent remains listed in `env.agents` until it takes its final vacuous step with `action = None` (handled internally via `_was_dead_step`). Once this final step occurs, the agent is removed from `env.agents` [pettingzoo/utils/env.py:40-47]().

### Cumulative Rewards
Unlike instantaneous rewards stored in `env.rewards` after each step, reinforcement learning algorithms typically require cumulative episode returns. `AECEnv` maintains an internal `_cumulative_rewards` dictionary that accumulates instantaneous rewards via `_accumulate_rewards()` [pettingzoo/utils/env.py:173-180]().

Sources: [pettingzoo/utils/env.py:40-47](), [pettingzoo/utils/env.py:173-180]()

---

## Environment Interaction Flow

The standard pattern for interacting with an AEC environment relies on `agent_iter()` and `last()` [docs/content/basic_usage.md:74-106]().

```python
from pettingzoo import make

env = make("aec", "classic/rps-v2", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    else:
        action = env.action_space(agent).sample()

    env.step(action)
env.close()
```

Sources: [docs/api/aec.md:26-42](), [docs/content/basic_usage.md:78-95]()

---

## Action Masking

Many AEC environments provide valid action masks to prevent illegal moves [docs/api/aec.md:44-70](). Masks can be located inside the `observation` dictionary or the `info` dictionary [docs/api/aec.md:61-66]().

```python
if isinstance(observation, dict) and "action_mask" in observation:
    mask = observation["action_mask"]
elif "action_mask" in info:
    mask = info["action_mask"]
else:
    mask = None
action = env.action_space(agent).sample(mask)
```

Sources: [docs/api/aec.md:44-70](), [pettingzoo/utils/wrappers/terminate_illegal.py:53-64]()

---

## Converting Between AEC and Parallel APIs

PettingZoo provides conversion helpers in `pettingzoo.utils.conversions` to map between AEC environments and `ParallelEnv` instances [pettingzoo/utils/conversions.py:46-75]().

```mermaid
flowchart LR
    A["`AECEnv`"] -->|"aec_to_parallel(aec_env)"| B["`ParallelEnv`"]
    B -->|"parallel_to_aec(par_env)"| A
```

- `aec_to_parallel()`: Converts an AEC environment to a parallel environment (requires `is_parallelizable=True` in metadata) [pettingzoo/utils/conversions.py:46-59](), [pettingzoo/utils/conversions.py:108-115]().
- `parallel_to_aec()`: Converts a parallel environment to an AEC environment wrapped with an `OrderEnforcingWrapper` [pettingzoo/utils/conversions.py:62-74]().

Sources: [pettingzoo/utils/conversions.py:46-75](), [pettingzoo/utils/conversions.py:108-115]()

---

## Wrappers

AEC environments can be wrapped using classes inheriting from `BaseWrapper` [pettingzoo/utils/wrappers/base.py:12-16]() to enforce ordering, handle illegal moves, or clip observations/actions [docs/api/aec.md:13]().

| Wrapper Class | Module Path | Purpose |
|----------------|-------------|---------|
| `OrderEnforcingWrapper` | `pettingzoo.utils.wrappers` | Ensures `reset()` is called before stepping/observing and validates operation ordering [pettingzoo/utils/wrappers/order_enforcing.py:20-30]() |
| `TerminateIllegalWrapper` | `pettingzoo.utils.wrappers` | Terminates episodes when an illegal action (violating action mask) is taken [pettingzoo/utils/wrappers/terminate_illegal.py:12-17]() |
| `CaptureStdoutWrapper` | `pettingzoo.utils.wrappers` | Captures terminal output to provide an `ansi` render mode [pettingzoo/utils/wrappers/capture_stdout.py:8-10]() |

Sources: [pettingzoo/utils/wrappers/base.py:12-16](), [pettingzoo/utils/wrappers/order_enforcing.py:20-30](), [pettingzoo/utils/wrappers/terminate_illegal.py:12-17](), [pettingzoo/utils/wrappers/capture_stdout.py:8-10]()

---

# Page: Parallel API

# Parallel API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)

</details>



The purpose and scope of this page is to provide a detailed explanation of the `ParallelEnv` architecture, simultaneous agent stepping, dictionary-based observation and reward structures, agent lifecycle management, conversion utilities between AEC and Parallel APIs, and wrapper support within PettingZoo.

Sources: [docs/api/parallel.md:6-13]()

## Core Concepts

The Parallel API in PettingZoo is designed for multi-agent environments where all active agents take actions simultaneously during each timestep. This model maps directly to *Partially Observable Stochastic Games* (POSGs), contrasting with the sequential turn-based model of the [AEC (Agent Environment Cycle) API](../api/aec.md). 

In a parallel environment:
- All agents submit their actions concurrently via a dictionary keyed by agent identifiers.
- The environment processes all actions simultaneously and returns collections of observations, rewards, terminations, truncations, and information dictionaries for all agents.
- The episode progresses synchronously across timesteps until no agents remain active in `env.agents`.

### Parallel Execution Control Flow

Title: "Parallel Environment Execution Control Flow"
```mermaid
graph TD
    subgraph "Natural Language Space: Execution Loop"
        A["Initialize Environment"] --> B["Reset Environment\nParallelEnv.reset()"]
        B --> C["Get Initial Observations & Infos"]
        C --> D["Agents Select Actions Concurrently"]
        D --> E["Execute Simultaneous Step\nParallelEnv.step(actions)"]
        E --> F["Retrieve Observations, Rewards, Terminations, Truncations, Infos"]
        F --> G{"Are Any Agents\nRemaining in env.agents?"}
        G -->|"Yes"| D
        G -->|"No"| H["Terminate / Close Environment\nParallelEnv.close()"]
    end
```
Sources: [docs/api/parallel.md:22-35](), [pettingzoo/utils/wrappers/base_parallel.py:24-39]()

### Comparison with AEC API

Title: "API Comparison and Code Entities"
```mermaid
graph LR
    subgraph "Model Families"
        AEC["AECEnv\nSequential Turn-Based"] -->|"One agent acts"| AECC["agent_iter() & last()"]
        PAR["ParallelEnv\nSimultaneous POSG"] -->|"All agents act"| PARC["step(actions) dict"]
    end
    
    subgraph "Conversion Code Entities"
        CONV["pettingzoo.utils.conversions"]
        AEC <-->|"aec_to_parallel()\nparallel_to_aec()"| PAR
    end
```
Sources: [pettingzoo/utils/conversions.py:46-75](), [docs/api/parallel.md:8-12]()

## ParallelEnv Interface

The base class `ParallelEnv` defines the required interface for all parallel environments in PettingZoo. Subclasses must implement the core methods and attributes governing agent interactions.

### Key Attributes and Methods

Title: "ParallelEnv Class Structure"
```mermaid
classDiagram
    class ParallelEnv {
        +list[AgentID] agents
        +list[AgentID] possible_agents
        +int num_agents
        +int max_num_agents
        +reset(seed, options) tuple[dict, dict]
        +step(actions) tuple[dict, dict, dict, dict, dict]
        +render() varies
        +close() None
        +state() np.ndarray
        +observation_space(agent) Space
        +action_space(agent) Space
    }
```
Sources: [docs/api/parallel.md:38-89](), [pettingzoo/utils/wrappers/base_parallel.py:12-64]()

1. **`reset(seed=None, options=None)`**: Resets the environment to an initial state. It initializes `self.agents` to a copy of `self.possible_agents` (or a subset depending on environment rules) and returns a tuple containing:
   - Observations dictionary (`dict[AgentID, ObsType]`)
   - Info dictionary (`dict[AgentID, dict[str, Any]]`)
2. **`step(actions)`**: Accepts a dictionary of actions (`dict[AgentID, ActionType]`) for active agents. It executes all actions simultaneously and returns a 5-tuple:
   - `observations`: `dict[AgentID, ObsType]`
   - `rewards`: `dict[AgentID, float]`
   - `terminations`: `dict[AgentID, bool]`
   - `truncations`: `dict[AgentID, bool]`
   - `infos`: `dict[AgentID, dict[str, Any]]`
3. **`observation_space(agent)` & `action_space(agent)`**: Return the Gymnasium `Space` object corresponding to the given agent ID. These spaces must remain static throughout the environment's lifecycle.
4. **`render()`**: Visualizes the environment state based on `render_mode`.
5. **`close()`**: Releases underlying resources, windows, or subprocesses.
6. **`state()`**: Returns a global state array representing the joint view of the environment, useful for Centralized Training with Decentralized Execution (CTDE) algorithms.

Sources: [docs/api/parallel.md:38-89](), [pettingzoo/utils/wrappers/base_parallel.py:12-64]()

## Agent Lifecycle and Termination

In `ParallelEnv`, the agent lifecycle is managed via the `agents` and `possible_agents` attributes:
- `possible_agents`: The complete, fixed list of all agent identifiers that may ever appear in the environment. This attribute does not change during play or resetting.
- `agents`: The list of currently active agents in the environment. When an agent reaches a terminal or truncated state (`terminations[agent] == True` or `truncations[agent] == True`), it is removed from `self.agents` by the environment implementation during `step()`.
- The episode terminates when `self.agents` becomes empty (`while parallel_env.agents:`).

Sources: [docs/api/parallel.md:28-35](), [docs/api/parallel.md:57-67]()

## Converting Between APIs

PettingZoo provides conversion functions in `pettingzoo.utils` to bridge AEC environments and Parallel environments:

- **`aec_to_parallel(aec_env)`**: Wraps an AEC environment into a `ParallelEnv` interface using `aec_to_parallel_wrapper`. The source AEC environment must have `metadata["is_parallelizable"] = True`.
- **`parallel_to_aec(par_env)`**: Wraps a `ParallelEnv` into an `AECEnv` interface using `parallel_to_aec_wrapper` combined with an `OrderEnforcingWrapper`.

Sources: [pettingzoo/utils/conversions.py:46-75](), [pettingzoo/utils/conversions.py:104-118]()

## Wrapper Support

Parallel environments can be wrapped using classes inheriting from `BaseParallelWrapper` [pettingzoo/utils/wrappers/base_parallel.py:12](). Wrappers such as `MultiEpisodeParallelEnv` enable multi-episode rollouts and transformations of parallel observations, rewards, and actions.

Sources: [pettingzoo/utils/wrappers/base_parallel.py:12-64]()

---

# Page: Converting Between APIs

# Converting Between APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)
- [test/turn_based_conversion_test.py](test/turn_based_conversion_test.py)

</details>



## Purpose and Scope

This page covers the technical implementation, mechanics, and usage guidelines for converting between PettingZoo's two core environment APIs: the Agent Environment Cycle (AEC) API (`AECEnv`) and the Parallel API (`ParallelEnv`). It details the conversion functions (`aec_to_parallel`, `parallel_to_aec`, and `turn_based_aec_to_parallel`), their corresponding wrapper classes (`aec_to_parallel_wrapper`, `parallel_to_aec_wrapper`, and `turn_based_aec_to_parallel_wrapper`), factory helpers (`parallel_wrapper_fn`, `aec_wrapper_fn`), and guidelines on when to deploy each conversion mechanism.

Sources: [pettingzoo/utils/conversions.py:1-102](), [pettingzoo/utils/env.py:27-152]()

---

## Core Conversion Functions

PettingZoo provides three primary conversion functions located in `pettingzoo.utils.conversions` to switch between environment representations, along with deprecated legacy aliases.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        AEC["AECEnv"]
        PAR["ParallelEnv"]
        A2P["aec_to_parallel()"]
        P2A["parallel_to_aec()"]
        TB["turn_based_aec_to_parallel()"]
        
        AEC --> A2P
        A2P --> PAR
        PAR --> P2A
        P2A --> AEC
        AEC --> TB
        TB --> PAR
    end
```
*Figure 1: Conversion function routing between code entities.*

Sources: [pettingzoo/utils/conversions.py:46-83]()

### `aec_to_parallel`
Converts an `AECEnv` instance into a `ParallelEnv`. If the input environment is already wrapped inside an `OrderEnforcingWrapper` whose underlying environment is a `parallel_to_aec_wrapper`, it unwraps and returns the original `ParallelEnv` [pettingzoo/utils/conversions.py:46-59](). Otherwise, it applies `aec_to_parallel_wrapper` [pettingzoo/utils/conversions.py:58]().

```python
from pettingzoo.utils.conversions import aec_to_parallel
parallel_env = aec_to_parallel(aec_env)
```

Sources: [pettingzoo/utils/conversions.py:46-59]()

### `parallel_to_aec`
Converts a `ParallelEnv` instance into an `AECEnv`. If the input is already an `aec_to_parallel_wrapper`, it directly extracts and returns the underlying `AECEnv` [pettingzoo/utils/conversions.py:70-71](). Otherwise, it wraps the parallel environment with `parallel_to_aec_wrapper` and further nests it inside an `OrderEnforcingWrapper` [pettingzoo/utils/conversions.py:72-74]().

```python
from pettingzoo.utils.conversions import parallel_to_aec
aec_env = parallel_to_aec(par_env)
```

Sources: [pettingzoo/utils/conversions.py:62-75]()

### `turn_based_aec_to_parallel`
Converts a turn-based `AECEnv` into a `ParallelEnv` utilizing `turn_based_aec_to_parallel_wrapper`. If the input is already wrapped in a `parallel_to_aec_wrapper`, it returns the original parallel instance [pettingzoo/utils/conversions.py:77-83]().

```python
from pettingzoo.utils.conversions import turn_based_aec_to_parallel
parallel_env = turn_based_aec_to_parallel(aec_env)
```

Sources: [pettingzoo/utils/conversions.py:77-84]()

### Legacy Functions
The deprecated functions `to_parallel()` and `from_parallel()` emit warnings and redirect to `aec_to_parallel()` and `parallel_to_aec()` respectively [pettingzoo/utils/conversions.py:86-102]().

Sources: [pettingzoo/utils/conversions.py:86-102]()

---

## Conversion Wrapper Classes

Underneath the helper functions, PettingZoo implements wrapper classes that translate method calls and data structures between sequential and parallel semantics.

```mermaid
classDiagram
    class ParallelEnv {
        +step(actions)
        +reset(seed, options)
    }
    class AECEnv {
        +step(action)
        +reset(seed, options)
        +observe(agent)
    }
    class aec_to_parallel_wrapper {
        +aec_env: AECEnv
        +step(actions)
        +reset(seed, options)
    }
    class parallel_to_aec_wrapper {
        +env: ParallelEnv
        +step(action)
        +reset(seed, options)
    }
    class turn_based_aec_to_parallel_wrapper {
        +aec_env: AECEnv
        +step(actions)
        +reset(seed, options)
    }
    
    ParallelEnv <|-- aec_to_parallel_wrapper
    ParallelEnv <|-- turn_based_aec_to_parallel_wrapper
    AECEnv <|-- parallel_to_aec_wrapper
```
*Figure 2: Class hierarchy of conversion wrappers bridging `ParallelEnv` and `AECEnv`.*

Sources: [pettingzoo/utils/conversions.py:44-541]()

### `aec_to_parallel_wrapper`
Implements `ParallelEnv` using an underlying `AECEnv`. 
- **Initialization Check**: Asserts that `aec_env.metadata.get("is_parallelizable", False)` is `True`, preventing unsafe parallelization of environments where agent updates depend on immediate intermediate state changes within the same cycle [pettingzoo/utils/conversions.py:107-115]().
- **`reset()`**: Calls `aec_env.reset()`, extracts active agents, and collects observations for all non-terminated/non-truncated agents [pettingzoo/utils/conversions.py:181-191]().
- **`step(actions)`**: Iterates through the provided action dictionary, steps the AEC environment sequentially for each agent, and accumulates rewards, terminations, truncations, and info dictionaries into parallel dictionaries [pettingzoo/utils/conversions.py:194-250]().

Sources: [pettingzoo/utils/conversions.py:104-255]()

### `parallel_to_aec_wrapper`
Implements `AECEnv` using an underlying `ParallelEnv`.
- Maintains an internal `AgentSelector` to manage `agent_selection` [pettingzoo/utils/conversions.py:280-320]().
- Collects actions across agent turns during an AEC cycle, and invokes the underlying `ParallelEnv.step()` only when all active agents have submitted their actions [pettingzoo/utils/conversions.py:321-410]().

Sources: [pettingzoo/utils/conversions.py:236-410]()

### `turn_based_aec_to_parallel_wrapper`
Designed specifically for turn-based environments where only one agent acts per step. It maps a parallel step invocation to a single AEC step, populating information dictionaries with `active_agent` metadata [test/turn_based_conversion_test.py:67-70]().

Sources: [pettingzoo/utils/conversions.py:411-541](), [test/turn_based_conversion_test.py:1-94]()

---

## Factory Wrapper Functions

To convert environment constructor functions rather than instantiated environment objects, PettingZoo provides high-order wrapper functions:

- `parallel_wrapper_fn(env_fn)`: Takes an AEC environment creation function (`env_fn`), instantiates it, and wraps it via `aec_to_parallel_wrapper` [pettingzoo/utils/conversions.py:14-20]().
- `aec_wrapper_fn(par_env_fn)`: Takes a parallel environment creation function (`par_env_fn`), instantiates it, and wraps it via `parallel_to_aec()` [pettingzoo/utils/conversions.py:23-43]().

Sources: [pettingzoo/utils/conversions.py:12-43]()

---

## When to Use Each Conversion Wrapper

| Wrapper / Function | Target Use Case | Key Prerequisite / Constraint |
|----------------    |-----------------|-------------------------------|
| `aec_to_parallel` / `aec_to_parallel_wrapper` | Converting sequential AEC environments to Parallel API for simultaneous RL algorithms. | AEC environment metadata must explicitly declare `"is_parallelizable": True` [pettingzoo/utils/conversions.py:107-115](). |
| `parallel_to_aec` / `parallel_to_aec_wrapper` | Running parallel-native environments with algorithms requiring sequential agent iteration. | Compatible with all `ParallelEnv` instances [pettingzoo/utils/conversions.py:62-74](). |
| `turn_based_aec_to_parallel` | Converting strict turn-based games (e.g., Tic-Tac-Toe, RPS) into parallel form. | Designed for environments where agents take turns sequentially [test/turn_based_conversion_test.py:40-75](). |

Sources: [pettingzoo/utils/conversions.py:46-83](), [test/turn_based_conversion_test.py:40-75]()

---

# Page: Environment Families

# Environment Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/environment_tests.md](docs/content/environment_tests.md)
- [docs/environments/atari.md](docs/environments/atari.md)
- [docs/environments/butterfly.md](docs/environments/butterfly.md)
- [docs/environments/classic.md](docs/environments/classic.md)
- [docs/environments/magent.md](docs/environments/magent.md)
- [docs/environments/mpe.md](docs/environments/mpe.md)
- [docs/environments/sisl.md](docs/environments/sisl.md)
- [pettingzoo/atari/__init__.py](pettingzoo/atari/__init__.py)
- [pettingzoo/butterfly/__init__.py](pettingzoo/butterfly/__init__.py)
- [pettingzoo/classic/__init__.py](pettingzoo/classic/__init__.py)
- [pettingzoo/magent/__init__.py](pettingzoo/magent/__init__.py)
- [pettingzoo/mpe/README.md](pettingzoo/mpe/README.md)
- [pettingzoo/mpe/__init__.py](pettingzoo/mpe/__init__.py)
- [pettingzoo/sisl/__init__.py](pettingzoo/sisl/__init__.py)

</details>



This page provides a high-level overview of the environment families shipped with PettingZoo, as well as those that have been migrated to external packages (such as MPE2 and MAgent2). Each family groups multi-agent environments by origin, theme, and mechanics. For details on core APIs, see [Core API Architecture](#2).

This is a parent page. For detailed documentation, implementation mechanics, and usage examples, refer to the child pages:
- [Atari Environments](#3.1)
- [Classic Environments](#3.2)
- [Butterfly Environments](#3.3)
- [SISL Environments](#3.4)
- [Deprecated and Migrated Environments (MPE, MAgent)](#3.5)

---

## Overview of Environment Families

PettingZoo structures environments into distinct families, each tailored to specific multi-agent challenges (such as pixel-based arcade competition, turn-based tactical planning, or physics-based continuous coordination). 

Title: Environment Families to Code Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Atari Games"] -->|Implemented via| B["BaseAtariEnv / ParallelAtariEnv"]
        C["Classic Board Games"] -->|Implemented via| D["AECEnv / action_mask"]
        E["Butterfly Physics Games"] -->|Implemented via| F["ParallelEnv / Pygame"]
        G["SISL Simulations"] -->|Implemented via| H["Box2D / Multiwalker / Pursuit"]
        I["Migrated MPE/MAgent"] -->|Handled via| J["deprecated_handler / ImportError"]
    end

    subgraph "Code Entity Space"
        B --> B_CODE["pettingzoo.atari"]
        D --> D_CODE["pettingzoo.classic"]
        F --> F_CODE["pettingzoo.butterfly"]
        H --> H_CODE["pettingzoo.sisl"]
        J --> J_CODE["pettingzoo.mpe / pettingzoo.magent"]
    end
```
Sources: [docs/environments/atari.md:36-42](), [docs/environments/classic.md:25-28](), [docs/environments/butterfly.md:19-22](), [docs/environments/sisl.md:18-21](), [pettingzoo/atari/__init__.py:8-9]()

---

## 3.1 Atari Environments

The Atari family adapts classic Atari 2600 multi-player games using the Arcade Learning Environment (ALE). These environments feature pixel-based RGB observations, discrete action spaces, and a mix of competitive and cooperative objectives.

For comprehensive details on ROM installation, `obs_type` parameters, frame flickering, and game modules, see [Atari Environments](#3.1).

Sources: [docs/environments/atari.md:36-52]()

---

## 3.2 Classic Environments

Classic environments consist of traditional human turn-based board and card games (such as Chess, Go, Connect Four, Tic-Tac-Toe, and poker variants). Most of these environments are competitive and rely on observation dictionaries containing `action_mask` vectors to indicate legal moves.

Title: Classic Environment Execution Flow
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["pettingzoo.classic"] -->|makes| B["AECEnv"]
        B --> C["env.agent_iter()"]
        C --> D["env.last()"]
        D -->|Extracts| E["observation['action_mask']"]
        E -->|Feeds into| F["env.action_space(agent).sample(mask)"]
        F --> G["env.step(action)"]
    end
```
Sources: [docs/environments/classic.md:25-34](), [pettingzoo/classic/__init__.py:4-5]()

For details on action masking, RLCard integration, and terminal rendering, see [Classic Environments](#3.2).

---

## 3.3 Butterfly Environments

Butterfly environments are visually-oriented, highly cooperative physics simulations created with Pygame and Pymunk. They require complex coordination and emergent behaviors among agents (e.g., Pistonball, Knights Archers Zombies, Cooperative Pong).

For implementation details, observation modes, and manual policies, see [Butterfly Environments](#3.3).

Sources: [docs/environments/butterfly.md:19-33]()

---

## 3.4 SISL Environments

The SISL (Stanford Intelligent Systems Laboratory) family includes cooperative multi-agent benchmark environments featuring continuous Box2D physics simulations, such as Pursuit and Multiwalker.

For details on agent layers, physics controllers, and utility modules, see [SISL Environments](#3.4).

Sources: [docs/environments/sisl.md:18-26]()

---

## 3.5 Deprecated and Migrated Environments (MPE, MAgent)

Certain environments formerly shipped with PettingZoo have been migrated to dedicated standalone packages maintained by Farama:
- **MPE**: Migrated to **[MPE2](https://mpe2.farama.org/)** (`pip install mpe2`) [docs/environments/mpe.md:8-13](), [pettingzoo/mpe/__init__.py:1-3]().
- **MAgent**: Migrated to **[MAgent2](https://magent2.farama.org/)** (`pip install magent2`) [pettingzoo/magent/__init__.py:1-3]().

Title: Deprecation and Import Handler Routing
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["import pettingzoo.mpe"] -->|Triggers| B["ImportError"]
        C["import pettingzoo.atari.space_invaders"] -->|Handled by| D["deprecated_handler()"]
        D --> E["pettingzoo/utils/deprecated_module.py"]
    end
```
Sources: [pettingzoo/mpe/__init__.py:1-3](), [pettingzoo/magent/__init__.py:1-3](), [pettingzoo/atari/__init__.py:8-9]()

For details on version suffix conventions, import errors, and migration guides, see [Deprecated and Migrated Environments (MPE, MAgent)](#3.5).

---

# Page: Atari Environments

# Atari Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pettingzoo/atari/basketball_pong/basketball_pong.py](pettingzoo/atari/basketball_pong/basketball_pong.py)
- [pettingzoo/atari/basketball_pong_v3.py](pettingzoo/atari/basketball_pong_v3.py)
- [pettingzoo/atari/boxing/boxing.py](pettingzoo/atari/boxing/boxing.py)
- [pettingzoo/atari/boxing_v2.py](pettingzoo/atari/boxing_v2.py)
- [pettingzoo/atari/combat_plane/combat_plane.py](pettingzoo/atari/combat_plane/combat_plane.py)
- [pettingzoo/atari/combat_plane_v2.py](pettingzoo/atari/combat_plane_v2.py)
- [pettingzoo/atari/combat_tank/combat_tank.py](pettingzoo/atari/combat_tank/combat_tank.py)
- [pettingzoo/atari/combat_tank_v2.py](pettingzoo/atari/combat_tank_v2.py)
- [pettingzoo/atari/double_dunk/double_dunk.py](pettingzoo/atari/double_dunk/double_dunk.py)
- [pettingzoo/atari/double_dunk_v3.py](pettingzoo/atari/double_dunk_v3.py)
- [pettingzoo/atari/entombed_competitive/entombed_competitive.py](pettingzoo/atari/entombed_competitive/entombed_competitive.py)
- [pettingzoo/atari/entombed_competitive_v3.py](pettingzoo/atari/entombed_competitive_v3.py)
- [pettingzoo/atari/entombed_cooperative/entombed_cooperative.py](pettingzoo/atari/entombed_cooperative/entombed_cooperative.py)
- [pettingzoo/atari/entombed_cooperative_v3.py](pettingzoo/atari/entombed_cooperative_v3.py)
- [pettingzoo/atari/flag_capture/flag_capture.py](pettingzoo/atari/flag_capture/flag_capture.py)
- [pettingzoo/atari/flag_capture_v2.py](pettingzoo/atari/flag_capture_v2.py)
- [pettingzoo/atari/foozpong/foozpong.py](pettingzoo/atari/foozpong/foozpong.py)
- [pettingzoo/atari/foozpong_v3.py](pettingzoo/atari/foozpong_v3.py)
- [pettingzoo/atari/ice_hockey/ice_hockey.py](pettingzoo/atari/ice_hockey/ice_hockey.py)
- [pettingzoo/atari/ice_hockey_v2.py](pettingzoo/atari/ice_hockey_v2.py)
- [pettingzoo/atari/joust/joust.py](pettingzoo/atari/joust/joust.py)
- [pettingzoo/atari/joust_v3.py](pettingzoo/atari/joust_v3.py)
- [pettingzoo/atari/mario_bros_v3.py](pettingzoo/atari/mario_bros_v3.py)
- [pettingzoo/atari/maze_craze/maze_craze.py](pettingzoo/atari/maze_craze/maze_craze.py)
- [pettingzoo/atari/othello/othello.py](pettingzoo/atari/othello/othello.py)
- [pettingzoo/atari/pong/pong.py](pettingzoo/atari/pong/pong.py)
- [pettingzoo/atari/quadrapong/quadrapong.py](pettingzoo/atari/quadrapong/quadrapong.py)
- [pettingzoo/atari/space_invaders/space_invaders.py](pettingzoo/atari/space_invaders/space_invaders.py)
- [pettingzoo/atari/space_war/space_war.py](pettingzoo/atari/space_war/space_war.py)
- [pettingzoo/atari/surround/surround.py](pettingzoo/atari/surround/surround.py)
- [pettingzoo/atari/tennis/tennis.py](pettingzoo/atari/tennis/tennis.py)
- [pettingzoo/atari/video_checkers/video_checkers.py](pettingzoo/atari/video_checkers/video_checkers.py)
- [pettingzoo/atari/volleyball_pong/volleyball_pong.py](pettingzoo/atari/volleyball_pong/volleyball_pong.py)
- [pettingzoo/atari/warlords/warlords.py](pettingzoo/atari/warlords/warlords.py)

</details>



This page documents the Atari environments in PettingZoo, which are multi-agent versions of classic Atari games. These environments are built on top of the Arcade Learning Environment (ALE) and provide standardized interfaces for multi-agent reinforcement learning (MARL) research. For information about other environment families in PettingZoo, see [Environment Families](#3).

## Overview & Architecture

The Atari environments in PettingZoo leverage the Arcade Learning Environment (ALE) to provide multi-player Atari games as reinforcement learning environments. Each game exposes functions to construct AEC (Agent-Environment-Cycle) and Parallel interfaces [pettingzoo/atari/pong/pong.py:129-130]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_Game[""Atari Game (e.g., Pong, Maze Craze)""]
        N_Players[""Number of Players (2 or 4)""]
        N_Modes[""Game Modes & Parameters""]
    end

    subgraph "CodeEntitySpace"
        C_RawEnv[""raw_env() function\npettingzoo/atari/pong/pong.py:105""]
        C_BaseEnv[""BaseAtariEnv class\npettingzoo/atari/base_atari_env.py""]
        C_EnvWrap[""base_env_wrapper_fn()\npettingzoo/atari/pong/pong.py:129""]
        C_ParWrap[""parallel_wrapper_fn()\npettingzoo/atari/pong/pong.py:130""]
    end

    N_Game --> C_RawEnv
    N_Players --> C_RawEnv
    N_Modes --> C_RawEnv
    C_RawEnv --> C_BaseEnv
    C_BaseEnv --> C_EnvWrap
    C_EnvWrap --> C_ParWrap
```

Sources: [pettingzoo/atari/pong/pong.py:105-130](), [pettingzoo/atari/base_atari_env.py:23-34]()

## Per-Game Implementation and Configuration

Each Atari game in PettingZoo is defined by a dedicated module (e.g., `pong.py`, `maze_craze.py`, `space_invaders.py`) that implements a `raw_env()` factory function. This function configures game-specific modes, player counts, and parameters before instantiating `BaseAtariEnv`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L_Config[""Game Configuration\n(e.g., robbers mode, visibility, players)""]
    end

    subgraph "CodeEntitySpace"
        S_Maze[""maze_craze.raw_env()\npettingzoo/atari/maze_craze/maze_craze.py:106-129""]
        S_Pong[""pong.raw_env()\npettingzoo/atari/pong/pong.py:105-126""]
        S_Base[""BaseAtariEnv()\npettingzoo/atari/base_atari_env.py""]
    end

    L_Config --> S_Maze
    L_Config --> S_Pong
    S_Maze --> S_Base
    S_Pong --> S_Base
```

For instance, `pong.py` defines multiple versions and mapping dictionaries for 2-player and 4-player variants [pettingzoo/atari/pong/pong.py:82-102]():

```python
def raw_env(
    num_players: int = 2, game_version: str = "classic", **kwargs: Any
) -> AtariAECEnv:
    assert num_players == 2 or num_players == 4, "pong only supports 2 or 4 players"
    versions = avaliable_2p_versions if num_players == 2 else avaliable_4p_versions
    mode = versions[game_version]
    return BaseAtariEnv(
        game="pong",
        num_players=num_players,
        mode_num=mode,
        env_name=name,
        **kwargs,
    )
```

Sources: [pettingzoo/atari/pong/pong.py:82-126](), [pettingzoo/atari/maze_craze/maze_craze.py:99-129]()

## Initialization Parameters

Atari environments accept standard configuration arguments via `raw_env` and `BaseAtariEnv`:

| Parameter | Type | Description |
|-----------|------|-------------|
| `game` | str | Name of the Atari game (e.g., `"pong"`, `"space_invaders"`) [pettingzoo/atari/pong/pong.py:121]() |
| `num_players` | int | Number of players in the game [pettingzoo/atari/pong/pong.py:122]() |
| `mode_num` | int, optional | Game mode mapping number for ALE [pettingzoo/atari/pong/pong.py:123]() |
| `obs_type` | str | Observation format: `"ram"`, `"rgb_image"`, or `"grayscale_image"` [pettingzoo/atari/base_atari_env.py:140-155]() |
| `full_action_space` | bool | Whether to use full 18 actions or minimal action set [pettingzoo/atari/base_atari_env.py:131-138]() |
| `max_cycles` | int | Maximum frames before truncation [pettingzoo/atari/base_atari_env.py:38-68]() |
| `render_mode` | str, optional | Rendering mode (`"human"` or `"rgb_array"`) [pettingzoo/atari/base_atari_env.py:38-68]() |

Sources: [pettingzoo/atari/pong/pong.py:105-126](), [pettingzoo/atari/base_atari_env.py:38-68]()

## Observation and Action Spaces

### Observation Spaces
Atari environments support three observation configurations:
- **RAM**: `Box(0, 255, (128,), uint8)` [pettingzoo/atari/base_atari_env.py:140-155]()
- **RGB Image**: `Box(0, 255, (screen_height, screen_width, 3), uint8)` [pettingzoo/atari/base_atari_env.py:140-155]()
- **Grayscale Image**: `Box(0, 255, (screen_height, screen_width, 1), uint8)` [pettingzoo/atari/base_atari_env.py:140-155]()

### Action Spaces
Depending on `full_action_space`, agents choose from either the full 18-action joystick set or a game-specific minimal action set [pettingzoo/atari/base_atari_env.py:131-138](). For example, Pong provides a minimal action set of 6 actions (`[0, 5]`) [pettingzoo/atari/pong/pong.py:18-19]().

Sources: [pettingzoo/atari/pong/pong.py:18-19](), [pettingzoo/atari/base_atari_env.py:131-155]()

## Environment Usage Loops

Atari environments support both Parallel and AEC execution patterns through wrappers applied to `raw_env` [pettingzoo/atari/pong/pong.py:129-130]():

### Parallel API Loop
```python
env = pettingzoo.atari.pong_v3.parallel_env()
observations, infos = env.reset()

while agents := env.agents:
    actions = {agent: policy(observations[agent]) for agent in agents}
    observations, rewards, terminations, truncations, infos = env.step(actions)
```

### AEC API Loop
```python
env = pettingzoo.atari.pong_v3.env()
env.reset()

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    action = policy(observation) if not (termination or truncation) else None
    env.step(action)
```

Sources: [pettingzoo/atari/pong/pong.py:129-130](), [pettingzoo/atari/base_atari_env.py:178-241]()

## Available Games

Selected multi-agent Atari game modules include:
- `pong` [pettingzoo/atari/pong/pong.py:121]()
- `maze_craze` [pettingzoo/atari/maze_craze/maze_craze.py:124]()
- `combat` (plane/tank variants) [pettingzoo/atari/combat_plane/combat_plane.py:120]()
- `basketball_pong` [pettingzoo/atari/basketball_pong/basketball_pong.py:91]()
- `space_invaders` [pettingzoo/atari/space_invaders/space_invaders.py:113]()
- `surround` [pettingzoo/atari/surround/surround.py:78]()
- `volleyball_pong` [pettingzoo/atari/volleyball_pong/volleyball_pong.py:96]()
- `video_checkers` [pettingzoo/atari/video_checkers/video_checkers.py:82]()
- `tennis` [pettingzoo/atari/tennis/tennis.py:92]()
- `othello` [pettingzoo/atari/othello/othello.py:93]()
- `space_war` [pettingzoo/atari/space_war/space_war.py:90]()
- `warlords` [pettingzoo/atari/warlords/warlords.py:78]()

Sources: [pettingzoo/atari/pong/pong.py:121](), [pettingzoo/atari/maze_craze/maze_craze.py:124](), [pettingzoo/atari/space_invaders/space_invaders.py:113]()

---

# Page: Classic Environments

# Classic Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pettingzoo/classic/chess/chess.py](pettingzoo/classic/chess/chess.py)
- [pettingzoo/classic/chess/chess_utils.py](pettingzoo/classic/chess/chess_utils.py)
- [pettingzoo/classic/connect_four/connect_four.py](pettingzoo/classic/connect_four/connect_four.py)
- [pettingzoo/classic/go/go.py](pettingzoo/classic/go/go.py)
- [pettingzoo/classic/go/go_base.py](pettingzoo/classic/go/go_base.py)
- [pettingzoo/classic/hanabi/hanabi.py](pettingzoo/classic/hanabi/hanabi.py)
- [pettingzoo/classic/rlcard_envs/leduc_holdem.py](pettingzoo/classic/rlcard_envs/leduc_holdem.py)
- [pettingzoo/classic/rlcard_envs/rlcard_base.py](pettingzoo/classic/rlcard_envs/rlcard_base.py)
- [pettingzoo/classic/rlcard_envs/texas_holdem.py](pettingzoo/classic/rlcard_envs/texas_holdem.py)
- [pettingzoo/classic/rlcard_envs/texas_holdem_no_limit.py](pettingzoo/classic/rlcard_envs/texas_holdem_no_limit.py)
- [pettingzoo/classic/rps/rps.py](pettingzoo/classic/rps/rps.py)
- [pettingzoo/classic/tictactoe/board.py](pettingzoo/classic/tictactoe/board.py)
- [pettingzoo/classic/tictactoe/test_board.py](pettingzoo/classic/tictactoe/test_board.py)
- [pettingzoo/classic/tictactoe/tictactoe.py](pettingzoo/classic/tictactoe/tictactoe.py)

</details>



This page documents the Classic Environments family in PettingZoo, which implements traditional board and card games as multi-agent reinforcement learning environments. These environments serve as benchmarks for reinforcement learning algorithms on games with established strategies and properties. For other environment families like Atari or Butterfly, see [Environment Families](#3).

## Overview

Classic Environments include popular board games like Chess, Go, Connect Four, Tic-Tac-Toe, Rock Paper Scissors, Hanabi, and card games like Poker variants and Gin Rummy. These games are characterized by:

- Turn-based gameplay with discrete action spaces
- Perfect information (except for card games with hidden information and Hanabi)
- Well-understood game mechanics and strategies
- Clear win/loss conditions and reward structures

Sources: [pettingzoo/classic/chess/chess.py:1-25](), [pettingzoo/classic/go/go.py:1-28](), [pettingzoo/classic/tictactoe/tictactoe.py:1-25](), [pettingzoo/classic/connect_four/connect_four.py:1-26](), [pettingzoo/classic/rps/rps.py:1-28](), [pettingzoo/classic/hanabi/hanabi.py:1-28]()

## Architecture & Class Hierarchy

Classic Environments are implemented through two main approaches:

1. **Card games**: Implemented by wrapping the [RLCard](https://github.com/datamllab/rlcard) library via `RLCardBase` [pettingzoo/classic/rlcard_envs/rlcard_base.py:8-143]().
2. **Board and hand games**: Custom implementations using specialized libraries (`python-chess`, `MiniGo`, Pygame, OpenSpiel via Shimmy).

All environments follow the PettingZoo `AECEnv` API with standardized wrapping patterns:

```mermaid
graph TD
    A["raw_env"] --> B["TerminateIllegalWrapper"]
    B --> C["AssertOutOfBoundsWrapper"]
    C --> D["OrderEnforcingWrapper"]
    D --> E["env"]
```

Sources: [pettingzoo/classic/rlcard_envs/texas_holdem.py:101-106](), [pettingzoo/classic/chess/chess.py:122-127](), [pettingzoo/classic/go/go.py:135-140]()

### Class Hierarchy

Classic Environments extend from `AECEnv` [pettingzoo/core.py]() directly or via `RLCardBase` [pettingzoo/classic/rlcard_envs/rlcard_base.py:8]().

```mermaid
classDiagram
    AECEnv <|-- RLCardBase
    AECEnv <|-- raw_env_chess
    AECEnv <|-- raw_env_go
    AECEnv <|-- raw_env_tictactoe
    AECEnv <|-- raw_env_connect_four
    AECEnv <|-- raw_env_rps
    AECEnv <|-- raw_env_hanabi
    RLCardBase <|-- raw_env_texas_holdem
    RLCardBase <|-- raw_env_texas_holdem_no_limit
    RLCardBase <|-- raw_env_leduc_holdem
    RLCardBase <|-- raw_env_gin_rummy
    
    class AECEnv {
        +agents: list
        +possible_agents: list
        +observation_space()
        +action_space()
        +step()
        +reset()
        +observe()
    }
    
    class RLCardBase {
        +name: str
        +num_players: int
        +obs_shape: tuple
        +env: RLCard.Env
    }
```

Sources: [pettingzoo/classic/rlcard_envs/rlcard_base.py:8-143](), [pettingzoo/classic/chess/chess.py:130-140](), [pettingzoo/classic/go/go.py:143-153](), [pettingzoo/classic/tictactoe/tictactoe.py:112-125](), [pettingzoo/classic/connect_four/connect_four.py:95-105](), [pettingzoo/classic/rps/rps.py:160-182](), [pettingzoo/classic/hanabi/hanabi.py:11-38]()

### Card Game Entity Mapping

The following diagram bridges natural language names of card game environments to their concrete codebase implementations (`pettingzoo.classic.rlcard_envs`).

Title: Card Game Environment Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Concepts"]
    NL_TH["Texas Hold'em Game"]
    NL_NL["No Limit Texas Hold'em"]
    NL_LH["Leduc Hold'em"]
    NL_GR["Gin Rummy"]
    end

    subgraph CodeEntity["Code Entity Space"]
    CE_TH["pettingzoo.classic.rlcard_envs.texas_holdem.raw_env"]
    CE_NL["pettingzoo.classic.rlcard_envs.texas_holdem_no_limit.raw_env"]
    CE_LH["pettingzoo.classic.rlcard_envs.leduc_holdem.raw_env"]
    CE_GR["pettingzoo.classic.rlcard_envs.gin_rummy.raw_env"]
    CE_BASE["pettingzoo.classic.rlcard_envs.rlcard_base.RLCardBase"]
    end

    NL_TH --> CE_TH
    NL_NL --> CE_NL
    NL_LH --> CE_LH
    NL_GR --> CE_GR
    CE_TH --> CE_BASE
    CE_NL --> CE_TH
    CE_LH --> CE_BASE
    CE_GR --> CE_BASE
```

Sources: [pettingzoo/classic/rlcard_envs/texas_holdem.py:111](), [pettingzoo/classic/rlcard_envs/texas_holdem_no_limit.py:113](), [pettingzoo/classic/rlcard_envs/leduc_holdem.py:102](), [pettingzoo/classic/rlcard_envs/rlcard_base.py:8]()

### Board and Strategy Game Entity Mapping

The following diagram maps board and strategic game names to their module-level `raw_env` implementations.

Title: Board and Strategy Game Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Concepts"]
    NL_CH["Chess Game"]
    NL_GO["Go Game"]
    NL_TT["Tic-Tac-Toe Game"]
    NL_CF["Connect Four Game"]
    NL_RPS["Rock Paper Scissors"]
    NL_HAN["Hanabi Cooperative"]
    end

    subgraph CodeEntity["Code Entity Space"]
    CE_CH["pettingzoo.classic.chess.chess.raw_env"]
    CE_GO["pettingzoo.classic.go.go.raw_env"]
    CE_TT["pettingzoo.classic.tictactoe.tictactoe.raw_env"]
    CE_CF["pettingzoo.classic.connect_four.connect_four.raw_env"]
    CE_RPS["pettingzoo.classic.rps.rps.raw_env"]
    CE_HAN["pettingzoo.classic.hanabi.hanabi.raw_env"]
    end

    NL_CH --> CE_CH
    NL_GO --> CE_GO
    NL_TT --> CE_TT
    NL_CF --> CE_CF
    NL_RPS --> CE_RPS
    NL_HAN --> CE_HAN
```

Sources: [pettingzoo/classic/chess/chess.py:130](), [pettingzoo/classic/go/go.py:145](), [pettingzoo/classic/tictactoe/tictactoe.py:112](), [pettingzoo/classic/connect_four/connect_four.py:95](), [pettingzoo/classic/rps/rps.py:160]()

---

## Card Game Environments

Card games use the `RLCardBase` class [pettingzoo/classic/rlcard_envs/rlcard_base.py:8]() to adapt RLCard environments to the PettingZoo API, handling observation/action space conversion, agent selection, and reward scaling.

### Texas Hold'em

Texas Hold'em is a limit poker variant with fixed betting amounts.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import texas_holdem_v4` |
| Observation Shape | (72,) boolean vector |
| Action Space | Discrete(4): Call, Raise, Fold, Check |
| Agents | 2+ (configurable via `num_players`) |

The observation space includes:
- Player's hand and community cards (first 52 elements) [pettingzoo/classic/rlcard_envs/texas_holdem.py:38-49]()
- Chips raised in each round (elements 52-71) [pettingzoo/classic/rlcard_envs/texas_holdem.py:46-49]()

Sources: [pettingzoo/classic/rlcard_envs/texas_holdem.py:1-441]()

### Texas Hold'em No Limit

Similar to Texas Hold'em but with unrestricted betting amounts.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import texas_holdem_no_limit_v6` |
| Observation Shape | (54,) with values `[0, 100]` |
| Action Space | Discrete(5): Fold, Check & Call, Raise Half Pot, Raise Full Pot, All In |
| Agents | 2+ (configurable via `num_players`) |

Sources: [pettingzoo/classic/rlcard_envs/texas_holdem_no_limit.py:1-156]()

### Leduc Hold'em

A simplified poker variant with only 6 cards (Jack, Queen, King in 2 suits).

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import leduc_holdem_v4` |
| Observation Shape | (36,) boolean vector |
| Action Space | Discrete(4): Call, Raise, Fold, Check |
| Agents | 2 |

Sources: [pettingzoo/classic/rlcard_envs/leduc_holdem.py:1-364]()

### Gin Rummy

A card game where players try to form melds (sets or runs of cards).

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import gin_rummy_v4` |
| Observation Shape | (5, 52) boolean matrix |
| Action Space | Discrete(110) |
| Agents | 2 |

Sources: [pettingzoo/classic/rlcard_envs/gin_rummy.py:1-402]()

---

## Board & Strategy Game Environments

### Chess

Standard chess implementation with AlphaZero-style observations.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import chess_v6` |
| Observation Shape | (8, 8, 111) boolean tensor |
| Action Space | Discrete(4672) |
| Agents | 2 (`player_0`, `player_1`) |

The observation space stacks previous board positions, castling rights, turn indicators, repetition counts, and piece positions [pettingzoo/classic/chess/chess.py:30-44](). The action space flattens the 8×8×73 AlphaZero tensor into 4672 discrete actions [pettingzoo/classic/chess/chess.py:59-70]().

Sources: [pettingzoo/classic/chess/chess.py:1-351](), [pettingzoo/classic/chess/chess_utils.py:1-372]()

### Go

Traditional Go with configurable board size and komi.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import go_v5` |
| Observation Shape | `(board_size, board_size, 3)` |
| Action Space | Discrete(board_size² + 1) |
| Agents | 2 (`black_0`, `white_0`) |

Sources: [pettingzoo/classic/go/go.py:1-437](), [pettingzoo/classic/go/go_base.py:1-608]()

### Connect Four

Two-player turn-based connection game on a 6×7 grid.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import connect_four_v3` |
| Observation Shape | `(6, 7, 2)` dictionary observation with `observation` and `action_mask` |
| Action Space | Discrete(7) (columns 0 to 6) |
| Agents | 2 (`player_0`, `player_1`) |

Sources: [pettingzoo/classic/connect_four/connect_four.py:1-353]()

### Tic-Tac-Toe

Simple turn-based 3×3 grid game.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import tictactoe_v3` |
| Observation Shape | `(3, 3, 2)` dictionary observation |
| Action Space | Discrete(9) |
| Agents | 2 (`player_1`, `player_2`) |

Game logic is managed via `Board` [pettingzoo/classic/tictactoe/board.py:7](), tracking square states and winning lines [pettingzoo/classic/tictactoe/board.py:38-47]().

Sources: [pettingzoo/classic/tictactoe/tictactoe.py:1-328](), [pettingzoo/classic/tictactoe/board.py:1-102]()

### Rock Paper Scissors (RPS)

Expandable hand game supporting standard 3 actions or Rock, Paper, Scissors, Lizard, Spock (`num_actions=5`), or arbitrary odd parities.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import rps_v2` |
| Observation Shape | Discrete(1 + num_actions) |
| Action Space | Discrete(num_actions) |
| Agents | 2 (`player_0`, `player_1`) |

Sources: [pettingzoo/classic/rps/rps.py:1-511]()

### Hanabi

Cooperative card game where players manage colored fireworks and info tokens.

| Property | Value |
|----------|-------|
| Import | `from pettingzoo.classic import hanabi_v5` |
| Observation Shape | `(658,)` vector (for default 2-player configuration) |
| Action Space | Discrete(20) |
| Agents | 2 to 5 (`player_0`, etc.) |

Hanabi observations are generated using OpenSpiel's canonical Hanabi encoder via Shimmy [pettingzoo/classic/hanabi/hanabi.py:60]().

Sources: [pettingzoo/classic/hanabi/hanabi.py:1-573]()

---

## Common Implementation Patterns

### Legal Action Masking

All board and card environments provide legal action masks in their observations:

```python
observation = {
    "observation": actual_observation,  # Game state tensor/vector
    "action_mask": binary_vector       # 1 for legal actions, 0 for illegal
}
```

Taking an illegal action invokes `TerminateIllegalWrapper`, ending the game with a reward of `-1` for the offending agent and `0` for all other agents [pettingzoo/classic/tictactoe/tictactoe.py:106](), [pettingzoo/classic/connect_four/connect_four.py:89](), [pettingzoo/classic/chess/chess.py:124]().

Sources: [pettingzoo/classic/rlcard_envs/rlcard_base.py:78-87](), [pettingzoo/classic/chess/chess.py:52-55]()

### Rendering

Environments support rendering through Pygame with two main modes:
- `human`: Displays the game state in an interactive window (`pygame.display`) [pettingzoo/classic/texas_holdem.py:153-156](), [pettingzoo/classic/tictactoe/tictactoe.py:154-155]().
- `rgb_array`: Renders to an off-screen `pygame.Surface` and returns a NumPy array [pettingzoo/classic/texas_holdem.py:158]().

Sources: [pettingzoo/classic/rlcard_envs/texas_holdem.py:137-178](), [pettingzoo/classic/chess/chess.py:131-136](), [pettingzoo/classic/go/go.py:146-151]()

## Usage Example

```python
from pettingzoo.classic import chess_v6

# Create and initialize the environment
env = chess_v6.env()
env.reset()

# Loop through agent turns using agent_iter
for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    
    if termination or truncation:
        action = None
    else:
        # Get the legal action mask
        mask = observation["action_mask"]
        # Select the first legal action
        action = mask.nonzero()[0][0]
    
    env.step(action)

env.close()
```

Sources: [pettingzoo/classic/chess/chess.py:122-127]()

---

# Page: Butterfly Environments

# Butterfly Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pettingzoo/atari/all_modules.py](pettingzoo/atari/all_modules.py)
- [pettingzoo/atari/base_atari_env.py](pettingzoo/atari/base_atari_env.py)
- [pettingzoo/butterfly/all_modules.py](pettingzoo/butterfly/all_modules.py)
- [pettingzoo/butterfly/cooperative_pong/ball.py](pettingzoo/butterfly/cooperative_pong/ball.py)
- [pettingzoo/butterfly/cooperative_pong/cake_paddle.py](pettingzoo/butterfly/cooperative_pong/cake_paddle.py)
- [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py](pettingzoo/butterfly/cooperative_pong/cooperative_pong.py)
- [pettingzoo/butterfly/cooperative_pong/manual_policy.py](pettingzoo/butterfly/cooperative_pong/manual_policy.py)
- [pettingzoo/butterfly/cooperative_pong/paddle.py](pettingzoo/butterfly/cooperative_pong/paddle.py)
- [pettingzoo/butterfly/cooperative_pong/test_ball.py](pettingzoo/butterfly/cooperative_pong/test_ball.py)
- [pettingzoo/butterfly/cooperative_pong_v6.py](pettingzoo/butterfly/cooperative_pong_v6.py)
- [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py](pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py)
- [pettingzoo/butterfly/knights_archers_zombies/manual_policy.py](pettingzoo/butterfly/knights_archers_zombies/manual_policy.py)
- [pettingzoo/butterfly/knights_archers_zombies/src/constants.py](pettingzoo/butterfly/knights_archers_zombies/src/constants.py)
- [pettingzoo/butterfly/knights_archers_zombies/src/img.py](pettingzoo/butterfly/knights_archers_zombies/src/img.py)
- [pettingzoo/butterfly/knights_archers_zombies/src/players.py](pettingzoo/butterfly/knights_archers_zombies/src/players.py)
- [pettingzoo/butterfly/knights_archers_zombies/src/weapons.py](pettingzoo/butterfly/knights_archers_zombies/src/weapons.py)
- [pettingzoo/butterfly/knights_archers_zombies/src/zombie.py](pettingzoo/butterfly/knights_archers_zombies/src/zombie.py)
- [pettingzoo/butterfly/pistonball/manual_policy.py](pettingzoo/butterfly/pistonball/manual_policy.py)
- [pettingzoo/butterfly/pistonball/pistonball.py](pettingzoo/butterfly/pistonball/pistonball.py)
- [pettingzoo/butterfly/pistonball_v6.py](pettingzoo/butterfly/pistonball_v6.py)
- [pettingzoo/sisl/multiwalker/multiwalker.py](pettingzoo/sisl/multiwalker/multiwalker.py)
- [pettingzoo/sisl/multiwalker/multiwalker_base.py](pettingzoo/sisl/multiwalker/multiwalker_base.py)
- [pettingzoo/sisl/pursuit/pursuit.py](pettingzoo/sisl/pursuit/pursuit.py)
- [pettingzoo/sisl/pursuit/pursuit_base.py](pettingzoo/sisl/pursuit/pursuit_base.py)

</details>



The Butterfly Environments package contains a family of visually-oriented multi-agent reinforcement learning environments in PettingZoo that utilize Pygame and PyMunk internals for physics and rendering. These environments provide cooperative mechanics, flexible observation modes (vectorized, masked, and image-based), and built-in `ManualPolicy` classes for human interactive testing.

Sources: [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:1-30](), [pettingzoo/butterfly/pistonball/pistonball.py:1-40](), [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:1-30]()

## Overview and Code Architecture

Butterfly environments follow a consistent structural pattern. The entry points are exposed via `env()`, `parallel_env()`, and `raw_env` classes inheriting from `AECEnv` and `EzPickle`. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_KAZ["Knights Archers Zombies"]
        NL_PB["Pistonball"]
        NL_CP["Cooperative Pong"]
    end

    subgraph "Code Entity Space"
        KAZ_ENV["knights_archers_zombies.raw_env"]
        PB_ENV["pistonball.raw_env"]
        CP_ENV["cooperative_pong.CooperativePong"]
        PAR_FN["parallel_wrapper_fn"]
        WRAPPED_ENV["env() with AssertOutOfBoundsWrapper & OrderEnforcingWrapper"]
    end

    NL_KAZ --> KAZ_ENV
    NL_PB --> PB_ENV
    NL_CP --> CP_ENV
    
    KAZ_ENV --> PAR_FN
    PB_ENV --> PAR_FN
    CP_ENV --> PAR_FN
    
    PAR_FN --> WRAPPED_ENV
```

Sources: [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:206-220](), [pettingzoo/butterfly/pistonball/pistonball.py:112-160](), [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:105-120]()

## Knights Archers Zombies (`knights_archers_zombies-v11`)

Knights Archers Zombies features cooperating knights and archers defending against zombies moving down the screen.

### Implementation Classes and Data Flow
- **`raw_env`**: Inherits from `AECEnv` and manages the game loop, agents, and physics state.
- **`Player`**: Base class defined in `pettingzoo/butterfly/knights_archers_zombies/src/players.py` (`Player`) managing position, rotation, speed, and weapons [pettingzoo/butterfly/knights_archers_zombies/src/players.py:18-121]().
- **`Archer`** and **`Knight`**: Subclasses handling specific attack mechanics (arrows vs maces/swords) [pettingzoo/butterfly/knights_archers_zombies/src/players.py:130-189]().
- **`Zombie`**: Sprite handling unpredictable downward movement and wobble intervals [pettingzoo/butterfly/knights_archers_zombies/src/zombie.py:14-72]().

```mermaid
graph TD
    subgraph "Game Logic Entities"
        RAW["knights_archers_zombies.raw_env"] --> PL["Player (Base)"]
        PL --> ARC["Archer"]
        PL --> KNT["Knight"]
        RAW --> ZOM["Zombie"]
        ARC --> ARR["Arrow (Weapon)"]
        KNT --> SWD["Sword (Weapon)"]
    end

    subgraph "Observation Modes"
        RAW --> OM1["obs_method='vector'"]
        RAW --> OM2["obs_method='vector-masked'"]
        RAW --> OM3["obs_method='vector-sequence'"]
        RAW --> OM4["obs_method='image'"]
    end
```

Sources: [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:1-124](), [pettingzoo/butterfly/knights_archers_zombies/src/players.py:1-189](), [pettingzoo/butterfly/knights_archers_zombies/src/zombie.py:1-72]()

### Observation Modes and Manual Policy
Observations can be configured via `obs_method`:
- `'vector'`: Returns an `(N+1)x5` normalized coordinate array.
- `'vector-masked'`: Prepends a 6-wide typemask, resulting in an `(N+1)x11` array [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:97-114]().
- `'vector-sequence'`: Variable length `(X+1)x11` array excluding empty rows [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:115-119]().
- `'image'`: Local 512x512 RGB crop around the agent [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:120-124]().

Human testing is supported via `ManualPolicy` in `pettingzoo/butterfly/knights_archers_zombies/manual_policy.py`, mapping keys (`W`, `S`, `A`, `D`, `SPACE`) to discrete actions [pettingzoo/butterfly/knights_archers_zombies/manual_policy.py:4-46]().

Sources: [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:44-124](), [pettingzoo/butterfly/knights_archers_zombies/manual_policy.py:1-50]()

---

## Pistonball (`pistonball-v6`)

Pistonball is a physics-based cooperative environment utilizing the **PyMunk** physics engine (`pymunk` and `pymunk.pygame_util`) to simulate a ball moving across vertically acting pistons [pettingzoo/butterfly/pistonball/pistonball.py:26-37]().

### Internals and Action Spaces
- **`raw_env`**: Sets up physics spaces, piston bodies, and joints with arguments like `n_pistons`, `ball_mass`, `ball_friction`, and `ball_elasticity` [pettingzoo/butterfly/pistonball/pistonball.py:126-161]().
- **Action space**: Continuous (`[-1, 1]`) scaled by 4, or discrete (0: down 4px, 1: stay, 2: up 4px) [pettingzoo/butterfly/pistonball/pistonball.py:30-31]().
- **Wrappers**: `env()` wraps `raw_env` with `ClipOutOfBoundsWrapper` (continuous) or `AssertOutOfBoundsWrapper` (discrete), alongside `OrderEnforcingWrapper` [pettingzoo/butterfly/pistonball/pistonball.py:113-120]().

```mermaid
graph TD
    subgraph "Pistonball Execution Flow"
        P_ENV["pistonball.env()"] --> P_RAW["pistonball.raw_env"]
        P_RAW --> PMUNK["pymunk.Space"]
        PMUNK --> PISTONS["Piston Body Constraints"]
        PMUNK --> BALL["Ball Physics Object"]
        P_ENV --> WRAP["ClipOutOfBoundsWrapper / AssertOutOfBoundsWrapper"]
    end
```

Sources: [pettingzoo/butterfly/pistonball/pistonball.py:84-161]()

---

## Cooperative Pong (`cooperative_pong-v6`)

Cooperative Pong features two paddles (left and right) keeping a ball in play [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:26-29]().

### Core Components
- **`CooperativePong`**: Base game simulation class managing ball angles via `get_valid_angle()`, paddle speeds, and boundaries [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:121-177]().
- **`Paddle` and `CakePaddle`**: Paddle entities. `CakePaddle` implements a tiered wedding-cake shape for the right paddle [pettingzoo/butterfly/cooperative_pong/cake_paddle.py:10-35]().
- **Reward calculation**: Agents receive a step reward based on `max_reward / max_cycles` if the ball remains in bounds, or `off_screen_penalty` if it goes out of bounds [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:28-29]().

```mermaid
graph TD
    subgraph "Cooperative Pong Architecture"
        CP_RAW["cooperative_pong.raw_env"] --> CP_BASE["CooperativePong"]
        CP_BASE --> BALL_OBJ["Ball"]
        CP_BASE --> PADDLE_L["Paddle (Left)"]
        CP_BASE --> PADDLE_R["CakePaddle (Right)"]
    end
```

Sources: [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:91-177](), [pettingzoo/butterfly/cooperative_pong/cake_paddle.py:1-35]()

---

## Pygame Rendering and Observation Extraction

All Butterfly environments render via Pygame surfaces and convert pixel buffers into NumPy arrays suitable for Gym observation spaces.

```python
# Typical Pygame surface to NumPy observation conversion
observation = np.array(pygame.surfarray.pixels3d(self.screen))
observation = np.rot90(observation, k=3)
observation = np.fliplr(observation)
```

Sources: [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:798-826](), [pettingzoo/butterfly/pistonball/pistonball.py:565-586](), [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:264-284]()

---

# Page: SISL Environments

# SISL Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pettingzoo/atari/base_atari_env.py](pettingzoo/atari/base_atari_env.py)
- [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py](pettingzoo/butterfly/cooperative_pong/cooperative_pong.py)
- [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py](pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py)
- [pettingzoo/butterfly/pistonball/pistonball.py](pettingzoo/butterfly/pistonball/pistonball.py)
- [pettingzoo/sisl/_utils.py](pettingzoo/sisl/_utils.py)
- [pettingzoo/sisl/multiwalker/multiwalker.py](pettingzoo/sisl/multiwalker/multiwalker.py)
- [pettingzoo/sisl/multiwalker/multiwalker_base.py](pettingzoo/sisl/multiwalker/multiwalker_base.py)
- [pettingzoo/sisl/multiwalker_v9.py](pettingzoo/sisl/multiwalker_v9.py)
- [pettingzoo/sisl/pursuit/pursuit.py](pettingzoo/sisl/pursuit/pursuit.py)
- [pettingzoo/sisl/pursuit/pursuit_base.py](pettingzoo/sisl/pursuit/pursuit_base.py)
- [pettingzoo/sisl/pursuit/utils/__init__.py](pettingzoo/sisl/pursuit/utils/__init__.py)
- [pettingzoo/sisl/pursuit/utils/agent_layer.py](pettingzoo/sisl/pursuit/utils/agent_layer.py)
- [pettingzoo/sisl/pursuit/utils/controllers.py](pettingzoo/sisl/pursuit/utils/controllers.py)
- [pettingzoo/sisl/pursuit/utils/discrete_agent.py](pettingzoo/sisl/pursuit/utils/discrete_agent.py)

</details>



This page covers the SISL (Social Intelligence and Structure Learning) environments in PettingZoo: **Pursuit** and **Multiwalker**. These environments focus on physics-based, continuous-space, and grid-based multi-agent coordination problems where agents must collaborate to achieve shared objectives.

```mermaid
graph TD
    subgraph "SISL Environments"
        P["Pursuit"]
        MW["Multiwalker"]
    end
    
    subgraph "Core Characteristics"
        C["Cooperative Mechanics"]
        SP["Shared / Personal Rewards"]
        PS["Physics & Grid Dynamics"]
        DA["Discrete Action Space (Pursuit)"]
        CA["Continuous Action Space (Multiwalker)"]
    end

    P --> C
    P --> SP
    P --> PS
    P --> DA

    MW --> C
    MW --> SP
    MW --> PS
    MW --> CA
```

Sources:
- [pettingzoo/sisl/pursuit/pursuit.py:1-112]()
- [pettingzoo/sisl/multiwalker/multiwalker.py:1-40]()

---

## Common Architecture and Utility Modules

SISL environments separate core simulation logic from the PettingZoo API interface (`AECEnv` and `ParallelEnv`). Base simulation classes manage state transitions, collision detection, and controllers, while wrapper classes adapt these into standard PettingZoo AEC and parallel loops.

```mermaid
classDiagram
    class AECEnv {
        +agents: list
        +possible_agents: list
        +agent_selection: str
        +reset(seed, options)
        +step(action)
        +observe(agent)
    }
    
    class raw_env_pursuit {
        +env: Pursuit
        +reset(seed, options)
        +step(action)
    }
    
    class Pursuit {
        +map_matrix: ndarray
        +pursuers: list
        +evaders: list
        +step(action)
    }
    
    class raw_env_multiwalker {
        +walkers: list
        +package: Box2D.Body
        +step(action)
    }
    
    class AgentLayer {
        +allies: list
        +global_state: ndarray
        +move_agent(idx, action)
        +get_state_matrix()
    }

    class DiscreteAgent {
        +current_pos: ndarray
        +step(action)
        +inbounds(x, y)
    }

    class BipedalWalker {
        +hull: Box2D.Body
        +legs: list
        +joints: list
    }

    AECEnv <|-- raw_env_pursuit
    AECEnv <|-- raw_env_multiwalker
    raw_env_pursuit --> Pursuit
    Pursuit --> AgentLayer
    AgentLayer --> DiscreteAgent
    raw_env_multiwalker --> BipedalWalker
```

Sources:
- [pettingzoo/sisl/pursuit/pursuit_base.py:18-193]()
- [pettingzoo/sisl/pursuit/pursuit.py:125-151]()
- [pettingzoo/sisl/multiwalker/multiwalker_base.py:54-205]()
- [pettingzoo/sisl/pursuit/utils/agent_layer.py:8-70]()
- [pettingzoo/sisl/pursuit/utils/discrete_agent.py:11-123]()

---

## Pursuit Environment

Pursuit is a grid-based predator-prey simulation where pursuing agents coordinate to surround and capture evaders [pettingzoo/sisl/pursuit/pursuit_base.py:40-62]().

### Key Classes and Modules

- **`Pursuit` (`pursuit_base.py`)**: Manages world matrices, agent layers, reward accumulation, and step execution [pettingzoo/sisl/pursuit/pursuit_base.py:18-171]().
- **`DiscreteAgent` (`discrete_agent.py`)**: Implements grid-based 2D agent dynamics, bounds checking, and movement actions [pettingzoo/sisl/pursuit/utils/discrete_agent.py:11-123]().
- **`AgentLayer` (`agent_layer.py`)**: Aggregates positions of agent cohorts into global state matrices [pettingzoo/sisl/pursuit/utils/agent_layer.py:8-70]().
- **`PursuitPolicy` & Subclasses (`controllers.py`)**: Implements `RandomPolicy` and `SingleActionPolicy` for evader and ally controllers [pettingzoo/sisl/pursuit/utils/controllers.py:10-34]().

```mermaid
graph TD
    subgraph "Pursuit Execution Flow"
        RE["raw_env.step(action)"] --> PB["Pursuit.step()"]
        PB --> AL["AgentLayer.move_agent()"]
        AL --> DA["DiscreteAgent.step(action)"]
        DA --> CM["Collision & Surround Check"]
        CM --> RW["Reward Calculation (tag_reward, catch_reward, urgency_reward)"]
    end
```

Sources:
- [pettingzoo/sisl/pursuit/pursuit_base.py:18-193]()
- [pettingzoo/sisl/pursuit/utils/controllers.py:10-34]()
- [pettingzoo/sisl/pursuit/utils/discrete_agent.py:11-123]()
- [pettingzoo/sisl/pursuit/utils/agent_layer.py:8-70]()

---

## Multiwalker Environment

Multiwalker simulates bipedal robots coordinating to carry a package across uneven terrain using Box2D physics [pettingzoo/sisl/multiwalker/multiwalker_base.py:4-15](), [pettingzoo/sisl/multiwalker/multiwalker.py:24-30]().

### Key Classes and Modules

- **`ContactDetector` (`multiwalker_base.py`)**: Subclasses Box2D `contactListener` to detect walker falls, ground contacts, and package drops [pettingzoo/sisl/multiwalker/multiwalker_base.py:54-91]().
- **`BipedalWalker` (`multiwalker_base.py`)**: Extends `Agent` to construct dynamic Box2D bodies representing robot hulls, legs, joints, and motors [pettingzoo/sisl/multiwalker/multiwalker_base.py:93-205]().

```mermaid
graph TD
    subgraph "Multiwalker Physics & Control"
        BW["BipedalWalker._reset()"] --> B2D["Box2D World Creation\n(Hull, Joints, Legs)"]
        B2D --> CD["ContactDetector.BeginContact() / EndContact()"]
        CD --> FS["Fallen Walkers & Package Drop Detection"]
        FS --> RW["Reward Calculation\n(forward_reward, fall_reward, terminate_reward)"]
    end
```

Sources:
- [pettingzoo/sisl/multiwalker/multiwalker_base.py:54-205]()
- [pettingzoo/sisl/multiwalker/multiwalker.py:24-38]()

---

## Usage Example

Both environments support both the AEC API and the Parallel API via wrapper utilities:

```python
from pettingzoo.sisl import pursuit_v6, multiwalker_v9

# Pursuit Parallel API Example
env = pursuit_v6.parallel_env(n_pursuers=8, n_evaders=30)
observations, infos = env.reset()

while env.agents:
    actions = {agent: env.action_space(agent).sample() for agent in env.agents}
    observations, rewards, terminations, truncations, infos = env.step(actions)
env.close()
```

Sources:
- [pettingzoo/sisl/pursuit/pursuit.py:115-122]()
- [pettingzoo/sisl/multiwalker_v9.py:1-8]()

---

# Page: Deprecated and Migrated Environments (MPE, MAgent)

# Deprecated and Migrated Environments (MPE, MAgent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_scripts/gen_envs_display.py](docs/_scripts/gen_envs_display.py)
- [pettingzoo/atari/__init__.py](pettingzoo/atari/__init__.py)
- [pettingzoo/butterfly/__init__.py](pettingzoo/butterfly/__init__.py)
- [pettingzoo/classic/__init__.py](pettingzoo/classic/__init__.py)
- [pettingzoo/magent/README.md](pettingzoo/magent/README.md)
- [pettingzoo/magent/__init__.py](pettingzoo/magent/__init__.py)
- [pettingzoo/mpe/README.md](pettingzoo/mpe/README.md)
- [pettingzoo/mpe/__init__.py](pettingzoo/mpe/__init__.py)
- [pettingzoo/sisl/__init__.py](pettingzoo/sisl/__init__.py)
- [pettingzoo/utils/deprecated_module.py](pettingzoo/utils/deprecated_module.py)
- [test/.test_durations](test/.test_durations)

</details>



## Purpose and Scope
This page documents how specific environment families (such as Multi-Particle Environments / MPE and MAgent) have been migrated from the core PettingZoo repository into standalone external packages (`mpe2` and `magent2`). It also details the internal deprecation machinery (`pettingzoo/utils/deprecated_module.py`), environment version suffix conventions (`_vN`), and the import errors or custom exceptions (`DeprecatedEnv`, `RemovedEnv`) encountered when accessing legacy or removed environments.

Sources: [pettingzoo/mpe/__init__.py:1-3](), [pettingzoo/magent/__init__.py:1-3](), [pettingzoo/utils/deprecated_module.py:1-100]()

---

## Migration of MPE and MAgent to External Packages

As PettingZoo evolves, several environment families have been decoupled from the core repository to be maintained as independent packages by the Farama Foundation. Specifically, MPE and MAgent were migrated to `mpe2` and `magent2` respectively.

### MPE (Multi-Particle Environments)
MPE has been moved into its own standalone package, **MPE2**. Attempting to import `pettingzoo.mpe` directly will raise an `ImportError` directing users to install `mpe2` and consult the documentation at `https://mpe2.farama.org/`.

```python
raise ImportError(
    "MPE has been moved into its own package: MPE2. Install with `pip install mpe2`. For other information on the MPE2 package, see https://mpe2.farama.org/."
)
```

Sources: [pettingzoo/mpe/__init__.py:1-3](), [pettingzoo/mpe/README.md:1]()

### MAgent
Similarly, MAgent has been moved into its own standalone package, **MAgent2**. Attempting to import `pettingzoo.magent` triggers an `ImportError` pointing to `magent2` and `https://magent2.farama.org/`.

```python
raise ImportError(
    "MAgent has been moved into its own package: MAgent2. Install with `pip install magent2`. For more information on the MAgent2 package, see https://magent2.farama.org/."
)
```

Sources: [pettingzoo/magent/__init__.py:1-3](), [pettingzoo/magent/README.md:1]()

```mermaid
graph TD
    UserImport["User Import Request"] --> CheckPackage{"Package Type?"}
    CheckPackage -->|"import pettingzoo.mpe"| MPEInit["pettingzoo/mpe/__init__.py"]
    CheckPackage -->|"import pettingzoo.magent"| MagentInit["pettingzoo/magent/__init__.py"]
    MPEInit --> RaiseMPE["Raise ImportError: mpe2 package required"]
    MagentInit --> RaiseMagent["Raise ImportError: magent2 package required"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for migrated MPE and MAgent packages.*

Sources: [pettingzoo/mpe/__init__.py:1-3](), [pettingzoo/magent/__init__.py:1-3]()

---

## The `deprecated_module` Handler

For environment families that retain backward compatibility or stub modules (such as Atari, Classic, Butterfly, and SISL), PettingZoo employs a dynamic attribute lookup mechanism via `__getattr__` and `deprecated_handler`.

### Core Classes and Functions

- `DeprecatedEnv`: A subclass of `ImportError` raised when attempting to instantiate an outdated version of an environment [pettingzoo/utils/deprecated_module.py:10-11]().
- `RemovedEnv`: A subclass of `AttributeError` raised when an environment has been entirely removed from PettingZoo [pettingzoo/utils/deprecated_module.py:35-36]().
- `DeprecatedModule`: A wrapper class that binds environment creation functions (`env`, `raw_env`, `parallel_env`, `manual_control`) to a callable that raises `DeprecatedEnv` pointing to the newer version [pettingzoo/utils/deprecated_module.py:39-50]().
- `is_env(env_name)`: Validates whether a string conforms to the `[a-zA-Z_]+_v[0-9]+` pattern [pettingzoo/utils/deprecated_module.py:52-53]().
- `deprecated_handler(env_name, module_path, module_name)`: Inspects package paths, detects missing modules, checks for removed environments in `REMOVED_ENVS`, and returns either a `DeprecatedModule` or executes/returns the requested module [pettingzoo/utils/deprecated_module.py:56-100]().

Sources: [pettingzoo/utils/deprecated_module.py:10-100]()

```mermaid
graph TD
    AttributeAccess["__getattr__(env_name)"] --> FindSpec["importlib.util.find_spec()"]
    FindSpec --> SpecFound{"Spec Found?"}
    SpecFound -->|Yes| ExecModule["spec.loader.exec_module(module)"]
    SpecFound -->|No| CheckIsEnv{"is_env(env_name)?"}
    CheckIsEnv -->|No| RaiseAttrErr["Raise AttributeError"]
    CheckIsEnv -->|Yes| CheckRemoved{"name in REMOVED_ENVS?"}
    CheckRemoved -->|Yes| RaiseRemoved["Raise RemovedEnv"]
    CheckRemoved -->|No| IterateModules["pkgutil.iter_modules(module_path)"]
    IterateModules --> CheckNewer{"Newer version exists?"}
    CheckNewer -->|Yes| ReturnDepMod["Return DeprecatedModule"]
    CheckNewer -->|No| RaiseAttrErr2["Raise AttributeError"]
```
*Figure 2: Control flow diagram of `deprecated_handler` resolving environment imports and version mismatches.*

Sources: [pettingzoo/utils/deprecated_module.py:56-100]()

---

## Version Suffix Conventions and Removed Environments

PettingZoo environment names follow a strict version suffix convention: `name_v{version}` (e.g., `chess_v6`). 

### Version Deprecation Flow
When a user attempts to import an older environment version (e.g., `_v2` when `_v3` is present):
1. `deprecated_handler` checks if `env_name` matches `is_env` [pettingzoo/utils/deprecated_module.py:64]()
2. It iterates through installed modules in the parent package path [pettingzoo/utils/deprecated_module.py:81]()
3. If an alternative version with a higher integer index exists, it constructs a `DeprecatedModule` instance [pettingzoo/utils/deprecated_module.py:85-86]()
4. Invoking `.env()` on the deprecated module raises `DeprecatedEnv`:
   ```python
   f"{name}_v{old_version} is now deprecated, use {name}_v{new_version} instead"
   ```
   [pettingzoo/utils/deprecated_module.py:41-44]()

### Removed Environments (`REMOVED_ENVS`)
Environments removed entirely from PettingZoo without a direct in-family upgrade path are mapped in `REMOVED_ENVS`. For example, `gin_rummy` was removed and redirects users to RLCard [pettingzoo/utils/deprecated_module.py:23-30](). Attempting access raises `RemovedEnv` (subclass of `AttributeError`) to ensure proper failure handling in tools like `pytest` [pettingzoo/utils/deprecated_module.py:33-36]().

Sources: [pettingzoo/utils/deprecated_module.py:23-50](), [pettingzoo/utils/deprecated_module.py:76-90]()

---

## Summary of Import and Migration Errors

| Module / Environment | Status | Error Raised | Remediation / Target Package |
|----------------------|--------|--------------|------------------------------|
| `pettingzoo.mpe` | Migrated | `ImportError` | Install `mpe2` (`pip install mpe2`) |
| `pettingzoo.magent` | Migrated | `ImportError` | Install `magent2` (`pip install magent2`) |
| Old Environment Versions (`_vN`) | Deprecated | `DeprecatedEnv` (on instantiation) | Update import to latest version `_v(N+1)` |
| `gin_rummy` | Removed | `RemovedEnv` (`AttributeError`) | Use underlying RLCard implementation |

Sources: [pettingzoo/mpe/__init__.py:1-3](), [pettingzoo/magent/__init__.py:1-3](), [pettingzoo/utils/deprecated_module.py:10-36](), [pettingzoo/utils/deprecated_module.py:41-44]()

---

Sources:
- [pettingzoo/mpe/__init__.py:1-3]()
- [pettingzoo/magent/__init__.py:1-3]()
- [pettingzoo/utils/deprecated_module.py:1-100]()
- [pettingzoo/mpe/README.md:1]()
- [pettingzoo/magent/README.md:1]()

---

# Page: Utility Functions and Wrappers

# Utility Functions and Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/utils.md](docs/api/utils.md)
- [docs/api/wrappers.md](docs/api/wrappers.md)
- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [docs/api/wrappers/shimmy_wrappers.md](docs/api/wrappers/shimmy_wrappers.md)
- [docs/api/wrappers/supersuit_wrappers.md](docs/api/wrappers/supersuit_wrappers.md)
- [docs/content/environment_creation.md](docs/content/environment_creation.md)
- [pettingzoo/utils/agent_selector.py](pettingzoo/utils/agent_selector.py)
- [pettingzoo/utils/capture_stdout.py](pettingzoo/utils/capture_stdout.py)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)

</details>



This page provides an overview of the utilities and wrapper library shipped in `pettingzoo/utils`. These components are designed to enhance, validate, transform, and evaluate multi-agent environments, bridging core APIs with custom training logic. 

For detailed information, see the child pages:
- [Environment Wrappers](#4.1) — Core validation wrappers (`OrderEnforcingWrapper`, `TerminateIllegalWrapper`, `AssertOutOfBoundsWrapper`, `ClipOutOfBoundsWrapper`, `CaptureStdoutWrapper`), observation/action transforms, recording, and multi-episode wrappers.
- [Agent Selection and Management](#4.2) — `AgentSelector`, `agent_iter()`, agent lifecycle management (`possible_agents` vs `agents`), and dynamic agent creation/removal.
- [Observation and Action Spaces](#4.3) — Gymnasium space usage, action masks, state spaces, observation saving, and evaluation helpers like `random_demo()` and `average_total_reward()`.

## Overview of Utilities and Wrappers

```mermaid
graph TD
    subgraph "PettingZoo Utilities and Wrappers"
        wrappers["Environment Wrappers<br>pettingzoo/utils/wrappers"]
        agent_mgmt["Agent Management<br>AgentSelector"]
        env_eval["Environment Evaluation<br>random_demo, average_total_reward, save_observation"]
    end
    
    subgraph "Child Topics"
        c1["4.1 Environment Wrappers<br>Transforms & Validation"]
        c2["4.2 Agent Selection and Management<br>Agent Iteration & Lifecycle"]
        c3["4.3 Observation and Action Spaces<br>Gymnasium Spaces & Helpers"]
    end
    
    wrappers --> c1
    agent_mgmt --> c2
    env_eval --> c3
```

Sources: [pettingzoo/utils/wrappers/__init__.py:1-91](), [pettingzoo/utils/agent_selector.py:9-78]()

---

## 4.1 Environment Wrappers

PettingZoo provides base wrapper classes (`BaseWrapper` and `BaseParallelWrapper`) as well as a rich collection of transformation and validation wrappers. Wrappers allow users to modify environment behaviors cleanly without altering underlying game code.

For complete details on core validation wrappers, base classes, observation/action transform wrappers (such as padding, dtype conversion, reshaping, rescaling, color reduction, max observation, scaling actions, sticky actions, clipping rewards, and NaN-to-zero replacements), and recording/multi-episode wrappers, see [Environment Wrappers](#4.1).

Sources: [pettingzoo/utils/wrappers/__init__.py:1-91](), [docs/api/wrappers/pz_wrappers.md:1-160]()

---

## 4.2 Agent Selection and Management

Managing turn-taking order in Agent Environment Cycle (AEC) environments and tracking active versus possible agents is handled by built-in utilities like `AgentSelector` and standard iterator protocols (`agent_iter()`).

For details on how agent selection works internally, managing `possible_agents` versus `agents`, and patterns for dynamic agent creation and removal, see [Agent Selection and Management](#4.2).

Sources: [pettingzoo/utils/agent_selector.py:9-78](), [docs/content/environment_creation.md:75-112]()

---

## 4.3 Observation and Action Spaces

PettingZoo environments integrate tightly with Gymnasium spaces, supporting `Box`, `Discrete`, and composite structures. Helper utilities facilitate inspection, debugging, observation persistence, and baseline evaluation.

For details on Gymnasium space usage, action masks, state spaces, observation saving via `save_observation()`, and evaluation helpers (`random_demo()`, `average_total_reward()`), see [Observation and Action Spaces](#4.3).

Sources: [docs/api/utils.md:1-214](), [pettingzoo/utils/capture_stdout.py:5-30]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)

</details>



Environment wrappers in PettingZoo provide a modular way to modify or enhance environment behavior without changing underlying implementations. They inherit from base wrapper classes and implement standard interfaces, allowing them to be stacked or combined [pettingzoo/utils/wrappers/base.py:12-16](), [pettingzoo/utils/wrappers/base_parallel.py:12-12](). 

This page covers core validation wrappers and base wrapper design. For observation and action transforms, see [Observation and Action Transform Wrappers](#4.1.1). For recording and multi-episode wrappers, see [Recording and Multi-Episode Wrappers](#4.1.2).

Sources: [pettingzoo/utils/wrappers/base.py:12-16](), [pettingzoo/utils/wrappers/base_parallel.py:12-12]()

## Base Wrapper Architecture

PettingZoo provides two foundational wrapper classes: `BaseWrapper` for AEC environments [pettingzoo/utils/wrappers/base.py:12-16]() and `BaseParallelWrapper` for parallel environments [pettingzoo/utils/wrappers/base_parallel.py:12-12](). These classes delegate environment methods (`step`, `reset`, `render`, `observe`, etc.) to the underlying environment instance (`self.env`) while intercepting attribute access through `__getattr__`.

```mermaid
classDiagram
    title "Wrapper Hierarchy from Code Entities to Base Classes"
    class BaseWrapper {
        +__init__(env: AECEnv)
        +__getattr__(name: str)
        +step(action: ActionType)
        +reset(seed, options)
    }
    class BaseParallelWrapper {
        +__init__(env: ParallelEnv)
        +__getattr__(name: str)
        +step(actions: dict)
        +reset(seed, options)
    }
    class AECEnv {
        <<interface>>
    }
    class ParallelEnv {
        <<interface>>
    }
    BaseWrapper --|> AECEnv : "inherits"
    BaseParallelWrapper --|> ParallelEnv : "inherits"
```
Sources: [pettingzoo/utils/wrappers/base.py:12-68](), [pettingzoo/utils/wrappers/base_parallel.py:12-64]()

## Core Validation and Utility Wrappers

PettingZoo ships with several core validation wrappers in `pettingzoo/utils/wrappers/` that enforce correct usage patterns, handle illegal moves, and validate actions.

### OrderEnforcingWrapper
`OrderEnforcingWrapper` ensures that environment methods and property accesses follow the correct temporal sequence [pettingzoo/utils/wrappers/order_enforcing.py:20-30](). For example, accessing `rewards`, `terminations`, or calling `step()` before `reset()` raises an `AttributeError` or assertion error via `EnvLogger` [pettingzoo/utils/wrappers/order_enforcing.py:43-68]().

Sources: [pettingzoo/utils/wrappers/order_enforcing.py:20-113]()

### TerminateIllegalWrapper
`TerminateIllegalWrapper` automatically terminates an episode when an agent attempts an illegal action (determined using `action_mask` from observation or info dicts) [pettingzoo/utils/wrappers/terminate_illegal.py:12-85](). The illegal agent receives an `illegal_reward`, while other agents receive `0` [pettingzoo/utils/wrappers/terminate_illegal.py:78-83]().

Sources: [pettingzoo/utils/wrappers/terminate_illegal.py:12-88]()

### AssertOutOfBoundsWrapper and ClipOutOfBoundsWrapper
- `AssertOutOfBoundsWrapper` checks that actions passed to `step()` fall within the agent's `action_space`, raising an `AssertionError` otherwise [pettingzoo/utils/wrappers/assert_out_of_bounds.py:9-29]().
- `ClipOutOfBoundsWrapper` is used for continuous `Box` action spaces; it clips out-of-bounds actions to space limits and emits a warning using `EnvLogger` [pettingzoo/utils/wrappers/clip_out_of_bounds.py:14-52]().

Sources: [pettingzoo/utils/wrappers/assert_out_of_bounds.py:9-29](), [pettingzoo/utils/wrappers/clip_out_of_bounds.py:14-53]()

### CaptureStdoutWrapper
`CaptureStdoutWrapper` wraps terminal-printing environments to provide an `ansi` render mode by capturing standard output via `capture_stdout()` [pettingzoo/utils/wrappers/capture_stdout.py:8-35]().

Sources: [pettingzoo/utils/wrappers/capture_stdout.py:8-38]()

```mermaid
flowchart TD
    title "Validation Flow with Code Entities"
    A["OrderEnforcingWrapper.step()"] --> B["TerminateIllegalWrapper.step()"]
    B --> C{"action in action_space?"}
    C -- "No / Illegal" --> D["EnvLogger.warn_on_illegal_move()"]
    C -- "Yes" --> E["BaseWrapper.step()"]
    D --> F["Terminate Episode / Assign illegal_reward"]
```
Sources: [pettingzoo/utils/wrappers/order_enforcing.py:66-74](), [pettingzoo/utils/wrappers/terminate_illegal.py:49-88](), [pettingzoo/utils/env_logger.py:66-70]()

## Child Page Overview

For specialized transformations and multi-episode execution wrappers, refer to the dedicated child pages:
- **Observation and Action Transform Wrappers**: Details padding, dtype, reshape, rescale, color reduction, max observation, scale action, sticky action, clip reward, nan-zeros wrappers and their tests. For details, see [Observation and Action Transform Wrappers](#4.1.1).
- **Recording and Multi-Episode Wrappers**: Details `RecordVideo`, `RecordVideoParallel`, `MultiEpisodeEnv`, and `MultiEpisodeParallelEnv` wrappers, usage, and tests. For details, see [Recording and Multi-Episode Wrappers](#4.1.2).

Sources: [pettingzoo/utils/wrappers/__init__.py:1-91]()

---

# Page: Observation and Action Transform Wrappers

# Observation and Action Transform Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/agent_indicator.py](pettingzoo/utils/wrappers/agent_indicator.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/color_reduction.py](pettingzoo/utils/wrappers/color_reduction.py)
- [pettingzoo/utils/wrappers/dtype.py](pettingzoo/utils/wrappers/dtype.py)
- [pettingzoo/utils/wrappers/max_observation.py](pettingzoo/utils/wrappers/max_observation.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [pettingzoo/utils/wrappers/rescale_observation.py](pettingzoo/utils/wrappers/rescale_observation.py)
- [pettingzoo/utils/wrappers/reshape.py](pettingzoo/utils/wrappers/reshape.py)
- [pettingzoo/utils/wrappers/scale_action.py](pettingzoo/utils/wrappers/scale_action.py)
- [pettingzoo/utils/wrappers/sticky_action.py](pettingzoo/utils/wrappers/sticky_action.py)
- [test/agent_indicator_test.py](test/agent_indicator_test.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/color_reduction_test.py](test/color_reduction_test.py)
- [test/dtype_test.py](test/dtype_test.py)
- [test/max_observation_test.py](test/max_observation_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)
- [test/pad_observations_test.py](test/pad_observations_test.py)
- [test/rescale_observation_test.py](test/rescale_observation_test.py)
- [test/reshape_test.py](test/reshape_test.py)
- [test/scale_action_test.py](test/scale_action_test.py)
- [test/sticky_action_test.py](test/sticky_action_test.py)

</details>



## Purpose and Scope

This section details the observation, action, and reward transform wrappers provided in `pettingzoo.utils.wrappers` [pettingzoo/utils/wrappers/__init__.py:1-91](). These utility wrappers adapt multi-agent environment spaces and states to match the uniform requirements of standard reinforcement learning algorithms (often ported from SuperSuit). Wrappers are implemented for both the AEC (Agent Environment Cycle) API and the Parallel API, featuring corresponding parallel class variants [docs/api/wrappers/pz_wrappers.md:102-109]().

---

## Observation Transformation Wrappers

Observation wrappers modify agent observations and observation spaces prior to exposing them to user policies. Both AEC and Parallel variants exist for each transformation type [pettingzoo/utils/wrappers/__init__.py:1-52]().

### 1. Padding Observations (`PadObservationsV1` & `PadObservationsParallelV1`)
Pads individual agent observation spaces up to a shared common space based on `possible_agents` [pettingzoo/utils/wrappers/pad_observations.py:85-165](). 
* **Box Spaces:** Computes the maximum shape dimensions across all agent observation spaces and pads arrays with zeros at the end of every axis [pettingzoo/utils/wrappers/pad_observations.py:58-71, 85-92](). Requires identical dtypes and dimensionalities [pettingzoo/utils/wrappers/pad_observations.py:31-40]().
* **Discrete Spaces:** Computes a encompassing `Discrete` range (`min` to `max`), passing observations through unchanged [pettingzoo/utils/wrappers/pad_observations.py:52-56, 88-91]().

### 2. Dtype Conversion (`DtypeObservationV1` & `DtypeObservationParallelV1`)
Casts observations and observation spaces to a target `numpy` data type (e.g., `np.float32`) [test/dtype_test.py:155-175](). Validates bounds and safely converts arrays during `observe()`, `reset()`, and `step()` [test/dtype_test.py:178-211]().

### 3. Reshaping (`ReshapeObservationV1` & `ReshapeObservationParallelV1`)
Reshapes observation arrays and their underlying `Box` spaces to a specified target shape [test/reshape_test.py:170-184](). Preserves per-element bounds by reshaping `low` and `high` arrays directly rather than flattening them [test/reshape_test.py:190-195]().

### 4. Rescaling (`RescaleObservationV1` & `RescaleObservationParallelV1`)
Linearly rescales float `Box` observations from their native `[low, high]` range into a target range (default `[0.0, 1.0]`) [pettingzoo/utils/wrappers/rescale_observation.py:75-152](). Computes arithmetic in `float64` to prevent overflow and clips outputs to guarantee adherence to the rescaled space [pettingzoo/utils/wrappers/rescale_observation.py:44-73]().

### 5. Color Reduction (`ColorReductionObservationV1` & `ColorReductionObservationParallelV1`)
Reduces 3D RGB image observation spaces `(H, W, 3)` down to 2D channels `(H, W)` [pettingzoo/utils/wrappers/color_reduction.py:46-104]().
* **Modes:** Supports `"full"` (grayscale luminance conversion using weights `[0.299, 0.587, 0.114]` cast to `uint8`), `"R"`, `"G"`, and `"B"` (extracting specific channels while preserving input dtype) [pettingzoo/utils/wrappers/color_reduction.py:13-27, 46-52]().

### 6. Maximum Observation (`MaxObservationV1` & `MaxObservationParallelV1`)
Maintains a rolling buffer or stack of recent observations (e.g., frame-stacking via elementwise maximum over consecutive frames) to capture temporal dynamics in environments like Atari [pettingzoo/utils/wrappers/__init__.py:19-22]().

### 7. NaN Zeros (`NanZerosV1` & `NanZerosParallelV1`)
Replaces any `NaN` values present in observation arrays with zeros, ensuring numerical stability for downstream policy gradient algorithms [pettingzoo/utils/wrappers/__init__.py:25-25]().

### 8. Agent Indicators (`AgentIndicatorV1` & `AgentIndicatorParallelV1`)
Appends a one-hot vector or scalar agent identifier directly to agent observation spaces, allowing policies to distinguish between symmetric agents in cooperative/competitive settings [test/agent_indicator_test.py:51-92]().

```mermaid
graph TD
    A[NaturalLanguageObservationSpace] -->|WrappedBy| B[ColorReductionObservationV1]
    B -->|OutputsGrayscale| C[PadObservationsV1]
    C -->|SharedPaddedSpace| D[RescaleObservationV1]
    D -->|NormalizedFloatBox| E[CodeEntitySpace:Box(0.0,1.0)]

    subgraph "Observation Transforms"
    B
    C
    D
    end
```
*Sources: [pettingzoo/utils/wrappers/pad_observations.py:1-130](), [pettingzoo/utils/wrappers/color_reduction.py:46-90](), [pettingzoo/utils/wrappers/rescale_observation.py:75-133]()*

---

## Action Transformation Wrappers

Action wrappers modify the actions passed from agents into the environment, or alter action space definitions.

### 1. Action Space Padding (`PadActionSpaceV1` & `PadActionSpaceParallelV1`)
Pads discrete or continuous action spaces across heterogeneous agents so that all agents share identical action space dimensions and bounds [pettingzoo/utils/wrappers/__init__.py:27-30]().

### 2. Action Scaling (`ScaleActionV1` & `ScaleActionParallelV1`)
Scales continuous action spaces by a multiplicative factor [test/scale_action_test.py:128-144](). When agents submit actions, the wrapper divides incoming actions by the scaling factor before forwarding them to the inner environment [test/scale_action_test.py:188-196]().

### 3. Sticky Actions (`StickyActionV1` & `StickyActionParallelV1`)
Introduces stochastic environment dynamics by repeating an agent's previous action with a given probability (sticky action parameter) instead of executing the newly provided action [pettingzoo/utils/wrappers/__init__.py:49-52]().

```mermaid
graph TD
    A[PolicyActionDict] -->|PassedTo| B[ScaleActionParallelV1]
    B -->|RescaledAction| C[StickyActionParallelV1]
    C -->|StochasticRepeat| D[CodeEntityEnv:ParallelEnv.step]

    subgraph "Action Transforms"
    B
    C
    end
```
*Sources: [pettingzoo/utils/wrappers/__init__.py:45-52](), [test/scale_action_test.py:128-206]()*

---

## Reward Transformation Wrappers

### Clip Reward (`ClipRewardV1` & `ClipRewardParallelV1`)
clips agent reward values elementwise within a specified lower and upper bound (e.g., `[-1.0, 1.0]`) to stabilize value function training in deep reinforcement learning architectures [pettingzoo/utils/wrappers/__init__.py:10-10]().

---

## Wrapper Test Suites

PettingZoo includes comprehensive test modules verifying wrapper correctness against dummy AEC and Parallel environments:
* **Dtype Tests (`test/dtype_test.py`)**: Asserts space casting, observation array dtypes, and reset/step behavior [test/dtype_test.py:153-211]().
* **Rescale Tests (`test/rescale_observation_test.py`)**: Validates boundary scaling, floating-point precision handling (`float32` vs `float64`), and midpoint correctness [test/rescale_observation_test.py:145-208]().
* **Reshape Tests (`test/reshape_test.py`)**: Confirms shape modifications and ensures per-element `Box` bounds are correctly reshaped without collapse [test/reshape_test.py:170-195]().
* **Color Reduction Tests (`test/color_reduction_test.py`)**: Verifies luminance calculation formulas and single-channel extraction (`"R"`, `"G"`, `"B"`) [test/color_reduction_test.py:144-198]().
* **Padding Tests (`test/pad_observations_test.py`)**: Checks uniform shared space generation and zero-padding placement along the tail of array axes [test/pad_observations_test.py:133-204]().
* **Scale Action Tests (`test/scale_action_test.py`)**: Validates action boundary transformations and division logic during environment stepping [test/scale_action_test.py:128-196]().
* **Agent Indicator Tests (`test/agent_indicator_test.py`)**: Asserts correct concatenation of indicator vectors and type-only mode constraints [test/agent_indicator_test.py:51-128]().

*Sources: [test/dtype_test.py:1-213](), [test/rescale_observation_test.py:1-211](), [test/reshape_test.py:1-214](), [test/color_reduction_test.py:1-198](), [test/pad_observations_test.py:1-206](), [test/scale_action_test.py:1-206](), [test/agent_indicator_test.py:1-143]()*

---

# Page: Recording and Multi-Episode Wrappers

# Recording and Multi-Episode Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers/record_video.md](docs/api/wrappers/record_video.md)
- [pettingzoo/utils/wrappers/multi_episode_env.py](pettingzoo/utils/wrappers/multi_episode_env.py)
- [pettingzoo/utils/wrappers/multi_episode_parallel_env.py](pettingzoo/utils/wrappers/multi_episode_parallel_env.py)
- [pettingzoo/utils/wrappers/record_video.py](pettingzoo/utils/wrappers/record_video.py)
- [pettingzoo/utils/wrappers/record_video_parallel.py](pettingzoo/utils/wrappers/record_video_parallel.py)
- [test/wrapper_record_video_test.py](test/wrapper_record_video_test.py)
- [test/wrapper_test.py](test/wrapper_test.py)

</details>



## Purpose and Scope

This page covers the technical implementation, data flow, and usage of PettingZoo's video recording and multi-episode environment wrappers. These utilities are located in `pettingzoo/utils/wrappers/` and provide automated video rendering capture via MoviePy (`RecordVideo` [pettingzoo/utils/wrappers/record_video.py:19](), `RecordVideoParallel` [pettingzoo/utils/wrappers/record_video_parallel.py:19]()) and automatic multi-episode chaining for evaluation and training workflows (`MultiEpisodeEnv` [pettingzoo/utils/wrappers/multi_episode_env.py:12](), `MultiEpisodeParallelEnv` [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:12]()).

---

## 1. Video Recording Wrappers (`RecordVideo` & `RecordVideoParallel`)

The video recording wrappers intercept environment execution to record visual renderings as MP4 files. `RecordVideo` is designed for Agent Environment Cycle (AEC) environments inheriting from `BaseWrapper` [pettingzoo/utils/wrappers/record_video.py:19](), while `RecordVideoParallel` targets parallel environments inheriting from `BaseParallelWrapper` [pettingzoo/utils/wrappers/record_video_parallel.py:19]().

### Implementation Details

1. **Render Mode Validation**: Upon initialization, both wrappers inspect `env.render_mode`. If the mode is `None`, `"human"`, or `"ansi"`, a `ValueError` is raised, because recording requires an image-producing render mode such as `"rgb_array"` [pettingzoo/utils/wrappers/record_video.py:61-65](), [pettingzoo/utils/wrappers/record_video_parallel.py:61-65]().
2. **Dependency Check**: Both classes verify that `moviepy` is installed. If import fails, a `DependencyNotInstalled` exception prompts the user to install optional dependencies (`pip install "pettingzoo[other]"`) [pettingzoo/utils/wrappers/record_video.py:102-107](), [pettingzoo/utils/wrappers/record_video_parallel.py:102-107]().
3. **Triggers**: Users can supply `episode_trigger` and `step_trigger` callables. If both are `None`, a default cubic progression schedule is used for episodes (`episode_id` cubed milestones or every 1000 episodes) [pettingzoo/utils/wrappers/record_video.py:67-73](), [pettingzoo/utils/wrappers/record_video_parallel.py:67-73]().
4. **Frame Capture**: During `step()` and `reset()`, `_capture_frame()` calls `self.env.render()` and appends the resulting NumPy image array to `self.recorded_frames` [pettingzoo/utils/wrappers/record_video.py:109-125](), [pettingzoo/utils/wrappers/record_video_parallel.py:109-125](). When recording stops, frames are compiled and written to disk.

### Diagram: Video Recording Data Flow

```mermaid
graph TD
  UserCall["UserCallsEnvStep"] --> StepMethod["RecordVideo.step / RecordVideoParallel.step"]
  StepMethod --> CheckTrigger{"step_trigger or episode_trigger matches?"}
  CheckTrigger -->|Yes| StartRec["start_recording()"]
  CheckTrigger -->|No| CheckActive{"self.recording is True?"}
  StartRec --> CheckActive
  CheckActive -->|Yes| CaptureFrame["_capture_frame() -> env.render()"]
  CaptureFrame --> AppendFrame["self.recorded_frames.append(frame)"]
  AppendFrame --> CheckLength{"len(frames) > video_length?"}
  CheckLength -->|Yes| StopRec["stop_recording() -> Write MP4"]
  CheckLength -->|No| Continue["Continue Execution"]
  CheckActive -->|No| Continue
```

Sources: `pettingzoo/utils/wrappers/record_video.py`, `pettingzoo/utils/wrappers/record_video_parallel.py`, `test/wrapper_record_video_test.py`

---

## 2. Multi-Episode Wrappers (`MultiEpisodeEnv` & `MultiEpisodeParallelEnv`)

When evaluating reinforcement learning agents, it is often convenient to run an environment across multiple episodes automatically without requiring explicit manual calls to `reset()` in the evaluation loop. `MultiEpisodeEnv` and `MultiEpisodeParallelEnv` encapsulate this behavior.

### Implementation Details

1. **Validation**: Both wrappers verify that `num_episodes >= 1` during initialization, raising a `ValueError` if non-positive integers are passed [pettingzoo/utils/wrappers/multi_episode_env.py:39-40](), [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:41-42]().
2. **Automatic Reset**: 
   - In `MultiEpisodeEnv.step()`, when `self.env.agents` is empty (indicating episode completion), the wrapper checks if `self._episodes_elapsed >= self._num_episodes`. If target episodes are met, truncations are set to `True` for all agents. Otherwise, `_episodes_elapsed` increments, the seed advances (`self._seed = self._seed + 1`), and `super().reset()` is automatically invoked [pettingzoo/utils/wrappers/multi_episode_env.py:75-88]().
   - In `MultiEpisodeParallelEnv.step()`, a similar check on `self.agents` triggers an automatic reset and seed increment if more episodes remain, replacing the observation and info dictionaries [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:99-118]().
3. **Non-Markovian Nature**: Because the environment resets transparently under the hood when an episode finishes, the resulting wrapper stack is non-Markovian across the automatic reset boundary [pettingzoo/utils/wrappers/multi_episode_env.py:16-19](), [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:16-19]().

### Diagram: Multi-Episode Wrapper Control Flow

```mermaid
graph TD
  StepCall["MultiEpisodeEnv.step() / MultiEpisodeParallelEnv.step()"] --> CheckAgents{"self.env.agents is empty?"}
  CheckAgents -->|No| ReturnStep["Return observation, reward, termination, truncation, info"]
  CheckAgents -->|Yes| CheckCount{"_episodes_elapsed >= _num_episodes?"}
  CheckCount -->|Yes| SetTrunc["Force truncations = True for remaining agents"]
  CheckCount -->|No| Increment["_episodes_elapsed += 1, _seed += 1"]
  Increment --> InternalReset["super().reset(seed=self._seed)"]
  InternalReset --> ReturnStep
```

Sources: `pettingzoo/utils/wrappers/multi_episode_env.py`, `pettingzoo/utils/wrappers/multi_episode_parallel_env.py`, `test/wrapper_test.py`

---

## 3. Wrapper Testing and Validation

Test suites in `test/wrapper_test.py` and `test/wrapper_record_video_test.py` validate the correct behavior of recording and multi-episode wrappers.

### Test Coverage Summary

- **Multi-Episode AEC and Parallel Tests**: `test_multi_episode_env_wrapper` and `test_multi_episode_parallel_env_wrapper` verify that wrapping environments with `num_episodes=N` yields precisely `N * episode_length` total steps before concluding [test/wrapper_test.py:18-76]().
- **Non-Positive Episode Rejection**: Ensures initializing multi-episode wrappers with `0` or negative values correctly raises `ValueError` [test/wrapper_test.py:79-95]().
- **Video Filename Generation**: `test_video_folder_and_filenames_base` and `test_video_folder_and_filenames_parallel` check that expected `.mp4` video files are created matching `step_trigger` and `episode_trigger` conditions [test/wrapper_record_video_test.py:13-79]().
- **Incompatible Render Mode Handling**: Confirms that initializing `RecordVideo` or `RecordVideoParallel` on environments with `render_mode=None` raises a clean `ValueError` referencing image-producing render modes [test/wrapper_record_video_test.py:81-110]().

Sources: `test/wrapper_test.py`, `test/wrapper_record_video_test.py`

---

# Page: Agent Selection and Management

# Agent Selection and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/utils.md](docs/api/utils.md)
- [docs/api/wrappers.md](docs/api/wrappers.md)
- [docs/api/wrappers/shimmy_wrappers.md](docs/api/wrappers/shimmy_wrappers.md)
- [docs/api/wrappers/supersuit_wrappers.md](docs/api/wrappers/supersuit_wrappers.md)
- [docs/content/environment_creation.md](docs/content/environment_creation.md)
- [pettingzoo/sisl/pursuit/utils/agent_utils.py](pettingzoo/sisl/pursuit/utils/agent_utils.py)
- [pettingzoo/test/example_envs/generated_agents_env_v0.py](pettingzoo/test/example_envs/generated_agents_env_v0.py)
- [pettingzoo/test/example_envs/generated_agents_parallel_v0.py](pettingzoo/test/example_envs/generated_agents_parallel_v0.py)
- [pettingzoo/utils/agent_selector.py](pettingzoo/utils/agent_selector.py)
- [pettingzoo/utils/capture_stdout.py](pettingzoo/utils/capture_stdout.py)

</details>



This page details the implementation of agent selection, iteration, lifecycle management, and dynamic agent creation/removal patterns in PettingZoo environments. It covers both sequential (AEC) and simultaneous (Parallel) execution models, focusing on how environments track active versus potential agents.

---

## Core Agent Concepts: `possible_agents` vs `agents`

PettingZoo environments explicitly differentiate between the full set of agents that *can* exist throughout any episode and the subset of agents that are *currently active*.

- `possible_agents`: A fixed list of all agent identifiers that may participate across an entire episode. This list remains constant after environment initialization or `reset()`.
- `agents`: A dynamic list of agent identifiers currently active in the environment. During execution, agents can be added or removed from this list, as implemented in dynamic environments [pettingzoo/test/example_envs/generated_agents_env_v0.py:80-99]() and [pettingzoo/test/example_envs/generated_agents_parallel_v0.py:98-101]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Agent State Concept"]
        PN["All Potential Agents"] -->|Initialized via reset| AN["Currently Active Agents"]
        AN -->|Terminated or Truncated| RM["Removed from Environment"]
    end

    subgraph CodeEntitySpace["Environment Attributes"]
        PA["possible_agents list"] -->|Defines pool| AG["agents list"]
        AG -->|Filtered by step execution| TR["terminations & truncations dicts"]
    end

    PN -.-> PA
    AN -.-> AG
    RM -.-> TR

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: [pettingzoo/test/example_envs/generated_agents_env_v0.py:80-99](), [pettingzoo/test/example_envs/generated_agents_parallel_v0.py:98-101]()

---

## The `AgentSelector` Utility

In Agent Environment Cycle (AEC) environments, agents take turns sequentially. The `AgentSelector` class [pettingzoo/utils/agent_selector.py:9-67]() manages this ordered rotation.

### Class Structure and Methods

The `AgentSelector` class maintains an ordered list of agents and tracks the active selection index:
- `__init__(agent_order)` [pettingzoo/utils/agent_selector.py:30-31](): Initializes the selector with a list of agent identifiers.
- `reinit(agent_order)` [pettingzoo/utils/agent_selector.py:33-38](): Reinitializes `self.agent_order`, resetting `self._current_agent` and `self.selected_agent`.
- `reset()` [pettingzoo/utils/agent_selector.py:39-42](): Resets the rotation to the beginning of `agent_order` and returns the first agent.
- `next()` [pettingzoo/utils/agent_selector.py:44-48](): Advances `self._current_agent` modulo the length of `agent_order` and updates `self.selected_agent`.
- `is_last()` [pettingzoo/utils/agent_selector.py:50-52]() / `is_first()` [pettingzoo/utils/agent_selector.py:54-56](): Boolean checks comparing `self.selected_agent` against the boundaries of `self.agent_order`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Turn Rotation Logic"]
        N1["Advance to Next Player"] --> N2["Check if Last Player"]
        N3["Reset Turn Cycle"] --> N4["Get Initial Player"]
    end

    subgraph CodeEntitySpace["AgentSelector Methods"]
        S1["AgentSelector.next()"] --> S2["AgentSelector.is_last()"]
        S3["AgentSelector.reset()"] --> S4["AgentSelector.reinit()"]
    end

    N1 -.-> S1
    N2 -.-> S2
    N3 -.-> S3
    N4 -.-> S4

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: [pettingzoo/utils/agent_selector.py:9-56](), [docs/content/environment_creation.md:83-96]()

---

## Agent Iteration via `agent_iter()`

AEC environments provide the `agent_iter()` method to expose an iterator yielding the currently selected agent on each step. Internally, environments coordinate with `AgentSelector` to yield control to `env.agent_selection`.

```python
env.reset()
for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    action = None if (termination or truncation) else policy(observation)
    env.step(action)
```

Sources: [docs/api/utils.md:95-121](), [docs/api/utils.md:166-178]()

---

## Dynamic Agent Creation and Removal Patterns

Environments such as `generated_agents_env_v0` [pettingzoo/test/example_envs/generated_agents_env_v0.py:20-161]() and `generated_agents_parallel_v0` [pettingzoo/test/example_envs/generated_agents_parallel_v0.py:24-160]() support dynamic agent creation and removal during an episode.

### Spawning Agents at Runtime
When an environment creates new agents mid-episode, it must dynamically update several internal structures:
1. Append the new agent name to `self.agents` [pettingzoo/test/example_envs/generated_agents_env_v0.py:69]().
2. Initialize status dictionaries (`self.terminations`, `self.truncations`, `self.rewards`, `self._cumulative_rewards`, `self.infos`) [pettingzoo/test/example_envs/generated_agents_env_v0.py:70-74]().
3. In AEC environments, reinitialize or update the `AgentSelector` instance to incorporate the new agent ordering [pettingzoo/test/example_envs/generated_agents_env_v0.py:100-101]().

### Removing Agents at Runtime
In parallel dynamic environments, agents are filtered out of `self.agents` upon termination or truncation:
```python
self.agents = [
    agent
    for agent in self.agents
    if not (all_truncations[agent] or all_terminations[agent])
]
```
[pettingzoo/test/example_envs/generated_agents_parallel_v0.py:141-145]()

Sources: [pettingzoo/test/example_envs/generated_agents_env_v0.py:65-75](), [pettingzoo/test/example_envs/generated_agents_parallel_v0.py:141-145]()

---

# Page: Observation and Action Spaces

# Observation and Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pettingzoo/utils/average_total_reward.py](pettingzoo/utils/average_total_reward.py)
- [pettingzoo/utils/random_demo.py](pettingzoo/utils/random_demo.py)
- [pettingzoo/utils/save_observation.py](pettingzoo/utils/save_observation.py)
- [test/api_spaces_test.py](test/api_spaces_test.py)

</details>



## Purpose and Scope

This page explains the observation and action spaces in PettingZoo, which define how agents perceive and interact with multi-agent environments. Observation spaces determine what information agents receive from the environment, while action spaces define what actions agents can take. Additionally, this page covers state spaces, observation saving utilities (`save_observation`), simulation utilities (`random_demo` and `average_total_reward`), and space validation tests.

For information about agents in PettingZoo, see [Agent Selection and Management](#4.2). For information about environment wrappers that validate actions against action spaces, see [Environment Wrappers](#4.1).

Sources:
- [pettingzoo/utils/random_demo.py:11-43]()
- [pettingzoo/utils/average_total_reward.py:11-48]()
- [pettingzoo/utils/save_observation.py:33-61]()

## Overview of Spaces

In PettingZoo, observation and action spaces are built on Gymnasium's space classes, primarily:

1. **Discrete** - A finite set of possible values (e.g., directions to move)
2. **Box** - N-dimensional arrays with bounded values (e.g., pixel values, positions)
3. **Dict** - Dictionary of simpler spaces (e.g., combining observation with action mask)
4. **Sequence** - Variable-length sequences of observations (experimental)

```mermaid
classDiagram
    class "GymnasiumSpaces" {
        +seed()
        +sample()
        +contains()
    }
    
    class "Box" {
        +shape: tuple
        +low: ndarray
        +high: ndarray
        +dtype
    }
    
    class "Discrete" {
        +n: int
    }
    
    class "Dict" {
        +spaces: dict
    }
    
    class "Sequence" {
        +space
        +stack: bool
    }
    
    "GymnasiumSpaces" <|-- "Box"
    "GymnasiumSpaces" <|-- "Discrete"
    "GymnasiumSpaces" <|-- "Dict"
    "GymnasiumSpaces" <|-- "Sequence"
```

Sources:
- [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:323-339]()
- [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:173-183]()
- [pettingzoo/classic/connect_four/connect_four.py:130-141]()

## Environment API and Space Access

Each environment in PettingZoo provides methods to access the observation and action spaces for individual agents:

```mermaid
flowchart LR
    A["AgentEntity"] -->|"action_space(agent)"| B["AECEnvOrParallelEnv"]
    B -->|"observation_space(agent)"| A
    B -->|"observe(agent)"| A
    A -->|"step(action)"| B
```

Agents can query the proper format for actions and observations using these methods:

```python
# Get observation space for an agent
obs_space = env.observation_space(agent)

# Get action space for an agent
act_space = env.action_space(agent)

# Get current observation
observation = env.observe(agent)

# Take action
env.step(action)
```

Sources:
- [pettingzoo/mpe/_mpe_utils/simple_env.py:130-134]()
- [pettingzoo/sisl/waterworld/waterworld_base.py:122-144]()
- [pettingzoo/sisl/pursuit/pursuit_base.py:163-167]()

## Observation Spaces

Observation spaces in PettingZoo vary significantly across different environment families, but generally fall into the following categories:

### 1. Visual Observations

Many environments provide visual observations as 2D or 3D arrays, representing what agents can "see" in their environment.

**Example from Pistonball:**
```python
self.observation_spaces = dict(
    zip(
        self.agents,
        [
            gymnasium.spaces.Box(
                low=0,
                high=255,
                shape=(obs_height, self.piston_width * 3, 3),
                dtype=np.uint8,
            )
        ]
        * self.n_pistons,
    )
)
```

An agent observes a 3-channel RGB image of the area around it, with shape determined by the environment's geometry.

Sources:
- [pettingzoo/butterfly/pistonball/pistonball.py:184-197]()
- [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:323-339]()

### 2. Vector-Based Observations

Other environments provide vector-based observations, which encode relevant features as numerical arrays.

**Example from Waterworld:**
```python
obs_dim = 8 * self.n_sensors + 2  # When speed_features enabled
obs_space = spaces.Box(
    low=np.float32(-np.sqrt(2)),
    high=np.float32(np.sqrt(2)),
    shape=(obs_dim,),
    dtype=np.float32,
)
```

In Waterworld, agents have sensors that detect objects around them, and the observation includes sensor readings, collision flags, and other state information.

Sources:
- [pettingzoo/sisl/waterworld/waterworld_base.py:122-144]()
- [pettingzoo/sisl/multiwalker/multiwalker_base.py:273-280]()

### 3. Board Game Observations

For board games, observations often represent the state of the board, with channels indicating different piece types or states.

**Example from Tic-Tac-Toe:**
```python
self.observation_spaces = {
    i: spaces.Dict(
        {
            "observation": spaces.Box(
                low=0, high=1, shape=(3, 3, 2), dtype=np.int8
            ),
            "action_mask": spaces.Box(low=0, high=1, shape=(9,), dtype=np.int8),
        }
    )
    for i in self.agents
}
```

Sources:
- [pettingzoo/classic/tictactoe/tictactoe.py:130-141]()
- [pettingzoo/classic/connect_four/connect_four.py:130-141]()
- [pettingzoo/classic/chess/chess.py]()

### 4. Dict Observations with Action Masks

Many environments provide dictionary observations that include both the state observation and an action mask indicating legal moves.

```mermaid
classDiagram
    class "DictObservation" {
        +observation: Box
        +action_mask: Box
    }
    
    class "ObservationBox" {
        +shape: tuple
        +dtype: np.int8
    }
    
    class "ActionMaskBox" {
        +shape: tuple
        +values: ndarray
    }
    
    "DictObservation" o-- "ObservationBox"
    "DictObservation" o-- "ActionMaskBox"
```

Sources:
- [pettingzoo/classic/tictactoe/tictactoe.py:130-141]()
- [pettingzoo/classic/connect_four/connect_four.py:130-141]()

## Action Spaces

Action spaces define the possible actions agents can take in the environment. PettingZoo environments support both discrete and continuous action spaces.

### 1. Discrete Action Spaces

Discrete action spaces represent a finite set of possible actions, where each action is identified by an integer.

**Example from Knights Archers Zombies:**
```python
self.action_spaces = dict(
    zip(self.agents, [Discrete(6) for _ in enumerate(self.agents)])
)
```

Sources:
- [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:342-343]()
- [pettingzoo/classic/tictactoe/tictactoe.py:130]()

### 2. Continuous Action Spaces

Continuous action spaces allow agents to specify action values within a bounded range.

**Example from Waterworld:**
```python
act_space = spaces.Box(
    low=np.float32(-1.0),
    high=np.float32(1.0),
    shape=(2,),
    dtype=np.float32,
)
```

Sources:
- [pettingzoo/sisl/waterworld/waterworld_base.py:135-141]()
- [pettingzoo/sisl/multiwalker/multiwalker_base.py:284-286]()

## Legal Actions and Action Masking

Many environments in PettingZoo implement action masking to indicate which actions are legal in the current state.

### Legal Action Masks

A legal action mask is a binary vector where each element corresponds to an action in the action space, with 1 indicating a legal action and 0 indicating an illegal action.

**Example from Tic-Tac-Toe:**
```python
def _get_mask(self, agent):
    action_mask = np.zeros(9, dtype=np.int8)
    if agent == self.agent_selection:
        for i in self.board.legal_moves():
            action_mask[i] = 1
    return action_mask
```

Sources:
- [pettingzoo/classic/tictactoe/tictactoe.py:173-181]()
- [pettingzoo/classic/connect_four/connect_four.py]()

### Handling Illegal Actions

PettingZoo provides wrappers to handle illegal actions in a consistent way:

1. `AssertOutOfBoundsWrapper` - Raises an error if an illegal action is attempted
2. `ClipOutOfBoundsWrapper` - Clips continuous actions to be within bounds
3. `TerminateIllegalWrapper` - Terminates the game with a penalty if an illegal action is taken

Sources:
- [pettingzoo/butterfly/knights_archers_zombies/knights_archers_zombies.py:206-210]()
- [pettingzoo/classic/tictactoe/tictactoe.py:104-108]()

## State Spaces vs Observations

PettingZoo distinguishes between observations (what individual agents perceive via `env.observe(agent)`) and the global environment state (`env.state()`).

```python
# Get agent-specific observation
observation = env.observe(agent)

# Get global state across all agents
state = env.state()
```

Sources:
- [pettingzoo/butterfly/cooperative_pong/cooperative_pong.py:286-299]()
- [pettingzoo/butterfly/pistonball/pistonball.py:297-302]()
- [pettingzoo/sisl/multiwalker/multiwalker_base.py:556-567]()

## Helper Utilities for Spaces and Environments

PettingZoo provides utility functions in `pettingzoo.utils` that interact with environment spaces, sample actions, save image observations, and evaluate performance:

### 1. Saving Observations (`save_observation`)

The `save_observation` function records and saves an agent's observation as an image file on disk using PIL (`[pettingzoo/utils/save_observation.py:33-61]()`). It checks that the observation space is a `Box` with values bounded between `0` and `255` and dimensions compatible with image representation (`[pettingzoo/utils/save_observation.py:12-29]`).

```python
from pettingzoo.utils.save_observation import save_observation

# Save current observation of the active agent
save_observation(env, save_dir="./output")

# Save observations for all agents
save_observation(env, all_agents=True)
```

Sources:
- [pettingzoo/utils/save_observation.py:12-61]()

### 2. Random Demonstrations (`random_demo`)

The `random_demo` utility runs an AEC environment using random or action-mask-aware sampling over a given number of episodes (`[pettingzoo/utils/random_demo.py:11-43]()`). If an observation contains an `"action_mask"` key, it restricts random selection to legal actions (`[pettingzoo/utils/random_demo.py:28-31]()`):

```python
from pettingzoo.utils.random_demo import random_demo
from pettingzoo.butterfly import pistonball_v6

env = pistonball_v6.env()
random_demo(env, render=True, episodes=1)
```

Sources:
- [pettingzoo/utils/random_demo.py:11-43]()

### 3. Average Total Reward Calculation (`average_total_reward`)

The `average_total_reward` utility executes multiple episodes with random/masked actions to compute the average total reward across agents (`[pettingzoo/utils/average_total_reward.py:11-48]()`).

```python
from pettingzoo.utils.average_total_reward import average_total_reward
from pettingzoo.classic import tictactoe_v3

env = tictactoe_v3.env()
avg_reward = average_total_reward(env, max_episodes=10)
```

Sources:
- [pettingzoo/utils/average_total_reward.py:11-48]()

## Space Testing and Validation

PettingZoo includes unit tests in `test/api_spaces_test.py` that validate observation and action space consistency across agents in an environment (`[test/api_spaces_test.py:8-66]()`). For example, `test_observation_action_spaces` checks for warnings or errors when discrete action space sizes or classes differ unexpectedly between agents (`[test/api_spaces_test.py:49-66]()`).

Sources:
- [test/api_spaces_test.py:8-66]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [pettingzoo/test/api_test.py](pettingzoo/test/api_test.py)
- [pettingzoo/test/parallel_test.py](pettingzoo/test/parallel_test.py)
- [pettingzoo/test/seed_test.py](pettingzoo/test/seed_test.py)
- [test/doc_examples_test.py](test/doc_examples_test.py)
- [test/variable_env_test.py](test/variable_env_test.py)

</details>



This page provides an overview of the development workflow, testing infrastructure, continuous integration pipelines, and contribution processes for PettingZoo. As a parent page, it introduces the core components of development and testing and links to detailed child pages for each topic:
- For environment validation and test suites, see [Testing Framework](#5.1).
- For instructions on building environments, see [Creating Custom Environments](#5.2).
- For contributor guidelines and workflow commands, see [Contributing Guidelines](#5.3).
- For CI/CD workflows and documentation building, see [CI/CD and Documentation Build](#5.4).

---

## Overview of Development and Testing Architecture

The development and testing lifecycle relies on standard utilities, `pytest` test suites, pre-commit checks, and Makefile automation.

```mermaid
graph TD
    Dev["DeveloperWorkflow"] --> PreCommit["Pre-Commit Hooks\nCONTRIBUTING.md:31-36"]
    Dev --> MakeCmds["Makefile Targets\nMakefile:7-36"]
    MakeCmds --> PytestRunner["Pytest Test Suite\nMakefile:10-35"]
    PytestRunner --> ApiTest["api_test\npettingzoo/test/api_test.py:1-197"]
    PytestRunner --> ParTest["parallel_api_test\npettingzoo/test/parallel_test.py:26-125"]
    PytestRunner --> SeedTest["seed_test\npettingzoo/test/seed_test.py:132-144"]
    PytestRunner --> VarTest["variable_env_test\ntest/variable_env_test.py:20-78"]
```
Sources: [Makefile:7-36](), [CONTRIBUTING.md:31-36](), [pettingzoo/test/api_test.py:1-197](), [pettingzoo/test/parallel_test.py:26-124](), [pettingzoo/test/seed_test.py:132-143](), [test/variable_env_test.py:20-77]()

---

## 5.1 Testing Framework

PettingZoo includes a rigorous testing suite covering API conformance for both AEC and Parallel environments, determinism via seed tests, state tests, and environment-specific verifications. 

For full details on `api_test`, `parallel_api_test`, `seed_test`, and repo-level test suites, see [Testing Framework](#5.1).

Sources: [pettingzoo/test/api_test.py:1-641](), [pettingzoo/test/parallel_test.py:26-124](), [pettingzoo/test/seed_test.py:1-143](), [test/variable_env_test.py:20-77]()

---

## 5.2 Creating Custom Environments

Building custom multi-agent environments requires choosing between the AEC (Agent Environment Cycle) API and the Parallel API, setting up action masks, managing observation/action spaces, and validating implementations against the test suites.

For a complete step-by-step guide, see [Creating Custom Environments](#5.2).

Sources: [test/variable_env_test.py:20-50](), [CONTRIBUTING.md:12-29]()

---

## 5.3 Contributing Guidelines

Contributing code, bug fixes, or documentation involves standard GitHub workflows combined with code formatting hooks and test verification shortcuts provided via `Makefile` targets.

```mermaid
graph TD
    PrCode["Contribution Code"] --> GitHook["Pre-Commit Checks\nCONTRIBUTING.md:31-36"]
    PrCode --> MakeTest["Makefile Test Suite\nMakefile:10-36"]
    MakeTest --> TestAll["test-all\nMakefile:10-11"]
    MakeTest --> TestVar["test-variable-env\nMakefile:28-29"]
    MakeTest --> TestDoc["test-doc-examples\nMakefile:31-32"]
    PrCode --> PrTemplate["Pull Request Template\n.github/PULL_REQUEST_TEMPLATE.md:1-38"]
```
Sources: [Makefile:10-36](), [CONTRIBUTING.md:31-36](), [.github/PULL_REQUEST_TEMPLATE.md:1-37]()

For detailed contribution workflows, `ruff`/`pre-commit` setups, and PR requirements, see [Contributing Guidelines](#5.3).

---

## 5.4 CI/CD and Documentation Build

Continuous Integration workflows validate pull requests across multiple operating systems and Python versions, run code linters, and build Sphinx documentation.

For details on GitHub Actions workflows and the documentation build pipeline, see [CI/CD and Documentation Build](#5.4).

Sources: [.github/workflows/linux-test.yml:1-38](), [.github/workflows/pre-commit.yml:1-23]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pettingzoo/classic/all_modules.py](pettingzoo/classic/all_modules.py)
- [pettingzoo/test/__init__.py](pettingzoo/test/__init__.py)
- [pettingzoo/test/api_test.py](pettingzoo/test/api_test.py)
- [pettingzoo/test/bombardment_test.py](pettingzoo/test/bombardment_test.py)
- [pettingzoo/test/example_envs/generated_agents_env_action_mask_info_v0.py](pettingzoo/test/example_envs/generated_agents_env_action_mask_info_v0.py)
- [pettingzoo/test/example_envs/generated_agents_env_action_mask_obs_v0.py](pettingzoo/test/example_envs/generated_agents_env_action_mask_obs_v0.py)
- [pettingzoo/test/example_envs/generated_agents_env_cust_agentid_v0.py](pettingzoo/test/example_envs/generated_agents_env_cust_agentid_v0.py)
- [pettingzoo/test/max_cycles_test.py](pettingzoo/test/max_cycles_test.py)
- [pettingzoo/test/parallel_test.py](pettingzoo/test/parallel_test.py)
- [pettingzoo/test/performance_benchmark.py](pettingzoo/test/performance_benchmark.py)
- [pettingzoo/test/render_test.py](pettingzoo/test/render_test.py)
- [pettingzoo/test/save_obs_test.py](pettingzoo/test/save_obs_test.py)
- [pettingzoo/test/seed_test.py](pettingzoo/test/seed_test.py)
- [pettingzoo/test/state_test.py](pettingzoo/test/state_test.py)
- [pyproject.toml](pyproject.toml)
- [test/action_mask_test.py](test/action_mask_test.py)
- [test/all_parameter_combs_test.py](test/all_parameter_combs_test.py)
- [test/bombardment_test.py](test/bombardment_test.py)
- [test/doc_examples_test.py](test/doc_examples_test.py)
- [test/pygame_init_test.py](test/pygame_init_test.py)
- [test/variable_env_test.py](test/variable_env_test.py)
- [tutorials/SB3/test/test_sb3_action_mask.py](tutorials/SB3/test/test_sb3_action_mask.py)

</details>



## Purpose and Scope

This document describes the testing framework used in PettingZoo to verify the correctness and compliance of environments with the library's API standards [pyproject.toml:54-62](). The testing framework provides a set of tools to ensure that environments behave as expected, handle edge cases appropriately, and maintain deterministic behavior when seeded [pettingzoo/test/seed_test.py:18-80](). It is primarily intended for PettingZoo environment developers to validate their implementations before contributing or releasing them.

For information on creating custom environments, see [Creating Custom Environments](#5.2). For guidelines on contributing to PettingZoo, see [Contributing Guidelines](#5.3).

Sources: [pyproject.toml:54-62](), [pettingzoo/test/seed_test.py:18-80]()

## Overview of the Testing Framework

The PettingZoo testing framework consists of multiple test functions that check different aspects of environment behavior. Each test focuses on validating specific properties of environments, from API compliance to deterministic seeding [pettingzoo/test/api_test.py:1-641](), [pettingzoo/test/parallel_test.py:26-124](), [pettingzoo/test/seed_test.py:132-143]().

Diagram: Testing Framework Architecture
```mermaid
flowchart TD
    subgraph "PettingZoo Testing Framework"
        CoreTests["Core API Tests pettingzoo.test.api_test"]
        ParallelTests["Parallel API Tests pettingzoo.test.parallel_test"]
        SeedTests["Determinism Tests pettingzoo.test.seed_test"]
        RenderTests["Rendering Tests pettingzoo.test.render_test"]
        StateTests["State Space Tests pettingzoo.test.state_test"]
        AdditionalTests["Additional Tests pettingzoo.test"]
    end

    CoreTests --> API["api_test()"]
    ParallelTests --> ParallelAPI["parallel_api_test()"]
    
    SeedTests --> SeedTest["seed_test()"]
    SeedTests --> ParallelSeedTest["parallel_seed_test()"]
    
    RenderTests --> RenderTest["render_test()"]
    
    StateTests --> StateTest["state_test()"]
    
    AdditionalTests --> BombardmentTest["bombardment_test()"]
    AdditionalTests --> MaxCyclesTest["max_cycles_test()"]
    AdditionalTests --> Benchmark["performance_benchmark()"]
    AdditionalTests --> SaveObsTest["test_save_obs()"]
```

Sources: [pettingzoo/test/__init__.py:1-10](), [pettingzoo/test/api_test.py:1-641]()

## Core API Tests

The core of the testing framework is the API test suite which verifies that environments follow the PettingZoo API specifications [pettingzoo/test/api_test.py:1-641]().

### API Test (`api_test`)

The `api_test` function is the primary test for AEC (Agent-Environment Cycle) environments [pettingzoo/test/api_test.py:1-641](). It performs a comprehensive set of checks to ensure that environments correctly implement the PettingZoo API.

Key checks performed by `api_test`:

1. **Environment Structure**:
   - Verifies that the environment is an instance of `pettingzoo.AECEnv`
   - Checks for the presence of required attributes like `possible_agents`
   - Ensures that `num_agents` is a positive integer

2. **Observation and Action Spaces**:
   - Validates that spaces are instances of `gymnasium.spaces.Space` [pettingzoo/test/api_test.py:195-197]()
   - Checks space properties (bounds, shapes, and types)
   - Verifies spaces are consistent between agents

3. **Environment Dynamics**:
   - Tests `reset()`, `step()`, and `observe()` methods
   - Ensures rewards, terminations, and truncations are properly formatted
   - Validates that agent cycles work correctly via `agent_iter()`

4. **Reward Structure**:
   - Checks reward types and values
   - Verifies accumulated rewards match the reported rewards

5. **Termination and Truncation**:
   - Validates proper termination and truncation logic
   - Ensures dead agents are removed from the agent list

Diagram: API Test Workflow
```mermaid
flowchart TD
    subgraph "API Test Workflow"
        Start["Environment Creation"] -->|"Initialize"| Reset["Reset Environment"]
        Reset --> SpaceCheck["Check Observation & Action Spaces"]
        SpaceCheck --> PlayTest["Play Test: Step through environment"]
        PlayTest --> |"For each agent"| ObsCheck["Check Observation"]
        PlayTest --> |"For each agent"| ActionCheck["Check Action"]
        PlayTest --> |"For each agent"| RewardCheck["Check Rewards"]
        PlayTest --> |"For each agent"| TermCheck["Check Terminations/Truncations"]
        
        ObsCheck --> |"Valid?"| NextAgent["Next Agent"]
        ActionCheck --> |"Valid?"| NextAgent
        RewardCheck --> |"Valid?"| NextAgent
        TermCheck --> |"Valid?"| NextAgent
        
        NextAgent --> |"All agents done?"| End["Test Complete"]
        NextAgent --> |"Continue"| PlayTest
    end
```

Sources: [pettingzoo/test/api_test.py:1-641]()

### Parallel API Test (`parallel_api_test`)

Similar to the `api_test`, the `parallel_api_test` validates environments that implement the `ParallelEnv` interface (`pettingzoo.utils.env.ParallelEnv`), which allows simultaneous execution of agent actions [pettingzoo/test/parallel_test.py:26-124]().

Key checks performed:

1. **Environment Structure**:
   - Verifies that the environment implements the parallel API correctly [pettingzoo/test/parallel_test.py:32-35]()
   - Checks for required attributes [pettingzoo/test/parallel_test.py:29-30]()

2. **Step Function**:
   - Tests that the `step()` function correctly handles dictionaries of actions [pettingzoo/test/parallel_test.py:54-62]()
   - Ensures observations, rewards, terminations, and truncations are properly returned as dictionaries [pettingzoo/test/parallel_test.py:69-73]()

3. **Agent Management**:
   - Verifies that dead agents are properly removed from the agent list [pettingzoo/test/parallel_test.py:113-120]()
   - Checks that active agents are consistently tracked [pettingzoo/test/parallel_test.py:51-68]()

Diagram: Parallel API Test Workflow
```mermaid
flowchart TD
    subgraph "Parallel API Test"
        Start["Environment Creation"] -->|"Initialize"| Reset["Reset Environment"]
        Reset --> AgentActionDict["Create actions dictionary for all agents"]
        AgentActionDict --> Step["Step Environment with Actions pettingzoo.utils.env.ParallelEnv.step"]
        Step --> CheckResults["Check Results: obs, rewards, terminations, truncations"]
        CheckResults --> |"All terminated or truncated?"| End["Test Complete"]
        CheckResults --> |"Continue"| RemoveDeadAgents["Remove Dead Agents"]
        RemoveDeadAgents --> AgentActionDict
    end
```

Sources: [pettingzoo/test/parallel_test.py:26-124]()

## Determinism Testing

### Seed Test (`seed_test`)

The `seed_test` and `parallel_seed_test` functions verify that environments behave deterministically when initialized with the same random seed [pettingzoo/test/seed_test.py:18-143](). This is crucial for reproducibility in reinforcement learning research.

Key aspects tested:

1. **Environment Initialization**:
   - Creates two instances of the same environment [pettingzoo/test/seed_test.py:132-137]()
   - Seeds both environments with the same seed value (`seed=42`) [pettingzoo/test/seed_test.py:21-22]()

2. **Step-by-Step Comparison**:
   - Steps through both environments in parallel using `data_equivalence` [pettingzoo/test/seed_test.py:35-36]()
   - Compares observations, rewards, terminations, truncations, and infos at each step [pettingzoo/test/seed_test.py:41-45]()
   - Ensures actions sampled from the action space are identical [pettingzoo/test/seed_test.py:63-68]()

3. **State Equivalence**:
   - Verifies that the environments maintain identical states given the same actions [pettingzoo/test/seed_test.py:36-45]()

Diagram: Seed Test Workflow
```mermaid
flowchart TD
    subgraph "Seed Test"
        Create1["Create Environment 1"] --> Seed1["Seed with 42"]
        Create2["Create Environment 2"] --> Seed2["Seed with 42"]
        
        Seed1 --> SeedSpaces1["Seed Action & Observation Spaces"]
        Seed2 --> SeedSpaces2["Seed Action & Observation Spaces"]
        
        SeedSpaces1 --> Step1["Step Environment 1"]
        SeedSpaces2 --> Step2["Step Environment 2"]
        
        Step1 --> Compare["Compare Results data_equivalence"]
        Step2 --> Compare
        
        Compare --> |"Match"| Next["Next Agent/Step"]
        Compare --> |"Don't Match"| Fail["Test Fails"]
        
        Next --> |"More agents"| Step1
        Next --> |"Done"| Pass["Test Passes"]
    end
```

Sources: [pettingzoo/test/seed_test.py:18-143]()

## State Space Testing

### State Test (`state_test`)

The `state_test` function verifies that environments correctly implement state-related methods (`state()` and `state_space`) [pettingzoo/test/state_test.py:1-181]().

1. **State Space Properties**:
   - Checks that `state_space` is a valid `gymnasium.spaces.Space` [pettingzoo/test/state_test.py:60-63]()
   - Validates state space bounds and shape [pettingzoo/test/state_test.py:72-102]()

2. **State Representation**:
   - Tests that `state()` returns a value within the defined state space [pettingzoo/test/state_test.py:118-120]()
   - Checks state for NaN or infinity values [pettingzoo/test/state_test.py:127-132]()
   - Verifies state dimensions and types [pettingzoo/test/state_test.py:133-148]()

3. **State Transitions**:
   - Ensures that state changes appropriately when actions are taken [pettingzoo/test/state_test.py:105-163]()

Diagram: State Test Components
```mermaid
flowchart LR
    subgraph "State Test Components"
        A["test_state_space"] --> Check1["Verify state_space is valid"]
        A --> Check2["Check state space bounds"]
        
        B["test_state"] --> Check3["Ensure state in bounds"]
        B --> Check4["Check state for NaN/Inf"]
        B --> Check5["Verify dimensions & type"]
        
        C["test_parallel_env"] --> Check6["Test state in parallel environments"]
    end
```

Sources: [pettingzoo/test/state_test.py:1-181]()

## Rendering Tests

### Render Test (`render_test`)

The `render_test` function tests the rendering capabilities of environments [pettingzoo/test/render_test.py:30-55]().

1. **Render Modes**:
   - Checks that the environment defines valid render modes in `metadata["render_modes"]` [pettingzoo/test/render_test.py:32-35]()
   - Tests each declared render mode [pettingzoo/test/render_test.py:36-38]()

2. **Output Validation**:
   - For `rgb_array` mode: Validates that output is a `numpy.ndarray` with shape `(H, W, 3)` and dtype `np.uint8` [pettingzoo/test/render_test.py:42-48]()
   - For `ansi` mode: Ensures output is a `str` [pettingzoo/test/render_test.py:49-52]()
   - For `human` mode: Verifies that output is `None` [pettingzoo/test/render_test.py:53-54]()

Diagram: Render Test Workflow
```mermaid
flowchart TD
    Start["Test Environment with Render Mode"] --> CheckModes["Check environment.metadata['render_modes']"]
    CheckModes --> |"For each mode"| CreateEnv["Create environment with mode"]
    CreateEnv --> CollectResults["Collect render results collect_render_results"]
    CollectResults --> |"rgb_array mode"| ValidateArray["Validate numpy array"]
    CollectResults --> |"ansi mode"| ValidateString["Validate string"]
    CollectResults --> |"human mode"| ValidateNone["Validate None"]
    ValidateArray --> NextMode["Try next mode"]
    ValidateString --> NextMode
    ValidateNone --> NextMode
    NextMode --> |"More modes"| CreateEnv
    NextMode --> |"All modes tested"| End["Test Complete"] 
```

Sources: [pettingzoo/test/render_test.py:9-55]()

## Additional Test Utilities

- **Bombardment Test (`bombardment_test`)**: A stress test running environments through many cycles with random actions to check stability and robustness under high turnover.
- **Max Cycles Test (`max_cycles_test`)**: Verifies that environments respect their `max_cycles` parameter and force truncation when exceeded.
- **Performance Benchmark (`performance_benchmark`)**: Measures computational metrics like turns per second and cycles per second.
- **Save Observation Test (`test_save_obs`)**: Validates observation formatting for image saving utilities.
- **Pygame Initialization Tests (`test/pygame_init_test.py`)**: Ensures that importing or non-rendering environment executions do not prematurely initialize heavy pygame audio or joystick subsystems [test/pygame_init_test.py:39-73]().

Sources: [pettingzoo/test/__init__.py:1-10](), [test/pygame_init_test.py:39-73]()

## Example Test Environments

The PettingZoo testing framework includes example environments (e.g., `generated_agents_env_v0`, `generated_agents_parallel_v0`, and action-masked variants) designed specifically to exercise test suites under diverse configuration scenarios without game-specific complexity [pettingzoo/test/example_envs/generated_agents_env_v0.py:1-163](), [test/variable_env_test.py:20-50]().

Diagram: Example Environment Class Structure
```mermaid
classDiagram
    class generated_agents_env_v0 {
        +observation_space(agent)
        +action_space(agent)
        +state()
        +observe(agent)
        +reset(seed, options)
        +step(action)
        +render()
        +close()
    }
    
    class env {
        <<function>>
        Returns wrapped environment instance
    }
    
    env --> generated_agents_env_v0 : instantiates
```

Sources: [pettingzoo/test/example_envs/generated_agents_env_v0.py:22-163](), [test/variable_env_test.py:20-50]()

## Using the Testing Framework

### Basic Usage

To test a custom environment, import and invoke the appropriate test functions from `pettingzoo.test`:

```python
from pettingzoo.test import api_test, seed_test, render_test

# For AEC environments
api_test(your_environment_instance, num_cycles=1000)
seed_test(your_environment_constructor)
render_test(your_environment_constructor)

# For parallel environments
from pettingzoo.test import parallel_api_test, parallel_seed_test
parallel_api_test(your_parallel_environment_instance)
parallel_seed_test(your_parallel_environment_constructor)
```

Sources: [test/all_parameter_combs_test.py:50-54](), [test/doc_examples_test.py:4-17]()

### Common Testing Patterns

| Environment Type | Recommended Tests |
|-----------------|-------------------|
| Basic AEC Environment | `api_test`, `seed_test` [test/variable_env_test.py:20-26]() |
| Parallel Environment | `parallel_api_test`, `parallel_seed_test` [test/variable_env_test.py:29-35]() |
| Environment with Rendering | Above + `render_test` [pettingzoo/test/render_test.py:30-55]() |
| Environment with State | Above + `state_test` [pettingzoo/test/state_test.py:178-181]() |
| New Environment Family | All tests + `bombardment_test`, `max_cycles_test` [test/all_parameter_combs_test.py:50-54]() |

Sources: [test/all_parameter_combs_test.py:50-54](), [test/variable_env_test.py:20-35]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/utils.md](docs/api/utils.md)
- [docs/api/wrappers.md](docs/api/wrappers.md)
- [docs/api/wrappers/shimmy_wrappers.md](docs/api/wrappers/shimmy_wrappers.md)
- [docs/api/wrappers/supersuit_wrappers.md](docs/api/wrappers/supersuit_wrappers.md)
- [docs/code_examples/aec_rps.py](docs/code_examples/aec_rps.py)
- [docs/code_examples/aec_rps_usage.py](docs/code_examples/aec_rps_usage.py)
- [docs/code_examples/parallel_rps.py](docs/code_examples/parallel_rps.py)
- [docs/code_examples/parallel_rps_usage.py](docs/code_examples/parallel_rps_usage.py)
- [docs/content/environment_creation.md](docs/content/environment_creation.md)
- [docs/tutorials/custom_environment/1-project-structure.md](docs/tutorials/custom_environment/1-project-structure.md)
- [docs/tutorials/custom_environment/2-environment-logic.md](docs/tutorials/custom_environment/2-environment-logic.md)
- [docs/tutorials/custom_environment/3-action-masking.md](docs/tutorials/custom_environment/3-action-masking.md)
- [docs/tutorials/custom_environment/4-testing-your-environment.md](docs/tutorials/custom_environment/4-testing-your-environment.md)
- [docs/tutorials/custom_environment/index.md](docs/tutorials/custom_environment/index.md)
- [pettingzoo/utils/agent_selector.py](pettingzoo/utils/agent_selector.py)
- [pettingzoo/utils/capture_stdout.py](pettingzoo/utils/capture_stdout.py)
- [test/agents_done_test.py](test/agents_done_test.py)
- [tutorials/CustomEnvironment/tutorial2_adding_game_logic.py](tutorials/CustomEnvironment/tutorial2_adding_game_logic.py)
- [tutorials/CustomEnvironment/tutorial3_action_masking.py](tutorials/CustomEnvironment/tutorial3_action_masking.py)

</details>



## Purpose and Scope

This guide covers building custom multi-agent reinforcement learning (MARL) environments in PettingZoo, adhering to either the AEC (Agent Environment Cycle) or Parallel API. It details project structure, core environment logic, action masking, registration, and testing routines.

Sources: [docs/content/environment_creation.md:1-12](), [tutorials/CustomEnvironment/tutorial3_action_masking.py:11-19]()

---

## 1. Environment Architecture & Project Structure

PettingZoo environments can be built natively as a [`ParallelEnv`](docs/code_examples/parallel_rps.py:59-59)() or an [`AECEnv`](docs/code_examples/aec_rps.py:49-49)(). When implementing environments, developers often define a `raw_env` and wrap it with standard utility wrappers (such as [`AssertOutOfBoundsWrapper`](docs/code_examples/parallel_rps.py:42-42)() and [`OrderEnforcingWrapper`](docs/code_examples/parallel_rps.py:45-45)()).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|"Implements"| CodeSpace["CodeEntitySpace"]
    
    sub5[""Environment Definition""] -->|Inherits| PE["ParallelEnv (parallel_rps.py)"]
    sub5 -->|Wraps via parallel_to_aec| AE["AECEnv (aec_rps.py)"]
    
    PE -->|Used by| RN["raw_env (parallel_rps.py:49)"]
    PE -->|Class| PN["parallel_env (parallel_rps.py:59)"]
    AE -->|Class| AN["raw_env (aec_rps.py:49)"]
    
    style PE fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AE fill:#f5f5f5,stroke:#333,stroke-width:1px
```
Sources: [docs/code_examples/parallel_rps.py:30-59](), [docs/code_examples/aec_rps.py:30-57]()

---

## 2. Implementing Game Logic

When creating an environment, you must define lifecycle functions like `reset`, `step`, `observe`, and `render`. Below is an architectural breakdown mapping the game state flow to the code entities implementing it.

```mermaid
graph TD
    NS1[""Environment Reset Logic""] -->|Calls| CS1["reset(seed, options) (parallel_rps.py:121)"]
    CS1 -->|Initializes| CS2["possible_agents & agents (parallel_rps.py:74,131)"]
    CS1 -->|Returns| CS3["observations & infos (parallel_rps.py:134-138)"]
    
    NS2[""Environment Step Logic""] -->|Calls| CS4["step(actions) (parallel_rps.py:140)"]
    CS4 -->|Computes| CS5["rewards, terminations, truncations (parallel_rps.py:156-165)"]
    CS4 -->|Updates| CS6["state & agents list (parallel_rps.py:174,181)"]
```
Sources: [docs/code_examples/parallel_rps.py:120-182](), [tutorials/CustomEnvironment/tutorial2_adding_game_logic.py:46-156]()

---

## 3. Action Masking

For environments where certain actions are illegal or constrained based on the state (such as board games or grid navigations), action masks can be returned alongside observations inside a dictionary structure. 

In `CustomActionMaskedEnvironment`, observations return both raw features and an `action_mask` array indicating permitted transitions [tutorials/CustomEnvironment/tutorial3_action_masking.py:77-86]().

```python
observations = {
    "prisoner": {
        "observation": observation,
        "action_mask": np.array([0, 1, 0, 1], dtype=np.int8),
    },
    "guard": {
        "observation": observation,
        "action_mask": np.array([1, 0, 1, 0], dtype=np.int8),
    },
}
```

Sources: [tutorials/CustomEnvironment/tutorial3_action_masking.py:77-86](), [tutorials/CustomEnvironment/tutorial3_action_masking.py:130-148]()

---

## 4. Registering Custom Environments

Once your custom `aec` or `parallel` environments are written, they can be registered with PettingZoo's registry using [`register`](docs/content/environment_creation.md:52-53)() so they can be instantiated via [`make`](docs/content/environment_creation.md:58-58)().

```python
from pettingzoo import make, parallel_registry, register
import aec_rps
import parallel_rps

register("aec", "custom/rps-v0", aec_rps.env)
register("parallel", "custom/rps-v0", parallel_rps.parallel_env)
```

Sources: [docs/content/environment_creation.md:43-59]()

---

## 5. Testing Your Custom Environment

PettingZoo includes verification test suites to check compliance with the API specifications. You should run these tests against your newly created environment:

```python
from pettingzoo.test import api_test, parallel_api_test, seed_test

# Test AEC environment implementation
api_test(env(), num_cycles=1000)
seed_test(env, num_cycles=10)

# Test Parallel environment implementation
parallel_api_test(parallel_env(), num_cycles=1000)
```

Sources: [docs/content/environment_creation.md:6-12]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/proposal.yml](.github/ISSUE_TEMPLATE/proposal.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [pettingzoo/test/state_test.py](pettingzoo/test/state_test.py)
- [pyproject.toml](pyproject.toml)

</details>



This document outlines the procedures and requirements for contributing to the PettingZoo repository. It covers the contribution workflow, development environment setup, code quality enforcement via Ruff and Ty, pre-commit hooks, Makefile testing targets, and issue/PR templates.

For information about creating custom environments, see [Creating Custom Environments](#5.2). For details on the testing framework, see [Testing Framework](#5.1).

## Types of Welcomed Contributions

PettingZoo welcomes bug reports, pull requests for bug fixes, documentation improvements, and tutorial contributions [CONTRIBUTING.md:3-9](). If you are planning to submit a new environment, please contact the maintainers first, as the repository maintains a focused scope for core environment families [CONTRIBUTING.md:12-13]().

Sources: [CONTRIBUTING.md:3-13]()

## Contribution Workflow

The standard workflow for contributing code involves forking the repository, setting up the local environment, committing changes with git hooks, and submitting a pull request [CONTRIBUTING.md:18-22]().

```mermaid
graph TD
    A["ForkRepository"] --> B["CloneForkLocally"]
    B --> C["InstallDependencies[pyproject.toml]"]
    C --> D["InstallPreCommit[.pre-commit-config.yaml]"]
    D --> E["CreateFeatureBranch"]
    E --> F["MakeChanges"]
    F --> G["RunRuffAndTy[tool.ruff]"]
    G --> H["RunTests[Makefile]"]
    H --> I["CommitWithPreCommit"]
    I --> J["PushToFork"]
    J --> K["SubmitPullRequest[PULL_REQUEST_TEMPLATE.md]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
```

Sources: [CONTRIBUTING.md:18-23](), [.github/PULL_REQUEST_TEMPLATE.md:1-37](), [pyproject.toml:27-62](), [.pre-commit-config.yaml:1-59]()

## Development Environment Setup

To set up your development environment, install PettingZoo in editable mode with testing and all environment dependencies [CONTRIBUTING.md:25]():

```bash
pip install -e ".[testing,all]"
```

Python version support targets Python `>= 3.10, <3.15` [pyproject.toml:11]() with classifiers covering Python 3.10 through 3.14 [pyproject.toml:19-23](). Optional dependency groups include `atari`, `classic`, `butterfly`, `sisl`, `other`, and `testing` [pyproject.toml:34-62]().

Sources: [pyproject.toml:11-62](), [CONTRIBUTING.md:25]()

## Code Quality Standards: Ruff and Ty

PettingZoo enforces strict code quality and linting standards using **Ruff** and **Ty** configured directly in `pyproject.toml` and `.pre-commit-config.yaml`.

### Ruff Configuration
Ruff replaces standalone `isort`, `pydocstyle`, and formatting tools, targeting Python 3.10 [pyproject.toml:81-84](). The linter extends standard selections with rules for import sorting (`I`), bugbear (`B`), comprehensions (`C4`), docstrings (`D`), modernization (`FURB`), performance (`PERF`), flake8-pie (`PIE`), return (`RSE`, `RET`), ruff-specific rules (`RUF`), and pyupgrade (`UP`) [pyproject.toml:98-110]().

```mermaid
graph TD
    A["SourceCode"] --> B["RuffCheck[tool.ruff.lint]"]
    A --> C["RuffFormat[tool.ruff]"]
    A --> D["TyTypeChecker[ty-pre-commit]"]
    A --> E["Codespell[codespell]"]
    
    B --> F["LintPass"]
    C --> F
    D --> F
    E --> F

    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

Sources: [pyproject.toml:81-120](), [.pre-commit-config.yaml:20-59]()

## Git Hooks and Pre-commit

PettingZoo utilizes `pre-commit` to automate checks before code is committed [CONTRIBUTING.md:31-36](). To install the git hooks locally:

```bash
pip install pre-commit
pre-commit install
```

The pre-commit configuration (`.pre-commit-config.yaml`) runs several hooks:
- `pre-commit-hooks`: Checks for trailing whitespace, end-of-file formatting, valid YAML/TOML, merge conflicts, and large files [.pre-commit-config.yaml:4-19]().
- `codespell`: Scans for common misspellings (ignoring specific files and terms like `magent`) [.pre-commit-config.yaml:20-26]().
- `ruff-check` and `ruff-format`: Automatically lints and formats Python files [.pre-commit-config.yaml:27-36]().
- `ty`: Type checking hook (`ty-pre-commit`) [.pre-commit-config.yaml:56-59]().

You can run hooks manually across all files using [CONTRIBUTING.md:36()]:
```bash
pre-commit run --all-files
```

Sources: [.pre-commit-config.yaml:1-59](), [CONTRIBUTING.md:31-37]()

## Testing and Makefile Targets

Before submitting a pull request, ensure existing tests pass [CONTRIBUTING.md:25]() using `pytest` or via the provided `Makefile` shortcuts [CONTRIBUTING.md:38-46]().

### Makefile Commands

| Target | Description | Citation |
| :--- | :--- | :--- |
| `make help` | Show available Makefile commands | [Makefile:7-8]() |
| `make test-all` | Run all tests with terminal coverage report | [Makefile:10-11]() |
| `make test-all-html` | Run tests with HTML coverage report (`htmlcov/index.html`) | [Makefile:13-14]() |
| `make test-print` | Run `print_test.py` tests | [Makefile:16-17]() |
| `make test-runner` | Run `pytest_runner_test.py` tests | [Makefile:19-20]() |
| `make test-param-combs` | Run `all_parameter_combs_test.py` parameter combination tests | [Makefile:22-23]() |
| `make test-unwrapped` | Run `unwrapped_test.py` tests | [Makefile:25-26]() |
| `make test-variable-env` | Run `variable_env_test.py` tests | [Makefile:28-29]() |
| `make test-doc-examples` | Run `doc_examples_test.py` tests | [Makefile:31-32]() |
| `make test-specific-env` | Run `specific_env_test.py` tests | [Makefile:34-35]() |
| `clean` | Clean up temporary `.pyc` files and `__pycache__` directories | [Makefile:37-39]() |

Sources: [Makefile:1-40](), [CONTRIBUTING.md:38-47]()

## Issue and Pull Request Templates

PettingZoo standardizes contributions using issue and PR templates located under `.github/`:
- **Bug Reports (`.github/ISSUE_TEMPLATE/bug.yml`)**: Requires a description, minimal code example, and system information (`pettingzoo.__version__`, OS, Python version) [.github/ISSUE_TEMPLATE/bug.yml:1-52]().
- **Proposals (`.github/ISSUE_TEMPLATE/proposal.yml`)**: Captures feature proposals, motivation, pitch, and alternatives [.github/ISSUE_TEMPLATE/proposal.yml:1-50]().
- **Questions (`.github/ISSUE_TEMPLATE/question.yml`)**: Directs general reinforcement learning questions to community channels [.github/ISSUE_TEMPLATE/question.yml:1-23]().
- **Pull Request Template (`.github/PULL_REQUEST_TEMPLATE.md`)**: Requires a description, link to issues, change classification, and a verification checklist covering pre-commit checks, local unit tests, doc updates, and test coverage [.github/PULL_REQUEST_TEMPLATE.md:1-37]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-37](), [.github/ISSUE_TEMPLATE/bug.yml:1-52](), [.github/ISSUE_TEMPLATE/proposal.yml:1-50](), [.github/ISSUE_TEMPLATE/question.yml:1-23]()

## Guidelines for Specific Contributions

### Environment Changes
- Avoid unnecessary modifications to environment functionality [CONTRIBUTING.md:29]().
- When environment changes are necessary, bump the environment version suffix [CONTRIBUTING.md:29]().
- Ensure any environment fixes include corresponding documentation and unit test updates [CONTRIBUTING.md:27-28]().

### Tutorial Contributions
- Tutorials must be written as single Python scripts with clear comments, placed in a dedicated directory under `/tutorials/<theme>/` [CONTRIBUTING.md:51-53]().
- Include a fully versioned `requirements.txt` pinning `pettingzoo` to the current release (e.g., `pettingzoo==1.22.0`) [CONTRIBUTING.md:54-55]().
- Add documentation markdown files under `/docs/tutorials/<theme>/` referencing the code via `literalinclude` and update `/docs/index.md` [CONTRIBUTING.md:57-63]().
- Register tutorial themes in the CI workflow matrix in `.github/workflows/linux-tutorials-test.yml` [CONTRIBUTING.md:66]().

Sources: [CONTRIBUTING.md:27-30, 48-67]()

---

# Page: CI/CD and Documentation Build

# CI/CD and Documentation Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/build-publish.yml](.github/workflows/build-publish.yml)
- [.github/workflows/docs-manual-versioning.yml](.github/workflows/docs-manual-versioning.yml)
- [.github/workflows/docs-test.yml](.github/workflows/docs-test.yml)
- [.github/workflows/docs-versioning.yml](.github/workflows/docs-versioning.yml)
- [.github/workflows/linkcheck.yml](.github/workflows/linkcheck.yml)
- [.github/workflows/linux-test.yml](.github/workflows/linux-test.yml)
- [.github/workflows/linux-tutorials-test.yml](.github/workflows/linux-tutorials-test.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [docs/_scripts/gen_envs_mds.py](docs/_scripts/gen_envs_mds.py)
- [docs/_scripts/generate_gif_image.py](docs/_scripts/generate_gif_image.py)
- [docs/_scripts/generate_gifs.py](docs/_scripts/generate_gifs.py)
- [docs/_scripts/graph_gen.py](docs/_scripts/graph_gen.py)
- [docs/_scripts/linkcheck.py](docs/_scripts/linkcheck.py)
- [docs/_scripts/text_capture.py](docs/_scripts/text_capture.py)
- [docs/code_examples/usage_aec.py](docs/code_examples/usage_aec.py)
- [docs/code_examples/usage_aec_action_mask.py](docs/code_examples/usage_aec_action_mask.py)
- [docs/code_examples/usage_parallel.py](docs/code_examples/usage_parallel.py)
- [docs/conf.py](docs/conf.py)
- [docs/release_notes/index.md](docs/release_notes/index.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/agilerl/index.md](docs/tutorials/agilerl/index.md)
- [docs/tutorials/sb3/index.md](docs/tutorials/sb3/index.md)
- [test/pickle_test.py](test/pickle_test.py)
- [test/unwrapped_test.py](test/unwrapped_test.py)
- [tutorials/SB3/kaz/sb3_kaz_vector.py](tutorials/SB3/kaz/sb3_kaz_vector.py)
- [tutorials/SB3/pistonball/sb3_pistonball_vector.py](tutorials/SB3/pistonball/sb3_pistonball_vector.py)

</details>



This section details the continuous integration, continuous deployment (CI/CD) workflows, and the documentation generation pipeline implemented via GitHub Actions and Sphinx scripts in PettingZoo.

## GitHub Actions Workflows

PettingZoo uses GitHub Actions for automated testing across multiple Python versions, tutorial verification, package publishing, and documentation builds. The workflows are defined as YAML files under `.github/workflows/`.

The primary CI pipeline is defined in `.github/workflows/linux-test.yml:1-39`, which runs automated tests on Ubuntu across Python versions `3.10`, `3.11`, `3.12`, `3.13`, and `3.14`. It installs optional dependencies including OpenGL, `[all]`, and `[testing]`, verifies package source distribution builds (`python -m build --sdist`), and executes `pytest` with code coverage (`.github/workflows/linux-test.yml:25-39`).

Tutorial integration tests are governed by `.github/workflows/linux-tutorials-test.yml:1-74`, which runs tutorial scripts (such as Tianshou, CleanRL, and Stable-Baselines3 examples) in virtual framebuffers (`xvfb-run`) to ensure integration code remains functional. Package releases are handled by `.github/workflows/build-publish.yml:1-58`, which builds wheel and source distributions upon workflow dispatch or tag pushes, and publishes them to PyPI using trusted publishing on GitHub releases. Code style and formatting checks are enforced via `.github/workflows/pre-commit.yml:1-24`, running `pre-commit` hooks across all files on pull requests and pushes.

```mermaid
graph TD
    PR["Pull Request / Push"] --> Lint["pre-commit.yml"]
    PR --> Tests["linux-test.yml"]
    PR --> Tutorials["linux-tutorials-test.yml"]
    PR --> DocTest["docs-test.yml"]
    
    Release["GitHub Release"] --> BuildPub["build-publish.yml"]
    PushMain["Push to main"] --> BuildDocs["build-docs.yml"]
    PushTag["Git Tag vX.Y.Z"] --> DocVers["docs-versioning.yml"]

    subgraph CI_Workflows
        Lint
        Tests
        Tutorials
        DocTest
    end

    subgraph CD_Workflows
        BuildPub
        BuildDocs
        DocVers
    end
```

Sources: [.github/workflows/linux-test.yml:1-38](), [.github/workflows/linux-tutorials-test.yml:1-73](), [.github/workflows/build-publish.yml:1-57](), [.github/workflows/pre-commit.yml:1-23]()

## Sphinx Documentation Pipeline and Script Generators

The documentation website is built using Sphinx with the `myst_parser` extension, configured via `docs/conf.py:1-105`. Before executing Sphinx, custom generation scripts parse the codebase to dynamically generate Markdown files and structural metadata for every environment.

The documentation build pipeline is orchestrated by `.github/workflows/build-docs.yml:1-41` (for the `main` branch) and `.github/workflows/docs-versioning.yml:1-56` (for versioned tags). These workflows execute Python generation scripts prior to calling `sphinx-build`.

```mermaid
graph TD
    Conf["docs/conf.py"] --> Sphinx["sphinx-build"]
    ScriptGen["docs/_scripts/gen_envs_mds.py"] --> Markdown["docs/environments/**/*.md"]
    ScriptDisplay["docs/_scripts/gen_envs_display.py"] --> MarkdownDisplay["Generated Display Index"]
    
    Markdown --> Sphinx
    MarkdownDisplay --> Sphinx
    
    Sphinx --> Output["_build directory"]
    Output --> Deploy["JamesIves/github-pages-deploy-action"]

    subgraph Pipeline
        ScriptGen
        ScriptDisplay
        Sphinx
    end
```

Sources: [.github/workflows/build-docs.yml:1-40](), [.github/workflows/docs-versioning.yml:1-55](), [docs/conf.py:1-104]()

## Environment Documentation Generators (`docs/_scripts/gen_envs_mds.py`)

The script `docs/_scripts/gen_envs_mds.py` scans the `pettingzoo/` directory, extracts environment docstrings, and generates corresponding Markdown files under `docs/environments/`.

As implemented in `docs/_scripts/gen_envs_mds.py:31-40`, `get_docs_from_py()` extracts module-level docstrings using regular expressions (`r'^r?"""\s*((\n|.)*?)("""\s*\n)'`). For each discovered environment module retrieved from `pettingzoo.utils.all_modules.all_environments` [docs/_scripts/gen_envs_mds.py:9](), the script injects Frontmatter options [docs/_scripts/gen_envs_mds.py:17-22](), appends usage code examples based on AEC or Parallel templates [docs/_scripts/gen_envs_mds.py:112-137](), and appends Sphinx `eval-rst` autodoc directives for classes such as `env` and `raw_env` [docs/_scripts/gen_envs_mds.py:140-168]().

Sources: [docs/_scripts/gen_envs_mds.py:1-179]()

## Sphinx Configuration (`docs/conf.py`)

The Sphinx configuration file `docs/conf.py` defines project metadata, extensions, and theme properties. It dynamically imports `pettingzoo` to set the release version (`release = pettingzoo.__version__`, [docs/conf.py:30]()).

Key extensions loaded in `docs/conf.py:38-47` include:
- `sphinx.ext.napoleon`: Support for Google and NumPy style docstrings.
- `sphinx.ext.autodoc`: Automatic documentation generation from docstrings.
- `myst_parser`: Markdown support for Sphinx via MyST.
- `sphinx_github_changelog`: Automated changelog generation from GitHub release data using `sphinx_github_changelog_token` [docs/conf.py:104]().

The HTML theme is configured using `html_theme = "celshast"` with custom branding options, favicon, and source repository mappings [docs/conf.py:80-93](). Inter-documentation cross-referencing is established via `intersphinx_mapping` pointing to external dependencies like Shimmy [docs/conf.py:70-72]().

Sources: [docs/conf.py:1-104]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/.gitignore](docs/.gitignore)
- [docs/404.md](docs/404.md)
- [docs/content/tutorials.md](docs/content/tutorials.md)
- [docs/tutorials/cleanrl/implementing_PPO.md](docs/tutorials/cleanrl/implementing_PPO.md)
- [docs/tutorials/cleanrl/index.md](docs/tutorials/cleanrl/index.md)
- [docs/tutorials/index.md](docs/tutorials/index.md)
- [docs/tutorials/rllib/holdem.md](docs/tutorials/rllib/holdem.md)
- [docs/tutorials/rllib/index.md](docs/tutorials/rllib/index.md)
- [docs/tutorials/rllib/pistonball.md](docs/tutorials/rllib/pistonball.md)
- [docs/tutorials/tianshou/advanced.md](docs/tutorials/tianshou/advanced.md)
- [docs/tutorials/tianshou/beginner.md](docs/tutorials/tianshou/beginner.md)
- [docs/tutorials/tianshou/intermediate.md](docs/tutorials/tianshou/intermediate.md)

</details>



This page provides a high-level overview of available tutorials and examples for learning and using PettingZoo in multi-agent reinforcement learning (MARL) pipelines. These educational resources demonstrate how to integrate PettingZoo environments with major reinforcement learning libraries, execute basic training workflows, and apply advanced MARligence techniques. 

As a parent page, this overview outlines the main tutorial categories. For detailed code walkthroughs, setup scripts, and architectural specifics, please refer to the child pages:
- [Basic Training Examples](#6.1) — Simple introductory training scripts using Tianshou basics and CleanRL PPO.
- [Integration with RL Libraries](#6.2) — Comprehensive framework integrations including Ray/RLlib, Tianshou, CleanRL, Stable-Baselines3, and LangChain.
- [Advanced Training Techniques](#6.3) — Advanced training strategies such as AgileRL MADDPG/MATD3, self-play curriculum learning, action masking, and evolved policies.

```mermaid
graph TD
    subgraph "Tutorial Categories"
        BASIC["6.1 Basic Training Examples"]
        INTEGRATION["6.2 Integration with RL Libraries"]
        ADVANCED["6.3 Advanced Training Techniques"]
    end

    subgraph "Frameworks & Tools"
        TIANSHOU["Tianshou"]
        CLEANRL["CleanRL"]
        RLLIB["Ray/RLlib"]
        SB3["Stable-Baselines3"]
        AGILERL["AgileRL"]
    end

    BASIC --> TIANSHOU
    BASIC --> CLEANRL
    
    INTEGRATION --> RLLIB
    INTEGRATION --> TIANSHOU
    INTEGRATION --> CLEANRL
    INTEGRATION --> SB3
    
    ADVANCED --> AGILERL
    ADVANCED --> SB3
```

Sources: [docs/tutorials/rllib/index.md:1-46](), [docs/tutorials/cleanrl/index.md:1-44](), [docs/tutorials/tianshou/beginner.md:1-23]()

---

## 6.1. Basic Training Examples

The basic training examples introduce newcomers to the mechanics of connecting PettingZoo environments with training loops. These scripts showcase minimal implementations—such as random policy rollouts in classic board games [docs/tutorials/tianshou/beginner.md:1-23]() and single-file PPO training on butterfly environments [docs/tutorials/cleanrl/implementing_PPO.md:1-21]().

For complete code examples, step-by-step instructions, and baseline configurations, see [Basic Training Examples](#6.1).

Sources: [docs/tutorials/tianshou/beginner.md:1-23](), [docs/tutorials/cleanrl/implementing_PPO.md:1-21]()

---

## 6.2. Integration with RL Libraries

PettingZoo environments can be seamlessly integrated with industry-standard RL libraries using wrappers and preprocessing utilities (such as SuperSuit). Tutorials cover distributed scaling with Ray/RLlib [docs/tutorials/rllib/index.md:1-46](), modular multi-agent abstractions in Tianshou [docs/tutorials/tianshou/intermediate.md:1-22](), and single-file research implementations in CleanRL [docs/tutorials/cleanrl/index.md:1-44]().

```mermaid
flowchart LR
    subgraph "PettingZoo Env"
        ENV["Raw Environment\n(AEC / Parallel)"]
    end
    subgraph "Preprocessing"
        SS["SuperSuit Wrappers\n(Color, Dtype, Resize)"]
    end
    subgraph "RL Frameworks"
        RLLIB_SYS["Ray/RLlib"]
        TIAN_SYS["Tianshou"]
        CLEAN_SYS["CleanRL"]
    end

    ENV --> SS
    SS --> RLLIB_SYS
    SS --> TIAN_SYS
    SS --> CLEAN_SYS
```

For detailed setup guides, framework-specific environment wrappers, and logging configurations, see [Integration with RL Libraries](#6.2).

Sources: [docs/tutorials/rllib/index.md:1-46](), [docs/tutorials/tianshou/intermediate.md:1-22](), [docs/tutorials/cleanrl/index.md:1-44]()

---

## 6.3. Advanced Training Techniques

For researchers and practitioners looking beyond standard reinforcement learning pipelines, advanced tutorials explore sophisticated MARL algorithms and curriculum design. These include multi-agent deep deterministic policy gradients (MADDPG/MATD3) via AgileRL, self-play curriculum learning for zero-sum board games, action-masked policy optimization, and evolutionary algorithms.

For advanced configuration files, hyperparameter tuning guides, and self-play scripts, see [Advanced Training Techniques](#6.3).

Sources: [docs/tutorials/tianshou/advanced.md:1-25]()

---

# Page: Basic Training Examples

# Basic Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/sb3/connect_four.md](docs/tutorials/sb3/connect_four.md)
- [docs/tutorials/sb3/kaz.md](docs/tutorials/sb3/kaz.md)
- [docs/tutorials/sb3/kaz_evolved_policy.gif](docs/tutorials/sb3/kaz_evolved_policy.gif)
- [tutorials/CleanRL/cleanrl.py](tutorials/CleanRL/cleanrl.py)
- [tutorials/CleanRL/requirements.txt](tutorials/CleanRL/requirements.txt)
- [tutorials/Ray/render_rllib_leduc_holdem.py](tutorials/Ray/render_rllib_leduc_holdem.py)
- [tutorials/Ray/render_rllib_pistonball.py](tutorials/Ray/render_rllib_pistonball.py)
- [tutorials/Ray/requirements.txt](tutorials/Ray/requirements.txt)
- [tutorials/Ray/rllib_leduc_holdem.py](tutorials/Ray/rllib_leduc_holdem.py)
- [tutorials/Ray/rllib_pistonball.py](tutorials/Ray/rllib_pistonball.py)
- [tutorials/SB3/connect_four/requirements.txt](tutorials/SB3/connect_four/requirements.txt)
- [tutorials/SB3/connect_four/sb3_connect_four_action_mask.py](tutorials/SB3/connect_four/sb3_connect_four_action_mask.py)
- [tutorials/SB3/kaz/evolved_kaz_policy.py](tutorials/SB3/kaz/evolved_kaz_policy.py)
- [tutorials/SB3/kaz/requirements.txt](tutorials/SB3/kaz/requirements.txt)
- [tutorials/SB3/pistonball/requirements.txt](tutorials/SB3/pistonball/requirements.txt)
- [tutorials/Tianshou/1_basic_api_usage.py](tutorials/Tianshou/1_basic_api_usage.py)
- [tutorials/Tianshou/2_training_agents.py](tutorials/Tianshou/2_training_agents.py)
- [tutorials/Tianshou/3_cli_and_logging.py](tutorials/Tianshou/3_cli_and_logging.py)
- [tutorials/Tianshou/requirements.txt](tutorials/Tianshou/requirements.txt)

</details>



This document provides a technical overview of basic approaches to training agents in PettingZoo environments. It covers simple examples using different reinforcement learning libraries (Ray/RLlib, Tianshou, CleanRL, and Stable-Baselines3), demonstrating how to implement training loops, data format conversions, preprocessing via SuperSuit, and evaluation of trained agents. For more advanced training techniques, see [Advanced Training Techniques](#6.3). For information about integrating with specific RL libraries, see [Integration with RL Libraries](#6.2).

Sources: [tutorials/Ray/rllib_pistonball.py](), [tutorials/Tianshou/2_training_agents.py](), [tutorials/CleanRL/cleanrl.py](), [tutorials/SB3/connect_four/sb3_connect_four_action_mask.py]()

## General Training Workflow

The standard workflow for training agents in PettingZoo environments follows a cyclic pattern of environment resetting, action selection, stepping, reward collection, and policy updates.

### Diagram: Training Loop Architecture
```mermaid
flowchart TD
    A["InitializeEnvironment"] --> B["env_reset"]
    B --> C["GetObservations"]
    C --> D["AgentSelectsActions"]
    D --> E["env_step"]
    E --> F["CollectRewardsAndStates"]
    F --> G["UpdatePolicy"]
    G --> H{"TrainingComplete?"}
    H -- "No" --> C
    H -- "Yes" --> I["EvaluationAndRendering"]
```
Sources: [tutorials/Ray/rllib_pistonball.py](), [tutorials/Tianshou/2_training_agents.py](), [tutorials/CleanRL/cleanrl.py]()

## Environment Setup and SuperSuit Preprocessing

Before training, environments typically require preprocessing to standardize observations and actions across agents. This is achieved using wrappers from `supersuit` (`ss`), which handle operations such as color reduction, resizing, observation normalization, and frame stacking.

### Diagram: SuperSuit Pipeline Entities
```mermaid
flowchart LR
    A["ParallelPettingZooEnv"] --> B["ss_color_reduction_v0"]
    B --> C["ss_dtype_v0"]
    C --> D["ss_resize_v1"]
    D --> E["ss_normalize_obs_v0"]
    E --> F["ss_frame_stack_v1"]
    F --> G["ProcessedEnvironment"]
```
Sources: [tutorials/Ray/rllib_pistonball.py:49-68](), [tutorials/Ray/render_rllib_pistonball.py:70-90]()

Common preprocessing steps include:
- Color reduction (`color_reduction_v0`)
- Dtype casting (`dtype_v0`)
- Resizing observations (`resize_v1`)
- Observation normalization (`normalize_obs_v0`)
- Frame stacking (`frame_stack_v1`)

Sources: [tutorials/Ray/rllib_pistonball.py:49-68]()

## Training with Ray/RLlib

Ray's RLlib is a scalable reinforcement learning library providing built-in distributed training algorithms. Integration with PettingZoo uses `ParallelPettingZooEnv` or `PettingZooEnv`.

### Setup and Environment Registration
Environments are registered using `register_env` with an `env_creator` function that applies SuperSuit preprocessing and wraps the environment for RLlib:

```python
register_env(env_name, _make_rllib_env)
```

Sources: [tutorials/Ray/rllib_pistonball.py:76-82]()

### Training Configuration
RLlib PPO models are configured using `PPOConfig`:

```python
config = (
    PPOConfig()
    .environment(
        env=env_name,
        clip_actions=True,
        disable_env_checking=True,
    )
    .rollouts(num_rollout_workers=4, rollout_fragment_length=128)
    .training(
        train_batch_size=512,
        lr=2e-5,
        gamma=0.99,
        lambda_=0.9,
        use_gae=True,
        clip_param=0.4,
        entropy_coeff=0.1,
        vf_loss_coeff=0.25,
        sgd_minibatch_size=64,
        num_sgd_iter=10,
    )
)
```

Sources: [tutorials/Ray/rllib_pistonball.py:86-110]()

### Execution and Evaluation
Training is executed via `tune.run`, and trained models can be loaded from checkpoints for evaluation and rendering using `PPO.from_checkpoint`.

Sources: [tutorials/Ray/rllib_pistonball.py:114-121](), [tutorials/Ray/render_rllib_pistonball.py:100-120]()

## Training with Tianshou

Tianshou emphasizes modularized design and efficient vector environment execution using `DummyVectorEnv` and `PettingZooEnv`.

### Basic Environment Setup
```mermaid
flowchart TD
    A["pettingzoo_make"] --> B["PettingZooEnv"]
    B --> C["DummyVectorEnv"]
    C --> D["Collector"]
    D --> E["MultiAgentPolicyManager"]
    E --> F["offpolicy_trainer"]
```
Sources: [tutorials/Tianshou/2_training_agents.py:64-130]()

### Training Process
1. **Environment Wrapping**: Environments are wrapped via `PettingZooEnv` and collected into vector environments using `DummyVectorEnv`.
2. **Policy Management**: `MultiAgentPolicyManager` coordinates heterogeneous or homogeneous policies across agents (e.g., `DQNPolicy` combined with `RandomPolicy`).
3. **Collector Setup**: `Collector` links the policy, vector environments, and `VectorReplayBuffer`.
4. **Trainer Execution**: `offpolicy_trainer` runs training epochs.

Sources: [tutorials/Tianshou/2_training_agents.py:27-130]()

## Training with CleanRL

CleanRL provides standalone scripts implementing standard algorithms with explicit tensor manipulation.

### Agent Architecture and Data Flow
```mermaid
classDiagram
    class Agent {
        +nn_Sequential network
        +nn_Linear actor
        +nn_Linear critic
        +get_value(x)
        +get_action_and_value(x, action)
    }
    
    class PPOTrainingLoop {
        -ParallelEnv env
        -Agent agent
        -torch_optim_Adam optimizer
        +collect_rollouts()
        +compute_advantages()
        +update_policy()
    }
    
    Agent <-- PPOTrainingLoop
```
Sources: [tutorials/CleanRL/cleanrl.py:87-256]()

### Training Loop Steps
1. **Rollout Collection**: Steps through the environment, querying the agent network using batchified observations.
2. **Advantage Estimation**: Computes Generalized Advantage Estimation (GAE) across rollout steps.
3. **Policy Update**: Iterates over minibatches, optimizing clipped surrogate policy loss, value function loss, and entropy bonus.

Sources: [tutorials/CleanRL/cleanrl.py:87-256]()

## Stable-Baselines3 and Action Masking

For environments with discrete action spaces and illegal moves (such as board games in `pettingzoo/classic`), Stable-Baselines3 (SB3) can be integrated using `MaskablePPO` from `sb3_contrib` along with a custom action mask wrapper.

### Action Mask Wrapper Implementation
To adapt PettingZoo AEC environments for SB3's `MaskablePPO`, `SB3ActionMaskWrapper` subclasses `pettingzoo.utils.BaseWrapper` and `gym.Env`:

```python
class SB3ActionMaskWrapper(pettingzoo.utils.BaseWrapper, gym.Env):
    def reset(self, seed=None, options=None):
        super().reset(seed, options)
        self.observation_space = super().observation_space(self.possible_agents[0])["observation"]
        self.action_space = super().action_space(self.possible_agents[0])
        return self.observe(self.agent_selection), {}

    def step(self, action):
        current_agent = self.agent_selection
        super().step(action)
        next_agent = self.agent_selection
        return (
            self.observe(next_agent),
            self._cumulative_rewards[current_agent],
            self.terminations[current_agent],
            self.truncations[current_agent],
            self.infos[current_agent],
        )

    def observe(self, agent):
        return super().observe(agent)["observation"]

    def action_mask(self):
        return super().observe(self.agent_selection)["action_mask"]
```
Sources: [tutorials/SB3/connect_four/sb3_connect_four_action_mask.py:24-69]()

## Format Conversion: Batchify and Unbatchify

A critical aspect of custom training loops (like CleanRL) is converting between PettingZoo's dictionary observation/action format (`{agent_id: data}`) and the batched tensor formats expected by neural networks.

### Diagram: Format Conversion Pipeline
```mermaid
flowchart LR
    subgraph "PettingZooDictionary"
        A["AgentObservationDict"]
        B["AgentActionDict"]
    end
    
    subgraph "TensorBackend"
        C["TorchTensorBatch"]
        D["ModelOutputTensor"]
    end
    
    A -- "batchify_obs" --> C
    C -- "forward_pass" --> D
    D -- "unbatchify" --> B
    B -- "env_step" --> A
```
Sources: [tutorials/CleanRL/cleanrl.py:57-84]()

Helper functions perform this mapping:
```python
def batchify_obs(obs, device):
    obs = np.stack([obs[a] for a in obs], axis=0)
    return torch.tensor(obs).to(device)

def unbatchify(x, env):
    x = x.cpu().numpy()
    return {a: x[i] for i, a in enumerate(env.possible_agents)}
```
Sources: [tutorials/CleanRL/cleanrl.py:57-84]()

## Saving, Loading, Evaluation, and Rendering

Trained policies can be serialized to disk and reloaded for evaluation or rendering.

- **Saving (Tianshou)**: State dicts are saved using `torch.save`.
- **Loading (Ray/RLlib)**: Checkpoints are reloaded via `PPO.from_checkpoint`.
- **Rendering**: Environments initialized with `render_mode="rgb_array"` or `"human"` allow visualization of agent rollouts step-by-step using `env.render()` and `env.agent_iter()`.

Sources: [tutorials/Tianshou/2_training_agents.py:97-100](), [tutorials/Ray/render_rllib_pistonball.py:100-120]()

## Common Training Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `learning_rate` | Learning rate for optimizer | `1e-4` to `3e-4` |
| `gamma` | Discount factor | `0.99` |
| `batch_size` | Training batch size | `32` to `512` |
| `num_workers` | Number of parallel workers | `4` to `16` |
| `clip_param` | PPO clipping parameter | `0.1` to `0.3` |
| `entropy_coeff` | Entropy coefficient | `0.01` to `0.1` |
| `value_loss_coeff` | Value function loss coefficient | `0.25` to `0.5` |
| `frame_stack` | Number of stacked frames | `3` to `4` |

Sources: [tutorials/Ray/rllib_pistonball.py:76-110](), [tutorials/CleanRL/cleanrl.py:90-97](), [tutorials/Tianshou/3_cli_and_logging.py:34-90]()

---

# Page: Integration with RL Libraries

# Integration with RL Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/img/aec_cycle_figure.png](docs/_static/img/aec_cycle_figure.png)
- [docs/environments/third_party_envs.md](docs/environments/third_party_envs.md)
- [docs/tutorials/cleanrl/implementing_PPO.md](docs/tutorials/cleanrl/implementing_PPO.md)
- [docs/tutorials/cleanrl/index.md](docs/tutorials/cleanrl/index.md)
- [docs/tutorials/langchain/index.md](docs/tutorials/langchain/index.md)
- [docs/tutorials/langchain/langchain.md](docs/tutorials/langchain/langchain.md)
- [docs/tutorials/rllib/holdem.md](docs/tutorials/rllib/holdem.md)
- [docs/tutorials/rllib/index.md](docs/tutorials/rllib/index.md)
- [docs/tutorials/rllib/pistonball.md](docs/tutorials/rllib/pistonball.md)
- [docs/tutorials/tianshou/advanced.md](docs/tutorials/tianshou/advanced.md)
- [docs/tutorials/tianshou/beginner.md](docs/tutorials/tianshou/beginner.md)
- [docs/tutorials/tianshou/index.md](docs/tutorials/tianshou/index.md)
- [docs/tutorials/tianshou/intermediate.md](docs/tutorials/tianshou/intermediate.md)
- [tutorials/CleanRL/cleanrl.py](tutorials/CleanRL/cleanrl.py)
- [tutorials/CleanRL/requirements.txt](tutorials/CleanRL/requirements.txt)
- [tutorials/LangChain/action_masking_agent.py](tutorials/LangChain/action_masking_agent.py)
- [tutorials/LangChain/gymnasium_agent.py](tutorials/LangChain/gymnasium_agent.py)
- [tutorials/LangChain/langchain_example.py](tutorials/LangChain/langchain_example.py)
- [tutorials/LangChain/pettingzoo_agent.py](tutorials/LangChain/pettingzoo_agent.py)
- [tutorials/LangChain/requirements.txt](tutorials/LangChain/requirements.txt)
- [tutorials/Ray/render_rllib_leduc_holdem.py](tutorials/Ray/render_rllib_leduc_holdem.py)
- [tutorials/Ray/render_rllib_pistonball.py](tutorials/Ray/render_rllib_pistonball.py)
- [tutorials/Ray/requirements.txt](tutorials/Ray/requirements.txt)
- [tutorials/Ray/rllib_leduc_holdem.py](tutorials/Ray/rllib_leduc_holdem.py)
- [tutorials/Ray/rllib_pistonball.py](tutorials/Ray/rllib_pistonball.py)

</details>



This page provides a comprehensive guide on integrating PettingZoo environments with popular reinforcement learning (RL) libraries, LLM frameworks, and third-party environment ecosystems. It explains how to use PettingZoo's multi-agent environments with third-party RL frameworks like Ray/RLlib, Tianshou, CleanRL, Stable-Baselines3, LangChain, and community-contributed environments.

## Overview & Architecture

PettingZoo provides a standardized API for multi-agent reinforcement learning environments (`AECEnv` and `ParallelEnv`), but training and interacting with agents require integration with external reinforcement learning algorithms, LLMs, or agent frameworks. 

### PettingZoo to RL Library Data Flow

```mermaid
flowchart TD
    subgraph "PettingZoo"
        ENV["Environment<br>(ParallelPettingZooEnv / PettingZooEnv)"]
        ENV -- "observations, rewards, terminations" --> W["Library-Specific Wrapper"]
        W -- "actions" --> ENV
    end
    
    subgraph "RL Library / Framework"
        W <--> A["Algorithm Implementation / Agent Loop"]
        A <--> P["Policy Network / LLM Chain"]
        A <--> B["Replay Buffer / Memory"]
    end

    P -- "inference" --> AC["Agent Actions"]
    AC -- "feed into wrapper" --> W
```

The diagram above illustrates the general flow of data between a PettingZoo environment and external libraries. 

Sources: [tutorials/Ray/rllib_pistonball.py:46-74](), [tutorials/Tianshou/2_training_agents.py:63-94](), [tutorials/LangChain/langchain_example.py:1-50]()

### Code Entity Mapping

```mermaid
classDiagram
    class PettingZooEnvironment {
        +reset()
        +step()
        +observe()
        +last()
        +possible_agents
    }
    
    class RLlibWrappers {
        +PettingZooEnv
        +ParallelPettingZooEnv
    }
    
    class TianshouWrappers {
        +PettingZooEnv
    }
    
    class LangChainAgents {
        +PettingZooAgent
        +ActionMaskAgent
    }
    
    PettingZooEnvironment <|-- RLlibWrappers
    PettingZooEnvironment <|-- TianshouWrappers
    PettingZooEnvironment <|-- LangChainAgents
```

This diagram shows the relationship between PettingZoo environments and the specific code entities across different integration frameworks.

Sources: [tutorials/Ray/rllib_pistonball.py:72-80](), [docs/tutorials/tianshou/index.md:7-12](), [docs/tutorials/langchain/langchain.md:35-43]()

---

## Ray/RLlib Integration

[Ray](https://github.com/ray-project/ray) provides RLlib, a scalable reinforcement learning library supporting multi-agent distributed training. RLlib provides two core wrappers for PettingZoo:
1. `PettingZooEnv` (`ray.rllib.env.wrappers.pettingzoo_env.PettingZooEnv`) for AEC environments [tutorials/Ray/render_rllib_pistonball.py:13]()
2. `ParallelPettingZooEnv` (`ray.rllib.env.wrappers.pettingzoo_env.ParallelPettingZooEnv`) for Parallel environments [tutorials/Ray/rllib_pistonball.py:13]()

### Integration Workflow with RLlib

```mermaid
flowchart TD
    PZ["pettingzoo.make()"] --> WRAPPER["ParallelPettingZooEnv / PettingZooEnv"]
    WRAPPER --> REG["register_env()"]
    REG --> CONFIG["PPOConfig / DQNConfig"]
    CONFIG --> TUNE["tune.run()"]
    TUNE --> TRAIN["Distributed Training Workers"]
```

### Key Implementation Steps

1. **Create an Environment Creator Function**:
   ```python
   def env_creator(args):
       env = make("parallel", "butterfly/pistonball-v6", n_pistons=20, max_cycles=125)
       env = ss.color_reduction_v0(env, mode="B")
       env = ss.dtype_v0(env, "float32")
       env = ss.resize_v1(env, x_size=84, y_size=84)
       return env
   ```
   [tutorials/Ray/rllib_pistonball.py:49-68]()

2. **Register with RLlib**:
   ```python
   def _make_rllib_env(config):
       base = env_creator(config)
       wrapped = ParallelPettingZooEnv(base)
       wrapped._agent_ids = set(getattr(base, "possible_agents", []))
       return wrapped

   register_env("pistonball_v6", _make_rllib_env)
   ```
   [tutorials/Ray/rllib_pistonball.py:76-82]()

3. **Configure and Train**:
   ```python
   config = (
       PPOConfig()
       .environment(env="pistonball_v6", clip_actions=True)
       .rollouts(num_rollout_workers=4)
       .training(train_batch_size=512, lr=2e-5)
       .framework(framework="torch")
   )
   tune.run("PPO", config=config.to_dict())
   ```
   [tutorials/Ray/rllib_pistonball.py:86-121]()

Sources: [tutorials/Ray/requirements.txt:1-6](), [tutorials/Ray/rllib_pistonball.py:1-121](), [tutorials/Ray/rllib_leduc_holdem.py:1-129]()

---

## Tianshou Integration

[Tianshou](https://github.com/thu-ml/tianshou) is a modular deep RL library written in PyTorch. It integrates with PettingZoo via the `PettingZooEnv` wrapper, allowing multi-agent environments to be treated as vectorized or single-agent-like structures depending on policy setups.

### Tianshou Workflow

```mermaid
flowchart TD
    PZ["PettingZoo Environment"] --> PZENV["PettingZooEnv"]
    PZENV --> DUMMY["DummyVectorEnv"]
    DUMMY --> COLL["Collector"]
    POLICY["MultiAgentPolicyManager"] --> COLL
    COLL --> TRAIN["offpolicy_trainer()"]
```

### Key Implementation Steps

1. Wrap the environment using `PettingZooEnv`:
   ```python
   from tianshou.env import PettingZooEnv, DummyVectorEnv
   env = PettingZooEnv(tictactoe_v3.env())
   ```
2. Build policy managers and collectors to handle multi-agent action selection and transitions.

Sources: [docs/tutorials/tianshou/index.md:1-40](), [docs/tutorials/tianshou/intermediate.md:1-22]()

---

## CleanRL Integration

[CleanRL](https://github.com/vwxyzjn/cleanrl) provides single-file implementations of RL algorithms. For PettingZoo, CleanRL utilizes manual batching utilities (`batchify_obs`, `unbatchify`) to convert dictionary observations and actions into tensor batches suitable for vectorized policy updates.

### CleanRL Data Conversion Flow

```mermaid
flowchart TD
    OBS["Dict Observations<br>env.step()"] --> BATCH["batchify_obs()"]
    BATCH --> TENSOR["Torch Tensors"]
    TENSOR --> AGENT["Neural Network Agent"]
    AGENT --> ACTIONS["Raw Actions"]
    ACTIONS --> UNBATCH["unbatchify()"]
    UNBATCH --> DICTACT["Dict Actions for PettingZoo"]
```

Sources: [tutorials/CleanRL/requirements.txt:1-6]()

---

## Stable-Baselines3 and SuperSuit Integration

Stable-Baselines3 (SB3) is designed for single-agent environments (`gymnasium.Env`). To train SB3 agents on PettingZoo multi-agent environments, [SuperSuit](https://github.com/Farama-Foundation/SuperSuit) is used to convert PettingZoo parallel environments into vectorized Gymnasium environments via wrappers like `ss.pettingzoo_env_to_vec_env_v1()`.

### SuperSuit Vectorization Flow

```mermaid
flowchart TD
    PZ["PettingZoo ParallelEnv"] --> SS["SuperSuit Wrapper<br>pettingzoo_env_to_vec_env_v1"]
    SS --> VEC["gymnasium.vector.VectorEnv"]
    VEC --> SB3["Stable-Baselines3 Algorithm<br>(PPO, DQN)"]
```

Sources: [tutorials/Ray/requirements.txt:1-4]()

---

## LangChain LLM Agents Integration

PettingZoo environments can be integrated with Large Language Models via [LangChain](https://github.com/langchain-ai/langchain) to build interactive text or game-playing LLM agents. The `PettingZooAgent` and `ActionMaskAgent` wrap environment observations, step executions, and action validations.

### LangChain Agent Integration Flow

```mermaid
flowchart TD
    ENV["PettingZoo Environment<br>(RPS / Tic-Tac-Toe)"] --> AGENT["PettingZooAgent / ActionMaskAgent"]
    AGENT --> LLM["LangChain LLM / Prompt Engine"]
    LLM --> PARSE["Parsed Action"]
    PARSE --> ENV
```

### Key Implementation Classes

- `PettingZooAgent`: Extends Gymnasium agent wrappers to support multi-agent names and state management [docs/tutorials/langchain/langchain.md:35-44]().
- `ActionMaskAgent`: Subclasses `PettingZooAgent` to filter illegal actions using PettingZoo's `action_mask` array [docs/tutorials/langchain/langchain.md:121-127]().

Sources: [docs/tutorials/langchain/langchain.md:1-281](), [tutorials/LangChain/requirements.txt:1-1]()

---

## Third-Party Environments

A wide ecosystem of third-party environments implements the PettingZoo API specification, enabling research across traffic simulation, grid navigation, autonomous driving, and board games.

| Environment | Description | PettingZoo Dependency Version |
| :--- | :--- | :--- |
| **gfootball-gymnasium-pettingzoo** | Google Research Football with PettingZoo support | v1.24.3 [docs/environments/third_party_envs.md:15-18]() |
| **SMAC / SMACv2** | StarCraft Multi-Agent Challenge with Parallel APIs | v1.24.3 [docs/environments/third_party_envs.md:21-25]() |
| **Sumo-RL** | SUMO traffic simulation wrappers | v1.22.2 [docs/environments/third_party_envs.md:27-32]() |
| **POGEMA** | Partially-Observable Grid Environment for Multiple Agents | v1.22.3 [docs/environments/third_party_envs.md:35-40]() |
| **Racecar Gym** | F1Tenth-like multi-agent racing with PyBullet | v1.22.4 [docs/environments/third_party_envs.md:43-48]() |
| **Carla Gym** | CARLA Autonomous Driving Simulator interface | v1.23.0 [docs/environments/third_party_envs.md:109-114]() |

Sources: [docs/environments/third_party_envs.md:1-120]()

---

## Library Comparison & Best Practices

| Library | Wrapper / Adapter | Strengths | Best For |
| :--- | :--- | :--- | :--- |
| **Ray/RLlib** | `PettingZooEnv` / `ParallelPettingZooEnv` | Distributed rollouts, massive scaling | Production and large-scale MARL [tutorials/Ray/rllib_pistonball.py:13]() |
| **Tianshou** | `PettingZooEnv` | Modular design, pure PyTorch | Academic research and custom algorithms [docs/tutorials/tianshou/index.md:15-18]() |
| **CleanRL** | Custom batching utilities | Single-file transparency, educational clarity | Algorithm debugging and learning codebases |
| **LangChain** | `PettingZooAgent` / `ActionMaskAgent` | LLM reasoning and prompt-based actions | Evaluating LLMs in interactive game environments [docs/tutorials/langchain/langchain.md:7-12]() |

### Best Practices

1. **Preprocessing Pipelines**: Always apply observation preprocessing (color reduction, resizing, normalization) using SuperSuit before passing environments into RL library wrappers [tutorials/Ray/rllib_pistonball.py:63-68]().
2. **Action Masking**: For discrete action spaces in games like Tic-Tac-Toe or Leduc Holdem, extract `action_mask` from the observation dict and pass it to custom model logits [tutorials/Ray/rllib_leduc_holdem.py:54-65]().

Sources: [tutorials/Ray/rllib_pistonball.py:63-68](), [tutorials/Ray/rllib_leduc_holdem.py:54-65](), [docs/tutorials/langchain/langchain.md:121-127]()

---

# Page: Advanced Training Techniques

# Advanced Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/agilerl/DQN.md](docs/tutorials/agilerl/DQN.md)
- [docs/tutorials/agilerl/MADDPG.md](docs/tutorials/agilerl/MADDPG.md)
- [docs/tutorials/agilerl/MATD3.md](docs/tutorials/agilerl/MATD3.md)
- [docs/tutorials/agilerl/test_looped.gif](docs/tutorials/agilerl/test_looped.gif)
- [docs/tutorials/cleanrl/advanced_PPO.md](docs/tutorials/cleanrl/advanced_PPO.md)
- [tutorials/AgileRL/agilerl_dqn_curriculum.py](tutorials/AgileRL/agilerl_dqn_curriculum.py)
- [tutorials/AgileRL/agilerl_maddpg.py](tutorials/AgileRL/agilerl_maddpg.py)
- [tutorials/AgileRL/agilerl_matd3.py](tutorials/AgileRL/agilerl_matd3.py)
- [tutorials/AgileRL/curriculums/connect_four/lesson1.yaml](tutorials/AgileRL/curriculums/connect_four/lesson1.yaml)
- [tutorials/AgileRL/curriculums/connect_four/lesson2.yaml](tutorials/AgileRL/curriculums/connect_four/lesson2.yaml)
- [tutorials/AgileRL/curriculums/connect_four/lesson3.yaml](tutorials/AgileRL/curriculums/connect_four/lesson3.yaml)
- [tutorials/AgileRL/curriculums/connect_four/lesson4.yaml](tutorials/AgileRL/curriculums/connect_four/lesson4.yaml)
- [tutorials/AgileRL/models/DQN/lesson1_trained_agent.pt](tutorials/AgileRL/models/DQN/lesson1_trained_agent.pt)
- [tutorials/AgileRL/models/DQN/lesson2_trained_agent.pt](tutorials/AgileRL/models/DQN/lesson2_trained_agent.pt)
- [tutorials/AgileRL/render_agilerl_dqn.py](tutorials/AgileRL/render_agilerl_dqn.py)
- [tutorials/AgileRL/render_agilerl_maddpg.py](tutorials/AgileRL/render_agilerl_maddpg.py)
- [tutorials/AgileRL/render_agilerl_matd3.py](tutorials/AgileRL/render_agilerl_matd3.py)
- [tutorials/AgileRL/requirements.txt](tutorials/AgileRL/requirements.txt)
- [tutorials/CleanRL/cleanrl_advanced.py](tutorials/CleanRL/cleanrl_advanced.py)

</details>



This page documents advanced training techniques for multi-agent reinforcement learning (MARL) using PettingZoo, focusing on implementations such as AgileRL MADDPG and MATD3, DQN curriculum learning with self-play, evolutionary optimization, and action-masked advanced training scripts like CleanRL PPO.

Sources:
- [tutorials/AgileRL/agilerl_maddpg.py:1-4]()
- [tutorials/AgileRL/agilerl_matd3.py:1-4]()
- [tutorials/AgileRL/agilerl_dqn_curriculum.py:1-4]()
- [tutorials/CleanRL/cleanrl_advanced.py:1-10]()

---

## 1. AgileRL MADDPG and MATD3

AgileRL provides implementations of Multi-Agent Deep Deterministic Policy Gradient (`MADDPG`) and Multi-Agent Twin Delayed DDPG (`MATD3`) designed for parallel environments created with `pettingzoo.make` or `mpe2` modules.

### Architecture and Data Flow

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["Parallel Environment Vectorization"]
        B["Multi-Agent Replay Buffer"]
        C["Centralized Critic and Decentralized Actor"]
    end
    
    subgraph "CodeEntitySpace"
        D["AsyncPettingZooVecEnv"] -->|Wraps envs| E["make('parallel', ...)]"]
        F["MultiAgentReplayBuffer"] -->|Stores transitions| G["save_to_memory()"]
        H["create_population()"] -->|Initializes pop| I["MADDPG / MATD3"]
    end

    A -.-> D
    B -.-> F
    C -.-> H
```
*Diagram 1: Mapping multi-agent training concepts to AgileRL and PettingZoo code entities.*

Sources:
- [tutorials/AgileRL/agilerl_maddpg.py:54-109]()
- [tutorials/AgileRL/agilerl_matd3.py:52-101]()

### Implementation Details

In `agilerl_maddpg.py` and `agilerl_matd3.py`, parallel environments are vectorized using `AsyncPettingZooVecEnv` [tutorials/AgileRL/agilerl_maddpg.py:16](). Observations and action spaces are extracted via `env.single_observation_space` [tutorials/AgileRL/agilerl_maddpg.py:69]() and `env.single_action_space` [tutorials/AgileRL/agilerl_maddpg.py:70](). 

Transitions are stored in `MultiAgentReplayBuffer` [tutorials/AgileRL/agilerl_maddpg.py:104]() using `save_to_memory()` [tutorials/AgileRL/agilerl_maddpg.py:161]().

Sources:
- [tutorials/AgileRL/agilerl_maddpg.py:54-169]()
- [tutorials/AgileRL/agilerl_matd3.py:52-105]()

---

## 2. DQN Curriculum Learning with Self-Play

Curriculum learning combined with self-play enables agents to solve sparse-reward, complex turn-based games like Connect Four (`classic/connect_four-v3`) [docs/tutorials/agilerl/DQN.md:11-15]().

### Curriculum and Opponent Execution Flow

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["Curriculum Lessons"]
        B["Warm-up Replay Buffer"]
        C["Self-Play Opponent Pool"]
    end

    subgraph "CodeEntitySpace"
        D["CurriculumEnv"] -->|Wraps ParallelEnv| E["fill_replay_buffer()"]
        F["ReplayBuffer"] -->|Adds Transition| G["Transition.to_tensordict()"]
        H["Opponent"] -->|Gets Action| I["dqn.get_action()"]
    end

    A -.-> D
    B -.-> E
    C -.-> H
```
*Diagram 2: Mapping curriculum learning concepts to `CurriculumEnv` and `ReplayBuffer` classes.*

Sources:
- [tutorials/AgileRL/agilerl_dqn_curriculum.py:28-161]()
- [docs/tutorials/agilerl/DQN.md:11-18]()

### Implementation Details

The `CurriculumEnv` class wraps the parallel environment [tutorials/AgileRL/agilerl_dqn_curriculum.py:28-37]() to manage lessons, reward shaping, action masking (`action_mask`), and state flipping [tutorials/AgileRL/agilerl_dqn_curriculum.py:75-90](). Experience tuples are batched using `Transition` [tutorials/AgileRL/agilerl_dqn_curriculum.py:94]() and added to `ReplayBuffer` [tutorials/AgileRL/agilerl_dqn_curriculum.py:120]().

Sources:
- [tutorials/AgileRL/agilerl_dqn_curriculum.py:28-161]()

---

## 3. Action-Masked and Advanced PPO Training

CleanRL integration scripts like `cleanrl_advanced.py` provide full training pipelines with CLI arguments, TensorBoard tracking, and WandB logging for Atari multi-agent environments [tutorials/CleanRL/cleanrl_advanced.py:1-52]().

### Key Functions and Modules

- `parse_args()`: Configures hyperparameters, total timesteps, learning rate, and experiment trackers [tutorials/CleanRL/cleanrl_advanced.py:33-92]().
- `Agent`: Neural network module containing convolutional layers (`nn.Conv2d`), actor logits head, and critic value head [tutorials/CleanRL/cleanrl_advanced.py:101-132]().
- Generalized Advantage Estimation (GAE) and clipped surrogate objectives stabilize policy updates across parallel environment rollouts.

Sources:
- [tutorials/CleanRL/cleanrl_advanced.py:33-132]()
- [docs/tutorials/cleanrl/advanced_PPO.md:5-10]()

---

## 4. Evolutionary Hyperparameter Optimization

AgileRL workflows employ evolutionary optimization across agent populations using tournament selection and mutation modules [tutorials/AgileRL/agilerl_matd3.py:80-121]().

### Components

- `HyperparameterConfig` and `RLParameter`: Define search bounds for learning rates, batch sizes, and learning frequencies [tutorials/AgileRL/agilerl_matd3.py:70-78]().
- `TournamentSelection`: Evaluates fitness and selects elite agents for reproduction [tutorials/AgileRL/agilerl_matd3.py:103-108]().
- `Mutations`: Introduces architectural, parameter, and hyperparameter mutations based on designated probabilities [tutorials/AgileRL/agilerl_matd3.py:111-121]().

Sources:
- [tutorials/AgileRL/agilerl_matd3.py:70-121]()
- [tutorials/AgileRL/agilerl_maddpg.py:80-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [pettingzoo/__init__.py](pettingzoo/__init__.py)
- [pettingzoo/utils/__init__.py](pettingzoo/utils/__init__.py)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)
- [setup.py](setup.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)

</details>



This page provides precise technical definitions of core PettingZoo-specific terms, architectural patterns, abstractions, and ecosystem components. Each entry links to the corresponding code entities and implementation files in the codebase.

---

## 7.1. Core Architecture Terms

### AEC (Agent Environment Cycle)
A multi-agent reinforcement learning execution model where agents take turns sequentially rather than simultaneously [README.md:40](). Modeled via the `AECEnv` class [pettingzoo/utils/env.py:29-66](), AEC ensures that exactly one agent is active (`agent_selection`) at any given timestep, simplifying credit assignment and preventing simultaneous action conflicts.

### ParallelEnv (Parallel API)
An environment representation where all active agents take actions simultaneously at each timestep. Modeled via the `ParallelEnv` class [pettingzoo/utils/env.py](), the parallel environment step function accepts a dictionary mapping agent identifiers to actions and returns dictionaries for observations, rewards, terminations, truncations, and infos.

### agent_selection
An attribute of an `AECEnv` instance (`env.agent_selection`) that designates the exact agent identifier whose turn it is to submit an action via `env.step(action)` [pettingzoo/utils/env.py:65](). It is updated automatically during environment transitions.

### possible_agents vs agents
* `possible_agents`: A list containing all agent identifiers that *may* appear across an entire episode [pettingzoo/utils/env.py:38](). This list remains static throughout the lifetime of the environment instance.
* `agents`: A list containing the agent identifiers currently active in the environment [pettingzoo/utils/env.py:47](). Agents are removed from `agents` as they terminate, truncate, or complete their terminal cleanup steps.

```mermaid
title "Natural Language Space to Code Entity Space: AEC Execution"
graph TD
    A["AgentEnvironmentCycleModel"] --> B["AECEnvClass"]
    B --> C["agent_selectionField"]
    B --> D["agent_iterMethod"]
    B --> E["stepMethod"]
    
    classDef default stroke:#000,stroke-width:2px;
```
Sources: [pettingzoo/utils/env.py:29-66]()

---

## 7.2. Execution and Lifecycle Terms

### Dead Step (Vacuous Step)
A mandatory cleanup step where a terminated or truncated agent must take a `None` action [pettingzoo/utils/env.py:42-44](). This allows the environment internals (such as `_was_dead_step`) to safely remove the agent from the active `agents` list while preserving internal state consistency.

### action_mask
A boolean array or vector (often included within observation dictionaries or info dictionaries) specifying which actions are legal (`True`) or illegal (`False`) for an agent at the current timestep. Utilized heavily in board and card games alongside wrappers like `TerminateIllegalWrapper` [pettingzoo/utils/wrappers/terminate_illegal.py]().

### Version Suffixes
Strict versioning tags (e.g., `_v0`, `_v3`, `_v6`) appended to all environment identifiers (e.g., `classic/tictactoe-v3`) [README.md:69-72](). When changes are made to environment dynamics, reward functions, or observation spaces that impact learning reproducibility, the version number is incremented.

Sources: [pettingzoo/utils/env.py:38-47](), [pettingzoo/utils/wrappers/terminate_illegal.py]()

---

## 7.3. Ecosystem and Integration Terms

### raw_env (Unwrapped Environment)
The innermost base environment instance underlying any wrapper stack. Accessed via the `.unwrapped` property [pettingzoo/utils/wrappers/base.py:30](), it exposes the core environment methods and attributes without wrapper overhead.

### Wrappers
Reusable components that modify environment behavior, observations, or actions. 
* AEC wrappers inherit from `BaseWrapper` [pettingzoo/utils/wrappers/base.py:12]() and delegate execution to `self.env`.
* Parallel wrappers inherit from `BaseParallelWrapper` [pettingzoo/utils/wrappers/base_parallel.py:12]().
* Validation wrappers like `OrderEnforcingWrapper` ensure strict method-call ordering [pettingzoo/utils/wrappers/order_enforcing.py:20-30]().

### ALE (Arcade Learning Environment)
The underlying C++ framework (`arcade-learning-environment`) integrated into PettingZoo's Atari environment family to emulate Atari 2600 ROMs across multi-agent configurations.

### RLCard
An open-source toolkit for reinforcement learning in card games. PettingZoo integrates RLCard to power several classical card game environments (such as Leduc Hold'em and Blackjack variants) with built-in action masking.

### SuperSuit
An external companion library developed by the Farama Foundation that provides a comprehensive collection of pre-processing wrappers (e.g., frame stacking, observation normalization, resizing) designed to work seamlessly with PettingZoo and Gymnasium environments [README.md:65-68]().

```mermaid
title "Natural Language Space to Code Entity Space: Wrapper Architecture"
graph TD
    A["EnvironmentWrapperConcept"] --> B["BaseWrapperClass"]
    B --> C["OrderEnforcingWrapperClass"]
    B --> D["BaseParallelWrapperClass"]
    C --> E["unwrappedProperty"]
    D --> E
    
    classDef default stroke:#000,stroke-width:2px;
```
Sources: [README.md:65-68](), [pettingzoo/utils/wrappers/base.py:12-32](), [pettingzoo/utils/wrappers/order_enforcing.py:20-30](), [pettingzoo/utils/wrappers/base_parallel.py:12-15]()