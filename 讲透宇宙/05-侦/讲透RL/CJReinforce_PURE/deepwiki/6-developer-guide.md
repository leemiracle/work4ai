<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · page 6 Developer Guide · fetched 2026-12-07 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.style.yapf](.style.yapf)

</details>



## Purpose and Scope

This page provides a comprehensive guide for developers contributing to the PURE repository. It covers the essential development workflow, code standards, and configuration management practices that maintain the quality and consistency of the codebase.

For specific implementation details:
- **Development environment setup** (IDEs, dependencies, virtual environments): See [Development Setup](#6.1)
- **Code formatting rules and automated checks**: See [Code Style & Formatting](#6.2)
- **Repository configuration files and patterns**: See [Configuration Management](#6.3)

For information about the testing infrastructure that validates your contributions: See [CI/CD & Testing Infrastructure](#4) and [Testing Strategy & Architecture](#4.1).

---

## Development Workflow Overview

Contributing to PURE follows a structured workflow that ensures code quality through automated checks and comprehensive testing. The repository enforces standards at multiple stages: pre-commit formatting checks, automated testing on pull requests, and security scanning.

### Development Lifecycle Diagram

```mermaid
graph TD
    Setup["Developer Setup"]
    Clone["Clone Repository"]
    Branch["Create Feature Branch"]
    Develop["Implement Changes"]
    Format["Run YAPF Formatting"]
    LocalTest["Run Local Tests"]
    Commit["Commit Changes"]
    Push["Push to GitHub"]
    
    subgraph "Automated CI/CD Checks"
        FormatCheck["yapf_format.yml<br/>Code Formatting Validation"]
        SanityCheck["sanity.yml<br/>Basic Validation"]
        SecretScan["secrets_scan.yml<br/>Secret Detection"]
        UnitTests["Unit Tests<br/>dataset.yml, ray_test.yml, model.yml"]
        E2ETests["E2E Tests<br/>e2e_gsm8k.yml, e2e_sft.yml, etc."]
        Scorecard["scorecard.yml<br/>Supply Chain Security"]
    end
    
    Review["Code Review"]
    Merge["Merge to Main"]
    
    Setup --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Format
    Format --> LocalTest
    LocalTest --> Commit
    Commit --> Push
    
    Push --> FormatCheck
    Push --> SecretScan
    FormatCheck --> SanityCheck
    SanityCheck --> UnitTests
    UnitTests --> E2ETests
    
    Scorecard -.monitors.-> Push
    
    E2ETests --> Review
    Review --> Merge
    
    Merge -.triggers.-> Scorecard
```

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Repository Configuration Architecture

The PURE repository uses several configuration files to maintain code quality, manage build processes, and control version control behavior. Understanding these files is essential for effective development.

### Configuration Files Hierarchy

```mermaid
graph TB
    subgraph "Code Quality Configuration"
        StyleYapf[".style.yapf<br/>YAPF formatting rules<br/>Google-based, 120 char limit"]
        YapfWorkflow[".github/workflows/yapf_format.yml<br/>Automated formatting checks<br/>Python 3.12, triggers on .py changes"]
    end
    
    subgraph "Version Control Configuration"
        Gitignore[".gitignore<br/>Exclusion patterns<br/>117 lines of rules"]
    end
    
    subgraph "Documentation Build Configuration"
        ReadTheDocs[".readthedocs.yaml<br/>Sphinx build config<br/>Python 3.11, Rust 1.70"]
        DocsRequirements["docs/requirements-docs.txt<br/>Documentation dependencies"]
    end
    
    subgraph "Excluded Artifacts"
        Checkpoints["*.pt, *.ckpt, checkpoints/<br/>Model artifacts"]
        Outputs["outputs/, wandb/<br/>Training outputs"]
        BuildArtifacts["_build/, dist/, *.egg-info/<br/>Build artifacts"]
        VenvDirs["venv/, ENV/, .venv/<br/>Virtual environments"]
        Cache["__pycache__/, *.pyc<br/>Python cache"]
    end
    
    StyleYapf --> YapfWorkflow
    YapfWorkflow -.validates.-> Gitignore
    
    ReadTheDocs --> DocsRequirements
    
    Gitignore --> Checkpoints
    Gitignore --> Outputs
    Gitignore --> BuildArtifacts
    Gitignore --> VenvDirs
    Gitignore --> Cache
```

**Sources:** [.style.yapf:1-5](), [.github/workflows/yapf_format.yml:1-52](), [.gitignore:1-117](), [.readthedocs.yaml:1-20]()

---

## Code Quality Standards

### YAPF Configuration

The repository enforces consistent code formatting using YAPF (Yet Another Python Formatter) with a Google-based style. Key configuration parameters:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Base Style** | `google` | Foundation for formatting rules |
| **Column Limit** | `120` | Maximum line length |
| **Indent Width** | `4` | Spaces per indentation level |
| **Split Arguments** | `true` | Split when comma-terminated |

**Sources:** [.style.yapf:1-5]()

### Automated Formatting Workflow

The `yapf_format.yml` workflow runs automatically on:
- **Triggers:** Push and pull requests to `main` and `v0.2.x` branches
- **Scope:** Any `*.py` file changes or workflow file modifications
- **Python Version:** 3.12
- **Dependencies:** `yapf`, `toml==0.10.2`
- **Execution:** `yapf -r -vv -d --style=./.style.yapf verl tests examples`

The workflow validates formatting in three key directories:
1. `verl/` - Core framework code
2. `tests/` - Test suite implementations
3. `examples/` - Example scripts and data preprocessing

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Version Control Patterns

### Excluded Artifacts Categories

The `.gitignore` file defines comprehensive exclusion patterns organized by category:

```mermaid
graph LR
    subgraph "Model Artifacts"
        PT["*.pt<br/>PyTorch models"]
        CKPT["*.ckpt<br/>Checkpoints"]
        CKPTDir["checkpoints/<br/>Checkpoint directories"]
        Lock["*.lock<br/>Lock files"]
    end
    
    subgraph "Training Outputs"
        OutputsDir["outputs/<br/>Training results"]
        WandB["wandb/<br/>Experiment tracking"]
        TarGz["*.tar.gz<br/>Compressed archives"]
        Logs["*.log<br/>Log files"]
    end
    
    subgraph "Python Build Artifacts"
        Pycache["__pycache__/<br/>Bytecode cache"]
        PyCompiled["*.py[cod]<br/>Compiled Python"]
        EggInfo["*.egg-info/<br/>Package metadata"]
        Dist["dist/, build/<br/>Distribution artifacts"]
    end
    
    subgraph "Development Environments"
        Venv["venv/, ENV/<br/>Virtual environments"]
        CondaEnv["verl_conda_env.yml<br/>Conda export"]
        Env[".env<br/>Environment variables"]
    end
    
    subgraph "IDE & OS Files"
        VSCode[".vscode/<br/>VS Code settings"]
        Idea[".idea/<br/>PyCharm settings"]
        DSStore[".DS_Store<br/>macOS metadata"]
        Vim["*.swp<br/>Vim swap files"]
    end
    
    subgraph "Documentation Build"
        DocsBuild["docs/_build/, **/_build/<br/>Sphinx output"]
    end
```

**Key Exclusions:**
- **Model artifacts:** `*.pt`, `*.ckpt`, `checkpoints/`, `*.tar.gz`
- **Training outputs:** `outputs/`, `wandb/`, `*.log`
- **Python artifacts:** `__pycache__/`, `*.pyc`, `dist/`, `*.egg-info/`
- **Environments:** `venv/`, `ENV/`, `verl_conda_env.yml`
- **IDE files:** `.vscode/`, `.idea/`, `.DS_Store`
- **Documentation:** `_build/`, `docs/_build/`

**Sources:** [.gitignore:1-117]()

---

## Documentation Build Configuration

### Read the Docs Integration

The repository uses Read the Docs for automated documentation building, configured via `.readthedocs.yaml`:

| Configuration | Value | Details |
|--------------|-------|---------|
| **Configuration Version** | `2` | Read the Docs config format |
| **OS** | `ubuntu-22.04` | Build environment |
| **Python Version** | `3.11` | Documentation build Python |
| **Rust Version** | `1.70` | Required for certain dependencies |
| **Sphinx Config** | `docs/conf.py` | Sphinx configuration location |
| **Requirements** | `docs/requirements-docs.txt` | Documentation dependencies |
| **Package Install** | `method: pip, path: .` | Install PURE package itself |

The build process:
1. Sets up Ubuntu 22.04 environment with Python 3.11 and Rust 1.70
2. Installs documentation dependencies from `docs/requirements-docs.txt`
3. Installs the PURE package using pip
4. Builds Sphinx documentation from `docs/conf.py`

**Sources:** [.readthedocs.yaml:1-20]()

---

## Development Tools Integration

### CI/CD Automation Flow

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Local Development Tools"
        LocalYAPF["yapf<br/>Local formatting"]
        LocalTests["pytest<br/>Local test execution"]
        Git["git<br/>Version control"]
    end
    
    subgraph "GitHub Actions Workflows"
        direction TB
        FormatWF["yapf_format.yml<br/>Python 3.12<br/>yapf + toml==0.10.2"]
        SanityWF["sanity.yml<br/>Basic validation"]
        SecretWF["secrets_scan.yml<br/>gitleaks"]
        DatasetWF["dataset.yml<br/>Data preparation"]
        RayWF["ray_test.yml<br/>Distributed computing"]
        ModelWF["model.yml<br/>Model compatibility"]
        VLLMWF["vllm.yml<br/>Inference engine"]
        SandboxWF["sandbox.yml<br/>Experimental features"]
        E2EWorkflows["e2e_*.yml<br/>Complete pipelines<br/>8x L20 GPUs"]
        ScorecardWF["scorecard.yml<br/>OpenSSF security"]
    end
    
    subgraph "External Services"
        HFHub["Hugging Face Hub<br/>Models & datasets"]
        WandB["Weights & Biases<br/>Experiment tracking"]
    end
    
    Developer --> LocalYAPF
    Developer --> LocalTests
    Developer --> Git
    
    Git --> FormatWF
    FormatWF --> SanityWF
    SanityWF --> SecretWF
    SecretWF --> DatasetWF
    DatasetWF --> RayWF
    RayWF --> ModelWF
    ModelWF --> VLLMWF
    VLLMWF --> SandboxWF
    SandboxWF --> E2EWorkflows
    
    ScorecardWF -.monitors.-> Git
    
    E2EWorkflows --> HFHub
    E2EWorkflows --> WandB
```

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Development Best Practices

### Pre-Commit Checklist

Before committing changes, developers should:

1. **Run YAPF formatting:**
   ```bash
   yapf -r -i --style=./.style.yapf verl tests examples
   ```

2. **Verify formatting compliance:**
   ```bash
   yapf -r -vv -d --style=./.style.yapf verl tests examples
   ```

3. **Run relevant unit tests locally:**
   ```bash
   pytest tests/unit/
   ```

4. **Check for ignored files:**
   - Ensure no model checkpoints (`*.pt`, `*.ckpt`) are staged
   - Verify virtual environments (`venv/`, `ENV/`) are excluded
   - Confirm build artifacts (`dist/`, `*.egg-info/`) are not tracked

### Configuration File Modification Guidelines

| File | When to Modify | Review Process |
|------|---------------|----------------|
| `.style.yapf` | Changing code formatting standards | Requires team consensus; affects all code |
| `.gitignore` | New artifact types to exclude | Standard PR review |
| `.readthedocs.yaml` | Documentation build requirements | Test documentation build locally first |
| `.github/workflows/yapf_format.yml` | YAPF version or workflow changes | Verify on PR branch before merge |

**Sources:** [.style.yapf:1-5](), [.gitignore:1-117](), [.readthedocs.yaml:1-20](), [.github/workflows/yapf_format.yml:1-52]()

---

## Common Development Scenarios

### Adding New Python Files

When adding new `.py` files to the repository:

1. **Automatic Coverage:** Files in `verl/`, `tests/`, or `examples/` are automatically formatted and validated by the YAPF workflow [.github/workflows/yapf_format.yml:51]()

2. **Formatting Requirements:** 
   - Follow Google-based style
   - Maintain 120-character line limit
   - Use 4-space indentation
   - Split arguments when comma-terminated

3. **Workflow Triggers:** Push or PR to `main` or `v0.2.x` branches will trigger formatting checks [.github/workflows/yapf_format.yml:6-19]()

### Managing Training Artifacts

Training produces various artifacts that should not be committed:

- **Model files:** `*.pt`, `*.ckpt`, `*.tar.gz` - Automatically excluded [.gitignore:1]()
- **Checkpoints:** `checkpoints/` directory - Automatically excluded [.gitignore:2]()
- **Training outputs:** `outputs/` directory - Automatically excluded [.gitignore:6]()
- **Experiment tracking:** `wandb/` directory - Automatically excluded [.gitignore:9]()

These patterns ensure that only source code and configuration are version-controlled, while large binary artifacts remain local or in external storage.

### Working with Documentation

Documentation changes trigger the Read the Docs build:

1. **Configuration:** Modify `docs/conf.py` for Sphinx settings
2. **Dependencies:** Add documentation packages to `docs/requirements-docs.txt`
3. **Build Environment:** Ubuntu 22.04 with Python 3.11 and Rust 1.70 [.readthedocs.yaml:6-10]()
4. **Testing:** Build documentation locally before pushing:
   ```bash
   cd docs && make html
   ```

**Sources:** [.gitignore:1-117](), [.readthedocs.yaml:1-20]()

---

## Integration with Testing Infrastructure

The developer workflow seamlessly integrates with the comprehensive testing infrastructure documented in [CI/CD & Testing Infrastructure](#4). After code is pushed:

1. **Pre-commit checks** run first: YAPF formatting [.github/workflows/yapf_format.yml:1-52](), sanity tests, secret scanning
2. **Unit tests** validate components: datasets, Ray, models, vLLM
3. **E2E tests** verify complete training pipelines across multiple configurations
4. **Security monitoring** tracks supply chain risks via OpenSSF Scorecard

This multi-tier validation ensures that contributions maintain the quality and reliability standards of the PURE repository.

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Summary

The PURE repository maintains code quality through:

- **Automated formatting** via YAPF with Google-based style and 120-character lines
- **Comprehensive exclusion patterns** for artifacts, outputs, and environments
- **Integrated documentation** with Read the Docs using Python 3.11 and Rust 1.70
- **Progressive CI/CD validation** from formatting checks through E2E testing

For detailed setup instructions, code standards, and configuration management, refer to the subsections:
- [Development Setup](#6.1)
- [Code Style & Formatting](#6.2)
- [Configuration Management](#6.3)

**Sources:** [.style.yapf:1-5](), [.gitignore:1-117](), [.readthedocs.yaml:1-20](), [.github/workflows/yapf_format.yml:1-52]()

---

