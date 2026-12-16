<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 18 Optimizers · fetched 2026-11-19 -->

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [toolkit/optimizer.py](toolkit/optimizer.py)
- [toolkit/optimizers/adamconvrot.py](toolkit/optimizers/adamconvrot.py)
- [toolkit/optimizers/automagic2.py](toolkit/optimizers/automagic2.py)
- [toolkit/optimizers/automagic3.py](toolkit/optimizers/automagic3.py)
- [toolkit/optimizers/automagicEXPERIMENT.py](toolkit/optimizers/automagicEXPERIMENT.py)
- [toolkit/optimizers/prodigy_8bit.py](toolkit/optimizers/prodigy_8bit.py)
- [toolkit/optimizers/test_optimizers.py](toolkit/optimizers/test_optimizers.py)

</details>



This page documents the optimizer selection and configuration system in AI Toolkit. The framework provides a unified factory interface for instantiating various optimizer types, including memory-efficient 8-bit variants that enable training large models on consumer hardware. The optimizer system supports standard PyTorch optimizers as well as specialized adaptive optimizers with automatic learning rate discovery and fused-backward updates.

For information about training configuration and learning rate scheduling, see [Training Configuration](#2.4). For details on memory optimization strategies that work alongside 8-bit optimizers, see [Resource Management and Optimization](#6).

---

## Optimizer Factory Architecture

The optimizer system is built around a factory pattern implemented in the `get_optimizer` function. This function provides a unified interface for creating optimizer instances with consistent parameter handling across different optimizer types.

### Optimizer Factory Function

The `get_optimizer` function in [toolkit/optimizer.py:4-116]() serves as the central dispatch mechanism for optimizer creation. It accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `params` | Iterable | Model parameters to optimize |
| `optimizer_type` | str | Identifier for optimizer type (case-insensitive) |
| `learning_rate` | float | Base learning rate (default: 1e-6) |
| `optimizer_params` | dict | Additional optimizer-specific parameters |

**Factory Dispatch Diagram**

```mermaid
graph TB
    subgraph "Optimizer Factory"
        GetOptimizer["get_optimizer()<br/>(toolkit/optimizer.py:4-116)"]
        
        TypeCheck["Parse optimizer_type<br/>(case-insensitive)"]
        
        GetOptimizer --> TypeCheck
    end
    
    subgraph "Standard Optimizers"
        Adam["torch.optim.Adam"]
        AdamW["torch.optim.AdamW"]
        Adagrad["torch.optim.Adagrad"]
        Lion["lion_pytorch.Lion"]
    end
    
    subgraph "Adaptive Learning Rate"
        DAdapt["dadaptation.DAdaptAdam<br/>dadaptation.DAdaptLion"]
        Prodigy["prodigyopt.Prodigy"]
        Automagic["toolkit.optimizers.automagic.Automagic"]
        Automagic2["toolkit.optimizers.automagic2.Automagic2"]
        Automagic3["toolkit.optimizers.automagic3.Automagic3"]
        AutomagicExp["toolkit.optimizers.automagicEXPERIMENT.AutomagicEXPERIMENT"]
        AdamConvRot["toolkit.optimizers.adamconvrot.AdamConvRot"]
    end
    
    subgraph "8-bit Optimizers"
        BitsBytes["bitsandbytes.optim<br/>Adam8bit/AdamW8bit/Lion8bit"]
        Custom8bit["toolkit.optimizers.adam8bit.Adam8bit"]
        Prodigy8bit["toolkit.optimizers.prodigy_8bit.Prodigy8bit"]
    end
    
    subgraph "Memory-Efficient Variants"
        Adafactor["toolkit.optimizers.adafactor.Adafactor"]
    end
    
    TypeCheck -->|"'adam'/'adamw'"| Adam
    TypeCheck -->|"'adam'/'adamw'"| AdamW
    TypeCheck -->|"'adagrad'"| Adagrad
    TypeCheck -->|"'lion'"| Lion
    
    TypeCheck -->|"startswith('dadaptation')"| DAdapt
    TypeCheck -->|"startswith('prodigy')"| Prodigy
    TypeCheck -->|"'automagic'"| Automagic
    TypeCheck -->|"'automagic2'"| Automagic2
    TypeCheck -->|"'automagic3'"| Automagic3
    TypeCheck -->|"'automagicexperiment'"| AutomagicExp
    TypeCheck -->|"'adamconvrot'"| AdamConvRot
    
    TypeCheck -->|"endswith('8bit')"| BitsBytes
    TypeCheck -->|"'adam8'/'adamw8'"| Custom8bit
    TypeCheck -->|"startswith('prodigy8bit')"| Prodigy8bit
    
    TypeCheck -->|"'adafactor'"| Adafactor
```

Sources: [toolkit/optimizer.py:4-116]()

---

## Standard Optimizer Types

The framework supports several standard PyTorch optimizers with consistent parameter handling. All standard optimizers use a default epsilon value of `1e-6` for numerical stability. For detailed documentation on supported strings and their specific use cases, see [Optimizer Types](#18.1).

### Basic Optimizer Implementations

**Adam and AdamW**

The Adam family of optimizers is the most commonly used in diffusion model training. Implementation at [toolkit/optimizer.py:76-79]():

- `adam`: Standard Adam optimizer with coupled weight decay [toolkit/optimizer.py:76-77]()
- `adamw`: AdamW optimizer with decoupled weight decay (recommended) [toolkit/optimizer.py:78-79]()

Both use `eps=1e-6` by default and accept additional parameters via `optimizer_params`.

**Lion Optimizer**

Lion ([toolkit/optimizer.py:80-85]()) is an alternative optimizer that requires the `lion-pytorch` package. It typically requires lower learning rates than Adam.

**Adagrad**

Standard Adagrad implementation ([toolkit/optimizer.py:86-87]()) for sparse gradient scenarios.

**Optimizer Type Mapping Table**

| String Identifier | Implementation | Key Features |
|------------------|----------------|--------------|
| `'adam'` | `torch.optim.Adam` | Coupled weight decay, eps=1e-6 |
| `'adamw'` | `torch.optim.AdamW` | Decoupled weight decay, eps=1e-6 |
| `'lion'` | `lion_pytorch.Lion` | Lower memory, requires lower LR |
| `'adagrad'` | `torch.optim.Adagrad` | Adaptive per-parameter rates |
| `'adafactor'` | `toolkit.optimizers.adafactor.Adafactor` | Memory-efficient, factored moments |

Sources: [toolkit/optimizer.py:76-97]()

---

## 8-bit Optimizers

The 8-bit optimizer system enables training large models on consumer GPUs by quantizing optimizer states to 8-bit precision. This reduces memory usage by approximately 75% for optimizer states without significant quality degradation. For deep technical details on state storage, stochastic rounding, and the parameter swapping mechanism, see [8-bit and Automagic Optimizers](#18.2).

### 8-bit Optimizer Architecture

```mermaid
graph TB
    subgraph "8-bit Optimizer System"
        OptFactory["get_optimizer()"]
        
        BitCheck["Check optimizer_type<br/>endswith('8bit')"]
        
        OptFactory --> BitCheck
    end
    
    subgraph "BitsAndBytes Implementation"
        BNB_Adam["bitsandbytes.optim.Adam8bit<br/>(toolkit/optimizer.py:66-67)"]
        BNB_AdamW["bitsandbytes.optim.AdamW8bit<br/>(toolkit/optimizer.py:70-71)"]
        BNB_Lion["bitsandbytes.optim.Lion8bit<br/>(toolkit/optimizer.py:72-73)"]
        BNB_Mix["bitsandbytes.optim.AdEMAMix8bit<br/>(toolkit/optimizer.py:68-69)"]
    end
    
    subgraph "Custom Implementation"
        Custom_Adam["toolkit.optimizers.adam8bit.Adam8bit<br/>(toolkit/optimizer.py:55-62)"]
        Custom_Params["decouple parameter<br/>controls weight decay mode"]
    end
    
    subgraph "State Management"
        Auto8bit["Auto8bitTensor<br/>(toolkit/optimizers/optimizer_utils.py)"]
        StochRound["copy_stochastic()<br/>(toolkit/optimizers/optimizer_utils.py)"]
        GradAccum["stochastic_grad_accummulation<br/>(toolkit/optimizers/optimizer_utils.py)"]
    end
    
    BitCheck -->|"'adam8bit'"| BNB_Adam
    BitCheck -->|"'adamw8bit'"| BNB_AdamW
    BitCheck -->|"'lion8bit'"| BNB_Lion
    BitCheck -->|"'ademamix8bit'"| BNB_Mix
    
    BitCheck -->|"'adam8'"| Custom_Adam
    BitCheck -->|"'adamw8'"| Custom_Adam
    Custom_Adam --> Custom_Params
    
    BNB_Adam --> Auto8bit
    Custom_Adam --> Auto8bit
    Auto8bit --> StochRound
    Auto8bit --> GradAccum
```

### BitsAndBytes Optimizers

The primary 8-bit optimizer implementations come from the `bitsandbytes` library ([toolkit/optimizer.py:63-75]()):

**Supported Variants:**
- `adam8bit`: Adam with 8-bit states [toolkit/optimizer.py:66-67]()
- `adamw8bit`: AdamW with 8-bit states [toolkit/optimizer.py:70-71]()
- `lion8bit`: Lion with 8-bit states [toolkit/optimizer.py:72-73]()
- `ademamix8bit`: AdEMAMix with 8-bit states [toolkit/optimizer.py:68-69]()

### Custom 8-bit Implementation

The toolkit provides custom 8-bit Adam implementations ([toolkit/optimizer.py:55-62]()) with explicit control over weight decay coupling:

**String Identifiers:**
- `adam8`: Custom 8-bit Adam with coupled weight decay (`decouple=False`) [toolkit/optimizer.py:55-58]()
- `adamw8`: Custom 8-bit Adam with decoupled weight decay (`decouple=True`) [toolkit/optimizer.py:59-62]()

Sources: [toolkit/optimizer.py:55-75](), [toolkit/optimizers/prodigy_8bit.py:5-93]()

---

## Advanced Adaptive Optimizers

The framework includes optimizers with automatic learning rate discovery that adapt to the training dynamics without manual tuning.

### DAdaptation Family

DAdaptation optimizers ([toolkit/optimizer.py:13-29]()) automatically adjust learning rates during training. The optimizer uses a different learning rate scale where `1.0` is typical instead of `1e-4`.

**Key Characteristics:**
- Automatic learning rate adjustment: Values of `0.1` to `1.0` are typical, with `1.0` as default [toolkit/optimizer.py:18-20]().
- Backwards compatibility: `'dadaptation'` is deprecated in favor of `'dadaptationadam'` [toolkit/optimizer.py:25-29]().

### Prodigy Optimizer

Prodigy ([toolkit/optimizer.py:42-54]()) is an adaptive optimizer that estimates optimal step sizes using running averages.

**String Identifier:** `prodigy` [toolkit/optimizer.py:42]()

### Prodigy8bit Implementation

The custom 8-bit Prodigy implementation ([toolkit/optimizers/prodigy_8bit.py:8-170]()) combines adaptive learning rate discovery with memory-efficient state storage. It uses `stochastic_grad_accummulation` hooks for precision management [toolkit/optimizers/prodigy_8bit.py:91-93]().

**String Identifier:** `prodigy8bit` [toolkit/optimizer.py:31]()

### Automagic Optimizers

`Automagic` series are specialized adaptive optimizers developed for the toolkit. For more details, see [8-bit and Automagic Optimizers](#18.2).

**Automagic (v1)**
- **Stochastic Rounding**: Automatic setup of gradient accumulation hooks for non-fp32 parameters.

**Automagic2 (v2)**
- **Fused-Backward Update**: Uses `register_post_accumulate_grad_hook` to update parameters and free gradients as soon as they are computed, minimizing peak VRAM [toolkit/optimizers/automagic2.py:14-17](), [toolkit/optimizers/automagic2.py:57-60]().
- **Per-Parameter LR**: Maintains a single scalar learning rate per parameter matrix [toolkit/optimizers/automagic2.py:9-12]().
- **Stochastic Rounding**: Built-in stochastic rounding for `bfloat16` weight updates [toolkit/optimizers/automagic2.py:166-175]().

**Automagic3 (v3)**
- **Single Group LR**: Keeps one learning rate per parameter group, preventing layer runaway or freezing [toolkit/optimizers/automagic3.py:13-18](), [toolkit/optimizers/automagic3.py:54-58]().
- **Polarity History**: Tracks a window of update signs (default 4 bits) to decide whether to nudge LR up or down [toolkit/optimizers/automagic3.py:21-30]().
- **Fused Support**: Supports both fused-backward (low peak VRAM) and traditional `.step()` modes [toolkit/optimizers/automagic3.py:75-85]().

**AutomagicEXPERIMENT**
- **ConvRot 8-bit Storage**: Uses `_ConvRot8State` for int8 storage of optimizer moment state, utilizing Hadamard transforms to spread outliers [toolkit/optimizers/automagicEXPERIMENT.py:16-76]().
- **Full Per-Element Moment**: Combines the Automagic3 LR controller with a full per-element second moment (AdamW-style) instead of factored approximations [toolkit/optimizers/automagicEXPERIMENT.py:79-83]().
- **Momentum-Free**: Specifically designed with `beta1=0.0` as momentum breaks the period-2 overshoot detector [toolkit/optimizers/automagicEXPERIMENT.py:84-92]().

### AdamConvRot

AdamConvRot ([toolkit/optimizer.py:109-113]()) is an Adam/AdamW variant that stores both first and second moments in ConvRot n-bit codes, offering memory efficiency. It supports various quantization types like "convrot8" or "convrotint2" to "convrotint8" [toolkit/optimizers/adamconvrot.py:4-6]().

**Key Features:**
- **Quantized Moments**: Stores moments in ConvRot n-bit codes, reducing memory footprint [toolkit/optimizers/adamconvrot.py:8-15]().
- **Stochastic Requantization**: Applies EMA decay to block scales and adds increments with stochastic rounding, avoiding freezing of state [toolkit/optimizers/adamconvrot.py:20-33]().
- **Fused Operation**: Can operate in a fused-backward mode for lower peak VRAM, or a traditional unfused mode with stochastic gradient accumulation for low-precision parameters [toolkit/optimizers/adamconvrot.py:46-56]().

Sources: [toolkit/optimizer.py:13-113](), [toolkit/optimizers/automagic2.py:5-175](), [toolkit/optimizers/automagic3.py:9-127](), [toolkit/optimizers/automagicEXPERIMENT.py:16-149](), [toolkit/optimizers/adamconvrot.py:1-57]()

---

## Optimizer Selection Guidelines

### Memory Considerations

**8-bit Optimizers for Large Models:**
For models like FLUX.1 that require 24GB+ VRAM, 8-bit optimizers (like `adamw8bit` or `prodigy8bit`) are essential for reducing the footprint of optimizer states. `Automagic2`, `Automagic3`, and `AutomagicEXPERIMENT` provide additional savings by fusing updates into the backward pass [toolkit/optimizers/automagic2.py:14-17](), [toolkit/optimizers/automagic3.py:75-81](), [toolkit/optimizers/automagicEXPERIMENT.py:119-125]().

### Learning Rate Guidelines

**Standard Optimizers:**
- Adam/AdamW: `1e-4` to `1e-6` (typical: `1e-4`)
- Lion: Lower than Adam, typically `1e-5` to `1e-7`

**Adaptive Optimizers:**
- DAdaptation / Prodigy: `0.1` to `1.0` (default: `1.0`)

The factory automatically detects if a too-small learning rate is provided for adaptive types and defaults to `1.0` [toolkit/optimizer.py:17-20](), [toolkit/optimizer.py:46-49]().

### Optimizer Parameter Passthrough

The `optimizer_params` dictionary allows passing arbitrary parameters to underlying optimizer implementations. All parameters are passed directly to the optimizer constructor via `**optimizer_params` unpacking [toolkit/optimizer.py:77](), [toolkit/optimizer.py:67](), [toolkit/optimizers/automagic2.py:51](), [toolkit/optimizers/automagic3.py:122]().

Sources: [toolkit/optimizer.py:4-116](), [toolkit/optimizers/automagic2.py:24-51](), [toolkit/optimizers/automagic3.py:93-127](), [toolkit/optimizers/automagicEXPERIMENT.py:142-149]()

---

