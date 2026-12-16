<!-- source: DeepWiki mcp.deepwiki.com · repo starry-sky6688/MARL-Algorithms · page 5 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



## Purpose and Scope

This page provides a technical overview of all multi-agent reinforcement learning (MARL) algorithms implemented in the MARL-Algorithms repository. It explains algorithm categorizations, their underlying principles, and how they're integrated into the codebase. For implementation details about how agents use these algorithms within the training pipeline, see [Agent System](#3). For information on episode generation using these algorithms, see [Episode Generation](#4).

## Algorithm Categorization

The repository implements several MARL algorithms that can be categorized based on their fundamental approach to the multi-agent problem:

```mermaid
graph TD
    MARL["MARL Algorithms"]
    VD["Value Decomposition Methods"]
    PG["Policy Gradient Methods"]
    T["Transformation Methods"]
    H["Hierarchical Methods"]
    C["Communication Methods"]
    IL["Independent Learning Methods"]
    
    MARL --> VD
    MARL --> PG
    MARL --> T
    MARL --> H
    MARL --> C
    MARL --> IL
    
    VD --> VDN["VDN"]
    VD --> QMIX["QMIX"]
    
    PG --> COMA["COMA"]
    PG --> R["REINFORCE"]
    PG --> CV["Central-V"]
    
    T --> QB["QTRAN-base"]
    T --> QA["QTRAN-alt"]
    
    H --> MAVEN["MAVEN"]
    
    C --> CN["CommNet"]
    C --> G2A["G2ANet"]
    
    IL --> IQL["IQL"]
```

Sources: [README.md:3-10](), [agent/agent.py:13-39]()

## Algorithm Selection and Initialization

The codebase has two primary agent classes that handle algorithm selection and initialization:

1. `Agents` - For standard (non-communicating) agents
2. `CommAgents` - For agents that can communicate

Algorithm selection occurs in the `__init__` method of these classes. Based on the `args.alg` value, a specific policy class is imported and initialized:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant Agents as "agent/agent.py"
    participant Policy as "policy/*.py"
    
    main->>Agents: initialize with args.alg
    
    alt args.alg = "vdn"
        Agents->>Policy: import VDN from policy.vdn
    else args.alg = "qmix"
        Agents->>Policy: import QMIX from policy.qmix
    else args.alg = "iql"
        Agents->>Policy: import IQL from policy.iql
    else args.alg = "coma"
        Agents->>Policy: import COMA from policy.coma
    else args.alg = "qtran_alt"
        Agents->>Policy: import QtranAlt from policy.qtran_alt
    else args.alg = "qtran_base"
        Agents->>Policy: import QtranBase from policy.qtran_base
    else args.alg = "maven"
        Agents->>Policy: import MAVEN from policy.maven
    else args.alg = "central_v"
        Agents->>Policy: import CentralV from policy.central_v
    else args.alg = "reinforce"
        Agents->>Policy: import Reinforce from policy.reinforce
    end
    
    Policy->>Agents: return policy instance
```

Sources: [agent/agent.py:7-42](), [agent/agent.py:131-148]()

## Value Decomposition Methods

Value decomposition methods address the multi-agent credit assignment problem by decomposing the team value function into individual agent value functions.

### VDN (Value Decomposition Networks)

VDN uses a simple additive decomposition of the team Q-value function:

```
Q_tot = Σ Q_i
```

Where `Q_tot` is the joint action-value function and `Q_i` is the action-value function for agent i.

### QMIX

QMIX extends VDN by using a mixing network that combines individual Q-values in a way that ensures the argmax of the joint action-value function is consistent with the argmax of individual agent Q-values:

```
Q_tot = f(Q_1, Q_2, ..., Q_n)
```

Where `f` is a monotonic function ensuring:

```
∂Q_tot/∂Q_i ≥ 0
```

This monotonicity constraint allows for decentralized execution while maintaining centralized training benefits.

Sources: [README.md:4-5](), [agent/agent.py:14-20]()

## Independent Learning Methods

### IQL (Independent Q-Learning)

IQL treats each agent as an independent learner with its own Q-function, ignoring other agents:

```
Q_i(s, a_i) = r + γ * max_a'_i Q_i(s', a'_i)
```

While computationally simple, IQL can struggle with the non-stationarity of the environment from each agent's perspective.

Sources: [README.md:4](), [agent/agent.py:16-18]()

## Policy Gradient Methods

Policy gradient methods learn a parameterized policy directly rather than learning value functions.

### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA uses a centralized critic with a counterfactual advantage function:

```
A(s, a, i) = Q(s, a) - Σ_a'_i π_i(a'_i|τ_i) * Q(s, (a_-i, a'_i))
```

Where `a_-i` represents actions of all agents except agent i.

### REINFORCE

The repository implements REINFORCE as a baseline policy gradient method:

```
∇θ J(θ) = E[∇θ log πθ(a|s) * R]
```

### Central-V

Central-V is a variant of actor-critic methods with a centralized value function:

```
∇θ J(θ) = E[∇θ log πθ(a|s) * (R - V(s))]
```

Both REINFORCE and Central-V are used as training algorithms for communication methods.

Sources: [README.md:6](), [README.md:9-10](), [agent/agent.py:22-24](), [agent/agent.py:37-39]()

## Transformation-based Methods

### QTRAN

QTRAN addresses limitations of VDN and QMIX by using transformation functions to represent a broader class of joint action-value functions.

#### QTRAN-base

The base implementation uses a combination of three loss functions to learn factorized Q-values.

#### QTRAN-alt

The alternative implementation uses different optimization functions to achieve the same goal.

Sources: [README.md:6](), [agent/agent.py:25-30]()

## Hierarchical Methods

### MAVEN

MAVEN introduces a hierarchical approach using latent variables to coordinate multi-agent exploration:

```
π(a|s) = Σ_z p(z) * π(a|s, z)
```

Where `z` is a latent variable that influences exploration policies.

The repository uses a specialized implementation that requires additional parameters when choosing actions, notably `maven_z`.

Sources: [README.md:7](), [agent/agent.py:31-33](), [agent/agent.py:66-70]()

## Communication Methods

Communication methods allow agents to share information during execution.

### CommNet

CommNet implements a simple neural network where agents' hidden states are averaged and shared:

```
c_i = 1/(n-1) * Σ_{j≠i} h_j
```

Where `c_i` is the communication vector for agent i and `h_j` is the hidden state of agent j.

### G2ANet (Graph Attention Network)

G2ANet extends CommNet with a graph attention mechanism to selectively focus on relevant messages from other agents.

Unlike standard algorithms, CommNet and G2ANet require an external training algorithm (either REINFORCE, Central-V, or COMA).

Sources: [README.md:7-9](), [agent/agent.py:138-147]()

## Usage

To use a specific algorithm in training, specify it through the command-line arguments:

```bash
python main.py --map=3m --alg=qmix
```

For communication algorithms, specify both the communication method and the training algorithm:

```bash
python main.py --map=3m --alg=reinforce+commnet
python main.py --map=3m --alg=central_v+g2anet
```

The following table summarizes all available algorithms and their combinations:

| Category | Algorithm(s) | Command Argument |
|----------|--------------|-----------------|
| Value Decomposition | VDN | `--alg=vdn` |
| Value Decomposition | QMIX | `--alg=qmix` |
| Independent Learning | IQL | `--alg=iql` |
| Policy Gradient | COMA | `--alg=coma` |
| Transformation | QTRAN-base | `--alg=qtran_base` |
| Transformation | QTRAN-alt | `--alg=qtran_alt` |
| Hierarchical | MAVEN | `--alg=maven` |
| Communication | CommNet + REINFORCE | `--alg=reinforce+commnet` |
| Communication | CommNet + Central-V | `--alg=central_v+commnet` |
| Communication | CommNet + COMA | `--alg=coma+commnet` |
| Communication | G2ANet + REINFORCE | `--alg=reinforce+g2anet` |
| Communication | G2ANet + Central-V | `--alg=central_v+g2anet` |
| Communication | G2ANet + COMA | `--alg=coma+g2anet` |

Sources: [README.md:48-54](), [agent/agent.py:138-147]()

---

