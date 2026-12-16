<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 7 Reference · fetched 2026-11-22 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This document provides reference materials for the Few-NERD system, including licensing information, security policies, and development setup guidance. This material is intended for developers contributing to or deploying the Few-NERD codebase.

For information about system architecture and core components, see [Overview](#1). For training and evaluation procedures, see [Training and Evaluation](#6).

## License and Security

### Apache 2.0 License

The Few-NERD system is distributed under the Apache License, Version 2.0. This license permits use, reproduction, and distribution of the work with proper attribution, while providing patent protection and disclaiming warranties.

Key license terms include:
- **Redistribution**: You may reproduce and distribute copies in any medium, with or without modifications
- **Attribution**: You must retain copyright, patent, trademark, and attribution notices
- **Patent Grant**: Contributors grant patent licenses for their contributions
- **Disclaimer**: The work is provided "AS IS" without warranties of any kind

The complete license text is available in [`LICENSE`](LICENSE:1-202)().

### Security Policy

The project maintains a security policy for handling vulnerability reports. Currently supported versions for security updates are:

| Version | Supported |
|---------|-----------|
| 5.1.x   | ✅ |
| 5.0.x   | ❌ |
| 4.0.x   | ✅ |
| < 4.0   | ❌ |

Security vulnerabilities should be reported through the established channels as outlined in the security policy. The policy provides guidance on where to report vulnerabilities, expected response times, and the process for handling accepted or declined reports.

**Sources:** [`SECURITY.md`](SECURITY.md:1-22)(), [`LICENSE`](LICENSE:1-202)()

## Development Setup

### Version Control Configuration

The project uses Git for version control with comprehensive ignore patterns to exclude development artifacts and sensitive files. The `.gitignore` configuration manages several categories of exclusions:

```mermaid
graph TD
    subgraph "Version Control Management"
        GITIGNORE[".gitignore"]
        CUSTOM["Custom Exclusions"]
        PYTHON["Python Standard"]
        TOOLS["Development Tools"]
        DATA["Data Files"]
    end
    
    subgraph "Custom Project Exclusions"
        LOGS["*.log files"]
        CHECKPOINTS["checkpoint/ directory"]
        APEX["apex directory"]
        SLURM["*.slurm files"]
        DEPRECATED["*deprecated.py files"]
        OUTPUT["output/ directory"]
        DATADIR["data/* (except labels.txt)"]
        IGNORE["*ignore.py files"]
    end
    
    subgraph "Python Environment"
        PYCACHE["__pycache__/ directories"]
        PYCOMPILED["*.py[cod] files"]
        VENV["Virtual environments"]
        EGGS["*.egg-info/ directories"]
        COVERAGE["Coverage reports"]
    end
    
    subgraph "Development Tools"
        VSCODE[".vscode directory"]
        JUPYTER[".ipynb_checkpoints"]
        MYPY[".mypy_cache/"]
        PYTEST[".pytest_cache/"]
    end
    
    GITIGNORE --> CUSTOM
    GITIGNORE --> PYTHON
    GITIGNORE --> TOOLS
    GITIGNORE --> DATA
    
    CUSTOM --> LOGS
    CUSTOM --> CHECKPOINTS
    CUSTOM --> APEX
    CUSTOM --> SLURM
    CUSTOM --> DEPRECATED
    CUSTOM --> OUTPUT
    CUSTOM --> DATADIR
    CUSTOM --> IGNORE
    
    PYTHON --> PYCACHE
    PYTHON --> PYCOMPILED
    PYTHON --> VENV
    PYTHON --> EGGS
    PYTHON --> COVERAGE
    
    TOOLS --> VSCODE
    TOOLS --> JUPYTER
    TOOLS --> MYPY
    TOOLS --> PYTEST
```

### Development Environment Exclusions

The `.gitignore` file contains both standard Python exclusions and project-specific patterns:

**Project-Specific Exclusions:**
- `checkpoint/` - Model checkpoints and training state
- `data/*` - Dataset files (except `data/labels.txt`)
- `output/` - Generated output files
- `*.log` - Log files from training runs
- `*.slurm` - SLURM job files
- `apex` - NVIDIA Apex installation directory
- `*deprecated.py` - Deprecated code files
- `*ignore.py` - Temporary or ignored Python files

**Standard Python Exclusions:**
- `__pycache__/` and `*.py[cod]` - Python bytecode
- Virtual environment directories (`venv/`, `env/`, etc.)
- Package build artifacts (`build/`, `dist/`, `*.egg-info/`)
- Testing and coverage reports (`htmlcov/`, `.coverage`, `.pytest_cache/`)
- Documentation builds (`docs/_build/`)

### Development Workflow Structure

```mermaid
graph LR
    subgraph "Development Files"
        SOURCE["Source Code"]
        TESTS["Tests"]
        DOCS["Documentation"]
        CONFIG["Configuration"]
    end
    
    subgraph "Generated Artifacts"
        CHECKPOINTS["Model Checkpoints"]
        LOGS["Training Logs"]
        OUTPUT["Generated Output"]
        CACHE["Cache Files"]
    end
    
    subgraph "Version Control"
        TRACKED["Tracked Files"]
        IGNORED["Ignored Files"]
    end
    
    subgraph "Environment"
        VENV["Virtual Environment"]
        PACKAGES["Installed Packages"]
        APEX_INSTALL["APEX Installation"]
    end
    
    SOURCE --> TRACKED
    TESTS --> TRACKED
    DOCS --> TRACKED
    CONFIG --> TRACKED
    
    CHECKPOINTS --> IGNORED
    LOGS --> IGNORED
    OUTPUT --> IGNORED
    CACHE --> IGNORED
    
    VENV --> IGNORED
    PACKAGES --> IGNORED
    APEX_INSTALL --> IGNORED
    
    TRACKED --> VERSION_CONTROL["Git Repository"]
    IGNORED --> LOCAL_ONLY["Local Development"]
```

### File Organization Guidelines

The ignore patterns reflect the project's file organization strategy:

1. **Source Code**: All Python source files are tracked except those marked as deprecated or explicitly ignored
2. **Data Management**: Dataset files are excluded from version control due to size, with only the label definitions (`data/labels.txt`) being tracked
3. **Model Artifacts**: Training checkpoints and output files are excluded as they are generated during execution
4. **Development Tools**: IDE configurations and development tool caches are excluded to prevent conflicts between different development environments
5. **Execution Artifacts**: Log files, SLURM job files, and other execution artifacts are excluded as they are environment-specific

**Sources:** [`.gitignore`](gitignore:1-154)()

---

