<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 7 API Reference · fetched 2026-11-28 -->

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

