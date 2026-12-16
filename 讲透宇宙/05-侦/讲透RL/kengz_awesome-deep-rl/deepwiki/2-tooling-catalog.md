<!-- source: DeepWiki mcp.deepwiki.com · repo kengz/awesome-deep-rl · page 2 Tooling Catalog · fetched 2026-11-13 -->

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

