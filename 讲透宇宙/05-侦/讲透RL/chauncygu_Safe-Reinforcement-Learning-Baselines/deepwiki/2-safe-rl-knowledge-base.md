<!-- source: DeepWiki mcp.deepwiki.com · repo chauncygu/Safe-Reinforcement-Learning-Baselines · page 2 Safe RL Knowledge Base · fetched 2026-12-07 -->

# Safe RL Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Safe RL Knowledge Base serves as a comprehensive catalog of safe reinforcement learning research, providing an organized collection of academic papers, environments, baselines, and educational resources. This knowledge base is maintained as a community-driven bibliography to support researchers and practitioners in the safe RL field.

For information about the executable research framework and implementation details, see [AlwaysSafe Framework](#3). For domain-specific automotive applications, see [AutomotiveSafeRL](#4).

## Knowledge Base Structure

The knowledge base is organized into seven main categories, each serving different research and educational needs:

### Research Categories Hierarchy

```mermaid
graph TD
    A["Safe RL Knowledge Base"] --> B["Environments"]
    A --> C["Baselines"]
    A --> D["Academic Resources"]
    A --> E["Educational Materials"]
    
    B --> B1["Single Agent Environments"]
    B --> B2["Multi-Agent Environments"]
    
    C --> C1["Single Agent Baselines"]
    C --> C2["Multi-Agent Baselines"]
    
    D --> D1["Surveys"]
    D --> D2["Theses"]
    D --> D3["Books"]
    
    E --> E1["Tutorials"]
    E --> E2["Exercises"]
    
    B1 --> B1a["AI Safety Gridworlds"]
    B1 --> B1b["Safety-Gym"]
    B1 --> B1c["Safety-Gymnasium"]
    
    B2 --> B2a["Safe Multi-Agent Mujoco"]
    B2 --> B2b["Safe Multi-Agent Isaac Gym"]
    B2 --> B2c["Safe Multi-Agent Robosuite"]
```

**Sources:** [README.md:19-32]()

### Content Distribution and Timeline

The knowledge base contains over 230 research papers spanning from 1994 to 2025, with the following distribution:

| Category | Count | Time Span | Key Focus Areas |
|----------|-------|-----------|-----------------|
| Single Agent Baselines | ~195 papers | 1994-2025 | CPO, PCPO, FOCOPS, Safe-MBPO |
| Multi-Agent Baselines | ~8 papers | 2021-2022 | MACPO, MAPPO-Lagrangian, Shielding |
| Surveys | 4 papers | 2015-2024 | Comprehensive reviews, theory |
| Theses | 3 dissertations | 2015-2024 | Foundational theory, robotics |
| Books | 1 book | 1999 | Constrained MDPs |
| Tutorials | 4 resources | 2023-2024 | Theory-practice bridge |
| Exercises | 1 resource | 2023 | Hands-on learning |

**Sources:** [README.md:53-246]()

## Baseline Algorithm Categories

### Constraint-Based Approaches

```mermaid
graph LR
    A["Constraint-Based Safe RL"] --> B["Hard Constraints"]
    A --> C["Soft Constraints"]
    A --> D["Barrier Methods"]
    
    B --> B1["CPO (2017)"]
    B --> B2["PCPO (2020)"]
    B --> B3["FOCOPS (2020)"]
    
    C --> C1["Lagrangian Methods"]
    C --> C2["PID Lagrangian (2020)"]
    C3["IPO (2020)"] --> C
    
    D --> D1["Control Barrier Functions"]
    D --> D2["Safety Filters"]
    D --> D3["Predictive Safety"]
    
    B1 --> E["Linear Programming Planners"]
    B2 --> E
    B3 --> E
```

**Sources:** [README.md:86-87](), [README.md:132-133](), [README.md:133-134]()

### Model-Based vs Model-Free Approaches

The knowledge base categorizes approaches based on their use of environment models:

| Approach Type | Representative Papers | Key Characteristics |
|---------------|----------------------|-------------------|
| Model-Based | Safe-MBPO, CMBPO, Safe Model-based RL | Uses environment models for planning |
| Model-Free | CPO, PCPO, FOCOPS | Direct policy optimization |
| Hybrid | AlwaysSafe, MESA | Combines model-based planning with model-free learning |

**Sources:** [README.md:154-155](), [README.md:164-165](), [README.md:163-164]()

## Environment Ecosystem

### Supported Benchmarks

```mermaid
graph TD
    A["Safe RL Environments"] --> B["Single Agent"]
    A --> C["Multi-Agent"]
    
    B --> B1["ai-safety-gridworlds"]
    B --> B2["safety-gym"]
    B --> B3["safety-gymnasium"]
    
    C --> C1["Safe-Multi-Agent-Mujoco"]
    C --> C2["Safe-Multi-Agent-Isaac-Gym"]
    C --> C3["Safe-Multi-Agent-Robosuite"]
    
    B1 --> D["DeepMind"]
    B2 --> E["OpenAI"]
    B3 --> F["PKU-Alignment"]
    
    C1 --> G["chauncygu"]
    C2 --> G
    C3 --> G
```

**Sources:** [README.md:39-47]()

## Research Evolution Timeline

### Historical Development

```mermaid
timeline
    title Safe RL Research Evolution
    
    1994-2002 : Risk-Sensitive RL
              : Lyapunov Methods
              : Multi-criteria RL
    
    2005-2012 : Constrained MDPs
              : Actor-Critic Methods
              : Safe Policy Iteration
    
    2013-2016 : Gaussian Process Safety
              : Off-Policy Safety
              : Model-Based Safety
    
    2017-2019 : CPO Era
              : Barrier Functions
              : Safe Exploration
    
    2020-2021 : PCPO, FOCOPS
              : Multi-Agent Safety
              : Curriculum Learning
    
    2022-2025 : Language Constraints
              : Robust Safety
              : Practical Applications
```

**Sources:** [README.md:55-231]()

## Community Contribution Framework

### Maintenance Process

The knowledge base follows a community-driven maintenance model:

1. **Contribution Methods**:
   - Fork repository and submit pull requests
   - Report issues for missing papers
   - Email maintainer at `gshangd[AT]foxmail.com`

2. **Content Standards**:
   - Academic papers with venue and year
   - Code availability when possible
   - Clear categorization by methodology

3. **Quality Assurance**:
   - Peer review of submissions
   - Verification of paper details
   - Link validation for code repositories

**Sources:** [README.md:10-14]()

### Integration with Implementation

```mermaid
graph LR
    A["Knowledge Base<br/>(README.md)"] --> B["Research Discovery"]
    B --> C["Algorithm Selection"]
    C --> D["Implementation<br/>(AlwaysSafe)"]
    D --> E["Experimental Results"]
    E --> F["Feedback to Knowledge Base"]
    
    A --> A1["Papers"]
    A --> A2["Environments"]
    A --> A3["Baselines"]
    
    D --> D1["OptCMDPAgent"]
    D --> D2["LinearProgrammingPlanner"]
    D --> D3["Experiment Scripts"]
```

**Sources:** [README.md:1-7]()

## Citation and Recognition

The knowledge base serves as the foundation for the comprehensive survey paper:

```bibtex
@article{gu2024review,
  title={A Review of Safe Reinforcement Learning: Methods, Theories and Applications},
  author={Gu, Shangding and Yang, Long and Du, Yali and Chen, Guang and Walter, Florian and Wang, Jun and Knoll, Alois},
  journal={IEEE Transactions on Pattern Analysis and Machine Intelligence},
  year={2024},
  publisher={IEEE}
}
```

This survey, published in IEEE TPAMI, provides the theoretical foundation for the practical implementations found in the AlwaysSafe framework.

**Sources:** [README.md:281-291]()

---

