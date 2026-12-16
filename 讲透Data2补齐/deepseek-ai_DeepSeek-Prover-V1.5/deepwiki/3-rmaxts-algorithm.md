<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepSeek-Prover-V1.5 · page 3 RMaxTS Algorithm · fetched 2026-11-22 -->

# RMaxTS Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/RMaxTS.py](configs/RMaxTS.py)

</details>



## Purpose and Scope
This document provides an overview of the RMaxTS (Reward Maximizing Tree Search) algorithm, a core component of the DeepSeek-Prover-V1.5 system. RMaxTS is an advanced proof search algorithm that combines Monte-Carlo Tree Search with an intrinsic reward mechanism to systematically explore diverse proof paths in the Lean 4 proof assistant. For information about other proof search algorithms in the system, see [Sampling Algorithm](#3.1) and [Few-Shot Sampling](#3.2).

## Algorithm Overview
As described in the repository documentation, RMaxTS is "a variant of Monte-Carlo tree search that employs an intrinsic-reward-driven exploration strategy to generate diverse proof paths." This approach represents a significant advancement over the single-pass whole-proof generation method used in previous systems by enabling more systematic exploration of possible proof strategies guided by feedback from the Lean 4 proof assistant.

The algorithm is implemented in the repository's prover module as imported in [configs/RMaxTS.py:2]():
```python
from prover.algorithms import RMaxTS
```

## System Integration

```mermaid
graph TD
    subgraph "DeepSeek-Prover-V1.5 System"
        LM["Language Models"]
        PS["Proof Search Algorithms"]
        LA["Lean4Interface"]
        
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
        
        LM --- PS
        PS --- LA
    end
    
    Theorems["Mathematical Theorems\n(from miniF2F/ProofNet)"] --> PS
    LA --> Lean["Lean 4 Proof Assistant"]
```

Sources: [README.md:52-83]()

## Search Process

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant RMaxTS as "RMaxTS Algorithm"
    participant LM as "Language Model (RL)"
    participant Lean as "Lean4Verifier"
    
    Config->>RMaxTS: Initialize with parameters
    
    loop For each theorem
        RMaxTS->>LM: Request proof candidates
        LM-->>RMaxTS: Return multiple candidates
        
        loop Exploration (sample_num iterations)
            RMaxTS->>Lean: Verify proof attempt
            Lean-->>RMaxTS: Provide verification feedback
            RMaxTS->>RMaxTS: Calculate intrinsic rewards
            RMaxTS->>RMaxTS: Update search tree
            RMaxTS->>LM: Request refined proof
            LM-->>RMaxTS: Generate refined proof
        end
        
        alt Successful Proof Found
            RMaxTS-->>Config: Return valid proof
        else Maximum Iterations Reached
            RMaxTS-->>Config: Report failure
        end
    end
```

Sources: [README.md:57-61](), [configs/RMaxTS.py:26-35]()

## Configuration
The RMaxTS algorithm is configured in [configs/RMaxTS.py](), which defines the parameters for the search process:

```mermaid
classDiagram
    class RMaxTSConfig {
        algorithm: RMaxTS
        gamma: 0.99
        sample_num: 6400
        concurrent_num: 32
        tactic_state_comment: True
        ckpt_interval: 128
        log_interval: 32
    }
```

Sources: [configs/RMaxTS.py:26-35]()

### Parameter Descriptions

| Parameter | Value | Description |
|-----------|-------|-------------|
| gamma | 0.99 | Discount factor for future rewards in the reinforcement learning component |
| sample_num | 6400 | Number of samples/proof attempts to generate during search |
| concurrent_num | 32 | Number of concurrent operations for parallelized search |
| tactic_state_comment | True | Whether to include tactic state comments in the proof |
| ckpt_interval | 128 | Interval for saving checkpoints during search |
| log_interval | 32 | Interval for logging information during search |
| n_search_procs | 256 | Number of search processes to run in parallel |

Sources: [configs/RMaxTS.py:26-35](), [configs/RMaxTS.py:26]()

### System and Model Configuration
RMaxTS operates within a broader system configuration that includes:

```mermaid
classDiagram
    class SystemConfig {
        n_search_procs: 256
        batch_size: 512
        data_path: "datasets/minif2f.jsonl"
        data_split: "test"
        data_repeat: 16
    }
    
    class ModelConfig {
        model_path: "deepseek-ai/DeepSeek-Prover-V1.5-RL"
        mode: "cot"
        temperature: 1
        max_tokens: 2048
        top_p: 0.95
    }
    
    class LeanConfig {
        lean_max_concurrent_requests: 64
        lean_memory_limit: 10
        lean_timeout: 300
    }
```

Sources: [configs/RMaxTS.py:5-23](), [configs/RMaxTS.py:10-13](), [configs/RMaxTS.py:16-23]()

## Performance Results
When combined with the DeepSeek-Prover-V1.5-RL model, RMaxTS achieves state-of-the-art results on mathematical theorem proving benchmarks:

| Approach | miniF2F Test | ProofNet |
|----------|--------------|----------|
| ReProver | 26.5% | 13.8% |
| GPT-f | 36.6% | - |
| Hypertree Proof Search | 41.0% | - |
| InternLM2-StepProver | 54.5% | 18.1% |
| DeepSeek-Prover-V1 | 50.0% | - |
| DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| DeepSeek-Prover-V1.5-RL + RMaxTS | **63.5%** | **25.3%** |

Sources: [README.md:70-82]()

## Technical Details

The RMaxTS algorithm enhances traditional Monte-Carlo Tree Search by incorporating intrinsic rewards to guide exploration. Unlike standard proof generation approaches that produce a single complete proof, RMaxTS:

1. Generates multiple proof candidates using the language model
2. Systematically explores these candidates to find viable proof paths
3. Leverages feedback from the Lean 4 proof assistant to calculate intrinsic rewards
4. Uses these rewards to guide further exploration toward promising paths
5. Dynamically refines proof attempts based on verification results

The discount factor (gamma=0.99) ensures that the algorithm properly balances immediate rewards with long-term potential, allowing it to effectively navigate complex proof spaces.

Sources: [README.md:57-61](), [configs/RMaxTS.py:28]()

## Usage
To run the RMaxTS algorithm with the configured parameters, use the following command:

```sh
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Results can be summarized using:

```sh
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:138-145]()

## Comparison with Other Approaches
The RMaxTS algorithm represents a significant improvement over basic sampling approaches for theorem proving. While basic sampling (see [Sampling Algorithm](#3.1)) generates multiple independent proof attempts, RMaxTS leverages information gained from previous attempts to guide the search process, leading to more efficient exploration of the proof space.

The performance results demonstrate that this approach is particularly effective when combined with reinforcement learning. The DeepSeek-Prover-V1.5-RL model trained with reinforcement learning from proof assistant feedback (RLPAF) provides a strong foundation, but its capabilities are further enhanced by the systematic exploration strategy of RMaxTS.

Sources: [README.md:61-65](), [README.md:70-82]()

---

