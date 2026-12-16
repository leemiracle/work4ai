<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 4 Passive Learning Algorithms · fetched 2026-11-16 -->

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

