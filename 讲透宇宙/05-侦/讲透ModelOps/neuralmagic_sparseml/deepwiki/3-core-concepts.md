<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 3 Core Concepts · fetched 2026-11-28 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/optim/manager.py](src/sparseml/keras/optim/manager.py)
- [src/sparseml/optim/helpers.py](src/sparseml/optim/helpers.py)
- [src/sparseml/optim/manager.py](src/sparseml/optim/manager.py)
- [src/sparseml/optim/modifier.py](src/sparseml/optim/modifier.py)
- [src/sparseml/pytorch/optim/manager.py](src/sparseml/pytorch/optim/manager.py)
- [src/sparseml/pytorch/optim/optimizer.py](src/sparseml/pytorch/optim/optimizer.py)
- [src/sparseml/sparsification/modifier_epoch.py](src/sparseml/sparsification/modifier_epoch.py)
- [src/sparseml/sparsification/modifier_params.py](src/sparseml/sparsification/modifier_params.py)
- [src/sparseml/tensorflow_v1/optim/manager.py](src/sparseml/tensorflow_v1/optim/manager.py)
- [src/sparseml/utils/helpers.py](src/sparseml/utils/helpers.py)
- [tests/sparseml/optim/test_helpers.py](tests/sparseml/optim/test_helpers.py)
- [tests/sparseml/optim/test_manager.py](tests/sparseml/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_manager.py](tests/sparseml/pytorch/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_modifier_optimizer.py](tests/sparseml/pytorch/optim/test_modifier_optimizer.py)
- [tests/sparseml/pytorch/optim/test_optimizer.py](tests/sparseml/pytorch/optim/test_optimizer.py)
- [tests/sparseml/utils/test_helpers.py](tests/sparseml/utils/test_helpers.py)

</details>



This document explains the fundamental building blocks of SparseML that enable neural network optimization through techniques like pruning, quantization, and distillation. Understanding these core concepts is essential for effectively using SparseML in your machine learning workflows. For installation instructions, see [Installation and Setup](#2).

## Architectural Overview

SparseML is built around a recipe-driven architecture where YAML configurations define optimization strategies that are applied through a manager-modifier system across multiple ML frameworks:

```mermaid
flowchart TD
    subgraph "Core SparseML Architecture"
        A["Recipe YAML"] -->|"load_recipe_yaml_str()"| B["evaluate_recipe_yaml_str_equations()"]
        B -->|"BaseModifier.load_framework_list()"| C["List[BaseModifier]"]
        C -->|passed to| D["ScheduledModifierManager"]
        D -->|"modify()"| E["RecipeManagerStepWrapper"]
        E -->|wraps| F["Optimizer.step()"]
        
        G["BaseManager"] -->|extends| D
        H["BaseModifier"] -->|extends| I["ScheduledModifier"]
        I -->|instances in| C
        
        J["Framework Adapters"] -->|"PyTorch"| K["pytorch.optim.ScheduledModifierManager"] 
        J -->|"Keras"| L["keras.optim.ScheduledModifierManager"]
        J -->|"TensorFlow"| M["tensorflow_v1.optim.ScheduledModifierManager"]
    end
```

Sources: [src/sparseml/optim/helpers.py:52-82](), [src/sparseml/optim/modifier.py:285-345](), [src/sparseml/pytorch/optim/manager.py:245-300](), [src/sparseml/optim/manager.py:39-95]().

The architecture consists of four key layers:

1. **Recipe System** - YAML parsing and variable evaluation via `load_recipe_yaml_str()` and `evaluate_recipe_yaml_str_equations()`
2. **Modifier System** - Optimization algorithms implemented as `BaseModifier` subclasses
3. **Manager System** - Coordination through `ScheduledModifierManager` and lifecycle management
4. **Framework Adapters** - Framework-specific implementations for PyTorch, Keras, and TensorFlow

Let's explore each of these concepts in detail.

## Recipe System

Recipes are YAML configurations that define optimization strategies through variable evaluation and modifier declarations. The recipe system handles parsing, variable substitution, and equation evaluation.

```mermaid
flowchart TD
    subgraph "Recipe Processing Pipeline"
        A["YAML Recipe File"] -->|"_load_yaml_str_from_file()"| B["Raw YAML String"]
        B -->|"update_recipe_variables()"| C["Variable Substitution"]
        C -->|"evaluate_recipe_yaml_str_equations()"| D["Expression Evaluation"]
        D -->|"BaseModifier.load_framework_list()"| E["Modifier Objects"]
        
        F["Recipe Variables"] -->|"parse_recipe_variables()"| G["Dict[str, Any]"]
        G -->|used by| C
        
        H["eval() expressions"] -->|"restricted_eval()"| I["Computed Values"]
        I -->|replace| H
        
        J["__ALL__ tokens"] -->|"validate_str_iterable()"| K["Parameter Lists"]
    end
```

Sources: [src/sparseml/optim/helpers.py:52-82](), [src/sparseml/optim/helpers.py:133-185](), [src/sparseml/optim/helpers.py:281-309](), [src/sparseml/utils/helpers.py:127-149]().

### Recipe Structure

A recipe typically contains:

1. **Global Variables** - Values that can be referenced throughout the recipe
2. **Modifiers List** - A collection of modifiers to be applied during training
3. **Metadata** - Optional information about the recipe such as framework version

Here's a simplified example of a recipe:

```yaml
# Global variables
num_epochs: 10.0
pruning_start_epoch: 2.0
final_sparsity: 0.8

# Modifier list
modifiers:
    - !EpochRangeModifier
        start_epoch: 0.0
        end_epoch: eval(num_epochs)
        
    - !GMPruningModifier
        start_epoch: eval(pruning_start_epoch)
        end_epoch: eval(num_epochs)
        init_sparsity: 0.05
        final_sparsity: eval(final_sparsity)
        params: __ALL_PRUNABLE__
```

### Recipe Loading and Processing

The recipe system processes YAML files through several stages:

| Function | Purpose | Location |
|----------|---------|----------|
| `load_recipe_yaml_str()` | Load and parse YAML from file path or zoo stub | [src/sparseml/optim/helpers.py:52-82]() |
| `parse_recipe_variables()` | Parse variable overrides from strings or dicts | [src/sparseml/optim/helpers.py:133-185]() |
| `update_recipe_variables()` | Substitute variables in recipe YAML | [src/sparseml/optim/helpers.py:246-278]() |
| `evaluate_recipe_yaml_str_equations()` | Evaluate `eval()` expressions | [src/sparseml/optim/helpers.py:281-309]() |

### Special Tokens and Expressions

Recipes support several special constructs:

- **Variables** - Define reusable values (e.g., `num_epochs: 10.0`)
- **Expressions** - Use `eval()` syntax for computed values (e.g., `eval(num_epochs * 0.8)`)
- **Parameter Tokens** - Special strings for targeting layers:
  - `__ALL__` - All parameters
  - `__ALL_PRUNABLE__` - All prunable parameters  
  - `__FROM_PARAM__` - Parameter-derived values

Sources: [src/sparseml/optim/helpers.py:449-474](), [src/sparseml/utils/helpers.py:80-85]().

## Modifier System

Modifiers implement optimization algorithms and are organized in a class hierarchy with base classes providing common functionality:

```mermaid
flowchart TD
    subgraph "Modifier Class Hierarchy"
        A["BaseObject"] -->|extends| B["BaseModifier"]
        B -->|extends| C["BaseScheduled"] 
        B -->|"sparsification_types"| D["SparsificationTypes"]
        C -->|"start_epoch, end_epoch"| E["Scheduling Logic"]
        
        F["Framework Modifiers"] -->|PyTorch| G["pytorch.sparsification.Modifier"]
        F -->|Keras| H["keras.optim.Modifier"] 
        F -->|TensorFlow| I["tensorflow_v1.optim.Modifier"]
        
        G -->|extends| C
        H -->|extends| C
        I -->|extends| C
        
        J["Modifier Properties"] -->|"@ModifierProp"| K["Serializable Properties"]
        K -->|"restrict_initialized"| L["State Protection"]
    end
```

Sources: [src/sparseml/optim/modifier.py:270-334](), [src/sparseml/optim/modifier.py:90-247](), [src/sparseml/optim/modifier.py:374-428]().

### Modifier Categories by Sparsification Type

Modifiers are categorized by the type of optimization they implement:

| Sparsification Type | Purpose | Base Classes | Properties |
|-------------------|---------|--------------|------------|
| **Pruning** | Create sparse models by removing weights | [src/sparseml/optim/manager.py:293-302]() | `pruning_modifiers` property |
| **Quantization** | Reduce weight precision | [src/sparseml/optim/manager.py:304-314]() | `quantization_modifiers` property |
| **Learning Rate** | Control training dynamics | [src/sparseml/optim/manager.py:281-290]() | `learning_rate_modifiers` property |
| **Distillation** | Transfer knowledge between models | [src/sparseml/optim/manager.py:316-326]() | `distillation_modifiers` property |
| **Structured** | Modify model architecture | [src/sparseml/optim/manager.py:328-339]() | `structured_modifiers` property |
| **General** | Control training process | [src/sparseml/sparsification/modifier_epoch.py:56-61]() | Base training control |

### Modifier Property System

Modifiers use the `@ModifierProp` decorator to define configurable properties with validation and serialization:

```python
@ModifierProp()
def start_epoch(self) -> float:
    return self._start_epoch

@start_epoch.setter  
def start_epoch(self, value: float):
    self._start_epoch = value
```

Sources: [src/sparseml/optim/modifier.py:90-247](), [src/sparseml/sparsification/modifier_params.py:85-106]().

### Modifier Lifecycle and Scheduling

Modifiers follow a structured lifecycle managed by the `ScheduledModifierManager`:

```mermaid
flowchart TD
    subgraph "Modifier Lifecycle Management"
        A["ScheduledModifierManager.initialize()"] -->|calls| B["modifier.initialize()"]
        B -->|"update_ready(epoch, steps_per_epoch)"| C["Ready Check"]
        C -->|True| D["modifier.scheduled_update()"]
        C -->|False| E["Skip Update"]
        D -->|"optimizer_pre_step()"| F["Pre-Step Hook"]
        F -->|"optimizer.step()"| G["Actual Step"]
        G -->|"optimizer_post_step()"| H["Post-Step Hook"]
        H -->|"loss_update()"| I["Loss Modification"]
        I -->|epoch complete| J["modifier.finalize()"]
    end
```

The manager coordinates modifier execution through key methods:

| Method | Purpose | Called When |
|--------|---------|-------------|
| `initialize()` | Setup modifier state | Manager initialization |
| `update_ready()` | Check if modifier should run | Each training step |
| `scheduled_update()` | Apply modifier logic | When ready returns True |
| `optimizer_pre_step()` | Pre-optimization hook | Before `optimizer.step()` |
| `optimizer_post_step()` | Post-optimization hook | After `optimizer.step()` |
| `loss_update()` | Modify loss values | Optional loss processing |
| `finalize()` | Cleanup and complete | End of training |

Sources: [src/sparseml/pytorch/optim/manager.py:564-674](), [src/sparseml/pytorch/optim/manager.py:443-562]().

## Manager System

The `ScheduledModifierManager` coordinates modifier execution and integrates with training frameworks through wrapper classes and lifecycle management:

```mermaid
flowchart TD
    subgraph "ScheduledModifierManager Integration"
        A["ScheduledModifierManager.from_yaml()"] -->|"load_recipe_yaml_str()"| B["Recipe Loading"]
        B -->|"Modifier.load_list()"| C["Modifier Creation"]
        C -->|"validate_metadata()"| D["Manager Instance"]
        
        D -->|"modify(model, optimizer)"| E["RecipeManagerStepWrapper"]
        E -->|"__getattr__, __setattr__"| F["Proxy Pattern"]
        E -->|"step(*args, **kwargs)"| G["Intercepted Step"]
        
        G -->|"manager.update()"| H["Modifier Updates"]
        G -->|"manager.optimizer_pre_step()"| I["Pre-Step Hooks"]
        G -->|"wrapped.step()"| J["Original Step"]
        G -->|"manager.optimizer_post_step()"| K["Post-Step Hooks"]
        
        L["BaseManager"] -->|"iter_modifiers()"| M["Modifier Iteration"]
        L -->|"state_dict(), load_state_dict()"| N["State Management"]
    end
```

Sources: [src/sparseml/pytorch/optim/manager.py:258-300](), [src/sparseml/pytorch/optim/manager.py:49-243](), [src/sparseml/optim/manager.py:395-406]().

### Manager Creation and Configuration

The `ScheduledModifierManager` supports multiple creation patterns:

```python
# From YAML recipe file
manager = ScheduledModifierManager.from_yaml("recipe.yaml")

# With variable overrides  
manager = ScheduledModifierManager.from_yaml(
    "recipe.yaml", 
    recipe_variables={"num_epochs": 10, "lr": 0.001}
)

# From modifier list directly
manager = ScheduledModifierManager(modifiers=[modifier1, modifier2])
```

### Training Integration via RecipeManagerStepWrapper

The `modify()` method returns a `RecipeManagerStepWrapper` that transparently wraps the optimizer:

| Wrapper Method | Purpose | Implementation |
|----------------|---------|----------------|
| `__getattr__()` | Proxy attribute access | [src/sparseml/pytorch/optim/manager.py:102-106]() |
| `__setattr__()` | Proxy attribute setting | [src/sparseml/pytorch/optim/manager.py:108-112]() |
| `step()` | Intercept optimization step | [src/sparseml/pytorch/optim/manager.py:164-173]() |
| `loss_update()` | Optional loss modification | [src/sparseml/pytorch/optim/manager.py:185-202]() |
| `emulated_step()` | Step without actual optimization | [src/sparseml/pytorch/optim/manager.py:175-183]() |

### State Management and Persistence

Managers provide state persistence for resuming training:

```python
# Save manager state
state = manager.state_dict()

# Load manager state  
manager.load_state_dict(state)
```

Sources: [src/sparseml/pytorch/optim/manager.py:311-376](), [src/sparseml/pytorch/optim/manager.py:491-543]().

## Framework Integration Patterns

SparseML integrates with different ML frameworks through specialized manager implementations that adapt to each framework's training patterns:

```mermaid
flowchart TD
    subgraph "Framework-Specific Integration"
        A["sparseml.pytorch.optim.ScheduledModifierManager"] -->|"RecipeManagerStepWrapper"| B["Optimizer Step Interception"]
        C["sparseml.keras.optim.ScheduledModifierManager"] -->|"Keras Callbacks"| D["Training Event Hooks"]
        E["sparseml.tensorflow_v1.optim.ScheduledModifierManager"] -->|"Graph Operations"| F["TensorFlow Session Ops"]
        
        G["BaseManager"] -->|extends| A
        G -->|extends| C  
        G -->|extends| E
        
        H["Common Interface"] -->|"from_yaml()"| I["Recipe Loading"]
        H -->|"modify()"| J["Framework Adaptation"]
        H -->|"finalize()"| K["Cleanup"]
    end
```

| Framework | Integration Method | Key Classes |
|-----------|-------------------|-------------|
| **PyTorch** | Optimizer wrapper | `RecipeManagerStepWrapper` [src/sparseml/pytorch/optim/manager.py:49-243]() |
| **Keras** | Callback system | Returns `keras.callbacks.Callback` [src/sparseml/keras/optim/manager.py:98-140]() |
| **TensorFlow v1** | Graph operations | `create_ops()` method [src/sparseml/tensorflow_v1/optim/manager.py:147-215]() |

### Complete Integration Example

Here's how the components work together in a PyTorch training loop:

```python
# 1. Recipe loading and manager creation
manager = ScheduledModifierManager.from_yaml("recipe.yaml")

# 2. Model and optimizer setup  
model = MyModel()
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

# 3. Manager integration
wrapper = manager.modify(model, optimizer, steps_per_epoch=100)

# 4. Training loop with automatic modifier application
for epoch in range(num_epochs):
    for batch in dataloader:
        wrapper.zero_grad()  # Proxied to original optimizer
        loss = model(batch)
        loss = wrapper.loss_update(loss)  # Optional modifier loss processing
        loss.backward()
        wrapper.step()  # Triggers modifier updates via RecipeManagerStepWrapper

# 5. Finalization
manager.finalize(model)
```

Sources: [src/sparseml/pytorch/optim/manager.py:491-543](), [src/sparseml/keras/optim/manager.py:98-140](), [src/sparseml/tensorflow_v1/optim/manager.py:147-215]().

### Code Integration Example

Here's how these concepts translate to code in a PyTorch training pipeline:

```python
# 1. Create your model and optimizer as usual
model = Model()
optimizer = Optimizer(model.parameters())
train_data = DataLoader(...)
steps_per_epoch = len(train_data)

# 2. Load a recipe via a manager
from sparseml.pytorch.optim import ScheduledModifierManager
manager = ScheduledModifierManager.from_yaml("recipe.yaml")

# 3. Modify the model and optimizer
optimizer = manager.modify(model, optimizer, steps_per_epoch)

# 4. Train as usual - the manager intercepts the step() calls
for epoch in range(num_epochs):
    for batch in train_data:
        # Regular training loop
        optimizer.zero_grad()
        outputs = model(inputs)
        loss = loss_fn(outputs, targets)
        loss = optimizer.loss_update(loss)  # Optional loss modification
        loss.backward()
        optimizer.step()  # Manager intercepts this call

# 5. Finalize the model
manager.finalize(model)
```

Sources: [README.md:155-172](). [src/sparseml/pytorch/optim/manager.py:482-543]().

## Advanced Manager Features

The manager system provides additional capabilities for complex training scenarios:

### Staged Recipe Support

Managers support multi-stage recipes where different optimization phases are applied sequentially:

```python
# Compose multiple recipes into stages
staged_manager = ScheduledModifierManager.compose_staged(
    base_recipe="pruning_recipe.yaml",
    additional_recipe="quantization_recipe.yaml"  
)
```

### Recipe Metadata and Reproducibility

Managers preserve metadata for reproducibility and tracking:

```python
manager = ScheduledModifierManager.from_yaml(
    "recipe.yaml",
    metadata={"experiment_id": "exp_001", "dataset": "imagenet"}
)

# Access framework metadata
framework_info = manager.metadata["framework_metadata"]
```

### Modifier Filtering and Querying

Managers provide properties to query specific modifier types:

```python
# Get modifiers by type
pruning_mods = manager.pruning_modifiers
quant_mods = manager.quantization_modifiers
structured_mods = manager.structured_modifiers

# Training phase detection
current_phase = manager.phase(epoch=10.5)  # Returns "pruned", "quantized", etc.
```

Sources: [src/sparseml/optim/manager.py:125-258](), [src/sparseml/optim/manager.py:532-591](), [src/sparseml/optim/helpers.py:604-649]().

## Summary

SparseML's core concepts—recipes, modifiers, and managers—provide a flexible, declarative approach to model optimization. By understanding these concepts, you can apply state-of-the-art techniques like pruning and quantization to your models with minimal code changes.

The recipe system provides a clean way to configure and schedule optimization techniques, while modifiers implement the actual optimization algorithms. The manager ties everything together by interpreting recipes, coordinating modifiers, and integrating with the training process.

This architecture makes it straightforward to experiment with different optimization strategies and apply them to existing models without significant code changes.

---

