# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



## Purpose and Scope

This page describes the fundamental architectural design of pyvene, explaining how the major components interact to enable causal interventions on neural networks. It covers the three-layer architecture, core design patterns, and the execution model that underpins all intervention operations.

For detailed information on specific components:
- Configuration and setup: see [Configuration System](#2.2)
- Runtime intervention mechanics: see [Intervention Execution](#2.3)
- The `IntervenableModel` class: see [IntervenableModel](#2.1)
- Available intervention types: see [Intervention Types](#3)
- Model-specific integration details: see [Model Support](#4)

## System Layers

pyvene is organized into three distinct architectural layers that separate concerns and enable extensibility:

```mermaid
graph TB
    subgraph "Layer 1: User-Facing API"
        API["pyvene.__init__<br/>Public exports"]
        Config["IntervenableConfig<br/>configuration_intervenable_model.py"]
        RepConfig["RepresentationConfig<br/>Named tuple"]
        IM["IntervenableModel<br/>intervenable_base.py:BaseModel"]
    end
    
    subgraph "Layer 2: Intervention System"
        IntBase["Intervention<br/>interventions.py:24-80"]
        Vanilla["VanillaIntervention<br/>interventions.py:216-235"]
        Trainable["TrainableIntervention<br/>interventions.py:100-111"]
        LowRank["LowRankRotatedSpaceIntervention<br/>interventions.py:450-510"]
        Collect["CollectIntervention<br/>interventions.py:171-190"]
    end
    
    subgraph "Layer 3: Model Integration"
        Registry["type_to_module_mapping<br/>intervenable_modelcard.py"]
        DimMapping["type_to_dimension_mapping<br/>intervenable_modelcard.py"]
        Hooks["PyTorch Hooks<br/>register_forward_hook"]
    end
    
    subgraph "Supporting Infrastructure"
        Utils["modeling_utils.py<br/>gather_neurons, scatter_neurons"]
        IntUtils["intervention_utils.py<br/>_do_intervention_by_swap"]
        Layers["layers.py<br/>RotateLayer, LowRankRotateLayer"]
    end
    
    API --> Config
    API --> IM
    Config --> RepConfig
    Config --> IM
    
    IM --> IntBase
    IM --> Registry
    IM --> DimMapping
    IM --> Utils
    
    IntBase --> Vanilla
    IntBase --> Trainable
    IntBase --> Collect
    Trainable --> LowRank
    LowRank --> Layers
    
    IM --> Hooks
    Registry --> Hooks
    
    IntBase --> IntUtils
    IM --> IntUtils
```

**Sources:** [pyvene/__init__.py:1-66](), [pyvene/models/intervenable_base.py:1-257](), [pyvene/models/configuration_intervenable_model.py:1-138](), [pyvene/models/interventions.py:1-80]()

### Layer 1: User-Facing API

The top layer provides a declarative interface for specifying interventions:

| Component | Purpose | Key Methods/Fields |
|-----------|---------|-------------------|
| `IntervenableConfig` | Declares what/where to intervene | `representations`, `intervention_types`, `mode` |
| `RepresentationConfig` | Specifies a single intervention point | `layer`, `component`, `unit`, `intervention_type` |
| `IntervenableModel` | Orchestrates intervention execution | `forward()`, `generate()`, `save()`, `load()` |

The API is designed for ease of use with lazy initialization and automatic broadcasting. Users can specify interventions with minimal boilerplate:

```python
# Minimal configuration via dictionary
config = {"layer": 0, "component": "mlp_output"}
intervenable = IntervenableModel(config, model=gpt2)
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-138](), [pyvene/models/intervenable_base.py:45-257]()

### Layer 2: Intervention System

The middle layer implements intervention logic through a class hierarchy:

```mermaid
graph TB
    Intervention["Intervention<br/>Abstract base class<br/>interventions.py:24"]
    
    TrainableInt["TrainableIntervention<br/>Has learnable parameters<br/>interventions.py:100"]
    ConstSource["ConstantSourceIntervention<br/>No source needed<br/>interventions.py:113"]
    
    Localist["LocalistRepresentationIntervention<br/>Position-wise ops<br/>interventions.py:82"]
    Distributed["DistributedRepresentationIntervention<br/>Subspace ops<br/>interventions.py:91"]
    
    Vanilla["VanillaIntervention<br/>Direct swap<br/>interventions.py:216"]
    Addition["AdditionIntervention<br/>Add activation<br/>interventions.py:238"]
    Zero["ZeroIntervention<br/>Zero out<br/>interventions.py:149"]
    Collect["CollectIntervention<br/>Extract only<br/>interventions.py:171"]
    
    LowRank["LowRankRotatedSpaceIntervention<br/>Learn low-rank rotation<br/>interventions.py:450"]
    Boundless["BoundlessRotatedSpaceIntervention<br/>+ learned boundary<br/>interventions.py:313"]
    SigmoidMask["SigmoidMaskIntervention<br/>Learned sparse mask<br/>interventions.py:417"]
    
    Intervention --> TrainableInt
    Intervention --> ConstSource
    Intervention --> Localist
    Intervention --> Distributed
    
    Intervention --> Vanilla
    Intervention --> Addition
    ConstSource --> Zero
    ConstSource --> Collect
    
    TrainableInt --> LowRank
    TrainableInt --> Boundless
    TrainableInt --> SigmoidMask
    
    Distributed --> LowRank
    Distributed --> Boundless
    Localist --> Vanilla
    Localist --> Zero
    Localist --> SigmoidMask
```

Each intervention type implements a `forward(base, source, subspaces)` method that defines the intervention logic. The hierarchy uses multiple inheritance to mix behavioral traits.

**Sources:** [pyvene/models/interventions.py:24-573]()

### Layer 3: Model Integration

The bottom layer bridges abstract intervention specifications to concrete PyTorch module paths:

```mermaid
graph LR
    Abstract["Abstract Anchor Points<br/>block_output<br/>mlp_output<br/>attention_input"]
    
    TypeToModule["type_to_module_mapping<br/>Dict[ModelType, Dict[str, Tuple]]<br/>intervenable_modelcard.py"]
    
    TypeToDim["type_to_dimension_mapping<br/>Dict[ModelType, Dict[str, Tuple]]<br/>intervenable_modelcard.py"]
    
    Concrete["Concrete Paths<br/>h[%s].mlp (GPT-2)<br/>layers[%s].mlp (Llama)<br/>model.encoder.layer[%s] (BERT)"]
    
    ModuleRef["PyTorch Module Reference<br/>getattr_for_torch_module()<br/>modeling_utils.py:99"]
    
    Hook["Hook Registration<br/>module.register_forward_hook<br/>module.register_forward_pre_hook"]
    
    Abstract --> TypeToModule
    Abstract --> TypeToDim
    TypeToModule --> Concrete
    Concrete --> ModuleRef
    ModuleRef --> Hook
```

The registry pattern allows pyvene to support 20+ model architectures with a uniform interface. Each model type defines:
- **Module mapping**: Which PyTorch module path corresponds to each abstract component
- **Dimension mapping**: How to compute activation dimensions from model config
- **Hook type**: Whether to use input or output hooks

**Sources:** [pyvene/models/modeling_utils.py:99-183](), [pyvene/models/intervenable_modelcard.py]() (referenced but not in files provided)

## Configuration-Driven Design

pyvene uses a declarative configuration system where intervention specifications are separate from execution:

```mermaid
graph TB
    UserSpec["User Specification<br/>Dict or RepresentationConfig"]
    
    Parse["Configuration Parsing<br/>IntervenableConfig.__init__<br/>configuration_intervenable_model.py:25-83"]
    
    Cast["Type Casting<br/>Dict → RepresentationConfig<br/>configuration_intervenable_model.py:40-53"]
    
    Validate["Validation<br/>Check consistency<br/>intervention types"]
    
    Store["Storage<br/>IntervenableConfig.representations<br/>List[RepresentationConfig]"]
    
    Init["Initialization<br/>BaseModel.__init__<br/>intervenable_base.py:50-256"]
    
    CreateInt["Instantiate Interventions<br/>intervention_function(**metadata)<br/>intervenable_base.py:128-144"]
    
    RegisterHooks["Register Hooks<br/>get_module_hook()<br/>intervenable_base.py:167-175"]
    
    Runtime["Runtime Execution<br/>forward() / generate()"]
    
    UserSpec --> Parse
    Parse --> Cast
    Cast --> Validate
    Validate --> Store
    Store --> Init
    Init --> CreateInt
    Init --> RegisterHooks
    RegisterHooks --> Runtime
```

This design enables:
- **Serialization**: Configurations can be saved to disk and loaded later
- **Validation**: Errors are caught at configuration time, not runtime
- **Composition**: Multiple interventions can be combined declaratively
- **Reusability**: Same configuration works across different model instances

**Sources:** [pyvene/models/configuration_intervenable_model.py:24-138](), [pyvene/models/intervenable_base.py:50-256]()

## Hook-Based Execution Model

Interventions are executed using PyTorch's hook mechanism, which allows non-invasive modification of forward passes:

```mermaid
graph TB
    Forward["model.forward(input)"]
    
    Layer0["Layer 0 Computation"]
    Hook0Getter["Getter Hook Fires<br/>Cache source activation<br/>intervenable_base.py:1074"]
    Hook0Setter["Setter Hook Fires<br/>Apply intervention<br/>intervenable_base.py:1138"]
    
    Layer1["Layer 1 Computation"]
    
    LayerN["Layer N Computation"]
    
    Output["Return Output"]
    
    Cache["Activation Cache<br/>self.activations<br/>intervenable_base.py:238"]
    
    Intervention["Intervention Logic<br/>do_intervention()<br/>modeling_utils.py:448"]
    
    GatherScatter["gather_neurons() /<br/>scatter_neurons()<br/>modeling_utils.py:262, 324"]
    
    Forward --> Layer0
    Layer0 --> Hook0Getter
    Hook0Getter --> Cache
    Layer0 --> Layer1
    
    Layer1 --> Hook0Setter
    Cache --> Hook0Setter
    Hook0Setter --> Intervention
    Intervention --> GatherScatter
    GatherScatter --> Layer1
    
    Layer1 --> LayerN
    LayerN --> Output
```

The hook execution flow differs based on intervention mode:

| Mode | Description | Hook Strategy |
|------|-------------|---------------|
| **Parallel** (default) | Source and base are separate examples | Getter hooks run on source pass, setter hooks on base pass |
| **Serial** | Chain interventions sequentially | Each intervention's output becomes next intervention's input |

**Sources:** [pyvene/models/intervenable_base.py:1074-1234](), [pyvene/models/modeling_utils.py:262-445]()

## Core Data Structures

The system relies on several key data structures that coordinate between components:

```mermaid
graph TB
    subgraph "Configuration State"
        Config["IntervenableConfig<br/>representations: List[RepresentationConfig]<br/>mode: str<br/>intervention_types: List"]
        RepConfig["RepresentationConfig<br/>layer: int<br/>component: str<br/>unit: str<br/>subspace_partition: List"]
    end
    
    subgraph "Runtime State (BaseModel)"
        Interventions["self.interventions<br/>ModuleDict[str, Intervention]<br/>intervenable_base.py:96"]
        Hooks["self.intervention_hooks<br/>Dict[str, Tuple[Module, str]]<br/>intervenable_base.py:97"]
        Activations["self.activations<br/>Dict[str, Tensor]<br/>intervenable_base.py:238"]
        HotActivations["self.hot_activations<br/>Dict[str, Tensor]<br/>intervenable_base.py:240"]
        SortedKeys["self.sorted_keys<br/>List[str]<br/>intervenable_base.py:195"]
        Groups["self._intervention_group<br/>OrderedDict[int, List[str]]<br/>intervenable_base.py:116"]
    end
    
    subgraph "Execution State"
        UnitLocations["unit_locations<br/>Dict[str, List]<br/>Specifies where to intervene"]
        Subspaces["subspaces<br/>List<br/>Dimension indices to target"]
        SourceReprs["source_representations<br/>Tensor or Dict<br/>Cached activations"]
    end
    
    Config --> RepConfig
    Config --> Interventions
    RepConfig --> Interventions
    RepConfig --> Hooks
    
    Interventions --> Activations
    Hooks --> Activations
    Activations --> HotActivations
    
    SortedKeys --> Groups
    Groups --> Interventions
    
    UnitLocations --> Activations
    Subspaces --> Interventions
    SourceReprs --> Activations
```

**Key field descriptions:**

- **`self.interventions`**: Maps intervention keys to instantiated `Intervention` objects
- **`self.intervention_hooks`**: Maps keys to (PyTorch module, hook type) tuples
- **`self.activations`**: Caches source activations gathered during getter hooks
- **`self.hot_activations`**: Stores intermediate results for linked interventions
- **`self.sorted_keys`**: Defines topological order for applying interventions
- **`self._intervention_group`**: Groups interventions that execute together

**Sources:** [pyvene/models/intervenable_base.py:95-256]()

## Key Representation Abstraction

The `RepresentationConfig` namedtuple is the fundamental abstraction for specifying "what" and "where" to intervene:

```mermaid
graph LR
    RepConfig["RepresentationConfig"]
    
    What["What to Intervene<br/>component: str<br/>unit: str"]
    Where["Where to Intervene<br/>layer: int<br/>unit_locations: runtime"]
    How["How to Intervene<br/>intervention_type: Type<br/>intervention: Instance"]
    Advanced["Advanced Features<br/>subspace_partition: List<br/>intervention_link_key: int<br/>low_rank_dimension: int"]
    
    RepConfig --> What
    RepConfig --> Where
    RepConfig --> How
    RepConfig --> Advanced
    
    What --> Component["component examples:<br/>block_output<br/>mlp_output<br/>attention_input<br/>head_attention_value_output"]
    What --> Unit["unit examples:<br/>pos (token position)<br/>h (attention head)<br/>h.pos (head+position)<br/>t (timestep)"]
    
    Where --> Layer["layer: 0-N<br/>Which transformer layer"]
    Where --> Runtime["Specified at runtime:<br/>unit_locations dict"]
```

**Field semantics:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `component` | `str` | Abstract or direct module path | `"mlp_output"` or `"h[0].mlp.output"` |
| `unit` | `str` | Intervention axis (pos, h, h.pos, t) | `"pos"` for token positions |
| `layer` | `int` | Transformer layer index | `8` for layer 8 |
| `intervention_type` | `Type[Intervention]` | Class of intervention to apply | `VanillaIntervention` |
| `subspace_partition` | `List` | Divide dimensions into subspaces | `[[0, 128], [128, 256]]` |
| `intervention_link_key` | `int` | Share parameters across interventions | `0` links multiple configs |

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21]()

## Tensor Manipulation Pipeline

The system uses a sophisticated pipeline to extract, modify, and reinsert activations at precise locations:

```mermaid
graph TB
    RawOutput["Raw Module Output<br/>Tuple or Tensor<br/>(batch, seq, hidden)"]
    
    Subcomponent["output_to_subcomponent()<br/>Extract component<br/>modeling_utils.py:239-259"]
    
    Gather["gather_neurons()<br/>Select by unit_locations<br/>modeling_utils.py:262-321"]
    
    Selected["Selected Activations<br/>(batch, num_units, dim)"]
    
    Flatten["Flatten for Intervention<br/>bsd_to_b_sd() or bhsd_to_bs_hd()<br/>modeling_utils.py:203-236"]
    
    Intervene["do_intervention()<br/>Apply intervention.forward()<br/>modeling_utils.py:448-511"]
    
    Unflatten["Unflatten Result<br/>b_sd_to_bsd() or bs_hd_to_bhsd()"]
    
    Scatter["scatter_neurons()<br/>Reinsert at locations<br/>modeling_utils.py:324-445"]
    
    Modified["Modified Module Output<br/>Same shape as input"]
    
    RawOutput --> Subcomponent
    Subcomponent --> Gather
    Gather --> Selected
    Selected --> Flatten
    Flatten --> Intervene
    Intervene --> Unflatten
    Unflatten --> Scatter
    Scatter --> Modified
```

**Pipeline stages:**

1. **Subcomponent extraction**: Split concatenated tensors (e.g., QKV projections)
2. **Gather**: Select specific positions/heads based on `unit_locations`
3. **Flatten**: Convert to 2D for intervention processing
4. **Intervene**: Apply intervention logic
5. **Unflatten**: Restore original dimensionality
6. **Scatter**: Insert back into full tensor

This pipeline handles complex cases like multi-head attention interventions where both head index and position index must be specified.

**Sources:** [pyvene/models/modeling_utils.py:203-511](), [pyvene/models/intervenable_base.py:454-552]()

## State Management

The system maintains multiple types of state during execution:

```mermaid
graph TB
    subgraph "Configuration State (Immutable)"
        ConfigState["IntervenableConfig<br/>RepresentationConfig list<br/>Intervention types<br/>Mode setting"]
    end
    
    subgraph "Model State (Semi-Static)"
        ModelState["PyTorch model<br/>Registered hooks<br/>Module references<br/>Intervention objects"]
    end
    
    subgraph "Execution State (Transient)"
        ExecutionState["Activation caches<br/>Hook call counters<br/>Unit location broadcasts<br/>Subspace selections"]
    end
    
    subgraph "Persistent State (Optional)"
        PersistentState["Trained intervention params<br/>Saved to disk<br/>Loaded on demand"]
    end
    
    ConfigState --> ModelState
    ModelState --> ExecutionState
    ModelState --> PersistentState
    PersistentState --> ModelState
    
    Cleanup["_cleanup_states()<br/>intervenable_base.py:725-737"]
    ExecutionState --> Cleanup
```

**State lifecycle:**

- **Configuration state**: Created once, remains constant
- **Model state**: Initialized at `IntervenableModel` construction, modified only for parameter updates
- **Execution state**: Created per forward pass, cleaned up after
- **Persistent state**: Trainable intervention parameters that can be saved/loaded

The `_cleanup_states()` method [pyvene/models/intervenable_base.py:725-737]() clears transient execution state between forward passes to prevent memory leaks and ensure clean state for generation.

**Sources:** [pyvene/models/intervenable_base.py:725-737](), [pyvene/models/intervenable_base.py:290-396]()

## Intervention Key System

The system uses a string-based key system to uniquely identify each intervention:

```mermaid
graph TB
    RepConfig["RepresentationConfig<br/>layer=0, component=mlp_output<br/>unit=pos, max_number_of_units=1"]
    
    KeyGen["_get_representation_key()<br/>intervenable_base.py:269-288"]
    
    Key["Key Format:<br/>layer_0_comp_mlp_output_unit_pos_nunit_1#0"]
    
    Collision["Collision Counter<br/>_key_collision_counter<br/>Handles duplicate configs"]
    
    Maps["Key Usage:<br/>self.interventions[key]<br/>self.intervention_hooks[key]<br/>self.activations[key]"]
    
    Sorted["self.sorted_keys<br/>Topological order for execution"]
    
    RepConfig --> KeyGen
    KeyGen --> Key
    KeyGen --> Collision
    Key --> Maps
    Key --> Sorted
```

**Key structure:**
- Format: `layer_{L}_comp_{C}_unit_{U}_nunit_{N}#{counter}`
- Example: `"layer_8_comp_block_output_unit_pos_nunit_1#0"`
- Special case: Direct string access like `"h[10].attn.output"` uses: `"comp_h[10]_attn_output_unit_pos_nunit_1#0"`

The collision counter handles cases where multiple interventions target the same location with different intervention types or parameters.

**Sources:** [pyvene/models/intervenable_base.py:269-288](), [pyvene/models/intervenable_base.py:95-235]()

## Forward Pass Orchestration

The `forward()` method orchestrates the entire intervention process:

```mermaid
graph TB
    ForwardCall["forward(base, sources, unit_locations, subspaces)"]
    
    InputVal["_input_validation()<br/>Check args consistency<br/>intervenable_base.py:414-452"]
    
    Broadcast["Broadcast Utilities<br/>_broadcast_unit_locations()<br/>_broadcast_sources()<br/>_broadcast_subspaces()"]
    
    ModeCheck{"mode == 'parallel'<br/>or 'serial'?"}
    
    Parallel["_sync_forward_with_parallel_intervention()<br/>intervenable_base.py:1235-1392"]
    
    Serial["_sync_forward_with_serial_intervention()<br/>intervenable_base.py:1394-1571"]
    
    Cleanup["_cleanup_states()<br/>Clear transient state"]
    
    Return["Return IntervenableModelOutput<br/>original_outputs<br/>intervened_outputs<br/>collected_activations"]
    
    ForwardCall --> InputVal
    InputVal --> Broadcast
    Broadcast --> ModeCheck
    ModeCheck -->|parallel| Parallel
    ModeCheck -->|serial| Serial
    Parallel --> Cleanup
    Serial --> Cleanup
    Cleanup --> Return
```

**Parallel mode flow:**
1. Run source forward passes with getter hooks (cache activations)
2. Run base forward pass with setter hooks (apply interventions using cached activations)

**Serial mode flow:**
1. Run source_0 → cache
2. Run source_1 with interventions from source_0 → cache
3. Run base with interventions from source_N

**Sources:** [pyvene/models/intervenable_base.py:1235-1571]()

## Design Principles Summary

The architecture embodies several key design principles:

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Separation of Concerns** | Three-layer architecture | Easy to extend without breaking existing code |
| **Configuration-Driven** | Declarative `IntervenableConfig` | Serializable, composable, validatable |
| **Hook-Based** | PyTorch forward hooks | Non-invasive, works with any model |
| **Model-Agnostic** | Registry pattern for model types | Support 20+ architectures with uniform API |
| **Type Safety** | NamedTuple for configs, type hints | Catch errors at configuration time |
| **Lazy Evaluation** | Hooks registered but not executed until forward | Efficient for complex intervention schemes |
| **Composable** | Multiple interventions via grouping | Complex experiments like path patching |

**Sources:** [pyvene/models/intervenable_base.py:1-700](), [pyvene/models/configuration_intervenable_model.py:1-138]()

---

# Page: IntervenableModel

# IntervenableModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



## Purpose and Scope

The `IntervenableModel` class is the central orchestration component in pyvene that wraps a PyTorch model to enable surgical interventions on its internal representations during forward passes. This document covers the class structure, initialization process, forward pass mechanics, and key methods. For information about:
- Configuring where and how to intervene, see [Configuration System](#2.2)
- The detailed intervention execution pipeline and hook mechanics, see [Intervention Execution](#2.3)
- Specific intervention types and their behaviors, see [Intervention Types](#3)

## Class Hierarchy

```mermaid
graph TB
    subgraph "Base Class Layer"
        BaseModel["BaseModel<br/>nn.Module<br/>Shared initialization & state"]
    end
    
    subgraph "Backend Implementations"
        IntervenableModel["IntervenableModel<br/>BACKEND = 'native'<br/>PyTorch hooks"]
        IntervenableNdifModel["IntervenableNdifModel<br/>BACKEND = 'ndif'<br/>nnsight tracer"]
    end
    
    subgraph "Public API"
        build["build_intervenable_model()<br/>Factory function"]
    end
    
    BaseModel --> IntervenableModel
    BaseModel --> IntervenableNdifModel
    build --> IntervenableModel
    build --> IntervenableNdifModel
    
    subgraph "Key Responsibilities"
        Init["__init__()<br/>Parse config<br/>Create interventions<br/>Register hooks"]
        Forward["forward()<br/>Execute interventions<br/>Return outputs"]
        State["State Management<br/>activations<br/>hot_activations<br/>_intervention_state"]
        Methods["Key Methods<br/>get_trainable_parameters()<br/>save() / load()<br/>generate()"]
    end
    
    IntervenableModel --> Init
    IntervenableModel --> Forward
    IntervenableModel --> State
    IntervenableModel --> Methods
```

**Sources:**
- [pyvene/models/intervenable_base.py:45-257]()
- [pyvene/models/intervenable_base.py:699-1816]()
- [pyvene/__init__.py:5-8]()

## Core Architecture

The `IntervenableModel` is built around several interconnected components that manage intervention lifecycle:

```mermaid
graph LR
    subgraph "Initialization Phase"
        Config["IntervenableConfig<br/>representations list"]
        Parse["_get_representation_key()<br/>Generate unique keys"]
        InstInt["Instantiate Interventions<br/>interventions: ModuleDict"]
        RegHook["get_module_hook()<br/>Register hooks on model"]
    end
    
    subgraph "Runtime State"
        Keys["sorted_keys<br/>Intervention execution order"]
        Groups["_intervention_group<br/>OrderedDict by group_key"]
        Pointers["_intervention_pointers<br/>intervention_link_key mapping"]
        RevLink["_intervention_reverse_link<br/>key to link# mapping"]
        Counters["_key_getter_call_counter<br/>_key_setter_call_counter"]
    end
    
    subgraph "Activation Storage"
        Cache["activations: Dict<br/>Cached source activations"]
        HotCache["hot_activations: Dict<br/>Linked intervention outputs"]
        BatchSel["_batched_setter_activation_select<br/>Per-batch selection tracking"]
    end
    
    Config --> Parse
    Parse --> InstInt
    InstInt --> RegHook
    
    Parse --> Keys
    Keys --> Groups
    InstInt --> Pointers
    Pointers --> RevLink
    RegHook --> Counters
    
    Keys --> Cache
    Groups --> HotCache
    Counters --> BatchSel
```

**Sources:**
- [pyvene/models/intervenable_base.py:84-256]()
- [pyvene/models/intervenable_base.py:269-288]()

## Initialization Process

The initialization of `IntervenableModel` follows a multi-stage process:

### Stage 1: Configuration Parsing

```mermaid
sequenceDiagram
    participant User
    participant Init as __init__()
    participant Config as IntervenableConfig
    participant RepConfig as RepresentationConfig
    
    User->>Init: config + model
    Init->>Init: Cast dict/list to IntervenableConfig
    Init->>Config: Parse config.representations
    
    loop For each representation
        Config->>RepConfig: Extract layer, component, unit, etc.
        RepConfig->>Init: Validated RepresentationConfig object
    end
    
    Init->>Init: Store self.config
    Init->>Init: Set self.mode (parallel/serial)
    Init->>Init: Detect self.is_model_stateless
```

The constructor accepts either a dictionary, list, or `IntervenableConfig` object:

```python
# Dictionary shorthand (lazy initialization)
pv.IntervenableModel({"layer": 0, "component": "mlp_output"}, model=gpt2)

# Full configuration object
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "block_output"}
], mode="parallel")
pv.IntervenableModel(config, model=gpt2)
```

**Sources:**
- [pyvene/models/intervenable_base.py:50-78]()
- [pyvene_101.ipynb:15-57]()

### Stage 2: Intervention Instantiation

```mermaid
graph TB
    subgraph "For Each Representation"
        GetKey["_get_representation_key()<br/>Generate unique key"]
        CheckPre["Check if intervention<br/>pre-initialized"]
        
        subgraph "Create Intervention"
            GetDim["get_dimension_by_component()<br/>Calculate embed_dim"]
            CallInit["intervention_function(**metadata)<br/>Instantiate intervention"]
        end
        
        CheckLink{"intervention_link_key<br/>specified?"}
        LinkExist{"Key exists in<br/>_intervention_pointers?"}
        CreatePtr["Store in _intervention_pointers"]
        ReuseInt["Reuse existing intervention"]
        
        StoreInt["Store in interventions[key]"]
        StoreRepr["Store in representations[key]"]
    end
    
    GetKey --> CheckPre
    CheckPre -->|No pre-init| GetDim
    GetDim --> CallInit
    
    CheckPre -->|Pre-initialized| CheckLink
    CallInit --> CheckLink
    
    CheckLink -->|Yes| LinkExist
    CheckLink -->|No| StoreInt
    
    LinkExist -->|No| CreatePtr
    LinkExist -->|Yes| ReuseInt
    
    CreatePtr --> StoreInt
    ReuseInt --> StoreInt
    
    StoreInt --> StoreRepr
```

Key generation ensures unique identifiers for each intervention point:

```python
# From _get_representation_key()
# Format: "layer_{l}_comp_{c}_unit_{u}_nunit_{n}#{collision_counter}"
# Example: "layer_0_comp_mlp_output_unit_pos_nunit_1#0"
```

**Sources:**
- [pyvene/models/intervenable_base.py:119-175]()
- [pyvene/models/intervenable_base.py:269-288]()
- [pyvene/models/modeling_utils.py:112-145]()

### Stage 3: Hook Registration and Grouping

```mermaid
graph TB
    subgraph "Hook Registration"
        GetHook["get_module_hook()<br/>Retrieve target module"]
        ModuleMap["type_to_module_mapping<br/>Abstract to concrete"]
        ModulePath["Navigate model tree<br/>getattr_for_torch_module()"]
        HookType["Determine hook type<br/>CONST_INPUT_HOOK<br/>CONST_OUTPUT_HOOK"]
        StoreHook["Store in intervention_hooks[key]"]
    end
    
    subgraph "Grouping Logic"
        CheckGroup{"group_key<br/>specified?"}
        CreateGroup["Add to _intervention_group[group_key]"]
        UniqueGroup["Create unique group<br/>_group_key_inc++"]
        ValidateOrder["Validate ascending order<br/>of group_keys"]
    end
    
    subgraph "Execution Order"
        SortFn{"intervenables_sort_fn<br/>provided?"}
        CustomSort["Custom topological sort"]
        DefaultSort["Use original key order"]
        StoreSorted["Store in self.sorted_keys"]
    end
    
    GetHook --> ModuleMap
    ModuleMap --> ModulePath
    ModulePath --> HookType
    HookType --> StoreHook
    
    StoreHook --> CheckGroup
    CheckGroup -->|Yes| CreateGroup
    CheckGroup -->|No| UniqueGroup
    CreateGroup --> ValidateOrder
    UniqueGroup --> ValidateOrder
    
    ValidateOrder --> SortFn
    SortFn -->|Yes| CustomSort
    SortFn -->|No| DefaultSort
    CustomSort --> StoreSorted
    DefaultSort --> StoreSorted
```

**Sources:**
- [pyvene/models/intervenable_base.py:167-175]()
- [pyvene/models/intervenable_base.py:186-235]()
- [pyvene/models/modeling_utils.py:147-182]()

## Forward Pass Mechanics

The `forward()` method differs between parallel and serial modes:

### Parallel Mode (Default)

```mermaid
sequenceDiagram
    participant User
    participant IM as IntervenableModel
    participant Hook as Hook System
    participant Int as Intervention
    participant Cache as Activation Cache
    participant Model as Base Model
    
    User->>IM: forward(base, sources, unit_locations)
    IM->>IM: _input_validation()
    IM->>IM: _broadcast_unit_locations()
    IM->>IM: _broadcast_sources()
    
    Note over IM: Phase 1: Gather source activations
    loop For each source in sources
        IM->>Hook: Register getter hooks
        Hook->>Model: Forward pass on source
        Model->>Hook: Trigger hook
        Hook->>IM: _gather_intervention_output()
        IM->>Cache: Store in activations[key]
        Hook->>Hook: Remove getter hooks
    end
    
    Note over IM: Phase 2: Intervene on base
    IM->>Hook: Register setter hooks
    Hook->>Model: Forward pass on base
    Model->>Hook: Trigger hook
    Hook->>Cache: Retrieve from activations[key]
    Hook->>Int: do_intervention(base, source)
    Int->>Int: forward(base, source, subspaces)
    Int->>Hook: Return intervened_representation
    Hook->>IM: _scatter_intervention_output()
    Hook->>Model: Continue forward pass
    Model->>IM: Return final outputs
    
    IM->>IM: _cleanup_states()
    IM->>User: IntervenableModelOutput
```

**Sources:**
- [pyvene/models/intervenable_base.py:1037-1238]()

### Serial Mode

In serial mode, interventions are chained such that each intervention's output becomes the input for the next:

```python
# Serial mode example
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "mlp_output"}
], mode="serial")

# Intervention order: source_0 -> source_1 -> base
intervened_outputs = pv_gpt2(
    base, sources,
    {"source_0->source_1": 3, "source_1->base": 4}
)
```

**Sources:**
- [pyvene/models/intervenable_base.py:1240-1445]()
- [pyvene_101.ipynb:560-606]()

## Key Components

### Interventions Registry

| Component | Type | Purpose |
|-----------|------|---------|
| `interventions` | `torch.nn.ModuleDict` | Stores intervention instances indexed by unique keys |
| `representations` | `Dict` | Maps keys to `RepresentationConfig` objects |
| `intervention_hooks` | `Dict` | Maps keys to `(module_hook, hook_type)` tuples |
| `_intervention_reverse_link` | `Dict` | Maps keys to `"link#{intervention_link_key}"` for weight sharing |

**Sources:**
- [pyvene/models/intervenable_base.py:95-109]()

### Activation Caching

| Cache | Purpose | Lifecycle |
|-------|---------|-----------|
| `activations` | Stores source activations gathered during source forward passes | Cleared after each forward call via `_cleanup_states()` |
| `hot_activations` | Stores intermediate outputs from linked interventions for reuse | Cleared after each forward call |
| `_batched_setter_activation_select` | Tracks per-batch activation selection during setter phase | Cleared after each forward call |

**Sources:**
- [pyvene/models/intervenable_base.py:237-250]()
- [pyvene/models/intervenable_base.py:1476-1490]()

### State Tracking

```mermaid
graph TB
    subgraph "Intervention State"
        IntState["InterventionState<br/>Per-key state object"]
        GetterVer["getter_version<br/>Incremented on getter hook"]
        SetterVer["setter_version<br/>Incremented on setter hook"]
    end
    
    subgraph "Call Counters"
        GetCounter["_key_getter_call_counter<br/>Tracks getter invocations"]
        SetCounter["_key_setter_call_counter<br/>Tracks setter invocations"]
    end
    
    subgraph "Generation Flags"
        IsGen["_is_generation<br/>Model.generate() active"]
        IntOnPrompt["_intervene_on_prompt<br/>Intervene on prompt tokens"]
    end
    
    IntState --> GetterVer
    IntState --> SetterVer
    
    GetCounter -.->|Used by| IntState
    SetCounter -.->|Used by| IntState
    
    IsGen --> IntOnPrompt
```

**Sources:**
- [pyvene/models/intervenable_base.py:100-113]()
- [pyvene/models/intervenable_base.py:176-182]()

## Key Methods

### Parameter Management

```python
# Get all trainable parameters (interventions + model if enabled)
params = intervenable_model.get_trainable_parameters()

# Named parameters (for HuggingFace compatibility)
for name, param in intervenable_model.named_parameters():
    print(f"{name}: {param.shape}")
    # Examples:
    # "layer_0_comp_mlp_output_unit_pos_nunit_1#0.rotate_layer.weight"
    # "model.transformer.wte.weight" (if model gradients enabled)

# Count trainable parameters (excludes linked interventions)
total_params = intervenable_model.count_parameters(include_model=False)
```

**Sources:**
- [pyvene/models/intervenable_base.py:290-315]()
- [pyvene/models/intervenable_base.py:379-396]()

### Gradient Control

| Method | Purpose | Effect |
|--------|---------|--------|
| `disable_model_gradients()` | Freeze base model weights | Sets `model.eval()` and `param.requires_grad=False` for all model parameters |
| `enable_model_gradients()` | Enable base model training | Sets `model.train()` and `param.requires_grad=True` for all model parameters |
| `set_zero_grad()` / `zero_grad()` | Zero out intervention gradients | Calls `zero_grad()` on all `TrainableIntervention` instances |

**Sources:**
- [pyvene/models/intervenable_base.py:337-412]()

### Save and Load

```python
# Save interventions to directory
intervenable_model.save(
    save_directory="./my_interventions/",
    save_to_hf_hub=False  # Optional: push to HuggingFace Hub
)

# Saved files structure:
# ./my_interventions/
#   ├── config.json                    # IntervenableConfig
#   ├── intervenable_config.json       # Legacy format
#   └── intkey#0.bin                   # Intervention weights (one per unique intervention)

# Load interventions
loaded_model = pv.IntervenableModel.load(
    load_directory="./my_interventions/",
    model=gpt2  # Must provide base model
)
```

**Sources:**
- [pyvene/models/intervenable_base.py:1818-1941]()
- [pyvene/models/intervenable_base.py:1943-2092]()

### Generation Support

```python
# Intervene during model.generate()
_, intervened_story = intervenable_model.generate(
    base=tokenizer("Once upon a time", return_tensors="pt"),
    sources=tokenizer("happy story", return_tensors="pt"),  # Optional
    source_representations=emb_happy,  # Or pass pre-computed embeddings
    unit_locations={"sources->base": 0},  # Intervene on first token
    intervene_on_prompt=True,  # Intervene on prompt tokens
    max_length=50
)
```

The `generate()` method wraps the model's native generation and applies interventions:
- If `intervene_on_prompt=True`, interventions are applied to prompt tokens
- Can intervene on each generated token by maintaining state across generation steps
- Uses `_is_generation` flag internally to handle stateful intervention application

**Sources:**
- [pyvene/models/intervenable_base.py:2094-2244]()
- [pyvene_101.ipynb:263-289]()

## Output Structure

```mermaid
graph LR
    subgraph "IntervenableModelOutput"
        Orig["original_outputs<br/>Optional[Any]<br/>Unmodified model output"]
        Interv["intervened_outputs<br/>Optional[Any]<br/>Modified model output"]
        Collect["collected_activations<br/>Optional[Any]<br/>From CollectIntervention"]
    end
    
    Forward["forward()"] --> IMO["IntervenableModelOutput"]
    IMO --> Orig
    IMO --> Interv
    IMO --> Collect
```

The forward method returns a tuple that can be unpacked:

```python
# Typical usage
_, intervened_outputs = intervenable_model(
    base=base_input,
    sources=source_input,
    unit_locations={"sources->base": 3}
)

# Access original outputs
original_outputs, intervened_outputs = intervenable_model(
    base=base_input,
    sources=source_input,
    unit_locations={"sources->base": 3},
    output_original_output=True  # Enable original output
)

# Collect activations
_, _, collected_activations = intervenable_model(
    base=base_input,
    unit_locations={"base": 3}
)  # When using CollectIntervention
```

**Sources:**
- [pyvene/models/intervenable_base.py:35-42]()
- [pyvene/models/intervenable_base.py:1222-1238]()

## Intervention Execution Helpers

### Gathering Activations

```mermaid
graph TB
    ModuleOut["Module Output<br/>(tuple, dict, or tensor)"]
    
    CheckLink{"Key in<br/>_intervention_reverse_link?"}
    HotGather["Retrieve from<br/>hot_activations"]
    
    CastStruct["Data Structure Casting<br/>Extract tensor from tuple/dict"]
    
    SubComp["output_to_subcomponent()<br/>Extract Q/K/V component"]
    
    GatherNeurons["gather_neurons()<br/>Select by unit_locations"]
    
    Result["selected_output<br/>Tensor for intervention"]
    
    ModuleOut --> CheckLink
    CheckLink -->|Yes, linked| HotGather
    CheckLink -->|No| CastStruct
    HotGather --> Result
    
    CastStruct --> SubComp
    SubComp --> GatherNeurons
    GatherNeurons --> Result
```

**Method: `_gather_intervention_output()`**

This method extracts the specific activations to be intervened on:

1. **Link Check**: If the intervention is linked via `intervention_link_key`, retrieves the output from `hot_activations` (cached from a previous intervention in the same forward pass)

2. **Subcomponent Extraction**: For components like `head_value_output`, extracts the relevant portion (e.g., V from concatenated QKV)

3. **Unit Selection**: Uses `gather_neurons()` to select specific positions, heads, or other units based on `unit_locations`

**Sources:**
- [pyvene/models/intervenable_base.py:454-507]()
- [pyvene/models/modeling_utils.py:262-321]()

### Scattering Activations

```mermaid
graph TB
    IntervenedRep["intervened_representation<br/>Modified activations"]
    OrigOutput["original_output<br/>Full module output"]
    
    CastStruct["Data Structure Casting<br/>Handle tuple/dict"]
    
    CheckUnitLoc{"unit_locations<br/>is None?"}
    ReplaceAll["Replace all activations<br/>original_output[:] = intervened"]
    
    GetMeta["output_to_subcomponent()<br/>on torch.arange to get indices"]
    
    ScatterNeurons["scatter_neurons()<br/>Insert at unit_locations"]
    
    Result["modified original_output<br/>(in-place modification)"]
    
    IntervenedRep --> CastStruct
    OrigOutput --> CastStruct
    
    CastStruct --> CheckUnitLoc
    CheckUnitLoc -->|Yes| ReplaceAll
    CheckUnitLoc -->|No| GetMeta
    
    ReplaceAll --> Result
    GetMeta --> ScatterNeurons
    ScatterNeurons --> Result
```

**Method: `_scatter_intervention_output()`**

This method inserts the intervened activations back into the original tensor:

1. **Full Replacement**: If `unit_locations` is `None`, replaces all activations

2. **Index Calculation**: Determines start/end indices for subcomponents (e.g., V in QKV)

3. **Surgical Insertion**: Uses `scatter_neurons()` to insert only at specified locations, preserving other activations

**Sources:**
- [pyvene/models/intervenable_base.py:509-552]()
- [pyvene/models/modeling_utils.py:324-446]()

## Input Broadcasting

The `IntervenableModel` provides flexible input formats that are automatically broadcast to the internal representation:

### Unit Locations Broadcasting

```python
# Simple integer: applies to all interventions at all batch positions
unit_locations = {"sources->base": 3}
# Broadcasts to: ([[[3]]*batch_size]*n_interventions, [[[3]]*batch_size]*n_interventions)

# Token range: applies to all interventions
unit_locations = {"sources->base": [0, 1, 2, 3]}
# Broadcasts to: ([[range]*batch_size]*n_interventions, [[range]*batch_size]*n_interventions)

# Different source/base positions
unit_locations = {"sources->base": (3, 4)}
# Intervention at source position 3, base position 4

# Per-batch, per-intervention specification (full control)
unit_locations = {
    "sources->base": (
        [[[3]], [[4]]],  # Source positions for intervention 1, 2
        [[[3]], [[4]]]   # Base positions for intervention 1, 2
    )
}
```

**Sources:**
- [pyvene/models/intervenable_base.py:554-639]()

### Source Broadcasting

```python
# Single source: broadcasts to all interventions
sources = [tokenizer("text", return_tensors="pt")]
# Broadcasts to length matching _intervention_group

# Multiple sources: one per intervention group
sources = [source1, source2, source3]
# Must match len(self._intervention_group)
```

**Sources:**
- [pyvene/models/intervenable_base.py:662-673]()

### Subspace Broadcasting

```python
# Single subspace index
subspaces = 0
# Broadcasts to: [[[0]]*batch_size]*n_interventions

# List of dimension indices
subspaces = [0, 10, 20]
# Broadcasts to: [[[0, 10, 20]]*batch_size]*n_interventions

# Full control per intervention
subspaces = [[[0]], [[1]]]
# Subspace 0 for intervention 1, subspace 1 for intervention 2
```

**Sources:**
- [pyvene/models/intervenable_base.py:675-690]()

## Training Support

The `IntervenableModel` supports end-to-end training of intervention parameters:

```python
# Setup trainable intervention
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "low_rank_dimension": 4
}, pv.LowRankRotatedSpaceIntervention)

intervenable_model = pv.IntervenableModel(config, model=gpt2)

# Forward pass with gradient tracking
last_hidden = intervenable_model(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    sources=tokenizer("The capital of Italy is", return_tensors="pt"),
    unit_locations={"sources->base": 3}
)[-1].last_hidden_state

# Compute loss and backpropagate
loss = compute_loss(last_hidden, target)
loss.backward()  # Gradients flow through intervention parameters

# Get trainable parameters for optimizer
optimizer = torch.optim.Adam(
    intervenable_model.get_trainable_parameters(),
    lr=1e-3
)
optimizer.step()
```

### Gradient Flow Path

```mermaid
graph TB
    Loss["Loss"]
    LastHidden["last_hidden_state"]
    ModelOut["Model Output"]
    
    subgraph "Intervention Layer"
        Scatter["scatter_neurons()<br/>Insert back into tensor"]
        IntForward["intervention.forward()<br/>Apply transformation"]
        RotWeight["rotate_layer.weight<br/>Trainable parameter"]
    end
    
    Gather["gather_neurons()<br/>Extract activations"]
    ModuleOut["Module Output"]
    
    Loss --> LastHidden
    LastHidden --> ModelOut
    ModelOut --> Scatter
    Scatter --> IntForward
    IntForward --> RotWeight
    IntForward --> Gather
    Gather --> ModuleOut
    
    style RotWeight fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:**
- [pyvene/models/intervenable_base.py:290-301]()
- [pyvene_101.ipynb:121-148]()

## Multi-Source Interventions

### Parallel Mode

In parallel mode, all source forward passes occur first, then base receives interventions from all sources simultaneously:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "mlp_output"}
], mode="parallel")

# Two sources for two interventions
sources = [source1, source2]
intervened_outputs = pv_gpt2(
    base, sources,
    {"sources->base": 4}  # Both intervene at position 4
)
```

**Execution order:**
1. Forward source1 → cache activations for intervention 1
2. Forward source2 → cache activations for intervention 2
3. Forward base with both interventions applied

**Sources:**
- [pyvene/models/intervenable_base.py:1037-1238]()

### Serial Mode

In serial mode, interventions are chained where each intervention's output becomes the input for the next:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "mlp_output"}
], mode="serial")

sources = [source1, source2]
intervened_outputs = pv_gpt2(
    base, sources,
    {"source_0->source_1": 3, "source_1->base": 4}
)
```

**Execution order:**
1. Forward source1 → cache activations
2. Forward source2 with intervention from source1 at position 3 → cache activations
3. Forward base with intervention from modified source2 at position 4

**Sources:**
- [pyvene/models/intervenable_base.py:1240-1445]()

## Additional Features

### Temperature Control

For interventions with learnable boundaries (e.g., `BoundlessRotatedSpaceIntervention`, `SigmoidMaskIntervention`):

```python
# Set temperature for sigmoid boundary
intervenable_model.set_temperature(torch.tensor(50.0))
```

**Sources:**
- [pyvene/models/intervenable_base.py:328-335]()

### Device Management

```python
# Move interventions and model to device
intervenable_model.set_device("cuda:0", set_model=True)

# Get current device
device = intervenable_model.get_device()
```

**Sources:**
- [pyvene/models/intervenable_base.py:364-377]()

### Fast Path Optimization

When `use_fast=True`, the library optimizes for static intervention locations within a batch:

```python
# Enable fast path
intervenable_model = pv.IntervenableModel(
    config, model=gpt2, use_fast=True
)

# Only the first location in the batch is used
unit_locations = {"sources->base": [[1, 2], [3, 4]]}
# With use_fast, only position 1 (first element) is considered
```

**Warning:** This assumes all examples in a batch intervene at the same location.

**Sources:**
- [pyvene/models/intervenable_base.py:62-77]()

## NDIF Backend

The `IntervenableNdifModel` provides an alternative backend using nnsight for remote execution:

```python
try:
    import nnsight
    # Build with NDIF backend
    intervenable_model = pv.build_intervenable_model(
        config, model, backend="ndif"
    )
except ImportError:
    print("nnsight not installed")
```

**Key differences from native backend:**
- Uses `nnsight.Tracer` instead of PyTorch hooks
- Limited intervention support (no generation, no stateful models)
- Enables remote execution without local GPU resources

**Sources:**
- [pyvene/models/intervenable_base.py:699-1018]()
- [pyvene/models/intervenable_base.py:29-32]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



## Purpose and Scope

The Configuration System defines **where** and **how** interventions are applied to model activations. It provides a declarative interface for specifying intervention locations (layer, component, position), intervention types (swap, add, rotate), and organizational patterns (grouping, linking, subspaces). This system translates high-level intervention specifications into the concrete hooks and operations executed by `IntervenableModel` (see [IntervenableModel](#2.1)).

For information about the actual execution of configured interventions, see [Intervention Execution](#2.3). For details about specific intervention types, see [Intervention Types](#3).

---

## Core Configuration Classes

### RepresentationConfig Structure

```mermaid
graph TB
    subgraph "RepresentationConfig (namedtuple)"
        Location["Location Fields<br/>layer, component, unit<br/>max_number_of_units"]
        IntType["Intervention Specification<br/>intervention_type<br/>intervention<br/>low_rank_dimension<br/>latent_dim"]
        Org["Organization Fields<br/>subspace_partition<br/>group_key<br/>intervention_link_key<br/>moe_key"]
        Source["Source Fields<br/>source_representation<br/>hidden_source_representation"]
    end
    
    Location --> IntType
    IntType --> Org
    Org --> Source
    
    style Location fill:#f9f9f9
    style IntType fill:#f9f9f9
    style Org fill:#f9f9f9
    style Source fill:#f9f9f9
```

**Diagram: RepresentationConfig field categories**

`RepresentationConfig` is a `namedtuple` that specifies a single intervention point. It contains 14 fields organized into four categories: location (where to intervene), intervention specification (what type), organization (how to coordinate with other interventions), and source (constant values if needed).

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21]()

---

### IntervenableConfig Architecture

```mermaid
graph TB
    IC["IntervenableConfig<br/>(PretrainedConfig)"]
    
    subgraph "Core Fields"
        Reps["representations: List[RepresentationConfig]<br/>One or more intervention specifications"]
        IntTypes["intervention_types: type | List[type]<br/>Intervention classes to instantiate"]
        Mode["mode: str<br/>'parallel' or 'serial'"]
        Keys["sorted_keys: List[str] | None<br/>Execution order of interventions"]
    end
    
    subgraph "Methods"
        Init["__init__(...)<br/>Parse and validate representations"]
        AddInt["add_intervention(representations)<br/>Append new intervention configs"]
        Repr["__repr__()<br/>Human-readable serialization"]
    end
    
    IC --> Reps
    IC --> IntTypes
    IC --> Mode
    IC --> Keys
    
    IC -.-> Init
    IC -.-> AddInt
    IC -.-> Repr
    
    style IC fill:#ff9999
    style Reps fill:#f9f9f9
    style IntTypes fill:#f9f9f9
    style Mode fill:#f9f9f9
    style Keys fill:#f9f9f9
```

**Diagram: IntervenableConfig class structure**

`IntervenableConfig` extends `PretrainedConfig` from transformers and serves as a container for one or more `RepresentationConfig` objects. It handles casting from dict/list formats to `RepresentationConfig` namedtuples and validates that intervention types are properly specified.

**Sources:** [pyvene/models/configuration_intervenable_model.py:24-138]()

---

## Configuration Creation Patterns

### Pattern 1: Lazy Dict-Based Configuration

```python
# Single intervention with dict
pv_model = pv.IntervenableModel({
    "layer": 0,
    "component": "mlp_output",
    "source_representation": torch.zeros(768)
}, model=model)
```

This pattern automatically wraps the dict in `IntervenableConfig([RepresentationConfig(**dict)])`. Most concise for single interventions.

**Sources:** [pyvene/models/intervenable_base.py:52-55](), [tests/integration_tests/IntervenableBasicTestCase.py:19-24]()

---

### Pattern 2: Explicit IntervenableConfig

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 1, "component": "mlp_output"}
], mode="parallel")

pv_model = pv.IntervenableModel(config, model=model)
```

Explicit configuration object allows specifying `mode`, multiple interventions, and complex patterns. Recommended for multi-location interventions.

**Sources:** [pyvene/models/configuration_intervenable_model.py:25-83](), [tests/integration_tests/IntervenableBasicTestCase.py:38-48]()

---

### Pattern 3: RepresentationConfig Constructor

```python
repr_config = pv.RepresentationConfig(
    layer=0,
    component="mlp_output",
    unit="pos",
    intervention_type=pv.VanillaIntervention
)
config = pv.IntervenableConfig([repr_config])
```

Most explicit pattern, useful when programmatically generating configurations or when IDE autocomplete is desired.

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21]()

---

## Configuration Field Reference

```mermaid
graph LR
    subgraph "Location Fields"
        L1["layer: int<br/>Layer index (0-indexed)"]
        L2["component: str<br/>Abstract name or direct path"]
        L3["unit: str<br/>'pos', 'h', 'h.pos', 't'"]
        L4["max_number_of_units: int<br/>Maximum simultaneous units"]
    end
    
    subgraph "Intervention Fields"
        I1["intervention_type: type<br/>Intervention class reference"]
        I2["intervention: Intervention<br/>Pre-instantiated object"]
        I3["low_rank_dimension: int<br/>For trainable interventions"]
        I4["latent_dim: int<br/>For autoencoder interventions"]
    end
    
    subgraph "Organization Fields"
        O1["subspace_partition: List<br/>Dimension ranges"]
        O2["group_key: int<br/>Grouping identifier"]
        O3["intervention_link_key: Any<br/>Weight sharing key"]
        O4["moe_key: int<br/>MoE expert index"]
    end
    
    subgraph "Source Fields"
        S1["source_representation: Tensor<br/>Constant source values"]
        S2["hidden_source_representation<br/>Hidden constant source"]
    end
    
    style L1 fill:#e8f4f8
    style L2 fill:#e8f4f8
    style L3 fill:#e8f4f8
    style L4 fill:#e8f4f8
    style I1 fill:#fff4e6
    style I2 fill:#fff4e6
    style I3 fill:#fff4e6
    style I4 fill:#fff4e6
    style O1 fill:#f0f8e8
    style O2 fill:#f0f8e8
    style O3 fill:#f0f8e8
    style O4 fill:#f0f8e8
    style S1 fill:#fef0f0
    style S2 fill:#fef0f0
```

**Diagram: RepresentationConfig field categories and purposes**

| Field Category | Fields | Purpose |
|----------------|--------|---------|
| **Location** | `layer`, `component`, `unit`, `max_number_of_units` | Specify **where** in the model to intervene |
| **Intervention** | `intervention_type`, `intervention`, `low_rank_dimension`, `latent_dim` | Specify **what** intervention to apply |
| **Organization** | `subspace_partition`, `group_key`, `intervention_link_key`, `moe_key` | Coordinate **multiple** interventions |
| **Source** | `source_representation`, `hidden_source_representation` | Provide **constant** intervention sources |

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21]()

---

## Component Specification

### Abstract Component Names

Abstract components are model-agnostic identifiers mapped to actual module paths via `type_to_module_mapping`:

| Abstract Component | Description | Example Models |
|-------------------|-------------|----------------|
| `block_output` | Output of a transformer block | GPT-2, LLaMA, GPT-Neo |
| `mlp_output` | Output of MLP sublayer | All transformers |
| `attention_output` | Output of attention sublayer | All transformers |
| `attention_input` | Input to attention sublayer | All transformers |
| `head_attention_value_output` | Per-head attention values | All transformers |
| `mlp_activation` | MLP activation layer | GPT-2, LLaMA |
| `attention_weight` | Attention weight matrix | All transformers |
| `cell_output` | RNN cell output | GRU, LSTM |

```python
# Using abstract component
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "mlp_output"  # Mapped to actual module path
})
```

**Sources:** [pyvene/models/intervenable_modelcard.py](), [pyvene_101.ipynb:154-157]()

---

### Direct Module Path Specification

Directly specify PyTorch module paths for fine-grained control:

```python
# Direct module path with input/output suffix
config = pv.IntervenableConfig({
    "component": "h[10].attn.attn_dropout.input"
})

# Another example
config = pv.IntervenableConfig({
    "component": "h[0].mlp.output"
})
```

The suffix `.input` or `.output` specifies whether to use `register_forward_pre_hook` or `register_forward_hook`.

**Sources:** [pyvene/models/modeling_utils.py:147-182](), [pyvene_101.ipynb:188-205]()

---

### Component Resolution Flow

```mermaid
graph TB
    Config["RepresentationConfig<br/>component field"]
    
    Check{"Is abstract<br/>component?"}
    
    Abstract["type_to_module_mapping<br/>[model_type][component]"]
    Direct["Parse string path<br/>Extract module + hook type"]
    
    ModulePath["Module path: str<br/>e.g., 'h[%s].mlp'"]
    HookType["Hook type: str<br/>CONST_INPUT_HOOK or<br/>CONST_OUTPUT_HOOK"]
    
    GetModule["getattr_for_torch_module()<br/>Recursively access module"]
    
    Module["PyTorch nn.Module"]
    Hook["register_forward_hook or<br/>register_forward_pre_hook"]
    
    Config --> Check
    Check -->|Yes| Abstract
    Check -->|No| Direct
    
    Abstract --> ModulePath
    Abstract --> HookType
    Direct --> ModulePath
    Direct --> HookType
    
    ModulePath --> GetModule
    GetModule --> Module
    HookType --> Hook
    Module --> Hook
    
    style Config fill:#f9f9f9
    style Module fill:#99ff99
    style Hook fill:#99ccff
```

**Diagram: How component specifications resolve to actual PyTorch modules and hooks**

The resolution process:
1. Check if component is in `type_to_module_mapping` for the model type
2. If yes, retrieve `(module_path, hook_type)` tuple
3. If no, parse string to extract module path and infer hook type from `.input`/`.output` suffix
4. Use `getattr_for_torch_module()` to recursively navigate to the module
5. Register appropriate hook based on `hook_type`

**Sources:** [pyvene/models/modeling_utils.py:147-182](), [pyvene/models/intervenable_base.py:167-175]()

---

## Unit Types and Semantics

The `unit` field specifies the **axis** of intervention:

| Unit Type | Meaning | Tensor Indexing | Example Use Cases |
|-----------|---------|-----------------|-------------------|
| `"pos"` | Token position | `tensor[batch, pos, dim]` | Intervene on specific tokens |
| `"h"` | Attention head | `tensor[batch, head, seq, dim]` | Intervene on specific heads |
| `"h.pos"` | Head-position combination | `tensor[batch, head, pos, dim]` | Neuron-level interventions |
| `"t"` | Timestep (RNN) | `tensor[batch, time, dim]` | Intervene on RNN timesteps |

```python
# Position-based intervention
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "unit": "pos"  # Default
})

# Head-based intervention
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "head_attention_value_output",
    "unit": "h"
})

# Head-position combination
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "head_attention_value_output",
    "unit": "h.pos"
})
```

The `unit` field determines how `unit_locations` are interpreted during intervention execution.

**Sources:** [pyvene/models/modeling_utils.py:262-321](), [pyvene_101.ipynb:866-889]()

---

## Subspace Partitioning

Partition representation dimensions to target specific subspaces:

```mermaid
graph TB
    Repr["Full Representation<br/>shape: (batch, seq, 768)"]
    
    Config["subspace_partition:<br/>[[0, 256], [256, 512], [512, 768]]"]
    
    Sub0["Subspace 0<br/>dims 0-256"]
    Sub1["Subspace 1<br/>dims 256-512"]
    Sub2["Subspace 2<br/>dims 512-768"]
    
    Forward["Forward pass with<br/>subspaces=[1]"]
    
    Result["Only dims 256-512<br/>are intervened"]
    
    Repr --> Config
    Config --> Sub0
    Config --> Sub1
    Config --> Sub2
    
    Sub1 --> Forward
    Forward --> Result
    
    style Config fill:#f9f9f9
    style Result fill:#99ff99
```

**Diagram: Subspace partitioning allows selective intervention on dimension ranges**

### Configuration

```python
config = pv.IntervenableConfig({
    "layer": 0,
    "component": "block_output",
    "subspace_partition": [
        [0, 256],      # Subspace 0
        [256, 512],    # Subspace 1
        [512, 768]     # Subspace 2
    ]
})
```

### Usage During Intervention

```python
# Intervene only on subspace 1 (dims 256-512)
output = pv_model(
    base=base_input,
    sources=[source_input],
    unit_locations={"sources->base": 4},
    subspaces=1  # Can be int or list
)
```

### Subspace Formats

| Format | Example | Meaning |
|--------|---------|---------|
| Single integer | `subspaces=1` | All batches use subspace 1 |
| List of integers | `subspaces=[0, 1, 2]` | Specific subspaces for each batch item |
| Nested structure | `subspaces=[[[0]], [[1]]]` | Per-intervention, per-batch control |

**Sources:** [pyvene/models/interventions.py:35-47](), [tests/integration_tests/IntervenableBasicTestCase.py:356-380](), [pyvene_101.ipynb:430-451]()

---

## Intervention Grouping

Group multiple interventions for coordinated execution:

```mermaid
graph TB
    subgraph "Group 0"
        Int1["layer: 0<br/>component: block_output<br/>group_key: 0"]
        Int2["layer: 2<br/>component: block_output<br/>group_key: 0"]
    end
    
    subgraph "Group 1"
        Int3["layer: 4<br/>component: mlp_output<br/>group_key: 1"]
    end
    
    Exec["Execution Order"]
    
    Source1["Source Example 1<br/>for Group 0"]
    Source2["Source Example 2<br/>for Group 1"]
    
    Int1 --> Exec
    Int2 --> Exec
    Int3 --> Exec
    
    Source1 --> Int1
    Source1 --> Int2
    Source2 --> Int3
    
    style Int1 fill:#e8f4f8
    style Int2 fill:#e8f4f8
    style Int3 fill:#fff4e6
```

**Diagram: Grouping interventions with group_key**

### Configuration

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "block_output", "group_key": 0},
    {"layer": 2, "component": "block_output", "group_key": 0},
    {"layer": 4, "component": "mlp_output", "group_key": 1}
])
```

### Execution Semantics

- All interventions with the same `group_key` execute together
- Each group requires its own source example
- Group keys must be in ascending order
- Within a group, interventions execute in layer order (sorted by `sorted_keys`)

### Usage

```python
pv_model(
    base=base_input,
    sources=[
        source_for_group_0,
        source_for_group_1
    ],
    unit_locations={"sources->base": ...}
)
```

**Sources:** [pyvene/models/intervenable_base.py:184-235](), [tests/integration_tests/IntervenableBasicTestCase.py:306-327]()

---

## Intervention Linking

Share intervention parameters across multiple locations:

```mermaid
graph TB
    Config1["RepresentationConfig<br/>layer: 0, component: block_output<br/>intervention_link_key: 'shared'"]
    
    Config2["RepresentationConfig<br/>layer: 0, component: block_output<br/>intervention_link_key: 'shared'"]
    
    Pointer["_intervention_pointers<br/>['shared']"]
    
    SharedInt["Single Intervention Instance<br/>e.g., LowRankRotatedSpaceIntervention"]
    
    ReverseLink["_intervention_reverse_link<br/>Maps keys to link IDs"]
    
    Config1 --> Pointer
    Config2 --> Pointer
    Pointer --> SharedInt
    
    SharedInt --> ReverseLink
    
    style Pointer fill:#f9f9f9
    style SharedInt fill:#99ff99
```

**Diagram: Intervention linking mechanism for weight sharing**

### Configuration

```python
config = pv.IntervenableConfig([
    {
        "layer": 0, 
        "component": "block_output",
        "subspace_partition": [[0, 256], [256, 512]],
        "intervention_link_key": 0  # Link key
    },
    {
        "layer": 0, 
        "component": "block_output",
        "subspace_partition": [[0, 256], [256, 512]],
        "intervention_link_key": 0  # Same link key
    }
], intervention_types=pv.LowRankRotatedSpaceIntervention)
```

### Mechanism

1. First intervention with a `intervention_link_key` is instantiated normally
2. Stored in `self._intervention_pointers[link_key]`
3. Subsequent interventions with same `link_key` reuse the instance
4. Reverse mapping stored in `self._intervention_reverse_link` for hot activation caching

### Use Cases

- **Subspace Interventions**: Apply the same learned rotation to different subspaces
- **Multi-location DAS**: Learn a single causal subspace applied at multiple layers
- **Parameter Efficiency**: Reduce trainable parameters by sharing across locations

**Sources:** [pyvene/models/intervenable_base.py:146-159](), [tests/integration_tests/IntervenableBasicTestCase.py:382-414]()

---

## Execution Modes

```mermaid
graph TB
    subgraph "Parallel Mode"
        P_Source1["Source 1<br/>Forward pass"]
        P_Source2["Source 2<br/>Forward pass"]
        P_Cache["Cache activations<br/>in self.activations"]
        P_Base["Base<br/>Forward pass"]
        P_Retrieve["Retrieve cached<br/>activations"]
        P_Apply["Apply interventions<br/>at specified locations"]
        
        P_Source1 --> P_Cache
        P_Source2 --> P_Cache
        P_Cache --> P_Base
        P_Base --> P_Retrieve
        P_Retrieve --> P_Apply
    end
    
    subgraph "Serial Mode"
        S_Source1["Source 1<br/>Forward pass"]
        S_Int1["Apply intervention 1<br/>on Source 1"]
        S_Source2["Modified Source 1<br/>becomes Source 2 input"]
        S_Int2["Apply intervention 2<br/>on Source 2"]
        S_Base["Modified Source 2<br/>becomes Base"]
        
        S_Source1 --> S_Int1
        S_Int1 --> S_Source2
        S_Source2 --> S_Int2
        S_Int2 --> S_Base
    end
    
    style P_Cache fill:#99ccff
    style S_Int1 fill:#99ccff
    style S_Int2 fill:#99ccff
```

**Diagram: Parallel vs Serial execution mode flow**

### Parallel Mode (Default)

Sources and base run independently; interventions swap/add cached activations:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "mlp_output"}
], mode="parallel")

pv_model(
    base=base_input,
    sources=[source1, source2],
    unit_locations={"sources->base": 4}
)
```

**Characteristics:**
- All source examples run first to gather activations
- Base example runs with setter hooks that apply interventions
- Each intervention operates independently
- Most common mode for causal analysis

### Serial Mode

Interventions chain sequentially:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "mlp_output"}
], mode="serial")

pv_model(
    base=base_input,
    sources=[source1, source2],
    unit_locations={
        "source_0->source_1": 3,  # source1 intervened at pos 3
        "source_1->base": 4        # result intervenes base at pos 4
    }
)
```

**Characteristics:**
- First intervention modifies source1
- Modified source1 becomes input for second intervention
- Final result becomes the base
- Useful for compositional intervention studies

**Sources:** [pyvene/models/intervenable_base.py:58](), [pyvene/models/configuration_intervenable_model.py:29](), [tests/integration_tests/IntervenableBasicTestCase.py:515-606]()

---

## Configuration Validation and Casting

```mermaid
graph TB
    Input["Input: dict | list | RepresentationConfig"]
    
    Check1{"Is list?"}
    Check2{"Is dict?"}
    Check3{"Is RepresentationConfig?"}
    
    CastList["Cast each element<br/>RepresentationConfig(*item)"]
    CastDict["Cast from dict<br/>RepresentationConfig(**item)"]
    AsIs["Use as-is"]
    
    ValidateInt["Validate intervention_type<br/>or intervention field"]
    ValidateGroup["Validate group_key<br/>ascending order"]
    
    Output["representations:<br/>List[RepresentationConfig]"]
    
    Input --> Check1
    Check1 -->|Yes| CastList
    Check1 -->|No| Check2
    Check2 -->|Yes| CastDict
    Check2 -->|No| Check3
    Check3 -->|Yes| AsIs
    
    CastList --> ValidateInt
    CastDict --> ValidateInt
    AsIs --> ValidateInt
    
    ValidateInt --> ValidateGroup
    ValidateGroup --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#99ff99
```

**Diagram: Configuration casting and validation flow**

The `IntervenableConfig.__init__` method performs several validation steps:

1. **Type Casting**: Converts dicts/lists to `RepresentationConfig` namedtuples
2. **Intervention Type Validation**: Ensures all configs specify intervention type if any do
3. **Group Key Ordering**: Validates that `group_key` values are in ascending order
4. **Consistency Checks**: Ensures only one of `intervention_type` or `intervention` is specified

**Sources:** [pyvene/models/configuration_intervenable_model.py:38-83](), [pyvene/models/intervenable_base.py:119-235]()

---

## Configuration to IntervenableModel Mapping

```mermaid
graph TB
    IC["IntervenableConfig<br/>representations list"]
    
    subgraph "Instantiation Loop"
        RepConfig["RepresentationConfig"]
        GetKey["_get_representation_key()<br/>Generate unique key"]
        
        CheckInt{"intervention<br/>field set?"}
        UseInt["Use provided<br/>intervention instance"]
        CreateInt["Instantiate from<br/>intervention_type"]
        
        GetHook["get_module_hook()<br/>Get PyTorch module"]
        
        Store["Store in dictionaries:<br/>- self.representations[key]<br/>- self.interventions[key]<br/>- self.intervention_hooks[key]"]
    end
    
    SortKeys["Determine sorted_keys<br/>execution order"]
    CreateGroups["Build _intervention_group<br/>from group_keys"]
    
    IM["IntervenableModel<br/>Ready for forward()"]
    
    IC --> RepConfig
    RepConfig --> GetKey
    GetKey --> CheckInt
    
    CheckInt -->|Yes| UseInt
    CheckInt -->|No| CreateInt
    
    UseInt --> GetHook
    CreateInt --> GetHook
    GetHook --> Store
    
    Store --> SortKeys
    SortKeys --> CreateGroups
    CreateGroups --> IM
    
    style IC fill:#ff9999
    style IM fill:#99ff99
```

**Diagram: How IntervenableConfig initializes IntervenableModel internal structures**

### Key Structures Created

| Structure | Type | Purpose |
|-----------|------|---------|
| `self.representations` | `Dict[str, RepresentationConfig]` | Maps keys to original configs |
| `self.interventions` | `torch.nn.ModuleDict` | Maps keys to intervention instances |
| `self.intervention_hooks` | `Dict[str, Tuple]` | Maps keys to (module, hook_type) |
| `self._intervention_group` | `OrderedDict[int, List[str]]` | Maps group_key to list of intervention keys |
| `self._intervention_pointers` | `Dict[Any, Intervention]` | Maps link_key to shared intervention instances |
| `self.sorted_keys` | `List[str]` | Execution order of interventions |

**Sources:** [pyvene/models/intervenable_base.py:95-235]()

---

## Configuration Serialization

`IntervenableConfig` extends `PretrainedConfig` and supports serialization:

```python
# Save
config.save_pretrained("./config_dir/")

# Load
config = IntervenableConfig.from_pretrained("./config_dir/")
```

The `__repr__` method provides human-readable output:

```python
print(config)
# Output:
# IntervenableConfig
# {
#     "model_type": "<class 'transformers.models.gpt2.modeling_gpt2.GPT2LMHeadModel'>",
#     "representations": [
#         {
#             "layer": 0,
#             "component": "mlp_output",
#             "unit": "pos",
#             ...
#         }
#     ],
#     "intervention_types": "...",
#     "mode": "parallel",
#     ...
# }
```

**Note:** Non-serializable fields (like `source_representation` tensors) are replaced with `"PLACEHOLDER"` in the string representation.

**Sources:** [pyvene/models/configuration_intervenable_model.py:110-137]()

---

## Common Configuration Patterns

### Single Location Intervention

```python
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "intervention_type": pv.VanillaIntervention
})
```

### Multi-Layer Path Patching

```python
config = pv.IntervenableConfig([
    {"layer": 4, "component": "attention_output", "group_key": 0},
    {"layer": 5, "component": "attention_output", "group_key": 1},
    {"layer": 6, "component": "attention_output", "group_key": 1}
])
```

### Trainable Subspace Intervention

```python
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "low_rank_dimension": 4,
    "subspace_partition": [[0, 384], [384, 768]]
}, intervention_types=pv.LowRankRotatedSpaceIntervention)
```

### Shared Weight Multi-Subspace

```python
config = pv.IntervenableConfig([
    {
        "layer": 0, 
        "component": "block_output",
        "subspace_partition": [[0, 256], [256, 512]],
        "intervention_link_key": 0
    },
    {
        "layer": 0, 
        "component": "block_output",
        "subspace_partition": [[0, 256], [256, 512]],
        "intervention_link_key": 0
    }
], intervention_types=pv.LowRankRotatedSpaceIntervention)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py](), [pyvene_101.ipynb]()

---

## Configuration Best Practices

1. **Use Abstract Components When Possible**: Ensures portability across model architectures
2. **Explicit Mode**: Always specify `mode="parallel"` or `mode="serial"` for clarity
3. **Group Keys for Related Interventions**: Use `group_key` to coordinate interventions that should execute together
4. **Subspace Partitioning for Interpretability**: Partition representations into meaningful subspaces (e.g., by head)
5. **Link Keys for Parameter Efficiency**: Share learned rotations across locations when appropriate
6. **Validation**: Call `print(config)` to inspect the final configuration before instantiation

---

**Sources:** [pyvene/models/configuration_intervenable_model.py](), [pyvene/models/intervenable_base.py:50-235](), [tests/integration_tests/IntervenableBasicTestCase.py](), [pyvene_101.ipynb]()

---

# Page: Intervention Execution

# Intervention Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This page describes the execution pipeline for interventions in pyvene, covering how interventions are actually applied during model forward passes. This includes the hook system, activation caching, parallel vs serial execution modes, and the tensor manipulation pipeline that gathers, modifies, and scatters activations.

For information about configuring interventions (specifying *what* to intervene on), see [Configuration System](#2.2). For details about specific intervention types and their algorithms, see [Intervention Types](#3).

---

## Execution Overview

The intervention execution system operates through PyTorch hooks that intercept module outputs during forward passes. The core workflow involves:

1. **Hook Registration**: Hooks are attached to target modules during `IntervenableModel` initialization
2. **Activation Gathering**: During forward passes, hooks extract activations at specified locations
3. **Intervention Application**: Gathered activations are passed through intervention logic
4. **Activation Scattering**: Modified activations are written back to the computation graph

```mermaid
graph TB
    subgraph "User Input"
        Base["base input"]
        Sources["source inputs"]
        UnitLoc["unit_locations"]
        Subspaces["subspaces (optional)"]
    end
    
    subgraph "Execution Pipeline"
        Validate["Input Validation<br/>_input_validation()"]
        Broadcast["Broadcasting<br/>_broadcast_unit_locations()<br/>_broadcast_sources()"]
        Mode{"Execution Mode?"}
        Parallel["Parallel Execution<br/>_sync_forward_with_parallel_intervention()"]
        Serial["Serial Execution<br/>_async_forward_with_serial_intervention()"]
    end
    
    subgraph "Hook Operations"
        GetterHooks["Getter Hooks<br/>_intervention_getter()"]
        SetterHooks["Setter Hooks<br/>_intervention_setter()"]
    end
    
    subgraph "Tensor Operations"
        Gather["gather_neurons()"]
        DoIntervention["do_intervention()"]
        Scatter["scatter_neurons()"]
    end
    
    subgraph "Output"
        Result["IntervenableModelOutput<br/>original_outputs<br/>intervened_outputs<br/>collected_activations"]
    end
    
    Base --> Validate
    Sources --> Validate
    UnitLoc --> Validate
    Subspaces --> Validate
    
    Validate --> Broadcast
    Broadcast --> Mode
    
    Mode -->|"parallel"| Parallel
    Mode -->|"serial"| Serial
    
    Parallel --> GetterHooks
    GetterHooks --> Gather
    Gather --> SetterHooks
    SetterHooks --> DoIntervention
    DoIntervention --> Scatter
    
    Serial --> GetterHooks
    Serial --> SetterHooks
    
    Scatter --> Result
```

**Sources:** [pyvene/models/intervenable_base.py:692-693](), [pyvene/models/intervenable_base.py:414-452]()

---

## Execution Modes

The `IntervenableModel` supports two execution modes that determine how interventions are applied and how activations flow through the system.

### Parallel Mode (Default)

In parallel mode, source and base examples are processed in separate forward passes. Source activations are cached during the first pass, then retrieved and applied during the base forward pass.

```mermaid
sequenceDiagram
    participant User
    participant IM as IntervenableModel
    participant Model as Base Model
    participant Cache as Activation Cache
    
    User->>IM: forward(base, sources, unit_locations)
    
    Note over IM,Cache: Phase 1: Gather Source Activations
    loop For each source in sources
        IM->>Model: forward(source[i])
        Model->>IM: module outputs (getter hooks fire)
        IM->>IM: _gather_intervention_output()
        IM->>Cache: store in self.activations[key]
    end
    
    Note over IM,Cache: Phase 2: Apply Interventions to Base
    IM->>Model: forward(base)
    Model->>IM: module outputs (setter hooks fire)
    IM->>Cache: retrieve from self.activations[key]
    IM->>IM: _gather_intervention_output()
    IM->>IM: do_intervention()
    IM->>IM: _scatter_intervention_output()
    Model->>IM: modified outputs continue
    
    IM->>User: IntervenableModelOutput
```

**Key characteristics:**
- Source activations are fully cached before base forward pass
- Each intervention group is executed sequentially
- Memory overhead proportional to number of cached activations
- Suitable for most use cases including activation interchange

**Sources:** [pyvene/models/intervenable_base.py:913-1014](), Diagram 3 from high-level overview

### Serial Mode

In serial mode, interventions are chained sequentially within a single forward pass. The output of one intervention becomes the input to the next.

```mermaid
sequenceDiagram
    participant User
    participant IM as IntervenableModel
    participant Model as Base Model
    
    User->>IM: forward(base, sources, unit_locations)
    
    IM->>Model: forward(source[0])
    Note over Model: Intervention 1 fires
    Model->>IM: modified output[0]
    
    IM->>Model: forward(modified_output[0])
    Note over Model: Intervention 2 fires
    Model->>IM: modified output[1]
    
    IM->>Model: forward(modified_output[1])
    Note over Model: Intervention 3 fires
    Model->>IM: final output
    
    IM->>User: IntervenableModelOutput
```

**Key characteristics:**
- Interventions are applied during a single chained forward pass
- Lower memory overhead (no activation caching)
- Suitable for causal path analysis and chained modifications
- Each intervention sees the cumulative effect of previous interventions

**Sources:** [pyvene/models/intervenable_base.py:1016-1125]()

### Mode Selection

The execution mode is specified in `IntervenableConfig`:

```python
config = IntervenableConfig(
    representations=[...],
    mode="parallel"  # or "serial"
)
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:24-36](), [pyvene/models/intervenable_base.py:58]()

---

## Hook System

The hook system is the core mechanism for intercepting and modifying activations. pyvene uses PyTorch's `register_forward_hook` and `register_forward_pre_hook` to inject intervention logic non-invasively.

### Hook Registration

During `IntervenableModel` initialization, hooks are registered on target modules based on the configuration:

```mermaid
graph LR
    subgraph "Initialization"
        Config["IntervenableConfig<br/>representations"]
        GetHook["get_module_hook()<br/>modeling_utils.py:147"]
        Module["Target nn.Module"]
    end
    
    subgraph "Hook Storage"
        HookDict["self.intervention_hooks<br/>{key: (module_hook, hook_type)}"]
        StateDict["self._intervention_state<br/>{key: InterventionState}"]
    end
    
    Config --> GetHook
    GetHook -->|"resolve component<br/>to module path"| Module
    Module -->|"store reference"| HookDict
    GetHook --> StateDict
```

The `get_module_hook` function resolves abstract component names (e.g., `"mlp_output"`) to actual module paths using `type_to_module_mapping`:

- **Input Hook** (`CONST_INPUT_HOOK`): Intercepts input to a module
- **Output Hook** (`CONST_OUTPUT_HOOK`): Intercepts output from a module

**Sources:** [pyvene/models/intervenable_base.py:167-175](), [pyvene/models/modeling_utils.py:147-182]()

### Getter Hooks

Getter hooks capture activations from source examples and cache them for later use:

```mermaid
graph TB
    subgraph "Getter Hook Execution"
        Fire["Hook Fires<br/>(during source forward)"]
        Extract["Extract Module Output"]
        Subcomp["output_to_subcomponent()<br/>Extract relevant component"]
        Gather["gather_neurons()<br/>Select by unit_locations"]
        Cache["Store in self.activations[key]"]
    end
    
    Fire --> Extract
    Extract --> Subcomp
    Subcomp --> Gather
    Gather --> Cache
    
    subgraph "State Management"
        IncrementGetter["Increment Getter Version<br/>_intervention_state[key].inc_getter_version()"]
    end
    
    Cache --> IncrementGetter
```

The getter hook implementation extracts the relevant output, applies component extraction if needed (e.g., extracting value vectors from QKV), and gathers the specified units:

**Sources:** [pyvene/models/intervenable_base.py:1316-1394](), [pyvene/models/intervenable_base.py:454-507]()

### Setter Hooks

Setter hooks retrieve cached activations and apply interventions to the base example:

```mermaid
graph TB
    subgraph "Setter Hook Execution"
        Fire["Hook Fires<br/>(during base forward)"]
        ExtractBase["Extract Module Output<br/>(base activations)"]
        RetrieveSource["Retrieve from self.activations[key]<br/>(source activations)"]
        GatherBase["gather_neurons()<br/>Select base units"]
        DoIntv["do_intervention()<br/>Apply intervention logic"]
        Scatter["scatter_neurons()<br/>Write back to output"]
        HotCache["Update self.hot_activations<br/>(for linked interventions)"]
    end
    
    Fire --> ExtractBase
    Fire --> RetrieveSource
    ExtractBase --> GatherBase
    RetrieveSource --> DoIntv
    GatherBase --> DoIntv
    DoIntv --> Scatter
    DoIntv --> HotCache
    
    subgraph "State Management"
        IncrementSetter["Increment Setter Version<br/>_intervention_state[key].inc_setter_version()"]
    end
    
    Scatter --> IncrementSetter
```

**Sources:** [pyvene/models/intervenable_base.py:1396-1553](), [pyvene/models/intervenable_base.py:509-552]()

---

## Activation Caching System

The caching system manages activation storage and retrieval across forward passes.

### Cache Data Structures

| Cache | Purpose | Type | Lifecycle |
|-------|---------|------|-----------|
| `self.activations` | Stores source activations from getter hooks | `Dict[str, torch.Tensor]` | Cleared after each forward pass |
| `self.hot_activations` | Stores activations for linked interventions | `Dict[str, torch.Tensor]` | Cleared after each forward pass |
| `self._intervention_state` | Tracks hook call counts and versions | `Dict[str, InterventionState]` | Persistent across forward passes |
| `self._batched_setter_activation_select` | Batch-specific activation selection | `Dict[str, List[int]]` | Cleared after each forward pass |

**Sources:** [pyvene/models/intervenable_base.py:237-250]()

### Activation Cache Flow (Parallel Mode)

```mermaid
graph TB
    subgraph "Source Forward Pass"
        SourceInput["Source Example"]
        GetterHook1["Getter Hook Fires"]
        CacheWrite["self.activations[key] = selected_output"]
    end
    
    subgraph "Base Forward Pass"
        BaseInput["Base Example"]
        SetterHook1["Setter Hook Fires"]
        CacheRead["cached_acts = self.activations[key]"]
        Intervene["Apply Intervention"]
        WriteBack["Scatter back to model"]
    end
    
    subgraph "Cleanup"
        Clear["_cleanup_states()<br/>Clear all caches"]
    end
    
    SourceInput --> GetterHook1
    GetterHook1 --> CacheWrite
    
    BaseInput --> SetterHook1
    CacheRead --> Intervene
    SetterHook1 --> CacheRead
    Intervene --> WriteBack
    
    WriteBack --> Clear
```

**Sources:** [pyvene/models/intervenable_base.py:1330-1362](), [pyvene/models/intervenable_base.py:1432-1490]()

### Hot Activations for Linked Interventions

When multiple interventions share parameters through intervention linking (see [Intervention Linking](#3.3)), the first intervention writes to `hot_activations` and subsequent linked interventions read from it:

```mermaid
graph LR
    subgraph "Intervention 1 (Writer)"
        Int1["Apply Intervention"]
        WriteHot["self.hot_activations[link_key] = output.clone()"]
    end
    
    subgraph "Intervention 2 (Reader)"
        CheckLink{"key in<br/>_intervention_reverse_link?"}
        ReadHot["Read from hot_activations[link_key]"]
        Int2["Apply Intervention"]
    end
    
    Int1 --> WriteHot
    WriteHot --> CheckLink
    CheckLink -->|"Yes (linked)"| ReadHot
    CheckLink -->|"No"| Int2
    ReadHot --> Int2
```

**Sources:** [pyvene/models/intervenable_base.py:462-474](), [pyvene/models/intervenable_base.py:1497-1500]()

### Cache Cleanup

After each forward pass, caches are cleared to prevent memory leaks:

```python
def _cleanup_states(self, skip_activation_gc=False):
    """Clean up all old in memo states of interventions"""
    self._is_generation = False
    if not skip_activation_gc:
        self.activations.clear()
        self.hot_activations.clear()
        self._batched_setter_activation_select.clear()
```

**Sources:** [pyvene/models/intervenable_base.py:1252-1263]()

---

## Tensor Manipulation Pipeline

The tensor manipulation pipeline is responsible for precisely selecting, modifying, and reinserting activations.

### Pipeline Overview

```mermaid
graph TB
    subgraph "Input"
        RawOutput["Raw Module Output<br/>(Tuple or Tensor)"]
        UnitLocs["Unit Locations<br/>[[pos_indices]]"]
        Subspaces["Subspaces<br/>[dim_indices] (optional)"]
    end
    
    subgraph "Preprocessing"
        SubComp["output_to_subcomponent()<br/>Extract component<br/>(e.g., Value from QKV)"]
        Gather["gather_neurons()<br/>Select specified units"]
    end
    
    subgraph "Intervention"
        Flatten["Flatten tensor dimensions<br/>bsd_to_b_sd() or bhsd_to_bs_hd()"]
        DoIntv["intervention.forward()<br/>base, source, subspaces"]
        Unflatten["Restore tensor dimensions<br/>b_sd_to_bsd() or bs_hd_to_bhsd()"]
    end
    
    subgraph "Postprocessing"
        Scatter["scatter_neurons()<br/>Insert modified activations"]
        ModOutput["Modified Module Output<br/>(same shape as input)"]
    end
    
    RawOutput --> SubComp
    SubComp --> Gather
    UnitLocs --> Gather
    
    Gather --> Flatten
    Flatten --> DoIntv
    Subspaces --> DoIntv
    DoIntv --> Unflatten
    
    Unflatten --> Scatter
    UnitLocs --> Scatter
    Scatter --> ModOutput
```

**Sources:** [pyvene/models/intervenable_base.py:454-507](), [pyvene/models/intervenable_base.py:509-552](), [pyvene/models/modeling_utils.py:448-511]()

### Gathering Neurons

The `gather_neurons` function selects specific activations based on unit type and locations:

**Unit Types:**
- `"pos"`: Position in sequence (token-level)
- `"h"`: Attention head
- `"h.pos"`: Head and position combination
- `"t"`: Timestep (for recurrent models)

**Gathering Logic:**

```mermaid
graph TB
    Input["Input Tensor<br/>shape varies by unit type"]
    CheckUnit{"Unit Type?"}
    
    PosPath["Unit = 'pos'<br/>tensor shape: (B, S, D)"]
    HeadPath["Unit = 'h'<br/>tensor shape: (B, S, D)"]
    HeadPosPath["Unit = 'h.pos'<br/>tensor shape: (B, H, S, D)"]
    
    GatherPos["torch.gather on dim 1<br/>select positions"]
    GatherHead["torch.gather on dim 1<br/>select heads"]
    GatherHeadPos["1. Gather heads (dim 1)<br/>2. Reshape to (B, S, H*D)<br/>3. Gather positions (dim 1)<br/>4. Reshape to (B, H, S, D)"]
    
    Output["Output Tensor<br/>selected activations"]
    
    Input --> CheckUnit
    CheckUnit --> PosPath
    CheckUnit --> HeadPath
    CheckUnit --> HeadPosPath
    
    PosPath --> GatherPos
    HeadPath --> GatherHead
    HeadPosPath --> GatherHeadPos
    
    GatherPos --> Output
    GatherHead --> Output
    GatherHeadPos --> Output
```

**Example - Position-based gathering:**

```python
# Input: (batch=2, seq_len=5, hidden=768)
# unit_locations: [[1, 2, 3]]  (gather positions 1, 2, 3)
# Output: (batch=2, num_units=3, hidden=768)

tensor_output = torch.gather(
    tensor_input,
    1,  # dim to gather on
    unit_locations.reshape(*unit_locations.shape, *(1,) * (len(tensor_input.shape) - 2))
        .expand(-1, -1, *tensor_input.shape[2:])
)
```

**Sources:** [pyvene/models/modeling_utils.py:262-321]()

### Applying Interventions

The `do_intervention` function applies the intervention logic to gathered activations:

```mermaid
graph TB
    BaseRep["Base Representation<br/>(gathered)"]
    SourceRep["Source Representation<br/>(gathered/cached)"]
    Subspaces["Subspaces<br/>(optional)"]
    
    CheckShape{"Original<br/>Shape?"}
    
    Flatten2D["Keep as 2D<br/>(B, D)"]
    Flatten3D["Flatten to (B, S*D)"]
    Flatten4D["Flatten to (B, S, H*D)"]
    
    IntervForward["intervention.forward(<br/>base, source, subspaces)"]
    
    Unflatten2D["Keep as 2D"]
    Unflatten3D["Reshape to (B, S, D)"]
    Unflatten4D["Reshape to (B, H, S, D)"]
    
    Output["Intervened Representation"]
    
    BaseRep --> CheckShape
    SourceRep --> IntervForward
    Subspaces --> IntervForward
    
    CheckShape -->|"2D or LocalistRep"| Flatten2D
    CheckShape -->|"3D"| Flatten3D
    CheckShape -->|"4D"| Flatten4D
    
    Flatten2D --> IntervForward
    Flatten3D --> IntervForward
    Flatten4D --> IntervForward
    
    IntervForward --> Unflatten2D
    IntervForward --> Unflatten3D
    IntervForward --> Unflatten4D
    
    Unflatten2D --> Output
    Unflatten3D --> Output
    Unflatten4D --> Output
```

**Sources:** [pyvene/models/modeling_utils.py:448-511]()

### Scattering Neurons

The `scatter_neurons` function writes modified activations back to the original tensor:

```mermaid
graph TB
    OrigTensor["Original Tensor<br/>(full module output)"]
    ReplTensor["Replacement Tensor<br/>(intervened activations)"]
    Component["Component Type<br/>(e.g., head_value_output)"]
    UnitType["Unit Type<br/>(pos, h, h.pos)"]
    UnitLocs["Unit Locations"]
    
    MetaComp["Generate Meta Component<br/>to get start/end indices"]
    CheckUnit{"Unit Type?"}
    
    PosScatter["Scatter by Position<br/>tensor[batch_idx, positions, start:end] = replacement"]
    HeadScatter["Scatter by Head<br/>1. Reshape to (B, S, -1, H, D)<br/>2. Permute to (B, H, -1, S, D)<br/>3. Advanced indexing to replace<br/>4. Permute and reshape back"]
    HeadPosScatter["Scatter by Head+Pos<br/>Loop over units<br/>tensor[batch_idx, head, slice_idx, pos] = replacement"]
    
    ModTensor["Modified Tensor<br/>(in-place modification)"]
    
    OrigTensor --> MetaComp
    Component --> MetaComp
    MetaComp --> CheckUnit
    
    ReplTensor --> PosScatter
    ReplTensor --> HeadScatter
    ReplTensor --> HeadPosScatter
    
    CheckUnit -->|"pos"| PosScatter
    CheckUnit -->|"h"| HeadScatter
    CheckUnit -->|"h.pos"| HeadPosScatter
    
    UnitLocs --> PosScatter
    UnitLocs --> HeadScatter
    UnitLocs --> HeadPosScatter
    
    PosScatter --> ModTensor
    HeadScatter --> ModTensor
    HeadPosScatter --> ModTensor
```

**Key features:**
- **In-place modification**: Scattering modifies the original tensor directly
- **Subcomponent handling**: For QKV components, scattering correctly targets only the relevant slice (e.g., only V)
- **Broadcasting**: When replacement tensor is smaller than target, it's broadcast across batch dimension

**Sources:** [pyvene/models/modeling_utils.py:324-445]()

---

## Unit Locations and Subspaces

Unit locations and subspaces provide fine-grained control over which activations are modified.

### Unit Location Specification

Unit locations specify *where* in the tensor to intervene:

| Format | Description | Example |
|--------|-------------|---------|
| Integer | Single position (broadcast across batch) | `3` → position 3 for all examples |
| List of ints | Multiple positions (broadcast across batch) | `[1, 2, 3]` → positions 1, 2, 3 |
| Nested lists | Per-example positions | `[[[1, 2]], [[2, 3]]]` → different positions per batch |
| Tuple | Source and base positions (parallel mode) | `([[[3]]], [[[4]]])` → source pos 3 to base pos 4 |

**Broadcasting behavior:**

```mermaid
graph TB
    Input["User Input<br/>unit_locations"]
    Check{"Input Type?"}
    
    Int["Integer<br/>e.g., 3"]
    List1D["1D List<br/>e.g., [1,2,3]"]
    List3D["3D List<br/>e.g., [[[1,2]]]"]
    
    BroadInt["Broadcast to<br/>[[[3]]*B]*N"]
    BroadList["Broadcast to<br/>[[list]*B]*N"]
    KeepList["Keep as-is"]
    
    Output["Broadcasted<br/>unit_locations<br/>{sources->base: (src_locs, base_locs)}"]
    
    Input --> Check
    Check --> Int
    Check --> List1D
    Check --> List3D
    
    Int --> BroadInt
    List1D --> BroadList
    List3D --> KeepList
    
    BroadInt --> Output
    BroadList --> Output
    KeepList --> Output
```

**Sources:** [pyvene/models/intervenable_base.py:554-639]()

### Subspace Selection

Subspaces specify *which dimensions* to intervene on:

```python
# Intervene on dimensions 10, 11, 12 only
pv_gpt2(
    base=base_input,
    sources=source_input,
    unit_locations={"sources->base": 3},
    subspaces=[10, 11, 12]  # dimension indices
)
```

**Subspace Partitioning:**

Subspaces can be partitioned into continuous or discrete chunks for multi-subspace interventions:

```python
config = IntervenableConfig([
    {
        "layer": 0,
        "component": "block_output",
        "subspace_partition": [
            [0, 128],      # First 128 dimensions
            [128, 256],    # Next 128 dimensions
            [256, 384]     # Next 128 dimensions
        ]
    }
])
```

During intervention, you reference subspaces by partition index:

```python
# Intervene on partition 0 (dimensions 0-128)
pv_gpt2(
    base=base_input,
    sources=source_input,
    unit_locations={"sources->base": 3},
    subspaces=[0]  # partition index, not dimension index
)
```

**Sources:** [pyvene/models/interventions.py:35-47](), [pyvene/models/intervenable_base.py:675-690]()

---

## Special Cases

### Generation Mode

When using `model.generate()`, interventions must handle dynamically growing sequences. The system tracks whether it's intervening on prompt tokens only, generated tokens only, or both.

```mermaid
graph TB
    GenCall["generate() called"]
    SetFlag["self._is_generation = True<br/>self._intervene_on_prompt = config"]
    
    PromptPhase["Prompt Processing<br/>(initial tokens)"]
    CheckPrompt{"Intervene on<br/>prompt?"}
    IntPrompt["Apply intervention<br/>using unit_locations"]
    SkipPrompt["Skip intervention"]
    
    GenPhase["Token Generation Loop<br/>(autoregressively)"]
    CheckGen{"Intervene on<br/>generated?"}
    IntGen["Apply intervention<br/>at each step"]
    SkipGen["Skip intervention"]
    
    Cleanup["Clear _is_generation flag"]
    
    GenCall --> SetFlag
    SetFlag --> PromptPhase
    
    PromptPhase --> CheckPrompt
    CheckPrompt -->|"Yes"| IntPrompt
    CheckPrompt -->|"No"| SkipPrompt
    
    IntPrompt --> GenPhase
    SkipPrompt --> GenPhase
    
    GenPhase --> CheckGen
    CheckGen -->|"Yes"| IntGen
    CheckGen -->|"No"| SkipGen
    
    IntGen --> Cleanup
    SkipGen --> Cleanup
```

Generation-specific state tracking:
- `self._is_generation`: Boolean flag indicating generation mode
- `self._intervene_on_prompt`: Which interventions apply to prompt vs generation
- `self._key_getter_call_counter` / `self._key_setter_call_counter`: Track how many times hooks fire

**Sources:** [pyvene/models/intervenable_base.py:103-107](), [pyvene/models/intervenable_base.py:1702-1895]()

### Stateful Models (RNN, GRU, LSTM)

Stateful models require special handling because activations include hidden states that must be reconciled across forward passes.

**State Reconciliation:**

For stateful models, cached activations are tuples `(output, hidden_state)` rather than simple tensors. The `_reconcile_stateful_cached_activations` function ensures hidden states are properly matched:

```mermaid
graph TB
    CachedAct["Cached Activation<br/>(output, hidden_state)"]
    InterveningAct["Intervening Activation<br/>(output, hidden_state)"]
    
    CheckStateless{"Model<br/>Stateless?"}
    ReturnDirect["Return cached_act"]
    
    CheckShape{"Hidden state<br/>shape matches?"}
    ExtractOutput["Extract output only<br/>discard hidden state"]
    ConcatHidden["Concatenate<br/>cached + intervening<br/>hidden states"]
    
    Result["Reconciled Activation"]
    
    CachedAct --> CheckStateless
    InterveningAct --> CheckStateless
    
    CheckStateless -->|"Yes"| ReturnDirect
    CheckStateless -->|"No"| CheckShape
    
    CheckShape -->|"Matches"| ExtractOutput
    CheckShape -->|"Different"| ConcatHidden
    
    ExtractOutput --> Result
    ConcatHidden --> Result
    ReturnDirect --> Result
```

**Sources:** [pyvene/models/intervenable_base.py:1265-1314]()

---

## Error Handling and Validation

The execution system includes comprehensive input validation:

**Validation Checks:**

1. **Unit location validation**: Ensures correct keys (`"sources->base"` for parallel, no `"sources->base"` for serial)
2. **Source length validation**: Number of sources must match number of intervention groups
3. **Stateful model validation**: Activations for stateful models must include hidden states
4. **Fast path validation**: Certain optimizations require uniform unit locations across batch

```python
def _input_validation(self, base, sources, unit_locations, 
                      activations_sources, subspaces):
    """Fail fast input validation"""
    if self.mode == "parallel" and unit_locations is not None:
        assert "sources->base" in unit_locations or "base" in unit_locations
    elif activations_sources is None and unit_locations is not None and self.mode == "serial":
        assert "sources->base" not in unit_locations
    
    # sources may contain None, but length should match
    if sources is not None and not (len(sources) == 1 and sources[0] == None):
        if len(sources) != len(self._intervention_group):
            raise ValueError(
                f"Source length {len(sources)} is not "
                f"equal to intervention length {len(self._intervention_group)}."
            )
    # ... additional checks
```

**Sources:** [pyvene/models/intervenable_base.py:414-452]()

---

## Performance Considerations

### Fast Path Optimization

When unit locations are uniform across a batch, the system can use an optimized "fast path":

```python
# Fast path enabled when:
# - All examples in batch have same unit locations
# - unit_locations format is simple (single int or list)

self.use_fast = True  # Enables optimizations in gather/scatter

# Benefits:
# - Single indexing operation instead of per-example loop
# - Reduced memory allocations
# - Faster tensor operations
```

**Sources:** [pyvene/models/intervenable_base.py:62-77](), [pyvene/models/modeling_utils.py:391-400]()

### Memory Management

**Activation garbage collection:**
- Caches are cleared after each forward pass via `_cleanup_states()`
- Option to skip cleanup with `skip_activation_gc=True` for debugging

**Hook cleanup:**
- Hooks persist across forward passes
- Must be explicitly removed to free model: `remove_forward_hooks(model)`

**Sources:** [pyvene/models/intervenable_base.py:1252-1263](), [pyvene/models/modeling_utils.py:77-96]()

---

## Summary

The intervention execution system provides a flexible, efficient mechanism for modifying neural network activations through:

- **Hook-based interception**: Non-invasive injection of intervention logic
- **Dual execution modes**: Parallel (cached) and serial (chained) intervention patterns
- **Precise tensor manipulation**: Gather-intervene-scatter pipeline with unit and subspace support
- **Comprehensive caching**: Activation storage and retrieval with state management
- **Special case handling**: Support for generation, stateful models, and linked interventions

The system balances flexibility (supporting diverse intervention types) with performance (fast paths, efficient caching) while maintaining a clean separation between configuration, execution, and intervention logic.

**Sources:** [pyvene/models/intervenable_base.py](), [pyvene/models/modeling_utils.py](), [pyvene/models/interventions.py]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyvene/models/basic_utils.py](pyvene/models/basic_utils.py)
- [pyvene/models/intervention_utils.py](pyvene/models/intervention_utils.py)
- [tests/unit_tests/IntervenableConfigUnitTestCase.py](tests/unit_tests/IntervenableConfigUnitTestCase.py)
- [tests/unit_tests/InterventionUtilsTestCase.py](tests/unit_tests/InterventionUtilsTestCase.py)
- [tutorials/basic_tutorials/Intervention_Training.ipynb](tutorials/basic_tutorials/Intervention_Training.ipynb)

</details>



This page documents the utility functions and helper classes that support pyvene's intervention system. These utilities handle tensor manipulation, activation caching, subspace operations, token formatting, and mathematical operations required for interventions. For information about the core intervention execution flow, see [Intervention Execution](#2.3). For details on intervention types themselves, see [Intervention Types](#3).

## Overview of Utility Modules

pyvene's utility functions are organized across three primary modules:

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `modeling_utils.py` | Tensor manipulation and hook management | `gather_neurons`, `scatter_neurons`, `output_to_subcomponent` |
| `intervention_utils.py` | Intervention state tracking and core swap logic | `InterventionState`, `_do_intervention_by_swap`, broadcasting |
| `basic_utils.py` | Token formatting, embeddings, mathematical operations | `embed_to_distrib`, `format_token`, `sigmoid_boundary` |

These utilities work together to enable precise, surgical modifications to model activations while maintaining computational efficiency across batched operations.

**Sources**: [pyvene/models/basic_utils.py:1-173](), [pyvene/models/intervention_utils.py:1-190](), High-Level System Architecture Diagrams (Diagram 5)

## Tensor Manipulation Pipeline

The tensor manipulation pipeline handles the extraction, modification, and reinsertion of activations during interventions. This process involves three key stages executed within PyTorch hooks.

```mermaid
graph TB
    subgraph "Input"
        ModuleOutput["Module Output<br/>(Tuple or Tensor)"]
        UnitLocs["unit_locations<br/>[[3], [4]]"]
        Subspaces["subspaces<br/>[[0, 128]]"]
    end
    
    subgraph "Preprocessing Stage"
        SubComp["output_to_subcomponent()<br/>Extract Q/K/V from QKV"]
        Gather["gather_neurons()<br/>Select by unit_locations"]
    end
    
    subgraph "Intervention Stage"
        DoIntervene["Intervention.forward()<br/>Apply transformation"]
        Cache["Activation Cache<br/>hot_activations"]
    end
    
    subgraph "Postprocessing Stage"
        Scatter["scatter_neurons()<br/>Insert back at locations"]
        Modified["Modified Output<br/>(Same shape as input)"]
    end
    
    ModuleOutput --> SubComp
    SubComp --> Gather
    UnitLocs --> Gather
    
    Gather --> DoIntervene
    Subspaces --> DoIntervene
    Cache --> DoIntervene
    
    DoIntervene --> Scatter
    UnitLocs --> Scatter
    Scatter --> Modified
    
    style Gather fill:#e8e8e8
    style Scatter fill:#e8e8e8
    style DoIntervene fill:#d0d0d0
```

**Sources**: High-Level System Architecture Diagrams (Diagram 5), [pyvene/models/modeling_utils.py]() (referenced but not provided), [tests/unit_tests/InterventionUtilsTestCase.py:1-481]()

### gather_neurons

The `gather_neurons` function extracts specific neurons, positions, or heads from activations based on `unit_locations`. It supports complex multi-dimensional indexing patterns.

**Typical usage patterns**:
- Position-based: Extract activations at specific token positions
- Head-based: Select specific attention heads
- Combined: Extract specific heads at specific positions (h.pos)

The function handles batched operations and supports flexible indexing schemes through the `unit` parameter ("pos", "h", "h.pos").

**Sources**: High-Level System Architecture Diagrams (Diagram 5), Inference from test cases in [tests/unit_tests/IntervenableConfigUnitTestCase.py:1-71]()

### scatter_neurons

The `scatter_neurons` function performs the inverse operation of `gather_neurons`, inserting intervened activations back into the original tensor at specified locations. It handles broadcasting when the intervention size differs from the target size.

**Key capabilities**:
- Preserves original tensor shape
- Broadcasts single interventions across multiple locations
- Supports batched scatter operations with varying locations per example

**Sources**: High-Level System Architecture Diagrams (Diagram 5)

### Broadcasting Functions

Two broadcasting strategies are provided for automatic shape alignment:

```mermaid
graph LR
    subgraph "broadcast_tensor_v1"
        Input1["source: [embed_dim]"]
        Reshape1["Reshape to [1, 1, ..., embed_dim]"]
        Expand1["Expand to target_shape"]
        Input1 --> Reshape1 --> Expand1
    end
    
    subgraph "broadcast_tensor_v2"
        Input2["source: [batch, embed_dim]"]
        Expand2["Expand first n-1 dims<br/>Keep last dim unchanged"]
        Output2["broadcasted: target_shape"]
        Input2 --> Expand2 --> Output2
    end
```

`broadcast_tensor_v1` reshapes the input to be compatible with any target shape by adding singleton dimensions, then broadcasts. `broadcast_tensor_v2` assumes the input already has the correct last dimension and only broadcasts the leading dimensions.

**Sources**: [pyvene/models/intervention_utils.py:40-64]()

## Intervention State Management

The `InterventionState` class tracks the execution state of interventions during forward passes, maintaining version counters for getter and setter hooks.

```mermaid
stateDiagram-v2
    [*] --> Initialized: InterventionState(key)
    Initialized --> GetterCalled: inc_getter_version()
    GetterCalled --> SetterCalled: inc_setter_version()
    SetterCalled --> GetterCalled: Next forward pass
    SetterCalled --> Reset: reset()
    Reset --> Initialized
    
    note right of GetterCalled
        getter_version tracks how many
        times source activations cached
    end note
    
    note right of SetterCalled
        setter_version tracks how many
        times base modified with cache
    end note
```

Each intervention maintains its own `InterventionState` instance to coordinate between getter hooks (which cache source activations) and setter hooks (which apply interventions to base activations).

**Key methods**:
- `inc_getter_version()`: Increment when caching source activations
- `inc_setter_version()`: Increment when applying cached interventions
- `getter_version()` / `setter_version()`: Query current state
- `reset()`: Reset counters between examples

**Sources**: [pyvene/models/intervention_utils.py:4-38]()

## Subspace Operations and Core Swap Logic

The `_do_intervention_by_swap` function implements the core logic for all swap-based interventions, with sophisticated support for subspace targeting and fast-path optimizations.

### Function Signature and Modes

```python
_do_intervention_by_swap(
    base,                    # Base activations to modify
    source,                  # Source activations (or None for collect)
    mode="interchange",      # "interchange", "add", "subtract", "collect"
    interchange_dim=None,    # If set, intervene on first N dims
    subspaces=None,          # Which subspace indices to target
    subspace_partition=None, # How dimensions are partitioned
    use_fast=False          # Enable fast path optimization
)
```

**Supported modes**:
- `"interchange"`: Replace base with source: `base[idx] = source[idx]`
- `"add"`: Add source to base: `base[idx] += source[idx]`
- `"subtract"`: Subtract source from base: `base[idx] -= source[idx]`
- `"collect"`: Extract activations without modification (returns without side-effect)

**Sources**: [pyvene/models/intervention_utils.py:90-189]()

### Subspace Targeting Logic

```mermaid
graph TB
    Start["_do_intervention_by_swap()"]
    CheckSubspace{"subspaces<br/>is None?"}
    UseInterchange["Use interchange_dim<br/>base[..., :N]"]
    CheckFast{"use_fast or<br/>_can_use_fast()?"}
    FastPath["Fast Path:<br/>All rows same subspace<br/>Single indexing operation"]
    CheckTensorify{"_can_cast_tensor<br/>(subspaces)?"}
    VectorizedPath["Vectorized Path:<br/>Create sel_subspace_indices<br/>Batch indexing"]
    LoopPath["Loop Path:<br/>Iterate per example<br/>Individual indexing"]
    
    Start --> CheckSubspace
    CheckSubspace -->|Yes| UseInterchange
    CheckSubspace -->|No| CheckFast
    CheckFast -->|Yes| FastPath
    CheckFast -->|No| CheckTensorify
    CheckTensorify -->|Yes| VectorizedPath
    CheckTensorify -->|No| LoopPath
    
    style FastPath fill:#e8e8e8
    style VectorizedPath fill:#e8e8e8
    style LoopPath fill:#d0d0d0
```

The function employs three optimization paths:

1. **Fast Path**: When all examples target the same subspace (detected by `_can_use_fast()`), uses single indexing operation
2. **Vectorized Path**: When subspaces can be converted to tensor form, uses batched indexing with `pad_idx`
3. **Loop Path**: Falls back to per-example iteration for complex subspace patterns

**Sources**: [pyvene/models/intervention_utils.py:90-189](), [tests/unit_tests/InterventionUtilsTestCase.py:310-331]()

### Subspace Partition Support

When `subspace_partition` is provided, the function translates abstract subspace indices to concrete dimension ranges:

```python
# Example: subspace_partition=[[0, 2], [2, 4], [4, 6]]
# subspaces=[1, 0] means: use dims [2,4] then [0,2]
sel_subspace_indices = []
for subspace in subspaces[example_i]:
    sel_subspace_indices.extend(
        subspace_partition[subspace]
    )
# Result: [2, 3, 0, 1]
```

This enables interventions to target learned subspace partitions without knowing the exact dimensions upfront.

**Sources**: [pyvene/models/intervention_utils.py:125-147](), [tests/unit_tests/InterventionUtilsTestCase.py:247-267]()

### Test Examples

The test suite demonstrates various usage patterns:

**Basic vanilla intervention** (first 2 dims):
```python
intervention = VanillaIntervention(embed_dim=2)
base = torch.arange(36).view(2, 3, 6)
source = torch.arange(36, 72).view(2, 3, 6)
output = intervention(base, source)
# output[..., :2] comes from source
```

**Subspace targeting**:
```python
intervention = VanillaIntervention()
output = intervention(base, source, subspaces=[[1, 0], [0, 1], [1, 2]])
# First example: dims [1, 0], second: dims [0, 1], third: dims [1, 2]
```

**Partition + subspaces**:
```python
intervention = VanillaIntervention(
    subspace_partition=[[0, 2], [2, 4], [4, 6]]
)
output = intervention(base, source, subspaces=[[1, 0], [0, 1], [1, 2]])
# Translates subspace indices to dimension ranges
```

**Sources**: [tests/unit_tests/InterventionUtilsTestCase.py:194-308]()

## Token and Embedding Utilities

These utilities facilitate analysis and visualization of model outputs by converting between embeddings and vocabulary distributions.

### embed_to_distrib

Converts embedding vectors to probability distributions over the vocabulary by multiplying with the model's token embedding matrix:

```python
vocab = torch.matmul(embed, model.wte.weight.t())  # Project to vocab space
distribution = log_softmax(vocab) if log else softmax(vocab)
```

**Parameters**:
- `model`: The PyTorch model (must have `.wte.weight` for GPT-2)
- `embed`: Embedding tensor to convert
- `log`: Return log probabilities if True
- `logits`: Return raw logits without softmax if True

**Supported architectures**: Currently GPT-2 family (identified by "gpt2" in `model.config.architectures[0]`)

**Sources**: [pyvene/models/basic_utils.py:44-54](), [tutorials/basic_tutorials/Intervention_Training.ipynb:822]()

### format_token and top_vals

`format_token` prepares tokens for human-readable display by replacing spaces with underscores and newlines with escaped sequences:

```python
formatted = tokenizer.decode(tok).replace(" ", "_").replace("\n", "\\n")
```

`top_vals` uses this formatting to pretty-print the top-k predictions from a distribution:

```python
top_vals(tokenizer, distribution, n=10)
# Output:
# the_                 0.245
# is_                  0.183
# and_                 0.142
# ...
```

With `return_results=True`, returns a list of `(token, probability)` tuples instead of printing.

**Sources**: [pyvene/models/basic_utils.py:114-129](), [tutorials/basic_tutorials/Intervention_Training.ipynb:822]()

## Mathematical Utilities

Utility functions for mathematical operations commonly used in trainable interventions.

### Sigmoid Boundary Functions

Two variants for generating differentiable boundary masks:

**`sigmoid_boundary`**: Standard sigmoid product for bounded regions:
```python
mask = sigmoid((x - boundary_x) / temp) * sigmoid((boundary_y - x) / temp)
```
Creates smooth boundaries between `boundary_x` and `boundary_y` with temperature controlling steepness.

**`harmonic_sigmoid_boundary`**: Harmonic variant with different behavior in three regions:
- Below `boundary_x`: Standard sigmoid
- Above `boundary_y`: Standard sigmoid  
- Between boundaries: Harmonic mean of distances to boundaries

Used in `BoundlessRotatedSpaceIntervention` to learn sparse subspace selection boundaries.

**Sources**: [pyvene/models/basic_utils.py:64-88](), [tests/unit_tests/InterventionUtilsTestCase.py:354-396]()

### Permutation Matrix Utilities

**`random_permutation_matrix(n)`**: Generates random n×n permutation matrices:
```python
p = torch.eye(n)
perm = torch.randperm(n)
p = p[perm]  # Reorder rows randomly
```

**`closeness_to_permutation_loss(rotation)`**: Measures how close a matrix is to being a permutation matrix using three criteria:
```python
row_sum_diff = abs(rotation.sum(dim=1) - 1.0).mean()  # Rows should sum to 1
col_sum_diff = abs(rotation.sum(dim=0) - 1.0).mean()  # Cols should sum to 1
entry_diff = (rotation * (1 - rotation)).mean()       # Entries should be 0 or 1
loss = 0.5 * (row_sum_diff + col_sum_diff) + entry_diff
```

Useful for regularizing learned rotation matrices toward interpretable permutations.

**Sources**: [pyvene/models/basic_utils.py:96-111]()

## General Helper Functions

Miscellaneous utilities for common operations throughout the library.

### Batch and Shape Utilities

**`get_batch_size(model_input)`**: Extracts batch size from either tensor or dictionary inputs:
```python
if isinstance(model_input, torch.Tensor):
    batch_size = model_input.shape[0]
else:
    for _, v in model_input.items():
        batch_size = v.shape[0]
        break
```

**`get_list_depth(lst)`**: Recursively determines maximum nesting depth of lists:
```python
if isinstance(lst, list):
    return 1 + max((get_list_depth(item) for item in lst), default=0)
return 0
```

**`GET_LOC(LOC, unit, batch_size)`**: Converts simple location tuples to nested format required by intervention APIs. For unit="h.pos", converts `[head, pos]` to proper nested structure.

**Sources**: [pyvene/models/basic_utils.py:138-173]()

### Type and Configuration Utilities

**`get_type_from_string(type_str)`**: Dynamically imports and returns class type from string representation:
```python
# Input: "<class 'pyvene.models.interventions.VanillaIntervention'>"
# Output: VanillaIntervention class object
module_name, class_name = type_str.rsplit(".", 1)
module = importlib.import_module(module_name)
return getattr(module, class_name)
```

Used when loading saved intervention configurations.

**`create_directory(path)`**: Creates directory if it doesn't exist, with informative output:
```python
if not os.path.exists(path):
    os.makedirs(path)
    print(f"Directory '{path}' created successfully.")
```

**Sources**: [pyvene/models/basic_utils.py:18-41]()

### Parameter and Seed Utilities

**`count_parameters(model)`**: Counts trainable parameters:
```python
return sum(p.numel() for p in model.parameters() if p.requires_grad)
```

Useful for reporting model size and verifying gradient flow.

**`set_seed(seed)`**: Sets random seeds across all frameworks for reproducibility:
```python
random.seed(seed)
np.random.seed(seed)
torch.manual_seed(seed)
torch.cuda.manual_seed_all(seed)
```

**Note**: This function is marked for deprecation as similar functionality exists in HuggingFace libraries.

**Sources**: [pyvene/models/basic_utils.py:56-93]()

## Helper Function Reference Table

The following table summarizes all utility functions by category:

| Category | Function | Module | Purpose |
|----------|----------|--------|---------|
| **Tensor Manipulation** | `gather_neurons` | `modeling_utils` | Extract activations at unit locations |
| | `scatter_neurons` | `modeling_utils` | Insert activations back at locations |
| | `output_to_subcomponent` | `modeling_utils` | Extract Q/K/V from concatenated outputs |
| | `broadcast_tensor_v1` | `intervention_utils` | Broadcast with reshape |
| | `broadcast_tensor_v2` | `intervention_utils` | Broadcast preserving last dim |
| **Intervention Logic** | `_do_intervention_by_swap` | `intervention_utils` | Core swap implementation |
| | `_can_use_fast` | `intervention_utils` | Check fast path eligibility |
| | `_can_cast_tensor` | `intervention_utils` | Check tensorification eligibility |
| | `InterventionState` | `intervention_utils` | Track getter/setter versions |
| **Token/Embedding** | `embed_to_distrib` | `basic_utils` | Convert embedding to vocab distribution |
| | `format_token` | `basic_utils` | Format token for display |
| | `top_vals` | `basic_utils` | Pretty print top predictions |
| **Mathematical** | `sigmoid_boundary` | `basic_utils` | Standard sigmoid boundary mask |
| | `harmonic_sigmoid_boundary` | `basic_utils` | Harmonic sigmoid boundary mask |
| | `random_permutation_matrix` | `basic_utils` | Generate random permutation |
| | `closeness_to_permutation_loss` | `basic_utils` | Measure permutation closeness |
| **General** | `get_batch_size` | `basic_utils` | Extract batch size |
| | `get_list_depth` | `basic_utils` | Compute list nesting depth |
| | `GET_LOC` | `basic_utils` | Convert location format |
| | `get_type_from_string` | `basic_utils` | String to type conversion |
| | `create_directory` | `basic_utils` | Create directory if needed |
| | `count_parameters` | `basic_utils` | Count trainable parameters |
| | `set_seed` | `basic_utils` | Set random seeds |

**Sources**: [pyvene/models/basic_utils.py:1-173](), [pyvene/models/intervention_utils.py:1-190]()

---

# Page: Intervention Types

# Intervention Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



This page provides an overview of the intervention type system in pyvene. Intervention types define **how** activations are modified during the forward pass of a neural network. They range from simple operations like direct activation swaps to sophisticated trainable methods that learn optimal causal subspaces.

For detailed API documentation, see [Intervention Classes API](#7.2). For practical usage examples, see [Basic Tutorials](#5.1) and [Advanced Research Applications](#5.5).

---

## Purpose and Scope

An **intervention type** is a `torch.nn.Module` subclass that implements the core logic for modifying neural network activations. When you configure an `IntervenableModel` with a `RepresentationConfig`, you specify which intervention type to use at that location. The intervention type determines what mathematical operation is performed on the base activations, optionally using source activations.

All intervention types inherit from the abstract base class `Intervention` and must implement a `forward` method with the signature:

```python
def forward(self, base, source=None, subspaces=None, **kwargs) -> torch.Tensor
```

Where:
- `base`: Activations from the base example being intervened on
- `source`: Activations from the source example (if applicable)
- `subspaces`: Optional specification of which dimensions to target
- Returns: Modified activations with the same shape as `base`

**Sources**: [pyvene/models/interventions.py:24-79]()

---

## Intervention Type Hierarchy

The intervention system uses multiple inheritance through mixin classes to compose different behavioral traits. This design allows flexible combination of properties like trainability, source requirements, and representation structure.

```mermaid
graph TB
    subgraph "Base Class"
        Intervention["Intervention<br/>Abstract base class<br/>forward() method"]
    end
    
    subgraph "Behavioral Mixins"
        Trainable["TrainableIntervention<br/>trainable = True<br/>contains nn.Parameters"]
        Constant["ConstantSourceIntervention<br/>is_source_constant = True<br/>no source needed"]
        Localist["LocalistRepresentation<br/>Intervention<br/>position-wise operations"]
        Distributed["DistributedRepresentation<br/>Intervention<br/>learned subspace operations"]
        BasisAgnostic["BasisAgnosticIntervention<br/>modifies basis uncontrollably"]
    end
    
    subgraph "Basic Interventions"
        Vanilla["VanillaIntervention<br/>Direct swap: base = source"]
        Addition["AdditionIntervention<br/>base += source"]
        Subtraction["SubtractionIntervention<br/>base -= source"]
        Zero["ZeroIntervention<br/>base = 0"]
        Collect["CollectIntervention<br/>return base (no-op)"]
        Skip["SkipIntervention<br/>skip layer computation"]
    end
    
    subgraph "Trainable Interventions"
        LowRank["LowRankRotatedSpace<br/>Intervention<br/>Low-rank rotation matrix<br/>R @ base, swap, R^T"]
        Boundless["BoundlessRotatedSpace<br/>Intervention<br/>+ learnable boundaries<br/>sigmoid masking"]
        SigmoidMask["SigmoidMask<br/>Intervention<br/>Learnable sparse mask<br/>mask ⊙ base"]
        Rotated["RotatedSpace<br/>Intervention<br/>Full orthogonal rotation"]
    end
    
    Intervention --> Trainable
    Intervention --> Constant
    Intervention --> Localist
    Intervention --> Distributed
    Intervention --> BasisAgnostic
    
    Intervention --> Vanilla
    Intervention --> Addition
    Intervention --> Subtraction
    Constant --> Zero
    Constant --> Collect
    BasisAgnostic --> Skip
    
    Trainable --> LowRank
    Trainable --> Boundless
    Trainable --> SigmoidMask
    Trainable --> Rotated
    
    Distributed --> LowRank
    Distributed --> Boundless
    Distributed --> SigmoidMask
    Distributed --> Rotated
    
    Localist --> Vanilla
    Localist --> Addition
    Localist --> Subtraction
    Localist --> Zero
    
    BasisAgnostic --> Addition
    BasisAgnostic --> Subtraction
```

**Class Hierarchy Breakdown**

| Base/Mixin Class | Purpose | Key Property |
|-----------------|---------|--------------|
| `Intervention` | Abstract base class | Defines `forward()` interface |
| `TrainableIntervention` | Trainable parameters | `trainable = True` |
| `ConstantSourceIntervention` | No source required | `is_source_constant = True` |
| `LocalistRepresentationIntervention` | Position-wise operations | `is_repr_distributed = False` |
| `DistributedRepresentationIntervention` | Subspace operations | `is_repr_distributed = True` |
| `BasisAgnosticIntervention` | Modifies coordinate basis | `basis_agnostic = True` |
| `SharedWeightsTrainableIntervention` | Shared across locations | `shared_weights = True` |

**Sources**: [pyvene/models/interventions.py:24-147]()

---

## Intervention Categories

### 1. Basic (Non-Trainable) Interventions

These interventions perform simple, deterministic operations without learnable parameters. They are primarily used for causal tracing, ablation studies, and activation extraction.

| Class | Operation | Use Case | Requires Source? |
|-------|-----------|----------|------------------|
| `VanillaIntervention` | `base[loc] = source[loc]` | Causal tracing, interchange interventions | Yes |
| `AdditionIntervention` | `base[loc] += source[loc]` | Activation steering, controlled perturbations | Yes |
| `SubtractionIntervention` | `base[loc] -= source[loc]` | Difference analysis | Yes |
| `ZeroIntervention` | `base[loc] = 0` | Ablation studies | No |
| `CollectIntervention` | `return base[loc]` | Activation extraction | No |
| `SkipIntervention` | Skip layer computation | Layer importance analysis | No |

See [Basic Interventions](#3.1) for detailed documentation and usage examples.

**Sources**: [pyvene/models/interventions.py:149-214](), [pyvene/models/interventions.py:216-280]()

### 2. Trainable Interventions

Trainable interventions contain `torch.nn.Parameter` objects that can be optimized via gradient descent. These are used for learning causal abstractions, discovering interpretable subspaces, and aligning model representations with high-level concepts.

| Class | Description | Key Parameters | Research Application |
|-------|-------------|----------------|---------------------|
| `LowRankRotatedSpaceIntervention` | Learns low-rank rotation matrix | `rotate_layer: LowRankRotateLayer` | DAS (Distributed Alignment Search) |
| `BoundlessRotatedSpaceIntervention` | LowRank + learnable boundary | `intervention_boundaries`, `temperature` | Sparse causal subspace discovery |
| `SigmoidMaskIntervention` | Learns binary mask in original basis | `mask: Parameter(dim)` | Feature selection, interpretability |
| `RotatedSpaceIntervention` | Full orthogonal rotation | `rotate_layer: RotateLayer` | General causal abstraction |

**Training Workflow**:
1. Initialize intervention with `IntervenableConfig`
2. Run forward passes with base and source examples
3. Compute loss (e.g., counterfactual accuracy)
4. Call `loss.backward()` to update intervention parameters
5. Evaluate alignment using IIA (Intervention-Induced Accuracy) metrics

See [Trainable Interventions](#3.2) for implementation details and training procedures.

**Sources**: [pyvene/models/interventions.py:283-511](), [pyvene/models/interventions.py:313-368](), [pyvene/models/interventions.py:417-447](), [pyvene/models/interventions.py:450-510]()

### 3. Specialized Interventions

Additional intervention types for specific research scenarios:

- **`PCARotatedSpaceIntervention`**: Non-trainable intervention in PCA-computed subspace
- **`NoiseIntervention`**: Adds controlled Gaussian noise for robustness testing
- **`AutoencoderIntervention`**: Intervenes in autoencoder latent space
- **`JumpReLUAutoencoderIntervention`**: For Sparse Autoencoder (SAE) latents

**Sources**: [pyvene/models/interventions.py:513-653]()

---

## Integration with IntervenableModel

The following diagram shows how intervention types are instantiated and executed within the `IntervenableModel` architecture:

```mermaid
sequenceDiagram
    participant User
    participant Config as IntervenableConfig
    participant IM as IntervenableModel
    participant Int as Intervention Instance
    participant Model as Base Model
    
    User->>Config: 1. Specify intervention_type
    Note over Config: RepresentationConfig(<br/>layer=8, component="block_output",<br/>intervention_type=LowRankRotatedSpace)
    
    User->>IM: 2. Initialize IntervenableModel(config, model)
    
    IM->>IM: 3. For each RepresentationConfig
    IM->>Int: 4. Instantiate intervention = intervention_type(**kwargs)
    Note over Int: kwargs include: embed_dim, low_rank_dimension,<br/>subspace_partition, use_fast
    
    IM->>IM: 5. Store in self.interventions[key]
    IM->>Model: 6. Register hooks at target modules
    
    User->>IM: 7. Call forward(base, sources, unit_locations)
    
    IM->>Model: 8. Run forward pass (getter hooks fire)
    Model->>IM: 9. Cache source activations
    
    IM->>Model: 10. Run forward pass (setter hooks fire)
    Model->>Int: 11. Call intervention.forward(base_act, source_act, subspaces)
    Int->>Int: 12. Apply transformation
    Int->>Model: 13. Return intervened activations
    
    Model->>IM: 14. Complete forward pass
    IM->>User: 15. Return IntervenableModelOutput
```

**Initialization Process**:

When `IntervenableModel` is initialized, it processes each `RepresentationConfig` to instantiate the corresponding intervention:

1. **Extract component dimension**: Uses `get_dimension_by_component()` to determine activation size from model config
2. **Prepare intervention kwargs**: Includes `embed_dim`, `low_rank_dimension`, `subspace_partition`, `use_fast`
3. **Instantiate intervention**: Calls `intervention_type(**kwargs)` to create the intervention instance
4. **Handle intervention linking**: If `intervention_link_key` is specified, reuses an existing intervention instance for parameter sharing
5. **Store in ModuleDict**: Saves to `self.interventions[key]` where key uniquely identifies the intervention location

**Sources**: [pyvene/models/intervenable_base.py:119-175]()

---

## Specifying Interventions in Configuration

There are multiple ways to specify which intervention type to use:

### Method 1: Global Intervention Type (Simplest)

```python
config = pv.IntervenableConfig(
    representations=[
        {"layer": 0, "component": "mlp_output"},
        {"layer": 1, "component": "mlp_output"}
    ],
    intervention_types=pv.VanillaIntervention  # Applied to all
)
```

### Method 2: Per-Representation Intervention Type

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output", 
     "intervention_type": pv.VanillaIntervention},
    {"layer": 1, "component": "mlp_output", 
     "intervention_type": pv.LowRankRotatedSpaceIntervention,
     "low_rank_dimension": 16}
])
```

### Method 3: Pre-Instantiated Intervention

```python
my_intervention = pv.LowRankRotatedSpaceIntervention(
    embed_dim=768, low_rank_dimension=8
)
config = pv.IntervenableConfig({
    "layer": 8, "component": "block_output",
    "intervention": my_intervention
})
```

### Method 4: Lambda Functions (For Simple Operations)

```python
config = pv.IntervenableConfig({
    "component": "h[0].mlp.output",
    "intervention": lambda base, source: base * 0.5 + source * 0.5
})
```

**Sources**: [pyvene/models/intervenable_base.py:124-144](), [pyvene/models/configuration_intervenable_model.py:24-109]()

---

## Execution Flow: How Interventions are Applied

The intervention application process involves careful coordination between hooks, activation gathering/scattering, and the intervention's `forward` method:

```mermaid
graph TB
    subgraph "1. Getter Phase (Source Examples)"
        GetHook["PyTorch Hook Fires<br/>on target module"]
        GetOutput["Extract module output"]
        SubComp["output_to_subcomponent()<br/>Extract component (e.g., V from QKV)"]
        Gather["gather_neurons()<br/>Select units by location"]
        Cache["Store in self.activations[key]"]
    end
    
    subgraph "2. Setter Phase (Base Example)"
        SetHook["PyTorch Hook Fires<br/>on same module"]
        SetOutput["Extract module output"]
        SetSubComp["output_to_subcomponent()"]
        SetGather["gather_neurons()"]
        Retrieve["Retrieve cached source<br/>from self.activations[key]"]
    end
    
    subgraph "3. Intervention Application"
        DoIntervention["do_intervention()<br/>Helper function"]
        Flatten["Flatten to (batch, units*dim)"]
        CallForward["intervention.forward(<br/>base, source, subspaces)"]
        Unflatten["Reshape to original shape"]
    end
    
    subgraph "4. Scattering Back"
        Scatter["scatter_neurons()<br/>Insert at unit locations"]
        Modified["Modified module output"]
        Continue["Continue forward pass"]
    end
    
    GetHook --> GetOutput --> SubComp --> Gather --> Cache
    SetHook --> SetOutput --> SetSubComp --> SetGather
    Retrieve --> DoIntervention
    SetGather --> DoIntervention
    
    DoIntervention --> Flatten --> CallForward --> Unflatten
    Unflatten --> Scatter --> Modified --> Continue
```

**Key Functions**:

1. **`gather_neurons(tensor, unit, unit_locations)`** [pyvene/models/modeling_utils.py:262-321]()
   - Extracts activations at specified positions/heads
   - Handles multi-dimensional units like "h.pos" (head.position)

2. **`do_intervention(base, source, intervention, subspaces)`** [pyvene/models/modeling_utils.py:448-511]()
   - Flattens activations, calls intervention's forward, unflattens result
   - Manages shape transformations for different intervention types

3. **`scatter_neurons(tensor, replacing_tensor, component, unit, locations, ...)`** [pyvene/models/modeling_utils.py:324-445]()
   - Inserts intervened activations back into original tensor
   - Handles complex indexing for head-based interventions

**Sources**: [pyvene/models/modeling_utils.py:262-511](), [pyvene/models/intervenable_base.py:454-552]()

---

## Subspace Operations and Linking

Interventions can target specific dimensions of activations using **subspace specifications** and share parameters across locations using **intervention linking**. These features are critical for:

- **Subspace Partitioning**: Splitting a representation into meaningful parts (e.g., first 128 dims for concept A, next 128 for concept B)
- **Distributed Representations**: Allowing different interventions to operate on non-overlapping dimensions
- **Parameter Efficiency**: Sharing learned transformations across multiple intervention points

See [Subspace Operations](#3.3) for detailed documentation on:
- Defining subspace partitions in `RepresentationConfig`
- Specifying which subspaces to intervene on during forward passes
- Linking interventions with `intervention_link_key` for weight sharing
- Advanced patterns like nested subspace interventions

**Sources**: [pyvene/models/interventions.py:35-47](), [pyvene/models/intervenable_base.py:146-159]()

---

## Custom Intervention Types

Users can define custom intervention types by subclassing `Intervention` or one of its mixins:

```python
class CustomIntervention(pv.TrainableIntervention, 
                        pv.DistributedRepresentationIntervention):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize learnable parameters
        self.weight = torch.nn.Parameter(
            torch.randn(self.embed_dim, self.embed_dim)
        )
    
    def forward(self, base, source, subspaces=None, **kwargs):
        # Implement custom logic
        transformed = torch.matmul(base, self.weight)
        # Apply swap in transformed space
        return pv._do_intervention_by_swap(
            transformed, source, "interchange",
            self.interchange_dim, subspaces,
            subspace_partition=self.subspace_partition
        )
```

The custom intervention can then be used like any built-in type:

```python
config = pv.IntervenableConfig({
    "layer": 8, "component": "block_output",
    "intervention_type": CustomIntervention
})
```

**Sources**: [pyvene/models/interventions.py:24-79](), [pyvene_101.ipynb:896-934]()

---

## Summary Table: Choosing an Intervention Type

| Goal | Recommended Intervention | Configuration |
|------|-------------------------|---------------|
| Causal tracing / path patching | `VanillaIntervention` | Default, no parameters |
| Ablation study | `ZeroIntervention` | `is_source_constant=True` |
| Extract activations | `CollectIntervention` | Returns activations without modification |
| Activation steering | `AdditionIntervention` | Add learned/extracted vectors |
| Learn causal subspace (DAS) | `LowRankRotatedSpaceIntervention` | Specify `low_rank_dimension` |
| Learn sparse subspace | `BoundlessRotatedSpaceIntervention` | Learns boundary via `intervention_boundaries` |
| Learn feature mask | `SigmoidMaskIntervention` | Learns binary mask in original basis |
| Custom operation | Subclass `Intervention` | Implement `forward()` method |

**Next Steps**:
- [Basic Interventions](#3.1) for detailed usage of non-trainable interventions
- [Trainable Interventions](#3.2) for DAS methodology and training procedures
- [Subspace Operations](#3.3) for advanced subspace targeting and linking
- [Intervention Classes API](#7.2) for complete API reference

**Sources**: [pyvene/models/interventions.py:1-653](), [pyvene/__init__.py:14-38](), [tests/integration_tests/IntervenableBasicTestCase.py:1-673]()

---

# Page: Basic Interventions

# Basic Interventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)
- [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb)
- [tutorials/basic_tutorials/Basic_Intervention.ipynb](tutorials/basic_tutorials/Basic_Intervention.ipynb)
- [tutorials/basic_tutorials/Nested_Intervention.ipynb](tutorials/basic_tutorials/Nested_Intervention.ipynb)
- [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb](tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb)

</details>



This document explains the fundamental intervention types provided by PyVene for modifying neural network activations. Basic interventions allow users to perform simple operations on neuron activations such as replacement, addition, subtraction, or zeroing out. For advanced intervention methods involving rotated spaces or trainable interventions, see [Advanced Interventions](#3.2).

## Intervention Hierarchy

PyVene organizes interventions in a hierarchical structure that allows for different types of activation manipulations. All intervention classes inherit from the base `Intervention` class.

```mermaid
classDiagram
    class "Intervention" {
        +forward(base, source, subspaces)
        +is_source_constant
        +keep_last_dim
        +subspace_partition
    }
    
    class "LocalistRepresentationIntervention" {
        +is_repr_distributed = false
    }
    
    class "DistributedRepresentationIntervention" {
        +is_repr_distributed = true
    }
    
    class "ConstantSourceIntervention" {
        +is_source_constant = true
    }
    
    class "SourcelessIntervention" {
        +is_source_constant = true
    }
    
    class "BasisAgnosticIntervention" {
        +basis_agnostic = true
    }
    
    class "VanillaIntervention" {
        +forward(base, source, subspaces)
    }
    
    class "AdditionIntervention" {
        +forward(base, source, subspaces)
    }
    
    class "SubtractionIntervention" {
        +forward(base, source, subspaces)
    }
    
    class "ZeroIntervention" {
        +forward(base, source, subspaces)
    }
    
    class "CollectIntervention" {
        +forward(base, source, subspaces)
    }
    
    Intervention <|-- LocalistRepresentationIntervention
    Intervention <|-- DistributedRepresentationIntervention
    Intervention <|-- ConstantSourceIntervention
    Intervention <|-- SourcelessIntervention
    Intervention <|-- BasisAgnosticIntervention
    
    LocalistRepresentationIntervention <|-- VanillaIntervention
    BasisAgnosticIntervention <|-- AdditionIntervention
    LocalistRepresentationIntervention <|-- AdditionIntervention
    BasisAgnosticIntervention <|-- SubtractionIntervention
    LocalistRepresentationIntervention <|-- SubtractionIntervention
    ConstantSourceIntervention <|-- ZeroIntervention
    LocalistRepresentationIntervention <|-- ZeroIntervention
    ConstantSourceIntervention <|-- CollectIntervention
```

Sources: [pyvene/models/interventions.py:24-149](). [pyvene/models/interventions.py:216-281]().

## Basic Intervention Types

PyVene provides several fundamental intervention types for manipulating neural network activations:

### VanillaIntervention

The simplest intervention type, `VanillaIntervention` replaces (swaps) activations from the base model with activations from the source model.

```python
# Replaces base activations with source activations
intervened_representation = source  # (simplified)
```

Sources: [pyvene/models/interventions.py:216-236]().

### AdditionIntervention

`AdditionIntervention` adds source activations to base activations.

```python
# Adds source activations to base activations
intervened_representation = base + source  # (simplified)
```

Sources: [pyvene/models/interventions.py:238-257]().

### SubtractionIntervention

`SubtractionIntervention` subtracts source activations from base activations.

```python
# Subtracts source activations from base activations
intervened_representation = base - source  # (simplified)
```

Sources: [pyvene/models/interventions.py:260-281]().

### ZeroIntervention

`ZeroIntervention` sets activations to zero. This is useful for ablation studies where you want to completely remove the influence of certain neurons.

```python
# Sets activations to zero
intervened_representation = torch.zeros_like(base)  # (simplified)
```

Sources: [pyvene/models/interventions.py:149-169]().

### CollectIntervention

`CollectIntervention` doesn't modify activations but collects them for analysis. It's useful for examining internal activations without changing them.

```python
# Collects activations without modifying them
return base  # (simplified - actually returns in a special collection format)
```

Sources: [pyvene/models/interventions.py:171-191]().

## Intervention Process

The diagram below illustrates how interventions are applied during a forward pass through the model.

```mermaid
flowchart TD
    subgraph "Intervention Process"
        A["Input"] --> B["Model Forward Pass"]
        B --> C["Access Internal Activations"]
        
        subgraph "Intervention Types"
            D1["VanillaIntervention (replace)"]
            D2["AdditionIntervention (add)"]
            D3["SubtractionIntervention (subtract)"]
            D4["ZeroIntervention (zero out)"]
            D5["CollectIntervention (collect)"]
        end
        
        C --> D{"Choose Intervention"}
        D --> D1
        D --> D2
        D --> D3
        D --> D4
        D --> D5
        
        D1 --> E["Modified Activations"]
        D2 --> E
        D3 --> E
        D4 --> E
        D5 --> E
        
        E --> F["Continue Forward Pass"]
        F --> G["Output"]
    end
```

Sources: [pyvene/models/intervenable_base.py:692-800](). [pyvene/models/modeling_utils.py:447-511]().

## How Interventions Modify Activations

This diagram shows how different intervention types manipulate the activation tensor.

```mermaid
flowchart TD
    subgraph "Base Activations"
        BA["Tensor[batch_size, seq_len, dim]"]
    end
    
    subgraph "Source Activations"
        SA["Tensor[batch_size, seq_len, dim]"]
    end
    
    BA --> V["VanillaIntervention"]
    SA --> V
    V --> VO["Source Activations Replace Base"]
    
    BA --> A["AdditionIntervention"]
    SA --> A
    A --> AO["Base + Source"]
    
    BA --> S["SubtractionIntervention"]
    SA --> S
    S --> SO["Base - Source"]
    
    BA --> Z["ZeroIntervention"]
    Z --> ZO["Zeros"]
    
    BA --> C["CollectIntervention"]
    C --> CO["Original Activations (Collected)"]
    
    subgraph "Intervention Core Logic"
        DO["`do_intervention`
        Applies intervention
        Handles subspaces
        Returns modified tensor"]
    end
    
    V --> DO
    A --> DO
    S --> DO
    Z --> DO
    C --> DO
```

Sources: [pyvene/models/interventions.py:216-281](). [pyvene/models/modeling_utils.py:447-511]().

## Using Basic Interventions

There are several ways to use basic interventions in PyVene:

### 1. Direct Configuration

```python
import pyvene as pv
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained("gpt2")
pv_model = pv.IntervenableModel({
    "layer": 0,
    "component": "mlp_output",
    "intervention_type": pv.VanillaIntervention  # Choose intervention type
}, model=model)
```

### 2. Using Built-in Helpers

```python
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()
pv_gpt2 = pv.IntervenableModel({
    "layer": 0,
    "component": "mlp_output",
    "intervention_type": pv.AdditionIntervention
}, model=gpt2)
```

### 3. Lambda Functions for Custom Interventions

For simple custom interventions, you can use lambda functions:

```python
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()
# Zero out a specific token position
mask = torch.ones(1, 5, 768)
mask[:,3,:] = 0.  # Zero out token at position 3
pv_gpt2 = pv.IntervenableModel({
    "component": "h[0].mlp.output", 
    "intervention": lambda b, s: b*mask
}, model=gpt2)
```

Sources: [pyvene_101.ipynb:131-247](). [pyvene/models/modeling_utils.py:9-21]().

## Intervention Process Details

When applying interventions, PyVene follows a specific workflow:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant IM as "IntervenableModel"
    participant MI as "Model Interventions"
    participant DO as "do_intervention"
    
    User->>IM: forward(base, sources, unit_locations)
    IM->>MI: Process base input
    
    alt If sources provided
        IM->>MI: Process source inputs
        MI-->>IM: Source activations
    end
    
    loop For each intervention point
        IM->>DO: do_intervention(base_act, source_act, subspaces)
        
        alt Intervention Type
            DO->>DO: VanillaIntervention: replace
            DO->>DO: AdditionIntervention: add
            DO->>DO: SubtractionIntervention: subtract
            DO->>DO: ZeroIntervention: zero out
            DO->>DO: CollectIntervention: collect
        end
        
        DO-->>IM: Modified activations
        IM->>MI: Continue with modified activations
    end
    
    MI-->>IM: Final outputs
    IM-->>User: Intervened outputs
```

Sources: [pyvene/models/intervenable_base.py:692-800](). [pyvene/models/modeling_utils.py:447-511]().

## Core Implementation

The core of applying an intervention happens in the `do_intervention` function:

```python
def do_intervention(base_representation, source_representation, intervention, subspaces, **kwargs):
    # Handle lambda interventions
    if isinstance(intervention, LambdaIntervention):
        if subspaces is None:
            return intervention(base_representation, source_representation, **kwargs)
        else:
            return intervention(base_representation, source_representation, subspaces, **kwargs)

    # Prepare tensors based on their shape
    if len(original_base_shape) == 3:  # [batch, seq_len, dim]
        base_representation_f = bsd_to_b_sd(base_representation)
        source_representation_f = bsd_to_b_sd(source_representation)
    elif len(original_base_shape) == 4:  # [batch, head, seq_len, dim]
        base_representation_f = bhsd_to_bs_hd(base_representation)
        source_representation_f = bhsd_to_bs_hd(source_representation)
    
    # Apply the intervention
    intervened_representation = intervention(
        base_representation_f, source_representation_f, subspaces, **kwargs
    )
    
    # Reshape back to original format and return
    # ...
```

Sources: [pyvene/models/modeling_utils.py:447-511]().

## Example: Zero-Out Intervention

```python
import torch
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()

# Define the component to zero-out
pv_gpt2 = pv.IntervenableModel({
    "layer": 0, "component": "mlp_output",
    "source_representation": torch.zeros(gpt2.config.n_embd)
}, model=gpt2)

# Run the intervened forward pass
intervened_outputs = pv_gpt2(
    base = tokenizer("The capital of Spain is", return_tensors="pt"), 
    unit_locations={"base": 3}  # Apply to the 3rd token
)
```

Sources: [pyvene_101.ipynb:259-289](). [tests/integration_tests/IntervenableBasicTestCase.py:16-32]().

## Example: Interchange Intervention

```python
import torch
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()

# Create configuration for vanilla intervention
pv_config = pv.IntervenableConfig({
  "layer": 0,
  "component": "mlp_output"},
  intervention_types=pv.VanillaIntervention
)

# Initialize model
pv_gpt2 = pv.IntervenableModel(pv_config, model=gpt2)

# Run an interchange intervention 
intervened_outputs = pv_gpt2(
  # The base input
  base=tokenizer("The capital of Spain is", return_tensors="pt"), 
  # The source input
  sources=tokenizer("The capital of Italy is", return_tensors="pt"), 
  # The location to intervene at (3rd token)
  unit_locations={"sources->base": 3},
  # The individual dimensions targeted
  subspaces=[10,11,12]
)
```

Sources: [pyvene_101.ipynb:462-506](). [tests/integration_tests/IntervenableBasicTestCase.py:100-145]().

## Example: Addition Intervention

```python
import torch
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()

config = pv.IntervenableConfig({
    "layer": 0,
    "component": "mlp_input"},
    pv.AdditionIntervention
)

pv_gpt2 = pv.IntervenableModel(config, model=gpt2)

intervened_outputs = pv_gpt2(
    base = tokenizer(
        "The Space Needle is in downtown", 
        return_tensors="pt"
    ), 
    unit_locations={"base": [[[0, 1, 2, 3]]]},  # Multiple positions
    source_representations = torch.rand(gpt2.config.n_embd)
)
```

Sources: [pyvene_101.ipynb:631-672](). [tests/integration_tests/IntervenableBasicTestCase.py:100-119]().

## Example: Custom Lambda Intervention

```python
import torch
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()

# Define custom intervention through a lambda function
mask = torch.ones(1, 5, 768)
mask[:,3,:] = 0.  # Zero out token position 3

pv_gpt2 = pv.IntervenableModel({
    "component": "h[0].mlp.output", 
    "intervention": lambda b, s: b*mask  # Multiply by mask
}, model=gpt2)

# Run the intervened forward pass
intervened_outputs = pv_gpt2(
    base = tokenizer("The capital of Spain is", return_tensors="pt")
)
```

Sources: [pyvene_101.ipynb:296-344](). [tests/integration_tests/IntervenableBasicTestCase.py:636-666]().

## Subspace Interventions with Basic Types

Basic interventions can also be used with subspaces to target specific dimensions of activations:

```python
import torch
import pyvene as pv

_, tokenizer, gpt2 = pv.create_gpt2()

# Create with dict-based config
pv_config = pv.IntervenableConfig({
  "layer": 0, "component": "mlp_output"})

# Initialize model
pv_gpt2 = pv.IntervenableModel(pv_config, model=gpt2)

# Run an intervened forward pass
intervened_outputs = pv_gpt2(
  # The intervening base input
  base=tokenizer("The capital of Spain is", return_tensors="pt"), 
  # The location to intervene at (3rd token)
  unit_locations={"base": 3},
  # The individual dimensions targeted
  subspaces=[10,11,12],
  source_representations=torch.zeros(gpt2.config.n_embd)
)
```

Sources: [pyvene_101.ipynb:412-452](). [tests/integration_tests/IntervenableBasicTestCase.py:356-381]().

## Understanding the Internals

When an intervention is applied, the process involves several key steps:

1. **Gathering activations**: The model's activations at the specified layer/component are extracted
2. **Selecting units**: Based on the specified `unit_locations`, specific parts of the tensor are selected
3. **Applying intervention**: The intervention function is called with the selected tensors
4. **Scattering back**: The modified activations are put back into the original tensor
5. **Continuing forward pass**: The model continues execution with the modified activations

This is handled by utility functions like `gather_neurons` and `scatter_neurons`:

```python
# Gather specific neurons from a tensor
selected_output = gather_neurons(
    original_output,
    representation.unit,
    unit_locations,
    device=device
)

# Apply intervention
intervened_representation = do_intervention(
    selected_output,
    source_output,
    intervention,
    subspaces
)

# Scatter modified neurons back into original tensor
output = scatter_neurons(
    original_output,
    intervened_representation,
    component,
    unit,
    unit_locations,
    model_type,
    model_config,
    use_fast,
    device=device
)
```

Sources: [pyvene/models/intervenable_base.py:454-552](). [pyvene/models/modeling_utils.py:262-445]().

## Summary

Basic interventions in PyVene provide foundational tools for manipulating neural network activations. These include:

- **VanillaIntervention**: Replace activations
- **AdditionIntervention**: Add to activations
- **SubtractionIntervention**: Subtract from activations
- **ZeroIntervention**: Zero out activations
- **CollectIntervention**: Collect activations without modifying them

These interventions can be applied at specific layers, components, and token positions, and can target specific subspaces (dimensions) of the activation tensor. By combining these basic operations, researchers can perform a wide range of neural network analyses and manipulations.

---

# Page: Trainable Interventions

# Trainable Interventions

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



Trainable interventions are intervention types that contain learnable parameters which can be optimized through gradient descent. Unlike basic interventions (see [3.1](#3.1)) that perform static operations like swapping or zeroing activations, trainable interventions learn transformations that map between the model's original representation space and learned causal subspaces. They enable systematic discovery of causal structure through optimization rather than manual search.

For information about configuring and executing interventions, see [2.2](#2.2) and [2.3](#2.3). For research applications using trainable interventions (DAS methodology), see [5.3](#5.3).

---

## Overview of Trainable Intervention Types

pyvene provides several trainable intervention types that differ in their parameterization and expressiveness:

| Intervention Type | Parameters | Key Feature | Primary Use Case |
|-------------------|-----------|-------------|------------------|
| `LowRankRotatedSpaceIntervention` | Low-rank rotation matrix (n×k) | Learns k-dimensional causal subspace | Distributed Alignment Search (DAS) |
| `BoundlessRotatedSpaceIntervention` | Rotation matrix + boundary params | DAS + learnable boundary mask | Sparse subspace selection |
| `SigmoidMaskIntervention` | Dimension-wise mask parameters | Learns binary mask in original basis | Sparse feature selection |
| `RotatedSpaceIntervention` | Full orthogonal matrix (n×n) | Learns full rotation | Theoretical baseline |
| `SigmoidMaskRotatedSpaceIntervention` | Rotation + dimension masks | Rotation + soft masking | Rotated sparse subspaces |
| `AutoencoderIntervention` | Encoder + decoder networks | Learns latent space | Nonlinear compression |

**Sources**: [pyvene/models/interventions.py:100-599](), [pyvene/__init__.py:14-38]()

---

## Trainable Intervention Class Hierarchy

```mermaid
graph TB
    Intervention["Intervention<br/>(base class)<br/>trainable=False"]
    TrainableIntervention["TrainableIntervention<br/>trainable=True<br/>is_source_constant=False"]
    DistributedRep["DistributedRepresentationIntervention<br/>is_repr_distributed=True"]
    LocalistRep["LocalistRepresentationIntervention<br/>is_repr_distributed=False"]
    
    LowRank["LowRankRotatedSpaceIntervention<br/>rotate_layer: LowRankRotateLayer<br/>forward(base, source, subspaces)"]
    Boundless["BoundlessRotatedSpaceIntervention<br/>rotate_layer: RotateLayer<br/>intervention_boundaries<br/>temperature"]
    SigmoidMask["SigmoidMaskIntervention<br/>mask: Parameter<br/>temperature"]
    RotatedSpace["RotatedSpaceIntervention<br/>rotate_layer: RotateLayer"]
    SigmoidMaskRotated["SigmoidMaskRotatedSpaceIntervention<br/>rotate_layer + masks"]
    Autoencoder["AutoencoderIntervention<br/>autoencoder: AutoencoderLayer"]
    
    Intervention --> TrainableIntervention
    Intervention --> DistributedRep
    Intervention --> LocalistRep
    
    TrainableIntervention --> LowRank
    TrainableIntervention --> Boundless
    TrainableIntervention --> SigmoidMask
    TrainableIntervention --> RotatedSpace
    TrainableIntervention --> SigmoidMaskRotated
    TrainableIntervention --> Autoencoder
    
    DistributedRep --> LowRank
    DistributedRep --> Boundless
    DistributedRep --> RotatedSpace
    DistributedRep --> SigmoidMaskRotated
    
    LocalistRep --> SigmoidMask
```

**Sources**: [pyvene/models/interventions.py:24-599]()

---

## Core TrainableIntervention Interface

The `TrainableIntervention` base class establishes the interface for all trainable intervention types:

```mermaid
classDiagram
    class TrainableIntervention {
        +bool trainable = True
        +bool is_source_constant = False
        +Tensor embed_dim
        +Tensor interchange_dim
        +Optional subspace_partition
        +forward(base, source, subspaces) Tensor
        +tie_weight(linked_intervention) void
    }
    
    class IntervenableModel {
        +ModuleDict interventions
        +get_trainable_parameters() List
        +named_parameters() List
        +set_zero_grad() void
        +count_parameters() int
        +disable_model_gradients() void
        +enable_model_gradients() void
    }
    
    class RotateLayer {
        +Parameter weight
        +forward(x) Tensor
    }
    
    class LowRankRotateLayer {
        +Parameter weight
        +forward(x) Tensor
    }
    
    TrainableIntervention --> IntervenableModel : managed by
    TrainableIntervention --> RotateLayer : uses
    TrainableIntervention --> LowRankRotateLayer : uses
```

**Key Methods**:
- `trainable`: Boolean flag indicating parameters should receive gradients
- `forward(base, source, subspaces)`: Applies learned transformation and performs intervention
- `tie_weight(linked_intervention)`: Shares parameters across multiple intervention points (for intervention linking)

**Sources**: [pyvene/models/interventions.py:100-111](), [pyvene/models/intervenable_base.py:290-314]()

---

## Low-Rank Rotated Space Intervention (DAS)

`LowRankRotatedSpaceIntervention` is the core trainable intervention for Distributed Alignment Search (DAS). It learns a low-rank rotation matrix that projects activations into a learned k-dimensional subspace where interventions are performed.

### Architecture

```mermaid
graph LR
    Base["Base Activations<br/>b ∈ ℝ^d"]
    Source["Source Activations<br/>s ∈ ℝ^d"]
    
    RotateBase["R @ b<br/>R ∈ ℝ^(d×k)"]
    RotateSource["R @ s<br/>R ∈ ℝ^(d×k)"]
    
    Diff["(R@s - R@b)<br/>∈ ℝ^k"]
    Inverse["R^T @ diff<br/>∈ ℝ^d"]
    Output["b + R^T @ diff<br/>∈ ℝ^d"]
    
    Base --> RotateBase
    Source --> RotateSource
    RotateBase --> Diff
    RotateSource --> Diff
    Diff --> Inverse
    Inverse --> Output
```

### Forward Pass Logic

The intervention performs the following computation:

1. **Project to learned subspace**: `rotated_base = R @ base`, `rotated_source = R @ source`
2. **Compute difference in subspace**: `diff = rotated_source - rotated_base`
3. **Project back to original space**: `output = base + R^T @ diff`

With subspace selection (targeting specific dimensions within the k-dimensional subspace):
- Select dimensions from `subspaces` parameter
- Compute: `output = base + R[:, sel_dims]^T @ diff[sel_dims]`

**Sources**: [pyvene/models/interventions.py:450-511]()

### Implementation Details

```mermaid
graph TB
    Init["__init__(embed_dim, low_rank_dimension)"]
    CreateLayer["LowRankRotateLayer(embed_dim, low_rank_dimension)"]
    Orthogonal["torch.nn.utils.parametrizations.orthogonal(rotate_layer)"]
    
    Forward["forward(base, source, subspaces)"]
    Project["rotated = rotate_layer(activations)"]
    Intervention["Apply intervention in rotated space"]
    InverseProject["output = base + matmul(diff, weight.T)"]
    
    Init --> CreateLayer
    CreateLayer --> Orthogonal
    
    Forward --> Project
    Project --> Intervention
    Intervention --> InverseProject
```

**Key Components**:
- **`LowRankRotateLayer`**: Learnable matrix `weight` ∈ ℝ^(n×m) where n=embed_dim, m=low_rank_dimension
- **Orthogonal parameterization**: `torch.nn.utils.parametrizations.orthogonal` ensures columns of weight matrix remain orthonormal during training
- **Efficient computation**: Only projects to k dimensions instead of full d dimensions

**Sources**: [pyvene/models/interventions.py:454-458](), [pyvene/models/layers.py:35-46]()

### Subspace Selection

When `subspaces` parameter is provided, the intervention targets specific dimensions within the learned k-dimensional space:

```python
# Fast path: all examples use same subspace
sel_subspace_indices = subspaces[0]  # e.g., [0, 2, 5]
diff = rotated_source - rotated_base
batched_subspace = diff[..., sel_subspace_indices].unsqueeze(dim=1)
batched_weights = rotate_layer.weight[..., sel_subspace_indices].T
output = base + matmul(batched_subspace, batched_weights).squeeze(dim=1)
```

With `subspace_partition`, logical subspaces map to dimension ranges:
```python
# subspace_partition = [[0, 64], [64, 128]]
# subspaces = 1 means use dimensions 64-128
sel_indices = subspace_partition[subspaces[example_i]]
```

**Sources**: [pyvene/models/interventions.py:462-507]()

---

## Boundless Rotated Space Intervention

`BoundlessRotatedSpaceIntervention` extends low-rank DAS by learning which dimensions within the rotated space to intervene on using a learnable boundary mask.

### Architecture

```mermaid
graph LR
    Base["Base ∈ ℝ^d"]
    Source["Source ∈ ℝ^d"]
    
    RotBase["R @ base"]
    RotSource["R @ source"]
    
    Boundary["Compute boundary_mask<br/>sigmoid_boundary(population,<br/>0, boundary * d, temp)"]
    Masked["(1-mask) * rot_base +<br/>mask * rot_source"]
    
    Inverse["R^T @ masked"]
    
    Base --> RotBase
    Source --> RotSource
    RotBase --> Masked
    RotSource --> Masked
    Boundary --> Masked
    Masked --> Inverse
```

### Learnable Parameters

- **`intervention_boundaries`**: Scalar parameter ∈ [0, 1] indicating fraction of dimensions to intervene on
- **`temperature`**: Controls smoothness of sigmoid boundary function
- **`intervention_population`**: Fixed tensor [0, 1, 2, ..., embed_dim-1] for indexing

**Boundary Mask Computation**:
```python
boundary_mask = sigmoid_boundary(
    intervention_population,  # [0, 1, 2, ..., d-1]
    0.0,                      # Start boundary
    boundaries[0] * embed_dim, # End boundary (learnable)
    temperature               # Smoothness
)
```

The `sigmoid_boundary` function creates a soft selection of the first k dimensions where k = `boundaries[0] * embed_dim`.

**Sources**: [pyvene/models/interventions.py:313-369](), [pyvene/models/basic_utils.py:64-68]()

### Temperature Annealing

Temperature controls the sharpness of the boundary:
- **High temperature** (e.g., 50.0): Soft, gradual boundary
- **Low temperature** (e.g., 0.1): Sharp, near-binary boundary

During training, temperature is typically annealed:
```python
intervenable.set_temperature(torch.tensor(new_temp))
```

**Sources**: [pyvene/models/intervenable_base.py:328-335]()

---

## Sigmoid Mask Intervention

`SigmoidMaskIntervention` learns a sparse binary mask in the original representation basis (no rotation).

### Architecture

```mermaid
graph LR
    Base["Base ∈ ℝ^d"]
    Source["Source ∈ ℝ^d"]
    
    MaskParam["mask ∈ ℝ^d<br/>(learned parameters)"]
    Sigmoid["mask_sigmoid =<br/>σ(mask / temp)"]
    
    Intervened["(1 - mask_sigmoid) * base +<br/>mask_sigmoid * source"]
    
    Base --> Intervened
    Source --> Intervened
    MaskParam --> Sigmoid
    Sigmoid --> Intervened
```

### Key Differences from Rotated Interventions

| Aspect | SigmoidMaskIntervention | Rotated Space Interventions |
|--------|------------------------|----------------------------|
| Basis | Original representation basis | Learned rotated basis |
| Parameterization | d scalar mask values | d×k or d×d rotation matrix |
| Interpretability | Directly interpretable dimensions | Abstract subspace |
| Sparsity | Explicit per-dimension control | Implicit through low rank |

**Initialization**:
- `mask` initialized to zeros → sigmoid(0/temp) ≈ 0.5 (50% intervention)
- `temperature` initialized to 0.01 for sharp boundaries

**Sources**: [pyvene/models/interventions.py:417-448]()

---

## Training Trainable Interventions

### Parameter Management

The `IntervenableModel` provides methods for accessing and managing trainable intervention parameters:

```mermaid
graph TB
    GetParams["get_trainable_parameters()"]
    NamedParams["named_parameters()"]
    
    InterventionParams["Iterate interventions dict<br/>if isinstance(v, TrainableIntervention)"]
    ModelParams["Iterate model.parameters()<br/>if p.requires_grad"]
    
    ReturnList["Return list of parameters"]
    ReturnNamed["Return list of (name, param) tuples"]
    
    GetParams --> InterventionParams
    GetParams --> ModelParams
    GetParams --> ReturnList
    
    NamedParams --> InterventionParams
    NamedParams --> ModelParams
    NamedParams --> ReturnNamed
```

**Usage Example**:
```python
# Get all trainable parameters (interventions + model if enabled)
trainable_params = intervenable.get_trainable_parameters()
optimizer = torch.optim.Adam(trainable_params, lr=1e-3)

# Count intervention parameters (excluding model)
num_params = intervenable.count_parameters(include_model=False)
```

**Sources**: [pyvene/models/intervenable_base.py:290-396]()

### Gradient Flow

Gradients flow through trainable interventions during backpropagation:

```mermaid
graph TB
    Loss["Loss (e.g., counterfactual accuracy)"]
    ModelOutput["Model output"]
    IntervOutput["Intervened activations"]
    
    RotWeight["Rotation matrix R"]
    Boundaries["Boundary parameters"]
    Masks["Mask parameters"]
    
    BaseAct["Base activations (requires_grad=True)"]
    SourceAct["Source activations (requires_grad=True)"]
    
    Loss --> ModelOutput
    ModelOutput --> IntervOutput
    
    IntervOutput --> RotWeight
    IntervOutput --> Boundaries
    IntervOutput --> Masks
    
    IntervOutput --> BaseAct
    IntervOutput --> SourceAct
```

**Key Points**:
- Model parameters frozen by default: `intervenable.disable_model_gradients()`
- Only intervention parameters receive gradients
- Can enable model fine-tuning: `intervenable.enable_model_gradients()`

**Sources**: [pyvene/models/intervenable_base.py:337-363]()

### Basic Training Loop

```python
# Pseudocode for training a DAS intervention
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "low_rank_dimension": 4
}, pv.LowRankRotatedSpaceIntervention)

intervenable = pv.IntervenableModel(config, model=gpt2)
optimizer = torch.optim.Adam(
    intervenable.get_trainable_parameters(), 
    lr=1e-3
)

for base, source, label in dataloader:
    # Forward with intervention
    output = intervenable(
        base=base,
        sources=source,
        unit_locations={"sources->base": position}
    )
    
    # Compute counterfactual loss
    logits = output[-1].last_hidden_state[:, -1]
    loss = criterion(logits, label)
    
    # Backpropagate and update
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
```

**Sources**: [pyvene_101.ipynb:686-735](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1-end]()

---

## Orthogonal Parameterization

Rotation layers use PyTorch's orthogonal parameterization to maintain orthonormality during training.

### Implementation

```mermaid
graph LR
    Create["Create RotateLayer or<br/>LowRankRotateLayer"]
    InitWeight["Initialize weight matrix<br/>torch.nn.init.orthogonal_"]
    
    Parametrize["torch.nn.utils.parametrizations<br/>.orthogonal(layer)"]
    
    Training["During training:<br/>gradient updates"]
    Projection["Automatic projection<br/>to orthogonal manifold"]
    
    Create --> InitWeight
    InitWeight --> Parametrize
    Parametrize --> Training
    Training --> Projection
```

**Why Orthogonal**:
- **Preserves distances**: `||Rx||² = ||x||²` for orthogonal R
- **Invertible**: Easy to project back with `R^T`
- **Stable training**: Prevents gradient explosion/vanishing
- **Interpretable**: Columns form orthonormal basis

**Technical Note**: The orthogonal parameterization uses a reparameterization trick where the weight matrix is represented as `Q = exp(A - A^T)` where A is the underlying parameter matrix. This ensures Q remains orthogonal after gradient updates.

**Sources**: [pyvene/models/interventions.py:289-290, 456-457](), [pyvene/models/layers.py:18-46]()

---

## Special Features

### Intervention Linking for Weight Sharing

Multiple intervention points can share the same trainable parameters using `intervention_link_key`:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "block_output", 
     "intervention_link_key": 0},
    {"layer": 1, "component": "block_output", 
     "intervention_link_key": 0}  # Same key = shared weights
], pv.LowRankRotatedSpaceIntervention)
```

This creates a single `LowRankRotatedSpaceIntervention` instance used at both locations, reducing parameters and enforcing consistency across layers.

**Sources**: [pyvene/models/intervenable_base.py:146-159]()

### Hot Activations for Linked Interventions

When interventions are linked and one produces modified activations, those are cached as "hot activations" for subsequent linked interventions:

```python
# In setter hook
if key in self._intervention_reverse_link:
    self.hot_activations[
        self._intervention_reverse_link[key]
    ] = intervened_representation.clone()

# In getter hook
if key in self._intervention_reverse_link and \
   self._intervention_reverse_link[key] in self.hot_activations:
    selected_output = self.hot_activations[
        self._intervention_reverse_link[key]
    ]
```

**Sources**: [pyvene/models/intervenable_base.py:461-474, 897-900]()

### Temperature Management

For interventions with temperature parameters (`BoundlessRotatedSpaceIntervention`, `SigmoidMaskIntervention`):

```python
# Set temperature across all applicable interventions
intervenable.set_temperature(torch.tensor(5.0))

# Temperature annealing schedule
for epoch in range(num_epochs):
    temp = initial_temp * (decay_rate ** epoch)
    intervenable.set_temperature(torch.tensor(temp))
    # ... training ...
```

**Sources**: [pyvene/models/intervenable_base.py:328-335]()

---

## Autoencoder Interventions

`AutoencoderIntervention` learns a nonlinear latent space for interventions:

```mermaid
graph LR
    Base["Base ∈ ℝ^d"]
    Source["Source ∈ ℝ^d"]
    
    EncBase["Encoder(base)<br/>∈ ℝ^k"]
    EncSource["Encoder(source)<br/>∈ ℝ^k"]
    
    Swap["base_latent[dims] =<br/>source_latent[dims]"]
    
    Dec["Decoder(base_latent)<br/>∈ ℝ^d"]
    
    Base --> EncBase
    Source --> EncSource
    EncBase --> Swap
    EncSource --> Swap
    Swap --> Dec
```

**Architecture**:
- **Encoder**: Linear(d, k) + ReLU
- **Decoder**: Linear(k, d)
- Interventions performed in k-dimensional latent space

**Sources**: [pyvene/models/interventions.py:576-599](), [pyvene/models/layers.py:75-104]()

---

## Comparison of Trainable Interventions

### Computational Complexity

| Intervention | Parameters | Forward Cost | Memory |
|-------------|-----------|--------------|--------|
| LowRankRotated (k=4) | O(d×k) | O(d×k) | Low |
| BoundlessRotated | O(d×d) + boundary | O(d×d) | Medium |
| SigmoidMask | O(d) | O(d) | Very Low |
| RotatedSpace | O(d×d) | O(d×d) | Medium |
| Autoencoder | O(d×k×2) | O(d×k×2) | Medium |

### Use Case Recommendations

- **DAS / Causal Abstraction**: Use `LowRankRotatedSpaceIntervention` (most common)
- **Sparse subspace discovery**: Use `BoundlessRotatedSpaceIntervention`
- **Feature selection in original basis**: Use `SigmoidMaskIntervention`
- **Maximum expressiveness**: Use `RotatedSpaceIntervention` (full rotation)
- **Nonlinear compression**: Use `AutoencoderIntervention`

**Sources**: [pyvene/models/interventions.py:283-599]()

---

## Practical Considerations

### Initialization

All trainable interventions initialize their learnable parameters appropriately:
- Rotation matrices: Orthogonal initialization via `torch.nn.init.orthogonal_`
- Boundaries: 0.5 (middle of range)
- Masks: 0.0 (neutral with sigmoid)

**Sources**: [pyvene/models/layers.py:21-29, 42-43]()

### Hyperparameter Selection

**Low-rank dimension (k)**:
- Start with k=1 for simplicity
- Increase if alignment performance plateaus
- Typical range: 1-16 for interpretability
- Beyond 64: diminishing returns vs. full rotation

**Learning rate**:
- Intervention parameters: 1e-3 to 1e-2
- Model fine-tuning (if enabled): 1e-5 to 1e-4

**Temperature annealing** (for Boundless/SigmoidMask):
- Start: 50.0-100.0 (soft boundaries)
- End: 0.1-1.0 (sharp boundaries)
- Schedule: Exponential decay over epochs

**Sources**: Derived from [tutorials/basic_tutorials/Intervention_Training.ipynb]() patterns

---

## Saving and Loading Trainable Interventions

Trainable interventions are saved as part of `IntervenableModel.save()`:

```python
# Save trained intervention
intervenable.save("./trained_das/")
# Creates:
#   - intervenable_config.json (architecture)
#   - intervenable_model.bin (parameters)

# Load trained intervention
loaded_intervenable = pv.IntervenableModel.load(
    "./trained_das/",
    model=gpt2
)
```

The saved `.bin` file contains the state dict of all trainable interventions, preserving learned rotation matrices, boundaries, and masks.

**Sources**: [pyvene/models/intervenable_base.py:1428-1521]()

---

# Page: Subspace Operations

# Subspace Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)
- [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb)
- [tutorials/basic_tutorials/Basic_Intervention.ipynb](tutorials/basic_tutorials/Basic_Intervention.ipynb)
- [tutorials/basic_tutorials/Nested_Intervention.ipynb](tutorials/basic_tutorials/Nested_Intervention.ipynb)
- [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb](tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb)

</details>



## Purpose and Scope

This page describes how pyvene enables **subspace-level interventions**, where the representation space is partitioned into multiple subspaces that can be independently manipulated. Subspace operations allow researchers to:

1. **Partition representations** into distinct subspaces, each potentially representing different causal variables
2. **Selectively intervene** on specific subspaces while leaving others unchanged
3. **Target specific dimensions** within the full representation space
4. **Share intervention parameters** across multiple subspaces through linking

For general intervention setup and execution, see [Core Architecture](#2). For trainable interventions that leverage subspaces, see [Trainable Interventions](#3.2).

---

## Subspace Partitioning

### Configuration Structure

Subspace partitioning is configured through the `subspace_partition` field in `RepresentationConfig`. This field defines how the full representation space (e.g., 768 dimensions for GPT-2) is divided into distinct subspaces.

```mermaid
graph TB
    subgraph "Full Representation Space"
        FullSpace["768 dimensions"]
    end
    
    subgraph "Subspace Partition Example"
        Subspace0["Subspace 0<br/>[0, 384]"]
        Subspace1["Subspace 1<br/>[384, 768]"]
    end
    
    subgraph "RepresentationConfig"
        Config["subspace_partition:<br/>[[0, 384], [384, 768]]"]
    end
    
    FullSpace --> Config
    Config --> Subspace0
    Config --> Subspace1
    
    style Config fill:#f9f9f9
```

**Diagram: Subspace Partition Configuration**

The `subspace_partition` field accepts multiple formats:

| Format | Example | Interpretation |
|--------|---------|---------------|
| Continuous ranges | `[[0, 128], [128, 256]]` | Two subspaces: dims 0-127 and 128-255 |
| Discrete indices | `[[0, 5, 10], [1, 6, 11]]` | Two subspaces with specific dimension indices |
| Mixed specification | Combinations of the above | Flexible subspace definitions |

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21](), [pyvene/models/interventions.py:35-47]()

---

### Partition Expansion

During intervention initialization, subspace partitions are expanded into explicit lists of dimension indices. This happens in the `Intervention.__init__` method:

```mermaid
graph LR
    Input["subspace_partition:<br/>[[0, 128], [128, 256]]"]
    Process["Expansion Logic"]
    Output["expanded_subspace_partition:<br/>[[0,1,2...127], [128,129...255]]"]
    
    Input --> Process
    Process --> Output
    
    Note["Continuous ranges → Full index lists"]
    Process -.-> Note
```

**Diagram: Subspace Partition Expansion Process**

The expansion logic checks whether partition elements are continuous ranges (tuples with two integers) or discrete indices, then converts all specifications to explicit index lists for efficient runtime access.

**Sources:** [pyvene/models/interventions.py:39-47]()

---

## Subspace Selection at Runtime

### Selection Mechanism

At runtime, the `subspaces` parameter specifies which partition(s) to intervene on. This parameter flows through the intervention pipeline:

```mermaid
sequenceDiagram
    participant User
    participant IntervenableModel
    participant BroadcastFn as _broadcast_subspaces
    participant Intervention
    
    User->>IntervenableModel: forward(base, sources,<br/>subspaces=1)
    IntervenableModel->>BroadcastFn: _broadcast_subspaces(subspaces)
    BroadcastFn->>BroadcastFn: Convert scalar to batched format
    BroadcastFn-->>IntervenableModel: [[[1]]*batch]*num_interventions
    IntervenableModel->>Intervention: forward(base, source,<br/>subspaces=[[[1]]])
    Intervention->>Intervention: Select dims from<br/>subspace_partition[1]
    Intervention-->>IntervenableModel: Intervened output
```

**Diagram: Subspace Selection Flow**

### Broadcast Formats

The `_broadcast_subspaces` method handles various input formats:

| Input Format | Example | Broadcast Output |
|-------------|---------|------------------|
| Scalar | `subspaces=1` | `[[[1]]*batch_size]*num_interventions` |
| List of ints | `subspaces=[0,1,2]` | `[[subspaces]*batch_size]*num_interventions` |
| Nested lists | `subspaces=[[[0]], [[1]]]` | Pass through unchanged |

**Sources:** [pyvene/models/intervenable_base.py:675-690]()

---

## Dimension Targeting

### Low-Rank Rotation with Subspaces

The `LowRankRotatedSpaceIntervention` demonstrates advanced subspace handling. It projects activations into a low-rank space, intervenes only on selected subspace dimensions, then projects back:

```mermaid
graph TB
    subgraph "Intervention Pipeline"
        BaseAct["Base Activations<br/>shape: (batch, 768)"]
        SourceAct["Source Activations<br/>shape: (batch, 768)"]
        
        RotateBase["Rotate Base<br/>rotate_layer(base)"]
        RotateSource["Rotate Source<br/>rotate_layer(source)"]
        
        BaseAct --> RotateBase
        SourceAct --> RotateSource
        
        RotatedBase["Rotated Base<br/>shape: (batch, low_rank_dim)"]
        RotatedSource["Rotated Source<br/>shape: (batch, low_rank_dim)"]
        
        RotateBase --> RotatedBase
        RotateSource --> RotatedSource
        
        SelectSubspace["Select Subspace Indices<br/>subspace_partition[subspaces[0]]"]
        
        RotatedBase --> SelectSubspace
        RotatedSource --> SelectSubspace
        
        ComputeDiff["Compute Difference<br/>diff = source - base"]
        SelectSubspace --> ComputeDiff
        
        SubspaceDiff["Subspace Difference<br/>diff[..., sel_indices]"]
        ComputeDiff --> SubspaceDiff
        
        Project["Project Back<br/>base + matmul(diff, weights.T)"]
        SubspaceDiff --> Project
        
        Output["Intervened Output<br/>shape: (batch, 768)"]
        Project --> Output
    end
```

**Diagram: Low-Rank Subspace Intervention Flow**

### Fast Path Optimization

When all examples in a batch use the same subspace indices, pyvene uses an optimized "fast path":

```mermaid
graph LR
    subgraph "Subspace Index Check"
        Check["_can_use_fast(subspaces)"]
        Condition{All examples<br/>same subspace?}
        
        Check --> Condition
    end
    
    subgraph "Fast Path"
        FastSelect["Select once:<br/>sel_indices = subspaces[0]"]
        BatchProcess["Vectorized batch operation"]
        FastSelect --> BatchProcess
    end
    
    subgraph "Slow Path"
        LoopStart["for example_i in batch:"]
        IndivSelect["Select per-example subspace"]
        LoopStart --> IndivSelect
    end
    
    Condition -->|Yes| FastSelect
    Condition -->|No| LoopStart
```

**Diagram: Fast Path vs Slow Path for Subspace Selection**

**Sources:** [pyvene/models/interventions.py:459-507]()

---

## Intervention Linking with Subspaces

### Shared Parameters Across Subspaces

Intervention linking allows multiple intervention configurations to share the same underlying intervention object, enabling efficient parameter sharing across different subspaces:

```mermaid
graph TB
    subgraph "Configuration"
        Config1["RepresentationConfig:<br/>layer=0, component=block_output<br/>subspace_partition=[[0,128],[128,256]]<br/>intervention_link_key=0"]
        Config2["RepresentationConfig:<br/>layer=0, component=block_output<br/>subspace_partition=[[0,128],[128,256]]<br/>intervention_link_key=0"]
    end
    
    subgraph "Intervention Instantiation"
        LinkCheck{"Check link key"}
        CreateNew["Create new intervention"]
        ReuseExisting["Reuse existing intervention"]
        
        Config1 --> LinkCheck
        Config2 --> LinkCheck
        LinkCheck -->|First occurrence| CreateNew
        LinkCheck -->|Duplicate key| ReuseExisting
    end
    
    subgraph "Intervention Storage"
        InterventionObj["Single VanillaIntervention object"]
        Pointer["_intervention_pointers[0]"]
        
        CreateNew --> InterventionObj
        InterventionObj --> Pointer
        ReuseExisting --> Pointer
    end
    
    subgraph "Runtime Behavior"
        Key1["Intervention Key 1:<br/>intervene subspace 0"]
        Key2["Intervention Key 2:<br/>intervene subspace 1"]
        
        Key1 --> InterventionObj
        Key2 --> InterventionObj
        
        Note["Both use same parameters<br/>but different subspace indices"]
        InterventionObj -.-> Note
    end
```

**Diagram: Intervention Linking Architecture**

### Linking Implementation

The linking mechanism is implemented during `IntervenableModel` initialization:

1. When processing each `RepresentationConfig`, check if `intervention_link_key` is not None
2. If the link key already exists in `_intervention_pointers`, reuse that intervention
3. Otherwise, create a new intervention and store it with that link key
4. Track the linking relationship in `_intervention_reverse_link`

**Sources:** [pyvene/models/intervenable_base.py:146-159]()

---

## Practical Usage Patterns

### Pattern 1: Simple Subspace Intervention

Intervene on only one partition of the representation:

```python
config = IntervenableConfig([{
    "layer": 0,
    "component": "block_output",
    "subspace_partition": [[0, 128], [128, 256]]
}], intervention_types=VanillaIntervention)

intervenable = IntervenableModel(config, model)

# Intervene only on second subspace (dims 128-256)
intervenable(
    base=base_input,
    sources=[source_input],
    unit_locations={"sources->base": 4},
    subspaces=1  # Select partition index 1
)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:356-380]()

### Pattern 2: Multi-Subspace with Linking

Use linked interventions to manipulate the same representation at different subspaces:

```python
config = IntervenableConfig([
    {
        "layer": 0,
        "component": "block_output",
        "subspace_partition": [[0, 128], [128, 256]],
        "intervention_link_key": 0  # Link key
    },
    {
        "layer": 0,
        "component": "block_output",
        "subspace_partition": [[0, 128], [128, 256]],
        "intervention_link_key": 0  # Same link key
    }
], intervention_types=VanillaIntervention)

intervenable = IntervenableModel(config, model)

# Intervene on both subspaces using same source
intervenable(
    base=base_input,
    sources=[source1, source2],
    unit_locations={"sources->base": ([[[4]], [[4]]], [[[4]], [[4]]])},
    subspaces=[[[0]], [[1]]]  # First intervention: subspace 0, second: subspace 1
)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:382-429]()

### Pattern 3: Discrete Dimension Targeting

Target specific neuron indices rather than continuous ranges:

```python
config = IntervenableConfig([{
    "layer": 0,
    "component": "block_output",
    # Target specific dimension indices
    "subspace_partition": [[0, 5, 10, 15], [1, 6, 11, 16]]
}], intervention_types=VanillaIntervention)

intervenable = IntervenableModel(config, model)

# Intervene on just dimensions [0, 5, 10, 15]
intervenable(
    base=base_input,
    sources=[source_input],
    unit_locations={"sources->base": 3},
    subspaces=0
)
```

**Sources:** [pyvene/models/interventions.py:39-47]()

---

## Implementation Details

### Subspace Indexing in `do_intervention`

The core intervention logic in `do_intervention` handles subspace selection through the intervention's forward method. Each intervention type implements its own subspace handling:

```mermaid
graph TB
    Entry["do_intervention(base, source,<br/>intervention, subspaces)"]
    
    CheckType{Intervention<br/>type?}
    Entry --> CheckType
    
    Lambda["LambdaIntervention"]
    Regular["Regular Intervention"]
    
    CheckType --> Lambda
    CheckType --> Regular
    
    LambdaCall["Call with subspaces parameter<br/>intervention(base, source, subspaces)"]
    RegularCall["intervention.forward(base, source, subspaces)"]
    
    Lambda --> LambdaCall
    Regular --> RegularCall
    
    SubspaceLogic["Intervention-specific<br/>subspace handling"]
    
    LambdaCall --> SubspaceLogic
    RegularCall --> SubspaceLogic
    
    Output["Return intervened<br/>representation"]
    SubspaceLogic --> Output
```

**Diagram: Subspace Handling in do_intervention**

### Hot Activations for Linked Interventions

When interventions are linked, the "hot activations" cache stores intermediate results that can be reused:

1. During the setter hook, after computing the intervened representation
2. If the intervention key is in `_intervention_reverse_link`
3. Store the intervened activation in `hot_activations` with the link key
4. Later interventions using the same link can retrieve from `hot_activations`

This mechanism enables efficient computation when multiple subspace interventions share parameters.

**Sources:** [pyvene/models/intervenable_base.py:454-474](), [pyvene/models/intervenable_base.py:897-900]()

---

## Subspace Support by Intervention Type

Different intervention types have varying levels of subspace support:

| Intervention Type | Subspace Support | Notes |
|------------------|------------------|-------|
| `VanillaIntervention` | Full | Via `_do_intervention_by_swap` |
| `AdditionIntervention` | Full | Via `_do_intervention_by_swap` |
| `SubtractionIntervention` | Full | Via `_do_intervention_by_swap` |
| `ZeroIntervention` | Full | Via `_do_intervention_by_swap` |
| `LowRankRotatedSpaceIntervention` | Full | Custom implementation with fast/slow paths |
| `RotatedSpaceIntervention` | Full | Via `_do_intervention_by_swap` |
| `BoundlessRotatedSpaceIntervention` | Limited | Boundary mask applied uniformly |
| `SigmoidMaskIntervention` | Full | Mask applied per-dimension |

**Sources:** [pyvene/models/interventions.py:149-510]()

---

## Examples from Tutorials

### Example 1: Path Patching with Subspaces

From the subspace partition tutorial, intervening on only the first half of dimensions:

```python
# Partition 768 dims into two halves
config = simple_subspace_position_config(
    type(gpt2), "mlp_output", layer=10,
    subspace_partition=[[0, 384], [384, 768]]
)

intervenable = IntervenableModel(config, gpt2)

# Patch only first subspace at position 3
intervenable(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    sources=[tokenizer("The capital of Italy is", return_tensors="pt")],
    unit_locations={"sources->base": 3},
    subspaces=[[[0]]]  # Batched format: batch -> intervention -> subspace indices
)
```

**Sources:** [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:154-191]()

### Example 2: Training Subspace-Specific Representations

Using subspaces with trainable interventions for Distributed Alignment Search:

```python
config = IntervenableConfig([{
    "layer": 8,
    "component": "block_output",
    "low_rank_dimension": 4,
    "subspace_partition": [[0, 2], [2, 4]]  # Partition low-rank space
}], intervention_types=LowRankRotatedSpaceIntervention)

intervenable = IntervenableModel(config, model)

# Train to align different variables to different subspaces
loss = train_with_subspace_targets(
    intervenable,
    subspace_0_data,  # Data for first causal variable
    subspace_1_data,  # Data for second causal variable
    subspaces=[0, 1]  # Target different subspaces
)
```

**Sources:** [pyvene_101.ipynb:356-429]()

---

## Performance Considerations

### Fast Path Conditions

The fast path optimization is enabled when:

1. All examples in the batch target the same subspace indices
2. Checked via `_can_use_fast(subspaces)` helper function
3. Enables vectorized operations instead of per-example loops

When fast path is unavailable, pyvene falls back to iterating over batch examples individually, which is slower but supports heterogeneous subspace targeting.

### Memory Efficiency

Subspace interventions are memory-efficient because:

- Only the selected dimensions are modified, not the full representation
- Linked interventions share parameter storage
- Hot activation cache minimizes redundant computation

**Sources:** [pyvene/models/interventions.py:462-502]()

---

# Page: Model Support

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/models/intervenable_modelcard.py](pyvene/models/intervenable_modelcard.py)
- [pyvene/models/olmo2/__init__.py](pyvene/models/olmo2/__init__.py)
- [pyvene/models/olmo2/modelings_intervenable_olmo2.py](pyvene/models/olmo2/modelings_intervenable_olmo2.py)
- [pyvene/models/qwen3/__init__.py](pyvene/models/qwen3/__init__.py)
- [pyvene/models/qwen3/modelings_intervenable_qwen3.py](pyvene/models/qwen3/modelings_intervenable_qwen3.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the neural network architectures supported by PyVene for intervention. PyVene enables intervention across a diverse range of model architectures through a flexible mapping system that translates abstract intervention points to specific model components. This page explains how model support is implemented, which architectures are currently supported, and how to use them with PyVene's intervention framework.

For information about how to configure interventions, see [Configuration](#2.2).

## Architecture Overview

PyVene's model support system is designed to provide a consistent interface for performing interventions across different model architectures. The system uses a mapping mechanism that translates abstract representations of intervention points (like "block_output" or "mlp_activation") to specific module paths in each model architecture.

```mermaid
graph TD
    A["PyTorch Model"] --> B["IntervenableModel"]
    C["IntervenableConfig"] --> B
    
    subgraph "Model Type Detection"
        B --> D["type_to_module_mapping"]
        B --> E["type_to_dimension_mapping"]
    end
    
    D --> F["Model-Specific Mappings"]
    E --> G["Model-Specific Dimensions"]
    
    F --> H["Concrete Module Paths"]
    G --> I["Activation Dimensions"]
    
    H --> J["Intervention Hooks"]
    I --> K["Intervention Parameters"]
    
    style B fill:#ddd,stroke:#333,stroke-width:2px
    style D fill:#ddd,stroke:#333,stroke-width:2px
    style E fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: PyVene Model Support Architecture**

Sources: [pyvene/models/intervenable_modelcard.py:47-81](), [pyvene/models/intervenable_modelcard.py:86-120]()

The model support system consists of two primary components:

1. **Module Mapping**: Maps abstract intervention points to concrete model module paths
2. **Dimension Mapping**: Provides dimension information for activations at intervention points

When wrapping a model with `IntervenableModel`, PyVene detects the model type and applies the appropriate mappings, allowing the intervention framework to interact with the model's internal components consistently.

## Supported Model Architectures

PyVene supports a wide range of model architectures, primarily focusing on transformer-based models but also including other architectures such as MLPs and GRUs.

```mermaid
graph TD
    A["PyVene Model Support"] --> B["Language Models"]
    A --> C["Vision-Language Models"]
    A --> D["Specialized Models"]
    
    B --> E["GPT Family"]
    B --> F["LLaMA Family"]
    B --> G["Other LLMs"]
    
    E --> E1["GPT-2"]
    E --> E2["GPT-Neo"]
    E --> E3["GPT-NeoX"]
    
    F --> F1["LLaMA"]
    F --> F2["LLaVA"]
    
    G --> G1["Mistral"]
    G --> G2["Gemma/Gemma2"]
    G --> G3["OLMo"]
    G --> G4["Qwen2"]
    
    C --> C1["BLIP"]
    C --> C2["BLIP-ITM"]
    
    D --> D1["ESM (Protein)"]
    D --> D2["MLP"]
    D --> D3["GRU"]
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: Supported Model Architectures**

Sources: [pyvene/models/intervenable_modelcard.py:1-17](), [pyvene/models/intervenable_modelcard.py:47-81]()

The following table provides details on the supported model architectures:

| Model Family | Variants | Description | Helper Function |
|--------------|----------|-------------|----------------|
| GPT-2 | GPT2Model, GPT2LMHeadModel, GPT2ForSequenceClassification | OpenAI's GPT-2 transformer models | `create_gpt2` |
| LLaMA | LlamaModel, LlamaForCausalLM, LlamaForSequenceClassification | Meta's LLaMA models | `create_llama` |
| Mistral | MistralModel, MistralForCausalLM | Mistral AI's language models | None provided |
| Gemma | GemmaModel, GemmaForCausalLM, GemmaForSequenceClassification | Google's Gemma models | None provided |
| Gemma2 | Gemma2Model, Gemma2ForCausalLM | Google's Gemma 2 models | None provided |
| GPT-Neo | GPTNeoModel, GPTNeoForCausalLM | EleutherAI's GPT-Neo models | `create_gpt_neo` |
| GPT-NeoX | GPTNeoXModel, GPTNeoXForCausalLM | EleutherAI's GPT-NeoX models | `create_gpt_neox` |
| OLMo | OlmoModel, OlmoForCausalLM | AllenAI's OLMo models | `create_olmo` |
| Qwen2 | Qwen2Model, Qwen2ForCausalLM, Qwen2ForSequenceClassification | Qwen2 models | `create_qwen2` |
| BLIP | BlipForQuestionAnswering, BlipForImageTextRetrieval | Vision-language models | `create_blip`, `create_blip_itm` |
| ESM | EsmModel, EsmForMaskedLM | Protein language models | None provided |
| MLP | MLPModel, MLPForClassification | Simple multi-layer perceptron | `create_mlp_classifier` |
| GRU | GRUModel, GRULMHeadModel, GRUForClassification | Gated recurrent unit models | `create_gru`, `create_gru_lm`, `create_gru_classifier` |

Sources: [pyvene/models/intervenable_modelcard.py:47-81](), [pyvene/models/llama/modelings_intervenable_llama.py:74-92](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:62-76](), [pyvene/models/blip/modelings_intervenable_blip.py:102-112](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:67-77](), [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:67-75](), [pyvene/models/mlp/modelings_intervenable_mlp.py:38-50](), [pyvene/models/gru/modelings_intervenable_gru.py:72-110](), [pyvene/models/olmo/modelings_intervenable_olmo.py:75-93]()

## Mapping System

PyVene uses a dual mapping system to connect abstract intervention points to concrete model components:

```mermaid
graph LR
    A["Abstract Intervention Point"] --> B["type_to_module_mapping"]
    A --> C["type_to_dimension_mapping"]
    
    B --> D["Module Path Template"]
    B --> E["Hook Type"]
    B --> F["Optional Transform Function"]
    
    C --> G["Dimension Specification"]
    
    D --> H["Concrete Module Path"]
    
    subgraph "Example: 'block_output' in LLaMA"
        I["block_output"] --> J["layers[%s]"]
        I --> K["CONST_OUTPUT_HOOK"]
        J --> L["model.layers[3]"]
    end
    
    subgraph "Example: 'mlp_activation' in GPT-2"
        M["mlp_activation"] --> N["h[%s].mlp.act"]
        M --> O["CONST_OUTPUT_HOOK"]
        N --> P["transformer.h[2].mlp.act"]
    end
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
    style I fill:#ddd,stroke:#333,stroke-width:2px
    style M fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: PyVene Model Mapping System**

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:16-32](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-27](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:16-32]()

### Module Mapping

The `type_to_module_mapping` dictionary maps abstract intervention points to concrete module paths. Each mapping entry typically contains:

1. A template string for the module path (with `%s` placeholders for layer indices)
2. A hook type constant (input or output hook)
3. Optional transformation functions for processing activations

For example, in the LLaMA model:

```python
llama_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("layers[%s]", CONST_OUTPUT_HOOK),
    "mlp_activation": ("layers[%s].mlp.act_fn", CONST_OUTPUT_HOOK),
    # ...more mappings
}
```

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:16-32]()

### Dimension Mapping

The `type_to_dimension_mapping` dictionary provides dimension information for activations at each intervention point. This is used to configure the intervention parameters correctly:

```python
llama_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "block_input": ("hidden_size",),
    "mlp_activation": ("intermediate_size",),
    # ...more dimension mappings
}
```

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:35-53]()

## Common Intervention Points

Most transformer model architectures share a common set of intervention points. The table below lists these points and their descriptions:

| Intervention Point | Description | Typical Location |
|--------------------|-------------|-----------------|
| `block_input` | Input to a transformer block | Before the block's computation |
| `block_output` | Output from a transformer block | After the block's computation |
| `mlp_activation` | Activation of the MLP component | After the activation function in the MLP |
| `mlp_input` | Input to the MLP component | Before the MLP's computation |
| `mlp_output` | Output from the MLP component | After the MLP's computation |
| `attention_value_output` | Output from the value projection | After the value projection |
| `attention_input` | Input to the attention mechanism | Before attention computation |
| `attention_output` | Output from the attention mechanism | After attention computation |
| `query_output` | Output from the query projection | After the query projection |
| `key_output` | Output from the key projection | After the key projection |
| `value_output` | Output from the value projection | After the value projection |
| `head_query_output` | Head-specific query outputs | After splitting by attention heads |
| `head_key_output` | Head-specific key outputs | After splitting by attention heads |
| `head_value_output` | Head-specific value outputs | After splitting by attention heads |
| `head_attention_value_output` | Head-specific attention value outputs | After splitting by attention heads |

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:16-32](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-27](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:16-32]()

## Model Creation Helper Functions

PyVene provides helper functions for easily creating and loading pretrained models for intervention. These functions typically:

1. Load the model configuration
2. Initialize the tokenizer
3. Load the pretrained model weights
4. Return the config, tokenizer, and model

For example, the `create_llama` function:

```python
def create_llama(name="sharpbai/alpaca-7b-merged", cache_dir=None, dtype=torch.bfloat16, config=None):
    """Creates a LLaMA Causal LM model, config, and tokenizer from the given name and revision"""
    from transformers import LlamaForCausalLM, LlamaTokenizer, LlamaConfig
    
    if config is None:
        config = LlamaConfig.from_pretrained(name, cache_dir=cache_dir)
        llama = LlamaForCausalLM.from_pretrained(
            name,
            config=config,
            cache_dir=cache_dir,
            torch_dtype=dtype,  # save memory
        )
        tokenizer = LlamaTokenizer.from_pretrained(name, cache_dir=cache_dir)
    else:
        llama = LlamaForCausalLM(config)
        tokenizer = LlamaTokenizer.from_pretrained(name, cache_dir=cache_dir)
    
    return config, tokenizer, llama
```

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:74-92]()

Similar helper functions exist for other model architectures. Here's a list of some available functions:

- `create_llama`: Creates a LLaMA model, config, and tokenizer
- `create_qwen2`: Creates a Qwen2 model, config, and tokenizer
- `create_gpt_neo`: Creates a GPT-Neo model, config, and tokenizer
- `create_gpt_neox`: Creates a GPT-NeoX model, config, and tokenizer
- `create_blip`: Creates a BLIP model, config, and processor
- `create_blip_itm`: Creates a BLIP-ITM model, config, and processor
- `create_mlp_classifier`: Creates an MLP classifier model, config, and tokenizer
- `create_gru`, `create_gru_lm`, `create_gru_classifier`: Creates GRU models
- `create_olmo`: Creates an OLMo model, config, and tokenizer

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:74-92](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:62-76](), [pyvene/models/blip/modelings_intervenable_blip.py:102-112](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:67-77](), [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:67-75](), [pyvene/models/mlp/modelings_intervenable_mlp.py:38-50](), [pyvene/models/gru/modelings_intervenable_gru.py:72-110](), [pyvene/models/olmo/modelings_intervenable_olmo.py:75-93]()

## Extending Model Support

To add support for a new model architecture in PyVene, you need to create two mapping dictionaries:

1. A `type_to_module_mapping` dictionary mapping abstract intervention points to module paths
2. A `type_to_dimension_mapping` dictionary specifying dimensions for each intervention point

You also need to register these mappings in the main `type_to_module_mapping` and `type_to_dimension_mapping` dictionaries in `intervenable_modelcard.py`.

```mermaid
graph TD
    A["Create Model Mapping Files"] --> B["Define type_to_module_mapping"]
    A --> C["Define type_to_dimension_mapping"]
    
    B --> D["Register in intervenable_modelcard.py"]
    C --> D
    
    D --> E["Create Helper Function (Optional)"]
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
    style D fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: Process for Adding New Model Support**

Sources: [pyvene/models/intervenable_modelcard.py:19-26](), [pyvene/models/intervenable_modelcard.py:47-81](), [pyvene/models/intervenable_modelcard.py:86-120]()

The comments in `intervenable_modelcard.py` provide guidance for this process:

```
Below are functions that you need to modify if you add
a new model arch type in this library.

We put them in front so it is easier to keep track of
things that need to be changed.
```

Sources: [pyvene/models/intervenable_modelcard.py:19-26]()

## Usage Example

To use a supported model with PyVene, you typically:

1. Create or load a model using a helper function
2. Wrap it with `IntervenableModel`
3. Configure intervention points using `IntervenableConfig`
4. Perform interventions

Here's a basic example:

```python
from pyvene.models.llama.modelings_intervenable_llama import create_llama
from pyvene.intervention import IntervenableModel, IntervenableConfig, RepresentationConfig

# Create a LLaMA model
config, tokenizer, model = create_llama("sharpbai/alpaca-7b-merged")

# Configure intervention points
intervenable_config = IntervenableConfig(
    representations=[
        RepresentationConfig(
            module_name="block_output",
            layer_num=5
        )
    ]
)

# Wrap the model
intervenable_model = IntervenableModel(model, intervenable_config)

# Now you can use the model with interventions
```

## Conclusion

PyVene provides extensive support for intervening in a variety of neural network architectures. The flexible mapping system allows for a consistent interface across different model architectures, making it easy to apply the same intervention techniques to different models. The supported architectures range from popular language models like GPT-2 and LLaMA to specialized models like ESM for protein sequences and BLIP for vision-language tasks.

For more information on how to configure and perform interventions, see [Intervention Process](#2.3) and [Intervention Types](#3).

---

# Page: Model Integration System

# Model Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/models/intervenable_modelcard.py](pyvene/models/intervenable_modelcard.py)
- [pyvene/models/olmo2/__init__.py](pyvene/models/olmo2/__init__.py)
- [pyvene/models/olmo2/modelings_intervenable_olmo2.py](pyvene/models/olmo2/modelings_intervenable_olmo2.py)
- [pyvene/models/qwen3/__init__.py](pyvene/models/qwen3/__init__.py)
- [pyvene/models/qwen3/modelings_intervenable_qwen3.py](pyvene/models/qwen3/modelings_intervenable_qwen3.py)

</details>



## Purpose and Scope

The Model Integration System enables pyvene to work uniformly across 20+ different model architectures without modifying intervention logic. It provides a two-level abstraction: (1) **abstract anchor points** that specify intervention locations in human-readable terms (e.g., `"block_input"`, `"mlp_output"`), and (2) **mapping dictionaries** that translate these anchors to concrete PyTorch module paths and dimension configurations for each supported model type.

This page documents the registry system, mapping dictionary structures, and how new models are integrated. For information about how interventions are executed at these locations, see [Intervention Execution](#2.3). For details on adding support for new models, see [Adding New Models](#8.3).

---

## System Architecture

```mermaid
graph TB
    subgraph UserSpace["User Configuration Space"]
        UserAnchor["Abstract Anchor Point<br/>e.g., 'mlp_output', 'block_input'"]
        UserLayer["Layer Number<br/>e.g., layer=6"]
    end
    
    subgraph RegistrySystem["Central Registry System<br/>pyvene/models/intervenable_modelcard.py"]
        TTM["type_to_module_mapping<br/>Dict[ModelClass, Dict[str, Tuple]]"]
        TTD["type_to_dimension_mapping<br/>Dict[ModelClass, Dict[str, Tuple]]"]
    end
    
    subgraph ModelFiles["Model-Specific Files<br/>e.g., olmo2/modelings_intervenable_olmo2.py"]
        Olmo2Module["olmo2_type_to_module_mapping"]
        Olmo2Dim["olmo2_type_to_dimension_mapping"]
        Qwen3Module["qwen3_type_to_module_mapping"]
        Qwen3Dim["qwen3_type_to_dimension_mapping"]
    end
    
    subgraph Resolution["Resolution Process"]
        ModuleStr["Module Path String<br/>'layers[6].mlp'"]
        HookType["Hook Type<br/>CONST_OUTPUT_HOOK"]
        DimValue["Dimension Value<br/>e.g., 768 or 'hidden_size'"]
    end
    
    subgraph ModelExecution["PyTorch Model"]
        ActualModule["Actual Module<br/>model.layers[6].mlp"]
        Hook["Registered Hook<br/>forward_hook or pre_hook"]
    end
    
    UserAnchor --> TTM
    UserLayer --> ModuleStr
    
    TTM --> Olmo2Module
    TTM --> Qwen3Module
    TTD --> Olmo2Dim
    TTD --> Qwen3Dim
    
    Olmo2Module --> ModuleStr
    Olmo2Module --> HookType
    Qwen3Module --> ModuleStr
    Qwen3Module --> HookType
    
    Olmo2Dim --> DimValue
    Qwen3Dim --> DimValue
    
    ModuleStr --> ActualModule
    HookType --> Hook
    
    Hook --> ActualModule
```

**Sources:** [pyvene/models/intervenable_modelcard.py:1-146](), [pyvene/models/olmo2/modelings_intervenable_olmo2.py:1-95]()

---

## Abstract Anchor Points

Abstract anchor points provide a model-agnostic vocabulary for specifying intervention locations. Common anchor points include:

| Anchor Point | Description | Example Use Case |
|--------------|-------------|------------------|
| `"block_input"` | Input to transformer block (pre-attention + MLP) | Path patching experiments |
| `"block_output"` | Output of transformer block (post-residual) | Causal tracing |
| `"attention_output"` | Output of attention mechanism | Attention ablation |
| `"attention_input"` | Input to attention mechanism | Pre-attention steering |
| `"mlp_output"` | Output of feedforward network | MLP activation analysis |
| `"mlp_input"` | Input to feedforward network | Pre-MLP intervention |
| `"mlp_activation"` | Post-activation in MLP (e.g., after GELU) | Activation steering |
| `"query_output"` | Query projection output | Q-specific interventions |
| `"key_output"` | Key projection output | K-specific interventions |
| `"value_output"` | Value projection output | V-specific interventions |
| `"attention_value_output"` | Pre-output projection attention values | Value mixing experiments |
| `"head_attention_value_output"` | Per-head attention values | Head-specific analysis |
| `"head_query_output"` | Per-head query vectors | Head-level Q intervention |

These anchor points are defined independently of model architecture. Each model maps these abstract names to its specific module structure.

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-33](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:12-28]()

---

## Module Mapping Dictionary

The `type_to_module_mapping` dictionary translates abstract anchor points to concrete PyTorch module paths and hook types.

```mermaid
graph LR
    subgraph AnchorPoint["Anchor Point: 'mlp_output'"]
        AP["mlp_output"]
    end
    
    subgraph MappingEntry["Mapping Entry (Tuple)"]
        ModPath["Module Path String<br/>'layers[%s].mlp'"]
        HType["Hook Type<br/>CONST_OUTPUT_HOOK"]
        Optional["Optional: Subcomponent Function<br/>(split_head_and_permute, 'n_head')"]
    end
    
    subgraph RuntimeResolution["Runtime Resolution (layer=6)"]
        Resolved["'layers[6].mlp'"]
    end
    
    subgraph HookRegistration["Hook Registration"]
        FwdHook["register_forward_hook"]
        PreHook["register_forward_pre_hook"]
    end
    
    AP --> ModPath
    AP --> HType
    AP --> Optional
    
    ModPath --> Resolved
    
    HType --> FwdHook
    HType --> PreHook
```

### Structure

Each mapping entry is a tuple with 2-3 elements:

1. **Module Path Template** (str): Path with `%s` placeholder for layer number
   - Example: `"layers[%s].mlp"` → `"layers[6].mlp"` when layer=6
   - Example: `"model.layers[%s].self_attn.q_proj"` for models with wrapper

2. **Hook Type** (constant): Where to intercept computation
   - `CONST_INPUT_HOOK`: Use `register_forward_pre_hook`
   - `CONST_OUTPUT_HOOK`: Use `register_forward_hook`

3. **Subcomponent Function** (optional tuple): Extract specific component from module output
   - Format: `(function_name, config_key)`
   - Example: `(split_head_and_permute, "n_head")` for per-head interventions

### Example: OLMo2 Model

```python
# From pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-33
olmo2_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("layers[%s]", CONST_OUTPUT_HOOK),
    "mlp_activation": ("layers[%s].mlp.act_fn", CONST_OUTPUT_HOOK),
    "mlp_output": ("layers[%s].mlp", CONST_OUTPUT_HOOK),
    "attention_value_output": ("layers[%s].self_attn.o_proj", CONST_INPUT_HOOK),
    "head_attention_value_output": (
        "layers[%s].self_attn.o_proj", 
        CONST_INPUT_HOOK, 
        (split_head_and_permute, "n_head")
    ),
}
```

For models with language modeling heads, the base mapping is prefixed with `"model."`:

```python
# From pyvene/models/olmo2/modelings_intervenable_olmo2.py:58-60
olmo2_lm_type_to_module_mapping = {}
for k, v in olmo2_type_to_module_mapping.items():
    olmo2_lm_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]
```

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-73](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:12-60]()

---

## Dimension Mapping Dictionary

The `type_to_dimension_mapping` dictionary specifies the dimensionality of activations at each anchor point. Dimensions can be literal config keys or expressions.

```mermaid
graph TB
    subgraph AnchorDim["Anchor Point: 'mlp_activation'"]
        AD["mlp_activation"]
    end
    
    subgraph DimEntry["Dimension Entry (Tuple)"]
        ConfigKey["Config Key or Expression<br/>'intermediate_size'"]
    end
    
    subgraph ModelConfig["Model Config Object"]
        ConfigObj["config.intermediate_size = 11008<br/>config.hidden_size = 4096<br/>config.num_attention_heads = 32"]
    end
    
    subgraph Resolution["Dimension Resolution"]
        LookupKey["Lookup config.intermediate_size"]
        ComputeExpr["Compute 'hidden_size/num_attention_heads'<br/>= 4096/32 = 128"]
    end
    
    AD --> ConfigKey
    ConfigKey --> ConfigObj
    ConfigObj --> LookupKey
    ConfigObj --> ComputeExpr
```

### Structure

Each dimension entry is a tuple containing:

1. **Config Key or Expression** (str): 
   - Simple key: `"hidden_size"` → look up `config.hidden_size`
   - Expression: `"hidden_size/num_attention_heads"` → compute division
   - Meta key: `"n_head"` → look up another dimension mapping entry

### Example: OLMo2 Model

```python
# From pyvene/models/olmo2/modelings_intervenable_olmo2.py:36-54
olmo2_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "n_kv_head": ("num_key_value_heads",),
    "block_input": ("hidden_size",),
    "block_output": ("hidden_size",),
    "mlp_activation": ("intermediate_size",),
    "mlp_output": ("hidden_size",),
    "attention_value_output": ("hidden_size",),
    "head_attention_value_output": ("hidden_size/num_attention_heads",),
    "query_output": ("hidden_size",),
    "head_query_output": ("hidden_size/num_attention_heads",),
}
```

**Key patterns:**

- **Block-level**: `"hidden_size"` (e.g., 4096 for OLMo2-7B)
- **MLP activations**: `"intermediate_size"` (e.g., 11008 for OLMo2-7B)
- **Per-head**: `"hidden_size/num_attention_heads"` (e.g., 128 for 32-head model)
- **Meta dimensions**: `"n_head"` used in subcomponent functions

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:36-72](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:30-60]()

---

## Central Registry

The central registry in `intervenable_modelcard.py` maintains global dictionaries mapping HuggingFace model classes to their specific mapping dictionaries.

```mermaid
graph TB
    subgraph GlobalRegistry["Global Registry Variables"]
        TTM_Global["type_to_module_mapping<br/>Dict[Type, Dict]"]
        TTD_Global["type_to_dimension_mapping<br/>Dict[Type, Dict]"]
    end
    
    subgraph HFClasses["HuggingFace Model Classes"]
        GPT2Class["hf_models.gpt2.modeling_gpt2.GPT2LMHeadModel"]
        LlamaClass["hf_models.llama.modeling_llama.LlamaForCausalLM"]
        Qwen2Class["hf_models.qwen2.modeling_qwen2.Qwen2Model"]
        Olmo2Class["hf_models.olmo2.modeling_olmo2.Olmo2ForCausalLM"]
    end
    
    subgraph ModelMappings["Model-Specific Mappings"]
        GPT2Map["gpt2_lm_type_to_module_mapping"]
        LlamaMap["llama_lm_type_to_module_mapping"]
        Qwen2Map["qwen2_type_to_module_mapping"]
        Olmo2Map["olmo2_lm_type_to_module_mapping"]
    end
    
    TTM_Global --> GPT2Class
    TTM_Global --> LlamaClass
    TTM_Global --> Qwen2Class
    TTM_Global --> Olmo2Class
    
    GPT2Class --> GPT2Map
    LlamaClass --> LlamaMap
    Qwen2Class --> Qwen2Map
    Olmo2Class --> Olmo2Map
    
    TTD_Global --> GPT2Class
    TTD_Global --> LlamaClass
    TTD_Global --> Qwen2Class
    TTD_Global --> Olmo2Class
```

### Registry Structure

The registry is built in two steps:

1. **Import model-specific mappings:**
```python
# From pyvene/models/intervenable_modelcard.py:1-21
from .llama.modelings_intervenable_llama import *
from .mistral.modellings_intervenable_mistral import *
from .gpt2.modelings_intervenable_gpt2 import *
from .olmo2.modelings_intervenable_olmo2 import *
from .qwen3.modelings_intervenable_qwen3 import *
# ... 20+ more imports
```

2. **Register mappings by model class:**
```python
# From pyvene/models/intervenable_modelcard.py:51-95
type_to_module_mapping = {
    hf_models.gpt2.modeling_gpt2.GPT2LMHeadModel: gpt2_lm_type_to_module_mapping,
    hf_models.llama.modeling_llama.LlamaForCausalLM: llama_lm_type_to_module_mapping,
    hf_models.qwen2.modeling_qwen2.Qwen2Model: qwen2_type_to_module_mapping,
    hf_models.olmo2.modeling_olmo2.Olmo2ForCausalLM: olmo2_lm_type_to_module_mapping,
    # ... 30+ model classes
}

type_to_dimension_mapping = {
    hf_models.gpt2.modeling_gpt2.GPT2LMHeadModel: gpt2_lm_type_to_dimension_mapping,
    hf_models.llama.modeling_llama.LlamaForCausalLM: llama_lm_type_to_dimension_mapping,
    # ... matching entries
}
```

### Supported Model Classes

The registry currently supports **30+ model class types** across:

- **Transformer LMs**: GPT-2, GPT-Neo, GPT-NeoX, LLaMA, Mistral, Gemma, Gemma2, Qwen2, Qwen3, OLMo, OLMo2, ESM
- **Vision-Language**: BLIP (QA and ITM), LLaVA, MLLaMA
- **Custom Architectures**: Backpack-GPT2, MLP, GRU
- **Task-Specific**: Causal LM, Sequence Classification, Masked LM

Each base model typically has 2-3 variants (base, LM head, classification head) registered separately.

**Sources:** [pyvene/models/intervenable_modelcard.py:1-145]()

---

## Hook Type Constants

Hook types determine when interventions are applied during the forward pass.

| Constant | Value | Hook Function | Timing | Use Case |
|----------|-------|---------------|--------|----------|
| `CONST_INPUT_HOOK` | `"input"` | `register_forward_pre_hook` | Before module forward | Intervene on inputs (e.g., `attention_input`) |
| `CONST_OUTPUT_HOOK` | `"output"` | `register_forward_hook` | After module forward | Intervene on outputs (e.g., `mlp_output`) |

### Hook Registration Logic

```mermaid
graph TB
    subgraph MappingLookup["Mapping Lookup"]
        Anchor["Anchor: 'mlp_output'"]
        Entry["Entry: ('layers[%s].mlp', CONST_OUTPUT_HOOK)"]
    end
    
    subgraph HookSelection["Hook Type Selection"]
        CheckType{"Hook Type?"}
        OutputHook["CONST_OUTPUT_HOOK"]
        InputHook["CONST_INPUT_HOOK"]
    end
    
    subgraph Registration["Hook Registration"]
        RegOutput["register_forward_hook(hook_fn)"]
        RegInput["register_forward_pre_hook(hook_fn)"]
    end
    
    subgraph Execution["Execution Order"]
        PreHookExec["Pre-hook: receives inputs<br/>Can modify before forward"]
        Forward["Module forward pass"]
        PostHookExec["Post-hook: receives output<br/>Can modify after forward"]
    end
    
    Anchor --> Entry
    Entry --> CheckType
    CheckType -->|"output"| OutputHook
    CheckType -->|"input"| InputHook
    
    OutputHook --> RegOutput
    InputHook --> RegInput
    
    RegInput --> PreHookExec
    PreHookExec --> Forward
    Forward --> PostHookExec
    RegOutput --> PostHookExec
```

### Example Hook Usage

**Output Hook (most common):**
```python
# From olmo2_type_to_module_mapping
"mlp_output": ("layers[%s].mlp", CONST_OUTPUT_HOOK)
# Intervenes on MLP output after computation
```

**Input Hook (for pre-computation intervention):**
```python
"attention_value_output": ("layers[%s].self_attn.o_proj", CONST_INPUT_HOOK)
# Intervenes on values before output projection
```

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-33](), [pyvene/models/constants.py]()

---

## Subcomponent Functions

Some modules output complex structures (e.g., tuples, concatenated tensors). Subcomponent functions extract the relevant component for intervention.

```mermaid
graph LR
    subgraph ModuleOutput["Module Output"]
        RawOutput["Tuple or Concatenated Tensor<br/>e.g., (attn_out, key_values)"]
    end
    
    subgraph MappingEntry["Mapping with Subcomponent"]
        Path["'layers[%s].self_attn.o_proj'"]
        Hook["CONST_INPUT_HOOK"]
        SubComp["(split_head_and_permute, 'n_head')"]
    end
    
    subgraph Extraction["Subcomponent Extraction"]
        Function["split_head_and_permute(output, num_heads)"]
        DimLookup["n_head → num_attention_heads=32"]
    end
    
    subgraph Result["Extracted Component"]
        PerHead["Per-head tensor<br/>Shape: [batch, seq, n_head, head_dim]"]
    end
    
    RawOutput --> Function
    SubComp --> Function
    DimLookup --> Function
    Function --> PerHead
```

### Common Subcomponent Functions

| Function | Purpose | Used For |
|----------|---------|----------|
| `split_head_and_permute` | Split concatenated multi-head output into per-head tensors | `"head_query_output"`, `"head_key_output"`, `"head_value_output"` |
| `output_to_subcomponent` | Extract specific element from tuple output | Complex module outputs |

### Example: Per-Head Interventions

```python
# From pyvene/models/olmo2/modelings_intervenable_olmo2.py:24
"head_attention_value_output": (
    "layers[%s].self_attn.o_proj",
    CONST_INPUT_HOOK,
    (split_head_and_permute, "n_head")  # Third element: subcomponent function
)
```

**Process:**
1. Hook captures input to `o_proj` (concatenated attention values from all heads)
2. `split_head_and_permute` is called with `num_heads` from config
3. Output shape changes from `[batch, seq, hidden]` to `[batch, seq, n_head, head_dim]`
4. Intervention can target specific heads using `unit_locations={"head": [3, 7]}`

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:24-32](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:19-27]()

---

## Model File Structure

Each supported model has a dedicated directory with a `modelings_intervenable_*.py` file containing its mappings.

```
pyvene/models/
├── gpt2/
│   └── modelings_intervenable_gpt2.py
├── llama/
│   └── modelings_intervenable_llama.py
├── olmo2/
│   └── modelings_intervenable_olmo2.py
├── qwen3/
│   └── modelings_intervenable_qwen3.py
└── intervenable_modelcard.py  # Central registry
```

### Standard File Template

```python
# 1. Define base model mappings
{model}_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "mlp_output": ("layers[%s].mlp", CONST_OUTPUT_HOOK),
    # ... all anchor points
}

{model}_type_to_dimension_mapping = {
    "block_input": ("hidden_size",),
    "mlp_output": ("hidden_size",),
    # ... matching anchor points
}

# 2. Define LM head variant (adds "model." prefix)
{model}_lm_type_to_module_mapping = {}
for k, v in {model}_type_to_module_mapping.items():
    {model}_lm_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

{model}_lm_type_to_dimension_mapping = {model}_type_to_dimension_mapping

# 3. Define classifier variant (same structure)
{model}_classifier_type_to_module_mapping = {}
for k, v in {model}_type_to_module_mapping.items():
    {model}_classifier_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

{model}_classifier_type_to_dimension_mapping = {model}_type_to_dimension_mapping

# 4. Optional: Helper function to create model
def create_{model}(name="...", cache_dir=None, dtype=torch.bfloat16):
    config = AutoConfig.from_pretrained(name, cache_dir=cache_dir)
    model = AutoModelForCausalLM.from_pretrained(...)
    tokenizer = AutoTokenizer.from_pretrained(...)
    return config, tokenizer, model
```

### Example: Complete OLMo2 File

The OLMo2 integration follows this pattern exactly:

```python
# From pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-94

# Step 1: Base mappings
olmo2_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("layers[%s]", CONST_OUTPUT_HOOK),
    # ... 12 more anchor points
}

olmo2_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "block_input": ("hidden_size",),
    # ... 12 more dimensions
}

# Step 2: LM head variant
olmo2_lm_type_to_module_mapping = {}
for k, v in olmo2_type_to_module_mapping.items():
    olmo2_lm_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

# Step 3: Classifier variant (same pattern)
# Step 4: create_olmo2() helper function
```

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:1-95](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:1-78]()

---

## Runtime Resolution Process

When `IntervenableModel` initializes, it resolves abstract configurations to concrete hooks.

```mermaid
sequenceDiagram
    participant User
    participant Config as RepresentationConfig
    participant IM as IntervenableModel.__init__
    participant Registry as type_to_module_mapping
    participant Model as PyTorch Model
    
    User->>Config: Create config<br/>(layer=6, component='mlp_output')
    User->>IM: IntervenableModel(config, model)
    
    IM->>IM: model_type = type(model)
    IM->>Registry: lookup model_type
    Registry-->>IM: Return model's mappings
    
    IM->>Registry: lookup 'mlp_output'
    Registry-->>IM: ('layers[%s].mlp', CONST_OUTPUT_HOOK)
    
    IM->>IM: Replace %s with layer=6<br/>'layers[6].mlp'
    
    IM->>Model: Navigate to module<br/>model.layers[6].mlp
    Model-->>IM: Return module reference
    
    IM->>Model: register_forward_hook(hook_fn)
    Model-->>IM: Hook handle
    
    IM->>IM: Store hook for intervention
```

### Resolution Steps

1. **Model Type Identification:**
   ```python
   model_type = type(model)  # e.g., Olmo2ForCausalLM
   ```

2. **Mapping Lookup:**
   ```python
   module_mapping = type_to_module_mapping[model_type]
   dim_mapping = type_to_dimension_mapping[model_type]
   ```

3. **Anchor Resolution:**
   ```python
   anchor = "mlp_output"
   module_template, hook_type = module_mapping[anchor][:2]
   # ("layers[%s].mlp", CONST_OUTPUT_HOOK)
   ```

4. **Layer Substitution:**
   ```python
   layer = 6
   module_path = module_template.replace("%s", str(layer))
   # "layers[6].mlp"
   ```

5. **Module Navigation:**
   ```python
   module = model
   for part in ["layers", "6", "mlp"]:
       module = getattr(module, part) if not part.isdigit() 
                else module[int(part)]
   ```

6. **Hook Registration:**
   ```python
   if hook_type == CONST_OUTPUT_HOOK:
       handle = module.register_forward_hook(hook_function)
   else:  # CONST_INPUT_HOOK
       handle = module.register_forward_pre_hook(hook_function)
   ```

7. **Dimension Resolution:**
   ```python
   dim_key = dim_mapping[anchor][0]  # "hidden_size"
   dimension = getattr(model.config, dim_key)  # e.g., 4096
   ```

**Sources:** [pyvene/models/intervenable_modelcard.py:45-145](), [pyvene/models/intervenable_base.py]()

---

## Adding New Model Support

To add a new model architecture, create a new mapping file following this checklist:

### Step 1: Create Model Directory and File

```
pyvene/models/
└── {model_name}/
    ├── __init__.py
    └── modelings_intervenable_{model_name}.py
```

### Step 2: Define Module Mappings

Identify the model's module structure and map each anchor point:

```python
from ..constants import *

{model}_type_to_module_mapping = {
    "block_input": ("<path_to_block>[%s]", CONST_INPUT_HOOK),
    "block_output": ("<path_to_block>[%s]", CONST_OUTPUT_HOOK),
    "mlp_output": ("<path_to_mlp>[%s]", CONST_OUTPUT_HOOK),
    "attention_output": ("<path_to_attn>[%s]", CONST_OUTPUT_HOOK),
    # Add all relevant anchor points
}
```

**Key considerations:**
- Use `[%s]` for layer indexing (e.g., `"layers[%s]"`)
- Choose `CONST_INPUT_HOOK` or `CONST_OUTPUT_HOOK` based on when to intervene
- Add subcomponent functions for multi-head outputs

### Step 3: Define Dimension Mappings

```python
{model}_type_to_dimension_mapping = {
    "block_input": ("{config_key_for_hidden}",),
    "mlp_activation": ("{config_key_for_intermediate}",),
    "head_query_output": ("{hidden}/{num_heads}",),
    # Match all anchor points from module mapping
}
```

### Step 4: Create Model Variants

```python
# LM Head variant
{model}_lm_type_to_module_mapping = {}
for k, v in {model}_type_to_module_mapping.items():
    {model}_lm_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

{model}_lm_type_to_dimension_mapping = {model}_type_to_dimension_mapping

# Classifier variant (if applicable)
# Same pattern as LM head
```

### Step 5: Register in Central Registry

Edit `intervenable_modelcard.py`:

```python
# Add import
from .{model_name}.modelings_intervenable_{model_name} import *

# Add to type_to_module_mapping
type_to_module_mapping = {
    # ... existing entries
    hf_models.{model_name}.modeling_{model_name}.{ModelClass}: 
        {model}_type_to_module_mapping,
    # Add all variants (base, LM, classifier)
}

# Add to type_to_dimension_mapping (matching structure)
```

### Step 6: Test the Integration

Create a test file verifying:
- All anchor points resolve correctly
- Dimensions match model config
- Hooks fire during forward pass
- Interventions modify activations as expected

**Sources:** [pyvene/models/olmo2/modelings_intervenable_olmo2.py:1-95](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:1-78](), [pyvene/models/intervenable_modelcard.py:1-145]()

---

## Model-Specific Differences

While the mapping system provides uniformity, models differ in their internal structure:

| Model Family | Layer Path | Attention Structure | MLP Path | Notes |
|--------------|-----------|---------------------|----------|-------|
| GPT-2 | `h[%s]` | `attn.c_attn` (fused QKV) | `mlp` | Older HF convention |
| LLaMA/Mistral | `layers[%s]` | Separate `q_proj`, `k_proj`, `v_proj` | `mlp` | Modern architecture |
| OLMo2 | `layers[%s]` | Same as LLaMA | `mlp` with `act_fn` | ALiBi positional encoding |
| Qwen2/Qwen3 | `layers[%s]` | Grouped query attention | `mlp` | GQA with fewer KV heads |
| BLIP | `vision_model.encoder.layers[%s]` | Cross-modal attention | Different structure | Vision-language model |

### Handling Architectural Variations

**Grouped Query Attention (GQA):**
```python
# Qwen2 has fewer KV heads than Q heads
"head_key_output": ("layers[%s].self_attn.k_proj", CONST_OUTPUT_HOOK, 
                    (split_head_and_permute, "n_kv_head"))
"head_query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK,
                      (split_head_and_permute, "n_head"))

# Dimension mapping reflects this
"n_head": ("num_attention_heads",)      # e.g., 32
"n_kv_head": ("num_key_value_heads",)   # e.g., 8
```

**Fused vs Separate Projections:**
```python
# GPT-2: Fused QKV projection (c_attn)
"query_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, 
                 (select_q_from_qkv_fused,))

# LLaMA: Separate projections
"query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK)
```

**Model Wrapper Prefixes:**
```python
# Base model: direct access
"block_input": ("layers[%s]", CONST_INPUT_HOOK)

# LM head model: wrapped in .model
"block_input": ("model.layers[%s]", CONST_INPUT_HOOK)
```

**Sources:** [pyvene/models/gpt2/modelings_intervenable_gpt2.py](), [pyvene/models/llama/modelings_intervenable_llama.py](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py]()

---

# Page: Transformer Models

# Transformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/models/backpack_gpt2/modelings_intervenable_backpack_gpt2.py](pyvene/models/backpack_gpt2/modelings_intervenable_backpack_gpt2.py)
- [pyvene/models/blip/modelings_blip_itm.py](pyvene/models/blip/modelings_blip_itm.py)
- [pyvene/models/blip/modelings_intervenable_blip.py](pyvene/models/blip/modelings_intervenable_blip.py)
- [pyvene/models/blip/modelings_intervenable_blip_itm.py](pyvene/models/blip/modelings_intervenable_blip_itm.py)
- [pyvene/models/constants.py](pyvene/models/constants.py)
- [pyvene/models/gpt2/modelings_intervenable_gpt2.py](pyvene/models/gpt2/modelings_intervenable_gpt2.py)
- [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py](pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py)
- [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py](pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py)
- [pyvene/models/gru/modelings_intervenable_gru.py](pyvene/models/gru/modelings_intervenable_gru.py)
- [pyvene/models/llama/modelings_intervenable_llama.py](pyvene/models/llama/modelings_intervenable_llama.py)
- [pyvene/models/mlp/modelings_intervenable_mlp.py](pyvene/models/mlp/modelings_intervenable_mlp.py)
- [pyvene/models/qwen2/__init__.py](pyvene/models/qwen2/__init__.py)
- [pyvene/models/qwen2/modelings_intervenable_qwen2.py](pyvene/models/qwen2/modelings_intervenable_qwen2.py)

</details>



## Purpose and Scope

This page documents pyvene's support for transformer-based neural network architectures. It covers the specific implementations for popular transformer models including GPT-2, LLaMA, Qwen2, GPT-Neo, GPT-NeoX, and their variants. Each model is integrated through mapping dictionaries that translate abstract intervention anchor points to concrete module paths within HuggingFace model implementations.

For information about the general model integration system and how the mapping dictionaries work, see [Model Integration System](#4.1). For non-transformer architectures like BLIP, GRU, and MLP, see [Other Architectures](#4.3).

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:1-121](), [pyvene/models/llama/modelings_intervenable_llama.py:1-92](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:1-78]()

---

## Supported Transformer Architectures

The following table summarizes the transformer architectures currently supported by pyvene:

| Architecture | Base Module Prefix | Attention Mechanism | MLP Naming | Key Features |
|-------------|-------------------|---------------------|------------|--------------|
| GPT-2 | `h[%s]` | Fused QKV projection (`c_attn`) | `h[%s].mlp.act` | Original GPT architecture, single QKV projection |
| GPT-Neo | `h[%s]` | Separate Q/K/V projections | `h[%s].mlp.act` | Local+global attention patterns |
| GPT-NeoX | `layers[%s]` | Fused QKV (`query_key_value`) | `layers[%s].mlp.act` | Parallel attention/MLP, rotary embeddings |
| LLaMA | `layers[%s]` | Separate Q/K/V projections | `layers[%s].mlp.act_fn` | Grouped-query attention, RMSNorm |
| Qwen2 | `layers[%s]` | Separate Q/K/V projections | `layers[%s].mlp.act_fn` | Similar to LLaMA with modifications |
| Backpack-GPT2 | `transformer.h[%s]` | GPT-2 style | GPT-2 style | Adds sense network for interpretability |

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:16-33](), [pyvene/models/llama/modelings_intervenable_llama.py:16-32](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-28](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:16-32](), [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:16-32]()

---

## Mapping Dictionary Architecture

### Structure Overview

Each transformer model is defined by two core dictionaries that enable pyvene's model-agnostic intervention system:

```mermaid
graph TB
    subgraph "Abstract Layer"
        Anchors["Abstract Anchor Points<br/>block_input, mlp_output<br/>attention_input, etc."]
    end
    
    subgraph "Model-Specific Dictionaries"
        ModuleMap["{model}_type_to_module_mapping<br/>Dict[str, Tuple]"]
        DimMap["{model}_type_to_dimension_mapping<br/>Dict[str, Tuple[str]]"]
    end
    
    subgraph "Concrete Implementation"
        ModulePath["Module Path String<br/>layers[%s].self_attn.q_proj"]
        HookType["Hook Type Constant<br/>CONST_INPUT_HOOK or<br/>CONST_OUTPUT_HOOK"]
        Transform["Optional Transform<br/>split_head_and_permute"]
        DimConfig["Dimension Config<br/>hidden_size,<br/>num_attention_heads"]
    end
    
    subgraph "Runtime Resolution"
        ActualModule["Actual PyTorch Module<br/>model.layers[5].self_attn.q_proj"]
        Hook["Registered Hook<br/>register_forward_hook()"]
    end
    
    Anchors --> ModuleMap
    Anchors --> DimMap
    
    ModuleMap --> ModulePath
    ModuleMap --> HookType
    ModuleMap --> Transform
    
    DimMap --> DimConfig
    
    ModulePath --> ActualModule
    HookType --> Hook
    DimConfig --> ActualModule
```

**Diagram: Mapping Dictionary Architecture - From Abstract Anchors to Runtime Hooks**

The mapping system consists of:

1. **Module Mapping** (`type_to_module_mapping`): Maps anchor points to tuple `(module_path, hook_type, [transforms...])`
2. **Dimension Mapping** (`type_to_dimension_mapping`): Maps anchor points to tuple of config attribute names that define tensor dimensions

**Sources**: [pyvene/models/constants.py:1-17](), [pyvene/models/gpt2/modelings_intervenable_gpt2.py:16-57]()

---

### Module Mapping Structure

The `type_to_module_mapping` dictionary entries follow this format:

```python
{
    "anchor_point_name": (
        "module.path[%s].to.target",  # %s replaced with layer index
        CONST_INPUT_HOOK or CONST_OUTPUT_HOOK,  # Hook type
        (transform_function, config_key),  # Optional: output transformation
        (another_transform, config_key),   # Optional: additional transformations
    )
}
```

**Key Components**:
- **Module Path**: String with `[%s]` placeholder for layer index (e.g., `"layers[%s].self_attn.q_proj"`)
- **Hook Type**: Either `CONST_INPUT_HOOK` (pre-forward hook) or `CONST_OUTPUT_HOOK` (post-forward hook)
- **Transforms**: Optional tuple(s) specifying functions like `split_head_and_permute` to reshape outputs

**Example from LLaMA**:
```python
llama_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK),
    "head_query_output": (
        "layers[%s].self_attn.q_proj", 
        CONST_OUTPUT_HOOK, 
        (split_head_and_permute, "n_head")
    ),
}
```

**Sources**: [pyvene/models/llama/modelings_intervenable_llama.py:16-32](), [pyvene/models/constants.py:3-17]()

---

### Dimension Mapping Structure

The `type_to_dimension_mapping` dictionary specifies how to determine intervention dimensions from model configuration:

```python
{
    "anchor_point_name": (
        "config_attribute_name",  # Single attribute
        "fallback_expression",    # Optional fallback (e.g., "n_embd*4")
    )
}
```

**Example from Qwen2**:
```python
qwen2_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "n_kv_head": ("num_key_value_heads",),
    "block_input": ("hidden_size",),
    "mlp_activation": ("intermediate_size",),
    "head_attention_value_output": ("hidden_size/num_attention_heads",),
}
```

The system evaluates these expressions against the HuggingFace model config object to determine actual dimensions.

**Sources**: [pyvene/models/qwen2/modelings_intervenable_qwen2.py:30-48](), [pyvene/models/gpt2/modelings_intervenable_gpt2.py:36-57]()

---

## GPT-2 Architecture Family

### Module Path Patterns

GPT-2 models use the prefix `h[%s]` for transformer blocks and have a distinctive fused QKV projection:

```mermaid
graph LR
    subgraph "GPT-2 Module Hierarchy"
        Root["h[%s]<br/>(Transformer Block)"]
        
        ATTN["h[%s].attn<br/>(Attention Module)"]
        MLP["h[%s].mlp<br/>(MLP Module)"]
        
        C_ATTN["h[%s].attn.c_attn<br/>(Fused QKV Projection)"]
        C_PROJ["h[%s].attn.c_proj<br/>(Output Projection)"]
        ACT["h[%s].mlp.act<br/>(Activation Function)"]
        
        Root --> ATTN
        Root --> MLP
        ATTN --> C_ATTN
        ATTN --> C_PROJ
        MLP --> ACT
    end
```

**Diagram: GPT-2 Module Structure and Intervention Anchor Points**

### Key Characteristics

1. **Fused QKV Projection**: Q, K, V are computed by a single linear layer `c_attn`, requiring `split_three` transform
2. **Block Naming**: Uses `h[%s]` instead of `layers[%s]`
3. **Config Attributes**: Uses `n_embd` and `n_head` instead of `hidden_size` and `num_attention_heads`

**Example Mapping Entries**:
```python
gpt2_type_to_module_mapping = {
    "block_input": ("h[%s]", CONST_INPUT_HOOK),
    "attention_value_output": ("h[%s].attn.c_proj", CONST_INPUT_HOOK),
    "query_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 0)),
    "key_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 1)),
    "value_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 2)),
    "head_query_output": (
        "h[%s].attn.c_attn", 
        CONST_OUTPUT_HOOK, 
        (split_three, 0), 
        (split_head_and_permute, "n_head")
    ),
}
```

The `split_three` function extracts one of the three components (Q, K, or V) from the concatenated output at [pyvene/models/constants.py:16]().

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:16-57](), [pyvene/models/constants.py:16]()

---

### GPT-2 Variants and Model Creation

GPT-2 supports three model variants through different wrapper classes:

| Variant | Mapping Dictionary | Model Class | Use Case |
|---------|-------------------|-------------|----------|
| Base | `gpt2_type_to_module_mapping` | `GPT2Model` | Encoder-only, no prediction head |
| LM Head | `gpt2_lm_type_to_module_mapping` | `GPT2LMHeadModel` | Causal language modeling |
| Classifier | `gpt2_classifier_type_to_module_mapping` | `GPT2ForSequenceClassification` | Sequence classification tasks |

All LM and classifier variants add the `transformer.` prefix to the base module paths:

```python
gpt2_lm_type_to_module_mapping = {}
for k, v in gpt2_type_to_module_mapping.items():
    gpt2_lm_type_to_module_mapping[k] = (f"transformer.{v[0]}", ) + v[1:]
```

**Model Creation Function**:
The `create_gpt2_lm()` function at [pyvene/models/gpt2/modelings_intervenable_gpt2.py:88-103]() provides a convenient interface:

```python
def create_gpt2_lm(name="gpt2", config=None, cache_dir=None):
    """Creates a GPT2 LM, config, and tokenizer from the given name and revision"""
    from transformers import GPT2LMHeadModel, GPT2Tokenizer, GPT2Config
    
    tokenizer = GPT2Tokenizer.from_pretrained("gpt2")
    if config is None:
        config = GPT2Config.from_pretrained(name)
        config._attn_implementation = "eager"  # Force eager attention
        gpt = GPT2LMHeadModel.from_pretrained(name, config=config, cache_dir=cache_dir)
    else:
        config._attn_implementation = "eager"
        gpt = GPT2LMHeadModel(config=config)
    return config, tokenizer, gpt
```

Note: The function sets `_attn_implementation = "eager"` to ensure compatibility with hook-based interventions.

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:60-120]()

---

### GPT-Neo and GPT-NeoX

**GPT-Neo** and **GPT-NeoX** are variants with architectural differences:

```mermaid
graph TB
    subgraph "GPT-Neo Module Structure"
        NEO_ROOT["h[%s]"]
        NEO_ATTN["h[%s].attn"]
        NEO_Q["h[%s].attn.q_proj"]
        NEO_K["h[%s].attn.k_proj"]
        NEO_V["h[%s].attn.v_proj"]
        
        NEO_ROOT --> NEO_ATTN
        NEO_ATTN --> NEO_Q
        NEO_ATTN --> NEO_K
        NEO_ATTN --> NEO_V
    end
    
    subgraph "GPT-NeoX Module Structure"
        NEOX_ROOT["layers[%s]"]
        NEOX_ATTN["layers[%s].attention"]
        NEOX_QKV["layers[%s].attention.query_key_value<br/>(Fused, similar to GPT-2)"]
        NEOX_DENSE["layers[%s].attention.dense"]
        
        NEOX_ROOT --> NEOX_ATTN
        NEOX_ATTN --> NEOX_QKV
        NEOX_ATTN --> NEOX_DENSE
    end
```

**Diagram: GPT-Neo vs GPT-NeoX Attention Architecture**

**Key Differences**:
- **GPT-Neo**: Uses `h[%s]` prefix, separate Q/K/V projections (`q_proj`, `k_proj`, `v_proj`)
- **GPT-NeoX**: Uses `layers[%s]` prefix, fused QKV like GPT-2 but in `query_key_value` module
- **GPT-NeoX**: Note that Q/K/V output mappings are commented out in [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:26-31]() due to implementation complexities

**Sources**: [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:16-55](), [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:16-55]()

---

## LLaMA Architecture Family

### Module Structure and GQA Support

LLaMA models use the modern `layers[%s]` prefix and separate Q/K/V projections. A key feature is **Grouped Query Attention (GQA)** support:

```mermaid
graph TB
    subgraph "LLaMA Module Hierarchy"
        LAYER["layers[%s]<br/>(Decoder Layer)"]
        
        ATTN["layers[%s].self_attn<br/>(Self-Attention)"]
        Q["layers[%s].self_attn.q_proj<br/>(Query Projection)"]
        K["layers[%s].self_attn.k_proj<br/>(Key Projection)"]
        V["layers[%s].self_attn.v_proj<br/>(Value Projection)"]
        O["layers[%s].self_attn.o_proj<br/>(Output Projection)"]
        
        MLP["layers[%s].mlp<br/>(MLP Block)"]
        ACT["layers[%s].mlp.act_fn<br/>(Activation)"]
        
        LAYER --> ATTN
        LAYER --> MLP
        ATTN --> Q
        ATTN --> K
        ATTN --> V
        ATTN --> O
        MLP --> ACT
    end
    
    subgraph "GQA Configuration"
        N_HEAD["num_attention_heads<br/>(Query heads)"]
        N_KV["num_key_value_heads<br/>(K/V heads, usually fewer)"]
    end
    
    Q -.->|"uses"| N_HEAD
    K -.->|"uses"| N_KV
    V -.->|"uses"| N_KV
```

**Diagram: LLaMA Module Structure with Grouped Query Attention**

### Grouped Query Attention Mappings

LLaMA distinguishes between query heads and key-value heads in its dimension mappings:

```python
llama_type_to_module_mapping = {
    "query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK),
    "key_output": ("layers[%s].self_attn.k_proj", CONST_OUTPUT_HOOK),
    "value_output": ("layers[%s].self_attn.v_proj", CONST_OUTPUT_HOOK),
    "head_query_output": (
        "layers[%s].self_attn.q_proj", 
        CONST_OUTPUT_HOOK, 
        (split_head_and_permute, "n_head")
    ),
    "head_key_output": (
        "layers[%s].self_attn.k_proj", 
        CONST_OUTPUT_HOOK, 
        (split_head_and_permute, "n_kv_head")  # Note: uses n_kv_head
    ),
    "head_value_output": (
        "layers[%s].self_attn.v_proj", 
        CONST_OUTPUT_HOOK, 
        (split_head_and_permute, "n_kv_head")  # Note: uses n_kv_head
    ),
}

llama_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "n_kv_head": ("num_key_value_heads",),  # Separate dimension for K/V heads
    "head_query_output": ("hidden_size/num_attention_heads",),
    "head_key_output": ("hidden_size/num_attention_heads",),  # Per-head dimension
    "head_value_output": ("hidden_size/num_attention_heads",),
}
```

This allows interventions to target individual key/value heads in GQA configurations where `num_key_value_heads < num_attention_heads`.

**Sources**: [pyvene/models/llama/modelings_intervenable_llama.py:16-53]()

---

### LLaMA Model Creation

The `create_llama()` function at [pyvene/models/llama/modelings_intervenable_llama.py:74-92]() supports flexible instantiation:

```python
def create_llama(
    name="sharpbai/alpaca-7b-merged", 
    cache_dir=None, 
    dtype=torch.bfloat16, 
    config=None
):
    """Creates a LLaMA Causal LM model, config, and tokenizer"""
    from transformers import LlamaForCausalLM, LlamaTokenizer, LlamaConfig
    
    if config is None:
        config = LlamaConfig.from_pretrained(name, cache_dir=cache_dir)
        llama = LlamaForCausalLM.from_pretrained(
            name,
            config=config,
            cache_dir=cache_dir,
            torch_dtype=dtype,  # Default: bfloat16 to save memory
        )
        tokenizer = LlamaTokenizer.from_pretrained(name, cache_dir=cache_dir)
    else:
        llama = LlamaForCausalLM(config)
        tokenizer = LlamaTokenizer.from_pretrained(name, cache_dir=cache_dir)
    
    return config, tokenizer, llama
```

**Key Features**:
- Supports `dtype` parameter (default `torch.bfloat16`) for memory efficiency
- Can initialize from pretrained checkpoint or custom config
- Returns config, tokenizer, and model for use with `IntervenableModel`

**Sources**: [pyvene/models/llama/modelings_intervenable_llama.py:74-92]()

---

## Qwen2 Architecture

### Structure and Similarities to LLaMA

Qwen2 follows a nearly identical structure to LLaMA with minor differences:

```python
qwen2_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("layers[%s]", CONST_OUTPUT_HOOK),
    "mlp_activation": ("layers[%s].mlp.act_fn", CONST_OUTPUT_HOOK),
    "mlp_output": ("layers[%s].mlp", CONST_OUTPUT_HOOK),
    "attention_value_output": ("layers[%s].self_attn.o_proj", CONST_INPUT_HOOK),
    "query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK),
    "key_output": ("layers[%s].self_attn.k_proj", CONST_OUTPUT_HOOK),
    "value_output": ("layers[%s].self_attn.v_proj", CONST_OUTPUT_HOOK),
    # ... GQA support similar to LLaMA
}
```

The dimension mappings are identical to LLaMA, including GQA support with separate `num_attention_heads` and `num_key_value_heads`.

**Model Creation**:
```python
def create_qwen2(
    name="Qwen/Qwen2-7B-beta", 
    cache_dir=None, 
    dtype=torch.bfloat16
):
    """Creates a Causal LM model, config, and tokenizer"""
    from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
    
    config = AutoConfig.from_pretrained(name, cache_dir=cache_dir)
    tokenizer = AutoTokenizer.from_pretrained(name, cache_dir=cache_dir)
    model = AutoModelForCausalLM.from_pretrained(
        name,
        config=config,
        cache_dir=cache_dir,
        torch_dtype=dtype,
    )
    return config, tokenizer, model
```

**Sources**: [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-78]()

---

## Model Variants: Base, LM Head, and Classifier

### Variant Naming Pattern

All transformer models follow a consistent pattern for supporting different task heads:

```mermaid
graph TB
    subgraph "Base Model Mappings"
        BASE_MOD["{model}_type_to_module_mapping<br/>Direct module paths"]
        BASE_DIM["{model}_type_to_dimension_mapping<br/>Dimension configs"]
    end
    
    subgraph "LM Head Variant"
        LM_MOD["{model}_lm_type_to_module_mapping<br/>Adds 'model.' prefix"]
        LM_DIM["{model}_lm_type_to_dimension_mapping<br/>Same as base"]
        LM_CLASS["Model: {Model}ForCausalLM<br/>AutoModelForCausalLM"]
    end
    
    subgraph "Classifier Variant"
        CLS_MOD["{model}_classifier_type_to_module_mapping<br/>Adds 'model.' prefix"]
        CLS_DIM["{model}_classifier_type_to_dimension_mapping<br/>Same as base"]
        CLS_CLASS["Model: {Model}ForSequenceClassification"]
    end
    
    BASE_MOD -.->|"prefix with model."| LM_MOD
    BASE_MOD -.->|"prefix with model."| CLS_MOD
    BASE_DIM -.->|"reuse"| LM_DIM
    BASE_DIM -.->|"reuse"| CLS_DIM
    
    LM_MOD --> LM_CLASS
    CLS_MOD --> CLS_CLASS
```

**Diagram: Model Variant Pattern - Base, LM Head, and Classifier**

### Implementation Pattern

The pattern is consistent across GPT-2, LLaMA, Qwen2, etc.:

```python
# Base mappings define the core transformer structure
gpt2_type_to_module_mapping = {
    "block_input": ("h[%s]", CONST_INPUT_HOOK),
    "mlp_output": ("h[%s].mlp", CONST_OUTPUT_HOOK),
    # ...
}

# LM variant: add wrapper prefix
gpt2_lm_type_to_module_mapping = {}
for k, v in gpt2_type_to_module_mapping.items():
    gpt2_lm_type_to_module_mapping[k] = (f"transformer.{v[0]}", ) + v[1:]

# Classifier variant: same pattern
gpt2_classifier_type_to_module_mapping = {}
for k, v in gpt2_type_to_module_mapping.items():
    gpt2_classifier_type_to_module_mapping[k] = (f"transformer.{v[0]}", ) + v[1:]

# Dimension mappings are reused
gpt2_lm_type_to_dimension_mapping = gpt2_type_to_dimension_mapping
gpt2_classifier_type_to_dimension_mapping = gpt2_type_to_dimension_mapping
```

This pattern reflects how HuggingFace wraps base models with task-specific heads, where the core transformer is nested under a `model.` or `transformer.` attribute.

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:61-72](), [pyvene/models/llama/modelings_intervenable_llama.py:57-71](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:51-60]()

---

## Common Intervention Anchor Points

### Standard Anchor Points Across Transformers

The following table shows anchor points that are consistently available across all transformer models:

| Anchor Point | Description | Hook Type | Dimension | Use Case |
|-------------|-------------|-----------|-----------|----------|
| `block_input` | Input to transformer block | Input hook | `hidden_size` | Block-level interventions |
| `block_output` | Output of transformer block | Output hook | `hidden_size` | Block output modifications |
| `mlp_activation` | MLP activation function output | Output hook | `intermediate_size` | MLP activations steering |
| `mlp_output` | MLP block output | Output hook | `hidden_size` | MLP computation swap |
| `mlp_input` | MLP block input | Input hook | `hidden_size` | MLP input modifications |
| `attention_value_output` | Attention output projection input | Input hook | `hidden_size` | Post-attention interventions |
| `attention_output` | Attention module output | Output hook | `hidden_size` | Full attention output swap |
| `attention_input` | Attention module input | Input hook | `hidden_size` | Pre-attention interventions |
| `query_output` | Query projection output | Output hook | `hidden_size` | Query vector modifications |
| `key_output` | Key projection output | Output hook | `hidden_size` | Key vector modifications |
| `value_output` | Value projection output | Output hook | `hidden_size` | Value vector modifications |

### Head-Level Anchor Points

For multi-head attention interventions:

| Anchor Point | Description | Dimension | Transform Applied |
|-------------|-------------|-----------|-------------------|
| `head_attention_value_output` | Per-head attention values | `hidden_size/num_heads` | `split_head_and_permute` |
| `head_query_output` | Per-head queries | `hidden_size/num_heads` | `split_head_and_permute` |
| `head_key_output` | Per-head keys | `hidden_size/num_heads` or `hidden_size/num_kv_heads` | `split_head_and_permute` |
| `head_value_output` | Per-head values | `hidden_size/num_heads` or `hidden_size/num_kv_heads` | `split_head_and_permute` |

The `head_*` variants enable interventions on individual attention heads, which is useful for:
- Head-specific ablation studies
- Targeted causal tracing at head resolution
- Multi-head mechanistic interpretability

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:16-57](), [pyvene/models/llama/modelings_intervenable_llama.py:16-53](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-48]()

---

## Architecture Comparison Table

### Key Structural Differences

The following table highlights the key implementation differences between supported transformer architectures:

| Feature | GPT-2 | GPT-Neo | GPT-NeoX | LLaMA | Qwen2 |
|---------|-------|---------|----------|-------|-------|
| **Block Prefix** | `h[%s]` | `h[%s]` | `layers[%s]` | `layers[%s]` | `layers[%s]` |
| **QKV Style** | Fused (`c_attn`) | Separate projections | Fused (`query_key_value`) | Separate projections | Separate projections |
| **QKV Split** | `split_three` | None needed | Required (not implemented) | None needed | None needed |
| **Output Proj** | `c_proj` | `out_proj` | `dense` | `o_proj` | `o_proj` |
| **MLP Activation Path** | `mlp.act` | `mlp.act` | `mlp.act` | `mlp.act_fn` | `mlp.act_fn` |
| **GQA Support** | No | No | No | Yes (`num_key_value_heads`) | Yes (`num_key_value_heads`) |
| **Config Naming** | `n_embd`, `n_head` | `hidden_size`, `num_heads` | `hidden_size`, `num_attention_heads` | `hidden_size`, `num_attention_heads` | `hidden_size`, `num_attention_heads` |
| **Attention Weight Access** | Yes (`attn_dropout` input) | Possible | Possible | Not standard | Not standard |

### Transform Functions Required

Different architectures require different output transform functions:

```python
# From constants.py
split_three = lambda x, select_index: torch.chunk(x, 3, dim=-1)[select_index]
split_head_and_permute = lambda x, num_head: split_heads(x, num_head, x.shape[-1]//num_head)

def split_heads(tensor, num_heads, attn_head_size):
    """Splits hidden_size dim into attn_head_size and num_heads."""
    new_shape = tensor.size()[:-1] + (num_heads, attn_head_size)
    tensor = tensor.view(new_shape)
    return tensor.permute(0, 2, 1, 3)  # (batch, head, seq_length, head_features)
```

**GPT-2 Example** (fused QKV):
```python
"query_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 0)),
"head_query_output": (
    "h[%s].attn.c_attn", 
    CONST_OUTPUT_HOOK, 
    (split_three, 0),  # First: extract Q from QKV
    (split_head_and_permute, "n_head")  # Second: split into heads
),
```

**LLaMA Example** (separate projections):
```python
"query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK),
"head_query_output": (
    "layers[%s].self_attn.q_proj", 
    CONST_OUTPUT_HOOK, 
    (split_head_and_permute, "n_head")  # Only need head splitting
),
```

**Sources**: [pyvene/models/constants.py:8-17](), [pyvene/models/gpt2/modelings_intervenable_gpt2.py:27-32](), [pyvene/models/llama/modelings_intervenable_llama.py:26-31]()

---

## Usage Examples

### Intervening on GPT-2 Attention Heads

```python
from pyvene import IntervenableModel, IntervenableConfig, RepresentationConfig
from pyvene.models.gpt2.modelings_intervenable_gpt2 import create_gpt2_lm

# Load GPT-2
config, tokenizer, model = create_gpt2_lm(name="gpt2")

# Configure intervention on head 3 at layer 5
intervenable_config = IntervenableConfig(
    representations=[
        RepresentationConfig(
            layer=5,
            component="head_attention_value_output.3",  # Head index 3
            intervention_type="VanillaIntervention",
        )
    ]
)

# Create intervenable model
intervenable = IntervenableModel(intervenable_config, model)

# Run intervention
base = tokenizer("The cat sat on the", return_tensors="pt")
source = tokenizer("The dog sat on the", return_tensors="pt")
outputs = intervenable(base, sources=[source])
```

### Intervening on LLaMA MLP Activations

```python
from pyvene.models.llama.modelings_intervenable_llama import create_llama

# Load LLaMA
config, tokenizer, model = create_llama(
    name="meta-llama/Llama-2-7b-hf", 
    dtype=torch.bfloat16
)

# Configure subspace intervention on MLP activations
intervenable_config = IntervenableConfig(
    representations=[
        RepresentationConfig(
            layer=10,
            component="mlp_activation",
            low_rank_dimension=128,  # 128-dimensional subspace
            intervention_type="LowRankRotatedSpaceIntervention",
        )
    ]
)

intervenable = IntervenableModel(intervenable_config, model)
```

**Sources**: Example patterns derived from [pyvene/models/gpt2/modelings_intervenable_gpt2.py:88-103](), [pyvene/models/llama/modelings_intervenable_llama.py:74-92]()

---

## Extending with New Transformer Models

### Steps to Add a New Transformer Architecture

To add support for a new transformer model, create a new file following this pattern:

1. **Create mapping file**: `pyvene/models/{model_name}/modelings_intervenable_{model_name}.py`

2. **Define module mappings**:
```python
from ..constants import *

{model}_type_to_module_mapping = {
    "block_input": ("{path_to_block}[%s]", CONST_INPUT_HOOK),
    "attention_output": ("{path_to_attn}[%s]", CONST_OUTPUT_HOOK),
    # ... map all standard anchor points
}
```

3. **Define dimension mappings**:
```python
{model}_type_to_dimension_mapping = {
    "block_input": ("{config_attr_for_hidden_size}",),
    "n_head": ("{config_attr_for_num_heads}",),
    # ... map all dimension configs
}
```

4. **Create variants** (if model supports LM/classifier heads):
```python
{model}_lm_type_to_module_mapping = {}
for k, v in {model}_type_to_module_mapping.items():
    {model}_lm_type_to_module_mapping[k] = (f"{wrapper_prefix}.{v[0]}", ) + v[1:]
```

5. **Add creation function**:
```python
def create_{model}(name="default/model/path", cache_dir=None):
    from transformers import AutoModel, AutoTokenizer, AutoConfig
    config = AutoConfig.from_pretrained(name)
    tokenizer = AutoTokenizer.from_pretrained(name)
    model = AutoModel.from_pretrained(name, config=config, cache_dir=cache_dir)
    return config, tokenizer, model
```

6. **Register in model registry**: Add to `pyvene/models/intervenable_modelcard.py`

For detailed instructions on the full process, see [Adding New Models](#8.3).

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:1-121](), [pyvene/models/llama/modelings_intervenable_llama.py:1-92](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:1-78]()

---

# Page: Other Architectures

# Other Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [pyvene/models/README.md](pyvene/models/README.md)
- [pyvene/models/blip/modelings_blip_itm.py](pyvene/models/blip/modelings_blip_itm.py)
- [pyvene/models/blip/modelings_intervenable_blip.py](pyvene/models/blip/modelings_intervenable_blip.py)
- [pyvene/models/blip/modelings_intervenable_blip_itm.py](pyvene/models/blip/modelings_intervenable_blip_itm.py)
- [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py](pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py)
- [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py](pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py)
- [pyvene/models/gpt_oss/__init__.py](pyvene/models/gpt_oss/__init__.py)
- [pyvene/models/gpt_oss/modelings_intervenable_gpt_oss.py](pyvene/models/gpt_oss/modelings_intervenable_gpt_oss.py)
- [pyvene/models/gru/modelings_intervenable_gru.py](pyvene/models/gru/modelings_intervenable_gru.py)
- [pyvene/models/llama/modelings_intervenable_llama.py](pyvene/models/llama/modelings_intervenable_llama.py)
- [pyvene/models/mlp/modelings_intervenable_mlp.py](pyvene/models/mlp/modelings_intervenable_mlp.py)
- [tutorials/basic_tutorials/gpt-oss.ipynb](tutorials/basic_tutorials/gpt-oss.ipynb)
- [uv.lock](uv.lock)

</details>



## Overview

This page documents pyvene's support for non-transformer architectures. While standard transformer models (GPT-2, LLaMA, etc.) share a common structure with attention and MLP layers, other architectures require different intervention approaches:

- **Vision-Language Models (BLIP)**: Multimodal models with separate vision and text encoders
- **Recurrent Models (GRU)**: Sequential models with gated recurrent units and cell states
- **Simple Models (MLP)**: Feedforward networks without attention mechanisms
- **Custom Architectures**: Framework for adding support for new model types

These architectures demonstrate pyvene's flexibility in adapting to diverse neural network structures beyond the transformer paradigm.

## Architecture Comparison

The table below shows how intervention points differ across architecture types:

| Architecture | Key Intervention Points | Unique Features |
|--------------|------------------------|-----------------|
| **BLIP** | `text_encoder.encoder.layer[%s]`, `vision_model.encoder.layers[%s]`, `itm_head` | Separate vision/text pathways, cross-attention, multimodal outputs |
| **GRU** | `cells[%s]`, `reset_gate_output`, `update_gate_output`, `new_gate_output` | Sequential cell states, gating mechanisms, no attention |
| **MLP** | `h[%s]`, `mlp_activation` | Simple feedforward, no attention or recurrence |

Sources: [pyvene/models/blip/modelings_intervenable_blip.py:14-52](), [pyvene/models/gru/modelings_intervenable_gru.py:16-33](), [pyvene/models/mlp/modelings_intervenable_mlp.py:16-20]()

## Vision-Language Models: BLIP

BLIP (Bootstrapping Language-Image Pre-training) is a multimodal architecture with separate vision and text encoders. pyvene supports intervention on both modalities.

### BLIP Architecture Diagram

```mermaid
graph TD
    subgraph "BLIP Model Structure"
        PixelInput["pixel_values"] --> VisionModel["vision_model.encoder"]
        TextInput["input_ids"] --> TextEncoder["text_encoder.encoder"]
        
        VisionModel --> VLayer["layers[%s]"]
        VLayer --> VMlp["mlp"]
        VLayer --> VAttn["self_attn"]
        
        TextEncoder --> TLayer["layer[%s]"]
        TLayer --> TInter["intermediate"]
        TLayer --> TAttn["attention"]
        TLayer --> TOutput["output"]
        
        VLayer --> VProj["vision_proj"]
        TLayer --> TProj["text_proj"]
        
        VProj --> ITM["itm_head"]
        TProj --> ITM
        
        ITM --> Score["Image-Text Match Score"]
    end
```

### BLIP Intervention Points

The BLIP implementation defines intervention points for the text encoder pathway:

| Intervention Point | Module Path | Hook Type | Description |
|-------------------|-------------|-----------|-------------|
| `block_input` | `text_encoder.encoder.layer[%s]` | `CONST_INPUT_HOOK` | Input to encoder layer |
| `block_output` | `text_encoder.encoder.layer[%s]` | `CONST_OUTPUT_HOOK` | Output from encoder layer |
| `mlp_activation` | `text_encoder.encoder.layer[%s].intermediate.dense` | `CONST_OUTPUT_HOOK` | MLP activation |
| `mlp_output` | `text_encoder.encoder.layer[%s].output` | `CONST_OUTPUT_HOOK` | MLP final output |
| `mlp_input` | `text_encoder.encoder.layer[%s].intermediate` | `CONST_INPUT_HOOK` | MLP input |
| `attention_value_output` | `text_encoder.encoder.layer[%s].attention.output.dense` | `CONST_INPUT_HOOK` | Attention value output |
| `attention_output` | `text_encoder.encoder.layer[%s].attention.output` | `CONST_OUTPUT_HOOK` | Attention final output |
| `attention_input` | `text_encoder.encoder.layer[%s].attention` | `CONST_INPUT_HOOK` | Attention input |

Vision encoder intervention points are commented out in the current implementation but follow a similar structure targeting `vision_model.encoder.layers[%s]`.

Sources: [pyvene/models/blip/modelings_intervenable_blip.py:14-52]()

### BLIP Dimension Mappings

```python
blip_type_to_dimension_mapping = {
    "block_input": ("image_text_hidden_size",),
    "block_output": ("image_text_hidden_size",),
    "mlp_activation": ("projection_dim",),
    "mlp_output": ("image_text_hidden_size",),
    "mlp_input": ("image_text_hidden_size",),
    "attention_value_output": (
        "image_text_hidden_size/text_config.num_attention_heads",
    ),
    "attention_output": ("image_text_hidden_size",),
    "attention_input": ("image_text_hidden_size",),
}
```

Sources: [pyvene/models/blip/modelings_intervenable_blip.py:55-87]()

### Using BLIP with pyvene

```python
from pyvene.models.blip.modelings_intervenable_blip import create_blip
from pyvene import IntervenableModel, IntervenableConfig, RepresentationConfig

# Create BLIP model
config, processor, blip = create_blip("Salesforce/blip-vqa-base")

# Define intervention on text encoder layer 6
intervenable_config = IntervenableConfig(
    model_type=type(blip),
    representations=[
        RepresentationConfig(
            layer=6,
            component="mlp_output",
            unit="pos",
            max_number_of_units=1
        )
    ],
    intervention_types=VanillaIntervention
)

# Create intervenable model
intervenable = IntervenableModel(intervenable_config, blip)
```

Sources: [pyvene/models/blip/modelings_intervenable_blip.py:102-113]()

### BLIP ITM (Image-Text Matching)

pyvene also provides support for BLIP's image-text matching head through a wrapper class:

```python
# blip_itm_type_to_module_mapping includes:
{
    "itm_output": ("itm_head", CONST_OUTPUT_HOOK),
    # ... other text encoder points
}
```

The `BlipITMWrapper` class in [pyvene/models/blip/modelings_blip_itm.py:8-106]() provides a simplified interface for using BLIP with the ITM head, allowing interventions on the multimodal matching task.

Sources: [pyvene/models/blip/modelings_intervenable_blip_itm.py:14-96](), [pyvene/models/blip/modelings_blip_itm.py:8-106]()

## Recurrent Models: GRU

Gated Recurrent Units (GRUs) represent a fundamentally different architecture from transformers, using sequential processing with gated mechanisms instead of attention.

### GRU Architecture Diagram

```mermaid
graph TD
    subgraph "GRU Cell Structure"
        Input["x_t (Input)"] --> X2H["x2h (Input Linear)"]
        HiddenPrev["h_t-1 (Previous Hidden)"] --> H2H["h2h (Hidden Linear)"]
        
        X2H --> Split["Split into 3 gates"]
        H2H --> Split
        
        Split --> ResetGate["reset_gate"]
        Split --> UpdateGate["update_gate"]
        Split --> NewGate["new_gate"]
        
        ResetGate --> ResetAct["reset_act (Sigmoid)"]
        UpdateGate --> UpdateAct["update_act (Sigmoid)"]
        NewGate --> NewAct["new_act (Tanh)"]
        
        ResetAct --> Combine["Gate Combination"]
        UpdateAct --> Combine
        NewAct --> Combine
        HiddenPrev --> Combine
        
        Combine --> Output["h_t (Cell Output)"]
    end
```

### GRU Intervention Points

GRU models expose fine-grained intervention points for each gate and operation:

| Intervention Point | Module Path | Hook Type | Description |
|-------------------|-------------|-----------|-------------|
| `cell_input` | `cells[%s]` | `CONST_INPUT_HOOK` | Input to GRU cell |
| `cell_output` | `cells[%s]` | `CONST_OUTPUT_HOOK` | Output from GRU cell |
| `reset_gate_input` | `cells[%s].reset_act` | `CONST_INPUT_HOOK` | Reset gate before activation |
| `reset_gate_output` | `cells[%s].reset_act` | `CONST_OUTPUT_HOOK` | Reset gate after sigmoid |
| `update_gate_input` | `cells[%s].update_act` | `CONST_INPUT_HOOK` | Update gate before activation |
| `update_gate_output` | `cells[%s].update_act` | `CONST_OUTPUT_HOOK` | Update gate after sigmoid |
| `new_gate_input` | `cells[%s].new_act` | `CONST_INPUT_HOOK` | New gate before activation |
| `new_gate_output` | `cells[%s].new_act` | `CONST_OUTPUT_HOOK` | New gate after tanh |
| `x2h_output` | `cells[%s].x2h` | `CONST_OUTPUT_HOOK` | Input transformation (combined) |
| `h2h_output` | `cells[%s].h2h` | `CONST_OUTPUT_HOOK` | Hidden transformation (combined) |

The implementation also provides split versions for accessing individual gate outputs from the combined `x2h` and `h2h` projections:

```python
{
    "reset_x2h_output": ("cells[%s].x2h", CONST_OUTPUT_HOOK, (split_three, 0)),
    "update_x2h_output": ("cells[%s].x2h", CONST_OUTPUT_HOOK, (split_three, 1)),
    "new_x2h_output": ("cells[%s].x2h", CONST_OUTPUT_HOOK, (split_three, 2)),
    # Similar for h2h outputs
}
```

Sources: [pyvene/models/gru/modelings_intervenable_gru.py:16-53]()

### GRU Dimension Mappings

```python
gru_type_to_dimension_mapping = {
    "cell_input": ("h_dim",),
    "cell_output": ("h_dim",),
    "reset_gate_output": ("h_dim",),
    "update_gate_output": ("h_dim",),
    "new_gate_output": ("h_dim",),
    "x2h_output": ("h_dim*3",),  # Combined output for all gates
    "h2h_output": ("h_dim*3",),
    "reset_x2h_output": ("h_dim",),  # Split gate output
    # ... etc
}
```

Sources: [pyvene/models/gru/modelings_intervenable_gru.py:36-53]()

### GRU Model Variants

pyvene supports three GRU variants with different head types:

1. **Base GRU**: `gru_type_to_module_mapping` - Raw GRU model
2. **GRU with LM Head**: `gru_lm_type_to_module_mapping` - For language modeling
3. **GRU Classifier**: `gru_classifier_type_to_module_mapping` - For classification tasks

Each variant prefixes the base module paths with `gru.` to account for the wrapper structure:

```python
# gru_classifier_type_to_module_mapping adds "gru." prefix
for k, v in gru_type_to_module_mapping.items():
    gru_classifier_type_to_module_mapping[k] = (f"gru.{v[0]}", ) + v[1:]
```

Sources: [pyvene/models/gru/modelings_intervenable_gru.py:56-69]()

### Using GRU with pyvene

```python
from pyvene.models.gru.modelings_intervenable_gru import create_gru_classifier
from pyvene import IntervenableModel, IntervenableConfig, RepresentationConfig

# Create GRU classifier with custom config
from pyvene.models.gru.modelings_gru import GRUConfig
gru_config = GRUConfig(h_dim=128, num_layers=2, num_classes=3)

config, tokenizer, gru = create_gru_classifier(gru_config, tokenizer_name="gpt2")

# Define intervention on reset gate at cell 0
intervenable_config = IntervenableConfig(
    model_type=type(gru),
    representations=[
        RepresentationConfig(
            layer=0,
            component="reset_gate_output",
            unit="pos",
            max_number_of_units=1
        )
    ],
    intervention_types=VanillaIntervention
)

intervenable = IntervenableModel(intervenable_config, gru)
```

Sources: [pyvene/models/gru/modelings_intervenable_gru.py:98-111]()

## Adding Support for New Models

To add support for a new model architecture to PyVene, you need to:

1. Create a new module defining the mapping between abstract intervention points and concrete model components
2. Define dimension mappings for the model
3. Register the model in the global mapping dictionaries in `intervenable_modelcard.py`
4. Optionally, provide a helper function to create model instances

This is documented in the comment at the top of the `intervenable_modelcard.py` file:

```
"""
Below are functions that you need to modify if you add
a new model arch type in this library.

We put them in front so it is easier to keep track of
things that need to be changed.
"""
```

Sources: [pyvene/models/intervenable_modelcard.py:19-26]()

## Conclusion

PyVene provides comprehensive support for a wide range of model architectures beyond GPT-2 and LLaMA. The consistent intervention API allows users to apply the same intervention techniques across different architectures, making it easy to compare and analyze different models using the same experimental framework.

For model architectures not yet supported, the modular design makes it straightforward to extend PyVene with custom mappings for new models.

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb)
- [tutorials/basic_tutorials/Basic_Intervention.ipynb](tutorials/basic_tutorials/Basic_Intervention.ipynb)
- [tutorials/basic_tutorials/Nested_Intervention.ipynb](tutorials/basic_tutorials/Nested_Intervention.ipynb)
- [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb](tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb)

</details>



## Overview

This page provides an overview of tutorials and examples demonstrating how to use PyVene for model interventions. These examples showcase various features of the PyVene library, from basic interventions to advanced techniques like Directional Activation Subspaces (DAS) and intervention training.

PyVene tutorials are designed to progress from basic concepts to more complex applications. If you're looking for API documentation, see [API Reference](#6).

Sources: [README.md:12-28]()

## Available Tutorials

PyVene provides a range of tutorials covering different intervention techniques and use cases:

| Category | Tutorials | Description |
|----------|-----------|-------------|
| Basic Interventions | Basic Intervention | Examples of simple interventions on model activations |
| Subspace Interventions | Subspace Partition | Manipulating activations in specific subspaces |
| DAS (Directional Activation Subspace) | IOI with DAS, Boundless DAS | Finding and manipulating causal variables with DAS |
| Intervention Training | Intervention Training | Training intervention parameters to achieve specific behaviors |
| Model Analysis | Sparse Autoencoder, Voting Mechanism, Probing Gender | Using interventions for model analysis and interpretation |

### Tutorial Structure

```mermaid
flowchart TD
    A["Getting Started"] --> B["Basic Interventions"]
    B --> C["Subspace Interventions"]
    C --> D["DAS Interventions"]
    D --> E["Intervention Training"]
    B --> F["Model Analysis"]
    
    subgraph "Basic Concepts"
        A
        B
    end
    
    subgraph "Advanced Techniques"
        C
        D
        E
    end
    
    subgraph "Applications"
        F
    end
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:27-33]()

## Basic Intervention Examples

Basic interventions demonstrate how to perform simple manipulations of model activations, such as:

1. **Value Swapping**: Replacing activations from one input with activations from another
2. **Addition/Subtraction**: Modifying activations by adding or subtracting values
3. **Collecting Activations**: Extracting internal activations for analysis

These tutorials introduce the fundamental concepts of PyVene's intervention framework and show how to use the `IntervenableModel` class to wrap a PyTorch model and perform interventions.

### Example Intervention Flow

```mermaid
sequenceDiagram
    participant User
    participant PyVene
    participant Model
    
    User->>PyVene: Create IntervenableModel with base model
    User->>PyVene: Configure intervention points
    User->>PyVene: Prepare base and source inputs
    PyVene->>Model: Process base input
    PyVene->>Model: Process source input
    PyVene->>PyVene: Apply intervention at specified points
    PyVene->>User: Return intervened output
```

### Basic Intervention Utilities

PyVene provides several utility functions for working with interventions, including:

- `embed_to_distrib`: Convert embeddings to token distributions
- `top_vals`: Display top token probabilities
- `format_token`: Format tokens for display

Example usage:

```python
# Display top token probabilities
top_vals(tokenizer, result_distribution, n=5)

# Convert embedding to token distribution
token_distribution = embed_to_distrib(model, activation)
```

Sources: [pyvene/models/basic_utils.py:44-54](), [pyvene/models/basic_utils.py:119-129]()

## Subspace Intervention Examples

Subspace interventions allow for more targeted manipulations by operating on specific subspaces of the activation space. These tutorials demonstrate:

1. How to define subspaces in activation vectors
2. How to apply interventions to specific subspaces
3. How to analyze the effect of subspace interventions

### Subspace Configuration

```mermaid
graph TD
    A["Activation Vector"] --> B["Define Subspaces"]
    B --> C["Subspace 1 (e.g., semantic)"]
    B --> D["Subspace 2 (e.g., syntactic)"]
    B --> E["Subspace 3 (e.g., factual)"]
    
    C --> F["Apply Intervention"]
    D --> F
    E --> F
    
    F --> G["Analyze Results"]
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:872-876]()

## DAS (Directional Activation Subspace) Examples

DAS is an advanced technique that identifies meaningful directions in the activation space. These tutorials show:

1. How to find directional subspaces that correspond to specific features
2. How to intervene along these directions
3. How to use DAS for causal analysis

### DAS Intervention Process

```mermaid
graph LR
    A["Find Causal Direction"] --> B["Configure Low-Rank DAS"]
    B --> C["Apply Intervention"]
    C --> D["Measure Effect"]
    D --> E["Refine Direction"]
    E --> C
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:872-876]()

## Intervention Training Examples

The intervention training tutorials demonstrate how to train intervention parameters to achieve specific behaviors. This is a powerful technique for discovering causal mechanisms in models.

### Training Configuration Example

```python
# Create intervention config
config = single_d_low_rank_das_position_config(
    type(model), "block_output", layer_number, LowRankRotatedSpaceIntervention
)

# Initialize intervenable model
intervenable = IntervenableModel(config, model)

# Train the intervention
intervenable.train_alignment(
    train_dataloader=train_dataloader,
    compute_loss=compute_loss,
    compute_metrics=compute_metrics,
    inputs_collator=inputs_collator,
)
```

### Intervention Training Process

```mermaid
flowchart TD
    A["Define intervention config"] --> B["Create IntervenableModel"]
    B --> C["Prepare training data"]
    C --> D["Define loss function"]
    D --> E["Define metrics"]
    E --> F["Train intervention"]
    F --> G["Evaluate results"]
    
    subgraph "IntervenableModel Setup"
        A
        B
    end
    
    subgraph "Training Configuration"
        C
        D
        E
    end
    
    subgraph "Training Loop"
        F
        G
    end
```

The intervention training example demonstrates how to train a 1-dimensional DAS direction that can control a model's output. In this case, the tutorial shows training an intervention that can change a boolean output variable.

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:985-1011](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1028-1065](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1089-1095]()

## Detailed Example: Boolean Logic Program Intervention

The following example from the tutorials demonstrates how to train an intervention to manipulate a model trained on boolean logic problems.

### Problem Description

```mermaid
graph TD
    A["Input Program (Boolean Logic)"] --> B["Model Processing"]
    B --> C["Output (True/False)"]
    
    D["Intervention Training"] --> E["Learn DAS Direction"]
    E --> F["Apply Intervention at Layer 11"]
    F --> B
    
    G["Training Data"] --> D
    G --> H["Base Inputs"]
    G --> I["Source Inputs (alter output)"]
    H --> B
    I --> F
```

In this example, a GPT-2 model is fine-tuned to solve boolean logic problems like AND, OR operations. The intervention is trained to identify a single dimension in the activation space that can control the output (True/False) of the model.

### Training Results

The tutorial demonstrates that by learning a 1-dimensional subspace intervention at a specific layer, the model's output can be controlled with over 97% accuracy, showing the effectiveness of targeted interventions.

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:888-911](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1142-1144]()

## Code and Component Relations

The following diagram illustrates how the tutorials relate to the core components of PyVene:

```mermaid
graph TD
    subgraph "Tutorials"
        T1["Basic Intervention"]
        T2["Subspace Partition"]
        T3["Intervention Training"]
        T4["IOI with DAS"]
        T5["Boundless DAS"]
        T6["Sparse Autoencoder"]
    end
    
    subgraph "Core Components"
        C1["IntervenableModel"]
        C2["IntervenableConfig"]
        C3["RepresentationConfig"]
        C4["Intervention Types"]
    end
    
    subgraph "Utility Functions"
        U1["embed_to_distrib"]
        U2["top_vals"]
        U3["format_token"]
        U4["compute_loss"]
        U5["compute_metrics"]
    end
    
    T1 --> C1
    T1 --> C2
    T1 --> C4
    T1 --> U1
    T1 --> U2
    
    T2 --> C1
    T2 --> C3
    
    T3 --> C1
    T3 --> C2
    T3 --> C3
    T3 --> C4
    T3 --> U4
    T3 --> U5
    
    T4 --> C1
    T4 --> C4
    
    T5 --> C1
    T5 --> C4
    
    T6 --> C1
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:814-829](), [pyvene/models/basic_utils.py:44-54](), [pyvene/models/basic_utils.py:119-129]()

## Summary

The tutorials and examples in PyVene provide a comprehensive guide to understanding and using the library for model interventions. From basic concepts to advanced techniques, these tutorials demonstrate the power and flexibility of PyVene for model analysis, interpretation, and improvement.

The examples are designed to be practical and hands-on, showing real-world applications of intervention techniques. By following these tutorials, users can learn how to:

1. Perform basic interventions on model activations
2. Define and manipulate specific subspaces
3. Find and intervene along directional subspaces (DAS)
4. Train interventions to achieve specific behaviors
5. Use interventions for model analysis and interpretation

Sources: [README.md:12-28](), [tutorials/basic_tutorials/Intervention_Training.ipynb:27-33]()

---

# Page: Basic Tutorials

# Basic Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb)
- [tutorials/basic_tutorials/Basic_Intervention.ipynb](tutorials/basic_tutorials/Basic_Intervention.ipynb)
- [tutorials/basic_tutorials/Nested_Intervention.ipynb](tutorials/basic_tutorials/Nested_Intervention.ipynb)
- [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb](tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb)

</details>



This page provides step-by-step guidance for setting up basic interventions using pyvene. It covers simple interchange interventions (swapping activations between examples) and activation addition. For more advanced topics like subspace partitioning and nested interventions, see [Subspace and Nested Interventions](#5.2). For training interventions with DAS methodology, see [Distributed Alignment Search](#5.3).

## Core Concepts

Before diving into examples, understand the three fundamental components of any intervention:

| Component | Purpose | Key Parameters |
|-----------|---------|---------------|
| `RepresentationConfig` | Specifies *where* to intervene | `layer`, `component`, `unit`, `max_number_of_units` |
| `IntervenableConfig` | Configures the overall intervention setup | `model_type`, `representations`, `intervention_types` |
| `IntervenableModel` | Wraps the model and executes interventions | `config`, `model` |

**Sources:** [pyvene/models/configuration_intervenable_model.py](), [pyvene/models/intervenable_base.py]()

## Basic Intervention Workflow

```mermaid
graph LR
    Config["RepresentationConfig<br/>layer=9<br/>component='mlp_output'<br/>unit='pos'"]
    IConfig["IntervenableConfig<br/>representations=[config]<br/>intervention_types=VanillaIntervention"]
    IModel["IntervenableModel<br/>config, model"]
    Forward["Forward Pass<br/>base, sources, unit_locations"]
    Output["Output<br/>counterfactual_outputs"]
    
    Config --> IConfig
    IConfig --> IModel
    IModel --> Forward
    Forward --> Output
```

**Sources:** [tutorials/basic_tutorials/Basic_Intervention.ipynb:179-192]()

## Interchange Intervention Example

### Step 1: Define Intervention Configuration

To specify an intervention, create a `RepresentationConfig` defining the intervention location:

```python
def simple_position_config(model_type, component, layer):
    config = IntervenableConfig(
        model_type=model_type,
        representations=[
            RepresentationConfig(
                layer,              # layer number (0-11 for GPT-2)
                component,          # e.g., "mlp_output", "attention_input"
                "pos",              # intervention unit type
                1,                  # max number of units
            ),
        ],
        intervention_types=VanillaIntervention,
    )
    return config
```

The `component` parameter maps to abstract anchor points in the model registry. Common values:
- `"mlp_output"` - output of MLP layer
- `"attention_input"` - input to attention module
- `"attention_output"` - output of attention module
- `"block_output"` - output of entire transformer block

**Sources:** [tutorials/basic_tutorials/Basic_Intervention.ipynb:179-192](), [pyvene/models/configuration_intervenable_model.py]()

### Step 2: Create IntervenableModel

```python
config = simple_position_config(type(gpt), "mlp_output", layer_i)
intervenable = IntervenableModel(config, gpt)
```

The `IntervenableModel` automatically:
1. Registers PyTorch hooks at the specified module location
2. Sets up getter/setter hook pairs for activation caching
3. Instantiates the intervention object (`VanillaIntervention`)

**Sources:** [tutorials/basic_tutorials/Basic_Intervention.ipynb:211-212](), [pyvene/models/intervenable_base.py]()

### Step 3: Execute Intervention

```python
base = tokenizer("The capital of Spain is", return_tensors="pt")
sources = [tokenizer("The capital of Italy is", return_tensors="pt")]

_, counterfactual_outputs = intervenable(
    base, 
    sources, 
    {"sources->base": pos_i}
)
```

**Data Flow During Intervention:**

```mermaid
sequenceDiagram
    participant User
    participant IntervenableModel
    participant BaseModel
    participant Cache
    participant VanillaIntervention
    
    User->>IntervenableModel: forward(base, sources, unit_locations)
    IntervenableModel->>BaseModel: forward(sources)
    BaseModel->>Cache: getter_hook stores activations
    IntervenableModel->>BaseModel: forward(base)
    BaseModel->>Cache: setter_hook retrieves source activations
    Cache->>VanillaIntervention: apply swap at unit_locations
    VanillaIntervention->>BaseModel: return modified activations
    BaseModel->>IntervenableModel: final outputs
    IntervenableModel->>User: counterfactual_outputs
```

The `unit_locations` dictionary specifies intervention positions:
- `{"sources->base": 3}` - intervene at position 3
- `{"sources->base": ([[[2]]], [[[3]]])}` - more complex specification for batched interventions

**Sources:** [tutorials/basic_tutorials/Basic_Intervention.ipynb:214-216](), [pyvene/models/intervenable_base.py]()

### Complete Example: Path Patching

This example reproduces path patching analysis by systematically intervening at each layer and position:

```python
tokens = tokenizer.encode(" Madrid Rome")
data = []

for layer_i in range(gpt.config.n_layer):
    config = simple_position_config(type(gpt), "mlp_output", layer_i)
    intervenable = IntervenableModel(config, gpt)
    
    for pos_i in range(len(base.input_ids[0])):
        _, counterfactual_outputs = intervenable(
            base, sources, {"sources->base": pos_i}
        )
        distrib = embed_to_distrib(gpt, counterfactual_outputs.last_hidden_state)
        
        # Record probability of target tokens
        for token in tokens:
            data.append({
                "token": format_token(tokenizer, token),
                "prob": float(distrib[0][-1][token]),
                "layer": f"f{layer_i}",
                "pos": pos_i,
                "type": "mlp_output",
            })
```

This produces a heatmap showing which layer/position combinations are most influential for the prediction.

**Sources:** [tutorials/basic_tutorials/Basic_Intervention.ipynb:206-250]()

## Activation Addition

Instead of swapping activations between examples, you can add pre-computed vectors to model activations using `AdditionIntervention`.

### Configuration for Addition

```python
def activation_addition_position_config(model_type, intervention_type, n_layer):
    config = IntervenableConfig(
        model_type=model_type,
        representations=[
            RepresentationConfig(
                i,                 # layer
                intervention_type, # component
                "pos",             # intervention unit
                1,                 # max number of units
            )
            for i in range(n_layer)  # intervene at all layers
        ],
        intervention_types=AdditionIntervention,  # Not VanillaIntervention
    )
    return config
```

**Key difference:** `intervention_types=AdditionIntervention` instead of `VanillaIntervention`.

**Sources:** [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb:128-142]()

### Passing Pre-Computed Activations

Instead of passing source examples, pass activations directly via `source_representations`:

```python
# Extract word embedding for "Rome"
rome_token_id = tokenizer(" Rome")["input_ids"][0]
rome_embedding = gpt.wte(torch.tensor(rome_token_id)).unsqueeze(0).unsqueeze(0)

# Add this embedding to all MLP layers at last position
_, counterfactual_outputs = intervenable(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    unit_locations={"sources->base": 4},  # last position
    source_representations=rome_embedding,  # pre-computed vector
)
```

**Intervention Type Semantics:**

```mermaid
graph TB
    subgraph VanillaIntervention
        V1["base_activation[pos] = source_activation[pos]"]
    end
    
    subgraph AdditionIntervention
        A1["base_activation[pos] += source_activation[pos]"]
    end
    
    subgraph SubtractionIntervention
        S1["base_activation[pos] -= source_activation[pos]"]
    end
    
    style V1 fill:none,stroke:#333
    style A1 fill:none,stroke:#333
    style S1 fill:none,stroke:#333
```

This is useful for steering model behavior by adding concept vectors (e.g., from ROME, activation patching research).

**Sources:** [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb:221-262](), [pyvene/models/interventions.py]()

## Intervention at Different Components

The `component` parameter in `RepresentationConfig` determines which module to intervene on. The model registry system maps these to actual model modules:

**Component Mapping for GPT-2:**

```mermaid
graph TB
    AbstractComp["Abstract Component Names"]
    
    MLPOut["mlp_output<br/>→ h[i].mlp"]
    AttnIn["attention_input<br/>→ h[i].attn (pre-hook)"]
    AttnOut["attention_output<br/>→ h[i].attn (post-hook)"]
    BlockOut["block_output<br/>→ h[i]"]
    
    GPT2["GPT-2 Module Structure<br/>transformer.h[i].attn<br/>transformer.h[i].mlp"]
    
    AbstractComp --> MLPOut
    AbstractComp --> AttnIn
    AbstractComp --> AttnOut
    AbstractComp --> BlockOut
    
    MLPOut --> GPT2
    AttnIn --> GPT2
    AttnOut --> GPT2
    BlockOut --> GPT2
```

To intervene on attention input vs. MLP output:

```python
# Intervene on attention input
config_attn = simple_position_config(type(gpt), "attention_input", layer_i)

# Intervene on MLP output
config_mlp = simple_position_config(type(gpt), "mlp_output", layer_i)
```

**Sources:** [pyvene/models/gpt2/modelings_intervenable_gpt2.py](), [pyvene/models/intervenable_modelcard.py]()

## Subspace Interventions (Preview)

You can intervene on only part of the activation dimension by specifying `subspace_partition`:

```python
config = IntervenableConfig(
    model_type=model_type,
    representations=[
        RepresentationConfig(
            layer,
            "mlp_output",
            "pos",
            1,
            subspace_partition=[[0, 384], [384, 768]],  # split 768-dim into two
        )
    ],
    intervention_types=RotatedSpaceIntervention,
)

# Intervene only on first subspace
_, counterfactual_outputs = intervenable(
    base, sources, 
    {"sources->base": ([[[pos_i]]], [[[pos_i]]])},
    subspaces=[[[0]]],  # intervene on subspace 0 only
)
```

This is useful for testing hypotheses about which dimensions encode specific causal variables. For full details, see [Subspace and Nested Interventions](#5.2).

**Sources:** [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:119-177]()

## Common Patterns

### Multiple Interventions

To intervene at multiple layers simultaneously, include multiple `RepresentationConfig` objects:

```python
config = IntervenableConfig(
    representations=[
        RepresentationConfig(5, "mlp_output", "pos", 1),
        RepresentationConfig(8, "attention_output", "pos", 1),
    ],
    intervention_types=VanillaIntervention,
)
```

### Intervention Modes

The library supports two execution modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Parallel** (default) | Source forward pass, then base forward pass | Most common; faster |
| **Serial** | Interventions applied sequentially in single pass | Chained interventions |

Parallel mode is used in all basic tutorials.

**Sources:** [pyvene/models/intervenable_base.py]()

### Using Helper Functions

The library provides utilities for analyzing outputs:

```python
from pyvene import embed_to_distrib, top_vals, format_token

# Convert hidden states to token probability distribution
distrib = embed_to_distrib(model, hidden_states, logits=False)

# Show top-k predicted tokens
top_vals(tokenizer, distrib[0][-1], n=10)

# Format token for display (adds underscore for spaces)
format_token(tokenizer, token_id)  # " Rome" → "_Rome"
```

**Sources:** [pyvene/models/basic_utils.py](), [tutorials/basic_tutorials/Basic_Intervention.ipynb:82-83]()

## Summary

**Minimal working example:**

```python
from pyvene import IntervenableConfig, RepresentationConfig, IntervenableModel
from pyvene import VanillaIntervention

# 1. Configure intervention location
config = IntervenableConfig(
    model_type=type(model),
    representations=[RepresentationConfig(9, "mlp_output", "pos", 1)],
    intervention_types=VanillaIntervention,
)

# 2. Wrap model
intervenable = IntervenableModel(config, model)

# 3. Run intervention
_, outputs = intervenable(base, sources, {"sources->base": 3})
```

**Next steps:**
- [Subspace and Nested Interventions](#5.2) for dimension-specific interventions
- [Distributed Alignment Search](#5.3) for training interventions
- [API Reference](#7) for complete parameter documentation

**Sources:** [tutorials/basic_tutorials/Basic_Intervention.ipynb](), [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](), [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb]()

---

# Page: Subspace and Nested Interventions

# Subspace Interventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb)
- [tutorials/basic_tutorials/Basic_Intervention.ipynb](tutorials/basic_tutorials/Basic_Intervention.ipynb)
- [tutorials/basic_tutorials/Nested_Intervention.ipynb](tutorials/basic_tutorials/Nested_Intervention.ipynb)
- [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb](tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb)

</details>



This document provides information about performing interventions on specific partitions of neural network activation spaces using PyVene. Subspace interventions allow targeting different causal variables that may be encoded in separate regions of the activation space, enabling more precise analysis and modification of model behavior.

For information about basic interventions without subspace partitioning, see [Basic Interventions](#5.1).
For information about Directional Activation Subspace (DAS), see [DAS (Directional Activation Subspace)](#5.3).

## Concept Overview

Subspace interventions extend the intervention capabilities of PyVene by allowing users to partition the activation space and intervene only on specific partitions. This is based on the insight that different dimensions of neural network activation spaces often encode different aspects of information or represent different causal variables.

```mermaid
graph TD
    A["Full Activation Space (d dimensions)"] --> B["Subspace 1 (dimensions 0 to k-1)"]
    A --> C["Subspace 2 (dimensions k to d-1)"]
    
    B --> D["Intervention on Subspace 1 only"]
    C --> E["Intervention on Subspace 2 only"]
    
    D --> F["Modified Activation"]
    E --> F
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```
Title: Subspace Intervention Concept

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:27-34]()

By partitioning the activation space and performing targeted interventions, researchers can:

1. Test hypotheses about what information is encoded in different parts of the activation space
2. Modify specific aspects of model behavior while leaving others unchanged
3. Identify orthogonal causal variables within the model's representations

## Implementation in PyVene

PyVene implements subspace interventions through the `RepresentationConfig` class, which allows specifying a subspace partition as part of the intervention configuration.

```mermaid
graph LR
    A["IntervenableConfig"] --> B["RepresentationConfig"]
    B --> C["Layer Specification"]
    B --> D["Intervention Type"]
    B --> E["Intervention Unit"]
    B --> F["Subspace Partition"]
    
    F --> G["[[0, 384], [384, 768]]"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```
Title: Subspace Intervention Configuration Structure

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:118-135]()

### Configuring Subspace Interventions

To configure a subspace intervention, you provide a list of dimension ranges to the `subspace_partition` parameter in `RepresentationConfig`. Each range is a list of two integers specifying the start (inclusive) and end (exclusive) indices of the subspace.

Here's how to set up a configuration for subspace intervention:

```python
def simple_subspace_position_config(
    model_type, intervention_type, layer, subspace_partition=[[0, 384], [384, 768]]
):
    config = IntervenableConfig(
        model_type=model_type,
        representations=[
            RepresentationConfig(
                layer,  # layer
                intervention_type,  # repr intervention type
                "pos",  # intervention unit
                1,      # max number of unit
                subspace_partition=subspace_partition,
            )
        ],
        intervention_types=RotatedSpaceIntervention,
    )
    return config
```

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:118-135]()

### Performing Subspace Interventions

When performing an intervention with a subspace-partitioned configuration, you can specify which subspace to intervene on using the `subspaces` parameter in the intervention call.

```python
_, counterfactual_outputs = intervenable(
    base,
    sources,
    {"sources->base": ([[[pos_i]]], [[[pos_i]]])},
    subspaces=[[[0]]],  # Intervene only on the first subspace (0-383)
)
```

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:172-177]()

## Types of Models Supporting Subspace Interventions

Currently, subspace interventions are primarily supported for DAS-related interventions (such as `RotatedSpaceIntervention`), but the concept can be extended to other types of interventions.

```mermaid
graph TD
    A["Subspace Interventions"] --> B["DAS-Related Interventions"]
    B --> C["RotatedSpaceIntervention"]
    B --> D["LowRankRotatedSpaceIntervention"]
    B --> E["BoundlessRotatedSpaceIntervention"]
    
    A -.-> F["Future Extensions"]
    F -.-> G["VanillaIntervention with\nsubspace swapping"]
    F -.-> H["Other intervention types"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```
Title: Supported Intervention Types for Subspace Partitioning

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:109-110](), [tutorials/advanced_tutorials/tutorial_ioi_utils.py:40-44]()

## Example: Subspace Analysis of GPT-2

This example demonstrates using subspace interventions to analyze different partitions of the GPT-2 activation space, specifically for position-aligned tokens.

```mermaid
graph TB
    A["Base Input: 'The capital of Spain is'"] --> B["Model Layers (0-11)"]
    C["Source Input: 'The capital of Italy is'"] --> B
    
    B --> D["Layer i, MLP Output"]
    B --> E["Layer i, Attention Input"]
    
    D --> F{"Subspace Intervention\n(dimensions 0-383)"}
    E --> G{"Subspace Intervention\n(dimensions 0-383)"}
    
    F --> H["Analyze token probabilities\n(Madrid vs Rome)"]
    G --> H
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```
Title: Subspace Intervention Analysis for GPT-2

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:160-218]()

In this example, interventions are performed on the first subspace (dimensions 0-383) of both MLP output and attention input at different layers, and the effect on token probabilities is analyzed.

## Applications of Subspace Interventions

### Identifying Information Encoding

Subspace interventions can be used to determine which parts of the activation space encode specific information. For example, you might find that factual knowledge is primarily encoded in the first half of the activation dimensions, while stylistic information is encoded in the second half.

### Controlling Model Behavior

By intervening on specific subspaces, you can modify targeted aspects of model behavior while preserving others. This can be useful for:
- Correcting specific factual errors
- Adjusting certain biases
- Fine-tuning particular capabilities

### Directional Activation Subspace (DAS) Training

Subspace interventions are particularly useful in DAS training, where you can target specific subspaces for alignment with causal variables. This is demonstrated in the Boundless DAS tutorial.

Sources: [tutorials/advanced_tutorials/Boundless_DAS.ipynb:27-33](), [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:35-40]()

## Related PyVene Components

```mermaid
graph LR
    A["IntervenableModel"] --> B["Interventions"]
    B --> C["VanillaIntervention"]
    B --> D["RotatedSpaceIntervention"]
    D --> E["LowRankRotatedSpaceIntervention"]
    D --> F["BoundlessRotatedSpaceIntervention"]
    
    G["RepresentationConfig"] --> H["subspace_partition\nparameter"]
    H --> I["Defines dimension\npartitions"]
    
    I --> D
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```
Title: Relationship Between Subspace Interventions and PyVene Components

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:36-44](), [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:118-135]()

## Code Example: Configuring and Using Subspace Interventions

Below is a complete example of configuring and using subspace interventions:

```python
# Configuration with subspace partition
config = simple_subspace_position_config(
    type(gpt), "mlp_output", layer_i
)
intervenable = IntervenableModel(config, gpt)

# Set interchange dimension for the intervention
for k, v in intervenable.interventions.items():
    v.set_interchange_dim(768)

# Perform intervention on specific subspace
_, counterfactual_outputs = intervenable(
    base,
    sources,
    {"sources->base": ([[[pos_i]]], [[[pos_i]]])},
    subspaces=[[[0]]],  # Intervene only on first subspace
)

# Analyze results
distrib = embed_to_distrib(
    gpt, counterfactual_outputs.last_hidden_state, logits=False
)
```

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:172-177](), [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:192-198]()

## Summary

Subspace interventions provide a powerful tool for targeted analysis and modification of neural network behaviors. By partitioning the activation space and intervening on specific partitions, researchers can gain insights into how different aspects of information are encoded in the model's representations and can modify specific behaviors while preserving others.

This approach is particularly valuable for:
- Fine-grained causal analysis of neural networks
- Selective modification of model behavior
- Training models with directed alignment to specific causal variables

Sources: [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb:27-34](), [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:35-40]()

---

# Page: Distributed Alignment Search (DAS)

# Distributed Alignment Search (DAS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyvene/models/basic_utils.py](pyvene/models/basic_utils.py)
- [tutorials/advanced_tutorials/Boundless_DAS.ipynb](tutorials/advanced_tutorials/Boundless_DAS.ipynb)
- [tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb](tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb)
- [tutorials/advanced_tutorials/IOI_with_DAS.ipynb](tutorials/advanced_tutorials/IOI_with_DAS.ipynb)
- [tutorials/advanced_tutorials/tutorial_ioi_utils.py](tutorials/advanced_tutorials/tutorial_ioi_utils.py)
- [tutorials/basic_tutorials/Intervention_Training.ipynb](tutorials/basic_tutorials/Intervention_Training.ipynb)

</details>



This page documents Distributed Alignment Search (DAS), a methodology for training interventions to align with causal variables in neural networks. DAS enables researchers to discover where and how causal information is represented by training low-dimensional interventions that can produce targeted counterfactual behaviors.

For broader context, see [Intervention Types](#3), [Trainable Interventions](#3.2), [Subspace Operations](#3.3), and [Causal Tracing](#5.4).

## Core Concept: Training for Alignment

DAS is a training methodology that learns interventions to align with high-level causal variables. Unlike static interventions that swap fixed activations, DAS trains parameterized interventions (typically low-rank rotations) to identify the minimal subspace needed to control a specific causal variable.

The core idea is to:

1. **Define a causal variable** (e.g., "position of the correct name" in a sentence)
2. **Generate counterfactual training data** where this variable is systematically varied
3. **Train a low-dimensional intervention** to produce the correct counterfactual behavior
4. **Evaluate alignment** by testing on held-out examples

When an intervention successfully aligns, it reveals that the causal variable is represented in that low-dimensional subspace at that location in the model.

**DAS Training Process**

```mermaid
graph LR
    subgraph "DAS Methodology"
        A["Causal Variable<br/>(e.g., name position)"] --> B["Generate Counterfactual<br/>Training Data"]
        B --> C["Train Low-Rank<br/>Intervention"]
        C --> D["Intervention Parameters<br/>(rotation matrix)"]
        D --> E["Test on Held-Out<br/>Examples"]
        E --> F["Alignment Metrics<br/>(accuracy, IIA)"]
        F --> G["Discover Where Variable<br/>is Encoded"]
    end
```

Sources: [tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb:24-52](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-564]().

## The IOI Task

The Indirect Object Identification (IOI) task is a key benchmark for DAS analysis. In IOI, the model must predict the correct indirect object in sentences like:

**Prompt**: "When John and Mary went to the store, John gave a gift to"  
**Correct answer**: " Mary" (the other person, not the subject)

The task requires tracking which name appears in which position and using position information to select the correct completion. This makes it ideal for studying how models encode and use positional information about names.

**IOI Task Structure**

```mermaid
graph TD
    subgraph "IOI Sentence Structure"
        A["Name A in position 1"] --> C["Subject repeats<br/>(duplicate name)"]
        B["Name B in position 2"] --> C
        C --> D["Model must predict<br/>the OTHER name"]
        D --> E["Requires encoding<br/>name positions"]
    end
```

DAS can discover:
- Which layers encode the "position of the correct name" variable
- How this information flows through the network
- Which attention heads are critical for the task

Sources: [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:128-142](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:72-210]().

## Implementation in PyVene

DAS uses trainable intervention classes that learn low-dimensional rotations of activation space.

**DAS Intervention Types**

| Intervention Type | Description | Use Case |
|------------------|-------------|----------|
| `LowRankRotatedSpaceIntervention` | Learns orthogonal rotation to low-dimensional subspace | Standard DAS alignment |
| `BoundlessRotatedSpaceIntervention` | Adds learnable boundary parameters | Discovering threshold/boundary checks |

The key implementation function is `find_variable_at` [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864](), which:

1. Creates counterfactual training datasets using `PromptDistribution.sample_das()`
2. Initializes an `IntervenableModel` with the DAS intervention type
3. Trains the intervention parameters using gradient descent
4. Evaluates alignment on held-out test data

**DAS Implementation Architecture**

```mermaid
graph TD
    subgraph "DAS Training Pipeline"
        A["PromptDistribution"] --> B["sample_das()"]
        B --> C["PatchingDataset<br/>(base, source, labels)"]
        C --> D["IntervenableModel<br/>with LowRankRotatedSpaceIntervention"]
        D --> E["Training Loop<br/>(optimize rotation)"]
        E --> F["Evaluation<br/>(test accuracy)"]
        F --> G["Alignment Results<br/>per layer/position"]
    end
```

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:273-333](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:493-516](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-564]().

## Training DAS Interventions

Training a DAS intervention involves three key steps:

### 1. Create Counterfactual Dataset

Generate pairs of examples where the causal variable differs:

```python
# From PromptDistribution.sample_das()
D_train = train_distribution.sample_das(
    tokenizer=tokenizer,
    base_patterns=["ABB", "BAB"],      # Base examples
    source_patterns=["ABB", "BAB"],    # Source examples (vary variable)
    labels="position",                  # Align to position variable
    samples_per_combination=50
)
```

The `PatchingDataset` contains:
- `base`: Clean examples
- `source`: Examples with varied causal variable
- `patched_answer_tokens`: Expected output after intervention

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:376-454]().

### 2. Configure DAS Intervention

Set up the intervention configuration:

```python
config = IntervenableConfig(
    model_type=type(model),
    representations=[
        RepresentationConfig(
            layer,                                    # Target layer
            "block_output",                           # Component to intervene on
            "pos",                                    # Unit (position-level)
            low_rank_dimension=1,                     # Typically 1 for DAS
        ),
    ],
    intervention_types=LowRankRotatedSpaceIntervention,
)
intervenable = IntervenableModel(config, model)
intervenable.disable_model_gradients()  # Only train intervention
```

**Key Parameters**:
- `layer`: Which transformer layer to intervene at
- `low_rank_dimension`: Dimensionality of learned subspace (typically 1)
- `unit`: Granularity - `"pos"` for position-level, `"h.pos"` for head+position

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:494-516](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:626-653]().

### 3. Optimization Loop

Train the rotation matrix to align with the causal variable:

```python
optimizer = torch.optim.Adam(
    intervenable.get_trainable_parameters(), 
    lr=0.01
)

for epoch in range(n_epochs):
    for batch in train_dataloader:
        # Run intervention
        _, counterfactual_outputs = intervenable(
            {"input_ids": batch["input_ids"]},
            [{"input_ids": batch["source_input_ids"]}],
            {"sources->base": [[aligning_pos] * b_s]}
        )
        
        # Compute loss on counterfactual predictions
        loss = calculate_loss(
            counterfactual_outputs.logits, 
            batch["labels"]
        )
        
        loss.backward()
        optimizer.step()
```

The loss measures how well the intervention produces the expected counterfactual behavior.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:677-756]().

## Evaluating Alignment

After training, DAS evaluates how well the intervention aligns with the causal variable by measuring performance on held-out test data.

### Alignment Metrics

**Intervention-Induced Accuracy (IIA)**: The primary metric is accuracy on counterfactual predictions:

```python
def compute_metrics(eval_preds, eval_labels):
    total_count = 0
    correct_count = 0
    for eval_pred, eval_label in zip(eval_preds, eval_labels):
        actual_test_labels = eval_label
        pred_test_labels = torch.argmax(eval_pred[:, -1], dim=-1)
        correct_labels = actual_test_labels == pred_test_labels
        total_count += len(correct_labels)
        correct_count += correct_labels.sum().tolist()
    accuracy = round(correct_count / total_count, 2)
    return {"accuracy": accuracy}
```

High accuracy indicates the intervention successfully controls the causal variable.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:461-478](). [tutorials/advanced_tutorials/Boundless_DAS.ipynb:434-444]().

### Interpreting Results

The `find_variable_at` function returns alignment results for each (layer, position) combination:

```python
results = find_variable_at(
    gpt2, tokenizer,
    positions=[13, 14, 15, 16, 17],  # Token positions to test
    layers=list(range(12)),           # All layers
    stream="block_output",            # Residual stream
    aligning_variable="position"      # Variable to align with
)
# Returns: list of dicts with 'pos', 'layer', 'acc', 'stream'
```

High accuracy at specific layers reveals where the causal variable is encoded. For IOI:
- Early layers: Low alignment (information not yet computed)
- Middle layers: High alignment (position information encoded)
- Late layers: Variable alignment (information may be transformed)

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864](). [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:240-248]().

## The `find_variable_at` Function

The `find_variable_at` function [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864]() is the primary interface for DAS analysis. It systematically scans layers and positions to discover where causal variables are represented.

**Function Flow**

```mermaid
graph TD
    A["find_variable_at"] --> B["Create train/test datasets<br/>with varied causal variable"]
    B --> C["Loop over positions × layers"]
    C --> D["Create IntervenableConfig<br/>for (layer, position)"]
    D --> E["Initialize IntervenableModel"]
    E --> F["Training loop<br/>(optimize rotation)"]
    F --> G["Evaluation on test set"]
    G --> H["Record accuracy"]
    H --> I{More positions/layers?}
    I -->|Yes| C
    I -->|No| J["Return results DataFrame"]
```

**Key Parameters**:
- `positions`: List of token positions to test (e.g., `[13, 14, 15]`)
- `layers`: List of layers to test (e.g., `list(range(12))`)
- `stream`: Component to intervene on (e.g., `"block_output"`, `"mlp_output"`)
- `aligning_variable`: Which variable to align with (`"position"` or `"name"`)
- `low_rank_dimension`: Dimensionality of subspace (typically 1)

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864]().

## DAS Variants

### Basic DAS

Standard DAS using `LowRankRotatedSpaceIntervention` to learn a low-rank rotation matrix. The intervention has trainable parameters:
- Rotation matrix components (low-rank factorization)
- Applied at specified layer and position

Typical dimensionality is 1 (single direction), but can be higher for more complex variables.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:494-516](). [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:240-248]().

### Boundless DAS

Extends basic DAS with learnable boundary parameters for discovering threshold checks. Uses `BoundlessRotatedSpaceIntervention` which adds:
- `intervention_boundaries`: Learnable boundary parameters
- Temperature scheduling for training stability

**Boundless DAS Loss Function**:
```python
def calculate_boundless_das_loss(logits, labels, intervenable):
    loss = calculate_loss(logits, labels)
    for k, v in intervenable.interventions.items():
        boundary_loss = 2.0 * v.intervention_boundaries.sum()
    loss += boundary_loss
    return loss
```

The boundary regularization encourages sparse, interpretable boundaries.

**Training Setup**:
```python
optimizer_params = []
for k, v in intervenable.interventions.items():
    optimizer_params += [{"params": v.rotate_layer.parameters()}]
    optimizer_params += [{"params": v.intervention_boundaries, "lr": 0.5}]

# Temperature annealing for sigmoid boundaries
temperature_schedule = torch.linspace(50.0, 0.1, total_steps)
intervenable.set_temperature(temperature_schedule[step])
```

Useful for tasks involving numerical comparisons or range checks.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:519-524](). [tutorials/advanced_tutorials/Boundless_DAS.ipynb:419-458](). [tutorials/advanced_tutorials/Boundless_DAS.ipynb:504-541]().

### Path Patching with DAS

Combines DAS with path patching to analyze information flow along specific computational paths. The `path_patching_config` function [tutorials/advanced_tutorials/tutorial_ioi_utils.py:867-892]() creates configurations that:

1. Apply DAS intervention at one layer
2. Restore original activations at downstream layers
3. Isolate the contribution of specific paths

This variant reveals not just where variables are encoded, but how they flow through the network.

**DAS Variant Comparison**

| Variant | Intervention Type | Key Feature | Use Case |
|---------|------------------|-------------|----------|
| Basic DAS | `LowRankRotatedSpaceIntervention` | Learn rotation matrix | Find where variables are encoded |
| Boundless DAS | `BoundlessRotatedSpaceIntervention` | + learnable boundaries | Discover threshold checks |
| Path Patching + DAS | Multiple interventions | Isolate paths | Analyze information flow |

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:867-892](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:895-1023]().

## Example: IOI with DAS

The IOI task tutorial [tutorials/advanced_tutorials/IOI_with_DAS.ipynb]() demonstrates the complete DAS workflow:

### Step 1: Check Factual Performance

First, verify the model can solve the task:

```python
# Test accuracy on IOI task
train_distribution = PromptDistribution(
    names=NAMES[:len(NAMES)//2],
    objects=OBJECTS[:len(OBJECTS)//2],
    places=PLACES[:len(PLACES)//2],
    templates=TEMPLATES_PATH
)

D_train = train_distribution.sample_das(
    tokenizer=tokenizer,
    base_patterns=["ABB", "BAB"],
    source_patterns=["ABB", "BAB"],
    labels="position",
    samples_per_combination=50
)

# Evaluate: GPT-2 achieves ~91% accuracy
```

Sources: [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:143-201]().

### Step 2: Localize Position Information

Use `find_variable_at` to discover where position information is encoded:

```python
block_out_data = find_variable_at(
    gpt2, tokenizer,
    positions=[13, 14, 15, 16, 17],   # Positions to scan
    layers=[i for i in range(12)],    # All layers
    stream="block_output",             # Residual stream
    aligning_variable="position",     # Align to position info
    debug=True
)
```

Results show:
- Layers 0-3: Low alignment (~0.5 accuracy)
- Layers 4-8: High alignment (~0.85-0.92 accuracy) 
- Layers 9-11: Variable alignment

This reveals that position information is primarily encoded in middle layers.

Sources: [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:240-248]().

### Step 3: Analyze Name Information

Similarly, analyze where name identity (not just position) is encoded:

```python
name_data = find_variable_at(
    gpt2, tokenizer,
    positions=[13, 14, 15, 16, 17],
    layers=[i for i in range(12)],
    stream="block_output",
    aligning_variable="name",  # Align to name identity
    debug=True
)
```

This shows different layers encode different aspects of the task.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:544-572]().

## Example: Boundless DAS for Price Tags

The Boundless DAS tutorial [tutorials/advanced_tutorials/Boundless_DAS.ipynb]() demonstrates discovering boundary checks in a price tagging task:

### Task Setup

Model must verify if a price is within range. Training data contains boundary checks.

Sources: [tutorials/advanced_tutorials/Boundless_DAS.ipynb:27-30]().

### Training Boundless DAS

```python
config = IntervenableConfig(
    model_type=type(llama),
    representations=[
        RepresentationConfig(
            15,  # layer
            "block_output",
            low_rank_dimension=1,
        ),
    ],
    intervention_types=BoundlessRotatedSpaceIntervention
)

# Train with boundary loss
for step, inputs in enumerate(train_dataloader):
    _, counterfactual_outputs = intervenable(
        {"input_ids": inputs["input_ids"]},
        [{"input_ids": inputs["source_input_ids"]}],
        {"sources->base": 80}  # Intervene at position 80
    )
    
    loss = calculate_boundless_das_loss(
        counterfactual_outputs.logits, 
        inputs["labels"], 
        intervenable
    )
```

The learned boundaries reveal the threshold values the model uses for decision-making.

Sources: [tutorials/advanced_tutorials/Boundless_DAS.ipynb:386-541]().

## Loss Functions for DAS

### Standard DAS Loss

Measures how well the intervention produces correct counterfactual predictions:

```python
criterion = torch.nn.CrossEntropyLoss()

def calculate_loss(logits, labels):
    shift_logits = logits[..., -1, :].contiguous()  # Last token prediction
    shift_labels = labels.contiguous()
    shift_logits = shift_logits.view(-1, vocab_size)
    shift_labels = shift_labels.view(-1)
    shift_labels = shift_labels.to(shift_logits.device)
    loss = criterion(shift_logits, shift_labels)
    return loss
```

The loss is computed on the model's predictions after the intervention has been applied. Low loss indicates the intervention successfully controls the causal variable.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:481-491](). [tutorials/advanced_tutorials/tutorial_ioi_utils.py:745-751]().

### Boundless DAS Loss

Adds boundary regularization to encourage sparse, interpretable boundaries:

```python
def calculate_boundless_das_loss(logits, labels, intervenable):
    # Task loss (counterfactual accuracy)
    loss = calculate_loss(logits, labels)
    
    # Boundary regularization (encourages sparsity)
    for k, v in intervenable.interventions.items():
        boundary_loss = 2.0 * v.intervention_boundaries.sum()
    loss += boundary_loss
    
    return loss
```

The regularization term penalizes large boundary parameters, encouraging the model to use minimal boundaries. The coefficient (2.0) balances task performance with boundary sparsity.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:519-524](). [tutorials/advanced_tutorials/Boundless_DAS.ipynb:461-476]().

## Performance Considerations

When using DAS, consider:

1. **Computational cost**: Training DAS interventions requires optimizer steps, which can be expensive for large models.
2. **Number of layers/positions**: Scanning many layers and positions increases computational requirements.
3. **Low-rank dimension**: Usually 1 is sufficient, but higher dimensions may capture more complex causal variables.
4. **Temperature scheduling**: For Boundless DAS, temperature scheduling is important for training stability.

## Integration with PyVene

DAS is fully integrated with PyVene's intervention framework:

```mermaid
graph TD
    subgraph "DAS in PyVene Architecture"
        A["Neural Network Model"]
        B["IntervenableModel"]
        C["IntervenableConfig"]
        D["RepresentationConfig"]
        
        A --> B
        C --> B
        D --> C
        
        E["LowRankRotatedSpaceIntervention"] --> B
        F["BoundlessRotatedSpaceIntervention"] --> B
        
        B --> G["find_variable_at utility"]
        B --> H["with_path_patch_find_variable_at utility"]
        
        G --> I["Identify causal variables"]
        H --> J["Path patching with DAS"]
    end
```

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:36-44](). [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:83-94]().

## Summary

DAS (Directional Activation Subspace) is a powerful technique in PyVene for finding and manipulating causal variables in neural networks. It identifies low-dimensional directional subspaces that encode important causal factors, enabling targeted interventions for analyzing model behavior.

The main variants (basic DAS, Boundless DAS, and Path Patching with DAS) offer flexibility for different analysis needs, from locating information encoding to discovering boundary checks and analyzing information flow.

---

# Page: Causal Tracing and Path Patching

# Causal Tracing and Path Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/advanced_tutorials/Boundless_DAS.ipynb](tutorials/advanced_tutorials/Boundless_DAS.ipynb)
- [tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb](tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb)
- [tutorials/advanced_tutorials/IOI_with_DAS.ipynb](tutorials/advanced_tutorials/IOI_with_DAS.ipynb)
- [tutorials/advanced_tutorials/tutorial_ioi_utils.py](tutorials/advanced_tutorials/tutorial_ioi_utils.py)

</details>



This document covers causal tracing and path patching methodologies for understanding information flow in neural networks. These techniques use targeted interventions to identify which components and layers are causally responsible for specific model behaviors. The primary use cases are localization studies (identifying where information is stored) and causal attribution (determining which pathways matter for outputs).

## Overview

Causal tracing and path patching are intervention-based techniques that answer questions like:
- Where in the network is specific information (e.g., entity names, numerical values) stored?
- Which computational pathways are necessary for a task?
- How does information flow from early layers to later layers?

**Key Methodologies:**

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| **Causal Tracing** | Identify which positions/layers contain causal information | Use `VanillaIntervention` to swap activations between clean and corrupted runs |
| **Path Patching** | Isolate specific computational pathways | Intervene at one layer, restore clean activations at subsequent layers |
| **DAS Localization** | Find low-dimensional causal subspaces | Use `LowRankRotatedSpaceIntervention` with alignment training |

```mermaid
flowchart LR
    subgraph "Causal Tracing"
        A["Clean Run"] --> B["Extract Activations"]
        C["Corrupted Run"] --> D["Extract Activations"]
        B --> E["VanillaIntervention:\nSwap at Layer L"]
        D --> E
        E --> F["Measure Output\nChange"]
    end
    
    subgraph "Path Patching"
        G["Intervene at Layer L"] --> H["Restore at Layers\nL+1 to N"]
        H --> I["Isolate Path\nThrough L"]
    end
    
    subgraph "DAS Localization"
        J["LowRankRotatedSpaceIntervention"] --> K["Train Alignment"]
        K --> L["Find Causal\nSubspace"]
    end
```

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864](), [tutorials/advanced_tutorials/tutorial_ioi_utils.py:867-892]()

## Basic Causal Tracing with Vanilla Interventions

Causal tracing uses activation swapping to identify which components causally influence outputs. The basic approach:

1. Run a **clean** forward pass with correct inputs
2. Run a **corrupted** forward pass with modified inputs
3. **Intervene** by swapping activations from clean to corrupted at specific locations
4. Measure how much the intervention restores correct behavior

```mermaid
flowchart TB
    subgraph "Clean Run"
        A["Input: 'Mary and John went to store.\nMary gave a gift to'"] --> B["Layer 0"]
        B --> C["..."]
        C --> D["Layer L"]
        D --> E["..."]
        E --> F["Output: 'John'"]
    end
    
    subgraph "Corrupted Run"
        G["Input: 'Alice and Bob went to store.\nAlice gave a gift to'"] --> H["Layer 0"]
        H --> I["..."]
        I --> J["Layer L"]
        J --> K["..."]
        K --> L["Output: 'Bob'"]
    end
    
    subgraph "Intervention"
        M["VanillaIntervention at Layer L"] --> N["Swap Clean Activations\ninto Corrupted Run"]
        J --> M
        D --> M
        N --> O["Continue Forward"]
        O --> P["Output: 'John'?"]
    end
    
    style P fill:#fff,stroke:#333
```

**Implementation Pattern:**

```python
config = IntervenableConfig(
    model_type=type(model),
    representations=[
        RepresentationConfig(
            layer=layer_idx,
            component="block_output",
            intervention_type=VanillaIntervention
        )
    ]
)
intervenable = IntervenableModel(config, model)

# Run intervention
_, intervened_outputs = intervenable(
    base={"input_ids": corrupted_inputs},
    sources=[{"input_ids": clean_inputs}],
    unit_locations={"sources->base": position_idx}
)
```

The accuracy recovery indicates how much causal information about the correct answer is stored at that layer/position.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864](), [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:1-250]()

## Path Patching Methodology

Path patching isolates specific computational pathways by intervening at an early layer and then **restoring** clean activations at all subsequent layers. This reveals whether information must flow through the intervened component.

**Core Idea:** If intervening at layer L with restoration at L+1...N recovers performance, then the path through layer L is causally important.

```mermaid
flowchart LR
    subgraph "Standard Path Patching"
        A["Layer L:\nIntervene with\nLowRankRotatedSpace"] --> B["Layer L+1:\nRestore with\nVanillaIntervention"]
        B --> C["Layer L+2:\nRestore with\nVanillaIntervention"]
        C --> D["...\nRestore"]
        D --> E["Layer N:\nRestore with\nVanillaIntervention"]
    end
    
    F["Trainable\nSubspace at L"] --> A
    G["Clean Activations\nfor Restoration"] --> B
    G --> C
    G --> D
    G --> E
```

**Implementation in `path_patching_config`:**

The function at [tutorials/advanced_tutorials/tutorial_ioi_utils.py:867-892]() creates a configuration with:
- One trainable intervention (`LowRankRotatedSpaceIntervention`) at the target layer
- Multiple restoration interventions (`VanillaIntervention`) at all subsequent layers

```python
def path_patching_config(
    layer, last_layer, low_rank_dimension,
    component="attention_output", unit="pos"
):
    # Intervening component (trainable)
    intervening_component = [{
        "layer": layer, 
        "component": component, 
        "unit": unit, 
        "group_key": 0,
        "intervention_type": LowRankRotatedSpaceIntervention,
        "low_rank_dimension": low_rank_dimension,
    }]
    
    # Restoring components (vanilla swaps)
    restoring_components = []
    if not component.startswith("mlp_"):
        restoring_components += [{
            "layer": layer, 
            "component": "mlp_output", 
            "group_key": 1,
            "intervention_type": VanillaIntervention,
        }]
    
    # Restore all subsequent layers
    for i in range(layer+1, last_layer):
        restoring_components += [
            {
                "layer": i, 
                "component": "attention_output", 
                "group_key": 1, 
                "intervention_type": VanillaIntervention
            },
            {
                "layer": i, 
                "component": "mlp_output", 
                "group_key": 1,
                "intervention_type": VanillaIntervention
            }
        ]
    
    config = IntervenableConfig(
        intervening_component + restoring_components
    )
    return config, len(restoring_components)
```

**Usage Pattern:**

During training, provide both source activations (for the trained intervention) and base activations (for restoration):

```python
_, counterfactual_outputs = intervenable(
    {"input_ids": base_inputs["input_ids"]},
    [
        {"input_ids": source_inputs["input_ids"]},  # Group 0: Intervention
        {"input_ids": base_inputs["input_ids"]}     # Group 1: Restoration
    ],
    {
        "sources->base": (
            [[[position]] * batch_size] + [[[position]] * batch_size] * num_restores,
            [[[position]] * batch_size] + [[[position]] * batch_size] * num_restores,
        )
    },
)
```

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:867-892](), [tutorials/advanced_tutorials/tutorial_ioi_utils.py:895-1069]()

## Localization with DAS

Distributed Alignment Search (DAS) uses trainable low-rank interventions to find causal subspaces. Unlike vanilla causal tracing, DAS learns which directions in activation space encode specific variables.

**Key Function: `find_variable_at`**

The function at [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864]() implements DAS-based localization:

```mermaid
flowchart TB
    A["find_variable_at"] --> B["Sample Training Data:\nClean/Corrupted Pairs"]
    B --> C["For Each Layer/Position:\nCreate IntervenableModel"]
    C --> D["Single-Direction\nLowRankRotatedSpace\nIntervention"]
    D --> E["Train Loop:\nOptimize Rotation Matrix"]
    E --> F["Evaluate on Test Set:\nMeasure Accuracy"]
    F --> G["Return Localization Heatmap"]
    
    H["IntervenableConfig with\nRepresentationConfig"] --> D
    I["Optimizer on\nget_trainable_parameters"] --> E
```

**Configuration for Single-Direction DAS:**

```python
def single_d_low_rank_das_position_config(
    model_type,
    intervention_type,
    layer,
    intervention_types,
    low_rank_dimension=1,
    num_unit=1,
    head_level=False,
):
    config = IntervenableConfig(
        model_type=model_type,
        representations=[
            RepresentationConfig(
                layer,
                intervention_type,
                "pos" if not head_level else "h.pos",
                num_unit,
                low_rank_dimension=low_rank_dimension,
            ),
        ],
        intervention_types=intervention_types,
    )
    return config
```

**Training Loop Pattern:**

```python
intervenable = IntervenableModel(config, model)
intervenable.disable_model_gradients()  # Only train intervention

optimizer = torch.optim.Adam(
    intervenable.get_trainable_parameters(), 
    lr=0.01
)

for epoch in range(n_epochs):
    for batch in dataloader:
        _, counterfactual_outputs = intervenable(
            {"input_ids": base_inputs["input_ids"]},
            [{"input_ids": source_inputs["input_ids"]}],
            {"sources->base": ([[[position]] * batch_size], 
                              [[[position]] * batch_size])}
        )
        
        loss = calculate_loss(counterfactual_outputs.logits, labels)
        loss.backward()
        optimizer.step()
        intervenable.set_zero_grad()
```

The resulting accuracy heatmap shows which layer/position combinations encode the target variable.

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:494-516](), [tutorials/advanced_tutorials/tutorial_ioi_utils.py:527-864]()

## Case Study: IOI Task Localization

The Indirect Object Identification (IOI) task is a standard benchmark for causal tracing. Given a sentence like "Mary and John went to the store. Mary gave John a gift. Mary gave a gift to", the model must predict "John".

**Task Structure:**

```mermaid
flowchart LR
    A["Name A"] --> C["First Mention"]
    B["Name B"] --> C
    C --> D["Second Mention:\nName A or Name B"]
    D --> E["Context: Action"]
    E --> F["Predict:\nOther Name"]
    
    G["Position Variables:\nABB or BAB pattern"] --> H["Name Position Info"]
    I["Name Identity Variables"] --> J["Name Identity Info"]
    H --> F
    J --> F
```

**Localization Experiment:**

The `find_variable_at` function scans across layers and positions to find where position information is stored:

```python
# Scan layers 0-11 at positions 13-17 (near end of sequence)
block_out_data = find_variable_at(
    gpt2,
    tokenizer,
    positions=[13, 14, 15, 16, 17],
    layers=[i for i in range(12)],
    stream="block_output",
    aligning_variable="position",
    debug=True,
)
```

**Data Generation Pattern:**

The `PromptDistribution.sample_das` method generates training data:

```python
D_train = train_distribution.sample_das(
    tokenizer=tokenizer,
    base_patterns=["ABB", "BAB"],        # Both name orderings
    source_patterns=["ABB", "BAB"],      # Swap between them
    labels="position",                    # Align on position info
    samples_per_combination=50,
)
```

This creates pairs where:
- Base: "Mary and John went... Mary gave..."
- Source: "John and Mary went... John gave..."
- Target: Predict based on source's position pattern

Sources: [tutorials/advanced_tutorials/IOI_with_DAS.ipynb:143-202](), [tutorials/advanced_tutorials/tutorial_ioi_utils.py:574-599]()

## Comparing Vanilla, DAS, and Boundless DAS

Three approaches with increasing sophistication:

| Method | Intervention Type | Use Case | Training Required |
|--------|------------------|----------|-------------------|
| **Vanilla Causal Tracing** | `VanillaIntervention` | Quick localization, identify important layers | No |
| **DAS Localization** | `LowRankRotatedSpaceIntervention` | Find causal subspaces, more precise than vanilla | Yes (10-20 epochs) |
| **Boundless DAS** | `BoundlessRotatedSpaceIntervention` | Learn sparse boundaries within subspaces | Yes (with boundary loss) |
| **Path Patching** | Mixed (trainable + vanilla) | Isolate specific computational paths | Yes (with restoration) |

**Boundless DAS Extension:**

Boundless DAS adds learnable boundaries to control which dimensions are active:

```python
config = IntervenableConfig(
    model_type=type(model),
    representations=[
        RepresentationConfig(
            layer=layer,
            component="block_output",
            low_rank_dimension=1,
        ),
    ],
    intervention_types=BoundlessRotatedSpaceIntervention,
)
```

The training loop includes a boundary regularization term:

```python
def calculate_boundless_das_loss(logits, labels, intervenable):
    loss = calculate_loss(logits, labels)
    for k, v in intervenable.interventions.items():
        boundary_loss = 2.0 * v.intervention_boundaries.sum()
    loss += boundary_loss
    return loss
```

Temperature scheduling controls the sparsity of learned boundaries:

```python
temperature_schedule = torch.linspace(
    temperature_start=50.0, 
    temperature_end=0.1, 
    target_total_step
)
intervenable.set_temperature(temperature_schedule[total_step])
```

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:519-524](), [tutorials/advanced_tutorials/Boundless_DAS.ipynb:387-476]()

## Practical Implementation Patterns

**Multi-Position Intervention:**

To intervene across multiple positions simultaneously:

```python
# Config with num_unit specifying number of positions
config = IntervenableConfig(
    model_type=type(model),
    representations=[
        RepresentationConfig(
            layer=layer,
            component="block_output",
            unit="pos",
            num_unit=len(positions),  # e.g., 3 positions
            low_rank_dimension=1,
        ),
    ],
    intervention_types=LowRankRotatedSpaceIntervention,
)

# Intervention with list of positions
_, outputs = intervenable(
    {"input_ids": base_inputs},
    [{"input_ids": source_inputs}],
    {
        "sources->base": (
            [positions * batch_size],  # e.g., [[1,2,3]] * 16
            [positions * batch_size],
        )
    }
)
```

**Head-Level Intervention:**

To intervene on specific attention heads:

```python
config = IntervenableConfig(
    model_type=type(model),
    representations=[
        RepresentationConfig(
            layer=layer,
            component="attention_output",
            unit="h.pos",  # Head and position
            num_unit=len(heads),
        ),
    ],
    intervention_types=LowRankRotatedSpaceIntervention,
)

# Specify both heads and positions
_, outputs = intervenable(
    {"input_ids": base_inputs},
    [{"input_ids": source_inputs}],
    {
        "sources->base": (
            [[[heads] * batch_size, [[position]] * batch_size]],
            [[[heads] * batch_size, [[position]] * batch_size]],
        )
    }
)
```

Sources: [tutorials/advanced_tutorials/tutorial_ioi_utils.py:636-645](), [tutorials/advanced_tutorials/tutorial_ioi_utils.py:707-717]()

## Summary

PyVene's causal analysis capabilities provide a powerful framework for understanding information flow in neural networks. By modeling causal relationships, generating controlled datasets, and applying targeted interventions, researchers can identify which components of a model are causally responsible for specific behaviors or predictions. This approach bridges the gap between black-box neural networks and interpretable causal models, enabling more precise attribution and analysis of model behaviors.

---

# Page: Advanced Research Applications

# Advanced Research Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/advanced_tutorials/IOI_with_Mask_Intervention.ipynb](tutorials/advanced_tutorials/IOI_with_Mask_Intervention.ipynb)
- [tutorials/advanced_tutorials/MQNLI.ipynb](tutorials/advanced_tutorials/MQNLI.ipynb)
- [tutorials/advanced_tutorials/Probing_Gender.ipynb](tutorials/advanced_tutorials/Probing_Gender.ipynb)
- [tutorials/advanced_tutorials/Voting_Mechanism.ipynb](tutorials/advanced_tutorials/Voting_Mechanism.ipynb)
- [tutorials/advanced_tutorials/tutorial_price_tagging_utils.py](tutorials/advanced_tutorials/tutorial_price_tagging_utils.py)
- [tutorials/basic_tutorials/tutorial_intervention_training_utils.py](tutorials/basic_tutorials/tutorial_intervention_training_utils.py)

</details>



## Purpose and Scope

This page documents advanced research methodologies and experimental patterns enabled by pyvene. These techniques extend beyond basic intervention setup (see [Basic Tutorials](#5.1)) and standard DAS alignment (see [Distributed Alignment Search](#5.3)) to address complex research questions about neural network behavior, including:

- **Voting mechanisms** when multiple intervention sites produce conflicting signals
- **Causal probing** to distinguish correlational from causal understanding
- **Hierarchical compositional reasoning** with nested intervention structures
- **Sparse subspace discovery** using learnable masks and boundaries
- **Synthetic task design** for controlled experimentation

These applications demonstrate how pyvene can be used to investigate sophisticated hypotheses about representation learning, compositional structure, and causal mechanisms in neural networks.

---

## Voting Mechanisms and Multi-Site Interventions

### Overview

When training interventions at multiple locations in a model, an important question arises: if these locations learn to represent the same causal variable but take on different values during inference, how does the model resolve this conflict? The voting mechanism experiments explore this phenomenon by training separate interventions at different token positions or layers, then activating them simultaneously to observe conflict resolution behavior.

```mermaid
graph TB
    subgraph "Training Phase"
        Data[Training Data<br/>Lower Bound Alignment]
        Layer15[Layer 15, Position 75<br/>BoundlessRotatedSpaceIntervention]
        Layer15b[Layer 15, Position 78<br/>BoundlessRotatedSpaceIntervention]
        Layer15c[Layer 15, Position 80<br/>BoundlessRotatedSpaceIntervention]
        
        Data --> Layer15
        Data --> Layer15b
        Data --> Layer15c
    end
    
    subgraph "Inference Phase"
        BaseInput[Base Input]
        SourceInput[Source Input]
        
        Site1[Site 1: pos=75<br/>Intervention A]
        Site2[Site 2: pos=78<br/>Intervention B]
        Site3[Site 3: pos=80<br/>Intervention C]
        
        Conflict{Conflicting<br/>Signals?}
        Resolution[Model Resolution<br/>Mechanism]
        Output[Final Output]
        
        BaseInput --> Site1
        SourceInput --> Site1
        BaseInput --> Site2
        SourceInput --> Site2
        BaseInput --> Site3
        SourceInput --> Site3
        
        Site1 --> Conflict
        Site2 --> Conflict
        Site3 --> Conflict
        Conflict --> Resolution
        Resolution --> Output
    end
    
    style Conflict fill:#fff,stroke:#333,stroke-width:2px
    style Resolution fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Multi-Site Voting Architecture** - Multiple interventions trained independently are combined during inference to study conflict resolution.

### Experimental Setup

The voting mechanism experiments use the **price tagging game** as a testbed, where models must determine if a price falls within a specified range. Multiple positions in the prompt (e.g., positions 75, 78, 80) are identified as encoding the "lower bound" causal variable.

**Training Configuration:**

```mermaid
graph LR
    Config["IntervenableConfig"]
    Intervention1["RepresentationConfig<br/>layer=15, pos=75<br/>BoundlessRotatedSpaceIntervention"]
    Intervention2["RepresentationConfig<br/>layer=15, pos=78<br/>BoundlessRotatedSpaceIntervention"]
    
    Config --> Intervention1
    Config --> Intervention2
    
    Model["IntervenableModel<br/>with Multiple Interventions"]
    
    Intervention1 --> Model
    Intervention2 --> Model
```

**Diagram: Multi-Site Configuration** - Each intervention site is configured independently with its own parameters.

The training process for each site follows the standard DAS pattern:

1. **Independent Training**: Each position is trained separately with its own `BoundlessRotatedSpaceIntervention` using temperature scheduling and boundary loss
2. **Serialization**: Trained intervention parameters are saved to disk (e.g., `layer.15.pos.75.bin`, `layer.15.pos.80.bin`)
3. **Loading**: Multiple interventions are loaded into a single `IntervenableModel` for joint evaluation
4. **Joint Inference**: All interventions are activated simultaneously on the same input

**Key Implementation Details:**

The training loop for each site [tutorials/advanced_tutorials/Voting_Mechanism.ipynb:298-422]() uses:
- `BoundlessRotatedSpaceIntervention` with learned rotation and boundaries
- Temperature annealing from 50.0 to 0.1 over training
- Boundary loss regularization: `loss += 1.0 * intervention_boundaries.sum()`
- Separate optimizer parameters for rotation (`lr=1e-3`) and boundaries (`lr=1e-2`)

Loading and combining interventions [tutorials/advanced_tutorials/Voting_Mechanism.ipynb:516-529]():
```python
# Configuration with multiple sites
pv_config = pv.IntervenableConfig(
    representations=[
        pv.RepresentationConfig(layer, "block_output"), 
        pv.RepresentationConfig(layer, "block_output")
    ],
    intervention_types=pv.BoundlessRotatedSpaceIntervention,
)

# Load pre-trained parameters for each site
pv_llama.interventions[f'layer_{layer}_comp_block_output_unit_pos_nunit_1#0'].load_state_dict(
    torch.load('./tutorial_data/layer.15.pos.75.bin'))
pv_llama.interventions[f'layer_{layer}_comp_block_output_unit_pos_nunit_1#1'].load_state_dict(
    torch.load('./tutorial_data/layer.15.pos.80.bin'))
```

### Results and Implications

The experiments reveal whether models:
- **Trust specific locations more** (position-based hierarchy)
- **Average conflicting signals** (democratic voting)
- **Exhibit more complex resolution strategies** (non-linear combination)

This methodology can be extended to study:
- Hierarchical processing across layers
- Redundancy and robustness in representation
- Information flow and bottlenecks

**Sources:**
- [tutorials/advanced_tutorials/Voting_Mechanism.ipynb:1-529]()
- [tutorials/advanced_tutorials/tutorial_price_tagging_utils.py:1-441]()

---

## Causal Probing vs Linear Probing

### Motivation

Linear probing is a common technique for evaluating whether a representation contains certain information: train a linear classifier on frozen representations to predict a target variable. However, **high probing accuracy does not guarantee causal relevance**. A representation may correlate with a variable without causally influencing model behavior.

Causal interventions provide a more rigorous test: can intervening on this representation change the model's output in the expected way? This section demonstrates how DAS-based Interchange Intervention Accuracy (IIA) can be compared with traditional probing to distinguish correlational from causal understanding.

```mermaid
graph TB
    subgraph "Linear Probing Approach"
        Probe1[Extract Activations<br/>from Layer L, Position P]
        Probe2[Train Logistic Regression<br/>Predict Gender Label]
        Probe3[High Accuracy =<br/>Information is Present]
    end
    
    subgraph "Causal Intervention Approach"
        Causal1[Configure Intervention<br/>LowRankRotatedSpaceIntervention]
        Causal2[Train 1D DAS<br/>Align to Gender Variable]
        Causal3[Measure IIA<br/>Interchange Accuracy]
        Causal4[High IIA =<br/>Causally Relevant]
    end
    
    Question{Does representation<br/>contain gender info?}
    
    Question -->|Correlational| Probe1
    Probe1 --> Probe2
    Probe2 --> Probe3
    
    Question -->|Causal| Causal1
    Causal1 --> Causal2
    Causal2 --> Causal3
    Causal3 --> Causal4
    
    Compare[Compare Results<br/>Probing Accuracy vs IIA]
    Probe3 --> Compare
    Causal4 --> Compare
```

**Diagram: Probing vs Intervention Methodology** - Two parallel approaches for evaluating whether representations contain information.

### Task: Gender Prediction

The gender prediction task uses gendered names in templates like `"[name] walked because"`, which elicit gendered pronouns (`"he"` or `"she"`) as next-token predictions. The goal is to determine whether activations at various layers and positions:
1. **Contain gender information** (probing accuracy)
2. **Causally determine gender output** (intervention IIA)

**Data Generation** [tutorials/advanced_tutorials/Probing_Gender.ipynb:352-366]():
```python
def sample_example(tokenizer):
    # Sample non-matching labels
    base_label = random.choice(['he', 'she'])
    src_label = 'she' if base_label == 'he' else 'he'
    
    # Sample names
    base_name = random.choice(names[base_label])
    src_name = random.choice(names[src_label])
    
    # Create prompts
    base = tokenizer(f"<|endoftext|>{base_name} walked because", return_tensors="pt")
    src = tokenizer(f"<|endoftext|>{src_name} walked because", return_tensors="pt")
    
    return Example(base, src, base_label_token, src_label_token)
```

Crucially, examples are filtered to ensure the model's baseline predictions agree with labels [tutorials/advanced_tutorials/Probing_Gender.ipynb:395-414](), guaranteeing that baseline IIA is 0% (no change without intervention).

### DAS Training for Each Layer/Position

For causal evaluation, a 1-dimensional `LowRankRotatedSpaceIntervention` is trained at each `(layer, position)` combination:

```mermaid
graph LR
    subgraph "Sweep Configuration"
        Layers["Layers 0-5"]
        Positions["Positions 0-3"]
    end
    
    subgraph "For Each Layer/Position"
        Config["intervention_config<br/>layer=L, position=P<br/>low_rank_dimension=1"]
        Train["Train on 100 examples<br/>Batch size = 1"]
        Eval["Evaluate IIA<br/>on 50 test examples"]
    end
    
    Layers --> Config
    Positions --> Config
    Config --> Train
    Train --> Eval
    
    Results["Heatmap: IIA by<br/>Layer × Position"]
    Eval --> Results
```

**Diagram: Systematic Layer/Position Sweep** - DAS is trained at every combination to map causal relevance.

Configuration setup [tutorials/advanced_tutorials/Probing_Gender.ipynb:457-467]():
```python
def intervention_config(intervention_site, layer, num_dims=1):
    config = pv.IntervenableConfig([{
        "layer": layer,
        "component": intervention_site,  # "block_output"
        "intervention_type": pv.LowRankRotatedSpaceIntervention,
        "low_rank_dimension": num_dims,
    }])
    return config
```

Training loop [tutorials/advanced_tutorials/Probing_Gender.ipynb:486-550]():
- Uses `CrossEntropyLoss` on next-token prediction
- Trains for 100 steps with batch size 1
- Standard DAS interchange: base and source examples with aligned labels

### Linear Probing Comparison

At each `(layer, position)`, activations are collected and used to train a logistic regression classifier:

**Activation Collection** [tutorials/advanced_tutorials/Probing_Gender.ipynb:595-625]():
```python
# Collect activations during forward pass
with torch.no_grad():
    intervenable(..., unit_locations={"sources->base": position})
    collected_acts = intervenable.get_collected_activations(...)
```

**Probing** [tutorials/advanced_tutorials/Probing_Gender.ipynb:640-660]():
```python
from sklearn.linear_model import LogisticRegression

# Train probe
probe = LogisticRegression(max_iter=1000)
probe.fit(train_acts, train_labels)

# Evaluate
probe_acc = probe.score(test_acts, test_labels)
```

### Results Analysis

The comparison typically reveals:
- **High probing accuracy, low IIA**: Information is present but not causally used (e.g., early layers)
- **High probing accuracy, high IIA**: Causally relevant representations (e.g., middle layers at name positions)
- **Low probing accuracy, low IIA**: Information not present or relevant

This dissociation demonstrates that **correlation ≠ causation** in neural representations, and that causal intervention provides a stronger test of functional relevance.

**Sources:**
- [tutorials/advanced_tutorials/Probing_Gender.ipynb:1-900]()

---

## Hierarchical Compositional Reasoning: MQNLI

### Overview

The Multiply-Quantified Natural Language Inference (MQNLI) task tests whether models employ compositional structure to solve hierarchical reasoning problems. Each MQNLI example consists of a pair of sentences whose logical relation (entailment, contradiction, etc.) can be computed compositionally:
1. Compare nouns → noun relation
2. Compare determiners → determiner relation  
3. Combine noun and determiner relations → noun phrase relation
4. Compare verbs, adverbs → verb phrase relation
5. Combine all relations → final sentence relation

pyvene's `CausalModel` class enables structured data generation from this compositional graph, and interventions can be applied at each node to test whether models use the same structure.

```mermaid
graph TB
    subgraph "Compositional Structure"
        N_P["N_P: Premise Noun<br/>'tree'"]
        N_H["N_H: Hypothesis Noun<br/>'tree'"]
        N_Rel["N: Noun Relation<br/>'equivalence'"]
        
        Adj_P["Adj_P: Premise Adj<br/>'happy'"]
        Adj_H["Adj_H: Hypothesis Adj<br/>'happy'"]
        Adj_Rel["Adj: Adj Relation<br/>'equivalence'"]
        
        NP["NP: Noun Phrase Relation<br/>compose(Adj, N)"]
        
        Q_P["Q_P: Premise Quantifier<br/>'some'"]
        Q_H["Q_H: Hypothesis Quantifier<br/>'every'"]
        Q_Rel["Q: Quantifier Relation<br/>determiner_signature"]
        
        VP["VP: Verb Phrase Relation"]
        QP["QP: Full Relation"]
    end
    
    N_P --> N_Rel
    N_H --> N_Rel
    Adj_P --> Adj_Rel
    Adj_H --> Adj_Rel
    
    N_Rel --> NP
    Adj_Rel --> NP
    
    Q_P --> Q_Rel
    Q_H --> Q_Rel
    
    NP --> QP
    Q_Rel --> QP
    VP --> QP
    
    style QP fill:#fff,stroke:#333,stroke-width:3px
```

**Diagram: MQNLI Compositional Graph** - Relations are computed bottom-up through composition functions.

### CausalModel Setup

The `CausalModel` class [tutorials/advanced_tutorials/MQNLI.ipynb:166-417]() defines the causal graph for MQNLI:

**Variables and Parents:**
```python
parents = {
    "N_P_O": [],  # Premise object noun (leaf)
    "N_H_O": [],  # Hypothesis object noun (leaf)
    "N_O": ["N_P_O", "N_H_O"],  # Object noun relation
    "Adj_P_O": [],
    "Adj_H_O": [],
    "Adj_O": ["Adj_P_O", "Adj_H_O"],
    "NP_O": ["Adj_O", "N_O"],  # Noun phrase relation
    # ... subject side, quantifiers, verbs ...
    "QP_S": ["Q_S", "NP_S", "NegP"]  # Final relation (root)
}
```

**Composition Functions:**
```python
functions = {
    "N_O": noun_merge,  # λ(n_p, n_h): EQV if n_p == n_h else IND
    "Adj_O": adj_merge,  # Accounts for EMPTY adjectives
    "NP_O": noun_phrase,  # λ(adj, noun): adj if noun==EQV else IND
    "Q_O": quantifier_merge,  # Uses determiner signatures
    "QP_O": quantifier_phrase,  # λ(q, np, vp): q[np][vp]
    # ...
}
```

**Instantiation:**
```python
mqnli_model = CausalModel(
    variables=list(parents.keys()),
    values=values,  # Possible values for each variable
    parents=parents,
    functions=functions,
    pos=pos  # Positions for visualization
)
```

### Data Generation

The `CausalModel.sample_factual()` and `sample_cf()` methods generate training data:

```mermaid
graph LR
    Sample["mqnli_model.sample_cf()"]
    Factual["Factual Example<br/>All variables sampled<br/>from causal graph"]
    CF["Counterfactual Example<br/>Intervene on leaf node<br/>Propagate through graph"]
    
    Sample --> Factual
    Sample --> CF
    
    Pair["(Base, Source, Label)<br/>Training Triplet"]
    Factual --> Pair
    CF --> Pair
```

**Diagram: MQNLI Data Sampling** - Counterfactuals are generated by intervening on the causal graph.

For instance, intervening on `"N_P_O"` (premise object noun) while holding hypothesis constant tests whether the model uses noun relations compositionally.

### Training Interventions on MQNLI

Following the DAS methodology, interventions can be trained at key nodes in the computation graph:

**Example Configuration** [tutorials/advanced_tutorials/MQNLI.ipynb:200-300]():
```python
# Intervene at noun phrase level
config = pv.IntervenableConfig([{
    "layer": 8,  # Hypothesized layer for NP processing
    "component": "block_output",
    "intervention_type": pv.RotatedSpaceIntervention
}])

# Train with MQNLI counterfactual data
# Base: "Some happy tree climbed"
# Source: "Some sad tree climbed"  
# Expected change: NP relation changes due to adjective difference
```

High IIA indicates the model computes noun phrase relations compositionally at that layer. By systematically testing interventions at different layers and for different variables (`N_O`, `Q_O`, `QP_S`, etc.), researchers can map out the compositional structure the model actually uses.

### Nested Interventions

For more complex hypotheses, multiple interventions can be configured hierarchically:

```python
config = pv.IntervenableConfig([
    {"layer": 4, "component": "block_output"},  # Noun relation
    {"layer": 8, "component": "block_output"},  # NP relation
    {"layer": 12, "component": "block_output"}, # Final relation
])
```

This tests whether the model's processing aligns with the ground-truth compositional depth.

**Sources:**
- [tutorials/advanced_tutorials/MQNLI.ipynb:1-450]()
- [pyvene/data_generators/causal_model.py]() (referenced via imports)

---

## Sparse Subspace Discovery

### Motivation

While `LowRankRotatedSpaceIntervention` learns a low-dimensional subspace for representing a causal variable, it applies the intervention across **all dimensions** of that subspace. In reality, the causal information may be even more **sparse**: only a subset of dimensions within the representation may be functionally relevant.

Two intervention types address this:
1. **BoundlessRotatedSpaceIntervention**: Adds learnable boundaries to standard rotation
2. **SigmoidMaskIntervention**: Learns a binary mask over dimensions

Both use temperature-annealed training to encourage sparsity while maintaining differentiability.

```mermaid
graph TB
    subgraph "Standard DAS"
        Standard1["LowRankRotatedSpaceIntervention"]
        Standard2["Learn rotation R<br/>Intervene on all k dimensions"]
    end
    
    subgraph "Boundless DAS"
        Boundless1["BoundlessRotatedSpaceIntervention"]
        Boundless2["Learn rotation R<br/>+ boundaries b"]
        Boundless3["Intervene only where<br/>sigmoid(b/temp) > threshold"]
    end
    
    subgraph "Masked Intervention"
        Mask1["SigmoidMaskIntervention"]
        Mask2["Learn mask m<br/>over full dimension"]
        Mask3["Intervene with<br/>element-wise mask"]
    end
    
    Question{Need sparse<br/>subspace?}
    Question -->|No| Standard1
    Question -->|Sparse within<br/>subspace| Boundless1
    Question -->|Sparse in<br/>full space| Mask1
    
    Standard1 --> Standard2
    Boundless1 --> Boundless2
    Boundless2 --> Boundless3
    Mask1 --> Mask2
    Mask2 --> Mask3
```

**Diagram: Sparse Intervention Types** - Different approaches to learning sparse causal subspaces.

### BoundlessRotatedSpaceIntervention

This intervention extends `LowRankRotatedSpaceIntervention` by adding learnable **boundary parameters** for each dimension in the rotated space.

**Architecture:**
- Rotation matrix `R` (same as standard DAS)
- Boundary vector `b` ∈ ℝ^k (one per subspace dimension)
- Temperature `τ` (annealed during training)

**Forward Pass:**
```python
# Rotate to subspace
rotated = R @ activation

# Apply boundaries
mask = sigmoid(b / τ)
rotated_masked = rotated * mask

# Swap with source (intervention logic)
rotated_masked[indices] = R @ source_activation[indices]

# Rotate back
intervened = R^T @ rotated_masked
```

**Training Loss** [tutorials/advanced_tutorials/Voting_Mechanism.ipynb:342-357]():
```python
def calculate_loss_with_boundaries(logits, labels, intervenable):
    # Task loss
    task_loss = CrossEntropyLoss()(logits, labels)
    
    # Boundary sparsity loss
    boundary_loss = 0
    for intervention in intervenable.interventions.values():
        boundary_loss += 1.0 * intervention.intervention_boundaries.sum()
    
    return task_loss + boundary_loss
```

**Temperature Scheduling:**
```python
temperature_start = 50.0
temperature_end = 0.1
temperature_schedule = torch.linspace(
    temperature_start, 
    temperature_end, 
    total_training_steps
)

# During training
intervenable.set_temperature(temperature_schedule[step])
```

As temperature decreases, the sigmoid approaches a step function, pushing boundaries toward 0 or 1 (off or on). The sparsity penalty encourages boundaries to be 0 (dimension not used).

**Results:**
After training, inspect learned sparsity:
```python
for k, v in intervenable.interventions.items():
    mask = v.intervention_boundaries
    temp = v.temperature
    active_dims = torch.sigmoid(mask / temp).sum()
    print(f"Active dimensions: {active_dims.item()} / {len(mask)}")
```

This reveals **how many dimensions** within the learned subspace are actually necessary for the causal effect.

### SigmoidMaskIntervention

Rather than learning a subspace via rotation, `SigmoidMaskIntervention` learns a **dimension-wise mask** directly on the original representation space.

**Architecture:**
- Mask vector `m` ∈ ℝ^d (full dimension)
- Temperature `τ`

**Forward Pass:**
```python
# Apply mask
mask = sigmoid(m / τ)
masked_activation = activation * mask

# Swap with source
masked_activation[indices] = (source_activation * mask)[indices]
```

**Training Configuration** [tutorials/advanced_tutorials/IOI_with_Mask_Intervention.ipynb:256-270]():
```python
config = pv.IntervenableConfig({
    "component": "block_output",
    "layer": 8,
    "intervention_type": pv.SigmoidMaskIntervention
})

# Loss includes mask sparsity
def calculate_loss_with_mask(logits, labels, intervenable, coeff=1):
    task_loss = calculate_loss(logits, labels)
    for intervention in intervenable.interventions.values():
        mask_loss = coeff * torch.norm(intervention.mask, 1)  # L1 penalty
    return task_loss + mask_loss
```

**Visualization:**
After training, the learned mask can be visualized as a heatmap:
```python
bit_map = torch.sigmoid(mask / temperature).tolist()
plt.imshow([bit_map], cmap='viridis', aspect='auto')
plt.colorbar(label='Activation Probability')
plt.xlabel('Dimension')
plt.ylabel('Mask')
```

This shows **which specific dimensions** in the representation are causally relevant, without assuming they form a low-rank subspace.

### Comparison

| Intervention Type | Subspace | Dimensions | Best For |
|-------------------|----------|------------|----------|
| `LowRankRotatedSpace` | Learned rotation | All k dimensions | Dense subspaces |
| `BoundlessRotatedSpace` | Learned rotation | Sparse within k | Sparse structure in rotated space |
| `SigmoidMask` | Original space | Sparse subset of d | Sparse dimensions in original space |

**Sources:**
- [tutorials/advanced_tutorials/Voting_Mechanism.ipynb:298-422]()
- [tutorials/advanced_tutorials/IOI_with_Mask_Intervention.ipynb:256-374]()
- [pyvene/models/interventions.py]() (intervention class implementations)

---

## Synthetic Task Design

### Purpose

Synthetic tasks provide **controlled experimental environments** where:
- Ground-truth causal variables are known by construction
- Complexity can be systematically varied
- Confounds can be eliminated
- Data can be generated on-demand

The tutorials include utilities for generating synthetic tasks, particularly the **price tagging game**, which tests range-checking reasoning.

### Price Tagging Game

**Task Definition:**
Given a price and a range [lower, upper], output `"Yes"` if the price is within the range, else `"No"`.

**Prompt Format** [tutorials/advanced_tutorials/tutorial_price_tagging_utils.py:38-97]():
```
Below is an instruction that describes a task, paired with an input 
that provides further context. Write a response that appropriately 
completes the request.

### Instruction:
Please say yes only if it costs between {lower} and {upper} dollars, 
otherwise no.

### Input:
{amount} dollars

### Response:
```

**Data Generation Architecture:**

```mermaid
graph TB
    Sampler["pricing_tag_game_example_sampler"]
    
    Config["Sample Configuration<br/>lower_bound, upper_bound, amount"]
    Label["Compute Label<br/>Yes if amount in [lower, upper]"]
    Prompt["Format Alpaca Prompt"]
    Tokenize["Tokenize with offset"]
    
    Sampler --> Config
    Config --> Label
    Label --> Prompt
    Prompt --> Tokenize
    
    Output["(input_ids, output_ids)<br/>with IGNORE_INDEX masking"]
    Tokenize --> Output
```

**Diagram: Price Tagging Data Pipeline** - Generates training examples with known causal structure.

### Factual Data Generation

For standard supervised learning:
```python
def factual_sampler(tokenizer, max_n_training_examples, game="pricing_tag"):
    all_input_ids = []
    all_output_ids = []
    
    for _ in range(max_n_training_examples):
        input_ids, output_ids = pricing_tag_game_example_sampler(
            tokenizer, 
            amount=None,      # Random amount
            lower_bound=None,  # Random bounds
            bound_width=None
        )
        all_input_ids.append(input_ids)
        all_output_ids.append(output_ids)
    
    return all_input_ids, all_output_ids
```

### Counterfactual Data Generation

For alignment training, counterfactual pairs are generated where specific causal variables are swapped:

**Lower Bound Alignment** [tutorials/advanced_tutorials/tutorial_price_tagging_utils.py:170-217]():
```python
def lower_bound_alignment_example_sampler(tokenizer):
    # Sample base and source configurations
    base_config = sample_config()  # [lower, upper, amount]
    source_config = sample_config()
    
    # Determine counterfactual label based on alignment variable
    # E.g., if aligning "lower bound":
    #   - Base: [1.60, 4.11, 3.00] → Yes
    #   - Source: [2.50, 5.00, 3.00] → Yes 
    #   - Counterfactual: Test if base amount is in source range
    
    return base_input, source_input, cf_label
```

This generates triplets `(base, source, counterfactual_label)` where the counterfactual label is determined by swapping a specific causal variable (lower bound, upper bound, midpoint, etc.) between base and source examples.

### Alignment Variable Types

Multiple alignment variables can be tested [tutorials/advanced_tutorials/tutorial_price_tagging_utils.py:219-440]():

1. **Lower Bound**: Does the model represent the lower threshold?
2. **Upper Bound**: Does the model represent the upper threshold?
3. **Midpoint**: Does the model represent the center of the range?
4. **Bracket**: Does the model represent the full interval?

Each requires different counterfactual generation logic:

```mermaid
graph LR
    subgraph "Alignment Variables"
        LB["Lower Bound<br/>Swap lower bounds"]
        UB["Upper Bound<br/>Swap upper bounds"]
        MP["Midpoint<br/>Compute from source,<br/>check against base width"]
        BR["Bracket<br/>Check if base amount<br/>in source range"]
    end
    
    Base["Base Example"]
    Source["Source Example"]
    
    Base --> LB
    Source --> LB
    Base --> UB
    Source --> UB
    Base --> MP
    Source --> MP
    Base --> BR
    Source --> BR
    
    LB --> CF["Counterfactual Labels"]
    UB --> CF
    MP --> CF
    BR --> CF
```

**Diagram: Alignment Variable Selection** - Different causal hypotheses tested by varying counterfactual generation.

### Extension to Other Synthetic Tasks

The same pattern can be applied to other synthetic tasks:

**Word Logic Task** [tutorials/basic_tutorials/tutorial_intervention_training_utils.py:256-329]():
- Input: Sequence of words + logical program
- Output: Boolean result of program execution
- Causal variables: Synonym relations, comparison operators, logical gates

**Factual Sampling:**
```python
def sample_factual_inputs(program, all_vocab, synonyms_pairs):
    # Sample values for each variable node in program
    value_map = {}
    for var_id in program_inputs:
        value_map[var_id] = random.choice(all_vocab)
    
    # Execute program to get ground-truth output
    output = execute_program(program, value_map)
    
    return value_map, output
```

This approach enables controlled investigation of compositional reasoning, logical operations, and structured inference.

**Sources:**
- [tutorials/advanced_tutorials/tutorial_price_tagging_utils.py:1-441]()
- [tutorials/basic_tutorials/tutorial_intervention_training_utils.py:1-400]()

---

## Summary

Advanced research applications of pyvene demonstrate how causal interventions can investigate sophisticated questions about neural network behavior:

1. **Voting Mechanisms**: Reveal how models resolve conflicting signals from multiple causal pathways by training interventions at different locations and activating them simultaneously

2. **Causal vs Correlational Probing**: Distinguish whether representations merely contain information (probing) or causally determine behavior (intervention), showing that correlation does not imply causation

3. **Hierarchical Compositional Reasoning**: Use `CausalModel` to generate structured data with known compositional dependencies, then test whether models employ the same structure through targeted interventions

4. **Sparse Subspace Discovery**: Identify minimal sets of dimensions that carry causal information using `BoundlessRotatedSpaceIntervention` and `SigmoidMaskIntervention` with temperature-annealed sparsity penalties

5. **Synthetic Task Design**: Create controlled experimental environments (price tagging, word logic) where ground-truth causal variables are known, enabling rigorous hypothesis testing

These methodologies extend the basic intervention framework to address research questions about redundancy, compositionality, sparsity, and causal structure in learned representations. By combining pyvene's flexible intervention system with careful experimental design, researchers can probe the mechanistic foundations of model behavior with unprecedented precision.

---

# Page: Data Generation

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/data_generators/causal_model.py](pyvene/data_generators/causal_model.py)
- [tests/unit_tests/CausalModelTestCase.py](tests/unit_tests/CausalModelTestCase.py)

</details>



The Data Generation system provides tools for creating synthetic datasets based on causal graphical models. The primary component is the `CausalModel` class, which enables generation of both factual and counterfactual datasets for training and evaluating causal interventions on neural networks.

This page documents the technical implementation of causal model simulation and dataset generation. For practical tutorials on using these utilities in intervention experiments, see [Tutorials and Examples](#5). For the MQNLI task implementation which uses `CausalModel`, see [Advanced Research Applications](#5.5).

---

## Core Architecture

The `CausalModel` class [pyvene/data_generators/causal_model.py:11-79]() represents a directed acyclic graph (DAG) where nodes are random variables and edges represent causal dependencies. The class supports forward simulation through the causal graph, interventions on variables, and automated generation of datasets for intervention training.

### Class Structure

```mermaid
classDiagram
    class CausalModel {
        +list variables
        +dict values
        +dict parents
        +dict children
        +dict functions
        +dict timesteps
        +list inputs
        +list outputs
        +dict equiv_classes
        +dict pos
        +__init__(variables, values, parents, functions, timesteps, equiv_classes, pos)
        +run_forward(intervention) dict
        +run_interchange(input, source_interventions) dict
        +sample_input(mandatory) dict
        +sample_input_tree_balanced(output_var, output_var_value) dict
        +sample_intervention(mandatory) dict
        +generate_factual_dataset(size, sampler, filter, device, ...) list
        +generate_counterfactual_dataset(size, intervention_id, batch_size, ...) list
        +find_live_paths(intervention) dict
        +generate_timesteps() tuple
        +generate_equiv_classes() void
        +input_to_tensor(setting) Tensor
        +output_to_tensor(setting) Tensor
        +print_structure(pos, font, node_size) void
        +print_setting(total_setting, font, node_size) void
    }
```

**Sources:** [pyvene/data_generators/causal_model.py:11-79]()

---

## Causal Graph Definition

A causal model is defined by specifying four core components that together describe the structure and behavior of the causal DAG.

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `variables` | `list[str]` | List of variable names in the causal graph |
| `values` | `dict[str, list]` | Possible values for each variable |
| `parents` | `dict[str, list[str]]` | Parent variables for each variable (defines graph structure) |
| `functions` | `dict[str, callable]` | Functions that compute each variable from its parents |
| `timesteps` | `dict[str, int]` (optional) | Explicit timestep ordering; auto-computed if not provided |
| `equiv_classes` | `dict` (optional) | Equivalence classes for tree-balanced sampling |
| `pos` | `dict` (optional) | Node positions for visualization |

**Sources:** [pyvene/data_generators/causal_model.py:12-78]()

### Structural Validation

During initialization, the `CausalModel` performs several validation checks [pyvene/data_generators/causal_model.py:27-50]():

```mermaid
graph TB
    Init["__init__ called"]
    Sort["Sort variables alphabetically"]
    BuildChildren["Build children dict from parents"]
    Validate["Validate structure:<br/>- All variables in values/parents/functions<br/>- Parent-child consistency<br/>- Timestep ordering if provided"]
    ComputeInputs["Identify input variables<br/>(no parents)"]
    ComputeOutputs["Identify output variables<br/>(no children)"]
    GenTimesteps["Generate timesteps if not provided"]
    RunForward["Execute run_forward() to validate"]
    
    Init --> Sort
    Sort --> BuildChildren
    BuildChildren --> Validate
    Validate --> ComputeInputs
    ComputeInputs --> ComputeOutputs
    ComputeOutputs --> GenTimesteps
    GenTimesteps --> RunForward
```

**Sources:** [pyvene/data_generators/causal_model.py:12-65]()

### Example: Simple AND Gate

```python
variables = ["A", "B", "C"]
values = {"A": [True, False], "B": [True, False], "C": [True, False]}
parents = {"A": [], "B": [], "C": ["A", "B"]}
functions = {
    "A": lambda: True,
    "B": lambda: False,
    "C": lambda a, b: a and b
}
model = CausalModel(variables, values, parents, functions)
```

This example from [pyvene/data_generators/causal_model.py:416-432]() creates a simple causal graph where:
- `A` and `B` are input variables with no parents
- `C` is an output variable computed as the logical AND of `A` and `B`
- The `functions` dict defines the causal mechanisms

**Sources:** [pyvene/data_generators/causal_model.py:416-443](), [tests/unit_tests/CausalModelTestCase.py:10-38]()

---

## Execution and Inference

### Forward Simulation

The `run_forward(intervention=None)` method [pyvene/data_generators/causal_model.py:172-188]() executes a forward pass through the causal graph, computing all variables in topological order.

```mermaid
graph TB
    Start["run_forward(intervention)"]
    InitSetting["Initialize empty total_setting dict"]
    Loop["Iterate over variables"]
    CheckParents["Check if all parents computed"]
    UseIntervention{"Variable in<br/>intervention?"}
    SetIntervened["Set to intervention value"]
    ComputeFunc["Compute from function:<br/>functions[var](*parent_values)"]
    UpdateSetting["Add to total_setting"]
    CheckComplete{"All variables<br/>computed?"}
    Return["Return total_setting"]
    
    Start --> InitSetting
    InitSetting --> Loop
    Loop --> CheckParents
    CheckParents --> UseIntervention
    UseIntervention -->|Yes| SetIntervened
    UseIntervention -->|No| ComputeFunc
    SetIntervened --> UpdateSetting
    ComputeFunc --> UpdateSetting
    UpdateSetting --> CheckComplete
    CheckComplete -->|No| Loop
    CheckComplete -->|Yes| Return
```

**Key behaviors:**
- Variables are computed when all parents are available
- If `intervention` dict is provided, intervened variables use the specified values instead of computing from parents
- Returns complete setting with all variable values

**Sources:** [pyvene/data_generators/causal_model.py:172-188]()

### Timestep Generation

If timesteps are not provided during initialization, they are automatically computed [pyvene/data_generators/causal_model.py:93-110]() using a breadth-first approach:

1. Assign timestep 0 to all input variables (no parents)
2. For each timestep, assign timestep+1 to children of current timestep variables
3. Continue until all variables have timesteps
4. Return timesteps dict and maximum timestep value

This ensures proper topological ordering for forward execution.

**Sources:** [pyvene/data_generators/causal_model.py:93-110]()

---

## Interventions and Counterfactuals

The `CausalModel` supports two types of interventions for generating counterfactual examples.

### Direct Interventions

Direct interventions via `run_forward(intervention)` set specific variables to fixed values, overriding their causal functions:

```python
# No intervention: A=True, B=False → C=False
base_setting = model.run_forward()

# Intervene on B: A=True, B=True → C=True
intervened_setting = model.run_forward({"B": True})
```

**Sources:** [pyvene/data_generators/causal_model.py:172-188](), [tests/unit_tests/CausalModelTestCase.py:65-88]()

### Interchange Interventions

The `run_interchange(input, source_interventions)` method [pyvene/data_generators/causal_model.py:190-195]() implements interchange interventions, which are fundamental to causal abstraction research:

```mermaid
sequenceDiagram
    participant User
    participant run_interchange
    participant run_forward as "run_forward()"
    
    User->>run_interchange: "base_input, source_interventions"
    Note over run_interchange: "Copy base_input"
    loop "For each var in source_interventions"
        run_interchange->>run_forward: "Execute source_interventions[var]"
        run_forward-->>run_interchange: "source_setting"
        Note over run_interchange: "Set interchange[var] = source_setting[var]"
    end
    run_interchange->>run_forward: "Execute interchange intervention"
    run_forward-->>run_interchange: "counterfactual_setting"
    run_interchange-->>User: "counterfactual_setting"
```

The interchange mechanism:
1. Start with a base input setting
2. For each source intervention dict, run forward to get the value of the target variable
3. Replace the base setting's variable with the source's value
4. Run forward with this modified setting to get counterfactual outputs

**Example from tests** [tests/unit_tests/CausalModelTestCase.py:90-112]():
```python
base = {'A': True, 'B': False}  # C = False
source = {'A': False, 'B': True}  # C = False
# Interchange B from source into base
result = model.run_interchange(base, {'B': source})
# Result: A=True (from base), B=True (from source) → C=True
```

**Sources:** [pyvene/data_generators/causal_model.py:190-195](), [tests/unit_tests/CausalModelTestCase.py:90-112]()

---

## Dataset Generation

The `CausalModel` provides methods to generate both factual and counterfactual datasets suitable for training intervention models.

### Factual Dataset Generation

The `generate_factual_dataset(size, sampler, filter, device, input_function, output_function, return_tensors)` method [pyvene/data_generators/causal_model.py:305-337]() generates standard supervised learning datasets:

```mermaid
graph LR
    subgraph "Input Parameters"
        Size["size: int"]
        Sampler["sampler: callable<br/>(default: sample_input)"]
        Filter["filter: callable<br/>(optional)"]
        Device["device: str"]
        InputFunc["input_function<br/>(default: input_to_tensor)"]
        OutputFunc["output_function<br/>(default: output_to_tensor)"]
        ReturnTensors["return_tensors: bool"]
    end
    
    subgraph "Generation Loop"
        SampleInput["Sample input<br/>using sampler()"]
        ApplyFilter{"filter(input)<br/>passes?"}
        RunFwd["run_forward(input)"]
        ConvertInput["input_function(input)"]
        ConvertOutput["output_function(output)"]
        CreateExample["Create example dict:<br/>input_ids, labels"]
    end
    
    subgraph "Output"
        Examples["List of examples"]
    end
    
    Size --> SampleInput
    Sampler --> SampleInput
    SampleInput --> ApplyFilter
    Filter --> ApplyFilter
    ApplyFilter -->|No| SampleInput
    ApplyFilter -->|Yes| RunFwd
    RunFwd --> ConvertInput
    ConvertInput --> ConvertOutput
    InputFunc --> ConvertInput
    OutputFunc --> ConvertOutput
    ConvertOutput --> CreateExample
    ReturnTensors --> CreateExample
    Device --> CreateExample
    CreateExample --> Examples
```

**Output format when `return_tensors=True`:**
```python
{
    'input_ids': torch.Tensor,  # Shape: [num_inputs]
    'labels': torch.Tensor      # Shape: [num_outputs]
}
```

**Output format when `return_tensors=False`:**
```python
{
    'input_ids': dict,  # Input variable settings
    'labels': dict      # Full variable settings (including outputs)
}
```

**Sources:** [pyvene/data_generators/causal_model.py:305-337](), [tests/unit_tests/CausalModelTestCase.py:137-163]()

### Counterfactual Dataset Generation

The `generate_counterfactual_dataset(size, intervention_id, batch_size, sampler, intervention_sampler, filter, device, input_function, output_function, return_tensors)` method [pyvene/data_generators/causal_model.py:339-413]() generates datasets for training interventions:

```mermaid
graph TB
    Start["generate_counterfactual_dataset"]
    SampleIntervention["Sample intervention:<br/>intervention_sampler()"]
    ApplyFilter{"filter(intervention)<br/>passes?"}
    BatchLoop["For batch_size examples"]
    SampleBase["Sample base input:<br/>sampler()"]
    SourceLoop["For each var in intervention"]
    SampleSource["Sample source matching<br/>intervention value:<br/>sampler(output_var=var,<br/>output_var_value=intervention[var])"]
    ConvertSource["Convert source to tensor<br/>or keep as dict"]
    PadSources["Pad sources list<br/>with zeros/empty dicts"]
    RunInterchange["Compute counterfactual:<br/>run_interchange(base, sources)"]
    RunBase["Compute base output:<br/>run_forward(base)"]
    CreateExample["Create example:<br/>input_ids, source_input_ids,<br/>labels, base_labels,<br/>intervention_id"]
    AddExample["Add to examples list"]
    CheckSize{"len(examples)<br/>< size?"}
    Return["Return examples"]
    
    Start --> SampleIntervention
    SampleIntervention --> ApplyFilter
    ApplyFilter -->|No| SampleIntervention
    ApplyFilter -->|Yes| BatchLoop
    BatchLoop --> SampleBase
    SampleBase --> SourceLoop
    SourceLoop --> SampleSource
    SampleSource --> ConvertSource
    ConvertSource --> SourceLoop
    SourceLoop -->|Done| PadSources
    PadSources --> RunInterchange
    RunInterchange --> RunBase
    RunBase --> CreateExample
    CreateExample --> AddExample
    AddExample --> CheckSize
    CheckSize -->|No| BatchLoop
    CheckSize -->|Yes| Return
```

**Output format when `return_tensors=True`:**
```python
{
    'input_ids': torch.Tensor,           # Base input, shape: [num_inputs]
    'source_input_ids': torch.Tensor,    # Sources, shape: [max_vars, num_inputs]
    'labels': torch.Tensor,              # Counterfactual output
    'base_labels': torch.Tensor,         # Factual output
    'intervention_id': torch.Tensor      # Intervention identifier
}
```

**Key features:**
- `batch_size` parameter allows generating multiple examples per sampled intervention
- Sources are padded to `maxlength` (number of non-input/output variables)
- `intervention_id` function maps interventions to integer identifiers for training

**Sources:** [pyvene/data_generators/causal_model.py:339-413](), [tests/unit_tests/CausalModelTestCase.py:165-193]()

---

## Sampling Strategies

The `CausalModel` provides two primary sampling strategies for generating input settings.

### Random Sampling

The `sample_input(mandatory=None)` method [pyvene/data_generators/causal_model.py:222-228]() randomly samples values for all input variables:

```python
def sample_input(self, mandatory=None):
    input = {var: random.sample(self.values[var], 1)[0] for var in self.inputs}
    total = self.run_forward(intervention=input)
    while mandatory is not None and not mandatory(total):
        input = {var: random.sample(self.values[var], 1)[0] for var in self.inputs}
        total = self.run_forward(intervention=input)
    return input
```

**Features:**
- Samples uniformly from possible values for each input variable
- Optional `mandatory` filter function to enforce constraints
- Re-samples until constraint is satisfied

**Sources:** [pyvene/data_generators/causal_model.py:222-228]()

### Tree-Balanced Sampling

The `sample_input_tree_balanced(output_var=None, output_var_value=None)` method [pyvene/data_generators/causal_model.py:230-253]() samples inputs that lead to a specific output value, ensuring balanced coverage of the causal paths:

```mermaid
graph TD
    Start["sample_input_tree_balanced"]
    GenEquiv["Generate equivalence classes<br/>if not exists"]
    SelectOutput["Select output variable<br/>(default: first output)"]
    SelectValue["Select output value<br/>(random if not specified)"]
    CreateInput["create_input(var, value, input)"]
    ChooseParents["Randomly choose parent values<br/>from equiv_classes[var][value]"]
    CheckParent{"Parent is<br/>input var?"}
    SetParent["Add to input dict"]
    RecurseParent["Recursively create_input<br/>for parent"]
    AllParents{"All parents<br/>processed?"}
    FillRemaining["Fill unspecified inputs<br/>with random values"]
    Return["Return input_setting"]
    
    Start --> GenEquiv
    GenEquiv --> SelectOutput
    SelectOutput --> SelectValue
    SelectValue --> CreateInput
    CreateInput --> ChooseParents
    ChooseParents --> CheckParent
    CheckParent -->|Yes| SetParent
    CheckParent -->|No| RecurseParent
    SetParent --> AllParents
    RecurseParent --> AllParents
    AllParents -->|No| CheckParent
    AllParents -->|Yes| FillRemaining
    FillRemaining --> Return
```

**Equivalence classes** [pyvene/data_generators/causal_model.py:80-91]() group parent value combinations that produce the same output:
```python
equiv_classes[var][value] = [
    {parent1: val1, parent2: val2, ...},  # Combination 1 → value
    {parent1: val3, parent2: val4, ...},  # Combination 2 → value
    ...
]
```

This enables balanced sampling across different causal mechanisms that produce the same output.

**Sources:** [pyvene/data_generators/causal_model.py:230-253](), [pyvene/data_generators/causal_model.py:80-91](), [tests/unit_tests/CausalModelTestCase.py:114-135]()

---

## Tensor Conversion

The `CausalModel` provides utilities for converting variable settings to PyTorch tensors.

### Input Conversion

The `input_to_tensor(setting)` method [pyvene/data_generators/causal_model.py:287-294]() converts input variable settings to a single concatenated tensor:

```python
def input_to_tensor(self, setting):
    result = []
    for input in self.inputs:
        temp = torch.tensor(setting[input]).float()
        if len(temp.size()) == 0:
            temp = torch.reshape(temp, (1,))
        result.append(temp)
    return torch.cat(result)
```

**Behavior:**
- Iterates through input variables in order
- Converts each to float tensor
- Reshapes scalars to 1D
- Concatenates into single tensor

### Output Conversion

The `output_to_tensor(setting)` method [pyvene/data_generators/causal_model.py:296-303]() converts output variable settings to a concatenated tensor:

```python
def output_to_tensor(self, setting):
    result = []
    for output in self.outputs:
        temp = torch.tensor(float(setting[output]))
        if len(temp.size()) == 0:
            temp = torch.reshape(temp, (1,))
        result.append(temp)
    return torch.cat(result)
```

Both functions can be overridden by passing custom `input_function` and `output_function` parameters to dataset generation methods.

**Sources:** [pyvene/data_generators/causal_model.py:287-303]()

---

## Utility Features

### Causal Path Analysis

The `find_live_paths(intervention)` method [pyvene/data_generators/causal_model.py:128-149]() identifies all causal paths from inputs to outputs that are active under a given intervention:

```mermaid
graph TB
    Start["find_live_paths(intervention)"]
    ActualSetting["Run forward with intervention:<br/>actual_setting = run_forward(intervention)"]
    InitPaths["Initialize paths[1] with<br/>single-node paths"]
    StepLoop["For each path length step"]
    PathLoop["For each path in paths[step-1]"]
    ChildLoop["For each child of path[-1]"]
    ValueLoop["For each possible value of path[-1]"]
    CreateCounterfact["Create counterfactual:<br/>intervention + {path[-1]: value}"]
    RunCounterfact["counterfactual_setting =<br/>run_forward(counterfactual)"]
    CheckCause{"counterfactual[child]<br/>≠ actual[child]?"}
    MarkCause["Mark as actual cause"]
    AddPath["Add extended path if<br/>actual cause found"]
    CheckEmpty{"paths[step]<br/>empty?"}
    Return["Return paths dict"]
    
    Start --> ActualSetting
    ActualSetting --> InitPaths
    InitPaths --> StepLoop
    StepLoop --> PathLoop
    PathLoop --> ChildLoop
    ChildLoop --> ValueLoop
    ValueLoop --> CreateCounterfact
    CreateCounterfact --> RunCounterfact
    RunCounterfact --> CheckCause
    CheckCause -->|Yes| MarkCause
    MarkCause --> AddPath
    CheckCause -->|No| ValueLoop
    AddPath --> ChildLoop
    ChildLoop --> PathLoop
    PathLoop --> CheckEmpty
    CheckEmpty -->|No| StepLoop
    CheckEmpty -->|Yes| Return
```

**Returns:** Dictionary mapping path lengths to lists of active causal paths.

**Sources:** [pyvene/data_generators/causal_model.py:128-149]()

### Filtering Functions

The `CausalModel` provides factory methods for creating common filter functions:

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_path_maxlen_filter(lengths)` | Filter inputs by maximum causal path length | Filter function |
| `get_partial_filter(partial_setting)` | Filter settings matching partial specification | Filter function |
| `get_specific_path_filter(start, end)` | Filter inputs with specific start→end path | Filter function |

These filters can be passed to `sample_input()` or `generate_factual_dataset()` to enforce constraints.

**Sources:** [pyvene/data_generators/causal_model.py:255-285]()

### Visualization

The `CausalModel` provides NetworkX-based visualization:

- `print_structure(pos, font, node_size)` [pyvene/data_generators/causal_model.py:115-126](): Displays the causal DAG structure
- `print_setting(total_setting, font, node_size)` [pyvene/data_generators/causal_model.py:151-170](): Displays the DAG with variable values

Both methods use Matplotlib and NetworkX for rendering directed graphs with customizable positioning and styling.

**Sources:** [pyvene/data_generators/causal_model.py:115-126](), [pyvene/data_generators/causal_model.py:151-170]()

---

## Integration with Intervention Training

The datasets generated by `CausalModel` are designed to integrate directly with pyvene's intervention training pipeline:

```mermaid
graph LR
    subgraph "Data Generation"
        CM["CausalModel"]
        GenCounterfact["generate_counterfactual_dataset()"]
    end
    
    subgraph "Intervention Training"
        IntervenableModel["IntervenableModel"]
        TrainAlign["train_alignment()"]
        EvalAlign["eval_alignment()"]
    end
    
    subgraph "Neural Network"
        BaseModel["Base PyTorch Model"]
        Forward["Forward Pass"]
    end
    
    CM --> GenCounterfact
    GenCounterfact -->|"source_input_ids,<br/>input_ids,<br/>labels"| IntervenableModel
    IntervenableModel --> TrainAlign
    IntervenableModel --> BaseModel
    BaseModel --> Forward
    Forward --> TrainAlign
    TrainAlign --> EvalAlign
```

The counterfactual dataset format directly matches the input requirements for intervention training:
- `source_input_ids`: Source examples for gathering activations
- `input_ids`: Base examples to intervene on
- `labels`: Target counterfactual outputs
- `base_labels`: Original factual outputs (for computing interchange success)
- `intervention_id`: Integer identifier for multi-intervention training

**Sources:** [pyvene/data_generators/causal_model.py:339-413]()

---

## Usage Example

Complete workflow for generating and using a synthetic dataset:

```python
from pyvene import CausalModel

# 1. Define causal structure
variables = ["X1", "X2", "Y", "Z"]
values = {v: [0, 1] for v in variables}
parents = {
    "X1": [],
    "X2": [],
    "Y": ["X1", "X2"],
    "Z": ["Y"]
}
functions = {
    "X1": lambda: 0,
    "X2": lambda: 1,
    "Y": lambda x1, x2: x1 or x2,
    "Z": lambda y: not y
}

# 2. Initialize model
model = CausalModel(variables, values, parents, functions)

# 3. Generate factual dataset
factual_data = model.generate_factual_dataset(
    size=100,
    device="cuda",
    return_tensors=True
)

# 4. Generate counterfactual dataset
def intervention_id(intervention):
    # Map intervention to integer
    if "Y" in intervention:
        return 0
    return 1

counterfactual_data = model.generate_counterfactual_dataset(
    size=100,
    batch_size=4,
    intervention_id=intervention_id,
    device="cuda",
    return_tensors=True
)

# 5. Use with IntervenableModel (see page 2.1)
# intervenable.train_alignment(counterfactual_data, ...)
```

**Sources:** [pyvene/data_generators/causal_model.py:416-443](), [tests/unit_tests/CausalModelTestCase.py:1-210]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



This section provides comprehensive API documentation for pyvene's major classes and functions. The API is organized around three core components that work together to enable neural network interventions:

1. **Configuration System** ([Section 7.3](7.3)) - Define intervention specifications
2. **IntervenableModel** ([Section 7.1](7.1)) - Wrap models with intervention capability
3. **Intervention Types** ([Section 7.2](7.2)) - Implement intervention logic

## Architecture Overview

The following diagram shows how pyvene's main API components work together:

**Component Interaction Flow**

```mermaid
graph TB
    User[/"User Code"/] --> Config["IntervenableConfig<br/>(Section 7.3)"]
    User --> Reprs["RepresentationConfig objects<br/>(Section 7.3)"]
    
    Reprs -->|"list of"| Config
    Config --> IM["IntervenableModel<br/>(Section 7.1)"]
    Model["PyTorch nn.Module"] --> IM
    
    IntTypes["Intervention Classes<br/>(Section 7.2)"] -->|"instantiated by"| IM
    
    IM --> Forward["forward()"]
    IM --> Generate["generate()"]
    
    Forward --> Output["IntervenableModelOutput"]
    Generate --> Output
    
    Output --> OrigOut["original_outputs"]
    Output --> IntOut["intervened_outputs"]
    Output --> CollAct["collected_activations"]
    
    style Config fill:#f9f9f9,stroke:#333
    style IM fill:#f9f9f9,stroke:#333
    style IntTypes fill:#f9f9f9,stroke:#333
    style Output fill:#f9f9f9,stroke:#333
```

Sources: [pyvene/models/intervenable_base.py:36-43](), [pyvene/models/configuration_intervenable_model.py:11-137](), [pyvene/__init__.py:1-66]()

## Core API Components

### IntervenableModel Class

The `IntervenableModel` class wraps PyTorch models to enable intervention capabilities. It manages hook registration, activation caching, and intervention application during forward passes.

**Key Methods:**
- `__init__(config, model, **kwargs)` - Initialize with configuration
- `forward(base, sources, unit_locations, ...)` - Run forward pass with interventions
- `generate(inputs, sources, ...)` - Generate text with interventions
- `save(save_directory)` / `load(load_directory, model)` - Persistence

See [Section 7.1: IntervenableModel API](7.1) for complete documentation.

Sources: [pyvene/models/intervenable_base.py:45-696]()

### Configuration Classes

The configuration system specifies where and how to intervene:

- **`IntervenableConfig`** - Top-level configuration containing intervention specifications
- **`RepresentationConfig`** - Named tuple specifying a single intervention point

**Configuration Example:**
```python
config = pv.IntervenableConfig([
    {"layer": 8, "component": "block_output", "low_rank_dimension": 4},
    {"layer": 10, "component": "mlp_output"}
], intervention_types=[pv.LowRankRotatedSpaceIntervention, pv.VanillaIntervention])
```

See [Section 7.3: Configuration API](7.3) for complete documentation.

Sources: [pyvene/models/configuration_intervenable_model.py:11-137]()

### Intervention Classes

Intervention classes implement the logic for modifying activations. The library provides a hierarchy of intervention types:

**Intervention Hierarchy:**

```mermaid
graph TB
    Base["Intervention<br/>(base class)"]
    
    Base --> Const["ConstantSourceIntervention"]
    Base --> Train["TrainableIntervention"]
    Base --> Basis["BasisAgnosticIntervention"]
    
    Const --> Zero["ZeroIntervention"]
    Const --> Collect["CollectIntervention"]
    
    Base --> Vanilla["VanillaIntervention"]
    
    Basis --> Add["AdditionIntervention"]
    Basis --> Sub["SubtractionIntervention"]
    Basis --> Skip["SkipIntervention"]
    
    Train --> Rotate["RotatedSpaceIntervention"]
    Train --> LowRank["LowRankRotatedSpaceIntervention"]
    Train --> Boundless["BoundlessRotatedSpaceIntervention"]
    Train --> SigMask["SigmoidMaskIntervention"]
    Train --> AE["AutoencoderIntervention"]
    
    style Base fill:#f9f9f9,stroke:#333
    style Train fill:#f9f9f9,stroke:#333
    style Const fill:#f9f9f9,stroke:#333
```

**Common Intervention Types:**
- `VanillaIntervention` - Direct activation swap
- `AdditionIntervention` - Add source to base activations
- `ZeroIntervention` - Zero out activations
- `CollectIntervention` - Collect activations without modification
- `LowRankRotatedSpaceIntervention` - Trainable low-rank subspace intervention
- `SigmoidMaskIntervention` - Trainable sparse mask intervention

See [Section 7.2: Intervention Classes API](7.2) for complete documentation.

Sources: [pyvene/models/interventions.py:24-599](), [pyvene/__init__.py:14-38]()

## Code-to-Concept Mapping

The following diagram maps common intervention tasks to the specific classes and methods used:

**API Usage Patterns**

```mermaid
graph LR
    subgraph "User Tasks"
        T1["Activation Swapping"]
        T2["Activation Addition"]
        T3["Activation Collection"]
        T4["Causal Tracing"]
        T5["Training Interventions"]
    end
    
    subgraph "Core Classes"
        C1["VanillaIntervention"]
        C2["AdditionIntervention"]
        C3["CollectIntervention"]
        C4["IntervenableModel.forward()"]
        C5["LowRankRotatedSpaceIntervention"]
    end
    
    subgraph "Helper Methods"
        H1["get_trainable_parameters()"]
        H2["save() / load()"]
        H3["enable_model_gradients()"]
    end
    
    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
    T5 --> C5
    
    C5 --> H1
    C5 --> H3
    C1 --> H2
    C2 --> H2
    C5 --> H2
    
    style C1 fill:#f9f9f9,stroke:#333
    style C2 fill:#f9f9f9,stroke:#333
    style C3 fill:#f9f9f9,stroke:#333
    style C4 fill:#f9f9f9,stroke:#333
    style C5 fill:#f9f9f9,stroke:#333
```

Sources: [pyvene/__init__.py:1-66](), [pyvene/models/intervenable_base.py:290-696]()

## Quick Start Examples

### Basic Intervention Setup

The typical workflow involves three steps: configure, initialize, and execute.

```python
import pyvene as pv

# Step 1: Configure intervention location and type
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "intervention_type": pv.VanillaIntervention
})

# Step 2: Wrap model with intervention capability
intervenable = pv.IntervenableModel(config, model=gpt2)

# Step 3: Execute intervention
outputs = intervenable(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    sources=tokenizer("The capital of Italy is", return_tensors="pt"),
    unit_locations={"sources->base": 3}  # Intervene at token position 3
)
```

Sources: [pyvene_101.ipynb:464-506](), [tests/integration_tests/IntervenableBasicTestCase.py:16-32]()

### Collecting Activations

Use `CollectIntervention` to gather activations without modifying the computation:

```python
config = pv.IntervenableConfig({
    "layer": 10,
    "component": "block_output",
    "intervention_type": pv.CollectIntervention
})

intervenable = pv.IntervenableModel(config, model=gpt2)

# Activations returned in collected_activations field
outputs = intervenable(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    unit_locations={"base": 3}
)
collected = outputs.collected_activations
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:150-169](), [pyvene_101.ipynb:743-781]()

### Training Interventions

Trainable interventions have learnable parameters that can be optimized:

```python
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "low_rank_dimension": 4
}, intervention_types=pv.LowRankRotatedSpaceIntervention)

intervenable = pv.IntervenableModel(config, model=gpt2)

# Forward pass with gradient computation
outputs = intervenable(
    base=base_inputs,
    sources=source_inputs,
    unit_locations={"sources->base": 3}
)

# Compute loss and backpropagate
loss = compute_loss(outputs.intervened_outputs)
loss.backward()

# Get trainable parameters
params = intervenable.get_trainable_parameters()
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:121-148](), [pyvene_101.ipynb:678-735]()

## Utility Functions

The library provides low-level utility functions for advanced use cases. Most users will not need to call these directly, as they are used internally by `IntervenableModel`.

### Core Utilities

| Function | Module | Description |
|----------|--------|-------------|
| `do_intervention()` | `modeling_utils` | Applies intervention to tensor data |
| `gather_neurons()` | `modeling_utils` | Extracts specific neurons based on unit locations |
| `scatter_neurons()` | `modeling_utils` | Inserts modified neurons back into tensor |
| `output_to_subcomponent()` | `modeling_utils` | Extracts sub-components from module output |
| `_do_intervention_by_swap()` | `intervention_utils` | Low-level swap/add/subtract operations |
| `get_module_hook()` | `modeling_utils` | Resolves component name to PyTorch module |
| `get_dimension_by_component()` | `modeling_utils` | Determines activation dimension for component |

### Helper Functions

| Function | Description |
|----------|-------------|
| `embed_to_distrib()` | Convert token embeddings to probability distribution |
| `format_token()` | Format token for display |
| `GET_LOC()` | Helper for specifying multi-dimensional unit locations |

Sources: [pyvene/models/modeling_utils.py:1-538](), [pyvene/models/basic_utils.py:1-200](), [pyvene/models/intervention_utils.py:1-189]()

## Model Support

PyVene supports 20+ model architectures through a registry system. Each model type has mappings that translate abstract component names to actual PyTorch modules.

### Supported Models

**Model Registry Architecture**

```mermaid
graph TB
    User["User specifies:<br/>component='mlp_output'<br/>layer=8"] --> Registry["type_to_module_mapping"]
    Registry --> ModPath["Module Path:<br/>'h[8].mlp'"]
    Registry --> HookType["Hook Type:<br/>CONST_OUTPUT_HOOK"]
    
    ModelClass["Model Class:<br/>GPT2LMHeadModel"] --> Registry
    
    ModPath --> Module["PyTorch Module:<br/>model.h[8].mlp"]
    HookType --> Hook["register_forward_hook()"]
    
    Module --> Hook
    Hook --> Intervention["Intervention applied<br/>during forward pass"]
    
    style Registry fill:#f9f9f9,stroke:#333
    style Module fill:#f9f9f9,stroke:#333
```

### Helper Functions

Convenience functions create pre-configured models for common architectures:

| Function | Model Type | Module |
|----------|------------|--------|
| `create_gpt2()` | GPT-2 | `gpt2.modelings_intervenable_gpt2` |
| `create_llama()` | LLaMA | `llama.modelings_intervenable_llama` |
| `create_gpt_neo()` | GPT-Neo | `gpt_neo.modelings_intervenable_gpt_neo` |
| `create_gpt_neox()` | GPT-NeoX | `gpt_neox.modelings_intervenable_gpt_neox` |
| `create_blip()` | BLIP | `blip.modelings_intervenable_blip` |
| `create_olmo()` | OLMo | `olmo.modelings_intervenable_olmo` |
| `create_gru()` | GRU | `gru.modelings_intervenable_gru` |
| `create_mlp_classifier()` | MLP | `mlp.modelings_intervenable_mlp` |

**Registry Dictionaries:**
- `type_to_module_mapping` - Maps component names to module paths
- `type_to_dimension_mapping` - Maps component names to activation dimensions

See [Section 4: Model Support](4) for details on adding new model types.

Sources: [pyvene/__init__.py:41-66](), [pyvene/models/intervenable_modelcard.py:1-100](), [pyvene/models/modeling_utils.py:147-182]()

## Custom Interventions

You can define custom intervention logic using either lambda functions or custom classes.

### Lambda Interventions

For simple interventions, pass a function directly:

```python
# Zero out specific dimensions
mask = torch.ones(1, seq_len, hidden_dim)
mask[:, position, :] = 0.0

intervenable = pv.IntervenableModel({
    "component": "h[8].mlp.output",
    "intervention": lambda base, source: base * mask
}, model=gpt2)
```

Internally wrapped in `LambdaIntervention` class at [pyvene/models/modeling_utils.py:9-21]().

### Custom Intervention Classes

For complex logic, inherit from base intervention classes:

```python
class MultiplierIntervention(pv.ConstantSourceIntervention):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.multiplier = 99.0
    
    def forward(self, base, source=None, subspaces=None):
        return base * self.multiplier

# Use custom intervention
intervenable = pv.IntervenableModel({
    "layer": 8,
    "component": "block_output",
    "intervention_type": MultiplierIntervention
}, model=gpt2)
```

Sources: [pyvene/models/modeling_utils.py:9-21](), [tests/integration_tests/IntervenableBasicTestCase.py:226-244](), [pyvene_101.ipynb:896-934]()

## Common Patterns and Examples

### Basic Forward Pass with Intervention

```python
# Create an intervenable model with a zero intervention
pv_model = pv.IntervenableModel({
    "layer": 0,
    "component": "mlp_output",
    "source_representation": torch.zeros(model.config.n_embd)
}, model=model)

# Run a forward pass with intervention at token position 3
intervened_outputs = pv_model(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    unit_locations={"base": 3}
)
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:16-32](tests/integration_tests/IntervenableBasicTestCase.py:16-32)

### Collecting Activations

```python
# Create a model with a collect intervention
pv_model = pv.IntervenableModel({
    "layer": 10,
    "component": "block_output",
    "intervention_type": pv.CollectIntervention
}, model=model)

# Run a forward pass and get the collected activations
collected_activations = pv_model(
    base=tokenizer("The capital of Spain is", return_tensors="pt"),
    unit_locations={"sources->base": 3}
)[0][-1]
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:150-169](tests/integration_tests/IntervenableBasicTestCase.py:150-169)

### Model Generation with Intervention

```python
# Create an intervenable model with an addition intervention
pv_model = pv.IntervenableModel([{
    "layer": layer,
    "component": "mlp_output",
    "intervention_type": pv.AdditionIntervention
} for layer in range(model.config.num_layers)], model=model)

# Generate text with intervention
_, intervened_story = pv_model.generate(
    tokenizer("Once upon a time there was", return_tensors="pt"),
    source_representations=embedding_vector,
    max_length=32
)
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:265-289](tests/integration_tests/IntervenableBasicTestCase.py:265-289)

---

# Page: IntervenableModel API

# IntervenableModel API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



This page documents the core API for the `IntervenableModel` class, which is the primary interface for performing interventions on neural network activations in PyVene. For information about specific intervention types, see [Intervention Types](#3).

## Overview

The `IntervenableModel` class wraps a PyTorch model and enables the manipulation of its internal activations during forward passes. This allows for a variety of causal and interpretability analyses, including path patching, causal tracing, and directed activation interventions.

```mermaid
graph TD
    subgraph "IntervenableModel"
        A["__init__"] --> B["forward()"]
        A --> C["generate()"]
        A --> D["save()/load()"]
        B --> E["_intervention_getter()"]
        B --> F["_intervention_setter()"]
        B --> G["_do_intervention()"]
    end
    
    subgraph "Inputs"
        H["base"] --> B
        I["sources"] --> B
        J["unit_locations"] --> B
        K["subspaces"] --> B
    end
    
    subgraph "Outputs"
        B --> L["original_outputs"]
        B --> M["intervened_outputs"]
        B --> N["collected_activations"]
    end

    subgraph "Configuration"
        O["IntervenableConfig"] --> A
        P["RepresentationConfig"] --> O
    end

    subgraph "Interventions"
        Q["VanillaIntervention"] --> G
        R["AdditionIntervention"] --> G
        S["CollectIntervention"] --> G
        T["Custom Interventions"] --> G
    end
```

Sources: [pyvene/models/intervenable_base.py:1-913]()

## Initialization

The `IntervenableModel` class can be initialized with a configuration and a PyTorch model.

```python
pv_model = pv.IntervenableModel(config, model=pytorch_model, **kwargs)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `dict`, `list`, or `IntervenableConfig` | Specifies intervention locations and types |
| `model` | `torch.nn.Module` | The PyTorch model to intervene on |
| `use_fast` | `bool` | Enables faster execution with static intervention locations (optional) |
| `as_adaptor` | `bool` | Passes input arguments to the intervention (optional) |

### Config Format Examples

**Simple Dictionary:**

```python
config = {
    "layer": 0,
    "component": "mlp_output",
    "intervention_type": pv.VanillaIntervention
}
```

**List of Dictionaries:**

```python
config = [
    {"layer": 0, "component": "mlp_output", "group_key": 0},
    {"layer": 2, "component": "block_output", "group_key": 0}
]
```

**IntervenableConfig Object:**

```python
config = pv.IntervenableConfig(
    representations=[
        {"layer": 0, "component": "mlp_output"},
        {"layer": 1, "component": "block_output"}
    ],
    intervention_types=pv.VanillaIntervention,
    mode="parallel"
)
```

Sources: [pyvene/models/intervenable_base.py:45-236](), [pyvene_101.ipynb:146-157](), [tests/integration_tests/IntervenableBasicTestCase.py:19-24]()

## Forward Method

The `forward` method (also callable directly via `__call__`) runs a forward pass with interventions.

```python
outputs = pv_model(
    base=base_inputs,
    sources=source_inputs,
    unit_locations=location_dict,
    subspaces=subspace_indices,
    output_original_output=True
)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `base` | `dict` or `torch.Tensor` | Base inputs to the model (required) |
| `sources` | `list`, `dict`, or `None` | Source inputs for interventions (optional) |
| `unit_locations` | `dict` | Specifies where to intervene (optional) |
| `activations_sources` | `dict` or `None` | Pre-computed activations (optional) |
| `subspaces` | `list`, `int`, or `None` | Dimensions to intervene on (optional) |
| `source_representations` | `torch.Tensor`, `list`, or `dict` | Static source representations (optional) |
| `output_original_output` | `bool` | Whether to include original outputs (default: `False`) |

### Unit Locations Format

The `unit_locations` parameter accepts different formats based on the intervention mode:

**Parallel Mode (default):**

```python
# Intervene at position 3 using sources
unit_locations = {"sources->base": 3}

# Intervene at positions 3 and 4 using the same sources
unit_locations = {"sources->base": [3, 4]}

# Intervene at multiple positions with multiple sources
unit_locations = {"sources->base": ([[[3]], [[4]]], [[[3]], [[4]]])}

# Intervene using a static source representation
unit_locations = {"base": 3}
```

**Serial Mode:**

```python
# Intervene source_0 into source_1, then source_1 into base
unit_locations = {"source_0->source_1": 3, "source_1->base": 4}
```

### Return Value

The method returns a tuple with three elements:

1. `collected_activations`: Collected activations (if using `CollectIntervention`)
2. `original_outputs`: Original model outputs (if `output_original_output=True`)
3. `intervened_outputs`: Intervened model outputs

Sources: [pyvene/models/intervenable_base.py:414-692](), [pyvene_101.ipynb:160-163](), [tests/integration_tests/IntervenableBasicTestCase.py:26-32]()

## Generate Method

For language models, the `generate` method runs text generation with interventions.

```python
original_outputs, intervened_outputs = pv_model.generate(
    base_inputs,
    source_representations=source_vector,
    max_length=50,
    **generation_kwargs
)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `base_inputs` | `dict` or `torch.Tensor` | Base inputs for generation |
| `sources` | `list`, `dict`, or `None` | Source inputs for interventions |
| `source_representations` | `torch.Tensor`, `list`, or `dict` | Static source representations |
| `unit_locations` | `dict` | Where to intervene |
| `subspaces` | `list`, `int`, or `None` | Dimensions to intervene on |
| `intervene_on_prompt` | `bool` | Whether to intervene on prompt tokens |
| `**generation_kwargs` | | Passed to the model's generate method |

### Return Value

The method returns a tuple:
1. `original_outputs`: Original generated sequences
2. `intervened_outputs`: Intervened generated sequences

Sources: [pyvene/models/intervenable_base.py:692-697](), [pyvene_101.ipynb:276-289](), [tests/integration_tests/IntervenableBasicTestCase.py:273-289]()

## Example Intervention Process

```mermaid
sequenceDiagram
    participant User
    participant IntervenableModel
    participant BaseModel
    participant Intervention

    User->>IntervenableModel: forward(base, sources, unit_locations)
    
    IntervenableModel->>BaseModel: Process base input
    
    alt If sources provided
        IntervenableModel->>BaseModel: Process source input
        BaseModel-->>IntervenableModel: Source activations
    end
    
    loop For each intervention point
        IntervenableModel->>Intervention: do_intervention(base_act, source_act, subspaces)
        
        alt Intervention Type
            Intervention-->>Intervention: VanillaIntervention (swap)
            Intervention-->>Intervention: AdditionIntervention (add)
            Intervention-->>Intervention: RotatedSpaceIntervention (transform)
        end
        
        Intervention-->>IntervenableModel: Modified activations
        IntervenableModel->>BaseModel: Continue with modified activations
    end
    
    BaseModel-->>IntervenableModel: Final output
    IntervenableModel-->>User: Return outputs
```

Sources: [pyvene/models/intervenable_base.py:414-692](), [pyvene/models/modeling_utils.py:447-511]()

## Save and Load

The IntervenableModel can be saved to and loaded from disk.

```python
# Save
pv_model.save("./saved_model_dir/")

# Load
loaded_model = pv.IntervenableModel.load("./saved_model_dir/", model=pytorch_model)
```

You can also save to and load from the Hugging Face Hub:

```python
# Save to Hub
pv_model.save(save_directory=None, save_to_hf_hub=True, hf_repo_name="username/model-name")

# Load from Hub
loaded_model = pv.IntervenableModel.load(
    load_directory=None, 
    model=pytorch_model, 
    from_huggingface_hub=True, 
    hf_repo_name="username/model-name"
)
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:296-304]()

## Utility Methods

The IntervenableModel provides several utility methods for common tasks:

### Model Parameter Management

```python
# Get all trainable parameters
params = pv_model.get_trainable_parameters()

# Enable model gradients
pv_model.enable_model_gradients()

# Disable model gradients
pv_model.disable_model_gradients()

# Count parameters
num_params = pv_model.count_parameters(include_model=False)
```

### Activation Management

```python
# Get cached activations
activations = pv_model.get_cached_activations()

# Get cached hot activations
hot_activations = pv_model.get_cached_hot_activations()
```

### Device Management

```python
# Set device
pv_model.set_device("cuda:0")

# Get device
device = pv_model.get_device()
```

Sources: [pyvene/models/intervenable_base.py:290-377]()

## Configuration Components

### IntervenableConfig

The `IntervenableConfig` class defines the intervention configuration:

```python
config = pv.IntervenableConfig(
    representations=[
        {"layer": 0, "component": "mlp_output"},
        {"layer": 1, "component": "block_output"}
    ],
    intervention_types=pv.VanillaIntervention,
    mode="parallel"  # or "serial"
)
```

### RepresentationConfig

Each element in the `representations` list can have these properties:

| Property | Type | Description |
|----------|------|-------------|
| `layer` | `int` | Layer index to intervene on |
| `component` | `str` | Component name (e.g., "mlp_output", "block_output") |
| `unit` | `str` | Intervention unit type: "pos" (position), "h" (head), "h.pos" (head and position) |
| `max_number_of_units` | `int` | Maximum number of units to intervene on |
| `low_rank_dimension` | `int` | Dimension for low-rank interventions |
| `intervention_type` | `class` | Intervention class |
| `intervention` | `callable` | Custom intervention function |
| `subspace_partition` | `list` | Partitions of the embedding space |
| `group_key` | `int` | Group key for grouped interventions |
| `intervention_link_key` | `int` | Key to link interventions |
| `source_representation` | `torch.Tensor` | Static source representation |

Sources: [pyvene/models/intervenable_base.py:11-14](), [pyvene_101.ipynb:436-596]()

## Advanced Features

### Intervention Linking

Link interventions to share weights and apply them together:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "block_output", "intervention_link_key": 0},
    {"layer": 1, "component": "block_output", "intervention_link_key": 0}
])
```

### Intervention Grouping

Group interventions to apply them with the same source:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "block_output", "group_key": 0},
    {"layer": 2, "component": "block_output", "group_key": 0}
])
```

### Subspace Partitioning

Define partitions of the embedding space to intervene on:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "block_output",
     "subspace_partition": [[0, 128], [128, 256]]}
])

# Intervene only on the second partition (dimensions 128-256)
outputs = pv_model(base, sources, unit_locations={"sources->base": 3}, subspaces=1)
```

### Custom Intervention Functions

Define custom intervention functions:

```python
def my_intervention(base, source, subspaces=None):
    # Custom intervention logic
    return base * 0.5 + source * 0.5

pv_model = pv.IntervenableModel({
    "layer": 0, 
    "component": "mlp_output",
    "intervention": my_intervention
}, model=model)
```

Sources: [tests/integration_tests/IntervenableBasicTestCase.py:305-414](), [pyvene_101.ipynb:625-635]()

## Common Intervention Types

PyVene provides several built-in intervention types:

| Intervention Type | Description |
|-------------------|-------------|
| `VanillaIntervention` | Swaps base activations with source activations |
| `AdditionIntervention` | Adds source activations to base activations |
| `SubtractionIntervention` | Subtracts source activations from base activations |
| `ZeroIntervention` | Sets activations to zero |
| `CollectIntervention` | Collects activations without modifying them |
| `RotatedSpaceIntervention` | Intervenes in a rotated space |
| `LowRankRotatedSpaceIntervention` | Intervenes in a low-rank rotated space |
| `BoundlessRotatedSpaceIntervention` | Intervenes with learnable boundaries |
| `SigmoidMaskIntervention` | Applies a learnable sigmoid mask |

Sources: [pyvene/models/interventions.py:23-642]()

## Model Support

`IntervenableModel` supports various model architectures including:

- GPT-2
- LLaMA
- GPT-Neo
- GPT-NeoX
- Qwen
- Qwen2
- BLIP
- OLMo
- ESM
- Gemma
- Mistral
- MLP

Support for new model types can be added by creating appropriate mappings between abstract intervention points and concrete model modules.

Sources: [pyvene/models/intervenable_base.py:135-234]()

---

# Page: Intervention Classes API

# Intervention Classes API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



This document provides a detailed reference for the intervention classes in PyVene, which form the core building blocks for performing neural network interventions. These classes define how activations are modified during model execution and can be used to implement techniques like path patching, causal tracing, and model steering.

For information about how to configure interventions, see [Configuration](#2.2), and for integrating interventions with models, see [IntervenableModel API](#6.1).

## Intervention Class Hierarchy

PyVene implements a flexible class hierarchy for interventions, allowing different intervention behaviors to be combined through multiple inheritance.

```mermaid
classDiagram
    class Intervention {
        +forward(base, source, subspaces)*
        +keep_last_dim: bool
        +use_fast: bool
        +subspace_partition: List
        +embed_dim: int
        +is_source_constant: bool
    }
    
    class LocalistRepresentationIntervention {
        +is_repr_distributed = False
    }
    
    class DistributedRepresentationIntervention {
        +is_repr_distributed = True
    }
    
    class TrainableIntervention {
        +trainable = True
        +tie_weight(linked_intervention)
    }
    
    class ConstantSourceIntervention {
        +is_source_constant = True
    }
    
    class SourcelessIntervention {
        +is_source_constant = True
    }
    
    Intervention <|-- LocalistRepresentationIntervention
    Intervention <|-- DistributedRepresentationIntervention
    Intervention <|-- TrainableIntervention
    Intervention <|-- ConstantSourceIntervention
    Intervention <|-- SourcelessIntervention
    
    class VanillaIntervention {
        +forward(base, source, subspaces)
    }
    
    class AdditionIntervention {
        +forward(base, source, subspaces)
    }
    
    class CollectIntervention {
        +forward(base, source, subspaces)
    }
    
    class ZeroIntervention {
        +forward(base, source, subspaces)
    }
    
    class LowRankRotatedSpaceIntervention {
        +rotate_layer
        +forward(base, source, subspaces)
    }
    
    LocalistRepresentationIntervention <|-- VanillaIntervention
    LocalistRepresentationIntervention <|-- AdditionIntervention
    ConstantSourceIntervention <|-- CollectIntervention
    ConstantSourceIntervention <|-- ZeroIntervention
    
    TrainableIntervention <|-- LowRankRotatedSpaceIntervention
    DistributedRepresentationIntervention <|-- LowRankRotatedSpaceIntervention
```

Sources: [pyvene/models/interventions.py:24-138](). [pyvene/__init__.py:11-34]()

## Base Intervention Class

The `Intervention` class serves as the base for all intervention types in PyVene. It defines the interface that all interventions must implement and provides common functionality.

```python
class Intervention(torch.nn.Module):
    def __init__(self, **kwargs):
        # Initialize common attributes
        
    def forward(self, base, source, subspaces=None):
        # Abstract method to be implemented by subclasses
```

Key attributes:
- `keep_last_dim`: Whether to keep the last dimension during intervention
- `use_fast`: Whether to use optimized execution paths
- `subspace_partition`: Definition of how to partition the embedding space
- `embed_dim`: Dimension of the embedding space
- `interchange_dim`: Dimension for intervention operations
- `is_source_constant`: Whether the source representation is constant

The core method to implement is `forward()`, which takes the base activations, source activations, and optional subspaces to intervene on.

Sources: [pyvene/models/interventions.py:24-83]()

## Intervention Type Categories

PyVene provides several categories of interventions that can be combined through multiple inheritance:

### Representation Type

These classes define how the intervention interacts with the representation space:

- **LocalistRepresentationIntervention**: For interventions that operate on activations in their original space
- **DistributedRepresentationIntervention**: For interventions that operate in a transformed space

Sources: [pyvene/models/interventions.py:82-97]()

### Trainability

Classes that define whether an intervention has learnable parameters:

- **TrainableIntervention**: For interventions with learnable parameters
- **SharedWeightsTrainableIntervention**: For trainable interventions that share weights across multiple instances

Sources: [pyvene/models/interventions.py:100-147]()

### Source Dependency

Classes that define how the intervention depends on source activations:

- **ConstantSourceIntervention**: For interventions with constant source activations
- **SourcelessIntervention**: For interventions that don't require source activations
- **BasisAgnosticIntervention**: For interventions that may modify the basis in an uncontrolled manner

Sources: [pyvene/models/interventions.py:113-138]()

## Core Intervention Implementations

PyVene includes several concrete intervention implementations:

### Basic Interventions

These interventions perform simple operations on activations:

#### VanillaIntervention

Swaps activations from source to base.

```python
# Usage example
intervention = VanillaIntervention()
```

Sources: [pyvene/models/interventions.py:216-235]()

#### AdditionIntervention

Adds source activations to base.

```python
# Usage example
intervention = AdditionIntervention()
```

Sources: [pyvene/models/interventions.py:238-257]()

#### SubtractionIntervention

Subtracts source activations from base.

```python
# Usage example
intervention = SubtractionIntervention()
```

Sources: [pyvene/models/interventions.py:260-280]()

#### ZeroIntervention

Zeros out activations.

```python
# Usage example
intervention = ZeroIntervention()
```

Sources: [pyvene/models/interventions.py:149-168]()

#### CollectIntervention

Collects activations without modifying them. Useful for analyzing model internals.

```python
# Usage example
intervention = CollectIntervention()
```

Sources: [pyvene/models/interventions.py:171-190]()

### Advanced Interventions

These interventions operate in transformed spaces or have more complex behaviors:

#### RotatedSpaceIntervention

Intervenes in a rotated latent space.

```python
# Usage example
intervention = RotatedSpaceIntervention(embed_dim=768)
```

Sources: [pyvene/models/interventions.py:283-310]()

#### LowRankRotatedSpaceIntervention

A low-rank version of rotated space intervention, which can be more parameter-efficient.

```python
# Usage example
intervention = LowRankRotatedSpaceIntervention(embed_dim=768, low_rank_dimension=128)
```

Sources: [pyvene/models/interventions.py:450-510]()

#### BoundlessRotatedSpaceIntervention

Rotated space intervention with a boundary mask, allowing for smoother transitions.

```python
# Usage example
intervention = BoundlessRotatedSpaceIntervention(embed_dim=768)
```

Sources: [pyvene/models/interventions.py:313-368]()

#### SigmoidMaskIntervention

Uses a sigmoid mask for interpolating between base and source activations.

```python
# Usage example
intervention = SigmoidMaskIntervention(embed_dim=768)
```

Sources: [pyvene/models/interventions.py:417-447]()

### Specialized Interventions

These interventions are designed for specific use cases:

#### AutoencoderIntervention

Intervenes in the latent space of an autoencoder.

```python
# Usage example
intervention = AutoencoderIntervention(embed_dim=768, latent_dim=128)
```

Sources: [pyvene/models/interventions.py:576-598](), [pyvene/models/layers.py:63-103]()

#### JumpReLUAutoencoderIntervention

Designed for using Sparse Autoencoders (SAEs) for intervention and model steering.

```python
# Usage example
intervention = JumpReLUAutoencoderIntervention(embed_dim=768, low_rank_dimension=16384)
```

Sources: [pyvene/models/interventions.py:601-609](), [tutorials/basic_tutorials/Sparse_Autoencoder.ipynb:242-265]()

## Intervention Process

The diagram below illustrates how interventions are applied during model execution:

```mermaid
flowchart TD
    Base["Base Activations"] --> InterventionProcess
    Source["Source Activations\n(optional)"] --> InterventionProcess
    Subspaces["Subspaces\n(optional)"] --> InterventionProcess
    
    subgraph InterventionProcess["Intervention Process"]
        direction LR
        doIntervention["do_intervention()"] --> InterventionForward["intervention.forward()"]
        InterventionForward --> doSwap["_do_intervention_by_swap()"]
    end
    
    InterventionProcess --> ModifiedActivations["Modified Activations"]
    
    subgraph InterventionTypes["Intervention Types"]
        direction TB
        Vanilla["VanillaIntervention\n(swap base with source)"]
        Addition["AdditionIntervention\n(add source to base)"]
        Subtraction["SubtractionIntervention\n(subtract source from base)"]
        Rotated["RotatedSpaceIntervention\n(intervene in rotated space)"]
        Collection["CollectIntervention\n(collect activations)"]
    end
    
    InterventionProcess -.-> InterventionTypes
```

The intervention process consists of these key steps:

1. The `do_intervention()` function in `modeling_utils.py` is called with base activations, source activations, and the intervention instance.
2. This function calls the intervention's `forward()` method, passing the necessary arguments.
3. Most interventions use `_do_intervention_by_swap()` to perform the actual operation, which handles tensor manipulations like swapping, adding, or zeroing out activations.
4. The modified activations are returned and inserted back into the model's computation.

Sources: [pyvene/models/modeling_utils.py:448-511](), [pyvene/models/intervention_utils.py:90-189]()

## Integration with IntervenableModel

Interventions are typically used with the `IntervenableModel` class, which wraps a PyTorch model and applies interventions at specified points during execution.

```mermaid
sequenceDiagram
    participant User
    participant IntervenableModel
    participant Intervention
    participant BaseModel
    
    User->>IntervenableModel: forward(base, sources, unit_locations)
    IntervenableModel->>BaseModel: Run model on base input
    
    alt If sources provided
        IntervenableModel->>BaseModel: Run model on source inputs
    end
    
    loop For each intervention point
        BaseModel-->>IntervenableModel: Get activations at intervention point
        IntervenableModel->>Intervention: do_intervention(base_act, source_act, subspaces)
        Intervention-->>IntervenableModel: Return modified activations
        IntervenableModel->>BaseModel: Continue with modified activations
    end
    
    BaseModel-->>IntervenableModel: Return final output
    IntervenableModel-->>User: Return outputs and collected activations
```

In this process:
1. The user calls the `forward()` method of `IntervenableModel` with base inputs, source inputs, and unit locations.
2. The model executes on the base input, and optionally on source inputs.
3. At each intervention point, the base activations are gathered along with source activations.
4. The appropriate intervention is applied to modify the activations.
5. The model continues execution with the modified activations.
6. The final output and any collected activations are returned.

Sources: [pyvene/models/intervenable_base.py:454-507](), [pyvene/models/intervenable_base.py:805-912]()

## Creating Custom Interventions

To create a custom intervention, you can subclass `Intervention` or one of its derivatives and implement the `forward()` method:

```python
class CustomIntervention(Intervention):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize custom attributes
        
    def forward(self, base, source, subspaces=None, **kwargs):
        # Implement custom intervention logic
        return modified_activations
```

For simpler cases, you can also use a lambda function or a custom function as an intervention:

```python
# Using a lambda function
intervention = lambda base, source: base * 2 + source

# Using a custom function
def custom_intervention(base, source):
    return base * torch.sigmoid(source)

# The framework will wrap these in a LambdaIntervention
```

Sources: [pyvene/models/modeling_utils.py:9-21](), [pyvene_101.ipynb:919-935]()

## Common Use Cases

### Basic Activation Swap

Swap activations between a base and source example:

```python
intervention = VanillaIntervention()
```

### Activation Collection

Collect activations without modifying them:

```python
intervention = CollectIntervention()
```

### Directional Activation Subspace (DAS)

Use a low-rank rotated space intervention to identify and manipulate causal variables:

```python
intervention = LowRankRotatedSpaceIntervention(embed_dim=768, low_rank_dimension=1)
```

### Sparse Autoencoder Analysis

Use autoencoder interventions to analyze and steer models via sparse autoencoders:

```python
intervention = JumpReLUAutoencoderIntervention(embed_dim=768, low_rank_dimension=16384)
```

## Implementation Details

### _do_intervention_by_swap Function

This is the core function that performs the actual intervention operation, handling various modes like "interchange", "add", "subtract", and "collect":

```python
def _do_intervention_by_swap(
    base,
    source,
    mode="interchange",
    interchange_dim=None,
    subspaces=None,
    subspace_partition=None,
    use_fast=False,
):
    # Apply the intervention based on the mode and other parameters
    # ...
```

The function handles different cases:
- Intervening on all dimensions up to `interchange_dim`
- Intervening on specific `subspaces`
- Handling subspace partitions
- Optimizing execution with `use_fast`

Sources: [pyvene/models/intervention_utils.py:90-189]()

### Handling Subspaces

Subspaces allow intervening on specific dimensions of the activation space:

- If `subspaces` is `None`, the intervention applies to all dimensions up to `interchange_dim`
- If `subspaces` is provided, the intervention applies only to those dimensions
- If `subspace_partition` is provided, `subspaces` refers to partition indices, which are expanded to actual dimension indices

Sources: [pyvene/models/intervention_utils.py:123-187]()

## Summary Table of Intervention Types

| Intervention Type | Description | Trainable | Source Required | Use Case |
|-------------------|-------------|-----------|----------------|----------|
| VanillaIntervention | Swaps activations from source to base | No | Yes | Basic intervention, path patching |
| AdditionIntervention | Adds source activations to base | No | Yes | Activation addition, model steering |
| SubtractionIntervention | Subtracts source activations from base | No | Yes | Activation subtraction |
| ZeroIntervention | Zeros out activations | No | No | Ablation studies |
| CollectIntervention | Collects activations without modification | No | No | Model analysis |
| RotatedSpaceIntervention | Intervenes in a rotated latent space | Yes | Yes | Finding causal directions |
| LowRankRotatedSpaceIntervention | Low-rank version of rotated space | Yes | Yes | Parameter-efficient DAS |
| BoundlessRotatedSpaceIntervention | Rotated space with boundary mask | Yes | Yes | Smooth boundary DAS |
| SigmoidMaskIntervention | Uses sigmoid mask for interpolation | Yes | Yes | Smooth interpolation |
| AutoencoderIntervention | Intervenes in autoencoder latent space | Yes | Yes | Structured latent space |
| JumpReLUAutoencoderIntervention | For sparse autoencoder integration | Yes | Yes | Sparse autoencoder analysis |

This table provides a quick reference for choosing the appropriate intervention type based on the use case and requirements.

Sources: [pyvene/__init__.py:11-34](), [pyvene/models/interventions.py]()

---

# Page: Configuration API

# Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/__init__.py](pyvene/__init__.py)
- [pyvene/models/configuration_intervenable_model.py](pyvene/models/configuration_intervenable_model.py)
- [pyvene/models/intervenable_base.py](pyvene/models/intervenable_base.py)
- [pyvene/models/interventions.py](pyvene/models/interventions.py)
- [pyvene/models/layers.py](pyvene/models/layers.py)
- [pyvene/models/modeling_utils.py](pyvene/models/modeling_utils.py)
- [pyvene_101.ipynb](pyvene_101.ipynb)
- [tests/integration_tests/IntervenableBasicTestCase.py](tests/integration_tests/IntervenableBasicTestCase.py)
- [tests/unit_tests/ModelUtilsTestCase.py](tests/unit_tests/ModelUtilsTestCase.py)

</details>



This page documents the configuration API used to specify interventions in pyvene. The configuration system provides a declarative way to define where and how to intervene on neural network activations. For information about executing interventions with these configurations, see [IntervenableModel API](#7.1). For details on the intervention types that can be configured, see [Intervention Classes API](#7.2).

## Overview

The configuration API consists of two primary classes:

- **`RepresentationConfig`**: A namedtuple defining a single intervention point with all its parameters
- **`IntervenableConfig`**: A wrapper class managing one or more `RepresentationConfig` objects, specifying execution mode and intervention ordering

These configurations are passed to `IntervenableModel` during initialization to set up the intervention machinery, including hook registration, intervention instantiation, and execution orchestration.

---

## RepresentationConfig

`RepresentationConfig` is a namedtuple that specifies all parameters for a single intervention point. It defines where to intervene (layer, component, unit), what intervention to apply, and how to configure it.

### Structure

```mermaid
graph TB
    RC[RepresentationConfig]
    
    subgraph "Location Parameters"
        L[layer: int]
        C[component: str]
        U[unit: str]
        MU[max_number_of_units: int]
        MK[moe_key: int/None]
    end
    
    subgraph "Intervention Parameters"
        IT[intervention_type: Type]
        INT[intervention: Instance/None]
        LRD[low_rank_dimension: int/None]
        LD[latent_dim: int/None]
    end
    
    subgraph "Linking & Grouping"
        SP[subspace_partition: List/None]
        GK[group_key: int/None]
        ILK[intervention_link_key: int/None]
    end
    
    subgraph "Source Representations"
        SR[source_representation: Tensor/None]
        HSR[hidden_source_representation: Any/None]
    end
    
    RC --> L
    RC --> C
    RC --> U
    RC --> MU
    RC --> MK
    RC --> IT
    RC --> INT
    RC --> LRD
    RC --> LD
    RC --> SP
    RC --> GK
    RC --> ILK
    RC --> SR
    RC --> HSR
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `layer` | `int` | `0` | Layer index to intervene at |
| `component` | `str` | `"block_output"` | Component name (e.g., `"mlp_output"`, `"attention_output"`) |
| `unit` | `str` | `"pos"` | Unit of intervention: `"pos"` (position), `"h"` (head), `"h.pos"` (head+position), `"t"` (timestep) |
| `max_number_of_units` | `int` | `1` | Maximum number of units to intervene on simultaneously |
| `low_rank_dimension` | `int/None` | `None` | Rank for `LowRankRotatedSpaceIntervention` |
| `intervention_type` | `Type/None` | `None` | Intervention class (e.g., `VanillaIntervention`) |
| `intervention` | `Instance/None` | `None` | Pre-instantiated intervention object or lambda function |
| `subspace_partition` | `List/None` | `None` | List defining dimension subspaces, e.g., `[[0,128], [128,256]]` |
| `group_key` | `int/None` | `None` | Key for grouping interventions executed together |
| `intervention_link_key` | `int/None` | `None` | Key for linking interventions to share parameters |
| `moe_key` | `int/None` | `None` | Expert index for Mixture-of-Experts models |
| `source_representation` | `Tensor/None` | `None` | Static source tensor for constant interventions |
| `hidden_source_representation` | `Any/None` | `None` | Hidden source for advanced use cases |
| `latent_dim` | `int/None` | `None` | Latent dimension for `AutoencoderIntervention` |

### Creation Patterns

`RepresentationConfig` can be created explicitly or implicitly through dict/list casting:

```python
# Explicit creation
from pyvene import RepresentationConfig
config = RepresentationConfig(
    layer=0,
    component="mlp_output",
    unit="pos",
    intervention_type=VanillaIntervention
)

# Dict-based (lazy initialization)
config_dict = {
    "layer": 0,
    "component": "mlp_output",
    "intervention_type": VanillaIntervention
}

# List-based (positional arguments)
config_list = [0, "mlp_output", "pos", 1, None, VanillaIntervention]
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21]()

---

## IntervenableConfig

`IntervenableConfig` wraps one or more `RepresentationConfig` objects and manages the overall intervention strategy, including execution mode and intervention ordering.

### Class Diagram

```mermaid
graph TB
    IC["IntervenableConfig"]
    
    subgraph "Core Fields"
        REPS["representations: List[RepresentationConfig]"]
        TYPES["intervention_types: Type or List[Type]"]
        MODE["mode: str ('parallel'/'serial')"]
        SK["sorted_keys: List[str]/None"]
    end
    
    subgraph "Legacy Fields"
        MT["model_type: str/None"]
        ID["intervention_dimensions: Any/None"]
        ICS["intervention_constant_sources: Any/None"]
    end
    
    IC --> REPS
    IC --> TYPES
    IC --> MODE
    IC --> SK
    IC --> MT
    IC --> ID
    IC --> ICS
    
    REPS -.->|"contains"| RC1["RepresentationConfig 1"]
    REPS -.->|"contains"| RC2["RepresentationConfig 2"]
    REPS -.->|"contains"| RCN["RepresentationConfig N"]
```

### Constructor

```python
IntervenableConfig(
    representations=[RepresentationConfig()],
    intervention_types=VanillaIntervention,
    mode="parallel",
    sorted_keys=None,
    model_type=None,
    intervention_dimensions=None,
    intervention_constant_sources=None,
    **kwargs
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `representations` | `List[RepresentationConfig/dict/list]` | `[RepresentationConfig()]` | Intervention point specifications |
| `intervention_types` | `Type` or `List[Type]` | `VanillaIntervention` | Intervention class(es) to use globally |
| `mode` | `str` | `"parallel"` | Execution mode: `"parallel"` (independent) or `"serial"` (chained) |
| `sorted_keys` | `List[str]/None` | `None` | Pre-computed intervention ordering (for loaded models) |
| `model_type` | `str/None` | `None` | Deprecated field for model type tracking |
| `intervention_dimensions` | `Any/None` | `None` | Deprecated field for dimension tracking |
| `intervention_constant_sources` | `Any/None` | `None` | Deprecated field for source tracking |

### Initialization Flow

```mermaid
graph TD
    START["IntervenableConfig.__init__()"]
    
    CHECK{"Is representations a list?"}
    WRAP["Wrap in list"]
    CAST["Cast each to RepresentationConfig"]
    
    OVERRIDE{"Any repr has intervention_type?"}
    USE_GLOBAL["Use global intervention_types"]
    USE_LOCAL["Use per-representation types"]
    
    VALIDATE["Validate all types specified"]
    STORE["Store in self.representations"]
    END["Return instance"]
    
    START --> CHECK
    CHECK -->|No| WRAP
    CHECK -->|Yes| CAST
    WRAP --> CAST
    
    CAST --> OVERRIDE
    OVERRIDE -->|No| USE_GLOBAL
    OVERRIDE -->|Yes| USE_LOCAL
    
    USE_GLOBAL --> VALIDATE
    USE_LOCAL --> VALIDATE
    VALIDATE --> STORE
    STORE --> END
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:24-83]()

### Representation Casting

The constructor accepts multiple input formats and casts them to `RepresentationConfig`:

```mermaid
graph LR
    subgraph "Input Formats"
        D["dict"]
        L["list"]
        RC["RepresentationConfig"]
    end
    
    subgraph "Casting Logic"
        CAST_DICT["RepresentationConfig(**dict)"]
        CAST_LIST["RepresentationConfig(*list)"]
        PASS["Pass through"]
    end
    
    subgraph "Output"
        OUT["casted_representations"]
    end
    
    D --> CAST_DICT
    L --> CAST_LIST
    RC --> PASS
    
    CAST_DICT --> OUT
    CAST_LIST --> OUT
    PASS --> OUT
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:40-52]()

---

## Usage Patterns

### Single Intervention Configuration

The simplest case: one intervention point using a dict:

```python
import pyvene as pv

# Lazy dict-based config
config = pv.IntervenableConfig({
    "layer": 0,
    "component": "mlp_output",
    "source_representation": torch.zeros(768)
})

# Equivalent explicit config
config = pv.IntervenableConfig(
    representations=[pv.RepresentationConfig(
        layer=0,
        component="mlp_output",
        source_representation=torch.zeros(768)
    )]
)

# Initialize IntervenableModel
intervenable = pv.IntervenableModel(config, model=gpt2)
```

**Sources:** [pyvene_101.ipynb:19-24](), [tests/integration_tests/IntervenableBasicTestCase.py:19-24]()

### Multiple Interventions with Global Type

Specify multiple intervention points using the same intervention type:

```python
config = pv.IntervenableConfig(
    representations=[
        {"layer": 0, "component": "mlp_output"},
        {"layer": 2, "component": "mlp_output"},
        {"layer": 4, "component": "attention_output"}
    ],
    intervention_types=pv.VanillaIntervention,
    mode="parallel"
)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:310-327]()

### Per-Representation Intervention Types

Override global type with per-representation specifications:

```python
config = pv.IntervenableConfig([
    {
        "layer": 0,
        "component": "mlp_output",
        "intervention_type": pv.VanillaIntervention
    },
    {
        "layer": 2,
        "component": "block_output",
        "intervention_type": pv.LowRankRotatedSpaceIntervention,
        "low_rank_dimension": 8
    },
    {
        "layer": 4,
        "component": "attention_output",
        "intervention_type": pv.CollectIntervention
    }
])
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:56-76]()

### Subspace Partitioning

Define dimension subspaces for targeted interventions:

```python
config = pv.IntervenableConfig({
    "layer": 0,
    "component": "block_output",
    "subspace_partition": [[0, 128], [128, 256], [256, 384]],
    "intervention_type": pv.VanillaIntervention
})

# Later, target specific subspace during forward pass
output = intervenable(base, sources, subspaces=[1])  # Target dims 128-256
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:360-380]()

### Intervention Linking

Share parameters across multiple intervention points:

```python
config = pv.IntervenableConfig([
    {
        "layer": 0,
        "component": "block_output",
        "subspace_partition": [[0, 128], [128, 256]],
        "intervention_link_key": 0  # Shared key
    },
    {
        "layer": 2,
        "component": "block_output",
        "subspace_partition": [[0, 128], [128, 256]],
        "intervention_link_key": 0  # Same key = shared parameters
    }
],
intervention_types=pv.LowRankRotatedSpaceIntervention)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:386-414]()

### Intervention Grouping

Group interventions to execute together in serial mode:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "block_output", "group_key": 0},
    {"layer": 2, "component": "block_output", "group_key": 0},
    {"layer": 4, "component": "block_output", "group_key": 1},
    {"layer": 6, "component": "block_output", "group_key": 1}
],
intervention_types=pv.VanillaIntervention)

# Groups 0 and 1 will be executed separately
# Within each group, interventions execute in layer order
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:306-327](), [pyvene/models/intervenable_base.py:207-235]()

---

## Dynamic Configuration Modification

### Adding Interventions

Use `add_intervention()` to extend an existing configuration:

```python
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "block_output",
    "intervention_type": pv.VanillaIntervention
})

# Add a collection intervention downstream
config.add_intervention({
    "layer": 10,
    "component": "block_output",
    "intervention_type": pv.CollectIntervention
})

intervenable = pv.IntervenableModel(config, model=gpt2)
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:85-108](), [tests/integration_tests/IntervenableBasicTestCase.py:176-199]()

---

## Configuration to IntervenableModel Mapping

### Initialization Process

```mermaid
graph TD
    CONFIG["IntervenableConfig"]
    IM_INIT["IntervenableModel.__init__()"]
    
    PARSE["Parse representations"]
    CREATE_INT["Instantiate interventions"]
    REG_HOOKS["Register PyTorch hooks"]
    BUILD_GROUPS["Build intervention groups"]
    
    subgraph "For each RepresentationConfig"
        GET_KEY["Generate unique key"]
        GET_DIM["Get component dimension"]
        INST_INT["Create intervention instance"]
        GET_HOOK["Get module hook location"]
        STORE["Store in self.interventions"]
    end
    
    CONFIG --> IM_INIT
    IM_INIT --> PARSE
    PARSE --> CREATE_INT
    
    CREATE_INT --> GET_KEY
    GET_KEY --> GET_DIM
    GET_DIM --> INST_INT
    INST_INT --> GET_HOOK
    GET_HOOK --> STORE
    
    STORE --> REG_HOOKS
    REG_HOOKS --> BUILD_GROUPS
    
    BUILD_GROUPS --> READY["IntervenableModel ready"]
```

The mapping from configuration to intervention machinery:

1. **Key Generation** [pyvene/models/intervenable_base.py:269-288](): Each `RepresentationConfig` gets a unique key: `f"layer_{layer}_comp_{component}_unit_{unit}_nunit_{n}#{collision_counter}"`

2. **Dimension Resolution** [pyvene/models/intervenable_base.py:134-143](): Component dimensions are resolved from model config using `get_dimension_by_component()`

3. **Intervention Instantiation** [pyvene/models/intervenable_base.py:124-144]():
   - If `representation.intervention` is provided, use it directly
   - Otherwise, instantiate using `intervention_type` with all metadata from `RepresentationConfig`
   - Pass `embed_dim` derived from component dimension

4. **Hook Registration** [pyvene/models/intervenable_base.py:167-175](): Use `get_module_hook()` to attach hooks to target PyTorch modules

5. **Linking Resolution** [pyvene/models/intervenable_base.py:146-159](): If `intervention_link_key` is specified, reuse existing intervention instead of creating new one

6. **Group Construction** [pyvene/models/intervenable_base.py:207-235]():
   - If `group_key` is provided, group interventions by key
   - Otherwise, assign each intervention to unique group
   - Groups are sorted in ascending order

**Sources:** [pyvene/models/intervenable_base.py:119-235]()

---

## Configuration Serialization

### String Representation

The `__repr__()` method provides human-readable configuration display:

```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output"},
    {"layer": 2, "component": "attention_output"}
])

print(config)
```

Output format:
```json
IntervenableConfig
{
    "model_type": "None",
    "representations": [
        {
            "layer": 0,
            "component": "mlp_output",
            "unit": "pos",
            "max_number_of_units": 1,
            ...
        },
        {
            "layer": 2,
            "component": "attention_output",
            ...
        }
    ],
    "intervention_types": "<class 'pyvene.models.interventions.VanillaIntervention'>",
    "mode": "parallel",
    "sorted_keys": "None",
    "intervention_dimensions": "None"
}
```

Complex objects (tensors, intervention instances) are replaced with `"PLACEHOLDER"` string for readability.

**Sources:** [pyvene/models/configuration_intervenable_model.py:110-137]()

### Saving and Loading

Configurations are saved alongside intervention weights:

```python
# Save
intervenable.save("./checkpoint/")
# Saves config.json and intervention weights

# Load
loaded_intervenable = pv.IntervenableModel.load(
    "./checkpoint/",
    model=gpt2
)
```

The `sorted_keys` field is populated during saving to preserve intervention ordering.

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:291-304](), [pyvene/models/intervenable_base.py:186-189]()

---

## Advanced Configuration Patterns

### Path Patching Configuration

Create complex intervention schemas for path patching experiments:

```python
def path_patching_config(layer, last_layer, component="head_attention_value_output", unit="h.pos"):
    intervening_component = [{
        "layer": layer,
        "component": component,
        "unit": unit,
        "group_key": 0
    }]
    
    restoring_components = []
    if not component.startswith("mlp_"):
        restoring_components += [{
            "layer": layer,
            "component": "mlp_output",
            "group_key": 1
        }]
    
    for i in range(layer+1, last_layer):
        restoring_components += [
            {"layer": i, "component": "attention_output", "group_key": 1},
            {"layer": i, "component": "mlp_output", "group_key": 1}
        ]
    
    return pv.IntervenableConfig(intervening_component + restoring_components)

config = path_patching_config(layer=4, last_layer=12)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:481-498]()

### Multi-Head Attention Interventions

Target specific attention heads with position-wise granularity:

```python
config = pv.IntervenableConfig({
    "layer": 8,
    "component": "head_attention_value_output",
    "unit": "h.pos",  # Both head and position
    "intervention_type": pv.CollectIntervention
})

intervenable = pv.IntervenableModel(config, model=gpt2)

# Collect from head 3, position 5
collected = intervenable(
    base=tokenizer(text, return_tensors="pt"),
    unit_locations={"base": pv.GET_LOC((3, 5))},
    subspaces=[0]  # Target specific neuron
)
```

**Sources:** [tests/integration_tests/IntervenableBasicTestCase.py:201-224](), [pyvene_101.ipynb:866-888]()

### Lambda Interventions

Use functions or lambda expressions without formal intervention classes:

```python
config = pv.IntervenableConfig({
    "component": "h[0].mlp.output",
    "intervention": lambda b, s: b * 0.5  # Scale activations
})

# With subspace parameter
def custom_intervention(base, source, subspaces):
    mask = torch.ones_like(base)
    if subspaces is not None:
        mask[:, subspaces[0], :] = 0.0
    return base * mask

config = pv.IntervenableConfig({
    "component": "h[2].attention.output",
    "intervention": custom_intervention
})
```

**Sources:** [pyvene_101.ipynb:330-344](), [pyvene_101.ipynb:384-403]()

---

## Parameter Reference Table

### RepresentationConfig Complete Parameter List

| Parameter | Type | Required | Default | Notes |
|-----------|------|----------|---------|-------|
| `layer` | `int` | No | `0` | Layer index (0-based) |
| `component` | `str` | No | `"block_output"` | Abstract component name or direct module path |
| `unit` | `str` | No | `"pos"` | `"pos"`, `"h"`, `"h.pos"`, or `"t"` |
| `max_number_of_units` | `int` | No | `1` | Maximum concurrent intervention units |
| `low_rank_dimension` | `int` | No | `None` | Required for `LowRankRotatedSpaceIntervention` |
| `intervention_type` | `Type` | No | `None` | Intervention class; overrides global if specified |
| `intervention` | `Instance/Callable` | No | `None` | Pre-instantiated intervention or lambda |
| `subspace_partition` | `List[List[int]]` | No | `None` | Dimension ranges: `[[start, end], ...]` or discrete indices |
| `group_key` | `int` | No | `None` | For serial execution grouping |
| `intervention_link_key` | `int` | No | `None` | For parameter sharing across interventions |
| `moe_key` | `int` | No | `None` | Expert index in MoE architectures |
| `source_representation` | `Tensor` | No | `None` | Static source for constant interventions |
| `hidden_source_representation` | `Any` | No | `None` | Advanced hidden source mechanism |
| `latent_dim` | `int` | No | `None` | Required for `AutoencoderIntervention` |

### IntervenableConfig Parameter Constraints

| Parameter | Constraint | Behavior |
|-----------|-----------|----------|
| `intervention_types` | Must match length of `representations` if list | Applied to each representation in order |
| `mode` | Must be `"parallel"` or `"serial"` | Determines intervention execution flow |
| `group_key` | Must be ascending order | Interventions executed in group order |
| `intervention_link_key` | Same key across representations | First intervention object is reused |
| `intervention_type` vs `intervention` | Only one should be specified per representation | `intervention` takes precedence |

**Sources:** [pyvene/models/configuration_intervenable_model.py:11-21](), [pyvene/models/configuration_intervenable_model.py:24-83]()

---

## Common Configuration Errors

### Error: Missing intervention_type

```python
# ❌ Error: When using add_intervention, type must be specified
config = pv.IntervenableConfig({"layer": 0, "component": "mlp_output"})
config.add_intervention({"layer": 2, "component": "mlp_output"})
# ValueError: intervention_type should be provided.
```

**Fix:** Always specify `intervention_type` when using `add_intervention()`:
```python
config.add_intervention({
    "layer": 2,
    "component": "mlp_output",
    "intervention_type": pv.VanillaIntervention
})
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:101-103]()

### Error: Mixed intervention_type specification

```python
# ❌ Error: Inconsistent specification
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output", "intervention_type": pv.VanillaIntervention},
    {"layer": 2, "component": "mlp_output"}  # Missing type
])
# ValueError: intervention_type if used should be specified for all
```

**Fix:** Either use global `intervention_types` or specify for all representations:
```python
# Option 1: Global
config = pv.IntervenableConfig(
    [{"layer": 0, "component": "mlp_output"}, {"layer": 2, "component": "mlp_output"}],
    intervention_types=pv.VanillaIntervention
)

# Option 2: Per-representation
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output", "intervention_type": pv.VanillaIntervention},
    {"layer": 2, "component": "mlp_output", "intervention_type": pv.CollectIntervention}
])
```

**Sources:** [pyvene/models/configuration_intervenable_model.py:72-75]()

### Error: Invalid group_key ordering

```python
# ❌ Error: Non-ascending group keys
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output", "group_key": 1},
    {"layer": 2, "component": "mlp_output", "group_key": 0}
])
# ValueError: Must be ascending order.
```

**Fix:** Ensure `group_key` values are in ascending order:
```python
config = pv.IntervenableConfig([
    {"layer": 0, "component": "mlp_output", "group_key": 0},
    {"layer": 2, "component": "mlp_output", "group_key": 1}
])
```

**Sources:** [pyvene/models/intervenable_base.py:219-227]()

---

## Sources

Primary implementation:
- [pyvene/models/configuration_intervenable_model.py:1-138]()
- [pyvene/models/intervenable_base.py:11-14]()
- [pyvene/models/intervenable_base.py:50-235]()

Usage examples and tests:
- [pyvene_101.ipynb:15-82]()
- [pyvene_101.ipynb:476-623]()
- [tests/integration_tests/IntervenableBasicTestCase.py:8-673]()

Helper utilities:
- [pyvene/models/modeling_utils.py:112-144]()
- [pyvene/models/modeling_utils.py:147-182]()

Public API exports:
- [pyvene/__init__.py:10-11]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/guides/causal_abstraction.rst](docs/source/guides/causal_abstraction.rst)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This guide provides comprehensive instructions for developers who want to contribute to PyVene, a Python library for neural network interventions. The document covers development environment setup, code structure, contribution workflows, testing, documentation, and release procedures.

For information about NDIF integration specifically, see [NDIF Integration](#7.1). For more detailed testing guidance, see [Testing](#7.2).

## Development Environment Setup

Setting up your environment correctly is crucial for effective development with PyVene.

### Prerequisites

- Python 3.9 or higher
- Git

### Installation Steps

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/yourusername/pyvene.git
   cd pyvene
   ```

2. **Uninstall existing PyVene (if installed)** to avoid import conflicts:
   ```bash
   pip uninstall pyvene
   ```

3. **Install in development mode**:
   ```bash
   pip install -e ".[dev]"
   ```

The development dependencies are specified in `pyproject.toml` and include:
- flake8 for linting
- pytest for testing
- ipykernel for notebook support

Sources: [pyproject.toml:35-40](), [CONTRIBUTING.md:16-20]()

## Code Structure

PyVene is organized into a modular architecture as illustrated in the diagram below:

```mermaid
graph TD
    A["PyVene Core System"] --> B["IntervenableModel"]
    A --> C["Configuration"]
    A --> D["Interventions"]
    A --> E["Model Support"]
    
    C --> C1["IntervenableConfig"]
    C --> C2["RepresentationConfig"]
    
    D --> D1["Basic Interventions"]
    D --> D2["Advanced Interventions"]
    D --> D3["Trainable Interventions"]
    
    D1 --> D1a["VanillaIntervention"]
    D1 --> D1b["AdditionIntervention"]
    D1 --> D1c["SubtractionIntervention"]
    D1 --> D1d["ZeroIntervention"]
    D1 --> D1e["CollectIntervention"]
    
    D2 --> D2a["RotatedSpaceIntervention"]
    D2 --> D2b["LowRankRotatedSpaceIntervention"]
    D2 --> D2c["BoundlessRotatedSpaceIntervention"]
    D2 --> D2d["SigmoidMaskIntervention"]
    
    E --> E1["GPT-2 Support"]
    E --> E2["LLaMA Support"]
    E --> E3["OLMo Support"]
    E --> E4["Other Models"]
```

### Code Organization

This diagram shows the main classes and their relationships within PyVene:

```mermaid
graph TD
    subgraph "Core Framework Components"
        A1["IntervenableModel"] --- A2["RepresentationConfig"]
        A1 --- A3["IntervenableConfig"]
        A1 --- A4["Intervention"]
    end
    
    subgraph "Model Support"
        B1["create_gpt2"]
        B2["create_llama"]
        B3["create_gpt_neo"]
        B4["create_gpt_neox"]
        B5["Other Model Creators"]
    end
    
    subgraph "Intervention Types"
        C1["Intervention (Base Class)"]
        C1 --- C2["VanillaIntervention"]
        C1 --- C3["AdditionIntervention"]
        C1 --- C4["RotatedSpaceIntervention"]
        C1 --- C5["Other Interventions"]
    end
    
    A1 -- "uses" --> B1
    A1 -- "uses" --> B2
    A1 -- "uses" --> B3
    A1 -- "applies" --> C1
```

Sources: [tests/utils.py:17-27]()

## Contribution Workflow

The recommended contribution process for PyVene is illustrated below:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit PR"]
    F --> G["CI/CD Checks"]
    G --> H["Code Review"]
    H --> I["Merge"]
    
    E -.->|"Tests Fail"| D
    G -.->|"Checks Fail"| D
    H -.->|"Review Feedback"| D
```

### PR Format Requirements

1. **Title Format**: `[Priority Tag] Short Title`
   - Priority tags: `[P0]` (highest) to `[P2]`, `[Bug Fix]`, `[Minor]`, or `[External]` for external contributors

2. **Description Template**:
   ```
   **Descriptions**:
   
   [Describe your PR Here]
   
   
   **Testing Done**:
   
   [Provide logs, screen-shots, and files that contain tests you have done]
   ```

Sources: [CONTRIBUTING.md:6-46]()

## Testing

Testing is a critical part of the PyVene development process. All new methods and APIs require unit tests.

### Running Tests Locally

To run all tests:
```bash
python -m unittest discover -p '*TestCase.py'
```

To run a specific test case:
```bash
python -m unittest tests.integration_tests.ComplexInterventionWithGPT2TestCase
```

Sources: [CONTRIBUTING.md:23-33](), [.github/workflows/python-app.yml:37-39]()

### Testing Workflow

The automated testing workflow in PyVene is illustrated below:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Tests as "Tests (tests/*.py)"
    participant CI as "GitHub Actions"
    participant Repo as "GitHub Repository"
    
    Dev->>Tests: Run unittest
    Tests-->>Dev: Test results
    Dev->>Repo: Push changes
    Repo->>CI: Trigger workflow
    CI->>CI: Run flake8
    CI->>CI: Run unittest
    CI->>CI: Build documentation
    CI-->>Repo: Update status
    Repo-->>Dev: PR status
```

### Testing Utilities

PyVene provides several testing utilities in `tests/utils.py`, including:

| Utility Function | Purpose |
|------------------|---------|
| `DO_INTERVENTION` | Apply interventions to hidden states during testing |
| `GPT2_RUN` | Run GPT-2 forward pass with interventions |
| `Llama_RUN` | Run LLaMA forward pass with interventions |
| `split_heads` | Helper for attention mechanism testing |
| `merge_heads` | Helper for attention mechanism testing |

Sources: [tests/utils.py:80-83](), [tests/utils.py:210-241](), [tests/utils.py:438-472]()

## Documentation

### Building Documentation Locally

1. **Install documentation dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r docs/requirements.txt
   ```

2. **Build and serve documentation**:
   ```bash
   cd docs
   make html
   python -m http.server
   ```

3. **View the documentation** at [localhost:8000/build/html](http://localhost:8000/build/html)

Sources: [CONTRIBUTING.md:58-71](), [.github/workflows/documentation.yml:14-20]()

### Documentation Workflow

```mermaid
flowchart TD
    A["Edit Documentation Files"] --> B["Build Locally"]
    B --> C["Check in Browser"]
    C --> D["Push to GitHub"]
    D --> E["GitHub Actions"]
    E --> F["Published to GitHub Pages"]
    
    C -.->|"Needs Changes"| A
```

The documentation is built using Sphinx and deployed to GitHub Pages. The main configuration file is `docs/source/conf.py`, which specifies the extensions, templates, and build options.

Sources: [.github/workflows/documentation.yml:1-28](), [docs/source/conf.py:1-87]()

## Release Process

PyVene follows semantic versioning (MAJOR.MINOR.PATCH). Releases are published to PyPI using the `hatchling` build system.

### Package Structure

The package structure is controlled by `pyproject.toml`, which specifies:

```mermaid
graph TD
    A["pyproject.toml"] --> B["Package Metadata"]
    A --> C["Dependencies"]
    A --> D["Build Configuration"]
    
    B --> B1["name = 'pyvene'"]
    B --> B2["version = '0.1.8'"]
    B --> B3["authors"]
    
    C --> C1["Core Dependencies"]
    C --> C2["Dev Dependencies"]
    
    C1 --> C1a["torch>=2.0.0"]
    C1 --> C1b["transformers>=4.45.1"]
    C1 --> C1c["datasets>=3.0.1"]
    
    C2 --> C2a["flake8>=7.1.1"]
    C2 --> C2b["pytest>=8.3.4"]
    C2 --> C2c["ipykernel>=6.29.5"]
    
    D --> D1["hatchling build system"]
    D --> D2["package inclusion rules"]
    D --> D3["test configuration"]
```

The included files are specified in the `tool.hatch.build.include` section of `pyproject.toml`.

Sources: [pyproject.toml:1-76]()

## Continuous Integration

PyVene uses GitHub Actions for continuous integration, configured in the workflow files in the `.github/workflows/` directory:

| Workflow File | Purpose |
|---------------|---------|
| `python-app.yml` | Runs linting and tests on push and pull requests |
| `documentation.yml` | Builds and deploys documentation |

These workflows ensure code quality and help maintain a high standard of documentation.

Sources: [.github/workflows/python-app.yml:1-40](), [.github/workflows/documentation.yml:1-28]()

## Conclusion

This development guide should provide all the information needed to start contributing to PyVene. If you have questions or need clarification, please open an issue on the GitHub repository.

Remember that the key to successful contributions is following the testing requirements and documentation standards outlined in this guide.

---

# Page: Getting Started with Development

# Getting Started with Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/guides/causal_abstraction.rst](docs/source/guides/causal_abstraction.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [pyproject.toml](pyproject.toml)
- [pyvene/models/README.md](pyvene/models/README.md)
- [pyvene/models/gpt_oss/__init__.py](pyvene/models/gpt_oss/__init__.py)
- [pyvene/models/gpt_oss/modelings_intervenable_gpt_oss.py](pyvene/models/gpt_oss/modelings_intervenable_gpt_oss.py)
- [tutorials/basic_tutorials/gpt-oss.ipynb](tutorials/basic_tutorials/gpt-oss.ipynb)
- [uv.lock](uv.lock)

</details>



This page provides guidance for developers who want to contribute to pyvene or extend its functionality. It covers setting up a development environment, running tests locally, and following contribution guidelines. For information about writing tests, see [Testing](#8.2). For adding support for new model architectures, see [Adding New Models](#8.3).

## Prerequisites

Before starting development on pyvene, ensure you have:

- Python 3.9 or higher installed
- Git for version control
- A CUDA-capable GPU (recommended for testing interventions on large models)

**Sources:** [pyproject.toml:18]()

## Setting Up the Development Environment

### Cloning the Repository

Clone the pyvene repository from GitHub:

```bash
git clone git@github.com:stanfordnlp/pyvene.git
cd pyvene
```

### Uninstalling Existing pyvene Installation

If you have previously installed pyvene from PyPI, you must uninstall it to avoid import conflicts during development:

```bash
pip uninstall pyvene
```

This ensures that your local development version takes precedence over any installed package.

**Sources:** [CONTRIBUTING.md:16-20]()

### Installing in Development Mode

Install pyvene in editable mode with development dependencies:

```bash
pip install -e .
```

For development tools (testing, linting, notebook support), install the development dependency group:

```bash
pip install -e ".[dev]"
```

Alternatively, if using `uv` (a faster package manager):

```bash
uv pip install -e .
```

The `-e` flag installs the package in editable mode, meaning changes to the source code are immediately reflected without reinstalling.

**Sources:** [docs/source/index.rst:57-65](), [pyproject.toml:35-40]()

### Development Dependencies

The following development tools are included in the `dev` dependency group:

| Package | Version | Purpose |
|---------|---------|---------|
| `flake8` | ≥7.1.1 | Code linting and style checking |
| `pytest` | ≥8.3.4 | Test framework |
| `ipykernel` | ≥6.29.5 | Jupyter notebook support |

**Sources:** [pyproject.toml:35-40]()

## Development Workflow

```mermaid
graph TB
    Clone["git clone pyvene"]
    Uninstall["pip uninstall pyvene"]
    Install["pip install -e ."]
    Develop["Modify code in pyvene/"]
    Test["python -m unittest discover"]
    Lint["flake8"]
    Commit["git commit"]
    PR["Create Pull Request"]
    
    Clone --> Uninstall
    Uninstall --> Install
    Install --> Develop
    Develop --> Test
    Test --> Lint
    Lint --> Commit
    Commit --> PR
    
    style Test fill:#f9f9f9,stroke:#333
    style Lint fill:#f9f9f9,stroke:#333
```

**Sources:** [CONTRIBUTING.md:1-73]()

## Running Tests

### Test Discovery and Execution

pyvene uses Python's `unittest` framework for testing. All test files follow the naming convention `*TestCase.py` and are located in the `tests/` directory.

To run all tests in discovery mode:

```bash
cd pyvene
python -m unittest discover -p '*TestCase.py'
```

The `-p '*TestCase.py'` pattern matches all test case files in the test suite.

**Sources:** [CONTRIBUTING.md:22-27]()

### Running Specific Test Cases

To run a specific test case, use the full module path:

```bash
cd pyvene
python -m unittest tests.integration_tests.ComplexInterventionWithGPT2TestCase
```

This is useful for debugging or testing specific functionality without running the entire test suite.

**Sources:** [CONTRIBUTING.md:28-32]()

### Pytest Configuration

The project is configured to use pytest as an alternative test runner. The pytest configuration is specified in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["*Test", "Test*"]
python_functions = ["test_*"]
addopts = "-v"
```

To run tests with pytest:

```bash
pytest tests/
```

**Sources:** [pyproject.toml:65-70]()

### Test Structure

```mermaid
graph TB
    subgraph "Test Organization"
        Tests["tests/"]
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        
        Tests --> Unit
        Tests --> Integration
        
        Unit --> TestInterventions["*TestCase.py<br/>Test individual interventions"]
        Integration --> TestModels["*TestCase.py<br/>Test with actual models"]
    end
    
    subgraph "Test Execution"
        Discover["unittest discover"]
        Pattern["-p '*TestCase.py'"]
        Run["Execute all matching tests"]
        
        Discover --> Pattern
        Pattern --> Run
    end
    
    Tests -.-> Discover
```

**Sources:** [CONTRIBUTING.md:22-33](), [pyproject.toml:65-70]()

## Code Quality and Style

### Linting with flake8

pyvene uses `flake8` for code quality checks. The configuration is defined in `pyproject.toml`:

| Setting | Value | Description |
|---------|-------|-------------|
| `max-line-length` | 127 | Maximum characters per line |
| `extend-ignore` | E203 | Ignore whitespace before ':' |
| `exclude` | `.git`, `__pycache__`, `build`, `dist`, `*.egg-info` | Directories to skip |
| `per-file-ignores` | `__init__.py: F401` | Allow unused imports in `__init__.py` |

To run linting:

```bash
flake8
```

This will check all Python files in the project according to the configuration.

**Sources:** [pyproject.toml:72-78]()

### Code Style Guidelines

- **Line Length:** Keep lines under 127 characters
- **Imports:** Unused imports are allowed in `__init__.py` files (for public API exposure)
- **Whitespace:** E203 violations (whitespace before ':') are ignored to accommodate black formatter compatibility

**Sources:** [pyproject.toml:72-78]()

## Contributing to pyvene

### Pull Request Guidelines

When creating a pull request, follow these guidelines:

#### PR Title Format

Use the following format for PR titles:

```
[Priority Tag] Short Title
```

Priority tags:
- `[P0]` - Highest priority (everyone should stop and focus on this)
- `[P1]` - High priority
- `[P2]` - Normal priority
- `[Minor]` - Minor changes
- `[Bug Fix]` - Bug fixes

**Sources:** [CONTRIBUTING.md:5-10]()

#### PR Description Format

Structure your PR description as follows:

```
**Descriptions**:

[Describe your PR Here]


**Testing Done**:

[Provide logs, screenshots, and files that contain tests you have done]
```

**Sources:** [CONTRIBUTING.md:36-46]()

#### Required Before Creating PRs

1. **Run all existing tests** to ensure nothing breaks:
   ```bash
   python -m unittest discover -p '*TestCase.py'
   ```

2. **Add new tests** for new functionality in the same PR

3. **Include test results** in the PR description to demonstrate that all tests pass

**Sources:** [CONTRIBUTING.md:22-33]()

### Issue Guidelines

#### Bug Reports

For bug reports, use the title format:

```
[Bug Fix] Short Title
```

#### External Requests

If you are not part of the core development team, use:

```
[External] Short Title
```

**Sources:** [CONTRIBUTING.md:48-56]()

### Larger Feature Requests

For substantial feature requests or architectural changes, email the development team before creating a PR to discuss the approach.

**Sources:** [CONTRIBUTING.md:72-73]()

## Documentation Development

### Building Documentation Locally

pyvene uses Sphinx for documentation. To test documentation changes locally:

1. **Install documentation dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install -r docs/requirements.txt
   ```

2. **Build the documentation:**
   ```bash
   cd docs
   make html
   ```

3. **Serve the documentation locally:**
   ```bash
   python -m http.server
   ```

4. **View in browser:**
   Navigate to [http://localhost:8000/build/html](http://localhost:8000/build/html)

**Sources:** [CONTRIBUTING.md:58-70]()

### Documentation Configuration

The documentation system is configured in `docs/source/conf.py` with the following key settings:

| Extension | Purpose |
|-----------|---------|
| `sphinx.ext.autodoc` | Automatic API documentation from docstrings |
| `sphinx.ext.autosummary` | Summary tables for modules |
| `sphinxcontrib.collections` | Copy notebooks and markdown files |
| `myst_nb` | Markdown and notebook support |
| `sphinx.ext.viewcode` | Add links to source code |

**Sources:** [docs/source/conf.py:21-27]()

### Documentation Source Files

Documentation is organized as follows:

- **Source directory:** `docs/source/`
- **Tutorial notebooks:** Copied from `tutorials/` via sphinx-collections
- **Contributing guide:** Copied from `CONTRIBUTING.md`
- **API reference:** Auto-generated from docstrings
- **Guides:** Hand-written `.rst` files

**Sources:** [docs/source/conf.py:60-80](), [docs/source/index.rst:1-418]()

## Development Environment Architecture

```mermaid
graph TB
    subgraph "Source Code"
        PyVene["pyvene/"]
        Models["pyvene/models/"]
        Interventions["pyvene/models/interventions.py"]
        Intervenable["pyvene/models/intervenable_base.py"]
        ModelCards["pyvene/models/intervenable_modelcard.py"]
    end
    
    subgraph "Development Tools"
        PyTest["pytest"]
        Unittest["unittest"]
        Flake8["flake8"]
    end
    
    subgraph "Testing"
        TestDir["tests/"]
        UnitTests["Unit Tests<br/>*TestCase.py"]
        IntTests["Integration Tests<br/>*TestCase.py"]
    end
    
    subgraph "Documentation"
        DocsSource["docs/source/"]
        Sphinx["Sphinx"]
        Notebooks["tutorials/"]
        Contributing["CONTRIBUTING.md"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml"]
        ConfPy["docs/source/conf.py"]
    end
    
    PyVene --> TestDir
    Models --> TestDir
    
    TestDir --> UnitTests
    TestDir --> IntTests
    
    UnitTests -.-> PyTest
    UnitTests -.-> Unittest
    IntTests -.-> PyTest
    IntTests -.-> Unittest
    
    PyVene -.-> Flake8
    
    DocsSource --> Sphinx
    Notebooks --> Sphinx
    Contributing --> Sphinx
    
    PyProject -.->|configures| PyTest
    PyProject -.->|configures| Flake8
    ConfPy -.->|configures| Sphinx
```

**Sources:** [pyproject.toml:1-79](), [CONTRIBUTING.md:1-73](), [docs/source/conf.py:1-87]()

## Package Building and Distribution

### Build System Configuration

pyvene uses `hatchling` as its build backend:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### Package Contents

The package includes the following file types:

- Python source files (`*.py`)
- JSON configuration files (`*.json`)
- YAML files (`*.yaml`, `*.yml`)
- Text files (`*.txt`)
- Markdown files (`*.md`)
- Jupyter notebooks (`*.ipynb`)

All files under the `pyvene/` directory matching these patterns are included in the distribution.

**Sources:** [pyproject.toml:47-63]()

## Development Dependencies Overview

```mermaid
graph LR
    subgraph "Core Dependencies"
        PyTorch["torch>=2.0.0"]
        Transformers["transformers>=4.55.0.dev0"]
        Datasets["datasets>=3.0.1"]
    end
    
    subgraph "Development Dependencies"
        Flake8["flake8>=7.1.1"]
        Pytest["pytest>=8.3.4"]
        IPyKernel["ipykernel>=6.29.5"]
    end
    
    subgraph "Documentation Dependencies"
        Sphinx["sphinx"]
        SphinxCollections["sphinxcontrib.collections"]
        MystNB["myst_nb"]
    end
    
    PyVene["pyvene Package"] --> PyTorch
    PyVene --> Transformers
    PyVene --> Datasets
    
    DevEnv["Development Environment"] --> Flake8
    DevEnv --> Pytest
    DevEnv --> IPyKernel
    
    DocsBuild["Documentation Build"] --> Sphinx
    DocsBuild --> SphinxCollections
    DocsBuild --> MystNB
```

**Sources:** [pyproject.toml:19-40](), [docs/source/conf.py:21-27]()

## Summary Checklist

Before submitting a pull request, ensure you have:

- [ ] Uninstalled any PyPI-installed version of pyvene
- [ ] Installed pyvene in editable mode (`pip install -e .`)
- [ ] Run all existing tests (`python -m unittest discover -p '*TestCase.py'`)
- [ ] Added tests for any new functionality
- [ ] Run flake8 to check code style
- [ ] Followed the PR title format `[Priority] Short Title`
- [ ] Included test results in the PR description
- [ ] Built and tested documentation locally (if documentation changed)

**Sources:** [CONTRIBUTING.md:1-73]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/models/intervention_utils.py](pyvene/models/intervention_utils.py)
- [tests/integration_tests/ComplexInterventionWithGPT2TestCase.py](tests/integration_tests/ComplexInterventionWithGPT2TestCase.py)
- [tests/integration_tests/InterventionWithGPT2TestCase.py](tests/integration_tests/InterventionWithGPT2TestCase.py)
- [tests/integration_tests/InterventionWithLlamaTestCase.py](tests/integration_tests/InterventionWithLlamaTestCase.py)
- [tests/integration_tests/InterventionWithMLPTestCase.py](tests/integration_tests/InterventionWithMLPTestCase.py)
- [tests/unit_tests/IntervenableConfigUnitTestCase.py](tests/unit_tests/IntervenableConfigUnitTestCase.py)
- [tests/unit_tests/InterventionUtilsTestCase.py](tests/unit_tests/InterventionUtilsTestCase.py)

</details>



This document describes the testing framework in pyvene, including test organization, conventions, and guidelines for writing new tests. The testing infrastructure ensures correctness of intervention mechanisms across different model architectures and intervention types.

For information about setting up a development environment and contributing, see [Getting Started with Development](#8.1). For guidance on adding support for new models, see [Adding New Models](#8.3).

## Overview

The pyvene testing framework uses Python's `unittest` module to validate functionality at two levels:

| Test Level | Purpose | Location |
|------------|---------|----------|
| **Unit Tests** | Test individual components (interventions, utilities, configurations) in isolation | `tests/unit_tests/` |
| **Integration Tests** | Test complete intervention workflows with actual models | `tests/integration_tests/` |

Tests validate that interventions produce expected outputs by comparing against "golden" reference implementations and verify gradient flow for trainable interventions.

**Sources**: [tests/unit_tests/InterventionUtilsTestCase.py:1-481](), [tests/integration_tests/InterventionWithGPT2TestCase.py:1-237]()

## Test Organization

```mermaid
graph TB
    subgraph "tests/"
        Utils["utils.py<br/>Shared utilities"]
        
        subgraph "unit_tests/"
            ConfigTest["IntervenableConfigUnitTestCase.py<br/>Config validation"]
            UtilsTest["InterventionUtilsTestCase.py<br/>Intervention logic & utilities"]
        end
        
        subgraph "integration_tests/"
            GPT2Test["InterventionWithGPT2TestCase.py<br/>GPT-2 integration"]
            LlamaTest["InterventionWithLlamaTestCase.py<br/>Llama integration"]
            MLPTest["InterventionWithMLPTestCase.py<br/>MLP integration"]
            ComplexGPT2["ComplexInterventionWithGPT2TestCase.py<br/>Subspace & advanced features"]
        end
    end
    
    Utils --> ConfigTest
    Utils --> UtilsTest
    Utils --> GPT2Test
    Utils --> LlamaTest
    Utils --> MLPTest
    Utils --> ComplexGPT2
    
    style Utils fill:#f9f9f9
```

**Test File Structure**:

- **Unit Tests**: Focus on isolated components without requiring full model forward passes
  - `IntervenableConfigUnitTestCase.py`: Configuration object validation
  - `InterventionUtilsTestCase.py`: Intervention forward methods, tensor operations, save/load functionality

- **Integration Tests**: Test end-to-end workflows with specific model architectures
  - `InterventionWithGPT2TestCase.py`: Standard intervention patterns on GPT-2
  - `InterventionWithLlamaTestCase.py`: Standard intervention patterns on Llama
  - `InterventionWithMLPTestCase.py`: MLP-specific interventions with subspace operations
  - `ComplexInterventionWithGPT2TestCase.py`: Advanced features like subspace partitioning

**Sources**: [tests/unit_tests/IntervenableConfigUnitTestCase.py:1-71](), [tests/integration_tests/InterventionWithGPT2TestCase.py:1-237](), [tests/integration_tests/InterventionWithMLPTestCase.py:1-320]()

## Test Conventions

### Naming Patterns

All test methods follow strict naming conventions:

| Pattern | Purpose | Example |
|---------|---------|---------|
| `test_*_positive` | Validates correct behavior for valid inputs | `test_clean_run_positive` |
| `test_*_negative` | Validates error handling for invalid inputs | `test_invalid_unit_negative` |
| `_test_*` | Helper method (not executed as standalone test) | `_test_with_head_position_intervention` |

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:59-138](), [tests/unit_tests/InterventionUtilsTestCase.py:194-223]()

### Test Class Structure

```mermaid
graph TB
    TestCase["unittest.TestCase"]
    CustomTest["InterventionWithGPT2TestCase"]
    
    TestCase --> CustomTest
    
    CustomTest --> Setup["setUpClass(cls)<br/>Initialize model, config, device"]
    CustomTest --> Tests["test_* methods<br/>Individual test cases"]
    CustomTest --> Suite["suite()<br/>Organize tests into suite"]
    CustomTest --> Helpers["_test_* methods<br/>Reusable test logic"]
    
    Setup --> Device["self.device = torch.device(...)"]
    Setup --> Model["self.gpt2 = create_gpt2_lm(...)"]
    Setup --> Streams["self.nonhead_streams = [...]<br/>self.head_streams = [...]"]
```

**Key Components**:

1. **`setUpClass(cls)`**: Class method for one-time setup
   - Creates model instance with specific configuration
   - Initializes device (CUDA if available, else CPU)
   - Defines test constants (stream types, configurations)

2. **Test Methods**: Individual test cases prefixed with `test_`
   - Use assertions like `self.assertTrue()`, `self.assertEqual()`
   - Validate outputs using `torch.allclose()` for numerical comparisons

3. **Suite Function**: Organizes tests into a runnable suite
   - Explicitly adds test methods to `unittest.TestSuite`
   - Allows selective test execution

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:5-58](), [tests/integration_tests/InterventionWithGPT2TestCase.py:163-236]()

## Unit Tests

### Configuration Tests

The `IntervenableConfigUnitTestCase` validates configuration object initialization and properties.

```python
# Example from IntervenableConfigUnitTestCase.py:24-60
def test_initialization_positive(self):
    config = IntervenableConfig(
        model_type=type(self.gpt2),
        representations=[
            RepresentationConfig(0, "block_output", "pos", 1),
        ],
        intervention_types=VanillaIntervention,
    )
    
    assert config.model_type == type(self.gpt2)
    assert config.representations[0].layer == 0
    assert config.representations[0].component == "block_output"
```

**What is tested**:
- Configuration object attributes are set correctly
- RepresentationConfig parameters are accessible
- Type validation works as expected

**Sources**: [tests/unit_tests/IntervenableConfigUnitTestCase.py:24-60]()

### Intervention Logic Tests

The `InterventionUtilsTestCase` validates core intervention behaviors without full model integration.

#### Vanilla Intervention Tests

Tests basic activation swapping with various tensor shapes and subspace specifications:

```mermaid
graph LR
    Input["Base & Source Tensors<br/>[2, 3, 6]"]
    Intervention["VanillaIntervention.forward()"]
    Output["Modified Base Tensor"]
    Golden["Golden Reference<br/>Manually computed"]
    
    Input --> Intervention
    Intervention --> Output
    Output --> Compare["torch.allclose()"]
    Golden --> Compare
    Compare --> Result["Pass/Fail"]
```

**Test Coverage**:

| Test Method | Validates |
|-------------|-----------|
| `test_vanilla_intervention_positive` | Basic swap with `embed_dim` parameter |
| `test_vanilla_intervention_negative` | Shape mismatch error handling |
| `test_vanilla_intervention_subspace_positive` | Subspace selection via indices |
| `test_vanilla_intervention_subspace_partition_positive` | Subspace partitioning |
| `test_vanilla_intervention_broadcast_positive` | Source tensor broadcasting |
| `test_vanilla_intervention_fast_positive` | Fast mode optimization |

**Sources**: [tests/unit_tests/InterventionUtilsTestCase.py:194-331]()

#### Trainable Intervention Tests

Tests gradient flow through trainable interventions:

```mermaid
graph TB
    Init["Initialize Intervention<br/>BoundlessRotatedSpace or<br/>LowRankRotatedSpace or<br/>SigmoidMask"]
    Data["Create base & source tensors"]
    Golden["Define target golden output"]
    
    Init --> Data
    Data --> Loop["Training Loop<br/>(1000-2000 iterations)"]
    Loop --> Forward["intervention(base, source)"]
    Forward --> Loss["MSE loss vs golden"]
    Loss --> Backward["loss.backward()"]
    Backward --> Step["optimizer.step()"]
    Step --> Check{"Converged?"}
    Check -->|No| Loop
    Check -->|Yes| Assert["Assert torch.allclose<br/>with tolerances"]
    
    Golden --> Loss
```

**Test Coverage**:

| Test Method | Intervention Type | Validates |
|-------------|------------------|-----------|
| `test_brs_gradient_positive` | `BoundlessRotatedSpaceIntervention` | Rotation + boundary learning |
| `test_sigmoid_mask_gradient_positive` | `SigmoidMaskIntervention` | Binary mask learning |
| `test_low_rank_gradient_positive` | `LowRankRotatedSpaceIntervention` | Low-rank subspace learning |

All trainable tests use retry logic (`_retry = 10`) to handle stochastic optimization failures.

**Sources**: [tests/unit_tests/InterventionUtilsTestCase.py:362-473]()

#### Save/Load Tests

Validates serialization of intervenable models:

```mermaid
graph LR
    Create["Create IntervenableModel<br/>with interventions"]
    Save["intervenable.save()<br/>to temp directory"]
    Load["IntervenableModel.load()"]
    Compare["Run forward pass<br/>on both models"]
    Validate["torch.equal()<br/>on outputs"]
    
    Create --> Save
    Save --> Load
    Load --> Compare
    Create --> Compare
    Compare --> Validate
```

**Test Coverage**:

| Test Method | Validates |
|-------------|-----------|
| `test_local_non_trainable_save_positive` | No `.bin` files for non-trainable interventions |
| `test_local_trainable_save_positive` | One `.bin` file per trainable intervention |
| `test_local_load_positive` | Loaded model produces identical outputs |

**Sources**: [tests/unit_tests/InterventionUtilsTestCase.py:73-192]()

## Integration Tests

Integration tests validate complete intervention workflows with actual model architectures. Tests follow a common pattern:

### Standard Intervention Test Pattern

```mermaid
graph TB
    Setup["1. Create base & source inputs<br/>torch.randint() for token IDs"]
    Golden["2. Compute Golden Output<br/>Manual forward + intervention"]
    Our["3. Compute Our Output<br/>IntervenableModel forward"]
    
    Setup --> GoldenPath["Golden Path"]
    Setup --> OurPath["Our Path"]
    
    subgraph "Golden Path (Reference Implementation)"
        GoldenPath --> G1["Run model on base<br/>cache activations"]
        G1 --> G2["Run model on source<br/>cache activations"]
        G2 --> G3["Manually apply intervention<br/>base_act = source_act"]
        G3 --> G4["Run model with modified activations<br/>golden_out"]
    end
    
    subgraph "Our Path (pyvene Implementation)"
        OurPath --> O1["Create IntervenableModel<br/>with config"]
        O1 --> O2["Call intervenable(base, [source], unit_locations)"]
        O2 --> O3["Extract intervened output<br/>our_out"]
    end
    
    G4 --> Compare["torch.allclose(golden_out, our_out)"]
    O3 --> Compare
```

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:59-137]()

### Model-Specific Tests

#### GPT-2 Tests

Tests standard intervention patterns on GPT-2 architecture:

```python
# Test execution flow from InterventionWithGPT2TestCase.py:59-137
def _test_with_head_position_intervention(self, intervention_layer, intervention_stream, 
                                          intervention_type, heads=[0], positions=[0]):
    # 1. Create random inputs
    base = {"input_ids": torch.randint(0, 10, (b_s, max_position + 1))}
    source = {"input_ids": torch.randint(0, 10, (b_s, max_position + 2))}
    
    # 2. Compute golden output using helper function
    base_activations = {}
    source_activations = {}
    _ = GPT2_RUN(self.gpt2, base["input_ids"], base_activations, {})
    _ = GPT2_RUN(self.gpt2, source["input_ids"], source_activations, {})
    # ... manually apply intervention to cached activations
    golden_out = GPT2_RUN(self.gpt2, base["input_ids"], {}, {_key: base_activations[_key]})
    
    # 3. Compute our output using IntervenableModel
    intervenable = IntervenableModel(config, self.gpt2)
    _, out_output = intervenable(base, [source], {"sources->base": (...)})
    
    # 4. Validate
    self.assertTrue(torch.allclose(out_output[0], golden_out))
```

**Tested Streams**:
- **Non-head**: `block_output`, `block_input`, `mlp_activation`, `mlp_output`, `attention_output`, etc.
- **Head**: `head_attention_value_output`, `head_query_output`, `head_key_output`, `head_value_output`

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:38-161]()

#### Llama Tests

Nearly identical to GPT-2 tests but use Llama-specific helpers:

```python
# Uses Llama_RUN() instead of GPT2_RUN()
_ = Llama_RUN(self.llama, base["input_ids"], base_activations, {})
golden_out = Llama_RUN(self.llama, base["input_ids"], {}, {_key: base_activations[_key]})
```

**Sources**: [tests/integration_tests/InterventionWithLlamaTestCase.py:58-158]()

#### MLP Tests

Focus on subspace interventions and intervention linking:

| Test Method | Feature Tested |
|-------------|----------------|
| `test_with_subspace_positive` | Intervening on specific subspace partition |
| `test_intervention_link_positive` | Multiple interventions sharing same subspace via `intervention_link_key` |
| `test_no_intervention_link_positive` | Multiple interventions on different subspaces (overwrite behavior) |
| `test_no_intervention_link_negative` | Gradient issues with unlinked trainable interventions on overlapping subspaces |

**Subspace Test Pattern**:
```python
# From InterventionWithMLPTestCase.py:119-145
base_act = ONE_MLP_FETCH_W1_ACT(base, self.mlp)  # Get activations
source_act = ONE_MLP_FETCH_W1_ACT(source, self.mlp)
intervened_act = base_act.clone()
intervened_act[..., 1:3] = source_act[..., 1:3]  # Manual intervention on dims 1-3
golden_out = ONE_MLP_WITH_W1_ACT_RUN(intervened_act, self.mlp)

# Compare with pyvene
_, our_out = intervenable(base, [source], {...}, subspaces=[[[0]] * b_s, None])
```

**Sources**: [tests/integration_tests/InterventionWithMLPTestCase.py:119-298]()

### Complex Feature Tests

The `ComplexInterventionWithGPT2TestCase` tests advanced features:

#### Subspace Partition Tests

Validates that subspace partitioning in config produces same results as explicit subspace indices in forward:

```python
# From ComplexInterventionWithGPT2TestCase.py:73-138
# With partition in config
config1 = IntervenableConfig(
    representations=[RepresentationConfig(
        0, "block_output", "pos", 1,
        subspace_partition=[[0, 6], [6, 24]]  # Define partition
    )],
    intervention_types=intervention_type,
)
_, out1 = intervenable1(base, [source], {...}, subspaces=[[[0]] * batch_size])

# Without partition, specify dims in forward
config2 = IntervenableConfig(
    representations=[RepresentationConfig(0, "block_output", "pos", 1)],
    intervention_types=intervention_type,
)
_, out2 = intervenable2(base, [source], {...}, 
                        subspaces=[[[i for i in range(6)]] * batch_size])

# Should produce same output
assert torch.allclose(out1[0], out2[0])
```

**Sources**: [tests/integration_tests/ComplexInterventionWithGPT2TestCase.py:73-163]()

## Writing New Tests

### Step-by-Step Guide

```mermaid
graph TD
    Choose["1. Choose Test Level<br/>Unit or Integration?"]
    Choose -->|Unit| UnitPath["2a. Create test in unit_tests/"]
    Choose -->|Integration| IntPath["2b. Create test in integration_tests/"]
    
    UnitPath --> UnitSetup["3a. Test component in isolation<br/>No full model needed"]
    IntPath --> IntSetup["3b. Use setUpClass to create model<br/>Follow existing pattern"]
    
    UnitSetup --> Implement
    IntSetup --> Implement
    
    Implement["4. Implement test methods"]
    Implement --> Golden["5. Compute golden reference<br/>Manual or helper functions"]
    Golden --> Our["6. Compute pyvene output<br/>IntervenableModel"]
    Our --> Assert["7. Assert torch.allclose()<br/>Use appropriate tolerances"]
    Assert --> Suite["8. Add to suite() function"]
    Suite --> Run["9. Run test locally<br/>python -m unittest tests.path.to.test"]
```

### Test Template

```python
import unittest
from ..utils import *

class MyNewTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        print("=== Test Suite: MyNewTestCase ===")
        # Initialize model, config, device
        cls.config, cls.tokenizer, cls.model = create_model(...)
        cls.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        cls.model = cls.model.to(cls.device)
    
    def test_my_feature_positive(self):
        """
        Positive test case description.
        """
        # 1. Setup inputs
        base = {"input_ids": torch.randint(...)}
        source = {"input_ids": torch.randint(...)}
        
        # 2. Compute golden output
        # ... manual computation or helper function
        
        # 3. Compute our output
        config = IntervenableConfig(...)
        intervenable = IntervenableModel(config, self.model)
        _, our_out = intervenable(base, [source], {...})
        
        # 4. Validate
        self.assertTrue(torch.allclose(golden_out, our_out[0]))
    
    def test_my_feature_negative(self):
        """
        Negative test case for error handling.
        """
        try:
            # Code that should raise error
            ...
        except ExpectedError:
            pass  # Test passes
        else:
            raise AssertionError("Expected error was not raised")

def suite():
    suite = unittest.TestSuite()
    suite.addTest(MyNewTestCase("test_my_feature_positive"))
    suite.addTest(MyNewTestCase("test_my_feature_negative"))
    return suite

if __name__ == "__main__":
    runner = unittest.TextTestRunner()
    runner.run(suite())
```

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:5-236](), [tests/unit_tests/IntervenableConfigUnitTestCase.py:5-70]()

### Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Use `torch.allclose()` with appropriate tolerances | Floating-point arithmetic has inherent imprecision |
| Default tolerance: `rtol=1e-05, atol=1e-06` | Relaxed from stricter defaults to accommodate different Transformers versions |
| For trainable tests: wrap in retry logic | Stochastic optimization may occasionally fail |
| Test both positive and negative cases | Validate both correct behavior and error handling |
| Use descriptive test names | `test_feature_scenario_expected_outcome` |
| Clean up resources in `tearDownClass` | Remove temporary files created during tests |

**Tolerance Example**:
```python
# From InterventionWithGPT2TestCase.py:135-137
# Relaxed tolerance for version compatibility
self.assertTrue(torch.allclose(out_output[0], golden_out, rtol=1e-05, atol=1e-06))
```

**Retry Logic Example**:
```python
# From InterventionUtilsTestCase.py:364-396
_retry = 10
while _retry > 0:
    try:
        # Test code that may fail due to randomness
        ...
        break  # Success
    except:
        pass  # Retry
    _retry -= 1
if _retry == 0:
    raise AssertionError("Test failed after retries")
```

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:135-137](), [tests/unit_tests/InterventionUtilsTestCase.py:364-396]()

## Running Tests

### Local Execution

```bash
# Run all tests
python -m pytest tests/

# Run specific test suite
python -m unittest tests.integration_tests.InterventionWithGPT2TestCase

# Run specific test method
python -m unittest tests.integration_tests.InterventionWithGPT2TestCase.test_clean_run_positive

# Run using suite pattern (if __main__ block exists)
python tests/integration_tests/InterventionWithGPT2TestCase.py
```

### Test Organization for CI/CD

Test suites are organized to support selective execution:

```python
# From InterventionWithGPT2TestCase.py:163-231
def suite():
    suite = unittest.TestSuite()
    suite.addTest(InterventionWithGPT2TestCase("test_clean_run_positive"))
    suite.addTest(InterventionWithGPT2TestCase("test_invalid_unit_negative"))
    # ... add more tests
    return suite
```

This pattern allows CI systems to:
- Run specific test categories (unit vs integration)
- Skip slow tests in quick checks
- Parallelize test execution across architectures

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:163-236]()

## Test Utilities

The `tests/utils.py` module (not shown in provided files) contains shared utilities used across tests:

### Helper Functions

Based on usage patterns in test files:

| Function Pattern | Purpose | Example Usage |
|------------------|---------|---------------|
| `create_*_lm()` | Creates model instances with test configs | `create_gpt2_lm(config=...)` |
| `*_RUN()` | Manual forward pass with activation caching | `GPT2_RUN(model, input_ids, cache, inject)` |
| `*_FETCH_*_ACT()` | Extract specific activations | `ONE_MLP_FETCH_W1_ACT(base, model)` |
| `*_WITH_*_ACT_RUN()` | Forward pass with injected activations | `ONE_MLP_WITH_W1_ACT_RUN(act, model)` |

### Purpose of Helper Functions

These utilities serve as **reference implementations** that:
1. Manually perform interventions without using pyvene's machinery
2. Provide "golden" outputs for comparison
3. Enable testing of pyvene's implementation correctness

```mermaid
graph LR
    TestHelper["Helper Function<br/>e.g., GPT2_RUN()"]
    PyVene["pyvene Implementation<br/>IntervenableModel"]
    
    TestHelper --> Golden["Golden Output"]
    PyVene --> OurOutput["Our Output"]
    
    Golden --> Compare["torch.allclose()"]
    OurOutput --> Compare
    Compare --> Result["Test Pass/Fail"]
    
    Note["Helper = Reference<br/>pyvene = System Under Test"]
```

**Sources**: [tests/integration_tests/InterventionWithGPT2TestCase.py:96-116](), [tests/integration_tests/InterventionWithMLPTestCase.py:131-145]()

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/models/backpack_gpt2/modelings_intervenable_backpack_gpt2.py](pyvene/models/backpack_gpt2/modelings_intervenable_backpack_gpt2.py)
- [pyvene/models/constants.py](pyvene/models/constants.py)
- [pyvene/models/gpt2/modelings_intervenable_gpt2.py](pyvene/models/gpt2/modelings_intervenable_gpt2.py)
- [pyvene/models/intervenable_modelcard.py](pyvene/models/intervenable_modelcard.py)
- [pyvene/models/olmo2/__init__.py](pyvene/models/olmo2/__init__.py)
- [pyvene/models/olmo2/modelings_intervenable_olmo2.py](pyvene/models/olmo2/modelings_intervenable_olmo2.py)
- [pyvene/models/qwen2/__init__.py](pyvene/models/qwen2/__init__.py)
- [pyvene/models/qwen3/__init__.py](pyvene/models/qwen3/__init__.py)
- [pyvene/models/qwen3/modelings_intervenable_qwen3.py](pyvene/models/qwen3/modelings_intervenable_qwen3.py)

</details>



This guide provides step-by-step instructions for extending pyvene to support new model architectures. Adding a new model involves creating mapping dictionaries that translate abstract intervention anchor points into concrete module paths and dimension configurations for your specific architecture.

**Scope**: This page covers the technical process of adding model support. For understanding how the model integration system works conceptually, see [Model Integration System](#4.1). For details on existing supported models, see [Transformer Models](#4.2) and [Other Architectures](#4.3).

---

## Understanding Model Integration Requirements

To add a new model to pyvene, you need to understand two key mapping dictionaries that bridge the abstract intervention interface to your model's specific architecture:

### Required Mappings

| Mapping Type | Purpose | Maps From | Maps To |
|-------------|---------|-----------|---------|
| **type_to_module_mapping** | Locates intervention points | Abstract anchor point (e.g., "block_input") | Module path + hook type + optional extractors |
| **type_to_dimension_mapping** | Determines tensor dimensions | Abstract anchor point | Model config attributes for size calculation |

**Sources**: [pyvene/models/intervenable_modelcard.py:45-96](), [pyvene/models/gpt2/modelings_intervenable_gpt2.py:16-57]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Your New Model Files"
        NewModelDir["pyvene/models/your_model/"]
        ModelingFile["modelings_intervenable_your_model.py"]
        InitFile["__init__.py"]
    end
    
    subgraph "Mapping Definitions"
        TypeToModule["your_model_type_to_module_mapping<br/>Maps anchors → module paths"]
        TypeToDim["your_model_type_to_dimension_mapping<br/>Maps anchors → dimensions"]
        LMVariant["your_model_lm_type_to_module_mapping<br/>For LM head models"]
        ClassifierVariant["your_model_classifier_type_to_module_mapping<br/>For classifier models"]
    end
    
    subgraph "Central Registry"
        Registry["pyvene/models/intervenable_modelcard.py"]
        Import["Import your mappings"]
        GlobalModule["type_to_module_mapping<br/>Global registry"]
        GlobalDim["type_to_dimension_mapping<br/>Global registry"]
    end
    
    subgraph "HuggingFace Model"
        HFModel["transformers.YourModel<br/>Actual PyTorch modules"]
    end
    
    NewModelDir --> ModelingFile
    NewModelDir --> InitFile
    ModelingFile --> TypeToModule
    ModelingFile --> TypeToDim
    ModelingFile --> LMVariant
    ModelingFile --> ClassifierVariant
    
    TypeToModule --> Registry
    TypeToDim --> Registry
    LMVariant --> Registry
    ClassifierVariant --> Registry
    
    Registry --> Import
    Import --> GlobalModule
    Import --> GlobalDim
    
    GlobalModule --> HFModel
    GlobalDim --> HFModel
    
    style TypeToModule fill:#f9f9f9
    style TypeToDim fill:#f9f9f9
    style GlobalModule fill:#e9e9e9
    style GlobalDim fill:#e9e9e9
```

**Diagram: Model Integration File Structure** - Shows how your model-specific files connect to the central registry and eventually map to HuggingFace models.

**Sources**: [pyvene/models/intervenable_modelcard.py:1-146](), [pyvene/models/gpt2/modelings_intervenable_gpt2.py:1-121]()

---

## Step-by-Step Implementation Guide

### Step 1: Create Model Directory Structure

Create a new directory under `pyvene/models/` for your model:

```
pyvene/models/your_model/
├── __init__.py
└── modelings_intervenable_your_model.py
```

The `__init__.py` file can be empty. The `modelings_intervenable_your_model.py` file will contain all your mappings.

**Sources**: [pyvene/models/olmo2/__init__.py:1](), [pyvene/models/qwen3/__init__.py:1]()

---

### Step 2: Define Module Path Mappings

Create the `type_to_module_mapping` dictionary that maps abstract anchor points to concrete module paths in your model. Each entry specifies:

1. **Module path string** with `%s` placeholder for layer index
2. **Hook type constant** (`CONST_INPUT_HOOK` or `CONST_OUTPUT_HOOK`)
3. **Optional subcomponent extractors** (functions to extract specific tensor parts)

```mermaid
graph LR
    subgraph "Abstract Anchor Point"
        Anchor["block_input"]
    end
    
    subgraph "Mapping Tuple Structure"
        ModulePath["Module path string<br/>e.g., 'layers[%s]'"]
        HookType["Hook type constant<br/>CONST_INPUT_HOOK"]
        Extractor1["Optional: First extractor<br/>(function, param)"]
        Extractor2["Optional: Second extractor<br/>(function, param)"]
    end
    
    subgraph "Resulting Hook Location"
        FinalPath["model.layers[5]<br/>register_forward_pre_hook"]
    end
    
    Anchor --> ModulePath
    ModulePath --> HookType
    HookType --> Extractor1
    Extractor1 --> Extractor2
    Extractor2 --> FinalPath
```

**Diagram: Module Mapping Tuple Structure** - Shows the components of a mapping entry.

**Example for a Llama-like architecture**:

```python
from ..constants import *

your_model_type_to_module_mapping = {
    # Basic block-level anchors
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("layers[%s]", CONST_OUTPUT_HOOK),
    
    # MLP anchors
    "mlp_activation": ("layers[%s].mlp.act_fn", CONST_OUTPUT_HOOK),
    "mlp_output": ("layers[%s].mlp", CONST_OUTPUT_HOOK),
    "mlp_input": ("layers[%s].mlp", CONST_INPUT_HOOK),
    
    # Attention anchors
    "attention_output": ("layers[%s].self_attn", CONST_OUTPUT_HOOK),
    "attention_input": ("layers[%s].self_attn", CONST_INPUT_HOOK),
    "attention_value_output": ("layers[%s].self_attn.o_proj", CONST_INPUT_HOOK),
    
    # Query/Key/Value projections
    "query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK),
    "key_output": ("layers[%s].self_attn.k_proj", CONST_OUTPUT_HOOK),
    "value_output": ("layers[%s].self_attn.v_proj", CONST_OUTPUT_HOOK),
    
    # Per-head interventions (with subcomponent extraction)
    "head_query_output": ("layers[%s].self_attn.q_proj", CONST_OUTPUT_HOOK, 
                         (split_head_and_permute, "n_head")),
    "head_key_output": ("layers[%s].self_attn.k_proj", CONST_OUTPUT_HOOK, 
                       (split_head_and_permute, "n_kv_head")),
    "head_value_output": ("layers[%s].self_attn.v_proj", CONST_OUTPUT_HOOK, 
                         (split_head_and_permute, "n_kv_head")),
    "head_attention_value_output": ("layers[%s].self_attn.o_proj", CONST_INPUT_HOOK, 
                                   (split_head_and_permute, "n_head")),
}
```

**Sources**: [pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-33](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:12-28]()

---

### Step 3: Define Dimension Mappings

Create the `type_to_dimension_mapping` dictionary that specifies how to calculate tensor dimensions from model configuration attributes:

```python
your_model_type_to_dimension_mapping = {
    # Meta-information
    "n_head": ("num_attention_heads",),
    "n_kv_head": ("num_key_value_heads",),
    
    # Block-level dimensions
    "block_input": ("hidden_size",),
    "block_output": ("hidden_size",),
    
    # MLP dimensions
    "mlp_activation": ("intermediate_size",),
    "mlp_output": ("hidden_size",),
    "mlp_input": ("hidden_size",),
    
    # Attention dimensions
    "attention_value_output": ("hidden_size",),
    "attention_output": ("hidden_size",),
    "attention_input": ("hidden_size",),
    
    # QKV dimensions
    "query_output": ("hidden_size",),
    "key_output": ("hidden_size",),
    "value_output": ("hidden_size",),
    
    # Per-head dimensions (computed)
    "head_query_output": ("hidden_size/num_attention_heads",),
    "head_key_output": ("hidden_size/num_attention_heads",),
    "head_value_output": ("hidden_size/num_attention_heads",),
    "head_attention_value_output": ("hidden_size/num_attention_heads",),
}
```

**Dimension Calculation**: The strings in tuples reference attributes from the model's `config` object. Simple division syntax (e.g., `"hidden_size/num_attention_heads"`) is supported for per-head calculations.

**Sources**: [pyvene/models/olmo2/modelings_intervenable_olmo2.py:36-54](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:30-48]()

---

### Step 4: Handle Model Variants

Most HuggingFace models come in multiple variants (base, LM head, classifier). Create mappings for each:

```python
# LM Head variant (adds "model." prefix)
your_model_lm_type_to_module_mapping = {}
for k, v in your_model_type_to_module_mapping.items():
    your_model_lm_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

your_model_lm_type_to_dimension_mapping = your_model_type_to_dimension_mapping

# Classifier variant (also adds "model." prefix)
your_model_classifier_type_to_module_mapping = {}
for k, v in your_model_type_to_module_mapping.items():
    your_model_classifier_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

your_model_classifier_type_to_dimension_mapping = your_model_type_to_dimension_mapping
```

**Note**: For models with LM or classification heads, the base transformer is typically nested under a `model` attribute, requiring the prefix adjustment.

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:60-72](), [pyvene/models/olmo2/modelings_intervenable_olmo2.py:57-72]()

---

### Step 5: Add Optional Model Creation Helper

Optionally, add a convenience function to create your model:

```python
import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

def create_your_model(
    name="your-org/your-model", 
    cache_dir=None, 
    dtype=torch.bfloat16,
    config=None,
    revision='main'
):
    """Creates your model, config, and tokenizer from HuggingFace"""
    if config is None:
        config = AutoConfig.from_pretrained(name, cache_dir=cache_dir)
        model = AutoModelForCausalLM.from_pretrained(
            name,
            config=config,
            cache_dir=cache_dir,
            torch_dtype=dtype,
            revision=revision
        )
        tokenizer = AutoTokenizer.from_pretrained(name, cache_dir=cache_dir)
    else:
        model = AutoModelForCausalLM(config)
        tokenizer = AutoTokenizer.from_pretrained(name, cache_dir=cache_dir)
    print("loaded model")
    return config, tokenizer, model
```

**Sources**: [pyvene/models/olmo2/modelings_intervenable_olmo2.py:75-94](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:62-77]()

---

### Step 6: Register in Model Card

Edit [pyvene/models/intervenable_modelcard.py]() to register your model:

```mermaid
graph TB
    subgraph "Import Section"
        Import1["Import your mappings"]
        Import2["Import HF model classes"]
    end
    
    subgraph "type_to_module_mapping"
        Register1["Add entry:<br/>YourModelClass → your_model_type_to_module_mapping"]
        Register2["Add entry:<br/>YourModelForCausalLM → your_model_lm_type_to_module_mapping"]
        Register3["Add entry:<br/>YourModelForSequenceClassification → your_model_classifier_type_to_module_mapping"]
    end
    
    subgraph "type_to_dimension_mapping"
        Register4["Add entry:<br/>YourModelClass → your_model_type_to_dimension_mapping"]
        Register5["Add entry:<br/>YourModelForCausalLM → your_model_lm_type_to_dimension_mapping"]
        Register6["Add entry:<br/>YourModelForSequenceClassification → your_model_classifier_type_to_dimension_mapping"]
    end
    
    Import1 --> Register1
    Import1 --> Register2
    Import1 --> Register3
    Import2 --> Register1
    Import2 --> Register2
    Import2 --> Register3
    
    Register1 --> Register4
    Register2 --> Register5
    Register3 --> Register6
```

**Diagram: Model Card Registration Flow** - Shows the steps to register your model in the central registry.

**Add import at the top**:
```python
from .your_model.modelings_intervenable_your_model import *
```

**Add to `type_to_module_mapping` dictionary** (around line 51):
```python
type_to_module_mapping = {
    # ... existing entries ...
    hf_models.your_model.modeling_your_model.YourModel: your_model_type_to_module_mapping,
    hf_models.your_model.modeling_your_model.YourModelForCausalLM: your_model_lm_type_to_module_mapping,
    hf_models.your_model.modeling_your_model.YourModelForSequenceClassification: your_model_classifier_type_to_module_mapping,
}
```

**Add to `type_to_dimension_mapping` dictionary** (around line 97):
```python
type_to_dimension_mapping = {
    # ... existing entries ...
    hf_models.your_model.modeling_your_model.YourModel: your_model_type_to_dimension_mapping,
    hf_models.your_model.modeling_your_model.YourModelForCausalLM: your_model_lm_type_to_dimension_mapping,
    hf_models.your_model.modeling_your_model.YourModelForSequenceClassification: your_model_classifier_type_to_dimension_mapping,
}
```

**Sources**: [pyvene/models/intervenable_modelcard.py:1-21](), [pyvene/models/intervenable_modelcard.py:51-138]()

---

## Common Anchor Points Reference

The following table lists standard anchor points you should typically support:

| Anchor Point | Description | Typical Module | Hook Type |
|--------------|-------------|----------------|-----------|
| `block_input` | Input to transformer block | `layers[%s]` | INPUT |
| `block_output` | Output from transformer block | `layers[%s]` | OUTPUT |
| `mlp_activation` | MLP activation output | `layers[%s].mlp.act_fn` | OUTPUT |
| `mlp_output` | MLP final output | `layers[%s].mlp` | OUTPUT |
| `mlp_input` | MLP input | `layers[%s].mlp` | INPUT |
| `attention_output` | Attention module output | `layers[%s].self_attn` | OUTPUT |
| `attention_input` | Attention module input | `layers[%s].self_attn` | INPUT |
| `attention_value_output` | Value output before mixing | `layers[%s].self_attn.o_proj` | INPUT |
| `query_output` | Query projection output | `layers[%s].self_attn.q_proj` | OUTPUT |
| `key_output` | Key projection output | `layers[%s].self_attn.k_proj` | OUTPUT |
| `value_output` | Value projection output | `layers[%s].self_attn.v_proj` | OUTPUT |
| `head_query_output` | Per-head query (split) | `layers[%s].self_attn.q_proj` | OUTPUT + split |
| `head_key_output` | Per-head key (split) | `layers[%s].self_attn.k_proj` | OUTPUT + split |
| `head_value_output` | Per-head value (split) | `layers[%s].self_attn.v_proj` | OUTPUT + split |
| `head_attention_value_output` | Per-head value output | `layers[%s].self_attn.o_proj` | INPUT + split |

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:16-33](), [pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-33]()

---

## Handling Architecture-Specific Cases

### Case 1: Combined QKV Projections (GPT-2 Style)

Some architectures compute Q, K, V in a single projection and split afterward. Use subcomponent extractors:

```python
from ..constants import split_three

gpt2_type_to_module_mapping = {
    "query_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 0)),
    "key_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 1)),
    "value_output": ("h[%s].attn.c_attn", CONST_OUTPUT_HOOK, (split_three, 2)),
}
```

The `split_three` function splits the tensor into 3 equal parts along the last dimension and selects the specified index.

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:27-29](), [pyvene/models/constants.py:16]()

---

### Case 2: Grouped Query Attention (GQA)

Models with grouped query attention (like Llama 2) use separate `num_key_value_heads`:

```python
your_model_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "n_kv_head": ("num_key_value_heads",),  # Separate KV head count
    
    "head_query_output": ("hidden_size/num_attention_heads",),
    "head_key_output": ("hidden_size/num_attention_heads",),  # Use query head count
    "head_value_output": ("hidden_size/num_attention_heads",),  # Use query head count
}
```

And in the module mapping:

```python
your_model_type_to_module_mapping = {
    "head_key_output": ("layers[%s].self_attn.k_proj", CONST_OUTPUT_HOOK, 
                       (split_head_and_permute, "n_kv_head")),  # Use KV head count
    "head_value_output": ("layers[%s].self_attn.v_proj", CONST_OUTPUT_HOOK, 
                         (split_head_and_permute, "n_kv_head")),
}
```

**Sources**: [pyvene/models/olmo2/modelings_intervenable_olmo2.py:31-32](), [pyvene/models/qwen3/modelings_intervenable_qwen3.py:26-27]()

---

### Case 3: Custom Non-Transformer Architectures

For non-standard architectures (RNNs, custom models), you only need to define the intervention points relevant to your architecture:

```python
# Example: GRU model
gru_type_to_module_mapping = {
    "gru_output": ("gru.rnn", CONST_OUTPUT_HOOK),
    "gru_input": ("gru.rnn", CONST_INPUT_HOOK),
}

gru_type_to_dimension_mapping = {
    "gru_output": ("hidden_dim",),
    "gru_input": ("input_dim",),
}
```

You don't need to support all standard transformer anchor points if they don't apply to your architecture.

**Sources**: [pyvene/models/backpack_gpt2/modelings_intervenable_backpack_gpt2.py:16-23]()

---

## Subcomponent Extraction Functions

For complex module outputs, you can chain extraction functions. Each extractor is a tuple `(function, parameter)`:

```mermaid
graph LR
    RawOutput["Raw Module Output<br/>Tensor or Tuple"]
    First["First Extractor<br/>(split_three, 1)"]
    Second["Second Extractor<br/>(split_head_and_permute, 'n_head')"]
    Final["Final Extracted Component<br/>Ready for intervention"]
    
    RawOutput --> First
    First --> Second
    Second --> Final
```

**Diagram: Chained Subcomponent Extraction** - Shows how multiple extractors process module output sequentially.

**Available extractor functions** in [pyvene/models/constants.py:1-17]():

| Function | Purpose | Parameters |
|----------|---------|------------|
| `split_three` | Split tensor into 3 equal parts on last dim | Index (0, 1, or 2) |
| `split_half` | Split tensor into 2 equal parts on last dim | Index (0 or 1) |
| `split_head_and_permute` | Reshape to multi-head format and permute | Number of heads (config key) |
| `split_and_select` | Split into N parts and select one | (num_slices, index) |

**Example with chaining**:
```python
"head_query_output": (
    "h[%s].attn.c_attn",           # Module path
    CONST_OUTPUT_HOOK,              # Hook type
    (split_three, 0),               # First: extract Q from QKV
    (split_head_and_permute, "n_head")  # Second: reshape to heads
)
```

**Sources**: [pyvene/models/constants.py:8-17](), [pyvene/models/gpt2/modelings_intervenable_gpt2.py:30-32]()

---

## Testing Your Implementation

After adding your model, verify it works correctly:

### Basic Functionality Test

```python
import torch
from pyvene import IntervenableModel, IntervenableConfig, RepresentationConfig
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load your model
model = AutoModelForCausalLM.from_pretrained("your-org/your-model")
tokenizer = AutoTokenizer.from_pretrained("your-org/your-model")

# Create intervention config
config = IntervenableConfig([
    RepresentationConfig(
        layer=5,
        component="block_output",  # Test basic anchor point
        intervention_type="VanillaIntervention"
    )
])

# Wrap model
intervenable = IntervenableModel(config, model)

# Test intervention
base = tokenizer("The cat sat on", return_tensors="pt")
source = tokenizer("The dog sat on", return_tensors="pt")

_, outputs = intervenable(
    base,
    [source],
    {"sources->base": [[0, 1, 2]]}  # Intervene on first 3 tokens
)

print("Success! Model integration works.")
```

### Test Multiple Anchor Points

Create a test script that verifies all your defined anchor points are accessible:

```python
test_anchors = [
    "block_input", "block_output",
    "mlp_output", "attention_output",
    "query_output", "key_output", "value_output",
    "head_query_output", "head_key_output"
]

for anchor in test_anchors:
    try:
        config = IntervenableConfig([
            RepresentationConfig(layer=0, component=anchor)
        ])
        intervenable = IntervenableModel(config, model)
        print(f"✓ {anchor} works")
    except Exception as e:
        print(f"✗ {anchor} failed: {e}")
```

**Sources**: Based on testing patterns from [pyvene/models/gpt2/modelings_intervenable_gpt2.py:75-103]()

---

## Complete Example: Adding a New Model

Here's a complete minimal example for adding a hypothetical model:

```python
# pyvene/models/my_model/modelings_intervenable_my_model.py

from ..constants import *

# Base model mappings
my_model_type_to_module_mapping = {
    "block_input": ("encoder.layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("encoder.layers[%s]", CONST_OUTPUT_HOOK),
    "mlp_output": ("encoder.layers[%s].ffn", CONST_OUTPUT_HOOK),
    "attention_output": ("encoder.layers[%s].attn", CONST_OUTPUT_HOOK),
}

my_model_type_to_dimension_mapping = {
    "block_input": ("d_model",),
    "block_output": ("d_model",),
    "mlp_output": ("d_model",),
    "attention_output": ("d_model",),
}

# LM head variant
my_model_lm_type_to_module_mapping = {}
for k, v in my_model_type_to_module_mapping.items():
    my_model_lm_type_to_module_mapping[k] = (f"model.{v[0]}", ) + v[1:]

my_model_lm_type_to_dimension_mapping = my_model_type_to_dimension_mapping
```

Then register in `intervenable_modelcard.py`:

```python
# Add to imports
from .my_model.modelings_intervenable_my_model import *

# Add to type_to_module_mapping
hf_models.my_model.modeling_my_model.MyModel: my_model_type_to_module_mapping,
hf_models.my_model.modeling_my_model.MyModelForCausalLM: my_model_lm_type_to_module_mapping,

# Add to type_to_dimension_mapping
hf_models.my_model.modeling_my_model.MyModel: my_model_type_to_dimension_mapping,
hf_models.my_model.modeling_my_model.MyModelForCausalLM: my_model_lm_type_to_dimension_mapping,
```

**Sources**: [pyvene/models/olmo2/modelings_intervenable_olmo2.py:17-63](), [pyvene/models/intervenable_modelcard.py:51-138]()

---

## Troubleshooting Common Issues

### Issue 1: Module Path Not Found

**Error**: `AttributeError: 'XModel' object has no attribute 'layers'`

**Solution**: Verify the module path matches your model's actual structure. Use Python debugger or print statements to inspect the model:

```python
model = AutoModelForCausalLM.from_pretrained("your-model")
print(model)  # Inspect structure

# Navigate to verify path
layer_0 = model.model.layers[0]  # or model.encoder.layers[0], etc.
print(layer_0)
```

---

### Issue 2: Dimension Mismatch

**Error**: `RuntimeError: tensor size mismatch`

**Solution**: Check that your dimension mapping correctly references config attributes:

```python
config = AutoConfig.from_pretrained("your-model")
print(config)  # Check attribute names

# Verify dimension calculations
print(f"Hidden size: {config.hidden_size}")
print(f"Num heads: {config.num_attention_heads}")
print(f"Per-head dim: {config.hidden_size // config.num_attention_heads}")
```

---

### Issue 3: Hook Not Firing

**Error**: Intervention seems to have no effect

**Solution**: Verify you're using the correct hook type (INPUT vs OUTPUT):
- Use `CONST_INPUT_HOOK` to intercept inputs before processing
- Use `CONST_OUTPUT_HOOK` to intercept outputs after processing
- For attention values, `o_proj` input hook is typically needed (before final projection)

**Sources**: [pyvene/models/constants.py:3-4]()

---

## Best Practices

1. **Follow Naming Conventions**: Use the standard anchor point names when applicable for consistency across models
2. **Support Common Variants**: Add LM head and classifier variants if your model has them
3. **Document Unusual Patterns**: Add comments explaining non-standard architectural features
4. **Test Thoroughly**: Verify all anchor points work with both vanilla and trainable interventions
5. **Consider Performance**: Grouped query attention models need special handling for KV heads
6. **Add Helper Functions**: Create convenience functions for model loading (optional but helpful)

**Sources**: [pyvene/models/gpt2/modelings_intervenable_gpt2.py:1-121](), [pyvene/models/olmo2/modelings_intervenable_olmo2.py:1-94]()

---

## Next Steps

After successfully adding your model:

1. **Add Tests**: Create unit tests following the patterns in [Testing](#8.2)
2. **Update Documentation**: Add your model to the [Transformer Models](#4.2) or [Other Architectures](#4.3) page
3. **Contribute**: Consider submitting a pull request to share your model support with the community (see [Getting Started with Development](#8.1))

**Sources**: [pyvene/models/intervenable_modelcard.py:23-30]()

---

# Page: NDIF Integration

# NDIF Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/guides/ndif.rst](docs/source/guides/ndif.rst)

</details>



This page documents the integration between PyVene and NDIF (Neural Data Interface), which enables remote intervention calls without requiring users to download or host their own large language models (LLMs). This feature allows for efficient model analysis and intervention by leveraging remote computational resources.

For information about running interventions locally with PyVene, see [Core Architecture](#2) and [IntervenableModel](#2.1).

## What is NDIF?

NDIF (Neural Data Interface) is a service that provides access to language models through remote API calls. When integrated with PyVene, NDIF allows users to perform model interventions without having to download model weights or use local GPU resources.

This integration is particularly useful for:
- Users with limited computational resources
- Quick prototyping and experimentation
- Working with large models that wouldn't fit on local hardware

```mermaid
flowchart LR
    subgraph "Local Environment"
        A["User Code"]
        B["PyVene"]
        C["nnsight Client"]
    end
    
    subgraph "NDIF Remote Service"
        D["API Gateway"]
        E["Model Hosting"]
        F["Intervention Processing"]
    end
    
    A --> B
    B --> C
    C <--> D
    D --> E
    D --> F
    E <--> F
```

Sources: [docs/source/guides/ndif.rst:1-5]()

## Setting Up NDIF Integration

### Installation

To use NDIF with PyVene, you need to install the `nnsight` library which handles the communication with NDIF servers:

```
pip install nnsight
```

The `nnsight` library provides the `LanguageModel` class that serves as the bridge between your local environment and the NDIF service.

Sources: [docs/source/guides/ndif.rst:7-11]()

### Basic Usage

To use NDIF with PyVene, follow these steps:

1. Load a model using NDIF's `LanguageModel` class
2. Create a tokenizer for the model
3. Use PyVene's `build_intervenable_model` function to wrap the NDIF model

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant NNSight as "nnsight.LanguageModel"
    participant PyVene as "pv.build_intervenable_model"
    participant RemoteModel as "NDIF Remote Model"
    
    User->>NNSight: LanguageModel('model_name')
    NNSight-->>User: model_instance
    User->>PyVene: build_intervenable_model(config, model=model_instance)
    
    alt remote=False
        PyVene->>NNSight: Run locally
    else remote=True
        PyVene->>NNSight: Send request
        NNSight->>RemoteModel: Execute remotely
        RemoteModel-->>NNSight: Return results
        NNSight-->>PyVene: Forward results
    end
    
    PyVene-->>User: intervenable_model
```

Sources: [docs/source/guides/ndif.rst:13-28]()

## Implementation Example

Here's an example of how to create an intervenable model using NDIF:

```python
from nnsight import LanguageModel
from transformers import AutoTokenizer
import pyvene as pv

# Load a model using nnsight
gpt2_ndif = LanguageModel('openai-community/gpt2', device_map='cpu')
tokenizer = AutoTokenizer.from_pretrained('openai-community/gpt2')

# Create an intervenable model with PyVene
pv_gpt2_ndif = pv.build_intervenable_model({
   "component": "transformer.h[10].attn.attn_dropout.input",
   "intervention": pv.CollectIntervention()
}, model=gpt2_ndif, remote=False)

# Use the intervenable model as usual
input_ids = tokenizer("Hello world", return_tensors="pt").input_ids
outputs = pv_gpt2_ndif(input_ids)
```

In this example, `remote=False` means the execution happens locally. Setting `remote=True` would execute the model and interventions on NDIF's remote servers instead of your local machine.

Sources: [docs/source/guides/ndif.rst:13-30]()

## Local vs. Remote Execution

PyVene's NDIF integration supports two execution modes:

| Parameter | Execution Mode | Resource Usage | Status |
|-----------|---------------|---------------|--------|
| `remote=False` | Local | Uses local CPU/GPU resources | Available |
| `remote=True` | Remote | Zero local GPU resource required | Under construction |

When using `remote=True`, all computations happen on NDIF servers, which allows you to work with large models without strong local hardware. This is especially useful for resource-intensive operations like causal tracing or subspace interventions.

```mermaid
graph TD
    A["User Code"]
    B["PyVene"]
    C{"remote=True?"}
    D["Local Execution"]
    E["Remote Execution"]
    F["Local Hardware"]
    G["NDIF Servers"]
    
    A --> B
    B --> C
    C -->|"No"| D
    C -->|"Yes"| E
    D --> F
    E --> G
```

Sources: [docs/source/guides/ndif.rst:30-33]()

## Integration Architecture

The PyVene-NDIF integration works by having PyVene detect and adapt to NDIF models. The `build_intervenable_model` function serves as the main entry point for creating intervenable models from NDIF models.

```mermaid
classDiagram
    class LanguageModel {
        +__init__(model_name, device_map)
        +forward(input_ids)
    }
    
    class IntervenableModel {
        +__init__(model, config)
        +forward(inputs, intervention_sources)
        +apply_interventions(activations, sources)
    }
    
    class CollectIntervention {
        +do_intervention(base_act, source_act, subspaces)
    }
    
    class RemoteExecutor {
        +execute(model, inputs, operations)
        +retrieve_results()
    }
    
    LanguageModel <-- IntervenableModel : wraps
    IntervenableModel --> CollectIntervention : uses
    IntervenableModel --> RemoteExecutor : uses when remote=True
```

When PyVene detects an NDIF model, it adapts its intervention mechanism to work with the NDIF model's structure. This allows the same intervention APIs to work seamlessly whether using local models or NDIF models.

Sources: [docs/source/guides/ndif.rst:13-28]()

## Current Status and Limitations

The NDIF integration is currently under development. Here's the current status:

- Local execution mode (`remote=False`) is fully functional
- Remote execution mode (`remote=True`) is still under construction
- Example code is available in the main PyVene tutorial

When the remote execution mode is fully implemented, users will be able to perform interventions on large models without any local GPU resources.

Sources: [docs/source/guides/ndif.rst:30-33]()

## Conclusion

The NDIF integration provides a way to leverage remote computational resources for model interventions, making PyVene more accessible to users with limited hardware. As this feature continues to develop, it will enable more powerful and resource-efficient model analysis and intervention workflows.

For more information about using PyVene for interventions, refer to the [IntervenableModel API](#6.1) and [Intervention Classes API](#6.2).

Sources: [docs/source/guides/ndif.rst:1-33]()