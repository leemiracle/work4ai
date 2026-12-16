<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/oat · page 7 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/learners/sft.py](oat/learners/sft.py)
- [oat/model.py](oat/model.py)
- [oat/utils/deepspeed.py](oat/utils/deepspeed.py)

</details>



This page covers advanced features and techniques for optimizing and extending the OAT framework. It introduces parameter-efficient training with LoRA, memory optimization strategies for handling large models, and guidelines for implementing custom actors, learners, and algorithms.

**Scope**: This page provides an overview of advanced capabilities. For basic training workflows, see [Running Experiments](#6). For configuration details, see [OATArgs Reference](#5.1). For distributed training fundamentals, see [Distributed Training with DeepSpeed](#4.1).

The three main advanced topics are:
- **[LoRA Training](#7.1)**: Parameter-efficient fine-tuning with Low-Rank Adaptation
- **[Memory Optimization](#7.2)**: Techniques for training large models within memory constraints
- **[Custom Actor and Learner Implementation](#7.3)**: Extending the framework with custom components

---

## Overview of Advanced Features

The OAT framework provides several sophisticated features for production-scale LLM alignment:

| Feature Category | Capabilities | Primary Use Case |
|-----------------|--------------|------------------|
| **Parameter Efficiency** | LoRA adapters, 4-bit quantization | Training large models (70B+) with limited GPU memory |
| **Memory Optimization** | Gradient checkpointing, CPU offloading, fused operations, ZeRO stages | Maximizing batch size and model size within hardware constraints |
| **Framework Extension** | Custom actors, learners, algorithms, loss functions | Implementing novel alignment algorithms and research ideas |
| **Distributed Strategies** | DeepSpeed ZeRO (0/2/3), process groups, IPC | Scaling to multi-node clusters |

These features are designed to be composable—you can combine LoRA with gradient checkpointing and CPU offloading to train very large models on modest hardware.

**Sources**: [oat/utils/deepspeed.py:1-764](), [oat/model.py:1-348]()

---

## Memory Optimization Stack

The framework provides multiple layers of memory optimization that can be combined:

```mermaid
graph TB
    subgraph "Configuration Layer"
        Args["OATArgs<br/>--zero_stage<br/>--gradient_checkpointing<br/>--lora_rank<br/>--model_offload<br/>--adam_offload"]
    end
    
    subgraph "Model Layer Optimizations"
        LoRA["LoRA Adapters<br/>LLM.use_lora<br/>Critic: lora_rank > 0"]
        Quant["4-bit Quantization<br/>BitsAndBytesConfig<br/>load_in_4bit=True"]
        GradCkpt["Gradient Checkpointing<br/>model.gradient_checkpointing_enable()"]
    end
    
    subgraph "Training Layer Optimizations"
        FusedHead["Fused LM Head<br/>FusedLinear<br/>use_fused_lm_head=True"]
        ActOffload["Activation Offloading<br/>save_on_cpu()<br/>activation_offloading=True"]
    end
    
    subgraph "DeepSpeed Layer"
        ZeRO["ZeRO Stages<br/>Stage 0: No partitioning<br/>Stage 2: Optimizer partitioning<br/>Stage 3: Full partitioning"]
        CPUOffload["CPU Offloading<br/>model_offload<br/>adam_offload"]
        MixedPrec["Mixed Precision<br/>bf16/fp16"]
    end
    
    subgraph "Memory Savings"
        Params["Parameter Memory<br/>~50-90% reduction"]
        Optimizer["Optimizer Memory<br/>~75% reduction"]
        Gradients["Gradient Memory<br/>~50% reduction"]
        Acts["Activation Memory<br/>~80% reduction"]
    end
    
    Args --> LoRA
    Args --> Quant
    Args --> GradCkpt
    Args --> ZeRO
    Args --> CPUOffload
    Args --> FusedHead
    Args --> ActOffload
    
    LoRA --> Params
    Quant --> Params
    ZeRO --> Params
    ZeRO --> Optimizer
    ZeRO --> Gradients
    CPUOffload --> Params
    CPUOffload --> Optimizer
    GradCkpt --> Acts
    ActOffload --> Acts
    FusedHead --> Acts
```

**Memory Optimization Stack**: This diagram shows how different optimization techniques compose to reduce memory usage across parameters, optimizer states, gradients, and activations.

**Sources**: [oat/utils/deepspeed.py:66-128](), [oat/model.py:40-126](), [oat/learners/sft.py:184-195]()

---

## LoRA Integration Points

Parameter-efficient fine-tuning with LoRA is deeply integrated throughout the framework:

```mermaid
graph LR
    subgraph "Model Initialization"
        Config["lora_rank > 0<br/>lora_alpha=16<br/>target_modules"]
        LLMInit["LLM.__init__()"]
        CriticInit["Critic.__init__()"]
        PeftModel["get_peft_model()<br/>LoraConfig"]
    end
    
    subgraph "Training Components"
        Learner["LearnerBase"]
        Strategy["DeepspeedStrategy"]
        Optimizer["FusedAdam /<br/>DeepSpeedCPUAdam"]
    end
    
    subgraph "Weight Management"
        Save["save_model()<br/>save_pretrained()<br/>adapter_model.bin"]
        Load["load_model()<br/>strict=False"]
        Sync["sync_params_to_actors()<br/>broadcast weights"]
    end
    
    subgraph "Actor Components"
        Actor["ActorBase"]
        vLLM["vLLM Engine<br/>enable_lora=True"]
        LoRAWeights["LoRA weights<br/>sync from learner"]
    end
    
    Config --> LLMInit
    Config --> CriticInit
    LLMInit --> PeftModel
    CriticInit --> PeftModel
    
    PeftModel --> Learner
    Learner --> Strategy
    Strategy --> Optimizer
    
    Learner --> Save
    Save --> Load
    Learner --> Sync
    
    Sync --> Actor
    Actor --> vLLM
    Actor --> LoRAWeights
```

**LoRA Integration Diagram**: Shows how LoRA configurations flow from model initialization through training to actor synchronization. The `PeftModel` wraps the base model, and only adapter weights are saved and synchronized.

**Key Classes**:
- `LLM`: [oat/model.py:37-183]() - Main policy model with LoRA support
- `Critic`: [oat/model.py:223-348]() - Value model with LoRA support
- `DeepspeedStrategy.save_model()`: [oat/utils/deepspeed.py:468-576]() - Handles LoRA weight saving

**Sources**: [oat/model.py:92-116](), [oat/model.py:297-319](), [oat/utils/deepspeed.py:548-558]()

---

## DeepSpeed ZeRO Configuration

The framework uses DeepSpeed ZeRO for distributed training with configurable partitioning strategies:

```mermaid
graph TB
    subgraph "ZeRO Stage Selection"
        Stage0["Stage 0<br/>No partitioning<br/>DDP-like"]
        Stage2["Stage 2<br/>Optimizer state partitioned<br/>gradient partitioned"]
        Stage3["Stage 3<br/>Full partitioning<br/>Parameters + Optimizer + Gradients"]
    end
    
    subgraph "get_train_ds_config()"
        ConfigFunc["get_train_ds_config()<br/>stage, offload, adam_offload"]
        ZeroOpt["zero_optimization dict<br/>offload_param<br/>offload_optimizer"]
        Precision["bf16/fp16<br/>gradient_clipping<br/>grad_accum_dtype"]
    end
    
    subgraph "Runtime Behavior"
        Stage0Mem["Memory: All ranks hold full copy<br/>Speed: Fastest communication"]
        Stage2Mem["Memory: ~2x reduction<br/>Speed: Good balance"]
        Stage3Mem["Memory: Up to Nx reduction<br/>Speed: More communication"]
    end
    
    subgraph "Model Operations"
        Gather["GatheredParameters<br/>For ZeRO-3 operations"]
        Forward["model.forward()<br/>Auto parameter gathering"]
        Backward["model.backward()<br/>Gradient partitioning"]
    end
    
    Stage0 --> ConfigFunc
    Stage2 --> ConfigFunc
    Stage3 --> ConfigFunc
    
    ConfigFunc --> ZeroOpt
    ConfigFunc --> Precision
    
    Stage0 --> Stage0Mem
    Stage2 --> Stage2Mem
    Stage3 --> Stage3Mem
    
    Stage3Mem --> Gather
    Gather --> Forward
    Forward --> Backward
```

**DeepSpeed ZeRO Configuration Flow**: Shows how ZeRO stages are configured and their memory-speed tradeoffs. Stage 3 requires explicit parameter gathering for certain operations.

**Configuration Functions**:
- `get_train_ds_config()`: [oat/utils/deepspeed.py:66-128]() - Training configuration
- `get_eval_ds_config()`: [oat/utils/deepspeed.py:130-172]() - Evaluation configuration
- `DeepspeedStrategy.prepare()`: [oat/utils/deepspeed.py:348-363]() - Initializes models with DeepSpeed

**Sources**: [oat/utils/deepspeed.py:66-172](), [oat/utils/deepspeed.py:214-264]()

---

## Custom Implementation Extension Points

The framework provides clear extension points for implementing custom components:

```mermaid
graph TB
    subgraph "Base Classes"
        ActorBase["ActorBase<br/>abstract methods:<br/>- step()<br/>- generate()"]
        LearnerBase["LearnerBase<br/>abstract methods:<br/>- learn()<br/>- learning_step()"]
        OfflineLearner["OfflineLearner<br/>adds prepare_data()"]
    end
    
    subgraph "Custom Actor Implementation"
        CustomActor["class CustomActor(ActorBase)"]
        ActorStep["def step(self, ...)<br/>Generate responses"]
        ActorGenerate["def generate(self, ...)<br/>Call vLLM or model"]
    end
    
    subgraph "Custom Learner Implementation"
        CustomLearner["class CustomLearner(LearnerBase)"]
        LearnMethod["def learn(self, learning_round)<br/>Main training loop"]
        LearningStep["def learning_step(self, data)<br/>Single batch update"]
        ModelForward["def model_forward(self, ...)<br/>Compute loss"]
    end
    
    subgraph "Custom Algorithm Components"
        LossFunc["Custom Loss Function<br/>DPOLoss, SimPOLoss, etc."]
        AdvCompute["Custom Advantage<br/>GAE, GRPO, etc."]
        DataType["Custom Data Type<br/>PreferenceData, etc."]
    end
    
    ActorBase --> CustomActor
    CustomActor --> ActorStep
    CustomActor --> ActorGenerate
    
    LearnerBase --> CustomLearner
    LearnerBase --> OfflineLearner
    OfflineLearner --> CustomLearner
    CustomLearner --> LearnMethod
    CustomLearner --> LearningStep
    CustomLearner --> ModelForward
    
    CustomLearner --> LossFunc
    CustomLearner --> AdvCompute
    CustomLearner --> DataType
```

**Extension Points Diagram**: Shows the inheritance hierarchy and key methods to override when implementing custom actors and learners.

**Key Base Classes**:
- `ActorBase`: Core actor interface for generation
- `LearnerBase`: Core learner interface for training
- `OfflineLearner`: [oat/learners/offline.py]() - Base class for offline learning

**Example Implementations**:
- `SFTLearner`: [oat/learners/sft.py:42-281]() - Supervised fine-tuning implementation
- `SFTLearner.learning_step()`: [oat/learners/sft.py:178-194]() - Single batch update
- `SFTLearner.model_forward()`: [oat/learners/sft.py:196-258]() - Forward pass with optional fused LM head

**Sources**: [oat/learners/sft.py:42-281]()

---

## Gradient Checkpointing and Activation Offloading

Two complementary techniques for reducing activation memory:

```mermaid
graph TB
    subgraph "Gradient Checkpointing"
        GCConfig["gradient_checkpointing=True"]
        GCEnable["model.gradient_checkpointing_enable()<br/>use_reentrant=False"]
        GCBehavior["Trade: Recompute activations<br/>during backward pass<br/>~80% activation memory reduction<br/>~30% slowdown"]
    end
    
    subgraph "Activation Offloading"
        AOConfig["activation_offloading=True"]
        AOContext["with save_on_cpu():<br/>forward pass"]
        AOBehavior["Trade: Move activations to CPU<br/>during forward pass<br/>~90% GPU activation memory reduction<br/>~40% slowdown"]
    end
    
    subgraph "Combined Usage"
        Both["Use both for maximum<br/>memory savings"]
        Tradeoff["~95% activation memory reduction<br/>~50-70% total slowdown<br/>Enables much larger batch sizes"]
    end
    
    subgraph "Implementation in SFTLearner"
        CheckContext["context = save_on_cpu()<br/>if activation_offloading<br/>else nullcontext()"]
        WithContext["with context:<br/>loss = model_forward(...)"]
    end
    
    GCConfig --> GCEnable
    GCEnable --> GCBehavior
    
    AOConfig --> AOContext
    AOContext --> AOBehavior
    
    GCBehavior --> Both
    AOBehavior --> Both
    Both --> Tradeoff
    
    AOConfig --> CheckContext
    CheckContext --> WithContext
```

**Activation Memory Management**: Shows how gradient checkpointing and activation offloading work together to dramatically reduce memory usage at the cost of some training speed.

**Implementation Details**:
- `LLM.gradient_checkpointing_enable()`: [oat/model.py:171-176]() - Enables gradient checkpointing
- `SFTLearner.learning_step()`: [oat/learners/sft.py:184-194]() - Uses `save_on_cpu()` context
- `Critic.gradient_checkpointing_enable()`: [oat/model.py:336-341]() - Critic gradient checkpointing

**Sources**: [oat/model.py:171-179](), [oat/learners/sft.py:184-194]()

---

## Fused LM Head Optimization

The fused LM head optimization reduces memory by computing cross-entropy loss without materializing full logits:

```mermaid
graph LR
    subgraph "Standard Path"
        StdHidden["Hidden States<br/>[B, L, D]"]
        StdLogits["Logits = hidden @ W^T<br/>[B, L, V]<br/>LARGE MEMORY"]
        StdLogprob["log_softmax(logits)<br/>[B, L, V]"]
        StdLoss["gather target logprobs<br/>compute loss"]
    end
    
    subgraph "Fused Path"
        FusedHidden["Hidden States<br/>[B, L, D]"]
        FusedLinear["FusedLinear<br/>hidden, W, targets"]
        FusedLogprob["Directly compute<br/>target logprobs<br/>[B, L]<br/>SMALL MEMORY"]
        FusedLoss["compute loss<br/>~10x less memory"]
    end
    
    subgraph "Configuration"
        Config["use_fused_lm_head=True"]
        ZeRO3["Requires ZeRO-3<br/>GatheredParameters<br/>for vocab weights"]
    end
    
    StdHidden --> StdLogits
    StdLogits --> StdLogprob
    StdLogprob --> StdLoss
    
    FusedHidden --> FusedLinear
    FusedLinear --> FusedLogprob
    FusedLogprob --> FusedLoss
    
    Config --> FusedLinear
    ZeRO3 --> FusedLinear
```

**Fused LM Head**: Shows how the fused implementation avoids materializing the full logits tensor by directly computing target token log probabilities.

**Implementation**:
- Usage in `SFTLearner.model_forward()`: [oat/learners/sft.py:220-249]()
- Configuration: `use_fused_lm_head=True` in `OATArgs`
- Memory savings: ~10x reduction in forward pass memory for large vocabularies (50K-150K tokens)

**Sources**: [oat/learners/sft.py:220-249]()

---

## Model Saving and Loading with LoRA

Special handling for LoRA models during checkpointing:

```mermaid
graph TB
    subgraph "Saving Process"
        SaveCall["strategy.save_model()"]
        Unwrap["_unwrap_model()<br/>Get base model"]
        CheckPeft["isinstance(model, PeftModel)?"]
        PeftSave["save_pretrained()<br/>Only adapter weights"]
        FullSave["save_pretrained()<br/>Full model weights"]
        StateDict["_consolidated_16bit_state_dict()<br/>for ZeRO-3"]
    end
    
    subgraph "Checkpoint Rotation"
        CheckNum["len(subdirs) > max_num?"]
        CheckSize["total_size > max_mem?"]
        Delete["shutil.rmtree(oldest_dir)"]
    end
    
    subgraph "LoRA-Specific"
        AdapterBin["adapter_model.bin"]
        AdapterConfig["adapter_config.json"]
        RemoveSafe["Remove adapter_model.safetensors<br/>if ZeRO-3"]
    end
    
    SaveCall --> Unwrap
    Unwrap --> CheckPeft
    CheckPeft -->|Yes| PeftSave
    CheckPeft -->|No| FullSave
    FullSave --> StateDict
    
    SaveCall --> CheckNum
    CheckNum -->|Yes| Delete
    SaveCall --> CheckSize
    CheckSize -->|Yes| Delete
    
    PeftSave --> AdapterBin
    PeftSave --> AdapterConfig
    StateDict --> RemoveSafe
```

**Model Checkpointing**: Shows the special handling for LoRA models, which only save adapter weights, and the checkpoint rotation logic that prevents disk overflow.

**Key Functions**:
- `DeepspeedStrategy.save_model()`: [oat/utils/deepspeed.py:468-576]() - Main save logic
- `DeepspeedStrategy.save_ckpt()`: [oat/utils/deepspeed.py:684-729]() - DeepSpeed checkpoint format
- `DeepspeedStrategy.load_ckpt()`: [oat/utils/deepspeed.py:731-752]() - Load checkpoint

**Configuration**:
- `max_num`: Maximum number of checkpoints to keep (default: 3)
- `max_mem`: Maximum disk space in GB (default: 1000)

**Sources**: [oat/utils/deepspeed.py:468-576](), [oat/utils/deepspeed.py:548-558]()

---

## CPU Offloading Configuration

DeepSpeed supports offloading parameters and optimizer states to CPU memory:

| Offload Type | Configuration | Memory Impact | Performance Impact |
|--------------|---------------|---------------|-------------------|
| **No Offload** | `model_offload=False`<br/>`adam_offload=False` | All on GPU | Fastest |
| **Optimizer Offload** | `model_offload=False`<br/>`adam_offload=True` | ~50% GPU memory reduction | ~10-20% slower |
| **Full Offload** | `model_offload=True`<br/>`adam_offload=True` | ~80% GPU memory reduction | ~40-60% slower |

**Offload Device Selection**: [oat/utils/deepspeed.py:80-87]()
```python
device = "cpu" if offload else "none"
zero_opt_dict = {
    "offload_param": {"device": device},
    "offload_optimizer": {
        "device": "cpu" if adam_offload else "none",
        "pin_memory": True,
    },
}
```

**Optimizer Selection**: [oat/utils/deepspeed.py:267-274]()
```python
AdamOptimizer = DeepSpeedCPUAdam if self.adam_offload else FusedAdam
```

**Use Cases**:
- **Optimizer Offload**: Training 7B-13B models on 24GB GPUs
- **Full Offload**: Training 30B+ models on 24GB GPUs with LoRA
- **No Offload**: Maximum speed when GPU memory is sufficient

**Sources**: [oat/utils/deepspeed.py:66-128](), [oat/utils/deepspeed.py:267-274]()

---

## Best Practices for Advanced Features

### Memory Optimization Strategy

Choose optimization techniques based on your model size and hardware:

```mermaid
graph TD
    Start["Model Size?"]
    Small["< 7B parameters"]
    Medium["7B - 13B parameters"]
    Large["13B - 30B parameters"]
    VeryLarge["> 30B parameters"]
    
    SmallOpt["Standard training<br/>ZeRO-2<br/>bf16"]
    MediumOpt["ZeRO-2<br/>Gradient checkpointing<br/>Optional: LoRA rank 64"]
    LargeOpt["ZeRO-3<br/>Gradient checkpointing<br/>LoRA rank 32-64<br/>Optional: CPU offload"]
    VeryLargeOpt["ZeRO-3<br/>Full CPU offload<br/>LoRA rank 16-32<br/>4-bit quantization<br/>Activation offloading"]
    
    Start --> Small
    Start --> Medium
    Start --> Large
    Start --> VeryLarge
    
    Small --> SmallOpt
    Medium --> MediumOpt
    Large --> LargeOpt
    VeryLarge --> VeryLargeOpt
```

**Memory Optimization Decision Tree**: Recommended configuration based on model size and available GPU memory.

### LoRA Configuration Guidelines

| Model Size | Recommended Rank | Target Modules | Training Time Impact |
|-----------|------------------|----------------|---------------------|
| 7B | 64-128 | `["q_proj", "v_proj", "k_proj", "o_proj"]` | ~1.2x slower |
| 13B | 32-64 | `["q_proj", "v_proj", "k_proj", "o_proj"]` | ~1.3x slower |
| 30B+ | 16-32 | `["q_proj", "v_proj"]` | ~1.4x slower |

**Alpha Setting**: Typically set `lora_alpha = lora_rank` for balanced scaling.

### Combining Optimizations

Recommended combinations for different scenarios:

**Scenario 1: Maximum Speed (GPU memory available)**
```python
zero_stage=2
gradient_checkpointing=False
lora_rank=0
model_offload=False
adam_offload=False
```

**Scenario 2: Balanced (7B-13B models, 24GB GPU)**
```python
zero_stage=2
gradient_checkpointing=True
lora_rank=64
model_offload=False
adam_offload=False
```

**Scenario 3: Maximum Memory Efficiency (30B+ models, 24GB GPU)**
```python
zero_stage=3
gradient_checkpointing=True
lora_rank=32
model_offload=True
adam_offload=True
activation_offloading=True
use_fused_lm_head=True
load_in_4bit=True
```

**Sources**: [oat/utils/deepspeed.py:49-63](), [oat/model.py:40-126]()

---

## Next Steps

For detailed information on specific advanced topics:
- **[LoRA Training](#7.1)**: Configuration, weight synchronization, and best practices
- **[Memory Optimization](#7.2)**: Deep dive into each optimization technique
- **[Custom Actor and Learner Implementation](#7.3)**: Step-by-step guide to extending the framework

For configuration reference, see [OATArgs Reference](#5.1).

For distributed training setup, see [Distributed Training with DeepSpeed](#4.1).

**Sources**: [oat/utils/deepspeed.py:1-764](), [oat/model.py:1-348](), [oat/learners/sft.py:1-281]()

---

