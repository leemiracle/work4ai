<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepSeek-Prover-V1.5 · page 5 Usage Guide · fetched 2026-11-22 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions for using the DeepSeek-Prover-V1.5 system to generate and verify mathematical proofs in Lean 4. It covers how to run proof search experiments with different algorithms, configure parameters, and evaluate results. For installation and setup information, see [Installation and Setup](#1.1). For detailed explanations of the underlying algorithms, see [Proof Search Algorithms](#2.2).

## 1. Basic Workflow

DeepSeek-Prover-V1.5 follows a general workflow for theorem proving:

```mermaid
flowchart TD
    A["Problem Selection"] --> B["Model & Algorithm Selection"]
    B --> C["Configuration Setup"]
    C --> D["Proof Generation"]
    D --> E["Lean 4 Verification"]
    E --> F["Results Analysis"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:134-145]()

## 2. Quick Start Examples

### 2.1 Using Transformers Library for Single Proof Generation

For a quick test, you can use Hugging Face's Transformers library to generate proofs for individual problems:

```python
# Example using Transformers (as shown in quick_start.py)
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
model_name = "deepseek-ai/DeepSeek-Prover-V1.5-RL"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16, device_map="auto")

# Generate a proof
problem = "..."  # Your problem statement in Lean 4 syntax
inputs = tokenizer(problem, return_tensors="pt").to(model.device)
output = model.generate(**inputs, max_new_tokens=2048, temperature=0.7)
proof = tokenizer.decode(output[0], skip_special_tokens=True)

# Verify with Lean 4
```

Sources: [README.md:135-136]()

### 2.2 Running Proof Search with RMaxTS

To run a complete proof search experiment using the RMaxTS algorithm:

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

You can specify which GPUs to use:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

To summarize the results after completion:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:138-145]()

## 3. Available Models and Algorithms

DeepSeek-Prover-V1.5 offers three model variants and multiple algorithms for proof search:

```mermaid
graph TD
    subgraph "Models"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Search Algorithms"
        RMaxTS["RMaxTS Algorithm"]
        Sampling["Basic Sampling"]
        FewShot["Few-shot Sampling"]
    end
    
    subgraph "Configurations"
        RMaxTSConfig["configs/RMaxTS.py"]
        SamplingConfig["configs/sampling.py"]
        FewShotConfig["configs/sampling_few_shot.py"]
    end
    
    RMaxTSConfig -->|configures| RMaxTS
    SamplingConfig -->|configures| Sampling
    FewShotConfig -->|configures| FewShot
    
    RL -.->|best with| RMaxTS
    SFT -.->|works with| RMaxTS
    SFT -.->|works with| Sampling
    Base -.->|works with| FewShot
```

Sources: [README.md:87-97](), [README.md:138-145]()

### 3.1 Model Selection Guide

| Model | Description | Best Use Case |
|-------|-------------|---------------|
| DeepSeek-Prover-V1.5-Base | Base model pre-trained on DeepSeekMath-Base | General mathematical reasoning, few-shot learning |
| DeepSeek-Prover-V1.5-SFT | Supervised fine-tuned model | Improved theorem proving capabilities |
| DeepSeek-Prover-V1.5-RL | Reinforcement learning from proof assistant feedback | Highest performance, especially with RMaxTS |

Sources: [README.md:61-63](), [README.md:87-97]()

### 3.2 Algorithm Selection Guide

| Algorithm | Configuration File | Description | Best Use With |
|-----------|-------------------|-------------|---------------|
| RMaxTS | configs/RMaxTS.py | Monte-Carlo tree search with intrinsic rewards | DeepSeek-Prover-V1.5-RL |
| Basic Sampling | configs/sampling.py | Simple sampling strategy | Any model variant |
| Few-shot Sampling | configs/sampling_few_shot.py | Sampling with example proofs as guidance | DeepSeek-Prover-V1.5-Base |

Sources: [README.md:138-145]()

## 4. Running Experiments

### 4.1 Configuring Experiments

DeepSeek-Prover-V1.5 uses Python configuration files to set up experiments. The main configuration files are:

- `configs/RMaxTS.py` - For RMaxTS algorithm
- `configs/sampling.py` - For basic sampling
- `configs/sampling_few_shot.py` - For few-shot sampling

```mermaid
sequenceDiagram
    participant User
    participant Config as "Configuration File"
    participant Launcher as "prover.launch"
    participant ProofSearch as "Proof Search"
    participant LeanVerifier as "Lean 4 Verifier"
    participant Results as "Results Log"
    
    User->>Config: Edit parameters
    User->>Launcher: Run with config
    Launcher->>ProofSearch: Initialize
    
    loop For each theorem
        ProofSearch->>ProofSearch: Generate candidates
        ProofSearch->>LeanVerifier: Verify proof attempts
        LeanVerifier-->>ProofSearch: Feedback
        ProofSearch->>Results: Log results
    end
    
    User->>Results: Run summarize script
    Results-->>User: Summary statistics
```

Sources: [README.md:138-145]()

### 4.2 Key Configuration Parameters

The following table shows important parameters that can be configured for proof search experiments:

| Parameter | Description | Default | Location |
|-----------|-------------|---------|----------|
| `algorithm` | The proof search algorithm to use | - | All config files |
| `model_path` | Path to the DeepSeek-Prover model | - | All config files |
| `dataset_path` | Path to the problem dataset | - | All config files |
| `sample_num` | Number of samples to generate | 6400 (RMaxTS), 128 (Sampling) | Algorithm-specific |
| `concurrent_num` | Number of concurrent proof attempts | 32 (RMaxTS) | RMaxTS config |
| `gamma` | Discount factor for rewards | 0.99 | RMaxTS config |
| `temperature` | Sampling temperature | 1.0 | All config files |
| `max_tokens` | Maximum tokens per generation | 2048 | All config files |
| `lean_timeout` | Timeout for Lean verification (seconds) | 300 | All config files |
| `n_search_procs` | Number of search processes | 256 (RMaxTS), 64 (Sampling) | All config files |
| `few_shot_num` | Number of examples for few-shot learning | 3 | Few-shot config |

Sources: [README.md:138-145]()

## 5. Using Different Proof Search Algorithms

### 5.1 RMaxTS Algorithm

RMaxTS is a variant of Monte-Carlo Tree Search that employs an intrinsic reward-driven exploration strategy. It's the most powerful algorithm for proof generation, especially when paired with the DeepSeek-Prover-V1.5-RL model.

To run an experiment with RMaxTS:

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Key RMaxTS-specific parameters:
- `gamma`: Discount factor for future rewards (default: 0.99)
- `sample_num`: Number of proof samples to generate (default: 6400)
- `concurrent_num`: Number of proof attempts to run concurrently (default: 32)
- `tactic_state_comment`: Whether to include tactic state comments (default: True)

Sources: [README.md:61-63](), [README.md:138-145]()

### 5.2 Basic Sampling

Basic sampling is a simpler approach that generates multiple proof candidates and verifies them using Lean 4.

To run an experiment with basic sampling:

```bash
python -m prover.launch --config=configs/sampling.py --log_dir=logs/sampling_results
```

Key sampling-specific parameters:
- `sample_num`: Number of proof samples to generate (default: 128)
- `log_interval`: Interval for logging progress (default: 32)

Sources: [README.md:138-145]()

### 5.3 Few-Shot Sampling

Few-shot sampling uses example proofs to guide the model in generating new proofs. It's particularly useful with the Base model.

To run an experiment with few-shot sampling:

```bash
python -m prover.launch --config=configs/sampling_few_shot.py --log_dir=logs/few_shot_results
```

Key few-shot-specific parameters:
- `few_shot_dataset`: Path to the dataset containing example proofs
- `few_shot_num`: Number of examples to include (default: 3)

Sources: [README.md:138-145]()

## 6. Working with Datasets

DeepSeek-Prover-V1.5 is evaluated on two main datasets:

1. **miniF2F**: High school level mathematical problems
2. **ProofNet**: Undergraduate level mathematical problems

```mermaid
graph LR
    subgraph "Dataset Files"
        MiniF2F["datasets/minif2f.jsonl"]
        ProofNet["datasets/proofnet.jsonl"]
        FewShotData["datasets/minif2f_valid_few_shot.jsonl"]
    end
    
    subgraph "Configuration"
        Config["Config Files"]
    end
    
    subgraph "Execution"
        Launcher["prover.launch"]
    end
    
    MiniF2F -->|"dataset_path parameter"| Config
    ProofNet -->|"dataset_path parameter"| Config
    FewShotData -->|"few_shot_dataset parameter"| Config
    
    Config --> Launcher
```

Sources: [README.md:68-83]()

## 7. Evaluating Results

After running experiments, you can analyze the results using the summarize script:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

This will provide statistics on proof success rates, including:
- Overall success rate
- Per-problem results
- Execution time statistics

For more detailed analysis, you can examine the individual proof logs in the specified log directory.

Sources: [README.md:143-145]()

## 8. Troubleshooting

Common issues and solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Out of memory errors | Too large `sample_num` or `concurrent_num` | Reduce these parameters or use more GPUs |
| Lean verification timeouts | Complex proofs or insufficient timeout | Increase `lean_timeout` parameter |
| Poor performance with Base model | Base model requires guidance | Try using few-shot sampling instead |
| Script hangs | Too many concurrent Lean processes | Adjust `lean_max_concurrent_requests` and `n_search_procs` |

Sources: [README.md:100-132]()

## 9. Performance Considerations

When running proof search experiments, consider the following performance tips:

1. **GPU Memory**: RMaxTS requires more GPU memory than basic sampling due to the higher number of samples.
2. **CPU Resources**: Lean verification is CPU-intensive; ensure you have sufficient CPU cores available.
3. **Parallelism**: Adjust `n_search_procs` and `concurrent_num` based on your hardware capabilities.
4. **Model Selection**: RL models perform best but require more resources; Base models can be faster but less accurate.

Sources: [README.md:68-83]()

---

