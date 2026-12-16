<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 3 Active Learning Algorithms · fetched 2026-11-16 -->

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

