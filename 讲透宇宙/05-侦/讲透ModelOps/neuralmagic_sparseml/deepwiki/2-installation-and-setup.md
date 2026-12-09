<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 2 Installation and Setup · fetched 2026-11-28 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.MAINTAINERS](.MAINTAINERS)
- [LICENSE-ULTRALYTICS](LICENSE-ULTRALYTICS)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/code.md](docs/source/code.md)
- [docs/source/installation.md](docs/source/installation.md)
- [docs/source/onnx_export.md](docs/source/onnx_export.md)
- [examples/llama7b_quantize_sparse_cnn.py](examples/llama7b_quantize_sparse_cnn.py)
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml](examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml)
- [examples/llama7b_sparse_quantized/README.md](examples/llama7b_sparse_quantized/README.md)
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py](examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py)
- [examples/llama7b_w4a16_quantization.ipynb](examples/llama7b_w4a16_quantization.ipynb)
- [examples/llama7b_w4a16_quantization.py](examples/llama7b_w4a16_quantization.py)
- [examples/llama7b_w8a8_quantization.py](examples/llama7b_w8a8_quantization.py)
- [setup.py](setup.py)
- [src/sparseml/pytorch/base.py](src/sparseml/pytorch/base.py)
- [src/sparseml/transformers/compression/quantization_format.py](src/sparseml/transformers/compression/quantization_format.py)

</details>



This document covers the installation methods, package variants, dependency management, and setup procedures for SparseML. It provides guidance for getting SparseML running in different environments and with various ML framework integrations.

For information about core concepts and architecture after installation, see [Core Concepts](#3). For specific framework integration details, see [Framework Integrations](#5).

## System Requirements

SparseML supports Python 3.8-3.11 and is tested primarily on Linux/Debian systems. The framework requires several core dependencies and optional framework-specific packages depending on your use case.

**Python Version Support**: `>=3.8.0,<3.12` as defined in [setup.py:338]()

**Supported ML Frameworks**:
- PyTorch: `>=1.7.0`
- Transformers: `<4.41`
- TensorFlow V1: `>=1.8.0,<2.0.0` (legacy support)
- Keras: `>=2.2.0` (through TensorFlow 2.2)

Sources: [setup.py:72-148](), [docs/source/installation.md:19-36]()

## Installation Methods

### Basic Installation

The simplest installation method provides core SparseML functionality:

```bash
pip install sparseml
```

This installs the core dependencies defined in [setup.py:46-65]() and [setup.py:66](), including:
- `pyyaml>=5.0.0` for recipe management
- `numpy>=1.17.0,<2.0` for numerical operations
- `onnx>=1.5.0,<1.15.0` for model export
- `pydantic>=2.0.0,<2.8.0` for configuration validation

### Framework-Specific Installation

#### PyTorch Integration

For PyTorch-based sparsification:

```bash
pip install sparseml[torch]
```

For computer vision workflows with additional dependencies:

```bash
pip install sparseml[torchvision]
```

For complete PyTorch ecosystem support:

```bash
pip install sparseml[torch_all]
```

#### Transformers and LLM Support

For Hugging Face Transformers integration:

```bash
pip install sparseml[transformers]
```

For LLM-specific functionality with additional tokenization support:

```bash
pip install sparseml[llm]
```

#### Legacy Framework Support

For TensorFlow V1 (legacy):

```bash
pip install sparseml[tf_v1]
```

For Keras support:

```bash
pip install sparseml[tf_keras]
```

Sources: [setup.py:165-185](), [docs/source/installation.md:38-67]()

## Package Variants and Versioning

### Release Variants

SparseML is distributed in three package variants based on the release type:

```mermaid
graph TD
    A[Release Type Detection] --> B{is_release?}
    B -->|true| C["sparseml"]
    B -->|false| D{is_dev?}
    D -->|true| E["sparseml-dev"]
    D -->|false| F["sparseml-nightly"]
    
    G[Version Detection] --> H["get_release_and_version()"]
    H --> I["version.py loading"]
    I --> J["Neural Magic deps versioning"]
```

Package Variant Selection Logic
Sources: [setup.py:25-45]()

The package name is determined by the release detection logic in [setup.py:39-44]():
- **Release**: `sparseml` - stable production releases
- **Development**: `sparseml-dev` - development builds 
- **Nightly**: `sparseml-nightly` - automated nightly builds

### Neural Magic Ecosystem Dependencies

SparseML integrates with other Neural Magic tools through versioned dependencies:

| Component | Release | Development/Nightly |
|-----------|---------|-------------------|
| SparseZoo | `sparsezoo>=1.7.0` | `sparsezoo-nightly>=1.7.0` |
| DeepSparse | `deepsparse>=1.7.0` | `deepsparse-nightly>=1.7.0` |
| YOLOv5 | `nm-yolov5<={version}` | `nm-yolov5-nightly<={version}` |

Sources: [setup.py:66-100]()

## CLI Entry Points and Module Mapping

SparseML provides extensive command-line interfaces that map to specific Python modules:

```mermaid
graph TB
    subgraph "Export Commands"
        A["sparseml.export"] --> A1["sparseml.export.export:main"]
        B["sparseml.transformers.export_onnx"] --> B1["sparseml.transformers.export:main"]
    end
    
    subgraph "Training Commands"
        C["sparseml.transformers.text_generation.train"] --> C1["sparseml.transformers.finetune.text_generation:train"]
        D["sparseml.image_classification.train"] --> D1["sparseml.pytorch.torchvision.train:cli"]
        E["sparseml.ultralytics.train"] --> E1["sparseml.yolov8.train:main"]
    end
    
    subgraph "Specialized Commands"
        F["sparseml.transformers.text_generation.oneshot"] --> F1["sparseml.transformers.finetune.text_generation:oneshot"]
        G["sparseml.evaluate"] --> G1["sparseml.evaluation.cli:main"]
        H["sparseml.framework"] --> H1["sparseml.framework.info:_main"]
    end
```

CLI Commands to Python Module Mapping
Sources: [setup.py:188-307]()

The entry points are systematically generated in [setup.py:188-307](), creating commands for:
- **Export functionality**: ONNX export across different frameworks
- **Training workflows**: Framework-specific training commands
- **Text generation**: Comprehensive LLM fine-tuning pipeline
- **Evaluation tools**: Model assessment and benchmarking

## Dependency Groups and Framework Detection

### Extra Dependencies Structure

```mermaid
graph LR
    subgraph "Core Framework Support"
        A["torch"] --> A1["torch>=1.7.0, gputils"]
        B["transformers"] --> B1["torch + transformers<4.41 + datasets + accelerate"]
        C["ultralytics"] --> C1["ultralytics==8.0.124 + torch"]
    end
    
    subgraph "Specialized Extensions"
        D["deepsparse"] --> D1["deepsparse>=1.7.0"]
        E["onnxruntime"] --> E1["onnxruntime>=1.0.0"]
        F["notebook"] --> F1["jupyter + ipywidgets"]
    end
    
    subgraph "Development Tools"
        G["dev"] --> G1["black + flake8 + pytest + wheel"]
        H["docs"] --> H1["sphinx + m2r2 + myst-parser"]
    end
```

Dependency Groups and Their Components
Sources: [setup.py:70-185]()

### Framework Version Validation

SparseML includes runtime validation for framework versions through the base modules:

```python
# Example from PyTorch base module
def check_torch_install(
    min_version: Optional[str] = _TORCH_MIN_VERSION,
    max_version: Optional[str] = None,
    raise_on_error: bool = True,
) -> bool
```

The validation functions in [src/sparseml/pytorch/base.py:53-83]() ensure compatibility and provide clear error messages when version requirements are not met.

Sources: [src/sparseml/pytorch/base.py:21-84]()

## Development Setup

### Development Environment Installation

For contributors and developers working on SparseML itself:

```bash
pip install sparseml[dev]
```

This includes development dependencies defined in [setup.py:115-128]():
- Code formatting: `black==22.12.0`, `isort==5.8.0`
- Linting: `flake8==3.9.2`
- Testing: `pytest>=6.0.0`, `pytest-mock>=3.6.0`
- Build tools: `wheel>=0.36.2`

### Build and Quality Assurance

The development workflow uses make targets defined in [Makefile:59-105]():

```bash
# Code quality checks
make quality

# Code formatting
make style

# Run tests
make test

# Build wheel
make build
```

### Testing Configuration

The test system supports selective framework testing through the `TARGETS` variable:

```bash
# Test specific components
make test TARGETS="pytorch,transformers"

# Run integration tests
make testinteg
```

Sources: [Makefile:11-85]()

## Installation Verification

### Basic Verification

After installation, verify SparseML is working correctly:

```python
import sparseml
print(sparseml.__version__)

# Test framework detection
from sparseml.pytorch.base import check_torch_install
check_torch_install()  # Raises ImportError if PyTorch not properly installed
```

### CLI Command Verification

Test that CLI commands are properly installed:

```bash
# Check export functionality
sparseml.export --help

# Check framework information
sparseml.framework

# Check sparsification tools
sparseml.sparsification
```

### Framework-Specific Verification

For PyTorch integration:

```python
from sparseml.pytorch.base import check_torch_install, check_torchvision_install
check_torch_install(min_version="1.7.0")
check_torchvision_install()
```

Sources: [src/sparseml/pytorch/base.py:53-117]()

## End-of-Life Notice

**Important**: As noted in [README.md:24-36](), SparseML has reached end-of-life as of June 2025 following Neural Magic's acquisition by Red Hat. While the installation procedures documented here remain functional, the project no longer receives updates or support.

Users are encouraged to migrate to vLLM-based solutions for production workloads.

Sources: [README.md:24-36](), [NOTICE:1-2]()

---

