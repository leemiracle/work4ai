<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 10 Environment Setup · fetched 2026-11-13 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



This document provides comprehensive instructions for setting up the environment required to run HALOs (Human-centered Alignment Loss Optimization). It covers installation of dependencies, configuration of development tools, and preparation of the runtime environment for training and evaluation workflows.

For information about launching training jobs after setup, see [Launch Scripts](#6).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

- **CUDA-compatible GPU(s)**: The framework is optimized for multi-GPU training
- **CUDA 12.1**: Required for compatibility with PyTorch 2.4.0
- **Sufficient disk space**: At least 50GB for models, datasets, and checkpoints
- **Adequate RAM**: 16GB minimum, 32GB or more recommended
- **Operating System**: Linux (tested on Ubuntu 20.04+)

Sources: [install.sh:10-11](), [README.md:14-23]()

## Installation Process

The installation process consists of creating a conda environment, installing PyTorch and related packages, and setting up evaluation tools.

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Create conda environment"]
    B --> C["Install PyTorch with CUDA"]
    C --> D["Install core dependencies"]
    D --> E["Install evaluation tools"]
    E --> F["Download task data"]
    
    subgraph "Core Dependencies"
        D1["flash-attn"] 
        D2["transformers"]
        D3["peft"]
        D4["datasets"]
        D5["accelerate"]
        D6["vllm"]
        D7["utility packages"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> D6
    D --> D7
```

### Using the Install Script

The simplest way to set up the environment is to use the provided installation script:

```bash
./install.sh
```

This script performs the following actions:
1. Creates a conda environment named `halos` with Python 3.10.14
2. Installs PyTorch 2.4.0 with CUDA 12.1 support
3. Installs all required packages with specific versions for compatibility
4. Clones and installs the LM Evaluation Harness for benchmarking
5. Downloads necessary tasks for offline evaluation

Sources: [install.sh:1-31]()

### Manual Installation Steps

If you prefer to perform the installation manually or need to customize certain aspects, follow these steps:

1. **Create and activate a conda environment**:
   ```bash
   conda create --name halos python=3.10.14
   conda activate halos
   ```

2. **Install PyTorch with CUDA support**:
   ```bash
   conda install pip
   pip install packaging ninja
   conda install pytorch=2.4.0 pytorch-cuda=12.1 -c pytorch -c nvidia
   ```

3. **Install core dependencies**:
   ```bash
   pip install flash-attn==2.6.3 --no-build-isolation
   pip install transformers==4.46.2
   pip install peft==0.12.0
   pip install datasets==2.20.0
   pip install accelerate==0.33.0
   pip install vllm==0.6.3.post1
   pip install alpaca-eval immutabledict langdetect wandb omegaconf openai hydra-core==1.3.2
   ```

4. **Set up evaluation tools**:
   ```bash
   git clone --depth 1 https://github.com/EleutherAI/lm-evaluation-harness
   cd lm-evaluation-harness
   pip install -e .
   ```

5. **Download task data for offline evaluation** (optional but recommended):
   ```python
   from lm_eval import tasks
   task_names = ["winogrande", "mmlu", "gsm8k_cot", "bbh_cot_fewshot", "arc_easy", "arc_challenge", "hellaswag", "ifeval"]
   task_dict = tasks.get_task_dict(task_names)
   
   from datasets import load_dataset
   load_dataset("tatsu-lab/alpaca_eval", "alpaca_eval")
   ```

Sources: [install.sh:3-31]()

## Configuration Setup

After installing the dependencies, you need to configure several components to enable proper functioning of the HALOs framework.

```mermaid
flowchart TD
    A["Configuration Setup"] --> B["Weights & Biases"]
    A --> C["Accelerate"]
    A --> D["Directory Structure"]
    
    B --> B1["wandb login"]
    B --> B2["wandb offline (optional)"]
    
    C --> C1["Choose configuration file"]
    C --> C2["Setup port for GPU communication"]
    C1 --> C3["FSDP for single node"]
    C1 --> C4["FSDP for multi-node"]
    
    D --> D1["Model cache directory"]
    D --> D2["Checkpoint directory"]
    D --> D3["Outputs directory"]
```

### Weights & Biases Setup

HALOs uses Weights & Biases (wandb) for experiment tracking:

1. **Login to wandb**:
   ```bash
   wandb login
   ```

2. **Configure offline mode** (if your GPUs don't have internet access):
   ```bash
   wandb offline
   ```

Failing to set up wandb properly can cause training failures, especially in multi-GPU scenarios where process 0 waits for wandb setup while other processes time out.

Sources: [README.md:154-156]()

### Accelerate Configuration

HALOs uses HuggingFace Accelerate for distributed training. Configuration files are provided for different scenarios:

1. **Single-node Multi-GPU Training**:
   - Use `accelerate_config/fsdp_8gpu.yaml` for 8 GPU setups
   - Customize the config file based on your GPU count

2. **Multi-node Training**:
   - Use configs from `accelerate_config` as templates for multi-node setups
   - Reference `scripts/launch_multinode_batch.sh` and `scripts/launch_multinode_interactive.sh` for examples

3. **Communication Port**:
   - Specify a port for GPU communication using `--main_process_port` (e.g., 29500)

Sources: [README.md:14-23](), [README.md:128-130]()

### Directory Structure

Set up the following directory structure for the HALOs framework:

1. **Cache Directory**:
   - Define a directory for model caching with `++cache_dir=/path/to/models`
   - This directory will store downloaded models and saved checkpoints

2. **Outputs Directory**:
   - The repository automatically creates an `outputs/` directory for generated samples
   - Ensure you have sufficient disk space for this directory

3. **Experiment Organization**:
   - Models are saved to `$cache_dir/$exp_name/FINAL/`
   - Intermediate checkpoints (if enabled) are saved to `$cache_dir/$exp_name/`

Sources: [README.md:14-23](), [README.md:132-135]()

## Package Relationship Diagram

The following diagram illustrates how the installed packages relate to different components of the HALOs framework:

```mermaid
graph TD
    subgraph "HALOs Framework"
        L["launch.py"]
        T["trainers.py"]
        D["dataloaders.py"]
        M["models.py"] 
    end
    
    subgraph "Installed Packages"
        P1["transformers"]
        P2["peft"]
        P3["datasets"]
        P4["accelerate"]
        P5["flash-attn"]
        P6["vllm"]
        P7["wandb"]
        P8["hydra-core"]
        P9["lm-eval"]
    end
    
    P1 --> M
    P2 --> M
    P3 --> D
    P4 --> L
    P4 --> T
    P5 --> M
    P6 --> T
    P7 --> L
    P8 --> L
    P9 -.-> "Evaluation"
    
    subgraph "Configuration"
        C1["accelerate_config/*.yaml"]
        C2["config/model/*.yaml"]
        C3["config/loss/*.yaml"]
    end
    
    C1 --> P4
    C2 --> M
    C3 --> T
```

## Troubleshooting Common Issues

### Socket Timeout in Multi-GPU Setup

**Issue**: Error message like `torch.distributed.DistBackendError: [1] is setting up NCCL communicator and retrieving ncclUniqueId from [0] via c10d key-value store by key '0', but store->get('0') got error: Socket Timeout`

**Solution**: This occurs when wandb is not properly configured. Ensure you run:
```bash
wandb login
# If GPUs don't have internet access
wandb offline
```

Sources: [README.md:154-156]()

### Memory Issues During Training

**Issue**: Out of memory errors during training, especially with larger models

**Solutions**:
1. Use LoRA training by setting `++model.use_peft=true`
2. Cache reference model logprobs with `++cache_reference_logprobs=true`
3. Adjust batch size or gradient accumulation steps
4. Use lower precision (e.g., bf16 instead of fp32)

Sources: [README.md:141-151]()

### Flash Attention Support

**Issue**: Not using optimized attention implementation

**Solution**: Enable Flash Attention 2 by adding the following to your command:
```bash
++model.attn_implementation=flash_attention_2
```

Sources: [README.md:145-147]()

## Verifying Installation

To verify that your installation is working correctly:

1. **Check CUDA availability**:
   ```python
   import torch
   print(f"CUDA available: {torch.cuda.is_available()}")
   print(f"CUDA device count: {torch.cuda.device_count()}")
   ```

2. **Verify accelerate configuration**:
   ```bash
   accelerate env
   ```

3. **Test a simple training job**:
   ```bash
   accelerate launch --config_file accelerate_config/fsdp_8gpu.yaml --main_process_port 29500 launch.py loss=sft model=llama datasets=[ultrabin] exp_name=test_run ++model.name_or_path=meta-llama/Meta-Llama-3-8B
   ```

This minimal test run will verify that all components are working together correctly.

Sources: [README.md:14-23]()

## Next Steps

After successfully setting up the environment:

- Follow the [Launch Scripts](#6) documentation to learn how to run different training scenarios
- Explore creating custom datasets and trainers as described in the [Data Management](#4) section
- See [Sampling and Evaluation](#7) for instructions on evaluating your trained models

Sources: [README.md:25-40](), [README.md:98-113]()

---

