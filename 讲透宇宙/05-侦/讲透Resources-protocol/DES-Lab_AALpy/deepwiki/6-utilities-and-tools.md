<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 6 Utilities and Tools · fetched 2026-11-16 -->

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

