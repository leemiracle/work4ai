<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 7 Development · fetched 2026-12-09 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive information for developers working with the WavMark codebase, including project structure, build system configuration, dependencies, and contribution guidelines. For information about the technical architecture and system design, see [Core Architecture](#4). For details about the API and usage patterns, see [API Reference](#3).

## Project Structure

The WavMark project follows a standard Python package structure with a modern build system configuration. The project is organized as a single package with modular components for neural network models, utility functions, and public API interfaces.

### Package Organization

```mermaid
graph TD
    subgraph "Repository Root"
        ROOT["/"]
        PYPROJECT["pyproject.toml"]
        LICENSE["LICENSE"]
        README["README.md"]
        WAVMARK_PKG["wavmark/"]
    end
    
    subgraph "wavmark Package"
        INIT["__init__.py"]
        
        subgraph "models/"
            MY_MODEL["my_model.py"]
            HINET["hinet.py"]
            INVBLOCK["invblock.py"]
            RRDB["rrdb_denselayer.py"]
        end
        
        subgraph "utils/"
            WM_ADD["wm_add_util.py"]
            WM_DECODE["wm_decode_util.py"]
            FILE_READER["file_reader.py"]
            METRIC_UTIL["metric_util.py"]
            ARG_PARSER["arg_parser.py"]
            PATH_UTIL["path_util.py"]
        end
    end
    
    ROOT --> PYPROJECT
    ROOT --> LICENSE
    ROOT --> README
    ROOT --> WAVMARK_PKG
    
    WAVMARK_PKG --> INIT
    WAVMARK_PKG --> MY_MODEL
    WAVMARK_PKG --> HINET
    WAVMARK_PKG --> INVBLOCK
    WAVMARK_PKG --> RRDB
    WAVMARK_PKG --> WM_ADD
    WAVMARK_PKG --> WM_DECODE
    WAVMARK_PKG --> FILE_READER
    WAVMARK_PKG --> METRIC_UTIL
    WAVMARK_PKG --> ARG_PARSER
    WAVMARK_PKG --> PATH_UTIL
```

### Module Responsibilities

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `wavmark.__init__.py` | Public API interface | `load_model()`, `encode_watermark()`, `decode_watermark()` |
| `wavmark.my_model` | Core neural network model | `Model` class, STFT/ISTFT pipeline |
| `wavmark.hinet` | Invertible neural network | `Hinet` class, invertible transformations |
| `wavmark.invblock` | Invertible building blocks | `INV_block`, `subnet_constructor` |
| `wavmark.rrdb_denselayer` | Dense layer components | `RRDBLayer`, `DenseLayer` |
| `wavmark.wm_add_util` | Watermark embedding logic | Encoding utilities, SNR control |
| `wavmark.wm_decode_util` | Watermark extraction logic | Decoding utilities, sliding window detection |
| `wavmark.file_reader` | Audio file processing | File I/O, format conversion, preprocessing |
| `wavmark.metric_util` | Quality assessment | SNR calculation, BER measurement |

**Sources:** [pyproject.toml:1-28](), package structure analysis

## Build System Configuration

WavMark uses a modern Python build system based on `pyproject.toml` with Hatchling as the build backend. This configuration provides standardized packaging and dependency management.

### Build System Details

```mermaid
graph LR
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        BUILD_SYSTEM["[build-system]"]
        PROJECT_META["[project]"]
        URLS["[project.urls]"]
    end
    
    subgraph "Build Backend"
        HATCHLING["hatchling"]
        BACKEND["hatchling.build"]
    end
    
    subgraph "Package Metadata"
        NAME["wavmark"]
        VERSION["0.0.3"]
        AUTHOR["Guangyu Chen (RUC)"]
        DESCRIPTION["AI-Based Audio Watermarking Tool"]
    end
    
    subgraph "Dependencies"
        CORE_DEPS["torch, torchaudio"]
        AUDIO_DEPS["librosa, resampy"]
        UTIL_DEPS["tqdm, huggingface_hub"]
    end
    
    PYPROJECT --> BUILD_SYSTEM
    PYPROJECT --> PROJECT_META
    PYPROJECT --> URLS
    
    BUILD_SYSTEM --> HATCHLING
    BUILD_SYSTEM --> BACKEND
    
    PROJECT_META --> NAME
    PROJECT_META --> VERSION
    PROJECT_META --> AUTHOR
    PROJECT_META --> DESCRIPTION
    PROJECT_META --> CORE_DEPS
    PROJECT_META --> AUDIO_DEPS
    PROJECT_META --> UTIL_DEPS
```

### Project Metadata

The project configuration defines essential metadata and requirements:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"wavmark"` | Package name for PyPI distribution |
| `version` | `"0.0.3"` | Current release version |
| `description` | `"AI-Based Audio Watermarking Tool"` | Short package description |
| `requires-python` | `">=3.6"` | Minimum Python version requirement |
| `readme` | `"README.md"` | Package documentation file |

**Sources:** [pyproject.toml:5-17]()

## Dependencies

WavMark has carefully selected dependencies that provide essential functionality for audio processing, machine learning, and user interface components.

### Core Dependencies

```mermaid
graph TB
    subgraph "WavMark Dependencies"
        WAVMARK["wavmark"]
        
        subgraph "Deep Learning"
            TORCH["torch"]
            TORCHAUDIO["torchaudio"]
        end
        
        subgraph "Audio Processing"
            LIBROSA["librosa"]
            RESAMPY["resampy"]
        end
        
        subgraph "Infrastructure"
            TQDM["tqdm"]
            HF_HUB["huggingface_hub"]
        end
    end
    
    WAVMARK --> TORCH
    WAVMARK --> TORCHAUDIO
    WAVMARK --> LIBROSA
    WAVMARK --> RESAMPY
    WAVMARK --> TQDM
    WAVMARK --> HF_HUB
```

### Dependency Purposes

| Dependency | Purpose | Usage in WavMark |
|------------|---------|------------------|
| `torch` | Deep learning framework | Neural network model implementation, tensor operations |
| `torchaudio` | Audio processing for PyTorch | Audio tensor manipulation, STFT/ISTFT operations |
| `librosa` | Audio analysis library | Audio file loading, feature extraction, preprocessing |
| `resampy` | Audio resampling | Sample rate conversion to 16kHz standard |
| `tqdm` | Progress bar utility | Progress indication during batch processing |
| `huggingface_hub` | Model hub integration | Pre-trained model download and caching |

**Sources:** [pyproject.toml:19-23]()

## License

WavMark is distributed under the MIT License, which provides broad permissions for use, modification, and distribution while maintaining copyright attribution requirements.

### License Terms

The MIT License grants the following permissions:
- **Use**: Commercial and non-commercial use
- **Modify**: Modify the source code
- **Distribute**: Distribute original and modified versions
- **Private Use**: Use in private projects
- **Sublicense**: Include in larger works under different licenses

### License Requirements

The license requires:
- **Include Copyright**: Copyright notice must be included in all copies
- **Include License**: License text must be included in all copies
- **No Warranty**: Software is provided "as is" without warranty

### License Text Structure

```mermaid
graph TD
    subgraph "MIT License Structure"
        LICENSE_FILE["LICENSE"]
        
        subgraph "Header"
            MIT_TITLE["MIT License"]
            COPYRIGHT["Copyright (c) [year] [fullname]"]
        end
        
        subgraph "Permissions"
            GRANT["Permission is hereby granted..."]
            CONDITIONS["Subject to conditions..."]
        end
        
        subgraph "Conditions"
            NOTICE["Copyright notice included"]
            LICENSE_TEXT["License text included"]
        end
        
        subgraph "Disclaimer"
            AS_IS["PROVIDED 'AS IS'"]
            NO_WARRANTY["WITHOUT WARRANTY"]
            NO_LIABILITY["NO LIABILITY"]
        end
    end
    
    LICENSE_FILE --> MIT_TITLE
    LICENSE_FILE --> COPYRIGHT
    LICENSE_FILE --> GRANT
    LICENSE_FILE --> CONDITIONS
    LICENSE_FILE --> NOTICE
    LICENSE_FILE --> LICENSE_TEXT
    LICENSE_FILE --> AS_IS
    LICENSE_FILE --> NO_WARRANTY
    LICENSE_FILE --> NO_LIABILITY
```

**Sources:** [LICENSE:1-22]()

## Development Workflow

The WavMark project follows standard Python development practices with modern tooling and clear contribution guidelines.

### Development Environment Setup

1. **Python Requirements**: Python 3.6 or higher
2. **Package Installation**: Install in development mode with `pip install -e .`
3. **Dependencies**: All dependencies are automatically installed via `pyproject.toml`

### Project URLs and Resources

| Resource | URL | Purpose |
|----------|-----|---------|
| Homepage | `https://github.com/wavmark/wavmark` | Main project repository |
| Bug Tracker | `https://github.com/wavmark/wavmark/issues` | Issue reporting and tracking |

### Code Organization Principles

The codebase follows these organizational principles:

1. **Separation of Concerns**: Models, utilities, and API are clearly separated
2. **Modular Design**: Each module has a specific responsibility
3. **Public API**: Clean interface through `__init__.py` exports
4. **Dependency Injection**: External dependencies are clearly defined
5. **Documentation**: Comprehensive documentation for all public interfaces

**Sources:** [pyproject.toml:25-27]()

## Contribution Guidelines

### Code Style and Standards

- Follow Python PEP 8 style guidelines
- Use descriptive variable and function names
- Document all public functions and classes
- Maintain compatibility with Python 3.6+

### Testing and Quality Assurance

- Test all new features with sample audio files
- Verify SNR and BER metrics for watermark quality
- Ensure compatibility with major audio formats
- Test model loading and inference performance

### Documentation Requirements

- Update API documentation for new features
- Include usage examples for new functionality
- Document any breaking changes
- Maintain accurate dependency information

**Sources:** Project structure analysis, [pyproject.toml:1-28]()

---

