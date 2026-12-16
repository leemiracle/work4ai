<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · page 4 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/configs.py](internal/configs.py)

</details>



This document details the configuration management system used in MultiNeRF. It explains how configuration parameters are defined, loaded, and used throughout the codebase. For information about specific configuration parameters, see [Config Parameters](#4.1).

## Overview

MultiNeRF uses [Gin](https://github.com/google/gin-config) for configuration management, providing a flexible way to define and override parameters at runtime. The configuration system serves several critical functions:

1. Defining default values for all parameters
2. Loading configuration from files
3. Overriding parameters via command-line arguments
4. Saving configurations for reproducibility

The configuration system enables users to customize training, evaluation, and rendering without modifying the source code.

Sources: [internal/configs.py:15-193](), [README.md:46-51]()

## Configuration System Architecture

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        A["Config Files (.gin)"]
        B["Command-line Arguments"]
    end

    subgraph "Processing"
        C["gin.parse_config_files_and_bindings()"]
        D["load_config()"]
    end

    subgraph "Configuration Object"
        E["Config Class"]
        E1["Training Parameters"]
        E2["Model Parameters"]
        E3["Dataset Parameters"]
        E4["Rendering Parameters"]
        E -->|"contains"| E1
        E -->|"contains"| E2
        E -->|"contains"| E3
        E -->|"contains"| E4
    end

    subgraph "Consumers"
        F["train.py"]
        G["render.py"]
        H["eval.py"]
    end

    A -->|"loaded by"| C
    B -->|"parsed by"| C
    C --> D
    D -->|"produces"| E
    E -->|"used by"| F
    E -->|"used by"| G
    E -->|"used by"| H
```

The configuration system reads parameters from Gin configuration files and command-line arguments, processes them through Gin's parser, and creates a Config object that is used throughout the codebase.

Sources: [internal/configs.py:183-192](), [README.md:46-51]()

## Gin Configuration Framework

MultiNeRF uses Gin-Config, a lightweight configuration framework from Google. Gin allows for dependency injection and configuration of Python functions/classes through:

1. Config files (`.gin` extension)
2. Command-line bindings

### Configurables

The system registers various JAX functions as "configurables" to enable their use in Gin files:

```mermaid
flowchart LR
    A["configurables dictionary"] -->|"registers"| B["JAX Functions"]
    B -->|"including"| C["jnp.log, jnp.exp, jax.nn.relu, etc."]
    D["gin.external_configurable()"] -->|"makes available in"| E["Gin files"]
    A -->|"processed by"| D
```

This registration happens through a dictionary of configurables that maps module names to lists of functions, which are then registered using `gin.external_configurable()`.

Sources: [internal/configs.py:29-42]()

## Config Class

The central component of the configuration system is the `Config` class:

```mermaid
classDiagram
    class Config {
        <<dataclass>>
        <<gin.configurable>>
        +str dataset_loader
        +str batching
        +int batch_size
        +str data_dir
        +str checkpoint_dir
        +str render_dir
        +float lr_init
        +float lr_final
        +int max_steps
        +bool randomized
        +float near
        +float far
        +...()
    }
```

The `Config` class is a Gin-configurable dataclass that defines default values for all parameters used in MultiNeRF. It is organized into logical sections:

1. **Dataset parameters**: Controls dataset loading and processing
2. **Training parameters**: Defines training behavior and optimization
3. **Rendering parameters**: Controls rendering settings
4. **Model parameters**: Configures model architecture and behavior

When loaded, all parameters are accessible as properties of the Config instance.

Sources: [internal/configs.py:45-172]()

## Configuration Parameters

The `Config` class contains over 70 parameters with default values covering all aspects of MultiNeRF functionality. Some key parameter categories include:

| Category | Parameters | Purpose |
|----------|------------|---------|
| Dataset | `dataset_loader`, `batching`, `data_dir` | Control dataset source and loading |
| Training | `max_steps`, `lr_init`, `lr_final` | Define training process and optimization |
| Rendering | `render_dir`, `render_video_fps` | Control rendering output and behavior |
| Model | `near`, `far`, `randomized` | Configure model architecture and behavior |
| Loss | `data_loss_type`, `distortion_loss_mult` | Define loss functions and weights |

These parameters allow fine-grained control over all aspects of the system.

Sources: [internal/configs.py:45-172]()

## Loading Configuration

Configuration loading is handled by the `load_config()` function:

```mermaid
flowchart TD
    A["load_config()"] -->|"calls"| B["gin.parse_config_files_and_bindings()"]
    B -->|"parses"| C["Config files (.gin)"]
    B -->|"parses"| D["Command-line bindings"]
    B -->|"creates"| E["Config object"]
    A -->|"optionally saves"| F["config.gin file"]
    F -->|"stored in"| G["checkpoint_dir"]
```

The function:
1. Parses Gin config files and command-line bindings
2. Creates a Config object with the parsed parameters
3. Optionally saves the configuration to `checkpoint_dir/config.gin` for reproducibility

This allows users to reproduce experiments by reusing the saved configuration.

Sources: [internal/configs.py:183-192]()

## Command-Line Integration

The configuration system integrates with command-line arguments through the `define_common_flags()` function, which defines flags used by both training and evaluation scripts:

```python
--gin_configs=configs/360.gin  # Path to config file
--gin_bindings="Config.data_dir = 'path/to/data'"  # Override parameters
```

The defined flags include:
- `gin_configs`: List of Gin configuration files to load
- `gin_bindings`: List of parameter overrides in Gin syntax

This allows users to customize configurations without modifying the original config files.

Sources: [internal/configs.py:175-180](), [README.md:71-77](), [README.md:81-89]()

## Using Configurations in Practice

Here's how the configuration system is typically used in practice:

```mermaid
flowchart LR
    subgraph "Training Example"
        A["python -m train"] -->|"loads"| B["--gin_configs=configs/360.gin"]
        A -->|"overrides"| C["--gin_bindings='Config.data_dir=my_dataset_dir'"]
        A -->|"overrides"| D["--gin_bindings='Config.checkpoint_dir=my_checkpoints'"]
    end

    subgraph "Rendering Example"
        E["python -m render"] -->|"loads"| F["--gin_configs=configs/360.gin"]
        E -->|"overrides"| G["--gin_bindings='Config.render_path=True'"]
        E -->|"overrides"| H["--gin_bindings='Config.render_path_frames=480'"]
    end
```

This approach allows for consistent configuration between training and rendering stages while enabling customization for specific tasks.

Sources: [README.md:71-77](), [README.md:81-89]()

## Available Configurations

MultiNeRF includes several pre-defined configuration files in the `configs/` directory:

| Config File | Purpose |
|-------------|---------|
| `360.gin` | Settings for 360° scenes (Mip-NeRF 360) |
| `blender.gin` | Settings for synthetic Blender scenes |
| `llff.gin` | Settings for forward-facing scenes |
| `rawnerf.gin` | Settings for raw image processing (RawNeRF) |

These files provide optimized settings for different types of scenes and can be used as starting points for custom configurations.

Sources: [README.md:47-50]()

## Configuration Checkpointing

For reproducibility, the configuration system automatically saves the complete configuration to a file when training starts:

```mermaid
flowchart LR
    A["load_config()"] -->|"on host_id() == 0"| B["utils.makedirs(config.checkpoint_dir)"]
    B --> C["open_file(checkpoint_dir/config.gin)"]
    C -->|"writes"| D["gin.config_str()"]
    D -->|"contains"| E["Complete configuration\nwith all parameters"]
```

This ensures that all parameters are recorded, including default values that weren't explicitly specified, making it easier to reproduce results later.

Sources: [internal/configs.py:183-192]()

## Best Practices for Configuration

When working with MultiNeRF configurations:

1. Start with an existing configuration file that matches your scene type
2. Override only the parameters needed for your specific case
3. Use command-line bindings for experiment-specific parameters
4. Create custom configuration files for reusable parameter sets
5. Save and version your configurations for reproducibility

Following these practices helps maintain reproducibility while allowing for experimentation.

Sources: [README.md:71-77](), [README.md:81-89]()

---

