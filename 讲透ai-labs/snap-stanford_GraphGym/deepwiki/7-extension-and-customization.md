<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 7 Extension and Customization · fetched 2026-11-19 -->

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/checkpoint.py](graphgym/checkpoint.py)
- [graphgym/cmd_args.py](graphgym/cmd_args.py)
- [graphgym/contrib/__init__.py](graphgym/contrib/__init__.py)
- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/register.py](graphgym/register.py)

</details>



This page explains how to extend and customize GraphGym to adapt it to specific research needs. GraphGym provides a flexible registration system that allows users to add custom components without modifying the core codebase. This document focuses on the mechanisms for extending GraphGym with custom implementations of layers, training loops, and other components.

For information on specific configurations of existing components, see [Configuration System](#2).

## Registration System Overview

GraphGym implements a comprehensive registration system that allows users to register custom implementations of various framework components. The registration system maps component names to their implementations, making them available for use in experiments through configuration files.

```mermaid
flowchart TD
    subgraph "Registration Mechanism"
        register["register_base()"] --> dictionaries["Component Dictionaries"]
        dictionaries --> create["Component Creation Functions"]
        create --> experiment["Experiment Pipeline"]
    end

    subgraph "Component Types"
        layers["Layers"]
        networks["Networks"]
        heads["Heads"]
        pooling["Pooling"]
        encoders["Feature Encoders"]
        stages["GNN Stages"]
        training["Training Functions"]
        loss["Loss Functions"]
        opt["Optimizers"]
        sched["Schedulers"]
        metrics["Metrics"]
        feature_aug["Feature Augmentation"]
    end

    layers --> register
    networks --> register
    heads --> register
    pooling --> register
    encoders --> register
    stages --> register
    training --> register
    loss --> register
    opt --> register
    sched --> register
    metrics --> register
    feature_aug --> register
```

The registration system maintains separate dictionaries for each component type, allowing GraphGym to look up component implementations by name during the experiment setup.

Sources: [graphgym/register.py:4-20](), [graphgym/register.py:23-46]()

### Registration Functions

GraphGym provides specialized registration functions for each component type:

| Component Type | Registration Function | Dictionary |
|----------------|------------------------|-----------|
| Activation Functions | `register_act` | `act_dict` |
| Node Encoders | `register_node_encoder` | `node_encoder_dict` |
| Edge Encoders | `register_edge_encoder` | `edge_encoder_dict` |
| GNN Stages | `register_stage` | `stage_dict` |
| GNN Heads | `register_head` | `head_dict` |
| GNN Layers | `register_layer` | `layer_dict` |
| Pooling Operations | `register_pooling` | `pooling_dict` |
| Network Architectures | `register_network` | `network_dict` |
| Configurations | `register_config` | `config_dict` |
| Datasets | `register_dataset` | `dataset_dict` |
| Data Loaders | `register_loader` | `loader_dict` |
| Optimizers | `register_optimizer` | `optimizer_dict` |
| Learning Rate Schedulers | `register_scheduler` | `scheduler_dict` |
| Loss Functions | `register_loss` | `loss_dict` |
| Training Procedures | `register_train` | `train_dict` |
| Metrics | `register_metric` | `metric_dict` |
| Feature Augmentation | `register_feature_augment` | `feature_augment_dict` |

Sources: [graphgym/register.py:49-130]()

## Contrib System

GraphGym uses a modular directory structure called `contrib` to organize custom components. Each component type has its own subdirectory where custom implementations can be placed.

```mermaid
graph TD
    subgraph "Contrib System"
        contrib["contrib/"]
        act["act/"]
        config["config/"]
        feat_aug["feature_augment/"]
        feat_enc["feature_encoder/"]
        head["head/"]
        layer["layer/"]
        loader["loader/"]
        loss["loss/"]
        network["network/"]
        optimizer["optimizer/"]
        pooling["pooling/"]
        stage["stage/"]
        train["train/"]
        transform["transform/"]
    end

    contrib --> act
    contrib --> config
    contrib --> feat_aug
    contrib --> feat_enc
    contrib --> head
    contrib --> layer
    contrib --> loader
    contrib --> loss
    contrib --> network
    contrib --> optimizer
    contrib --> pooling
    contrib --> stage
    contrib --> train
    contrib --> transform

    subgraph "Import System"
        init["__init__.py"]
        auto_import["Auto-import *.py files"]
    end

    train --> init
    init --> auto_import
```

Files in these directories are automatically imported when GraphGym is initialized, and any registered components become available for use in experiments.

Sources: [graphgym/contrib/__init__.py:1-14](), [graphgym/contrib/train/__init__.py:1-8]()

## Registration Methods

There are two ways to register custom components in GraphGym:

### 1. Decorator Method

```python
from graphgym.register import register_layer

@register_layer('my_custom_layer')
class MyCustomLayer(torch.nn.Module):
    def __init__(self, dim_in, dim_out, **kwargs):
        # Implementation...
        
    def forward(self, batch):
        # Implementation...
```

### 2. Direct Registration

```python
from graphgym.register import register_train

def my_custom_train_function(loggers, loaders, model, optimizer, scheduler):
    # Implementation...

register_train('my_custom_train', my_custom_train_function)
```

Sources: [graphgym/register.py:23-46](), [graphgym/contrib/train/example.py:76]()

## Custom Training Procedures

Training procedures in GraphGym define how models are trained, evaluated, and checkpointed. Custom training procedures can be implemented to support specialized training regimes.

```mermaid
flowchart TB
    subgraph "Custom Training Flow"
        train_func["train_function()"]
        train_epoch["train_epoch()"]
        eval_epoch["eval_epoch()"]
        ckpt["save_ckpt()/load_ckpt()"]
        loggers["loggers.update_stats()"]
    end

    train_func --> |"For each epoch"| train_epoch
    train_func --> |"Evaluation epochs"| eval_epoch
    train_func --> |"Checkpoint epochs"| ckpt
    train_epoch --> loggers
    eval_epoch --> loggers

    subgraph "Components Used"
        model["GNN Model"]
        loaders["Data Loaders"]
        optimizer["Optimizer"]
        scheduler["Scheduler"]
        loss["compute_loss()"]
    end

    train_epoch --> model
    eval_epoch --> model
    model --> loss
    train_epoch --> optimizer
    train_epoch --> scheduler
    train_epoch --> loaders
    eval_epoch --> loaders
```

### Example Custom Training Procedure

The `train_example` function in `graphgym/contrib/train/example.py` shows a typical structure for a custom training procedure:

1. Resume from checkpoint if `auto_resume` is enabled
2. Loop through epochs:
   - Train for one epoch
   - Log training metrics
   - Evaluate on validation/test sets at specified intervals
   - Save checkpoints at specified intervals
3. Clean up checkpoints if needed
4. Close loggers

To register this custom training procedure:

```python
register_train('example', train_example)
```

Sources: [graphgym/contrib/train/example.py:13-76](), [graphgym/checkpoint.py:15-87]()

## Custom Layers

Custom GNN layers are one of the most common extensions to GraphGym. A custom layer typically needs to:

1. Process node features
2. Perform message passing or other graph operations
3. Update node representations

```mermaid
flowchart LR
    subgraph "GNN Layer Registration Flow"
        CustomLayer["CustomLayer class"]
        register["@register_layer"]
        layer_dict["layer_dict"]
        create_model["create_model()"]
        experiment["GNN Experiment"]
    end

    CustomLayer --> register
    register --> layer_dict
    layer_dict --> create_model
    create_model --> experiment

    subgraph "Layer Implementation"
        init["__init__()"]
        forward["forward()"]
        message["message()"]
        update["update()"]
    end

    init --> CustomLayer
    forward --> CustomLayer
    message --> CustomLayer
    update --> CustomLayer
```

To implement a custom layer, create a new file in the `contrib/layer/` directory with your layer implementation, and register it using the `register_layer` decorator or function.

## Feature Augmentation

Feature augmentation allows enhancing node and edge features with additional information. Custom feature augmentation methods can be implemented to incorporate domain-specific knowledge or structural properties.

To create a custom feature augmentation method:

1. Implement a function that takes a graph as input and augments its features
2. Register the function using `register_feature_augment`

## ModuleStore for Advanced Registration

For more advanced registration needs, GraphGym provides a `ModuleStore` class that allows hierarchical organization of registered components:

```python
from graphgym.register import module

# Register a component in a custom group
@module.register('my_group', 'my_component')
class MyComponent:
    # Implementation...
```

This creates a nested structure where components can be organized by groups.

Sources: [graphgym/register.py:133-169]()

## Extending the Command Line Interface

GraphGym's command-line interface can be extended with additional arguments by modifying the `parse_args` function in `cmd_args.py`. This allows adding custom command-line options for your extensions.

Sources: [graphgym/cmd_args.py:1-26]()

## Best Practices for Customization

1. **Use the contrib structure**: Place custom components in the appropriate subdirectory of `contrib/`.

2. **Register all components**: Always register custom components so they can be accessed through configuration.

3. **Maintain compatibility**: Custom components should follow the same interfaces as the built-in components they extend.

4. **Documentation**: Include docstrings in your custom components explaining their purpose and requirements.

5. **Configurations**: Create example configuration files demonstrating how to use your custom components.

## Complete Extension Workflow

```mermaid
flowchart TD
    subgraph "Extension Workflow"
        direction LR
        implement["Implement Custom Component"]
        register["Register with Appropriate Function"]
        create_config["Create/Update Configuration"]
        run["Run Experiment"]
    end

    implement --> register
    register --> create_config
    create_config --> run

    subgraph "Code Organization"
        contrib["contrib/ Directory"]
        component_files["*.py Files"]
        init["__init__.py"]
    end

    implement --> contrib
    contrib --> component_files
    contrib --> init
```

By following this workflow and leveraging GraphGym's registration system, you can extend and customize the framework to meet your specific research needs without modifying the core codebase.

---

