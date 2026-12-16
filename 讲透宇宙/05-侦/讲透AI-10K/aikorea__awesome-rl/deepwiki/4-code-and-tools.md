<!-- source: DeepWiki mcp.deepwiki.com · repo aikorea/awesome-rl · page 4 Code and Tools · fetched 2026-11-19 -->

# Code and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the two code-oriented sections of the `awesome-rl` repository: **Codes** and **Open Source Reinforcement Learning Platforms**. Both appear in [README.md:206-298]() and catalogue external repositories, libraries, frameworks, and simulation environments useful for reinforcement learning research and practice.

- For detailed documentation of individual libraries and algorithm implementations, see [Libraries and Implementations](#4.1).
- For detailed documentation of simulation platforms and environments, see [Open Source Platforms and Environments](#4.2).
- For learning-oriented resources such as tutorials and demos, see [Learning Resources](#5).

---

## Overview

The code-related content in `awesome-rl` is split into two distinct categories:

| Category | README Section | Primary Focus |
|---|---|---|
| **Codes** | [README.md:206-234]() | Algorithm implementations, language-specific libraries, book companion code |
| **Open Source RL Platforms** | [README.md:275-298]() | Simulation environments, research frameworks, training infrastructure |

The distinction is practical: **Codes** entries are primarily *algorithm implementations and utility libraries* you import into your own project, while **Platforms** entries are *self-contained environments or research frameworks* you run your agents against.

Sources: [README.md:14-31](), [README.md:206-234](), [README.md:275-298]()

---

## Structure of Code Resources

**Taxonomy of Code Entries**

```mermaid
graph TD
    CODES["README.md: Codes Section"]

    CODES --> BOOKCODE["Book Companion Code"]
    CODES --> SIMENVS["Simulation Environments"]
    CODES --> ALGOIMPL["Algorithm Implementations"]
    CODES --> FRAMEWORKS["General RL Libraries/Frameworks"]

    BOOKCODE --> PYBOOK["ShangtongZhang/reinforcement-learning-an-introduction (Python)"]
    BOOKCODE --> JULIABOOK["Ju-jl/ReinforcementLearningAnIntroduction.jl (Julia)"]
    BOOKCODE --> CLISP["incompleteideas.net/book/code/code2nd.html (C/Lisp)"]

    SIMENVS --> POLECART["pages.cs.wisc.edu: Pole-Cart Problem"]
    SIMENVS --> QCONTROLLER["pages.cs.wisc.edu: Q-learning Controller"]

    ALGOIMPL --> DEEPQ["nivwusquorum/tensorflow-deepq"]
    ALGOIMPL --> ATARI["Kaixhin/Atari (Torch)"]
    ALGOIMPL --> BLACKDROPS["resibots/blackdrops"]
    ALGOIMPL --> RLCODEEXAMPLES["rlcode/reinforcement-learning"]

    FRAMEWORKS --> RLGLUE["RL-Glue (glue.rl-community.org)"]
    FRAMEWORKS --> PYBRAIN["PyBrain (pybrain.org)"]
    FRAMEWORKS --> RLPY["RLPy (rlpy.readthedocs.org)"]
    FRAMEWORKS --> BASELINES["openai/baselines"]
    FRAMEWORKS --> PYTORCHDRL["ShangtongZhang/DeepRL"]
    FRAMEWORKS --> CHAINERRL["chainer/chainerrl"]
    FRAMEWORKS --> AGENTNET["yandexdataschool/AgentNet"]
    FRAMEWORKS --> JUMANJI["instadeepai/jumanji"]
    FRAMEWORKS --> GOLD["aunum/gold"]
```

Sources: [README.md:206-234]()

---

## Structure of Platform Resources

**Taxonomy of Platform Entries**

```mermaid
graph TD
    PLATFORMS["README.md: Open Source RL Platforms Section"]

    PLATFORMS --> ENVTOOLKITS["Environment Toolkits"]
    PLATFORMS --> RESEARCHFRAMEWORKS["Research Frameworks"]
    PLATFORMS --> GAMEPLATFORMS["Game-Based Platforms"]
    PLATFORMS --> PHYSICSIMS["Physics/3D Simulators"]

    ENVTOOLKITS --> GYM["openai/gym"]
    ENVTOOLKITS --> UNIVERSE["openai/universe"]
    ENVTOOLKITS --> JUMANJI2["instadeepai/jumanji"]
    ENVTOOLKITS --> MAGENT["geek-ai/MAgent"]

    RESEARCHFRAMEWORKS --> RLLIB["Ray RLlib (ray.readthedocs.io/en/latest/rllib)"]
    RESEARCHFRAMEWORKS --> GARAGE["rlworkgroup/garage"]
    RESEARCHFRAMEWORKS --> SLMLAB["kengz/SLM-Lab"]
    RESEARCHFRAMEWORKS --> TENSORFORCE["reinforceio/tensorforce"]
    RESEARCHFRAMEWORKS --> OPENAILAB["kengz/openai_lab"]
    RESEARCHFRAMEWORKS --> KERASRL["matthiasplappert/keras-rl"]
    RESEARCHFRAMEWORKS --> COACH["NervanaSystems/coach"]
    RESEARCHFRAMEWORKS --> DIENGINE["opendilab/DI-engine"]
    RESEARCHFRAMEWORKS --> TRFL["deepmind/trfl"]

    GAMEPLATFORMS --> DMLAB["deepmind/lab"]
    GAMEPLATFORMS --> MALMO["Microsoft/malmo"]
    GAMEPLATFORMS --> VIZDOOM["Marqt/ViZDoom"]
    GAMEPLATFORMS --> RETROLE["nadavbh12/Retro-Learning-Environment"]
    GAMEPLATFORMS --> TORCHCRAFT["TorchCraft/TorchCraft"]
    GAMEPLATFORMS --> TWTRL["twitter/torch-twrl"]
    GAMEPLATFORMS --> UETORCH["facebook/UETorch"]

    PHYSICSIMS --> UNITYMLA["Unity-Technologies/ml-agents"]
    PHYSICSIMS --> AIRSIM["microsoft.github.io/AirSim"]
```

Sources: [README.md:275-298]()

---

## Framework Dependencies

Many of the listed libraries are built on specific deep learning frameworks. The table below maps each major library to its underlying framework, as described in [README.md:56-65]() and [README.md:282-298]().

| Library / Platform | Repository | Underlying Framework |
|---|---|---|
| Deep Q-Learning demo | `nivwusquorum/tensorflow-deepq` | TensorFlow |
| Atari agents | `Kaixhin/Atari` | Torch |
| AgentNet | `yandexdataschool/AgentNet` | Theano + Lasagne |
| OpenAI Baselines | `openai/baselines` | TensorFlow |
| PyTorch Deep RL | `ShangtongZhang/DeepRL` | PyTorch |
| ChainerRL | `chainer/chainerrl` | Chainer |
| Jumanji | `instadeepai/jumanji` | JAX |
| TensorForce | `reinforceio/tensorforce` | TensorFlow |
| tf-TRFL | `deepmind/trfl` | TensorFlow |
| OpenAI lab | `kengz/openai_lab` | TensorFlow + Keras |
| keras-rl | `matthiasplappert/keras-rl` | Keras |
| SLM Lab | `kengz/SLM-Lab` | PyTorch / TensorFlow |
| Intel Coach | `NervanaSystems/coach` | TensorFlow |
| PyBrain | `pybrain.org` | Python (no DL framework) |
| RLPy | `rlpy.readthedocs.org` | Python (no DL framework) |
| BURLAP | `burlap.cs.brown.edu` | Java |
| Gold | `aunum/gold` | Go (no DL framework) |

Sources: [README.md:56-65](), [README.md:282-298]()

---

## Relationship Between the Two Sections

The `Codes` and `Platforms` sections overlap in one notable case: **Jumanji** (`instadeepai/jumanji`) appears in both [README.md:65]() and [README.md:298](), since it serves as both a JAX-based library and a standalone environment suite.

**Codes vs. Platforms: Conceptual Boundary**

```mermaid
graph LR
    subgraph "Codes (README.md lines 206-234)"
        direction TB
        LIB["Algorithm Libraries\n(import into your code)"]
        BOOKEX["Book Exercises\n(reference implementations)"]
        SIMCODE["Simulation Code\n(standalone scripts)"]
    end

    subgraph "Platforms (README.md lines 275-298)"
        direction TB
        ENV["Training Environments\n(openai/gym, deepmind/lab, etc.)"]
        RFWK["Research Frameworks\n(Ray RLlib, garage, SLM-Lab)"]
        GAMESIM["Game Simulators\n(ViZDoom, Project Malmo)"]
    end

    AGENT["Your RL Agent"]

    LIB -->|"provides algorithms to"| AGENT
    AGENT -->|"trained inside"| ENV
    RFWK -->|"orchestrates"| AGENT
    RFWK -->|"wraps"| ENV
```

Sources: [README.md:206-234](), [README.md:275-298]()

---

## Sub-Pages

Detailed entries for each item are documented in the following child pages:

- **[Libraries and Implementations (4.1)](#4.1)** — Covers `openai/baselines`, `ShangtongZhang/DeepRL`, `instadeepai/jumanji`, `PyBrain`, `RLPy`, `RL-Glue`, and all other code library entries.
- **[Open Source Platforms and Environments (4.2)](#4.2)** — Covers `openai/gym`, `deepmind/lab`, `Microsoft/malmo`, Ray RLlib, Unity ML Agents, and all other platform entries.

---

