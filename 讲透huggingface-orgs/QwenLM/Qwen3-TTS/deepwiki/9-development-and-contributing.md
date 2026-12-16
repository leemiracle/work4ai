<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 9 Development and Contributing · fetched 2026-11-18 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.DS_Store](.github/.DS_Store)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development workflow and contribution process for the Qwen3-TTS project. It covers the package structure, development environment setup, contribution guidelines, and automated workflows that support the project's maintenance and growth.

For detailed package organization and module structure, see [Package Structure](#9.1). For step-by-step development environment configuration, see [Development Setup](#9.2). For specific contribution procedures and guidelines, see [Contributing Guidelines](#9.3). For information about continuous integration and automated processes, see [CI/CD and Automation](#9.4).

## Project Overview

The Qwen3-TTS project is organized as a Python package distributed through PyPI and hosted on GitHub. The repository contains the core TTS models, tokenizers, training infrastructure, CLI tools, and documentation. The project follows standard Python packaging conventions and uses GitHub for version control, issue tracking, and automated workflows.

### Package Distribution

The project is packaged and distributed as `qwen-tts` through the Python Package Index (PyPI). The package configuration is defined in [pyproject.toml:1-46]() using the PEP 517/518 build system specification.

**Key Package Metadata:**

| Property | Value |
|----------|-------|
| Package Name | `qwen-tts` |
| Current Version | `0.1.1` |
| Python Requirement | `>=3.9` |
| License | Apache-2.0 |
| Build System | `setuptools>=68` |
| Repository | https://github.com/Qwen/Qwen3-TTS |

The package supports Python versions 3.9 through 3.13, as specified in [pyproject.toml:11-18]().

**Sources:** [pyproject.toml:1-46]()

### Core Dependencies

The package has several key dependencies that enable its functionality:

**Dependency Graph**
```mermaid
graph TB
    subgraph "Package: qwen-tts"
        QTT["qwen_tts<br/>package"]
    end
    
    subgraph "Model & Training Dependencies"
        TF["transformers==4.57.3"]
        ACC["accelerate==1.12.0"]
        EINOPS["einops"]
    end
    
    subgraph "Audio Processing Dependencies"
        LIB["librosa"]
        TORCH_AUD["torchaudio"]
        SF["soundfile"]
        SOX["sox"]
    end
    
    subgraph "Inference & UI Dependencies"
        ONNX["onnxruntime"]
        GRAD["gradio"]
    end
    
    QTT --> TF
    QTT --> ACC
    QTT --> EINOPS
    QTT --> LIB
    QTT --> TORCH_AUD
    QTT --> SF
    QTT --> SOX
    QTT --> ONNX
    QTT --> GRAD
```

**Dependency Categories:**

1. **Model & Training**: `transformers` (4.57.3) for model architecture, `accelerate` (1.12.0) for distributed training, `einops` for tensor operations.
2. **Audio Processing**: `librosa`, `torchaudio`, `soundfile`, `sox` for audio manipulation and I/O.
3. **Inference & UI**: `onnxruntime` for ONNX model execution, `gradio` for web interface.

The specific version pin on `transformers` (4.57.3) ensures compatibility with the model architecture defined in the codebase.

**Sources:** [pyproject.toml:22-32]()

## Package Entry Points

The package provides a command-line tool for running demonstrations and interactive sessions. This entry point is defined in the package configuration and registered during installation.

**CLI Entry Point Flow**
```mermaid
graph LR
    subgraph "Installation"
        PIP["pip install qwen-tts"]
    end
    
    subgraph "Entry Point Registration"
        SETUP["[project.scripts]<br/>pyproject.toml:38-39"]
        ENTRY["qwen-tts-demo"]
    end
    
    subgraph "Code Implementation"
        MODULE["qwen_tts.cli.demo"]
        MAIN["main() function"]
    end
    
    subgraph "Execution"
        CMD["$ qwen-tts-demo<br/>command line"]
    end
    
    PIP --> SETUP
    SETUP --> ENTRY
    ENTRY --> MODULE
    MODULE --> MAIN
    ENTRY --> CMD
```

**Command-Line Tool:**

- **Entry Point Name**: `qwen-tts-demo`
- **Module Path**: `qwen_tts.cli.demo`
- **Function**: `main()`
- **Configuration**: [pyproject.toml:38-39]()

When users install the `qwen-tts` package, the `qwen-tts-demo` command becomes available in their shell environment, allowing them to launch the Gradio web interface for interactive TTS generation. For details on the demo interface and its features, see [CLI and Web Demo](#7).

**Sources:** [pyproject.toml:38-39]()

## Development Areas

The Qwen3-TTS project supports contributions across multiple areas, each with distinct technical requirements and workflows:

**Code Entity Mapping**
```mermaid
graph TB
    subgraph "Core Development Areas"
        MODELS["Model Development<br/>modeling_qwen3_tts.py<br/>Qwen3TTSForConditionalGeneration"]
        TOKENIZERS["Tokenizer Development<br/>qwen3_tts_tokenizer.py<br/>Qwen3TTSTokenizer"]
        TRAINING["Training Infrastructure<br/>finetuning/sft_12hz.py<br/>finetuning/dataset.py"]
    end
    
    subgraph "User-Facing Components"
        API["Python API<br/>qwen3_tts_model.py<br/>Qwen3TTSModel"]
        CLI["CLI & Web UI<br/>qwen_tts.cli.demo:main<br/>Gradio interface"]
    end
    
    subgraph "Infrastructure & Tooling"
        BUILD["Package Configuration<br/>pyproject.toml"]
        DOCS["Documentation<br/>README.md<br/>Wiki pages"]
        ISSUES["Issue Management<br/>.github/ISSUE_TEMPLATE/"]
    end
    
    MODELS --> API
    TOKENIZERS --> API
    TRAINING --> API
    API --> CLI
    BUILD --> MODELS
    BUILD --> TOKENIZERS
    BUILD --> API
    BUILD --> CLI
```

**Contribution Categories:**

| Area | Focus | Key Files |
|------|-------|-----------|
| **Model Architecture** | TTS model components, speaker encoding | `modeling_qwen3_tts.py` |
| **Tokenizer Systems** | Audio encoding/decoding, codec development | `qwen3_tts_tokenizer.py` |
| **Training & Fine-tuning** | Data preparation, training scripts, loss functions | `finetuning/sft_12hz.py`, `finetuning/dataset.py`, `finetuning/prepare_data.py` |
| **Python API** | High-level interfaces for generation | `qwen3_tts_model.py`, `qwen3_tts_tokenizer.py` |
| **CLI & Web UI** | User interface, demo applications | `qwen_tts/cli/demo.py` |
| **Documentation** | Technical documentation, examples, guides | `README.md`, wiki pages |
| **Infrastructure** | Packaging, dependencies, automation | `pyproject.toml`, `.github/` |

**Sources:** [pyproject.toml:41-46]()

## Package Structure

The package follows a modular organization with clear separation between layers:

**Module Hierarchy**
```mermaid
graph TB
    subgraph "qwen_tts Package Root"
        INIT["__init__.py"]
        TYPED["py.typed<br/>Type hints marker"]
        NPZ["**/*.npz<br/>Embedded data files"]
    end
    
    subgraph "High-Level APIs"
        MODEL_API["qwen3_tts_model.py<br/>Qwen3TTSModel"]
        TOK_API["qwen3_tts_tokenizer.py<br/>Qwen3TTSTokenizer"]
    end
    
    subgraph "Core Model Components"
        MODELING["modeling_qwen3_tts.py<br/>Qwen3TTSForConditionalGeneration"]
        CONFIG["configuration_qwen3_tts.py<br/>Qwen3TTSConfig"]
    end
    
    subgraph "CLI Layer"
        DEMO["cli/demo.py<br/>main()"]
    end
    
    INIT --> MODEL_API
    INIT --> TOK_API
    MODEL_API --> MODELING
    MODELING --> CONFIG
```

The package structure is configured in [pyproject.toml:41-46]() using the `find` directive to automatically discover all `qwen_tts*` packages. Package data includes:

- **`py.typed`**: Marker file indicating the package supports type hints [pyproject.toml:46]().
- **`**/*.npz`**: NumPy compressed archives containing model artifacts or data files [pyproject.toml:46]().

For a detailed breakdown of the package organization, module responsibilities, and internal structure, see [Package Structure](#9.1).

**Sources:** [pyproject.toml:41-46]()

## Contributing Workflow

The standard contribution workflow follows GitHub's pull request model with specific requirements for different types of contributions:

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub Repository
    participant IT as Issue Tracker
    participant CI as CI/CD Workflows
    participant M as Maintainers
    
    Note over C,M: Bug Reports & Feature Requests
    C->>IT: Open issue using template
    IT->>M: Issue notification
    M->>IT: Triage & label
    
    Note over C,M: Code Contributions
    C->>C: Fork repository
    C->>C: Create feature branch
    C->>C: Implement changes
    C->>C: Test locally
    C->>GH: Submit pull request
    GH->>CI: Trigger automated checks
    CI->>GH: Report status
    M->>GH: Review code
    M->>C: Request changes (if needed)
    C->>GH: Update pull request
    M->>GH: Approve & merge
```

### Issue Reporting

The project uses structured issue templates to ensure consistent and actionable bug reports. The bug report template is defined in [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]().

**Issue Template Structure:**

1. **Description**: Problem statement and context [.github/ISSUE_TEMPLATE/bug_report.yml:35-41]().
2. **Reproduction**: Minimal reproducible code [.github/ISSUE_TEMPLATE/bug_report.yml:43-49]().
3. **Logs**: Error messages and stack traces [.github/ISSUE_TEMPLATE/bug_report.yml:51-59]().
4. **Environment Information**: System details, versions, GPU info [.github/ISSUE_TEMPLATE/bug_report.yml:61-67]().
5. **Known Issue Check**: Verification against existing documentation [.github/ISSUE_TEMPLATE/bug_report.yml:69-73]().

**Issue Guidelines:**

The template emphasizes several key requirements [.github/ISSUE_TEMPLATE/bug_report.yml:4-34]():

| Guideline | Requirement |
|-----------|-------------|
| **Language** | Use English for global accessibility |
| **Title Format** | Include model ID (e.g., `Qwen3-TTS-12Hz-1.7B-CustomVoice`) and framework |
| **Reproducibility** | Provide self-contained code snippets with environment details |
| **Scope** | One issue per report; open separate issues for multiple bugs |
| **Precision** | Include only necessary context and code |

The template also clarifies that the repository is for open-weight models; API services and closed-source variants should be directed to Alibaba Cloud support [.github/ISSUE_TEMPLATE/bug_report.yml:32-33]().

For detailed information on the contribution process and guidelines, see [Contributing Guidelines](#9.3).

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

## Build System

The package uses a modern Python build system based on PEP 517/518 standards:

**Build Pipeline**
```mermaid
graph LR
    subgraph "Build Configuration"
        BUILD_SYS["[build-system]<br/>pyproject.toml:1-3"]
        REQUIRES["requires:<br/>setuptools>=68<br/>wheel"]
        BACKEND["build-backend:<br/>setuptools.build_meta"]
    end
    
    subgraph "Package Configuration"
        PROJECT["[project]<br/>pyproject.toml:5-32"]
        METADATA["name, version,<br/>description, readme,<br/>license, authors"]
        DEPS["dependencies:<br/>transformers, accelerate,<br/>gradio, librosa, etc."]
    end
    
    subgraph "Build Process"
        SOURCE["Source Code<br/>qwen_tts/"]
        BUILD["python -m build"]
        WHEEL["qwen_tts-0.1.1-py3-none-any.whl"]
        INSTALL["pip install qwen-tts"]
    end
    
    BUILD_SYS --> REQUIRES
    BUILD_SYS --> BACKEND
    PROJECT --> METADATA
    PROJECT --> DEPS
    
    REQUIRES --> BUILD
    BACKEND --> BUILD
    SOURCE --> BUILD
    BUILD --> WHEEL
    WHEEL --> INSTALL
```

**Build System Components:**

- **Build Tool**: `setuptools>=68` with `wheel` [pyproject.toml:2]().
- **Build Backend**: `setuptools.build_meta` [pyproject.toml:3]().
- **Package Discovery**: Automatic package finding in current directory, including all `qwen_tts*` packages [pyproject.toml:42]().
- **Package Data**: Type hints marker (`py.typed`) and NumPy archives (`**/*.npz`) [pyproject.toml:46]().

For detailed development setup instructions, including environment configuration and testing procedures, see [Development Setup](#9.2).

**Sources:** [pyproject.toml:1-46]()

## Getting Involved

Contributors can get involved in several ways depending on their interests and expertise:

| Contribution Type | Starting Point | Documentation |
|-------------------|----------------|---------------|
| **Bug Reports** | Use issue template at `.github/ISSUE_TEMPLATE/bug_report.yml` | [Contributing Guidelines](#9.3) |
| **Feature Requests** | Open issue with detailed use case | [Contributing Guidelines](#9.3) |
| **Code Contributions** | Fork repository, create branch, submit PR | [Development Setup](#9.2) |
| **Documentation** | Edit wiki pages or README.md | [Development Setup](#9.2) |
| **Model Fine-tuning** | Follow data preparation and training guides | [Fine-tuning Guide](#6) |

**Next Steps:**

1. Review [Package Structure](#9.1) to understand the codebase organization.
2. Follow [Development Setup](#9.2) to configure your local environment.
3. Read [Contributing Guidelines](#9.3) for submission requirements.
4. Check [CI/CD and Automation](#9.4) to understand automated workflows.

**Sources:** [pyproject.toml:1-46](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

---

