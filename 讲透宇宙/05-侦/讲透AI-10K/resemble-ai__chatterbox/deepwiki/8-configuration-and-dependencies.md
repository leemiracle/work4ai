<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 8 Configuration and Dependencies · fetched 2026-11-19 -->

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/chatterbox/models/__init__.py](src/chatterbox/models/__init__.py)
- [src/chatterbox/models/s3gen/configs.py](src/chatterbox/models/s3gen/configs.py)
- [src/chatterbox/models/utils.py](src/chatterbox/models/utils.py)

</details>



## Purpose and Scope

This document covers the configuration system and dependency management for the Chatterbox TTS codebase. It includes project-level dependencies defined in `pyproject.toml`, flow matching hyperparameters in `CFM_PARAMS`, and the overall configuration architecture. For model-specific configurations such as T3 hyperparameters and vocabulary settings, see [T3 Configuration and Hyperparameters](). For runtime generation parameters (temperature, top_p, CFG weight), refer to the inference documentation in the model variant sections.

---

## Project Dependencies

The Chatterbox TTS project defines its dependencies in `pyproject.toml`. The project utilizes a dynamic dependency structure to support multiple Python versions and provides specific version pinning for core components to ensure reproducibility.

### Dependency Overview

```mermaid
graph TB
    subgraph "Core Framework"
        PyTorch["torch (2.6.0 or 2.9.0+)"]
        Torchaudio["torchaudio (2.6.0 or 2.9.0+)"]
        HF["transformers==5.2.0<br/>diffusers==0.29.0"]
    end
    
    subgraph "Audio Processing"
        Librosa["librosa==0.11.0"]
        NumPy["numpy (1.x or 2.x)"]
        S3Tok["s3tokenizer"]
        Loudnorm["pyloudnorm"]
    end
    
    subgraph "Multilingual Support"
        PKUSeg["spacy-pkuseg"]
        Kakasi["pykakasi==2.3.0"]
    end
    
    subgraph "Model Infrastructure"
        Conformer["conformer==0.3.2"]
        SafeTensors["safetensors==0.5.3"]
        OmegaConf["omegaconf"]
    end
    
    subgraph "Watermarking & UI"
        Perth["resemble-perth @ git"]
        Gradio["gradio==6.8.0"]
    end
    
    PyTorch --> Conformer
    PyTorch --> HF
    Librosa --> NumPy
    S3Tok --> PyTorch
```

**Sources:** [pyproject.toml:11-32]()

### Dependency Categories

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Deep Learning Framework** | `torch` | 2.6.0 / 2.9.0+ | Core tensor operations; version depends on Python version |
| | `torchaudio` | 2.6.0 / 2.9.0+ | Audio I/O and feature extraction |
| | `transformers` | 5.2.0 | Backbone model implementations |
| | `diffusers` | 0.29.0 | Flow matching and diffusion components |
| **Audio Processing** | `librosa` | 0.11.0 | Audio loading and processing |
| | `numpy` | 1.24.0+ / 2.0.0+ | Numerical array operations; version depends on Python version |
| | `s3tokenizer` | (latest) | Speech token quantization |
| | `pyloudnorm` | (latest) | Audio loudness normalization |
| **Model Components** | `conformer` | 0.3.2 | Conformer architecture for S3Gen |
| | `safetensors` | 0.5.3 | Efficient weight serialization |
| | `omegaconf` | (latest) | Configuration management |
| **Multilingual Text** | `spacy-pkuseg` | (latest) | Chinese text segmentation |
| | `pykakasi` | 2.3.0 | Japanese text normalization |
| **Watermarking** | `resemble-perth` | master | Neural watermarking via Perth |
| **User Interface** | `gradio` | 6.8.0 | Web-based demo applications |

**Sources:** [pyproject.toml:11-32]()

### Python and Environment Requirements

The project requires Python 3.10 or higher. Dependency versions for `numpy`, `torch`, and `torchaudio` are conditionally selected based on the Python runtime version to ensure compatibility with newer releases like Python 3.13 and 3.14.

```toml
requires-python = ">=3.10"

# Example conditional logic in pyproject.toml
"numpy>=1.24.0,<2.0.0; python_version < '3.13'"
"numpy>=2.0.0; python_version >= '3.13'"
```

**Sources:** [pyproject.toml:6](), [pyproject.toml:12-21]()

---

## Flow Matching Configuration (CFM_PARAMS)

The `CFM_PARAMS` configuration dictionary defines hyperparameters for the Conditional Flow Matching (CFM) model used in the S3Gen pipeline.

### CFM_PARAMS Structure

```mermaid
graph LR
    subgraph "CFM_PARAMS (AttrDict)"
        SigmaMin["sigma_min: 1e-06"]
        Solver["solver: 'euler'"]
        TScheduler["t_scheduler: 'cosine'"]
        TrainCFG["training_cfg_rate: 0.2"]
        InfCFG["inference_cfg_rate: 0.7"]
        RegLoss["reg_loss_type: 'l1'"]
    end
    
    subgraph "S3Gen Implementation"
        Training["Training Logic:<br/>20% CFG dropout"]
        Inference["Inference Logic:<br/>0.7 guidance rate"]
        Integration["Flow Integration:<br/>Euler solver"]
    end
    
    TrainCFG --> Training
    InfCFG --> Inference
    Solver --> Integration
    SigmaMin --> Integration
```

**Sources:** [src/chatterbox/models/s3gen/configs.py:3-10]()

### Parameter Definitions

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sigma_min` | `1e-06` | Minimum noise level for numerical stability in flow matching |
| `solver` | `"euler"` | ODE solver type for integration |
| `t_scheduler` | `"cosine"` | Time step distribution scheduler |
| `training_cfg_rate` | `0.2` | Dropout rate for classifier-free guidance during training |
| `inference_cfg_rate` | `0.7` | Default guidance scale for inference |
| `reg_loss_type` | `"l1"` | Type of regression loss used for flow matching |

**Sources:** [src/chatterbox/models/s3gen/configs.py:3-10]()

### AttrDict Utility Class

The `AttrDict` class is a utility that allows dictionary keys to be accessed as attributes, providing a cleaner syntax for configuration management.

```python
class AttrDict(dict):
    def __init__(self, *args, **kwargs):
        super(AttrDict, self).__init__(*args, **kwargs)
        self.__dict__ = self
```

**Sources:** [src/chatterbox/models/utils.py:1-5]()

---

## Configuration Architecture

The Chatterbox configuration architecture bridges static project definitions with dynamic runtime parameters.

```mermaid
graph TB
    subgraph "Project Definition"
        PyProj["pyproject.toml<br/>Build system: setuptools<br/>Dependencies: torch, transformers"]
    end
    
    subgraph "Model Hyperparameters"
        CFM["CFM_PARAMS (AttrDict)<br/>sigma_min, solver, cfg_rates"]
        T3Config["T3Config<br/>vocab_size, hidden_size"]
    end
    
    subgraph "Code Components"
        S3Gen["S3Gen / S3Token2Mel"]
        T3["T3 Transformer"]
        ChatterboxAPI["ChatterboxTurboTTS<br/>ChatterboxMultilingualTTS"]
    end
    
    PyProj -->|"installs"| ChatterboxAPI
    CFM -->|"configures"| S3Gen
    T3Config -->|"configures"| T3
    ChatterboxAPI -->|"manages"| S3Gen
    ChatterboxAPI -->|"manages"| T3
```

**Sources:** [pyproject.toml:1-44](), [src/chatterbox/models/s3gen/configs.py:3-10]()

### Configuration Tiers

1.  **Installation Tier**: Defined in `pyproject.toml`. Handles environment setup, package discovery via `setuptools`, and external library requirements. [pyproject.toml:1-44]()
2.  **Model Tier**: Defined in files like `src/chatterbox/models/s3gen/configs.py`. These parameters (like `CFM_PARAMS`) govern the architectural behavior of the flow matching and diffusion processes. [src/chatterbox/models/s3gen/configs.py:3-10]()
3.  **Runtime Tier**: Parameters passed to the `.generate()` methods of the top-level TTS classes. These include `temperature`, `top_p`, and `cfg_weight`.

---

## Installation and Build System

Chatterbox uses `setuptools` with a `src` layout. The build backend is configured to find packages within the `src` directory.

```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]
```

**Sources:** [pyproject.toml:38-44]()

The project metadata includes links to the repository and homepage, and defines the license and authorship information. [pyproject.toml:1-10](), [pyproject.toml:34-36]()

---

