<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 9 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .readthedocs.yaml
- docs/Makefile
- hy3dgen/texgen/differentiable_renderer/__init__.py

</details>



This page provides information for contributors and developers working on the Hunyuan3D 2.0 codebase. It covers development environment setup, code organization, documentation system, and licensing considerations.

For information about building and contributing to documentation specifically, see [Documentation](#9.1). For licensing details and usage terms, see [Licensing and Legal](#9.2).

## Development Environment

The Hunyuan3D 2.0 project uses a standard Python development environment with specific tooling for documentation generation and code organization.

### Documentation Build System

The project uses **Sphinx** for documentation generation with **Read the Docs** integration for automated builds and hosting.

**Documentation Build Pipeline**

```mermaid
flowchart TD
    SOURCE["docs/source/"]
    CONFIG["docs/source/conf.py"]
    REQUIREMENTS["docs/requirements.txt"]
    READTHEDOCS[".readthedocs.yaml"]
    MAKEFILE["docs/Makefile"]
    
    READTHEDOCS --> UBUNTU["ubuntu-24.04"]
    READTHEDOCS --> PYTHON["Python 3.13"]
    READTHEDOCS --> CONFIG
    READTHEDOCS --> REQUIREMENTS
    
    SOURCE --> SPHINX["sphinx-build"]
    CONFIG --> SPHINX
    MAKEFILE --> SPHINX
    
    SPHINX --> HTML["HTML Documentation"]
    SPHINX --> BUILDDIR["docs/build/"]
    
    PYTHON --> REQUIREMENTS
    REQUIREMENTS --> PACKAGES["Documentation Dependencies"]
    PACKAGES --> SPHINX
```

Sources: [.readthedocs.yaml:1-23](), [docs/Makefile:1-21]()

The documentation system is configured through several key files:

| File | Purpose | Key Configuration |
|------|---------|------------------|
| `.readthedocs.yaml` | Read the Docs build configuration | Ubuntu 24.04, Python 3.13 |
| `docs/source/conf.py` | Sphinx configuration | Documentation generation settings |
| `docs/requirements.txt` | Documentation dependencies | Python packages for docs |
| `docs/Makefile` | Build automation | Standard Sphinx makefile |

### Build Commands

The documentation can be built locally using standard Sphinx commands:

```bash
# Build HTML documentation
make html

# Clean build directory  
make clean

# View all available targets
make help
```

Sources: [docs/Makefile:12-20]()

## Code Organization

The Hunyuan3D 2.0 codebase follows a modular architecture with clear separation of concerns across different functional areas.

**Core Module Structure**

```mermaid
graph TB
    ROOT["hunyuan3d-2/"]
    
    subgraph "Core Generation"
        HY3DGEN["hy3dgen/"]
        SHAPEGEN["hy3dgen/shapegen/"]
        TEXGEN["hy3dgen/texgen/"]
        DIFFRENDERER["hy3dgen/texgen/differentiable_renderer/"]
    end
    
    subgraph "User Interfaces"
        GRADIO["gradio_app.py"]
        API["api_server.py"] 
        BLENDER["blender_addon.py"]
        EXAMPLES["examples/"]
    end
    
    subgraph "Infrastructure"
        DOCS["docs/"]
        CONFIG["Configuration Files"]
        UTILS["Utility Scripts"]
    end
    
    ROOT --> HY3DGEN
    HY3DGEN --> SHAPEGEN
    HY3DGEN --> TEXGEN
    TEXGEN --> DIFFRENDERER
    
    ROOT --> GRADIO
    ROOT --> API
    ROOT --> BLENDER
    ROOT --> EXAMPLES
    
    ROOT --> DOCS
    ROOT --> CONFIG
    ROOT --> UTILS
```

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13]()

### Module Responsibilities

| Module Path | Primary Responsibility | Key Components |
|-------------|----------------------|----------------|
| `hy3dgen/shapegen/` | 3D shape generation pipeline | DiT models, VAE, flow matching |
| `hy3dgen/texgen/` | Texture synthesis pipeline | Paint models, UNet2p5D |
| `hy3dgen/texgen/differentiable_renderer/` | Custom rendering engine | Rasterization, mesh rendering |
| `examples/` | Usage demonstrations | Sample scripts, tutorials |
| `docs/` | Documentation source | Sphinx documentation |

## Licensing Framework

The project uses a **dual licensing** approach with specific considerations for different components.

**Licensing Structure**

```mermaid
flowchart TD
    PROJECT["Hunyuan3D 2.0"]
    
    subgraph "Core License"
        TENCENT["TENCENT HUNYUAN NON-COMMERCIAL LICENSE"]
        CORE_COMP["Core Hunyuan Components"]
    end
    
    subgraph "Third Party"
        THIRD_PARTY["Third-party Components"]
        ORIG_LICENSE["Original Component Licenses"]
        COMPLIANCE["License Compliance Required"]
    end
    
    PROJECT --> TENCENT
    PROJECT --> THIRD_PARTY
    
    TENCENT --> CORE_COMP
    THIRD_PARTY --> ORIG_LICENSE
    ORIG_LICENSE --> COMPLIANCE
    
    CORE_COMP --> MODELS["Model Weights"]
    CORE_COMP --> ALGORITHMS["Software Algorithms"] 
    CORE_COMP --> CODE["Training/Inference Code"]
```

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13]()

### License Requirements

The licensing framework imposes specific requirements on developers and users:

1. **Core Components**: Subject to TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT
2. **Third-party Components**: Must comply with original component licenses  
3. **Usage Compliance**: Must adhere to all relevant laws and regulations
4. **Distribution**: No additional limitations beyond component licenses

### Covered Components

The Tencent Hunyuan license specifically covers:
- Large language models
- Software and algorithms  
- Trained model weights and parameters
- Optimizer states
- Machine-learning model code
- Inference-enabling code
- Training-enabling code
- Fine-tuning enabling code

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:9-13]()

## Development Workflow

### Documentation Development

1. **Local Development**: Use `docs/Makefile` for local documentation builds
2. **Configuration**: Modify `docs/source/conf.py` for Sphinx settings
3. **Dependencies**: Update `docs/requirements.txt` for new documentation packages
4. **Deployment**: Automatic builds triggered via `.readthedocs.yaml` configuration

### Code Contribution Guidelines

- Follow the modular architecture established in `hy3dgen/` 
- Ensure proper licensing headers in new files
- Maintain separation between core generation (`shapegen/`, `texgen/`) and interfaces
- Document new components in the appropriate documentation sections

### Build Environment Requirements

- **Operating System**: Ubuntu 24.04 (for documentation builds)
- **Python Version**: 3.13
- **Build Tools**: Sphinx, Make
- **Documentation**: Read the Docs integration

Sources: [.readthedocs.yaml:8-11]()

---

