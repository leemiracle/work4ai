<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 7 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document provides essential information for developers working on or extending the H-Net codebase. It covers the package organization, dependency management, build system, and development environment setup.

For details on the package organization and module hierarchy, see [Project Structure](#7.1). For details on dependencies and the build system, see [Dependencies and Setup](#7.2).

## Package Organization

The H-Net codebase follows a modular structure with clear separation between core models, building blocks, and utilities. The package is organized to support both internal development and external usage through well-defined interfaces.

```mermaid
graph TD
    subgraph "hnet Package"
        INIT["hnet/__init__.py"]
        
        subgraph "models/"
            MODELS_INIT["models/__init__.py"]
            CONFIG_HNET["config_hnet.py"]
            HNET_PY["hnet.py"]
            MIXER_SEQ["mixer_seq.py"]
        end
        
        subgraph "modules/"
            MODULES_INIT["modules/__init__.py"]
            DC_PY["dc.py"]
            ISOTROPIC_PY["isotropic.py"]
            MHA_PY["mha.py"]
            MLP_PY["mlp.py"]
            BLOCK_PY["block.py"]
            ROTARY_PY["rotary.py"]
            UTILS_PY["utils.py"]
        end
    end
    
    subgraph "Root Level"
        PYPROJECT["pyproject.toml"]
        GENERATE["generate.py"]
        CONFIGS_DIR["configs/"]
        README["README.md"]
    end
    
    INIT --> MIXER_SEQ
    INIT --> MODULES_INIT
    MODELS_INIT --> CONFIG_HNET
    MODELS_INIT --> HNET_PY
    MODELS_INIT --> MIXER_SEQ
    
    PYPROJECT --> INIT
    GENERATE --> MIXER_SEQ
    CONFIGS_DIR --> CONFIG_HNET
```

**Package Structure Overview:**

| Package/Module | Purpose | Key Exports |
|----------------|---------|-------------|
| `hnet` | Main package entry point | `HNetForCausalLM`, all modules |
| `hnet.models` | Core model implementations | `HNet`, `HNetConfig`, `AttnConfig`, `SSMConfig` |
| `hnet.modules` | Building block components | Attention, MLP, blocks, utilities |
| `configs/` | Model configuration files | JSON configuration files for different variants |

For details, see [Project Structure](#7.1).

Sources: [pyproject.toml:27-30](), [hnet/models/__init__.py:1-7]()

## Dependencies and Build System

H-Net uses a modern Python packaging approach with `pyproject.toml` for configuration. The project has specific requirements for deep learning frameworks and optimization libraries.

```mermaid
graph TD
    subgraph "Core Dependencies"
        TORCH["torch>=2.5.1"]
        TRITON["triton>=3.2.0"]
    end
    
    subgraph "Specialized Components"
        MAMBA["mamba_ssm<br/>State Space Models"]
        FLASH_ATTN["flash_attn==2.8.0.post2<br/>Optimized Attention"]
        CAUSAL_CONV1D["causal_conv1d<br/>Causal Convolutions"]
    end
    
    subgraph "Utilities"
        EINOPS["einops<br/>Tensor Operations"]
        OPTREE["optree<br/>Tree Operations"]
        REGEX["regex<br/>Pattern Matching"]
        OMEGACONF["omegaconf<br/>Configuration"]
    end
    
    subgraph "Build Requirements"
        SETUPTOOLS["setuptools>=61.0.0"]
        WHEEL["wheel"]
        PACKAGING["packaging"]
        NINJA["ninja"]
    end
    
    TORCH --> MAMBA
    TORCH --> FLASH_ATTN
    TORCH --> CAUSAL_CONV1D
    TRITON --> FLASH_ATTN
```

**Key Dependencies:**

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Core ML | `torch` | >=2.5.1 | Deep learning framework |
| Optimization | `triton` | >=3.2.0 | GPU kernel optimization |
| State Space | `mamba_ssm` | git+specific commit | Mamba SSM implementation |
| Attention | `flash_attn` | 2.8.0.post2 | Memory-efficient attention |
| Convolution | `causal_conv1d` | git+specific commit | Causal convolutions |

For details, see [Dependencies and Setup](#7.2).

Sources: [pyproject.toml:13-23]()

## Project Configuration

The project uses `pyproject.toml` for comprehensive configuration, including metadata, dependencies, and build settings.

**Project Metadata:**
- **Name**: `hnet` [pyproject.toml:2-2]()
- **Version**: `0.0.1` [pyproject.toml:3-3]()
- **Python Requirements**: `>=3.9` [pyproject.toml:12-12]()
- **Authors**: Sukjun Hwang, Brandon Wang, Albert Gu [pyproject.toml:5-9]()
- **Repository**: https://github.com/goombalab/hnet [pyproject.toml:25-25]()

**Build System:**
- **Build Backend**: `setuptools.build_meta` [pyproject.toml:40-40]()
- **Package Discovery**: Includes `hnet*` packages, excludes `tests*` [pyproject.toml:27-30]()
- **Build Requirements**: setuptools, wheel, torch, packaging, ninja [pyproject.toml:33-39]()

Sources: [pyproject.toml:1-40]()

## Development Environment Setup

Setting up a development environment requires careful attention to dependency versions, particularly for the specialized deep learning components.

**Prerequisites:**
- Python 3.9 or higher [pyproject.toml:12-12]()
- CUDA-compatible GPU (required for `flash_attn` and `triton` kernels)
- Git (for dependency installation from specific commits)

**Installation Steps:**

1. **Clone the repository**
2. **Install in development mode** - Use `pip install -e .` to install the package in editable mode.
3. **Verify GPU dependencies** - Ensure CUDA toolkit compatibility with `torch` and `triton` versions.
4. **Test core functionality** - Run basic imports to verify installation of `mamba_ssm` and `flash_attn`.

**Development Dependencies:**

The project depends on specific commits from external repositories to ensure stability:
- `mamba_ssm` at commit `a6a1dae6efbf804c9944a0c2282b437deb4886d8` [pyproject.toml:16-16]()
- `causal_conv1d` at commit `e940ead2fd962c56854455017541384909ca669f` [pyproject.toml:18-18]()

For details, see [Dependencies and Setup](#7.2).

Sources: [pyproject.toml:12-23]()

## Extension Points

H-Net provides several well-defined extension points for developers looking to customize or extend the system:

```mermaid
graph TD
    subgraph "Configuration Extensions"
        HNET_CONFIG["HNetConfig"]
        ATTN_CONFIG["AttnConfig"] 
        SSM_CONFIG["SSMConfig"]
    end
    
    subgraph "Model Extensions"
        HNET_CORE["HNet"]
        MIXER_SEQ["HNetForCausalLM"]
        CUSTOM_MODELS["Custom Models"]
    end
    
    subgraph "Module Extensions"
        ROUTING["RoutingModule"]
        CHUNKING["ChunkLayer/DeChunkLayer"]
        ISOTROPIC["Isotropic"]
        CUSTOM_BLOCKS["Custom Blocks"]
    end
    
    subgraph "Component Extensions"
        MHA["CausalMHA"]
        MLP["SwiGLU"]
        BLOCK_FACTORY["create_block"]
        CUSTOM_COMPONENTS["Custom Components"]
    end
    
    HNET_CONFIG --> HNET_CORE
    ATTN_CONFIG --> MHA
    SSM_CONFIG --> ROUTING
    
    HNET_CORE --> MIXER_SEQ
    MIXER_SEQ --> CUSTOM_MODELS
    
    HNET_CORE --> ROUTING
    HNET_CORE --> CHUNKING
    HNET_CORE --> ISOTROPIC
    
    ISOTROPIC --> CUSTOM_BLOCKS
    BLOCK_FACTORY --> CUSTOM_COMPONENTS
    
    CUSTOM_MODELS --> CUSTOM_BLOCKS
    CUSTOM_BLOCKS --> CUSTOM_COMPONENTS
```

**Primary Extension Points:**

1. **Configuration System** - Extend `HNetConfig`, `AttnConfig`, or `SSMConfig` for new model variants.
2. **Model Architecture** - Subclass `HNet` or `HNetForCausalLM` for architectural modifications.
3. **Processing Modules** - Implement custom routing, chunking, or isotropic components.
4. **Building Blocks** - Create custom attention mechanisms, MLPs, or composite blocks using the `create_block` factory.
5. **Utilities** - Extend utility functions for specialized sequence processing or tokenization.

Sources: [hnet/models/__init__.py:1-7](), [hnet/modules/__init__.py:1-8]()

---

