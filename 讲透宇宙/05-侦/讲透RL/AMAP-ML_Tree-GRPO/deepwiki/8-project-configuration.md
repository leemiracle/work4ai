<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 8 Project Configuration · fetched 2026-12-07 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the Tree-GRPO project's build configuration, dependency management, and licensing structure. It covers the contents of [pyproject.toml:1-83](), [requirements.txt:1-13](), and [LICENSE:1-202](), explaining how the project is packaged, what external libraries it depends on, and the legal terms governing its use.

For information about setting up the actual development environments and installing these dependencies, see [Environment Setup](#2.1). For details about the package organization and module structure, see [Package Architecture](#9).

---

## Licensing

The Tree-GRPO project is distributed under the **Apache License, Version 2.0** as specified in [LICENSE:1-202](). This is a permissive open-source license that allows:

- **Commercial use**: The software can be used for commercial purposes
- **Modification**: Users can modify the source code
- **Distribution**: Users can distribute original or modified versions
- **Patent grant**: Contributors provide an express grant of patent rights
- **Private use**: Users can use and modify the software privately

### Key License Requirements

| Requirement | Description |
|-------------|-------------|
| License inclusion | Must include a copy of the license with distributions |
| State changes | Modified files must carry prominent notices |
| Notice preservation | Copyright, patent, trademark notices must be retained |
| No trademark rights | License does not grant permission to use trade names/trademarks |

### Warranty Disclaimer

The license provides the software "AS IS" without warranties of any kind [LICENSE:143-151](). Contributors are not liable for damages arising from use of the software [LICENSE:153-163]().

**Sources:** [LICENSE:1-202]()

---

## Build System Configuration

The project uses **PEP 621** compliant packaging configuration via [pyproject.toml:1-83](), enabling modern Python packaging workflows.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        VERSION_FILE["verl/version/version"]
        YAML_CONFIGS["verl/trainer/config/*.yaml"]
    end
    
    subgraph "Build Backend"
        SETUPTOOLS["setuptools >= 61.0"]
        WHEEL["wheel"]
    end
    
    subgraph "Build Process"
        READ_META["Read project metadata"]
        READ_VERSION["Read version from file"]
        COLLECT_DATA["Collect package data"]
        BUILD_DIST["Build distribution"]
    end
    
    subgraph "Outputs"
        SOURCE_DIST["Source distribution (.tar.gz)"]
        WHEEL_DIST["Wheel distribution (.whl)"]
    end
    
    PYPROJECT --> READ_META
    VERSION_FILE --> READ_VERSION
    YAML_CONFIGS --> COLLECT_DATA
    
    SETUPTOOLS --> READ_META
    SETUPTOOLS --> READ_VERSION
    SETUPTOOLS --> COLLECT_DATA
    WHEEL --> BUILD_DIST
    
    READ_META --> BUILD_DIST
    READ_VERSION --> BUILD_DIST
    COLLECT_DATA --> BUILD_DIST
    
    BUILD_DIST --> SOURCE_DIST
    BUILD_DIST --> WHEEL_DIST
```

**Sources:** [pyproject.toml:4-9](), [pyproject.toml:63-83]()

### Build System Specification

The build system is defined in [pyproject.toml:4-9]():

```toml
[build-system]
requires = [
    "setuptools>=61.0",
    "wheel"
]
build-backend = "setuptools.build_meta"
```

This configuration specifies that:
- **setuptools** version 61.0 or higher is required (for PEP 621 support)
- **wheel** is needed for building wheel distributions
- The build backend is `setuptools.build_meta` (modern setuptools interface)

**Sources:** [pyproject.toml:4-9]()

---

## Project Metadata

### Core Project Information

The project metadata is defined in [pyproject.toml:20-48]():

| Field | Value |
|-------|-------|
| Name | `verl` |
| Description | "veRL: Volcano Engine Reinforcement Learning for LLM" |
| License | Apache-2.0 (file reference) |
| README | README.md (Markdown format) |
| Python requirement | >= 3.8 |
| Version source | Dynamic (from `verl/version/version` file) |

### Authors

The project lists two author entities from Bytedance's Seed MLSys team [pyproject.toml:32-35]():
- zhangchi.usc1992@bytedance.com
- gmsheng@connect.hku.hk

### Package Index Configuration

The project uses a custom PyPI mirror for package installation [pyproject.toml:14-18]():

```toml
[[tool.uv.index]]
name = "private-pypi"
url = "https://mirrors.aliyun.com/pypi/simple/"
default = true
```

This configures the Aliyun mirror as the default package source for faster downloads in certain geographic regions.

**Sources:** [pyproject.toml:20-48](), [pyproject.toml:14-18]()

---

## Dependency Management

The Tree-GRPO project uses a **dual-environment architecture** with different Python versions and dependency sets for different components.

### Dual Environment Architecture

```mermaid
graph TB
    subgraph "treegrpo Environment (Python 3.12.9)"
        TREEGRPO_DEPS["Core Dependencies"]
        VERL["verl (RL framework)"]
        VLLM["vllm 0.8.5.post1"]
        TORCH["torch 2.6.0"]
        FLASH["flash-attn"]
        SWANLAB["swanlab"]
        ACCEL["accelerate"]
        HYDRA["hydra-core"]
        TENSORDICT["tensordict"]
    end
    
    subgraph "retriever Environment (Python 3.10.13)"
        RETRIEVER_DEPS["Retrieval Dependencies"]
        TRANSFORMERS["transformers"]
        DATASETS["datasets"]
        PYSERINI["pyserini"]
        FAISS["faiss-gpu 1.7.3"]
        FASTAPI["fastapi"]
        UVICORN["uvicorn"]
    end
    
    subgraph "Shared Dependencies"
        NUMPY["numpy"]
        PANDAS["pandas"]
        DILL["dill"]
        PYBIND["pybind11"]
    end
    
    TREEGRPO_DEPS --> VERL
    TREEGRPO_DEPS --> VLLM
    TREEGRPO_DEPS --> TORCH
    TREEGRPO_DEPS --> FLASH
    TREEGRPO_DEPS --> SWANLAB
    TREEGRPO_DEPS --> ACCEL
    TREEGRPO_DEPS --> HYDRA
    TREEGRPO_DEPS --> TENSORDICT
    
    RETRIEVER_DEPS --> TRANSFORMERS
    RETRIEVER_DEPS --> DATASETS
    RETRIEVER_DEPS --> PYSERINI
    RETRIEVER_DEPS --> FAISS
    RETRIEVER_DEPS --> FASTAPI
    RETRIEVER_DEPS --> UVICORN
    
    TREEGRPO_DEPS --> NUMPY
    TREEGRPO_DEPS --> PANDAS
    RETRIEVER_DEPS --> NUMPY
    RETRIEVER_DEPS --> PANDAS
    
    VERL --> DILL
    VERL --> PYBIND
```

**Sources:** [pyproject.toml:38-48](), [requirements.txt:1-13]()

### Core Dependencies (pyproject.toml)

The `verl` package declares core dependencies in [pyproject.toml:38-48]():

| Package | Purpose |
|---------|---------|
| `accelerate` | Distributed training utilities |
| `codetiming` | Performance timing utilities |
| `datasets` | Hugging Face datasets library |
| `dill` | Enhanced pickling for Python objects |
| `hydra-core` | Configuration management framework |
| `numpy` | Numerical computing |
| `pybind11` | C++/Python binding generation |
| `ray` | Distributed computing framework |
| `tensordict` | Structured tensor containers |

These dependencies are installed automatically when installing the `verl` package via `pip install -e .`.

**Sources:** [pyproject.toml:38-48]()

### Extended Dependencies (requirements.txt)

The [requirements.txt:1-13]() file lists additional dependencies for the complete system:

```mermaid
graph LR
    subgraph "Deep Learning Stack"
        TRANS["transformers"]
        FLASH_ATTN["flash-attn"]
    end
    
    subgraph "Data Processing"
        PANDAS["pandas"]
        NUMPY["numpy"]
        DATASETS["datasets"]
    end
    
    subgraph "Configuration & Utils"
        HYDRA["hydra-core"]
        DILL["dill"]
        PYBIND["pybind11"]
        CODETIMING["codetiming"]
    end
    
    subgraph "Acceleration"
        ACCEL["accelerate"]
        TENSORDICT["tensordict"]
    end
    
    subgraph "Development Tools"
        IPYTHON["IPython"]
        MATPLOTLIB["matplotlib"]
    end
```

### Dependency Categories

#### Reinforcement Learning Framework
- **accelerate**: Simplifies distributed training across multiple GPUs/nodes
- **tensordict**: Provides structured tensor containers used by veRL for managing RL data
- **ray**: Powers distributed rollout generation and parallel training workers

#### LLM Inference
- **transformers**: Hugging Face library for loading pre-trained models
- **flash-attn**: Optimized attention implementation for faster inference
- **vllm**: High-throughput LLM inference engine (specified in environment, not in these files)

#### Configuration Management
- **hydra-core**: Manages complex configuration hierarchies for training experiments
- Allows overriding configuration via command-line arguments
- Used in training scripts for parameter management

#### Data Handling
- **datasets**: Loads and processes QA datasets from Hugging Face Hub
- **pandas**: Data manipulation and parquet file I/O
- **numpy**: Array operations and numerical computing
- **dill**: Serialization support for complex Python objects

#### Development & Debugging
- **IPython**: Interactive Python shell for debugging
- **matplotlib**: Visualization of training metrics and results
- **codetiming**: Performance profiling of code sections

**Sources:** [requirements.txt:1-13](), [pyproject.toml:38-48]()

---

## Optional Dependencies

The project defines optional test dependencies in [pyproject.toml:51-54]():

```toml
[project.optional-dependencies]
test = [
  "pytest", "yapf"
]
```

These can be installed via:
```bash
pip install -e .[test]
```

| Package | Purpose |
|---------|---------|
| `pytest` | Testing framework for running unit and integration tests |
| `yapf` | Python code formatter for maintaining code style consistency |

**Sources:** [pyproject.toml:51-54]()

---

## Package Data and Distribution

### Package Structure Configuration

The setuptools configuration specifies how package data is collected and included in distributions.

```mermaid
graph TB
    subgraph "Source Structure"
        ROOT["Project Root (.)"]
        VERL_PKG["verl/"]
        VERSION_DIR["verl/version/"]
        VERSION_FILE["verl/version/version"]
        CONFIG_DIR["verl/trainer/config/"]
        YAML_FILES["*.yaml files"]
    end
    
    subgraph "Package Data Specification"
        PKG_DATA["[tool.setuptools.package-data]"]
        VERSION_PATTERN["version/*"]
        YAML_PATTERN["trainer/config/*.yaml"]
    end
    
    subgraph "Build Output"
        DIST["Distribution Package"]
        INCLUDED_VERSION["Included: version data"]
        INCLUDED_YAML["Included: YAML configs"]
        INCLUDED_CODE["Included: Python modules"]
    end
    
    ROOT --> VERL_PKG
    VERL_PKG --> VERSION_DIR
    VERL_PKG --> CONFIG_DIR
    VERSION_DIR --> VERSION_FILE
    CONFIG_DIR --> YAML_FILES
    
    PKG_DATA --> VERSION_PATTERN
    PKG_DATA --> YAML_PATTERN
    
    VERSION_FILE -.matched by.-> VERSION_PATTERN
    YAML_FILES -.matched by.-> YAML_PATTERN
    
    VERSION_PATTERN --> INCLUDED_VERSION
    YAML_PATTERN --> INCLUDED_YAML
    VERL_PKG --> INCLUDED_CODE
    
    INCLUDED_VERSION --> DIST
    INCLUDED_YAML --> DIST
    INCLUDED_CODE --> DIST
```

**Sources:** [pyproject.toml:63-83]()

### Package Data Inclusion

The configuration in [pyproject.toml:78-82]() specifies non-Python files to include:

```toml
[tool.setuptools.package-data]
verl = [
  "version/*",
  "trainer/config/*.yaml"
]
```

This ensures that:
- **Version metadata** in `verl/version/` is included in the distribution
- **YAML configuration files** in `verl/trainer/config/` are bundled with the package

The `include-package-data = true` directive [pyproject.toml:66]() tells setuptools to automatically include relevant package data files.

### Dynamic Version Resolution

The version is read dynamically from a file rather than being hardcoded:

```toml
[tool.setuptools.dynamic]
version = {file = "verl/version/version"}
```

This approach allows version updates without modifying `pyproject.toml`, simplifying release automation.

**Sources:** [pyproject.toml:66-82]()

---

## Configuration File Relationship

```mermaid
graph TB
    subgraph "Configuration Sources"
        PYPROJECT["pyproject.toml"]
        REQUIREMENTS["requirements.txt"]
        LICENSE["LICENSE"]
        VERSION["verl/version/version"]
    end
    
    subgraph "Build Process"
        SETUP["setuptools.build_meta"]
        VERSION_READ["Read version dynamically"]
        DEPS_RESOLVE["Resolve dependencies"]
        COLLECT["Collect package data"]
    end
    
    subgraph "Installation Methods"
        PIP_EDITABLE["pip install -e ."]
        PIP_NORMAL["pip install verl"]
        PIP_REQUIREMENTS["pip install -r requirements.txt"]
    end
    
    subgraph "Installed Components"
        VERL_PKG["verl package"]
        CORE_DEPS["Core dependencies"]
        EXTENDED_DEPS["Extended dependencies"]
        PKG_DATA["Package data (version, YAML)"]
    end
    
    PYPROJECT --> SETUP
    VERSION --> VERSION_READ
    REQUIREMENTS --> PIP_REQUIREMENTS
    LICENSE --> VERL_PKG
    
    VERSION_READ --> SETUP
    SETUP --> DEPS_RESOLVE
    SETUP --> COLLECT
    
    PYPROJECT --> PIP_EDITABLE
    PYPROJECT --> PIP_NORMAL
    
    PIP_EDITABLE --> VERL_PKG
    PIP_NORMAL --> VERL_PKG
    PIP_REQUIREMENTS --> EXTENDED_DEPS
    
    DEPS_RESOLVE --> CORE_DEPS
    COLLECT --> PKG_DATA
    
    CORE_DEPS --> VERL_PKG
    PKG_DATA --> VERL_PKG
```

**Sources:** [pyproject.toml:1-83](), [requirements.txt:1-13]()

---

## Environment-Specific Dependencies

While [pyproject.toml:1-83]() and [requirements.txt:1-13]() define core dependencies, the Tree-GRPO system uses different dependency sets for different components:

### treegrpo Environment (Python 3.12.9)

**Primary purpose:** RL training and tree-search generation

| Dependency | Version | Purpose |
|------------|---------|---------|
| vllm | 0.8.5.post1 | High-performance LLM inference for rollout generation |
| torch | 2.6.0 | Deep learning framework |
| flash-attn | (latest) | Optimized attention kernels |
| swanlab | (latest) | Experiment tracking and visualization |

### retriever Environment (Python 3.10.13)

**Primary purpose:** Search service backends

| Dependency | Version | Purpose |
|------------|---------|---------|
| faiss-gpu | 1.7.3 | GPU-accelerated vector similarity search |
| pyserini | (latest) | Information retrieval toolkit |
| fastapi | (latest) | REST API framework for search servers |
| uvicorn | (latest) | ASGI server for FastAPI applications |

The dual-environment setup prevents dependency conflicts between vLLM (requires newer Python) and FAISS/Pyserini (requires older Python).

**Sources:** Based on environment setup described in the high-level diagrams and environment requirements

---

## Summary

The Tree-GRPO project configuration provides:

1. **Open-source licensing** under Apache 2.0 with clear usage terms
2. **Modern build system** using PEP 621 and setuptools >= 61.0
3. **Dual-environment architecture** separating RL training from retrieval services
4. **Comprehensive dependency management** covering deep learning, RL, and information retrieval
5. **Dynamic version resolution** from external version file
6. **Package data inclusion** for configuration files and metadata

This configuration structure enables reproducible installations across different deployment scenarios while maintaining separation between components with conflicting requirements.

**Sources:** [pyproject.toml:1-83](), [requirements.txt:1-13](), [LICENSE:1-202]()

---

