<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/oat · page 6 Running Experiments · fetched 2026-11-13 -->

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/pythia_oat.sh](benchmark/pythia_oat.sh)
- [k8s/README.md](k8s/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a practical guide to running experiments with OAT. It covers the basic experiment launch workflow, command-line interface, deployment configurations, and common usage patterns. For detailed example scripts, see [Example Training Scripts](#6.1). For debugging techniques, see [Dry Run and Debugging](#6.2). For evaluation and monitoring, see [Evaluation and Monitoring](#6.3).

## Basic Experiment Launch

All OAT experiments are launched through the main entry point `oat.experiment.main`. The basic command structure is:

```bash
python -m oat.experiment.main \
    --gpus <num_gpus> \
    --algo <algorithm> \
    --pretrain <model_path> \
    --prompt-data <dataset_path> \
    [additional arguments...]
```

**Experiment Execution Flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI Arguments"
    participant OATArgs as "OATArgs"
    participant get_program as "get_program()"
    participant Launchpad as "Launchpad"
    participant Actor as "Actor Nodes"
    participant Learner as "Learner Nodes"
    participant WandB as "WandB Logging"
    
    CLI->>OATArgs: "Parse arguments"
    OATArgs->>OATArgs: "default_args_validation()"
    OATArgs->>get_program: "Create topology"
    get_program->>Launchpad: "lp.Program()"
    
    get_program->>Actor: "Create actor nodes"
    get_program->>Learner: "Create learner nodes"
    
    Launchpad->>Actor: "Launch processes"
    Launchpad->>Learner: "Launch processes"
    
    loop "Training Loop"
        Learner->>Actor: "collect_feedback()"
        Actor->>Learner: "Return data"
        Learner->>Learner: "learn()"
        Learner->>Actor: "sync_params()"
        Learner->>WandB: "Log metrics"
    end
    
    Learner->>Learner: "save_model()"
```

Sources:
- [oat/experiment/main.py]()
- [oat/args.py]()
- [oat/experiment/interface.py]()

## Common Usage Patterns

### Quick Start: 2-GPU Online DPO

Minimal setup for testing with 2 GPUs using collocated mode:

```bash
python -m oat.experiment.main \
    --gpus 2 \
    --collocate \
    --dap-algo DPO \
    --beta 0.1 \
    --preference-oracle pairrm \
    --pretrain trl-lib/pythia-1b-deduped-tldr-sft \
    --prompt-data lkevinzc/tldr-with-sft-reference \
    --max-train 5000 \
    --use-wb
```

Sources:
- [README.md:52-59]()

### Math Reasoning with Dr.GRPO

Single-file implementation for R1-Zero-like training:

```bash
python -m oat.experiment.run_math_rl \
    --gpus 8 \
    --collocate \
    --rl-algo DRGRPO \
    --pretrain Qwen/Qwen2.5-Math-1.5B-Instruct \
    --prompt-data lighteval/MATH \
    --use-wb
```

Sources:
- [README.md:54]()
- [oat/experiment/run_math_rl.py]()

### Multi-Turn SFT

Training on conversational data:

```bash
python -m oat.experiment.main \
    --gpus 4 \
    --sft-algo SFT \
    --pretrain meta-llama/Llama-3.1-8B-Instruct \
    --prompt-data HuggingFaceH4/ultrachat_200k \
    --apply-chat-template \
    --max-train 10000
```

Sources:
- [README.md:56]()

### Offline Training Mode

For offline training on pre-collected data, set `--sync-params-every` to a large value:

```bash
python -m oat.experiment.main \
    --gpus 8 \
    --dap-algo DPO \
    --sync-params-every 999999 \
    --pretrain <model> \
    --prompt-data <dataset> \
    --max-train 50000
```

This prevents parameter synchronization between actor and learner, effectively converting online training to offline mode.

Sources:
- [README.md:28]()

## Command-Line Interface

### Core Configuration Groups

OAT uses `OATArgs` as the central configuration class. Arguments are organized into several logical groups:

| Argument Group | Key Parameters | Description |
|----------------|----------------|-------------|
| **Resources** | `--gpus`, `--collocate`, `--num-nodes` | GPU allocation and process distribution |
| **Algorithm** | `--dap-algo`, `--rl-algo`, `--sft-algo` | Algorithm selection (DPO, PPO, SFT, etc.) |
| **Model** | `--pretrain`, `--lora-rank`, `--ref-offload` | Model paths and configurations |
| **Data** | `--prompt-data`, `--input-key`, `--max-train` | Dataset configuration |
| **Training** | `--train-batch-size`, `--lr`, `--max-epochs` | Training hyperparameters |
| **Oracle** | `--preference-oracle`, `--reward-oracle` | Oracle type and configuration |
| **Infrastructure** | `--zero-stage`, `--bf16`, `--gradient-checkpointing` | DeepSpeed and optimization settings |
| **Monitoring** | `--use-wb`, `--wb-project`, `--eval-steps` | Logging and evaluation |

**Argument Validation Flow**

```mermaid
graph TB
    CLI["CLI Arguments"] --> Parser["tyro.cli(OATArgs)"]
    Parser --> Validator["default_args_validation()"]
    
    Validator --> CheckGPU["Check GPU availability"]
    Validator --> SetDefaults["Set default paths"]
    Validator --> ValidateAlgo["Validate algorithm config"]
    
    CheckGPU --> AlgoEnum["Convert to Algorithm Enum"]
    SetDefaults --> AlgoEnum
    ValidateAlgo --> AlgoEnum
    
    AlgoEnum --> DAPAlgo["DAPAlgo.DPO/SimPO/etc"]
    AlgoEnum --> RLAlgo["RLAlgo.PPO/GRPO/etc"]
    AlgoEnum --> SFTAlgo["SFTAlgo.SFT"]
    
    DAPAlgo --> Interface["interface.get_program()"]
    RLAlgo --> Interface
    SFTAlgo --> Interface
```

Sources:
- [oat/args.py]()
- [oat/types.py]()
- [oat/utils/data.py]()

### Essential Arguments

**Algorithm Selection:**
```bash
--dap-algo {DPO,SimPO,IPO,SLiC,LR_DPO,BNF}  # Direct alignment from preferences
--rl-algo {PPO,GRPO,DRGRPO}                  # Reinforcement learning
--sft-algo SFT                                # Supervised fine-tuning
```

**Resource Allocation:**
```bash
--gpus <N>                    # Total number of GPUs
--collocate                   # Run actors and learners on same GPUs
--vllm-gpu-ratio <0.0-1.0>   # GPU memory ratio for vLLM (when collocated)
```

**Model Configuration:**
```bash
--pretrain <path_or_hf_id>   # Pretrained model
--lora-rank <N>              # Enable LoRA with specified rank
--lora-alpha <N>             # LoRA scaling parameter
```

**Training Settings:**
```bash
--train-batch-size <N>               # Total batch size across all GPUs
--train-batch-size-per-device <N>    # Per-device batch size
--lr <float>                         # Learning rate
--max-train <N>                      # Maximum training samples
--max-epochs <N>                     # Maximum epochs
--sync-params-every <N>              # Parameter sync frequency (1=online, large=offline)
```

Sources:
- [oat/args.py]()
- [README.md]()

## Deployment Modes

OAT supports three deployment modes optimized for different hardware configurations and performance requirements.

**Deployment Mode Comparison**

```mermaid
graph TB
    subgraph Collocate["--collocate (Default)"]
        C_GPU["GPU 0-N"]
        C_Actor["Actor (vLLM)"]
        C_Learner["Learner (DeepSpeed)"]
        
        C_GPU --> C_Actor
        C_GPU --> C_Learner
        C_Actor -.IPC.-> C_Learner
    end
    
    subgraph Split["Split Mode (--gpus N, no --collocate)"]
        S_GPU1["GPU 0 to N/2-1"]
        S_GPU2["GPU N/2 to N-1"]
        S_Actor["Actor (vLLM)"]
        S_Learner["Learner (DeepSpeed)"]
        
        S_GPU1 --> S_Actor
        S_GPU2 --> S_Learner
        S_Actor -.IPC.-> S_Learner
    end
    
    subgraph Async["--asynchronous"]
        A_Actor["Actor (vLLM)"]
        A_Learner["Learner (DeepSpeed)"]
        A_Collector["AsyncFeedbackCollector"]
        
        A_Actor -.async IPC.-> A_Collector
        A_Collector -.async.-> A_Learner
    end
```

### Mode 1: Collocated (Memory Efficient)

Both actors and learners share the same GPUs. This mode is memory-efficient for smaller models.

```bash
python -m oat.experiment.main \
    --gpus 8 \
    --collocate \
    --vllm-gpu-ratio 0.4 \
    ...
```

**Resource Allocation:**
- vLLM uses `vllm-gpu-ratio` of GPU memory (default: 0.4)
- DeepSpeed uses remaining memory
- Useful for 1B-3B models

Sources:
- [benchmark/pythia_oat.sh:18-51]()

### Mode 2: Split (Performance Optimized)

Actors and learners run on separate GPUs for maximum performance.

```bash
python -m oat.experiment.main \
    --gpus 8 \
    ...  # No --collocate flag
```

**Resource Allocation:**
- First N/2 GPUs: Actors (vLLM)
- Last N/2 GPUs: Learners (DeepSpeed)
- Recommended for 7B+ models

Sources:
- [benchmark/pythia_oat.sh:54-86]()

### Mode 3: Asynchronous (Throughput Optimized)

Enables asynchronous data collection for higher throughput.

```bash
python -m oat.experiment.main \
    --asynchronous \
    ...
```

**Behavior:**
- Actors generate data asynchronously from learner training
- Uses `AsyncFeedbackCollector` instead of `FeedbackCollector`
- Higher throughput, slightly more off-policy

Sources:
- [oat/experiment/interface.py]()
- [oat/learners/feedback_collector.py]()

## Remote Oracle Setup

For larger reward models or distributed deployments, OAT supports remote oracle services using HTTP communication.

**Remote Oracle Architecture**

```mermaid
sequenceDiagram
    participant Actor as "Actor"
    participant RemoteRMOracle as "RemoteRMOracle"
    participant HTTPClient as "httpx.AsyncClient"
    participant MosecServer as "Mosec Server"
    participant RewardModel as "Reward Model"
    
    Actor->>RemoteRMOracle: "get_feedback()"
    RemoteRMOracle->>HTTPClient: "POST /get_feedback"
    HTTPClient->>MosecServer: "HTTP Request"
    MosecServer->>RewardModel: "Forward batch"
    RewardModel->>MosecServer: "Scores/Preferences"
    MosecServer->>HTTPClient: "JSON Response"
    HTTPClient->>RemoteRMOracle: "Parse response"
    RemoteRMOracle->>Actor: "Return feedback"
```

**Setup Steps:**

1. **Start Remote Oracle Server:**
```bash
python -m oat.oracles.remote.server \
    --remote-rm-model <model_name> \
    --cuda-devices 0,1,2,3
```

2. **Configure Experiment to Use Remote Oracle:**
```bash
python -m oat.experiment.main \
    --preference-oracle remote \
    --remote-rm-url http://0.0.0.0:8000 \
    --remote-rm-client-workers 8 \
    ...
```

**Kubernetes Deployment:**

For cluster deployments, you can create a service with a cluster IP:

```bash
kubectl create -f k8s/rm-service.yaml
# Use in experiments: --remote-rm-url http://remote-rm
```

Sources:
- [oat/oracles/remote/server.py]()
- [oat/oracles/remote/client.py]()
- [k8s/README.md]()
- [benchmark/pythia_oat.sh:23-24]()

## Oracle Configuration

OAT supports multiple oracle types for different feedback mechanisms:

### Preference Oracles (Pairwise Comparisons)

| Oracle Type | Usage | Description |
|------------|-------|-------------|
| `pairrm` | `--preference-oracle pairrm` | Lightweight PairRM model (runs on actor GPUs) |
| `remote` | `--preference-oracle remote --remote-rm-url <url>` | Remote reward model service |
| `ensemble` | `--preference-oracle ensemble` | Ensemble of multiple reward models |
| `llm_as_judge` | `--preference-oracle llm_as_judge --llm-judge-model <model>` | LLM-based pairwise ranking |

### Reward Oracles (Scalar Rewards)

| Oracle Type | Usage | Description |
|------------|-------|-------------|
| `countdown` | `--reward-oracle countdown` | Verifiable math reasoning rewards |
| `code_exec` | `--reward-oracle code_exec` | Code execution verification |
| `auto_rm` | `--reward-oracle auto --auto-rm-type <type>` | General-purpose reward model |

**Oracle Selection in Code:**

```mermaid
graph LR
    OATArgs["OATArgs"] --> PreferenceOracle["preference_oracle field"]
    OATArgs --> RewardOracle["reward_oracle field"]
    
    PreferenceOracle --> ActorInit["Actor.__init__()"]
    RewardOracle --> ActorInit
    
    ActorInit --> CreateOracle["_create_oracle()"]
    
    CreateOracle --> PairRM["PairRMOracle"]
    CreateOracle --> Remote["RemoteRMOracle"]
    CreateOracle --> LLMJudge["LLMasJudgeOracle"]
    CreateOracle --> Countdown["CountdownOracle"]
```

Sources:
- [oat/oracles/]()
- [oat/args.py]()
- [oat/actors/base.py]()

## Memory Optimization Flags

For large models, OAT provides several memory optimization options:

| Flag | Effect | When to Use |
|------|--------|-------------|
| `--gradient-checkpointing` | Trades computation for memory | Large models (>7B) |
| `--ref-offload` | Offloads reference model to CPU | When GPU memory is tight |
| `--adam-offload` | Offloads optimizer states to CPU | DeepSpeed Zero-2/3 with large models |
| `--zero-stage {0,2,3}` | DeepSpeed ZeRO optimization level | 0=disabled, 2=optimizer, 3=model+optimizer |
| `--vllm-gpu-ratio <0.0-1.0>` | GPU memory fraction for vLLM | Collocated mode only |
| `--bf16` / `--fp16` | Mixed precision training | Always recommended (see Precision RL) |

**Memory Optimization Example (7B model):**
```bash
python -m oat.experiment.main \
    --gpus 8 \
    --gradient-checkpointing \
    --ref-offload \
    --zero-stage 2 \
    --adam-offload \
    --bf16 \
    --pretrain meta-llama/Llama-2-7b-hf \
    ...
```

Sources:
- [oat/args.py]()
- [oat/utils/deepspeed.py]()
- [benchmark/pythia_oat.sh:135-163]()
- [README.md:15]()

## Performance Monitoring and Evaluation

OAT integrates with Weights & Biases for experiment tracking and visualization. Key metrics are logged during training and evaluation.

To enable W&B logging, use the following arguments:
```
--use-wb --wb-project <project_name> --wb-run-name <run_name>
```

For evaluation during training, configure the evaluation settings:
```
--eval-data <dataset> --eval-split <split> --eval-steps <frequency>
```

The system performs both online evaluation during training and final evaluation of the trained model.

## Conclusion

This page covered the key aspects of running experiments and benchmarking with OAT. By following the examples and guidelines provided, you can configure and run your own alignment experiments with different models, algorithms, and deployment strategies. For more details on specific components, refer to the related wiki pages on [Learning Algorithms](#2), [Actors](#3), [Oracles](#4), and [Training Infrastructure](#5).

---

