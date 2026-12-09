# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.MAINTAINERS](.MAINTAINERS)
- [LICENSE-ULTRALYTICS](LICENSE-ULTRALYTICS)
- [MANIFEST.in](MANIFEST.in)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/code.md](docs/source/code.md)
- [docs/source/installation.md](docs/source/installation.md)
- [docs/source/onnx_export.md](docs/source/onnx_export.md)
- [setup.py](setup.py)
- [src/sparseml/pytorch/base.py](src/sparseml/pytorch/base.py)

</details>



This document provides a comprehensive overview of SparseML, its architecture, core concepts, and how the major subsystems work together to enable neural network optimization. 

SparseML is a machine learning optimization framework that applies sparsification techniques (pruning, quantization, distillation) to neural networks through a recipe-driven architecture. It supports multiple ML frameworks and provides unified APIs for training sparse models and exporting them for deployment, particularly targeting ONNX format and the DeepSparse inference engine.

For detailed information about installation procedures and dependency management, see [Installation and Setup](#2). For in-depth coverage of recipes and the modifier system, see [Recipes and Recipe Management](#3.1) and [Modifier System and Lifecycle](#3.2).

## Architecture Overview

SparseML's architecture centers around a recipe-driven approach where optimization algorithms are defined declaratively in YAML files and applied through a unified manager system across different ML frameworks.

### High-Level System Architecture

The following diagram illustrates SparseML's overall architecture and how the major subsystems interact:

```mermaid
graph TB
    subgraph "Recipe System"
        A["recipe.yaml"] --> B["Recipe"]
        B --> C["ScheduledModifierManager"]
    end
    
    subgraph "Framework Integrations"
        D["sparseml.pytorch"]
        E["sparseml.transformers"] 
        F["sparseml.keras"]
        G["sparseml.tensorflow_v1"]
        H["sparseml.yolov8"]
    end
    
    subgraph "CLI Entry Points"
        I["sparseml.export"]
        J["sparseml.transformers.train"]
        K["sparseml.image_classification.train"]
        L["sparseml.ultralytics.train"]
    end
    
    subgraph "Core Optimization Engine"
        M["Modifier Classes"]
        N["Pruning Algorithms"]
        O["Quantization Algorithms"]
        P["Distillation Algorithms"]
    end
    
    subgraph "Export Pipeline"
        Q["ModuleExporter"]
        R["ONNX Export"]
        S["DeepSparse Package"]
    end
    
    C --> M
    M --> N
    M --> O  
    M --> P
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    
    I --> Q
    J --> C
    K --> C
    L --> C
    
    D --> Q
    E --> Q
    H --> Q
    
    Q --> R
    R --> S
```

**Sources:** [setup.py:188-307](), [src/sparseml/pytorch/base.py:1-178]()

### Package Structure and Entry Points

SparseML's modular design is reflected in its package structure and CLI entry points:

```mermaid
graph LR
    subgraph "Package Structure"
        A["sparseml"] --> B["sparseml.pytorch"]
        A --> C["sparseml.transformers"]  
        A --> D["sparseml.keras"]
        A --> E["sparseml.tensorflow_v1"]
        A --> F["sparseml.yolov8"]
        A --> G["sparseml.export"]
    end
    
    subgraph "CLI Commands"
        H["sparseml.export=sparseml.export.export:main"]
        I["sparseml.transformers.text_generation.train"]
        J["sparseml.image_classification.train"] 
        K["sparseml.ultralytics.train=sparseml.yolov8.train:main"]
        L["sparseml.framework=sparseml.framework.info:_main"]
    end
    
    B --> J
    C --> I
    F --> K
    G --> H
```

**Sources:** [setup.py:188-307]()

## Core Workflow

The typical SparseML workflow follows a consistent pattern across all supported frameworks:

1. **Recipe Definition**: Optimization strategies are defined in YAML recipe files
2. **Model Integration**: The `ScheduledModifierManager` integrates with framework-specific training loops
3. **Sparsification**: Modifiers apply optimization techniques during training
4. **Export**: Optimized models are exported to ONNX format for deployment

### Recipe-Driven Optimization Process

```mermaid
flowchart TD
    A["Recipe YAML"] --> B["Recipe.from_yaml()"]
    B --> C["ScheduledModifierManager.from_yaml()"]
    
    D["Model + Optimizer"] --> E["manager.modify()"]
    C --> E
    
    E --> F["Modified Training Loop"]
    F --> G["Sparsified Model"]
    
    G --> H["manager.finalize()"]
    H --> I["ModuleExporter.export_onnx()"]
    I --> J["ONNX Model + DeepSparse Package"]
    
    subgraph "Framework Implementations"
        K["PyTorch Training"]
        L["Transformers Training"]
        M["Keras Training"]
    end
    
    F --> K
    F --> L
    F --> M
```

**Sources:** [docs/source/code.md:30-45](), [docs/source/code.md:61-81](), [docs/source/code.md:97-139]()

## Framework Integration Architecture

SparseML supports multiple ML frameworks through a unified interface while maintaining framework-specific optimizations:

### Framework Support Matrix

| Framework | Integration Package | Primary Use Cases | CLI Commands |
|-----------|-------------------|------------------|--------------|
| PyTorch | `sparseml.pytorch` | Image classification, custom models | `sparseml.image_classification.train` |
| Transformers | `sparseml.transformers` | NLP tasks, LLM fine-tuning | `sparseml.transformers.text_generation.train` |
| Keras | `sparseml.keras` | Legacy TensorFlow 2.x models | N/A |
| TensorFlow V1 | `sparseml.tensorflow_v1` | Legacy TensorFlow 1.x models | N/A |
| Ultralytics | `sparseml.yolov8` | Object detection (YOLO) | `sparseml.ultralytics.train` |

**Sources:** [setup.py:46-185](), [docs/source/installation.md:29-67]()

### Framework Detection and Loading

```mermaid
graph TD
    A["Framework Import Attempt"] --> B{"Framework Available?"}
    B -->|Yes| C["check_torch_install()"]
    B -->|No| D["Framework Error Object"]
    
    C --> E{"Version Compatible?"}
    E -->|Yes| F["Framework Loaded"]
    E -->|No| G["Version Error"]
    
    subgraph "Version Checking"
        H["check_version()"]
        I["require_torch()"]
        J["require_torchvision()"]
    end
    
    C --> H
    F --> I
    F --> J
```

**Sources:** [src/sparseml/pytorch/base.py:53-84](), [src/sparseml/pytorch/base.py:119-177]()

## Export and Deployment Pipeline

SparseML's export system is designed to prepare optimized models for deployment, with primary focus on ONNX format and DeepSparse compatibility:

### Export Architecture

```mermaid
graph TD
    subgraph "Framework Models"
        A["PyTorch Model"]
        B["Transformers Model"] 
        C["Keras Model"]
        D["TensorFlow V1 Graph"]
    end
    
    subgraph "Export Classes"
        E["ModuleExporter"]
        F["ModelExporter"] 
        G["GraphExporter"]
    end
    
    subgraph "ONNX Conversion"
        H["torch.onnx.export"]
        I["keras2onnx"]
        J["tf2onnx"]
    end
    
    subgraph "Deployment Package"
        K["model.onnx"]
        L["sample_inputs.json"]
        M["deployment/"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    
    E --> H
    F --> I  
    G --> J
    
    H --> K
    I --> K
    J --> K
    
    K --> L
    L --> M
```

**Sources:** [docs/source/onnx_export.md:21-36](), [docs/source/onnx_export.md:38-50](), [docs/source/onnx_export.md:52-81]()

## Package Distribution and Dependencies

SparseML uses a flexible package distribution system with optional dependencies for different frameworks:

### Dependency Management

```mermaid
graph TD
    A["sparseml"] --> B["Core Dependencies"]
    A --> C["Optional Framework Dependencies"]
    
    B --> D["pyyaml>=5.0.0"]
    B --> E["numpy>=1.17.0,<2.0"]
    B --> F["onnx>=1.5.0,<1.15.0"]
    B --> G["pydantic>=2.0.0,<2.8.0"]
    
    C --> H["sparseml[torch]"]
    C --> I["sparseml[transformers]"]
    C --> J["sparseml[tf_keras]"]
    C --> K["sparseml[ultralytics]"]
    
    H --> L["torch>=1.7.0"]
    I --> M["transformers<4.41"]
    J --> N["tensorflow~=2.2.0"]
    K --> O["ultralytics==8.0.124"]
```

**Sources:** [setup.py:46-185]()

The framework is designed with extensibility in mind, allowing for custom modifiers and framework integrations while maintaining a consistent API across all supported platforms. For specific implementation details of each framework integration, see [Framework Integrations](#5).

---

# Page: Installation and Setup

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/optim/manager.py](src/sparseml/keras/optim/manager.py)
- [src/sparseml/optim/helpers.py](src/sparseml/optim/helpers.py)
- [src/sparseml/optim/manager.py](src/sparseml/optim/manager.py)
- [src/sparseml/optim/modifier.py](src/sparseml/optim/modifier.py)
- [src/sparseml/pytorch/optim/manager.py](src/sparseml/pytorch/optim/manager.py)
- [src/sparseml/pytorch/optim/optimizer.py](src/sparseml/pytorch/optim/optimizer.py)
- [src/sparseml/sparsification/modifier_epoch.py](src/sparseml/sparsification/modifier_epoch.py)
- [src/sparseml/sparsification/modifier_params.py](src/sparseml/sparsification/modifier_params.py)
- [src/sparseml/tensorflow_v1/optim/manager.py](src/sparseml/tensorflow_v1/optim/manager.py)
- [src/sparseml/utils/helpers.py](src/sparseml/utils/helpers.py)
- [tests/sparseml/optim/test_helpers.py](tests/sparseml/optim/test_helpers.py)
- [tests/sparseml/optim/test_manager.py](tests/sparseml/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_manager.py](tests/sparseml/pytorch/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_modifier_optimizer.py](tests/sparseml/pytorch/optim/test_modifier_optimizer.py)
- [tests/sparseml/pytorch/optim/test_optimizer.py](tests/sparseml/pytorch/optim/test_optimizer.py)
- [tests/sparseml/utils/test_helpers.py](tests/sparseml/utils/test_helpers.py)

</details>



This document explains the fundamental building blocks of SparseML that enable neural network optimization through techniques like pruning, quantization, and distillation. Understanding these core concepts is essential for effectively using SparseML in your machine learning workflows. For installation instructions, see [Installation and Setup](#2).

## Architectural Overview

SparseML is built around a recipe-driven architecture where YAML configurations define optimization strategies that are applied through a manager-modifier system across multiple ML frameworks:

```mermaid
flowchart TD
    subgraph "Core SparseML Architecture"
        A["Recipe YAML"] -->|"load_recipe_yaml_str()"| B["evaluate_recipe_yaml_str_equations()"]
        B -->|"BaseModifier.load_framework_list()"| C["List[BaseModifier]"]
        C -->|passed to| D["ScheduledModifierManager"]
        D -->|"modify()"| E["RecipeManagerStepWrapper"]
        E -->|wraps| F["Optimizer.step()"]
        
        G["BaseManager"] -->|extends| D
        H["BaseModifier"] -->|extends| I["ScheduledModifier"]
        I -->|instances in| C
        
        J["Framework Adapters"] -->|"PyTorch"| K["pytorch.optim.ScheduledModifierManager"] 
        J -->|"Keras"| L["keras.optim.ScheduledModifierManager"]
        J -->|"TensorFlow"| M["tensorflow_v1.optim.ScheduledModifierManager"]
    end
```

Sources: [src/sparseml/optim/helpers.py:52-82](), [src/sparseml/optim/modifier.py:285-345](), [src/sparseml/pytorch/optim/manager.py:245-300](), [src/sparseml/optim/manager.py:39-95]().

The architecture consists of four key layers:

1. **Recipe System** - YAML parsing and variable evaluation via `load_recipe_yaml_str()` and `evaluate_recipe_yaml_str_equations()`
2. **Modifier System** - Optimization algorithms implemented as `BaseModifier` subclasses
3. **Manager System** - Coordination through `ScheduledModifierManager` and lifecycle management
4. **Framework Adapters** - Framework-specific implementations for PyTorch, Keras, and TensorFlow

Let's explore each of these concepts in detail.

## Recipe System

Recipes are YAML configurations that define optimization strategies through variable evaluation and modifier declarations. The recipe system handles parsing, variable substitution, and equation evaluation.

```mermaid
flowchart TD
    subgraph "Recipe Processing Pipeline"
        A["YAML Recipe File"] -->|"_load_yaml_str_from_file()"| B["Raw YAML String"]
        B -->|"update_recipe_variables()"| C["Variable Substitution"]
        C -->|"evaluate_recipe_yaml_str_equations()"| D["Expression Evaluation"]
        D -->|"BaseModifier.load_framework_list()"| E["Modifier Objects"]
        
        F["Recipe Variables"] -->|"parse_recipe_variables()"| G["Dict[str, Any]"]
        G -->|used by| C
        
        H["eval() expressions"] -->|"restricted_eval()"| I["Computed Values"]
        I -->|replace| H
        
        J["__ALL__ tokens"] -->|"validate_str_iterable()"| K["Parameter Lists"]
    end
```

Sources: [src/sparseml/optim/helpers.py:52-82](), [src/sparseml/optim/helpers.py:133-185](), [src/sparseml/optim/helpers.py:281-309](), [src/sparseml/utils/helpers.py:127-149]().

### Recipe Structure

A recipe typically contains:

1. **Global Variables** - Values that can be referenced throughout the recipe
2. **Modifiers List** - A collection of modifiers to be applied during training
3. **Metadata** - Optional information about the recipe such as framework version

Here's a simplified example of a recipe:

```yaml
# Global variables
num_epochs: 10.0
pruning_start_epoch: 2.0
final_sparsity: 0.8

# Modifier list
modifiers:
    - !EpochRangeModifier
        start_epoch: 0.0
        end_epoch: eval(num_epochs)
        
    - !GMPruningModifier
        start_epoch: eval(pruning_start_epoch)
        end_epoch: eval(num_epochs)
        init_sparsity: 0.05
        final_sparsity: eval(final_sparsity)
        params: __ALL_PRUNABLE__
```

### Recipe Loading and Processing

The recipe system processes YAML files through several stages:

| Function | Purpose | Location |
|----------|---------|----------|
| `load_recipe_yaml_str()` | Load and parse YAML from file path or zoo stub | [src/sparseml/optim/helpers.py:52-82]() |
| `parse_recipe_variables()` | Parse variable overrides from strings or dicts | [src/sparseml/optim/helpers.py:133-185]() |
| `update_recipe_variables()` | Substitute variables in recipe YAML | [src/sparseml/optim/helpers.py:246-278]() |
| `evaluate_recipe_yaml_str_equations()` | Evaluate `eval()` expressions | [src/sparseml/optim/helpers.py:281-309]() |

### Special Tokens and Expressions

Recipes support several special constructs:

- **Variables** - Define reusable values (e.g., `num_epochs: 10.0`)
- **Expressions** - Use `eval()` syntax for computed values (e.g., `eval(num_epochs * 0.8)`)
- **Parameter Tokens** - Special strings for targeting layers:
  - `__ALL__` - All parameters
  - `__ALL_PRUNABLE__` - All prunable parameters  
  - `__FROM_PARAM__` - Parameter-derived values

Sources: [src/sparseml/optim/helpers.py:449-474](), [src/sparseml/utils/helpers.py:80-85]().

## Modifier System

Modifiers implement optimization algorithms and are organized in a class hierarchy with base classes providing common functionality:

```mermaid
flowchart TD
    subgraph "Modifier Class Hierarchy"
        A["BaseObject"] -->|extends| B["BaseModifier"]
        B -->|extends| C["BaseScheduled"] 
        B -->|"sparsification_types"| D["SparsificationTypes"]
        C -->|"start_epoch, end_epoch"| E["Scheduling Logic"]
        
        F["Framework Modifiers"] -->|PyTorch| G["pytorch.sparsification.Modifier"]
        F -->|Keras| H["keras.optim.Modifier"] 
        F -->|TensorFlow| I["tensorflow_v1.optim.Modifier"]
        
        G -->|extends| C
        H -->|extends| C
        I -->|extends| C
        
        J["Modifier Properties"] -->|"@ModifierProp"| K["Serializable Properties"]
        K -->|"restrict_initialized"| L["State Protection"]
    end
```

Sources: [src/sparseml/optim/modifier.py:270-334](), [src/sparseml/optim/modifier.py:90-247](), [src/sparseml/optim/modifier.py:374-428]().

### Modifier Categories by Sparsification Type

Modifiers are categorized by the type of optimization they implement:

| Sparsification Type | Purpose | Base Classes | Properties |
|-------------------|---------|--------------|------------|
| **Pruning** | Create sparse models by removing weights | [src/sparseml/optim/manager.py:293-302]() | `pruning_modifiers` property |
| **Quantization** | Reduce weight precision | [src/sparseml/optim/manager.py:304-314]() | `quantization_modifiers` property |
| **Learning Rate** | Control training dynamics | [src/sparseml/optim/manager.py:281-290]() | `learning_rate_modifiers` property |
| **Distillation** | Transfer knowledge between models | [src/sparseml/optim/manager.py:316-326]() | `distillation_modifiers` property |
| **Structured** | Modify model architecture | [src/sparseml/optim/manager.py:328-339]() | `structured_modifiers` property |
| **General** | Control training process | [src/sparseml/sparsification/modifier_epoch.py:56-61]() | Base training control |

### Modifier Property System

Modifiers use the `@ModifierProp` decorator to define configurable properties with validation and serialization:

```python
@ModifierProp()
def start_epoch(self) -> float:
    return self._start_epoch

@start_epoch.setter  
def start_epoch(self, value: float):
    self._start_epoch = value
```

Sources: [src/sparseml/optim/modifier.py:90-247](), [src/sparseml/sparsification/modifier_params.py:85-106]().

### Modifier Lifecycle and Scheduling

Modifiers follow a structured lifecycle managed by the `ScheduledModifierManager`:

```mermaid
flowchart TD
    subgraph "Modifier Lifecycle Management"
        A["ScheduledModifierManager.initialize()"] -->|calls| B["modifier.initialize()"]
        B -->|"update_ready(epoch, steps_per_epoch)"| C["Ready Check"]
        C -->|True| D["modifier.scheduled_update()"]
        C -->|False| E["Skip Update"]
        D -->|"optimizer_pre_step()"| F["Pre-Step Hook"]
        F -->|"optimizer.step()"| G["Actual Step"]
        G -->|"optimizer_post_step()"| H["Post-Step Hook"]
        H -->|"loss_update()"| I["Loss Modification"]
        I -->|epoch complete| J["modifier.finalize()"]
    end
```

The manager coordinates modifier execution through key methods:

| Method | Purpose | Called When |
|--------|---------|-------------|
| `initialize()` | Setup modifier state | Manager initialization |
| `update_ready()` | Check if modifier should run | Each training step |
| `scheduled_update()` | Apply modifier logic | When ready returns True |
| `optimizer_pre_step()` | Pre-optimization hook | Before `optimizer.step()` |
| `optimizer_post_step()` | Post-optimization hook | After `optimizer.step()` |
| `loss_update()` | Modify loss values | Optional loss processing |
| `finalize()` | Cleanup and complete | End of training |

Sources: [src/sparseml/pytorch/optim/manager.py:564-674](), [src/sparseml/pytorch/optim/manager.py:443-562]().

## Manager System

The `ScheduledModifierManager` coordinates modifier execution and integrates with training frameworks through wrapper classes and lifecycle management:

```mermaid
flowchart TD
    subgraph "ScheduledModifierManager Integration"
        A["ScheduledModifierManager.from_yaml()"] -->|"load_recipe_yaml_str()"| B["Recipe Loading"]
        B -->|"Modifier.load_list()"| C["Modifier Creation"]
        C -->|"validate_metadata()"| D["Manager Instance"]
        
        D -->|"modify(model, optimizer)"| E["RecipeManagerStepWrapper"]
        E -->|"__getattr__, __setattr__"| F["Proxy Pattern"]
        E -->|"step(*args, **kwargs)"| G["Intercepted Step"]
        
        G -->|"manager.update()"| H["Modifier Updates"]
        G -->|"manager.optimizer_pre_step()"| I["Pre-Step Hooks"]
        G -->|"wrapped.step()"| J["Original Step"]
        G -->|"manager.optimizer_post_step()"| K["Post-Step Hooks"]
        
        L["BaseManager"] -->|"iter_modifiers()"| M["Modifier Iteration"]
        L -->|"state_dict(), load_state_dict()"| N["State Management"]
    end
```

Sources: [src/sparseml/pytorch/optim/manager.py:258-300](), [src/sparseml/pytorch/optim/manager.py:49-243](), [src/sparseml/optim/manager.py:395-406]().

### Manager Creation and Configuration

The `ScheduledModifierManager` supports multiple creation patterns:

```python
# From YAML recipe file
manager = ScheduledModifierManager.from_yaml("recipe.yaml")

# With variable overrides  
manager = ScheduledModifierManager.from_yaml(
    "recipe.yaml", 
    recipe_variables={"num_epochs": 10, "lr": 0.001}
)

# From modifier list directly
manager = ScheduledModifierManager(modifiers=[modifier1, modifier2])
```

### Training Integration via RecipeManagerStepWrapper

The `modify()` method returns a `RecipeManagerStepWrapper` that transparently wraps the optimizer:

| Wrapper Method | Purpose | Implementation |
|----------------|---------|----------------|
| `__getattr__()` | Proxy attribute access | [src/sparseml/pytorch/optim/manager.py:102-106]() |
| `__setattr__()` | Proxy attribute setting | [src/sparseml/pytorch/optim/manager.py:108-112]() |
| `step()` | Intercept optimization step | [src/sparseml/pytorch/optim/manager.py:164-173]() |
| `loss_update()` | Optional loss modification | [src/sparseml/pytorch/optim/manager.py:185-202]() |
| `emulated_step()` | Step without actual optimization | [src/sparseml/pytorch/optim/manager.py:175-183]() |

### State Management and Persistence

Managers provide state persistence for resuming training:

```python
# Save manager state
state = manager.state_dict()

# Load manager state  
manager.load_state_dict(state)
```

Sources: [src/sparseml/pytorch/optim/manager.py:311-376](), [src/sparseml/pytorch/optim/manager.py:491-543]().

## Framework Integration Patterns

SparseML integrates with different ML frameworks through specialized manager implementations that adapt to each framework's training patterns:

```mermaid
flowchart TD
    subgraph "Framework-Specific Integration"
        A["sparseml.pytorch.optim.ScheduledModifierManager"] -->|"RecipeManagerStepWrapper"| B["Optimizer Step Interception"]
        C["sparseml.keras.optim.ScheduledModifierManager"] -->|"Keras Callbacks"| D["Training Event Hooks"]
        E["sparseml.tensorflow_v1.optim.ScheduledModifierManager"] -->|"Graph Operations"| F["TensorFlow Session Ops"]
        
        G["BaseManager"] -->|extends| A
        G -->|extends| C  
        G -->|extends| E
        
        H["Common Interface"] -->|"from_yaml()"| I["Recipe Loading"]
        H -->|"modify()"| J["Framework Adaptation"]
        H -->|"finalize()"| K["Cleanup"]
    end
```

| Framework | Integration Method | Key Classes |
|-----------|-------------------|-------------|
| **PyTorch** | Optimizer wrapper | `RecipeManagerStepWrapper` [src/sparseml/pytorch/optim/manager.py:49-243]() |
| **Keras** | Callback system | Returns `keras.callbacks.Callback` [src/sparseml/keras/optim/manager.py:98-140]() |
| **TensorFlow v1** | Graph operations | `create_ops()` method [src/sparseml/tensorflow_v1/optim/manager.py:147-215]() |

### Complete Integration Example

Here's how the components work together in a PyTorch training loop:

```python
# 1. Recipe loading and manager creation
manager = ScheduledModifierManager.from_yaml("recipe.yaml")

# 2. Model and optimizer setup  
model = MyModel()
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

# 3. Manager integration
wrapper = manager.modify(model, optimizer, steps_per_epoch=100)

# 4. Training loop with automatic modifier application
for epoch in range(num_epochs):
    for batch in dataloader:
        wrapper.zero_grad()  # Proxied to original optimizer
        loss = model(batch)
        loss = wrapper.loss_update(loss)  # Optional modifier loss processing
        loss.backward()
        wrapper.step()  # Triggers modifier updates via RecipeManagerStepWrapper

# 5. Finalization
manager.finalize(model)
```

Sources: [src/sparseml/pytorch/optim/manager.py:491-543](), [src/sparseml/keras/optim/manager.py:98-140](), [src/sparseml/tensorflow_v1/optim/manager.py:147-215]().

### Code Integration Example

Here's how these concepts translate to code in a PyTorch training pipeline:

```python
# 1. Create your model and optimizer as usual
model = Model()
optimizer = Optimizer(model.parameters())
train_data = DataLoader(...)
steps_per_epoch = len(train_data)

# 2. Load a recipe via a manager
from sparseml.pytorch.optim import ScheduledModifierManager
manager = ScheduledModifierManager.from_yaml("recipe.yaml")

# 3. Modify the model and optimizer
optimizer = manager.modify(model, optimizer, steps_per_epoch)

# 4. Train as usual - the manager intercepts the step() calls
for epoch in range(num_epochs):
    for batch in train_data:
        # Regular training loop
        optimizer.zero_grad()
        outputs = model(inputs)
        loss = loss_fn(outputs, targets)
        loss = optimizer.loss_update(loss)  # Optional loss modification
        loss.backward()
        optimizer.step()  # Manager intercepts this call

# 5. Finalize the model
manager.finalize(model)
```

Sources: [README.md:155-172](). [src/sparseml/pytorch/optim/manager.py:482-543]().

## Advanced Manager Features

The manager system provides additional capabilities for complex training scenarios:

### Staged Recipe Support

Managers support multi-stage recipes where different optimization phases are applied sequentially:

```python
# Compose multiple recipes into stages
staged_manager = ScheduledModifierManager.compose_staged(
    base_recipe="pruning_recipe.yaml",
    additional_recipe="quantization_recipe.yaml"  
)
```

### Recipe Metadata and Reproducibility

Managers preserve metadata for reproducibility and tracking:

```python
manager = ScheduledModifierManager.from_yaml(
    "recipe.yaml",
    metadata={"experiment_id": "exp_001", "dataset": "imagenet"}
)

# Access framework metadata
framework_info = manager.metadata["framework_metadata"]
```

### Modifier Filtering and Querying

Managers provide properties to query specific modifier types:

```python
# Get modifiers by type
pruning_mods = manager.pruning_modifiers
quant_mods = manager.quantization_modifiers
structured_mods = manager.structured_modifiers

# Training phase detection
current_phase = manager.phase(epoch=10.5)  # Returns "pruned", "quantized", etc.
```

Sources: [src/sparseml/optim/manager.py:125-258](), [src/sparseml/optim/manager.py:532-591](), [src/sparseml/optim/helpers.py:604-649]().

## Summary

SparseML's core concepts—recipes, modifiers, and managers—provide a flexible, declarative approach to model optimization. By understanding these concepts, you can apply state-of-the-art techniques like pruning and quantization to your models with minimal code changes.

The recipe system provides a clean way to configure and schedule optimization techniques, while modifiers implement the actual optimization algorithms. The manager ties everything together by interpreting recipes, coordinating modifiers, and integrating with the training process.

This architecture makes it straightforward to experiment with different optimization strategies and apply them to existing models without significant code changes.

---

# Page: Recipes and Recipe Management

# Recipes and Recipe Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/core/modifier/modifier.py](src/sparseml/core/modifier/modifier.py)
- [src/sparseml/core/recipe/base.py](src/sparseml/core/recipe/base.py)
- [src/sparseml/core/recipe/modifier.py](src/sparseml/core/recipe/modifier.py)
- [src/sparseml/core/recipe/recipe.py](src/sparseml/core/recipe/recipe.py)
- [src/sparseml/core/recipe/stage.py](src/sparseml/core/recipe/stage.py)
- [tests/sparseml/core/recipe/test_recipe.py](tests/sparseml/core/recipe/test_recipe.py)

</details>



Recipes are the core configuration system in SparseML that define how to sparsify, quantize, and optimize deep learning models. They provide a declarative, YAML-based approach to applying sophisticated model optimization techniques. The recipe system is built around the `Recipe` class hierarchy and integrates with the modifier system described in [Modifier System and Lifecycle](#3.2).

## Recipe Class Architecture

The recipe system is built on a structured class hierarchy using Pydantic models for validation and type safety.

### Recipe Class Hierarchy

```mermaid
graph TD
    RecipeBase["RecipeBase (ABC)"] --> Recipe["Recipe"]
    RecipeBase --> RecipeStage["RecipeStage"] 
    RecipeBase --> RecipeModifier["RecipeModifier"]
    
    Recipe --> |"contains"| RecipeArgs["RecipeArgs"]
    Recipe --> |"contains"| RecipeMetaData["RecipeMetaData"]
    Recipe --> |"contains list of"| RecipeStage
    
    RecipeStage --> |"contains list of"| RecipeModifier
    RecipeStage --> |"has"| StageRunType["StageRunType (TRAIN/ONESHOT)"]
    
    RecipeModifier --> |"creates"| Modifier["Modifier (framework-specific)"]
    
    Recipe --> |"can be packaged as"| RecipeTuple["RecipeTuple"]
    RecipeTuple --> |"contains"| Recipe
    RecipeTuple --> |"specifies"| TargetStages["target_stages"]
    RecipeTuple --> |"specifies"| OverrideArgs["override_args"]
```

Sources: [src/sparseml/core/recipe/recipe.py:40-602](), [src/sparseml/core/recipe/base.py:27-56](), [src/sparseml/core/recipe/stage.py:35-223](), [src/sparseml/core/recipe/modifier.py:29-118]()

### Recipe Structure

A recipe is a YAML-formatted configuration that contains modifiers organized into stages with optional metadata and arguments.

```mermaid
graph TD
    Recipe["Recipe (YAML)"] --> Version["version"]
    Recipe --> Args["args (RecipeArgs)"]
    Recipe --> Stages["stages (List[RecipeStage])"]
    Recipe --> Meta["metadata (RecipeMetaData)"]
    
    Stages --> Stage1["Stage1 (group='train')"]
    Stages --> Stage2["Stage2 (group='oneshot')"]
    
    Stage1 --> S1Mods["modifiers (List[RecipeModifier])"]
    Stage1 --> S1Type["run_type (StageRunType)"]
    
    S1Mods --> Mod1["RecipeModifier"]
    S1Mods --> Mod2["RecipeModifier"]
    
    Mod1 --> ModType["type (str)"]
    Mod1 --> ModGroup["group (str)"]
    Mod1 --> ModArgs["args (Dict[str, Any])"]
```

Sources: [src/sparseml/core/recipe/recipe.py:292-296](), [src/sparseml/core/recipe/stage.py:51-57](), [src/sparseml/core/recipe/modifier.py:41-44]()

### Recipe File Format

Recipes are YAML files that define optimization stages and modifiers. The format supports both simple and complex multi-stage configurations.

#### Basic Recipe Structure

```yaml
# Recipe-level arguments accessible throughout
version: "1.0"
args:
  start_epoch: 0.0
  end_epoch: 10.0
  sparsity: 0.8

# Single stage with modifiers
test_stage:
  pruning_modifiers:
    ConstantPruningModifier:
      start: eval(start_epoch)
      end: eval(end_epoch)
      targets: ['re:.*weight']
```

#### Multi-Stage Recipe Structure

```yaml
# Recipe with multiple stages
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"

finetuning_stage:
  run_type: train
  training_modifiers:
    ConstantPruningModifier:
      start: 0.0
      end: 5.0
      targets: ['re:.*weight']
```

Key components:
- **version**: Recipe format version
- **args**: Recipe-level arguments accessible via `eval()`
- **Stage sections**: Named stages containing modifiers
- **run_type**: Stage execution type (`train` or `oneshot`)
- **Modifier groups**: Categorized modifiers within stages

Sources: [src/sparseml/core/recipe/recipe.py:419-499](), [src/sparseml/core/recipe/stage.py:59-72](), [tests/sparseml/core/recipe/test_recipe.py:73-94]()

## Recipe Creation and Loading

The `Recipe` class provides multiple ways to create recipe instances from different sources.

### Recipe Factory Methods

```mermaid
graph TD
    Sources["Recipe Sources"] --> File["Local YAML/JSON Files"]
    Sources --> String["YAML/JSON Strings"]
    Sources --> Zoo["SparseZoo Stubs"]
    Sources --> Modifiers["Modifier Instances"]
    Sources --> Markdown["Markdown with YAML Front Matter"]
    
    File --> CreateInstance["Recipe.create_instance()"]
    String --> CreateInstance
    Zoo --> CreateInstance
    Markdown --> CreateInstance
    
    Modifiers --> FromModifiers["Recipe.from_modifiers()"]
    
    CreateInstance --> RecipeInstance["Recipe Instance"]
    FromModifiers --> RecipeInstance
    
    RecipeInstance --> Evaluate["recipe.evaluate()"]
    RecipeInstance --> CreateMods["recipe.create_modifier()"]
    RecipeInstance --> Serialize["recipe.yaml()"]
```

Sources: [src/sparseml/core/recipe/recipe.py:95-177](), [src/sparseml/core/recipe/recipe.py:53-93]()

### Creating Recipes from Files

```python
# From local YAML file
recipe = Recipe.create_instance("path/to/recipe.yaml")

# From SparseZoo stub
recipe = Recipe.create_instance("zoo:bert-base_cased-squad_wikipedia_bookcorpus-pruned90")

# From YAML string
recipe_str = """
test_stage:
    pruning_modifiers:
        ConstantPruningModifier:
            start: 0.0
            end: 2.0
            targets: ['re:.*weight']
"""
recipe = Recipe.create_instance(recipe_str)
```

### Creating Recipes from Modifier Instances

```python
from sparseml.modifiers.obcq.base import SparseGPTModifier

# Create modifier instance
modifier = SparseGPTModifier(sparsity=0.5)

# Create recipe from modifier
recipe = Recipe.from_modifiers(
    modifiers=[modifier], 
    modifier_group_name="sparsity"
)
```

Sources: [src/sparseml/core/recipe/recipe.py:140-177](), [src/sparseml/core/recipe/recipe.py:53-93](), [tests/sparseml/core/recipe/test_recipe.py:96-135]()

## Recipe Evaluation and Arguments

Recipes support dynamic configuration through arguments and evaluation expressions.

### Recipe Arguments System

The `RecipeArgs` class manages recipe-level and stage-level arguments that can be used in modifier configurations.

```yaml
# Recipe-level args
args:
  start_epoch: 0.0
  end_epoch: 10.0
  sparsity: 0.8

test_stage:
  # Stage-level args can override recipe args
  args:
    sparsity: 0.9
  
  pruning_modifiers:
    ConstantPruningModifier:
      start: eval(start_epoch)
      end: eval(end_epoch)
      targets: ['re:.*weight']
```

### Recipe Evaluation Process

The evaluation process resolves arguments and expressions within recipes:

```python
# Evaluate recipe with additional args
recipe.evaluate(
    args={"custom_arg": 5.0}, 
    shift=2  # Shift start/end epochs by 2
)

# Access evaluated args
evaluated_args = recipe.args_evaluated
```

Sources: [src/sparseml/core/recipe/recipe.py:325-358](), [src/sparseml/core/recipe/args.py](), [src/sparseml/core/recipe/modifier.py:66-83]()

## Recipe to Modifier Conversion

The recipe system converts recipe configurations into framework-specific modifier instances through a structured process.

### Recipe to Modifier Workflow

```mermaid
flowchart TD
    RecipeSource["Recipe Source"] --> CreateInstance["Recipe.create_instance()"]
    CreateInstance --> RecipeObj["Recipe Object"]
    
    RecipeObj --> Evaluate["recipe.evaluate()"]
    Evaluate --> EvaluatedRecipe["Recipe with evaluated args"]
    
    EvaluatedRecipe --> CreateModifier["recipe.create_modifier(framework)"]
    CreateModifier --> StageModifiersList["List[StageModifiers]"]
    
    subgraph "Per Stage Processing"
        Stage["RecipeStage"] --> StageEval["stage.evaluate()"]
        StageEval --> StageCreateMod["stage.create_modifier()"]
        StageCreateMod --> StageModifiers["StageModifiers"]
        
        subgraph "Per Modifier Processing"
            RecipeModifier --> ModEval["modifier.evaluate()"]
            ModEval --> ModCreate["modifier.create_modifier()"]
            ModCreate --> FrameworkModifier["Framework-Specific Modifier"]
        end
    end
    
    StageModifiersList --> ScheduledModifierManager["ScheduledModifierManager"]
```

### Modifier Creation Details

Each `RecipeModifier` is converted to a framework-specific modifier using the `ModifierFactory`:

```python
# RecipeModifier.create_modifier() process
def create_modifier(self, framework: Framework) -> Modifier:
    if not ModifierFactory._loaded:
        ModifierFactory.refresh()
    return ModifierFactory.create(
        self.type,
        framework=framework,
        allow_registered=True,
        allow_experimental=True,
        **self.args_evaluated,
    )
```

Sources: [src/sparseml/core/recipe/recipe.py:360-392](), [src/sparseml/core/recipe/stage.py:110-142](), [src/sparseml/core/recipe/modifier.py:85-100]()

## Recipe Composition and Management

The recipe system provides utilities for combining and managing multiple recipes.

### Recipe Combination

Multiple recipes can be combined using the `simplify_combine_recipes()` method:

```python
# Combine multiple recipes
recipe1 = Recipe.create_instance("recipe1.yaml")
recipe2 = Recipe.create_instance("recipe2.yaml")

# Create RecipeTuple instances with target stages
recipe_tuple1 = RecipeTuple(recipe1, ["stage1"], {})
recipe_tuple2 = RecipeTuple(recipe2, ["stage2"], {"custom_arg": 5.0})

# Combine recipes with automatic epoch shifting
combined_recipe = Recipe.simplify_combine_recipes([recipe_tuple1, recipe_tuple2])
```

### Recipe Simplification

The `simplify_recipe()` method extracts specific stages and applies transformations:

```python
# Create RecipeTuple to specify target stages and overrides
recipe_tuple = RecipeTuple(
    recipe=original_recipe,
    target_stages=["train_stage"],
    override_args={"sparsity": 0.9}
)

# Simplify to extract only target stages with epoch shifting
simplified_recipe = Recipe.simplify_recipe(recipe_tuple, shift=5)
```

### RecipeTuple Class

The `RecipeTuple` dataclass packages recipes with execution context:

| Field | Type | Description |
|-------|------|-------------|
| `recipe` | `Recipe` | The recipe instance |
| `target_stages` | `List[str]` | Stages to include during simplification |
| `override_args` | `Dict[str, Any]` | Arguments to override in the recipe |

Sources: [src/sparseml/core/recipe/recipe.py:241-290](), [src/sparseml/core/recipe/recipe.py:179-239](), [src/sparseml/core/recipe/recipe.py:603-619]()

## Recipe Serialization and Metadata

The recipe system provides comprehensive serialization and metadata management capabilities.

### Recipe Serialization

Recipes can be serialized back to YAML format:

```python
# Serialize recipe to YAML string
yaml_string = recipe.yaml()

# Save recipe to file
recipe.yaml(file_path="output_recipe.yaml")

# Get dictionary representation
recipe_dict = recipe.dict()
```

### YAML Serialization Process

The YAML serialization process transforms the internal recipe structure into a readable format:

```mermaid
graph TD
    Recipe["Recipe Object"] --> GetYamlDict["recipe._get_yaml_dict()"]
    GetYamlDict --> YamlDict["YAML Dictionary"]
    
    YamlDict --> RecipeAttrs["Recipe-level attributes\n(version, args, metadata)"]
    YamlDict --> StageProcessing["Stage Processing"]
    
    StageProcessing --> StageDict["get_yaml_serializable_stage_dict()"]
    StageDict --> ModifierGroups["Modifier Groups by Type"]
    
    ModifierGroups --> FinalYaml["Final YAML Output"]
```

### Recipe Metadata

Recipes can include metadata for documentation and validation:

```yaml
version: "1.0"
metadata:
  display_name: "BERT Pruning Recipe"
  description: "90% sparse BERT model using gradual magnitude pruning"
  framework: "pytorch"
  domain: "nlp"

args:
  sparsity: 0.9

# Recipe stages...
```

Sources: [src/sparseml/core/recipe/recipe.py:537-600](), [src/sparseml/core/recipe/recipe.py:724-752](), [src/sparseml/core/recipe/recipe.py:501-516]()

## Recipe File Format Examples

### Standard Recipe Format

```yaml
# Complete recipe with all sections
version: "1.0"

args:
  start_epoch: 0.0
  end_epoch: 10.0
  init_sparsity: 0.05
  final_sparsity: 0.8

metadata:
  display_name: "Gradual Magnitude Pruning"
  description: "80% sparse model using gradual magnitude pruning"

# Single stage recipe
pruning_stage:
  pruning_modifiers:
    ConstantPruningModifier:
      start: eval(start_epoch)
      end: eval(end_epoch)
      targets: ['re:.*weight']
```

### Multi-Stage Recipe Format

```yaml
# Multi-stage recipe for complex optimization
version: "1.0"

args:
  base_sparsity: 0.5
  quant_bits: 4

# First stage: Structured pruning
pruning_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: eval(base_sparsity)
      mask_structure: "2:4"
      targets: ["re:.*weight"]

# Second stage: Quantization
quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      config_groups:
        group_0:
          weights:
            num_bits: eval(quant_bits)
            type: "int"
            symmetric: true
            strategy: "channel"
          targets: ["Linear"]
```

### Modifier Group Organization

Modifiers can be organized into logical groups within stages:

```yaml
train_stage:
  # Training-related modifiers
  training_modifiers:
    ConstantPruningModifier:
      start: 0.0
      end: 5.0
      targets: ['re:.*weight']
  
  # Learning rate modifiers
  lr_modifiers:
    PolynomialDecayModifier:
      start: 0.0
      end: 10.0
      power: 2.0
  
  # Quantization modifiers  
  quantization_modifiers:
    QATModifier:
      start: 2.0
      end: 8.0
```

Sources: [src/sparseml/core/recipe/recipe.py:561-600](), [src/sparseml/core/recipe/stage.py:152-204](), [tests/sparseml/core/recipe/test_recipe.py:26-50]()

## Recipe Lifecycle Management

The recipe system provides methods to manage recipe timing and stage transitions.

### Recipe Timing Calculations

Recipes can calculate their start and end points based on contained stages:

```python
# Calculate recipe timing
recipe_start = recipe.calculate_start()  # Minimum start of all stages
recipe_end = recipe.calculate_end()      # Maximum end of all stages

# Calculate stage timing
stage_start = recipe.stages[0].calculate_start()  # Minimum start of stage modifiers
stage_end = recipe.stages[0].calculate_end()      # Maximum end of stage modifiers
```

### Recipe Evaluation Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Recipe
    participant RecipeStage
    participant RecipeModifier
    
    User->>Recipe: evaluate(args, shift)
    Recipe->>Recipe: Combine recipe args with passed args
    Recipe->>Recipe: Set args_evaluated
    
    loop For each stage
        Recipe->>RecipeStage: stage.evaluate(args_evaluated, shift)
        RecipeStage->>RecipeStage: Combine stage args with parent args
        RecipeStage->>RecipeStage: Set args_evaluated
        
        loop For each modifier in stage
            RecipeStage->>RecipeModifier: modifier.evaluate(args_evaluated, shift)
            RecipeModifier->>RecipeModifier: Evaluate modifier args
            RecipeModifier->>RecipeModifier: Apply shift to start/end
            RecipeModifier->>RecipeModifier: Set args_evaluated
        end
    end
```

### Stage Run Types

Each stage can specify its execution context:

| Run Type | Description | Usage |
|----------|-------------|-------|
| `StageRunType.TRAIN` | Training stage | Applied during model training |
| `StageRunType.ONESHOT` | One-shot stage | Applied once before training |
| `None` | Inferred from stage name | Auto-detected from stage name |

```python
# Infer run type from stage name or explicit setting
stage_run_type = recipe.stages[0].infer_run_type()

# Explicit run type setting
stage.run_type = StageRunType.ONESHOT
```

Sources: [src/sparseml/core/recipe/recipe.py:298-323](), [src/sparseml/core/recipe/recipe.py:325-358](), [src/sparseml/core/recipe/stage.py:59-72](), [src/sparseml/core/recipe/stage.py:30-33]()

## Recipe Integration with Training Code

```mermaid
graph TD
    subgraph "Recipe System Components"
        Recipe["Recipe YAML"] --> |"Parse"| Manager["ScheduledModifierManager"]
        Manager --> |"Contains"| Modifiers["Modifiers"]
    end
    
    subgraph "Training Components"
        Model["PyTorch Model"]
        Optimizer["PyTorch Optimizer"] 
        TrainingLoop["Training Loop"]
    end
    
    Manager --> |"modify()"| WrappedOptim["RecipeManagerStepWrapper"]
    
    Model <--> |"Structural Changes"| Modifiers
    Optimizer --> WrappedOptim
    WrappedOptim <--> |"step()"| TrainingLoop
    WrappedOptim <--> |"Update/Pre/Post Step"| Modifiers
    
    TrainingLoop --> |"epoch/step info"| WrappedOptim
```

Sources: [src/sparseml/pytorch/optim/manager.py:49-242](), [README.md:156-174]()

## Practical Recipe Usage

### Python API Example

```python
from sparseml.pytorch.optim import ScheduledModifierManager

# Create model and optimizer
model = Model()
optimizer = Optimizer()
train_data = TrainData()
batch_size = BATCH_SIZE
steps_per_epoch = len(train_data) // batch_size

# Load and apply recipe
manager = ScheduledModifierManager.from_yaml("path/to/recipe.yaml")
optimizer = manager.modify(model, optimizer, steps_per_epoch)

# Use in standard PyTorch training loop
for epoch in range(NUM_EPOCHS):
    for batch in train_data:
        # Reset gradients
        optimizer.zero_grad()
        
        # Forward pass
        output = model(batch.input)
        loss = loss_fn(output, batch.target)
        
        # Optional loss update
        loss = optimizer.loss_update(loss)
        
        # Backward pass and optimization
        loss.backward()
        optimizer.step()

# Finalize to apply any permanent modifications
manager.finalize(model)
```

Sources: [README.md:156-174]()

### Command Line Example

SparseML provides CLI commands that can use recipes directly:

```bash
# Train YOLOv5 with a pruning recipe
sparseml.yolov5.train \
  --recipe path/to/recipe.yaml \
  --data coco.yaml \
  --cfg yolov5s.yaml

# Fine-tune a transformer with a recipe
sparseml.transformers.text_classification \
  --model_name_or_path bert-base-uncased \
  --task_name sst2 \
  --recipe path/to/recipe.yaml
```

Sources: [README.md:184-194](), [setup.py:296-304]()

## Working with SparseZoo Recipes

SparseZoo provides pre-built recipes that can be referenced using stubs:

```python
# Load a model and recipe from SparseZoo
from sparseml.pytorch.optim import ScheduledModifierManager

manager = ScheduledModifierManager.from_yaml(
    "zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none?recipe_type=transfer_learn"
)
```

Command-line example:

```bash
sparseml.yolov5.train \
  --weights zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none \
  --recipe zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none?recipe_type=transfer_learn \
  --data VOC.yaml
```

Sources: [README.md:184-189](), [src/sparseml/optim/helpers.py:392-405]()

## Composing Recipes

Multiple recipes can be composed together to create multi-stage optimization processes:

```python
from sparseml.pytorch.optim import ScheduledModifierManager

# Load base and additional recipes
base_recipe = ScheduledModifierManager.from_yaml("path/to/pruning_recipe.yaml")
additional_recipe = ScheduledModifierManager.from_yaml("path/to/quantization_recipe.yaml")

# Compose them into a multi-stage recipe
combined_recipe = ScheduledModifierManager.compose_staged(
    base_recipe,
    additional_recipe,
    keep_original_epochs=False,
    save_path="path/to/combined_recipe.yaml"
)
```

Sources: [src/sparseml/optim/manager.py:124-258]()

## Summary

Recipes provide a powerful, declarative way to define model optimization processes in SparseML. They offer flexibility through variables and expressions, while supporting both simple single-stage optimizations and complex multi-stage pipelines. By separating the configuration of optimization techniques from the training code, recipes make it easier to experiment with different approaches and share successful optimization strategies.

---

# Page: Modifier System and Lifecycle

# Modifier System and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/optim/manager.py](src/sparseml/keras/optim/manager.py)
- [src/sparseml/optim/helpers.py](src/sparseml/optim/helpers.py)
- [src/sparseml/optim/manager.py](src/sparseml/optim/manager.py)
- [src/sparseml/optim/modifier.py](src/sparseml/optim/modifier.py)
- [src/sparseml/pytorch/optim/manager.py](src/sparseml/pytorch/optim/manager.py)
- [src/sparseml/pytorch/optim/optimizer.py](src/sparseml/pytorch/optim/optimizer.py)
- [src/sparseml/sparsification/modifier_epoch.py](src/sparseml/sparsification/modifier_epoch.py)
- [src/sparseml/sparsification/modifier_params.py](src/sparseml/sparsification/modifier_params.py)
- [src/sparseml/tensorflow_v1/optim/manager.py](src/sparseml/tensorflow_v1/optim/manager.py)
- [src/sparseml/utils/helpers.py](src/sparseml/utils/helpers.py)
- [tests/sparseml/optim/test_helpers.py](tests/sparseml/optim/test_helpers.py)
- [tests/sparseml/optim/test_manager.py](tests/sparseml/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_manager.py](tests/sparseml/pytorch/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_modifier_optimizer.py](tests/sparseml/pytorch/optim/test_modifier_optimizer.py)
- [tests/sparseml/pytorch/optim/test_optimizer.py](tests/sparseml/pytorch/optim/test_optimizer.py)
- [tests/sparseml/utils/test_helpers.py](tests/sparseml/utils/test_helpers.py)

</details>



The Modifier System is SparseML's core orchestration engine that controls model optimization during training. At the center of this system is the `ScheduledModifierManager`, which coordinates the lifecycle of individual modifiers across different ML frameworks. This page explains how the `ScheduledModifierManager` operates, the detailed lifecycle of modifiers, and how this system provides consistent behavior across PyTorch, Keras, TensorFlow v1, and ONNX frameworks.

For information about specific sparsification techniques implemented using this system, see [Sparsification Techniques](#4).
</thinking>

# Modifier System and Lifecycle

The Modifier System is SparseML's core orchestration engine that controls model optimization during training. At the center of this system is the `ScheduledModifierManager`, which coordinates the lifecycle of individual modifiers across different ML frameworks. This page explains how the `ScheduledModifierManager` operates, the detailed lifecycle of modifiers, and how this system provides consistent behavior across PyTorch, Keras, TensorFlow v1, and ONNX frameworks.

For information about specific sparsification techniques implemented using this system, see [Sparsification Techniques](#4).
</old_str>
<new_str>
# Modifier System and Lifecycle

The Modifier System is SparseML's core orchestration engine that controls model optimization during training. At the center of this system is the `ScheduledModifierManager`, which coordinates the lifecycle of individual modifiers across different ML frameworks. This page explains how the `ScheduledModifierManager` operates, the detailed lifecycle of modifiers, and how this system provides consistent behavior across PyTorch, Keras, TensorFlow v1, and ONNX frameworks.

For information about specific sparsification techniques implemented using this system, see [Sparsification Techniques](#4).

## ScheduledModifierManager Architecture

The `ScheduledModifierManager` is the central orchestrator that manages modifier lifecycles and coordinates their application across frameworks.

### Core Class Hierarchy
```mermaid
graph TD
    subgraph "Base Framework Classes"
        BaseObject["BaseObject\n(src/sparseml/optim/modifier.py)"]
        BaseManager["BaseManager\n(src/sparseml/optim/manager.py)"] --> BaseObject
        BaseModifier["BaseModifier\n(src/sparseml/optim/modifier.py)"] --> BaseObject
    end
    
    subgraph "Scheduling System"
        BaseScheduled["BaseScheduled"] --> BaseModifier
        ModifierProp["ModifierProp\n(Property Decorator)"]
    end
    
    subgraph "Framework-Specific Managers"
        PytorchSMM["pytorch.ScheduledModifierManager\n(src/sparseml/pytorch/optim/manager.py)"] --> BaseManager
        KerasSMM["keras.ScheduledModifierManager\n(src/sparseml/keras/optim/manager.py)"] --> BaseManager
        TF1SMM["tensorflow_v1.ScheduledModifierManager\n(src/sparseml/tensorflow_v1/optim/manager.py)"] --> BaseManager
    end
    
    subgraph "Integration Components"
        RecipeManagerStepWrapper["RecipeManagerStepWrapper\n(PyTorch-specific)"] 
        PytorchSMM --> RecipeManagerStepWrapper
    end
    
    YAMLRecipe[("YAML Recipe")] --> |"from_yaml()"| PytorchSMM
    YAMLRecipe --> |"from_yaml()"| KerasSMM
    YAMLRecipe --> |"from_yaml()"| TF1SMM
```

### Manager Initialization Flow
```mermaid
sequenceDiagram
    participant Recipe as "YAML Recipe"
    participant Helpers as "optim.helpers"
    participant Manager as "ScheduledModifierManager"
    participant Modifiers as "Modifier Instances"
    
    Recipe->>Helpers: "load_recipe_yaml_str()"
    Helpers->>Helpers: "evaluate_recipe_yaml_str_equations()"
    Helpers->>Manager: "from_yaml()"
    Manager->>Helpers: "parse_recipe_variables()"
    Manager->>Helpers: "validate_metadata()"
    Manager->>Modifiers: "Modifier.load_list(yaml_str)"
    Manager->>Manager: "BaseManager.__init__(modifiers)"
```

Sources: 
- [src/sparseml/optim/modifier.py:249-270](). BaseObject implementation
- [src/sparseml/optim/manager.py:39-680](). BaseManager implementation
- [src/sparseml/pytorch/optim/manager.py:245-706](). PyTorch ScheduledModifierManager
- [src/sparseml/keras/optim/manager.py:42-153](). Keras ScheduledModifierManager
- [src/sparseml/tensorflow_v1/optim/manager.py:65-325](). TensorFlow v1 ScheduledModifierManager
- [src/sparseml/pytorch/optim/manager.py:49-242](). RecipeManagerStepWrapper class

## Modifiers

Modifiers are the fundamental building blocks of the system. They encapsulate specific modification logic that can be applied to models during training.

### Base Modifier Classes

```mermaid
classDiagram
    class BaseObject {
        +__init__(**kwargs)
    }
    
    class BaseModifier {
        +__init__(**kwargs)
        +sparsification_types: List
        +validate_repeatable_params(params)
        +load_list(yaml_str, framework): List[BaseModifier]
        +comparator(mod_a, mod_b): int
    }
    
    class BaseScheduled {
        +start_epoch: float
        +end_epoch: float
        +update_ready(epoch, steps_per_epoch): bool
    }
    
    class ScheduledModifier {
        +initialize(module, epoch, loggers)
        +update(module, optimizer, epoch, steps_per_epoch)
        +apply_structure(module, epoch, loggers)
        +finalize(module, reset_loggers)
    }
    
    BaseObject <|-- BaseModifier
    BaseModifier <|-- BaseScheduled
    BaseModifier <|-- ScheduledModifier
```

The modifier hierarchy enables specialized behavior through inheritance and composition:

- **BaseObject**: Foundation class that supports multi-inheritance patterns
- **BaseModifier**: Core modification functionality and lifecycle management
- **BaseScheduled**: Schedule-aware functionality (start/end epochs)
- **ScheduledModifier**: Framework-specific implementation with initialization, update, and finalization hooks

Sources:
- [src/sparseml/optim/modifier.py:249-270](). BaseObject class
- [src/sparseml/optim/modifier.py:270-581](). BaseModifier class definition and related functions
- [src/sparseml/pytorch/optim/manager.py:245-706](). ScheduledModifierManager implementation showing modifier lifecycle hooks

### Modifier Properties

Modifiers use a property system to control access and serialization of attributes:

```mermaid
graph LR
    subgraph "Property System"
        ModifierProp["ModifierProp"]
        Properties["Modifier Properties"]
        
        ModifierProp --> |decorates| Properties
        Properties --> |controls access based on| State["Modifier State\n(initialized, enabled)"]
        Properties --> |enables| Serialization["YAML Serialization"]
    end
```

The `ModifierProp` decorator provides:
- Attribute access control based on modifier state (preventing changes after initialization)
- Serialization support for converting modifiers to/from YAML recipes
- Documentation and validation of properties

Sources:
- [src/sparseml/optim/modifier.py:43-137](). BaseProp abstract class
- [src/sparseml/optim/modifier.py:90-247](). ModifierProp implementation

## Modifier Managers

Managers coordinate groups of modifiers, handling their lifecycle and orchestrating their application to models and optimizers.

```mermaid
graph TD
    subgraph "Manager System"
        BaseManager["BaseManager"]
        ScheduledModifierManager["ScheduledModifierManager"]
        
        BaseManager --> |extended by| ScheduledModifierManager
        
        Recipe[("YAML Recipe")] --> |loaded by| BaseManager
        BaseManager --> |manages lifecycle of| Modifiers["Modifiers"]
        Modifiers --> |modify| Model[("Model")]
    end
    
    subgraph "Manager Functions"
        Initialize["initialize()"]
        ApplyStructure["apply_structure()"]
        Modify["modify()"]
        Update["update()"]
        Finalize["finalize()"]
        
        ScheduledModifierManager --> Initialize
        ScheduledModifierManager --> ApplyStructure
        ScheduledModifierManager --> Modify
        ScheduledModifierManager --> Update
        ScheduledModifierManager --> Finalize
    end
```

The manager system has these key functions:

- **from_yaml**: Creates a manager from a YAML recipe
- **initialize**: Sets up modifiers for use with a model
- **apply_structure**: Applies structural changes to the model
- **modify**: Integrates with the training process
- **update**: Updates modifiers based on epoch/step
- **finalize**: Cleans up after training

Sources:
- [src/sparseml/optim/manager.py:39-680](). BaseManager implementation
- [src/sparseml/pytorch/optim/manager.py:245-706](). ScheduledModifierManager implementation
- [src/sparseml/pytorch/optim/manager.py:258-300](). from_yaml method for loading recipes

## Modifier Lifecycle

The `ScheduledModifierManager` orchestrates a detailed lifecycle for each modifier, ensuring proper initialization, execution, and cleanup.

### Complete Lifecycle Phases
```mermaid
stateDiagram-v2
    [*] --> RecipeLoading: "Manager.from_yaml()"
    RecipeLoading --> Initialized: "manager.initialize()"
    Initialized --> StructureApplied: "manager.apply_structure()"
    StructureApplied --> TrainingReady: "manager.modify()"
    
    state TrainingReady {
        [*] --> Updating: "wrapper.step()"
        Updating --> LossUpdate: "wrapper.loss_update()"
        LossUpdate --> PreStep: "manager.optimizer_pre_step()"
        PreStep --> OptimizerStep: "optimizer.step()"
        OptimizerStep --> PostStep: "manager.optimizer_post_step()"
        PostStep --> Updating: "Next iteration"
    }
    
    TrainingReady --> Finalized: "manager.finalize()"
    Finalized --> [*]
```

### PyTorch Integration Sequence
```mermaid
sequenceDiagram
    participant User
    participant SMM as "ScheduledModifierManager"
    participant RMSW as "RecipeManagerStepWrapper"
    participant Modifier as "Individual Modifiers"
    participant Model as "torch.nn.Module"
    participant Optimizer as "torch.optim.Optimizer"
    
    Note over User,Optimizer: Initialization Phase
    User->>SMM: "from_yaml(recipe_path)"
    User->>SMM: "initialize(module, epoch=0.0)"
    SMM->>Modifier: "initialize(module, epoch, loggers)"
    
    Note over User,Optimizer: Structure Application Phase
    User->>SMM: "apply_structure(module)"
    SMM->>Modifier: "apply_structure(module, epoch, loggers)"
    Modifier->>Model: "Apply structural changes"
    
    Note over User,Optimizer: Training Integration Phase
    User->>SMM: "modify(module, optimizer, steps_per_epoch)"
    SMM->>RMSW: "Create wrapper(optimizer, module, manager)"
    
    Note over User,Optimizer: Training Loop Phase
    loop Each Training Step
        User->>RMSW: "loss_update(loss)"
        RMSW->>SMM: "loss_update(loss, module, optimizer)"
        SMM->>Modifier: "loss_update(loss, module, optimizer)"
        
        User->>RMSW: "step()"
        RMSW->>SMM: "update(module, optimizer, epoch, steps_per_epoch)"
        SMM->>Modifier: "scheduled_update(module, optimizer, epoch)"
        
        RMSW->>SMM: "optimizer_pre_step(module, optimizer, epoch)"
        SMM->>Modifier: "optimizer_pre_step(module, optimizer, epoch)"
        
        RMSW->>Optimizer: "step()"
        
        RMSW->>SMM: "optimizer_post_step(module, optimizer, epoch)"
        SMM->>Modifier: "optimizer_post_step(module, optimizer, epoch)"
    end
    
    Note over User,Optimizer: Finalization Phase
    User->>SMM: "finalize(module)"
    SMM->>Modifier: "finalize(module, reset_loggers=True)"
```

### Key Lifecycle Methods

| Method | Purpose | Called By | Calls |
|--------|---------|-----------|-------|
| `from_yaml()` | Create manager from recipe | User code | `load_recipe_yaml_str()`, `Modifier.load_list()` |
| `initialize()` | Set up modifiers | User/Manager | `modifier.initialize()` for each modifier |
| `apply_structure()` | Apply structural changes | User code | `modifier.apply_structure()` for structured modifiers |
| `modify()` | Integrate with training | User code | Creates `RecipeManagerStepWrapper` |
| `update()` | Update modifiers each step | `RecipeManagerStepWrapper` | `modifier.scheduled_update()` if `update_ready()` |
| `optimizer_pre_step()` | Pre-optimizer hook | `RecipeManagerStepWrapper` | `modifier.optimizer_pre_step()` |
| `optimizer_post_step()` | Post-optimizer hook | `RecipeManagerStepWrapper` | `modifier.optimizer_post_step()` |
| `finalize()` | Clean up modifiers | User code | `modifier.finalize()` for each modifier |

Sources:
- [src/sparseml/pytorch/optim/manager.py:49-242](). RecipeManagerStepWrapper implementation
- [src/sparseml/pytorch/optim/manager.py:378-441](). apply and apply_structure methods
- [src/sparseml/pytorch/optim/manager.py:443-481](). initialize and initialize_loggers methods
- [src/sparseml/pytorch/optim/manager.py:482-543](). modify method
- [src/sparseml/pytorch/optim/manager.py:564-594](). update method
- [src/sparseml/pytorch/optim/manager.py:633-674](). optimizer_pre_step and optimizer_post_step methods
- [src/sparseml/pytorch/optim/manager.py:545-562](). finalize method

## Recipe System

The modifier system is driven by YAML recipes that define which modifiers to apply and when.

### Recipe Format

```yaml
# Example Recipe
version: 1.1.0

# Global variables
num_epochs: 10
init_lr: 0.01

# Metadata
__metadata__:
  framework_metadata:
    python_version: 3.8
    sparseml_version: 1.2.0

modifiers:
  - !EpochRangeModifier
      start_epoch: 0.0
      end_epoch: eval(num_epochs)

  - !LearningRateModifier
      start_epoch: 0
      end_epoch: eval(num_epochs)
      init_lr: eval(init_lr)
      final_lr: 0.0001
```

The recipe system features:
- Version information
- Global variables that can be referenced in modifiers
- Metadata for tracking and reproducibility
- Modifier definitions with parameters

### Recipe Loading and Parsing

The process of loading a recipe involves several steps:

```mermaid
flowchart TD
    Recipe["YAML Recipe"] --> LoadYAML["load_recipe_yaml_str()"]
    LoadYAML --> EvaluateEquations["evaluate_recipe_yaml_str_equations()"]
    EvaluateEquations --> ParseModifiers["Modifier.load_list()"]
    ParseModifiers --> Instantiate["Create modifier instances"]
    Instantiate --> Manager["ScheduledModifierManager"]
```

The system supports variable substitution, equation evaluation, and metadata tracking to make recipes flexible and reproducible.

Sources:
- [src/sparseml/optim/helpers.py:52-82](). load_recipe_yaml_str function
- [src/sparseml/optim/helpers.py:281-522](). evaluate_recipe_yaml_str_equations and related functions
- [src/sparseml/optim/helpers.py:246-278](). update_recipe_variables function
- [src/sparseml/pytorch/optim/manager.py:258-300](). from_yaml method

## Putting It All Together

The Modifier System is a comprehensive architecture that allows for controlled modification of deep learning models during training. Here's how all the pieces fit together:

```mermaid
graph TD
    subgraph "Recipe Definition"
        Recipe["YAML Recipe"]
        Recipe --> Variables["Global Variables"]
        Recipe --> ModifierDefs["Modifier Definitions"]
        Recipe --> Metadata["Metadata"]
    end
    
    subgraph "Manager Layer"
        Recipe --> |parsed by| Manager["ScheduledModifierManager"]
        Manager --> |creates| Modifiers["Modifiers"]
        Manager --> |tracks| Progress["Training Progress"]
    end
    
    subgraph "Modifier Layer"
        Modifiers --> Pruning["Pruning Modifiers"]
        Modifiers --> Quantization["Quantization Modifiers"]
        Modifiers --> LearningRate["Learning Rate Modifiers"]
    end
    
    subgraph "Integration Layer"
        Manager --> |wraps| Optimizer["RecipeManagerStepWrapper"]
        Optimizer --> |intercepts| TrainingLoop["Training Loop"]
    end
    
    subgraph "Effects"
        Pruning --> |increases| Sparsity["Model Sparsity"]
        Quantization --> |reduces| Precision["Weight Precision"]
        LearningRate --> |controls| TrainingDynamics["Training Dynamics"]
    end
```

This architecture allows SparseML to provide a flexible and powerful way to apply various sparsification and optimization techniques to deep learning models across different frameworks.

Sources:
- [src/sparseml/pytorch/optim/manager.py:245-706](). ScheduledModifierManager implementation
- [src/sparseml/optim/manager.py:39-680](). BaseManager implementation
- [src/sparseml/optim/modifier.py:270-581](). BaseModifier implementation

## Framework-Specific Implementations

The Modifier System has implementations for different deep learning frameworks:

| Framework | Manager Class | Base Modifier | Integration Method |
|-----------|---------------|---------------|-------------------|
| PyTorch | `ScheduledModifierManager` | `Modifier` | RecipeManagerStepWrapper |
| Keras | `ScheduledModifierManager` | `Modifier` | Callbacks |
| TensorFlow v1 | `ScheduledModifierManager` | `Modifier` | Graph modifications |
| ONNX | Limited support | - | Post-training modification |

Each framework integration follows the same core principles but adapts to the specific needs and capabilities of the framework.

Sources:
- [src/sparseml/pytorch/optim/manager.py:245-706](). PyTorch ScheduledModifierManager
- [src/sparseml/keras/optim/manager.py:42-153](). Keras ScheduledModifierManager
- [src/sparseml/tensorflow_v1/optim/manager.py:65-325](). TensorFlow v1 ScheduledModifierManager

---

# Page: CLI Entry Points and Commands

# CLI Entry Points and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.MAINTAINERS](.MAINTAINERS)
- [LICENSE-ULTRALYTICS](LICENSE-ULTRALYTICS)
- [MANIFEST.in](MANIFEST.in)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/code.md](docs/source/code.md)
- [docs/source/installation.md](docs/source/installation.md)
- [docs/source/onnx_export.md](docs/source/onnx_export.md)
- [setup.py](setup.py)
- [src/sparseml/pytorch/base.py](src/sparseml/pytorch/base.py)

</details>



This document describes the command-line interface (CLI) entry points provided by SparseML and how they map to the underlying Python modules and functions. These CLI commands serve as the primary user interface for training, fine-tuning, exporting, and evaluating sparsified models across different frameworks and domains.

For information about the Recipe system that many of these commands consume, see [Recipes and Recipe Management](#3.1). For details about the underlying modifier system, see [Modifier System and Lifecycle](#3.2).

## CLI Architecture Overview

```mermaid
graph TD
    A["setup.py _setup_entry_points()"] --> B["console_scripts"]
    
    B --> C["Export Commands"]
    B --> D["Framework Info"]
    B --> E["Transformers Tasks"]
    B --> F["Image Classification"]
    B --> G["Object Detection"]
    B --> H["Instance Segmentation"]
    B --> I["Recipe Template"]
    B --> J["Pose Detection"]
    B --> K["Ultralytics/YOLOv8"]
    B --> L["Evaluation"]
    
    C --> C1["sparseml.export"]
    
    D --> D1["sparseml.framework"]
    D --> D2["sparseml.sparsification"]
    
    E --> E1["sparseml.transformers.masked_language_modeling"]
    E --> E2["sparseml.transformers.question_answering"]
    E --> E3["sparseml.transformers.text_classification"]
    E --> E4["sparseml.transformers.token_classification"]
    E --> E5["sparseml.transformers.text_generation.*"]
    
    F --> F1["sparseml.image_classification.train"]
    F --> F2["sparseml.image_classification.export_onnx"]
    
    G --> G1["sparseml.yolov5.*"]
    
    H --> H1["sparseml.yolact.*"]
    
    I --> I1["sparseml.recipe_template"]
    
    J --> J1["sparseml.openpifpaf.*"]
    
    K --> K1["sparseml.ultralytics.*"]
    
    L --> L1["sparseml.evaluate"]
```

**Sources:** [setup.py:188-307]()

## Entry Point Registration System

SparseML uses Python's `setuptools` entry points mechanism to register CLI commands. The entry points are defined in the `_setup_entry_points()` function and categorized under `console_scripts`.

```mermaid
flowchart LR
    A["_setup_entry_points()"] --> B["entry_points dict"]
    B --> C["console_scripts list"]
    C --> D["Command Registration"]
    
    D --> E["command_name=module.function:entrypoint"]
    
    E --> F["Install Process"]
    F --> G["System PATH"]
    G --> H["User CLI Access"]
```

**Sources:** [setup.py:188-307]()

## Core Export and Framework Commands

### Export Commands

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.export` | `sparseml.export.export` | `main` | Universal ONNX export functionality |

### Framework Information Commands

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.framework` | `sparseml.framework.info` | `_main` | Display framework detection info |
| `sparseml.sparsification` | `sparseml.sparsification.info` | `_main` | Display sparsification capabilities |

**Sources:** [setup.py:191-196]()

## Transformers Integration Commands

The Transformers integration provides the most comprehensive set of CLI commands, supporting multiple NLP tasks and workflows.

### Standard NLP Tasks

The following tasks use a pattern where each task gets both a direct command and a `train.*` prefixed command:

```mermaid
graph LR
    A["NLP Tasks"] --> B["masked_language_modeling"]
    A --> C["question_answering"] 
    A --> D["text_classification"]
    A --> E["token_classification"]
    
    B --> B1["sparseml.transformers.masked_language_modeling"]
    B --> B2["sparseml.transformers.train.masked_language_modeling"]
    
    C --> C1["sparseml.transformers.question_answering"]
    C --> C2["sparseml.transformers.train.question_answering"]
    
    D --> D1["sparseml.transformers.text_classification"]
    D --> D2["sparseml.transformers.train.text_classification"]
    
    E --> E1["sparseml.transformers.token_classification"]
    E --> E2["sparseml.transformers.train.token_classification"]
```

**Sources:** [setup.py:200-211]()

### Text Generation Commands

Text generation commands provide specialized workflows for LLM fine-tuning and compression:

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.transformers.text_generation.apply` | `sparseml.transformers.finetune.text_generation` | `apply` | Apply sparsification to LLMs |
| `sparseml.transformers.text_generation.compress` | `sparseml.transformers.finetune.text_generation` | `apply` | Alias for apply |
| `sparseml.transformers.text_generation.train` | `sparseml.transformers.finetune.text_generation` | `train` | Train/fine-tune LLMs |
| `sparseml.transformers.text_generation.finetune` | `sparseml.transformers.finetune.text_generation` | `train` | Alias for train |
| `sparseml.transformers.text_generation.eval` | `sparseml.transformers.finetune.text_generation` | `eval` | Evaluate LLMs |
| `sparseml.transformers.text_generation.oneshot` | `sparseml.transformers.finetune.text_generation` | `oneshot` | One-shot optimization |

### Transformers Export Commands

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.transformers.export_onnx` | `sparseml.transformers.export` | `main` | Standard ONNX export |
| `sparseml.transformers.export_onnx_refactor` | `sparseml.transformers.sparsification.obcq.export` | `main` | OBCQ-specific export |

**Sources:** [setup.py:213-218](), [setup.py:220-229]()

## Computer Vision Commands

### Image Classification

SparseML provides both legacy and current image classification commands:

```mermaid
graph TD
    A["Image Classification Commands"] --> B["Current Commands"]
    A --> C["Legacy PyTorch Commands"]
    
    B --> B1["sparseml.image_classification.train"]
    B --> B2["sparseml.image_classification.export_onnx"]
    
    C --> C1["sparseml.pytorch.image_classification.train"]
    C --> C2["sparseml.pytorch.image_classification.export_onnx"]
    C --> C3["sparseml.pytorch.image_classification.lr_analysis"]
    C --> C4["sparseml.pytorch.image_classification.pr_sensitivity"]
    
    B1 --> B1T["sparseml.pytorch.torchvision.train:cli"]
    B2 --> B2T["sparseml.pytorch.torchvision.export_onnx:main"]
    
    C1 --> C1T["sparseml.pytorch.image_classification.train:main"]
    C2 --> C2T["sparseml.pytorch.image_classification.export:main"]
    C3 --> C3T["sparseml.pytorch.image_classification.lr_analysis:main"]
    C4 --> C4T["sparseml.pytorch.image_classification.pr_sensitivity:main"]
```

**Sources:** [setup.py:233-253]()

### Object Detection - YOLOv5

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.yolov5.export_onnx` | `sparseml.yolov5.scripts` | `export` | Export YOLOv5 to ONNX |
| `sparseml.yolov5.train` | `sparseml.yolov5.scripts` | `train` | Train YOLOv5 models |
| `sparseml.yolov5.validation` | `sparseml.yolov5.scripts` | `val` | Validate YOLOv5 models |

**Sources:** [setup.py:257-263]()

### Instance Segmentation - YOLACT

The YOLACT commands use a dynamic naming pattern:

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.yolact.export_onnx` | `sparseml.yolact.scripts` | `export` | Export YOLACT to ONNX |
| `sparseml.yolact.train` | `sparseml.yolact.scripts` | `train` | Train YOLACT models |
| `sparseml.yolact.validation` | `sparseml.yolact.scripts` | `val` | Validate YOLACT models |
| `sparseml.yolact.download` | `sparseml.yolact.scripts` | `download` | Download YOLACT assets |

**Sources:** [setup.py:267-277]()

### Ultralytics/YOLOv8

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.ultralytics.train` | `sparseml.yolov8.train` | `main` | Train YOLOv8 models |
| `sparseml.ultralytics.val` | `sparseml.yolov8.val` | `main` | Validate YOLOv8 models |
| `sparseml.ultralytics.export_onnx` | `sparseml.yolov8.export` | `main` | Export YOLOv8 to ONNX |

**Sources:** [setup.py:294-300]()

## Specialized Commands

### Recipe Template Generation

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.recipe_template` | `sparseml.pytorch.recipe_template.cli` | `main` | Generate recipe templates |

### Pose Detection - OpenPifPaf

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.openpifpaf.train` | `sparseml.openpifpaf.train` | `main` | Train pose detection models |
| `sparseml.openpifpaf.export_onnx` | `sparseml.openpifpaf.export` | `main` | Export pose models to ONNX |

### Model Evaluation

| Command | Target Module | Function | Purpose |
|---------|---------------|----------|---------|
| `sparseml.evaluate` | `sparseml.evaluation.cli` | `main` | Universal model evaluation |

**Sources:** [setup.py:281-305]()

## Command Registration Patterns

```mermaid
graph TD
    A["Entry Point Patterns"] --> B["Direct Function Mapping"]
    A --> C["Loop-Generated Commands"]
    A --> D["Dynamic Naming"]
    
    B --> B1["command=module.function:entrypoint"]
    
    C --> C1["for task in tasks:"]
    C1 --> C2["generate command variants"]
    
    D --> D1["f'{prefix}.{suffix}={module}:{function}'"]
    
    E["Registration Examples"] --> E1["Single: sparseml.export=sparseml.export.export:main"]
    E --> E2["Loop: sparseml.transformers.{task}=sparseml.transformers.{task}:main"]
    E --> E3["Dynamic: f'{yolact_top_level_callable}.train={yolact_scripts_path}:train'"]
```

The command registration system uses three main patterns:

1. **Direct Mapping**: Simple one-to-one command to module mapping
2. **Loop Generation**: Automated generation of similar commands for multiple tasks
3. **Dynamic Naming**: Using f-strings and variables for consistent naming patterns

**Sources:** [setup.py:188-307]()

## Installation and Availability

These CLI commands become available after installing SparseML with appropriate extras:

```bash
# Basic installation provides core commands
pip install sparseml

# Framework-specific extras enable additional commands
pip install sparseml[transformers]  # Enables transformers commands
pip install sparseml[torchvision]   # Enables image classification commands
pip install sparseml[ultralytics]   # Enables YOLOv8 commands
```

The entry points are automatically registered during package installation through the setuptools mechanism, making them available as system-wide commands.

**Sources:** [setup.py:165-185](), [setup.py:337]()

---

# Page: Sparsification Techniques

# Sparsification Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/onnx/optim/__init__.py](src/sparseml/onnx/optim/__init__.py)
- [src/sparseml/onnx/optim/structured_pruning.py](src/sparseml/onnx/optim/structured_pruning.py)
- [src/sparseml/pytorch/optim/__init__.py](src/sparseml/pytorch/optim/__init__.py)
- [src/sparseml/pytorch/optim/mask_creator_pruning.py](src/sparseml/pytorch/optim/mask_creator_pruning.py)
- [src/sparseml/pytorch/optim/mask_pruning.py](src/sparseml/pytorch/optim/mask_pruning.py)
- [src/sparseml/pytorch/optim/mask_pruning_scorer.py](src/sparseml/pytorch/optim/mask_pruning_scorer.py)
- [tests/sparseml/pytorch/optim/test_mask_creator_pruning.py](tests/sparseml/pytorch/optim/test_mask_creator_pruning.py)
- [tests/sparseml/pytorch/optim/test_mask_pruning.py](tests/sparseml/pytorch/optim/test_mask_pruning.py)
- [tests/sparseml/pytorch/optim/test_mask_pruning_scorer.py](tests/sparseml/pytorch/optim/test_mask_pruning_scorer.py)

</details>



This document provides an overview of the sparsification and optimization techniques supported by SparseML. These techniques are used to compress and optimize neural networks through various methods including pruning, quantization, and advanced optimization algorithms.

For detailed information about specific pruning methods and implementations, see [Pruning Techniques](#4.1). For quantization workflows and methods, see [Quantization Techniques](#4.2). For advanced techniques like OBCQ and SparseGPT, see [Advanced Optimization Methods](#4.3). For information about how these techniques are integrated into training workflows, see [Modifier System and Lifecycle](#3.2).

## Supported Optimization Categories

SparseML supports three main categories of neural network optimization techniques, each targeting different aspects of model compression and acceleration:

```mermaid
graph TB
    A["SparseML Sparsification Techniques"]
    
    B["Pruning Techniques"]
    C["Quantization Techniques"] 
    D["Advanced Optimization Methods"]
    
    A --> B
    A --> C
    A --> D
    
    B --> E["Unstructured Pruning"]
    B --> F["Structured Pruning"]
    B --> G["Semi-Structured Pruning"]
    
    E --> H["Magnitude-based"]
    E --> I["Movement-based"]
    
    F --> J["Channel Pruning"]
    F --> K["Filter Pruning"]
    
    G --> L["Block Pruning"]
    G --> M["N:M Sparsity"]
    
    C --> N["Post-Training Quantization"]
    C --> O["Quantization-Aware Training"]
    
    D --> P["OBCQ"]
    D --> Q["WANDA"]
    D --> R["SparseGPT"]
```

**Sources:** [src/sparseml/pytorch/optim/mask_creator_pruning.py:32-39](), [src/sparseml/pytorch/optim/mask_pruning_scorer.py:33-39]()

## Pruning Techniques Architecture

The pruning system in SparseML is built around a modular architecture that separates mask creation, parameter scoring, and mask application:

```mermaid
graph TB
    subgraph "Pruning System Core Classes"
        A["ModuleParamPruningMask"]
        B["PruningMaskCreator"]
        C["PruningParamsScorer"]
    end
    
    subgraph "Mask Creators"
        D["UnstructuredPruningMaskCreator"]
        E["GroupedPruningMaskCreator"]
        F["DimensionSparsityMaskCreator"]
        G["BlockPruningMaskCreator"]
        H["FourBlockMaskCreator"]
    end
    
    subgraph "Parameter Scorers"
        I["MagnitudePruningParamsScorer"]
        J["MovementPruningParamsScorer"]
    end
    
    B --> D
    B --> E
    E --> F
    E --> G
    E --> H
    
    C --> I
    C --> J
    
    A --> B
    A --> C
    
    A --> K["PyTorch Module Parameters"]
    A --> L["Forward/Backward Hooks"]
    A --> M["Gradient Tracking"]
```

**Sources:** [src/sparseml/pytorch/optim/mask_pruning.py:44-127](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:42-91](), [src/sparseml/pytorch/optim/mask_pruning_scorer.py:42-108]()

### Mask Creation Strategies

The framework supports multiple sparsity patterns through different mask creators:

| Mask Creator | Pattern Type | Use Case | Key Parameters |
|--------------|--------------|-----------|----------------|
| `UnstructuredPruningMaskCreator` | Element-wise | General pruning | `sparsity`, `global_sparsity` |
| `DimensionSparsityMaskCreator` | Channel/Filter | Structured pruning | `dim`, `grouping_fn_name` |
| `BlockPruningMaskCreator` | Block-based | Semi-structured | `block_shape` |
| `FourBlockMaskCreator` | 2:4 sparsity | Hardware-optimized | `grouping_fn_name` |

**Sources:** [src/sparseml/pytorch/optim/mask_creator_pruning.py:93-260](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:400-649](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:652-771](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:773-853]()

### Parameter Scoring Methods

Two primary scoring methods are available for determining which weights to prune:

```mermaid
graph LR
    A["Parameter Scoring"]
    
    B["MagnitudePruningParamsScorer"]
    C["MovementPruningParamsScorer"]
    
    A --> B
    A --> C
    
    B --> D["torch.abs(param.data)"]
    C --> E["sum(-1.0 * W * dL/dW)"]
    
    B --> F["Static Scoring"]
    C --> G["Dynamic Scoring"]
    C --> H["Weight Reintroduction"]
```

**Sources:** [src/sparseml/pytorch/optim/mask_pruning_scorer.py:160-180](), [src/sparseml/pytorch/optim/mask_pruning_scorer.py:182-278]()

## Quantization Techniques

SparseML supports both post-training quantization (PTQ) and quantization-aware training (QAT) workflows. The quantization system integrates with the ONNX export pipeline to produce deployment-ready quantized models.

```mermaid
graph TB
    A["Quantization Workflows"]
    
    B["Post-Training Quantization"]
    C["Quantization-Aware Training"]
    
    A --> B
    A --> C
    
    B --> D["Static Quantization"]
    B --> E["Dynamic Quantization"]
    
    C --> F["QAT Modifiers"]
    C --> G["Fake Quantization"]
    
    D --> H["Calibration Dataset"]
    E --> I["Runtime Quantization"]
    
    F --> J["Training Integration"]
    G --> K["Gradient Flow"]
    
    H --> L["ONNX Export"]
    I --> L
    J --> L
    K --> L
```

**Sources:** Based on architecture diagrams and modifier system design

## Advanced Optimization Methods

SparseML implements cutting-edge optimization techniques that go beyond traditional pruning and quantization:

| Method | Type | Target Use Case | Key Features |
|--------|------|-----------------|--------------|
| OBCQ | One-shot pruning | Large language models | Optimal Brain Compression |
| WANDA | Weight-based pruning | Transformer models | Magnitude and activation aware |
| SparseGPT | Structured pruning | GPT-family models | Layer-wise reconstruction |

These methods are particularly effective for large language models and transformer architectures where traditional pruning methods may be less effective.

**Sources:** Based on table of contents structure indicating advanced methods support

## Framework Integration

The sparsification techniques integrate with SparseML's modifier system and support multiple ML frameworks:

```mermaid
graph TB
    subgraph "Framework Support"
        A["PyTorch"]
        B["Transformers"]
        C["ONNX"]
    end
    
    subgraph "Sparsification Techniques"
        D["Pruning"]
        E["Quantization"]
        F["Advanced Methods"]
    end
    
    subgraph "Integration Layer"
        G["ScheduledModifierManager"]
        H["Recipe System"]
        I["Framework Adapters"]
    end
    
    A --> I
    B --> I
    C --> I
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    I --> G
    
    H --> J["YAML Recipe Files"]
    G --> K["Training Workflows"]
    I --> L["Export Pipeline"]
```

**Sources:** [src/sparseml/pytorch/optim/__init__.py:15-37](), [src/sparseml/onnx/optim/__init__.py:15-25]()

## Global vs. Local Sparsity

SparseML supports both global and local sparsity application strategies:

- **Local Sparsity**: Each layer is pruned to the target sparsity level independently
- **Global Sparsity**: Sparsity is applied across all layers to achieve the target average sparsity with optimal weight selection

The `global_sparsity` parameter in mask creators controls this behavior, with global sparsity providing better optimization at the cost of uneven layer-wise sparsity distribution.

**Sources:** [src/sparseml/pytorch/optim/mask_creator_pruning.py:118-194](), [src/sparseml/pytorch/optim/mask_pruning.py:62-67]()

---

# Page: Pruning Techniques

# Pruning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/onnx/optim/__init__.py](src/sparseml/onnx/optim/__init__.py)
- [src/sparseml/onnx/optim/structured_pruning.py](src/sparseml/onnx/optim/structured_pruning.py)
- [src/sparseml/pytorch/optim/__init__.py](src/sparseml/pytorch/optim/__init__.py)
- [src/sparseml/pytorch/optim/mask_creator_pruning.py](src/sparseml/pytorch/optim/mask_creator_pruning.py)
- [src/sparseml/pytorch/optim/mask_pruning.py](src/sparseml/pytorch/optim/mask_pruning.py)
- [src/sparseml/pytorch/optim/mask_pruning_scorer.py](src/sparseml/pytorch/optim/mask_pruning_scorer.py)
- [src/sparseml/pytorch/sparsification/__init__.py](src/sparseml/pytorch/sparsification/__init__.py)
- [src/sparseml/pytorch/sparsification/pruning/__init__.py](src/sparseml/pytorch/sparsification/pruning/__init__.py)
- [src/sparseml/pytorch/sparsification/pruning/mask_creator.py](src/sparseml/pytorch/sparsification/pruning/mask_creator.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_acdc.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_acdc.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_constant.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_constant.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_layer.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_layer.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_magnitude.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_magnitude.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_mfac.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_mfac.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_movement.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_movement.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_structured.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_structured.py)
- [src/sparseml/pytorch/sparsification/pruning/scorer.py](src/sparseml/pytorch/sparsification/pruning/scorer.py)
- [src/sparseml/tensorflow_v1/optim/modifier.py](src/sparseml/tensorflow_v1/optim/modifier.py)
- [tests/sparseml/pytorch/optim/test_mask_creator_pruning.py](tests/sparseml/pytorch/optim/test_mask_creator_pruning.py)
- [tests/sparseml/pytorch/optim/test_mask_pruning.py](tests/sparseml/pytorch/optim/test_mask_pruning.py)
- [tests/sparseml/pytorch/optim/test_mask_pruning_scorer.py](tests/sparseml/pytorch/optim/test_mask_pruning_scorer.py)
- [tests/sparseml/pytorch/sparsification/pruning/helpers.py](tests/sparseml/pytorch/sparsification/pruning/helpers.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_mask_creator.py](tests/sparseml/pytorch/sparsification/pruning/test_mask_creator.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_acdc.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_acdc.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_layer.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_layer.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_magnitude.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_magnitude.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_mfac.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_mfac.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_movement.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_movement.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_structured.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_structured.py)

</details>



## Purpose and Scope

This document covers SparseML's comprehensive pruning system for neural network optimization. Pruning removes redundant weights from models to reduce size and increase inference speed while maintaining accuracy. The system supports multiple pruning algorithms, mask creation strategies, and parameter scoring methods across structured and unstructured sparsity patterns.

For quantization techniques, see [4.2 Quantization Techniques](#4.2). For advanced optimization methods like OBCQ and WANDA, see [4.3 Advanced Optimization Methods](#4.3).

## Pruning System Architecture

SparseML's pruning system follows a modular architecture built around modifiers, mask creators, and parameter scorers. The core lifecycle flows from initialization through scheduled updates to finalization.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Base Classes"
        BPM["BasePruningModifier"]
        BGPM["BaseGradualPruningModifier"]
        PPS["PruningParamsScorer"]
        PMC["PruningMaskCreator"]
    end
    
    subgraph "Concrete Modifiers"
        MPM["MagnitudePruningModifier"]
        MFAC["MFACPruningModifier"]
        ACDC["ACDCPruningModifier"]
        MovePM["MovementPruningModifier"]
        SPM["StructuredPruningModifier"]
    end
    
    subgraph "Mask Creators"
        UMC["UnstructuredPruningMaskCreator"]
        FBM["FourBlockMaskCreator"]
        BMC["BlockMaskCreator"]
        NMMC["NMPruningMaskCreator"]
    end
    
    subgraph "Parameter Scorers"
        MPS["MagnitudePruningParamsScorer"]
        MovePPS["MovementPruningParamsScorer"]
        MFACPS["MFACPruningParamsScorer"]
    end
    
    subgraph "Mask Management"
        MPPM["ModuleParamPruningMask"]
        MPA["ModulePruningAnalyzer"]
    end
    
    BPM --> BGPM
    BGPM --> MPM
    BGPM --> MFAC
    BGPM --> ACDC
    BGPM --> MovePM
    BGPM --> SPM
    
    BPM --> PMC
    PMC --> UMC
    PMC --> FBM
    PMC --> BMC
    PMC --> NMMC
    
    PPS --> MPS
    PPS --> MovePPS
    PPS --> MFACPS
    
    MPM --> MPPM
    MPPM --> MPA
    
    MPM -.-> UMC
    MPM -.-> MPS
    MFAC -.-> UMC
    MFAC -.-> MFACPS
```

**Sources:** [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py:61-116](), [src/sparseml/pytorch/sparsification/pruning/mask_creator.py:42-73](), [src/sparseml/pytorch/sparsification/pruning/scorer.py:35-93]()

### Modifier Lifecycle

The pruning system follows a well-defined lifecycle managed by the `ScheduledModifierManager`:

```mermaid
graph TD
    A["initialize()"] --> B["_create_named_layers_and_params()"]
    B --> C["_get_mask_creator()"]
    C --> D["_get_scorer()"]
    D --> E["ModuleParamPruningMask()"]
    E --> F["initialize_extras()"]
    
    F --> G["Training Loop"]
    G --> H["update()"]
    H --> I["get_applied_sparsity_for_epoch()"]
    I --> J["check_mask_update()"]
    J --> K["module_masks.update_param_masks()"]
    
    K --> L["optimizer_pre_step()"]
    L --> M["optimizer.step()"]
    M --> N["optimizer_post_step()"]
    N --> O["module_masks.apply()"]
    
    O --> P{Continue?}
    P -->|Yes| G
    P -->|No| Q["finalize()"]
    Q --> R["pruning_end()"]
```

**Sources:** [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py:282-339](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py:341-395]()

## Pruning Algorithms

SparseML provides multiple pruning algorithms, each with specific strengths for different use cases.

### Algorithm Categories

| Algorithm | Class | Scoring Method | Structure Support | Key Features |
|-----------|-------|----------------|-------------------|--------------|
| Magnitude | `MagnitudePruningModifier` | Weight magnitude | Unstructured, Block | Standard baseline pruning |
| Global Magnitude | `GlobalMagnitudePruningModifier` | Weight magnitude | Unstructured, Block | Cross-layer magnitude ranking |
| Movement | `MovementPruningModifier` | Weight × gradient | Unstructured | Dynamic weight reintroduction |
| M-FAC | `MFACPruningModifier` | Optimal Brain Surgeon | Unstructured | Second-order optimization |
| AC/DC | `ACDCPruningModifier` | Weight magnitude | Unstructured, Block | Alternating compression phases |
| Structured | `StructuredPruningModifier` | Channel/filter norms | Channel, Filter | Hardware-friendly sparsity |

**Sources:** [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_magnitude.py:64-208](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_movement.py:40-86](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_mfac.py:61-137]()

### Gradual vs Constant Pruning

Most algorithms extend `BaseGradualPruningModifier` for progressive sparsity increases:

```mermaid
graph LR
    A["init_sparsity"] --> B["Interpolation Function"]
    B --> C["final_sparsity"]
    C --> D["Applied over epochs"]
    
    subgraph "Interpolation Types"
        E["linear"]
        F["cubic"] 
        G["inverse_cubic"]
    end
    
    B --> E
    B --> F
    B --> G
```

The `ConstantPruningModifier` maintains existing sparsity patterns for transfer learning scenarios.

**Sources:** [src/sparseml/sparsification/modifier_pruning.py:1-100](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_constant.py:69-169]()

## Mask Creation Strategies

Mask creators determine which weights to prune based on parameter scores. Different strategies support various sparsity patterns.

### Mask Creator Hierarchy

```mermaid
graph TB
    PMC["PruningMaskCreator<br/>(Abstract Base)"]
    
    subgraph "Unstructured"
        UMC["UnstructuredPruningMaskCreator"]
    end
    
    subgraph "Grouped/Structured"
        GPMC["GroupedPruningMaskCreator<br/>(Abstract)"]
        FBM["FourBlockMaskCreator"]
        BMC["BlockMaskCreator"]
        NMMC["NMPruningMaskCreator"]
    end
    
    PMC --> UMC
    PMC --> GPMC
    GPMC --> FBM
    GPMC --> BMC
    GPMC --> NMMC
    
    UMC --> |"create_sparsity_masks()"| M1["Element-wise masking"]
    FBM --> |"group_tensor()"| M2["4:N structured blocks"]
    BMC --> |"group_tensor()"| M3["Custom block shapes"]
    NMMC --> |"create_sparsity_masks()"| M4["N:M sparsity patterns"]
```

**Sources:** [src/sparseml/pytorch/sparsification/pruning/mask_creator.py:42-73](), [src/sparseml/pytorch/sparsification/pruning/mask_creator.py:375-476](), [src/sparseml/pytorch/sparsification/pruning/mask_creator.py:582-650]()

### Mask Types Configuration

Mask types are specified via string identifiers or custom objects:

- `"unstructured"`: Element-wise pruning via `UnstructuredPruningMaskCreator`
- `"block4"` or `[1, 4]`: 4-block pruning via `FourBlockMaskCreator` 
- `[N, M]`: Custom block shapes via `BlockMaskCreator`
- `"2:4"`: N:M sparsity via `NMPruningMaskCreator`

The `get_mask_creator_default()` function handles string-to-class mapping.

**Sources:** [src/sparseml/pytorch/sparsification/pruning/mask_creator.py:694-753]()

## Parameter Scoring Methods

Parameter scorers evaluate which weights should be pruned. Different scoring methods capture various aspects of parameter importance.

### Scoring Algorithm Components

```mermaid
graph TB
    subgraph "Base Scorer Classes"
        PPS["PruningParamsScorer"]
        PPGS["PruningParamsGradScorer"]
    end
    
    subgraph "Concrete Scorers"
        MPS["MagnitudePruningParamsScorer"]
        MovePPS["MovementPruningParamsScorer"] 
        MFACPS["MFACPruningParamsScorer"]
    end
    
    subgraph "Scoring Methods"
        SM1["score_parameters()"]
        SM2["pre_optim_step_update()"]
        SM3["mask_update()"]
    end
    
    PPS --> PPGS
    PPS --> MPS
    PPGS --> MovePPS
    PPGS --> MFACPS
    
    MPS --> SM1
    MovePPS --> SM1
    MovePPS --> SM2
    MFACPS --> SM1
    MFACPS --> SM2
    MFACPS --> SM3
    
    SM1 --> |"torch.abs(param.data)"| A1["Magnitude Scores"]
    SM1 --> |"movement_scores"| A2["Movement Scores"]
    SM1 --> |"W²/(2*diag(H⁻¹))"| A3["M-FAC Scores"]
```

**Sources:** [src/sparseml/pytorch/sparsification/pruning/scorer.py:35-93](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_magnitude.py:49-62](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_movement.py:133-235]()

### Gradient-Based Scoring

Gradient-based scorers like `MovementPruningParamsScorer` and `MFACPruningParamsScorer` extend `PruningParamsGradScorer` to handle distributed training and gradient collection:

- **Movement Scoring**: Accumulates `movement_score = sum(-1.0 * W * dL/dW)` over training
- **M-FAC Scoring**: Uses Fisher Information Matrix approximation for optimal weight perturbations

**Sources:** [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_movement.py:182-235](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_mfac.py:370-655]()

## Advanced Features

### M-FAC Pruning Implementation

M-FAC (Matrix-Free Approximate Curvature) implements optimal brain surgeon framework with Fisher Information Matrix approximation:

```mermaid
graph TB
    subgraph "M-FAC Components"
        MFACMod["MFACPruningModifier"]
        MFACScorer["MFACPruningParamsScorer"]
        FisherInv["FisherInverse classes"]
    end
    
    subgraph "Fisher Inverse Implementations"
        FIF["FisherInverseFast"]
        FIFB["FisherInverseFastBlock"]
        FIFPS["FisherInverseFastPageSwap"]
    end
    
    subgraph "Key Operations"
        GC["Gradient Collection"]
        HI["Hessian Inverse Approx"]
        WP["Weight Perturbation"]
    end
    
    MFACMod --> MFACScorer
    MFACScorer --> FisherInv
    FisherInv --> FIF
    FisherInv --> FIFB
    FisherInv --> FIFPS
    
    MFACScorer --> GC
    GC --> HI
    HI --> WP
```

The implementation supports memory optimization through block computation and device distribution.

**Sources:** [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_mfac.py:657-1000](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_mfac.py:684-748]()

### Global vs Layer-wise Sparsity

The system supports both global and layer-wise sparsity enforcement:

- **Layer-wise**: Each layer reaches target sparsity independently
- **Global**: Sparsity averaged across all layers, allowing natural distribution

Global sparsity is enabled via the `global_sparsity` parameter and implemented in mask creators' `create_sparsity_masks()` method.

**Sources:** [src/sparseml/pytorch/sparsification/pruning/mask_creator.py:114-124](), [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py:225-230]()

### Weight Reintroduction

Movement pruning supports weight reintroduction through the `allow_reintroduction` mechanism, where gradients flow to pruned weights enabling dynamic mask updates.

**Sources:** [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_base.py:262-267](), [src/sparseml/pytorch/optim/mask_pruning.py:125-127]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/pytorch/sparsification/modifier.py](src/sparseml/pytorch/sparsification/modifier.py)
- [src/sparseml/pytorch/sparsification/quantization/__init__.py](src/sparseml/pytorch/sparsification/quantization/__init__.py)
- [src/sparseml/pytorch/sparsification/quantization/constants.py](src/sparseml/pytorch/sparsification/quantization/constants.py)
- [src/sparseml/pytorch/sparsification/quantization/helpers.py](src/sparseml/pytorch/sparsification/quantization/helpers.py)
- [src/sparseml/pytorch/sparsification/quantization/legacy_modifier_quantization.py](src/sparseml/pytorch/sparsification/quantization/legacy_modifier_quantization.py)
- [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py](src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py)
- [src/sparseml/pytorch/sparsification/quantization/quantize.py](src/sparseml/pytorch/sparsification/quantization/quantize.py)
- [src/sparseml/pytorch/sparsification/quantization/quantize_qat_export.py](src/sparseml/pytorch/sparsification/quantization/quantize_qat_export.py)
- [tests/sparseml/pytorch/helpers.py](tests/sparseml/pytorch/helpers.py)
- [tests/sparseml/pytorch/sparsification/quantization/test_helpers.py](tests/sparseml/pytorch/sparsification/quantization/test_helpers.py)
- [tests/sparseml/pytorch/sparsification/quantization/test_modifier_quantization.py](tests/sparseml/pytorch/sparsification/quantization/test_modifier_quantization.py)

</details>



This document covers the quantization optimization methods available in SparseML, including Quantization Aware Training (QAT), Post-Training Quantization (PTQ), and ONNX export with quantization support. For general information about the modifier system and recipe management, see [Modifier System and Lifecycle](#3.2). For ONNX export capabilities, see [ONNX Export System](#6.1).

## Overview

SparseML provides comprehensive quantization support through a modifier-based architecture that enables both training-time and post-training quantization workflows. The system supports multiple quantization schemes, hardware-specific configurations, and seamless integration with ONNX export pipelines.

The quantization implementation centers around the `QuantizationModifier` class, which orchestrates quantization-aware training by injecting fake quantization operations into PyTorch models. The system supports various quantization configurations through the `QuantizationScheme` framework and provides specialized export utilities for converting QAT models to optimized ONNX graphs.

Sources: [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py:93-155](), [src/sparseml/pytorch/sparsification/quantization/quantize_qat_export.py:15-18]()

## Quantization Modifier Architecture

```mermaid
graph TB
    subgraph "Recipe System"
        A["QuantizationModifier"]
        B["QuantizationScheme"]
        C["scheme_overrides"]
    end
    
    subgraph "Core Quantization"
        D["set_quantization_schemes"]
        E["convert_module_qat_from_schemes"]
        F["QATWrapper"]
        G["FakeQuantize modules"]
    end
    
    subgraph "Model Preparation"
        H["fuse_module_conv_bn_relus"]
        I["configure_module_bn_wrappers"]
        J["prepare_embeddings_qat"]
    end
    
    subgraph "Training Control"
        K["freeze_bn_stats"]
        L["disable_observer"]
        M["calibration"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    
    style A fill:#e1f5fe
    style D fill:#f3e5f5
    style E fill:#f3e5f5
```

**QuantizationModifier Workflow**

The `QuantizationModifier` implements the primary interface for applying quantization to PyTorch models. It follows a structured lifecycle that includes model preparation, quantization scheme application, and training control.

Sources: [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py:492-517](), [src/sparseml/pytorch/sparsification/quantization/quantize.py:116-172]()

## Quantization Aware Training (QAT) Implementation

```mermaid
graph LR
    subgraph "Model Preparation"
        A["Original Model"]
        B["fuse_module_conv_bn_relus"]
        C["Fused Model"]
    end
    
    subgraph "Scheme Application"
        D["set_quantization_schemes"]
        E["Module.quantization_scheme"]
        F["qconfig assignment"]
    end
    
    subgraph "QAT Conversion"
        G["convert_module_qat_from_schemes"]
        H["add_input_activation_quant_wrappers"]
        I["torch_quantization.convert"]
        J["add_output_activation_observers"]
    end
    
    subgraph "Final QAT Model"
        K["FakeQuantize modules"]
        L["QuantWrapper layers"]
        M["Observer hooks"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    J --> L
    J --> M
```

**QAT Training Pipeline**

The QAT implementation uses PyTorch's native quantization infrastructure, enhanced with SparseML-specific configuration and control mechanisms. The process begins with model fusion, applies quantization schemes, and converts modules to their QAT equivalents with `FakeQuantize` operations.

The `QATWrapper` class provides a mechanism for quantizing arbitrary functions or modules that don't have built-in QAT support, such as custom operations like matrix multiplication.

Sources: [src/sparseml/pytorch/sparsification/quantization/quantize.py:303-341](), [src/sparseml/pytorch/sparsification/quantization/helpers.py:182-234]()

## Quantization Schemes and Configuration

| Configuration Property | Purpose | Default Value |
|------------------------|---------|---------------|
| `input_activations` | Quantization settings for layer inputs | `QuantizationArgs()` |
| `output_activations` | Quantization settings for layer outputs | `QuantizationArgs()` |
| `weights` | Quantization settings for model weights | `QuantizationArgs()` |
| `target_hardware` | Hardware-specific optimizations | `"default"` |

The quantization scheme system provides flexible configuration through the `QuantizationScheme` class, which defines quantization parameters for different tensor types. Schemes can be overridden on a per-module basis using `scheme_overrides` in the modifier configuration.

**QConfigProperties Structure**

The `QConfigProperties` dataclass encapsulates the detailed quantization settings:

- `symmetric_activations/weights`: Control symmetric vs asymmetric quantization ranges
- `activation_dtype/weight_dtype`: Specify quantized data types (`torch.quint8`, `torch.qint8`)
- `activation_bits/weight_bits`: Define quantization bit-width (typically 8 bits)
- `activation_strategy/weight_strategy`: Choose tensor-wise or channel-wise quantization
- `reduce_range`: Reduce quantization range by one bit for hardware compatibility

Sources: [src/sparseml/pytorch/sparsification/quantization/helpers.py:116-180](), [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py:214-251]()

## ONNX Export with Quantization

```mermaid
graph TB
    subgraph "QAT Model Input"
        A["PyTorch QAT Model"]
        B["FakeQuantize modules"]
        C["Quantization parameters"]
    end
    
    subgraph "ONNX Conversion"
        D["quantize_torch_qat_export"]
        E["_convert_quantizable_conv"]
        F["_convert_quantizable_matmul"]
        G["_fold_qat_conv_bns"]
    end
    
    subgraph "Graph Optimizations"
        H["delete_quant_node"]
        I["_fold_relu_quants"]
        J["_delete_repeated_qat_blocks"]
        K["_convert_signed_to_unsigned"]
    end
    
    subgraph "Quantized ONNX Output"
        L["QLinearConv nodes"]
        M["QLinearMatMul nodes"]
        N["Optimized graph"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    K --> M
    K --> N
```

**QAT to ONNX Conversion Process**

The `quantize_torch_qat_export` function orchestrates the conversion of QAT models to optimized ONNX graphs. This process involves several key transformations:

1. **Operator Conversion**: Converts `Conv + FakeQuantize` patterns to `QLinearConv` operators
2. **MatMul Handling**: Transforms quantized matrix multiplications to `QLinearMatMul` or `MatMulInteger` operators
3. **Graph Optimization**: Removes redundant quantization blocks and folds batch normalization
4. **Data Type Standardization**: Converts signed integer formats to unsigned for consistency

**Quantization Parameter Extraction**

The `get_quantization_params` function extracts scale and zero-point values from ONNX quantization nodes, enabling proper conversion of fake quantization operations to their quantized equivalents.

Sources: [src/sparseml/pytorch/sparsification/quantization/quantize_qat_export.py:77-121](), [src/sparseml/pytorch/sparsification/quantization/quantize_qat_export.py:362-449]()

## Specialized Quantization Features

**Embedding Quantization**

The `prepare_embeddings_qat` function enables quantization of embedding layers using fake quantization on the embedding weights. This is particularly important for transformer models where embeddings represent a significant portion of model parameters.

**Custom Module Support via QATWrapper**

The `QATWrapper` class enables quantization of arbitrary PyTorch modules or functions that don't have native QAT support. It wraps the target operation with configurable input and output quantization stubs.

**Batch Normalization Handling**

Special handling for batch normalization includes:
- `configure_module_bn_wrappers`: Wraps unfused BN modules to enable freezing
- `freeze_bn_stats`: Stops tracking of batch norm statistics during later QAT phases
- Automatic fusion with convolution layers when possible

**TensorRT Compatibility**

The system includes specific configurations for TensorRT deployment:
- Symmetric quantization enforcement for activations
- Disabled activation quantization for certain layer types
- Specialized graph patterns optimized for TensorRT inference

Sources: [src/sparseml/pytorch/sparsification/quantization/helpers.py:688-712](), [src/sparseml/pytorch/sparsification/quantization/helpers.py:431-448](), [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py:606-614]()

## Training Control and Observer Management

**Observer Lifecycle Management**

The quantization system provides fine-grained control over the quantization training process:

- `disable_quantization_observer_epoch`: Freezes quantization parameters at a specified epoch
- `freeze_bn_stats_epoch`: Stops batch normalization statistics updates
- Calibration support for post-training quantization scenarios

**Calibration Support**

The modifier supports optional calibration phases using provided data loaders:
- `num_calibration_steps`: Controls calibration duration
- `calibration_dataloader`: Provides calibration data
- `calibration_function`: Custom forward pass function for calibration

This calibration capability enables post-training quantization workflows where models are quantized without requiring full retraining.

Sources: [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py:534-581](), [src/sparseml/pytorch/sparsification/quantization/modifier_quantization.py:469-476]()

---

# Page: Advanced Optimization Methods

# Advanced Optimization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/core/model/base.py](src/sparseml/core/model/base.py)
- [src/sparseml/core/model/pytorch.py](src/sparseml/core/model/pytorch.py)
- [src/sparseml/modifiers/obcq/base.py](src/sparseml/modifiers/obcq/base.py)
- [src/sparseml/modifiers/obcq/pytorch.py](src/sparseml/modifiers/obcq/pytorch.py)
- [src/sparseml/modifiers/obcq/utils/helpers.py](src/sparseml/modifiers/obcq/utils/helpers.py)
- [src/sparseml/modifiers/pruning/wanda/base.py](src/sparseml/modifiers/pruning/wanda/base.py)
- [src/sparseml/modifiers/pruning/wanda/pytorch.py](src/sparseml/modifiers/pruning/wanda/pytorch.py)
- [src/sparseml/transformers/sparsification/obcq/example.yaml](src/sparseml/transformers/sparsification/obcq/example.yaml)
- [src/sparseml/transformers/sparsification/obcq/example_llama.yaml](src/sparseml/transformers/sparsification/obcq/example_llama.yaml)
- [src/sparseml/transformers/sparsification/obcq/utils/helpers.py](src/sparseml/transformers/sparsification/obcq/utils/helpers.py)
- [src/sparseml/utils/pytorch/module.py](src/sparseml/utils/pytorch/module.py)

</details>



This document covers SparseML's advanced one-shot optimization algorithms that compress neural networks without requiring retraining. These methods include SparseGPT, WANDA, and related techniques that leverage calibration data to optimize models while preserving accuracy.

For basic pruning and quantization techniques that operate during training, see [Pruning Techniques](#4.1) and [Quantization Techniques](#4.2). For information about the underlying modifier system architecture, see [Modifier System and Lifecycle](#3.2).

## Overview

SparseML implements several cutting-edge optimization algorithms that can compress pre-trained models in a single forward pass using calibration data. These methods are particularly valuable for optimizing large language models and other neural networks where retraining is computationally expensive.

The advanced optimization methods share a common architecture built around the `LayerCompressor` pattern and support both sequential and parallel processing modes. They can be combined with quantization techniques for comprehensive model optimization.

## Core Architecture

### Modifier Hierarchy

```mermaid
graph TD
    A["Modifier"] --> B["SparseGPTModifier"]
    A --> C["WandaPruningModifier"]
    B --> D["SparseGPTModifierPyTorch"]
    C --> E["WandaPruningModifierPyTorch"]
    
    F["LayerCompressor"] --> G["SparseGptWrapper"]
    F --> H["WandaWrapper"]
    
    D --> F
    E --> F
    
    I["ModifiableModel"] --> J["compressible_layers()"]
    J --> K["get_layers()"]
    K --> L["get_prunable_layers()"]
```

Sources: [src/sparseml/modifiers/obcq/base.py:25-129](), [src/sparseml/modifiers/pruning/wanda/base.py:26-105](), [src/sparseml/modifiers/obcq/pytorch.py:36-203](), [src/sparseml/modifiers/pruning/wanda/pytorch.py:34-194]()

### Processing Pipeline

```mermaid
flowchart TD
    A["on_initialize()"] --> B["initialize_compression()"]
    B --> C["compressible_layers()"]
    C --> D["LayerCompressor creation"]
    D --> E["pre_compress() setup"]
    
    E --> F["apply_compression()"]
    F --> G["run_calibration_forward()"]
    G --> H["compress() per layer"]
    H --> I["post_compress()"]
    I --> J["revert_layer_wrappers()"]
    
    K["sequential_update=True"] --> L["One forward pass per layer"]
    M["sequential_update=False"] --> N["Single forward pass for all layers"]
    
    F --> K
    F --> M
```

Sources: [src/sparseml/modifiers/obcq/pytorch.py:67-93](), [src/sparseml/modifiers/pruning/wanda/pytorch.py:66-85]()

## SparseGPT Algorithm

### Implementation Details

The `SparseGPTModifierPyTorch` class implements the SparseGPT algorithm for one-shot neural network pruning. It operates by solving an optimization problem that minimizes the reconstruction error when removing weights.

**Key Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `sparsity` | `float` | Target sparsity level (0.0-1.0) |
| `mask_structure` | `str` | Structured pruning pattern (e.g., "2:4") |
| `block_size` | `int` | Column block size for processing |
| `dampening_frac` | `float` | Hessian dampening factor |
| `sequential_update` | `bool` | Layer-by-layer vs. parallel processing |
| `preserve_sparsity_mask` | `bool` | Maintain existing sparsity patterns |

### Core Processing Logic

```mermaid
graph TD
    A["initialize_compression()"] --> B["_infer_mask_block_size()"]
    B --> C["_validate_layerwise_sparsity()"]
    C --> D["Create LayerCompressor instances"]
    
    D --> E["SparseGptWrapper creation"]
    E --> F["_pruning_arguments()"]
    F --> G["sparsity, prunen_, prunem_, blocksize, percdamp"]
    
    H["apply_compression()"] --> I["run_calibration_forward()"]
    I --> J["layer_compressor.compress()"]
    J --> K["torch.cuda.empty_cache()"]
```

Sources: [src/sparseml/modifiers/obcq/pytorch.py:95-136](), [src/sparseml/modifiers/obcq/pytorch.py:182-196]()

### OWL Sparsity Profile Support

The SparseGPT implementation supports Outlier Weighted Layerwise (OWL) sparsity, which automatically determines layer-wise sparsity levels based on weight importance scores.

```mermaid
graph TD
    A["sparsity_profile='owl'"] --> B["_infer_layer_sparsity()"]
    B --> C["_get_activations()"]
    C --> D["Collect activation statistics"]
    D --> E["Calculate weight importance scores"]
    E --> F["m.weight.abs() * acts.unsqueeze(0)"]
    F --> G["Compute outlier ratios"]
    G --> H["Generate layer-wise sparsities"]
```

Sources: [src/sparseml/modifiers/obcq/pytorch.py:217-261](), [src/sparseml/modifiers/obcq/pytorch.py:264-295]()

## WANDA Algorithm

### Implementation Overview

The `WandaPruningModifierPyTorch` class implements the WANDA (Weighted Activation-based Neural Decomposition and Acceleration) pruning algorithm, which uses activation statistics to guide weight pruning decisions.

**Key Differences from SparseGPT:**

| Aspect | SparseGPT | WANDA |
|--------|-----------|--------|
| Optimization | Hessian-based reconstruction | Activation-weighted magnitude |
| Complexity | Higher computational cost | Lower computational overhead |
| Parameters | `block_size`, `dampening_frac` | Simpler parameter set |
| Wrapper Class | `SparseGptWrapper` | `WandaWrapper` |

### Processing Architecture

```mermaid
graph TD
    A["WandaPruningModifierPyTorch"] --> B["initialize_compression()"]
    B --> C["_infer_mask_block_size()"]
    C --> D["WandaWrapper creation"]
    
    E["_pruning_arguments()"] --> F["sparsity, prunen_, prunem_"]
    F --> G["LayerCompressor(WandaWrapper)"]
    
    H["apply_compression()"] --> I["Sequential or Parallel Mode"]
    I --> J["layer_compressor.compress()"]
    J --> K["Weight pruning based on activation statistics"]
```

Sources: [src/sparseml/modifiers/pruning/wanda/pytorch.py:87-127](), [src/sparseml/modifiers/pruning/wanda/pytorch.py:177-194]()

## Configuration Examples

### Basic SparseGPT Configuration

```yaml
test_stage:
  obcq_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false
      dampening_frac: 0.01
      block_size: 128
      targets: ["model.layers.0", "model.layers.1"]
```

### WANDA Configuration

```yaml
test_stage:
  wanda_modifiers:
    WandaPruningModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: true
      targets: "__ALL__"
```

### Combined Optimization Pipeline

```yaml
test_stage:
  obcq_modifiers:
    SmoothQuantModifier:
      smoothing_strength: 0.5
      mappings: [
        [["re:.*q_proj", "re:.*k_proj", "re:.*v_proj"], "re:.*input_layernorm"]
      ]
    QuantizationModifier:
      ignore: ["lm_head", "Embedding"]
      post_oneshot_calibration: true
    SparseGPTModifier:
      sparsity: 0.5
      block_size: 128
      mask_structure: "0:0"
      targets: ["re:model.layers.\\d+$"]
```

Sources: [src/sparseml/transformers/sparsification/obcq/example_llama.yaml:1-98](), [src/sparseml/transformers/sparsification/obcq/example.yaml:1-61]()

## Layer Compression Framework

### LayerCompressor Integration

Both SparseGPT and WANDA use the `LayerCompressor` class to manage the compression process for individual layers. This provides a consistent interface across different optimization algorithms.

```mermaid
graph TD
    A["LayerCompressor"] --> B["pre_compress()"]
    B --> C["Register forward hooks"]
    C --> D["Setup calibration data collection"]
    
    E["compress()"] --> F["Algorithm-specific compression"]
    F --> G["SparseGptWrapper.compress()"]
    F --> H["WandaWrapper.compress()"]
    
    I["post_compress()"] --> J["Apply weight masks"]
    J --> K["Clean up temporary data"]
    
    L["revert_layer_wrappers()"] --> M["Remove hooks and wrappers"]
```

Sources: [src/sparseml/modifiers/obcq/pytorch.py:131-135](), [src/sparseml/modifiers/pruning/wanda/pytorch.py:124-127]()

### Calibration Data Processing

The optimization algorithms require calibration data to compute activation statistics and weight importances. The calibration process is handled by helper functions that manage forward passes and data collection.

```mermaid
graph TD
    A["run_calibration_forward()"] --> B["mask_padding=True"]
    B --> C["Forward pass through model"]
    C --> D["Collect activation statistics"]
    
    E["_get_activations()"] --> F["Register forward hooks"]
    F --> G["Linear layer detection"]
    G --> H["input.detach().pow(2).sum()"]
    H --> I["RMS activation computation"]
    
    J["Sequential Mode"] --> K["One forward pass per layer"]
    L["Parallel Mode"] --> M["Single forward pass for all layers"]
```

Sources: [src/sparseml/modifiers/obcq/pytorch.py:264-295](), [src/sparseml/modifiers/pruning/wanda/pytorch.py:254-285]()

## Integration with Model Framework

### ModifiableModel Interface

The advanced optimization methods integrate with SparseML's `ModifiableModel` interface to access layer information and manage model modifications.

```mermaid
graph TD
    A["ModifiableModel"] --> B["get_layers(targets)"]
    B --> C["get_prunable_layers()"]
    C --> D["Linear, _ConvNd, TransformerConv1D"]
    
    E["get_no_split_params()"] --> F["_no_split_modules"]
    F --> G["Transformer decoder layers"]
    
    H["compressible_layers()"] --> I["Filter target layers"]
    I --> J["Validate layer compatibility"]
```

Sources: [src/sparseml/core/model/base.py:86-91](), [src/sparseml/utils/pytorch/module.py:242-256](), [src/sparseml/modifiers/obcq/base.py:86-103]()

## Performance Considerations

### Memory Management

The optimization algorithms include several memory management strategies to handle large models:

- **Sequential Processing**: Reduces peak memory usage by processing one layer at a time
- **GPU Memory Clearing**: Explicit `torch.cuda.empty_cache()` calls after each layer
- **Activation Caching**: Efficient storage and retrieval of calibration data
- **Layer Offloading**: CPU offloading of inactive layers during processing

### Computational Efficiency

| Algorithm | Computational Complexity | Memory Requirements | Accuracy Preservation |
|-----------|-------------------------|-------------------|---------------------|
| SparseGPT | High (Hessian computation) | High (block processing) | Excellent |
| WANDA | Medium (activation stats) | Medium | Good |
| Combined | Variable (depends on pipeline) | High | Excellent |

Sources: [src/sparseml/modifiers/obcq/pytorch.py:137-174](), [src/sparseml/modifiers/pruning/wanda/pytorch.py:129-165]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/__init__.py](src/sparseml/keras/__init__.py)
- [src/sparseml/onnx/__init__.py](src/sparseml/onnx/__init__.py)
- [src/sparseml/openpifpaf/__init__.py](src/sparseml/openpifpaf/__init__.py)
- [src/sparseml/pytorch/image_classification/__init__.py](src/sparseml/pytorch/image_classification/__init__.py)
- [src/sparseml/pytorch/torchvision/__init__.py](src/sparseml/pytorch/torchvision/__init__.py)
- [src/sparseml/tensorflow_v1/__init__.py](src/sparseml/tensorflow_v1/__init__.py)
- [src/sparseml/transformers/__init__.py](src/sparseml/transformers/__init__.py)
- [src/sparseml/transformers/utils/__init__.py](src/sparseml/transformers/utils/__init__.py)
- [src/sparseml/yolact/__init__.py](src/sparseml/yolact/__init__.py)
- [src/sparseml/yolov5/__init__.py](src/sparseml/yolov5/__init__.py)

</details>



## Purpose and Scope

This document provides an overview of how SparseML integrates with different machine learning frameworks. It covers the integration architecture, supported frameworks, and the mechanisms used to adapt SparseML's optimization capabilities to framework-specific workflows.

For detailed information about specific framework integrations, see [PyTorch Integration](#5.1), [Transformers Integration](#5.2), [YOLO Integration](#5.3), and [Framework Registry and Auto-Detection](#5.4). For information about exporting optimized models to deployment formats, see [Model Export and Deployment](#6).

## Integration Architecture Overview

SparseML's framework integration system provides a unified interface for applying sparsification techniques across different ML frameworks. The architecture separates framework-specific implementation details from the core optimization logic, allowing the same recipes and modifiers to work across multiple frameworks.

### Core Integration Components

```mermaid
graph TB
    subgraph "Framework Integration Layer"
        A["transformers/__init__.py"] --> B["SparseAutoModel"]
        A --> C["SparseAutoModelForCausalLM"] 
        A --> D["check_transformers_install()"]
        
        E["pytorch/image_classification/__init__.py"] --> F["PyTorch Image Classification"]
        
        G["yolov5/__init__.py"] --> H["_check_yolov5_install()"]
        G --> I["YOLOv5 Integration"]
        
        J["onnx/__init__.py"] --> K["detect_framework()"]
        J --> L["sparsification_info()"]
    end
    
    subgraph "Core SparseML System"
        M["ScheduledModifierManager"]
        N["Recipe System"]
        O["Modifier Registry"]
    end
    
    subgraph "Legacy Framework Support"
        P["keras/__init__.py"] --> Q["Keras Integration (Deprecated)"]
        R["tensorflow_v1/__init__.py"] --> S["TensorFlow V1 (Deprecated)"]
    end
    
    B --> M
    C --> M
    F --> M
    I --> M
    K --> M
    
    M --> N
    M --> O
    
    style P fill:#ffcccc
    style R fill:#ffcccc
    style Q fill:#ffcccc
    style S fill:#ffcccc
```

Sources: [src/sparseml/transformers/__init__.py:15-38](), [src/sparseml/pytorch/image_classification/__init__.py:15-18](), [src/sparseml/yolov5/__init__.py:15-49](), [src/sparseml/onnx/__init__.py:15-29](), [src/sparseml/keras/__init__.py:15-35](), [src/sparseml/tensorflow_v1/__init__.py:15-35]()

## Framework Support Matrix

SparseML provides varying levels of support across different ML frameworks, with some frameworks having full feature support while others are maintained for legacy compatibility.

| Framework | Status | Entry Point | Key Features |
|-----------|--------|-------------|--------------|
| **Transformers** | Active | `sparseml.transformers` | Full sparsification, export, fine-tuning |
| **PyTorch** | Active | `sparseml.pytorch` | Image classification, custom models |
| **YOLOv5** | Active | `sparseml.yolov5` | Object detection optimization |
| **ONNX** | Active | `sparseml.onnx` | Model analysis, export optimization |
| **OpenPifPaf** | Active | `sparseml.openpifpaf` | Pose estimation |
| **YOLACT** | Active | `sparseml.yolact` | Instance segmentation |
| **Keras** | Deprecated | `sparseml.keras` | Legacy support only |
| **TensorFlow V1** | Deprecated | `sparseml.tensorflow_v1` | Legacy support only |

## Integration Patterns

### Dependency Checking and Installation

Each framework integration includes dependency validation and optional auto-installation capabilities:

```mermaid
flowchart TD
    A["Framework Import"] --> B{"Dependencies Available?"}
    
    B -->|Yes| C["Initialize Integration"]
    B -->|No| D["Check Auto-Install Policy"]
    
    D --> E{"NM_NO_AUTOINSTALL Set?"}
    E -->|Yes| F["Raise ImportError"]
    E -->|No| G["Auto-Install Dependencies"]
    
    G --> H{"Installation Success?"}
    H -->|Yes| C
    H -->|No| F
    
    C --> I["Send Analytics Event"]
    I --> J["Expose Framework API"]
    
    subgraph "Framework Examples"
        K["check_transformers_install()"]
        L["_check_yolov5_install()"]
        M["_autoinstall_yolact()"]
    end
```

Sources: [src/sparseml/transformers/__init__.py:21-24](), [src/sparseml/yolov5/__init__.py:38-49](), [src/sparseml/yolact/__init__.py:37-136]()

### Analytics Integration

All framework integrations include analytics tracking for usage monitoring:

```mermaid
graph LR
    A["Framework Import"] --> B["sparseml_analytics"]
    B --> C["send_event()"]
    
    subgraph "Analytics Events"
        D["python__transformers__init"]
        E["python__yolov5__init"]
        F["python__pytorch__image_classification__init"]
        G["python__onnx__init"]
        H["python__keras__init"]
        I["python__tensorflow_v1__init"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [src/sparseml/transformers/__init__.py:24](), [src/sparseml/yolov5/__init__.py:33](), [src/sparseml/pytorch/image_classification/__init__.py:18](), [src/sparseml/onnx/__init__.py:29](), [src/sparseml/keras/__init__.py:35](), [src/sparseml/tensorflow_v1/__init__.py:35]()

## Framework-Specific Components

### Transformers Integration

The Transformers integration provides the most comprehensive feature set:

```mermaid
graph TB
    A["sparseml.transformers"] --> B["SparseAutoModel"]
    A --> C["SparseAutoModelForCausalLM"]
    A --> D["SparseAutoConfig"]
    A --> E["SparseAutoTokenizer"]
    
    A --> F["utils module"]
    A --> G["sparsification module"]
    A --> H["export module"]
    A --> I["finetune module"]
    
    F --> J["helpers"]
    F --> K["load_task_dataset"]
    F --> L["metrics"]
    
    subgraph "Core Transformers Components"
        M["check_transformers_install()"]
        N["Hugging Face Model Zoo"]
        O["Text Generation Pipeline"]
    end
    
    B --> M
    C --> M
    D --> N
    E --> N
```

Sources: [src/sparseml/transformers/__init__.py:30-37](), [src/sparseml/transformers/utils/__init__.py:20-22]()

### YOLO Integration

The YOLO integration includes specialized dependency management:

```mermaid
graph TB
    A["sparseml.yolov5"] --> B["Dependency Check"]
    B --> C["cv2 (OpenCV)"]
    B --> D["torchvision"]
    B --> E["yolov5 (NeuralMagic Fork)"]
    
    A --> F["_check_yolov5_install()"]
    F --> G{"nm-yolov5 Available?"}
    G -->|No| H["Raise ImportError"]
    G -->|Yes| I["Import helpers"]
    
    subgraph "Required Dependencies"
        J["nn-yolov5 package"]
        K["OpenCV for image processing"]
        L["TorchVision for vision utilities"]
    end
    
    C --> K
    D --> L
    E --> J
```

Sources: [src/sparseml/yolov5/__init__.py:25-49](), [src/sparseml/yolov5/__init__.py:51]()

### ONNX Integration

The ONNX integration focuses on model analysis and optimization:

```mermaid
graph TB
    A["sparseml.onnx"] --> B["detect_framework()"]
    A --> C["framework_info()"]
    A --> D["is_supported()"]
    
    A --> E["sparsification_info()"]
    A --> F["ModelInfo"]
    A --> G["get_analyzer_impls()"]
    
    A --> H["benchmark module"]
    
    subgraph "ONNX Capabilities"
        I["Framework Detection"]
        J["Model Analysis"]
        K["Sparsification Info"]
        L["Benchmarking"]
    end
    
    B --> I
    E --> K
    F --> J
    H --> L
```

Sources: [src/sparseml/onnx/__init__.py:23-27]()

## Legacy Framework Support

### Deprecation Warnings

Keras and TensorFlow V1 integrations include deprecation warnings:

```mermaid
graph TB
    A["sparseml.keras"] --> B["deprecation_warning()"]
    C["sparseml.tensorflow_v1"] --> D["deprecation_warning()"]
    
    B --> E["Warning Message"]
    D --> F["Warning Message"]
    
    E --> G["sparseml.keras is deprecated and will be removed in a future version"]
    F --> H["sparseml.tensorflow_v1 is deprecated and will be removed in a future version"]
    
    subgraph "Legacy Components Still Available"
        I["framework detection"]
        J["sparsification_info"]
        K["base functionality"]
    end
    
    A --> I
    A --> J
    A --> K
    C --> I
    C --> J
    C --> K
```

Sources: [src/sparseml/keras/__init__.py:24-26](), [src/sparseml/tensorflow_v1/__init__.py:24-26]()

## Integration Testing and Validation

Each framework integration includes validation mechanisms to ensure proper installation and compatibility:

| Framework | Validation Method | Error Handling |
|-----------|------------------|----------------|
| **Transformers** | `check_transformers_install()` | ImportError on missing dependencies |
| **YOLOv5** | `_check_yolov5_install()` | ImportError with installation instructions |
| **YOLACT** | `_autoinstall_yolact()` | Automatic installation or detailed error messages |
| **OpenPifPaf** | Direct import validation | ImportError with installation hint |
| **TorchVision** | Direct import validation | ImportError with installation hint |

Sources: [src/sparseml/transformers/__init__.py:21-23](), [src/sparseml/yolov5/__init__.py:38-46](), [src/sparseml/yolact/__init__.py:37-108](), [src/sparseml/openpifpaf/__init__.py:18-23](), [src/sparseml/pytorch/torchvision/__init__.py:18-22]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/pytorch/datasets/registry.py](src/sparseml/pytorch/datasets/registry.py)
- [src/sparseml/pytorch/image_classification/export.py](src/sparseml/pytorch/image_classification/export.py)
- [src/sparseml/pytorch/image_classification/lr_analysis.py](src/sparseml/pytorch/image_classification/lr_analysis.py)
- [src/sparseml/pytorch/image_classification/pr_sensitivity.py](src/sparseml/pytorch/image_classification/pr_sensitivity.py)
- [src/sparseml/pytorch/image_classification/train.py](src/sparseml/pytorch/image_classification/train.py)
- [src/sparseml/pytorch/image_classification/utils/__init__.py](src/sparseml/pytorch/image_classification/utils/__init__.py)
- [src/sparseml/pytorch/image_classification/utils/cli_helpers.py](src/sparseml/pytorch/image_classification/utils/cli_helpers.py)
- [src/sparseml/pytorch/image_classification/utils/constants.py](src/sparseml/pytorch/image_classification/utils/constants.py)
- [src/sparseml/pytorch/image_classification/utils/helpers.py](src/sparseml/pytorch/image_classification/utils/helpers.py)
- [src/sparseml/pytorch/image_classification/utils/trainer.py](src/sparseml/pytorch/image_classification/utils/trainer.py)
- [src/sparseml/pytorch/optim/analyzer_module.py](src/sparseml/pytorch/optim/analyzer_module.py)
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_rigl.py](src/sparseml/pytorch/sparsification/pruning/modifier_pruning_rigl.py)
- [src/sparseml/pytorch/torchvision/README.md](src/sparseml/pytorch/torchvision/README.md)
- [src/sparseml/pytorch/torchvision/export_onnx.py](src/sparseml/pytorch/torchvision/export_onnx.py)
- [src/sparseml/pytorch/torchvision/presets.py](src/sparseml/pytorch/torchvision/presets.py)
- [src/sparseml/pytorch/torchvision/sampler.py](src/sparseml/pytorch/torchvision/sampler.py)
- [src/sparseml/pytorch/torchvision/train.py](src/sparseml/pytorch/torchvision/train.py)
- [src/sparseml/pytorch/torchvision/transforms.py](src/sparseml/pytorch/torchvision/transforms.py)
- [src/sparseml/pytorch/torchvision/utils.py](src/sparseml/pytorch/torchvision/utils.py)
- [src/sparseml/pytorch/utils/exporter.py](src/sparseml/pytorch/utils/exporter.py)
- [src/sparseml/pytorch/utils/model.py](src/sparseml/pytorch/utils/model.py)
- [tests/integrations/config.py](tests/integrations/config.py)
- [tests/integrations/yolov5/args.py](tests/integrations/yolov5/args.py)
- [tests/integrations/yolov5/configs/commit/recipe_short_prune_quant.md](tests/integrations/yolov5/configs/commit/recipe_short_prune_quant.md)
- [tests/integrations/yolov5/configs/commit/test_ended_to_end_pruned_quantized.yaml](tests/integrations/yolov5/configs/commit/test_ended_to_end_pruned_quantized.yaml)
- [tests/integrations/yolov5/configs/pre-commit/test_cli.yaml](tests/integrations/yolov5/configs/pre-commit/test_cli.yaml)
- [tests/sparseml/pytorch/optim/test_analyzer_module.py](tests/sparseml/pytorch/optim/test_analyzer_module.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_rigl.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_rigl.py)

</details>



This page describes how SparseML integrates with PyTorch to enable sparsification of neural networks. The integration allows for applying techniques like pruning and quantization to PyTorch models with minimal changes to existing training workflows. For information about framework-specific integrations built on top of this core functionality, see [TorchVision Integration](#5.4), [YOLO Integration](#5.3), and [Transformers Integration](#5.2).

## Overview

SparseML's PyTorch integration provides a comprehensive system for applying sparsification techniques to PyTorch models. It works by integrating with PyTorch's training loop and modifying models and optimizers according to recipes that specify when and how to apply sparsification techniques.

```mermaid
graph TD
    subgraph "High-Level Architecture"
        User["User/Developer"] --> |Creates/Uses| Recipe["Sparsification Recipe YAML"]
        Recipe --> |Parsed by| SMM["ScheduledModifierManager"]
        SMM --> |Applies| Mods["Modifiers"]
        Mods --> |Modify| Model["PyTorch Model"]
        Mods --> |Modify| Optim["PyTorch Optimizer"]
        Model --> |Analyzed by| Analyzer["ModuleAnalyzer"]
        Model --> |Exported by| Exporter["ModuleExporter"]
        Exporter --> ONNX["ONNX Model"]
    end
```

Sources: [src/sparseml/pytorch/torchvision/train.py](), [src/sparseml/pytorch/utils/helpers.py]()

## Core Components

### ScheduledModifierManager

The central component of SparseML's PyTorch integration is the `ScheduledModifierManager`, which orchestrates the application of sparsification techniques during training. It parses recipes and manages modifiers that implement specific techniques.

The manager's lifecycle methods integrate with PyTorch's training loop:

```mermaid
sequenceDiagram
    participant User
    participant Manager as ScheduledModifierManager
    participant Model as PyTorch Model
    participant Optimizer as PyTorch Optimizer
    participant TrainingLoop

    User->>Manager: from_yaml(recipe)
    User->>Manager: initialize(model)
    
    loop Each Epoch
        TrainingLoop->>Manager: modify(model, optimizer, epoch)
        Manager-->>TrainingLoop: modified_optimizer
        
        loop Each Batch
            TrainingLoop->>Model: forward()
            TrainingLoop->>Model: backward()
            TrainingLoop->>Optimizer: step()
        end
        
        TrainingLoop->>Manager: scheduled_update(model, optimizer, epoch)
    end
    
    User->>Manager: finalize()
```

Key methods include:
- `from_yaml`: Creates a manager from a YAML recipe
- `initialize`: Sets up modifiers on the model before training
- `modify`: Applies modifications to the model and optimizer before each epoch
- `scheduled_update`: Updates modifiers after each epoch
- `finalize`: Completes the sparsification process after training

Sources: [src/sparseml/pytorch/torchvision/train.py:535-688]()

### Modifiers

Modifiers implement specific sparsification techniques:

```mermaid
graph TD
    subgraph "Modifier Hierarchy"
        BaseMod["BaseModifier"]
        BaseMod --> ScheduledMod["ScheduledModifier"]
        ScheduledMod --> |Extends| ScheduledUpdateMod["ScheduledUpdateModifier"]
        
        ScheduledUpdateMod --> BasePruneMod["BasePruningModifier"]
        ScheduledUpdateMod --> QuantMod["QuantizationModifier"]
        ScheduledUpdateMod --> LRMod["LearningRateModifier"]
        
        BasePruneMod --> GMPrune["GMPruningModifier"]
        BasePruneMod --> MovementPrune["MovementPruningModifier"]
        BasePruneMod --> RigLPrune["RigLPruningModifier"]
        BasePruneMod --> MFACPrune["MFACPruningModifier"]
        BasePruneMod --> OBSPrune["OBSPruningModifier"]
    end
```

Sources: [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_rigl.py]()

### ModuleAnalyzer

The `ModuleAnalyzer` class provides tools for analyzing PyTorch modules:

```mermaid
classDiagram
    class ModuleAnalyzer {
        +enabled: bool
        +module: Module
        +layer_desc(name): AnalyzedLayerDesc
        +ks_layer_descs(): List[AnalyzedLayerDesc]
    }
    
    class AnalyzedLayerDesc {
        +name: str
        +type: str
        +execution_order: int
        +params: int
        +prunable_params: int
        +flops: int
        +total_flops: int
    }
    
    ModuleAnalyzer --> AnalyzedLayerDesc: creates
```

The analyzer can calculate:
- Parameter counts and sparsity levels
- FLOPs (floating-point operations) for each layer and the entire model
- Layer execution order and dependencies

Sources: [src/sparseml/pytorch/optim/analyzer_module.py](), [tests/sparseml/pytorch/optim/test_analyzer_module.py]()

## Integration Workflow

The integration of SparseML with PyTorch involves the following steps:

1. **Recipe Definition**: Define a YAML recipe specifying sparsification techniques and schedules
2. **Manager Creation**: Create a `ScheduledModifierManager` from the recipe
3. **Initialization**: Initialize the manager with the PyTorch model
4. **Training Loop Integration**: Integrate the manager with the PyTorch training loop
5. **Export**: Export the sparsified model to ONNX for deployment

Here's a typical integration with a PyTorch training loop:

```mermaid
graph TD
    subgraph "Integration Process"
        A["Define Recipe"] --> B["Create ScheduledModifierManager"]
        B --> C["Initialize Model"]
        C --> D["Initialize Manager"]
        D --> E["Training Loop"]
        
        subgraph "Training Loop"
            E1["Call manager.modify()"] --> E2["Forward Pass"]
            E2 --> E3["Backward Pass"]
            E3 --> E4["Optimizer Step"]
            E4 --> E5["Call manager.scheduled_update()"]
        end
        
        E --> F["Finalize Manager"]
        F --> G["Export to ONNX"]
    end
```

Sources: [src/sparseml/pytorch/torchvision/train.py:667-739]()

### Recipe Format

Recipes are YAML files that specify sparsification techniques and when to apply them:

```yaml
# Example pruning recipe
training_modifiers:
  - !EpochRangeModifier
    start_epoch: 0
    end_epoch: 100

pruning_modifiers:
  - !GMPruningModifier
    params: ["re:.*weight"]
    init_sparsity: 0.05
    final_sparsity: 0.8
    start_epoch: 5
    end_epoch: 75
    update_frequency: 1.0
```

Recipes can include multiple modifiers for different techniques (pruning, quantization, etc.) with different schedules.

## Utility Functions

SparseML provides utility functions for working with PyTorch models:

### Device Management

```mermaid
graph TD
    subgraph "Device Management Functions"
        A["default_device()"] --> B["Returns optimal device (CPU/CUDA)"]
        C["device_of(inputs)"] --> D["Gets device of tensor or collection"]
        E["tensors_to_device(tensors, device)"] --> F["Moves tensors to device"]
    end
```

Sources: [src/sparseml/pytorch/utils/helpers.py:113-149]()

### Tensor Operations

Functions for working with tensors:

- `tensor_sparsity(tensor, dim=None)`: Calculates sparsity (fraction of zero elements)
- `tensor_density(tensor, dim=None)`: Calculates density (1 - sparsity)
- `tensors_module_forward(tensors, module)`: Handles passing tensors to a module

Sources: [src/sparseml/pytorch/utils/helpers.py:557-607]()

### Model Operations

Functions for working with PyTorch models:

- `get_layer(name, module)`: Gets a layer by name from a module
- `get_prunable_layers(module)`: Gets all prunable layers in a module
- `get_quantizable_layers(module)`: Gets all quantizable layers in a module

Sources: [src/sparseml/pytorch/utils/helpers.py:708-813]()

## Export and Deployment

After sparsifying a PyTorch model, it can be exported to ONNX for deployment:

```mermaid
graph TD
    subgraph "Export and Deployment Flow"
        A["Sparse PyTorch Model"] --> B["ModuleExporter"]
        B --> C["ONNX Model"]
        C --> D["ONNX Graph Optimization"]
        D --> E["Optimized ONNX Model"]
        E --> F["DeepSparse Engine"]
    end
```

The export process handles:
- Converting PyTorch operations to ONNX operations
- Preserving sparsity patterns in the model
- Optimizing the ONNX graph for inference
- Preparing the model for deployment with DeepSparse

Sources: [src/sparseml/pytorch/torchvision/export_onnx.py]()

## Example Usage

Here's a simplified example of using SparseML with PyTorch:

```python
import torch
from sparseml.pytorch.optim import ScheduledModifierManager
from sparseml.pytorch.utils import ModuleExporter

# Create model and optimizer
model = create_model()
optimizer = torch.optim.Adam(model.parameters())

# Load sparsification recipe
manager = ScheduledModifierManager.from_yaml("recipe.yaml")
manager.initialize(model)

# Training loop with sparsification
for epoch in range(num_epochs):
    # Apply modifications for this epoch
    optimizer = manager.modify(model, optimizer, epoch)
    
    for inputs, targets in dataloader:
        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, targets)
        loss.backward()
        optimizer.step()
    
    # Update modifiers after each epoch
    manager.scheduled_update(model, optimizer, epoch)

# Finalize the model
manager.finalize()

# Export to ONNX
exporter = ModuleExporter(model)
exporter.export_onnx("model.onnx")
```

## Integration with Training Scripts

SparseML provides command-line scripts for training with sparsification. For example, `sparseml.torchvision.train` is a CLI command that integrates SparseML with TorchVision models:

```
sparseml.torchvision.train \
    --recipe my_recipe.yaml \
    --arch-key resnet50 \
    --dataset-path ./data/imagenet \
    --batch-size 128
```

This integrates the sparsification recipe with the training process, applying the specified techniques according to the recipe schedule.

Sources: [src/sparseml/pytorch/torchvision/train.py:972-1510](), [src/sparseml/pytorch/torchvision/README.md]()

## Framework-specific Integrations

SparseML integrates with several PyTorch-based frameworks, each with specialized integration classes and workflows:

```mermaid
graph TD
    subgraph "Framework Integrations"
        PyTorch["PyTorch Core"] --> TorchVision["TorchVision (Image Classification)"]
        PyTorch --> YOLO["YOLO (Object Detection)"]
        PyTorch --> Transformers["Hugging Face Transformers (NLP)"]
        
        TorchVision --> TVTrain["torchvision.train CLI"]
        YOLO --> YOLOTrain["yolov5.train CLI"]
        Transformers --> TransTrain["transformers.train CLI"]
    end
```

These integrations build upon the core PyTorch integration to provide specialized workflows for specific model types and tasks. See their respective wiki pages for more information.

Sources: [tests/integrations/transformers/test_transformers.py](), [tests/integrations/image_classification/test_image_classification.py](), [tests/integrations/yolov5/test_yolov5.py]()

---

# Page: Transformers Integration

# Transformers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linkcheck.yml](.github/workflows/linkcheck.yml)
- [.github/workflows/mlc-config.json](.github/workflows/mlc-config.json)
- [src/sparseml/modifiers/utils/pytorch_helpers.py](src/sparseml/modifiers/utils/pytorch_helpers.py)
- [src/sparseml/pytorch/model_load/helpers.py](src/sparseml/pytorch/model_load/helpers.py)
- [src/sparseml/transformers/export.py](src/sparseml/transformers/export.py)
- [src/sparseml/transformers/finetune/README.md](src/sparseml/transformers/finetune/README.md)
- [src/sparseml/transformers/finetune/data/base.py](src/sparseml/transformers/finetune/data/base.py)
- [src/sparseml/transformers/finetune/data/custom.py](src/sparseml/transformers/finetune/data/custom.py)
- [src/sparseml/transformers/finetune/data/data_args.py](src/sparseml/transformers/finetune/data/data_args.py)
- [src/sparseml/transformers/finetune/data/data_helpers.py](src/sparseml/transformers/finetune/data/data_helpers.py)
- [src/sparseml/transformers/finetune/data/evolcodealpaca.py](src/sparseml/transformers/finetune/data/evolcodealpaca.py)
- [src/sparseml/transformers/finetune/data/gsm8k.py](src/sparseml/transformers/finetune/data/gsm8k.py)
- [src/sparseml/transformers/finetune/data/open_platypus.py](src/sparseml/transformers/finetune/data/open_platypus.py)
- [src/sparseml/transformers/finetune/data/ptb.py](src/sparseml/transformers/finetune/data/ptb.py)
- [src/sparseml/transformers/finetune/data/ultrachat_200k.py](src/sparseml/transformers/finetune/data/ultrachat_200k.py)
- [src/sparseml/transformers/finetune/model_args.py](src/sparseml/transformers/finetune/model_args.py)
- [src/sparseml/transformers/finetune/runner.py](src/sparseml/transformers/finetune/runner.py)
- [src/sparseml/transformers/finetune/session_mixin.py](src/sparseml/transformers/finetune/session_mixin.py)
- [src/sparseml/transformers/finetune/text_generation.py](src/sparseml/transformers/finetune/text_generation.py)
- [src/sparseml/transformers/finetune/training_args.py](src/sparseml/transformers/finetune/training_args.py)
- [src/sparseml/transformers/masked_language_modeling.py](src/sparseml/transformers/masked_language_modeling.py)
- [src/sparseml/transformers/question_answering.py](src/sparseml/transformers/question_answering.py)
- [src/sparseml/transformers/sparsification/__init__.py](src/sparseml/transformers/sparsification/__init__.py)
- [src/sparseml/transformers/sparsification/modification/__init__.py](src/sparseml/transformers/sparsification/modification/__init__.py)
- [src/sparseml/transformers/sparsification/obcq/export.py](src/sparseml/transformers/sparsification/obcq/export.py)
- [src/sparseml/transformers/sparsification/obcq/obcq.py](src/sparseml/transformers/sparsification/obcq/obcq.py)
- [src/sparseml/transformers/sparsification/question_answering.py](src/sparseml/transformers/sparsification/question_answering.py)
- [src/sparseml/transformers/sparsification/trainer.py](src/sparseml/transformers/sparsification/trainer.py)
- [src/sparseml/transformers/sparsification/training_args.py](src/sparseml/transformers/sparsification/training_args.py)
- [src/sparseml/transformers/text_classification.py](src/sparseml/transformers/text_classification.py)
- [src/sparseml/transformers/token_classification.py](src/sparseml/transformers/token_classification.py)
- [tests/sparseml/transformers/finetune/data/test_dataset_loading.py](tests/sparseml/transformers/finetune/data/test_dataset_loading.py)
- [tests/sparseml/transformers/finetune/test_finetune_helpers.py](tests/sparseml/transformers/finetune/test_finetune_helpers.py)
- [tests/sparseml/transformers/test_clear_ml.py](tests/sparseml/transformers/test_clear_ml.py)

</details>



## Purpose and Scope

This document covers the integration between SparseML and Hugging Face Transformers, which allows users to apply sparsification techniques (pruning, quantization, and distillation) to transformer-based models. The integration enables optimization of popular transformer architectures while maintaining their accuracy, leading to significant inference speedups and reduced memory footprints.

For information about PyTorch integration more generally, see [PyTorch Integration](#5.1). For specific model export functionality, see [ONNX Export](#6.1).

## Overview

The SparseML Transformers integration provides several key capabilities:

1. **Fine-tuning with sparsification**: Apply sparsification techniques during the training process
2. **One-shot sparsification**: Quickly apply quantization and pruning techniques without extensive training
3. **Task-specific optimizations**: Support for various NLP tasks (text generation, classification, etc.)
4. **ONNX export**: Convert sparsified models to ONNX for deployment
5. **Deployment assistance**: Tools to prepare models for inference engines like DeepSparse

```mermaid
flowchart TD
    subgraph "SparseML Core"
        Recipes["Recipe System"]
        Modifiers["Modifiers"]
        Optimizers["Optimized Training"]
    end
    
    subgraph "Transformers Integration"
        SparseTrainer["Sparse Transformers Trainer"]
        SparseAutoModel["SparseAutoModel"]
        Export["Transformers ONNX Export"]
        OneShot["One-Shot Calibration"]
    end
    
    subgraph "Tasks"
        TextGen["Text Generation"]
        TextClass["Text Classification"]
        QA["Question Answering"]
        TokenClass["Token Classification"]
        MLM["Masked Language Modeling"]
    end
    
    subgraph "HF Transformers"
        HFTrainer["HF Trainer"]
        HFModels["HF Models"]
        HFTokenizers["HF Tokenizers"]
    end
    
    Recipes --> SparseTrainer
    Modifiers --> SparseTrainer
    Optimizers --> SparseTrainer
    
    SparseTrainer --> |"Extends"| HFTrainer
    SparseAutoModel --> |"Extends"| HFModels
    
    SparseTrainer --> TextGen
    SparseTrainer --> TextClass
    SparseTrainer --> QA
    SparseTrainer --> TokenClass
    SparseTrainer --> MLM
    
    SparseTrainer --> OneShot
    SparseTrainer --> Export
    
    HFTokenizers --> SparseTrainer
```

Sources: [src/sparseml/transformers/__init__.py:15-36](). [src/sparseml/transformers/sparsification/trainer.py:15-61]()

## Core Components

### Trainer Classes

The integration provides two main trainer architectures: a legacy recipe-based approach and a modern session-based approach.

#### Legacy Recipe-Based Trainers

```mermaid
classDiagram
    class HFTransformersTrainer["transformers.Trainer"] {
        +train()
        +evaluate()
        +predict()
        +save_model()
    }
    
    class RecipeManagerTrainerInterface {
        +model: Module
        +recipe: str
        +manager: ScheduledModifierManager
        +arch_manager: ScheduledModifierManager
        +apply_manager(epoch, checkpoint)
        +finalize_manager()
        +create_optimizer()
        +create_scheduler()
        +compute_loss(model, inputs, return_outputs)
        +save_model()
        +log_model_sparsification()
    }
    
    class TrainerInterface {
        +train(*args, **kwargs)
        +evaluate(*args, **kwargs) 
        +predict(*args, **kwargs)
        +_generate_apply_manager_params()
    }
    
    class TransformersTrainer {
        +_save_checkpoint()
        +save_optimizer_and_scheduler()
        +_load_optimizer_and_scheduler()
        +_dummy_lr_scheduler()
    }
    
    class Trainer["sparseml.transformers.Trainer"] {
    }
    
    HFTransformersTrainer <|-- RecipeManagerTrainerInterface
    RecipeManagerTrainerInterface <|-- TrainerInterface  
    HFTransformersTrainer <|-- TransformersTrainer
    TrainerInterface <|-- Trainer
    TransformersTrainer <|-- Trainer
```

#### Modern Session-Based Trainers

```mermaid
classDiagram
    class HFTransformersTrainer["transformers.Trainer"] {
        +train()
        +evaluate()
        +predict()
        +save_model()
    }
    
    class SessionManagerMixIn {
        +recipe: str
        +recipe_args: Dict
        +teacher: Module
        +initialize_session(epoch, checkpoint, stage)
        +initialize_structure(stage)
        +finalize_session()
        +create_optimizer()
        +create_scheduler()
        +training_step(model, inputs)
        +compute_loss(model, inputs, return_outputs)
        +train(*args, stage, **kwargs)
        +one_shot(calib_data, stage)
        +save_model()
    }
    
    class ModernTrainer["sparseml.transformers.finetune.Trainer"] {
    }
    
    HFTransformersTrainer <|-- SessionManagerMixIn
    SessionManagerMixIn <|-- ModernTrainer
```

Sources: [src/sparseml/transformers/sparsification/trainer.py:69-928](), [src/sparseml/transformers/finetune/session_mixin.py:57-578]()

Key components:

- **RecipeManagerTrainerInterface**: Legacy approach using `ScheduledModifierManager` for recipe execution
- **TrainerInterface**: Wrapper that manages trainer lifecycle for legacy trainers  
- **TransformersTrainer**: Custom HF trainer behaviors for sparsified models
- **SessionManagerMixIn**: Modern approach using SparseML session management with `sparseml.initialize()` and `sparseml.apply()`

Sources: [src/sparseml/transformers/sparsification/trainer.py:69-175](), [src/sparseml/transformers/sparsification/trainer.py:734-858](), [src/sparseml/transformers/finetune/session_mixin.py:67-118]()

### Model Classes and Factory Functions

The integration provides task-specific model loading functions that handle sparsity-aware initialization.

#### SparseAutoModel Factory Functions

```mermaid
classDiagram
    class SparseAutoModel {
        +text_generation_from_pretrained(model_name_or_path, sequence_length, **kwargs)
        +question_answering_from_pretrained(model_name_or_path, **kwargs) 
        +text_classification_from_pretrained(model_name_or_path, **kwargs)
        +token_classification_from_pretrained(model_name_or_path, **kwargs)
        +masked_language_modeling_from_pretrained(model_name_or_path, **kwargs)
        +text_classification_from_pretrained_distil(model_name_or_path, teacher_name_or_path, **kwargs)
        +token_classification_from_pretrained_distil(model_name_or_path, teacher_name_or_path, **kwargs)
        +question_answering_from_pretrained_distil(model_name_or_path, teacher_name_or_path, **kwargs)
    }
    
    class SparseAutoTokenizer {
        +from_pretrained(model_name_or_path, **kwargs)
    }
    
    class load_task_model["export.load_task_model()"] {
        +load_task_model(task, model_path, config, trust_remote_code)
    }
```

#### Model Initialization Helpers

```mermaid
flowchart TD
    ModelPath["model_name_or_path"] --> SparseAutoModel["SparseAutoModel.{task}_from_pretrained()"]
    Recipe["recipe.yaml"] --> apply_recipe_structure["apply_recipe_structure_to_model()"]
    SparseAutoModel --> Model["PyTorch Model"]
    apply_recipe_structure --> Model
    Model --> initialize_sparse_model["initialize_sparse_model()"]
    initialize_sparse_model --> OptimizedModel["Sparsity-Ready Model"]
```

Sources: [src/sparseml/transformers/sparsification/sparse_model.py:51-280](), [src/sparseml/transformers/export.py:122-170](), [src/sparseml/transformers/__init__.py:30-35]()

Key capabilities:
- **Task-specific loading**: Different factory methods for text generation, classification, QA, etc.
- **Distillation support**: `*_from_pretrained_distil()` methods for teacher-student setups
- **Recipe integration**: Automatic application of sparsity structure during model loading
- **Tokenizer compatibility**: `SparseAutoTokenizer` with shared tokenizer source detection

Sources: [src/sparseml/transformers/sparsification/sparse_model.py:210-280](), [src/sparseml/transformers/utils/initializers.py:19-43]()

### Recipe System Integration

The recipe system is central to SparseML's transformers integration, allowing for declarative specification of sparsification processes.

```mermaid
flowchart TD
    YAML["Recipe YAML File"] --> |"parse"| Manager["ScheduledModifierManager"]
    Manager --> |"apply_structure"| Model["Transformer Model"]
    Manager --> |"modify"| Optimizer["Optimizer"]
    
    Model --> |"forward pass"| Loss["Loss Calculation"]
    Loss --> |"loss_update"| ModifiedLoss["Modified Loss"]
    ModifiedLoss --> |"backward"| Optimizer
    
    subgraph "Training Loop"
        Loss
        ModifiedLoss
        Optimizer --> |"step"| Model
    end
    
    Manager --> |"finalize"| SparsifiedModel["Sparsified Model"]
    SparsifiedModel --> |"export"| ONNX["ONNX Model"]
```

Sources: [src/sparseml/transformers/sparsification/trainer.py:176-229](), [src/sparseml/transformers/finetune/session_mixin.py:118-156]()

## Training and Optimization Workflows

### CLI Entry Points and APIs

The integration provides multiple entry points for different workflows:

```mermaid
flowchart TD
    subgraph "CLI Commands"
        train_cmd["sparseml.transformers.text_generation.train"]
        oneshot_cmd["sparseml.transformers.text_generation.oneshot"] 
        eval_cmd["sparseml.transformers.text_generation.eval"]
        apply_cmd["sparseml.transformers.text_generation.apply"]
    end
    
    subgraph "Python API"
        train_func["train(**kwargs)"]
        oneshot_func["oneshot(**kwargs)"]
        eval_func["eval(**kwargs)"]
        apply_func["apply(**kwargs)"]
    end
    
    subgraph "Core Functions"
        main_func["main(model_args, data_args, training_args)"]
        parse_args_func["parse_args(**kwargs)"]
    end
    
    train_cmd --> train_func
    oneshot_cmd --> oneshot_func  
    eval_cmd --> eval_func
    apply_cmd --> apply_func
    
    train_func --> parse_args_func
    oneshot_func --> parse_args_func
    eval_func --> parse_args_func
    apply_func --> parse_args_func
    
    parse_args_func --> main_func
```

Sources: [src/sparseml/transformers/finetune/text_generation.py:53-99]()

### Fine-tuning with Sparsification

```mermaid
sequenceDiagram
    participant User
    participant StageRunner
    participant Trainer
    participant SparseML_Session
    participant Model
    
    User->>StageRunner: "populate_datasets(tokenizer)"
    User->>Trainer: "Trainer(model_init=get_session_model, recipe=recipe)"
    
    alt Sequential Stages Mode
        StageRunner->>Recipe: "Recipe.create_instance(recipe)"
        loop For Each Stage
            StageRunner->>Trainer: "initialize_structure(stage=stage_name)"
            alt Stage Type = Train
                StageRunner->>Trainer: "train(stage=stage_name)"
                Trainer->>SparseML_Session: "initialize_session(epoch, checkpoint, stage)"
                Trainer->>SparseML_Session: "sparseml.initialize(model, recipe, train_data)"
                Trainer->>Model: "Training loop with callbacks.batch_start()"
                Trainer->>SparseML_Session: "finalize_session()"
            else Stage Type = OneShot
                StageRunner->>Trainer: "one_shot(calib_data, stage=stage_name)"
                Trainer->>SparseML_Session: "sparseml.apply(model, recipe, calib_data)"
            end
            StageRunner->>StageRunner: "save_completed_stages()"
        end
    else Individual Workflow
        Trainer->>SparseML_Session: "initialize_session(epoch=0)"
        Trainer->>Model: "Training loop"
        Trainer->>SparseML_Session: "finalize_session()"
    end
```

Sources: [src/sparseml/transformers/finetune/runner.py:249-313](), [src/sparseml/transformers/finetune/session_mixin.py:342-367](), [src/sparseml/transformers/finetune/text_generation.py:276-285]()

### One-Shot Calibration Workflow  

```mermaid
sequenceDiagram
    participant User
    participant OBCQ_Module["obcq.one_shot()"]
    participant TextGenerationDataset
    participant SparseML_Session
    participant Model
    
    User->>OBCQ_Module: "one_shot(model_path, dataset, recipe_file)"
    OBCQ_Module->>Model: "initialize_sparse_model(model_path, task='text-generation')"
    OBCQ_Module->>TextGenerationDataset: "load_from_registry(dataset)"
    TextGenerationDataset->>OBCQ_Module: "tokenized_dataset"
    OBCQ_Module->>SparseML_Session: "format_calibration_data(tokenized_dataset)"
    OBCQ_Module->>SparseML_Session: "session.apply(framework=pytorch, recipe=recipe_file, model=model, calib_data=calibration_data)"
    SparseML_Session->>Model: "Apply quantization/pruning with calibration"
    OBCQ_Module->>User: "save_model_and_recipe(model, deploy_dir, tokenizer)"
```

Sources: [src/sparseml/transformers/sparsification/obcq/obcq.py:46-148](), [src/sparseml/transformers/finetune/data/data_helpers.py:36-81]()

### StageRunner Coordination

```mermaid
classDiagram
    class StageRunner {
        +datasets: Dict
        +trainer: Trainer
        +populate_datasets(tokenizer)
        +get_dataset_split(split_name)
        +train(checkpoint, stage)
        +one_shot(stage)
        +evaluate()
        +predict()
        +run_sequential_stages(checkpoint)
    }
    
    class DataTrainingArguments {
        +dataset: str
        +splits: Union[str, List, Dict]
        +num_calibration_samples: int
        +concatenate_data: bool
    }
    
    class TrainingArguments {
        +recipe: str
        +recipe_args: List[str]
        +do_train: bool
        +do_oneshot: bool  
        +run_stages: bool
    }
    
    StageRunner --> DataTrainingArguments
    StageRunner --> TrainingArguments
```

Sources: [src/sparseml/transformers/finetune/runner.py:52-313](), [src/sparseml/transformers/finetune/data/data_args.py:19-149](), [src/sparseml/transformers/finetune/training_args.py:24-86]()

## Task Support

The integration supports several NLP tasks with dedicated training scripts and specialized optimization flows:

| Task | Training Script | Export Function | Model Factory | Description |
|------|----------------|-----------------|---------------|-------------|
| Text Generation | `text_generation.py` | `load_task_model("text-generation")` | `text_generation_from_pretrained()` | LLMs, causal language modeling |
| Text Classification | `text_classification.py` | `load_task_model("text-classification")` | `text_classification_from_pretrained()` | Sentiment analysis, GLUE tasks |
| Question Answering | `question_answering.py` | `load_task_model("question-answering")` | `question_answering_from_pretrained()` | SQuAD, extractive QA |
| Token Classification | `token_classification.py` | `load_task_model("token-classification")` | `token_classification_from_pretrained()` | NER, POS tagging |
| Masked Language Modeling | `masked_language_modeling.py` | `load_task_model("masked-language-modeling")` | `masked_language_modeling_from_pretrained()` | BERT-style pretraining |

### Task-Specific Training Modules

```mermaid
flowchart TD
    subgraph "Task Scripts"
        text_gen["text_generation.py"]
        text_class["text_classification.py"] 
        qa["question_answering.py"]
        token_class["token_classification.py"]
        mlm["masked_language_modeling.py"]
    end
    
    subgraph "Common Components"
        trainer["Trainer/SessionManagerMixIn"]
        sparse_auto["SparseAutoModel.*_from_pretrained()"]
        export["export_transformer_to_onnx()"]
    end
    
    subgraph "Task-Specific Components"
        qa_trainer["QuestionAnsweringTrainer"]
        qa_postprocess["postprocess_qa_predictions()"]
        distil_methods["*_from_pretrained_distil()"]
    end
    
    text_gen --> trainer
    text_class --> trainer
    qa --> qa_trainer
    token_class --> trainer
    mlm --> trainer
    
    trainer --> sparse_auto
    qa_trainer --> sparse_auto
    
    sparse_auto --> export
    qa_postprocess --> qa_trainer
    distil_methods --> sparse_auto
```

Sources: [src/sparseml/transformers/finetune/text_generation.py:53-383](), [src/sparseml/transformers/text_classification.py:290-648](), [src/sparseml/transformers/question_answering.py:306-769](), [src/sparseml/transformers/token_classification.py:265-700](), [src/sparseml/transformers/masked_language_modeling.py:290-800](), [src/sparseml/transformers/export.py:122-170]()

### Specialized Task Features

- **Question Answering**: Custom `QuestionAnsweringTrainer` with `postprocess_qa_predictions()` for handling start/end positions
- **Text Classification**: Support for multi-label classification and GLUE benchmark tasks  
- **Distillation Support**: `*_from_pretrained_distil()` methods for teacher-student training across tasks
- **Custom Data Collators**: Task-specific data collation for optimal performance

Sources: [src/sparseml/transformers/sparsification/question_answering.py:55-203](), [src/sparseml/transformers/text_classification.py:472-508](), [src/sparseml/transformers/sparsification/sparse_model.py:210-280]()

## Model Export System

The integration provides comprehensive ONNX export functionality for deploying sparsified transformer models.

### Export Architecture

```mermaid
flowchart TD
    subgraph "Export Entry Points"
        cli_export["sparseml.transformers.export_onnx"]
        api_export["export_transformer_to_onnx()"]
    end
    
    subgraph "Core Export Functions"
        load_task_model["load_task_model(task, model_path, config)"]
        load_task_dataset["load_task_dataset(task, tokenizer, data_args)"]
        create_deployment["create_deployment_folder(training_directory)"]
    end
    
    subgraph "Export Process"
        apply_manager["trainer.apply_manager(epoch=math.inf)"]
        create_inputs["tokenizer() + inspect.getfullargspec()"]
        export_onnx["export_onnx(model, inputs, onnx_file_path)"]
        save_samples["trainer.save_sample_inputs_outputs()"]
    end
    
    cli_export --> api_export
    api_export --> load_task_model
    api_export --> load_task_dataset
    api_export --> apply_manager
    apply_manager --> create_inputs
    create_inputs --> export_onnx
    export_onnx --> save_samples
    save_samples --> create_deployment
```

### Task-Specific Model Loading

```mermaid
flowchart TD
    task_input["task parameter"] --> load_task_model["load_task_model()"]
    
    subgraph "Task Mapping"
        load_task_model --> |"text-generation"| text_gen_model["SparseAutoModel.text_generation_from_pretrained()"]
        load_task_model --> |"question-answering"| qa_model["SparseAutoModel.question_answering_from_pretrained()"]  
        load_task_model --> |"text-classification"| text_class_model["SparseAutoModel.text_classification_from_pretrained()"]
        load_task_model --> |"token-classification"| token_class_model["SparseAutoModel.token_classification_from_pretrained()"]
        load_task_model --> |"masked-language-modeling"| mlm_model["SparseAutoModel.masked_language_modeling_from_pretrained()"]
    end
    
    subgraph "Special Handling"
        text_gen_model --> disable_cache["config.use_cache = False"]
        text_gen_model --> kv_cache["KV-cache optimization"]
    end
```

Sources: [src/sparseml/transformers/export.py:122-170](), [src/sparseml/transformers/sparsification/obcq/export.py:108-158]()

### Export Pipeline Details

The export process follows this detailed pipeline:

1. **Model Loading**: `load_task_model()` loads the appropriate sparsified model for the task
2. **Recipe Application**: `trainer.apply_manager(epoch=math.inf)` applies saved recipes without training
3. **Input Generation**: Creates synthetic inputs using `tokenizer()` with `PaddingStrategy.MAX_LENGTH`
4. **Input Ordering**: Uses `inspect.getfullargspec(model.forward)` to match model signature
5. **ONNX Conversion**: `export_onnx()` handles PyTorch to ONNX conversion with QAT support
6. **Sample Export**: `save_sample_inputs_outputs()` generates calibration samples if requested
7. **Deployment Package**: `create_deployment_folder()` creates deployment-ready directory

Sources: [src/sparseml/transformers/export.py:239-445](), [src/sparseml/transformers/export.py:458-517]()

### Deployment Files Structure

```mermaid
flowchart TD
    subgraph "Mandatory Files"
        model_onnx["model.onnx"]
        tokenizer_config["tokenizer_config.json"]
        config_json["config.json"]
    end
    
    subgraph "Optional Files"
        tokenizer_json["tokenizer.json"]
        tokenizer_model["tokenizer.model"]
        external_data["model.onnx.data"]
        vocab_files["vocab.json, merges.txt, special_tokens_map.json"]
    end
    
    create_deployment_folder --> model_onnx
    create_deployment_folder --> tokenizer_config
    create_deployment_folder --> config_json
    create_deployment_folder --> tokenizer_json
    create_deployment_folder --> tokenizer_model
    create_deployment_folder --> external_data
    create_deployment_folder --> vocab_files
```

Sources: [src/sparseml/transformers/export.py:99-108](), [src/sparseml/transformers/export.py:458-517]()

### CLI Export Interface

The export functionality is accessible via CLI with extensive configuration options:

- `--task`: Specifies the NLP task (mlm, qa, text-classification, etc.)
- `--model_path`: Path to the sparsified model directory
- `--sequence_length`: Maximum sequence length for exported model
- `--no_convert_qat`: Disable QAT to INT8 conversion
- `--num_export_samples`: Number of sample inputs/outputs to generate
- `--one_shot`: Apply additional one-shot recipe before export

Sources: [src/sparseml/transformers/export.py:520-605]()

## Data Processing System

The integration includes a comprehensive data handling system with pluggable dataset support and advanced preprocessing capabilities.

### Dataset Registry Architecture

```mermaid
classDiagram
    class TextGenerationDataset {
        +text_column: str
        +tokenizer: AutoTokenizer
        +data_args: DataTrainingArguments
        +load_from_registry(name, data_args, split, tokenizer)
        +get_raw_dataset()
        +tokenize_and_process(raw_dataset)
        +register(name, alias)
        +registered_names()
    }
    
    class CustomDataset {
        +preprocessing_func: Union[str, Callable]
        +remove_columns: List[str]
        +get_raw_dataset()
        +get_remove_columns_from_dataset()
    }
    
    class GSM8KDataset {
        +format_data(raw_example)
    }
    
    class OpenPlatypusDataset {
        +format_data(raw_example)
    }
    
    class UltraChat200KDataset {
        +format_data(raw_example)
    }
    
    TextGenerationDataset <|-- CustomDataset
    TextGenerationDataset <|-- GSM8KDataset
    TextGenerationDataset <|-- OpenPlatypusDataset
    TextGenerationDataset <|-- UltraChat200KDataset
```

### Data Processing Pipeline

```mermaid
flowchart TD
    subgraph "Dataset Loading"
        registry_load["TextGenerationDataset.load_from_registry(dataset_name)"]
        raw_dataset["get_raw_dataset()"]
        custom_preprocessing["apply preprocessing_func if provided"]
        remove_columns["remove_columns processing"]
    end
    
    subgraph "Tokenization"
        tokenize_process["tokenize_and_process(raw_dataset)"]
        concatenation["Data concatenation if enabled"]
        padding["Padding strategy application"]
        labels_creation["Labels creation for causal LM"]
    end
    
    subgraph "Output Formatting"  
        dataset_splits["make_dataset_splits()"]
        calibration_format["format_calibration_data()"]
        dataloader_creation["DataLoader creation"]
    end
    
    registry_load --> raw_dataset
    raw_dataset --> custom_preprocessing
    custom_preprocessing --> remove_columns
    remove_columns --> tokenize_process
    tokenize_process --> concatenation
    concatenation --> padding
    padding --> labels_creation
    labels_creation --> dataset_splits
    dataset_splits --> calibration_format
    calibration_format --> dataloader_creation
```

Sources: [src/sparseml/transformers/finetune/data/base.py:33-215](), [src/sparseml/transformers/finetune/data/custom.py:27-112](), [src/sparseml/transformers/finetune/data/data_helpers.py:36-152]()

### Registered Datasets

The system includes several pre-configured datasets accessible via registry:

```mermaid
flowchart TD
    subgraph "Built-in Datasets"
        custom["custom (json, csv)"]
        gsm8k["gsm8k"]
        open_platypus["open_platypus"]
        ultrachat["ultrachat_200k"]
        ptb["ptb (penn_treebank)"]
        evolcodealpaca["evolcodealpaca"]
        wikitext["wikitext"]
        c4["c4"]
    end
    
    subgraph "Registration Mechanism"
        register_decorator["@TextGenerationDataset.register(name='...', alias=[...])"]
        registry_lookup["TextGenerationDataset.load_from_registry()"]
    end
    
    register_decorator --> custom
    register_decorator --> gsm8k
    register_decorator --> open_platypus
    register_decorator --> ultrachat
    register_decorator --> ptb
    register_decorator --> evolcodealpaca
    
    registry_lookup --> custom
    registry_lookup --> gsm8k
    registry_lookup --> open_platypus
    registry_lookup --> ultrachat
    registry_lookup --> ptb
    registry_lookup --> evolcodealpaca
```

Sources: [src/sparseml/transformers/finetune/data/custom.py:26](), [src/sparseml/transformers/finetune/data/gsm8k.py:21](), [src/sparseml/transformers/finetune/data/open_platypus.py:22](), [src/sparseml/transformers/finetune/data/ultrachat_200k.py:20](), [src/sparseml/transformers/finetune/data/ptb.py:19](), [src/sparseml/transformers/finetune/data/evolcodealpaca.py:20]()

### Advanced Data Features

Key data processing capabilities:

- **Concatenation**: `concatenate_data=True` combines examples to fill `max_seq_length`
- **Custom Preprocessing**: Support for custom preprocessing functions via registry or file imports
- **Split Handling**: Flexible split specification (`"train[5%:10%]"`, `["train", "validation"]`, etc.)
- **Calibration Data**: `format_calibration_data()` prepares data for one-shot optimization
- **Column Management**: Automatic removal of unnecessary columns, preserving only text and labels

Sources: [src/sparseml/transformers/finetune/data/data_args.py:71-149](), [src/sparseml/transformers/finetune/data/data_helpers.py:36-81](), [src/sparseml/transformers/finetune/data/base.py:140-215]()

## One-Shot Optimization Techniques

The integration provides specialized one-shot optimization methods for efficient model compression without extensive training.

### OBCQ (One-Shot Bias Correction Quantization)

```mermaid
flowchart TD
    subgraph "OBCQ Entry Points"
        cli["sparseml.transformers.sparsification.obcq"]
        api["obcq.one_shot()"]
        main_obcq["sparseml.transformers.finetune.text_generation.oneshot"]
    end
    
    subgraph "OBCQ Process Flow"
        model_init["initialize_sparse_model(model_path, task='text-generation')"]
        data_prep["TextGenerationDataset.load_from_registry()"]
        calib_format["format_calibration_data(tokenized_dataset)"]
        session_apply["sparseml.active_session().apply()"]
        model_save["save_model_and_recipe()"]
    end
    
    subgraph "Supported Models"
        opt_models["OPT models"]
        llama_models["Llama models"] 
        mistral_models["Mistral models"]
    end
    
    api --> model_init
    model_init --> data_prep
    data_prep --> calib_format
    calib_format --> session_apply
    session_apply --> model_save
    
    model_init --> opt_models
    model_init --> llama_models
    model_init --> mistral_models
```

### Session-Based One-Shot Application

```mermaid
sequenceDiagram
    participant User
    participant SessionMixin["SessionManagerMixIn"]
    participant SparseML["sparseml.active_session()"]
    participant Model
    participant CalibData["Calibration DataLoader"]
    
    User->>SessionMixin: "one_shot(calib_data, stage)"
    SessionMixin->>SparseML: "sparseml.apply(framework=pytorch, recipe=recipe, model=model, calib_data=calib_data)"
    SparseML->>CalibData: "Iterate over calibration samples"
    CalibData->>Model: "Forward passes for Hessian computation"
    SparseML->>Model: "Apply quantization/pruning based on calibration"
    SessionMixin->>User: "maybe_log_model_sparsification()"
```

Sources: [src/sparseml/transformers/sparsification/obcq/obcq.py:46-148](), [src/sparseml/transformers/finetune/session_mixin.py:402-424](), [src/sparseml/transformers/utils/initializers.py:19-43]()

### One-Shot Capabilities

Key features of the one-shot optimization system:

- **OBCQ Algorithm**: Bias correction quantization using second-order information
- **SparseGPT Support**: Weight pruning with Hessian-based importance scoring  
- **WANDA Integration**: Weight and activation-dependent pruning
- **Multi-precision**: Support for INT8, INT4, and mixed-precision quantization
- **Device Flexibility**: Automatic fallback from CUDA to CPU via `fallback_to_cpu()`

Parameters for OBCQ:
- `model_path`: HuggingFace model identifier or local path
- `dataset`: Calibration dataset from `TextGenerationDataset` registry
- `num_samples`: Number of calibration samples (default: 128)
- `sequence_length`: Maximum sequence length for calibration
- `recipe_file`: SparseML recipe defining quantization/pruning configuration
- `precision`: Model precision (`"auto"`, `"half"`, `"full"`, `"float16"`, `"bfloat16"`, `"float32"`)

Sources: [src/sparseml/transformers/sparsification/obcq/obcq.py:46-77](), [src/sparseml/pytorch/model_load/helpers.py:235-258]()

## Usage Patterns and Integration Flow

### End-to-End Workflow

The complete integration workflow connects model loading, optimization, and deployment:

```mermaid
flowchart TD
    subgraph "Input Sources"
        hf_model["HuggingFace Model Hub"]
        local_model["Local Model Path"]
        sparsezoo["SparseZoo Model"]
        recipe_yaml["recipe.yaml"]
        dataset_source["Dataset (HF/Custom)"]
    end
    
    subgraph "Model Loading"
        sparse_auto["SparseAutoModel.{task}_from_pretrained()"]
        tokenizer_load["SparseAutoTokenizer.from_pretrained()"]
        recipe_parse["ScheduledModifierManager.from_yaml()"]
    end
    
    subgraph "Optimization Phase"
        finetuning["Fine-tuning with sparseml.transformers.train()"]
        oneshot["One-shot with sparseml.transformers.oneshot()"]
        sequential["Sequential stages with apply()"]
    end
    
    subgraph "Export Phase"
        onnx_export["export_transformer_to_onnx()"]
        deployment_folder["create_deployment_folder()"]
        sample_generation["save_sample_inputs_outputs()"]
    end
    
    subgraph "Deployment"
        deepsparse["DeepSparse Pipeline"]
        onnxruntime["ONNX Runtime"]
    end
    
    hf_model --> sparse_auto
    local_model --> sparse_auto
    sparsezoo --> sparse_auto
    recipe_yaml --> recipe_parse
    dataset_source --> finetuning
    dataset_source --> oneshot
    
    sparse_auto --> finetuning
    sparse_auto --> oneshot
    sparse_auto --> sequential
    tokenizer_load --> finetuning
    tokenizer_load --> oneshot
    recipe_parse --> finetuning
    recipe_parse --> oneshot
    
    finetuning --> onnx_export
    oneshot --> onnx_export
    sequential --> onnx_export
    
    onnx_export --> deployment_folder
    onnx_export --> sample_generation
    deployment_folder --> deepsparse
    deployment_folder --> onnxruntime
```

### Common Usage Patterns

#### 1. CLI-Based Fine-tuning
```bash
sparseml.transformers.text_generation.train \
  --model microsoft/DialoGPT-medium \
  --dataset open_platypus \
  --recipe pruning_recipe.yaml \
  --output_dir ./output
```

#### 2. Python API One-Shot Optimization
```python
from sparseml.transformers import oneshot

oneshot(
    model="microsoft/DialoGPT-medium",
    dataset="gsm8k", 
    recipe="quantization_recipe.yaml",
    output_dir="./quantized_model"
)
```

#### 3. Sequential Stage Processing
```python
# Multi-stage recipe with alternating one-shot and training
sparseml.transformers.text_generation.apply(
    model="./base_model",
    recipe="staged_recipe.yaml",  # Contains multiple stages
    run_stages=True
)
```

Sources: [src/sparseml/transformers/finetune/text_generation.py:53-99](), [src/sparseml/transformers/finetune/README.md:1-110]()

### Key Integration Points

The integration leverages several key connection points with the broader SparseML ecosystem:

- **Session Management**: `sparseml.initialize()` and `sparseml.apply()` for lifecycle control
- **Recipe System**: YAML recipe parsing and variable substitution via `parse_recipe_variables()`
- **Modifier Framework**: Automatic application of pruning, quantization, and distillation modifiers
- **Export Pipeline**: Seamless transition from optimized PyTorch to deployment-ready ONNX

Sources: [src/sparseml/transformers/finetune/session_mixin.py:119-156](), [src/sparseml/transformers/export.py:87-94](), [src/sparseml/optim/__init__.py:18-31]()

## Integration with SparseML Core

The Transformers integration leverages the core SparseML components:

1. **Recipe System**: Defines the sparsification process
2. **Modifier Framework**: Implements sparsification techniques
3. **Session Management**: Manages the sparsification lifecycle
4. **Export System**: Handles model export and deployment

```mermaid
flowchart TD
    subgraph "SparseML Core"
        Recipe["Recipe System"]
        Modifiers["Modifier Framework"]
        Session["Session Management"]
        Export["Export System"]
    end
    
    subgraph "Transformers Integration"
        Trainer["SparseML Transformer Trainer"]
        Models["SparseAutoModel"]
        Tasks["Task-specific Implementations"]
    end
    
    Recipe --> Trainer
    Modifiers --> Trainer
    Session --> Trainer
    Export --> Transformers["Transformer Export"]
    
    Trainer --> Tasks
    Models --> Tasks
    Transformers --> Tasks
```

Sources: [src/sparseml/transformers/finetune/session_mixin.py:119-145](), [src/sparseml/__init__.py]()

The integration adds transformer-specific functionality while leveraging the established SparseML optimization framework.

## Summary

SparseML's Transformers integration enables optimization of transformer models through:

1. Extended trainer and model classes that integrate with the HuggingFace ecosystem
2. Support for various NLP tasks including text generation, classification, QA, and more
3. Flexible optimization workflows including fine-tuning with sparsification and one-shot optimization
4. Export capabilities for deployment on optimized inference engines

This integration makes it straightforward to optimize transformer models while maintaining their accuracy, resulting in faster and more efficient NLP applications.

---

# Page: YOLO Integration

# YOLO Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/yolov8/README.md](src/sparseml/yolov8/README.md)
- [src/sparseml/yolov8/__init__.py](src/sparseml/yolov8/__init__.py)
- [src/sparseml/yolov8/default.yaml](src/sparseml/yolov8/default.yaml)
- [src/sparseml/yolov8/export.py](src/sparseml/yolov8/export.py)
- [src/sparseml/yolov8/train.py](src/sparseml/yolov8/train.py)
- [src/sparseml/yolov8/trainers.py](src/sparseml/yolov8/trainers.py)
- [src/sparseml/yolov8/utils/__init__.py](src/sparseml/yolov8/utils/__init__.py)
- [src/sparseml/yolov8/utils/export_samples.py](src/sparseml/yolov8/utils/export_samples.py)
- [src/sparseml/yolov8/utils/helpers.py](src/sparseml/yolov8/utils/helpers.py)
- [src/sparseml/yolov8/val.py](src/sparseml/yolov8/val.py)
- [src/sparseml/yolov8/validators.py](src/sparseml/yolov8/validators.py)

</details>



## Purpose and Scope

The YOLO Integration provides comprehensive SparseML support for YOLOv8 (Ultralytics) models, enabling sparsification techniques like pruning and quantization for object detection, segmentation, and classification tasks. This integration extends Ultralytics' core classes with SparseML's `ScheduledModifierManager` and recipe system while maintaining compatibility with the original Ultralytics API.

For general framework integration concepts, see [Framework Registry and Auto-Detection](#5.4). For ONNX export functionality, see [ONNX Export System](#6.1).

## Architecture Overview

The YOLOv8 integration follows an inheritance-based architecture that extends Ultralytics classes with SparseML functionality. The integration maintains backward compatibility while adding recipe-driven sparsification capabilities.

```mermaid
graph TB
    subgraph "Ultralytics Base Classes"
        UBaseTrainer["BaseTraainer"]
        UDetectionTrainer["DetectionTrainer"]
        UClassificationTrainer["ClassificationTrainer"]  
        USegmentationTrainer["SegmentationTrainer"]
        UYOLO["YOLO"]
    end
    
    subgraph "SparseML Extensions"
        SparseTrainer["SparseTrainer"]
        SparseDetectionTrainer["SparseDetectionTrainer"]
        SparseClassificationTrainer["SparseClassificationTrainer"]
        SparseSegmentationTrainer["SparseSegmentationTrainer"]
        SparseYOLO["SparseYOLO"]
    end
    
    subgraph "SparseML Core"
        ScheduledModifierManager["ScheduledModifierManager"]
        Recipe["Recipe System"]
    end
    
    UBaseTrainer --> SparseTrainer
    UDetectionTrainer --> SparseDetectionTrainer
    UClassificationTrainer --> SparseClassificationTrainer
    USegmentationTrainer --> SparseSegmentationTrainer
    UYOLO --> SparseYOLO
    
    SparseTrainer --> SparseDetectionTrainer
    SparseTrainer --> SparseClassificationTrainer
    SparseTrainer --> SparseSegmentationTrainer
    
    SparseTrainer --> ScheduledModifierManager
    SparseYOLO --> ScheduledModifierManager
    ScheduledModifierManager --> Recipe
```

Sources: [src/sparseml/yolov8/trainers.py:89-592]()

## Core Components

### SparseTrainer Classes

The `SparseTrainer` class serves as the foundational extension of Ultralytics' `BaseTrainer`, integrating SparseML's modifier system into the training lifecycle.

```mermaid
graph TD
    subgraph "SparseTrainer Lifecycle"
        Init["__init__()"]
        SetupModel["setup_model()"]
        SetupTrain["_setup_train()"]
        TrainEpoch["Training Loop"]
        SaveModel["save_model()"]
    end
    
    subgraph "SparseML Integration Points"
        BuildManagers["_build_managers()"]
        ModifierManager["ScheduledModifierManager"]
        Callbacks["Training Callbacks"]
    end
    
    subgraph "Callback System"
        EpochStart["callback_on_train_epoch_start()"]
        BatchStart["callback_on_train_batch_start()"] 
        BatchEnd["callback_on_train_batch_end()"]
        EpochEnd["callback_on_train_epoch_end()"]
        Teardown["callback_teardown()"]
    end
    
    Init --> SetupModel
    SetupModel --> BuildManagers
    BuildManagers --> ModifierManager
    SetupTrain --> TrainEpoch
    TrainEpoch --> Callbacks
    Callbacks --> EpochStart
    Callbacks --> BatchStart
    Callbacks --> BatchEnd
    Callbacks --> EpochEnd
    TrainEpoch --> SaveModel
    SaveModel --> Teardown
```

Key responsibilities of `SparseTrainer`:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__` | Initialize managers and callbacks | [src/sparseml/yolov8/trainers.py:104-133]() |
| `_build_managers` | Create `ScheduledModifierManager` from recipe | [src/sparseml/yolov8/trainers.py:228-263]() |
| `_setup_train` | Initialize training with SparseML integration | [src/sparseml/yolov8/trainers.py:292-367]() |
| `save_model` | Extend checkpoints with recipe information | [src/sparseml/yolov8/trainers.py:468-514]() |

Sources: [src/sparseml/yolov8/trainers.py:89-530]()

### Task-Specific Trainer Classes

The integration provides specialized trainers for each YOLOv8 task:

```mermaid
graph LR
    SparseTrainer --> SparseDetectionTrainer
    SparseTrainer --> SparseClassificationTrainer
    SparseTrainer --> SparseSegmentationTrainer
    
    subgraph "Validator Integration"
        SparseDetectionTrainer --> SparseDetectionValidator
        SparseClassificationTrainer --> SparseClassificationValidator
        SparseSegmentationTrainer --> SparseSegmentationValidator
    end
    
    subgraph "Loss Names Configuration"
        SparseDetectionTrainer --> DetectionLoss["box_loss, cls_loss, dfl_loss"]
        SparseClassificationTrainer --> ClassificationLoss["loss"]
        SparseSegmentationTrainer --> SegmentationLoss["box_loss, seg_loss, cls_loss, dfl_loss"]
    end
```

Sources: [src/sparseml/yolov8/trainers.py:532-556](), [src/sparseml/yolov8/validators.py:198-207]()

### SparseYOLO Class

The `SparseYOLO` class extends the Ultralytics `YOLO` class to handle SparseML checkpoints and integrate with the sparsification workflow.

```mermaid
graph TD
    subgraph "SparseYOLO Initialization"
        Constructor["__init__(model, task)"]
        CheckSparseML["Check if SparseML Checkpoint"]
        LoadModel["_load()"]
        SetTrainerClasses["Set Sparse Trainer Classes"]
    end
    
    subgraph "Checkpoint Handling"
        ZooModel["Zoo Model (zoo:*)"]
        SparseMLCheckpoint["SparseML Checkpoint"]
        UltralyticsCheckpoint["Ultralytics Checkpoint"]
    end
    
    subgraph "Method Overrides"
        Train["train()"]
        Export["export()"]
        Val["val()"]
    end
    
    Constructor --> CheckSparseML
    CheckSparseML --> ZooModel
    CheckSparseML --> SparseMLCheckpoint
    CheckSparseML --> UltralyticsCheckpoint
    LoadModel --> SetTrainerClasses
    SetTrainerClasses --> Train
    SetTrainerClasses --> Export
    SetTrainerClasses --> Val
```

Key features of `SparseYOLO`:

- **Zoo Model Support**: Handles `zoo:` prefixed model identifiers for SparseZoo integration
- **Checkpoint Detection**: Automatically detects SparseML vs Ultralytics checkpoints
- **Recipe Application**: Applies stored recipes from checkpoints during model loading
- **Export Integration**: Supports one-shot optimization and ONNX export with recipes

Sources: [src/sparseml/yolov8/trainers.py:558-897]()

## Training Workflow

The training workflow integrates SparseML's modifier system into Ultralytics' training loop through callbacks and manager integration.

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant SparseYOLO as "SparseYOLO"
    participant SparseTrainer as "SparseTrainer"
    participant Manager as "ScheduledModifierManager"
    participant Model as "YOLO Model"
    
    CLI->>SparseYOLO: train(**kwargs)
    SparseYOLO->>SparseTrainer: Initialize with config
    SparseTrainer->>SparseTrainer: setup_model()
    SparseTrainer->>Manager: from_yaml(recipe)
    Manager->>Model: apply_structure()
    
    loop Training Epochs
        SparseTrainer->>Manager: epoch callbacks
        Manager->>Model: apply modifiers
        SparseTrainer->>SparseTrainer: optimizer_step()
        SparseTrainer->>Manager: batch callbacks
    end
    
    SparseTrainer->>SparseTrainer: save_model()
    Note over SparseTrainer: Include recipe in checkpoint
```

### Recipe Integration Points

| Training Phase | Integration Method | Code Reference |
|---------------|-------------------|----------------|
| Model Setup | `_build_managers()` creates manager from recipe | [src/sparseml/yolov8/trainers.py:228-263]() |
| Training Setup | Manager modifies optimizer and scaler | [src/sparseml/yolov8/trainers.py:349-363]() |
| Epoch Start | QAT detection disables EMA/AMP | [src/sparseml/yolov8/trainers.py:410-428]() |
| Batch Processing | Emulated steps for gradient accumulation | [src/sparseml/yolov8/trainers.py:437-448]() |
| Model Saving | Recipe preserved in checkpoint | [src/sparseml/yolov8/trainers.py:506-508]() |

Sources: [src/sparseml/yolov8/trainers.py:89-530]()

## Export and Deployment

The export system supports both standard ONNX export and one-shot optimization workflows.

```mermaid
graph TD
    subgraph "Export Workflow"
        StartExport["export(**kwargs)"]
        CheckOneShot["One-shot Recipe?"]
        ApplyOneShot["Apply One-shot Optimization"]
        CreateExporter["ModuleExporter"]
        ExportONNX["export_onnx()"]
        OptimizeGraph["Graph Optimization"]
        CreateDeployment["Create Deployment Package"]
    end
    
    subgraph "One-shot Integration"
        OneShotManager["ScheduledModifierManager.from_yaml()"]
        GradSampler["create_grad_sampler()"]
        ApplyManager["manager.apply()"]
    end
    
    subgraph "Export Outputs"
        ONNXModel["model.onnx"]
        Recipe["recipe.yaml"]
        Config["config.json"]
        Samples["sample-inputs/outputs"]
    end
    
    StartExport --> CheckOneShot
    CheckOneShot -->|Yes| OneShotManager
    OneShotManager --> GradSampler
    GradSampler --> ApplyManager
    ApplyManager --> CreateExporter
    CheckOneShot -->|No| CreateExporter
    CreateExporter --> ExportONNX
    ExportONNX --> OptimizeGraph
    OptimizeGraph --> CreateDeployment
    CreateDeployment --> ONNXModel
    CreateDeployment --> Recipe
    CreateDeployment --> Config
    CreateDeployment --> Samples
```

### Export Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| One-shot Optimization | Apply recipes without training | [src/sparseml/yolov8/trainers.py:690-729]() |
| Sample Export | Generate input/output samples for validation | [src/sparseml/yolov8/utils/export_samples.py:47-139]() |
| Recipe Preservation | Include recipes in deployment package | [src/sparseml/yolov8/trainers.py:830-838]() |
| Graph Optimization | ONNX-specific optimizations | [src/sparseml/yolov8/trainers.py:782-787]() |

Sources: [src/sparseml/yolov8/trainers.py:660-897](), [src/sparseml/yolov8/utils/export_samples.py:25-203]()

## CLI Interface

The integration provides three main CLI commands that mirror Ultralytics functionality while adding SparseML capabilities.

```mermaid
graph LR
    subgraph "CLI Commands"
        TrainCLI["sparseml.yolov8.train"]
        ExportCLI["sparseml.yolov8.export"] 
        ValCLI["sparseml.yolov8.val"]
    end
    
    subgraph "Core Classes"
        TrainCLI --> SparseYOLO
        ExportCLI --> SparseYOLO
        ValCLI --> SparseYOLO
    end
    
    subgraph "Key Parameters"
        Recipe["--recipe"]
        RecipeArgs["--recipe-args"]
        OneShot["--one-shot"]
        ExportSamples["--export-samples"]
    end
    
    TrainCLI --> Recipe
    TrainCLI --> RecipeArgs
    ExportCLI --> OneShot
    ExportCLI --> ExportSamples
```

### Command Summary

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `sparseml.yolov8.train` | Train with sparsification recipes | `--recipe`, `--recipe-args`, `--task` |
| `sparseml.yolov8.export` | Export to ONNX with optimization | `--one-shot`, `--export-samples`, `--save-one-shot-torch` |
| `sparseml.yolov8.val` | Validate models with SparseML integration | `--model`, `--data`, `--task` |

Sources: [src/sparseml/yolov8/train.py:28-231](), [src/sparseml/yolov8/export.py:27-104](), [src/sparseml/yolov8/val.py:21-92]()

## Configuration System

The integration uses a YAML-based configuration system that extends Ultralytics' default configuration with SparseML-specific options.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        DefaultYAML["default.yaml"]
        UltralyticsConfig["Ultralytics Config"]
        SparseMLConfig["SparseML Extensions"]
    end
    
    subgraph "SparseML Options"
        Recipe["recipe: null"]
        RecipeArgs["recipe_args: null"] 
        DatasetsDir["datasets_dir: null"]
    end
    
    subgraph "Runtime Configuration"
        CLIArgs["CLI Arguments"]
        ConfigOverrides["Config Overrides"]
        FinalConfig["Final Configuration"]
    end
    
    DefaultYAML --> Recipe
    DefaultYAML --> RecipeArgs
    DefaultYAML --> DatasetsDir
    UltralyticsConfig --> DefaultYAML
    SparseMLConfig --> DefaultYAML
    CLIArgs --> ConfigOverrides
    ConfigOverrides --> FinalConfig
    DefaultYAML --> FinalConfig
```

### Configuration Loading

The configuration system supports multiple override mechanisms:

1. **Default Configuration**: [src/sparseml/yolov8/default.yaml:1-119]()
2. **CLI Arguments**: Override defaults through command-line flags
3. **Recipe Variables**: Dynamic recipe parameter substitution through `--recipe-args`
4. **Environment Detection**: Automatic dataset path resolution

Key configuration constants:

```python
DEFAULT_SPARSEML_CONFIG_PATH = Path(__file__).resolve().parent / "default.yaml"
DEFAULT_CFG_DICT = yaml_load(DEFAULT_SPARSEML_CONFIG_PATH)
DEFAULT_CFG = IterableSimpleNamespace(**DEFAULT_CFG_DICT)
```

Sources: [src/sparseml/yolov8/trainers.py:80-87](), [src/sparseml/yolov8/default.yaml:1-119]()

## Validation and Metrics

The validation system extends Ultralytics validators with SparseML-aware functionality, particularly for handling quantized models and gradient-enabled predictions.

```mermaid
graph TD
    subgraph "Validator Classes"
        SparseValidator["SparseValidator"]
        SparseDetectionValidator["SparseDetectionValidator"]
        SparseClassificationValidator["SparseClassificationValidator"]
        SparseSegmentationValidator["SparseSegmentationValidator"]
    end
    
    subgraph "Validation Features"
        QATHandling["QAT Model Handling"]
        GradDetachment["Gradient Detachment"]
        MetricsCollection["Metrics Collection"]
        LossComputation["Loss Computation"]
    end
    
    SparseValidator --> QATHandling
    SparseValidator --> GradDetachment
    SparseValidator --> MetricsCollection
    SparseValidator --> LossComputation
    
    SparseValidator --> SparseDetectionValidator
    SparseValidator --> SparseClassificationValidator
    SparseValidator --> SparseSegmentationValidator
```

### QAT-Specific Handling

The validation system includes special handling for Quantization-Aware Training (QAT):

- **EMA Disabling**: During QAT, EMA models are disabled for validation
- **Gradient Detachment**: Predictions are detached to prevent gradient flow during metrics computation
- **Model Selection**: Validates non-averaged QAT models instead of EMA models

Sources: [src/sparseml/yolov8/validators.py:35-207]()

---

# Page: Framework Registry and Auto-Detection

# Framework Registry and Auto-Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/__init__.py](src/sparseml/keras/__init__.py)
- [src/sparseml/onnx/__init__.py](src/sparseml/onnx/__init__.py)
- [src/sparseml/openpifpaf/__init__.py](src/sparseml/openpifpaf/__init__.py)
- [src/sparseml/pytorch/image_classification/__init__.py](src/sparseml/pytorch/image_classification/__init__.py)
- [src/sparseml/pytorch/torchvision/__init__.py](src/sparseml/pytorch/torchvision/__init__.py)
- [src/sparseml/tensorflow_v1/__init__.py](src/sparseml/tensorflow_v1/__init__.py)
- [src/sparseml/transformers/__init__.py](src/sparseml/transformers/__init__.py)
- [src/sparseml/transformers/utils/__init__.py](src/sparseml/transformers/utils/__init__.py)
- [src/sparseml/yolact/__init__.py](src/sparseml/yolact/__init__.py)
- [src/sparseml/yolov5/__init__.py](src/sparseml/yolov5/__init__.py)

</details>



## Purpose and Scope

This document explains how SparseML automatically detects and manages integration with different machine learning frameworks. The framework registry system handles dependency validation, auto-installation of missing components, and provides a unified interface for framework-specific functionality across PyTorch, Transformers, ONNX, and legacy frameworks.

For information about specific framework integrations and their APIs, see [PyTorch Integration](#5.1), [Transformers Integration](#5.2), and [YOLO Integration](#5.3).

## Framework Detection Architecture

SparseML employs a multi-layered approach to framework detection and management, combining static checks, dynamic imports, and auto-installation mechanisms.

### Detection Flow Diagram

```mermaid
flowchart TD
    A["Import sparseml.{framework}"] --> B["Framework Detection Check"]
    B --> C{"Framework Available?"}
    C -->|Yes| D["Validate Installation"]
    C -->|No| E["Auto-Installation Check"]
    
    D --> F{"Valid Version?"}
    F -->|Yes| G["Initialize Framework Components"]
    F -->|No| H["Raise Installation Error"]
    
    E --> I{"Auto-install Enabled?"}
    I -->|Yes| J["Install Dependencies"]
    I -->|No| K["Raise ImportError"]
    
    J --> L{"Installation Success?"}
    L -->|Yes| D
    L -->|No| M["Raise Installation Error"]
    
    G --> N["Register Analytics Event"]
    N --> O["Load Framework-Specific Modules"]
```

Sources: [src/sparseml/transformers/__init__.py:23-24](), [src/sparseml/yolov5/__init__.py:25-49](), [src/sparseml/yolact/__init__.py:37-109]()

## Core Detection Functions

### Standard Framework Detection Interface

Most framework modules implement a common detection interface with three key functions:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `detect_framework` | Identifies if framework is available | `bool` or `Framework` object |
| `framework_info` | Returns framework version and metadata | `dict` |
| `is_supported` | Checks if framework version is supported | `bool` |

```mermaid
classDiagram
    class FrameworkDetection {
        +detect_framework() bool
        +framework_info() dict
        +is_supported() bool
    }
    
    class KerasFramework {
        +detect_framework()
        +framework_info()
        +is_supported()
    }
    
    class TensorFlowV1Framework {
        +detect_framework()
        +framework_info()
        +is_supported()
    }
    
    class ONNXFramework {
        +detect_framework()
        +framework_info()
        +is_supported()
    }
    
    FrameworkDetection <|-- KerasFramework
    FrameworkDetection <|-- TensorFlowV1Framework
    FrameworkDetection <|-- ONNXFramework
```

Sources: [src/sparseml/keras/__init__.py:31](), [src/sparseml/tensorflow_v1/__init__.py:31](), [src/sparseml/onnx/__init__.py:25]()

## Framework-Specific Detection Mechanisms

### Transformers Integration Detection

The Transformers framework uses a dedicated installation check:

```mermaid
flowchart LR
    A["check_transformers_install()"] --> B["Validate HuggingFace Installation"]
    B --> C["Check Required Dependencies"]
    C --> D["Send Analytics Event"]
    D --> E["Initialize SparseAutoModel Components"]
```

The system validates that the Hugging Face Transformers library is properly installed before exposing `SparseAutoModel`, `SparseAutoConfig`, and other transformers-specific classes.

Sources: [src/sparseml/transformers/__init__.py:21-23](), [src/sparseml/transformers/__init__.py:30-37]()

### PyTorch Ecosystem Detection

PyTorch-based frameworks employ dependency validation with specific error messaging:

```mermaid
flowchart TD
    A["Import PyTorch Module"] --> B{"cv2 Available?"}
    B -->|No| C["Raise ImportError with install instruction"]
    B -->|Yes| D{"torchvision Available?"}
    D -->|No| C
    D -->|Yes| E{"Domain-specific deps Available?"}
    E -->|No| C
    E -->|Yes| F["Initialize Components"]
    
    G["yolov5 module"] --> H{"yolov5 Available?"}
    H -->|No| I["Check NeuralMagic Fork"]
    I --> J["Raise ImportError with nn-yolov5 instruction"]
    H -->|Yes| K["Validate NM Integration"]
```

Sources: [src/sparseml/pytorch/torchvision/__init__.py:18-22](), [src/sparseml/yolov5/__init__.py:25-31](), [src/sparseml/yolov5/__init__.py:38-49]()

## Auto-Installation System

### YOLACT Auto-Installation Mechanism

The YOLACT integration demonstrates the most sophisticated auto-installation system:

```mermaid
flowchart TD
    A["_autoinstall_yolact()"] --> B["Check Dependency List"]
    B --> C["_autoinstall_dependency()"]
    C --> D["_check_if_dependency_installed()"]
    D --> E{"Dependency Installed?"}
    
    E -->|Yes| F["Validate NM Integration Flag"]
    E -->|No| G{"NM_NO_AUTOINSTALL Set?"}
    
    F --> H{"NM_INTEGRATED=True?"}
    H -->|Yes| I["Success"]
    H -->|No| J["Raise ImportError"]
    
    G -->|Yes| K["Skip Installation"]
    G -->|No| L["Execute pip install"]
    
    L --> M["_get_yolact_install_link()"]
    M --> N["Build Version-Specific URL"]
    N --> O["subprocess.check_call()"]
    O --> P{"Installation Success?"}
    
    P -->|Yes| D
    P -->|No| Q["Raise ValueError with Debug Info"]
```

### Version-Aware URL Generation

The auto-installation system dynamically generates installation URLs based on SparseML version:

| Version Type | URL Pattern | Example |
|--------------|-------------|---------|
| Release | `v{major_minor}` | `v1.7` |
| Development | `nightly` | `nightly` |

Sources: [src/sparseml/yolact/__init__.py:37-136](), [src/sparseml/yolact/__init__.py:125-133]()

## Dependency Validation Patterns

### Import-Based Validation

Standard pattern used across framework modules:

```mermaid
flowchart LR
    A["try: import framework"] --> B{"Import Success?"}
    B -->|Yes| C["Continue Initialization"]
    B -->|No| D["ImportError with Install Instructions"]
    
    E["Specialized Validation"] --> F["Check NM_INTEGRATED Flag"]
    F --> G{"Custom Fork Required?"}
    G -->|Yes| H["Validate Fork Attributes"]
    G -->|No| I["Standard Validation"]
```

### Error Message Templates

Framework modules provide specific installation guidance:

| Framework | Error Pattern | Install Command |
|-----------|---------------|-----------------|
| YOLOv5 | Missing nn-yolov5 | `pip install nn-yolov5` |
| Torchvision | Missing sparseml[torchvision] | `pip install sparseml[torchvision]` |
| OpenPifPaf | Missing sparseml[openpifpaf] | `pip install sparseml[openpifpaf]` |

Sources: [src/sparseml/yolov5/__init__.py:43-46](), [src/sparseml/pytorch/torchvision/__init__.py:22](), [src/sparseml/openpifpaf/__init__.py:23]()

## Analytics Integration

### Framework Usage Tracking

Each framework initialization triggers analytics events following a consistent pattern:

```mermaid
flowchart LR
    A["Framework Import"] --> B["_analytics.send_event()"]
    B --> C["Event Pattern: python__{framework}__init"]
    
    D["transformers"] --> E["python__transformers__init"]
    F["yolov5"] --> G["python__yolov5__init"]
    H["keras"] --> I["python__keras__init"]
    J["onnx"] --> K["python__onnx__init"]
```

This tracking enables SparseML to understand framework adoption patterns and optimize integration priorities.

Sources: [src/sparseml/transformers/__init__.py:24](), [src/sparseml/yolov5/__init__.py:33](), [src/sparseml/keras/__init__.py:35](), [src/sparseml/onnx/__init__.py:29]()

## Legacy Framework Handling

### Deprecation Management

Legacy frameworks include deprecation warnings while maintaining functionality:

```mermaid
flowchart TD
    A["Import Legacy Framework"] --> B["deprecation_warning()"]
    B --> C["Display Deprecation Message"]
    C --> D["Initialize Framework Components"]
    D --> E["Send Analytics Event"]
    
    F["Keras/TensorFlow v1"] --> G["'deprecated and will be removed'"]
    G --> H["Continue Normal Operation"]
```

The system ensures backward compatibility while guiding users toward supported alternatives.

Sources: [src/sparseml/keras/__init__.py:24-26](), [src/sparseml/tensorflow_v1/__init__.py:24-26]()

## Integration Points

### Module Import Chain

The framework registry integrates with SparseML's broader architecture through standardized import patterns:

```mermaid
flowchart TD
    A["sparseml.{framework}"] --> B["Framework Detection"]
    B --> C["Analytics Tracking"]
    C --> D["Component Loading"]
    
    D --> E["Base Classes"]
    D --> F["Sparsification Tools"]
    D --> G["Export Utilities"]
    
    H["Framework-Agnostic Core"] --> I["ScheduledModifierManager"]
    I --> J["Recipe System"]
    
    E --> I
    F --> I
    G --> K["ONNX Export Pipeline"]
```

This architecture ensures that framework-specific implementations can leverage core SparseML functionality while providing specialized capabilities for each supported framework.

Sources: [src/sparseml/transformers/__init__.py:27-37](), [src/sparseml/keras/__init__.py:30-32](), [src/sparseml/onnx/__init__.py:23-26]()

---

# Page: Model Export and Deployment

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/export/__init__.py](src/sparseml/export/__init__.py)
- [src/sparseml/export/export.py](src/sparseml/export/export.py)
- [src/sparseml/export/export_data.py](src/sparseml/export/export_data.py)
- [src/sparseml/export/helpers.py](src/sparseml/export/helpers.py)
- [src/sparseml/integration_helper_functions.py](src/sparseml/integration_helper_functions.py)
- [src/sparseml/pytorch/image_classification/integration_helper_functions.py](src/sparseml/pytorch/image_classification/integration_helper_functions.py)
- [src/sparseml/transformers/integration_helper_functions.py](src/sparseml/transformers/integration_helper_functions.py)
- [src/sparseml/transformers/utils/helpers.py](src/sparseml/transformers/utils/helpers.py)
- [src/sparseml/transformers/utils/load_task_dataset.py](src/sparseml/transformers/utils/load_task_dataset.py)
- [tests/sparseml/export/image_classification/test_image_classification.py](tests/sparseml/export/image_classification/test_image_classification.py)
- [tests/sparseml/export/transformers/test_generative_transformers.py](tests/sparseml/export/transformers/test_generative_transformers.py)
- [tests/sparseml/export/transformers/test_transformers.py](tests/sparseml/export/transformers/test_transformers.py)
- [tests/sparseml/transformers/test_integration_helper_functions.py](tests/sparseml/transformers/test_integration_helper_functions.py)
- [tests/sparseml/transformers/utils/test_initializers.py](tests/sparseml/transformers/utils/test_initializers.py)

</details>



This page explains how to export trained SparseML models to formats suitable for deployment, and describes the process of preparing models for inference in production environments. For information about training with SparseML, see [Core Concepts](#3) and [Framework Integrations](#5).

## Export Overview

SparseML provides a unified export system through the `export()` function that converts trained PyTorch models into optimized ONNX format for deployment. The export process includes:

1. Loading and preparing the model using integration-specific helpers
2. Converting models to ONNX format with appropriate optimizations
3. Generating sample inputs/outputs for testing
4. Creating a deployment package with all necessary files
5. Validating the exported model for correctness and structure

The primary export format is **ONNX** for deployment with DeepSparse or other ONNX-compatible runtimes.

Export Process Flow:
```mermaid
flowchart TD
    SourcePath["source_path"] --> ExportFunction["export()"]
    Model["model (PyTorch)"] --> ExportFunction
    ExportFunction --> ResolveIntegration["resolve_integration()"]
    
    ResolveIntegration --> CreateModel["helper_functions.create_model()"]
    ResolveIntegration --> CreateDataLoader["helper_functions.create_data_loader()"]
    
    CreateModel --> ModelExport["helper_functions.export()"]
    CreateDataLoader --> ModelExport
    
    ModelExport --> ONNXFile["model.onnx"]
    ONNXFile --> ApplyOptimizations["helper_functions.apply_optimizations()"]
    
    ApplyOptimizations --> CreateDeployment["create_deployment_folder()"]
    CreateDeployment --> DeploymentPackage["deployment/"]
    
    DeploymentPackage --> ValidateStructure["validate_structure()"]
    DeploymentPackage --> ValidateCorrectness["validate_correctness()"]
```

Sources: [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:38-78]()

## Export Architecture

The export functionality in SparseML is built around the `IntegrationHelperFunctions` registry system and the main `export()` function:

Integration Helper Functions Architecture:
```mermaid
flowchart TD
    ExportFunction["export()"] --> ResolveIntegration["resolve_integration()"]
    
    ResolveIntegration --> LoadRegistry["IntegrationHelperFunctions.load_from_registry()"]
    
    LoadRegistry --> TransformersHelper["Transformers()"]
    LoadRegistry --> ImageClassificationHelper["ImageClassification()"]
    
    subgraph "Helper Function Interface"
        CreateModel["create_model()"]
        CreateDataLoader["create_data_loader()"]
        CreateDummyInput["create_dummy_input()"]
        ExportModel["export()"]
        ApplyOptimizations["apply_optimizations()"]
        CreateDataSamples["create_data_samples()"]
    end
    
    TransformersHelper --> CreateModel
    TransformersHelper --> CreateDataLoader
    TransformersHelper --> CreateDummyInput
    TransformersHelper --> ExportModel
    TransformersHelper --> ApplyOptimizations
    TransformersHelper --> CreateDataSamples
    
    ImageClassificationHelper --> CreateModel
    ImageClassificationHelper --> CreateDataLoader
    ImageClassificationHelper --> CreateDummyInput
    ImageClassificationHelper --> ExportModel
    ImageClassificationHelper --> CreateDataSamples
```

### Core Components

1. **export()**: The main export function that orchestrates the entire export process
2. **IntegrationHelperFunctions**: Registry-based system for framework-specific export functionality
3. **create_deployment_folder()**: Creates standardized deployment packages
4. **Integration-specific optimizations**: Framework-specific graph optimizations like KV-cache injection for transformers

The `IntegrationHelperFunctions` class defines the contract for framework-specific operations:

| Function | Purpose | Returns |
|----------|---------|---------|
| `create_model()` | Load and prepare model for export | `(torch.nn.Module, Dict[str, Any])` |
| `create_data_loader()` | Create data loader for sampling/validation | `(DataLoader, Dict[str, Any])` |
| `create_dummy_input()` | Generate dummy input for export | `torch.Tensor` |
| `export()` | Convert model to ONNX | `str` (path to exported model) |
| `apply_optimizations()` | Apply framework-specific optimizations | `None` |
| `create_data_samples()` | Generate sample inputs/outputs | `(List, List, List)` |

Sources: [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:137-231](), [src/sparseml/transformers/integration_helper_functions.py:229-264]()

## Export Format

SparseML exports models to **ONNX format** for deployment with DeepSparse or other ONNX-compatible runtimes. The export process produces:

| File | Purpose | Required |
|------|---------|----------|
| `model.onnx` | Main ONNX model file | ✅ |
| `model.data` | External weight data (for large models) | Optional |
| `config.json` | Model configuration | ✅ |
| Sample files | Input/output samples for testing | Optional |

### External Data Handling

For large models, weights can be stored externally to improve loading performance:

```python
export(
    source_path="path/to/model",
    target_path="path/to/export", 
    save_with_external_data=True,
    external_data_chunk_size_mb=100  # Split into 100MB chunks
)
```

Sources: [src/sparseml/export/export.py:366-371](), [src/sparseml/export/helpers.py:304-335]()

## Export Process

### Using the Export API

The high-level export API simplifies the export process:

```python
from sparseml import export

# Export from a file path
export(
    source_path="path/to/model",
    target_path="path/to/export",
    task="text-generation",  # For transformers
    num_export_samples=10,
    validate_correctness=True
)

# Or export directly from model objects
export(
    model=my_pytorch_model,
    tokenizer=my_tokenizer,  # For transformers
    target_path="path/to/export",
    task="text-generation",
    num_export_samples=10
)
```

Sources: [src/sparseml/export/export.py:89-385]()

### Export Configuration Options

The `export()` function provides comprehensive configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source_path` | `str/Path` | - | Path to model directory or model file |
| `target_path` | `str/Path` | `source_path` | Export destination directory |
| `model` | `torch.nn.Module` | `None` | Direct model object (alternative to `source_path`) |
| `tokenizer` | `PreTrainedTokenizer` | `None` | Tokenizer for transformer models |
| `onnx_model_name` | `str` | `"model.onnx"` | Name of exported ONNX file |
| `deployment_target` | `str` | `"deepsparse"` | Target deployment engine |
| `opset` | `int` | Latest | ONNX opset version |
| `num_export_samples` | `int` | `0` | Number of sample inputs/outputs to generate |
| `recipe` | `str/Path` | `None` | Sparsification recipe to apply |
| `graph_optimizations` | `str/List[str]` | `"all"` | Optimizations to apply |
| `validate_correctness` | `bool` | `False` | Validate output correctness |
| `validate_structure` | `bool` | `True` | Validate deployment folder structure |
| `integration` | `str` | Auto-detect | Force specific integration |
| `task` | `str` | `None` | Task type (required for transformers) |

Sources: [src/sparseml/export/export.py:89-180]()

### Framework-Specific Export

SparseML provides specialized export functionality through integration-specific helper functions:

#### Transformers Integration

The `Transformers` helper class handles transformer models with task-specific configurations:

```mermaid
flowchart TD
    CreateModel["create_model()"] --> InitializeConfig["initialize_config()"]
    CreateModel --> InitializeTokenizer["initialize_tokenizer()"]
    CreateModel --> InitializeSparseModel["initialize_sparse_model()"]
    
    CreateDataLoader["create_data_loader()"] --> LoadTaskDataset["load_task_dataset()"]
    LoadTaskDataset --> TextGeneration["TextGenerationDataset"]
    LoadTaskDataset --> QADataset["QA Dataset"]
    LoadTaskDataset --> TokenClassification["Token Classification Dataset"]
    
    Export["export()"] --> ExportTorchModel["export_model()"]
    ExportTorchModel --> ONNXModel["model.onnx"]
    
    ApplyOptimizations["apply_optimizations()"] --> KVCacheInjection["apply_kv_cache_injection()"]
```

**Task-Specific Features:**

| Task | Required Files | Optimizations | Special Handling |
|------|---------------|---------------|------------------|
| `text-generation` | `special_tokens_map.json`, `model-orig.onnx` | KV-cache injection | Past key-value removal from config |
| `qa`, `text-classification` | Standard tokenizer files | None | Standard transformer export |
| `token-classification` | Standard tokenizer files | None | Label mapping handling |

#### Image Classification Integration  

The `ImageClassification` helper handles computer vision models:

| Feature | Implementation | Files |
|---------|---------------|-------|
| Model loading | `create_image_classification_model()` | `model.pth` |
| Data handling | `get_dataset_and_dataloader()` | Dataset-specific |
| Dummy input | Configurable image size | Generated tensors |

Sources: [src/sparseml/transformers/integration_helper_functions.py:54-264](), [src/sparseml/pytorch/image_classification/integration_helper_functions.py:34-152]()

## Deployment Structure

The `create_deployment_folder()` function creates a standardized deployment package structure:

Deployment Folder Structure:
```mermaid
flowchart TD
    TargetPath["target_path/"] --> DeploymentDir["deployment/"]
    
    DeploymentDir --> ModelONNX["model.onnx"]
    DeploymentDir --> ConfigJSON["config.json"]
    
    subgraph "Transformers Mandatory Files"
        DeploymentDir --> TokenizerConfig["tokenizer_config.json"]
    end
    
    subgraph "Transformers Optional Files"
        DeploymentDir --> TokenizerJSON["tokenizer.json"]
        DeploymentDir --> TokenizerModel["tokenizer.model"]
    end
    
    subgraph "Text Generation Specific"
        DeploymentDir --> SpecialTokensMap["special_tokens_map.json"]
        DeploymentDir --> ModelOrig["model-orig.onnx"]
        DeploymentDir --> VocabJSON["vocab.json"]
        DeploymentDir --> MergesTXT["merges.txt"]
    end
    
    subgraph "Large Model Support"
        DeploymentDir --> ModelData["model.data"]
        DeploymentDir --> ModelDataChunks["model.data.0, model.data.1, ..."]
    end
```

### Deployment File Categories

The deployment structure is defined by integration-specific file lists:

**Transformers Integration:**
```python
MANDATORY_DEPLOYMENT_FILES = {
    "model.onnx",
    "tokenizer_config.json", 
    "config.json"
}

# For text generation tasks:
NLG_MANDATORY_DEPLOYMENT_FILES = {
    "special_tokens_map.json"
}

NLG_OPTIONAL_DEPLOYMENT_FILES = {
    "model-orig.onnx",  # Pre-optimization model
    "vocab.json",
    "merges.txt"
}
```

**Image Classification Integration:**
```python
deployment_directory_files_mandatory = ["model.onnx"]
deployment_directory_files_optional = []
```

### File Movement Logic

The `create_deployment_folder()` function implements specific logic for file handling:

1. **ONNX files** (`.onnx`, `.data`): Moved from `target_path` to deployment folder
2. **Framework files**: Copied from `source_path` to deployment folder  
3. **Generated files**: Created directly in deployment folder (config, tokenizer for instantiated models)

Sources: [src/sparseml/export/helpers.py:114-186](), [src/sparseml/transformers/utils/helpers.py:79-98](), [src/sparseml/transformers/integration_helper_functions.py:240-245]()

## Optimizations

SparseML applies various optimizations to exported models:

### Common Optimizations

- **Batch Norm Fusing**: Folding batch normalization layers into convolutions
- **Identity Folding**: Removing unnecessary identity operations
- **Constant Folding**: Pre-computing constant parts of the graph
- **Quantization Conversions**: Converting QAT models to fully quantized ONNX models

### Framework-Specific Optimizations

- **Transformers**: KV-cache injection for faster text generation inference
- **Image Classification**: Image preprocessing optimizations

Sources: [src/sparseml/pytorch/utils/exporter.py:417-598](). [src/sparseml/transformers/utils/optimizations.py:1-100](). [src/sparseml/transformers/integration_helper_functions.py:211-226]()

## Validation

The export process includes validation steps to ensure the exported model behaves correctly:

1. **Correctness Validation**: Comparing outputs between the original and exported models
2. **Structure Validation**: Ensuring all required files are present in the deployment folder

Sources: [src/sparseml/export/export.py:346-385](). [src/sparseml/export/validators.py:1-100]()

## External Data Handling

For large models, the ONNX export can split weight data into external files:

```python
# Export with external data
export(
    source_path="path/to/model",
    target_path="path/to/export",
    save_with_external_data=True,
    external_data_chunk_size_mb=100  # Size of each chunk in MB
)
```

This approach improves loading times and memory efficiency for large models like transformers.

Sources: [src/sparseml/export/helpers.py:257-299](). [src/sparseml/export/export.py:89-385]()

## Command Line Interface

The export CLI provides comprehensive options for model export:

```bash
sparseml.export SOURCE_PATH \
    --target_path path/to/export \
    --onnx_model_name model.onnx \
    --deployment_target deepsparse \
    --opset 13 \
    --num_export_samples 10 \
    --recipe path/to/recipe.yaml \
    --deployment_directory_name deployment \
    --device cpu \
    --graph_optimizations all \
    --validate_correctness False \
    --validate_structure True \
    --integration transformers \
    --sample_data path/to/samples.npz \
    --task text-generation
```

### Available CLI Options

| Option | Type | Description |
|--------|------|-------------|
| `--target_path` | `str` | Export destination (defaults to source_path) |
| `--onnx_model_name` | `str` | ONNX filename (default: `model.onnx`) |
| `--deployment_target` | `str` | Target engine (`deepsparse` or `onnx`) |
| `--opset` | `int` | ONNX opset version |  
| `--save_with_external_data` | `bool` | Store weights externally |
| `--external_data_chunk_size_mb` | `int` | External data chunk size |
| `--num_export_samples` | `int` | Sample count to generate |
| `--recipe` | `str` | Sparsification recipe path |
| `--deployment_directory_name` | `str` | Deployment folder name |
| `--device` | `str` | Export device (`cpu`, `cuda`, etc.) |
| `--graph_optimizations` | `str` | Optimizations (`all`, `none`, or CSV list) |
| `--validate_correctness` | `bool` | Enable correctness validation |
| `--validate_structure` | `bool` | Enable structure validation |
| `--integration` | `str` | Force integration type |
| `--sample_data` | `str` | Path to numpy sample data |
| `--task` | `str` | Task type for transformers |

The CLI supports additional keyword arguments that are passed through to the integration helpers.

Sources: [src/sparseml/export/export.py:388-538]()

## Integration Examples

### Transformers Example

```python
from sparseml import export
from sparseml.transformers import SparseAutoModelForCausalLM, SparseAutoTokenizer

# Export from source path
export(
    source_path="roneneldan/TinyStories-1M",
    target_path="export-dir", 
    task="text-generation",
    num_export_samples=5,
    validate_correctness=True,
    data_args={"dataset": "ultrachat-200k"}
)

# Export from instantiated model
export(
    model=SparseAutoModelForCausalLM.from_pretrained("roneneldan/TinyStories-1M"),
    tokenizer=SparseAutoTokenizer.from_pretrained("roneneldan/TinyStories-1M"),
    target_path="export-dir",
    task="text-generation",
    sequence_length=384,
    num_export_samples=2
)
```

### Image Classification Example

```python
from sparseml import export
from sparseml.pytorch.image_classification.utils.helpers import create_model

# Export from model path
export(
    source_path="path/to/model", 
    target_path="export-dir",
    integration="image-classification",
    arch_key="resnet50",
    num_classes=1000,
    image_size=224,
    num_export_samples=10,
    dataset_name="imagenette",
    dataset_path="path/to/dataset"
)

# Export instantiated model
model, _ = create_model(
    checkpoint_path="model.pth",
    arch_key="resnet50", 
    num_classes=1000
)

export(
    model=model,
    target_path="export-dir",
    integration="image-classification",
    image_size=224,
    validate_correctness=True,
    num_export_samples=10
)
```

Sources: [tests/sparseml/export/transformers/test_generative_transformers.py:45-71](), [tests/sparseml/export/image_classification/test_image_classification.py:57-82]()

## Export for DeepSparse

The primary deployment target for SparseML is the DeepSparse Engine, which provides optimized inference for sparse models:

1. Export your model following the steps above
2. The deployment folder contains all files needed for DeepSparse
3. Load the model in DeepSparse:

```python
from deepsparse import Pipeline

# Load a transformer model
qa_pipeline = Pipeline.create(
    task="question-answering",
    model_path="path/to/deployment"
)

# Or load an image classification model
img_pipeline = Pipeline.create(
    task="image_classification",
    model_path="path/to/deployment"
)
```

Sources: [src/sparseml/export/export.py:89-146]()

---

# Page: ONNX Export System

# ONNX Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/export/__init__.py](src/sparseml/export/__init__.py)
- [src/sparseml/export/export.py](src/sparseml/export/export.py)
- [src/sparseml/export/export_data.py](src/sparseml/export/export_data.py)
- [src/sparseml/export/helpers.py](src/sparseml/export/helpers.py)
- [src/sparseml/integration_helper_functions.py](src/sparseml/integration_helper_functions.py)
- [src/sparseml/onnx/utils/graph_editor.py](src/sparseml/onnx/utils/graph_editor.py)
- [src/sparseml/onnx/utils/graph_optimizer.py](src/sparseml/onnx/utils/graph_optimizer.py)
- [src/sparseml/pytorch/image_classification/integration_helper_functions.py](src/sparseml/pytorch/image_classification/integration_helper_functions.py)
- [src/sparseml/transformers/integration_helper_functions.py](src/sparseml/transformers/integration_helper_functions.py)
- [src/sparseml/transformers/utils/helpers.py](src/sparseml/transformers/utils/helpers.py)
- [src/sparseml/transformers/utils/load_task_dataset.py](src/sparseml/transformers/utils/load_task_dataset.py)
- [tests/sparseml/export/image_classification/test_image_classification.py](tests/sparseml/export/image_classification/test_image_classification.py)
- [tests/sparseml/export/transformers/test_generative_transformers.py](tests/sparseml/export/transformers/test_generative_transformers.py)
- [tests/sparseml/export/transformers/test_transformers.py](tests/sparseml/export/transformers/test_transformers.py)
- [tests/sparseml/onnx/utils/test_graph_editor.py](tests/sparseml/onnx/utils/test_graph_editor.py)
- [tests/sparseml/transformers/test_integration_helper_functions.py](tests/sparseml/transformers/test_integration_helper_functions.py)
- [tests/sparseml/transformers/utils/test_initializers.py](tests/sparseml/transformers/utils/test_initializers.py)

</details>



The ONNX Export System provides a unified interface for converting trained models from various ML frameworks into optimized ONNX format suitable for deployment. This system handles framework-specific model loading, ONNX conversion, graph optimization, and deployment package creation across different model types including transformers, image classification, and computer vision models.

For information about framework integrations and model training, see [Framework Integrations](#5). For details about deployment with DeepSparse, see [DeepSparse Deployment](#6.2).

## Export Pipeline Architecture

The export system is built around a pluggable architecture that supports multiple ML frameworks through integration-specific helper functions.

### High-Level Export Flow

```mermaid
flowchart TD
    A["export()"] --> B["resolve_integration()"]
    B --> C["IntegrationHelperFunctions.load_from_registry()"]
    C --> D["create_model()"]
    C --> E["create_data_loader()"]
    D --> F["export() (integration-specific)"]
    E --> F
    F --> G["apply_optimizations()"]
    G --> H["create_deployment_folder()"]
    H --> I["validate_correctness()"]
    H --> J["validate_structure()"]
    I --> K["Deployment Package"]
    J --> K
    
    style A fill:#e1f5fe
    style K fill:#c8e6c9
```

**Sources:** [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:38-79]()

The export pipeline follows these key steps:

1. **Integration Resolution**: Automatically detects or accepts the target framework (transformers, image-classification)
2. **Helper Function Loading**: Loads framework-specific functions from the registry
3. **Model Creation**: Uses integration-specific model loading
4. **Data Preparation**: Creates appropriate data loaders for the model type
5. **ONNX Conversion**: Exports to ONNX format using framework-specific logic
6. **Graph Optimization**: Applies deployment-target specific optimizations
7. **Package Creation**: Assembles the final deployment directory structure
8. **Validation**: Optionally validates correctness and structure

### Integration Helper Functions Registry

```mermaid
flowchart LR
    A["IntegrationHelperFunctions"] --> B["Transformers"]
    A --> C["ImageClassification"]
    
    B --> D["create_model"]
    B --> E["create_data_loader"]
    B --> F["export"]
    B --> G["apply_optimizations"]
    
    C --> H["create_model"]
    C --> I["create_data_loader"]
    C --> J["export"]
    C --> K["create_dummy_input"]
    
    style A fill:#fff3e0
    style B fill:#e8f5e8
    style C fill:#e8f5e8
```

**Sources:** [src/sparseml/integration_helper_functions.py:137-231](), [src/sparseml/transformers/integration_helper_functions.py:229-265](), [src/sparseml/pytorch/image_classification/integration_helper_functions.py:142-152]()

Each integration provides standardized functions:
- `create_model`: Framework-specific model loading and initialization
- `create_data_loader`: Data loader creation for the specific model type
- `export`: ONNX conversion logic tailored to the framework
- `apply_optimizations`: Framework-specific graph optimizations
- `create_data_samples`: Sample generation for validation

## Core Export Function

The main `export()` function in [src/sparseml/export/export.py:89-386]() serves as the unified entry point for all export operations. It accepts either a source path to a saved model or a model object directly.

### Function Signature and Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `source_path` | `Union[Path, str, None]` | Path to model directory or None if model provided |
| `model` | `Optional[torch.nn.Module]` | PyTorch model object for direct export |
| `target_path` | `Union[Path, str, None]` | Export destination directory |
| `onnx_model_name` | `str` | Name for ONNX file (default: "model.onnx") |
| `deployment_target` | `str` | Target inference engine (default: "deepsparse") |
| `integration` | `Optional[str]` | Framework integration name |
| `task` | `Optional[str]` | Task type within integration |

**Sources:** [src/sparseml/export/export.py:89-110]()

### Export Workflow Implementation

```mermaid
sequenceDiagram
    participant CLI as "CLI/API Call"
    participant Export as "export()"
    participant Registry as "IntegrationHelperFunctions"
    participant Helper as "Framework Helper"
    participant ONNX as "ONNX Export"
    participant Deploy as "Deployment Creation"
    
    CLI->>Export: export(source_path, target_path, ...)
    Export->>Registry: resolve_integration()
    Registry-->>Export: integration name
    Export->>Registry: load_from_registry(integration)
    Registry-->>Export: helper_functions
    Export->>Helper: create_model(source_path)
    Helper-->>Export: model, loaded_kwargs
    Export->>Helper: create_data_loader(model)
    Helper-->>Export: data_loader, loader_kwargs
    Export->>Helper: export(model, data_loader)
    Helper->>ONNX: torch.onnx.export() or custom logic
    ONNX-->>Helper: onnx_file_path
    Helper-->>Export: onnx_file_path
    Export->>Deploy: create_deployment_folder()
    Deploy-->>Export: deployment_dir
    Export->>Helper: apply_optimizations()
    Export-->>CLI: Success
```

**Sources:** [src/sparseml/export/export.py:194-386]()

## Framework-Specific Integrations

### Transformers Integration

The transformers integration handles Hugging Face models with special consideration for text generation models.

```mermaid
flowchart TD
    A["Transformers Integration"] --> B{"Task Type"}
    B -->|"text-generation"| C["Text Generation Flow"]
    B -->|"qa, classification, etc"| D["Standard NLP Flow"]
    
    C --> E["apply_kv_cache_injection"]
    C --> F["MANDATORY_DEPLOYMENT_FILES + NLG_MANDATORY_DEPLOYMENT_FILES"]
    C --> G["model-orig.onnx + model.onnx"]
    
    D --> H["Standard Export"]
    D --> I["MANDATORY_DEPLOYMENT_FILES"]
    D --> J["model.onnx only"]
    
    style C fill:#fff3e0
    style D fill:#e8f5e8
```

**Sources:** [src/sparseml/transformers/integration_helper_functions.py:229-265](), [src/sparseml/transformers/utils/helpers.py:79-98]()

Key transformers-specific features:
- **Text Generation Models**: Special handling with KV cache injection optimization
- **Deployment Files**: Extended file requirements including tokenizer configurations
- **Model Variants**: Creates both original and optimized ONNX versions for text generation

### Required Deployment Files

| File Category | Text Generation | Other Tasks |
|---------------|-----------------|-------------|
| **Mandatory** | `model.onnx`, `config.json`, `tokenizer_config.json`, `special_tokens_map.json` | `model.onnx`, `config.json`, `tokenizer_config.json` |
| **Optional** | `model-orig.onnx`, `tokenizer.json`, `tokenizer.model`, `vocab.json`, `merges.txt` | `tokenizer.json`, `tokenizer.model` |

**Sources:** [src/sparseml/transformers/utils/helpers.py:79-98]()

### Image Classification Integration

The image classification integration handles computer vision models from PyTorch.

```mermaid
flowchart LR
    A["ImageClassification"] --> B["create_model()"]
    A --> C["create_data_loader()"]
    A --> D["create_dummy_input()"]
    
    B --> E["load PyTorch checkpoint"]
    C --> F["get_dataset_and_dataloader()"]
    D --> G["torch.randn() fallback"]
    
    style A fill:#e3f2fd
```

**Sources:** [src/sparseml/pytorch/image_classification/integration_helper_functions.py:34-152]()

## ONNX Graph Operations

### Graph Editor Utilities

The `ONNXGraph` class provides comprehensive graph manipulation capabilities.

```mermaid
classDiagram
    class ONNXGraph {
        -ModelProto _model
        -dict _output_id_to_node
        -dict _input_id_to_nodes
        -dict _name_to_initializer
        +update()
        +get_node_by_output_id()
        +get_node_parents()
        +get_node_children()
        +add_node()
        +delete_node()
        +delete_nodes()
        +delete_unused_initializers()
        +sort_nodes_topologically()
    }
    
    class GraphOptimizations {
        +fold_conv_bns()
        +quantize_resnet_identity_add_inputs()
        +apply_kv_cache_injection()
    }
    
    ONNXGraph --> GraphOptimizations : "uses"
```

**Sources:** [src/sparseml/onnx/utils/graph_editor.py:42-386](), [src/sparseml/onnx/utils/graph_optimizer.py:110-203]()

### Graph Optimization Pipeline

```mermaid
flowchart TD
    A["ONNX Model"] --> B["apply_optimizations()"]
    B --> C{"Optimization Type"}
    C -->|"all"| D["Apply All Available"]
    C -->|"none"| E["Skip Optimizations"]
    C -->|"list"| F["Apply Specified"]
    
    D --> G["fold_conv_bns"]
    D --> H["kv_cache_injection"]
    D --> I["quantize_resnet_identity_add_inputs"]
    
    F --> J["Selected Optimizations"]
    
    G --> K["Optimized ONNX Model"]
    H --> K
    I --> K
    J --> K
    E --> K
```

**Sources:** [src/sparseml/export/helpers.py:241-302](), [src/sparseml/transformers/utils/optimizations.py]()

Available optimizations include:
- **Conv-BatchNorm Folding**: Folds batch normalization into convolution layers
- **KV Cache Injection**: Adds key-value cache support for transformer models
- **Quantization Optimizations**: ResNet identity block optimizations for quantized models

## Deployment Package Creation

### Deployment Directory Structure

The export system creates a standardized deployment package structure:

```mermaid
flowchart TD
    A["target_path/"] --> B["deployment/"]
    B --> C["model.onnx"]
    B --> D["config.json"]
    B --> E["tokenizer_config.json"]
    B --> F["model.data (optional)"]
    B --> G["model-orig.onnx (text-gen)"]
    
    A --> H["sample-inputs/ (optional)"]
    A --> I["sample-outputs/ (optional)"]
    A --> J["sample-labels/ (optional)"]
    
    H --> K["inp-0000.npz"]
    H --> L["inp-0001.npz"]
    I --> M["out-0000.npz"]
    I --> N["out-0001.npz"]
```

**Sources:** [src/sparseml/export/helpers.py:114-187](), [src/sparseml/export/export_data.py:50-103]()

### Deployment Folder Creation Process

```mermaid
sequenceDiagram
    participant Export as "export()"
    participant Deploy as "create_deployment_folder()"
    participant Files as "File Operations"
    participant ONNX as "ONNX Files"
    
    Export->>Deploy: create_deployment_folder()
    Deploy->>Files: Create deployment directory
    Deploy->>ONNX: move_onnx_files()
    ONNX->>Files: Move model.onnx
    ONNX->>Files: Move model.data (if exists)
    Deploy->>Files: copy mandatory files
    Deploy->>Files: copy optional files
    Deploy-->>Export: deployment_folder_dir
```

**Sources:** [src/sparseml/export/helpers.py:189-230]()

The deployment folder creation process:
1. **Directory Creation**: Creates the deployment directory structure
2. **ONNX File Movement**: Moves ONNX model and data files from target to deployment
3. **Mandatory Files**: Copies required configuration and tokenizer files
4. **Optional Files**: Copies additional files if they exist in the source

## Sample Data Export

### Sample Generation and Export

```mermaid
flowchart LR
    A["create_data_samples()"] --> B["Data Loader"]
    B --> C["Model Inference"]
    C --> D["Input Samples"]
    C --> E["Output Samples"]
    C --> F["Label Samples"]
    
    D --> G["export_data_samples()"]
    E --> G
    F --> G
    
    G --> H["sample-inputs/"]
    G --> I["sample-outputs/"]
    G --> J["sample-labels/"]
```

**Sources:** [src/sparseml/export/export_data.py:128-184](), [src/sparseml/export/export_data.py:50-103]()

Sample data serves multiple purposes:
- **Validation**: Correctness checking between original and exported models
- **Testing**: Input/output examples for deployment testing
- **Benchmarking**: Performance validation data

### Sample Data Structure

Each sample is stored as a `.npz` file with framework-specific structure:

| Framework | Input Format | Output Format |
|-----------|-------------|---------------|
| **Transformers** | `{"input_ids": tensor, "attention_mask": tensor}` | `{"logits": tensor}` |
| **Image Classification** | `{"input": image_tensor}` | `{"logits": tensor, "scores": tensor}` |

**Sources:** [src/sparseml/export/export_data.py:187-238]()

## External Data Support

For large models, the export system supports splitting the model into graph definition and external data files.

```mermaid
flowchart TD
    A["Large ONNX Model"] --> B{"save_with_external_data"}
    B -->|"True"| C["save_model_with_external_data()"]
    B -->|"False"| D["Standard Save"]
    
    C --> E["model.onnx (graph only)"]
    C --> F["model.data (weights)"]
    C --> G["model.data.1 (if chunked)"]
    
    D --> H["model.onnx (complete)"]
```

**Sources:** [src/sparseml/export/helpers.py:304-335]()

External data features:
- **Automatic Chunking**: Splits large weight tensors across multiple files
- **Size Control**: Configurable chunk size limits
- **Deployment Compatibility**: Maintains compatibility with inference engines

## Validation and Quality Assurance

### Correctness Validation

```mermaid
flowchart LR
    A["Original Model"] --> B["Sample Inputs"]
    C["ONNX Model"] --> B
    B --> D["Compare Outputs"]
    D --> E{"Outputs Match?"}
    E -->|"Yes"| F["Validation Passed"]
    E -->|"No"| G["Validation Failed"]
```

**Sources:** [src/sparseml/export/validators.py]()

### Structure Validation

The system validates that deployment packages contain all required files:

```mermaid
flowchart TD
    A["validate_structure()"] --> B{"Check Mandatory Files"}
    B --> C["model.onnx exists?"]
    B --> D["config.json exists?"]
    B --> E["tokenizer files exist?"]
    
    C --> F{"All Present?"}
    D --> F
    E --> F
    
    F -->|"Yes"| G["Structure Valid"]
    F -->|"No"| H["Structure Invalid"]
```

**Sources:** [src/sparseml/export/validators.py]()

The ONNX Export System provides a comprehensive, framework-agnostic solution for converting trained models to optimized ONNX format while maintaining deployment readiness and validation capabilities across different ML frameworks and model types.

---

# Page: DeepSparse Deployment

# DeepSparse Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/export/__init__.py](src/sparseml/export/__init__.py)
- [src/sparseml/export/export.py](src/sparseml/export/export.py)
- [src/sparseml/export/export_data.py](src/sparseml/export/export_data.py)
- [src/sparseml/export/helpers.py](src/sparseml/export/helpers.py)
- [src/sparseml/integration_helper_functions.py](src/sparseml/integration_helper_functions.py)
- [src/sparseml/pytorch/image_classification/integration_helper_functions.py](src/sparseml/pytorch/image_classification/integration_helper_functions.py)
- [src/sparseml/transformers/integration_helper_functions.py](src/sparseml/transformers/integration_helper_functions.py)
- [src/sparseml/transformers/utils/helpers.py](src/sparseml/transformers/utils/helpers.py)
- [src/sparseml/transformers/utils/load_task_dataset.py](src/sparseml/transformers/utils/load_task_dataset.py)
- [tests/sparseml/export/image_classification/test_image_classification.py](tests/sparseml/export/image_classification/test_image_classification.py)
- [tests/sparseml/export/transformers/test_generative_transformers.py](tests/sparseml/export/transformers/test_generative_transformers.py)
- [tests/sparseml/export/transformers/test_transformers.py](tests/sparseml/export/transformers/test_transformers.py)
- [tests/sparseml/transformers/test_integration_helper_functions.py](tests/sparseml/transformers/test_integration_helper_functions.py)
- [tests/sparseml/transformers/utils/test_initializers.py](tests/sparseml/transformers/utils/test_initializers.py)

</details>



This page covers preparing models for deployment to DeepSparse, Neural Magic's inference engine optimized for sparse and quantized models. DeepSparse deployment is handled through SparseML's export system, which creates deployment packages containing ONNX models and required metadata.

## Overview

DeepSparse deployment involves creating deployment packages through the `export()` function, which handles model conversion, optimization application, and deployment folder creation for various ML frameworks.

## SparseML Export to DeepSparse Flow

```mermaid
flowchart TD
    subgraph "Export Process"
        A[export] --> B[IntegrationHelperFunctions]
        B --> C[create_model]
        B --> D[create_data_loader] 
        B --> E[export_onnx]
        B --> F[create_deployment_folder]
    end
    
    G["Source Model"] --> A
    H["Recipe (Optional)"] --> A
    A --> I["Target Path"]
    
    E --> J["model.onnx"]
    F --> K["deployment/"]
    J --> K
    
    subgraph "Deployment Package"
        K --> L["model.onnx"]
        K --> M["config.json"]
        K --> N["tokenizer files"]
        K --> O["sample data"]
    end
```

Sources: [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:137-231]()

## The Export Function

The central `export()` function in `src/sparseml/export/export.py` handles the complete pipeline from model to deployment package:

### Export Function Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `source_path` | Path to model directory | None |
| `target_path` | Export destination | Same as source_path |
| `deployment_target` | Target engine | "deepsparse" |
| `num_export_samples` | Sample inputs/outputs | 0 |
| `deployment_directory_name` | Deployment folder name | "deployment" |
| `graph_optimizations` | ONNX optimizations | "all" |

### Export Process Flow

```mermaid
flowchart TD
    A["export()"] --> B["resolve_integration()"]
    B --> C["IntegrationHelperFunctions.load_from_registry()"]
    C --> D["helper_functions.create_model()"]
    D --> E["helper_functions.create_data_loader()"]
    E --> F["helper_functions.export()"]
    F --> G["create_deployment_folder()"]
    G --> H["apply_optimizations()"]
    
    subgraph "Framework Detection"
        B --> I["transformers"]
        B --> J["image-classification"]
    end
    
    subgraph "Output Files"
        G --> K["target_path/deployment/model.onnx"]
        G --> L["target_path/deployment/config.json"]
        G --> M["target_path/sample-inputs/"]
        G --> N["target_path/sample-outputs/"]
    end
```

Sources: [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:38-79]()

### Framework Integration System

SparseML uses `IntegrationHelperFunctions` to handle framework-specific export logic:

```mermaid
flowchart LR
    A["IntegrationHelperFunctions"] --> B["Transformers"]
    A --> C["ImageClassification"]
    
    B --> D["create_model()"]
    B --> E["create_data_loader()"]
    B --> F["apply_optimizations()"]
    
    C --> G["create_model()"]
    C --> H["create_data_loader()"]
    C --> I["create_dummy_input()"]
    
    subgraph "Transformers Specific"
        F --> J["apply_kv_cache_injection"]
    end
```

Sources: [src/sparseml/transformers/integration_helper_functions.py:229-265](), [src/sparseml/pytorch/image_classification/integration_helper_functions.py:142-152]()

## Deployment Package Creation

The `create_deployment_folder()` function in `src/sparseml/export/helpers.py` creates deployment packages with all files needed for DeepSparse inference:

### Deployment Folder Creation Process

```mermaid
flowchart TD
    A["create_deployment_folder()"] --> B["Create deployment_directory_name/"]
    B --> C["move_onnx_files()"]
    C --> D["Copy mandatory files"]
    D --> E["Copy optional files"]
    
    subgraph "File Sources"
        F["target_path/model.onnx"] --> C
        G["source_path/config.json"] --> D
        H["source_path/tokenizer_config.json"] --> D
    end
    
    subgraph "Output Structure"
        E --> I["deployment/model.onnx"]
        E --> J["deployment/config.json"]
        E --> K["deployment/tokenizer_config.json"]
        E --> L["deployment/tokenizer.json (optional)"]
    end
```

Sources: [src/sparseml/export/helpers.py:114-186](), [src/sparseml/export/helpers.py:189-230]()

### Framework-Specific Deployment Files

Different integrations require different deployment files:

| Integration | Mandatory Files | Optional Files |
|-------------|-----------------|----------------|
| Transformers | `model.onnx`, `config.json`, `tokenizer_config.json` | `tokenizer.json`, `tokenizer.model` |
| Text Generation | Above + `special_tokens_map.json` | `model-orig.onnx`, `vocab.json`, `merges.txt` |
| Image Classification | `model.onnx` | Configuration files |

### Deployment File Constants

```mermaid
flowchart TD
    A["MANDATORY_DEPLOYMENT_FILES"] --> B["model.onnx"]
    A --> C["tokenizer_config.json"]
    A --> D["config.json"]
    
    E["NLG_MANDATORY_DEPLOYMENT_FILES"] --> F["special_tokens_map.json"]
    
    G["OPTIONAL_DEPLOYMENT_FILES"] --> H["tokenizer.json"]
    G --> I["tokenizer.model"]
    
    J["NLG_OPTIONAL_DEPLOYMENT_FILES"] --> K["model-orig.onnx"]
    J --> L["vocab.json"]
    J --> M["merges.txt"]
```

Sources: [src/sparseml/transformers/utils/helpers.py:79-98](), [src/sparseml/transformers/integration_helper_functions.py:240-245]()

## Command-Line Interface

The `sparseml.export` CLI provides a unified interface for creating DeepSparse deployment packages:

### Basic Export Command

```bash
sparseml.export SOURCE_PATH \
    --target_path ./exported_model \
    --deployment_target deepsparse \
    --num_export_samples 5 \
    --task text-generation
```

### CLI Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--deployment_target` | Target engine | "deepsparse" |
| `--deployment_directory_name` | Deployment folder name | "deployment" |
| `--num_export_samples` | Sample data count | 0 |
| `--graph_optimizations` | ONNX optimizations | "all" |
| `--validate_correctness` | Validate model outputs | False |
| `--integration` | Force integration type | Auto-detected |

### Framework-Specific Examples

#### Transformers Export
```bash
sparseml.export ./my-llm-model \
    --task text-generation \
    --sequence_length 2048 \
    --num_export_samples 3
```

#### Image Classification Export  
```bash
sparseml.export ./my-vision-model \
    --integration image-classification \
    --num_classes 1000 \
    --image_size 224
```

Sources: [src/sparseml/export/export.py:388-563]()

## Graph Optimizations for DeepSparse

SparseML applies framework-specific optimizations during export to maximize DeepSparse performance:

### Transformers Optimizations

For text generation models, `apply_optimizations_generative_transformer()` applies KV cache injection:

```mermaid
flowchart TD
    A["apply_optimizations_generative_transformer()"] --> B["Check if .onnx file"]
    B --> C["apply_kv_cache_injection()"]
    C --> D["Modified ONNX with KV cache support"]
    
    subgraph "KV Cache Optimization"
        C --> E["Add past_key_values inputs"]
        C --> F["Add present_key_values outputs"]
        C --> G["Optimize for autoregressive generation"]
    end
```

### Optimization Options

| Option | Description |
|--------|-------------|
| `"all"` | Apply all available optimizations |
| `"none"` | Skip optimizations |
| `["kv_cache_injection"]` | Apply specific optimizations |

Sources: [src/sparseml/transformers/integration_helper_functions.py:211-227](), [src/sparseml/export/helpers.py:241-273]()

## Sample Data Export

The export system can create sample inputs/outputs for testing and validation:

### Sample Export Flow

```mermaid
flowchart TD
    A["num_export_samples > 0"] --> B["helper_functions.create_data_samples()"]
    B --> C["export_data_samples()"]
    
    subgraph "Sample Types"
        C --> D["sample-inputs/inp-0000.npz"]
        C --> E["sample-outputs/out-0000.npz"] 
        C --> F["sample-labels/lab-0000.npz"]
    end
    
    subgraph "Data Processing"
        B --> G["create_data_samples_()"]
        G --> H["run_inference_with_dict_data()"]
        G --> I["run_inference_with_tuple_or_list_data()"]
    end
```

Sources: [src/sparseml/export/export.py:313-328](), [src/sparseml/export/export_data.py:128-184]()

## Using Deployment Packages with DeepSparse

Deployment packages created by SparseML are optimized for DeepSparse inference:

### DeepSparse Compatibility

The export process sets `deployment_target="deepsparse"` by default, ensuring:
- ONNX models use DeepSparse-compatible operators
- Graph optimizations target DeepSparse engine features
- Deployment structure follows DeepSparse conventions

### Deployment Package Structure

```
target_path/
├── deployment/
│   ├── model.onnx              # Main ONNX model
│   ├── config.json             # Model configuration
│   ├── tokenizer_config.json   # Tokenizer setup (transformers)
│   └── special_tokens_map.json # Special tokens (text generation)
├── sample-inputs/              # Test inputs (if requested)
├── sample-outputs/             # Expected outputs (if requested)
└── model.onnx                  # Original ONNX (before optimization)
```

Sources: [src/sparseml/export/export.py:94-95](), [src/sparseml/export/helpers.py:39-41]()

## Complete Export Examples

### Text Generation Model Export

```bash
# Export a fine-tuned LLM
sparseml.export ./my-finetuned-llm \
    --task text-generation \
    --sequence_length 2048 \
    --num_export_samples 5 \
    --validate_correctness true
```

This creates:
- `deployment/model.onnx` with KV cache optimization
- `deployment/model-orig.onnx` (original, unoptimized)
- Tokenizer files (`tokenizer_config.json`, `special_tokens_map.json`)
- Sample data for testing

### Question Answering Model Export

```bash
# Export a BERT-like QA model
sparseml.export ./my-qa-model \
    --task qa \
    --sequence_length 384 \
    --integration transformers \
    --num_export_samples 3
```

### Image Classification Export

```bash
# Export a vision model
sparseml.export ./my-vision-model \
    --integration image-classification \
    --num_classes 1000 \
    --image_size 224 \
    --num_export_samples 10
```

Sources: [src/sparseml/export/export.py:519-538](), [src/sparseml/transformers/utils/helpers.py:62-75]()

## Performance Considerations

DeepSparse is specifically optimized for sparse and quantized models. Consider these factors for optimal performance:

- **Higher sparsity levels** generally result in better acceleration in DeepSparse
- **INT8 quantized models** (created with `convert_qat=True`) provide additional performance benefits
- **CPU architecture matters** - DeepSparse is particularly optimized for modern x86 processors with AVX-512 instructions

Sources: [src/sparseml/pytorch/utils/exporter.py:441-461]()

## Adding Class Labels for Deployment

For classification models, adding class labels to the deployment package provides human-readable outputs:

```python
# Extract label mapping from a dataset
labels_to_class_mapping = helpers.label_to_class_mapping_from_dataset(dataset)

# Create deployment folder with labels
exporter.create_deployment_folder(labels_to_class_mapping=labels_to_class_mapping)
```

This adds a mapping from numeric class IDs to human-readable names in the `config.json` file of the deployment package.

Sources: [src/sparseml/pytorch/image_classification/utils/helpers.py:212-229](), [src/sparseml/pytorch/utils/exporter.py:618-664]()

## Conclusion

DeepSparse deployment is the final step in the SparseML optimization pipeline, providing an efficient runtime for models that have been pruned, quantized, or otherwise optimized. The deployment process is designed to be straightforward, with utilities for exporting models and creating deployment packages that can be directly used with the DeepSparse engine.

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/llama7b_quantize_sparse_cnn.py](examples/llama7b_quantize_sparse_cnn.py)
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml](examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml)
- [examples/llama7b_sparse_quantized/README.md](examples/llama7b_sparse_quantized/README.md)
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py](examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py)
- [examples/llama7b_w4a16_quantization.ipynb](examples/llama7b_w4a16_quantization.ipynb)
- [examples/llama7b_w4a16_quantization.py](examples/llama7b_w4a16_quantization.py)
- [examples/llama7b_w8a8_quantization.py](examples/llama7b_w8a8_quantization.py)
- [src/sparseml/transformers/compression/quantization_format.py](src/sparseml/transformers/compression/quantization_format.py)

</details>



This page provides a comprehensive collection of example use cases, sample recipes, and tutorials for applying SparseML to different model types. These examples demonstrate how to use SparseML's recipe-driven approach for model optimization across various frameworks and model architectures. For information about specific optimizer techniques, see [Sparsification Techniques](#4); for details about framework integrations, see [Framework Integrations](#5).

## Introduction to SparseML Examples

SparseML provides a recipe-driven workflow for model optimization that enables users to apply techniques like pruning and quantization to their models. The examples in this section demonstrate how to use SparseML with different model architectures and frameworks, showing practical applications of the library for various use cases.

The typical workflow for using SparseML follows this pattern:

```mermaid
flowchart LR
    A["Select/Create Recipe"] --> B["Initialize Model"]
    B --> C["Prepare Dataset"]
    C --> D["Apply Recipe"]
    D --> E["Export Optimized Model"]
    
    subgraph "Recipe Execution Methods"
    D --> D1["Training with Sparsification"]
    D --> D2["One-Shot Calibration"]
    D --> D3["Multi-Stage Optimization"]
    end
```

Sources: [src/sparseml/transformers/finetune/text_generation.py:52-68](). [examples/llama7b_sparse_quantized/README.md:10-66]()

## Recipe-Driven Optimization

SparseML recipes are YAML files that define the optimization techniques to apply to a model. These recipes can be simple one-shot quantization recipes or complex multi-stage workflows combining pruning, fine-tuning, and quantization.

### Recipe Structure

```mermaid
flowchart TD
    Recipe["Recipe YAML"] --> S1["Stage 1"]
    Recipe --> S2["Stage 2"]
    Recipe --> S3["Stage 3"]
    
    S1 --> M1["Modifier 1"]
    S1 --> M2["Modifier 2"]
    
    S2 --> M3["Modifier 3"]
    
    S3 --> M4["Modifier 4"]
    S3 --> M5["Modifier 5"]
    
    M1 --> P1["Parameters"]
    M2 --> P2["Parameters"]
    M3 --> P3["Parameters"]
    M4 --> P4["Parameters"]
    M5 --> P5["Parameters"]
```

#### Example: Multi-Stage Recipe for Llama 7B

```yaml
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false
finetuning_stage:
  run_type: train
  finetuning_modifiers:
    ConstantPruningModifier:
      targets: [
        're:.*q_proj.weight',
        're:.*k_proj.weight', 
        're:.*v_proj.weight',
        're:.*o_proj.weight',
        're:.*gate_proj.weight',
        're:.*up_proj.weight',
        're:.*down_proj.weight',
      ]
      start: 0
quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      sequential_update: false
      ignore: ["lm_head"]
      config_groups:
        group_0:
          weights:
            num_bits: 4
            type: "int"
            symmetric: true
            strategy: "channel"
          targets: ["Linear"]
```

Sources: [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-36](). [src/sparseml/transformers/finetune/runner.py:249-313]()

## Transformer Model Examples

SparseML provides concrete examples for optimizing transformer models, particularly LLMs. The key distinction is between single-stage optimization using `oneshot` and multi-stage workflows using `apply`.

### Core Functions: `oneshot` vs `apply`

SparseML provides two primary functions for optimization:

```mermaid
flowchart TD
    subgraph "oneshot_function"
        oneshot_input["oneshot()"] --> oneshot_use["Single-stage optimization"]
        oneshot_use --> oneshot_examples["Quantization only<br/>Pruning only<br/>Calibration-based"]
    end
    
    subgraph "apply_function" 
        apply_input["apply()"] --> apply_use["Multi-stage optimization"]
        apply_use --> apply_examples["Sparsification → Fine-tuning<br/>Training → Quantization<br/>Complex recipes"]
    end
    
    subgraph "Common_Parameters"
        params["model, dataset, recipe<br/>output_dir, splits<br/>calibration parameters"]
    end
    
    oneshot_input -.-> params
    apply_input -.-> params
```

Sources: [examples/llama7b_w4a16_quantization.py:43-53](), [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:38-54]()

### Example 1: Simple W4A16 Quantization

The most straightforward example quantizes Llama 7B to 4-bit weights using `oneshot`:

```python
# From examples/llama7b_w4a16_quantization.py
import torch
from sparseml.transformers import SparseAutoModelForCausalLM, oneshot

recipe = """
quant_stage:
    quant_modifiers:
        GPTQModifier:
            sequential_update: false
            ignore: ["lm_head"]
            config_groups:
                group_0:
                    weights:
                        num_bits: 4
                        type: "int"
                        symmetric: true
                        strategy: "channel"
                    targets: ["Linear"]
"""

model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base", 
    torch_dtype=torch.bfloat16, 
    device_map="auto"
)

oneshot(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="./output_llama7b_w4a16_channel_compressed",
    splits={"calibration": "train_gen[:5%]"},
    num_calibration_samples=512,
    save_compressed=True,
)
```

Sources: [examples/llama7b_w4a16_quantization.py:1-54]()

### Example 2: W8A8 Dynamic Quantization

For higher precision quantization with activation quantization:

```python
# From examples/llama7b_w8a8_quantization.py
recipe = """
quant_stage:
    quant_modifiers:
        GPTQModifier:
            config_groups:
                group_0:
                    weights:
                        num_bits: 8
                        type: "int"
                        symmetric: true
                        strategy: "tensor"
                    input_activations:
                        num_bits: 8
                        type: "int"
                        symmetric: true
                        dynamic: true
                        strategy: "token"
                    targets: ["Linear"]
"""
```

Sources: [examples/llama7b_w8a8_quantization.py:7-27]()

### Example 3: Multi-Stage Sparse Quantization

The most comprehensive example combines sparsification, fine-tuning, and quantization using `apply`:

```python
# From examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py
from sparseml.transformers import SparseAutoModelForCausalLM, apply

# Multi-stage recipe: sparsity → fine-tuning → quantization
recipe = "2:4_w4a16_recipe.yaml"  # See recipe structure below

model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base",
    torch_dtype=torch.bfloat16, device_map="auto"
)

apply(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="output_llama7b_2:4_w4a16_channel",
    splits={"calibration": "train_gen[:5%]", "train": "train_gen"},
    max_seq_length=512,
    num_calibration_samples=512,
    num_train_epochs=0.5,
    learning_rate=0.0001,
    gradient_checkpointing=True,
)
```

The corresponding recipe shows the three-stage process:

```yaml
# From examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false

finetuning_stage:
  run_type: train
  finetuning_modifiers:
    ConstantPruningModifier:
      targets: ['re:.*q_proj.weight', 're:.*k_proj.weight', ...]
      start: 0

quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      sequential_update: false
      ignore: ["lm_head"]
      config_groups:
        group_0:
          weights:
            num_bits: 4
            strategy: "channel"
```

Sources: [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:1-55](), [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-36]()

### Example 4: Quantizing Pre-Sparsified Models

When working with already sparse models, you can apply quantization while preserving sparsity:

```python
# From examples/llama7b_quantize_sparse_cnn.py
model_stub = "neuralmagic/SparseLlama-2-7b-cnn-daily-mail-pruned_50.2of4"
model = SparseAutoModelForCausalLM.from_pretrained(
    model_stub, torch_dtype=torch.bfloat16, device_map="auto"
)

# Custom dataset preprocessing for CNN Daily Mail
dataset = load_dataset("abisee/cnn_dailymail", "1.0.0", split="train[:5%]")

def process_sample(sample):
    formatted = "Article:\n{}\n\n### Summarization:\n{}".format(
        sample["article"], sample["highlights"]
    )
    return tokenizer(formatted, max_length=4096, truncation=True)

tokenized_dataset = dataset.map(process_sample, remove_columns=["article", "highlights", "id"])

oneshot(
    model=model,
    dataset=tokenized_dataset,
    recipe=recipe,  # W4A16 quantization recipe
    output_dir="./llama7b_sparse_24_w4a16_channel_compressed",
    num_calibration_samples=1024,
    save_compressed=True,
)
```

Sources: [examples/llama7b_quantize_sparse_cnn.py:28-74]()

### Jupyter Notebook Examples

SparseML provides Jupyter notebook examples with detailed explanations:

```mermaid
flowchart LR
    notebook["llama7b_w4a16_quantization.ipynb"] --> steps["Step-by-step execution"]
    steps --> recipe_def["Recipe Definition"]
    steps --> model_init["Model Initialization"] 
    steps --> dataset_config["Dataset Configuration"]
    steps --> oneshot_exec["Oneshot Execution"]
    steps --> output_analysis["Output Analysis"]
```

The notebook includes:
- Detailed explanations of each parameter
- Memory requirements (45GB GPU for parallel, 32GB with `sequential_update: true`)
- Compression format options (`save_compressed` parameter)
- Configuration validation steps

Sources: [examples/llama7b_w4a16_quantization.ipynb:7-139]()

### Quantization Strategies and Compression Formats

SparseML supports multiple quantization strategies and automatically infers compression formats:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `channel` | Per-channel quantization | Best accuracy, larger model |
| `tensor` | Per-tensor quantization | Smaller model, faster inference |
| `group` | Group-wise quantization | Balance between accuracy and size |

The compression format is automatically inferred based on bit depth:

```mermaid
flowchart TD
    model_quantized["is_model_quantized()"] --> check_format["quantization_format specified?"]
    check_format -->|Yes| use_specified["Use specified format"]
    check_format -->|No| check_compressed["save_compressed=True?"]
    check_compressed -->|Yes| check_bits["Check quantization bits"]
    check_bits --> four_bit["All 4-bit weights?"]
    four_bit -->|Yes| pack_format["CompressionFormat.pack_quantized"]
    four_bit -->|No| int_format["CompressionFormat.int_quantized"]
    check_compressed -->|No| infer_format["Infer from config"]
```

Sources: [src/sparseml/transformers/compression/quantization_format.py:29-58]()

## Computer Vision Examples

SparseML integrates with popular computer vision frameworks to provide optimization capabilities for visual models.

### YOLOv8 Integration

The SparseML YOLOv8 integration builds on Ultralytics' implementation, adding sparsification capabilities:

```mermaid
flowchart TD
    subgraph "SparseTrainer Architecture"
        SparseTrainer["SparseTrainer"] --> |extends| BaseTrainer["Ultralytics BaseTrainer"]
        SparseTrainer --> InitMethods["Initialization Methods"]
        SparseTrainer --> TrainMethods["Training Methods"]
        SparseTrainer --> ValidMethods["Validation Methods"]
        SparseTrainer --> ExportMethods["Export Methods"]
        
        InitMethods --> SetupModel["setup_model()"]
        InitMethods --> BuildManagers["_build_managers()"]
        
        TrainMethods --> Train["train()"]
        TrainMethods --> SetupTrain["_setup_train()"]
        
        ValidMethods --> SparseValidator["SparseValidator"]
    end
    
    subgraph "Task-Specific Trainers"
        SparseDetectionTrainer["SparseDetectionTrainer"] --> |extends| SparseTrainer
        SparseClassificationTrainer["SparseClassificationTrainer"] --> |extends| SparseTrainer
        SparseSegmentationTrainer["SparseSegmentationTrainer"] --> |extends| SparseTrainer
    end
    
    SparseYOLO["SparseYOLO"] --> |uses| SparseDetectionTrainer
    SparseYOLO --> |uses| SparseClassificationTrainer
    SparseYOLO --> |uses| SparseSegmentationTrainer
```

Example usage from the command line:

```bash
# Training with SparseML recipe
python -m sparseml.yolov8.train \
    --recipe path/to/recipe.yaml \
    --model yolov8n.pt \
    --data coco128.yaml \
    --epochs 100

# Exporting to ONNX with one-shot quantization
python -m sparseml.yolov8.export \
    --model path/to/trained_model.pt \
    --one-shot path/to/quantization_recipe.yaml \
    --save-dir exported_model \
    --export-samples 10
```

Sources: [src/sparseml/yolov8/trainers.py:89-681](), [src/sparseml/yolov8/validators.py:35-207](), [src/sparseml/yolov8/export.py:15-104](), [src/sparseml/yolov8/train.py:15-103]()

### TorchVision Integration

SparseML integrates with TorchVision for image classification tasks:

```mermaid
flowchart TD
    subgraph "TorchVision Training Pipeline"
        A["Model Initialization"] --> B["Dataset Loading"]
        B --> C["Optimizer Setup"]
        C --> D["Apply Recipe"]
        D --> E["Training Loop"]
        E --> F["Evaluation"]
        F --> G["Model Export"]
    end
    
    subgraph "SparseML Integration"
        ScheduledModifierManager["ScheduledModifierManager"] --> |initialize| Manager["manager.initialize()"]
        Manager --> |modify| ModifyModel["model.modify()"]
        Manager --> |modify| ModifyOptim["optimizer.modify()"]
        
        ModifyModel --> TrainLoop["train_one_epoch()"]
        ModifyOptim --> TrainLoop
    end
    
    D --> ScheduledModifierManager
```

The TorchVision integration supports various image classification models and datasets, and allows for applying sparsification techniques during training through recipes.

Example command line usage:

```bash
# Train a ResNet50 model with a sparsification recipe
python -m sparseml.pytorch.torchvision.train \
    --recipe path/to/recipe.yaml \
    --dataset-path path/to/imagenet \
    --arch-key resnet50 \
    --batch-size 256 \
    --epochs 100
```

Sources: [src/sparseml/pytorch/torchvision/train.py:15-970]()

## Common Workflows and Patterns

### Workflow 1: Single-Stage Optimization (`oneshot`)

Use `oneshot` for calibration-based optimization without training:

```mermaid
flowchart TD
    subgraph "oneshot_workflow"
        A["SparseAutoModelForCausalLM.from_pretrained()"] --> B["Define recipe string/YAML"]
        B --> C["Prepare calibration dataset"]
        C --> D["oneshot(model, dataset, recipe, ...)"]
        D --> E["Model saved with compression"]
    end
    
    subgraph "Key_Parameters"
        F["save_compressed: bool<br/>num_calibration_samples: int<br/>splits: dict<br/>sequential_update: bool"]
    end
    
    D -.-> F
```

**Example use cases:**
- Pure quantization (W4A16, W8A8)
- Pure pruning (magnitude, SparseGPT, WANDA)
- Post-training optimization

Sources: [examples/llama7b_w4a16_quantization.py:43-53](), [examples/llama7b_w8a8_quantization.py:49-59]()

### Workflow 2: Multi-Stage Optimization (`apply`)

Use `apply` for complex recipes involving training:

```mermaid
flowchart TD
    subgraph "apply_workflow"
        A["SparseAutoModelForCausalLM.from_pretrained()"] --> B["Load multi-stage recipe YAML"]
        B --> C["Prepare train/calibration splits"]
        C --> D["apply(model, dataset, recipe, ...)"]
        D --> E["Stage 1: Sparsification"]
        E --> F["Stage 2: Fine-tuning"]
        F --> G["Stage 3: Quantization"]
        G --> H["Final optimized model"]
    end
    
    subgraph "Training_Parameters"
        I["num_train_epochs: float<br/>learning_rate: float<br/>gradient_checkpointing: bool<br/>lr_scheduler_type: str"]
    end
    
    D -.-> I
```

**Example use cases:**
- Sparsification + recovery fine-tuning + quantization
- Gradual sparsification during training
- Knowledge distillation workflows

Sources: [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:38-54]()

### Workflow 3: Custom Dataset Processing

For datasets not natively supported, implement custom preprocessing:

```mermaid
flowchart TD
    subgraph "Custom_Dataset_Workflow"
        A["load_dataset()"] --> B["Define process_sample()"]
        B --> C["dataset.map(process_sample)"]
        C --> D["Tokenization with SparseAutoTokenizer"]
        D --> E["Use with oneshot/apply"]
    end
    
    subgraph "Processing_Functions"
        F["Format text appropriately<br/>Handle max_length/truncation<br/>Remove unnecessary columns<br/>Add padding if needed"]
    end
    
    B -.-> F
```

Sources: [examples/llama7b_quantize_sparse_cnn.py:47-58]()

### Export and Compression Workflow

After optimization, models can be saved in different compression formats:

```mermaid
flowchart TD
    subgraph "Compression_Decision_Tree"
        A["Optimized Model"] --> B["save_compressed=True?"]
        B -->|Yes| C["infer_quantization_format()"]
        B -->|No| D["Save uncompressed"]
        
        C --> E["Check bit depths"]
        E --> F["All 4-bit weights?"]
        F -->|Yes| G["pack_quantized format"]
        F -->|No| H["int_quantized format"]
        
        G --> I["Model ready for vLLM"]
        H --> J["Model ready for ONNX Runtime"]
        D --> K["Model preserves original weights"]
    end
```

**Compression formats:**
- `pack_quantized`: Packs 8 int4 weights into single int32 (for vLLM)
- `int_quantized`: Standard integer quantization format  
- Uncompressed: Preserves original weights for further optimization

Sources: [src/sparseml/transformers/compression/quantization_format.py:42-57]()

### Memory Management Patterns

Large models require careful memory management:

```mermaid
flowchart TD
    subgraph "Memory_Optimization_Strategies"
        A["Model Loading"] --> B["torch_dtype=torch.bfloat16"]
        A --> C["device_map='auto'"]
        
        D["Recipe Configuration"] --> E["sequential_update=true"]
        D --> F["gradient_checkpointing=True"]
        
        G["Dataset Configuration"] --> H["Use dataset splits"]
        G --> I["Limit calibration samples"]
        G --> J["Set max_seq_length"]
    end
    
    subgraph "Memory_Trade_offs"
        K["Speed vs Memory<br/>sequential_update: false = faster<br/>sequential_update: true = less memory"]
    end
    
    E -.-> K
```

**Memory requirements:**
- W4A16 quantization: ~45GB GPU (parallel) or ~32GB GPU (sequential)
- W8A8 quantization: Similar requirements
- Multi-stage optimization: Higher memory during fine-tuning stages

Sources: [examples/llama7b_w4a16_quantization.ipynb:11](), [examples/llama7b_sparse_quantized/README.md:5]()

## Using Session Management in Custom Code

For advanced usage, SparseML provides a SessionManagerMixIn that can be used to integrate SparseML into custom training loops:

```mermaid
flowchart TD
    subgraph "SessionManagerMixIn Lifecycle"
        A["initialize_session()"] --> B["create_optimizer()"]
        B --> C["training_step()"]
        C --> D["compute_loss()"]
        D --> E["finalize_session()"]
    end
    
    subgraph "CallbackFlow"
        C --> C1["batch_start()"]
        D --> D1["loss_calculated()"]
        D --> D2["optim_pre_step()"]
    end
```

This mixin provides hooks for integrating SparseML's optimization techniques into custom training loops, enabling fine-grained control over the sparsification process.

Sources: [src/sparseml/transformers/finetune/session_mixin.py:57-595]()

## Data Loading and Processing

SparseML provides utilities for loading and processing datasets for different tasks:

```mermaid
flowchart TD
    subgraph "Dataset Loading Architecture"
        TextGenerationDataset["TextGenerationDataset"] --> |extends| OpenPlatypus["OpenPlatypusDataset"]
        TextGenerationDataset --> |extends| GSM8K["GSM8KDataset"]
        TextGenerationDataset --> |extends| UltraChat["UltraChatDataset"]
        TextGenerationDataset --> |extends| Custom["CustomDataset"]
        
        TextGenerationDataset --> GetRawDataset["get_raw_dataset()"]
        TextGenerationDataset --> TokenizeAndProcess["tokenize_and_process()"]
    end
    
    subgraph "DataHelpers"
        FormatCalibration["format_calibration_data()"]
        MakeDatasetSplits["make_dataset_splits()"]
        GetCustomDatasets["get_custom_datasets_from_path()"]
    end
```

These utilities make it easy to prepare datasets for different optimization workflows, particularly for calibration data needed in one-shot quantization.

Sources: [src/sparseml/transformers/finetune/data/base.py:33-234](), [src/sparseml/transformers/finetune/data/data_helpers.py:36-260](), [src/sparseml/transformers/finetune/data/data_args.py:1-169](), [tests/sparseml/transformers/finetune/data/test_dataset_loading.py:1-378]()

## Dataset Usage Patterns

SparseML supports both built-in datasets and custom dataset processing:

### Built-in Dataset Support

| Dataset | Usage Pattern | Splits Configuration | Example |
|---------|---------------|---------------------|---------|
| `ultrachat-200k` | Text generation calibration/training | `{"calibration": "train_gen[:5%]", "train": "train_gen"}` | LLM optimization |
| Custom HuggingFace datasets | Via `load_dataset()` | Manual preprocessing required | Domain-specific tasks |
| Tokenized datasets | Direct `datasets.Dataset` objects | Pre-processed data | Custom workflows |

### Dataset Split Patterns

```mermaid
flowchart TD
    subgraph "Dataset_Split_Strategy"
        A["Full Dataset"] --> B["Calibration Split"]
        A --> C["Training Split"]
        A --> D["Validation Split"]
        
        B --> E["[:5%] for quick calibration<br/>[:10%] for better accuracy"]
        C --> F["Full training set<br/>or subset for fine-tuning"]
        D --> G["Optional for evaluation"]
    end
    
    subgraph "Example_Configurations"
        H["splits = {'calibration': 'train_gen[:5%]'}<br/>splits = {'calibration': 'train[:10%]', 'train': 'train[10%:]'}"]
    end
```

### Custom Dataset Processing

For domain-specific datasets, implement preprocessing functions:

```python
# Example from llama7b_quantize_sparse_cnn.py
def process_sample(sample):
    formatted = "Article:\n{}\n\n### Summarization:\n{}".format(
        sample["article"], sample["highlights"]
    )
    return tokenizer(
        formatted, 
        max_length=max_seq_length, 
        truncation=True,
        padding=False
    )

tokenized_dataset = dataset.map(
    process_sample, 
    remove_columns=["article", "highlights", "id"]
)
```

### Dataset Configuration Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `max_seq_length` | Token limit per sample | 512, 1024, 2048, 4096 |
| `num_calibration_samples` | Samples for calibration | 256, 512, 1024, 2048 |
| `pad_to_max_length` | Padding strategy | `False` for oneshot, `True` for training |

Sources: [examples/llama7b_quantize_sparse_cnn.py:38-58](), [examples/llama7b_w4a16_quantization.py:37-40](), [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:22-24]()

## Conclusion

The examples and tutorials provided in SparseML demonstrate the library's capabilities for optimizing different types of models across various domains. The recipe-driven approach allows for a flexible yet consistent way to apply optimization techniques, making it easy to integrate into existing workflows. For more detailed information about specific use cases, refer to the following sections:

- [Transformers Fine-tuning Examples](#7.1) for detailed examples of fine-tuning transformer models
- [Computer Vision Examples](#7.2) for more examples of optimizing computer vision models

---

# Page: Transformers and LLM Examples

# Transformers and LLM Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality-check.yaml](.github/workflows/quality-check.yaml)
- [Makefile](Makefile)
- [examples/llama7b_quantize_sparse_cnn.py](examples/llama7b_quantize_sparse_cnn.py)
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml](examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml)
- [examples/llama7b_sparse_quantized/README.md](examples/llama7b_sparse_quantized/README.md)
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py](examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py)
- [examples/llama7b_w4a16_quantization.ipynb](examples/llama7b_w4a16_quantization.ipynb)
- [examples/llama7b_w4a16_quantization.py](examples/llama7b_w4a16_quantization.py)
- [examples/llama7b_w8a8_quantization.py](examples/llama7b_w8a8_quantization.py)
- [src/sparseml/pytorch/nn/activations.py](src/sparseml/pytorch/nn/activations.py)
- [src/sparseml/transformers/compression/quantization_format.py](src/sparseml/transformers/compression/quantization_format.py)

</details>



## Introduction

This page provides practical examples for optimizing transformer models and large language models (LLMs) using SparseML. These examples demonstrate how to apply quantization, sparsification, and combined optimization techniques to reduce model size and improve inference performance while maintaining accuracy.

SparseML's transformer optimization capabilities enable you to:
- Apply one-shot quantization to LLMs using techniques like GPTQ
- Create sparse models with structured sparsity patterns (e.g., 2:4 sparsity)
- Combine sparsification and quantization for maximum compression
- Fine-tune models with sparsification applied during training
- Work with popular models like Llama, GPT, and other transformer architectures

For general information about sparsification techniques, see [Sparsification Techniques](#4) or for details about the underlying recipe system, see [Recipes](#3.1).

Sources:
- [examples/llama7b_sparse_quantized/README.md]()
- [examples/llama7b_w4a16_quantization.py]()
- [examples/llama7b_w8a8_quantization.py]()
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py]()

## Core API Functions

SparseML provides three main functions for transformer optimization, each designed for different use cases:

```mermaid
flowchart TD
    subgraph "SparseML Transformer API"
        oneshot["oneshot()\nOne-shot optimization"]
        apply["apply()\nMulti-stage optimization"]
        SparseAutoModel["SparseAutoModelForCausalLM\nModel loading and saving"]
        
        oneshot --> |"Quantization, Pruning"| OptimizedModel["Optimized Model"]
        apply --> |"Training + Optimization"| OptimizedModel
        SparseAutoModel --> |"from_pretrained()"| ModelLoad["Load Model"]
        SparseAutoModel --> |"save_pretrained()"| ModelSave["Save Compressed Model"]
        
        ModelLoad --> oneshot
        ModelLoad --> apply
        OptimizedModel --> ModelSave
    end
    
    subgraph "Input Sources"
        Recipe["Recipe YAML"]
        Dataset["Dataset\n(ultrachat-200k, custom, etc.)"]
        ModelStub["Model Stub\n(HF Hub, SparseZoo)"]
    end
    
    Recipe --> oneshot
    Recipe --> apply
    Dataset --> oneshot  
    Dataset --> apply
    ModelStub --> SparseAutoModel
```

| Function | Purpose | When to Use |
|----------|---------|-------------|
| `oneshot()` | Apply optimization without training | Quantization, one-shot pruning |
| `apply()` | Multi-stage optimization with training | Complex recipes with training stages |
| `SparseAutoModelForCausalLM` | Load/save optimized models | Model management and compression |

Sources:
- [examples/llama7b_w4a16_quantization.py:43-53]()
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:38-54]()
- [examples/llama7b_w8a8_quantization.py:49-59]()

## Quantization Examples

### W4A16 Quantization (4-bit Weights, 16-bit Activations)

W4A16 quantization reduces model size by ~75% while maintaining good accuracy. This example shows how to quantize Llama 7B to 4-bit weights:

**Python Script Example:**
```python
import torch
from sparseml.transformers import SparseAutoModelForCausalLM, oneshot

# GPTQ recipe for 4-bit channel-wise quantization
recipe = """
quant_stage:
    quant_modifiers:
        GPTQModifier:
            sequential_update: false
            ignore: ["lm_head"]
            config_groups:
                group_0:
                    weights:
                        num_bits: 4
                        type: "int"
                        symmetric: true
                        strategy: "channel"
                    targets: ["Linear"]
"""

# Load model with automatic GPU distribution
model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base", 
    torch_dtype=torch.bfloat16, 
    device_map="auto"
)

# Apply quantization with calibration
oneshot(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="./output_llama7b_w4a16_channel_compressed",
    splits={"calibration": "train_gen[:5%]"},
    max_seq_length=512,
    num_calibration_samples=512,
    save_compressed=True  # Saves in packed int4 format
)
```

**Key Parameters:**
- `strategy: "channel"` - Channel-wise quantization for best accuracy
- `sequential_update: false` - Parallel processing (requires more GPU memory)
- `save_compressed: True` - Packs weights for vLLM compatibility
- `ignore: ["lm_head"]` - Keeps language model head in full precision

Sources:
- [examples/llama7b_w4a16_quantization.py:1-53]()
- [examples/llama7b_w4a16_quantization.ipynb:39-131]()

### W8A8 Quantization (8-bit Weights and Activations)

W8A8 quantization provides moderate compression with excellent accuracy retention:

```python
import torch
from sparseml.transformers import SparseAutoModelForCausalLM, oneshot

# Recipe for 8-bit weights and dynamic 8-bit activations
recipe = """
quant_stage:
    quant_modifiers:
        GPTQModifier:
            sequential_update: false
            ignore: ["lm_head"]
            config_groups:
                group_0:
                    weights:
                        num_bits: 8
                        type: "int"
                        symmetric: true
                        strategy: "tensor"
                    input_activations:
                        num_bits: 8
                        type: "int"
                        symmetric: true
                        dynamic: true
                        strategy: "token"
                    targets: ["Linear"]
"""

# Apply W8A8 quantization
oneshot(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="./output_llama7b_w8a8_dynamic_compressed",
    splits={"calibration": "train_gen[:5%]"},
    num_calibration_samples=512,
    save_compressed=True
)
```

Sources:
- [examples/llama7b_w8a8_quantization.py:6-59]()

## Sparsification Examples

### Structured Sparsity (2:4 Pattern)

Structured sparsity maintains 50% sparsity in a pattern that enables hardware acceleration:

```mermaid
flowchart TD
    subgraph "2:4 Sparsity Pattern"
        Dense["Dense Weight Matrix\n[1, 2, 3, 4]"]
        Sparse["2:4 Sparse Matrix\n[0, 2, 3, 0]"]
        Hardware["Hardware Acceleration\nCompatible Pattern"]
        
        Dense --> |"SparseGPTModifier"| Sparse
        Sparse --> Hardware
    end
    
    subgraph "Recipe Configuration"
        SparseGPT["SparseGPTModifier:\nsparsity: 0.5\nmask_structure: '2:4'"]
        Sequential["sequential_update: false"]
        
        SparseGPT --> Sequential
    end
```

**Implementation Example:**
```python
# Recipe for 2:4 structured sparsity
sparsity_recipe = """
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false
"""

# Apply using oneshot
oneshot(
    model=model,
    dataset="ultrachat-200k",
    recipe=sparsity_recipe,
    output_dir="./output_llama7b_2_4_sparse",
    splits={"calibration": "train_gen[:5%]"},
    num_calibration_samples=512
)
```

The 2:4 pattern ensures that exactly 2 out of every 4 consecutive weights are non-zero, enabling efficient computation on modern GPUs.

Sources:
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-7]()
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:1-54]()

### Unstructured Sparsity

For scenarios where maximum flexibility is needed:

```python
# Recipe for 50% unstructured sparsity
unstructured_recipe = """
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      # No mask_structure specified = unstructured
      sequential_update: false
"""
```

Sources:
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml]()

## Combined Optimization Examples

### Sparse + Quantized Models

Combining sparsification and quantization achieves maximum compression while maintaining model quality:

```mermaid
flowchart TD
    subgraph "Multi-Stage Optimization Pipeline"
        OriginalModel["Original Dense Model\n(~13GB)"]
        SparseStage["Sparsity Stage (oneshot)\nSparseGPTModifier\n2:4 pattern, 50% sparse"]
        FinetuneStage["Finetuning Stage (train)\nConstantPruningModifier\nRecover accuracy"]
        QuantStage["Quantization Stage (oneshot)\nGPTQModifier\n4-bit weights"]
        FinalModel["Final Model\n(~1.7GB, 87% reduction)"]
        
        OriginalModel --> SparseStage
        SparseStage --> FinetuneStage  
        FinetuneStage --> QuantStage
        QuantStage --> FinalModel
    end
```

**Complete Example:**
```python
import torch
from sparseml.transformers import SparseAutoModelForCausalLM, apply

# Load base model
model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base", 
    torch_dtype=torch.bfloat16, 
    device_map="auto"
)

# Multi-stage recipe file (2:4_w4a16_recipe.yaml)
recipe = "2:4_w4a16_recipe.yaml"

# Apply all stages: sparsity -> finetuning -> quantization
apply(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="output_llama7b_2:4_w4a16_channel",
    splits={"calibration": "train_gen[:5%]", "train": "train_gen"},
    max_seq_length=512,
    num_calibration_samples=512,
    num_train_epochs=0.5,
    gradient_checkpointing=True,
    learning_rate=0.0001,
    lr_scheduler_type="cosine",
    warmup_ratio=0.1
)
```

**Recipe Structure (`2:4_w4a16_recipe.yaml`):**
```yaml
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false

finetuning_stage:
  run_type: train
  finetuning_modifiers:
    ConstantPruningModifier:
      targets: ['re:.*q_proj.weight', 're:.*k_proj.weight', 
                're:.*v_proj.weight', 're:.*o_proj.weight',
                're:.*gate_proj.weight', 're:.*up_proj.weight',
                're:.*down_proj.weight']
      start: 0

quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      sequential_update: false
      ignore: ["lm_head"]
      config_groups:
        group_0:
          weights:
            num_bits: 4
            type: "int"
            symmetric: true
            strategy: "channel"
          targets: ["Linear"]
```

Sources:
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:1-54]()
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-36]()
- [examples/llama7b_sparse_quantized/README.md:1-89]()

### Working with Pre-Sparse Models

You can also apply quantization to already-sparse models:

```python
from datasets import load_dataset
from sparseml.transformers import SparseAutoModelForCausalLM, SparseAutoTokenizer, oneshot

# Load a pre-sparsified model (50% sparse with 2:4 structure)
model_stub = "neuralmagic/SparseLlama-2-7b-cnn-daily-mail-pruned_50.2of4"
model = SparseAutoModelForCausalLM.from_pretrained(
    model_stub, torch_dtype=torch.bfloat16, device_map="auto"
)
tokenizer = SparseAutoTokenizer.from_pretrained(model_stub)

# Custom dataset preprocessing
dataset = load_dataset("abisee/cnn_dailymail", "1.0.0", split="train[:5%]")

def process_sample(sample):
    formatted = "Article:\n{}\n\n### Summarization:\n{}".format(
        sample["article"], sample["highlights"]
    )
    return tokenizer(formatted, padding=False, max_length=4096, truncation=True)

tokenized_dataset = dataset.map(
    process_sample, remove_columns=["article", "highlights", "id"]
)

# Apply quantization to sparse model
oneshot(
    model=model,
    dataset=tokenized_dataset,
    recipe=quantization_recipe,
    output_dir="./llama7b_sparse_24_w4a16_channel_compressed",
    num_calibration_samples=1024,
    save_compressed=True
)
```

Sources:
- [examples/llama7b_quantize_sparse_cnn.py:1-74]()

## Custom Dataset Examples

### Dataset Formats and Preprocessing

SparseML supports multiple ways to work with datasets for transformer optimization:

```mermaid
flowchart TD
    subgraph "Dataset Input Sources"
        BuiltIn["Built-in Datasets\n(ultrachat-200k, gsm8k, etc.)"]
        HFDataset["Hugging Face Dataset\nload_dataset()"]
        TokenizedDataset["Pre-tokenized Dataset\ndatasets.Dataset"]
        LocalFiles["Local Files\n(JSON, CSV, text)"]
    end
    
    subgraph "Processing Pipeline"
        FormatTemplate["Format with Template\n(Alpaca, Chat, etc.)"]
        Tokenization["Tokenization\nSparseAutoTokenizer"]
        SplitDataset["Dataset Splitting\n(train, calibration, eval)"]
    end
    
    BuiltIn --> FormatTemplate
    HFDataset --> FormatTemplate
    LocalFiles --> FormatTemplate
    FormatTemplate --> Tokenization
    Tokenization --> TokenizedDataset
    TokenizedDataset --> SplitDataset
```

**Common Dataset Preprocessing Pattern:**
```python
from datasets import load_dataset
from sparseml.transformers import SparseAutoTokenizer

# 1. Load raw dataset
dataset = load_dataset("abisee/cnn_dailymail", "1.0.0", split="train[:5%]")
tokenizer = SparseAutoTokenizer.from_pretrained(model_stub)

# 2. Create formatting function
def process_sample(sample):
    # Format according to your task
    formatted = "Article:\n{}\n\n### Summarization:\n{}".format(
        sample["article"], sample["highlights"]
    )
    
    # Tokenize
    return tokenizer(
        formatted, 
        padding=False,  # No padding for oneshot
        max_length=4096, 
        truncation=True
    )

# 3. Apply preprocessing
tokenized_dataset = dataset.map(
    process_sample, 
    remove_columns=["article", "highlights", "id"]
)

# 4. Use with SparseML
oneshot(
    model=model,
    dataset=tokenized_dataset,  # Pass processed dataset
    recipe=recipe,
    num_calibration_samples=1024
)
```

### Built-in Dataset Support

| Dataset | Usage | Best For |
|---------|-------|----------|
| `"ultrachat-200k"` | General chat/instruction following | Most LLM optimization tasks |
| `"gsm8k"` | Math reasoning | Evaluating logical reasoning retention |
| `"open_platypus"` | Code generation | Programming-focused models |
| `"ptb"` | Language modeling | Perplexity evaluation |

**Built-in Dataset Example:**
```python
# Use built-in dataset with automatic preprocessing
oneshot(
    model=model,
    dataset="ultrachat-200k",  # Built-in dataset
    recipe=recipe,
    splits={"calibration": "train_gen[:5%]"},  # Specify split
    num_calibration_samples=512
)
```

Sources:
- [examples/llama7b_quantize_sparse_cnn.py:38-73]()
- [examples/llama7b_w4a16_quantization.py:31-53]()
- [examples/llama7b_w8a8_quantization.py:37-59]()

## Model Loading and Saving

### Loading Models from Different Sources

SparseML's `SparseAutoModelForCausalLM` extends Hugging Face's model loading with support for sparse and quantized models:

```mermaid
flowchart TD
    subgraph "Model Sources"
        HFHub["Hugging Face Hub\n'microsoft/DialoGPT-large'"]
        SparseZoo["SparseZoo\n'zoo:llama2-7b-...'"]
        LocalPath["Local Path\n'/path/to/model'"]
    end
    
    subgraph "SparseAutoModelForCausalLM"
        LoadModel["from_pretrained()"]
        AutoDecompress["Automatic Decompression"]
        ApplyConfig["Apply Sparsity/Quantization Config"]
        SaveModel["save_pretrained()"]
    end
    
    subgraph "Output Formats"
        UncompressedSave["Uncompressed\nsave_compressed=False"]
        CompressedSave["Compressed\nsave_compressed=True"]
        PackedINT4["Packed INT4\nfor vLLM compatibility"]
    end
    
    HFHub --> LoadModel
    SparseZoo --> LoadModel
    LocalPath --> LoadModel
    
    LoadModel --> AutoDecompress
    AutoDecompress --> ApplyConfig
    ApplyConfig --> SaveModel
    
    SaveModel --> UncompressedSave
    SaveModel --> CompressedSave
    SaveModel --> PackedINT4
```

**Loading Examples:**
```python
import torch
from sparseml.transformers import SparseAutoModelForCausalLM

# Load from Hugging Face Hub
model = SparseAutoModelForCausalLM.from_pretrained(
    "microsoft/DialoGPT-large",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

# Load from SparseZoo (pre-optimized models)
model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

# Load pre-sparse model
sparse_model = SparseAutoModelForCausalLM.from_pretrained(
    "neuralmagic/SparseLlama-2-7b-cnn-daily-mail-pruned_50.2of4",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)
```

### Saving Optimized Models

**Compression Options:**
```python
# Save in different formats after optimization
model.save_pretrained(
    "output_model",
    save_compressed=False  # "Fake quantized" - preserves original weights
)

model.save_pretrained(
    "output_model_compressed", 
    save_compressed=True   # Packed format for deployment
)
```

**Compression Format Selection:**
The `infer_quantization_format()` function automatically determines the best compression format:

```python
# Automatic format selection based on quantization
oneshot(
    model=model,
    dataset=dataset,
    recipe=recipe,
    output_dir=output_dir,
    save_compressed=True  # Automatically selects pack_quantized for 4-bit
)
```

| Quantization | Compression Format | Use Case |
|--------------|-------------------|----------|
| 4-bit weights | `pack_quantized` | vLLM deployment |
| 8-bit weights | `int_quantized` | General deployment |
| Mixed precision | `int_quantized` | Flexible deployment |

Sources:
- [examples/llama7b_w4a16_quantization.py:25-33]()
- [examples/llama7b_sparse_quantized/README.md:75-83]()
- [src/sparseml/transformers/compression/quantization_format.py:29-57]()

## Recipe Patterns and Best Practices

### Common Recipe Patterns

SparseML recipes define optimization strategies through YAML configuration. Here are common patterns:

```mermaid
flowchart TD
    subgraph "Recipe Types"
        Simple["Simple Recipe\nSingle modifier"]
        Staged["Multi-Stage Recipe\nSequential optimization"]
        ConfigGroup["Config Groups\nDifferent settings per layer type"]
    end
    
    subgraph "Common Modifiers"
        GPTQ["GPTQModifier\nQuantization"]
        SparseGPT["SparseGPTModifier\nPruning"]
        ConstantPruning["ConstantPruningModifier\nMaintain sparsity"]
    end
    
    Simple --> GPTQ
    Staged --> SparseGPT
    Staged --> ConstantPruning  
    Staged --> GPTQ
    ConfigGroup --> GPTQ
```

**Pattern 1: Simple Quantization**
```yaml
quant_stage:
    quant_modifiers:
        GPTQModifier:
            sequential_update: false
            ignore: ["lm_head"]
            config_groups:
                group_0:
                    weights:
                        num_bits: 4
                        type: "int"
                        symmetric: true
                        strategy: "channel"
                    targets: ["Linear"]
```

**Pattern 2: Multi-Stage Optimization**
```yaml
# Stage 1: Create sparsity
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"

# Stage 2: Fine-tune to recover accuracy  
finetuning_stage:
  run_type: train
  finetuning_modifiers:
    ConstantPruningModifier:
      targets: ['re:.*\.weight']
      start: 0

# Stage 3: Quantize the sparse model
quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      # ... quantization config
```

### Quantization Strategies

| Strategy | Memory Usage | Accuracy | Speed | Best For |
|----------|--------------|----------|-------|----------|
| `"tensor"` | Lowest | Lower | Fastest | Quick experiments |
| `"group"` | Medium | Medium | Medium | Balanced performance |
| `"channel"` | Highest | Highest | Slower | Production models |

**Group-wise Quantization Example:**
```yaml
GPTQModifier:
    config_groups:
        group_0:
            weights:
                num_bits: 4
                strategy: "group"
                group_size: 128  # Quantize in groups of 128
```

### Target Selection Patterns

Control which layers get optimized using target patterns:

```yaml
# Target all Linear layers
targets: ["Linear"]

# Target specific projection layers with regex
targets: [
    're:.*q_proj.weight',
    're:.*k_proj.weight', 
    're:.*v_proj.weight',
    're:.*o_proj.weight'
]

# Ignore specific layers
ignore: ["lm_head", "embed_tokens"]
```

Sources:
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-36]()
- [examples/llama7b_w4a16_quantization.py:7-21]()
- [examples/llama7b_w8a8_quantization.py:7-27]()

## Advanced Features

### Quantization Schemes

SparseML supports several quantization approaches for transformers:

| Strategy | Description | Typical Use |
|----------|-------------|-------------|
| `tensor` | Per-tensor quantization | Fastest but lowest accuracy |
| `group` | Group-wise quantization | Balance of speed and accuracy |
| `channel` | Channel-wise quantization | Highest accuracy |

Example recipe configuration:

```yaml
GPTQModifier:
    config_groups:
        group_0:
            weights:
                num_bits: 4
                type: "int"
                symmetric: true
                strategy: "channel"  # or "tensor" or "group"
                group_size: 128      # only needed for "group" strategy
```

Sources:
- [examples/llama7b_sparse_quantized/README.md:82-89]()
- [examples/llama7b_w4a16_quantization.py]()
- [examples/llama7b_w8a8_quantization.py]()

### Structured Sparsity

SparseML supports different sparsity patterns, including structured sparsity like 2:4 (2 out of every 4 elements are zero):

```yaml
SparseGPTModifier:
    sparsity: 0.5
    mask_structure: "2:4"
    sequential_update: false
```

This format is important because:
- It enables hardware acceleration on compatible GPUs
- It provides good balance between sparsity and model quality
- It's a pattern recognized and optimized by the DeepSparse engine

Sources:
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-7]()
- [src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py:39-230]()
- [src/sparseml/transformers/compression/helpers.py:30-101]()

---

# Page: Computer Vision Examples

# Computer Vision Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/llama7b_quantize_sparse_cnn.py](examples/llama7b_quantize_sparse_cnn.py)
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml](examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml)
- [examples/llama7b_sparse_quantized/README.md](examples/llama7b_sparse_quantized/README.md)
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py](examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py)
- [examples/llama7b_w4a16_quantization.ipynb](examples/llama7b_w4a16_quantization.ipynb)
- [examples/llama7b_w4a16_quantization.py](examples/llama7b_w4a16_quantization.py)
- [examples/llama7b_w8a8_quantization.py](examples/llama7b_w8a8_quantization.py)
- [src/sparseml/transformers/compression/quantization_format.py](src/sparseml/transformers/compression/quantization_format.py)

</details>



This page provides practical examples for optimizing computer vision models using SparseML. It focuses on two primary domains: image classification using PyTorch/TorchVision integration and object detection using YOLOv8/Ultralytics integration.

For transformer-based model examples, see [Transformers and LLM Examples](#7.1).

## Overview

SparseML provides CLI commands and Python APIs for training, optimizing, and exporting computer vision models. The framework supports multiple optimization techniques including pruning, quantization, and knowledge distillation.

### Computer Vision CLI Commands

```mermaid
flowchart TD
    subgraph "CLI_Commands"
        ic_train["sparseml.image_classification.train"]
        ic_export["sparseml.image_classification.export_onnx"]
        ul_train["sparseml.ultralytics.train"]
        ul_export["sparseml.ultralytics.export_onnx"]
    end
    
    subgraph "Core_Classes"
        torchvision_train["src/sparseml/pytorch/torchvision/train.py"]
        torchvision_export["src/sparseml/pytorch/torchvision/export_onnx.py"]
        yolo_train["src/sparseml/yolov8/train.py"]
        yolo_export["src/sparseml/yolov8/export.py"]
    end
    
    subgraph "Trainer_Classes"
        SparseDetectionTrainer["SparseDetectionTrainer"]
        SparseClassificationTrainer["SparseClassificationTrainer"]
        SparseSegmentationTrainer["SparseSegmentationTrainer"]
    end
    
    ic_train --> torchvision_train
    ic_export --> torchvision_export
    ul_train --> yolo_train
    ul_export --> yolo_export
    
    yolo_train --> SparseDetectionTrainer
    yolo_train --> SparseClassificationTrainer
    yolo_train --> SparseSegmentationTrainer
```

Sources:
- [src/sparseml/pytorch/torchvision/train.py]()
- [src/sparseml/pytorch/torchvision/export_onnx.py]()
- [src/sparseml/yolov8/train.py]()
- [src/sparseml/yolov8/export.py]()
- [src/sparseml/yolov8/trainers.py:89-595]()

## Image Classification Examples

### Basic Image Classification Training

Train a ResNet-50 model on ImageNet with pruning using the CLI:

```bash
sparseml.image_classification.train \
    --recipe "zoo:cv/classification/resnet_v1-50/pytorch/sparseml/imagenet/pruned-conservative?recipe_type=original" \
    --dataset-path /path/to/imagenet \
    --arch-key resnet50 \
    --pretrained True \
    --batch-size 128 \
    --workers 8 \
    --epochs 15 \
    --output-dir ./output/resnet50-pruned
```

### Image Classification with Custom Recipe

Create a custom recipe file `resnet_pruning.yaml`:

```yaml
version: 1.1.0

training_modifiers:
  - !EpochRangeModifier
    start_epoch: 0
    end_epoch: 15

pruning_modifiers:
  - !GMPruningModifier
    init_sparsity: 0.05
    final_sparsity: 0.80
    start_epoch: 2.0
    end_epoch: 10.0
    update_frequency: 1.0
    params: ["re:.*weight"]
```

Train with the custom recipe:

```bash
sparseml.image_classification.train \
    --recipe resnet_pruning.yaml \
    --dataset-path /path/to/dataset \
    --arch-key resnet50 \
    --pretrained True \
    --output-dir ./output/custom-pruned
```

### Export to ONNX

Export the trained model for deployment:

```bash
sparseml.image_classification.export_onnx \
    --arch-key resnet50 \
    --checkpoint-path ./output/resnet50-pruned/model_best.pth \
    --dataset-path /path/to/validation \
    --save-dir ./output/exported
```

### TorchVision Integration Architecture

```mermaid
flowchart TD
    subgraph "CLI_Entry"
        ic_train_cmd["sparseml.image_classification.train"]
        ic_export_cmd["sparseml.image_classification.export_onnx"]
    end
    
    subgraph "Core_Functions"
        train_main["train_main()"]
        export_main["export_main()"]
    end
    
    subgraph "Key_Classes"
        ScheduledModifierManager["ScheduledModifierManager"]
        ModuleAnalyzer["ModuleAnalyzer"]
        ImageFolderDataset["ImageFolderDataset"]
        TorchVisionModel["TorchVision Model"]
    end
    
    ic_train_cmd --> train_main
    ic_export_cmd --> export_main
    
    train_main --> ScheduledModifierManager
    train_main --> ModuleAnalyzer
    train_main --> ImageFolderDataset
    train_main --> TorchVisionModel
```

Sources:
- [src/sparseml/pytorch/torchvision/train.py:361-807]()
- [src/sparseml/pytorch/torchvision/export_onnx.py]()
- [src/sparseml/pytorch/optim/analyzer_module.py:62-471]()

## Object Detection Examples (YOLOv8)

### Basic YOLOv8 Object Detection Training

Train a YOLOv8n model on COCO with pruning:

```bash
sparseml.ultralytics.train \
    --data coco.yaml \
    --model yolov8n.pt \
    --epochs 100 \
    --recipe zoo:yolov8-coco-pruned_moderate
```

### YOLOv8 with Custom Pruning Recipe

Create a custom recipe `yolov8_pruning.yaml`:

```yaml
version: 1.1.0

training_modifiers:
  - !EpochRangeModifier
    start_epoch: 0
    end_epoch: 100

pruning_modifiers:
  - !GMPruningModifier
    init_sparsity: 0.05
    final_sparsity: 0.50
    start_epoch: 10.0
    end_epoch: 80.0
    update_frequency: 1.0
    params: ["re:.*\\.conv\\.weight"]
```

Train with the custom recipe:

```bash
sparseml.ultralytics.train \
    --data coco.yaml \
    --model yolov8n.pt \
    --epochs 100 \
    --recipe yolov8_pruning.yaml \
    --project runs/prune \
    --name yolov8n_pruned
```

### YOLOv8 Pruning + Quantization Recipe

Create a combined optimization recipe `yolov8_pq.yaml`:

```yaml
version: 1.1.0

training_modifiers:
  - !EpochRangeModifier
    start_epoch: 0
    end_epoch: 100

pruning_modifiers:
  - !GMPruningModifier
    init_sparsity: 0.05
    final_sparsity: 0.40
    start_epoch: 10.0
    end_epoch: 70.0
    update_frequency: 1.0
    params: ["re:.*\\.conv\\.weight"]

quantization_modifiers:
  - !QuantizationModifier
    start_epoch: 75.0
    freeze_bn_stats_epoch: 85.0
    disable_quantization_observer_epoch: 90.0
    ignore: ["Upsample", "Concat", "SiLU"]
```

### Export YOLOv8 Model to ONNX

Export the trained model:

```bash
sparseml.ultralytics.export_onnx \
    --model runs/prune/yolov8n_pruned/weights/best.pt \
    --save-dir ./exports/yolov8n_optimized
```

### YOLOv8 Trainer Architecture

```mermaid
flowchart TD
    subgraph "CLI_Commands"
        ul_train["sparseml.ultralytics.train"]
        ul_export["sparseml.ultralytics.export_onnx"]
    end
    
    subgraph "Trainer_Classes"
        SparseTrainer["SparseTrainer"]
        SparseDetectionTrainer["SparseDetectionTrainer"] 
        SparseClassificationTrainer["SparseClassificationTrainer"]
        SparseSegmentationTrainer["SparseSegmentationTrainer"]
    end
    
    subgraph "Validator_Classes"
        SparseValidator["SparseValidator"]
        SparseDetectionValidator["SparseDetectionValidator"]
        SparseClassificationValidator["SparseClassificationValidator"] 
        SparseSegmentationValidator["SparseSegmentationValidator"]
    end
    
    subgraph "Core_Components"
        ScheduledModifierManager["ScheduledModifierManager"]
        SparseYOLO["SparseYOLO"]
        export_samples["export_samples()"]
    end
    
    ul_train --> SparseDetectionTrainer
    ul_train --> SparseClassificationTrainer
    ul_train --> SparseSegmentationTrainer
    
    SparseDetectionTrainer --> SparseTrainer
    SparseClassificationTrainer --> SparseTrainer
    SparseSegmentationTrainer --> SparseTrainer
    
    SparseTrainer --> ScheduledModifierManager
    SparseTrainer --> SparseDetectionValidator
    SparseTrainer --> SparseClassificationValidator
    SparseTrainer --> SparseSegmentationValidator
    
    ul_export --> SparseYOLO
    ul_export --> export_samples
```

Sources:
- [src/sparseml/yolov8/trainers.py:89-595]()
- [src/sparseml/yolov8/validators.py:35-207]()
- [src/sparseml/yolov8/train.py:219-231]()
- [src/sparseml/yolov8/export.py:91-101]()
- [src/sparseml/yolov8/utils/export_samples.py:47-138]()

## One-Shot Optimization Examples

### One-Shot Pruning for Pre-trained Models

Apply sparsification to a pre-trained model without retraining using one-shot recipes:

```bash
# One-shot pruning for image classification
sparseml.image_classification.export_onnx \
    --arch-key resnet50 \
    --checkpoint-path ./pretrained_model.pth \
    --dataset-path ./validation_data \
    --one-shot ./oneshot_pruning_recipe.yaml \
    --save-dir ./oneshot_output
```

Example one-shot recipe `oneshot_pruning_recipe.yaml`:

```yaml
version: 1.1.0

oneshot_modifiers:
  - !OBCPruningModifier
    sparsity: 0.5
    targets: ["re:.*weight"]
    block_size: 128
    quantize_activations: False
```

### YOLOv8 One-Shot Optimization

```bash
# One-shot optimization for YOLOv8
sparseml.ultralytics.export_onnx \
    --model yolov8n.pt \
    --one-shot ./yolov8_oneshot.yaml \
    --save-dir ./yolov8_oneshot_output
```

### Common Workflow Architecture

```mermaid
flowchart TD
    subgraph "Training_Workflow"
        select_model["Select Base Model"]
        create_recipe["Create Recipe"]
        train_model["Train with Recipe"]
        validate["Validate Performance"]
        export_onnx["Export to ONNX"]
    end
    
    subgraph "One_Shot_Workflow"
        load_pretrained["Load Pre-trained Model"]
        oneshot_recipe["One-shot Recipe"]
        apply_oneshot["Apply One-shot"]
        export_direct["Export Directly"]
    end
    
    subgraph "Recipe_Types"
        GMPruningModifier["GMPruningModifier"]
        OBCPruningModifier["OBCPruningModifier"]
        QuantizationModifier["QuantizationModifier"]
        EpochRangeModifier["EpochRangeModifier"]
    end
    
    subgraph "Export_Components"
        export_samples_func["export_samples()"]
        deployment_dir["deployment/"]
        onnx_model["model.onnx"]
        config_json["config.json"]
    end
    
    select_model --> create_recipe
    create_recipe --> train_model
    train_model --> validate
    validate --> export_onnx
    
    load_pretrained --> oneshot_recipe
    oneshot_recipe --> apply_oneshot
    apply_oneshot --> export_direct
    
    create_recipe --> GMPruningModifier
    create_recipe --> QuantizationModifier
    create_recipe --> EpochRangeModifier
    oneshot_recipe --> OBCPruningModifier
    
    export_onnx --> export_samples_func
    export_direct --> export_samples_func
```

Sources:
- [src/sparseml/yolov8/trainers.py:661-729]()
- [src/sparseml/pytorch/torchvision/train.py:361-807]()
- [src/sparseml/yolov8/utils/export_samples.py:47-138]()

## Advanced Features

### Tracking Model Performance

SparseML provides tools to track key model metrics during training and optimization:

- **FLOPs analysis**: Monitor computational complexity using `ModuleAnalyzer`
- **Parameter counting**: Track total parameters and sparsity levels
- **Validation metrics**: Monitor accuracy, mAP, and other task-specific metrics

The `ModuleAnalyzer` class can:
- Calculate FLOPs for each layer and the entire model
- Track parameter counts and sparsity levels
- Identify which layers contribute most to computational cost

Sources:
- [src/sparseml/pytorch/optim/analyzer_module.py:62-471]()
- [tests/sparseml/pytorch/optim/test_analyzer_module.py:100-134]()

### One-Shot Optimization

SparseML supports one-shot optimization for quick model sparsification without full retraining:

1. Start with a pre-trained model
2. Apply a one-shot recipe that defines pruning and/or quantization
3. Export the optimized model

This is particularly useful for rapid prototyping or when full retraining is too time-consuming.

Example for YOLOv8:
```
sparseml.ultralytics.export_onnx --model path/to/model.pt --one-shot path/to/one_shot_recipe.yaml
```

Sources:
- [src/sparseml/yolov8/trainers.py:661-729]()
- [src/sparseml/yolov8/export.py:55-58]()
- [tests/integrations/yolov5/configs/pre-commit/test_cli.yaml:1-6]()

### Exporting Samples for Validation

When exporting models to ONNX, SparseML can include sample inputs and outputs to validate deployment:

```mermaid
flowchart TD
    subgraph "Export Process"
        model["Sparse Model"]
        onnx["ONNX Export"]
        samples["Sample Generation"]
        deploy["Deployment Package"]
    end
    
    model --> onnx
    model --> samples
    onnx --> deploy
    samples --> deploy
    
    subgraph "Deployment Package Structure"
        direction TB
        root["Root Directory"]
        model_onnx["model.onnx"]
        deploy_dir["deployment/"]
        d_model["deployment/model.onnx"]
        d_config["deployment/config.json"]
        d_recipe["deployment/recipe.yaml"]
        d_samples["deployment/sample-inputs/"]
        d_outputs["deployment/sample-outputs/"]
    end
    
    deploy --> root
    root --> model_onnx
    root --> deploy_dir
    deploy_dir --> d_model & d_config & d_recipe & d_samples & d_outputs
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class model,onnx,samples,deploy,root,model_onnx,deploy_dir,d_model,d_config,d_recipe,d_samples,d_outputs component;
```

Sources:
- [src/sparseml/yolov8/utils/export_samples.py:47-138]()
- [src/sparseml/yolov8/trainers.py:757-789]()

## Training Visualization and Logging

SparseML supports various logging mechanisms during training:

- **TensorBoard**: Visualize training metrics
- **WANDB**: Track experiments and metrics
- **Python Logger**: Standard logging to console

The training metrics tracked include:
- Loss values 
- Accuracy metrics (Top-1, Top-5 for classification, mAP for detection)
- Learning rates
- Sparsity levels
- FLOPs (if tracking enabled)

Sources:
- [src/sparseml/pytorch/torchvision/train.py:615-632]()
- [src/sparseml/yolov8/trainers.py:307-321]()

## Supported Optimization Techniques

### Pruning

SparseML supports various pruning methods for computer vision models:

- **Magnitude Pruning**: Remove weights with smallest magnitude
- **RigL Pruning**: Dynamic sparse training with pruning and growing connections
- **N:M Pruning**: Structured sparsity maintaining N non-zero weights out of every M weights

### Quantization

Quantization reduces model precision from float32 to int8:

- **Post-Training Quantization**: Apply quantization after training
- **Quantization-Aware Training (QAT)**: Train with simulated quantization for better accuracy

### Combined Techniques

Recipes can combine multiple techniques for maximum optimization. Common combinations include:

- **Pruning + Quantization**: First prune to remove unnecessary weights, then quantize for further size reduction
- **Staged Pruning + Quantization**: Apply pruning in early stages, then quantization in later stages

Sources:
- [src/sparseml/pytorch/sparsification/pruning/modifier_pruning_rigl.py:89-137]()
- [tests/integrations/yolov5/configs/commit/recipe_short_prune_quant.md:1-48]()

## Summary

SparseML provides comprehensive support for optimizing computer vision models across different frameworks and tasks. The TorchVision and YOLOv8 integrations enable easy application of sparsification techniques to image classification, object detection, and segmentation models. The recipe-driven approach allows for flexible and customizable optimization strategies.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Integrations-post-merge-check.yaml](.github/workflows/Integrations-post-merge-check.yaml)
- [.github/workflows/integrations-check.yaml](.github/workflows/integrations-check.yaml)
- [.github/workflows/test-check.yaml](.github/workflows/test-check.yaml)
- [src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py](src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py)
- [src/sparseml/transformers/compression/helpers.py](src/sparseml/transformers/compression/helpers.py)
- [src/sparseml/transformers/compression/sparsity_config.py](src/sparseml/transformers/compression/sparsity_config.py)
- [src/sparseml/transformers/sparsification/compressed_tensors_utils.py](src/sparseml/transformers/sparsification/compressed_tensors_utils.py)
- [src/sparseml/transformers/sparsification/sparse_model.py](src/sparseml/transformers/sparsification/sparse_model.py)
- [tests/sparseml/transformers/compression/recipes/new_quant_simple.yaml](tests/sparseml/transformers/compression/recipes/new_quant_simple.yaml)
- [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py](tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py)

</details>



This document covers the development workflow, testing infrastructure, and quality assurance processes for SparseML contributors and maintainers. It provides an overview of how code changes are validated, tested, and integrated into the main codebase.

For specific details about CI/CD workflows and quality checks, see [CI/CD and Quality Assurance](#8.1). For information about the integration testing framework, see [Integration Testing Framework](#8.2). For build system and packaging details, see [Build System and Packaging](#8.3).

## Development Workflow Overview

SparseML follows a comprehensive development workflow that ensures code quality through multiple layers of testing and validation. The workflow is designed to catch issues early and maintain compatibility across different framework integrations.

### Testing Architecture

The testing system is organized into multiple layers, each targeting different aspects of the codebase:

```mermaid
graph TD
    A["Code Changes"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["Framework-Specific Tests"]
    
    B --> E["test-setup job"]
    C --> F["integrations-tests job"]
    D --> G["Component Test Jobs"]
    
    E --> H["base-tests"]
    E --> I["deepsparse-tests"]
    E --> J["onnx-tests"]
    E --> K["pytorch-tests"]
    E --> L["transformers-tests"]
    E --> M["export-tests"]
    
    F --> N["testinteg make target"]
    
    G --> O["Component Validation"]
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
    
    O --> P["Merge Approval"]
```

**Testing Layers Structure**

Sources: [.github/workflows/test-check.yaml:1-315](), [.github/workflows/integrations-check.yaml:1-78]()

## CI/CD Pipeline Architecture

The continuous integration system uses GitHub Actions to orchestrate testing across different components and framework integrations. The pipeline is designed to minimize resource usage by only running tests for changed components.

```mermaid
graph LR
    A["Pull Request"] --> B["test-setup"]
    A --> C["integrations-tests"]
    
    B --> D{Change Detection}
    D --> E["base-check"]
    D --> F["deepsparse-check"] 
    D --> G["onnx-check"]
    D --> H["pytorch-check"]
    D --> I["transformers-check"]
    D --> J["export-check"]
    
    E --> K["base-tests ubuntu-22.04"]
    F --> L["deepsparse-tests ubuntu-22.04"]
    G --> M["onnx-tests ubuntu-22.04"]
    H --> N["pytorch-tests k8s-eng-gpu-64G-v100-32G"]
    I --> O["transformers-tests k8s-eng-gpu-64G-v100-32G"]
    J --> P["export-tests ubuntu-22.04"]
    
    C --> Q["SPARSEML_TEST_CADENCE=pre-commit"]
    Q --> R["testinteg TARGETS"]
```

**CI/CD Job Architecture**

The system uses intelligent change detection to determine which test suites to run:

| Component | Detection Pattern | Test Environment | Dependencies |
|-----------|------------------|------------------|--------------|
| `base` | `[src\|tests]/sparseml\|setup.py\|.github` | `ubuntu-22.04` | `onnxruntime` |
| `deepsparse` | `[src\|tests]/sparseml/deepsparse` | `ubuntu-22.04` | `deepsparse,onnxruntime` |  
| `onnx` | `[src\|tests]/sparseml/onnx` | `ubuntu-22.04` | `torchvision,onnxruntime` |
| `pytorch` | `[src\|tests]/sparseml/modifiers\|pytorch` | `k8s-eng-gpu-64G-v100-32G` | `torchvision,transformers` |
| `transformers` | `[src\|tests]/sparseml/transformers` | `k8s-eng-gpu-64G-v100-32G` | `torch,transformers,onnxruntime` |
| `export` | `[src\|tests]/sparseml/export` | `ubuntu-22.04` | `torch,transformers,torchvision` |

Sources: [.github/workflows/test-check.yaml:34-69](), [.github/workflows/test-check.yaml:142-315]()

## Test Environment Configuration

### Environment Variables and Test Modes

The testing system uses several environment variables to control test behavior:

- `SPARSEZOO_TEST_MODE="true"` - Enables test-specific behavior in SparseZoo integration
- `SPARSEML_TEST_CADENCE` - Controls test scope (`"pre-commit"` vs `"commit"`)
- `CLEARML_*` - ClearML integration credentials for experiment tracking

### Dependency Management

Each test job installs specific dependency combinations to validate compatibility:

```mermaid
graph TD
    A["Test Job Setup"] --> B["Python Environment"]
    B --> C["sparsezoo/ checkout"]
    B --> D["compressed-tensors/ checkout"]
    
    C --> E["pip install sparsezoo/"]
    D --> F["pip install compressed-tensors/"]
    
    E --> G["Clean Directories"]
    F --> G
    
    G --> H["Install SparseML Variants"]
    H --> I[".[dev,onnxruntime]"]
    H --> J[".[dev,deepsparse,onnxruntime]"]
    H --> K[".[dev,torchvision,onnxruntime]"] 
    H --> L[".[dev,torchvision,onnxruntime,transformers]"]
    H --> M[".[dev,torch,transformers,onnxruntime]"]
    H --> N[".[dev,torch,transformers,torchvision,onnxruntime]"]
```

**Test Environment Setup Flow**

Sources: [.github/workflows/test-check.yaml:86-91](), [.github/workflows/test-check.yaml:163-178]()

## Testing Framework Components

### Unit Test Execution

Unit tests are executed using the `make test` target with optional component targeting:

```bash
make test                           # Run all unit tests
make test TARGETS=deepsparse       # Run deepsparse-specific tests  
make test TARGETS=pytorch          # Run pytorch-specific tests
make test TARGETS=transformers     # Run transformers-specific tests
```

### Integration Test Framework

Integration tests use the `make testinteg` target and are designed to validate end-to-end workflows:

```bash
make testinteg TARGETS=yolov5,transformers,image_classification
```

The integration test system supports different test cadences:
- `SPARSEML_TEST_CADENCE="pre-commit"` - Lightweight tests for PR validation
- `SPARSEML_TEST_CADENCE="commit"` - Comprehensive tests for post-merge validation

Sources: [.github/workflows/test-check.yaml:92-93](), [.github/workflows/integrations-check.yaml:76-77]()

## Model Testing and Validation

### Sparse Model Testing Infrastructure

The testing system includes comprehensive validation for sparse model functionality, including model loading, compression, and format conversion:

```mermaid
graph TD
    A["SparseAutoModelForCausalLM.from_pretrained"] --> B["Model Loading Tests"]
    A --> C["Compression Tests"] 
    A --> D["Format Conversion Tests"]
    
    B --> E["test_sparse_model_reload"]
    C --> F["test_dense_model_save"]
    D --> G["test_quant_model_reload"]
    
    E --> H["ModelCompressor.from_pretrained"]
    F --> I["SparsityConfigMetadata.infer_global_sparsity"]
    G --> J["compress_quantized_weights"]
    
    H --> K["Decompression Validation"]
    I --> L["Sparsity Statistics"]
    J --> M["Quantization Status Check"]
```

**Model Testing Components**

The test infrastructure validates multiple model formats and compression configurations:

| Test Type | Configuration | Validation Target |
|-----------|---------------|-------------------|
| Sparse Model Reload | `compressed=True/False`, `BitmaskConfig/DenseSparsityConfig` | Model state preservation |
| Dense Model Save | `skip_compression_stats`, `save_compressed` | Compression metadata |
| Quantized Model Reload | `"dense"/"int_quantized"` formats | Quantization accuracy |

Sources: [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:37-121](), [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:123-151]()

## Quality Assurance Process

### Compression and Quantization Validation

The testing framework includes specialized validation for model compression and quantization:

- **Sparsity Structure Inference**: Tests validate that `SparsityConfigMetadata.infer_sparsity_structure()` correctly identifies sparsity patterns
- **Global Sparsity Calculation**: Verification that `SparsityConfigMetadata.infer_global_sparsity()` produces accurate measurements  
- **Quantization Status Tracking**: Tests ensure `QuantizationStatus.FROZEN` and `QuantizationStatus.COMPRESSED` states are properly maintained

### Model Format Compatibility

The system validates compatibility across different model formats and precision levels:

```python
# Test matrix includes combinations of:
dtype_options = [torch.float32, torch.float16, torch.bfloat16]
compression_configs = [None, DenseSparsityConfig(), BitmaskConfig()]  
compression_flags = [True, False]
```

Sources: [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:228-284](), [src/sparseml/transformers/compression/sparsity_config.py:30-141]()

## Development Environment Requirements

### Hardware Requirements

Different test components have specific hardware requirements:

- **CPU-only tests**: `ubuntu-22.04` runners for base, deepsparse, onnx, and export tests
- **GPU tests**: `k8s-eng-gpu-64G-v100-32G` runners for pytorch and transformers tests
- **Python versions**: Primary testing on Python 3.11, compatibility testing on Python 3.9

### External Dependencies

The system integrates with several external repositories and services:

- **SparseZoo**: Model repository integration with branch-aware checkouts
- **Compressed-Tensors**: Compression library with coordinated releases  
- **ClearML**: Experiment tracking for GPU-based tests
- **Kubernetes**: GPU test execution on internal infrastructure

Sources: [.github/workflows/test-check.yaml:143-180](), [.github/workflows/integrations-check.yaml:52-77]()

---

# Page: CI/CD and Quality Assurance

# CI/CD and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Integrations-post-merge-check.yaml](.github/workflows/Integrations-post-merge-check.yaml)
- [.github/workflows/build-container.yml](.github/workflows/build-container.yml)
- [.github/workflows/build-wheel-and-container.yml](.github/workflows/build-wheel-and-container.yml)
- [.github/workflows/build-wheel.yml](.github/workflows/build-wheel.yml)
- [.github/workflows/integrations-check.yaml](.github/workflows/integrations-check.yaml)
- [.github/workflows/test-check.yaml](.github/workflows/test-check.yaml)
- [.github/workflows/test-nightly.yml](.github/workflows/test-nightly.yml)
- [.github/workflows/test-wheel-and-publish.yml](.github/workflows/test-wheel-and-publish.yml)
- [docker/containers/docker_dev/Dockerfile](docker/containers/docker_dev/Dockerfile)
- [docker/containers/docker_nightly/Dockerfile](docker/containers/docker_nightly/Dockerfile)
- [docker/containers/docker_release/Dockerfile](docker/containers/docker_release/Dockerfile)
- [src/sparseml/keras/utils/exporter.py](src/sparseml/keras/utils/exporter.py)
- [src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py](src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py)
- [src/sparseml/transformers/compression/helpers.py](src/sparseml/transformers/compression/helpers.py)
- [src/sparseml/transformers/compression/sparsity_config.py](src/sparseml/transformers/compression/sparsity_config.py)
- [src/sparseml/transformers/sparsification/compressed_tensors_utils.py](src/sparseml/transformers/sparsification/compressed_tensors_utils.py)
- [src/sparseml/transformers/sparsification/sparse_model.py](src/sparseml/transformers/sparsification/sparse_model.py)
- [src/sparseml/version.py](src/sparseml/version.py)
- [tests/sparseml/transformers/compression/recipes/new_quant_simple.yaml](tests/sparseml/transformers/compression/recipes/new_quant_simple.yaml)
- [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py](tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py)
- [utils/artifacts.py](utils/artifacts.py)

</details>



This document covers SparseML's continuous integration, continuous deployment, and quality assurance infrastructure. It details the automated testing pipelines, build processes, packaging workflows, and quality control mechanisms that ensure code reliability and facilitate deployment.

For information about the integration testing framework specifically, see [Integration Testing Framework](#8.2). For details about the build system and packaging processes, see [Build System and Packaging](#8.3).

## Overview

SparseML employs a comprehensive CI/CD pipeline built on GitHub Actions that provides multi-layered quality assurance through automated testing, building, and deployment processes. The pipeline supports different testing cadences, selective test execution based on code changes, and automated packaging for multiple distribution channels.

## CI/CD Pipeline Architecture

```mermaid
flowchart TD
    A[Pull Request] --> B["test-setup job"]
    C[Push to main/release] --> B
    
    B --> D["Change Detection"]
    D --> E["base-tests"]
    D --> F["pytorch-tests"]
    D --> G["transformers-tests"]
    D --> H["onnx-tests"]
    D --> I["deepsparse-tests"]
    D --> J["export-tests"]
    
    E --> K["Quality Gates"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["build-wheel-and-push"]
    L --> M["test-wheel-and-publish"]
    M --> N["build-container-and-push"]
    
    O[Scheduled Nightly] --> P["test-nightly"]
    P --> L
    
    Q[Post-merge] --> R["integrations-tests"]
```

**Main CI/CD Pipeline Flow**

Sources: [.github/workflows/test-check.yaml:1-316](), [.github/workflows/build-wheel-and-container.yml:1-78]()

## Test Automation System

The testing system uses intelligent change detection to run only relevant test suites based on code modifications, optimizing CI/CD execution time while maintaining comprehensive coverage.

### Test Suite Architecture

```mermaid
graph TB
    subgraph "Test Suite Organization"
        A["test-setup"] --> B["Change Detection Logic"]
        B --> C["base-tests (Ubuntu)"]
        B --> D["pytorch-tests (GPU)"]
        B --> E["transformers-tests (GPU)"]
        B --> F["onnx-tests (Ubuntu)"]
        B --> G["deepsparse-tests (Ubuntu)"]
        B --> H["export-tests (Ubuntu)"]
    end
    
    subgraph "Test Environments"
        I["ubuntu-22.04"]
        J["k8s-eng-gpu-64G-v100-32G"]
        K["Python 3.11"]
        L["Python 3.9 (Compatibility)"]
    end
    
    C --> I
    F --> I
    G --> I
    H --> I
    
    D --> J
    E --> J
    
    D --> K
    D --> L
    E --> K
```

**Test Suite Architecture and Environments**

### Change Detection Logic

The system implements sophisticated change detection to trigger only necessary test suites:

| Test Suite | Trigger Conditions |
|------------|-------------------|
| `base-tests` | Changes to `[src\|tests]/sparseml`, `setup.py`, or `.github` |
| `pytorch-tests` | Changes to `[src\|tests]/sparseml/modifiers`, `pytorch`, `setup.py`, or `.github` |
| `transformers-tests` | Changes to `[src\|tests]/sparseml/transformers`, `setup.py`, or `.github` |
| `onnx-tests` | Changes to `[src\|tests]/sparseml/onnx`, `setup.py`, or `.github` |
| `deepsparse-tests` | Changes to `[src\|tests]/sparseml/deepsparse`, `setup.py`, or `.github` |
| `export-tests` | Changes to `[src\|tests]/sparseml/export`, `setup.py`, or `.github` |

Sources: [.github/workflows/test-check.yaml:34-69]()

### Test Execution Configuration

```mermaid
graph LR
    subgraph "Test Configuration"
        A["SPARSEZOO_TEST_MODE: true"]
        B["CLEARML Integration"]
        C["Dependency Installation"]
        D["Framework-Specific Testing"]
    end
    
    subgraph "Dependencies"
        E["sparsezoo/"]
        F["compressed-tensors/"]
        G[".[dev,onnxruntime]"]
        H[".[dev,torchvision,onnxruntime,transformers]"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
```

**Test Configuration and Dependencies**

Sources: [.github/workflows/test-check.yaml:72-314]()

## Build and Packaging Workflows

### Build Pipeline Architecture

```mermaid
flowchart TD
    A["build-wheel-and-container"] --> B["set-outputs"]
    A --> C["test-nightly"]
    
    B --> D["DEV/RELEASE Detection"]
    D --> E["build-wheel-and-push"]
    E --> F["test-wheel-and-publish"]
    F --> G["build-container-and-push"]
    
    H["AWS S3 Integration"] --> E
    I["Docker Registry"] --> G
    
    J["Version Management"] --> K["src/sparseml/version.py"]
    K --> L["_generate_version()"]
```

**Build and Deployment Pipeline**

### Version Management System

The version management system supports multiple build types:

```python
# From src/sparseml/version.py
version_base = "1.8.0"
is_release = False
is_dev = False
dev_number = None

def _generate_version(is_release, is_dev, version_base, dev_number):
    if is_release:
        return version_base
    elif is_dev:
        return f"{version_base}.dev{dev_number}"
    else:
        return f"{version_base}.{date.today().strftime('%Y%m%d')}"
```

| Build Type | Version Format | Trigger |
|------------|---------------|---------|
| Release | `1.8.0` | `is_release = True` |
| Development | `1.8.0.dev{number}` | `is_dev = True` |
| Nightly | `1.8.0.{YYYYMMDD}` | Default |

Sources: [src/sparseml/version.py:19-39](), [.github/workflows/build-wheel-and-container.yml:21-24]()

## Docker Container Management

### Container Build Strategy

```mermaid
graph TB
    subgraph "Container Types"
        A["docker_dev"] --> B["Development Builds"]
        C["docker_nightly"] --> D["Nightly Builds"]
        E["docker_release"] --> F["Release Builds"]
    end
    
    subgraph "Base Configuration"
        G["ghcr.io/neuralmagic/cuda-python3.10"]
        H["TORCH_VERSION=2.1.2"]
        I["TORCHVISION_VERSION=0.16.2"]
        J["CUDA=121"]
    end
    
    B --> K["Branch-based Installation"]
    D --> L["PyPI Nightly Installation"]
    F --> M["PyPI Release Installation"]
    
    G --> A
    G --> C
    G --> E
```

**Docker Container Build Strategy**

### Container Configurations

| Container Type | Installation Method | Package Extras |
|----------------|-------------------|----------------|
| Development | `git clone` + `pip install -e` | `[dev]` |
| Nightly | `sparseml-nightly` from PyPI | `[onnxruntime,torchvision,transformers,yolov5,ultralytics]` |
| Release | `sparseml` from PyPI | `[onnxruntime,torchvision,transformers,yolov5,ultralytics]` |

Sources: [docker/containers/docker_dev/Dockerfile:1-25](), [docker/containers/docker_nightly/Dockerfile:1-21](), [docker/containers/docker_release/Dockerfile:1-24]()

## Quality Assurance Processes

### Integration Testing Framework

```mermaid
graph TB
    subgraph "Integration Test Types"
        A["Pre-commit Tests"] --> B["integrations-check.yaml"]
        C["Post-merge Tests"] --> D["Integrations-post-merge-check.yaml"]
        E["Nightly Tests"] --> F["test-nightly.yml"]
    end
    
    subgraph "Test Targets"
        G["transformers"]
        H["yolov5"]
        I["image_classification"]
    end
    
    subgraph "Test Cadences"
        J["SPARSEML_TEST_CADENCE: pre-commit"]
        K["SPARSEML_TEST_CADENCE: commit"]
        L["CADENCE: nightly"]
    end
    
    B --> G
    B --> H
    B --> I
    D --> G
    D --> H
    D --> I
    F --> L
```

**Integration Testing Framework**

### Test Validation Pipeline

The quality assurance process includes multiple validation layers:

1. **Unit Tests**: Framework-specific test suites with selective execution
2. **Integration Tests**: End-to-end workflow validation with real models
3. **Wheel Testing**: Validation of built packages before publication
4. **Container Testing**: Health checks for Docker containers
5. **Compatibility Testing**: Multiple Python version support validation

Sources: [.github/workflows/integrations-check.yaml:1-78](), [.github/workflows/Integrations-post-merge-check.yaml:1-56](), [.github/workflows/test-nightly.yml:1-36]()

## Quality Gates and Validation

### Validation Checkpoints

```mermaid
flowchart LR
    A["Code Changes"] --> B["Lint & Format"]
    B --> C["Unit Tests"]
    C --> D["Integration Tests"]
    D --> E["Build Validation"]
    E --> F["Package Testing"]
    F --> G["Container Health Checks"]
    G --> H["Deployment"]
    
    I["Quality Gates"] --> C
    I --> D
    I --> E
    I --> F
```

**Quality Validation Pipeline**

### Test Environment Configuration

The CI/CD system maintains consistent test environments through:

- **Dependency Management**: Automated installation of `sparsezoo` and `compressed-tensors` dependencies
- **Environment Variables**: Standardized configuration through `SPARSEZOO_TEST_MODE`, `CLEARML` integration
- **GPU Resources**: Dedicated GPU runners for computationally intensive tests
- **Compatibility Matrix**: Multi-Python version testing (3.9, 3.11)

### Error Handling and Recovery

The system implements robust error handling:

- **Conditional Execution**: Tests run only when relevant code changes are detected
- **Failure Isolation**: Individual test suite failures don't block unrelated pipelines
- **Resource Management**: Automatic cleanup and resource deallocation
- **Retry Logic**: Built-in retry mechanisms for transient failures

Sources: [.github/workflows/test-check.yaml:70-316](), [.github/workflows/test-wheel-and-publish.yml:49-61]()

## Deployment and Distribution

### Multi-Channel Distribution

```mermaid
graph TB
    subgraph "Distribution Channels"
        A["PyPI Release"] --> B["sparseml"]
        C["PyPI Nightly"] --> D["sparseml-nightly"]
        E["Docker Registry"] --> F["ghcr.io/neuralmagic/*"]
        G["S3 Artifacts"] --> H["nm-actions-test bucket"]
    end
    
    subgraph "Publication Process"
        I["test-wheel-and-publish"] --> A
        I --> C
        J["build-container-and-push"] --> E
        K["build-wheel-and-push"] --> G
    end
```

**Distribution Architecture**

The deployment system supports multiple distribution channels with automated publication workflows that ensure quality through comprehensive testing before release.

Sources: [.github/workflows/test-wheel-and-publish.yml:72-78](), [.github/workflows/build-container.yml:58-64](), [.github/workflows/build-wheel.yml:62-67]()

---

# Page: Integration Testing Framework

# Integration Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/pytorch/utils/helpers.py](src/sparseml/pytorch/utils/helpers.py)
- [src/sparseml/sparsification/oracle.py](src/sparseml/sparsification/oracle.py)
- [tests/integrations/README.md](tests/integrations/README.md)
- [tests/integrations/base_tester.py](tests/integrations/base_tester.py)
- [tests/integrations/image_classification/test_image_classification.py](tests/integrations/image_classification/test_image_classification.py)
- [tests/integrations/transformers/test_transformers.py](tests/integrations/transformers/test_transformers.py)
- [tests/integrations/yolov5/test_yolov5.py](tests/integrations/yolov5/test_yolov5.py)
- [tests/sparseml/onnx/optim/test_sensitivity_ks.py](tests/sparseml/onnx/optim/test_sensitivity_ks.py)
- [tests/sparseml/onnx/sparsification/test_analyzer.py](tests/sparseml/onnx/sparsification/test_analyzer.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_mfac_inverse.py](tests/sparseml/pytorch/sparsification/pruning/test_mfac_inverse.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_obs.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_obs.py)
- [tests/sparseml/pytorch/utils/test_helpers.py](tests/sparseml/pytorch/utils/test_helpers.py)
- [tests/sparseml/sparsification/test_oracle.py](tests/sparseml/sparsification/test_oracle.py)

</details>



## Purpose and Scope

The Integration Testing Framework provides comprehensive end-to-end testing capabilities for SparseML's framework integrations including Transformers, Image Classification, and YOLOv5. This system validates complete workflows from model training through ONNX export to deployment across different ML frameworks.

The framework tests the actual CLI commands and verifies model outputs, metrics, and deployment compatibility. For information about unit testing individual components, see [CI/CD and Quality Assurance](#8.1).

## Architecture Overview

The Integration Testing Framework follows a stage-based testing approach where each integration workflow consists of up to three stages: `train`, `export`, and `deploy`. The framework is built around two primary base classes that provide the testing infrastructure.

```mermaid
graph TB
    subgraph "Framework Core"
        BaseIntegrationManager["BaseIntegrationManager"]
        BaseIntegrationTester["BaseIntegrationTester"]
        Config["Config"]
    end
    
    subgraph "Integration Implementations"
        TransformersManager["TransformersManager"]
        ImageClassificationManager["ImageClassificationManager"] 
        Yolov5Manager["Yolov5Manager"]
        
        TestTransformers["TestTransformers"]
        TestImageClassification["TestImageClassification"]
        TestYolov5["TestYolov5"]
    end
    
    subgraph "Configuration System"
        YAMLConfigs["YAML Config Files"]
        PydanticArgs["Pydantic Arg Classes"]
        CommandStubs["CLI Command Stubs"]
    end
    
    BaseIntegrationManager --> TransformersManager
    BaseIntegrationManager --> ImageClassificationManager
    BaseIntegrationManager --> Yolov5Manager
    
    BaseIntegrationTester --> TestTransformers
    BaseIntegrationTester --> TestImageClassification
    BaseIntegrationTester --> TestYolov5
    
    Config --> PydanticArgs
    YAMLConfigs --> Config
    CommandStubs --> Config
    
    TransformersManager --> Config
    ImageClassificationManager --> Config
    Yolov5Manager --> Config
```

**Integration Testing Framework Architecture**

Sources: [tests/integrations/base_tester.py:43-330](), [tests/integrations/transformers/test_transformers.py:60-148](), [tests/integrations/image_classification/test_image_classification.py:49-111]()

## Core Components

### BaseIntegrationManager

The `BaseIntegrationManager` class coordinates test execution across all stages. Each integration implements a subclass that defines:

| Component | Purpose | Example |
|-----------|---------|---------|
| `command_stubs` | Maps stage names to CLI commands | `"train": "sparseml.transformers.train.{task}"` |
| `config_classes` | Maps stages to pydantic argument classes | `"export": TransformersExportArgs` |
| `capture_pre_run_state()` | Saves pre-execution state for validation | File counts, temporary directories |
| `teardown()` | Cleanup after test completion | Remove temporary files |

```mermaid
flowchart LR
    YAMLConfig["YAML Config File"] --> Manager["IntegrationManager"]
    Manager --> CommandGeneration["Generate CLI Commands"]
    CommandGeneration --> StageExecution["Execute Stages Sequentially"]
    StageExecution --> StateCapture["Capture Stage Information"]
    StateCapture --> NextStage["Next Stage or Complete"]
    NextStage --> Teardown["Cleanup Resources"]
    
    subgraph "Stage Types"
        Train["train"]
        Export["export"] 
        Deploy["deploy"]
    end
    
    StageExecution --> Train
    StageExecution --> Export
    StageExecution --> Deploy
```

**Test Execution Flow**

Sources: [tests/integrations/base_tester.py:87-130](), [tests/integrations/base_tester.py:154-176]()

### BaseIntegrationTester

The `BaseIntegrationTester` class defines the test interface that all integrations must implement. Tests follow the naming convention `test_{stage}_{description}` and use the `@skip_inactive_stage` decorator.

Required test methods:
- `test_train_complete()` - Validates model file creation and loading
- `test_train_metrics()` - Checks training metrics against expected values  
- `test_export_onnx_graph()` - Verifies ONNX model validity
- `test_export_target_model()` - Compares against target models
- `test_deploy_model_compile()` - Tests DeepSparse pipeline creation

```mermaid
graph TD
    Decorator["@skip_inactive_stage"] --> TestMethod["test_{stage}_{name}"]
    TestMethod --> StageCheck["Check if stage is active"]
    StageCheck -->|Active| ExecuteTest["Execute Test Logic"]
    StageCheck -->|Inactive| SkipTest["pytest.skip()"]
    
    subgraph "Test Categories"
        TrainTests["Train Tests"]
        ExportTests["Export Tests"] 
        DeployTests["Deploy Tests"]
    end
    
    ExecuteTest --> TrainTests
    ExecuteTest --> ExportTests
    ExecuteTest --> DeployTests
    
    TrainTests --> ModelValidation["Model File Validation"]
    TrainTests --> MetricValidation["Metric Range Validation"]
    
    ExportTests --> ONNXValidation["ONNX Graph Validation"]
    ExportTests --> TargetComparison["Target Model Comparison"]
    
    DeployTests --> PipelineCreation["DeepSparse Pipeline"]
```

**Test Validation Pipeline**

Sources: [tests/integrations/base_tester.py:216-248](), [tests/integrations/base_tester.py:285-329]()

## Integration-Specific Implementations

### Transformers Integration

The Transformers integration supports multiple NLP tasks through dynamic command stub generation:

```python
command_stubs = {
    "train": "sparseml.transformers.train.{task}",
    "export": "sparseml.transformers.export_onnx", 
    "deploy": None,
}
```

Task-specific configurations are resolved at runtime based on the YAML config:

| Task | Config Class | Command |
|------|-------------|---------|
| `text_classification` | `TextClassificationArgs` | `sparseml.transformers.train.text_classification` |
| `question_answering` | `QuestionAnsweringArgs` | `sparseml.transformers.train.question_answering` |
| `token_classification` | `TokenClassificationArgs` | `sparseml.transformers.train.token_classification` |

Sources: [tests/integrations/transformers/test_transformers.py:60-141]()

### Image Classification Integration

The Image Classification integration follows a straightforward three-stage pattern with checkpoint management:

```python
expected_checkpoint_path = os.path.join(
    train_args.save_dir,
    train_args.model_tag,
    "training", 
    "model-one-shot.pth" if train_args.one_shot else "model.pth",
)
```

Sources: [tests/integrations/image_classification/test_image_classification.py:74-90]()

### YOLOv5 Integration  

The YOLOv5 integration uses the Ultralytics framework with special handling for weight file paths and metric parsing:

```python
expected_checkpoint_path = os.path.join(
    train_args.project,
    "exp",
    "weights", 
    "last.pt",
)
```

Sources: [tests/integrations/yolov5/test_yolov5.py:76-81]()

## Configuration System

### YAML Configuration Structure

Test scenarios are defined in YAML files with the following structure:

```yaml
cadence: "commit"  # commit|nightly|weekly
abridged: true     # Shortened runs for faster testing
train:
  command_args:
    model: "bert-base-uncased"
    recipe: "recipe.yaml" 
    epochs: 1
  test_args:
    target_name: "f1"
    target_mean: 0.85
    target_std: 0.05
export:
  command_args:
    model_path: "path/to/model"
    task: "text-classification"
  test_args:
    target_model: "zoo:nlp/..."
```

The configuration system maps YAML fields to pydantic classes that validate CLI arguments and generate subprocess commands.

Sources: [tests/integrations/README.md:21-76](), [tests/integrations/base_tester.py:104-111]()

### Argument Classes

Each integration defines pydantic classes for argument validation:

```mermaid
graph LR
    YAMLConfig["YAML Config"] --> Config["Config Class"]
    Config --> PydanticValidation["Pydantic Argument Classes"]
    PydanticValidation --> CLIGeneration["CLI Command Generation"]
    
    subgraph "Transformers Args"
        MaskedLanguageModellingArgs
        QuestionAnsweringArgs  
        TextClassificationArgs
        TransformersExportArgs
    end
    
    subgraph "Image Classification Args"
        ImageClassificationTrainArgs
        ImageClassificationExportArgs
        ImageClassificationDeployArgs
    end
    
    subgraph "YOLOv5 Args"
        Yolov5TrainArgs
        Yolov5ExportArgs
        Yolov5DeployArgs
    end
    
    PydanticValidation --> MaskedLanguageModellingArgs
    PydanticValidation --> ImageClassificationTrainArgs  
    PydanticValidation --> Yolov5TrainArgs
```

**Configuration Class Hierarchy**

Sources: [tests/integrations/transformers/test_transformers.py:66-76](), [tests/integrations/image_classification/test_image_classification.py:56-60]()

## Validation and Testing Patterns

### Metric Validation

Training metrics are validated against expected ranges using target means and standard deviations:

```python
metric = eval_results[train_test_args["target_name"]]
target_mean = train_test_args["target_mean"] 
target_std = train_test_args["target_std"]
assert (target_mean - target_std) <= metric <= (target_mean + target_std)
```

Sources: [tests/integrations/transformers/test_transformers.py:200-203]()

### Model Comparison

Export tests compare generated models against target models using operation counts and output similarity:

```python
model_op_counts_test(export_model_path, target_model_path)
model_inputs_outputs_test(export_model_path, target_model_path, input_generator)
```

Sources: [tests/integrations/transformers/test_transformers.py:221-235]()

### Deployment Validation

Deploy tests verify that exported models can be loaded into DeepSparse pipelines:

```python
pipeline = Pipeline.create(
    task=args.run_args.task,
    model_path=os.path.dirname(onnx_model_path),
)
```

Sources: [tests/integrations/transformers/test_transformers.py:241-244]()

The framework ensures comprehensive coverage of the SparseML workflow from training through deployment, validating both functional correctness and performance characteristics across all supported integrations.

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-container.yml](.github/workflows/build-container.yml)
- [.github/workflows/build-wheel-and-container.yml](.github/workflows/build-wheel-and-container.yml)
- [.github/workflows/build-wheel.yml](.github/workflows/build-wheel.yml)
- [.github/workflows/test-nightly.yml](.github/workflows/test-nightly.yml)
- [.github/workflows/test-wheel-and-publish.yml](.github/workflows/test-wheel-and-publish.yml)
- [Makefile](Makefile)
- [docker/containers/docker_dev/Dockerfile](docker/containers/docker_dev/Dockerfile)
- [docker/containers/docker_nightly/Dockerfile](docker/containers/docker_nightly/Dockerfile)
- [docker/containers/docker_release/Dockerfile](docker/containers/docker_release/Dockerfile)
- [examples/llama7b_quantize_sparse_cnn.py](examples/llama7b_quantize_sparse_cnn.py)
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml](examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml)
- [examples/llama7b_sparse_quantized/README.md](examples/llama7b_sparse_quantized/README.md)
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py](examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py)
- [examples/llama7b_w4a16_quantization.ipynb](examples/llama7b_w4a16_quantization.ipynb)
- [examples/llama7b_w4a16_quantization.py](examples/llama7b_w4a16_quantization.py)
- [examples/llama7b_w8a8_quantization.py](examples/llama7b_w8a8_quantization.py)
- [src/sparseml/keras/utils/exporter.py](src/sparseml/keras/utils/exporter.py)
- [src/sparseml/transformers/compression/quantization_format.py](src/sparseml/transformers/compression/quantization_format.py)
- [src/sparseml/version.py](src/sparseml/version.py)
- [utils/artifacts.py](utils/artifacts.py)

</details>



This document covers SparseML's build system, versioning strategy, packaging process, and distribution mechanisms. It details the automated workflows for creating Python wheels, Docker containers, and managing releases across different deployment targets.

For information about CI/CD workflows and quality assurance, see [CI/CD and Quality Assurance](#8.1). For details on integration testing that validates built packages, see [Integration Testing Framework](#8.2).

## Version Management System

SparseML uses a dynamic versioning system that generates version strings based on release flags and timestamps. The version management is centralized in the `version.py` module.

### Version Generation Logic

```mermaid
flowchart TD
    A["_generate_version()"] --> B{"is_release?"}
    B -->|True| C["version_base"]
    B -->|False| D{"is_dev?"}
    D -->|True| E["version_base.dev{dev_number}"]
    D -->|False| F["version_base.{YYYYMMDD}"]
    
    G["version.py"] --> H["version_base = '1.8.0'"]
    G --> I["is_release = False"]
    G --> J["is_dev = False"]
    G --> K["dev_number = None"]
    
    H --> A
    I --> A
    J --> A
    K --> A
```

**Version String Generation**

The version system supports three modes:
- **Release versions**: Returns `version_base` directly (e.g., "1.8.0")
- **Development versions**: Appends `.dev{number}` (e.g., "1.8.0.dev123")  
- **Nightly versions**: Appends current date (e.g., "1.8.0.20240115")

The `__version__` variable is computed at import time using [src/sparseml/version.py:52](), and version components are parsed for use throughout the codebase [src/sparseml/version.py:55-58]().

Sources: [src/sparseml/version.py:19-59]()

## Build Process and Makefile

The build system uses a comprehensive Makefile that orchestrates quality checks, testing, documentation, and package creation.

### Build Targets and Quality Control

```mermaid
flowchart LR
    A["make quality"] --> B["utils/copyright.py"]
    A --> C["black --check"]
    A --> D["isort --check-only"]
    A --> E["flake8"]
    
    F["make style"] --> G["utils/copyright.py style"]
    F --> H["black formatting"]
    F --> I["isort sorting"]
    
    J["make build"] --> K["python3 setup.py sdist bdist_wheel"]
    
    L["make test"] --> M["pytest tests"]
    L --> N["SPARSEZOO_TEST_MODE=true"]
    
    O["make testinteg"] --> P["pytest tests/integrations"]
```

**Quality Assurance Pipeline**

The quality target performs comprehensive code validation:
- Copyright header verification using `utils/copyright.py`
- Code formatting validation with `black` and `isort`
- Linting with `flake8` across all source directories

The build system defines check directories and glob patterns [Makefile:4-8]() that cover the entire codebase: `integrations`, `src`, `tests`, `utils`, `status`, `examples`, and `setup.py`.

**Conditional Testing**

The Makefile implements a sophisticated target-based testing system using `TARGETS` variable [Makefile:12]() that allows selective test execution by framework:

| Target | Ignored Test Directories |
|--------|-------------------------|
| `deepsparse` | `tests/sparseml/deepsparse` |
| `transformers` | `tests/sparseml/transformers` |
| `pytorch` | `tests/sparseml/pytorch` |
| `keras` | `tests/sparseml/keras` |
| `onnx` | `tests/sparseml/onnx` |

Sources: [Makefile:1-105]()

## CI/CD Build Pipeline

SparseML uses GitHub Actions for automated building and distribution of both Python wheels and Docker containers.

### Multi-Stage Build Workflow

```mermaid
flowchart TD
    A["build-wheel-and-container.yml"] --> B["set-outputs"]
    B --> C{"Build Type?"}
    
    C -->|Nightly| D["test-nightly"]
    C -->|Dev/Release| E["Skip Nightly"]
    
    D --> F["build-wheel-and-push"]
    E --> F
    
    F --> G["neuralmagic/nm-actions/actions/pypi_build"]
    F --> H["neuralmagic/nm-actions/actions/s3_push"]
    
    G --> I["test-wheel-and-publish"]
    H --> I
    
    I --> J["wheel validation tests"]
    I --> K{"Publish?"}
    
    K -->|Nightly| L["PyPI publish"]
    K -->|Dev/Release| M["Skip publish"]
    
    I --> N["build-container-and-push"]
    N --> O["Docker build and push"]
```

**Build Configuration Matrix**

The pipeline supports multiple build types controlled by environment variables [.github/workflows/build-wheel-and-container.yml:21-24]():

| Variable | Condition | Purpose |
|----------|-----------|---------|
| `RELEASE` | Always `false` | Controls release builds |
| `DEV` | PR to main branch | Controls development builds |
| Default | Neither dev nor release | Creates nightly builds |

**Wheel Building Process**

The wheel building process uses custom GitHub Actions [.github/workflows/build-wheel.yml:56-60]():
- `neuralmagic/nm-actions/actions/pypi_build` for wheel creation
- `neuralmagic/nm-actions/actions/s3_push` for artifact storage
- AWS S3 integration for wheel distribution

Sources: [.github/workflows/build-wheel-and-container.yml:1-78](), [.github/workflows/build-wheel.yml:1-67]()

## Docker Container System

SparseML provides three container variants optimized for different use cases: development, nightly, and release builds.

### Container Build Architecture

```mermaid
flowchart TD
    subgraph "Base Images"
        A["ghcr.io/neuralmagic/cuda-python3.10"]
    end
    
    subgraph "Container Variants"
        B["docker_dev/Dockerfile"]
        C["docker_nightly/Dockerfile"]
        D["docker_release/Dockerfile"]
    end
    
    subgraph "Build Arguments"
        E["TORCH_VERSION=2.1.2"]
        F["TORCHVISION_VERSION=0.16.2"]
        G["CUDA=121"]
        H["BRANCH (dev only)"]
        I["VERSION (release only)"]
    end
    
    A --> B
    A --> C
    A --> D
    
    E --> B
    E --> C
    E --> D
    
    F --> B
    F --> C
    F --> D
    
    G --> B
    G --> C
    G --> D
    
    H --> B
    I --> D
    
    subgraph "Installation Methods"
        J["Git clone + pip install -e"]
        K["pip install sparseml-nightly"]
        L["pip install sparseml==VERSION"]
    end
    
    B --> J
    C --> K
    D --> L
```

**Container Specifications**

Each container variant follows a specific installation pattern:

**Development Container** [docker/containers/docker_dev/Dockerfile]():
- Clones source from specified branch using `BRANCH` argument
- Installs in editable mode with `pip install -e "./sparseml[dev]"`
- Includes development dependencies for local testing

**Nightly Container** [docker/containers/docker_nightly/Dockerfile]():
- Installs from PyPI nightly builds
- Uses `sparseml-nightly[onnxruntime,torchvision,transformers,yolov5,ultralytics]`
- Optimized for automated testing and CI/CD

**Release Container** [docker/containers/docker_release/Dockerfile]():
- Installs specific version using `VERSION` argument
- Uses `sparseml[onnxruntime,torchvision,transformers,yolov5,ultralytics]==$VERSION`
- Production-ready deployment target

All containers include health checks that verify SparseML import [docker/containers/docker_dev/Dockerfile:23]().

Sources: [docker/containers/docker_dev/Dockerfile:1-25](), [docker/containers/docker_nightly/Dockerfile:1-21](), [docker/containers/docker_release/Dockerfile:1-24]()

## Distribution and Publishing

The distribution system handles multiple publication channels and package formats to support diverse deployment scenarios.

### Publication Workflow

```mermaid
flowchart LR
    subgraph "Build Artifacts"
        A["Python Wheels"]
        B["Docker Containers"]
        C["Source Distribution"]
    end
    
    subgraph "Storage Systems"
        D["AWS S3 Bucket"]
        E["GitHub Container Registry"]
        F["PyPI Repository"]
    end
    
    subgraph "Distribution Channels"
        G["pip install sparseml"]
        H["pip install sparseml-nightly"]
        I["docker pull ghcr.io/neuralmagic/sparseml-*"]
    end
    
    A --> D
    A --> F
    B --> E
    C --> F
    
    F --> G
    F --> H
    E --> I
    
    D -.-> J["Internal Testing"]
```

**Wheel Distribution Strategy**

The wheel publishing process [.github/workflows/test-wheel-and-publish.yml:72-78]() follows a validation-first approach:
1. Wheels are built and stored in S3 for validation
2. Comprehensive testing is performed on the built wheel
3. Only validated wheels are published to PyPI

**Container Registry Management**

Docker containers are published to GitHub Container Registry with semantic tagging:
- Development builds: `ghcr.io/neuralmagic/sparseml-dev:{PR_NUMBER}`
- Nightly builds: `ghcr.io/neuralmagic/sparseml-nightly:latest` and `ghcr.io/neuralmagic/sparseml-nightly:{DATE}`
- Release builds: Version-specific tags (when implemented)

The container build process uses Docker Buildx for advanced build capabilities [.github/workflows/build-container.yml:26-31]().

### Package Variants and Dependencies

SparseML provides multiple installation variants to support different use cases:

| Package Variant | Description | Key Dependencies |
|-----------------|-------------|------------------|
| `sparseml[dev]` | Development installation | Testing and linting tools |
| `sparseml[onnxruntime,torch,torchvision,transformers]` | Full ML stack | Core ML frameworks |
| `sparseml-nightly` | Latest development builds | Same as release with nightly version |

The installation variants are validated in CI using the wheel testing workflow [.github/workflows/test-wheel-and-publish.yml:50-51]().

Sources: [.github/workflows/test-wheel-and-publish.yml:1-78](), [.github/workflows/build-container.yml:1-64]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/optim/manager.py](src/sparseml/keras/optim/manager.py)
- [src/sparseml/optim/helpers.py](src/sparseml/optim/helpers.py)
- [src/sparseml/optim/manager.py](src/sparseml/optim/manager.py)
- [src/sparseml/optim/modifier.py](src/sparseml/optim/modifier.py)
- [src/sparseml/pytorch/optim/manager.py](src/sparseml/pytorch/optim/manager.py)
- [src/sparseml/pytorch/optim/optimizer.py](src/sparseml/pytorch/optim/optimizer.py)
- [src/sparseml/sparsification/modifier_epoch.py](src/sparseml/sparsification/modifier_epoch.py)
- [src/sparseml/sparsification/modifier_params.py](src/sparseml/sparsification/modifier_params.py)
- [src/sparseml/tensorflow_v1/optim/manager.py](src/sparseml/tensorflow_v1/optim/manager.py)
- [src/sparseml/utils/helpers.py](src/sparseml/utils/helpers.py)
- [tests/sparseml/optim/test_helpers.py](tests/sparseml/optim/test_helpers.py)
- [tests/sparseml/optim/test_manager.py](tests/sparseml/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_manager.py](tests/sparseml/pytorch/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_modifier_optimizer.py](tests/sparseml/pytorch/optim/test_modifier_optimizer.py)
- [tests/sparseml/pytorch/optim/test_optimizer.py](tests/sparseml/pytorch/optim/test_optimizer.py)
- [tests/sparseml/utils/test_helpers.py](tests/sparseml/utils/test_helpers.py)

</details>



This section covers advanced usage patterns, system extension points, and internal mechanisms of SparseML for users who need to customize, extend, or deeply integrate with the framework. This includes creating custom modifiers, understanding internal utilities, framework integration patterns, and advanced recipe features.

For basic usage of SparseML's built-in modifiers and standard workflows, see [Core Concepts](#3). For framework-specific integration guides, see [Framework Integrations](#5).

## Architecture for Advanced Users

SparseML's architecture is designed with multiple extension points that enable advanced customization. The system follows a layered approach where each layer provides specific extension capabilities.

### Core Extension Points Architecture

```mermaid
graph TB
    subgraph "User Extension Layer"
        CustomMod["CustomModifier"] --> BaseModifier
        CustomManager["CustomManager"] --> BaseManager
        CustomHelper["Custom Utilities"]
    end
    
    subgraph "Framework Integration Layer"
        PyTorchManager["ScheduledModifierManager"] --> BaseManager
        KerasManager["ScheduledModifierManager"] --> BaseManager
        TF1Manager["ScheduledModifierManager"] --> BaseManager
    end
    
    subgraph "Core Abstraction Layer"
        BaseManager["BaseManager"]
        BaseModifier["BaseModifier"]
        BaseScheduled["BaseScheduled"]
        BaseObject["BaseObject"]
    end
    
    subgraph "Recipe Processing Layer"
        RecipeLoader["load_recipe_yaml_str"]
        VariableEval["evaluate_recipe_yaml_str_equations"]
        MetadataHandler["validate_metadata"]
    end
    
    subgraph "Utility Layer"
        Helpers["utils.helpers"]
        OptimHelpers["optim.helpers"]
        SparsificationTypes["SparsificationTypes"]
    end
    
    CustomMod --> BaseScheduled
    PyTorchManager --> BaseModifier
    KerasManager --> BaseModifier
    TF1Manager --> BaseModifier
    
    BaseManager --> RecipeLoader
    BaseModifier --> SparsificationTypes
    RecipeLoader --> VariableEval
    RecipeLoader --> MetadataHandler
    
    BaseManager --> Helpers
    BaseModifier --> OptimHelpers
    
    style CustomMod fill:#f9f
    style CustomManager fill:#f9f
    style CustomHelper fill:#f9f
```

**Sources:** [src/sparseml/optim/modifier.py:270-600](), [src/sparseml/optim/manager.py:39-259](), [src/sparseml/pytorch/optim/manager.py:245-706]()

### Manager Lifecycle and Customization Points

Understanding the manager lifecycle is crucial for advanced usage, particularly when creating custom integrations or modifying framework behavior.

```mermaid
flowchart TD
    Init["__init__"] --> LoadRecipe["from_yaml"]
    LoadRecipe --> ParseVars["parse_recipe_variables"]
    ParseVars --> EvalEqs["evaluate_recipe_yaml_str_equations"]
    EvalEqs --> LoadMods["Modifier.load_list"]
    LoadMods --> ValidateMeta["validate_metadata"]
    ValidateMeta --> SortMods["_sort_modifiers_list"]
    
    SortMods --> Initialize["initialize"]
    Initialize --> InitLoggers["initialize_loggers"]
    InitLoggers --> ApplyStructure["apply_structure"]
    ApplyStructure --> Modify["modify"]
    
    Modify --> CreateWrapper["RecipeManagerStepWrapper"]
    CreateWrapper --> TrainingLoop["Training Loop"]
    
    TrainingLoop --> Update["update"]
    TrainingLoop --> PreStep["optimizer_pre_step"]
    TrainingLoop --> Step["optimizer.step"]
    TrainingLoop --> PostStep["optimizer_post_step"]
    TrainingLoop --> LossUpdate["loss_update"]
    
    Step --> Finalize["finalize"]
    Finalize --> SaveState["state_dict/save"]
    
    subgraph "Customization Points"
        CustomInit["Custom __init__"]
        CustomModify["Custom modify"]
        CustomUpdate["Custom update methods"]
        CustomFinalize["Custom finalize"]
    end
    
    Init -.-> CustomInit
    Modify -.-> CustomModify
    Update -.-> CustomUpdate
    Finalize -.-> CustomFinalize
```

**Sources:** [src/sparseml/pytorch/optim/manager.py:302-706](), [src/sparseml/optim/manager.py:124-681](), [src/sparseml/pytorch/optim/manager.py:49-243]()

## Recipe System Advanced Features

The recipe system provides several advanced capabilities beyond basic modifier configuration, including variable evaluation, staged recipes, and metadata management.

### Recipe Processing Pipeline

| Component | Purpose | Extension Point |
|-----------|---------|-----------------|
| `load_recipe_yaml_str` | Load and parse YAML recipes | Custom loaders for new sources |
| `parse_recipe_variables` | Handle variable substitution | Custom variable parsers |
| `evaluate_recipe_yaml_str_equations` | Evaluate mathematical expressions | Custom evaluation functions |
| `validate_metadata` | Process recipe metadata | Custom metadata validators |
| `check_if_staged_recipe` | Detect staged recipes | Custom staging logic |

**Key Advanced Features:**

1. **Variable Evaluation:** Recipes support `eval()` expressions for dynamic values
2. **Staged Recipes:** Multi-stage training with automatic epoch advancement
3. **Recipe Composition:** Combining multiple recipes using `compose_staged`
4. **Metadata Preservation:** Framework and execution metadata tracking

**Sources:** [src/sparseml/optim/helpers.py:52-683](), [src/sparseml/optim/manager.py:124-259]()

## Framework Integration Architecture

SparseML's framework integration follows a consistent pattern that can be extended to new ML frameworks.

### Framework Adapter Pattern

```mermaid
classDiagram
    class BaseManager {
        +modifiers: List[BaseModifier]
        +metadata: Dict
        +from_yaml() Manager
        +initialize()
        +finalize()
        +iter_modifiers()
    }
    
    class ScheduledModifierManager_PyTorch {
        +modify() RecipeManagerStepWrapper
        +apply() None
        +apply_structure() None
        +update() None
        +optimizer_pre_step() None
        +optimizer_post_step() None
        +loss_update() Tensor
    }
    
    class ScheduledModifierManager_Keras {
        +modify() Tuple[Model, Optimizer, Callbacks]
        +finalize() Model
    }
    
    class ScheduledModifierManager_TF1 {
        +create_ops() Tuple[List, Dict]
        +create_extras() Dict
        +complete_graph() None
    }
    
    class RecipeManagerStepWrapper {
        +step() Any
        +loss_update() Tensor
        +emulated_step() None
    }
    
    BaseManager <|-- ScheduledModifierManager_PyTorch
    BaseManager <|-- ScheduledModifierManager_Keras  
    BaseManager <|-- ScheduledModifierManager_TF1
    ScheduledModifierManager_PyTorch --> RecipeManagerStepWrapper
```

**Integration Requirements for New Frameworks:**

1. **Manager Implementation:** Inherit from `BaseManager` and implement framework-specific lifecycle methods
2. **Modifier Base Classes:** Create framework-specific modifier base classes
3. **Framework Detection:** Add framework detection to registry system
4. **YAML Loading:** Implement framework-specific modifier loading

**Sources:** [src/sparseml/pytorch/optim/manager.py:245-706](), [src/sparseml/keras/optim/manager.py:42-153](), [src/sparseml/tensorflow_v1/optim/manager.py:65-246]()

## Internal Utility Systems

SparseML provides extensive internal utilities that can be leveraged for advanced use cases.

### Utility Categories

| Category | Module | Key Functions |
|----------|--------|---------------|
| **General Helpers** | `utils.helpers` | `flatten_iterable`, `interpolate`, `tensor_export` |
| **Recipe Processing** | `optim.helpers` | `load_recipe_yaml_str`, `update_recipe_variables` |
| **Modifier Properties** | `optim.modifier` | `ModifierProp`, `BaseModifier.comparator` |
| **Type Validation** | `utils.helpers` | `validate_str_iterable`, `convert_to_bool` |
| **File Operations** | `utils.helpers` | `create_dirs`, `clean_path`, `path_file_size` |

**Advanced Utility Examples:**

1. **Tensor Operations:** `tensor_export`, `tensors_export`, `NumpyArrayBatcher` for data handling
2. **Interpolation Functions:** `interpolate`, `interpolate_list_linear` for smooth parameter transitions  
3. **Recipe Manipulation:** `update_recipe_variables`, `parse_recipe_variables` for dynamic recipes
4. **Metadata Management:** `add_framework_metadata`, `validate_metadata` for reproducibility

**Sources:** [src/sparseml/utils/helpers.py:42-977](), [src/sparseml/optim/helpers.py:38-683](), [src/sparseml/optim/modifier.py:32-600]()

## Extension Patterns

### Common Extension Patterns

1. **Custom Modifiers:** Inherit from `BaseModifier` and `BaseScheduled` for new optimization techniques
2. **Custom Managers:** Extend framework managers for specialized training workflows  
3. **Recipe Processors:** Create custom recipe loaders for new configuration formats
4. **Framework Adapters:** Implement manager and modifier classes for new ML frameworks
5. **Utility Extensions:** Add domain-specific helper functions following existing patterns

### Property System

SparseML uses the `ModifierProp` decorator system for controlled property access:

```python
@ModifierProp(serializable=True, restrict_initialized=True)
def my_property(self) -> float:
    return self._my_property

@my_property.setter  
def my_property(self, value: float):
    self._my_property = value
```

This system provides automatic serialization, initialization restrictions, and validation hooks.

**Sources:** [src/sparseml/optim/modifier.py:90-248]()

For detailed guidance on implementing custom modifiers, see [Creating Custom Modifiers](#9.1). For comprehensive coverage of internal utilities and their usage, see [Internal Utilities and Helpers](#9.2).

---

# Page: Creating Custom Modifiers

# Creating Custom Modifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/optim/manager.py](src/sparseml/keras/optim/manager.py)
- [src/sparseml/optim/helpers.py](src/sparseml/optim/helpers.py)
- [src/sparseml/optim/manager.py](src/sparseml/optim/manager.py)
- [src/sparseml/optim/modifier.py](src/sparseml/optim/modifier.py)
- [src/sparseml/pytorch/optim/manager.py](src/sparseml/pytorch/optim/manager.py)
- [src/sparseml/pytorch/optim/optimizer.py](src/sparseml/pytorch/optim/optimizer.py)
- [src/sparseml/sparsification/modifier_epoch.py](src/sparseml/sparsification/modifier_epoch.py)
- [src/sparseml/sparsification/modifier_params.py](src/sparseml/sparsification/modifier_params.py)
- [src/sparseml/tensorflow_v1/optim/manager.py](src/sparseml/tensorflow_v1/optim/manager.py)
- [src/sparseml/utils/helpers.py](src/sparseml/utils/helpers.py)
- [tests/sparseml/optim/test_helpers.py](tests/sparseml/optim/test_helpers.py)
- [tests/sparseml/optim/test_manager.py](tests/sparseml/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_manager.py](tests/sparseml/pytorch/optim/test_manager.py)
- [tests/sparseml/pytorch/optim/test_modifier_optimizer.py](tests/sparseml/pytorch/optim/test_modifier_optimizer.py)
- [tests/sparseml/pytorch/optim/test_optimizer.py](tests/sparseml/pytorch/optim/test_optimizer.py)
- [tests/sparseml/utils/test_helpers.py](tests/sparseml/utils/test_helpers.py)

</details>



This guide explains how to create custom modifiers in SparseML to extend its functionality for specialized sparsification use cases. Custom modifiers allow you to implement novel training techniques while leveraging SparseML's recipe-driven approach and lifecycle management.

For information about using existing modifiers in recipes, see [Modifier System](#3.2).

## Understanding Modifiers in SparseML

Modifiers are the core building blocks in SparseML that alter the training process to achieve sparsification goals like pruning, quantization, and optimization scheduling. They operate at specific points in the training process to modify model weights, gradients, learning rates, or other aspects of training.

```mermaid
flowchart TD
    ModifierBase["BaseModifier"] --> BaseScheduled["BaseScheduled"]
    ModifierBase --> BaseUpdate["BaseUpdate"]
    BaseScheduled --> ScheduledModifier["ScheduledModifier"]
    ScheduledModifier --> Implementations["Implementation Modifiers"]
    Implementations --> PruningM["Pruning Modifiers"]
    Implementations --> QuantM["Quantization Modifiers"]
    Implementations --> OptimM["Optimizer Modifiers"]
    Implementations --> CustomM["Your Custom Modifier"]
    
    Manager["ScheduledModifierManager"] --> |"Manages"| Implementations
    Recipe["YAML Recipe"] --> |"Defines"| Manager
```

Sources: [src/sparseml/optim/modifier.py:270-739](), [src/sparseml/pytorch/optim/manager.py:245-706]()

## Modifier Lifecycle

Understanding the lifecycle of modifiers is crucial before implementing your own. The modifier manager orchestrates the application of modifiers during training through a well-defined sequence of events.

```mermaid
sequenceDiagram
    participant Recipe as "Recipe (YAML)"
    participant Manager as "ScheduledModifierManager"
    participant Modifier as "Your Custom Modifier"
    participant Model as "Model"
    participant Optimizer as "Optimizer"
    
    Recipe->>Manager: Load recipe
    Manager->>Modifier: Create instances
    
    Note over Manager,Modifier: Pre-Training Phase
    Manager->>Modifier: initialize(model, epoch, ...)
    Modifier->>Model: Apply structural changes
    
    Note over Manager,Modifier: Training Phase
    loop For each training step
        Manager->>Modifier: update(model, optimizer, epoch, ...)
        Optimizer->>Manager: pre_step hook
        Manager->>Modifier: optimizer_pre_step(...)
        Optimizer->>Optimizer: step()
        Optimizer->>Manager: post_step hook
        Manager->>Modifier: optimizer_post_step(...)
        Model->>Manager: loss_update(loss, ...)
        Manager->>Modifier: loss_update(loss, ...)
    end
    
    Note over Manager,Modifier: Post-Training Phase
    Manager->>Modifier: finalize(model, ...)
```

Sources: [src/sparseml/pytorch/optim/manager.py:245-706](), [src/sparseml/optim/manager.py:39-681]()

## Creating a Basic Custom Modifier

To create a custom modifier, you'll need to inherit from the appropriate base classes and implement required methods. Let's walk through the steps to create a basic modifier.

### 1. Choose the Base Class

Most custom modifiers should inherit from `ScheduledModifier` or another specialized base class depending on your specific needs.

```python
from sparseml.pytorch.sparsification import ScheduledModifier

class MyCustomModifier(ScheduledModifier):
    # Implementation goes here
```

### 2. Define Properties with ModifierProp

Use `ModifierProp` to define properties that can be set via YAML recipes and properly tracked during serialization.

```python
from sparseml.optim.modifier import ModifierProp

@ModifierProp(serializable=True, restrict_initialized=True)
def threshold(self):
    """
    The threshold value for your modifier
    """
    return self._threshold

@threshold.setter
def threshold(self, value):
    self._threshold = value
```

Sources: [src/sparseml/optim/modifier.py:90-212]()

### 3. Implement Required Methods

At minimum, you need to implement these key methods to create a functional modifier:

#### a. Constructor

```python
def __init__(
    self,
    threshold: float,
    start_epoch: float,
    end_epoch: float,
    params: Union[str, List[str]] = "__ALL__",
    **kwargs
):
    super().__init__(
        start_epoch=start_epoch,
        end_epoch=end_epoch,
        **kwargs
    )
    self._threshold = threshold
    self._params = params
```

#### b. Initialize Method

```python
def initialize(
    self, 
    module: Module, 
    epoch: float = 0, 
    loggers: Union[None, LoggerManager, List[BaseLogger]] = None,
    **kwargs
):
    """
    Initialize the modifier by setting up any required state
    or making structural changes to the model
    """
    super().initialize(module, epoch, loggers, **kwargs)
    # Your modifier initialization logic
    # e.g., setup parameters, initialize masks, etc.
```

#### c. Scheduled Update Method

```python
def scheduled_update(
    self, 
    module: Module, 
    optimizer: Optimizer, 
    epoch: float, 
    steps_per_epoch: int,
):
    """
    Update the modifier state for the current epoch/step when update_ready is True
    """
    super().scheduled_update(module, optimizer, epoch, steps_per_epoch)
    
    # Your modifier update logic
    # This is called when update_ready returns True
```

#### d. Finalize Method

```python
def finalize(
    self, 
    module: Optional[Module] = None,
    reset_loggers: bool = True,
    **kwargs
):
    """
    Finalize modifier changes, clean up state
    """
    super().finalize(module, reset_loggers, **kwargs)
    # Clean up your modifier state
```

Sources: [src/sparseml/pytorch/optim/manager.py:443-562](), [src/sparseml/optim/modifier.py:270-739]()

## Advanced Modifier Development

### Working with Model Parameters

Accessing and modifying model parameters is a common task for custom modifiers. Use the parameter selection utilities to find parameters based on names or regex patterns:

```python
def _get_params(self, module: Module) -> List[Parameter]:
    """
    Get the parameters to modify based on the param names passed in.
    """
    from sparseml.pytorch.utils import get_named_layers_and_params_by_regex
    
    params = []
    for name, param in get_named_layers_and_params_by_regex(
        module, 
        self._params,
        params_strict=False
    ):
        params.append(param)
    
    return params
```

The `validate_str_iterable` function from `sparseml.utils.helpers` can validate parameter name patterns, and special tokens like `__ALL__` and `__ALL_PRUNABLE__` are supported for selecting all parameters.

### Creating Pruning Modifiers

When implementing pruning modifiers, you'll often work with masks to control which weights are pruned. The following components are essential:

1. **Mask Creators** - Define how sparsity masks are created (e.g., unstructured, block, N:M)
2. **Parameter Scorers** - Score parameters to determine which ones to prune
3. **Pruning Mask Management** - Apply and maintain masks during training

```mermaid
flowchart TD
    CustomPruningModifier["Your Custom Pruning Modifier"] --> |"Uses"| ParamMask["ModuleParamPruningMask"]
    ParamMask --> |"Creates"| MaskCreator["PruningMaskCreator"]
    ParamMask --> |"Scores via"| Scorer["PruningParamsScorer"]
    
    MaskCreator --> UnstructuredCreator["UnstructuredPruningMaskCreator"]
    MaskCreator --> GroupedCreator["GroupedPruningMaskCreator"]
    MaskCreator --> BlockCreator["BlockPruningMaskCreator"]
    MaskCreator --> YourCreator["Your Custom Mask Creator"]
    
    Scorer --> MagnitudeScorer["MagnitudePruningParamsScorer"]
    Scorer --> MovementScorer["MovementPruningParamsScorer"]
    Scorer --> YourScorer["Your Custom Scorer"]
```

Sources: [src/sparseml/utils/helpers.py:127-149](), [src/sparseml/pytorch/utils/module.py]()

### Implementing Hooks for Optimizer Integration

To integrate with the optimizer and affect the training process, you may need to implement hooks that run before or after optimizer steps:

```python
def optimizer_pre_step(
    self, 
    module: Module, 
    optimizer: Optimizer, 
    epoch: float, 
    steps_per_epoch: int,
):
    """
    Called before the optimizer step happens (after backward, before step)
    """
    # Your pre-step logic

def optimizer_post_step(
    self, 
    module: Module, 
    optimizer: Optimizer, 
    epoch: float, 
    steps_per_epoch: int,
):
    """
    Called after the optimizer step happens and weights have updated
    """
    # Your post-step logic
```

Sources: [src/sparseml/pytorch/optim/manager.py:633-674]()

### Loss Modification

If your modifier needs to modify the loss function or respond to loss calculations:

```python
def loss_update(
    self, 
    loss: Tensor, 
    module: Module, 
    optimizer: Optimizer, 
    epoch: float, 
    steps_per_epoch: int, 
    **kwargs,
) -> Tensor:
    """
    Optional call that can be made after loss has been calculated
    """
    # Modify loss or track information based on loss
    return loss
```

Sources: [src/sparseml/pytorch/optim/manager.py:595-631]()

## Registering Your Custom Modifier

To make your modifier available in the YAML recipe system, ensure it's properly importable by your application code. SparseML will discover properly implemented modifiers when loading recipes.

### Testing with YAML Recipes

Once implemented, you can test your custom modifier with a YAML recipe:

```yaml
version: 1.1.0

modifiers:
  - !MyCustomModifier
      threshold: 0.5
      start_epoch: 0.0
      end_epoch: 10.0
      params: ["re:.*weight"]
```

## Examples

### Example: Simple Learning Rate Modifier

Here's a conceptual example of a custom modifier that implements a stepped learning rate schedule:

```python
class SteppedLRModifier(ScheduledModifier):
    def __init__(
        self,
        init_lr: float,
        step_size: float,
        gamma: float,
        start_epoch: float,
        end_epoch: float,
        **kwargs
    ):
        super().__init__(start_epoch=start_epoch, end_epoch=end_epoch, **kwargs)
        self._init_lr = init_lr
        self._step_size = step_size
        self._gamma = gamma
    
    @ModifierProp()
    def init_lr(self) -> float:
        return self._init_lr
    
    @init_lr.setter
    def init_lr(self, value: float):
        self._init_lr = value
    
    # Similar properties for step_size and gamma
    
    def scheduled_update(self, module, optimizer, epoch, steps_per_epoch):
        super().scheduled_update(module, optimizer, epoch, steps_per_epoch)
        
        num_steps = int((epoch - self.start_epoch) / self._step_size)
        current_lr = self._init_lr * (self._gamma ** num_steps)
        
        for param_group in optimizer.param_groups:
            param_group['lr'] = current_lr
```

### Example: Custom Pruning Modifier

Here's a simplified example of a custom pruning modifier using threshold-based pruning:

```python
class CustomPruningModifier(ScheduledModifier):
    def __init__(
        self,
        threshold: float,
        start_epoch: float,
        end_epoch: float,
        params: Union[str, List[str]] = "__ALL_PRUNABLE__",
        update_frequency: float = 1.0,
        **kwargs
    ):
        super().__init__(
            start_epoch=start_epoch, 
            end_epoch=end_epoch,
            update_frequency=update_frequency,
            **kwargs
        )
        self._threshold = threshold
        self._params = validate_str_iterable(params, "CustomPruningModifier params")
        self._param_masks = {}
    
    def initialize(self, module, epoch=0, loggers=None, **kwargs):
        super().initialize(module, epoch, loggers, **kwargs)
        # Get parameters to prune based on param names/patterns
        for name, param in self._get_named_params(module):
            # Create masks for parameters
            self._param_masks[name] = torch.ones_like(param.data)
    
    def scheduled_update(self, module, optimizer, epoch, steps_per_epoch):
        super().scheduled_update(module, optimizer, epoch, steps_per_epoch)
        
        # Apply threshold-based pruning
        for name, param in self._get_named_params(module):
            if name in self._param_masks:
                mask = (param.data.abs() > self._threshold).float()
                self._param_masks[name] = mask
                param.data *= mask
```

## Best Practices

When creating custom modifiers, follow these best practices:

1. **Properly implement the lifecycle methods** - Initialize, update, and finalize are key to integration
2. **Use ModifierProp for properties** - Ensures proper serialization and lifecycle controls
3. **Handle edge cases** - Inactive periods, initialization state, etc.
4. **Document thoroughly** - Include docstrings detailing your modifier's purpose and parameters
5. **Follow the single responsibility principle** - Each modifier should implement one specific technique
6. **Consider compatibility** - How will your modifier interact with others applied simultaneously?
7. **Add proper testing** - Verify your modifier's behavior in isolation and combined with others

Sources: [src/sparseml/optim/modifier.py:90-247](), [src/sparseml/pytorch/optim/manager.py:245-706](), [src/sparseml/utils/helpers.py:127-149]()

## Common Pitfalls

- **Not respecting the modifier lifecycle** - Make sure you understand when each method is called
- **Forgetting to call super methods** - Always call the parent class implementations
- **Improper parameter access** - Use the appropriate methods to access model parameters
- **Not handling device placement** - Ensure tensors are on the correct device
- **Not checking if the modifier is active** - Always check if your modifier should be active at the current epoch
- **Modifying state directly** - Use the proper hooks to modify model and optimizer state

## Conclusion

Creating custom modifiers allows you to extend SparseML with specialized optimization techniques. By following the proper modifier lifecycle and leveraging the framework's infrastructure, you can implement complex model optimizations while maintaining compatibility with the recipe-driven approach.

For examples of existing modifiers, examine the implementations of pruning, quantization, and learning rate modifiers in the SparseML codebase to understand best practices and patterns for effective implementation.

---

# Page: Internal Utilities and Helpers

# SparseZoo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality-check.yaml](.github/workflows/quality-check.yaml)
- [src/sparseml/pytorch/nn/activations.py](src/sparseml/pytorch/nn/activations.py)
- [src/sparseml/pytorch/utils/helpers.py](src/sparseml/pytorch/utils/helpers.py)
- [src/sparseml/sparsification/oracle.py](src/sparseml/sparsification/oracle.py)
- [tests/integrations/README.md](tests/integrations/README.md)
- [tests/integrations/base_tester.py](tests/integrations/base_tester.py)
- [tests/integrations/image_classification/test_image_classification.py](tests/integrations/image_classification/test_image_classification.py)
- [tests/integrations/transformers/test_transformers.py](tests/integrations/transformers/test_transformers.py)
- [tests/integrations/yolov5/test_yolov5.py](tests/integrations/yolov5/test_yolov5.py)
- [tests/sparseml/onnx/optim/test_sensitivity_ks.py](tests/sparseml/onnx/optim/test_sensitivity_ks.py)
- [tests/sparseml/onnx/sparsification/test_analyzer.py](tests/sparseml/onnx/sparsification/test_analyzer.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_mfac_inverse.py](tests/sparseml/pytorch/sparsification/pruning/test_mfac_inverse.py)
- [tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_obs.py](tests/sparseml/pytorch/sparsification/pruning/test_modifier_pruning_obs.py)
- [tests/sparseml/pytorch/utils/test_helpers.py](tests/sparseml/pytorch/utils/test_helpers.py)
- [tests/sparseml/sparsification/test_oracle.py](tests/sparseml/sparsification/test_oracle.py)

</details>



SparseZoo is an open-source repository of sparse and quantized models that integrates with SparseML. This page explains how to use pre-sparsified models and recipes from SparseZoo in your SparseML workflows, enabling efficient sparse transfer learning and model optimization without creating sparsification configurations from scratch.

For information about creating your own sparsification recipes, see [Recipes](#3.1).

## Overview

SparseZoo serves as a centralized repository containing:
1. Pre-sparsified models (pruned and/or quantized)
2. Ready-to-use sparsification recipes for transfer learning or additional optimization
3. Sample datasets for model validation

This integration enables SparseML to seamlessly:
- Download models and recipes directly from SparseZoo
- Apply and maintain sparsity patterns during fine-tuning
- Leverage optimized model formats for sparse and quantized models

## Integration Architecture

```mermaid
graph TD
    User["User/Developer"] -->|References| ZooStub["SparseZoo Stub\n(e.g., zoo:domain/model)"]
    ZooStub -->|Resolved by| Resolver["download_model_directory()"]
    Resolver -->|Downloads| ModelFiles["Model Files\n(weights, config)"]
    ZooStub -->|Resolved by| RecipeResolver["resolve_recipe()"]
    RecipeResolver -->|Downloads| RecipeFile["Recipe YAML"]
    ModelFiles -->|Loaded into| ModelClass["Framework Model Class\n(e.g., SparseAutoModelForCausalLM)"]
    RecipeFile -->|Parsed by| RecipeManager["ScheduledModifierManager"]
    RecipeManager -->|Applies to| ModelClass
    ModelFiles -->|Analyzed by| Compressor["ModelCompressor"]
    Compressor -->|Storage Optimization| CompressedTensors["Compressed Tensors"]
```

Sources: [src/sparseml/transformers/sparsification/sparse_model.py:93-154](), [src/sparseml/transformers/sparsification/compressed_tensors_utils.py:36-154]()

## SparseZoo Stub Format

SparseZoo uses a URI-like string format called "zoo stubs" to uniquely identify models and recipes:

```
zoo:domain/subdomain/architecture/framework/repo/dataset/optimization
```

For example:
```
zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none
```

Additional parameters can be specified using query strings:
```
zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none?recipe_type=transfer_learn
```

Sources: [README.md:185-187]()

## Using SparseZoo Models in SparseML

### Python API

For transformers models, you can use the `SparseAutoModelForCausalLM` class to load models directly from SparseZoo:

```python
from sparseml.transformers import SparseAutoModelForCausalLM

# Load a model directly from SparseZoo
model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:nlp/text_generation/llama2-7b/pytorch/neuralmagic/pruned50-quant"
)
```

Behind the scenes, this:
1. Resolves the SparseZoo stub to a download location
2. Downloads the model files (if not already cached)
3. Loads the model with appropriate sparsity structure
4. Handles decompression if using compressed formats

For specific tasks, specialized functions are available:

```python
from sparseml.transformers import SparseAutoModel

# Load a pre-sparsified model for text classification
model = SparseAutoModel.text_classification_from_pretrained(
    "zoo:nlp/text_classification/bert-base/pytorch/huggingface/wikipedia_bookcorpus/pruned80_quant-none"
)
```

Sources: [src/sparseml/transformers/sparsification/sparse_model.py:66-156](), [src/sparseml/transformers/sparsification/sparse_model.py:298-326]()

### Command-line Usage

SparseML's CLI tools seamlessly accept SparseZoo stubs for both models and recipes:

```bash
# Fine-tune a pre-sparsified YOLOv5 model from SparseZoo
sparseml.yolov5.train \
  --weights zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none \
  --recipe zoo:cv/detection/yolov5-s/pytorch/ultralytics/coco/pruned75_quant-none?recipe_type=transfer_learn \
  --data VOC.yaml \
  --hyp hyps/hyp.finetune.yaml --cfg yolov5s.yaml --patience 0
```

The CLI tools handle the SparseZoo integration automatically, downloading models and recipes as needed.

Sources: [README.md:183-189]()

## SparseZoo Recipe Integration

### Loading Recipes from SparseZoo

You can load sparsification recipes directly from SparseZoo:

```python
from sparseml.pytorch.optim import ScheduledModifierManager
from sparseml.transformers.utils.helpers import resolve_recipe

# Load a recipe from SparseZoo
recipe_path = resolve_recipe(
    recipe="zoo:nlp/text_generation/llama2-7b/pytorch/neuralmagic/pruned50-quant?recipe_type=transfer_learn"
)

# Create a modifier manager from the recipe
manager = ScheduledModifierManager.from_yaml(recipe_path)
```

The recipe workflow is illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant RecipeResolver as "resolve_recipe()"
    participant SparseZoo
    participant ModifierManager as "ScheduledModifierManager"
    participant Model

    User->>RecipeResolver: resolve_recipe(zoo:stub?recipe_type=recipe)
    RecipeResolver->>SparseZoo: Request recipe
    SparseZoo-->>RecipeResolver: Return recipe path
    RecipeResolver-->>User: Local recipe path
    User->>ModifierManager: from_yaml(recipe_path)
    ModifierManager-->>User: Return manager
    User->>ModifierManager: modify(model, optimizer)
    ModifierManager->>Model: Apply recipe structure
    ModifierManager-->>User: Modified model/optimizer
```

Sources: [src/sparseml/transformers/sparsification/sparse_model.py:146-148](), [README.md:146-172]()

### Applying Recipes in Training

After loading a recipe, you apply it to a model and optimizer:

```python
# Initialize model and optimizer
model = Model()
optimizer = Optimizer()
steps_per_epoch = len(train_data) // batch_size

# Apply recipe from manager
optimizer = manager.modify(model, optimizer, steps_per_epoch)

# Train as normal with modified model and optimizer

# Finalize the model once training is complete
manager.finalize(model)
```

Sources: [README.md:156-171]()

## One-Shot LLM Compression with SparseZoo

SparseML provides a one-shot compression workflow for LLMs that leverages SparseZoo:

```bash
# Download recipe from SparseZoo (or use a local recipe)
wget https://huggingface.co/neuralmagic/TinyLlama-1.1B-Chat-v0.4-pruned50-quant-ds/raw/main/recipe.yaml

# Apply one-shot compression
sparseml.transformers.text_generation.oneshot \
  --model_name TinyLlama/TinyLlama-1.1B-Chat-v1.0 \
  --dataset_name open_platypus \
  --recipe recipe.yaml \
  --output_dir ./obcq_deployment \
  --precision float16
```

This workflow:
1. Loads a base model (either from SparseZoo or Hugging Face)
2. Applies the compression recipe in a single pass
3. Produces a compressed model ready for deployment

Sources: [README.md:67-77]()

## Compressed Tensors Integration

SparseML integrates with compressed tensors for efficient storage of sparse and quantized models:

```mermaid
graph TD
    Model["Sparse/Quantized Model"] -->|Analyzed by| ConfigMeta["SparsityConfigMetadata"]
    ConfigMeta -->|Determines| SparseStructure["Sparsity Structure\n(e.g., 2:4, unstructured)"]
    ConfigMeta -->|Calculates| GlobalSparsity["Global Sparsity\n(% of zero weights)"]
    SparseStructure -->|Creates| SparsityConfig["SparsityCompressionConfig"]
    GlobalSparsity -->|Populates| SparsityConfig
    SparsityConfig -->|Used by| ModelCompressor["ModelCompressor"]
    Model -->|Compressed by| ModelCompressor
    ModelCompressor -->|Produces| CompressedModel["Compressed Model"]
    CompressedModel -->|Saved to| SparseZoo["SparseZoo/Disk Storage"]
    SparseZoo -->|Retrieved by| SparseML["SparseML Loader"]
    SparseML -->|Decompresses| DecompressedModel["Model for Use"]
```

The compressed tensors system:
1. Detects the model's sparsity pattern (e.g., 2:4 structured sparsity)
2. Calculates global sparsity percentage
3. Uses optimal storage format for the detected sparsity
4. Handles transparent compression/decompression

Sources: [src/sparseml/transformers/compression/sparsity_config.py:30-140](), [src/sparseml/transformers/sparsification/compressed_tensors_utils.py:36-154](), [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:37-145]()

## Best Practices for Using SparseZoo

1. **Use Compatible Recipes**: When loading models from SparseZoo, use recipes designed for that specific model architecture and sparsity pattern.

2. **Maintain Sparsity Structure**: During fine-tuning, use transfer learning recipes to preserve the original sparsity structure.

3. **Leverage Pre-built Workflows**: Use SparseML's integrated commands that handle SparseZoo interactions automatically.

4. **Export for Deployment**: After fine-tuning, export models to ONNX for deployment with DeepSparse or other inference engines.

5. **Check Compression Stats**: Before deploying, verify the global sparsity level and compression format to ensure optimal performance.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Invalid SparseZoo Stub | Ensure the SparseZoo stub format is correct and references an existing model. Check for typos in domain, architecture, or other components. |
| Download Failures | Verify network connectivity and proxy settings. Try downloading with explicit caching using the SparseZoo Python API. |
| Incompatible Recipes | Make sure recipes are compatible with your model architecture. For transfer learning, verify the recipe is designed for the same model type. |
| Sparsity Loss After Fine-tuning | Check that you're using a transfer learning recipe that maintains sparsity. Verify sparsity levels before and after fine-tuning. |
| Model Not Found in SparseZoo | Check for the latest available models in the SparseZoo catalog, or search with broader terms in the domain/subdomain. |

Sources: [README.md:58-62](), [src/sparseml/transformers/sparsification/sparse_model.py:125-134]()