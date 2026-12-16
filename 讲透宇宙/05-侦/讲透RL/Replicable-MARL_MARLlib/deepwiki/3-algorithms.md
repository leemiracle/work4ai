<!-- source: DeepWiki mcp.deepwiki.com · repo Replicable-MARL/MARLlib · page 3 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/coma.png](docs/source/images/coma.png)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/iddpg.png](docs/source/images/iddpg.png)
- [docs/source/images/ippo.png](docs/source/images/ippo.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/maa2c.png](docs/source/images/maa2c.png)
- [docs/source/images/maddpg.png](docs/source/images/maddpg.png)
- [docs/source/images/mappo.png](docs/source/images/mappo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/vda2c.png](docs/source/images/vda2c.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)

</details>



This page provides an overview of the multi-agent reinforcement learning (MARL) algorithms implemented in MARLlib. It covers the algorithm taxonomy, characteristics, and implementation details for each algorithm family. For information about how to select and configure algorithms for your specific task, see [Algorithm Selection and Configuration](#3.1).

## Algorithm Taxonomy

MARLlib implements a wide variety of MARL algorithms, organized into different categories based on their approach to multi-agent learning. These algorithms are further classified into families based on their base single-agent algorithm.

```mermaid
graph TD
    A["MARL Algorithms"] --> B["Independent Learning"]
    A --> C["Centralized Critic"]
    A --> D["Value Decomposition"]
    
    B --> B1["IPPO"]
    B --> B2["IDDPG"]
    B --> B3["IA2C"]
    B --> B4["IQL"]
    B --> B5["ITRPO"]
    
    C --> C1["MAPPO"]
    C --> C2["MADDPG"]
    C --> C3["MAA2C"]
    C --> C4["COMA"]
    C --> C5["HAPPO"]
    C --> C6["MATRPO"]
    C --> C7["HATRPO"]
    
    D --> D1["VDPPO"]
    D --> D2["FACMAC"]
    D --> D3["VDA2C"]
    D --> D4["VDN"]
    D --> D5["QMIX"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `docs/source/algorithm/ppo_family.rst`, `docs/source/algorithm/ddpg_family.rst`, `docs/source/algorithm/a2c_family.rst`, `docs/source/algorithm/jointQ_family.rst`, `docs/source/algorithm/trpo_family.rst`

## Algorithm Categories

MARLlib organizes algorithms into three main categories:

| Category | Description | Key Feature | Algorithms |
|----------|-------------|-------------|------------|
| **Independent Learning** | Each agent learns independently without sharing information with other agents | No information sharing required | IPPO, IDDPG, IA2C, IQL, ITRPO |
| **Centralized Critic** | Agents have access to a critic that uses centralized information during training | Global state/observations used in critic | MAPPO, MADDPG, MAA2C, COMA, HAPPO, MATRPO, HATRPO |
| **Value Decomposition** | Individual agent values are combined through a mixing network | Credit assignment through value mixing | VDPPO, FACMAC, VDA2C, VDN, QMIX |

Each category represents a different approach to handling the multi-agent learning problem, with varying degrees of information sharing and coordination between agents.

Sources: `docs/source/algorithm/ppo_family.rst`, `docs/source/algorithm/ddpg_family.rst`, `docs/source/algorithm/a2c_family.rst`, `docs/source/algorithm/jointQ_family.rst`, `docs/source/algorithm/trpo_family.rst`

## Algorithm Implementation Flow

The implementation of algorithms in MARLlib follows a structured pipeline, from algorithm registration to execution:

```mermaid
graph TB
    Registry["Algorithm Registry"] --> ModelBuild["Build Model (marl.build_model)"]
    ModelBuild --> Config["Configure Algorithm"]
    Config --> Execution["Execution Pipeline"]
    
    Execution --> Sampling["Sampling"]
    Execution --> Postprocess["Postprocessing"]
    Execution --> Training["Training"]
    
    subgraph "Implementation Details"
        Sampling --> DataCollection["Experience Collection"]
        Postprocess --> AdvCalc["Advantage Calculation"]
        Postprocess --> InfoSharing["Information Sharing"]
        Training --> LossFunc["Loss Function"]
        Training --> ModelUpdate["Model Update"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `docs/source/algorithm/ppo_family.rst:192-205`, `docs/source/algorithm/ddpg_family.rst:183-196`

## Algorithm Families

### PPO Family

The Proximal Policy Optimization (PPO) family includes algorithms based on the PPO approach with different extensions for multi-agent settings:

```mermaid
graph LR
    PPO["PPO Base"] --> IPPO["IPPO: Independent PPO"]
    PPO --> MAPPO["MAPPO: Multi-Agent PPO\nwith Centralized Critic"]
    PPO --> VDPPO["VDPPO: Value Decomposition PPO"]
    PPO --> HAPPO["HAPPO: Heterogeneous-Agent PPO"]
    
    IPPO --> IL["Independent Learning"]
    MAPPO --> CC["Centralized Critic"]
    VDPPO --> VD["Value Decomposition"]
    HAPPO --> CC
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IPPO (Independent PPO)

IPPO is a straightforward extension of PPO to multi-agent settings where each agent uses independent PPO training. It has shown surprisingly good performance across many multi-agent tasks.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Independent Learning

**Implementation:**
IPPO uses the standard PPO sampling/training pipeline for each agent. The buffer and agent models can either be shared or trained separately across agents.

Sources: `docs/source/algorithm/ppo_family.rst:76-156`

#### MAPPO (Multi-Agent PPO)

MAPPO extends IPPO by incorporating a centralized critic that has access to global information during training.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
During sampling, agents share information with other agents (observations and predicted actions). The critic uses this centralized information to calculate the GAE and conduct PPO critic learning.

Sources: `docs/source/algorithm/ppo_family.rst:222-306`

#### VDPPO (Value Decomposition PPO)

VDPPO uses a mixer network to combine individual agent values to better tackle credit assignment.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Value Decomposition

**Implementation:**
Agents share information including observations and predicted critic values, then use a mixed critic value to calculate the GAE and conduct the PPO critic learning procedure.

Sources: `docs/source/algorithm/ppo_family.rst:362-439`

#### HAPPO (Heterogeneous-Agent PPO)

HAPPO uses sequential policy updates with a centralized critic to maintain monotonic improvement guarantees.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Similar to MAPPO but with sequential policy updates, where each agent's advantage is iteratively calculated based on the previous agent's policy.

Sources: `docs/source/algorithm/ppo_family.rst:512-595`

### DDPG Family

The Deep Deterministic Policy Gradient (DDPG) family includes algorithms designed for continuous action spaces:

```mermaid
graph LR
    DDPG["DDPG Base"] --> IDDPG["IDDPG: Independent DDPG"]
    DDPG --> MADDPG["MADDPG: Multi-Agent DDPG\nwith Centralized Q"]
    DDPG --> FACMAC["FACMAC: Factored Multi-Agent\nCentralized Policy Gradients"]
    
    IDDPG --> IL["Independent Learning"]
    MADDPG --> CC["Centralized Critic"]
    FACMAC --> VD["Value Decomposition"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IDDPG (Independent DDPG)

IDDPG applies DDPG independently to each agent in a multi-agent setting.

**Characteristics:**
- **Action space**: Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: Off-policy, Deterministic, Independent Learning

**Implementation:**
Each agent follows the standard DDPG learning pipeline, which concurrently learns a Q-function and a policy.

Sources: `docs/source/algorithm/ddpg_family.rst:59-156`

#### MADDPG (Multi-Agent DDPG)

MADDPG extends IDDPG by using a centralized Q-function that takes all agents' actions as input.

**Characteristics:**
- **Action space**: Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: Off-policy, Deterministic, Centralized Critic

**Implementation:**
Instead of computing the Q-value based on its own action alone, each agent uses a centralized Q-function that takes all agents' actions as input.

Sources: `docs/source/algorithm/ddpg_family.rst:212-301`

#### FACMAC (Factored Multi-Agent Centralized Policy Gradients)

FACMAC is a value decomposition variant of DDPG that factorizes the centralized Q-function.

**Characteristics:**
- **Action space**: Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: Off-policy, Deterministic, Value Decomposition

**Implementation:**
Each agent predicts its own Q value using the Q function, and these values are then mixed through a mixing network to obtain the total Q value.

Sources: `docs/source/algorithm/ddpg_family.rst:351-436`

### A2C Family

The Advanced Actor-Critic (A2C) family includes algorithms based on the actor-critic architecture:

```mermaid
graph LR
    A2C["A2C Base"] --> IA2C["IA2C: Independent A2C"]
    A2C --> MAA2C["MAA2C: Multi-Agent A2C\nwith Centralized Critic"]
    A2C --> COMA["COMA: Counterfactual Multi-Agent\nPolicy Gradients"]
    A2C --> VDA2C["VDA2C: Value Decomposition A2C"]
    
    IA2C --> IL["Independent Learning"]
    MAA2C --> CC["Centralized Critic"]
    COMA --> CC
    VDA2C --> VD["Value Decomposition"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IA2C (Independent A2C)

IA2C is a multi-agent version of A2C where each agent independently uses the A2C algorithm.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Independent Learning

**Implementation:**
Each agent follows the standard A2C sampling and training pipeline independently.

Sources: `docs/source/algorithm/a2c_family.rst:63-140`

#### MAA2C (Multi-Agent A2C)

MAA2C extends IA2C with a centralized critic that has access to global information during training.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Agents share information including observations and predicted actions, and use a centralized critic to calculate advantages.

Sources: `docs/source/algorithm/a2c_family.rst:186-250`

#### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA uses a counterfactual baseline for credit assignment, allowing more effective policy updates.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Unlike traditional advantage calculation, COMA uses a counterfactual baseline that compares the Q-value of the taken action to a counterfactual baseline (the average Q-value over all actions).

Sources: `docs/source/algorithm/a2c_family.rst:311-372`

#### VDA2C (Value Decomposition A2C)

VDA2C applies value decomposition principles to the A2C algorithm.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Value Decomposition

**Implementation:**
Agents share critic values, which are then mixed through a mixing network to obtain the total value.

Sources: `docs/source/algorithm/a2c_family.rst:445-507`

### Joint Q Learning Family

The Joint Q Learning family includes algorithms that extend Q-learning to multi-agent settings:

```mermaid
graph LR
    DQN["DQN Base"] --> IQL["IQL: Independent Q-Learning"]
    DQN --> VDN["VDN: Value Decomposition Network"]
    DQN --> QMIX["QMIX: Q-Mixing Network"]
    
    IQL --> IL["Independent Learning"]
    VDN --> VD["Value Decomposition"]
    QMIX --> VD
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IQL (Independent Q-Learning)

IQL is a multi-agent extension of Deep Q-Networks where each agent independently uses DQN.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: Off-policy, Stochastic, Independent Learning

**Implementation:**
Each agent follows the standard DQN/DRQN learning procedure independently using its own collected data.

Sources: `docs/source/algorithm/jointQ_family.rst:75-142`

#### VDN (Value Decomposition Network)

VDN decomposes the joint Q-value into the sum of individual agent Q-values.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: Off-policy, Stochastic, Value Decomposition

**Implementation:**
Individual agent Q-values are summed to obtain the total Q-value, which is used for standard DQN training with team rewards.

Sources: `docs/source/algorithm/jointQ_family.rst:186-252`

#### QMIX (Q-Mixing Network)

QMIX uses a more expressive mixing network that ensures monotonicity in the relationship between individual and joint Q-values.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: Off-policy, Stochastic, Value Decomposition

**Implementation:**
Individual agent Q-values are combined through a mixing network with non-negative weights to ensure monotonicity.

Sources: `docs/source/algorithm/jointQ_family.rst:311-387`

### TRPO Family

The Trust Region Policy Optimization (TRPO) family includes algorithms based on trust region methods:

```mermaid
graph LR
    TRPO["TRPO Base"] --> ITRPO["ITRPO: Independent TRPO"]
    TRPO --> MATRPO["MATRPO: Multi-Agent TRPO\nwith Centralized Critic"]
    TRPO --> HATRPO["HATRPO: Heterogeneous-Agent TRPO"]
    
    ITRPO --> IL["Independent Learning"]
    MATRPO --> CC["Centralized Critic"]
    HATRPO --> CC
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### ITRPO (Independent TRPO)

ITRPO is a multi-agent version of TRPO where each agent independently uses the TRPO algorithm.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Independent Learning

**Implementation:**
Each agent follows the standard TRPO sampling/training pipeline independently.

Sources: `docs/source/algorithm/trpo_family.rst:86-169`

#### MATRPO (Multi-Agent TRPO)

MATRPO extends ITRPO with a centralized critic that has access to global information during training.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Agents share information including observations and predicted actions, and use a centralized critic for advantage estimation.

Sources: `docs/source/algorithm/trpo_family.rst:235-298`

#### HATRPO (Heterogeneous-Agent TRPO)

HATRPO applies the sequential policy update approach to TRPO for heterogeneous agents.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Similar to MATRPO but with sequential policy updates to maintain monotonic improvement guarantees.

Sources: `docs/source/algorithm/trpo_family.rst:363-454`

## Algorithm Properties Summary

The following table summarizes the key properties of all algorithms implemented in MARLlib:

| Algorithm | Category | Base | Action Space | Task Mode | Policy Type | Learning Type | 
|-----------|----------|------|--------------|-----------|-------------|---------------|
| IPPO | Independent Learning | PPO | Discrete, Continuous | All | Stochastic | On-policy |
| MAPPO | Centralized Critic | PPO | Discrete, Continuous | All | Stochastic | On-policy |
| VDPPO | Value Decomposition | PPO | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |
| HAPPO | Centralized Critic | PPO | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |
| IDDPG | Independent Learning | DDPG | Continuous | All | Deterministic | Off-policy |
| MADDPG | Centralized Critic | DDPG | Continuous | All | Deterministic | Off-policy |
| FACMAC | Value Decomposition | DDPG | Continuous | Cooperative, Collaborative | Deterministic | Off-policy |
| IA2C | Independent Learning | A2C | Discrete, Continuous | All | Stochastic | On-policy |
| MAA2C | Centralized Critic | A2C | Discrete, Continuous | All | Stochastic | On-policy |
| COMA | Centralized Critic | A2C | Discrete | All | Stochastic | On-policy |
| VDA2C | Value Decomposition | A2C | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |
| IQL | Independent Learning | DQN | Discrete | All | Stochastic | Off-policy |
| VDN | Value Decomposition | DQN | Discrete | Cooperative, Collaborative | Stochastic | Off-policy |
| QMIX | Value Decomposition | DQN | Discrete | Cooperative, Collaborative | Stochastic | Off-policy |
| ITRPO | Independent Learning | TRPO | Discrete, Continuous | All | Stochastic | On-policy |
| MATRPO | Centralized Critic | TRPO | Discrete, Continuous | All | Stochastic | On-policy |
| HATRPO | Centralized Critic | TRPO | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |

Sources: All algorithm documentation files

## Implementation Architecture

MARLlib implements algorithms in a modular and extensible way, allowing for easy configuration and customization:

```mermaid
graph TB
    User["User Code"] --> AlgoConfig["Algorithm Config"]
    AlgoConfig --> Registry["Algorithm Registry"]
    Registry --> BuildModel["marl.build_model"]
    BuildModel --> ModelType{"Algorithm Type"}
    
    ModelType -->|Independent Learning| ILModel["IL Model"]
    ModelType -->|Centralized Critic| CCModel["CC Model"]
    ModelType -->|Value Decomposition| VDModel["VD Model"]
    
    ILModel --> BasePolicies["Base Policies"]
    CCModel --> CCPolicies["Centralized Critic Policies"]
    VDModel --> VDPolicies["Value Decomposition Policies"]
    
    BasePolicies --> PPModule["Postprocessing Module"]
    CCPolicies --> PPModule
    VDPolicies --> PPModule
    
    PPModule --> LossModule["Loss Functions"]
    LossModule --> Training["Training Pipeline"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

The key components involved in algorithm implementation include:

1. **Algorithm Registry** - Registers and manages available algorithms
2. **Model Building** - Creates appropriate models based on algorithm type
3. **Postprocessing** - Handles advantage calculation and information sharing
4. **Loss Functions** - Implements algorithm-specific loss calculations
5. **Training Pipeline** - Manages the overall training process

Different algorithm categories (Independent Learning, Centralized Critic, Value Decomposition) have specific implementations of these components to support their unique requirements.

Sources: `docs/source/algorithm/ppo_family.rst:192-217`, `docs/source/algorithm/ddpg_family.rst:183-206`

## Adding New Algorithms

MARLlib provides a framework for adding new algorithms to the library. The process involves:

1. Defining the model structure
2. Implementing the loss function
3. Creating postprocessing functionality
4. Registering the algorithm

For detailed information on extending MARLlib with new algorithms, see [Algorithm Extension](#5.1).

Source: `examples/add_new_algorithm.py`

## Conclusion

MARLlib provides a comprehensive suite of MARL algorithms covering different learning paradigms, action spaces, and task types. The modular implementation allows for efficient experimentation and extension of these algorithms. When selecting an algorithm for a specific task, consider its compatibility with your action space, task mode, and desired learning approach.

---

