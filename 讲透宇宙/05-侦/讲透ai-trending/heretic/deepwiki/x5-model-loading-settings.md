<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page Model Loading Settings · fetched 2026-12-07 -->

# Model Loading Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.default.toml](config.default.toml)
- [src/heretic/model.py](src/heretic/model.py)

</details>



This page documents the configuration parameters that control how models are loaded and initialized by Heretic. These settings determine model precision, quantization, device placement, residency validation, and batch processing behavior.

## Overview

Model loading settings control the initial setup of language models before any modification or residual analysis takes place. The configuration system attempts multiple loading strategies sequentially to ensure compatibility across diverse hardware configurations. All settings in this category are defined within the `Settings` class and can be overridden via `config.toml`.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `dtypes` | `list[str]` | `["auto", "float16", "bfloat16", "float32"]` | PyTorch data types to try in order |
| `quantization` | `QuantizationMethod` | `"none"` | Quantization strategy (e.g. `bnb_4bit`) |
| `device_map` | `str \| dict` | `"auto"` | Accelerate device placement strategy |
| `max_memory` | `dict[str, str]` | `None` | Memory limits per device |
| `offload_outputs_to_cpu` | `bool` | `true` | Move analysis tensors to CPU to save VRAM |
| `trust_remote_code` | `bool` | `None` | Allow execution of custom model code |
| `model_commit` | `str \| None` | `None` | Specific git commit or branch for Hugging Face weights |
| `batch_size` | `int` | `0` | Sequences per batch (0 = auto-detection) |

Sources: [src/heretic/model.py:144-181](), [config.default.toml:6-40]()

## Model Initialization Flow

The `Model` class constructor orchestrates the loading process. Initialization follows a multi-stage pattern with fallback mechanisms for data types, revision pinning via `model_commit`, tokenizer setup with left-padding enforcement, and residency checks.

Title: "Model Loading and Dtype Fallback Logic"
```mermaid
flowchart TD
    Start["Model.__init__(settings)"] --> CheckCommit["Check settings.model_commit"]
    CheckCommit --> LoadTokenizer["Load tokenizer via<br/>AutoTokenizer.from_pretrained()"]
    LoadTokenizer --> CheckPad{"tokenizer.pad_token<br/>is None?"}
    CheckPad -->|Yes| SetPad["Set pad_token = eos_token<br/>padding_side = 'left'"]
    CheckPad -->|No| IterDtype
    SetPad --> IterDtype["Iterate over settings.dtypes"]
    
    IterDtype --> TryLoad["Try AutoModelForCausalLM.from_pretrained()<br/>with current dtype, quantization, and device_map"]
    TryLoad --> CheckResident["Call check_model_resident()"]
    CheckResident --> Success{"All weights resident?"}
    
    Success -->|No| Cleanup["model = None<br/>empty_cache()"]
    Cleanup --> MoreDtype{"More dtypes<br/>to try?"}
    MoreDtype -->|Yes| IterDtype
    MoreDtype -->|No| Fail["Raise Exception:<br/>Model does not fit or failed to load"]
    
    Success -->|Yes| End["Model ready"]
```

Sources: [src/heretic/model.py:36-68](), [src/heretic/model.py:144-181]()

## Data Type Selection and Fallback

### The `dtypes` Parameter

The `dtypes` parameter specifies an ordered list of PyTorch data types to attempt during model loading [config.default.toml:6-17](). The system iterates through this list sequentially until model initialization succeeds:

1. **`"auto"`**: Automatically infers precision from the model configuration (usually resolves to `bfloat16` on modern hardware).
2. **`"float16"`**: Fallback for older hardware lacking native `bfloat16` support.
3. **`"bfloat16"`**: Explicit fallback if `"auto"` resolved to an incompatible or failing format.
4. **`"float32"`**: Maximum compatibility fallback (will fail if VRAM is insufficient).

Sources: [config.default.toml:6-17](), [src/heretic/model.py:144-181]()

## Quantization and Memory Management

### Quantization and Residency

Heretic supports 4-bit quantization via the `bitsandbytes` library (`quantization = "bnb_4bit"`) [config.default.toml:19-22](). 

Additionally, the `check_model_resident()` function inspects the loaded model's parameters to ensure no weights remain on the meta device or were improperly offloaded to disk [src/heretic/model.py:47-67](). If any parameters have `param.is_meta`, an exception is raised instructing the user to adjust `device_map` or enable 4-bit quantization [src/heretic/model.py:51-67]().

### Memory Configuration Parameters

- **`device_map`**: Passed directly to Accelerate to control layer distribution across available devices [config.default.toml:24-25]().
- **`max_memory`**: Enforces strict memory ceilings per device identifier [config.default.toml:27-28]().
- **`offload_outputs_to_cpu`**: When set to `true`, intermediate analysis tensors (residuals, logprobs) are immediately offloaded to host CPU memory to minimize peak VRAM utilization [config.default.toml:30-34]().
- **`trust_remote_code`**: Governs whether custom architecture code supplied by model repositories is executed [config.default.toml:72]().
- **`model_commit`**: Pins the model loading routine to a specific Git revision hash, tag, or branch on the Hugging Face Hub via `revision_kwargs` [src/heretic/model.py:148-150]().

Sources: [src/heretic/model.py:47-67](), [src/heretic/model.py:148-150](), [config.default.toml:19-34]()

## Batch Processing Configuration

### Batch Size Autodetection

Batching accelerates token generation, prompt evaluation, and residual extraction. 

- **`batch_size`**: Controls the number of input sequences processed concurrently. Setting this to `0` triggers automatic batch size profiling [config.default.toml:36-37]().
- **`max_batch_size`**: Defines the upper bound when Heretic automatically probes for optimal hardware throughput [config.default.toml:39-40]().

Sources: [config.default.toml:36-40]()

## Code Entity Association

The following diagram maps configuration attributes to the concrete Python classes and functions responsible for enforcing them.

Title: "Configuration to Code Mapping"
```mermaid
graph TD
    subgraph "Configuration_Space"
        S_DT["Settings.dtypes"]
        S_QU["Settings.quantization"]
        S_DM["Settings.device_map"]
        S_MC["Settings.model_commit"]
        S_OC["Settings.offload_outputs_to_cpu"]
        S_BS["Settings.batch_size"]
    end

    subgraph "Code_Entity_Space"
        M_INIT["Model.__init__"]
        C_RES["check_model_resident"]
        U_BAT["batchify"]
    end

    S_DT --> M_INIT
    S_QU --> M_INIT
    S_DM --> M_INIT
    S_MC --> M_INIT
    M_INIT --> C_RES
    S_OC --> M_INIT
    S_BS --> U_BAT

    M_INIT --> HF_LOAD["AutoModelForCausalLM.from_pretrained"]
    C_RES --> EXC["Exception (Meta Weights Detected)"]
```

Sources: [src/heretic/model.py:36-68](), [src/heretic/model.py:144-181](), [config.default.toml:6-40]()

---

