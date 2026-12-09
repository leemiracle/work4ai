<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 8 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autopgd_base.py](autoattack/autopgd_base.py)
- [autoattack/fab_base.py](autoattack/fab_base.py)
- [autoattack/square.py](autoattack/square.py)

</details>



This document covers advanced usage patterns, custom attack development techniques, and performance optimization strategies for the AutoAttack framework. It focuses on extending the core attack algorithms, implementing custom attacks, and optimizing evaluation performance for large-scale robustness testing.

For basic usage patterns and getting started, see [Quick Start Guide](#1.2). For detailed implementation guides on custom attacks, see [Custom Attack Development](#8.1). For troubleshooting and performance tuning, see [Performance and Troubleshooting](#8.2).

## Attack Algorithm Architecture

The AutoAttack framework is built around extensible base classes that provide common functionality for adversarial attacks. Understanding this architecture is essential for developing custom attacks or modifying existing ones.

### Base Class Hierarchy

```mermaid
classDiagram
    class APGDAttack {
        +predict: function
        +norm: str
        +n_iter: int
        +eps: float
        +loss: str
        +eot_iter: int
        +attack_single_run()
        +perturb()
        +normalize()
        +dlr_loss()
        +check_oscillation()
    }
    
    class APGDAttack_targeted {
        +n_target_classes: int
        +y_target: tensor
        +dlr_loss_targeted()
        +ce_loss_targeted()
        +perturb()
    }
    
    class FABAttack {
        +norm: str
        +n_restarts: int
        +n_iter: int
        +alpha_max: float
        +eta: float
        +beta: float
        +attack_single_run()
        +perturb()
        +_predict_fn()
        +get_diff_logits_grads_batch()
    }
    
    class SquareAttack {
        +predict: function
        +norm: str
        +n_queries: int
        +p_init: float
        +loss: str
        +attack_single_run()
        +perturb()
        +margin_and_loss()
        +p_selection()
        +eta()
    }
    
    APGDAttack <|-- APGDAttack_targeted
```

**Sources:** [autoattack/autopgd_base.py:89-687](), [autoattack/fab_base.py:23-330](), [autoattack/square.py:20-619]()

### Core Attack Interface Pattern

All attack classes follow a common interface pattern that enables seamless integration with the AutoAttack orchestrator:

```mermaid
flowchart TD
    subgraph "Attack Interface Contract"
        INIT["__init__(predict, norm, eps, ...)"]
        PERTURB["perturb(x, y) -> adversarial_examples"]
        SINGLE["attack_single_run(x, y) -> results"]
    end
    
    subgraph "Common Components"
        NORM["normalize(x)"]
        PROJ["projection_functions()"]
        LOSS["loss_functions(x, y)"]
        CHECK["shape_checking()"]
    end
    
    subgraph "Framework Integration"
        TF_CHECK["is_tf_model flag"]
        DEVICE["device management"]
        SEED["random seed control"]
        VERBOSE["logging and verbosity"]
    end
    
    INIT --> PERTURB
    PERTURB --> SINGLE
    SINGLE --> NORM
    SINGLE --> PROJ
    SINGLE --> LOSS
    SINGLE --> CHECK
    
    INIT --> TF_CHECK
    INIT --> DEVICE
    INIT --> SEED
    INIT --> VERBOSE
```

**Sources:** [autoattack/autopgd_base.py:105-151](), [autoattack/fab_base.py:37-66](), [autoattack/square.py:36-66]()

## Advanced Configuration Patterns

### Multi-Stage Attack Scheduling

Advanced attacks often use multi-stage scheduling to improve convergence and success rates. The APGD implementation demonstrates this pattern:

```mermaid
flowchart LR
    subgraph "APGD Scheduling"
        LARGER["use_largereps flag"]
        EPS1["3.0 * eps_orig"]
        EPS2["2.0 * eps_orig"] 
        EPS3["1.0 * eps_orig"]
        ITER1["0.3 * n_iter"]
        ITER2["0.3 * n_iter"]
        ITER3["0.4 * n_iter"]
    end
    
    subgraph "Square Attack Scheduling"
        P_INIT["p_init parameter"]
        P_SCHED["p_selection(iteration)"]
        P_VALUES["p_init/2, p_init/4, ..., p_init/512"]
        QUERIES["based on n_queries progress"]
    end
    
    LARGER --> EPS1
    EPS1 --> EPS2
    EPS2 --> EPS3
    EPS1 --> ITER1
    EPS2 --> ITER2
    EPS3 --> ITER3
    
    P_INIT --> P_SCHED
    P_SCHED --> P_VALUES
    P_SCHED --> QUERIES
```

**Sources:** [autoattack/autopgd_base.py:485-494](), [autoattack/square.py:192-219]()

### Expectation over Transformation (EoT) Integration

For handling randomized defenses, attacks support EoT through the `eot_iter` parameter:

| Parameter | Purpose | Implementation Location |
|-----------|---------|----------------------|
| `eot_iter` | Number of EoT iterations | [autoattack/autopgd_base.py:114]() |
| Gradient accumulation | Average gradients over iterations | [autoattack/autopgd_base.py:266-282]() |
| Loss computation | Average loss over iterations | [autoattack/autopgd_base.py:364-379]() |

## Custom Attack Development Patterns

### Essential Methods to Implement

When developing custom attacks, certain methods must be implemented to ensure compatibility:

```mermaid
graph TD
    subgraph "Required Methods"
        PERTURB["perturb(x, y)"]
        INIT["__init__(predict, ...)"]
        ATTACK_RUN["attack_single_run(x, y)"]
    end
    
    subgraph "Optional Override Methods"
        NORMALIZE["normalize(x)"]
        LOSS_FN["custom_loss_function(x, y)"]
        PROJECTION["custom_projection(x, eps)"]
        CHECK_SHAPE["check_shape(x)"]
    end
    
    subgraph "Framework Integration Methods"
        DEVICE_MGMT["device management"]
        SEED_CTRL["random seed control"]
        VERBOSE_LOG["verbose logging"]
    end
    
    INIT --> PERTURB
    PERTURB --> ATTACK_RUN
    ATTACK_RUN --> NORMALIZE
    ATTACK_RUN --> LOSS_FN
    ATTACK_RUN --> PROJECTION
    
    INIT --> DEVICE_MGMT
    INIT --> SEED_CTRL
    INIT --> VERBOSE_LOG
```

**Sources:** [autoattack/autopgd_base.py:445-540](), [autoattack/fab_base.py:265-329](), [autoattack/square.py:549-618]()

### Advanced Loss Functions

The framework supports multiple loss functions optimized for different attack scenarios:

| Loss Type | Use Case | Implementation |
|-----------|----------|----------------|
| `'ce'` | Standard cross-entropy | [autoattack/autopgd_base.py:241]() |
| `'dlr'` | Difference of Logits Ratio | [autoattack/autopgd_base.py:191-197]() |
| `'dlr-targeted'` | Targeted DLR variant | [autoattack/autopgd_base.py:595-600]() |
| `'margin'` | Margin-based loss | [autoattack/square.py:83-84]() |

## Performance Optimization Techniques

### Memory-Efficient Batch Processing

Large-scale evaluations require careful memory management. The attacks implement several optimization patterns:

```mermaid
flowchart TD
    subgraph "Batch Management"
        FULL_BATCH["Full batch input"]
        FILTER["acc.nonzero().squeeze()"]
        SUBSET["x[ind_to_fool]"]
        PROCESS["attack_single_run()"]
        UPDATE["Update only failed samples"]
    end
    
    subgraph "Memory Optimization"
        DETACH["tensor.detach().clone()"]
        NO_GRAD["torch.no_grad() context"]
        DEL_TEMP["Delete temporary tensors"]
        DEVICE_OPT["Optimal device placement"]
    end
    
    FULL_BATCH --> FILTER
    FILTER --> SUBSET
    SUBSET --> PROCESS
    PROCESS --> UPDATE
    
    PROCESS --> DETACH
    PROCESS --> NO_GRAD
    PROCESS --> DEL_TEMP
    PROCESS --> DEVICE_OPT
```

**Sources:** [autoattack/autopgd_base.py:500-523](), [autoattack/fab_base.py:278-297](), [autoattack/square.py:587-605]()

### Adaptive Step Size and Convergence Control

Advanced attacks implement sophisticated convergence detection and step size adaptation:

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| Oscillation detection | Prevent gradient oscillation | [autoattack/autopgd_base.py:166-171]() |
| Adaptive step size | Dynamic learning rate | [autoattack/autopgd_base.py:406-423]() |
| Early stopping | Terminate on convergence | [autoattack/square.py:302-303]() |
| Checkpoint scheduling | Periodic convergence checks | [autoattack/autopgd_base.py:152-155]() |

### Framework-Specific Optimizations

The attacks include optimizations for different ML frameworks:

```mermaid
graph LR
    subgraph "PyTorch Optimizations"
        PT_GRAD["torch.autograd.grad()"]
        PT_NOGRD["torch.no_grad()"]
        PT_SEED["torch.random.manual_seed()"]
    end
    
    subgraph "TensorFlow Optimizations"  
        TF_FLAG["is_tf_model flag"]
        TF_LOSS["model.get_logits_loss_grad_*()"]
        TF_PRED["model.predict()"]
    end
    
    subgraph "Device Management"
        DEVICE_AUTO["Automatic device detection"]
        DEVICE_OPT["Optimal tensor placement"]
        CUDA_SEED["torch.cuda.random.manual_seed()"]
    end
    
    PT_GRAD --> TF_FLAG
    PT_NOGRD --> TF_LOSS
    PT_SEED --> TF_PRED
    
    TF_FLAG --> DEVICE_AUTO
    TF_LOSS --> DEVICE_OPT
    TF_PRED --> CUDA_SEED
```

**Sources:** [autoattack/autopgd_base.py:266-281](), [autoattack/autopgd_base.py:145](), [autoattack/autopgd_base.py:497-498]()

This advanced architecture enables the development of sophisticated attacks while maintaining compatibility with the AutoAttack evaluation framework. The modular design allows for extensive customization while preserving the standardized interface required for robust evaluation protocols.

---

