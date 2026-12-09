<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/basic_utils.py](pyvene/models/basic_utils.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)
- [tutorials/basic_tutorials/Intervention_Training.ipynb](tutorials/basic_tutorials/Intervention_Training.ipynb)

</details>



## Purpose and Scope

**pyvene** is a Python library for performing interventions on the internal states of PyTorch neural networks. An intervention modifies activations at specific locations during a forward pass, enabling researchers to probe causal relationships, edit model behavior, and understand internal representations.

This page provides an architectural overview of the library. For specific intervention types, see [Intervention Types](#3). For model integration details, see [Model Support](#4). For practical usage examples, see [Tutorials and Examples](#5).

**Sources:** [README.md:1-80](), [pyvene/__init__.py:1-66]()

## Key Features

pyvene provides several core capabilities:

| Feature | Description | Key Classes |
|---------|-------------|-------------|
| **Unified Intervention API** | Single interface for all intervention types | `IntervenableModel`, `IntervenableConfig` |
| **Multiple Intervention Types** | Static swaps, trainable rotations, masks, ablations | `VanillaIntervention`, `LowRankRotatedSpaceIntervention` |
| **Broad Model Support** | Works with 20+ architectures out-of-the-box | `type_to_module_mapping`, `type_to_dimension_mapping` |
| **Flexible Targeting** | Intervene on layers, positions, heads, dimensions | `RepresentationConfig` with `unit`, `unit_locations`, `subspaces` |
| **Parallel & Serial Modes** | Multiple simultaneous or chained interventions | `mode="parallel"` or `mode="serial"` |
| **Serialization** | Save and load trained interventions | `IntervenableModel.save()`, `IntervenableModel.load()` |
| **Remote Execution** | Run on NDIF backend without local GPU | `IntervenableNdifModel` |

**Sources:** [README.md:18-27](), [pyvene/__init__.py:1-66](), [pyvene/models/intervenable_base.py:45-110]()

## Installation

```bash
# Stable release
pip install pyvene

# Development version
git clone git@github.com:stanfordnlp/pyvene.git
cd pyvene
pip install -e .
```

Import convention:
```python
import pyvene as pv
```

**Sources:** [README.md:35-58]()

## Core Architecture

### System Components

The library is organized into five major subsystems:

```mermaid
graph TB
    subgraph "1. Configuration Layer"
        IC["IntervenableConfig"]
        RC["RepresentationConfig"]
    end
    
    subgraph "2. Execution Engine"
        IM["IntervenableModel"]
        INDIF["IntervenableNdifModel"]
    end
    
    subgraph "3. Intervention Types"
        Basic["Basic Interventions<br/>VanillaIntervention<br/>ZeroIntervention<br/>CollectIntervention"]
        Trainable["Trainable Interventions<br/>LowRankRotatedSpaceIntervention<br/>BoundlessRotatedSpaceIntervention<br/>SigmoidMaskIntervention"]
    end
    
    subgraph "4. Model Integration"
        TMM["type_to_module_mapping"]
        TDM["type_to_dimension_mapping"]
    end
    
    subgraph "5. Utilities"
        MU["modeling_utils<br/>gather_neurons<br/>scatter_neurons"]
        BU["basic_utils<br/>format_token<br/>embed_to_distrib"]
    end
    
    IC --> IM
    RC --> IC
    IM --> Basic
    IM --> Trainable
    IM --> TMM
    IM --> TDM
    IM --> MU
    TMM --> MU
    
    style IM fill:#f9f9f9,stroke:#333,stroke-width:2px
    style IC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Major subsystems and their relationships**

**Sources:** [pyvene/__init__.py:1-66](), [pyvene/models/intervenable_base.py:1-697]()

### Primary Entry Points

Users interact with pyvene through three main classes:

```mermaid
graph LR
    User["User Code"]
    
    RC["RepresentationConfig<br/>namedtuple<br/>configuration_intervenable_model.py:11-21"]
    IC["IntervenableConfig<br/>PretrainedConfig<br/>configuration_intervenable_model.py:24-138"]
    IM["IntervenableModel<br/>BaseModel<br/>intervenable_base.py:699-1737"]
    
    User -->|"1. Define intervention locations"| RC
    User -->|"2. Create config object"| IC
    RC -->|"Used by"| IC
    User -->|"3. Wrap model"| IM
    IC -->|"Passed to __init__"| IM
    
    IM -->|"4. Call forward()"| User
```

**Diagram: User workflow through main API classes**

**Sources:** [pyvene/models/configuration_intervenable_model.py:1-138](), [pyvene/models/intervenable_base.py:699-1737]()

## Core Concepts

### Intervention Terminology

Understanding pyvene requires familiarity with several key terms:

| Term | Definition | Example |
|------|------------|---------|
| **Base** | The example being intervened on | Input text "The capital of Spain is" |
| **Source** | The example providing intervention activations | Input text "The capital of Italy is" |
| **Component** | The module/layer being intervened | `"mlp_output"`, `"attention_input"`, `"h[10].attn.c_attn"` |
| **Unit** | Axis of intervention | `"pos"` (position), `"h"` (head), `"h.pos"` (head+position) |
| **Unit Locations** | Specific indices to intervene at | `{"sources->base": 3}` (position 3) |
| **Subspaces** | Specific dimensions to target | `[10, 11, 12]` or `[[0, 128]]` (dims 0-128) |

**Sources:** [pyvene_101.ipynb:113-120](), [pyvene/models/intervenable_base.py:414-453]()

### Intervention Modes

pyvene supports two execution modes:

**Parallel Mode** (default): Source examples run first to cache activations, then base example runs with cached activations swapped in.

```mermaid
sequenceDiagram
    participant IM as IntervenableModel
    participant Model as Base Model
    participant Cache as Activation Cache
    
    Note over IM: mode="parallel"
    IM->>Model: 1. Forward(source)
    Model->>Cache: 2. Store activations
    IM->>Model: 3. Forward(base)
    Model->>Cache: 4. Retrieve activations
    Model->>Model: 5. Apply intervention
    Model->>IM: 6. Return output
```

**Serial Mode**: Interventions are chained, with each intervention's output becoming the next intervention's input.

```mermaid
sequenceDiagram
    participant IM as IntervenableModel
    participant Model as Base Model
    
    Note over IM: mode="serial"
    IM->>Model: 1. Forward(source1)
    Model->>Model: 2. Apply intervention1
    IM->>Model: 3. Continue forward(source2)
    Model->>Model: 4. Apply intervention2
    IM->>Model: 5. Continue forward(base)
    Model->>IM: 6. Return output
```

**Diagrams: Execution flow in parallel vs serial modes**

**Sources:** [pyvene/models/intervenable_base.py:913-1101](), [pyvene/models/configuration_intervenable_model.py:24-29]()

### Component Specification

Components can be specified in two ways:

**1. Abstract Names** (model-agnostic):
- `"block_output"`, `"mlp_output"`, `"attention_input"`
- Mapped to specific modules via `type_to_module_mapping`

**2. Direct String Access** (model-specific):
- `"h[10].attn.c_attn"` - Direct PyTorch module path
- `"layers[5].mlp.act_fn"` - Architectural-specific naming

```mermaid
graph LR
    Abstract["Abstract Component Name<br/>e.g., 'mlp_output'"]
    Mapping["type_to_module_mapping<br/>intervenable_modelcard.py"]
    Module["PyTorch Module Path<br/>e.g., 'h[%s].mlp.output'"]
    Hook["Registered Hook<br/>register_forward_hook"]
    
    Abstract --> Mapping
    Mapping --> Module
    Module --> Hook
    
    Direct["Direct String Access<br/>e.g., 'h[10].mlp'"]
    Direct --> Module
```

**Diagram: Two pathways for specifying intervention components**

**Sources:** [pyvene/models/modeling_utils.py:147-182](), [pyvene/models/intervenable_modelcard.py:1-300]()

## Basic Usage Example

Here is a minimal example demonstrating the core workflow:

```python
import pyvene as pv
from transformers import AutoTokenizer, AutoModelForCausalLM

# 1. Load model
model = AutoModelForCausalLM.from_pretrained("gpt2")
tokenizer = AutoTokenizer.from_pretrained("gpt2")

# 2. Configure intervention
config = pv.IntervenableConfig({
    "layer": 8,                    # Which layer
    "component": "block_output",   # Which component
    "intervention_type": pv.VanillaIntervention  # What type
})

# 3. Wrap model
pv_model = pv.IntervenableModel(config, model=model)

# 4. Run intervention
base = tokenizer("The capital of Spain is", return_tensors="pt")
source = tokenizer("The capital of Italy is", return_tensors="pt")

outputs = pv_model(
    base=base,
    sources=source,
    unit_locations={"sources->base": 3}  # Position 3
)
```

This example performs an activation swap: it replaces activations from the base example at position 3 with activations from the source example at the same position.

**Sources:** [pyvene_101.ipynb:463-506](), [tests/integration_tests/IntervenableBasicTestCase.py:15-33]()

## Output Structure

`IntervenableModel.forward()` returns an `IntervenableModelOutput` containing:

| Field | Type | Description |
|-------|------|-------------|
| `original_outputs` | `ModelOutput` or `None` | Unmodified model outputs (if `output_original_output=True`) |
| `intervened_outputs` | `ModelOutput` | Modified model outputs with interventions applied |
| `collected_activations` | `dict` or `None` | Activations gathered by `CollectIntervention` (if used) |

**Sources:** [pyvene/models/intervenable_base.py:35-43]()

## Hook System

Interventions are implemented using PyTorch's forward hook mechanism:

```mermaid
graph TB
    Model["PyTorch Model<br/>forward pass"]
    GetHook["Getter Hook<br/>register_forward_hook"]
    SetHook["Setter Hook<br/>register_forward_hook"]
    
    Cache["Activation Cache<br/>IntervenableModel.activations"]
    
    Intervention["Intervention Logic<br/>intervention.forward()"]
    
    Gather["gather_neurons()<br/>modeling_utils.py:262-321"]
    Scatter["scatter_neurons()<br/>modeling_utils.py:324-446"]
    
    Model -->|"Source forward"| GetHook
    GetHook --> Gather
    Gather --> Cache
    
    Model -->|"Base forward"| SetHook
    Cache --> SetHook
    SetHook --> Gather
    Gather --> Intervention
    Intervention --> Scatter
    Scatter --> Model
```

**Diagram: Hook system data flow from model to intervention and back**

**Sources:** [pyvene/models/intervenable_base.py:761-912](), [pyvene/models/modeling_utils.py:147-183](), [pyvene/models/modeling_utils.py:262-446]()

## Next Steps

- **[Core Architecture](#2)**: Detailed examination of `IntervenableModel`, configuration system, and utilities
- **[Intervention Types](#3)**: Complete reference for all intervention implementations
- **[Model Support](#4)**: How pyvene integrates with different architectures
- **[Tutorials and Examples](#5)**: Practical guides for common use cases
- **[API Reference](#7)**: Complete API documentation

**Sources:** [README.md:1-80](), [pyvene/__init__.py:1-66]()

---

