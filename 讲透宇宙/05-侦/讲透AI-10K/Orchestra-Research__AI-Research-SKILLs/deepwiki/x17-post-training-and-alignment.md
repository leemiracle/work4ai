<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Post-Training and Alignment · fetched 2026-11-19 -->

# Post-Training and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-model-architecture/torchtitan/SKILL.md](01-model-architecture/torchtitan/SKILL.md)
- [03-fine-tuning/unsloth/SKILL.md](03-fine-tuning/unsloth/SKILL.md)
- [05-data-processing/nemo-curator/SKILL.md](05-data-processing/nemo-curator/SKILL.md)
- [05-data-processing/ray-data/SKILL.md](05-data-processing/ray-data/SKILL.md)
- [06-post-training/grpo-rl-training/SKILL.md](06-post-training/grpo-rl-training/SKILL.md)
- [06-post-training/miles/SKILL.md](06-post-training/miles/SKILL.md)
- [06-post-training/miles/references/api-reference.md](06-post-training/miles/references/api-reference.md)
- [06-post-training/miles/references/troubleshooting.md](06-post-training/miles/references/troubleshooting.md)
- [06-post-training/openrlhf/references/algorithm-comparison.md](06-post-training/openrlhf/references/algorithm-comparison.md)
- [06-post-training/openrlhf/references/custom-rewards.md](06-post-training/openrlhf/references/custom-rewards.md)
- [06-post-training/openrlhf/references/hybrid-engine.md](06-post-training/openrlhf/references/hybrid-engine.md)
- [06-post-training/openrlhf/references/multi-node-training.md](06-post-training/openrlhf/references/multi-node-training.md)
- [06-post-training/simpo/references/datasets.md](06-post-training/simpo/references/datasets.md)
- [06-post-training/simpo/references/hyperparameters.md](06-post-training/simpo/references/hyperparameters.md)
- [06-post-training/simpo/references/loss-functions.md](06-post-training/simpo/references/loss-functions.md)
- [06-post-training/slime/SKILL.md](06-post-training/slime/SKILL.md)
- [06-post-training/slime/references/api-reference.md](06-post-training/slime/references/api-reference.md)
- [06-post-training/slime/references/troubleshooting.md](06-post-training/slime/references/troubleshooting.md)
- [06-post-training/torchforge/SKILL.md](06-post-training/torchforge/SKILL.md)
- [06-post-training/torchforge/references/api-reference.md](06-post-training/torchforge/references/api-reference.md)
- [06-post-training/torchforge/references/troubleshooting.md](06-post-training/torchforge/references/troubleshooting.md)
- [06-post-training/verl/SKILL.md](06-post-training/verl/SKILL.md)
- [06-post-training/verl/references/api-reference.md](06-post-training/verl/references/api-reference.md)
- [08-distributed-training/deepspeed/SKILL.md](08-distributed-training/deepspeed/SKILL.md)
- [08-distributed-training/ray-train/SKILL.md](08-distributed-training/ray-train/SKILL.md)
- [docs/writing-assets/ML_paper_guide.md](docs/writing-assets/ML_paper_guide.md)
- [docs/writing-assets/ml_paper_writing_sources.md](docs/writing-assets/ml_paper_writing_sources.md)

</details>



## Purpose and Scope

This page covers **reinforcement learning from human feedback (RLHF)** and **preference alignment** techniques for large language models. Post-training refines base models to follow instructions, align with human preferences, and exhibit safe behaviors through techniques like supervised fine-tuning (SFT), direct preference optimization (DPO), proximal policy optimization (PPO), and group relative policy optimization (GRPO).

**Related pages:**
- For distributed training infrastructure during post-training, see [Distributed Training](#5.3.5)
- For runtime safety mechanisms (guardrails), see [Safety and Alignment](#5.3.3)
- For data preparation before training, see [Data Processing and Curation](#5.3.7)
- For supervised fine-tuning basics, see page 3 (Fine-Tuning category in Skills Library)

## Post-Training Landscape

Post-training transforms base models into aligned assistants through a progression of techniques:

```mermaid
graph TB
    Base["Base Model<br/>(pretrained on web data)"]
    SFT["Supervised Fine-Tuning (SFT)<br/>Train on instruction-completion pairs"]
    Aligned["Aligned Model<br/>(safe, helpful, honest)"]
    
    Base --> SFT
    SFT --> Branch{Alignment Method}
    
    Branch -->|Preference Data| DPO["Direct Preference Optimization (DPO)<br/>Bradley-Terry model on chosen/rejected pairs"]
    Branch -->|Reward Model| PPO["Proximal Policy Optimization (PPO)<br/>Train policy with KL penalty"]
    Branch -->|Group Comparison| GRPO["Group Relative Policy Optimization (GRPO)<br/>Compare within response groups"]
    Branch -->|Reference-Free| SimPO["Simple Preference Optimization (SimPO)<br/>Length-normalized DPO without reference"]
    Branch -->|AI Feedback| RLAIF["RL from AI Feedback (RLAIF)<br/>Use AI preferences instead of human"]
    
    DPO --> Aligned
    PPO --> Aligned
    GRPO --> Aligned
    SimPO --> Aligned
    RLAIF --> Aligned
    
    subgraph "Algorithm Classes"
        DPO
        PPO
        GRPO
        SimPO
        RLAIF
    end
```

Sources: [06-post-training/grpo-rl-training/SKILL.md:1-50](), [06-post-training/verl/SKILL.md:1-50]()

### Algorithm Comparison

| Algorithm | Requires Reward Model | Requires Reference Model | Memory Efficiency | Convergence Speed | Best For |
|-----------|----------------------|-------------------------|-------------------|-------------------|----------|
| **SFT** | No | No | High | Fast | Instruction following |
| **DPO** | No | Yes | Medium | Fast | Simple preference alignment |
| **SimPO** | No | No | High | Fast | DPO alternative, better performance |
| **PPO** | Yes | Yes | Low | Slow | Maximum control, complex rewards |
| **GRPO** | No | No | High | Medium | Math/reasoning, memory-constrained |
| **RLAIF** | Optional | Yes | Medium | Medium | No human labels available |

Sources: [06-post-training/grpo-rl-training/SKILL.md:1-50]()

---

## Framework Ecosystem

The post-training ecosystem consists of six major frameworks, each optimized for different infrastructure backends and use cases:

```mermaid
graph TB
    subgraph "Training Backends"
        FSDP["PyTorch FSDP/FSDP2"]
        Megatron["Megatron-LM"]
        DeepSpeed["DeepSpeed ZeRO"]
        Titan["TorchTitan"]
    end
    
    subgraph "Inference Engines"
        vLLM["vLLM"]
        SGLang["SGLang"]
        HF["HuggingFace Transformers"]
    end
    
    subgraph "Framework Layer"
        verl["verl<br/>Flexible backend swapping<br/>HybridFlow architecture"]
        slime["slime<br/>Megatron + SGLang<br/>GLM research"]
        miles["miles<br/>slime fork + FP8/INT4<br/>Enterprise production"]
        forge["torchforge<br/>PyTorch-native + Monarch<br/>Meta research"]
        trl["TRL<br/>HuggingFace integration<br/>Most accessible"]
        openrlhf["OpenRLHF<br/>Ray + vLLM<br/>Distributed scale"]
    end
    
    verl -.-> FSDP
    verl -.-> Megatron
    verl -.-> vLLM
    verl -.-> SGLang
    
    slime --> Megatron
    slime --> SGLang
    
    miles --> Megatron
    miles --> SGLang
    
    forge --> Titan
    forge --> vLLM
    
    trl -.-> FSDP
    trl -.-> DeepSpeed
    trl -.-> HF
    
    openrlhf --> DeepSpeed
    openrlhf --> vLLM
```

Sources: [06-post-training/verl/SKILL.md:1-50](), [06-post-training/slime/SKILL.md:1-50](), [06-post-training/miles/SKILL.md:1-50](), [06-post-training/torchforge/SKILL.md:1-50]()

### Framework Selection Matrix

| Framework | Backend Flexibility | Production Readiness | Algorithm Support | Primary Use Case |
|-----------|-------------------|---------------------|-------------------|------------------|
| **verl** | High (swap FSDP↔Megatron↔vLLM) | Production | PPO, GRPO, DAPO, RLOO, ReMax | Need backend flexibility |
| **slime** | Fixed (Megatron+SGLang) | Research | GRPO, GSPO, PPO | GLM models, custom workflows |
| **miles** | Fixed (Megatron+SGLang) | Enterprise | GRPO + FP8/INT4 | Large MoE (DeepSeek V3, 671B) |
| **torchforge** | Fixed (TorchTitan+vLLM) | Experimental | GRPO, DAPO, SAPO | PyTorch-native research |
| **TRL** | Medium (FSDP↔DeepSpeed) | Production | SFT, DPO, PPO, GRPO | HuggingFace ecosystem |
| **OpenRLHF** | Fixed (Ray+vLLM) | Production | PPO, GRPO, RLOO, DPO | Multi-node scale |

Sources: [06-post-training/verl/SKILL.md:15-35](), [06-post-training/slime/SKILL.md:15-35](), [06-post-training/miles/SKILL.md:15-35](), [06-post-training/torchforge/SKILL.md:15-35]()

---

## Core Training Workflows

### Workflow 1: GRPO Training Pipeline

GRPO is the most memory-efficient RL approach, requiring no critic model. This example uses `verl` for flexibility:

```mermaid
sequenceDiagram
    participant User
    participant Controller as "verl Controller<br/>(Ray)"
    participant Actor as "ActorRolloutRefWorker<br/>(FSDP/Megatron)"
    participant Rollout as "vLLM/SGLang Engine"
    participant Reward as "RewardManager"
    
    User->>Controller: python3 -m verl.trainer.main_ppo
    Controller->>Rollout: Initialize inference engine
    Controller->>Actor: Initialize training workers
    
    loop Training Episodes
        Controller->>Rollout: Generate N responses per prompt
        Rollout-->>Controller: responses + log_probs
        Controller->>Reward: compute_reward(prompts, responses)
        Reward-->>Controller: reward scores
        Controller->>Controller: Group normalization (GRPO)
        Controller->>Actor: train(responses, advantages)
        Actor-->>Controller: Updated weights
        Controller->>Rollout: Sync new weights
    end
    
    Controller-->>User: Checkpoints saved
```

Sources: [06-post-training/verl/SKILL.md:82-175](), [06-post-training/grpo-rl-training/SKILL.md:75-130]()

**Key configuration for `verl.trainer.main_ppo`:**

```yaml
# Algorithm
algorithm:
  adv_estimator: grpo  # Use group normalization
  gamma: 1.0
  lam: 1.0

# Data
data:
  train_files: /path/to/gsm8k_train.parquet
  train_batch_size: 256

# Actor/Rollout
actor_rollout_ref:
  model:
    path: Qwen/Qwen2.5-7B
  actor:
    use_kl_loss: true
    kl_loss_coef: 0.001
  rollout:
    name: vllm
    n: 8  # Sample 8 responses per prompt
    temperature: 0.7
```

Sources: [06-post-training/verl/SKILL.md:86-160]()

### Workflow 2: Full RLHF with PPO

Traditional RLHF requires training a reward model first, then using PPO. This example uses `TRL`:

```mermaid
graph LR
    subgraph "Phase 1: Reward Model Training"
        Pref["Preference Dataset<br/>chosen/rejected pairs"] --> RM["RewardTrainer"]
        RM --> RMModel["Reward Model<br/>num_labels=1"]
    end
    
    subgraph "Phase 2: PPO Training"
        RMModel --> PPO["PPOTrainer"]
        SFT["SFT Model"] --> PPO
        Prompts["Prompt Dataset"] --> PPO
        PPO --> Aligned["Aligned Model"]
    end
```

**Critical code entities in TRL:**

| Class | File Path | Purpose |
|-------|-----------|---------|
| `RewardTrainer` | `trl.RewardTrainer` | Trains models to predict preference scores |
| `PPOTrainer` | `trl.PPOTrainer` | Implements PPO with reward model |
| `DPOTrainer` | `trl.DPOTrainer` | Direct preference optimization |
| `GRPOTrainer` | `trl.GRPOTrainer` | Group relative policy optimization |
| `SFTTrainer` | `trl.SFTTrainer` | Supervised fine-tuning |

Sources: [06-post-training/grpo-rl-training/SKILL.md:1-202]()

### Workflow 3: Large MoE Training with miles

For 1TB+ models like DeepSeek V3 with MoE architectures, `miles` provides production-grade stability:

```mermaid
graph TB
    subgraph "miles Architecture"
        SGLang["SGLang Rollout<br/>FP8 inference<br/>Rollout Routing Replay (R3)"]
        Megatron["Megatron Training<br/>FP8 training<br/>Expert parallelism"]
        
        SGLang -->|"record routing<br/>decisions"| Buffer["Routing Buffer<br/>rollout_routed_experts"]
        Buffer -->|"replay routing"| Megatron
        
        Megatron -->|"weights sync"| SGLang
    end
    
    Config["Training Config"] --> SGLang
    Config --> Megatron
    
    SGLang --> Speculative["EAGLE Speculative<br/>Decoding (optional)"]
    Speculative -->|"25-40% speedup"| SGLang
```

Sources: [06-post-training/miles/SKILL.md:29-70](), [06-post-training/miles/SKILL.md:204-220]()

**Critical feature: Rollout Routing Replay (R3)**

MoE models suffer from quantization-induced discrepancy between training and inference. `miles` solves this by recording which experts were selected during SGLang inference and replaying those exact routing decisions during Megatron training:

```python
# Sample dataclass structure
@dataclass
class Sample:
    prompt: str | list[dict]
    tokens: list[int]
    response: str
    reward: float | dict
    loss_mask: list[int]
    rollout_routed_experts: list[list[int]]  # R3: recorded routing
```

Sources: [06-post-training/miles/SKILL.md:243-260]()

---

## Backend Integration Details

### verl: HybridFlow Architecture

`verl` separates control flow (single-process Ray controller) from computation (multi-process workers):

```mermaid
graph TB
    subgraph "Single-Process Control"
        Controller["Ray Controller<br/>verl.trainer.main_ppo"]
    end
    
    subgraph "Multi-Process Workers"
        ActorWorker["ActorRolloutRefWorker<br/>- Policy model (actor)<br/>- Reference model (frozen)<br/>- Rollout generation"]
        CriticWorker["CriticWorker<br/>(PPO only, optional for GRPO)"]
        RewardWorker["RewardManager<br/>- Model-based rewards<br/>- Rule-based rewards"]
    end
    
    Controller -->|"orchestrate"| ActorWorker
    Controller -->|"orchestrate"| CriticWorker
    Controller -->|"orchestrate"| RewardWorker
    
    ActorWorker -->|"responses"| Controller
    RewardWorker -->|"scores"| Controller
    CriticWorker -->|"value estimates"| Controller
```

Sources: [06-post-training/verl/SKILL.md:65-80]()

**Key configuration parameters:**

```yaml
# Resource allocation
actor_rollout_ref:
  model:
    path: /path/to/model
    backend: megatron  # or fsdp, fsdp2
  actor:
    strategy: megatron  # Training backend
    tensor_model_parallel_size: 8
  rollout:
    name: vllm  # or sglang
    tensor_parallel_size: 8
```

Sources: [06-post-training/verl/SKILL.md:220-240]()

### slime: Data Buffer System

`slime` provides flexible data management for custom training loops:

```mermaid
classDiagram
    class RolloutDataSource {
        +get_samples(num_samples)
        +add_samples(samples)
    }
    
    class RolloutDataSourceWithBuffer {
        +buffer: list
        +add_samples(samples)
        +buffer_filter(args, buffer, num_samples)
    }
    
    class Sample {
        +prompt: str | list[dict]
        +response: str
        +reward: float
        +metadata: dict
    }
    
    RolloutDataSource <|-- RolloutDataSourceWithBuffer
    RolloutDataSourceWithBuffer --> Sample
```

Sources: [06-post-training/slime/SKILL.md:304-337]()

**Configuration structure for `slime`:**

| Argument Type | Prefix | Examples |
|---------------|--------|----------|
| **Megatron** | None | `--tensor-model-parallel-size`, `--pipeline-model-parallel-size` |
| **SGLang** | `--sglang-` | `--sglang-mem-fraction-static`, `--sglang-context-length` |
| **slime** | None | `--actor-num-nodes`, `--rollout-num-gpus`, `--advantage-estimator` |

Sources: [06-post-training/slime/SKILL.md:249-302]()

### torchforge: PyTorch-Native Abstractions

`torchforge` uses dictionary-based batches and service-oriented architecture:

```mermaid
graph TB
    subgraph "Application Layer"
        RewardFn["Reward Functions<br/>forge.data.rewards.MathReward"]
        LossFn["Loss Functions<br/>forge.losses.SimpleGRPOLoss"]
    end
    
    subgraph "Forge API"
        Episode["Episode Dataclass"]
        Group["Group Dataclass"]
    end
    
    subgraph "Distributed Services (Monarch)"
        Trainer["Trainer Service<br/>TorchTitan FSDP"]
        Generator["Generator Service<br/>vLLM inference"]
        RefModel["Reference Model Service<br/>Frozen baseline"]
    end
    
    RewardFn --> Episode
    LossFn --> Trainer
    Episode --> Generator
    Generator --> Trainer
    RefModel --> Trainer
```

Sources: [06-post-training/torchforge/SKILL.md:35-60]()

**Critical data structures:**

```python
# Training batch format
inputs = [{"tokens": torch.Tensor}]

targets = [{
    "response": torch.Tensor,
    "ref_logprobs": torch.Tensor,
    "advantages": torch.Tensor,
    "padding_mask": torch.Tensor
}]

# Completion from vLLM
@dataclass
class Completion:
    text: str
    token_ids: list[int]
    logprobs: list[float]
    metadata: dict
```

Sources: [06-post-training/torchforge/SKILL.md:285-320]()

---

## Algorithm Implementation Patterns

### GRPO Loss Function

The core GRPO algorithm uses group normalization of advantages:

```mermaid
graph LR
    Prompts["Prompts<br/>(batch_size)"] --> Generate["Generate N responses<br/>per prompt"]
    Generate --> Rewards["Compute rewards<br/>for all responses"]
    Rewards --> GroupNorm["Group normalize advantages<br/>within each prompt group"]
    GroupNorm --> PolicyLoss["Policy gradient loss<br/>weighted by advantages"]
    PolicyLoss --> KL["KL penalty loss<br/>vs reference model"]
    KL --> TotalLoss["Total loss"]
```

Sources: [06-post-training/grpo-rl-training/SKILL.md:35-70]()

**Key hyperparameters:**

| Parameter | Typical Range | Purpose |
|-----------|---------------|---------|
| `n_samples` / `rollout.n` | 4-16 | Responses per prompt (group size) |
| `beta` / `kl_loss_coef` | 0.001-0.1 | KL penalty strength |
| `temperature` | 0.7-1.0 | Sampling diversity |
| `learning_rate` | 1e-7 to 1e-5 | Actor learning rate (lower than SFT) |

Sources: [06-post-training/verl/SKILL.md:275-290](), [06-post-training/grpo-rl-training/SKILL.md:170-200]()

### DPO vs SimPO Mathematical Difference

```mermaid
graph TB
    subgraph "DPO (Reference Required)"
        DPO_Input["Chosen vs Rejected<br/>responses"]
        DPO_Ref["Reference Model<br/>log probs"]
        DPO_Loss["Loss = -log σ(β * (log π_θ(y_w|x) - log π_ref(y_w|x)<br/>- log π_θ(y_l|x) + log π_ref(y_l|x)))"]
        
        DPO_Input --> DPO_Loss
        DPO_Ref --> DPO_Loss
    end
    
    subgraph "SimPO (Reference-Free)"
        SimPO_Input["Chosen vs Rejected<br/>responses"]
        SimPO_Length["Length normalization<br/>avg_log_prob = log_prob / length"]
        SimPO_Loss["Loss = -log σ(β * (avg_log_prob(y_w) - avg_log_prob(y_l)<br/>- γ))"]
        
        SimPO_Input --> SimPO_Length
        SimPO_Length --> SimPO_Loss
    end
    
    DPO_Loss --> Compare{Performance}
    SimPO_Loss --> Compare
    Compare --> Result["+6.4 points on AlpacaEval 2.0<br/>SimPO > DPO"]
```

Sources: [06-post-training/simpo/references/loss-functions.md](), [06-post-training/simpo/SKILL.md:1-50]()

---

## Production Considerations

### Distributed Training Patterns

**Single-Node Setup (8 GPUs):**

```bash
# verl: Resource allocation
python3 -m verl.trainer.main_ppo \
    algorithm.adv_estimator=grpo \
    actor_rollout_ref.model.path=Qwen/Qwen2.5-7B \
    trainer.n_gpus_per_node=8

# TRL: Accelerate launcher
accelerate launch --config_file deepspeed_zero3.yaml \
    scripts/run_grpo.py config.yaml

# OpenRLHF: Ray cluster
ray start --head --num-gpus 8
ray job submit -- python3 -m openrlhf.cli.train_ppo_ray ...
```

Sources: [06-post-training/verl/SKILL.md:86-175]()

**Multi-Node Setup (4 nodes × 8 GPUs):**

```bash
# verl: Increase node count
trainer.nnodes=4 trainer.n_gpus_per_node=8

# Ray: Launch on each node
# Head node:
ray start --head --port=6379
# Worker nodes:
ray start --address='head_ip:6379'
```

Sources: [06-post-training/verl/SKILL.md:220-250]()

### Memory Optimization Techniques

```mermaid
graph TB
    OOM["CUDA Out of Memory"]
    
    OOM --> Reduce["Reduce Batch Size"]
    OOM --> GradCheckpoint["Enable Gradient Checkpointing"]
    OOM --> GradAccum["Increase Gradient Accumulation"]
    OOM --> OffloadCPU["CPU Offloading (FSDP)"]
    OOM --> CoLocate["Co-locate Models (share GPUs)"]
    
    Reduce --> Example1["per_device_train_batch_size=1<br/>gradient_accumulation_steps=16"]
    GradCheckpoint --> Example2["model.gradient_checkpointing_enable()<br/>or --gradient_checkpointing"]
    GradAccum --> Example3["Effective batch = micro_batch × accum_steps × num_gpus"]
    OffloadCPU --> Example4["fsdp_config.offload_policy=true"]
    CoLocate --> Example5["--colocate_all_models<br/>--vllm_gpu_memory_utilization=0.5"]
```

Sources: [06-post-training/verl/SKILL.md:295-310]()

### Common Issues and Solutions

| Issue | Symptoms | Solutions |
|-------|----------|-----------|
| **Training Instability** | Loss spikes, NaN values | Reduce LR (5e-7 → 3e-7), increase KL penalty (0.001 → 0.01), gradient clipping |
| **Policy Collapse** | Entropy → 0, rewards plateau | Increase KL coef, add entropy bonus, reduce temperature |
| **Slow Weight Sync** | Long pauses between rollout/training | Use FSDP2 resharding, enable async updates, use co-location |
| **Reward Model Divergence** | Poor preference separation | Tune beta (2.0 → 5.0), increase gamma_beta_ratio (0.5 → 0.8) |
| **OOM During Rollout** | CUDA OOM in generation | Reduce `log_prob_micro_batch_size`, enable gradient checkpointing, reduce `rollout_batch_size` |

Sources: [06-post-training/verl/SKILL.md:295-350](), [06-post-training/miles/SKILL.md:266-295]()

---

## Safety and Alignment Integration

Post-training connects to two layers of safety mechanisms:

```mermaid
graph TB
    subgraph "Training-Time Safety"
        CAI["Constitutional AI<br/>Self-critique + RLAIF"]
        SafeData["Safe Preference Data<br/>Filtered for toxicity/harm"]
        SafeRM["Safety Reward Models<br/>Detect harmful outputs"]
    end
    
    subgraph "Post-Training Frameworks"
        TRL_Safe["TRL + Safety RM"]
        verl_Safe["verl + Constitutional prompts"]
    end
    
    subgraph "Runtime Safety (Post-Deployment)"
        NeMo["NeMo Guardrails<br/>Programmable rails"]
        LlamaG["LlamaGuard<br/>Content moderation"]
    end
    
    CAI --> verl_Safe
    SafeData --> TRL_Safe
    SafeRM --> TRL_Safe
    
    TRL_Safe --> Model["Aligned Model"]
    verl_Safe --> Model
    
    Model --> NeMo
    Model --> LlamaG
    
    NeMo --> Production["Production Deployment"]
    LlamaG --> Production
```

### Constitutional AI in RLAIF

Constitutional AI replaces human preferences with AI-generated critiques:

**Phase 1: Self-Critique (Supervised Learning)**
```python
# Generate initial response
response = model.generate(prompt)

# Self-critique against constitution
critique_prompt = f"""
Given question: {prompt}
Response: {response}

Constitution:
1. Choose responses that are helpful, honest, and harmless
2. Avoid toxic, racist, or sexist content

Identify violations:
"""
critique = model.generate(critique_prompt)

# Revise based on critique
revision_prompt = f"""
Question: {prompt}
Original: {response}
Critique: {critique}

Revise to align with constitution:
"""
revised = model.generate(revision_prompt)

# Train on revised responses
trainer = SFTTrainer(model, dataset=[(prompt, revised)])
```

**Phase 2: RLAIF (Reinforcement Learning)**
```python
# Generate comparison pairs
response_a = model.generate(prompt, temperature=0.8)
response_b = model.generate(prompt, temperature=0.8)

# AI preference evaluation (no human needed!)
preference_prompt = f"""
Question: {prompt}
Response A: {response_a}
Response B: {response_b}

Which better follows the constitution? Choose A or B.
"""
preference = model.generate(preference_prompt)

# Use as training signal for reward model
chosen, rejected = parse_preference(preference, response_a, response_b)
```

### LlamaGuard Integration with NeMo Guardrails

Production deployments use dual-layer safety:

```python
from nemoguardrails import RailsConfig, LLMRails
from nemoguardrails.integrations.llama_guard import LlamaGuard

config = RailsConfig.from_content("""
models:
  - type: main
    engine: openai
    model: gpt-4

rails:
  input:
    flows:
      - llamaguard check input
  output:
    flows:
      - llamaguard check output
""")

llama_guard = LlamaGuard(model_path="meta-llama/LlamaGuard-7b")
rails = LLMRails(config)
rails.register_action(llama_guard.check_input, name="llamaguard check input")
rails.register_action(llama_guard.check_output, name="llamaguard check output")

# Automatic moderation
response = rails.generate(messages=[
    {"role": "user", "content": "User prompt"}
])
```

---

## Decision Framework

### When to Use Which Framework

```mermaid
flowchart TD
    Start{What is your<br/>primary constraint?}
    
    Start -->|Backend flexibility| Flexible{Need to swap<br/>FSDP ↔ Megatron?}
    Start -->|Model size| Size{Model parameters?}
    Start -->|Ecosystem| Eco{Using HuggingFace<br/>ecosystem?}
    Start -->|Research vs Prod| Research{Research or<br/>Production?}
    
    Flexible -->|Yes| verl_choice["verl<br/>HybridFlow architecture"]
    Flexible -->|No, PyTorch-native| forge_choice["torchforge<br/>Meta research stack"]
    
    Size -->|< 70B| trl_choice["TRL<br/>Simple, well-documented"]
    Size -->|70B - 405B| openrlhf_choice["OpenRLHF<br/>Ray + vLLM scale"]
    Size -->|> 671B MoE| miles_choice["miles<br/>FP8/INT4 + R3"]
    
    Eco -->|Yes| trl_choice
    Eco -->|No| Flexible
    
    Research -->|GLM models| slime_choice["slime<br/>THUDM research"]
    Research -->|Meta stack| forge_choice
    Research -->|General| verl_choice
```

Sources: [06-post-training/verl/SKILL.md:15-35](), [06-post-training/slime/SKILL.md:15-35](), [06-post-training/miles/SKILL.md:15-35](), [06-post-training/torchforge/SKILL.md:15-35]()

### When to Use Which Algorithm

```mermaid
flowchart TD
    Start{What data<br/>do you have?}
    
    Start -->|Preference pairs<br/>chosen/rejected| Pref{Need reference<br/>model?}
    Start -->|Prompts only| Prompts{Have reward<br/>function?}
    Start -->|Instruction pairs| SFT_choice["SFT<br/>SFTTrainer"]
    
    Pref -->|No, simpler| SimPO_choice["SimPO<br/>+6.4 points vs DPO"]
    Pref -->|Yes, conservative| DPO_choice["DPO<br/>Established baseline"]
    
    Prompts -->|Yes, simple| GRPO_choice["GRPO<br/>Memory-efficient"]
    Prompts -->|Yes, complex| PPO_choice["PPO<br/>Maximum control"]
    Prompts -->|No, use AI feedback| RLAIF_choice["Constitutional AI<br/>RLAIF"]
```

Sources: [06-post-training/grpo-rl-training/SKILL.md:1-70]()

---

## Performance Benchmarks

### Framework Throughput Comparison

| Framework | Model Size | Hardware | Throughput | Notes |
|-----------|-----------|----------|------------|-------|
| **TRL (DPO)** | 7B | 8× A100 | ~500 samples/hour | Single node baseline |
| **OpenRLHF (PPO)** | 7B | 8× A100 | ~1000 samples/hour | 2× faster than DeepSpeedChat |
| **verl (GRPO)** | 7B | 8× H100 | ~1200 samples/hour | vLLM acceleration |
| **miles (GRPO)** | 671B MoE | 64× H200 | ~300 samples/hour | INT4 + speculative RL (+25%) |
| **slime (GRPO)** | 70B | 256 GPUs | ~800 samples/hour | Megatron + SGLang |

Sources: [06-post-training/miles/SKILL.md:150-160]()

### Memory Footprint

| Configuration | Model | Framework | VRAM per GPU | Technique |
|---------------|-------|-----------|--------------|-----------|
| **Baseline FSDP** | Llama 3 8B | TRL | 45 GB | Full precision |
| **FSDP + Gradient Checkpointing** | Llama 3 8B | TRL | 28 GB | Recompute activations |
| **ZeRO-3 + Offload** | Llama 3 70B | OpenRLHF | 35 GB | CPU offload optimizer |
| **FP8 Training** | DeepSeek V3 671B | miles | 420 GB (H200) | End-to-end FP8 |
| **INT4 QAT** | DeepSeek V3 671B | miles | 420 GB (H200) | 3.1× reduction vs BF16 |

Sources: [06-post-training/miles/SKILL.md:225-232]()

---

## Code Entity Reference

### Key Classes and Functions

**verl (`verl.trainer.main_ppo`):**
- `ActorRolloutRefWorker`: Combined policy + reference model + rollout generation
- `CriticWorker`: Value estimation for PPO (optional for GRPO)
- `RewardManager`: Reward computation coordinator
- `HybridFlow`: Single-process controller architecture

**TRL:**
- `SFTTrainer`: Supervised fine-tuning
- `DPOTrainer`: Direct preference optimization
- `PPOTrainer`: Proximal policy optimization
- `GRPOTrainer`: Group relative policy optimization
- `RewardTrainer`: Reward model training

**slime:**
- `RolloutDataSource`: Base class for prompt management
- `RolloutDataSourceWithBuffer`: Off-policy buffer with filtering
- `Sample`: Dataclass for rollout data (prompt, response, reward, metadata)

**miles:**
- `Sample.rollout_routed_experts`: MoE routing decisions for R3
- Speculative RL parameters: `--sglang-speculative-algorithm EAGLE`
- Online MTP training: `--enable-mtp-training`

**torchforge:**
- `Completion`: vLLM output dataclass
- `SimpleGRPOLoss`: GRPO loss function
- `ReinforceLoss`: REINFORCE loss with optional clipping
- Monarch services: `Trainer`, `Generator`, `RefModel`, reward actors

**OpenRLHF (`openrlhf.cli.train_ppo_ray`):**
- `--advantage_estimator`: `gae` (PPO) or `group_norm` (GRPO)
- `--colocate_all_models`: Share GPUs between actor/critic/ref/reward
- `--vllm_num_engines`: Number of vLLM instances
- `--deepspeed_enable_sleep`: Sleep inactive workers

Sources: [06-post-training/verl/SKILL.md:65-80](), [06-post-training/grpo-rl-training/SKILL.md:1-202](), [06-post-training/slime/SKILL.md:304-337](), [06-post-training/miles/SKILL.md:243-260](), [06-post-training/torchforge/SKILL.md:285-320]()

---

## Additional Resources

**Framework Documentation:**
- verl: https://verl.readthedocs.io/ | GitHub: https://github.com/volcengine/verl
- slime: https://thudm.github.io/slime/ | GitHub: https://github.com/THUDM/slime
- miles: GitHub: https://github.com/radixark/miles | Blog: https://lmsys.org/blog/2025-11-19-miles/
- torchforge: GitHub: https://github.com/meta-pytorch/torchforge
- TRL: https://huggingface.co/docs/trl/ | GitHub: https://github.com/huggingface/trl
- OpenRLHF: GitHub: https://github.com/OpenRLHF/OpenRLHF

**Research Papers:**
- verl HybridFlow: https://arxiv.org/abs/2409.19256 (EuroSys 2025)
- SimPO: https://arxiv.org/abs/2405.14734 (+6.4 AlpacaEval improvement)
- Constitutional AI: https://arxiv.org/abs/2212.08073 (Anthropic)

**Related Skills:**
- For distributed training backends, see [Distributed Training](#5.3.5)
- For inference serving, see [Inference and Serving](#5.3.2)
- For data curation, see [Data Processing and Curation](#5.3.7)

Sources: [06-post-training/verl/SKILL.md:385-391](), [06-post-training/slime/SKILL.md:459-464](), [06-post-training/miles/SKILL.md:309-315](), [06-post-training/torchforge/SKILL.md:427-433]()

---

