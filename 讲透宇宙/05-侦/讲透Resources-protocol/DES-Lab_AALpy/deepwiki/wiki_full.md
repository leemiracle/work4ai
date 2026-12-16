# Page: AALpy Overview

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

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [README.md](README.md)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)
- [docs/logo_dark.png](docs/logo_dark.png)
- [docs/logo_dark_cent.png](docs/logo_dark_cent.png)
- [docs/logo_light.png](docs/logo_light.png)
- [docs/logo_light_cent.png](docs/logo_light_cent.png)
- [setup.py](setup.py)

</details>



This document covers the essential steps to install AALpy and get started with automata learning. It provides installation instructions, basic usage patterns, and architectural overview to help you begin learning models of black-box systems with minimal setup.

For detailed information about specific learning algorithms, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For comprehensive API documentation of automaton types, see [Automaton Types Reference](#5).

## Installation

AALpy requires Python 3.6 or higher and has minimal dependencies for core functionality.

### Standard Installation

Install the latest stable release from PyPI:

```bash
pip install aalpy
```

### Development Installation

To install the current development version with latest features and bugfixes:

```bash
pip install https://github.com/DES-Lab/AALpy/archive/master.zip
```

### Optional Dependencies

For automaton visualization, install Graphviz and ensure it's in your system PATH:
- **Windows**: Download from [graphviz.org](https://graphviz.org) and add to PATH
- **macOS**: `brew install graphviz`  
- **Linux**: `sudo apt-get install graphviz` (Ubuntu/Debian) or equivalent

The only required Python dependency is `pydot`, which is automatically installed.

**Sources:** [README.md:45-59](), [setup.py:28-29]()

## Core Learning Workflow

AALpy follows a consistent pattern for all active learning algorithms:

```mermaid
graph TB
    subgraph "1. System Setup"
        TARGET["Target System<br/>(Black Box)"]
        SUL["SUL Implementation<br/>AutomatonSUL, TomitaSUL, RegexSUL"]
        ALPHABET["Input Alphabet<br/>List of inputs"]
    end
    
    subgraph "2. Learning Configuration" 
        ORACLE["Equivalence Oracle<br/>RandomWalkEqOracle, StatePrefixEqOracle"]
        ALGORITHM["Learning Algorithm<br/>run_Lstar, run_KV, run_Lsharp"]
        PARAMS["Algorithm Parameters<br/>automaton_type, print_level"]
    end
    
    subgraph "3. Learning Process"
        QUERIES["Membership Queries<br/>SUL.step(), SUL.query()"]
        EQUIV["Equivalence Queries<br/>Oracle.find_cex()"]
        HYPOTHESIS["Hypothesis Generation<br/>Observation tables/trees"]
    end
    
    subgraph "4. Result"
        LEARNED["Learned Automaton<br/>Dfa, MealyMachine, MooreMachine"]
        VISUAL["Visualization<br/>automaton.visualize()"]
        SAVE["Persistence<br/>automaton.save()"]
    end
    
    TARGET --> SUL
    SUL --> ALGORITHM
    ALPHABET --> ALGORITHM  
    ORACLE --> ALGORITHM
    PARAMS --> ALGORITHM
    ALGORITHM --> QUERIES
    QUERIES --> EQUIV
    EQUIV --> HYPOTHESIS
    HYPOTHESIS --> LEARNED
    LEARNED --> VISUAL
    LEARNED --> SAVE
```

**Sources:** [README.md:69-77](), [Examples.py:25-46](), [Examples.py:72-90]()

## Quick Start Examples

### Basic DFA Learning with L*

This example demonstrates learning a DFA using Angluin's L* algorithm:

```python
from aalpy.SULs import AutomatonSUL
from aalpy.oracles import RandomWalkEqOracle  
from aalpy.learning_algs import run_Lstar
from aalpy.utils import get_Angluin_dfa

# Load target automaton (black-box system)
dfa = get_Angluin_dfa()
alphabet = dfa.get_input_alphabet()

# Wrap system in SUL interface
sul = AutomatonSUL(dfa)

# Configure equivalence oracle for testing hypotheses
eq_oracle = RandomWalkEqOracle(alphabet, sul, 500)

# Run L* learning algorithm
learned_dfa = run_Lstar(alphabet, sul, eq_oracle, 
                       automaton_type='dfa',
                       print_level=3)

# Verify correctness and visualize
assert learned_dfa == dfa
learned_dfa.visualize()
```

**Sources:** [Examples.py:25-46]()

### Learning from Regular Expressions

AALpy can learn automata representing regular expressions:

```python
from aalpy.SULs import RegexSUL
from aalpy.oracles import StatePrefixEqOracle
from aalpy.learning_algs import run_Lstar

# Define regex pattern and alphabet
regex = r'(a|b)*abb'
alphabet = ['a', 'b']

# Create SUL for regex evaluation
regex_sul = RegexSUL(regex)

# Configure oracle with extensive testing
eq_oracle = StatePrefixEqOracle(alphabet, regex_sul, 
                               walks_per_state=2000, walk_len=15)

# Learn DFA representing the regex
learned_regex = run_Lstar(alphabet, regex_sul, eq_oracle, 
                         automaton_type='dfa')
```

**Sources:** [Examples.py:93-112]()

### Random Model Generation and Learning

Generate and learn random automata for testing and experimentation:

```python
from aalpy.utils import generate_random_deterministic_automata
from aalpy.SULs import AutomatonSUL
from aalpy.oracles import RandomWMethodEqOracle
from aalpy.learning_algs import run_KV

# Generate random Mealy machine
random_model = generate_random_deterministic_automata(
    automaton_type='mealy', num_states=100,
    input_alphabet_size=3, output_alphabet_size=4)

# Setup learning components
sul = AutomatonSUL(random_model)
input_alphabet = random_model.get_input_alphabet()
eq_oracle = RandomWMethodEqOracle(input_alphabet, sul, 
                                 walks_per_state=10, walk_len=20)

# Learn using Kearns-Vazirani algorithm
learned_model = run_KV(input_alphabet, sul, eq_oracle, 'mealy')
assert learned_model == random_model
```

**Sources:** [Examples.py:1-22]()

## Core Component Architecture

```mermaid
graph TB
    subgraph "Learning Algorithms Entry Points"
        LSTAR_F["run_Lstar()"]
        KV_F["run_KV()"] 
        LSHARP_F["run_Lsharp()"]
        RPNI_F["run_RPNI()"]
        ALERGIA_F["run_Alergia()"]
        GSM_F["run_GSM()"]
    end
    
    subgraph "System Under Learning Interface"
        SUL_BASE["SUL (base class)"]
        AUTO_SUL["AutomatonSUL"]
        TOMITA_SUL["TomitaSUL"] 
        REGEX_SUL["RegexSUL"]
        PYCLASS_SUL["PyClassSUL"]
    end
    
    subgraph "Equivalence Oracles"
        ORACLE_BASE["EqOracle (base)"]
        RANDOM_WALK["RandomWalkEqOracle"]
        RANDOM_WORD["RandomWordEqOracle"] 
        STATE_PREFIX["StatePrefixEqOracle"]
        W_METHOD["WpMethodEqOracle"]
    end
    
    subgraph "Automaton Types"
        AUTO_BASE["Automaton (base)"]
        DFA_CLASS["Dfa"]
        MEALY_CLASS["MealyMachine"]
        MOORE_CLASS["MooreMachine"] 
        MDP_CLASS["Mdp"]
        SMM_CLASS["StochasticMealyMachine"]
    end
    
    subgraph "Data Structures"
        OBS_TABLE["ObservationTable"]
        CLASS_TREE["ClassificationTree"]
        TRACE_TREE["TraceTree"]
    end
    
    LSTAR_F --> SUL_BASE
    LSTAR_F --> ORACLE_BASE
    LSTAR_F --> OBS_TABLE
    KV_F --> CLASS_TREE
    RPNI_F --> TRACE_TREE
    
    SUL_BASE --> AUTO_SUL
    SUL_BASE --> TOMITA_SUL
    SUL_BASE --> REGEX_SUL
    SUL_BASE --> PYCLASS_SUL
    
    ORACLE_BASE --> RANDOM_WALK
    ORACLE_BASE --> RANDOM_WORD
    ORACLE_BASE --> STATE_PREFIX
    ORACLE_BASE --> W_METHOD
    
    AUTO_BASE --> DFA_CLASS
    AUTO_BASE --> MEALY_CLASS
    AUTO_BASE --> MOORE_CLASS
    AUTO_BASE --> MDP_CLASS
    AUTO_BASE --> SMM_CLASS
    
    LSTAR_F --> DFA_CLASS
    KV_F --> MEALY_CLASS
    ALERGIA_F --> MDP_CLASS
```

**Sources:** [Examples.py:1-950](), [README.md:37-43]()

## Algorithm Selection Guide

| **Learning Task** | **Algorithm Function** | **Target Automaton** | **Use Case** |
|-------------------|------------------------|---------------------|--------------|
| Interactive learning | `run_Lstar()` | `Dfa`, `MealyMachine`, `MooreMachine` | Black-box systems with query access |
| Efficient active learning | `run_KV()` | `Dfa`, `MealyMachine`, `MooreMachine` | Fewer queries than L* |
| Classification-tree based | `run_Lsharp()` | `Dfa`, `MealyMachine`, `MooreMachine` | Better counterexample handling |
| Data-driven learning | `run_RPNI()` | `Dfa`, `MealyMachine`, `MooreMachine` | Learning from traces |
| State merging | `run_GSM()` | `Dfa`, `MealyMachine`, `Mdp` | Flexible passive learning |
| Stochastic learning | `run_Alergia()` | `Mdp`, `StochasticMealyMachine` | Probabilistic systems |
| Stochastic active | `run_stochastic_Lstar()` | `Mdp`, `StochasticMealyMachine` | Active stochastic learning |

**Sources:** [README.md:37-43](), [Examples.py:306-322](), [Examples.py:695-750]()

## Making Experiments Reproducible

For consistent results across runs, set a random seed:

```python
from random import seed
seed(2)  # All experiments will be reproducible
```

This ensures deterministic behavior in random model generation, oracle sampling, and algorithm decisions.

**Sources:** [README.md:126-130]()

## Next Steps

- **Learn specific algorithms**: See [L* Algorithm Family](#3.1) for deterministic learning or [Stochastic Learning](#3.2) for probabilistic systems
- **Implement custom SULs**: See [System Under Learning Interface](#2.2) for connecting your own systems  
- **Configure equivalence testing**: See [Equivalence Oracles](#2.3) for testing strategies
- **Explore automaton types**: See [Automaton Types Reference](#5) for detailed API documentation
- **Advanced features**: See [Advanced Topics](#7) for counterexample processing and adaptive learning

The [Examples.py]() file contains comprehensive examples covering almost all of AALpy's functionality and serves as an excellent reference for getting started with specific learning scenarios.

**Sources:** [README.md:67](), [Examples.py:1-1000]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/base/Oracle.py](aalpy/base/Oracle.py)
- [aalpy/oracles/BreadthFirstExplorationEqOracle.py](aalpy/oracles/BreadthFirstExplorationEqOracle.py)
- [aalpy/oracles/CacheBasedEqOracle.py](aalpy/oracles/CacheBasedEqOracle.py)
- [aalpy/oracles/StatePrefixEqOracle.py](aalpy/oracles/StatePrefixEqOracle.py)
- [aalpy/oracles/TransitionFocusOracle.py](aalpy/oracles/TransitionFocusOracle.py)
- [aalpy/oracles/UserInputEqOracle.py](aalpy/oracles/UserInputEqOracle.py)
- [aalpy/oracles/WMethodEqOracle.py](aalpy/oracles/WMethodEqOracle.py)
- [aalpy/oracles/WpMethodEqOracle.py](aalpy/oracles/WpMethodEqOracle.py)
- [aalpy/oracles/kWayStateCoverageEqOracle.py](aalpy/oracles/kWayStateCoverageEqOracle.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



This page introduces the fundamental concepts that underpin AALpy's automata learning framework. It provides an overview of the learning process, core abstractions, and how they work together to enable systematic discovery of system behavior through black-box interaction.

For detailed implementation guidance on specific components, see [System Under Learning Interface](#2.2) and [Equivalence Oracles](#2.3). For hands-on examples, see [Installation and Quick Start](#1.1).

## The Learning Process

AALpy implements **active automata learning**, an iterative process where algorithms systematically query an unknown system to construct a behavioral model. The process follows a query-hypothesis-test cycle until convergence.

### Learning Loop Overview

```mermaid
graph TB
    subgraph "Learning Loop"
        Start["Start Learning"]
        Query["Membership Queries<br/>via SUL"]
        Construct["Construct Hypothesis<br/>Automaton"]
        Equiv["Equivalence Testing<br/>via Oracle"]
        Cex{"Counterexample<br/>Found?"}
        Refine["Refine Hypothesis<br/>with Counterexample"]
        Done["Learning Complete"]
    end
    
    Start --> Query
    Query --> Construct
    Construct --> Equiv
    Equiv --> Cex
    Cex -->|"Yes"| Refine
    Refine --> Query
    Cex -->|"No"| Done
```

The learning algorithm maintains internal data structures (observation tables, classification trees, or trace trees) that guide query selection and hypothesis construction. When the equivalence oracle cannot find differences between the hypothesis and the actual system, learning terminates.

Sources: [Examples.py:1-948](), [aalpy/base/Oracle.py:1-52]()

## System Under Learning (SUL)

The **System Under Learning** abstracts the target system as a black box that responds to input sequences with output sequences. The SUL interface provides a standardized way to interact with diverse system types.

### SUL Interface Structure

```mermaid
graph TB
    subgraph "SUL Interface"
        SUL["SUL<br/>Base Class"]
        Pre["pre()<br/>Reset to initial state"]
        Step["step(input)<br/>Execute single input<br/>Return output"]
        Post["post()<br/>Cleanup after sequence"]
        Query["query(input_sequence)<br/>Execute full sequence<br/>Return output sequence"]
    end
    
    subgraph "Concrete SULs"
        AutomatonSUL["AutomatonSUL<br/>Wraps existing automata"]
        TomitaSUL["TomitaSUL<br/>Tomita grammars"]
        RegexSUL["RegexSUL<br/>Regular expressions"]
        PyClassSUL["PyClassSUL<br/>Python class methods"]
        Custom["Custom SUL<br/>User implementations"]
    end
    
    SUL --> AutomatonSUL
    SUL --> TomitaSUL
    SUL --> RegexSUL
    SUL --> PyClassSUL
    SUL --> Custom
```

### SUL Usage Patterns

All SUL interactions follow a three-phase protocol:

1. **pre()**: Initialize/reset the system to its starting state
2. **step(input)**: Execute inputs one at a time, receiving outputs
3. **post()**: Clean up after the interaction sequence

```python
# Typical SUL usage pattern from learning algorithms
sul.pre()                    # Reset to initial state
for input_symbol in sequence:
    output = sul.step(input_symbol)  # Execute and observe
sul.post()                   # Cleanup
```

Sources: [Examples.py:121-149](), [Examples.py:250-269](), [Examples.py:358-380]()

## Equivalence Oracles

**Equivalence Oracles** test whether a learned hypothesis correctly models the target system by searching for behavioral differences. They implement various testing strategies to balance thoroughness with computational efficiency.

### Oracle Types and Strategies

```mermaid
graph TB
    subgraph "Oracle Categories"
        Oracle["Oracle<br/>Base Class"]
        
        Systematic["Systematic Testing"]
        Random["Random Testing"] 
        Guided["Guided Exploration"]
        Interactive["Interactive Testing"]
    end
    
    subgraph "Concrete Oracles"
        WMethod["WMethodEqOracle<br/>W-method test suites"]
        WpMethod["WpMethodEqOracle<br/>Wp-method optimization"]
        RandomWalk["RandomWalkEqOracle<br/>Random walks from states"]
        RandomWord["RandomWordEqOracle<br/>Random input sequences"]
        StatePrefix["StatePrefixEqOracle<br/>State-guided exploration"]
        UserInput["UserInputEqOracle<br/>Manual counterexamples"]
    end
    
    Oracle --> Systematic
    Oracle --> Random
    Oracle --> Guided
    Oracle --> Interactive
    
    Systematic --> WMethod
    Systematic --> WpMethod
    Random --> RandomWalk
    Random --> RandomWord
    Guided --> StatePrefix
    Interactive --> UserInput
```

### Oracle Selection Criteria

| Oracle Type | Use Case | Completeness | Efficiency |
|-------------|----------|--------------|------------|
| `WMethodEqOracle` | Formal verification, small systems | High | Low |
| `WpMethodEqOracle` | Optimized systematic testing | High | Medium |
| `RandomWalkEqOracle` | General purpose, scalable | Medium | High |
| `StatePrefixEqOracle` | State space exploration | Medium | High |
| `RandomWordEqOracle` | Simple random testing | Low | Very High |

Sources: [aalpy/oracles/WMethodEqOracle.py:8-144](), [aalpy/oracles/WpMethodEqOracle.py:66-167](), [aalpy/oracles/StatePrefixEqOracle.py:7-84]()

## Input and Output Alphabets

**Alphabets** define the vocabulary for system interaction. The input alphabet specifies valid inputs, while the output alphabet (implicit or explicit) defines possible system responses.

### Alphabet Types in Practice

```python
# Simple discrete alphabets
input_alphabet = [0, 1]                    # Binary inputs
input_alphabet = ['a', 'b', 'c']          # Character inputs  
input_alphabet = ['connect', 'disconnect'] # Command inputs

# Complex structured inputs
from aalpy.SULs import FunctionDecorator
input_alphabet = [
    FunctionDecorator(mqtt.connect),
    FunctionDecorator(mqtt.subscribe, 'topic')
]
```

The alphabet size directly impacts learning complexity. Algorithms like L* have query complexity proportional to alphabet size, making alphabet design crucial for scalability.

Sources: [Examples.py:154-155](), [Examples.py:382](), [Examples.py:339-341]()

## Automaton Types Overview

AALpy supports learning multiple automaton types, each suited to different system characteristics:

### Deterministic Automata

- **DFA**: Accept/reject string classification
- **Mealy Machine**: Input-driven output generation  
- **Moore Machine**: State-based output generation

### Stochastic Automata  

- **MDP**: Probabilistic state transitions with outputs
- **SMM**: Stochastic Mealy machines with probabilistic I/O
- **Markov Chain**: State-based probabilistic evolution

### Non-Deterministic Automata

- **ONFSM**: Observable non-deterministic finite state machines
- **Abstracted ONFSM**: Non-determinism with output abstraction

### Pushdown Automata

- **VPA**: Visibly pushdown automata with stack operations
- **SEVPA**: Single-entry VPA variants

Each automaton type requires compatible learning algorithms and may have specific alphabet or oracle requirements.

Sources: [Examples.py:7](), [Examples.py:306-322](), [Examples.py:280-303]()

## Learning Algorithm Categories

AALpy provides two main learning paradigms with algorithm variants optimized for different automaton types and performance characteristics.

### Active vs Passive Learning

```mermaid
graph TB
    subgraph "Active Learning"
        ActiveAlg["Active Algorithms<br/>Query-driven learning"]
        LStar["run_Lstar<br/>Classic L* algorithm"]
        KV["run_KV<br/>Kearns-Vazirani variant"] 
        LSharp["run_Lsharp<br/>Classification tree based"]
        StochLStar["run_stochastic_Lstar<br/>Stochastic systems"]
        NonDetLStar["run_non_det_Lstar<br/>Non-deterministic systems"]
    end
    
    subgraph "Passive Learning"
        PassiveAlg["Passive Algorithms<br/>Data-driven learning"]
        RPNI["run_RPNI<br/>Regular positive-negative inference"]
        Alergia["run_Alergia<br/>Stochastic passive learning"]
        GSM["run_GSM<br/>Generalized state merging"]
        EDSM["run_EDSM<br/>Evidence-driven state merging"]
    end
    
    ActiveAlg --> LStar
    ActiveAlg --> KV
    ActiveAlg --> LSharp
    ActiveAlg --> StochLStar
    ActiveAlg --> NonDetLStar
    
    PassiveAlg --> RPNI
    PassiveAlg --> Alergia
    PassiveAlg --> GSM
    PassiveAlg --> EDSM
```

**Active learning** algorithms can pose queries to the system during learning, enabling precise hypothesis refinement. **Passive learning** algorithms work from pre-collected data samples, making them suitable when direct system interaction is expensive or impossible.

### Algorithm Selection Guidelines

| System Type | Recommended Algorithm | Key Benefits |
|-------------|----------------------|--------------|
| Deterministic reactive | `run_Lstar`, `run_KV` | Proven convergence, efficient |
| Large deterministic | `run_Lsharp` | Better scalability |
| Stochastic | `run_stochastic_Lstar` | Handles probabilistic behavior |
| Non-deterministic | `run_non_det_Lstar` | Multiple output support |
| From sample data | `run_RPNI`, `run_Alergia` | No system access required |

Sources: [Examples.py:19](), [Examples.py:42-43](), [Examples.py:65-66](), [Examples.py:319-320](), [Examples.py:845-857]()

## Putting It All Together

The typical AALpy workflow connects these concepts in a structured learning setup:

```mermaid
graph LR
    subgraph "Learning Setup"
        System["Target System<br/>(Black Box)"]
        SULImpl["SUL Implementation<br/>AutomatonSUL, CustomSUL"]
        Alphabet["Input Alphabet<br/>['a', 'b', 'c']"]
        Oracle["Equivalence Oracle<br/>RandomWalkEqOracle"]
        Algorithm["Learning Algorithm<br/>run_Lstar"]
        Hypothesis["Learned Model<br/>Automaton"]
    end
    
    System --> SULImpl
    SULImpl --> Algorithm
    Alphabet --> Algorithm
    Alphabet --> Oracle
    Oracle --> Algorithm
    Algorithm --> Hypothesis
    
    Algorithm -.->|"Membership Queries"| SULImpl
    Oracle -.->|"Equivalence Queries"| SULImpl
    Oracle -.->|"Counterexamples"| Algorithm
```

This architecture enables AALpy to learn diverse system types while maintaining clean separation of concerns between system interaction, hypothesis testing, and model construction.

Sources: [Examples.py:10-22](), [Examples.py:35-46](), [aalpy/utils/HelperFunctions.py:88-112]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/SULs/AutomataSUL.py](aalpy/SULs/AutomataSUL.py)
- [aalpy/automata/Dfa.py](aalpy/automata/Dfa.py)
- [aalpy/automata/MarkovChain.py](aalpy/automata/MarkovChain.py)
- [aalpy/automata/MealyMachine.py](aalpy/automata/MealyMachine.py)
- [aalpy/automata/MooreMachine.py](aalpy/automata/MooreMachine.py)
- [aalpy/automata/Onfsm.py](aalpy/automata/Onfsm.py)
- [aalpy/automata/__init__.py](aalpy/automata/__init__.py)
- [aalpy/base/Automaton.py](aalpy/base/Automaton.py)
- [aalpy/utils/BenchmarkSULs.py](aalpy/utils/BenchmarkSULs.py)
- [aalpy/utils/FileHandler.py](aalpy/utils/FileHandler.py)

</details>



## Purpose and Scope

This document describes AALpy's foundational architecture, focusing on the core abstractions, class hierarchies, and design patterns that enable the library's extensibility and modularity. The architecture supports multiple automaton types, learning algorithms, and target system interfaces through a well-defined set of base classes and abstractions.

For specific automaton type implementations, see [Automaton Types Reference](#5). For learning algorithm implementations, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For system integration patterns, see [System Under Learning Interface](#2.2).

## Foundational Class Hierarchy

AALpy's architecture is built on a hierarchical class system with generic programming support that enables type-safe implementation of diverse automaton models.

### Core Base Classes

The foundation consists of two primary abstract base classes defined in [aalpy/base/Automaton.py:8-174]():

```mermaid
graph TD
    AutomatonState["AutomatonState<br/>Abstract base for all states"]
    Automaton["Automaton[AutomatonStateType]<br/>Abstract base for all automata"]
    DeterministicAutomaton["DeterministicAutomaton[AutomatonStateType]<br/>Extended capabilities for deterministic models"]
    
    AutomatonState --> Automaton
    Automaton --> DeterministicAutomaton
```

**AutomatonState Base Class**

[aalpy/base/Automaton.py:8-42]() defines `AutomatonState` as the foundation for all state implementations:

| Property | Purpose | Type |
|----------|---------|------|
| `state_id` | Unique identifier for visualization and reference | `Any` |
| `transitions` | State-specific transition mapping | Defined in subclasses |
| `prefix` | Shortest path from initial state | `list` or `None` |

Key methods include `get_diff_state_transitions()` and `get_same_state_transitions()` for analyzing state connectivity patterns.

**Automaton Base Class**

[aalpy/base/Automaton.py:50-174]() defines `Automaton` as a generic container with core automaton operations:

| Property | Purpose | Type |
|----------|---------|------|
| `initial_state` | Entry point for execution | `AutomatonStateType` |
| `states` | Complete state collection | `List[AutomatonStateType]` |
| `current_state` | Runtime execution state | `AutomatonStateType` |
| `characterization_set` | Distinguishing sequences | `list` |

The abstract `step()` method [aalpy/base/Automaton.py:78-92]() defines the core execution interface that all concrete automata must implement.

**DeterministicAutomaton Extensions**

[aalpy/base/Automaton.py:176-451]() extends the base with deterministic-specific capabilities:

- Path finding with `get_shortest_path()` [aalpy/base/Automaton.py:182-229]()
- Connectivity analysis with `is_strongly_connected()` [aalpy/base/Automaton.py:231-247]()
- State distinguishability with `find_distinguishing_seq()` [aalpy/base/Automaton.py:265-295]()
- Characterization set computation [aalpy/base/Automaton.py:318-406]()
- Minimization support [aalpy/base/Automaton.py:433-447]()

Sources: [aalpy/base/Automaton.py:1-451]()

### Generic Type System

The architecture uses TypeVars to ensure type safety across different automaton implementations:

```mermaid
graph LR
    AutomatonStateType["AutomatonStateType<br/>Bound to AutomatonState"]
    InputType["InputType<br/>Input alphabet element type"]
    OutputType["OutputType<br/>Output value type"]
    
    AutomatonStateType -.-> |"Generic[AutomatonStateType]"| Automaton
    InputType -.-> |"Generic[InputType]"| States
    OutputType -.-> |"Generic[OutputType]"| States
```

Sources: [aalpy/base/Automaton.py:44-48]()

## Concrete Automaton Type Implementations

The base classes are specialized into concrete automaton types, each implementing domain-specific semantics while maintaining architectural consistency.

### Deterministic Automaton Family

```mermaid
graph TD
    DeterministicAutomaton["DeterministicAutomaton"]
    Dfa["Dfa<br/>Accepts/rejects strings"]
    MealyMachine["MealyMachine<br/>Input-dependent outputs"]
    MooreMachine["MooreMachine<br/>State-dependent outputs"]
    
    DfaState["DfaState<br/>is_accepting: bool"]
    MealyState["MealyState<br/>output_fun: Dict"]
    MooreState["MooreState<br/>output: OutputType"]
    
    DeterministicAutomaton --> Dfa
    DeterministicAutomaton --> MealyMachine
    DeterministicAutomaton --> MooreMachine
    
    DfaState -.-> Dfa
    MealyState -.-> MealyMachine
    MooreState -.-> MooreMachine
```

**DFA Implementation**

[aalpy/automata/Dfa.py:21-113]() implements deterministic finite automata with acceptance semantics:
- `DfaState.is_accepting` determines string acceptance [aalpy/automata/Dfa.py:12-19]()
- `step()` returns current state's acceptance value [aalpy/automata/Dfa.py:29-41]()

**Mealy Machine Implementation**

[aalpy/automata/MealyMachine.py:18-95]() implements input-dependent output semantics:
- `MealyState.output_fun` maps inputs to outputs [aalpy/automata/MealyMachine.py:12-15]()
- `step()` produces output before state transition [aalpy/automata/MealyMachine.py:23-37]()

**Moore Machine Implementation**

[aalpy/automata/MooreMachine.py:18-108]() implements state-dependent output semantics:
- `MooreState.output` defines state-intrinsic output [aalpy/automata/MooreMachine.py:12-15]()
- `step()` produces output of reached state [aalpy/automata/MooreMachine.py:23-38]()

Sources: [aalpy/automata/Dfa.py:1-113](), [aalpy/automata/MealyMachine.py:1-95](), [aalpy/automata/MooreMachine.py:1-108]()

### Non-Deterministic and Stochastic Extensions

```mermaid
graph TD
    Automaton["Automaton"]
    Onfsm["Onfsm<br/>Observable non-determinism"]
    MarkovChain["MarkovChain<br/>Probabilistic transitions"]
    
    OnfsmState["OnfsmState<br/>transitions: Dict[Input, List[Tuple]]"]
    McState["McState<br/>transitions: List[Tuple[State, float]]"]
    
    Automaton --> Onfsm
    Automaton --> MarkovChain
    
    OnfsmState -.-> Onfsm
    McState -.-> MarkovChain
```

**ONFSM Implementation**

[aalpy/automata/Onfsm.py:47-109]() supports observable non-deterministic execution:
- `OnfsmState.transitions` maps inputs to lists of `(output, next_state)` tuples [aalpy/automata/Onfsm.py:9-15]()
- `step()` randomly selects from available transitions [aalpy/automata/Onfsm.py:54-69]()

**Markov Chain Implementation**

[aalpy/automata/MarkovChain.py:16-71]() implements probabilistic state transitions:
- `McState.transitions` contains `(next_state, probability)` pairs [aalpy/automata/MarkovChain.py:8-13]()
- `step()` uses weighted random selection [aalpy/automata/MarkovChain.py:25-46]()

Sources: [aalpy/automata/Onfsm.py:1-109](), [aalpy/automata/MarkovChain.py:1-71]()

## System Under Learning (SUL) Abstraction

The SUL interface decouples learning algorithms from target system implementations, enabling algorithm reuse across different domains.

### Core SUL Interface

```mermaid
graph LR
    SUL["SUL Interface<br/>Abstract system interface"]
    AutomatonSUL["AutomatonSUL<br/>Wraps automaton instances"]
    CustomSUL["Custom SUL<br/>Domain-specific implementations"]
    
    LearningAlgorithm["Learning Algorithm"] 
    
    SUL --> AutomatonSUL
    SUL --> CustomSUL
    LearningAlgorithm --> SUL
    
    AutomatonSUL --> |"wraps"| AutomatonInstance["Automaton Instance"]
```

**AutomatonSUL Implementation**

[aalpy/SULs/AutomataSUL.py:5-20]() provides a universal adapter for automaton instances:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `pre()` | Reset to initial state | `automaton.reset_to_initial()` |
| `step()` | Execute single input | `automaton.step(letter)` |
| `post()` | Cleanup operations | No-op |

The type aliases [aalpy/SULs/AutomataSUL.py:20]() demonstrate the uniform interface across automaton types:
`MealySUL = OnfsmSUL = StochasticMealySUL = DfaSUL = MooreSUL = MdpSUL = McSUL = SevpaSUL = AutomatonSUL`

Sources: [aalpy/SULs/AutomataSUL.py:1-21]()

## Architectural Design Patterns

### Template Method Pattern

The base `Automaton` class implements common operations while delegating automaton-specific behavior to subclasses:

```mermaid
graph TD
    BaseMethod["Base Automaton Methods"]
    AbstractStep["step() - Abstract"]
    ConcreteImplementation["Concrete Automaton"]
    
    BaseMethod --> |"calls"| AbstractStep
    BaseMethod --> |"provides"| CommonOperations["Common Operations<br/>execute_sequence()<br/>get_input_alphabet()<br/>is_input_complete()"]
    AbstractStep --> |"implemented by"| ConcreteImplementation
```

For example, `execute_sequence()` [aalpy/base/Automaton.py:145-150]() uses the abstract `step()` method to implement sequence execution uniformly across all automaton types.

### Factory Method Pattern

State setup methods enable programmatic automaton construction with validation:

```mermaid
graph LR
    StateSetup["State Setup Dict<br/>Declarative specification"]
    FromStateSetup["from_state_setup()<br/>Factory method"]
    ValidatedAutomaton["Validated Automaton<br/>With computed prefixes"]
    
    StateSetup --> FromStateSetup
    FromStateSetup --> ValidatedAutomaton
```

Each automaton type implements `from_state_setup()` with type-specific validation and initialization, as shown in [aalpy/automata/Dfa.py:72-113]().

### Serialization Support

The architecture provides consistent serialization through `to_state_setup()` and `from_state_setup()` pairs, with pickle support via `__reduce__()` [aalpy/base/Automaton.py:172-173]().

Sources: [aalpy/base/Automaton.py:145-173](), [aalpy/automata/Dfa.py:72-113]()

## File I/O and Visualization Integration

The architecture integrates with external tools through standardized file formats and visualization capabilities.

### File Handler Integration

[aalpy/utils/FileHandler.py:12-15]() defines the type registry linking automaton classes to file format identifiers:

```python
automaton_types = {Dfa: 'dfa', MealyMachine: 'mealy', MooreMachine: 'moore', 
                   Mdp: 'mdp', StochasticMealyMachine: 'smm', Onfsm: 'onfsm', 
                   NDMooreMachine: 'ndmoore', MarkovChain: 'mc', 
                   Sevpa: 'sevpa', Vpa: 'vpa'}
```

The `save_automaton_to_file()` function [aalpy/utils/FileHandler.py:157-220]() uses this registry for format-specific serialization, while `visualize_automaton()` [aalpy/utils/FileHandler.py:129-154]() provides graphical output.

### Built-in Methods

Base automaton classes provide convenience methods for common operations:
- `save()` [aalpy/base/Automaton.py:152-154]() for file output
- `visualize()` [aalpy/base/Automaton.py:156-158]() for graphical representation
- `__str__()` [aalpy/base/Automaton.py:129-134]() for string representation

Sources: [aalpy/utils/FileHandler.py:12-220](), [aalpy/base/Automaton.py:129-158]()

## Package Organization and Module Structure

The architecture follows a clear separation of concerns across the package structure:

| Package/Module | Purpose | Key Components |
|----------------|---------|----------------|
| `aalpy.base` | Foundation abstractions | `Automaton`, `AutomatonState`, `SUL` |
| `aalpy.automata` | Concrete automaton types | `Dfa`, `MealyMachine`, `MooreMachine`, etc. |
| `aalpy.SULs` | System interfaces | `AutomatonSUL`, domain-specific SULs |
| `aalpy.utils` | Support utilities | File I/O, visualization, helpers |
| `aalpy.learning_algs` | Learning algorithms | Active and passive learning implementations |

The `__init__.py` files [aalpy/automata/__init__.py:1-11]() provide clean public APIs by exposing both state and automaton classes for each type, enabling import patterns like:

```python
from aalpy.automata import Dfa, DfaState
from aalpy.automata import MealyMachine, MealyState
```

Sources: [aalpy/automata/__init__.py:1-11]()

This architecture provides a robust foundation for extending AALpy with new automaton types, learning algorithms, and system interfaces while maintaining type safety and consistent behavior across the library.

---

# Page: Automaton Base Classes

# Automaton Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/Dfa.py](aalpy/automata/Dfa.py)
- [aalpy/automata/MarkovChain.py](aalpy/automata/MarkovChain.py)
- [aalpy/automata/MealyMachine.py](aalpy/automata/MealyMachine.py)
- [aalpy/automata/MooreMachine.py](aalpy/automata/MooreMachine.py)
- [aalpy/automata/Onfsm.py](aalpy/automata/Onfsm.py)
- [aalpy/base/Automaton.py](aalpy/base/Automaton.py)

</details>



This page documents the foundational base classes that provide the common structure and functionality for all automaton types in AALpy. These classes define the essential interfaces and shared methods that enable consistent behavior across deterministic, stochastic, and non-deterministic automaton implementations.

For specific automaton type implementations, see [Deterministic Automata](#5.1), [Stochastic Automata](#5.2), and [Non-Deterministic Automata](#5.4). For information about learning algorithms that operate on these automata, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4).

## Base Class Hierarchy

The AALpy automaton base classes use a generic type system to ensure type safety while providing shared functionality. The hierarchy consists of abstract base classes that define common interfaces and concrete implementations that extend these bases.

```mermaid
classDiagram
    class AutomatonState {
        <<abstract>>
        +state_id: Any
        +transitions: Dict
        +prefix: List
        +get_diff_state_transitions() List
        +get_same_state_transitions() List
    }
    
    class Automaton {
        <<abstract>>
        +initial_state: AutomatonStateType
        +states: List[AutomatonStateType]
        +current_state: AutomatonStateType
        +characterization_set: List
        +step(letter)* Any
        +reset_to_initial()
        +get_input_alphabet() List
        +is_input_complete() bool
        +execute_sequence() List
        +from_state_setup()* Automaton
        +to_state_setup()* Dict
    }
    
    class DeterministicAutomaton {
        <<abstract>>
        +get_shortest_path() Tuple
        +is_strongly_connected() bool
        +compute_characterization_set() List
        +find_distinguishing_seq() List
        +compute_output_seq() List
        +is_minimal() bool
        +minimize()
    }
    
    class DfaState {
        +is_accepting: bool
        +transitions: Dict[InputType, DfaState]
        +output: bool
    }
    
    class MealyState {
        +transitions: Dict[InputType, MealyState]
        +output_fun: Dict[InputType, OutputType]
    }
    
    class MooreState {
        +output: OutputType
        +transitions: Dict[InputType, MooreState]
    }
    
    class McState {
        +output: OutputType
        +transitions: List[Tuple[McState, float]]
    }
    
    class OnfsmState {
        +transitions: Dict[InputType, List[Tuple[OutputType, OnfsmState]]]
        +add_transition()
        +get_transition()
    }
    
    AutomatonState <|-- DfaState
    AutomatonState <|-- MealyState
    AutomatonState <|-- MooreState
    AutomatonState <|-- McState
    AutomatonState <|-- OnfsmState
    
    Automaton <|-- DeterministicAutomaton
    Automaton <|-- MarkovChain
    Automaton <|-- Onfsm
    
    DeterministicAutomaton <|-- Dfa
    DeterministicAutomaton <|-- MealyMachine
    DeterministicAutomaton <|-- MooreMachine
    
    Automaton --> AutomatonState : "contains"
    DeterministicAutomaton --> AutomatonState : "contains"
```

**Sources:** [aalpy/base/Automaton.py:8-174](), [aalpy/automata/Dfa.py:7-21](), [aalpy/automata/MealyMachine.py:7-18](), [aalpy/automata/MooreMachine.py:7-18](), [aalpy/automata/MarkovChain.py:8-16](), [aalpy/automata/Onfsm.py:9-47]()

## AutomatonState Base Class

The `AutomatonState` class serves as the abstract base for all automaton state implementations. Each state maintains its identity, transition structure, and position within the automaton.

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `state_id` | Any | Unique identifier for graphical representation |
| `transitions` | Dict | Maps inputs to target states (structure varies by automaton type) |
| `prefix` | List | Input sequence from initial state to this state |

### Transition Analysis Methods

The base class provides utility methods for analyzing state transitions:

- `get_diff_state_transitions()` - Returns transitions leading to different states
- `get_same_state_transitions()` - Returns self-loop transitions

```mermaid
graph LR
    subgraph "AutomatonState Methods"
        STATE["AutomatonState"] --> DIFF["get_diff_state_transitions()"]
        STATE --> SAME["get_same_state_transitions()"]
        STATE --> TRANS["transitions: Dict"]
    end
    
    subgraph "State Implementations"
        DFASTATE["DfaState<br/>transitions: Dict[Input, DfaState]"]
        MEALYSTATE["MealyState<br/>transitions: Dict[Input, MealyState]<br/>output_fun: Dict[Input, Output]"]
        MOORESTATE["MooreState<br/>output: OutputType<br/>transitions: Dict[Input, MooreState]"]
        MCSTATE["McState<br/>transitions: List[Tuple[State, float]]"]
        ONFSMSTATE["OnfsmState<br/>transitions: Dict[Input, List[Tuple[Output, State]]]"]
    end
    
    STATE --> DFASTATE
    STATE --> MEALYSTATE
    STATE --> MOORESTATE
    STATE --> MCSTATE
    STATE --> ONFSMSTATE
```

**Sources:** [aalpy/base/Automaton.py:8-43]()

## Automaton Base Class

The `Automaton` class provides the fundamental interface and shared functionality for all automaton types. It uses generic typing to maintain type safety across different state implementations.

### Generic Type System

The class is defined as `Automaton[AutomatonStateType]` where `AutomatonStateType` is bound to `AutomatonState`. This ensures type safety while allowing different automaton implementations to use their specific state types.

```python
# Type definitions from the base class
AutomatonStateType = TypeVar("AutomatonStateType", bound=AutomatonState)
OutputType = TypeVar("OutputType")
InputType = TypeVar("InputType")

class Automaton(ABC, Generic[AutomatonStateType]):
```

### Core Interface Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `step(letter)` | OutputType | Execute single input (abstract method) |
| `reset_to_initial()` | None | Return automaton to initial state |
| `get_input_alphabet()` | List | Extract input alphabet from transitions |
| `is_input_complete()` | bool | Check if all states have complete transitions |
| `execute_sequence(origin_state, seq)` | List | Execute input sequence from given state |

### Serialization Interface

All automaton implementations must provide serialization methods:

- `from_state_setup(state_setup: dict) -> Automaton` - Static constructor from dictionary representation
- `to_state_setup() -> dict` - Export automaton structure to dictionary

### Utility Methods

The base class includes convenience methods for common operations:

- `save(file_path, file_type)` - Save automaton to file
- `visualize(path, file_type)` - Generate visual representation  
- `copy()` - Create deep copy using serialization methods
- `make_input_complete(missing_transition_go_to)` - Add missing transitions

**Sources:** [aalpy/base/Automaton.py:50-174]()

## DeterministicAutomaton Class

The `DeterministicAutomaton` class extends the base `Automaton` class with methods specific to deterministic behavior, including path finding, minimization, and characterization set computation.

### Path Finding and Connectivity

```mermaid
flowchart TD
    START["get_shortest_path(origin, target)"] --> BFS["Breadth-First Search"]
    BFS --> FOUND["Path Found"] --> RETURN_PATH["Return tuple of inputs"]
    BFS --> NOT_FOUND["Target Unreachable"] --> RETURN_NONE["Return None"]
    
    STRONG["is_strongly_connected()"] --> CHECK_ALL["Check all state pairs"]
    CHECK_ALL --> ALL_REACHABLE["All pairs reachable"] --> TRUE["Return True"]
    CHECK_ALL --> SOME_UNREACHABLE["Some pairs unreachable"] --> FALSE["Return False"]
```

### Characterization Set Computation

The `compute_characterization_set()` method implements the algorithm from Arthur Gill's "Introduction to the Theory of Finite State Machines" to find sequences that distinguish all states in a minimal automaton.

**Key Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `char_set_init` | List | Initial sequences to include |
| `online_suffix_closure` | bool | Maintain suffix closure during computation |
| `split_all_blocks` | bool | Apply sequences to all state blocks vs. targeted blocks |
| `return_same_states` | bool | Return non-distinguishable state pair instead of set |

### State Distinguishing and Minimization

The class provides methods for automaton analysis and optimization:

- `find_distinguishing_seq(state1, state2, alphabet)` - Find sequence distinguishing two states
- `compute_output_seq(state, sequence)` - Compute output response from given state
- `is_minimal()` - Check if automaton is in minimal form
- `minimize()` - Reduce automaton to minimal form by merging equivalent states

**Sources:** [aalpy/base/Automaton.py:176-451]()

## State Type Patterns

Different automaton types implement distinct patterns for representing transitions and outputs within their state classes.

### Transition Structure Patterns

```mermaid
graph TB
    subgraph "Deterministic Pattern"
        DET_IN["Input"] --> DET_STATE["Single Target State"]
        DET_STATE --> DET_OUT["Deterministic Output"]
    end
    
    subgraph "Stochastic Pattern"
        STOCH_IN["Input"] --> STOCH_DIST["Probability Distribution"]
        STOCH_DIST --> STOCH_STATES["Multiple Target States"]
        STOCH_STATES --> STOCH_OUT["Probabilistic Output"]
    end
    
    subgraph "Non-Deterministic Pattern"
        NONDET_IN["Input"] --> NONDET_SET["Set of (Output, State) Pairs"]
        NONDET_SET --> NONDET_CHOICE["Choice Selection"]
        NONDET_CHOICE --> NONDET_OUT["Chosen Output"]
    end
```

### Output Generation Patterns

| Automaton Type | Output Pattern | Implementation |
|----------------|----------------|----------------|
| DFA | State-based acceptance | `DfaState.is_accepting` |
| Moore Machine | State-based output | `MooreState.output` |
| Mealy Machine | Transition-based output | `MealyState.output_fun[input]` |
| Markov Chain | State-based with probability | `McState.output` with probabilistic transitions |
| ONFSM | Transition-based with choice | Multiple `(output, state)` per input |

**Sources:** [aalpy/automata/Dfa.py:12-19](), [aalpy/automata/MooreMachine.py:12-15](), [aalpy/automata/MealyMachine.py:12-15](), [aalpy/automata/MarkovChain.py:9-13](), [aalpy/automata/Onfsm.py:11-15]()

## Integration with Learning Algorithms

The base classes provide standardized interfaces that learning algorithms use to construct and manipulate automata. The `from_state_setup()` and `to_state_setup()` methods enable seamless conversion between learning algorithm internal representations and automaton objects.

### Learning Algorithm Integration Points

```mermaid
sequenceDiagram
    participant LA as "Learning Algorithm"
    participant BC as "Base Classes"
    participant AS as "Automaton State"
    participant AUTO as "Concrete Automaton"
    
    LA->>BC: Create states using state_setup
    BC->>AS: Instantiate state objects
    AS->>AUTO: Build transition structure
    AUTO->>BC: Register in automaton
    BC->>LA: Return constructed automaton
    
    LA->>AUTO: Execute step(input)
    AUTO->>AS: Follow transition
    AS->>AUTO: Return output
    AUTO->>LA: Provide response
    
    LA->>BC: Serialize to state_setup
    BC->>AS: Extract state information
    AS->>BC: Provide transitions and outputs
    BC->>LA: Return dictionary representation
```

**Sources:** [aalpy/base/Automaton.py:161-174](), [aalpy/automata/Dfa.py:72-113](), [aalpy/automata/MooreMachine.py:68-108](), [aalpy/automata/MealyMachine.py:51-95]()

---

# Page: System Under Learning Interface

# System Under Learning Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/SULs/AutomataSUL.py](aalpy/SULs/AutomataSUL.py)
- [aalpy/automata/__init__.py](aalpy/automata/__init__.py)
- [aalpy/utils/BenchmarkSULs.py](aalpy/utils/BenchmarkSULs.py)
- [aalpy/utils/FileHandler.py](aalpy/utils/FileHandler.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



The System Under Learning (SUL) interface is AALpy's abstraction for interacting with black-box systems during automata learning. It provides a standardized contract for querying systems and observing their outputs, enabling learning algorithms to work uniformly across different system types. This document covers the SUL interface design, built-in implementations, and patterns for creating custom SULs.

For information about learning algorithms that use SULs, see [Active Learning Algorithms](#3). For equivalence testing strategies that verify learned models against SULs, see [Equivalence Oracles](#2.3).

## Core SUL Interface

The SUL interface defines a three-phase execution model for interacting with systems under learning:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> pre
    pre --> step
    step --> step : "step(input)"
    step --> post
    post --> [*]
    
    state pre {
        [*] --> "System Reset"
        "System Reset" --> "Initial State"
    }
    
    state step {
        [*] --> "Process Input"
        "Process Input" --> "Generate Output"
        "Generate Output" --> "Update State"
    }
    
    state post {
        [*] --> "Cleanup"
        "Cleanup" --> "Release Resources"
    }
```

**SUL Execution Lifecycle**

The base SUL contract requires three methods:

| Method | Purpose | When Called |
|--------|---------|-------------|
| `pre()` | System initialization and reset | Before each query sequence |
| `step(letter)` | Process single input, return output | For each input in sequence |
| `post()` | Cleanup and resource management | After each query sequence |

Sources: [aalpy/base/__init__.py](), [Examples.py:121-149]()

## Built-in SUL Implementations

### AutomatonSUL

`AutomatonSUL` wraps existing automaton instances to serve as SULs, enabling learning algorithms to query known automata for testing and validation purposes.

```mermaid
classDiagram
    class SUL {
        <<abstract>>
        +pre()
        +step(letter)
        +post()
        +query(sequence)
    }
    
    class AutomatonSUL {
        -Automaton automaton
        +AutomatonSUL(automaton)
        +pre()
        +step(letter)
        +post()
    }
    
    class Automaton {
        +reset_to_initial()
        +step(letter)
    }
    
    SUL <|-- AutomatonSUL
    AutomatonSUL --> Automaton : wraps
    
    note for AutomatonSUL : "Used for testing and validation\nwith known automata"
```

**AutomatonSUL Class Structure**

The implementation delegates to the wrapped automaton:

- `pre()` calls `automaton.reset_to_initial()`
- `step(letter)` calls `automaton.step(letter)`
- `post()` performs no operation

Sources: [aalpy/SULs/AutomataSUL.py:1-21]()

### Specialized Automaton SULs

AALpy provides type-specific aliases for different automaton types:

| SUL Type | Target Automaton | Usage |
|----------|------------------|--------|
| `DfaSUL` | Deterministic Finite Automaton | Boolean acceptance queries |
| `MealySUL` | Mealy Machine | Input/output sequence queries |
| `MooreSUL` | Moore Machine | State-based output queries |
| `MdpSUL` | Markov Decision Process | Stochastic transition queries |
| `OnfsmSUL` | Observable Nondeterministic FSM | Multi-output queries |

Sources: [aalpy/SULs/AutomataSUL.py:20](), [Examples.py:177-178]()

## Custom SUL Implementations

### Simple Custom SULs

Custom SULs implement domain-specific logic by extending the base SUL class:

```mermaid
graph TD
    subgraph "Custom SUL Examples"
        A["TomitaSUL"] --> B["Grammar Recognition"]
        C["RegexSUL"] --> D["Pattern Matching"] 
        E["DateSUL"] --> F["Date Validation"]
        G["PyClassSUL"] --> H["Python Object Wrapping"]
    end
    
    subgraph "Implementation Pattern"
        I["class CustomSUL(SUL)"] --> J["__init__(parameters)"]
        J --> K["pre(): reset state"]
        K --> L["step(input): process & return"]
        L --> M["post(): cleanup"]
    end
    
    A -.-> I
    C -.-> I
    E -.-> I
    G -.-> I
```

**Custom SUL Implementation Patterns**

Sources: [Examples.py:83-90](), [Examples.py:100-112](), [Examples.py:121-149]()

### Advanced SUL Patterns

#### State Management SUL

The `DateSUL` example demonstrates stateful SUL implementation:

```mermaid
sequenceDiagram
    participant LA as "Learning Algorithm"
    participant DS as "DateSUL"
    participant DV as "DateValidator"
    
    LA->>DS: pre()
    DS->>DS: self.string = ""
    
    loop Input Sequence
        LA->>DS: step('1')
        DS->>DS: self.string += '1'
        DS->>DV: is_date_accepted(self.string)
        DV-->>DS: False/True
        DS-->>LA: output
    end
    
    LA->>DS: post()
    DS->>DS: cleanup (no-op)
```

**DateSUL State Management Flow**

Sources: [Examples.py:121-149]()

#### Multi-Component SUL

The `Multi_Client_MQTT_Mapper` demonstrates complex SUL patterns with internal state tracking:

```mermaid
graph TB
    subgraph "Multi_Client_MQTT_Mapper Architecture"
        A["Multi_Client_MQTT_Mapper"] --> B["AutomatonSUL"]
        A --> C["connected_clients: set"]
        A --> D["subscribed_clients: set"] 
        A --> E["clients: tuple"]
        
        B --> F["five_clients_mqtt_mealy"]
        
        A --> G["Abstract Input"]
        G --> H["Random Client Selection"]
        H --> I["Concrete Input Generation"]
        I --> B
        B --> J["Concrete Output"]
        J --> K["Abstract Output Mapping"]
        K --> L["State Update Logic"]
    end
```

**Multi-Client MQTT SUL Architecture**

Sources: [Examples.py:432-516]()

## SUL Integration Patterns

### Learning Algorithm Integration

SULs integrate with learning algorithms through standardized query interfaces:

```mermaid
graph LR
    subgraph "Learning Algorithm"
        A["run_Lstar"] --> B["Observation Table"]
        C["run_KV"] --> D["Classification Tree"]
        E["run_stochastic_Lstar"] --> F["Stochastic Table"]
    end
    
    subgraph "SUL Interface"
        G["sul.query(sequence)"] --> H["pre()"]
        H --> I["step() loop"]
        I --> J["post()"]
    end
    
    subgraph "Equivalence Oracle"
        K["RandomWalkEqOracle"] --> L["sul queries"]
        M["StatePrefixEqOracle"] --> N["sul queries"]
    end
    
    B --> G
    D --> G
    F --> G
    L --> G
    N --> G
```

**SUL Integration in Learning Process**

Sources: [Examples.py:13-21](), [Examples.py:42-43](), [Examples.py:319-320]()

### Function Decoration Pattern

The `PyClassSUL` enables learning Python object behavior through method decoration:

| Component | Role | Example |
|-----------|------|---------|
| `FunctionDecorator` | Wraps methods with parameters | `FunctionDecorator(mqtt.connect)` |
| `PyClassSUL` | Manages object lifecycle | Reset object state between queries |
| Input Alphabet | Decorated method calls | `[connect, disconnect, subscribe, ...]` |

Sources: [Examples.py:332-349]()

## SUL Query Optimization

### Caching and Performance

Learning algorithms can leverage SUL caching for improved performance:

```mermaid
graph TD
    subgraph "Query Processing"
        A["Learning Algorithm"] --> B["Query Request"]
        B --> C{"Cache Hit?"}
        C -->|Yes| D["Return Cached Result"]
        C -->|No| E["Execute SUL Query"]
        E --> F["Cache Result"]
        F --> G["Return Result"]
        D --> H["Continue Learning"]
        G --> H
    end
```

**SUL Query Caching Strategy**

The `cache_and_non_det_check` parameter in learning algorithms enables SUL query optimization and non-determinism detection.

Sources: [Examples.py:42-43](), [Examples.py:386-387]()

### Sampling and Non-Determinism

For non-deterministic systems, SULs support sampling strategies:

| Parameter | Purpose | Usage |
|-----------|---------|--------|
| `n_sampling` | Query repetitions for non-deterministic SULs | `run_non_det_Lstar(..., n_sampling=10)` |
| `reset_after_cex` | SUL reset policy after counterexamples | Oracle configuration |

Sources: [Examples.py:302](), [Examples.py:410]()

---

# Page: Equivalence Oracles

# Equivalence Oracles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/base/Oracle.py](aalpy/base/Oracle.py)
- [aalpy/oracles/BreadthFirstExplorationEqOracle.py](aalpy/oracles/BreadthFirstExplorationEqOracle.py)
- [aalpy/oracles/CacheBasedEqOracle.py](aalpy/oracles/CacheBasedEqOracle.py)
- [aalpy/oracles/RandomWalkEqOracle.py](aalpy/oracles/RandomWalkEqOracle.py)
- [aalpy/oracles/RandomWordEqOracle.py](aalpy/oracles/RandomWordEqOracle.py)
- [aalpy/oracles/StatePrefixEqOracle.py](aalpy/oracles/StatePrefixEqOracle.py)
- [aalpy/oracles/TransitionFocusOracle.py](aalpy/oracles/TransitionFocusOracle.py)
- [aalpy/oracles/UserInputEqOracle.py](aalpy/oracles/UserInputEqOracle.py)
- [aalpy/oracles/WMethodEqOracle.py](aalpy/oracles/WMethodEqOracle.py)
- [aalpy/oracles/WpMethodEqOracle.py](aalpy/oracles/WpMethodEqOracle.py)
- [aalpy/oracles/kWayStateCoverageEqOracle.py](aalpy/oracles/kWayStateCoverageEqOracle.py)
- [aalpy/oracles/kWayTransitionCoverageEqOracle.py](aalpy/oracles/kWayTransitionCoverageEqOracle.py)

</details>



Equivalence oracles are a fundamental component of AALpy's active learning framework responsible for finding counterexamples that expose differences between learned hypothesis automata and the actual System Under Learning (SUL). These oracles implement various testing strategies to systematically explore the hypothesis space and identify discrepancies that guide the learning process toward more accurate models.

For information about the System Under Learning interface that oracles test against, see [System Under Learning Interface](#2.2). For details about how counterexamples are processed within learning algorithms, see [Counterexample Processing Strategies](#7.1).

## Oracle Base Class and Interface

All equivalence oracles inherit from the abstract `Oracle` class, which defines the common interface and shared functionality.

```mermaid
graph TD
    subgraph "Oracle Base Class"
        Oracle["Oracle (Abstract)"]
        Oracle_init["__init__(alphabet, sul)"]
        Oracle_find["find_cex(hypothesis) -> counterexample"]
        Oracle_reset["reset_hyp_and_sul(hypothesis)"]
        Oracle_stats["num_queries, num_steps"]
    end
    
    Oracle --> Oracle_init
    Oracle --> Oracle_find
    Oracle --> Oracle_reset
    Oracle --> Oracle_stats
    
    Oracle_find -.-> |"returns"| CEX["Counterexample<br/>(input sequence)"]
    Oracle_find -.-> |"or"| NONE["None<br/>(no counterexample found)"]
```

The base `Oracle` class [aalpy/base/Oracle.py:6-52]() provides:

- **Abstract Interface**: The `find_cex()` method must be implemented by all concrete oracles
- **State Management**: The `reset_hyp_and_sul()` method ensures both hypothesis and SUL start from initial states
- **Query Tracking**: Maintains counters for `num_queries` and `num_steps` to measure oracle efficiency

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `find_cex(hypothesis)` | Find counterexample exposing difference between hypothesis and SUL | `tuple/list` or `None` |
| `reset_hyp_and_sul(hypothesis)` | Reset both systems to initial state and increment query counter | `None` |

**Sources:** [aalpy/base/Oracle.py:1-52]()

## Oracle Testing Strategies

AALpy implements multiple equivalence oracle strategies, each with different strengths and computational trade-offs:

```mermaid
graph TB
    subgraph "Systematic Testing Strategies"
        WMethod["W-Method<br/>WMethodEqOracle"]
        WpMethod["Wp-Method<br/>WpMethodEqOracle"]
        BFS["Breadth-First<br/>BreadthFirstExplorationEqOracle"]
    end
    
    subgraph "Random Testing Strategies"
        RandomWord["Random Words<br/>RandomWordEqOracle"]
        RandomWalk["Random Walks<br/>RandomWalkEqOracle"]
        RandomWMethod["Random W-Method<br/>RandomWMethodEqOracle"]
        RandomWpMethod["Random Wp-Method<br/>RandomWpMethodEqOracle"]
    end
    
    subgraph "Coverage-Based Strategies"
        StatePrefix["State Prefix<br/>StatePrefixEqOracle"]
        KWayState["K-Way State<br/>KWayStateCoverageEqOracle"]
        KWayTransition["K-Way Transition<br/>KWayTransitionCoverageEqOracle"]
        TransitionFocus["Transition Focus<br/>TransitionFocusOracle"]
    end
    
    subgraph "Specialized Strategies"
        CacheBased["Cache-Based<br/>CacheBasedEqOracle"]
        UserInput["Interactive<br/>UserInputEqOracle"]
    end
    
    subgraph "Core Concepts"
        ALPHABET["Input Alphabet"]
        SUL_INT["SUL Interface"]
        HYPOTHESIS["Hypothesis Automaton"]
    end
    
    %% All oracles use these core concepts
    WMethod -.-> ALPHABET
    WMethod -.-> SUL_INT
    WMethod -.-> HYPOTHESIS
    
    RandomWord -.-> ALPHABET
    RandomWord -.-> SUL_INT
    RandomWord -.-> HYPOTHESIS
    
    StatePrefix -.-> ALPHABET
    StatePrefix -.-> SUL_INT
    StatePrefix -.-> HYPOTHESIS
    
    CacheBased -.-> ALPHABET
    CacheBased -.-> SUL_INT
    CacheBased -.-> HYPOTHESIS
```

**Sources:** All oracle implementation files in [aalpy/oracles/]()

## Systematic Testing Oracles

### W-Method Oracle

The `WMethodEqOracle` implements the classical W-method for systematic conformance testing using characterization sets.

```mermaid
graph LR
    subgraph "W-Method Components"
        StateCovers["State Cover<br/>(paths to states)"]
        TransCovers["Transition Cover<br/>(state.prefix + input)"]
        CharSet["Characterization Set<br/>(distinguishing sequences)"]
        MiddlePart["Middle Part<br/>(depth-bounded sequences)"]
    end
    
    subgraph "Test Suite Generation"
        TestSuite["Test Suite =<br/>Transition Cover ×<br/>Middle Part ×<br/>Characterization Set"]
    end
    
    TransCovers --> TestSuite
    MiddlePart --> TestSuite  
    CharSet --> TestSuite
    
    TestSuite --> CEX["Counterexample<br/>Detection"]
```

The W-method oracle [aalpy/oracles/WMethodEqOracle.py:8-78]() constructs test cases using:
- **Transition Cover**: Ensures every transition is tested at least once
- **Middle Part**: Explores sequences up to `m + 1 - |states|` length where `m` is the maximum expected states
- **Characterization Set**: Uses distinguishing sequences to identify states

The `RandomWMethodEqOracle` [aalpy/oracles/WMethodEqOracle.py:81-144]() provides a randomized version that performs random walks from state prefixes followed by characterization set suffixes.

**Sources:** [aalpy/oracles/WMethodEqOracle.py:1-145]()

### Wp-Method Oracle

The `WpMethodEqOracle` implements the Wp-method, an optimization of the W-method that uses state-specific characterization sets.

The oracle operates in two phases [aalpy/oracles/WpMethodEqOracle.py:25-64]():
1. **First Phase**: State Cover × Middle × Global Characterization Set
2. **Second Phase**: (Transition Cover - State Cover) × Middle × State-Specific Characterization

The `RandomWpMethodEqOracle` [aalpy/oracles/WpMethodEqOracle.py:114-167]() implements the random Wp-method with geometric sampling for random word generation.

**Sources:** [aalpy/oracles/WpMethodEqOracle.py:1-168]()

## Random Testing Oracles

### Random Word Oracle

The `RandomWordEqOracle` generates test sequences of random length within specified bounds.

```mermaid
graph TD
    subgraph "Random Word Oracle Flow"
        START["Start Oracle"]
        GENLENGTH["Generate Random Length<br/>(min_walk_len to max_walk_len)"]
        GENWORD["Generate Random Word<br/>of Chosen Length"]
        COMPARE["Compare SUL vs Hypothesis<br/>Output for Each Step"]
        DECISION{"Outputs<br/>Match?"}
        CEX_FOUND["Return Counterexample"]
        CONTINUE["Continue to Next Word"]
        NO_CEX["No Counterexample Found"]
    end
    
    START --> GENLENGTH
    GENLENGTH --> GENWORD
    GENWORD --> COMPARE
    COMPARE --> DECISION
    DECISION -->|"No"| CEX_FOUND
    DECISION -->|"Yes"| CONTINUE
    CONTINUE --> GENLENGTH
    CONTINUE --> NO_CEX
```

Key parameters [aalpy/oracles/RandomWordEqOracle.py:15-31]():
- `num_walks`: Number of random sequences to test
- `min_walk_len` / `max_walk_len`: Bounds for sequence length
- `reset_after_cex`: Whether to reset walk counter after finding counterexample

The oracle supports different automaton types including deterministic, stochastic, and non-deterministic models [aalpy/oracles/RandomWordEqOracle.py:43-91]().

**Sources:** [aalpy/oracles/RandomWordEqOracle.py:1-96]()

### Random Walk Oracle

The `RandomWalkEqOracle` performs continuous random exploration with probabilistic resets.

Instead of fixed-length sequences, it uses a `reset_prob` parameter [aalpy/oracles/RandomWalkEqOracle.py:15-29]() to determine when to start new queries, allowing for variable-length exploration patterns.

**Sources:** [aalpy/oracles/RandomWalkEqOracle.py:1-89]()

## Coverage-Based Oracles

### State Prefix Oracle

The `StatePrefixEqOracle` ensures balanced exploration by starting random walks from every state in the hypothesis.

```mermaid
graph TD
    subgraph "State Prefix Oracle Strategy"
        STATES["Hypothesis States"]
        PREFIX["State Prefixes<br/>(access sequences)"]
        RANDWALK["Random Walk<br/>from Each State"]
        COVERAGE["walks_per_state<br/>Coverage Tracking"]
    end
    
    subgraph "Exploration Control"
        DEPTHFIRST["depth_first Parameter"]
        NEWEST["Explore Newest<br/>States First"]
        RANDOM["Random State<br/>Order"]
    end
    
    STATES --> PREFIX
    PREFIX --> RANDWALK
    COVERAGE --> RANDWALK
    
    DEPTHFIRST --> NEWEST
    DEPTHFIRST --> RANDOM
    NEWEST --> RANDWALK
    RANDOM --> RANDWALK
```

This oracle [aalpy/oracles/StatePrefixEqOracle.py:7-83]() prevents over-testing of initial states by ensuring each state serves as a starting point for exactly `walks_per_state` random explorations.

**Sources:** [aalpy/oracles/StatePrefixEqOracle.py:1-84]()

### K-Way Coverage Oracles

The `KWayTransitionCoverageEqOracle` focuses on covering k-way transitions (sequences of k consecutive transitions) using optimization techniques.

It implements a greedy set cover algorithm [aalpy/oracles/kWayTransitionCoverageEqOracle.py:72-95]() to find minimal test suites that achieve maximum k-way transition coverage.

The `KWayStateCoverageEqOracle` generates test cases for k-combinations or k-permutations of states [aalpy/oracles/kWayStateCoverageEqOracle.py:7-94]().

**Sources:** [aalpy/oracles/kWayTransitionCoverageEqOracle.py:1-166](), [aalpy/oracles/kWayStateCoverageEqOracle.py:1-95]()

## Specialized Oracles

### Interactive Oracle

The `UserInputEqOracle` provides an interactive interface for manual equivalence testing, useful for debugging and understanding learned models.

Available commands [aalpy/oracles/UserInputEqOracle.py:13-24]():
- `print alphabet`: Display input alphabet
- `current inputs`: Show inputs entered so far  
- `cex`: Return current input sequence as counterexample
- `end`: Indicate no counterexample exists
- `reset`: Reset to initial state

**Sources:** [aalpy/oracles/UserInputEqOracle.py:1-70]()

### Cache-Based Oracle

The `CacheBasedEqOracle` leverages cached execution traces from previous learning steps to guide test case selection [aalpy/oracles/CacheBasedEqOracle.py:7-98]().

**Sources:** [aalpy/oracles/CacheBasedEqOracle.py:1-98]()

## Oracle Selection Guidelines

| Oracle Type | Best For | Computational Cost | Thoroughness |
|-------------|----------|-------------------|--------------|
| `WMethodEqOracle` | Complete conformance testing | High | Very High |
| `RandomWordEqOracle` | General purpose, quick feedback | Low | Medium |
| `StatePrefixEqOracle` | Balanced exploration | Medium | High |
| `KWayTransitionCoverageEqOracle` | Transition coverage optimization | High | High |
| `UserInputEqOracle` | Debugging and model inspection | Manual | Variable |

**Deterministic Automata**: Most oracles work well, with W-method providing theoretical guarantees.

**Stochastic Automata**: Use `RandomWordEqOracle` or `RandomWalkEqOracle` which handle probabilistic outputs [aalpy/oracles/RandomWordEqOracle.py:59-89]().

**Non-Deterministic Automata**: Requires oracles that support non-deterministic step functions like `RandomWordEqOracle` [aalpy/oracles/RandomWordEqOracle.py:75-89]().

**Sources:** [aalpy/oracles/RandomWordEqOracle.py:43-46](), [aalpy/oracles/RandomWalkEqOracle.py:38-41]()

---

# Page: Active Learning Algorithms

# Active Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/learning_algs/deterministic/ClassificationTree.py](aalpy/learning_algs/deterministic/ClassificationTree.py)
- [aalpy/learning_algs/deterministic/KV.py](aalpy/learning_algs/deterministic/KV.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



This document covers AALpy's active learning algorithms, which learn automata models by actively querying a System Under Learning (SUL) and using equivalence oracles for hypothesis testing. Active learning algorithms iteratively construct and refine automata hypotheses through membership queries and counterexample analysis.

For passive learning from pre-collected data, see [Passive Learning Algorithms](#4). For details on equivalence oracles and testing strategies, see [Equivalence Oracles](#2.3). For automaton types that can be learned, see [Automaton Types Reference](#5).

## Overview of Active Learning Approach

Active learning algorithms in AALpy follow a common pattern: they maintain a hypothesis automaton, query the SUL to gather information, use equivalence oracles to test hypotheses, and process counterexamples to refine the model. The algorithms differ primarily in their internal data structures and counterexample processing strategies.

```mermaid
graph TD
    SUL["SUL (System Under Learning)"]
    ORACLE["Equivalence Oracle"]
    LEARNER["Active Learning Algorithm"]
    HYPOTHESIS["Current Hypothesis"]
    
    LEARNER --> |"Membership Queries"| SUL
    SUL --> |"Query Responses"| LEARNER
    LEARNER --> |"Hypothesis Testing"| ORACLE
    ORACLE --> |"Counterexample or Equivalence"| LEARNER
    LEARNER --> |"Updates"| HYPOTHESIS
    HYPOTHESIS --> |"If Counterexample Found"| LEARNER
```

**Sources:** [Examples.py:1-1185](), [aalpy/learning_algs/deterministic/KV.py:17-173]()

## Core Active Learning Entry Points

AALpy provides several active learning algorithms through standardized entry point functions. Each function follows the same interface pattern with input alphabet, SUL, equivalence oracle, and automaton type parameters.

| Algorithm Function | Purpose | Target Automaton Types | Key Features |
|-------------------|---------|----------------------|--------------|
| `run_Lstar` | Classical L* algorithm | DFA, Mealy, Moore | Observation table based |
| `run_KV` | Kearns-Vazirani algorithm | DFA, Mealy, Moore, VPA | Classification tree based |
| `run_Lsharp` | L# algorithm | DFA, Mealy, Moore | Advanced counterexample processing |
| `run_adaptive_Lsharp` | Adaptive L# | DFA, Mealy, Moore | Uses reference models for acceleration |
| `run_stochastic_Lstar` | Stochastic L* | MDP, SMM | Learns probabilistic models |
| `run_non_det_Lstar` | Non-deterministic L* | ONFSM | Handles non-deterministic behavior |
| `run_abstracted_ONFSM_Lstar` | Abstracted ONFSM L* | ONFSM | Learns abstracted non-deterministic models |

**Sources:** [Examples.py:25-46](), [Examples.py:72-90](), [Examples.py:168-184](), [Examples.py:280-303](), [Examples.py:306-322]()

## Algorithm Architecture

### Classification Tree Based Learning (KV and L# Family)

The KV and L# algorithms use classification trees as their core data structure for hypothesis construction and counterexample processing.

```mermaid
graph TB
    subgraph "KV Algorithm Components"
        KV_FUNC["run_KV"]
        CT["ClassificationTree"]
        CTNODE["CTNode (Abstract)"]
        INTERNAL["CTInternalNode"]
        LEAF["CTLeafNode"]
        
        KV_FUNC --> CT
        CT --> CTNODE
        CTNODE --> INTERNAL
        CTNODE --> LEAF
    end
    
    subgraph "Classification Tree Operations"
        SIFT["_sift()"]
        UPDATE_HYP["update_hypothesis()"]
        PROCESS_CEX["process_counterexample()"]
        INSERT_LEAF["_insert_new_leaf()"]
        
        CT --> SIFT
        CT --> UPDATE_HYP
        CT --> PROCESS_CEX
        CT --> INSERT_LEAF
    end
    
    subgraph "Counterexample Processing"
        RS["Rivest-Schapire"]
        LINEAR["Linear (fwd/bwd)"]
        EXPONENTIAL["Exponential (fwd/bwd)"]
        
        PROCESS_CEX --> RS
        PROCESS_CEX --> LINEAR
        PROCESS_CEX --> EXPONENTIAL
    end
```

**Sources:** [aalpy/learning_algs/deterministic/KV.py:17-173](), [aalpy/learning_algs/deterministic/ClassificationTree.py:62-464]()

### Key Data Structures

#### Classification Tree Components

The `ClassificationTree` class maintains the learning state through a tree structure:

- **`CTInternalNode`**: Contains distinguishing strings that differentiate between automaton states
- **`CTLeafNode`**: Represents access strings leading to specific automaton states  
- **`leaf_nodes`**: Dictionary mapping access strings to leaf nodes
- **`hypothesis_states`**: Dictionary mapping prefixes to automaton states

```mermaid
graph TD
    ROOT["Root CTInternalNode<br/>distinguishing_string"]
    
    subgraph "Tree Structure"
        INTERNAL1["CTInternalNode<br/>distinguishing_string"]
        INTERNAL2["CTInternalNode<br/>distinguishing_string"] 
        LEAF1["CTLeafNode<br/>access_string=()"]
        LEAF2["CTLeafNode<br/>access_string=cex"]
        LEAF3["CTLeafNode<br/>access_string"]
        LEAF4["CTLeafNode<br/>access_string"]
    end
    
    ROOT --> |"output1"| INTERNAL1
    ROOT --> |"output2"| LEAF1
    INTERNAL1 --> |"output3"| LEAF2
    INTERNAL1 --> |"output4"| INTERNAL2
    INTERNAL2 --> |"output5"| LEAF3
    INTERNAL2 --> |"output6"| LEAF4
```

**Sources:** [aalpy/learning_algs/deterministic/ClassificationTree.py:14-61](), [aalpy/learning_algs/deterministic/ClassificationTree.py:62-110]()

## Algorithm-Specific Features

### L* Family Algorithms

#### Classical L* (`run_Lstar`)
Uses observation tables to maintain hypotheses and supports various counterexample processing strategies.

```python
# Example usage from codebase
learned_dfa = run_Lstar(alphabet, sul, eq_oracle, automaton_type='dfa',
                       cache_and_non_det_check=True, cex_processing=None, print_level=3)
```

#### Kearns-Vazirani (`run_KV`) 
Implements classification tree-based learning with efficient counterexample processing.

```python
# Example usage from codebase  
learned_model = run_KV(input_alphabet, sul, eq_oracle, model_type)
```

#### L# (`run_Lsharp`)
Advanced algorithm with sophisticated counterexample processing and separation strategies.

```python
# Example usage from codebase
learned_mealy = run_Lsharp(input_alphabet, sul_mealy, eq_oracle, automaton_type='mealy', 
                          extension_rule="SepSeq", separation_rule="ADS", max_learning_rounds=50)
```

**Sources:** [Examples.py:25-46](), [Examples.py:48-69](), [Examples.py:168-184](), [aalpy/learning_algs/deterministic/KV.py:17-55]()

### Adaptive Learning (`run_adaptive_Lsharp`)

Uses reference models to accelerate learning by leveraging knowledge from previously learned similar systems.

```mermaid
graph LR
    REF1["Reference Model 1"]
    REF2["Reference Model 2"] 
    REF3["Reference Model 3"]
    TARGET["Target SUL"]
    ADAPTIVE["run_adaptive_Lsharp"]
    LEARNED["Learned Model"]
    
    REF1 --> ADAPTIVE
    REF2 --> ADAPTIVE
    REF3 --> ADAPTIVE
    TARGET --> ADAPTIVE
    ADAPTIVE --> LEARNED
```

Key parameters:
- **`rebuilding`**: Enable/disable hypothesis rebuilding from references
- **`state_matching`**: "Total", "Approximate", or None for state matching strategy  
- **`extension_rule`**: "Nothing", "SepSeq", "ADS" for classification tree extension
- **`separation_rule`**: "SepSeq", "ADS" for state separation

**Sources:** [Examples.py:186-207](), [Examples.py:203-206]()

### Stochastic Learning (`run_stochastic_Lstar`)

Learns probabilistic automata (MDPs, SMMs) by sampling transitions multiple times to estimate probabilities.

```python
# Example configuration
learned_mdp = run_stochastic_Lstar(input_alphabet, sul, eq_oracle,
                                   min_rounds=5, max_rounds=50, n_c=20, n_resample=100)
```

Key parameters:
- **`n_c`**: Cutoff for state completeness
- **`n_resample`**: Number of resampling iterations
- **`min_rounds`/`max_rounds`**: Learning round bounds
- **`strategy`**: "normal", "classic", or "chi2" for statistical testing
- **`target_unambiguity`**: Threshold for probabilistic consistency

**Sources:** [Examples.py:306-322](), [Examples.py:547-571](), [Examples.py:597-637]()

### Non-Deterministic Learning

#### Basic ONFSM Learning (`run_non_det_Lstar`)
Learns Observable Non-deterministic Finite State Machines by sampling multiple outputs for each query.

```python
# Example configuration
learned_model = run_non_det_Lstar(alphabet, sul, eq_oracle=eq_oracle, 
                                 n_sampling=n_sampling, print_level=2)
```

#### Abstracted ONFSM Learning (`run_abstracted_ONFSM_Lstar`)
Learns abstracted versions of non-deterministic systems using output abstraction mappings.

```python
# Example with abstraction mapping
abstraction_mapping = {
    'CONCLOSED': 'CONCLOSED',
    'CONCLOSED_UNSUB_ALL': 'CONCLOSED',
    'CONCLOSED_ALL': 'CONCLOSED'
}
learned_onfsm = run_abstracted_ONFSM_Lstar(alphabet, sul, eq_oracle, 
                                          abstraction_mapping=abstraction_mapping,
                                          n_sampling=200)
```

**Sources:** [Examples.py:280-303](), [Examples.py:392-412](), [Examples.py:519-544]()

## Common Algorithm Parameters

All active learning algorithms share a common parameter interface:

### Required Parameters
- **`alphabet`**: Input alphabet (list or `SevpaAlphabet` for VPA learning)
- **`sul`**: System Under Learning implementing the SUL interface
- **`eq_oracle`**: Equivalence oracle for hypothesis testing
- **`automaton_type`**: Target automaton type ('dfa', 'mealy', 'moore', 'mdp', 'smm', 'onfsm', 'vpa')

### Optional Configuration
- **`max_learning_rounds`**: Maximum number of learning iterations
- **`cache_and_non_det_check`**: Enable caching and non-determinism detection
- **`cex_processing`**: Counterexample processing strategy ('rs', 'linear_fwd', 'linear_bwd', 'exponential_fwd', 'exponential_bwd')
- **`print_level`**: Verbosity level (0=none, 1=results, 2=progress, 3=debug)
- **`return_data`**: Return detailed learning statistics

### Counterexample Processing Strategies

```mermaid
graph TD
    CEX["Counterexample"]
    
    subgraph "Processing Strategies"
        RS["Rivest-Schapire (rs)"]
        LIN_FWD["Linear Forward"]
        LIN_BWD["Linear Backward"] 
        EXP_FWD["Exponential Forward"]
        EXP_BWD["Exponential Backward"]
    end
    
    CEX --> RS
    CEX --> LIN_FWD
    CEX --> LIN_BWD
    CEX --> EXP_FWD
    CEX --> EXP_BWD
    
    RS --> |"Single suffix"| UPDATE["Tree Update"]
    LIN_FWD --> |"Linear search"| UPDATE
    LIN_BWD --> |"Reverse linear"| UPDATE
    EXP_FWD --> |"Binary search"| UPDATE
    EXP_BWD --> |"Reverse binary"| UPDATE
```

**Sources:** [aalpy/learning_algs/deterministic/KV.py:12-14](), [aalpy/learning_algs/deterministic/ClassificationTree.py:335-364]()

## Learning Process Flow

The active learning process follows a standardized flow across all algorithms:

```mermaid
graph TD
    START["Initialize SUL & Oracle"]
    INIT_HYP["Create Initial Hypothesis"] 
    EQ_QUERY["Equivalence Query"]
    CEX_CHECK{{"Counterexample Found?"}}
    PROCESS_CEX["Process Counterexample"]
    UPDATE_HYP["Update Hypothesis"]
    COMPLETE["Learning Complete"]
    
    START --> INIT_HYP
    INIT_HYP --> EQ_QUERY
    EQ_QUERY --> CEX_CHECK
    CEX_CHECK -->|"Yes"| PROCESS_CEX
    CEX_CHECK -->|"No"| COMPLETE
    PROCESS_CEX --> UPDATE_HYP
    UPDATE_HYP --> EQ_QUERY
    
    subgraph "Algorithm Specific"
        OBS_TABLE["Observation Table<br/>(L*)"]
        CLASS_TREE["Classification Tree<br/>(KV, L#)"]
        TRACE_TREE["Trace Tree<br/>(Stochastic, Non-det)"]
    end
```

**Sources:** [aalpy/learning_algs/deterministic/KV.py:96-140](), [Examples.py:112-140]()

---

# Page: L* Algorithm Family

# L* Algorithm Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/base/CacheTree.py](aalpy/base/CacheTree.py)
- [aalpy/base/SUL.py](aalpy/base/SUL.py)
- [aalpy/learning_algs/adaptive/AdaptiveLSharp.py](aalpy/learning_algs/adaptive/AdaptiveLSharp.py)
- [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py](aalpy/learning_algs/adaptive/AdaptiveObservationTree.py)
- [aalpy/learning_algs/adaptive/StateMatching.py](aalpy/learning_algs/adaptive/StateMatching.py)
- [aalpy/learning_algs/adaptive/__init__.py](aalpy/learning_algs/adaptive/__init__.py)
- [aalpy/learning_algs/deterministic/ADS.py](aalpy/learning_algs/deterministic/ADS.py)
- [aalpy/learning_algs/deterministic/Apartness.py](aalpy/learning_algs/deterministic/Apartness.py)
- [aalpy/learning_algs/deterministic/ClassificationTree.py](aalpy/learning_algs/deterministic/ClassificationTree.py)
- [aalpy/learning_algs/deterministic/KV.py](aalpy/learning_algs/deterministic/KV.py)
- [aalpy/learning_algs/deterministic/LSharp.py](aalpy/learning_algs/deterministic/LSharp.py)
- [aalpy/learning_algs/deterministic/LStar.py](aalpy/learning_algs/deterministic/LStar.py)
- [aalpy/learning_algs/deterministic/ObservationTable.py](aalpy/learning_algs/deterministic/ObservationTable.py)
- [aalpy/learning_algs/deterministic/ObservationTree.py](aalpy/learning_algs/deterministic/ObservationTree.py)
- [aalpy/learning_algs/deterministic_passive/active_RPNI.py](aalpy/learning_algs/deterministic_passive/active_RPNI.py)

</details>



This document covers the L* family of active learning algorithms implemented in AALpy for learning deterministic automata. These algorithms learn finite state machines by actively querying a System Under Learning (SUL) and using equivalence oracles to refine hypotheses. The L* family includes the classical L* algorithm, Kearns-Vazirani (KV), L# (L-sharp), and Adaptive L# algorithms.

For information about passive learning algorithms that work with pre-collected data, see [Passive Learning Algorithms](#4). For stochastic automata learning, see [Stochastic Learning](#3.2).

## Algorithm Overview

The L* family consists of four main algorithms, each with distinct data structures and optimization strategies:

```mermaid
graph TD
    subgraph "L* Algorithm Family"
        LSTAR["run_Lstar"]
        KV["run_KV"] 
        LSHARP["run_Lsharp"]
        ADAPTIVE["run_adaptive_Lsharp"]
    end
    
    subgraph "Core Data Structures"
        OBSTABLE["ObservationTable"]
        CLASSTREE["ClassificationTree"]
        OBSTREE["ObservationTree"]
        ADAPTIVETREE["AdaptiveObservationTree"]
    end
    
    subgraph "Supported Automaton Types"
        DFA["DFA"]
        MEALY["MealyMachine"]
        MOORE["MooreMachine"]
        VPA["Sevpa (VPA)"]
    end
    
    LSTAR --> OBSTABLE
    KV --> CLASSTREE
    LSHARP --> OBSTREE
    ADAPTIVE --> ADAPTIVETREE
    
    LSTAR --> DFA
    LSTAR --> MEALY
    LSTAR --> MOORE
    
    KV --> DFA
    KV --> MEALY
    KV --> MOORE
    KV --> VPA
    
    LSHARP --> DFA
    LSHARP --> MEALY
    LSHARP --> MOORE
    
    ADAPTIVE --> DFA
    ADAPTIVE --> MEALY
    ADAPTIVE --> MOORE
```

**Sources:** [aalpy/learning_algs/deterministic/LStar.py:16-190](), [aalpy/learning_algs/deterministic/KV.py:17-173](), [aalpy/learning_algs/deterministic/LSharp.py:9-120](), [aalpy/learning_algs/adaptive/AdaptiveLSharp.py:9-148]()

## Classical L* Algorithm

The `run_Lstar` function implements Angluin's classical L* algorithm using an observation table data structure. The algorithm maintains sets S (prefixes), E (suffixes), and a table T mapping (s,e) pairs to outputs.

### Core Implementation

The L* algorithm follows this learning loop:

```mermaid
graph TD
    START["Start Learning"]
    INIT["Initialize ObservationTable"]
    CONSIST["Make Table Consistent"]
    CLOSE["Close Table"]
    HYPO["Generate Hypothesis"]
    EQ["Equivalence Query"]
    CEX{"Counterexample?"}
    PROCESS["Process Counterexample"]
    DONE["Return Final Hypothesis"]
    
    START --> INIT
    INIT --> CONSIST
    CONSIST --> CLOSE
    CLOSE --> HYPO
    HYPO --> EQ
    EQ --> CEX
    CEX -->|Yes| PROCESS
    CEX -->|No| DONE
    PROCESS --> CONSIST
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cex_processing` | Counterexample processing strategy | `'rs'` |
| `closing_strategy` | Row closing strategy | `'shortest_first'` |
| `e_set_suffix_closed` | Suffix closure for E set | `False` |
| `all_prefixes_in_obs_table` | Include all prefixes | `True` |

### Counterexample Processing Options

The algorithm supports multiple counterexample processing strategies defined in [aalpy/learning_algs/deterministic/LStar.py:10-11]():

- `'rs'` - Rivest-Schapire processing
- `'longest_prefix'` - Longest prefix processing  
- `'linear_fwd'`/`'linear_bwd'` - Linear search processing
- `'exponential_fwd'`/`'exponential_bwd'` - Exponential search processing

**Sources:** [aalpy/learning_algs/deterministic/LStar.py:16-190](), [aalpy/learning_algs/deterministic/ObservationTable.py:10-220](), [aalpy/learning_algs/deterministic/CounterExampleProcessing.py]()

## Kearns-Vazirani Algorithm

The `run_KV` function implements the Kearns-Vazirani algorithm, which uses a classification tree instead of an observation table for more efficient learning.

### Classification Tree Structure

```mermaid
graph TD
    ROOT["CTInternalNode<br/>distinguishing_string"]
    LEAF1["CTLeafNode<br/>access_string: ()"]
    LEAF2["CTLeafNode<br/>access_string: cex"]
    
    ROOT -->|"output1"| LEAF1
    ROOT -->|"output2"| LEAF2
    
    subgraph "Node Types"
        INTERNAL["CTInternalNode<br/>- distinguishing_string<br/>- children dict"]
        LEAF["CTLeafNode<br/>- access_string<br/>- output property"]
    end
```

The classification tree maintains states through `_sift` operations that traverse the tree based on membership query results. The `update_hypothesis` method constructs automata from the current tree structure.

### Supported Automaton Types

KV uniquely supports Visibly Pushdown Automata (VPA) through the `Sevpa` class, in addition to standard DFA, Mealy, and Moore machines.

**Sources:** [aalpy/learning_algs/deterministic/KV.py:17-173](), [aalpy/learning_algs/deterministic/ClassificationTree.py:14-465]()

## L# Algorithm

The `run_Lsharp` function implements the L# algorithm using an observation tree with apartness relations for state identification.

### Observation Tree Architecture

```mermaid
graph TD
    subgraph "ObservationTree Components"
        BASIS["basis states"]
        FRONTIER["frontier_to_basis_dict"]
        WITNESS["witness_cache"]
        STATES["states_dict"]
    end
    
    subgraph "Node Types"
        MOORENODE["MooreNode<br/>- output<br/>- successors<br/>- parent"]
        MEALYNODE["MealyNode<br/>- successors (input->output,node)<br/>- parent"]
    end
    
    subgraph "Rules"
        EXTENSION["Extension Rule<br/>None/SepSeq/ADS"]
        SEPARATION["Separation Rule<br/>SepSeq/ADS"]
    end
    
    BASIS --> STATES
    FRONTIER --> WITNESS
    EXTENSION --> MOORENODE
    EXTENSION --> MEALYNODE
    SEPARATION --> WITNESS
```

### Learning Process

The L# algorithm uses apartness-based state identification through the `make_observation_tree_adequate` method:

1. Update frontier and basis states
2. Make basis complete through exploration
3. Identify frontier states using separation rules
4. Promote isolated frontier states to basis

**Sources:** [aalpy/learning_algs/deterministic/LSharp.py:9-120](), [aalpy/learning_algs/deterministic/ObservationTree.py:95-610](), [aalpy/learning_algs/deterministic/Apartness.py:4-124]()

## Adaptive L# Algorithm  

The `run_adaptive_Lsharp` function extends L# with reference model guidance through the `AdaptiveObservationTree` class.

### Reference Integration Architecture

```mermaid
graph TD
    subgraph "Reference Processing"
        REFS["references list"]
        COMBINED["combined_model"]
        PREFIXES["prefixes_map"]
        CHAR["characterization_map"]
    end
    
    subgraph "Adaptive Features"
        REBUILD["rebuild_obs_tree()"]
        MATCHING["state_matching<br/>Total/Approximate"]
        MATCHER["TotalStateMatching<br/>ApproximateStateMatching"]
    end
    
    subgraph "Enhanced Rules"
        PRIORITIZED["prioritized_promotion()"]
        MATCHREF["match_refinement()"]
        MATCHSEP["match_separation()"]
    end
    
    REFS --> COMBINED
    COMBINED --> PREFIXES
    COMBINED --> CHAR
    REBUILD --> PRIORITIZED
    MATCHING --> MATCHER
    MATCHER --> MATCHREF
    MATCHER --> MATCHSEP
```

### State Matching Strategies

The algorithm supports two matching strategies implemented in [aalpy/learning_algs/adaptive/StateMatching.py]():

- **Total Matching**: Exact output agreement over shared alphabet
- **Approximate Matching**: Highest ratio of matching outputs

**Sources:** [aalpy/learning_algs/adaptive/AdaptiveLSharp.py:9-148](), [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:10-512](), [aalpy/learning_algs/adaptive/StateMatching.py:4-397]()

## Common Components

### System Under Learning Interface

All L* algorithms interact with systems through the `SUL` interface:

```mermaid
graph TD
    SUL["SUL (System Under Learning)"]
    CACHE["CacheSUL wrapper"]
    QUERY["query(word: tuple) -> list"]
    STEP["step(letter) -> output"]
    PRE["pre() - reset system"]
    POST["post() - cleanup"]
    
    SUL --> QUERY
    SUL --> STEP  
    SUL --> PRE
    SUL --> POST
    CACHE --> SUL
```

### Equivalence Oracles

Learning algorithms use equivalence oracles to test hypotheses and provide counterexamples when the hypothesis is incorrect.

### Counterexample Processing

Multiple counterexample processing strategies are available through functions in the `CounterExampleProcessing` module:

- `rs_cex_processing` - Rivest-Schapire method
- `linear_cex_processing` - Linear search with forward/backward direction  
- `exponential_cex_processing` - Exponential search with direction control
- `longest_prefix_cex_processing` - Longest prefix method

**Sources:** [aalpy/base/SUL.py:6-194](), [aalpy/learning_algs/deterministic/CounterExampleProcessing.py]()

## Algorithm Comparison

| Algorithm | Data Structure | Key Advantage | VPA Support |
|-----------|---------------|---------------|-------------|
| `run_Lstar` | `ObservationTable` | Well-established, many optimizations | No |
| `run_KV` | `ClassificationTree` | Memory efficient, supports VPA | Yes |
| `run_Lsharp` | `ObservationTree` | Apartness-based identification | No |  
| `run_adaptive_Lsharp` | `AdaptiveObservationTree` | Reference model guidance | No |

All algorithms support deterministic finite automata (DFA), Mealy machines, and Moore machines, with KV additionally supporting Visibly Pushdown Automata through the `SevpaAlphabet` and `Sevpa` classes.

**Sources:** [aalpy/learning_algs/deterministic/LStar.py](), [aalpy/learning_algs/deterministic/KV.py](), [aalpy/learning_algs/deterministic/LSharp.py](), [aalpy/learning_algs/adaptive/AdaptiveLSharp.py]()

---

# Page: Stochastic Learning

# Stochastic Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/learning_algs/stochastic/DifferenceChecker.py](aalpy/learning_algs/stochastic/DifferenceChecker.py)
- [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py](aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py)
- [aalpy/learning_algs/stochastic/StochasticCexProcessing.py](aalpy/learning_algs/stochastic/StochasticCexProcessing.py)
- [aalpy/learning_algs/stochastic/StochasticLStar.py](aalpy/learning_algs/stochastic/StochasticLStar.py)
- [aalpy/learning_algs/stochastic/StochasticTeacher.py](aalpy/learning_algs/stochastic/StochasticTeacher.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



This section covers AALpy's stochastic learning algorithms for learning probabilistic automata, specifically Markov Decision Processes (MDPs) and Stochastic Mealy Machines (SMMs). The stochastic learning approach uses sampling-based observation tables and statistical tests to handle non-deterministic outputs and probability distributions.

For learning deterministic automata using L* variants, see [L* Algorithm Family](#3.1). For learning from pre-collected stochastic data, see [Alergia for Stochastic Models](#4.3).

## Core Architecture

The stochastic learning system is built around several key components that work together to handle probabilistic behaviors and statistical sampling:

### Main Components

```mermaid
graph TD
    API["run_stochastic_Lstar()"]
    TEACHER["StochasticTeacher"]
    TABLE["SamplingBasedObservationTable"]
    CHECKER["DifferenceChecker"]
    SUL_WRAPPER["StochasticSUL"]
    
    API --> TEACHER
    API --> TABLE
    API --> CHECKER
    TEACHER --> SUL_WRAPPER
    TEACHER --> TABLE
    TABLE --> CHECKER
    TABLE --> TEACHER
    
    subgraph "Difference Checkers"
        HOEFFDING["HoeffdingChecker"]
        ADVANCED["AdvancedHoeffdingChecker"] 
        CHI2["ChiSquareChecker"]
    end
    
    CHECKER --> HOEFFDING
    CHECKER --> ADVANCED
    CHECKER --> CHI2
    
    subgraph "Target Models"
        MDP["MDP"]
        SMM["StochasticMealyMachine"]
    end
    
    TABLE --> MDP
    TABLE --> SMM
```

**Sources:** [aalpy/learning_algs/stochastic/StochasticLStar.py:1-221](), [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py:1-643](), [aalpy/learning_algs/stochastic/StochasticTeacher.py:1-394](), [aalpy/learning_algs/stochastic/DifferenceChecker.py:1-178]()

### Component Responsibilities

| Component | Role | Key Methods |
|-----------|------|-------------|
| `run_stochastic_Lstar` | Main API entry point | Learning configuration and orchestration |
| `StochasticTeacher` | Query management and equivalence testing | `frequency_query()`, `equivalence_query()` |
| `SamplingBasedObservationTable` | Observation table with statistical compatibility | `make_closed_and_consistent()`, `generate_hypothesis()` |
| `DifferenceChecker` | Statistical tests for cell differences | `are_cells_different()` |
| `StochasticSUL` | SUL wrapper for tree-based sampling | `step()`, `pre()`, `post()` |

**Sources:** [aalpy/learning_algs/stochastic/StochasticLStar.py:24-80](), [aalpy/learning_algs/stochastic/StochasticTeacher.py:81-106](), [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py:9-52]()

## Difference Checking Strategies

The stochastic learning algorithm uses statistical tests to determine when output frequency distributions are significantly different. Three main strategies are available:

### Strategy Comparison

```mermaid
graph LR
    STRATEGY_CHOICE{{"Strategy Selection"}}
    
    subgraph "Classic Strategy"
        CLASSIC["HoeffdingChecker"]
        CLASSIC_DESC["• Fixed n_c threshold<br/>• Uniform resampling<br/>• Simple Hoeffding bound"]
    end
    
    subgraph "Normal Strategy" 
        NORMAL["AdvancedHoeffdingChecker"]
        NORMAL_DESC["• Dynamic uncertainty-based sampling<br/>• Per-output epsilon calculation<br/>• Union of supports"]
    end
    
    subgraph "Chi-Square Strategy"
        CHI2["ChiSquareChecker"]
        CHI2_DESC["• Chi-square test for homogeneity<br/>• Statistical significance testing<br/>• Degrees of freedom based"]
    end
    
    STRATEGY_CHOICE --> CLASSIC
    STRATEGY_CHOICE --> NORMAL  
    STRATEGY_CHOICE --> CHI2
    
    CLASSIC --> CLASSIC_DESC
    NORMAL --> NORMAL_DESC
    CHI2 --> CHI2_DESC
```

**Sources:** [aalpy/learning_algs/stochastic/DifferenceChecker.py:40-178](), [aalpy/learning_algs/stochastic/StochasticLStar.py:14-21]()

### Implementation Details

The `HoeffdingChecker` uses the classical Hoeffding inequality:

```python
abs(c1[o]/n1 - c2[o]/n2) > (sqrt(1/n1) + sqrt(1/n2)) * sqrt(0.5 * log(2/alpha))
```

The `AdvancedHoeffdingChecker` handles union of output supports and computes per-distribution epsilons:

```python
epsilon1 = sqrt((1./(2*n1)) * log(2./alpha1))
epsilon2 = sqrt((1./(2*n2)) * log(2./alpha2))
```

**Sources:** [aalpy/learning_algs/stochastic/DifferenceChecker.py:45-85]()

## Learning Process Flow

The stochastic learning process follows a modified L* approach with sampling-based observation tables:

```mermaid
graph TD
    START["Start Learning"]
    INIT["Initialize Observation Table"]
    SAMPLE["Refine Non-Completed Cells"]
    UPDATE["Update with Frequency Observations"]
    CLOSED["Make Closed and Consistent"]
    HYPOTHESIS["Generate Hypothesis"]
    TRIM["Trim Observation Table"]
    CHAOS_CHECK["Check Chaos Reachability"]
    EQ_QUERY["Equivalence Query"]
    CEX_CHECK{"Counterexample Found?"}
    PROCESS_CEX["Process Counterexample"]
    STOPPING{"Stopping Criteria Met?"}
    DONE["Return Learned Model"]
    
    START --> INIT
    INIT --> SAMPLE
    SAMPLE --> UPDATE
    UPDATE --> CLOSED
    CLOSED --> HYPOTHESIS
    HYPOTHESIS --> TRIM
    TRIM --> CHAOS_CHECK
    CHAOS_CHECK --> EQ_QUERY
    EQ_QUERY --> CEX_CHECK
    CEX_CHECK -->|Yes| PROCESS_CEX
    CEX_CHECK -->|No| STOPPING
    PROCESS_CEX --> SAMPLE
    STOPPING -->|No| SAMPLE
    STOPPING -->|Yes| DONE
```

**Sources:** [aalpy/learning_algs/stochastic/StochasticLStar.py:116-196](), [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py:157-185]()

### Key Learning Parameters

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `target_unambiguity` | Stop when this percentage of rows are unambiguous | 0.99 | Used with normal/chi2 strategies |
| `min_rounds` | Minimum learning rounds | 10 | Prevents early stopping |
| `max_rounds` | Maximum learning rounds | 200 | Prevents infinite loops |
| `n_c` | Completeness threshold for cells | 20 | Used with classic strategy |
| `n_resample` | Resampling size | 100 | Used with classic strategy |
| `strategy` | Statistical test strategy | 'normal' | 'classic', 'normal', or 'chi2' |

**Sources:** [aalpy/learning_algs/stochastic/StochasticLStar.py:24-80]()

## Usage Examples

### Basic MDP Learning

```python
def random_mdp_example():
    from aalpy.SULs import AutomatonSUL
    from aalpy.oracles import RandomWalkEqOracle
    from aalpy.learning_algs import run_stochastic_Lstar
    from aalpy.utils import generate_random_mdp
    
    mdp = generate_random_mdp(num_states=10, input_size=3, output_size=3)
    input_alphabet = mdp.get_input_alphabet()
    sul = AutomatonSUL(mdp)
    
    eq_oracle = RandomWalkEqOracle(input_alphabet, sul=sul, num_steps=5000, 
                                   reset_prob=0.11, reset_after_cex=False)
    
    learned_mdp = run_stochastic_Lstar(input_alphabet, sul, eq_oracle,
                                       min_rounds=5, max_rounds=50)
```

**Sources:** [Examples.py:306-322]()

### Advanced Configuration

```python
def benchmark_stochastic_example(example, automaton_type='smm', n_c=20, n_resample=1000, 
                                min_rounds=10, max_rounds=500, strategy='normal', 
                                cex_processing='longest_prefix', 
                                samples_cex_strategy=None):
    # Load benchmark model
    mdp = load_automaton_from_file(f'./DotModels/MDPs/{example}.dot', automaton_type='mdp')
    input_alphabet = mdp.get_input_alphabet()
    
    sul = AutomatonSUL(mdp)
    eq_oracle = RandomWalkEqOracle(input_alphabet, sul=sul, num_steps=2000, 
                                   reset_prob=0.25, reset_after_cex=True)
    
    learned_mdp = run_stochastic_Lstar(input_alphabet=input_alphabet, 
                                       eq_oracle=eq_oracle, sul=sul, 
                                       n_c=n_c, n_resample=n_resample,
                                       min_rounds=min_rounds, max_rounds=max_rounds,
                                       automaton_type=automaton_type, 
                                       strategy=strategy, 
                                       cex_processing=cex_processing,
                                       samples_cex_strategy=samples_cex_strategy, 
                                       target_unambiguity=0.99)
```

**Sources:** [Examples.py:597-636]()

## Counterexample Processing

The stochastic learning algorithm supports specialized counterexample processing strategies:

### Processing Strategies

```mermaid
graph LR
    CEX_INPUT["Counterexample"]
    
    subgraph "Processing Options"
        NONE["None (Default)"]
        LONGEST["longest_prefix"]
        RS["rs (Experimental)"]
    end
    
    subgraph "Sampling Strategies" 
        BFS["bfs"]
        RANDOM["random:traces:prob"]
    end
    
    CEX_INPUT --> NONE
    CEX_INPUT --> LONGEST
    CEX_INPUT --> RS
    
    NONE --> BFS
    NONE --> RANDOM
    
    LONGEST --> |"Add suffixes to E"| E_SET["E Set"]
    RS --> |"Add suffixes to E"| E_SET
    NONE --> |"Add prefixes to S"| S_SET["S Set"]
```

**Sources:** [aalpy/learning_algs/stochastic/StochasticCexProcessing.py:1-131](), [aalpy/learning_algs/stochastic/StochasticLStar.py:156-174]()

### Counterexample Functions

The `stochastic_longest_prefix` function implements Shahbaz-Groz counterexample processing:

```python
def stochastic_longest_prefix(cex, prefixes):
    prefixes.sort(key=len, reverse=True)
    for p in prefixes:
        if p[1::2] == cex[:len(p)][1::2]:
            trimmed_cex = cex[len(p):]
            break
    suffixes = [tuple(trimmed_cex[len(trimmed_cex) - i - 1:]) 
                for i in range(0, len(trimmed_cex), 2)]
    return suffixes
```

**Sources:** [aalpy/learning_algs/stochastic/StochasticCexProcessing.py:5-42]()

## Sampling-Based Observation Table

The core data structure uses frequency-based sampling with statistical compatibility testing:

### Table Structure

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `S` | Set of access strings | Row prefixes |
| `E` | Set of distinguishing strings | Column suffixes |
| `T` | Frequency observations | `T[s][e]` = output frequency distribution |
| Compatibility classes | Statistical equivalence classes | Representatives with compatible rows |

**Sources:** [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py:29-51]()

### Uncertainty-Based Sampling

The observation table uses dynamic uncertainty-based sampling in normal and chi2 strategies:

```python
# Calculate uncertainty value based on compatible representatives
row_repr = sum(1 for r in compatibility_classes_representatives 
               if are_rows_compatible(longest_row_trace_prefix, r))
uncertainty_value = max((row_repr - 1) * 2, 1)
dynamic += uncertainty_value
add_to_PTA(pta_root, s + e, uncertainty_value)
```

**Sources:** [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py:95-106]()

The learned models support both MDP and SMM automaton types, with chaos states handling incomplete or inconsistent observations during the learning process.

**Sources:** [aalpy/learning_algs/stochastic/SamplingBasedObservationTable.py:582-642]()

---

# Page: Non-Deterministic Learning

# Non-Deterministic Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py](aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py)
- [aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py](aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py)
- [aalpy/learning_algs/non_deterministic/NonDeterministicSULWrapper.py](aalpy/learning_algs/non_deterministic/NonDeterministicSULWrapper.py)
- [aalpy/learning_algs/non_deterministic/OnfsmLstar.py](aalpy/learning_algs/non_deterministic/OnfsmLstar.py)
- [aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py](aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py)
- [aalpy/learning_algs/non_deterministic/TraceTree.py](aalpy/learning_algs/non_deterministic/TraceTree.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



This page covers AALpy's support for learning non-deterministic automata, specifically Observable Non-deterministic Finite State Machines (ONFSMs). Non-deterministic learning handles systems where the same input can produce different outputs at different times, requiring specialized algorithms and data structures to capture all possible behaviors.

For learning deterministic automata, see [L* Algorithm Family](#3.1). For stochastic learning with probabilities, see [Stochastic Learning](#3.2).

## Overview

Non-deterministic learning in AALpy addresses systems that exhibit non-deterministic behavior - where the same input sequence can produce different output sequences across multiple executions. The library implements two main approaches:

1. **Standard ONFSM Learning** - learns the complete non-deterministic behavior
2. **Abstracted ONFSM Learning** - learns a simplified model using output abstraction

Both approaches rely on the "all-weather assumption" - the idea that with sufficient sampling, all possible outputs for any input sequence will be observed.

```mermaid
graph TB
    subgraph "Non-Deterministic Learning Approaches"
        STANDARD["run_non_det_Lstar<br/>Standard ONFSM Learning"]
        ABSTRACTED["run_abstracted_ONFSM_Lstar<br/>Abstracted ONFSM Learning"]
    end
    
    subgraph "Core Components"
        OT["NonDetObservationTable<br/>Observation Table"]
        AOT["AbstractedNonDetObservationTable<br/>Abstracted Table"]
        TT["TraceTree<br/>Trace Storage"]
        WRAPPER["NonDeterministicSULWrapper<br/>SUL Wrapper"]
    end
    
    subgraph "Target Models"
        ONFSM["Onfsm<br/>Observable Non-deterministic FSM"]
        SMM["StochasticMealyMachine<br/>With Probabilities"]
    end
    
    STANDARD --> OT
    STANDARD --> TT
    STANDARD --> WRAPPER
    STANDARD --> ONFSM
    STANDARD --> SMM
    
    ABSTRACTED --> AOT
    ABSTRACTED --> TT
    ABSTRACTED --> WRAPPER
    ABSTRACTED --> ONFSM
    
    OT --> TT
    AOT --> OT
```

Sources: [aalpy/learning_algs/non_deterministic/OnfsmLstar.py:1-151](), [aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py:1-147]()

## Standard ONFSM Learning

### Algorithm Entry Point

The main entry point for non-deterministic learning is `run_non_det_Lstar`, which implements a modified L* algorithm for learning ONFSMs without relying on the all-weather assumption.

| Parameter | Type | Description |
|-----------|------|-------------|
| `alphabet` | list | Input alphabet |
| `sul` | SUL | System under learning |
| `eq_oracle` | Oracle | Equivalence oracle |
| `n_sampling` | int | Number of samples per observation cell (default: 5) |
| `stochastic` | bool | Return stochastic model with probabilities |
| `max_learning_rounds` | int | Maximum learning iterations |

**Key Implementation Details:**

- Uses `NonDeterministicSULWrapper` to capture all traces in a `TraceTree`
- Employs `NonDetObservationTable` for storing observations
- Supports both deterministic ONFSM and stochastic output models

```mermaid
graph LR
    INPUT["Input Alphabet<br/>SUL<br/>Equivalence Oracle"]
    WRAPPER["NonDeterministicSULWrapper"]
    TABLE["NonDetObservationTable"]
    ALGO["run_non_det_Lstar"]
    OUTPUT["Onfsm or<br/>StochasticMealyMachine"]
    
    INPUT --> WRAPPER
    INPUT --> TABLE
    WRAPPER --> ALGO
    TABLE --> ALGO
    ALGO --> OUTPUT
```

Sources: [aalpy/learning_algs/non_deterministic/OnfsmLstar.py:14-47]()

### Non-Deterministic Observation Table

The `NonDetObservationTable` class manages the observation data for non-deterministic learning:

**Core Methods:**
- `query_missing_observations()` - ensures sufficient sampling for each cell
- `get_row_to_close()` - identifies rows that need to be moved from S.A to S
- `get_extended_S()` - generates S.A (extended S set)
- `gen_hypothesis()` - constructs ONFSM from current observations

**Key Attributes:**
- `S` - set of prefixes (input/output pairs)
- `E` - set of suffixes for distinguishing states  
- `n_samples` - required sampling frequency per cell
- `sul` - wrapped non-deterministic SUL with trace cache

Sources: [aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py:7-205]()

### Trace Tree Structure

The `TraceTree` class provides efficient storage and retrieval of observed input/output traces:

**Tree Structure:**
- `Node` objects with `output`, `children`, `parent`, and `frequency_counter`
- Root node with `None` output
- Children organized by input with multiple possible outputs

**Key Operations:**
- `add_trace(inputs, outputs)` - adds complete trace to tree
- `get_all_traces(prefix, suffix)` - retrieves all outputs for given prefix/suffix
- `get_s_e_sampling_frequency(prefix, suffix)` - returns sampling count
- `find_cex_in_cache(hypothesis)` - searches for counterexamples in cached traces

Sources: [aalpy/learning_algs/non_deterministic/TraceTree.py:35-204]()

## Abstracted ONFSM Learning

### Abstraction Concept

Abstracted ONFSM learning simplifies complex non-deterministic systems by grouping similar outputs into equivalence classes through an abstraction mapping.

```mermaid
graph TB
    subgraph "Concrete Outputs"
        C1["'CONNECTED'"]
        C2["'DISCONNECTED'"] 
        C3["'CONNECTION_FAILED'"]
        C4["'TIMEOUT'"]
    end
    
    subgraph "Abstracted Outputs"
        A1["'CONNECTED'"]
        A2["'FAILED'"]
    end
    
    C1 --> A1
    C2 --> A2
    C3 --> A2
    C4 --> A2
    
    subgraph "Abstraction Mapping"
        MAP["abstraction_mapping = {<br/>'DISCONNECTED': 'FAILED',<br/>'CONNECTION_FAILED': 'FAILED',<br/>'TIMEOUT': 'FAILED'<br/>}"]
    end
```

Sources: [aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py:353-365]()

### Abstracted Learning Algorithm

The `run_abstracted_ONFSM_Lstar` function learns abstracted ONFSMs using output equivalence classes:

**Algorithm Flow:**
1. Initialize `AbstractedNonDetObservationTable` with abstraction mapping
2. Ensure table is closed, complete, and consistent
3. Generate hypothesis from abstracted observations
4. Process counterexamples by adding prefixes to S.A or suffixes to E

**Table Properties:**
- **Closed**: Every row in S.A has equivalent row in S
- **Complete**: All possible outputs from S are represented in S.A  
- **Consistent**: Equivalent rows lead to equivalent states

Sources: [aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py:11-46]()

## Usage Examples

### Basic ONFSM Learning

```python
from aalpy.learning_algs import run_non_det_Lstar
from aalpy.utils import generate_random_ONFSM
from aalpy.SULs import AutomatonSUL
from aalpy.oracles import RandomWalkEqOracle

# Generate random ONFSM
onfsm = generate_random_ONFSM(num_states=5, num_inputs=3, num_outputs=4)
sul = AutomatonSUL(onfsm)
alphabet = onfsm.get_input_alphabet()

# Create equivalence oracle
eq_oracle = RandomWalkEqOracle(alphabet, sul, num_steps=500, reset_prob=0.15)

# Learn the model
learned_model = run_non_det_Lstar(alphabet, sul, eq_oracle, n_sampling=10)
```

Sources: [Examples.py:280-303]()

### Abstracted ONFSM Learning

```python
from aalpy.learning_algs import run_abstracted_ONFSM_Lstar

# Define abstraction mapping
abstraction_mapping = {
    'CONCLOSED_UNSUB_ALL': 'CONCLOSED',
    'UNSUBACK_ALL': 'UNSUBACK'
}

# Learn abstracted model
learned_onfsm = run_abstracted_ONFSM_Lstar(
    alphabet, sul, eq_oracle,
    abstraction_mapping=abstraction_mapping,
    n_sampling=200
)
```

Sources: [Examples.py:505-516]()

## Implementation Architecture

### Class Hierarchy

```mermaid
classDiagram
    class NonDeterministicSULWrapper {
        +SUL sul
        +TraceTree cache
        +step(letter)
        +query(input_sequence)
    }
    
    class NonDetObservationTable {
        +list S
        +list E  
        +int n_samples
        +query_missing_observations()
        +get_row_to_close()
        +gen_hypothesis()
    }
    
    class AbstractedNonDetObservationTable {
        +dict abstraction_mapping
        +NonDetObservationTable observation_table
        +dict T
        +abstract_obs_table()
        +get_abstraction()
    }
    
    class TraceTree {
        +Node root_node
        +add_trace()
        +get_all_traces()
        +find_cex_in_cache()
    }
    
    class Node {
        +output
        +dict children
        +Node parent
        +int frequency_counter
    }
    
    NonDeterministicSULWrapper --> TraceTree
    NonDetObservationTable --> NonDeterministicSULWrapper
    AbstractedNonDetObservationTable --> NonDetObservationTable
    TraceTree --> Node
```

Sources: [aalpy/learning_algs/non_deterministic/NonDeterministicSULWrapper.py:5-26](), [aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py:7-31](), [aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py:9-36]()

### Sampling Strategy

The non-deterministic learning algorithms rely on statistical sampling to ensure the all-weather assumption holds:

| Parameter | Purpose | Recommended Range |
|-----------|---------|-------------------|
| `n_sampling` | Samples per observation cell | 5-50 for simple systems |
| | | 50-200 for complex systems |
| `eq_oracle` | Must support non-deterministic queries | `RandomWalkEqOracle`, `RandomWordEqOracle` |

**Sampling Frequency Tracking:**
- Each `Node` in `TraceTree` maintains `frequency_counter`
- `get_s_e_sampling_frequency()` ensures minimum sampling requirements
- Insufficient sampling can lead to incomplete models or non-convergence

Sources: [aalpy/learning_algs/non_deterministic/TraceTree.py:171-190](), [aalpy/utils/HelperFunctions.py:208-217]()

---

# Page: Passive Learning Algorithms

# Passive Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/learning_algs/general_passive/GeneralizedStateMerging.py](aalpy/learning_algs/general_passive/GeneralizedStateMerging.py)
- [aalpy/learning_algs/general_passive/GsmAlgorithms.py](aalpy/learning_algs/general_passive/GsmAlgorithms.py)
- [aalpy/learning_algs/general_passive/GsmNode.py](aalpy/learning_algs/general_passive/GsmNode.py)
- [aalpy/learning_algs/general_passive/Instrumentation.py](aalpy/learning_algs/general_passive/Instrumentation.py)
- [aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py](aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py)
- [aalpy/learning_algs/general_passive/__init__.py](aalpy/learning_algs/general_passive/__init__.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



This document covers AALpy's passive learning algorithms, which learn automaton models from pre-collected data rather than actively querying a system. These algorithms construct models from input-output traces, labeled sequences, or other recorded behavioral data.

For information about active learning approaches that query systems during learning, see [Active Learning Algorithms](#3). For stochastic learning specifically, see [Stochastic Learning](#3.2).

## Overview of Passive Learning

Passive learning algorithms construct automaton models by analyzing pre-existing datasets of system behavior. Unlike active learning, they do not interact with the system under learning during the learning process. Instead, they build a Prefix Tree Acceptor (PTA) from the data and then merge states according to various compatibility and scoring criteria.

## Generalized State Merging Framework

AALpy implements a unified Generalized State Merging (GSM) framework that underlies most passive learning algorithms. The framework follows a red-blue state merging approach where states are progressively promoted from blue (candidate) to red (accepted) or merged with existing red states.

```mermaid
graph TD
    Data["Input Data<br/>(traces, sequences)"] --> PTA["PTA Construction<br/>GsmNode.createPTA()"]
    PTA --> GSM["Generalized State Merging<br/>GeneralizedStateMerging.run()"]
    GSM --> RedBlue["Red-Blue Framework<br/>State Promotion/Merging"]
    RedBlue --> Scoring["Compatibility & Scoring<br/>ScoreCalculation"]
    Scoring --> Result["Learned Automaton"]
    
    GSM --> EDSM["run_EDSM()"]
    GSM --> KTails["run_k_tails()"]
    GSM --> AlergiaEDSM["run_Alergia_EDSM()"]
    
    subgraph "Core GSM Components"
        GsmNode["GsmNode<br/>State representation"]
        ScoreCalc["ScoreCalculation<br/>Compatibility functions"]
        Partitioning["Partitioning<br/>Merge candidates"]
    end
```

*Sources: aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:42-369, aalpy/learning_algs/general_passive/GsmNode.py:113-493*

## Algorithm Implementations

### GSM-Based Algorithms

The GSM framework provides three main algorithm implementations:

| Algorithm | Entry Point | Purpose | Automaton Types |
|-----------|------------|---------|-----------------|
| EDSM | `run_EDSM()` | Evidence-driven merging for deterministic models | DFA, Mealy, Moore |
| k-tails | `run_k_tails()` | Limited-depth compatibility checking | ONFSM, NDMoore |
| IoAlergia+EDSM | `run_Alergia_EDSM()` | Stochastic state merging with evidence | MDP, SMM, MC |

```mermaid
graph LR
    subgraph "EDSM Algorithm"
        EDSM_Entry["run_EDSM()"] --> EDSM_Score["EDSM Score Function<br/>nr_merged - nr_partitions"]
        EDSM_Score --> GSM_Det["run_GSM()<br/>deterministic mode"]
    end
    
    subgraph "k-tails Algorithm" 
        KTails_Entry["run_k_tails()"] --> KTails_Score["ScoreWithKTail<br/>k-depth compatibility"]
        KTails_Score --> GSM_NonDet["run_GSM()<br/>nondeterministic mode"]
    end
    
    subgraph "IoAlergia+EDSM"
        Alergia_Entry["run_Alergia_EDSM()"] --> Hoeffding["HoeffdingCompatibility<br/>Statistical testing"]
        Hoeffding --> GSM_Stoch["run_GSM()<br/>stochastic mode"]
    end
```

*Sources: aalpy/learning_algs/general_passive/GsmAlgorithms.py:12-171*

### RPNI Algorithm Family

The Regular Positive and Negative Inference (RPNI) algorithms learn from labeled sequences:

```mermaid
graph TD
    subgraph "RPNI Algorithms"
        RPNI_Basic["run_RPNI()"] --> RPNI_Data["Labeled sequences<br/>(inputs, label)"]
        RPNI_Active["run_active_RPNI()"] --> RPNI_Sampler["RandomWordSampler<br/>Active data collection"]
        RPNI_PAPNI["run_PAPNI()"] --> VPA_Learning["VPA Learning<br/>Pushdown automata"]
    end
    
    RPNI_Data --> StateTree["State Tree Construction"]
    RPNI_Sampler --> StateTree
    StateTree --> StateMerging["State Merging<br/>Positive/Negative consistency"]
    StateMerging --> DeterministicModel["DFA/Mealy/Moore/VPA"]
```

*Sources: Examples.py:845-947*

### Alergia Algorithm Family

The Alergia algorithms learn stochastic models using statistical compatibility testing:

```mermaid
graph TD
    subgraph "Alergia Variants"
        Alergia["run_Alergia()"] --> StochData["Stochastic traces<br/>Frequency counting"]
        JAlergia["run_JAlergia()"] --> JavaImpl["Java implementation<br/>External JAR"]
        ActiveAlergia["run_active_Alergia()"] --> ActiveSampling["Active sampling<br/>RandomWordSampler"]
    end
    
    StochData --> FreqAnalysis["Frequency Analysis"]
    JavaImpl --> FreqAnalysis
    ActiveSampling --> FreqAnalysis
    FreqAnalysis --> HoeffdingTest["Hoeffding Bound<br/>Statistical compatibility"]
    HoeffdingTest --> StochasticModel["MDP/SMM/MC"]
```

*Sources: Examples.py:695-843*

## Core Data Structures

### GsmNode

The `GsmNode` class serves as the fundamental data structure for representing states in the learning process:

```mermaid
graph TB
    subgraph "GsmNode Structure"
        GsmNode --> Transitions["transitions: defaultdict<br/>Input -> Output -> TransitionInfo"]
        GsmNode --> Predecessor["predecessor: GsmNode<br/>Parent in tree structure"]
        GsmNode --> AccessPair["prefix_access_pair<br/>(input, output) tuple"]
        
        Transitions --> TransitionInfo["TransitionInfo<br/>target, count, original_target, original_count"]
    end
    
    subgraph "Key Methods"
        CreatePTA["createPTA()<br/>Build from data"]
        ToAutomaton["to_automaton()<br/>Convert to AALpy model"]
        AddTrace["add_trace()<br/>Process IO traces"]
        AddLabeled["add_labeled_sequence()<br/>Process labeled data"]
    end
```

*Sources: aalpy/learning_algs/general_passive/GsmNode.py:113-493*

### Data Format Support

AALpy supports multiple data formats for passive learning:

| Format | Description | Example | Used By |
|--------|-------------|---------|---------|
| `io_traces` | Input-output pairs | `[[(i1,o1), (i2,o2)], ...]` | GSM, Alergia |
| `labeled_sequences` | Input sequences with final label | `[([i1,i2,i3], label), ...]` | EDSM, RPNI |
| `traces` | Output-only sequences | `[[o1,o2,o3], ...]` | Markov chains |
| `tree` | Pre-built GsmNode tree | `GsmNode object` | Direct GSM |

*Sources: aalpy/learning_algs/general_passive/GsmNode.py:57-97*

## Entry Points and Usage

### Primary Function Calls

The main entry points for passive learning are:

```mermaid
graph LR
    subgraph "Entry Points"
        run_GSM["run_GSM()<br/>Core framework"]
        run_EDSM["run_EDSM()<br/>Deterministic FSM"]
        run_k_tails["run_k_tails()<br/>Non-deterministic FSM"] 
        run_RPNI["run_RPNI()<br/>Labeled sequences"]
        run_Alergia["run_Alergia()<br/>Stochastic models"]
        run_JAlergia["run_JAlergia()<br/>Java implementation"]
    end
    
    run_GSM --> GeneralizedStateMerging["GeneralizedStateMerging class"]
    run_EDSM --> run_GSM
    run_k_tails --> run_GSM
    run_RPNI --> "Direct implementation"
    run_Alergia --> "Direct implementation"
    run_JAlergia --> "External JAR execution"
```

*Sources: aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:304-369, aalpy/learning_algs/general_passive/GsmAlgorithms.py:12-171*

### Configuration Parameters

Key configuration options for the GSM framework:

| Parameter | Values | Purpose |
|-----------|--------|---------|
| `output_behavior` | `"moore"`, `"mealy"` | Output emission model |
| `transition_behavior` | `"deterministic"`, `"nondeterministic"`, `"stochastic"` | Transition type |
| `score_calc` | `ScoreCalculation` object | Compatibility and scoring |
| `compatibility_on_pta` | Boolean | Evaluate on PTA vs hypothesis |
| `compatibility_on_futures` | Boolean | Future-based compatibility |
| `data_format` | Format string | Input data interpretation |

*Sources: aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:43-84*

## Score Functions and Compatibility

The framework uses pluggable scoring mechanisms:

```mermaid
graph TD
    subgraph "Score Calculation System"
        ScoreCalc["ScoreCalculation<br/>Base class"]
        LocalCompat["local_compatibility()<br/>Node-level checks"]
        ScoreFunc["score_function()<br/>Partition scoring"]
        
        ScoreCalc --> Hoeffding["hoeffding_compatibility()<br/>Statistical testing"]
        ScoreCalc --> EDSM_Score["EDSM_score<br/>Evidence counting"]
        ScoreCalc --> KTail_Score["ScoreWithKTail<br/>Depth-limited checking"]
    end
    
    subgraph "Compatibility Types"
        MooreCompat["moore_compatible()<br/>Output consistency"]
        DetCompat["deterministic_compatible()<br/>Transition determinism"]
        StatCompat["Statistical compatibility<br/>Hoeffding bounds"]
    end
```

*Sources: aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py:11-226*

---

# Page: Generalized State Merging Framework

# Generalized State Merging Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/learning_algs/general_passive/GeneralizedStateMerging.py](aalpy/learning_algs/general_passive/GeneralizedStateMerging.py)
- [aalpy/learning_algs/general_passive/GsmAlgorithms.py](aalpy/learning_algs/general_passive/GsmAlgorithms.py)
- [aalpy/learning_algs/general_passive/GsmNode.py](aalpy/learning_algs/general_passive/GsmNode.py)
- [aalpy/learning_algs/general_passive/Instrumentation.py](aalpy/learning_algs/general_passive/Instrumentation.py)
- [aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py](aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py)
- [aalpy/learning_algs/general_passive/__init__.py](aalpy/learning_algs/general_passive/__init__.py)

</details>



This document covers AALpy's Generalized State Merging (GSM) framework, a flexible foundation for passive automata learning algorithms that learn from pre-collected behavioral data. The framework implements the red-blue state merging paradigm and serves as the basis for several specific algorithms including EDSM, k-tails, and Alergia variants.

For active learning algorithms that interact with systems during learning, see [Active Learning Algorithms](#3). For documentation of specific passive algorithms built on this framework, see [RPNI Algorithm Family](#4.2) and [Alergia for Stochastic Models](#4.3).

## Framework Overview

The GSM framework provides a unified approach to passive learning through state merging. It constructs a Prefix Tree Automaton (PTA) from training data, then iteratively merges states using compatibility tests and scoring functions to produce a minimal automaton consistent with the observed behavior.

### Red-Blue Framework Architecture

The framework follows the classic red-blue state merging approach where states are categorized and processed systematically:

```mermaid
graph TD
    subgraph "Data Input"
        IOTRACES["io_traces<br/>[(i,o), (i,o), ...]"]
        LABELSEQ["labeled_sequences<br/>[([i,i,...], label), ...]"]
        TRACES["traces<br/>[o, o, o, ...]"]
    end
    
    subgraph "PTA Construction"
        GSMNODE["GsmNode.createPTA()<br/>Build Prefix Tree"]
        PTA["Prefix Tree Automaton<br/>Tree-shaped GsmNode structure"]
    end
    
    subgraph "Red-Blue Framework"
        REDSTATES["Red States<br/>Finalized states"]
        BLUESTATES["Blue States<br/>Merge candidates"]
        PARTITION["Partitioning<br/>Evaluate merge effects"]
        SCORETEST["ScoreCalculation<br/>Compatibility & scoring"]
    end
    
    subgraph "Merge Decision"
        MERGE["Merge compatible states"]
        PROMOTE["Promote incompatible to red"]
    end
    
    subgraph "Output"
        AUTOMATON["Final Automaton<br/>DFA, Mealy, Moore, MDP, etc."]
    end

    IOTRACES --> GSMNODE
    LABELSEQ --> GSMNODE
    TRACES --> GSMNODE
    
    GSMNODE --> PTA
    PTA --> REDSTATES
    REDSTATES --> BLUESTATES
    BLUESTATES --> PARTITION
    PARTITION --> SCORETEST
    SCORETEST --> MERGE
    SCORETEST --> PROMOTE
    MERGE --> REDSTATES
    PROMOTE --> REDSTATES
    REDSTATES --> AUTOMATON
```

**Sources:** [aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:94-200](), [aalpy/learning_algs/general_passive/GsmNode.py:426-449]()

## Core Components

### GeneralizedStateMerging Class

The main framework class that orchestrates the learning process:

```mermaid
graph TD
    subgraph "GeneralizedStateMerging Configuration"
        OUTPUTBEH["output_behavior<br/>moore | mealy"]
        TRANSBEH["transition_behavior<br/>deterministic | stochastic | nondeterministic"]
        SCORECALC["score_calc<br/>ScoreCalculation instance"]
        NODEORDER["node_order<br/>State processing order"]
    end
    
    subgraph "Processing Options"
        PTAPREPROC["pta_preprocessing<br/>PTA transformation"]
        POSTPROC["postprocessing<br/>Final model transformation"]
        COMPATPTA["compatibility_on_pta<br/>Test on original PTA"]
        COMPATFUTURES["compatibility_on_futures<br/>Test future behaviors"]
    end
    
    subgraph "Algorithm Control"
        MINBLUE["consider_only_min_blue<br/>Optimization flag"]
        DEPTHFIRST["depth_first<br/>Search strategy"]
    end
    
    subgraph "Core Method"
        RUN["run(data, instrumentation)<br/>Main learning algorithm"]
    end
    
    OUTPUTBEH --> RUN
    TRANSBEH --> RUN
    SCORECALC --> RUN
    NODEORDER --> RUN
    PTAPREPROC --> RUN
    POSTPROC --> RUN
    COMPATPTA --> RUN
    COMPATFUTURES --> RUN
    MINBLUE --> RUN
    DEPTHFIRST --> RUN
```

**Sources:** [aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:42-84](), [aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:304-368]()

### GsmNode Data Structure

The core data structure representing states in the automaton being learned:

| Property | Type | Purpose |
|----------|------|---------|
| `transitions` | `Dict[Any, Dict[Any, TransitionInfo]]` | Input→Output→Target mappings with counts |
| `predecessor` | `GsmNode` | Parent state for prefix reconstruction |
| `prefix_access_pair` | `Tuple[Any, Any]` | (input, output) pair to reach this state |

Key methods include:

- `createPTA()`: Static method to build PTA from various data formats
- `get_prefix()`: Reconstruct access sequence to this state
- `is_deterministic()`: Check if subtree represents deterministic behavior
- `to_automaton()`: Convert to final AALpy automaton type

**Sources:** [aalpy/learning_algs/general_passive/GsmNode.py:113-130](), [aalpy/learning_algs/general_passive/GsmNode.py:426-449](), [aalpy/learning_algs/general_passive/GsmNode.py:241-303]()

### ScoreCalculation Framework

Configurable compatibility testing and merge scoring:

```mermaid
graph TD
    subgraph "Base ScoreCalculation"
        LOCALCOMPAT["local_compatibility(a, b)<br/>Test if states can merge"]
        SCOREFUNCTION["score_function(partition)<br/>Rate merge quality"]
        RESET["reset()<br/>Initialize for new merge evaluation"]
    end
    
    subgraph "Compatibility Functions"
        HOEFFDING["hoeffding_compatibility(eps)<br/>Statistical test for stochastic data"]
        DETCOMPAT["deterministic_compatible<br/>Test output compatibility"]
        MOORECOMPAT["moore_compatible<br/>Test state output compatibility"]
    end
    
    subgraph "Score Functions"
        EDSMCORE["EDSM_score<br/>Evidence-driven scoring"]
        AICSCORE["AIC_score<br/>Information criterion"]
        FREQSCORE["EDSM_frequency_score<br/>Evidence frequency based"]
    end
    
    subgraph "Composite Scores"
        KTAILSCORE["ScoreWithKTail<br/>Limit compatibility depth"]
        SINKSCORE["ScoreWithSinks<br/>Handle sink states"]
        COMBINATOR["ScoreCombinator<br/>Combine multiple scores"]
    end
    
    LOCALCOMPAT --> HOEFFDING
    LOCALCOMPAT --> DETCOMPAT
    LOCALCOMPAT --> MOORECOMPAT
    
    SCOREFUNCTION --> EDSMCORE
    SCOREFUNCTION --> AICSCORE
    SCOREFUNCTION --> FREQSCORE
    
    LOCALCOMPAT --> KTAILSCORE
    SCOREFUNCTION --> KTAILSCORE
    LOCALCOMPAT --> SINKSCORE
    SCOREFUNCTION --> SINKSCORE
    LOCALCOMPAT --> COMBINATOR
    SCOREFUNCTION --> COMBINATOR
```

**Sources:** [aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py:11-38](), [aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py:40-61](), [aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py:198-226]()

## Supported Data Formats

The framework supports multiple input data formats through automatic detection:

| Format | Description | Example Structure | Use Case |
|--------|-------------|-------------------|----------|
| `io_traces` | Input-output traces | `[[(i,o), (i,o), ...], ...]` | General learning from execution traces |
| `labeled_sequences` | Input sequences with final labels | `[([i,i,...], label), ...]` | Classification/DFA learning |
| `traces` | Output-only sequences | `[[o,o,...], ...]` | Learning from observed outputs only |
| `tree` | Pre-built GsmNode tree | `GsmNode` instance | Direct tree manipulation |

The `detect_data_format()` function automatically identifies the format, or it can be specified explicitly.

**Sources:** [aalpy/learning_algs/general_passive/GsmNode.py:57-97](), [aalpy/learning_algs/general_passive/GsmNode.py:426-449]()

## Built-in Algorithms

### EDSM (Evidence-Driven State Merging)

Implements the EDSM algorithm using the GSM framework:

```mermaid
graph TD
    subgraph "run_EDSM Configuration"
        DATA["data: labeled_sequences<br/>[([inputs], label), ...]"]
        AUTOTYPE["automaton_type<br/>dfa | mealy | moore"]
        INCOMPLETENESS["input_completeness<br/>None | sink_state | self_loop"]
    end
    
    subgraph "EDSM Implementation"
        EDSMFUNC["EDSM_score function<br/>nr_merged - nr_partitions"]
        SCORECALC["ScoreCalculation(EDSM_score)"]
        RUNGSM["run_GSM with deterministic behavior"]
    end
    
    subgraph "Post-processing"
        DFACONV["dfa_from_moore conversion<br/>(if automaton_type == 'dfa')"]
        INPUTCOMP["make_input_complete<br/>(if specified)"]
    end
    
    DATA --> RUNGSM
    AUTOTYPE --> RUNGSM
    EDSMFUNC --> SCORECALC
    SCORECALC --> RUNGSM
    RUNGSM --> DFACONV
    DFACONV --> INPUTCOMP
    INCOMPLETENESS --> INPUTCOMP
```

**Sources:** [aalpy/learning_algs/general_passive/GsmAlgorithms.py:12-60]()

### k-tails Algorithm

Implements k-tails using compatibility depth limiting:

```mermaid
graph TD
    subgraph "run_k_tails Configuration"
        DATA_KT["data: io_traces<br/>Input-output execution traces"]
        AUTOTYPE_KT["automaton_type<br/>mealy | moore"]
        K["k: int<br/>Maximum compatibility check depth"]
    end
    
    subgraph "k-tails Implementation"
        KTAILSCORE_IMPL["ScoreWithKTail wrapper<br/>Limits depth to k"]
        DETCOMPAT_IMPL["deterministic_compatible base<br/>Deterministic compatibility test"]
        NONDETSM["nondeterministic transition_behavior<br/>Allows multiple transitions"]
    end
    
    DATA_KT --> NONDETSM
    K --> KTAILSCORE_IMPL
    DETCOMPAT_IMPL --> KTAILSCORE_IMPL
    KTAILSCORE_IMPL --> NONDETSM
    AUTOTYPE_KT --> NONDETSM
```

**Sources:** [aalpy/learning_algs/general_passive/GsmAlgorithms.py:63-113](), [aalpy/learning_algs/general_passive/ScoreFunctionsGSM.py:63-86]()

### Alergia with EDSM

Combines stochastic compatibility testing with EDSM scoring:

```mermaid
graph TD
    subgraph "run_Alergia_EDSM"
        STOCHDATA["data: stochastic traces<br/>MDP, SMM, or MC traces"]
        EPS["eps: float<br/>Statistical significance level"]
        STOCHTYPE["automaton_type<br/>mdp | smm | mc"]
    end
    
    subgraph "IOAlergiaWithEDSM Score"
        HOEFFDINGTEST["hoeffding_compatibility(eps)<br/>Statistical compatibility test"]
        EVIDENCECOUNT["evidence counter<br/>Track compatibility tests performed"]
        EVIDENCESCORE["score_function returns evidence<br/>EDSM-style scoring"]
    end
    
    subgraph "Stochastic Learning"
        STOCHBEHAVIOR["stochastic transition_behavior"]
        PTACOMPAT["compatibility_on_pta=True"]
        FUTURESCOMPAT["compatibility_on_futures=True"]
    end
    
    STOCHDATA --> STOCHBEHAVIOR
    EPS --> HOEFFDINGTEST
    HOEFFDINGTEST --> EVIDENCECOUNT
    EVIDENCECOUNT --> EVIDENCESCORE
    EVIDENCESCORE --> STOCHBEHAVIOR
    STOCHTYPE --> STOCHBEHAVIOR
    PTACOMPAT --> STOCHBEHAVIOR
    FUTURESCOMPAT --> STOCHBEHAVIOR
```

**Sources:** [aalpy/learning_algs/general_passive/GsmAlgorithms.py:116-171]()

## Usage Patterns

### Basic GSM Usage

The main entry point is the `run_GSM` function:

```python
# Basic deterministic learning
learned_model = run_GSM(
    data=training_data,
    output_behavior="moore",
    transition_behavior="deterministic", 
    score_calc=ScoreCalculation(score_function=my_score_function)
)
```

### Advanced Configuration

For specialized scenarios, direct `GeneralizedStateMerging` class usage provides maximum flexibility:

```python
gsm = GeneralizedStateMerging(
    output_behavior="mealy",
    transition_behavior="stochastic",
    score_calc=hoeffding_compatibility(0.05),
    compatibility_on_futures=True,
    node_order=custom_ordering_function
)
result = gsm.run(data, instrumentation=ProgressReport(2))
```

**Sources:** [aalpy/learning_algs/general_passive/GeneralizedStateMerging.py:304-368]()

### Instrumentation and Debugging

The framework supports instrumentation for progress monitoring and debugging:

| Class | Purpose |
|-------|---------|
| `ProgressReport` | Print learning progress and statistics |
| `MergeViolationDebugger` | Compare against ground truth for debugging |
| Custom `Instrumentation` | Implement custom logging/monitoring |

**Sources:** [aalpy/learning_algs/general_passive/Instrumentation.py:9-68](), [aalpy/learning_algs/general_passive/Instrumentation.py:70-112]()

---

# Page: RPNI Algorithm Family

# RPNI Algorithm Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/learning_algs/__init__.py](aalpy/learning_algs/__init__.py)
- [aalpy/learning_algs/deterministic_passive/RPNI.py](aalpy/learning_algs/deterministic_passive/RPNI.py)
- [aalpy/learning_algs/deterministic_passive/rpni_helper_functions.py](aalpy/learning_algs/deterministic_passive/rpni_helper_functions.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



The RPNI (Regular Positive and Negative Inference) Algorithm Family provides passive learning algorithms for deterministic automata from labeled training data. This family includes classical RPNI for regular languages, PAPNI for pushdown automata, and active variants that combine passive data with online queries.

For active learning algorithms that interact with a system under learning, see [Active Learning Algorithms](#3). For other passive learning approaches like Alergia for stochastic models, see [Alergia for Stochastic Models](#4.3).

## Algorithm Overview and Entry Points

The RPNI family consists of three main algorithms accessible through dedicated entry point functions:

```mermaid
graph TD
    subgraph "RPNI Entry Points"
        runRPNI["run_RPNI<br/>Classical RPNI"]
        runPAPNI["run_PAPNI<br/>Pushdown RPNI"]
        runActiveRPNI["run_active_RPNI<br/>Active RPNI"]
    end
    
    subgraph "Target Automata"
        DFA["DFA<br/>Deterministic Finite Automata"]
        MEALY["Mealy Machines<br/>Output on transitions"]
        MOORE["Moore Machines<br/>Output on states"]
        VPA["VPA<br/>Visibly Pushdown Automata"]
    end
    
    subgraph "Implementation Variants"
        CLASSIC["ClassicRPNI<br/>Original algorithm"]
        GSM["GsmRPNI<br/>Generalized State Merging"]
        EDSM["EDSM<br/>Evidence-Driven State Merging"]
    end
    
    runRPNI --> DFA
    runRPNI --> MEALY
    runRPNI --> MOORE
    runPAPNI --> VPA
    runActiveRPNI --> MEALY
    
    runRPNI --> CLASSIC
    runRPNI --> GSM
    runPAPNI --> GSM
    runPAPNI --> EDSM
```

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:8-57](), [aalpy/learning_algs/__init__.py:11-12]()

### Main Entry Functions

| Function | Purpose | Supported Types |
|----------|---------|-----------------|
| `run_RPNI` | Learn deterministic automata from labeled data | DFA, Mealy, Moore |
| `run_PAPNI` | Learn pushdown automata from balanced sequences | VPA, SEVPA |
| `run_active_RPNI` | Combine passive data with active queries | Mealy, Moore, DFA |

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:8-9](), [aalpy/learning_algs/deterministic_passive/RPNI.py:59](), [Examples.py:920-947]()

## Data Format and Preprocessing

RPNI algorithms expect training data in a specific format depending on the target automaton type:

```mermaid
graph TD
    subgraph "Input Data Formats"
        DFADATA["DFA Data<br/>((sequence), boolean)"]
        MOOREDATA["Moore Data<br/>((sequence), output)"]
        MEALYDATA["Mealy Data<br/>((prefix), last_output)"]
        VPADATA["VPA Data<br/>((balanced_seq), boolean)"]
    end
    
    subgraph "Preprocessing Steps"
        PTA["Prefix Tree Acceptor<br/>createPTA()"]
        STACK["Stack Tracking<br/>for VPA sequences"]
        CONVERT["Format Conversion<br/>convert_i_o_traces_for_RPNI()"]
    end
    
    subgraph "Core Data Structures"
        RPNINODE["RpniNode<br/>Tree node with output"]
        CHILDREN["children dict<br/>transitions"]
        OUTPUT["output<br/>state/transition labels"]
    end
    
    DFADATA --> PTA
    MOOREDATA --> PTA
    MEALYDATA --> PTA
    VPADATA --> STACK
    STACK --> PTA
    
    PTA --> RPNINODE
    RPNINODE --> CHILDREN
    RPNINODE --> OUTPUT
```

**Sources:** [aalpy/learning_algs/deterministic_passive/rpni_helper_functions.py:74-98](), [aalpy/utils/HelperFunctions.py:282-301]()

### Data Requirements

- **DFA Learning**: Sequences with boolean labels indicating acceptance
- **Mealy Learning**: Input-output traces must be prefix-closed for deterministic inference
- **Moore Learning**: Sequences with output labels for final states
- **VPA Learning**: Sequences must be balanced (equal calls and returns)

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:18-19](), [aalpy/learning_algs/deterministic_passive/RPNI.py:85-87]()

## Core Algorithm Implementations

The RPNI family uses different state merging strategies implemented in separate classes:

```mermaid
graph TD
    subgraph "Algorithm Selection"
        RPNI["run_RPNI()"]
        ALGORITHM["algorithm parameter"]
        CLASSIC_CHOICE["'classic'"]
        GSM_CHOICE["'gsm'"]
    end
    
    subgraph "Implementation Classes"
        CLASSICRPNI["ClassicRPNI<br/>Original RPNI algorithm"]
        GSMRPNI["GsmRPNI<br/>Generalized State Merging"]
    end
    
    subgraph "Core Process Flow"
        CREATEPTA["createPTA()<br/>Build prefix tree"]
        CHECKCOMPAT["compatible_outputs()<br/>Merge compatibility"]
        STATEMERGE["State Merging<br/>Red-Blue algorithm"]
        TOAUTOMATON["to_automaton()<br/>Final construction"]
    end
    
    RPNI --> ALGORITHM
    ALGORITHM --> CLASSIC_CHOICE
    ALGORITHM --> GSM_CHOICE
    CLASSIC_CHOICE --> CLASSICRPNI
    GSM_CHOICE --> GSMRPNI
    
    CLASSICRPNI --> CREATEPTA
    GSMRPNI --> CREATEPTA
    CREATEPTA --> CHECKCOMPAT
    CHECKCOMPAT --> STATEMERGE
    STATEMERGE --> TOAUTOMATON
```

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:34-37](), [aalpy/learning_algs/deterministic_passive/rpni_helper_functions.py:36-46]()

### RpniNode Structure

The `RpniNode` class represents states in the prefix tree and merged automaton:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `output` | Various | State output (Moore/DFA) or transition outputs (Mealy) |
| `children` | dict | Outgoing transitions keyed by input symbols |
| `prefix` | tuple | Access sequence from root |
| `type` | str | Automaton type ('dfa', 'moore', 'mealy') |

**Sources:** [aalpy/learning_algs/deterministic_passive/rpni_helper_functions.py:6-17]()

## Integration with Active Learning

RPNI integrates with active learning through the `run_active_RPNI` function that combines passive training data with online queries:

```mermaid
graph TD
    subgraph "Active RPNI Architecture"
        PASSIVEDATA["Passive Training Data<br/>Initial sequences"]
        SUL["System Under Learning<br/>AutomatonSUL"]
        SAMPLER["RandomWordSampler<br/>Query generation"]
    end
    
    subgraph "Iterative Process"
        INITRPNI["Initial RPNI<br/>from passive data"]
        GENQUERIES["Generate Queries<br/>sampler strategy"]
        QUERYEXEC["Execute Queries<br/>SUL interaction"]
        UPDATERP
        ["Update Model<br/>merge new data"]
    end
    
    subgraph "Termination"
        MAXITER["Max Iterations<br/>n_iter parameter"]
        FINALMODEL["Final Automaton<br/>Deterministic model"]
    end
    
    PASSIVEDATA --> INITRPNI
    SUL --> QUERYEXEC
    SAMPLER --> GENQUERIES
    INITRPNI --> GENQUERIES
    GENQUERIES --> QUERYEXEC
    QUERYEXEC --> UPDATERP
    UPDATERP --> GENQUERIES
    UPDATERP --> MAXITER
    MAXITER --> FINALMODEL
```

**Sources:** [Examples.py:920-947](), [aalpy/learning_algs/deterministic_passive/active_RPNI.py:1-50]()

## Usage Examples and Patterns

### Basic RPNI Example

```python
# Example from Examples.py:845-857
data = [(('a', 'a', 'a'), True),
        (('a', 'a', 'b', 'a'), True),
        (('b', 'b', 'a'), True),
        (('b', 'b', 'a', 'b', 'a'), True),
        (('a',), False),
        (('b', 'b'), False),
        (('a', 'a', 'b'), False),
        (('a', 'b', 'a'), False)]

from aalpy.learning_algs import run_RPNI
model = run_RPNI(data, automaton_type='dfa')
```

**Sources:** [Examples.py:845-857]()

### Mealy Machine Learning

For Mealy machines, training data must include all prefixes with their corresponding outputs:

```python
# Generate prefix-closed data for Mealy learning
from aalpy.utils.HelperFunctions import all_prefixes
for prefix in all_prefixes(random_seq):
    output = model.compute_output_seq(model.initial_state, prefix)[-1]
    data.append((prefix, output))

rpni_model = run_RPNI(data, automaton_type='mealy', print_info=True)
```

**Sources:** [Examples.py:910-915](), [aalpy/utils/HelperFunctions.py:26-37]()

### PAPNI for Pushdown Automata

PAPNI extends RPNI to learn Visibly Pushdown Automata by tracking stack operations:

```python
# VPA alphabet defines call, return, and internal symbols
from aalpy.learning_algs import run_PAPNI

learned_vpa = run_PAPNI(data, vpa_alphabet, 
                        algorithm='edsm', 
                        print_info=True)
```

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:83-105]()

## Model Completeness and Validation

RPNI may produce input-incomplete models that can be completed using utility functions:

```mermaid
graph TD
    subgraph "Completeness Options"
        INCOMPLETE["Learned Model<br/>May be input incomplete"]
        SINKSTATE["'sink_state'<br/>Add sink for undefined inputs"]
        SELFLOOP["'self_loop'<br/>Loop undefined inputs"]
        NONE["None<br/>Keep incomplete"]
    end
    
    subgraph "Validation Process"
        EQORACLE["StatePrefixEqOracle<br/>Equivalence checking"]
        CEXFOUND["Counterexample<br/>Differences detected"]
        VALIDATION["Model Validation<br/>Against original system"]
    end
    
    INCOMPLETE --> SINKSTATE
    INCOMPLETE --> SELFLOOP
    INCOMPLETE --> NONE
    
    SINKSTATE --> VALIDATION
    SELFLOOP --> VALIDATION
    NONE --> VALIDATION
    
    VALIDATION --> EQORACLE
    EQORACLE --> CEXFOUND
```

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:46-55](), [Examples.py:879-889]()

The learned models can be validated against the original system using equivalence oracles to detect potential issues with incomplete training data or algorithmic limitations.

**Sources:** [aalpy/learning_algs/deterministic_passive/RPNI.py:21-28](), [aalpy/utils/HelperFunctions.py:220-279]()

---

# Page: Alergia for Stochastic Models

# Alergia for Stochastic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Benchmarking/passive_mdp_vs_smm.py](Benchmarking/passive_mdp_vs_smm.py)
- [Examples.py](Examples.py)
- [aalpy/learning_algs/stochastic_passive/ActiveAleriga.py](aalpy/learning_algs/stochastic_passive/ActiveAleriga.py)
- [aalpy/learning_algs/stochastic_passive/Alergia.py](aalpy/learning_algs/stochastic_passive/Alergia.py)
- [aalpy/learning_algs/stochastic_passive/CompatibilityChecker.py](aalpy/learning_algs/stochastic_passive/CompatibilityChecker.py)
- [aalpy/learning_algs/stochastic_passive/FPTA.py](aalpy/learning_algs/stochastic_passive/FPTA.py)
- [aalpy/utils/DataHandler.py](aalpy/utils/DataHandler.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)
- [jAlergia/alergia.jar](jAlergia/alergia.jar)

</details>



This page covers AALpy's implementation of the Alergia algorithm family for passive learning of stochastic automata. Alergia learns Markov Decision Processes (MDPs), Stochastic Mealy Machines (SMMs), and Markov Chains (MCs) from pre-collected execution traces. For active learning of stochastic models, see [Stochastic Learning](#3.2). For other passive learning approaches, see [Generalized State Merging Framework](#4.1) and [RPNI Algorithm Family](#4.2).

## Algorithm Overview

Alergia is a passive learning algorithm that constructs stochastic automata by building a Frequency Prefix Tree Acceptor (FPTA) from training data, then iteratively merging statistically compatible states. The algorithm uses the Hoeffding bound for statistical compatibility testing by default, ensuring that merged states have similar probability distributions with high confidence.

### Core Algorithm Flow

```mermaid
flowchart TD
    A["Input Data<br/>(Execution Traces)"] --> B["create_fpta()"]
    B --> C["FPTA Construction<br/>(AlergiaPtaNode tree)"]
    C --> D["Initialize RED/BLUE sets"]
    D --> E["Select minimal BLUE state"]
    E --> F{"Compatible with<br/>any RED state?"}
    F -->|Yes| G["merge() states"]
    F -->|No| H["Add to RED set"]
    G --> I["Update successors"]
    H --> I
    I --> J{"More BLUE<br/>states?"}
    J -->|Yes| E
    J -->|No| K["normalize() probabilities"]
    K --> L["to_automaton()"]
    L --> M["Learned Stochastic Automaton"]
```

**Sources:** [aalpy/learning_algs/stochastic_passive/Alergia.py:73-113](), [aalpy/learning_algs/stochastic_passive/FPTA.py:53-88]()

## Core Components

### Entry Points and Algorithms

```mermaid
graph LR
    subgraph "Python Implementation"
        A["run_Alergia()"] --> B["Alergia class"]
        C["run_active_Alergia()"] --> D["RandomWordSampler"]
        D --> A
    end
    
    subgraph "Java Implementation"  
        E["run_JAlergia()"] --> F["JAlergia JAR"]
    end
    
    subgraph "Target Automata"
        G["MDP<br/>(Mdp, MdpState)"]
        H["SMM<br/>(StochasticMealyMachine, StochasticMealyState)"]
        I["MC<br/>(MarkovChain, McState)"]
    end
    
    A --> G
    A --> H  
    A --> I
    E --> G
    E --> H
    E --> I
```

**Sources:** [aalpy/learning_algs/stochastic_passive/Alergia.py:165-196](), [aalpy/learning_algs/stochastic_passive/Alergia.py:199-268](), [aalpy/learning_algs/stochastic_passive/ActiveAleriga.py:55-87]()

### Algorithm Core Architecture

```mermaid
classDiagram
    class Alergia {
        +automaton_type: str
        +diff_checker: CompatibilityChecker
        +fpta: AlergiaPtaNode
        +compatibility_test(a, b) bool
        +merge(red_state, blue_state)
        +fold(red, blue)
        +run() Automaton
        +normalize(red)
        +to_automaton(red) Automaton
    }
    
    class AlergiaPtaNode {
        +prefix: tuple
        +output: object
        +input_frequency: dict
        +children: dict
        +original_input_frequency: dict
        +original_children: dict
        +successors() list
        +get_input_frequency(input) int
    }
    
    class HoeffdingCompatibility {
        +eps: float
        +log_term: float
        +hoeffding_bound(a, b) bool
        +are_states_different(a, b) bool
    }
    
    class CompatibilityChecker {
        <<abstract>>
        +are_states_different(a, b) bool*
    }
    
    Alergia --> AlergiaPtaNode : creates FPTA
    Alergia --> HoeffdingCompatibility : uses
    HoeffdingCompatibility --|> CompatibilityChecker
    AlergiaPtaNode --> AlergiaPtaNode : tree structure
```

**Sources:** [aalpy/learning_algs/stochastic_passive/Alergia.py:13-163](), [aalpy/learning_algs/stochastic_passive/FPTA.py:4-88](), [aalpy/learning_algs/stochastic_passive/CompatibilityChecker.py:14-50]()

## Data Formats and Requirements

### Expected Data Structures

| Automaton Type | Data Format | Example |
|----------------|-------------|---------|
| **Markov Chain** | `[[output1, output2, ...], ...]` | `[['A', 'B', 'A'], ['A', 'C', 'B']]` |
| **MDP** | `[[initial_output, (input, output), ...], ...]` | `[['s0', ('go', 's1'), ('stop', 's0')], ...]` |
| **SMM** | `[[(input, output), (input, output), ...], ...]` | `[[('coin', 'heads'), ('coin', 'tails')], ...]` |

### Data Processing Pipeline

```mermaid
flowchart LR
    A["Raw Data"] --> B{"Automaton Type?"}
    B -->|MC| C["create_fpta()<br/>seq_iter_index=1"]
    B -->|MDP| D["create_fpta()<br/>seq_iter_index=1<br/>output=el[1]"]
    B -->|SMM| E["create_fpta()<br/>seq_iter_index=0<br/>output=None"]
    C --> F["AlergiaPtaNode Tree"]
    D --> F
    E --> F
    F --> G["Statistical Merging"]
    G --> H["Learned Automaton"]
```

**Sources:** [aalpy/learning_algs/stochastic_passive/FPTA.py:53-88](), [aalpy/learning_algs/stochastic_passive/Alergia.py:9-10]()

## Usage Patterns

### Basic Alergia Usage

The primary entry point is `run_Alergia()` which accepts data and learning parameters:

```python
# Key parameters
data          # Training sequences in appropriate format
automaton_type # 'mdp', 'smm', or 'mc'
eps           # Statistical threshold (default 0.05, or 'auto')
compatibility_checker # Custom checker (HoeffdingCompatibility by default)
```

### Example Usage from Codebase

The codebase provides several example patterns:

| Example Pattern | Function | Automaton Type |
|----------------|----------|----------------|
| **Random MDP** | `alergia_mdp_example()` | MDP |
| **Random SMM** | `alergia_smm_example()` | SMM |
| **Markov Chain with File I/O** | `alergia_mc_example_with_loaded_data()` | MC |
| **Java Implementation** | `jAlergiaExample()` | MDP/SMM/MC |
| **Active Learning** | `active_alergia_example()` | MDP |

**Sources:** [Examples.py:695-797](), [Examples.py:800-814](), [Examples.py:817-843]()

### Advanced Features

#### Active Alergia

The `run_active_Alergia()` function implements an iterative approach that learns an initial model, samples additional data using the current hypothesis, and refines the model:

```mermaid
sequenceDiagram
    participant Data as "Training Data"
    participant Alergia as "run_active_Alergia()"
    participant SUL as "System Under Learning"
    participant Sampler as "RandomWordSampler"
    
    loop n_iter times
        Alergia->>Alergia: model = run_Alergia(data)
        Alergia->>Sampler: sample(sul, model)
        Sampler->>SUL: query random walks
        SUL-->>Sampler: execution traces
        Sampler-->>Alergia: new_samples
        Alergia->>Data: extend(new_samples)
    end
```

**Sources:** [aalpy/learning_algs/stochastic_passive/ActiveAleriga.py:55-87](), [aalpy/learning_algs/stochastic_passive/ActiveAleriga.py:30-52]()

#### Java Implementation

The `run_JAlergia()` function provides access to a Java implementation with potentially better performance characteristics:

```python
# Supports both file paths and direct data
path_to_data_file  # Path to data file or list of sequences  
path_to_jAlergia_jar  # Path to alergia.jar
heap_memory       # Java heap size (default '-Xmx2048M')
```

**Sources:** [aalpy/learning_algs/stochastic_passive/Alergia.py:199-268](), [jAlergia/alergia.jar:1-86]()

### Statistical Compatibility Testing

The algorithm uses `HoeffdingCompatibility` by default, which implements the Hoeffding bound test for comparing probability distributions:

- **Epsilon parameter**: Controls statistical significance (smaller = more conservative)
- **Auto epsilon**: Automatically computed as `10 / total_steps` when `eps='auto'`
- **Custom checkers**: Implement `CompatibilityChecker` interface for domain-specific compatibility logic

**Sources:** [aalpy/learning_algs/stochastic_passive/CompatibilityChecker.py:14-50](), [aalpy/learning_algs/stochastic_passive/Alergia.py:20-22]()

## Data Preprocessing Utilities

### Tokenizers for File-Based Data

AALpy provides specialized tokenizers for different data formats:

| Tokenizer Class | Use Case | Data Format |
|----------------|----------|-------------|
| **CharacterTokenizer** | Markov Chains | Each character is a symbol |
| **DelimiterTokenizer** | General sequences | Delimiter-separated symbols |
| **IODelimiterTokenizer** | MDPs | Input/output pairs with separators |

**Sources:** [aalpy/utils/DataHandler.py:15-74]()

---

# Page: Automaton Types Reference

# Automaton Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/Dfa.py](aalpy/automata/Dfa.py)
- [aalpy/automata/MarkovChain.py](aalpy/automata/MarkovChain.py)
- [aalpy/automata/Mdp.py](aalpy/automata/Mdp.py)
- [aalpy/automata/MealyMachine.py](aalpy/automata/MealyMachine.py)
- [aalpy/automata/MooreMachine.py](aalpy/automata/MooreMachine.py)
- [aalpy/automata/Onfsm.py](aalpy/automata/Onfsm.py)
- [aalpy/automata/StochasticMealyMachine.py](aalpy/automata/StochasticMealyMachine.py)
- [aalpy/base/Automaton.py](aalpy/base/Automaton.py)
- [aalpy/utils/AutomatonGenerators.py](aalpy/utils/AutomatonGenerators.py)
- [aalpy/utils/ModelChecking.py](aalpy/utils/ModelChecking.py)
- [aalpy/utils/__init__.py](aalpy/utils/__init__.py)

</details>



This reference provides a comprehensive overview of all automaton types supported by AALpy, including their class hierarchies, properties, and relationships. This document covers the foundational automaton classes and their concrete implementations.

For detailed usage examples of these automaton types with learning algorithms, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For information about visualization and file operations, see [Visualization and File I/O](#6.2).

## Class Hierarchy Overview

AALpy's automaton system is built on a foundation of abstract base classes that provide common functionality, with concrete implementations for specific automaton types.

### Base Class Structure

```mermaid
graph TD
    AutomatonState["AutomatonState<br/>Base state class"]
    Automaton["Automaton[AutomatonStateType]<br/>Generic base automaton"]
    DeterministicAutomaton["DeterministicAutomaton<br/>Extends Automaton"]
    
    AutomatonState --> DfaState["DfaState<br/>Boolean output (accepting)"]
    AutomatonState --> MealyState["MealyState<br/>Input-dependent output"]
    AutomatonState --> MooreState["MooreState<br/>State-dependent output"]
    AutomatonState --> MdpState["MdpState<br/>Stochastic transitions"]
    AutomatonState --> StochasticMealyState["StochasticMealyState<br/>Stochastic transitions + outputs"]
    AutomatonState --> McState["McState<br/>Markov chain state"]
    AutomatonState --> OnfsmState["OnfsmState<br/>Non-deterministic transitions"]
    
    DeterministicAutomaton --> Dfa["Dfa<br/>Language recognition"]
    DeterministicAutomaton --> MealyMachine["MealyMachine<br/>Input/output transducer"]
    DeterministicAutomaton --> MooreMachine["MooreMachine<br/>State output transducer"]
    
    Automaton --> Mdp["Mdp<br/>Markov Decision Process"]
    Automaton --> StochasticMealyMachine["StochasticMealyMachine<br/>Stochastic transducer"]
    Automaton --> MarkovChain["MarkovChain<br/>No input dependencies"]
    Automaton --> Onfsm["Onfsm<br/>Observable non-deterministic"]
```

Sources: [aalpy/base/Automaton.py:8-177](), [aalpy/automata/Dfa.py:7-26](), [aalpy/automata/MealyMachine.py:7-21](), [aalpy/automata/MooreMachine.py:7-21](), [aalpy/automata/Mdp.py:9-24](), [aalpy/automata/StochasticMealyMachine.py:10-21](), [aalpy/automata/MarkovChain.py:8-20](), [aalpy/automata/Onfsm.py:9-52]()

## Automaton Categories

### Deterministic Automata

These automata have deterministic transitions where each input from a state leads to exactly one next state.

| Type | Class | State Class | Output Behavior | Primary Use Case |
|------|-------|-------------|-----------------|------------------|
| **DFA** | `Dfa` | `DfaState` | Boolean (accepting/rejecting) | Language recognition |
| **Mealy Machine** | `MealyMachine` | `MealyState` | Input-dependent | Input/output transduction |
| **Moore Machine** | `MooreMachine` | `MooreState` | State-dependent | State-based output |

All deterministic automata extend `DeterministicAutomaton` and provide additional methods like `get_shortest_path()`, `is_strongly_connected()`, and `find_distinguishing_seq()`.

### Stochastic Automata  

These automata incorporate probabilistic behavior in their transitions or outputs.

| Type | Class | State Class | Stochastic Element | Input Dependency |
|------|-------|-------------|-------------------|------------------|
| **MDP** | `Mdp` | `MdpState` | Transition probabilities | Yes |
| **SMM** | `StochasticMealyMachine` | `StochasticMealyState` | Transition + output probabilities | Yes |
| **Markov Chain** | `MarkovChain` | `McState` | Transition probabilities | No |

### Non-Deterministic Automata

These automata can have multiple possible transitions from a single state-input combination.

| Type | Class | State Class | Non-Determinism Type |
|------|-------|-------------|---------------------|
| **ONFSM** | `Onfsm` | `OnfsmState` | Observable outputs distinguish transitions |

Sources: [aalpy/automata/Dfa.py:21-41](), [aalpy/automata/MealyMachine.py:18-37](), [aalpy/automata/MooreMachine.py:18-38](), [aalpy/automata/Mdp.py:20-49](), [aalpy/automata/StochasticMealyMachine.py:18-49](), [aalpy/automata/MarkovChain.py:16-46](), [aalpy/automata/Onfsm.py:47-69]()

## Common Properties and Methods

### Base Automaton Interface

All automaton types inherit core functionality from the `Automaton` base class:

```mermaid
graph LR
    subgraph "Core Methods"
        step["step(letter)<br/>Execute single input"]
        reset["reset_to_initial()<br/>Return to start state"]
        execute["execute_sequence(state, seq)<br/>Run input sequence"]
    end
    
    subgraph "Analysis Methods"
        alphabet["get_input_alphabet()<br/>Extract input symbols"]
        complete["is_input_complete()<br/>Check completeness"]
        size["size property<br/>Number of states"]
    end
    
    subgraph "Serialization"
        save["save(path, type)<br/>Export to file"]
        visualize["visualize(path)<br/>Generate diagrams"]
        copy["copy()<br/>Deep copy automaton"]
    end
```

### State Interface

All state types extend `AutomatonState` and provide:

- `state_id`: Unique identifier for visualization and reference
- `transitions`: Dictionary mapping inputs to next states (format varies by type)
- `prefix`: Shortest path from initial state (computed on demand)

### Deterministic Extensions

`DeterministicAutomaton` adds specialized methods:

- `get_shortest_path(origin, target)`: Find minimal input sequence between states
- `is_strongly_connected()`: Check if all states are mutually reachable  
- `find_distinguishing_seq(state1, state2)`: Find input sequence that produces different outputs
- `compute_characterization_set()`: Generate distinguishing sequence set for all state pairs
- `minimize()`: Remove equivalent states to create minimal automaton

Sources: [aalpy/base/Automaton.py:55-174](), [aalpy/base/Automaton.py:182-447]()

## State Transition Formats

Different automaton types use distinct transition formats optimized for their semantics:

### Deterministic Transitions
```python
# DFA, Mealy, Moore
state.transitions: Dict[Input, NextState] 

# Example: DfaState transitions
{"a": next_state_1, "b": next_state_2}
```

### Stochastic Transitions  
```python
# MDP: List of (target_state, probability) pairs
state.transitions: Dict[Input, List[Tuple[State, float]]]

# SMM: List of (target_state, output, probability) tuples  
state.transitions: Dict[Input, List[Tuple[State, Output, float]]]

# Markov Chain: List of (target_state, probability) pairs (no input)
state.transitions: List[Tuple[State, float]]
```

### Non-Deterministic Transitions
```python
# ONFSM: List of (output, target_state) pairs
state.transitions: Dict[Input, List[Tuple[Output, State]]]
```

Sources: [aalpy/automata/Dfa.py:14](), [aalpy/automata/MealyMachine.py:14-15](), [aalpy/automata/Mdp.py:17](), [aalpy/automata/StochasticMealyMachine.py:15](), [aalpy/automata/MarkovChain.py:13](), [aalpy/automata/Onfsm.py:15]()

## Output Models

### Output Generation Patterns

```mermaid
graph TD
    Input["Input Symbol"] 
    CurrentState["Current State"]
    
    Input --> DFA_Output["DFA: state.is_accepting<br/>(Boolean)"]
    CurrentState --> Moore_Output["Moore: state.output<br/>(State-based)"]
    
    subgraph "Input-Dependent"
        Input --> Mealy_Check{"Mealy Machine"}
        CurrentState --> Mealy_Check
        Mealy_Check --> Mealy_Output["state.output_fun[input]<br/>(Input+State-based)"]
    end
    
    subgraph "Stochastic"
        Input --> Stoch_Check{"Stochastic Models"}
        CurrentState --> Stoch_Check
        Stoch_Check --> MDP_Output["MDP: reached_state.output<br/>(Probabilistic state)"]
        Stoch_Check --> SMM_Output["SMM: transition_output<br/>(Probabilistic input+state)"]
    end
```

### Output Type Characteristics

| Automaton Type | Output Timing | Output Source | Deterministic |
|----------------|---------------|---------------|---------------|
| **DFA** | After transition | Target state acceptance | Yes |
| **Mealy** | During transition | Current state + input | Yes |  
| **Moore** | Before transition | Current state only | Yes |
| **MDP** | After transition | Target state (probabilistic) | No |
| **SMM** | During transition | Transition (probabilistic) | No |
| **Markov Chain** | Current state | State only | No |
| **ONFSM** | During transition | Chosen transition | No |

Sources: [aalpy/automata/Dfa.py:29-41](), [aalpy/automata/MealyMachine.py:23-37](), [aalpy/automata/MooreMachine.py:23-38](), [aalpy/automata/Mdp.py:29-49](), [aalpy/automata/StochasticMealyMachine.py:26-49](), [aalpy/automata/Onfsm.py:54-69]()

## Model Construction and Serialization

All automaton types support creation from state setup dictionaries and serialization back to the same format:

### Construction Pattern
```python
# Generic pattern for all automaton types
automaton = AutomatonClass.from_state_setup(state_setup_dict)
state_setup_dict = automaton.to_state_setup()
```

### State Setup Formats

Each automaton type defines its own state setup dictionary format optimized for its transition and output structure. The first state in the dictionary becomes the initial state.

Example state setup patterns are available in the implementation files for reference when manually constructing automata.

Sources: [aalpy/automata/Dfa.py:72-112](), [aalpy/automata/MealyMachine.py:51-94](), [aalpy/automata/MooreMachine.py:68-107](), [aalpy/automata/Mdp.py:83-94](), [aalpy/automata/StochasticMealyMachine.py:87-98]()

## Random Model Generation

AALpy provides generators for creating random instances of all automaton types through the `AutomatonGenerators` module. These are useful for testing, benchmarking, and experimentation.

### Generator Functions
- `generate_random_dfa(num_states, alphabet, num_accepting_states)`
- `generate_random_mealy_machine(num_states, input_alphabet, output_alphabet)` 
- `generate_random_moore_machine(num_states, input_alphabet, output_alphabet)`
- `generate_random_mdp(num_states, input_size, output_size, possible_probabilities)`
- `generate_random_smm(num_states, input_size, output_size, possible_probabilities)`
- `generate_random_ONFSM(num_states, num_inputs, num_outputs, multiple_out_prob)`

All generators support options for ensuring minimality and reachability of all states.

Sources: [aalpy/utils/AutomatonGenerators.py:9-143](), [aalpy/utils/AutomatonGenerators.py:236-401](), [aalpy/utils/__init__.py:1-13]()

---

# Page: Deterministic Automata

# Deterministic Automata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/automata/Dfa.py](aalpy/automata/Dfa.py)
- [aalpy/automata/MarkovChain.py](aalpy/automata/MarkovChain.py)
- [aalpy/automata/MealyMachine.py](aalpy/automata/MealyMachine.py)
- [aalpy/automata/MooreMachine.py](aalpy/automata/MooreMachine.py)
- [aalpy/automata/Onfsm.py](aalpy/automata/Onfsm.py)
- [aalpy/base/Automaton.py](aalpy/base/Automaton.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)

</details>



This reference covers the three deterministic automaton types supported by AALpy: Deterministic Finite Automata (DFA), Mealy Machines, and Moore Machines. These automaton types are used throughout the library for modeling systems with predictable, deterministic behavior where each input produces a single, well-defined output.

For non-deterministic automata, see [Non-Deterministic Automata](#5.4). For probabilistic models, see [Stochastic Automata](#5.2). For stack-based computation, see [Pushdown Automata](#5.3).

## Class Hierarchy and Architecture

All deterministic automata in AALpy inherit from a common base class structure that provides shared functionality for deterministic computation, shortest path finding, and characterization set computation.

**Deterministic Automaton Class Hierarchy**
```mermaid
graph TD
    AutomatonState["AutomatonState<br/>Base state class"]
    Automaton["Automaton<br/>Abstract base for all automata"]
    DeterministicAutomaton["DeterministicAutomaton<br/>Deterministic behavior base"]
    
    DfaState["DfaState<br/>is_accepting: bool"]
    MooreState["MooreState<br/>output: OutputType"] 
    MealyState["MealyState<br/>output_fun: Dict"]
    
    Dfa["Dfa<br/>Language recognition"]
    MooreMachine["MooreMachine<br/>State-based output"]
    MealyMachine["MealyMachine<br/>Transition-based output"]
    
    AutomatonState --> DfaState
    AutomatonState --> MooreState
    AutomatonState --> MealyState
    
    Automaton --> DeterministicAutomaton
    DeterministicAutomaton --> Dfa
    DeterministicAutomaton --> MooreMachine
    DeterministicAutomaton --> MealyMachine
    
    DfaState -.-> Dfa
    MooreState -.-> MooreMachine
    MealyState -.-> MealyMachine
```

Sources: [aalpy/base/Automaton.py:8-176](), [aalpy/automata/Dfa.py:7-21](), [aalpy/automata/MooreMachine.py:7-18](), [aalpy/automata/MealyMachine.py:7-18]()

## Deterministic Finite Automata (DFA)

DFAs are the simplest deterministic automaton type, used for binary classification and language recognition. Each state is either accepting or rejecting, and the automaton outputs `True` or `False` based on whether the current state accepts the input.

### DfaState Structure

| Property | Type | Description |
|----------|------|-------------|
| `state_id` | Any | Unique identifier for graphical representation |
| `transitions` | `Dict[InputType, DfaState]` | Maps inputs to target states |
| `is_accepting` | `bool` | Whether this state accepts input sequences |
| `output` | `bool` | Property returning `is_accepting` value |

### Core DFA Operations

```mermaid
graph LR
    Input["Input Symbol"] --> CurrentState["current_state"]
    CurrentState --> Transition["transitions[input]"]
    Transition --> NewState["new_state"]
    NewState --> Output["is_accepting"]
    
    subgraph "step() Method"
        CurrentState
        Transition
        NewState
        Output
    end
```

The `step()` method in [aalpy/automata/Dfa.py:29-41]() performs state transitions and returns the acceptance status of the reached state.

### DFA Creation and Serialization

DFAs can be created using the `from_state_setup()` static method with a state configuration dictionary:

```python
state_setup = {
    "a": (True, {"x": "b1", "y": "a"}),     # (is_accepting, transitions)
    "b1": (False, {"x": "b2", "y": "a"}),
    # ... more states
}
```

Sources: [aalpy/automata/Dfa.py:1-113](), [aalpy/base/Automaton.py:176-451]()

## Moore Machines

Moore Machines produce outputs that depend only on the current state, not on the input. Each state has an associated output value that is produced whenever the automaton enters that state.

### MooreState Structure  

| Property | Type | Description |
|----------|------|-------------|
| `state_id` | Any | Unique identifier for the state |
| `transitions` | `Dict[InputType, MooreState]` | Maps inputs to target states |
| `output` | `OutputType` | Output value associated with this state |

### Moore Machine Output Behavior

```mermaid
graph TD
    StartState["Initial State<br/>output: 'start'"]
    StateA["State A<br/>output: 'process'"] 
    StateB["State B<br/>output: 'complete'"]
    
    StartState -->|"input1"| StateA
    StartState -->|"input2"| StateB
    StateA -->|"input3"| StateB
    StateB -->|"input1"| StartState
    
    StateA -.-> ProcessOutput["Output: 'process'"]
    StateB -.-> CompleteOutput["Output: 'complete'"]
    StartState -.-> StartOutput["Output: 'start'"]
```

The `step()` method in [aalpy/automata/MooreMachine.py:23-38]() transitions to a new state and returns that state's output value.

### Moore Machine State Setup Format

```python
state_setup = {
    "a": ("output_a", {"x": "b1", "y": "a"}),    # (output, transitions)
    "b1": ("output_b", {"x": "b2", "y": "a"}),
    # ... more states
}
```

Sources: [aalpy/automata/MooreMachine.py:1-108]()

## Mealy Machines

Mealy Machines produce outputs that depend on both the current state and the input. Each state maintains an output function that maps inputs to corresponding outputs, allowing for more complex input-output relationships.

### MealyState Structure

| Property | Type | Description |
|----------|------|-------------|
| `state_id` | Any | Unique identifier for the state |
| `transitions` | `Dict[InputType, MealyState]` | Maps inputs to target states |
| `output_fun` | `Dict[InputType, OutputType]` | Maps inputs to corresponding outputs |

### Mealy Machine Transition and Output Logic

```mermaid
graph TD
    CurrentState["Current State"] --> InputReceived["Input Received"]
    InputReceived --> LookupOutput["output_fun[input]"]
    InputReceived --> LookupTransition["transitions[input]"]
    LookupOutput --> ProduceOutput["Produce Output"]
    LookupTransition --> UpdateState["Update current_state"]
    
    subgraph "Simultaneous Operations"
        ProduceOutput
        UpdateState
    end
```

The `step()` method in [aalpy/automata/MealyMachine.py:23-37]() simultaneously looks up the output and performs the state transition.

### Mealy Machine State Setup Format

```python
state_setup = {
    "a": {"x": ("output1", "b1"), "y": ("output2", "a")},    # input: (output, next_state)
    "b1": {"x": ("output3", "b2"), "y": ("output1", "a")},
    # ... more states  
}
```

Sources: [aalpy/automata/MealyMachine.py:1-95]()

## Common Deterministic Operations

All deterministic automata inherit powerful analysis and manipulation capabilities from `DeterministicAutomaton`.

### Path Finding and Reachability

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_shortest_path(origin, target)` | BFS to find shortest input sequence | `tuple` or `None` |
| `is_strongly_connected()` | Check if all states are mutually reachable | `bool` |

### Output Computation

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `step(letter)` | Single-step execution | Output type |
| `execute_sequence(state, seq)` | Multi-step execution from given state | `list` |
| `compute_output_seq(state, seq)` | Compute output without state change | `list` |

### Analysis and Characterization

```mermaid
graph LR
    Automaton["Deterministic Automaton"] --> Analysis["Analysis Methods"]
    
    Analysis --> CharSet["compute_characterization_set()<br/>Find distinguishing sequences"]
    Analysis --> Minimal["is_minimal()<br/>Check minimality"]  
    Analysis --> Distinguish["find_distinguishing_seq()<br/>Separate two states"]
    Analysis --> Complete["is_input_complete()<br/>Check completeness"]
    
    CharSet --> DistSeq["Distinguishing Sequences"]
    Minimal --> MinCheck["Minimality Status"]
    Distinguish --> SepSeq["Separating Sequence"]
    Complete --> CompStatus["Completeness Status"]
```

The characterization set computation in [aalpy/base/Automaton.py:318-406]() implements Gill's algorithm for finding sequences that can distinguish all states in a minimal automaton.

Sources: [aalpy/base/Automaton.py:176-451]()

## Integration with Learning Algorithms

Deterministic automata are the primary target for AALpy's active learning algorithms. The learning process constructs these automata incrementally by querying a System Under Learning (SUL).

### Learning Algorithm Compatibility  

| Automaton Type | Compatible Algorithms | Key Learning Features |
|----------------|----------------------|----------------------|
| `Dfa` | L*, KV, L#, RPNI | Binary output simplifies observation tables |
| `MealyMachine` | L*, KV, L#, RPNI | Rich output alphabet enables complex modeling |
| `MooreMachine` | L*, KV, L#, RPNI | State-based outputs suitable for protocol modeling |

### Example Usage in Learning

The following pattern from [Examples.py:10-22]() demonstrates typical learning workflow:

```python
# Generate random model
random_model = generate_random_deterministic_automata(
    automaton_type='mealy', 
    num_states=100,
    input_alphabet_size=3, 
    output_alphabet_size=4
)

# Create SUL and oracle
sul = AutomatonSUL(random_model)
eq_oracle = RandomWMethodEqOracle(input_alphabet, sul, walks_per_state=10, walk_len=20)

# Learn the model
learned_model = run_KV(input_alphabet, sul, eq_oracle, 'mealy')
```

### State Setup Integration

All deterministic automata support serialization through `to_state_setup()` and `from_state_setup()` methods, enabling:
- Model persistence and loading
- Integration with learning algorithms
- Model manipulation and analysis
- Cross-format conversion

Sources: [Examples.py:1-23](), [aalpy/base/Automaton.py:160-174]()

## Utility Functions and Helpers

Several utility functions in [aalpy/utils/HelperFunctions.py]() support deterministic automaton manipulation:

### Model Completion and Conversion

| Function | Purpose | Input Types |
|----------|---------|-------------|
| `make_input_complete()` | Add missing transitions | All deterministic types |
| `dfa_from_moore()` | Convert Moore to DFA | `MooreMachine` → `Dfa` |
| `generate_input_output_data_from_automata()` | Generate training data | All deterministic types |

### Format Conversion for Learning

The `convert_i_o_traces_for_RPNI()` function in [aalpy/utils/HelperFunctions.py:282-301]() converts input-output traces to RPNI algorithm format, supporting passive learning of deterministic automata.

Sources: [aalpy/utils/HelperFunctions.py:220-449]()

---

# Page: Stochastic Automata

# Stochastic Automata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples.py](Examples.py)
- [aalpy/automata/Mdp.py](aalpy/automata/Mdp.py)
- [aalpy/automata/StochasticMealyMachine.py](aalpy/automata/StochasticMealyMachine.py)
- [aalpy/utils/AutomatonGenerators.py](aalpy/utils/AutomatonGenerators.py)
- [aalpy/utils/HelperFunctions.py](aalpy/utils/HelperFunctions.py)
- [aalpy/utils/ModelChecking.py](aalpy/utils/ModelChecking.py)
- [aalpy/utils/__init__.py](aalpy/utils/__init__.py)

</details>



This document provides a comprehensive reference for stochastic automata types supported in AALpy. Stochastic automata extend deterministic automata by incorporating probabilistic transitions, allowing them to model systems with randomness or uncertainty. AALpy supports three main types of stochastic automata: Markov Decision Processes (MDPs), Stochastic Mealy Machines (SMMs), and Markov Chains (MCs).

For deterministic automata types, see [Deterministic Automata](#5.1). For learning algorithms specific to stochastic systems, see [Stochastic Learning](#3.2) and [Alergia for Stochastic Models](#4.3).

## Stochastic Automaton Types Overview

```mermaid
graph TD
    subgraph "Stochastic Automata Types"
        MDP["Mdp<br/>Markov Decision Process<br/>Input-driven with probabilistic outputs"]
        SMM["StochasticMealyMachine<br/>Stochastic Mealy Machine<br/>Input-driven with probabilistic outputs and state transitions"]
        MC["MarkovChain<br/>Markov Chain<br/>Probabilistic state transitions without inputs"]
    end
    
    subgraph "State Classes"
        MDPSTATE["MdpState<br/>- output: OutputType<br/>- transitions: Dict[Input, List[Tuple[MdpState, float]]]"]
        SMMSTATE["StochasticMealyState<br/>- transitions: Dict[Input, List[Tuple[State, Output, float]]]"]
        MCSTATE["McState<br/>- output: OutputType<br/>- transitions: List[Tuple[McState, float]]"]
    end
    
    subgraph "Core Operations"
        STEP["step(input) -> output<br/>Probabilistic state transition"]
        STEPTO["step_to(input, output)<br/>Deterministic transition to specific output"]
        RESET["reset_to_initial()<br/>Return to initial state"]
    end
    
    MDP --> MDPSTATE
    SMM --> SMMSTATE  
    MC --> MCSTATE
    
    MDPSTATE --> STEP
    SMMSTATE --> STEP
    MCSTATE --> STEP
    
    MDPSTATE --> STEPTO
    SMMSTATE --> STEPTO
    
    MDP --> RESET
    SMM --> RESET
    MC --> RESET
```

Sources: [aalpy/automata/Mdp.py:9-24](), [aalpy/automata/StochasticMealyMachine.py:10-21]()

## Markov Decision Processes (MDPs)

MDPs represent systems where inputs determine the available actions, and each action has probabilistic outcomes leading to states with specific outputs.

### MDP Structure

The `Mdp` class models systems with:
- **States**: Each `MdpState` has an output value and probabilistic transitions
- **Inputs**: Discrete input alphabet triggering probabilistic transitions
- **Outputs**: Deterministic output per state, probabilistic based on reached state
- **Transitions**: Each input maps to a list of `(target_state, probability)` tuples

```mermaid
graph LR
    subgraph "MdpState Structure"
        STATE1["MdpState<br/>state_id: 's1'<br/>output: 'success'"]
        STATE2["MdpState<br/>state_id: 's2'<br/>output: 'failure'"]
        STATE3["MdpState<br/>state_id: 's3'<br/>output: 'retry'"]
    end
    
    subgraph "Probabilistic Transitions"
        STATE1 -->|"input='action'<br/>prob=0.7"| STATE1
        STATE1 -->|"input='action'<br/>prob=0.2"| STATE2
        STATE1 -->|"input='action'<br/>prob=0.1"| STATE3
        
        STATE2 -->|"input='reset'<br/>prob=1.0"| STATE1
        STATE3 -->|"input='retry'<br/>prob=0.8"| STATE1
        STATE3 -->|"input='retry'<br/>prob=0.2"| STATE2
    end
```

Sources: [aalpy/automata/Mdp.py:9-18](), [aalpy/automata/Mdp.py:29-49]()

### MDP Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `step(letter)` | Execute probabilistic transition | Uses `random.choices()` with probability distributions |
| `step_to(inp, out)` | Transition to specific output state | Searches for transition matching input/output pair |
| `to_state_setup()` | Serialize MDP structure | Returns dictionary representation for persistence |
| `from_state_setup()` | Deserialize MDP from dictionary | Static method to reconstruct MDP |

Sources: [aalpy/automata/Mdp.py:29-67](), [aalpy/automata/Mdp.py:69-94]()

## Stochastic Mealy Machines (SMMs)

SMMs extend Mealy machines with probabilistic transitions where each input can lead to multiple `(next_state, output, probability)` combinations.

### SMM Structure

```mermaid
graph TD
    subgraph "StochasticMealyState Transitions"
        S1["StochasticMealyState<br/>'s1'"]
        S2["StochasticMealyState<br/>'s2'"]  
        S3["StochasticMealyState<br/>'s3'"]
    end
    
    subgraph "Transition Format"
        TRANS["transitions[input] =<br/>[(next_state, output, probability), ...]"]
    end
    
    S1 -->|"input='i1'<br/>(s2, 'o1', 0.6)<br/>(s3, 'o2', 0.4)"| S2
    S1 -->|"input='i1'"| S3
    
    S2 -->|"input='i2'<br/>(s1, 'o3', 1.0)"| S1
    
    S3 -->|"input='i1'<br/>(s1, 'o1', 0.8)<br/>(s2, 'o4', 0.2)"| S1
    S3 -->|"input='i1'"| S2
```

Sources: [aalpy/automata/StochasticMealyMachine.py:10-16](), [aalpy/automata/StochasticMealyMachine.py:26-49]()

### SMM to MDP Conversion

AALpy provides conversion from SMM to MDP via `smm_to_mdp_conversion()`:

```mermaid
graph TB
    subgraph "SMM Structure"
        SMM1["SMM State 's1'<br/>transitions['i1'] = [<br/>(s2, 'out_a', 0.7),<br/>(s2, 'out_b', 0.3)]"]
        SMM2["SMM State 's2'<br/>transitions['i2'] = [<br/>(s1, 'out_c', 1.0)]"]
    end
    
    subgraph "Converted MDP Structure"
        MDP_INIT["MDP Init '0'<br/>output: '___start___'"]
        MDP1A["MDP State 's10'<br/>output: 'out_a'"]
        MDP1B["MDP State 's11'<br/>output: 'out_b'"]
        MDP2["MDP State 's20'<br/>output: 'out_c'"]
    end
    
    SMM1 -.->|"conversion"| MDP1A
    SMM1 -.->|"conversion"| MDP1B
    SMM2 -.->|"conversion"| MDP2
    
    MDP_INIT -->|"i1, prob=0.7"| MDP1A
    MDP_INIT -->|"i1, prob=0.3"| MDP1B
    MDP1A -->|"i2, prob=1.0"| MDP2
    MDP1B -->|"i2, prob=1.0"| MDP2
```

Sources: [aalpy/automata/StochasticMealyMachine.py:101-145]()

## Random Generation and Examples

### Generator Functions

AALpy provides utilities for generating random stochastic automata:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `generate_random_mdp()` | Create random MDP | `num_states`, `input_size`, `output_size`, `possible_probabilities` |
| `generate_random_smm()` | Create random SMM | `num_states`, `input_size`, `output_size`, `possible_probabilities` |
| `generate_random_markov_chain()` | Create random MC | `num_states` |

Sources: [aalpy/utils/AutomatonGenerators.py:236-296](), [aalpy/utils/AutomatonGenerators.py:299-357](), [aalpy/utils/AutomatonGenerators.py:404-426]()

### Usage Examples

The codebase includes several examples demonstrating stochastic automata usage:

```mermaid
graph TB
    subgraph "Learning Examples"
        EX1["random_mdp_example()<br/>Generate and learn random MDP"]
        EX2["faulty_coffee_machine_mdp_example()<br/>Learn coffee machine MDP/SMM"]
        EX3["benchmark_stochastic_example()<br/>Learn from benchmark models"]
    end
    
    subgraph "Passive Learning Examples"
        EX4["alergia_mdp_example()<br/>Learn MDP using Alergia"]
        EX5["alergia_smm_example()<br/>Learn SMM using Alergia"]
        EX6["alergia_mc_example_with_loaded_data()<br/>Learn MC from file data"]
    end
    
    subgraph "Model Checking"
        EX7["learn_stochastic_system_and_do_model_checking()<br/>Learn model and verify properties"]
    end
    
    EX1 --> |"run_stochastic_Lstar"| ACTIVE["Active Learning"]
    EX2 --> |"run_stochastic_Lstar"| ACTIVE
    EX3 --> |"run_stochastic_Lstar"| ACTIVE
    
    EX4 --> |"run_Alergia"| PASSIVE["Passive Learning"]
    EX5 --> |"run_Alergia"| PASSIVE
    EX6 --> |"run_Alergia"| PASSIVE
    
    EX7 --> |"model_check_experiment"| MODELCHECK["PRISM Integration"]
```

Sources: [Examples.py:306-322](), [Examples.py:547-570](), [Examples.py:597-637](), [Examples.py:695-722](), [Examples.py:725-751](), [Examples.py:754-797](), [Examples.py:669-693]()

## Learning Algorithm Integration

### Active Learning

Stochastic automata can be learned using `run_stochastic_Lstar()` which supports:
- **MDP Learning**: Set `automaton_type='mdp'`
- **SMM Learning**: Set `automaton_type='smm'`
- **Parameters**: `n_c` (completeness cutoff), `n_resample` (resampling size), `strategy` (normal/classic/chi2)

### Passive Learning  

The `run_Alergia()` algorithm learns stochastic automata from traces:
- **Input Format**: Lists of `[initial_output, (input, output), ...]` for MDPs/SMMs
- **Input Format**: Lists of `[output, output, ...]` for MCs
- **Parameters**: `eps` (merging threshold), `automaton_type` ('mdp'/'smm'/'mc')

Sources: [Examples.py:319-321](), [Examples.py:720-722](), [Examples.py:747-748](), [Examples.py:791-792]()

## Model Checking and Verification

### PRISM Integration

AALpy integrates with PRISM model checker for stochastic verification:

```mermaid
graph LR
    subgraph "Model Checking Pipeline"
        MDP_MODEL["Learned MDP"]
        PRISM_FORMAT["mdp_2_prism_format()"]
        PRISM_FILE["Generated .prism file"]
        PRISM_CHECKER["PRISM Model Checker"]
        RESULTS["Property Verification Results"]
    end
    
    MDP_MODEL --> PRISM_FORMAT
    PRISM_FORMAT --> PRISM_FILE
    PRISM_FILE --> PRISM_CHECKER  
    PRISM_CHECKER --> RESULTS
    
    subgraph "Property Types"
        PROB1["Probability Properties<br/>'prob1': P=? [F goal]"]
        PROB2["Bounded Properties<br/>'prob2': P=? [F<=k goal]"]
        PROB3["Until Properties<br/>'prob3': P=? [condition U goal]"]
    end
    
    RESULTS --> PROB1
    RESULTS --> PROB2
    RESULTS --> PROB3
```

Sources: [aalpy/utils/ModelChecking.py:67-123](), [aalpy/utils/ModelChecking.py:151-172](), [aalpy/utils/ModelChecking.py:175-198]()

### Key Model Checking Functions

| Function | Purpose | Usage |
|----------|---------|--------|
| `mdp_2_prism_format()` | Convert MDP to PRISM format | Generates modelling language file |
| `model_check_properties()` | Execute PRISM verification | Returns property satisfaction probabilities |
| `model_check_experiment()` | Compare against correct values | Returns results and absolute differences |
| `stop_based_on_confidence()` | Property-based stopping criterion | Used during learning for early termination |

Sources: [aalpy/utils/ModelChecking.py:67-123](), [aalpy/utils/ModelChecking.py:151-172](), [aalpy/utils/ModelChecking.py:175-198](), [aalpy/utils/ModelChecking.py:201-235]()

## Serialization and Persistence

### State Setup Format

All stochastic automata support serialization via `to_state_setup()` and `from_state_setup()`:

**MDP Format**:
```
{
  'state_id': (output, {input: [(target_state_id, probability), ...]})
}
```

**SMM Format**:
```
{
  'state_id': {input: [(target_state_id, output, probability), ...]}
}
```

Sources: [aalpy/automata/Mdp.py:69-94](), [aalpy/automata/StochasticMealyMachine.py:73-98]()

---

# Page: Pushdown Automata

# Pushdown Automata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/Sevpa.py](aalpy/automata/Sevpa.py)
- [aalpy/automata/Vpa.py](aalpy/automata/Vpa.py)
- [aalpy/learning_algs/deterministic/CounterExampleProcessing.py](aalpy/learning_algs/deterministic/CounterExampleProcessing.py)
- [aalpy/utils/BenchmarkSevpaModels.py](aalpy/utils/BenchmarkSevpaModels.py)
- [aalpy/utils/BenchmarkVpaModels.py](aalpy/utils/BenchmarkVpaModels.py)

</details>



This document covers AALpy's support for pushdown automata, which are finite automata extended with a stack data structure. AALpy implements two main types of pushdown automata: Visibly Pushdown Automata (VPA) and Single Entry Visibly Pushdown Automata (SEVPA). For information about deterministic finite automata, see [Deterministic Automata](#5.1). For stochastic automata, see [Stochastic Automata](#5.2).

## Pushdown Automaton Types Overview

AALpy's pushdown automata use visibly pushdown semantics where the input alphabet is partitioned into call letters (push operations), return letters (pop operations), and internal letters (no stack operations). This structure enables efficient learning algorithms and provides strong theoretical guarantees.

```mermaid
graph TD
    subgraph "Pushdown Automaton Classes"
        VPA["Vpa<br/>General VPA Implementation"]
        SEVPA["Sevpa<br/>Single Entry VPA"]
        
        subgraph "VPA Components"
            VPA_STATE["VpaState<br/>State with transitions dict"]
            VPA_TRANS["VpaTransition<br/>start, target, symbol, action, stack_guard"]
            VPA_ALPHA["VpaAlphabet<br/>internal, call, return sets"]
        end
        
        subgraph "SEVPA Components"  
            SEVPA_STATE["SevpaState<br/>State with transitions dict"]
            SEVPA_TRANS["SevpaTransition<br/>target, letter, action, stack_guard"]
            SEVPA_ALPHA["SevpaAlphabet<br/>internal, call, return sets"]
        end
    end
    
    VPA --> VPA_STATE
    VPA --> VPA_TRANS
    VPA --> VPA_ALPHA
    
    SEVPA --> SEVPA_STATE
    SEVPA --> SEVPA_TRANS
    SEVPA --> SEVPA_ALPHA
    
    VPA_STATE -.-> VPA_TRANS
    SEVPA_STATE -.-> SEVPA_TRANS
```

**Sources:** [aalpy/automata/Vpa.py:82-249](), [aalpy/automata/Sevpa.py:86-568]()

## Visibly Pushdown Automata (VPA)

The `Vpa` class implements general visibly pushdown automata where the alphabet is partitioned into three disjoint sets that determine stack operations.

### VPA Alphabet Structure

The `VpaAlphabet` class defines the three-way alphabet partition:

| Alphabet Type | Stack Action | Purpose |
|---------------|--------------|---------|
| `internal_alphabet` | None | Internal transitions, no stack change |
| `call_alphabet` | Push | Push symbol onto stack |
| `return_alphabet` | Pop | Pop symbol from stack (with matching) |

```mermaid
graph LR
    subgraph "VPA Alphabet Partition"
        INTERNAL["internal_alphabet<br/>['a', 'b', 'c']<br/>Action: None"]
        CALL["call_alphabet<br/>['(', '[', '{']<br/>Action: push"]  
        RETURN["return_alphabet<br/>[')', ']', '}']<br/>Action: pop"]
    end
    
    CALL --> STACK["Stack Operations"]
    RETURN --> STACK
    INTERNAL --> NO_STACK["No Stack Change"]
```

**Sources:** [aalpy/automata/Vpa.py:8-45]()

### VPA State and Transitions

VPA states contain transition dictionaries mapping input symbols to lists of `VpaTransition` objects. Each transition specifies the target state, action type, and stack guard for pop operations:

```mermaid
stateDiagram-v2
    [*] --> q0
    q0 --> q1: "( / push '('"
    q1 --> q1: "( / push '('"
    q1 --> q1: ") / pop '('"
    q1 --> [*]: "stack empty & accepting"
    
    note right of q1: VpaTransition objects define<br/>target state, action, stack_guard
```

The `step` method in `Vpa` implements the transition logic, checking stack guards for pop operations and managing the stack state.

**Sources:** [aalpy/automata/Vpa.py:48-151](), [aalpy/automata/Vpa.py:108-151]()

### VPA Stack Semantics

VPA stack operations follow visibly pushdown semantics:

- **Push transitions**: Triggered by call alphabet symbols, push the symbol onto the stack
- **Pop transitions**: Triggered by return alphabet symbols, require matching stack top
- **Internal transitions**: No stack operations, only state changes

**Sources:** [aalpy/automata/Vpa.py:128-149]()

## Single Entry Visibly Pushdown Automata (SEVPA)

The `Sevpa` class implements Single Entry VPAs, a restricted form where call transitions always return to the initial state. This restriction enables more efficient learning algorithms while maintaining expressiveness for many practical languages.

### SEVPA Key Differences

The fundamental difference in SEVPA is the call transition behavior:

```mermaid
graph TD
    subgraph "VPA Call Behavior"
        VPA_Q0["q0"] --> VPA_Q1["q1: call letter"]
        VPA_Q1 --> VPA_Q2["q2: any state"]
    end
    
    subgraph "SEVPA Call Behavior"
        SEVPA_Q0["q0 (initial)"]
        SEVPA_Q1["q1: call letter"] --> SEVPA_Q0
        SEVPA_Q2["q2: call letter"] --> SEVPA_Q0
        SEVPA_Q0 --> SEVPA_Q0: "Always return to initial on call"
    end
```

**Sources:** [aalpy/automata/Sevpa.py:129-132]()

### SEVPA Stack Management

SEVPA uses a more complex stack structure storing state-symbol pairs for stack guards:

- Stack elements are tuples `(state_id, call_letter)`
- The stack always contains a bottom element `"_"`
- Stack guards in transitions match against these tuples

The `transform_access_string` method reconstructs access sequences by following stack content and state prefixes.

**Sources:** [aalpy/automata/Sevpa.py:226-258](), [aalpy/automata/Sevpa.py:106-111]()

## Stack Operations Implementation

Both VPA and SEVPA implement stack-based computation with different semantics:

```mermaid
sequenceDiagram
    participant Input as "Input Symbol"
    participant Automaton as "VPA/SEVPA"
    participant Stack as "Stack"
    participant State as "Current State"
    
    Input->>Automaton: call letter 'a'
    Automaton->>Stack: push('a') or push((state_id, 'a'))
    Automaton->>State: transition to target
    
    Input->>Automaton: return letter 'b'  
    Automaton->>Stack: check top matches stack_guard
    alt Stack guard matches
        Stack->>Stack: pop()
        Automaton->>State: transition to target
    else Stack guard mismatch
        Automaton->>Automaton: error state or reject
    end
    
    Input->>Automaton: internal letter 'c'
    Automaton->>State: transition to target (no stack operation)
```

**Sources:** [aalpy/automata/Vpa.py:142-149](), [aalpy/automata/Sevpa.py:154-162]()

## Error Handling and Completeness

Both automaton types handle error conditions differently:

### VPA Error Handling
- Uses explicit `error_state` singleton
- Transitions to error state on invalid operations
- Error state has self-loops for all inputs

### SEVPA Error Handling  
- Uses boolean `error_state_reached` flag
- More complex error detection for stack underflow
- Implements error state detection heuristics

**Sources:** [aalpy/automata/Vpa.py:86-119](), [aalpy/automata/Sevpa.py:304-354]()

## Benchmark Models and Examples

AALpy provides extensive benchmark suites for both VPA and SEVPA types:

### VPA Benchmarks
The `BenchmarkVpaModels` module includes:
- Dyck languages of various orders (`vpa_L4`, `vpa_L6`, `vpa_L8`)
- Nested bracket languages (`vpa_L9`, `vpa_L10`, `vpa_L11`)
- Arithmetic expression parsers (`gen_arithmetic_data`)
- JSON structure validators (`vpa_json`)

### SEVPA Benchmarks  
The `BenchmarkSevpaModels` module provides:
- Corresponding SEVPA versions of VPA languages
- Single-entry restricted variants
- Context-free language examples

Both benchmark suites use the `from_state_setup` factory method for programmatic construction from state dictionaries.

**Sources:** [aalpy/utils/BenchmarkVpaModels.py:1-466](), [aalpy/utils/BenchmarkSevpaModels.py:1-294]()

---

# Page: Non-Deterministic Automata

# Non-Deterministic Automata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/NonDeterministicMooreMachine.py](aalpy/automata/NonDeterministicMooreMachine.py)
- [aalpy/learning_algs/deterministic_passive/GsmRPNI.py](aalpy/learning_algs/deterministic_passive/GsmRPNI.py)
- [aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py](aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py)
- [aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py](aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py)
- [aalpy/learning_algs/non_deterministic/NonDeterministicSULWrapper.py](aalpy/learning_algs/non_deterministic/NonDeterministicSULWrapper.py)
- [aalpy/learning_algs/non_deterministic/OnfsmLstar.py](aalpy/learning_algs/non_deterministic/OnfsmLstar.py)
- [aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py](aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py)
- [aalpy/learning_algs/non_deterministic/TraceTree.py](aalpy/learning_algs/non_deterministic/TraceTree.py)

</details>



This page provides a comprehensive reference for AALpy's non-deterministic automaton types and their associated learning algorithms. Non-deterministic automata can have multiple possible transitions from a given state on the same input, making them suitable for modeling systems with inherent non-determinism or uncertainty.

For deterministic automata (DFA, Mealy, Moore), see [Deterministic Automata](#5.1). For stochastic automata that model probabilistic behavior, see [Stochastic Automata](#5.2).

## Supported Non-Deterministic Automaton Types

AALpy supports two main categories of non-deterministic automata:

### Observable Non-Deterministic Finite State Machines (ONFSM)

ONFSMs are non-deterministic automata where the system's outputs are observable, allowing learning algorithms to distinguish between different execution paths. In an ONFSM, transitions are defined by input-output pairs, and multiple transitions with the same input but different outputs can exist from a single state.

```mermaid
graph TD
    subgraph "ONFSM Structure"
        OnfsmState[OnfsmState<br/>"State with non-deterministic transitions"]
        Onfsm[Onfsm<br/>"Observable Non-deterministic FSM"]
    end
    
    subgraph "Key Properties"
        Transitions["transitions[input] → List[(output, target_state)]"]
        Observable["Observable outputs enable learning"]
        AllWeather["Relies on all-weather assumption"]
    end
    
    OnfsmState --> Transitions
    Onfsm --> OnfsmState
    Onfsm --> Observable
    Onfsm --> AllWeather
```

### Non-Deterministic Moore Machines

Non-deterministic Moore machines have outputs associated with states rather than transitions. When multiple transitions are possible from a state, the system randomly selects one of the available options.

```mermaid
graph TD
    subgraph "ND Moore Machine Structure"
        NDMooreState[NDMooreState<br/>"State with output and ND transitions"]
        NDMooreMachine[NDMooreMachine<br/>"Non-deterministic Moore automaton"]
    end
    
    subgraph "Key Characteristics"
        StateOutput["output: OutputType"]
        NDTransitions["transitions[input] → List[NDMooreState]"]
        RandomChoice["Random selection among options"]
    end
    
    NDMooreState --> StateOutput
    NDMooreState --> NDTransitions
    NDMooreMachine --> NDMooreState
    NDMooreMachine --> RandomChoice
```

Sources: [aalpy/automata/NonDeterministicMooreMachine.py:9-20](), [aalpy/automata/NonDeterministicMooreMachine.py:49-67]()

## Learning Algorithms

### Standard Non-Deterministic L*

The primary algorithm for learning ONFSMs is `run_non_det_Lstar`, which extends the classical L* algorithm to handle non-deterministic systems through sampling and observation caching.

#### Algorithm Flow

```mermaid
graph TD
    subgraph "Learning Process"
        Init[Initialize NonDetObservationTable<br/>and NonDeterministicSULWrapper]
        Sample[Perform n_sampling queries<br/>for each observation table cell]
        Close[Check and ensure table closure]
        Hypothesis[Generate ONFSM hypothesis]
        EqQuery[Equivalence oracle query]
        Counterexample[Process counterexample<br/>using suffix-based approach]
    end
    
    subgraph "Key Components"
        SULWrapper[NonDeterministicSULWrapper<br/>"Caches traces in TraceTree"]
        ObsTable[NonDetObservationTable<br/>"Manages sampling and closure"]
        TraceCache[TraceTree<br/>"Stores all observed traces"]
    end
    
    Init --> Sample
    Sample --> Close
    Close --> Hypothesis
    Hypothesis --> EqQuery
    EqQuery --> Counterexample
    Counterexample --> Sample
    
    Init --> SULWrapper
    Init --> ObsTable
    SULWrapper --> TraceCache
```

#### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `n_sampling` | Number of queries per observation table cell | 5 |
| `samples` | Pre-collected input-output sequences | None |
| `stochastic` | Return stochastic model with probabilities | False |
| `max_learning_rounds` | Maximum learning iterations | None |

Sources: [aalpy/learning_algs/non_deterministic/OnfsmLstar.py:14-47](), [aalpy/learning_algs/non_deterministic/OnfsmLstar.py:69-139]()

### Abstracted ONFSM Learning

The `run_abstracted_ONFSM_Lstar` algorithm learns abstracted models by grouping outputs into equivalence classes, reducing the complexity of the learned model.

#### Abstraction Process

```mermaid
graph TD
    subgraph "Abstracted Learning Flow"
        AbstractMapping[abstraction_mapping<br/>"Output equivalence classes"]
        ConcreteObs[Concrete Observation Table<br/>"Raw system observations"]
        AbstractObs[Abstracted Observation Table<br/>"Grouped by equivalence classes"]
        AbstractModel[Abstracted ONFSM<br/>"Simplified hypothesis"]
    end
    
    subgraph "Table Management"
        Closure[Ensure closure]
        Completeness[Ensure completeness] 
        Consistency[Ensure consistency]
    end
    
    AbstractMapping --> ConcreteObs
    ConcreteObs --> AbstractObs
    AbstractObs --> Closure
    Closure --> Completeness
    Completeness --> Consistency
    Consistency --> AbstractModel
```

Sources: [aalpy/learning_algs/non_deterministic/AbstractedOnfsmLstar.py:11-46](), [aalpy/learning_algs/non_deterministic/AbstractedOnfsmObservationTable.py:9-32]()

## Key Data Structures

### Non-Deterministic Observation Tables

The `NonDetObservationTable` class manages the observation table for non-deterministic learning, handling sampling requirements and table closure operations.

```mermaid
graph TD
    subgraph "NonDetObservationTable Components"
        SSet["S: List[(inputs, outputs)]<br/>'Prefixes with I/O traces'"]
        ESet["E: List[tuple]<br/>'Distinguishing suffixes'"]
        ASet["A: List[tuple]<br/>'Alphabet symbols'"]
        Sampling["n_samples: int<br/>'Required samples per cell'"]
    end
    
    subgraph "Core Operations"
        QueryMissing[query_missing_observations<br/>"Ensure adequate sampling"]
        GetRowToClose[get_row_to_close<br/>"Find unclosed rows"]
        GenHypothesis[gen_hypothesis<br/>"Build ONFSM from table"]
        CleanTable[clean_obs_table<br/>"Remove duplicate rows"]
    end
    
    SSet --> QueryMissing
    ESet --> QueryMissing
    Sampling --> QueryMissing
    QueryMissing --> GetRowToClose
    GetRowToClose --> GenHypothesis
    GenHypothesis --> CleanTable
```

#### Critical Methods

- **`query_missing_observations`**: Ensures each observation table cell has sufficient samples (n_sampling times)
- **`get_row_to_close`**: Identifies rows in S·A that need to be moved to S to maintain closure
- **`row_to_hashable`**: Creates hashable representations using frozensets for cell comparison
- **`gen_hypothesis`**: Constructs ONFSM or StochasticMealyMachine from current observations

Sources: [aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py:7-41](), [aalpy/learning_algs/non_deterministic/OnfsmObservationTable.py:92-204]()

### Trace Trees

The `TraceTree` data structure efficiently stores and retrieves observed input-output sequences, supporting the all-weather assumption by caching all seen behaviors.

```mermaid
graph TD
    subgraph "TraceTree Structure"
        RootNode[root_node<br/>"Node(None)"]
        Nodes[Node<br/>"output, children, parent, frequency_counter"]
        Children["children: defaultdict(list)<br/>'Input → List[Node]'"]
    end
    
    subgraph "Core Operations"
        AddTrace[add_trace<br/>"Store input-output sequence"]
        GetAllTraces[get_all_traces<br/>"Retrieve observations for prefix+suffix"]
        FindCex[find_cex_in_cache<br/>"Search for counterexamples"]
        GetFrequency[get_s_e_sampling_frequency<br/>"Count observations for cell"]
    end
    
    RootNode --> Nodes
    Nodes --> Children
    AddTrace --> GetAllTraces
    GetAllTraces --> FindCex
    FindCex --> GetFrequency
```

#### Key Features

- **Frequency Tracking**: Each node maintains a `frequency_counter` for sampling statistics
- **Path Retrieval**: `get_prefix()` reconstructs input-output sequences from root to node  
- **Efficient Lookup**: `get_all_traces(prefix, suffix)` returns all observed outcomes for specific sequences
- **Counterexample Detection**: `find_cex_in_cache()` searches cached traces for hypothesis violations

Sources: [aalpy/learning_algs/non_deterministic/TraceTree.py:4-33](), [aalpy/learning_algs/non_deterministic/TraceTree.py:35-90](), [aalpy/learning_algs/non_deterministic/TraceTree.py:148-203]()

### Non-Deterministic SUL Wrapper

The `NonDeterministicSULWrapper` class wraps any SUL to automatically cache observations in a `TraceTree`, enabling non-deterministic learning algorithms to access historical traces.

```mermaid
graph TD
    subgraph "SUL Wrapper Architecture"
        OriginalSUL[sul: SUL<br/>"Wrapped system"]
        CacheTree[cache: TraceTree<br/>"Observation storage"]
        Wrapper[NonDeterministicSULWrapper<br/>"Caching proxy"]
    end
    
    subgraph "Operation Flow"
        Pre[pre<br/>"Reset cache and SUL"]
        Step[step<br/>"Query SUL and cache result"]
        Post[post<br/>"Cleanup SUL"]
    end
    
    Wrapper --> OriginalSUL
    Wrapper --> CacheTree
    Pre --> Step
    Step --> Post
    Step --> CacheTree
```

Sources: [aalpy/learning_algs/non_deterministic/NonDeterministicSULWrapper.py:5-25]()

## Implementation Details

### All-Weather Assumption

Non-deterministic learning in AALpy relies on the **all-weather assumption**: given sufficient sampling (`n_sampling` parameter), all possible outputs for any input sequence will be observed. This assumption is critical for convergence but may not hold in practice for truly non-deterministic systems.

### Sampling Strategy

The learning algorithms use statistical sampling to approximate the all-weather assumption:

1. Each observation table cell requires `n_sampling` queries
2. The `TraceTree` tracks frequency counts for statistical analysis  
3. Higher `n_sampling` values improve accuracy but increase query cost
4. Insufficient sampling may prevent convergence to the minimal model

### Counterexample Processing

Non-deterministic L* uses suffix-based counterexample processing:

1. When a counterexample is found, all suffixes are considered for addition to the E set
2. The first suffix not already in E is added to distinguish states
3. This approach differs from prefix-based methods used in deterministic learning

Sources: [aalpy/learning_algs/non_deterministic/OnfsmLstar.py:17-29](), [aalpy/learning_algs/non_deterministic/OnfsmLstar.py:107-112]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/SULs/AutomataSUL.py](aalpy/SULs/AutomataSUL.py)
- [aalpy/automata/Mdp.py](aalpy/automata/Mdp.py)
- [aalpy/automata/StochasticMealyMachine.py](aalpy/automata/StochasticMealyMachine.py)
- [aalpy/automata/__init__.py](aalpy/automata/__init__.py)
- [aalpy/utils/AutomatonGenerators.py](aalpy/utils/AutomatonGenerators.py)
- [aalpy/utils/BenchmarkSULs.py](aalpy/utils/BenchmarkSULs.py)
- [aalpy/utils/FileHandler.py](aalpy/utils/FileHandler.py)
- [aalpy/utils/ModelChecking.py](aalpy/utils/ModelChecking.py)
- [aalpy/utils/__init__.py](aalpy/utils/__init__.py)

</details>



This section covers AALpy's comprehensive utility functions that support automaton learning workflows. These utilities provide essential functionality for model generation, validation, visualization, file I/O, and model checking. For information about the core learning algorithms themselves, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4).

The utilities are organized into several key areas: random model generation for testing and benchmarking, file handling and visualization capabilities, model validation and comparison tools, and specialized benchmark systems. These tools complement the learning algorithms by providing the infrastructure needed for complete automaton learning experiments.

## Utility Module Overview

AALpy's utilities are organized into specialized modules, each serving distinct aspects of the automaton learning workflow:

```mermaid
graph TB
    subgraph "File I/O & Visualization"
        FileHandler["FileHandler.py<br/>save_automaton_to_file()<br/>load_automaton_from_file()<br/>visualize_automaton()"]
    end
    
    subgraph "Model Generation"
        AutoGenInt["AutomatonGenerators.py"]
        GenDet["generate_random_deterministic_automata()"]
        GenMDP["generate_random_mdp()"]
        GenSMM["generate_random_smm()"]
        GenONFSM["generate_random_ONFSM()"]
        GenSEVPA["generate_random_sevpa()"]
    end
    
    subgraph "Model Validation"
        ModelCheck["ModelChecking.py"]
        Bisim["bisimilar()"]
        Compare["compare_automata()"]
        PRISM["mdp_2_prism_format()"]
        StatMC["statistical_model_checking()"]
    end
    
    subgraph "Benchmark Systems"
        BenchSUL["BenchmarkSULs.py"]
        CoffeeMDP["get_faulty_coffee_machine_MDP()"]
        MQTTSMM["get_faulty_mqtt_SMM()"]
        GridSMM["get_small_gridworld()"]
        BalancedSUL["get_balanced_string_sul()"]
    end
    
    subgraph "Data Processing"
        DataHandler["DataHandler.py<br/>DataHandler<br/>CharacterTokenizer<br/>DelimiterTokenizer"]
    end
    
    AutoGenInt --> GenDet
    AutoGenInt --> GenMDP
    AutoGenInt --> GenSMM
    AutoGenInt --> GenONFSM
    AutoGenInt --> GenSEVPA
    
    ModelCheck --> Bisim
    ModelCheck --> Compare
    ModelCheck --> PRISM
    ModelCheck --> StatMC
    
    BenchSUL --> CoffeeMDP
    BenchSUL --> MQTTSMM
    BenchSUL --> GridSMM
    BenchSUL --> BalancedSUL
```

**Sources:** [aalpy/utils/__init__.py:1-44](), [aalpy/utils/FileHandler.py:1-413](), [aalpy/utils/AutomatonGenerators.py:1-521](), [aalpy/utils/ModelChecking.py:1-429](), [aalpy/utils/BenchmarkSULs.py:1-433]()

## Integration with Learning Workflow

The utilities integrate seamlessly with AALpy's learning algorithms to provide end-to-end automaton learning capabilities:

```mermaid
graph LR
    subgraph "Model Generation"
        GenRand["generate_random_*()"]
        BenchSUL["Benchmark SULs"]
    end
    
    subgraph "Learning Process"
        SUL["System Under Learning"]
        Oracle["Equivalence Oracle"]
        LearnAlg["Learning Algorithm"]
    end
    
    subgraph "Model Validation"
        SaveLoad["save/load_automaton_to_file()"]
        Visualize["visualize_automaton()"]
        Compare["compare_automata()"]
        ModelCheck["Model Checking"]
    end
    
    GenRand --> SUL
    BenchSUL --> SUL
    
    SUL --> LearnAlg
    Oracle --> LearnAlg
    
    LearnAlg --> SaveLoad
    LearnAlg --> Visualize
    LearnAlg --> Compare
    LearnAlg --> ModelCheck
    
    SaveLoad --> Compare
    SaveLoad --> ModelCheck
```

**Sources:** [aalpy/utils/FileHandler.py:129-220](), [aalpy/utils/ModelChecking.py:238-346](), [aalpy/SULs/AutomataSUL.py:1-21]()

## Supported Automaton Types

The utilities provide comprehensive support for all automaton types supported by AALpy:

| Automaton Type | File Handler Support | Generator Support | Model Checking Support |
|---|---|---|---|
| **Deterministic** |
| `Dfa` | ✓ | ✓ | ✓ |
| `MealyMachine` | ✓ | ✓ | ✓ |
| `MooreMachine` | ✓ | ✓ | ✓ |
| **Stochastic** |
| `Mdp` | ✓ | ✓ | ✓ |
| `StochasticMealyMachine` | ✓ | ✓ | ✓ |
| `MarkovChain` | ✓ | ✓ | ✓ |
| **Non-Deterministic** |
| `Onfsm` | ✓ | ✓ | - |
| `NDMooreMachine` | ✓ | - | - |
| **Pushdown** |
| `Sevpa` | ✓ | ✓ | - |
| `Vpa` | ✓ | - | - |

**Sources:** [aalpy/utils/FileHandler.py:13-15](), [aalpy/automata/__init__.py:1-11]()

## Key Utility Functions

### File Operations
- `save_automaton_to_file()` - Exports automata to dot, PDF, PNG, or SVG formats [aalpy/utils/FileHandler.py:157-220]()
- `load_automaton_from_file()` - Imports automata from dot files with full state reconstruction [aalpy/utils/FileHandler.py:344-412]()
- `visualize_automaton()` - Creates graphical representations in background threads [aalpy/utils/FileHandler.py:129-155]()

### Model Generation
- `generate_random_deterministic_automata()` - Unified interface for DFA, Mealy, and Moore generation [aalpy/utils/AutomatonGenerators.py:9-143]()
- `generate_random_mdp()` and `generate_random_smm()` - Stochastic automaton generation [aalpy/utils/AutomatonGenerators.py:236-358]()
- `generate_random_ONFSM()` - Non-deterministic automaton generation [aalpy/utils/AutomatonGenerators.py:360-401]()

### Model Validation
- `bisimilar()` - Formal bisimilarity checking with optional counterexample generation [aalpy/utils/ModelChecking.py:238-284]()
- `compare_automata()` - Conformance testing using random walk equivalence checking [aalpy/utils/ModelChecking.py:287-345]()
- `mdp_2_prism_format()` - PRISM model checker integration [aalpy/utils/ModelChecking.py:67-123]()

**Sources:** [aalpy/utils/__init__.py:21-36]()

## Benchmark Systems

AALpy includes a comprehensive set of benchmark SULs and automata for testing and evaluation:

```mermaid
graph TB
    subgraph "Stochastic Benchmarks"
        CoffeeMDP["get_faulty_coffee_machine_MDP()<br/>3-state MDP with probabilistic transitions"]
        MQTTSMM["get_faulty_mqtt_SMM()<br/>Protocol model with stochastic faults"]
        GridSMM["get_small_gridworld()<br/>2x2 grid world navigation"]
    end
    
    subgraph "Deterministic Benchmarks"
        AngluinDFA["get_Angluin_dfa()<br/>Classic 4-state DFA example"]
        DateValidator["DateValidator<br/>Date format validation SUL"]
        MockMQTT["MockMqttExample<br/>MQTT protocol simulation"]
    end
    
    subgraph "Non-Deterministic Benchmarks"
        BenchONFSM["get_benchmark_ONFSM()<br/>Research paper example"]
        SimpleONFSM["get_ONFSM()<br/>9-state example system"]
    end
    
    subgraph "Pushdown Benchmarks"
        BalancedSUL["get_balanced_string_sul()<br/>Balanced parentheses validator"]
    end
```

**Sources:** [aalpy/utils/BenchmarkSULs.py:1-433]()

These utilities form the foundation for robust automaton learning experiments, providing everything needed from initial model generation through final validation and visualization. For detailed information on specific utility categories, see [Model Generation and Validation](#6.1) and [Visualization and File I/O](#6.2).

---

# Page: Model Generation and Validation

# Model Generation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/SULs/__init__.py](aalpy/SULs/__init__.py)
- [aalpy/automata/Mdp.py](aalpy/automata/Mdp.py)
- [aalpy/automata/StochasticMealyMachine.py](aalpy/automata/StochasticMealyMachine.py)
- [aalpy/utils/AutomatonGenerators.py](aalpy/utils/AutomatonGenerators.py)
- [aalpy/utils/ModelChecking.py](aalpy/utils/ModelChecking.py)
- [aalpy/utils/__init__.py](aalpy/utils/__init__.py)
- [tests/oracles/test_baseOracle.py](tests/oracles/test_baseOracle.py)
- [tests/oracles/test_kWayTransitionCoverageEqOracle.py](tests/oracles/test_kWayTransitionCoverageEqOracle.py)
- [tests/test_charSet.py](tests/test_charSet.py)
- [tests/test_deterministic.py](tests/test_deterministic.py)
- [tests/test_non_deterministic.py](tests/test_non_deterministic.py)
- [tests/test_stochastic.py](tests/test_stochastic.py)

</details>



This document covers AALpy's utilities for generating random automaton models and validating learned models. The model generation capabilities support creating test cases, benchmarking learning algorithms, and providing ground truth models for experiments. The validation utilities enable comparison of learned models against known correct models and formal verification of model properties.

For information about learning algorithms that produce models to be validated, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For details about specific automaton types, see [Automaton Types Reference](#5).

## Random Model Generation

AALpy provides comprehensive random model generation capabilities through the `AutomatonGenerators` module. These generators create minimal, well-formed automata with customizable parameters for testing and benchmarking purposes.

### Generation Function Hierarchy

```mermaid
graph TD
    subgraph "Main Generation Interface"
        GENDETA[generate_random_deterministic_automata]
    end
    
    subgraph "Type-Specific Generators"
        GENDFA[generate_random_dfa]
        GENMEALY[generate_random_mealy_machine]  
        GENMOORE[generate_random_moore_machine]
        GENMDP[generate_random_mdp]
        GENSMM[generate_random_smm]
        GENONFSM[generate_random_ONFSM]
        GENSEVPA[generate_random_sevpa]
        GENMC[generate_random_markov_chain]
    end
    
    subgraph "Automaton Classes"
        DFA_CLS["Dfa"]
        MEALY_CLS["MealyMachine"]
        MOORE_CLS["MooreMachine"]
        MDP_CLS["Mdp"] 
        SMM_CLS["StochasticMealyMachine"]
        ONFSM_CLS["Onfsm"]
        SEVPA_CLS["Sevpa"]
        MC_CLS["MarkovChain"]
    end
    
    GENDETA --> GENDFA
    GENDETA --> GENMEALY
    GENDETA --> GENMOORE
    
    GENDFA --> DFA_CLS
    GENMEALY --> MEALY_CLS
    GENMOORE --> MOORE_CLS
    GENMDP --> MDP_CLS
    GENSMM --> SMM_CLS
    GENONFSM --> ONFSM_CLS
    GENSEVPA --> SEVPA_CLS
    GENMC --> MC_CLS
```

*Sources: [aalpy/utils/AutomatonGenerators.py:9-143](), [aalpy/utils/__init__.py:1-13]()*

### Deterministic Automaton Generation

The core generation function `generate_random_deterministic_automata` provides a unified interface for creating DFAs, Mealy machines, and Moore machines with guaranteed reachability and optional minimality constraints.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `automaton_type` | Type: 'dfa', 'mealy', or 'moore' | Required |
| `num_states` | Number of states in the automaton | Required |
| `input_alphabet_size` | Size of input alphabet | Required |
| `output_alphabet_size` | Size of output alphabet (ignored for DFAs) | 2 |
| `ensure_minimality` | Guarantee minimal automaton | True |
| `num_accepting_states` | DFA accepting states | num_states // 2 |

The generation process ensures all states are reachable by validating that each state has a path from the initial state. When `ensure_minimality=True`, the generator iteratively creates automata until a minimal one is found, with a failsafe limit of 100 attempts.

*Sources: [aalpy/utils/AutomatonGenerators.py:9-143](), [aalpy/utils/AutomatonGenerators.py:146-233]()*

### Stochastic Model Generation

Stochastic models are generated by first creating deterministic templates and then adding probabilistic transitions with configurable probability distributions.

#### MDP Generation Process

```mermaid
graph LR
    DETTEMPLATE["Generate Deterministic Template"] --> CREATEMDP["Create MdpState instances"]
    CREATEMDP --> ADDPROBS["Add Probability Distributions"] 
    ADDPROBS --> VALIDATE["Validate Deterministic Labeling"]
    VALIDATE --> MDP["Mdp Instance"]
    
    subgraph "Probability Options"
        PROBDIST["[(1.0), (0.9,0.1), (0.8,0.2), (0.7,0.3), ...]"]
    end
    
    ADDPROBS -.-> PROBDIST
```

*Sources: [aalpy/utils/AutomatonGenerators.py:236-296](), [aalpy/utils/AutomatonGenerators.py:299-357]()*

The `generate_random_mdp` and `generate_random_smm` functions create stochastic models by:
1. Generating a deterministic Moore or Mealy template
2. Converting states to `MdpState` or `StochasticMealyState` instances  
3. Assigning probability distributions from predefined options
4. Ensuring deterministic labeling (unique outputs per transition)

### Specialized Model Types

#### ONFSM Generation

Observable Non-deterministic Finite State Machines support multiple output transitions per input, controlled by the `multiple_out_prob` parameter. The generator ensures observability by allowing multiple outputs but maintaining deterministic state transitions for each output.

#### SEVPA Generation

Single Entry Visibly Pushdown Automata generation creates stack-based models with internal, call, and return alphabets. The generator balances internal and return transitions based on `return_transition_prob` and ensures proper stack guard constraints.

*Sources: [aalpy/utils/AutomatonGenerators.py:360-401](), [aalpy/utils/AutomatonGenerators.py:444-520]()*

## Model Validation and Comparison

AALpy provides several utilities for validating learned models against ground truth and comparing different models for equivalence.

### Validation Workflow

```mermaid
graph TD
    LEARNED["Learned Model"] --> BISIM["bisimilar()"]
    GROUNDTRUTH["Ground Truth Model"] --> BISIM
    BISIM --> EQUIVALENT{"Models Equivalent?"}
    EQUIVALENT -->|Yes| VALIDATED["Validation Passed"]
    EQUIVALENT -->|No| COMPARE["compare_automata()"] 
    COMPARE --> COUNTEREX["List of Counterexamples"]
    
    LEARNED --> TESTGEN["generate_test_cases()"]
    ORACLE["Equivalence Oracle"] --> TESTGEN
    TESTGEN --> TESTCASES["Test Cases List"]
    
    subgraph "Validation Functions"
        BISIMFUNC["bisimilar(a1, a2, return_cex=False)"]
        COMPAREFUNC["compare_automata(aut_1, aut_2, num_cex=10)"]
        TESTGENFUNC["generate_test_cases(automaton, oracle)"]
    end
```

*Sources: [aalpy/utils/ModelChecking.py:238-284](), [aalpy/utils/ModelChecking.py:287-345](), [aalpy/utils/ModelChecking.py:373-397]()*

### Bisimulation Checking

The `bisimilar` function performs breadth-first exploration to determine if two deterministic automata are bisimilar. It supports DFA, Mealy, and Moore machines and can optionally return counterexamples.

The algorithm maintains a queue of state pairs to check and validates:
- Output equivalence for DFA and Moore machines
- Input enablement and output equivalence for Mealy machines  
- Transition consistency across all state pairs

*Sources: [aalpy/utils/ModelChecking.py:238-284]()*

### Counterexample Generation

The `compare_automata` function uses `RandomWMethodEqOracle` to systematically find input sequences that reveal behavioral differences between two automata. Counterexamples are deduplicated and sorted by length to prioritize shorter, more interpretable differences.

*Sources: [aalpy/utils/ModelChecking.py:287-345]()*

### Test Case Generation

The `generate_test_cases` function wraps an automaton with `TestCaseWrapperSUL` to record input-output sequences during equivalence oracle execution. This produces comprehensive test suites that can be used for regression testing or model validation.

*Sources: [aalpy/utils/ModelChecking.py:348-397]()*

## Model Checking and Verification

AALpy integrates with external verification tools to provide formal model checking capabilities, particularly for stochastic models.

### PRISM Integration

For Markov Decision Processes, AALpy provides PRISM model checker integration through format conversion and property evaluation.

```mermaid
graph LR
    MDP["Mdp Model"] --> CONVERT["mdp_2_prism_format()"]
    CONVERT --> PRISMFILE["PRISM Model File"]
    PROPS["Properties File"] --> EVALUATE["evaluate_all_properties()"]
    PRISMFILE --> EVALUATE
    EVALUATE --> RESULTS["Model Checking Results"]
    
    subgraph "PRISM Process"
        PRISMEXE["PRISM Executable"]
        STDOUT["Parse stdout for Results"]
        PRISMEXE --> STDOUT
    end
    
    EVALUATE -.-> PRISMEXE
```

*Sources: [aalpy/utils/ModelChecking.py:67-123](), [aalpy/utils/ModelChecking.py:126-148](), [aalpy/utils/ModelChecking.py:151-172]()*

The `mdp_2_prism_format` function converts MDP models to PRISM modeling language by:
1. Mapping states to integer IDs for PRISM compatibility
2. Converting transitions to PRISM probability syntax
3. Generating labeling functions for state outputs
4. Sanitizing identifiers to avoid PRISM keyword conflicts

### Statistical Model Checking

For cases where formal model checking is computationally intensive, `statistical_model_checking` provides approximate verification by sampling execution traces and computing goal reachability probabilities.

*Sources: [aalpy/utils/ModelChecking.py:400-428]()*

## Usage Patterns

### Testing Learning Algorithms

Model generators are commonly used to create ground truth models for validating learning algorithms:

```python
# Generate test model
ground_truth = generate_random_mealy_machine(10, ['a', 'b'], ['x', 'y'])

# Learn model from SUL
sul = AutomatonSUL(ground_truth) 
learned_model = run_Lstar(alphabet, sul, eq_oracle)

# Validate equivalence
assert bisimilar(ground_truth, learned_model)
```

### Benchmarking and Performance Testing

The generators support creating models of various sizes and complexities for benchmarking learning algorithms across different problem scales.

*Sources: [tests/test_deterministic.py:19-28](), [tests/oracles/test_baseOracle.py:14-33]()*

### Property-Based Testing

Random model generation combined with property checking enables comprehensive testing of learning algorithm correctness across diverse model structures and parameters.

*Sources: [tests/test_deterministic.py:100-143](), [tests/test_stochastic.py:12-70]()*

---

# Page: Visualization and File I/O

# Visualization and File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/SULs/AutomataSUL.py](aalpy/SULs/AutomataSUL.py)
- [aalpy/automata/__init__.py](aalpy/automata/__init__.py)
- [aalpy/utils/BenchmarkSULs.py](aalpy/utils/BenchmarkSULs.py)
- [aalpy/utils/FileHandler.py](aalpy/utils/FileHandler.py)

</details>



This document covers AALpy's capabilities for saving, loading, and visualizing learned automata. These utilities allow you to persist models to disk in various formats, load existing models for further analysis, and create graphical representations for inspection and documentation.

For information about generating random models and validation utilities, see [Model Generation and Validation](#6.1).

## File Format Support

AALpy supports multiple file formats for both input and output operations. The primary file handler is implemented in the `FileHandler` class and supports the following formats:

| Format | Extension | Use Case |
|--------|-----------|----------|
| DOT | `.dot` | Graph description language, human-readable |
| PNG | `.png` | Raster image for visualization |
| SVG | `.svg` | Vector graphics for scalable visualization |
| PDF | `.pdf` | Document format for reports and documentation |
| String | N/A | In-memory DOT representation |

The file format support is defined in [aalpy/utils/FileHandler.py:12]() where `file_types` lists all supported formats.

### Supported Automaton Types

The file I/O system supports all automaton types available in AALpy:

```mermaid
graph TD
    subgraph "Deterministic Automata"
        DFA["Dfa - Deterministic Finite Automaton"]
        MEALY["MealyMachine - Output on transitions"]
        MOORE["MooreMachine - Output on states"]
    end
    
    subgraph "Stochastic Automata"
        MDP["Mdp - Markov Decision Process"]
        SMM["StochasticMealyMachine - Stochastic Mealy"]
        MC["MarkovChain - Markov Chain"]
    end
    
    subgraph "Non-Deterministic Automata"
        ONFSM["Onfsm - Observable Non-det FSM"]
        NDMOORE["NDMooreMachine - Non-det Moore"]
    end
    
    subgraph "Pushdown Automata"
        SEVPA["Sevpa - Single-Entry VPA"]
        VPA["Vpa - Visibly Pushdown Automaton"]
    end
    
    subgraph "File Handler Functions"
        SAVE["save_automaton_to_file()"]
        LOAD["load_automaton_from_file()"]
        VIZ["visualize_automaton()"]
    end
    
    DFA --> SAVE
    MEALY --> SAVE
    MOORE --> SAVE
    MDP --> SAVE
    SMM --> SAVE
    MC --> SAVE
    ONFSM --> SAVE
    NDMOORE --> SAVE
    SEVPA --> SAVE
    VPA --> SAVE
    
    SAVE --> DOT_FORMAT["DOT format"]
    SAVE --> PNG_FORMAT["PNG format"]
    SAVE --> SVG_FORMAT["SVG format"]
    SAVE --> PDF_FORMAT["PDF format"]
    
    DOT_FORMAT --> LOAD
    LOAD --> DFA
    LOAD --> MEALY
    LOAD --> MOORE
    LOAD --> MDP
    LOAD --> SMM
    LOAD --> MC
    LOAD --> ONFSM
    LOAD --> NDMOORE
    LOAD --> SEVPA
    LOAD --> VPA
    
    VIZ --> SAVE
```

Sources: [aalpy/utils/FileHandler.py:13-15](), [aalpy/automata/__init__.py:1-10]()

## Saving Automata to Files

The primary function for saving automata is `save_automaton_to_file()`, which handles conversion of automaton objects to various file formats.

### Core Save Function

The `save_automaton_to_file()` function [aalpy/utils/FileHandler.py:157-220]() accepts the following parameters:

- `automaton`: The automaton object to save
- `path`: Output file path (default: "LearnedModel")
- `file_type`: Format type from supported list (default: "dot")
- `display_same_state_trans`: Include self-transitions (default: True)
- `visualize`: Open file after creation (default: False)
- `round_floats`: Round probabilities for stochastic models (default: None)

### Save Process Flow

```mermaid
graph TD
    START["save_automaton_to_file() called"]
    VALIDATE["Validate file_type in file_types"]
    CREATE_PATH["Create Path object with extension"]
    GET_TYPE["Determine automaton_type from automaton.__class__"]
    CREATE_GRAPH["Create Dot graph object"]
    
    subgraph "Node Processing"
        ADD_NODES["Add nodes using _get_node()"]
        NODE_ATTRS["Set node attributes based on automaton_type"]
    end
    
    subgraph "Transition Processing"
        ADD_TRANS["Add transitions using _add_transition_to_graph()"]
        TRANS_LABELS["Format transition labels by type"]
        PROB_ROUND["Round probabilities if specified"]
    end
    
    ADD_INITIAL["Add initial state marker (__start0)"]
    
    subgraph "Output Generation"
        STRING_OUT["Return DOT string if file_type='string'"]
        FILE_OUT["Write to file using graph.write()"]
        OPEN_FILE["Open file if visualize=True"]
    end
    
    START --> VALIDATE
    VALIDATE --> CREATE_PATH
    CREATE_PATH --> GET_TYPE
    GET_TYPE --> CREATE_GRAPH
    CREATE_GRAPH --> ADD_NODES
    ADD_NODES --> NODE_ATTRS
    NODE_ATTRS --> ADD_TRANS
    ADD_TRANS --> TRANS_LABELS
    TRANS_LABELS --> PROB_ROUND
    PROB_ROUND --> ADD_INITIAL
    ADD_INITIAL --> STRING_OUT
    ADD_INITIAL --> FILE_OUT
    FILE_OUT --> OPEN_FILE
```

Sources: [aalpy/utils/FileHandler.py:157-220](), [aalpy/utils/FileHandler.py:27-49](), [aalpy/utils/FileHandler.py:51-127]()

### Automaton-Specific Node and Transition Formatting

The system uses specialized formatting for different automaton types:

**Node Formatting** [aalpy/utils/FileHandler.py:27-49]():
- `dfa`: Double circle for accepting states
- `moore`/`ndmoore`: Record shape with `state_id|output`
- `mdp`/`mc`: Labels show output values
- `sevpa`/`vpa`: Double circle for accepting states

**Transition Formatting** [aalpy/utils/FileHandler.py:51-127]():
- `mealy`: `input/output` format
- `onfsm`: `input/output` with multiple destinations
- `mdp`: `input:probability` format
- `smm`: `input/output:probability` format
- `sevpa`/`vpa`: Stack operations with guards

## Loading Automata from Files

The `load_automaton_from_file()` function [aalpy/utils/FileHandler.py:344-412]() reconstructs automaton objects from saved DOT files.

### Load Function Parameters

- `path`: Path to the DOT file
- `automaton_type`: String specifying automaton type ('dfa', 'mealy', 'moore', etc.)
- `compute_prefixes`: Calculate shortest paths to states (default: False)

### Loading Process

```mermaid
graph TD
    START["load_automaton_from_file() called"]
    VALIDATE_TYPE["Validate automaton_type in automaton_types.values()"]
    GET_CLASSES["Get nodeType and aut_type from id_node_aut_map"]
    INIT_VARS["Initialize initial_state, transition_data, node_label_dict"]
    
    subgraph "File Parsing"
        OPEN_FILE["Open file and read lines"]
        FIND_INITIAL["Match starting_state_pattern for __start0"]
        PARSE_NODES["Parse node definitions with label_pattern"]
        PARSE_TRANS["Parse transitions with transition_pattern"]
    end
    
    CREATE_STATES["Create state objects using _process_node_label_prime()"]
    PROCESS_TRANS["Process transitions using _process_label()"]
    CREATE_AUTOMATON["Instantiate automaton with initial_state and states"]
    
    subgraph "Post-Processing"
        CHECK_COMPLETE["Check if automaton is input complete"]
        COMPUTE_PREFIX["Compute state prefixes if requested"]
    end
    
    RETURN_AUT["Return constructed automaton"]
    
    START --> VALIDATE_TYPE
    VALIDATE_TYPE --> GET_CLASSES
    GET_CLASSES --> INIT_VARS
    INIT_VARS --> OPEN_FILE
    OPEN_FILE --> FIND_INITIAL
    FIND_INITIAL --> PARSE_NODES
    PARSE_NODES --> PARSE_TRANS
    PARSE_TRANS --> CREATE_STATES
    CREATE_STATES --> PROCESS_TRANS
    PROCESS_TRANS --> CREATE_AUTOMATON
    CREATE_AUTOMATON --> CHECK_COMPLETE
    CHECK_COMPLETE --> COMPUTE_PREFIX
    COMPUTE_PREFIX --> RETURN_AUT
```

Sources: [aalpy/utils/FileHandler.py:344-412](), [aalpy/utils/FileHandler.py:318-336](), [aalpy/utils/FileHandler.py:227-289]()

### Pattern Matching for File Parsing

The loading system uses regular expressions to parse DOT file components [aalpy/utils/FileHandler.py:339-341]():

- `label_pattern`: Extracts node and edge labels
- `starting_state_pattern`: Identifies initial state from `__start0` marker
- `transition_pattern`: Parses state transitions

## Visualization

The visualization system provides both immediate display and background processing options for creating graphical representations of automata.

### Main Visualization Function

The `visualize_automaton()` function [aalpy/utils/FileHandler.py:129-155]() creates graphical representations in a background thread to avoid blocking the main program.

**Key Features:**
- Background threading to prevent UI blocking
- Automatic file opening with system default program
- Performance warnings for large automata (25+ states)
- Integration with `save_automaton_to_file()` for actual rendering

### Visualization Workflow

The visualization process uses the DOT graph format as an intermediate representation:

1. **Graph Creation**: Uses `pydot.Dot` to create graph structure
2. **Node Addition**: Calls `_get_node()` for each state with appropriate styling
3. **Edge Addition**: Calls `_add_transition_to_graph()` for transitions
4. **Initial State Marker**: Adds invisible `__start0` node with arrow to initial state
5. **Rendering**: Converts DOT to specified output format (PNG, SVG, PDF)

### Visual Styling by Automaton Type

Different automaton types receive distinct visual styling:

| Automaton Type | Node Shape | Label Format | Special Features |
|----------------|------------|--------------|------------------|
| DFA | Circle/Double circle | `state_id` | Double circle for accepting |
| Mealy | Circle | `state_id` | Transition labels: `input/output` |
| Moore | Record (rounded) | `state_id\|output` | Output in node label |
| MDP | Circle | `output` | Transition labels: `input:probability` |
| SMM | Circle | `state_id` | Labels: `input/output:probability` |
| ONFSM | Circle | `state_id` | Multiple transitions per input |

Sources: [aalpy/utils/FileHandler.py:129-155](), [aalpy/utils/FileHandler.py:27-49](), [aalpy/utils/FileHandler.py:51-127]()

## Standard Compliance

AALpy's file I/O system follows established standards for automaton representation:

- **Deterministic Systems**: Follows syntax from [https://automata.cs.ru.nl/Syntax/Overview](https://automata.cs.ru.nl/Syntax/Overview)
- **Non-deterministic and Stochastic Systems**: Uses AALpy-specific extensions documented in the project wiki
- **DOT Format**: Compatible with Graphviz tools and other graph visualization software

The system ensures compatibility by using standard DOT graph syntax while extending it appropriately for specialized automaton types like MDPs and ONFSMs.

Sources: [aalpy/utils/FileHandler.py:160-161]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/Sevpa.py](aalpy/automata/Sevpa.py)
- [aalpy/base/SUL.py](aalpy/base/SUL.py)
- [aalpy/learning_algs/adaptive/AdaptiveLSharp.py](aalpy/learning_algs/adaptive/AdaptiveLSharp.py)
- [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py](aalpy/learning_algs/adaptive/AdaptiveObservationTree.py)
- [aalpy/learning_algs/adaptive/StateMatching.py](aalpy/learning_algs/adaptive/StateMatching.py)
- [aalpy/learning_algs/adaptive/__init__.py](aalpy/learning_algs/adaptive/__init__.py)
- [aalpy/learning_algs/deterministic/ADS.py](aalpy/learning_algs/deterministic/ADS.py)
- [aalpy/learning_algs/deterministic/Apartness.py](aalpy/learning_algs/deterministic/Apartness.py)
- [aalpy/learning_algs/deterministic/CounterExampleProcessing.py](aalpy/learning_algs/deterministic/CounterExampleProcessing.py)
- [aalpy/learning_algs/deterministic/LSharp.py](aalpy/learning_algs/deterministic/LSharp.py)
- [aalpy/learning_algs/deterministic/ObservationTree.py](aalpy/learning_algs/deterministic/ObservationTree.py)
- [aalpy/utils/BenchmarkSevpaModels.py](aalpy/utils/BenchmarkSevpaModels.py)

</details>



This document covers advanced features and optimization techniques in AALpy that go beyond basic learning algorithms. These topics include sophisticated counterexample processing strategies, adaptive learning with reference models, advanced query optimization techniques, and support for complex automaton types. 

For basic learning algorithm usage, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For core automaton types, see [Automaton Types Reference](#5).

## Counterexample Processing Strategies

When equivalence oracles find counterexamples, different processing strategies can significantly impact learning efficiency. AALpy provides multiple sophisticated approaches for extracting useful information from counterexamples.

### Processing Strategy Overview

```mermaid
flowchart TD
    CEX["Counterexample Found"] --> STRATEGY{{"Processing Strategy"}}
    
    STRATEGY --> RS["Rivest-Schapire\n(rs_cex_processing)"]
    STRATEGY --> LINEAR["Linear Processing\n(linear_cex_processing)"]
    STRATEGY --> EXP["Exponential Processing\n(exponential_cex_processing)"]
    STRATEGY --> PREFIX["Longest Prefix\n(longest_prefix_cex_processing)"]
    
    RS --> BINARY["Binary Search\nfor Split Point"]
    LINEAR --> FORWARD["Forward/Backward\nLinear Scan"]
    EXP --> DOUBLING["Exponential Doubling\n+ Binary Search"]
    PREFIX --> TRIM["Prefix Trimming\nfrom S ∪ S·A"]
    
    BINARY --> SUFFIX["Extract Suffix\nfor E Set"]
    FORWARD --> SUFFIX
    DOUBLING --> SUFFIX
    TRIM --> SUFFIX
```

**Sources:** [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:1-220]()

### Rivest-Schapire Processing

The most commonly used strategy performs binary search to find the optimal split point in a counterexample:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `suffix_closedness` | Add all suffixes vs single suffix | `True` |
| `closedness` | Use suffix or prefix closedness | `'suffix'` |
| `is_vpa` | Handle VPA access strings | `False` |

The algorithm maintains bounds `lower` and `upper` and queries the SUL at the midpoint until finding the distinguishing suffix.

**Sources:** [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:46-110]()

### Linear and Exponential Strategies

Linear processing scans the counterexample sequentially, while exponential processing uses doubling to quickly locate the split point before falling back to binary search:

```mermaid
flowchart LR
    subgraph "Linear Strategy"
        L1["Start at position 0"] --> L2["Check each position"]
        L2 --> L3["Find output difference"]
    end
    
    subgraph "Exponential Strategy"  
        E1["Start with step=1"] --> E2["Double step size"]
        E2 --> E3["Overshoot detected?"]
        E3 -->|Yes| E4["Binary search\nbetween bounds"]
        E3 -->|No| E2
    end
```

**Sources:** [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:113-218]()

## Adaptive and Reference-Guided Learning

Adaptive L# leverages existing reference models to accelerate the learning process through two key mechanisms: rebuilding and state matching.

### Adaptive Learning Architecture

```mermaid
flowchart TD
    subgraph "Reference Models"
        REF1["Reference Model 1"]
        REF2["Reference Model 2"]
        REFN["Reference Model N"]
    end
    
    subgraph "Combined Model Construction"
        COMBINE["get_combined_model()"]
        PREFIXMAP["compute_prefix_map()"]
        CHARMAP["compute_characterization_map()"]
    end
    
    subgraph "Learning Process"
        REBUILD["rebuild_obs_tree()"]
        MATCH["State Matching"]
        OBSTREE["AdaptiveObservationTree"]
    end
    
    subgraph "Matching Types"
        TOTAL["TotalStateMatching\n(exact match required)"]
        APPROX["ApproximateStateMatching\n(best ratio match)"]
    end
    
    REF1 --> COMBINE
    REF2 --> COMBINE
    REFN --> COMBINE
    
    COMBINE --> PREFIXMAP
    COMBINE --> CHARMAP
    COMBINE --> REBUILD
    
    REBUILD --> OBSTREE
    MATCH --> OBSTREE
    
    MATCH --> TOTAL
    MATCH --> APPROX
```

**Sources:** [aalpy/learning_algs/adaptive/AdaptiveLSharp.py:1-149](), [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:1-512]()

### State Matching Strategies

The `StateMatching` base class defines two concrete implementations:

| Strategy | Matching Criterion | Score Calculation |
|----------|-------------------|-------------------|
| `TotalStateMatching` | Exact output match required | Binary: 1 (match) or 0 (no match) |
| `ApproximateStateMatching` | Best ratio of matching outputs | `matching_outputs / total_outputs` |

The state matcher maintains mappings between basis states and reference states, updating scores as new observations are made.

**Sources:** [aalpy/learning_algs/adaptive/StateMatching.py:1-397]()

### Rebuilding Process

The rebuilding procedure kickstarts learning by finding frontier-basis state pairs that occur in reference models:

```mermaid
flowchart TD
    START["Start Rebuilding"] --> FIND["find_frontier_new_basis()"]
    FIND --> PAIR{{"Found Pair?"}}
    PAIR -->|Yes| QUERY1["Query frontier + separator"]
    QUERY1 --> QUERY2["Query basis + separator"]
    QUERY2 --> PROMOTE["prioritized_promotion()"]
    PROMOTE --> FIND
    PAIR -->|No| COMPLETE["Rebuilding Complete"]
    
    PROMOTE --> CHECK{"State in\nreference prefix?"}
    CHECK -->|Yes| ADD["Add to new_basis"]
    CHECK -->|No| PROMOTE
```

**Sources:** [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:337-413]()

## Advanced Query Optimization

### SUL Caching System

The `CacheSUL` wrapper provides transparent query caching using tree-based storage:

```mermaid
flowchart LR
    subgraph "Query Processing"
        QUERY["query(word)"] --> CACHE{"In Cache?"}
        CACHE -->|Yes| RETURN["Return Cached\nResult"]
        CACHE -->|No| SUL["Execute on\nOriginal SUL"]
        SUL --> STORE["Store in\nCacheTree"]
        STORE --> RETURN
    end
    
    subgraph "Cache Structure"
        ROOT["Cache Root"] --> NODE1["Input: 'a'\nOutput: 'o1'"]
        ROOT --> NODE2["Input: 'b'\nOutput: 'o2'"]
        NODE1 --> LEAF1["Input: 'c'\nOutput: 'o3'"]
    end
```

**Sources:** [aalpy/base/SUL.py:125-194]()

### Adaptive Queries with ADS

Adaptive Distinguishing Sequences (ADS) enable dynamic query generation based on previous outputs:

```mermaid
flowchart TD
    START["Start ADS Query"] --> EXEC["Execute prefix"]
    EXEC --> ADS["Get next_input(prev_output)"]
    ADS --> INPUT{{"Input Available?"}}
    INPUT -->|Yes| STEP["Execute step()"]
    STEP --> OUTPUT["Record output"]
    OUTPUT --> ADS
    INPUT -->|No| COMPLETE["Query Complete"]
```

The ADS tree structure guides query execution by selecting optimal inputs for state discrimination.

**Sources:** [aalpy/base/SUL.py:46-92](), [aalpy/learning_algs/deterministic/ADS.py:1-177]()

## Complex Automaton Types

### Single Entry Visibly Pushdown Automata (SEVPA)

SEVPAs represent context-free languages with structured alphabets and stack operations:

```mermaid
flowchart TD
    subgraph "SEVPA Alphabet Structure"
        INTERNAL["Internal Alphabet\n(no stack operations)"]
        CALL["Call Alphabet\n(push operations)"] 
        RETURN["Return Alphabet\n(pop operations)"]
    end
    
    subgraph "Transition Types"
        INT_TRANS["Internal Transition\ntarget_state, letter, None"]
        CALL_TRANS["Call Transition\nreset to initial_state"]
        RET_TRANS["Return Transition\ntarget_state, letter, 'pop', stack_guard"]
    end
    
    subgraph "Stack Operations"
        PUSH["Push: (state_id, call_letter)"]
        POP["Pop: match stack_guard"]
        EMPTY["Empty marker: '_'"]
    end
    
    CALL --> CALL_TRANS
    CALL_TRANS --> PUSH
    RETURN --> RET_TRANS  
    RET_TRANS --> POP
    INTERNAL --> INT_TRANS
```

**Sources:** [aalpy/automata/Sevpa.py:1-568]()

### SEVPA State Management

The `Sevpa` class maintains complex state with stack operations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `current_state` | Active state | Updated by `step()` method |
| `stack` | Call stack | List with `empty='_'` marker |
| `error_state_reached` | Error tracking | Set when invalid transitions occur |

Key methods include `step()` for transition execution, `transform_access_string()` for prefix computation, and `get_allowed_call_transitions()` for validation.

**Sources:** [aalpy/automata/Sevpa.py:86-414]()

## Tree-based Learning Optimizations  

### Observation Tree Extensions

The `ObservationTree` supports multiple extension and separation strategies:

```mermaid
flowchart TD
    subgraph "Extension Rules"
        NONE["None\n(basic extension)"]
        SEPSEQ["SepSeq\n(separating sequences)"]
        ADS_EXT["ADS\n(adaptive sequences)"]
    end
    
    subgraph "Separation Rules"
        SEPSEQ_SEP["SepSeq\n(witness computation)"]
        ADS_SEP["ADS\n(adaptive discrimination)"]
    end
    
    subgraph "Tree Operations"
        EXPLORE["explore_frontier()"]
        IDENTIFY["identify_frontier()"]
        PROMOTE["promote_frontier_state()"]
    end
    
    SEPSEQ --> EXPLORE
    ADS_EXT --> EXPLORE
    SEPSEQ_SEP --> IDENTIFY
    ADS_SEP --> IDENTIFY
    
    EXPLORE --> PROMOTE
    IDENTIFY --> PROMOTE
```

**Sources:** [aalpy/learning_algs/deterministic/ObservationTree.py:95-610]()

### Apartness Computation

The `Apartness` class provides efficient state discrimination using breadth-first search over observation tree nodes:

```mermaid
flowchart LR
    subgraph "Apartness Detection"
        STATES["Two States"] --> BFS["BFS over successors"]
        BFS --> OUTPUT{"Output\nDifference?"}
        OUTPUT -->|Yes| WITNESS["Return witness\nsequence"]
        OUTPUT -->|No| CONTINUE["Add successors\nto queue"]
        CONTINUE --> BFS
    end
```

The witness computation enables efficient counterexample processing and hypothesis construction.

**Sources:** [aalpy/learning_algs/deterministic/Apartness.py:1-124]()

---

# Page: Counterexample Processing Strategies

# Counterexample Processing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/Sevpa.py](aalpy/automata/Sevpa.py)
- [aalpy/learning_algs/deterministic/ClassificationTree.py](aalpy/learning_algs/deterministic/ClassificationTree.py)
- [aalpy/learning_algs/deterministic/CounterExampleProcessing.py](aalpy/learning_algs/deterministic/CounterExampleProcessing.py)
- [aalpy/learning_algs/deterministic/KV.py](aalpy/learning_algs/deterministic/KV.py)
- [aalpy/utils/BenchmarkSevpaModels.py](aalpy/utils/BenchmarkSevpaModels.py)

</details>



This document covers the various strategies used in AALpy for processing counterexamples during active automata learning. Counterexample processing is a critical component that determines how learning algorithms refine their hypotheses when equivalence oracles provide counterexamples that demonstrate differences between the current hypothesis and the target system.

For information about equivalence oracles that generate counterexamples, see [Equivalence Oracles](#2.3). For details about the L* algorithm family that uses these strategies, see [L* Algorithm Family](#3.1).

## Overview of Counterexample Processing

When an equivalence oracle finds a counterexample during active learning, the learning algorithm must extract useful information from it to refine the current hypothesis. Different processing strategies offer trade-offs between the number of membership queries required and the computational complexity of processing.

```mermaid
graph TD
    EQ["eq_oracle.find_cex(hypothesis)"] --> CEX["counterexample: tuple"]
    CEX --> PROCESS["counterexample processing"]
    PROCESS --> RS["rs_cex_processing"]
    PROCESS --> LINEAR["linear_cex_processing"] 
    PROCESS --> EXP["exponential_cex_processing"]
    PROCESS --> LONGEST["longest_prefix_cex_processing"]
    
    RS --> SUFFIX["distinguishing_suffix"]
    LINEAR --> SUFFIX
    EXP --> SUFFIX
    LONGEST --> SUFFIX
    
    SUFFIX --> UPDATE["hypothesis.update()"]
    UPDATE --> NEWHYP["refined hypothesis"]
```

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:1-220](), [aalpy/learning_algs/deterministic/KV.py:139]()

## Core Processing Strategies

### Rivest-Schapire (RS) Processing

The Rivest-Schapire strategy uses binary search to efficiently find a distinguishing suffix from a counterexample. This is the default and most commonly used strategy.

```mermaid
graph LR
    CEX["counterexample"] --> BINARY["binary search on prefixes"]
    BINARY --> MID["mid = (lower + upper) // 2"]
    MID --> QUERY["sul.query(s_bracket + suffix)"]
    QUERY --> COMPARE["compare with cex output"]
    COMPARE --> ADJ_BOUNDS["adjust lower/upper bounds"]
    ADJ_BOUNDS --> BINARY
    COMPARE --> FOUND["distinguishing suffix found"]
```

The `rs_cex_processing` function implements this strategy with the following key parameters:
- `suffix_closedness`: Controls whether all suffixes are added or just one
- `lower`/`upper`: Bounds for the binary search (can be preset from preprocessing)
- `is_vpa`: Special handling for visibly pushdown automata

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:46-111]()

### Linear Processing

Linear processing examines prefixes sequentially to find where the hypothesis and SUL outputs first differ. It supports both forward (`fwd`) and backward (`bwd`) directions.

```mermaid
graph TD
    START["i = 0"] --> SPLIT["prefix = cex[:i], suffix = cex[i:]"]
    SPLIT --> EXEC["hypothesis.execute_sequence(prefix)"]
    EXEC --> QUERY["sul.query(s_bracket + suffix)"]
    QUERY --> CMP["compare with previous_output"]
    CMP --> DIFF["outputs differ?"]
    DIFF -->|Yes| FOUND["return suffix"]
    DIFF -->|No| INC["i += 1"]
    INC --> SPLIT
```

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:113-158]()

### Exponential Processing

Exponential processing uses exponentially growing step sizes to quickly locate a distinguishing position, then falls back to binary search for fine-grained search.

The algorithm works by:
1. Starting with step size 1 and doubling it each iteration
2. Finding a coarse boundary where outputs change
3. Using `rs_cex_processing` to refine the exact position

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:160-218]()

### Longest Prefix Processing

This strategy finds the longest prefix in the observation table that matches the counterexample beginning, optimized for suffix-closed learning scenarios.

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:11-44]()

## Integration with Learning Algorithms

### Classification Tree Integration

The `ClassificationTree` class integrates counterexample processing through its `process_counterexample` method, which selects the appropriate strategy based on the `cex_processing_fun` parameter.

```mermaid
graph TD
    PROCESS["process_counterexample(cex, hypothesis, cex_processing_fun)"]
    PROCESS --> CHECK_LINEAR["'linear' in cex_processing_fun?"]
    PROCESS --> CHECK_EXP["'exponential' in cex_processing_fun?"]
    PROCESS --> CHECK_RS["cex_processing_fun == 'rs'?"]
    
    CHECK_LINEAR -->|Yes| LINEAR_CALL["linear_cex_processing(sul, cex, hypothesis, ...)"]
    CHECK_EXP -->|Yes| EXP_CALL["exponential_cex_processing(sul, cex, hypothesis, ...)"]
    CHECK_RS -->|Yes| RS_CALL["rs_cex_processing(sul, cex, hypothesis, ...)"]
    
    LINEAR_CALL --> EXTRACT["extract u, a, v from result"]
    EXP_CALL --> EXTRACT
    RS_CALL --> EXTRACT
    
    EXTRACT --> INSERT["_insert_new_leaf(discriminator, old_leaf, new_leaf, position)"]
```

Sources: [aalpy/learning_algs/deterministic/ClassificationTree.py:335-402]()

### Algorithm Parameters

The counterexample processing strategies are available in learning algorithms through the `cex_processing` parameter:

| Strategy | Parameter Value | Description |
|----------|----------------|-------------|
| Rivest-Schapire | `'rs'` | Binary search approach (default) |
| Linear Forward | `'linear_fwd'` | Sequential forward search |
| Linear Backward | `'linear_bwd'` | Sequential backward search |
| Exponential Forward | `'exponential_fwd'` | Exponential then binary search forward |
| Exponential Backward | `'exponential_bwd'` | Exponential then binary search backward |

Sources: [aalpy/learning_algs/deterministic/KV.py:13]()

## Special Handling for Automaton Types

### Visibly Pushdown Automata (VPA)

For VPA learning, counterexample processing requires special handling of stack operations and access string transformations:

```mermaid
graph TD
    VPA_CHECK["is_vpa == True?"]
    VPA_CHECK -->|Yes| TRANSFORM["s_bracket = hypothesis.transform_access_string()"]
    VPA_CHECK -->|No| PREFIX["s_bracket = hypothesis.current_state.prefix"]
    
    TRANSFORM --> STACK_DISC["discriminator = (access_string_tuple, suffix_tuple)"]
    PREFIX --> NORMAL_DISC["discriminator = suffix"]
    
    STACK_DISC --> VPA_LEAF["compute new_leaf_access_string with stack considerations"]
    NORMAL_DISC --> NORMAL_LEAF["new_leaf_access_string = u_state.prefix + (a,)"]
```

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:87-89](), [aalpy/learning_algs/deterministic/ClassificationTree.py:380-392]()

### Mealy vs DFA/Moore Machines

Different automaton types require different output handling during counterexample processing:

- **DFA/VPA**: Uses boolean acceptance values and negation for leaf positioning
- **Moore**: Queries the SUL for output values
- **Mealy**: Uses transition-based outputs from SUL queries

Sources: [aalpy/learning_algs/deterministic/ClassificationTree.py:393-397](), [aalpy/learning_algs/deterministic/ClassificationTree.py:423-427]()

## Performance Trade-offs

### Query Complexity

| Strategy | Worst Case Queries | Average Case | Best For |
|----------|-------------------|--------------|----------|
| RS (Binary Search) | O(log n) | O(log n) | General purpose, balanced |
| Linear | O(n) | O(n/2) | Short counterexamples |
| Exponential | O(log n) | O(log n) | Long counterexamples |
| Longest Prefix | O(1) per suffix | O(1) per suffix | Suffix-closed scenarios |

### Computational Overhead

The `suffix_closedness` parameter significantly affects the number of suffixes generated:
- `True`: All suffixes of the distinguishing suffix are added to the observation table
- `False`: Only the distinguishing suffix itself is added

This creates a trade-off between table size and the number of learning rounds required.

Sources: [aalpy/learning_algs/deterministic/CounterExampleProcessing.py:104-110]()

---

# Page: Adaptive and Reference-Guided Learning

# Adaptive and Reference-Guided Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/base/SUL.py](aalpy/base/SUL.py)
- [aalpy/learning_algs/adaptive/AdaptiveLSharp.py](aalpy/learning_algs/adaptive/AdaptiveLSharp.py)
- [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py](aalpy/learning_algs/adaptive/AdaptiveObservationTree.py)
- [aalpy/learning_algs/adaptive/StateMatching.py](aalpy/learning_algs/adaptive/StateMatching.py)
- [aalpy/learning_algs/adaptive/__init__.py](aalpy/learning_algs/adaptive/__init__.py)
- [aalpy/learning_algs/deterministic/ADS.py](aalpy/learning_algs/deterministic/ADS.py)
- [aalpy/learning_algs/deterministic/Apartness.py](aalpy/learning_algs/deterministic/Apartness.py)
- [aalpy/learning_algs/deterministic/LSharp.py](aalpy/learning_algs/deterministic/LSharp.py)
- [aalpy/learning_algs/deterministic/ObservationTree.py](aalpy/learning_algs/deterministic/ObservationTree.py)

</details>



This document covers AALpy's adaptive learning capabilities, which use existing reference models to accelerate the learning of new systems. This approach builds on the L# algorithm (see [L* Algorithm Family](#3.1)) by incorporating two key techniques: rebuilding and state matching. For general active learning concepts, see [Active Learning Algorithms](#3).

## Overview

Adaptive learning in AALpy is implemented through the `run_adaptive_Lsharp` function, which extends the standard L# algorithm with reference-guided optimizations. The approach assumes that you have one or more existing automaton models (references) that share some behavioral similarities with the system under learning.

### Key Architecture Components

```mermaid
graph TB
    subgraph "Standard L# Components"
        OBS_TREE["ObservationTree"]
        LSHARP["run_Lsharp"]
    end
    
    subgraph "Adaptive Extensions"
        ADAPTIVE_OBS["AdaptiveObservationTree"]
        ADAPTIVE_LSHARP["run_adaptive_Lsharp"]
        STATE_MATCH["StateMatching"]
        TOTAL_MATCH["TotalStateMatching"]
        APPROX_MATCH["ApproximateStateMatching"]
    end
    
    subgraph "Reference Models"
        REF_MODELS["Reference Automata"]
        COMBINED_MODEL["Combined Model"]
        PREFIX_MAP["Prefix Maps"]
        CHAR_MAP["Characterization Maps"]
    end
    
    ADAPTIVE_LSHARP --> ADAPTIVE_OBS
    ADAPTIVE_OBS --> OBS_TREE
    ADAPTIVE_OBS --> STATE_MATCH
    STATE_MATCH --> TOTAL_MATCH
    STATE_MATCH --> APPROX_MATCH
    REF_MODELS --> COMBINED_MODEL
    REF_MODELS --> PREFIX_MAP
    REF_MODELS --> CHAR_MAP
    ADAPTIVE_OBS --> COMBINED_MODEL
```

Sources: [aalpy/learning_algs/adaptive/AdaptiveLSharp.py:9-148](), [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:10-512](), [aalpy/learning_algs/adaptive/StateMatching.py:4-397]()

## Core Components

### AdaptiveObservationTree

The `AdaptiveObservationTree` class extends the standard `ObservationTree` with reference-guided capabilities. It maintains additional data structures for managing reference models and state matching relationships.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `references` | List of reference automata | `get_combined_model()` |
| `combined_model` | Unified model from all references | `add_ref_transitions_to_states()` |
| `prefixes_map` | Maps reference states to access sequences | `compute_prefix_map()` |
| `characterization_map` | Maps states to separating sequences | `compute_characterization_map()` |
| `state_matcher` | Handles state matching logic | `update_matching()` |

Sources: [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:11-51]()

### State Matching Framework

State matching maintains a correspondence between basis states in the observation tree and states in the reference models. This enables the algorithm to leverage reference model structure for faster learning.

```mermaid
graph TD
    subgraph "State Matching Process"
        BASIS_STATE["Basis State"]
        REF_STATES["Reference States"]
        MATCHING["Matching Calculation"]
        BEST_MATCH["Best Match Selection"]
    end
    
    subgraph "Matching Types"
        TOTAL["TotalStateMatching<br/>Exact output match"]
        APPROX["ApproximateStateMatching<br/>Ratio-based similarity"]
    end
    
    BASIS_STATE --> MATCHING
    REF_STATES --> MATCHING
    MATCHING --> TOTAL
    MATCHING --> APPROX
    TOTAL --> BEST_MATCH
    APPROX --> BEST_MATCH
    
    subgraph "Usage in Learning"
        BEST_MATCH --> PRIORITIZED_ID["Prioritized Identification"]
        BEST_MATCH --> MATCH_REFINE["Match Refinement"]
        BEST_MATCH --> MATCH_SEP["Match Separation"]
    end
```

Sources: [aalpy/learning_algs/adaptive/StateMatching.py:4-165]()

## Rebuilding Procedure

Rebuilding accelerates learning by leveraging prefix information from reference models to construct initial parts of the observation tree before the main learning loop begins.

### Rebuilding Workflow

1. **Extract Prefixes**: Compute access sequences for all states in reference models
2. **Find Pairs**: Identify basis-frontier state pairs that exist in reference models
3. **Query Separating Sequences**: Use reference model structure to find distinguishing sequences
4. **Prioritized Promotion**: Promote frontier states that align with reference prefixes

```mermaid
sequenceDiagram
    participant AOT as "AdaptiveObservationTree"
    participant REF as "Reference Models"
    participant SUL as "System Under Learning"
    
    AOT->>REF: compute_prefix_map()
    AOT->>REF: compute_characterization_map()
    AOT->>AOT: find_frontier_new_basis()
    AOT->>REF: find_distinguishing_seq_partial()
    AOT->>SUL: query(separating_sequence)
    AOT->>AOT: prioritized_promotion()
    AOT->>AOT: Repeat until no more pairs found
```

Sources: [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:337-354](), [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:370-413]()

## State Matching Techniques

### Total State Matching

`TotalStateMatching` requires exact correspondence between basis states and reference states. Two states match if they produce identical outputs for all defined input sequences over the shared alphabet.

**Key characteristics:**
- Binary matching: states either match completely (score = 1) or not at all (score = 0)
- Strict requirement for output equivalence
- Suitable when reference models are highly similar to the target system

Sources: [aalpy/learning_algs/adaptive/StateMatching.py:167-282]()

### Approximate State Matching

`ApproximateStateMatching` uses a ratio-based similarity measure, allowing partial matches between states. The score represents the fraction of matching outputs over all compared input sequences.

**Key characteristics:**
- Continuous matching scores between 0 and 1
- More tolerant of differences between reference and target systems
- Maintains `[matching_outputs, total_outputs]` counters for each state pair

Sources: [aalpy/learning_algs/adaptive/StateMatching.py:285-397]()

## Algorithm Workflow

The adaptive L# algorithm combines standard L# operations with reference-guided enhancements:

```mermaid
flowchart TD
    START["run_adaptive_Lsharp()"] --> INIT_TREE["Initialize AdaptiveObservationTree"]
    INIT_TREE --> REBUILD{Rebuilding enabled?}
    REBUILD -->|Yes| REBUILD_PROC["rebuild_obs_tree()"]
    REBUILD -->|No| MATCHING_INIT
    REBUILD_PROC --> MATCHING_INIT{State matching enabled?}
    MATCHING_INIT -->|Yes| INIT_MATCHER["Initialize StateMatching"]
    MATCHING_INIT -->|No| MAIN_LOOP
    INIT_MATCHER --> MAIN_LOOP["Main Learning Loop"]
    
    subgraph "Enhanced Learning Loop"
        MAIN_LOOP --> BUILD_HYP["build_hypothesis()"]
        BUILD_HYP --> ADEQUATE{Tree adequate?}
        ADEQUATE -->|No| COMPLETE_BASIS["make_basis_complete()"]
        COMPLETE_BASIS --> IDENTIFY["make_frontiers_identified_with_matching()"]
        IDENTIFY --> MATCH_OPS["match_refinement() & match_separation()"]
        MATCH_OPS --> ADEQUATE
        ADEQUATE -->|Yes| EQ_QUERY["Equivalence Query"]
        EQ_QUERY --> CEX{Counterexample?}
        CEX -->|Yes| PROCESS_CEX["process_counter_example()"]
        PROCESS_CEX --> BUILD_HYP
        CEX -->|No| RETURN["Return Hypothesis"]
    end
```

Sources: [aalpy/learning_algs/adaptive/AdaptiveLSharp.py:90-148](), [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:72-99]()

## Enhanced Tree Operations

The adaptive observation tree extends standard operations with reference-guided optimizations:

### Prioritized Identification

When identifying frontier states, the algorithm first attempts to use separating sequences from matching reference states before falling back to standard separation methods.

```python
# Key method signatures:
identify_frontier_with_matching(frontier_state)
identify_frontier_with_identifiers(frontier_state, identifiers)
```

### Match-Based Refinement and Separation

Two additional rules operate when the observation tree is adequate:

1. **Match Refinement**: Distinguishes between multiple reference states that match the same basis state
2. **Match Separation**: Isolates frontier states that correspond to unmatched reference states

Sources: [aalpy/learning_algs/adaptive/AdaptiveObservationTree.py:163-277]()

## Usage and Configuration

### Function Signature

```python
def run_adaptive_Lsharp(alphabet, sul, references, eq_oracle, automaton_type,
                        extension_rule=None, separation_rule="SepSeq",
                        rebuilding=True, state_matching="Approximate",
                        samples=None, max_learning_rounds=None,
                        cache_and_non_det_check=True, return_data=False, print_level=2)
```

### Key Parameters

| Parameter | Options | Description |
|-----------|---------|-------------|
| `references` | List of automata | Reference models to guide learning |
| `rebuilding` | Boolean | Enable rebuilding procedure |
| `state_matching` | `"Total"`, `"Approximate"`, `None` | State matching strategy |
| `extension_rule` | `None`, `"SepSeq"`, `"ADS"` | Tree extension strategy |
| `separation_rule` | `"SepSeq"`, `"ADS"` | State separation strategy |

### Return Data Enhancement

When `return_data=True`, the function returns additional metrics:
- `rebuild_states`: Number of states discovered through rebuilding
- `matching_states`: Number of states discovered through state matching
- `matching_type`: Type of state matching used

Sources: [aalpy/learning_algs/adaptive/AdaptiveLSharp.py:9-148]()

---

# Page: Testing and Benchmarks

# Testing and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/SULs/__init__.py](aalpy/SULs/__init__.py)
- [aalpy/automata/Vpa.py](aalpy/automata/Vpa.py)
- [aalpy/utils/BenchmarkVpaModels.py](aalpy/utils/BenchmarkVpaModels.py)
- [tests/oracles/test_baseOracle.py](tests/oracles/test_baseOracle.py)
- [tests/oracles/test_kWayTransitionCoverageEqOracle.py](tests/oracles/test_kWayTransitionCoverageEqOracle.py)
- [tests/test_charSet.py](tests/test_charSet.py)
- [tests/test_deterministic.py](tests/test_deterministic.py)
- [tests/test_non_deterministic.py](tests/test_non_deterministic.py)
- [tests/test_stochastic.py](tests/test_stochastic.py)

</details>



This page documents AALpy's testing infrastructure and benchmark models used to validate the correctness of learning algorithms, equivalence oracles, and automaton implementations. The testing system ensures reliability across all supported automaton types and learning approaches.

For information about individual learning algorithms, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For details on specific automaton types being tested, see [Automaton Types Reference](#5).

## Testing Infrastructure Overview

AALpy employs a comprehensive testing framework that validates learning algorithms, equivalence oracles, and automaton implementations across multiple dimensions. The testing infrastructure is organized into several categories:

```mermaid
graph TD
    subgraph "Test Categories"
        DETTEST["DeterministicTest"]
        STOCHTEST["StochasticTest"] 
        NDETTEST["NonDeterministicTest"]
        CHARTEST["TestCharSet"]
        ORACLETEST["BaseOracleTests"]
    end
    
    subgraph "Core Test Components"
        SUL["AutomatonSUL"]
        ORACLES["Equivalence Oracles"]
        LEARNALGS["Learning Algorithms"]
        BENCHMODELS["Benchmark Models"]
    end
    
    subgraph "Validation Methods"
        BISIM["bisimilar()"]
        MODELCHECK["model_check_experiment()"]
        PROPCHECK["Property-based Validation"]
        WMETHOD["WMethodEqOracle Validation"]
    end
    
    DETTEST --> SUL
    DETTEST --> ORACLES
    DETTEST --> LEARNALGS
    
    STOCHTEST --> SUL
    STOCHTEST --> ORACLES
    STOCHTEST --> LEARNALGS
    
    NDETTEST --> SUL
    NDETTEST --> ORACLES
    NDETTEST --> LEARNALGS
    
    SUL --> BENCHMODELS
    LEARNALGS --> BISIM
    LEARNALGS --> MODELCHECK
    ORACLETEST --> WMETHOD

    style DETTEST fill:#e1f5fe
    style STOCHTEST fill:#e8f5e8
    style NDETTEST fill:#fff3e0
    style CHARTEST fill:#f3e5f5
```

**Testing Infrastructure Components**

Sources: [tests/test_deterministic.py:1-203](), [tests/test_stochastic.py:1-71](), [tests/test_non_deterministic.py:1-31](), [tests/test_charSet.py:1-69](), [tests/oracles/test_baseOracle.py:1-55]()

## Deterministic Algorithm Testing

The `DeterministicTest` class provides comprehensive validation of L*, KV, and other deterministic learning algorithms across different configurations and automaton types.

### Test Configuration Matrix

| Test Method | Purpose | Coverage |
|-------------|---------|----------|
| `test_closing_strategies()` | Validates closure strategies | 'shortest_first', 'longest_first', 'single' |
| `test_suffix_closedness()` | Tests E-set suffix closure | True/False suffix closedness |
| `test_cex_processing()` | Validates counterexample processing | None, 'longest_prefix', 'rs' |
| `test_eq_oracles()` | Tests all equivalence oracles | 11 different oracle types |
| `test_all_configuration_combinations()` | Exhaustive configuration testing | All parameter combinations |

### Equivalence Oracle Coverage

The testing framework validates these equivalence oracles:

```mermaid
graph LR
    subgraph "Tested Oracles"
        RANDOMWALK["RandomWalkEqOracle"]
        STATEPREFIX["StatePrefixEqOracle"] 
        TRANSFOCUS["TransitionFocusOracle"]
        WMETHOD["WMethodEqOracle"]
        WPMETHOD["WpMethodEqOracle"]
        RWPMETHOD["RandomWpMethodEqOracle"]
        RANDOMWMETHOD["RandomWMethodEqOracle"]
        BFEXPLORE["BreadthFirstExplorationEqOracle"]
        RANDOMWORD["RandomWordEqOracle"]
        CACHEBASED["CacheBasedEqOracle"]
        KWAYSTATE["KWayStateCoverageEqOracle"]
    end
    
    subgraph "Validation Method"
        WVALIDATION["WMethodEqOracle<br/>Validation"]
    end
    
    RANDOMWALK --> WVALIDATION
    STATEPREFIX --> WVALIDATION
    TRANSFOCUS --> WVALIDATION
    WMETHOD --> WVALIDATION
    WPMETHOD --> WVALIDATION
    RWPMETHOD --> WVALIDATION
    RANDOMWMETHOD --> WVALIDATION
    BFEXPLORE --> WVALIDATION
    RANDOMWORD --> WVALIDATION
    CACHEBASED --> WVALIDATION
    KWAYSTATE --> WVALIDATION
```

**Validation Process**

The `prove_equivalence()` method uses bisimulation checking to validate learned models:

```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant SUL as "AutomatonSUL"
    participant Oracle as "Equivalence Oracle"
    participant Learner as "run_Lstar"
    participant Validator as "bisimilar()"
    
    Test->>SUL: Create SUL from benchmark model
    Test->>Oracle: Initialize with alphabet and SUL
    Test->>Learner: Learn model with specific configuration
    Learner->>Test: Return learned automaton
    Test->>Validator: Check bisimilarity with correct model
    Validator->>Test: Return equivalence result
```

Sources: [tests/test_deterministic.py:17-28](), [tests/test_deterministic.py:100-143](), [tests/test_deterministic.py:145-202]()

## Stochastic Algorithm Testing

The `StochasticTest` class validates stochastic learning algorithms using property-based stopping criteria and model checking.

### Property-Based Validation

Stochastic tests use PRISM model checking to validate learned models against known properties:

```mermaid
graph TB
    subgraph "Test Configuration"
        MDPMODEL["MDP Benchmark Model"]
        MINROUNDS["min_rounds: 10"]
        MAXROUNDS["max_rounds: 500"]
        PROPS["PRISM Properties"]
        CORRECTVALS["Correct Property Values"]
        TOLERANCE["Tolerance: 0.02"]
    end
    
    subgraph "Learning Parameters"
        AUTTYPE["automaton_type: ['mdp', 'smm']"]
        STRATEGY["similarity_strategy: ['classic', 'normal', 'chi2']"]
        CEXPROC["cex_processing: [None, 'longest_prefix']"]
        SAMPLECEX["samples_cex_strategy: [None, 'bfs', 'random:200:0.3']"]
    end
    
    subgraph "Validation Process"
        STOCHLSTAR["run_stochastic_Lstar"]
        MODELCHECK["model_check_experiment"]
        COMPARISON["Property Value Comparison"]
    end
    
    MDPMODEL --> STOCHLSTAR
    AUTTYPE --> STOCHLSTAR
    STRATEGY --> STOCHLSTAR
    CEXPROC --> STOCHLSTAR
    SAMPLECEX --> STOCHLSTAR
    
    STOCHLSTAR --> MODELCHECK
    PROPS --> MODELCHECK
    MODELCHECK --> COMPARISON
    CORRECTVALS --> COMPARISON
    COMPARISON --> TOLERANCE
```

Sources: [tests/test_stochastic.py:12-70](), [tests/test_stochastic.py:25-26](), [tests/test_stochastic.py:48-56]()

## Non-Deterministic Algorithm Testing

The `NonDeterministicTest` validates ONFSM learning using iterative testing with random models.

### ONFSM Learning Validation

```mermaid
graph LR
    subgraph "Test Loop (100 iterations)"
        BENCHMARK["get_benchmark_ONFSM()"]
        SUL["AutomatonSUL(onfsm)"]
        ORACLE["RandomWordEqOracle"]
        LEARNER["run_non_det_Lstar"]
        VALIDATOR["RandomWalkEqOracle"]
    end
    
    BENCHMARK --> SUL
    SUL --> ORACLE
    ORACLE --> LEARNER
    LEARNER --> VALIDATOR
    VALIDATOR --> BENCHMARK
    
    style BENCHMARK fill:#e1f5fe
    style LEARNER fill:#e8f5e8
    style VALIDATOR fill:#fff3e0
```

The test validates that:
- No counterexamples are found by the validation oracle
- Learned model has the same number of states as the original

Sources: [tests/test_non_deterministic.py:6-31]()

## Benchmark Models

AALpy provides extensive benchmark models for testing different automaton types and learning scenarios.

### VPA Benchmark Suite

The `BenchmarkVpaModels.py` module provides a comprehensive collection of Visibly Pushdown Automata for testing:

| Model Function | Language Type | Complexity |
|----------------|---------------|------------|
| `vpa_L1()` | Simple balanced parentheses | Basic |
| `vpa_L2()` | Multi-symbol balanced | Intermediate |
| `vpa_L3()` | Complex nested structure | Advanced |
| `vpa_L4()` | Dyck language order 2 | Standard |
| `vpa_L6()` | Dyck language order 3 | Complex |
| `vpa_L8()` | Dyck language order 4 | Very Complex |
| `vpa_L10()` | Mixed internal/push-pop | Hybrid |
| `vpa_json()` | JSON structure validation | Real-world |

### Benchmark Model Architecture

```mermaid
graph TD
    subgraph "VPA Benchmark Categories"
        DYCK["Dyck Languages<br/>vpa_L4, vpa_L6, vpa_L8"]
        NESTED["Nested Structures<br/>vpa_L1, vpa_L2, vpa_L3"]
        MIXED["Mixed Alphabets<br/>vpa_L10, vpa_L11, vpa_L12"]
        REALWORLD["Real-world Models<br/>vpa_json, arithmetics_vpa"]
        SPECIAL["Special Cases<br/>vpa_for_odd_parentheses, vpa_for_even_parentheses"]
    end
    
    subgraph "Model Components"
        CALLSET["call_alphabet"]
        RETURNSET["return_alphabet"] 
        INTERNALSET["internal_alphabet"]
        STATESETUP["state_setup"]
    end
    
    DYCK --> CALLSET
    NESTED --> CALLSET
    MIXED --> INTERNALSET
    REALWORLD --> STATESETUP
    
    CALLSET --> RETURNSET
    RETURNSET --> INTERNALSET
    INTERNALSET --> STATESETUP
```

### Arithmetic Expression VPA

The benchmark suite includes a sophisticated arithmetic expression validator that generates test data dynamically:

```mermaid
sequenceDiagram
    participant Gen as "gen_arithmetic_data()"
    participant SUL as "ArithmeticSUL"
    participant Parser as "ast.parse()"
    participant Converter as "convert_i_o_traces_for_RPNI()"
    
    Gen->>SUL: Create arithmetic expression SUL
    Gen->>Gen: Generate random sequences
    loop For each sequence
        Gen->>SUL: Query with expression
        SUL->>Parser: Parse expression
        Parser->>SUL: Return validity
        SUL->>Gen: Return trace
    end
    Gen->>Converter: Convert to RPNI format
    Converter->>Gen: Return formatted data
```

Sources: [aalpy/utils/BenchmarkVpaModels.py:6-465](), [aalpy/utils/BenchmarkVpaModels.py:353-401]()

## Characterization Set Testing

The `TestCharSet` class validates characterization set computation across different automaton types and configuration options.

### Test Coverage Matrix

| Test Method | Validation Target | Configuration Options |
|-------------|-------------------|----------------------|
| `test_can_differentiate()` | State differentiation | init_with_alphabet, online_suffix_closure, split_all_blocks |
| `test_suffix_closed()` | Suffix closure property | All combinations of boolean flags |

### Automaton Coverage

The characterization set tests validate functionality across these benchmark models:

- Angluin DFA/Mealy/Moore examples
- MQTT protocol models
- OpenSSL TLS models  
- TCP protocol models

```mermaid
graph TB
    subgraph "Test Models"
        ANGLUIN["Angluin Examples<br/>DFA, Mealy, Moore"]
        MQTT["MQTT Protocol<br/>emqtt__two_client_will_retain"]
        OPENSSL["OpenSSL TLS<br/>OpenSSL_1.0.2_server_regular"] 
        TCP["TCP Protocol<br/>TCP_Linux_Client"]
    end
    
    subgraph "Characterization Properties"
        DIFFERENTIATE["State Differentiation"]
        SUFFIXCLOSED["Suffix Closure"]
        UNIQUERESPONSE["Unique Response Vectors"]
    end
    
    ANGLUIN --> DIFFERENTIATE
    MQTT --> DIFFERENTIATE
    OPENSSL --> DIFFERENTIATE
    TCP --> DIFFERENTIATE
    
    DIFFERENTIATE --> SUFFIXCLOSED
    DIFFERENTIATE --> UNIQUERESPONSE
```

Sources: [tests/test_charSet.py:9-18](), [tests/test_charSet.py:20-45](), [tests/test_charSet.py:47-68]()

## Oracle Testing Framework

The `BaseOracleTests` class provides a foundation for validating equivalence oracle correctness.

### Oracle Validation Process

```mermaid
graph LR
    subgraph "Test Setup"
        GENDFA["generate_random_dfa()"]
        LEARNSUL["Learning SUL"]
        VALSUL["Validation SUL"]
    end
    
    subgraph "Learning Phase"
        ORACLE["Test Oracle"]
        RUNLSTAR["run_Lstar()"]
        LEARNED["Learned Model"]
    end
    
    subgraph "Validation Phase"
        WMETHOD["WMethodEqOracle"]
        FINDCEX["find_cex()"]
        RESULT["Validation Result"]
    end
    
    GENDFA --> LEARNSUL
    GENDFA --> VALSUL
    LEARNSUL --> ORACLE
    ORACLE --> RUNLSTAR
    RUNLSTAR --> LEARNED
    LEARNED --> WMETHOD
    VALSUL --> WMETHOD
    WMETHOD --> FINDCEX
    FINDCEX --> RESULT
```

The validation ensures that learned models using test oracles are equivalent to models learned with the W-Method oracle, which provides theoretical correctness guarantees.

Sources: [tests/oracles/test_baseOracle.py:9-55](), [tests/oracles/test_kWayTransitionCoverageEqOracle.py:1-42]()

## Running Tests

The testing infrastructure supports various execution modes and can be extended for new automaton types or learning algorithms. Tests validate both algorithmic correctness and implementation robustness across the full spectrum of AALpy's capabilities.

Sources: [tests/test_deterministic.py:1-203](), [tests/test_stochastic.py:1-71](), [tests/test_non_deterministic.py:1-31](), [tests/test_charSet.py:1-69](), [tests/oracles/test_baseOracle.py:1-55](), [aalpy/utils/BenchmarkVpaModels.py:1-466]()