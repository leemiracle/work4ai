<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepSeek-Prover-V1.5 · page 2 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/RMaxTS.py](configs/RMaxTS.py)
- [configs/sampling.py](configs/sampling.py)

</details>



This document provides a comprehensive overview of the DeepSeek-Prover-V1.5 system architecture, detailing its core components, their relationships, and the overall workflow. It focuses on the structural organization of the system rather than implementation details or usage instructions. For information on specific models, see [DeepSeek-Prover Models](#2.1); for detailed information about proof search algorithms, see [Proof Search Algorithms](#2.2); and for integration details with Lean 4, see [Integration with Lean 4](#2.3).

## Core Components Overview

DeepSeek-Prover-V1.5 is built around three primary components that work together to generate and verify mathematical proofs:

1. **Language Models**: Specialized language models trained for formal theorem proving
2. **Proof Search Algorithms**: Algorithms that guide the exploration of the proof space
3. **Lean 4 Integration**: Interface with the Lean 4 proof assistant for verification

The following diagram illustrates the high-level architecture of the system:

```mermaid
graph TD
    subgraph "Core Components"
        LM["Language Models"]
        PS["Proof Search Algorithms"]
        LA["Lean 4 Interface"]
    end
    
    subgraph "Language Models"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Proof Search Algorithms"
        RMaxTS["RMaxTS Algorithm"]
        Sampling["Basic Sampling"]
        FewShot["Few-shot Sampling"]
    end
    
    subgraph "Lean Integration"
        Verifier["Lean Verifier"]
        Mathlib["mathlib4 Library"]
    end
    
    LM --- PS
    PS --- LA
    LA --- Verifier
    Verifier --- Mathlib
```

Sources: [README.md:57-61](), [configs/RMaxTS.py:2-3](), [configs/sampling.py:2-3]()

## Language Models

DeepSeek-Prover-V1.5 employs three variants of language models, each representing different training stages:

1. **DeepSeek-Prover-V1.5-Base**: The foundation model pre-trained on DeepSeekMath-Base with specialization in formal mathematical languages
2. **DeepSeek-Prover-V1.5-SFT**: Enhanced through supervised fine-tuning on formal theorem proving datasets
3. **DeepSeek-Prover-V1.5-RL**: Further refined through reinforcement learning from proof assistant feedback (RLPAF)

The progression from Base to SFT to RL represents increasing capability in theorem proving, as shown in the evaluation results in the README.

```mermaid
flowchart LR
    A["DeepSeekMath-Base"] --> B["DeepSeek-Prover-V1.5-Base"]
    B --> |"Supervised Fine-Tuning"| C["DeepSeek-Prover-V1.5-SFT"]
    C --> |"Reinforcement Learning\nfrom Proof Assistant Feedback"| D["DeepSeek-Prover-V1.5-RL"]
```

Sources: [README.md:61-61](), [README.md:78-82]()

## Proof Search Algorithms

The system implements several proof search algorithms that explore the proof space in different ways:

1. **RMaxTS**: A variant of Monte-Carlo tree search that employs an intrinsic-reward-driven exploration strategy to generate diverse proof paths
2. **Basic Sampling**: A straightforward approach that samples multiple proofs and checks their validity
3. **Few-shot Sampling**: An enhanced sampling approach that uses few-shot examples to guide the proof generation

Each algorithm can be configured with different parameters to optimize its performance for specific theorem proving tasks.

### RMaxTS Algorithm

The RMaxTS algorithm is the most advanced proof search method in the system. It uses:

- An intrinsic reward mechanism to explore diverse proof paths
- A Monte-Carlo tree search variant for systematic exploration
- Feedback from the Lean 4 verifier to guide the search

Key configuration parameters for RMaxTS include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `gamma` | Discount factor for future rewards | 0.99 |
| `sample_num` | Number of samples to generate | 6400 |
| `concurrent_num` | Number of concurrent proof attempts | 32 |
| `tactic_state_comment` | Whether to include tactic state comments | True |

Sources: [configs/RMaxTS.py:26-35]()

### Sampling Algorithm

The basic sampling algorithm takes a simpler approach:

- Generates multiple proof candidates
- Verifies each candidate with Lean 4
- Returns successful proofs

Key configuration parameters for the sampling algorithm include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sample_num` | Number of samples to generate | 128 |
| `log_interval` | Interval for logging progress | 32 |

Sources: [configs/sampling.py:26-31]()

## System Workflow

The following diagram illustrates the typical workflow of the DeepSeek-Prover-V1.5 system when generating and verifying proofs:

```mermaid
sequenceDiagram
    participant User
    participant Config as "Configuration"
    participant Model as "Language Model"
    participant Search as "Proof Search"
    participant Lean as "Lean 4 Verifier"
    
    User->>Config: Set algorithm and parameters
    User->>Config: Select model variant
    User->>Config: Choose dataset
    
    loop For each theorem
        Config->>Search: Initialize search
        Search->>Model: Request proof candidates
        Model->>Search: Generate proof candidates
        
        loop Exploration
            Search->>Lean: Verify proof attempt
            Lean-->>Search: Verification feedback
            
            alt When using RMaxTS
                Search->>Search: Update intrinsic rewards
                Search->>Model: Request refined proof
                Model->>Search: Generate refined proof
            end
        end
        
        Search-->>User: Return valid proof or failure
    end
```

Sources: [README.md:135-145](), [configs/RMaxTS.py](), [configs/sampling.py]()

## Component Interactions

The following diagram illustrates how the different components interact with each other in the system:

```mermaid
graph TD
    subgraph "User Interface"
        Launch["prover.launch"]
        Summarize["prover.summarize"]
    end
    
    subgraph "Configuration"
        RMaxTSConfig["configs/RMaxTS.py"]
        SamplingConfig["configs/sampling.py"]
    end
    
    subgraph "Proof Search"
        RMaxTSAlgo["RMaxTS Algorithm"]
        SamplingAlgo["Sampling Algorithm"]
    end
    
    subgraph "Language Models"
        BaseModel["DeepSeek-Prover-V1.5-Base"]
        SFTModel["DeepSeek-Prover-V1.5-SFT"]
        RLModel["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Lean Integration"
        LeanVerifier["Lean Verifier"]
        Mathlib4["mathlib4 Library"]
    end
    
    subgraph "Datasets"
        MiniF2F["minif2f.jsonl"]
        ProofNet["proofnet.jsonl"]
    end
    
    Launch --> RMaxTSConfig
    Launch --> SamplingConfig
    Summarize --> RMaxTSConfig
    Summarize --> SamplingConfig
    
    RMaxTSConfig --> RMaxTSAlgo
    SamplingConfig --> SamplingAlgo
    
    RMaxTSAlgo --> RLModel
    SamplingAlgo --> |"Can use any model"| BaseModel
    SamplingAlgo --> |"Can use any model"| SFTModel
    SamplingAlgo --> |"Can use any model"| RLModel
    
    RMaxTSAlgo --> LeanVerifier
    SamplingAlgo --> LeanVerifier
    
    LeanVerifier --> Mathlib4
    
    RMaxTSAlgo --> MiniF2F
    SamplingAlgo --> MiniF2F
    SamplingAlgo --> ProofNet
```

Sources: [README.md:135-145](), [configs/RMaxTS.py](), [configs/sampling.py]()

## Configuration and Parameters

The system's behavior is controlled through configuration files that specify parameters for the models, proof search algorithms, and Lean integration. Key configuration parameters include:

### Model Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `model_path` | Path to the model | 'deepseek-ai/DeepSeek-Prover-V1.5-RL' |
| `mode` | Proof generation mode | 'cot' (chain-of-thought) |
| `temperature` | Sampling temperature | 1.0 |
| `max_tokens` | Maximum tokens to generate | 2048 |
| `top_p` | Top-p sampling parameter | 0.95 |

### Lean Integration Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `lean_max_concurrent_requests` | Maximum concurrent Lean requests | 64 |
| `lean_memory_limit` | Memory limit for Lean (GB) | 10 |
| `lean_timeout` | Timeout for Lean verification (seconds) | 300 |

### Dataset Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `data_path` | Path to the dataset | 'datasets/minif2f.jsonl' |
| `data_split` | Dataset split to use | 'test' or ['valid', 'test'] |
| `data_repeat` | Number of times to repeat the dataset | 1 or 16 |

Sources: [configs/RMaxTS.py:5-35](), [configs/sampling.py:5-31]()

## System Requirements and Dependencies

The DeepSeek-Prover-V1.5 system has the following requirements:

- **Platform**: Linux
- **Python version**: Python 3.10
- **External Dependencies**:
  - Lean 4 proof assistant
  - mathlib4 library (included as a Git submodule)

```mermaid
graph TD
    subgraph "System Requirements"
        Linux["Linux Platform"]
        Python["Python 3.10"]
    end
    
    subgraph "External Dependencies"
        Lean["Lean 4 Proof Assistant"]
        Mathlib["mathlib4 Library"]
    end
    
    subgraph "System Components"
        Models["DeepSeek-Prover Models"]
        Algorithms["Proof Search Algorithms"]
        Scripts["Python Scripts"]
    end
    
    Linux --> Scripts
    Python --> Scripts
    Lean --> Algorithms
    Mathlib --> Lean
    Scripts --> Models
    Scripts --> Algorithms
```

Sources: [README.md:101-107]()

## Deployment and Execution

The system is designed to be run using Python scripts that orchestrate the interaction between the language models, proof search algorithms, and Lean verifier. The main scripts for deploying experiments are:

- `prover.launch`: Launches a proof search experiment with specified configuration
- `prover.summarize`: Gathers and summarizes results from an experiment

A typical execution flow involves:

1. Setting up the environment with Lean 4 and mathlib4
2. Selecting a configuration file specifying the model, algorithm, and parameters
3. Running the `prover.launch` script to start the proof search
4. Using the `prover.summarize` script to analyze results

Sources: [README.md:135-145]()

---

