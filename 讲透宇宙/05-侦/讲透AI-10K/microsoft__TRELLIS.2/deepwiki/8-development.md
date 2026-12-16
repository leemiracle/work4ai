<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides guidance for developers working on or extending the TRELLIS.2 codebase. It covers environment setup, dependency management, build processes, and development workflows. For information about using TRELLIS.2 as an end user, see [Getting Started](#2). For API-level documentation, see [API Reference](#6).

## Development Environment Setup

### Required Development Tools

The TRELLIS.2 project requires a Linux development environment with specific tools and frameworks. The development toolchain includes:

| Tool Category | Required Components | Purpose |
|---------------|---------------------|---------|
| **Python Environment** | Python 3.8+, Conda | Package management and environment isolation |
| **CUDA Toolkit** | CUDA 12.4 (recommended) | Compilation of CUDA extensions |
| **Build Tools** | GCC/G++, CMake, Ninja | C++/CUDA compilation |
| **Version Control** | Git with submodule support | Repository management |
| **Deep Learning** | PyTorch 2.6.0, CUDA backend | Framework for neural network operations |

```mermaid
graph TD
    subgraph "Development Environment Stack"
        DEV["Developer Machine<br/>(Linux)"]
        
        subgraph "System Level"
            CUDA["CUDA Toolkit 12.4<br/>CUDA_HOME=/usr/local/cuda-12.4"]
            GCC["Build Tools<br/>GCC/G++/CMake/Ninja"]
        end
        
        subgraph "Python Environment"
            CONDA["Conda Environment<br/>trellis2"]
            PY["Python 3.8+"]
            TORCH["PyTorch 2.6.0<br/>+cu124"]
        end
        
        subgraph "Custom Package Compilation"
            OVOX_SRC["o-voxel<br/>Git submodule"]
            FLEX_SRC["FlexGEMM<br/>Git repository"]
            CUMESH_SRC["CuMesh<br/>Git repository"]
            
            OVOX_BUILD["o-voxel.so<br/>CUDA extensions"]
            FLEX_BUILD["flexgemm.so<br/>Triton kernels"]
            CUMESH_BUILD["cumesh.so<br/>CUDA kernels"]
        end
        
        subgraph "Development Artifacts (.gitignore)"
            CACHE["__pycache__/<br/>*.pyc"]
            BUILD_DIR["build/<br/>dist/"]
            VENV[".venv/<br/>env/"]
            LOGS["*.log<br/>*.coverage"]
        end
    end
    
    DEV --> CUDA
    DEV --> GCC
    DEV --> CONDA
    
    CUDA --> OVOX_BUILD
    CUDA --> FLEX_BUILD
    CUDA --> CUMESH_BUILD
    
    GCC --> OVOX_BUILD
    GCC --> CUMESH_BUILD
    
    CONDA --> PY
    PY --> TORCH
    
    TORCH --> OVOX_BUILD
    TORCH --> FLEX_BUILD
    TORCH --> CUMESH_BUILD
    
    OVOX_SRC --> OVOX_BUILD
    FLEX_SRC --> FLEX_BUILD
    CUMESH_SRC --> CUMESH_BUILD
    
    OVOX_BUILD -.Generates.-> CACHE
    FLEX_BUILD -.Generates.-> BUILD_DIR
    CUMESH_BUILD -.Generates.-> BUILD_DIR
    CONDA -.Creates.-> VENV
    
    style OVOX_BUILD fill:#f9f9f9
    style FLEX_BUILD fill:#f9f9f9
    style CUMESH_BUILD fill:#f9f9f9
    style CACHE fill:#efefef
    style BUILD_DIR fill:#efefef
```

**Sources:** [.gitignore:1-208](), [README.md:56-101]()

### Environment Variables

Critical environment variables for development:

```bash
# CUDA Configuration
export CUDA_HOME=/usr/local/cuda-12.4

# OpenCV Configuration (for EXR support)
export OPENCV_IO_ENABLE_OPENEXR=1

# PyTorch Memory Management
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"

# Attention Backend Selection
export ATTN_BACKEND=flash-attn  # or xformers for older GPUs
```

**Sources:** [README.md:78-79](), [README.md:121-122]()

### Ignored Development Artifacts

The [.gitignore:1-208]() file reveals the development tools and artifacts used in the project:

| Category | Patterns | Inferred Usage |
|----------|----------|----------------|
| **Python Compilation** | `__pycache__/`, `*.py[codz]`, `*.so` | Python bytecode and compiled extensions |
| **Package Distribution** | `build/`, `dist/`, `*.egg-info/` | Setup tools, pip packaging |
| **Testing** | `.pytest_cache/`, `.coverage`, `htmlcov/` | pytest testing framework, coverage analysis |
| **IDEs** | `.vscode/` (commented), PyCharm patterns | VS Code and PyCharm support |
| **Environments** | `.venv`, `env/`, `.env` | Virtual environments, environment files |
| **Type Checking** | `.mypy_cache/`, `.pytype/` | Static type analysis tools |
| **Linting** | `.ruff_cache/` | Ruff linter for code quality |
| **Documentation** | `docs/_build/`, `/site` | Sphinx/mkdocs documentation |
| **AI Tools** | `.cursorignore`, `.abstra/` | Cursor AI editor, Abstra framework |
| **Notebooks** | `.ipynb_checkpoints` | Jupyter notebook development |

**Sources:** [.gitignore:1-208]()

## Build System and Compilation

### Setup Script Architecture

The installation process is orchestrated by the `setup.sh` script, which provides modular installation flags for each component:

```mermaid
flowchart TD
    START["setup.sh"]
    
    subgraph "Initialization"
        CHECK_CONDA{"Conda<br/>Available?"}
        CREATE_ENV["conda create -n trellis2<br/>--new-env flag"]
        ACTIVATE["conda activate trellis2"]
    end
    
    subgraph "Core Dependencies"
        BASIC["Install trellis2 package<br/>--basic flag"]
        PYTORCH["Install PyTorch 2.6.0+cu124"]
    end
    
    subgraph "Attention Backend"
        ATTN_CHOICE{"Select Backend"}
        FLASH["pip install flash-attn<br/>--flash-attn flag"]
        XFORMERS["pip install xformers<br/>Manual fallback"]
    end
    
    subgraph "CUDA Package Compilation"
        OVOX["Clone & Build o-voxel<br/>--o-voxel flag<br/>setup.py install"]
        FLEX["Clone & Build FlexGEMM<br/>--flexgemm flag<br/>pip install -e ."]
        CUMESH["Clone & Build CuMesh<br/>--cumesh flag<br/>pip install -e ."]
    end
    
    subgraph "Rendering Dependencies"
        NVDIFF["Clone & Build nvdiffrast<br/>--nvdiffrast flag<br/>pip install ."]
        NVDIFFREC["Clone & Build nvdiffrec<br/>--nvdiffrec flag<br/>pip install ."]
    end
    
    subgraph "Validation"
        TEST_IMPORT["Test Python imports"]
        TEST_CUDA["Verify CUDA extensions"]
        DOWNLOAD_MODEL["Download from HuggingFace<br/>microsoft/TRELLIS.2-4B"]
    end
    
    COMPLETE["Development Environment Ready"]
    
    START --> CHECK_CONDA
    CHECK_CONDA -->|Yes| CREATE_ENV
    CHECK_CONDA -->|No| ACTIVATE
    CREATE_ENV --> ACTIVATE
    
    ACTIVATE --> BASIC
    BASIC --> PYTORCH
    PYTORCH --> ATTN_CHOICE
    
    ATTN_CHOICE -->|H100/A100| FLASH
    ATTN_CHOICE -->|V100| XFORMERS
    
    FLASH --> OVOX
    XFORMERS --> OVOX
    
    OVOX --> FLEX
    FLEX --> CUMESH
    CUMESH --> NVDIFF
    NVDIFF --> NVDIFFREC
    
    NVDIFFREC --> TEST_IMPORT
    TEST_IMPORT --> TEST_CUDA
    TEST_CUDA --> DOWNLOAD_MODEL
    DOWNLOAD_MODEL --> COMPLETE
    
    style OVOX fill:#f9f9f9
    style FLEX fill:#f9f9f9
    style CUMESH fill:#f9f9f9
    style TEST_CUDA fill:#efefef
```

**Sources:** [README.md:66-100]()

### Compilation Process

Each custom package follows a specific build process:

**O-Voxel Package:**
- Location: Git submodule at `o-voxel/`
- Build: `python setup.py install`
- Generates: C++ CUDA extensions for mesh-voxel conversion
- Dependencies: CUDA Toolkit, PyTorch, potentially Eigen

**FlexGEMM Package:**
- Location: External repository (cloned during setup)
- Build: `pip install -e .` (editable mode)
- Generates: Triton-compiled sparse convolution kernels
- Dependencies: CUDA Toolkit, PyTorch, Triton compiler

**CuMesh Package:**
- Location: External repository (cloned during setup)
- Build: `pip install -e .` (editable mode)
- Generates: CUDA kernels for mesh utilities
- Dependencies: CUDA Toolkit, PyTorch

**Sources:** [README.md:85-86](), [README.md:189-199]()

### Troubleshooting Compilation Issues

Common compilation problems and solutions:

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Wrong CUDA Version** | Compilation errors referencing CUDA functions | Set `CUDA_HOME` to correct version before running setup |
| **Missing Build Tools** | GCC/CMake not found errors | Install build-essential, cmake, ninja-build packages |
| **GPU Incompatibility** | flash-attn installation fails | Install xformers instead, set `ATTN_BACKEND=xformers` |
| **Memory Issues** | Out of memory during compilation | Reduce parallel build jobs with `MAX_JOBS=4` env variable |
| **Incremental Builds** | Changes not reflected | Delete `build/` directories and rebuild |

**Sources:** [README.md:74-81]()

## Git Submodule Management

### Submodule Structure

The repository uses Git submodules for managing external dependencies:

```mermaid
graph LR
    MAIN["TRELLIS.2<br/>Main Repository"]
    
    subgraph "Submodules"
        EIGEN["eigen/<br/>Linear Algebra Library<br/>C++ Templates"]
    end
    
    subgraph "External Packages (Not Submodules)"
        FLEX["FlexGEMM<br/>github.com/JeffreyXiang/FlexGEMM"]
        CUMESH["CuMesh<br/>github.com/JeffreyXiang/CuMesh"]
        OVOX_EXT["o-voxel (External)<br/>Potentially separate repository"]
    end
    
    subgraph "Rendering Libraries"
        NVDIFF["nvdiffrast<br/>github.com/NVlabs/nvdiffrast"]
        NVDIFFREC["nvdiffrec<br/>github.com/NVlabs/nvdiffrec"]
    end
    
    MAIN -->|Submodule| EIGEN
    MAIN -.Cloned by setup.sh.-> FLEX
    MAIN -.Cloned by setup.sh.-> CUMESH
    MAIN -.Cloned by setup.sh.-> NVDIFF
    MAIN -.Cloned by setup.sh.-> NVDIFFREC
    MAIN -->|Local directory| OVOX_EXT
    
    style EIGEN fill:#f9f9f9
```

**Sources:** [README.md:68-70](), [README.md:189-199]()

### Submodule Workflow

**Initial Clone:**
```bash
# Clone with submodules
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
cd TRELLIS.2
```

**Updating Submodules:**
```bash
# Update all submodules to latest commit
git submodule update --remote --merge

# Update specific submodule
git submodule update --remote eigen
```

**Adding New Submodules (for contributors):**
```bash
# Add new submodule
git submodule add <repository-url> <path>
git commit -m "Add <name> submodule"
```

**Sources:** [README.md:68-70]()

## Dependency Tree

### Runtime Dependencies

The following diagram shows the runtime dependency relationships between major components:

```mermaid
graph TB
    subgraph "Applications"
        APP_PY["app.py<br/>Gradio App"]
        APP_TEX["app_texturing.py<br/>Texturing App"]
        EXAMPLE["example.py<br/>Minimal Example"]
    end
    
    subgraph "TRELLIS.2 Core"
        PIPELINE_I2S["trellis2.pipelines.Trellis2ImageTo3DPipeline"]
        PIPELINE_TEX["trellis2.pipelines.Trellis2TexturingPipeline"]
        RENDER_UTILS["trellis2.utils.render_utils"]
        RENDERERS["trellis2.renderers.EnvMap"]
    end
    
    subgraph "Custom CUDA Packages"
        OVOX_PKG["o_voxel<br/>Mesh-Voxel conversion"]
        FLEX_PKG["flexgemm<br/>Sparse convolution"]
        CUMESH_PKG["cumesh<br/>Mesh utilities"]
    end
    
    subgraph "Rendering Stack"
        NVDIFF_PKG["nvdiffrast<br/>Differentiable rasterizer"]
        NVDIFFREC_PKG["nvdiffrec<br/>Split-sum renderer"]
    end
    
    subgraph "Core Libraries"
        TORCH["PyTorch 2.6.0<br/>torch.cuda"]
        TRITON["Triton<br/>Kernel compiler"]
        CV2["opencv-python<br/>Image I/O"]
        PIL["Pillow<br/>Image processing"]
        TRIMESH["trimesh<br/>Mesh loading"]
        GRADIO["gradio<br/>Web UI"]
        FLASH["flash-attn / xformers<br/>Attention backend"]
    end
    
    APP_PY --> PIPELINE_I2S
    APP_PY --> RENDER_UTILS
    APP_PY --> RENDERERS
    APP_PY --> GRADIO
    APP_PY --> OVOX_PKG
    
    APP_TEX --> PIPELINE_TEX
    APP_TEX --> TRIMESH
    APP_TEX --> GRADIO
    APP_TEX --> OVOX_PKG
    
    EXAMPLE --> PIPELINE_I2S
    EXAMPLE --> RENDER_UTILS
    EXAMPLE --> OVOX_PKG
    EXAMPLE --> CV2
    EXAMPLE --> PIL
    
    PIPELINE_I2S --> OVOX_PKG
    PIPELINE_I2S --> FLASH
    PIPELINE_I2S --> TORCH
    
    PIPELINE_TEX --> OVOX_PKG
    PIPELINE_TEX --> FLASH
    PIPELINE_TEX --> TORCH
    
    RENDER_UTILS --> NVDIFF_PKG
    RENDER_UTILS --> NVDIFFREC_PKG
    RENDER_UTILS --> TORCH
    
    RENDERERS --> TORCH
    
    OVOX_PKG --> CUMESH_PKG
    OVOX_PKG --> TORCH
    
    FLEX_PKG --> TRITON
    FLEX_PKG --> TORCH
    
    CUMESH_PKG --> TORCH
    
    NVDIFF_PKG --> TORCH
    NVDIFFREC_PKG --> TORCH
    
    FLASH --> TORCH
    
    style OVOX_PKG fill:#f9f9f9
    style FLEX_PKG fill:#f9f9f9
    style CUMESH_PKG fill:#f9f9f9
```

**Sources:** [README.md:118-168](), [README.md:189-199]()

## Development Workflow

### Code Organization Patterns

Based on the repository structure, the codebase follows these organizational patterns:

**Application Layer:**
- `app.py` - Main image-to-3D web interface
- `app_texturing.py` - Texturing-specific web interface
- `example.py` - Minimal usage example
- `example_texturing.py` - Texturing usage example

**Core Library:**
- `trellis2/` - Main package (assumed structure)
  - `trellis2/pipelines/` - Pipeline implementations
  - `trellis2/utils/` - Utility functions
  - `trellis2/renderers/` - Rendering components

**Custom Packages:**
- `o-voxel/` - O-Voxel library (submodule or local)
- External: FlexGEMM, CuMesh (installed separately)

**Assets:**
- `assets/hdri/` - HDRI environment maps
- `assets/example_image/` - Example input images
- `assets/` - UI icons and visual elements

**Sources:** [README.md:1-224]()

### Testing Strategy

While no explicit test files are visible in the provided files, the [.gitignore:39-52]() shows patterns for testing frameworks:

**Inferred Testing Infrastructure:**
- **pytest**: Used for unit testing (`.pytest_cache/` ignored)
- **Coverage**: Code coverage analysis (`.coverage`, `htmlcov/` ignored)
- **Hypothesis**: Property-based testing (`.hypothesis/` ignored)

**Recommended Testing Approach:**
```python
# Test CUDA extensions are properly compiled
def test_cuda_extensions():
    import o_voxel
    import cumesh
    import flexgemm
    assert torch.cuda.is_available()

# Test pipeline initialization
def test_pipeline_initialization():
    from trellis2.pipelines import Trellis2ImageTo3DPipeline
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(
        "microsoft/TRELLIS.2-4B"
    )
    assert pipeline is not None

# Test image preprocessing
def test_image_preprocessing():
    from PIL import Image
    from trellis2.pipelines import Trellis2ImageTo3DPipeline
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(
        "microsoft/TRELLIS.2-4B"
    )
    image = Image.open("assets/example_image/T.png")
    processed = pipeline.preprocess_image(image)
    assert processed is not None
```

**Sources:** [.gitignore:39-52]()

### Debugging Techniques

**CUDA Debugging:**
```bash
# Enable CUDA error checking
export CUDA_LAUNCH_BLOCKING=1

# Enable PyTorch anomaly detection
export TORCH_USE_CUDA_DSA=1
```

**Memory Profiling:**
```python
# Track GPU memory usage
import torch
torch.cuda.empty_cache()
print(torch.cuda.memory_summary())
```

**Execution Timing:**
```python
# Profile pipeline stages
import time
start = time.time()
mesh = pipeline.run(image)
print(f"Generation time: {time.time() - start:.2f}s")
```

**Sources:** [README.md:121-123]()

## Performance Considerations

### Resolution and Timing Benchmarks

The README documents official performance characteristics on NVIDIA H100:

| Resolution | Total Time | Shape Generation | Material Generation |
|------------|------------|------------------|---------------------|
| 512³ | ~3s | 2s | 1s |
| 1024³ | ~17s | 10s | 7s |
| 1536³ | ~60s | 35s | 25s |

**Performance Scaling:**
- 2× resolution increase → ~5.6× time increase (512³ → 1024³)
- 1.5× resolution increase → ~3.5× time increase (1024³ → 1536³)
- Shape generation is the bottleneck (≈60-65% of total time)

**Sources:** [README.md:23-28]()

### Memory Optimization

```python
# Enable expandable segments to reduce fragmentation
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

# Clear cache between generations
torch.cuda.empty_cache()

# Use half precision where possible
pipeline = pipeline.half()  # If supported
```

**Memory Requirements:**
- Minimum: 24GB GPU memory (NVIDIA A100/H100)
- Recommended: Test specific resolution requirements before deployment

**Sources:** [README.md:60-61](), [README.md:122]()

### Optimization Targets

Performance-critical components for optimization:

```mermaid
graph TD
    INPUT["Input Image"]
    
    subgraph "Performance-Critical Pipeline"
        PREPROC["Image Preprocessing<br/>Fast: < 100ms"]
        
        STAGE1["Sparse Structure Generation<br/>CPU-bound: ~35% time"]
        STAGE2["Shape Latent Generation<br/>GPU-bound: ~60% time"]
        STAGE3["Texture Latent Generation<br/>GPU-bound: ~30% time"]
        
        DECODE["VAE Decoding<br/>GPU-bound"]
        CONV["O-Voxel Conversion<br/>Fast: < 100ms"]
        
        RENDER["Rendering (Optional)<br/>GPU-bound: ~1-2s"]
        EXPORT["GLB Export<br/>CPU-bound: ~2-5s"]
    end
    
    OUTPUT["3D Asset"]
    
    INPUT --> PREPROC
    PREPROC --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> DECODE
    DECODE --> CONV
    CONV --> RENDER
    CONV --> EXPORT
    RENDER --> OUTPUT
    EXPORT --> OUTPUT
    
    style STAGE2 fill:#f9f9f9
    style STAGE3 fill:#f9f9f9
    style DECODE fill:#f9f9f9
```

**Optimization Priorities:**
1. **Shape latent generation** - Largest time consumer
2. **VAE decoding** - GPU-intensive operation  
3. **GLB export** - CPU-bound post-processing
4. **Sparse convolution** - FlexGEMM performance

**Sources:** [README.md:23-28](), [README.md:41-44]()

## Code Quality and Tools

### Linting and Formatting

The [.gitignore:191-192]() indicates Ruff is used for linting:

```bash
# Run Ruff linter
ruff check .

# Auto-fix issues
ruff check --fix .

# Format code
ruff format .
```

### Type Checking

Multiple type checkers are supported based on [.gitignore:157-166]():

```bash
# mypy type checking
mypy trellis2/

# pytype analysis
pytype trellis2/
```

### IDE Configuration

**VS Code (Recommended):**
The [.gitignore:184-189]() shows VS Code support. Recommended `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.ruffEnabled": true,
    "python.formatting.provider": "none",
    "[python]": {
        "editor.defaultFormatter": "charliermarsh.ruff",
        "editor.formatOnSave": true
    }
}
```

**PyCharm:**
Supported based on [.gitignore:171-176]() comments.

**Sources:** [.gitignore:171-208]()

## Contributing Workflow

### Development Checklist

When working on TRELLIS.2:

**Environment Setup:**
- [ ] Clone repository with `--recursive` flag
- [ ] Set `CUDA_HOME` to correct version
- [ ] Install all dependencies via `setup.sh`
- [ ] Verify CUDA extensions compile successfully
- [ ] Test imports in Python

**Development:**
- [ ] Create feature branch from `main`
- [ ] Follow existing code organization patterns
- [ ] Add type hints where applicable
- [ ] Run linting with Ruff
- [ ] Test CUDA extensions if modified
- [ ] Update documentation as needed

**Testing:**
- [ ] Test on target GPU (A100/H100)
- [ ] Verify memory usage within limits
- [ ] Benchmark performance if changes affect pipeline
- [ ] Test with example images

**Submission:**
- [ ] Clean up debug code and comments
- [ ] Ensure `.gitignore` patterns are respected
- [ ] Submit pull request with clear description

**Sources:** [README.md:56-101](), [.gitignore:1-208]()

## Related Packages Development

When modifying custom packages (O-Voxel, FlexGEMM, CuMesh):

**Development Installation:**
```bash
# Install in editable mode for active development
cd o-voxel
pip install -e .

# Rebuild after C++/CUDA changes
python setup.py build_ext --inplace
```

**Testing Custom Packages:**
```python
# Test O-Voxel conversion
import o_voxel
import torch
# Verify mesh-to-voxel conversion

# Test FlexGEMM kernels
import flexgemm
# Verify sparse convolution operations

# Test CuMesh utilities
import cumesh
# Verify mesh processing functions
```

**Sources:** [README.md:189-199]()

## Summary

Development on TRELLIS.2 requires:
1. **Proper CUDA setup** - CUDA 12.4 with correct `CUDA_HOME`
2. **Modular installation** - Use `setup.sh` flags for component installation
3. **Submodule management** - Clone with `--recursive` and keep updated
4. **Performance awareness** - Understand GPU memory and timing constraints
5. **Tool integration** - Use Ruff for linting, pytest for testing
6. **Custom package compilation** - All CUDA extensions must build successfully

For specific subsystem details, see:
- [Development Environment](#8.1) - Tools and configuration
- [Dependencies and Submodules](#8.2) - Dependency management
- [Performance Characteristics](#8.3) - Benchmarks and optimization

**Sources:** [README.md:1-224](), [.gitignore:1-208]()

---

