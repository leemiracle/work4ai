<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 6 Launch Scripts · fetched 2026-11-13 -->

# Launch Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/launch_llama_instruct_kto.sh](scripts/launch_llama_instruct_kto.sh)
- [scripts/launch_llama_kto.sh](scripts/launch_llama_kto.sh)
- [scripts/launch_multinode_batch.sh](scripts/launch_multinode_batch.sh)
- [scripts/launch_multinode_interactive.sh](scripts/launch_multinode_interactive.sh)
- [scripts/launch_singlenode_batch.sh](scripts/launch_singlenode_batch.sh)

</details>



This page documents the various launch scripts and methods for running training jobs in the HALOs framework. It covers how to use both command-line launches with `accelerate` and batch job scripts for both single-node and multi-node training scenarios.

For information about the training framework itself, see [Training Framework](#3).

## Overview of Launching Methods

HALOs provides multiple ways to launch training jobs, depending on your environment and requirements:

1. **Direct command-line launching** - Using `accelerate launch` directly with configuration parameters
2. **Batch job scripts** - SLURM scripts for launching jobs in batch environments
3. **Interactive job scripts** - Scripts for launching jobs in interactive SLURM sessions

### Launch Process Diagram

```mermaid
flowchart TD
    A["User Input"] --> B["Environment Setup"]
    B --> C["Configuration Loading"]
    C --> D["Model Initialization"]
    D --> E["Data Loading"]
    E --> F["Training"]
    F --> G["Evaluation"]
    G --> H["Model Saving"]
    
    subgraph "Environment Setup"
        B1["Set Environment Variables"]
        B2["Configure Distributed Training"]
        B3["Set up Accelerator"]
    end
    
    subgraph "Configuration Loading"
        C1["Load Hydra Configs"]
        C2["Process Command-line Overrides"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
    C --> C1
    C1 --> C2
```

Sources: [README.md:78-97](), [scripts/launch_llama_kto.sh:17-51]()

## Direct Command-line Launching

The simplest way to launch a training job is directly from the command line using `accelerate launch`. This approach is suitable for local machines or when you have direct access to compute resources.

### Basic Command Structure

```
accelerate launch \
   --config_file accelerate_config/fsdp_8gpu.yaml \  # Accelerate config
   --main_process_port 29500 \                      # Port for GPU communication
   launch.py \                                      # Main launch script
   loss=kto \                                       # Loss function (from config/loss/)
   model=llama \                                    # Model type (from config/model/)
   datasets=[ultrabin] \                            # Dataset name(s)
   exp_name=my_experiment \                         # Experiment name
   ++cache_dir=/path/to/models \                    # Cache directory
   ++model.name_or_path=model_name_or_path \        # Base model
   ++<additional parameters> \                      # Other parameters
```

### Key Components of Launch Command

| Component | Description | Example Values |
|-----------|-------------|---------------|
| `--config_file` | Accelerate configuration file | `fsdp_8gpu.yaml`, `fsdp_4gpu.yaml` |
| `loss` | Loss function to use | `kto`, `dpo`, `sft`, `simpo` |
| `model` | Model architecture | `llama`, `qwen` |
| `datasets` | List of datasets to use | `[ultrabin]`, `[ultrabin,examples/binary_feedback.json]` |
| `exp_name` | Experiment name (used for saving) | `llama3-8b_sft_kto` |
| `++cache_dir` | Directory for model cache | `/data/models` |
| `++model.name_or_path` | HF model path | `meta-llama/Meta-Llama-3-8B` |
| `++model.load_from` | Path to existing model | `/data/models/llama3-8b_sft/FINAL/` |
| `++lr` | Learning rate | `5e-6` |

Sources: [README.md:15-22](), [README.md:78-97]()

## Components of the Launch Process

```mermaid
graph LR
    A["launch.py"] --> B["Configuration"]
    A --> C["Models"]
    A --> D["Data Loaders"]
    A --> E["Trainers"]
    
    B --> B1["Hydra Config"]
    B --> B2["Loss Config"]
    B --> B3["Model Config"]
    
    C --> C1["Policy Model"]
    C --> C2["Reference Model"]
    
    D --> D1["Train Iterator"]
    D --> D2["Eval Iterator"]
    
    E --> E1["BasicTrainer"]
    E1 --> E2["Specific Trainer \n(DPO, KTO, etc.)"]
```

Sources: [README.md:15-22](), [README.md:78-97]()

## Batch Job Scripts

For cluster environments using SLURM, HALOs provides several batch job scripts to facilitate training. These scripts handle all the necessary environment setup for distributed training.

### Single-Node Batch Jobs

For running jobs on a single node with multiple GPUs, use scripts like `launch_llama_kto.sh` or `launch_singlenode_batch.sh`.

```mermaid
flowchart TD
    A["SLURM Submission"] --> B["Environment Setup"]
    B --> C["Port Selection"]
    C --> D["Accelerate Launch"]
    D --> E["Training"]
    E --> F["Evaluation"]
    F --> G["Sample Generation"]
    
    subgraph "Environment Setup"
        B1["Load Modules"]
        B2["Activate Conda"]
        B3["Set MASTER_ADDR/PORT"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
```

Example usage:
```bash
sbatch scripts/launch_llama_kto.sh 0.1 5e-6  # Args: beta value, learning rate
```

Sources: [scripts/launch_llama_kto.sh:1-80](), [scripts/launch_singlenode_batch.sh:1-82]()

### Multi-Node Batch Jobs

For running jobs across multiple nodes, use `launch_multinode_batch.sh`. This script handles the additional complexity of coordinating training across multiple machines.

```mermaid
flowchart TD
    A["SLURM Multi-node Allocation"] --> B["Per-node Initialization"]
    B --> C["Master Node Detection"]
    C --> D["Port Selection"]
    D --> E["Distributed Training Setup"]
    E --> F["Accelerate Launch with FSDP"]
    
    subgraph "Per-node Setup (for each node)"
        B1["Get Machine Rank"] 
        B2["Set Environment Variables"]
        B3["Configure Node-specific Parameters"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
```

Key differences for multi-node jobs:
- Uses different accelerate configurations (`fsdp_2x2gpu.yaml` for 2 nodes with 2 GPUs each)
- Sets `--machine_rank` based on SLURM process ID
- Sets `--main_process_ip` to master node address
- Requires coordination between nodes via shared variables

Sources: [scripts/launch_multinode_batch.sh:1-68](), [scripts/launch_multinode_interactive.sh:1-49]()

## Interactive Job Scripts

For interactive sessions, HALOs provides `launch_multinode_interactive.sh` which can be used after allocating resources with `salloc`.

Example usage:
```bash
# First, allocate resources
salloc --nodes=2 -c 8 --mem=40G --time=23:55:00 --gres=gpu:4 --partition=your_partition

# Then run the interactive launch script
. scripts/launch_multinode_interactive.sh
```

This is particularly useful for debugging or when you need to monitor the training process more closely.

Sources: [scripts/launch_multinode_interactive.sh:1-49]()

## Common Parameters and Customization

The scripts allow customization through command-line arguments and by editing the scripts directly. Common parameters that you might want to modify include:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `loss` | Loss function (kto, dpo, simpo, etc.) | Command line |
| `model` | Model architecture (llama, qwen, etc.) | Command line |
| `datasets` | Training datasets | Command line |
| `exp_name` | Experiment name | Command line |
| `++lr` | Learning rate | Command line |
| `++loss.beta` | Beta parameter for losses | Command line |
| `++model.batch_size` | Training batch size | Command line |
| `++model.gradient_accumulation_steps` | Gradient accumulation steps | Command line |
| `++model.eval_batch_size` | Evaluation batch size | Command line |
| `++cache_dir` | Model cache directory | Command line |
| `--gres` | GPU resources | SLURM header |
| `--nodes` | Number of nodes | SLURM header |
| `--mem` | Memory allocation | SLURM header |
| `--time` | Time limit | SLURM header |
| `--partition` | SLURM partition | SLURM header |

Sources: [scripts/launch_llama_kto.sh:56-79](), [scripts/launch_multinode_batch.sh:54-67](), [scripts/launch_singlenode_batch.sh:55-78]()

## Launch Script Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant S as SLURM
    participant L as "launch.py"
    participant A as "Accelerate"
    participant T as "Trainer"
    participant E as "Evaluator"
    
    U->>S: Submit job (sbatch)
    S->>S: Allocate resources
    S->>+L: Execute launch script
    L->>L: Setup environment
    L->>A: Initialize distributed setup
    A->>+T: Start training
    T->>T: Train for n steps
    T->>-A: Complete training
    A->>E: Run evaluation
    E->>L: Return metrics
    L->>L: Save model
    L->>-S: Complete job
    S->>U: Return results
```

Sources: [scripts/launch_llama_kto.sh:56-79](), [scripts/launch_multinode_batch.sh:54-67]()

## Evaluation and Post-Training Steps

Most launch scripts include post-training evaluation and sample generation. These steps typically include:

1. Running `lm_eval` on standard benchmarks
2. Generating samples with `train.sample`
3. Optional: creating feedback datasets for further training

```bash
# Typical evaluation pattern in launch scripts
lm_eval --model hf \
  --model_args pretrained=$CKPT,tokenizer=$CKPT,parallelize=True \
  --tasks arc_easy,arc_challenge,winogrande,bbh_cot_fewshot,gsm8k_cot \
  --batch_size 4

# Sample generation
python -m train.sample $CKPT --gpu_count 2 --output_file outputs/samples.json
```

Sources: [scripts/launch_llama_kto.sh:74-79](), [scripts/launch_singlenode_batch.sh:73-78]()

## Launch Script Development

When developing your own launch script, consider the following template structure:

1. SLURM headers for resource allocation
2. Environment setup functions
3. Port selection logic for distributed training
4. Main training command with appropriate parameters
5. Evaluation commands

The most important functions to include are:
- `init_env()`: Sets up the environment (modules, conda, variables)
- `find_free_port()`: Finds an available port for communication

Sources: [scripts/launch_llama_kto.sh:17-51](), [scripts/launch_multinode_batch.sh:14-51]()

## Troubleshooting

Common issues when launching jobs include:

1. **Port conflicts**: If you get socket timeout errors, ensure your port is not in use by another job.
2. **wandb errors**: If you see errors about wandb, make sure to run `wandb login` and optionally `wandb offline` if your machines are not connected to the Internet.
3. **GPU memory errors**: Adjust batch size, gradient accumulation steps, or use LoRA training.
4. **Communication errors in multi-node jobs**: Ensure all nodes can communicate with each other and the master node is correctly identified.

Sources: [README.md:126-130](), [README.md:154-155]()

---

