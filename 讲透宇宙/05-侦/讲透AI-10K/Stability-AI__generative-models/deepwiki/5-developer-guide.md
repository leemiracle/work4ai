<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/generative-models · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to extend, modify, or integrate with the Stability AI generative models. It provides technical information about the codebase architecture, development patterns, and best practices for working with the repository. 

For information about specific model interfaces, see [User Interfaces](#4). For details on configuring models through YAML files, see [Configuration System](#5.2). For training information, see [Model Training](#5.3).

## Core Development Philosophy

The Stability AI generative models codebase follows two main design principles:

1. **Modularity is king**: Components are designed to be reusable, composable, and configurable.
2. **Configuration-driven architecture**: Models and their components are constructed using YAML configuration files through `instantiate_from_config()`.

This approach allows for flexible experimentation while maintaining clean architecture.

Sources: [README.md:117-122]()

## Development Environment Setup

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/Stability-AI/generative-models.git
cd generative-models
```

2. Create a virtual environment (Python 3.10 recommended):
```bash
python3 -m venv .pt2
source .pt2/bin/activate
pip3 install -r requirements/pt2.txt
```

3. Install the package in development mode:
```bash
pip3 install -e .
```

4. For training, additionally install data pipeline dependencies:
```bash
pip3 install -e git+https://github.com/Stability-AI/datapipelines.git@main#egg=sdata
```

Sources: [README.md:146-180]()

## Codebase Architecture

### High-level Component Architecture

The diagram below shows the main components of the codebase and their relationships:

```mermaid
graph TD
    subgraph "Core Engine"
        DE["DiffusionEngine"]
        DN["Denoiser"]
        SM["Samplers"]
        GD["Guiders"]
    end
    
    subgraph "Networks"
        UN["UNet / VideoUNet"]
        ATT["Attention Mechanisms"]
        ST["SpacetimeAttention"]
    end
    
    subgraph "Conditioning"
        GC["GeneralConditioner"]
        TE["Text Embedders"]
        IE["Image Embedders"]
        VE["Video Embedders"]
    end
    
    subgraph "Autoencoding"
        AE["AutoencodingEngine"]
        ENC["Encoder"]
        DEC["Decoder"]
    end
    
    DE --> DN
    DE --> SM
    DE --> GC
    DE --> AE
    
    SM --> GD
    UN --> ATT
    UN --> ST
    
    GC --> TE
    GC --> IE
    GC --> VE
    
    AE --> ENC
    AE --> DEC
```

Sources: [README.md:124-142]()

### Class Hierarchy and Dependencies

This diagram shows the detailed class relationships and key abstractions in the codebase:

```mermaid
classDiagram
    class DiffusionEngine {
        +Denoiser denoiser
        +GeneralConditioner conditioner
        +AutoencodingEngine first_stage_model
        +apply_model()
        +get_samples()
    }
    
    class Denoiser {
        +Network network
        +scaling_module
        +weighting_module
        +forward()
    }
    
    class GeneralConditioner {
        +List~AbstractEmbModel~ emb_models
        +get_unconditional_conditioning()
        +forward()
    }
    
    class AbstractEmbModel {
        +bool is_trainable
        +float ucg_rate
        +str input_key
        +forward()
    }
    
    class SpatialTransformer {
        +transformer_blocks
        +forward()
    }
    
    class PostHocSpatialTransformerWithTimeMixing {
        +time_mix_blocks
        +time_mixer
        +forward()
    }
    
    DiffusionEngine --> Denoiser
    DiffusionEngine --> GeneralConditioner
    GeneralConditioner --> AbstractEmbModel
    SpatialTransformer <|-- PostHocSpatialTransformerWithTimeMixing
```

Sources: [README.md:124-142](), [sgm/modules/spacetime_attention.py:154-348]()

## Key Extension Points

The codebase is designed with several key extension points that developers can leverage to create new capabilities or modify existing ones:

### 1. Adding New Conditioning Mechanisms

The `GeneralConditioner` class manages different types of conditioning inputs through a collection of embedders. To add a new conditioning type:

1. Create a new embedder class that inherits from `AbstractEmbModel`
2. Implement the required methods, especially `forward()`
3. Configure the new embedder in your model's YAML configuration

```mermaid
graph TD
    subgraph "Conditioning System"
        GC["GeneralConditioner"]
        EM1["AbstractEmbModel"]
        EM2["CLIPTextEmbedder"]
        EM3["CLIPImageEmbedder"]
        EM4["CustomEmbedder"]
        
        GC --> EM1
        GC --> EM2
        GC --> EM3
        GC --> EM4
    end
    
    subgraph "Composition"
        CF["conditioner_config"]
        CF --> EM_LIST["emb_models: List"]
        EM_LIST --> EM_CONFIG1["Embedder 1 Config"]
        EM_LIST --> EM_CONFIG2["Embedder 2 Config"]
        EM_LIST --> EM_CONFIG3["Your Custom Embedder"]
    end
```

Sources: [README.md:312-325]()

### 2. Creating Custom Attention Mechanisms

The codebase offers several attention mechanisms for different types of models. To extend with a new attention type:

1. Understand the existing attention mechanisms in `attention.py`
2. For temporal-spatial attention, examine `spacetime_attention.py`
3. Implement your custom attention module, either by creating a new class or extending an existing one
4. Configure the model to use your attention module in the YAML config

```mermaid
graph TD
    subgraph "Attention Hierarchy"
        Base["SpatialTransformer"]
        TA["PostHocSpatialTransformerWithTimeMixing"]
        TMA["PostHocSpatialTransformerWithTimeMixingAndMotion"]
        CA["CustomAttentionMechanism"]
        
        Base --> TA
        Base --> TMA
        Base --> CA
    end
    
    subgraph "Integration Points"
        AM["attention_module_config"]
        NW["network_config"]
        
        NW --> AM
        AM --> AT["attn_type: softmax|xformers|custom"]
    end
```

Sources: [sgm/modules/spacetime_attention.py:1-596]()

### 3. Implementing Custom Samplers

Samplers control how the diffusion process unfolds. To create a custom sampler:

1. Understand existing samplers in `diffusionmodules/sampling.py`
2. Create a new sampler class
3. Configure the sampler in your model's YAML config

```mermaid
graph TD
    subgraph "Sampler System"
        SC["sampler_config"]
        SMP["Sampler"]
        DSC["Discretization"]
        GDR["Guider"]
        
        SC --> SMP
        SC --> DSC
        SC --> GDR
    end
    
    subgraph "Types"
        SMP --> SMPT["EulerEDM, DPMPP2M, etc."]
        DSC --> DSCT["EDMDiscretization, LegacyDDPMDiscretization"]
        GDR --> GDRT["VanillaCFG, LinearPredictionGuider"]
    end
```

Sources: [README.md:332-340]()

## Packaging and Distribution

### Creating Distribution Packages

The repository uses PEP 517-compliant packaging with Hatch:

1. Install Hatch:
```bash
pip install hatch
```

2. Build a wheel:
```bash
hatch build -t wheel
```

3. The built package will be in the `dist/` directory
4. Install the wheel with `pip install dist/*.whl`

Note that the package does not specify dependencies, so you'll need to install required packages manually based on your use case and PyTorch version.

Sources: [README.md:182-198](), [pyproject.toml:1-48]()

## Best Practices

### Development Workflow

1. **Follow the modular pattern**: Create self-contained, reusable components
2. **Config-driven development**: Extend functionality through configuration files
3. **Separate model definition from sampling**: Keep samplers independent from models
4. **Use the denoiser framework**: It provides a unified approach for both training and inference

### Code Organization

Keep these principles in mind when extending the codebase:

1. Separate guiders from samplers
2. Handle various conditioning types in the `GeneralConditioner`
3. Implement new variations of diffusion models by extending existing components
4. Follow existing naming and directory structure patterns

Sources: [README.md:124-142]()

## Common Development Tasks

### Creating a New Model Variant

To create a new model variant:

1. Define a new YAML configuration file in the `configs/` directory
2. Configure the model architecture, conditioning, and sampling strategy
3. Extend necessary Python classes for custom functionality
4. Instantiate the model using `instantiate_from_config()`

### Adding Support for New Data Types

To add support for new data types:

1. Create appropriate embedders for the new data type
2. Extend the preprocessing pipeline if necessary
3. Configure the conditioning system to handle the new data
4. Update or create samplers that work with the new data type

### Testing Your Extensions

For testing model extensions:

1. Start with small, focused tests on individual components
2. Move to integration tests with a complete model configuration
3. Test generation quality with various prompts and settings
4. Debug through the modular structure by isolating components

## Conclusion

This developer guide provides an overview of key extension points and development patterns for the Stability AI generative models repository. By understanding the modular architecture and following the config-driven approach, you can effectively extend and customize the models for your specific needs.

For more detailed documentation on specific areas, refer to the dedicated sections on [Inference API](#5.1), [Configuration System](#5.2), and [Model Training](#5.3).

---

