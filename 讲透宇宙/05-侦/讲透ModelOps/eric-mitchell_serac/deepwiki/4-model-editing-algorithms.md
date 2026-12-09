<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/serac · page 4 Model Editing Algorithms · fetched 2026-11-28 -->

# Model Editing Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/enn.py](algs/enn.py)
- [algs/ft.py](algs/ft.py)
- [algs/gtn.py](algs/gtn.py)
- [algs/lu.py](algs/lu.py)
- [algs/rep.py](algs/rep.py)

</details>



This document provides a comprehensive overview of the five model editing algorithms implemented in the SERAC framework. These algorithms represent different approaches to modifying neural language models' behavior on specific inputs without retraining the entire model. For information about the base architecture that these algorithms extend, see [EditableModel Base Class](#3.1). For details about running experiments with these algorithms, see [Running Experiments](#6.3).

## Algorithm Overview

The SERAC framework implements five distinct model editing approaches, each inheriting from the `EditableModel` base class and implementing different strategies for targeted parameter or behavior modification:

```mermaid
graph TB
    subgraph "Model Editing Algorithms"
        EditableModel["EditableModel<br/>Base Class"]
        REP["REP (SERAC)<br/>Classifier + Replacement<br/>Cache-based"]
        ENN["ENN<br/>Meta-learning<br/>Inner-loop optimization"]
        FT["FT<br/>Fine-tuning<br/>Residual updates"]
        GTN["GTN<br/>Gradient transforms<br/>Hook-based capture"]
        LU["LU<br/>Lookup cache<br/>Direct output modification"]
    end
    
    subgraph "Core Components"
        Higher["higher library<br/>Meta-learning"]
        Hooks["hooks.py<br/>Gradient capture"]
        Classifier["BertClassifier<br/>Relevance scoring"]
        Cache["Memory cache<br/>Input/label storage"]
    end
    
    EditableModel --> REP
    EditableModel --> ENN
    EditableModel --> FT
    EditableModel --> GTN
    EditableModel --> LU
    
    ENN --> Higher
    GTN --> Hooks
    REP --> Classifier
    REP --> Cache
    LU --> Cache
```

**Sources:** [algs/rep.py:19-362](), [algs/enn.py:13-71](), [algs/ft.py:12-121](), [algs/gtn.py:119-256](), [algs/lu.py:10-90]()

## Algorithm Architecture Comparison

The five algorithms employ fundamentally different architectural strategies for model editing:

```mermaid
graph TD
    subgraph "Input Processing"
        Input["Input Batch<br/>{input_ids, labels}"]
    end
    
    subgraph "REP Algorithm"
        REPClassifier["self.classifier<br/>BertClassifier"]
        REPReplacement["self.replacement<br/>Counterfactual model"]
        REPCache["self.cache_inputs<br/>self.cache_labels"]
        Input --> REPClassifier
        REPClassifier --> REPReplacement
        REPCache --> REPReplacement
    end
    
    subgraph "ENN Algorithm" 
        ENNOptim["torch.optim.SGD<br/>Inner optimizer"]
        ENNHigher["higher.innerloop_ctx<br/>Functional model"]
        ENNSteps["config.enn.n_edit_steps<br/>Meta-learning loops"]
        Input --> ENNOptim
        ENNOptim --> ENNHigher
        ENNHigher --> ENNSteps
    end
    
    subgraph "GTN Algorithm"
        GTNHooks["hook_model()<br/>Capture __x__, __delta__"]
        GTNTransform["GradientTransform<br/>MLP networks"]
        GTNUpdate["Parameter updates<br/>Transformed gradients"]
        Input --> GTNHooks
        GTNHooks --> GTNTransform
        GTNTransform --> GTNUpdate
    end
    
    subgraph "FT Algorithm"
        FTResiduals["packed_residuals<br/>Low-rank or full"]
        FTOptimizer["OptClass<br/>configurable optimizer"]
        FTLocality["kl_loc_loss<br/>Locality preservation"]
        Input --> FTResiduals
        FTResiduals --> FTOptimizer
        FTOptimizer --> FTLocality
    end
    
    subgraph "LU Algorithm"
        LUMemory["self.memory<br/>(keys, labels)"]
        LUEncoder["_last_encoder_state<br/>Representation extraction"]
        LUThreshold["config.lu.threshold<br/>Similarity matching"]
        Input --> LUEncoder
        LUEncoder --> LUMemory
        LUMemory --> LUThreshold
    end
```

**Sources:** [algs/rep.py:149-166](), [algs/enn.py:47-71](), [algs/gtn.py:186-256](), [algs/ft.py:70-121](), [algs/lu.py:70-90]()

## Common Interface Patterns

All algorithms implement the standard `EditableModel` interface with these key methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `edit(batch, condition, detach_history)` | Create edited version of model | `(EditableModel, dict)` |
| `outer_parameters(grouped)` | Get trainable parameters | `list` or `list[dict]` |
| `forward(*inputs, **kwargs)` | Model inference with edits | `torch.Tensor` |
| `state_dict()` | Serialization state | `dict` |
| `load_state_dict(state_dict)` | Load serialized state | `None` |

The `edit()` method signature is standardized across all implementations:
- `batch`: Training batch containing edit examples
- `condition`: Optional conditioning information (unused in most algorithms)
- `detach_history`: Whether to detach computational graph for memory efficiency

**Sources:** [editable_model.py](), [algs/rep.py:149](), [algs/enn.py:47](), [algs/ft.py:70](), [algs/gtn.py:186](), [algs/lu.py:70]()

## Algorithm-Specific Implementation Details

### REP (SERAC) - Retrieval-Augmented Counterfactual Model

The `REP` class implements the main SERAC algorithm using a classifier-replacement architecture:

**Core Components:**
- `self.classifier`: Relevance classifier (typically `BertClassifier`)
- `self.replacement`: Counterfactual model for edited outputs  
- `self.cache_inputs`, `self.cache_labels`: Stored edit examples
- `self.scale`: Similarity scaling parameter

**Key Methods:**
- `run_classifier()`: Computes similarity scores between input and cache
- `build_rep_input_tokens()`: Constructs input for replacement model
- `embedding_logsim_matrix()`: Embedding-based similarity computation
- `crossattend_logsim_matrix()`: Cross-attention similarity computation

The algorithm maintains two similarity computation modes controlled by `config.rep.cross_attend`.

**Sources:** [algs/rep.py:19-362](), [algs/rep.py:256-269](), [algs/rep.py:171-201](), [algs/rep.py:203-209]()

### ENN - Editable Neural Networks

The `ENN` class uses meta-learning with the `higher` library for gradient-based editing:

**Core Components:**
- `self.edit_lrs`: Learnable per-parameter learning rates
- `fomaml_callback`: First-order approximation for efficiency
- `higher.innerloop_ctx`: Functional model wrapper for meta-learning

**Edit Process:**
1. Create SGD optimizer for inner parameters [algs/enn.py:48-49]()
2. Use `higher.innerloop_ctx` for differentiable optimization [algs/enn.py:50-57]()
3. Perform `config.enn.n_edit_steps` inner loop steps [algs/enn.py:59-62]()
4. Apply `grad_callback` for gradient processing [algs/enn.py:62]()

The algorithm supports both first-order and second-order meta-learning through `config.enn.first_order`.

**Sources:** [algs/enn.py:13-71](), [algs/enn.py:47-71](), [algs/enn.py:9-10]()

### FT - Fine-Tuning Baseline

The `FT` class implements parameter fine-tuning with optional low-rank approximations:

**Core Components:**
- `packed_residuals`: Dictionary of parameter residuals (low-rank or full)
- `locality_loss_fn`: KL divergence for locality preservation
- `OptClass`: Configurable optimizer (Adam, SGD, etc.)

**Residual Updates:**
- Full rank: `res = [nn.Parameter(torch.zeros_like(p))]` [algs/ft.py:85]()
- Low rank: `u @ v` decomposition [algs/ft.py:81-83]()
- Combined: `edited_params = [p.detach() + residuals[n]]` [algs/ft.py:99]()

**Locality Preservation:**
When `config.ft.locality.enabled`, the algorithm adds KL divergence loss between original and edited model outputs on locality samples.

**Sources:** [algs/ft.py:12-121](), [algs/ft.py:77-89](), [algs/ft.py:28-47]()

### GTN - Gradient Transform Networks

The `GTN` class transforms gradients using captured activations through hook mechanisms:

**Core Components:**
- `self.gtn`: ModuleDict of `GradientTransform` networks
- `hook_model()`: Installs hooks to capture `__x__` and `__delta__`
- `self.edit_lrs`: Per-parameter learning rates

**Gradient Capture Process:**
1. Forward pass triggers hooks that store activations in `p.__x__`
2. Backward pass stores gradients in `p.__delta__` [algs/gtn.py:195]()
3. `GradientTransform` networks process captured values [algs/gtn.py:200-207]()
4. Transformed gradients update parameters [algs/gtn.py:214-233]()

**Transform Network Configurations:**
- `combine`: Single network for concatenated inputs
- `one_sided`: Transform larger dimensionality only  
- `x_only` / `delta_only`: Transform activations or gradients only

**Sources:** [algs/gtn.py:119-256](), [algs/gtn.py:26-117](), [hooks.py]()

### LU - Lookup Cache Baseline

The `LU` class provides direct output modification based on cached representations:

**Core Components:**  
- `self.memory`: Tuple of `(memory_keys, memory_labels)`
- Similarity threshold: `config.lu.threshold`
- Output modification: `config.lu.onehot_logit`

**Model-Specific Behavior:**
- **BERT**: Classification output modification [algs/lu.py:65-66]()
- **BART/T5**: Sequence generation with label copying [algs/lu.py:40-56]()
- **GPT2**: Prefix-based matching (noted as broken) [algs/lu.py:30-39]()

The algorithm requires no training and directly modifies model outputs when input similarity exceeds the configured threshold.

**Sources:** [algs/lu.py:10-90](), [algs/lu.py:70-90](), [algs/lu.py:20-68]()

---

