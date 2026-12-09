<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 2 Core Architecture · fetched 2026-11-28 -->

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

