<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 3 Intervention Types · fetched 2026-11-28 -->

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

