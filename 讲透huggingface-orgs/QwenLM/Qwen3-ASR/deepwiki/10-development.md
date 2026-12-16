<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 10 Development · fetched 2026-11-18 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for developers who want to contribute to, extend, or build Qwen3-ASR from source. It covers the package structure, build system, development workflow, and distribution management.

For detailed information about specific development topics, see:
- Package internal organization: [Package Structure](#10.1)
- Source code installation: [Building from Source](#10.2)  
- Contribution guidelines: [Contributing](#10.3)

---

## Development Workflow Overview

The Qwen3-ASR development cycle follows standard Python package practices with modern build tools. The workflow encompasses local development, testing across multiple backends, packaging, and distribution through multiple channels.

```mermaid
graph TB
    subgraph "Local Development"
        CLONE["git clone<br/>QwenLM/Qwen3-ASR"]
        EDIT["Edit source code<br/>qwen_asr/"]
        INSTALL["pip install -e .[vllm]<br/>Editable install"]
    end
    
    subgraph "Testing"
        TEST_UNIT["Unit tests<br/>Backend compatibility"]
        TEST_CLI["CLI tool testing<br/>demo/serve/streaming"]
        TEST_EXAMPLES["Example scripts<br/>examples/*.py"]
    end
    
    subgraph "Build & Package"
        BUILD["python -m build<br/>Creates wheel + sdist"]
        MANIFEST["MANIFEST.in<br/>Controls included files"]
        DIST["dist/<br/>*.whl, *.tar.gz"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI release<br/>pip install qwen-asr"]
        DOCKER["Docker image build<br/>qwenllm/qwen3-asr"]
        GITHUB["GitHub release<br/>Version tag"]
    end
    
    CLONE --> EDIT
    EDIT --> INSTALL
    INSTALL --> TEST_UNIT
    INSTALL --> TEST_CLI
    INSTALL --> TEST_EXAMPLES
    
    TEST_UNIT --> BUILD
    TEST_CLI --> BUILD
    TEST_EXAMPLES --> BUILD
    
    MANIFEST --> BUILD
    BUILD --> DIST
    
    DIST --> PYPI
    DIST --> DOCKER
    DIST --> GITHUB
```

**Sources:** High-level architecture diagrams (Diagram 4)

---

## Package Management Configuration

The package is managed through `pyproject.toml`, which defines all metadata, dependencies, and build configuration using modern Python packaging standards (PEP 517/518/621).

### Core Package Metadata

The package metadata defines the project name, version, and supported Python versions:

| Field | Value | Location |
|-------|-------|----------|
| Package name | `qwen-asr` | [pyproject.toml:6]() |
| Current version | `0.0.4` | [pyproject.toml:7]() |
| Python requirement | `>=3.9` | [pyproject.toml:10]() |
| Supported versions | 3.9, 3.10, 3.11, 3.12, 3.13 | [pyproject.toml:11-17]() |
| License | Apache-2.0 | [pyproject.toml:19]() |

**Sources:** [pyproject.toml:1-21]()

### Build System

The build system uses `setuptools` with modern build backend configuration:

```mermaid
graph LR
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>[build-system]"]
        SETUPTOOLS["setuptools>=68"]
        WHEEL["wheel"]
    end
    
    subgraph "Package Discovery"
        FIND["[tool.setuptools]<br/>packages.find"]
        WHERE["where=['.']"]
        INCLUDE["include=['qwen_asr*']"]
    end
    
    subgraph "Package Data"
        TYPED["py.typed<br/>Type hints marker"]
        DICT["**/*.dict<br/>Dictionary files"]
    end
    
    subgraph "Build Outputs"
        WHL["qwen_asr-0.0.4-py3-none-any.whl"]
        SDIST["qwen-asr-0.0.4.tar.gz"]
    end
    
    PYPROJECT --> SETUPTOOLS
    PYPROJECT --> WHEEL
    SETUPTOOLS --> FIND
    FIND --> WHERE
    FIND --> INCLUDE
    
    INCLUDE --> TYPED
    INCLUDE --> DICT
    
    SETUPTOOLS --> WHL
    SETUPTOOLS --> SDIST
```

The build system configuration is defined in [pyproject.toml:1-3]() and package discovery in [pyproject.toml:50-55]().

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:50-55]()

---

## Dependency Management

Dependencies are organized into core requirements and optional feature sets.

### Core Dependencies

The package requires the following core dependencies for basic ASR functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | 4.57.6 | Model loading, inference backend |
| `accelerate` | 1.12.0 | Distributed training, model loading |
| `qwen-omni-utils` | latest | Shared utilities across Qwen models |
| `librosa` | latest | Audio analysis and feature extraction |
| `soundfile` | latest | Audio file I/O operations |
| `sox` | latest | Audio format conversion |
| `nagisa` | 0.2.11 | Japanese text tokenization |
| `soynlp` | 0.0.493 | Korean text processing |
| `gradio` | latest | Web demo interface |
| `flask` | latest | Streaming demo server |
| `pytz` | latest | Timezone handling |

These dependencies are specified in [pyproject.toml:22-34]().

### Optional Dependencies

The vLLM backend is available as an optional dependency for high-performance inference:

```python
[project.optional-dependencies]
vllm = ["vllm==0.14.0"]
```

Install with: `pip install qwen-asr[vllm]`

**Sources:** [pyproject.toml:22-39]()

---

## CLI Entry Points

The package defines three command-line entry points that are automatically registered when the package is installed:

```mermaid
graph TB
    subgraph "pyproject.toml [project.scripts]"
        SCRIPTS["Entry point definitions"]
    end
    
    subgraph "CLI Commands"
        DEMO["qwen-asr-demo<br/>Gradio web interface"]
        STREAMING["qwen-asr-demo-streaming<br/>Flask streaming server"]
        SERVE["qwen-asr-serve<br/>vLLM API server"]
    end
    
    subgraph "Implementation Modules"
        DEMO_PY["qwen_asr.cli.demo:main"]
        STREAM_PY["qwen_asr.cli.demo_streaming:main"]
        SERVE_PY["qwen_asr.cli.serve:main"]
    end
    
    SCRIPTS --> DEMO
    SCRIPTS --> STREAMING
    SCRIPTS --> SERVE
    
    DEMO --> DEMO_PY
    STREAMING --> STREAM_PY
    SERVE --> SERVE_PY
```

Entry point mappings:
- `qwen-asr-demo` → `qwen_asr.cli.demo:main` ([pyproject.toml:46]())
- `qwen-asr-demo-streaming` → `qwen_asr.cli.demo_streaming:main` ([pyproject.toml:47]())
- `qwen-asr-serve` → `qwen_asr.cli.serve:main` ([pyproject.toml:48]())

These entry points are installed as executable commands when the package is installed, allowing users to run `qwen-asr-demo` directly from the command line without importing Python modules.

**Sources:** [pyproject.toml:45-48]()

---

## Distribution Control

The `MANIFEST.in` file controls which files are included in the source distribution (`.tar.gz` archive). This is critical for ensuring the package contains only necessary files while excluding development artifacts.

### Inclusion Rules

```mermaid
graph TB
    subgraph "Include Rules"
        PY["Python source<br/>*.py, *.pyi"]
        TYPED["Type marker<br/>py.typed"]
        DICT["Dictionary files<br/>*.dict"]
        META["Metadata files<br/>LICENSE, MANIFEST.in, pyproject.toml"]
    end
    
    subgraph "Exclusion Rules"
        ASSETS["assets/<br/>Documentation images"]
        EXAMPLES["examples/<br/>Example scripts"]
        FINETUNE["finetuning/<br/>Training scripts"]
        EGG["qwen_asr.egg-info/<br/>Build artifacts"]
    end
    
    subgraph "Source Distribution"
        SDIST["qwen-asr-0.0.4.tar.gz"]
    end
    
    PY --> SDIST
    TYPED --> SDIST
    DICT --> SDIST
    META --> SDIST
    
    ASSETS -.excluded.-> SDIST
    EXAMPLES -.excluded.-> SDIST
    FINETUNE -.excluded.-> SDIST
    EGG -.excluded.-> SDIST
```

The distribution rules are:

1. **Global exclusion**: Start with excluding everything ([MANIFEST.in:1]())
2. **Include qwen_asr**: Recursively include all Python files and dictionaries from `qwen_asr/` ([MANIFEST.in:3-4]())
3. **Include metadata**: License, manifest, and build configuration ([MANIFEST.in:6-8]())
4. **Prune directories**: Explicitly exclude documentation, examples, and training scripts ([MANIFEST.in:10-13]())

This ensures:
- Users get only runtime code, not development/example code
- Package size is minimized
- Build artifacts are excluded
- Type information is preserved for IDE support

**Sources:** [MANIFEST.in:1-13]()

---

## Development Environment Setup

### Version Control Exclusions

The `.gitignore` file defines patterns for files that should not be committed to version control:

| Pattern | Purpose |
|---------|---------|
| `__pycache__/`, `*.pyc` | Python bytecode cache |
| `build/`, `dist/` | Build output directories |
| `*.egg-info/` | Package metadata |
| `.idea/`, `.vscode/` | IDE configuration |
| `venv/`, `env/` | Virtual environments |

**Sources:** [.gitignore:1-24]()

### Installing in Development Mode

For active development, install the package in editable mode:

```bash
# Clone repository
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with optional dependencies
pip install -e .[vllm]
```

Editable mode (`-e` flag) creates a link to the source directory, so changes to the code are immediately reflected without reinstalling.

---

## Package Structure Mapping

The package follows a hierarchical structure with clear separation of concerns:

```mermaid
graph TB
    subgraph "qwen_asr/ Package"
        INIT["__init__.py<br/>Public API exports"]
        MAIN["__main__.py<br/>Package execution"]
        
        subgraph "core/"
            ASR_MODEL["Qwen3ASRModel<br/>Main ASR interface"]
            ALIGNER["Qwen3ForcedAligner<br/>Timestamp generation"]
            VLLM_DIR["vllm_backend/<br/>High-perf implementation"]
        end
        
        subgraph "cli/"
            DEMO["demo.py<br/>Gradio interface"]
            STREAM["demo_streaming.py<br/>Flask streaming"]
            SERVE["serve.py<br/>vLLM API server"]
        end
    end
    
    subgraph "Top-level Directories"
        EXAMPLES["examples/<br/>Usage examples<br/>[excluded from dist]"]
        FINETUNE["finetuning/<br/>Training scripts<br/>[excluded from dist]"]
        ASSETS["assets/<br/>Documentation<br/>[excluded from dist]"]
    end
    
    INIT --> ASR_MODEL
    INIT --> ALIGNER
    MAIN --> DEMO
    
    ASR_MODEL --> VLLM_DIR
```

Key organizational principles:
- `qwen_asr/` contains all runtime code ([pyproject.toml:51]())
- `core/` contains model implementations
- `cli/` contains command-line interface implementations
- Top-level directories (`examples/`, `finetuning/`, `assets/`) are excluded from distribution ([MANIFEST.in:10-13]())

For detailed information about the internal package organization, see [Package Structure](#10.1).

**Sources:** [pyproject.toml:50-52](), [MANIFEST.in:3-13]()

---

## Building the Package

### Build Process

To build distribution packages from source:

```bash
# Install build tools
pip install build

# Build wheel and source distribution
python -m build

# Output files in dist/:
# - qwen_asr-0.0.4-py3-none-any.whl (wheel)
# - qwen-asr-0.0.4.tar.gz (source distribution)
```

The build system is configured in [pyproject.toml:1-3]() and uses:
- `setuptools>=68` as the build backend
- `wheel` for creating binary distributions

### Build Verification

After building, verify the contents:

```bash
# Check wheel contents
unzip -l dist/qwen_asr-0.0.4-py3-none-any.whl

# Check source distribution
tar -tzf dist/qwen-asr-0.0.4.tar.gz
```

The source distribution should include only files specified in `MANIFEST.in`, while the wheel contains the installed package structure.

**Sources:** [pyproject.toml:1-3]()

---

## Testing Strategy

### Backend Testing

Test the package with both inference backends:

```bash
# Test transformers backend
python examples/run_asr_audio_url_transformers.py

# Test vLLM backend
python examples/run_asr_audio_url_vllm.py

# Test streaming
python examples/run_asr_streaming.py
```

### CLI Testing

Verify all three CLI entry points:

```bash
# Web demo
qwen-asr-demo --help
qwen-asr-demo --model-path Qwen/Qwen3-ASR-0.6B --backend vllm

# Streaming demo
qwen-asr-demo-streaming --help

# API server
qwen-asr-serve --help
qwen-asr-serve --model Qwen/Qwen3-ASR-0.6B
```

### Installation Testing

Test the package installation in a clean environment:

```bash
# Create test environment
python -m venv test_env
source test_env/bin/activate

# Install from built wheel
pip install dist/qwen_asr-0.0.4-py3-none-any.whl[vllm]

# Verify imports
python -c "from qwen_asr import Qwen3ASRModel; print('Success')"

# Verify CLI commands
which qwen-asr-demo
```

---

## Development Best Practices

### Code Organization

- Keep runtime code in `qwen_asr/` directory
- Place examples in `examples/` (excluded from distribution)
- Put training scripts in `finetuning/` (excluded from distribution)
- Store documentation assets in `assets/` (excluded from distribution)

### Dependency Management

- Pin critical dependencies (transformers, vllm) to specific versions for stability
- Use flexible version constraints for utilities (librosa, soundfile)
- Keep optional dependencies separate ([pyproject.toml:36-39]())

### Distribution Hygiene

- Update version in [pyproject.toml:7]() for each release
- Verify `MANIFEST.in` excludes development files
- Test installation in clean environment before release
- Ensure type hints are included via `py.typed` ([pyproject.toml:55]())

**Sources:** [pyproject.toml:7](), [pyproject.toml:22-39](), [pyproject.toml:55](), [MANIFEST.in:1-13]()

---

## Related Resources

For more detailed information on specific development topics:

- **Package internal structure**: See [Package Structure](#10.1) for detailed module organization
- **Source installation process**: See [Building from Source](#10.2) for step-by-step build instructions
- **Contribution workflow**: See [Contributing](#10.3) for guidelines on submitting changes
- **Fine-tuning development**: See [Fine-tuning](#8) for training pipeline development
- **Deployment testing**: See [Deployment](#9) for production environment testing

**Sources:** All sections reference [pyproject.toml](), [MANIFEST.in](), [.gitignore]()

---

