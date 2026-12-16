<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 9 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/configs/__init__.py](wan/configs/__init__.py)
- [wan/modules/model.py](wan/modules/model.py)

</details>



This developer guide provides technical documentation for developers who want to extend, modify, or integrate with the Wan2.1 video generation system. It covers the codebase structure, key interfaces, extension points, and development patterns used throughout the system.

For detailed configuration options, see [Configuration System](#8.1). For in-depth architectural explanations, see [Model Architecture Details](#8.2). For complete API documentation, see [API Reference](#8.3).

## Codebase Structure Overview

The Wan2.1 codebase is organized into several key modules that work together to provide video generation capabilities. The main entry point exports the core model classes through a clean interface.

**Package Architecture**

```mermaid
graph TD
    subgraph "Core Package Structure"
        WAN_INIT["wan/__init__.py<br/>Main Exports"]
        WAN_CONFIGS["wan/configs/<br/>Model Configurations"]
        WAN_MODULES["wan/modules/<br/>Core Components"]
    end
    
    subgraph "Core Model Classes"
        WANT2V["WanT2V<br/>wan/text2video.py"]
        WANI2V["WanI2V<br/>wan/image2video.py"] 
        WANFLF2V["WanFLF2V<br/>wan/first_last_frame2video.py"]
        WANVACE["WanVace/WanVaceMP<br/>wan/vace.py"]
    end
    
    subgraph "Interface Layers"
        GENERATE_CLI["generate.py<br/>CLI Interface"]
        GRADIO_APPS["gradio/*.py<br/>Web Interfaces"]
        DIFFUSERS_PIPE["diffusers/<br/>HF Integration"]
    end
    
    subgraph "Supporting Infrastructure"
        DISTRIBUTED["wan/distributed/<br/>Parallel Processing"]
        UTILS["wan/utils/<br/>Utilities"]
        PROMPT_EXT["prompt_extension/<br/>Prompt Enhancement"]
    end
    
    WAN_INIT --> WANT2V
    WAN_INIT --> WANI2V
    WAN_INIT --> WANFLF2V
    WAN_INIT --> WANVACE
    
    WANT2V --> WAN_MODULES
    WANI2V --> WAN_MODULES
    WANFLF2V --> WAN_MODULES
    WANVACE --> WAN_MODULES
    
    GENERATE_CLI --> WANT2V
    GENERATE_CLI --> WANI2V
    GENERATE_CLI --> WANFLF2V
    GENERATE_CLI --> WANVACE
    
    GRADIO_APPS --> WANT2V
    GRADIO_APPS --> WANI2V
    GRADIO_APPS --> WANFLF2V
    GRADIO_APPS --> WANVACE
    
    DIFFUSERS_PIPE --> WANT2V
    DIFFUSERS_PIPE --> WANI2V
    
    WANT2V --> DISTRIBUTED
    WANI2V --> DISTRIBUTED
    WANFLF2V --> DISTRIBUTED
    WANVACE --> DISTRIBUTED
```

**Main Package Exports**

The `wan` package exports its core functionality through `wan/__init__.py`:

- **Core Models**: `WanT2V`, `WanI2V`, `WanFLF2V`, `WanVace`, `WanVaceMP`
- **Supporting Modules**: `configs`, `distributed`, `modules`

This design allows developers to import core functionality directly:
```python
from wan import WanT2V, WanI2V, configs, distributed
```

Sources: [wan/__init__.py:1-6]()

## Core Model Architecture

The Wan2.1 system is built around the `WanModel` class, which is a diffusion transformer that supports multiple video generation tasks. Understanding the model architecture is crucial for extending the system.

**WanModel Architecture Mapping**

```mermaid
graph TD
    subgraph "WanModel Core Components"
        WANMODEL["WanModel<br/>wan/modules/model.py:372"]
        PATCH_EMB["patch_embedding<br/>Conv3d"]
        TEXT_EMB["text_embedding<br/>Linear + GELU"]
        TIME_EMB["time_embedding<br/>Linear + SiLU"]
        BLOCKS["blocks<br/>WanAttentionBlock[]"]
        HEAD["head<br/>Head"]
    end
    
    subgraph "WanAttentionBlock Structure"
        ATTENTION_BLOCK["WanAttentionBlock<br/>wan/modules/model.py:238"]
        NORM1["norm1<br/>WanLayerNorm"]
        SELF_ATTN["self_attn<br/>WanSelfAttention"]
        NORM3["norm3<br/>WanLayerNorm"]
        CROSS_ATTN["cross_attn<br/>WanT2VCrossAttention|WanI2VCrossAttention"]
        NORM2["norm2<br/>WanLayerNorm"]
        FFN["ffn<br/>Linear + GELU + Linear"]
        MODULATION["modulation<br/>Parameter"]
    end
    
    subgraph "Attention Mechanisms"
        SELF_ATTENTION["WanSelfAttention<br/>wan/modules/model.py:105"]
        T2V_CROSS["WanT2VCrossAttention<br/>wan/modules/model.py:162"]
        I2V_CROSS["WanI2VCrossAttention<br/>wan/modules/model.py:187"]
        FLASH_ATTN["flash_attention<br/>wan/modules/attention.py"]
    end
    
    subgraph "Positional Encodings"
        ROPE_PARAMS["rope_params<br/>wan/modules/model.py:32"]
        ROPE_APPLY["rope_apply<br/>wan/modules/model.py:43"]
        SINUSOIDAL["sinusoidal_embedding_1d<br/>wan/modules/model.py:18"]
    end
    
    WANMODEL --> PATCH_EMB
    WANMODEL --> TEXT_EMB
    WANMODEL --> TIME_EMB
    WANMODEL --> BLOCKS
    WANMODEL --> HEAD
    
    BLOCKS --> ATTENTION_BLOCK
    ATTENTION_BLOCK --> NORM1
    ATTENTION_BLOCK --> SELF_ATTN
    ATTENTION_BLOCK --> NORM3
    ATTENTION_BLOCK --> CROSS_ATTN
    ATTENTION_BLOCK --> NORM2
    ATTENTION_BLOCK --> FFN
    ATTENTION_BLOCK --> MODULATION
    
    SELF_ATTN --> SELF_ATTENTION
    CROSS_ATTN --> T2V_CROSS
    CROSS_ATTN --> I2V_CROSS
    SELF_ATTENTION --> FLASH_ATTN
    T2V_CROSS --> FLASH_ATTN
    I2V_CROSS --> FLASH_ATTN
    
    SELF_ATTENTION --> ROPE_PARAMS
    SELF_ATTENTION --> ROPE_APPLY
    TIME_EMB --> SINUSOIDAL
```

**Model Type Configuration**

The `WanModel` supports different model types through the `model_type` parameter:

| Model Type | Cross Attention Class | Purpose |
|------------|----------------------|---------|
| `'t2v'` | `WanT2VCrossAttention` | Text-to-video generation |
| `'i2v'` | `WanI2VCrossAttention` | Image-to-video generation |
| `'flf2v'` | `WanI2VCrossAttention` | First-last-frame-to-video |
| `'vace'` | `WanT2VCrossAttention` | Video editing |

**Key Model Components**

| Component | Class | Location | Purpose |
|-----------|-------|----------|---------|
| Patch Embedding | `nn.Conv3d` | [wan/modules/model.py:456-457]() | Convert video patches to tokens |
| Text Embedding | `nn.Sequential` | [wan/modules/model.py:458-460]() | Process text embeddings |
| Time Embedding | `nn.Sequential` | [wan/modules/model.py:462-464]() | Encode diffusion timesteps |
| Attention Blocks | `WanAttentionBlock` | [wan/modules/model.py:468-472]() | Core transformer layers |
| Output Head | `Head` | [wan/modules/model.py:475]() | Generate final outputs |

Sources: [wan/modules/model.py:372-632]()

## Attention Mechanism Architecture

The attention system in Wan2.1 is built around specialized attention classes that handle different input modalities. Understanding these mechanisms is crucial for extending the model's capabilities.

**Attention Class Hierarchy**

```mermaid
graph TD
    subgraph "Base Attention Classes"
        WAN_SELF_ATTN["WanSelfAttention<br/>wan/modules/model.py:105"]
        Q_PROJ["q<br/>nn.Linear"]
        K_PROJ["k<br/>nn.Linear"]
        V_PROJ["v<br/>nn.Linear"]
        O_PROJ["o<br/>nn.Linear"]
        NORM_Q["norm_q<br/>WanRMSNorm"]
        NORM_K["norm_k<br/>WanRMSNorm"]
    end
    
    subgraph "Cross-Attention Variants"
        T2V_CROSS_ATTN["WanT2VCrossAttention<br/>wan/modules/model.py:162"]
        I2V_CROSS_ATTN["WanI2VCrossAttention<br/>wan/modules/model.py:187"]
        K_IMG["k_img<br/>nn.Linear"]
        V_IMG["v_img<br/>nn.Linear"]
        NORM_K_IMG["norm_k_img<br/>WanRMSNorm"]
    end
    
    subgraph "Attention Registry"
        CROSS_ATTN_CLASSES["WAN_CROSSATTENTION_CLASSES<br/>wan/modules/model.py:232"]
        T2V_KEY["'t2v_cross_attn'"]
        I2V_KEY["'i2v_cross_attn'"]
    end
    
    subgraph "Flash Attention Integration"
        FLASH_ATTENTION["flash_attention<br/>wan/modules/attention.py"]
        ROPE_APPLY_FUNC["rope_apply<br/>wan/modules/model.py:43"]
    end
    
    WAN_SELF_ATTN --> Q_PROJ
    WAN_SELF_ATTN --> K_PROJ
    WAN_SELF_ATTN --> V_PROJ
    WAN_SELF_ATTN --> O_PROJ
    WAN_SELF_ATTN --> NORM_Q
    WAN_SELF_ATTN --> NORM_K
    
    T2V_CROSS_ATTN --> WAN_SELF_ATTN
    I2V_CROSS_ATTN --> WAN_SELF_ATTN
    I2V_CROSS_ATTN --> K_IMG
    I2V_CROSS_ATTN --> V_IMG
    I2V_CROSS_ATTN --> NORM_K_IMG
    
    CROSS_ATTN_CLASSES --> T2V_KEY
    CROSS_ATTN_CLASSES --> I2V_KEY
    T2V_KEY --> T2V_CROSS_ATTN
    I2V_KEY --> I2V_CROSS_ATTN
    
    WAN_SELF_ATTN --> FLASH_ATTENTION
    T2V_CROSS_ATTN --> FLASH_ATTENTION
    I2V_CROSS_ATTN --> FLASH_ATTENTION
    WAN_SELF_ATTN --> ROPE_APPLY_FUNC
```

**Attention Mechanism Details**

| Attention Class | Inheritance | Specific Features | Context Processing |
|-----------------|-------------|-------------------|-------------------|
| `WanSelfAttention` | Base class | RoPE positional encoding | Video tokens |
| `WanT2VCrossAttention` | Extends `WanSelfAttention` | Standard cross-attention | Text embeddings |
| `WanI2VCrossAttention` | Extends `WanSelfAttention` | Dual image/text attention | Image + text embeddings |

**Key Attention Constants**

```python
T5_CONTEXT_TOKEN_NUMBER = 512                    # Text context length
FIRST_LAST_FRAME_CONTEXT_TOKEN_NUMBER = 257 * 2  # Image context length
```

**Extension Points**

Developers can extend the attention system by:

1. **Adding New Cross-Attention Classes**: Implement custom attention patterns in `WAN_CROSSATTENTION_CLASSES`
2. **Modifying Positional Encoding**: Customize `rope_params` and `rope_apply` functions
3. **Custom Normalization**: Extend `WanRMSNorm` or `WanLayerNorm` classes
4. **Flash Attention Integration**: Customize attention computation in `flash_attention`

Sources: [wan/modules/model.py:14-235]()

## Configuration System Architecture

The Wan2.1 configuration system provides a centralized way to manage model parameters, supported resolutions, and task-specific settings. Understanding this system is essential for adding new models or modifying existing behavior.

**Configuration Registry Structure**

```mermaid
graph TD
    subgraph "Core Configuration Objects"
        WAN_CONFIGS["WAN_CONFIGS<br/>wan/configs/__init__.py:20"]
        SIZE_CONFIGS["SIZE_CONFIGS<br/>wan/configs/__init__.py:30"]
        SUPPORTED_SIZES["SUPPORTED_SIZES<br/>wan/configs/__init__.py:45"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS<br/>wan/configs/__init__.py:38"]
    end
    
    subgraph "Model Configuration Instances"
        T2V_14B["'t2v-14B'<br/>t2v_14B"]
        T2V_1_3B["'t2v-1.3B'<br/>t2v_1_3B"]
        I2V_14B["'i2v-14B'<br/>i2v_14B"]
        T2I_14B["'t2i-14B'<br/>t2i_14B"]
        FLF2V_14B["'flf2v-14B'<br/>flf2v_14B"]
        VACE_1_3B["'vace-1.3B'<br/>t2v_1_3B"]
        VACE_14B["'vace-14B'<br/>t2v_14B"]
    end
    
    subgraph "Size Configuration Options"
        SIZE_720_1280["'720*1280'<br/>(720, 1280)"]
        SIZE_1280_720["'1280*720'<br/>(1280, 720)"]
        SIZE_480_832["'480*832'<br/>(480, 832)"]
        SIZE_832_480["'832*480'<br/>(832, 480)"]
        SIZE_1024_1024["'1024*1024'<br/>(1024, 1024)"]
    end
    
    subgraph "Configuration Inheritance"
        BASE_T2V_14B["t2v_14B<br/>wan/configs/wan_t2v_14B.py"]
        BASE_I2V_14B["i2v_14B<br/>wan/configs/wan_i2v_14B.py"]
        BASE_T2V_1_3B["t2v_1_3B<br/>wan/configs/wan_t2v_1_3B.py"]
        DEEPCOPY["copy.deepcopy<br/>wan/configs/__init__.py:12"]
    end
    
    WAN_CONFIGS --> T2V_14B
    WAN_CONFIGS --> T2V_1_3B
    WAN_CONFIGS --> I2V_14B
    WAN_CONFIGS --> T2I_14B
    WAN_CONFIGS --> FLF2V_14B
    WAN_CONFIGS --> VACE_1_3B
    WAN_CONFIGS --> VACE_14B
    
    SIZE_CONFIGS --> SIZE_720_1280
    SIZE_CONFIGS --> SIZE_1280_720
    SIZE_CONFIGS --> SIZE_480_832
    SIZE_CONFIGS --> SIZE_832_480
    SIZE_CONFIGS --> SIZE_1024_1024
    
    T2I_14B --> DEEPCOPY
    FLF2V_14B --> DEEPCOPY
    DEEPCOPY --> BASE_T2V_14B
    DEEPCOPY --> BASE_I2V_14B
    
    BASE_T2V_14B --> T2V_14B
    BASE_I2V_14B --> I2V_14B
    BASE_T2V_1_3B --> T2V_1_3B
```

**Configuration Mapping Tables**

| Configuration Key | Base Configuration | Model Type | Shared With |
|-------------------|-------------------|------------|-------------|
| `'t2v-14B'` | `t2v_14B` | Text-to-video | - |
| `'t2v-1.3B'` | `t2v_1_3B` | Text-to-video | - |
| `'i2v-14B'` | `i2v_14B` | Image-to-video | - |
| `'t2i-14B'` | `t2v_14B` (copied) | Text-to-image | `'t2v-14B'` |
| `'flf2v-14B'` | `i2v_14B` (copied) | First-last-frame | `'i2v-14B'` |
| `'vace-1.3B'` | `t2v_1_3B` | Video editing | `'t2v-1.3B'` |
| `'vace-14B'` | `t2v_14B` | Video editing | `'t2v-14B'` |

**Supported Resolution Matrix**

| Model | 720×1280 | 1280×720 | 480×832 | 832×480 | 1024×1024 |
|-------|----------|----------|---------|---------|-----------|
| `t2v-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |
| `t2v-1.3B` | ✗ | ✗ | ✓ | ✓ | ✗ |
| `i2v-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |
| `flf2v-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |
| `t2i-14B` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `vace-1.3B` | ✗ | ✗ | ✓ | ✓ | ✗ |
| `vace-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |

**Configuration Extension Pattern**

To add a new model configuration:

1. **Create base configuration**: Define model parameters in `wan/configs/`
2. **Register in WAN_CONFIGS**: Add entry to configuration registry
3. **Define supported sizes**: Add to `SUPPORTED_SIZES` mapping
4. **Handle inheritance**: Use `copy.deepcopy` for shared configurations

Example configuration extension:
```python
# Add to wan/configs/__init__.py
new_model_config = copy.deepcopy(base_config)
new_model_config.sample_neg_prompt = "custom negative prompt"
WAN_CONFIGS['new-model'] = new_model_config
SUPPORTED_SIZES['new-model'] = ('480*832', '832*480')
```

Sources: [wan/configs/__init__.py:1-54]()

## Development Workflow and Best Practices

Understanding the development workflow helps developers contribute effectively to the codebase and maintain consistency with existing patterns.

```mermaid
graph TD
    subgraph "Development Phases"
        SETUP["Environment Setup<br/>Dependencies & Build"]
        CONFIG["Configuration Design<br/>Model Parameters"]
        IMPLEMENT["Model Implementation<br/>Core Logic"]
        INTERFACE["Interface Integration<br/>CLI, Gradio, Diffusers"]
        TEST["Testing & Validation<br/>Unit & Integration Tests"]
        DEPLOY["Deployment<br/>Distribution & Packaging"]
    end
    
    subgraph "Code Quality Gates"
        LINT["Code Linting<br/>Style & Standards"]
        TYPE_CHECK["Type Checking<br/>Static Analysis"]
        UNIT_TESTS["Unit Tests<br/>Component Testing"]
        INTEGRATION_TESTS["Integration Tests<br/>End-to-End Validation"]
    end
    
    subgraph "Extension Points"
        NEW_MODEL["New Model Class<br/>Inherit from Base Pattern"]
        NEW_INTERFACE["New Interface<br/>CLI, Web, or API"]
        NEW_COMPONENT["New Component<br/>Encoder, Decoder, Scheduler"]
        NEW_DISTRIBUTED["New Distributed Strategy<br/>Parallelism & Optimization"]
    end
    
    SETUP --> CONFIG
    CONFIG --> IMPLEMENT
    IMPLEMENT --> INTERFACE
    INTERFACE --> TEST
    TEST --> DEPLOY
    
    IMPLEMENT --> LINT
    IMPLEMENT --> TYPE_CHECK
    INTERFACE --> UNIT_TESTS
    TEST --> INTEGRATION_TESTS
    
    IMPLEMENT --> NEW_MODEL
    INTERFACE --> NEW_INTERFACE
    IMPLEMENT --> NEW_COMPONENT
    IMPLEMENT --> NEW_DISTRIBUTED
```

**Key Development Patterns**

| Pattern | Description | Example Location |
|---------|-------------|------------------|
| Model Factory | Centralized model instantiation | `wan/__init__.py` exports |
| Configuration-Driven | Parameters defined in config files | `wan/configs/` directory |
| Interface Abstraction | Common interfaces across models | Model class `generate()` methods |
| Modular Components | Pluggable architecture pieces | `wan/modules/` subdirectories |
| Distributed-Ready | Built-in parallelism support | `wan/distributed/` strategies |

**Extension Guidelines**

When extending the system, developers should:

1. Follow the established naming conventions (e.g., `Wan*` for model classes)
2. Implement the common interface methods (`generate`, `preprocess`, `postprocess`)
3. Use the configuration system for parameterization
4. Add appropriate distributed processing support
5. Provide both CLI and programmatic interfaces
6. Include comprehensive documentation and examples

Sources: [wan/__init__.py:1-6]()

---

