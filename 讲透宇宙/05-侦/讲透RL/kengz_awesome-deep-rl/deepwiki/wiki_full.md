# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The `awesome-deep-rl` repository is a curated collection of resources dedicated to Deep Reinforcement Learning (Deep RL) [README.md:1-2](). It serves as an entry point for researchers, engineers, and students looking to discover frameworks, environments, benchmarks, and educational material spanning the field of reinforcement learning.

The list is structured into core thematic categories covering software libraries, experimental benchmarks, simulation environments, competitions, historical timelines, and learning references [README.md:4-14](). 

For guidelines on markdown layout, anchors, and how to add new entries, see [Document Structure & Contributing](#1.1). For legal terms governing the use and distribution of this curated list, see [License and Attribution](#1.2).

## Repository Organization and Navigation

The repository centers around `README.md`, which organizes hundreds of resources into distinct sections [README.md:4-14](). Users can navigate the catalog by exploring specific domains such as modular deep RL frameworks [README.md:15-58](), empirical evaluation suites [README.md:59-70](), and interactive simulation environments [README.md:72-78]().

### Awesome Deep RL Repository Structure

```mermaid
graph TD
    Root["RepositoryRoot"] --> Readme["README.md"]
    Readme --> Libraries["LibrariesSection"]
    Readme --> Benchmarks["BenchmarkResultsSection"]
    Readme --> Environments["EnvironmentsSection"]
    Libraries --> AgileRL["AgileRLLibrary"]
    Libraries --> RLLib["RLLibFramework"]
    Environments --> AI2THOR["AI2THORSimulation"]
```
*Sources: [README.md:1-78]*

## Licensing and Governance

The project is distributed under the MIT License, which grants permissive usage rights under the condition that the copyright notice and permission notice are included in copies or substantial portions of the software [LICENSE:1-21](). The copyright holder for the curation and repository structure is Wah Loon Keng [LICENSE:3-3]().

### Legal and Documentation Hierarchy

```mermaid
graph TD
    Repo["RepositoryRoot"] --> LicenseFile["LICENSE"]
    Repo --> DocFile["README.md"]
    LicenseFile --> MITBlock["MITLicenseTerms"]
    DocFile --> ContentList["ContentsCatalog"]
    MITBlock --> Holder["CopyrightWahLoonKeng"]
```
*Sources: [README.md:1-14], [LICENSE:1-21]*

## Child Pages

- **[1.1 Document Structure & Contributing](#)** — Details on markdown layout, table of contents anchors, entry formatting conventions, and contribution workflows.
- **[1.2 License and Attribution](#)** — Detailed breakdown of the MIT License terms, copyright ownership, and reuse permissions for the repository.

*Sources: [README.md:1-14], [LICENSE:1-21]*

---

# Page: Document Structure & Contributing

# Document Structure & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document specifies the formatting conventions, document layout, anchor naming rules, and contribution workflows for the `awesome-deep-rl` repository. The central document governing this curated resource list is `README.md`, which organizes deep reinforcement learning libraries, benchmarks, environments, competitions, historical timelines, and educational materials into a structured, easily navigable Markdown index [README.md:1-78]().

---

## Markdown Layout & Section Hierarchy

The repository relies on a flat, top-level heading structure followed by categorized bulleted lists within `README.md` [README.md:4-14](). 

### Heading Levels and Anchors
GitHub Flavored Markdown (GFM) automatically converts heading text into slugified HTML anchors. The top-level document layout maps directly to the following section identifiers:
- `## Contents` [README.md:4-14]() provides the primary navigation jump-links.
- `## Libraries` [README.md:15-58]() indexes frameworks, modular toolkits, and RLOps platforms.
- `## Benchmark Results` [README.md:59-70]() indexes evaluation suites and empirical studies.
- `## Environments` [README.md:72-78]() lists simulators and interactive frameworks.

```mermaid
graph TD
    A["README.md"] --> B["Contents Section"]
    A --> C["Libraries Section"]
    A --> D["Benchmark Results Section"]
    A --> E["Environments Section"]
    C --> F["AgileRL"]
    C --> G["RayRLLib"]
    C --> H["SLMLab"]
    D --> I["DeepMindBsuite"]
    D --> J["OpenAIBaselines"]
    E --> K["AI2THOR"]
    E --> L["Carla"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Structural layout of `README.md` highlighting section mapping to resource entries.*

Sources: `README.md:1-78`

---

## Entry Formatting Conventions

Every resource item within a section follows a strict Markdown link and description pattern to ensure machine-readability and consistent presentation.

### Formatting Rule
```markdown
- [Resource Name](URL) - Brief technical description of the framework, environment, or benchmark.
```

### Examples from the Codebase
- Libraries use explicit repository links accompanied by architectural summaries, such as `AgileRL` [README.md:17]() or `SLM Lab` [README.md:49]().
- Benchmark entries link directly to official evaluation repositories or paper listings, such as `DeepMind bsuite` [README.md:61]() or empirical studies on on-policy reinforcement learning [README.md:69]().

Sources: `README.md:15-70`

---

## Resource Addition Workflow

To maintain quality and categorization standards within `awesome-deep-rl`, additions must adhere to specific validation criteria and insertion paths.

```mermaid
sequenceDiagram
    participant Contributor as Contributor
    participant GitHub as GitHub PR Pipeline
    participant Maintainer as Maintainer
    participant Readme as README.md

    Contributor->>GitHub: Submit PR modifying README.md
    GitHub->>Maintainer: Automated CI / Link Check
    Maintainer->>Readme: Verify alphabetical ordering & category fit
    Readme-->>Maintainer: Confirm valid markdown syntax
    Maintainer->>GitHub: Merge Pull Request
```
*Diagram 2: Contribution lifecycle mapping submission validation for `README.md` updates.*

### Guidelines for Adding Resources
1. **Target Category Identification**: Determine if the resource belongs under `Libraries`, `Benchmark Results`, `Environments`, `Competitions`, `Timeline`, `Books`, `Tutorials`, or `Blogs` [README.md:4-14]().
2. **Alphabetical Sorting**: Within each subsection, entries must be inserted in strict alphabetical order based on the resource name.
3. **Hyperlink Verification**: Ensure the URL points to an active repository, documentation site, or peer-reviewed publication. Avoid tracking parameters or shortlinks.
4. **Concise Description**: Provide a single-sentence technical summary outlining the primary utility of the tool (e.g., framework backend, simulation engine, benchmark suite).

Sources: `README.md:1-78`

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This page defines the legal framework, copyright attribution, and reuse policies governing the `awesome-deep-rl` repository. It provides technical details regarding the application of the MIT License, the rights granted to consumers of the codebase and documentation, and the limitations of liability established by the copyright holder.

Sources: [LICENSE:1-21]()

---

## Copyright Holder and Ownership
The repository and its associated documentation files are protected under copyright law. The exclusive copyright holder for the original curation, structure, and text of `awesome-deep-rl` is Wah Loon Keng, established as of 2019.

```mermaid
graph TD
    A["RepositoryRoot"] --> B["LICENSE"]
    B -->|DefinesHolder| C["WahLoonKeng"]
    A --> D["README.md"]
    C -->|HoldsCopyright| D
```
*Figure 1: Governance mapping between repository root artifacts and the copyright entity.*

Sources: [LICENSE:3-3]()

---

## MIT License Terms and Permissions
`awesome-deep-rl` is distributed under the terms of the standard MIT License. This permissive license grants broad rights to downstream users, contributors, and integrators, allowing them to incorporate the curated list of resources into commercial or open-source projects without encountering restrictive copyleft constraints.

```mermaid
graph TD
    A["Recipient"] -->|ObtainsCopy| B["SoftwareAndDocumentation"]
    B -->|GrantsRights| C["Use"]
    B -->|GrantsRights| D["Modify"]
    B -->|GrantsRights| E["Publish"]
    B -->|GrantsRights| F["Distribute"]
    B -->|GrantsRights| G["SublicenseAndSell"]
```
*Figure 2: Permission flow chart depicting downstream rights granted upon obtaining a copy of the repository files.*

The specific permissions granted under the license include:
* **Unrestricted Dealing**: The right to deal in the software and documentation files without restriction [LICENSE:6-7]().
* **Core Operations**: Rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software [LICENSE:7-9]().
* **Mandatory Inclusion**: Any copy or substantial portion of the software must include the original copyright notice and permission notice [LICENSE:12-13]().

Sources: [LICENSE:5-13]()

---

## Warranty Disclaimer and Liability Limitation
In accordance with the standard terms of the MIT License, the software and documentation are provided on an "as is" basis. 

* **No Warranties**: There are no warranties of any kind, whether express or implied, including but not limited to merchantability, fitness for a particular purpose, and non-infringement [LICENSE:15-18]().
* **Limitation of Liability**: In no event shall the authors or copyright holders be held liable for any claim, damages, or other liability—whether in an action of contract, tort, or otherwise—arising from, out of, or in connection with the software or the use/other dealings involving the software [LICENSE:17-21]().

Sources: [LICENSE:15-21]()

---

# Page: Tooling Catalog

# Tooling Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of the software resources indexed in this catalog, including Deep Reinforcement Learning (DRL) libraries, environments, and benchmarks. It serves as a parent page, linking to more detailed child pages for each category. The goal is to help users quickly identify relevant tools for their DRL research and development.

## Deep RL Libraries

The Deep RL Libraries section catalogs various frameworks designed for implementing and experimenting with DRL algorithms. These libraries often provide standardized implementations of common algorithms, tools for managing experiments, and integrations with popular deep learning backends like PyTorch and TensorFlow. They vary in their focus, from scalability and unified APIs to specific applications like offline RL or multi-agent systems.

For details on specific frameworks such as RLlib, Acme, TF-Agents, Stable Baselines, Tianshou, TorchRL, and AgileRL, including their backends and primary focus areas, see [Deep RL Libraries](#2.1).

Sources: [README.md:15-57]()

## Environments and Simulators

This section introduces a variety of environments and simulators used for training and evaluating DRL agents. These range from general-purpose platforms like OpenAI Gym and DeepMind Control Suite to specialized simulators for robotics (MuJoCo), autonomous driving (Carla), and embodied AI (AI2-THOR). The catalog also includes environments designed for multi-agent and offline RL research.

For detailed information on Gym, DM Control, MuJoCo, Unity ML-Agents, Carla, AI2-THOR, and other embodied, multi-agent, or offline RL environments, see [Environments and Simulators](#2.2).

Sources: [README.md:72-78]()

## Benchmarks and Competitions

The Benchmarks and Competitions section highlights resources for evaluating and comparing DRL algorithms. This includes benchmark suites like DeepMind's bsuite and OpenAI Baselines benchmarks, as well as empirical studies that provide insights into algorithm performance. Additionally, it covers various competitions that foster innovation and provide standardized challenges for the DRL community.

For detailed information on bsuite, OpenAI Baselines benchmarks, empirical studies, and competitions such as MineRL, Flatland, and DeepRacer, see [Benchmarks and Competitions](#2.3).

Sources: [README.md:59-71]()

### Tooling Catalog Overview

```mermaid
graph TD
    A["Tooling Catalog"] --> B["Deep RL Libraries"];
    A --> C["Environments and Simulators"];
    A --> D["Benchmarks and Competitions"];

    B --> B1["RLlib"];
    B --> B2["Acme"];
    B --> B3["TF-Agents"];
    B --> B4["Stable Baselines"];
    B --> B5["Tianshou"];
    B --> B6["TorchRL"];
    B --> B7["AgileRL"];

    C --> C1["OpenAI Gym"];
    C --> C2["DeepMind Control Suite"];
    C --> C3["MuJoCo"];
    C --> C4["Unity ML-Agents"];
    C --> C5["Carla"];
    C --> C6["AI2-THOR"];

    D --> D1["bsuite"];
    D --> D2["OpenAI Baselines Benchmarks"];
    D --> D3["MineRL Competition"];
    D --> D4["Flatland Competition"];
    D --> D5["DeepRacer Competition"];

    subgraph "Deep RL Libraries (README.md:15-57)"
        B1; B2; B3; B4; B5; B6; B7;
    end

    subgraph "Environments (README.md:72-78)"
        C1; C2; C3; C4; C5; C6;
    end

    subgraph "Benchmarks & Competitions (README.md:59-71)"
        D1; D2; D3; D4; D5;
    end
```
Sources: [README.md:15-78]()

### Library Ecosystem Diagram

```mermaid
graph TD
    subgraph "Deep Learning Backends"
        TF["TensorFlow"]
        PT["PyTorch"]
        JAX["JAX"]
    end

    subgraph "Deep RL Libraries"
        RLlib["Berkeley Ray RLLib"]
        Acme["DeepMind Acme"]
        TFAgents["Google TF-Agents"]
        StableBaselines["Stable Baselines"]
        Tianshou["Tianshou"]
        TorchRL["TorchRL"]
        AgileRL["AgileRL"]
        skrl["skrl"]
        Dopamine["Google Dopamine"]
        garage["garage"]
        SLMLab["SLM Lab"]
        DIengine["DI-engine"]
    end

    subgraph "Environments"
        Gym["OpenAI Gym API"]
        DMControl["DeepMind Control Suite"]
        MuJoCo["MuJoCo"]
        UnityMLAgents["Unity ML-Agents Toolkit"]
        Carla["Carla"]
        AI2THOR["AI2-THOR"]
        IsaacGym["NVIDIA Isaac Gym"]
    end

    PT --- TorchRL;
    PT --- Tianshou;
    PT --- AgileRL;
    PT --- skrl;
    PT --- garage;
    PT --- SLMLab;
    PT --- DIengine;

    TF --- TFAgents;
    TF --- Dopamine;

    JAX --- skrl;

    RLlib -- "Supports" --> TF;
    RLlib -- "Supports" --> PT;

    Acme -- "Supports" --> TF;
    Acme -- "Supports" --> JAX;

    StableBaselines -- "Built on" --> PT;

    RLlib -- "Integrates" --> Gym;
    RLlib -- "Integrates" --> DMControl;

    TFAgents -- "Integrates" --> Gym;

    StableBaselines -- "Integrates" --> Gym;

    Tianshou -- "Integrates" --> Gym;

    TorchRL -- "Integrates" --> Gym;

    AgileRL -- "Integrates" --> Gym;

    skrl -- "Integrates" --> IsaacGym;

    UnityMLAgents -- "Provides" --> Gym;

    Carla -- "Simulator" --> Environments;
    AI2THOR -- "Simulator" --> Environments;

    classDef backend fill:#f9f,stroke:#333,stroke-width:2px;
    class TF,PT,JAX backend;

    classDef library fill:#bbf,stroke:#333,stroke-width:2px;
    class RLlib,Acme,TFAgents,StableBaselines,Tianshou,TorchRL,AgileRL,skrl,Dopamine,garage,SLMLab,DIengine library;

    classDef environment fill:#bfb,stroke:#333,stroke-width:2px;
    class Gym,DMControl,MuJoCo,UnityMLAgents,Carla,AI2THOR,IsaacGym environment;
```
Sources: [README.md:17-57](), [README.md:74-78]()

---

# Page: Deep RL Libraries

# Deep RL Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section catalogs the deep reinforcement learning frameworks, modular toolkits, and scalable platforms indexed in the repository [README.md:15-58](). It categorizes these libraries by their underlying deep learning backends (PyTorch, TensorFlow, JAX, C++) and their primary architectural focus—ranging from fast prototyping and distributed scaling to offline RL and production RLOps.

Sources: [README.md:15-58]()

---

## Ecosystem Categorization

Deep RL libraries can be classified according to their architectural paradigms and core backend frameworks. The catalog includes systems optimized for distributed execution, modular research, offline learning, and high-performance continuous control.

### PyTorch-Native Frameworks
Libraries built purely on PyTorch leverage dynamic computation graphs and native tensor operations:
- **Tianshou**: A platform based on pure PyTorch utilizing vectorized environments [README.md:52]().
- **TorchRL**: An official PyTorch modular RL library providing domain primitives [README.md:53]().
- **SLM Lab** & **DeepRL**: Modular frameworks designed for rapid algorithmic experimentation [README.md:25](), [README.md:49]().
- **d3rlpy**: Specialized for offline deep reinforcement learning datasets [README.md:27]().
- **rlkit** & **rlpyt**: Research-focused frameworks emphasizing reproducibility and synchronous/asynchronous parallel data collection [README.md:45](), [README.md:46]().

### TensorFlow, JAX, and Multi-Backend Frameworks
Frameworks supporting TensorFlow, JAX, or multiple backends:
- **Google TF-Agents**: Library for reinforcement learning built within TensorFlow [README.md:32]().
- **DeepMind Acme**: Research framework prioritizing distributed building blocks and actor-learner abstractions [README.md:22]().
- **Google Dopamine**: Designed for fast prototyping with minimal boilerplate [README.md:31]().
- **skrl**: Modular library supporting both PyTorch and JAX with Isaac Gym integrations [README.md:48]().

### Distributed, Scalable, and RLOps Systems
- **Berkeley Ray RLlib**: Offers high scalability and unified APIs for distributed multi-node training [README.md:18]().
- **AgileRL**: Focuses on RLOps (MLOps for RL) and automated hyperparameter optimization [README.md:17]().
- **DI-engine**: Generalized decision intelligence engine supporting large-scale distributed workloads [README.md:57]().

Sources: [README.md:15-58]()

---

## Library to Code Entity Mapping

The following diagram bridges the natural language names of major libraries from the repository catalog to their respective conceptual code spaces and core execution modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RLlib["Berkeley Ray RLlib"]
        Tianshou["Tianshou Platform"]
        TorchRL["TorchRL Library"]
        Acme["DeepMind Acme"]
        SB["Stable Baselines"]
    end

    subgraph "Code Entity Space"
        RayModule["ray.rllib.agents.trainer:Trainer"]
        TSModule["tianshou.env.collector:Collector"]
        TRLModule["torchrl.collectors:DataCollector"]
        AcmeModule["acme.agents.actor_learner:ActorLearner"]
        SBModule["stable_baselines.common:BaseRLModel"]
    end

    RLlib --> RayModule
    Tianshou --> TSModule
    TorchRL --> TRLModule
    Acme --> AcmeModule
    SB --> SBModule
```

Sources: [README.md:15-58]()

---

## Architectural Data Flow and Abstraction Layers

Deep RL libraries share common data flow patterns between environments, policy actors, experience replays, and parameter learners, despite differences in API design.

```mermaid
graph LR
    subgraph "Environment Tier"
        Env["Environment / Sim"]
    end

    subgraph "Execution & Collection Tier"
        Collector["Collector / Actor"]
    end

    subgraph "Storage Tier"
        Buffer["Replay Buffer / Dataset"]
    end

    subgraph "Optimization Tier"
        Learner["Policy Learner / Optimizer"]
    end

    Env -->|"Transitions"| Collector
    Collector -->|"Rollout Data"| Buffer
    Buffer -->|"Batch Sampling"| Learner
    Learner -->|"Updated Weights"| Collector
```

Sources: [README.md:15-58]()

---

# Page: Environments and Simulators

# Environments and Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The **Environments and Simulators** section catalogs the core simulation frameworks, interactive benchmarks, and testbeds indexed in the repository. Environments provide the interactive test domain where reinforcement learning agents execute actions, receive observations, and optimize policies via scalar rewards. 

This page details the taxonomy of environments curated in `README.md` [README.md:72-78](), covering physics-based simulators, autonomous driving platforms, embodied AI frameworks, and specialized financial/cognitive testbeds.

---

## Environment Taxonomy and Catalog

The repository classifies environments into distinct simulation paradigms depending on the target domain, state-space complexity, and physical realism. 

```
Sources: [README.md:72-78]()
```

### Categorized Environment Mapping

```mermaid
graph TD
    Root["Environments Catalog README.md:72-78"] --> Embodied["Embodied & Interactive AI"]
    Root --> Physics["Physics & Robotics"]
    Root --> Autonomous["Autonomous Systems"]
    Root --> Specialized["Specialized & Cognitive"]

    Embodied --> AI2THOR["AI2-THOR README.md:74"]
    Embodied --> AnimalAI["Animal-AI Olympics README.md:75"]

    Physics --> Generalization["Berkeley rl-generalization README.md:76"]

    Autonomous --> Carla["Carla Simulator README.md:78"]

    Specialized --> BTGym["BTGym Financial Backtesting README.md:77"]
```
*Diagram: Mapping of high-level environment domains to specific catalog entries in the repository.*

```
Sources: [README.md:72-78]()
```

### Detailed Environment Reference Table

| Environment Name | Description | Primary Domain | Repository Reference |
| :--- | :--- | :--- | :--- |
| **AI2-THOR** | Near photo-realistic interactable framework for AI agents | Embodied AI / Computer Vision | `[README.md:74]()` |
| **Animal-AI Olympics** | AI competition with tests inspired by animal cognition | Cognitive AI / Generalization | `[README.md:75]()` |
| **Berkeley rl-generalization** | Modifiable OpenAI Gym environments for studying generalization | Generalization / Robustness | `[README.md:76]()` |
| **BTGym** | Scalable event-driven RL-friendly backtesting library | Quantitative Finance | `[README.md:77]()` |
| **Carla** | Open-source simulator for autonomous driving research | Autonomous Vehicles | `[README.md:78]()` |

```
Sources: [README.md:72-78]()
```

---

## Standardized Environment Interface and Data Flow

Most environments cataloged in `README.md` adhere to or extend standard interaction interfaces (such as the OpenAI Gym interface specification) featuring core methods like `reset()` and `step()`.

```mermaid
graph LR
    Agent["RL Agent"] -->|"action: a_t"| Env["Simulation Environment"]
    Env -->|"observation: o_t+1, reward: r_t, done: d_t"| Agent
```
*Diagram: Core data flow loop between a Reinforcement Learning agent and a simulator environment instance.*

```
Sources: [README.md:72-78]()
```

### Key Interface Abstractions

1. **Initialization (`reset`)**: Resets the environment to an initial state configuration and returns the initial observation space vector or visual frame.
2. **Execution Step (`step`)**: Accepts an action vector `a_t` from the agent model, executes the internal physics or logic tick, and returns:
   - **Observation (`o_t+1`)**: State representation (e.g., RGB images, low-dimensional states, sensor arrays).
   - **Reward (`r_t`)**: Scalar feedback value representing task performance.
   - **Terminal Flag (`done`)**: Boolean indicator specifying episode termination.
   - **Info Dictionary**: Diagnostic metadata for logging and debugging.

```
Sources: [README.md:72-78]()
```

---

# Page: Benchmarks and Competitions

# Benchmarks and Competitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section covers the curated benchmarks, standardized evaluation suites, empirical studies, and competitive challenge platforms cataloged in the repository [README.md:59-70](). In deep reinforcement learning, robust benchmarking and competitive environments are vital for isolating algorithmic improvements from hyperparameter tuning and stochastic noise. We examine standardized evaluation frameworks like DeepMind `bsuite`, large-scale baseline repositories (`OpenAI Baselines`, `rl-baselines-zoo`, `SLM Lab`), rigorous empirical analysis papers, and multi-agent or complex-domain competitions (such as MineRL, Flatland, and AWS DeepRacer).

Sources: [README.md:59-70]()

---

## Benchmark Suites and Empirical Frameworks

Standardized benchmark suites measure fundamental agent capabilities across specific core dimensions of reinforcement learning, such as memory, exploration, generalization, and credit assignment.

*   **DeepMind bsuite (`bsuite`)**: A collection of carefully-designed experiments that investigate core capabilities of reinforcement learning agents [README.md:61](). It maps agent performance onto clear axes of behavior (e.g., scale, credit assignment, memory, exploration).
*   **OpenAI Baselines & Results (`baselines`, `baselines-results`)**: High-quality implementations of reinforcement learning algorithms accompanied by standardized training curves, hyperparameter configurations, and evaluation benchmarks [README.md:39](), [README.md:62](), [README.md:63]().
*   **Stable Baselines & RL Baselines Zoo (`rl-baselines-zoo`)**: A collection of pre-trained models, tuning scripts, and standardized evaluation benchmarks for stable-baselines algorithms, providing a unified interface for tracking empirical performance [README.md:66]().
*   **SLM Lab Benchmarks (`SLM Lab BENCHMARK.md`)**: Modular benchmark tracking files that record performance metrics and hyperparameter logs across multiple algorithms implemented within the framework [README.md:67]().
*   **Large-Scale Empirical Studies**: Systematic investigations—such as *What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study*—that analyze the impact of implementation details, architectural choices, and hyperparameter selections on algorithm stability and sample efficiency [README.md:69]().

Sources: [README.md:39](), [README.md:61](), [README.md:62](), [README.md:63](), [README.md:66](), [README.md:67](), [README.md:69]()

### Diagram: Benchmark Ecosystem to Repository Mapping
This diagram bridges the natural language names of benchmark suites and empirical studies to their respective repository structures and logging interfaces.

```mermaid
graph TD
    B1["DeepMindbsuite"] --> C1["bsuite/bsuite"]
    B2["OpenAIBaselines"] --> C2["openai/baselines"]
    B3["OpenAIBaselinesResults"] --> C3["openai/baselines-results"]
    B4["RLBaselinesZoo"] --> C4["araffin/rl-baselines-zoo"]
    B5["SLMLabBenchmark"] --> C5["kengz/SLM-Lab/BENCHMARK.md"]
    B6["EmpiricalStudies"] --> C6["arXiv:2006.05990"]

    style B1 fill:#fff,stroke:#000,stroke-width:1px
    style B2 fill:#fff,stroke:#000,stroke-width:1px
    style B3 fill:#fff,stroke:#000,stroke-width:1px
    style B4 fill:#fff,stroke:#000,stroke-width:1px
    style B5 fill:#fff,stroke:#000,stroke-width:1px
    style B6 fill:#fff,stroke:#000,stroke-width:1px
    style C1 fill:#fff,stroke:#000,stroke-width:1px
    style C2 fill:#fff,stroke:#000,stroke-width:1px
    style C3 fill:#fff,stroke:#000,stroke-width:1px
    style C4 fill:#fff,stroke:#000,stroke-width:1px
    style C5 fill:#fff,stroke:#000,stroke-width:1px
    style C6 fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [README.md:61-69]()

---

## Competitions and Challenge Platforms

Reinforcement learning competitions push the boundaries of applied RL by introducing complex, real-world constraints such as sparse rewards, high-dimensional observation spaces, multi-agent coordination, and sim-to-real transfer.

*   **MineRL**: Focused on sample-efficient reinforcement learning using human demonstrations. Agents must acquire diamond tools in Minecraft starting from scratch, requiring hierarchical planning, exploration, and utilization of large offline trajectory datasets.
*   **Flatland**: A reinforcement learning challenge centered around multi-agent pathfinding and traffic management in dense railway networks. Agents must coordinate routing schedules, resolve deadlock situations, and handle stochastic delays.
*   **AWS DeepRacer**: A physical and simulated autonomous racing platform where developers train control policies via reinforcement learning to navigate tracks under latency and actuation constraints.
*   **Animal-AI Olympics**: An evaluation platform inspired by animal cognition, testing generalization, causal reasoning, and physical intuition in unseen obstacle environments [README.md:75]().

Sources: [README.md:75]()

### Diagram: Competition Ecosystem to Task Environment Mapping
This diagram links high-level competition names to their underlying code execution targets, simulation wrappers, and evaluation environments.

```mermaid
graph TD
    Comp1["MineRLChallenge"] --> Env1["MinecraftSimulatorAPI"]
    Comp2["FlatlandChallenge"] --> Env2["FlatlandMultiAgentRailEnv"]
    Comp3["DeepRacerChallenge"] --> Env3["AWSDeepRacerSimApp"]
    Comp4["AnimalAIOlympics"] --> Env4["AnimalAIUnityWrapper"]

    style Comp1 fill:#fff,stroke:#000,stroke-width:1px
    style Comp2 fill:#fff,stroke:#000,stroke-width:1px
    style Comp3 fill:#fff,stroke:#000,stroke-width:1px
    style Comp4 fill:#fff,stroke:#000,stroke-width:1px
    style Env1 fill:#fff,stroke:#000,stroke-width:1px
    style Env2 fill:#fff,stroke:#000,stroke-width:1px
    style Env3 fill:#fff,stroke:#000,stroke-width:1px
    style Env4 fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [README.md:75]()

---

# Page: Learning Resources and History

# Learning Resources and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Section 3 of the `awesome-deep-rl` repository indexes educational materials, theoretical foundations, and historical milestones that trace the evolution of deep reinforcement learning. As a parent page, this section provides a high-level summary of how historical breakthroughs and learning resources are organized in the repository, routing readers to detailed child pages for chronology and study materials.

Sources: `[README.md:10-13]()`

```mermaid
graph TD
    Root["Learning Resources and History"] --> Timeline["Timeline of Milestones"]
    Root --> Education["Books, Tutorials, and Blogs"]
    Timeline --> RefTimeline["README.md:10"]
    Education --> RefBooks["README.md:11"]
    Education --> RefTutorials["README.md:12"]
    Education --> RefBlog["README.md:13"]
```
Sources: `[README.md:10-13]()`

---

## 3.1 Timeline of Milestones

The timeline section chronicles the major theoretical and empirical breakthroughs in reinforcement learning, stretching from early foundations like Monte Carlo methods and dynamic programming to modern deep RL architectures, large-scale game-playing agents (AlphaGo, AlphaZero), and open-ended learning systems. 

For detailed chronological tables, key research papers, and milestone system architectures, see [Timeline of Milestones](#3.1).

```mermaid
graph LR
    MilestoneCategory["Timeline Milestones"] --> ReadmeAnchor["README.md:#timeline"]
    ReadmeAnchor --> HistoricalPapers["Research Papers & Systems"]
    HistoricalPapers --> ModernAgents["Open-Ended Agents"]
```
Sources: `[README.md:10-10]()`

---

## 3.2 Books, Tutorials, and Blogs

To support practitioners and researchers entering the field, the repository catalogs foundational textbooks (such as Sutton and Barto), academic lecture series (from institutions like UC Berkeley and DeepMind), online courses (Hugging Face, OpenAI Spinning Up), and prominent research blogs tracking state-of-the-art developments.

For a comprehensive catalog of textbooks, structured video courses, and reading paths, see [Books, Tutorials, and Blogs](#3.2).

```mermaid
graph TD
    EduCategory["Educational Resources"] --> BooksSection["README.md:#books"]
    EduCategory --> TutorialsSection["README.md:#tutorials"]
    EduCategory --> BlogSection["README.md:#blogs"]
    BooksSection --> Textbooks["Foundational Textbooks"]
    TutorialsSection --> Courses["University Courses & Guides"]
    BlogSection --> ResearchBlogs["RL Research Blogs"]
```
Sources: `[README.md:11-13]()`

---

# Page: Timeline of Milestones

# Timeline of Milestones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page chronicles the historical progression of reinforcement learning (RL) and deep reinforcement learning (Deep RL), mapping foundational mathematical breakthroughs from 1947 to contemporary open-ended agent architectures and modern reinforcement learning operations (RLOps) frameworks. By tracking milestones from Monte Carlo methods and Temporal Difference learning to Deep Q-Networks (DQN), AlphaGo, and modern policy-gradient frameworks, this document links historical milestones to the software libraries and architectures indexed in the repository `[README.md:1-58]()`.

---

## Classical Foundations and Early Mathematical Formalisms (1947–1990s)
The mathematical bedrock of reinforcement learning was established decades before the deep learning revolution. Key developments include:
- **Monte Carlo Methods (1947):** Developed by Stanislaw Ulam and John von Neumann, laying the groundwork for sampling-based estimation of expected values `[README.md:1-14]()`.
- **Bellman Optimality Equations & Dynamic Programming (1950s):** Richard Bellman formalized optimal decision-making over time, establishing the principle of optimality for Markov Decision Processes (MDPs) `[README.md:1-14]()`.
- **Temporal Difference (TD) Learning & Q-Learning (1989):** Watkins introduced Q-learning, enabling model-free reinforcement learning by updating action-value estimates iteratively using the Bellman error without requiring a transition model `[README.md:1-14]()`.

Sources: `[README.md:1-14]()`

---

## Deep Reinforcement Learning Breakthroughs (2013–2016)
The fusion of deep neural networks with reinforcement learning enabled agents to process high-dimensional sensory inputs, such as raw pixel frames from video games:
- **Deep Q-Networks (DQN, 2013/2015):** Mnih et al. introduced experience replay and target networks to stabilize Q-learning with deep neural network function approximators, evaluated on the Arcade Learning Environment `[README.md:1-15]()`.
- **Asynchronous Advantage Actor-Critic (A3C, 2016):** Asynchronous gradient updates across multiple worker threads replaced centralized experience replay buffers, significantly accelerating parallel training `[README.md:41-41]()`.
- **AlphaGo (2016):** Combined Monte Carlo Tree Search (MCTS) with deep convolutional neural networks trained via supervised learning and self-play reinforcement learning to defeat human professional Go players `[README.md:1-15]()`.

Sources: `[README.md:1-42]()`

---

## Scalable Policy Optimization and Modern Frameworks (2017–Present)
As algorithms matured, the focus shifted toward sample efficiency, stability, trust-region constraints, and engineering scalability via RLOps:
- **Proximal Policy Optimization (PPO, 2017):** Simplified trust-region policy updates using a clipped surrogate objective function, becoming a robust baseline for on-policy learning `[README.md:41-41]()`.
- **Soft Actor-Critic (SAC, 2018):** Off-policy maximum entropy actor-critic framework designed for robust continuous control and exploration `[README.md:19-19]()`.
- **Open-Ended Agents and RLOps (2020s):** Transition of Deep RL from single-environment research scripts to large-scale distributed frameworks (e.g., Ray RLLib, Acme, Tianshou, and AgileRL) supporting automated tracking and MCTS/search integration `[README.md:17-23]()`.

Sources: `[README.md:15-58]()`

---

### Diagram 1: Milestone Evolution to Library Implementation
This diagram bridges the natural language space of historical milestones to the concrete codebase entities and framework packages indexed in the repository.

```mermaid
graph TD
    MilestoneMonteCarlo["Monte Carlo & TD Learning (1989)"] --> BaseLibraries["OpenAI Baselines / stable-baselines"]
    MilestoneDQN["DQN Breakthrough (2013/2015)"] --> FrameDeepRL["ShangtongZhang DeepRL / Google Dopamine"]
    MilestoneActorCritic["A3C & PPO (2016-2017)"] --> ActorCriticCode["pytorch-a2c-ppo-acktr-gail / SLM-Lab"]
    MilestoneDistributed["Distributed & RLOps (2019-Present)"] --> DistributedFrameworks["Berkeley Ray RLLib / AgileRL / TorchRL"]

    BaseLibraries --> CodeStableBaselines["hill-a/stable-baselines"]
    FrameDeepRL --> CodeShangtong["ShangtongZhang/DeepRL"]
    ActorCriticCode --> CodeSLMLab["kengz/SLM-Lab"]
    DistributedFrameworks --> CodeRay["ray-project/ray"]

    sub5["Code Entity Space"]
    CodeStableBaselines --> sub5
    CodeShangtong --> sub5
    CodeSLMLab --> sub5
    CodeRay --> sub5
```

Sources: `[README.md:17-50]()`

---

### Diagram 2: Algorithmic Progression and Execution Data Flow
This diagram maps historical algorithmic families (Value-Based, Policy-Based, Actor-Critic, and Model-Based Search) to the modular execution pipelines found in contemporary deep reinforcement learning libraries.

```mermaid
graph TD
    Environment["Environment / Simulator"] --> Collector["Data Collector / Worker Loop"]
    
    subgraph Algorithmic_Milestones["Milestone Execution Strategies"]
        Collector --> ValueBased["Value-Based DQN Target Network"]
        Collector --> PolicyBased["Policy Gradient / PPO Clipped Objective"]
        Collector --> ActorCritic["Actor-Critic Advantage Estimation"]
        Collector --> ModelBased["MCTS / Search Planning"]
    end

    ValueBased --> ReplayBuffer["Experience Replay Buffer"]
    PolicyBased --> AdvantageCalc["Advantage & Return Calculator"]
    ActorCritic --> AdvantageCalc
    ModelBased --> SearchTree["Tree Search Node Expansion"]

    ReplayBuffer --> Optimizer["Gradient Optimizer (PyTorch/TensorFlow)"]
    AdvantageCalc --> Optimizer
    SearchTree --> Optimizer

    Optimizer --> PolicyUpdate["Policy & Value Parameter Update"]
    PolicyUpdate --> Environment
```

Sources: `[README.md:15-58]()`

---

# Page: Books, Tutorials, and Blogs

# 3.2. Books, Tutorials, and Blogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a curated list of textbooks, online courses, and research blogs related to Deep Reinforcement Learning (DRL). These resources are categorized to help users find appropriate learning materials, ranging from foundational knowledge to advanced research topics.

## Books

The following books offer comprehensive coverage of Reinforcement Learning (RL) and Deep Reinforcement Learning (DRL) concepts. They serve as foundational texts for understanding the theoretical underpinnings and practical applications of the field.

*   **Reinforcement Learning: An Introduction (Sutton and Barto)**: This is a classic textbook in the field of reinforcement learning, providing a thorough introduction to the core concepts and algorithms.
*   **Deep Reinforcement Learning Hands-On (Maxim Lapan)**: A practical guide focusing on implementing DRL algorithms using Python and popular libraries.
*   **Grokking Deep Reinforcement Learning (Miguel Morales)**: A beginner-friendly introduction to DRL, explaining complex concepts with clear examples.

Sources: [README.md:11]()

## Tutorials

Tutorials provide structured learning paths, often including practical exercises and code examples. This section highlights prominent online courses and tutorial series.

### University Courses

*   **UC Berkeley's Deep Reinforcement Learning Course (CS 285)**: This course, taught by Sergey Levine, covers a wide range of topics in DRL, from fundamental algorithms to advanced research directions. It typically includes lectures, assignments, and projects.
*   **David Silver's Reinforcement Learning Course (UCL)**: A highly influential lecture series that provides a strong theoretical foundation in reinforcement learning. It covers core concepts like Markov Decision Processes, dynamic programming, Monte Carlo methods, and temporal-difference learning.

### Online Platforms and Organizations

*   **Hugging Face Deep Reinforcement Learning Course**: This course offers a practical, hands-on approach to DRL, often leveraging the Hugging Face ecosystem for implementation. It's designed to be accessible to a broad audience, including those new to DRL.
*   **OpenAI Spinning Up in Deep RL**: A resource from OpenAI designed to help newcomers quickly get up to speed with DRL. It includes introductory material, explanations of key algorithms, and reference implementations.

Sources: [README.md:12]()

## Blogs

Research blogs are excellent resources for staying updated on the latest advancements, insights, and practical tips in Deep Reinforcement Learning. They often feature explanations of new papers, discussions on current challenges, and practical implementation details.

*   **DeepMind Blog**: Features posts on DeepMind's cutting-edge research in AI, including significant contributions to reinforcement learning.
*   **OpenAI Blog**: Provides updates on OpenAI's research, including their work on DRL, large language models, and other AI domains.
*   **Google AI Blog**: Covers a broad spectrum of AI research from Google, with frequent articles on reinforcement learning applications and theoretical developments.
*   **BAIR Blog (Berkeley AI Research)**: Showcases research from UC Berkeley's AI lab, often including detailed posts on DRL topics.
*   **The Batch (DeepLearning.AI)**: A newsletter and blog by Andrew Ng's DeepLearning.AI, offering summaries of important AI news and research, including DRL.

Sources: [README.md:13]()

### Diagram: Learning Resource Categories and Examples

```mermaid
graph TD
    A[Learning Resources] --> B(Books)
    A --> C(Tutorials)
    A --> D(Blogs)

    B --> B1["Reinforcement Learning: An Introduction (Sutton and Barto)"]
    B --> B2["Deep Reinforcement Learning Hands-On (Maxim Lapan)"]
    B --> B3["Grokking Deep Reinforcement Learning (Miguel Morales)"]

    C --> C1["UC Berkeley's Deep Reinforcement Learning Course (CS 285)"]
    C --> C2["David Silver's Reinforcement Learning Course (UCL)"]
    C --> C3["Hugging Face Deep Reinforcement Learning Course"]
    C --> C4["OpenAI Spinning Up in Deep RL"]

    D --> D1["DeepMind Blog"]
    D --> D2["OpenAI Blog"]
    D --> D3["Google AI Blog"]
    D --> D4["BAIR Blog (Berkeley AI Research)"]
    D --> D5["The Batch (DeepLearning.AI)"]
```
Sources: [README.md:11-13]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides definitions for key terms related to Reinforcement Learning (RL) and specific terminology used within the `awesome-deep-rl` repository. It aims to clarify concepts such as RLOps, offline RL, embodied AI, multi-agent systems, and benchmark suites, with references to relevant sections in the main `README.md` file.

## Reinforcement Learning (RL)

Reinforcement Learning is a subfield of machine learning concerned with how intelligent agents ought to take actions in an environment to maximize the notion of cumulative reward. It involves an agent, an environment, actions, states, and rewards. The agent learns an optimal policy by interacting with the environment.

## RLOps

RLOps refers to the application of MLOps (Machine Learning Operations) principles and practices to Reinforcement Learning workflows. It focuses on improving the development, deployment, and maintenance of RL systems, including aspects like experiment tracking, data management, model versioning, and continuous integration/continuous deployment (CI/CD) for RL agents.

The `awesome-deep-rl` repository lists libraries that focus on RLOps. For example, [AgileRL](https://github.com/AgileRL/AgileRL) is described as "A Deep Reinforcement Learning library focused on improving development by introducing RLOps - MLOps for reinforcement learning" [README.md:17-17]().

### RLOps Workflow Diagram

```mermaid
graph TD
    A[Experiment Design] --> B{Data Collection};
    B --> C[Model Training];
    C --> D{Evaluation & Analysis};
    D --> E[Deployment];
    E --> F[Monitoring & Maintenance];
    F --> A;
    subgraph RLOps Tools
        B -- "Data Management" --> G[Data Storage];
        C -- "Experiment Tracking" --> H[MLflow/Weights & Biases];
        D -- "Metrics & Visualizations" --> H;
        E -- "Model Serving" --> I[Kubernetes/Docker];
        F -- "Performance Monitoring" --> J[Alerting Systems];
    end
    G -- "Data Versioning" --> H;
    H -- "Reproducibility" --> C;
    I -- "Scalability" --> E;
    J -- "Feedback Loop" --> A;
```
**Diagram 1: RLOps Workflow**
Sources: [README.md:17-17]()

## Offline Reinforcement Learning

Offline Reinforcement Learning (also known as Batch Reinforcement Learning) is a paradigm where an RL agent learns a policy solely from a fixed dataset of previously collected interactions, without any further interaction with the environment. This is particularly useful in scenarios where online interaction is costly, dangerous, or impractical.

The repository includes libraries specifically designed for offline RL. For instance, [d3rlpy](https://github.com/takuseno/d3rlpy) is described as "An offline deep reinforcement learning library" [README.md:27-27]().

## Embodied AI

Embodied AI refers to artificial intelligence systems that learn and operate within physical or simulated environments, often interacting with the world through sensors and actuators. This field emphasizes the importance of physical interaction and perception for developing intelligent behavior, moving beyond purely cognitive tasks.

While not explicitly listed as a separate category, many environments in the `awesome-deep-rl` repository support embodied AI research. Examples include:
*   [AI2-THOR](https://github.com/allenai/ai2thor): "A near photo-realistic interactable framework for AI agents" [README.md:74-74]().
*   [Carla](https://github.com/carla-simulator/carla): "Open-source simulator for autonomous driving research" [README.md:78-78]().

## Multi-Agent Reinforcement Learning

Multi-Agent Reinforcement Learning (MARL) involves multiple agents learning and interacting within a shared environment. The complexity arises from the dynamic nature of the environment, which changes not only due to the agent's own actions but also due to the actions of other agents. This can lead to cooperative, competitive, or mixed-motive scenarios.

The repository features platforms for multi-agent research:
*   [MAgent](https://github.com/geek-ai/MAgent): "A Platform for Many-agent Reinforcement Learning" [README.md:35-35]().
*   [DeepMind OpenSpiel](https://github.com/deepmind/open_spiel): "A collection of environments and algorithms for research in general reinforcement learning and search/planning in games" [README.md:23-23](), which often involves multi-agent settings.

## Benchmark Suites

Benchmark suites are collections of standardized tasks, environments, and evaluation metrics used to compare the performance of different RL algorithms. They are crucial for reproducible research and for tracking progress in the field.

The `awesome-deep-rl` repository dedicates a section to "Benchmark Results" [README.md:59-59](), listing various benchmark suites and empirical studies:
*   [DeepMind bsuite](https://github.com/deepmind/bsuite/tree/master/bsuite) [README.md:61-61]()
*   [OpenAI Baselines](https://github.com/openai/baselines#benchmarks) [README.md:63-63]()
*   [OpenAI Spinning Up](https://spinningup.openai.com/en/latest/spinningup/bench.html) [README.md:64-64]()
*   [rl-baselines-zoo](https://github.com/araffin/rl-baselines-zoo/blob/master/benchmark.md) [README.md:66-66]()
*   [SLM Lab](https://github.com/kengz/SLM-Lab/blob/master/BENCHMARK.md) [README.md:67-67]()

### Benchmark Suite Components

```mermaid
graph TD
    A[BenchmarkSuite] --> B[Environments];
    A --> C[Tasks];
    A --> D[Metrics];
    B --> B1[GymEnv];
    B --> B2[DMControlEnv];
    C --> C1[AtariGames];
    C --> C2[MuJoCoTasks];
    D --> D1[AverageReward];
    D --> D2[SuccessRate];
    D --> D3[SampleEfficiency];
    subgraph "Code Entities"
        B1["`gym.Env`"]
        B2["`dm_control.Environment`"]
        C1["`atari_py.ROM`"]
        C2["`mujoco_py.MjSim`"]
        D1["`evaluate_policy(env, model)`"]
        D2["`compute_success_rate(results)`"]
        D3["`plot_learning_curve(data)`"]
    end
```
**Diagram 2: Benchmark Suite Components and Code Entities**
Sources: [README.md:61-71]()