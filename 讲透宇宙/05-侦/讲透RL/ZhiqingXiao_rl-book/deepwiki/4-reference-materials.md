<!-- source: DeepWiki mcp.deepwiki.com · repo ZhiqingXiao/rl-book · page 4 Reference Materials · fetched 2026-11-13 -->

# Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [en2024/abbreviation.md](en2024/abbreviation.md)
- [en2024/abbreviation_zh.md](en2024/abbreviation_zh.md)
- [en2024/gym.md](en2024/gym.md)
- [en2024/notation.md](en2024/notation.md)
- [en2024/notation_zh.md](en2024/notation_zh.md)
- [en2024/toc.md](en2024/toc.md)
- [zh2023/abbreviation.md](zh2023/abbreviation.md)
- [zh2023/gym.md](zh2023/gym.md)
- [zh2023/notation.md](zh2023/notation.md)

</details>



This section indexes the standalone reference documents bundled with the repository. These documents provide lookup tables and API notes that support reading both the book text and the code examples. They do not contain algorithm implementations — for those, see [Algorithm Implementations](#3). For environment setup, see [Getting Started](#2).

Three reference documents are maintained per edition:

| Document | File (en2024) | File (zh2023) | Covered In |
|---|---|---|---|
| Mathematical Notation | `en2024/notation.md` | `zh2023/notation.md` | Page [4.1](#4.1) |
| Abbreviations | `en2024/abbreviation.md` | `zh2023/abbreviation.md` | Page [4.2](#4.2) |
| Gym API Guide | `en2024/gym.md` | `zh2023/gym.md` | Page [4.3](#4.3) |

Sources: [en2024/notation.md:1-5](), [en2024/abbreviation.md:1-4](), [en2024/gym.md:1-21]()

---

## Reference Document Locations

The following diagram shows how the reference files are organized within the repository structure.

**Reference file layout across editions**

```mermaid
graph TD
    REPO["rl-book repository"]

    REPO --> EN2024["en2024/"]
    REPO --> ZH2023["zh2023/"]

    EN2024 --> EN_NOT["notation.md\n(English)"]
    EN2024 --> EN_ABB["abbreviation.md\n(English)"]
    EN2024 --> EN_GYM["gym.md\n(English)"]
    EN2024 --> EN_NOT_ZH["notation_zh.md\n(Chinese translation)"]
    EN2024 --> EN_ABB_ZH["abbreviation_zh.md\n(Chinese translation)"]

    ZH2023 --> ZH_NOT["notation.md\n(Chinese)"]
    ZH2023 --> ZH_ABB["abbreviation.md\n(Chinese)"]
    ZH2023 --> ZH_GYM["gym.md\n(Chinese)"]
```

Sources: [en2024/notation.md:1-1](), [en2024/abbreviation.md:1-1](), [en2024/gym.md:1-1](), [zh2023/notation.md:1-1](), [zh2023/abbreviation.md:1-1](), [zh2023/gym.md:1-1]()

---

## Mathematical Notation

Full details are covered in [Mathematical Notation (4.1)](#4.1). The notation files define typographic conventions and a symbol lookup table used uniformly throughout all book chapters and code.

**Typographic rules summary:**

| Convention | Example | Meaning |
|---|---|---|
| Upper-case serif | $X$ | Random variable or random event (numeric) |
| Lower-case serif | $x$ | Deterministic variable (numeric) |
| Sans-serif | $\mathsfit{X}$ | Event (not necessarily numeric, e.g. action, state) |
| Bold lower-case | $\mathbf{w}$ | Vector |
| Bold upper-case | $\mathbf{F}$ | Matrix |
| Calligraphic | $\mathcal{S}$ | Set (e.g. state space, action space) |
| Fraktur | $\mathfrak{f}$ | Mapping or operator |

**Key symbol categories** (from [en2024/notation.md:16-114]()):

| Category | Symbols | Description |
|---|---|---|
| State / Action | $\mathsfit{S}$, $\mathsfit{s}$, $\mathsfit{A}$, $\mathsfit{a}$ | State and action (sans-serif = non-numeric events) |
| Spaces | $\mathcal{S}$, $\mathcal{A}$, $\mathcal{R}$, $\mathcal{O}$ | State, action, reward, observation spaces |
| Value functions | $V$, $v$, $Q$, $q$ | State value, action value |
| Policy | $\mathit\Pi$, $\pi$, $\pi_\ast$ | Policy and optimal policy |
| Returns / Rewards | $G$, $g$, $R$, $r$ | Return and reward |
| TD concepts | $\mathit\Delta$, $\delta$, $e$, $\mathbf{z}$ | TD error, eligibility trace (scalar and vector) |
| Parameters | $\mathbf{w}$, $\boldsymbol\uptheta$ | Value function parameters, policy parameters |
| Training | $\alpha$, $\gamma$, $\lambda$, $\varepsilon$ | Learning rate, discount, eligibility decay, exploration |
| Operators | $\mathfrak{B}_\pi$, $\mathfrak{b}_\ast$, $\mathfrak{u}$ | Bellman expectation, Bellman optimal, belief update |

Sources: [en2024/notation.md:1-114](), [zh2023/notation.md:1-101]()

---

## Abbreviations

Full details are covered in [Abbreviations (4.2)](#4.2). The abbreviation files provide a single alphabetically ordered table. The abbreviations fall into three broad groups.

**Algorithm names (selected):**

| Abbreviation | Full Name |
|---|---|
| DQN | Deep Q Network |
| PPO | Proximal Policy Optimization |
| SAC | Soft Actor–Critic |
| TRPO | Trust Region Policy Optimization |
| DDPG | Deep Deterministic Policy Gradient |
| TD3 | Twin Delay Deep Deterministic Policy Gradient |
| SQL | Soft Q Learning |
| VPG | Vanilla Policy Gradient |
| ARS | Augmented Random Search |
| IQN | Implicit Quantile Networks |
| GAIL | Generative Adversarial Imitation Learning |

**Markov process taxonomy (selected):**

| Abbreviation | Full Name |
|---|---|
| MDP | Markov Decision Process |
| POMDP | Partially Observable Markov Decision Process |
| SMDP | Semi-Markov Decision Process |
| CTMDP | Continuous-Time Markov Decision Process |
| DTMDP | Discrete-Time Markov Decision Process |

**General ML / hardware:**

| Abbreviation | Full Name |
|---|---|
| RL | Reinforcement Learning |
| DL | Deep Learning |
| SGD | Stochastic Gradient Descent |
| CNN | Convolutional Neural Network |
| GPU | Graphics Processing Unit |
| RLHF | Reinforcement Learning with Human Feedback |

Sources: [en2024/abbreviation.md:1-107](), [zh2023/abbreviation.md:1-103]()

---

## Gym API Guide

Full details are covered in [Gym API Reference (4.3)](#4.3). The `gym.md` files document the Gym classes used across all code examples. The guide cross-references book section numbers alongside each class.

**Gym class hierarchy used in the codebase:**

```mermaid
graph TD
    GymEnv["gym.Env\n(base environment class)"]
    GymSpace["gym.spaces.Space\n(base space class)"]
    GymWrapper["gym.Wrapper\n(base wrapper class)"]

    GymEnv --> obsSpace["observation_space\n: Space"]
    GymEnv --> actSpace["action_space\n: Space"]

    GymSpace --> Box["gym.spaces.Box\n(continuous, np.ndarray values)\nSection 1.6.2"]
    GymSpace --> Discrete["gym.spaces.Discrete\n(finite integer set)\nSection 1.6.2"]
    GymSpace --> Tuple["gym.spaces.Tuple\n(composite space)\nSection 4.3.1"]

    GymWrapper --> TimeLimit["gym.wrappers.TimeLimit\nSection 1.6.2"]
    GymWrapper --> TransformReward["gym.wrappers.TransformReward\nSection 11.3.1"]
    GymWrapper --> AtariPreprocessing["gym.wrappers.AtariPreprocessing\nSection 12.6.3"]
    GymWrapper --> FrameStack["gym.wrappers.FrameStack\nSection 12.6.3"]
```

Sources: [en2024/gym.md:1-21](), [en2024/gym.md:23-50](), [en2024/gym.md:65-124](), [en2024/gym.md:125-174]()

**`gym.Env` interface summary:**

| Member | Type | Description |
|---|---|---|
| `reset()` | method | Initialize new episode; returns `(observation, info)` |
| `step(action)` | method | One interaction step; returns `(observation, reward, terminated, truncated, info)` |
| `render()` | method | Visualize environment; mode controlled by `render_mode` |
| `close()` | method | Release environment resources |
| `observation_space` | attribute | Instance of a `Space` subclass |
| `action_space` | attribute | Instance of a `Space` subclass |
| `reward_range` | attribute | `tuple[float, float]` |
| `spec` | attribute | Task spec (e.g. `max_episode_steps`) |
| `unwrapped` | property | Access wrapped environment before wrapping |

**Gym environments referenced by chapter:**

| Chapter | Environment | Key Space Type |
|---|---|---|
| 2 | `CliffWalking-v0` | `Discrete` |
| 3 | `FrozenLake-v1` | `Discrete` |
| 4 | `Blackjack-v1` | `Tuple` |
| 5 | `Taxi-v3` | `Discrete` |
| 6 | `MountainCar-v0` | `Box` |
| 7 | `CartPole-v0` | `Discrete` |
| 8 | `Acrobot-v1` | `Discrete` |
| 9 | `Pendulum-v1` | `Box` |
| 10 | `LunarLander-v2` / `LunarLanderContinuous-v2` | `Discrete` / `Box` |
| 11 | `BipedalWalker-v3` | `Box` |
| 12 | `PongNoFrameskip-v4` | `Discrete` + `AtariPreprocessing` + `FrameStack` |

Sources: [en2024/gym.md:48-64](), [zh2023/gym.md:49-63]()

**Wrapper classes and their roles:**

```mermaid
graph LR
    env["gym.Env instance"]

    env --> TL["TimeLimit(env, max_episode_steps)\nTruncates episode at step limit\nsets truncated=True"]
    env --> TR["TransformReward(env, f)\nApplies function f to each reward\nUsed in Ch 11 BipedalWalker"]
    env --> AP["AtariPreprocessing(env)\nGrayscale, resize, frameskip\nUsed in Ch 12 Pong"]
    AP --> FS["FrameStack(env, num_stack)\nStacks n frames as single obs\nTypically n=4 for Atari"]
```

Sources: [en2024/gym.md:125-174](), [zh2023/gym.md:129-182]()

---

