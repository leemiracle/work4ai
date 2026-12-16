<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 1 AALpy Overview · fetched 2026-11-16 -->

# AALpy Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/google306875680a34d740.html](docs/google306875680a34d740.html)
- [docs/instructions.txt](docs/instructions.txt)
- [docs/logo_dark.png](docs/logo_dark.png)
- [docs/logo_dark_cent.png](docs/logo_dark_cent.png)
- [docs/logo_light.png](docs/logo_light.png)
- [docs/logo_light_cent.png](docs/logo_light_cent.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

AALpy is a Python library for automated learning of finite automata and related models from black-box systems. This page provides a high-level architectural overview of the library, covering its core learning paradigms, supported automaton types, and key abstractions. For detailed algorithm implementations, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For specific automaton type references, see [Automaton Types Reference](#5).

The library enables users to infer formal models of systems through two main approaches: active learning (where the algorithm queries the system) and passive learning (where the algorithm learns from pre-collected execution traces). AALpy supports learning of deterministic, stochastic, non-deterministic, and context-free models.

## Core Architecture

AALpy follows a modular architecture with distinct layers for learning algorithms, automaton representations, and system interfaces. The library is organized around three main abstractions: the System Under Learning (SUL), equivalence oracles for active learning, and the automaton models themselves.

### High-Level System Components

```mermaid
graph TB
    subgraph "Learning Entry Points"
        ACTIVE["Active Learning Functions<br/>run_Lstar, run_KV, run_Lsharp<br/>run_stochastic_Lstar, run_non_det_Lstar"]
        PASSIVE["Passive Learning Functions<br/>run_RPNI, run_EDSM, run_Alergia<br/>run_GSM, run_k_tails"]
    end
    
    subgraph "Core Abstractions"
        SUL["SUL Interface<br/>aalpy.SULs.AutomatonSUL<br/>aalpy.SULs.DfaSUL"]
        ORACLE["Equivalence Oracles<br/>aalpy.oracles.RandomWalkEqOracle<br/>aalpy.oracles.StatePrefixEqOracle"]
    end
    
    subgraph "Automaton Models"
        DETER["Deterministic Models<br/>aalpy.automata.Dfa<br/>aalpy.automata.MealyMachine<br/>aalpy.automata.MooreMachine"]
        STOCH["Stochastic Models<br/>aalpy.automata.Mdp<br/>aalpy.automata.StochasticMealyMachine<br/>aalpy.automata.MarkovChain"]
        NONDET["Non-Deterministic Models<br/>aalpy.automata.Onfsm<br/>aalpy.automata.NondeterministicMooreMachine"]
        PUSHDOWN["Pushdown Models<br/>aalpy.automata.Vpa<br/>aalpy.automata.Sevpa"]
    end
    
    subgraph "Support Systems"
        UTILS["Utilities<br/>aalpy.utils.generate_random_deterministic_automata<br/>aalpy.utils.load_automaton_from_file<br/>aalpy.utils.model_check_properties"]
    end
    
    ACTIVE --> SUL
    ACTIVE --> ORACLE
    ACTIVE --> DETER
    ACTIVE --> STOCH
    ACTIVE --> NONDET
    ACTIVE --> PUSHDOWN
    
    PASSIVE --> DETER
    PASSIVE --> STOCH
    PASSIVE --> NONDET
    PASSIVE --> PUSHDOWN
    
    SUL --> UTILS
    ORACLE --> UTILS
```

Sources: [README.md:25-44](), [setup.py:11-14]()

### Learning Algorithm Organization

The learning algorithms are organized by paradigm and target model type. Each algorithm is accessible through a dedicated `run_` function that serves as the main entry point.

```mermaid
graph LR
    subgraph "Active Learning"
        L_STAR["run_Lstar"]
        KV["run_KV"]
        L_SHARP["run_Lsharp"]
        STOCH_L["run_stochastic_Lstar"]
        NONDET_L["run_non_det_Lstar"]
    end
    
    subgraph "Passive Learning"
        RPNI["run_RPNI"]
        EDSM["run_EDSM"]
        ALERGIA["run_Alergia"]
        GSM["run_GSM"]
        K_TAILS["run_k_tails"]
    end
    
    subgraph "Target Models"
        DFA_MODEL["Dfa"]
        MEALY_MODEL["MealyMachine"]
        MOORE_MODEL["MooreMachine"]
        MDP_MODEL["Mdp"]
        SMM_MODEL["StochasticMealyMachine"]
        ONFSM_MODEL["Onfsm"]
        VPA_MODEL["Vpa"]
    end
    
    L_STAR --> DFA_MODEL
    L_STAR --> MEALY_MODEL
    L_STAR --> MOORE_MODEL
    
    KV --> DFA_MODEL
    KV --> MEALY_MODEL
    KV --> VPA_MODEL
    
    STOCH_L --> MDP_MODEL
    STOCH_L --> SMM_MODEL
    
    NONDET_L --> ONFSM_MODEL
    
    RPNI --> DFA_MODEL
    RPNI --> MEALY_MODEL
    
    ALERGIA --> MDP_MODEL
    ALERGIA --> SMM_MODEL
    
    GSM --> DFA_MODEL
    GSM --> MEALY_MODEL
```

Sources: [README.md:37-42](), [setup.py:12-14]()

## Learning Paradigms

### Active Learning

Active learning algorithms interact with the target system through queries, building models incrementally by asking specific questions. The process requires two key components:

- **System Under Learning (SUL)**: An interface that allows the algorithm to query the target system
- **Equivalence Oracle**: A component that can test whether a learned hypothesis is equivalent to the target system

| Algorithm | Function Name | Target Models | Key Features |
|-----------|---------------|---------------|--------------|
| L* | `run_Lstar` | DFA, Mealy, Moore | Classical active learning with observation tables |
| Kearns-Vazirani | `run_KV` | DFA, Mealy, Moore, VPA | Uses classification trees instead of tables |
| L# | `run_Lsharp` | DFA, Mealy, Moore | Optimized L* variant with improved counterexample processing |
| Stochastic L* | `run_stochastic_Lstar` | MDP, SMM | Extends L* to probabilistic systems |
| Non-deterministic L* | `run_non_det_Lstar` | ONFSM | Handles non-deterministic observable systems |

### Passive Learning

Passive learning algorithms learn from pre-collected execution traces without the ability to query the system. They are suitable when system interaction is expensive or impossible.

| Algorithm | Function Name | Target Models | Key Features |
|-----------|---------------|---------------|--------------|
| RPNI | `run_RPNI` | DFA, Mealy, Moore | Regular Positive-Negative Inference |
| EDSM | `run_EDSM` | DFA, Mealy | Evidence-Driven State Merging |
| Alergia | `run_Alergia` | MDP, SMM, MC | Statistical learning for stochastic models |
| GSM | `run_GSM` | DFA, Mealy, MDP | Generalized State Merging framework |
| k-tails | `run_k_tails` | ONFSM | Merges states with identical k-length suffixes |

Sources: [README.md:67-76]()

## Core Interfaces

### System Under Learning (SUL)

The SUL interface abstracts the target system, providing a uniform way for learning algorithms to interact with different types of systems.

```mermaid
graph TB
    subgraph "SUL Interface"
        SUL_BASE["SUL (Base Class)"]
        AUTO_SUL["AutomatonSUL<br/>Wraps existing automata"]
        DFA_SUL["DfaSUL<br/>Direct DFA interaction"]
        CACHE_SUL["CachingSUL<br/>Caches query results"]
    end
    
    subgraph "Target Systems"
        AUTOMATON["Existing Automaton Models"]
        EXTERNAL["External Black-box Systems"]
        SIMULATION["Simulation Environments"]
    end
    
    SUL_BASE --> AUTO_SUL
    SUL_BASE --> DFA_SUL
    SUL_BASE --> CACHE_SUL
    
    AUTO_SUL --> AUTOMATON
    DFA_SUL --> EXTERNAL
    CACHE_SUL --> SIMULATION
```

Sources: [README.md:72](), [README.md:99-102]()

### Equivalence Oracles

Equivalence oracles determine whether a learned hypothesis accurately represents the target system by finding counterexamples when differences exist.

```mermaid
graph LR
    subgraph "Oracle Types"
        RANDOM_WALK["RandomWalkEqOracle<br/>Statistical testing"]
        STATE_PREFIX["StatePrefixEqOracle<br/>Systematic exploration"]
        W_METHOD["WMethodEqOracle<br/>Conformance testing"]
        SMART_CACHE["SmartCachingEqOracle<br/>Optimized caching"]
    end
    
    subgraph "Testing Strategies"
        STATISTICAL["Statistical Sampling"]
        SYSTEMATIC["Systematic Coverage"]
        CONFORMANCE["Conformance Methods"]
        CACHED["Optimized Queries"]
    end
    
    RANDOM_WALK --> STATISTICAL
    STATE_PREFIX --> SYSTEMATIC
    W_METHOD --> CONFORMANCE
    SMART_CACHE --> CACHED
```

Sources: [README.md:73](), [README.md:104-105]()

## Supported Automaton Types

AALpy supports a comprehensive range of automaton models, each with specific use cases and learning algorithms.

### Deterministic Automata

- **`Dfa`**: Deterministic Finite Automaton for language recognition
- **`MealyMachine`**: Output depends on current state and input
- **`MooreMachine`**: Output depends only on current state

### Stochastic Automata

- **`Mdp`**: Markov Decision Process with probabilistic transitions
- **`StochasticMealyMachine`**: Mealy machine with probabilistic outputs
- **`MarkovChain`**: Pure probabilistic state transitions

### Non-Deterministic Automata

- **`Onfsm`**: Observable Non-deterministic Finite State Machine
- **`NondeterministicMooreMachine`**: Non-deterministic Moore machine

### Context-Free Models

- **`Vpa`**: Visibly Pushdown Automaton
- **`Sevpa`**: Single-Entry Visibly Pushdown Automaton

Sources: [README.md:37-42]()

## Key Utilities

AALpy provides extensive utility functions for model generation, validation, and processing:

- **Model Generation**: `generate_random_deterministic_automata()`, `generate_random_mdp()`
- **File I/O**: `load_automaton_from_file()`, `save_automaton_to_file()`
- **Visualization**: `visualize_automaton()`, built-in `.visualize()` methods
- **Validation**: `model_check_properties()`, conformance testing utilities

Sources: [README.md:82-123]()

---

