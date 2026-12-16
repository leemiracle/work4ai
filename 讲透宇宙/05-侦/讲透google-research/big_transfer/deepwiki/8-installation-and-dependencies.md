<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 8 Installation and Dependencies · fetched 2026-11-24 -->

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_jax/requirements.txt](bit_jax/requirements.txt)
- [bit_pytorch/requirements.txt](bit_pytorch/requirements.txt)
- [bit_tf2/requirements.txt](bit_tf2/requirements.txt)

</details>



## Purpose and Scope

This document provides comprehensive installation instructions and dependency requirements for the Big Transfer (BiT) repository. It covers the framework-specific dependencies and installation procedures for all three supported implementations: TensorFlow 2, PyTorch, and JAX/Flax.

Each framework implementation has its own isolated dependency requirements, allowing users to install only the dependencies needed for their chosen framework. For detailed information about using the installed frameworks, see [Framework Implementations](#3). For quick start instructions after installation, see [Getting Started](#2).

## Dependency Architecture

The BiT repository maintains separate dependency specifications for each framework implementation, ensuring minimal installation overhead and avoiding version conflicts between frameworks.

### Framework Dependency Overview

```mermaid
graph TD
    subgraph "BiT Repository"
        TF2Req["bit_tf2/requirements.txt"]
        PyTorchReq["bit_pytorch/requirements.txt"] 
        JAXReq["bit_jax/requirements.txt"]
    end
    
    subgraph "TensorFlow 2 Dependencies"
        TF2["tensorflow==2.2.0"]
        TFDS1["tensorflow-datasets==3.1.0"]
        TFP1["tensorflow-probability==0.10.0"]
    end
    
    subgraph "PyTorch Dependencies"
        Torch["torch>=1.1.0"]
        TorchVision["torchvision"]
        NumPy1["numpy"]
    end
    
    subgraph "JAX/Flax Dependencies"
        Flax["flax==0.1.0"]
        NumPy2["numpy==1.18.4"]
        TFCPU["tensorflow-cpu==2.2.0"]
        TFDS2["tensorflow-datasets==3.1.0"]
        TFP2["tensorflow-probability==0.9.0"]
    end
    
    TF2Req --> TF2
    TF2Req --> TFDS1
    TF2Req --> TFP1
    
    PyTorchReq --> Torch
    PyTorchReq --> TorchVision
    PyTorchReq --> NumPy1
    
    JAXReq --> Flax
    JAXReq --> NumPy2
    JAXReq --> TFCPU
    JAXReq --> TFDS2
    JAXReq --> TFP2
```

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_pytorch/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

## Framework-Specific Requirements

### TensorFlow 2 Implementation

The TensorFlow 2 implementation requires the core TensorFlow ecosystem components for model training and data processing.

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow` | `2.2.0` | Core deep learning framework |
| `tensorflow-datasets` | `3.1.0` | Dataset loading and preprocessing |
| `tensorflow-probability` | `0.10.0` | Probabilistic computations |

**Installation:**
```bash
cd bit_tf2
pip install -r requirements.txt
```

**Sources:** [bit_tf2/requirements.txt:1-3]()

### PyTorch Implementation

The PyTorch implementation has minimal dependencies, requiring only the core PyTorch ecosystem.

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | `>=1.1.0` | Core deep learning framework |
| `torchvision` | Latest | Computer vision utilities and datasets |
| `numpy` | Latest | Numerical computing support |

**Installation:**
```bash
cd bit_pytorch
pip install -r requirements.txt
```

**Sources:** [bit_pytorch/requirements.txt:1-3]()

### JAX/Flax Implementation

The JAX/Flax implementation includes TensorFlow dependencies for data pipeline compatibility, as it shares the input preprocessing pipeline with the TensorFlow implementation.

| Package | Version | Purpose |
|---------|---------|---------|
| `flax` | `0.1.0` | Neural network library for JAX |
| `numpy` | `1.18.4` | Numerical computing (pinned version) |
| `tensorflow-cpu` | `2.2.0` | Data pipeline and preprocessing |
| `tensorflow-datasets` | `3.1.0` | Dataset loading utilities |
| `tensorflow-probability` | `0.9.0` | Probabilistic operations |

**Installation:**
```bash
cd bit_jax
pip install -r requirements.txt
```

**Sources:** [bit_jax/requirements.txt:1-5]()

## Installation Workflow

### Installation Process Flow

```mermaid
flowchart TD
    Start["Repository Clone"]
    Choice{"Choose Framework"}
    
    TFPath["TensorFlow 2 Path"]
    TFInstall["pip install -r bit_tf2/requirements.txt"]
    TFVerify["Verify TensorFlow installation"]
    
    PyTorchPath["PyTorch Path"]
    PyTorchInstall["pip install -r bit_pytorch/requirements.txt"]
    PyTorchVerify["Verify PyTorch installation"]
    
    JAXPath["JAX/Flax Path"]
    JAXInstall["pip install -r bit_jax/requirements.txt"]
    JAXCuda{"CUDA Support Needed?"}
    JAXCudaInstall["Install jaxlib[cuda]"]
    JAXVerify["Verify JAX installation"]
    
    Complete["Installation Complete"]
    
    Start --> Choice
    Choice -->|"TensorFlow 2"| TFPath
    Choice -->|"PyTorch"| PyTorchPath
    Choice -->|"JAX/Flax"| JAXPath
    
    TFPath --> TFInstall
    TFInstall --> TFVerify
    TFVerify --> Complete
    
    PyTorchPath --> PyTorchInstall
    PyTorchInstall --> PyTorchVerify
    PyTorchVerify --> Complete
    
    JAXPath --> JAXInstall
    JAXInstall --> JAXCuda
    JAXCuda -->|"Yes"| JAXCudaInstall
    JAXCuda -->|"No"| JAXVerify
    JAXCudaInstall --> JAXVerify
    JAXVerify --> Complete
```

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_pytorch/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

## Prerequisites and System Requirements

### Python Version Compatibility

All framework implementations are compatible with Python 3.6 or higher. The specific framework versions have the following compatibility:

- **TensorFlow 2.2.0**: Python 3.5-3.8
- **PyTorch >=1.1.0**: Python 3.6+
- **JAX/Flax 0.1.0**: Python 3.6+

### Hardware Considerations

#### GPU Support

Each framework has different GPU requirements:

- **TensorFlow 2**: GPU support included by default with `tensorflow==2.2.0`
- **PyTorch**: GPU support depends on the installed PyTorch version
- **JAX**: CPU-only by default; requires separate `jaxlib` installation for GPU support

#### Memory Requirements

BiT models vary significantly in memory requirements:

| Model Variant | Approximate GPU Memory |
|---------------|----------------------|
| `BiT-S-R50x1` | 4-6 GB |
| `BiT-M-R50x1` | 4-6 GB |
| `BiT-M-R50x3` | 12-16 GB |
| `BiT-M-R152x2` | 16-24 GB |

## Version Pinning Strategy

### Framework-Specific Pinning

The dependency specifications use different version pinning strategies:

1. **TensorFlow 2**: Exact version pinning (`==2.2.0`) for reproducibility
2. **PyTorch**: Minimum version specification (`>=1.1.0`) for flexibility
3. **JAX/Flax**: Mixed approach with exact pinning for critical dependencies

### Shared Dependencies

The JAX implementation shares data pipeline dependencies with TensorFlow:

- `tensorflow-datasets==3.1.0` (consistent across TF2 and JAX)
- `tensorflow-probability` (different versions: 0.10.0 for TF2, 0.9.0 for JAX)

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

## Installation Verification

After installing dependencies for your chosen framework, verify the installation by importing the core modules:

### TensorFlow 2 Verification
```python
import tensorflow as tf
import tensorflow_datasets as tfds
import tensorflow_probability as tfp
print(f"TensorFlow version: {tf.__version__}")
```

### PyTorch Verification
```python
import torch
import torchvision
import numpy as np
print(f"PyTorch version: {torch.__version__}")
```

### JAX/Flax Verification
```python
import jax
import flax
import numpy as np
print(f"JAX version: {jax.__version__}")
print(f"Flax version: {flax.__version__}")
```

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_pytorch/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

---

