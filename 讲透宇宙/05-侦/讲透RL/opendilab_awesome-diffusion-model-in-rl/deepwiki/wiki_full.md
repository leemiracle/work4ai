# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the purpose, structure, and navigation of the `awesome-diffusion-model-in-rl` repository. It is an entry point for understanding what the repository contains and how to use it. For the conceptual background on diffusion models and their roles in RL, see [Diffusion Models in Reinforcement Learning](#2). For the full paper index, see [Research Papers](#3). For code implementations, see [Codebases](#4).

---

## What This Repository Is

`awesome-diffusion-model-in-rl` is a curated reading list — an "awesome list" — that tracks research papers applying **diffusion probabilistic models** to reinforcement learning problems. It is maintained by [OpenDILab](https://github.com/opendilab) and updated continuously as new work is published.

The repository does not contain runnable code of its own. Its primary artifact is [`README.md`](README.md), which organizes papers, summarizes the research landscape, and points to external implementations.

Sources: [README.md:1-8]()

---

## Repository Structure

**Repository Layout Diagram**

```mermaid
graph TD
    REPO["awesome-diffusion-model-in-rl"]
    REPO --> README["README.md\n(primary artifact)"]
    REPO --> CONTRIBUTING["CONTRIBUTING.md\n(contribution workflow)"]
    REPO --> LICENSE["LICENSE\n(Apache 2.0)"]
    REPO --> IMG1["diffuser.png\n(trajectory planner illustration)"]
    REPO --> IMG2["diffusion.png\n(policy representation illustration)"]

    README --> S1["Overview of Diffusion Model in RL"]
    README --> S2["Papers (by venue and year)"]
    README --> S3["Codebase (GenerativeRL, CleanDiffuser)"]
    README --> S4["Contributing"]
    README --> S5["License"]
```

Sources: [README.md:10-34]()

The five files in the repository serve distinct roles:

| File | Role |
|---|---|
| `README.md` | Curated paper list, conceptual overview, codebase links |
| `CONTRIBUTING.md` | Fork-and-PR workflow instructions |
| `LICENSE` | Apache 2.0 license terms |
| `diffuser.png` | Illustration of the trajectory planner role (Janner et al.) |
| `diffusion.png` | Illustration of the policy representation role (Wang et al.) |

Sources: [README.md:1-34]()

---

## Sections of README.md

The `README.md` is divided into five top-level sections. The table below describes each one and links to the corresponding wiki page.

| Section in `README.md` | Contents | Wiki Page |
|---|---|---|
| **Overview of Diffusion Model in RL** | Foundational papers, two roles of diffusion models, key advantages | [Diffusion Models in RL](#2) |
| **Papers** | Full paper list organized by publication venue and year | [Research Papers](#3) |
| **Codebase** | Notable open-source implementations (`GenerativeRL`, `CleanDiffuser`) | [Codebases](#4) |
| **Contributing** | How to submit a new paper entry | [Contributing](#5) |
| **License** | Apache 2.0 summary | [License](#6) |

Sources: [README.md:10-34](), [README.md:602-622]()

---

## Two Entry Points for Papers

Papers in the README can be found via two orthogonal dimensions. Both dimensions index the same set of papers.

**Paper Indexing Dimensions Diagram**

```mermaid
flowchart LR
    PAPERS["Papers Section\nREADME.md line 51"]

    PAPERS --> VENUE["By Venue / Year\n(primary index in README)"]
    VENUE --> ARXIV["Arxiv (rolling)"]
    VENUE --> NEURIPS["NeurIPS 2022-2025"]
    VENUE --> ICML["ICML 2022-2025"]
    VENUE --> ICLR["ICLR 2023-2025"]
    VENUE --> CVPR["CVPR 2024"]
    VENUE --> ICRA["ICRA 2023"]

    PAPERS --> TOPIC["By Research Topic\n(wiki index)"]
    TOPIC --> T1["Offline RL / Policy Optimization"]
    TOPIC --> T2["Trajectory Planning"]
    TOPIC --> T3["World Models / Model-Based RL"]
    TOPIC --> T4["Data Synthesis and Augmentation"]
    TOPIC --> T5["Robotics / Manipulation"]
    TOPIC --> T6["Autonomous Driving"]
    TOPIC --> T7["Multi-Agent Systems"]
    TOPIC --> T8["Safe RL, Flow Matching, Consistency Policy"]
```

- **By venue**: Use the README's table of contents to jump directly to a conference section. See [Papers by Publication Venue](#3.2).
- **By topic**: Use the taxonomy index to find papers by research theme. See [Papers by Research Topic](#3.1).

Sources: [README.md:10-34](), [README.md:51-601]()

---

## Paper Entry Format

Each paper entry in `README.md` follows a consistent structure defined at [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key
  - code
  - experiment environment
```

The fields `key` and `experiment environment` are the two most useful for navigating by topic and by benchmark:

| Field | Purpose |
|---|---|
| `title` + link | Identifies and links to the paper |
| `author` | Author list |
| `publisher` | Venue and year (e.g., `NeurIPS 2023`) |
| `key` | Comma-separated research topics (e.g., `Offline RL`, `Classifier-free`) |
| `code` | Link to official or unofficial implementation when available |
| `experiment environment` | Benchmark or environment used (e.g., `D4RL`, `MuJoCo`) |

Sources: [README.md:53-61]()

---

## Relationship Between Repository Components

**Component Relationship Diagram**

```mermaid
graph TD
    USER["Reader / Contributor"]

    USER -->|"reads"| README["README.md"]
    USER -->|"follows"| CONTRIBUTING["CONTRIBUTING.md"]

    README -->|"references"| DIFFUSER_PNG["diffuser.png\n(trajectory planner visual)"]
    README -->|"references"| DIFFUSION_PNG["diffusion.png\n(policy class visual)"]
    README -->|"links to"| EXTERNAL_PAPERS["External paper PDFs\n(arxiv, openreview, proceedings)"]
    README -->|"links to"| GENERATIVERL["GenerativeRL\n(github.com/opendilab/GenerativeRL)"]
    README -->|"links to"| CLEANDIFFUSER["CleanDiffuser\n(github.com/CleanDiffuserTeam/CleanDiffuser)"]

    CONTRIBUTING -->|"describes edits to"| README
```

Sources: [README.md:1-622](), [README.md:602-618]()

---

## How to Navigate This Wiki

The wiki pages map directly onto sections of `README.md` and expand on them with structured documentation:

1. **New to the topic?** Start with [Diffusion Models in Reinforcement Learning](#2) to understand the conceptual foundation and the two foundational roles diffusion models play.
2. **Looking for a paper?** Go to [Papers by Publication Venue](#3.2) to browse by conference, or [Papers by Research Topic](#3.1) to browse by theme.
3. **Looking for code?** Go to [Codebases](#4) for `GenerativeRL` and `CleanDiffuser`.
4. **Want to contribute?** Go to [Contributing](#5) for the pull request workflow and entry format.
5. **License questions?** Go to [License](#6).

Sources: [README.md:10-34](), [README.md:616-622]()

---

# Page: Diffusion Models in Reinforcement Learning

# Diffusion Models in Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffuser.png](diffuser.png)
- [diffusion.png](diffusion.png)

</details>



This page explains the conceptual foundation of the subject matter covered by this repository: what diffusion probabilistic models are, the two foundational roles they play in RL, the key advantages they offer over conventional approaches, and the illustrative assets referenced throughout the collection. For the curated list of papers that builds on this foundation, see [Research Papers](#3). For documented open-source implementations, see [Codebases](#4).

---

## What Is a Diffusion Probabilistic Model?

A **diffusion probabilistic model** is a generative model that learns to reverse a gradual noising process. During training, data (e.g., an action sequence or trajectory) is progressively corrupted with Gaussian noise across `T` timesteps. The model learns to invert this corruption step by step, recovering structured outputs from pure noise.

In the context of RL, the "data" being generated is not an image but a **decision-relevant artifact**: either a full trajectory of states and actions, or a single action to be executed by an agent.

The denoising process is illustrated in [diffuser.png]() and [diffusion.png](), the two image assets included in the repository root.

---

## The Two Foundational Roles

The README's overview section ([README.md:35-50]()) establishes two distinct papers as the conceptual anchors for the entire collection. Every subsequent paper in the repository extends, adapts, or refines one or both of these roles.

**Foundational roles and their defining papers**

| Role | Paper | Venue | Core Idea |
|---|---|---|---|
| **Trajectory Planner** | *Planning with Diffusion for Flexible Behavior Synthesis* — Janner et al. | ICML 2022 | Cast trajectory optimization as a diffusion process; plan by iteratively refining entire trajectories |
| **Policy Representation** | *Diffusion Policies as an Expressive Policy Class for Offline RL* — Wang et al. | NeurIPS Deep RL Workshop 2022 | Form policy as a conditional diffusion model with states as the condition; optimize policy directly in offline RL |

Sources: [README.md:35-50](), [README.md:586-600]()

---

### Role 1: Diffusion as a Trajectory Planner

Introduced by Janner et al. ([README.md:595-600]()), this formulation treats the entire trajectory `τ = (s₀, a₀, s₁, a₁, …, sT, aT)` as the object to be generated by the diffusion model.

Instead of selecting a single action at each step via a policy, the model **denoises a complete trajectory**, then executes the first action. Reward-guidance (classifier-guided or classifier-free) steers the denoising process toward high-return trajectories.

**Illustration: Trajectory Planner Formulation**

```mermaid
flowchart LR
    N["Gaussian Noise\n(random trajectory)"]
    D1["Denoising Step t=T"]
    D2["Denoising Step t=T-1"]
    D3["..."]
    D4["Denoising Step t=0"]
    T["Refined Trajectory\n(s0,a0,...,sH,aH)"]
    G["Reward / Goal Guidance"]

    N --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> T
    G --> D1
    G --> D2
    G --> D4
```

Sources: [README.md:37-39](), [README.md:595-600]()

---

### Role 2: Diffusion as a Policy Representation

Introduced by Wang et al. ([README.md:586-591]()), this formulation uses the diffusion model as the policy itself: `π(a | s) = p_θ(a | s)`, where the condition is the current state `s` and the output is an action `a`.

This is referred to as **Diffusion-QL** in the literature. Rather than planning over entire trajectories, the model generates a single action conditioned on the current state, functioning as an expressive replacement for Gaussian or deterministic policies.

**Illustration: Policy Representation Formulation**

```mermaid
flowchart LR
    S["State s_t\n(condition)"]
    N["Gaussian Noise a^T"]
    D1["Denoising Step T"]
    D2["Denoising Step T-1"]
    D3["..."]
    D4["Denoising Step 0"]
    A["Action a_t"]

    S --> D1
    S --> D2
    S --> D4
    N --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> A
```

Sources: [README.md:41-43](), [README.md:586-591]()

---

## Comparison of the Two Roles

```mermaid
flowchart TD
    DM["Diffusion Probabilistic Model"]

    DM --> R1["Role 1: Trajectory Planner\nJanner et al., ICML 2022"]
    DM --> R2["Role 2: Policy Representation\nWang et al., NeurIPS Workshop 2022"]

    R1 --> R1A["Output: full trajectory\n(s0,a0,...,sH,aH)"]
    R1 --> R1B["Mechanism: guided trajectory denoising"]
    R1 --> R1C["Codebase: diffuser (jannerm/diffuser)"]

    R2 --> R2A["Output: single action a_t"]
    R2 --> R2B["Mechanism: state-conditioned action denoising"]
    R2 --> R2C["Codebase: diffusion-policies-for-offline-rl"]
```

| Dimension | Trajectory Planner | Policy Representation |
|---|---|---|
| **Output** | Full trajectory `τ` | Single action `a` |
| **Condition** | Goal, reward, or task specification | Current state `s` |
| **Horizon** | Long-horizon, explicit planning | Single-step inference |
| **RL setting** | Model-based offline RL | Model-free offline RL |
| **Guidance** | Classifier-guided reward shaping | Q-value regularization (e.g., Diffusion-QL) |
| **Reference implementation** | `jannerm/diffuser` | `zhendong-wang/diffusion-policies-for-offline-rl` |

Sources: [README.md:35-50](), [README.md:586-600]()

---

## Key Advantages Over Conventional RL Methods

The README explicitly enumerates three advantages ([README.md:45-50]()) that motivate the use of diffusion models in RL settings.

### 1. Bypasses Bootstrapping for Credit Assignment

Conventional value-based RL (e.g., Q-learning, TD learning) relies on **bootstrapping**: value estimates are computed recursively from future estimates, which can be inaccurate or unstable in sparse-reward, long-horizon tasks.

Diffusion-based planners generate entire trajectories in one pass, so credit assignment does not depend on multi-step recursive estimates.

### 2. Avoids Short-Sighted Behaviors from Reward Discounting

When rewards are discounted over long horizons, agents trained with standard RL often learn short-sighted policies that sacrifice long-term returns. Trajectory-level diffusion planning reasons over the full horizon jointly, avoiding this structural bias.

### 3. Scalability and Multi-Modal Distribution Modeling

Diffusion models are well-established in vision and language for handling **multi-modal data distributions** — a single model can represent multiple distinct modes rather than collapsing to the average. In RL:

- **Multi-modal action distributions**: When offline data contains diverse behavior strategies, a Gaussian policy would average them into a single suboptimal mode. A diffusion policy captures all modes.
- **Scalability**: The same architectural patterns (score networks, U-Nets, transformers) developed for image generation apply directly to trajectory generation.

```mermaid
flowchart LR
    subgraph "Conventional RL Limitations"
        B1["Bootstrapping\n(unstable credit assignment)"]
        B2["Discount factor γ\n(short-sighted behavior)"]
        B3["Unimodal policy\n(e.g., Gaussian)"]
    end

    subgraph "Diffusion Model Properties"
        D1["Trajectory-level generation\n(no bootstrapping needed)"]
        D2["Full-horizon planning\n(no discounting bias)"]
        D3["Multi-modal generation\n(captures all behavior modes)"]
    end

    B1 -- "addressed by" --> D1
    B2 -- "addressed by" --> D2
    B3 -- "addressed by" --> D3
```

Sources: [README.md:45-50]()

---

## Visual Assets in the Repository

Two image files are referenced directly in the overview section of `README.md`:

| Asset | Referenced At | Depicts |
|---|---|---|
| `diffuser.png` | [README.md:39]() | The Diffuser model (Janner et al.) — iterative trajectory denoising process |
| `diffusion.png` | [README.md:43]() | Diffusion-QL (Wang et al.) — conditional action denoising for policy learning |

Both assets are stored at the repository root and serve as the primary visual introduction to the two foundational roles described above.

Sources: [README.md:39](), [README.md:43]()

---

## Research Themes That Follow From These Foundations

The entire paper taxonomy (see [Research Papers](#3)) is organized around extensions and specializations of the two roles described above. The mindmap below traces how core research themes map back to one or both foundational roles.

```mermaid
mindmap
  root(("Diffusion Models\nin RL"))
    ("Role 1: Trajectory Planner")
      ("Trajectory Optimization")
      ("Model-Based RL")
      ("World Models")
      ("Hierarchical Planning")
      ("Long-Horizon Tasks")
      ("Autonomous Driving")
    ("Role 2: Policy Representation")
      ("Offline RL")
      ("Policy Optimization")
      ("Behavior Cloning")
      ("Imitation Learning")
      ("Goal-Conditioned RL")
      ("Score Regularized Policy Optimization")
    ("Both Roles")
      ("Data Synthesis and Augmentation")
      ("Multi-Agent Systems")
      ("Safe RL")
      ("Guidance Mechanisms")
      ("RLHF and Alignment")
      ("Robotics and Manipulation")
```

Sources: [README.md:35-61](), [README.md:586-600]()

---

# Page: Research Papers

# Research Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the paper collection that forms the core of this repository: its entry format, the fields each record contains, and the two orthogonal axes along which papers are indexed. For a conceptual explanation of why diffusion models are applied to RL in the first place, see the [Diffusion Models in Reinforcement Learning](#2) page. For topic-grouped paper listings see [Papers by Research Topic](#3.1); for venue-grouped listings see [Papers by Publication Venue](#3.2).

---

## Scope and Structure

The repository's `Papers` section in [README.md:51-601]() is a flat list of entries, divided into subsections by publication venue and year. The collection spans foundational work from ICML 2022 through active preprints on Arxiv, covering a wide range of applications of diffusion models to reinforcement learning.

Two navigation axes are provided:

| Axis | Description | See |
|---|---|---|
| **By Research Topic** | Papers grouped under themes such as Offline RL, Planning, Robotics, Multi-Agent, Safe RL, etc. | [Section 3.1](#3.1) |
| **By Publication Venue** | Papers grouped under NeurIPS, ICML, ICLR, CVPR, ICRA, and Arxiv, sorted chronologically within each venue. | [Section 3.2](#3.2) |

---

## Paper Entry Format

Every paper record follows the format defined at [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key
  - code
  - experiment environment
```

The following table defines each field and its content conventions.

| Field | Key in README | Description |
|---|---|---|
| **Title + Link** | `[title](paper link)` | Paper title hyperlinked to the paper PDF or abstract page. |
| **Authors** | first indented line | Comma-separated list of all authors. |
| **Publisher** | `publisher` | Conference or venue name and year (e.g., `NeurIPS 2023`). Omitted for Arxiv entries. |
| **Key** | `key` | Comma-separated research topic tags (e.g., `Offline RL, Diffusion Models, Classifier-guided`). |
| **Code** | `code` | Optional link labeled `[official]` or `[unofficial]`. Present only when code is publicly available. |
| **Experiment Environment** | `ExpEnv` | Benchmark or simulator used in experiments (e.g., `D4RL`, `MuJoCo`, `Atari 100k`). |

**Example entry** — [README.md:595-600]():

```
- [Planning with Diffusion for Flexible Behavior Synthesis](https://arxiv.org/abs/2205.09991)
  - Michael Janner, Yilun Du, Joshua B. Tenenbaum, Sergey Levine
  - Publisher: ICML 2022 (long talk)
  - Key: Offline RL, Model-based RL, Trajectory Optimization, Classifier-guided
  - Code: [official](https://github.com/jannerm/diffuser)
  - ExpEnv: MuJoco, D4RL
```

Sources: [README.md:53-61](), [README.md:595-600]()

---

## Anatomy of an Entry

**Diagram: Paper Entry Field Structure**

```mermaid
graph TD
    ENTRY["README.md paper entry"]

    ENTRY --> TITLE["title + paper link\n(required)"]
    ENTRY --> AUTHORS["author list\n(required)"]
    ENTRY --> PUBLISHER["publisher field\n(omitted for Arxiv)"]
    ENTRY --> KEY["key field\ncomma-separated topic tags"]
    ENTRY --> CODE["code field\n[official] or [unofficial]\n(optional)"]
    ENTRY --> EXPENV["ExpEnv field\nbenchmark or simulator name\n(optional)"]

    KEY --> K1["Offline RL"]
    KEY --> K2["Trajectory Optimization"]
    KEY --> K3["Classifier-guided"]
    KEY --> K4["Robotics"]
    KEY --> K5["Multi-agent"]
    KEY --> KMORE["... ~30 distinct tags"]

    EXPENV --> E1["D4RL"]
    EXPENV --> E2["MuJoCo"]
    EXPENV --> E3["Atari 100k"]
    EXPENV --> E4["IsaacGym"]
    EXPENV --> EMORE["... other simulators"]
```

Sources: [README.md:53-61](), [README.md:63-601]()

---

## Collection Overview

The table below summarises the venues and approximate paper counts in the current `README.md`.

| Venue | Years Covered | Approx. Papers |
|---|---|---|
| Arxiv | Ongoing | ~27 |
| NeurIPS | 2022, 2023, 2024, 2025 | ~28 |
| ICML | 2022, 2023, 2024, 2025 | ~12 |
| ICLR | 2023, 2024, 2025 | ~18 |
| CVPR | 2024 | 2 |
| ICRA | 2023 | 1 |

Sources: [README.md:17-34](), [README.md:63-601]()

---

## Dual Indexing Structure

Papers carry both a `publisher` field and a `key` field, enabling two independent traversal strategies.

**Diagram: Dual-Index Structure in README.md**

```mermaid
flowchart LR
    subgraph README_Papers ["README.md — Papers Section"]
        E1["entry: title, publisher, key, code, ExpEnv"]
    end

    E1 -->|"publisher field"| VENUE["Venue Index\n(Section 3.2)"]
    E1 -->|"key field"| TOPIC["Topic Index\n(Section 3.1)"]

    VENUE --> V1["NeurIPS 2022–2025"]
    VENUE --> V2["ICML 2022–2025"]
    VENUE --> V3["ICLR 2023–2025"]
    VENUE --> V4["CVPR 2024"]
    VENUE --> V5["ICRA 2023"]
    VENUE --> V6["Arxiv (rolling)"]

    TOPIC --> T1["Offline RL"]
    TOPIC --> T2["Trajectory Planning"]
    TOPIC --> T3["Model-Based RL / World Models"]
    TOPIC --> T4["Imitation / Behavior Cloning"]
    TOPIC --> T5["Data Synthesis"]
    TOPIC --> T6["Robotics / Manipulation"]
    TOPIC --> T7["Multi-Agent Systems"]
    TOPIC --> T8["Safe RL"]
    TOPIC --> T9["Autonomous Driving"]
    TOPIC --> T10["RLHF / Alignment"]
    TOPIC --> T11["Consistency Policy / Flow Matching"]
```

Sources: [README.md:51-61](), [README.md:17-34]()

---

## Topic Key Taxonomy

The `key` field is the primary mechanism for associating a paper with one or more research themes. The tags are informal free-text strings; the table below maps the most frequently occurring tag clusters to the thematic groups used in [Section 3.1](#3.1).

| Thematic Group | Representative `key` values in README |
|---|---|
| Offline RL | `Offline RL`, `Offline Reinforcement Learning`, `offline RL` |
| Policy Optimization | `Policy Optimization`, `Actor-Critic`, `Score Regularized Policy Optimization` |
| Planning | `Trajectory Optimization`, `Diffusion-Based Planning`, `Hierarchical Planning` |
| Model-Based RL | `Model-Based RL`, `world models`, `World Modeling` |
| Imitation / BC | `Imitation Learning`, `Behavior Cloning`, `visual imitation learning` |
| Data Synthesis | `Data Synthesizer`, `Data Augmentation`, `data augmentation pipeline` |
| Robotics | `Robotics`, `Robot Manipulation`, `Dexterous Grasping` |
| Multi-Agent | `Multi-agent`, `Multi-Agent Reinforcement Learning (MARL)` |
| Safe RL | `Safe Reinforcement Learning`, `Constrained RL`, `Safe offline RL` |
| Goal-Conditioned | `Goal-Conditioned RL`, `Goal-Conditioned Imitation Learning` |
| Language Control | `language`, `Language Control`, `Text-Conditioned Diffusion` |
| Autonomous Driving | `autonomous driving`, `Traffic Simulation` |
| RLHF / Alignment | `RLHF`, `Alignment`, `Preference aligning` |
| Guidance Mechanisms | `Classifier-guided`, `Classifier-free`, `Reward-Conditioned` |
| Emerging | `Consistency policy`, `Flow Matching`, `Inverse RL` |

Sources: [README.md:63-601]()

---

## Experiment Environments

The `ExpEnv` field identifies the simulators and benchmarks used. The most commonly referenced environments appear across many papers and serve as de-facto standard evaluation settings in this research area.

**Diagram: Common ExpEnv Values and Associated Venues/Topics**

```mermaid
graph LR
    subgraph Benchmarks ["Common ExpEnv Values"]
        D4RL["D4RL"]
        MUJOCO["MuJoCo / Gym MuJoCo"]
        ATARI["Atari 100k"]
        ROBOMIMIC["Robomimic"]
        ISAAC["IsaacGym / IsaacLab"]
        NUSCENES["nuScenes / nuPlan"]
        SMAC["SMAC"]
        CALVIN["CALVIN"]
        DSRL["DSRL"]
    end

    D4RL -->|"used by"| OFFLINE_RL["Offline RL papers"]
    MUJOCO -->|"used by"| CONT_CTRL["Continuous Control papers"]
    ATARI -->|"used by"| WORLDMODEL["World Model papers"]
    ROBOMIMIC -->|"used by"| ROBOT["Robotics / Manipulation papers"]
    ISAAC -->|"used by"| DEXT["Dexterous Grasping / On-Policy papers"]
    NUSCENES -->|"used by"| DRIVING["Autonomous Driving papers"]
    SMAC -->|"used by"| MARL["Multi-Agent papers"]
    CALVIN -->|"used by"| LANG["Language-Conditioned papers"]
    DSRL -->|"used by"| SAFE["Safe RL papers"]
```

Sources: [README.md:63-601]()

---

## Sub-pages

| Page | Contents |
|---|---|
| [Papers by Research Topic](#3.1) | All papers grouped and described by primary research theme, covering the full topic taxonomy. |
| [Papers by Publication Venue](#3.2) | All papers indexed by conference/preprint venue and year. |

---

# Page: Papers by Research Topic

# Papers by Research Topic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page is a thematic cross-index of all papers in the repository, grouped by primary research theme. Topics are derived from the `Key:` field in each paper entry in [README.md:53-61](). A single paper may appear under multiple topics when its `Key:` tags span several themes.

This is complementary to the venue-based index in [3.2](#3.2). For an explanation of the paper entry format (`title`, `author`, `publisher`, `key`, `code`, `ExpEnv`), see [3](#3). For foundational background on why diffusion models are used in RL at all, see [2](#2).

---

## Topic Taxonomy

All research themes in this collection emerge from the `Key:` tags used in [README.md:63-601](). The diagram below shows the full taxonomy.

**Figure 1 — Research Topic Taxonomy**

```mermaid
mindmap
  root(("Diffusion\nModels\nin RL"))
    "Offline RL"
      "Policy Optimization"
      "Constrained Policy Search"
      "OOD Generalization"
      "Score Regularized PO"
    "Planning"
      "Trajectory Optimization"
      "Diffusion-Based Planning"
      "Hierarchical Planning"
    "World Models"
      "Model-Based RL"
      "World Models"
    "Behavior Learning"
      "Imitation Learning"
      "Behavior Cloning"
      "Goal-Conditioned RL"
      "Offline Meta-RL"
    "Data Generation"
      "Data Synthesizer"
      "Data Augmentation"
    "Guidance Mechanisms"
      "Classifier-Guided"
      "Classifier-Free"
      "RLHF"
      "Preference Learning"
    "Applications"
      "Robotics"
      "Autonomous Driving"
      "Traffic Simulation"
      "Multi-Agent"
      "Safe RL"
    "Emerging Topics"
      "Consistency Policy"
      "Flow Matching"
      "Language Control"
      "Inverse RL"
      "Multimodal"
```

Sources: [README.md:63-601]()

---

## Key Tag to Topic Mapping

The diagram below bridges **natural language topic names** to the **verbatim `Key:` tag strings** as they appear in README.md, along with the foundational paper entries that define each theme.

**Figure 2 — Key Tag Strings (README.md) to Research Topic Groups**

```mermaid
graph LR
    subgraph "README.md Key: field values"
        K1["'Offline RL'"]
        K2["'Policy Optimization'"]
        K3["'Trajectory Optimization'\n'Diffusion-Based Planning'"]
        K4["'world models'\n'Model-Based RL'"]
        K5["'Imitation Learning'\n'Behavior Cloning'"]
        K6["'Data Synthesizer'\n'Data Augmentation'"]
        K7["'Classifier-Guided'\n'Classifier-Free'"]
        K8["'RLHF'\n'Preference Learning'"]
        K9["'Robotics'\n'Multi-Agent'\n'Safe RL'"]
        K10["'Consistency Policy'\n'Flow Matching'\n'Inverse RL'"]
    end

    subgraph "Topic Sections"
        T1["Offline RL\n(see below)"]
        T2["Planning\n(see below)"]
        T3["World Models\n(see below)"]
        T4["Imitation & Behavior Cloning\n(see below)"]
        T5["Data Synthesis\n(see below)"]
        T6["Guidance Mechanisms\n(see below)"]
        T7["RLHF & Preference\n(see below)"]
        T8["Applications\n(see below)"]
        T9["Emerging Topics\n(see below)"]
    end

    K1 --> T1
    K2 --> T1
    K3 --> T2
    K4 --> T3
    K5 --> T4
    K6 --> T5
    K7 --> T6
    K8 --> T7
    K9 --> T8
    K10 --> T9
```

Sources: [README.md:53-61]()

---

## Approximate Paper Count by Topic

The table below gives a rough count of papers per topic (papers with multiple `Key:` tags are counted in each relevant topic).

| Topic | Approx. Papers |
|---|---|
| Offline RL | ~30 |
| Robotics & Manipulation | ~13 |
| Trajectory Planning | ~12 |
| Imitation Learning & Behavior Cloning | ~9 |
| Data Synthesis & Augmentation | ~6 |
| RLHF & Preference Alignment | ~5 |
| Multimodal | ~5 |
| Hierarchical RL | ~4 |
| Language-Conditioned Control | ~4 |
| Autonomous Driving & Traffic | ~4 |
| World Models & Model-Based RL | ~5 |
| Goal-Conditioned RL | ~3 |
| Multi-Agent Systems | ~3 |
| Consistency Policy & Flow Matching | ~3 |
| Safe RL | ~2 |
| Inverse RL | ~2 |

Sources: [README.md:63-601]()

---

## Offline RL

The largest topic cluster in the collection. Covers papers that use diffusion models as policy representations, behavior models, or planning mechanisms in the offline (batch) RL setting, where no online environment interaction is permitted during training.

The two foundational papers for this theme are **Diffusion Policies as an Expressive Policy Class** [README.md:586-591]() and **Planning with Diffusion for Flexible Behavior Synthesis** [README.md:595-600](), which introduced the two primary roles of diffusion models in offline RL (see [2](#2)).

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Planning with Diffusion for Flexible Behavior Synthesis | ICML | 2022 | Offline RL, Model-based RL, Trajectory Optimization, Classifier-guided |
| Diffusion Policies as an Expressive Policy Class | NeurIPS Workshop | 2022 | Offline RL, Policy Optimization |
| Is Conditional Generative Modeling all you need for Decision-Making? | ICLR | 2023 | Offline RL, Generative Model, Policy Optimization, Classifier-free |
| Offline RL via High-Fidelity Generative Behavior Modeling | ICLR | 2023 | Offline RL, Generative models |
| Contrastive Energy Prediction for Exact Energy-Guided Diffusion Sampling | ICML | 2023 | Offline RL, Constrained Policy Optimization, Classifier-guided |
| Efficient Diffusion Policies for Offline RL | NeurIPS | 2023 | Computational Efficiency, Offline RL |
| Reasoning with Latent Diffusion in Offline RL | ICLR | 2024 | Offline RL, Diffusion Models |
| DMBP: Diffusion Model Based Predictor for Robust Offline RL | ICLR | 2024 | Robust RL, Offline RL, Diffusion Models |
| Score Regularized Policy Optimization through Diffusion Behavior | ICLR | 2024 | Offline RL, Score Regularized Policy Optimization |
| Efficient Planning with Latent Diffusion | ICLR | 2024 | Offline RL, Offline Decision-Making |
| Flow to Better: Offline Preference-based RL | ICLR | 2024 | Preference-based RL, Offline RL |
| DiffStitch: Boosting Offline RL with Diffusion-based Trajectory Stitching | ICML | 2024 | Data Augmentation, Offline RL |
| Energy-Guided Diffusion Sampling for Offline-to-Online RL | ICML | 2024 | Data Distribution Shift, Offline RL |
| MADiff: Offline Multi-agent Learning with Diffusion Models | NeurIPS | 2024 | Offline RL, Multi-agent |
| What Makes a Good Diffusion Planner for Decision Making? | ICLR | 2025 | Offline RL, Planning |
| Prior-Guided Diffusion Planning for Offline RL | NeurIPS | 2025 | Offline RL, Planning, Guided Sampling |
| State-Covering Trajectory Stitching for Diffusion Planners | NeurIPS | 2025 | Offline RL, Trajectory Stitching |
| ADG: Ambient Diffusion-Guided Dataset Recovery | NeurIPS | 2025 | Offline RL, Dataset Recovery, Robustness |
| Structural Information-based Hierarchical Diffusion for Offline RL | NeurIPS | 2025 | Offline RL, Hierarchical Diffusion, Long-horizon |
| Diffusion Policies for OOD Generalization in Offline RL | Arxiv | — | Offline RL, OOD Generalization |
| IDQL: Implicit Q-Learning as an Actor-Critic with Diffusion Policies | Arxiv | — | Offline RL, Actor-Critic |
| Diffusion Actor-Critic: Constrained Policy Iteration as Diffusion Noise Regression | Arxiv | — | Offline RL, Actor-Critic |
| DiffCPS: Diffusion Model based Constrained Policy Search | Arxiv | — | Constrained Policy Search, Offline RL |
| Value Function Estimation using Conditional Diffusion Models | Arxiv | — | Offline RL, Off-policy Learning |

Sources: [README.md:586-601](), [README.md:549-601](), [README.md:372-384](), [README.md:419-473](), [README.md:85-98](), [README.md:135-163](), [README.md:208-251](), [README.md:283-286]()

---

## Policy Optimization

Papers that use diffusion models as the policy class in optimization-based RL. The central challenge is integrating the multi-step sampling of diffusion with policy gradient or Q-learning objectives.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Diffusion Policies as an Expressive Policy Class | NeurIPS Workshop | 2022 | Offline RL, Policy Optimization |
| Is Conditional Generative Modeling all you need? | ICLR | 2023 | Policy Optimization, Classifier-free |
| Imitating Human Behaviour with Diffusion Models | ICLR | 2023 | Policy Optimization, Imitation Learning |
| Score Regularized Policy Optimization through Diffusion Behavior | ICLR | 2024 | Score Regularized Policy Optimization |
| Learning Multimodal Behaviors from Scratch with Diffusion Policy Gradient | NeurIPS | 2024 | Multimodal Learning, Actor-Critic |
| Diffusion Actor-Critic with Entropy Regulator | NeurIPS | 2024 | Entropy Regulation, Multimodal Policy |
| GenPO: Generative Diffusion Models Meet On-Policy RL | NeurIPS | 2025 | On-Policy RL, Policy Optimization |

Sources: [README.md:586-591](), [README.md:549-560](), [README.md:440-445](), [README.md:328-331](), [README.md:354-357](), [README.md:218-221]()

---

## Trajectory Planning & Diffusion-Based Planning

Papers that cast planning or trajectory optimization as the diffusion process itself — generating full trajectories (state-action sequences) through iterative denoising. The foundational paper is **Planning with Diffusion for Flexible Behavior Synthesis** [README.md:595-600]() (ICML 2022).

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Planning with Diffusion for Flexible Behavior Synthesis | ICML | 2022 | Trajectory Optimization, Classifier-guided |
| Diffusion Model is an Effective Planner and Data Synthesizer | NeurIPS | 2023 | Diffusion-Based Planning, Multi-Task RL |
| MetaDiffuser: Diffusion Model as Conditional Planner | ICML | 2023 | Offline Meta-RL, Conditional Trajectory Generation |
| Simple Hierarchical Planning with Diffusion | ICLR | 2024 | Hierarchical Planning, Diffusion-Based Planning |
| Efficient Planning with Latent Diffusion | ICLR | 2024 | Offline Decision-Making, Diffusion Model |
| Resisting Stochastic Risks in Diffusion Planners with Trajectory Aggregation Tree | ICML | 2024 | Diffusion Planners, Stochastic Risk |
| Model-Based Diffusion for Trajectory Optimization | NeurIPS | 2024 | Model-Based Diffusion, Trajectory Optimization |
| What Makes a Good Diffusion Planner for Decision Making? | ICLR | 2025 | Diffusion Models, Planning |
| Diffusion-based Planning for Autonomous Driving with Flexible Guidance | ICLR | 2025 | Diffusion Planning, Autonomous Driving |
| Prior-Guided Diffusion Planning for Offline RL | NeurIPS | 2025 | Planning, Guided Sampling |
| State-Covering Trajectory Stitching for Diffusion Planners | NeurIPS | 2025 | Trajectory Optimization, Planning |
| Diffusion-based Generation, Optimization, and Planning in 3D Scenes | Arxiv | — | 3D Scene Understanding, Planning |

Sources: [README.md:595-600](), [README.md:447-452](), [README.md:365-370](), [README.md:333-336](), [README.md:527-531](), [README.md:498-502](), [README.md:283-292](), [README.md:228-246](), [README.md:189-193]()

---

## World Models & Model-Based RL

Papers where diffusion models serve as world models — learning the environment's transition dynamics to enable planning without direct interaction.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Planning with Diffusion for Flexible Behavior Synthesis | ICML | 2022 | Model-based RL, Trajectory Optimization |
| Learning Unsupervised World Models for Autonomous Driving via Discrete Diffusion | ICLR | 2024 | Discrete Diffusion, World Model, Autonomous Driving |
| Diffusion for World Modeling: Visual Details Matter in Atari | NeurIPS | 2024 | Diffusion Models, World Modeling |
| World Models via Policy-Guided Trajectory Diffusion | Arxiv | — | World Models, Model-based RL, Policy Guidance |
| Enhancing Memory and Imagination Consistency in Diffusion-based World Models | Arxiv | — | Model-Based RL, Diffusion Models, Selective State Spaces |

Sources: [README.md:595-600](), [README.md:461-466](), [README.md:338-341](), [README.md:140-143](), [README.md:70-73]()

---

## Imitation Learning & Behavior Cloning

Papers that apply diffusion models to learn from demonstrations without explicit reward signals. Diffusion models are well-suited here because they naturally capture multi-modal action distributions from human or expert data.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Imitating Human Behaviour with Diffusion Models | ICLR | 2023 | Imitation Learning, Classifier-free |
| Diffusion Policy: Visuomotor Policy Learning via Action Diffusion | Arxiv | — | Robot Manipulation, Visuomotor |
| Goal-Conditioned Imitation Learning using Score-based Diffusion Policies | Arxiv | — | Goal-Conditioned Imitation Learning, Classifier-free |
| 3D Diffusion Policy: Generalizable Visuomotor Policy Learning | Arxiv | — | 3D Diffusion Policy, Visual Imitation Learning |
| To the Noise and Back: Diffusion for Shared Autonomy | Arxiv | — | Imitation, Robotics |
| PlayFusion: Skill Acquisition via Diffusion from Language-Annotated Play | Arxiv | — | Imitation, Robotics, Language |
| XSkill: Cross Embodiment Skill Discovery | Arxiv | — | Imitation, Robotics |
| Bidirectional Decoding: Improving Action Chunking via Closed-Loop Resampling | ICLR | 2025 | Robot Learning, Action Chunking |
| Flow-Based Single-Step Completion for Efficient Policy Learning | Arxiv | — | Behavior Cloning, Flow Matching |

Sources: [README.md:556-560](), [README.md:184-199](), [README.md:80-83](), [README.md:100-113](), [README.md:294-297](), [README.md:65-68]()

---

## Offline Meta-RL

Papers that use diffusion models in the meta-learning setting — generalizing to unseen tasks from offline data.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| MetaDiffuser: Diffusion Model as Conditional Planner for Offline Meta-RL | ICML | 2023 | Offline Meta-RL, Conditional Trajectory Generation, Classifier-guided |

Sources: [README.md:527-531]()

---

## Data Synthesis & Augmentation

Papers that use diffusion models to generate or augment training data, rather than as a direct policy or planner. This includes synthetic experience replay, generative data augmentation for robotics, and dataset recovery.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Diffusion Model is an Effective Planner and Data Synthesizer for Multi-Task RL | NeurIPS | 2023 | Multi-task RL, Data Synthesis |
| DiffStitch: Boosting Offline RL with Diffusion-based Trajectory Stitching | ICML | 2024 | Data Augmentation, Offline RL |
| ADG: Ambient Diffusion-Guided Dataset Recovery | NeurIPS | 2025 | Dataset Recovery, Offline RL Robustness |
| GenAug: Retargeting behaviors to unseen situations via Generative Augmentation | Arxiv | — | Data Synthesizer, Robotics |
| Scaling Robot Learning with Semantically Imagined Experience | Arxiv | — | Data Synthesizer, Robotics |
| Synthetic Experience Replay | Arxiv | — | Data Synthesizer |

Sources: [README.md:498-502](), [README.md:372-377](), [README.md:223-226](), [README.md:120-133]()

---

## Robotics & Manipulation

Papers where the primary application domain is physical robot control: manipulation, grasping, locomotion, or navigation. Many imitation learning and behavior cloning papers (above) also fall here; this section emphasizes the robotics application angle specifically.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Learning Score-based Grasping Primitive for Human-assisting Dexterous Grasping | NeurIPS | 2023 | Residual Policy Learning, Dexterous Grasping |
| Hierarchical Diffusion Policy for Kinematics-Aware Multi-Task Manipulation | CVPR | 2024 | Long-horizon Task Planning, Diffusion Models |
| NIFTY: Neural Object Interaction Fields for Guided Human Motion Synthesis | CVPR | 2024 | 3D Motion Generation, Human-Object Interaction |
| Diffusion Policy: Visuomotor Policy Learning via Action Diffusion | Arxiv | — | Robot Manipulation |
| 3D Diffusion Policy | Arxiv | — | Visual Imitation Learning, MetaWorld, Adroit |
| To the Noise and Back: Diffusion for Shared Autonomy | Arxiv | — | Imitation, Robotics, Human-in-the-loop |
| PlayFusion: Skill Acquisition via Diffusion from Language-Annotated Play | Arxiv | — | Imitation, Robotics, Language |
| XSkill: Cross Embodiment Skill Discovery | Arxiv | — | Imitation, Robotics |
| Diffusion Co-Policy for Synergistic Human-Robot Collaborative Tasks | Arxiv | — | Human-in-the-loop, Robotics |
| GenAug: Retargeting behaviors via Generative Augmentation | Arxiv | — | Data Synthesizer, Robotics |
| Scaling Robot Learning with Semantically Imagined Experience | Arxiv | — | Data Synthesizer, Robotics |
| Goal-Conditioned Imitation Learning using Score-based Diffusion Policies | Arxiv | — | Goal-Conditioned Imitation, Robotics |
| Bidirectional Decoding | ICLR | 2025 | Robot Learning, Action Chunking |

Sources: [README.md:504-509](), [README.md:396-401](), [README.md:389-394](), [README.md:80-128](), [README.md:184-199](), [README.md:115-118](), [README.md:294-297]()

---

## Hierarchical RL

Papers that decompose long-horizon tasks using hierarchical diffusion processes — typically a high-level planner generating subgoals and a low-level policy executing them.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Hierarchical Diffusion for Offline Decision Making | ICML | 2023 | Hierarchical Offline RL, Long Horizon Task, Classifier-free |
| Hierarchical Diffusion Policy for Kinematics-Aware Manipulation | CVPR | 2024 | Long-horizon Task Planning, Diffusion Models |
| Simple Hierarchical Planning with Diffusion | ICLR | 2024 | Hierarchical Offline RL, Hierarchical Planning |
| Structural Information-based Hierarchical Diffusion for Offline RL | NeurIPS | 2025 | Hierarchical Diffusion, Long-horizon Planning |

Sources: [README.md:533-538](), [README.md:396-401](), [README.md:447-452](), [README.md:248-251]()

---

## Multi-Agent Systems

Papers applying diffusion models to cooperative or competitive multi-agent settings. The `Key:` tag used is `Multi-Agent`, `Multi-agent`, or `MARL`.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Guided Conditional Diffusion for Controllable Traffic Simulation | ICRA | 2023 | Traffic Simulation, Multi-Agent, Classifier-free |
| MADiff: Offline Multi-agent Learning with Diffusion Models | NeurIPS | 2024 | Offline RL, Multi-agent, Coordination |
| Graph Diffusion for Robust Multi-Agent Coordination | ICML | 2025 | MARL, Graph Diffusion, Offline RL, Policy Robustness |

Sources: [README.md:571-575](), [README.md:343-347](), [README.md:174-177](), [README.md:255-258]()

---

## Safe RL

Papers that use diffusion models to enforce constraints or safety requirements during policy learning.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Safe Offline Reinforcement Learning with Feasibility-Guided Diffusion Model | ICLR | 2024 | Time-independent Classifier-guided, Safe Offline RL |
| Don't Trade Off Safety: Diffusion Regularization for Constrained Offline RL | NeurIPS | 2025 | Safe RL, Constrained RL, Diffusion Models |

Sources: [README.md:405-410](), [README.md:208-211]()

---

## Goal-Conditioned RL

Papers that condition the diffusion policy on a goal state or image, either at training or inference time.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Goal-Conditioned Imitation Learning using Score-based Diffusion Policies | Arxiv | — | Goal-Conditioned Imitation Learning, Classifier-free |
| Learning to Reach Goals via Diffusion | Arxiv | — | Constrained Policy Search, Offline Goal-Conditioned RL |
| Flow-Based Single-Step Completion for Efficient Policy Learning | Arxiv | — | Goal-Conditioned RL, Flow Matching, Behavior Cloning |

Sources: [README.md:195-199](), [README.md:159-162](), [README.md:65-68]()

---

## Language-Conditioned Control

Papers that use natural language (text prompts, task descriptions, or annotated play data) to condition diffusion policies.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Learning Universal Policies via Text-Guided Video Generation | NeurIPS | 2023 | Text-Guided Image Synthesis, Sequential Decision Making |
| Language Control Diffusion: Efficiently Scaling through Space, Time, and Tasks | ICLR | 2024 | Planning, Diffusion, Language, RL |
| Text-Aware Diffusion for Policy Learning | NeurIPS | 2024 | Text-Conditioned Diffusion, Zero-Shot Reward, Policy Learning |
| PlayFusion: Skill Acquisition via Diffusion from Language-Annotated Play | Arxiv | — | Imitation, Language-Conditioned, Robotics |

Sources: [README.md:492-496](), [README.md:475-480](), [README.md:323-326](), [README.md:105-108]()

---

## Autonomous Driving & Traffic Simulation

Papers that apply diffusion models in the autonomous driving domain — either as world models, trajectory planners, or traffic simulators.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Guided Conditional Diffusion for Controllable Traffic Simulation | ICRA | 2023 | Traffic Simulation, Multi-Agent, Classifier-free |
| Learning Unsupervised World Models for Autonomous Driving via Discrete Diffusion | ICLR | 2024 | Discrete Diffusion, World Model, Autonomous Driving |
| Diffusion-based Planning for Autonomous Driving with Flexible Guidance | ICLR | 2025 | Diffusion Planning, Autonomous Driving |
| RobustLight: Improving Robustness via Diffusion RL for Traffic Signal Control | ICML | 2025 | Diffusion, Traffic Signal Control, Robustness |

Sources: [README.md:571-575](), [README.md:461-466](), [README.md:288-292](), [README.md:265-268]()

---

## RLHF & Preference Alignment

Papers that use RL from human feedback (RLHF), preference learning, or reward-model-based fine-tuning to align diffusion model outputs to desired behaviors.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Optimizing DDPM Sampling with Shortcut Fine-Tuning | ICML | 2023 | Training Diffusion with RL, Sampling Optimization |
| Training Diffusion Models with Reinforcement Learning | ICLR | 2024 | RLHF, Diffusion Models |
| AlignDiff: Aligning Diverse Human Preferences via Diffusion | ICLR | 2024 | RLHF, Alignment, Classifier-free |
| Flow to Better: Offline Preference-based RL via Preferred Trajectory Generation | ICLR | 2024 | Preference-based RL, Conditional Generative Modeling |
| PrefPaint: Aligning Image Inpainting Diffusion Model with Human Preference | NeurIPS | 2024 | Image Inpainting, RLHF, Human Preference Alignment |

Sources: [README.md:520-524](), [README.md:412-417](), [README.md:164-167](), [README.md:433-438](), [README.md:468-473](), [README.md:312-316]()

---

## Guidance Mechanisms

Several papers are specifically concerned with *how* to guide the diffusion process with reward or constraint signals. The two primary mechanisms used across the collection are **classifier-guided** and **classifier-free** guidance.

**Figure 3 — Guidance Mechanism Taxonomy**

```mermaid
graph TD
    G["Guidance Mechanisms\nin Diffusion-RL Papers"]

    G --> CG["Classifier-Guided\nKey: 'Classifier-guided'"]
    G --> CF["Classifier-Free\nKey: 'Classifier-free'"]
    G --> EBG["Energy-Based Guidance\nKey: 'Contrastive Energy Prediction'"]

    CG --> CG1["Planning with Diffusion\n(README.md:595-600)\nICML 2022"]
    CG --> CG2["MetaDiffuser\n(README.md:527-531)\nICML 2023"]
    CG --> CG3["Contrastive Energy Prediction\n(README.md:540-545)\nICML 2023"]
    CG --> CG4["Safe Offline RL with FISOR\n(README.md:405-410)\nICLR 2024"]

    CF --> CF1["Is Conditional Generative Modeling\nall you need?\n(README.md:549-554)\nICLR 2023"]
    CF --> CF2["Hierarchical Diffusion for\nOffline Decision Making\n(README.md:533-538)\nICML 2023"]
    CF --> CF3["MADiff\n(README.md:174-177)\nArxiv"]
    CF --> CF4["AlignDiff\n(README.md:164-167)\nICLR 2024"]

    EBG --> EBG1["Energy-Guided Diffusion Sampling\n(README.md:379-384)\nICML 2024"]
```

Sources: [README.md:527-531](), [README.md:540-545](), [README.md:549-554](), [README.md:533-538](), [README.md:174-177](), [README.md:379-384](), [README.md:405-410]()

---

## Consistency Policy & Flow Matching

Emerging alternatives to standard DDPM-based diffusion for policy learning. Consistency models require fewer denoising steps (potentially single-step inference), and flow matching provides a more direct trajectory between noise and data distributions.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Boosting Continuous Control with Consistency Policy | Arxiv | — | Q-learning, Consistency Policy, Sample Efficiency |
| Consistency Models as a Rich and Efficient Policy Class for RL | Arxiv | — | Consistency Policy, Three Typical RL Settings |
| Flow-Based Single-Step Completion for Efficient Policy Learning | Arxiv | — | Flow Matching, Behavior Cloning, Goal-Conditioned RL |

Sources: [README.md:149-152](), [README.md:169-172](), [README.md:65-68]()

---

## Inverse RL

Papers that use score-based or energy-based diffusion models for inverse reinforcement learning — recovering reward functions or target distributions from demonstrations.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| TarGF: Learning Target Gradient Field to Rearrange Objects | NeurIPS | 2022 | Inverse RL, Goal Specification, Score-based Diffusion |
| Maximum Entropy Inverse RL of Diffusion Models with Energy-Based Models | NeurIPS | 2024 | Maximum Entropy IRL, Energy-Based Models, Anomaly Detection |

Sources: [README.md:579-584](), [README.md:318-321]()

---

## Multimodal & Generative Applications

Papers that apply diffusion models to settings involving multimodal data or that extend diffusion-RL integration beyond locomotion tasks — including vision-language models, drug design, and diffusion language models.

| Paper | Venue | Year | Key Tags |
|---|---|---|---|
| Amortizing Intractable Inference in Diffusion Models for Vision, Language, and Control | NeurIPS | 2024 | Amortized Inference, Vision, Language, Offline RL |
| Learning Multimodal Behaviors from Scratch with Diffusion Policy Gradient | NeurIPS | 2024 | Multimodal Learning, Actor-Critic |
| Diffusion Actor-Critic with Entropy Regulator | NeurIPS | 2024 | Entropy Regulation, Multimodal Policy |
| Graph Diffusion Policy Optimization | NeurIPS | 2024 | Graph Generation, Drug Design |
| MMaDA: Multimodal Large Diffusion Language Models | NeurIPS | 2025 | Multimodal Diffusion, Reinforcement Learning |
| Transfusion: Predict the Next Token and Diffuse Images | ICLR | 2025 | Multimodal Foundation Model, Diffusion, Next Token Prediction |
| Uncertainty-Aware Multi-Objective RL-Guided Diffusion for 3D Molecular Design | NeurIPS | 2025 | 3D Molecular Design, Multi-Objective RL |
| Scaling Reasoning in Diffusion LLMs via RL | NeurIPS | 2025 | Diffusion Language Models, Post-training RL, Reasoning |
| Reinforcing the Diffusion Chain of Lateral Thought | NeurIPS | 2025 | Diffusion Language Models, Reasoning |

Sources: [README.md:349-352](), [README.md:328-331](), [README.md:354-357](), [README.md:306-310](), [README.md:233-236](), [README.md:278-281](), [README.md:238-241](), [README.md:203-206](), [README.md:213-216]()

---

## Survey

One paper provides a comprehensive survey of the entire area:

| Paper | Key Tags |
|---|---|
| Diffusion Models for Reinforcement Learning: A Survey [README.md:145-147]() | survey |

Sources: [README.md:145-147]()

---

# Page: Papers by Publication Venue

# Papers by Publication Venue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page indexes all research papers in the repository organized by the conference or preprint venue where they were published. It covers every venue tracked in `README.md`: NeurIPS, ICML, ICLR, CVPR, ICRA (each spanning multiple years), and the rolling Arxiv preprint section.

For information on the same papers grouped by *research theme* (e.g., Offline RL, Planning, Robotics), see [Papers by Research Topic](#3.1). For the entry format used for each paper listing, see [Research Papers](#3).

---

## Venue Structure Overview

All venue sections live inside the `## Papers` block in `README.md` [README.md:51-601](). The README organizes them in reverse-chronological order (newest first), with Arxiv at the top as a rolling list of preprints.

**Venue and year coverage diagram:**

```mermaid
graph LR
    P["README.md\n## Papers"]

    P --> AX["### Arxiv\n(rolling preprints)"]
    P --> N25["### NeurIPS 2025\n10 papers"]
    P --> IC25["### ICML 2025\n4 papers"]
    P --> IL25["### ICLR 2025\n4 papers"]
    P --> N24["### NeurIPS 2024\n12 papers"]
    P --> IC24["### ICML 2024\n3 papers"]
    P --> CV24["### CVPR 2024\n2 papers"]
    P --> IL24["### ICLR 2024\n12 papers"]
    P --> N23["### NeurIPS 2023\n4 papers"]
    P --> IC23["### ICML 2023\n4 papers"]
    P --> IL23["### ICLR 2023\n3 papers"]
    P --> IRA23["### ICRA 2023\n1 paper"]
    P --> N22["### NeurIPS 2022\n2 papers"]
    P --> IC22["### ICML 2022\n1 paper"]
```

Sources: [README.md:10-33]()

---

**Paper count by venue and year:**

| Venue | 2022 | 2023 | 2024 | 2025 | Total |
|---|---|---|---|---|---|
| NeurIPS | 2 | 4 | 12 | 10 | 28 |
| ICML | 1 | 4 | 3 | 4 | 12 |
| ICLR | — | 3 | 12 | 4 | 19 |
| CVPR | — | — | 2 | — | 2 |
| ICRA | — | 1 | — | — | 1 |
| **Arxiv** | — | — | — | — | ~26 |

Sources: [README.md:51-601]()

---

## Paper Entry Format

Every paper in the README follows a consistent structure regardless of venue [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key
  - code
  - experiment environment
```

The `Key` field tags each paper with research themes (e.g., `Offline RL`, `Diffusion Models`, `Classifier-guided`). The `ExpEnv` field lists benchmark environments. For venue-organized sections the `publisher` field restates the venue.

The diagram below maps the fields in a paper entry to the README lines for a representative example:

```mermaid
flowchart TD
    ENTRY["README.md paper entry\n(e.g. Planning with Diffusion)"]
    ENTRY --> TITLE["[title](link)\nLine 595"]
    ENTRY --> AUTHORS["Michael Janner, Yilun Du,\nJoshua B. Tenenbaum, Sergey Levine\nLine 596"]
    ENTRY --> PUB["Publisher: ICML 2022 (long talk)\nLine 597"]
    ENTRY --> KEY["Key: Offline RL, Model-based RL,\nTrajectory Optimization, Classifier-guided\nLine 598"]
    ENTRY --> CODE["Code: official GitHub link\nLine 599"]
    ENTRY --> ENV["ExpEnv: MuJoCo, D4RL\nLine 600"]
```

Sources: [README.md:595-600]()

---

## NeurIPS

### NeurIPS 2022

[README.md:577-591]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| TarGF: Learning Target Gradient Field to Rearrange Objects without Explicit Goal Specification | Wu et al. | Inverse RL, Goal Specification, Score-based Diffusion | Room/Ball Rearrangement |
| Diffusion Policies as an Expressive Policy Class for Offline Reinforcement Learning | Wang et al. | Offline RL, Policy Optimization | MuJoCo, D4RL |

> Note: The Wang et al. paper appeared at the *NeurIPS Deep RL Workshop 2022*, not the main conference. It is listed under this section as the canonical NeurIPS 2022 entry.

### NeurIPS 2023

[README.md:490-517]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Learning Universal Policies via Text-Guided Video Generation | Du et al. | Text-Guided Video Generation, Sequential Decision Making | Real-world robotic |
| Diffusion Model is an Effective Planner and Data Synthesizer for Multi-Task RL | He et al. | Multi-task RL, Planning, Data Synthesis | D4RL |
| Learning Score-based Grasping Primitive for Human-assisting Dexterous Grasping | Wu et al. | Residual Policy Learning, Dexterous Grasping | IsaacGym |
| Efficient Diffusion Policies for Offline Reinforcement Learning | Kang et al. | Computational Efficiency, Offline RL | D4RL |

### NeurIPS 2024

[README.md:299-363]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Adversarial Environment Design via Regret-Guided Diffusion Models | Chung et al. | Unsupervised Environment Design, Diffusion | Minigrid, Maze Navigation |
| Graph Diffusion Policy Optimization | Liu et al. | Graph Generation, RL | Drug Design |
| PrefPaint: Aligning Image Inpainting Diffusion Model with Human Preference | Liu et al. | Image Inpainting, RLHF | Image inpainting tasks |
| Maximum Entropy IRL of Diffusion Models with Energy-Based Models | Yoon et al. | IRL, EBM, Anomaly Detection | Generative modeling |
| Text-Aware Diffusion for Policy Learning | Luo et al. | Text-Conditioned Diffusion, Zero-Shot Reward | Humanoid, Dog, Meta-World |
| Learning Multimodal Behaviors from Scratch with Diffusion Policy Gradient | Li et al. | Multimodal RL, Actor-Critic | Continuous control, Maze |
| Model-Based Diffusion for Trajectory Optimization | Pan et al. | Model-Based Diffusion, Trajectory Opt. | Contact-rich, Humanoids |
| Diffusion for World Modeling: Visual Details Matter in Atari | Alonso et al. | World Modeling, Visual Details | Atari 100k, CS:GO |
| MADiff: Offline Multi-agent Learning with Diffusion Models | Zhu et al. | Multi-agent, Offline RL | Multi-agent tasks |
| Amortizing Intractable Inference in Diffusion Models | Venkatraman et al. | Amortized Inference, Vision, Language | Vision, Language, Offline RL |
| Diffusion Actor-Critic with Entropy Regulator | Wang et al. | Entropy Regulation, Multimodal Policy | MuJoCo, Multimodal |
| Diffusion Spectral Representation for Reinforcement Learning | Shribak et al. | Representation Learning, MDP/POMDP | RL Benchmarks |

### NeurIPS 2025

[README.md:201-251]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Scaling Reasoning in Diffusion Large Language Models via RL | Zhao et al. | Diffusion LLMs, Reasoning, RL | Masked dLLMs |
| Don't Trade Off Safety: Diffusion Regularization for Constrained Offline RL | Guo et al. | Safe RL, Constrained RL | Offline RL / robot learning |
| Reinforcing the Diffusion Chain of Lateral Thought | Huang et al. | Diffusion LLMs, Reasoning | DCoLT |
| GenPO: Generative Diffusion Models Meet On-Policy RL | Ding et al. | On-Policy RL, Policy Optimization | IsaacLab |
| ADG: Ambient Diffusion-Guided Dataset Recovery | Liu et al. | Dataset Recovery, Offline RL Robustness | MuJoCo, Kitchen, Adroit |
| State-Covering Trajectory Stitching for Diffusion Planners | Lee & Choi | Trajectory Optimization, Planning | Goal-conditioned RL |
| MMaDA: Multimodal Large Diffusion Language Models | Yang et al. | Multimodal Diffusion, RL | Multimodal benchmarks |
| Uncertainty-Aware Multi-Objective RL-Guided Diffusion for 3D Molecular Design | Chen et al. | 3D Molecular Design, Multi-Objective RL | 3D molecular generation |
| Prior-Guided Diffusion Planning for Offline RL | Ki et al. | Offline RL, Planning, Guided Sampling | Long-horizon offline RL |
| Structural Information-based Hierarchical Diffusion for Offline RL | Zeng et al. | Hierarchical Diffusion, Long-horizon Planning | Long-horizon offline RL |

---

## ICML

### ICML 2022

[README.md:593-600]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Planning with Diffusion for Flexible Behavior Synthesis | Janner et al. | Offline RL, Model-based RL, Trajectory Optimization, Classifier-guided | MuJoCo, D4RL |

This is one of the two foundational papers establishing diffusion models in RL; see [Diffusion Models in Reinforcement Learning](#2) for context.

### ICML 2023

[README.md:518-545]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Optimizing DDPM Sampling with Shortcut Fine-Tuning | Fan & Lee | Training Diffusion with RL, Sampling Optimization | CIFAR10, CelebA |
| MetaDiffuser: Diffusion Model as Conditional Planner for Offline Meta-RL | Ni et al. | Offline Meta-RL, Conditional Trajectory Generation, Classifier-guided | MuJoCo |
| Hierarchical Diffusion for Offline Decision Making | Li et al. | Hierarchical Offline RL, Long Horizon, Classifier-free | MuJoCo, D4RL, NeoRL |
| Contrastive Energy Prediction for Exact Energy-Guided Diffusion Sampling in Offline RL | Lu et al. | Offline RL, Constrained Policy Optimization, Classifier-guided | MuJoCo, D4RL |

### ICML 2024

[README.md:364-384]()

| Title | Authors | Key Topics | Code | ExpEnv |
|---|---|---|---|---|
| Resisting Stochastic Risks in Diffusion Planners with the Trajectory Aggregation Tree | Feng et al. | Diffusion planners, Stochastic risk | [tree-diffusion-planner](https://github.com/langfengQ/tree-diffusion-planner) | Maze2D, MuJoCo, D4RL |
| DiffStitch: Boosting Offline RL with Diffusion-based Trajectory Stitching | Li et al. | Data augmentation, Offline RL | [DiffStitch](https://github.com/guangheli12/DiffStitch) | D4RL |
| Energy-Guided Diffusion Sampling for Offline-to-Online RL | Liu et al. | Data distribution shift, Plug-in | [EDIS](https://github.com/liuxhym/EDIS) | D4RL, MuJoCo, Adroit |

### ICML 2025

[README.md:253-274]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Graph Diffusion for Robust Multi-Agent Coordination | Zeng et al. | Multi-agent, Offline RL, Graph Diffusion | MPE, MAMuJoCo, SMAC |
| DiMa: Understanding the Hardness of Online Matching via Diffusion Models | Zhang et al. | Combinatorial Optimization, DDPM | Bipartite matching instances |
| RobustLight: Improving Robustness via Diffusion RL for Traffic Signal Control | Li et al. | RL, Traffic Signal Control, Robustness | CityFlow, JiNan, HangZhou, NY |
| Explainable Concept Generation through Vision-Language Preference Learning | Taparia et al. | XAI, RLPO, Diffusion (Stable Diffusion) | ImageNet classifiers |

---

## ICLR

### ICLR 2023

[README.md:547-568]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Is Conditional Generative Modeling all you need for Decision-Making? | Ajay et al. | Offline RL, Generative Model, Classifier-free | D4RL |
| Imitating Human Behaviour with Diffusion Models | Pearce et al. | Offline RL, Imitation Learning, Classifier-free | Claw, Kitchen, CSGO |
| Offline RL via High-Fidelity Generative Behavior Modeling | Chen et al. | Offline RL, Generative Models | D4RL |

### ICLR 2024

[README.md:403-488]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Safe Offline RL with Feasibility-Guided Diffusion Model | Zheng et al. | Safe Offline RL, Classifier-guided | DSRL |
| Training Diffusion Models with Reinforcement Learning | Black et al. | RLHF, Diffusion Training | — |
| Reasoning with Latent Diffusion in Offline RL | Venkatraman et al. | Latent Diffusion, Offline RL | D4RL |
| DMBP: Diffusion Model based Predictor for Robust Offline RL | Anonymous | Robust RL, Offline RL | D4RL |
| Flow to Better: Offline Preference-based RL via Preferred Trajectory Generation | Zhang et al. | Preference-based RL, Conditional Generative | D4RL, MetaWorld |
| Score Regularized Policy Optimization through Diffusion Behavior | Chen et al. | Offline RL, Score Regularization | D4RL |
| Simple Hierarchical Planning with Diffusion | Chen et al. | Hierarchical RL, Diffusion Planning | D4RL |
| Efficient Planning with Latent Diffusion | Li | Offline RL, Latent Diffusion | D4RL |
| Learning Unsupervised World Models for Autonomous Driving via Discrete Diffusion | Zhang et al. | Discrete Diffusion, World Model, Autonomous Driving | NuScenes, KITTI, Argoverse2 |
| AlignDiff: Aligning Diverse Human Preferences via Behavior-Customisable Diffusion | Dong et al. | RLHF, Preference Alignment | D4RL |
| Language Control Diffusion: Efficiently Scaling through Space, Time, and Tasks | Zhang et al. | Planning, Language, RL | CALVIN |
| Belief-Enriched Pessimistic Q-Learning against Adversarial State Perturbations | Sun & Zheng | Robust RL, Diffusion | Atari |

### ICLR 2025

[README.md:276-298]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Transfusion: Predict the Next Token and Diffuse Images with One Multi-Modal Model | Zhou et al. | Multimodal, Diffusion, Next Token Prediction | — |
| What Makes a Good Diffusion Planner for Decision Making? | Lu et al. | Offline RL, Decision Making, Planning | Offline RL Benchmarks |
| Diffusion-Based Planning for Autonomous Driving with Flexible Guidance | Zheng et al. | Diffusion Planning, Autonomous Driving | nuPlan, driving dataset |
| Bidirectional Decoding: Improving Action Chunking via Closed-Loop Resampling | Liu et al. | Robot Learning, Action Chunking | Simulation + real-world tasks |

---

## CVPR 2024

[README.md:387-401]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| NIFTY: Neural Object Interaction Fields for Guided Human Motion Synthesis | Kulkarni et al. | 3D Motion Generation, Human-Object Interaction | AMASS |
| Hierarchical Diffusion Policy for Kinematics-Aware Multi-Task Robotic Manipulation | Ma et al. | Long-horizon planning, Diffusion | RLBench |

---

## ICRA 2023

[README.md:569-576]()

| Title | Authors | Key Topics | ExpEnv |
|---|---|---|---|
| Guided Conditional Diffusion for Controllable Traffic Simulation | Zhong et al. | Traffic Simulation, Multi-Agent, Classifier-free | nuScenes |

---

## Arxiv (Preprints)

[README.md:63-199]()

The Arxiv section is a rolling list of papers not yet assigned to a venue, or papers that have remained as preprints. It currently contains approximately 26 entries.

| Title | Authors | Key Topics |
|---|---|---|
| Flow-Based Single-Step Completion for Efficient and Expressive Policy Learning | Koirala & Fleming | Offline RL, Flow Matching, Goal-Conditioned RL |
| Enhancing Memory and Imagination Consistency in Diffusion-based World Models via Linear-Time Sequence Modeling | Lee et al. | Model-Based RL, Diffusion, SSM |
| Enhancing Deep RL: A Tutorial on Generative Diffusion Models in Network Optimization | Du et al. | Tutorial, Network Optimization |
| 3D Diffusion Policy: Generalizable Visuomotor Policy Learning via Simple 3D Representations | Ze et al. | 3D Diffusion Policy, Imitation Learning |
| Diffusion Actor-Critic: Formulating Constrained Policy Iteration as Diffusion Noise Regression | Fang et al. | Offline RL, Actor-Critic |
| NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration | Sridhar et al. | Offline RL, Navigation |
| IDQL: Implicit Q-Learning as an Actor-Critic Method with Diffusion Policies | Hansen-Estruch et al. | Offline RL |
| To the Noise and Back: Diffusion for Shared Autonomy | Yoneda et al. | Imitation, Robotics |
| PlayFusion: Skill Acquisition via Diffusion from Language-Annotated Play | Chen et al. | Imitation, Robotics, Language |
| XSkill: Cross Embodiment Skill Discovery | Xu et al. | Imitation, Robotics |
| Diffusion Co-Policy for Synergistic Human-Robot Collaborative Tasks | Ng et al. | Robotics, Human-in-the-loop |
| GenAug: Retargeting behaviors to unseen situations via Generative Augmentation | Chen et al. | Data Synthesizer, Robotics |
| Scaling Robot Learning with Semantically Imagined Experience | Yu et al. | Data Synthesizer, Robotics |
| Synthetic Experience Replay | Lu et al. | Data Synthesizer |
| Value function estimation using conditional diffusion models for control | Mazoure et al. | Offline RL, Value Functions |
| World Models via Policy-Guided Trajectory Diffusion | Rigter et al. | World Models, Model-Based RL |
| Diffusion Models for RL: A Survey | Zhu et al. | Survey |
| Boosting Continuous Control with Consistency Policy | Chen et al. | Consistency Policy, Q-learning |
| DiffCPS: Diffusion Model based Constrained Policy Search | He et al. | Offline RL, Constrained Policy |
| Learning to Reach Goals via Diffusion | Jain & Ravanbakhsh | Goal-Conditioned RL |
| AlignDiff (preprint) | Dong et al. | RLHF, Classifier-free |
| Consistency Models as a Rich and Efficient Policy Class for RL | Ding & Jin | Consistency Policy |
| MADiff (preprint) | Zhu et al. | Multi-agent, Offline RL |
| Diffusion Policies for Out-of-Distribution Generalization in Offline RL | Ada et al. | OOD Generalization, Offline RL |
| Diffusion Policy: Visuomotor Policy Learning via Action Diffusion | Chi et al. | Robot Manipulation |
| Diffusion-based Generation, Optimization, and Planning in 3D Scenes | Huang et al. | 3D Scene Understanding, Planning |
| Goal-Conditioned Imitation Learning using Score-based Diffusion Policies | Liang et al. | Goal-Conditioned IL, Robotics |

> Some papers appear in both the Arxiv section and a conference section (e.g., `MADiff`, `AlignDiff`). The Arxiv entries were added before the final conference publication was confirmed and have not been deduplicated in the README.

Sources: [README.md:63-199]()

---

## README Section-to-Line Mapping

The diagram below bridges venue names to their exact location in `README.md`:

```mermaid
flowchart TD
    RM["README.md"]
    RM --> S1["### Arxiv\nlines 63-199"]
    RM --> S2["### NeurIPS 2025\nlines 201-251"]
    RM --> S3["### ICML 2025\nlines 253-274"]
    RM --> S4["### ICLR 2025\nlines 276-298"]
    RM --> S5["### NeurIPS 2024\nlines 299-363"]
    RM --> S6["### ICML 2024\nlines 364-384"]
    RM --> S7["### CVPR 2024\nlines 387-401"]
    RM --> S8["### ICLR 2024\nlines 403-488"]
    RM --> S9["### NeurIPS 2023\nlines 490-517"]
    RM --> S10["### ICML 2023\nlines 518-545"]
    RM --> S11["### ICLR 2023\nlines 547-568"]
    RM --> S12["### ICRA 2023\nlines 569-576"]
    RM --> S13["### NeurIPS 2022\nlines 577-591"]
    RM --> S14["### ICML 2022\nlines 593-601"]
```

Sources: [README.md:51-601]()

---

## Common Benchmark Environments Across Venues

Many papers share experiment environments regardless of venue. The table below summarizes the most common ones:

| Environment | Venues Where Referenced |
|---|---|
| D4RL | NeurIPS 2022/2023/2024, ICML 2022/2023/2024, ICLR 2023/2024, Arxiv |
| MuJoCo | NeurIPS 2022/2024/2025, ICML 2022/2023/2024, ICLR 2023, Arxiv |
| nuScenes | ICLR 2024, ICRA 2023 |
| Atari | NeurIPS 2024, ICLR 2024 |
| CALVIN | ICLR 2024, Arxiv |
| IsaacGym / IsaacLab | NeurIPS 2023/2025 |
| RLBench | CVPR 2024 |
| Robomimic | Arxiv |
| nuPlan | ICLR 2025 |

Sources: [README.md:63-601]()

---

# Page: Codebases

# Codebases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the notable open-source implementations listed in the repository's **Codebase** section. These projects provide executable, research-ready code for applying diffusion and flow models to reinforcement learning problems. They complement the paper listings in the repository by offering reusable implementations rather than one-off research artifacts.

For background on the research themes these codebases implement, see [Diffusion Models in Reinforcement Learning](#2). For the collection of research papers they relate to, see [Research Papers](#3).

---

## At a Glance

Both codebases are listed at [README.md:602-614]() and share the same broad research scope.

| Field | GenerativeRL | CleanDiffuser |
|---|---|---|
| **Organization** | opendilab | CleanDiffuserTeam |
| **Repository** | `opendilab/GenerativeRL` | `CleanDiffuserTeam/CleanDiffuser` |
| **Authors** | Zhang, Jinouwen; Xue, Rongkun; Niu, Yazhe; Chen, Yun; Chen, Xinyan; Wang, Ruiheng; Liu, Yu | Dong, Zibin; Yuan, Yifu; Hao, Jianye; Ni, Fei; Ma, Yi; Li, Pengyi; Zheng, Yan |
| **Primary Keys** | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model |
| **Hosted On** | GitHub | GitHub |

Sources: [README.md:602-614]()

---

## Repository Relationship

The following diagram shows where these codebases sit within the overall repository structure and how they relate to the paper collection.

**Diagram: Codebase Section in Repository Context**

```mermaid
graph TD
    README["README.md"]

    README --> PAPERS["Papers Section\n[README.md:51-601]"]
    README --> CODEBASE["Codebase Section\n[README.md:602-614]"]
    README --> CONTRIBUTING["Contributing Section\n[README.md:616-618]"]

    CODEBASE --> GRL["GenerativeRL\n[README.md:604-608]"]
    CODEBASE --> CD["CleanDiffuser\n[README.md:610-614]"]

    GRL --> GRL_ORG["opendilab organization"]
    CD --> CD_ORG["CleanDiffuserTeam organization"]
```

Sources: [README.md:602-614]()

---

## GenerativeRL

**Listed at:** [README.md:604-608]()

GenerativeRL is a general-purpose library for applying generative models — including diffusion models and flow models — to reinforcement learning. It is maintained by the [opendilab](https://github.com/opendilab) organization, which also maintains the `awesome-diffusion-model-in-rl` repository itself.

### Key Details

| Field | Value |
|---|---|
| **GitHub path** | `opendilab/GenerativeRL` |
| **Research keys** | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model |
| **Authors** | Zhang Jinouwen, Xue Rongkun, Niu Yazhe, Chen Yun, Chen Xinyan, Wang Ruiheng, Liu Yu |

### Research Themes Addressed

Based on its listed keys, `GenerativeRL` is positioned to support work across:

- **Diffusion Model** — iterative denoising-based generative models applied to RL (trajectory planning, policy representation)
- **Flow Model** — continuous normalizing flows and related flow-matching methods as alternatives to diffusion
- **Generative Model** — broader generative modeling infrastructure for RL use cases

---

## CleanDiffuser

**Listed at:** [README.md:610-614]()

CleanDiffuser is a clean, modular implementation focused on diffusion-based policies and generative models for RL research. Its authorship overlaps with several papers in the repository's NeurIPS and ICLR sections — notably AlignDiff (Dong, Zibin et al.), which appears at both [README.md:164-167]() and [README.md:468-473]().

### Key Details

| Field | Value |
|---|---|
| **GitHub path** | `CleanDiffuserTeam/CleanDiffuser` |
| **Research keys** | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model |
| **Authors** | Dong Zibin, Yuan Yifu, Hao Jianye, Ni Fei, Ma Yi, Li Pengyi, Zheng Yan |

### Research Themes Addressed

`CleanDiffuser` targets the same four topic areas as GenerativeRL:

- **Diffusion Model** — implementations of diffusion-based policies (offline RL, behavior cloning, conditional generation)
- **Flow Model** — flow-matching policy methods
- **Generative Model** — general generative modeling components for RL pipelines

---

## Shared Purpose and Scope

**Diagram: Research Theme Coverage of Both Codebases**

```mermaid
graph LR
    GRL["GenerativeRL\nopendilab/GenerativeRL"]
    CD["CleanDiffuser\nCleanDiffuserTeam/CleanDiffuser"]

    GRL --> DM["Diffusion Model"]
    GRL --> FM["Flow Model"]
    GRL --> GM["Generative Model"]
    GRL --> RL["Reinforcement Learning"]

    CD --> DM
    CD --> FM
    CD --> GM
    CD --> RL

    DM --> ROLE1["Trajectory Planner\n(Janner et al.)"]
    DM --> ROLE2["Policy Representation\n(Wang et al.)"]

    FM --> ROLE3["Flow Matching\nPolicy Learning"]
```

Sources: [README.md:602-614]()

---

## Author Overlap with Listed Papers

Several authors of these codebases also appear as co-authors on papers catalogued in this repository. This indicates the codebases are intended as reference implementations for the research lines surveyed here.

| Codebase Author | Related Paper(s) in Repository |
|---|---|
| Dong, Zibin | AlignDiff ([README.md:164-167](), [README.md:468-473]()) |
| Yuan, Yifu | AlignDiff ([README.md:164-167](), [README.md:468-473]()) |
| Ni, Fei | AlignDiff; MetaDiffuser; Goal-Conditioned Imitation Learning |
| Hao, Jianye | AlignDiff; MetaDiffuser |
| Zheng, Yan | AlignDiff; MADiff ([README.md:174-177]()) |

Sources: [README.md:164-167](), [README.md:174-177](), [README.md:468-473](), [README.md:527-531](), [README.md:610-614]()

---

## Adding a Codebase

To add a new codebase entry to this section, follow the contribution workflow described in [Contributing](#5). New codebase entries follow the same list format used for papers:

```
- [ProjectName](github_link)
  - author1 and author2 ...
  - Publisher: GitHub
  - Key: topic1, topic2, ...
  - Code: [official](github_link)
```

This format is visible at [README.md:602-614]().

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page covers the process for adding new papers or codebases to the `awesome-diffusion-model-in-rl` repository. It describes the fork-and-pull workflow, which files to edit, the standardized entry format, commit message conventions, and the pull request review process. For information about the structure of the paper collection itself, see [Research Papers](#3). For information about the codebase entries specifically, see [Codebases](#4).

---

## Scope of Contributions

The repository accepts two categories of contributions:

| Category | What to Add | File to Edit |
|---|---|---|
| Papers | New publications or preprints on diffusion models in RL | `README.md` |
| Codebases | Open-source implementations relevant to diffusion + RL | `README.md` |
| General improvements | Corrections, formatting fixes, new helpers | Any file |

Both types of contribution follow the same fork-and-pull request workflow described below.

Sources: [CONTRIBUTING.md:1-8](), [README.md:616-618]()

---

## Contribution Workflow

**Contribution lifecycle (fork → edit → PR → merge)**

```mermaid
sequenceDiagram
    actor Contributor
    participant Fork as "Personal Fork\n(github.com/<your_username>/awesome-diffusion-model-in-rl)"
    participant Main as "opendilab/awesome-diffusion-model-in-rl"
    actor Maintainer

    Contributor->>Main: "Identify missing paper or codebase"
    Contributor->>Main: "Fork the repository"
    Main-->>Fork: "Fork created"
    Contributor->>Fork: "git clone <fork_url>"
    Contributor->>Fork: "Edit README.md — add entry in standard format"
    Contributor->>Fork: "git add <changed_files>"
    Contributor->>Fork: "git commit -m 'add(<name>): <message>'"
    Contributor->>Fork: "git push origin <branch_name>"
    Contributor->>Main: "Open Pull Request via GitHub UI"
    Main->>Maintainer: "PR notification"
    Maintainer->>Main: "Review and merge"
    Main-->>Contributor: "Notification email on merge"
```

Sources: [CONTRIBUTING.md:10-48]()

---

### Step-by-Step Instructions

**Step 1 — Fork the repository**

Navigate to `https://github.com/opendilab/awesome-diffusion-model-in-rl` and use the GitHub Fork button to create a copy under your account.

**Step 2 — Clone your fork**

```
git clone https://github.com/<your_username>/awesome-diffusion-model-in-rl.git
```

**Step 3 — Make changes**

Edit `README.md` to add your paper or codebase entry. See the [Entry Format](#entry-format) section below for the required structure. Use `git status` to verify the changes are detected.

**Step 4 — Stage and commit**

```
git add README.md
git commit -m "add(<your_name>): <commit_message>"
```

See [Commit Message Convention](#commit-message-convention) for the exact format.

**Step 5 — Push to your fork**

```
git push origin <your_branch_name>
```

**Step 6 — Open a Pull Request**

On your fork's GitHub page, click the **Contribute** button, then **Open pull request**, then **Create pull request**. A maintainer will review and merge your changes. You will receive a notification email upon merge.

Sources: [CONTRIBUTING.md:10-48]()

---

## Entry Format

All papers and codebases are added to `README.md`. The repository enforces a standardized entry format for papers.

### Paper Entry Format

The format is defined in `README.md` at [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key 
  - code 
  - experiment environment
```

**Field descriptions:**

| Field | Required | Description |
|---|---|---|
| `title` + `paper link` | Yes | Markdown link to the paper (arXiv, OpenReview, or proceedings URL) |
| `author1, author2...` | Yes | Comma-separated author list |
| `publisher` | Yes | Venue and year (e.g., `NeurIPS 2023`, `ICML 2024`, `Arxiv`) |
| `Key` | Yes | Comma-separated research topic tags (see taxonomy in [Research Papers by Topic](#3.1)) |
| `Code` | Optional | Link labeled `[official]` or `[unofficial]` |
| `ExpEnv` | Optional | Benchmark or environment name (e.g., `D4RL`, `MuJoCo`, `Atari`) |

**Example paper entry** (from [README.md:595-600]()):

```
- [Planning with Diffusion for Flexible Behavior Synthesis](https://arxiv.org/abs/2205.09991)
  - Michael Janner, Yilun Du, Joshua B. Tenenbaum, Sergey Levine
  - Publisher:  ICML 2022 (long talk)
  - Key: Offline RL,  Model-based RL, Trajectory Optimization, Classifier-guided
  - Code: [official](https://github.com/jannerm/diffuser)
  - ExpEnv: [MuJoco](https://github.com/openai/mujoco-py), [D4RL](https://github.com/rail-berkeley/d4rl)
```

Sources: [README.md:53-61](), [README.md:595-600]()

---

### Codebase Entry Format

Codebase entries follow a similar structure. An example from [README.md:604-608]():

```
- [GenerativeRL](https://github.com/opendilab/GenerativeRL)
  - Zhang, Jinouwen and Xue, Rongkun ...
  - Publisher: GitHub
  - Key: Reinforcement Learning, Generative Model, Diffusion Model, Flow Model
  - Code: [official](https://github.com/opendilab/GenerativeRL)
```

Codebase entries go in the `## Codebase` section of `README.md` [README.md:602-614]().

Sources: [README.md:602-614]()

---

### Where to Place the Entry in `README.md`

**Entry placement by contribution type**

```mermaid
flowchart TD
    START["New Contribution"]
    START --> Q1{"Is it a paper?"}
    Q1 -->|"Yes"| Q2{"Is it a preprint\n(no venue yet)?"}
    Q1 -->|"No (codebase)"| CODEBASE["## Codebase section\nREADME.md line 602"]

    Q2 -->|"Yes"| ARXIV["### Arxiv section\nREADME.md line 63"]
    Q2 -->|"No"| VENUE["Venue + Year section\ne.g. ### NeurIPS 2024\n### ICML 2023\netc."]

    ARXIV --> FORMAT["Apply standard\npaper entry format\nREADME.md lines 53-61"]
    VENUE --> FORMAT
    CODEBASE --> CFORMAT["Apply codebase\nentry format\nREADME.md lines 604-614"]
```

Sources: [README.md:53-61](), [README.md:63](), [README.md:602-614]()

---

## Commit Message Convention

Commit messages follow a structured template defined in [CONTRIBUTING.md:33-35]():

```
Template:  add/feature/polish(<committer_name or project_name>): <commit message>
Example:   add(jrn): add one paper about VE on #neurips2021
```

| Prefix | When to Use |
|---|---|
| `add` | Adding a new paper or codebase entry |
| `feature` | Adding a new capability or section to the repository |
| `polish` | Fixing typos, formatting, or correcting existing entries |

The parenthetical after the prefix should be either your name/handle or the project name being added.

Sources: [CONTRIBUTING.md:33-35]()

---

## File Map: What Gets Edited

The diagram below maps contribution types to the exact files and sections that are modified.

**Contribution type → file + section mapping**

```mermaid
graph TD
    CONTRIB["Contribution"]

    CONTRIB --> PAPER["New Paper"]
    CONTRIB --> CODE["New Codebase"]
    CONTRIB --> FIX["Fix / Polish"]

    PAPER --> README_PAPERS["README.md\n§ Papers section\n(lines 51-601)"]
    CODE --> README_CODE["README.md\n§ Codebase section\n(lines 602-614)"]
    FIX --> ANY["README.md or\nCONTRIBUTING.md"]

    README_PAPERS --> ARXIV_SEC["### Arxiv\n(line 63)\nor venue section"]
    README_PAPERS --> VENUE_SEC["### NeurIPS / ICML /\nICLR / CVPR / ICRA\n+ year subsection"]
```

Sources: [README.md:51-614](), [CONTRIBUTING.md:1-8]()

---

## Key Topic Tags

When filling out the `Key` field of an entry, use existing topic tags where applicable. The table below shows commonly used tags derived from the paper collection:

| Tag | Example Use |
|---|---|
| `Offline RL` | Most policy-learning papers |
| `Policy Optimization` | Actor-critic, Q-learning variants |
| `Trajectory Optimization` | Diffusion-based planning papers |
| `Model-Based RL` | World model papers |
| `Imitation Learning` | Behavior cloning, imitation |
| `Data Synthesizer` | Data augmentation papers |
| `Classifier-guided` | Guidance mechanism variant |
| `Classifier-free` | Guidance mechanism variant |
| `RLHF` | Preference / human feedback alignment |
| `Multi-agent` | MARL papers |
| `Safe RL` | Constrained / safety papers |
| `Consistency Policy` | Consistency model papers |
| `Flow Matching` | Flow-based policy papers |
| `Robotics` | Manipulation / locomotion |
| `Autonomous Driving` | Driving-specific applications |

For a full breakdown of topics and which papers cover each, see [Papers by Research Topic](#3.1).

Sources: [README.md:63-614]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms that govern the `awesome-diffusion-model-in-rl` repository. It covers what users are permitted to do with the repository's contents, what conditions they must satisfy, and what warranties are disclaimed. For information about contributing content to the repository, see [Contributing](#5).

---

## License Type

The repository is released under the **Apache License, Version 2.0** (January 2004). The full license text is located in [LICENSE:1-202]().

---

## Scope of the License

The license applies to the entirety of the repository's "Work" as defined in [LICENSE:37-38](): any content — whether in source or object form — made available under the license and indicated by a copyright notice. For this repository, this includes:

- `README.md` — the curated paper list and overview
- `CONTRIBUTING.md` — the contribution guide
- `diffuser.png` and `diffusion.png` — illustration assets
- `LICENSE` itself

It does **not** grant rights to the individual papers, codebases, or third-party works that are *linked* from the repository. Those are governed by their own respective licenses.

---

## Key Definitions

The Apache 2.0 license defines several terms that determine how its conditions apply. The definitions come from [LICENSE:7-64]().

| Term | Definition |
|---|---|
| **License** | The terms and conditions in this document (Sections 1–9) |
| **Licensor** | The copyright owner granting the license (OpenDILab) |
| **You / Your** | Any individual or legal entity exercising the permissions granted |
| **Work** | The repository contents covered by the license |
| **Derivative Works** | Works based on or derived from the Work that involve editorial modification |
| **Contribution** | Any authorship intentionally submitted for inclusion in the Work |
| **Contributor** | The Licensor plus any individual whose Contribution was incorporated |

---

## Permissions

**What you are allowed to do**, per [LICENSE:66-87]():

```
✔  Reproduce the Work
✔  Prepare Derivative Works
✔  Publicly display and perform
✔  Sublicense
✔  Distribute in Source or Object form
✔  Use any patent claims licensable by Contributors that are necessarily
   infringed by their Contributions
```

These rights are granted **perpetually, worldwide, royalty-free, and irrevocably**.

---

## Conditions

When redistributing the Work or Derivative Works, you must satisfy all of the following conditions, defined in [LICENSE:89-128]():

| Condition | Requirement |
|---|---|
| License copy | Provide a copy of the Apache 2.0 license to all recipients |
| Change notices | Modified files must carry prominent notices stating they were changed |
| Retain notices | All copyright, patent, trademark, and attribution notices must be retained |
| NOTICE file | If a `NOTICE` file exists in the Work, it must be included in any Derivative Works |

You may add your own copyright statement and may provide additional or different license terms for your own modifications, as long as overall use complies with the Apache 2.0 conditions.

---

## Restrictions

The following are **not** granted by the license:

| Restriction | Detail |
|---|---|
| **Trademark use** | The license does not grant permission to use the Licensor's trade names, trademarks, or service marks, except for ordinary descriptive attribution ([LICENSE:138-141]()) |
| **Patent litigation** | If you initiate patent litigation alleging the Work infringes a patent, all patent licenses granted to you under this license terminate immediately ([LICENSE:82-87]()) |

---

## Contribution Submissions

Per [LICENSE:130-136](), any Contribution intentionally submitted for inclusion in the Work is automatically under the same Apache 2.0 terms, unless the contributor explicitly states otherwise in writing. This applies to all pull requests submitted through the workflow described in [Contributing](#5).

---

## Warranty and Liability Disclaimers

**Disclaimer of Warranty** ([LICENSE:143-151]()):

> The Work is provided on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied, including without limitation any warranties of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE.

**Limitation of Liability** ([LICENSE:153-163]()):

> No Contributor shall be liable for any direct, indirect, special, incidental, or consequential damages arising from use of the Work, even if advised of the possibility of such damages.

---

## Summary Diagram

**Apache 2.0 Permission and Condition Structure**

```mermaid
flowchart TD
    L["LICENSE\nApache 2.0"]

    L --> PERMS["Permissions\n(Sections 2-3)"]
    L --> CONDS["Conditions\n(Section 4)"]
    L --> RESTRICT["Restrictions\n(Sections 3, 6)"]
    L --> DISCLAIM["Disclaimers\n(Sections 7-8)"]

    PERMS --> P1["Reproduce"]
    PERMS --> P2["Distribute"]
    PERMS --> P3["Sublicense"]
    PERMS --> P4["Make Derivative Works"]
    PERMS --> P5["Use patent claims\nfrom Contributors"]

    CONDS --> C1["Include copy of LICENSE"]
    CONDS --> C2["Mark modified files"]
    CONDS --> C3["Retain all attribution notices"]
    CONDS --> C4["Carry NOTICE file contents"]

    RESTRICT --> R1["No trademark use"]
    RESTRICT --> R2["Patent license terminates\nif You initiate litigation"]

    DISCLAIM --> D1["No warranty of any kind"]
    DISCLAIM --> D2["No liability for damages"]
```

Sources: [LICENSE:1-202]()

---

## License File Location

```
awesome-diffusion-model-in-rl/
└── LICENSE          ← Apache License 2.0 full text
```

**File map diagram**

```mermaid
graph TD
    REPO["awesome-diffusion-model-in-rl\n(repository root)"]
    REPO --> LF["LICENSE\n(Apache 2.0 full text,\nlines 1-202)"]
    LF --> SEC1["Section 1: Definitions\n(lines 7-64)"]
    LF --> SEC2["Section 2: Copyright Grant\n(lines 66-71)"]
    LF --> SEC3["Section 3: Patent Grant\n(lines 73-87)"]
    LF --> SEC4["Section 4: Redistribution\n(lines 89-128)"]
    LF --> SEC5["Section 5: Contributions\n(lines 130-136)"]
    LF --> SEC6["Section 6: Trademarks\n(lines 138-141)"]
    LF --> SEC7["Section 7: Warranty Disclaimer\n(lines 143-151)"]
    LF --> SEC8["Section 8: Liability Limit\n(lines 153-163)"]
    LF --> SEC9["Section 9: Additional Warranty\n(lines 165-174)"]
```

Sources: [LICENSE:1-202]()