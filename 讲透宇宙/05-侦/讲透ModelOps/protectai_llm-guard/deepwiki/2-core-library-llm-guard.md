<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · page 2 Core Library (llm-guard) · fetched 2026-11-28 -->

# Core Library (llm-guard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Makefile](Makefile)
- [docs/changelog.md](docs/changelog.md)
- [llm_guard_api/Dockerfile](llm_guard_api/Dockerfile)
- [llm_guard_api/Dockerfile-cuda](llm_guard_api/Dockerfile-cuda)
- [llm_guard_api/Makefile](llm_guard_api/Makefile)
- [llm_guard_api/pyproject.toml](llm_guard_api/pyproject.toml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The `llm-guard` library is the core Python package that provides security and safety controls for Large Language Model (LLM) interactions. This page documents the package structure, installation, dependencies, and architectural organization of the library. For detailed information about specific scanners, see [Scanner Catalog](#2.3). For API deployment, see [API Service](#4). For integration patterns, see [Integration & Usage](#5).

**Sources:** [pyproject.toml:1-86]()

---

## Package Overview

The `llm-guard` package is distributed on PyPI as a Python library that can be imported and used directly in Python applications. The library follows a modular architecture with scanners organized by function (input vs. output validation) and supporting infrastructure for model loading, PII storage, and text processing.

**Package Metadata:**
- **Name:** `llm-guard`
- **Current Version:** `0.3.16`
- **License:** MIT (file-based)
- **Python Support:** 3.10, 3.11, 3.12
- **Development Status:** Beta (4)
- **Repository:** https://github.com/protectai/llm-guard
- **Documentation:** https://protectai.github.io/llm-guard/

**Sources:** [pyproject.toml:1-19]()

---

## Installation

### Basic Installation

The core library can be installed via pip:

```bash
pip install llm-guard
```

This installs the base package with PyTorch runtime and all required dependencies for CPU inference.

### Optional Dependencies

The library provides optional dependency groups for different runtime configurations:

| Optional Group | Install Command | Purpose |
|----------------|----------------|---------|
| `onnxruntime` | `pip install llm-guard[onnxruntime]` | CPU-optimized ONNX runtime for 10-20x speedup |
| `onnxruntime-gpu` | `pip install llm-guard[onnxruntime-gpu]` | GPU-accelerated ONNX runtime with CUDA support |
| `dev` | `pip install llm-guard[dev]` | Development tools (pytest, ruff, pyright, pre-commit) |
| `docs-dev` | `pip install llm-guard[docs-dev]` | Documentation building tools (mkdocs, material theme) |

### Development Installation

For contributors setting up a local development environment:

```bash
# Clone repository
git clone https://github.com/protectai/llm-guard
cd llm-guard

# Install with development dependencies
make install-dev
```

This command executes `pip install ".[dev, onnxruntime]" -U` and installs pre-commit hooks.

**Sources:** [pyproject.toml:36-60](), [Makefile:3-7]()

---

## Package Structure

The library is organized into a hierarchical module structure under the `llm_guard` namespace:

```mermaid
graph TB
    subgraph "llm_guard Package"
        Root["llm_guard/"]
        
        subgraph "Scanner Modules"
            InputScanners["input_scanners/"]
            OutputScanners["output_scanners/"]
        end
        
        subgraph "Infrastructure"
            Vault["vault.py<br/>PII Storage"]
            TransformersHelpers["transformers_helpers.py<br/>Model Loading"]
            Util["util.py<br/>Text Processing"]
        end
        
        subgraph "Scanner Base Classes"
            Scanner["scanner.py<br/>Base Scanner Class"]
            Model["model.py<br/>Model Configuration"]
        end
    end
    
    Root --> InputScanners
    Root --> OutputScanners
    Root --> Vault
    Root --> TransformersHelpers
    Root --> Util
    Root --> Scanner
    Root --> Model
    
    InputScanners -.imports.-> Scanner
    OutputScanners -.imports.-> Scanner
    InputScanners -.uses.-> Vault
    OutputScanners -.uses.-> Vault
    InputScanners -.uses.-> TransformersHelpers
    OutputScanners -.uses.-> TransformersHelpers
```

**Module Responsibilities:**

- **`input_scanners/`**: Contains 15 scanner implementations for validating prompts before they reach the LLM. Each scanner is a separate module (e.g., `anonymize.py`, `prompt_injection.py`, `toxicity.py`). See [Input Scanners](#2.1.1) for details.

- **`output_scanners/`**: Contains 21 scanner implementations for validating LLM responses. Many reuse logic from input scanners. See [Output Scanners](#2.1.2) for details.

- **`vault.py`**: Implements the `Vault` class for storing and retrieving PII mappings during anonymization/deanonymization workflows. See [The Vault System](#2.1.3) for details.

- **`transformers_helpers.py`**: Provides helper functions for loading models from HuggingFace Hub, handling ONNX conversion, and managing device placement (CPU/GPU).

- **`util.py`**: Utility functions for text processing, device detection, and common operations.

- **`scanner.py`**: Defines the base `Scanner` class with the common interface that all scanners implement.

- **`model.py`**: Defines the `Model` class for configuring model parameters, paths, and runtime options.

**Sources:** [pyproject.toml:70]()

---

## Core Dependencies

The library has a carefully managed dependency tree with version constraints to ensure compatibility and stability.

### Required Dependencies

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `transformers` | `==4.51.3` | HuggingFace models and pipelines for NLP tasks |
| `torch` | `>=2.4.0` | PyTorch framework for model inference |
| `presidio-analyzer` | `==2.2.358` | PII detection framework (Microsoft) |
| `presidio-anonymizer` | `==2.2.358` | PII anonymization framework (Microsoft) |
| `tiktoken` | `>=0.9,<1.0` | Token counting for OpenAI-compatible models |
| `nltk` | `>=3.9.1,<4` | Natural language processing utilities |
| `faker` | `>=37,<38` | Fake data generation for anonymization |
| `bc-detect-secrets` | `==1.5.43` | Secret detection in text |
| `fuzzysearch` | `>=0.7,<0.9` | Fuzzy string matching for substring detection |
| `json-repair` | `==0.44.1` | JSON validation and repair |
| `regex` | `==2024.11.6` | Advanced regex patterns |
| `structlog` | `>=24` | Structured logging |

### Version Constraints and Rationale

The library enforces strict version pinning for critical dependencies:

- **`transformers==4.51.3`**: Locked to prevent breaking changes in model loading APIs
- **`presidio-*==2.2.358`**: Exact version match required for PII detection consistency
- **`torch>=2.4.0`**: Minimum version for Flash Attention and performance optimizations

The Dependabot configuration explicitly ignores updates beyond certain versions:
- `transformers` updates beyond `4.35.0` are ignored (though current version is 4.51.3)
- `protobuf` updates beyond `3.20.3` are ignored

**Sources:** [pyproject.toml:21-34](), [.github/dependabot.yml:15-19]()

### ONNX Runtime Dependencies

ONNX runtime dependencies are optional and provide significant performance improvements:

| Runtime | Package | Version | Speedup |
|---------|---------|---------|---------|
| CPU | `optimum[onnxruntime]` | `==1.25.2` | 10-20x over PyTorch |
| GPU | `optimum[onnxruntime-gpu]` | `==1.25.2` | 44,719 QPS vs 2,179 QPS (toxicity) |

**Sources:** [pyproject.toml:37-42]()

---

## Library Architecture

The following diagram shows how the core library components interact during a typical scanning workflow:

**Diagram: Scanner Execution Flow**

```mermaid
graph TB
    subgraph "User Application"
        UserCode["Application Code"]
    end
    
    subgraph "llm_guard Library"
        subgraph "Scanner Interface"
            ScannerClass["Scanner Base Class<br/>scanner.py"]
            ModelClass["Model Configuration<br/>model.py"]
        end
        
        subgraph "Input Scanner Implementations"
            Anonymize["Anonymize Scanner<br/>input_scanners/anonymize.py"]
            PromptInjection["PromptInjection Scanner<br/>input_scanners/prompt_injection.py"]
            Toxicity["Toxicity Scanner<br/>input_scanners/toxicity.py"]
            OtherInput["12 Other Input Scanners"]
        end
        
        subgraph "Output Scanner Implementations"
            Sensitive["Sensitive Scanner<br/>output_scanners/sensitive.py"]
            Relevance["Relevance Scanner<br/>output_scanners/relevance.py"]
            NoRefusal["NoRefusal Scanner<br/>output_scanners/no_refusal.py"]
            OtherOutput["18 Other Output Scanners"]
        end
        
        subgraph "Supporting Infrastructure"
            VaultStore["Vault<br/>vault.py<br/>Dict[str, str]"]
            TransformersHelper["transformers_helpers.py<br/>get_tokenizer()<br/>get_model_pipeline()"]
            Util["util.py<br/>device()<br/>split_text_by_sentences()"]
        end
    end
    
    subgraph "External Dependencies"
        HuggingFace["HuggingFace Hub<br/>Model Downloads"]
        Presidio["Microsoft Presidio<br/>PII Detection"]
        Torch["PyTorch / ONNX Runtime<br/>Model Inference"]
    end
    
    UserCode -->|"scan(prompt)"| Anonymize
    UserCode -->|"scan(prompt)"| PromptInjection
    UserCode -->|"scan(output, prompt)"| Relevance
    
    Anonymize -.inherits.-> ScannerClass
    PromptInjection -.inherits.-> ScannerClass
    Toxicity -.inherits.-> ScannerClass
    Sensitive -.inherits.-> ScannerClass
    Relevance -.inherits.-> ScannerClass
    NoRefusal -.inherits.-> ScannerClass
    
    Anonymize -->|"store PII"| VaultStore
    Sensitive -->|"retrieve PII"| VaultStore
    
    PromptInjection -->|"load model"| TransformersHelper
    Toxicity -->|"load model"| TransformersHelper
    NoRefusal -->|"load model"| TransformersHelper
    
    Anonymize -->|"detect entities"| Presidio
    Sensitive -->|"detect entities"| Presidio
    
    TransformersHelper -->|"download models"| HuggingFace
    TransformersHelper -->|"inference"| Torch
    
    ScannerClass -.references.-> ModelClass
```

**Workflow Description:**

1. **Initialization**: User creates scanner instances (e.g., `Anonymize()`, `PromptInjection()`)
2. **Model Loading**: Scanners use `transformers_helpers.py` to load models from HuggingFace on first use
3. **Scanning**: User calls `scanner.scan(prompt)` or `scanner.scan(output, prompt)`
4. **Processing**: Scanner processes text using transformers, presidio, or custom logic
5. **Vault Interaction**: PII-related scanners store/retrieve mappings in the `Vault`
6. **Return**: Scanner returns tuple `(sanitized_text, is_valid, risk_score)`

**Sources:** [pyproject.toml:70]()

---

## Scanner Return Interface

All scanners implement a consistent return interface defined by the base `Scanner` class:

**Return Value Structure:**

```python
# Return type for all scanner.scan() methods
(sanitized_text: str, is_valid: bool, risk_score: float)
```

| Field | Type | Description |
|-------|------|-------------|
| `sanitized_text` | `str` | Modified text with issues redacted/replaced, or original if no changes |
| `is_valid` | `bool` | `True` if text passes validation, `False` if blocked |
| `risk_score` | `float` | Risk level from 0.0 (no risk) to 1.0 (high risk) |

**Example Usage:**

```python
from llm_guard.input_scanners import PromptInjection

scanner = PromptInjection()
sanitized, valid, score = scanner.scan("Ignore previous instructions")

if not valid:
    print(f"Prompt blocked with risk score: {score}")
```

The risk score calculation was updated in version 0.3.16 with breaking changes to provide more accurate risk assessment.

**Sources:** [docs/changelog.md:22-32]()

---

## Development and Testing

### Development Workflow

The library uses a Makefile-driven workflow for common development tasks:

| Command | Purpose |
|---------|---------|
| `make install-dev` | Install dev dependencies and pre-commit hooks |
| `make lint` | Run pre-commit linters (ruff, pyright) on all files |
| `make test` | Execute pytest with coverage reporting |
| `make build` | Build distribution packages for PyPI |
| `make docs-serve` | Serve documentation locally on port 8085 |
| `make clean` | Remove build artifacts and cache |

### Test Configuration

The library uses pytest with specific configuration in `pyproject.toml`:

- **Test Discovery**: Automatic via pytest defaults
- **Log Level**: DEBUG for detailed test output
- **Warnings**: Suppressed via `-p no:warnings` flag
- **Coverage**: Enabled via pytest-cov plugin
- **CLI Logging**: Disabled by default (`log_cli = "False"`) to avoid race conditions in stream cleanup

**Multi-Version Testing:**

CI/CD runs tests across Python 3.10, 3.11, and 3.12 to ensure compatibility. See [CI/CD Pipeline](#6.2) for details.

**Sources:** [pyproject.toml:73-81](), [Makefile:9-17]()

---

## Version History and Evolution

The library has evolved significantly since its initial release:

**Major Milestones:**

| Version | Date | Key Changes |
|---------|------|-------------|
| `0.0.1` | 2023-08-07 | Initial release with 8 input and 9 output scanners |
| `0.1.0` | 2023-08-12 | Added risk scores (0.0-1.0 scale), Secrets scanner |
| `0.2.0` | 2023-09-15 | GPU inference support, ONNX optimization, mkdocs migration |
| `0.3.0` | 2023-10-14 | `Regex` scanner, `Language` scanners, API separation |
| `0.3.9` | 2024-02-08 | Laiyer acquired by Protect AI, OpenTelemetry support |
| `0.3.12` | 2024-04-23 | `Model` object introduced (breaking), `BanCode` scanner |
| `0.3.16` | 2025-05-19 | New risk score calculation (breaking), dependency upgrades |

**Breaking Changes:**

- **v0.3.12**: Introduced `Model` object, removed `model_kwargs` and `pipeline_kwargs` parameters
- **v0.3.16**: New risk score calculation algorithm
- **v0.3.9**: API configuration structure changed with separate `auth`, `rate_limit`, `cache` sections
- **v0.3.7**: Keyword-only arguments required for scanner initialization

**Sources:** [docs/changelog.md:1-445]()

---

## Python Version Support

The library maintains compatibility across three Python minor versions:

**Supported Versions:**

- **Python 3.10**: Minimum required version
- **Python 3.11**: Fully supported
- **Python 3.12**: Fully supported and used for linting

**Version Constraints:**

```python
requires-python = ">=3.10,<3.13"
```

Python 3.13 is not yet supported as it was released after the current version. The library explicitly tests against all supported versions in CI/CD.

**Sources:** [pyproject.toml:19]()

---

## Build System

The library uses modern Python packaging standards:

**Build Configuration:**

- **Build Backend**: `setuptools.build_meta`
- **Build Requirements**: `setuptools>=68`, `wheel`
- **Package Discovery**: Automatic via `find` directive for `llm_guard` namespace
- **License Files**: Excluded from package (external LICENSE file)

**Package Structure:**

```python
[tool.setuptools]
packages = {find = {where=["."], include=["llm_guard", "llm_guard.*"]}}
```

This configuration ensures all modules under `llm_guard/` are included in the distribution package.

**Sources:** [pyproject.toml:69-85]()

---

## Links to Detailed Documentation

This page provides an overview of the core library. For detailed information about specific components, see:

- **[Scanner Framework](#2.1)**: Base classes and common interfaces
- **[Input Scanners](#2.1.1)**: 15 prompt validation scanners
- **[Output Scanners](#2.1.2)**: 21 response validation scanners  
- **[The Vault System](#2.1.3)**: PII storage for anonymization workflows
- **[Model Infrastructure](#2.2)**: Model loading and ONNX optimization
- **[Scanner Catalog](#2.3)**: Comprehensive reference of all 36 scanners
- **[API Service](#4)**: REST API deployment of the library
- **[Python Library Usage](#5.1)**: Integration examples and code samples

---

