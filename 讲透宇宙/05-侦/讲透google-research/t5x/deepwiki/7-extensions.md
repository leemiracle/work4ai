<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 7 Extensions · fetched 2026-11-24 -->

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [t5x/contrib/calm/__init__.py](t5x/contrib/calm/__init__.py)
- [t5x/contrib/calm/decoding.py](t5x/contrib/calm/decoding.py)
- [t5x/contrib/calm/models.py](t5x/contrib/calm/models.py)
- [t5x/contrib/moe/__init__.py](t5x/contrib/moe/__init__.py)
- [t5x/contrib/moe/models.py](t5x/contrib/moe/models.py)
- [t5x/contrib/moe/models_test.py](t5x/contrib/moe/models_test.py)

</details>



The T5X framework provides extension modules that enhance the core functionality with specialized capabilities. These extensions are located in the `t5x/contrib/` directory and are designed to integrate seamlessly with the core T5X architecture while providing advanced features for specific use cases.

This page describes the currently available extensions in T5X:
- Mixture of Experts (MoE) - Support for models with specialized expert networks
- CALM (Confidence-Aware Language Models) - Early exit mechanism for adaptive computation

For information about the core architecture, see [Core Components](#2).

## Extension Architecture

Extensions in T5X follow a consistent pattern of extending the base model classes and integrating with the existing infrastructure. They are designed to be modular and composable with the rest of the framework.

```mermaid
flowchart TD
    subgraph "Core T5X Models"
        BaseModel["BaseModel"]
        EDDM["EncoderDecoderModel"]
        DOM["DecoderOnlyModel"]
    end

    subgraph "Extensions"
        MoEEDM["MoeEncoderDecoderModel"]
        MoEDOM["MoeDecoderOnlyModel"]
        CALMEDM["CALM EncoderDecoderModel"]
    end

    subgraph "Extension Support"
        MoEPart["MoePjitPartitioner"]
        MoEUtils["MoE Loss/Metrics"]
        CALMDec["CALM Decoding"]
    end

    BaseModel --> EDDM
    BaseModel --> DOM
    EDDM --> MoEEDM
    DOM --> MoEDOM
    EDDM --> CALMEDM
    
    MoEPart --> MoEEDM
    MoEPart --> MoEDOM
    MoEUtils --> MoEEDM
    MoEUtils --> MoEDOM
    CALMDec --> CALMEDM
```

Sources: [t5x/contrib/moe/models.py:1-50](), [t5x/contrib/calm/models.py:1-20]()

## Mixture of Experts (MoE)

Mixture of Experts (MoE) is an architectural pattern that distributes computation across multiple specialized "expert" neural networks with a routing mechanism determining which expert(s) process each token. This enables larger and more efficient models by activating only a subset of the network for each input.

### MoE Models

T5X provides two MoE model implementations that extend the base model classes:

1. `MoeEncoderDecoderModel` - Extends the base `EncoderDecoderModel` with MoE functionality
2. `MoeDecoderOnlyModel` - Extends the base `DecoderOnlyModel` with MoE functionality

Both models add support for MoE-specific auxiliary losses and metrics.

```mermaid
classDiagram
    class BaseModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    
    class EncoderDecoderModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    
    class DecoderOnlyModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    
    class MoeEncoderDecoderModel {
        +__init__(aux_loss_factor, router_z_loss_factor)
        +loss_fn()
    }
    
    class MoeDecoderOnlyModel {
        +__init__(aux_loss_factor, router_z_loss_factor)
        +loss_fn()
    }
    
    BaseModel <|-- EncoderDecoderModel
    BaseModel <|-- DecoderOnlyModel
    EncoderDecoderModel <|-- MoeEncoderDecoderModel
    DecoderOnlyModel <|-- MoeDecoderOnlyModel
```

Sources: [t5x/contrib/moe/models.py:49-255]()

### MoE Losses and Metrics

MoE models incorporate additional auxiliary losses and metrics to encourage load balancing across experts:

| Metric | Description |
|--------|-------------|
| `auxiliary_loss` | Load balancing loss to ensure experts receive similar numbers of tokens |
| `router_z_loss` | Loss to encourage router probabilities to be peaked |
| `fraction_tokens_left_behind` | Fraction of tokens not routed to any expert |
| `expert_usage` | Balance of expert utilization |
| `router_confidence` | Confidence of the router in its assignments |

These metrics are tracked and logged during training and can be used to diagnose MoE-specific issues such as expert under-utilization or routing collapse.

```mermaid
flowchart LR
    subgraph "MoE Loss Computation"
        direction TB
        Input["Input Batch"]
        Logits["Model Logits"]
        State["Model State"]
        
        CrossEnt["Cross Entropy Loss"]
        AuxLoss["Auxiliary Loss"]
        RouterLoss["Router Z-Loss"]
        
        TotalLoss["Total Loss"]
        
        Input --> CrossEnt
        Logits --> CrossEnt
        State --> AuxLoss
        State --> RouterLoss
        
        CrossEnt --> TotalLoss
        AuxLoss --> TotalLoss
        RouterLoss --> TotalLoss
    end
    
    subgraph "MoE Metrics"
        direction TB
        DiversityM["Diversity Metrics"]
        BaseM["Base Metrics"]
        FinalM["Final Metrics Map"]
        
        DiversityM --> FinalM
        BaseM --> FinalM
    end
    
    State --> DiversityM
```

Sources: [t5x/contrib/moe/models.py:257-426]()

### MoE Implementation Details

Key implementation features:

1. **Auxiliary Loss Extraction**: The `_extract_diversity_metrics` function extracts MoE metrics from the model's state, which are then used to compute auxiliary losses.

2. **Loss Computation**: The `_moe_loss_fn` function extends standard cross-entropy loss with MoE-specific auxiliary losses.

3. **Metric Reporting**: The `_expert_metrics` function aggregates and formats MoE metrics for monitoring.

The primary extension points are in the `loss_fn` methods of both MoE model classes, which override the base implementations to include MoE-specific losses in the total loss computation.

Sources: [t5x/contrib/moe/models.py:316-425](), [t5x/contrib/moe/models_test.py:35-128]()

## CALM Early Exit

CALM (Confidence-Aware Language Models) is an extension that implements an early exit mechanism for transformer models. It allows the model to skip computation of deeper transformer layers when a prediction can be made with high confidence at an intermediate layer, resulting in faster inference.

### CALM Architecture

The main component is the `EncoderDecoderModel` class in the CALM extension, which extends the base `EncoderDecoderModel` with early exit functionality:

```mermaid
flowchart TD
    subgraph "CALM Components"
        CALMModel["CALM EncoderDecoderModel"]
        ConfMethods["Confidence Methods"]
        EarlyExit["Early Exit Mechanism"]
        CustomDecoding["CALM Decoding"]
    end
    
    subgraph "Confidence Methods"
        SM["softmax_max"]
        SMD["softmax_diff"]
        SMDA["softmax_diff_approx"]
        State["state"]
        Meta["meta"]
    end
    
    CALMModel --> ConfMethods
    CALMModel --> EarlyExit
    CALMModel --> CustomDecoding
    
    SM --> EarlyExit
    SMD --> EarlyExit
    SMDA --> EarlyExit
    State --> EarlyExit
    Meta --> EarlyExit
```

Sources: [t5x/contrib/calm/models.py:115-176](), [t5x/contrib/calm/models.py:177-236]()

### Confidence-Based Early Exit

The core concept behind CALM is to measure the model's confidence in its predictions at each decoder layer and exit early if confidence exceeds a threshold. This avoids unnecessary computation of deeper layers when a prediction can be made with high confidence earlier.

```mermaid
flowchart LR
    subgraph "Early Exit Process"
        direction TB
        Input["Input Tokens"]
        Encode["Encode Input"]
        
        subgraph "Decoder Loop"
            Layer1["First Decoder Layer"]
            Check1["Confidence Check"]
            Layer2["Next Decoder Layer"]
            Check2["Confidence Check"]
            LastLayer["Final Decoder Layer"]
        end
        
        Output["Output Prediction"]
        
        Input --> Encode
        Encode --> Layer1
        Layer1 --> Check1
        Check1 -- "Low confidence" --> Layer2
        Check1 -- "High confidence" --> Output
        Layer2 --> Check2
        Check2 -- "Low confidence" --> LastLayer
        Check2 -- "High confidence" --> Output
        LastLayer --> Output
    end
```

Sources: [t5x/contrib/calm/models.py:540-857]()

### Confidence Scoring Methods

CALM provides several methods to calculate the confidence of a prediction:

| Method | Description |
|--------|-------------|
| `softmax_max` | Uses the maximum softmax probability as confidence |
| `softmax_diff` | Uses the difference between top two softmax probabilities |
| `softmax_diff_approx` | A faster approximation of softmax_diff |
| `state` | Uses cosine similarity between current and previous hidden states |
| `meta` | Uses a trained meta-classifier to predict confidence |

These methods offer different trade-offs between accuracy and computational efficiency.

Sources: [t5x/contrib/calm/models.py:177-236]()

### CALM Decoding

CALM also includes specialized decoding routines that track and log statistics about early exit decisions:

1. **Temperature Sampling**: The `temperature_sample` function extends standard sampling with tracking of:
   - Exit layer for each token
   - Confidence values at each exit point
   - Performance statistics

2. **Sampling Loop State**: The `SamplingLoopState` class maintains additional state information about confidence and exit layers during the decoding process.

Sources: [t5x/contrib/calm/decoding.py:37-69](), [t5x/contrib/calm/decoding.py:70-387]()

### CALM Configuration Parameters

CALM behavior can be controlled through several parameters:

| Parameter | Description |
|-----------|-------------|
| `apply_early_inference` | Whether to use early exit during inference |
| `conf_threshold` | Confidence threshold for triggering early exit |
| `min_exit` | Minimum decoder layer before allowing early exit |
| `first_exit` | First layer where early exit is considered |
| `exit_interval` | Interval between layers where early exit is possible |
| `conf_method` | Method used to calculate confidence |
| `position_adjusted_threshold` | Whether to adjust threshold based on position |

These parameters allow fine-tuning the trade-off between computation time and model accuracy.

Sources: [t5x/contrib/calm/models.py:121-165](), [t5x/contrib/calm/models.py:540-600]()

## Using Extensions

To use the extensions, import the appropriate modules from the `t5x.contrib` package and use the extended model classes in place of the base classes.

For MoE:
```python
from t5x.contrib.moe import models as moe_models

model = moe_models.MoeEncoderDecoderModel(
    module=transformer_module,
    input_vocabulary=input_vocab,
    output_vocabulary=output_vocab,
    optimizer_def=optimizer_def,
    aux_loss_factor=0.1,
    router_z_loss_factor=0.01,
)
```

For CALM:
```python
from t5x.contrib.calm import models as calm_models
from t5x.contrib.calm import decoding as calm_decoding

model = calm_models.EncoderDecoderModel(
    module=transformer_module,
    input_vocabulary=input_vocab,
    output_vocabulary=output_vocab,
    optimizer_def=optimizer_def,
    decode_fn=calm_decoding.temperature_sample,
    apply_early_inference=True,
    conf_threshold=0.9,
    conf_method='softmax_max',
)
```

These extensions are compatible with the standard T5X training and inference pipelines, making them easy to integrate into existing workflows.

Sources: [t5x/contrib/moe/__init__.py:1-24](), [t5x/contrib/calm/__init__.py:1-21]()

---

