<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 10 Configuration and Customization · fetched 2026-11-19 -->

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/DeepSeek-on-KTransformers.png](doc/assets/DeepSeek-on-KTransformers.png)
- [doc/en/Docker.md](doc/en/Docker.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/deepseek-v2-injection.md](doc/en/deepseek-v2-injection.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)
- [doc/en/multi-gpu-tutorial.md](doc/en/multi-gpu-tutorial.md)

</details>



This document provides a comprehensive reference for configuring KTransformers through YAML injection rules and server parameters. It covers the syntax and semantics of optimization rules, server configuration options for different deployment modes, and the underlying operator injection system that enables modular customization of model behavior.

For deployment-specific guides, see [Inference Serving](#6). For hardware-specific optimizations, see [Hardware Acceleration](#7). For model-specific configurations, see [Model Deployment Guides](#9).

## Purpose and Scope

This page documents:
- **YAML Optimization Rules**: Syntax for specifying module replacement, device placement, and operator selection.
- **Server Configuration**: Parameters for `balance_serve`, `local_chat`, and SGLang integration.
- **Injection Mechanism**: How rules are matched, applied, and extended with custom operators.

---

## YAML Optimization Rules

YAML injection rules form the core configuration mechanism in KTransformers. Each rule specifies which modules in the model should be replaced with optimized operators, where they should execute (CPU/GPU), and which backend implementation to use.

### Rule Structure

Every YAML rule consists of two primary sections: `match` and `replace`.

```mermaid
graph TB
    subgraph "YAML Rule Structure"
        RULE["YAML Rule"]
        MATCH["match section<br/>Criteria to identify modules"]
        REPLACE["replace section<br/>Replacement specification"]
        
        RULE --> MATCH
        RULE --> REPLACE
    end
    
    subgraph "Match Criteria"
        NAME["name: regex pattern"]
        CLASS["class: torch.nn.Module"]
        BOTH["Both name AND class<br/>(conjunction)"]
        
        MATCH --> NAME
        MATCH --> CLASS
        MATCH --> BOTH
    end
    
    subgraph "Replace Specification"
        NEWCLASS["class: KTransformers operator"]
        KWARGS["kwargs: initialization params"]
        DEVICE["device: initial device"]
        RECURSIVE["recursive: bool"]
        
        REPLACE --> NEWCLASS
        REPLACE --> KWARGS
        REPLACE --> DEVICE
        REPLACE --> RECURSIVE
    end
    
    subgraph "Runtime Behavior"
        PREFILL["prefill_device: device for prefill"]
        GENERATE["generate_device: device for generate"]
        OUT["out_device: output device"]
        OP["prefill_op/generate_op: backend"]
        
        KWARGS --> PREFILL
        KWARGS --> GENERATE
        KWARGS --> OUT
        KWARGS --> OP
    end
```

**Sources:** [doc/en/deepseek-v2-injection.md:66-161](), [doc/en/SFT/injection_tutorial.md:18-37]()

### Match Criteria

The `match` section identifies which modules to replace using one or both of the following:

| Criterion | Type | Description | Example |
|-----------|------|-------------|---------|
| `name` | Regex string | Module name pattern in the model hierarchy | `"^model\\.layers\\..*\\.self_attn$"` |
| `class` | Python class path | Exact class type match | `torch.nn.Linear` |

When both `name` and `class` are specified, modules must satisfy **both** conditions (logical AND). [doc/en/deepseek-v2-injection.md:87-149](), [doc/en/SFT/injection_tutorial.md:32-32]()

### Replace Specification

The `replace` section defines the new operator and its configuration:

| Field | Required | Description |
|-------|----------|-------------|
| `class` | Yes | Fully-qualified class name of replacement operator |
| `device` | No | Initial device for module (e.g., `"cpu"`, `"cuda:0"`) |
| `kwargs` | No | Dictionary of initialization parameters |
| `recursive` | No | Whether to recursively inject submodules (default: `true`) |

**Sources:** [doc/en/deepseek-v2-injection.md:87-161](), [doc/en/SFT/injection_tutorial.md:33-37]()

### Device Placement Keywords

Many operators support different execution strategies for prefill and generation phases [doc/en/deepseek-v2-injection.md:99-121]():

```yaml
kwargs:
  prefill_device: "cuda"      # Device during prefill phase
  prefill_op: "KExpertsTorch" # Operator backend for prefill
  generate_device: "cpu"      # Device during generation phase
  generate_op: "KExpertsCPU"  # Operator backend for generation
  out_device: "cuda"          # Device for output tensor
```

**Common operator backends:**
- **CPU backends**: `KExpertsCPU`, `KLinearCPUInfer` (uses llamafile or AMX) [doc/en/deepseek-v2-injection.md:39-40](), [doc/en/SFT/injection_tutorial.md:67-71]()
- **GPU backends**: `KExpertsMarlin`, `KLinearMarlin`, `KLinearFP8` (uses Marlin or Triton FP8 kernels) [doc/en/deepseek-v2-injection.md:39-40](), [doc/en/SFT/injection_tutorial.md:65-70]()
- **Torch fallback**: `KExpertsTorch`, `KLinearTorch` (standard PyTorch) [doc/en/SFT/injection_tutorial.md:66-69]()

### Rule Priority and Ordering

Rules are evaluated in **sequential order** from top to bottom. The **first matching rule** is applied to each module. Subsequent rules that match the same module are ignored [doc/en/multi-gpu-tutorial.md:116-116]().

```yaml
# This rule matches layers 4-8 and will be applied first
- match:
    name: "^model\\.layers\\.([4-8])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cuda:0"
      generate_op: "KExpertsMarlin"

# This rule matches layers 0-29 but won't apply to 4-8 (already matched above)
- match:
    name: "^model\\.layers\\.(0|[1-9]|[12][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op: "KExpertsCPU"
```

**Sources:** [doc/en/multi-gpu-tutorial.md:88-117]()

### Recursive Injection Control

The `recursive` flag controls whether injection continues into submodules. Setting `recursive: False` is essential when replacing modules like `nn.ModuleList` (e.g., MoE experts) with custom wrappers like `KTransformersExperts`, as the wrapper handles all submodules internally [doc/en/deepseek-v2-injection.md:106-121](), [doc/en/SFT/injection_tutorial.md:103-113]().

---

## Server Configuration

KTransformers supports multiple deployment backends, each with specific configuration parameters.

### Configuration File Structure

```mermaid
graph LR
    subgraph "Configuration Sources"
        CLI["Command-line Arguments"]
        YAML["YAML Config File<br/>optimize_config_path"]
        ENV["Environment Variables<br/>USE_KT, KT_KERNEL_CPU_VARIANT"]
    end
    
    subgraph "Server Backends"
        LOCAL["local_chat<br/>Single request"]
        BALANCE["balance_serve<br/>Multi-concurrency"]
        SGLANG["SGLang<br/>Production serving"]
    end
    
    subgraph "Core Parameters"
        MODEL["model_path<br/>gguf_path"]
        COMPUTE["cpu_infer<br/>max_new_tokens"]
        BATCH["chunk_size<br/>max_batch_size"]
        CACHE["cache_lens<br/>KV cache allocation"]
    end
    
    CLI --> LOCAL
    CLI --> BALANCE
    CLI --> SGLANG
    
    YAML --> LOCAL
    YAML --> BALANCE
    YAML --> SGLANG
    
    ENV --> LOCAL
    ENV --> BALANCE
    
    LOCAL --> MODEL
    LOCAL --> COMPUTE
    
    BALANCE --> MODEL
    BALANCE --> COMPUTE
    BALANCE --> BATCH
    BALANCE --> CACHE
    
    SGLANG --> MODEL
    SGLANG --> COMPUTE
    SGLANG --> BATCH
```

**Sources:** [doc/en/kt-kernel/kt-kernel_intro.md:140-148](), [doc/en/balance-serve.md:114-134]()

### Common Parameters

These parameters apply across all deployment modes [doc/en/balance-serve.md:114-125]():

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `--model_path` | Path | Local directory containing model config files | `/mnt/models/DeepSeek-V3` |
| `--gguf_path` | Path | Directory containing GGUF quantized weights | `/mnt/models/DeepSeek-V3-GGUF/` |
| `--optimize_config_path` | Path | YAML file with injection rules | `ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml` |
| `--cpu_infer` | Integer | Number of CPU threads for inference | `62` |
| `--max_new_tokens` | Integer | Maximum output token length | `1024` |

**Sources:** [doc/en/balance-serve.md:114-125](), [doc/en/Docker.md:28-28]()

### balance_serve Backend

The `balance_serve` backend provides multi-concurrency support through asynchronous concurrent scheduling in C++, including continuous batching and chunked prefill.

**Specific parameters [doc/en/balance-serve.md:129-134]():**
- `--backend_type`: Set to `balance_serve`.
- `--max_batch_size`: Maximum number of requests processed in a single run by the engine.
- `--chunk_size`: Maximum number of tokens processed in a single run.
- `--cache_lens`: Total length of KV cache allocated by the scheduler (shared space).

**Sources:** [doc/en/balance-serve.md:114-134]()

---

## Operator Injection System

The injection system is the core mechanism that transforms standard Transformers models into optimized KTransformers models at load time [doc/en/deepseek-v2-injection.md:66-74]().

### Injection Flow

```mermaid
graph TB
    subgraph "Model Loading"
        INIT["Model Initialization<br/>AutoModelForCausalLM"]
        META["Initialized on<br/>meta device"]
    end
    
    subgraph "Injection Phase"
        LOAD["optimize_and_load_config()"]
        TRAVERSE["Traverse model hierarchy<br/>depth-first search"]
        MATCH["Match each module<br/>against YAML rules"]
        FIRST["First matching rule wins"]
    end
    
    subgraph "Rule Application"
        REPLACE["Replace module class"]
        TRANSFER["Transfer attributes<br/>to new instance"]
        PARENT["Update parent references"]
        RECURSE{"recursive: True?"}
        CHILDREN["Inject submodules"]
    end
    
    INIT --> META
    META --> LOAD
    LOAD --> TRAVERSE
    TRAVERSE --> MATCH
    MATCH --> FIRST
    FIRST --> REPLACE
    REPLACE --> TRANSFER
    TRANSFER --> PARENT
    PARENT --> RECURSE
    RECURSE -->|Yes| CHILDREN
    RECURSE -->|No| CHILDREN
```

**Sources:** [doc/en/deepseek-v2-injection.md:66-74](), [doc/en/SFT/injection_tutorial.md:18-40]()

### Key Operators

- **`KDeepseekV2Attention`**: Optimized MLA operator that absorbs decompression matrices into weights, significantly reducing KV cache size [doc/en/deepseek-v2-injection.md:31-32](), [doc/en/SFT/injection_tutorial.md:72-72]().
- **`KTransformersExperts`**: MoE expert wrapper supporting `KExpertsCPU` (llamafile/AMX) and `KExpertsMarlin` (GPU) backends [doc/en/deepseek-v2-injection.md:39-40](), [doc/en/SFT/injection_tutorial.md:69-71]().
- **`KDeepseekV2Model`**: Top-level model wrapper that manages layer distribution across multiple GPUs via `transfer_map` [doc/en/multi-gpu-tutorial.md:16-26]().
- **`KTransformersLinearLora`**: Specialized operator for fine-tuning that inherits from both `KTransformersLinear` and `LoraLayer` to support LoRA parameters alongside high-performance paths [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().

**Sources:** [doc/en/deepseek-v2-injection.md:31-40](), [doc/en/multi-gpu-tutorial.md:16-26](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]()

For more details on specific configuration areas, see:
- [Optimization Rules (YAML)](#10.1)
- [Server Configuration](#10.2)
- [Operator Injection System](#10.3)

---

