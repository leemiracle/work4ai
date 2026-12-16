<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 5 Integration with Other Frameworks · fetched 2026-11-19 -->

# Integration with Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tutorial/2_with_bmtrain.py](examples/tutorial/2_with_bmtrain.py)
- [opendelta/delta_models/bitfit.py](opendelta/delta_models/bitfit.py)
- [opendelta/delta_models/soft_prompt.py](opendelta/delta_models/soft_prompt.py)

</details>



This page describes how OpenDelta integrates with other machine learning frameworks and libraries. OpenDelta provides flexible interfaces that allow it to work seamlessly with various frameworks beyond just HuggingFace Transformers, enabling parameter-efficient fine-tuning across different training infrastructures.

## Backend Architecture

OpenDelta implements a backend system that allows delta tuning methods to work with different training frameworks. This architecture enables users to apply delta tuning techniques regardless of their preferred training infrastructure.

```mermaid
flowchart TD
    A["OpenDelta DeltaBase"] --> B{"Backend Selection"}
    B -->|"backend='hf'"| C["HuggingFace Backend"]
    B -->|"backend='bmt'"| D["BMTrain Backend"]
    
    C --> E["Standard PyTorch Parameters"]
    D --> F["BMTrainModelWrapper Parameters"]
    
    E --> G["Compatible with Standard\nPyTorch Training"]
    F --> H["Compatible with BMTrain\nDistributed Training"]
    
    subgraph "Delta Models"
        I["LoraModel"]
        J["AdapterModel"]
        K["BitFitModel"]
        L["SoftPromptModel"]
        M["Other Delta Models"]
    end
    
    I & J & K & L & M --> B
```

Sources: [opendelta/delta_models/bitfit.py:116-116](), [opendelta/delta_models/soft_prompt.py:164-164]()

The backend architecture allows OpenDelta to:
1. Support multiple training frameworks with the same delta implementation
2. Wrap delta parameters in framework-specific containers when needed
3. Maintain consistent APIs across different backends

## Supported Backends

OpenDelta currently supports the following backends:

| Backend | Description | Used For |
|---------|-------------|----------|
| `hf` | HuggingFace backend (default) | Standard PyTorch training with HuggingFace models |
| `bmt` | BMTrain backend | Distributed training of large models |

Each delta model implementation in OpenDelta specifies which backends it supports through the `_supported_backends` class attribute.

Sources: [opendelta/delta_models/bitfit.py:116-116](), [opendelta/delta_models/soft_prompt.py:164-164]()

## BMTrain Integration

BMTrain is a toolkit for training large language models efficiently. OpenDelta can integrate with BMTrain to enable parameter-efficient fine-tuning in distributed training environments.

### Setting Up BMTrain with OpenDelta

```mermaid
sequenceDiagram
    participant User
    participant BMTrain as "BMTrain"
    participant Backbone as "Backbone Model"
    participant DeltaModel as "Delta Model"
    
    User->>BMTrain: Initialize BMTrain (bmt.init_distributed)
    User->>Backbone: Load pre-trained model
    User->>DeltaModel: Create delta model with backend='bmt'
    DeltaModel->>DeltaModel: Wrap delta parameters with BMTrainModelWrapper
    DeltaModel->>Backbone: Apply delta modifications
    DeltaModel->>Backbone: Freeze non-delta parameters
    User->>BMTrain: Create BMT optimizer and scheduler
    User->>BMTrain: Train model with distributed dataloader
```

Sources: [examples/tutorial/2_with_bmtrain.py:13-153]()

### Example Code for BMTrain Integration

To use OpenDelta with BMTrain, you need to:

1. Initialize BMTrain
2. Create your delta model with `backend='bmt'`
3. Use BMTrain-specific optimizers and utilities

Here's a simplified example based on the tutorial:

```python
# Initialize BMTrain
import bmtrain as bmt
bmt.init_distributed(seed=args.seed)

# Create model
model = YourBackboneModel()

# Apply delta model with BMTrain backend
delta_model = LoraModel(
    backbone_model=model, 
    modified_modules=['project_q', 'project_k'], 
    backend='bmt'
)

# Freeze non-delta parameters
delta_model.freeze_module(exclude=["deltas"], set_state_dict=True)

# Use BMTrain optimizer
optimizer = bmt.optim.AdamOffloadOptimizer(model.parameters(), weight_decay=args.weight_decay)

# Use BMTrain learning rate scheduler
lr_scheduler = bmt.lr_scheduler.Cosine(optimizer, 
                                    start_lr=args.lr,
                                    warmup_iter=args.warmup_iters, 
                                    end_iter=args.lr_decay_iters)

# Use BMTrain for training
# ...
```

Sources: [examples/tutorial/2_with_bmtrain.py:66-77](), [examples/tutorial/2_with_bmtrain.py:90-92](), [examples/tutorial/2_with_bmtrain.py:94-126]()

### Internal BMTrain Wrapping

When using the BMTrain backend, OpenDelta automatically wraps the delta parameters with `bmt.BMTrainModelWrapper`:

```mermaid
flowchart TD
    A["Delta Parameter Creation"] --> B{"Is backend='bmt'?"}
    B -->|"Yes"| C["Import bmtrain"]
    B -->|"No"| D["Use Standard Parameter"]
    C --> E["Wrap with bmt.BMTrainModelWrapper"]
    E --> F["Return Wrapped Parameter"]
    D --> G["Return Standard Parameter"]
```

Sources: [opendelta/delta_models/bitfit.py:46-48](), [opendelta/delta_models/soft_prompt.py:227-228]()

## OpenPrompt Integration

OpenPrompt is a library for prompt-based learning with pre-trained language models. OpenDelta can be integrated with OpenPrompt to combine parameter-efficient tuning with prompt-based learning.

The integration allows:
1. Using delta tuning methods within prompt-based learning workflows
2. Fine-tuning only a small number of parameters in prompt-based models
3. Applying different delta methods to prompt-tuned models

For specific examples of how to integrate OpenDelta with OpenPrompt, refer to the dedicated documentation section on [OpenPrompt Integration](#5.2).

## Accelerate and Other Integrations

OpenDelta can also work with other frameworks and libraries, including:

1. **Accelerate**: Hugging Face's library for distributed training
2. **DeepSpeed**: Microsoft's deep learning optimization library
3. **Custom training loops**: OpenDelta can be used with custom PyTorch training loops

These integrations generally follow a similar pattern:
1. Initialize the framework
2. Load the backbone model
3. Apply the delta model with the appropriate backend
4. Use the framework-specific training utilities

For more specific information about these integrations, refer to [Accelerate & Other Integrations](#5.3).

## Implementing Custom Backend Support

If you need to support a new backend framework with OpenDelta, you'll need to:

1. Add the new backend name to the `_supported_backends` list in your delta model classes
2. Implement backend-specific parameter handling in your delta model implementation
3. Add conditions to check for the backend type and apply appropriate wrappers

```python
# Example of backend-specific code in a delta model
if self.backend == 'your_backend':
    import your_backend_framework as ybf
    parameter = ybf.wrap_parameter(parameter)
```

This architecture makes OpenDelta extensible to support future training frameworks as they emerge.

Sources: [opendelta/delta_models/bitfit.py:46-48](), [opendelta/delta_models/soft_prompt.py:227-228]()

---

