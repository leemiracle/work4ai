<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 7 Development Environment · fetched 2026-11-22 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This document covers the setup and configuration of the development environment for the Intern-S1 repository. It provides an overview of the Python ecosystem configuration, dependency management strategies, and code quality enforcement tools used in the project.

For detailed instructions on setting up the Python environment and managing dependencies, see [Python Environment Setup](#7.1). For information about configuring and using code quality tools, see [Code Quality Tools](#7.2).

## Overview

The Intern-S1 project follows standard Python development practices with comprehensive tooling for maintaining code quality and consistency. The development environment is configured to support multiple package managers and development workflows while ensuring reproducible builds and consistent code formatting.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Version Control"
        gitignore[".gitignore"]
        precommit[".pre-commit-config.yaml"]
    end
    
    subgraph "Package Managers"
        pip["pip"]
        pipenv["pipenv"]
        poetry["poetry"]
        pdm["pdm"]
        uv["uv"]
        pixi["pixi"]
    end
    
    subgraph "Development Tools"
        jupyter["Jupyter Notebooks"]
        vscode["Visual Studio Code"]
        pycharm["PyCharm"]
        cursor["Cursor"]
        ruff["Ruff"]
    end
    
    subgraph "Code Quality"
        trailing_whitespace["trailing-whitespace"]
        check_yaml["check-yaml"]
        end_of_file_fixer["end-of-file-fixer"]
        mdformat["mdformat"]
        codespell["codespell"]
    end
    
    subgraph "Testing & Coverage"
        pytest[".pytest_cache"]
        coverage[".coverage"]
        tox[".tox"]
        hypothesis[".hypothesis"]
    end
    
    gitignore --> pip
    gitignore --> pipenv
    gitignore --> poetry
    gitignore --> pdm
    gitignore --> uv
    gitignore --> pixi
    
    gitignore --> jupyter
    gitignore --> vscode
    gitignore --> pycharm
    gitignore --> cursor
    gitignore --> ruff
    
    gitignore --> pytest
    gitignore --> coverage
    gitignore --> tox
    gitignore --> hypothesis
    
    precommit --> trailing_whitespace
    precommit --> check_yaml
    precommit --> end_of_file_fixer
    precommit --> mdformat
    precommit --> codespell
```

**Sources:** [.gitignore:1-208](), [.pre-commit-config.yaml:1-26]()

### Ignored Files and Directories

The project maintains a comprehensive `.gitignore` configuration that excludes build artifacts, temporary files, and environment-specific configurations from version control. This ensures a clean repository while supporting diverse development setups.

```mermaid
graph LR
    subgraph "Python Artifacts"
        pycache["__pycache__/"]
        pyc["*.py[cod]"]
        egg_info["*.egg-info/"]
        dist["dist/"]
        build["build/"]
    end
    
    subgraph "Virtual Environments"
        venv[".venv"]
        env["env/"]
        ENV["ENV/"]
        pixi_env[".pixi"]
        pdm_python[".pdm-python"]
    end
    
    subgraph "IDE Configurations"
        vscode_folder[".vscode/"]
        idea_folder[".idea/"]
        spyder[".spyderproject"]
        rope[".ropeproject"]
    end
    
    subgraph "Testing Artifacts"
        pytest_cache[".pytest_cache/"]
        coverage_files[".coverage"]
        tox_dir[".tox/"]
        htmlcov["htmlcov/"]
    end
    
    subgraph "Documentation"
        docs_build["docs/_build/"]
        site["/site"]
        sphinx_build[".pybuilder/"]
    end
    
    subgraph "Tool Caches"
        ruff_cache[".ruff_cache/"]
        mypy_cache[".mypy_cache/"]
        pytype[".pytype/"]
    end
```

**Sources:** [.gitignore:1-208]()

## Package Manager Support

The development environment supports multiple Python package managers to accommodate different developer preferences and deployment scenarios. Each package manager's lock files and configuration directories are appropriately handled in the version control configuration.

| Package Manager | Lock File | Config File | Cache Directory |
|-----------------|-----------|-------------|-----------------|
| `pip` | N/A | `requirements.txt` | N/A |
| `pipenv` | `Pipfile.lock` | `Pipfile` | N/A |
| `poetry` | `poetry.lock` | `pyproject.toml` | N/A |
| `pdm` | `pdm.lock` | `pyproject.toml` | `.pdm-python`, `.pdm-build/` |
| `uv` | `uv.lock` | `pyproject.toml` | N/A |
| `pixi` | `pixi.lock` | `pixi.toml` | `.pixi` |

**Sources:** [.gitignore:90-126]()

## Code Quality Framework

The project implements automated code quality checks through pre-commit hooks that ensure consistent formatting and catch common issues before commits are made.

### Pre-commit Hook Configuration

```mermaid
graph TB
    subgraph "pre-commit-hooks Repository"
        trailing_whitespace_hook["trailing-whitespace"]
        check_yaml_hook["check-yaml"]
        end_of_file_fixer_hook["end-of-file-fixer"]
        check_merge_conflict_hook["check-merge-conflict"]
        fix_encoding_pragma_hook["fix-encoding-pragma"]
        mixed_line_ending_hook["mixed-line-ending"]
    end
    
    subgraph "mdformat Repository"
        mdformat_hook["mdformat"]
        mdformat_openmmlab["mdformat-openmmlab"]
        mdformat_frontmatter["mdformat_frontmatter"]
        linkify_it_py["linkify-it-py"]
    end
    
    subgraph "codespell Repository"
        codespell_hook["codespell"]
    end
    
    precommit_config[".pre-commit-config.yaml"] --> trailing_whitespace_hook
    precommit_config --> check_yaml_hook
    precommit_config --> end_of_file_fixer_hook
    precommit_config --> check_merge_conflict_hook
    precommit_config --> fix_encoding_pragma_hook
    precommit_config --> mixed_line_ending_hook
    
    precommit_config --> mdformat_hook
    mdformat_hook --> mdformat_openmmlab
    mdformat_hook --> mdformat_frontmatter
    mdformat_hook --> linkify_it_py
    
    precommit_config --> codespell_hook
    
    trailing_whitespace_hook --> commit_validation["Commit Validation"]
    check_yaml_hook --> commit_validation
    end_of_file_fixer_hook --> commit_validation
    check_merge_conflict_hook --> commit_validation
    fix_encoding_pragma_hook --> commit_validation
    mixed_line_ending_hook --> commit_validation
    mdformat_hook --> commit_validation
    codespell_hook --> commit_validation
```

**Sources:** [.pre-commit-config.yaml:1-26]()

### Hook Execution Details

The pre-commit configuration defines specific execution parameters for each hook:

- **Line Ending Normalization**: The `mixed-line-ending` hook uses `--fix=lf` to enforce Unix-style line endings
- **Encoding Management**: The `fix-encoding-pragma` hook uses `--remove` to strip encoding pragmas
- **Markdown Formatting**: The `mdformat` hook uses `--number` for numbered lists and includes OpenMMLab-specific extensions
- **Documentation Dependencies**: Additional dependencies include `mdformat-openmmlab`, `mdformat_frontmatter`, and `linkify-it-py`

**Sources:** [.pre-commit-config.yaml:10-21]()

## IDE and Editor Support

The development environment configuration accounts for multiple integrated development environments and code editors commonly used in Python development.

### Supported Development Tools

| Tool Category | Tools | Configuration Files |
|---------------|-------|-------------------|
| **IDEs** | PyCharm, Visual Studio Code, Spyder | `.idea/`, `.vscode/`, `.spyderproject`, `.spyproject` |
| **Notebooks** | Jupyter Notebook, IPython | `.ipynb_checkpoints`, `profile_default/`, `ipython_config.py` |
| **AI Editors** | Cursor | `.cursorignore`, `.cursorindexingignore` |
| **Text Editors** | Rope | `.ropeproject` |

**Sources:** [.gitignore:78-83](), [.gitignore:147-153](), [.gitignore:171-176](), [.gitignore:184-189](), [.gitignore:197-203]()

## Testing and Quality Assurance

The development environment supports comprehensive testing and quality assurance workflows with appropriate exclusions for generated artifacts and cache directories.

### Testing Framework Components

- **Test Execution**: `.pytest_cache/` for pytest caching
- **Coverage Reporting**: `.coverage`, `.coverage.*`, `htmlcov/`, `coverage.xml` for test coverage analysis
- **Test Environments**: `.tox/`, `.nox/` for testing across multiple Python versions
- **Property Testing**: `.hypothesis/` for hypothesis-based testing artifacts

**Sources:** [.gitignore:39-53]()

This development environment configuration ensures a consistent, reproducible, and high-quality development experience while supporting the diverse tooling preferences of contributors to the Intern-S1 project.

---

