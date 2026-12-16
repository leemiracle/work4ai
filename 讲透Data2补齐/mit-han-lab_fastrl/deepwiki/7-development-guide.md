<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 7 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [eagle-train/.gitignore](eagle-train/.gitignore)

</details>



This document provides technical guidance for developers contributing to the FastRL codebase. It covers repository organization, development workflows, code quality standards, and testing procedures. For detailed information about specific repository components, see [Repository Structure](#7.1). For code quality enforcement details, see [Code Quality and Pre-commit Hooks](#7.2). For licensing terms, see [License](#7.3).

## Purpose and Scope

This guide is intended for developers who want to:
- Contribute code to the FastRL or eagle-train systems
- Understand the repository structure and organization
- Set up a development environment with code quality tools
- Run tests and validation checks before submitting changes
- Follow the project's code standards and conventions

For information about using FastRL (not developing it), see [Getting Started](#2). For training Eagle models, see [Eagle Model Training System](#4). For performance optimization, see [Performance Optimization](#8.3).

## Development Environment Setup

### Prerequisites

1. Install FastRL and dependencies as described in [Installation](#2.1)
2. Install development tools:
```bash
pip install pre-commit
pip install mypy
```

3. Initialize pre-commit hooks:
```bash
pre-commit install
```

This configures automatic code quality checks that run before each commit.

**Sources:** [.pre-commit-config.yaml:1-38]()

### Development Workflow

```mermaid
graph TB
    A["Developer clones repository"] --> B["Install pre-commit hooks<br/>pre-commit install"]
    B --> C["Make code changes"]
    C --> D["Run local validation<br/>pre-commit run --all-files"]
    D --> E{"All checks pass?"}
    E -->|No| F["Fix issues reported"]
    F --> C
    E -->|Yes| G["git commit"]
    G --> H["Pre-commit hooks run automatically"]
    H --> I{"Hooks pass?"}
    I -->|No| J["Fix issues<br/>Auto-fixes applied where possible"]
    J --> C
    I -->|Yes| K["Commit succeeds"]
    K --> L["git push"]
    L --> M["Create pull request"]
```

**Diagram: Development workflow with pre-commit integration**

**Sources:** [.pre-commit-config.yaml:1-38]()

## Code Quality Standards

The FastRL project enforces code quality through automated pre-commit hooks. All code must pass these checks before being committed.

### Automated Checks

| Check Type | Tool | Purpose | Auto-fix |
|------------|------|---------|----------|
| Code formatting | `ruff-format` | Enforces consistent Python style | Yes |
| Linting | `ruff` | Catches common errors and style issues | Partial |
| Type checking | `mypy` | Validates type annotations | No |
| Config generation | `autogen-trainer-cfg` | Generates and verifies trainer config files | Yes |
| Docstring coverage | `check-docstrings` | Ensures adequate documentation | No |
| License headers | `check-license` | Verifies Apache 2.0 license headers | No |

**Sources:** [.pre-commit-config.yaml:1-38]()

### Ruff Configuration

The project uses Ruff for both linting and formatting. Ruff runs with the following settings:

- `--fix`: Automatically fixes issues where possible
- `--show-fixes`: Displays what was fixed
- `--output-format=full`: Provides detailed error messages
- Excludes: Jupyter notebooks (`.ipynb` files)

**Sources:** [.pre-commit-config.yaml:2-8]()

### Type Checking with MyPy

The project uses MyPy version 1.17.0 for static type checking. All Python code should include type annotations for function signatures and complex data structures.

**Sources:** [.pre-commit-config.yaml:10-13]()

## Pre-commit Hook Pipeline

The pre-commit system runs a series of checks in order. Understanding this pipeline helps developers efficiently address issues.

```mermaid
graph LR
    subgraph "Phase 1: Code Style"
        A["ruff"] --> B["ruff-format"]
    end
    
    subgraph "Phase 2: Type Safety"
        B --> C["mypy"]
    end
    
    subgraph "Phase 3: Custom Checks"
        C --> D["autogen-trainer-cfg<br/>scripts/generate_trainer_config.sh"]
        D --> E["check-docstrings<br/>tests/special_sanity/check_docstrings.py"]
        E --> F["check-license<br/>tests/special_sanity/check_license.py"]
    end
    
    F --> G{"All checks pass?"}
    G -->|Yes| H["Commit succeeds"]
    G -->|No| I["Commit blocked<br/>Fix issues and retry"]
```

**Diagram: Pre-commit hook execution pipeline**

**Sources:** [.pre-commit-config.yaml:1-38]()

### Custom Hook Details

#### autogen-trainer-cfg

This hook generates and verifies configuration files for the VeRL trainer:

- **Entry point:** `scripts/generate_trainer_config.sh`
- **Language:** shell script
- **Behavior:** Generates `verl/trainer/config/_generated_*.yaml` files and verifies they are up-to-date
- **When it fails:** If generated config files don't match the expected state

**Sources:** [.pre-commit-config.yaml:15-21]()

#### check-docstrings

This hook ensures adequate documentation coverage:

- **Entry point:** `tests/special_sanity/check_docstrings.py`
- **Language:** Python 3
- **Behavior:** Validates that modules, classes, and functions have docstrings
- **When it fails:** If docstring coverage is below the required threshold

**Sources:** [.pre-commit-config.yaml:23-29]()

#### check-license

This hook verifies Apache License 2.0 headers:

- **Entry point:** `tests/special_sanity/check_license.py --directory .`
- **Language:** Python 3
- **Behavior:** Checks that all source files contain proper license headers
- **When it fails:** If any source file is missing the Apache 2.0 license header

**Sources:** [.pre-commit-config.yaml:31-37]()

## File Exclusions and Ignored Artifacts

The repository uses `.gitignore` files to exclude build artifacts, temporary files, and large data files from version control.

### Root `.gitignore` Exclusions

```mermaid
graph TB
    subgraph "Training Artifacts"
        A["*.pt<br/>Model checkpoints"]
        B["checkpoints/<br/>Training checkpoints"]
        C["*.ckpt<br/>Checkpoint files"]
        D["*.tar.gz<br/>Compressed archives"]
    end
    
    subgraph "Build and Cache"
        E["__pycache__/<br/>Python bytecode"]
        F["*.pyc, *.pyo<br/>Compiled Python"]
        G["build/, dist/<br/>Build outputs"]
        H["*.egg-info/<br/>Package metadata"]
    end
    
    subgraph "Development Files"
        I["outputs/<br/>Output logs"]
        J["wandb/<br/>Weights & Biases logs"]
        K["logs/, log/<br/>Log directories"]
        L[".vscode/, .idea/<br/>IDE settings"]
    end
    
    subgraph "Test and Coverage"
        M["htmlcov/<br/>Coverage reports"]
        N[".coverage<br/>Coverage data"]
        O["pytest.ini<br/>Pytest config"]
    end
    
    subgraph "Data Files"
        P["dataset/*<br/>Dataset files"]
        Q["*.parquet<br/>Parquet data"]
    end
```

**Diagram: Repository exclusion categories**

**Sources:** [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

### Eagle-train Specific Exclusions

The `eagle-train/` subdirectory has additional exclusions:

- `/eval`: Evaluation outputs
- `/log`: Training logs
- `slurm-logs/`, `slurm*.out`: Slurm job logs for distributed training
- `*.nsys-rep`, `*.sqlite`: Profiling data from NVIDIA Nsight Systems

**Sources:** [eagle-train/.gitignore:9-124]()

## Testing and Validation

### Running Pre-commit Checks Manually

Run all checks on all files:
```bash
pre-commit run --all-files
```

Run a specific check:
```bash
pre-commit run ruff --all-files
pre-commit run mypy --all-files
pre-commit run check-docstrings
```

### Testing Changes Locally

Before pushing changes, validate them locally:

1. **Code formatting:**
   ```bash
   ruff format .
   ruff check . --fix
   ```

2. **Type checking:**
   ```bash
   mypy verl/ eagle-train/
   ```

3. **Custom checks:**
   ```bash
   python tests/special_sanity/check_docstrings.py
   python tests/special_sanity/check_license.py --directory .
   bash scripts/generate_trainer_config.sh
   ```

### Component-specific Testing

For testing specific components, see:
- [Quick Start Examples](#2.2) for end-to-end training tests
- [Eagle Model Training System](#4) for Eagle training validation
- [Distributed Training](#8.1) for multi-node testing

**Sources:** [.pre-commit-config.yaml:1-38]()

## Repository Structure Overview

The FastRL repository is organized into several top-level directories, each serving a distinct purpose:

```mermaid
graph TB
    ROOT["fastrl/"]
    
    ROOT --> VERL["verl/<br/>Core RL training framework"]
    ROOT --> EAGLE["eagle-train/<br/>Eagle model training pipeline"]
    ROOT --> EXAMPLES["examples/<br/>Training scripts<br/>grpo_7B.sh, grpo_32B_multi_nodes.sh"]
    ROOT --> SCRIPTS["scripts/<br/>Utility scripts<br/>generate_trainer_config.sh"]
    ROOT --> THIRD["third-party/<br/>Modified dependencies<br/>sglang with Adaptive SD"]
    ROOT --> DATA["data/<br/>Sample training data<br/>Eurus_sample.json"]
    ROOT --> TESTS["tests/<br/>Test suites<br/>special_sanity/"]
    
    VERL --> VERL_CONFIG["trainer/config/<br/>_generated_*.yaml"]
    
    EAGLE --> EAGLE_CONFIGS["configs/<br/>Eagle model configs<br/>Eagle-Llama-3-8B/<br/>Eagle-Qwen2.5-32B/"]
    EAGLE --> EAGLE_SCRIPTS["scripts/<br/>Dataset preparation<br/>create_mixed_dataset.py<br/>eagle_datagen.py<br/>generate_freq.py"]
    EAGLE --> EAGLE_TRAIN["Training scripts<br/>eagle_trainer.py<br/>eagle3_trainer.py"]
    
    TESTS --> SANITY["special_sanity/<br/>check_docstrings.py<br/>check_license.py"]
```

**Diagram: Repository structure with key directories and files**

For detailed information about each directory, see [Repository Structure](#7.1).

**Sources:** [.pre-commit-config.yaml:17-37](), [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

## Code Standards and Conventions

### Python Style

- Follow PEP 8 conventions (enforced by Ruff)
- Use type hints for all function signatures
- Write docstrings for all public modules, classes, and functions
- Maximum line length: 120 characters (Ruff default)

### Documentation Requirements

All Python files must include:
1. **Apache 2.0 license header** at the top of the file
2. **Module-level docstring** describing the module's purpose
3. **Class docstrings** for all public classes
4. **Function docstrings** for all public functions

### Configuration Files

- YAML files use 2-space indentation
- JSON files use 2-space indentation
- Configuration schemas should be validated programmatically

### Commit Messages

Follow conventional commit format:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `refactor:` for code refactoring
- `test:` for test additions/modifications
- `chore:` for maintenance tasks

**Sources:** [.pre-commit-config.yaml:1-38]()

## Contributing Guidelines

### Before Submitting a Pull Request

1. **Ensure all pre-commit hooks pass:**
   ```bash
   pre-commit run --all-files
   ```

2. **Test your changes:**
   - Run relevant training scripts to verify functionality
   - Test on single-node setup before multi-node
   - Verify that existing functionality is not broken

3. **Update documentation:**
   - Add docstrings for new code
   - Update relevant wiki pages if changing public APIs
   - Include usage examples for new features

4. **Check file exclusions:**
   - Do not commit large model files (`.pt`, `.ckpt`)
   - Do not commit logs or temporary files
   - Use `.gitignore` patterns for new artifact types

### Pull Request Checklist

- [ ] All pre-commit hooks pass
- [ ] Code includes type annotations
- [ ] New code has docstrings
- [ ] License headers are present
- [ ] Configuration files are up-to-date
- [ ] Tests pass locally
- [ ] Documentation is updated

**Sources:** [.pre-commit-config.yaml:1-38](), [.gitignore:1-131]()

## Troubleshooting Development Issues

### Pre-commit Hook Failures

**Problem:** `ruff` reports formatting issues
- **Solution:** Run `ruff format .` to auto-fix formatting

**Problem:** `mypy` reports type errors
- **Solution:** Add type annotations or add `# type: ignore` comments with justification

**Problem:** `check-license` fails
- **Solution:** Add the Apache 2.0 license header to new files. Reference existing files for the correct format.

**Problem:** `autogen-trainer-cfg` fails
- **Solution:** The generated config files are out of sync. Run `bash scripts/generate_trainer_config.sh` and commit the changes.

**Problem:** `check-docstrings` fails
- **Solution:** Add docstrings to modules, classes, or functions that are missing them.

### Dependency Conflicts

If you encounter dependency conflicts during development:

1. Check that you're using the correct Python version (3.8+)
2. Create a fresh virtual environment
3. Install dependencies in order: FastRL, then eagle-train, then development tools
4. See [Installation](#2.1) for detailed dependency installation

### Build Artifacts

If build artifacts are accidentally committed:

1. Remove them from the repository:
   ```bash
   git rm --cached path/to/artifact
   ```

2. Add appropriate patterns to `.gitignore`

3. Commit the cleanup:
   ```bash
   git commit -m "chore: remove build artifacts and update .gitignore"
   ```

**Sources:** [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

## License Compliance

All source code in the FastRL repository is licensed under Apache License 2.0. For complete license terms and compliance requirements, see [License](#7.3).

Key points for developers:
- All `.py` files must include the Apache 2.0 license header
- The `check-license` pre-commit hook enforces this automatically
- Third-party code in `third-party/` may have different licenses (check individual LICENSE files)

**Sources:** [.pre-commit-config.yaml:31-37]()

---

