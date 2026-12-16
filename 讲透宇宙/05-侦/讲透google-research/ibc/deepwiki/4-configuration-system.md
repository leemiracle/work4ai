<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 4 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/particle/mlp_mse_best.gin](ibc/configs/particle/mlp_mse_best.gin)
- [ibc/configs/pushing_pixels/pixel_mdn_best.gin](ibc/configs/pushing_pixels/pixel_mdn_best.gin)
- [ibc/configs/pushing_states/mlp_mdn_best.gin](ibc/configs/pushing_states/mlp_mdn_best.gin)

</details>



This document explains the Gin configuration framework used throughout the IBC codebase and how different training tasks are configured. The configuration system provides a centralized way to specify model architectures, training parameters, and environment settings for different experimental setups.

For information about specific network architectures and their parameters, see [Network Configurations](#4.1). For details about environment-specific configuration patterns, see [Task-Specific Configurations](#4.2).

## Overview

The IBC codebase uses Google's Gin configuration framework to manage experimental parameters. The configuration system is organized hierarchically by environment type and model architecture, with `.gin` files containing parameter bindings that are applied to specific functions and classes during runtime.

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        A["Shell Scripts"]
        B["Gin Config Files"]
        C["train_eval.py"]
        D["Agent Classes"]
        E["Network Classes"]
        F["Data Processing"]
    end
    
    subgraph "Environment Categories"
        G["particle/"]
        H["pushing_states/"]
        I["pushing_pixels/"]
        J["d4rl/"]
    end
    
    subgraph "Model Types"
        K["mlp_mse_*.gin"]
        L["mlp_mdn_*.gin"]
        M["mlp_ebm_*.gin"]
        N["pixel_*.gin"]
    end
    
    subgraph "Target Classes"
        O["train_eval"]
        P["MLPMSE / MLPMDN / MLPEBM"]
        Q["ConvMLPMDN / ConvMLPEBM"]
        R["get_normalizers"]
        S["compute_dataset_statistics"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    
    G --> K
    H --> K
    H --> L
    I --> N
    
    B --> O
    B --> P
    B --> Q
    B --> R
    B --> S
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:1-35](), [ibc/configs/pushing_states/mlp_mdn_best.gin:1-39](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:1-42]()

## Configuration File Structure

The configuration files follow a consistent pattern for organizing parameters across different experimental setups:

| Parameter Category | Purpose | Example Parameters |
|-------------------|---------|-------------------|
| Training Control | Core training loop settings | `train_eval.num_iterations`, `train_eval.batch_size` |
| Model Architecture | Network structure and type | `train_eval.network`, `train_eval.loss_type` |
| Data Processing | Dataset handling and normalization | `get_normalizers.nested_obs`, `sequence_length` |
| Network Specific | Architecture-specific parameters | `MLPMSE.width`, `ConvMLPMDN.num_components` |
| Environment | Task-specific settings | `train_eval.image_obs`, `goal_tolerance` |

## Key Configuration Parameters

### Core Training Parameters

The `train_eval` function serves as the primary configuration target, accepting parameters that control the entire training pipeline:

```gin
train_eval.root_dir = '/tmp/ibc_logs/mlp_mse'
train_eval.loss_type = 'mse'
train_eval.network = 'MLPMSE'
train_eval.batch_size = 512
train_eval.num_iterations = 50000
train_eval.eval_interval = 10000
train_eval.learning_rate = 1e-3
```

### Network Architecture Configuration

Different network types are configured through class-specific parameter bindings:

**MLP Networks:**
- `MLPMSE.layers` - Layer architecture type
- `MLPMSE.width` - Hidden layer width  
- `MLPMSE.depth` - Number of layers
- `MLPMSE.rate` - Dropout rate

**Convolutional Networks:**
- `ConvMLPMDN.layers` - Layer architecture (typically 'ResNetPreActivation')
- `ConvMLPMDN.num_components` - Number of mixture components for MDN
- `ConvMLPMDN.training_temperature` - Temperature scaling during training

### Data Processing Configuration

The `get_normalizers` function is configured to handle different observation structures:

```gin
get_normalizers.nested_obs = True
get_normalizers.num_samples = 5000
compute_dataset_statistics.min_max_actions = True
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:16-35](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:16-42](), [ibc/configs/pushing_states/mlp_mdn_best.gin:16-39]()

## Configuration-to-Code Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        A["mlp_mse_best.gin"]
        B["mlp_mdn_best.gin"] 
        C["pixel_mdn_best.gin"]
    end
    
    subgraph "Parameter Bindings"
        D["train_eval.*"]
        E["MLPMSE.*"]
        F["MLPMDN.*"]
        G["ConvMLPMDN.*"]
        H["get_normalizers.*"]
    end
    
    subgraph "Target Functions/Classes"
        I["train_eval()"]
        J["MLPMSE class"]
        K["MLPMDN class"]
        L["ConvMLPMDN class"]
        M["get_normalizers()"]
    end
    
    A --> D
    A --> E
    B --> D
    B --> F
    C --> D
    C --> G
    
    A --> H
    B --> H
    C --> H
    
    D --> I
    E --> J
    F --> K
    G --> L
    H --> M
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:1-35](), [ibc/configs/pushing_states/mlp_mdn_best.gin:1-39](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:1-42]()

## Environment-Specific Configuration Patterns

### Particle Environment Configuration

Particle environments use nested observations and typically require fewer training iterations:

```gin
train_eval.sequence_length = 2
get_normalizers.nested_obs = True
train_eval.num_iterations = 50000
train_eval.eval_episodes = 50
```

### Block Pushing Configuration  

Block pushing environments support both state-based and pixel-based observations:

**State-based:**
```gin
get_normalizers.nested_obs = True
train_eval.num_iterations = 100000
train_eval.eval_episodes = 100
```

**Pixel-based:**
```gin
train_eval.image_obs = True
get_normalizers.nested_obs = True
compute_dataset_statistics.min_max_actions = True
train_eval.goal_tolerance = 0.02
```

### Model-Specific Parameters

**MDN (Mixture Density Networks):**
- `num_components` - Number of mixture components (typically 26)
- `training_temperature` - Temperature scaling for training
- `test_temperature` - Temperature scaling for evaluation
- `test_variance_exponent` - Variance scaling during testing

**MSE (Mean Squared Error):**
- Simpler parameter set focused on network architecture
- Higher batch sizes (512 vs 128 for pixel-based models)
- Fewer training iterations for simpler tasks

Sources: [ibc/configs/particle/mlp_mse_best.gin:27-28](), [ibc/configs/pushing_states/mlp_mdn_best.gin:27](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:29-31]()

---

