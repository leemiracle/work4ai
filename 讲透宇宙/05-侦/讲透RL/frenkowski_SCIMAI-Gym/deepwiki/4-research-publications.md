<!-- source: DeepWiki mcp.deepwiki.com · repo frenkowski/SCIMAI-Gym · page 4 Research & Publications · fetched 2026-12-07 -->

# Research & Publications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Supplementary_Material/ECML-PKDD_2023_Comparing_DRL_Algorithms_in_Two-Echelon_Supply_Chains_Stranieri.pdf](Supplementary_Material/ECML-PKDD_2023_Comparing_DRL_Algorithms_in_Two-Echelon_Supply_Chains_Stranieri.pdf)

</details>



This document provides an overview of the academic research conducted using SCIMAI-Gym, including published papers, experimental methodologies, and reproducibility practices. It covers the research pipeline from experimental design through publication and result archiving.

For detailed information about specific publications and their contributions, see [Academic Publications](#4.1). For comprehensive documentation of experimental configurations and archived results, see [Experimental Results](#4.2).

## Research Scope and Methodology

SCIMAI-Gym serves as a research platform for comparative analysis between traditional supply chain optimization methods and modern deep reinforcement learning approaches. The research methodology emphasizes reproducible experiments with comprehensive benchmarking across multiple algorithmic approaches.

### Research Pipeline

```mermaid
flowchart TD
    subgraph "Experimental Design"
        ENV["SupplyChainEnvironment<br/>Configuration"]
        SCENARIOS["Supply Chain Scenarios<br/>1P1W, 1P3W, 2P2W"]
        PARAMS["Parameter Settings<br/>Small & Large Scale"]
    end
    
    subgraph "Algorithm Implementation"
        BASELINES["Baseline Methods<br/>Oracle, sQ-Policy"]
        DRL_ALGOS["DRL Algorithms<br/>A3C, PPO, VPG"]
        OPTIMIZATION["Hyperparameter Tuning<br/>Ray Tune, Bayesian Opt"]
    end
    
    subgraph "Experimental Execution"
        ECML_NB["ECML-PKDD_SCIMAI-Gym.ipynb"]
        IJPE_NB["IJPE_SCIMAI-Gym.ipynb"]
        TRAINING["Distributed Training<br/>Ray Framework"]
    end
    
    subgraph "Research Outputs"
        METRICS["Performance Metrics<br/>Cumulative Profit, Training Time"]
        ANALYSIS["Statistical Analysis<br/>Comparative Results"]
        ARCHIVES["Result Archives<br/>Reproducible Data"]
    end
    
    ENV --> SCENARIOS
    SCENARIOS --> PARAMS
    PARAMS --> BASELINES
    PARAMS --> DRL_ALGOS
    BASELINES --> OPTIMIZATION
    DRL_ALGOS --> OPTIMIZATION
    
    OPTIMIZATION --> ECML_NB
    OPTIMIZATION --> IJPE_NB
    ECML_NB --> TRAINING
    IJPE_NB --> TRAINING
    
    TRAINING --> METRICS
    METRICS --> ANALYSIS
    ANALYSIS --> ARCHIVES
```

Sources: Based on system architecture overview and research workflow understanding

## Publication Timeline and Contributions

The SCIMAI-Gym platform has resulted in multiple academic publications, each contributing different aspects to supply chain optimization research.

### Publication Sequence

```mermaid
timeline
    title "SCIMAI-Gym Research Publications"
    
    section Development Phase
        2022-2023 : Core Platform Development
                  : Initial Algorithm Implementation
                  : Baseline Method Integration
    
    section Conference Publication
        ECML-PKDD 2023 : Conference Paper Release
                       : Initial Benchmarking Results
                       : Community Feedback Integration
    
    section Journal Publication
        IJPE 2024 : Extended Journal Paper
                  : Comprehensive Analysis
                  : Enhanced Methodologies
                  : Additional Scenarios
    
    section Open Source
        GitHub Release : Full Codebase Publication
                      : Reproducible Research Data
                      : Community Access
```

Sources: Based on publication timeline from system documentation

## Algorithmic Comparison Framework

The research employs a systematic comparison framework that evaluates both traditional optimization methods and modern deep reinforcement learning approaches across standardized scenarios.

### Algorithm Performance Matrix

| Algorithm Category | Method | Implementation | Optimization | Evaluation Scenarios |
|-------------------|--------|----------------|--------------|-------------------|
| Traditional Baseline | Oracle Policy | Perfect Information | N/A | All Scenarios |
| Classical Inventory | (s,Q)-Policy | Inventory Theory | Bayesian Optimization | All Scenarios |
| Deep RL | A3C | Actor-Critic | Ray Tune | All Scenarios |
| Deep RL | PPO | Policy Gradient | Ray Tune | All Scenarios |
| Deep RL | VPG | Vanilla PG | Ray Tune | All Scenarios |

### Research Methodology Bridge

```mermaid
graph TB
    subgraph "Natural Language Research Questions"
        RQ1["Can DRL outperform traditional<br/>supply chain optimization?"]
        RQ2["How do different DRL algorithms<br/>compare in supply chain settings?"]
        RQ3["What is the scalability of<br/>DRL approaches?"]
    end
    
    subgraph "Code Implementation Space"
        ORACLE_CLS["Oracle class<br/>Perfect information baseline"]
        SQ_POLICY["sQPolicy class<br/>Classical inventory management"]
        A3C_AGENT["A3CAgent class<br/>Asynchronous advantage actor-critic"]
        PPO_AGENT["PPOAgent class<br/>Proximal policy optimization"]
        VPG_AGENT["VPGAgent class<br/>Vanilla policy gradient"]
        RAY_TUNE["ray.tune module<br/>Hyperparameter optimization"]
    end
    
    subgraph "Experimental Infrastructure"
        SUPPLY_CHAIN_ENV["SupplyChainEnvironment<br/>Gym environment implementation"]
        ECML_NOTEBOOK["ECML-PKDD_SCIMAI-Gym.ipynb<br/>Conference experiments"]
        IJPE_NOTEBOOK["IJPE_SCIMAI-Gym.ipynb<br/>Journal experiments"]
        RESULT_ARCHIVES["results_*.zip<br/>Archived experimental data"]
    end
    
    RQ1 --> ORACLE_CLS
    RQ1 --> SQ_POLICY
    RQ1 --> A3C_AGENT
    RQ2 --> A3C_AGENT
    RQ2 --> PPO_AGENT
    RQ2 --> VPG_AGENT
    RQ3 --> RAY_TUNE
    
    ORACLE_CLS --> SUPPLY_CHAIN_ENV
    SQ_POLICY --> SUPPLY_CHAIN_ENV
    A3C_AGENT --> SUPPLY_CHAIN_ENV
    PPO_AGENT --> SUPPLY_CHAIN_ENV
    VPG_AGENT --> SUPPLY_CHAIN_ENV
    RAY_TUNE --> SUPPLY_CHAIN_ENV
    
    SUPPLY_CHAIN_ENV --> ECML_NOTEBOOK
    SUPPLY_CHAIN_ENV --> IJPE_NOTEBOOK
    ECML_NOTEBOOK --> RESULT_ARCHIVES
    IJPE_NOTEBOOK --> RESULT_ARCHIVES
```

Sources: Based on algorithmic framework and code structure analysis

## Reproducibility and Open Science

The research emphasizes reproducibility through systematic result archiving, comprehensive documentation, and open-source code availability. All experimental configurations and results are preserved to enable replication and extension of the research.

### Reproducibility Infrastructure

| Component | Purpose | Implementation | Access |
|-----------|---------|----------------|---------|
| Source Code | Algorithm Implementation | GitHub Repository | Public |
| Experiment Notebooks | Research Execution | Jupyter Notebooks | Public |
| Result Archives | Historical Data | ZIP Archives | Public |
| Documentation | Usage Guidelines | Wiki System | Public |
| Configuration Files | Parameter Settings | Embedded in Notebooks | Public |

### Research Data Organization

```mermaid
graph TD
    subgraph "Experimental Scenarios"
        SCENARIO_1P1W["1P1W Scenario<br/>1 Product, 1 Warehouse"]
        SCENARIO_1P3W["1P3W Scenario<br/>1 Product, 3 Warehouses"]
        SCENARIO_2P2W["2P2W Scenario<br/>2 Products, 2 Warehouses"]
    end
    
    subgraph "Scale Configurations"
        SMALL_SETTING["Small Setting<br/>Limited complexity"]
        LARGE_SETTING["Large Setting<br/>Scaled complexity"]
    end
    
    subgraph "Result Archives"
        ECML_RESULTS["ECML-PKDD Results<br/>Conference data"]
        IJPE_RESULTS["IJPE Results<br/>Journal data"]
        SUPPLEMENTARY["Supplementary Materials<br/>Extended analysis"]
    end
    
    subgraph "Performance Metrics"
        CUMULATIVE_PROFIT["Cumulative Profit<br/>Primary optimization target"]
        TRAINING_TIME["Training Time<br/>Computational efficiency"]
        CONVERGENCE["Convergence Analysis<br/>Learning dynamics"]
    end
    
    SCENARIO_1P1W --> SMALL_SETTING
    SCENARIO_1P1W --> LARGE_SETTING
    SCENARIO_1P3W --> SMALL_SETTING
    SCENARIO_1P3W --> LARGE_SETTING
    SCENARIO_2P2W --> SMALL_SETTING
    SCENARIO_2P2W --> LARGE_SETTING
    
    SMALL_SETTING --> ECML_RESULTS
    LARGE_SETTING --> ECML_RESULTS
    SMALL_SETTING --> IJPE_RESULTS
    LARGE_SETTING --> IJPE_RESULTS
    
    ECML_RESULTS --> CUMULATIVE_PROFIT
    IJPE_RESULTS --> CUMULATIVE_PROFIT
    ECML_RESULTS --> TRAINING_TIME
    IJPE_RESULTS --> TRAINING_TIME
    ECML_RESULTS --> CONVERGENCE
    IJPE_RESULTS --> CONVERGENCE
    
    CUMULATIVE_PROFIT --> SUPPLEMENTARY
    TRAINING_TIME --> SUPPLEMENTARY
    CONVERGENCE --> SUPPLEMENTARY
```

Sources: Based on experimental design and result organization structure

## Research Impact and Future Directions

The SCIMAI-Gym research contributes to the intersection of operations research and artificial intelligence by providing empirical evidence for the effectiveness of deep reinforcement learning in supply chain optimization contexts. The platform enables continued research through its extensible architecture and comprehensive benchmarking framework.

The systematic comparison of traditional and modern approaches provides valuable insights for both academic researchers and industry practitioners working on supply chain optimization problems.

Sources: Based on research scope and system architecture understanding

---

