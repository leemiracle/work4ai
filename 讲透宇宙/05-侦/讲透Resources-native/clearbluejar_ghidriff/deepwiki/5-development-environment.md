<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 5 Development Environment · fetched 2026-11-16 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)

</details>



This document provides a comprehensive guide for setting up a development environment for contributing to ghidriff. It covers the DevContainer-based development setup, VS Code integration, and the automated environment initialization process.

For specific DevContainer configuration details, see [DevContainer Setup](#5.1). For VS Code-specific settings and debugging configuration, see [VS Code Configuration](#5.2).

## Purpose and Scope

The ghidriff development environment is designed to provide a consistent, reproducible setup across different development machines. The environment includes:

- Pre-configured Ghidra installation with Python integration
- Python virtual environment with required dependencies
- Code quality tools (linting, formatting)
- Ghidra type stubs for IDE autocomplete
- Test data and PyGhidra initialization

## Development Environment Architecture

The development environment is built around a DevContainer that provides all necessary tools and dependencies in a containerized environment.

### DevContainer Infrastructure

```mermaid
graph TB
    subgraph "Base Container"
        BASE_IMG["ghcr.io/clearbluejar/ghidra-python:11.3.2ghidra3.12python-bookworm"]
        GHIDRA_INSTALL["$GHIDRA_INSTALL_DIR<br/>Ghidra Installation"]
        PYTHON_RUNTIME["Python 3.12<br/>Runtime Environment"]
        
        BASE_IMG --> GHIDRA_INSTALL
        BASE_IMG --> PYTHON_RUNTIME
    end
    
    subgraph "Development Workspace"
        WORKSPACE_FOLDER["${workspaceFolder}<br/>ghidriff Source"]
        VENV[".env/<br/>Python Virtual Environment"]
        TEST_DATA["tests/data/<br/>ghidriff-test-data Repository"]
        
        WORKSPACE_FOLDER --> VENV
        WORKSPACE_FOLDER --> TEST_DATA
    end
    
    subgraph "VS Code Integration"
        DEVCONTAINER_JSON[".devcontainer/devcontainer.json<br/>Container Configuration"]
        POST_CREATE_SH[".devcontainer/post-create.sh<br/>Setup Script"]
        VSCODE_SETTINGS["VS Code Settings<br/>Python, Linting, Formatting"]
        
        DEVCONTAINER_JSON --> POST_CREATE_SH
        DEVCONTAINER_JSON --> VSCODE_SETTINGS
    end
    
    POST_CREATE_SH --> VENV
    POST_CREATE_SH --> TEST_DATA
    VSCODE_SETTINGS --> VENV
```

**Sources:** [.devcontainer/devcontainer.json:1-54](), [.devcontainer/post-create.sh:1-51]()

### Environment Setup Process

The development environment initialization follows a structured sequence to ensure all components are properly configured.

```mermaid
flowchart TD
    START["DevContainer Startup"]
    
    subgraph "Container Initialization"
        LOAD_IMAGE["Load ghidra-python Image<br/>ghcr.io/clearbluejar/ghidra-python:11.3.2ghidra3.12python-bookworm"]
        MOUNT_WORKSPACE["Mount Workspace<br/>${workspaceFolder}"]
        SET_USER["Set Remote User<br/>vscode"]
    end
    
    subgraph "Post-Create Script Execution"
        CREATE_VENV["python3 -m venv .env<br/>Create Virtual Environment"]
        UPGRADE_PIP["pip install --upgrade pip<br/>Upgrade Package Manager"]
        INSTALL_STUBS["pip install ghidra-stubs<br/>Install Type Stubs"]
        CHECK_ARCH["uname -a | grep -q 'aarch64'<br/>Check ARM64 Architecture"]
        BUILD_NATIVES["$GHIDRA_INSTALL_DIR/support/buildNatives<br/>Build Native Binaries (ARM64)"]
        INSTALL_PACKAGE["pip install -e '.[testing]'<br/>Install Development Package"]
        CLONE_TEST_DATA["git clone ghidriff-test-data<br/>Clone Test Repository"]
        INIT_PYGHIDRA["python tests/init_pyghidra.py<br/>Initialize PyGhidra"]
    end
    
    subgraph "VS Code Configuration"
        PYTHON_INTERPRETER["python.defaultInterpreterPath<br/>/usr/local/bin/python"]
        LINTING_CONFIG["python.linting.enabled<br/>flake8, pylint, autopep8"]
        STUB_PATHS["python.analysis.stubPath<br/>ghidra-stubs/"]
        EXTENSIONS["Install Extensions<br/>ms-python.python, ms-python.vscode-pylance"]
    end
    
    START --> LOAD_IMAGE
    LOAD_IMAGE --> MOUNT_WORKSPACE
    MOUNT_WORKSPACE --> SET_USER
    SET_USER --> CREATE_VENV
    
    CREATE_VENV --> UPGRADE_PIP
    UPGRADE_PIP --> INSTALL_STUBS
    INSTALL_STUBS --> CHECK_ARCH
    CHECK_ARCH --> BUILD_NATIVES
    BUILD_NATIVES --> INSTALL_PACKAGE
    INSTALL_PACKAGE --> CLONE_TEST_DATA
    CLONE_TEST_DATA --> INIT_PYGHIDRA
    
    INIT_PYGHIDRA --> PYTHON_INTERPRETER
    PYTHON_INTERPRETER --> LINTING_CONFIG
    LINTING_CONFIG --> STUB_PATHS
    STUB_PATHS --> EXTENSIONS
```

**Sources:** [.devcontainer/post-create.sh:1-51](), [.devcontainer/devcontainer.json:47-50]()

## Development Dependencies

The development environment includes specific Python packages and tools for ghidriff development:

| Component | Purpose | Installation Method |
|-----------|---------|-------------------|
| `ghidra-stubs` | Type hints and autocomplete for Ghidra APIs | `pip install ghidra-stubs` |
| `ghidriff[testing]` | Development package with test dependencies | `pip install -e ".[testing]"` |
| `ghidriff-test-data` | Test binary samples and fixtures | `git clone` from separate repository |
| Native binaries | ARM64 Ghidra native libraries | `buildNatives` or `gradle buildNatives` |

**Sources:** [.devcontainer/post-create.sh:9-25]()

## Code Quality Tools

The development environment includes pre-configured code quality tools integrated with VS Code:

### Python Tooling Configuration

```mermaid
graph LR
    subgraph "Linting Tools"
        FLAKE8["/usr/local/py-utils/bin/flake8<br/>Style Guide Enforcement"]
        PYLINT["/usr/local/py-utils/bin/pylint<br/>Static Analysis"]
        MYPY["/usr/local/py-utils/bin/mypy<br/>Type Checking"]
    end
    
    subgraph "Formatting Tools"
        AUTOPEP8["/usr/local/py-utils/bin/autopep8<br/>PEP8 Formatting"]
        BLACK["/usr/local/py-utils/bin/black<br/>Code Formatting"]
        YAPF["/usr/local/py-utils/bin/yapf<br/>Alternative Formatter"]
    end
    
    subgraph "VS Code Integration"
        FORMAT_ON_SAVE["editor.formatOnSave: true<br/>Automatic Formatting"]
        PYTHON_LINTING["python.linting.enabled: true<br/>Real-time Linting"]
    end
    
    AUTOPEP8 --> FORMAT_ON_SAVE
    FLAKE8 --> PYTHON_LINTING
    PYLINT --> PYTHON_LINTING
```

**Sources:** [.devcontainer/devcontainer.json:14-24](), [.devcontainer/devcontainer.json:33-35]()

## Ghidra Integration Setup

The development environment provides comprehensive Ghidra integration through type stubs and PyGhidra initialization:

### Type Stub Configuration

The `ghidra-stubs` package provides type hints for Ghidra's Java APIs accessible through PyGhidra. The VS Code configuration includes multiple paths to ensure proper autocomplete functionality:

- `python.analysis.stubPath`: `${workspaceFolder}/.env/lib/python3.12/site-packages/ghidra-stubs/`
- `python.autoComplete.extraPaths`: Includes ghidra-stubs directory
- `python.analysis.extraPaths`: Includes ghidra-stubs directory

**Sources:** [.devcontainer/devcontainer.json:25-32]()

### PyGhidra Initialization

The `tests/init_pyghidra.py` script is executed during environment setup to initialize PyGhidra and ensure proper integration with the Ghidra installation.

**Sources:** [.devcontainer/post-create.sh:38-39]()

## Architecture-Specific Considerations

The development environment handles architecture-specific requirements, particularly for ARM64 systems:

### Native Binary Building

For ARM64 architectures, the setup script automatically builds native Ghidra binaries:

```bash
if uname -a | grep -q 'aarch64'; then
    if [ -e $GHIDRA_INSTALL_DIR/support/buildNatives ]
    then
        $GHIDRA_INSTALL_DIR/support/buildNatives
    else
        # needed for Ghidra 11.2+
        pushd $GHIDRA_INSTALL_DIR/support/gradle/
        gradle buildNatives
        popd
    fi
fi
```

This ensures that Ghidra's native components are properly compiled for the target architecture.

**Sources:** [.devcontainer/post-create.sh:11-22]()

## Test Data Management

The development environment automatically clones the separate test data repository to provide binary samples for testing:

- Repository: `ghidriff-test-data`
- Local path: `tests/data/`
- SSH remote configuration for development contributions

**Sources:** [.devcontainer/post-create.sh:28-36]()

---

