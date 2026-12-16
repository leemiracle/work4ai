<!-- source: DeepWiki mcp.deepwiki.com · repo KittenML/KittenTTS · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides essential information for developers working on or contributing to the KittenTTS project. It covers the development environment setup, project structure, dependency management, and packaging configuration required to build and maintain KittenTTS.

For detailed dependency information, see [Dependencies](#5.1). For build and packaging specifics, see [Build and Packaging](#5.2). For license and contribution guidelines, see [License and Contributing](#5.3).

## Development Environment Overview

KittenTTS is designed as a Python package with support for Python 3.8 and above. The project uses both modern (`pyproject.toml`) and legacy (`setup.py`) packaging approaches to ensure broad compatibility across different Python environments and build tools.

### Development Setup Diagram

```mermaid
graph TB
    subgraph DevEnv["Development Environment"]
        Python38["Python >=3.8"]
        VirtualEnv[".venv / venv"]
        GitRepo["Git Repository"]
    end
    
    subgraph PackageConfig["Package Configuration"]
        PyProjectToml["pyproject.toml"]
        SetupPy["setup.py"] 
        GitIgnore[".gitignore"]
    end
    
    subgraph BuildSystem["Build System"]
        Setuptools["setuptools>=45"]
        Wheel["wheel"]
        BuildBackend["setuptools.build_meta"]
    end
    
    subgraph Dependencies["Runtime Dependencies"]
        NumWords["num2words"]
        Spacy["spacy"]
        EspeakLoader["espeakng_loader"]
        Misaki["misaki[en]>=0.9.4"]
        OnnxRuntime["onnxruntime"]
        SoundFile["soundfile"]
        Numpy["numpy"]
        HfHub["huggingface_hub"]
    end
    
    Python38 --> VirtualEnv
    GitRepo --> PackageConfig
    PyProjectToml --> BuildSystem
    SetupPy --> BuildSystem
    PyProjectToml --> Dependencies
    SetupPy --> Dependencies
    
    BuildSystem --> VirtualEnv
    Dependencies --> VirtualEnv
```

Sources: [pyproject.toml:1-29](), [setup.py:1-40](), [.gitignore:181-183]()

## Package Configuration Architecture

KittenTTS uses a dual packaging approach. While `pyproject.toml` is the modern standard for defining build systems and project metadata, `setup.py` is maintained for legacy support and specific setuptools integrations.

### Package Configuration Flow

```mermaid
flowchart TD
    subgraph ModernConfig["Modern Configuration"]
        PyProject["pyproject.toml"]
        ProjectSection["[project]"]
        BuildSection["[build-system]"]
        ToolSection["[tool.setuptools]"]
    end
    
    subgraph LegacyConfig["Legacy Configuration"]
        SetupScript["setup.py"]
        SetupFunction["setup()"]
        FindPackages["find_packages()"]
    end
    
    subgraph SharedMetadata["Package Metadata"]
        Name["name = 'kittentts'"]
        Version["version = '0.8.1'"]
        Description["description = 'Ultra-lightweight...'"]
        Author["author = 'KittenML'"]
        License["license = 'Apache 2.0'"]
    end
    
    PyProject --> ProjectSection
    PyProject --> BuildSection
    PyProject --> ToolSection
    
    SetupScript --> SetupFunction
    SetupFunction --> FindPackages
    
    ProjectSection --> SharedMetadata
    SetupFunction --> SharedMetadata
```

Sources: [pyproject.toml:5-14](), [setup.py:6-15]()

## Build System Configuration

The project uses `setuptools` as the build backend. Configuration ensures that essential non-code assets, such as ONNX models and configuration JSONs, are included in the final distribution.

### Build System Components

| Component | Configuration File | Value | Purpose |
|-----------|-------------------|-------|---------|
| Build Backend | `pyproject.toml` | `setuptools.build_meta` | Modern build interface [pyproject.toml:3]() |
| Build Requirements | `pyproject.toml` | `setuptools>=45`, `wheel` | Minimum build dependencies [pyproject.toml:2]() |
| Package Discovery | `pyproject.toml` | `include = ["kittentts*"]` | Automatic package detection [pyproject.toml:38]() |
| Package Data | `pyproject.toml` | `["*.json", "*.txt", "*.onnx"]` | Include non-Python files [pyproject.toml:41]() |
| Python Versions | Both files | `>=3.8` | Supported Python versions [pyproject.toml:10](), [setup.py:30]() |

### Package Data Inclusion

KittenTTS includes specific file types in the package distribution to ensure the engine has access to its models and configurations:

```mermaid
graph LR
    subgraph Assets["Static Assets"]
        JsonFiles["*.json"]
        TextFiles["*.txt"] 
        OnnxFiles["*.onnx"]
    end
    
    subgraph SetuptoolsConfig["setuptools.package-data"]
        KittenttsPattern["kittentts = [...]"]
    end
    
    JsonFiles --> SetuptoolsConfig
    TextFiles --> SetuptoolsConfig  
    OnnxFiles --> SetuptoolsConfig
```

Sources: [pyproject.toml:40-42]()

## Dependency Management

KittenTTS dependencies are categorized into text processing, neural inference, and model management. These are listed in both `pyproject.toml` and `setup.py` to ensure consistency.

### Dependency Categories

```mermaid
graph TB
    subgraph TextProcessing["Text Processing"]
        NumWords["num2words"]
        Spacy["spacy"]
        Misaki["misaki[en]"]
        EspeakLoader["espeakng_loader"]
    end
    
    subgraph Inference["Neural Inference"]
        OnnxRuntime["onnxruntime"]
        Numpy["numpy"]
    end
    
    subgraph Utils["Infrastructure"]
        HfHub["huggingface_hub"]
        SoundFile["soundfile"]
    end
    
    TextProcessing --> Dependencies["Runtime Requirements"]
    Inference --> Dependencies
    Utils --> Dependencies
```

Sources: [pyproject.toml:20-29](), [setup.py:31-40]()

## Project Metadata and URLs

The project configuration includes comprehensive metadata for package discovery and repository links.

### Project URLs Configuration

| URL Type | Configuration | Target |
|----------|---------------|--------|
| Homepage | `pyproject.toml` | `https://github.com/kittenml/kittentts` [pyproject.toml:32]() |
| Repository | `pyproject.toml` | `https://github.com/kittenml/kittentts` [pyproject.toml:33]() |
| Issues | `pyproject.toml` | `https://github.com/kittenml/kittentts/issues` [pyproject.toml:34]() |
| Bug Reports | `setup.py` | `https://github.com/kittenml/kittentts/issues` [setup.py:43]() |
| Source | `setup.py` | `https://github.com/kittenml/kittentts` [setup.py:44]() |

### Classification and Keywords

The package is classified under specific PyPI categories to improve discoverability:

*   **Topic**: Multimedia :: Sound/Audio :: Speech
*   **Topic**: Scientific/Engineering :: Artificial Intelligence
*   **Development Status**: 3 - Alpha
*   **Intended Audience**: Developers
*   **Keywords**: `text-to-speech`, `tts`, `speech-synthesis`, `neural-networks`, `onnx`

Sources: [pyproject.toml:15-19](), [setup.py:16-29,41]()

## Version and Compatibility Management

KittenTTS maintains version `0.8.1` across configuration files and supports a range of Python versions for broad compatibility.

### Python Version Support Matrix

| Python Version | Status | Configuration Files |
|----------------|--------|-------------------|
| 3.8 | Supported | `pyproject.toml`, `setup.py` |
| 3.9 | Supported | `setup.py` |
| 3.10 | Supported | `setup.py` |
| 3.11 | Supported | `setup.py` |
| 3.12 | Supported | `setup.py` |

The minimum Python version requirement is consistently specified as `>=3.8`.

Sources: [pyproject.toml:7,10](), [setup.py:8,22-26,30]()

---

