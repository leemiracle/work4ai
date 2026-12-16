<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 8 Testing and Benchmarks · fetched 2026-11-16 -->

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