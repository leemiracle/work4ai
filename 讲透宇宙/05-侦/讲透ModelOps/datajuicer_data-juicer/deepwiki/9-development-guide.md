<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 9 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit-test-partial.yml](.github/workflows/unit-test-partial.yml)
- [.github/workflows/unit-test.yml](.github/workflows/unit-test.yml)
- [.secrets.baseline](.secrets.baseline)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [data_juicer/__init__.py](data_juicer/__init__.py)
- [data_juicer/utils/unittest_utils.py](data_juicer/utils/unittest_utils.py)
- [docs/DeveloperGuide.md](docs/DeveloperGuide.md)
- [docs/DeveloperGuide_ZH.md](docs/DeveloperGuide_ZH.md)
- [docs/awesome_llm_data.md](docs/awesome_llm_data.md)
- [tests/ops/mapper/test_text_tagging_by_prompt_mapper.py](tests/ops/mapper/test_text_tagging_by_prompt_mapper.py)
- [tests/run.py](tests/run.py)

</details>





This page provides comprehensive guidance for developers contributing to the Data-Juicer codebase. It covers the complete development lifecycle including environment setup, coding standards, testing practices, documentation generation, and the contribution workflow.

**For creating custom operators**, see [Code Quality and Pre-commit Hooks](#9.4). **For building data recipes**, see [Configuration System](#3.3). **For deployment information**, see [Deployment](#10).

---

## Development Workflow Overview

The Data-Juicer development workflow integrates automated quality checks, documentation generation, and testing at multiple stages.

### From Code to Contribution

The following diagram maps the developer's journey from local code changes to the final release, associating natural language steps with specific code entities and scripts.

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Local Development"
        WriteCode["Write Operator<br/>data_juicer/ops/"]
        WriteTest["Write Unit Tests<br/>tests/ops/"]
        UpdateDoc["Update Docstrings"]
    end
    
    subgraph "Pre-commit Hooks (.pre-commit-config.yaml)"
        Isort["isort<br/>Import sorting"]
        Black["black<br/>Code formatting"]
        Flake8["flake8<br/>Linting"]
        BuildDoc["build_op_doc.py<br/>Generate docs/Operators.md"]
    end
    
    subgraph "Git Operations"
        GitAdd["git add ."]
        PreCommitRun["pre-commit run --all-files"]
        GitCommit["git commit -m 'message'"]
        GitPush["git push"]
    end
    
    subgraph "CI Pipeline (.github/workflows/)"
        UnitTest["unit-test.yml<br/>Run test suite"]
        Coverage["Coverage Report<br/>Dynamic badge update"]
    end
    
    subgraph "Release"
        PRReview["Pull Request Review"]
        Merge["Merge to main"]
        ReleaseTrigger["Release Published"]
    end
    
    Developer --> WriteCode
    Developer --> WriteTest
    WriteCode --> UpdateDoc
    
    UpdateDoc --> GitAdd
    WriteTest --> GitAdd
    GitAdd --> PreCommitRun
    
    PreCommitRun --> Isort
    PreCommitRun --> Black
    PreCommitRun --> Flake8
    PreCommitRun --> BuildDoc
    
    Isort --> GitCommit
    Black --> GitCommit
    Flake8 --> GitCommit
    BuildDoc --> GitCommit
    
    GitCommit --> GitPush
    GitPush --> UnitTest
    
    UnitTest --> Coverage
    Coverage --> PRReview
    PRReview --> Merge
    Merge --> ReleaseTrigger
```

**Sources:** [docs/DeveloperGuide.md:1-21](), [.pre-commit-config.yaml:1-60](), [README.md:87-114]()

---

## Development Environment Setup

Data-Juicer uses `uv` as the primary package manager for faster dependency installation and resolution.

### Key Setup Steps
1.  **Install `uv`**: The recommended tool for managing the virtual environment and dependencies [docs/DeveloperGuide.md:8-13]().
2.  **Clone & Initialize**: Clone the repository and create a virtual environment using `uv venv` [docs/DeveloperGuide.md:32-35]().
3.  **Install Hooks**: Run `pre-commit install` to set up the automated quality checks [docs/DeveloperGuide.md:12-12]().

For detailed setup instructions, including specific Python version requirements and optional dependency groups, see [Development Environment Setup](#9.1).

---

## Testing Infrastructure

Tests are organized to mirror the source code structure, primarily located in `tests/`.

### Test Architecture
-   **Base Class**: Most unit tests inherit from `DataJuicerTestCaseBase` [data_juicer/utils/unittest_utils.py:84-84]().
-   **Execution Modes**: Tests cover both `DefaultExecutor` and distributed `RayExecutor` paths, identified by `TEST_TAG` [data_juicer/utils/unittest_utils.py:31-40]().
-   **Coverage**: The project maintains high coverage, reported via a dynamic badge in the README [README.md:13-16]().

For details on running tests, Docker-based testing, and CI/CD workflows, see [Testing Infrastructure](#9.2).

---

## Documentation Generation System

Data-Juicer employs an automated system to keep operator documentation in sync with the code.

### The build_op_doc.py Pipeline
The script `.pre-commit-hooks/build_op_doc.py` performs the following:
1.  **AST Analysis**: Parses operator classes to extract names and docstrings [pre-commit-hooks/build_op_doc.py:1-10]().
2.  **Tag Inference**: Automatically detects if an OP is for `text`, `image`, or `video` by checking for attributes like `self.text_key` or `self.image_key` [pre-commit-hooks/build_op_doc.py:136-155]().
3.  **Resource Detection**: Identifies GPU requirements by searching for `_accelerator = "cuda"` [pre-commit-hooks/build_op_doc.py:158-167]().

For details on the tagging system and documentation build process, see [Documentation Generation System](#9.3).

---

## Code Quality and Pre-commit Hooks

The project enforces strict coding standards through `.pre-commit-config.yaml`.

### Automated Tools
-   **Formatting**: `black` and `isort` ensure consistent style and import ordering [.pre-commit-config.yaml:2-9]().
-   **Linting**: `flake8` checks for PEP 8 compliance and common errors [.pre-commit-config.yaml:29-36]().
-   **Security**: `detect-secrets` scans for accidentally committed credentials [.pre-commit-config.yaml:46-50]().

For details on hook configuration and formatting rules, see [Code Quality and Pre-commit Hooks](#9.4).

---

## Dependency Management

Dependencies are modularized to keep the core installation lightweight.

### Dependency Strategy
-   **Optional Extras**: Features like `audio`, `video`, and `vllm` are moved to on-demand extras [README.md:111-113]().
-   **Lazy Loading**: The system uses `LazyLoader` to defer importing heavy libraries until they are actually needed during operator execution [data_juicer/utils/unittest_utils.py:13-14]().
-   **Auto-Installation**: Mapping in `data_juicer/utils/auto_install_mapping.py` allows OPs to trigger installation of their own requirements [docs/DeveloperGuide.md:108-108]().

For details on managing dependencies and adding new packages, see [Dependency Management](#9.5).

---

## C++ and Cython Extensions

Performance-critical components are implemented as compiled extensions.

### Core Extensions
-   **MinHash**: A C++ implementation for efficient document deduplication [gitignore:51-51]().
-   **Tokenization**: Cython-based `tokenize.pyx` for fast text processing [gitignore:52-53]().

For a guide on building and working with these extensions, see [C++ and Cython Extensions](#9.6).

---

## Operator Development Lifecycle

Operators follow a defined maturity path from initial implementation to a stable, optimized state.

### Maturity Levels

| Level | Symbol | Description | Code Entities |
| :--- | :--- | :--- | :--- |
| **Alpha** | 🔴 | Basic implementation finished. | `OPERATORS.register_module` |
| **Beta** | 🟡 | Unit tests and docstrings added. | `DataJuicerTestCaseBase` |
| **Stable** | 🟢 | Optimized with batching and fusion. | `_batched_op = True`, `FusedSequentialBatchOp` |

**Sources:** [.pre-commit-hooks/tag_mappings.json:34-47](), [README.md:93-93]()

### Bridging Code to Concepts

The following diagram associates the abstract "Operator Lifecycle" with the concrete code structures used at each stage.

```mermaid
graph LR
    subgraph "Alpha Phase"
        Reg["@OPERATORS.register_module"]
        Base["Inherit from Filter/Mapper/etc."]
    end
    
    subgraph "Beta Phase"
        UnitTest["tests/ops/test_*.py"]
        Doc["Docstrings with :param"]
    end
    
    subgraph "Stable Phase"
        Batch["process_batched()"]
        GPU["_accelerator = 'cuda'"]
        Fusion["INTER_WORDS.register_module"]
    end
    
    Reg --> UnitTest
    Base --> Doc
    UnitTest --> Batch
    Doc --> GPU
    Batch --> Fusion
```

**Sources:** [docs/DeveloperGuide.md:40-95](), [docs/DeveloperGuide.md:404-433](), [.pre-commit-hooks/tag_mappings.json:34-47]()

---

