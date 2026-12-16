# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tutorial/README.md](tutorial/README.md)

</details>



## Purpose and Scope

FlashRL is a quantized rollout acceleration system designed to enable efficient reinforcement learning training by patching vLLM inference engines to support quantized model rollout generation with accurate parameter synchronization. This document provides a high-level architectural overview of FlashRL's core components and integration patterns.

For detailed installation and setup procedures, see [Installation and Setup](#3.1). For comprehensive CLI command reference, see [CLI Commands](#3.2). For troubleshooting and verification procedures, see [Installation Verification](#4.2).

## System Integration Overview

FlashRL operates as a middleware layer between RL training frameworks (VeRL, OpenRLHF) and the vLLM inference engine. The system addresses the critical challenge of maintaining quantized model consistency across the standard RL training cycle of rollout generation, gradient computation, and parameter updates.

### FlashRL in the RL Training Pipeline

```mermaid
graph TB
    subgraph "RL Training Framework"
        RLFramework["RL Framework<br/>(VeRL/OpenRLHF)"]
        GradEngine["Gradient Engine<br/>(FSDP)"]
        Optimizer["Parameter Optimizer"]
    end
    
    subgraph "FlashRL Middleware"
        VLLMPatcher["vllm_patch.py<br/>LLM Patching"]
        QuantEngine["flash_quantization.py<br/>Quantization Engine"]
        ConfigSystem["configs/<br/>Configuration System"]
    end
    
    subgraph "Inference Layer" 
        VLLM["vLLM Engine<br/>LLM Class"]
        LoadWeights["load_weights()"]
        LogProb["logprob computation"]
    end
    
    subgraph "Control Layer"
        EnvVars["Environment Variables<br/>FLASHRL_CONFIG"]
        CLITools["commands.py<br/>CLI Tools"]
        ConfigFiles["YAML Config Files"]
    end
    
    RLFramework -->|"rollout requests"| VLLM
    VLLM -->|"generated rollouts"| RLFramework
    RLFramework -->|"gradients"| GradEngine
    GradEngine -->|"parameter updates"| Optimizer
    Optimizer -->|"updated parameters"| VLLM
    
    VLLMPatcher -.->|"patches"| VLLM
    VLLMPatcher -.->|"intercepts"| LoadWeights
    VLLMPatcher -.->|"modifies"| LogProb
    QuantEngine -->|"quantization logic"| VLLMPatcher
    ConfigSystem -->|"quantization profiles"| QuantEngine
    
    EnvVars -->|"runtime control"| VLLMPatcher
    CLITools -->|"generates"| ConfigFiles
    CLITools -->|"creates profiles"| ConfigSystem
    ConfigFiles -->|"configuration"| VLLMPatcher
```

**FlashRL Integration Architecture**

Sources: [tutorial/README.md:9-22](), [README.md:21-61]()

## Core Components Architecture

FlashRL's architecture consists of four primary components that work together to enable quantized RL training:

### Component Interaction Model

```mermaid
graph TD
    subgraph "CLI Interface Layer"
        ProfileCmd["flashrl profile"]
        SetupCmd["flashrl setup"] 
        CleanCmd["flashrl clean"]
    end
    
    subgraph "Configuration Management"
        ProfileFiles["*.pt Profile Files"]
        YAMLConfigs["*.yaml Config Files"]
        EnvControl["FLASHRL_CONFIG<br/>Environment Variable"]
    end
    
    subgraph "Runtime Patching System"
        LLMPatch["patch_vllm_llm()<br/>LLM.__init__ patcher"]
        WeightPatch["load_weights()<br/>4-step loading process"]
        ProcessPatch["process_weights_after_loading()<br/>metadata recording"]
        LogProbPatch["logprob patching<br/>FP32 precision control"]
    end
    
    subgraph "Quantization Engine"
        QuantFunctions["quantization functions<br/>int8_quantize, fp8_quantize"]
        StateManager["Record1/Record2<br/>state management"]
        MetadataTracker["weight metadata<br/>preservation system"]
    end
    
    ProfileCmd -->|"creates"| ProfileFiles
    SetupCmd -->|"generates"| YAMLConfigs
    ProfileFiles -->|"consumed by"| SetupCmd
    YAMLConfigs -->|"loaded via"| EnvControl
    
    EnvControl -->|"triggers"| LLMPatch
    LLMPatch -->|"enables"| WeightPatch
    LLMPatch -->|"enables"| ProcessPatch
    LLMPatch -->|"enables"| LogProbPatch
    
    WeightPatch -->|"uses"| QuantFunctions
    WeightPatch -->|"manages"| StateManager
    ProcessPatch -->|"updates"| MetadataTracker
    StateManager -->|"preserves for"| MetadataTracker
```

**FlashRL Core Component Architecture**

Sources: [flash_rl/commands.py](), [flash_rl/vllm_patch.py](), [flash_rl/flash_quantization.py](), [tutorial/README.md:33-48]()

## Quantization Strategy Support

FlashRL supports multiple quantization strategies with varying complexity levels and configuration requirements:

| Strategy | Environment Config | Profile Required | vLLM Support | Use Case |
|----------|-------------------|------------------|--------------|----------|
| FP8 Online | `FLASHRL_CONFIG=fp8` | No | Native | Production FP8 quantization |
| BF16 LogProb | `FLASHRL_CONFIG=bf16` | No | Enhanced | Precision logprob extraction |
| INT8 Custom | `FLASHRL_CONFIG=config.yaml` | Yes | Patched | Custom INT8 quantization |
| FP8 Channel | `FLASHRL_CONFIG=config.yaml` | Yes | Patched | Channel-wise FP8 quantization |

### Quantization Implementation Paths

```mermaid
graph TD
    subgraph "Simple Modes"
        FP8Simple["fp8<br/>Native vLLM FP8"]
        BF16Simple["bf16<br/>LogProb Only"]
    end
    
    subgraph "Advanced Modes"
        INT8Custom["int8<br/>Custom Quantization"]
        FP8Channel["fp8_channel<br/>Channel-wise FP8"]
    end
    
    subgraph "Implementation Components"
        NativeVLLM["vLLM Native<br/>Quantization Support"]
        FlashRLPatching["FlashRL Patching<br/>Custom Logic"]
        ProfileGeneration["Profile Generation<br/>flashrl profile command"]
        ConfigGeneration["Config Generation<br/>flashrl setup command"]
    end
    
    FP8Simple -->|"uses"| NativeVLLM
    BF16Simple -->|"enhances"| NativeVLLM
    
    INT8Custom -->|"requires"| ProfileGeneration
    FP8Channel -->|"requires"| ProfileGeneration
    ProfileGeneration -->|"feeds"| ConfigGeneration
    ConfigGeneration -->|"enables"| FlashRLPatching
    INT8Custom -->|"uses"| FlashRLPatching
    FP8Channel -->|"uses"| FlashRLPatching
```

**Quantization Strategy Implementation Matrix**

Sources: [README.md:66-89](), [README.md:94-100]()

## Runtime Workflow Overview

The FlashRL system operates through a two-phase workflow: setup phase for configuration generation and runtime phase for transparent quantized inference:

### Complete FlashRL Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "commands.py<br/>CLI Interface"
    participant Files as "Config Files<br/>*.pt, *.yaml"
    participant Env as "Environment<br/>FLASHRL_CONFIG"
    participant Patcher as "vllm_patch.py<br/>Runtime Patcher"
    participant vLLM as "vLLM LLM Class"
    participant QuantEngine as "flash_quantization.py"
    
    Note over User,QuantEngine: Setup Phase (Optional for fp8/bf16)
    User->>CLI: "flashrl profile -m model -qm quantized_model"
    CLI->>Files: "Generate profile.pt"
    User->>CLI: "flashrl setup -p profile.pt -o config.yaml" 
    CLI->>Files: "Generate YAML configuration"
    
    Note over User,QuantEngine: Runtime Phase
    User->>Env: "export FLASHRL_CONFIG=config.yaml"
    User->>vLLM: "Launch RL training (via framework)"
    vLLM->>Patcher: "LLM.__init__() called"
    Patcher->>Env: "Check FLASHRL_CONFIG value"
    Patcher->>Files: "Load quantization configuration"
    Patcher->>vLLM: "Apply patches to load_weights()"
    Patcher->>QuantEngine: "Initialize quantization functions"
    
    Note over vLLM,QuantEngine: Training Loop
    vLLM->>Patcher: "load_weights() with updated parameters"
    Patcher->>QuantEngine: "4-step weight loading process"
    QuantEngine->>vLLM: "Quantized weights in correct memory layout"
    vLLM->>vLLM: "Generate quantized rollouts"
```

**FlashRL End-to-End Workflow**

Sources: [tutorial/README.md:42-48](), [README.md:26-61]()

## Key Technical Innovations

FlashRL addresses the fundamental challenge in quantized RL training through several technical innovations:

### Memory Layout Preservation System

The core innovation involves a sophisticated state management system implemented in `vllm_patch.py` that maintains quantized model properties across parameter updates:

- **Record1**: Baseline state capture during model initialization
- **Record2**: Current state tracking for each weight update cycle  
- **4-step loading process**: Reset → Fresh Load → Restore → Update pattern
- **Metadata preservation**: Maintains tensor properties required for optimized CUDA kernels

### Environment-Based Control System

FlashRL uses a clean environment variable interface (`FLASHRL_CONFIG`) that enables plug-and-play integration without requiring code modifications to existing RL training scripts.

Sources: [tutorial/README.md:50-66](), [tutorial/README.md:37-48]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/__init__.py](flash_rl/__init__.py)
- [flash_rl/vllm_patch.py](flash_rl/vllm_patch.py)

</details>



This document provides a comprehensive technical overview of FlashRL's internal architecture and core components. FlashRL operates as a middleware system that dynamically patches vLLM to enable quantized inference during reinforcement learning training workflows.

For information about using FlashRL's CLI tools and configuration options, see [CLI Commands](#3.2) and [Configuration System](#3.3). For details about specific quantization methods and profiling, see [Quantization Engine](#2.2).

## System Overview

FlashRL's architecture is designed around runtime patching of vLLM components to inject quantization-aware behavior without requiring modifications to upstream RL training frameworks. The system activates automatically when the `FLASHRL_CONFIG` environment variable is detected.

### Core Components

```mermaid
graph TB
    subgraph "FlashRL Core Components"
        INIT["__init__.py<br/>Entry Point"]
        PATCH_MODULE["vllm_patch.py<br/>Patching Engine"]
        QUANT_MODULE["flash_quantization.py<br/>Quantization Functions"]
        CONFIG_MODULE["configs/<br/>Configuration System"]
    end
    
    subgraph "vLLM Target Components"
        LLM_CLASS["vllm.LLM"]
        LOADER["model_executor.model_loader"]
        SAMPLER["v1.sample.sampler.Sampler"]
        EMBEDDING["vocab_parallel_embedding"]
    end
    
    subgraph "Patching Functions"
        PATCH_LLM["patch_vllm_llm()"]
        PATCH_WEIGHTS["patch_vllm_process_weights_after_loading()"]
        PATCH_LOGPROB["patch_vllm_logprob_compute()"]
        PATCH_LMHEAD["patch_vllm_lmhead_to_fp32()"]
    end
    
    INIT -->|"imports and calls"| PATCH_MODULE
    PATCH_MODULE -->|"implements"| PATCH_LLM
    PATCH_MODULE -->|"implements"| PATCH_WEIGHTS
    PATCH_MODULE -->|"implements"| PATCH_LOGPROB
    PATCH_MODULE -->|"implements"| PATCH_LMHEAD
    
    PATCH_LLM -.->|"modifies"| LLM_CLASS
    PATCH_WEIGHTS -.->|"modifies"| LOADER
    PATCH_LOGPROB -.->|"modifies"| SAMPLER
    PATCH_LMHEAD -.->|"modifies"| EMBEDDING
    
    PATCH_MODULE -->|"uses"| QUANT_MODULE
    PATCH_MODULE -->|"loads"| CONFIG_MODULE
```

**Sources:** [flash_rl/__init__.py:43-63](), [flash_rl/vllm_patch.py:357-547]()

## Patching System Architecture

FlashRL's patching system operates by replacing key methods in vLLM classes with enhanced versions that support quantized operations and state management.

### Method Interception Strategy

```mermaid
graph LR
    subgraph "Original vLLM Methods"
        ORIG_INIT["LLM.__init__"]
        ORIG_LOAD["model.load_weights"]
        ORIG_PROCESS["_process_weights_after_loading"]
        ORIG_FORWARD["Sampler.forward"]
    end
    
    subgraph "FlashRL Patches"
        HACK_INIT["hacked_init_"]
        HACK_LOAD["hacked_load_weights"]
        HACK_PROCESS["hacked_process_weights_after_loading"]
        HACK_FORWARD["hacked_logprob_forward"]
    end
    
    subgraph "Backup Storage"
        BACKUP_INIT["beforeflashrl__init__"]
        BACKUP_LOAD["beforeflashrl_load_weights"]
        BACKUP_PROCESS["beforeflashrl_process_weights_after_loading"]
        BACKUP_FORWARD["beforeflashrl_forward"]
    end
    
    ORIG_INIT -->|"backed up to"| BACKUP_INIT
    ORIG_LOAD -->|"backed up to"| BACKUP_LOAD
    ORIG_PROCESS -->|"backed up to"| BACKUP_PROCESS
    ORIG_FORWARD -->|"backed up to"| BACKUP_FORWARD
    
    HACK_INIT -.->|"replaces"| ORIG_INIT
    HACK_LOAD -.->|"replaces"| ORIG_LOAD
    HACK_PROCESS -.->|"replaces"| ORIG_PROCESS
    HACK_FORWARD -.->|"replaces"| ORIG_FORWARD
    
    HACK_INIT -->|"calls"| BACKUP_INIT
    HACK_LOAD -->|"calls"| BACKUP_LOAD
    HACK_PROCESS -->|"calls"| BACKUP_PROCESS
    HACK_FORWARD -->|"calls"| BACKUP_FORWARD
```

The patching system follows a consistent pattern where original methods are preserved with a `beforeflashrl_` prefix before being replaced. This allows the patches to delegate to original functionality while adding quantization-aware behavior.

**Sources:** [flash_rl/vllm_patch.py:359-362](), [flash_rl/vllm_patch.py:452-454](), [flash_rl/vllm_patch.py:41-44]()

### Primary Patching Functions

| Function | Target Component | Purpose |
|----------|------------------|---------|
| `patch_vllm_llm()` | `vllm.LLM.__init__` | Intercepts LLM initialization to inject quantization configuration and weight loading patches |
| `patch_vllm_process_weights_after_loading()` | `model_loader._process_weights_after_loading` | Records weight metadata and loader attributes for reconstruction during parameter updates |
| `patch_vllm_logprob_compute()` | `v1.sample.sampler.Sampler.forward` | Forces FP32 precision for logprob computation to maintain numerical stability |
| `patch_vllm_lmhead_to_fp32()` | `VocabParallelEmbedding.__init__` | Ensures vocabulary embeddings operate in FP32 precision |

**Sources:** [flash_rl/vllm_patch.py:357-547](), [flash_rl/vllm_patch.py:36-123](), [flash_rl/vllm_patch.py:246-325](), [flash_rl/vllm_patch.py:124-217]()

## Runtime Execution Flow

The FlashRL system activates during vLLM initialization and maintains control throughout the model's lifecycle, particularly during parameter updates.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant INIT as "__init__.py"
    participant PATCH as "vllm_patch.py"
    participant VLLM as "vLLM Components"
    participant CONFIG as "load_flashrl_config()"
    
    Note over ENV,CONFIG: "Conditional Activation"
    ENV->>INIT: "FLASHRL_CONFIG detected"
    INIT->>PATCH: "patch_vllm_process_weights_after_loading()"
    PATCH->>VLLM: "Replace _process_weights_after_loading"
    INIT->>PATCH: "patch_vllm_llm()"
    PATCH->>VLLM: "Replace LLM.__init__"
    
    Note over ENV,CONFIG: "LLM Instantiation"
    VLLM->>PATCH: "hacked_init_() called"
    PATCH->>CONFIG: "Load configuration"
    CONFIG-->>PATCH: "Config data + quantization profile"
    PATCH->>VLLM: "Call original __init__"
    PATCH->>VLLM: "Inject hacked_load_weights"
```

**Sources:** [flash_rl/__init__.py:43-54](), [flash_rl/vllm_patch.py:364-442](), [flash_rl/vllm_patch.py:332-355]()

## State Management System

FlashRL maintains sophisticated state management to preserve quantization metadata across parameter updates, which is essential for RL training where models are continuously updated.

### Weight Metadata Recording

The system records critical weight attributes during initial loading to enable proper reconstruction during parameter updates:

```mermaid
graph TD
    subgraph "Weight Metadata Storage"
        REBUILD_KEYS["hacked_original_weights_rebuild_keys<br/>{name: (shape, stride, dtype, nbytes)}"]
        RECORDED_LOADER["hacked_recorded_loader<br/>{loader_type: {name: loader_func}}"]
        MODULE_ATTRS["flash_rl_module_attribute_to_preserve<br/>[]"]
    end
    
    subgraph "Recorded Loader Attributes"
        WEIGHT_LOADER["weight_loader"]
        LOAD_QKV["load_qkv_weight"]
        LOAD_ROW["load_row_parallel_weight"]
        LOAD_MERGED["load_merged_column_weight"]
        OUTPUT_DIM["output_dim"]
        INPUT_DIM["input_dim"]
        ASSERT_LOAD["_assert_and_load"]
    end
    
    subgraph "Process Phases"
        RECORD_PHASE["Recording Phase<br/>process_weights_after_loading"]
        RESTORE_PHASE["Restoration Phase<br/>hacked_load_weights"]
    end
    
    RECORD_PHASE -->|"captures"| REBUILD_KEYS
    RECORD_PHASE -->|"captures"| RECORDED_LOADER
    
    RECORDED_LOADER -->|"contains"| WEIGHT_LOADER
    RECORDED_LOADER -->|"contains"| LOAD_QKV
    RECORDED_LOADER -->|"contains"| LOAD_ROW
    RECORDED_LOADER -->|"contains"| LOAD_MERGED
    RECORDED_LOADER -->|"contains"| OUTPUT_DIM
    RECORDED_LOADER -->|"contains"| INPUT_DIM
    RECORDED_LOADER -->|"contains"| ASSERT_LOAD
    
    RESTORE_PHASE -->|"uses"| REBUILD_KEYS
    RESTORE_PHASE -->|"uses"| RECORDED_LOADER
    RESTORE_PHASE -->|"preserves"| MODULE_ATTRS
```

**Sources:** [flash_rl/vllm_patch.py:27-35](), [flash_rl/vllm_patch.py:67-87](), [flash_rl/vllm_patch.py:474-484]()

### Parameter Update Lifecycle

The `hacked_load_weights` function implements a complex 4-step process to maintain quantization consistency:

1. **State Preservation**: Backup current parameter data and module attributes
2. **Structure Reconstruction**: Restore original tensor shapes and loader attributes  
3. **Quantized Loading**: Apply quantization during weight loading
4. **Memory Management**: Restore parameter layout and clean up temporary data

**Sources:** [flash_rl/vllm_patch.py:455-527]()

## Configuration Integration

FlashRL's configuration system supports multiple quantization strategies through a unified interface that integrates with the patching system.

### Configuration Loading Pipeline

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV_VAR["FLASHRL_CONFIG<br/>Environment Variable"]
        SIMPLE_MODES["'bf16', 'fp8', 'fp8_vllm'<br/>Built-in Modes"]
        YAML_FILES["*.yaml<br/>Custom Configuration"]
        HF_REMOTE["user/repo/config.yaml<br/>HuggingFace Hub"]
    end
    
    subgraph "Processing Pipeline"
        LOAD_CONFIG["load_flashrl_config()"]
        GET_DEFAULT["get_default_config()"]
        YAML_LOAD["yaml.safe_load()"]
        HF_DOWNLOAD["hf_hub_download()"]
    end
    
    subgraph "Configuration Application"
        OVERRIDE_KWARGS["Override vLLM kwargs"]
        LOAD_PROFILE["Load quantization profile"]
        SET_ATTRIBUTES["Set module attributes"]
    end
    
    ENV_VAR -->|"points to"| SIMPLE_MODES
    ENV_VAR -->|"points to"| YAML_FILES
    ENV_VAR -->|"points to"| HF_REMOTE
    
    SIMPLE_MODES -->|"uses"| GET_DEFAULT
    YAML_FILES -->|"uses"| YAML_LOAD
    HF_REMOTE -->|"uses"| HF_DOWNLOAD
    
    GET_DEFAULT --> LOAD_CONFIG
    YAML_LOAD --> LOAD_CONFIG
    HF_DOWNLOAD --> LOAD_CONFIG
    
    LOAD_CONFIG --> OVERRIDE_KWARGS
    LOAD_CONFIG --> LOAD_PROFILE
    LOAD_CONFIG --> SET_ATTRIBUTES
```

The configuration system automatically handles both simple built-in modes and complex custom configurations, including remote loading from HuggingFace repositories.

**Sources:** [flash_rl/vllm_patch.py:332-355](), [flash_rl/vllm_patch.py:389-431](), [flash_rl/vllm_patch.py:403-407]()

## Precision Control System

FlashRL implements multiple precision control mechanisms to maintain numerical stability during quantized inference:

| Component | Method | Implementation |
|-----------|--------|----------------|
| Logprob Computation | Force FP32 | `Sampler.forward` replacement with `logits.to(torch.float32)` |
| Vocabulary Embeddings | Force FP32 weights | `VocabParallelEmbedding.__init__` modification |
| Embedding Forward Pass | FP32 computation | `UnquantizedEmbeddingMethod.apply` enhancement |
| KV Cache Scaling | Default scale values | `BaseKVCacheMethod.process_weights_after_loading` injection |

**Sources:** [flash_rl/vllm_patch.py:254-260](), [flash_rl/vllm_patch.py:138-151](), [flash_rl/vllm_patch.py:197-205](), [flash_rl/vllm_patch.py:100-112]()

The precision control system ensures that critical numerical operations maintain high precision even when the underlying model uses quantized weights, which is essential for stable RL training dynamics.

---

# Page: vLLM Patching System

# vLLM Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/vllm_patch.py](flash_rl/vllm_patch.py)
- [tutorial/README.md](tutorial/README.md)

</details>



The vLLM Patching System is the core mechanism through which FlashRL enables quantized inference and parameter updates in RL training pipelines. This system dynamically modifies vLLM's behavior at runtime to preserve quantization properties during model parameter updates, which is essential for maintaining performance benefits throughout the RL training cycle.

For information about quantization algorithms and profiling, see [Quantization Engine](#2.2). For configuration of patching behavior, see [Configuration System](#3.3).

## Purpose and Core Challenge

The fundamental challenge addressed by this patching system is parameter update synchronization in quantized models. While vLLM natively supports quantized inference, it lacks support for preserving quantization properties when model parameters are updated during RL training.

```mermaid
graph TB
    subgraph "RL Training Cycle"
        ROLLOUT["Rollout Generation<br/>(vLLM)"]
        GRADIENT["Gradient Computation<br/>(FSDP)"]
        UPDATE["Parameter Updates<br/>(Optimizer)"]
    end
    
    subgraph "vLLM Native Support"
        QUANT_INFERENCE["✅ Quantized Inference"]
        PARAM_SYNC["❌ Quantized Parameter Updates"]
    end
    
    subgraph "FlashRL Patching Solution"
        PATCH_INIT["patch_vllm_llm()"]
        PATCH_WEIGHTS["4-Step Weight Loading"]
        PATCH_PRECISION["FP32 Precision Control"]
    end
    
    ROLLOUT --> GRADIENT
    GRADIENT --> UPDATE
    UPDATE --> ROLLOUT
    
    ROLLOUT -.-> QUANT_INFERENCE
    UPDATE -.-> PARAM_SYNC
    
    PARAM_SYNC --> PATCH_INIT
    PATCH_INIT --> PATCH_WEIGHTS
    PATCH_WEIGHTS --> PATCH_PRECISION
```

**Sources:** [tutorial/README.md:24-31](), [flash_rl/vllm_patch.py:357-546]()

## Patching Architecture Overview

The patching system operates through runtime monkey-patching of vLLM classes and methods. The system maintains backward compatibility by storing original function references before applying patches.

```mermaid
graph TD
    subgraph "vLLM Original Classes"
        LLM_CLASS["vllm.LLM"]
        SAMPLER_CLASS["vllm.v1.sample.sampler.Sampler"]
        VOCAB_CLASS["VocabParallelEmbedding"]
        LOADER_MODULE["vllm.model_executor.model_loader.loader"]
    end
    
    subgraph "FlashRL Patch Functions"
        PATCH_LLM["patch_vllm_llm()"]
        PATCH_SAMPLER["patch_vllm_logprob_compute()"]
        PATCH_VOCAB["patch_vllm_lmhead_to_fp32()"]
        PATCH_LOADER["patch_vllm_process_weights_after_loading()"]
    end
    
    subgraph "Backup Storage"
        BACKUP_INIT["beforeflashrl__init__"]
        BACKUP_FORWARD["beforeflashrl_forward"]
        BACKUP_APPLY["beforeflashrl_apply"]
        BACKUP_PROCESS["beforeflashrl_process_weights_after_loading"]
    end
    
    PATCH_LLM -.->|"modifies"| LLM_CLASS
    PATCH_SAMPLER -.->|"modifies"| SAMPLER_CLASS
    PATCH_VOCAB -.->|"modifies"| VOCAB_CLASS
    PATCH_LOADER -.->|"modifies"| LOADER_MODULE
    
    PATCH_LLM --> BACKUP_INIT
    PATCH_SAMPLER --> BACKUP_FORWARD
    PATCH_VOCAB --> BACKUP_APPLY
    PATCH_LOADER --> BACKUP_PROCESS
```

**Sources:** [flash_rl/vllm_patch.py:357-546](), [flash_rl/vllm_patch.py:246-324](), [flash_rl/vllm_patch.py:124-216](), [flash_rl/vllm_patch.py:36-122]()

## Core Patches

### LLM Initialization Patch

The primary patch modifies `vllm.LLM.__init__` to intercept model creation and inject quantization-aware weight loading capabilities.

| Component | Original Function | Patched Function | Purpose |
|-----------|------------------|------------------|----------|
| LLM Class | `vllm.LLM.__init__` | `hacked_init_` | Configuration loading and weight loader replacement |
| Model Object | `model.load_weights` | `hacked_load_weights` | 4-step quantization-aware loading |

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant LLM as "vllm.LLM"
    participant PATCH as "hacked_init_"
    participant CONFIG as "load_flashrl_config()"
    participant MODEL as "vllm_model"
    
    USER->>LLM: "__init__(model='...', **kwargs)"
    LLM->>PATCH: "Intercepted initialization"
    PATCH->>CONFIG: "Load FLASHRL_CONFIG"
    CONFIG-->>PATCH: "config_data"
    PATCH->>MODEL: "Replace load_weights method"
    PATCH->>LLM: "original_init(model, **kwargs)"
    LLM-->>USER: "Patched LLM instance"
```

**Sources:** [flash_rl/vllm_patch.py:357-546](), [flash_rl/vllm_patch.py:332-355]()

### Weight Loading Patch

The weight loading patch implements a sophisticated 4-step process to preserve quantization properties during parameter updates.

```mermaid
graph TD
    subgraph "4-Step Weight Loading Process"
        STEP1["Step 1: Record Current State<br/>hacked_data_dict[name] = p.data"]
        STEP2["Step 2: Reset to Baseline<br/>torch.empty(shape, dtype=dtype)"]
        STEP3["Step 3: Fresh Load<br/>original_load_weights(flash_quantize_fn(...))"]
        STEP4["Step 4: Restore and Update<br/>hacked_data_dict[name].copy_(trided_data)"]
    end
    
    subgraph "State Management"
        RECORD1["hacked_original_weights_rebuild_keys<br/>(shape, stride, dtype, nbytes)"]
        RECORD2["hacked_recorded_loader<br/>(weight_loader, load_qkv_weight, ...)"]
        CURRENT["hacked_data_dict<br/>(current parameter states)"]
    end
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    
    RECORD1 -.->|"guides"| STEP2
    RECORD2 -.->|"restores"| STEP2
    STEP1 -.->|"creates"| CURRENT
    CURRENT -.->|"used by"| STEP4
```

**Sources:** [flash_rl/vllm_patch.py:455-527](), [tutorial/README.md:42-48]()

### Process Weights After Loading Patch

This patch captures weight metadata and loader functions during the initial weight processing phase.

```mermaid
graph LR
    subgraph "Weight Metadata Recording"
        ORIGINAL["original_weights<br/>dict(model.named_parameters())"]
        REBUILD["hacked_original_weights_rebuild_keys<br/>{name: (shape, stride, dtype, nbytes)}"]
        LOADER["hacked_recorded_loader<br/>{key: {name: loader_function}}"]
    end
    
    subgraph "Recorded Loader Keys"
        KEYS["recorded_loader_keys:<br/>weight_loader<br/>load_qkv_weight<br/>load_row_parallel_weight<br/>load_merged_column_weight<br/>output_dim<br/>input_dim<br/>_assert_and_load"]
    end
    
    ORIGINAL --> REBUILD
    ORIGINAL --> LOADER
    KEYS -.->|"defines"| LOADER
```

**Sources:** [flash_rl/vllm_patch.py:36-122](), [flash_rl/vllm_patch.py:27-35]()

### Precision Control Patches

FlashRL applies precision control patches to ensure FP32 computation in critical paths.

| Patch Target | Method | Purpose | Implementation |
|--------------|--------|---------|----------------|
| `VocabParallelEmbedding` | `__init__` and `forward` | Force FP32 weights in language model head | [vllm_patch.py:124-216]() |
| `UnquantizedEmbeddingMethod` | `apply` | FP32 computation for embeddings | [vllm_patch.py:192-214]() |
| `Sampler` | `forward` | FP32 logits for sampling | [vllm_patch.py:246-324]() |

```mermaid
graph TD
    subgraph "FP32 Precision Flow"
        LOGITS["logits.to(torch.float32)"]
        TEMP["apply_temperature()"]
        TOPK["apply_top_k_top_p()"]
        SAMPLE["sampling/greedy selection"]
        LOGPROBS["compute_logprobs()"]
    end
    
    subgraph "Embedding Precision"
        EMBED_IN["x.to(dtype=torch.float32)"]
        EMBED_OUT["result.to(original_type)"]
    end
    
    LOGITS --> TEMP
    TEMP --> TOPK
    TOPK --> SAMPLE
    SAMPLE --> LOGPROBS
    
    EMBED_IN --> EMBED_OUT
```

**Sources:** [flash_rl/vllm_patch.py:254-309](), [flash_rl/vllm_patch.py:197-205]()

## Configuration Integration

The patching system integrates with FlashRL's configuration system through environment variables and YAML files.

| Configuration Source | Variable | Purpose |
|---------------------|----------|----------|
| Environment | `FLASHRL_CONFIG` | Path to configuration file or preset name |
| Environment | `FLASHRL_TEST_RELOAD` | Test reload functionality |
| Environment | `RANK`, `WORLD_SIZE` | Distributed training support |

```mermaid
graph LR
    subgraph "Configuration Loading"
        ENV["FLASHRL_CONFIG"]
        PRESETS["bf16, fp8, fp8_vllm"]
        FILES["*.yaml files"]
        HUGGINGFACE["HuggingFace Hub"]
    end
    
    subgraph "Configuration Processing"
        LOAD["load_flashrl_config()"]
        SELECT["config_index = dp_rank % config_count"]
        APPLY["Apply to kwargs and model"]
    end
    
    ENV --> LOAD
    PRESETS --> LOAD
    FILES --> LOAD
    HUGGINGFACE --> LOAD
    
    LOAD --> SELECT
    SELECT --> APPLY
```

**Sources:** [flash_rl/vllm_patch.py:332-355](), [flash_rl/vllm_patch.py:389-431]()

## Error Handling and Compatibility

The patching system includes comprehensive error handling and compatibility checks.

### Compatibility Requirements

```mermaid
graph TD
    subgraph "Compatibility Checks"
        V1["envs.VLLM_USE_V1<br/>assert True"]
        LAUNCHER["distributed_executor_backend<br/>== 'external_launcher'"]
        RANK_ENV["RANK and WORLD_SIZE<br/>environment variables"]
    end
    
    subgraph "Error Handling"
        TRY["try/except blocks"]
        LOG["logger.error() calls"]
        STATUS["boolean return values"]
    end
    
    V1 --> TRY
    LAUNCHER --> TRY
    RANK_ENV --> TRY
    
    TRY --> LOG
    TRY --> STATUS
```

### Patch Status Tracking

Each patch function returns a boolean status and logs its state:

- Successful patching: `logger.debug("Successfully patched...")`
- Already patched: `logger.debug("...already patched")`
- Error conditions: `logger.error("Error patching...")`

**Sources:** [flash_rl/vllm_patch.py:374-383](), [flash_rl/vllm_patch.py:539-546](), [flash_rl/vllm_patch.py:315-324]()

---

# Page: Quantization Engine

# Quantization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/configs/__init__.py](flash_rl/configs/__init__.py)
- [flash_rl/flash_quantization.py](flash_rl/flash_quantization.py)

</details>



The Quantization Engine is FlashRL's core component responsible for implementing various quantization strategies, model profiling, and configuration management. It provides the foundation for reducing memory usage and accelerating inference during RL training while maintaining model performance.

For information about how quantization integrates with vLLM through runtime patching, see [vLLM Patching System](#2.1). For practical configuration guidance, see [Configuration System](#3.3).

## Overview

The Quantization Engine supports multiple quantization strategies ranging from simple precision reduction to advanced INT8 and FP8 quantization with custom profiling. Each strategy is implemented through dedicated quantization functions, configuration classes, and profiling methods that work together to optimize model parameters for specific hardware and performance requirements.

## Quantization Strategies and Implementation

FlashRL implements six distinct quantization strategies, each with corresponding configuration classes and quantization functions:

### Quantization Strategy Architecture

```mermaid
graph TD
    subgraph "Strategy Names"
        BF16["bf16"]
        FP8_SIMPLE["fp8 / fp8_vllm"]
        FP8_TENSOR["fp8_tensor"]
        FP8_CHANNEL["fp8_channel"]
        INT8_BASIC["int8 / int8_wo_prune"]
        INT8_PRUNE["int8_prune"]
    end
    
    subgraph "Configuration Classes"
        BF16_CONFIG["BF16Config"]
        FP8_VLLM_CONFIG["FP8vLLMConfig"]
        FP8_TENSOR_CONFIG["FP8TensorConfig"]
        FP8_CHANNEL_CONFIG["FP8ChannelConfig"]
        INT8_CONFIG["Int8Config"]
        INT8_PRUNE_CONFIG["Int8PruneConfig"]
    end
    
    subgraph "Quantization Functions"
        IDENTITY["lambda weights, profile: weights"]
        FLASH_QUANTIZE["flash_quantize"]
        FLASH_QUANTIZE_FP8_TENSOR["flash_quantize_fp8_tensor"]
        FLASH_QUANTIZE_FP8_CHANNEL["flash_quantize_fp8_channel"]
        FLASH_QUANTIZE_WITH_PRUNE["flash_quantize_with_prune"]
    end
    
    BF16 --> BF16_CONFIG
    FP8_SIMPLE --> FP8_VLLM_CONFIG
    FP8_TENSOR --> FP8_TENSOR_CONFIG
    FP8_CHANNEL --> FP8_CHANNEL_CONFIG
    INT8_BASIC --> INT8_CONFIG
    INT8_PRUNE --> INT8_PRUNE_CONFIG
    
    BF16_CONFIG --> IDENTITY
    FP8_SIMPLE --> IDENTITY
    FP8_TENSOR --> FLASH_QUANTIZE_FP8_TENSOR
    FP8_CHANNEL --> FLASH_QUANTIZE_FP8_CHANNEL
    INT8_BASIC --> FLASH_QUANTIZE
    INT8_PRUNE --> FLASH_QUANTIZE_WITH_PRUNE
```

**Sources:** [flash_rl/configs/__init__.py:5-15](), [flash_rl/flash_quantization.py:118-131]()

### Quantization Function Mapping

The `quant_fn_map` dictionary in `get_quantize_fn()` provides the central dispatch mechanism for selecting appropriate quantization functions:

| Strategy | Function | Purpose |
|----------|----------|---------|
| `bf16` | Identity function | No quantization, uses BF16 precision |
| `fp8`, `fp8_vllm` | Identity function | Uses vLLM's native FP8 support |
| `fp8_tensor` | `flash_quantize_fp8_tensor` | Tensor-wise FP8 quantization with vLLM kernels |
| `fp8_channel` | `flash_quantize_fp8_channel` | Per-channel FP8 quantization with vLLM kernels |
| `int8`, `int8_wo_prune` | `flash_quantize` | Standard INT8 quantization |
| `int8_prune` | `flash_quantize_with_prune` | INT8 quantization with dead neuron pruning |

**Sources:** [flash_rl/flash_quantization.py:118-131]()

## Core Quantization Functions

### Linear Quantization (`linear_quantize`)

The `linear_quantize` function implements the fundamental quantization operation used by INT8 strategies:

```mermaid
graph LR
    INPUT["from_p (input tensor)"]
    PROFILE_CHECK{"name in profile?"}
    SCALE_APPLY["Apply input_scale × output_scale"]
    TYPE_CHECK{"profile[name]['type'] == torch.int8?"}
    INT8_QUANT["Round, clamp(-128,127), convert to int8"]
    TYPE_CONVERT["Convert to profile[name]['type']"]
    OUTPUT["Quantized tensor"]
    
    INPUT --> PROFILE_CHECK
    PROFILE_CHECK -->|Yes| SCALE_APPLY
    PROFILE_CHECK -->|No| OUTPUT
    SCALE_APPLY --> TYPE_CHECK
    TYPE_CHECK -->|Yes| INT8_QUANT
    TYPE_CHECK -->|No| TYPE_CONVERT
    INT8_QUANT --> OUTPUT
    TYPE_CONVERT --> OUTPUT
```

**Sources:** [flash_rl/flash_quantization.py:15-24]()

### FP8 Quantization with vLLM Kernels

FlashRL leverages vLLM's optimized CUDA kernels for FP8 quantization:

#### Tensor-wise FP8 (`fp8_quantize_tensor`)
- Uses `torch.ops._C.dynamic_scaled_fp8_quant` for entire tensor scaling
- Produces single scale value applied to all elements
- Generates both quantized weight and scale tensors

#### Channel-wise FP8 (`fp8_quantize_channel`)  
- Uses `torch.ops._C.dynamic_per_token_scaled_fp8_quant` for per-row scaling
- Produces scale tensor with shape `(from_p.shape[0], 1)`
- Provides finer-grained quantization control

**Sources:** [flash_rl/flash_quantization.py:57-116]()

### Dead Neuron Pruning (`flash_quantize_with_prune`)

The INT8 pruning strategy identifies and zeros out dead neurons across layer groups:

```mermaid
graph TD
    INPUT_WEIGHTS["weights (dict)"]
    QUANTIZE["Apply linear_quantize to each tensor"]
    LAYERNORM_SCAN["Scan for layernorm weights"]
    NEURON_CHECK["Check corresponding linear layers"]
    DEAD_MASK["dead_neurons_mask = ∏(layer.abs().sum(dim=0) == 0)"]
    APPLY_MASK["layernorm.data *= (1 - dead_neurons_mask)"]
    OUTPUT["Pruned quantized weights"]
    
    INPUT_WEIGHTS --> QUANTIZE
    QUANTIZE --> LAYERNORM_SCAN
    LAYERNORM_SCAN --> NEURON_CHECK
    NEURON_CHECK --> DEAD_MASK
    DEAD_MASK --> APPLY_MASK
    APPLY_MASK --> OUTPUT
```

The pruning uses the `input_linear_map` to identify layer relationships:
- `input_layernorm.weight` → `['self_attn.q_proj.weight', 'self_attn.k_proj.weight', 'self_attn.v_proj.weight']`
- `post_attention_layernorm.weight` → `['mlp.gate_proj.weight', 'mlp.up_proj.weight']`

**Sources:** [flash_rl/flash_quantization.py:31-47](), [flash_rl/flash_quantization.py:26-29]()

## Model Profiling System

FlashRL's profiling system extracts quantization parameters from pre-quantized models to enable parameter-preserving quantization during RL training.

### Profiling Workflow

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant PROFILER as "Profiling Function"
    participant ORIGINAL as "Original Model"
    participant QUANTIZED as "Quantized Model"
    participant PROFILE as "Profile File (.pt)"
    
    CLI->>PROFILER: profiling_int8(model, quantized_model, save_path)
    PROFILER->>ORIGINAL: AutoModelForCausalLM.from_pretrained(model)
    PROFILER->>QUANTIZED: AutoModelForCausalLM.from_pretrained(quantized_model)
    
    Note over PROFILER: Extract parameter mappings
    PROFILER->>ORIGINAL: param = {k: v for k, v in m.named_parameters()}
    PROFILER->>QUANTIZED: qparam = {k: v for k, v in qmodel.named_parameters()}
    
    Note over PROFILER: Compute scale relationships
    PROFILER->>PROFILER: Calculate input_scale, output_scale, type for each layer
    PROFILER->>PROFILE: torch.save(profile, profile_save_to)
    
    Note over CLI: For FP8 models
    CLI->>PROFILER: profiling_fp8(quantized_model, save_path)
    PROFILER->>QUANTIZED: Load FP8 model
    PROFILER->>PROFILER: Extract _scale parameter names
    PROFILER->>PROFILE: torch.save(profile_list, save_path)
```

**Sources:** [flash_rl/flash_quantization.py:140-152](), [flash_rl/flash_quantization.py:165-254]()

### INT8 Profile Structure

INT8 profiles store comprehensive quantization metadata for each layer:

```python
profile[layer_name] = {
    'input_scale': Tensor,     # Input scaling factor
    'output_scale': Tensor,    # Output scaling factor  
    'type': torch.dtype,       # Target quantized dtype
}
```

The profiling algorithm handles different layer types through mapping dictionaries:
- `input_linear_map`: Maps linear layers to their input layernorm
- `output_linear_map`: Maps output layers to their input layers
- `extra_output_list`: Layers requiring additional output scaling

**Sources:** [flash_rl/flash_quantization.py:175-254]()

### FP8 Profile Structure

FP8 profiles simply store the names of layers that have `_scale` parameters, indicating which layers should be quantized:

```python
profile = [k.replace('_scale', '') for k, v in model.named_parameters() if '_scale' in k]
```

**Sources:** [flash_rl/flash_quantization.py:144]()

## Configuration System

### Configuration Class Hierarchy

```mermaid
classDiagram
    class get_default_config {
        +get_default_config(fn: str) dict
    }
    
    class FP8vLLMConfig {
    }
    
    class FP8ChannelConfig {
    }
    
    class FP8TensorConfig {
    }
    
    class Int8Config {
    }
    
    class Int8PruneConfig {
    }
    
    class BF16Config {
    }
    
    get_default_config --> FP8vLLMConfig : "fp8, fp8_vllm"
    get_default_config --> FP8ChannelConfig : "fp8_channel"
    get_default_config --> FP8TensorConfig : "fp8_tensor"
    get_default_config --> Int8Config : "int8, int8_wo_prune"
    get_default_config --> Int8PruneConfig : "int8_prune"
    get_default_config --> BF16Config : "bf16"
```

**Sources:** [flash_rl/configs/__init__.py:1-15]()

The `get_default_config()` function serves as the primary interface for accessing configuration objects, mapping strategy names to their corresponding configuration classes. This enables the vLLM patching system to retrieve appropriate configurations based on user-specified quantization strategies.

## Utility Functions

### Device Management (`move_to_device`)
Ensures tensors are properly moved to the current CUDA device with non-blocking transfers for performance optimization.

### Least Squares Optimization (`least_square`)
Computes optimal scaling factors between original and quantized parameters using least squares regression, particularly important for INT8 quantization accuracy.

**Sources:** [flash_rl/flash_quantization.py:8-13](), [flash_rl/flash_quantization.py:133-138]()

## Integration Points

The Quantization Engine interfaces with other FlashRL components through:

1. **vLLM Patching System**: Provides quantization functions via `get_quantize_fn()` 
2. **CLI Commands**: Generates profiles through `profiling_int8()` and `profiling_fp8()`
3. **Configuration System**: Supplies configuration objects through `get_default_config()`
4. **Runtime Execution**: Applies quantization during model parameter updates in RL training

**Sources:** [flash_rl/flash_quantization.py:128-131](), [flash_rl/configs/__init__.py:5-15]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides practical guidance for installing, configuring, and using FlashRL to accelerate RL training with quantized rollouts. FlashRL operates as a plug-and-play system that patches vLLM to enable quantized inference during RL training workflows.

For detailed architecture information, see [Core Architecture](#2). For installation verification and troubleshooting, see [Installation Verification](#4.2). For complete CLI command reference, see [CLI Commands](#3.2).

## Installation

FlashRL installs as a standard Python package with automatic vLLM integration setup.

```bash
pip install flash-llm-rl
```

The installation process automatically configures FlashRL to patch vLLM imports through the `usercustomize.py` mechanism. This enables transparent activation when environment variables are set.

**Verification Options:**
- Set `FLASHRL_LOGGING_LEVEL=DEBUG` to verify activation
- Use `FLASHRL_TEST_RELOAD=1` for installation testing
- Follow the detailed verification guide in [Installation Verification](#4.2)

Sources: [README.md:30-34](), [setup.py:13-29]()

## Quick Start Workflows

FlashRL supports multiple quantization strategies controlled entirely through environment variables. No code changes are required in existing RL training scripts.

### FP8 Online Quantization

The simplest configuration uses vLLM's native FP8 support:

```bash
export FLASHRL_CONFIG=fp8
bash your_rl_training_script.sh
```

### BF16 Precision Control

For logprob-only patching without quantization (useful for importance sampling):

```bash
export FLASHRL_CONFIG=bf16
bash your_rl_training_script.sh
```

### Multi-Node Ray Deployment

For distributed training with Ray:

```bash
# Add to runtime environment
echo "  FLASHRL_CONFIG: 'fp8'" >> verl/trainer/runtime_env.yaml
bash your_distributed_script.sh
```

Sources: [README.md:36-60]()

## Configuration Workflow Overview

FlashRL operates through a three-stage configuration system for advanced quantization modes:

```mermaid
graph TD
    subgraph "Simple Modes"
        FP8_ENV["FLASHRL_CONFIG=fp8"]
        BF16_ENV["FLASHRL_CONFIG=bf16"]
    end
    
    subgraph "Advanced Modes Setup"
        PROFILE_CMD["flashrl profile"]
        SETUP_CMD["flashrl setup"]
        CONFIG_FILE["config.yaml"]
    end
    
    subgraph "Runtime Execution"
        ENV_VAR["FLASHRL_CONFIG=path/to/config.yaml"]
        RL_SCRIPT["RL Training Script"]
        VLLM_PATCH["vLLM Patching"]
    end
    
    FP8_ENV --> RL_SCRIPT
    BF16_ENV --> RL_SCRIPT
    
    PROFILE_CMD --> SETUP_CMD
    SETUP_CMD --> CONFIG_FILE
    CONFIG_FILE --> ENV_VAR
    ENV_VAR --> RL_SCRIPT
    
    RL_SCRIPT --> VLLM_PATCH
    
    PROFILE_CMD -.->|"Compares BF16 vs Quantized"| PROFILE_CMD
    SETUP_CMD -.->|"Creates quantization mapping"| CONFIG_FILE
```

**FlashRL Configuration Workflow**

Sources: [README.md:64-89]()

## Advanced Configuration for INT8/Custom Quantization

For INT8 or custom quantization strategies, FlashRL requires model profiling and configuration generation:

### Model Profiling

The `profile` command compares baseline and quantized models to create quantization metadata:

```bash
# Profile Qwen2.5-32B for INT8 quantization
flashrl profile \
  -m Qwen/Qwen2.5-32B \
  -qm LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
  -o $HOME/profile.32b.pt \
  --fn int8

# Profile smaller model
flashrl profile \
  -m Qwen/Qwen2.5-0.5B-Instruct \
  -qm RedHatAI/Qwen2.5-0.5B-Instruct-quantized.w8a8 \
  -o $HOME/profile.0_5b.pt \
  --fn int8
```

### Configuration Generation

The `setup` command creates YAML configuration files from profiles:

```bash
# Generate configuration for 32B model
flashrl setup \
  -m LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
  -p $HOME/profile.32b.pt \
  --fn int8 \
  -o $HOME/.flashrl_config.32b.yaml

# Generate configuration for smaller model  
flashrl setup \
  -m RedHatAI/Qwen2.5-0.5B-Instruct-quantized.w8a8 \
  -p $HOME/profile.0_5b.pt \
  --fn int8 \
  -o $HOME/.flashrl_config.0_5b.yaml
```

### Runtime Activation

```bash
export FLASHRL_CONFIG=$HOME/.flashrl_config.32b.yaml
bash your_rl_training_script.sh
```

Sources: [README.md:68-89]()

## Environment Variables Control System

FlashRL's behavior is controlled entirely through environment variables, enabling zero-code integration:

```mermaid
graph TD
    subgraph "Control Variables"
        CONFIG["FLASHRL_CONFIG"]
        LMHEAD["FLASHRL_LMHEAD_FP32"]
        LOGGING["FLASHRL_LOGGING_LEVEL"]
        LOGFILE["FLASHRL_LOGGING_FILE"] 
        RELOAD["FLASHRL_TEST_RELOAD"]
    end
    
    subgraph "Configuration Sources"
        SIMPLE_FP8["'fp8'"]
        SIMPLE_BF16["'bf16'"]
        LOCAL_PATH["'/path/to/config.yaml'"]
        HF_PATH["'model/config.yaml'"]
    end
    
    subgraph "Runtime Effects"
        PATCH_ACTIVATION["Patcher Activation"]
        PRECISION_CONTROL["Precision Control"]
        DEBUG_OUTPUT["Debug Logging"]
        FILE_LOGGING["File Output"]
        INSTALL_TEST["Installation Testing"]
    end
    
    CONFIG --> SIMPLE_FP8
    CONFIG --> SIMPLE_BF16  
    CONFIG --> LOCAL_PATH
    CONFIG --> HF_PATH
    
    CONFIG --> PATCH_ACTIVATION
    LMHEAD --> PRECISION_CONTROL
    LOGGING --> DEBUG_OUTPUT
    LOGFILE --> FILE_LOGGING
    RELOAD --> INSTALL_TEST
    
    SIMPLE_FP8 -.->|"Native vLLM FP8"| PATCH_ACTIVATION
    SIMPLE_BF16 -.->|"Logprob-only patching"| PATCH_ACTIVATION
    LOCAL_PATH -.->|"Custom quantization"| PATCH_ACTIVATION
    HF_PATH -.->|"Remote configuration"| PATCH_ACTIVATION
```

**FlashRL Environment Variable Control System**

| Variable | Values | Purpose |
|----------|--------|---------|
| `FLASHRL_CONFIG` | `fp8`, `bf16`, file paths, HuggingFace paths | Primary patcher control |
| `FLASHRL_LMHEAD_FP32` | `1` | Force FP32 computation in lm_head |
| `FLASHRL_LOGGING_LEVEL` | `DEBUG` | Enable verbose logging |
| `FLASHRL_LOGGING_FILE` | file path | Save logs to file |
| `FLASHRL_TEST_RELOAD` | `1` | Test installation functionality |

Sources: [README.md:92-100]()

## Integration Patterns

FlashRL integrates transparently with existing RL training frameworks through vLLM patching:

```mermaid
graph LR
    subgraph "RL Framework Layer"
        VERL["VeRL Training"]
        OPENRLHF["OpenRLHF Training"]
        CUSTOM["Custom RL Scripts"]
    end
    
    subgraph "FlashRL Middleware"
        ENV_CHECK["Environment Check"]
        CONFIG_LOAD["Configuration Loading"]
        VLLM_PATCH["vLLM Patching"]
    end
    
    subgraph "Inference Layer"
        VLLM_ORIG["vLLM LLM Class"]
        QUANTIZED["Quantized Inference"]
        ROLLOUTS["RL Rollouts"]
    end
    
    VERL --> VLLM_ORIG
    OPENRLHF --> VLLM_ORIG
    CUSTOM --> VLLM_ORIG
    
    VLLM_ORIG --> ENV_CHECK
    ENV_CHECK --> CONFIG_LOAD
    CONFIG_LOAD --> VLLM_PATCH
    VLLM_PATCH --> QUANTIZED
    QUANTIZED --> ROLLOUTS
    
    ENV_CHECK -.->|"FLASHRL_CONFIG set"| CONFIG_LOAD
    CONFIG_LOAD -.->|"Loads profiles/configs"| VLLM_PATCH
    VLLM_PATCH -.->|"Patches load_weights, logprob"| QUANTIZED
```

**FlashRL Integration Architecture**

### Single-Node Usage

```bash
# Set environment and run existing script
export FLASHRL_CONFIG=fp8
bash existing_ppo_script.sh
```

### Multi-Node Ray Usage

```bash
# Modify runtime environment
echo "  FLASHRL_CONFIG: 'fp8'" >> runtime_env.yaml
ray submit cluster.yaml training_script.py
```

### Custom Integration

FlashRL activates automatically when vLLM imports occur. No explicit FlashRL imports are needed in training scripts.

Sources: [README.md:37-60](), [README.md:102-109]()

## Configuration File Sources

FlashRL supports multiple configuration sources for flexibility:

| Configuration Type | Example | Use Case |
|-------------------|---------|----------|
| Built-in modes | `FLASHRL_CONFIG=fp8` | Quick start with native vLLM support |
| Local files | `FLASHRL_CONFIG=/home/user/.flashrl_config.yaml` | Custom quantization profiles |
| HuggingFace Hub | `FLASHRL_CONFIG=model/config.yaml` | Shared configurations |
| Remote profiles | `FLASHRL_CONFIG=LiyuanLucasLiu/model-profile/config.yaml` | Pre-built quantization profiles |

The system automatically detects configuration type and loads appropriate handlers for each source.

Sources: [README.md:96]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/__init__.py](flash_rl/__init__.py)
- [setup.py](setup.py)

</details>



This document provides step-by-step instructions for installing FlashRL and configuring your environment for quantized RL training. It covers system requirements, installation methods, environment configuration, and verification procedures.

For information about using FlashRL's command-line tools after installation, see [CLI Commands](#3.2). For details about configuration file formats and quantization strategies, see [Configuration System](#3.3).

## System Requirements

FlashRL requires the following dependencies to function properly:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8+ | Runtime environment |
| PyTorch | Latest | Tensor operations and CUDA support |
| vLLM | Latest | LLM inference engine (patched by FlashRL) |
| Transformers | Latest | Model loading and tokenization |
| HuggingFace Hub | Latest | Model repository access |

**Hardware Requirements:**
- NVIDIA GPU with CUDA support (for quantized inference)
- Sufficient GPU memory for your target models
- Compatible CUDA drivers for your PyTorch installation

Sources: [setup.py:34-39](), [flash_rl/__init__.py:26-32]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

Install FlashRL from the Python Package Index:

```bash
pip install flash_llm_rl
```

This installs the package with the name `flash_llm_rl` and creates the `flashrl` command-line tool.

### Method 2: Source Installation

For development or the latest features:

```bash
git clone https://github.com/yaof20/Flash-RL.git
cd Flash-RL
pip install -e .
```

**Installation Process Flow:**

```mermaid
graph TD
    START["User runs pip install"] --> DEPS["Install dependencies"]
    DEPS --> SETUP["Execute setup_flashrl_env()"]
    SETUP --> CHECK["Check for existing usercustomize.py"]
    CHECK --> EXISTS{File exists?}
    EXISTS -->|Yes| SCAN["Scan for 'import flash_rl'"]
    EXISTS -->|No| CREATE["Create usercustomize.py"]
    SCAN --> FOUND{Import found?}
    FOUND -->|Yes| SKIP["Skip modification"]
    FOUND -->|No| APPEND["Append import statement"]
    CREATE --> APPEND
    APPEND --> ENTRY["Install console script 'flashrl'"]
    SKIP --> ENTRY
    ENTRY --> COMPLETE["Installation complete"]
```

Sources: [setup.py:13-30](), [setup.py:43-65]()

## Automatic Environment Setup

FlashRL automatically configures your Python environment during installation through the `setup_flashrl_env()` function. This process ensures FlashRL can automatically patch vLLM when needed.

**Auto-Setup Process:**

```mermaid
sequenceDiagram
    participant Setup as "setup_flashrl_env()"
    participant Site as "site.getsitepackages()"
    participant File as "usercustomize.py"
    participant Logger as "logging"
    
    Setup->>Site: "Get site-packages path"
    Site-->>Setup: "Return path"
    Setup->>File: "Check if file exists"
    File-->>Setup: "File status"
    
    alt File exists
        Setup->>File: "Read contents"
        File-->>Setup: "File lines"
        Setup->>Setup: "Search for 'import flash_rl'"
        alt Import found
            Setup->>Logger: "Log: already imported"
        else Import not found
            Setup->>File: "Append import statement"
            Setup->>Logger: "Log: setup added"
        end
    else File doesn't exist
        Setup->>File: "Create with import statement"
        Setup->>Logger: "Log: setup added"
    end
```

The setup process adds this import statement to `usercustomize.py`:
```python
try: import flash_rl
except ImportError: pass
```

This ensures FlashRL's initialization code runs automatically when Python starts, enabling the patching system described in [vLLM Patching System](#2.1).

Sources: [setup.py:13-30]()

## Environment Variables

FlashRL uses several environment variables to control its behavior. These should be set before importing vLLM or starting your RL training:

| Variable | Purpose | Values | Default |
|----------|---------|--------|---------|
| `FLASHRL_CONFIG` | Main configuration control | `fp8`, `bf16`, or path to `.yaml` file | None |
| `FLASHRL_LOGGING_LEVEL` | Logging verbosity | `DEBUG`, `INFO`, `WARNING`, `ERROR` | `INFO` |
| `FLASHRL_LOGGING_FILE` | Log file path | Any valid file path | None (console only) |
| `FLASHRL_TEST_RELOAD` | Enable reload testing | `1` or `0` | `0` |
| `FLASHRL_LMHEAD_FP32` | Force FP32 for language model head | `1` or `0` | `0` |

**Environment Setup Example:**
```bash
export FLASHRL_CONFIG=fp8
export FLASHRL_LOGGING_LEVEL=DEBUG
export FLASHRL_LOGGING_FILE=/tmp/flashrl.log
```

Sources: [flash_rl/__init__.py:4-6](), [flash_rl/__init__.py:55-63]()

## Initialization and Auto-Patching

When FlashRL is imported (automatically via `usercustomize.py`), it follows this initialization sequence:

**Initialization Decision Tree:**

```mermaid
graph TD
    IMPORT["Python imports flash_rl"] --> ENV_CHECK{"FLASHRL_CONFIG set?"}
    ENV_CHECK -->|No| SKIP["Skip patching"]
    ENV_CHECK -->|Yes| VLLM_CHECK["check_vllm_installed()"]
    VLLM_CHECK -->|False| SKIP
    VLLM_CHECK -->|True| PATCH_WEIGHTS["patch_vllm_process_weights_after_loading()"]
    PATCH_WEIGHTS --> PATCH_LLM["patch_vllm_llm()"]
    PATCH_LLM --> TEST_CHECK{"FLASHRL_TEST_RELOAD set?"}
    TEST_CHECK -->|Yes| PATCH_RELOAD["patch_vllm_llm_test_reload()"]
    TEST_CHECK -->|No| FP32_CHECK{"FLASHRL_LMHEAD_FP32 set?"}
    PATCH_RELOAD --> FP32_CHECK
    FP32_CHECK -->|Yes| PATCH_FP32["patch_vllm_lmhead_to_fp32()"]
    FP32_CHECK -->|No| COMPLETE["Initialization complete"]
    PATCH_FP32 --> COMPLETE
    SKIP --> COMPLETE
```

Each patching step is logged with debug-level messages indicating success or failure status.

Sources: [flash_rl/__init__.py:43-65]()

## Installation Verification

### Basic Verification

Verify FlashRL is properly installed:

```bash
# Check if command-line tool is available
flashrl --help

# Verify package import
python -c "import flash_rl; print('FlashRL imported successfully')"
```

### Environment Verification

Check that auto-patching will activate:

```bash
# Set minimal configuration
export FLASHRL_CONFIG=fp8

# Test vLLM detection
python -c "from flash_rl import check_vllm_installed; print(f'vLLM available: {check_vllm_installed()}')"

# Check if patching occurs
python -c "import flash_rl" 2>&1 | grep -i patch
```

### Logging Verification

Enable detailed logging to verify setup:

```bash
export FLASHRL_LOGGING_LEVEL=DEBUG
export FLASHRL_CONFIG=fp8
python -c "import flash_rl; import logging; logging.getLogger('flash_rl').info('Test message')"
```

Expected output should include debug messages about patching status.

Sources: [flash_rl/__init__.py:48-58](), [setup.py:56-58]()

## Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| vLLM not found | `check_vllm_installed()` returns `False` | Install vLLM: `pip install vllm` |
| Command not found | `flashrl: command not found` | Reinstall or check PATH: `pip install --force-reinstall flash_llm_rl` |
| Import errors | `ImportError` when importing | Check dependencies: `pip install torch transformers huggingface_hub` |
| No patching | No debug messages about patching | Set `FLASHRL_CONFIG` before Python import |

For detailed troubleshooting procedures, see [Installation Verification](#4.2).

## Next Steps

After successful installation:

1. **Generate quantization profiles**: Use [CLI Commands](#3.2) to create model profiles
2. **Configure quantization strategy**: Set up configuration files using [Configuration System](#3.3)  
3. **Follow tutorial**: Complete the [Getting Started Tutorial](#4.1) for hands-on experience
4. **Integration**: Integrate FlashRL with your RL training pipeline

The installation process prepares your environment for automatic vLLM patching. The actual quantization behavior is controlled through configuration files and environment variables covered in subsequent sections.

Sources: [setup.py](), [flash_rl/__init__.py]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flash_rl/commands.py](flash_rl/commands.py)

</details>



This document provides a complete reference for FlashRL's command-line interface, which enables users to set up quantized model configurations for RL training. The CLI provides three primary commands for profiling models, generating configuration files, and managing the FlashRL environment.

For information about the configuration file format generated by these commands, see [Configuration File Format](#5.2). For environment variables used during runtime, see [Environment Variables](#5.1).

## Overview

FlashRL's CLI consists of three main commands that work together to enable quantized RL training:

| Command | Purpose | Required For |
|---------|---------|-------------|
| `profile` | Generate quantization profiles by comparing base and quantized models | INT8 and FP8_channel quantization |
| `setup` | Create YAML configuration files for the vLLM patcher | INT8 and FP8_channel quantization |
| `cleanup` | Remove FlashRL imports from Python's `usercustomize.py` | Environment cleanup |

The CLI is implemented through the `run()` function in [flash_rl/commands.py:213-234]() and provides help information when no subcommand is specified.

Sources: [flash_rl/commands.py:213-234](), [README.md:64-101]()

## Command Workflow

```mermaid
graph TD
    User["User"]
    ProfileCmd["flashrl profile"]
    SetupCmd["flashrl setup"] 
    CleanupCmd["flashrl cleanup"]
    
    ProfileFile["profile.pt"]
    ConfigFile["config.yaml"]
    UserCustomize["usercustomize.py"]
    
    EnvVar["FLASHRL_CONFIG"]
    VLLMPatcher["vLLM Patcher"]
    
    User -->|"flashrl profile -m base -qm quantized"| ProfileCmd
    ProfileCmd -->|"generates"| ProfileFile
    
    User -->|"flashrl setup -p profile.pt"| SetupCmd
    SetupCmd -->|"generates"| ConfigFile
    SetupCmd -->|"modifies"| UserCustomize
    
    ProfileFile -->|"input to"| SetupCmd
    
    User -->|"export FLASHRL_CONFIG=config.yaml"| EnvVar
    ConfigFile -->|"loaded by"| VLLMPatcher
    
    User -->|"flashrl cleanup"| CleanupCmd
    CleanupCmd -->|"removes FlashRL from"| UserCustomize
```

This diagram shows the typical workflow where users first profile their models, then generate configuration files, and finally use environment variables to enable the patcher during RL training.

Sources: [flash_rl/commands.py:174-211](), [flash_rl/commands.py:12-122](), [README.md:66-101]()

## Profile Command

The `profile` command generates quantization profiles by comparing a base model with its quantized counterpart. This analysis enables FlashRL to understand how to apply quantization during online parameter updates.

### Syntax

```bash
flashrl profile -m MODEL -q QUANTIZED_MODEL -o OUTPUT_FILE [--fn {fp8,int8}]
```

### Arguments

| Argument | Short | Required | Description |
|----------|-------|----------|-------------|
| `--model` | `-m` | Yes (for int8) | Path to the original base model |
| `--quantized` | `-q` | Yes | Path to the quantized model |
| `--output` | `-o` | Yes | Output path for the profile file (.pt) |
| `--fn` | | No | Quantization function: `fp8` or `int8` (default: `int8`) |

### Function Mapping

```mermaid
graph LR
    ProfileRunner["profile_runner()"]
    Int8Profiling["profiling_int8()"]
    Fp8Profiling["profiling_fp8()"]
    
    Args["args.fn"]
    
    ProfileRunner -->|"if args.fn == 'int8'"| Int8Profiling
    ProfileRunner -->|"else"| Fp8Profiling
    
    Int8Profiling -->|"requires"| BaseModel["args.model"]
    Int8Profiling -->|"compares with"| QuantModel["args.quantized"]
    
    Fp8Profiling -->|"analyzes"| QuantModel
```

The command delegates to either `profiling_int8()` or `profiling_fp8()` functions from the quantization engine based on the `--fn` parameter.

### Examples

```bash
# Profile INT8 quantization for Qwen2.5-32B
flashrl profile -m Qwen/Qwen2.5-32B \
                -q LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
                -o $HOME/profile.32b.pt \
                --fn int8

# Profile FP8 quantization (no base model needed)
flashrl profile -q quantized_model_path \
                -o $HOME/profile.fp8.pt \
                --fn fp8
```

Sources: [flash_rl/commands.py:174-211](), [README.md:70-76]()

## Setup Command

The `setup` command generates YAML configuration files that control FlashRL's runtime behavior. It combines quantization parameters, model paths, and profiling data into a configuration format that the vLLM patcher can consume.

### Syntax

```bash
flashrl setup [-m MODEL] [-p PROFILE] [--fn FUNCTION] [-o CONFIG_OUTPUT] [-a] [KEY=VALUE ...]
```

### Arguments

| Argument | Short | Required | Description |
|----------|-------|----------|-------------|
| `--model` | `-m` | Conditional | Path to quantized model (required except for `bf16`, `fp8_vllm`) |
| `--profile` | `-p` | No | Path to profile file from `flashrl profile` |
| `--fn` | | No | Quantization function (default: `int8`) |
| `--config-output` | `-o` | No | Output path (default: `~/.flashrl_config.yaml`) |
| `--append` | `-a` | No | Append to existing config file |
| `columns` | | No | Additional key=value parameters |

### Quantization Functions

```mermaid
graph TD
    SetupCmd["setup_flashrl_runner()"]
    
    FnChoices["Quantization Functions"]
    FP8["fp8"]
    FP8VLLM["fp8_vllm"] 
    FP8Channel["fp8_channel"]
    FP8Tensor["fp8_tensor"]
    INT8["int8"]
    INT8WoPrune["int8_wo_prune"]
    INT8Prune["int8_prune"]
    BF16["bf16"]
    
    ModelRequired["Model Required"]
    ModelOptional["Model Optional"]
    
    FnChoices --> FP8
    FnChoices --> FP8VLLM
    FnChoices --> FP8Channel
    FnChoices --> FP8Tensor
    FnChoices --> INT8
    FnChoices --> INT8WoPrune
    FnChoices --> INT8Prune
    FnChoices --> BF16
    
    FP8 --> ModelRequired
    FP8Channel --> ModelRequired
    FP8Tensor --> ModelRequired
    INT8 --> ModelRequired
    INT8WoPrune --> ModelRequired
    INT8Prune --> ModelRequired
    
    FP8VLLM --> ModelOptional
    BF16 --> ModelOptional
```

The function validates that model paths are provided for quantization modes that require them, as implemented in [flash_rl/commands.py:88-89]().

### Configuration Generation Process

```mermaid
sequenceDiagram
    participant User
    participant SetupRunner as "setup_flashrl_runner()"
    participant DefaultConfig as "get_default_config()"
    participant YAMLFile as "Config YAML"
    participant UserCustomize as "usercustomize.py"
    
    User->>SetupRunner: "flashrl setup args"
    SetupRunner->>DefaultConfig: "get_default_config(args.fn)"
    DefaultConfig-->>SetupRunner: "config_data dict"
    
    Note over SetupRunner: "Merge args into config"
    SetupRunner->>SetupRunner: "Add model, profile, fn"
    SetupRunner->>SetupRunner: "Process columns args"
    
    alt append mode and file exists
        SetupRunner->>YAMLFile: "Load existing configs"
        YAMLFile-->>SetupRunner: "meta_configs"
        SetupRunner->>SetupRunner: "Append new config"
    else new file
        SetupRunner->>SetupRunner: "Create new meta_configs"
    end
    
    SetupRunner->>YAMLFile: "Save meta_configs"
    SetupRunner->>UserCustomize: "setup_flashrl_env()"
```

The setup process combines default configurations with user arguments and optionally appends to existing configuration files, as shown in [flash_rl/commands.py:103-108]().

### Examples

```bash
# Basic setup for INT8 quantization
flashrl setup -m LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
              -p $HOME/profile.32b.pt \
              --fn int8 \
              -o $HOME/.flashrl_config.32b.yaml

# Setup with additional parameters
flashrl setup -m model_path \
              -p profile.pt \
              --fn int8 \
              distributed_executor_backend="external_launcher" \
              module_attribute_to_preserve='["workspace"]'

# Simple FP8 setup (no model/profile needed)
flashrl setup --fn fp8_vllm -o fp8_config.yaml
```

Sources: [flash_rl/commands.py:12-122](), [README.md:82-88]()

## Cleanup Command

The `cleanup` command removes FlashRL imports from Python's `usercustomize.py` file, which is automatically created by the `setup` command to ensure FlashRL is available during import.

### Syntax

```bash
flashrl cleanup [-p PATH]
```

### Arguments

| Argument | Short | Required | Description |
|----------|-------|----------|-------------|
| `--path` | `-p` | No | Path to usercustomize.py (auto-detected if not provided) |

### Cleanup Process

```mermaid
graph TD
    CleanupRunner["cleanup_flashrl_runner()"]
    DetectPath["Detect site-packages path"]
    ReadFile["Read usercustomize.py"]
    
    CheckPattern1["Check: 'import flash_rl'"]
    CheckPattern2["Check: 'try: import flash_rl'"]
    
    CommentOut1["Comment out import"]
    CommentOut2["Comment out try/except block"]
    WriteBack["Write modified file"]
    
    CleanupRunner --> DetectPath
    DetectPath --> ReadFile
    ReadFile --> CheckPattern1
    ReadFile --> CheckPattern2
    
    CheckPattern1 -->|"found"| CommentOut1
    CheckPattern2 -->|"found"| CommentOut2
    
    CommentOut1 --> WriteBack
    CommentOut2 --> WriteBack
```

The cleanup function searches for specific import patterns and comments them out rather than deleting them, as implemented in [flash_rl/commands.py:149-161]().

### Environment Setup Integration

The `setup` command automatically calls `setup_flashrl_env()` which adds FlashRL imports to `usercustomize.py`:

```python
# Added by setup_flashrl_env()
try: import flash_rl
except ImportError: pass
```

This ensures FlashRL's vLLM patches are available when Python starts, enabling the patcher to intercept vLLM imports automatically.

Sources: [flash_rl/commands.py:124-172](), [flash_rl/commands.py:64-79]()

## Command Implementation Architecture

```mermaid
graph TD
    RunFunction["run()"]
    ArgumentParser["ArgumentParser"]
    Subparsers["subparsers"]
    
    SetupParser["setup_flashrl()"]
    ProfileParser["profile_flashrl()"]
    CleanupParser["clean_up_flashrl()"]
    
    SetupRunner["setup_flashrl_runner()"]
    ProfileRunner["profile_runner()"] 
    CleanupRunner["cleanup_flashrl_runner()"]
    
    RunFunction --> ArgumentParser
    ArgumentParser --> Subparsers
    
    Subparsers --> SetupParser
    Subparsers --> ProfileParser
    Subparsers --> CleanupParser
    
    SetupParser -->|"sets args.func ="| SetupRunner
    ProfileParser -->|"sets args.func ="| ProfileRunner
    CleanupParser -->|"sets args.func ="| CleanupRunner
    
    RunFunction -->|"calls args.func(args)"| SetupRunner
    RunFunction -->|"calls args.func(args)"| ProfileRunner  
    RunFunction -->|"calls args.func(args)"| CleanupRunner
```

Each command follows the same pattern: a parser setup function defines arguments and sets a runner function, which is executed by the main `run()` function through the `args.func` attribute.

Sources: [flash_rl/commands.py:213-234](), [flash_rl/commands.py:217-224]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/configs/__init__.py](flash_rl/configs/__init__.py)
- [flash_rl/configs/bf16.py](flash_rl/configs/bf16.py)
- [flash_rl/configs/fp8.py](flash_rl/configs/fp8.py)
- [flash_rl/configs/int8.py](flash_rl/configs/int8.py)

</details>



This document explains FlashRL's configuration system, covering the available quantization strategies, configuration methods, and how to customize FlashRL's behavior for different use cases. For step-by-step instructions on generating configurations, see [CLI Commands](#3.2). For complete environment variable and configuration file references, see [Environment Variables](#5.1) and [Configuration File Format](#5.2).

## Overview

FlashRL uses a flexible configuration system that allows users to control quantization behavior through environment variables or YAML configuration files. The system supports multiple quantization strategies, from simple built-in modes to advanced custom quantization profiles.

### Configuration Flow

```mermaid
graph TD
    ENV_VAR["FLASHRL_CONFIG Environment Variable"]
    SIMPLE_MODE["Simple Mode<br/>(fp8, bf16)"]
    FILE_MODE["File Mode<br/>(*.yaml)"]
    
    CONFIG_LOADER["get_default_config()"]
    FP8_CONFIGS["FP8 Configurations<br/>FP8vLLMConfig<br/>FP8TensorConfig<br/>FP8ChannelConfig"]
    INT8_CONFIGS["INT8 Configurations<br/>Int8Config<br/>Int8PruneConfig"]
    BF16_CONFIGS["BF16 Configuration<br/>BF16Config"]
    
    VLLM_PATCH["vLLM Patching System"]
    
    ENV_VAR --> SIMPLE_MODE
    ENV_VAR --> FILE_MODE
    
    SIMPLE_MODE --> CONFIG_LOADER
    FILE_MODE --> CONFIG_LOADER
    
    CONFIG_LOADER --> FP8_CONFIGS
    CONFIG_LOADER --> INT8_CONFIGS
    CONFIG_LOADER --> BF16_CONFIGS
    
    FP8_CONFIGS --> VLLM_PATCH
    INT8_CONFIGS --> VLLM_PATCH
    BF16_CONFIGS --> VLLM_PATCH
```

Sources: [flash_rl/configs/__init__.py:5-15]()

## Configuration Methods

FlashRL supports two primary configuration methods:

### Environment Variable Configuration

The `FLASHRL_CONFIG` environment variable controls FlashRL's behavior:

| Value | Description | Configuration Class |
|-------|-------------|-------------------|
| `fp8` | Basic FP8 quantization using vLLM's built-in support | `FP8vLLMConfig` |
| `fp8_vllm` | Same as `fp8` | `FP8vLLMConfig` |
| `bf16` | BF16 precision mode (logprob only patching) | `BF16Config` |
| `*.yaml` | Custom configuration file path | Loaded from file |

### Configuration File Mode

For advanced use cases, FlashRL accepts YAML configuration files that specify detailed quantization parameters. These are typically generated using the CLI tools described in [CLI Commands](#3.2).

## Quantization Strategy Configurations

### Configuration Class Mapping

```mermaid
graph LR
    subgraph "String Identifiers"
        FP8_STR["'fp8'<br/>'fp8_vllm'"]
        FP8_CHAN_STR["'fp8_channel'"]
        FP8_TENS_STR["'fp8_tensor'"]
        INT8_STR["'int8'<br/>'int8_wo_prune'"]
        INT8_PRUNE_STR["'int8_prune'"]
        BF16_STR["'bf16'"]
    end
    
    subgraph "Configuration Classes"
        FP8_VLLM["FP8vLLMConfig"]
        FP8_CHAN["FP8ChannelConfig"]
        FP8_TENS["FP8TensorConfig"]
        INT8_CONF["Int8Config"]
        INT8_PRUNE["Int8PruneConfig"]
        BF16_CONF["BF16Config"]
    end
    
    FP8_STR --> FP8_VLLM
    FP8_CHAN_STR --> FP8_CHAN
    FP8_TENS_STR --> FP8_TENS
    INT8_STR --> INT8_CONF
    INT8_PRUNE_STR --> INT8_PRUNE
    BF16_STR --> BF16_CONF
```

Sources: [flash_rl/configs/__init__.py:6-14]()

### FP8 Configurations

FlashRL provides three FP8 configuration variants:

#### FP8vLLMConfig
Uses vLLM's native FP8 quantization support:
- `fn`: `'fp8_vllm'`
- `load_format`: `'auto'`
- `quantization`: `'fp8'`
- `module_attribute_to_preserve`: `['workspace']`

#### FP8TensorConfig and FP8ChannelConfig
Custom FP8 implementations for advanced profiling:
- `fn`: `'fp8_tensor'` or `'fp8_channel'`
- `load_format`: `'dummy'` (requires custom profiling)
- `module_attribute_to_preserve`: `['workspace']`

Sources: [flash_rl/configs/fp8.py:4-25]()

### INT8 Configurations

#### Int8Config
Standard INT8 quantization:
- `fn`: `'int8'`
- `load_format`: `'auto'`
- `distributed_executor_backend`: `'external_launcher'`

#### Int8PruneConfig
INT8 quantization with pruning optimization:
- `fn`: `'int8_prune'`
- `load_format`: `'auto'`
- `distributed_executor_backend`: `'external_launcher'`

Sources: [flash_rl/configs/int8.py:4-15]()

### BF16 Configuration

#### BF16Config
Brain floating-point 16-bit precision mode:
- `fn`: `'bf16'`
- `load_format`: `'dummy'`
- `distributed_executor_backend`: `'external_launcher'`

This configuration primarily affects logprob computation precision without full quantization.

Sources: [flash_rl/configs/bf16.py:3-8]()

## Configuration Parameters

### Common Parameters

All configuration classes share these common parameters:

| Parameter | Description | Default Values |
|-----------|-------------|----------------|
| `fn` | Function/strategy identifier | Varies by config type |
| `load_format` | Model loading format | `'auto'` or `'dummy'` |
| `distributed_executor_backend` | Backend for distributed execution | `'external_launcher'` |

### Advanced Parameters

#### module_attribute_to_preserve
Available in FP8 configurations, this parameter specifies which module attributes should be preserved during quantization:
- Default: `['workspace']`
- Ensures critical vLLM internal state is maintained

#### quantization
Available in `FP8vLLMConfig`, specifies the quantization method:
- Value: `'fp8'`
- Enables vLLM's native FP8 support

Sources: [flash_rl/configs/fp8.py:9-24](), [flash_rl/configs/int8.py:6-14](), [flash_rl/configs/bf16.py:5-7]()

## Configuration Loading Process

```mermaid
sequenceDiagram
    participant ENV as Environment
    participant PATCH as vLLM Patcher
    participant LOADER as get_default_config
    participant CONFIG as Configuration Class
    participant VLLM as vLLM Engine
    
    ENV->>PATCH: "FLASHRL_CONFIG value"
    PATCH->>PATCH: "Check if value is file path"
    
    alt Simple Mode (fp8, bf16)
        PATCH->>LOADER: "get_default_config(value)"
        LOADER->>CONFIG: "Instantiate config class"
        CONFIG->>PATCH: "Return config object"
    else File Mode (*.yaml)
        PATCH->>PATCH: "Load YAML configuration"
        PATCH->>CONFIG: "Parse custom config"
    end
    
    PATCH->>VLLM: "Apply configuration during patching"
    VLLM->>VLLM: "Initialize with quantized settings"
```

Sources: [flash_rl/configs/__init__.py:5-15]()

The configuration system operates during vLLM initialization, where the patching system loads the appropriate configuration based on the `FLASHRL_CONFIG` environment variable and applies the quantization settings to the model loading process.

---

# Page: Tutorials and Troubleshooting

# Tutorials and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial/README.md](tutorial/README.md)
- [tutorial/verify_flashrl_install.md](tutorial/verify_flashrl_install.md)

</details>



This section provides hands-on tutorials and troubleshooting guides for FlashRL, covering practical integration scenarios and debugging common issues. The material focuses on verifying FlashRL installation, diagnosing patching problems, and resolving environment-specific issues that may arise during deployment.

For step-by-step installation procedures, see [Installation and Setup](#3.1). For detailed CLI command reference, see [CLI Commands](#3.2). For configuration options, see [Configuration System](#3.3).

## Overview

FlashRL operates as a middleware system that patches vLLM components at runtime. This approach, while powerful, can introduce environment-specific issues that require systematic troubleshooting. This section covers two main areas:

1. **Installation Verification** - Confirming that FlashRL patches are functioning correctly
2. **Troubleshooting Workflows** - Diagnosing and resolving common deployment issues

## Common Troubleshooting Scenarios

### Patching Failures

FlashRL's core functionality depends on successfully patching two critical vLLM components. Common failure modes include:

| Component | Function | Failure Symptoms | Debugging Approach |
|-----------|----------|------------------|-------------------|
| Model Initialization | `vllm.LLM.__init__()` | Wrong model loaded, quantization ignored | Verify `FLASHRL_CONFIG` environment variable |
| Weight Loading | `load_weights()` | Parameter updates not applied, memory errors | Check `FLASHRL_LOGGING_LEVEL=DEBUG` output |
| Configuration System | Environment parsing | Config file not found, invalid format | Validate YAML syntax and file permissions |

### Environment Configuration Issues

FlashRL relies on specific environment variables and configuration files. The most common issues involve:

- `FLASHRL_CONFIG` pointing to invalid or missing configuration files
- Incorrect quantization profiles generated by `flashrl profile`
- vLLM version compatibility problems
- CUDA environment conflicts

## Debugging Workflow

```mermaid
graph TD
    START["Issue Reported"] --> CHECK_ENV["Check Environment Variables"]
    CHECK_ENV --> ENV_OK{"FLASHRL_CONFIG Set?"}
    ENV_OK -->|No| SET_ENV["Set FLASHRL_CONFIG"]
    ENV_OK -->|Yes| CHECK_CONFIG["Validate Config File"]
    
    CHECK_CONFIG --> CONFIG_OK{"Config Valid?"}
    CONFIG_OK -->|No| REGEN_CONFIG["Regenerate with flashrl setup"]
    CONFIG_OK -->|Yes| TEST_PATCHES["Test vLLM Patches"]
    
    TEST_PATCHES --> PATCH_INIT["Test LLM.__init__ Patch"]
    PATCH_INIT --> INIT_OK{"Init Patch Working?"}
    INIT_OK -->|No| DEBUG_INIT["Enable DEBUG Logging"]
    INIT_OK -->|Yes| PATCH_WEIGHTS["Test load_weights Patch"]
    
    PATCH_WEIGHTS --> WEIGHTS_OK{"Weights Patch Working?"}
    WEIGHTS_OK -->|No| DEBUG_WEIGHTS["Check FLASHRL_TEST_RELOAD"]
    WEIGHTS_OK -->|Yes| SUCCESS["FlashRL Working"]
    
    SET_ENV --> CHECK_CONFIG
    REGEN_CONFIG --> TEST_PATCHES
    DEBUG_INIT --> CHECK_LOGS["Analyze Debug Logs"]
    DEBUG_WEIGHTS --> CHECK_LOGS
    CHECK_LOGS --> IDENTIFY_ISSUE["Identify Root Cause"]
```

**Troubleshooting FlashRL Issues**

This diagram shows the systematic approach to diagnosing FlashRL problems, starting with environment validation and progressing through patch testing.

Sources: [tutorial/README.md:67-79](), [tutorial/verify_flashrl_install.md:1-90]()

## Installation Verification Process

FlashRL provides a structured verification process to confirm that both core patches are functioning correctly. The verification tests use specific model comparisons to detect successful patching.

```mermaid
sequenceDiagram
    participant User
    participant flashrl_setup as "flashrl setup"
    participant FLASHRL_CONFIG as "FLASHRL_CONFIG"
    participant vllm_LLM as "vllm.LLM"
    participant init_patch as "LLM.__init__ Patch"
    participant load_weights_patch as "load_weights Patch"
    participant lm_eval as "lm_eval"
    
    Note over User,lm_eval: Test 1: LLM.__init__ Patch Verification
    User->>flashrl_setup: flashrl setup --fn fp8 --model LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL
    flashrl_setup->>FLASHRL_CONFIG: Generate ~/.flashrl_config.yaml
    User->>lm_eval: Run with pretrained=Qwen/Qwen2.5-0.5B-Instruct
    lm_eval->>vllm_LLM: LLM.__init__(Qwen/Qwen2.5-0.5B-Instruct)
    vllm_LLM->>init_patch: Intercepted by FlashRL
    init_patch->>vllm_LLM: Override with LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL
    vllm_LLM->>lm_eval: Return quantized model
    lm_eval->>User: Performance ~0.36 (success) or ~0.34 (failure)
    
    Note over User,lm_eval: Test 2: load_weights Patch Verification  
    User->>lm_eval: Run with FLASHRL_TEST_RELOAD
    lm_eval->>vllm_LLM: LLM.__init__(Qwen/Qwen2.5-0.5B-Instruct)
    vllm_LLM->>load_weights_patch: First load_weights() call
    load_weights_patch->>load_weights_patch: Load Qwen/Qwen2.5-0.5B-Instruct
    load_weights_patch->>load_weights_patch: Second load_weights() call  
    load_weights_patch->>load_weights_patch: Load LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL
    load_weights_patch->>vllm_LLM: Return updated model
    vllm_LLM->>lm_eval: Return quantized model
    lm_eval->>User: Performance ~0.36 (success) or ~0.34 (failure)
```

**FlashRL Verification Test Flow**

This diagram illustrates how the verification tests work by comparing model performance to detect successful patching of vLLM components.

Sources: [tutorial/verify_flashrl_install.md:16-78]()

### Verification Test Details

The verification process uses two specific tests targeting different FlashRL components:

#### Test 1: `LLM.__init__` Patch Verification
- **Target**: [flash_rl/vllm_patch.py]() `patch_vllm_llm` function
- **Method**: Override model loading to use `LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL` instead of `Qwen/Qwen2.5-0.5B-Instruct`
- **Success Indicator**: Performance improvement from ~0.34 to ~0.36 on GSM8K flexible-extract metric
- **Environment Variables**: `FLASHRL_CONFIG=$HOME/.flashrl_config.yaml`

#### Test 2: `load_weights` Patch Verification  
- **Target**: [flash_rl/vllm_patch.py]() patched `load_weights` function
- **Method**: Perform dual weight loading using `FLASHRL_TEST_RELOAD` 
- **Success Indicator**: Final model performance reflects second model load (~0.36)
- **Environment Variables**: `FLASHRL_TEST_RELOAD="Qwen/Qwen2.5-0.5B-Instruct,LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL"`

Sources: [tutorial/verify_flashrl_install.md:16-58]()

## Debug Logging Configuration

FlashRL provides comprehensive logging to diagnose patching issues. The logging system uses standard Python logging with configurable levels:

```mermaid
graph LR
    subgraph "Environment Variables"
        FLASHRL_LOG["FLASHRL_LOGGING_LEVEL=DEBUG"]
        VLLM_LOG["VLLM_LOGGING_LEVEL=DEBUG"] 
        FLASHRL_CONFIG["FLASHRL_CONFIG=path/to/config.yaml"]
        FLASHRL_TEST["FLASHRL_TEST_RELOAD=model1,model2"]
    end
    
    subgraph "FlashRL Components"
        vllm_patch["flash_rl/vllm_patch.py"]
        flash_quantization["flash_rl/flash_quantization.py"]
        commands["flash_rl/commands.py"]
    end
    
    subgraph "Log Output"
        PATCH_LOGS["Patch Application Logs"]
        QUANT_LOGS["Quantization Process Logs"]
        CONFIG_LOGS["Configuration Loading Logs"]
    end
    
    FLASHRL_LOG --> vllm_patch
    FLASHRL_LOG --> flash_quantization
    FLASHRL_LOG --> commands
    VLLM_LOG --> vllm_patch
    
    vllm_patch --> PATCH_LOGS
    flash_quantization --> QUANT_LOGS
    commands --> CONFIG_LOGS
    
    FLASHRL_CONFIG --> vllm_patch
    FLASHRL_TEST --> vllm_patch
```

**FlashRL Logging and Debugging Architecture**

This diagram shows how environment variables control logging output from different FlashRL components to aid in troubleshooting.

Sources: [tutorial/verify_flashrl_install.md:32-33](), [tutorial/verify_flashrl_install.md:65-66]()

## Common Issues and Solutions

### Configuration File Problems
- **Issue**: `FLASHRL_CONFIG` points to non-existent file
- **Solution**: Regenerate using `flashrl setup` command
- **Verification**: Check file exists and has valid YAML syntax

### Quantization Profile Issues  
- **Issue**: Profile generated for wrong model or quantization type
- **Solution**: Use `flashrl profile` with correct model and quantization parameters
- **Verification**: Inspect profile file size and tensor metadata

### vLLM Version Compatibility
- **Issue**: FlashRL patches fail due to vLLM API changes
- **Solution**: Verify vLLM version compatibility and update FlashRL if needed
- **Verification**: Check patch application logs for method signature errors

### Memory Layout Conflicts
- **Issue**: Quantized tensors lose required memory properties during parameter updates
- **Solution**: Ensure proper Record1/Record2 state management in `load_weights` patch
- **Verification**: Monitor memory allocation patterns in debug logs

Sources: [tutorial/README.md:67-79]()

## Integration with Detailed Guides

This overview provides the foundation for troubleshooting FlashRL issues. For specific implementation guidance:

- **Step-by-step tutorials**: See [Getting Started Tutorial](#4.1) for complete integration workflows
- **Installation verification procedures**: See [Installation Verification](#4.2) for detailed testing commands and expected outputs
- **Environment configuration**: See [Environment Variables](#5.1) for complete variable reference
- **Configuration file format**: See [Configuration File Format](#5.2) for YAML specification details

The troubleshooting approach emphasizes systematic verification of FlashRL's core patching mechanisms, since most issues stem from incomplete or failed patches to vLLM components.

Sources: [tutorial/README.md:1-80](), [tutorial/verify_flashrl_install.md:1-90]()

---

# Page: Getting Started Tutorial

# Getting Started Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tutorial/README.md](tutorial/README.md)

</details>



This tutorial provides a step-by-step guide for integrating FlashRL into your RL training workflows. It covers the complete process from initial setup through runtime execution, demonstrating how to configure quantized rollout generation with vLLM-based RL frameworks.

For installation procedures, see [Installation and Setup](#3.1). For comprehensive CLI reference, see [CLI Commands](#3.2). For detailed configuration options, see [Configuration System](#3.3).

## Overview

FlashRL integrates into RL training pipelines by patching vLLM during runtime to enable quantized rollout generation while preserving parameter synchronization. The integration follows two main paths:

- **Simple Mode**: Use built-in quantization (`fp8`, `bf16`) with minimal setup
- **Advanced Mode**: Use custom quantization profiles (`int8`, custom configurations) requiring profiling and setup steps

## Tutorial Workflow

The complete FlashRL integration process involves three phases: setup, configuration, and runtime execution.

### FlashRL Integration Process

```mermaid
flowchart TD
    START["Start: RL Training with vLLM"] --> CHOICE{"Quantization Strategy"}
    
    CHOICE -->|"Simple (fp8/bf16)"| SIMPLE["Set Environment Variable"]
    CHOICE -->|"Advanced (int8/custom)"| PROFILE["Step 1: Profile Models"]
    
    PROFILE --> SETUP["Step 2: Generate Configuration"]
    SETUP --> CONFIG["Step 3: Set Environment Variable"]
    SIMPLE --> CONFIG
    
    CONFIG --> EXECUTE["Step 4: Execute RL Training"]
    EXECUTE --> RUNTIME["Runtime: vLLM Patching Active"]
    
    RUNTIME --> PATCH_INIT["vllm_patch.py patches LLM.__init__"]
    RUNTIME --> PATCH_WEIGHTS["vllm_patch.py patches load_weights"]
    RUNTIME --> QUANT_ENGINE["flash_quantization.py applies quantization"]
    
    PATCH_INIT --> TRAINING["Quantized RL Training"]
    PATCH_WEIGHTS --> TRAINING
    QUANT_ENGINE --> TRAINING
    
    subgraph "CLI Tools"
        PROFILE_CMD["flashrl profile"]
        SETUP_CMD["flashrl setup"]
    end
    
    subgraph "Runtime Components"
        ENV_VAR["FLASHRL_CONFIG environment variable"]
        YAML_CONFIG["Configuration YAML file"]
        PROFILE_FILE["Profile .pt file"]
    end
    
    PROFILE --> PROFILE_CMD
    SETUP --> SETUP_CMD
    CONFIG --> ENV_VAR
    SETUP_CMD --> YAML_CONFIG
    PROFILE_CMD --> PROFILE_FILE
```

Sources: [README.md:26-101](), [tutorial/README.md:1-80]()

## Step-by-Step Tutorial

### Path 1: Simple Mode (FP8/BF16)

For basic quantization using vLLM's native support, only an environment variable is required.

#### Step 1: Configure FP8 Quantization

Set the environment variable to enable FP8 quantization:

```bash
export FLASHRL_CONFIG=fp8
```

#### Step 2: Execute RL Training

Run your existing RL training script:

```bash
# Single-node training
bash your_rl_training_script.sh

# Multi-node with Ray
echo "  FLASHRL_CONFIG: 'fp8'" >> runtime_env.yaml
ray submit training_config.yaml
```

#### Alternative: BF16 Logprob-Only Mode

For precise logprob extraction without quantization:

```bash
export FLASHRL_CONFIG=bf16
bash your_rl_training_script.sh
```

### Path 2: Advanced Mode (INT8/Custom)

Advanced quantization requires model profiling and configuration generation using the CLI tools in [flash_rl/commands.py]().

#### Step 1: Profile Models

Use `flashrl profile` to compare baseline and quantized models:

```bash
# Example: Qwen2.5-32B with INT8 quantization
flashrl profile \
  -m Qwen/Qwen2.5-32B \
  -qm LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
  -o $HOME/profile.32b.pt \
  --fn int8

# Example: Qwen2.5-0.5B with INT8 quantization  
flashrl profile \
  -m Qwen/Qwen2.5-0.5B-Instruct \
  -qm RedHatAI/Qwen2.5-0.5B-Instruct-quantized.w8a8 \
  -o $HOME/profile.0_5b.pt \
  --fn int8
```

#### Step 2: Generate Configuration

Use `flashrl setup` to create a configuration file:

```bash
# Generate configuration for 32B model
flashrl setup \
  -m LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
  -p $HOME/profile.32b.pt \
  --fn int8 \
  -o $HOME/.flashrl_config.32b.yaml

# Generate configuration for 0.5B model
flashrl setup \
  -m RedHatAI/Qwen2.5-0.5B-Instruct-quantized.w8a8 \
  -p $HOME/profile.0_5b.pt \
  --fn int8 \
  -o $HOME/.flashrl_config.0_5b.yaml
```

#### Step 3: Configure Environment

Point FlashRL to your configuration file:

```bash
export FLASHRL_CONFIG=$HOME/.flashrl_config.32b.yaml
```

#### Step 4: Execute RL Training

Run your RL training script with the configuration:

```bash
bash your_rl_training_script.sh
```

Sources: [README.md:66-101](), [flash_rl/commands.py]()

## Runtime Integration Architecture

Once configured, FlashRL automatically patches vLLM components during RL training execution.

### FlashRL Runtime Patching Flow

```mermaid
sequenceDiagram
    participant RL as "RL Framework"
    participant vLLM as "vLLM Engine"
    participant Patcher as "vllm_patch.py"
    participant QuantEngine as "flash_quantization.py"
    participant Config as "Configuration System"
    
    Note over RL,Config: "Initialization Phase"
    RL->>vLLM: "Initialize LLM for rollouts"
    vLLM->>Patcher: "LLM.__init__() called"
    Patcher->>Config: "Check FLASHRL_CONFIG environment"
    Config-->>Patcher: "Load quantization configuration"
    Patcher->>vLLM: "Apply init patches"
    Patcher->>QuantEngine: "Initialize quantization state"
    
    Note over RL,Config: "Training Loop"
    RL->>vLLM: "Generate rollouts"
    vLLM->>Patcher: "load_weights() called"
    Patcher->>QuantEngine: "Apply 4-step weight loading"
    Note over QuantEngine: "1. Record current state<br/>2. Reset to baseline<br/>3. Fresh load<br/>4. Restore and update"
    QuantEngine-->>vLLM: "Quantized weights loaded"
    vLLM-->>RL: "Quantized rollouts generated"
    
    RL->>vLLM: "Update parameters"
    vLLM->>Patcher: "load_weights() with updates"
    Patcher->>QuantEngine: "Preserve memory layout during update"
    QuantEngine-->>vLLM: "Updated quantized model"
```

Sources: [flash_rl/vllm_patch.py](), [flash_rl/flash_quantization.py](), [tutorial/README.md:37-48]()

## Configuration Options

FlashRL supports multiple configuration methods through the `FLASHRL_CONFIG` environment variable:

| Configuration Value | Description | Use Case |
|---------------------|-------------|----------|
| `fp8` | Native vLLM FP8 quantization | Simple FP8 rollouts |
| `bf16` | Logprob-only mode | Precise logprob extraction |
| `path/to/config.yaml` | Custom configuration file | Advanced quantization |
| `huggingface/model/config.yaml` | Remote configuration | Shared configurations |

Additional environment variables for fine-tuning:

| Variable | Purpose | Example |
|----------|---------|---------|
| `FLASHRL_LMHEAD_FP32` | Force FP32 lm_head computation | `export FLASHRL_LMHEAD_FP32=1` |
| `FLASHRL_LOGGING_LEVEL` | Enable debug logging | `export FLASHRL_LOGGING_LEVEL=DEBUG` |
| `FLASHRL_LOGGING_FILE` | Log to file | `export FLASHRL_LOGGING_FILE=flashrl.log` |
| `FLASHRL_TEST_RELOAD` | Test installation | `export FLASHRL_TEST_RELOAD=1` |

Sources: [README.md:94-100]()

## Verification and Testing

### Basic Verification

Enable debug logging to verify FlashRL activation:

```bash
export FLASHRL_LOGGING_LEVEL=DEBUG
export FLASHRL_CONFIG=fp8
python your_rl_script.py
```

Look for FlashRL initialization messages in the output indicating successful patching.

### Installation Testing

Use the test reload functionality to verify installation:

```bash
export FLASHRL_TEST_RELOAD=1
export FLASHRL_CONFIG=fp8
python -c "from vllm import LLM; llm = LLM('gpt2'); print('FlashRL test passed')"
```

### Reference Environment

For comprehensive testing, use the provided reference environment and scripts:

- Docker environment setup: Available in the VeRL repository
- Reference scripts: GSM8K and DAPO training examples with expected logs

Sources: [README.md:34](), [tutorial/README.md:69-79]()

## Common Issues and Next Steps

### Troubleshooting

If FlashRL is not working as expected:

1. **Verify Installation**: Follow [Installation Verification](#4.2) procedures
2. **Check Environment Variables**: Ensure `FLASHRL_CONFIG` is properly set
3. **Review Logs**: Enable debug logging to identify initialization issues
4. **Test Reference Scripts**: Use provided examples as control groups

### Advanced Usage

After completing this tutorial:

- Explore custom quantization profiles for your specific models
- Integrate with multi-node training setups using Ray
- Optimize performance using additional environment variables
- Review the detailed architecture in [Core Architecture](#2)

For comprehensive troubleshooting guidance, see [Installation Verification](#4.2). For detailed configuration options, see [Configuration System](#3.3).

Sources: [tutorial/README.md:67-79](), [README.md:102-109]()

---

# Page: Installation Verification

# Installation Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/vllm_patch.py](flash_rl/vllm_patch.py)
- [tutorial/verify_flashrl_install.md](tutorial/verify_flashrl_install.md)

</details>



This document provides systematic methods to verify that FlashRL is correctly installed and functioning in your environment. It covers verification procedures for the core patching mechanisms, quantization functionality, and debugging approaches for common installation issues.

For step-by-step installation procedures, see [Installation and Setup](#3.1). For general usage guidance after verification, see [Getting Started Tutorial](#4.1).

## Verification Overview

FlashRL verification involves testing three critical components that must function correctly for proper operation:

1. **vLLM Patching System**: Ensures FlashRL can intercept and modify vLLM's initialization and weight loading processes
2. **Quantization Engine**: Verifies that quantization profiles are applied correctly during model loading
3. **Configuration System**: Confirms that environment variables and configuration files are properly loaded and processed

## FlashRL Verification Architecture

The verification process tests the core integration points between FlashRL and vLLM:

```mermaid
graph TB
    subgraph "Verification Tests"
        TEST1["LLM.__init__ Patch Test"]
        TEST2["load_weights Patch Test"] 
        TEST3["Configuration Loading Test"]
    end
    
    subgraph "FlashRL Core Functions"
        PATCH_LLM["patch_vllm_llm()"]
        PATCH_WEIGHTS["patch_vllm_process_weights_after_loading()"]
        LOAD_CONFIG["load_flashrl_config()"]
    end
    
    subgraph "vLLM Target Components"
        VLLM_INIT["vllm.LLM.__init__"]
        VLLM_LOAD["model.load_weights"]
        VLLM_PROCESS["loader._process_weights_after_loading"]
    end
    
    subgraph "Environment Controls"
        ENV_CONFIG["FLASHRL_CONFIG"]
        ENV_TEST["FLASHRL_TEST_RELOAD"] 
        ENV_LOG["FLASHRL_LOGGING_LEVEL"]
    end
    
    TEST1 --> PATCH_LLM
    TEST2 --> PATCH_WEIGHTS
    TEST3 --> LOAD_CONFIG
    
    PATCH_LLM -.->|"patches"| VLLM_INIT
    PATCH_WEIGHTS -.->|"intercepts"| VLLM_LOAD
    PATCH_WEIGHTS -.->|"modifies"| VLLM_PROCESS
    
    ENV_CONFIG -->|"controls"| LOAD_CONFIG
    ENV_TEST -->|"triggers"| TEST2
    ENV_LOG -->|"enables debugging"| PATCH_LLM
    
    style TEST1 fill:#e1f5fe
    style TEST2 fill:#fff3e0
    style TEST3 fill:#f3e5f5
```

Sources: [flash_rl/vllm_patch.py:357-546](), [flash_rl/vllm_patch.py:36-122](), [flash_rl/vllm_patch.py:332-355]()

## Prerequisites

### Environment Setup

Install the lm-evaluation-harness for testing:

```bash
git clone --depth 1 --branch v0.4.8 https://github.com/EleutherAI/lm-evaluation-harness
pip install -e lm-evaluation-harness
```

### Required Environment Variables

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `FLASHRL_CONFIG` | Specifies configuration file or preset | `$HOME/.flashrl_config.yaml` or `fp8` |
| `FLASHRL_LOGGING_LEVEL` | Controls FlashRL debug output | `DEBUG` |
| `VLLM_LOGGING_LEVEL` | Controls vLLM debug output | `DEBUG` |
| `FLASHRL_TEST_RELOAD` | Enables weight reload testing | `model1,model2` |

Sources: [flash_rl/vllm_patch.py:377](), [flash_rl/vllm_patch.py:563](), [tutorial/verify_flashrl_install.md:31-38]()

## Core Verification Tests

### Test 1: LLM Initialization Patch Verification

This test verifies that `patch_vllm_llm()` successfully intercepts `vllm.LLM.__init__` and applies configuration overrides.

#### Test Mechanism

```mermaid
sequenceDiagram
    participant TEST as "Verification Test"
    participant ENV as "Environment"
    participant PATCH as "patch_vllm_llm()"
    participant VLLM as "vllm.LLM.__init__"
    participant CONFIG as "load_flashrl_config()"
    
    TEST->>ENV: "Set FLASHRL_CONFIG=config.yaml"
    TEST->>VLLM: "Initialize LLM with Qwen/Qwen2.5-0.5B-Instruct"
    
    Note over PATCH,VLLM: "FlashRL Interception"
    VLLM->>PATCH: "hacked_init_() called instead"
    PATCH->>ENV: "Check FLASHRL_CONFIG"
    PATCH->>CONFIG: "load_flashrl_config(config)"
    CONFIG-->>PATCH: "Return config_data with LiyuanLucasLiu model"
    PATCH->>VLLM: "Call original_init with overridden model"
    
    Note over TEST,VLLM: "Expected: VERL model loaded instead of base model"
```

#### Implementation

```bash
# Generate FP8 configuration pointing to VERL model
flashrl setup --fn fp8 --model LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL -o $HOME/.flashrl_config.yaml

# Test model override during initialization
FLASHRL_CONFIG=$HOME/.flashrl_config.yaml \
FLASHRL_LOGGING_LEVEL=DEBUG \
CUDA_VISIBLE_DEVICES=0 \
torchrun --standalone --nnodes=1 --nproc-per-node=1 --no-python lm_eval --model vllm \
    --model_args pretrained=Qwen/Qwen2.5-0.5B-Instruct,tensor_parallel_size=1,dtype=auto,gpu_memory_utilization=0.8,data_parallel_size=1 \
    --tasks gsm8k \
    --batch_size auto
```

**Expected Result**: Performance ~0.36 (flexible-extract) indicates successful model override from base model to VERL model.

Sources: [flash_rl/vllm_patch.py:357-446](), [flash_rl/vllm_patch.py:393-407](), [tutorial/verify_flashrl_install.md:16-44]()

### Test 2: Weight Loading Patch Verification  

This test verifies that `patch_vllm_process_weights_after_loading()` correctly handles multiple `load_weights` operations with quantization preservation.

#### Test Mechanism

```mermaid
graph TD
    subgraph "Weight Loading Verification"
        INIT["vLLM Initialization"]
        FIRST_LOAD["First load_weights call<br/>Qwen/Qwen2.5-0.5B-Instruct"]
        SECOND_LOAD["Second load_weights call<br/>LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL"]
    end
    
    subgraph "FlashRL Patches Applied"
        RECORD_WEIGHTS["Record original weight metadata<br/>hacked_original_weights_rebuild_keys"]
        RECORD_LOADERS["Record weight loaders<br/>hacked_recorded_loader"]
        RESTORE_LAYOUT["Restore tensor layout<br/>torch.as_strided()"]
        APPLY_QUANT["Apply quantization<br/>flash_quantize_fn()"]
    end
    
    subgraph "State Management"
        METADATA["Weight Metadata"]
        LOADERS["Loader Functions"]
        QUANTIZED["Quantized Weights"]
    end
    
    INIT --> FIRST_LOAD
    FIRST_LOAD --> RECORD_WEIGHTS
    FIRST_LOAD --> RECORD_LOADERS
    
    SECOND_LOAD --> RESTORE_LAYOUT
    SECOND_LOAD --> APPLY_QUANT
    
    RECORD_WEIGHTS --> METADATA
    RECORD_LOADERS --> LOADERS
    RESTORE_LAYOUT --> METADATA
    APPLY_QUANT --> QUANTIZED
    
    style FIRST_LOAD fill:#e1f5fe
    style SECOND_LOAD fill:#fff3e0
    style APPLY_QUANT fill:#f3e5f5
```

#### Implementation

```bash
# Test multiple weight loading with quantization preservation
FLASHRL_TEST_RELOAD="Qwen/Qwen2.5-0.5B-Instruct,LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL" \
FLASHRL_CONFIG="fp8" \
FLASHRL_LOGGING_LEVEL=DEBUG \
CUDA_VISIBLE_DEVICES=0 \
torchrun --standalone --nnodes=1 --nproc-per-node=1 --no-python lm_eval --model vllm \
    --model_args pretrained=Qwen/Qwen2.5-0.5B-Instruct,tensor_parallel_size=1,dtype=auto,gpu_memory_utilization=0.8,data_parallel_size=1 \
    --tasks gsm8k \
    --batch_size auto
```

**Expected Result**: Performance ~0.36 indicates successful weight reloading with quantization preservation.

Sources: [flash_rl/vllm_patch.py:36-122](), [flash_rl/vllm_patch.py:455-527](), [flash_rl/vllm_patch.py:548-591](), [tutorial/verify_flashrl_install.md:46-77]()

## Configuration System Verification

### Configuration Loading Test

Verify that `load_flashrl_config()` correctly processes different configuration formats:

| Configuration Type | Environment Value | Expected Behavior |
|-------------------|-------------------|-------------------|
| Profile-free preset | `FLASHRL_CONFIG=fp8` | Load default FP8 config |
| Profile-free preset | `FLASHRL_CONFIG=bf16` | Load default BF16 config |
| YAML file | `FLASHRL_CONFIG=/path/to/config.yaml` | Load custom configuration |
| HuggingFace Hub | `FLASHRL_CONFIG=org/repo/config.yaml` | Download and load remote config |

#### Debug Configuration Loading

```bash
# Test configuration loading with debug output
FLASHRL_CONFIG=fp8 \
FLASHRL_LOGGING_LEVEL=DEBUG \
python -c "
import os
os.environ['FLASHRL_CONFIG'] = 'fp8'
from flash_rl.vllm_patch import load_flashrl_config
config = load_flashrl_config('fp8')
print('Config loaded:', config)
"
```

Sources: [flash_rl/vllm_patch.py:332-355](), [flash_rl/vllm_patch.py:336-354]()

## Verification Results Interpretation

### Success Indicators

| Component | Success Criteria | Failure Symptoms |
|-----------|------------------|------------------|
| LLM Patch | Performance ~0.36 on gsm8k | Performance ~0.34, no model override |
| Weight Loading | Multiple reload operations complete | Error during second `load_weights` |
| Configuration | Debug logs show config loading | Missing config, default vLLM behavior |

### Debug Log Analysis

Key log messages indicating successful patching:

```
Successfully patched vllm
Successfully patched the process_weights_after_loading function of vllm
Successfully patched the load_weights function of vllm
flash_rl config detected.
Using config 0 of 1
```

Sources: [flash_rl/vllm_patch.py:539](), [flash_rl/vllm_patch.py:92](), [flash_rl/vllm_patch.py:530](), [flash_rl/vllm_patch.py:392-397]()

## Common Installation Issues

### Issue 1: Patches Not Applied

**Symptoms**: Original vLLM behavior, no performance difference, missing debug logs

**Causes**:
- FlashRL not imported before vLLM initialization
- Environment variables not set correctly
- Import order conflicts

**Solution**: Ensure FlashRL patches are applied at import time by importing the patching module early.

### Issue 2: Configuration Not Found

**Symptoms**: `FileNotFoundError` or default vLLM behavior despite `FLASHRL_CONFIG` being set

**Debugging**:
```bash
# Test configuration file accessibility
python -c "
import os
config_path = os.environ.get('FLASHRL_CONFIG')
print(f'Config path: {config_path}')
print(f'Exists: {os.path.exists(config_path) if config_path else False}')
"
```

**Solution**: Verify file paths and permissions, or use preset configurations like `fp8` or `bf16`.

### Issue 3: Quantization Profile Loading Failures

**Symptoms**: Errors during `torch.load()` of profile files, missing quantization effects

**Debugging**: Check profile file format and model compatibility.

**Solution**: Regenerate profiles using `flashrl profile` command with correct model paths.

Sources: [flash_rl/vllm_patch.py:415-425](), [flash_rl/vllm_patch.py:345-349](), [tutorial/verify_flashrl_install.md:86-90]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/__init__.py](flash_rl/__init__.py)
- [flash_rl/commands.py](flash_rl/commands.py)

</details>



This page provides a complete technical reference for FlashRL developers and advanced users. It covers the core system architecture, initialization flow, and technical implementation details with direct references to code entities and file structures.

For specific configuration details, see [Environment Variables](#5.1), [Configuration File Format](#5.2), and [API Reference](#5.3).

## Technical System Overview

FlashRL implements a runtime patching system that intercepts vLLM operations to enable quantized model inference during RL training. The system operates through environment-controlled initialization and dynamic function replacement.

### Core Initialization Flow

```mermaid
flowchart TD
    IMPORT["`**__init__.py Import**`"]
    ENV_CHECK["`**FLASHRL_CONFIG Check**`"]
    VLLM_CHECK["`**check_vllm_installed()**`"]
    PATCH_PROCESS["`**patch_vllm_process_weights_after_loading()**`"]
    PATCH_LLM["`**patch_vllm_llm()**`"]
    TEST_RELOAD["`**patch_vllm_llm_test_reload()**`"]
    LMHEAD_PATCH["`**patch_vllm_lmhead_to_fp32()**`"]
    SKIP["`**Skip Patching**`"]
    
    IMPORT --> ENV_CHECK
    ENV_CHECK -->|"`FLASHRL_CONFIG exists`"| VLLM_CHECK
    ENV_CHECK -->|"`No FLASHRL_CONFIG`"| SKIP
    VLLM_CHECK -->|"`vLLM available`"| PATCH_PROCESS
    VLLM_CHECK -->|"`vLLM not found`"| SKIP
    PATCH_PROCESS --> PATCH_LLM
    PATCH_LLM --> TEST_RELOAD
    TEST_RELOAD -->|"`FLASHRL_TEST_RELOAD=1`"| LMHEAD_PATCH
    TEST_RELOAD -->|"`Standard mode`"| LMHEAD_PATCH
    LMHEAD_PATCH -->|"`FLASHRL_LMHEAD_FP32=1`"| END["`**Patching Complete**`"]
    LMHEAD_PATCH -->|"`Standard mode`"| END
```

Sources: [flash_rl/__init__.py:43-65]()

### Command-Line Interface Architecture

```mermaid
flowchart TD
    CLI_MAIN["`**run() function**`"]
    PARSER["`**ArgumentParser**`"]
    SUBPARSERS["`**SubParsers**`"]
    
    SETUP_CMD["`**setup_flashrl()**`"]
    PROFILE_CMD["`**profile_flashrl()**`"]
    CLEANUP_CMD["`**clean_up_flashrl()**`"]
    
    SETUP_RUNNER["`**setup_flashrl_runner()**`"]
    PROFILE_RUNNER["`**profile_runner()**`"]
    CLEANUP_RUNNER["`**cleanup_flashrl_runner()**`"]
    
    CONFIG_GEN["`**get_default_config()**`"]
    PROFILE_INT8["`**profiling_int8()**`"]
    PROFILE_FP8["`**profiling_fp8()**`"]
    
    CLI_MAIN --> PARSER
    PARSER --> SUBPARSERS
    SUBPARSERS --> SETUP_CMD
    SUBPARSERS --> PROFILE_CMD
    SUBPARSERS --> CLEANUP_CMD
    
    SETUP_CMD --> SETUP_RUNNER
    PROFILE_CMD --> PROFILE_RUNNER
    CLEANUP_CMD --> CLEANUP_RUNNER
    
    SETUP_RUNNER --> CONFIG_GEN
    PROFILE_RUNNER --> PROFILE_INT8
    PROFILE_RUNNER --> PROFILE_FP8
```

Sources: [flash_rl/commands.py:213-234]()

## Core Components Reference

### Environment Variable System

FlashRL uses a comprehensive environment variable system for runtime control:

| Variable | Purpose | Values | Code Reference |
|----------|---------|--------|----------------|
| `FLASHRL_CONFIG` | Main configuration control | `fp8`, `bf16`, or path to YAML file | [flash_rl/__init__.py:43]() |
| `FLASHRL_TEST_RELOAD` | Enable reload testing | `1` to enable | [flash_rl/__init__.py:55]() |
| `FLASHRL_LMHEAD_FP32` | Force FP32 output head | `1` to enable | [flash_rl/__init__.py:60]() |
| `FLASHRL_LOGGING_FILE` | Logging output file | File path | [flash_rl/__init__.py:5]() |
| `FLASHRL_LOGGING_LEVEL` | Logging level | `DEBUG`, `INFO`, `WARNING`, `ERROR` | [flash_rl/__init__.py:6]() |

Sources: [flash_rl/__init__.py:1-25](), [flash_rl/__init__.py:43-65]()

### Quantization Function Types

The system supports multiple quantization strategies through the `fn` parameter:

```mermaid
graph TD
    FN_TYPE["`**--fn Parameter**`"]
    
    FP8_VLLM["`**fp8_vllm**`"]
    FP8_CHANNEL["`**fp8_channel**`"]
    FP8_TENSOR["`**fp8_tensor**`"]
    FP8["`**fp8**`"]
    
    INT8["`**int8**`"]
    INT8_WO_PRUNE["`**int8_wo_prune**`"]
    INT8_PRUNE["`**int8_prune**`"]
    
    BF16["`**bf16**`"]
    
    FN_TYPE --> FP8_VLLM
    FN_TYPE --> FP8_CHANNEL
    FN_TYPE --> FP8_TENSOR
    FN_TYPE --> FP8
    FN_TYPE --> INT8
    FN_TYPE --> INT8_WO_PRUNE
    FN_TYPE --> INT8_PRUNE
    FN_TYPE --> BF16
    
    FP8 -.->|"`requires`"| PROFILE_FILE["`**Profile File**`"]
    FP8_CHANNEL -.->|"`requires`"| PROFILE_FILE
    FP8_TENSOR -.->|"`requires`"| PROFILE_FILE
    INT8 -.->|"`requires`"| PROFILE_FILE
    INT8_WO_PRUNE -.->|"`requires`"| PROFILE_FILE
    INT8_PRUNE -.->|"`requires`"| PROFILE_FILE
    
    FP8_VLLM -.->|"`uses native vLLM`"| NATIVE["`**Native Support**`"]
    BF16 -.->|"`uses native vLLM`"| NATIVE
```

Sources: [flash_rl/commands.py:35-37](), [flash_rl/commands.py:88-89]()

### Configuration Generation Process

```mermaid
sequenceDiagram
    participant CLI as "`**setup_flashrl_runner**`"
    participant CONFIG as "`**get_default_config**`"
    participant FS as "`**File System**`"
    participant ENV as "`**setup_flashrl_env**`"
    
    CLI->>CONFIG: "`**get_default_config(args.fn)**`"
    CONFIG->>CLI: "`**Default config dict**`"
    CLI->>CLI: "`**Apply args.model, args.profile**`"
    CLI->>CLI: "`**Parse args.columns**`"
    CLI->>FS: "`**Check args.config_output**`"
    FS->>CLI: "`**Existing config or new**`"
    CLI->>FS: "`**Write YAML config**`"
    CLI->>ENV: "`**setup_flashrl_env()**`"
    ENV->>FS: "`**Update usercustomize.py**`"
```

Sources: [flash_rl/commands.py:81-122]()

## Runtime Patching Architecture

### Function Patching Hierarchy

The system patches multiple vLLM components through a hierarchical approach:

```mermaid
graph TD
    INIT_PATCH["`**patch_vllm_llm()**`"]
    PROCESS_PATCH["`**patch_vllm_process_weights_after_loading()**`"]
    LOGPROB_PATCH["`**patch_vllm_logprob_compute()**`"]
    LMHEAD_PATCH["`**patch_vllm_lmhead_to_fp32()**`"]
    RELOAD_PATCH["`**patch_vllm_llm_test_reload()**`"]
    
    VLLM_LLM["`**vllm.LLM.__init__**`"]
    VLLM_PROCESS["`**process_weights_after_loading**`"]
    VLLM_LOGPROB["`**logprob computation**`"]
    VLLM_LMHEAD["`**lm_head layer**`"]
    VLLM_RELOAD["`**LLM reload testing**`"]
    
    INIT_PATCH -.->|"`replaces`"| VLLM_LLM
    PROCESS_PATCH -.->|"`intercepts`"| VLLM_PROCESS
    LOGPROB_PATCH -.->|"`modifies`"| VLLM_LOGPROB
    LMHEAD_PATCH -.->|"`forces FP32`"| VLLM_LMHEAD
    RELOAD_PATCH -.->|"`adds testing`"| VLLM_RELOAD
    
    ENV_CONFIG["`**FLASHRL_CONFIG**`"] --> INIT_PATCH
    ENV_CONFIG --> PROCESS_PATCH
    ENV_RELOAD["`**FLASHRL_TEST_RELOAD**`"] --> RELOAD_PATCH
    ENV_LMHEAD["`**FLASHRL_LMHEAD_FP32**`"] --> LMHEAD_PATCH
```

Sources: [flash_rl/__init__.py:45-63]()

### Import Detection System

```mermaid
flowchart TD
    CHECK_VLLM["`**check_vllm_installed()**`"]
    CHECK_DIST["`**check_dist_initialized()**`"]
    
    IMPORT_VLLM["`**import vllm**`"]
    IMPORT_TORCH["`**from torch.distributed import is_initialized**`"]
    
    SUCCESS["`**Return True**`"]
    FAILURE["`**Return False**`"]
    
    CHECK_VLLM --> IMPORT_VLLM
    IMPORT_VLLM -->|"`Success`"| SUCCESS
    IMPORT_VLLM -->|"`ImportError`"| FAILURE
    
    CHECK_DIST --> IMPORT_TORCH
    IMPORT_TORCH -->|"`Success`"| IS_INIT["`**is_initialized()**`"]
    IMPORT_TORCH -->|"`ImportError`"| FAILURE
    IS_INIT --> SUCCESS
```

Sources: [flash_rl/__init__.py:26-40]()

## Configuration Parameter Processing

### CLI Argument Structure

The CLI system processes arguments through a structured parameter hierarchy:

| Command | Required Args | Optional Args | Function Reference |
|---------|---------------|---------------|-------------------|
| `setup` | None | `--model`, `--profile`, `--fn`, `--config-output`, `--append` | [flash_rl/commands.py:81]() |
| `profile` | `--quantized`, `--output` | `--model`, `--fn` | [flash_rl/commands.py:206]() |
| `cleanup` | None | `--path` | [flash_rl/commands.py:140]() |

### Dynamic Parameter Parsing

```mermaid
flowchart TD
    COLUMNS["`**args.columns**`"]
    SPLIT["`**column.split('=')**`"]
    KEY["`**key**`"]
    VALUE["`**value**`"]
    EVAL["`**eval(value)**`"]
    CONFIG["`**config_data[key]**`"]
    
    COLUMNS --> SPLIT
    SPLIT --> KEY
    SPLIT --> VALUE
    VALUE --> EVAL
    EVAL --> CONFIG
    
    EXAMPLE1["`**distributed_executor_backend=\"external_launcher\"**`"]
    EXAMPLE2["`**module_attribute_to_preserve=[\"workspace\"]**`"]
    EXAMPLE3["`**params_to_ignore=[\"q_scale\"]**`"]
    
    EXAMPLE1 -.->|"`parsed as`"| COLUMNS
    EXAMPLE2 -.->|"`parsed as`"| COLUMNS
    EXAMPLE3 -.->|"`parsed as`"| COLUMNS
```

Sources: [flash_rl/commands.py:96-98](), [flash_rl/commands.py:54-59]()

## File System Integration

### Configuration File Management

FlashRL manages configuration files through a standardized YAML structure:

```mermaid
graph TD
    CONFIG_OUTPUT["`**args.config_output**`"]
    DEFAULT_PATH["`**~/.flashrl_config.yaml**`"]
    EXISTING_CHECK["`**os.path.exists()**`"]
    
    APPEND_MODE["`**args.append**`"]
    NEW_CONFIG["`**{'configs': [config_data]}**`"]
    APPEND_CONFIG["`**meta_configs['configs'].append()**`"]
    
    YAML_DUMP["`**yaml.dump()**`"]
    
    CONFIG_OUTPUT -->|"`None`"| DEFAULT_PATH
    CONFIG_OUTPUT --> EXISTING_CHECK
    EXISTING_CHECK -->|"`exists + append`"| APPEND_MODE
    EXISTING_CHECK -->|"`new file`"| NEW_CONFIG
    APPEND_MODE --> APPEND_CONFIG
    NEW_CONFIG --> YAML_DUMP
    APPEND_CONFIG --> YAML_DUMP
```

Sources: [flash_rl/commands.py:82-84](), [flash_rl/commands.py:103-114]()

### User Environment Setup

```mermaid
sequenceDiagram
    participant SETUP as "`**setup_flashrl_env()**`"
    participant SITE as "`**site.getsitepackages()[0]**`"
    participant UC as "`**usercustomize.py**`"
    
    SETUP->>SITE: "`**Get site packages path**`"
    SETUP->>UC: "`**Check existing imports**`"
    UC->>SETUP: "`**Scan for 'import flash_rl'**`"
    SETUP->>SETUP: "`**Determine need_usercustomize**`"
    SETUP->>UC: "`**Append import statement**`"
    Note over UC: try: import flash_rl<br/>except ImportError: pass
```

Sources: [flash_rl/commands.py:64-79]()

## Reference Sections

This technical reference is organized into the following detailed sections:

- **[Environment Variables](#5.1)**: Complete specification of all environment variables and their effects on system behavior
- **[Configuration File Format](#5.2)**: Detailed YAML configuration schema and parameter descriptions  
- **[API Reference](#5.3)**: Module-level API documentation for all public interfaces and extension points

Each section provides implementation-level details for developers working with or extending FlashRL's functionality.

Sources: [flash_rl/__init__.py](), [flash_rl/commands.py]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flash_rl/__init__.py](flash_rl/__init__.py)
- [tutorial/verify_flashrl_install.md](tutorial/verify_flashrl_install.md)

</details>



This page provides a complete reference for all environment variables used by FlashRL to control quantization behavior, logging output, and testing functionality. Environment variables serve as the primary interface for configuring FlashRL's runtime behavior without modifying code or configuration files.

For information about FlashRL's YAML configuration file format, see [Configuration File Format](#5.2). For general configuration concepts and strategies, see [Configuration System](#3.3).

## Core Control Variables

### FLASHRL_CONFIG

The primary environment variable that enables and configures FlashRL's quantization behavior. This variable determines which quantization strategy FlashRL applies during vLLM operations.

**Supported Values:**

| Value | Behavior | Required Setup |
|-------|----------|----------------|
| `fp8` | Native vLLM FP8 quantization | None |
| `bf16` | Precision control for logprob computation only | None |
| `path/to/config.yaml` | Custom quantization profile from local file | Profile generation via CLI |
| `HF_MODEL/config.yaml` | Custom quantization profile from HuggingFace | Pre-uploaded profile |

**Usage Examples:**
```bash
# Simple FP8 quantization
export FLASHRL_CONFIG=fp8

# Logprob-only mode
export FLASHRL_CONFIG=bf16

# Custom local profile
export FLASHRL_CONFIG=$HOME/.flashrl_config.yaml

# Remote profile from HuggingFace
export FLASHRL_CONFIG=LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-quantized.w8a8-RedHatAI/flashrl_config.yaml
```

Sources: [README.md:96](), [flash_rl/__init__.py:43]()

### FLASHRL_LMHEAD_FP32

Controls the precision of language model head computations in vLLM. When enabled, forces the final linear layer computation to use higher precision arithmetic.

**Values:**
- `1`: Enable FP32 computation for language model head
- `0` or unset: Use default vLLM precision (default)

**Usage:**
```bash
export FLASHRL_LMHEAD_FP32=1
```

Note: The README documentation states "bf16" but this appears to be an error - the variable actually controls FP32 precision as indicated by the function name `patch_vllm_lmhead_to_fp32`.

Sources: [README.md:97](), [flash_rl/__init__.py:60]()

## Environment Variable Processing Flow

```mermaid
flowchart TD
    START["FlashRL Import"] --> CHECK_CONFIG{"FLASHRL_CONFIG<br/>exists?"}
    CHECK_CONFIG -->|No| SKIP["Skip patching"]
    CHECK_CONFIG -->|Yes| CHECK_VLLM{"vLLM installed?"}
    
    CHECK_VLLM -->|No| SKIP
    CHECK_VLLM -->|Yes| PATCH_WEIGHTS["patch_vllm_process_weights_after_loading()"]
    
    PATCH_WEIGHTS --> PATCH_LLM["patch_vllm_llm()"]
    
    PATCH_LLM --> CHECK_RELOAD{"FLASHRL_TEST_RELOAD<br/>exists?"}
    CHECK_RELOAD -->|Yes| PATCH_RELOAD["patch_vllm_llm_test_reload()"]
    CHECK_RELOAD -->|No| CHECK_LMHEAD{"FLASHRL_LMHEAD_FP32<br/>== '1'?"}
    
    PATCH_RELOAD --> CHECK_LMHEAD
    CHECK_LMHEAD -->|Yes| PATCH_FP32["patch_vllm_lmhead_to_fp32()"]
    CHECK_LMHEAD -->|No| END["Patching complete"]
    
    PATCH_FP32 --> END
    SKIP --> END
```

Sources: [flash_rl/__init__.py:42-65]()

## Logging Configuration Variables

### FLASHRL_LOGGING_LEVEL

Controls the verbosity of FlashRL's logging output. Uses standard Python logging levels.

**Supported Values:**
- `DEBUG`: Detailed diagnostic information
- `INFO`: General informational messages (default)
- `WARNING`: Warning messages only
- `ERROR`: Error messages only
- `CRITICAL`: Critical error messages only

**Usage:**
```bash
export FLASHRL_LOGGING_LEVEL=DEBUG
```

Sources: [README.md:98](), [flash_rl/__init__.py:6]()

### FLASHRL_LOGGING_FILE

Specifies a file path where FlashRL should write log messages in addition to console output.

**Usage:**
```bash
export FLASHRL_LOGGING_FILE=/path/to/flashrl.log
```

**Behavior:**
- When set: Logs written to both console and specified file
- When unset: Logs written to console only
- File is opened in append mode

Sources: [README.md:99](), [flash_rl/__init__.py:5,18-22]()

## Logging System Architecture

```mermaid
flowchart LR
    ENV_LEVEL["FLASHRL_LOGGING_LEVEL"] --> LOGGER_CONFIG["logging.getLogger()"]
    ENV_FILE["FLASHRL_LOGGING_FILE"] --> LOGGER_CONFIG
    
    LOGGER_CONFIG --> CONSOLE["StreamHandler<br/>console output"]
    LOGGER_CONFIG --> FILE_CHECK{"File path<br/>specified?"}
    
    FILE_CHECK -->|Yes| FILE_HANDLER["FileHandler<br/>append mode"]
    FILE_CHECK -->|No| CONSOLE_ONLY["Console only"]
    
    CONSOLE --> LOG_OUTPUT["Log messages"]
    FILE_HANDLER --> LOG_OUTPUT
    CONSOLE_ONLY --> LOG_OUTPUT
```

Sources: [flash_rl/__init__.py:4-23]()

## Testing and Debugging Variables

### FLASHRL_TEST_RELOAD

Enables special testing mode that verifies FlashRL's weight loading patches by forcing multiple model loads during initialization.

**Format:**
```
FLASHRL_TEST_RELOAD="model1,model2"
```

**Behavior:**
- Instructs vLLM to load `model1` first, then reload with `model2`
- Used to verify that FlashRL can handle parameter updates correctly
- Primarily used for installation verification

**Example:**
```bash
export FLASHRL_TEST_RELOAD="Qwen/Qwen2.5-0.5B-Instruct,LiyuanLucasLiu/Qwen2.5-0.5B-Instruct-VERL"
```

Sources: [README.md:100](), [flash_rl/__init__.py:55-58](), [tutorial/verify_flashrl_install.md:63]()

## Multi-Node Environment Setup

For distributed training environments, environment variables must be propagated to all nodes. FlashRL supports several deployment patterns:

**Ray-based Deployment:**
```bash
# Add to runtime environment file
echo "  FLASHRL_CONFIG: 'fp8'" >> verl/trainer/runtime_env.yaml
```

**Direct Export:**
```bash
# Single-node
export FLASHRL_CONFIG=fp8
bash training_script.sh

# Multi-node (ensure all nodes have same environment)
export FLASHRL_CONFIG=fp8
mpirun -n 8 python training_script.py
```

Sources: [README.md:44-46,57-59]()

## Environment Variable Precedence and Validation

```mermaid
flowchart TD
    IMPORT["import flash_rl"] --> CHECK_CONFIG["Check FLASHRL_CONFIG"]
    CHECK_CONFIG --> VALIDATE_CONFIG{"Valid config<br/>value?"}
    
    VALIDATE_CONFIG -->|fp8/bf16| SIMPLE["Simple mode<br/>no validation needed"]
    VALIDATE_CONFIG -->|file path| CHECK_FILE{"File exists<br/>and readable?"}
    VALIDATE_CONFIG -->|HF path| CHECK_HF{"HuggingFace<br/>accessible?"}
    
    CHECK_FILE -->|Yes| LOAD_LOCAL["Load local config"]
    CHECK_FILE -->|No| ERROR_LOCAL["Configuration error"]
    
    CHECK_HF -->|Yes| LOAD_REMOTE["Load remote config"]
    CHECK_HF -->|No| ERROR_REMOTE["Configuration error"]
    
    SIMPLE --> APPLY_PATCHES["Apply vLLM patches"]
    LOAD_LOCAL --> APPLY_PATCHES
    LOAD_REMOTE --> APPLY_PATCHES
    
    ERROR_LOCAL --> SKIP_PATCHES["Skip patching"]
    ERROR_REMOTE --> SKIP_PATCHES
```

Sources: [flash_rl/__init__.py:43](), [README.md:96]()

## Variable Dependencies and Interactions

| Primary Variable | Dependent Variables | Effect |
|------------------|-------------------|---------|
| `FLASHRL_CONFIG=fp8` | None | Native vLLM FP8 quantization |
| `FLASHRL_CONFIG=bf16` | None | Logprob precision control only |
| `FLASHRL_CONFIG=<path>` | Profile files | Custom quantization strategy |
| `FLASHRL_TEST_RELOAD` | `FLASHRL_CONFIG` | Testing mode with dual model loading |
| `FLASHRL_LMHEAD_FP32` | `FLASHRL_CONFIG` | Additional precision control |

Sources: [flash_rl/__init__.py:43-65](), [README.md:94-100]()

---

# Page: Configuration File Format

# Configuration File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/configs/__init__.py](flash_rl/configs/__init__.py)
- [flash_rl/configs/bf16.py](flash_rl/configs/bf16.py)
- [flash_rl/configs/fp8.py](flash_rl/configs/fp8.py)
- [flash_rl/configs/int8.py](flash_rl/configs/int8.py)

</details>



This document provides a complete technical specification of FlashRL's YAML configuration file format. Configuration files define quantization strategies, model loading parameters, and runtime behavior for the vLLM patching system.

For information about setting environment variables to control configuration loading, see [Environment Variables](#5.1). For guidance on generating configuration files using CLI commands, see [CLI Commands](#3.2).

## Configuration System Overview

FlashRL's configuration system bridges YAML files with Python dataclass objects that control quantization behavior. The system supports both predefined configuration templates and custom configurations.

### Configuration Architecture

```mermaid
graph TD
    YAML["YAML Config File<br/>~/.flashrl_config.yaml"]
    CLI["CLI Commands<br/>flash_rl/commands.py"]
    LOADER["get_default_config()<br/>flash_rl/configs/__init__.py"]
    
    subgraph "Config Classes"
        BF16["BF16Config<br/>flash_rl/configs/bf16.py"]
        FP8T["FP8TensorConfig<br/>flash_rl/configs/fp8.py"]
        FP8C["FP8ChannelConfig<br/>flash_rl/configs/fp8.py"]
        FP8V["FP8vLLMConfig<br/>flash_rl/configs/fp8.py"]
        INT8["Int8Config<br/>flash_rl/configs/int8.py"]
        INT8P["Int8PruneConfig<br/>flash_rl/configs/int8.py"]
    end
    
    PATCH["vLLM Patcher<br/>flash_rl/vllm_patch.py"]
    ENV["FLASHRL_CONFIG<br/>Environment Variable"]
    
    CLI -->|"generates"| YAML
    LOADER -->|"instantiates"| BF16
    LOADER -->|"instantiates"| FP8T
    LOADER -->|"instantiates"| FP8C
    LOADER -->|"instantiates"| FP8V
    LOADER -->|"instantiates"| INT8
    LOADER -->|"instantiates"| INT8P
    
    ENV -->|"points to"| YAML
    YAML -->|"loaded by"| PATCH
    PATCH -->|"uses"| LOADER
```

Sources: [flash_rl/configs/__init__.py:1-15](), [flash_rl/configs/bf16.py:1-8](), [flash_rl/configs/fp8.py:1-25](), [flash_rl/configs/int8.py:1-15]()

### Configuration Type Mapping

FlashRL provides predefined configuration templates accessible through the `get_default_config()` function:

| Configuration Name | Class | Purpose |
|-------------------|-------|---------|
| `fp8` | `FP8vLLMConfig` | Native vLLM FP8 quantization |
| `fp8_vllm` | `FP8vLLMConfig` | Same as `fp8` |
| `fp8_channel` | `FP8ChannelConfig` | Channel-wise FP8 quantization |
| `fp8_tensor` | `FP8TensorConfig` | Tensor-wise FP8 quantization |
| `int8` | `Int8Config` | INT8 quantization without pruning |
| `int8_wo_prune` | `Int8Config` | Same as `int8` |
| `int8_prune` | `Int8PruneConfig` | INT8 quantization with pruning |
| `bf16` | `BF16Config` | BFloat16 precision mode |

Sources: [flash_rl/configs/__init__.py:5-15]()

## Configuration Classes Specification

### Common Configuration Fields

All configuration classes share these common fields:

```mermaid
classDiagram
    class BaseConfig {
        +string fn
        +string load_format
        +string distributed_executor_backend
    }
    
    class FP8TensorConfig {
        +string fn = "fp8_tensor"
        +string load_format = "dummy"
        +string distributed_executor_backend = "external_launcher"
        +List~string~ module_attribute_to_preserve = ["workspace"]
    }
    
    class FP8ChannelConfig {
        +string fn = "fp8_channel"
        +string load_format = "dummy"
        +string distributed_executor_backend = "external_launcher"
        +List~string~ module_attribute_to_preserve = ["workspace"]
    }
    
    class FP8vLLMConfig {
        +string fn = "fp8_vllm"
        +string load_format = "auto"
        +string distributed_executor_backend = "external_launcher"
        +List~string~ module_attribute_to_preserve = ["workspace"]
        +string quantization = "fp8"
    }
    
    class Int8Config {
        +string fn = "int8"
        +string load_format = "auto"
        +string distributed_executor_backend = "external_launcher"
    }
    
    class Int8PruneConfig {
        +string fn = "int8_prune"
        +string load_format = "auto"
        +string distributed_executor_backend = "external_launcher"
    }
    
    class BF16Config {
        +string fn = "bf16"
        +string load_format = "dummy"
        +string distributed_executor_backend = "external_launcher"
    }
    
    BaseConfig <|-- FP8TensorConfig
    BaseConfig <|-- FP8ChannelConfig
    BaseConfig <|-- FP8vLLMConfig
    BaseConfig <|-- Int8Config
    BaseConfig <|-- Int8PruneConfig
    BaseConfig <|-- BF16Config
```

Sources: [flash_rl/configs/bf16.py:3-8](), [flash_rl/configs/fp8.py:4-25](), [flash_rl/configs/int8.py:4-15]()

### Field Definitions

| Field | Type | Purpose | Valid Values |
|-------|------|---------|--------------|
| `fn` | `string` | Configuration identifier | Configuration type name |
| `load_format` | `string` | Model loading format | `"auto"`, `"dummy"` |
| `distributed_executor_backend` | `string` | Execution backend | `"external_launcher"` |
| `module_attribute_to_preserve` | `List[string]` | Attributes preserved during quantization | `["workspace"]` |
| `quantization` | `string` | Quantization method (FP8 only) | `"fp8"` |

Sources: [flash_rl/configs/fp8.py:5-25](), [flash_rl/configs/bf16.py:4-8](), [flash_rl/configs/int8.py:5-15]()

## BF16 Configuration

The `BF16Config` provides the simplest configuration for BFloat16 precision:

**Class Definition:** [flash_rl/configs/bf16.py:3-8]()

**Default Values:**
- `fn`: `"bf16"`
- `load_format`: `"dummy"`
- `distributed_executor_backend`: `"external_launcher"`

**YAML Example:**
```yaml
fn: bf16
load_format: dummy
distributed_executor_backend: external_launcher
```

Sources: [flash_rl/configs/bf16.py:3-8]()

## FP8 Configurations

FlashRL provides three FP8 configuration variants with different quantization strategies.

### FP8vLLMConfig (Native vLLM)

Uses vLLM's built-in FP8 quantization support:

**Class Definition:** [flash_rl/configs/fp8.py:18-25]()

**Default Values:**
- `fn`: `"fp8_vllm"`
- `load_format`: `"auto"`
- `distributed_executor_backend`: `"external_launcher"`
- `module_attribute_to_preserve`: `["workspace"]`
- `quantization`: `"fp8"`

**YAML Example:**
```yaml
fn: fp8_vllm
load_format: auto
distributed_executor_backend: external_launcher
module_attribute_to_preserve:
  - workspace
quantization: fp8
```

### FP8TensorConfig (Tensor-wise)

Applies FP8 quantization at the tensor level:

**Class Definition:** [flash_rl/configs/fp8.py:4-10]()

**Default Values:**
- `fn`: `"fp8_tensor"`
- `load_format`: `"dummy"`
- `distributed_executor_backend`: `"external_launcher"`
- `module_attribute_to_preserve`: `["workspace"]`

### FP8ChannelConfig (Channel-wise)

Applies FP8 quantization at the channel level:

**Class Definition:** [flash_rl/configs/fp8.py:12-17]()

**Default Values:**
- `fn`: `"fp8_channel"`
- `load_format`: `"dummy"`
- `distributed_executor_backend`: `"external_launcher"`
- `module_attribute_to_preserve`: `["workspace"]`

Sources: [flash_rl/configs/fp8.py:4-25]()

## INT8 Configurations

FlashRL supports INT8 quantization with optional pruning capabilities.

### Int8Config (Standard)

Basic INT8 quantization without pruning:

**Class Definition:** [flash_rl/configs/int8.py:4-9]()

**Default Values:**
- `fn`: `"int8"`
- `load_format`: `"auto"`
- `distributed_executor_backend`: `"external_launcher"`

**YAML Example:**
```yaml
fn: int8
load_format: auto
distributed_executor_backend: external_launcher
```

### Int8PruneConfig (With Pruning)

INT8 quantization combined with model pruning:

**Class Definition:** [flash_rl/configs/int8.py:11-15]()

**Default Values:**
- `fn`: `"int8_prune"`
- `load_format`: `"auto"`
- `distributed_executor_backend`: `"external_launcher"`

Sources: [flash_rl/configs/int8.py:4-15]()

## Configuration Loading Flow

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant PATCH as "vLLM Patcher"
    participant LOADER as "get_default_config()"
    participant CONFIG as "Config Object"
    participant YAML as "YAML File"
    
    ENV->>PATCH: "FLASHRL_CONFIG=config.yaml"
    PATCH->>YAML: "Load YAML file"
    
    alt "Simple mode (e.g., 'fp8')"
        ENV->>PATCH: "FLASHRL_CONFIG=fp8"
        PATCH->>LOADER: "get_default_config('fp8')"
        LOADER->>CONFIG: "Return FP8vLLMConfig()"
    else "File-based mode"
        PATCH->>YAML: "Parse YAML content"
        YAML->>CONFIG: "Instantiate config object"
    end
    
    CONFIG->>PATCH: "Apply configuration"
```

Sources: [flash_rl/configs/__init__.py:5-15]()

## File Format Validation

Configuration files must conform to standard YAML syntax and contain only fields defined in the corresponding dataclass. Unknown fields will be ignored during loading.

**Required Fields:**
- `fn`: Must match a valid configuration type
- `load_format`: Must be `"auto"` or `"dummy"`
- `distributed_executor_backend`: Must be `"external_launcher"`

**Optional Fields:**
- `module_attribute_to_preserve`: List of strings (FP8 configs only)
- `quantization`: String value (FP8vLLMConfig only)

Sources: [flash_rl/configs/bf16.py:3-8](), [flash_rl/configs/fp8.py:4-25](), [flash_rl/configs/int8.py:4-15]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/__init__.py](flash_rl/__init__.py)
- [flash_rl/flash_quantization.py](flash_rl/flash_quantization.py)
- [flash_rl/vllm_patch.py](flash_rl/vllm_patch.py)

</details>



This document provides module-level API documentation for developers extending or integrating with FlashRL. It covers the core Python modules, functions, and classes that comprise FlashRL's quantized rollout acceleration system.

For configuration file formats and environment variables, see [Configuration File Format](#5.2) and [Environment Variables](#5.1). For practical usage examples, see [Getting Started Tutorial](#4.1).

## Core Modules Overview

FlashRL consists of three primary modules that work together to enable quantized RL training through vLLM patching:

```mermaid
graph TD
    subgraph "FlashRL Core API"
        INIT["flash_rl.__init__<br/>Initialization & Environment Control"]
        PATCH["flash_rl.vllm_patch<br/>vLLM Runtime Patching"]
        QUANT["flash_rl.flash_quantization<br/>Quantization Engine"]
    end
    
    subgraph "External Integration Points"
        VLLM["vllm.LLM"]
        CONFIG["Configuration Files"]
        ENV["Environment Variables"]
    end
    
    INIT -->|"imports and applies"| PATCH
    INIT -->|"checks"| ENV
    PATCH -->|"uses"| QUANT
    PATCH -->|"modifies"| VLLM
    PATCH -->|"loads"| CONFIG
    
    INIT -.->|"check_vllm_installed()"| VLLM
    INIT -.->|"check_dist_initialized()"| ENV
```

**Sources:** [flash_rl/__init__.py:1-65](), [flash_rl/vllm_patch.py:1-593](), [flash_rl/flash_quantization.py:1-255]()

## vLLM Patching Module (`flash_rl.vllm_patch`)

The patching module intercepts and modifies vLLM components to support quantized parameter updates during RL training.

### Core Patching Functions

| Function | Purpose | Target vLLM Component |
|----------|---------|----------------------|
| `patch_vllm_llm()` | Main LLM initialization patching | `vllm.LLM.__init__` |
| `patch_vllm_process_weights_after_loading()` | Weight processing metadata capture | `loader._process_weights_after_loading` |
| `patch_vllm_logprob_compute()` | FP32 precision for logprob computation | `Sampler.forward` |
| `patch_vllm_lmhead_to_fp32()` | Force FP32 output layer precision | `VocabParallelEmbedding` |

**Sources:** [flash_rl/vllm_patch.py:357-546](), [flash_rl/vllm_patch.py:36-122](), [flash_rl/vllm_patch.py:246-324](), [flash_rl/vllm_patch.py:124-216]()

### Model Discovery and Utility Functions

```mermaid
graph LR
    subgraph "Model Discovery Chain"
        VLM["vllm.LLM instance"]
        ENG["llm_engine"]
        EXEC["model_executor"]
        WORK["driver_worker.worker"]
        RUN["model_runner.model"]
    end
    
    FINDER["vllm_model_finder()"] 
    BOND["bond_method_to_cls()"]
    LOADER["load_flashrl_config()"]
    
    FINDER -->|"navigates"| VLM
    VLM --> ENG --> EXEC --> WORK --> RUN
    
    BOND -->|"binds functions to"| RUN
    LOADER -->|"provides config to"| FINDER
```

**Key Functions:**

- **`vllm_model_finder(vllm_llm)`** [flash_rl/vllm_patch.py:13-18](): Navigates vLLM's internal object hierarchy to locate the actual model instance for patching.

- **`bond_method_to_cls(func, obj)`** [flash_rl/vllm_patch.py:20-25](): Binds unbound functions to object instances, used for dynamically attaching patched methods.

- **`load_flashrl_config(config)`** [flash_rl/vllm_patch.py:332-355](): Loads configuration from file paths or predefined modes (`'bf16'`, `'fp8'`, `'fp8_vllm'`), with support for HuggingFace Hub downloads.

**Sources:** [flash_rl/vllm_patch.py:13-25](), [flash_rl/vllm_patch.py:332-355]()

### Weight Loading Patch Architecture

The core innovation of FlashRL lies in its 4-step weight loading process that preserves quantization during parameter updates:

```mermaid
sequenceDiagram
    participant RL as "RL Framework"
    participant VLM as "vLLM Model"
    participant PATCH as "hacked_load_weights"
    participant QUANT as "flash_quantize_fn"
    
    Note over RL,QUANT: Step 1: Parameter State Capture
    RL->>VLM: model.load_weights(new_params)
    VLM->>PATCH: hacked_load_weights(weights)
    PATCH->>PATCH: "capture existing_params metadata"
    
    Note over RL,QUANT: Step 2: Memory Layout Restoration  
    PATCH->>PATCH: "restore original shapes/strides"
    PATCH->>PATCH: "restore weight_loader methods"
    
    Note over RL,QUANT: Step 3: Quantized Loading
    PATCH->>QUANT: flash_quantize_fn(weights, profile)
    QUANT-->>PATCH: quantized_weights
    PATCH->>VLM: original_load_weights(quantized_weights)
    
    Note over RL,QUANT: Step 4: Parameter Synchronization
    PATCH->>PATCH: "sync updated params back to original tensors"
    PATCH->>PATCH: "preserve module attributes"
    PATCH-->>VLM: "quantized model ready"
```

**Sources:** [flash_rl/vllm_patch.py:455-527]()

## Quantization Engine Module (`flash_rl.flash_quantization`)

The quantization engine provides multiple quantization strategies and profiling capabilities.

### Quantization Function Registry

```mermaid
graph TB
    subgraph "Quantization Strategies"
        INT8["INT8 Quantization"]
        FP8["FP8 Quantization"] 
        PRUNE["Pruning Variants"]
    end
    
    subgraph "Implementation Functions"
        LQ["linear_quantize()"]
        FQ["flash_quantize()"]
        FQP["flash_quantize_with_prune()"]
        FP8C["flash_quantize_fp8_channel()"]
        FP8T["flash_quantize_fp8_tensor()"]
    end
    
    subgraph "Function Registry"
        MAP["quant_fn_map"]
        GET["get_quantize_fn()"]
    end
    
    INT8 --> LQ
    INT8 --> FQ
    PRUNE --> FQP
    FP8 --> FP8C
    FP8 --> FP8T
    
    LQ --> MAP
    FQ --> MAP  
    FQP --> MAP
    FP8C --> MAP
    FP8T --> MAP
    
    MAP --> GET
```

**Key Functions:**

- **`get_quantize_fn(name)`** [flash_rl/flash_quantization.py:128-131](): Returns quantization function by name from registry mapping.

- **`linear_quantize(name, from_p, profile)`** [flash_rl/flash_quantization.py:15-24](): Core linear quantization with scale application and type conversion.

- **`flash_quantize(weights, profile)`** [flash_rl/flash_quantization.py:49-54](): Generator that yields quantized weight tensors with memory cleanup.

**Sources:** [flash_rl/flash_quantization.py:118-131](), [flash_rl/flash_quantization.py:15-24](), [flash_rl/flash_quantization.py:49-54]()

### Quantization Strategy Mapping

| Strategy Key | Function | Description |
|--------------|----------|-------------|
| `'int8'` | `flash_quantize` | Standard INT8 quantization |
| `'int8_prune'` | `flash_quantize_with_prune` | INT8 with dead neuron pruning |
| `'fp8_channel'` | `flash_quantize_fp8_channel` | Per-channel FP8 quantization |
| `'fp8_tensor'` | `flash_quantize_fp8_tensor` | Per-tensor FP8 quantization |
| `'fp8'` | `lambda weights, profile: weights` | Identity (vLLM native) |
| `'fp8_vllm'` | `lambda weights, profile: weights` | Identity (vLLM native) |

**Sources:** [flash_rl/flash_quantization.py:118-126]()

### Profiling Functions

**Model Profiling API:**

- **`profiling_int8(model, quantized_model, profile_save_to)`** [flash_rl/flash_quantization.py:165-254](): Generates INT8 quantization profiles by comparing original and quantized models, computing input/output scales.

- **`profiling_fp8(quantized_model, profile_save_to)`** [flash_rl/flash_quantization.py:140-151](): Extracts FP8 quantization profiles from pre-quantized models by identifying `_scale` parameters.

**Sources:** [flash_rl/flash_quantization.py:165-254](), [flash_rl/flash_quantization.py:140-151]()

## Initialization and Configuration Module (`flash_rl.__init__`)

The initialization module handles environment-based patching activation and logging configuration.

### Environment-Based Activation

```mermaid
flowchart TD
    START["import flash_rl"]
    VLLM_CHECK{"check_vllm_installed()"}
    ENV_CHECK{"'FLASHRL_CONFIG' in os.environ"}
    
    PATCH_PROCESS["patch_vllm_process_weights_after_loading()"]
    PATCH_LLM["patch_vllm_llm()"]
    PATCH_RELOAD["patch_vllm_llm_test_reload()"]
    PATCH_FP32["patch_vllm_lmhead_to_fp32()"]
    
    SKIP["Skip patching"]
    
    START --> VLLM_CHECK
    VLLM_CHECK -->|"False"| SKIP
    VLLM_CHECK -->|"True"| ENV_CHECK
    ENV_CHECK -->|"False"| SKIP
    ENV_CHECK -->|"True"| PATCH_PROCESS
    
    PATCH_PROCESS --> PATCH_LLM
    PATCH_LLM --> PATCH_RELOAD
    PATCH_RELOAD --> PATCH_FP32
    
    PATCH_RELOAD -.->|"if FLASHRL_TEST_RELOAD"| PATCH_RELOAD
    PATCH_FP32 -.->|"if FLASHRL_LMHEAD_FP32=1"| PATCH_FP32
```

**Core Functions:**

- **`check_vllm_installed()`** [flash_rl/__init__.py:26-32](): Verifies vLLM availability before attempting patches.

- **`check_dist_initialized()`** [flash_rl/__init__.py:34-40](): Checks distributed training environment status.

**Sources:** [flash_rl/__init__.py:43-63](), [flash_rl/__init__.py:26-40]()

### Logging Configuration

FlashRL uses environment-controlled logging with the following variables:

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `FLASHRL_LOGGING_LEVEL` | Sets logging level | `"INFO"` |
| `FLASHRL_LOGGING_FILE` | Optional log file path | None (console only) |

**Sources:** [flash_rl/__init__.py:4-24]()

## Integration Points

### Environment Variable Integration

The API responds to these key environment variables for runtime behavior control:

| Variable | Module | Function | Purpose |
|----------|--------|----------|---------|
| `FLASHRL_CONFIG` | `vllm_patch` | `patch_vllm_llm` | Activates patching and specifies config |
| `FLASHRL_TEST_RELOAD` | `vllm_patch` | `patch_vllm_llm_test_reload` | Enables test model reloading |
| `FLASHRL_LMHEAD_FP32` | `vllm_patch` | `patch_vllm_lmhead_to_fp32` | Forces FP32 output precision |

**Sources:** [flash_rl/vllm_patch.py:377-378](), [flash_rl/vllm_patch.py:563-566](), [flash_rl/__init__.py:60-63]()

### Extension Points for Developers

**Adding New Quantization Methods:**

1. Implement quantization function following the signature: `fn(weights, profile) -> Iterator[(name, tensor)]`
2. Register in `quant_fn_map` [flash_rl/flash_quantization.py:118-126]()
3. Add corresponding profiling logic if needed

**Adding New Patch Points:**

1. Follow the pattern in `patch_vllm_llm()` [flash_rl/vllm_patch.py:357-546]()
2. Store original function with `beforeflashrl_` prefix
3. Apply patch through direct attribute assignment
4. Include status checking to prevent double-patching

**Sources:** [flash_rl/flash_quantization.py:118-131](), [flash_rl/vllm_patch.py:357-546]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [LICENSE](LICENSE)

</details>



This document provides essential project metadata, licensing information, and organizational details for FlashRL. It covers project structure, copyright terms, and version history to help users understand the project's legal status and development context.

For detailed licensing terms and version history, see [License and Release History](#6.1). For information about setting up a development environment and contributing to FlashRL, see [Development Setup](#6.2).

## Project Overview

FlashRL is a quantized rollout acceleration system designed to optimize reinforcement learning training workflows. The project serves as a middleware layer that patches the vLLM inference engine to enable memory-efficient quantized model operations during RL training cycles.

### Project Structure

The FlashRL codebase is organized into several key modules that handle different aspects of the quantization and patching system:

```mermaid
graph TD
    subgraph "FlashRL Core Modules"
        COMMANDS["flash_rl/commands.py<br/>CLI Interface"]
        PATCH["flash_rl/vllm_patch.py<br/>vLLM Runtime Patcher"]
        QUANT["flash_rl/flash_quantization.py<br/>Quantization Engine"]
        CONFIGS["flash_rl/configs/<br/>Configuration Management"]
    end
    
    subgraph "Project Files"
        LICENSE_FILE["LICENSE<br/>MIT License Terms"]
        HISTORY["HISTORY.rst<br/>Version History"]
        SETUP["setup.py<br/>Package Configuration"]
    end
    
    subgraph "Documentation"
        README["README.md<br/>User Documentation"]
        EXAMPLES["examples/<br/>Usage Examples"]
    end
    
    COMMANDS --> QUANT
    COMMANDS --> CONFIGS
    PATCH --> QUANT
    PATCH --> CONFIGS
    
    LICENSE_FILE -.-> "Legal Framework"
    HISTORY -.-> "Version Control"
    SETUP -.-> "Package Distribution"
```

**Project Component Mapping**

| Component | File Path | Primary Function |
|-----------|-----------|------------------|
| CLI Interface | `flash_rl/commands.py` | User command processing and configuration generation |
| Runtime Patcher | `flash_rl/vllm_patch.py` | vLLM modification and quantization integration |
| Quantization Engine | `flash_rl/flash_quantization.py` | Model quantization and profiling logic |
| Configuration System | `flash_rl/configs/` | Profile management and runtime configuration |

Sources: [flash_rl/commands.py](), [flash_rl/vllm_patch.py](), [flash_rl/flash_quantization.py](), [flash_rl/configs/]()

## Copyright and Licensing

FlashRL is released under the MIT License, providing broad permissions for use, modification, and distribution. The project is copyrighted by the Flash_RL Team as of 2025.

### License Summary

```mermaid
graph LR
    subgraph "MIT License Permissions"
        USE["Commercial Use"]
        MODIFY["Modification"]
        DISTRIBUTE["Distribution"]
        PRIVATE["Private Use"]
    end
    
    subgraph "License Requirements"
        COPYRIGHT["Include Copyright"]
        LICENSE_TEXT["Include License Text"]
    end
    
    subgraph "License Limitations"
        LIABILITY["No Liability"]
        WARRANTY["No Warranty"]
    end
    
    USE --> COPYRIGHT
    MODIFY --> COPYRIGHT
    DISTRIBUTE --> LICENSE_TEXT
    PRIVATE --> COPYRIGHT
    
    COPYRIGHT -.-> LIABILITY
    LICENSE_TEXT -.-> WARRANTY
```

**Key License Terms:**
- **Permissions**: Commercial use, modification, distribution, private use
- **Requirements**: Copyright notice and license text must be included
- **Limitations**: No warranty provided, no liability assumed

Sources: [LICENSE:1-21]()

## Version Information

FlashRL follows semantic versioning principles with major.minor.patch numbering:

### Current Release Status

| Version | Status | Description |
|---------|--------|-------------|
| 1.0.0 | Public Release | Initial stable release with core quantization features |

### Release Timeline

```mermaid
timeline
    title "FlashRL Release History"
    
    section 2025
        1.0.0 : Public release version
             : Core quantization features
             : vLLM patching system
             : CLI tools and configuration
```

The project has reached its first major stable release (1.0.0), indicating that the core functionality for quantized RL training acceleration is complete and ready for production use.

Sources: [HISTORY.rst:1]()

## Project Organization

FlashRL is organized as a Python package with a modular architecture that separates concerns between user interfaces, core functionality, and external system integration:

### Module Hierarchy

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI_COMMANDS["commands.py<br/>flashrl CLI commands"]
    end
    
    subgraph "Core Functionality Layer"
        QUANTIZATION["flash_quantization.py<br/>Quantization algorithms"]
        PATCHING["vllm_patch.py<br/>Runtime patching logic"]
    end
    
    subgraph "Configuration Layer"
        CONFIG_MGMT["configs/<br/>Profile and config management"]
    end
    
    subgraph "External Integration"
        VLLM_INTERFACE["vLLM Integration Points"]
        RL_FRAMEWORK["RL Framework Compatibility"]
    end
    
    CLI_COMMANDS --> QUANTIZATION
    CLI_COMMANDS --> CONFIG_MGMT
    PATCHING --> QUANTIZATION
    PATCHING --> CONFIG_MGMT
    
    PATCHING -.-> VLLM_INTERFACE
    CLI_COMMANDS -.-> RL_FRAMEWORK
```

This modular design enables FlashRL to act as a transparent middleware layer that can be easily integrated into existing RL training workflows without requiring significant changes to user code.

Sources: [flash_rl/](), [LICENSE:3](), [HISTORY.rst:1]()

---

For comprehensive license terms and detailed release notes, see [License and Release History](#6.1). For information about contributing to FlashRL development, including build setup and project structure details, see [Development Setup](#6.2).

---

# Page: License and Release History

# License and Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [LICENSE](LICENSE)
- [setup.py](setup.py)

</details>



This document provides licensing information and version history for FlashRL. It covers the legal terms under which FlashRL is distributed and tracks major releases and changes to the system.

For installation procedures and environment setup, see [Installation and Setup](#3.1). For development contribution guidelines, see [Development Setup](#6.2).

## License Terms

FlashRL is distributed under the MIT License, which permits unrestricted use, modification, and distribution of the software. The license provides broad permissions while limiting liability for the authors.

### MIT License Details

The complete license text is located in [LICENSE:1-21](). Key provisions include:

| Permission | Description |
|------------|-------------|
| **Use** | Commercial and non-commercial use permitted |
| **Modification** | Users may modify the source code |
| **Distribution** | Original and modified versions may be distributed |
| **Sublicensing** | Users may sublicense the software |
| **Private Use** | Private use is permitted |

**Copyright Notice**: Copyright (c) 2025 Flash_RL Team [LICENSE:3]()

**Warranty Disclaimer**: The software is provided "AS IS" without warranty of any kind [LICENSE:15-16]()

**Liability Limitation**: Authors are not liable for damages arising from software use [LICENSE:17-21]()

### License Requirements

Users must include the copyright notice and license text in all copies or substantial portions of the software [LICENSE:12-13]().

**Sources**: [LICENSE:1-21]()

## Release History

FlashRL follows semantic versioning for its releases. The current release history is maintained in the project's history file.

### Version Timeline

```mermaid
timeline
    title "FlashRL Release Timeline"
    
    section "1.0.0 Series"
        1.0.0 : Public Release Version
             : Initial quantized rollout system
             : vLLM patching infrastructure
             : CLI command interface
```

### Current Release: 1.0.0

The initial public release version includes the core FlashRL functionality:

- **Version**: 1.0.0 [HISTORY.rst:1]()
- **Release Type**: Public release version [HISTORY.rst:1]()
- **Package Name**: `flash_llm_rl` [setup.py:44]()
- **Development Status**: Pre-Alpha [setup.py:61]()

**Core Features in 1.0.0**:
- vLLM patching system for quantized inference
- CLI commands via `flashrl` entry point [setup.py:57]()
- Quantization profiling and configuration
- Environment-based activation system

**Sources**: [HISTORY.rst:1](), [setup.py:44](), [setup.py:61]()

## Package Distribution

FlashRL is distributed as a Python package through standard packaging mechanisms. The package configuration defines metadata, dependencies, and installation behavior.

### Package Metadata

```mermaid
graph TD
    subgraph "Package Definition"
        PKG["flash_llm_rl"]
        VER["1.0.0"]
        AUTH["Lucas Liu"]
        LIC["MIT License"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI Distribution"]
        WHEEL["Wheel Format"]
        SDIST["Source Distribution"]
    end
    
    subgraph "Installation"
        ENTRY["flashrl CLI entry point"]
        DEPS["Dependencies"]
        SETUP["usercustomize.py setup"]
    end
    
    PKG --> PYPI
    VER --> WHEEL
    AUTH --> SDIST
    LIC --> PYPI
    
    PYPI --> ENTRY
    WHEEL --> DEPS
    SDIST --> SETUP
    
    DEPS --> TORCH["torch"]
    DEPS --> TRANS["transformers"] 
    DEPS --> VLLM["vllm"]
    DEPS --> HF["huggingface_hub"]
```

### Package Configuration

| Attribute | Value | Source |
|-----------|-------|--------|
| **Name** | `flash_llm_rl` | [setup.py:44]() |
| **Version** | `1.0.0` | [setup.py:45]() |
| **Author** | Lucas Liu | [setup.py:49]() |
| **Email** | llychinalz@gmail.com | [setup.py:50]() |
| **URL** | https://github.com/yaof20/Flash-RL | [setup.py:51]() |
| **License** | MIT License | [setup.py:55]() |

### Dependencies

FlashRL requires several core dependencies for operation:

| Dependency | Purpose |
|------------|---------|
| `torch` | PyTorch framework for tensor operations |
| `transformers` | HuggingFace transformer models |
| `vllm` | LLM inference engine (patching target) |
| `huggingface_hub` | Model hub integration |

**Sources**: [setup.py:34-39]()

### Installation Behavior

The package setup includes automatic environment configuration through `setup_flashrl_env()` [setup.py:13-29]():

```mermaid
graph LR
    subgraph "Installation Process"
        INSTALL["pip install"]
        SETUP["setup_flashrl_env()"]
        CHECK["Check usercustomize.py"]
        IMPORT["Add flash_rl import"]
    end
    
    INSTALL --> SETUP
    SETUP --> CHECK
    CHECK --> IMPORT
    
    CHECK -->|"flash_rl not found"| WRITE["Write import statement"]
    CHECK -->|"flash_rl exists"| SKIP["Skip modification"]
    
    WRITE --> COMPLETE["Installation Complete"]
    SKIP --> COMPLETE
```

The setup function automatically adds `import flash_rl` to the site-packages `usercustomize.py` file [setup.py:28](), enabling FlashRL's import-time patching behavior.

**Sources**: [setup.py:13-29](), [setup.py:41]()

### Console Entry Points

The package provides the `flashrl` command-line interface through console script entry points:

- **Entry Point**: `flashrl=flash_rl.commands:run` [setup.py:57]()
- **Module**: `flash_rl.commands` 
- **Function**: `run`

This configuration enables users to execute FlashRL commands directly from the command line after installation.

**Sources**: [setup.py:56-58]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This document provides information for developers contributing to FlashRL, including development environment setup, project structure, and build processes. It covers the technical requirements and procedures needed to develop, test, and contribute to the FlashRL codebase.

For end-user installation instructions, see [Installation and Setup](#3.1). For information about using FlashRL's CLI tools, see [CLI Commands](#3.2).

## Prerequisites

FlashRL requires specific dependencies and environment configurations for development work. The project is built as a Python package that integrates with the PyTorch and vLLM ecosystems.

### Required Dependencies

The core dependencies are defined in the project's setup configuration:

| Dependency | Purpose |
|------------|---------|
| `torch` | PyTorch framework for tensor operations and neural networks |
| `transformers` | HuggingFace library for model loading and tokenization |
| `vllm` | Core inference engine that FlashRL patches |
| `huggingface_hub` | Model repository access and downloading |

### Development Environment Requirements

- Python 3.8+ with pip or conda package management
- CUDA-compatible GPU for testing quantized inference
- Sufficient disk space for model downloads and build artifacts
- Git for version control and contribution workflow

Sources: [setup.py:34-39]()

## Project Structure Overview

FlashRL follows a standard Python package structure with specialized components for vLLM integration and quantization support.

### Core Package Architecture

```mermaid
graph TD
    subgraph "flash_rl Package"
        COMMANDS["commands.py<br/>CLI entry point"]
        VLLM_PATCH["vllm_patch.py<br/>Runtime patching system"]
        QUANTIZATION["flash_quantization.py<br/>Quantization engine"]
        CONFIGS["configs/<br/>Configuration management"]
    end
    
    subgraph "Build System"
        SETUP["setup.py<br/>Package configuration"]
        GITIGNORE[".gitignore<br/>Version control rules"]
        HISTORY["HISTORY.rst<br/>Release notes"]
        README["README.md<br/>Documentation"]
    end
    
    subgraph "Generated Files"
        DIST["dist/<br/>Built packages"]
        BUILD["build/<br/>Build artifacts"]
        EGG_INFO["*.egg-info/<br/>Package metadata"]
    end
    
    SETUP -->|"builds"| DIST
    SETUP -->|"generates"| BUILD
    SETUP -->|"creates"| EGG_INFO
    
    COMMANDS -->|"implements"| CLI["flashrl command"]
    VLLM_PATCH -->|"modifies"| VLLM["vLLM behavior"]
    QUANTIZATION -->|"provides"| QUANT_FUNCS["Quantization functions"]
```

### File Organization

The `.gitignore` configuration reveals the expected development file structure:

| Directory/Pattern | Purpose |
|-------------------|---------|
| `__pycache__/`, `*.pyc` | Python bytecode cache files |
| `build/`, `dist/` | Package build and distribution artifacts |
| `*.egg-info/` | Package metadata generated during installation |
| `.venv/`, `venv/` | Virtual environment directories |
| `.pytest_cache/` | Test execution cache |
| `.ruff_cache/` | Code formatting and linting cache |

Sources: [.gitignore:1-203](), [setup.py:52]()

## Development Environment Setup

Setting up a development environment involves creating an isolated Python environment and installing FlashRL in development mode.

### Environment Creation and Activation

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant ENV as "Virtual Environment"
    participant PKG as "Package System"
    participant SITE as "Site Packages"
    
    DEV->>ENV: "python -m venv flash_rl_dev"
    DEV->>ENV: "source flash_rl_dev/bin/activate"
    DEV->>PKG: "pip install -e ."
    PKG->>SITE: "Install dependencies"
    PKG->>SITE: "Create usercustomize.py entry"
    PKG->>PKG: "Register flashrl console script"
    
    Note over SITE: "setup_flashrl_env() execution"
    SITE->>SITE: "Check existing usercustomize.py"
    SITE->>SITE: "Add 'import flash_rl' if needed"
```

### Installation Process

The `setup.py` script includes special environment setup logic that integrates FlashRL into the Python import system:

1. **Dependency Installation**: Core packages are installed automatically
2. **Console Script Registration**: The `flashrl` command is registered as an entry point
3. **Import System Integration**: A `usercustomize.py` file is modified to ensure FlashRL is importable

The `setup_flashrl_env()` function performs automatic environment configuration by checking for existing FlashRL imports in the site-packages `usercustomize.py` file and adding the import if not present.

Sources: [setup.py:13-30](), [setup.py:41](), [setup.py:56-58]()

## Build and Package Management

FlashRL uses setuptools for package building and distribution, with specific configuration for PyPI publishing.

### Build Configuration

```mermaid
graph LR
    subgraph "Source Files"
        SETUP_PY["setup.py"]
        FLASH_RL["flash_rl/ package"]
        README_MD["README.md"]
        HISTORY_RST["HISTORY.rst"]
    end
    
    subgraph "Build Process"
        SDIST["python setup.py sdist"]
        BDIST_WHEEL["python setup.py bdist_wheel"]
    end
    
    subgraph "Output Artifacts"
        TAR_GZ["dist/*.tar.gz<br/>Source distribution"]
        WHEEL["dist/*.whl<br/>Wheel distribution"]
    end
    
    SETUP_PY --> SDIST
    SETUP_PY --> BDIST_WHEEL
    FLASH_RL --> SDIST
    FLASH_RL --> BDIST_WHEEL
    README_MD --> SDIST
    HISTORY_RST --> SDIST
    
    SDIST --> TAR_GZ
    BDIST_WHEEL --> WHEEL
```

### Package Metadata

The package is configured with the following specifications:

| Field | Value |
|-------|-------|
| Package Name | `flash_llm_rl` |
| Version | `1.0.0` |
| Author | Lucas Liu |
| License | MIT License |
| Console Script | `flashrl=flash_rl.commands:run` |
| Development Status | Pre-Alpha |

### Build Commands

The setup script includes build commands documented in comments:

```bash
# Build source and wheel distributions
python setup.py sdist bdist_wheel

# Upload to PyPI
twine upload dist/*
```

Sources: [setup.py:1-2](), [setup.py:43-64]()

## Development Workflow

Developers working on FlashRL should follow established patterns for testing changes and ensuring compatibility with the vLLM patching system.

### Code Modification Workflow

```mermaid
graph TD
    subgraph "Development Cycle"
        EDIT["Edit source code<br/>flash_rl/*.py"]
        INSTALL["pip install -e ."]
        TEST_CLI["Test flashrl commands"]
        TEST_PATCH["Test vLLM patching"]
        DEBUG["Debug integration issues"]
    end
    
    subgraph "Integration Points"
        VLLM_TEST["Test with vLLM models"]
        ENV_TEST["Test environment variables"]
        CONFIG_TEST["Test configuration files"]
    end
    
    EDIT --> INSTALL
    INSTALL --> TEST_CLI
    TEST_CLI --> TEST_PATCH
    TEST_PATCH --> VLLM_TEST
    TEST_PATCH --> ENV_TEST
    TEST_PATCH --> CONFIG_TEST
    
    DEBUG --> EDIT
    VLLM_TEST --> DEBUG
    ENV_TEST --> DEBUG
    CONFIG_TEST --> DEBUG
```

### Testing Integration Points

Since FlashRL operates by patching vLLM at runtime, development testing must verify:

1. **Console Script Functionality**: The `flashrl` command executes properly
2. **Import System Integration**: The `usercustomize.py` modification works correctly
3. **vLLM Patching**: Runtime modifications to vLLM components function as expected
4. **Configuration Loading**: Environment variables and config files are processed correctly

### Development Installation

For active development, install FlashRL in editable mode:

```bash
pip install -e .
```

This allows changes to the source code to take effect without reinstalling the package.

Sources: [setup.py:56-58](), [setup.py:13-30]()

## Version Control and Contribution

The project uses Git for version control with standard Python project exclusions defined in `.gitignore`.

### Ignored Files and Directories

Development artifacts that should not be committed include:

- **Python bytecode**: `__pycache__/`, `*.pyc`, `*.pyo`
- **Build artifacts**: `build/`, `dist/`, `*.egg-info/`
- **Virtual environments**: `.venv/`, `venv/`, `ENV/`
- **IDE configurations**: `.vscode/`, `.idea/`
- **Testing artifacts**: `.pytest_cache/`, `.coverage`
- **Local configurations**: `.env`, `.envrc`

### Development Dependencies

Additional tools commonly used in development are recognized in the `.gitignore`:

- **Code formatting**: `.ruff_cache/` for Ruff formatter
- **Type checking**: `.mypy_cache/` for MyPy
- **Testing**: `.pytest_cache/`, `.coverage` for pytest and coverage
- **Documentation**: `docs/_build/` for Sphinx documentation

Sources: [.gitignore:1-203]()