<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 7 Advanced Topics · fetched 2026-11-16 -->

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

