<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 4 Framework Integration · fetched 2026-11-28 -->

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/fab_projections.py](autoattack/fab_projections.py)
- [autoattack/fab_pt.py](autoattack/fab_pt.py)
- [autoattack/other_utils.py](autoattack/other_utils.py)
- [autoattack/utils_tf.py](autoattack/utils_tf.py)
- [autoattack/utils_tf2.py](autoattack/utils_tf2.py)

</details>



This document explains how AutoAttack provides unified adversarial attack capabilities across different machine learning frameworks through adapter patterns and direct integration. AutoAttack supports PyTorch models natively and TensorFlow models (both 1.x and 2.x) through specialized adapter classes that handle framework-specific operations and data format conversions.

For information about the specific attack algorithms that leverage this framework integration, see [Attack Algorithms](#3). For examples of using AutoAttack with different frameworks, see [Examples and Tutorials](#7).

## Architecture Overview

AutoAttack implements framework integration through a combination of direct support and adapter patterns, enabling a unified interface regardless of the underlying ML framework:

```mermaid
graph TB
    subgraph UserModels["User Model Space"]
        PT_MODEL["PyTorch Models<br/>torch.nn.Module"]
        TF1_MODEL["TensorFlow 1.x Models<br/>Session-based"]
        TF2_MODEL["TensorFlow 2.x Models<br/>tf.keras.Model"]
    end
    
    subgraph AdapterLayer["Adapter Layer"]
        PT_DIRECT["Direct Integration<br/>NCHW format"]
        TF1_ADAPTER["utils_tf.ModelAdapter<br/>Session management"]
        TF2_ADAPTER["utils_tf2.ModelAdapter<br/>GradientTape"]
    end
    
    subgraph CommonInterface["Unified Interface"]
        PREDICT["predict(x)"]
        GRAD_LOGITS["grad_logits(x)"]
        GRAD_XENT["get_logits_loss_grad_xent(x, y)"]
        GRAD_DLR["get_logits_loss_grad_dlr(x, y)"]
        GRAD_TARGET["get_logits_loss_grad_target(x, y, y_target)"]
    end
    
    subgraph AttackLayer["Attack Implementation Layer"]
        FAB_PT["FABAttack_PT"]
        APGD["APGDAttack"]
        SQUARE["SquareAttack"]
    end
    
    PT_MODEL --> PT_DIRECT
    TF1_MODEL --> TF1_ADAPTER
    TF2_MODEL --> TF2_ADAPTER
    
    PT_DIRECT --> PREDICT
    TF1_ADAPTER --> PREDICT
    TF2_ADAPTER --> PREDICT
    
    PREDICT --> GRAD_LOGITS
    PREDICT --> GRAD_XENT
    PREDICT --> GRAD_DLR
    PREDICT --> GRAD_TARGET
    
    GRAD_LOGITS --> FAB_PT
    GRAD_XENT --> APGD
    GRAD_DLR --> APGD
    GRAD_TARGET --> FAB_PT
```

**Sources:** [autoattack/fab_pt.py:20-70](), [autoattack/utils_tf.py:5-42](), [autoattack/utils_tf2.py:5-42]()

## PyTorch Integration

PyTorch models are supported directly without requiring adapter classes. Attack implementations like `FABAttack_PT` work directly with PyTorch tensors and operations:

```mermaid
graph LR
    subgraph PyTorchFlow["PyTorch Integration Flow"]
        PT_INPUT["PyTorch Model<br/>torch.nn.Module"]
        PT_PREDICT["model.forward()"]
        PT_GRAD["torch.autograd"]
        PT_ATTACKS["Attack Classes<br/>FABAttack_PT"]
    end
    
    PT_INPUT --> PT_PREDICT
    PT_PREDICT --> PT_GRAD
    PT_GRAD --> PT_ATTACKS
    
    subgraph DataFormat["Data Format"]
        NCHW["NCHW<br/>[batch, channels, height, width]"]
    end
    
    PT_INPUT --> NCHW
```

Key characteristics of PyTorch integration:

| Component | Implementation | Key Features |
|-----------|----------------|--------------|
| **Model Interface** | Direct `predict` function | No wrapper required |
| **Data Format** | NCHW (channels first) | Native PyTorch format |
| **Gradient Computation** | `torch.autograd` | Native automatic differentiation |
| **Memory Management** | PyTorch tensors | GPU/CPU handling automatic |

**Sources:** [autoattack/fab_pt.py:35-70]()

## TensorFlow Integration

TensorFlow models require adapter classes that handle framework-specific operations and provide the unified interface expected by AutoAttack's attack algorithms.

### TensorFlow 1.x Adapter

The `utils_tf.ModelAdapter` class provides TensorFlow 1.x integration through session-based operations:

```mermaid
graph TB
    subgraph TF1_Integration["TensorFlow 1.x Integration"]
        TF1_SESS["tf.Session"]
        TF1_PLACEHOLDERS["tf.placeholders<br/>x_input, y_input, y_target"]
        TF1_OPS["Pre-computed Operations<br/>logits, grads, losses"]
        TF1_ADAPTER["utils_tf.ModelAdapter"]
    end
    
    subgraph TF1_Methods["ModelAdapter Methods"]
        TF1_PREDICT["predict(x)"]
        TF1_GRAD_LOGITS["grad_logits(x)"]
        TF1_GRAD_XENT["get_logits_loss_grad_xent(x, y)"]
        TF1_GRAD_DLR["get_logits_loss_grad_dlr(x, y)"]
    end
    
    subgraph DataConversion["Data Format Conversion"]
        PT_TENSOR["PyTorch Tensor<br/>NCHW"]
        NP_ARRAY["NumPy Array<br/>NHWC"]
        TF1_FEED["Feed Dict"]
    end
    
    TF1_SESS --> TF1_PLACEHOLDERS
    TF1_PLACEHOLDERS --> TF1_OPS
    TF1_OPS --> TF1_ADAPTER
    
    TF1_ADAPTER --> TF1_PREDICT
    TF1_ADAPTER --> TF1_GRAD_LOGITS
    TF1_ADAPTER --> TF1_GRAD_XENT
    TF1_ADAPTER --> TF1_GRAD_DLR
    
    PT_TENSOR --> NP_ARRAY
    NP_ARRAY --> TF1_FEED
    TF1_FEED --> TF1_SESS
```

Key implementation details:

- **Session Management**: Uses `tf.Session` for computation [autoattack/utils_tf.py:8]()
- **Pre-computed Gradients**: Gradients are computed once during initialization for efficiency [autoattack/utils_tf.py:14-18]()
- **Data Format Conversion**: Uses `np.moveaxis` to convert between NCHW and NHWC formats [autoattack/utils_tf.py:43-44]()

**Sources:** [autoattack/utils_tf.py:5-89]()

### TensorFlow 2.x Adapter

The `utils_tf2.ModelAdapter` class provides TensorFlow 2.x integration using eager execution and `GradientTape`:

```mermaid
graph TB
    subgraph TF2_Integration["TensorFlow 2.x Integration"]
        TF2_MODEL["tf.keras.Model"]
        TF2_TAPE["tf.GradientTape"]
        TF2_EAGER["Eager Execution"]
        TF2_ADAPTER["utils_tf2.ModelAdapter"]
    end
    
    subgraph TF2_Methods["ModelAdapter Methods"]
        TF2_PREDICT["predict(x)"]
        TF2_JACOBIAN["__get_jacobian(x)"]
        TF2_GRAD_XENT["__get_grad_xent(x, y)"]
        TF2_GRAD_DLR["__get_grad_dlr(x, y)"]
    end
    
    subgraph AutoDetection["Automatic Channel Detection"]
        CONV_LAYER["Conv2D Layers<br/>data_format attribute"]
        INPUT_SHAPE["Model Input Shape<br/>Heuristic analysis"]
        CHANNELS_LAST["channels_last<br/>NHWC"]
        CHANNELS_FIRST["channels_first<br/>NCHW"]
    end
    
    TF2_MODEL --> TF2_ADAPTER
    TF2_EAGER --> TF2_TAPE
    TF2_TAPE --> TF2_ADAPTER
    
    TF2_ADAPTER --> TF2_PREDICT
    TF2_ADAPTER --> TF2_JACOBIAN
    TF2_ADAPTER --> TF2_GRAD_XENT
    TF2_ADAPTER --> TF2_GRAD_DLR
    
    TF2_MODEL --> CONV_LAYER
    TF2_MODEL --> INPUT_SHAPE
    CONV_LAYER --> CHANNELS_LAST
    CONV_LAYER --> CHANNELS_FIRST
    INPUT_SHAPE --> CHANNELS_LAST
    INPUT_SHAPE --> CHANNELS_FIRST
```

Advanced features of TensorFlow 2.x adapter:

- **Automatic Channel Ordering Detection**: Analyzes model layers and input shapes [autoattack/utils_tf2.py:44-91]()
- **tf.function Decoration**: Uses `@tf.function` for performance optimization [autoattack/utils_tf2.py:180-182]()
- **Dynamic Gradient Computation**: Uses `tf.GradientTape` for on-demand gradient calculation [autoattack/utils_tf2.py:193-198]()

**Sources:** [autoattack/utils_tf2.py:5-500]()

## Data Format Handling

AutoAttack handles the fundamental difference in data format conventions between PyTorch (NCHW) and TensorFlow (NHWC):

```mermaid
graph LR
    subgraph InputFormat["Input Data Formats"]
        PT_FORMAT["PyTorch<br/>NCHW<br/>[batch, channels, height, width]"]
        TF_FORMAT["TensorFlow<br/>NHWC<br/>[batch, height, width, channels]"]
    end
    
    subgraph ConversionLayer["Format Conversion"]
        TF1_CONV["utils_tf.py<br/>np.moveaxis(x, 1, 3)"]
        TF2_CONV["utils_tf2.py<br/>tf.transpose(x, [0,2,3,1])"]
    end
    
    subgraph UnifiedInterface["Unified Interface"]
        COMMON_API["Common predict() API<br/>Always expects PyTorch tensors"]
    end
    
    PT_FORMAT --> COMMON_API
    TF_FORMAT --> TF1_CONV
    TF_FORMAT --> TF2_CONV
    TF1_CONV --> COMMON_API
    TF2_CONV --> COMMON_API
```

| Framework | Input Format | Conversion Method | Output Format |
|-----------|--------------|-------------------|---------------|
| **PyTorch** | NCHW | None (direct) | PyTorch tensor |
| **TensorFlow 1.x** | NHWC | `np.moveaxis(x, 1, 3)` | PyTorch tensor |
| **TensorFlow 2.x** | NHWC | `tf.transpose(x, [0,2,3,1])` | PyTorch tensor |

**Sources:** [autoattack/utils_tf.py:43-44](), [autoattack/utils_tf2.py:323-325]()

## Common Interface Methods

All framework adapters implement a consistent set of methods that attack algorithms can rely on:

| Method | Purpose | Return Values |
|--------|---------|---------------|
| `predict(x)` | Forward pass inference | Logits tensor |
| `grad_logits(x)` | Jacobian computation | Logits, gradients |
| `get_logits_loss_grad_xent(x, y)` | Cross-entropy loss and gradient | Logits, loss, gradient |
| `get_logits_loss_grad_dlr(x, y)` | DLR loss and gradient | Logits, loss, gradient |
| `get_logits_loss_grad_target(x, y, y_target)` | Targeted loss and gradient | Logits, loss, gradient |

```mermaid
graph TB
    subgraph InterfaceSpec["Common Interface Specification"]
        PREDICT_SIG["predict(x: torch.Tensor)<br/>→ torch.Tensor"]
        GRAD_LOGITS_SIG["grad_logits(x: torch.Tensor)<br/>→ (torch.Tensor, torch.Tensor)"]
        GRAD_XENT_SIG["get_logits_loss_grad_xent(x, y)<br/>→ (torch.Tensor, torch.Tensor, torch.Tensor)"]
        GRAD_DLR_SIG["get_logits_loss_grad_dlr(x, y)<br/>→ (torch.Tensor, torch.Tensor, torch.Tensor)"]
    end
    
    subgraph Implementations["Framework Implementations"]
        PT_IMPL["PyTorch<br/>Direct tensor operations"]
        TF1_IMPL["TensorFlow 1.x<br/>Session.run()"]
        TF2_IMPL["TensorFlow 2.x<br/>GradientTape"]
    end
    
    PREDICT_SIG --> PT_IMPL
    PREDICT_SIG --> TF1_IMPL
    PREDICT_SIG --> TF2_IMPL
    
    GRAD_LOGITS_SIG --> PT_IMPL
    GRAD_LOGITS_SIG --> TF1_IMPL
    GRAD_LOGITS_SIG --> TF2_IMPL
```

**Sources:** [autoattack/fab_pt.py:68-70](), [autoattack/utils_tf.py:42-46](), [autoattack/utils_tf2.py:311-333]()

## Implementation Details

### Memory and Performance Considerations

Each framework adapter handles memory management and performance optimization differently:

**PyTorch Direct Integration:**
- Uses native PyTorch autograd for gradient computation [autoattack/fab_pt.py:77-98]()
- Leverages `torch.enable_grad()` context manager [autoattack/fab_pt.py:79]()
- Automatic GPU/CPU tensor handling

**TensorFlow 1.x Adapter:**
- Pre-computes computational graphs during initialization [autoattack/utils_tf.py:14-31]()
- Uses session-based execution for efficiency
- Manual tensor device placement

**TensorFlow 2.x Adapter:**
- Uses `@tf.function` decorators for graph compilation [autoattack/utils_tf2.py:180]()
- Dynamic gradient computation with `GradientTape` [autoattack/utils_tf2.py:193]()
- Automatic mixed precision support

### Error Handling and Validation

The TensorFlow 2.x adapter includes robust channel ordering detection:

```python
# Channel ordering detection logic
if input_shape[3] == 3:  # RGB channels last
    data_format = 'channels_last'
elif input_shape[1] == 3:  # RGB channels first  
    data_format = 'channels_first'
```

**Sources:** [autoattack/utils_tf2.py:69-86](), [autoattack/fab_pt.py:51-66](), [autoattack/utils_tf.py:6-31]()

---

