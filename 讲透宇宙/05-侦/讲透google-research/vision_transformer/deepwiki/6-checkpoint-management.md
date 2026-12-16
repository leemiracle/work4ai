<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 6 Checkpoint Management · fetched 2026-11-24 -->

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/checkpoint.py](vit_jax/checkpoint.py)
- [vit_jax/checkpoint_test.py](vit_jax/checkpoint_test.py)
- [vit_jax/test_utils.py](vit_jax/test_utils.py)

</details>



This document details the checkpoint management system in the Vision Transformer repository, which provides functionality for loading, saving, inspecting, and converting model checkpoints. This system is essential for leveraging pre-trained models and implementing fine-tuning workflows.

For information on available pre-trained models, see [Pre-trained Model Zoo](#6.1). For detailed instructions on loading and saving models, see [Loading and Saving Models](#6.2).

## Architecture Overview

The checkpoint management system provides utilities for handling model parameters saved as NumPy arrays in `.npz` files. It supports loading pre-trained weights, adapting them to new model configurations, and inspecting parameter structures.

```mermaid
flowchart TD
    subgraph "Checkpoint Management System"
        direction LR
        load["load()"]
        load_pretrained["load_pretrained()"]
        inspect["inspect_params()"]
        interpolate["interpolate_posembed()"]
        augreg_df["get_augreg_df()"]
        
        load_pretrained -->|uses| load
        load_pretrained -->|uses| inspect
        load_pretrained -->|uses| interpolate
    end
    
    pretrained["Pre-trained Checkpoint\n(.npz file)"] -->|input to| load
    model_config["Model Configuration"] -->|input to| load_pretrained
    init_params["Initial Parameters"] -->|input to| load_pretrained
    
    load_pretrained -->|outputs| adapted_params["Adapted Parameters"]
    
    gs_bucket["Google Cloud Storage\ngs://vit_models"] -->|accessed by| load
    augreg_bucket["gs://vit_models/augreg"] -->|accessed by| augreg_df
```

Sources: [vit_jax/checkpoint.py:130-142](), [vit_jax/checkpoint.py:159-206](), [vit_jax/checkpoint.py:48-80](), [vit_jax/checkpoint.py:209-238](), [vit_jax/checkpoint.py:241-288]()

## Core Components and Functions

### Parameter Loading and Inspection

The system provides functions to load parameters from checkpoints and inspect them for compatibility with model expectations.

```mermaid
flowchart LR
    subgraph "Parameter Loading Flow"
        direction TB
        npz_file["NPZ File"] -->|read by| load["load()"]
        load -->|produces| flat_params["Flattened Parameters"]
        flat_params -->|transformed by| recover_tree["recover_tree()"]
        recover_tree -->|produces| param_tree["Parameter Tree"]
        param_tree -->|validated by| inspect_params["inspect_params()"]
        inspect_params -->|returns| validated_params["Validated Parameters"]
    end
```

Sources: [vit_jax/checkpoint.py:130-142](), [vit_jax/checkpoint.py:48-80](), [vit_jax/checkpoint.py:83-109]()

### Load Function

The `load` function reads parameters from a NumPy `.npz` file and reconstructs the parameter tree structure:

1. Reads the `.npz` file using `np.load`
2. Extracts keys and values
3. Reconstructs the parameter tree using `recover_tree`
4. Converts pre-Linen parameters if necessary
5. Fixes GroupNorm parameters for Flax versions ≥ 0.3.6

Sources: [vit_jax/checkpoint.py:130-142](), [vit_jax/checkpoint.py:143-156]()

### Load Pretrained Function

The `load_pretrained` function adapts a pre-trained checkpoint for fine-tuning on a new task:

```mermaid
sequenceDiagram
    participant User
    participant load_pretrained as "load_pretrained()"
    participant load as "load()"
    participant inspect as "inspect_params()"
    participant interpolate as "interpolate_posembed()"
    
    User->>load_pretrained: Call with pretrained_path, init_params, model_config
    load_pretrained->>load: Load parameters from pretrained_path
    load->>load_pretrained: Return loaded parameters
    load_pretrained->>inspect: Validate parameters against init_params
    inspect->>load_pretrained: Return validated parameters
    
    alt representation_size is None
        load_pretrained->>load_pretrained: Drop pre_logits head
    end
    
    load_pretrained->>load_pretrained: Reset head parameters for new task
    
    alt positional embedding size mismatch
        load_pretrained->>interpolate: Rescale position embeddings
        interpolate->>load_pretrained: Return interpolated embeddings
    end
    
    load_pretrained->>User: Return adapted parameters
```

Sources: [vit_jax/checkpoint.py:159-206]()

## Position Embedding Interpolation

When loading a pre-trained model with a different input resolution or patch size, the positional embeddings need to be interpolated to match the new grid size. The `interpolate_posembed` function handles this adaptation:

```mermaid
flowchart TD
    subgraph "Position Embedding Interpolation"
        direction TB
        input["Input Embeddings\n(1, N_old, dim)"] -->|extract| class_token["Class Token\n(if present)"]
        input -->|extract| grid_old["Grid Embeddings\n(gs_old, gs_old, dim)"]
        
        grid_old -->|reshape to 2D grid| grid_2d["Grid as 2D\n(gs_old, gs_old, dim)"]
        grid_2d -->|scipy.ndimage.zoom| grid_new["Interpolated Grid\n(gs_new, gs_new, dim)"]
        grid_new -->|reshape to 1D| grid_1d["Flattened Grid\n(1, gs_new*gs_new, dim)"]
        
        class_token -->|concatenate with| grid_1d
        grid_1d -->|if class token| output["Output Embeddings\n(1, N_new, dim)"]
    end
```

Sources: [vit_jax/checkpoint.py:209-238]()

## Common Operations

### Inspecting Checkpoint Parameters

The `inspect_params` function validates checkpoint parameters against expected model parameters:

1. Flattens both the loaded and expected parameters
2. Identifies missing and extra keys
3. Handles empty dictionaries (common in Flax models)
4. Raises errors if there are missing or extra parameters

Parameters can be validated with different strictness levels using the `fail_if_extra` and `fail_if_missing` arguments.

Sources: [vit_jax/checkpoint.py:48-80]()

### Loading AugReg Models Information

The repository provides access to a dataset of pre-trained models from the "How to train your ViT?" paper using the `get_augreg_df` function. This loads a DataFrame with information about:

- Model names and architectures
- Training datasets and hyperparameters
- Fine-tuning performance
- Checkpoint file locations

Sources: [vit_jax/checkpoint.py:241-288]()

## Checkpoint File Structure

Vision Transformer checkpoints are stored as NumPy `.npz` files containing flattened model parameters. The keys in these files use a path-like structure with `/` separators, representing the nested structure of the parameter tree.

```
Transformer/encoderblock_0/LayerNorm_0/bias
Transformer/encoderblock_0/LayerNorm_0/scale
Transformer/encoderblock_0/MlpBlock_3/Dense_0/bias
Transformer/encoderblock_0/MlpBlock_3/Dense_0/kernel
...
head/kernel
head/bias
```

When loaded, these flat parameters are reconstructed into a nested Python dictionary structure that matches the Flax model's parameter hierarchy.

Sources: [vit_jax/checkpoint.py:83-109]()

## Example Usage

### Loading a Pre-trained Model for Fine-tuning

To load a pre-trained ViT model and adapt it for fine-tuning on a new task:

1. Initialize the model with your target configuration
2. Get the initial parameter structure from the model
3. Use `load_pretrained` to adapt the pre-trained weights

This process is demonstrated in the checkpoint test:

Sources: [vit_jax/checkpoint_test.py:29-42]()

### Accessing Available Pre-trained Models

To get information about available pre-trained models:

```python
# Get DataFrame with information about AugReg models
df = checkpoint.get_augreg_df()

# Find a specific model
model_info = df[(df.name == 'B/16') & (df.ds == 'i21k')]

# Get the checkpoint filename
filename = model_info['filename'].iloc[0]
path = f'gs://vit_models/augreg/{filename}.npz'
```

Sources: [vit_jax/checkpoint.py:241-288]()

## Implementation Details

### Parameter Tree Reconstruction

The checkpoint system uses a specialized tree reconstruction algorithm that:

1. Takes flattened parameters with path-like keys (e.g., `Transformer/posembed_input/pos_embedding`)
2. Recursively builds a nested dictionary structure
3. Preserves the hierarchical organization of the model parameters

This reconstruction is essential for proper parameter loading and model initialization.

Sources: [vit_jax/checkpoint.py:83-109]()

### GroupNorm Parameter Fixing

For Flax versions ≥ 0.3.6, GroupNorm parameters need special handling due to changes in Flax's internal parameter structure. The `_fix_groupnorm` function identifies and processes GroupNorm parameters to ensure compatibility.

Sources: [vit_jax/checkpoint.py:143-156]()

---

