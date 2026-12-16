<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/pyltp · page 2 Installation & Setup · fetched 2026-11-19 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/install.rst](doc/install.rst)

</details>



This document provides comprehensive instructions for installing and configuring pyltp, the Python wrapper for the Language Technology Platform (LTP). This includes package installation, model file setup, and troubleshooting common installation issues.

For information about using pyltp after installation, see [Quick Start](#3.1). For building pyltp from source for development purposes, see [Building from Source](#5.1).

## Prerequisites

Before installing pyltp, ensure your system meets these requirements:

| Requirement | Supported Versions | Notes |
|-------------|-------------------|-------|
| Python | 2.7, 3.x, PyPy (≥5.7) | Python 2 not supported on Windows for newer versions |
| Operating System | Windows, macOS, Linux | Multi-platform wheels available |
| Architecture | x86_64, x86, musllinux | Platform-specific builds via CI/CD |

**Important Version Notice**: The current pyltp version (0.4.0) corresponds to LTP 3.4.0 and requires model version 3.4.0. Mismatched versions will cause loading failures.

Sources: [README.md:15-17](), [doc/install.rst:4](), [README.md:69-73]()

## Installation Methods

### Method 1: Install via pip (Recommended)

The simplest installation method uses pip to download pre-built wheels from PyPI:

```bash
pip install pyltp
```

This installs the compiled `pyltp` package with all necessary C++ libraries bundled. The installation process downloads platform-specific wheels built by the CI/CD pipeline.

#### Installation Flow Diagram

```mermaid
flowchart TD
    A["pip install pyltp"] --> B["PyPI Repository"]
    B --> C["Download Platform Wheel"]
    C --> D["Extract pyltp Module"]
    D --> E["Install Python Bindings"]
    E --> F["C++ Libraries Available"]
    F --> G["Installation Complete"]
    
    G --> H["Download Model Files Separately"]
    H --> I["Extract to Model Directory"]
    I --> J["Ready for Use"]
    
    subgraph "Package Contents"
        K["pyltp/__init__.py"]
        L["pyltp.cpython-xx.so/dll"]
        M["Static Libraries"]
    end
    
    D --> K
    E --> L
    F --> M
```

Sources: [README.md:39-43](), [doc/install.rst:6-12]()

### Method 2: Install from Source

For development or when pre-built wheels are unavailable, build from source:

```bash
git clone https://github.com/HIT-SCIR/pyltp
cd pyltp
git submodule init
git submodule update
python setup.py install
```

**macOS Special Case**: If encountering version issues on macOS, use:
```bash
MACOSX_DEPLOYMENT_TARGET=10.7 python setup.py install
```

**Build Time**: Source compilation takes approximately 5 minutes due to C++ library compilation.

#### Source Build Architecture

```mermaid
flowchart TB
    A["git clone pyltp"] --> B["Initialize Submodules"]
    B --> C["ltp/ (C++ Library)"]
    B --> D["pybind11/ (Binding Framework)"]
    
    C --> E["CMake Configuration"]
    D --> E
    E --> F["C++ Compilation"]
    F --> G["Static Library Creation"]
    
    subgraph "Static Libraries Built"
        H["segmentor_static_lib"]
        I["postagger_static_lib"] 
        J["parser_static_lib"]
        K["ner_static_lib"]
        L["srl_static_lib"]
        M["splitsnt_static_lib"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
    
    N["src/pyltp.cpp"] --> O["pybind11 Binding"]
    O --> P["Python Module Creation"]
    H --> P
    I --> P
    J --> P
    K --> P
    L --> P
    M --> P
    
    P --> Q["setup.py install"]
    Q --> R["pyltp Package Installed"]
```

Sources: [README.md:44-56](), [doc/install.rst:21-31]()

## Model File Setup

pyltp requires separate model files that are not included in the Python package due to size constraints. This two-step installation process separates the code from the trained models.

### Model Download

1. **Download Location**: [http://ltp.ai/download.html](http://ltp.ai/download.html)
2. **Current Version**: 3.4.0
3. **Version Compatibility**: Must match pyltp version exactly

### Model File Structure

After extraction, the model directory should contain:

```
ltp_data_v3.4.0/
├── cws.model          # Word segmentation
├── pos.model          # Part-of-speech tagging  
├── ner.model          # Named entity recognition
├── parser.model       # Dependency parsing
├── pisrl.model        # Semantic role labeling (predicate identification)  
├── srl/               # Semantic role labeling models
│   └── *.model
└── pisrl_win.model    # Windows-specific SRL model
```

**Windows Note**: Version 3.4.0 requires separate download of the semantic role labeling module for Windows systems.

### Model Integration Diagram

```mermaid
flowchart LR
    A["Model Files"] --> B["User Application"]
    
    subgraph "pyltp Components"
        C["Segmentor(model_path)"]
        D["Postagger(model_path)"]
        E["NamedEntityRecognizer(model_path)"]
        F["Parser(model_path)"]
        G["SementicRoleLabeller(model_path)"]
    end
    
    subgraph "Model Files"
        H["cws.model"]
        I["pos.model"] 
        J["ner.model"]
        K["parser.model"]
        L["srl/*.model"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    H --> C
    I --> D
    J --> E
    K --> F
    L --> G
    
    M["Model Validation"] --> N["Version Check"]
    N --> O["Binary Compatibility"]
    O --> P["Runtime Loading"]
```

Sources: [README.md:57-59](), [doc/install.rst:13-20]()

## Installation Verification

Verify your installation with this minimal test:

```python
from pyltp import Segmentor
# Replace with your actual model path
segmentor = Segmentor("/path/to/cws.model")
words = segmentor.segment("测试安装是否成功")
print("|".join(words))
segmentor.release()
```

Expected output: `测试|安装|是否|成功`

If this works, your installation is successful and ready for use.

Sources: [README.md:23-30]()

## Version Compatibility Matrix

| Component | Version | Requirement |
|-----------|---------|-------------|
| pyltp | 0.4.0 | Current release |
| LTP Core | 3.4.0 | Must match exactly |
| Model Files | 3.4.0 | Must match exactly |
| Python | 2.7, 3.x, PyPy≥5.7 | Any supported version |

**Critical**: Version mismatches between pyltp, LTP core, and model files will result in runtime errors during model loading.

Sources: [README.md:69-73](), [doc/install.rst:16-19]()

## Troubleshooting

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| `ImportError: No module named pyltp` | Package not installed | Verify pip installation succeeded |
| Model loading failures | Version mismatch | Ensure model version matches pyltp version |
| macOS build errors | Deployment target issues | Use `MACOSX_DEPLOYMENT_TARGET=10.7` |
| Windows compilation failures | Missing dependencies | Install Visual Studio Build Tools |
| Long build times | Source compilation | Normal for source builds (~5 minutes) |

### Platform-Specific Notes

- **Windows**: Python 2 not supported in newer versions due to third-party dependencies like dynet
- **macOS**: May require explicit deployment target setting during source builds  
- **Linux**: Multiple architecture wheels available (x86_64, x86, musllinux)

Sources: [doc/install.rst:4](), [README.md:54-55]()

## Package Distribution Details

For users interested in creating custom distributions, pyltp uses a hybrid build system:

```bash
git submodule init
git submodule update  
python setup.py bdist_wheel
```

This creates platform-specific wheel files that bundle the compiled C++ libraries with the Python interface, enabling distribution without requiring end-users to compile from source.

Sources: [README.md:61-67]()

---

