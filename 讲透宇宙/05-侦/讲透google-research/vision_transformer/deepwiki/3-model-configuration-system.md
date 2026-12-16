<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 3 Model Configuration System · fetched 2026-11-24 -->

# Model Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/common.py](vit_jax/configs/common.py)
- [vit_jax/configs/models.py](vit_jax/configs/models.py)
- [vit_jax/models.py](vit_jax/models.py)

</details>



This document provides a technical overview of the model configuration system in the vision_transformer repository. This system enables the creation, registration, and retrieval of configurations for various model architectures including Vision Transformers (ViT), MLP-Mixer, and LiT (Locked-image text Tuning) models.

For information about the model architectures themselves, see [Model Architectures](#2). For details about available model configurations, see [Available Configurations](#3.1).

## Configuration System Overview

The model configuration system is built around two primary configuration dictionaries and a registration mechanism. It provides a framework for defining model architectures with specific parameter sets that can be referenced by name.

```mermaid
flowchart TD
    subgraph "Configuration Registration System"
        RegisterDec["_register Decorator"]
        ConfigFunc["Configuration Functions<br>(get_*_config)"]
        MODEL_CONFIGS["MODEL_CONFIGS Dictionary"]
        AUGREG_CONFIGS["AUGREG_CONFIGS Dictionary"]
        
        ConfigFunc -->|"decorated by"| RegisterDec
        RegisterDec -->|"adds to"| MODEL_CONFIGS
        RegisterDec -->|"adds select configs to"| AUGREG_CONFIGS
    end
    
    subgraph "Model Instantiation"
        GetModel["get_model() Function"]
        ModelClass["Model Classes<br>(VisionTransformer, MlpMixer, LitModel)"]
        
        GetModel -->|"looks up config by name"| MODEL_CONFIGS
        GetModel -->|"instantiates"| ModelClass
        MODEL_CONFIGS -->|"provides parameters to"| ModelClass
    end
```

Sources: [vit_jax/configs/models.py:17-40](), [vit_jax/models.py:33-40]()

## Configuration Storage Mechanisms

The model configuration system maintains two dictionaries:

1. **MODEL_CONFIGS**: Stores configurations for all models, accessible by model name
2. **AUGREG_CONFIGS**: Stores a subset of configurations for AugReg models, with slightly different naming conventions

```mermaid
classDiagram
    class MODEL_CONFIGS {
        "ViT-B_16": ConfigDict
        "ViT-L_16": ConfigDict
        "Mixer-B_16": ConfigDict
        "LiT-B16B": ConfigDict
        ...
    }
    
    class AUGREG_CONFIGS {
        "B_16": ConfigDict
        "L_16": ConfigDict
        ...
    }
    
    class ConfigDict {
        model_name: String
        patches: ConfigDict
        hidden_size: Integer
        transformer: ConfigDict
        ...
    }
    
    MODEL_CONFIGS -- ConfigDict
    AUGREG_CONFIGS -- ConfigDict
```

Sources: [vit_jax/configs/models.py:17-26]()

## Configuration Registration Process

The configuration system uses a decorator pattern to register model configurations:

1. Each configuration function is decorated with the `_register` decorator
2. When the module is imported, the decorator executes and adds the configuration to the appropriate dictionaries
3. The decorator converts the configuration to an immutable (locked) format

```mermaid
sequenceDiagram
    participant ModuleImport as "Module Import"
    participant RegisterDec as "_register Decorator"
    participant ConfigFunc as "get_b16_config()"
    participant ModelConfigs as "MODEL_CONFIGS"
    participant AugregConfigs as "AUGREG_CONFIGS"
    
    ModuleImport->>ConfigFunc: Import triggers execution
    ConfigFunc->>RegisterDec: Decorated function executes
    RegisterDec->>ConfigFunc: Calls the config function
    ConfigFunc-->>RegisterDec: Returns ConfigDict
    RegisterDec->>RegisterDec: Locks the config
    RegisterDec->>ModelConfigs: Adds to MODEL_CONFIGS[name]
    alt not a Mixer and not in exclusion list
        RegisterDec->>RegisterDec: Reformats name
        RegisterDec->>AugregConfigs: Adds to AUGREG_CONFIGS[augreg_name]
    end
```

Sources: [vit_jax/configs/models.py:29-40]()

## Configuration Structure

Model configurations are structured as hierarchical `ConfigDict` objects from the `ml_collections` library. This provides a dictionary-like interface with dot notation access.

### Vision Transformer Configuration Example

```
ConfigDict({
    'model_name': 'ViT-B_16',
    'patches': ConfigDict({'size': (16, 16)}),
    'hidden_size': 768,
    'transformer': ConfigDict({
        'mlp_dim': 3072,
        'num_heads': 12,
        'num_layers': 12,
        'attention_dropout_rate': 0.0,
        'dropout_rate': 0.0
    }),
    'classifier': 'token',
    'representation_size': None
})
```

Sources: [vit_jax/configs/models.py:112-127]()

### MLP-Mixer Configuration Example

```
ConfigDict({
    'model_name': 'Mixer-B_16',
    'patches': ConfigDict({'size': (16, 16)}),
    'hidden_dim': 768,
    'num_blocks': 12,
    'tokens_mlp_dim': 384,
    'channels_mlp_dim': 3072
})
```

Sources: [vit_jax/configs/models.py:336-345]()

### LiT Configuration Example

```
ConfigDict({
    'model_name': 'LiT-B16B',
    'out_dim': (768, 768),
    'image': <ViT-B_16 Config>,
    'text_model': 'bert',
    'text': ConfigDict({'config': 'base'}),
    'pp': ConfigDict({
        'tokenizer_name': 'bert',
        'size': 224,
        'max_len': 16
    })
})
```

Sources: [vit_jax/configs/models.py:374-388]()

## Model Configuration Hierarchies

The configuration system supports inheritance-like relationships where new configurations can be derived from existing ones with modifications.

```mermaid
flowchart TD
    subgraph "Vision Transformer Hierarchies"
        ViT_B16["get_b16_config()<br>ViT-B_16"]
        ViT_B32["get_b32_config()<br>ViT-B_32"]
        ViT_B16_gap["get_b16_gap_norep_config()<br>ViT-B_16-gap-norep"]
        
        ViT_B16 -->|"patch size modified"| ViT_B32
        ViT_B16 -->|"classifier modified"| ViT_B16_gap
    end
    
    subgraph "MLP-Mixer Hierarchies"
        Mixer_B16["get_mixer_b16_config()<br>Mixer-B_16"]
        Mixer_B32["get_mixer_b32_config()<br>Mixer-B_32"]
        
        Mixer_B16 -->|"patch size modified"| Mixer_B32
    end
    
    subgraph "LiT Hierarchies"
        LiT_B16B["get_lit_b16b_config()<br>LiT-B16B"]
        LiT_B16B_2["get_lit_b16b_2_config()<br>LiT-B16B_2"]
        
        LiT_B16B -->|"out_dim modified"| LiT_B16B_2
    end
```

Sources: [vit_jax/configs/models.py:204-209](), [vit_jax/configs/models.py:349-354](), [vit_jax/configs/models.py:392-397]()

## Model Configuration Categories

The configuration system contains definitions for several categories of models:

| Category | Pattern | Examples | Key Parameters |
|----------|---------|----------|----------------|
| Vision Transformers | ViT-{size}_{patch} | ViT-B_16, ViT-L_32 | hidden_size, transformer.num_layers, transformer.num_heads |
| GAP Variants | ViT-{size}_{patch}-gap-norep | ViT-B_16-gap-norep | classifier='gap', representation_size=None |
| Hybrid Models | R{resnet_size}+ViT-{size}_{patch} | R50+ViT-B_16 | patches.size=(1,1), resnet.num_layers |
| MLP-Mixer | Mixer-{size}_{patch} | Mixer-B_16, Mixer-L_16 | hidden_dim, num_blocks, tokens_mlp_dim |
| LiT Models | LiT-{img_size}{text_size} | LiT-B16B, LiT-L16S | image, text_model, text, pp |

Sources: [vit_jax/configs/models.py:73-456]()

## Model Instantiation Process

The `get_model` function in `models.py` handles the instantiation of models using the registered configurations:

```mermaid
flowchart TD
    Start["get_model(name, **kw)"] --> NameCheck{"What's the name<br>prefix?"}
    
    NameCheck -->|"Mixer-"| MixerCreate["MlpMixer(\n  **MODEL_CONFIGS[name],\n  **kw\n)"]
    NameCheck -->|"LiT-"| LitCreate["LitModel(\n  **MODEL_CONFIGS[name],\n  **kw\n)"]
    NameCheck -->|"Other"| VitCreate["VisionTransformer(\n  **MODEL_CONFIGS[name],\n  **kw\n)"]
    
    MixerCreate --> Return["Return Model Instance"]
    LitCreate --> Return
    VitCreate --> Return
```

Sources: [vit_jax/models.py:33-40]()

## Integration with Dataset Configuration

The model configuration system integrates with dataset configurations through the `with_dataset` function in `common.py`:

```mermaid
flowchart LR
    ModelConfig["Model ConfigDict"] --> WithDataset["with_dataset(config, dataset)"]
    DatasetPresets["DATASET_PRESETS"] --> WithDataset
    WithDataset --> CombinedConfig["Final ConfigDict<br>(Model + Dataset Parameters)"]
```

Sources: [vit_jax/configs/common.py:84-115]()

## Key Configuration Parameters

The following table summarizes key configuration parameters used across different model architectures:

| Parameter | Used In | Description |
|-----------|---------|-------------|
| model_name | All | Identifier used as key in MODEL_CONFIGS |
| patches.size | All | Tuple specifying patch dimensions (height, width) |
| hidden_size | ViT | Size of the transformer hidden layer |
| transformer.mlp_dim | ViT | Size of the MLP hidden layer in transformer |
| transformer.num_heads | ViT | Number of attention heads |
| transformer.num_layers | ViT | Number of transformer layers |
| classifier | ViT | Type of classification head ('token' or 'gap') |
| representation_size | ViT | Size of representation layer (None = no layer) |
| hidden_dim | Mixer | Size of the hidden dimension |
| num_blocks | Mixer | Number of MLP-Mixer blocks |
| tokens_mlp_dim | Mixer | MLP dimension for token mixing |
| channels_mlp_dim | Mixer | MLP dimension for channel mixing |
| out_dim | LiT | Output dimensions for image and text encoders |
| text_model | LiT | Type of text encoder ('bert' or 'text_transformer') |

Sources: [vit_jax/configs/models.py:73-456]()

## Conclusion

The Model Configuration System provides a flexible and extensible framework for defining and managing model architectures in the vision_transformer repository. By using a registration-based approach with central configuration dictionaries, the system allows for easy access to predefined model configurations and supports the creation of new configurations through inheritance-like patterns.

For details on the specific configurations available, refer to [Available Configurations](#3.1). For guidance on creating custom configurations, see [Custom Configurations](#3.2).

---

