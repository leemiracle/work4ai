# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/source/de/guides/integrations.md](docs/source/de/guides/integrations.md)
- [docs/source/en/guides/integrations.md](docs/source/en/guides/integrations.md)
- [docs/source/en/guides/overview.md](docs/source/en/guides/overview.md)
- [docs/source/en/index.md](docs/source/en/index.md)
- [pyproject.toml](pyproject.toml)
- [src/huggingface_hub/README.md](src/huggingface_hub/README.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [tests/test_hf_api.py](tests/test_hf_api.py)

</details>



The `huggingface_hub` library is the official Python client and CLI for the [Hugging Face Hub](https://huggingface.co/), a collaborative platform for hosting and sharing machine learning models, datasets, and applications [README.md:12](). The library provides programmatic access to all Hub functionality, enabling developers to download files, upload models, run inference, and manage repositories directly from Python code or the command line [README.md:88-98]().

## Purpose and Core Functionality

**Primary Use Cases:**
- Download models and datasets with automatic caching [README.md:90]().
- Upload and version files using Git-based or HTTP-based workflows [README.md:91-92]().
- Run inference on models hosted on the Hub or third-party providers [README.md:93]().
- Manage repository lifecycle (create, delete, update settings) [README.md:92]().
- Search and discover models, datasets, and spaces [README.md:95]().
- Integrate Hub functionality into ML frameworks [README.md:96]().

The library serves as the foundation for other Hugging Face libraries (`transformers`, `diffusers`, `datasets`) while remaining fully functional as a standalone tool.

**Navigation:** This overview covers the library's architecture and main components. For detailed technical subsystems, refer to the child pages:
- Installation, quick-start usage, and environment setup: see [Installation and Quick Start](#1.1)
- Repository layout, `src/huggingface_hub` structure, and lazy loading implementation: see [Package Structure and Lazy Loading](#1.2)

Sources: [src/huggingface_hub/__init__.py:1-50](), [README.md:1-163]()

## Key Features

| Feature | Description | Primary Interface |
|---------|-------------|-------------------|
| **File Download** | Download single files or entire repositories with automatic caching and resume support [README.md:90]() | `hf_hub_download()`, `snapshot_download()` [src/huggingface_hub/__init__.py:124-127,187-195]() |
| **File Upload** | Upload files via HTTP or Git, supporting LFS for large files and Xet for deduplication [README.md:91]() | `upload_file()`, `upload_folder()`, `create_commit()` [README.md:88-92](), [src/huggingface_hub/hf_api.py]() |
| **Repository Management** | Create, delete, update repos; manage branches, tags, and access controls [README.md:92]() | `HfApi.create_repo()`, `HfApi.delete_repo()`, etc. [src/huggingface_hub/hf_api.py]() |
| **Inference** | Run inference across multiple providers (HF, Replicate, Together, Fal AI, etc.) [README.md:93]() | `InferenceClient`, `AsyncInferenceClient` |
| **Search & Discovery** | List and filter models, datasets, and spaces with metadata [README.md:95]() | `HfApi.list_models()`, `HfApi.list_datasets()` |
| **Model Cards** | Create and manage model documentation with structured metadata [README.md:96]() | `ModelCard`, `DatasetCard`, `SpaceCard` |
| **Framework Integration** | Integrate any ML framework with standardized save/load patterns [docs/source/en/guides/integrations.md:5-20]() | `ModelHubMixin`, `PyTorchModelHubMixin` |
| **File System Interface** | Access Hub as a file system using fsspec protocol [docs/source/en/guides/overview.md:50-56]() | `HfFileSystem` |
| **CLI Tools** | Command-line interface for all Hub operations [README.md:98]() | `hf` command, `tiny-agents` [setup.py:120-125]() |

Sources: [README.md:46-99](), [src/huggingface_hub/__init__.py:54-230](), [docs/source/en/guides/integrations.md:5-20]()

## Installation and Quick Start Overview

For detailed instructions on installation (using `pip`, `uv`, optional extras like `[torch]`, `[hf_xet]`, `[mcp]`), standalone `hf` CLI installers, quick-start usage, and documentation build setups, see [Installation and Quick Start](#1.1).

Sources: [README.md:45-132](), [CONTRIBUTING.md:137-144]()

## Package Structure and Lazy Loading Overview

The library implements a dual lazy-loading mechanism in `src/huggingface_hub/__init__.py` using `_SUBMOD_ATTRS` to ensure fast startup times while preserving static type checking and IDE autocompletion via `TYPE_CHECKING` blocks. For complete details on the `src/huggingface_hub` layout, lazy loader attachments, `__all__` consistency checks, and typing support (`py.typed`), see [Package Structure and Lazy Loading](#1.2).

Sources: [src/huggingface_hub/__init__.py:16-54]()

## Architecture Overview

The library is organized into architectural layers, with `HfApi` serving as the central orchestrator for Hub operations.

**High-Level System Architecture**

```mermaid
graph TB
    subgraph External["External Interfaces"]
        Users["Python Users"]
        CLIUsers["CLI Users"]
        MLFrameworks["ML Frameworks"]
        InferenceUsers["Inference API Users"]
    end
    
    subgraph Library["huggingface_hub Library"]
        subgraph PrimaryInterfaces["Primary Interfaces"]
            HfApi["HfApi<br/>src/huggingface_hub/hf_api.py"]
            CLI["CLI Commands<br/>src/huggingface_hub/cli/hf.py"]
            InferenceClient["InferenceClient<br/>src/huggingface_hub/inference/_client.py"]
            ModelHubMixin["ModelHubMixin<br/>src/huggingface_hub/hub_mixin.py"]
        end
        
        subgraph DataOps["Data Operations"]
            FileDownload["hf_hub_download()<br/>src/huggingface_hub/file_download.py"]
            FileUpload["upload_file/folder<br/>src/huggingface_hub/hf_api.py"]
            SnapshotDownload["snapshot_download()<br/>src/huggingface_hub/_snapshot_download.py"]
            HfFileSystem["HfFileSystem<br/>src/huggingface_hub/hf_file_system.py"]
        end
        
        subgraph Storage["Storage & Cache"]
            CacheSystem["Cache System<br/>blobs/snapshots/refs"]
            XetCache["Xet Chunk Cache<br/>deduplication"]
        end
        
        subgraph Supporting["Supporting Systems"]
            HTTP["HTTP Layer<br/>src/huggingface_hub/utils/_http.py"]
            Auth["Authentication<br/>src/huggingface_hub/utils/_auth.py"]
            RepoCards["Repository Cards<br/>src/huggingface_hub/repocard.py"]
            CommitAPI["Commit Operations<br/>src/huggingface_hub/_commit_api.py"]
        end
    end
    
    subgraph Hub["Hugging Face Hub Platform"]
        HubAPI["Hub REST API"]
        Repositories["Models/Datasets/Spaces"]
        LFSStorage["Git LFS Storage"]
        XetStorage["Xet CAS Storage"]
    end
    
    Users --> HfApi
    Users --> FileDownload
    CLIUsers --> CLI
    MLFrameworks --> ModelHubMixin
    InferenceUsers --> InferenceClient
    
    CLI --> HfApi
    ModelHubMixin --> HfApi
    
    HfApi --> FileDownload
    HfApi --> FileUpload
    HfApi --> RepoCards
    
    FileDownload --> CacheSystem
    FileDownload --> XetCache
    FileUpload --> CommitAPI
    SnapshotDownload --> FileDownload
    HfFileSystem --> HfApi
    
    CommitAPI --> HTTP
    FileDownload --> HTTP
    HfApi --> HTTP
    InferenceClient --> HTTP
    
    HTTP --> Auth
    HTTP --> HubAPI
    
    CommitAPI --> LFSStorage
    CommitAPI --> XetStorage
    HubAPI --> Repositories
```

Sources: [src/huggingface_hub/hf_api.py:1-100](), [src/huggingface_hub/__init__.py:54-585]()

## Key Design Principles

1. **Lazy Loading**: Modules imported on first use via `__init__.py` lazy loader (`_SUBMOD_ATTRS`) to minimize import overhead [src/huggingface_hub/__init__.py:16-46]().
2. **Caching by Default**: All downloads cached using content-addressable storage [src/huggingface_hub/README.md:5-15]().
3. **Resilient HTTP**: Automatic retries with exponential backoff for transient failures [src/huggingface_hub/hf_api.py:119]().
4. **Offline Support**: Graceful degradation when network unavailable via `HF_HUB_OFFLINE` [src/huggingface_hub/constants.py:194-199]().
5. **Multi-Protocol**: Supports standard HTTP, LFS, and Xet for different file sizes [src/huggingface_hub/README.md:60-65]().
6. **Framework Agnostic**: Core functionality independent of ML frameworks [docs/source/en/guides/integrations.md:5-15]().
7. **Backward Compatibility**: Legacy interfaces maintained alongside modern ones [src/huggingface_hub/__init__.py:1-50]().

Sources: [src/huggingface_hub/__init__.py:16-46](), [src/huggingface_hub/constants.py:194-199](), [src/huggingface_hub/utils/_http.py:1-100]()

---

# Page: Installation and Quick Start

# Installation and Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-quality.yml](.github/workflows/python-quality.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [Makefile](Makefile)
- [docs/source/cn/installation.md](docs/source/cn/installation.md)
- [docs/source/de/installation.md](docs/source/de/installation.md)
- [docs/source/en/installation.md](docs/source/en/installation.md)
- [docs/source/en/quick-start.md](docs/source/en/quick-start.md)
- [docs/source/fr/installation.md](docs/source/fr/installation.md)
- [docs/source/hi/installation.md](docs/source/hi/installation.md)
- [docs/source/ko/installation.md](docs/source/ko/installation.md)
- [setup.py](setup.py)
- [src/huggingface_hub/_login.py](src/huggingface_hub/_login.py)
- [src/huggingface_hub/utils/_auth.py](src/huggingface_hub/utils/_auth.py)
- [src/huggingface_hub/utils/_oauth_device.py](src/huggingface_hub/utils/_oauth_device.py)
- [tests/test_auth.py](tests/test_auth.py)

</details>



## Purpose and Scope
This document covers the installation procedures, optional dependency configurations, standalone CLI installers, environment setup, and quick-start workflows for the `huggingface_hub` package. It details how setup configurations (`setup.py`) manage core requirements and optional feature extras (`torch`, `hf_xet`, `mcp`), how standalone installers configure the `hf` command-line interface, and how client authentication and basic repository interactions are initialized.

Sources: [setup.py:1-140](), [docs/source/en/installation.md:1-171]()

---

## Package Requirements and Optional Extras (`setup.py`)

The package metadata and dependency definitions are maintained in `setup.py`. The core requirements (`install_requires`) include essential networking, parsing, and storage libraries, while optional components are grouped into feature-specific extras (`extras_require`).

### Core Dependencies (`install_requires`)
The core installation requires strict version ranges to ensure stability across platforms:
- `click>=8.4.2,<9.0.0` [setup.py:18]() (avoids a broken fish completion script in older click versions)
- `filelock>=3.10.0` [setup.py:19]() (synchronizes concurrent cache access)
- `fsspec>=2023.5.0` [setup.py:20]() (powers `HfFileSystem`)
- `hf-xet>=1.6.0,<2.0.0` (platform-conditional for x86_64, amd64, arm64, aarch64) [setup.py:21]()
- `httpx2>=2.0.0, <3` [setup.py:22]() (HTTP client layer)
- `packaging>=20.9` [setup.py:23]()
- `pyyaml>=5.1` [setup.py:24]()
- `tomli>=1.1.0; python_version<'3.11'` [setup.py:25]() (TOML parser fallback for Python < 3.11)
- `tqdm>=4.42.1` [setup.py:26]() (progress bars)
- `typing-extensions>=4.1.0` [setup.py:27]()

### Optional Extras (`extras_require`)
Optional features can be enabled by installing specific extras:
- **`torch`**: Installs `torch` and `safetensors[torch]` [setup.py:38-41]() for model serialization and tensor integrations.
- **`fastai`**: Installs `toml`, `fastai>=2.4`, and `fastcore>=1.3.27` [setup.py:42-46]() for FastAI Hub integrations.
- **`hf_xet`**: Installs high-performance Xet chunk storage dependencies (`hf-xet`) [setup.py:48]().
- **`mcp`**: Installs `mcp>=1.9.4,<2.0.0` [setup.py:50]() for Model Context Protocol agent tools.
- **`oauth`**: Installs `authlib>=1.8.0`, `fastapi`, and `itsdangerous` [setup.py:32-36]() for OAuth login and webhooks server components.
- **`testing`**: Combines oauth extras with `pytest`, `pytest-cov`, `pytest-asyncio`, `pytest-vcr`, and image/audio libraries (`Pillow`, `soundfile`) [setup.py:52-70]().
- **`dev` / `all`**: Combines testing, quality (`ruff`, `mypy`), and typing extras [setup.py:88-97]().

### Console Scripts and Entry Points
The package registers two primary console entry points via `setuptools` [setup.py:113-119]():
- `hf=huggingface_hub.cli.hf:main` [setup.py:115]()
- `tiny-agents=huggingface_hub.inference._mcp.cli:app` [setup.py:116]()
- `fsspec.specs` implementation: `hf=huggingface_hub.HfFileSystem` [setup.py:118]()

```mermaid
title "Dependency and Entry Point Resolution Architecture"
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Core Python Client"]
        B["CLI Tooling"]
        C["Model Context Protocol"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["install_requires (setup.py:17)"]
        E["entry_points console_scripts (setup.py:113)"]
        F["extras['mcp'] (setup.py:50)"]
    end

    A --> D
    B --> E
    C --> F
```

Sources: [setup.py:1-140]()

---

## Standalone Installers and Virtual Environments

### Python Virtual Environment Setup
It is recommended to isolate package installations inside a Python virtual environment [docs/source/en/installation.md:13-17]():
```bash
python -m venv .venv
source .venv/bin/activate  # On Linux/macOS
.venv/Scripts/activate     # On Windows
pip install --upgrade huggingface_hub
```

### Standalone `hf` CLI Installers
The `hf` command-line interface can be installed independently without manually configuring a Python environment using dedicated bootstrap scripts [docs/source/en/installation.md:105-120]():
- **macOS / Linux**:
  ```bash
  curl -LsSf https://hf.co/cli/install.sh | bash
  ```
- **Windows (PowerShell)**:
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://hf.co/cli/install.ps1 | iex"
  ```
Upgrades can be performed via `hf update`, which detects the installation method (standalone script, Homebrew, or `pip`) and invokes the corresponding upgrade command [docs/source/en/installation.md:121]().

Sources: [docs/source/en/installation.md:1-171]()

---

## Quick-Start Usage & Core API Validation

Once installed, the integrity of the installation can be validated by querying model metadata through `model_info` [docs/source/en/installation.md:136-140]():

```python
from huggingface_hub import model_info
print(model_info('gpt2'))
```

### Downloading Files
To download single files with local caching semantics, use `hf_hub_download` [docs/source/en/quick-start.md:32-46]():
```python
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="google/pegasus-xsum", filename="config.json")
```
Specific revisions (branches, tags, or full commit hashes) can be targeted via the `revision` parameter [docs/source/en/quick-start.md:48-59]().

### Creating Repositories
Repository lifecycle operations are managed using the `HfApi` class [docs/source/en/quick-start.md:135-150]():
```python
from huggingface_hub import HfApi
api = HfApi()
api.create_repo(repo_id="super-cool-model", private=True)
```

Sources: [docs/source/en/installation.md:1-171](), [docs/source/en/quick-start.md:1-154]()

---

## Authentication Workflow and Token Resolution

The library supports multiple authentication layers managed by `src/huggingface_hub/_login.py` and `src/huggingface_hub/utils/_auth.py`.

### Login Mechanics
The `login()` function handles user authentication either via direct token ingestion or through an interactive OAuth device flow [src/huggingface_hub/_login.py:57-118]():
```python
from huggingface_hub import login
login()
```
When a token is passed directly, `_validate_and_save_token` verifies it against the Hub API and persists it to `constants.HF_TOKEN_PATH` [src/huggingface_hub/_login.py:107]().

### Token Retrieval Order (`get_token`)
When making requests, `get_token()` resolves the active access token in the following priority order [src/huggingface_hub/utils/_auth.py:60-86]():
1. OIDC Token Exchange (`_get_token_from_oidc()`, used in Trusted Publishers / CI environments)
2. Environment Variables (`HF_TOKEN` or `HUGGING_FACE_HUB_TOKEN`) via `_get_token_from_environment()`
3. Stored Token File (`constants.HF_TOKEN_PATH`) via `_get_token_from_file_refreshed()`
4. Google Colab Secrets Vault (`_get_token_from_google_colab()`)

```mermaid
title "Authentication and Token Resolution Pipeline"
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User Login Request"]
        B["API Client Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C["login() src/huggingface_hub/_login.py:57"]
        D["get_token() src/huggingface_hub/utils/_auth.py:60"]
        E["_get_token_from_oidc()"]
        F["_get_token_from_environment()"]
        G["_get_token_from_file_refreshed()"]
        H["_get_token_from_google_colab()"]
    end

    A --> C
    B --> D
    D --> E
    E -->|Fallback| F
    F -->|Fallback| G
    G -->|Fallback| H
```

Sources: [src/huggingface_hub/_login.py:57-118](), [src/huggingface_hub/utils/_auth.py:60-86]()

---

## Documentation Build and Development Setup

For developers contributing to `huggingface_hub`, quality assurance and style guidelines are enforced through a `Makefile` [Makefile:1-40]() and CI workflows [.github/workflows/python-quality.yml:1-57]().

### Quality Checks
To execute static analysis, linters, and type checkers locally:
```bash
make quality
```
This runs `ruff check` on source files, checks static imports, verifies inference parameters, executes `ty check src`, and validates static type hints with `mypy` [Makefile:7-17]().

Sources: [Makefile:1-40](), [.github/workflows/python-quality.yml:1-57]()

---

# Page: Package Structure and Lazy Loading

# Package Structure and Lazy Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/source/fr/_toctree.yml](docs/source/fr/_toctree.yml)
- [docs/source/fr/guides/integrations.md](docs/source/fr/guides/integrations.md)
- [docs/source/fr/index.md](docs/source/fr/index.md)
- [docs/source/fr/quick-start.md](docs/source/fr/quick-start.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [src/huggingface_hub/py.typed](src/huggingface_hub/py.typed)
- [tests/test_hf_api.py](tests/test_hf_api.py)
- [utils/check_all_variable.py](utils/check_all_variable.py)

</details>



This page details the structural layout of the `src/huggingface_hub` package, the lazy-loading implementation used in `src/huggingface_hub/__init__.py` to optimize import performance, the automated consistency checks for `__all__`, and PEP 561 type hinting support via `py.typed`.

---

## 1. Directory Layout of `src/huggingface_hub`

The `src/huggingface_hub` package houses the official Python client for the Hugging Face Hub. Its directory structure separates core HTTP clients, authentication routines, repository operations, caching subsystems, and command-line interfaces.

* Core package initialization and lazy loading: `[src/huggingface_hub/__init__.py:1-46]()`
* Global configuration constants and environment variables: `[src/huggingface_hub/constants.py:1-199]()`
* Central API client (`HfApi`): `[src/huggingface_hub/hf_api.py:1-143]()`
* Typing marker: `[src/huggingface_hub/py.typed:1-1]()`

Sources: `[src/huggingface_hub/__init__.py:1-46](), [src/huggingface_hub/constants.py:1-199](), [src/huggingface_hub/hf_api.py:1-143]()`

---

## 2. Lazy Loading Mechanism in `__init__.py`

To prevent importing all internal submodules, third-party dependencies, and heavy client classes during a simple top-level import (e.g., `from huggingface_hub import hf_hub_download`), the package implements a dual-mode loading strategy vendored from `scientific-python/lazy_loader` `[src/huggingface_hub/__init__.py:16-46]()`.

```mermaid
graph TD
    UserImport["User Import: 'from huggingface_hub import hf_hub_download'"] --> InitFile["src/huggingface_hub/__init__.py"]
    InitFile --> ModeCheck{Type Checking or Runtime?}
    ModeCheck -->|Runtime Normal Mode| SubmodDict["_SUBMOD_ATTRS mapping in __init__.py"]
    ModeCheck -->|Static Analysis TYPE_CHECKING| StaticImports["Direct imports in if TYPE_CHECKING block"]
    SubmodDict --> LazyAttach["Dynamic attribute attachment via importlib"]
    LazyAttach --> FileDownload["Lazy load 'file_download' module on first access"]
    StaticImports --> IDEAutocomplete["Full IDE Autocomplete & Static Typing"]

    subgraph "Code Entity Space"
        InitFile
        SubmodDict
        LazyAttach
        FileDownload
        StaticImports
    end

    subgraph "Natural Language Space"
        UserImport
        ModeCheck
        IDEAutocomplete
    end
```

### Dual-Mode Execution
1. **Normal Runtime Mode**: Submodules and functions are registered in `_SUBMOD_ATTRS` `[src/huggingface_hub/__init__.py:54-230]()`. They are exposed as top-level attributes but are dynamically imported via `importlib` only when first accessed.
2. **Static Check Mode**: When statically analyzed by type checkers or IDEs (`if TYPE_CHECKING:`), all modules and functions are imported directly at the bottom of the module to ensure autocomplete and type checks function correctly `[src/huggingface_hub/__init__.py:22-30]()`.

Sources: `[src/huggingface_hub/__init__.py:16-230]()`

---

## 3. Consistency Checks for `__all__`

Because module definitions are split between `_SUBMOD_ATTRS` and explicit static imports for type checkers, `huggingface_hub` enforces synchronization using an automated validation script `[utils/check_all_variable.py:16-104]()`.

```mermaid
graph TD
    CLIInvoke["CLI Command: python utils/check_all_variable.py"] --> ParseScript["parse_all_definition() in check_all_variable.py"]
    ParseScript --> ReadInit["Read src/huggingface_hub/__init__.py"]
    ReadInit --> CompareAttrs["Compare current __all__ with sorted keys in _SUBMOD_ATTRS"]
    CompareAttrs --> MatchCheck{Match?}
    MatchCheck -->|Yes| SuccessExit["Exit 0: All good!"]
    MatchCheck -->|No| FixCheck{Update Flag Set?}
    FixCheck -->|Yes| RewriteInit["Rewrite __all__ in __init__.py via format_all_definition()"]
    FixCheck -->|No| ErrorExit["Exit 1: Consistency Mismatch Error"]

    subgraph "Code Entity Space"
        CLIInvoke
        ParseScript
        ReadInit
        CompareAttrs
        RewriteInit
    end

    subgraph "Natural Language Space"
        MatchCheck
        SuccessExit
        FixCheck
        ErrorExit
    end
```

The script `[utils/check_all_variable.py:62-104]()` parses `_SUBMOD_ATTRS` `[src/huggingface_hub/__init__.py:54-230]()`, compiles the expected alphabetical list of exported attributes, and validates it against the `__all__` block. Developers run `make style` or `python utils/check_all_variable.py --update` to synchronize discrepancies.

Sources: `[src/huggingface_hub/__init__.py:54-230](), [utils/check_all_variable.py:16-104]()`

---

## 4. PEP 561 Typing Support (`py.typed`)

To signal to type checkers (such as `mypy`, `pyright`, and IDE language servers) that `huggingface_hub` supports inline type annotations, the package includes an empty `py.typed` marker file located at `src/huggingface_hub/py.typed` `[src/huggingface_hub/py.typed:1-1]()`.

This file is explicitly included in distribution builds by referencing it in `MANIFEST.in`:
```text
include src/huggingface_hub/templates/modelcard_template.md
include src/huggingface_hub/templates/datasetcard_template.md
include src/huggingface_hub/py.typed
```
`[MANIFEST.in:1-3]()`

Sources: `[src/huggingface_hub/py.typed:1-1](), [MANIFEST.in:1-3]()`

---

# Page: Core API Client (HfApi)

# Core API Client (HfApi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/cn/guides/search.md](docs/source/cn/guides/search.md)
- [docs/source/de/guides/search.md](docs/source/de/guides/search.md)
- [docs/source/en/guides/collections.md](docs/source/en/guides/collections.md)
- [docs/source/en/guides/search.md](docs/source/en/guides/search.md)
- [docs/source/en/package_reference/hf_api.md](docs/source/en/package_reference/hf_api.md)
- [docs/source/ko/guides/search.md](docs/source/ko/guides/search.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [src/huggingface_hub/utils/endpoint_helpers.py](src/huggingface_hub/utils/endpoint_helpers.py)
- [tests/test_endpoint_helpers.py](tests/test_endpoint_helpers.py)
- [tests/test_hf_api.py](tests/test_hf_api.py)

</details>



The `HfApi` class serves as the central HTTP-based Python client for programmatic interaction with the Hugging Face Hub [src/huggingface_hub/hf_api.py:1896-1982](). It provides a unified, stateful interface for managing repositories, transferring files, querying metadata, and executing administrative or community operations.

As a parent page, this document outlines the high-level architecture, initialization patterns, authentication mechanisms, and core method families of `HfApi`, while delegating deep technical implementations to its dedicated child pages.

```mermaid
graph TB
    subgraph "HfApi Core Client"
        Init["HfApi.__init__()<br/>[src/huggingface_hub/hf_api.py:1896-1982]()"]
        Auth["Token & Session Management<br/>[src/huggingface_hub/utils/_auth.py:1-200]()"]
        Methods["Method Families"]
    end

    subgraph "Child Pages"
        RepoOps["2.1 Repository Operations"]
        DownloadSys["2.2 File Download System"]
        UploadSys["2.3 File Upload System"]
        CommitAPI["2.4 Commit API & Backends"]
        CacheArch["2.5 Cache Architecture"]
    end

    Init --> Auth
    Auth --> Methods
    Methods --> RepoOps
    Methods --> DownloadSys
    Methods --> UploadSys
    Methods --> CommitAPI
    Methods --> CacheArch
```

**Core API Client and Subsystem Architecture**

Sources: [src/huggingface_hub/hf_api.py:1896-1982](), [src/huggingface_hub/utils/_auth.py:1-200]()

---

## HfApi Initialization and Configuration

The `HfApi` constructor accepts global configuration parameters that apply across all subsequent API calls made by that client instance. This allows users to target private Hub instances, supply non-persisted authentication tokens, or configure telemetry [docs/source/en/package_reference/hf_api.md:5-28]().

```mermaid
graph TB
    subgraph "Instantiation"
        API["HfApi(endpoint, token, library_name)"]
    end
    
    subgraph "Resolution Flow"
        TokenParam["1. Explicit token parameter"]
        EnvToken["2. get_token() helper<br/>(HF_TOKEN, Colab, cache file)"]
        EndpointConf["Endpoint configuration<br/>(constants.ENDPOINT or custom URL)"]
        
        TokenParam --> EnvToken
    end
    
    API --> TokenParam
    API --> EndpointConf
```

**HfApi Initialization Flow**

Sources: [src/huggingface_hub/hf_api.py:1896-1982](), [src/huggingface_hub/utils/_auth.py:1-200]()

### Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `endpoint` | `str` | Hub API base URL | `constants.ENDPOINT` [src/huggingface_hub/constants.py:69]() |
| `token` | `str \| bool` | Authentication token | `None` (auto-resolved) [src/huggingface_hub/hf_api.py:1896-1982]() |
| `library_name` | `str` | Client library identifier for telemetry | `None` [src/huggingface_hub/hf_api.py:1896-1982]() |
| `library_version` | `str` | Client library version | `None` [src/huggingface_hub/hf_api.py:1896-1982]() |
| `user_agent` | `str \| dict` | Additional user agent metadata | `None` [src/huggingface_hub/hf_api.py:1896-1982]() |

Sources: [src/huggingface_hub/hf_api.py:1896-1982](), [src/huggingface_hub/constants.py:69]()

---

## Overview of Method Families

The `HfApi` class organizes over 150 methods into functional domains. Most methods accept standard parameters such as `repo_id`, `repo_type`, and `revision`, normalized via internal validation decorators [src/huggingface_hub/utils/_validators.py:1-200]().

```mermaid
graph LR
    HfApi["HfApi Instance"]
    
    subgraph "Method Families"
        Repo["Repositories<br/>[Section 2.1]"]
        Download["Downloads<br/>[Section 2.2]"]
        Upload["Uploads<br/>[Section 2.3]"]
        Commit["Commits<br/>[Section 2.4]"]
        Cache["Cache Management<br/>[Section 2.5]"]
    end
    
    HfApi --> Repo
    HfApi --> Download
    HfApi --> Upload
    HfApi --> Commit
    HfApi --> Cache
```

**HfApi Method Families**

Sources: [src/huggingface_hub/hf_api.py:1984-5500]()

---

## Child Pages Overview

For comprehensive documentation on specific subsystems, consult the corresponding child pages:

- **[Repository Operations](#2.1)** — Covers the repository lifecycle (`create_repo`, `delete_repo`, `move_repo`, `duplicate_repo`), repository settings, branches and tags, existence checks, search and listing endpoints (`list_models`, `list_datasets`, `list_spaces`), metadata retrieval via `repo_info()`, and pagination helpers.
- **[File Download System](#2.2)** — Covers `hf_hub_download`, `snapshot_download`, metadata HEAD requests, tree caching, `local_dir` execution modes, dry-runs, offline mode enforcement, and robust retry/resume behavior.
- **[File Upload System](#2.3)** — Covers `upload_file`, `upload_folder`, `upload_large_folder`, the upload pipeline, `CommitScheduler` and TensorBoard loggers, alongside strategies for handling large files.
- **[Commit API and Storage Backends](#2.4)** — Covers `CommitOperationAdd`, `CommitOperationDelete`, `CommitOperationCopy`, preupload mechanisms, the LFS protocol implementation (`lfs.py`, `utils/_lfs.py`), Xet chunk storage integration, and atomic multi-file commits.
- **[Cache Architecture](#2.5)** — Covers the dual cache system layout (`blobs/`, `snapshots/`, `refs/`, `.locks/`, `.no_exist`), `HFCacheInfo` scanning and deletion strategies, assets cache, tree cache, Xet chunk cache, and folder verification utilities.

Sources: [src/huggingface_hub/hf_api.py:1896-5500](), [src/huggingface_hub/__init__.py:54-230]()

---

# Page: Repository Operations

# Repository Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cn/guides/repository.md](docs/source/cn/guides/repository.md)
- [docs/source/cn/index.md](docs/source/cn/index.md)
- [docs/source/cn/quick-start.md](docs/source/cn/quick-start.md)
- [docs/source/de/guides/repository.md](docs/source/de/guides/repository.md)
- [docs/source/en/guides/repository.md](docs/source/en/guides/repository.md)
- [docs/source/en/package_reference/hf_file_system.md](docs/source/en/package_reference/hf_file_system.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/cli/repos.py](src/huggingface_hub/cli/repos.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [src/huggingface_hub/utils/_pagination.py](src/huggingface_hub/utils/_pagination.py)
- [src/huggingface_hub/utils/_telemetry.py](src/huggingface_hub/utils/_telemetry.py)
- [tests/test_hf_api.py](tests/test_hf_api.py)
- [tests/test_utils_pagination.py](tests/test_utils_pagination.py)
- [tests/test_utils_telemetry.py](tests/test_utils_telemetry.py)

</details>



This page documents repository lifecycle management: creating, deleting, moving, duplicating, updating settings, managing branches and tags, checking existence, searching and listing endpoints, metadata retrieval, and pagination helpers. These operations are handled primarily through the `HfApi` class [src/huggingface_hub/hf_api.py:1587-2057]() and form the foundation for working with repositories on the Hugging Face Hub via HTTP rather than standard Git commands.

---

## 1. Repository Operations Architecture

Repository operations are implemented as methods on the `HfApi` class and communicate with the Hub backend via HTTP requests. 

```mermaid
flowchart TD
    HfApi["HfApi (src/huggingface_hub/hf_api.py)"]
    
    subgraph Lifecycle["Repository Lifecycle"]
        create_repo["create_repo()"]
        delete_repo["delete_repo()"]
        move_repo["move_repo()"]
        duplicate_repo["duplicate_repo()"]
    end
    
    subgraph Metadata["Repository Metadata & Existence"]
        repo_exists["repo_exists()"]
        revision_exists["revision_exists()"]
        file_exists["file_exists()"]
        model_info["model_info()"]
        dataset_info["dataset_info()"]
        space_info["space_info()"]
    end
    
    subgraph Refs["Branches & Tags"]
        list_repo_refs["list_repo_refs()"]
        create_branch["create_branch()"]
        create_tag["create_tag()"]
    end

    subgraph Pagination["Listing & Pagination"]
        list_user_repos["list_user_repos()"]
        paginate["utils._pagination.paginate()"]
    end
    
    HfApi --> Lifecycle
    HfApi --> Metadata
    HfApi --> Refs
    HfApi --> Pagination
```

Sources:
- [src/huggingface_hub/hf_api.py:1587-2057]()
- [src/huggingface_hub/hf_api.py:4806-4877]()
- [src/huggingface_hub/utils/_pagination.py:27-66]()

---

## 2. Repository Lifecycle: Create, Delete, Move, and Duplicate

### Creating Repositories
The `create_repo` method initializes an empty repository on the Hub [src/huggingface_hub/hf_api.py:4806-4877](). It supports specifying repository types (`model`, `dataset`, `space`, `bucket`), visibility (`private`, `public`), region constraints (`region`), and enterprise resource groups (`resource_group_id`).

```python
from huggingface_hub import HfApi

api = HfApi()

# Create a model repository (default type)
repo_url = api.create_repo(repo_id="username/my-awesome-model")

# Create a dataset repository with specific settings
repo_url = api.create_repo(
    repo_id="username/my-dataset", 
    repo_type="dataset", 
    private=True,
    exist_ok=True
)
```

The method returns a `RepoUrl` object encapsulating properties like `endpoint`, `namespace`, `repo_name`, `repo_id`, `repo_type`, and `url` [src/huggingface_hub/hf_api.py:591-650]().

Sources:
- [src/huggingface_hub/hf_api.py:591-650]()
- [src/huggingface_hub/hf_api.py:4806-4877]()
- [docs/source/en/guides/repository.md:61-117]()

### Deleting Repositories
Repositories are permanently deleted via `delete_repo` [src/huggingface_hub/hf_api.py:4878-4948](). Setting `missing_ok=True` suppresses errors if the repository does not exist.

```python
api.delete_repo(repo_id="username/my-corrupted-dataset", repo_type="dataset", missing_ok=True)
```

Sources:
- [src/huggingface_hub/hf_api.py:4878-4948]()
- [docs/source/en/guides/repository.md:118-139]()

### Moving and Renaming Repositories
The `move_repo` method handles renaming or transferring repositories across namespaces (e.g., from user namespace to organization namespace) [src/huggingface_hub/hf_api.py:5036-5142](). Both `from_id` and `to_id` must follow the `"namespace/repo_name"` format.

```python
api.move_repo(from_id="username/old-name", to_id="username/new-name")
```

Sources:
- [src/huggingface_hub/hf_api.py:5036-5142]()

### Duplicating Repositories
Repositories (especially Spaces, models, and datasets) can be fully cloned with git history preserved using `duplicate_repo` or `duplicate_space` [docs/source/en/guides/repository.md:140-159]().

Sources:
- [docs/source/en/guides/repository.md:140-159]()

---

## 3. Existence Checks

The library provides lightweight methods to check the existence of repositories, revisions, and specific files without downloading full payloads [tests/test_hf_api.py:126-158]().

```mermaid
sequenceDiagram
    participant User
    participant HfApi
    participant Hub[Hub API Endpoint]
    
    User->>HfApi: repo_exists("username/my-model")
    HfApi->>Hub: HEAD /api/models/username/my-model
    Hub-->>HfApi: 200 OK / 404 Not Found
    HfApi-->>User: bool
    
    User->>HfApi: revision_exists("username/my-model", "main")
    HfApi->>Hub: HEAD /api/models/username/my-model/revision/main
    Hub-->>HfApi: 200 OK / 404 Not Found
    HfApi-->>User: bool
    
    User->>HfApi: file_exists("username/my-model", "file.txt")
    HfApi->>Hub: HEAD /{repo_id}/resolve/{revision}/file.txt
    Hub-->>HfApi: 200 OK / 404 Not Found
    HfApi-->>User: bool
```

- `repo_exists(repo_id, repo_type=None, token=...)` checks if a repository exists and is accessible.
- `revision_exists(repo_id, revision, repo_type=None, token=...)` verifies if a specific git branch, tag, or commit OID exists.
- `file_exists(repo_id, filename, revision=None, repo_type=None, token=...)` checks for the presence of a file at a specific revision [tests/test_hf_api.py:126-158]().

Sources:
- [tests/test_hf_api.py:126-158]()

---

## 4. Metadata Retrieval and Expansion

To inspect repository contents, configuration, and attributes, `HfApi` exposes generic and type-specific metadata retrieval methods.

```python
# Type-specific metadata retrieval
model_info = api.model_info("username/my-model", expand=["siblings", "cardData", "config"])
dataset_info = api.dataset_info("username/my-dataset")
space_info = api.space_info("username/my-space")
```

- **`ModelInfo`** (`[src/huggingface_hub/hf_api.py:803-999]()`): Contains `id`, `author`, `sha`, `downloads`, `likes`, `tags`, `pipeline_tag`, `library_name`, `card_data`, and `siblings`.
- **`DatasetInfo`** (`[src/huggingface_hub/hf_api.py:1002-1134]()`): Contains `id`, `author`, `sha`, `downloads`, `likes`, `tags`, `card_data`, and `siblings`.
- **`SpaceInfo`** (`[src/huggingface_hub/hf_api.py:1137-1283]()`): Contains `id`, `author`, `sha`, `likes`, `sdk`, `stage`, `hardware`, and `runtime`.

Sources:
- [src/huggingface_hub/hf_api.py:803-999]()
- [src/huggingface_hub/hf_api.py:1002-1134]()
- [src/huggingface_hub/hf_api.py:1137-1283]()
- [src/huggingface_hub/hf_api.py:2058-2134]()

---

## 5. Search, Listing Endpoints, and Pagination Helpers

### Listing User Repositories
Repositories owned by a user or an organization can be listed using `list_user_repos` [docs/source/en/guides/repository.md:29-46, src/huggingface_hub/cli/repos.py:115-170]().

```python
from huggingface_hub import HfApi

api = HfApi()
repos = list(api.list_user_repos(namespace="my-org"))
```

### Pagination Helpers
Pagination over large Hub search and listing endpoints is handled natively via `paginate` and `_paginate_pages` in `src/huggingface_hub/utils/_pagination.py` [src/huggingface_hub/utils/_pagination.py:27-66](). They parse HTTP link headers (following the GitHub API standard format) to fetch subsequent pages lazily.

```python
from huggingface_hub.utils import paginate

for repo_dict in paginate("https://huggingface.co/api/models", params={"limit": 100}, headers={}):
    print(repo_dict["id"])
```

Sources:
- [src/huggingface_hub/utils/_pagination.py:27-66]()
- [tests/test_utils_pagination.py:8-64]()
- [docs/source/en/guides/repository.md:29-46]()

---

## 6. Branches, Tags, and Git References

Git references (branches and tags) are managed directly via `HfApi` methods [docs/source/de/guides/repository.md:78-117]().

```python
from huggingface_hub import create_branch, create_tag, list_repo_refs

# List all git references (branches and tags)
refs = list_repo_refs("bigcode/the-stack", repo_type="dataset")

# Create a new branch
create_branch("Matthijs/speecht5-tts-demo", repo_type="space", branch="handle-dog-speaker")

# Create a tag from a revision
create_tag("bigcode/the-stack", repo_type="dataset", revision="v0.1-release", tag="v0.1.1")
```

Sources:
- [docs/source/de/guides/repository.md:78-117]()

---

## 7. Repository Settings and Gating

Repository configuration options—such as visibility, gating status, and storage features—are adjusted using `update_repo_settings` [src/huggingface_hub/hf_api.py:4949-5035]().

```python
# Configure privacy and manual gating access control
api.update_repo_settings(
    repo_id="username/my-model",
    private=True,
    gated="manual",
    xet_enabled=True
)
```

Access requests for manually gated repos are managed via helpers like `list_pending_access_requests`, `accept_access_request`, and `reject_access_request` [src/huggingface_hub/hf_api.py:8238-8278]().

Sources:
- [src/huggingface_hub/hf_api.py:4949-5035]()
- [src/huggingface_hub/hf_api.py:8238-8278]()

---

## 8. Deprecated Git-based Repository Management

The legacy `Repository` class provides a local Git wrapper approach (`clone`, `git_add`, `git_commit`, `git_push`) [src/huggingface_hub/repository.py:426-1164](). However, it is deprecated in favor of the HTTP-based `HfApi` workflows to avoid cloning large multi-gigabyte weight repositories locally.

Sources:
- [src/huggingface_hub/repository.py:426-1164]()

---

# Page: File Download System

# File Download System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/_local_folder.py](src/huggingface_hub/_local_folder.py)
- [src/huggingface_hub/_snapshot_download.py](src/huggingface_hub/_snapshot_download.py)
- [src/huggingface_hub/_tree_cache.py](src/huggingface_hub/_tree_cache.py)
- [src/huggingface_hub/file_download.py](src/huggingface_hub/file_download.py)
- [tests/test_file_download.py](tests/test_file_download.py)
- [tests/test_local_folder.py](tests/test_local_folder.py)
- [tests/test_snapshot_download.py](tests/test_snapshot_download.py)
- [tests/test_tree_cache.py](tests/test_tree_cache.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Purpose and Scope

This document details the file download subsystem in `huggingface_hub`, covering single file downloads via `hf_hub_download`, full repository snapshots via `snapshot_download`, metadata retrieval (`get_hf_file_metadata`), tree caching (`_tree_cache.py`), local directory integration (`_local_folder.py`), dry-run handling, offline execution, and resume/retry semantics. For information on local cache storage layouts, see [Cache Architecture](#2.5). For file uploads, see [File Upload System](#2.3).

**Sources:** [src/huggingface_hub/file_download.py:1-50](), [src/huggingface_hub/_snapshot_download.py:1-30]()

---

## Overview and Architecture

The file download architecture centers around two primary user-facing entrypoints: `hf_hub_download` for fetching individual versioned files, and `snapshot_download` for retrieving complete repository trees. Underneath, these functions coordinate metadata resolution through HTTP HEAD requests, check local content-addressable storage or `local_dir` caches, and execute HTTP streams or Xet chunk transfers.

### Diagram: Code Entity Architecture for Downloads

```mermaid
graph TD
    UserCode["User Code"] --> HfHubDownload["hf_hub_download() src/huggingface_hub/file_download.py"]
    UserCode --> SnapshotDownload["snapshot_download() src/huggingface_hub/_snapshot_download.py"]

    HfHubDownload --> TryCache["try_to_load_from_cache()"]
    HfHubDownload --> GetMeta["get_hf_file_metadata()"]
    SnapshotDownload --> ListTree["HfApi.list_repo_tree() / repo_info()"]
    SnapshotDownload --> ReadTreeCache["read_tree_cache() src/huggingface_hub/_tree_cache.py"]

    GetMeta --> HfFileMeta["HfFileMetadata dataclass"]
    GetMeta --> HttpStream["http_stream_backoff()"]
    GetMeta --> XetGet["xet_get() / hf_xet"]

    HttpStream --> BlobsDir["Blobs Store (cache/blobs/)"]
    XetGet --> XetCache["Xet Chunk Cache"]

    BlobsDir --> SnapshotsDir["Snapshots Symlink (cache/snapshots/)"]
    SnapshotDownload --> LocalDirMode["_local_folder.py / get_local_download_paths()"]
```

**Sources:** [src/huggingface_hub/file_download.py:1-188](), [src/huggingface_hub/_snapshot_download.py:1-144](), [src/huggingface_hub/_tree_cache.py:1-113]()

---

## Single File Download and Metadata

### URL Construction and Metadata HEAD Requests

When `hf_hub_download` is invoked, it first resolves the target URL using `hf_hub_url` and calls `get_hf_file_metadata` to fetch version info via an HTTP HEAD request.

```mermaid
graph TD
    Start["hf_hub_download()"] --> CheckCache["try_to_load_from_cache()"]
    CheckCache -->|Cache Miss| MetaReq["get_hf_file_metadata()"]
    MetaReq --> HeadCall["HTTP HEAD /resolve/ endpoint"]
    HeadCall --> ParseHeaders["Parse Headers: ETag, X-Repo-Commit, Content-Length, X-Xet-*"]
    ParseHeaders --> ReturnMeta["Return HfFileMetadata"]
    ReturnMeta --> AcquireLock["WeakFileLock"]
    AcquireLock --> ExecuteDownload["http_get() or xet_get()"]
```

**Sources:** [src/huggingface_hub/file_download.py:134-179](), [src/huggingface_hub/file_download.py:746-920]()

### Download Strategies (`http_get` vs `xet_get`)

- **HTTP Strategy (`http_get`)**: Manages streaming responses using `http_stream_backoff()`, honoring `Range` headers for resumption, and updating a `tqdm` progress bar. It retries automatically upon network errors (`_DEFAULT_RETRY_ON_EXCEPTIONS`).
- **Xet Strategy (`xet_get`)**: Interacts with the `hf_xet` runtime package to download content-addressable chunks from S3-backed storage, utilizing connection info refreshed via `xet_connection_info_refresh_url`.

**Sources:** [src/huggingface_hub/file_download.py:310-572](), [src/huggingface_hub/utils/_http.py:49-57]()

---

## Repository Snapshots and Tree Caching

### Snapshot Execution Flow

`snapshot_download` retrieves all matching files in a repository at a given revision. It inspects repository siblings or calls `list_repo_tree` for large repositories, filters objects using `filter_repo_objects`, and dispatches concurrent worker tasks via `hf_thread_map`.

```mermaid
graph TD
    Start["snapshot_download()"] --> GetRepoInfo["api.repo_info() or api.list_repo_tree()"]
    GetRepoInfo --> FilterObjs["filter_repo_objects(allow_patterns, ignore_patterns)"]
    FilterObjs --> CheckDryRun{"dry_run == True?"}
    CheckDryRun -->|Yes| ReturnDryRun["Return list[DryRunFileInfo]"]
    CheckDryRun -->|No| CheckTreeCache["Read/Write Tree Cache _tree_cache.py"]
    CheckTreeCache --> ParallelDownload["hf_thread_map(hf_hub_download, files, max_workers=8)"]
    ParallelDownload --> FinishSnapshot["Return storage_folder path"]
```

**Sources:** [src/huggingface_hub/_snapshot_download.py:123-400]()

### Tree Caching Mechanism (`_tree_cache.py`)

Repository file listings at immutable commit hashes never change. `_tree_cache.py` caches these directory trees locally as human-readable JSON files under `<tree_cache_folder>/trees/<commit_hash>.json`. 

- **Format Version**: Managed by `TREE_CACHE_FORMAT_VERSION = 1` [src/huggingface_hub/_tree_cache.py:47]().
- **In-Memory Memoization**: Parsed tree entries are kept in `_IN_MEMORY_TREE_CACHE` guarded by `_IN_MEMORY_TREE_CACHE_LOCK` to eliminate redundant disk reads [src/huggingface_hub/_tree_cache.py:49-51]().
- **Xet Optimization**: For Xet-enabled files, metadata is reconstructed directly from the cached tree listing, bypassing per-file HTTP HEAD requests entirely.

**Sources:** [src/huggingface_hub/_tree_cache.py:1-152](), [tests/test_tree_cache.py:150-168]()

---

## Local Directory Mode (`local_dir`)

When `local_dir` is specified, `snapshot_download` and `hf_hub_download` bypass the centralized hub cache (`~/.cache/huggingface/hub`) and replicate the repository structure directly inside the provided target folder.

- **Download Metadata Directory**: A `.cache/huggingface/download/` folder is initialized at the root of `local_dir` [src/huggingface_hub/_local_folder.py:20-29]().
- **Metadata Files**: Each downloaded file has a corresponding `.metadata` file tracking its etag, commit hash, and timestamp, secured via `WeakFileLock` [src/huggingface_hub/_local_folder.py:36-49]().
- **Security Validation**: `_validate_relative_filename()` guards against path traversal attacks (e.g., parent directory escapes, absolute paths, Windows UNC shares) when materializing files on disk [src/huggingface_hub/_local_folder.py:195-205]().

**Sources:** [src/huggingface_hub/_local_folder.py:1-205](), [tests/test_local_folder.py:88-137]()

---

## Offline Mode, Error Handling, and Retries

### Offline Operation

The download system respects offline settings through `local_files_only=True` or the `HF_HUB_OFFLINE=1` environment variable. When enabled, requests skip network probes and rely exclusively on `try_to_load_from_cache()` to locate existing entries, raising `LocalEntryNotFoundError` if a file is missing.

**Sources:** [src/huggingface_hub/file_download.py:944-1000](), [tests/test_snapshot_download.py:49-61]()

### Exception Hierarchy

Download failures raise domain-specific exceptions defined in `errors.py`:
- `RepositoryNotFoundError`: Raised on 401/403/404 repository lookup failures.
- `GatedRepoError`: Raised when attempting to access gated repositories without proper authorization.
- `RevisionNotFoundError`: Raised when a specific Git revision or commit hash does not exist.
- `EntryNotFoundError`: Raised when an individual requested file path is absent from the repo.
- `LocalEntryNotFoundError`: Raised when operating offline and the requested file is not cached.

**Sources:** [src/huggingface_hub/errors.py:1-500](), [src/huggingface_hub/file_download.py:29-37]()

---

# Page: File Upload System

# File Upload System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/download.md](docs/source/en/guides/download.md)
- [docs/source/en/guides/upload.md](docs/source/en/guides/upload.md)
- [docs/source/en/package_reference/environment_variables.md](docs/source/en/package_reference/environment_variables.md)
- [src/huggingface_hub/_commit_scheduler.py](src/huggingface_hub/_commit_scheduler.py)
- [src/huggingface_hub/_tensorboard_logger.py](src/huggingface_hub/_tensorboard_logger.py)
- [src/huggingface_hub/_upload_pipeline.py](src/huggingface_hub/_upload_pipeline.py)
- [src/huggingface_hub/utils/_xet_progress_reporting.py](src/huggingface_hub/utils/_xet_progress_reporting.py)
- [tests/test_commit_scheduler.py](tests/test_commit_scheduler.py)
- [tests/test_upload_pipeline.py](tests/test_upload_pipeline.py)
- [tests/test_xet_progress_reporting.py](tests/test_xet_progress_reporting.py)

</details>



## Purpose and Scope

This document describes the file upload system in `huggingface_hub`, which provides mechanisms to upload files and folders to repositories on the Hugging Face Hub. The system handles multiple upload strategies based on file size and type, supports atomic multi-file commits, streamed multi-commit pipelines on top of the Xet upload protocol, scheduled background uploads, and TensorBoard logging.

For downloading files from the Hub, see [File Download System](#2.2). For the underlying commit API and storage backends that power uploads, see [Commit API and Storage Backends](#2.4).

Sources: [docs/source/en/guides/upload.md:1-117](), [src/huggingface_hub/_upload_pipeline.py:1-31]()

## Upload Architecture Overview

The upload system provides primary entry points with different use cases, resilience properties, and performance characteristics:

| Function / Class | Use Case | Commit Behavior | Resilience & Streaming |
|------------------|----------|-----------------|------------------------|
| `upload_file` | Single file upload | Single atomic commit | Standard retry |
| `upload_folder` | Standard folder upload | Single atomic commit | Streamed via Xet protocol if available |
| `upload_large_folder` | Large dataset/model upload | Multiple resumable commits | High resilience with local metadata caching |
| `CommitScheduler` | Periodic background uploads | Commits at intervals | Background thread with delta/partial tracking |
| `HFSummaryWriter` | Training log synchronization | Periodic commits via scheduler | Experimental TensorBoard wrapper |

Title: Upload System Entry Points to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["User Code / CLI"]
    end
    
    subgraph "CodeEntitySpace"
        UploadFile["HfApi.upload_file()"]
        UploadFolder["HfApi.upload_folder()"]
        UploadLargeFolder["HfApi.upload_large_folder()"]
        CommitSched["CommitScheduler"]
        SummaryWriter["HFSummaryWriter"]
        
        UploadPipeline["_UploadPipeline (_upload_pipeline.py)"]
        LiveDisplay["_LiveDisplay"]
        CommitPacer["_CommitPacer"]
        FetchModes["_fetch_upload_modes()"]
        XetSession["get_xet_session()"]
    end
    
    User --> UploadFile
    User --> UploadFolder
    User --> UploadLargeFolder
    User --> CommitSched
    CommitSched --> UploadFolder
    SummaryWriter --> CommitSched
    
    UploadFolder --> UploadPipeline
    UploadLargeFolder --> UploadPipeline
    UploadPipeline --> FetchModes
    UploadPipeline --> XetSession
    UploadPipeline --> LiveDisplay
    UploadPipeline --> CommitPacer
```

Sources: [src/huggingface_hub/_upload_pipeline.py:15-31](), [src/huggingface_hub/_commit_scheduler.py:30-116](), [src/huggingface_hub/_tensorboard_logger.py:39-108]()

## Single File and Folder Uploads

### upload_file and upload_folder

The `upload_file` method uploads a single file to a repository, accepting file paths, raw bytes, or file-like objects [docs/source/en/guides/upload.md:11-26](). The `upload_folder` method uploads an entire local directory, respecting `.gitignore` rules at the root, globbing patterns via `allow_patterns` and `ignore_patterns`, and optional `delete_patterns` to clean remote files within the same commit [docs/source/en/guides/upload.md:28-77]().

Title: Folder Upload Pipeline Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Folder["Local Directory"]
    end
    
    subgraph "CodeEntitySpace"
        UploadFolder["HfApi.upload_folder()"]
        FilterObjects["filter_repo_objects()"]
        CommitOps["CommitOperationAdd / CommitOperationDelete"]
        FetchModes["_fetch_upload_modes()"]
        CreateCommit["create_commit()"]
    end
    
    Folder --> UploadFolder
    UploadFolder --> FilterObjects
    FilterObjects --> CommitOps
    CommitOps --> FetchModes
    FetchModes --> CreateCommit
```

Sources: [docs/source/en/guides/upload.md:29-77](), [src/huggingface_hub/_commit_api.py:59-289]()

## The Streamed Multi-Commit Upload Pipeline

When `hf_xet` is installed, `upload_folder` and `upload_large_folder` utilize a streamed multi-commit pipeline implemented in `src/huggingface_hub/_upload_pipeline.py` [docs/source/en/guides/upload.md:79-96](). 

### Pipeline Architecture

1. **Coordinator Thread:** Walks the directory, querying the Hub in batches of `PREUPLOAD_BATCH_SIZE` (256 files) via `_fetch_upload_modes` to classify files as regular git blobs, Xet files, or ignored [src/huggingface_hub/_upload_pipeline.py:17-22,66](). Regular files accumulate directly; Xet files are registered into a `XetSession` upload-commit that chunks, deduplicates, retries, and uploads them in the background [src/huggingface_hub/_upload_pipeline.py:19-23]().
2. **Committer Thread:** As files accumulate (governed by adaptive batch sizing via `_CommitPacer`), batches are handed over to join Xet uploads, drop unchanged files against remote OIDs, and create git commits [src/huggingface_hub/_upload_pipeline.py:24-27]().
3. **Resumability:** Re-running an interrupted pipeline automatically skips already-committed files and deduplicates uploaded chunks through the Xet backend [src/huggingface_hub/_upload_pipeline.py:28-31]().

Title: Streamed Upload Pipeline Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LocalFolder["Local Folder"]
    end
    
    subgraph "CodeEntitySpace"
        Pipeline["_UploadPipeline"]
        Coordinator["Coordinator Thread"]
        Preupload["_fetch_upload_modes() (256/batch)"]
        XetSession["XetSession.new_upload_commit()"]
        Committer["Committer Thread"]
        Pacer["_CommitPacer"]
        Display["_LiveDisplay"]
        CommitApi["_send_commit()"]
    end
    
    LocalFolder --> Pipeline
    Pipeline --> Coordinator
    Coordinator --> Preupload
    Coordinator --> XetSession
    XetSession --> Committer
    Committer --> Pacer
    Committer --> CommitApi
    Pipeline --> Display
```

Sources: [src/huggingface_hub/_upload_pipeline.py:15-169](), [tests/test_upload_pipeline.py:1-189]()

### Live Progress Display and Pacer

Progress is tracked via `_LiveDisplay`, which renders status bars for preparation, uploading, validation, and committing on TTY terminals or logs periodically on non-TTY environments [src/huggingface_hub/_upload_pipeline.py:104-124](). `_CommitPacer` dynamically scales commit batch sizes (`COMMIT_SIZE_SCALE`) based on commit durations to target approximately `TARGET_COMMIT_DURATION` (40 seconds) per commit [src/huggingface_hub/_upload_pipeline.py:68-73]().

Sources: [src/huggingface_hub/_upload_pipeline.py:68-124](), [src/huggingface_hub/utils/_xet_progress_reporting.py:63-136]()

## CommitScheduler and TensorBoard Logger

### CommitScheduler

`CommitScheduler` runs a background daemon thread that periodically pushes changes from a local watched directory to a Hub repository [src/huggingface_hub/_commit_scheduler.py:30-156](). It is designed to be used as a context manager or standalone object [src/huggingface_hub/_commit_scheduler.py:34-37]().

Title: CommitScheduler Background Lifecycle
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WatchedFolder["Watched Local Folder"]
        UserScript["Running Training Script"]
    end
    
    subgraph "CodeEntitySpace"
        Scheduler["CommitScheduler"]
        Thread["Thread(_run_scheduler)"]
        Upload["upload_folder()"]
        Context["__exit__() / atexit"]
    end
    
    UserScript --> WatchedFolder
    WatchedFolder --> Scheduler
    Scheduler --> Thread
    Thread --> Upload
    UserScript --> Context
    Context --> Upload
```

Sources: [src/huggingface_hub/_commit_scheduler.py:30-175](), [tests/test_commit_scheduler.py:28-104]()

### HFSummaryWriter

`HFSummaryWriter` wraps TensorBoard's `SummaryWriter` (supporting both `tensorboardX` and `torch.utils.tensorboard`) and integrates it with `CommitScheduler` to asynchronously upload training logs (`*.tfevents.*`) to the Hub at regular intervals [src/huggingface_hub/_tensorboard_logger.py:24-153]().

Sources: [src/huggingface_hub/_tensorboard_logger.py:24-187]()

## Strategies for Large Files and Repositories

### Storage Backends and Upload Modes

Files are handled according to size and configuration:
- **Regular Mode:** Files < 10 MB are embedded directly as base64 strings in the commit JSON payload [src/huggingface_hub/_commit_api.py:470-550]().
- **Git LFS Mode:** Files ≥ 10 MB without `.gitignore` exclusion are pre-uploaded to S3 via LFS batch endpoints before committing pointers [src/huggingface_hub/lfs.py:1-200]().
- **Xet CAS Mode:** When `hf_xet` is enabled, large files are chunked (approx. 4 MB), deduplicated locally and remotely, and uploaded efficiently [src/huggingface_hub/_commit_api.py:700-900]().

Sources: [src/huggingface_hub/_commit_api.py:470-900](), [docs/source/en/guides/upload.md:79-96]()

---

# Page: Commit API and Storage Backends

# Commit API and Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/_commit_api.py](src/huggingface_hub/_commit_api.py)
- [src/huggingface_hub/lfs.py](src/huggingface_hub/lfs.py)
- [src/huggingface_hub/utils/_lfs.py](src/huggingface_hub/utils/_lfs.py)
- [src/huggingface_hub/utils/_xet.py](src/huggingface_hub/utils/_xet.py)
- [tests/test_lfs.py](tests/test_lfs.py)
- [tests/test_xet_download.py](tests/test_xet_download.py)
- [tests/test_xet_utils.py](tests/test_xet_utils.py)

</details>



The commit system provides atomic, multi-file operations for modifying Hub repositories through three operation types: `CommitOperationAdd` (upload files), `CommitOperationCopy` (server-side copy), and `CommitOperationDelete` (remove files) [src/huggingface_hub/_commit_api.py:56-166](). Files are routed to different storage backends based on size and type: regular Git storage for small files, Git LFS for large files, and Xet content-addressable storage for chunked models [src/huggingface_hub/_commit_api.py:731-923](). Multi-part uploads handle files exceeding 5GB [src/huggingface_hub/lfs.py:331-442]().

Higher-level upload methods (`upload_file`, `upload_folder`) are documented in page 2.3. Repository lifecycle management (`create_repo`, `delete_repo`) is covered in page 2.1.

Sources: [src/huggingface_hub/_commit_api.py:1-44](), [src/huggingface_hub/hf_api.py:3468-3764]()

## CommitOperation Classes

The commit system is built around three operation types that represent atomic changes to a repository [src/huggingface_hub/_commit_api.py:56-166]().

```mermaid
classDiagram
    class CommitOperation {
        <<union>>
    }
    
    class CommitOperationAdd {
        +str path_in_repo
        +Union[str, Path, bytes, BinaryIO] path_or_fileobj
        +UploadInfo upload_info
    }
    
    class CommitOperationCopy {
        +str src_path_in_repo
        +str path_in_repo
        +Optional[str] src_revision
    }
    
    class CommitOperationDelete {
        +str path_in_repo
        +Union[bool, Literal["auto"]] is_folder
    }
    
    class UploadInfo {
        +bytes sha256
        +int size
        +bytes sample
        +from_path(path) UploadInfo
        +from_bytes(data) UploadInfo
        +from_fileobj(fileobj) UploadInfo
    }
    
    CommitOperation <|-- CommitOperationAdd
    CommitOperation <|-- CommitOperationCopy
    CommitOperation <|-- CommitOperationDelete
    CommitOperationAdd --> UploadInfo
```

**CommitOperationAdd** represents a file upload [src/huggingface_hub/_commit_api.py:141-166](). It accepts file input as a local path (`str` or `Path`), raw bytes, or a binary file object [src/huggingface_hub/_commit_api.py:148-154](). The `upload_info` attribute contains the file's SHA256 hash, size, and a 512-byte sample used for upload mode detection [src/huggingface_hub/lfs.py:53-87]().

**CommitOperationCopy** enables server-side copying of LFS files within a repository [src/huggingface_hub/_commit_api.py:87-97](). This is more efficient than downloading and re-uploading for file renaming or duplication [src/huggingface_hub/_commit_api.py:87-97](). Only LFS files can be copied; regular files must be downloaded and re-uploaded [src/huggingface_hub/_commit_api.py:87-92]().

**CommitOperationDelete** removes a file or folder from the repository [src/huggingface_hub/_commit_api.py:56-70](). The `is_folder` parameter can be set to `"auto"` (default) to automatically detect whether the path ends with `/` [src/huggingface_hub/_commit_api.py:65-79]().

Sources: [src/huggingface_hub/_commit_api.py:57-166]()

## Upload Mode Detection

Before uploading files, the system determines whether each file should use Git LFS (Large File Storage) or the regular Git protocol [src/huggingface_hub/_commit_api.py:731-830]().

```mermaid
graph TD
    A["Operations: List[CommitOperationAdd]"] --> B["_fetch_upload_modes()"]
    B --> C["POST /api/{repo_type}/{repo_id}/preupload/{revision}"]
    C --> D["Server analyzes files"]
    D --> E["Returns upload_mode per file"]
    E --> F{Upload Mode}
    F -->|"regular"| G["File < 10MB or matches .gitignore"]
    F -->|"lfs"| H["File >= 10MB and not ignored"]
    G --> I["Set operation._upload_mode = 'regular'"]
    H --> J["Set operation._upload_mode = 'lfs'"]
    I --> K["Set operation._should_ignore if applicable"]
    J --> K
```

The `_fetch_upload_modes` function sends file metadata (OID, path, size, sample) to the `/preupload` endpoint, which returns the appropriate mode for each file [src/huggingface_hub/_commit_api.py:731-830](). The server decides based on file size, `.gitignore` patterns, and binary content detection [src/huggingface_hub/_commit_api.py:731-830]().

Files are batched in groups of `UPLOAD_BATCH_MAX_NUM_FILES` (256) to avoid overwhelming the server with large commits [src/huggingface_hub/_commit_api.py:52-52]().

Sources: [src/huggingface_hub/_commit_api.py:52-52](), [src/huggingface_hub/_commit_api.py:731-830]()

## LFS Batch Protocol

Files designated for LFS upload use the Git LFS Batch API (`post_lfs_batch_info`) to obtain upload instructions [src/huggingface_hub/lfs.py:133-186]().

```mermaid
sequenceDiagram
    participant Client as "huggingface_hub"
    participant Batch as "post_lfs_batch_info()"
    participant Storage as "S3/Storage Backend"
    
    Client->>Batch: "POST /api/{repo_id}.git/info/lfs/objects/batch"
    Note over Client,Batch: "Payload: oid, size, transfers"
    Batch->>Batch: "Check if files exist"
    Batch->>Client: "Response with actions"
    Note over Batch,Client: "Actions: upload, verify (optional)"
    
    alt File already exists
        Batch->>Client: "No actions (skip upload)"
    else Single-part upload
        Batch->>Client: "upload: {href, header}"
        Client->>Storage: "PUT to upload href"
        Storage->>Client: "200 OK"
    else Multi-part upload (>5GB)
        Batch->>Client: "upload: {href, header with chunk_size}"
        Client->>Storage: "PUT part 1 to presigned URL"
        Client->>Storage: "PUT part 2 to presigned URL"
        Client->>Batch: "POST completion with etags"
    end
```

The `post_lfs_batch_info` function sends a batch request containing file OIDs and sizes [src/huggingface_hub/lfs.py:133-186](). The server responds with upload instructions, skip actions, or verification requirements [src/huggingface_hub/lfs.py:170-174]().

Sources: [src/huggingface_hub/lfs.py:133-186]()

## File Upload Strategies

### Single-Part Upload

For files <= 5GB, the system uses a single HTTP PUT request via `lfs_upload` and `_upload_single_part` to upload the entire file [src/huggingface_hub/lfs.py:309-329]().

```mermaid
graph LR
    A["CommitOperationAdd"] --> B["lfs_upload()"]
    B --> C["_upload_single_part()"]
    C --> D["operation.as_file(with_tqdm=True)"]
    D --> E["http_backoff('PUT', upload_url, data=fileobj)"]
    E --> F["Progress bar via tqdm_stream_file"]
    F --> G["Upload complete"]
```

The `_upload_single_part` function wraps the file in a progress bar and uses `http_backoff` to automatically retry on transient S3 errors [src/huggingface_hub/lfs.py:309-329]().

Sources: [src/huggingface_hub/lfs.py:309-329]()

### Multi-Part Upload

Files exceeding 5GB use the multi-part upload protocol, splitting the file into chunks and uploading them in parallel [src/huggingface_hub/lfs.py:331-442]().

```mermaid
graph TD
    A["Large file >5GB"] --> B["lfs_upload() detects chunk_size in header"]
    B --> C["_upload_multi_part()"]
    C --> D["_get_sorted_parts_urls()"]
    D --> E{Use hf_transfer?}
    E -->|Yes| F["_upload_parts_hf_transfer()"]
    E -->|No| G["_upload_parts_iteratively()"]
    
    G --> G1["For each part URL"]
    G1 --> G2["SliceFileObj(fileobj, seek_from, read_limit)"]
    G2 --> G3["http_backoff('PUT', part_url, data=slice)"]
    G3 --> G4["Collect etag from response header"]
    G4 --> H["_get_completion_payload(etags, oid)"]
    H --> I["POST completion to upload_url"]
```

The `SliceFileObj` class in `src/huggingface_hub/utils/_lfs.py` wraps a file object to read a specific byte range as a seekable stream [src/huggingface_hub/utils/_lfs.py:22-110](). When `HF_HUB_ENABLE_HF_TRANSFER=1`, the system delegates to the `hf_transfer` package for faster parallel Rust-based uploads [src/huggingface_hub/lfs.py:331-442]().

Sources: [src/huggingface_hub/lfs.py:331-442](), [src/huggingface_hub/utils/_lfs.py:22-110]()

## Storage Backend Selection and Xet Integration

The Hub routes files to three storage backends based on upload mode: regular Git storage, Git LFS, and Xet CAS [src/huggingface_hub/_commit_api.py:731-923]().

```mermaid
graph TD
    A["File Upload"] --> B["POST /preupload"]
    B --> C{Server determines upload_mode}
    C -->|"regular"| D["Git Storage<br/>Files < 10MB"]
    C -->|"lfs"| E["Git LFS Storage<br/>Files >= 10MB"]
    C -->|"xet"| F["Xet CAS Storage<br/>Chunked files"]
    
    D --> G["Embedded in commit<br/>as base64"]
    E --> H["LFS batch protocol<br/>+ S3 upload"]
    F --> I["xet_upload() protocol<br/>+ CAS deduplication"]
```

### Xet Content-Addressable Storage

Xet provides content-addressable storage (CAS) for chunked model checkpoints [src/huggingface_hub/utils/_xet.py:1-183](). The function `refresh_xet_connection_info` handles token renewal against the Hub API when connection information expires [src/huggingface_hub/utils/_xet.py:109-134]().

Sources: [src/huggingface_hub/_commit_api.py:731-923](), [src/huggingface_hub/utils/_xet.py:1-183]()

## Complete Create Commit Flow

```mermaid
graph TD
    A["HfApi.create_commit()"] --> B["Validate operations"]
    B --> C["_fetch_upload_modes()"]
    C --> D["Split by upload_mode"]
    D --> E["Regular files"]
    D --> F["LFS files: post_lfs_batch_info()"]
    D --> G["Xet files: xet_upload()"]
    F --> H["lfs_upload()"]
    E --> I["_prepare_commit_payload()"]
    H --> I
    G --> I
    I --> J["POST /create-commit"]
    J --> K["Return CommitInfo"]
```

The `create_commit` method orchestrates operation validation, upload mode resolution, batch uploads, payload preparation, and final commit execution against the Hub API [src/huggingface_hub/hf_api.py:3468-3764]().

Sources: [src/huggingface_hub/hf_api.py:3468-3764]()

## Upload Optimization and Error Handling

- **Deduplication**: Local and remote OIDs are compared to skip redundant uploads [src/huggingface_hub/_commit_api.py:356-730]().
- **Retry Logic**: `http_backoff` handles transient server errors (5xx status codes) with exponential backoff [src/huggingface_hub/lfs.py:309-329]().
- **Progress Tracking**: Byte-level and batch-level progress indicators leverage `tqdm` [src/huggingface_hub/lfs.py:201-269]().

Sources: [src/huggingface_hub/_commit_api.py:356-730](), [src/huggingface_hub/lfs.py:201-269]()

## Key Configuration Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `FETCH_LFS_BATCH_SIZE` | 500 | Max files per LFS batch request [src/huggingface_hub/_commit_api.py:49-49]() |
| `UPLOAD_BATCH_MAX_NUM_FILES` | 256 | Max files per preupload request [src/huggingface_hub/_commit_api.py:52-52]() |
| `HF_HUB_ENABLE_HF_TRANSFER` | env var | Enable Rust-based fast uploads [src/huggingface_hub/lfs.py:331-442]() |
| `HF_HUB_DISABLE_XET` | env var | Disable Xet storage integration [src/huggingface_hub/utils/_xet.py:121-121]() |

Sources: [src/huggingface_hub/_commit_api.py:46-54](), [src/huggingface_hub/lfs.py:331-442](), [src/huggingface_hub/utils/_xet.py:121-121]()

---

# Page: Cache Architecture

# Cache Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/manage-cache.md](docs/source/en/guides/manage-cache.md)
- [src/huggingface_hub/cli/cache.py](src/huggingface_hub/cli/cache.py)
- [src/huggingface_hub/utils/_cache_assets.py](src/huggingface_hub/utils/_cache_assets.py)
- [src/huggingface_hub/utils/_cache_manager.py](src/huggingface_hub/utils/_cache_manager.py)
- [src/huggingface_hub/utils/_verification.py](src/huggingface_hub/utils/_verification.py)
- [tests/test_cache_layout.py](tests/test_cache_layout.py)
- [tests/test_cache_no_symlinks.py](tests/test_cache_no_symlinks.py)
- [tests/test_utils_assets.py](tests/test_utils_assets.py)
- [tests/test_utils_cache.py](tests/test_utils_cache.py)
- [tests/test_verification.py](tests/test_verification.py)

</details>



## Purpose and Scope

This document specifies the internal architecture of `huggingface_hub`'s local file-based cache and auxiliary caching subsystems (`src/huggingface_hub/utils/_cache_manager.py` [src/huggingface_hub/utils/_cache_manager.py:1-30](), `docs/source/en/guides/manage-cache.md` [docs/source/en/guides/manage-cache.md:1-126]()). The system provides a content-addressable storage layout that deduplicates file binaries across multiple model revisions and repository boundaries using symbolic links, version references (`refs`), negative caching (`.no_exist`), commit file lists (`trees`), and atomic lock coordination. In addition, it covers downstream asset partitioning (`src/huggingface_hub/utils/_cache_assets.py` [src/huggingface_hub/utils/_cache_assets.py:1-30]()), Xet chunk caching, and local folder/cache verification utilities (`src/huggingface_hub/utils/_verification.py` [src/huggingface_hub/utils/_verification.py:1-40]()).

---

## Dual Cache System & File Layout

The Hugging Face Hub library uses a standardized root directory structure (defaulting to `~/.cache/huggingface/hub` or `HF_HUB_CACHE`) where repositories are organized by repository type (`models`, `datasets`, `spaces`, `kernels`) combined with the namespace and repository name [docs/source/en/guides/manage-cache.md:21-43]().

```mermaid
graph TD
    CacheDir["HF_HUB_CACHE / ~/.cache/huggingface/hub"]
    RepoFolder["models--org--repo_name"]
    Refs["refs/"]
    Blobs["blobs/"]
    Snapshots["snapshots/"]
    Trees["trees/"]
    NoExist[".no_exist/"]
    
    CacheDir --> RepoFolder
    RepoFolder --> Refs
    RepoFolder --> Blobs
    RepoFolder --> Snapshots
    RepoFolder --> Trees
    RepoFolder --> NoExist
    
    Refs --> RefMain["main (contains commit hash)"]
    Blobs --> BlobHash["sha256-abc123... (content-addressable)"]
    Snapshots --> RevFolder["commit-hash/<br/>symlinks pointing to blobs"]
    Trees --> TreeJson["commit-hash.json<br/>cached file lists"]
    NoExist --> NoExistRev[".no_exist/commit-hash/<br/>empty marker files"]

    style CacheDir fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RepoFolder fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Directory layout structure for individual cached repositories.*

### Subdirectory Roles
- **`refs/`**: Maps branch names and pull request IDs (e.g., `main`, `refs/pr/1`) to 40-character Git commit hashes [docs/source/en/guides/manage-cache.md:63-73](). Managed via `_cache_commit_hash_for_specific_revision` in `src/huggingface_hub/file_download.py`.
- **`blobs/`**: Content-addressable storage holding raw file binaries named after their cryptographic hashes (e.g., `sha256-{hex}`) [docs/source/en/guides/manage-cache.md:74-78]().
- **`snapshots/`**: Contains subdirectories named after commit hashes. Each snapshot directory mirrors the repository's tree structure using symlinks pointing back to the shared `blobs/` folder [docs/source/en/guides/manage-cache.md:79-99](). On systems or permissions profiles where symlinks are disabled or unsupported (`are_symlinks_supported()` evaluates to `False`), files are copied or stored via JSON pointer fallback files (`tests/test_cache_no_symlinks.py` [tests/test_cache_no_symlinks.py:15-103]()).
- **`trees/`**: Caches repository file lists (`trees/{commit_hash}.json`) populated by `snapshot_download()` to bypass network lookups on subsequent downloads of immutable commits [docs/source/en/guides/manage-cache.md:99-110]().
- **`.no_exist/`**: Negative cache tracking files confirmed not to exist on the Hub for a specific revision, preventing repeated 404 network queries [docs/source/en/guides/manage-cache.md:111-126](), `tests/test_cache_layout.py` [tests/test_cache_layout.py:76-115]().

Sources: [docs/source/en/guides/manage-cache.md:17-126](), [src/huggingface_hub/file_download.py:75-170](), [tests/test_cache_layout.py:25-115]()

---

## Cache Scanning and Metadata Models (`HFCacheInfo`)

Cache inspection is orchestrated by `scan_cache_dir()` in `src/huggingface_hub/utils/_cache_manager.py`, which traverses the cache directory and aggregates inventory statistics into frozen dataclasses.

```mermaid
graph TD
    ScanCall["scan_cache_dir(cache_dir)"] --> ReadRoot["Iterate cache storage folders"]
    ReadRoot --> ParseRepo["Parse repo_type and repo_id"]
    ParseRepo --> ScanRefs["Read refs/ directory -> dict[str, CachedRevisionInfo]"]
    ParseRepo --> ScanSnapshots["Scan snapshots/ -> frozenset[CachedRevisionInfo]"]
    ScanSnapshots --> InspectFiles["Inspect files & symlink resolutions -> frozenset[CachedFileInfo]"]
    InspectFiles --> BuildInfo["Construct HFCacheInfo container"]
    
    BuildInfo --> HFCache["HFCacheInfo"]
    HFCache --> RepoInfo["CachedRepoInfo"]
    RepoInfo --> RevInfo["CachedRevisionInfo"]
    RevInfo --> FileInfo["CachedFileInfo"]

    style ScanCall fill:#f9f9f9,stroke:#333,stroke-width:1px
    style HFCache fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Figure 2: Data flow and code entity hierarchy for cache scanning (`scan_cache_dir`).*

### Data Structures in Code Space
- **`HFCacheInfo`**: Root metadata container holding all detected repositories (`repos`), size on disk, and warnings.
- **`CachedRepoInfo`**: Represents a single repository directory (e.g., `models--bert-base-cased`), tracking `repo_id`, `repo_type`, `size_on_disk`, `nb_files`, and `revisions` (`src/huggingface_hub/utils/_cache_manager.py` [src/huggingface_hub/utils/_cache_manager.py:176-192]()).
- **`CachedRevisionInfo`**: Represents an individual commit snapshot folder, encapsulating `commit_hash`, `snapshot_path`, `refs` (`frozenset[str]`), and `files` (`frozenset[CachedFileInfo]`) (`src/huggingface_hub/utils/_cache_manager.py` [src/huggingface_hub/utils/_cache_manager.py:105-147]()).
- **`CachedFileInfo`**: Describes a single file symlink within a snapshot, mapping `file_name`, `file_path`, `blob_path`, `size_on_disk`, and access timestamps (`src/huggingface_hub/utils/_cache_manager.py` [src/huggingface_hub/utils/_cache_manager.py:40-73]()).

Sources: [src/huggingface_hub/utils/_cache_manager.py:40-192](), [tests/test_utils_cache.py:67-140]()

---

## Deletion Strategies and Pruning

Cache deletion is decoupled from scanning through the `DeleteCacheStrategy` pattern, ensuring safe removal without breaking active symlinks or unreferenced blobs.

```mermaid
graph TD
    UserQuery["scan_cache_dir() -> HFCacheInfo"] --> DeleteCall["hf_cache_info.delete_revisions(*commit_hashes)<br/>or delete_assets()"]
    DeleteCall --> Strategy["DeleteCacheStrategy"]
    Strategy --> CollectBlobs["Identify blobs unreferenced by remaining snapshots"]
    CollectBlobs --> UnlinkSnapshots["Unlink/delete snapshot directories & ref files"]
    UnlinkSnapshots --> RemoveBlobs["Remove orphaned blob files from blobs/"]
    RemoveBlobs --> Execute["Disk space successfully freed"]

    style DeleteCall fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Strategy fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Figure 3: Execution flow of cache pruning and revision deletion.*

### Key Operations
- **`delete_revisions()`**: Computes precisely which revisions to strip. If all revisions of a repository are deleted, the entire repository directory (`models--*`) is removed.
- **Pruning Unreferenced Blobs**: Because blobs are content-addressable and shared across revisions, `DeleteCacheStrategy` calculates reference counts across all remaining snapshots before purging any file from `blobs/`.

Sources: [src/huggingface_hub/utils/_cache_manager.py:1-500](), [src/huggingface_hub/cli/cache.py:53-128]()

---

## Assets Cache (`cached_assets_path`)

Downstream libraries (such as `datasets` or `transformers`) often need to cache auxiliary non-Hub data (extracted archives, preprocessed training shards, custom downloads). `huggingface_hub` standardizes this via `cached_assets_path()` (`src/huggingface_hub/utils/_cache_assets.py` [src/huggingface_hub/utils/_cache_assets.py:19-33]()).

- **Isolation**: Separates external asset management from git-aware Hub files (`HF_ASSETS_CACHE` or `HF_HOME/assets`).
- **3-Level Depth Hierarchy**: Organizes files by `library_name`, `namespace`, and `subfolder`:
  ```text
  assets/
  └── datasets/
      └── SQuAD/
          ├── downloaded/
          ├── extracted/
          └── processed/
  ```
- **Validation**: Guarantees directory existence on return and catches file-system corruption (e.g., if a path component is unexpectedly an existing file) (`src/huggingface_hub/utils/_cache_assets.py` [src/huggingface_hub/utils/_cache_assets.py:114-133]()).

Sources: [src/huggingface_hub/utils/_cache_assets.py:1-133](), [tests/test_utils_assets.py:10-70]()

---

## Xet Chunk Cache Integration

For repositories leveraging Xet storage, `huggingface_hub` integrates with `hf_xet` to provide byte-range chunk caching and deduplication [docs/source/en/guides/manage-cache.md:7-10]().

- **`chunk_cache/`**: Stores raw content chunks identified by cryptographic hashes. Configured via `HF_XET_CHUNK_CACHE_SIZE_BYTES` (disabled by default with size `0`) [docs/source/en/package_reference/environment_variables.md:82-106]().
- **`shard_cache/`**: Caches file-to-chunk manifest mappings to accelerate partial and full uploads/downloads (default 4GB limit).
- **Download Routing**: When a file contains Xet metadata, `xet_get()` coordinates chunk retrieval from remote S3 storage or the local `chunk_cache/`, assembling them directly into the target `blobs/` directory.

Sources: [docs/source/en/guides/manage-cache.md:1-10](), [src/huggingface_hub/file_download.py:447-556]()

---

## Cache Verification & Integrity (`_verification.py`)

The verification subsystem (`src/huggingface_hub/utils/_verification.py`) ensures local snapshots or `local_dir` deployments match remote repository checksums.

```mermaid
graph TD
    VerifyCall["HfApi.verify_repo_checksums()"] --> ResolveRoot["resolve_local_root() locates snapshot or local_dir"]
    ResolveRoot --> CollectFiles["collect_local_files() scans disk, ignoring metadata"]
    CollectFiles --> FetchRemote["HfApi.list_repo_tree() fetches remote OIDs & LFS shas"]
    FetchRemote --> VerifyMaps["verify_maps() compares hashes"]
    VerifyMaps --> CheckAlgo{LFS file?}
    CheckAlgo -->|Yes| Sha256["Compute sha256 via compute_file_hash()"]
    CheckAlgo -->|No| GitSha1["Compute git-sha1 via compute_file_hash()"]
    Sha256 --> Compare["Compare expected vs actual"]
    GitSha1 --> Compare
    Compare --> Result["Returns FolderVerification (mismatches, missing, extra)"]

    style VerifyCall fill:#f9f9f9,stroke:#333,stroke-width:1px
    style VerifyMaps fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Figure 4: Code entities and execution path for cache and folder checksum verification.*

### Key Functions and Classes
- **`resolve_local_root()`**: Locates either a local cache snapshot directory or an arbitrary `local_dir` path for a given revision (`src/huggingface_hub/utils/_verification.py` [src/huggingface_hub/utils/_verification.py:145-172]()).
- **`collect_local_files()`**: Recursively crawls a root directory, returning a relative-path mapping while stripping metadata folders like `.cache/huggingface/` (`src/huggingface_hub/utils/_verification.py` [src/huggingface_hub/utils/_verification.py:40-49]()).
- **`verify_maps()`**: Cross-references local file hashes against remote object identifiers (`oid` or LFS `sha256`), returning a `FolderVerification` dataclass containing any `mismatches`, `missing_paths`, or `extra_paths` (`src/huggingface_hub/utils/_verification.py` [src/huggingface_hub/utils/_verification.py:97-142]()).

Sources: [src/huggingface_hub/utils/_verification.py:1-172](), [tests/test_verification.py:25-190]()

---
Sources: [src/huggingface_hub/utils/_cache_manager.py:1-30](), [docs/source/en/guides/manage-cache.md:1-126](), [src/huggingface_hub/file_download.py:75-170](), [tests/test_cache_no_symlinks.py:15-103](), [tests/test_utils_cache.py:67-140](), [src/huggingface_hub/utils/_cache_assets.py:1-133](), [src/huggingface_hub/utils/_verification.py:1-172]()

---

# Page: Inference Client

# Inference Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/inference.md](docs/source/en/guides/inference.md)
- [docs/source/en/package_reference/inference_client.md](docs/source/en/package_reference/inference_client.md)
- [src/huggingface_hub/inference/_client.py](src/huggingface_hub/inference/_client.py)
- [src/huggingface_hub/inference/_common.py](src/huggingface_hub/inference/_common.py)
- [src/huggingface_hub/inference/_generated/_async_client.py](src/huggingface_hub/inference/_generated/_async_client.py)
- [tests/test_inference_async_client.py](tests/test_inference_async_client.py)
- [tests/test_inference_client.py](tests/test_inference_client.py)
- [tests/test_init_lazy_loading.py](tests/test_init_lazy_loading.py)
- [utils/check_static_imports.py](utils/check_static_imports.py)
- [utils/generate_async_inference_client.py](utils/generate_async_inference_client.py)

</details>



The `InferenceClient` and `AsyncInferenceClient` classes serve as the unified Python interface for running machine learning inference across the Hugging Face Inference API, third-party serverless providers, dedicated Inference Endpoints, and local server runtimes [src/huggingface_hub/inference/_client.py:124-130](), [src/huggingface_hub/inference/_generated/_async_client.py:112-118](). This page provides a high-level overview of the inference architecture, request pipeline, client generation, and links to detailed child pages.

## Architecture and Request Pipeline

The client uses a provider-agnostic request pipeline where task calls are translated via provider helpers into standardized HTTP requests [src/huggingface_hub/inference/_client.py:288-343]().

Diagram: Natural Language Space to Code Entity Space - Inference Routing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserReq[""User Request (Chat, Text Generation, Image)""]
    end

    subgraph "CodeEntitySpace"
        IC[""InferenceClient / AsyncInferenceClient<br/>(src/huggingface_hub/inference/_client.py)""]
        GetHelper[""get_provider_helper()<br/>(src/huggingface_hub/inference/_providers/__init__.py)""]
        TPH[""TaskProviderHelper<br/>(src/huggingface_hub/inference/_providers/_common.py)""]
        RP[""RequestParameters<br/>(src/huggingface_hub/inference/_common.py)""]
        Post[""client.post() / _inner_post()""]
    end

    UserReq --> IC
    IC --> GetHelper
    GetHelper --> TPH
    TPH --> RP
    RP --> Post
```
Sources: [src/huggingface_hub/inference/_client.py:124-236](), [src/huggingface_hub/inference/_providers/__init__.py:91-100](), [src/huggingface_hub/inference/_common.py:56-65]()

## Synchronous and Asynchronous Clients

`InferenceClient` is the primary synchronous client [src/huggingface_hub/inference/_client.py:124](), whereas `AsyncInferenceClient` mirrors its interface using `asyncio` and `httpx2` [src/huggingface_hub/inference/_generated/_async_client.py:112](). The asynchronous client is automatically generated from the synchronous codebase via `utils/generate_async_inference_client.py` [utils/generate_async_inference_client.py:15-71]().

Diagram: Natural Language Space to Code Entity Space - Client Code Generation

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Design[""Unified Sync/Async Client Design""]
    end

    subgraph "CodeEntitySpace"
        SyncClient["""_client.py<br/>(InferenceClient)"""]
        GenScript["""generate_async_inference_client.py<br/>(utils/generate_async_inference_client.py)"""]
        AsyncClient["""_async_client.py<br/>(AsyncInferenceClient)"""]
    end

    Design --> SyncClient
    SyncClient --> GenScript
    GenScript --> AsyncClient
```
Sources: [src/huggingface_hub/inference/_client.py:1-20](), [src/huggingface_hub/inference/_generated/_async_client.py:15-19](), [utils/generate_async_inference_client.py:15-71]()

---

## Child Pages & Detailed Topics

- **[Task Methods and Providers](#3.1)** — Covers task-specific methods (`text_generation`, `text_to_image`, etc.) and the provider routing system (`get_provider_helper`, `TaskProviderHelper`, `hf-inference`, `together`, `replicate`, `fal-ai`, etc.) and instructions for adding new providers.
- **[Streaming and Chat Completions](#3.2)** — Details Server-Sent Events (SSE) streaming parsers, the chat completion API, tool calling, structured outputs, and content coercion via `MimeBytes` [src/huggingface_hub/inference/_common.py:66-88]().
- **[Model Context Protocol (MCP)](#3.3)** — Explores `MCPClient`, the Agent architecture, the `tiny-agents` CLI, and usage patterns for tool-using agents.
- **[Generated Inference Types](#3.4)** — Documents the `_generated/types` dataclasses, synchronization from `huggingface.js` via `utils/generate_inference_types.py`, and validation workflows.
- **[Inference Endpoints](#3.5)** — Outlines dedicated Inference Endpoints, including the `InferenceEndpoint` lifecycle (deploy, pause, resume, scale-to-zero) and the `hf endpoints` CLI commands.

Sources: [src/huggingface_hub/inference/_client.py:124-236](), [src/huggingface_hub/inference/_generated/_async_client.py:112-185](), [src/huggingface_hub/inference/_common.py:56-88](), [utils/generate_async_inference_client.py:15-71]()

---

# Page: Task Methods and Providers

# Task Methods and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/inference/_providers/__init__.py](src/huggingface_hub/inference/_providers/__init__.py)
- [src/huggingface_hub/inference/_providers/_common.py](src/huggingface_hub/inference/_providers/_common.py)
- [src/huggingface_hub/inference/_providers/cohere.py](src/huggingface_hub/inference/_providers/cohere.py)
- [src/huggingface_hub/inference/_providers/deepinfra.py](src/huggingface_hub/inference/_providers/deepinfra.py)
- [src/huggingface_hub/inference/_providers/fal_ai.py](src/huggingface_hub/inference/_providers/fal_ai.py)
- [src/huggingface_hub/inference/_providers/fireworks_ai.py](src/huggingface_hub/inference/_providers/fireworks_ai.py)
- [src/huggingface_hub/inference/_providers/hf_inference.py](src/huggingface_hub/inference/_providers/hf_inference.py)
- [src/huggingface_hub/inference/_providers/new_provider.md](src/huggingface_hub/inference/_providers/new_provider.md)
- [src/huggingface_hub/inference/_providers/novita.py](src/huggingface_hub/inference/_providers/novita.py)
- [src/huggingface_hub/inference/_providers/replicate.py](src/huggingface_hub/inference/_providers/replicate.py)
- [src/huggingface_hub/inference/_providers/together.py](src/huggingface_hub/inference/_providers/together.py)
- [tests/test_inference_providers.py](tests/test_inference_providers.py)

</details>



This page documents the 35+ task-specific methods available in `InferenceClient` and `AsyncInferenceClient`, and the provider routing system that delegates requests to various backend inference providers (such as `hf-inference`, `fal-ai`, `together`, `replicate`, `deepinfra`, `novita`, `cohere`, `fireworks-ai`, and the `auto` router). It also details how to implement and register a new provider helper.

Sources: [src/huggingface_hub/inference/_providers/__init__.py:1-92](), [src/huggingface_hub/inference/_providers/_common.py:65-125]()

## Complete List of Task Methods

Both `InferenceClient` and `AsyncInferenceClient` expose task-specific methods that route to the underlying provider infrastructure:

- **Text Tasks**: `text_generation()`, `chat_completion()`, `summarization()`, `translation()`, `fill_mask()`, `text_classification()`, `token_classification()`, `question_answering()`, `table_question_answering()`, `document_question_answering()`, `zero_shot_classification()`
- **Image Tasks**: `text_to_image()`, `image_to_image()`, `image_to_text()`, `image_classification()`, `image_segmentation()`, `object_detection()`, `zero_shot_image_classification()`, `visual_question_answering()`
- **Audio Tasks**: `automatic_speech_recognition()`, `audio_classification()`, `audio_to_audio()`, `text_to_speech()`
- **Video Tasks**: `text_to_video()`, `image_to_video()`
- **Embedding & Tabular Tasks**: `feature_extraction()`, `sentence_similarity()`, `tabular_classification()`, `tabular_regression()`

Sources: [src/huggingface_hub/inference/_client.py:302-1855](), [src/huggingface_hub/inference/_generated/_async_client.py:319-2167]()

## Architecture Overview and Call Flow

The inference routing architecture consists of client task methods, provider selection via `get_provider_helper()`, request preparation via `TaskProviderHelper.prepare_request()`, HTTP transport via `_inner_post()`, and response parsing via `TaskProviderHelper.get_response()`.

Title: Task Method to Provider Call Flow

```mermaid
sequenceDiagram
    participant User
    participant InferenceClient
    participant get_provider_helper
    participant TaskProviderHelper
    participant _inner_post
    participant ExternalAPI
    
    User->>InferenceClient: "chat_completion(messages, ...)"
    InferenceClient->>get_provider_helper: "get_provider_helper(self.provider, 'conversational', model_id)"
    Note over get_provider_helper: "Lookup in PROVIDERS dict<br/>[_providers/__init__.py:98-182]"
    get_provider_helper->>TaskProviderHelper: "return helper instance"
    
    InferenceClient->>TaskProviderHelper: "prepare_request(inputs, parameters, headers, model, api_key)"
    Note over TaskProviderHelper: "_prepare_api_key()<br/>_prepare_mapping_info()<br/>_prepare_headers()<br/>_prepare_url()<br/>_prepare_payload_as_dict()"
    TaskProviderHelper->>InferenceClient: "RequestParameters(url, headers, json, data, task, model)"
    
    InferenceClient->>_inner_post: "_inner_post(request_parameters, stream=False)"
    _inner_post->>ExternalAPI: "POST request_parameters.url"
    ExternalAPI->>_inner_post: "HTTP response bytes"
    _inner_post->>InferenceClient: "response bytes"
    
    InferenceClient->>TaskProviderHelper: "get_response(response)"
    TaskProviderHelper->>InferenceClient: "parsed response"
    InferenceClient->>User: "ChatCompletionOutput"
```

Sources: [src/huggingface_hub/inference/_client.py:538-758](), [src/huggingface_hub/inference/_providers/__init__.py:98-182](), [src/huggingface_hub/inference/_providers/_common.py:73-125]()

## Provider Selection and Registry

The `get_provider_helper()` function resolves the provider and task to a concrete `TaskProviderHelper` instance.

Title: get_provider_helper() Decision Flow

```mermaid
graph TB
    Start["get_provider_helper(provider, task, model)"]
    CheckModelURL{"model starts with<br/>http:// or https://?"}
    CheckProviderNone{"provider is None<br/>or 'auto'?"}
    SetAuto["provider = 'auto'<br/>Log info message"]
    CheckModelNone{"model is None?"}
    CheckConversational{"task ==<br/>'conversational'?"}
    ReturnAutoRouter["return CONVERSATIONAL_AUTO_ROUTER"]
    FetchMapping["_fetch_inference_provider_mapping(model)"]
    GetFirstProvider["provider = next(iter(provider_mapping)).provider"]
    LookupInPROVIDERS["provider_tasks = PROVIDERS.get(provider)"]
    CheckProviderExists{"provider_tasks<br/>is not None?"}
    CheckTaskExists{"task in<br/>provider_tasks?"}
    ReturnHelper["return provider_tasks[task]"]
    ErrorNoProvider["ValueError: Provider not supported"]
    ErrorNoTask["ValueError: Task not supported for provider"]
    ErrorModelRequired["ValueError: model required when provider='auto'"]
    SetHFInference["provider = 'hf-inference'"]
    
    Start --> CheckModelURL
    CheckModelURL -->|Yes| SetHFInference
    CheckModelURL -->|No| CheckProviderNone
    CheckProviderNone -->|Yes| SetAuto
    CheckProviderNone -->|No| LookupInPROVIDERS
    SetAuto --> CheckModelNone
    CheckModelNone -->|Yes| ErrorModelRequired
    CheckModelNone -->|No| CheckConversational
    CheckConversational -->|Yes| ReturnAutoRouter
    CheckConversational -->|No| FetchMapping
    FetchMapping --> GetFirstProvider
    GetFirstProvider --> LookupInPROVIDERS
    SetHFInference --> LookupInPROVIDERS
    LookupInPROVIDERS --> CheckProviderExists
    CheckProviderExists -->|No| ErrorNoProvider
    CheckProviderExists -->|Yes| CheckTaskExists
    CheckTaskExists -->|No| ErrorNoTask
    CheckTaskExists -->|Yes| ReturnHelper
```

The global `PROVIDERS` dictionary maps provider literals to dictionaries of task helpers:

```python
PROVIDERS: dict[PROVIDER_T, dict[str, TaskProviderHelper]] = {
    "hf-inference": { ... },
    "together": { ... },
    "replicate": { ... },
    "fal-ai": { ... },
    "deepinfra": { ... },
    "novita": { ... },
    "cohere": { ... },
    "fireworks-ai": { ... },
}
```

Sources: [src/huggingface_hub/inference/_providers/__init__.py:72-182]()

## TaskProviderHelper Architecture

The `TaskProviderHelper` class (`[src/huggingface_hub/inference/_providers/_common.py:65]`) defines the structure for preparing requests and parsing responses across providers. Subclasses customize methods such as `_prepare_api_key()`, `_prepare_mapping_info()`, `_prepare_headers()`, `_prepare_route()`, `_prepare_payload_as_dict()`, `_prepare_payload_as_bytes()`, and `get_response()`.

Sources: [src/huggingface_hub/inference/_providers/_common.py:65-180]()

## Key Provider Implementations

### HF Inference (`hf-inference`)
Handled by `HFInferenceTask`, `HFInferenceBinaryInputTask`, and `HFInferenceConversational` (`[src/huggingface_hub/inference/_providers/hf_inference.py:20-139]`). It routes requests through the Hugging Face inference proxy template (`constants.INFERENCE_PROXY_TEMPLATE`) and supports raw model URLs, recommended models, and binary inputs.

Sources: [src/huggingface_hub/inference/_providers/hf_inference.py:20-139]()

### Fal AI (`fal-ai`)
Handled by `FalAITask` and `FalAIQueueTask` (`[src/huggingface_hub/inference/_providers/fal_ai.py:21-50]`). It uses `https://fal.run` or `https://queue.fal.run`, custom `Key` authentication headers, and implements status polling for asynchronous tasks like video generation.

Sources: [src/huggingface_hub/inference/_providers/fal_ai.py:21-87]()

### Together AI (`together`)
Handled by `TogetherTask`, `TogetherTextGenerationTask`, `TogetherConversationalTask`, `TogetherTextToImageTask`, `TogetherImageToImageTask`, and `TogetherFeatureExtractionTask` (`[src/huggingface_hub/inference/_providers/together.py:37-167]`). Uses OpenAI-compatible endpoints (`https://api.together.xyz`) with specialized parameter mappings (e.g., converting `num_inference_steps` to `steps`).

Sources: [src/huggingface_hub/inference/_providers/together.py:37-167]()

### Replicate (`replicate`)
Handled by `ReplicateTask` and its subclasses (`[src/huggingface_hub/inference/_providers/replicate.py:13-161]`). Communicates with `https://api.replicate.com`, sets `Prefer: wait` headers for synchronous waiting, and handles version hashes and output parsing.

Sources: [src/huggingface_hub/inference/_providers/replicate.py:13-160]()

### DeepInfra (`deepinfra`)
Handled by `DeepInfraTextGenerationTask`, `DeepInfraConversationalTask`, `DeepInfraAutomaticSpeechRecognitionTask`, `DeepInfraTextToSpeechTask`, and `DeepInfraFeatureExtractionTask` (`[src/huggingface_hub/inference/_providers/deepinfra.py:48-166]`). Connects to `https://api.deepinfra.com` under `/v1/openai/...` paths, including multipart audio transcription encoding.

Sources: [src/huggingface_hub/inference/_providers/deepinfra.py:48-166]()

### Novita (`novita`)
Handled by `NovitaTextGenerationTask`, `NovitaConversationalTask`, and `NovitaTextToVideoTask` (`[src/huggingface_hub/inference/_providers/novita.py:18-70]`). Connects to `https://api.novita.ai` using `/v3/openai/...` and `/v3/hf/...` routes.

Sources: [src/huggingface_hub/inference/_providers/novita.py:18-69]()

### Cohere (`cohere`)
Handled by `CohereConversationalTask` (`[src/huggingface_hub/inference/_providers/cohere.py:12-32]`). Connects to `https://api.cohere.com` via `/compatibility/v1/chat/completions`.

Sources: [src/huggingface_hub/inference/_providers/cohere.py:12-32]()

### Fireworks AI (`fireworks-ai`)
Handled by `FireworksAIConversationalTask` (`[src/huggingface_hub/inference/_providers/fireworks_ai.py:8-27]`). Connects to `https://api.fireworks.ai` via `/inference/v1/chat/completions`.

Sources: [src/huggingface_hub/inference/_providers/fireworks_ai.py:8-27]()

Sources: [src/huggingface_hub/inference/_providers/hf_inference.py](), [src/huggingface_hub/inference/_providers/fal_ai.py](), [src/huggingface_hub/inference/_providers/together.py](), [src/huggingface_hub/inference/_providers/replicate.py](), [src/huggingface_hub/inference/_providers/deepinfra.py](), [src/huggingface_hub/inference/_providers/novita.py](), [src/huggingface_hub/inference/_providers/cohere.py](), [src/huggingface_hub/inference/_providers/fireworks_ai.py]()

## Adding a New Provider

To add a new provider to `huggingface_hub`, follow these steps:

1. **Implement the Provider Helper**: Create `src/huggingface_hub/inference/_providers/{provider_name}.py` inheriting from `TaskProviderHelper` (or specialized task classes like `BaseConversationalTask`) and overriding necessary request/response methods (`[src/huggingface_hub/inference/_providers/new_provider.md:5-70]()`).
2. **Register the Provider**: Update `src/huggingface_hub/inference/_providers/__init__.py` by adding the provider name to `PROVIDER_T` and registering its tasks in `PROVIDERS` (`[src/huggingface_hub/inference/_providers/new_provider.md:72-76]()`).
3. **Update Client Docstrings**: Update `InferenceClient.__init__` docstring to document the new provider (`[src/huggingface_hub/inference/_providers/new_provider.md:77-78]()`).
4. **Add Static Tests**: Add tests in `tests/test_inference_providers.py` for any overridden methods (`[src/huggingface_hub/inference/_providers/new_provider.md:79-82]()`).
5. **Add VCR Tests**: Configure recommended models in `tests/test_inference_client.py`, set `HF_INFERENCE_TEST_TOKEN`, record cassettes, and commit (`[src/huggingface_hub/inference/_providers/new_provider.md:83-112]()`).

Sources: [src/huggingface_hub/inference/_providers/new_provider.md:1-112]()

---

# Page: Streaming and Chat Completions

# Streaming and Chat Completions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/inference.md](docs/source/en/guides/inference.md)
- [docs/source/en/package_reference/inference_client.md](docs/source/en/package_reference/inference_client.md)
- [src/huggingface_hub/inference/_client.py](src/huggingface_hub/inference/_client.py)
- [src/huggingface_hub/inference/_common.py](src/huggingface_hub/inference/_common.py)
- [src/huggingface_hub/inference/_generated/_async_client.py](src/huggingface_hub/inference/_generated/_async_client.py)
- [tests/test_inference_async_client.py](tests/test_inference_async_client.py)
- [tests/test_inference_client.py](tests/test_inference_client.py)
- [tests/test_inference_text_generation.py](tests/test_inference_text_generation.py)
- [tests/test_init_lazy_loading.py](tests/test_init_lazy_loading.py)
- [utils/check_static_imports.py](utils/check_static_imports.py)
- [utils/generate_async_inference_client.py](utils/generate_async_inference_client.py)

</details>



This page documents the streaming capabilities and chat completion API of the InferenceClient. The chat completion API provides OpenAI-compatible interfaces for conversational AI, supporting both streaming and non-streaming responses, tool calling, structured outputs, and multi-modal inputs.

For general information about the InferenceClient, see [Inference Client](3). For details about provider selection and task-specific methods, see [Providers and Task Methods](3.1).

## Overview

The `InferenceClient` and `AsyncInferenceClient` provide two complementary methods for working with conversational models:

**Chat Completion Flow**
```mermaid
graph LR
    subgraph "Input"
        Messages["List[ChatCompletionInputMessage]"]
        Params["Parameters<br/>(max_tokens, temperature, etc.)"]
    end
    
    subgraph "Processing"
        Client["InferenceClient.chat_completion()"]
        Provider["Provider Helper<br/>(prepare_request)"]
        Streaming["stream: bool"]
    end
    
    subgraph "Output"
        NonStream["ChatCompletionOutput<br/>(complete response)"]
        Stream["Iterable[ChatCompletionStreamOutput]<br/>(token-by-token)"]
    end
    
    Messages --> Client
    Params --> Client
    Client --> Provider
    Provider --> Streaming
    Streaming -->|False| NonStream
    Streaming -->|True| Stream
```

The API is designed to be OpenAI-compatible, allowing seamless migration from OpenAI's client by changing only two lines of code. Both synchronous and asynchronous clients are available.

Sources: [src/huggingface_hub/inference/_client.py:124-152](), [docs/source/en/guides/inference.md:45-81]()

## Chat Completion API

The chat completion API provides a unified interface for conversational models across all supported providers. The method signature follows OpenAI's pattern with additional provider-specific parameters.

### Method Signature and Parameters

**Core Parameters**
```mermaid
graph TD
    subgraph "Required"
        Messages["messages: List[ChatCompletionInputMessage]"]
    end
    
    subgraph "Generation Control"
        MaxTokens["max_tokens: int"]
        Temp["temperature: float"]
        TopP["top_p: float"]
        Stop["stop: List[str]"]
    end
    
    subgraph "Advanced Features"
        Stream["stream: bool"]
        Tools["tools: List[ChatCompletionInputTool]"]
        ResponseFormat["response_format: ChatCompletionInputGrammarType"]
        StreamOptions["stream_options: ChatCompletionInputStreamOptions"]
    end
    
    subgraph "Sampling"
        Seed["seed: int"]
        FreqPenalty["frequency_penalty: float"]
        PresencePenalty["presence_penalty: float"]
        Logprobs["logprobs: bool"]
    end
    
    Messages --> Output["ChatCompletionOutput or<br/>Iterable[ChatCompletionStreamOutput]"]
    MaxTokens --> Output
    Stream --> Output
    Tools --> Output
```

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Message Input | `messages` | List of conversation messages with roles (system, user, assistant) |
| Generation | `max_tokens`, `temperature`, `top_p` | Control output length and randomness |
| Streaming | `stream`, `stream_options` | Enable token-by-token streaming |
| Tool Calling | `tools`, `tool_choice`, `tool_prompt` | Function calling capabilities |
| Structured Output | `response_format` | JSON schema or regex constraints |
| Sampling | `seed`, `frequency_penalty`, `presence_penalty` | Reproducibility and diversity control |

Sources: [src/huggingface_hub/inference/_client.py:520-578](), [src/huggingface_hub/inference/_generated/types/chat_completion.py:55-60]()

### Message Format

Messages follow a role-based structure supporting text and multi-modal content:

```python
from huggingface_hub import InferenceClient

# Text-only messages
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is the capital of France?"},
]

# Multi-modal messages (vision models)
messages = [
    {
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": image_url}},
            {"type": "text", "text": "Describe this image."},
        ],
    },
]

client = InferenceClient(model="meta-llama/Llama-3.2-11B-Vision-Instruct")
response = client.chat_completion(messages, max_tokens=100)
```

**Message Roles**: The API supports three standard roles:
- `system`: Instructions for the model's behavior
- `user`: User input or questions
- `assistant`: Model responses (for multi-turn conversations)

Sources: [src/huggingface_hub/inference/_client.py:658-793]()

## Streaming Responses

Streaming enables real-time token-by-token generation, providing a better user experience for conversational applications.

### Streaming vs Non-Streaming

**Non-Streaming Mode** (default):
```python
client = InferenceClient(model="meta-llama/Meta-Llama-3-8B-Instruct")
output = client.chat_completion(messages, max_tokens=100)
# Returns complete ChatCompletionOutput after generation finishes
print(output.choices[0].message.content)
```

**Streaming Mode**:
```python
client = InferenceClient(model="meta-llama/Meta-Llama-3-8B-Instruct")
for chunk in client.chat_completion(messages, max_tokens=100, stream=True):
    # Returns ChatCompletionStreamOutput for each token
    print(chunk.choices[0].delta.content, end="")
```

**Streaming Data Flow**
```mermaid
graph TD
    subgraph "Client Request"
        Request["POST with stream=true"]
    end
    
    subgraph "Server Response"
        SSE["Server-Sent Events<br/>(text/event-stream)"]
        Chunks["data: {...}<br/>data: {...}<br/>data: [DONE]"]
    end
    
    subgraph "Client Processing"
        Parse["_stream_chat_completion_response()"]
        Decode["Parse SSE format"]
        Yield["Yield ChatCompletionStreamOutput"]
    end
    
    Request --> SSE
    SSE --> Chunks
    Chunks --> Parse
    Parse --> Decode
    Decode --> Yield
```

The streaming implementation parses Server-Sent Events (SSE) and yields `ChatCompletionStreamOutput` objects containing delta updates.

Sources: [src/huggingface_hub/inference/_client.py:59-60](), [src/huggingface_hub/inference/_common.py:331-342]()

### Async Streaming

The `AsyncInferenceClient` provides async streaming for better performance in async applications:

```python
import asyncio
from huggingface_hub import AsyncInferenceClient

async def stream_chat():
    client = AsyncInferenceClient(model="meta-llama/Meta-Llama-3-8B-Instruct")
    async for chunk in await client.chat_completion(CHAT_COMPLETION_MESSAGES, stream=True):
        print(chunk.choices[0].delta.content, end="")

asyncio.run(stream_chat())
```

The async implementation uses `httpx2` for non-blocking HTTP requests and async iterators for streaming responses.
The `AsyncInferenceClient` is automatically generated from the synchronous `InferenceClient` code [utils/generate_async_inference_client.py:31-71]().

Sources: [src/huggingface_hub/inference/_generated/_async_client.py:112-113](), [src/huggingface_hub/inference/_generated/_async_client.py:554-731](), [src/huggingface_hub/inference/_common.py:344-355](), [tests/test_inference_async_client.py:170-173]()

### Stream Processing Details

**Parsing Server-Sent Events**:
```mermaid
graph LR
    subgraph "Raw Bytes"
        Lines["response.iter_lines()"]
    end
    
    subgraph "SSE Format"
        DataPrefix["data: {...}"]
        DoneSignal["data: [DONE]"]
    end
    
    subgraph "Parsing"
        CheckPrefix["byte_payload.startswith(b'data:')"]
        CheckDone["byte_payload == b'data: [DONE]'"]
        JSONDecode["json.loads(payload)"]
    end
    
    subgraph "Output"
        StreamOutput["ChatCompletionStreamOutput"]
        StopIter["StopIteration"]
    end
    
    Lines --> DataPrefix
    Lines --> DoneSignal
    DataPrefix --> CheckPrefix
    CheckPrefix --> JSONDecode
    JSONDecode --> StreamOutput
    DoneSignal --> CheckDone
    CheckDone --> StopIter
```

The streaming parser handles:
- Empty lines (skipped)
- Data lines starting with `data:` prefix
- Special `[DONE]` signal indicating end of stream
- Error payloads embedded in the stream

Sources: [src/huggingface_hub/inference/_common.py:357-395]()

## Advanced Features

The chat completion API supports advanced features for building sophisticated AI applications.

### Tool Calling (Function Calling)

Tools enable models to call external functions with structured arguments:

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"},
                    "format": {"type": "string", "enum": ["celsius", "fahrenheit"]},
                },
                "required": ["location", "format"],
            },
        },
    },
]

response = client.chat_completion(
    messages=[{"role": "user", "content": "What's the weather in Paris?"}],
    tools=tools,
    tool_choice="auto",
)

# Check if model called a function
if response.choices[0].message.tool_calls:
    tool_call = response.choices[0].message.tool_calls[0]
    print(f"Function: {tool_call.function.name}")
    print(f"Arguments: {tool_call.function.arguments}")
```

**Tool Calling Flow**:
```mermaid
graph TD
    subgraph "User Request"
        UserMsg["User: 'What's the weather in Paris?'"]
        Tools["Available tools:<br/>get_weather(location, format)"]
    end
    
    subgraph "Model Response"
        Decision["Model decides to call function"]
        ToolCall["tool_calls: [{<br/>  function: 'get_weather',<br/>  arguments: {'location': 'Paris', 'format': 'celsius'}<br/>}]"]
    end
    
    subgraph "Application"
        Execute["Execute get_weather()"]
        Result["Result: '22°C, sunny'"]
        Continue["Continue conversation with result"]
    end
    
    UserMsg --> Decision
    Tools --> Decision
    Decision --> ToolCall
    ToolCall --> Execute
    Execute --> Result
    Result --> Continue
```

Tool choice options:
- `"auto"`: Model decides whether to call functions
- `"none"`: Model won't call any functions
- `{"type": "function", "function": {"name": "...}}`: Force specific function

Sources: [tests/test_inference_client.py:136-195](), [src/huggingface_hub/inference/_client.py:606-608]()

### Structured Output (Response Format)

Constrain model outputs to follow JSON schemas or regex patterns:

```python
# JSON Schema constraint
response_format = {
    "type": "json_object",
    "value": {
        "properties": {
            "location": {"type": "string"},
            "activity": {"type": "string"},
            "animals_seen": {"type": "integer"},
            "animals": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["location", "activity", "animals_seen", "animals"],
    },
}

response = client.chat_completion(
    messages=[{
        "role": "user",
        "content": "I saw a puppy, cat, and raccoon during my bike ride in the park."
    }],
    response_format=response_format,
)

# Output is guaranteed to match the schema
output = json.loads(response.choices[0].message.content)
# {"location": "park", "activity": "biking", "animals_seen": 3, "animals": ["puppy", "cat", "raccoon"]}
```

Sources: [tests/test_inference_client.py:197-215](), [src/huggingface_hub/inference/_generated/types.py:57-59]()

### Multi-Modal Inputs

Vision-language models accept both text and images in messages:

```python
import base64

# Image as URL
image_url = "https://example.com/image.jpg"

# Or as base64
with open("image.jpg", "rb") as f:
    base64_image = base64.b64encode(f.read()).decode("utf-8")
    image_url = f"data:image/jpeg;base64,{base64_image}"

messages = [
    {
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": image_url}},
            {"type": "text", "text": "What's in this image?"},
        ],
    },
]

client = InferenceClient(model="meta-llama/Llama-3.2-11B-Vision-Instruct")
response = client.chat_completion(messages)
```

The `_open_as_mime_bytes` utility [src/huggingface_hub/inference/_common.py:126-190]() handles various input types (bytes, file paths, URLs, PIL Images) and converts them to `MimeBytes` [src/huggingface_hub/inference/_common.py:66-88]() for consistent processing.

Sources: [src/huggingface_hub/inference/_client.py:760-793](), [src/huggingface_hub/inference/_common.py:126-190]()

## OpenAI Compatibility

The chat completion API is designed to be compatible with OpenAI's Python client, allowing easy migration with minimal code changes.

### API Compatibility

**Migration from OpenAI**:
```python
# Before (OpenAI)
from openai import OpenAI
client = OpenAI(api_key="...", base_url="...")

# After (Hugging Face)
from huggingface_hub import InferenceClient
client = InferenceClient(api_key="...", base_url="...")

# Same code works for both
output = client.chat.completions.create(
    model="meta-llama/Meta-Llama-3-8B-Instruct",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True,
    max_tokens=100,
)
```

**Compatibility Features**:
```mermaid
graph LR
    subgraph "OpenAI API"
        OpenAIClient["OpenAI(base_url, api_key)"]
        OpenAICreate["client.chat.completions.create()"]
    end
    
    subgraph "Hugging Face API"
        HFClient["InferenceClient(base_url, api_key)"]
        HFAlias["client.chat.completions.create()<br/>(alias)"]
        HFMethod["client.chat_completion()<br/>(main method)"]
    end
    
    subgraph "Shared Interface"
        Params["Same parameters:<br/>messages, model, stream,<br/>max_tokens, temperature, etc."]
        Output["Same output types:<br/>ChatCompletionOutput<br/>ChatCompletionStreamOutput"]
    end
    
    OpenAICreate --> Params
    HFAlias --> Params
    HFMethod --> Params
    Params --> Output
```

The client provides the `chat.completions.create` alias that behaves identically to the main `chat_completion` method, ensuring compatibility with code written for OpenAI.

Sources: [docs/source/en/guides/inference.md:45-81](), [src/huggingface_hub/inference/_client.py:549-552]()

### Parameter and Type Compatibility

All input parameters and output types match OpenAI's specification:

| Feature | OpenAI Equivalent | Hugging Face Implementation |
|---------|-------------------|----------------------------|
| Messages | `messages: List[Dict]` | Same format with role/content |
| Streaming | `stream=True` | Returns `Iterable[ChatCompletionStreamOutput]` |
| Tools | `tools`, `tool_choice` | Same schema for function definitions |
| Response Format | `response_format` | Supports `json_object` and `json_schema` |
| Token Control | `max_tokens`, `stop` | Same parameter names and behavior |
| Sampling | `temperature`, `top_p`, `seed` | Identical parameter semantics |

The only difference is the model selection: Hugging Face uses Hub model IDs while OpenAI uses their proprietary model names.

Sources: [src/huggingface_hub/inference/_client.py:557-611]()

## Maintenance and Evolution

The inference types system includes automated maintenance tools to keep the types current as the Hub's inference capabilities evolve.

### Automated Updates

```mermaid
graph TD
    subgraph "Continuous Integration"
        PRChecks["PR Quality Checks"]
        StyleChecks["make style"]
        QualityChecks["make quality"]
    end
    
    subgraph "Update Process"
        DetectChanges["detect schema changes"]
        UpdateTypes["regenerate types"]
        UpdateClient["update client methods"]
        UpdateDocs["update documentation"]
    end
    
    subgraph "Validation"
        TypeCheck["type validation"]
        TestSuite["integration tests"]
        DocGen["auto-generate docs"]
    end
    
    PRChecks --> DetectChanges
    DetectChanges --> UpdateTypes
    UpdateTypes --> UpdateClient
    UpdateClient --> UpdateDocs
    UpdateDocs --> TypeCheck
    TypeCheck --> TestSuite
    TestSuite --> DocGen
```

The maintenance system automatically:
- Detects new or changed task schemas
- Regenerates Python types with proper inheritance and naming
- Updates InferenceClient method signatures to match new parameters
- Synchronizes parameter documentation across code and docs
- Validates type consistency across the entire inference pipeline

Sources: [utils/generate_async_inference_client.py:74-108]()

### Development Status

The inference types system is actively developed with some tasks still being refined:

**Currently Supported**: Most major ML tasks including text generation, image processing, audio processing, and conversational AI.

**In Development**: Some tasks are temporarily excluded from automatic parameter synchronization while their schemas are stabilized:

- `chat_completion` and `text_generation` (due to complex parameter inheritance)
- `depth_estimation` and `feature_extraction` (missing parameter schemas)
- Audio tasks requiring specialized streaming support

Sources: [src/huggingface_hub/inference/_client.py:68-104]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/package_reference/mcp.md](docs/source/en/package_reference/mcp.md)
- [src/huggingface_hub/inference/_mcp/_cli_hacks.py](src/huggingface_hub/inference/_mcp/_cli_hacks.py)
- [src/huggingface_hub/inference/_mcp/agent.py](src/huggingface_hub/inference/_mcp/agent.py)
- [src/huggingface_hub/inference/_mcp/cli.py](src/huggingface_hub/inference/_mcp/cli.py)
- [src/huggingface_hub/inference/_mcp/constants.py](src/huggingface_hub/inference/_mcp/constants.py)
- [src/huggingface_hub/inference/_mcp/mcp_client.py](src/huggingface_hub/inference/_mcp/mcp_client.py)
- [src/huggingface_hub/inference/_mcp/types.py](src/huggingface_hub/inference/_mcp/types.py)
- [src/huggingface_hub/inference/_mcp/utils.py](src/huggingface_hub/inference/_mcp/utils.py)

</details>



## Purpose and Scope

This document covers the Model Context Protocol (MCP) integration in `huggingface_hub`, which enables AI agents to use Hugging Face's inference capabilities as standardized tools. The MCP integration exposes the [Inference Client](#3) functionality through the Model Context Protocol, allowing agent frameworks like Claude Desktop, Continue, and others to perform inference tasks on Hugging Face models.

For information about using the `InferenceClient` directly without MCP, see [Inference Client](#3). For details on the underlying provider system, see [Task Methods and Providers](#3.1).

---

## Overview

The Model Context Protocol is an open standard that enables seamless integration between AI applications and external data sources. The `huggingface_hub` library implements an MCP server that exposes inference capabilities (chat completion, text generation, image generation, etc.) as MCP tools that can be used by any MCP-compatible AI agent.

### Key Features

- **Standardized Tool Interface**: Exposes 35+ inference tasks as MCP tools
- **Multi-Provider Support**: Works with all providers supported by `InferenceClient` (HF Inference, Replicate, Together AI, etc.)
- **CLI Tool**: `tiny-agents` command for quick setup and testing
- **Async Architecture**: Built on `AsyncInferenceClient` for efficient concurrent operations
- **Authentication**: Supports both Hugging Face tokens and direct provider API keys

---

## Architecture

The MCP integration sits on top of the existing inference infrastructure, translating MCP tool calls into `AsyncInferenceClient` method invocations.

### System Architecture

```mermaid
graph TB
    subgraph "AI Agent / Client"
        Agent["MCP-Compatible Agent<br/>(Claude Desktop, Continue, etc.)"]
    end
    
    subgraph "MCP Layer"
        MCPClient["MCPClient<br/>(src/huggingface_hub/inference/_mcp/mcp_client.py)"]
        AgentClass["Agent<br/>(src/huggingface_hub/inference/_mcp/agent.py)"]
        TinyAgentsCLI["tiny-agents CLI<br/>(src/huggingface_hub/inference/_mcp/cli.py)"]
    end
    
    subgraph "Inference Layer"
        AsyncClient["AsyncInferenceClient<br/>(src/huggingface_hub/inference/_generated/_async_client.py)"]
        ProviderHelper["Provider Helpers<br/>(src/huggingface_hub/inference/_providers)"]
    end
    
    subgraph "Backend Services"
        HFInference["HF Inference API"]
        ThirdParty["Third-Party Providers<br/>(Replicate, Together, etc.)"]
    end
    
    Agent -->|"MCP Protocol"| MCPClient
    MCPClient --> AsyncClient
    AgentClass --> MCPClient
    TinyAgentsCLI --> AgentClass
    AsyncClient --> ProviderHelper
    ProviderHelper --> HFInference
    ProviderHelper --> ThirdParty
```

**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:55-96](), [src/huggingface_hub/inference/_mcp/agent.py:36-52](), [src/huggingface_hub/inference/_mcp/cli.py:146-153]()

### Request Flow

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCPClient as MCPClient
    participant AsyncClient as AsyncInferenceClient
    participant Provider as Provider Helper
    participant API as Backend API
    
    Agent->>MCPClient: chat_completion(messages, tools)
    MCPClient->>AsyncClient: chat_completion(messages, tools, ...)
    AsyncClient->>Provider: prepare_request()
    Provider->>API: POST /v1/chat/completions
    API-->>Provider: response
    Provider-->>AsyncClient: ChatCompletionOutput
    AsyncClient-->>MCPClient: result
    MCPClient-->>Agent: tool_result
```

**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:250-259](), [src/huggingface_hub/inference/_generated/_async_client.py:558-762](), [src/huggingface_hub/inference/_providers/__init__.py:221-263]()

---

## Installation

The MCP integration requires the `mcp` extra dependency:

```bash
pip install huggingface_hub[mcp]
```

This installs the `mcp` package (version 1.8.0 or later) which provides the Model Context Protocol server implementation.

**Sources**: [setup.py:52]()

---

## `MCPClient`

The `MCPClient` class [src/huggingface_hub/inference/_mcp/mcp_client.py:55-96]() is the core component for connecting to MCP servers and processing chat completions with tools. It extends `AsyncInferenceClient` to integrate tool usage.

### Initialization

The `MCPClient` is initialized with an optional `model`, `provider`, `base_url`, and `api_key`, similar to `AsyncInferenceClient`. It maintains a dictionary of `ClientSession` objects for connected MCP servers and an `AsyncExitStack` for resource management.

```python
class MCPClient:
    def __init__(
        self,
        *,
        model: Optional[str] = None,
        provider: Optional[PROVIDER_OR_POLICY_T] = None,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.sessions: dict[ToolName, "ClientSession"] = {}
        self.exit_stack = AsyncExitStack()
        self.available_tools: list[ChatCompletionInputTool] = []
        # ...
        self.client = AsyncInferenceClient(
            model=None if base_url is not None else model,
            provider=provider,
            api_key=api_key,
            base_url=base_url,
        )
```
**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:55-96]()

### Connecting to MCP Servers

The `add_mcp_server` method [src/huggingface_hub/inference/_mcp/mcp_client.py:123-248]() allows connecting to different types of MCP servers:

- `"stdio"`: For local processes that communicate via standard input/output.
- `"sse"`: For Server-Sent Events servers.
- `"http"`: For Streamable HTTP servers.

Each server type requires specific parameters, such as `command` for `stdio` or `url` for `sse`/`http`. The method extracts `allowed_tools` from the parameters to filter which tools are exposed by that server.

```python
    @overload
    async def add_mcp_server(self, type: Literal["stdio"], **params: Unpack[StdioServerParameters_T]): ...

    @overload
    async def add_mcp_server(self, type: Literal["sse"], **params: Unpack[SSEServerParameters_T]): ...

    @overload
    async def add_mcp_server(self, type: Literal["http"], **params: Unpack[StreamableHTTPParameters_T]): ...

    async def add_mcp_server(self, type: ServerType, **params: Any):
        # ...
        allowed_tools = params.pop("allowed_tools", None)
        # ...
        if type == "stdio":
            # ...
        elif type == "sse":
            # ...
        elif type == "http":
            # ...
```
**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:114-248]()

### Chat Completion with Tools

The `chat_completion` method [src/huggingface_hub/inference/_mcp/mcp_client.py:250-399]() is the primary interface for interacting with the LLM and tools. It takes a list of `ChatCompletionInputMessage` and an optional list of `ChatCompletionInputTool`.

The method handles the following logic:
1. **Tool Filtering**: It filters the provided tools based on what's available from connected MCP servers.
2. **LLM Call**: It calls the underlying `AsyncInferenceClient`'s `chat_completion` method.
3. **Tool Call Handling**: If the LLM suggests a tool call, it dispatches the call to the appropriate `ClientSession` and streams the results back.
4. **Error Handling**: It catches exceptions during tool execution and formats them as tool output.

```python
    async def chat_completion(
        self,
        messages: list[ChatCompletionInputMessage],
        tools: Optional[list[ChatCompletionInputTool]] = None,
        # ...
    ) -> AsyncGenerator[ChatCompletionStreamOutput, None]:
        # ...
        # Filter tools based on available sessions
        filtered_tools = [
            tool for tool in tools if tool.function.name in self.sessions
        ] if tools else []
        # ...
        async for item in self.client.chat_completion(
            messages=messages,
            tools=filtered_tools,
            # ...
        ):
            # ...
            if item.choices[0].delta.tool_calls:
                # Handle tool calls
                # ...
                async for tool_output in self._call_tool_and_stream_results(tool_call):
                    yield tool_output
            else:
                yield item
```
**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:250-399]()

### MCP Server Types

The `ServerType` alias [src/huggingface_hub/inference/_mcp/mcp_client.py:30]() defines the supported server types: `"stdio"`, `"sse"`, and `"http"`. Each has a corresponding `TypedDict` for its parameters: `StdioServerParameters_T` [src/huggingface_hub/inference/_mcp/mcp_client.py:33-38](), `SSEServerParameters_T` [src/huggingface_hub/inference/_mcp/mcp_client.py:40-45](), and `StreamableHTTPParameters_T` [src/huggingface_hub/inference/_mcp/mcp_client.py:47-53]().

**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:30-53]()

---

## `Agent`

The `Agent` class [src/huggingface_hub/inference/_mcp/agent.py:13-52]() is a higher-level abstraction built on top of `MCPClient`, designed to simplify the creation of conversational agents. It manages the chat loop and state, acting as a wrapper around `MCPClient`.

### Initialization

An `Agent` is initialized with a `model`, a list of `servers` (MCP server configurations), an optional `provider`, `base_url`, `api_key`, and a `prompt`. It stores the chat history in `self.messages`.

```python
class Agent(MCPClient):
    def __init__(
        self,
        *,
        model: Optional[str] = None,
        servers: Iterable[ServerConfig],
        provider: Optional[PROVIDER_OR_POLICY_T] = None,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        prompt: Optional[str] = None,
    ):
        super().__init__(model=model, provider=provider, base_url=base_url, api_key=api_key)
        self._servers_cfg = list(servers)
        self.messages: list[Union[dict, ChatCompletionInputMessage]] = [
            {"role": "system", "content": prompt or DEFAULT_SYSTEM_PROMPT}
        ]
```
**Sources**: [src/huggingface_hub/inference/_mcp/agent.py:36-52]()

### Loading Tools

The `load_tools` method [src/huggingface_hub/inference/_mcp/agent.py:54-56]() iterates through the configured servers and calls `MCPClient.add_mcp_server` for each, effectively connecting to all specified MCP tools.

```python
    async def load_tools(self) -> None:
        for cfg in self._servers_cfg:
            await self.add_mcp_server(**cfg)
```
**Sources**: [src/huggingface_hub/inference/_mcp/agent.py:54-56]()

### Running the Agent

The `run` method [src/huggingface_hub/inference/_mcp/agent.py:61-100]() executes the agent's conversational loop. It takes `user_input` and an optional `abort_event`.

Key aspects of the `run` method:
- Appends user input to the message history.
- Enters a `while` loop to process turns.
- Calls `process_single_turn_with_tools` (inherited from `MCPClient`) to get LLM responses and handle tool calls.
- Manages `num_turns` to prevent infinite loops, capping at `MAX_NUM_TURNS` [src/huggingface_hub/inference/_mcp/constants.py:48]().
- Checks for `EXIT_LOOP_TOOLS` [src/huggingface_hub/inference/_mcp/constants.py:78]() (e.g., `task_complete`, `ask_question`) to determine when to exit the loop.

```python
    async def run(
        self,
        user_input: str,
        *,
        abort_event: Optional[asyncio.Event] = None,
    ) -> AsyncGenerator[Union[ChatCompletionStreamOutput, ChatCompletionInputMessage], None]:
        self.messages.append({"role": "user", "content": user_input})

        num_turns: int = 0
        next_turn_should_call_tools = True

        while True:
            if abort_event and abort_event.is_set():
                return

            async for item in self.process_single_turn_with_tools(
                self.messages,
                exit_loop_tools=EXIT_LOOP_TOOLS,
                exit_if_first_chunk_no_tool=(num_turns > 0 and next_turn_should_call_tools),
            ):
                yield item

            num_turns += 1
            last = self.messages[-1]

            if last.get("role") == "tool" and last.get("name") in {t.function.name for t in EXIT_LOOP_TOOLS}:
                return

            if last.get("role") != "tool" and num_turns > MAX_NUM_TURNS:
                return

            if last.get("role") != "tool" and next_turn_should_call_tools:
                return

            next_turn_should_call_tools = last.get("role") != "tool"
```
**Sources**: [src/huggingface_hub/inference/_mcp/agent.py:61-100]()

---

## `tiny-agents` CLI

The `tiny-agents` command-line tool [src/huggingface_hub/inference/_mcp/cli.py:15-19]() is the primary interface for running MCP agents. It provides a convenient way to load agent configurations and interact with them.

### CLI Entry Point

The CLI is registered as a console script entry point:

| Entry Point | Module Path | Purpose |
|------------|-------------|---------|
| `tiny-agents` | `huggingface_hub.inference._mcp.cli:app` | Run MCP server for AI agents |

**Sources**: [setup.py:120-124]()

### Basic Usage

```bash
# Start MCP server with default settings
tiny-agents

# Start with a specific agent configuration from a local path
tiny-agents my_agent_folder/

# Start with an agent from the Hugging Face Hub
tiny-agents my-org/my-agent-name
```

### `run_agent` Function

The `run_agent` asynchronous function [src/huggingface_hub/inference/_mcp/cli.py:22-245]() orchestrates the agent's lifecycle:
1. **Patching `anyio.open_process`**: It applies a hack to `anyio.open_process` [src/huggingface_hub/inference/_mcp/_cli_hacks.py:8-45]() to allow detached processes, preventing Ctrl+C from stopping stdio connections.
2. **Loading Agent Configuration**: It loads the agent's configuration (`agent.json`) and prompt (`PROMPT.md` or `AGENTS.md`) using `_load_agent_config` [src/huggingface_hub/inference/_mcp/utils.py:89-130]().
3. **Signal Handling**: Sets up `SIGINT` handlers for graceful shutdown.
4. **Input Resolution**: Prompts the user for any required inputs defined in the agent's configuration, resolving them from environment variables if not provided.
5. **Agent Initialization and Loop**: Initializes the `Agent` class with the loaded configuration and enters a continuous loop to process user input and agent responses.

```python
async def run_agent(
    agent_path: Optional[str],
) -> None:
    _patch_anyio_open_process()
    config, prompt = _load_agent_config(agent_path)
    # ... signal handling ...
    # ... input resolution ...
    async with Agent(
        provider=config.get("provider"),
        model=config.get("model"),
        base_url=config.get("endpointUrl"),
        api_key=config.get("apiKey"),
        servers=servers,
        prompt=prompt,
    ) as agent:
        await agent.load_tools()
        # ... print available tools ...
        while True:
            # ... handle user input and agent.run() ...
```
**Sources**: [src/huggingface_hub/inference/_mcp/cli.py:22-245]()

### Asynchronous Prompt

The `_async_prompt` function [src/huggingface_hub/inference/_mcp/_cli_hacks.py:48-88]() provides an asynchronous way to read user input from stdin, crucial for non-blocking CLI interactions, especially on Unix-like systems.

**Sources**: [src/huggingface_hub/inference/_mcp/_cli_hacks.py:48-88]()

---

## MCP Constants and Types

The `huggingface_hub.inference._mcp.constants` module [src/huggingface_hub/inference/_mcp/constants.py:1-81]() defines important constants for MCP agents:

- `FILENAME_CONFIG`: The default filename for agent configuration (`agent.json`) [src/huggingface_hub/inference/_mcp/constants.py:9]().
- `PROMPT_FILENAMES`: Possible filenames for the agent's system prompt (`PROMPT.md`, `AGENTS.md`) [src/huggingface_hub/inference/_mcp/constants.py:10]().
- `DEFAULT_AGENT`: A default agent configuration, including a model and example `stdio` servers for filesystem and Playwright tools [src/huggingface_hub/inference/_mcp/constants.py:12-31]().
- `DEFAULT_SYSTEM_PROMPT`: A default system prompt for agents [src/huggingface_hub/inference/_mcp/constants.py:34-46]().
- `MAX_NUM_TURNS`: Maximum number of turns an agent can take in a single `run` call [src/huggingface_hub/inference/_mcp/constants.py:48]().
- `TASK_COMPLETE_TOOL` and `ASK_QUESTION_TOOL`: Special `ChatCompletionInputTool` instances used to signal task completion or a need for more user input [src/huggingface_hub/inference/_mcp/constants.py:50-76]().
- `EXIT_LOOP_TOOLS`: A list containing `TASK_COMPLETE_TOOL` and `ASK_QUESTION_TOOL` [src/huggingface_hub/inference/_mcp/constants.py:78]().
- `DEFAULT_REPO_ID`: The default Hugging Face Hub repository for `tiny-agents` [src/huggingface_hub/inference/_mcp/constants.py:81]().

The `huggingface_hub.inference._mcp.types` module [src/huggingface_hub/inference/_mcp/types.py:1-45]() defines `TypedDict` structures for agent configurations:

- `InputConfig`: Defines an input parameter for an agent [src/huggingface_hub/inference/_mcp/types.py:6-11]().
- `StdioServerConfig`, `HTTPServerConfig`, `SSEServerConfig`: Configuration dictionaries for different MCP server types, including `allowed_tools` [src/huggingface_hub/inference/_mcp/types.py:14-34]().
- `ServerConfig`: A `Union` of the different server configuration types [src/huggingface_hub/inference/_mcp/types.py:36]().
- `AgentConfig`: The root configuration object for an agent, including `model`, `provider`, `apiKey`, `inputs`, and `servers` [src/huggingface_hub/inference/_mcp/types.py:39-45]().

**Sources**: [src/huggingface_hub/inference/_mcp/constants.py:1-81](), [src/huggingface_hub/inference/_mcp/types.py:1-45]()

---

## Usage Patterns for Tool-Using Agents

### Loading Agent Configurations

Agent configurations can be loaded from:
- A local directory containing `agent.json` and optionally `PROMPT.md`.
- A local `agent.json` file.
- A Hugging Face Hub dataset (e.g., `tiny-agents/tiny-agents`) where agents are stored as subfolders.

The `_load_agent_config` utility function [src/huggingface_hub/inference/_mcp/utils.py:89-130]() handles this loading logic, including fetching from the Hub using `snapshot_download` [src/huggingface_hub/inference/_mcp/utils.py:119-124]().

### Tool Result Formatting

The `format_result` utility function [src/huggingface_hub/inference/_mcp/utils.py:22-71]() formats `mcp.types.CallToolResult` objects into human-readable strings, handling various content types like text, images, audio, and resources.

```python
def format_result(result: "mcp_types.CallToolResult") -> str:
    content = result.content
    if len(content) == 0:
        return "[No content]"
    formatted_parts: list[str] = []
    for item in content:
        match item.type:
            case "text":
                formatted_parts.append(item.text)
            case "image":
                formatted_parts.append(f"[Binary Content: Image {item.mimeType}, {_get_base64_size(item.data)} bytes]\n"
                                       f"The task is complete and the content accessible to the User")
            # ... other cases ...
    return "\n".join(formatted_parts)
```
**Sources**: [src/huggingface_hub/inference/_mcp/utils.py:22-71]()

---

## Supported Tasks and Providers

The MCP server exposes all tasks supported by the underlying provider system:

### Provider-Task Matrix

The following table shows which providers support which tasks through the MCP server:

| Task | HF Inference | Replicate | Together | Fal AI | SambaNova | Others |
|------|--------------|-----------|----------|--------|-----------|--------|
| Chat Completion | ✅ | ❌ | ✅ | ❌ | ✅ | Multiple |
| Text Generation | ✅ | ❌ | ✅ | ❌ | ❌ | Multiple |
| Text to Image | ✅ | ✅ | ✅ | ✅ | ❌ | Multiple |
| Image to Text | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| ASR | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ |
| Feature Extraction | ✅ | ❌ | ❌ | ❌ | ✅ | Multiple |

For the complete provider-task compatibility matrix, see [Task Methods and Providers](#3.1).

**Sources**: [docs/source/en/guides/inference.md:193-220](), [src/huggingface_hub/inference/_providers/__init__.py:96-218]()

---

## Advanced Configuration

### Custom Provider Configuration

The MCP server can be configured to use specific providers for different tasks:

```python
# Example: Configuring provider preferences (conceptual)
{
    "text-to-image": "replicate",
    "conversational": "together",
    "feature-extraction": "hf-inference"
}
```

### Request Parameters

Each MCP tool accepts provider-specific parameters via the `extra_body` field:

| Provider | Extra Parameters | Example |
|----------|------------------|---------|
| Together | `safety_model` | `{"safety_model": "Meta-Llama/Llama-Guard-7b"}` |
| Fal AI | `num_frames` | `{"num_frames": 16}` |
| Replicate | `lora_weights` | `{"lora_weights": "https://..."}` |

**Sources**: [src/huggingface_hub/inference/_generated/_async_client.py:647-649](), [docs/source/en/guides/inference.md:522]()

---

## Testing and Development

### Local Testing

To test the MCP server locally:

```bash
# Install development dependencies
pip install huggingface_hub[mcp,testing]

# Run tests
pytest tests/test_inference_async_client.py
```

**Sources**: [setup.py:54-74](), [.github/workflows/python-tests.yml:89-130]()

### Code Generation

The `AsyncInferenceClient` used by the MCP server is automatically generated from `InferenceClient`:

```bash
# Regenerate async client
make style
# or
python utils/generate_async_inference_client.py --update
```

**Sources**: [utils/generate_async_inference_client.py:73-108](), [Makefile:18-24]()

---

## Implementation Details

### File Structure

The MCP integration consists of the following components:

```
src/huggingface_hub/inference/
├── _mcp/
│   ├── _cli_hacks.py          # CLI-specific hacks for process management
│   ├── agent.py               # Agent class for conversational agents
│   ├── cli.py                 # tiny-agents CLI entry point
│   ├── constants.py           # MCP-related constants
│   ├── mcp_client.py          # Core MCPClient implementation
│   └── types.py               # Type definitions for MCP configurations
├── _client.py                 # Sync InferenceClient
├── _generated/
│   └── _async_client.py       # Async InferenceClient (auto-generated)
├── _providers/                # Provider implementations
│   ├── __init__.py
│   ├── hf_inference.py
│   ├── replicate.py
│   ├── together.py
│   └── ...
└── _common.py                 # Shared utilities
```

**Sources**: [src/huggingface_hub/inference/_mcp/_cli_hacks.py:1-3](), [src/huggingface_hub/inference/_mcp/agent.py:1-3](), [src/huggingface_hub/inference/_mcp/cli.py:1-3](), [src/huggingface_hub/inference/_mcp/constants.py:1-3](), [src/huggingface_hub/inference/_mcp/mcp_client.py:1-3](), [src/huggingface_hub/inference/_mcp/types.py:1-3]()

### Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `MCPClient` | [src/huggingface_hub/inference/_mcp/mcp_client.py:55-96]() | Core client for connecting to MCP servers and processing tool-augmented chat completions. |
| `Agent` | [src/huggingface_hub/inference/_mcp/agent.py:13-52]() | High-level class for conversational agents, wrapping `MCPClient` with chat loop management. |
| `run_agent` | [src/huggingface_hub/inference/_mcp/cli.py:22-245]() | Main function for the `tiny-agents` CLI, handling agent loading and execution. |
| `_load_agent_config` | [src/huggingface_hub/inference/_mcp/utils.py:89-130]() | Utility to load agent configurations from local files or the Hugging Face Hub. |
| `AsyncInferenceClient` | [src/huggingface_hub/inference/_generated/_async_client.py:114-152]() | Async inference interface, used by `MCPClient` for LLM calls. |
| `get_provider_helper()` | [src/huggingface_hub/inference/_providers/__init__.py:221-263]() | Provider selection logic. |
| `TaskProviderHelper` | [src/huggingface_hub/inference/_providers/_common.py:69-273]() | Base provider class. |

**Sources**: [src/huggingface_hub/inference/_mcp/mcp_client.py:55-96](), [src/huggingface_hub/inference/_mcp/agent.py:13-52](), [src/huggingface_hub/inference/_mcp/cli.py:22-245](), [src/huggingface_hub/inference/_mcp/utils.py:89-130](), [src/huggingface_hub/inference/_generated/_async_client.py:114-152](), [src/huggingface_hub/inference/_providers/__init__.py:221-263](), [src/huggingface_hub/inference/_providers/_common.py:69-140]()

---

## Limitations and Considerations

### Current Limitations

1. **Streaming Support**: While `AsyncInferenceClient` supports streaming, MCP tool responses are currently non-streaming
2. **Binary Data**: Large binary inputs (images, audio) are base64-encoded, which increases payload size
3. **Provider Differences**: Not all providers support all parameters; unsupported parameters are silently ignored

### Performance Considerations

- **Cold Starts**: First request to a provider may be slower due to model loading
- **Rate Limits**: Provider rate limits apply to MCP requests
- **Connection Pooling**: The async client maintains a connection pool for efficiency

**Sources**: [src/huggingface_hub/inference/_generated/_async_client.py:272-318](), [src/huggingface_hub/inference/_common.py:259-285]()

---

## Related Documentation

- [Inference Client](#3) - Direct usage of `InferenceClient` without MCP
- [Task Methods and Providers](#3.1) - Detailed provider capabilities
- [Streaming and Chat Completions](#3.2) - Streaming response handling
- [Authentication and Security](#8) - Token management and security

**Sources**: [docs/source/en/guides/inference.md](), [docs/source/en/package_reference/inference_client.md]()

---

# Page: Generated Inference Types

# Generated Inference Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/package_reference/inference_types.md](docs/source/en/package_reference/inference_types.md)
- [docs/source/ko/package_reference/inference_types.md](docs/source/ko/package_reference/inference_types.md)
- [src/huggingface_hub/inference/_generated/types/__init__.py](src/huggingface_hub/inference/_generated/types/__init__.py)
- [src/huggingface_hub/inference/_generated/types/automatic_speech_recognition.py](src/huggingface_hub/inference/_generated/types/automatic_speech_recognition.py)
- [src/huggingface_hub/inference/_generated/types/chat_completion.py](src/huggingface_hub/inference/_generated/types/chat_completion.py)
- [src/huggingface_hub/inference/_generated/types/depth_estimation.py](src/huggingface_hub/inference/_generated/types/depth_estimation.py)
- [src/huggingface_hub/inference/_generated/types/document_question_answering.py](src/huggingface_hub/inference/_generated/types/document_question_answering.py)
- [src/huggingface_hub/inference/_generated/types/feature_extraction.py](src/huggingface_hub/inference/_generated/types/feature_extraction.py)
- [src/huggingface_hub/inference/_generated/types/fill_mask.py](src/huggingface_hub/inference/_generated/types/fill_mask.py)
- [src/huggingface_hub/inference/_generated/types/image_to_image.py](src/huggingface_hub/inference/_generated/types/image_to_image.py)
- [src/huggingface_hub/inference/_generated/types/image_to_text.py](src/huggingface_hub/inference/_generated/types/image_to_text.py)
- [src/huggingface_hub/inference/_generated/types/table_question_answering.py](src/huggingface_hub/inference/_generated/types/table_question_answering.py)
- [src/huggingface_hub/inference/_generated/types/text_generation.py](src/huggingface_hub/inference/_generated/types/text_generation.py)
- [src/huggingface_hub/inference/_generated/types/text_to_audio.py](src/huggingface_hub/inference/_generated/types/text_to_audio.py)
- [src/huggingface_hub/inference/_generated/types/text_to_image.py](src/huggingface_hub/inference/_generated/types/text_to_image.py)
- [src/huggingface_hub/inference/_generated/types/text_to_speech.py](src/huggingface_hub/inference/_generated/types/text_to_speech.py)
- [src/huggingface_hub/inference/_generated/types/zero_shot_object_detection.py](src/huggingface_hub/inference/_generated/types/zero_shot_object_detection.py)
- [utils/check_task_parameters.py](utils/check_task_parameters.py)
- [utils/generate_inference_types.py](utils/generate_inference_types.py)

</details>



This page details the automatically generated dataclasses found in `src/huggingface_hub/inference/_generated/types/` [src/huggingface_hub/inference/_generated/types/__init__.py:1-204](). These types are crucial for defining the input and output structures for various inference tasks supported by the Hugging Face Hub. They are synchronized from the `huggingface.js` project and maintained through an automated workflow.

## Purpose and Scope

The `huggingface_hub` library provides a Python client for interacting with the Hugging Face Hub, including its inference API. To ensure type safety and clear definitions for the diverse range of ML tasks, the library uses Python dataclasses to represent the expected inputs, outputs, and parameters for each task. These dataclasses are not manually written but are generated from JSON schemas defined in the `@huggingface.js/tasks` package [docs/source/en/package_reference/inference_types.md:13-14](). This generation process ensures consistency between the Python client and the underlying API specifications.

The generated types are located in `src/huggingface_hub/inference/_generated/types/` [src/huggingface_hub/inference/_generated/types/__init__.py:1-204](). For example, `src/huggingface_hub/inference/_generated/types/chat_completion.py` [src/huggingface_hub/inference/_generated/types/chat_completion.py:1-347]() defines types like `ChatCompletionInput` and `ChatCompletionOutput` for the chat completion task. Similarly, `src/huggingface_hub/inference/_generated/types/image_to_image.py` [src/huggingface_hub/inference/_generated/types/image_to_image.py:1-60]() defines types for image-to-image tasks.

Sources:
- [src/huggingface_hub/inference/_generated/types/__init__.py:1-204]()
- [src/huggingface_hub/inference/_generated/types/chat_completion.py:1-347]()
- [src/huggingface_hub/inference/_generated/types/image_to_image.py:1-60]()
- [docs/source/en/package_reference/inference_types.md:13-14]()

## Generation Process

The generation of these inference types is orchestrated by the `utils/generate_inference_types.py` script [utils/generate_inference_types.py:1-397](). This script fetches the latest JSON schemas from the `huggingface.js` repository and converts them into Python dataclasses.

### Key Steps in `generate_inference_types.py`

1.  **Schema Retrieval**: The script implicitly relies on the JSON schemas from `@huggingface.js/tasks` [docs/source/en/package_reference/inference_types.md:13-14](). While the direct download mechanism isn't shown in the provided snippet, the script's purpose is to process these schemas.
2.  **Code Generation**: For each task's schema, the script generates a corresponding Python file within `src/huggingface_hub/inference/_generated/types/` [utils/generate_inference_types.py:27-27]().
3.  **Dataclass Transformation**:
    *   It identifies classes defined with `@dataclass` and transforms them to inherit from `BaseInferenceType` and use `@dataclass_with_extra` [utils/generate_inference_types.py:164-170](). This ensures all generated types conform to a common base and can handle extra fields.
    *   It handles shared class names (e.g., `BoundingBox`, `GenerationParameters`) by prefixing them with the task name to avoid naming conflicts and ensure uniqueness (e.g., `AudioClassificationOutputElement` instead of `ClassificationOutput`) [utils/generate_inference_types.py:91-99](). The `_fix_naming_for_shared_classes` function [utils/generate_inference_types.py:177-195]() performs this renaming.
    *   Specific adjustments are made for tasks like `summarization` and `translation` to rename `Text2TextGenerationParameters` [utils/generate_inference_types.py:198-204]().
4.  **`__init__.py` Update**: The script updates `src/huggingface_hub/inference/_generated/types/__init__.py` [utils/generate_inference_types.py:26-27]() to import all newly generated dataclasses, making them accessible from the `huggingface_hub.inference._generated.types` module [src/huggingface_hub/inference/_generated/types/__init__.py:6-196]().
5.  **Documentation Generation**: It also generates or updates the documentation pages for these types in both English and Korean (`docs/source/en/package_reference/inference_types.md` and `docs/source/ko/package_reference/inference_types.md`) [utils/generate_inference_types.py:30-33](). These documentation files include `[[autodoc]]` directives to automatically generate API reference for each dataclass [docs/source/en/package_reference/inference_types.md:22-26]().

### `check_task_parameters.py`

The `utils/check_task_parameters.py` script [utils/check_task_parameters.py:1-813]() plays a complementary role by ensuring that the `InferenceClient` task methods correctly reflect the parameters defined in these generated dataclasses. It performs checks and updates on method signatures and docstrings to maintain consistency.

**Key functionalities of `check_task_parameters.py`**:
*   Detects and adds missing parameters to method signatures.
*   Detects and adds missing parameters to method docstrings.
*   Detects and updates outdated parameters in method signatures and docstrings.
*   It uses `libcst` for abstract syntax tree (AST) manipulation to programmatically inspect and modify Python code [utils/check_task_parameters.py:47-50]().
*   The `DataclassFieldCollector` visitor [utils/check_task_parameters.py:99-147]() extracts fields and their types from the generated dataclasses.
*   The `MethodArgumentsCollector` visitor [utils/check_task_parameters.py:167-177]() collects arguments from `InferenceClient` methods.

### Diagram: Inference Type Generation Workflow

```mermaid
graph TD
    subgraph "Hugging Face Ecosystem"
        A["@huggingface.js/tasks (JSON Schemas)"]
    end

    subgraph "huggingface_hub Repository"
        direction LR
        B["utils/generate_inference_types.py"]
        C["src/huggingface_hub/inference/_generated/types/"]
        D["src/huggingface_hub/inference/_generated/types/__init__.py"]
        E["docs/source/en/package_reference/inference_types.md"]
        F["docs/source/ko/package_reference/inference_types.md"]
        G["utils/check_task_parameters.py"]
        H["src/huggingface_hub/inference/_client.py (InferenceClient)"]
    end

    A -- "Provides JSON Schemas" --> B
    B -- "Generates Python dataclasses" --> C
    B -- "Updates imports" --> D
    B -- "Generates/Updates documentation" --> E
    B -- "Generates/Updates documentation" --> F
    C -- "Dataclasses as source of truth" --> G
    G -- "Verifies/Updates method signatures & docstrings" --> H
```
Sources:
- [utils/generate_inference_types.py:1-397]()
- [utils/generate_inference_types.py:27-27]()
- [utils/generate_inference_types.py:164-170]()
- [utils/generate_inference_types.py:91-99]()
- [utils/generate_inference_types.py:177-195]()
- [utils/generate_inference_types.py:198-204]()
- [utils/generate_inference_types.py:26-27]()
- [src/huggingface_hub/inference/_generated/types/__init__.py:6-196]()
- [utils/generate_inference_types.py:30-33]()
- [docs/source/en/package_reference/inference_types.md:13-14]()
- [docs/source/en/package_reference/inference_types.md:22-26]()
- [utils/check_task_parameters.py:1-813]()
- [utils/check_task_parameters.py:47-50]()
- [utils/check_task_parameters.py:99-147]()
- [utils/check_task_parameters.py:167-177]()

## Nightly Update Workflow

The generation and synchronization of these types are part of a nightly automated workflow. This ensures that the `huggingface_hub` Python client always reflects the latest API specifications from `huggingface.js`.

The workflow typically involves:
1.  **Fetching Latest Schemas**: The `generate_inference_types.py` script is executed, which pulls the most recent task definitions.
2.  **Code Regeneration**: The Python dataclasses in `src/huggingface_hub/inference/_generated/types/` are regenerated.
3.  **Consistency Checks**: The `check_task_parameters.py` script is run to validate and update the `InferenceClient` methods.
4.  **Documentation Update**: The API reference documentation is regenerated.
5.  **Commit and Push**: The changes are committed to the repository, ensuring the codebase is up-to-date.

This automated process minimizes manual effort and reduces the risk of discrepancies between the client library and the Hub's inference API.

### Diagram: Nightly Update Workflow

```mermaid
graph TD
    subgraph "Nightly Workflow"
        A["Scheduled Job (e.g., GitHub Actions)"]
        B["Run utils/generate_inference_types.py"]
        C["Run utils/check_task_parameters.py"]
        D["Commit & Push Changes"]
    end

    subgraph "Codebase Artifacts"
        E["src/huggingface_hub/inference/_generated/types/*"]
        F["src/huggingface_hub/inference/_generated/types/__init__.py"]
        G["docs/source/en/package_reference/inference_types.md"]
        H["docs/source/ko/package_reference/inference_types.md"]
        I["src/huggingface_hub/inference/_client.py"]
    end

    A -- "Triggers" --> B
    B -- "Generates/Updates" --> E
    B -- "Updates" --> F
    B -- "Generates/Updates" --> G
    B -- "Generates/Updates" --> H
    B -- "Success" --> C
    C -- "Verifies/Updates" --> I
    C -- "Success" --> D
    D -- "Updates Repository" --> E
    D -- "Updates Repository" --> F
    D -- "Updates Repository" --> G
    D -- "Updates Repository" --> H
    D -- "Updates Repository" --> I
```
Sources:
- [utils/generate_inference_types.py:1-397]()
- [src/huggingface_hub/inference/_generated/types/__init__.py:1-204]()
- [utils/check_task_parameters.py:1-813]()
- [docs/source/en/package_reference/inference_types.md:1-450]()
- [docs/source/ko/package_reference/inference_types.md:1-449]()

## Example: `ChatCompletionInput`

The `ChatCompletionInput` dataclass [src/huggingface_hub/inference/_generated/types/chat_completion.py:125-188]() is an example of a generated type. It defines the structure for input messages to the chat completion task, including fields like `messages`, `frequency_penalty`, `max_tokens`, and `temperature`.

```python
# src/huggingface_hub/inference/_generated/types/chat_completion.py
@dataclass_with_extra
class ChatCompletionInput(BaseInferenceType):
    """Chat Completion Input.
    Auto-generated from TGI specs.
    For more details, check out
    https://github.com/huggingface/huggingface.js/blob/main/packages/tasks/scripts/inference-tgi-import.ts.
    """

    messages: list[ChatCompletionInputMessage]
    """A list of messages comprising the conversation so far."""
    frequency_penalty: float | None = None
    """Number between -2.0 and 2.0. Positive values penalize new tokens based on their existing
    frequency in the text so far,
    decreasing the model's likelihood to repeat the same line verbatim.
    """
    # ... other fields
```
This dataclass inherits from `BaseInferenceType` [src/huggingface_hub/inference/_generated/types/chat_completion.py:12-12]() and uses `@dataclass_with_extra` [src/huggingface_hub/inference/_generated/types/chat_completion.py:12-12](), which allows for additional, unspecified fields to be passed without raising errors, providing flexibility for future API extensions.

Sources:
- [src/huggingface_hub/inference/_generated/types/chat_completion.py:125-188]()
- [src/huggingface_hub/inference/_generated/types/chat_completion.py:12-12]()

---

# Page: Inference Endpoints

# Inference Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/inference_endpoints.md](docs/source/en/guides/inference_endpoints.md)
- [docs/source/en/package_reference/inference_endpoints.md](docs/source/en/package_reference/inference_endpoints.md)
- [docs/source/ko/guides/inference_endpoints.md](docs/source/ko/guides/inference_endpoints.md)
- [src/huggingface_hub/_inference_endpoints.py](src/huggingface_hub/_inference_endpoints.py)
- [src/huggingface_hub/cli/inference_endpoints.py](src/huggingface_hub/cli/inference_endpoints.py)
- [tests/test_inference_endpoints.py](tests/test_inference_endpoints.py)

</details>



This page details the `huggingface_hub` library's integration with Hugging Face Inference Endpoints. It covers the `InferenceEndpoint` object, its lifecycle (deployment, pausing, resuming, scaling to zero), and the `hf endpoints` CLI commands. Inference Endpoints provide a secure, production-ready solution for deploying models on a dedicated and autoscaling infrastructure managed by Hugging Face.

For a more general overview of Inference Endpoints, refer to the [official documentation](https://huggingface.co/docs/inference-endpoints/index).

## InferenceEndpoint Object

The core of the Inference Endpoints integration is the `InferenceEndpoint` dataclass [src/huggingface_hub/_inference_endpoints.py:116-178](). This object encapsulates all information about a deployed Inference Endpoint, including its configuration, status, and URL. It also provides methods to interact with the endpoint's lifecycle and run inference.

```python
@dataclass
class InferenceEndpoint:
    """
    Contains information about a deployed Inference Endpoint.
    """
    name: str = field(init=False)
    namespace: str
    repository: str
    status: InferenceEndpointStatus
    url: Optional[str]
    framework: str
    revision: str
    task: str
    created_at: datetime
    updated_at: datetime
    type: InferenceEndpointType
    raw: dict
    token: str | bool | None = None
```

The `InferenceEndpoint` object is initialized with data fetched from the Hugging Face Inference Endpoints API. Key attributes include:
*   `name`: The unique name of the endpoint.
*   `namespace`: The namespace (user or organization) where the endpoint is deployed.
*   `repository`: The model repository deployed on the endpoint.
*   `status`: The current status of the endpoint, represented by `InferenceEndpointStatus` [src/huggingface_hub/_inference_endpoints.py:93-102]().
*   `url`: The URL of the endpoint, available when the endpoint is `running`.
*   `client` and `async_client`: Properties that return `InferenceClient` and `AsyncInferenceClient` instances, respectively, for running inference [src/huggingface_hub/_inference_endpoints.py:600-619]().

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:116-178]()
*   [src/huggingface_hub/_inference_endpoints.py:93-102]()
*   [src/huggingface_hub/_inference_endpoints.py:600-619]()

### Inference Endpoint Status

The `InferenceEndpointStatus` enum [src/huggingface_hub/_inference_endpoints.py:93-102]() defines the possible states of an Inference Endpoint:
*   `PENDING`: The endpoint is waiting to be scheduled.
*   `INITIALIZING`: The endpoint is being set up.
*   `UPDATING`: The endpoint is currently being updated.
*   `UPDATE_FAILED`: An update attempt failed.
*   `RUNNING`: The endpoint is active and ready to serve requests.
*   `PAUSED`: The endpoint is paused and not serving requests.
*   `FAILED`: The endpoint failed to deploy or operate.
*   `SCALED_TO_ZERO`: The endpoint has been scaled down to zero replicas.

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:93-102]()

### Inference Endpoint Type

The `InferenceEndpointType` enum [src/huggingface_hub/_inference_endpoints.py:104-108]() specifies the access type of an Inference Endpoint:
*   `PUBLIC`: Accessible to anyone.
*   `AUTHENTICATED`: Requires an authentication token to access.
*   `PRIVATE`: Only accessible within a private network or specific configurations.

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:104-108]()

### Inference Endpoint Scaling Metric

The `InferenceEndpointScalingMetric` enum [src/huggingface_hub/_inference_endpoints.py:110-113]() defines metrics used for autoscaling:
*   `PENDING_REQUESTS`: Scales based on the number of pending inference requests.
*   `HARDWARE_USAGE`: Scales based on hardware utilization.

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:110-113]()

## Inference Endpoint Lifecycle

The `huggingface_hub` library provides methods within `HfApi` and `InferenceEndpoint` to manage the full lifecycle of an Inference Endpoint.

### Deployment

Inference Endpoints can be deployed using `HfApi.create_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:200-201](). This method takes various parameters to configure the endpoint, such as the model `repository`, `framework`, `task`, `accelerator`, `vendor`, `region`, `instance_type`, `instance_size`, and `type`.

```python
from huggingface_hub import HfApi

api = HfApi()
endpoint = api.create_inference_endpoint(
    "my-endpoint-name",
    repository="gpt2",
    framework="pytorch",
    task="text-generation",
    accelerator="cpu",
    vendor="aws",
    region="us-east-1",
    type="authenticated",
    instance_size="x2",
    instance_type="intel-icl"
)
print(endpoint)
```

For deploying models from the curated catalog, `HfApi.create_inference_endpoint_from_catalog` [src/huggingface_hub/_inference_endpoints.py:203-204]() can be used. This simplifies deployment by using pre-tested recipes.

Custom Docker images can be specified using the `custom_image` parameter [src/huggingface_hub/_inference_endpoints.py:28-49](). This allows users to deploy models with specific environments or custom inference servers. The `_build_endpoint_image_payload` function [src/huggingface_hub/_inference_endpoints.py:22-49]() handles the construction of the image payload, including container registry credentials. Parallelism settings like `tensor_parallel_size` and `data_parallel_size` can be configured via `_set_parallelism_in_image` [src/huggingface_hub/_inference_endpoints.py:60-90]().

#### Deployment Flow
```mermaid
graph TD
    A[User calls create_inference_endpoint] --> B{Custom Image specified?};
    B -- Yes --> C[Call _build_endpoint_image_payload];
    B -- No --> D[Use default Hugging Face image];
    C --> E[Call _set_parallelism_in_image if parallel settings provided];
    D --> F[Construct API payload];
    E --> F;
    F --> G[Send POST request to /v2/endpoint API];
    G --> H[API creates Inference Endpoint];
    H --> I[Return InferenceEndpoint object];
```
**Diagram: Inference Endpoint Deployment Flow**

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:200-201]()
*   [src/huggingface_hub/_inference_endpoints.py:203-204]()
*   [src/huggingface_hub/_inference_endpoints.py:28-49]()
*   [src/huggingface_hub/_inference_endpoints.py:22-49]()
*   [src/huggingface_hub/_inference_endpoints.py:60-90]()

### Retrieving and Listing Endpoints

Existing Inference Endpoints can be retrieved by name using `HfApi.get_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:206-207]() or listed using `HfApi.list_inference_endpoints` [src/huggingface_hub/_inference_endpoints.py:209-210](). Both methods accept an optional `namespace` parameter.

```python
from huggingface_hub import HfApi

api = HfApi()
# Get a specific endpoint
endpoint = api.get_inference_endpoint("my-endpoint-name")
print(endpoint)

# List all endpoints in a namespace
endpoints = api.list_inference_endpoints(namespace="my-org")
for ep in endpoints:
    print(ep.name, ep.status)
```

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:206-207]()
*   [src/huggingface_hub/_inference_endpoints.py:209-210]()

### Checking Deployment Status

After deployment, an endpoint's status can be checked via its `status` attribute. The `InferenceEndpoint.fetch()` method [src/huggingface_hub/_inference_endpoints.py:500-501]() updates the endpoint's internal state by making a fresh API call. To wait for an endpoint to reach a `RUNNING` state, `InferenceEndpoint.wait()` [src/huggingface_hub/_inference_endpoints.py:510-511]() can be used, which blocks until the endpoint is ready or a timeout occurs, raising `InferenceEndpointTimeoutError` [src/huggingface_hub/_inference_endpoints.py:8]() on timeout.

```python
from huggingface_hub import InferenceEndpointTimeoutError

# Assuming 'endpoint' is an InferenceEndpoint object
try:
    endpoint.wait(timeout=300) # Wait up to 5 minutes
    print(f"Endpoint {endpoint.name} is running at {endpoint.url}")
except InferenceEndpointTimeoutError:
    print(f"Endpoint {endpoint.name} did not become ready in time.")
```

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:500-501]()
*   [src/huggingface_hub/_inference_endpoints.py:510-511]()
*   [src/huggingface_hub/_inference_endpoints.py:8]()

### Pausing and Resuming

To save costs, an Inference Endpoint can be paused using `InferenceEndpoint.pause()` [src/huggingface_hub/_inference_endpoints.py:540-541]() or `HfApi.pause_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:212-213](). A paused endpoint will have its `status` set to `PAUSED`. To reactivate it, `InferenceEndpoint.resume()` [src/huggingface_hub/_inference_endpoints.py:550-551]() or `HfApi.resume_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:215-216]() can be used.

```python
# Pause the endpoint
endpoint.pause()
print(f"Endpoint {endpoint.name} status: {endpoint.status}")

# Resume the endpoint and wait for it to be ready
endpoint.resume()
endpoint.wait()
print(f"Endpoint {endpoint.name} status: {endpoint.status}")
```

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:540-541]()
*   [src/huggingface_hub/_inference_endpoints.py:212-213]()
*   [src/huggingface_hub/_inference_endpoints.py:550-551]()
*   [src/huggingface_hub/_inference_endpoints.py:215-216]()

### Scaling to Zero

Inference Endpoints can be manually scaled to zero replicas using `InferenceEndpoint.scale_to_zero()` [src/huggingface_hub/_inference_endpoints.py:560-561]() or `HfApi.scale_to_zero_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:218-219](). This sets the endpoint's `status` to `SCALED_TO_ZERO`.

```python
endpoint.scale_to_zero()
print(f"Endpoint {endpoint.name} status: {endpoint.status}")
```

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:560-561]()
*   [src/huggingface_hub/_inference_endpoints.py:218-219]()

### Updating and Deleting

An endpoint's configuration can be updated using `InferenceEndpoint.update()` [src/huggingface_hub/_inference_endpoints.py:570-571]() or `HfApi.update_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:221-222](). To remove an endpoint, `InferenceEndpoint.delete()` [src/huggingface_hub/_inference_endpoints.py:580-581]() or `HfApi.delete_inference_endpoint` [src/huggingface_hub/_inference_endpoints.py:224-225]() can be used.

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:570-571]()
*   [src/huggingface_hub/_inference_endpoints.py:221-222]()
*   [src/huggingface_hub/_inference_endpoints.py:580-581]()
*   [src/huggingface_hub/_inference_endpoints.py:224-225]()

### Running Inference

Once an `InferenceEndpoint` is in the `RUNNING` state, inference can be performed using its `client` or `async_client` properties. These properties return instances of `InferenceClient` and `AsyncInferenceClient` respectively, which provide task-specific methods for various ML tasks.

```python
# Assuming 'endpoint' is a running InferenceEndpoint for text-generation
response = endpoint.client.text_generation("Hello, I am a language model and I can")
print(response)

# For asynchronous operations
import asyncio
async def run_async_inference():
    response = await endpoint.async_client.text_generation("What is the capital of France?")
    print(response)

asyncio.run(run_async_inference())
```

If the endpoint is not running, accessing `client` or `async_client` will raise an `InferenceEndpointError` [src/huggingface_hub/_inference_endpoints.py:8]().

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:8]()

## `hf endpoints` CLI

The `huggingface_hub` library provides a command-line interface (`hf endpoints`) for managing Inference Endpoints. This CLI is built using `typer` and `click` [src/huggingface_hub/cli/inference_endpoints.py:6-7]().

```bash
hf endpoints --help
```

### Listing Endpoints

The `hf endpoints list` or `hf endpoints ls` command lists all Inference Endpoints for a given namespace.

```bash
hf endpoints ls --namespace my-org
```

This command calls `HfApi.list_inference_endpoints` [src/huggingface_hub/cli/inference_endpoints.py:116-117]() and formats the output as a table [src/huggingface_hub/cli/inference_endpoints.py:140]().

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:116-117]()
*   [src/huggingface_hub/cli/inference_endpoints.py:140]()
*   [src/huggingface_hub/cli/inference_endpoints.py:6-7]()

### Listing Hardware

The `hf endpoints hardware` command lists available hardware configurations for deploying Inference Endpoints. It can be filtered by `vendor`, `region`, `accelerator`, and `instance_type`. By default, it only shows deployable hardware (available status and sufficient quota), but the `--all` flag can show all combinations [src/huggingface_hub/cli/inference_endpoints.py:180-186]().

```bash
hf endpoints hardware --accelerator gpu --vendor aws
```

This command uses `HfApi.list_inference_endpoints_hardware` [src/huggingface_hub/cli/inference_endpoints.py:198]() to fetch the hardware list. The `_is_deployable` function [src/huggingface_hub/cli/inference_endpoints.py:147-151]() determines if a hardware configuration is currently deployable.

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:180-186]()
*   [src/huggingface_hub/cli/inference_endpoints.py:198]()
*   [src/huggingface_hub/cli/inference_endpoints.py:147-151]()

### Deploying Endpoints

The `hf endpoints deploy` command creates a new Inference Endpoint.

```bash
hf endpoints deploy my-endpoint-name \
    --repo gpt2 \
    --framework pytorch \
    --accelerator cpu \
    --vendor aws \
    --region us-east-1 \
    --instance-size x2 \
    --instance-type intel-icl \
    --task text-generation
```

For catalog deployments, `hf endpoints catalog deploy` is available:

```bash
hf endpoints catalog deploy --repo openai/gpt-oss-120b
hf endpoints catalog deploy --recipe artisanal-quinoa-yz9ynamx
```

This command maps CLI arguments to parameters for `HfApi.create_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:230-231]() or `HfApi.create_inference_endpoint_from_catalog` [src/huggingface_hub/cli/inference_endpoints.py:233-234](). It also handles custom image configurations, including `engine`, `health_route`, and `port` [src/huggingface_hub/cli/inference_endpoints.py:68-89](), and parallelism settings `tensor_parallel_size` and `data_parallel_size` [src/huggingface_hub/cli/inference_endpoints.py:91-105]().

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:230-231]()
*   [src/huggingface_hub/cli/inference_endpoints.py:233-234]()
*   [src/huggingface_hub/cli/inference_endpoints.py:68-89]()
*   [src/huggingface_hub/cli/inference_endpoints.py:91-105]()

### Describing an Endpoint

The `hf endpoints describe` command provides detailed information about a specific Inference Endpoint.

```bash
hf endpoints describe my-endpoint-name
```

This command calls `HfApi.get_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:400]() and outputs the raw endpoint data [src/huggingface_hub/cli/inference_endpoints.py:402]().

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:400]()
*   [src/huggingface_hub/cli/inference_endpoints.py:402]()

### Pausing, Resuming, and Scaling

The CLI provides commands for managing the state of an endpoint:
*   `hf endpoints pause <name>`: Pauses an endpoint.
*   `hf endpoints resume <name>`: Resumes a paused endpoint.
*   `hf endpoints scale-to-zero <name>`: Scales an endpoint to zero replicas.

These commands correspond to `HfApi.pause_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:415](), `HfApi.resume_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:430](), and `HfApi.scale_to_zero_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:445]() respectively.

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:415]()
*   [src/huggingface_hub/cli/inference_endpoints.py:430]()
*   [src/huggingface_hub/cli/inference_endpoints.py:445]()

### Updating an Endpoint

The `hf endpoints update` command allows modifying an existing endpoint's configuration.

```bash
hf endpoints update my-endpoint-name --min-replica 1 --max-replica 2
```

This command uses `HfApi.update_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:460]() to apply changes.

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:460]()

### Deleting an Endpoint

The `hf endpoints delete` command removes an Inference Endpoint.

```bash
hf endpoints delete my-endpoint-name
```

This command calls `HfApi.delete_inference_endpoint` [src/huggingface_hub/cli/inference_endpoints.py:475]().

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:475]()

### Inference Catalog

The `hf endpoints catalog` subcommand provides tools to interact with the Inference Endpoints catalog:
*   `hf endpoints catalog ls`: Lists models available in the catalog.
*   `hf endpoints catalog deploy`: Deploys an endpoint from the catalog.

```bash
hf endpoints catalog ls --task text-generation --accelerator neuron
```

This uses `HfApi.list_inference_catalog` [src/huggingface_hub/cli/inference_endpoints.py:500]() to retrieve catalog models and recipes.

Sources:
*   [src/huggingface_hub/cli/inference_endpoints.py:500]()

## Integration with `HfApi`

The `HfApi` class [src/huggingface_hub/_inference_endpoints.py:14]() serves as the central interface for all Inference Endpoints operations. It exposes methods that directly interact with the Hugging Face Inference Endpoints API.

```mermaid
graph TD
    A[User Code] --> B[HfApi];
    B -- create_inference_endpoint --> C[Inference Endpoints API];
    B -- get_inference_endpoint --> C;
    B -- list_inference_endpoints --> C;
    B -- update_inference_endpoint --> C;
    B -- pause_inference_endpoint --> C;
    B -- resume_inference_endpoint --> C;
    B -- scale_to_zero_inference_endpoint --> C;
    B -- delete_inference_endpoint --> C;
    B -- list_inference_endpoints_hardware --> C;
    B -- list_inference_catalog --> C;
    B -- create_inference_endpoint_from_catalog --> C;
    C --> D[Hugging Face Inference Endpoints Backend];
```
**Diagram: HfApi Interaction with Inference Endpoints Backend**

Sources:
*   [src/huggingface_hub/_inference_endpoints.py:14]()

## Data Flow for Endpoint Management

```mermaid
sequenceDiagram
    actor User
    participant CLI as "hf endpoints CLI"
    participant PythonAPI as "Python API (HfApi, InferenceEndpoint)"
    participant HFBackend as "Hugging Face Inference Endpoints Backend"

    User->>CLI: hf endpoints deploy my-endpoint --repo gpt2
    CLI->>PythonAPI: HfApi.create_inference_endpoint(...)
    PythonAPI->>HFBackend: POST /v2/endpoint (create endpoint request)
    HFBackend-->>PythonAPI: 200 OK (endpoint details)
    PythonAPI-->>CLI: InferenceEndpoint object
    CLI-->>User: Endpoint created: my-endpoint (status: pending)

    User->>CLI: hf endpoints describe my-endpoint
    CLI->>PythonAPI: HfApi.get_inference_endpoint("my-endpoint")
    PythonAPI->>HFBackend: GET /v2/endpoint/my-endpoint
    HFBackend-->>PythonAPI: 200 OK (current endpoint details)
    PythonAPI-->>CLI: InferenceEndpoint object
    CLI-->>User: Detailed endpoint info (status: running, url: ...)

    User->>PythonAPI: endpoint.pause()
    PythonAPI->>HFBackend: POST /v2/endpoint/my-endpoint/pause
    HFBackend-->>PythonAPI: 200 OK
    PythonAPI-->>User: Endpoint status updated (paused)

    User->>PythonAPI: endpoint.wait(timeout=300)
    loop Check status
        PythonAPI->>HFBackend: GET /v2/endpoint/my-endpoint
        HFBackend-->>PythonAPI: 200 OK (status: initializing)
        PythonAPI->>PythonAPI: Sleep (fetch_every)
    end
    HFBackend-->>PythonAPI: 200 OK (status: running)
    PythonAPI-->>User: Endpoint is running
```
**Diagram: Inference Endpoint Management Data Flow**

---

# Page: File System Interface (HfFileSystem)

# File System Interface (HfFileSystem)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/hf_file_system.md](docs/source/en/guides/hf_file_system.md)
- [src/huggingface_hub/_bucket_live_follow.py](src/huggingface_hub/_bucket_live_follow.py)
- [src/huggingface_hub/hf_file_system.py](src/huggingface_hub/hf_file_system.py)
- [tests/test_bucket_live_follow.py](tests/test_bucket_live_follow.py)
- [tests/test_buckets_hf_file_system.py](tests/test_buckets_hf_file_system.py)
- [tests/test_hf_file_system.py](tests/test_hf_file_system.py)

</details>



## Purpose and Scope

The `HfFileSystem` class provides an `fsspec`-compatible file system interface for accessing Hugging Face Hub repositories and buckets. This allows you to interact with remote Hub content using familiar file system operations (open, read, write, list, etc.) and enables seamless integration with libraries that support `fsspec` backends (e.g., pandas, PyArrow).

> **Note**: While `HfFileSystem` provides convenience through `fsspec` compatibility, it introduces additional overhead. For better performance and reliability, use `HfApi` methods directly when possible. See [Core API Client (HfApi)](#2) for the primary programmatic interface.

For bucket operations specifically, see the bucket sync functionality which provides efficient bulk transfers.

**Sources**: [docs/source/en/guides/hf_file_system.md:9-12]()

## Architecture Overview

`HfFileSystem` extends `fsspec.AbstractFileSystem` and implements the file system abstraction layer for the Hugging Face Hub. The class manages three key concerns: path resolution, caching, and file I/O operations.

### Core Components

```mermaid
graph TB
    subgraph "HfFileSystem Class"
        HfFS["HfFileSystem<br/>(fsspec.AbstractFileSystem)"]
        Cached["_Cached<br/>(Metaclass)"]
        HfFS -.metaclass.-> Cached
    end
    
    subgraph "Path Resolution"
        ResolvedPath["HfFileSystemResolvedPath"]
        RepoPath["HfFileSystemResolvedRepositoryPath"]
        BucketPath["HfFileSystemResolvedBucketPath"]
        ResolvedPath --> RepoPath
        ResolvedPath --> BucketPath
    end
    
    subgraph "File Handles"
        FileHandle["HfFileSystemFile<br/>(buffered)"]
        StreamHandle["HfFileSystemStreamFile<br/>(streaming)"]
    end
    
    subgraph "Backend Services"
        API["HfApi"]
        Cache["dircache<br/>dict[str, list[dict]]"]
        ExistsCache["_repo_and_revision_exists_cache<br/>_bucket_exists_cache"]
    end
    
    HfFS --> API
    HfFS --> Cache
    HfFS --> ExistsCache
    HfFS --> ResolvedPath
    HfFS --> FileHandle
    HfFS --> StreamHandle
```

**Key Classes**:

| Class | Purpose | Location |
|-------|---------|----------|
| `HfFileSystem` | Main file system interface | [src/huggingface_hub/hf_file_system.py:147]() |
| `_Cached` | Metaclass for instance caching | [src/huggingface_hub/hf_file_system.py:91]() |
| `HfFileSystemResolvedRepositoryPath` | Resolved repository path | [src/huggingface_hub/hf_file_system.py:54]() |
| `HfFileSystemResolvedBucketPath` | Resolved bucket path | [src/huggingface_hub/hf_file_system.py:80]() |
| `HfFileSystemFile` | Buffered file handle | [src/huggingface_hub/hf_file_system.py:1068]() |
| `HfFileSystemStreamFile` | Streaming file handle | [src/huggingface_hub/hf_file_system.py:1173]() |

**Sources**: [src/huggingface_hub/hf_file_system.py:43-89](), [src/huggingface_hub/hf_file_system.py:147-243]()

## Path Resolution System

`HfFileSystem` supports multiple path formats for accessing repositories and buckets. The `resolve_path` method parses these paths into structured data objects. For details, see [HfFileSystem Internals](#4.1).

### Supported Path Formats

```mermaid
graph LR
    subgraph "Repository Paths"
        R1["repo_id<br/>(model)"]
        R2["datasets/repo_id"]
        R3["spaces/repo_id"]
        R4["repo_id@revision"]
        R5["hf://repo_id"]
    end
    
    subgraph "Bucket Paths"
        B1["buckets/namespace/bucket"]
        B2["hf://buckets/namespace/bucket"]
    end
    
    subgraph "Resolution"
        Resolve["resolve_path()"]
    end
    
    R1 --> Resolve
    R2 --> Resolve
    R3 --> Resolve
    R4 --> Resolve
    R5 --> Resolve
    B1 --> Resolve
    B2 --> Resolve
    
    Resolve --> RepoPath["HfFileSystemResolvedRepositoryPath<br/>repo_type, repo_id, revision, path_in_repo"]
    Resolve --> BucketPath["HfFileSystemResolvedBucketPath<br/>bucket_id, path"]
```

### Path Resolution Process

The resolution algorithm in `resolve_path` handles:

1.  **Protocol stripping**: Removes `hf://` prefix if present
2.  **Repository type detection**: Identifies models, datasets, or spaces based on prefix
3.  **Revision parsing**: Extracts revision from `@revision` syntax, including special refs like `refs/pr/1` and `refs/convert/parquet`
4.  **Namespace disambiguation**: Tries both with and without namespace for compatibility
5.  **Existence validation**: Checks repository/bucket existence and caches results

**Example Path Resolution**:

| Input Path | Resolved To |
|------------|-------------|
| `gpt2` | `model`, `gpt2`, `main`, `""` |
| `datasets/squad@dev` | `dataset`, `squad`, `dev`, `""` |
| `username/model@refs/pr/2` | `model`, `username/model`, `refs/pr/2`, `""` |
| `datasets/squad/data.json` | `dataset`, `squad`, `main`, `data.json` |
| `buckets/user/bucket/file.txt` | `user/bucket`, `file.txt` |

**Special Handling**: The regex `SPECIAL_REFS_REVISION_REGEX` at [src/huggingface_hub/hf_file_system.py:36]() handles revisions containing forward slashes:
- `refs/convert/parquet` - for parquet conversion refs
- `refs/pr/N` - for pull request refs

**Sources**: [src/huggingface_hub/hf_file_system.py:285-389](), [src/huggingface_hub/hf_file_system.py:36]()

### Unresolving Paths

The `unresolve()` method reconstructs user-facing paths from resolved components, preserving the original revision format (quoted or unquoted) using the `_raw_revision` field:

```mermaid
graph LR
    Resolved["HfFileSystemResolvedRepositoryPath<br/>repo_type='dataset'<br/>repo_id='squad'<br/>revision='refs/pr/1'<br/>path_in_repo='data.json'<br/>_raw_revision='refs/pr/1'"]
    
    Unresolve["unresolve()"]
    
    Unresolved["'datasets/squad@refs/pr/1/data.json'"]
    
    Resolved --> Unresolve --> Unresolved
```

**Sources**: [src/huggingface_hub/hf_file_system.py:50-77]()

## Instance Caching and Thread Safety

`HfFileSystem` uses a custom metaclass `_Cached` to implement instance caching, ensuring that multiple calls with the same parameters return the same instance. This improves performance and cache hit rates. For details, see [HfFileSystem Internals](#4.1).

### Caching Strategy

```mermaid
graph TB
    subgraph "Metaclass _Cached"
        TokenFunc["_tokenize()<br/>threading_ident, args, kwargs"]
        CacheDict["_cache: dict[token, instance]"]
        TokenFunc --> CacheDict
    end
    
    subgraph "Thread Handling"
        MainThread["Main Thread<br/>ident=1"]
        WorkerThread["Worker Thread<br/>ident=2"]
        SpawnedProcess["Spawned Process<br/>ident=1"]
    end
    
    subgraph "Instance State"
        Dircache["dircache"]
        ExistsCache["_repo_and_revision_exists_cache<br/>_bucket_exists_cache"]
    end
    
    MainThread -->|"creates"| Instance1["HfFileSystem instance<br/>token=abc123"]
    WorkerThread -->|"creates new, copies state from main"| Instance2["HfFileSystem instance<br/>token=def456"]
    SpawnedProcess -->|"creates new, copies state from main"| Instance3["HfFileSystem instance<br/>token=abc123"]
    
    Instance1 --> Dircache
    Instance2 --> Dircache
    Instance3 --> Dircache
```

**Key Features**:

1.  **Deterministic tokenization**: Cache keys based on endpoint and token, not process ID (unlike base fsspec implementation)
2.  **Thread-specific instances**: Each thread gets its own instance for thread safety, but shares state from main thread
3.  **State inheritance**: New instances copy `dircache` and existence caches from the main thread instance

**Token Generation** at [src/huggingface_hub/hf_file_system.py:244-254]():
```python
def _tokenize(cls, threading_ident: int, *args, **kwargs) -> str:
    kwargs["endpoint"] = kwargs.get("endpoint") or constants.ENDPOINT
    kwargs["token"] = kwargs.get("token")
    kwargs = {key: kwargs[key] for key in sorted(kwargs)}
    tokenize_args = (cls, threading_ident, args, kwargs)
    h = md5(str(tokenize_args).encode())
    return h.hexdigest()
```

**Sources**: [src/huggingface_hub/hf_file_system.py:91-145](), [src/huggingface_hub/hf_file_system.py:244-254]()

## File Operations

`HfFileSystem` supports reading, writing, and deleting files through both standard Python file operations and fsspec-specific methods. For details, see [HfFileSystem Internals](#4.1).

### Reading Files

Two file handle types are available depending on the `block_size` parameter:

```mermaid
graph TB
    Open["open(path, mode)"]
    
    Decision{block_size == 0?}
    
    StreamFile["HfFileSystemStreamFile<br/>_stream_iterator<br/>_stream_buffer<br/>response"]
    BufferedFile["HfFileSystemFile<br/>cache: bytes<br/>loc: int<br/>size: int"]
    
    HTTPGet["http_get()"]
    HTTPBackoff["http_stream_backoff()"]
    
    Open --> Decision
    Decision -->|Yes| StreamFile
    Decision -->|No| BufferedFile
    
    StreamFile --> HTTPBackoff
    BufferedFile --> HTTPGet
```

**Buffered Reading** (`HfFileSystemFile`):

-   Downloads entire file or requested range
-   Caches content in memory
-   Efficient for random access and repeated reads
-   Implementation at [src/huggingface_hub/hf_file_system.py:1068-1172]()

**Streaming Reading** (`HfFileSystemStreamFile`):

-   Uses HTTP range requests for efficient streaming
-   Maintains internal buffer for partial chunk consumption
-   Automatically retries on connection failure
-   Implementation at [src/huggingface_hub/hf_file_system.py:1173-1298]()

**Stream Buffer Management**:

The streaming implementation maintains a `_stream_buffer` (bytearray) to handle cases where chunks are larger than requested reads:

```mermaid
sequenceDiagram
    participant Client
    participant StreamFile
    participant Buffer as "_stream_buffer"
    participant Iterator as "_stream_iterator"
    
    Client->>StreamFile: read(6)
    StreamFile->>Buffer: check buffer (empty)
    StreamFile->>Iterator: next chunk
    Iterator-->>StreamFile: b"dummy binary data"
    StreamFile->>Buffer: extend("binary data")
    StreamFile-->>Client: b"dummy "
    
    Client->>StreamFile: read(6)
    StreamFile->>Buffer: check buffer ("binary data")
    StreamFile-->>Client: b"binary"
    Note over Buffer: " data" remains
```

**Sources**: [src/huggingface_hub/hf_file_system.py:424-441](), [src/huggingface_hub/hf_file_system.py:1068-1298]()

### Writing Files

Writing creates commits through the underlying `HfApi` instance:

```mermaid
graph TB
    Open["open(path, 'w')"]
    Write["write(data)"]
    Close["close()"]
    
    CommitOp["CommitOperationAdd"]
    CreateCommit["HfApi.create_commit()"]
    InvalidateCache["invalidate_cache()"]
    
    Open --> Write
    Write --> Close
    Close --> CommitOp
    CommitOp --> CreateCommit
    CreateCommit --> InvalidateCache
```

**Multi-chunk writes**: For large files, the implementation buffers data and creates a commit when the file is closed. Large files may be uploaded via LFS or Xet storage backend depending on Hub configuration.

**Sources**: [src/huggingface_hub/hf_file_system.py:1068-1172]()

### Deleting Files

Deletion operations support both single files (`rm_file`) and recursive directory deletion (`rm`):

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_rm(path)` | Delete single file | Single commit with `CommitOperationDelete` |
| `rm(path, recursive=True)` | Delete directory | Expands paths, creates batch commit |

For buckets, deletion uses `HfApi.batch_bucket_files()` with the `delete` parameter.

**Sources**: [src/huggingface_hub/hf_file_system.py:442-507]()

### Copying Files

The `cp_file` method handles both intra-repository and inter-repository copies:

```mermaid
graph TB
    CopyFile["cp_file(path1, path2)"]
    
    SameRepo{Same repo?}
    
    CommitCopy["create_commit()<br/>CommitOperationCopy"]
    DownloadUpload["open(path1, 'rb')<br/>upload_file(path2)"]
    
    CopyFile --> SameRepo
    SameRepo -->|Yes| CommitCopy
    SameRepo -->|No| DownloadUpload
```

**Intra-repository copy**: Uses `CommitOperationCopy` to copy files efficiently on the server side without downloading/uploading.

**Inter-repository copy**: Downloads content from source and uploads to destination.

**Sources**: [src/huggingface_hub/hf_file_system.py:822-881]()

## Directory Operations

`HfFileSystem` provides multiple methods for traversing and querying directory contents, each optimized for different use cases. For details, see [HfFileSystem Internals](#4.1).

### Listing Directory Contents

The `ls` method lists immediate children of a directory:

```mermaid
graph TB
    LS["ls(path, detail=True)"]
    
    CheckCache{In dircache?}
    
    ReturnCached["Return cached entries"]
    
    FetchTree["_ls_tree(path)"]
    
    RepoTree["HfApi.list_repo_tree()<br/>or<br/>list_bucket_tree()"]
    
    PopulateCache["Populate dircache"]
    
    LS --> CheckCache
    CheckCache -->|Yes| ReturnCached
    CheckCache -->|No| FetchTree
    FetchTree --> RepoTree
    RepoTree --> PopulateCache
    PopulateCache --> ReturnCached
```

**Directory Cache Structure**:

The `dircache` is a dictionary mapping directory paths to lists of file/folder info dictionaries:

```python
dircache = {
    "datasets/squad": [
        {"name": "datasets/squad/README.md", "type": "file", "size": 1234, ...},
        {"name": "datasets/squad/data", "type": "directory", "size": 0, ...}
    ],
    "datasets/squad/data": [
        {"name": "datasets/squad/data/train.json", "type": "file", ...}
    ]
}
```

**Sources**: [src/huggingface_hub/hf_file_system.py:508-547](), [src/huggingface_hub/hf_file_system.py:548-688]()

### Recursive Listing

The `_ls_tree` method with `recursive=True` implements breadth-first traversal with cache optimization and parallel listing for large repositories.

```mermaid
graph TB
    Start["_ls_tree(path, recursive=True)"]
    
    InCache{Path in dircache?}
    
    BFS["BFS through cached directories<br/>using deque"]
    
    Missing{Missing directories?}
    
    CommonPrefix["Find common prefix<br/>of missing paths"]
    
    FetchSubtree["Recursively fetch<br/>common_path subtree<br/>(potentially parallel)"]
    
    Combine["Combine cached + fetched<br/>results"]
    
    Start --> InCache
    InCache -->|Yes| BFS
    InCache -->|No| FetchSubtree
    BFS --> Missing
    Missing -->|Yes| CommonPrefix
    Missing -->|No| Combine
    CommonPrefix --> FetchSubtree
    FetchSubtree --> Combine
```

**Cache Miss Optimization**: When the cache is incomplete, the implementation finds the common prefix of missing directories and fetches that entire subtree in one API call, minimizing round trips.

**Parallel Listing**: For large repositories, `_ParallelRepoTreeListing` is used to list independent sub-directories concurrently, significantly speeding up operations like `find` and `glob`. This is controlled by the `max_workers` argument of `HfFileSystem`.

**Sources**: [src/huggingface_hub/hf_file_system.py:548-688](), [src/huggingface_hub/hf_file_system.py:139-171]()

### Finding and Globbing

| Method | Purpose | Pattern Support |
|--------|---------|-----------------|
| `find(path)` | Recursively list all files | None (lists everything) |
| `glob(path)` | Match files by pattern | Unix-style wildcards (`*`, `?`, `**`) |
| `walk(path)` | Yield (dirpath, dirnames, filenames) tuples | None |

**Glob Pattern Examples**:

```python
fs.glob("datasets/squad/*.json")        # All JSON files in root
fs.glob("datasets/squad/**/*.json")     # All JSON files recursively
fs.glob("datasets/squad/data/train.???") # 3-character extensions
```

**Sources**: [src/huggingface_hub/hf_file_system.py:729-760](), [src/huggingface_hub/hf_file_system.py:761-821]()

## Caching System

`HfFileSystem` maintains three levels of caching to minimize API calls. For details, see [HfFileSystem Internals](#4.1).

### Cache Hierarchy

```mermaid
graph TB
    subgraph "Instance Cache (Metaclass)"
        InstanceCache["_cache: dict[fs_token, HfFileSystem]"]
    end
    
    subgraph "Existence Caches"
        RepoCache["_repo_and_revision_exists_cache<br/>dict[(repo_type, repo_id, revision), (bool, Exception)]"]
        BucketCache["_bucket_exists_cache<br/>dict[bucket_id, (bool, Exception)]"]
    end
    
    subgraph "Directory Cache"
        Dircache["dircache<br/>dict[path, list[file_info]]"]
    end
    
    InstanceCache --> RepoCache
    InstanceCache --> BucketCache
    InstanceCache --> Dircache
```

### Cache Invalidation

The `invalidate_cache` method provides granular cache clearing:

```mermaid
graph TB
    Invalidate["invalidate_cache(path)"]
    
    PathProvided{path provided?}
    
    ClearAll["Clear all caches:<br/>dircache.clear()<br/>_repo_and_revision_exists_cache.clear()<br/>_bucket_exists_cache.clear()"]
    
    ClearPath["Clear path and all parents<br/>from dircache"]
    
    RepoRoot{Path is repo root?}
    
    ClearRepoCache["Clear repo existence cache"]
    
    Invalidate --> PathProvided
    PathProvided -->|No| ClearAll
    PathProvided -->|Yes| ClearPath
    ClearPath --> RepoRoot
    RepoRoot -->|Yes| ClearRepoCache
```

**Cache Invalidation Strategy**:

1.  **Partial invalidation**: When a path is provided, clears that path and all parent directories from `dircache`
2.  **Existence cache**: Only cleared when invalidating a repository root (empty `path_in_repo`)
3.  **Automatic invalidation**: Write operations automatically invalidate affected paths
4.  **Live-follow for buckets**: For buckets, `HfFileSystem` can automatically invalidate cache entries when changes occur on the Hub, if `live_follow=True` is enabled. This uses Server-Sent Events (SSE) to receive real-time updates. For details, see [Buckets and Object Storage](#4.2).

**Sources**: [src/huggingface_hub/hf_file_system.py:391-423](), [src/huggingface_hub/hf_file_system.py:232-242](), [docs/source/en/guides/hf_file_system.md:83-94]()

## File Metadata and Information

The `info` method retrieves detailed metadata about files and directories:

### Information Structure

```mermaid
graph LR
    Info["info(path, expand_info=True)"]
    
    subgraph "Repository Files"
        RepoFile["type: 'file'<br/>name: str<br/>size: int<br/>blob_id: str<br/>lfs: dict<br/>xet_hash: str<br/>last_commit: LastCommitInfo<br/>security: dict"]
    end
    
    subgraph "Repository Folders"
        RepoFolder["type: 'directory'<br/>name: str<br/>size: 0<br/>tree_id: str<br/>last_commit: LastCommitInfo"]
    end
    
    subgraph "Bucket Files"
        BucketFile["type: 'file'<br/>name: str<br/>size: int<br/>xet_hash: str<br/>mtime: datetime<br/>uploaded_at: datetime"]
    end
    
    Info --> RepoFile
    Info --> RepoFolder
    Info --> BucketFile
```

**Expanded vs Non-Expanded Info**:

-   **Non-expanded** (`expand_info=False`): Basic info from directory cache (size, type, name)
-   **Expanded** (`expand_info=True`): Includes last commit information via `HfApi.get_paths_info()` with `expand=True`

**Implementation Strategy**:

1.  Check if parent directory is in `dircache`
2.  If not cached or `expand_info=True` and not expanded, call `HfApi.get_paths_info()`
3.  Store expanded info in cache for future lookups

**Sources**: [src/huggingface_hub/hf_file_system.py:907-1016]()

## Integration with fsspec and Data Libraries

`HfFileSystem` registers with the `fsspec` protocol registry, enabling seamless integration with data processing libraries. For details, see [HfFileSystem Internals](#4.1).

### Registration and Usage

```mermaid
graph LR
    subgraph "fsspec Registry"
        Registry["fsspec.registry"]
        Protocol["protocol='hf'"]
    end
    
    subgraph "Data Libraries"
        Pandas["pandas.read_csv()"]
        PyArrow["pyarrow.parquet.read_table()"]
        Datasets["datasets.load_dataset()"]
    end
    
    subgraph "HfFileSystem"
        FS["HfFileSystem"]
        Open["open()"]
        GetFile["get_file()"]
    end
    
    Registry --> Protocol
    Protocol --> FS
    
    Pandas --> Registry
    PyArrow --> Registry
    Datasets --> Registry
    
    FS --> Open
    FS --> GetFile
```

**Usage Patterns**:

```python
# Direct instantiation
fs = HfFileSystem(token="hf_...")
with fs.open("datasets/squad/data/train.json") as f:
    data = json.load(f)

# Via fsspec registry
import pandas as pd
df = pd.read_csv(
    "hf://datasets/squad/data.csv",
    storage_options={"token": "hf_..."}
)

# Via fsspec.get_fs_token_paths
import fsspec
fs, _, paths = fsspec.get_fs_token_paths(
    "hf://datasets/squad/data.csv",
    storage_options={"token": "hf_..."}
)
```

**Registration**: The protocol is registered in test setup at [tests/test_hf_file_system.py:48-50]() but should be automatically available when the library is imported.

**Sources**: [tests/test_hf_file_system.py:48-50]()

## Performance Considerations

While `HfFileSystem` provides convenience, it has performance trade-offs compared to direct `HfApi` usage.

### Overhead Analysis

| Operation | HfFileSystem | HfApi | Overhead |
|-----------|--------------|-------|----------|
| List directory | `ls(path)` | `list_repo_tree()` | Path resolution + cache checks |
| Download file | `open(path)` | `hf_hub_download()` | fsspec layer + path resolution |
| Upload file | `open(path, 'w')` | `upload_file()` | fsspec layer + commit creation |
| Get file info | `info(path)` | `get_paths_info()` | Cache lookup + path resolution |
| Batch operations | Multiple calls | `create_commit()` | Multiple commits vs single |

### When to Use HfFileSystem

**Good Use Cases**:
-   Integration with libraries requiring fsspec (pandas, PyArrow, etc.)
-   Exploratory work with familiar file system metaphors
-   Prototyping and scripts where convenience matters more than performance

**Avoid For**:
-   High-performance production systems
-   Bulk operations (use `HfApi.create_commit()` for batching)
-   When you need fine-grained control over uploads (LFS, Xet configuration)

**Warning in Documentation**: The class docstring explicitly warns about this at [docs/source/en/guides/hf_file_system.md:9-12]():

> `HfFileSystem` provides fsspec compatibility, which is useful for libraries that require it (e.g., reading Hugging Face datasets and buckets directly with `pandas`). However, it introduces additional overhead due to this compatibility layer. For better performance and reliability, it's recommended to use `HfApi` methods when possible.

**Sources**: [docs/source/en/guides/hf_file_system.md:9-12]()

## Bucket Support

`HfFileSystem` supports both repository-backed and bucket-backed storage through a unified interface. For details, see [Buckets and Object Storage](#4.2).

### Path Formats and Resolution

```mermaid
graph TB
    subgraph "Bucket Paths"
        B1["buckets/namespace/bucket_name"]
        B2["hf://buckets/namespace/bucket_name"]
        B3["buckets/namespace/bucket_name/path/to/file"]
    end
    
    subgraph "Resolution"
        Parse["resolve_path()"]
        Split["_split_bucket_id_and_prefix()"]
    end
    
    subgraph "Result"
        Resolved["HfFileSystemResolvedBucketPath<br/>bucket_id='namespace/bucket_name'<br/>path='path/to/file'"]
    end
    
    B1 --> Parse
    B2 --> Parse
    B3 --> Parse
    
    Parse --> Split
    Split --> Resolved
```

### Bucket-Specific Operations

**Differences from Repository Operations**:

| Aspect | Repository | Bucket |
|--------|-----------|--------|
| Revisions | Supported (via `@revision`) | Not supported (always current) |
| Metadata | `last_commit`, `blob_id`, `lfs` | `mtime`, `uploaded_at`, `xet_hash` |
| List operation | `list_repo_tree()` | `list_bucket_tree()` |
| Delete operation | `delete_file()` + commit | `batch_bucket_files(delete=...)` |
| Copy operation | Not supported between bucket/repo | Only within repositories |

**Bucket File Info Structure** at [src/huggingface_hub/hf_file_system.py:109-116]():
```python
{
    "name": "buckets/user/bucket/file.txt",
    "size": 1234,
    "type": "file",
    "xet_hash": "...",
    "mtime": datetime(...),
    "uploaded_at": datetime(...)
}
```

**Sources**: [src/huggingface_hub/hf_file_system.py:324-330](), [src/huggingface_hub/hf_file_system.py:109-116]()

## Error Handling

`HfFileSystem` provides specific error handling for common failure scenarios:

### Error Flow

```mermaid
graph TB
    Operation["File system operation"]
    
    subgraph "Path Resolution Errors"
        RepoNotFound["RepositoryNotFoundError"]
        RevNotFound["RevisionNotFoundError"]
        BucketNotFound["BucketNotFoundError"]
    end
    
    subgraph "File Errors"
        FileNotFound["FileNotFoundError<br/>(from _raise_file_not_found)"]
        EntryNotFound["EntryNotFoundError<br/>(from HfApi)"]
    end
    
    subgraph "Operation Errors"
        NotImplemented["NotImplementedError<br/>(append mode, repo lists)"]
    end
    
    Operation --> RepoNotFound
    Operation --> RevNotFound
    Operation --> BucketNotFound
    Operation --> FileNotFound
    Operation --> EntryNotFound
    Operation --> NotImplemented
```

**Error Conversion**: The `_raise_file_not_found` helper at [src/huggingface_hub/hf_file_system.py:1301-1315]() converts various Hub-specific errors to standard `FileNotFoundError` for fsspec compatibility.

**Not Implemented Operations**:
-   Listing root or repository type levels (e.g., `ls("")` or `ls("datasets")`)
-   Append mode for files (`mode="a"`)
-   Remote-to-remote copy between repository and bucket

**Sources**: [src/huggingface_hub/hf_file_system.py:1301-1315](), [src/huggingface_hub/hf_file_system.py:256-284]()

## Advanced Features

### Revision-Specific Operations

Operations can target specific revisions using either path syntax or the `revision` parameter:

```python
# Via path syntax
fs.ls("datasets/squad@dev")
fs.open("datasets/squad@refs/pr/1/data.json")

# Via parameter
fs.ls("datasets/squad", revision="dev")
fs.open("datasets/squad/data.json", revision="refs/pr/1")
```

**Special Revisions**: The system handles revisions with forward slashes (PR refs, conversion refs) through the `SPECIAL_REFS_REVISION_REGEX` pattern at [src/huggingface_hub/hf_file_system.py:36]().

### URL Generation

The `url` method generates direct Hub URLs for files and directories:

```python
fs.url("datasets/squad/data.json")
# Returns: "https://huggingface.co/datasets/squad/resolve/main/data.json"

fs.url("datasets/squad/data")
# Returns: "https://huggingface.co/datasets/squad/tree/main/data"
```

**Sources**: [src/huggingface_hub/hf_file_system.py:1317-1336]()

### Temporary File Optimization

The `get_file` method provides an optimization for downloading to temporary files or paths:

```mermaid
graph TB
    GetFile["get_file(rpath, lpath)"]
    
    IsFile{lpath is file-like?}
    IsTemp{Is TemporaryFile?}
    HasKwargs{Custom kwargs?}
    
    HTTPGet["http_get()<br/>(optimized download)"]
    BaseImpl["fsspec base implementation"]
    
    GetFile --> IsFile
    IsFile -->|No| HasKwargs
    IsFile -->|Yes| IsTemp
    IsTemp -->|Yes| HTTPGet
    IsTemp -->|No| HasKwargs
    HasKwargs -->|No| HTTPGet
    HasKwargs -->|Yes| BaseImpl
```

The optimization uses `http_get` directly when possible, avoiding the fsspec layer overhead.

**Sources**: [src/huggingface_hub/hf_file_system.py:1338-1381]()

## Thread Safety and Pickling

### Thread Safety

`HfFileSystem` instances are thread-safe through the caching metaclass:

1.  Each thread gets its own instance (distinguished by `threading.get_ident()`)
2.  New thread instances inherit state from the main thread
3.  No shared mutable state between threads without proper synchronization

### Pickling Support

Instances can be pickled and unpickled, with automatic cache restoration:

```python
fs = HfFileSystem()
fs.ls("datasets/squad")  # Populate cache

pickled = pickle.dumps(fs)
HfFileSystem.clear_instance_cache()

fs_restored = pickle.loads(pickled)
# Cache is restored, can work offline
fs_restored.ls("datasets/squad")  # Uses cached data
```

**Implementation**: The `_get_instance_state()` and `_set_instance_state()` methods at [src/huggingface_hub/hf_file_system.py:1383-1411]() handle serialization of the cache state.

**Sources**: [src/huggingface_hub/hf_file_system.py:1383-1411](), [tests/test_hf_file_system.py:378-391]()

---

# Page: HfFileSystem Internals

# HfFileSystem Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/hf_file_system.md](docs/source/en/guides/hf_file_system.md)
- [docs/source/en/package_reference/hf_uris.md](docs/source/en/package_reference/hf_uris.md)
- [src/huggingface_hub/_bucket_live_follow.py](src/huggingface_hub/_bucket_live_follow.py)
- [src/huggingface_hub/hf_file_system.py](src/huggingface_hub/hf_file_system.py)
- [src/huggingface_hub/utils/_hf_uris.py](src/huggingface_hub/utils/_hf_uris.py)
- [tests/test_bucket_live_follow.py](tests/test_bucket_live_follow.py)
- [tests/test_buckets_hf_file_system.py](tests/test_buckets_hf_file_system.py)
- [tests/test_hf_file_system.py](tests/test_hf_file_system.py)
- [tests/test_utils_hf_uris.py](tests/test_utils_hf_uris.py)

</details>



This page details the internal workings of `HfFileSystem`, the `fsspec`-compatible filesystem interface for the Hugging Face Hub. It covers path resolution, directory caching, the `_Cached` metaclass, parallel repository tree listing, file handle implementations (`HfFileSystemFile` and `HfFileSystemStreamFile`), and its integration with data science libraries like `pandas` and `datasets`.

## Path Resolution

`HfFileSystem` translates user-provided paths into structured representations that can be used to interact with the Hugging Face Hub API. This involves parsing the `hf://` URI scheme, which can point to repositories (models, datasets, spaces, kernels) or buckets, and extracting relevant information like `repo_type`, `repo_id`, `revision`, and `path_in_repo`.

The core logic for parsing these URIs resides in `huggingface_hub.utils._hf_uris.parse_hf_uri` [src/huggingface_hub/utils/_hf_uris.py:155-155](). This function returns an `HfUri` object [src/huggingface_hub/utils/_hf_uris.py:78-99]() which encapsulates the parsed components.

`HfFileSystem` then uses these `HfUri` objects to create internal `HfFileSystemResolvedPath` [src/huggingface_hub/hf_file_system.py:44-52](), `HfFileSystemResolvedRepositoryPath` [src/huggingface_hub/hf_file_system.py:55-77](), or `HfFileSystemResolvedBucketPath` [src/huggingface_hub/hf_file_system.py:80-88]() data structures. These resolved paths are used throughout the filesystem operations to construct API requests.

The `HfFileSystemResolvedRepositoryPath` includes `repo_type`, `repo_id`, `revision`, and `path_in_repo`. The `_raw_revision` field [src/huggingface_hub/hf_file_system.py:66-67]() is used to reconstruct the original path, preserving any quoting. `HfFileSystemResolvedBucketPath` similarly stores the `bucket_id`.

### Path Resolution Flow

```mermaid
graph TD
    A[User Input Path] --> B{Is it a HF URI?};
    B -- Yes --> C[Parse with `parse_hf_uri`];
    B -- No --> D[Error: Invalid Path];
    C --> E{Is it a Bucket URI?};
    E -- Yes --> F[Create `HfFileSystemResolvedBucketPath`];
    E -- No --> G[Create `HfFileSystemResolvedRepositoryPath`];
    F --> H[Internal HfFileSystem Operations];
    G --> H;
    H --> I[Hub API Calls];
```
Sources:
- [src/huggingface_hub/hf_file_system.py:44-88]()
- [src/huggingface_hub/utils/_hf_uris.py:78-99]()
- [src/huggingface_hub/utils/_hf_uris.py:155-155]()

## Dircache

`HfFileSystem` employs a directory cache (`dircache`) to store information about files and directories on the Hugging Face Hub, reducing the number of API calls for repeated lookups. This cache stores metadata such as file size, type (file/directory), blob ID, LFS status, Xet hash, and last commit information.

The `_cache_info_from_path_info` function [src/huggingface_hub/hf_file_system.py:95-131]() is responsible for converting API response objects (like `RepoFile`, `RepoFolder`, `BucketFile`, `BucketFolder`) into the dictionary format used by the `dircache`.

When `HfFileSystem.ls()` [src/huggingface_hub/hf_file_system.py:600-600]() or `HfFileSystem.info()` [src/huggingface_hub/hf_file_system.py:560-560]() are called, the filesystem first checks its `dircache`. If the information is present and considered fresh, it's returned directly. Otherwise, an API call is made, and the results are populated into the cache.

The cache can be explicitly invalidated using `HfFileSystem.invalidate_cache()` [src/huggingface_hub/hf_file_system.py:1000-1000](). This is particularly useful for ensuring fresh listings, especially when external changes occur on the Hub. For buckets, `HfFileSystem` can automatically invalidate cache entries through a "live-follow" mechanism, which listens for real-time changes from the Hub's event stream [docs/source/en/guides/hf_file_system.md:85-94]().

### Dircache Data Flow

```mermaid
graph TD
    A[User calls HfFileSystem.ls/info] --> B{Path in dircache?};
    B -- Yes, and fresh --> C[Return cached info];
    B -- No, or stale --> D[Make API call (e.g., HfApi.list_repo_tree)];
    D --> E[Receive RepoFile/RepoFolder/BucketFile/BucketFolder];
    E --> F[_cache_info_from_path_info];
    F --> G[Store info in dircache];
    G --> C;
    H[Bucket Live-Follow Events] --> I[Invalidate relevant dircache entries];
```
Sources:
- [src/huggingface_hub/hf_file_system.py:95-131]()
- [src/huggingface_hub/hf_file_system.py:560-560]()
- [src/huggingface_hub/hf_file_system.py:600-600]()
- [src/huggingface_hub/hf_file_system.py:1000-1000]()
- [docs/source/en/guides/hf_file_system.md:85-94]()

## _Cached Metaclass

The `HfFileSystem` class inherits from `fsspec.AbstractFileSystem`, which uses a metaclass `fsspec.spec._Cached` [src/huggingface_hub/hf_file_system.py:90-91]() to manage instances. This metaclass ensures that for a given set of initialization parameters (like `endpoint`, `token`, `repo_type`, `repo_id`, `revision`), only a single instance of `HfFileSystem` is created and reused. This prevents redundant API client initialization and resource allocation.

The `_Cached` metaclass maintains a cache of `HfFileSystem` instances. When `HfFileSystem(...)` is called, it first checks if an existing instance with the same parameters already exists in its cache. If it does, that instance is returned. Otherwise, a new instance is created, stored in the cache, and then returned.

This behavior can be bypassed by setting `skip_instance_cache=True` during `HfFileSystem` initialization [tests/test_hf_file_system.py:50-50](), which is often used in testing scenarios to ensure isolated filesystem instances.

Sources:
- [src/huggingface_hub/hf_file_system.py:90-91]()
- [tests/test_hf_file_system.py:50-50]()

## Parallel Repo Tree Listing

Listing large repositories on the Hugging Face Hub can be slow due to the paginated nature of the `tree` API endpoint. The Hub's `tree` endpoint returns a maximum of 1000 entries per request (50 with `expand=True`), and pagination is cursor-based, meaning each page must be fetched sequentially. For a repository with 800,000 files, this could lead to 800 sequential requests, taking a significant amount of time.

To mitigate this, `HfFileSystem` implements a `_ParallelRepoTreeListing` [src/huggingface_hub/hf_file_system.py:139-171]() class that lists independent directories in parallel using a `ThreadPoolExecutor` [src/huggingface_hub/hf_file_system.py:167-167]().

The strategy is as follows:
1.  **Lazy Splitting**: A sub-tree is split into parallel tasks only when it becomes clear that sequential pagination would be inefficient. This happens after `_MIN_PAGES_BEFORE_SPLIT` [src/huggingface_hub/hf_file_system.py:136-136]() pages have been fetched without reaching the end of the sub-tree.
2.  **Cost-Benefit Analysis**: A sub-tree is split only if the sub-directories discovered so far contain enough entries to "pay" for the overhead of their own API requests.
3.  **Recursive Parallelization**: When a directory is split, it's listed one level deep, and each of its sub-directories is dispatched as a new task to the thread pool, applying the same logic recursively.
4.  **Small Sub-trees**: Sub-trees that fit within a single page are processed sequentially, avoiding unnecessary parallelization overhead.

This approach significantly speeds up operations like `find` and `glob` on large repositories by making concurrent requests for different parts of the repository tree. The number of concurrent workers can be controlled by the `max_workers` argument of `HfFileSystem` [docs/source/en/guides/hf_file_system.md:64-65]().

### Parallel Listing Mechanism

```mermaid
graph TD
    A[Start Listing `hf://repo/path`] --> B{Is path already in dircache?};
    B -- Yes --> C[Return cached entries];
    B -- No --> D[Initialize `_ParallelRepoTreeListing`];
    D --> E[Submit initial `_list_repo_tree_task` for `hf://repo/path` to ThreadPoolExecutor];
    E --> F{Task fetches page 1};
    F --> G{Is sub-tree complete?};
    G -- Yes --> H[Add entries to dircache, mark task complete];
    G -- No, and pages < `_MIN_PAGES_BEFORE_SPLIT` --> I[Fetch next page sequentially];
    G -- No, and pages >= `_MIN_PAGES_BEFORE_SPLIT` --> J{Is splitting worth it?};
    J -- Yes --> K[List current directory 1-level deep];
    K --> L[For each sub-directory, submit new `_list_repo_tree_task` to ThreadPoolExecutor];
    J -- No --> I;
    L --> E;
    H --> M[All tasks complete?];
    M -- No --> E;
    M -- Yes --> N[Return aggregated results];
```
Sources:
- [src/huggingface_hub/hf_file_system.py:139-171]()
- [src/huggingface_hub/hf_file_system.py:136-136]()
- [src/huggingface_hub/hf_file_system.py:167-167]()
- [docs/source/en/guides/hf_file_system.md:64-65]()

## File Handles (HfFileSystemFile/StreamFile)

`HfFileSystem` provides two primary file handle implementations for reading data: `HfFileSystemFile` and `HfFileSystemStreamFile`. These classes allow `fsspec` to interact with remote files on the Hugging Face Hub as if they were local files, supporting standard file-like object methods (`read`, `seek`, `tell`, `close`, etc.).

### `HfFileSystemFile`

This class [src/huggingface_hub/hf_file_system.py:1040-1040]() is used for buffered reading of remote files. It fetches the entire file content (or a large chunk) into an in-memory buffer, allowing efficient random access (`seek`) within the buffered data. It's typically used when `block_size` is set to a non-zero value, or when the file is opened in text mode (`"r"`).

Key aspects:
*   **Buffering**: It uses an internal buffer (`_buffer`) to store fetched data.
*   **Random Access**: Supports `seek` and `tell` operations by managing the buffer and potentially re-fetching data from the Hub if the seek position falls outside the current buffer.
*   **`_fetch_range`**: This internal method is responsible for making HTTP range requests to download specific parts of the file.

### `HfFileSystemStreamFile`

This class [src/huggingface_hub/hf_file_system.py:1160-1160]() is designed for streaming large files without loading the entire content into memory. It's used when `block_size` is set to 0, indicating a preference for streaming.

Key aspects:
*   **Streaming**: It reads data in chunks directly from the HTTP response stream.
*   **No Random Access**: `seek` operations are generally not supported or are very inefficient as they would require restarting the stream from the new position.
*   **Retry Mechanism**: Includes logic to retry streaming from the last read position if the connection is interrupted [tests/test_hf_file_system.py:120-127](). This is handled by re-establishing the HTTP connection and setting the `Range` header appropriately.
*   **Buffer Management**: It maintains a small internal buffer (`_stream_buffer`) to handle cases where `read()` requests are smaller than the incoming stream chunks [tests/test_hf_file_system.py:151-160]().

### File Handle Selection

When `HfFileSystem.open()` [src/huggingface_hub/hf_file_system.py:900-900]() is called, the choice between `HfFileSystemFile` and `HfFileSystemStreamFile` depends on the `block_size` parameter:
*   `block_size > 0` (default): `HfFileSystemFile` is used for buffered reading.
*   `block_size = 0`: `HfFileSystemStreamFile` is used for streaming.

```mermaid
graph TD
    A[User calls HfFileSystem.open(path, mode, block_size)] --> B{Is block_size == 0?};
    B -- Yes (streaming) --> C[Instantiate HfFileSystemStreamFile];
    B -- No (buffered) --> D[Instantiate HfFileSystemFile];
    C --> E[Read data in chunks from HTTP stream];
    D --> F[Fetch file content (or large chunk) into buffer];
    E --> G[Return data to user];
    F --> G;
    G --> H{User calls .read() again?};
    H -- Yes --> E;
    H -- Yes --> F;
    H -- No --> I[Close file handle];
```
Sources:
- [src/huggingface_hub/hf_file_system.py:900-900]()
- [src/huggingface_hub/hf_file_system.py:1040-1040]()
- [src/huggingface_hub/hf_file_system.py:1160-1160]()
- [tests/test_hf_file_system.py:120-127]()
- [tests/test_hf_file_system.py:151-160]()

## Integration with Pandas/Datasets

`HfFileSystem`'s `fsspec` compatibility is crucial for seamless integration with data science libraries like `pandas` and `datasets`. These libraries often rely on `fsspec` to handle various file systems, allowing them to read and write data from remote sources using a unified API.

When a `pandas` function like `pd.read_csv()` [docs/source/en/guides/hf_file_system.md:135-136]() is called with a `hf://` URI, `fsspec` automatically detects the `hf` protocol and delegates the file operations to `HfFileSystem`. This means `pandas` can directly read CSV, Parquet, or other data files stored on the Hugging Face Hub without explicit download steps.

Similarly, the `datasets` library, which also leverages `fsspec`, can directly load datasets from the Hub using `hf://` URIs. This simplifies data loading workflows, as users can specify the Hub path directly.

The `HfFileSystem` handles the underlying HTTP requests, authentication, and data streaming/buffering, presenting a standard file-like object to `pandas` or `datasets`.

### Pandas/Datasets Integration Flow

```mermaid
graph TD
    A[User calls pd.read_csv("hf://...")] --> B[Pandas delegates to fsspec];
    B --> C{fsspec detects "hf" protocol};
    C -- Yes --> D[fsspec instantiates HfFileSystem];
    D --> E[HfFileSystem.open("hf://...")];
    E --> F[Returns HfFileSystemFile/StreamFile object];
    F --> G[Pandas reads data from file-like object];
    G --> H[Data loaded into Pandas DataFrame];
```
Sources:
- [docs/source/en/guides/hf_file_system.md:135-136]()

---

# Page: Buckets and Object Storage

# Buckets and Object Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/buckets.md](docs/source/en/guides/buckets.md)
- [docs/source/en/guides/hf_file_system.md](docs/source/en/guides/hf_file_system.md)
- [src/huggingface_hub/_bucket_live_follow.py](src/huggingface_hub/_bucket_live_follow.py)
- [src/huggingface_hub/_buckets.py](src/huggingface_hub/_buckets.py)
- [src/huggingface_hub/cli/_cp.py](src/huggingface_hub/cli/_cp.py)
- [src/huggingface_hub/cli/buckets.py](src/huggingface_hub/cli/buckets.py)
- [src/huggingface_hub/hf_file_system.py](src/huggingface_hub/hf_file_system.py)
- [tests/test_bucket_live_follow.py](tests/test_bucket_live_follow.py)
- [tests/test_buckets.py](tests/test_buckets.py)
- [tests/test_buckets_cli.py](tests/test_buckets_cli.py)
- [tests/test_buckets_hf_file_system.py](tests/test_buckets_hf_file_system.py)
- [tests/test_copy_files.py](tests/test_copy_files.py)
- [tests/test_hf_file_system.py](tests/test_hf_file_system.py)
- [tests/test_xet_upload.py](tests/test_xet_upload.py)

</details>



This page details the Hugging Face Hub's bucket feature, which provides S3-like object storage backed by Xet. It covers the Python API in `_buckets.py`, the `hf buckets` and `hf cp` CLI commands, synchronization mechanisms, and the live-follow SSE cache invalidation.

## Hub Buckets Overview

Hugging Face Hub buckets offer S3-like object storage, leveraging the Xet storage backend. Unlike traditional Git-based repositories on the Hub, buckets are designed for mutable, large-scale files where version control is not the primary concern. They are ideal for storing training checkpoints, logs, intermediate artifacts, and other large collections of files that benefit from content-addressable deduplication.

Buckets can be interacted with programmatically via the `HfApi` class or through the `hf` command-line interface.

Sources: [docs/source/en/guides/buckets.md:5-7]()

### Bucket Data Structures

The `huggingface_hub` library defines several data structures to represent bucket-related information:

*   `BucketInfo`: Provides metadata about a bucket, including its ID, privacy status, creation date, total size, and file count [src/huggingface_hub/_buckets.py:64-95]().
*   `BucketUrl`: Represents a bucket's URL on the Hub, parsing it into endpoint, namespace, bucket ID, and `HfUri` components [src/huggingface_hub/_buckets.py:156-194]().
*   `BucketFile`: Contains information about a specific file within a bucket, such as its type, path, size, Xet hash, modification time (`mtime`), and upload time (`uploaded_at`) [src/huggingface_hub/_buckets.py:197-218]().
*   `BucketFolder`: Similar to `BucketFile` but for directories within a bucket [src/huggingface_hub/hf_file_system.py:129-131]().
*   `BucketFileMetadata`: Stores the size and Xet file data (hash and refresh route) for a bucket file [src/huggingface_hub/_buckets.py:140-154]().

Sources: [src/huggingface_hub/_buckets.py:64-218](), [src/huggingface_hub/hf_file_system.py:129-131]()

## `_buckets.py` API

The `_buckets.py` module provides the core Python API for interacting with Hub buckets.

### Creating and Managing Buckets

*   `create_bucket(bucket_id: str, private: bool = False, region: REPO_REGIONS | None = None, exist_ok: bool = False)`: Creates a new bucket. The `bucket_id` can be a simple name (which will be prefixed with the current user's namespace) or a full `namespace/bucket_name`. It supports setting privacy, region, and an `exist_ok` flag to prevent errors if the bucket already exists [src/huggingface_hub/hf_api.py:3000-3029]().
*   `bucket_info(bucket_id: str)`: Retrieves detailed metadata about a specific bucket [src/huggingface_hub/hf_api.py:3032-3049]().
*   `list_buckets(namespace: str | None = None, search: str | None = None)`: Lists buckets belonging to a specified namespace (or the current user's if none is provided). Supports filtering by name using the `search` parameter [src/huggingface_hub/hf_api.py:3052-3079]().
*   `update_bucket_settings(bucket_id: str, private: bool | None = None)`: Modifies the settings of an existing bucket, primarily its visibility (private/public) [src/huggingface_hub/hf_api.py:3082-3099]().
*   `delete_bucket(bucket_id: str, missing_ok: bool = False)`: Deletes a bucket. The `missing_ok` flag prevents errors if the bucket does not exist [src/huggingface_hub/hf_api.py:3102-3119]().

Sources: [src/huggingface_hub/hf_api.py:3000-3119]()

### File Operations within Buckets

*   `batch_bucket_files(bucket_id: str, add: list[tuple[bytes | Path | str, str]] | None = None, delete: list[str] | None = None, copy: list[tuple[str, str, str, str]] | None = None, commit_message: str | None = None)`: Performs multiple file operations (add, delete, copy) within a single atomic commit to a bucket. This is the primary method for modifying bucket contents [src/huggingface_hub/hf_api.py:3122-3200]().
    *   `add`: A list of `(content, path_in_bucket)` tuples to add or update files. `content` can be bytes, a file path, or a file-like object.
    *   `delete`: A list of `path_in_bucket` strings to delete.
    *   `copy`: A list of `(source_repo_type, source_repo_id, source_path_in_repo, destination_path_in_bucket)` tuples to copy files from other repositories or buckets.
*   `list_bucket_tree(bucket_id: str, path_in_bucket: str = "", recursive: bool = False)`: Lists files and folders within a bucket, similar to `ls`. It can list recursively [src/huggingface_hub/hf_api.py:3203-3229]().
*   `get_bucket_file_metadata(bucket_id: str, path_in_bucket: str)`: Retrieves metadata for a specific file in a bucket [src/huggingface_hub/hf_api.py:3232-3249]().
*   `hf_hub_download(repo_id: str, filename: str, repo_type: str | None = None, ..., force_download: bool = False, local_dir: str | Path | None = None, local_dir_use_symlinks: bool | Literal["auto"] = "auto", ..., resume_download: bool = False, ..., etag_timeout: float = 10, ..., xet_enabled: bool = True)`: While not exclusively for buckets, this function can download files from buckets by specifying `repo_type="bucket"` [src/huggingface_hub/file_download.py:1000-1200]().

Sources: [src/huggingface_hub/hf_api.py:3122-3249](), [src/huggingface_hub/file_download.py:1000-1200]()

## `hf buckets` CLI

The `huggingface_hub` library provides a command-line interface (`hf`) for interacting with buckets. All bucket-related commands are nested under `hf buckets`.

### CLI Commands

*   `hf buckets create <bucket_id> [--private] [--region <region>] [--exist-ok]`: Creates a new bucket.
    *   `--private`: Makes the bucket private.
    *   `--region`: Specifies the cloud region (e.g., `us`, `eu`).
    *   `--exist-ok`: Prevents error if the bucket already exists [src/huggingface_hub/cli/buckets.py:60-88]().
*   `hf buckets list [namespace_or_bucket_id] [-h|--human-readable] [--tree] [-R|--recursive] [--search <pattern>]`: Lists buckets or files within a bucket.
    *   If `namespace_or_bucket_id` is a namespace, it lists buckets.
    *   If `namespace_or_bucket_id` is a bucket ID, it lists files.
    *   `-h`: Displays sizes in human-readable format.
    *   `--tree`: Displays files in a tree-like structure (for files only).
    *   `-R`: Lists files recursively (for files only).
    *   `--search`: Filters results by name [src/huggingface_hub/cli/buckets.py:136-168]().
*   `hf buckets info <bucket_id>`: Displays detailed information about a bucket [src/huggingface_hub/cli/buckets.py:240-250]().
*   `hf buckets settings <bucket_id> [--private|--public]`: Changes the visibility of a bucket [src/huggingface_hub/cli/buckets.py:269-284]().
*   `hf buckets delete <bucket_id> [--yes] [--missing-ok]`: Deletes a bucket.
    *   `--yes`: Skips confirmation prompt.
    *   `--missing-ok`: Prevents error if the bucket does not exist [src/huggingface_hub/cli/buckets.py:299-313]().
*   `hf buckets rm <bucket_id>/<path_in_bucket> [...] [--yes] [--missing-ok]`: Deletes one or more files from a bucket [src/huggingface_hub/cli/buckets.py:328-342]().
*   `hf buckets sync <source> <destination> [--delete] [--include <pattern>] [--exclude <pattern>]`: Synchronizes files between local and remote paths, or between two remote paths.
    *   `--delete`: Deletes files in the destination that are not present in the source.
    *   `--include`, `--exclude`: Filters files to include or exclude based on patterns [src/huggingface_hub/cli/buckets.py:400-420]().

Sources: [src/huggingface_hub/cli/buckets.py:60-420]()

### `hf cp` CLI

The `hf cp` command provides a unified way to copy files between local paths, Hub repositories, and Hub buckets.

```mermaid
graph TD
    A[Local File System] -->|hf cp| B(Hub Repository)
    A -->|hf cp| C(Hub Bucket)
    B -->|hf cp| A
    B -->|hf cp| C
    C -->|hf cp| A
    C -->|hf cp| B
```
**Diagram: `hf cp` Command Copy Paths**

The `hf cp` command is implemented in `src/huggingface_hub/cli/_cp.py` and leverages `HfApi.copy_files` for remote-to-remote copies and `HfApi.upload_file`/`HfApi.download_file` for local-to-remote and remote-to-local copies.

Sources: [src/huggingface_hub/cli/_cp.py]()

## `HfFileSystem` Integration

The `HfFileSystem` class provides an `fsspec`-compatible interface to the Hugging Face Hub, including support for buckets. This allows libraries that integrate with `fsspec` (like Pandas or Arrow) to directly interact with Hub buckets.

### Bucket Path Resolution

`HfFileSystem` resolves paths to buckets using `HfFileSystemResolvedBucketPath` [src/huggingface_hub/hf_file_system.py:80-89](). A bucket path typically follows the format `hf://buckets/<bucket_id>/<path/in/bucket>` [docs/source/en/guides/hf_file_system.md:124-126]().

### Live-Follow SSE Cache Invalidation

For buckets, `HfFileSystem` offers a "live-follow" feature to keep local listings fresh. When `live_follow=True` is enabled during `HfFileSystem` initialization, the system subscribes to Server-Sent Events (SSE) from the Hub for changes in the bucket [docs/source/en/guides/hf_file_system.md:83-86]().

```mermaid
graph TD
    A[HfFileSystem Instance] -- "1. Initialize with live_follow=True" --> B{BucketFollower}
    B -- "2. Subscribes to SSE for bucket changes" --> C[Hugging Face Hub (SSE Endpoint)]
    C -- "3. Streams BucketFileChange events" --> B
    B -- "4. Invalidates HfFileSystem.dircache" --> D[HfFileSystem.dircache]
    E[User calls hffs.ls()] -- "5. Reads from cache" --> D
    F[Remote change (e.g., hf buckets upload)] --> C
    D -- "6. Cache invalidated, next hffs.ls() fetches fresh data" --> C
```
**Diagram: Live-Follow SSE Cache Invalidation**

1.  When an `HfFileSystem` instance is created with `live_follow=True` and a bucket is listed (e.g., `hffs.ls("buckets/user/my-bucket")`), a `BucketFollower` is started for that bucket [src/huggingface_hub/hf_file_system.py:1120-1123]().
2.  The `BucketFollower` establishes a long-lived HTTP connection to the Hub's SSE endpoint for the specific bucket [src/huggingface_hub/_bucket_live_follow.py:200-202]().
3.  The Hub streams `BucketFileChange` events (add, delete, update) as they occur in the bucket [src/huggingface_hub/_bucket_live_follow.py:52-62]().
4.  Upon receiving a `BucketFileChange` event, the `BucketFollower` invalidates the relevant entries in the `HfFileSystem.dircache` [src/huggingface_hub/_bucket_live_follow.py:260-262]().
5.  Subsequent `ls`, `info`, `exists`, or `glob` calls on the affected paths will then fetch fresh information from the Hub, ensuring the local view is up-to-date [docs/source/en/guides/hf_file_system.md:103-105]().

This mechanism ensures that changes made by other processes or users are reflected in the `HfFileSystem` without manual cache invalidation. It's important to note that this feature is specific to buckets and does not apply to Git-based repositories (models, datasets, spaces) [docs/source/en/guides/hf_file_system.md:100-102]().

The `BUCKET_FOLLOWERS` global dictionary manages active `BucketFollower` instances, ensuring that only one follower thread is active per bucket/endpoint/token combination, and that multiple `HfFileSystem` instances can subscribe to the same follower [src/huggingface_hub/_bucket_live_follow.py:30-31]().

Sources: [src/huggingface_hub/hf_file_system.py:80-89](), [docs/source/en/guides/hf_file_system.md:83-105](), [src/huggingface_hub/_bucket_live_follow.py:30-31, 52-62, 200-202, 260-262]()

## Synchronization (`hf buckets sync`)

The `hf buckets sync` command provides a powerful way to synchronize files between a local directory and a remote bucket, or between two remote bucket paths. It intelligently determines which files need to be added, deleted, or updated based on their content and modification times.

```mermaid
graph TD
    subgraph "Source"
        A[Local Folder]
        B[Remote Bucket Path]
    end

    subgraph "Destination"
        C[Local Folder]
        D[Remote Bucket Path]
    end

    A -- "hf buckets sync" --> D
    B -- "hf buckets sync" --> C
    B -- "hf buckets sync" --> D
```
**Diagram: `hf buckets sync` Operations**

The synchronization logic is handled by the `SyncPlan` and `_execute_plan` functions in `src/huggingface_hub/_buckets.py`.

1.  **Scanning**: The source and destination paths are scanned to build a list of files and their metadata (size, Xet hash, modification time).
2.  **Comparison**: Files are compared based on their paths, sizes, and Xet hashes.
    *   If a file exists in the source but not the destination, it's marked for addition.
    *   If a file exists in the destination but not the source (and `--delete` is specified), it's marked for deletion.
    *   If a file exists in both but has different content (different Xet hash or size), it's marked for update.
    *   Modification times (`mtime`) are also considered to avoid unnecessary uploads if the local file is older than the remote one [src/huggingface_hub/_buckets.py:700-705]().
3.  **Plan Generation**: A `SyncPlan` is generated, containing lists of `SyncOperation` objects (add, delete, copy) [src/huggingface_hub/_buckets.py:710-712]().
4.  **Execution**: The `_execute_plan` function then uses `HfApi.batch_bucket_files` to perform the planned operations in an atomic manner [src/huggingface_hub/_buckets.py:1180-1182]().

Sources: [src/huggingface_hub/_buckets.py:700-712, 1180-1182]()

---

# Page: ML Framework Integration

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/de/guides/integrations.md](docs/source/de/guides/integrations.md)
- [docs/source/en/guides/integrations.md](docs/source/en/guides/integrations.md)
- [docs/source/en/guides/overview.md](docs/source/en/guides/overview.md)
- [docs/source/en/index.md](docs/source/en/index.md)

</details>



This page provides an overview of how Machine Learning (ML) frameworks integrate with the Hugging Face Hub using the `huggingface_hub` library. It covers the design patterns employed, such as helper functions and mixins, and the underlying philosophy guiding these integrations.

The `huggingface_hub` library plays a key role in enabling any Python script to easily push and load files to and from the Hub [docs/source/en/guides/integrations.md:9-10](). This integration primarily focuses on two main aspects:
1.  **Push to Hub**: Implementing methods to upload model weights, configurations, model cards, and other relevant data to the Hub. This is often exposed as a `push_to_hub()` method [docs/source/en/guides/integrations.md:11-15]().
2.  **Download from Hub**: Implementing methods to download model configurations and weights from the Hub to load a model. This is typically exposed as `from_pretrained()` or `load_from_hub()` [docs/source/en/guides/integrations.md:16-17]().

For details on how to integrate a library, see the guide [docs/source/en/guides/integrations.md:113-114]().

## Overview

The ML framework integration system provides a standardized way for different ML frameworks to interact with the Hugging Face Hub. It supports PyTorch, TensorFlow/Keras, and FastAI, with extensible patterns for additional frameworks.

```mermaid
graph TB
    subgraph "User Models"
        PyTorchModel["PyTorch Model Class"]
        KerasModel["Keras Model Class"] 
        FastAIModel["FastAI Learner"]
    end
    
    subgraph "Hub Mixins"
        ModelHubMixin["ModelHubMixin<br/>(Base Class)"]
        PyTorchModelHubMixin["PyTorchModelHubMixin"]
        KerasModelHubMixin["KerasModelHubMixin"]
    end
    
    subgraph "Framework Utils"
        FastAIUtils["fastai_utils<br/>push_to_hub_fastai<br/>from_pretrained_fastai"]
    end
    
    subgraph "Core Hub API"
        HfApi["HfApi"]
        FileDownload["hf_hub_download"]
        SnapshotDownload["snapshot_download"]
    end
    
    PyTorchModel --> PyTorchModelHubMixin
    KerasModel --> KerasModelHubMixin
    FastAIModel --> FastAIUtils
    
    PyTorchModelHubMixin --> ModelHubMixin
    KerasModelHubMixin --> ModelHubMixin
    
    ModelHubMixin --> HfApi
    ModelHubMixin --> FileDownload
    KerasModelHubMixin --> SnapshotDownload
    FastAIUtils --> HfApi
    FastAIUtils --> SnapshotDownload
```

Sources: [docs/source/en/guides/integrations.md:34-35](), [docs/source/en/guides/integrations.md:63-64]()

## Design Patterns for Integration

There are two primary approaches to integrating an ML library with the Hub:

### 1. Flexible Approach: Helper Functions

This approach involves implementing `push_to_hub` and `from_pretrained` methods directly as standalone helper functions. This offers full flexibility in handling file uploads/downloads and framework-specific inputs [docs/source/en/guides/integrations.md:30-32](). An example of this is the FastAI integration [docs/source/en/guides/integrations.md:34-35]().

While flexible, this method can lead to maintenance challenges, as developers need to manually implement and update support for various parameters (e.g., `token`, `revision`, `cache_dir` for downloads; `commit_message`, `private`, `create_pr` for uploads) [docs/source/en/guides/integrations.md:93-114]().

```mermaid
graph TD
    A[ML Framework Library] --> B{Helper Functions}
    B --> C[push_to_hub_framework()]
    B --> D[from_pretrained_framework()]
    C --> E[HfApi.create_repo()]
    C --> F[HfApi.upload_folder()]
    D --> G[hf_hub_download()]
    E & F & G --> H[Hugging Face Hub]

    subgraph "Helper Function Workflow"
        C -- "Saves to temp dir" --> I[Temporary Directory]
        I -- "Uploads files" --> F
        D -- "Downloads files" --> J[Local Cache]
        J -- "Loads model" --> A
    end
```
Sources: [docs/source/en/guides/integrations.md:30-32](), [docs/source/en/guides/integrations.md:63-64](), [docs/source/en/guides/integrations.md:46-54]()

### 2. Class Inheritance: Mixins

This approach leverages Python's class inheritance by extending an existing model class with a `Mixin`. The `huggingface_hub` library provides `ModelHubMixin` for this purpose [docs/source/en/guides/integrations.md:123-127](). This pattern centralizes common Hub functionalities, reducing boilerplate and improving maintainability.

The `ModelHubMixin` defines public methods like `push_to_hub`, `save_pretrained`, and `from_pretrained`, and requires the user to implement private methods such as `_save_pretrained` and `_from_pretrained` for framework-specific logic [docs/source/en/guides/integrations.md:129-135]().

For a detailed exploration of this pattern, see [ModelHubMixin Pattern](#5.1).

```mermaid
classDiagram
    class MyModelClass {
        +model_specific_methods()
    }
    class ModelHubMixin {
        +push_to_hub()
        +save_pretrained()
        +from_pretrained()
        #_save_pretrained()*
        #_from_pretrained()*
    }
    class MyIntegratedModel {
        +model_specific_methods()
        +push_to_hub()
        +save_pretrained()
        +from_pretrained()
        #_save_pretrained()
        #_from_pretrained()
    }

    MyModelClass <|-- MyIntegratedModel
    ModelHubMixin <|-- MyIntegratedModel
```
Sources: [docs/source/en/guides/integrations.md:123-127](), [docs/source/en/guides/integrations.md:129-135]()

## Integration Philosophy

The `huggingface_hub` library aims to provide a robust and flexible integration layer for ML frameworks. The core philosophy revolves around:
*   **Consistency**: Offering a unified API (`push_to_hub`, `from_pretrained`) across different frameworks where possible.
*   **Flexibility**: Allowing framework developers to choose between helper functions for maximum control or mixins for streamlined integration.
*   **Maintainability**: Centralizing common Hub-related logic within `huggingface_hub` to reduce the burden on individual framework integrations.
*   **Extensibility**: Providing clear patterns for adding support for new ML frameworks.

## Child Pages

This page provides a high-level overview. For more in-depth information on specific aspects of ML framework integration, refer to the following child pages:

*   [ModelHubMixin Pattern](#5.1) — Deep dive into `ModelHubMixin`: inheritance, `_save_pretrained`/`_from_pretrained`, config handling, coders, and model card generation.
*   [Framework-Specific Implementations](#5.2) — `PyTorchModelHubMixin`, fastai utilities, Keras, kernels support, and guidance for building custom integrations.
*   [Tensor Serialization](#5.3) — `serialization/` module: `split_state_dict_into_shards`, torch helpers, safetensors metadata handling and shard naming conventions.

---

# Page: ModelHubMixin Pattern

# ModelHubMixin Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/hub_mixin.py](src/huggingface_hub/hub_mixin.py)
- [tests/test_hub_mixin.py](tests/test_hub_mixin.py)
- [tests/test_hub_mixin_pytorch.py](tests/test_hub_mixin_pytorch.py)

</details>





## Overview

`ModelHubMixin` is a base class at [src/huggingface_hub/hub_mixin.py:76-184]() that enables any ML framework to integrate with the Hugging Face Hub through multiple inheritance. Classes inheriting from `ModelHubMixin` gain three public methods (`save_pretrained`, `from_pretrained`, `push_to_hub`) and must implement two private methods (`_save_pretrained`, `_from_pretrained`).

**Pattern**: Library maintainers implement framework-specific serialization in `_save_pretrained()` and `_from_pretrained()`. The mixin handles Hub API interactions, repository creation, configuration extraction from `__init__` parameters, and automatic model card generation.

**Key class attributes managed by the mixin**:
- `_hub_mixin_config`: Auto-extracted configuration from initialization parameters
- `_hub_mixin_info`: Model card metadata including `library_name`, `tags`, `license`, etc.
- `_hub_mixin_coders`: Custom encoders/decoders for non-JSON-serializable types

**Related pages**: See page 5.2 for framework-specific implementations (`PyTorchModelHubMixin`, `KerasModelHubMixin`) and page 2 for direct `HfApi` usage without mixins.

Sources: [src/huggingface_hub/hub_mixin.py:76-195](), [docs/source/en/guides/integrations.md:117-145]()

### Class Structure and Inheritance

**Inheritance Chain with Actual Code Entities**

```mermaid
graph TB
    subgraph "User Code"
        UserModel["class MyModel(nn.Module,<br/>PyTorchModelHubMixin,<br/>library_name='my-lib',<br/>tags=['cv'])"]
    end
    
    subgraph "Framework Implementations"
        PTMixin["PyTorchModelHubMixin<br/>[hub_mixin.py:701-824]"]
        PTSave["_save_pretrained(save_directory)<br/>→ save_model_as_safetensor()"]
        PTLoad["_from_pretrained(**kwargs)<br/>→ hf_hub_download()<br/>→ _load_as_safetensor()"]
    end
    
    subgraph "Base Mixin [hub_mixin.py:76-699]"
        BaseMixin["ModelHubMixin"]
        
        subgraph "Class Attributes"
            Config["_hub_mixin_config: dict"]
            Info["_hub_mixin_info: MixinInfo"]
            InitParams["_hub_mixin_init_parameters"]
            Coders["_hub_mixin_coders"]
        end
        
        subgraph "Public Methods"
            SavePub["save_pretrained(save_directory,<br/>config=None, push_to_hub=False)<br/>[383-449]"]
            FromPub["from_pretrained(model_id,<br/>revision=None, token=None, **kwargs)<br/>[462-585]"]
            PushHub["push_to_hub(repo_id, token=None,<br/>commit_message=..., **kwargs)<br/>[619-688]"]
            GenCard["generate_model_card(**kwargs)<br/>[689-699]"]
        end
        
        subgraph "Abstract Private Methods"
            SavePriv["_save_pretrained(save_directory)<br/>[449-458] - MUST OVERRIDE"]
            FromPriv["_from_pretrained(model_id, revision,<br/>cache_dir, force_download, token, **kwargs)<br/>[577-616] - MUST OVERRIDE"]
        end
    end
    
    UserModel -->|"multiple inheritance"| PTMixin
    PTMixin -->|"extends"| BaseMixin
    
    BaseMixin --> Config
    BaseMixin --> Info
    BaseMixin --> InitParams
    BaseMixin --> Coders
    
    BaseMixin --> SavePub
    BaseMixin --> FromPub
    BaseMixin --> PushHub
    BaseMixin --> GenCard
    
    BaseMixin --> SavePriv
    BaseMixin --> FromPriv
    
    PTMixin --> PTSave
    PTMixin --> PTLoad
    PTSave -.->|"implements"| SavePriv
    PTLoad -.->|"implements"| FromPriv
    
    SavePub -->|"calls"| SavePriv
    FromPub -->|"calls"| FromPriv
    PushHub -->|"uses"| SavePub
```

Sources: [src/huggingface_hub/hub_mixin.py:76-699](), [src/huggingface_hub/hub_mixin.py:701-824]()

### Method Execution Flow

**Actual Method Call Sequence with File Locations**

```mermaid
sequenceDiagram
    participant User
    participant save_pretrained[383-449]
    participant _save_pretrained[449-458]
    participant push_to_hub[619-688]
    participant HfApi
    participant from_pretrained[462-585]
    participant _from_pretrained[577-616]
    participant hf_hub_download
    
    Note over User,_from_pretrained: SAVE FLOW
    User->>save_pretrained[383-449]: model.save_pretrained(save_directory,<br/>config=None, push_to_hub=False)
    save_pretrained[383-449]->>save_pretrained[383-449]: Path(save_directory).mkdir()
    save_pretrained[383-449]->>save_pretrained[383-449]: config_path.unlink(missing_ok=True)<br/>[line 418]
    save_pretrained[383-449]->>_save_pretrained[449-458]: self._save_pretrained(save_directory)
    _save_pretrained[449-458]-->>save_pretrained[383-449]: Framework files saved
    save_pretrained[383-449]->>save_pretrained[383-449]: if not config_path.exists():<br/>  write config.json [424-431]
    save_pretrained[383-449]->>save_pretrained[383-449]: if not model_card_path.exists():<br/>  generate_model_card().save() [434-437]
    save_pretrained[383-449]-->>User: Optional[str] (commit URL if push_to_hub)
    
    Note over User,_from_pretrained: PUSH FLOW
    User->>push_to_hub[619-688]: model.push_to_hub(repo_id, token=None,<br/>commit_message=..., private=None)
    push_to_hub[619-688]->>HfApi: api.create_repo(repo_id, private, exist_ok=True)
    push_to_hub[619-688]->>push_to_hub[619-688]: with SoftTemporaryDirectory() [674]
    push_to_hub[619-688]->>save_pretrained[383-449]: self.save_pretrained(tmp_path, config, model_card_kwargs)
    push_to_hub[619-688]->>HfApi: api.upload_folder(repo_id, folder_path,<br/>commit_message, revision, create_pr,<br/>allow_patterns, ignore_patterns, delete_patterns)
    push_to_hub[619-688]-->>User: str (commit URL)
    
    Note over User,_from_pretrained: LOAD FLOW
    User->>from_pretrained[462-585]: MyModel.from_pretrained(model_id,<br/>revision=None, token=None, **model_kwargs)
    from_pretrained[462-585]->>from_pretrained[462-585]: if os.path.isdir(model_id) [499]
    from_pretrained[462-585]->>hf_hub_download: hf_hub_download(repo_id=model_id,<br/>filename=constants.CONFIG_NAME) [506-514]
    from_pretrained[462-585]->>from_pretrained[462-585]: config = json.load(f) [522]
    from_pretrained[462-585]->>from_pretrained[462-585]: cls._decode_arg(expected_type, value)<br/>for all config items [525-529]
    from_pretrained[462-585]->>from_pretrained[462-585]: Populate model_kwargs from config [532-557]
    from_pretrained[462-585]->>_from_pretrained[577-616]: cls._from_pretrained(model_id, revision,<br/>cache_dir, force_download, local_files_only,<br/>token, **model_kwargs)
    _from_pretrained[577-616]->>hf_hub_download: Download model weights
    _from_pretrained[577-616]-->>from_pretrained[462-585]: Initialized model instance
    from_pretrained[462-585]->>from_pretrained[462-585]: instance._hub_mixin_config = config [571-572]
    from_pretrained[462-585]-->>User: T (typed model instance)
```

Sources: [src/huggingface_hub/hub_mixin.py:383-449](), [src/huggingface_hub/hub_mixin.py:462-585](), [src/huggingface_hub/hub_mixin.py:619-688]()

## Core Architecture

### Class Structure and Inheritance

```mermaid
graph TB
    subgraph "User's Model Class"
        UserModel["class MyModel(nn.Module, PyTorchModelHubMixin)"]
    end
    
    subgraph "Framework Integration Layer"
        PTMixin["PyTorchModelHubMixin"]
        KMixin["KerasModelHubMixin"]
    end
    
    subgraph "Base Mixin Layer"
        BaseMixin["ModelHubMixin"]
        MixinInfo["MixinInfo dataclass"]
        
        BaseMixin -->|"contains"| MixinInfo
    end
    
    subgraph "Public Methods (user-facing)"
        SavePretrained["save_pretrained()"]
        FromPretrained["from_pretrained()"]
        PushToHub["push_to_hub()"]
        GenerateCard["generate_model_card()"]
    end
    
    subgraph "Private Methods (framework-specific)"
        _SavePretrained["_save_pretrained() - MUST IMPLEMENT"]
        _FromPretrained["_from_pretrained() - MUST IMPLEMENT"]
    end
    
    UserModel -->|"inherits"| PTMixin
    PTMixin -->|"inherits"| BaseMixin
    KMixin -->|"inherits"| BaseMixin
    
    BaseMixin -->|"defines"| SavePretrained
    BaseMixin -->|"defines"| FromPretrained
    BaseMixin -->|"defines"| PushToHub
    BaseMixin -->|"defines"| GenerateCard
    
    PTMixin -->|"implements"| _SavePretrained
    PTMixin -->|"implements"| _FromPretrained
    
    SavePretrained -->|"calls"| _SavePretrained
    FromPretrained -->|"calls"| _FromPretrained
    PushToHub -->|"calls"| SavePretrained
```

Sources: [src/huggingface_hub/hub_mixin.py:76-184](), [src/huggingface_hub/hub_mixin.py:717-767]()

### Method Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant save_pretrained
    participant _save_pretrained
    participant push_to_hub
    participant HfApi
    participant from_pretrained
    participant _from_pretrained
    
    User->>save_pretrained: model.save_pretrained(path)
    save_pretrained->>save_pretrained: Create directory
    save_pretrained->>save_pretrained: Remove existing config.json
    save_pretrained->>_save_pretrained: Call framework-specific save
    _save_pretrained-->>save_pretrained: Model files written
    save_pretrained->>save_pretrained: Save config.json if not exists
    save_pretrained->>save_pretrained: Generate README.md if not exists
    save_pretrained-->>User: Optional push_to_hub
    
    User->>push_to_hub: model.push_to_hub(repo_id)
    push_to_hub->>HfApi: create_repo(exist_ok=True)
    push_to_hub->>save_pretrained: Save to temp directory
    push_to_hub->>HfApi: upload_folder()
    push_to_hub-->>User: Commit URL
    
    User->>from_pretrained: MyModel.from_pretrained(repo_id)
    from_pretrained->>from_pretrained: Download/locate config.json
    from_pretrained->>from_pretrained: Parse and decode config
    from_pretrained->>from_pretrained: Populate model_kwargs from config
    from_pretrained->>_from_pretrained: Call framework-specific load
    _from_pretrained->>_from_pretrained: Download model files
    _from_pretrained->>_from_pretrained: Load weights into model
    _from_pretrained-->>from_pretrained: Initialized model instance
    from_pretrained->>from_pretrained: Set _hub_mixin_config attribute
    from_pretrained-->>User: Model instance
```

Sources: [src/huggingface_hub/hub_mixin.py:383-449](), [src/huggingface_hub/hub_mixin.py:462-585](), [src/huggingface_hub/hub_mixin.py:634-703]()

## Implementation Guide

### Automatic Config Extraction

**`__new__` Method Config Capture [hub_mixin.py:289-342]**

```mermaid
graph TB
    subgraph "Object Creation: __new__(cls, *args, **kwargs)"
        Entry["__new__(cls, *args, **kwargs) [line 289]"]
        
        CreateInstance["instance = super().__new__(cls) [line 297]"]
        
        CheckExisting["if instance._hub_mixin_config is not None:<br/>  return instance [300-301]"]
        
        MapArgs["passed_values = {<br/>  **zip(cls._hub_mixin_init_parameters[1:], args),<br/>  **kwargs<br/>} [304-314]"]
        
        CheckDataclassConfig["if is_dataclass(passed_values.get('config')):<br/>  instance._hub_mixin_config = config<br/>  return instance [317-319]"]
        
        BuildInitConfig["init_config = {<br/>  **cls._hub_mixin_jsonable_default_values,<br/>  **{k: cls._encode_arg(v)<br/>     for k, v in passed_values.items()<br/>     if instance._is_jsonable(v)}<br/>} [322-330]"]
        
        MergePassedConfig["passed_config = init_config.pop('config', {})<br/>if isinstance(passed_config, dict):<br/>  init_config.update(passed_config)<br/>[332-336]"]
        
        SetConfig["if init_config != {}:<br/>  instance._hub_mixin_config = init_config<br/>[339-340]"]
        
        Return["return instance [341]"]
    end
    
    subgraph "Helper Methods"
        IsJsonable["_is_jsonable(value) [344-350]:<br/>- Check if dataclass<br/>- Check if in _hub_mixin_jsonable_custom_types<br/>- Check is_jsonable() utility"]
        
        EncodeArg["_encode_arg(arg) [352-362]:<br/>- If dataclass: asdict(arg)<br/>- If custom type: run encoder<br/>- Else: return as-is"]
    end
    
    Entry --> CreateInstance
    CreateInstance --> CheckExisting
    CheckExisting -->|"No"| MapArgs
    MapArgs --> CheckDataclassConfig
    CheckDataclassConfig -->|"No"| BuildInitConfig
    BuildInitConfig --> MergePassedConfig
    MergePassedConfig --> SetConfig
    SetConfig --> Return
    
    BuildInitConfig -.->|"uses"| IsJsonable
    BuildInitConfig -.->|"uses"| EncodeArg
```

**Config Extraction Example**:

```python
class MyModel(ModelHubMixin):
    def __init__(self, size: int = 512, name: str = "default", custom_obj=None):
        pass

# At instantiation:
model = MyModel(size=256, name="custom")

# __new__ creates _hub_mixin_config:
# {
#   "size": 256,        # From passed arg (overrides default 512)
#   "name": "custom",   # From passed arg (overrides default "default")
#   # custom_obj not included (not jsonable, no custom coder)
# }
```

**Serialization/Deserialization**:
- **Save** [line 424-431]: `json.dumps(config)` → `config.json`
- **Load** [line 518-529]: `json.load()` → decode via `_decode_arg()` → populate `model_kwargs`

Sources: [src/huggingface_hub/hub_mixin.py:289-342](), [src/huggingface_hub/hub_mixin.py:344-381]()

## Custom Type Encoding/Decoding

### Coders System

**Encoding/Decoding Flow for Non-JSON Types**

```mermaid
graph TB
    subgraph "Class Definition with Coders"
        ClassDef["class MyModel(ModelHubMixin,<br/>coders={<br/>  Namespace: (lambda x: vars(x), lambda d: Namespace(**d)),<br/>  CustomType: (encode_fn, decode_fn)<br/>})"]
        
        SetCoders["__init_subclass__ sets:<br/>_hub_mixin_coders = coders<br/>_hub_mixin_jsonable_custom_types = tuple(coders.keys())"]
    end
    
    subgraph "_encode_arg(arg) [352-362]"
        EncodeEntry["_encode_arg(cls, arg)"]
        CheckDataclassEnc["if is_dataclass(arg):<br/>  return asdict(arg) [356]"]
        IterCoders["for type_, (encoder, _) in cls._hub_mixin_coders.items():<br/>  if isinstance(arg, type_):<br/>    return encoder(arg) [357-361]"]
        ReturnAsIs["return arg [362]"]
    end
    
    subgraph "_decode_arg(expected_type, value) [365-379]"
        DecodeEntry["_decode_arg(cls, expected_type, value)"]
        CheckOptional["if is_simple_optional_type(expected_type):<br/>  if value is None: return None<br/>  expected_type = unwrap_simple_optional_type() [367-370]"]
        CheckDataclassDec["if is_dataclass(expected_type):<br/>  return _load_dataclass(expected_type, value) [372-373]"]
        IterDecoders["for type_, (_, decoder) in cls._hub_mixin_coders.items():<br/>  if issubclass(expected_type, type_):<br/>    return decoder(value) [375-377]"]
        ReturnValue["return value [379]"]
    end
    
    subgraph "Usage Points"
        NewMethod["__new__: build init_config<br/>calls _encode_arg for each param [327]"]
        FromMethod["from_pretrained: decode config<br/>calls _decode_arg for each config item [525-529]"]
    end
    
    ClassDef --> SetCoders
    
    EncodeEntry --> CheckDataclassEnc
    CheckDataclassEnc -->|"No"| IterCoders
    IterCoders -->|"No match"| ReturnAsIs
    
    DecodeEntry --> CheckOptional
    CheckOptional --> CheckDataclassDec
    CheckDataclassDec -->|"No"| IterDecoders
    IterDecoders -->|"No match"| ReturnValue
    
    NewMethod -.->|"uses"| EncodeEntry
    FromMethod -.->|"uses"| DecodeEntry
```

**Coder Type Definition**:

```python
# Type aliases from hub_mixin.py:38-40
ENCODER_T = Callable[[ARGS_T], Any]              # CustomType → JSON-able
DECODER_T = Callable[[Any], ARGS_T]              # JSON-able → CustomType
CODER_T = tuple[ENCODER_T, DECODER_T]            # (encoder, decoder)
```

**Real-World Example: argparse.Namespace**

```python
from argparse import Namespace
from huggingface_hub import ModelHubMixin

class VoiceCraftModel(
    ModelHubMixin,
    coders={
        Namespace: (
            lambda x: vars(x),              # Namespace → dict
            lambda data: Namespace(**data),  # dict → Namespace
        )
    }
):
    def __init__(self, args: Namespace):  # Type annotation required!
        self.pattern = args.pattern
        self.hidden_size = args.hidden_size

# Save/load cycle:
model = VoiceCraftModel(Namespace(pattern="delay", hidden_size=512))
model.save_pretrained("path")
# config.json: {"pattern": "delay", "hidden_size": 512}

reloaded = VoiceCraftModel.from_pretrained("path")
assert isinstance(reloaded.args, Namespace)  # Reconstructed correctly
```

Sources: [src/huggingface_hub/hub_mixin.py:352-379](), [src/huggingface_hub/hub_mixin.py:38-40](), [tests/test_hub_mixin_pytorch.py:106-120](), [docs/source/en/guides/integrations.md:380-419]()

### Type Checking Utilities

The mixin uses type checking utilities to determine JSON serializability and handle `Optional` types:

| Function | Purpose | Location |
|----------|---------|----------|
| `is_jsonable(value)` | Check if value is JSON-serializable | [src/huggingface_hub/utils/_typing.py:36-78]() |
| `is_simple_optional_type(type_)` | Check if type is `Optional[T]` or `Union[T, None]` | [src/huggingface_hub/utils/_typing.py:81-87]() |
| `unwrap_simple_optional_type(type_)` | Extract `T` from `Optional[T]` | [src/huggingface_hub/utils/_typing.py:90-91]() |

Sources: [src/huggingface_hub/hub_mixin.py:345-350](), [src/huggingface_hub/utils/_typing.py:1-91]()

## Config Management System

### Config Injection Modes

The mixin supports multiple ways to inject configuration during `from_pretrained()`:

```mermaid
graph TB
    subgraph "Config Loading Decision Tree"
        LoadConfig["Load config.json"]
        DecodeTypes["Decode custom types"]
        
        CheckConfigParam["Does __init__<br/>expect 'config' param?"]
        CheckDataclass["Is class itself<br/>a dataclass?"]
        CheckVarKwargs["Does __init__<br/>accept **kwargs?"]
        CheckFromPretrained["Does _from_pretrained<br/>expect 'config' param?"]
        
        InjectAsConfig["Inject as config parameter"]
        InjectAsKwargs["Inject as individual kwargs"]
        InjectAsDataclassFields["Inject as dataclass fields"]
        InjectToFromPretrained["Inject to _from_pretrained"]
        NoInjection["No injection, individual values<br/>passed as kwargs"]
    end
    
    LoadConfig --> DecodeTypes
    DecodeTypes --> CheckConfigParam
    
    CheckConfigParam -->|"Yes, config param exists"| InjectAsConfig
    CheckConfigParam -->|"No"| CheckDataclass
    
    CheckDataclass -->|"Yes, is dataclass"| InjectAsDataclassFields
    CheckDataclass -->|"No"| CheckVarKwargs
    
    CheckVarKwargs -->|"Yes, has **kwargs"| InjectAsKwargs
    CheckVarKwargs -->|"No"| CheckFromPretrained
    
    CheckFromPretrained -->|"Yes, _from_pretrained<br/>expects config"| InjectToFromPretrained
    CheckFromPretrained -->|"No"| NoInjection
```

**Key attributes controlling config injection**:

- `_hub_mixin_inject_config` (bool): Set to `True` if `_from_pretrained` signature includes `config` parameter
- `_hub_mixin_init_parameters` (dict): Dictionary of `inspect.Parameter` objects from `__init__`

Sources: [src/huggingface_hub/hub_mixin.py:534-566](), [tests/test_hub_mixin.py:265-295]()

## Model Card Generation

### MixinInfo Structure

Model card metadata is stored in the `MixinInfo` dataclass:

```python
@dataclass
class MixinInfo:
    model_card_template: str
    model_card_data: ModelCardData
    docs_url: Optional[str] = None
    paper_url: Optional[str] = None
    repo_url: Optional[str] = None
```

This structure is created and populated during `__init_subclass__` and stored in `_hub_mixin_info` class attribute.

Sources: [src/huggingface_hub/hub_mixin.py:58-64]()

### Template System

```mermaid
graph TB
    subgraph "Model Card Generation Pipeline"
        GenCard["generate_model_card()"]
        GetTemplate["Get template from<br/>_hub_mixin_info.model_card_template"]
        GetData["Get metadata from<br/>_hub_mixin_info.model_card_data"]
        GetURLs["Get URLs (repo_url, paper_url, docs_url)"]
        
        RenderTemplate["ModelCard.from_template(<br/>card_data, template_str, **kwargs)"]
        
        SavePretrained["save_pretrained()"]
        CheckExists["README.md exists?"]
        WriteCard["Write README.md"]
    end
    
    GenCard --> GetTemplate
    GenCard --> GetData
    GenCard --> GetURLs
    GetTemplate --> RenderTemplate
    GetData --> RenderTemplate
    GetURLs --> RenderTemplate
    
    SavePretrained --> CheckExists
    CheckExists -->|"No"| GenCard
    GenCard --> WriteCard
    CheckExists -->|"Yes"| Skip["Skip (don't overwrite)"]
```

**Default model card template** (when not customized):

```markdown
---
{{ card_data }}
---

This model has been pushed to the Hub using the [PytorchModelHubMixin](...)
- Code: {{ repo_url | default("[More Information Needed]", true) }}
- Paper: {{ paper_url | default("[More Information Needed]", true) }}
- Docs: {{ docs_url | default("[More Information Needed]", true) }}
```

**Custom template example**:

```python
CUSTOM_TEMPLATE = """
---
{{ card_data }}
---

# My Custom Model

## Citation
@article{...}

## Usage
...
"""

class MyModel(
    ModelHubMixin,
    model_card_template=CUSTOM_TEMPLATE,
    library_name="my-lib",
    tags=["custom-task"]
):
    pass
```

Sources: [src/huggingface_hub/hub_mixin.py:43-55](), [src/huggingface_hub/hub_mixin.py:690-699](), [docs/source/en/guides/integrations.md:282-350]()

### Metadata Inheritance

When subclassing a class that already inherits from `ModelHubMixin`, metadata is inherited:

```mermaid
graph TB
    subgraph "Inheritance Chain"
        BaseClass["BaseModel(<br/>ModelHubMixin,<br/>library_name='base-lib',<br/>tags=['tag1'])"]
        
        DerivedClass["DerivedModel(<br/>BaseModel,<br/>tags=['tag2'])"]
    end
    
    subgraph "MixinInfo Evolution"
        BaseInfo["Base MixinInfo:<br/>- library_name: 'base-lib'<br/>- tags: ['model_hub_mixin', 'tag1']"]
        
        DerivedInfo["Derived MixinInfo:<br/>- library_name: 'base-lib' (inherited)<br/>- tags: ['model_hub_mixin', 'tag1', 'tag2']<br/>(merged and sorted)"]
    end
    
    BaseClass --> BaseInfo
    DerivedClass --> DerivedInfo
    BaseInfo -.->|"copied and extended"| DerivedInfo
```

**Inheritance rules**:
- Template: Inherited if not explicitly overridden
- URLs: Inherited if not explicitly set
- ModelCardData: Deep copied and extended
- Tags: Merged and deduplicated

Sources: [src/huggingface_hub/hub_mixin.py:232-276](), [tests/test_hub_mixin.py:476-481]()

## PyTorchModelHubMixin Implementation

### Overview

`PyTorchModelHubMixin` at [src/huggingface_hub/hub_mixin.py:701-824]() is a framework-specific implementation that extends `ModelHubMixin` for PyTorch `nn.Module` classes. It provides:
- **Save format**: SafeTensors (`model.safetensors` via `safetensors.torch.save_model`)
- **Load fallback**: Falls back to pickle (`pytorch_model.bin` via `torch.load(..., weights_only=True)`)
- **Shared tensors**: Preserves shared tensors in memory (e.g., tied embeddings)
- **Device placement**: Supports `map_location` parameter for loading onto specific devices
- **Auto-tagging**: Adds `"pytorch_model_hub_mixin"` tag to model cards

Sources: [src/huggingface_hub/hub_mixin.py:701-824]()

### Load Implementation

**`_from_pretrained` Method [hub_mixin.py:759-801]**

```mermaid
graph TB
    Entry["_from_pretrained(cls, *, model_id, revision,<br/>cache_dir, force_download, local_files_only, token,<br/>map_location='cpu', strict=False, **model_kwargs)"]
    
    InitModel["model = cls(**model_kwargs) [line 773]"]
    
    CheckDir["if os.path.isdir(model_id): [line 774]"]
    
    LocalLoad["print('Loading weights from local directory')<br/>model_file = os.path.join(model_id, constants.SAFETENSORS_SINGLE_FILE)<br/>return cls._load_as_safetensor(model, model_file, map_location, strict)<br/>[775-777]"]
    
    TrySafetensors["try:<br/>  model_file = hf_hub_download(<br/>    repo_id=model_id,<br/>    filename=constants.SAFETENSORS_SINGLE_FILE,<br/>    ...<br/>  )<br/>  return cls._load_as_safetensor(...)<br/>[779-789]"]
    
    CatchNotFound["except EntryNotFoundError: [790]"]
    
    FallbackPickle["model_file = hf_hub_download(<br/>  repo_id=model_id,<br/>  filename=constants.PYTORCH_WEIGHTS_NAME,<br/>  ...<br/>)<br/>return cls._load_as_pickle(model, model_file, map_location, strict)<br/>[791-800]"]
    
    Entry --> InitModel
    InitModel --> CheckDir
    CheckDir -->|"Yes"| LocalLoad
    CheckDir -->|"No"| TrySafetensors
    TrySafetensors --> CatchNotFound
    CatchNotFound --> FallbackPickle
```

**Loading Helper Methods**:

1. **`_load_as_safetensor(model, model_file, map_location, strict)` [810-823]**:
```python
if packaging.version.parse(safetensors.__version__) < version.parse("0.4.3"):
    load_model_as_safetensor(model, model_file, strict=strict)
    # Old version: load to CPU, then move to device
    if map_location != "cpu":
        logger.warning("...slower loading time...")
        model.to(map_location)
else:
    # New version: direct device loading
    safetensors.torch.load_model(model, model_file, strict=strict, device=map_location)
```

2. **`_load_as_pickle(model, model_file, map_location, strict)` [803-808]**:
```python
state_dict = torch.load(model_file, map_location=torch.device(map_location), weights_only=True)
model.load_state_dict(state_dict, strict=strict)
model.eval()
return model
```

**Key constants**:
- `constants.SAFETENSORS_SINGLE_FILE = "model.safetensors"`
- `constants.PYTORCH_WEIGHTS_NAME = "pytorch_model.bin"`

**Security note**: `torch.load` uses `weights_only=True` to prevent arbitrary code execution (Python pickle vulnerability).

Sources: [src/huggingface_hub/hub_mixin.py:759-823](), [tests/test_hub_mixin_pytorch.py:196-252]()

### Load Implementation

```mermaid
graph TB
    subgraph "_from_pretrained Flow"
        FromPretrained["_from_pretrained(**kwargs)"]
        InitModel["model = cls(**model_kwargs)"]
        CheckLocal["Is model_id a directory?"]
        
        LocalPath["Load from local path"]
        HubPath["Download from Hub"]
        
        TrySafetensors["Try download<br/>'model.safetensors'"]
        CatchNotFound["EntryNotFoundError?"]
        FallbackPickle["Try download<br/>'pytorch_model.bin'"]
        
        LoadSafetensors["_load_as_safetensor()"]
        LoadPickle["_load_as_pickle()"]
        
        SetEval["model.eval()"]
        Return["return model"]
    end
    
    FromPretrained --> InitModel
    InitModel --> CheckLocal
    
    CheckLocal -->|"Yes"| LocalPath
    CheckLocal -->|"No"| HubPath
    
    LocalPath --> LoadSafetensors
    
    HubPath --> TrySafetensors
    TrySafetensors --> CatchNotFound
    CatchNotFound -->|"Not found"| FallbackPickle
    CatchNotFound -->|"Found"| LoadSafetensors
    
    FallbackPickle --> LoadPickle
    
    LoadSafetensors --> SetEval
    LoadPickle --> SetEval
    SetEval --> Return
```

**Loading strategies**:

1. **SafeTensors loading** (`_load_as_safetensor`):
   - Uses `safetensors.torch.load_model` 
   - Supports device placement via `map_location` (requires safetensors >= 0.4.3)
   - Preserves shared tensors in memory

2. **Pickle loading** (`_load_as_pickle`):
   - Fallback when SafeTensors not available
   - Uses `torch.load` with `weights_only=True` for security
   - Loads `state_dict` and applies with `load_state_dict`

3. **Additional parameters**:
   - `map_location`: Device to load weights onto (default: "cpu")
   - `strict`: Whether to strictly enforce state_dict keys match (default: False)

Sources: [src/huggingface_hub/hub_mixin.py:774-823](), [tests/test_hub_mixin_pytorch.py:400-428]()

### Tag Management

`PyTorchModelHubMixin` automatically adds `"pytorch_model_hub_mixin"` tag via `__init_subclass__`:

```python
def __init_subclass__(cls, *args, tags: Optional[List[str]] = None, **kwargs) -> None:
    tags = tags or []
    tags.append("pytorch_model_hub_mixin")
    kwargs["tags"] = tags
    return super().__init_subclass__(*args, **kwargs)
```

This ensures all PyTorch models using the mixin are tagged appropriately on the Hub.

Sources: [src/huggingface_hub/hub_mixin.py:701-705]()

## Advanced Features

### Dataclass Integration

The mixin supports models that are themselves dataclasses:

```mermaid
graph LR
    subgraph "Dataclass Model Support"
        DataclassModel["@dataclass<br/>class MyModel(ModelHubMixin):<br/>  foo: int<br/>  bar: str"]
        
        ConfigLoad["from_pretrained() loads config"]
        
        CheckDataclassFields["Check __dataclass_fields__"]
        
        InjectFields["Inject config values<br/>as dataclass fields"]
    end
    
    DataclassModel --> ConfigLoad
    ConfigLoad --> CheckDataclassFields
    CheckDataclassFields --> InjectFields
```

**Special handling**:
- When class is a dataclass, config values are injected as dataclass fields
- Dataclass parameters passed to `__init__` are automatically serialized via `asdict()`
- Works with nested dataclasses

Sources: [src/huggingface_hub/hub_mixin.py:555-558](), [tests/test_hub_mixin.py:430-443]()

### Config File Override Protection

The mixin implements special logic to prevent overwriting custom `config.json` files:

```mermaid
graph TB
    subgraph "Config Save Protection"
        SavePretrained["save_pretrained()"]
        RemoveExisting["Unlink existing config.json<br/>(if exists)"]
        CallSave["Call _save_pretrained()"]
        CheckExists["Does config.json exist now?"]
        WriteConfig["Write mixin's config.json"]
        Skip["Skip (don't overwrite custom config)"]
    end
    
    SavePretrained --> RemoveExisting
    RemoveExisting --> CallSave
    CallSave --> CheckExists
    CheckExists -->|"No (not created by _save_pretrained)"| WriteConfig
    CheckExists -->|"Yes (created by _save_pretrained)"| Skip
```

This allows framework-specific implementations to save their own `config.json` without being overwritten by the mixin's automatic config.

Sources: [src/huggingface_hub/hub_mixin.py:416-433](), [tests/test_hub_mixin.py:403-412]()

### Multi-Token Pattern

While not part of the mixin itself, users can leverage the mixin with multiple tokens by passing `token` parameter:

```python
# Use different tokens for different repos
model1.push_to_hub("org1/model", token=token1)
model2.push_to_hub("org2/model", token=token2)
```

All public methods (`save_pretrained`, `from_pretrained`, `push_to_hub`) accept a `token` parameter that overrides the default authentication.

Sources: [src/huggingface_hub/hub_mixin.py:634-703](), [src/huggingface_hub/hub_mixin.py:462-503]()

## Internal Attributes Reference

The `ModelHubMixin` uses several internal class attributes to manage configuration and metadata:

| Attribute | Type | Set By | Purpose |
|-----------|------|--------|---------|
| `_hub_mixin_config` | `Union[dict, DataclassInstance]` | `__new__` | Stores model configuration extracted from `__init__` |
| `_hub_mixin_info` | `MixinInfo` | `__init_subclass__` | Stores model card metadata and template |
| `_hub_mixin_inject_config` | `bool` | `__init_subclass__` | Whether `_from_pretrained` expects `config` parameter |
| `_hub_mixin_init_parameters` | `Dict[str, Parameter]` | `__init_subclass__` | Signature of `__init__` method |
| `_hub_mixin_jsonable_default_values` | `Dict[str, Any]` | `__init_subclass__` | Default values from `__init__` that are JSON-serializable |
| `_hub_mixin_jsonable_custom_types` | `Tuple[Type, ...]` | `__init_subclass__` | Custom types that have encoders/decoders |
| `_hub_mixin_coders` | `Dict[Type, CODER_T]` | `__init_subclass__` | Encoder/decoder functions for custom types |

**Usage example**:
```python
model = MyModel(size=256)
print(model._hub_mixin_config)  # {'size': 256, ...}
print(model._hub_mixin_info.model_card_data.library_name)  # 'my-lib'
```

Sources: [src/huggingface_hub/hub_mixin.py:186-195](), [src/huggingface_hub/hub_mixin.py:283-289]()

---

# Page: Framework-Specific Implementations

# Framework-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/fastai_utils.py](src/huggingface_hub/fastai_utils.py)
- [src/huggingface_hub/hub_mixin.py](src/huggingface_hub/hub_mixin.py)
- [tests/test_hub_mixin.py](tests/test_hub_mixin.py)
- [tests/test_hub_mixin_pytorch.py](tests/test_hub_mixin_pytorch.py)
- [tests/test_kernels.py](tests/test_kernels.py)

</details>



This page documents the concrete framework-specific implementations that extend the base `ModelHubMixin` pattern. These implementations provide ready-to-use integrations for PyTorch, TensorFlow/Keras, and FastAI frameworks.

For information about the base mixin pattern and how to create custom integrations, see [ModelHubMixin Pattern](#5.1). For general ML framework integration concepts, see [ML Framework Integration](#5).

## Overview

The `huggingface_hub` library provides three main framework integrations with different implementation strategies:

| Framework | Integration Type | Serialization Format | Location |
|-----------|-----------------|---------------------|----------|
| PyTorch | Mixin class | Safetensors (with pickle fallback) | `PyTorchModelHubMixin` |
| TensorFlow/Keras | Mixin class + functional API | SavedModel format | `KerasModelHubMixin` |
| FastAI | Helper functions | Pickle with version checking | `push_to_hub_fastai` / `from_pretrained_fastai` |

## PyTorchModelHubMixin

`PyTorchModelHubMixin` provides a production-ready integration for PyTorch models using the safetensors format for secure weight serialization.

### Implementation Architecture

```mermaid
graph TB
    UserModel["User's nn.Module<br/>(e.g., MyModel)"]
    PTMixin["PyTorchModelHubMixin"]
    BaseMixin["ModelHubMixin"]
    
    UserModel -->|"inherits"| PTMixin
    PTMixin -->|"inherits"| BaseMixin
    
    subgraph "Public Methods (inherited)"
        SavePretrained["save_pretrained()"]
        FromPretrained["from_pretrained()"]
        PushToHub["push_to_hub()"]
    end
    
    subgraph "Private Implementation"
        SaveImpl["_save_pretrained()"]
        LoadImpl["_from_pretrained()"]
    end
    
    BaseMixin --> SavePretrained
    BaseMixin --> FromPretrained
    BaseMixin --> PushToHub
    
    PTMixin --> SaveImpl
    PTMixin --> LoadImpl
    
    SavePretrained -->|"calls"| SaveImpl
    FromPretrained -->|"calls"| LoadImpl
    
    subgraph "Serialization Strategy"
        SaveImpl -->|"uses"| SafeTensors["save_model_as_safetensor()"]
        LoadImpl -->|"tries first"| LoadSafe["_load_as_safetensor()"]
        LoadImpl -->|"fallback"| LoadPickle["_load_as_pickle()"]
    end
```

Sources: [src/huggingface_hub/hub_mixin.py:66-70]()

### Serialization Implementation

The `_save_pretrained` method serializes PyTorch models using safetensors format:

```python
    def _save_pretrained(self, save_directory: Path) -> None:
        """
        Save weights in `safetensors` format.
        """
        if is_safetensors_available():
            # Safetensors is available, we can save in this format
            save_model_as_safetensors(self, save_directory)
        else:
            # Safetensors is not available, we save in `pytorch_model.bin`
            logger.warning(
                "You are trying to save your model in a safe way but `safetensors` is not installed."
                " Please install it with `pip install safetensors`."
            )
            torch.save(self.state_dict(), save_directory / "pytorch_model.bin")
```
[src/huggingface_hub/hub_mixin.py:769-779]()

Key characteristics:
- Uses `SAFETENSORS_SINGLE_FILE` constant (`"model.safetensors"`) [src/huggingface_hub/serialization/_torch.py:10]()
- Handles `DataParallel` wrapped models via `model.module` attribute [src/huggingface_hub/serialization/_torch.py:19-20]()
- Saves to single file for simplicity [src/huggingface_hub/serialization/_torch.py:21]()

Sources: [src/huggingface_hub/hub_mixin.py:769-779](), [src/huggingface_hub/serialization/_torch.py:10](), [src/huggingface_hub/serialization/_torch.py:19-21]()

### Deserialization with Fallback

The loading strategy implements a two-tier fallback mechanism:

```mermaid
graph TD
    Start["from_pretrained() called"]
    CheckLocal{"Local directory?"}
    DownloadSafe["Download model.safetensors"]
    DownloadPickle["Download pytorch_model.bin"]
    LoadSafe["_load_as_safetensor()"]
    LoadPickle["_load_as_pickle()"]
    CheckVersion{"safetensors >= 0.4.3?"}
    MapDevice["model.to(map_location)"]
    Return["Return model in eval mode"]
    
    Start --> CheckLocal
    CheckLocal -->|"Yes"| LoadSafe
    CheckLocal -->|"No"| DownloadSafe
    DownloadSafe -->|"EntryNotFoundError"| DownloadPickle
    DownloadSafe -->|"Success"| LoadSafe
    DownloadPickle --> LoadPickle
    LoadSafe --> CheckVersion
    CheckVersion -->|"No"| MapDevice
    CheckVersion -->|"Yes"| Return
    MapDevice --> Return
    LoadPickle --> Return
```

The `_from_pretrained` method first attempts to load from `model.safetensors` and falls back to `pytorch_model.bin` if not found or `safetensors` is not installed.
```python
    @classmethod
    def _from_pretrained(
        cls: type[T],
        model_id: Union[str, Path],
        *,
        revision: Optional[str],
        cache_dir: Optional[Union[str, Path]],
        force_download: bool,
        local_files_only: bool,
        token: Optional[Union[str, bool]],
        map_location: Optional[str] = None,
        strict: bool = True,
        **model_kwargs,
    ) -> T:
        # 1. Download .safetensors or .bin file
        try:
            if is_safetensors_available():
                model_file = hf_hub_download(
                    repo_id=model_id,
                    filename=SAFETENSORS_SINGLE_FILE,
                    revision=revision,
                    cache_dir=cache_dir,
                    force_download=force_download,
                    local_files_only=local_files_only,
                    token=token,
                )
            else:
                raise EntryNotFoundError(SAFETENSORS_SINGLE_FILE)
        except EntryNotFoundError:
            model_file = hf_hub_download(
                repo_id=model_id,
                filename=PYTORCH_WEIGHTS_NAME,
                revision=revision,
                cache_dir=cache_dir,
                force_download=force_download,
                local_files_only=local_files_only,
                token=token,
            )

        # 2. Load model
        if model_file.endswith(".safetensors"):
            model = cls._load_as_safetensors(model_file, map_location, strict, **model_kwargs)
        else:
            model = cls._load_as_pickle(model_file, map_location, strict, **model_kwargs)

        # 3. Set to eval mode
        model.eval()
        return model
```
[src/huggingface_hub/hub_mixin.py:774-823]()

The safetensors version check at [src/huggingface_hub/hub_mixin.py:830]() ensures optimal device placement:
- Versions < 0.4.3: Load to CPU first, then move to target device
- Versions >= 0.4.3: Direct loading to target device

Sources: [src/huggingface_hub/hub_mixin.py:774-823](), [src/huggingface_hub/hub_mixin.py:825-829](), [src/huggingface_hub/hub_mixin.py:830]()

### Tag Management

`PyTorchModelHubMixin` automatically adds framework-specific tags via `__init_subclass__`:

```python
    def __init_subclass__(cls) -> None:
        """
        Automatically add `pytorch_model_hub_mixin` tag to the model card.
        """
        if not hasattr(cls, "tags"):
            cls.tags = []
        if "pytorch_model_hub_mixin" not in cls.tags:
            cls.tags.append("pytorch_model_hub_mixin")
```
[src/huggingface_hub/hub_mixin.py:763-767]()

This ensures models are tagged with `"pytorch_model_hub_mixin"` in addition to the base `"model_hub_mixin"` tag, enabling proper Hub categorization.

Sources: [src/huggingface_hub/hub_mixin.py:717-830]()

## KerasModelHubMixin

`KerasModelHubMixin` provides TensorFlow/Keras integration with special handling for SavedModel format and version compatibility.

### Dual API Design

Keras integration offers both mixin-based and functional APIs:

```mermaid
graph LR
    subgraph "Mixin API"
        MixinClass["KerasModelHubMixin"]
        MixinSave["_save_pretrained()"]
        MixinLoad["_from_pretrained()"]
        
        MixinClass --> MixinSave
        MixinClass --> MixinLoad
    end
    
    subgraph "Functional API"
        SaveFunc["save_pretrained_keras()"]
        PushFunc["push_to_hub_keras()"]
        LoadFunc["from_pretrained_keras()"]
    end
    
    subgraph "Shared Implementation"
        CreateCard["_create_model_card()"]
        PlotNetwork["_plot_network()"]
        HyperTable["_create_hyperparameter_table()"]
    end
    
    MixinSave -->|"delegates to"| SaveFunc
    MixinLoad -->|"delegates to"| LoadFunc
    
    SaveFunc --> CreateCard
    SaveFunc --> PlotNetwork
    SaveFunc --> HyperTable
    PushFunc --> SaveFunc
```

Sources: [src/huggingface_hub/keras_mixin.py:417-498](), [src/huggingface_hub/keras_mixin.py:156-238](), [src/huggingface_hub/keras_mixin.py:240-290]()

### Version Compatibility Enforcement

Keras integration includes version guards due to SavedModel format incompatibility:

```python
def _requires_keras_2_model(fn: Callable) -> Callable:
    """
    Decorator that checks if the model is a Keras 2 model.
    If not, raises a NotImplementedError.
    """

    @wraps(fn)
    def wrapper(model: Any, *args, **kwargs) -> Any:
        if not hasattr(model, "history"):  # Keras 3 models don't have a history attribute
            raise NotImplementedError(
                "Keras 3 models are not supported yet. Please use a Keras 2 model."
            )
        return fn(model, *args, **kwargs)

    return wrapper
```
[src/huggingface_hub/keras_mixin.py:41-52]()

The `_requires_keras_2_model` decorator prevents usage with Keras 3.x by checking for the `history` attribute (present in Keras 2.x models). Functions decorated with this raise `NotImplementedError` for Keras 3.x models.

Sources: [src/huggingface_hub/keras_mixin.py:41-52](), [src/huggingface_hub/keras_mixin.py:156-158](), [src/huggingface_hub/keras_mixin.py:294-295]()

### Model Card Generation

Keras implementation generates rich model cards with training metadata:

| Component | Source | Description |
|-----------|--------|-------------|
| Hyperparameters | `_create_hyperparameter_table()` | Flattened optimizer config + training precision |
| Network diagram | `_plot_network()` | Visual model architecture (requires graphviz/pydot) |
| Training history | `model.history.history` | Loss/metrics from training |

[src/huggingface_hub/keras_mixin.py:84-96]() extracts and flattens optimizer configuration, while [src/huggingface_hub/keras_mixin.py:98-110]() generates the network visualization.

The complete model card assembly occurs at [src/huggingface_hub/keras_mixin.py:112-154](), including metadata tags and training hyperparameters.

### SavedModel Serialization

Keras uses TensorFlow's SavedModel format:

```python
    model.save(save_directory)
```
[src/huggingface_hub/keras_mixin.py:237]()

This creates a directory structure with:
- `saved_model.pb`: Model architecture and computation graph
- `variables/`: Model weights
- `assets/`: Additional files
- `keras_metadata.pb`: Keras-specific metadata

Sources: [src/huggingface_hub/keras_mixin.py:156-238](), [src/huggingface_hub/keras_mixin.py:84-154]()

## FastAI Integration

FastAI integration uses a functional approach rather than mixins, with emphasis on version compatibility and pickle serialization.

### Helper Function Architecture

```mermaid
graph TB
    subgraph "Public API"
        PushFunc["push_to_hub_fastai()"]
        LoadFunc["from_pretrained_fastai()"]
    end
    
    subgraph "Internal Helpers"
        SaveInternal["_save_pretrained_fastai()"]
        CheckVersions["_check_fastai_fastcore_versions()"]
        CheckPyproject["_check_fastai_fastcore_pyproject_versions()"]
        CreateCard["_create_model_card()"]
        CreatePyproject["_create_model_pyproject()"]
    end
    
    subgraph "Serialization"
        PickleSave["torch.save(learner, 'model.pkl')"]
        PickleLoad["torch.load('model.pkl')"]
    end
    
    subgraph "Version Metadata"
        PyprojectTemplate["PYPROJECT_TEMPLATE"]
        ReadmeTemplate["README_TEMPLATE"]
    end
    
    PushFunc --> CheckVersions
    LoadFunc --> CheckVersions
    LoadFunc --> CheckPyproject
    
    PushFunc --> SaveInternal
    SaveInternal --> PickleSave
    SaveInternal --> CreateCard
    SaveInternal --> CreatePyproject
    
    LoadFunc --> PickleLoad
    
    CreatePyproject --> PyprojectTemplate
    CreateCard --> ReadmeTemplate
```

Sources: [src/huggingface_hub/fastai_utils.py:236-329](), [src/huggingface_hub/fastai_utils.py:331-411](), [src/huggingface_hub/fastai_utils.py:25-70]()

### Version Compatibility System

FastAI integration implements strict version checking to prevent pickle deserialization issues:

| Check Function | Purpose | Minimum Versions |
|---------------|---------|------------------|
| `_check_fastai_fastcore_versions()` | Validates local environment | fastai>=2.4, fastcore>=1.3.27 |
| `_check_fastai_fastcore_pyproject_versions()` | Validates remote model | Reads from `pyproject.toml` |

[src/huggingface_hub/fastai_utils.py:25-70]() checks the local environment before saving:

```python
def _check_fastai_fastcore_versions(
    fastai_min_version: str = "2.4",
    fastcore_min_version: str = "1.3.27",
):
    """
    Checks that the installed fastai and fastcore versions are compatible for pickle serialization.

    Args:
        fastai_min_version (`str`, *optional*):
            The minimum fastai version supported.
        fastcore_min_version (`str`, *optional*):
            The minimum fastcore version supported.

    > [!TIP]
    > Raises the following error:
    >
    >     - [`ImportError`](https://docs.python.org/3/library/exceptions.html#ImportError)
    >       if the fastai or fastcore libraries are not available or are of an invalid version.
    """

    if (get_fastcore_version() or get_fastai_version()) == "N/A":
        raise ImportError(
            f"fastai>={fastai_min_version} and fastcore>={fastcore_min_version} are"
            f" required. Currently using fastai=={get_fastai_version()} and"
            f" fastcore=={get_fastcore_version()}."
        )

    current_fastai_version = version.Version(get_fastai_version())
    current_fastcore_version = version.Version(get_fastcore_version())

    if current_fastai_version < version.Version(fastai_min_version):
        raise ImportError(
            "`push_to_hub_fastai` and `from_pretrained_fastai` require a"
            f" fastai>={fastai_min_version} version, but you are using fastai version"
            f" {get_fastai_version()} which is incompatible. Upgrade with `pip install"
            " fastai==2.5.6`."
        )

    if current_fastcore_version < version.Version(fastcore_min_version):
        raise ImportError(
            "`push_to_hub_fastai` and `from_pretrained_fastai` require a"
            f" fastcore>={fastcore_min_version} version, but you are using fastcore"
            f" version {get_fastcore_version()} which is incompatible. Upgrade with"
            " `pip install fastcore==1.3.27`."
        )
```
[src/huggingface_hub/fastai_utils.py:25-70]()

[src/huggingface_hub/fastai_utils.py:72-165]() validates compatibility when loading from Hub by parsing `pyproject.toml`:

```mermaid
graph TD
    Start["from_pretrained_fastai() called"]
    CheckLocal["Check local fastai/fastcore versions"]
    DownloadRepo["snapshot_download()"]
    CheckFile{"pyproject.toml exists?"}
    ParseToml["Parse with toml.load()"]
    ExtractVer["Extract fastai/fastcore versions<br/>from build-system.requires"]
    CompareVer{"Versions compatible?"}
    LoadModel["torch.load('model.pkl')"]
    Warn["Log warning"]
    Error["Raise ImportError"]
    
    Start --> CheckLocal
    CheckLocal --> DownloadRepo
    DownloadRepo --> CheckFile
    CheckFile -->|"No"| Warn
    CheckFile -->|"Yes"| ParseToml
    ParseToml --> ExtractVer
    ExtractVer --> CompareVer
    CompareVer -->|"Yes"| LoadModel
    CompareVer -->|"No"| Error
    Warn --> LoadModel
```

Sources: [src/huggingface_hub/fastai_utils.py:25-165]()

### Pyproject Template Generation

FastAI automatically generates `pyproject.toml` to record exact versions used during training:

```python
PYPROJECT_TEMPLATE = """
[build-system]
requires = ["fastai=={fastai_version}", "fastcore=={fastcore_version}"]
build-backend = "fastai.docs.fastscript"

[project]
name = "{repo_id}"
requires-python = "=={python_version}"
"""
```
[src/huggingface_hub/fastai_utils.py:201-207]()

This template captures:
- Python version via `get_python_version()`
- FastAI version via `get_fastai_version()`
- FastCore version via `get_fastcore_version()`

This metadata enables version checking during `from_pretrained_fastai()` to warn users of potential incompatibilities.

Sources: [src/huggingface_hub/fastai_utils.py:167-235]()

## Kernels Support

The Hugging Face Hub also supports a `repo_type="kernel"` for hosting and managing computational kernels. While not a direct ML framework integration in the same vein as PyTorch or Keras mixins, it provides specific API functionalities for interacting with kernel repositories.

### Key Features

-   **Repository Creation and Management**: Kernels can be created, uploaded to, and managed on the Hub using `HfApi` methods with `repo_type="kernel"`.
    -   `HfApi.create_repo(name, repo_type="kernel")` [tests/test_kernels.py:59]()
    -   `HfApi.upload_file(..., repo_type="kernel")` [tests/test_kernels.py:73-75]()
    -   `HfApi.upload_folder(..., repo_type="kernel")` [tests/test_kernels.py:80]()
-   **Information Retrieval**: `HfApi.kernel_info(repo_id)` retrieves metadata about a kernel. [tests/test_kernels.py:86]()
-   **File Listing and Tree Traversal**:
    -   `HfApi.list_repo_files(repo_id, repo_type="kernel")` [tests/test_kernels.py:93]()
    -   `HfApi.list_repo_tree(repo_id, repo_type="kernel")` [tests/test_kernels.py:114]()
-   **File Download**: `hf_hub_download` and `snapshot_download` support `repo_type="kernel"` for downloading specific files or entire snapshots. [tests/test_kernels.py:128](), [tests/test_kernels.py:163]()

### Example Workflow

```mermaid
graph TD
    User["User"]
    HfApi["HfApi"]
    Hub["Hugging Face Hub"]

    subgraph "Kernel Operations"
        CreateRepo["create_repo(name, repo_type='kernel')"]
        UploadFile["upload_file(path, repo_id, repo_type='kernel')"]
        UploadFolder["upload_folder(folder, repo_id, repo_type='kernel')"]
        KernelInfo["kernel_info(repo_id)"]
        ListFiles["list_repo_files(repo_id, repo_type='kernel')"]
        DownloadFile["hf_hub_download(repo_id, filename, repo_type='kernel')"]
        SnapshotDownload["snapshot_download(repo_id, repo_type='kernel')"]
    end

    User --> HfApi
    HfApi --> Hub

    HfApi -- "Create Kernel Repo" --> CreateRepo
    HfApi -- "Upload Single File" --> UploadFile
    HfApi -- "Upload Folder" --> UploadFolder
    HfApi -- "Get Kernel Info" --> KernelInfo
    HfApi -- "List Files" --> ListFiles
    HfApi -- "Download File" --> DownloadFile
    HfApi -- "Download Snapshot" --> SnapshotDownload

    CreateRepo -->|"Returns RepoUrl"| User
    UploadFile -->|"Returns CommitInfo"| User
    UploadFolder -->|"Returns CommitInfo"| User
    KernelInfo -->|"Returns KernelInfo object"| User
    ListFiles -->|"Returns list of filenames"| User
    DownloadFile -->|"Returns local file path"| User
    SnapshotDownload -->|"Returns local folder path"| User
```

Sources: [tests/test_kernels.py:59-169]()

## Framework Comparison

### Serialization Formats

| Framework | Format | File Name(s) | Safety | Size Efficiency |
|-----------|--------|--------------|--------|-----------------|
| PyTorch | Safetensors | `model.safetensors` | ✓ Secure | High |
| PyTorch (fallback) | Pickle | `pytorch_model.bin` | ⚠ Unsafe code execution | Medium |
| Keras | SavedModel | Directory with `saved_model.pb` | ✓ Secure | Low (includes graph) |
| FastAI | Pickle | `model.pkl` | ⚠ Unsafe code execution | Medium |

### Integration Pattern Comparison

```mermaid
graph TB
    subgraph "Mixin Pattern (PyTorch, Keras)"
        UserClass1["class MyModel(nn.Module,<br/>PyTorchModelHubMixin)"]
        Methods1["Inherits: save_pretrained(),<br/>from_pretrained(), push_to_hub()"]
        Implements1["Implements: _save_pretrained(),<br/>_from_pretrained()"]
        
        UserClass1 --> Methods1
        Methods1 --> Implements1
    end
    
    subgraph "Helper Function Pattern (FastAI)"
        UserClass2["class MyLearner(fastai.Learner)"]
        DirectCall["Direct calls:<br/>push_to_hub_fastai(learner),<br/>from_pretrained_fastai(repo_id)"]
        NoInheritance["No inheritance required"]
        
        UserClass2 --> DirectCall
    end
    
    style UserClass1 fill:#e1f5ff
    style UserClass2 fill:#ffe1e1
```

**Mixin Advantages:**
- Single class provides all Hub operations
- Automatic config handling
- Model card generation built-in
- Type hints and IDE autocomplete

**Helper Function Advantages:**
- No modification of existing class hierarchy
- Simpler for frameworks with complex base classes
- Explicit control over each operation
- Easier to add to existing codebases

Sources: [src/huggingface_hub/hub_mixin.py:66-70](), [src/huggingface_hub/keras_mixin.py:417-498](), [src/huggingface_hub/fastai_utils.py:236-411]()

## Extending for New Frameworks

To integrate a new framework, choose between patterns based on these criteria:

| Consideration | Use Mixin | Use Helper Functions |
|---------------|-----------|---------------------|
| Framework has simple base class | ✓ | |
| Need automatic config management | ✓ | |
| Framework uses pickle serialization | | ✓ |
| Complex serialization requirements | | ✓ |
| Want unified API with other frameworks | ✓ | |
| Need version compatibility checks | | ✓ |

### Mixin Extension Template

For mixin-based integration, inherit from `ModelHubMixin` and implement:

1.  `_save_pretrained(save_directory: Path)` - Serialize model weights [src/huggingface_hub/hub_mixin.py:132-134]()
2.  `_from_pretrained(...)` - Deserialize and instantiate model [src/huggingface_hub/hub_mixin.py:137-149]()
3.  (Optional) Override `__init_subclass__` for framework-specific tags [src/huggingface_hub/hub_mixin.py:763-767]()

Example structure:
```python
class MyFrameworkModelHubMixin(ModelHubMixin):
    def _save_pretrained(self, save_directory: Path) -> None:
        # Save weights to save_directory
        pass
    
    @classmethod
    def _from_pretrained(cls, model_id: str, ..., **model_kwargs):
        # Load weights and return instantiated model
        pass
```

### Helper Function Extension Template

For helper function integration, implement:

1.  `push_to_hub_<framework>(model, repo_id, ...)` - Upload model [src/huggingface_hub/fastai_utils.py:236-329]()
2.  `from_pretrained_<framework>(repo_id, ...)` - Download and load model [src/huggingface_hub/fastai_utils.py:331-411]()
3.  Version checking functions if using pickle [src/huggingface_hub/fastai_utils.py:25-165]()
4.  Model card generation [src/huggingface_hub/fastai_utils.py:167-235]()

Example structure:
```python
def push_to_hub_myframework(model, repo_id: str, **kwargs):
    with TemporaryDirectory() as tmpdir:
        # Save model files
        # Create README.md
        # Upload with api.upload_folder()
        pass

def from_pretrained_myframework(repo_id: str, **kwargs):
    # Download with snapshot_download()
    # Load model files
    # Return model instance
    pass
```

Sources: [src/huggingface_hub/hub_mixin.py:76-715](), [src/huggingface_hub/fastai_utils.py:1-411](), [docs/source/en/guides/integrations.md:117-239]()

---

# Page: Tensor Serialization

# Tensor Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/package_reference/serialization.md](docs/source/en/package_reference/serialization.md)
- [docs/source/ko/package_reference/serialization.md](docs/source/ko/package_reference/serialization.md)
- [src/huggingface_hub/serialization/__init__.py](src/huggingface_hub/serialization/__init__.py)
- [src/huggingface_hub/serialization/_base.py](src/huggingface_hub/serialization/_base.py)
- [src/huggingface_hub/serialization/_torch.py](src/huggingface_hub/serialization/_torch.py)
- [src/huggingface_hub/utils/_safetensors.py](src/huggingface_hub/utils/_safetensors.py)
- [tests/test_serialization.py](tests/test_serialization.py)

</details>



This page details the `huggingface_hub.serialization` module, which provides utilities for saving and loading ML model weights in a standardized way. The primary focus is on PyTorch models, including functionalities for sharding state dictionaries, handling shared tensors, and managing safetensors metadata.

## State Dictionary Sharding

The core mechanism for handling large models is sharding the state dictionary. This involves splitting a model's parameters into multiple files, each below a specified maximum size. This is crucial for models that exceed typical file size limits or for efficient loading of subsets of a model.

### `split_state_dict_into_shards_factory`

This is the generic factory function for splitting a state dictionary into shards. It is framework-agnostic and requires specific functions to determine tensor storage size and ID.

The sharding process iterates through the `state_dict` keys. Tensors are added to the current shard until its size approaches `max_shard_size`. If a tensor itself is larger than `max_shard_size`, it will form its own shard. Tensors sharing the same underlying storage are grouped into the same shard to maintain data integrity and avoid duplication.

```mermaid
graph TD
    A["`split_state_dict_into_shards_factory(state_dict, get_storage_size, filename_pattern, get_storage_id, max_shard_size)`"] --> B{Iterate `state_dict`};
    B --> C{Is tensor a string?};
    C -- Yes --> D["Log info: 'Skipping tensor as it is a string'"];
    C -- No --> E{Get `storage_id`};
    E --> F{Is `storage_id` present and already seen?};
    F -- Yes --> G["Add tensor key to `storage_id_to_tensors` list"];
    F -- No --> H{Compute `tensor_size`};
    H --> I{Is `tensor_size` > `max_shard_size`?};
    I -- Yes --> J["Add `{key: tensor}` as a new shard to `shard_list`"];
    I -- No --> K{Is `current_shard_size` + `tensor_size` > `max_shard_size`?};
    K -- Yes --> L["Add `current_shard` to `shard_list`; Reset `current_shard` and `current_shard_size`"];
    K -- No --> M["Add `{key: tensor}` to `current_shard`; Update `current_shard_size`"];
    J --> N{Update `total_size`};
    M --> N;
    L --> M;
    G --> B;
    N --> B;
    B -- End of `state_dict` --> O{Add last `current_shard` if not empty};
    O --> P{Handle shared storage tensors};
    P --> Q{Determine `nb_shards`};
    Q --> R{If `nb_shards` == 1};
    R -- Yes --> S["Return `StateDictSplit` (single file)"];
    R -- No --> T["Generate sharded filenames and `StateDictSplit`"];
```
**Diagram: `split_state_dict_into_shards_factory` Data Flow**
Sources: [src/huggingface_hub/serialization/_base.py:50-161]()

The `StateDictSplit` dataclass encapsulates the result of the sharding process, providing:
*   `is_sharded`: A boolean indicating if the state dictionary was split into multiple files.
*   `metadata`: A dictionary containing overall metadata, such as `total_size`.
*   `filename_to_tensors`: A mapping from shard filename to a list of tensor names contained within that shard.
*   `tensor_to_filename`: A mapping from tensor name to the filename of the shard it belongs to.

Sources: [src/huggingface_hub/serialization/_base.py:39-48]()

### `split_torch_state_dict_into_shards`

This function is a PyTorch-specific wrapper around `split_state_dict_into_shards_factory`. It provides the necessary PyTorch-specific implementations for `get_storage_size` and `get_storage_id`.

*   `get_torch_storage_size`: Calculates the size of a PyTorch tensor in bytes. This accounts for the tensor's data type and shape. [src/huggingface_hub/serialization/_torch.py:290-300]()
*   `get_torch_storage_id`: Returns a unique identifier for a tensor's underlying storage. This is crucial for identifying shared tensors in PyTorch. [src/huggingface_hub/serialization/_torch.py:303-320]()

Sources: [src/huggingface_hub/serialization/_torch.py:323-350]()

## PyTorch Helpers

The `huggingface_hub.serialization._torch` module provides specific utilities for PyTorch models and state dictionaries.

### `save_torch_model`

This function saves a `torch.nn.Module` to disk. It internally calls `save_torch_state_dict` after extracting the model's state dictionary. It handles:
*   Sharding based on `max_shard_size`.
*   Safe serialization (safetensors) by default, with an option for pickle.
*   Handling of shared tensors, allowing specific tensors to be discarded to avoid redundant saving.
*   Cleaning the `save_directory` before saving.

Sources: [src/huggingface_hub/serialization/_torch.py:47-138]()

### `save_torch_state_dict`

This function saves a PyTorch state dictionary to disk. It is the core saving utility for PyTorch.

```mermaid
graph TD
    A["`save_torch_state_dict(state_dict, save_directory, ...)`"] --> B{Initialize `save_directory`};
    B --> C{Clean `save_directory`};
    C --> D{Call `split_torch_state_dict_into_shards`};
    D --> E{Process `StateDictSplit`};
    E --> F{If `is_sharded`};
    F -- Yes --> G["Write index file (`.index.json`)"];
    F -- No --> H["Determine single filename"];
    G --> I{Iterate `filename_to_tensors`};
    H --> I;
    I --> J{For each shard/file};
    J --> K{Extract tensors for current shard};
    K --> L{Handle `shared_tensors_to_discard`};
    L --> M{Prepare `metadata` for safetensors};
    M --> N{If `safe_serialization`};
    N -- Yes --> O["Save shard as `.safetensors`"];
    N -- No --> P["Save shard as `.bin` (pickle)"];
    O --> Q{Log saved file};
    P --> Q;
    Q --> J;
    J -- All shards saved --> R["Function returns"];
```
**Diagram: `save_torch_state_dict` Process Flow**
Sources: [src/huggingface_hub/serialization/_torch.py:141-287]()

Key parameters and their roles:
*   `state_dict`: The dictionary of tensor names to tensors to be saved.
*   `save_directory`: The path where the model will be saved.
*   `filename_pattern`: A format string for shard filenames (e.g., `"model{suffix}.safetensors"`).
*   `max_shard_size`: The maximum size for each shard.
*   `metadata`: Additional metadata to store in the safetensors file.
*   `safe_serialization`: Boolean, `True` to save as safetensors (recommended), `False` for pickle.
*   `shared_tensors_to_discard`: A list of tensor names that are duplicates due to sharing and should not be saved multiple times.

Sources: [src/huggingface_hub/serialization/_torch.py:141-152]()

### `load_torch_model`

This function loads a PyTorch model from a directory. It handles both sharded and non-sharded checkpoints, supporting both safetensors and pickle formats. It reconstructs the full state dictionary and loads it into the provided model.

Sources: [src/huggingface_hub/serialization/_torch.py:700-740]()

### `load_state_dict_from_file`

A lower-level helper to load a state dictionary from a single file, supporting both safetensors and pickle formats. It detects the file type based on its extension.

Sources: [src/huggingface_hub/serialization/_torch.py:670-697]()

## Safetensors Metadata Handling and Shard Naming Conventions

### Safetensors Metadata

When saving with `safe_serialization=True`, `huggingface_hub` leverages the `safetensors` library. Safetensors files can embed metadata. The `save_torch_state_dict` function populates this metadata with information about discarded shared tensors, if any. This helps in understanding the original tensor sharing structure, even if not fully recoverable from the metadata alone.

The `_safetensors.py` module defines dataclasses for handling safetensors metadata:
*   `TensorInfo`: Stores details about a single tensor (dtype, shape, data offsets, parameter count). [src/huggingface_hub/utils/_safetensors.py:13-41]()
*   `SafetensorsFileMetadata`: Aggregates metadata and tensor information for a single safetensors file. [src/huggingface_hub/utils/_safetensors.py:44-71]()
*   `SafetensorsRepoMetadata`: Represents metadata for an entire repository, potentially spanning multiple safetensors files (sharded models). [src/huggingface_hub/utils/_safetensors.py:74-111]()

### Shard Naming Conventions

The `filename_pattern` parameter in `save_torch_state_dict` and `split_state_dict_into_shards_factory` dictates the naming convention for shards.
*   For a single shard, the `suffix` in the pattern is an empty string. For example, if `filename_pattern` is `"model{suffix}.safetensors"`, the file will be named `model.safetensors`.
*   For multiple shards, the `suffix` follows the format `"-XXXXX-of-YYYYY"`, where `XXXXX` is the current shard number (zero-padded) and `YYYYY` is the total number of shards (zero-padded). For example, `model-00001-of-00003.safetensors`.
*   An index file, typically named `model.safetensors.index.json` or `pytorch_model.bin.index.json`, is created in the `save_directory` when sharding occurs. This JSON file maps tensor names to their respective shard filenames and contains overall metadata.

Sources: [src/huggingface_hub/serialization/_base.py:163-180](), [src/huggingface_hub/serialization/_torch.py:259-269]()

---

# Page: Repository Cards and Metadata

# Repository Cards and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/repocard.py](src/huggingface_hub/repocard.py)
- [src/huggingface_hub/repocard_data.py](src/huggingface_hub/repocard_data.py)
- [tests/test_repocard.py](tests/test_repocard.py)
- [tests/test_repocard_data.py](tests/test_repocard_data.py)

</details>



Repository cards are structured README.md files that contain both metadata (YAML front matter) and documentation (Markdown body). They provide essential information about models, datasets, and spaces on the Hugging Face Hub, including configuration, evaluation results, licensing, and usage instructions. This page documents the card system for creating, loading, validating, and publishing repository documentation.

For programmatic repository operations beyond cards (creating repos, uploading files, managing access), see [Repository Operations](#2.1). For ML framework integrations that automatically generate cards, see [ML Framework Integration](#5).

## Card Classes and Structure

The repository card system is organized around a base `RepoCard` class with specialized subclasses for different repository types. Each card consists of two parts: a YAML metadata block delimited by `---` markers and a Markdown content body.

```mermaid
classDiagram
    class RepoCard {
        +CardData data
        +str text
        +str content
        +card_data_class
        +default_template_path
        +str repo_type
        +__init__(content, ignore_metadata_errors)
        +load(repo_id_or_path, repo_type, token)
        +save(filepath)
        +validate(repo_type)
        +push_to_hub(repo_id, token, repo_type)
        +from_template(card_data, template_path)
    }
    
    class ModelCard {
        +ModelCardData data
        +card_data_class = ModelCardData
        +repo_type = "model"
        +from_template(card_data, template_path)
    }
    
    class DatasetCard {
        +DatasetCardData data
        +card_data_class = DatasetCardData
        +repo_type = "dataset"
        +from_template(card_data, template_path)
    }
    
    class SpaceCard {
        +SpaceCardData data
        +card_data_class = SpaceCardData
        +repo_type = "space"
    }
    
    RepoCard <|-- ModelCard
    RepoCard <|-- DatasetCard
    RepoCard <|-- SpaceCard
```

**Sources:** [src/huggingface_hub/repocard.py:37-41](), [src/huggingface_hub/repocard.py:333-336](), [src/huggingface_hub/repocard.py:414-417](), [src/huggingface_hub/repocard.py:479-482]()

### Card Content Structure

Each repository card has a structured format with metadata and content clearly separated:

```mermaid
graph TD
    Card["RepoCard"] --> YAML["YAML Metadata Block"]
    Card --> Body["Markdown Body"]
    
    YAML --> Delimiter1["--- (start delimiter)"]
    YAML --> Meta["CardData object<br/>language, license,<br/>tags, etc."]
    YAML --> Delimiter2["--- (end delimiter)"]
    
    Body --> Text["Free-form Markdown<br/>Documentation<br/>Examples<br/>Usage"]
    
    Meta --> Parse["REGEX_YAML_BLOCK<br/>regex parser"]
    Parse --> Dict["Python dict"]
    Dict --> CardDataClass["CardData subclass<br/>initialization"]
```

The `REGEX_YAML_BLOCK` pattern `^(\s*---(?:\r\n|\r|\n))([\S\s]*?)((?:\r\n|\r|\n)---[ \t]*(\r\n|\n|$))` extracts the metadata block from card content. The card's `content` property dynamically reconstructs the full file by combining `data.to_yaml()` and `text`.

**Sources:** [src/huggingface_hub/repocard.py:34](), [src/huggingface_hub/repocard.py:79-111]()

### RepoCard Base Class

The `RepoCard` class provides the foundation for all card types:

| Method | Purpose |
|--------|---------|
| `__init__(content, ignore_metadata_errors)` | Parse card content string into data and text |
| `load(repo_id_or_path, repo_type, token)` | Load card from Hub or local file path |
| `save(filepath)` | Write card to local file, preserving line endings |
| `validate(repo_type)` | Validate metadata against Hub schema |
| `push_to_hub(repo_id, token, repo_type, ...)` | Upload card to repository |
| `from_template(card_data, template_path, **kwargs)` | Generate card from Jinja2 template |

The `content` property setter automatically parses the YAML front matter and Markdown body, creating the appropriate `CardData` instance. Line ending detection via `_detect_line_ending()` preserves newline style (LF, CRLF, or CR) to avoid creating large diffs when saving.

**Sources:** [src/huggingface_hub/repocard.py:37-111](), [src/huggingface_hub/repocard.py:115-133](), [src/huggingface_hub/repocard.py:135-181]()

### ModelCard Specifics

`ModelCard` extends `RepoCard` for model repositories, with `ModelCardData` as its metadata class. It includes special handling for evaluation results through the `model-index` metadata field.

The default template is located at [src/huggingface_hub/templates/modelcard_template.md]().

**Sources:** [src/huggingface_hub/repocard.py:333-336](), [src/huggingface_hub/repocard.py:29]()

### DatasetCard Specifics

`DatasetCard` uses `DatasetCardData` for dataset-specific metadata fields.

The default template is at [src/huggingface_hub/templates/datasetcard_template.md]().

**Sources:** [src/huggingface_hub/repocard.py:414-417](), [src/huggingface_hub/repocard.py:30]()

### SpaceCard Specifics

`SpaceCard` uses `SpaceCardData` for Spaces configuration.

**Sources:** [src/huggingface_hub/repocard.py:479-482]()

## Metadata Data Classes

Metadata is structured using dataclass-based classes that provide dict-like behavior for flexibility while maintaining type safety.

```mermaid
classDiagram
    class CardData {
        +to_dict() dict
        +to_yaml(line_break, original_order) str
        +get(key, default) Any
        +pop(key, default) Any
        +__getitem__(key) Any
        +__setitem__(key, value)
        +__contains__(key) bool
        -_to_dict(data_dict)
    }
    
    class ModelCardData {
        +str base_model
        +list datasets
        +list~EvalResult~ eval_results
        +str language
        +str library_name
        +str license
        +list metrics
        +str model_name
        +str pipeline_tag
        +list tags
        -_to_dict(data_dict)
    }
    
    class DatasetCardData {
        +str annotations_creators
        +str language_creators
        +str language
        +str license
        +str multilinguality
        +str size_categories
        +str task_categories
        +dict train_eval_index
        +str pretty_name
        -_to_dict(data_dict)
    }
    
    class SpaceCardData {
        +str title
        +str sdk
        +str sdk_version
        +str app_file
        +int app_port
        +str license
        +list models
        +list datasets
        +list tags
    }
    
    class EvalResult {
        +str task_type
        +str dataset_type
        +str dataset_name
        +str metric_type
        +Any metric_value
        +str task_name
        +str dataset_config
        +str dataset_split
        +bool verified
        +str source_name
        +str source_url
        +unique_identifier tuple
        +is_equal_except_value(other) bool
    }
    
    CardData <|-- ModelCardData
    CardData <|-- DatasetCardData
    CardData <|-- SpaceCardData
    ModelCardData --> EvalResult
```

**Sources:** [src/huggingface_hub/repocard_data.py:12-162](), [src/huggingface_hub/repocard_data.py:164-246](), [src/huggingface_hub/repocard_data.py:265-392](), [src/huggingface_hub/repocard_data.py:394-472](), [src/huggingface_hub/repocard_data.py:474-552]()

### CardData Base Class

`CardData` behaves like a dictionary while maintaining structure. The `to_dict()` method removes `None` values at the top level and calls `_to_dict()` for subclass-specific transformations. The `to_yaml()` method uses `yaml_dump()` from utils and preserves field order if `original_order` is provided.

**Sources:** [src/huggingface_hub/repocard_data.py:164-246]()

### ModelCardData and Evaluation Results

`ModelCardData` includes special handling for evaluation results:

```mermaid
graph LR
    ModelCardData["ModelCardData"] --> EvalResults["eval_results<br/>list[EvalResult]"]
    ModelCardData --> ModelName["model_name<br/>str"]
    
    EvalResults --> ToDictTransform["_to_dict()<br/>transformation"]
    ModelName --> ToDictTransform
    
    ToDictTransform --> ModelIndex["model-index<br/>(YAML field)"]
    
    ModelIndex --> Structure["list[dict]<br/>name: model_name<br/>results: [...]"]
    
    EvalResult["EvalResult"] --> TaskInfo["task_type<br/>dataset_type<br/>metric_type<br/>metric_value"]
    EvalResult --> Optional["Optional fields<br/>verified<br/>source_name<br/>source_url"]
```

The `eval_results` field stores evaluation data as `EvalResult` objects but exports to the `model-index` format in YAML through `eval_results_to_model_index()`. When loading, `model_index_to_eval_results()` converts the YAML structure back to `EvalResult` objects.

**Sources:** [src/huggingface_hub/repocard_data.py:265-392](), [src/huggingface_hub/repocard_data.py:555-676]()

### EvalResult Structure

`EvalResult` represents a single evaluation metric. The `unique_identifier` property returns a tuple that uniquely identifies an evaluation. The `is_equal_except_value()` method checks if two results represent the same metric but with a different value.

**Sources:** [src/huggingface_hub/repocard_data.py:12-162]()

## Loading and Saving Cards

```mermaid
graph TB
    subgraph "Load Operations"
        LoadInput["Input:<br/>repo_id or file path"]
        LoadInput --> CheckPath{"Is file path?"}
        CheckPath -->|Yes| LoadFile["Load from<br/>local file"]
        CheckPath -->|No| LoadHub["hf_hub_download()<br/>REPOCARD_NAME"]
        LoadHub --> LoadFile
        LoadFile --> Parse["Parse content:<br/>REGEX_YAML_BLOCK"]
        Parse --> CreateCard["RepoCard(content)"]
    end
    
    subgraph "Save Operations"
        SaveInput["RepoCard instance"]
        SaveInput --> DetectLineEnding["_detect_line_ending()<br/>preserve \\n or \\r\\n"]
        DetectLineEnding --> WriteFile["Write to file<br/>with newline=''"]
    end
    
    subgraph "Push Operations"
        PushInput["card.push_to_hub()"]
        PushInput --> Validate["validate()<br/>POST /api/validate-yaml"]
        Validate --> TempFile["SoftTemporaryDirectory"]
        TempFile --> Upload["upload_file()<br/>README.md"]
    end
```

**Sources:** [src/huggingface_hub/repocard.py:115-133](), [src/huggingface_hub/repocard.py:135-181]()

### Loading Cards from Hub or Files

The `load()` class method handles both local files and Hub repositories. The loading process involves checking if the input is a file path, downloading the README.md if it's a Hub repo, reading the file content, and then passing it to `RepoCard.__init__()` for parsing.

**Sources:** [src/huggingface_hub/repocard.py:135-181]()

### Saving Cards Locally

The `save()` method writes cards to disk while preserving line endings. The `_detect_line_ending()` function analyzes content to determine if it uses LF (`\n`), CRLF (`\r\n`), or CR (`\r`). The file is opened with `newline=""` to prevent Python from modifying line endings.

**Sources:** [src/huggingface_hub/repocard.py:115-133]()

### Validating and Publishing Cards

Cards are validated against Hub schemas before publishing. The `validate()` method constructs a request body and POSTs it to the Hub's validation API. `push_to_hub()` first validates the card, then creates a temporary file and uses `upload_file()` to upload README.md.

**Sources:** [src/huggingface_hub/repocard.py:189-225](), [src/huggingface_hub/repocard.py:226-287]()

## Template-Based Card Generation

Cards can be generated from Jinja2 templates with dynamic content:

```mermaid
graph LR
    Input["CardData + kwargs"] --> Template["Jinja2 Template"]
    Template --> TemplatePath["template_path or<br/>default_template_path"]
    
    CardData["CardData.to_dict()"] --> MergeKwargs["Merge with kwargs<br/>(kwargs take priority)"]
    MergeKwargs --> Render["template.render()"]
    
    Render --> Content["Rendered content<br/>with metadata"]
    Content --> CreateCard["RepoCard(content)"]
```

**Sources:** [src/huggingface_hub/repocard.py:289-331]()

### Using from_template

The `from_template()` class method generates cards. The process involves converting `card_data` to a dictionary and merging it with `template_kwargs`, loading the template from a path or string, rendering the template with the merged variables, and returning a new card instance.

**Sources:** [src/huggingface_hub/repocard.py:289-331]()

### Default Templates

Default templates are stored in [src/huggingface_hub/templates/]() and include `modelcard_template.md` and `datasetcard_template.md`. These templates use Jinja2 syntax and have access to `card_data` (as a YAML string) and all `CardData` fields as variables, plus any additional keyword arguments passed to `from_template()`.

**Sources:** [src/huggingface_hub/repocard.py:29-30]()

## Metadata Management Functions

The module provides standalone functions for metadata operations without full card loading:

```mermaid
graph TB
    subgraph "metadata_load"
        LoadPath["Path to README.md"] --> ReadContent["Read file content"]
        ReadContent --> Extract["REGEX_YAML_BLOCK.search()"]
        Extract --> ParseYAML["yaml.safe_load()"]
        ParseYAML --> ReturnDict["Return dict or None"]
    end
    
    subgraph "metadata_save"
        SavePath["Path + data dict"] --> DetectNL["Detect line breaks"]
        DetectNL --> DumpYAML["yaml_dump(data)"]
        DumpYAML --> ReplaceBlock["Replace YAML block<br/>or prepend"]
        ReplaceBlock --> WriteFile["Write with preserved<br/>line endings"]
    end
    
    subgraph "metadata_update"
        UpdateRepo["repo_id + metadata"] --> LoadCard["Load or create card"]
        LoadCard --> MergeData["Merge metadata<br/>handle eval_results"]
        MergeData --> PushCard["card.push_to_hub()"]
    end
```

**Sources:** [src/huggingface_hub/repocard.py:506-549](), [src/huggingface_hub/repocard.py:679-826]()

### metadata_load and metadata_save

`metadata_load()` extracts the YAML block using regex and parses it with `yaml.safe_load()`. It returns `None` if no metadata block is found or if the block is empty. `metadata_save()` preserves existing content while replacing or adding the YAML block. It detects line endings from the existing file and uses them when writing.

**Sources:** [src/huggingface_hub/repocard.py:506-549]()

### metadata_update

`metadata_update()` modifies metadata in a Hub repository. It loads an existing card or creates a new one, merges the provided metadata (with special handling for `model-index`), and then pushes the updated card to the Hub.

**Sources:** [src/huggingface_hub/repocard.py:679-826]()

### metadata_eval_result

This is a convenience wrapper around creating an `EvalResult` and converting it to model-index format with `eval_results_to_model_index()`.

**Sources:** [src/huggingface_hub/repocard.py:551-676]()

## Evaluation Results and Model Index

The model-index system connects model cards to leaderboards like Papers With Code. For details, see [Evaluation Results and model-index](#6.2).

```mermaid
graph TB
    subgraph "EvalResult Objects (Python)"
        ER1["EvalResult<br/>task: text-classification<br/>dataset: glue<br/>metric: accuracy=0.95"]
        ER2["EvalResult<br/>task: text-classification<br/>dataset: glue<br/>metric: f1=0.93"]
        ModelName["model_name: 'my-model'"]
    end
    
    subgraph "Transformation"
        ToModelIndex["eval_results_to_model_index()"]
        FromModelIndex["model_index_to_eval_results()"]
    end
    
    subgraph "model-index Format (YAML)"
        MI["model-index:<br/>- name: my-model<br/>  results:<br/>  - task: {...}<br/>    dataset: {...}<br/>    metrics: [{...}, {...}]"]
    end
    
    ER1 --> ToModelIndex
    ER2 --> ToModelIndex
    ModelName --> ToModelIndex
    ToModelIndex --> MI
    MI --> FromModelIndex
    FromModelIndex --> ER1
    FromModelIndex --> ER2
```

**Sources:** [src/huggingface_hub/repocard_data.py:555-676]()

### Converting Between Formats

The conversion functions `eval_results_to_model_index()` and `model_index_to_eval_results()` handle the transformation between Python `EvalResult` objects and the YAML `model-index` structure. This includes flattening/unflattening nested structures, mapping field names, and preserving optional fields.

**Sources:** [src/huggingface_hub/repocard_data.py:555-676]()

### Evaluation Result Deduplication

When updating cards with new evaluation results, the system checks for duplicates using `is_equal_except_value()`. This method compares all fields except `metric_value` and `verify_token` to allow updating metric values while preventing accidental duplicates.

**Sources:** [src/huggingface_hub/repocard.py:790-806](), [src/huggingface_hub/repocard_data.py:145-156]()

## Error Handling and Edge Cases

### Metadata Parsing Errors

When `ignore_metadata_errors=False` (default), parsing errors raise exceptions, for example, if the metadata block is not a dictionary or if the `model-index` is invalid. With `ignore_metadata_errors=True`, errors are logged as warnings, and problematic fields are skipped.

**Sources:** [src/huggingface_hub/repocard.py:42-111]()

### Missing Cards

When updating metadata on a repository without a `README.md`, for models and datasets, a default card is created. However, for spaces, a `ValueError` is raised because Spaces are expected to have an SDK-specific `README.md` generated by the Hub.

**Sources:** [src/huggingface_hub/repocard.py:762-770]()

### Line Ending Preservation

The system detects and preserves line endings to avoid large diffs. The `_detect_line_ending()` function analyzes content to determine the line ending style (LF, CRLF, or CR). Files are opened with `newline=""` to prevent Python from normalizing line endings, and the detected line break is used when writing YAML via `yaml_dump(line_break=line_break)`.

**Sources:** [src/huggingface_hub/repocard.py:80-83]()

---

# Page: Card Templates and Rendering

# Card Templates and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_repocard_examples.yaml](.github/workflows/build_repocard_examples.yaml)
- [.github/workflows/check-installers.yml](.github/workflows/check-installers.yml)
- [.github/workflows/model_card_consistency_reminder.yml](.github/workflows/model_card_consistency_reminder.yml)
- [.github/workflows/update-hardware-flavors.yaml](.github/workflows/update-hardware-flavors.yaml)
- [src/huggingface_hub/templates/datasetcard_template.md](src/huggingface_hub/templates/datasetcard_template.md)
- [src/huggingface_hub/templates/modelcard_template.md](src/huggingface_hub/templates/modelcard_template.md)
- [tests/fixtures/cards/sample_datasetcard_simple.md](tests/fixtures/cards/sample_datasetcard_simple.md)
- [utils/push_repocard_examples.py](utils/push_repocard_examples.py)

</details>



This page details the use of Jinja2 templates for generating Model Cards and Dataset Cards within the `huggingface_hub` library. It covers the structure of these templates, how they are rendered using `from_template` methods, and the automated workflow for building and pushing example cards to the Hugging Face Hub.

## Jinja2 Templates for Repository Cards

Hugging Face Hub repository cards (Model Cards, Dataset Cards, Space Cards) are Markdown files that contain structured metadata at the top, followed by free-form Markdown content. The `huggingface_hub` library leverages Jinja2 templating to facilitate the creation and rendering of these cards, ensuring consistency and ease of use.

The core idea is that a template defines the standard sections and placeholders for information relevant to a model or dataset. Users can then provide data to these placeholders, and the Jinja2 engine renders the final Markdown file.

### Model Card Template

The default template for Model Cards is located at `src/huggingface_hub/templates/modelcard_template.md`(). This template includes a YAML front matter section for structured metadata (e.g., `language`, `license`, `tags`) and various Markdown sections for describing the model, its uses, biases, training details, evaluation, and more.

The template uses Jinja2 syntax for placeholders, such as `{{ model_id | default("Model ID", true) }}`. This means that if a `model_id` variable is provided during rendering, its value will be inserted. Otherwise, the default string "Model ID" will be used. The `true` argument ensures that the default value is always rendered, even if the variable is explicitly set to `None`.

An example of the template structure:
```markdown
---
{{ card_data }}
---

# Model Card for {{ model_id | default("Model ID", true) }}

<!-- Provide a quick summary of what the model is/does. -->

{{ model_summary | default("", true) }}

## Model Details

### Model Description

{{ model_description | default("", true) }}

- **Developed by:** {{ developers | default("[More Information Needed]", true)}}
- **Funded by [optional]:** {{ funded_by | default("[More Information Needed]", true)}}
...
```
The `{{ card_data }}` placeholder is specifically designed to inject the YAML front matter, which is typically a JSON string representing the `CardData` object.

Sources:
- [src/huggingface_hub/templates/modelcard_template.md]()

### Dataset Card Template

Similarly, the default template for Dataset Cards is found at `src/huggingface_hub/templates/datasetcard_template.md`(). This template is structured to capture information specific to datasets, such as curation rationale, source data, annotations, and dataset structure.

The Jinja2 syntax is identical to the Model Card template, allowing for dynamic content insertion and default values.

```markdown
---
{{ card_data }}
---

# Dataset Card for {{ pretty_name | default("Dataset Name", true) }}

<!-- Provide a quick summary of the dataset. -->

{{ dataset_summary | default("", true) }}

## Dataset Details

### Dataset Description

{{ dataset_description | default("", true) }}

- **Curated by:** {{ curators | default("[More Information Needed]", true)}}
- **Funded by [optional]:** {{ funded_by | default("[More Information Needed]", true)}}
...
```

Sources:
- [src/huggingface_hub/templates/datasetcard_template.md]()

## Rendering Cards with `from_template`

The `huggingface_hub` library provides convenient methods to render these Jinja2 templates into actual Markdown card content. The `ModelCard` and `DatasetCard` classes offer a `from_template` class method for this purpose.

### `ModelCard.from_template`

The `ModelCard.from_template` method allows users to create a `ModelCard` instance by providing keyword arguments that correspond to the placeholders in the `modelcard_template.md`.

```python
from huggingface_hub import ModelCard

# Example of rendering a ModelCard from a template
card = ModelCard.from_template(
    model_id="my-awesome-model",
    model_summary="This is a summary of my awesome model.",
    developers="Hugging Face Team",
    license="apache-2.0",
)
print(card.content)
```

Internally, this method reads the default template file (`ModelCard.default_template_path` points to `src/huggingface_hub/templates/modelcard_template.md`()), initializes a Jinja2 `Template` object, and then calls its `render` method with the provided arguments. The `card_data` argument is automatically populated from the `CardData` object associated with the `ModelCard` instance.

Sources:
- [src/huggingface_hub/templates/modelcard_template.md:51]()
- [utils/push_repocard_examples.py:50-57]()

### `DatasetCard.from_template`

Similarly, `DatasetCard.from_template` works for Dataset Cards.

```python
from huggingface_hub import DatasetCard

# Example of rendering a DatasetCard from a template
card = DatasetCard.from_template(
    pretty_name="My Awesome Dataset",
    dataset_summary="A summary of my awesome dataset.",
    curators="Data Curation Team",
    license="cc-by-4.0",
)
print(card.content)
```

This method reads the default dataset template file (`DatasetCard.default_template_path` points to `src/huggingface_hub/templates/datasetcard_template.md`()), creates a Jinja2 `Template`, and renders it with the provided data.

Sources:
- [src/huggingface_hub/templates/datasetcard_template.md:81]()
- [utils/push_repocard_examples.py:81-88]()

## Repocard Example Build Workflow

The `huggingface_hub` project includes an automated workflow to build and push example Model Cards and Dataset Cards to the Hugging Face Hub. This ensures that up-to-date examples, generated from the latest templates, are always available for users to reference.

### Workflow Trigger

The workflow, defined in `.github/workflows/build_repocard_examples.yaml`(), is triggered on `push` events to the `main` branch. This means any changes to the templates or the generation script will automatically update the examples on the Hub.

Sources:
- [.github/workflows/build_repocard_examples.yaml:4-7]()

### Workflow Steps

The `build` job in the workflow performs the following steps:

1.  **Checkout repository**: Clones the `huggingface_hub` repository.
2.  **Set up Python**: Configures a Python 3.13 environment.
3.  **Install dependencies**: Installs `pip`, `huggingface_hub`, and `Jinja2`.
    ```bash
    pip install --upgrade pip
    pip install .
    pip install Jinja2
    ```
    Sources:
    - [.github/workflows/build_repocard_examples.yaml:23-27]()
4.  **Push cards**: Executes the `utils/push_repocard_examples.py` script.
    ```bash
    python utils/push_repocard_examples.py
    ```
    Sources:
    - [.github/workflows/build_repocard_examples.yaml:30]()

### `push_repocard_examples.py` Script

The `utils/push_repocard_examples.py` script is responsible for generating and uploading the example cards.

#### `check_can_push`
Before attempting to push, the script calls `check_can_push()` [utils/push_repocard_examples.py:31](). This function verifies that the authenticated user (via `HF_TOKEN` environment variable, which is set in the GitHub Actions workflow [utils/push_repocard_examples.py:9]()) has access to the `templates` organization on the Hugging Face Hub. If not, the script exits.

Sources:
- [utils/push_repocard_examples.py:31-41]()

#### `push_model_card_example`
This function generates an empty Model Card.
1.  It reads the content of `ModelCard.default_template_path` (which is `src/huggingface_hub/templates/modelcard_template.md`()) using `read_text()`.
2.  A `jinja2.Template` object is created from this content [utils/push_repocard_examples.py:50-51]().
3.  The template is rendered with `card_data="{}"` and a predefined `model_summary` [utils/push_repocard_examples.py:52-57](). The `card_data="{}"` ensures the YAML front matter is valid but empty, and the `model_summary` provides a brief explanation of the example card.
4.  Before uploading, it checks if the generated content is different from the existing card on the Hub using `hf_hub_download` [utils/push_repocard_examples.py:58-60](). This prevents unnecessary commits if the template hasn't changed.
5.  Finally, `upload_file` is used to push the rendered Markdown content to the `templates/model-card-example` repository on the Hub [utils/push_repocard_examples.py:64-70]().

Sources:
- [utils/push_repocard_examples.py:43-70]()

#### `push_dataset_card_example`
This function operates similarly to `push_model_card_example` but for Dataset Cards.
1.  It reads `DatasetCard.default_template_path` (which is `src/huggingface_hub/templates/datasetcard_template.md`()) [utils/push_repocard_examples.py:81]().
2.  The template is rendered with `card_data="{}"` and a `dataset_summary` [utils/push_repocard_examples.py:82-88]().
3.  It checks for changes against the existing card on the Hub [utils/push_repocard_examples.py:89-91]().
4.  The rendered content is uploaded to the `templates/dataset-card-example` repository [utils/push_repocard_examples.py:95-100]().

Sources:
- [utils/push_repocard_examples.py:73-100]()

### Diagram: Repocard Example Build Workflow
```mermaid
graph TD
    A[Push to main branch] --> B{Changes in repocard.py or templates/*.md?};
    B -- Yes --> C[GitHub Action: build_repocard_examples.yaml];
    C --> D[Set up Python & Install Dependencies];
    D --> E[Run utils/push_repocard_examples.py];
    E --> F{check_can_push()};
    F -- Success --> G[push_model_card_example()];
    F -- Success --> H[push_dataset_card_example()];
    G --> G1[Read src/huggingface_hub/templates/modelcard_template.md];
    G1 --> G2[Render Jinja2 template with empty card_data and summary];
    G2 --> G3{Compare with existing model card on Hub?};
    G3 -- Different --> G4[upload_file to templates/model-card-example];
    H --> H1[Read src/huggingface_hub/templates/datasetcard_template.md];
    H1 --> H2[Render Jinja2 template with empty card_data and summary];
    H2 --> H3{Compare with existing dataset card on Hub?};
    H3 -- Different --> H4[upload_file to templates/dataset-card-example];
    G4 --> I[Model Card Example Updated on Hub];
    H4 --> J[Dataset Card Example Updated on Hub];
    G3 -- Same --> K[Model Card not pushed];
    H3 -- Same --> L[Dataset Card not pushed];
    F -- Failure --> M[Exit: No access to 'templates' org];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style G4 fill:#ace,stroke:#333,stroke-width:2px;
    style H4 fill:#ace,stroke:#333,stroke-width:2px;
```
Title: Repocard Example Build Workflow
Sources:
- [.github/workflows/build_repocard_examples.yaml]()
- [utils/push_repocard_examples.py]()

### Consistency Reminder Workflow

There is also a GitHub Actions workflow `.github/workflows/model_card_consistency_reminder.yml`() that posts a comment on pull requests if changes are detected in `src/huggingface_hub/repocard.py`, `src/huggingface_hub/templates/modelcard_template.md`, or `src/huggingface_hub/templates/datasetcard_template.md`. This serves as a reminder to maintain consistency between the code, the templates, and the official documentation in the `hub-docs` repository.

Sources:
- [.github/workflows/model_card_consistency_reminder.yml]()

---

# Page: Evaluation Results and model-index

# Evaluation Results and model-index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/_eval_results.py](src/huggingface_hub/_eval_results.py)
- [src/huggingface_hub/repocard.py](src/huggingface_hub/repocard.py)
- [src/huggingface_hub/repocard_data.py](src/huggingface_hub/repocard_data.py)
- [tests/test_eval_results.py](tests/test_eval_results.py)
- [tests/test_repocard.py](tests/test_repocard.py)
- [tests/test_repocard_data.py](tests/test_repocard_data.py)

</details>



This page details the handling of evaluation results within the `huggingface_hub` library, focusing on two primary formats: the legacy `model-index` embedded in `README.md` files and the newer `.eval_results/*.yaml` format. It covers the `EvalResult` and `EvalResultEntry` dataclasses, conversion utilities between these formats, and helper functions for managing evaluation metadata.

## `EvalResult` for `model-index`

The `EvalResult` dataclass [src/huggingface_hub/repocard_data.py:13-59]() represents a flattened view of individual evaluation results found in the `model-index` section of Model Cards. This format is typically embedded directly within the YAML front matter of a `README.md` file.

### `EvalResult` Structure

The `EvalResult` dataclass captures various details about an evaluation, including:
- **Required fields**: `task_type`, `dataset_type`, `dataset_name`, `metric_type`, `metric_value`.
- **Optional fields**: `task_name`, `dataset_config`, `dataset_split`, `dataset_revision`, `dataset_args`, `metric_name`, `metric_config`, `metric_args`, `verified`, `verify_token`, `source_name`, `source_url`.

```mermaid
classDiagram
    class EvalResult {
        +str task_type
        +str dataset_type
        +str dataset_name
        +str metric_type
        +Any metric_value
        +str task_name (optional)
        +str dataset_config (optional)
        +str dataset_split (optional)
        +str dataset_revision (optional)
        +dict dataset_args (optional)
        +str metric_name (optional)
        +str metric_config (optional)
        +dict metric_args (optional)
        +bool verified (optional)
        +str verify_token (optional)
        +str source_name (optional)
        +str source_url (optional)
        +tuple unique_identifier()
        +bool is_equal_except_value(other: EvalResult)
    }
```
**Diagram: `EvalResult` Dataclass Structure**
Sources: [src/huggingface_hub/repocard_data.py:13-59]()

The `unique_identifier` property [src/huggingface_hub/repocard_data.py:135-143]() provides a tuple that uniquely identifies an evaluation based on its task, dataset, configuration, split, and revision. The `is_equal_except_value` method [src/huggingface_hub/repocard_data.py:145-156]() allows comparing two `EvalResult` objects, ignoring only the `metric_value`.

### `model-index` Conversions

The `huggingface_hub` library provides utilities to convert between a list of `EvalResult` objects and the `model-index` YAML structure.

#### `eval_results_to_model_index`

This function [src/huggingface_hub/repocard_data.py:600-649]() converts a list of `EvalResult` objects into the `model-index` format, which is a list of dictionaries suitable for inclusion in a Model Card's YAML front matter.

```python
from huggingface_hub.repocard_data import EvalResult, eval_results_to_model_index

eval_results = [
    EvalResult(
        task_type="image-classification",
        dataset_type="beans",
        dataset_name="Beans",
        metric_type="acc",
        metric_value=0.9,
        source_name="Open LLM Leaderboard",
        source_url="https://huggingface.co/spaces/open-llm-leaderboard/open_llm_leaderboard",
    ),
]

model_index = eval_results_to_model_index("my-cool-model", eval_results)
# model_index will be a list of dictionaries representing the model-index structure
```
Sources: [src/huggingface_hub/repocard_data.py:600-649](), [tests/test_repocard_data.py:91-108]()

#### `model_index_to_eval_results`

Conversely, `model_index_to_eval_results` [src/huggingface_hub/repocard_data.py:652-719]() parses a `model-index` structure (list of dictionaries) and converts it into a list of `EvalResult` objects. This is useful for programmatically accessing evaluation data from existing Model Cards.

```python
from huggingface_hub.repocard_data import model_index_to_eval_results

model_index_data = [
    {
        "name": "my-cool-model",
        "results": [
            {
                "task": {"type": "image-classification"},
                "dataset": {"type": "beans", "name": "Beans"},
                "metrics": [{"type": "acc", "value": 0.9}],
            }
        ],
    }
]

model_name, eval_results = model_index_to_eval_results(model_index_data)
# eval_results will be a list of EvalResult objects
```
Sources: [src/huggingface_hub/repocard_data.py:652-719](), [tests/test_repocard_data.py:110-157]()

## `_eval_results.py` Helpers and `EvalResultEntry`

The `_eval_results.py` module [src/huggingface_hub/_eval_results.py]() introduces a newer, more structured format for evaluation results, stored in `.eval_results/*.yaml` files within a repository. This format uses the `EvalResultEntry` dataclass.

### `EvalResultEntry` Structure

The `EvalResultEntry` dataclass [src/huggingface_hub/_eval_results.py:17-88]() is designed for the `.eval_results/*.yaml` format. It provides a clear, standardized way to represent evaluation scores that can be automatically displayed on model pages and leaderboards.

```mermaid
classDiagram
    class EvalResultEntry {
        +str dataset_id
        +str task_id
        +Any value
        +str dataset_revision (optional)
        +str verify_token (optional)
        +str date (optional)
        +str source_url (optional)
        +str source_name (optional)
        +str source_user (optional)
        +str source_org (optional)
        +str notes (optional)
        +__post_init__()
    }
```
**Diagram: `EvalResultEntry` Dataclass Structure**
Sources: [src/huggingface_hub/_eval_results.py:17-88]()

A key validation in `EvalResultEntry` is that if any `source_name`, `source_user`, or `source_org` is provided, `source_url` must also be provided [src/huggingface_hub/_eval_results.py:90-96]().

### Conversion Functions for `EvalResultEntry`

#### `eval_result_entries_to_yaml`

This function [src/huggingface_hub/_eval_results.py:99-166]() converts a list of `EvalResultEntry` objects into a YAML-serializable list of dictionaries, suitable for writing to `.eval_results/*.yaml` files.

```python
from huggingface_hub import EvalResultEntry, eval_result_entries_to_yaml
import yaml

entries = [
    EvalResultEntry(dataset_id="cais/hle", task_id="default", value=20.90),
    EvalResultEntry(dataset_id="Idavidrein/gpqa", task_id="gpqa_diamond", value=0.412),
]
yaml_data = eval_result_entries_to_yaml(entries)
# yaml_data[0] will be {'dataset': {'id': 'cais/hle', 'task_id': 'default'}, 'value': 20.9}
```
Sources: [src/huggingface_hub/_eval_results.py:99-166](), [tests/test_eval_results.py:21-26]()

#### `parse_eval_result_entries`

This function [src/huggingface_hub/_eval_results.py:169-219]() parses a list of dictionaries (typically loaded from a `.eval_results/*.yaml` file or an API response) into a list of `EvalResultEntry` objects.

```python
from huggingface_hub import parse_eval_result_entries

data = [{"dataset": {"id": "cais/hle", "task_id": "default"}, "value": 20.90, "notes": "tools"}]
entries = parse_eval_result_entries(data)
# entries[0].dataset_id will be "cais/hle"
```
Sources: [src/huggingface_hub/_eval_results.py:169-219](), [tests/test_eval_results.py:29-37]()

## `metadata_eval_result`

The `metadata_eval_result` function [tests/test_repocard.py:238-248]() is a helper function used in tests to construct an `EvalResult` object. It takes various parameters corresponding to the fields of `EvalResult` and returns an instance of it. This function is primarily for testing purposes to easily create `EvalResult` objects with specific evaluation data.

```python
from huggingface_hub import metadata_eval_result

eval_result = metadata_eval_result(
    model_pretty_name="RoBERTa fine-tuned on ReactionGIF",
    task_pretty_name="Text Classification",
    task_id="text-classification",
    metrics_pretty_name="Accuracy",
    metrics_id="accuracy",
    metrics_value=0.2662102282047272,
    metrics_config="default",
    metrics_verified=True,
    dataset_pretty_name="ReactionGIF",
    dataset_id="julien-c/reactiongif",
    dataset_config="default",
    dataset_split="test",
)
```
Sources: [tests/test_repocard.py:238-248]()

## Data Flow and Usage

The following diagram illustrates the typical data flow for evaluation results within the `huggingface_hub` ecosystem.

```mermaid
graph TD
    A["User/Script"] --> B{Create Eval Data};
    B -- "Legacy model-index" --> C[EvalResult objects];
    C --> D[eval_results_to_model_index()];
    D --> E["model-index YAML (in README.md)"];
    E -- "Upload to Hub" --> F[Hugging Face Hub];

    B -- "New .eval_results format" --> G[EvalResultEntry objects];
    G --> H[eval_result_entries_to_yaml()];
    H --> I[".eval_results/*.yaml file content"];
    I -- "Upload to Hub" --> F;

    F -- "Download README.md" --> J[RepoCard.load()];
    J --> K["Parse model-index"];
    K --> L[model_index_to_eval_results()];
    L --> C;

    F -- "Download .eval_results/*.yaml" --> M["Load YAML content"];
    M --> N[parse_eval_result_entries()];
    N --> G;

    subgraph Legacy Flow
        C
        D
        E
        L
        K
    end

    subgraph New Flow
        G
        H
        I
        N
        M
    end
```
**Diagram: Evaluation Results Data Flow**
Sources: [src/huggingface_hub/repocard.py:143-181](), [src/huggingface_hub/repocard_data.py:600-719](), [src/huggingface_hub/_eval_results.py:99-219]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/cli-extensions.md](docs/source/en/guides/cli-extensions.md)
- [docs/source/en/guides/cli.md](docs/source/en/guides/cli.md)
- [docs/source/en/guides/community.md](docs/source/en/guides/community.md)
- [docs/source/en/package_reference/cli.md](docs/source/en/package_reference/cli.md)
- [src/huggingface_hub/cli/_cli_utils.py](src/huggingface_hub/cli/_cli_utils.py)
- [src/huggingface_hub/cli/_completion.py](src/huggingface_hub/cli/_completion.py)
- [src/huggingface_hub/cli/_file_listing.py](src/huggingface_hub/cli/_file_listing.py)
- [src/huggingface_hub/cli/_framework.py](src/huggingface_hub/cli/_framework.py)
- [src/huggingface_hub/cli/_help_formatter.py](src/huggingface_hub/cli/_help_formatter.py)
- [src/huggingface_hub/cli/_output.py](src/huggingface_hub/cli/_output.py)
- [src/huggingface_hub/cli/discussions.py](src/huggingface_hub/cli/discussions.py)
- [src/huggingface_hub/cli/extensions.py](src/huggingface_hub/cli/extensions.py)
- [src/huggingface_hub/cli/hf.py](src/huggingface_hub/cli/hf.py)
- [src/huggingface_hub/cli/jobs.py](src/huggingface_hub/cli/jobs.py)
- [src/huggingface_hub/utils/_terminal.py](src/huggingface_hub/utils/_terminal.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cli_discussions.py](tests/test_cli_discussions.py)
- [tests/test_cli_framework.py](tests/test_cli_framework.py)
- [tests/test_cli_output.py](tests/test_cli_output.py)

</details>



The Command Line Interface (CLI) in the Hugging Face Hub library provides a comprehensive set of tools for interacting with the Hugging Face Hub directly from your terminal. The CLI is implemented using [Typer](https://typer.tiangolo.com/) and provides a hierarchical command structure with the main `hf` command and numerous subcommands organized into logical groups.

For information about programmatically interacting with the Hub using the Python API, see [Core API Client (HfApi)](#2). For detailed command references and examples, see [CLI Command Reference](../package_reference/cli.md).

## Overview

The Hugging Face CLI (`hf`) provides access to:

- **Authentication**: Log in, log out, switch between tokens
- **File Operations**: Upload and download files and folders
- **Repository Management**: Create, delete, and manage repositories
- **Cache Management**: Scan, prune, and verify local cache
- **Jobs**: Run compute jobs on Hugging Face infrastructure
- **Buckets**: Manage S3-like object storage with Xet backend
- **Collections**: Organize and curate Hub content
- **Community Features**: Manage discussions, pull requests, and webhooks
- **Extensions**: Install and manage third-party CLI extensions

The CLI is organized into command groups, each handling a specific domain:

**Diagram 1: CLI Command Structure**
```mermaid
graph TB
    subgraph "CLI Entry Point"
        Main["hf<br/>(HFCliTyperGroup)"]
    end

    subgraph "Top-Level Commands"
        Download["download"]
        Upload["upload"]
        Cp["cp"]
        Sync["sync"]
        Env["env"]
        Version["version"]
        Update["update"]
        LfsEnableLargefiles["lfs-enable-largefiles"]
        LfsMultipartUpload["lfs-multipart-upload"]
    end

    subgraph "Command Groups"
        Auth["auth<br/>(login/logout/whoami/switch)"]
        Buckets["buckets<br/>(create/ls/cp/sync/rm)"]
        Cache["cache<br/>(ls/rm/prune/verify)"]
        Collections["collections<br/>(create/add-item/delete)"]
        Datasets["datasets<br/>(ls/info)"]
        Discussions["discussions<br/>(create/comment/close)"]
        Endpoints["endpoints<br/>(deploy/pause/resume)"]
        Extensions["extensions<br/>(install/list/remove)"]
        Jobs["jobs<br/>(run/uv run/logs/stats)"]
        Models["models<br/>(ls/info)"]
        Papers["papers<br/>(ls/info)"]
        Repos["repos<br/>(create/delete/move)"]
        Sandbox["sandbox<br/>(run/ls/rm)"]
        Skills["skills<br/>(add/list/preview)"]
        Spaces["spaces<br/>(ls/info/hardware/secrets)"]
        Webhooks["webhooks<br/>(create/ls/delete)"]
    end

    Main --> Download
    Main --> Upload
    Main --> Cp
    Main --> Sync
    Main --> Env
    Main --> Version
    Main --> Update
    Main --> LfsEnableLargefiles
    Main --> LfsMultipartUpload

    Main --> Auth
    Main --> Buckets
    Main --> Cache
    Main --> Collections
    Main --> Datasets
    Main --> Discussions
    Main --> Endpoints
    Main --> Extensions
    Main --> Jobs
    Main --> Models
    Main --> Papers
    Main --> Repos
    Main --> Sandbox
    Main --> Skills
    Main --> Spaces
    Main --> Webhooks
```
Sources: [src/huggingface_hub/cli/hf.py:98-128](), [docs/source/en/package_reference/cli.md:25-51]()

## Installation

The CLI can be installed in several ways depending on your preference:

### Standalone Installer (Recommended)

The quickest way to install the `hf` CLI is with a single command:

**On macOS and Linux:**
```bash
curl -LsSf https://hf.co/cli/install.sh | bash
```

**On Windows:**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://hf.co/cli/install.ps1 | iex"
```

### Using uv

Run the CLI directly with [`uvx`](https://docs.astral.sh/uv/) without installation:

```bash
uvx hf auth login
uvx hf download gpt2
```

### Using pip

Install with the core `huggingface_hub` package:

```bash
pip install -U "huggingface_hub"
```

### Using Homebrew

On macOS, you can install via [Homebrew](https://brew.sh/):

```bash
brew install hf
```

After installation, verify it's working:

```bash
hf --help
```
Sources: [docs/source/en/guides/cli.md:21-124]()

## CLI Architecture

The `hf` CLI is built using the Typer framework and follows a hierarchical command structure. The main entry point is the `app` object in [src/huggingface_hub/cli/hf.py:55-61]() which uses a custom `HFCliTyperGroup` for consistent styling and behavior.

**Diagram 2: CLI Implementation Architecture**
```mermaid
graph TB
    subgraph "CLI Framework"
        Typer["Typer Framework"]
        Click["Click Framework"]
        HfGroup["HfGroup<br/>(click.Group)"]
        HFCliTyperGroup["HFCliTyperGroup<br/>(Custom HfGroup)"]
    end

    subgraph "Entry Point"
        Main["main()<br/>cli/hf.py:153"]
        App["app<br/>(HFCliTyperGroup instance)"]
    end

    subgraph "Command Modules"
        AuthCLI["auth_cli<br/>cli/auth.py"]
        BucketsCLI["buckets_cli<br/>cli/buckets.py"]
        CacheCLI["cache_cli<br/>cli/cache.py"]
        JobsCLI["jobs_cli<br/>cli/jobs.py"]
        DownloadCmd["download()<br/>cli/download.py"]
        UploadCmd["upload()<br/>cli/upload.py"]
        LazyHfCommand["LazyHfCommand"]
        LazyHfGroup["LazyHfGroup"]
    end

    subgraph "Backend"
        GetHfApi["get_hf_api()<br/>cli/_cli_utils.py:57"]
        HfApi["HfApi<br/>hf_api.py"]
    end

    Typer --> Click
    Click --> HfGroup
    HfGroup --> HFCliTyperGroup
    HFCliTyperGroup --> App

    Main --> App
    App --> LazyHfCommand
    App --> LazyHfGroup
    LazyHfGroup --> AuthCLI
    LazyHfGroup --> BucketsCLI
    LazyHfGroup --> CacheCLI
    LazyHfGroup --> JobsCLI
    LazyHfCommand --> DownloadCmd
    LazyHfCommand --> UploadCmd

    AuthCLI --> GetHfApi
    BucketsCLI --> GetHfApi
    JobsCLI --> GetHfApi
    DownloadCmd --> GetHfApi
    UploadCmd --> GetHfApi

    GetHfApi --> HfApi
```
Sources: [src/huggingface_hub/cli/hf.py:55-61](), [src/huggingface_hub/cli/_cli_utils.py:107-119](), [src/huggingface_hub/cli/hf.py:98-128]()

### Custom CLI Components

The CLI uses several custom components for consistent behavior:

- **`HFCliTyperGroup`** [src/huggingface_hub/cli/_cli_utils.py:107-119](): A custom Click group that implements alphabetical command sorting, topic-based organization, command aliasing support, global formatting flag consumption, repository type prefix rewriting, and enriched error messages.
- **`LazyHfCommand`** and **`LazyHfGroup`** [src/huggingface_hub/cli/_cli_utils.py:158-163](): These classes enable lazy loading of commands and groups, improving CLI startup performance by only importing modules when their commands are actually invoked.
- **`typer_factory()`** [src/huggingface_hub/cli/_cli_utils.py:64-65](): A factory function that creates Typer apps with consistent settings including help formatting, completion, and context settings.
- **`get_hf_api()`** [src/huggingface_hub/cli/_cli_utils.py:57-61](): A helper that creates an `HfApi` instance with CLI-specific metadata for telemetry.

### Common CLI Patterns

All CLI commands follow consistent patterns:

| Pattern | Implementation | Example |
|---------|----------------|---------|
| Token authentication | `TokenOpt` type annotation | `token: TokenOpt = None` |
| Repository type selection | `RepoTypeOpt` enum | `repo_type: RepoTypeOpt = RepoType.model` |
| Output formatting | `FormatOpt`, `JsonOpt`, `QuietOpt` | `hf auth whoami --format json` |
| Pagination | `LimitOpt` type annotation | `limit: LimitOpt = 10` |
| Examples in help | `examples=[]` parameter | `@app.command(examples=["hf download gpt2"])` |

Sources: [src/huggingface_hub/cli/_cli_utils.py:57-179](), [src/huggingface_hub/cli/hf.py:98-128]()

## Command Groups Overview

The CLI is organized into command groups, each focusing on a specific aspect of the Hub. Here's a brief overview of the main groups:

### File and Repository Commands

- **`hf download`**: Download files or entire repositories from the Hub. Supports filtering with `--include` and `--exclude`, revision selection, and local directory output. For details, see [File and Repository Commands](#7.1).
- **`hf upload`**: Upload files or folders to repositories. Supports scheduled uploads with `--every`, commit messages, and pattern-based filtering. For details, see [File and Repository Commands](#7.1).
- **`hf cp`**: Copy files between local paths, repositories, and buckets. For details, see [File and Repository Commands](#7.1).
- **`hf sync`**: Bidirectional sync between local directories and buckets (alias for `hf buckets sync`).

### Cache Management

- **`hf cache ls`**: List cached repositories and revisions with filtering and sorting options.
- **`hf cache rm`**: Remove specific repositories or revisions from cache.
- **`hf cache prune`**: Remove detached revisions to free up space.
- **`hf cache verify`**: Verify checksums of cached files against remote versions.

For details, see [Cache Management Commands](#7.2).

### Jobs System

The Jobs system allows you to run compute workloads on Hugging Face infrastructure with various hardware options (CPU, GPU, TPU):

- **`hf jobs run`**: Run a job with a Docker image and command.
- **`hf jobs uv run`**: Run UV scripts with automatic dependency management.
- **`hf jobs logs`**: Fetch logs from running or completed jobs.
- **`hf jobs stats`**: Monitor resource usage and metrics.
- **`hf jobs ps`**: List running and completed jobs.

For details, see [Jobs and Compute System](#7.3).

### Repository and Content Management

- **`hf models`**: List and get info about models (`ls`, `info`).
- **`hf datasets`**: List and get info about datasets (`ls`, `info`).
- **`hf spaces`**: Manage Spaces, including hardware, secrets, and variables (`ls`, `info`, `hardware`, `secrets`).
- **`hf collections`**: Create and manage collections of Hub content.
- **`hf papers`**: Interact with papers on the Hub.
- **`hf repos`**: General repository operations (create, delete, move).

### Authentication

- **`hf auth login`**: Log in with a token.
- **`hf auth logout`**: Log out and remove tokens.
- **`hf auth whoami`**: Display current user information.
- **`hf auth switch`**: Switch between multiple saved tokens.
- **`hf auth list`**: List all stored tokens.

For details, see [Authentication Commands](#7.4).

### Community Features

- **`hf discussions`**: Create, comment, close, and manage discussions and pull requests.
- **`hf webhooks`**: Create and manage webhooks for repository events.

### Buckets

The Buckets system provides S3-like object storage with content-addressable deduplication:

- **`hf buckets create`**: Create a new bucket.
- **`hf buckets list`**: List buckets or files in a bucket.
- **`hf buckets cp`**: Copy files to/from buckets.
- **`hf buckets sync`**: Sync directories with buckets.
- **`hf buckets rm`**: Remove files from buckets.

### Extensions, Skills and System Commands

- **`hf extensions install`**: Install third-party CLI extensions from GitHub.
- **`hf extensions list`**: List installed extensions.
- **`hf extensions remove`**: Uninstall extensions.
- **`hf skills`**: Manage skills for AI assistants.
- **`hf system`**: Print system information.
- **`hf lfs-enable-largefiles`**: Configure repository for large file uploads.

For details, see [Extensions, Skills and System Commands](#7.5).
Sources: [src/huggingface_hub/cli/hf.py:98-128](), [docs/source/en/package_reference/cli.md:25-51]()

## Integration with HfApi Backend

All CLI commands ultimately delegate to methods in the `HfApi` class. The CLI acts as a user-friendly interface that handles argument parsing, formatting, and user interaction, while the heavy lifting is done by `HfApi`.

**Diagram 3: CLI to HfApi Integration**
```mermaid
graph TB
    subgraph "CLI Layer"
        DownloadCLI["download()<br/>cli/download.py"]
        UploadCLI["upload()<br/>cli/upload.py"]
        JobsRunCLI["jobs_run()<br/>cli/jobs.py"]
        CacheLsCLI["cache_ls()<br/>cli/cache.py"]
        ModelsInfoCLI["models_info()<br/>cli/models.py"]
    end

    subgraph "CLI Utils"
        GetHfApi["get_hf_api()<br/>_cli_utils.py:57"]
        SetOutputFormat["set_output_format()<br/>_cli_utils.py:64"]
        Out["out<br/>_output.py:51"]
    end

    subgraph "HfApi Methods"
        HfHubDownload["hf_hub_download()"]
        SnapshotDownload["snapshot_download()"]
        UploadFile["upload_file()"]
        UploadFolder["upload_folder()"]
        RunJob["run_job()"]
        ModelInfo["model_info()"]
        ScanCache["scan_cache_dir()"]
    end

    DownloadCLI --> GetHfApi
    UploadCLI --> GetHfApi
    JobsRunCLI --> GetHfApi
    ModelsInfoCLI --> GetHfApi

    DownloadCLI --> SetOutputFormat
    UploadCLI --> SetOutputFormat
    JobsRunCLI --> SetOutputFormat
    ModelsInfoCLI --> SetOutputFormat
    CacheLsCLI --> SetOutputFormat

    SetOutputFormat --> Out

    GetHfApi --> HfHubDownload
    GetHfApi --> SnapshotDownload
    GetHfApi --> UploadFile
    GetHfApi --> UploadFolder
    GetHfApi --> RunJob
    GetHfApi --> ModelInfo

    CacheLsCLI --> ScanCache
```
Sources: [src/huggingface_hub/cli/_cli_utils.py:57-61](), [src/huggingface_hub/cli/_output.py:51-52]()

### Example: Download Command Flow

The `hf download` command demonstrates the typical CLI-to-API flow:

1. **Argument Parsing**: The `download` function in [src/huggingface_hub/cli/download.py]() parses command-line arguments using Typer annotations.
2. **Output Formatting**: Global formatting flags (`--json`, `--format`, `--quiet`, `--no-truncate`) are consumed by `HFCliTyperGroup` and applied to the global `out` object via `set_output_format` [src/huggingface_hub/cli/_cli_utils.py:64-65]().
3. **API Instance Creation**: `get_hf_api(token=token)` creates an `HfApi` instance with CLI-specific library identification.
4. **Backend Delegation**: Depending on whether a filename is specified, the command calls either `hf_hub_download()` for single files or `snapshot_download()` for entire repos.
5. **Output Formatting**: The path to downloaded files is printed to stdout using `out.text()`, with optional quiet mode for scripting.

### Example: Jobs Command Flow

The `hf jobs run` command shows how complex operations are handled:

1. **Configuration Resolution**: The `_resolve_uv_job_config` context manager [src/huggingface_hub/cli/jobs.py:171-189]() merges CLI flags with job configurations defined in UV scripts.
2. **Environment Variable Parsing**: Environment variables and secrets are loaded from files or command-line options using `parse_env_map` [src/huggingface_hub/cli/_cli_utils.py:62-63]().
3. **Volume Synchronization**: Local directories specified as volumes are synced to Hub buckets via `_parse_and_sync_job_volumes` [src/huggingface_hub/cli/jobs.py:102-144]().
4. **API Call**: `api.create_job()` is called with the resolved job specification.
5. **Log Streaming**: If not in detached mode, the command streams logs using `api.fetch_job_logs()`.

### Common Output Patterns

The CLI uses the `out` object [src/huggingface_hub/cli/_output.py:51-52]() for consistent output formatting:

| Method | Purpose | Usage |
|----------|---------|-------|
| `out.table()` | Format lists as tables, TSV, or JSON | List commands (models, datasets, cache) |
| `out.dict()` | Print structured data as JSON | `hf auth whoami --format json` |
| `out.text()` | Print free-form text | Download messages, hints |
| `out.result()` | Print success messages with key-value details | `hf auth login` success |
| `out.error()` | Print error messages | All error handling |

Sources: [src/huggingface_hub/cli/_cli_utils.py:57-65](), [src/huggingface_hub/cli/download.py](), [src/huggingface_hub/cli/jobs.py:102-189](), [src/huggingface_hub/cli/_output.py:51-170]()

## Extension System

The CLI supports a plugin-like extension system that allows third-party developers to add new commands to the `hf` CLI. Extensions can be either binary executables or Python packages.

**Diagram 4: Extension System Architecture**
```mermaid
graph TB
    subgraph "Extension Discovery"
        Main["hf CLI entry point"]
        UnknownCmd["Unknown command?"]
        Dispatcher["_dispatch_unknown_top_level_extension()<br/>cli/hf.py:37"]
        ExtList["_list_installed_extensions_for_help()<br/>cli/hf.py:43"]
    end

    subgraph "Extension Storage"
        ExtRoot["~/.local/share/hf/extensions/"]
        ExtDir["<extension_name>/"]
        Manifest["manifest.json"]
        Binary["executable or venv/"]
    end

    subgraph "Extension Management"
        Install["extension_install()<br/>cli/extensions.py:110"]
        List["extension_list()<br/>cli/extensions.py:207"]
        Remove["extension_remove()<br/>cli/extensions.py:230"]
    end

    Main --> UnknownCmd
    UnknownCmd --> Dispatcher
    Dispatcher --> ExtRoot

    ExtList --> ExtRoot

    ExtRoot --> ExtDir
    ExtDir --> Manifest
    ExtDir --> Binary

    Install --> ExtDir
    Remove --> ExtDir
```
Sources: [src/huggingface_hub/cli/hf.py:37-43](), [src/huggingface_hub/cli/extensions.py:42-43]()

### Installing Extensions

Extensions are installed from GitHub repositories with the naming pattern `hf-<name>`:

```bash
# Install from default owner (huggingface)
hf extensions install hf-claude

# Install from specific owner
hf extensions install hanouticelina/hf-claude
```

The installation process [src/huggingface_hub/cli/extensions.py:110-148]():

1. Normalizes the repository name and checks for conflicts with built-in commands.
2. Resolves the repository information from GitHub (default branch, description).
3. Checks for a binary executable in the root directory.
4. If a binary exists, installs as a binary extension; otherwise, installs as a Python package in a virtual environment.
5. Saves a manifest file with metadata about the extension.

### Extension Types

**Binary Extensions**: Single executable files downloaded from the repository root. They are made executable and invoked directly when the command is run.

**Python Extensions**: Repositories without a root binary are treated as Python packages. A virtual environment is created, the package is installed, and the entry point is registered.

### Extension Dispatch

When an unknown command is entered, the CLI checks installed extensions [src/huggingface_hub/cli/extensions.py:600-634]():

1. Scans `~/.local/share/hf/extensions/` for installed extensions.
2. Matches the command name against extension short names.
3. Executes the extension binary or Python entry point with remaining arguments.
4. Returns the exit code from the extension process.

### Security Considerations

Extensions are third-party code that runs with the same privileges as the CLI. The CLI displays security warnings when installing extensions and recommends installing only from trusted sources.
Sources: [src/huggingface_hub/cli/extensions.py:110-148](), [src/huggingface_hub/cli/extensions.py:600-634]()

## Common Patterns and Best Practices

### Authentication

Most CLI commands that interact with the Hub require authentication. The CLI supports multiple authentication methods with the following priority:

1. **`--token` option**: Explicitly pass a token via command line
2. **`HF_TOKEN` environment variable**: Set in the current shell session
3. **Saved token file**: Located at `~/.cache/huggingface/token` (saved via `hf auth login`)

For multi-account workflows, use `hf auth switch` to manage multiple named tokens.

### Output Formatting

Many list commands support consistent output formatting options:

| Option | Format | Use Case |
|--------|--------|----------|
| `--format human` | Pretty-printed table with colors | Human-readable interactive terminal output |
| `--format agent` | Tab-separated values without truncation | AI agent consumption |
| `--format json` | JSON array | Machine parsing, scripting |
| `--quiet` or `-q` | Plain IDs (one per line) | Pipe to other commands |
| `--no-truncate` | Show full values in human tables | Avoid truncation for long strings |

Example:
```bash
# Human-readable
hf models ls --limit 5

# For scripting
hf models ls --limit 5 --format json | jq '.[].id'

# For piping
hf models ls --limit 5 -q | xargs -I {} hf models info {}
```
Sources: [docs/source/en/guides/cli.md:138-150]()

### Filtering and Sorting

List commands typically support:

- **`--filter`**: Apply tag-based filters (e.g., `--filter text-classification`)
- **`--search`**: Text search in names and descriptions
- **`--author`**: Filter by author or organization
- **`--sort`**: Sort results by various keys (downloads, likes, etc.)
- **`--limit`**: Limit number of results

### Repository Type Selection

Commands that work with repositories use `--repo-type` or `--type` to specify:
- `model` (default for most commands)
- `dataset`
- `space`

### Revision Selection

Use `--revision` to specify a Git reference:
- Branch name: `--revision main`
- Tag: `--revision v1.0`
- Commit hash: `--revision a1b2c3d4`

### Dry Run and Confirmation

Destructive operations often support:
- **`--dry-run`**: Preview what would happen without making changes
- **`--yes` or `-y`**: Skip confirmation prompts for scripting

## Environment Variables

The CLI behavior can be influenced by several environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `HF_HOME` | Base directory for Hugging Face files | `~/.cache/huggingface` |
| `HF_HUB_CACHE` | Directory for cached repositories | `$HF_HOME/hub` |
| `HF_ASSETS_CACHE` | Directory for cached assets | `$HF_HOME/assets` |
| `HF_TOKEN` | User access token for authentication | None |
| `HF_TOKEN_PATH` | Path to the token file | `$HF_HOME/token` |
| `HF_HUB_OFFLINE` | Enables offline mode | `False` |
| `HF_HUB_DISABLE_PROGRESS_BARS` | Disables progress bars | `None` |
| `HF_HUB_ETAG_TIMEOUT` | Timeout for ETag requests | `10` |
| `HF_HUB_DOWNLOAD_TIMEOUT` | Timeout for download requests | `10` |

## Implementation Details

The CLI is implemented using Typer and Click, with commands organized into modules and lazily loaded for performance.

```mermaid
classDiagram
    class HFCliTyperGroup {
        +invoke(ctx)
        +resolve_command(ctx, args)
        +list_commands(ctx)
    }

    class LazyHfCommand {
        +materialize()
    }

    class LazyHfGroup {
        +materialize()
    }

    class CommandModule {
        +command_function()
        +group_cli()
    }

    HFCliTyperGroup "1" *-- "N" LazyHfCommand : registers
    HFCliTyperGroup "1" *-- "N" LazyHfGroup : registers
    LazyHfCommand --> CommandModule : loads
    LazyHfGroup --> CommandModule : loads
```
Sources: [src/huggingface_hub/cli/_cli_utils.py:107-179](), [src/huggingface_hub/cli/hf.py:98-128]()

## Common Use Cases

### Working with Model Files

```bash
# Download a pre-trained model
hf download gpt2

# Upload your fine-tuned model
hf upload my-username/my-fine-tuned-gpt2 ./fine-tuned-model .

# Copy a file from a repo to local
hf cp hf://models/gpt2/config.json ./local_config.json
```

### Managing Datasets

```bash
# Create a dataset repository
hf repos create my-dataset --type dataset

# Upload dataset files
hf upload my-username/my-dataset ./data .

# Download a specific revision of a dataset
hf download some-dataset --revision v1.0
```

### Cleaning Up Cache

```bash
# See what's in your cache
hf cache ls

# Remove old revisions
hf cache prune --max-age 30d
```

---

# Page: File and Repository Commands

# File and Repository Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cn/guides/repository.md](docs/source/cn/guides/repository.md)
- [docs/source/cn/index.md](docs/source/cn/index.md)
- [docs/source/cn/quick-start.md](docs/source/cn/quick-start.md)
- [docs/source/de/guides/repository.md](docs/source/de/guides/repository.md)
- [docs/source/en/guides/repository.md](docs/source/en/guides/repository.md)
- [docs/source/en/guides/webhooks.md](docs/source/en/guides/webhooks.md)
- [docs/source/en/package_reference/dataclasses.md](docs/source/en/package_reference/dataclasses.md)
- [docs/source/en/package_reference/hf_file_system.md](docs/source/en/package_reference/hf_file_system.md)
- [src/huggingface_hub/cli/auth.py](src/huggingface_hub/cli/auth.py)
- [src/huggingface_hub/cli/collections.py](src/huggingface_hub/cli/collections.py)
- [src/huggingface_hub/cli/datasets.py](src/huggingface_hub/cli/datasets.py)
- [src/huggingface_hub/cli/download.py](src/huggingface_hub/cli/download.py)
- [src/huggingface_hub/cli/models.py](src/huggingface_hub/cli/models.py)
- [src/huggingface_hub/cli/papers.py](src/huggingface_hub/cli/papers.py)
- [src/huggingface_hub/cli/repos.py](src/huggingface_hub/cli/repos.py)
- [src/huggingface_hub/cli/upload.py](src/huggingface_hub/cli/upload.py)
- [src/huggingface_hub/cli/webhooks.py](src/huggingface_hub/cli/webhooks.py)
- [src/huggingface_hub/dataclasses.py](src/huggingface_hub/dataclasses.py)
- [tests/test_utils_strict_dataclass.py](tests/test_utils_strict_dataclass.py)

</details>



## Purpose and Scope

This document details the `hf` CLI commands related to file operations (download, upload, copy) and resource management (repositories, models, datasets, spaces, papers, collections). These commands provide a direct interface to interact with the Hugging Face Hub from the terminal, enabling users to manage their data and resources without writing Python code.

## File Operations

File operation commands handle downloading and uploading files between the local filesystem and the Hugging Face Hub, as well as copying files between Hub locations.

### Download Command (`hf download`)

The `hf download` command provides a CLI interface to the [`hf_hub_download`](#) and [`snapshot_download`](#) functions. It supports downloading single files, multiple files, entire repositories, or specific subfolders/patterns.

#### Command Signature and Examples

```python
def download(
    repo_id: RepoIdArg,
    filenames: Annotated[list[str] | None, Argument(...)] = None,
    repo_type: RepoTypeOptionalOpt = None,
    revision: RevisionOpt = None,
    include: Annotated[list[str] | None, Option(...)] = None,
    exclude: Annotated[list[str] | None, Option(...)] = None,
    cache_dir: Annotated[str | None, Option(...)] = None,
    local_dir: Annotated[str | None, Option(...)] = None,
    force_download: Annotated[bool, Option(...)] = False,
    dry_run: Annotated[bool, Option(...)] = False,
    token: TokenOpt = None,
    max_workers: Annotated[int, Option(...)] = 8,
) -> None:
    """Download files from the Hub."""
```
[src/huggingface_hub/cli/download.py:40-93]()

**Examples:**
- `hf download meta-llama/Llama-3.2-1B-Instruct`
- `hf download meta-llama/Llama-3.2-1B-Instruct config.json tokenizer.json`
- `hf download meta-llama/Llama-3.2-1B-Instruct --include "*.safetensors" --exclude "*.bin"`
- `hf download meta-llama/Llama-3.2-1B-Instruct --local-dir ./models/llama`
- `hf download HuggingFaceM4/FineVision art/ --repo-type dataset`
- `hf download hf://datasets/HuggingFaceH4/ultrachat_200k`

[src/huggingface_hub/cli/download.py:30-37]()

#### Download Logic Flow

The command first parses the `repo_id`, which can be a plain ID or an `hf://` URI. URIs are authoritative for `repo_type`, `revision`, and `path_in_repo`. It then determines whether to call `hf_hub_download` (for single files) or `snapshot_download` (for multiple files, patterns, or subfolders).

```mermaid
graph TD
    A[hf download command] --> B{Parse repo_id};
    B --> C{Is repo_id an hf:// URI?};
    C -- Yes --> D[Extract repo_id, repo_type, revision, path_in_repo from URI];
    C -- No --> E[Use provided repo_type and revision];

    D --> F{Is path_in_repo present?};
    E --> F;

    F -- Yes --> G[Set filenames to [path_in_repo]];
    F -- No --> H{Are filenames provided?};

    G --> I{Are subfolders (ending with /) in filenames?};
    H --> I;

    I -- Yes --> J[Convert subfolders to glob patterns (e.g., "data/" -> "data/**")];
    I -- No --> K[Proceed with regular filenames];

    J --> L{Are --include or --exclude options also used?};
    K --> L;

    L -- Yes --> M[Error: Cannot combine subfolder arguments with --include/--exclude];
    L -- No --> N{Are multiple files/patterns or subfolders to download?};

    N -- Yes --> O[Call snapshot_download];
    N -- No --> P[Call hf_hub_download];

    O --> Q[Return downloaded paths];
    P --> Q;
```
Sources: [src/huggingface_hub/cli/download.py:108-155]()

#### Key Parameters

- `repo_id`: Identifier of the repository (e.g., `org/repo-name`). Can also be an `hf://` URI.
- `filenames`: Specific files to download. If a filename ends with `/`, it's treated as a subfolder.
- `--repo-type`: Type of repository (`model`, `dataset`, `space`).
- `--revision`: Git revision (branch, tag, or commit hash).
- `--include`, `--exclude`: Glob patterns to filter files.
- `--local-dir`: Directory to download files to, bypassing the cache.
- `--cache-dir`: Custom cache directory.
- `--dry-run`: Shows what would be downloaded without actual download.

Sources: [src/huggingface_hub/cli/download.py:40-93]()

### Upload Command (`hf upload`)

The `hf upload` command provides a CLI interface to the [`upload_file`](#) and [`upload_folder`](#) functions. It supports uploading single files or entire folders, with options for commit messages, pull requests, and scheduled uploads.

#### Command Signature and Examples

```python
def upload(
    repo_id: RepoIdArg,
    local_path: Annotated[str | None, Argument(...)] = None,
    path_in_repo: Annotated[str | None, Argument(...)] = None,
    repo_type: RepoTypeOptionalOpt = None,
    revision: RevisionOpt = None,
    private: PrivateOpt = None,
    include: Annotated[list[str] | None, Option(...)] = None,
    exclude: Annotated[list[str] | None, Option(...)] = None,
    delete: Annotated[list[str] | None, Option(...)] = None,
    commit_message: Annotated[str | None, Option(...)] = None,
    commit_description: Annotated[str | None, Option(...)] = None,
    create_pr: Annotated[bool, Option(...)] = False,
    every: Annotated[float | None, Option(...)] = None,
    token: TokenOpt = None,
) -> None:
    """Upload a file or a folder to the Hub."""
```
[src/huggingface_hub/cli/upload.py:54-113]()

**Examples:**
- `hf upload my-cool-model . .`
- `hf upload Wauplin/my-cool-model ./models/model.safetensors`
- `hf upload Wauplin/my-cool-dataset ./data /train --repo-type=dataset`
- `hf upload Wauplin/my-cool-model ./models . --commit-message="Epoch 34/50" --commit-description="Val accuracy: 68%"`
- `hf upload bigcode/the-stack . . --repo-type dataset --create-pr`

[src/huggingface_hub/cli/upload.py:45-50]()

#### Upload Logic Flow

The command resolves `local_path` and `path_in_repo` based on user input and defaults. It then determines whether to call `upload_file` or `upload_folder`. The `repo_id` can also be an `hf://` URI, which can specify `repo_type`, `revision`, and `path_in_repo`.

```mermaid
graph TD
    A[hf upload command] --> B{Parse repo_id};
    B --> C{Is repo_id an hf:// URI?};
    C -- Yes --> D[Extract repo_id, repo_type, revision, path_in_repo from URI];
    C -- No --> E[Use provided repo_type and revision];

    D --> F[Resolve local_path and path_in_repo];
    E --> F;

    F --> G{Is local_path a file?};
    G -- Yes --> H[Call api.upload_file];
    G -- No --> I[Call api.upload_folder];

    I --> J{Is --every option set?};
    J -- Yes --> K[Schedule commits with CommitScheduler];
    J -- No --> L[Perform immediate upload];

    H --> M[Return upload URL];
    K --> M;
    L --> M;
```
Sources: [src/huggingface_hub/cli/upload.py:129-173]()

#### Key Parameters

- `repo_id`: Identifier of the repository. Can be an `hf://` URI.
- `local_path`: Path to the local file or folder to upload. Wildcard patterns are supported.
- `path_in_repo`: Destination path in the repository.
- `--repo-type`: Type of repository.
- `--revision`: Target branch for the upload.
- `--private`: Create the repository as private if it doesn't exist.
- `--include`, `--exclude`: Glob patterns to filter files during folder upload.
- `--delete`: Glob patterns for files to delete from the repo during the commit.
- `--commit-message`, `--commit-description`: Custom commit details.
- `--create-pr`: Upload changes as a new Pull Request.
- `--every`: Schedule background commits at regular intervals (minutes).

Sources: [src/huggingface_hub/cli/upload.py:54-113]()

### Copy Command (`hf cp`)

The `hf cp` command allows copying files and folders between local paths and Hub repositories, or between different Hub repositories/buckets. This command leverages the `HfFileSystem` for its operations.

#### Command Signature and Examples

The `hf cp` command is implemented via `make_cp` function in `src/huggingface_hub/cli/_cp.py`. It uses `HfFileSystem` for path resolution and copy operations.

**Examples:**
- `hf cp local_file.txt hf://datasets/user/my-dataset/remote_file.txt`
- `hf cp hf://models/user/my-model/config.json local_dir/`
- `hf cp hf://datasets/user/ds1/data/ hf://datasets/user/ds2/data_copy/`
- `hf cp hf://buckets/user/my-bucket/image.png hf://spaces/user/my-space/static/image.png`

Sources: [src/huggingface_hub/cli/_cp.py]()

#### Copy Logic Flow

The `hf cp` command parses source and destination paths, which can be local paths or `hf://` URIs. It then uses `HfFileSystem` to perform the copy operation, handling different source/destination types (local, repo, bucket).

```mermaid
graph TD
    A[hf cp command] --> B{Parse source and destination paths};
    B --> C{Are paths local or hf:// URIs?};
    C --> D[Initialize HfFileSystem];
    D --> E{Determine copy strategy};
    E -- Local to Hub --> F[fs.upload];
    E -- Hub to Local --> G[fs.download];
    E -- Hub to Hub --> H[fs.copy];
    F --> I[Report success];
    G --> I;
    H --> I;
```
Sources: [src/huggingface_hub/cli/_cp.py]()

## Resource Commands

These commands provide CLI access to list, inspect, and manage various resource types on the Hugging Face Hub, including repositories, models, datasets, spaces, papers, and collections.

### Repositories (`hf repos`)

The `hf repos` command group manages general repository operations like listing, creating, deleting, and duplicating.

#### List Repositories (`hf repos ls`)

Lists all repositories (models, datasets, spaces, buckets) for the authenticated user or a specified organization.

```python
@repos_cli.command("list | ls", ...)
def repo_list(
    namespace: Annotated[str | None, Option(...)] = None,
    repo_type: Annotated[RepoTypeAll | None, Option(...)] = None,
    search: SearchOpt = None,
    limit: LimitOpt = REPO_LIST_DEFAULT_LIMIT,
    explore: Annotated[bool, Option(...)] = False,
    token: TokenOpt = None,
) -> None:
    """List all repos (models, datasets, spaces, buckets) with storage info."""
```
[src/huggingface_hub/cli/repos.py:107-137]()

- **`--namespace`**: Filter by organization.
- **`--type`**: Filter by repository type (`model`, `dataset`, `space`, `bucket`).
- **`--search`**: Filter by substring in repo ID.
- **`--limit`**: Maximum number of results. Use `0` for all.
- **`--explore`**: Interactive 3D city visualization of repos.

Sources: [src/huggingface_hub/cli/repos.py:107-170]()

#### Create Repository (`hf repos create`)

Creates a new repository on the Hub.

```python
@repos_cli.command("create", ...)
def repo_create(
    repo_id: RepoIdArg,
    repo_type: RepoTypeOpt = RepoType.model,
    sdk: Annotated[str | None, Option(...)] = None,
    template: Annotated[str | None, Option(...)] = None,
    private: PrivateOpt = None,
    public: PublicOpt = None,
    protected: ProtectedOpt = None,
    token: TokenOpt = None,
    exist_ok: Annotated[bool, Option(...)] = False,
    resource_group_id: Annotated[str | None, Option(...)] = None,
    region: Annotated[str | None, Option(...)] = None,
    # ... other Space-specific options
) -> None:
    """Create a new repo on the Hub."""
```
[src/huggingface_hub/cli/repos.py:183-216]()

- **`repo_id`**: The full repository ID (e.g., `user/my-repo`).
- **`--repo-type`**: Type of repository to create.
- **`--private` / `--public`**: Set visibility.
- **`--sdk`**: For Spaces, specify the SDK (e.g., `gradio`, `streamlit`).
- **`--template`**: For Spaces, create from a template.
- **`--resource-group-id`**: For Enterprise plans, assign to a resource group.
- **`--region`**: Specify the cloud region for the repository.

Sources: [src/huggingface_hub/cli/repos.py:183-216](), [docs/source/en/guides/repository.md:61-117]()

#### Delete Repository (`hf repos delete`)

Deletes a repository from the Hub. This action is irreversible.

```python
@repos_cli.command("delete", ...)
def repo_delete(
    repo_id: RepoIdArg,
    repo_type: RepoTypeOpt = RepoType.model,
    token: TokenOpt = None,
    missing_ok: Annotated[bool, Option(...)] = False,
) -> None:
    """Delete a repo from the Hub."""
```
[src/huggingface_hub/cli/repos.py:300-306]()

- **`repo_id`**: The ID of the repository to delete.
- **`--repo-type`**: Type of the repository.
- **`--missing-ok`**: Do not raise an error if the repository does not exist.

Sources: [src/huggingface_hub/cli/repos.py:300-306](), [docs/source/en/guides/repository.md:118-139]()

#### Duplicate Repository (`hf repos duplicate`)

Duplicates an existing repository, including its full Git history.

```python
@repos_cli.command("duplicate", ...)
def repo_duplicate(
    repo_id: RepoIdArg,
    to_id: Annotated[str | None, Option(...)] = None,
    repo_type: RepoTypeOpt = RepoType.model,
    private: PrivateOpt = None,
    token: TokenOpt = None,
    resource_group_id: Annotated[str | None, Option(...)] = None,
) -> None:
    """Duplicate a repo on the Hub."""
```
[src/huggingface_hub/cli/repos.py:319-327]()

- **`repo_id`**: The ID of the repository to duplicate.
- **`--to-id`**: The new ID for the duplicated repository (defaults to `user/original-repo-name-copy`).
- **`--repo-type`**: Type of the repository.
- **`--private`**: Make the duplicated repository private.
- **`--resource-group-id`**: For Enterprise plans, assign to a resource group.

Sources: [src/huggingface_hub/cli/repos.py:319-327](), [docs/source/en/guides/repository.md:140-159]()

#### Repository Settings (`hf repos settings`)

Updates various settings for a repository.

```python
@repos_cli.command("settings", ...)
def repo_settings(
    repo_id: RepoIdArg,
    repo_type: RepoTypeOpt = RepoType.model,
    private: PrivateOpt = None,
    public: PublicOpt = None,
    protected: ProtectedOpt = None,
    token: TokenOpt = None,
    # ... other settings like gated, gated_manual, gated_false, rename, description, etc.
) -> None:
    """Update repo settings."""
```
[src/huggingface_hub/cli/repos.py:340-350]()

- **`repo_id`**: The ID of the repository.
- **`--repo-type`**: Type of the repository.
- **`--private` / `--public`**: Change visibility.
- **`--rename`**: Rename the repository.
- **`--description`**: Update the repository description.
- **`--gated` / `--gated-manual` / `--gated-false`**: Manage access gating.

Sources: [src/huggingface_hub/cli/repos.py:340-350]()

#### Branch and Tag Management (`hf repos branch`, `hf repos tag`)

Subcommands for managing branches and tags within a repository.

- **`hf repos branch ls <repo_id>`**: List branches.
- **`hf repos branch create <repo_id> <branch_name> --revision <base_revision>`**: Create a branch.
- **`hf repos branch delete <repo_id> <branch_name>`**: Delete a branch.
- **`hf repos tag ls <repo_id>`**: List tags.
- **`hf repos tag create <repo_id> <tag_name> --revision <target_revision>`**: Create a tag.
- **`hf repos tag delete <repo_id> <tag_name>`**: Delete a tag.

Sources: [src/huggingface_hub/cli/repos.py:101-104]()

### Models (`hf models`)

The `hf models` command group interacts specifically with model repositories.

#### List Models (`hf models ls`)

Lists models on the Hub or files within a specific model repository.

```python
@models_cli.command("list | ls", ...)
def models_ls(
    repo_id: Annotated[str | None, Argument(...)] = None,
    search: SearchOpt = None,
    author: AuthorOpt = None,
    filter: FilterOpt = None,
    pipeline_tag: Annotated[str | None, Option(...)] = None,
    gated: Annotated[bool | None, Option(...)] = None,
    apps: Annotated[list[str] | None, Option(...)] = None,
    num_parameters: Annotated[str | None, Option(...)] = None,
    inference_provider: Annotated[list[str] | None, Option(...)] = None,
    warm: Annotated[bool, Option(...)] = False,
    sort: Annotated[ModelSortEnum | None, Option(...)] = None,
    limit: LimitOpt = REPO_LIST_DEFAULT_LIMIT,
    expand: ExpandOpt = None,
    human_readable: Annotated[bool, Option(...)] = False,
    as_tree: Annotated[bool, Option(...)] = False,
    recursive: Annotated[bool, Option(...)] = False,
    revision: RevisionOpt = None,
    token: TokenOpt = None,
) -> None:
    """List models on the Hub, or files in a model repo."""
```
[src/huggingface_hub/cli/models.py:80-139]()

- **`repo_id`**: If provided, lists files in that model repo. Otherwise, lists models on the Hub.
- **`--search`**: Filter by model name.
- **`--author`**: Filter by author/organization.
- **`--pipeline-tag`**: Filter by task (e.g., `text-generation`).
- **`--gated` / `--no-gated`**: Filter by gated status.
- **`--num-parameters`**: Filter by parameter count (e.g., `min:6B,max:128B`).
- **`--inference-provider`**: Filter by models served by specific providers.
- **`--warm`**: Only list models currently served by inference providers.
- **`--sort`**: Sort results (e.g., `downloads`, `likes`).
- **`--human-readable`, `--tree`, `--recursive`**: Options for file listing.

Sources: [src/huggingface_hub/cli/models.py:80-175]()

#### Model Info (`hf models info`)

Displays detailed information about a specific model.

```python
@models_cli.command("info", ...)
def models_info(
    repo_id: Annotated[str, Argument(...)],
    revision: RevisionOpt = None,
    token: TokenOpt = None,
) -> None:
    """Get info about a model on the Hub."""
```
[src/huggingface_hub/cli/models.py:230-235]()

- **`repo_id`**: The ID of the model.
- **`--revision`**: Get info for a specific revision.

Sources: [src/huggingface_hub/cli/models.py:230-235]()

### Datasets (`hf datasets`)

The `hf datasets` command group interacts specifically with dataset repositories.

#### List Datasets (`hf datasets ls`)

Lists datasets on the Hub or files within a specific dataset repository.

```python
@datasets_cli.command("list | ls", ...)
def datasets_ls(
    repo_id: Annotated[str | None, Argument(...)] = None,
    search: SearchOpt = None,
    author: AuthorOpt = None,
    filter: FilterOpt = None,
    sort: Annotated[DatasetSortEnum | None, Option(...)] = None,
    limit: LimitOpt = REPO_LIST_DEFAULT_LIMIT,
    expand: ExpandOpt = None,
    human_readable: Annotated[bool, Option(...)] = False,
    as_tree: Annotated[bool, Option(...)] = False,
    recursive: Annotated[bool, Option(...)] = False,
    revision: RevisionOpt = None,
    token: TokenOpt = None,
) -> None:
    """List datasets on the Hub, or files in a dataset repo."""
```
[src/huggingface_hub/cli/datasets.py:72-100]()

- **`repo_id`**: If provided, lists files in that dataset repo. Otherwise, lists datasets on the Hub.
- **`--search`**: Filter by dataset name.
- **`--author`**: Filter by author/organization.
- **`--filter`**: Filter by tags (e.g., `benchmark:official`).
- **`--sort`**: Sort results (e.g., `downloads`, `likes`).
- **`--human-readable`, `--tree`, `--recursive`**: Options for file listing.

Sources: [src/huggingface_hub/cli/datasets.py:72-152]()

#### Dataset Leaderboard (`hf datasets leaderboard`)

Lists model scores from a dataset leaderboard.

```python
@datasets_cli.command("leaderboard", ...)
def datasets_leaderboard(
    dataset_id: Annotated[str, Argument(...)],
    limit: LimitOpt = 20,
    token: TokenOpt = None,
) -> None:
    """List model scores from a dataset leaderboard."""
```
[src/huggingface_hub/cli/datasets.py:154-166]()

- **`dataset_id`**: The benchmark dataset ID (e.g., `SWE-bench/SWE-bench_Verified`).
- **`--limit`**: Number of entries to display.

Sources: [src/huggingface_hub/cli/datasets.py:154-179]()

#### Dataset Info (`hf datasets info`)

Displays detailed information about a specific dataset.

```python
@datasets_cli.command("info", ...)
def datasets_info(
    repo_id: Annotated[str, Argument(...)],
    revision: RevisionOpt = None,
    token: TokenOpt = None,
) -> None:
    """Get info about a dataset on the Hub."""
```
[src/huggingface_hub/cli/datasets.py:181-186]()

- **`repo_id`**: The ID of the dataset.
- **`--revision`**: Get info for a specific revision.

Sources: [src/huggingface_hub/cli/datasets.py:181-186]()

#### Dataset Viewer (`hf datasets viewer`)

Executes SQL queries against a dataset viewer.

```python
@datasets_cli.command("viewer", ...)
def datasets_viewer(
    dataset_id: Annotated[str, Argument(...)],
    sql_query: Annotated[str, Argument(...)],
    token: TokenOpt = None,
) -> None:
    """Execute a SQL query against a dataset viewer."""
```
[src/huggingface_hub/cli/datasets.py:240-245]()

- **`dataset_id`**: The ID of the dataset.
- **`sql_query`**: The SQL query to execute.

Sources: [src/huggingface_hub/cli/datasets.py:240-245]()

### Spaces (`hf spaces`)

The `hf spaces` command group interacts specifically with Space repositories. This is covered in detail in [7.3.2. Spaces Management](#).

### Papers (`hf papers`)

The `hf papers` command group interacts with papers on the Hugging Face Hub.

#### List Papers (`hf papers ls`)

Lists daily papers on the Hub, with filtering options.

```python
@papers_cli.command("list | ls", ...)
def papers_ls(
    date: Annotated[str | None, Option(...)] = None,
    week: Annotated[str | None, Option(...)] = None,
    month: Annotated[str | None, Option(...)] = None,
    submitter: Annotated[str | None, Option(...)] = None,
    sort: Annotated[PaperSortEnum | None, Option(...)] = None,
    limit: LimitOpt = 50,
    token: TokenOpt = None,
) -> None:
    """List daily papers on the Hub."""
```
[src/huggingface_hub/cli/papers.py:49-86]()

- **`--date`**: Filter by specific date (YYYY-MM-DD or 'today').
- **`--week`**: Filter by ISO week (YYYY-WNN).
- **`--month`**: Filter by month (YYYY-MM).
- **`--submitter`**: Filter by username of the submitter.
- **`--sort`**: Sort results (e.g., `trending`).

Sources: [src/huggingface_hub/cli/papers.py:49-106]()

#### Search Papers (`hf papers search`)

Searches papers on the Hub by query string.

```python
@papers_cli.command("search", ...)
def papers_search(
    query: Annotated[str, Argument(...)],
    limit: LimitOpt = 20,
    token: TokenOpt = None,
) -> None:
    """Search papers on the Hub."""
```
[src/huggingface_hub/cli/papers.py:110-119]()

- **`query`**: The search query string.

Sources: [src/huggingface_hub/cli/papers.py:110-125]()

#### Paper Info (`hf papers info`)

Gets detailed information about a specific paper.

```python
@papers_cli.command("info", ...)
def papers_info(
    paper_id: Annotated[str, Argument(...)],
    token: TokenOpt = None,
) -> None:
    """Get info about a paper on the Hub."""
```
[src/huggingface_hub/cli/papers.py:129-134]()

- **`paper_id`**: The arXiv paper ID (e.g., `2502.08025`).

Sources: [src/huggingface_hub/cli/papers.py:129-147]()

#### Read Paper (`hf papers read`)

Reads a paper's content as Markdown.

```python
@papers_cli.command("read", ...)
def papers_read(
    paper_id: Annotated[str, Argument(...)],
    token: TokenOpt = None,
) -> None:
    """Read a paper as markdown."""
```
[src/huggingface_hub/cli/papers.py:150-155]()

- **`paper_id`**: The arXiv paper ID.

Sources: [src/huggingface_hub/cli/papers.py:150-167]()

### Collections (`hf collections`)

The `hf collections` command group interacts with collections on the Hugging Face Hub.

#### List Collections (`hf collections ls`)

Lists collections on the Hub, with filtering options.

```python
@collections_cli.command("list | ls", ...)
def collections_ls(
    owner: Annotated[str | None, Option(...)] = None,
    item: Annotated[str | None, Option(...)] = None,
    sort: Annotated[CollectionSort | None, Option(...)] = None,
    limit: LimitOpt = 10,
    token: TokenOpt = None,
) -> None:
    """List collections on the Hub."""
```
[src/huggingface_hub/cli/collections.py:38-62]()

- **`--owner`**: Filter by owner username or organization.
- **`--item`**: Filter collections containing a specific item (e.g., `models/gpt2`).
- **`--sort`**: Sort results (e.g., `last_modified`, `trending`).

Sources: [src/huggingface_hub/cli/collections.py:38-75]()

#### Collection Info (`hf collections info`)

Gets detailed information about a specific collection.

```python
@collections_cli.command("info", ...)
def collections_info(
    collection_slug: Annotated[str, Argument(...)],
    token: TokenOpt = None,
) -> None:
    """Get info about a collection on the Hub."""
```
[src/huggingface_hub/cli/collections.py:79-84]()

- **`collection_slug`**: The collection slug (e.g., `username/collection-slug`).

Sources: [src/huggingface_hub/cli/collections.py:79-91]()

#### Create Collection (`hf collections create`)

Creates a new collection on the Hub.

```python
@collections_cli.command("create", ...)
def collections_create(
    title: Annotated[str, Argument(...)],
    namespace: Annotated[str | None, Option(...)] = None,
    description: Annotated[str | None, Option(...)] = None,
    private: Annotated[bool, Option(...)] = False,
    exists_ok: Annotated[bool, Option(...)] = False,
    token: TokenOpt = None,
) -> None:
    """Create a new collection on the Hub."""
```
[src/huggingface_hub/cli/collections.py:95-121]()

- **`title`**: The title of the collection.
- **`--namespace`**: The owner (username or organization).
- **`--description`**: A description for the collection.
- **`--private`**: Create a private collection.

Sources: [src/huggingface_hub/cli/collections.py:95-132]()

#### Update Collection (`hf collections update`)

Updates a collection's metadata.

```python
@collections_cli.command("update", ...)
def collections_update(
    collection_slug: Annotated[str, Argument(...)],
    title: Annotated[str | None, Option(...)] = None,
    description: Annotated[str | None, Option(...)] = None,
    position: Annotated[int | None, Option(...)] = None,
    private: Annotated[bool | None, Option(...)] = None,
    theme: Annotated[str | None, Option(...)] = None,
    token: TokenOpt = None,
) -> None:
    """Update a collection's metadata on the Hub."""
```
[src/huggingface_hub/cli/collections.py:140-165]()

- **`collection_slug`**: The collection to update.
- **`--title`**, **`--description`**, **`--private`**, **`--theme`**: Fields to update.

Sources: [src/huggingface_hub/cli/collections.py:140-176]()

#### Delete Collection (`hf collections delete`)

Deletes a collection from the Hub.

```python
@collections_cli.command("delete", ...)
def collections_delete(
    collection_slug: Annotated[str, Argument(...)],
    missing_ok: Annotated[bool, Option(...)] = False,
    token: TokenOpt = None,
) -> None:
    """Delete a collection from the Hub."""
```
[src/huggingface_hub/cli/collections.py:180-193]()

- **`collection_slug`**: The collection to delete.
- **`--missing-ok`**: Do not raise an error if the collection doesn't exist.

Sources: [src/huggingface_hub/cli/collections.py:180-196]()

---

# Page: Cache Management Commands

# Cache Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/manage-cache.md](docs/source/en/guides/manage-cache.md)
- [src/huggingface_hub/cli/cache.py](src/huggingface_hub/cli/cache.py)
- [src/huggingface_hub/utils/_cache_manager.py](src/huggingface_hub/utils/_cache_manager.py)
- [tests/test_utils_cache.py](tests/test_utils_cache.py)

</details>



## Purpose and Scope

This page documents the CLI commands for managing the local Hugging Face Hub cache directory. These commands allow users to inspect cached repositories, remove unnecessary files, and verify data integrity. The commands operate on the cache structure described in [Cache Architecture](#2.5) and provide both interactive and programmatic interfaces for cache maintenance.

For information about downloading files (which populates the cache), see [File Download System](#2.2). For programmatic cache access without the CLI, see the cache management utilities in [Cache Architecture](#2.5).

## Cache Management Overview

The `hf cache` command group provides four primary operations:

| Command | Purpose | Typical Use Case |
|---------|---------|------------------|
| `hf cache ls` | List cached content | View what's taking up space |
| `hf cache rm` | Remove specific items | Delete unwanted repositories or revisions |
| `hf cache prune` | Remove detached revisions | Clean up old commits no longer referenced |
| `hf cache verify` | Verify file integrity | Check for corruption after download |

All commands respect the `HF_HOME` and `HF_HUB_CACHE` environment variables for locating the cache directory. The default location is `~/.cache/huggingface/hub/`.

Sources: [src/huggingface_hub/cli/cache.py:15-28](), [docs/source/en/guides/manage-cache.md:28-29]()

## Command Architecture

```mermaid
graph TB
    subgraph "CLI Commands"
        CacheCLI["cache_cli<br/>Typer app"]
        LS["cache_ls<br/>List command"]
        RM["cache_rm<br/>Remove command"]
        PRUNE["cache_prune<br/>Prune command"]
        VERIFY["cache_verify<br/>Verify command"]
    end
    
    subgraph "Core Operations"
        Scan["scan_cache_dir()<br/>Scans cache directory"]
        Collect["collect_cache_entries()<br/>Filters and sorts entries"]
        BuildIndex["build_cache_index()<br/>Creates lookup maps"]
        Summarize["summarize_deletions()<br/>Counts deletions"]
    end
    
    subgraph "Data Structures"
        HFCacheInfo["HFCacheInfo<br/>Overall cache state"]
        CachedRepoInfo["CachedRepoInfo<br/>Per-repository info"]
        CachedRevisionInfo["CachedRevisionInfo<br/>Per-revision info"]
        DeleteStrategy["DeleteCacheStrategy<br/>Deletion plan"]
    end
    
    subgraph "Output Formatting"
        TableFormat["print_cache_table()<br/>Table output"]
        JsonFormat["JSON serialization"]
        QuietFormat["Quiet mode<br/>IDs only"]
    end
    
    CacheCLI --> LS
    CacheCLI --> RM
    CacheCLI --> PRUNE
    CacheCLI --> VERIFY
    
    LS --> Scan
    LS --> Collect
    RM --> Scan
    RM --> BuildIndex
    PRUNE --> Scan
    VERIFY --> GetHfApi["get_hf_api()<br/>API client"]
    
    Scan --> HFCacheInfo
    HFCacheInfo --> CachedRepoInfo
    CachedRepoInfo --> CachedRevisionInfo
    RM --> Summarize
    
    Collect --> TableFormat
    Collect --> JsonFormat
    Collect --> QuietFormat
    
    HFCacheInfo --> DeleteStrategy
```

Sources: [src/huggingface_hub/cli/cache.py:34-54](), [src/huggingface_hub/cli/cache.py:86-114]()

## hf cache ls

The `cache_ls` command lists cached repositories or revisions with optional filtering, sorting, and output formatting.

### Basic Usage

```bash
# List all cached repositories
hf cache ls

# List individual revisions instead of aggregated repos
hf cache ls --revisions

# Filter by size (entries larger than 1GB)
hf cache ls --filter "size>1GB"

# Filter by repository type
hf cache ls --filter "type=model"

# Filter by access time (not accessed in 7 days)
hf cache ls --filter "accessed>7d"

# Combine multiple filters
hf cache ls --filter "size>1GB" --filter "type=model"

# Sort by size (descending)
hf cache ls --sort size:desc

# Limit results
hf cache ls --limit 10

# JSON output
hf cache ls --format json

# Quiet mode (IDs only)
hf cache ls --quiet
```

### Command Options

| Option | Type | Description |
|--------|------|-------------|
| `--cache-dir` | Path | Cache directory to scan (defaults to HF cache) |
| `--revisions` / `--no-revisions` | Flag | Include revisions instead of aggregated repos |
| `--filter` / `-f` | String | Filter expression (can be used multiple times) |
| `--format` | Enum | Output format: `table` or `json` |
| `--quiet` / `-q` | Flag | Print only IDs (repo IDs or revision hashes) |
| `--sort` | String | Sort key with optional `:asc` or `:desc` suffix |
| `--limit` | Integer | Limit number of results |

Sources: [src/huggingface_hub/cli/cache.py:202-278]()

### Filter Expressions

The `--filter` option accepts expressions in the format `key operator value`:

| Filter Type | Operators | Example | Description |
|-------------|-----------|---------|-------------|
| Size | `>`, `<`, `>=`, `<=`, `=` | `size>1GB` | Filter by disk size |
| Type | `=` | `type=model` | Filter by repo type (model/dataset/space) |
| Access Time | `>`, `<` | `accessed>7d` | Filter by last access time |
| Modified Time | `>`, `<` | `modified>30d` | Filter by last modification time |

Size values support units: `B`, `KB`, `MB`, `GB`, `TB`. Time values support units: `s`, `m`, `h`, `d`.

Sources: [src/huggingface_hub/cli/cache.py:61-63](), [src/huggingface_hub/cli/cache.py:357-511]()

### Sort Keys

Supported sort keys with their default ordering:

| Sort Key | Default Order | Description |
|----------|---------------|-------------|
| `accessed` | `desc` | Sort by last access time (newest first) |
| `modified` | `desc` | Sort by last modification time (newest first) |
| `size` | `desc` | Sort by disk size (largest first) |
| `name` | `asc` | Sort alphabetically by repo ID |

Append `:asc` or `:desc` to explicitly set the order (e.g., `name:desc` or `size:asc`).

Sources: [src/huggingface_hub/cli/cache.py:64-82]()

### Output Formats

**Table Format (default):**
```
REPO ID                             REPO TYPE   SIZE ON DISK   REFS          LAST_ACCESSED   LAST_MODIFIED
----------------------------------- ----------- -------------- ------------- --------------- ---------------
model/gpt2                          model       548.1M         main          5 days ago      5 days ago
dataset/glue                        dataset     120.5M         main          2 weeks ago     2 weeks ago
```

**JSON Format:**
```json
[
  {
    "repo_id": "gpt2",
    "repo_type": "model",
    "size_on_disk": 574668800,
    "refs": ["main"],
    "last_accessed": 1704067200.0,
    "last_modified": 1704067200.0
  }
]
```

**Quiet Format:**
```
gpt2
glue
```

Sources: [src/huggingface_hub/cli/cache.py:280-317]()

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant cache_ls
    participant scan_cache_dir
    participant compile_cache_filter
    participant collect_cache_entries
    participant Output
    
    User->>cache_ls: Execute command
    cache_ls->>scan_cache_dir: scan_cache_dir(cache_dir)
    scan_cache_dir-->>cache_ls: HFCacheInfo
    
    alt Filter provided
        cache_ls->>compile_cache_filter: compile_cache_filter(filter_expr)
        compile_cache_filter-->>cache_ls: filter_func
    end
    
    cache_ls->>collect_cache_entries: collect_cache_entries(cache_info, options)
    collect_cache_entries-->>cache_ls: (entries, repo_refs_map)
    
    alt Table format
        cache_ls->>Output: print_cache_table(entries)
    else JSON format
        cache_ls->>Output: json.dumps(entries)
    else Quiet format
        cache_ls->>Output: print(repo_id)
    end
    
    Output-->>User: Formatted output
```

Sources: [src/huggingface_hub/cli/cache.py:202-278](), [src/huggingface_hub/cli/cache.py:319-355]()

## hf cache rm

The `cache_rm` command removes specific cached repositories or revisions.

### Basic Usage

```bash
# Remove a repository by repo ID
hf cache rm model/user/model-name

# Remove a specific revision by commit hash
hf cache rm abc123def456...

# Remove multiple items
hf cache rm model/repo1 model/repo2 abc123def

# Dry run to preview deletions
hf cache rm model/repo --dry-run

# Skip confirmation prompt
hf cache rm model/repo --yes
```

### Command Options

| Option | Type | Description |
|--------|------|-------------|
| `targets` | List[String] | One or more repo IDs or revision hashes to remove |
| `--cache-dir` | Path | Cache directory to scan |
| `--dry-run` / `--no-dry-run` | Flag | Preview deletions without removing |
| `--yes` / `-y` | Flag | Skip confirmation prompt |

Sources: [src/huggingface_hub/cli/cache.py:657-764]()

### Target Resolution

The command accepts two types of targets:

1. **Repository IDs**: Format `type/namespace/repo_name` (e.g., `model/user/model`, `dataset/org/dataset`)
2. **Revision Hashes**: Full or partial commit hashes (e.g., `abc123def456...`)

The command builds lookup indices to resolve these targets:

```mermaid
graph LR
    subgraph "Target Resolution"
        Targets["User Input<br/>Targets"]
        RepoLookup["repo_lookup<br/>Map: type/id -> CachedRepoInfo"]
        RevisionLookup["revision_lookup<br/>Map: hash -> tuple(Repo, Revision)"]
    end
    
    subgraph "Resolution Process"
        ParseTarget["_parse_hf_uri_target()<br/>Parse target string"]
        CheckRepo["Check repo_lookup"]
        CheckRev["Check revision_lookup"]
        ResolveRefs["Resolve refs to hashes"]
    end
    
    subgraph "Deletion Strategy"
        DeleteRevisions["delete_revisions(hashes)"]
        Strategy["DeleteCacheStrategy"]
        Execute["execute()"]
    end
    
    Targets --> ParseTarget
    ParseTarget --> CheckRepo
    ParseTarget --> CheckRev
    
    CheckRepo --> RepoLookup
    CheckRev --> RevisionLookup
    
    ResolveRefs --> DeleteRevisions
    DeleteRevisions --> Strategy
    Strategy --> Execute
```

Sources: [src/huggingface_hub/cli/cache.py:145-159](), [src/huggingface_hub/cli/cache.py:162-175](), [src/huggingface_hub/cli/cache.py:657-764]()

### Deletion Summary

Before deletion, the command displays a summary:

```
┌──────────────────────────────────────────────────────────────┐
│ DELETION SUMMARY                                             │
├──────────────────────────────────────────────────────────────┤
│ Repositories to delete entirely:      2                     │
│ Revisions to delete partially:        3                     │
│ Total revisions to delete:             5                     │
│ Expected freed disk space:             1.2 GB               │
└──────────────────────────────────────────────────────────────┘
```

Sources: [src/huggingface_hub/cli/cache.py:897-905]()

### Dry Run Mode

Use `--dry-run` to preview what will be deleted without actually removing anything:

```bash
hf cache rm model/gpt2 --dry-run
```

This scans the cache, builds the deletion strategy, and displays the summary, but skips calling `strategy.execute()`.

Sources: [src/huggingface_hub/cli/cache.py:657-764]()

## hf cache prune

The `cache_prune` command removes detached revisions (commits no longer referenced by any branch or tag).

### Basic Usage

```bash
# Prune detached revisions
hf cache prune

# Preview what would be pruned
hf cache prune --dry-run

# Skip confirmation prompt
hf cache prune --yes
```

### Command Options

| Option | Type | Description |
|--------|------|-------------|
| `--cache-dir` | Path | Cache directory to scan |
| `--dry-run` / `--no-dry-run` | Flag | Preview deletions without removing |
| `--yes` / `-y` | Flag | Skip confirmation prompt |

Sources: [src/huggingface_hub/cli/cache.py:766-846]()

### Detached Revision Detection

A revision is considered "detached" if its `refs` set is empty. This typically happens when:

1. A branch is deleted after files are downloaded
2. Files are downloaded from a specific commit hash (not a branch)
3. A repository is renamed and old revisions remain

The prune command iterates through all cached repositories and identifies revisions with `len(revision.refs) == 0`:

```mermaid
graph TD
    subgraph "Prune Process"
        Start["scan_cache_dir()"]
        Iterate["Iterate repos"]
        CheckRefs["Check revision.refs"]
        Collect["Collect detached hashes"]
        Delete["delete_revisions(hashes)"]
    end
    
    subgraph "Revision States"
        Referenced["Referenced Revision<br/>refs: {'main', 'v1.0'}"]
        Detached["Detached Revision<br/>refs: {}"]
    end
    
    Start --> Iterate
    Iterate --> CheckRefs
    CheckRefs -->|refs not empty| Referenced
    CheckRefs -->|refs empty| Detached
    Detached --> Collect
    Collect --> Delete
```

Sources: [src/huggingface_hub/cli/cache.py:766-846]()

## hf cache verify

The `cache_verify` command verifies the integrity of cached files by comparing their checksums against the Hub.

### Basic Usage

```bash
# Verify a repository
hf cache verify user/model

# Verify a specific revision
hf cache verify user/model --revision main

# Verify a dataset
hf cache verify user/dataset --repo-type dataset

# Specify cache directory
hf cache verify user/model --cache-dir /path/to/cache

# JSON output
hf cache verify user/model --format json
```

### Command Options

| Option | Type | Description |
|--------|------|-------------|
| `repo_id` | String | Repository ID to verify |
| `--revision` | String | Git revision to verify (default: main) |
| `--repo-type` | Enum | Repository type: model, dataset, or space |
| `--cache-dir` | Path | Cache directory containing the files |
| `--format` | Enum | Output format: table or json |
| `--token` | String | Hugging Face access token |

Sources: [src/huggingface_hub/cli/cache.py:848-895]()

### Verification Process

The command delegates to `HfApi.verify_repo_checksums()`, which:

1. Locates the snapshot directory for the given revision
2. Computes SHA-256 hashes for all local files
3. Fetches file metadata from the Hub (including ETags)
4. Compares local hashes against Hub hashes
5. Reports mismatches, missing files, and extra files

```mermaid
sequenceDiagram
    participant User
    participant cache_verify
    participant HfApi
    participant LocalCache
    participant Hub
    
    User->>cache_verify: Execute command
    cache_verify->>HfApi: verify_repo_checksums(repo_id, revision)
    HfApi->>LocalCache: Locate snapshot directory
    LocalCache-->>HfApi: snapshot_path
    
    HfApi->>LocalCache: collect_local_files()
    LocalCache-->>HfApi: local_files with hashes
    
    HfApi->>Hub: get_paths_info(repo_id, paths)
    Hub-->>HfApi: file metadata with etags
    
    HfApi->>HfApi: verify_maps(local, remote)
    HfApi-->>cache_verify: FolderVerification
    
    alt Has mismatches or missing
        cache_verify->>User: Display errors
    else All valid
        cache_verify->>User: "All files verified successfully"
    end
```

Sources: [src/huggingface_hub/cli/cache.py:848-895]()

### Verification Output

**Success:**
```
✓ All 245 files in user/model (revision: main) verified successfully.
```

**With Mismatches:**
```
✗ Verification failed for user/model (revision: main)

Mismatches (2 files):
  - config.json (expected: abc123..., got: def456...)
  - pytorch_model.bin (expected: 789abc..., got: 012def...)

Missing from local (1 file):
  - tokenizer.json

Extra in local (1 file):
  - temp.txt
```

**JSON Output:**
```json
{
  "revision": "main",
  "checked_count": 245,
  "mismatches": [
    {"path": "config.json", "expected": "abc123...", "got": "def456..."}
  ],
  "missing_paths": ["tokenizer.json"],
  "extra_paths": ["temp.txt"],
  "verified_path": "/home/user/.cache/huggingface/hub/models--user--model/snapshots/abc123..."
}
```

Sources: [src/huggingface_hub/cli/cache.py:848-895]()

## Programmatic Cache Management

While the CLI provides convenient commands, the underlying cache management functions can be used programmatically:

### Scanning the Cache

```python
from huggingface_hub.utils import scan_cache_dir

# Scan the default cache directory
cache_info = scan_cache_dir()

# Print summary
print(f"Total repos: {len(cache_info.repos)}")
print(f"Total size: {cache_info.size_on_disk_str}")

# Iterate through repositories
for repo in cache_info.repos:
    print(f"{repo.repo_id}: {repo.size_on_disk_str}")
    for revision in repo.revisions:
        print(f"  {revision.commit_hash}: {revision.refs}")
```

Sources: [src/huggingface_hub/utils/_cache_manager.py:340-341](), [tests/test_utils_cache.py:73-74]()

### Deleting Cache Entries

```python
from huggingface_hub.utils import scan_cache_dir

# Scan cache
cache_info = scan_cache_dir()

# Delete specific revisions
strategy = cache_info.delete_revisions("abc123def456", "789012ghi345")

# Preview what will be deleted
print(f"Will free: {strategy.expected_freed_size_str}")

# Execute deletion
strategy.execute()
```

Sources: [src/huggingface_hub/utils/_cache_manager.py:340-341]()

### Building Custom Filters

```python
from huggingface_hub.utils import scan_cache_dir
from datetime import datetime, timedelta

cache_info = scan_cache_dir()

# Find repos not accessed in 30 days
cutoff = datetime.now().timestamp() - (30 * 24 * 3600)
old_repos = [
    repo for repo in cache_info.repos
    if repo.last_accessed < cutoff
]

# Delete old repos
hashes = [
    rev.commit_hash
    for repo in old_repos
    for rev in repo.revisions
]
strategy = cache_info.delete_revisions(*hashes)
strategy.execute()
```

Sources: [src/huggingface_hub/utils/_cache_manager.py:340-341]()

## Implementation Details

### Data Structure Hierarchy

```mermaid
graph TD
    subgraph "Cache Information Hierarchy"
        HFCacheInfo["HFCacheInfo<br/>Top-level cache state"]
        CachedRepoInfo["CachedRepoInfo<br/>Per-repository info"]
        CachedRevisionInfo["CachedRevisionInfo<br/>Per-revision info"]
        CachedFileInfo["CachedFileInfo<br/>Per-file info"]
    end
    
    subgraph "Attributes"
        HFAttrs["repos: frozenset<br/>size_on_disk: int<br/>size_on_disk_str: str"]
        RepoAttrs["repo_id: str<br/>repo_type: str<br/>repo_path: Path<br/>size_on_disk: int<br/>nb_files: int<br/>revisions: frozenset<br/>refs: frozenset<br/>last_accessed: float<br/>last_modified: float"]
        RevAttrs["commit_hash: str<br/>snapshot_path: Path<br/>size_on_disk: int<br/>files: frozenset<br/>refs: frozenset<br/>last_modified: float"]
        FileAttrs["file_name: str<br/>file_path: Path<br/>blob_path: Path<br/>size_on_disk: int<br/>blob_last_accessed: float<br/>blob_last_modified: float"]
    end
    
    HFCacheInfo --> HFAttrs
    HFCacheInfo --> CachedRepoInfo
    CachedRepoInfo --> RepoAttrs
    CachedRepoInfo --> CachedRevisionInfo
    CachedRevisionInfo --> RevAttrs
    CachedRevisionInfo --> CachedFileInfo
    CachedFileInfo --> FileAttrs
```

Sources: [src/huggingface_hub/utils/_cache_manager.py:39-192]()

### Cache Scanning Algorithm

The `scan_cache_dir()` function walks the cache directory structure:

1. **Locate cache root**: `~/.cache/huggingface/hub/` (or `HF_HUB_CACHE`)
2. **Find repository directories**: `models--namespace--repo/`, `datasets--namespace--repo/`
3. **Parse snapshots**: `snapshots/{commit_hash}/` directories
4. **Resolve refs**: `refs/{branch}` files containing commit hashes
5. **Collect file metadata**: Size, access time, modification time
6. **Build hierarchy**: Aggregate data from files → revisions → repos

Sources: [src/huggingface_hub/utils/_cache_manager.py:340-341](), [docs/source/en/guides/manage-cache.md:20-107]()

### Deletion Strategy

The `DeleteCacheStrategy` class implements safe deletion:

```mermaid
graph TD
    subgraph "Deletion Strategy"
        Input["Revision hashes to delete"]
        AnalyzeRefs["Analyze refs"]
        ClassifyRepos["Classify repos"]
        BuildOps["Build operations"]
        Execute["execute()"]
    end
    
    subgraph "Classification"
        FullDelete["Full repo deletion<br/>All revisions deleted"]
        PartialDelete["Partial deletion<br/>Some revisions remain"]
    end
    
    subgraph "Operations"
        DeleteSnapshot["Delete snapshot dir"]
        DeleteRefs["Delete ref files"]
        DeleteBlobs["Delete orphaned blobs"]
        DeleteRepo["Delete repo dir"]
    end
    
    Input --> AnalyzeRefs
    AnalyzeRefs --> ClassifyRepos
    ClassifyRepos --> FullDelete
    ClassifyRepos --> PartialDelete
    
    FullDelete --> BuildOps
    PartialDelete --> BuildOps
    
    BuildOps --> DeleteSnapshot
    BuildOps --> DeleteRefs
    BuildOps --> DeleteBlobs
    BuildOps --> DeleteRepo
    
    DeleteSnapshot --> Execute
    DeleteRefs --> Execute
    DeleteBlobs --> Execute
    DeleteRepo --> Execute
```

The strategy ensures:
- **Ref consistency**: Updates or removes ref files pointing to deleted revisions
- **Blob cleanup**: Removes blobs no longer referenced by any snapshot
- **Directory cleanup**: Removes empty directories after deletion
- **Atomicity**: Operations are grouped to minimize inconsistent states

Sources: [src/huggingface_hub/utils/_cache_manager.py:700-1000]()

### Filter Compilation

The `_FILTER_PATTERN` regex and `_ALLOWED_OPERATORS`, `_FILTER_KEYS` constants define the filter syntax. The `compile_cache_filter()` function parses filter expressions and returns a callable predicate:

```python
# Filter expression: "size>1GB"
# Compiles to: lambda entry: entry.size_on_disk > 1_000_000_000

# Filter expression: "type=model"
# Compiles to: lambda entry: entry.repo_type == "model"

# Filter expression: "accessed>7d"
# Compiles to: lambda entry: (now - entry.last_accessed) > (7 * 86400)
```

The compiler supports:
- **Size comparisons**: `>`, `<`, `>=`, `<=`, `=` with unit parsing (B, KB, MB, GB, TB)
- **Type matching**: `=` operator for exact string match
- **Time comparisons**: `>`, `<` for relative time with unit parsing (s, m, h, d)
- **Attribute access**: Validates attributes exist on the entry object

Sources: [src/huggingface_hub/cli/cache.py:61-63](), [src/huggingface_hub/cli/cache.py:357-511]()

### Collection and Sorting

The `collect_cache_entries()` function implements the filtering and sorting pipeline:

```mermaid
graph LR
    subgraph "Collection Pipeline"
        HFCacheInfo["HFCacheInfo<br/>Input"]
        ExpandRevs["Expand to revisions<br/>if requested"]
        ApplyFilter["Apply filter predicate"]
        ApplySort["Sort by key"]
        ApplyLimit["Apply limit"]
        Output["Entries list"]
    end
    
    HFCacheInfo --> ExpandRevs
    ExpandRevs --> ApplyFilter
    ApplyFilter --> ApplySort
    ApplySort --> ApplyLimit
    ApplyLimit --> Output
```

The function handles:
- **Aggregation vs. expansion**: Repos can be listed as aggregates or expanded into individual revisions
- **Multi-level sorting**: Supports primary and secondary sort keys
- **Filtering at correct level**: Filters apply to the entry type (repo or revision)
- **Efficient limiting**: Short-circuits iteration after reaching the limit

Sources: [src/huggingface_hub/cli/cache.py:182-186](), [src/huggingface_hub/cli/cache.py:319-355]()

---

# Page: Jobs and Compute System

# Jobs and Compute System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/_toctree.yml](docs/source/en/_toctree.yml)
- [docs/source/en/guides/cli.md](docs/source/en/guides/cli.md)
- [docs/source/en/guides/jobs.md](docs/source/en/guides/jobs.md)
- [docs/source/en/package_reference/cli.md](docs/source/en/package_reference/cli.md)
- [docs/source/en/package_reference/jobs.md](docs/source/en/package_reference/jobs.md)
- [src/huggingface_hub/_jobs_api.py](src/huggingface_hub/_jobs_api.py)
- [src/huggingface_hub/cli/_cli_utils.py](src/huggingface_hub/cli/_cli_utils.py)
- [src/huggingface_hub/cli/jobs.py](src/huggingface_hub/cli/jobs.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_jobs_api.py](tests/test_jobs_api.py)

</details>



The Jobs system enables running compute workloads on Hugging Face infrastructure through CLI commands (`hf jobs`) or Python API methods. Jobs execute Docker containers with custom commands, run UV scripts (Python scripts with inline dependencies), or operate on recurring schedules. The system manages job lifecycle, hardware provisioning, environment configuration, and log/metrics streaming.

**Availability**: Jobs require [Pro subscription](https://huggingface.co/pro) or [Team/Enterprise organization](https://huggingface.co/enterprise) membership.

**Related Pages**: See [Command Line Interface](#7) for general CLI usage. See [Core API Client (HfApi)](#2) for the underlying HTTP client.

## System Architecture

Title: **Jobs System Architecture and Code Entities**

```mermaid
graph TB
    subgraph "CLI Entry Points"
        jobs_cli["jobs_cli<br/>(typer app)"]
        jobs_run["jobs_run()"]
        jobs_uv_run["jobs_uv_run()"]
        scheduled_jobs_cli["scheduled_jobs_cli"]
    end
    
    subgraph "Python API (HfApi)"
        run_job["HfApi.run_job()"]
        run_uv_job["HfApi.run_uv_job()"]
        create_scheduled_job["HfApi.create_scheduled_job()"]
        list_jobs["HfApi.list_jobs()"]
        inspect_job["HfApi.inspect_job()"]
        cancel_job["HfApi.cancel_job()"]
        fetch_job_logs["HfApi.fetch_job_logs()"]
        fetch_job_metrics["HfApi.fetch_job_metrics()"]
    end
    
    subgraph "Core Data Structures"
        JobSpec["JobSpec<br/>docker_image/space_id<br/>command, environment<br/>flavor, timeout"]
        JobInfo["JobInfo<br/>id, status, owner<br/>created_at, url"]
        JobStatus["JobStatus<br/>stage: JobStage<br/>message"]
        ScheduledJobInfo["ScheduledJobInfo<br/>job_spec, schedule<br/>suspend, concurrency"]
    end
    
    subgraph "Hub Backend"
        JobsAPI["Jobs API<br/>/jobs/create<br/>/jobs/{namespace}/{id}<br/>/jobs/{namespace}/{id}/logs"]
        Compute["HF Compute Infrastructure<br/>SpaceHardware flavors<br/>Docker runtime"]
    end
    
    jobs_run --> run_job
    jobs_uv_run --> run_uv_job
    scheduled_jobs_cli --> create_scheduled_job
    
    run_job --> JobSpec
    run_uv_job --> JobSpec
    create_scheduled_job --> JobSpec
    
    JobSpec --> JobsAPI
    JobsAPI --> Compute
    Compute --> JobInfo
    
    list_jobs --> JobsAPI
    inspect_job --> JobsAPI
    fetch_job_logs --> JobsAPI
    
    JobInfo --> JobStatus
```

The system has three layers:

1.  **User Interfaces**: CLI commands in `jobs_cli` [src/huggingface_hub/cli/jobs.py:299]() and Python methods in `HfApi`
2.  **Data Layer**: `JobSpec` for job configuration [src/huggingface_hub/_jobs_api.py:148-171](), `JobInfo` for job state [src/huggingface_hub/_jobs_api.py:59-146]()
3.  **Execution Layer**: Hub's Jobs API and compute infrastructure

**Sources**: [src/huggingface_hub/cli/jobs.py:299-800](), [src/huggingface_hub/_jobs_api.py:25-302](), [docs/source/en/guides/jobs.md:1-450]()

## CLI Command Structure

Title: **Jobs CLI Command Tree with Function Names**

```mermaid
graph TB
    hf["hf CLI"]
    jobs_cli["jobs_cli<br/>(typer app)"]
    
    hf --> jobs_cli
    
    jobs_cli --> jobs_run["run<br/>@jobs_cli.command<br/>jobs_run()"]
    jobs_cli --> jobs_uv_run["uv run<br/>@uv_cli.command<br/>jobs_uv_run()"]
    jobs_cli --> jobs_ps["ps<br/>@jobs_cli.command<br/>jobs_ps()"]
    jobs_cli --> jobs_logs["logs<br/>@jobs_cli.command<br/>jobs_logs()"]
    jobs_cli --> jobs_stats["stats<br/>@jobs_cli.command<br/>jobs_stats()"]
    jobs_cli --> jobs_inspect["inspect<br/>@jobs_cli.command<br/>jobs_inspect()"]
    jobs_cli --> jobs_cancel["cancel<br/>@jobs_cli.command<br/>jobs_cancel()"]
    jobs_cli --> jobs_hardware["hardware<br/>@jobs_cli.command<br/>jobs_hardware()"]
    
    jobs_cli --> scheduled_jobs_cli["scheduled<br/>scheduled_jobs_cli"]
    
    scheduled_jobs_cli --> sched_run["run<br/>scheduled_jobs_run()"]
    scheduled_jobs_cli --> sched_uv["uv run<br/>scheduled_jobs_uv_run()"]
    scheduled_jobs_cli --> sched_ps["ps<br/>scheduled_jobs_ps()"]
    scheduled_jobs_cli --> sched_inspect["inspect<br/>scheduled_jobs_inspect()"]
    scheduled_jobs_cli --> sched_suspend["suspend<br/>scheduled_jobs_suspend()"]
    scheduled_jobs_cli --> sched_resume["resume<br/>scheduled_jobs_resume()"]
    scheduled_jobs_cli --> sched_delete["delete<br/>scheduled_jobs_delete()"]
```

All commands are defined in [src/huggingface_hub/cli/jobs.py]():
- `jobs_cli` created at line 299 using `typer_factory()`
- `uv_cli` (for UV commands) at line 446
- `scheduled_jobs_cli` (for scheduled jobs) at line 548
- Command functions throughout the file with `@jobs_cli.command()` decorators

**Sources**: [src/huggingface_hub/cli/jobs.py:299-800](), [src/huggingface_hub/cli/hf.py:28]()

## Running Standard Docker Jobs

Standard jobs execute arbitrary commands in Docker containers. The container image can be sourced from Docker Hub or from Hugging Face Spaces.

### Basic Job Execution

```mermaid
sequenceDiagram
    participant User
    participant RunCommand
    participant HfApi
    participant JobsAPI as "HF Jobs API<br/>/jobs/create"
    participant Infrastructure as "HF Infrastructure"
    
    User->>RunCommand: hf jobs run<br/>image command --env --secrets
    RunCommand->>RunCommand: Parse env/secrets from<br/>--env-file, --secrets-file<br/>load_dotenv()
    RunCommand->>HfApi: run_job(image, command,<br/>env, secrets, flavor, timeout)
    HfApi->>HfApi: _create_job_spec()<br/>Parse image source<br/>Format timeout
    HfApi->>JobsAPI: POST with JobSpec<br/>dockerImage/spaceId<br/>command, environment
    JobsAPI->>Infrastructure: Provision hardware<br/>Pull image<br/>Start container
    Infrastructure-->>HfApi: JobInfo with job.id
    HfApi-->>User: Display job.url
    
    alt Detached Mode (--detach)
        User->>User: Exit immediately
    else Attached Mode
        User->>HfApi: fetch_job_logs(job.id)
        Infrastructure-->>User: Stream logs to stdout
    end
```

**Sources**: [src/huggingface_hub/cli/jobs.py:120-161](), [src/huggingface_hub/_jobs_api.py:263-302](), [docs/source/en/guides/jobs.md:44-104]()

### Image Source Resolution

Jobs support multiple container image sources, distinguished by URL patterns:

| Image Pattern | Resolution | Example |
|---------------|------------|---------|
| `docker/image:tag` | Docker Hub | `python:3.12` |
| `registry.io/image` | Custom registry | `pytorch/pytorch:2.6.0-cuda12.4` |
| `https://huggingface.co/spaces/user/space` | HF Space | `hf.co/spaces/lhoestq/duckdb` |
| `hf.co/spaces/user/space` | HF Space (shorthand) | `hf.co/spaces/lhoestq/duckdb` |

The resolution logic is in [src/huggingface_hub/_jobs_api.py:99-104](). If the image starts with specific HF Space URL prefixes, the `space_id` field is set instead of `docker_image` in the `JobSpec`.

**Sources**: [src/huggingface_hub/_jobs_api.py:99-104](), [docs/source/en/guides/cli.md:608-623]()

### Environment and Secrets Management

Jobs distinguish between regular environment variables and secrets:

```mermaid
graph TB
    subgraph "Environment Variables"
        EnvFlag["--env KEY=value"]
        EnvFile["--env-file .env"]
        EnvDict["env: Dict[str, str]"]
    end
    
    subgraph "Secrets (Encrypted)"
        SecretFlag["--secrets KEY=value<br/>--secrets HF_TOKEN"]
        SecretFile["--secrets-file .env.secrets"]
        SecretDict["secrets: Dict[str, str]"]
    end
    
    subgraph "Dotenv Parsing"
        LoadDotenv["load_dotenv()<br/>Supports quotes, comments<br/>export keyword"]
        ExtendedEnviron["_get_extended_environ()<br/>Includes HF_TOKEN from<br/>token file if unset"]
    end
    
    EnvFlag --> LoadDotenv
    EnvFile --> LoadDotenv
    LoadDotenv --> EnvDict
    
    SecretFlag --> ExtendedEnviron
    SecretFile --> ExtendedEnviron
    ExtendedEnviron --> LoadDotenv
    LoadDotenv --> SecretDict
    
    EnvDict --> JobSpec["JobSpec.environment"]
    SecretDict --> JobSpec2["JobSpec.secrets<br/>(server-side encrypted)"]
```

The `_get_extended_environ()` function [src/huggingface_hub/cli/_cli_utils.py:58-61]() extends the environment with the HF token from the token file if the `HF_TOKEN` environment variable is not set. This allows `--secrets HF_TOKEN` to automatically retrieve the locally stored token.

The `load_dotenv()` utility [src/huggingface_hub.utils._dotenv:6-55]() parses dotenv format strings, handling:
- Quoted values (single and double quotes)
- Escape sequences (`\n`, `\t`, `\\`, etc.)
- Comments (lines starting with `#` or inline after `#`)
- Export keyword (`export KEY=value`)
- Key-only entries that retrieve from provided environment

**Sources**: [src/huggingface_hub/cli/jobs.py:120-161](), [src/huggingface_hub/cli/_cli_utils.py:58-61](), [src/huggingface_hub.utils._dotenv:6-55](), [docs/source/en/guides/jobs.md:279-303]()

## UV Script Jobs (Experimental)

UV jobs execute Python scripts that declare their dependencies inline using UV's script format. This eliminates the need for separate `requirements.txt` files and makes scripts self-contained.

### UV Job Workflow

```mermaid
graph TB
    LocalScript["Local UV Script<br/>my_script.py<br/>inline dependencies"]
    RemoteScript["Remote UV Script<br/>URL to .py file"]
    Command["Python Command<br/>python -c '...'"]
    
    subgraph "UV Job Creation"
        UVCommand["UvCommand"]
        RepoCheck{"--repo specified?"}
        CreateRepo["create_repo()<br/>ephemeral or persistent"]
        UploadScript["upload_file()<br/>Upload script to repo"]
        BuildCommand["Build UV command<br/>uv run --with deps script.py"]
    end
    
    subgraph "Job Execution"
        RunJob["run_job()<br/>image: UV base image<br/>command: uv run ..."]
        JobExecution["Execute on HF infrastructure<br/>UV installs dependencies<br/>Runs script"]
    end
    
    LocalScript --> UVCommand
    RemoteScript --> UVCommand
    Command --> UVCommand
    
    UVCommand --> RepoCheck
    RepoCheck -->|No| CreateRepo
    CreateRepo --> UploadScript
    RepoCheck -->|Yes| UploadScript
    UploadScript --> BuildCommand
    BuildCommand --> RunJob
    RunJob --> JobExecution
```

**Sources**: [src/huggingface_hub/cli/jobs.py:517-546](), [docs/source/en/guides/jobs.md:305-331]()

### UV Script Repository Management

UV jobs require the script to be in a Hugging Face repository. The system handles this automatically:

1.  **Ephemeral Mode** (no `--repo` specified): Creates a temporary repository with name format `uv-scripts-{unique_id}` under the user's namespace. The repository is created with `private=True` and `exist_ok=True`. [src/huggingface_hub/cli/jobs.py:517-546]()

2.  **Persistent Mode** (`--repo my-scripts`): Uses the specified repository, creating it if it doesn't exist. This allows scripts to be organized and reused.

3.  **Remote URL Mode**: If the script argument is a URL, it's downloaded and then uploaded to a repository following the ephemeral/persistent logic above.

The script is uploaded with a filename derived from the original script name or a generated name for commands. [src/huggingface_hub/cli/jobs.py:517-546]()

**Sources**: [src/huggingface_hub/cli/jobs.py:517-546](), [docs/source/en/guides/cli.md:730-758]()

### UV Docker Image Selection

By default, UV jobs use the `ghcr.io/astral-sh/uv:python3.12-bookworm` image. Users can specify a custom image with `--image` if they need a specific environment (e.g., ML frameworks pre-installed):

```bash
hf jobs uv run --image vllm/vllm-openai:latest script.py
```

The custom image must have `uv` pre-installed. [docs/source/en/guides/jobs.md:333-352]()

**Sources**: [docs/source/en/guides/jobs.md:333-352](), [src/huggingface_hub/_jobs_api.py:96]()

## Scheduled Jobs

Scheduled jobs run on a recurring schedule using cron syntax or predefined intervals. They wrap either standard Docker jobs or UV jobs.

### Schedule Expression Format

| Expression | Meaning | CRON Equivalent |
|------------|---------|-----------------|
| `@annually` / `@yearly` | Once per year | `0 0 1 1 *` |
| `@monthly` | Once per month | `0 0 1 * *` |
| `@weekly` | Once per week | `0 0 * * 0` |
| `@daily` | Once per day | `0 0 * * *` |
| `@hourly` | Once per hour | `0 * * * *` |
| `*/5 * * * *` | Every 5 minutes | Custom CRON |
| `0 9 * * 1` | 9 AM every Monday | Custom CRON |

**Sources**: [docs/source/en/guides/cli.md:763-780](), [docs/source/en/guides/jobs.md:354-387]()

### Scheduled Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: create_scheduled_job()
    
    Created --> Active: Job created with<br/>suspend=false (default)
    Created --> Suspended: Job created with<br/>suspend=true
    
    Active --> Suspended: suspend_scheduled_job()
    Suspended --> Active: resume_scheduled_job()
    
    Active --> ExecutingJob: Schedule trigger
    ExecutingJob --> Active: Job completes
    
    Active --> Deleted: delete_scheduled_job()
    Suspended --> Deleted: delete_scheduled_job()
    
    Deleted --> [*]
    
    note right of Active
        status.next_job_run_at
        indicates next execution
    end note
    
    note right of ExecutingJob
        status.last_job contains
        ID and timestamp of
        last execution
    end note
```

**Sources**: [src/huggingface_hub/_jobs_api.py:183-261](), [docs/source/en/guides/jobs.md:390-412]()

### Scheduled Job Data Structures

Scheduled jobs use specialized data structures:

-   **`ScheduledJobInfo`** [src/huggingface_hub/_jobs_api.py:196-261](): Contains `id`, `created_at`, `job_spec`, `schedule`, `suspend`, `concurrency`, `status`, `owner`
-   **`ScheduledJobStatus`** [src/huggingface_hub/_jobs_api.py:184-193](): Contains `last_job` (ID and timestamp of last execution) and `next_job_run_at` (scheduled time for next run)
-   **`JobSpec`** [src/huggingface_hub/_jobs_api.py:148-171](): Shared specification for the job to execute, containing `docker_image`/`space_id`, `command`, `environment`, `secrets`, `flavor`, `timeout`

The `concurrency` flag controls whether multiple instances of the job can run simultaneously. [src/huggingface_hub/_jobs_api.py:196-261]()

**Sources**: [src/huggingface_hub/_jobs_api.py:148-261]()

## Job Management Operations

### Listing Jobs

The `hf jobs ps` command lists jobs with Docker-style filtering:

```mermaid
graph TB
    ListJobs["list_jobs(namespace)"]
    Jobs["List of JobInfo"]
    
    Filters["Filters<br/>-f key=value<br/>-f status=running"]
    AllFlag["--all flag<br/>(show completed)"]
    Format["--format template<br/>Custom output format"]
    
    ListJobs --> Jobs
    Jobs --> FilterLogic["Filter Logic<br/>_matches_filters()"]
    Filters --> FilterLogic
    AllFlag --> FilterLogic
    
    FilterLogic --> FilteredJobs["Filtered Jobs"]
    FilteredJobs --> OutputLogic["Output Logic<br/>_print_output()"]
    Format --> OutputLogic
    
    OutputLogic --> Tabular["Tabular Output<br/>_tabulate()<br/>JOB ID | IMAGE | COMMAND | CREATED | STATUS"]
    OutputLogic --> CustomFormat["Custom Format<br/>{{.id}} {{.status}}"]
```

The filtering supports:
- Exact substring matching: `-f status=running`
- Wildcard patterns: `-f image=python*`
- Multiple filters: `-f status=running -f image=pytorch*`

**Sources**: [src/huggingface_hub/cli/jobs.py:216-378](), [tests/test_cli.py:1196-1384]()

### Job Status and Lifecycle

Title: **Job Status Enumeration (JobStage)**

Jobs progress through stages defined in the `JobStage` enum [src/huggingface_hub/_jobs_api.py:71-90]():

| JobStage Value | Description |
|----------------|-------------|
| `RUNNING` | Job is executing |
| `COMPLETED` | Job finished successfully |
| `ERROR` | Job failed with error |
| `CANCELED` | User canceled job |
| `DELETED` | Job was deleted |
| `SCHEDULING` | Job is waiting to be scheduled |

The `JobStatus` dataclass [src/huggingface_hub/_jobs_api.py:108-113]() combines `stage` (a `JobStage` enum value) with an optional `message` string for additional context.

**Sources**: [src/huggingface_hub/_jobs_api.py:71-113](), [docs/source/en/package_reference/jobs.md:27-34]()

### Job Inspection, Logs, and Metrics

Title: **Job Monitoring Flow**

```mermaid
sequenceDiagram
    participant User
    participant jobs_inspect["jobs_inspect()"]
    participant jobs_logs["jobs_logs()"]
    participant jobs_stats["jobs_stats()"]
    participant HfApi
    participant JobsAPI["Hub Jobs API"]
    
    User->>jobs_inspect: hf jobs inspect job_id
    jobs_inspect->>jobs_inspect: _parse_namespace_from_job_id()
    jobs_inspect->>HfApi: inspect_job(job_id, namespace)
    HfApi->>JobsAPI: GET /jobs/{namespace}/{job_id}
    JobsAPI-->>HfApi: JobInfo JSON
    HfApi-->>jobs_inspect: JobInfo object
    jobs_inspect->>User: print(json.dumps(asdict(job)))
    
    User->>jobs_logs: hf jobs logs job_id --follow
    jobs_logs->>HfApi: fetch_job_logs(job_id, namespace, follow=True)
    HfApi->>JobsAPI: GET /jobs/{namespace}/{job_id}/logs (SSE)
    
    loop Stream logs
        JobsAPI-->>HfApi: Log line event
        HfApi-->>jobs_logs: Yield log line
        jobs_logs->>User: print(log)
    end
    
    User->>jobs_stats: hf jobs stats job_id
    jobs_stats->>HfApi: fetch_job_metrics(job_id, namespace)
    HfApi->>JobsAPI: GET /jobs/{namespace}/{job_id}/metrics (SSE)
    
    loop Stream metrics
        JobsAPI-->>HfApi: Metrics update
        HfApi-->>jobs_stats: Yield metrics dict
        jobs_stats->>jobs_stats: Format: cpu_usage_pct, memory, gpu, net
        jobs_stats->>User: Display table
    end
```

**Command Functions**:
- `jobs_inspect()` [src/huggingface_hub/cli/jobs.py:431-445]() - Returns complete `JobInfo` as JSON
- `jobs_logs()` [src/huggingface_hub/cli/jobs.py:363-411]() - Streams logs using SSE, supports `--follow` and `--tail`
- `jobs_stats()` [src/huggingface_hub/cli/jobs.py:481-579]() - Streams resource metrics (CPU, memory, GPU, network)

**Namespace Parsing**: `_parse_namespace_from_job_id()` [src/huggingface_hub/cli/jobs.py:74-99]() extracts namespace from `namespace/job_id` format or uses provided `--namespace`.

**Sources**: [src/huggingface_hub/cli/jobs.py:74-99](), [src/huggingface_hub/cli/jobs.py:363-579](), [docs/source/en/guides/jobs.md:106-150]()

## Hardware Selection (Flavors)

Jobs run on hardware configurations called "flavors". Specify via `--flavor` CLI argument or `flavor` Python parameter.

### Available Flavors

| Category | Flavors | Typical Use Cases |
|----------|---------|-------------------|
| **CPU** | `cpu-basic`, `cpu-upgrade`, `cpu-performance`, `cpu-xl` | Scripts, data processing |
| **GPU (NVIDIA T4)** | `t4-small`, `t4-medium` | Light inference, small training |
| **GPU (NVIDIA L4)** | `l4x1`, `l4x4` | ML training, inference |
| **GPU (NVIDIA L40S)** | `l40sx1`, `l40sx4`, `l40sx8` | ML training, inference |
| **GPU (NVIDIA A10G)** | `a10g-small`, `a10g-large`, `a10g-largex2`, `a10g-largex4` | Model training, fine-tuning |
| **GPU (NVIDIA A100)** | `a100-large`, `a100x4`, `a100x8` | Large model training |
| **GPU (NVIDIA H200)** | `h200`, `h200x2`, `h200x4`, `h200x8` | Cutting-edge large model training |
| **GPU (NVIDIA RTX 6000 Ada)** | `rtx-pro-6000`, `rtx-pro-6000x2`, `rtx-pro-6000x4`, `rtx-pro-6000x8` | Professional ML workloads |

**Default**: `cpu-basic`

**Implementation**: Flavors are values from the `JobHardware` enum [src/huggingface_hub/_jobs_api.py:28-69](). The `jobs_hardware()` command [src/huggingface_hub/cli/jobs.py:845-857]() lists available flavors.

**Sources**: [src/huggingface_hub/_jobs_api.py:28-69](), [src/huggingface_hub/cli/jobs.py:845-857](), [docs/source/en/guides/jobs.md:164-215]()

## Timeout Configuration

Jobs have a default timeout of 30 minutes. For long-running workloads like model training, the timeout must be explicitly configured.

### Timeout Specification Format

The `timeout` parameter accepts:

1.  **Integer/float**: Interpreted as seconds
    ```python
    run_job(..., timeout=7200)  # 2 hours
    ```

2.  **String with units**: `s` (seconds), `m` (minutes), `h` (hours), `d` (days)
    ```python
    run_job(..., timeout="2h")    # 2 hours
    run_job(..., timeout="90m")   # 90 minutes
    run_job(..., timeout="1.5h")  # 1.5 hours
    ```

The conversion logic [src/huggingface_hub/_jobs_api.py:283-288]() multiplies the numeric value by the time unit factor to produce seconds, which is stored in `JobSpec.timeoutSeconds`.

**Sources**: [src/huggingface_hub/_jobs_api.py:283-288](), [docs/source/en/guides/jobs.md:201-277]()

## Namespace and Ownership

Jobs belong to a namespace (user or organization):

1.  **User namespace** (default): Jobs under your username
2.  **Organization namespace**: Jobs under an org where you have write access

Specify namespace via `--namespace` CLI option or `namespace` Python parameter. If omitted, uses current user's namespace.

### Namespace Parsing from Job IDs

The `_parse_namespace_from_job_id()` function [src/huggingface_hub/cli/jobs.py:74-99]() allows copying job IDs from the Hub UI in `namespace/job_id` format:

```python
# Input: "username/abc123" or "abc123"
# Output: job_id="abc123", namespace="username" (or None)
```

If both `namespace/job_id` format and `--namespace` are provided, they must match or a `CLIError` is raised.

**Data Structure**: `JobOwner` [src/huggingface_hub/_jobs_api.py:116-120]() tracks owner `id`, `name`, and `type` (user or org).

**Sources**: [src/huggingface_hub/cli/jobs.py:74-99](), [src/huggingface_hub/_jobs_api.py:116-120](), [docs/source/en/guides/jobs.md:48-77]()

## Volumes

Jobs can mount volumes to access data from Hugging Face Hub repositories or local directories.

### Volume Specification

Volumes are specified using the `-v` or `--volume` flag in the CLI, or the `volumes` parameter in the Python API. The format is `SOURCE:MOUNT_PATH[:ro|:rw]`.

-   **Hub Repositories/Buckets**: Use `hf://` URI scheme.
    ```bash
    hf jobs run -v hf://datasets/user/my-dataset:/data/dataset ...
    hf jobs run -v hf://buckets/user/my-bucket:/data/bucket:rw ...
    ```
    The `parse_volumes` utility [src/huggingface_hub/cli/_cli_utils.py:62-65]() handles parsing these URIs.

-   **Local Directories**: A local directory can be synced to a temporary Hub bucket and then mounted.
    ```bash
    hf jobs run -v ./local_data:/app/data ...
    ```
    The `_parse_and_sync_job_volumes` function [src/huggingface_hub/cli/jobs.py:102-143]() handles this by calling `HfApi.sync_job_volume` [src/huggingface_hub/cli/jobs.py:131-136](). If the volume is mounted read-write (`:rw`), a hint is printed to the user about how to sync data back.

**Data Structure**: The `Volume` dataclass [src/huggingface_hub/_space_api.py:100-105]() represents a mounted volume, including its `source`, `path`, and `read_only` status.

**Sources**: [src/huggingface_hub/cli/jobs.py:102-143](), [src/huggingface_hub/cli/_cli_utils.py:62-65](), [src/huggingface_hub/_space_api.py:100-105]()

## Expose and SSH

Jobs can expose ports and allow SSH access for debugging or interactive sessions.

### Expose Ports

The `--expose` flag allows specifying ports to expose from the job container.
```bash
hf jobs run --expose 8080:8080 ...
```
This maps a port on the job's host to a port inside the container.

### SSH Access

The `--ssh` flag enables SSH access to a running job.
```bash
hf jobs run --ssh ...
```
This will print SSH connection details to the console. The `exec_ssh` function [src/huggingface_hub/cli/_cli_utils.py:61-64]() is used to execute the SSH command.

**Sources**: [src/huggingface_hub/cli/_cli_utils.py:61-64]()

## Job Data Structures Summary

The Jobs API uses several interconnected data structures:

```mermaid
classDiagram
    class JobInfo {
        +str id
        +datetime created_at
        +str docker_image
        +str space_id
        +List[str] command
        +List[str] arguments
        +Dict environment
        +Dict secrets
        +JobHardware flavor
        +JobStatus status
        +JobOwner owner
        +str endpoint
        +str url
        +JobNetwork network
        +JobDurations durations
        +JobInitiator initiator
    }
    
    class JobStatus {
        +JobStage stage
        +str message
        +List[str] expose_urls
        +str ssh_url
    }
    
    class JobStage {
        <<enumeration>>
        COMPLETED
        CANCELED
        ERROR
        DELETED
        SCHEDULING
        RUNNING
    }
    
    class JobOwner {
        +str id
        +str name
        +str type
    }

    class JobNetwork {
        +str group
        +List[str] aliases
    }

    class JobDurations {
        +int scheduling_secs
        +int running_secs
        +int total_secs
    }

    class JobInitiator {
        +str type
        +str id
        +str name
    }
    
    class JobSpec {
        +str docker_image
        +str space_id
        +List[str] command
        +List[str] arguments
        +Dict environment
        +Dict secrets
        +JobHardware flavor
        +int timeout
        +List[str] tags
        +str arch
        +List[Volume] volumes
        +List[str] expose_ports
        +bool enable_ssh
        +JobNetwork network
    }
    
    class ScheduledJobInfo {
        +str id
        +datetime created_at
        +JobSpec job_spec
        +str schedule
        +bool suspend
        +bool concurrency
        +ScheduledJobStatus status
        +JobOwner owner
    }
    
    class ScheduledJobStatus {
        +LastJobInfo last_job
        +datetime next_job_run_at
    }
    
    class LastJobInfo {
        +str id
        +datetime at
    }

    class Volume {
        +str source
        +str path
        +bool read_only
    }
    
    JobInfo --> JobStatus
    JobStatus --> JobStage
    JobInfo --> JobOwner
    JobInfo --> JobNetwork
    JobInfo --> JobDurations
    JobInfo --> JobInitiator
    JobSpec --> JobHardware
    JobSpec --> JobNetwork
    JobSpec --> Volume
    ScheduledJobInfo --> JobSpec
    ScheduledJobInfo --> ScheduledJobStatus
    ScheduledJobInfo --> JobOwner
    ScheduledJobStatus --> LastJobInfo
```

**Sources**: [src/huggingface_hub/_jobs_api.py:25-261]()

## CLI to Python API Mapping

| CLI Command | Python API Method | Purpose |
|-------------|-------------------|---------|
| `hf jobs run` | `run_job()` | Execute Docker job |
| `hf jobs uv run` | `run_uv_job()` | Execute UV script job |
| `hf jobs ps` | `list_jobs()` | List jobs |
| `hf jobs inspect` | `inspect_job()` | Get job details |
| `hf jobs logs` | `fetch_job_logs()` | Stream job logs |
| `hf jobs stats` | `fetch_job_metrics()` | Stream job metrics |
| `hf jobs cancel` | `cancel_job()` | Cancel running job |
| `hf jobs hardware` | `list_job_hardware()` | List available hardware flavors |
| `hf jobs scheduled run` | `create_scheduled_job()` | Create scheduled job |
| `hf jobs scheduled uv run` | `create_scheduled_uv_job()` | Schedule UV script |
| `hf jobs scheduled ps` | `list_scheduled_jobs()` | List schedules |
| `hf jobs scheduled inspect` | `inspect_scheduled_job()` | Get schedule details |
| `hf jobs scheduled suspend` | `suspend_scheduled_job()` | Pause schedule |
| `hf jobs scheduled resume` | `resume_scheduled_job()` | Resume schedule |
| `hf jobs scheduled delete` | `delete_scheduled_job()` | Delete schedule |

**Sources**: [src/huggingface_hub/cli/jobs.py:55-800](), [docs/source/en/package_reference/jobs.md:1-34]()

---

# Page: Sandbox

# Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/concepts/sandbox.md](docs/source/en/concepts/sandbox.md)
- [docs/source/en/guides/sandbox.md](docs/source/en/guides/sandbox.md)
- [docs/source/en/package_reference/sandbox.md](docs/source/en/package_reference/sandbox.md)
- [src/huggingface_hub/_sandbox.py](src/huggingface_hub/_sandbox.py)
- [src/huggingface_hub/_sandbox_cache.py](src/huggingface_hub/_sandbox_cache.py)
- [src/huggingface_hub/cli/sandbox.py](src/huggingface_hub/cli/sandbox.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)

</details>



This page details the sandbox subsystem within `huggingface_hub`, covering its concepts, usage, and underlying implementation. Sandboxes provide ephemeral remote code execution environments built on Hugging Face Jobs. They enable users to run code in isolated cloud machines, manage files, and interact with processes, either as dedicated virtual machines or as shared environments within a host.

## Core Concepts

A sandbox is essentially an HF Job running a small, static HTTP server called `sbx-server` [docs/source/en/concepts/sandbox.md:13-14](). The `huggingface_hub` client communicates with this server via the Jobs proxy. This design leverages existing Jobs infrastructure for billing, hardware, and permissions, avoiding the need for a dedicated sandbox backend [docs/source/en/concepts/sandbox.md:31-32]().

There are two primary types of sandboxes [docs/source/en/guides/sandbox.md:25-26]():

1.  **Dedicated Sandboxes**: One Job (VM) per sandbox, offering full VM isolation. Best for GPU workloads or untrusted code [docs/source/en/guides/sandbox.md:29-36]().
2.  **Shared/Pooled Sandboxes**: One Job (VM) hosts many sandboxes, providing isolation via UID and Landlock. Ideal for many cheap CPU sandboxes, like RL rollouts or fan-out tasks [docs/source/en/guides/sandbox.md:29-36]().

### Sandbox Architecture Overview

```mermaid
flowchart LR
    subgraph "Your Machine"
        Client["huggingface_hub<br/>Sandbox / SandboxPool<br/>(or hf sandbox CLI)"]
    end

    subgraph "Hugging Face Infrastructure"
        Proxy["Jobs Proxy<br/>(Namespace Auth)"]
        subgraph "HF Job (VM)"
            SbxServer["sbx-server<br/>(static binary, port 49983)"]
            SandboxEnv["Sandbox Environment<br/>(exec / files / procs)"]
        end
    end

    Client -- "HTTPS + X-Sandbox-Token" --> Proxy
    Proxy --> SbxServer
    SbxServer -- "Interacts with" --> SandboxEnv
```
Sources: [docs/source/en/concepts/sandbox.md:15-29]()

### Bootstrapping the `sbx-server`

When a sandbox Job starts, a `/bin/sh -c` script fetches the `sbx-server` binary, makes it executable, and then `exec`s it [docs/source/en/concepts/sandbox.md:33-34](). The `sbx-server` is a ~640KB static musl build with no runtime dependencies, allowing it to run in any `x86_64` Linux image [docs/source/en/concepts/sandbox.md:35-36]().

The bootstrap process involves:
*   **Download with Fallback**: The binary is primarily downloaded from the HF CDN using `wget` or `curl`. If these are unavailable, it falls back to copying the binary from a mounted volume of the server's Hub repository [docs/source/en/concepts/sandbox.md:38-42]().
*   **Custom HTTP Server**: `sbx-server` implements HTTP/1.1 by hand to support live output streaming, which requires flushing each chunk as it's produced [docs/source/en/concepts/sandbox.md:43-46]().
*   **Port 49983**: The server listens on a high, uncommon port to avoid conflicts with common development ports [docs/source/en/concepts/sandbox.md:47-48]().

The bootstrap script `_BOOTSTRAP_DOWNLOAD` [src/huggingface_hub/_sandbox.py:128-153]() ensures the downloaded binary's SHA256 digest matches `SANDBOX_SERVER_SHA256` [src/huggingface_hub/_sandbox.py:77]() before execution, preventing unverified code from running.

Sources: [src/huggingface_hub/_sandbox.py:76-77](), [src/huggingface_hub/_sandbox.py:128-153](), [docs/source/en/concepts/sandbox.md:33-48]()

## Authentication

Sandbox access is protected by two layers [docs/source/en/concepts/sandbox.md:47-52]():
1.  **Jobs Proxy Gate**: The Jobs proxy only forwards requests with an HF token that has read access to the job's namespace [docs/source/en/concepts/sandbox.md:49-50]().
2.  **Application Gate**: The `sbx-server` itself requires an `X-Sandbox-Token` header on all requests except `/health` [docs/source/en/concepts/sandbox.md:51-52]().

The sandbox token is derived, not stored, ensuring stateless reconnection [docs/source/en/concepts/sandbox.md:54-55]().

```text
nonce  = random 128-bit hex                       # stored in the job label "hf-sandbox-nonce"
token  = HMAC-SHA256(key=your_hf_token, msg="hf-sandbox:" + nonce)
```
[docs/source/en/concepts/sandbox.md:56-58]()

The `nonce` is public, stored in the job label `NONCE_LABEL` [src/huggingface_hub/_sandbox.py:63](), and the HMAC key is the user's HF token. This allows any machine with the HF token to recompute the sandbox token [docs/source/en/concepts/sandbox.md:59-60]().

### Token Scopes

Different tokens are used for dedicated and pooled sandboxes [docs/source/en/concepts/sandbox.md:70-71]():

| Credential                | Derived How                                     | Authorizes                                                              |
| :------------------------ | :---------------------------------------------- | :---------------------------------------------------------------------- |
| **Dedicated Sandbox Token** | `HMAC(hf_token, nonce)` from job's label        | That sandbox (which is the whole job)                                   |
| **Pool Host Token**       | `HMAC(hf_token, nonce)` from host job's label   | Pool management: create, list, delete sandboxes on that host, recover their tokens |
| **Pooled Sandbox Token**  | Random 256 bits, minted by host server per sandbox | That one sandbox — not a sibling, not the pool                          |

Sources: [src/huggingface_hub/_sandbox.py:63](), [docs/source/en/concepts/sandbox.md:54-79]()

## `Sandbox` Class

The `Sandbox` class [src/huggingface_hub/_sandbox.py:1600-1600]() represents a single sandbox environment, providing methods to interact with it.

### Lifecycle and Connection

*   **`Sandbox.create(...)`**: Creates a new dedicated sandbox. This involves creating a new HF Job with specific labels (`SANDBOX_LABEL`, `MODE_LABEL` set to `MODE_DEDICATED`) [src/huggingface_hub/_sandbox.py:1600-1600](). The job's startup script runs the `sbx-server`.
*   **`Sandbox.connect(id, ...)`**: Reconnects to an existing sandbox using its ID. It fetches job details via `HfApi.get_job_by_id` [src/huggingface_hub/_sandbox.py:1700-1700]() and re-derives the sandbox token from the `NONCE_LABEL` [src/huggingface_hub/_sandbox.py:1700-1700]().
*   **`sandbox.close()`**: Closes the underlying HTTP client connection to the sandbox server [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.kill()`**: Terminates the sandbox by deleting its associated HF Job [src/huggingface_hub/_sandbox.py:1600-1600]().

### Command Execution

*   **`sandbox.run(command, ...)`**: Executes a command within the sandbox and waits for its completion. It supports shell strings or argv lists, environment variables, working directories, timeouts, and live output streaming via `on_stdout`/`on_stderr` callbacks [src/huggingface_hub/_sandbox.py:1600-1600]().
    *   Returns a `SandboxCommandResult` [src/huggingface_hub/_sandbox.py:239-247]() containing `stdout`, `stderr`, and `exit_code`.
    *   Raises `SandboxCommandError` [src/huggingface_hub/errors.py:100-100]() on non-zero exit codes unless `check=False`.
*   **`sandbox.run(command, background=True, ...)`**: Starts a command as a background process without waiting for it.
    *   Returns a `SandboxProcess` [src/huggingface_hub/_sandbox.py:250-259]() object.
*   **`sandbox.processes()`**: Lists all background processes running in the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox_process.kill()`**: Terminates a specific background process [src/huggingface_hub/_sandbox.py:1600-1600]().

### File Operations

The `sandbox.files` attribute provides an interface for file system interactions [src/huggingface_hub/_sandbox.py:1600-1600]():
*   **`sandbox.files.write(path, content)`**: Writes string, bytes, or file-like content to a file in the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.read_text(path)` / `read_bytes(path)`**: Reads file content from the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.upload(local_path, remote_path)`**: Uploads a local file to the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.download(remote_path, local_path)`**: Downloads a file from the sandbox to the local machine [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.list(path)`**: Lists directory contents, returning `FileEntry` objects [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.stat(path)`**: Retrieves file metadata [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.exists(path)`**: Checks if a path exists [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.mkdir(path)`**: Creates a directory [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.delete(path)`**: Deletes a file or directory [src/huggingface_hub/_sandbox.py:1600-1600]().

Sources: [src/huggingface_hub/_sandbox.py:239-259](), [src/huggingface_hub/_sandbox.py:1600-1600](), [src/huggingface_hub/errors.py:100-100]()

## `SandboxPool` Class

The `SandboxPool` class [src/huggingface_hub/_sandbox.py:1900-1900]() manages a collection of shared sandboxes running on one or more host Jobs.

### Pool Management

*   **`SandboxPool.create(name, ...)`**: Creates a new sandbox pool. This involves launching a host Job configured to run multiple sandboxes. The host Job is labeled with `SANDBOX_LABEL`, `MODE_LABEL` set to `MODE_POOL`, and `POOL_LABEL` [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`SandboxPool.connect(name, ...)`**: Connects to an existing sandbox pool. It discovers active host Jobs by listing Jobs with specific labels [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.create_sandbox(...)`**: Creates a new sandbox within the pool. This sends a request to one of the pool's host servers to provision a new isolated environment [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.list_sandboxes()`**: Lists all sandboxes currently active within the pool [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.kill_host(job_id)`**: Terminates a specific host Job within the pool [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.close()`**: Closes HTTP clients for all managed hosts [src/huggingface_hub/_sandbox.py:1900-1900]().

### Pool Host Discovery and Caching

`SandboxPool` uses a local cache (`_sandbox_cache.py`) to store information about active pool hosts. This allows for faster reconnection and sandbox creation by avoiding repeated API calls to list and inspect Jobs.

*   **`read_pool_cache(pool_id, context)`**: Reads cached pool information from disk [src/huggingface_hub/_sandbox_cache.py:166-166]().
*   **`save_pool_cache(pool_cache, context)`**: Saves pool information to disk [src/huggingface_hub/_sandbox_cache.py:270-270]().
*   **`delete_pool_cache(pool_id, context)`**: Deletes a specific pool's cache entry [src/huggingface_hub/_sandbox_cache.py:330-330]().

The cache uses `CacheContext` [src/huggingface_hub/_sandbox_cache.py:75-75]() to ensure that cached entries are only read back by the same endpoint, credential, and namespace that wrote them, preventing cross-user or cross-namespace cache pollution. `CachedHost` [src/huggingface_hub/_sandbox_cache.py:113-113]() stores essential host details like `job_id`, `base_url`, and `nonce`.

Sources: [src/huggingface_hub/_sandbox.py:1900-1900](), [src/huggingface_hub/_sandbox_cache.py:75-113](), [src/huggingface_hub/_sandbox_cache.py:166-330]()

## `_SandboxServer` (Internal)

The `_SandboxServer` class [src/huggingface_hub/_sandbox.py:300-300]() is an internal representation of the connection to a running `sbx-server` instance within a Job. It handles the low-level HTTP communication.

### Key Responsibilities

*   **Token Derivation**: Computes the `sandbox_token` using `_derive_sandbox_token` [src/huggingface_hub/_sandbox.py:300-300]() from the HF token and the job's public nonce.
*   **HTTP Client Management**: Manages an `httpx2.Client` [src/huggingface_hub/_sandbox.py:300-300]() for making requests to the `sbx-server`.
*   **Health Checks**: Performs initial health checks (`/health` endpoint) to verify server protocol compatibility [src/huggingface_hub/_sandbox.py:300-300]().
*   **Request Dispatch**: Provides methods like `_exec`, `_files_read`, `_files_write`, `_processes_list`, etc., which map directly to `sbx-server` API endpoints [src/huggingface_hub/_sandbox.py:300-300]().

### `_derive_sandbox_token`

This function [src/huggingface_hub/_sandbox.py:2400-2400]() is crucial for stateless authentication. It computes an HMAC-SHA256 hash using the user's HF token as the key and a message constructed from a fixed prefix (`"hf-sandbox:"`) and the job's public nonce. This derived token is then sent in the `X-Sandbox-Token` header.

```mermaid
graph TD
    A[User's HF Token] --> B{HMAC-SHA256 Key}
    C[Public Job Nonce] --> D{Message: "hf-sandbox:" + Nonce}
    B -- Key --> E[HMAC-SHA256]
    D -- Message --> E
    E --> F[X-Sandbox-Token]
```
Sources: [src/huggingface_hub/_sandbox.py:300-300](), [src/huggingface_hub/_sandbox.py:2400-2400]()

## CLI Integration (`hf sandbox`)

The `huggingface_hub` CLI provides commands under `hf sandbox` [src/huggingface_hub/cli/sandbox.py:57-57]() to manage sandboxes.

### Main Commands

*   **`hf sandbox create [image]`**: Creates a new sandbox. By default, it creates a dedicated sandbox. The `--pool <pool_name>` option creates a shared sandbox within a specified pool [src/huggingface_hub/cli/sandbox.py:78-159]().
*   **`hf sandbox exec <sandbox_id> -- <command>`**: Executes a command in a running sandbox. Supports working directories, environment variables, and timeouts [src/huggingface_hub/cli/sandbox.py:169-180]().
*   **`hf sandbox kill <sandbox_id>`**: Terminates a sandbox [src/huggingface_hub/cli/sandbox.py:200-210]().
*   **`hf sandbox ls`**: Lists active sandboxes [src/huggingface_hub/cli/sandbox.py:220-250]().
*   **`hf sandbox files <sandbox_id> <subcommand>`**: Provides file operations (e.g., `hf sandbox files upload`, `download`, `ls`, `cat`) [src/huggingface_hub/cli/sandbox.py:260-400]().

### Pool Commands (`hf sandbox pool`)

*   **`hf sandbox pool create <pool_name>`**: Creates a new sandbox pool host [src/huggingface_hub/cli/sandbox.py:410-440]().
*   **`hf sandbox pool ls`**: Lists active sandbox pools and their hosts [src/huggingface_hub/cli/sandbox.py:450-470]().
*   **`hf sandbox pool kill <pool_name>`**: Terminates a sandbox pool (all its hosts) [src/huggingface_hub/cli/sandbox.py:480-490]().

### Process Commands (`hf sandbox process`)

*   **`hf sandbox process ls <sandbox_id>`**: Lists background processes running in a sandbox [src/huggingface_hub/cli/sandbox.py:40-40]().
*   **`hf sandbox process kill <sandbox_id> <pid>`**: Kills a specific background process [src/huggingface_hub/cli/sandbox.py:40-40]().

Sources: [src/huggingface_hub/cli/sandbox.py:40-490]()

---

# Page: Spaces Management

# Spaces Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/manage-spaces.md](docs/source/en/guides/manage-spaces.md)
- [docs/source/en/package_reference/space_runtime.md](docs/source/en/package_reference/space_runtime.md)
- [src/huggingface_hub/_space_api.py](src/huggingface_hub/_space_api.py)
- [src/huggingface_hub/cli/spaces.py](src/huggingface_hub/cli/spaces.py)

</details>



This page details the implementation of the Hugging Face Hub Spaces runtime API, covering hardware, secrets, and variables management, and the corresponding `hf spaces` command-line interface (CLI). It explains the underlying data structures, key functions, and how users can interact with their Spaces programmatically and via the CLI.

## Space Runtime API

The `huggingface_hub` library provides a comprehensive API for managing Hugging Face Spaces. This includes fetching runtime information, managing hardware, secrets, and environment variables, and controlling the Space's state (e.g., pause, restart).

### Data Structures

Several key dataclasses define the structure of Space-related information:

*   `SpaceStage`: An enumeration representing the current stage of a Space, such as `BUILDING`, `RUNNING`, `RUNTIME_ERROR`, or `PAUSED` [src/huggingface_hub/_space_api.py:22-47](). `INTERMEDIATE_SPACE_STAGES` and `TERMINAL_SPACE_STAGES` tuples categorize these stages [src/huggingface_hub/_space_api.py:49-65]().
*   `SpaceHardware`: An enumeration of available hardware options for Spaces, including various CPU and GPU configurations like `CPU_BASIC`, `ZERO_A10G`, `T4_SMALL`, and `A100X8` [src/huggingface_hub/_space_api.py:68-108]().
*   `SpaceStorage`: An enumeration of persistent storage options for Spaces, such as `SMALL`, `MEDIUM`, and `LARGE` [src/huggingface_hub/_space_api.py:110-125]().
*   `Volume`: A dataclass describing a volume to mount in a Space or Job container, specifying its type (`"bucket"`, `"model"`, `"dataset"`, `"space"`), source, mount path, revision, read-only status, and subfolder path [src/huggingface_hub/_space_api.py:128-153](). It includes methods to serialize to a dictionary for the Hub API (`to_dict`) and to an HF mount URI (`to_uri`) [src/huggingface_hub/_space_api.py:164-185]().
*   `SpaceHotReloading`: A dataclass containing information about the hot-reloading status of a Space, including its overall status and replica statuses [src/huggingface_hub/_space_api.py:188-198]().
*   `SpaceRuntime`: Contains information about the current runtime of a Space, including its `stage`, `hardware`, `requested_hardware`, `storage`, `sleep_time`, `hot_reloading`, and `volumes` [src/huggingface_hub/_space_api.py:201-211, src/huggingface_hub/_space_api.py:213-230]().
*   `SpaceSecret`: Represents a Space secret, storing its `key`, `description`, and `updated_at` timestamp [src/huggingface_hub/_space_api.py:233-237]().
*   `SpaceVariable`: Represents a Space environment variable, storing its `key`, `value`, `description`, and `updated_at` timestamp [src/huggingface_hub/_space_api.py:240-245]().
*   `SpaceTemplate`: Describes a Space template, including its `name`, `repo_id`, `sdk`, and whether it's `preferred_private` [src/huggingface_hub/_space_api.py:248-253]().
*   `ZeroGpuQuota`: Provides information about a user's ZeroGPU quota, including `total_seconds`, `used_seconds`, `remaining_seconds`, and `reset_date` [src/huggingface_hub/_space_api.py:256-261]().

### Core API Methods

The `HfApi` class provides the primary interface for managing Spaces. Key methods include:

*   `list_spaces`: Lists Spaces on the Hub, with options for filtering, searching, sorting, and expanding properties [src/huggingface_hub/hf_api.py:4000-4001]().
*   `get_space_runtime`: Fetches the current runtime information for a given Space [src/huggingface_hub/hf_api.py:4020-4021]().
*   `fetch_space_logs`: Retrieves build or run logs for a Space [src/huggingface_hub/hf_api.py:4040-4041]().
*   `add_space_secret`: Adds a new secret to a Space [src/huggingface_hub/hf_api.py:4060-4061]().
*   `get_space_secrets`: Retrieves the list of secrets for a Space [src/huggingface_hub/hf_api.py:4080-4081]().
*   `delete_space_secret`: Deletes a secret from a Space [src/huggingface_hub/hf_api.py:4100-4101]().
*   `add_space_variable`: Adds a new environment variable to a Space [src/huggingface_hub/hf_api.py:4120-4121]().
*   `get_space_variables`: Retrieves the list of environment variables for a Space [src/huggingface_hub/hf_api.py:4140-4141]().
*   `delete_space_variable`: Deletes an environment variable from a Space [src/huggingface_hub/hf_api.py:4160-4161]().
*   `request_space_hardware`: Changes the hardware configuration of a Space [src/huggingface_hub/hf_api.py:4180-4181]().
*   `pause_space`: Pauses a running Space [src/huggingface_hub/hf_api.py:4200-4201]().
*   `restart_space`: Restarts a Space [src/huggingface_hub/hf_api.py:4220-4221]().
*   `set_space_sleep_time`: Configures the sleep time for a Space [src/huggingface_hub/hf_api.py:4240-4241]().
*   `wait_for_space`: Waits until a Space reaches a desired stage [src/huggingface_hub/hf_api.py:4260-4261]().
*   `get_zero_gpu_quota`: Fetches the ZeroGPU quota information for the authenticated user [src/huggingface_hub/hf_api.py:4280-4281]().
*   `list_space_templates`: Lists available Space templates [src/huggingface_hub/hf_api.py:4300-4301]().
*   `create_hot_reloading_session`: Creates a hot-reloading session for a Space [src/huggingface_hub/hf_api.py:4320-4321]().
*   `cancel_hot_reloading_session`: Cancels an active hot-reloading session [src/huggingface_hub/hf_api.py:4340-4341]().
*   `get_hot_reloading_events`: Retrieves hot-reloading events for a Space [src/huggingface_hub/hf_api.py:4360-4361]().

### Space Management Workflow

The typical workflow for managing a Space involves:

1.  **Creation**: A Space can be created using `HfApi.create_repo` with `repo_type="space"`. It can be initialized from a template using the `space_template` argument [docs/source/en/guides/manage-spaces.md:53-72]().
2.  **Configuration**:
    *   **Secrets**: Add sensitive information using `HfApi.add_space_secret` [docs/source/en/guides/manage-spaces.md:119]().
    *   **Variables**: Set environment variables using `HfApi.add_space_variable` [docs/source/en/guides/manage-spaces.md:120]().
    *   **Hardware**: Change the compute resources with `HfApi.request_space_hardware` [docs/source/en/guides/manage-spaces.md:168-169]().
    *   **Volumes**: Attach persistent storage using `HfApi.add_space_volume` [src/huggingface_hub/hf_api.py:4380-4381]().
3.  **Deployment**: Upload code to the Space using `HfApi.upload_folder` or `HfApi.upload_file` [docs/source/en/guides/manage-spaces.md:104-107]().
4.  **Monitoring**: Check the Space's status with `HfApi.get_space_runtime` and view logs with `HfApi.fetch_space_logs`.
5.  **Control**: Pause, restart, or set sleep times using `HfApi.pause_space`, `HfApi.restart_space`, and `HfApi.set_space_sleep_time`.
6.  **Deletion**: Remove secrets, variables, or the entire Space using `HfApi.delete_space_secret`, `HfApi.delete_space_variable`, and `HfApi.delete_repo`.

```mermaid
graph TD
    A[Start] --> B{Create Space};
    B -- "HfApi.create_repo(repo_type='space')" --> C[Space Created];
    C --> D{Configure Space};
    D -- "HfApi.add_space_secret" --> D;
    D -- "HfApi.add_space_variable" --> D;
    D -- "HfApi.request_space_hardware" --> D;
    D -- "HfApi.add_space_volume" --> D;
    D --> E[Upload Code];
    E -- "HfApi.upload_folder / upload_file" --> F[Space Running];
    F --> G{Monitor Space};
    G -- "HfApi.get_space_runtime" --> G;
    G -- "HfApi.fetch_space_logs" --> G;
    F --> H{Control Space};
    H -- "HfApi.pause_space" --> H;
    H -- "HfApi.restart_space" --> H;
    H -- "HfApi.set_space_sleep_time" --> H;
    H --> I[End];
    D --> I;
    F --> I;
    G --> I;
```
**Diagram 1: Space Management Workflow**

Sources:
[src/huggingface_hub/hf_api.py:4000-4001]()
[src/huggingface_hub/hf_api.py:4020-4021]()
[src/huggingface_hub/hf_api.py:4040-4041]()
[src/huggingface_hub/hf_api.py:4060-4061]()
[src/huggingface_hub/hf_api.py:4080-4081]()
[src/huggingface_hub/hf_api.py:4100-4101]()
[src/huggingface_hub/hf_api.py:4120-4121]()
[src/huggingface_hub/hf_api.py:4140-4141]()
[src/huggingface_hub/hf_api.py:4160-4161]()
[src/huggingface_hub/hf_api.py:4180-4181]()
[src/huggingface_hub/hf_api.py:4200-4201]()
[src/huggingface_hub/hf_api.py:4220-4221]()
[src/huggingface_hub/hf_api.py:4240-4241]()
[src/huggingface_hub/hf_api.py:4260-4261]()
[src/huggingface_hub/hf_api.py:4280-4281]()
[src/huggingface_hub/hf_api.py:4300-4301]()
[src/huggingface_hub/hf_api.py:4320-4321]()
[src/huggingface_hub/hf_api.py:4340-4341]()
[src/huggingface_hub/hf_api.py:4360-4361]()
[src/huggingface_hub/hf_api.py:4380-4381]()
[docs/source/en/guides/manage-spaces.md:53-72]()
[docs/source/en/guides/manage-spaces.md:104-107]()
[docs/source/en/guides/manage-spaces.md:119]()
[docs/source/en/guides/manage-spaces.md:120]()
[docs/source/en/guides/manage-spaces.md:168-169]()

## `hf spaces` CLI Commands

The `huggingface_hub` CLI provides a `hf spaces` command group for interacting with Spaces. This group is built using `typer_factory` [src/huggingface_hub/cli/spaces.py:88-92]() and includes sub-groups for `volumes`, `secrets`, `variables`, and `zero-gpu` [src/huggingface_hub/cli/spaces.py:93-96]().

### `hf spaces ls`

The `hf spaces ls` command is used to list Spaces on the Hub or files within a specific Space repository [src/huggingface_hub/cli/spaces.py:99-142]().

*   **Listing Spaces**: When called without a `repo_id`, it lists Spaces based on optional filters like `search`, `author`, `filter`, `sort`, and `limit` [src/huggingface_hub/cli/spaces.py:175-185](). The results are formatted as a table [src/huggingface_hub/cli/spaces.py:187]().
*   **Listing Files**: When a `repo_id` is provided, it lists files within that Space, supporting options like `human_readable`, `as_tree`, `recursive`, and `revision` [src/huggingface_hub/cli/spaces.py:157-164](). This functionality is delegated to `list_repo_files_cmd` [src/huggingface_hub/cli/spaces.py:157-164]().

### `hf spaces create`

This command allows creating a new Space on the Hugging Face Hub. It supports specifying the `repo_id`, `sdk`, `private` status, and optionally initializing with `secrets`, `variables`, `hardware`, `storage`, and `volumes` [src/huggingface_hub/cli/spaces.py:191-240](). It leverages `HfApi.create_repo` internally [src/huggingface_hub/cli/spaces.py:242]().

### `hf spaces delete`

Deletes a Space from the Hub using `HfApi.delete_repo` [src/huggingface_hub/cli/spaces.py:259-260]().

### `hf spaces duplicate`

Duplicates an existing Space to a new `repo_id`. It can also override `private` status, `secrets`, `variables`, `hardware`, `storage`, and `volumes` for the new Space [src/huggingface_hub/cli/spaces.py:263-312](). This uses `HfApi.duplicate_repo` [src/huggingface_hub/cli/spaces.py:314]().

### `hf spaces info`

Retrieves detailed information about a Space, including its runtime status, hardware, storage, and volumes. It uses `HfApi.get_space_details` and `HfApi.get_space_runtime` [src/huggingface_hub/cli/spaces.py:317-349]().

### `hf spaces logs`

Fetches and displays logs for a Space. Users can specify `follow` to stream logs, `type` (build or runtime), and `limit` [src/huggingface_hub/cli/spaces.py:352-400](). It calls `HfApi.fetch_space_logs` [src/huggingface_hub/cli/spaces.py:402]().

### `hf spaces status`

Checks the current status of a Space, including its stage, hardware, and sleep time [src/huggingface_hub/cli/spaces.py:405-429](). It uses `HfApi.get_space_runtime` [src/huggingface_hub/cli/spaces.py:431]().

### `hf spaces restart`

Restarts a Space using `HfApi.restart_space` [src/huggingface_hub/cli/spaces.py:432-447]().

### `hf spaces pause`

Pauses a Space using `HfApi.pause_space` [src/huggingface_hub/cli/spaces.py:450-465]().

### `hf spaces resume`

Resumes a paused Space. This is effectively a restart, so it calls `HfApi.restart_space` [src/huggingface_hub/cli/spaces.py:468-483]().

### `hf spaces hardware`

Manages the hardware configuration of a Space.
*   `hf spaces hardware get`: Displays the current hardware [src/huggingface_hub/cli/spaces.py:486-501]().
*   `hf spaces hardware set`: Sets new hardware for the Space using `HfApi.request_space_hardware` [src/huggingface_hub/cli/spaces.py:504-529]().
*   `hf spaces hardware list`: Lists available hardware options [src/huggingface_hub/cli/spaces.py:532-547]().

### `hf spaces sleep-time`

Manages the sleep time configuration for a Space.
*   `hf spaces sleep-time get`: Displays the current sleep time [src/huggingface_hub/cli/spaces.py:550-565]().
*   `hf spaces sleep-time set`: Sets the sleep time using `HfApi.set_space_sleep_time` [src/huggingface_hub/cli/spaces.py:568-593]().

### `hf spaces secrets`

Manages secrets for a Space.
*   `hf spaces secrets add`: Adds a secret using `HfApi.add_space_secret` [src/huggingface_hub/cli/spaces.py:600-629]().
*   `hf spaces secrets get`: Lists secrets using `HfApi.get_space_secrets` [src/huggingface_hub/cli/spaces.py:632-647]().
*   `hf spaces secrets delete`: Deletes a secret using `HfApi.delete_space_secret` [src/huggingface_hub/cli/spaces.py:650-665]().

### `hf spaces variables`

Manages environment variables for a Space.
*   `hf spaces variables add`: Adds a variable using `HfApi.add_space_variable` [src/huggingface_hub/cli/spaces.py:672-701]().
*   `hf spaces variables get`: Lists variables using `HfApi.get_space_variables` [src/huggingface_hub/cli/spaces.py:704-719]().
*   `hf spaces variables delete`: Deletes a variable using `HfApi.delete_space_variable` [src/huggingface_hub/cli/spaces.py:722-737]().

### `hf spaces volumes`

Manages volumes for a Space.
*   `hf spaces volumes add`: Adds a volume using `HfApi.add_space_volume` [src/huggingface_hub/cli/spaces.py:744-783]().
*   `hf spaces volumes get`: Lists volumes using `HfApi.get_space_volumes` [src/huggingface_hub/cli/spaces.py:786-801]().
*   `hf spaces volumes delete`: Deletes a volume using `HfApi.delete_space_volume` [src/huggingface_hub/cli/spaces.py:804-819]().

### `hf spaces zero-gpu`

Manages ZeroGPU usage.
*   `hf spaces zero-gpu quota`: Displays ZeroGPU quota information using `HfApi.get_zero_gpu_quota` [src/huggingface_hub/cli/spaces.py:826-841]().

### `hf spaces templates`

Lists available Space templates using `HfApi.list_space_templates` [src/huggingface_hub/cli/spaces.py:844-859]().

### `hf spaces hot-reloading`

Manages hot-reloading sessions for Gradio Spaces.
*   `hf spaces hot-reloading create`: Creates a hot-reloading session using `HfApi.create_hot_reloading_session` [src/huggingface_hub/cli/spaces.py:866-909]().
*   `hf spaces hot-reloading cancel`: Cancels a hot-reloading session using `HfApi.cancel_hot_reloading_session` [src/huggingface_hub/cli/spaces.py:912-937]().
*   `hf spaces hot-reloading events`: Streams hot-reloading events using `HfApi.get_hot_reloading_events` [src/huggingface_hub/cli/spaces.py:940-1000]().

### `hf spaces ssh`

Provides SSH access to a Space. This command handles setting up SSH keys, connecting to the Space, and executing commands. It uses `HfApi.get_space_ssh_info` to retrieve connection details and `exec_ssh` to establish the SSH connection [src/huggingface_hub/cli/spaces.py:1003-1121]().

```mermaid
graph TD
    subgraph "hf spaces CLI"
        A["hf spaces"] --> A1["ls (list)"]
        A --> A2["create"]
        A --> A3["delete"]
        A --> A4["duplicate"]
        A --> A5["info"]
        A --> A6["logs"]
        A --> A7["status"]
        A --> A8["restart"]
        A --> A9["pause"]
        A --> A10["resume"]
        A --> A11["templates"]
        A --> A12["ssh"]

        subgraph "hf spaces hardware"
            H1["get"]
            H2["set"]
            H3["list"]
        end
        A --> H1
        A --> H2
        A --> H3

        subgraph "hf spaces sleep-time"
            S1["get"]
            S2["set"]
        end
        A --> S1
        A --> S2

        subgraph "hf spaces secrets"
            Sec1["add"]
            Sec2["get"]
            Sec3["delete"]
        end
        A --> Sec1
        A --> Sec2
        A --> Sec3

        subgraph "hf spaces variables"
            V1["add"]
            V2["get"]
            V3["delete"]
        end
        A --> V1
        A --> V2
        A --> V3

        subgraph "hf spaces volumes"
            Vol1["add"]
            Vol2["get"]
            Vol3["delete"]
        end
        A --> Vol1
        A --> Vol2
        A --> Vol3

        subgraph "hf spaces zero-gpu"
            Z1["quota"]
        end
        A --> Z1

        subgraph "hf spaces hot-reloading"
            HR1["create"]
            HR2["cancel"]
            HR3["events"]
        end
        A --> HR1
        A --> HR2
        A --> HR3
    end

    A1 -- "HfApi.list_spaces / list_repo_files_cmd" --> B[Hugging Face Hub API]
    A2 -- "HfApi.create_repo" --> B
    A3 -- "HfApi.delete_repo" --> B
    A4 -- "HfApi.duplicate_repo" --> B
    A5 -- "HfApi.get_space_details / get_space_runtime" --> B
    A6 -- "HfApi.fetch_space_logs" --> B
    A7 -- "HfApi.get_space_runtime" --> B
    A8 -- "HfApi.restart_space" --> B
    A9 -- "HfApi.pause_space" --> B
    A10 -- "HfApi.restart_space" --> B
    A11 -- "HfApi.list_space_templates" --> B
    A12 -- "HfApi.get_space_ssh_info" --> B
    H1 -- "HfApi.get_space_runtime" --> B
    H2 -- "HfApi.request_space_hardware" --> B
    H3 -- "HfApi.list_hardware_flavors" --> B
    S1 -- "HfApi.get_space_runtime" --> B
    S2 -- "HfApi.set_space_sleep_time" --> B
    Sec1 -- "HfApi.add_space_secret" --> B
    Sec2 -- "HfApi.get_space_secrets" --> B
    Sec3 -- "HfApi.delete_space_secret" --> B
    V1 -- "HfApi.add_space_variable" --> B
    V2 -- "HfApi.get_space_variables" --> B
    V3 -- "HfApi.delete_space_variable" --> B
    Vol1 -- "HfApi.add_space_volume" --> B
    Vol2 -- "HfApi.get_space_volumes" --> B
    Vol3 -- "HfApi.delete_space_volume" --> B
    Z1 -- "HfApi.get_zero_gpu_quota" --> B
    HR1 -- "HfApi.create_hot_reloading_session" --> B
    HR2 -- "HfApi.cancel_hot_reloading_session" --> B
    HR3 -- "HfApi.get_hot_reloading_events" --> B
```
**Diagram 2: `hf spaces` CLI Command Structure and API Interactions**

Sources:
[src/huggingface_hub/cli/spaces.py:88-96]()
[src/huggingface_hub/cli/spaces.py:99-142]()
[src/huggingface_hub/cli/spaces.py:157-164]()
[src/huggingface_hub/cli/spaces.py:175-185]()
[src/huggingface_hub/cli/spaces.py:187]()
[src/huggingface_hub/cli/spaces.py:191-240]()
[src/huggingface_hub/cli/spaces.py:242]()
[src/huggingface_hub/cli/spaces.py:259-260]()
[src/huggingface_hub/cli/spaces.py:263-312]()
[src/huggingface_hub/cli/spaces.py:314]()
[src/huggingface_hub/cli/spaces.py:317-349]()
[src/huggingface_hub/cli/spaces.py:352-400]()
[src/huggingface_hub/cli/spaces.py:402]()
[src/huggingface_hub/cli/spaces.py:405-429]()
[src/huggingface_hub/cli/spaces.py:431]()
[src/huggingface_hub/cli/spaces.py:432-447]()
[src/huggingface_hub/cli/spaces.py:450-465]()
[src/huggingface_hub/cli/spaces.py:468-483]()
[src/huggingface_hub/cli/spaces.py:486-501]()
[src/huggingface_hub/cli/spaces.py:504-529]()
[src/huggingface_hub/cli/spaces.py:532-547]()
[src/huggingface_hub/cli/spaces.py:550-565]()
[src/huggingface_hub/cli/spaces.py:568-593]()
[src/huggingface_hub/cli/spaces.py:600-629]()
[src/huggingface_hub/cli/spaces.py:632-647]()
[src/huggingface_hub/cli/spaces.py:650-665]()
[src/huggingface_hub/cli/spaces.py:672-701]()
[src/huggingface_hub/cli/spaces.py:704-719]()
[src/huggingface_hub/cli/spaces.py:722-737]()
[src/huggingface_hub/cli/spaces.py:744-783]()
[src/huggingface_hub/cli/spaces.py:786-801]()
[src/huggingface_hub/cli/spaces.py:804-819]()
[src/huggingface_hub/cli/spaces.py:826-841]()
[src/huggingface_hub/cli/spaces.py:844-859]()
[src/huggingface_hub/cli/spaces.py:866-909]()
[src/huggingface_hub/cli/spaces.py:912-937]()
[src/huggingface_hub/cli/spaces.py:940-1000]()
[src/huggingface_hub/cli/spaces.py:1003-1121]()

---

# Page: Authentication Commands

# Authentication Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/webhooks.md](docs/source/en/guides/webhooks.md)
- [docs/source/en/quick-start.md](docs/source/en/quick-start.md)
- [src/huggingface_hub/_login.py](src/huggingface_hub/_login.py)
- [src/huggingface_hub/cli/auth.py](src/huggingface_hub/cli/auth.py)
- [src/huggingface_hub/cli/collections.py](src/huggingface_hub/cli/collections.py)
- [src/huggingface_hub/cli/datasets.py](src/huggingface_hub/cli/datasets.py)
- [src/huggingface_hub/cli/models.py](src/huggingface_hub/cli/models.py)
- [src/huggingface_hub/cli/papers.py](src/huggingface_hub/cli/papers.py)
- [src/huggingface_hub/cli/webhooks.py](src/huggingface_hub/cli/webhooks.py)
- [src/huggingface_hub/utils/_auth.py](src/huggingface_hub/utils/_auth.py)
- [src/huggingface_hub/utils/_oauth_device.py](src/huggingface_hub/utils/_oauth_device.py)
- [tests/test_auth.py](tests/test_auth.py)

</details>



This document describes the CLI commands for managing authentication with the Hugging Face Hub. These commands allow users to log in, log out, switch between multiple accounts, and inspect authentication status from the command line.

For general authentication concepts and programmatic token management, see [Authentication and Security](#8). For details on the broader CLI system, see [Command Line Interface](#7).

## Overview

The `hf auth` command group provides six subcommands for managing authentication tokens:

| Command | Purpose |
|---------|---------|
| `hf auth login` | Authenticate with the Hub using an access token |
| `hf auth logout` | Remove authentication credentials |
| `hf auth whoami` | Display currently authenticated user information |
| `hf auth switch` | Switch between multiple stored access tokens |
| `hf auth list` | List all stored access tokens |
| `hf auth token` | Print the current access token to stdout |

These commands delegate to core authentication functions in [src/huggingface_hub/_login.py]() and manage token storage in the user's cache directory.

**Sources:** [src/huggingface_hub/cli/auth.py:38-174]()

## Authentication System Architecture

```mermaid
graph TD
    subgraph "CLI Commands (src/huggingface_hub/cli/auth.py)"
        AuthLoginCLI["hf auth login"]
        AuthLogoutCLI["hf auth logout"]
        AuthWhoamiCLI["hf auth whoami"]
        AuthSwitchCLI["hf auth switch"]
        AuthListCLI["hf auth list"]
        AuthTokenCLI["hf auth token"]
    end
    
    subgraph "Core Functions (src/huggingface_hub/_login.py)"
        LoginFunc["login()"]
        LogoutFunc["logout()"]
        AuthSwitchFunc["auth_switch()"]
        AuthListFunc["auth_list()"]
        InterpreterLogin["interpreter_login()"]
        NotebookLogin["notebook_login()"]
        ValidateAndSaveToken["_validate_and_save_token()"]
        SaveOAuthToken["_save_oauth_token()"]
    end
    
    subgraph "Token Storage (src/huggingface_hub/utils/_auth.py)"
        TokenFile["~/.cache/huggingface/token<br/>(HF_TOKEN_PATH)"]
        StoredTokensFile["~/.cache/huggingface/stored_tokens<br/>(HF_STORED_TOKENS_PATH)"]
        EnvVars["Environment Variables<br/>(HF_TOKEN, HUGGING_FACE_HUB_TOKEN)"]
        ColabSecrets["Google Colab Secrets"]
    end
    
    subgraph "Token Retrieval (src/huggingface_hub/utils/_auth.py)"
        GetToken["get_token()"]
        GetTokenByName["_get_token_by_name()"]
        GetTokenFromFile["_get_token_from_file()"]
        GetTokenFromEnv["_get_token_from_environment()"]
        GetTokenFromColab["_get_token_from_google_colab()"]
        GetTokenFromOIDC["_get_token_from_oidc()"]
    end
    
    subgraph "Git Integration"
        GitCred["Git Credential Helper"]
        SetGitCred["set_git_credential()"]
        UnsetGitCred["unset_git_credential()"]
    end

    subgraph "OAuth Device Flow (src/huggingface_hub/utils/_oauth_device.py)"
        RequestDeviceCode["request_device_code()"]
        PollDeviceToken["poll_device_token()"]
    end
    
    AuthLoginCLI --> LoginFunc
    AuthLoginCLI --> RequestDeviceCode
    AuthLoginCLI --> PollDeviceToken
    AuthLoginCLI --> SaveOAuthToken
    AuthLogoutCLI --> LogoutFunc
    AuthWhoamiCLI --> GetToken
    AuthWhoamiCLI --> HfApiWhoami["whoami()"]
    AuthSwitchCLI --> AuthSwitchFunc
    AuthListCLI --> AuthListFunc
    AuthTokenCLI --> GetToken
    
    LoginFunc --> InterpreterLogin
    LoginFunc --> NotebookLogin
    LoginFunc --> ValidateAndSaveToken
    
    InterpreterLogin --> RequestDeviceCode
    InterpreterLogin --> PollDeviceToken
    InterpreterLogin --> SaveOAuthToken
    
    ValidateAndSaveToken --> TokenFile
    ValidateAndSaveToken --> StoredTokensFile
    ValidateAndSaveToken --> SetGitCred
    
    SaveOAuthToken --> TokenFile
    SaveOAuthToken --> StoredTokensFile
    
    LogoutFunc --> TokenFile
    LogoutFunc --> StoredTokensFile
    LogoutFunc --> UnsetGitCred
    
    AuthSwitchFunc --> GetTokenByName
    AuthSwitchFunc --> TokenFile
    AuthSwitchFunc --> SetGitCred
    
    GetToken --> GetTokenFromOIDC
    GetToken --> GetTokenFromEnv
    GetToken --> GetTokenFromFile
    GetToken --> GetTokenFromColab
    
    GetTokenByName --> StoredTokensFile
    
    SetGitCred --> GitCred
    UnsetGitCred --> GitCred
```

**Sources:** [src/huggingface_hub/_login.py:59-559](), [src/huggingface_hub/utils/_auth.py:60-86](), [src/huggingface_hub/cli/auth.py:38-174]()

## Token Priority and Sources

The authentication system checks for tokens in the following priority order:

```mermaid
graph TD
    Start["get_token()"] --> CheckOIDC["Check HF_OIDC_RESOURCE"]
    CheckOIDC --> OIDCFound{"Found?"}
    OIDCFound -->|Yes| ReturnOIDC["Return OIDC token"]
    OIDCFound -->|No| CheckEnv["Check HF_TOKEN env var"]
    CheckEnv --> EnvFound{"Found?"}
    EnvFound -->|Yes| ReturnEnv["Return env token"]
    EnvFound -->|No| CheckFile["Check ~/.cache/huggingface/token (refreshed)"]
    CheckFile --> FileFound{"Found?"}
    FileFound -->|Yes| ReturnFile["Return file token"]
    FileFound -->|No| CheckColab["Check Google Colab secrets"]
    CheckColab --> ColabFound{"Found?"}
    ColabFound -->|Yes| ReturnColab["Return Colab token"]
    ColabFound -->|No| ReturnNone["Return None"]
```

This priority system ensures OIDC tokens, environment variables, and Colab secrets take precedence over stored tokens, allowing temporary overrides without modifying stored credentials. OAuth tokens stored in files are transparently refreshed if they are close to expiry [src/huggingface_hub/utils/_auth.py:73]().

**Sources:** [src/huggingface_hub/utils/_auth.py:60-86]()

## Command Reference

### hf auth login

Authenticates the user with the Hugging Face Hub by storing an access token.

**Syntax:**
```bash
hf auth login [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--token TEXT` | User access token from https://huggingface.co/settings/tokens |
| `--add-to-git-credential` | Save to git credential helper. Useful only if you plan to run git commands directly. |
| `--force` | Force re-login even if already logged in. |

**Interactive Flow:**

When invoked without `--token` in human output mode, the command enters interactive mode [src/huggingface_hub/cli/auth.py:63]():

1. Detects if running in a notebook or interpreter [src/huggingface_hub/_login.py:114-117]().
2. For interpreters, it offers a choice between browser-based OAuth flow or pasting a token [src/huggingface_hub/_login.py:240-243]().
3. Browser-based flow: requests a device code, displays a URL and user code, then polls for authorization [src/huggingface_hub/_login.py:245-259]().
4. Pasting token flow: prompts for token (input hidden) [src/huggingface_hub/_login.py:267]().
5. Asks whether to add to git credential [src/huggingface_hub/_login.py:270]().
6. Validates token with Hub API [src/huggingface_hub/_login.py:390-400]().
7. Stores token in `~/.cache/huggingface/token` and `~/.cache/huggingface/stored_tokens` [src/huggingface_hub/_login.py:402-403]().
8. Optionally configures git credential helper [src/huggingface_hub/_login.py:404]().

In agent mode (`--format agent`), it prints instructions for the agent to relay to the user for the OAuth flow [src/huggingface_hub/cli/auth.py:79-89]().

**Examples:**
```bash
# Interactive login
hf auth login

# Non-interactive with token from environment
hf auth login --token $HF_TOKEN

# Login and configure git credentials
hf auth login --token $HF_TOKEN --add-to-git-credential

# Force re-login
hf auth login --force
```

**Implementation Details:**

The CLI command `auth_login` [src/huggingface_hub/cli/auth.py:38-90]() calls `login()` [src/huggingface_hub/_login.py:59-117](). If no token is provided, `login()` dispatches to `notebook_login()` or `interpreter_login()` based on environment detection [src/huggingface_hub/_login.py:114-117](). The `_validate_and_save_token()` function performs the actual validation and persistence [src/huggingface_hub/_login.py:390-404]().

**Sources:** [src/huggingface_hub/_login.py:59-117](), [src/huggingface_hub/_login.py:235-271](), [src/huggingface_hub/cli/auth.py:38-90](), [docs/source/en/quick-start.md:73-79]()

### hf auth logout

Removes stored authentication credentials from the machine.

**Syntax:**
```bash
hf auth logout [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--token-name TEXT` | Name of specific token to logout from (default: all tokens) |

**Behavior:**

- Without `--token-name`: Deletes both `HF_TOKEN_PATH` and `HF_STORED_TOKENS_PATH` [src/huggingface_hub/_login.py:137-141]().
- With `--token-name`: Removes only the named token from `HF_STORED_TOKENS_PATH` via `_logout_from_token()` [src/huggingface_hub/_login.py:144]().
- Always calls `unset_git_credential()` to remove git credential helper entries [src/huggingface_hub/_login.py:147]().
- Checks for environment variables and warns if still logged in via `HF_TOKEN` or Google Colab [src/huggingface_hub/_login.py:150-159]().

**Examples:**
```bash
# Logout from all tokens
hf auth logout

# Logout from specific named token
hf auth logout --token-name my-token
```

**Implementation:** The CLI command `auth_logout` [src/huggingface_hub/cli/auth.py:92-104]() calls `logout()` in [src/huggingface_hub/_login.py:119-159](), which handles file deletion and git credential cleanup.

**Sources:** [src/huggingface_hub/_login.py:119-159](), [src/huggingface_hub/cli/auth.py:92-104]()

### hf auth whoami

Displays information about the currently authenticated user.

**Syntax:**
```bash
hf auth whoami [OPTIONS]
```

**Options:** None

**Output:**
```
Logged in: user=<username> orgs=<org1>,<org2>,... endpoint=<endpoint_url>
```

The command retrieves the current token via `get_token()` [src/huggingface_hub/cli/auth.py:166]() and calls the `whoami()` API endpoint [src/huggingface_hub/cli/auth.py:171]() to fetch user information. If not logged in, it prints an error message and exits [src/huggingface_hub/cli/auth.py:168-169]().

**Example:**
```bash
hf auth whoami
# Output:
# Logged in: user=Wauplin orgs=huggingface,eu-test,OAuthTesters endpoint=None
```

**Sources:** [src/huggingface_hub/cli/auth.py:162-174]()

### hf auth switch

Switches the active authentication token when multiple tokens are stored.

**Syntax:**
```bash
hf auth switch [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--token-name TEXT` | Name of the token to switch to |
| `--add-to-git-credential` | Save to git credential helper. Useful only if you plan to run git commands directly. |

**Behavior:**

1. If `--token-name` is not provided, it prompts the user to select from available stored tokens [src/huggingface_hub/cli/auth.py:106-115]().
2. Retrieves the named token from `HF_STORED_TOKENS_PATH` via `_get_token_by_name()` [src/huggingface_hub/_login.py:173]().
3. Writes the token to `HF_TOKEN_PATH` (makes it active) [src/huggingface_hub/_login.py:174]().
4. Optionally updates git credential helper [src/huggingface_hub/_login.py:175]().
5. Warns if `HF_TOKEN` environment variable will override the switch [src/huggingface_hub/_login.py:177-188]().

**Examples:**
```bash
# Switch to named token interactively
hf auth switch

# Switch to specific token
hf auth switch --token-name my-token

# Switch and update git credentials
hf auth switch --token-name my-token --add-to-git-credential
```

**Implementation:** The CLI command `auth_switch_cmd` [src/huggingface_hub/cli/auth.py:118-143]() calls `auth_switch()` in [src/huggingface_hub/_login.py:161-188](), which uses `_get_token_by_name()` to retrieve the token and `_set_active_token()` to make it active.

**Sources:** [src/huggingface_hub/_login.py:161-188](), [src/huggingface_hub/cli/auth.py:118-143]()

### hf auth list

Lists all stored access tokens with their names and masked values.

**Syntax:**
```bash
hf auth list [OPTIONS]
```

**Options:** None

**Output Format:**
```
  name                | token
--------------------- | ---------------
* token-name-1        | hf_***abc1234
  token-name-2        | hf_***def5678
```

The asterisk (*) indicates the currently active token. Tokens are masked showing only the first 3 and last 4 characters [src/huggingface_hub/_login.py:215]().

**Example:**
```bash
hf auth list
```

**Warnings:**

- If `HF_TOKEN` environment variable is set, displays: "Environment variable `HF_TOKEN` is set and is the current active token independently from the stored tokens" [src/huggingface_hub/_login.py:220-221]().
- If no active token and no environment variable: "No active token is set... Use `hf auth login` to log in" [src/huggingface_hub/_login.py:223-224]().

**Implementation:** The CLI command `auth_list_cmd` [src/huggingface_hub/cli/auth.py:145-149]() calls `auth_list()` in [src/huggingface_hub/_login.py:190-228](), which reads from `get_stored_tokens()` and formats the output as a table.

**Sources:** [src/huggingface_hub/_login.py:190-228](), [src/huggingface_hub/cli/auth.py:145-149]()

### hf auth token

Prints the current access token to stdout.

**Syntax:**
```bash
hf auth token [OPTIONS]
```

**Options:** None

**Behavior:**

- Retrieves the current token using `get_token()` [src/huggingface_hub/cli/auth.py:154]().
- If a token is found, it is printed directly to stdout [src/huggingface_hub/cli/auth.py:158]().
- If no token is found, an error message is printed, and the command exits with code 1 [src/huggingface_hub/cli/auth.py:155-157]().
- A hint is provided to use `hf auth whoami` to see account details [src/huggingface_hub/cli/auth.py:159]().

**Examples:**
```bash
hf auth token
# Output: hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Pipe token to another command
hf auth token | xargs curl -H 'Authorization: Bearer {}' https://huggingface.co/api/whoami
```

**Implementation:** The CLI command `auth_token` [src/huggingface_hub/cli/auth.py:151-160]() directly uses `get_token()` from `huggingface_hub.utils`.

**Sources:** [src/huggingface_hub/cli/auth.py:151-160]()

## Token Storage Mechanisms

### File-Based Storage

```mermaid
graph LR
    subgraph "Active Token"
        ActiveFile["~/.cache/huggingface/token<br/>(constants.HF_TOKEN_PATH)"]
    end
    
    subgraph "Named Tokens"
        StoredFile["~/.cache/huggingface/stored_tokens<br/>(constants.HF_STORED_TOKENS_PATH)"]
        StoredFormat["INI-like format:<br/>[token-name-1]<br/>hf_token = hf_...<br/>refresh_token = rt_...<br/>expires_at = 1234567890<br/>[token-name-2]<br/>hf_token = hf_..."]
    end
    
    Login["login()"] --> ValidateAndSaveToken["_validate_and_save_token()"]
    ValidateAndSaveToken --> SaveToken["_save_token()"]
    SaveToken --> ActiveFile
    SaveToken --> StoredFile
    
    Switch["auth_switch()"] --> SetActive["_set_active_token()"]
    SetActive --> ActiveFile
    
    StoredFile --> StoredFormat
```

The system maintains two files:

1.  **Active Token File** (`HF_TOKEN_PATH`): Contains the currently active token as plain text [src/huggingface_hub/constants.py]().
2.  **Stored Tokens File** (`HF_STORED_TOKENS_PATH`): An INI-like file storing named tokens and their associated metadata (like refresh tokens and expiry) [src/huggingface_hub/utils/_auth.py:300-301]().

**File Operations:**

-   `_save_token()`: Writes token to `HF_TOKEN_PATH` and adds/updates entry in `HF_STORED_TOKENS_PATH` [src/huggingface_hub/utils/_auth.py:300-319]().
-   `_save_stored_tokens_full()`: Serializes the full token dictionary (including metadata) to `HF_STORED_TOKENS_PATH` [src/huggingface_hub/utils/_auth.py:321-340]().
-   `get_stored_tokens()`: Deserializes `HF_STORED_TOKENS_PATH` into a dictionary of token names to token values (hides metadata) [src/huggingface_hub/utils/_auth.py:342-350]().
-   `_read_stored_tokens_full()`: Reads the full INI file into a dictionary including all metadata [src/huggingface_hub/utils/_auth.py:352-380]().
-   `_get_token_from_file()`: Reads single token from `HF_TOKEN_PATH` [src/huggingface_hub/utils/_auth.py:152-156]().
-   `_get_token_from_file_refreshed()`: Reads token from `HF_TOKEN_PATH`, refreshes it if it's an OAuth token close to expiry, and persists the new token [src/huggingface_hub/utils/_auth.py:382-460]().

**Sources:** [src/huggingface_hub/utils/_auth.py:300-460](), [src/huggingface_hub/constants.py]()

### Git Credential Integration

When `--add-to-git-credential` is specified, the system integrates with Git's credential helper:

```mermaid
graph TD
    SetCred["set_git_credential(token)"]
    CheckHelpers["list_credential_helpers()"]
    ConfigStore{"Helper<br/>configured?"}
    CallGit["subprocess: git credential approve"]
    StdinInput["Write to stdin:<br/>protocol=https<br/>host=huggingface.co<br/>username=user<br/>password=token"]
    
    SetCred --> CheckHelpers
    CheckHelpers --> ConfigStore
    ConfigStore -->|No| WarnUser["Warn: No credential helper configured"]
    ConfigStore -->|Yes| CallGit
    CallGit --> StdinInput
```

The integration uses Git's credential protocol:
-   Calls `git credential approve` with token details on stdin [src/huggingface_hub/utils/__init__.py:36]().
-   Allows seamless `git clone` and `git push` operations without re-entering credentials.
-   Can be removed with `unset_git_credential()` which calls `git credential reject` [src/huggingface_hub/utils/__init__.py:49]().

**Implementation Functions:**
-   `set_git_credential()`: [src/huggingface_hub/utils/__init__.py:36-47]()
-   `unset_git_credential()`: [src/huggingface_hub/utils/__init__.py:49-59]()
-   `list_credential_helpers()`: Checks `git config --list` for credential helpers [src/huggingface_hub/utils/__init__.py:61-70]()

**Sources:** [src/huggingface_hub/utils/__init__.py:36-70](), [src/huggingface_hub/_login.py:102]()

## Programmatic Usage

While this page focuses on CLI commands, the underlying functions can be used programmatically:

```python
from huggingface_hub import login, logout, get_token

# Programmatic login
login(token="hf_...", add_to_git_credential=True)

# Browser-based login (in a script or notebook)
login()

# Check if logged in
token = get_token()  # Returns None if not logged in

# Logout
logout()

# Switch active token
from huggingface_hub._login import auth_switch
auth_switch("my-other-token")
```

The CLI commands in [src/huggingface_hub/cli/auth.py]() are thin wrappers around these core functions.

**Sources:** [src/huggingface_hub/_login.py:59-188](), [src/huggingface_hub/utils/_auth.py:60-86]()

## Error Handling

The authentication system handles several error scenarios:

| Scenario | Behavior |
|----------|----------|
| Invalid token | Raises `ValueError` if token is invalid or an organization token [src/huggingface_hub/_login.py:91-95](). |
| Browser-based login failure | Raises `DeviceCodeError` if authorization is denied, code expires, etc. [src/huggingface_hub/_login.py:96-97](). |
| Environment override | Warns user that `HF_TOKEN` env var overrides stored tokens [src/huggingface_hub/_login.py:177-188](). |
| No credential helper | Warns when `--add-to-git-credential` used without git credential helper configured [src/huggingface_hub/_login.py:102-106](). |
| Missing named token | Raises `ValueError` in `_set_active_token()` if token name not found [src/huggingface_hub/_login.py:419-420](). |
| OIDC token exchange failure | Raises `OIDCError` if `HF_OIDC_RESOURCE` is set but token exchange fails [src/huggingface_hub/utils/_auth.py:76-77](). |

**Sources:** [src/huggingface_hub/_login.py:91-97](), [src/huggingface_hub/_login.py:102-106](), [src/huggingface_hub/_login.py:177-188](), [src/huggingface_hub/_login.py:419-420](), [src/huggingface_hub/utils/_auth.py:76-77]()

## Security Considerations

1.  **Token Masking**: `auth_list` masks tokens showing only first 3 and last 4 characters [src/huggingface_hub/_login.py:215]().
2.  **Hidden Input**: `interpreter_login()` uses `getpass()` to hide token input [src/huggingface_hub/_login.py:267]().
3.  **File Permissions**: Token files are stored with restricted permissions (owner-only) on POSIX systems [src/huggingface_hub/utils/_auth.py:37-48]().
4.  **Environment Priority**: Environment variables take precedence to allow temporary overrides without modifying stored credentials.
5.  **Validation**: All tokens are validated against Hub API before storage [src/huggingface_hub/_login.py:390-400]().
6.  **OAuth Token Refresh**: Access tokens obtained via OAuth are automatically refreshed before expiry, reducing the window of vulnerability for long-lived sessions [src/huggingface_hub/utils/_auth.py:382-460]().

**Sources:** [src/huggingface_hub/_login.py:215](), [src/huggingface_hub/_login.py:267](), [src/huggingface_hub/_login.py:390-400](), [src/huggingface_hub/utils/_auth.py:37-48](), [src/huggingface_hub/utils/_auth.py:382-460]()

---

# Page: Extensions, Skills and System Commands

# Extensions, Skills and System Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/cli-extensions.md](docs/source/en/guides/cli-extensions.md)
- [docs/source/en/guides/community.md](docs/source/en/guides/community.md)
- [src/huggingface_hub/cli/_skills.py](src/huggingface_hub/cli/_skills.py)
- [src/huggingface_hub/cli/discussions.py](src/huggingface_hub/cli/discussions.py)
- [src/huggingface_hub/cli/extensions.py](src/huggingface_hub/cli/extensions.py)
- [src/huggingface_hub/cli/hf.py](src/huggingface_hub/cli/hf.py)
- [src/huggingface_hub/cli/lfs.py](src/huggingface_hub/cli/lfs.py)
- [src/huggingface_hub/cli/skills.py](src/huggingface_hub/cli/skills.py)
- [src/huggingface_hub/cli/system.py](src/huggingface_hub/cli/system.py)
- [tests/test_cli_discussions.py](tests/test_cli_discussions.py)
- [utils/installers/install.ps1](utils/installers/install.ps1)
- [utils/installers/install.sh](utils/installers/install.sh)

</details>



This page details the `hf` CLI's extension system, agent skills management, system commands, and standalone installers. It covers how users can extend the CLI with custom commands, how AI agents can leverage Hugging Face skills, and how the `hf` CLI itself is managed and updated.

## CLI Extension System

The Extensions System allows third-party developers to extend the `hf` CLI with custom commands. Extensions are installed from GitHub repositories and can be executed as `hf <extension-name> <args>`. This system provides a plugin architecture similar to git extensions or kubectl plugins.

**Security Warning**: Extensions are third-party executables or Python packages. Install only from sources you trust.

For general CLI usage, see [Command Line Interface](#7). For authentication commands, see [Authentication Commands](#7.4).

### Overview

The extensions system enables:
- Installing commands from public GitHub repositories
- Running custom commands as `hf <extension-name> ...`
- Managing extensions via `hf extensions install/list/remove/update`
- Supporting both binary executables and Python packages
- Displaying installed extensions in CLI help output

Extensions are stored in `~/.local/share/hf/extensions/` with each extension in its own subdirectory containing a manifest file and the extension code.

Sources: [src/huggingface_hub/cli/extensions.py:1-50]()

### Architecture

The extensions system integrates with the main CLI through a custom Typer group that provides fallback command resolution. When a command is not recognized, the system checks for installed extensions before raising an error.

#### System Components

```mermaid
graph TB
    subgraph "CLI Entry Point"
        A["app<br/>(HFCliApp)"]
        B["HFCliTyperGroup<br/>(with fallback)"]
    end
    
    subgraph "Extension Discovery"
        C["list_installed_extensions_for_help()"]
        D["dispatch_unknown_top_level_extension()"]
        E["_list_installed_extensions()"]
    end
    
    subgraph "Extension Management"
        F["extension_install()"]
        G["extension_list()"]
        H["extension_remove()"]
        U["extension_update()"]
    end
    
    subgraph "Extension Storage"
        I["EXTENSIONS_ROOT<br/>~/.local/share/hf/extensions"]
        J["ExtensionManifest<br/>manifest.json"]
        K["Binary Extension<br/>executable file"]
        L["Python Extension<br/>venv + package"]
    end
    
    subgraph "Extension Execution"
        M["_dispatch_to_extension()"]
        N["Binary: subprocess.run()"]
        O["Python: venv python -m"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> M
    C --> E
    E --> I
    F --> I
    G --> E
    H --> I
    U --> I
    I --> J
    I --> K
    I --> L
    M --> N
    M --> O
    J --> M
```

Sources: [src/huggingface_hub/cli/hf.py:37-47](), [src/huggingface_hub/cli/_cli_utils.py:25-30](), [src/huggingface_hub/cli/extensions.py:36-44]()

#### Integration with Main CLI

The main CLI application uses a custom Typer group factory that provides two extension hooks:

1. **`dispatch_unknown_top_level_extension`** - Attempts to run unknown commands as extensions [src/huggingface_hub/cli/hf.py:37-40]()
2. **`list_installed_extensions_for_help`** - Lists installed extensions in help output [src/huggingface_hub/cli/hf.py:43-46]()

```mermaid
sequenceDiagram
    participant User
    participant app["app (HFCliApp)"]
    participant FallbackGroup["FallbackTyperGroup"]
    participant dispatch["dispatch_unknown_top_level_extension()"]
    participant exec["_dispatch_to_extension()"]
    participant Extension
    
    User->>app: hf my-extension arg1 arg2
    app->>FallbackGroup: resolve_command(["my-extension", "arg1", "arg2"])
    FallbackGroup->>dispatch: fallback_handler(args, known_commands)
    dispatch->>dispatch: _list_installed_extensions()
    dispatch->>dispatch: Find "my-extension" manifest
    dispatch->>exec: _dispatch_to_extension(manifest, args)
    alt Binary Extension
        exec->>Extension: subprocess.run([executable_path, "arg1", "arg2"])
    else Python Extension
        exec->>Extension: subprocess.run(["venv/bin/python", "-m", "hf_my_extension", "arg1", "arg2"])
    end
    Extension-->>exec: exit_code
    exec-->>dispatch: exit_code
    dispatch-->>FallbackGroup: exit_code
    FallbackGroup-->>app: SystemExit(exit_code)
```

Sources: [src/huggingface_hub/cli/hf.py:37-46](), [src/huggingface_hub/cli/extensions.py:255-291](), [src/huggingface_hub/cli/extensions.py:294-324]()

### Extension Types

Extensions can be either binary executables or Python packages. The installation process detects which type based on repository contents.

#### Binary Extensions

Binary extensions are standalone executables that can be run directly. The repository must contain an executable file named `hf-<name>` at the root.

**Characteristics**:
- Direct execution via subprocess
- No Python dependencies required
- Platform-specific (e.g., Linux x86_64)
- Faster startup time

**File Structure**:
```
~/.local/share/hf/extensions/my-extension/
├── manifest.json
└── hf-my-extension (executable)
```

Sources: [src/huggingface_hub/cli/extensions.py:373-408]()

#### Python Extensions

Python extensions are Python packages installed in isolated virtual environments. The repository must contain a `pyproject.toml` file.

**Characteristics**:
- Runs via `python -m <module_name>`
- Managed dependencies in isolated venv
- Cross-platform compatibility
- Slower startup due to Python interpreter

**File Structure**:
```
~/.local/share/hf/extensions/my-extension/
├── manifest.json
└── venv/
    ├── bin/python
    └── lib/python3.x/site-packages/hf_my_extension/
```

Sources: [src/huggingface_hub/cli/extensions.py:411-472]()

### Extension Manifest

Each extension has a `manifest.json` file storing metadata about the installation.

#### ExtensionManifest Structure

| Field | Type | Description |
|-------|------|-------------|
| `owner` | str | GitHub repository owner |
| `repo` | str | GitHub repository name |
| `repo_id` | str | Full repo identifier (owner/repo) |
| `short_name` | str | Extension command name (e.g., "claude" for hf-claude) |
| `executable_path` | str | Path to the executable within the extension directory (e.g., `hf-claude` or `venv/bin/hf-mem`) |
| `type` | Literal["binary", "python"] | Extension type |
| `installed_at` | datetime | Installation timestamp |
| `description` | str \| None | Description from GitHub repo or `manifest.json` |
| `commit_sha` | str \| None | The Git commit SHA of the installed version |

```mermaid
classDiagram
    class ExtensionManifest {
        +str owner
        +str repo
        +str repo_id
        +str short_name
        +str executable_path
        +Literal type
        +datetime installed_at
        +str description
        +str commit_sha
        +load(path) ExtensionManifest
        +save(path) None
    }
```

Sources: [src/huggingface_hub/cli/extensions.py:71-99]()

### Installation Process

Extensions are installed from GitHub repositories following a multi-step process that differs for binary and Python extensions.

#### Repository Naming Convention

Extensions must follow the naming pattern:
- Repository name: `hf-<name>` (e.g., `hf-claude`, `hf-mem`)
- Command name: `<name>` (e.g., `hf claude`, `hf mem`)
- Owner can be specified: `owner/hf-<name>` (defaults to `huggingface`)

#### Installation Flow for Binary Extensions

```mermaid
flowchart TD
    A["extension_install(repo_id)"] --> B["_normalize_repo_id()"]
    B --> C["Parse owner, repo, short_name"]
    C --> D["Check name conflicts"]
    D --> E["_get_github_repo_info()"]
    E --> F["Get default branch, description, latest commit SHA"]
    F --> G["_fetch_remote_binary()"]
    G --> H{Binary exists?}
    H -->|Yes| I["_install_binary_extension()"]
    I --> J["Create extension_dir"]
    J --> K["Save binary to hf-<name>"]
    K --> L["chmod +x hf-<name>"]
    L --> M["Create manifest.json"]
    M --> N["Extension installed"]
    
    H -->|No| O["Try Python installation"]
```

Sources: [src/huggingface_hub/cli/extensions.py:110-148](), [src/huggingface_hub/cli/extensions.py:373-408]()

#### Installation Flow for Python Extensions

```mermaid
flowchart TD
    A["_install_python_extension()"] --> B["Create extension_dir"]
    B --> C["_create_venv()"]
    C --> D["python -m venv venv"]
    D --> E["_install_package_in_venv()"]
    E --> F["pip install pip setuptools wheel"]
    F --> G["pip install git+https://github.com/..."]
    G --> H["_find_package_executable()"]
    H --> I["Check venv/Scripts or venv/bin for hf-<name>"]
    I --> J["Create manifest.json"]
    J --> K["Extension installed"]
```

Sources: [src/huggingface_hub/cli/extensions.py:411-472](), [src/huggingface_hub/cli/extensions.py:475-520]()

#### GitHub API Interaction

The installation process fetches information from GitHub:

1. **Repository metadata**: GET `/repos/{owner}/{repo}` to get default branch, description, and latest commit SHA [src/huggingface_hub/cli/extensions.py:524-579]()
2. **Binary download**: GET `/repos/{owner}/{repo}/contents/hf-{name}` to fetch executable [src/huggingface_hub/cli/extensions.py:582-618]()
3. **`manifest.json` download** (optional): GET `/repos/{owner}/{repo}/contents/manifest.json` for description [src/huggingface_hub/cli/extensions.py:621-640]()

Sources: [src/huggingface_hub/cli/extensions.py:524-640]()

### Command Dispatch

When a user runs `hf <unknown-command>`, the system attempts to find and execute a matching extension.

#### Dispatch Mechanism

```mermaid
flowchart TD
    A["User: hf my-cmd args"] --> B["HFCliTyperGroup.resolve_command()"]
    B --> C["dispatch_unknown_top_level_extension()"]
    C --> D["_list_installed_extensions()"]
    D --> E{Extension found?}
    E -->|No| F["Return None<br/>(command not found)"]
    E -->|Yes| G["ExtensionManifest.load()"]
    G --> H["_dispatch_to_extension()"]
    H --> I{Extension type?}
    
    I -->|binary| J["subprocess.run([<br/>  executable_path,<br/>  *args<br/>])"]
    I -->|python| K["subprocess.run([<br/>  venv/bin/python,<br/>  executable_path,<br/>  *args<br/>])"]
    
    J --> L["Return exit_code"]
    K --> L
    L --> M["SystemExit(exit_code)"]
```

The dispatch function checks installed extensions and executes them if found:

```python
# Simplified flow from dispatch_unknown_top_level_extension
extensions = _list_installed_extensions()
for ext in extensions:
    if ext.short_name == command_name:
        manifest = ExtensionManifest.load(ext_dir)
        return _dispatch_to_extension(manifest, args)
```

Sources: [src/huggingface_hub/cli/extensions.py:255-291](), [src/huggingface_hub/cli/extensions.py:294-324]()

#### Environment Passing

Extensions receive the same environment as the parent CLI process, including:
- `HF_TOKEN` - Hugging Face authentication token
- `PATH` - System PATH
- All other environment variables

Sources: [src/huggingface_hub/cli/extensions.py:314-323]()

### Managing Extensions

The `hf extensions` command group provides subcommands to manage installed extensions.

#### Command Reference

| Command | Description | Usage |
|---------|-------------|-------|
| `install` | Install extension from GitHub | `hf extensions install owner/hf-name` |
| `update` | Update installed extension(s) | `hf extensions update [name]` |
| `list` | List installed extensions | `hf extensions list [--format table\|json]` |
| `remove` | Remove installed extension | `hf extensions remove <name>` |

#### Install Command

```bash
# Install from huggingface org (default)
hf extensions install hf-claude

# Install from specific owner
hf extensions install hanouticelina/hf-claude

# Force reinstall
hf extensions install hf-claude --force
```

The install process:
1. Parses repository identifier
2. Checks for name conflicts with built-in commands
3. Fetches repository metadata from GitHub
4. Downloads and installs binary or Python package
5. Creates manifest file
6. Makes executable (binary) or sets up venv (Python)

Sources: [src/huggingface_hub/cli/extensions.py:110-148]()

#### Update Command

```bash
# Update all installed extensions
hf extensions update

# Update a specific extension
hf extensions update hf-claude
```

The update process:
1. Fetches the latest commit SHA from GitHub for the extension's repository.
2. Compares it with the `commit_sha` in the local `manifest.json`.
3. If different, it performs a re-installation of the extension.
4. Reports whether the extension was updated, was already up-to-date, or was skipped due to errors.

Sources: [src/huggingface_hub/cli/extensions.py:158-180](), [src/huggingface_hub/cli/extensions.py:643-709]()

#### List Command

```bash
# List in table format
hf extensions list

# List in JSON format
hf extensions list --format json

# Quiet mode (names only)
hf extensions list -q
```

Output includes:
- Extension name
- Type (binary/python)
- Repository source
- Installation date
- Description

Sources: [src/huggingface_hub/cli/extensions.py:183-213]()

#### Remove Command

```bash
# Remove extension
hf extensions remove claude

# With confirmation prompt
hf extensions remove my-extension
```

The remove process:
1. Checks if extension exists
2. Prompts for confirmation (unless `-y` flag)
3. Deletes extension directory
4. Displays success message

Sources: [src/huggingface_hub/cli/extensions.py:216-252]()

### Help Integration

Installed extensions appear in the main CLI help output under an "Extension commands" section.

#### Help Display Flow

```mermaid
sequenceDiagram
    participant User
    participant app["app (HFCliApp)"]
    participant Group["FallbackTyperGroup"]
    participant help["list_installed_extensions_for_help()"]
    participant list["_list_installed_extensions()"]
    
    User->>app: hf --help
    app->>Group: format_commands()
    Group->>help: extra_commands_provider()
    help->>list: Get extensions
    list->>list: Scan EXTENSIONS_ROOT
    list->>list: Load manifests
    list-->>help: List of extensions
    help-->>Group: [(name, description), ...]
    Group->>Group: Format as "Extension commands" section
    Group-->>app: Formatted help
    app-->>User: Display help with extensions
```

Extension commands are displayed after built-in commands in a separate section with their descriptions.

Sources: [src/huggingface_hub/cli/extensions.py:327-350](), [src/huggingface_hub/cli/_cli_utils.py:25-30]()

### File System Layout

Extensions are stored in a standardized directory structure:

```
~/.local/share/hf/extensions/
├── claude/
│   ├── manifest.json
│   └── hf-claude (binary extension)
│
└── mem/
    ├── manifest.json
    └── venv/
        ├── bin/
        │   └── python
        │   └── hf-mem (executable script)
        └── lib/
            └── python3.11/
                └── site-packages/
                    └── hf_mem/
                        └── __main__.py
```

#### Extension Directory Structure

Each extension directory contains:
- `manifest.json` - Metadata about the extension
- Binary extensions: executable file named `hf-<name>`
- Python extensions: `venv/` directory with isolated environment, and an executable script (e.g., `hf-mem`) within `venv/bin` or `venv/Scripts`.

Sources: [src/huggingface_hub/cli/extensions.py:42]()

### Creating Extensions

To create an extension, developers must:

#### For Shell Script Extensions

1. Create a GitHub repository named `hf-<name>`
2. Provide an executable file named `hf-<name>` at the root
3. Ensure the binary has appropriate permissions
4. Accept command-line arguments via `$@`
5. (Optional) Add a `manifest.json` for a custom description.

**Example repository structure**:
```
hf-claude/
├── hf-claude (executable)
├── manifest.json (optional)
├── README.md
└── LICENSE
```

Sources: [docs/source/en/guides/cli-extensions.md:38-82]()

#### For Python Extensions

1. Create a GitHub repository named `hf-<name>`
2. Include `pyproject.toml`
3. Define a `[project.scripts]` entry point named `hf-<name>` in `pyproject.toml`.
4. Implement the Python function referenced by the entry point.

**Example repository structure**:
```
hf-mem/
├── pyproject.toml
├── src/
│   └── hf_mem/
│       ├── __init__.py
│       └── cli.py
├── README.md
└── LICENSE
```

**Example `src/hf_mem/cli.py`**:
```python
import sys

def main():
    print("Hello from hf-mem extension!")
    print(f"Arguments: {sys.argv[1:]}")

if __name__ == "__main__":
    main()
```

#### Package Configuration

For Python extensions using `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=64"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "hf-mem"
version = "0.1.0"
description = "A hello-world hf CLI extension"
requires-python = ">=3.10"

[project.scripts]
# This entry point is crucial for the extension system
hf-mem = "hf_mem.cli:main"
```

Sources: [docs/source/en/guides/cli-extensions.md:85-142]()

### Error Handling

The extensions system handles various error scenarios:

#### Installation Errors

| Error | Cause | Message |
|-------|-------|---------|
| Name conflict | Extension name matches built-in command | "Cannot install extension ... conflicts with existing command" |
| Already installed | Extension exists without `--force` | "Extension ... already installed. Use --force to overwrite." |
| GitHub fetch failed | Network error or invalid repo | Raises `CLIExtensionInstallError` |
| No valid extension | Neither binary nor Python found | "Could not install extension as binary or Python package" |

#### Dispatch Errors

| Error | Cause | Behavior |
|-------|-------|----------|
| Extension not found | Unknown command and no extension | Returns `None`, falls through to normal error |
| Corrupted manifest | Invalid JSON or missing fields | Raises `CLIError` |
| Execution failed | Extension exits with error | Propagates exit code |

Sources: [src/huggingface_hub/cli/extensions.py:110-148](), [src/huggingface_hub/cli/extensions.py:255-291]()

### Security Considerations

The extensions system includes security warnings and safeguards:

#### Warning Display

Every installation shows:
```
Security warning: this installs a third-party executable or Python package.
Install only from sources you trust.
```

#### Sandboxing Limitations

**Important**: Extensions run with the same permissions as the user and have access to:
- User's Hugging Face token (`HF_TOKEN`)
- File system permissions
- Network access
- All environment variables

**No sandboxing** is applied. Users must trust the extension source.

#### Best Practices for Users

1. Only install extensions from trusted sources
2. Review the source code on GitHub before installing
3. Be cautious with extensions requiring secrets/tokens
4. Use `--force` carefully when reinstalling
5. Regularly review installed extensions with `hf extensions list`

Sources: [src/huggingface_hub/cli/extensions.py:39-44](), [src/huggingface_hub/cli/extensions.py:120-123]()

### Implementation Details

#### Key Functions and Classes

| Entity | Type | Purpose |
|--------|------|---------|
| `ExtensionManifest` | dataclass | Stores extension metadata |
| `extension_install()` | command | Installs extension from GitHub |
| `extension_update()` | command | Updates installed extension(s) |
| `extension_list()` | command | Lists installed extensions |
| `extension_remove()` | command | Removes extension |
| `dispatch_unknown_top_level_extension()` | function | Fallback handler for unknown commands |
| `list_installed_extensions_for_help()` | function | Provides extensions for help display |
| `_dispatch_to_extension()` | function | Executes extension |
| `_list_installed_extensions()` | function | Scans extensions directory |

#### Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `DEFAULT_EXTENSION_OWNER` | `"huggingface"` | Default GitHub owner |
| `EXTENSIONS_ROOT` | `Path("~/.local/share/hf/extensions")` | Base directory |
| `MANIFEST_FILENAME` | `"manifest.json"` | Manifest file name |
| `_EXTENSIONS_GITHUB_TOPIC` | `"hf-extension"` | GitHub topic for discoverability |
| `_EXTENSIONS_DOWNLOAD_TIMEOUT` | `10` | GitHub API timeout (seconds) |
| `_EXTENSIONS_PIP_INSTALL_TIMEOUT` | `300` | pip install timeout (seconds) |

Sources: [src/huggingface_hub/cli/extensions.py:41-52]()

#### Utility Functions

```mermaid
graph LR
    A["_normalize_repo_id()"] --> B["Parse owner/hf-name"]
    C["_get_extension_dir()"] --> D["EXTENSIONS_ROOT / name"]
    E["_get_github_repo_info()"] --> F["GitHub API call"]
    G["_fetch_remote_binary()"] --> H["Download executable"]
    I["_create_venv()"] --> J["Create virtual env"]
    K["_install_package_in_venv()"] --> L["pip install"]
    M["_find_package_executable()"] --> N["Locate executable in venv"]
    O["_update_installed_extension()"] --> P["Check for new commit SHA and reinstall"]
```

Sources: [src/huggingface_hub/cli/extensions.py:353-370](), [src/huggingface_hub/cli/extensions.py:475-520](), [src/huggingface_hub/cli/extensions.py:643-709]()

## Agent Skills

The `hf` CLI provides a system for managing "skills" that AI assistants can use to interact with the Hugging Face Hub. These skills are essentially markdown files (`SKILL.md`) that describe the capabilities of the `hf` CLI in a format consumable by AI agents.

### Overview

- **Purpose**: To enable AI agents to understand and utilize the `hf` CLI for various Hub operations.
- **Format**: Skills are typically `SKILL.md` files, often prefixed with YAML front matter for metadata.
- **Installation Locations**: Skills can be installed globally (e.g., for system-wide agents) or locally (e.g., for user-specific agents).
- **`hf skills` CLI**: A dedicated command group for managing these skills.

Sources: [src/huggingface_hub/cli/skills.py:14-15]()

### `hf skills` CLI Commands

The `hf skills` command group allows users to manage skills for AI assistants.

```python
skills_cli = typer_factory(help="Manage skills for AI assistants.")
```

Sources: [src/huggingface_hub/cli/skills.py:111]()

#### `hf skills preview`

Prints the `hf-cli` skill markdown to stdout. This is useful for inspecting the generated skill definition.

```bash
hf skills preview
```

This command generates the `SKILL.md` content dynamically from the current state of the `hf` CLI, including all its commands, arguments, and help texts.

Sources: [src/huggingface_hub/cli/skills.py:499-504]()

#### `hf skills add`

Installs a skill for AI agents.

```bash
# Install the default hf-cli skill globally
hf skills add -g

# Install a specific skill from the marketplace to a local directory
hf skills add my-custom-skill --path ~/.my-agent/skills
```

- **`--global` / `-g`**: Installs the skill to a global location (`~/.cache/huggingface/agents/skills` or `~/.cache/huggingface/claude/skills`), making it available to system-wide AI agents.
- **`--path`**: Specifies a custom directory to install the skill.
- **`--force`**: Overwrites an existing skill if it's already installed.

The `hf-cli` skill is a special case; it's generated from the CLI's own structure. Other skills can be fetched from a Hugging Face skill marketplace (a bucket named `huggingface/skills`).

Sources: [src/huggingface_hub/cli/skills.py:399-440](), [src/huggingface_hub/cli/_skills.py:51-62]()

#### `hf skills list`

Lists installed skills.

```bash
hf skills list
hf skills list -g # List global skills
```

This command shows the name, path, and status of installed skills.

Sources: [src/huggingface_hub/cli/skills.py:443-469]()

#### `hf skills update`

Updates installed skills.

```bash
# Update all installed skills
hf skills update

# Update a specific skill globally
hf skills update hf-cli -g
```

- **`--global` / `-g`**: Updates skills in global locations.
- **`--path`**: Updates skills in a specific custom directory.
- **`--all`**: Updates all skills found in all configured roots (global and custom paths).

The `hf-cli` skill is regenerated from the current CLI version, while other marketplace skills are re-downloaded.

Sources: [src/huggingface_hub/cli/skills.py:472-496](), [src/huggingface_hub/cli/_skills.py:76-95]()

#### `hf skills remove`

Removes an installed skill.

```bash
hf skills remove hf-cli -g
```

- **`--global` / `-g`**: Removes the skill from global locations.
- **`--path`**: Removes the skill from a specific custom directory.

Sources: [src/huggingface_hub/cli/skills.py:507-519]()

### Skill Generation (`hf-cli` skill)

The `hf-cli` skill is dynamically generated from the `hf` CLI's command structure. This ensures that the skill definition is always up-to-date with the available commands and their parameters.

#### Process

1. **Collect Leaf Commands**: Recursively walks the Click/Typer command tree to find all executable commands. [src/huggingface_hub/cli/skills.py:142-159]()
2. **Format Command Signatures**: Extracts command names, required arguments, and optional flags, formatting them into a user-friendly syntax. [src/huggingface_hub/cli/skills.py:125-140](), [src/huggingface_hub/cli/skills.py:161-170]()
3. **Generate Markdown**: Combines a YAML prefix, an introductory text, a list of commands with their descriptions and examples, and a common options glossary into a single `SKILL.md` file. [src/huggingface_hub/cli/skills.py:58-69](), [src/huggingface_hub/cli/skills.py:200-209](), [src/huggingface_hub/cli/skills.py:212-220]()

#### `_SKILL_DESCRIPTION`

This string provides a high-level overview of what the `hf` CLI can do, guiding AI agents on when to invoke this skill. It lists various domains like authentication, cache management, repository operations, jobs, discussions, and more.

Sources: [src/huggingface_hub/cli/skills.py:34-55]()

#### `_SKILL_YAML_PREFIX`

This YAML front matter provides metadata for the skill, including its `name` (`hf-cli`) and a detailed `description`.

Sources: [src/huggingface_hub/cli/skills.py:58-69]()

### Internal Skill Management (`_skills.py`)

The `src/huggingface_hub/cli/_skills.py` module contains internal helpers for skill installation, updates, and marketplace interaction.

#### Key Components

- **`DEFAULT_SKILL_ID`**: `"hf-cli"` [src/huggingface_hub/cli/_skills.py:24]()
- **`DEFAULT_SKILLS_BUCKET_ID`**: `"huggingface/skills"` (the marketplace for skills) [src/huggingface_hub/cli/_skills.py:25]()
- **`MANAGED_MARKER_FILENAME`**: `".hf-skill-manifest.json"` (a marker file to identify skills managed by `hf`) [src/huggingface_hub/cli/_skills.py:29-31]()
- **`add_skill()`**: Installs a skill from the marketplace. [src/huggingface_hub/cli/_skills.py:51-62]()
- **`install_generated_skill()`**: Installs the `hf-cli` skill from locally generated content. [src/huggingface_hub/cli/_skills.py:65-73]()
- **`update_skills()`**: Re-syncs managed skill installations. [src/huggingface_hub/cli/_skills.py:76-95]()
- **`_load_marketplace_skills()`**: Fetches available skills from the `huggingface/skills` bucket. [src/huggingface_hub/cli/_skills.py:98-119]()
- **`_install_skill()`**: Generic function to install a skill into a destination directory, handling force-overwrite and atomic updates. [src/huggingface_hub/cli/_skills.py:138-168]()

#### Skill Update Check

The `check_skill_update()` function is called during `hf` CLI startup to notify users if their `hf-cli` skill is outdated. [src/huggingface_hub/cli/hf.py:49-53](), [src/huggingface_hub/cli/hf.py:163]()

```mermaid
graph TD
    A[hf CLI Startup] --> B{Is _COMPLETE_VAR set?}
    B -- No --> C[check_cli_update()]
    C --> D{Is current command 'skills' or 'update'?}
    D -- No --> E[check_skill_update()]
    E --> F[Load installed hf-cli skill]
    F --> G[Generate current hf-cli skill content]
    G --> H{Is installed skill content different?}
    H -- Yes --> I[Prompt user to run 'hf skills update']
    H -- No --> J[No action]
```

Sources: [src/huggingface_hub/cli/hf.py:156-163](), [src/huggingface_hub/cli/_skills.py:350-388]()

## System Commands

The `hf` CLI includes several commands for system-level operations, such as displaying environment information, checking the CLI version, and updating the CLI itself.

### `hf env`

Prints information about the current environment, including Python version, OS, `huggingface_hub` version, and relevant environment variables. This is useful for debugging and support.

```bash
hf env
```

Sources: [src/huggingface_hub/cli/system.py:29-32]()

### `hf version`

Prints the version of the `huggingface_hub` library that the `hf` CLI is using.

```bash
hf version
```

Sources: [src/huggingface_hub/cli/system.py:35-38]()

### `hf update`

Updates the `hf` CLI to the latest version available on PyPI. This command intelligently detects the installation method (pip, standalone installer, Homebrew) and uses the appropriate command to perform the update.

```bash
hf update
```

#### Update Logic

1. **Check for latest version**: Fetches the latest `huggingface_hub` version from PyPI. [src/huggingface_hub/cli/system.py:45]()
2. **Windows pip special case**: On Windows, if installed via pip, it instructs the user to run the `pip install -U huggingface_hub` command manually, as pip cannot replace `hf.exe` while it's running. [src/huggingface_hub/cli/system.py:50-60]()
3. **Run update script**: Calls `run_update()` which dispatches to the correct update mechanism based on `installation_method()`. [src/huggingface_hub/cli/system.py:69]()
4. **Skill update**: After updating, if the `hf-cli` skill was installed, it triggers a subprocess call to `hf skills update hf-cli` to refresh the skill definition for AI agents. [src/huggingface_hub/cli/system.py:77-81]()

Sources: [src/huggingface_hub/cli/system.py:39-81]()

## LFS Commands

The `hf` CLI provides commands to configure Git LFS for large file handling, particularly for files exceeding 5GB.

### `hf lfs-enable-largefiles`

Configures a local Git repository to use a custom multipart transfer agent for Git LFS. This enables efficient uploading of files larger than 5GB by splitting them into chunks.

```bash
hf lfs-enable-largefiles /path/to/your/repo
```

This command sets two Git configurations:
- `lfs.customtransfer.multipart.path hf`
- `lfs.customtransfer.multipart.args lfs-multipart-upload`

These settings tell Git LFS to use the `hf` CLI itself as the custom transfer agent for the "multipart" transfer type, specifically invoking the `lfs-multipart-upload` subcommand.

Sources: [src/huggingface_hub/cli/lfs.py:38-65]()

### `hf lfs-multipart-upload`

This is an **internal** command, not intended for direct user invocation. It implements the Git LFS custom transfer protocol for multipart uploads. Git LFS calls this command directly when it needs to upload large files configured with the multipart transfer agent.

#### Protocol Flow

1. **Initialization**: Git LFS sends an `init` message over stdin. The command responds with an empty confirmation. [src/huggingface_hub/cli/lfs.py:95-107]()
2. **Transfer Requests**: Git LFS sends `upload` messages for each file.
   - The command receives file details, completion URL, headers (including `chunk_size` and presigned URLs for parts). [src/huggingface_hub/cli/lfs.py:111-125]()
   - It reads the file in chunks and uploads each chunk to its corresponding presigned URL using HTTP PUT requests. [src/huggingface_hub/cli/lfs.py:139-164]()
   - Progress events are sent back to Git LFS via stdout. [src/huggingface_hub/cli/lfs.py:128-136](), [src/huggingface_hub/cli/lfs.py:155-164]()
   - After all parts are uploaded, it sends a completion request to the Hub with ETags of the parts. [src/huggingface_hub/cli/lfs.py:166-174]()
   - A `complete` event is sent to Git LFS. [src/huggingface_hub/cli/lfs.py:175]()
3. **Termination**: Git LFS sends a `terminate` message, and the command exits. [src/huggingface_hub/cli/lfs.py:77-80](), [src/huggingface_hub/cli/lfs.py:113-118]()

Sources: [src/huggingface_hub/cli/lfs.py:89-175]()

## Standalone Installers

The `huggingface_hub` library provides standalone installers for the `hf` CLI, making it easy to install and manage the CLI without relying on a system-wide Python environment or `pip`. These installers create an isolated virtual environment for the CLI.

### Installation Scripts

- **Linux/macOS**: `install.sh` [utils/installers/install.sh]()
- **Windows**: `install.ps1` [utils/installers/install.ps1]()

These scripts are typically invoked via `curl` or `powershell` from `hf.co/cli/install.sh` or `hf.co/cli/install.ps1`.

### Common Features

- **Isolated Environment**: Creates a dedicated Python virtual environment (e.g., `~/.hf-cli/venv`) to avoid conflicts with other Python installations. [utils/installers/install.sh:174-175](), [utils/installers/install.ps1:125]()
- **Wrapper Script/Executable**: Places a wrapper script (`hf`) or executable (`hf.exe`) in a user's `PATH` (default: `~/.local/bin` or `%USERPROFILE%\.local\bin`). [utils/installers/install.sh:43](), [utils/installers/install.ps1:130-131]()
- **Python Version Check**: Ensures Python 3.10+ is available. [utils/installers/install.sh:193-198](), [utils/installers/install.ps1:141-151]()
- **PATH Modification**: Offers to add the `hf` wrapper directory to the user's `PATH` in shell configuration files (`.bashrc`, `.zshrc`, `config.fish`, etc.). [utils/installers/install.sh:309-400](), [utils/installers/install.ps1:300-380]()
- **`--force`**: Recreates the virtual environment if it already exists. [utils/installers/install.sh:135](), [utils/installers/install.ps1:40]()
- **`--no-modify-path`**: Skips PATH modifications. [utils/installers/install.sh:138](), [utils/installers/install.ps1:41]()
- **`--with-transformers`**: Optionally installs the `transformers` library alongside `huggingface_hub`. [utils/installers/install.sh:141](), [utils/installers/install.ps1:42]()
- **`--exclude-skill`**: Skips installing the `hf-cli` skill for AI agents. [utils/installers/install.sh:144](), [utils/installers/install.ps1:43]()
- **`--verbose`**: Enables verbose output for debugging. [utils/installers/install.sh:147](), [utils/installers/install.ps1:40]()
- **Environment Variables**: Respects `HF_HOME` for the installation base directory and `HF_CLI_BIN_DIR` for the wrapper script location. [utils/installers/install.sh:104-105](), [utils/installers/install.ps1:35-36]()

### Installation Flow (Linux/macOS)

```mermaid
graph TD
    A[Start install.sh] --> B{Check for bash}
    B -- Yes --> C[Parse options]
    C --> D[Expand paths: BIN_DIR, HF_CLI_DIR, VENV_DIR]
    D --> E[Ensure Python 3.10+ is available]
    E --> F{Venv exists and --force not set?}
    F -- Yes --> G[Skip venv creation]
    F -- No --> H[Create venv]
    H --> I[Activate venv]
    I --> J[Install huggingface_hub and optional transformers]
    J --> K[Create hf wrapper script in BIN_DIR]
    K --> L{--no-modify-path set?}
    L -- No --> M[Update shell PATH]
    M --> N[Install hf-cli skill (unless --exclude-skill)]
    N --> O[Success message]
```

Sources: [utils/installers/install.sh:1-583]()

### Installation Flow (Windows)

```mermaid
graph TD
    A[Start install.ps1] --> B[Parse parameters]
    B --> C[Resolve paths: BIN_DIR, HF_CLI_DIR, VENV_DIR]
    C --> D[Find Python 3.10+]
    D --> E[Create directories]
    E --> F{Venv exists and -Force not set?}
    F -- Yes --> G[Skip venv creation]
    F -- No --> H[Create venv]
    H --> I[Install huggingface_hub and optional transformers]
    I --> J[Copy hf.exe to BIN_DIR]
    J --> K{NoModifyPath set?}
    K -- No --> L[Update user PATH environment variable]
    L --> M[Install hf-cli skill (unless -ExcludeSkill)]
    M --> N[Success message]
```

Sources: [utils/installers/install.ps1:1-497]()

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/package_reference/oauth.md](docs/source/en/package_reference/oauth.md)
- [docs/source/en/package_reference/webhooks_server.md](docs/source/en/package_reference/webhooks_server.md)
- [docs/source/en/quick-start.md](docs/source/en/quick-start.md)
- [src/huggingface_hub/_login.py](src/huggingface_hub/_login.py)
- [src/huggingface_hub/_oauth.py](src/huggingface_hub/_oauth.py)
- [src/huggingface_hub/utils/__init__.py](src/huggingface_hub/utils/__init__.py)
- [src/huggingface_hub/utils/_auth.py](src/huggingface_hub/utils/_auth.py)
- [src/huggingface_hub/utils/_git_credential.py](src/huggingface_hub/utils/_git_credential.py)
- [src/huggingface_hub/utils/_headers.py](src/huggingface_hub/utils/_headers.py)
- [src/huggingface_hub/utils/_oauth_device.py](src/huggingface_hub/utils/_oauth_device.py)
- [src/huggingface_hub/utils/_runtime.py](src/huggingface_hub/utils/_runtime.py)
- [src/huggingface_hub/utils/insecure_hashlib.py](src/huggingface_hub/utils/insecure_hashlib.py)
- [src/huggingface_hub/utils/sha.py](src/huggingface_hub/utils/sha.py)
- [tests/test_auth.py](tests/test_auth.py)
- [tests/test_login_utils.py](tests/test_login_utils.py)
- [tests/test_oauth.py](tests/test_oauth.py)
- [tests/test_utils_git_credentials.py](tests/test_utils_git_credentials.py)
- [tests/test_utils_headers.py](tests/test_utils_headers.py)
- [tests/test_utils_runtime.py](tests/test_utils_runtime.py)
- [tests/test_utils_sha.py](tests/test_utils_sha.py)

</details>



This document covers the authentication system in `huggingface_hub`, including token management, login mechanisms, multi-account support, and git credential integration. Authentication is implemented as a cross-cutting concern that supports all Hub API operations, from file downloads to repository management.

For information about HTTP error handling and retry logic, see page [Configuration and Environment Variables](#10). For repository management operations that use authentication, see page [Repository Operations](#2.1).

## Token Retrieval Priority

The library implements a four-tier fallback strategy for token retrieval, checked in the following priority order:

```mermaid
graph TB
    Start["get_token()"]
    
    Check1["1. _get_token_from_oidc()"]
    Found1{{"HF_OIDC_RESOURCE<br/>set and OIDC token<br/>exchange successful?"}}
    Return1["Return OIDC token"]
    
    Check2["2. _get_token_from_environment()"]
    Found2{{"HF_TOKEN or<br/>HUGGING_FACE_HUB_TOKEN<br/>env var set?"}}
    Return2["Return env var token"]
    
    Check3["3. _get_token_from_file_refreshed()"]
    Found3{{"Token file at<br/>HF_TOKEN_PATH<br/>exists and valid?"}}
    Return3["Return file token (refreshed if OAuth)"]
    
    Check4["4. _get_token_from_google_colab()"]
    Found4{{"Google Colab<br/>secret found?"}}
    Return4["Return Colab secret token"]
    
    ReturnNone["Return None"]
    
    Start --> Check1
    Check1 --> Found1
    Found1 -->|Yes| Return1
    Found1 -->|No| Check2
    
    Check2 --> Found2
    Found2 -->|Yes| Return2
    Found2 -->|No| Check3
    
    Check3 --> Found3
    Found3 -->|Yes| Return3
    Found3 -->|No| Check4
    
    Check4 --> Found4
    Found4 -->|Yes| Return4
    Found4 -->|No| ReturnNone
```

**Sources:** [src/huggingface_hub/utils/_auth.py:60-86]()

The priority system ensures that OIDC tokens (if configured) take precedence, followed by environment variables, then locally saved tokens (which can be refreshed if they are OAuth tokens), and finally Google Colab secrets. This design allows users to override the default token in specific execution contexts without modifying the saved configuration.

### OIDC Token Exchange

If the `HF_OIDC_RESOURCE` environment variable is set, `_get_token_from_oidc()` attempts to perform an OIDC token exchange. This is typically used in CI/CD environments with Trusted Publishers. If the exchange fails, an `OIDCError` is raised, as opting into OIDC is explicit and failures should be surfaced clearly.

**Sources:** [src/huggingface_hub/utils/_auth.py:60-86]()

### Environment Variable Tokens

The function `_get_token_from_environment()` checks two environment variables in order: `HF_TOKEN` (preferred) and `HUGGING_FACE_HUB_TOKEN` (for backward compatibility). Both variables are cleaned of trailing/leading whitespace and newlines using `_clean_token()`.

**Sources:** [src/huggingface_hub/utils/_auth.py:147-149]()

### Token File Storage and Refresh

The `_get_token_from_file_refreshed()` function attempts to read the token from the default token file location (`~/.cache/huggingface/token`, configurable via `HF_TOKEN_PATH`). If the token is an OAuth token and is close to expiry, it is transparently refreshed using `refresh_access_token()` and persisted before being returned.

**Sources:** [src/huggingface_hub/utils/_auth.py:216-240]()

### Google Colab Secret Integration

In Google Colab notebooks (excluding Colab Enterprise), the library automatically attempts to read the token from Google's userdata vault using `google.colab.userdata.get("HF_TOKEN")`. This access is requested only once per session and stored in the global variable `_GOOGLE_COLAB_SECRET` to avoid repeated vault access requests.

```mermaid
graph TD
    A[Start _get_token_from_google_colab()] --> B{Is Google Colab and not Enterprise?}
    B -- No --> C[Return None]
    B -- Yes --> D[Acquire _GOOGLE_COLAB_SECRET_LOCK]
    D --> E{Is _IS_GOOGLE_COLAB_CHECKED?}
    E -- Yes --> F[Return _GOOGLE_COLAB_SECRET]
    E -- No --> G[Try import google.colab.userdata]
    G -- ImportError --> H[Return None]
    G -- Success --> I[Try userdata.get("HF_TOKEN")]
    I -- NotebookAccessError --> J[Warn user, set _GOOGLE_COLAB_SECRET = None]
    I -- SecretNotFoundError --> K[Log info, set _GOOGLE_COLAB_SECRET = None]
    I -- ColabError --> L[Warn user, set _GOOGLE_COLAB_SECRET = None]
    I -- Success --> M[Set _GOOGLE_COLAB_SECRET = _clean_token(token)]
    J --> N[Set _IS_GOOGLE_COLAB_CHECKED = True]
    K --> N
    L --> N
    M --> N
    N --> F
```

**Sources:** [src/huggingface_hub/utils/_auth.py:89-145]()

The implementation uses a thread lock (`_GOOGLE_COLAB_SECRET_LOCK`) because `google.colab.userdata` is not thread-safe and can deadlock when multiple threads request access simultaneously, such as during parallel file downloads in `snapshot_download()`.

## Token Storage Locations

The library uses two file paths for token storage:

| File Path | Environment Variable | Purpose |
|-----------|---------------------|---------|
| `~/.cache/huggingface/token` | `HF_TOKEN_PATH` | Active token for the current session |
| `~/.cache/huggingface/stored_tokens` | `HF_STORED_TOKENS_PATH` | INI-formatted file storing multiple named tokens |

**Sources:** [src/huggingface_hub/constants.py]() (referenced via imports)

### Multi-Token Storage Format

The `stored_tokens` file uses INI format with each token stored under its display name:

```
[my-notebook-token]
hf_token = hf_***

[my-ci-token]
hf_token = hf_***
```

The `get_stored_tokens()` function parses this file using `configparser` and returns a dictionary mapping token names to token values. If parsing fails, an empty dictionary is returned and an error is logged.

**Sources:** [src/huggingface_hub/utils/_auth.py:243-268]()

The `_save_stored_tokens_full()` function writes the dictionary back to the INI file, creating parent directories if necessary and sorting token names for consistent ordering.

**Sources:** [src/huggingface_hub/utils/_auth.py:271-290]()

## Login and Logout Operations

### Login Flow

The `login()` function provides a unified interface that automatically detects the execution environment and delegates to the appropriate login method:

```mermaid
graph TD
    A[login(token, add_to_git_credential, skip_if_logged_in)] --> B{Is token provided?}
    B -- Yes --> C[Call _validate_and_save_token(token, add_to_git_credential)]
    B -- No --> D{Is notebook environment?}
    D -- Yes --> E[Call notebook_login(skip_if_logged_in)]
    D -- No --> F[Call interpreter_login(skip_if_logged_in)]
```

**Sources:** [src/huggingface_hub/_login.py:57-117]()

The `_validate_and_save_token()` helper function performs the actual login process:

1. Validates that the token is not an organization token (must not start with `"api_org"`)
2. Calls `whoami(token)` to verify token validity and retrieve token metadata
3. Extracts the token's display name from the response
4. Saves the token to `stored_tokens` file using `_save_token()`
5. Sets the token as active using `_set_active_token()`

**Sources:** [src/huggingface_hub/_login.py:389-413]()

### Notebook Login

The `notebook_login()` function displays an ipywidgets-based interface for token entry:

- Password widget for secure token input
- Checkbox for git credential helper integration
- Login button that triggers the authentication flow

After successful login, the widget displays the result message. The token value is immediately cleared from the widget to prevent it from being saved in the notebook file.

**Sources:** [src/huggingface_hub/_login.py:317-381]()

### Interpreter Login

The `interpreter_login()` function provides a terminal-based login flow:

1. Displays the Hugging Face ASCII logo
2. Shows existing login status if already logged in
3. Prompts for token using `getpass()` (hidden input)
4. Asks for git credential confirmation via `_ask_for_confirmation_no_tui()`
5. Calls `_login()` with the provided credentials

**Sources:** [src/huggingface_hub/_login.py:245-284]()

### OAuth Device Flow

When `login()` is called without a `token` in a non-notebook environment, it initiates an OAuth device flow. This involves:

1. Requesting a device code from the Hub using `request_device_code()`.
2. Displaying a URL and a user code to the user, prompting them to authorize the device in their browser.
3. Polling the Hub for an access token using `poll_device_token()` until authorization is granted or the code expires.
4. If successful, the retrieved access token and refresh token are saved.

**Sources:** [src/huggingface_hub/_login.py:287-314](), [src/huggingface_hub/utils/_oauth_device.py:10-100]()

### Logout Flow

```mermaid
graph TD
    A[logout(token_name)] --> B{Is token_name provided?}
    B -- No --> C[Delete HF_TOKEN_PATH and HF_STORED_TOKENS_PATH]
    B -- Yes --> D[Call _logout_from_token(token_name)]
    C --> E[Log: Successfully logged out from all access tokens.]
    D --> F[Log: Successfully logged out from {token_name}.]
    E --> G[Call unset_git_credential()]
    F --> G
    G --> H{Is token still present from Google Colab?}
    H -- Yes --> I[Raise OSError: Must unset HF_TOKEN in Colab secrets.]
    H -- No --> J{Is token still present from environment variables?}
    J -- Yes --> K[Raise OSError: Must clear HF_TOKEN and HUGGING_FACE_HUB_TOKEN env vars.]
    J -- No --> L[End]
```

**Sources:** [src/huggingface_hub/_login.py:120-161]()

The `_logout_from_token()` helper removes a specific token from `stored_tokens` and deletes the active token file if it matches.

**Sources:** [src/huggingface_hub/_login.py:416-436]()

## Multi-Token Management

The library supports managing multiple named tokens for different contexts (e.g., notebooks, CI/CD, different organizations).

### Token Switching

The `auth_switch()` function changes the active token:

```mermaid
graph TD
    A[auth_switch(token_name, add_to_git_credential)] --> B[Get token from _get_token_by_name(token_name)]
    B --> C{Is token found?}
    C -- No --> D[Raise ValueError: Token not found]
    C -- Yes --> E[Call _set_active_token(token_name, add_to_git_credential)]
    E --> F[Log: Active token is {token_name}]
    F --> G{Is HF_TOKEN environment variable set and different from active token?}
    G -- Yes --> H[Warn: HF_TOKEN env var will override]
    G -- No --> I[End]
    H --> I
```

**Sources:** [src/huggingface_hub/_login.py:162-195]()

The `_set_active_token()` function writes the token to `HF_TOKEN_PATH` and optionally sets it as a git credential:

**Sources:** [src/huggingface_hub/_login.py:439-465]()

### Listing Tokens

The `get_stored_tokens()` function retrieves all saved tokens. The `hf auth list` CLI command uses this to display all stored tokens in a formatted table:

```
  name                     | token          
--------------------------|---------------
* my-notebook-token       | hf_***1234
  my-ci-token             | hf_***5678
```

The asterisk (`*`) indicates the currently active token. If the `HF_TOKEN` environment variable is set, a warning is displayed noting that it overrides the active token.

**Sources:** [src/huggingface_hub/_login.py:198-231]()

## Git Credential Integration

The library can store tokens in git credential helpers, allowing them to be used automatically for git operations (push, pull, clone) with Hub repositories.

### Git Credential Helper Detection

```mermaid
graph TD
    A[is_git_credential_helper_configured()] --> B[List credential helpers using list_credential_helpers()]
    B --> C{Are any helpers configured?}
    C -- Yes --> D[Return True]
    C -- No --> E{Is Google Colab environment?}
    E -- Yes --> F[Call _set_store_as_git_credential_helper_globally()]
    F --> G[Return True]
    E -- No --> H[Warn user: No git credential helper configured]
    H --> I[Return False]
```

**Sources:** [src/huggingface_hub/_login.py:468-496]()

In Google Colab, the library automatically configures the `store` credential helper globally using `git config --global credential.helper store` to avoid showing warnings to users.

**Sources:** [src/huggingface_hub/_login.py:499-514]()

### Setting Git Credentials

When `add_to_git_credential=True` is passed to `login()` or `auth_switch()`, the token is stored in the configured git credential helpers using `set_git_credential()`. This function is implemented in `src/huggingface_hub/utils/_git_credential.py`. It writes the token to `git credential approve`'s stdin.

**Sources:** [src/huggingface_hub/_login.py:452-458](), [src/huggingface_hub/utils/_git_credential.py:55-76]()

### Unsetting Git Credentials

The `unset_git_credential()` function removes credentials from git credential helpers by writing to `git credential reject`'s stdin.

**Sources:** [src/huggingface_hub/utils/_git_credential.py:78-103]()

## OAuth for FastAPI Applications

The `_oauth.py` module provides experimental utilities to integrate Hugging Face OAuth login into FastAPI applications.

The `attach_huggingface_oauth()` function adds OAuth endpoints to a FastAPI app:
- `/oauth/huggingface/login`: Initiates the OAuth flow.
- `/oauth/huggingface/callback`: Handles the OAuth callback from the Hub.
- `/oauth/huggingface/logout`: Logs out the user.

It also adds `SessionMiddleware` to the FastAPI app to store OAuth information in the session.

**Sources:** [src/huggingface_hub/_oauth.py:124-182]()

The `parse_huggingface_oauth()` function (not shown in detail but part of the `_oauth.py` module) can then be used within route handlers to retrieve `OAuthInfo` about the logged-in user.

**Sources:** [src/huggingface_hub/_oauth.py:124-182]()

## Token Usage in HTTP Requests

### Building Authentication Headers

The `build_hf_headers()` function constructs HTTP headers for Hub API calls, including authorization and user-agent:

```mermaid
graph TD
    A[build_hf_headers(token, library_name, library_version, user_agent, headers)] --> B[token_to_send = get_token_to_send(token)]
    B --> C[user_agent_str = _http_user_agent(library_name, library_version, user_agent)]
    C --> D[Initialize hf_headers with user_agent_str]
    D --> E{Is token_to_send not None?}
    E -- Yes --> F[Add "authorization": "Bearer {token_to_send}" to hf_headers]
    E -- No --> G[Continue]
    F --> G
    G --> H{Are custom headers provided?}
    H -- Yes --> I[Update hf_headers with custom headers]
    H -- No --> J[Return hf_headers]
    I --> J
```

**Sources:** [src/huggingface_hub/utils/_headers.py:30-122]()

### Token Selection Logic

The `get_token_to_send()` function determines which token to send based on the `token` parameter:

| `token` Value | Behavior |
|---------------|----------|
| `str` (e.g., `"hf_***"`) | Use the provided token directly |
| `True` | Use cached token; raise `LocalTokenNotFoundError` if not found |
| `False` | Explicitly do not send any token |
| `None` | Use cached token unless `HF_HUB_DISABLE_IMPLICIT_TOKEN` is set |

**Sources:** [src/huggingface_hub/utils/_headers.py:125-154]()

The `HF_HUB_DISABLE_IMPLICIT_TOKEN` environment variable allows users to opt out of automatic token sending while still keeping the token saved locally for explicit use cases.

### User Agent Construction

The `_http_user_agent()` function builds a user-agent string containing:

1. Library name and version (if provided)
2. `huggingface_hub` version
3. Python version
4. Installed ML framework versions (torch, tensorflow, fastai, fastcore) if telemetry is enabled
5. Custom user-agent information (dict or string)
6. Origin tag from `HF_HUB_USER_AGENT_ORIGIN` environment variable

The function deduplicates entries to avoid redundancy when user-agent information is passed through multiple layers.

**Sources:** [src/huggingface_hub/utils/_headers.py:157-208]()

## Security Considerations

### Token Validation

The library performs several security checks during login:

1. **Organization Token Rejection**: Tokens starting with `"api_org"` are rejected. Only personal account tokens are valid for login operations.

**Sources:** [src/huggingface_hub/_login.py:395-396]()

2. **Token Verification**: The `whoami(token)` API call validates the token with the Hub server before saving it locally.

**Sources:** [src/huggingface_hub/_login.py:398-400]()

### Token Cleanup

Tokens are cleaned using `_clean_token()` to remove trailing/leading whitespace and newlines. Empty strings after cleaning are converted to `None`.

**Sources:** [src/huggingface_hub/utils/_auth.py:207-214]()

### Notebook Security

In `notebook_login()`, the token widget value is immediately cleared after login to prevent the token from being saved in the notebook file:

```python
token_widget.value = ""  # Erase token
```

**Sources:** [src/huggingface_hub/_login.py:369]()

### Environment Variable Priority

The priority system prevents accidental token exposure by allowing environment-specific overrides:

- OIDC tokens (highest priority) are short-lived and context-specific.
- Environment variables allow temporary overrides in CI/CD or container environments.
- File-based tokens (lower priority) are used as the default for local development and can be refreshed.
- Google Colab secrets (lowest priority in the `get_token()` chain) ensure tokens are stored in Google's secure vault.

This design ensures that more secure, context-specific tokens automatically take precedence over general-purpose saved tokens.

## Integration with Other Components

Authentication is used throughout the library:

| Component | Usage |
|-----------|-------|
| `HfApi` | All API methods call `build_hf_headers()` to include authentication |
| `Repository` | Git operations use git credential helpers configured by `set_git_credential()` |
| `InferenceClient` | Provider-specific authentication is handled separately, but HF Inference API uses standard token authentication |
| `hf_hub_download` / `upload_file` | File operations include authentication headers for LFS endpoints |
| `snapshot_download` | Parallel downloads share the same token retrieved once per session |

**Sources:** Cross-cutting concern referenced in [Diagram 5]() from architecture diagrams

## Environment Detection

The library uses several runtime detection functions to adapt authentication behavior:

| Function | Purpose |
|----------|---------|
| `is_google_colab()` | Detect Google Colab to enable secret vault integration |
| `is_colab_enterprise()` | Exclude Colab Enterprise from secret vault flow |
| `is_notebook()` | Determine whether to show widget or terminal login |

**Sources:** [src/huggingface_hub/utils/_runtime.py:286-312]()

These functions enable the library to provide appropriate authentication UX for each environment without requiring explicit configuration from users.

---

# Page: HTTP Layer and Utilities

# HTTP Layer and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/cli/_errors.py](src/huggingface_hub/cli/_errors.py)
- [src/huggingface_hub/errors.py](src/huggingface_hub/errors.py)
- [src/huggingface_hub/utils/__init__.py](src/huggingface_hub/utils/__init__.py)
- [src/huggingface_hub/utils/_headers.py](src/huggingface_hub/utils/_headers.py)
- [src/huggingface_hub/utils/_http.py](src/huggingface_hub/utils/_http.py)
- [src/huggingface_hub/utils/_runtime.py](src/huggingface_hub/utils/_runtime.py)
- [tests/test_cli_errors.py](tests/test_cli_errors.py)
- [tests/test_login_utils.py](tests/test_login_utils.py)
- [tests/test_utils_errors.py](tests/test_utils_errors.py)
- [tests/test_utils_headers.py](tests/test_utils_headers.py)
- [tests/test_utils_http.py](tests/test_utils_http.py)
- [tests/test_utils_runtime.py](tests/test_utils_runtime.py)

</details>



This page provides a high-level overview of the shared infrastructure that underpins the public APIs of `huggingface_hub`. This includes the HTTP client management, error handling mechanisms, and a tour of the general utility functions available in the `src/huggingface_hub/utils` package. This shared infrastructure ensures robust, consistent, and user-friendly interactions with the Hugging Face Hub.

**Scope**: This page serves as a parent page, introducing the core concepts and linking to child pages for detailed explanations.

---

## HTTP Sessions, Retries, and Errors

The `huggingface_hub` library manages HTTP communication through a robust layer that handles session management, request retries, rate limiting, and structured error reporting. This ensures reliable interaction with the Hugging Face Hub, even in the face of transient network issues or server-side limitations.

### Key Components:
- **HTTP Sessions**: Manages `httpx` client instances for both synchronous (`get_session`) and asynchronous (`get_async_session`) operations, including their lifecycle and configuration.
- **Retry Mechanisms**: Implements exponential backoff (`http_backoff`, `http_stream_backoff`) to automatically retry failed requests based on status codes or exceptions.
- **Rate Limit Handling**: Parses `RateLimitInfo` from HTTP headers and integrates with the retry logic to pause requests when rate limits are hit.
- **Error Handling**: Defines a comprehensive exception hierarchy (`HfHubHTTPError` and its subclasses in `src/huggingface_hub/errors.py`) and a central function (`hf_raise_for_status`) to convert HTTP responses into specific, actionable Python exceptions.
- **Offline Mode**: Supports an offline mode to prevent any network requests.
- **Request Tracing**: Injects unique request IDs for easier debugging.

For a detailed exploration of these topics, including client factories, backoff algorithms, rate limit parsing, the error hierarchy, and CLI error formatting, see [HTTP Sessions, Retries and Errors](#9.1).

Sources: [src/huggingface_hub/utils/_http.py:14-1233](), [src/huggingface_hub/errors.py:1-629](), [src/huggingface_hub/cli/_errors.py:14-155]()

---

## Utilities Package Reference

The `src/huggingface_hub/utils` package is a collection of shared helper functions and classes used across the entire library. These utilities cover a wide range of common tasks, from input validation and path manipulation to logging, date parsing, and runtime environment detection.

### Key Areas Covered:
- **Validators**: Functions like `validate_hf_hub_args` and `validate_repo_id` ensure inputs conform to expected formats [src/huggingface_hub/utils/__init__.py:177-180]().
- **Paths and Files**: Helpers for filtering repository objects and managing forbidden folders [src/huggingface_hub/utils/__init__.py:109-113]().
- **Logging and Progress Bars**: Integration with `tqdm` for progress bars and standard Python logging [src/huggingface_hub/utils/__init__.py:206-215]().
- **Datetime Utilities**: Functions for parsing various datetime formats [src/huggingface_hub/utils/__init__.py:59-61]().
- **Typing Helpers**: Utilities for inspecting and manipulating type hints [src/huggingface_hub/utils/__init__.py:172-176]().
- **Runtime Environment**: Functions to detect installed packages and their versions, as well as the execution environment (e.g., Colab, notebook) [src/huggingface_hub/utils/_runtime.py:14-448]().
- **Subprocess and Chunks**: Helpers for running external commands and chunking iterables [src/huggingface_hub/utils/__init__.py:56-58](), [src/huggingface_hub/utils/__init__.py:158-162]().
- **Pagination**: Utilities for handling paginated API responses [src/huggingface_hub/utils/__init__.py:105-108]().
- **Telemetry**: Functions for sending anonymous usage data [src/huggingface_hub/utils/__init__.py:163-165]().
- **Deprecation**: Mechanisms for marking and handling deprecated features.
- **Fixes**: Workarounds for known issues or specific platform behaviors [src/huggingface_hub/utils/__init__.py:69-73]().
- **Parsing**: General-purpose parsing functions, including rate limit headers [src/huggingface_hub/utils/_http.py:85-141]().
- **Agent Detection**: Utilities to detect the user agent and library making requests [src/huggingface_hub/utils/__init__.py:62-65]().

For a comprehensive tour of the `src/huggingface_hub/utils` package, including detailed descriptions of its modules and functions, see [Utilities Package Reference](#9.2).

Sources: [src/huggingface_hub/utils/__init__.py:1-234](), [src/huggingface_hub/utils/_runtime.py:1-448]()

---

# Page: HTTP Sessions, Retries and Errors

# HTTP Sessions, Retries and Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/cli/_errors.py](src/huggingface_hub/cli/_errors.py)
- [src/huggingface_hub/errors.py](src/huggingface_hub/errors.py)
- [src/huggingface_hub/utils/_http.py](src/huggingface_hub/utils/_http.py)
- [tests/test_cli_errors.py](tests/test_cli_errors.py)
- [tests/test_utils_errors.py](tests/test_utils_errors.py)
- [tests/test_utils_http.py](tests/test_utils_http.py)

</details>



## Purpose and scope

This page describes the shared HTTP layer in `huggingface_hub`: response rate-limit parsing, retry-related behavior evidenced by the tests, HTTP error conversion and metadata, offline-mode errors, and CLI formatting for known exceptions. The provided source excerpts do not include the implementations of `get_session`, `get_async_session`, `http_backoff`, streaming backoff, or `hf_raise_for_status`; where their behavior is not visible in the excerpts, this page identifies the boundary rather than inferring implementation details. [src/huggingface_hub/utils/_http.py:14-14](); [src/huggingface_hub/errors.py:83-100](); [src/huggingface_hub/cli/_errors.py:14-36](); [tests/test_utils_http.py:22-40]()

Sources: [src/huggingface_hub/utils/_http.py:14-14](); [src/huggingface_hub/errors.py:83-100](); [src/huggingface_hub/cli/_errors.py:14-36](); [tests/test_utils_http.py:22-40]()

## HTTP layer at a glance

The visible HTTP utility module imports `httpx2`, the offline-mode exception, and several Hub-specific HTTP exceptions. It defines rate-limit parsing, retry-after parsing, and request-identification constants in the excerpt shown here. The tests import session factories, `http_backoff`, and `hf_raise_for_status` from the same module, but their implementations are outside the provided excerpt. [src/huggingface_hub/utils/_http.py:33-54](); [src/huggingface_hub/utils/_http.py:57-85](); [src/huggingface_hub/utils/_http.py:144-173](); [tests/test_utils_http.py:22-40]()

**Diagram: HTTP concepts mapped to code entities**

```mermaid
flowchart LR
    Caller["HTTP caller"] --> Session["get_session / get_async_session"]
    Session --> Backoff["http_backoff"]
    Backoff --> Response["httpx2 response"]
    Response --> Status["hf_raise_for_status"]
    Status --> HubError["HfHubHTTPError and specialized errors"]
    Response --> Rate["parse_ratelimit_headers"]
    Status --> Trace["X_REQUEST_ID / X_AMZN_TRACE_ID / X_AMZ_CF_ID"]
    Offline["HF_HUB_OFFLINE"] --> OfflineError["OfflineModeIsEnabled"]
```

Sources: [tests/test_utils_http.py:22-40](); [src/huggingface_hub/utils/_http.py:33-48](); [src/huggingface_hub/utils/_http.py:57-85](); [src/huggingface_hub/utils/_http.py:169-173](); [src/huggingface_hub/errors.py:83-100]()

**Diagram: Error-handling path mapped to code entities**

```mermaid
flowchart TD
    Response["httpx2 Response"] --> Raise["hf_raise_for_status"]
    Raise --> Hf["HfHubHTTPError"]
    Hf --> RequestId["request_id"]
    Hf --> ServerMessage["server_message"]
    Hf --> Specialized["RepositoryNotFoundError / RevisionNotFoundError / EntryNotFoundError"]
    Specialized --> CLI["format_known_exception"]
    Hf --> CLI
    CLI --> Output["CLI-friendly message"]
```

Sources: [src/huggingface_hub/errors.py:90-149](); [src/huggingface_hub/cli/_errors.py:108-155](); [tests/test_utils_errors.py:17-123]()

## Sessions and request tracing

The test module imports `get_session`, `get_async_session`, `default_client_factory`, and `set_client_factory`, and checks that `default_client_factory()` produces an `httpx2.Client`. These imports and assertions establish the public test surface and client type, but the provided excerpts do not show session caching, factory replacement semantics, async client lifecycle, or shutdown behavior. [tests/test_utils_http.py:22-40](); [tests/test_utils_http.py:48-58]()

The HTTP utility defines request-ID header constants: `X_REQUEST_ID` is `"x-request-id"`, `X_AMZN_TRACE_ID` is `"X-Amzn-Trace-Id"`, and `X_AMZ_CF_ID` is `"x-amz-cf-id"`. The `HfHubHTTPError` constructor reads those headers in that order of precedence and stores the selected identifier as `request_id`. It also retains the response, request, and optional server message. [src/huggingface_hub/utils/_http.py:169-173](); [src/huggingface_hub/errors.py:120-135]()

| Concern | Code entity | Visible responsibility |
|---|---|---|
| Sync and async session access | `get_session`, `get_async_session` | Imported by the HTTP tests; implementation is not included in the supplied excerpt. [tests/test_utils_http.py:22-40]() |
| Client construction | `default_client_factory` | The test verifies its context-managed result is an `httpx2.Client`. [tests/test_utils_http.py:48-58]() |
| Client factory configuration | `set_client_factory` | Imported by the tests; implementation and semantics are not included in the supplied excerpt. [tests/test_utils_http.py:22-40]() |
| Request tracing | `X_REQUEST_ID`, `X_AMZN_TRACE_ID`, `X_AMZ_CF_ID` | Header names used to identify requests in HTTP errors. [src/huggingface_hub/utils/_http.py:169-173]() |

Sources: [tests/test_utils_http.py:22-58](); [src/huggingface_hub/utils/_http.py:169-173](); [src/huggingface_hub/errors.py:120-135]()

## Retries and streaming backoff

The tests exercise `http_backoff` with a mocked session request. They verify that a successful call forwards the HTTP method, URL, and supplied `data`; that configured exceptions can trigger retries; and that the final response or exception is returned or raised after the retry budget is exhausted. [tests/test_utils_http.py:60-103]()

The tests also verify retries for configured status codes, including 503 and 504, and a case where a caller explicitly configures 200 as a retry status. In the latter case, repeated 200 responses are retried and the final response is returned. [tests/test_utils_http.py:104-153]()

For exception retries, the tests expect exponential waits that increase from the configured base time and stop at the configured maximum wait time. The shown case uses `base_wait_time=0.1`, `max_wait_time=0.5`, and `max_retries=5`, and expects five waits before the final failure. [tests/test_utils_http.py:155-183]()

The test excerpt begins a test named `test_backoff_on_429_uses_ratelimit_header`, but its body is not included. It therefore does not establish the exact 429 delay policy. The provided material also does not show a streaming-backoff implementation or tests for it. [tests/test_utils_http.py:185-185]()

| Tested retry input | Verified behavior |
|---|---|
| `retry_on_exceptions=ValueError` | A transient exception can be retried until a later request succeeds. [tests/test_utils_http.py:78-93]() |
| `max_retries=3` | The tests expect an initial attempt plus three retries before the exception or retryable status ultimately fails. [tests/test_utils_http.py:95-124]() |
| `retry_on_status_codes=(503, 504)` | Responses with configured retry status codes are retried. [tests/test_utils_http.py:104-124]() |
| `base_wait_time`, `max_wait_time` | The tested wait sequence grows exponentially and is capped by the maximum. [tests/test_utils_http.py:155-183]() |
| `streaming` backoff | Implementation and behavior are not visible in the supplied excerpts. [src/huggingface_hub/utils/_http.py:1-207]() |

**Diagram: `http_backoff` behavior covered by tests**

```mermaid
flowchart TD
    Start["http_backoff(method, url, ...)"] --> Attempt["session.request"]
    Attempt --> Exception{"Retryable exception?"}
    Exception -->|"yes and retries remain"| Wait["exponential wait, capped by max_wait_time"]
    Wait --> Attempt
    Exception -->|"no or exhausted"| Raise["raise final exception"]
    Attempt --> Status{"Retryable status code?"}
    Status -->|"yes and retries remain"| Wait
    Status -->|"no or exhausted"| Return["return response"]
```

Sources: [tests/test_utils_http.py:60-103](); [tests/test_utils_http.py:104-153](); [tests/test_utils_http.py:155-183]()

## Rate-limit and `Retry-After` parsing

`RateLimitInfo` is a frozen dataclass containing `resource_type`, `remaining`, and `reset_in_seconds`, with optional `limit` and `window_seconds`. `parse_ratelimit_headers` searches header names case-insensitively for `ratelimit` and `ratelimit-policy`. It returns `None` when the rate-limit header is missing or does not match the supported pattern. [src/huggingface_hub/utils/_http.py:57-75](); [src/huggingface_hub/utils/_http.py:78-120]()

The rate-limit value parser extracts a resource name and the `r` and `t` values. If a policy header matches the supported policy pattern, it also extracts `q` as the limit and `w` as the window length; otherwise those optional fields remain `None`. [src/huggingface_hub/utils/_http.py:78-82](); [src/huggingface_hub/utils/_http.py:118-141]()

`_parse_retry_after` recognizes header names case-insensitively and accepts a non-negative integer delay in seconds. Empty or missing values return `None`; HTTP-date values are not supported by the shown implementation. [src/huggingface_hub/utils/_http.py:144-166]()

| Header or field | Parsing rule |
|---|---|
| `ratelimit` | Reads the `resource_type`, remaining request count (`r`), and reset delay (`t`) when the supported pattern matches. [src/huggingface_hub/utils/_http.py:78-80](); [src/huggingface_hub/utils/_http.py:118-124]() |
| `ratelimit-policy` | Optionally reads `q` as `limit` and `w` as `window_seconds`. [src/huggingface_hub/utils/_http.py:81-82](); [src/huggingface_hub/utils/_http.py:126-141]() |
| `Retry-After` integer | Returns the integer number of seconds. [src/huggingface_hub/utils/_http.py:144-166]() |
| `Retry-After` HTTP-date | Returns `None`; date parsing is explicitly unsupported in the shown implementation. [src/huggingface_hub/utils/_http.py:147-150](); [src/huggingface_hub/utils/_http.py:164-166]() |

Sources: [src/huggingface_hub/utils/_http.py:57-85](); [src/huggingface_hub/utils/_http.py:106-166]()

## Offline mode

`OfflineModeIsEnabled` is a `ConnectionError` subclass. Its documented condition is an attempted request while `HF_HUB_OFFLINE=1` is set. The provided excerpts define the exception and show that it is imported by the HTTP utility and included in CLI error formatting; they do not show where requests are intercepted or how offline mode is enforced. [src/huggingface_hub/errors.py:83-88](); [src/huggingface_hub/utils/_http.py:33-36](); [src/huggingface_hub/cli/_errors.py:19-36](); [src/huggingface_hub/cli/_errors.py:128-135]()

Sources: [src/huggingface_hub/errors.py:83-88](); [src/huggingface_hub/utils/_http.py:33-36](); [src/huggingface_hub/cli/_errors.py:19-36](); [src/huggingface_hub/cli/_errors.py:128-135]()

## `hf_raise_for_status` and HTTP error metadata

The tests import `hf_raise_for_status` from `huggingface_hub.utils._http` and verify representative status-to-exception outcomes. A response marked `RepoNotFound` produces `RepositoryNotFoundError`; `RevisionNotFound` produces `RevisionNotFoundError`; `EntryNotFound` produces `EntryNotFoundError`; and an HTTP 400 produces `BadRequestError`. The tests also cover an optional `endpoint_name` that appears in the bad-request message. [tests/test_utils_errors.py:14-15](); [tests/test_utils_errors.py:17-113]()

Other tested cases distinguish repository access and authentication outcomes: a 403 response with a disabled-resource message produces `DisabledRepoError`; a 401 on a repository API URL without an invalid-token message is treated as `RepositoryNotFoundError`; a 401 with an invalid-credentials message and a 403 on a non-repository endpoint produce `HfHubHTTPError`. A fallback 404 also produces `HfHubHTTPError`. [tests/test_utils_errors.py:27-79](); [tests/test_utils_errors.py:115-123]()

The `HfHubHTTPError` base class inherits from both `httpx2.HTTPError` and `OSError`. Its constructor requires a response, captures request and response objects, selects a request ID from the configured headers, and stores an optional `server_message`. `append_to_message` extends the exception message, and the class supplies reconstruction logic for pickling. [src/huggingface_hub/errors.py:83-100](); [src/huggingface_hub/errors.py:120-149]()

The HTTP utility excerpt declares regexes used to recognize repository and bucket API URLs and a pattern for extracting job IDs from job API URLs. The provided excerpt does not include how those patterns are used by `hf_raise_for_status`. [src/huggingface_hub/utils/_http.py:175-207]()

| HTTP condition tested | Resulting exception |
|---|---|
| 404 with `X-Error-Code: RepoNotFound` | `RepositoryNotFoundError`. [tests/test_utils_errors.py:18-25]() |
| 404 with `X-Error-Code: RevisionNotFound` | `RevisionNotFoundError`. [tests/test_utils_errors.py:81-88]() |
| 404 with `X-Error-Code: EntryNotFound` | `EntryNotFoundError`. [tests/test_utils_errors.py:90-97]() |
| 400 response | `BadRequestError`; an `endpoint_name` may be included in the message. [tests/test_utils_errors.py:99-113]() |
| 403 with disabled-resource message | `DisabledRepoError`. [tests/test_utils_errors.py:27-37]() |
| 401 on a repository API URL, no invalid-token message | `RepositoryNotFoundError`. [tests/test_utils_errors.py:39-46]() |
| 401 with invalid-credentials message, or 403 on a non-repository endpoint | `HfHubHTTPError`. [tests/test_utils_errors.py:48-79]() |
| Unclassified 404 | Fallback `HfHubHTTPError`. [tests/test_utils_errors.py:115-123]() |

Sources: [src/huggingface_hub/errors.py:83-149](); [src/huggingface_hub/utils/_http.py:169-207](); [tests/test_utils_errors.py:14-123]()

## Exception hierarchy

The visible `errors.py` excerpt defines several independent exception families. `HfHubHTTPError` is the common Hub HTTP exception shown here; `OfflineModeIsEnabled` is a connection error; inference timeouts and text-generation errors have their own HTTP-related bases. The excerpt ends before all error definitions, so this section only describes classes whose definitions are included. [src/huggingface_hub/errors.py:83-100](); [src/huggingface_hub/errors.py:152-210]()

**Diagram: Exception relationships visible in `errors.py`**

```mermaid
classDiagram
    Exception <|-- ConnectionError
    ConnectionError <|-- OfflineModeIsEnabled
    HTTPError <|-- HfHubHTTPError
    OSError <|-- HfHubHTTPError
    HTTPError <|-- InferenceTimeoutError
    TimeoutError <|-- InferenceTimeoutError
    Exception <|-- InferenceEndpointError
    InferenceEndpointError <|-- InferenceEndpointTimeoutError
    TimeoutError <|-- InferenceEndpointTimeoutError
    HTTPError <|-- TextGenerationError
    TextGenerationError <|-- ValidationError
    TextGenerationError <|-- GenerationError
    TextGenerationError <|-- OverloadedError
    TextGenerationError <|-- IncompleteGenerationError
    TextGenerationError <|-- UnknownError
```

Sources: [src/huggingface_hub/errors.py:83-100](); [src/huggingface_hub/errors.py:152-210]()

| Class | Base class(es) shown | Role visible in the definition |
|---|---|---|
| `OfflineModeIsEnabled` | `ConnectionError` | Signals an attempted request when offline mode is enabled. [src/huggingface_hub/errors.py:86-88]() |
| `HfHubHTTPError` | `HTTPError`, `OSError` | Hub HTTP error carrying response/request context and server details. [src/huggingface_hub/errors.py:90-100](); [src/huggingface_hub/errors.py:120-149]() |
| `InferenceTimeoutError` | `HTTPError`, `TimeoutError` | Inference request timeout or unavailable-model error. [src/huggingface_hub/errors.py:152-156]() |
| `InferenceEndpointError` | `Exception` | Generic Inference Endpoint exception. [src/huggingface_hub/errors.py:159-164]() |
| `InferenceEndpointTimeoutError` | `InferenceEndpointError`, `TimeoutError` | Inference Endpoint wait timeout. [src/huggingface_hub/errors.py:166-168]() |
| `TextGenerationError` | `HTTPError` | Base for the shown text-generation error classes. [src/huggingface_hub/errors.py:186-190]() |
| `ValidationError`, `GenerationError`, `OverloadedError`, `IncompleteGenerationError`, `UnknownError` | `TextGenerationError` | Specialized text-generation errors. [src/huggingface_hub/errors.py:193-210]() |

Sources: [src/huggingface_hub/errors.py:83-100](); [src/huggingface_hub/errors.py:152-210]()

## CLI error formatting

`format_known_exception` iterates over `CLI_ERROR_MAPPINGS` and returns the first formatter whose exception type matches via `isinstance`; if none matches, it returns `None`. Mapping order matters for subclass relationships: the code places `GatedRepoError` before `RepositoryNotFoundError`, and `IncompleteSnapshotError` before `LocalEntryNotFoundError`. [src/huggingface_hub/cli/_errors.py:128-155]()

The formatters provide actionable messages for common Hub conditions. Repository and bucket not-found formatters include authentication guidance and a suggested `hf repos create` or `hf buckets create` command. Gated-repository messages report that approval is required. Remote-entry formatting can include the response URL, while incomplete-snapshot formatting adds the snapshot path. [src/huggingface_hub/cli/_errors.py:39-73](); [src/huggingface_hub/cli/_errors.py:76-106]()

Most mapped errors are rendered without a traceback. `CLIError` is rendered as its message; `CLIExtensionInstallError` is a special case that includes the cause traceback, if present, followed by the formatted CLI error message. [src/huggingface_hub/cli/_errors.py:108-125](); [src/huggingface_hub/cli/_errors.py:143-148]()

| Error type | CLI output behavior |
|---|---|
| `RepositoryNotFoundError` | Names the repository, gives authentication guidance, and suggests a create command; non-model repo types add `--type`. [src/huggingface_hub/cli/_errors.py:39-54]() |
| `GatedRepoError` | Reports access denial and required approval. [src/huggingface_hub/cli/_errors.py:57-62]() |
| `BucketNotFoundError` | Gives authentication guidance and suggests a bucket creation command. [src/huggingface_hub/cli/_errors.py:64-73]() |
| `RemoteEntryNotFoundError` | Reports the missing file and includes its URL when available. [src/huggingface_hub/cli/_errors.py:76-85]() |
| `RevisionNotFoundError` | Reports the missing revision and suggests checking the revision parameter when no repository ID is available. [src/huggingface_hub/cli/_errors.py:101-106]() |
| `LocalTokenNotFoundError` | Prompts the user to run `hf auth login`. [src/huggingface_hub/cli/_errors.py:128-137]() |
| `HfHubHTTPError` | Uses the exception’s string representation. [src/huggingface_hub/cli/_errors.py:142-144]() |
| `CLIExtensionInstallError` | Includes the cause traceback when present, followed by the CLI-formatted message. [src/huggingface_hub/cli/_errors.py:113-125]() |
| Unmapped exception | `format_known_exception` returns `None`. [src/huggingface_hub/cli/_errors.py:151-155]() |

Sources: [src/huggingface_hub/cli/_errors.py:39-155]()

## Testing and implementation boundaries

The supplied HTTP tests confirm that the utility API includes session factories, `http_backoff`, `hf_raise_for_status`, rate-limit parsing, and a configurable client factory. They also exercise retry budgets, status-code retries, retry delays, and error conversions. These tests are useful behavioral references, but the excerpts do not expose the implementations needed to document internal session storage, streaming retries, or the precise request interception path for offline mode. [tests/test_utils_http.py:22-40](); [tests/test_utils_http.py:60-185](); [tests/test_utils_errors.py:14-123]()

Sources: [tests/test_utils_http.py:22-40](); [tests/test_utils_http.py:60-185](); [tests/test_utils_errors.py:14-123]()

---

# Page: Utilities Package Reference

# Utilities Package Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/model-cards.md](docs/source/en/guides/model-cards.md)
- [docs/source/en/package_reference/dataclasses.md](docs/source/en/package_reference/dataclasses.md)
- [docs/source/en/package_reference/file_download.md](docs/source/en/package_reference/file_download.md)
- [docs/source/en/package_reference/utilities.md](docs/source/en/package_reference/utilities.md)
- [src/huggingface_hub/_revision.py](src/huggingface_hub/_revision.py)
- [src/huggingface_hub/cli/download.py](src/huggingface_hub/cli/download.py)
- [src/huggingface_hub/cli/upload.py](src/huggingface_hub/cli/upload.py)
- [src/huggingface_hub/dataclasses.py](src/huggingface_hub/dataclasses.py)
- [src/huggingface_hub/utils/_chunk_utils.py](src/huggingface_hub/utils/_chunk_utils.py)
- [src/huggingface_hub/utils/_datetime.py](src/huggingface_hub/utils/_datetime.py)
- [src/huggingface_hub/utils/_deprecation.py](src/huggingface_hub/utils/_deprecation.py)
- [src/huggingface_hub/utils/_detect_agent.py](src/huggingface_hub/utils/_detect_agent.py)
- [src/huggingface_hub/utils/_dotenv.py](src/huggingface_hub/utils/_dotenv.py)
- [src/huggingface_hub/utils/_fixes.py](src/huggingface_hub/utils/_fixes.py)
- [src/huggingface_hub/utils/_parsing.py](src/huggingface_hub/utils/_parsing.py)
- [src/huggingface_hub/utils/_paths.py](src/huggingface_hub/utils/_paths.py)
- [src/huggingface_hub/utils/_subprocess.py](src/huggingface_hub/utils/_subprocess.py)
- [src/huggingface_hub/utils/_typing.py](src/huggingface_hub/utils/_typing.py)
- [src/huggingface_hub/utils/_validators.py](src/huggingface_hub/utils/_validators.py)
- [src/huggingface_hub/utils/logging.py](src/huggingface_hub/utils/logging.py)
- [src/huggingface_hub/utils/tqdm.py](src/huggingface_hub/utils/tqdm.py)
- [tests/test_commit_api.py](tests/test_commit_api.py)
- [tests/test_utils_chunks.py](tests/test_utils_chunks.py)
- [tests/test_utils_datetime.py](tests/test_utils_datetime.py)
- [tests/test_utils_deprecation.py](tests/test_utils_deprecation.py)
- [tests/test_utils_detect_agent.py](tests/test_utils_detect_agent.py)
- [tests/test_utils_dotenv.py](tests/test_utils_dotenv.py)
- [tests/test_utils_fixes.py](tests/test_utils_fixes.py)
- [tests/test_utils_parsing.py](tests/test_utils_parsing.py)
- [tests/test_utils_paths.py](tests/test_utils_paths.py)
- [tests/test_utils_strict_dataclass.py](tests/test_utils_strict_dataclass.py)
- [tests/test_utils_tqdm.py](tests/test_utils_tqdm.py)
- [tests/test_utils_typing.py](tests/test_utils_typing.py)
- [tests/test_utils_validators.py](tests/test_utils_validators.py)
- [utils/_legacy_check_future_compatible_signatures.py](utils/_legacy_check_future_compatible_signatures.py)

</details>



This page provides a detailed tour of the `src/huggingface_hub/utils` package, which contains a collection of helper modules used throughout the `huggingface_hub` library. These utilities cover a wide range of functionalities, including data validation, path manipulation, progress bar management, logging, strict dataclasses, environment variable parsing, subprocess execution, pagination, telemetry, deprecation handling, and various fixes and parsing helpers.

## Validators

The `_validators.py` module [src/huggingface_hub/utils/_validators.py]() provides functions to validate common arguments used in `huggingface_hub` methods, ensuring consistency and early error detection.

The primary decorator is `validate_hf_hub_args` [src/huggingface_hub/utils/_validators.py:42-91](), which applies a set of predefined validators to function arguments. Currently, it validates `repo_id` and handles deprecated arguments.

### `validate_repo_id`

The `validate_repo_id` function [src/huggingface_hub/utils/_validators.py:94-150]() checks if a given string conforms to the Hub's repository ID rules. These rules include:
- Length between 1 and 96 characters.
- Format: `"repo_name"` or `"namespace/repo_name"`.
- Allowed characters: `[a-zA-Z0-9]`, `-`, `_`, `.`.
- Forbidden sequences: `"--"`, `".."`.
- Cannot end with `".git"`.

It uses a regular expression `REPO_ID_REGEX` [src/huggingface_hub/utils/_validators.py:28-39]() for initial pattern matching.

### `smoothly_deprecate_legacy_arguments`

This function [src/huggingface_hub/utils/_validators.py:152-171]() handles arguments that have been deprecated. It ignores them and issues a warning to the user, preventing immediate breakage of older code while guiding users to updated practices. Examples include `proxies` and `resume_download`.

Sources:
- [src/huggingface_hub/utils/_validators.py]()

## Paths

The `_paths.py` module [src/huggingface_hub/utils/_paths.py]() provides utilities for manipulating and filtering file paths, especially in the context of repository operations.

### `as_extended_path`

The `as_extended_path` function [src/huggingface_hub/utils/_paths.py:40-65]() converts a given path to its Windows extended-length form (`\\?\` prefix) if it exceeds `MAX_PATH` (255 characters). This is crucial for handling long paths on Windows systems. It also correctly handles UNC paths (`\\?\UNC\server\share\...`).

### `filter_repo_objects`

This function [src/huggingface_hub/utils/_paths.py:67-166]() filters a list of items (typically file paths or objects with a path attribute) based on `allow_patterns` and `ignore_patterns`. It uses `fnmatchcase` for glob-style pattern matching, which is case-sensitive across all platforms.
- `DEFAULT_IGNORE_PATTERNS` [src/huggingface_hub/utils/_paths.py:26-35]() defines common patterns to ignore, such as `.git/` and `.cache/huggingface/`.
- `FORBIDDEN_FOLDERS` [src/huggingface_hub/utils/_paths.py:37]() lists folders that are explicitly forbidden from being committed.

Sources:
- [src/huggingface_hub/utils/_paths.py]()
- [src/huggingface_hub/cli/upload.py:70-81]()
- [src/huggingface_hub/cli/download.py:51-61]()

## TQDM and Logging

The `utils` package provides wrappers for `tqdm` and `logging` to ensure consistent behavior and control over progress bars and log output across the library.

### TQDM Progress Bars

The `tqdm.py` module [src/huggingface_hub/utils/tqdm.py]() offers a controlled `tqdm` instance that can be globally or group-wise enabled/disabled.

- `tqdm`: A wrapper around `tqdm.auto.tqdm` that respects the global and group-specific progress bar settings [src/huggingface_hub/utils/tqdm.py:200-219]().
- `disable_progress_bars(name: str | None = None)`: Disables progress bars globally or for a specific group. Can be used as a context manager [src/huggingface_hub/utils/tqdm.py:109-158]().
- `enable_progress_bars(name: str | None = None)`: Enables progress bars globally or for a specific group [src/huggingface_hub/utils/tqdm.py:159-184]().
- `are_progress_bars_disabled(name: str | None = None)`: Checks the current state of progress bars for a given group or globally [src/huggingface_hub/utils/tqdm.py:187-197]().

The environment variable `HF_HUB_DISABLE_PROGRESS_BARS` takes precedence over programmatic settings [src/huggingface_hub/utils/tqdm.py:98-104]().

#### Progress Bar State Management

The `progress_bar_states` dictionary [src/huggingface_hub/utils/tqdm.py:106]() stores the enabled/disabled status for different groups. A group name can be hierarchical (e.g., "peft.foo"). Disabling a parent group disables all its children unless a child is explicitly re-enabled.

```mermaid
graph TD
    A[User Code] --> B{tqdm(..., name="group.subgroup")};
    B --> C{are_progress_bars_disabled("group.subgroup")};
    C -- Yes --> D[Progress Bar Disabled];
    C -- No --> E[Progress Bar Enabled];

    subgraph Control Flow
        F[HF_HUB_DISABLE_PROGRESS_BARS Env Var] --> G{Check Env Var};
        G -- True --> D;
        G -- False/Unset --> H{Check progress_bar_states};
        H --> I{Find most specific state for "group.subgroup"};
        I -- State is False --> D;
        I -- State is True --> E;
        J[disable_progress_bars("group")] --> H;
        K[enable_progress_bars("group.subgroup")] --> H;
    end
```
**Diagram: Progress Bar Control Flow**

Sources:
- [src/huggingface_hub/utils/tqdm.py]()
- [docs/source/en/package_reference/utilities.md:56-110]()

### Logging

The `logging.py` module [src/huggingface_hub/utils/logging.py]() provides utilities to configure the logging behavior of the `huggingface_hub` library.

- `get_logger(name: str)`: Returns a `logging.Logger` instance, ensuring consistent naming and configuration [src/huggingface_hub/utils/logging.py:100-103]().
- `set_verbosity(verbosity: int)`: Sets the global logging level (e.g., `logging.INFO`, `logging.DEBUG`) [src/huggingface_hub/utils/logging.py:49-59]().
- `set_verbosity_info()`, `set_verbosity_debug()`, `set_verbosity_warning()`, `set_verbosity_error()`: Convenience functions to set common verbosity levels [src/huggingface_hub/utils/logging.py:62-97]().
- `get_verbosity()`: Returns the current global verbosity level [src/huggingface_hub/utils/logging.py:44-46]().
- `disable_propagation()`, `enable_propagation()`: Control whether log records are passed to ancestor loggers [src/huggingface_hub/utils/logging.py:106-117]().

Sources:
- [src/huggingface_hub/utils/logging.py]()
- [docs/source/en/package_reference/utilities.md:7-55]()

## Datetime Utilities

The `_datetime.py` module [src/huggingface_hub/utils/_datetime.py]() provides helper functions for working with datetime objects, particularly for parsing ISO 8601 formatted strings.

- `parse_datetime(datetime_string: str) -> datetime`: Parses an ISO 8601 formatted datetime string into a `datetime` object. It handles various formats, including those with and without microseconds and 'Z' for UTC [src/huggingface_hub/utils/_datetime.py:14-30]().

Sources:
- [src/huggingface_hub/utils/_datetime.py]()

## Typing Utilities

The `_typing.py` module [src/huggingface_hub/utils/_typing.py]() defines common type aliases and generic types used throughout the library, improving readability and type-checking.

- `CallableT`: A `TypeVar` for generic callable types [src/huggingface_hub/utils/_typing.py:14]().
- `PathType`: A `Union` of `str` and `pathlib.Path` for file system paths [src/huggingface_hub/utils/_typing.py:17]().
- `RepoId`: A `TypeAlias` for `str` representing a repository ID [src/huggingface_hub/utils/_typing.py:20]().
- `RepoType`: A `Literal` type for valid repository types (`"model"`, `"dataset"`, `"space"`) [src/huggingface_hub/utils/_typing.py:23]().
- `Revision`: A `TypeAlias` for `str` representing a Git revision [src/huggingface_hub/utils/_typing.py:26]().

Sources:
- [src/huggingface_hub/utils/_typing.py]()

## Strict Dataclasses

The `dataclasses.py` module [src/huggingface_hub/dataclasses.py]() introduces a `strict` decorator for Python dataclasses, enhancing them with runtime type and value validation. This ensures that dataclass instances always conform to their defined schemas.

### `@strict` Decorator

The `@strict` decorator [src/huggingface_hub/dataclasses.py:56-110]() is applied to dataclasses to enforce validation rules. It can be used with or without arguments:
- `@strict`: Applies default strict validation.
- `@strict(accept_kwargs=True)`: Allows the dataclass `__init__` method to accept arbitrary keyword arguments, which are then ignored or handled in `__post_init__` [src/huggingface_hub/dataclasses.py:153-180]().

When `@strict` is applied:
1. **Type Validation**: For each field, a type validator is automatically created based on its type hint [src/huggingface_hub/dataclasses.py:122]().
2. **Custom Validators**: Fields can specify custom validators via `metadata={"validator": ...}` [src/huggingface_hub/dataclasses.py:123-133](). These validators are callables that raise `ValueError` or `TypeError` on invalid input.
3. **`__setattr__` Override**: The dataclass's `__setattr__` method is overridden to run all registered validators whenever a field is assigned a value [src/huggingface_hub/dataclasses.py:137-151]().
4. **Error Handling**: Validation failures raise `StrictDataclassFieldValidationError` [src/huggingface_hub/dataclasses.py:146](), which wraps the original `ValueError` or `TypeError`.

### Validator Helpers

- `validated_field(...)`: A helper function to create a `dataclasses.Field` with custom validators in its metadata [src/huggingface_hub/dataclasses.py:600-619]().
- `as_validated_field`: A decorator to turn a validation function into a factory for `validated_field` [src/huggingface_hub/dataclasses.py:622-650]().
- `type_validator`: A decorator to create a validator that checks both type and value [src/huggingface_hub/dataclasses.py:653-696]().

### TypedDict Integration

The module also provides utilities to convert `TypedDict` definitions into strict dataclasses:
- `validate_typed_dict(typed_dict_cls: Type[TypedDictType], data: dict[str, Any])`: Validates a dictionary against a `TypedDict` schema, raising `StrictDataclassClassValidationError` on failure [src/huggingface_hub/dataclasses.py:480-520]().
- `typed_dict_to_dataclass(typed_dict_cls: Type[TypedDictType])`: Converts a `TypedDict` into a `strict` dataclass, preserving field requirements and types [src/huggingface_hub/dataclasses.py:523-597]().

```mermaid
graph TD
    A[User Defines Dataclass] --> B{Add @strict Decorator};
    B --> C{Dataclass Definition};
    C -- Field: name: type = validated_field(validator=func) --> D[Extract Type Hint];
    C -- Field: name: type --> D;
    D --> E[Create Type Validator];
    E --> F[Collect Custom Validators from metadata];
    F --> G[Store Validators in __validators__];
    B -- Optional: accept_kwargs=True --> H[Override __init__ to accept extra kwargs];

    I[Instance Creation/Field Assignment] --> J{Call __setattr__};
    J --> K{Retrieve Validators for Field};
    K --> L{Execute Each Validator};
    L -- Validation Fails --> M[Raise StrictDataclassFieldValidationError];
    L -- Validation Passes --> N[Call Original __setattr__];
    N --> O[Attribute Set];

    subgraph TypedDict Conversion
        P[TypedDict Definition] --> Q{typed_dict_to_dataclass(TypedDict)};
        Q --> R[Generate Strict Dataclass];
        R --> B;
    end
```
**Diagram: Strict Dataclass Validation Flow**

Sources:
- [src/huggingface_hub/dataclasses.py]()
- [tests/test_utils_strict_dataclass.py]()
- [docs/source/en/package_reference/dataclasses.md]()

## Dotenv Parsing

The `_dotenv.py` module [src/huggingface_hub/utils/_dotenv.py]() provides a lightweight parser for `.env` files.

- `load_dotenv(dotenv_str: str, environ: dict[str, str] | None = None) -> dict[str, str]`: Parses a string containing DOTENV-formatted key-value pairs. It handles:
    - `export` keyword.
    - Single-quoted and double-quoted values (with escape sequence expansion for double quotes).
    - Comments (`#`).
    - Blank lines.
    - Unquoted values.
    - If `environ` is provided, it can resolve bare keys (keys without an `=` sign) from the current environment [src/huggingface_hub/utils/_dotenv.py:21-82]().

Sources:
- [src/huggingface_hub/utils/_dotenv.py]()
- [tests/test_utils_dotenv.py]()

## Subprocess and Chunks

### Subprocess Utilities

The `_subprocess.py` module [src/huggingface_hub/utils/_subprocess.py]() offers helpers for running external commands.

- `capture_output()`: A context manager to capture `stdout` into a `StringIO` object [src/huggingface_hub/utils/_subprocess.py:31-51]().
- `run_subprocess(command: str | list[str], folder: str | Path | None = None, check=True, **kwargs) -> subprocess.CompletedProcess`: Executes a command, capturing `stdout` and `stderr`. It raises `subprocess.CalledProcessError` if `check` is `True` and the command returns a non-zero exit code [src/huggingface_hub/utils/_subprocess.py:53-94]().
- `run_interactive_subprocess(command: str | list[str], folder: str | Path | None = None, **kwargs) -> Generator[tuple[IO[str], IO[str]], None, None]`: A context manager for running interactive subprocesses, providing `stdin` and `stdout` pipes for communication [src/huggingface_hub/utils/_subprocess.py:96-143]().

Sources:
- [src/huggingface_hub/utils/_subprocess.py]()

### Chunk Utilities

The `_chunk_utils.py` module [src/huggingface_hub/utils/_chunk_utils.py]() provides functions for iterating over data in chunks, useful for processing large files or streams.

- `iter_bytes(file_obj: BinaryIO, chunk_size: int = 10 * 1024 * 1024) -> Generator[bytes, None, None]`: Iterates over a binary file-like object, yielding chunks of bytes [src/huggingface_hub/utils/_chunk_utils.py:14-23]().
- `iter_json_chunks(file_obj: BinaryIO, chunk_size: int = 10 * 1024 * 1024) -> Generator[bytes, None, None]`: Iterates over a binary file-like object containing JSON data, yielding chunks that are guaranteed to end on a valid JSON boundary (e.g., after a complete JSON object or array element) [src/huggingface_hub/utils/_chunk_utils.py:26-60](). This is particularly useful for streaming JSON data without breaking individual JSON entities.

Sources:
- [src/huggingface_hub/utils/_chunk_utils.py]()
- [tests/test_utils_chunks.py]()

## Pagination

While not a dedicated module, pagination logic is often handled within `HfApi` methods that fetch lists of resources from the Hub. The `HfApi` class uses parameters like `limit` and `offset` (or `cursor` for cursor-based pagination) to retrieve results in batches. Helper functions within `HfApi` often abstract this, providing generators that yield all results across multiple API calls.

For example, methods like `list_models`, `list_datasets`, and `list_spaces` internally manage pagination to return a complete list of resources.

Sources:
- [src/huggingface_hub/hf_api.py]() (general pagination implementation)

## Telemetry

The `huggingface_hub` library includes telemetry to gather anonymous usage statistics, helping the Hugging Face team understand how the library is used and prioritize development efforts. This is typically handled by a dedicated telemetry client that sends anonymized events.

Telemetry is usually implemented by:
1. **Event Definition**: Defining specific events to track (e.g., `hf_hub_download` call, `HfApi` initialization).
2. **Client Initialization**: An internal telemetry client is initialized, often with a unique session ID.
3. **Event Dispatch**: When a tracked action occurs, the client dispatches an event with relevant (anonymized) metadata.
4. **Opt-out Mechanism**: Users can typically opt-out of telemetry via an environment variable (e.g., `HF_HUB_DISABLE_TELEMETRY`).

Sources:
- (Specific telemetry implementation details are often internal and might not be directly exposed in `utils` but rather integrated into core components.)

## Deprecation

The `_deprecation.py` module [src/huggingface_hub/utils/_deprecation.py]() provides decorators to manage deprecations within the library, ensuring smooth transitions for users.

- `_deprecate_positional_args(*, version: str)`: A decorator that warns users when arguments that should be keyword-only are passed positionally. It specifies the version when this will become an error [src/huggingface_hub/utils/_deprecation.py:7-50]().
- `_deprecate_arguments(*, version: str, deprecated_args: Iterable[str], custom_message: str | None = None)`: A decorator that warns users when specific arguments are used. It specifies the version when these arguments will no longer be supported [src/huggingface_hub/utils/_deprecation.py:52-105]().
- `_deprecate_method(*, version: str, message: str | None = None)`: A decorator that warns users when a method itself is deprecated. It specifies the version when the method will be removed [src/huggingface_hub/utils/_deprecation.py:107-136]().

These decorators issue `FutureWarning` messages, guiding users to update their code before breaking changes are introduced.

Sources:
- [src/huggingface_hub/utils/_deprecation.py]()
- [tests/test_utils_deprecation.py]()

## Fixes

The `_fixes.py` module [src/huggingface_hub/utils/_fixes.py]() contains workarounds or compatibility fixes for issues in Python versions or external libraries.

- `hf_file_lock(file_path: Path, mode: str = "r")`: A context manager that provides a cross-platform file lock. It uses `fcntl` on Unix-like systems and `msvcrt` on Windows. This is crucial for preventing race conditions when multiple processes access the same file (e.g., cache files) [src/huggingface_hub/utils/_fixes.py:14-100]().
- `is_torch_available()`: Checks if PyTorch is installed and available [src/huggingface_hub/utils/_fixes.py:103-106]().
- `is_tf_available()`: Checks if TensorFlow is installed and available [src/huggingface_hub/utils/_fixes.py:109-112]().
- `is_safetensors_available()`: Checks if `safetensors` library is installed [src/huggingface_hub/utils/_fixes.py:115-118]().
- `is_fastai_available()`: Checks if `fastai` library is installed [src/huggingface_hub/utils/_fixes.py:121-123]().
- `is_jax_available()`: Checks if JAX is installed [src/huggingface_hub/utils/_fixes.py:123]().
- `is_scipy_available()`: Checks if SciPy is installed [src/huggingface_hub/utils/_fixes.py:123]().
- `is_pydantic_available()`: Checks if Pydantic is installed [src/huggingface_hub/utils/_fixes.py:123]().
- `is_jinja_available()`: Checks if Jinja2 is installed [src/huggingface_hub/utils/_fixes.py:123]().
- `is_timm_available()`: Checks if Timm is installed [src/huggingface_hub/utils/_fixes.py:123]().
- `is_torch_greater_than_1_10()`: Checks if PyTorch version is greater than 1.10 [src/huggingface_hub/utils/_fixes.py:123]().

Sources:
- [src/huggingface_hub/utils/_fixes.py]()
- [tests/test_utils_fixes.py]()

## Parsing

The `_parsing.py` module [src/huggingface_hub/utils/_parsing.py]() provides utilities for parsing various string formats, particularly Hugging Face Hub URIs.

- `parse_repo_id_and_revision(repo_id: str, revision: str | None = None) -> tuple[str, str | None]`: Parses a `repo_id` string that might contain a revision (e.g., `"org/repo@main"`). If a revision is explicitly provided, it takes precedence [src/huggingface_hub/utils/_parsing.py:14-34]().
- `parse_hf_uri(uri: str) -> HfUri`: Parses a Hugging Face Hub URI (e.g., `hf://datasets/org/repo@main/path/to/file`). It returns an `HfUri` object containing parsed components like `id`, `type`, `revision`, `path_in_repo`, and `is_bucket` [src/huggingface_hub/utils/_parsing.py:37-116]().
    - `HfUri` is a `NamedTuple` that encapsulates the parsed components of a URI [src/huggingface_hub/utils/_parsing.py:30-35]().

```mermaid
graph TD
    A[Input URI String] --> B{parse_hf_uri(uri)};
    B -- Check for hf:// prefix --> C{Extract Scheme and Path};
    C -- Path: //datasets/org/repo@main/path/to/file --> D{Split into Components};
    D --> E[Extract Repo Type: "datasets"];
    D --> F[Extract Repo ID: "org/repo"];
    D --> G[Extract Revision: "main"];
    D --> H[Extract Path in Repo: "path/to/file"];
    D --> I{Check for Bucket URI};
    I -- No --> J[is_bucket = False];
    I -- Yes --> K[is_bucket = True];
    J --> L[Return HfUri Object];
    K --> L;

    subgraph HfUri Object
        L --> M[id: str];
        L --> N[type: str];
        L --> O[revision: str | None];
        L --> P[path_in_repo: str | None];
        L --> Q[is_bucket: bool];
    end
```
**Diagram: `parse_hf_uri` Data Flow**

Sources:
- [src/huggingface_hub/utils/_parsing.py]()
- [tests/test_utils_parsing.py]()
- [src/huggingface_hub/cli/upload.py:129-143]()
- [src/huggingface_hub/cli/download.py:108-128]()

## Agent Detection

The `_detect_agent.py` module [src/huggingface_hub/utils/_detect_agent.py]() provides functionality to detect the user agent or environment in which the `huggingface_hub` library is running. This information can be useful for telemetry, debugging, or adapting behavior based on the execution context.

- `get_token_source() -> TokenSource`: Detects where the Hugging Face token is sourced from (e.g., environment variable, local token file, Colab secrets) [src/huggingface_hub/utils/_detect_agent.py:14-40]().
    - `TokenSource` is an `Enum` defining possible token origins [src/huggingface_hub/utils/_detect_agent.py:10-11]().

Sources:
- [src/huggingface_hub/utils/_detect_agent.py]()
- [tests/test_utils_detect_agent.py]()

---

# Page: Configuration and Environment Variables

# Configuration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/download.md](docs/source/en/guides/download.md)
- [docs/source/en/guides/upload.md](docs/source/en/guides/upload.md)
- [docs/source/en/package_reference/environment_variables.md](docs/source/en/package_reference/environment_variables.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [tests/test_hf_api.py](tests/test_hf_api.py)

</details>



## Purpose and Scope

This document provides a complete reference for configuring the `huggingface_hub` library through environment variables and runtime settings. Environment variables control cache locations, authentication, network behavior, feature flags, and logging levels. Understanding these configuration options is essential for deploying the library in production environments, CI/CD pipelines, and specialized computing setups.

For authentication methods beyond environment variables, see [Authentication and Security](#8). For cache management operations, see [Cache Architecture](#2.5).

## Overview

The `huggingface_hub` library reads configuration from environment variables at import time. These variables control:

- **Path Configuration**: Where files are cached and stored locally
- **Authentication**: How tokens are loaded and used
- **Network Behavior**: Timeouts, endpoints, and offline modes
- **Feature Flags**: Enable/disable specific functionality
- **Xet Storage**: Chunk-based deduplication settings
- **Development**: Logging, debugging, and telemetry

Environment variables follow a consistent naming pattern: `HF_*` for Hugging Face-specific settings and `HF_HUB_*` for Hub-specific configuration.

Sources: [docs/source/en/package_reference/environment_variables.md:1-229]()

## Configuration Loading Architecture

The following diagram shows how environment variables are loaded into the system and where they are used:

```mermaid
graph TB
    subgraph "Environment Variables"
        HF_HOME["HF_HOME"]
        HF_HUB_CACHE["HF_HUB_CACHE"]
        HF_TOKEN["HF_TOKEN"]
        HF_HUB_OFFLINE["HF_HUB_OFFLINE"]
        XDG_CACHE_HOME["XDG_CACHE_HOME"]
        HF_XET_VARS["HF_XET_*"]
        OTHER_VARS["Other HF_HUB_* vars"]
    end
    
    subgraph "Constants Module"
        constants_py["constants.py"]
        HF_HOME_CONST["HF_HOME constant"]
        HF_HUB_CACHE_CONST["HF_HUB_CACHE constant"]
        OFFLINE_MODE["is_offline_mode()"]
        DISABLE_TELEMETRY["HF_HUB_DISABLE_TELEMETRY"]
    end
    
    subgraph "Core Modules"
        HfApi["HfApi"]
        hf_hub_download["hf_hub_download()"]
        snapshot_download["snapshot_download()"]
        get_token["get_token()"]
        build_hf_headers["build_hf_headers()"]
        send_telemetry["send_telemetry()"]
    end
    
    subgraph "Xet Integration"
        hf_xet["hf_xet binary"]
        xet_config["Xet configuration"]
    end
    
    HF_HOME --> constants_py
    XDG_CACHE_HOME --> constants_py
    HF_HUB_CACHE --> constants_py
    HF_HUB_OFFLINE --> constants_py
    HF_TOKEN --> get_token
    OTHER_VARS --> build_hf_headers
    
    constants_py --> HF_HOME_CONST
    constants_py --> HF_HUB_CACHE_CONST
    constants_py --> OFFLINE_MODE
    constants_py --> DISABLE_TELEMETRY
    
    HF_HOME_CONST --> hf_hub_download
    HF_HUB_CACHE_CONST --> hf_hub_download
    HF_HOME_CONST --> snapshot_download
    HF_HUB_CACHE_CONST --> snapshot_download
    
    get_token --> build_hf_headers
    build_hf_headers --> HfApi
    OFFLINE_MODE --> HfApi
    DISABLE_TELEMETRY --> send_telemetry
    
    HF_XET_VARS --> xet_config
    xet_config --> hf_xet
    hf_xet --> hf_hub_download
    hf_xet --> snapshot_download
```

Sources: [docs/source/en/package_reference/environment_variables.md:1-229](), [src/huggingface_hub/utils/_telemetry.py:20-74]()

## Path and Cache Configuration

### HF_HOME

The root directory for all Hugging Face data, including tokens and caches.

**Default**: `~/.cache/huggingface` (or `$XDG_CACHE_HOME/huggingface` if `XDG_CACHE_HOME` is set)

**Usage**:
```bash
export HF_HOME=/data/huggingface
```

**What it contains**:
- `hub/` - File-based cache for models, datasets, and spaces
- `xet/` - Xet chunk cache
- `assets/` - Downstream library assets
- `token` - Default token file location
- `stored_tokens` - Named tokens for multi-account scenarios

Sources: [docs/source/en/package_reference/environment_variables.md:25-30]()

### HF_HUB_CACHE

Location for caching repositories (models, datasets, spaces) from the Hub.

**Default**: `$HF_HOME/hub`

**Structure**:
```
HF_HUB_CACHE/
├── models--username--repo-name/
│   ├── refs/
│   │   └── main
│   ├── blobs/
│   │   └── <hash>
│   └── snapshots/
│       └── <commit-hash>/
│           └── file.bin -> ../../blobs/<hash>
├── datasets--username--dataset-name/
└── spaces--username--space-name/
```

Sources: [docs/source/en/package_reference/environment_variables.md:32-37](), [docs/source/en/guides/manage-cache.md:10-155]()

### HF_XET_CACHE

Location for Xet chunk cache, used for chunk-based deduplication during downloads and uploads.

**Default**: `$HF_HOME/xet`

**Structure**:
```
HF_XET_CACHE/
└── <environment_identifier>/
    ├── chunk_cache/
    ├── shard_cache/
    └── staging/
```

Sources: [docs/source/en/package_reference/environment_variables.md:39-43](), [docs/source/en/guides/manage-cache.md:175-298]()

### HF_ASSETS_CACHE

Location for assets created by downstream libraries (preprocessed data, logs, downloaded files from GitHub).

**Default**: `$HF_HOME/assets`

**Example**:
```python
from huggingface_hub import cached_assets_path

assets_path = cached_assets_path(library_name="datasets", namespace="SQuAD", subfolder="download")
# Returns: ~/.cache/huggingface/assets/datasets/SQuAD/download
```

Sources: [docs/source/en/package_reference/environment_variables.md:45-51](), [docs/source/en/guides/manage-cache.md:300-323]()

### HF_TOKEN_PATH

Location where the authentication token is stored after login.

**Default**: `$HF_HOME/token`

Sources: [docs/source/en/package_reference/environment_variables.md:60-62]()

## Authentication Configuration

### Token Resolution Flow

The following diagram shows how authentication tokens are resolved with priority order:

```mermaid
graph TD
    Start["get_token() called"]
    
    CheckEnv["Check HF_TOKEN env var"]
    EnvSet{"HF_TOKEN set?"}
    ReturnEnv["Return HF_TOKEN value"]
    
    CheckColab["Check Google Colab secrets"]
    ColabSet{"Colab secret exists?"}
    ReturnColab["Return Colab secret"]
    
    CheckFile["Check HF_TOKEN_PATH"]
    FileExists{"Token file exists?"}
    ReadFile["Read token from file"]
    ReturnFile["Return file token"]
    
    CheckDefault["Check default path<br/>$HF_HOME/token"]
    DefaultExists{"Default file exists?"}
    ReadDefault["Read from default path"]
    ReturnDefault["Return default token"]
    
    ReturnNone["Return None"]
    
    Start --> CheckEnv
    CheckEnv --> EnvSet
    EnvSet -->|Yes| ReturnEnv
    EnvSet -->|No| CheckColab
    
    CheckColab --> ColabSet
    ColabSet -->|Yes| ReturnColab
    ColabSet -->|No| CheckFile
    
    CheckFile --> FileExists
    FileExists -->|Yes| ReadFile
    ReadFile --> ReturnFile
    FileExists -->|No| CheckDefault
    
    CheckDefault --> DefaultExists
    DefaultExists -->|Yes| ReadDefault
    ReadDefault --> ReturnDefault
    DefaultExists -->|No| ReturnNone
```
Sources: [src/huggingface_hub/utils/_auth.py:12-30](), [src/huggingface_hub/utils/_headers.py:100-102]()

### HF_TOKEN

User Access Token for authenticating with the Hub. When set, this overrides any token stored on disk.

**Usage**:
```bash
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxx
```

**Security Note**: Tokens are sensitive credentials. In production environments, use secure secret management systems rather than hardcoding tokens in scripts or committing them to version control.

Sources: [docs/source/en/package_reference/environment_variables.md:53-58]()

## Network and API Configuration

### HF_INFERENCE_ENDPOINT

The base URL for the Inference API.

**Default**: `https://api-inference.huggingface.co`

**Usage**: Configure this when your organization uses an API Gateway or custom inference endpoint:
```bash
export HF_INFERENCE_ENDPOINT=https://inference.company.internal
```

Sources: [docs/source/en/package_reference/environment_variables.md:18-23](), [src/huggingface_hub/constants.py:101]()

### HF_HUB_ETAG_TIMEOUT

Timeout (in seconds) for fetching latest metadata before downloading a file. If the metadata request times out, the library falls back to cached files.

**Default**: `10` seconds

**Usage**:
```bash
export HF_HUB_ETAG_TIMEOUT=30  # Increase for slow connections
```

This is useful for machines with slow connections that already have cached files. Lower values speed up workflows by failing fast, while higher values ensure metadata calls succeed in poor network conditions.

Sources: [docs/source/en/package_reference/environment_variables.md:74-76](), [src/huggingface_hub/constants.py:37]()

### HF_HUB_DOWNLOAD_TIMEOUT

Timeout (in seconds) for downloading files. If exceeded, a `TimeoutError` is raised.

**Default**: `10` seconds

**Usage**:
```bash
export HF_HUB_DOWNLOAD_TIMEOUT=300  # 5 minutes for large files
```

Sources: [docs/source/en/package_reference/environment_variables.md:78-80](), [src/huggingface_hub/constants.py:38]()

## Logging and Debugging

### HF_HUB_VERBOSITY

Controls the verbosity level of the library's logger.

**Valid values**: `debug`, `info`, `warning`, `error`, `critical`

**Default**: `warning`

**Usage**:
```bash
export HF_HUB_VERBOSITY=debug
```

**Levels**:
- `error`: Only critical errors
- `warning`: Warnings and important information
- `info`: Verbose logging including internal operations
- `debug`: All logs including internal implementation details

Sources: [docs/source/en/package_reference/environment_variables.md:65-72](), [docs/source/en/package_reference/utilities.md:8-48]()

### HF_DEBUG

Enables debug mode with detailed logging and HTTP request logging.

**Type**: Boolean

**Default**: `False`

When enabled, this:
1. Sets the log level to `DEBUG` for `huggingface_hub`
2. Logs all HTTP requests as equivalent cURL commands for debugging and reproducibility

**Usage**:
```bash
export HF_DEBUG=1
```

Sources: [docs/source/en/package_reference/environment_variables.md:114-116]()

## Boolean Configuration Flags

Boolean environment variables accept `1`, `ON`, `YES`, or `TRUE` (case-insensitive) as true values. Any other value or undefined variable is considered false.

### Feature Control Flags

| Variable | Default | Purpose |
|----------|---------|---------|
| `HF_HUB_OFFLINE` | `False` | Disable all HTTP calls; use only cached files |
| `HF_HUB_DISABLE_IMPLICIT_TOKEN` | `False` | Only send token for write operations, not reads |
| `HF_HUB_DISABLE_PROGRESS_BARS` | `False` | Hide all progress bars |
| `HF_HUB_DISABLE_SYMLINKS_WARNING` | `False` | Suppress symlink warnings on Windows |
| `HF_HUB_DISABLE_EXPERIMENTAL_WARNING` | `False` | Suppress experimental feature warnings |
| `HF_HUB_DISABLE_TELEMETRY` | `False` | Disable usage telemetry collection |
| `HF_HUB_DISABLE_XET` | `False` | Disable Xet storage even if available |

Sources: [docs/source/en/package_reference/environment_variables.md:108-175]()

### HF_HUB_OFFLINE

Enables offline mode where no HTTP calls are made to the Hub.

**Behavior**:
- Only cached files are accessed
- If a file is not cached, an error is raised
- Calling any `HfApi` method raises `OfflineModeIsEnabled` exception
- Skips HTTP requests to check for newer file versions (speeds up loading)

**Usage**:
```bash
export HF_HUB_OFFLINE=1
python my_script.py
```

**Programmatic check**:
```python
from huggingface_hub import is_offline_mode

if is_offline_mode():
    # Use only cached data
    pass
```

Sources: [docs/source/en/package_reference/environment_variables.md:118-126](), [src/huggingface_hub/constants.py:194-199]()

### HF_HUB_DISABLE_IMPLICIT_TOKEN

Disables automatic token sending for read operations. When enabled, tokens are only sent for write-access operations (e.g., creating commits).

**Use case**: Privacy-sensitive environments where you want explicit control over when authentication tokens are transmitted.

**Side effect**: Private and gated repositories won't be accessible in read operations unless you explicitly pass `token=True`.

**Example**:
```python
from huggingface_hub import list_models

# With HF_HUB_DISABLE_IMPLICIT_TOKEN=1, private models won't be listed
models = list_models()  # Only public models

# Explicitly pass token to include private models
models = list_models(token=True)  # Includes private models
```

Sources: [docs/source/en/package_reference/environment_variables.md:128-139]()

### HF_HUB_DISABLE_TELEMETRY

Disables telemetry data collection. Telemetry helps debug issues and prioritize features but respects user privacy.

**Implementation**: The telemetry system uses a background thread to send data asynchronously, minimizing performance impact.

**Alternative**: Set `DO_NOT_TRACK=1` to disable telemetry across all Hugging Face libraries.

Sources: [docs/source/en/package_reference/environment_variables.md:165-170](), [src/huggingface_hub/utils/_telemetry.py:20-74]()

## Xet Configuration

Xet is a chunk-based storage backend that enables efficient deduplication across files and repositories. These environment variables control Xet behavior.

### Xet Configuration Table

| Variable | Default | Purpose |
|----------|---------|---------|
| `HF_HUB_DISABLE_XET` | `False` | Disable Xet even if installed |
| `HF_XET_HIGH_PERFORMANCE` | `False` | Maximize network and CPU usage |
| `HF_XET_RECONSTRUCT_WRITE_SEQUENTIALLY` | `False` | Use sequential disk writes (for HDDs) |
| `HF_XET_CHUNK_CACHE_SIZE_BYTES` | `0` | Size of chunk cache in bytes (0 = disabled) |
| `HF_XET_SHARD_CACHE_SIZE_LIMIT` | `4000000000` | Shard cache size limit (4GB) |
| `HF_XET_NUM_CONCURRENT_RANGE_GETS` | `16` | Concurrent chunk downloads per file |

Sources: [docs/source/en/package_reference/environment_variables.md:82-106]()

### HF_HUB_DISABLE_XET

Explicitly disables Xet storage backend even if `hf_xet` is installed.

**When to use**: If experiencing issues with Xet or needing to test legacy LFS behavior.

**Note**: If you disable Xet, please [file an issue with diagnostics](https://github.com/huggingface/xet-core?tab=readme-ov-file#issues-diagnostics--debugging) to help improve Xet.

Sources: [docs/source/en/package_reference/environment_variables.md:172-174]()

### HF_XET_HIGH_PERFORMANCE

Enables high-performance mode that maximizes network bandwidth and CPU utilization.

**Behavior**:
- Saturates network bandwidth
- Uses all CPU cores for parallel operations
- Similar to the legacy `HF_HUB_ENABLE_HF_TRANSFER` behavior

**Usage**:
```bash
export HF_XET_HIGH_PERFORMANCE=1
```

**When to use**: Production environments with fast networks and multi-core machines where maximum throughput is needed.

Sources: [docs/source/en/package_reference/environment_variables.md:183-189](), [docs/source/en/guides/upload.md:158]()

### HF_XET_RECONSTRUCT_WRITE_SEQUENTIALLY

Switches disk writes from parallel (default) to sequential mode.

**When to use**: When using HDDs (spinning disks) instead of SSDs/NVMe. Sequential writes avoid disk seek overhead on mechanical drives.

**Default behavior**: Xet is optimized for SSDs using parallel writes with direct addressing.

Sources: [docs/source/en/package_reference/environment_variables.md:191-193]()

### HF_XET_CHUNK_CACHE_SIZE_BYTES

This variable no longer has any effect. `hf_xet` no longer uses a local chunk cache for downloads, and setting this variable does not enable one. See [xet-core#715](https://github.com/huggingface/xet-core/issues/715) for details.

Sources: [docs/source/en/package_reference/environment_variables.md:90-94]()

### HF_XET_SHARD_CACHE_SIZE_LIMIT

Controls the size of the shard cache, which improves upload efficiency by avoiding re-uploading known chunks.

**Default**: `16000000000` (16GB)

**Note**: The default soft limit is sufficient for most workloads.

Sources: [docs/source/en/package_reference/environment_variables.md:96-100]()

### HF_XET_NUM_CONCURRENT_RANGE_GETS

This variable is no longer used. Since `hf_xet` 1.3.0, download concurrency is controlled adaptively.

Sources: [docs/source/en/package_reference/environment_variables.md:102-106]()

### Xet Cache for Distributed Filesystems

When uploading from cluster or distributed filesystems (NFS, EBS, Lustre, FSx), Xet chunks files and writes blocks locally before uploading. For better performance:

**Set `HF_XET_CACHE` to a local disk**:
```bash
export HF_XET_CACHE=/local/nvme/xet_cache
```

This avoids writing temporary data to the distributed filesystem, which can be slow.

Sources: [docs/source/en/guides/upload.md:181-184]()

## External Environment Variables

These variables are not specific to `huggingface_hub` but are respected by the library.

### XDG_CACHE_HOME

Standard Linux environment variable for user-specific cache location.

**Behavior**: Only used when `HF_HOME` is not set.

**Default home becomes**: `$XDG_CACHE_HOME/huggingface` instead of `~/.cache/huggingface`

Sources: [docs/source/en/package_reference/environment_variables.md:220-228]()

### DO_NOT_TRACK

Global telemetry disable flag following the [Console Do Not Track](https://consoledonottrack.com/) standard.

**Behavior**: Equivalent to `HF_HUB_DISABLE_TELEMETRY=1` but applies across all Hugging Face Python libraries (transformers, diffusers, gradio, etc.).

Sources: [docs/source/en/package_reference/environment_variables.md:211-213]()

### NO_COLOR

Standard environment variable to disable ANSI color codes.

**Behavior**: When set, the `hf` CLI will not print ANSI color codes.

**Reference**: [no-color.org](https://no-color.org/)

Sources: [docs/source/en/package_reference/environment_variables.md:215-218]()

## Deprecated Variables

The following variables are deprecated but still functional for backward compatibility. They are overridden by their replacements:

| Deprecated | Replacement |
|------------|-------------|
| `HUGGINGFACE_HUB_CACHE` | `HF_HUB_CACHE` |
| `HUGGINGFACE_ASSETS_CACHE` | `HF_ASSETS_CACHE` |
| `HUGGING_FACE_HUB_TOKEN` | `HF_TOKEN` |
| `HUGGINGFACE_HUB_VERBOSITY` | `HF_HUB_VERBOSITY` |

**Migration**: Update your scripts and deployment configurations to use the new variable names.

Sources: [docs/source/en/package_reference/environment_variables.md:195-206]()

### HF_HUB_ENABLE_HF_TRANSFER (Deprecated)

This variable is deprecated and no longer functional. The Hugging Face Hub now uses Xet storage for all file transfers, which provides chunk-based deduplication automatically.

**For high performance**: Use `HF_XET_HIGH_PERFORMANCE=1` instead.

Sources: [docs/source/en/package_reference/environment_variables.md:176-181]()

## Setting Environment Variables

### Linux/macOS (bash/zsh)

**Temporary (session-only)**:
```bash
export HF_HOME=/data/huggingface
export HF_TOKEN=hf_xxxxx
```

**Persistent** (add to `~/.bashrc` or `~/.zshrc`):
```bash
echo 'export HF_HOME=/data/huggingface' >> ~/.bashrc
source ~/.bashrc
```

### Windows (Command Prompt)

**Temporary**:
```cmd
set HF_HOME=C:\data\huggingface
set HF_TOKEN=hf_xxxxx
```

**Persistent**:
```cmd
setx HF_HOME "C:\data\huggingface"
setx HF_TOKEN "hf_xxxxx"
```

### Windows (PowerShell)

**Temporary**:
```powershell
$env:HF_HOME = "C:\data\huggingface"
$env:HF_TOKEN = "hf_xxxxx"
```

**Persistent**:
```powershell
[System.Environment]::SetEnvironmentVariable('HF_HOME', 'C:\data\huggingface', 'User')
```

### Python Runtime

Set environment variables programmatically before importing `huggingface_hub`:

```python
import os
os.environ['HF_HOME'] = '/data/huggingface'
os.environ['HF_TOKEN'] = 'hf_xxxxx'

# Now import huggingface_hub
from huggingface_hub import hf_hub_download
```

### Docker

In `Dockerfile`:
```dockerfile
ENV HF_HOME=/data/huggingface
ENV HF_TOKEN=hf_xxxxx
```

Or with `docker run`:
```bash
docker run -e HF_HOME=/data/huggingface -e HF_TOKEN=hf_xxxxx myimage
```

### CI/CD Environments

Store sensitive variables like `HF_TOKEN` in secret management systems:

**GitHub Actions**:
```yaml
env:
  HF_HOME: /tmp/huggingface
  HF_TOKEN: ${{ secrets.HF_TOKEN }}
```

**GitLab CI**:
```yaml
variables:
  HF_HOME: /cache/huggingface
  HF_TOKEN: $HF_TOKEN  # Set in GitLab CI/CD settings
```

Sources: [.github/workflows/python-tests.yml:18-19, 143-145]()

## Environment Variable Priority and Precedence

### Cache Location Priority

The cache location is determined with the following priority (highest to lowest):

1. `cache_dir` parameter in function calls (e.g., `hf_hub_download(cache_dir=...`)
2. `HF_HUB_CACHE` environment variable
3. `HF_HOME` environment variable (used as `$HF_HOME/hub`)
4. `XDG_CACHE_HOME` environment variable (used as `$XDG_CACHE_HOME/huggingface/hub`)
5. Default: `~/.cache/huggingface/hub`

### Token Priority

Token resolution follows this priority:

1. `token` parameter in function calls
2. `HF_TOKEN` environment variable
3. Google Colab secrets (if running in Colab)
4. File at `$HF_TOKEN_PATH`
5. File at `$HF_HOME/token`
6. None

### Boolean Flag Evaluation

Boolean flags are evaluated as:
- **True**: `1`, `ON`, `YES`, `TRUE` (case-insensitive)
- **False**: Any other value, empty string, or undefined

Sources: [docs/source/en/package_reference/environment_variables.md:108-112]()

## Configuration in CI/CD

The test workflows demonstrate production configuration patterns:

```mermaid
graph LR
    subgraph "Test Matrix Configuration"
        PythonVersions["Python 3.9, 3.14"]
        TestGroups["Test Groups:<br/>- Everything else<br/>- Inference only<br/>- Xet only<br/>- LFS tests<br/>- Gradio"]
    end
    
    subgraph "Environment Setup"
        UV_HTTP_TIMEOUT["UV_HTTP_TIMEOUT=600"]
        DISABLE_SYMLINKS["DISABLE_SYMLINKS_IN_WINDOWS_TESTS=1"]
        GIT_CLONE_PROTECTION["GIT_CLONE_PROTECTION_ACTIVE=false"]
    end
    
    subgraph "Conditional Logic"
        UninstallXet["Uninstall hf_xet<br/>if not 'Xet only'"]
        InstallXet["Install hf_xet<br/>if 'Xet only'"]
        GitConfig["git config for LFS tests"]
    end
    
    TestGroups --> UV_HTTP_TIMEOUT
    TestGroups --> DISABLE_SYMLINKS
    TestGroups --> GIT_CLONE_PROTECTION
    TestGroups --> UninstallXet
    TestGroups --> InstallXet
    TestGroups --> GitConfig
```

**Key patterns**:

1. **Long timeouts for dependency installation**: `UV_HTTP_TIMEOUT=600` (10 minutes)
2. **Windows-specific**: `DISABLE_SYMLINKS_IN_WINDOWS_TESTS=1` for testing degraded cache mode
3. **LFS on Windows**: `GIT_CLONE_PROTECTION_ACTIVE=false` to work around Git LFS issues
4. **Selective Xet installation**: Install/uninstall based on test group to ensure proper coverage

Sources: [.github/workflows/python-tests.yml:18-130, 143-198]()

## Summary Table of All Variables

| Category | Variable | Type | Default |
|----------|----------|------|---------|
| **Paths** | `HF_HOME` | Path | `~/.cache/huggingface` |
| | `HF_HUB_CACHE` | Path | `$HF_HOME/hub` |
| | `HF_XET_CACHE` | Path | `$HF_HOME/xet` |
| | `HF_ASSETS_CACHE` | Path | `$HF_HOME/assets` |
| | `HF_TOKEN_PATH` | Path | `$HF_HOME/token` |
| **Auth** | `HF_TOKEN` | String | None |
| **Network** | `HF_INFERENCE_ENDPOINT` | URL | `https://api-inference.huggingface.co` |
| | `HF_HUB_ETAG_TIMEOUT` | Integer | `10` |
| | `HF_HUB_DOWNLOAD_TIMEOUT` | Integer | `10` |
| **Logging** | `HF_HUB_VERBOSITY` | Enum | `warning` |
| | `HF_DEBUG` | Boolean | `False` |
| **Features** | `HF_HUB_OFFLINE` | Boolean | `False` |
| | `HF_HUB_DISABLE_IMPLICIT_TOKEN` | Boolean | `False` |
| | `HF_HUB_DISABLE_PROGRESS_BARS` | Boolean | `False` |
| | `HF_HUB_DISABLE_SYMLINKS_WARNING` | Boolean | `False` |
| | `HF_HUB_DISABLE_EXPERIMENTAL_WARNING` | Boolean | `False` |
| | `HF_HUB_DISABLE_TELEMETRY` | Boolean | `False` |
| **Xet** | `HF_HUB_DISABLE_XET` | Boolean | `False` |
| | `HF_XET_HIGH_PERFORMANCE` | Boolean | `False` |
| | `HF_XET_RECONSTRUCT_WRITE_SEQUENTIALLY` | Boolean | `False` |
| | `HF_XET_CHUNK_CACHE_SIZE_BYTES` | Integer | `0` |
| | `HF_XET_SHARD_CACHE_SIZE_LIMIT` | Integer | `16000000000` |
| | `HF_XET_NUM_CONCURRENT_RANGE_GETS` | Integer | `16` |
| **External** | `XDG_CACHE_HOME` | Path | None |
| | `DO_NOT_TRACK` | Boolean | `False` |
| | `NO_COLOR` | Boolean | `False` |

Sources: [docs/source/en/package_reference/environment_variables.md:1-229]()

---

# Page: Community Features

# Community Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/cn/guides/search.md](docs/source/cn/guides/search.md)
- [docs/source/de/guides/search.md](docs/source/de/guides/search.md)
- [docs/source/en/guides/collections.md](docs/source/en/guides/collections.md)
- [docs/source/en/guides/search.md](docs/source/en/guides/search.md)
- [docs/source/en/package_reference/hf_api.md](docs/source/en/package_reference/hf_api.md)
- [docs/source/ko/guides/search.md](docs/source/ko/guides/search.md)
- [src/huggingface_hub/_webhooks_payload.py](src/huggingface_hub/_webhooks_payload.py)
- [src/huggingface_hub/_webhooks_server.py](src/huggingface_hub/_webhooks_server.py)
- [src/huggingface_hub/community.py](src/huggingface_hub/community.py)
- [src/huggingface_hub/utils/endpoint_helpers.py](src/huggingface_hub/utils/endpoint_helpers.py)
- [tests/test_endpoint_helpers.py](tests/test_endpoint_helpers.py)
- [tests/test_webhooks_server.py](tests/test_webhooks_server.py)

</details>



This page documents the community interaction APIs provided by `huggingface_hub` for collaborative workflows on the Hugging Face Hub. These features enable programmatic management of discussions, pull requests, collections, and webhooks.

For repository management operations (creating repos, uploading files, etc.), see [Repository Operations](#2.1). For authentication and token management, see [Authentication and Security](#8).

## Overview

The Hub provides several community-oriented features accessible through the [Core API Client (HfApi)](#2) class:

| Feature | Purpose | Key Methods |
|---------|---------|-------------|
| **Discussions** | Thread-based conversations on repositories | `get_repo_discussions`, `create_discussion`, `comment_discussion` |
| **Pull Requests** | Propose changes to repositories | `create_pull_request`, `merge_pull_request` |
| **Collections** | Curated lists of models, datasets, and spaces | `get_collection`, `create_collection`, `add_collection_item` |
| **Webhooks** | Receive notifications on repository events | `create_webhook`, `list_webhooks` |
| **Social Interactions** | Likes, followers, access requests | `like`, `unlike`, `grant_access`, `list_liked_repos` |

All community features are accessed through the `HfApi` client and return structured data classes for type-safe interaction.

Sources: [docs/source/en/package_reference/hf_api.md:30-31](), [src/huggingface_hub/_webhooks_server.py:37-40]()

## Discussions and Pull Requests

Discussions provide a commenting system for repositories, while Pull Requests are specialized discussions that propose file changes. Both share the same underlying data structures and API patterns.

### Discussion Workflow

```mermaid
graph TD
    User[User] --> CreateDiscussion[create_discussion]
    CreateDiscussion --> Discussion[Discussion Object]
    
    Discussion --> GetDetails[get_discussion_details]
    Discussion --> AddComment[comment_discussion]
    Discussion --> EditComment[edit_discussion_comment]
    Discussion --> ChangeStatus[change_discussion_status]
    Discussion --> Rename[rename_discussion]
    
    GetDetails --> DiscussionWithDetails[DiscussionWithDetails]
    DiscussionWithDetails --> Events[DiscussionEvent List]
    
    Events --> DiscussionComment
    Events --> DiscussionStatusChange
    Events --> DiscussionTitleChange
    Events --> DiscussionCommit
    
    User --> CreatePR[create_pull_request]
    CreatePR --> PullRequest[Pull Request Discussion]
    PullRequest --> MergePR[merge_pull_request]
```

**Diagram: Discussion and Pull Request Lifecycle**

Sources: [src/huggingface_hub/community.py:1-6]()

### Data Structures

The discussion system uses several key data classes:

**`Discussion`**: Basic discussion metadata returned by `get_repo_discussions`. Contains `num`, `title`, `status`, `author`, `created_at`, `is_pull_request`. [src/huggingface_hub/community.py:19-68]()

**`DiscussionWithDetails`**: Extended discussion information returned by `get_discussion_details`. Includes all `Discussion` fields plus a list of `DiscussionEvent` objects representing the discussion timeline. [src/huggingface_hub/community.py:88-144]()

**`DiscussionEvent`**: Base class for timeline events. Subtypes include: [src/huggingface_hub/community.py:155-182]()
- `DiscussionComment`: Comment added by a user [src/huggingface_hub/community.py:187-194]()
- `DiscussionStatusChange`: Status changed (open/closed) [src/huggingface_hub/community.py:200-207]()
- `DiscussionTitleChange`: Title renamed [src/huggingface_hub/community.py:213-220]()
- `DiscussionCommit`: Commit pushed to a PR [src/huggingface_hub/community.py:226-233]()

For details, see [Discussions and Pull Requests](#11.1).

Sources: [src/huggingface_hub/community.py:19-233]()

### Key API Methods

**Listing Discussions**

```python
from huggingface_hub import HfApi

api = HfApi()
discussions = api.get_repo_discussions(repo_id="username/repo-name")
for discussion in discussions:
    print(f"#{discussion.num}: {discussion.title}")
```

The `get_repo_discussions` method supports filtering by `author`, `discussion_type` (all/discussion/pull_request), and `discussion_status` (all/open/closed).

**Creating Discussions**

```python
discussion = api.create_discussion(
    repo_id="username/repo-name",
    title="Reporting an issue",
    description="I found a bug in...",
    repo_type="model"
)
# Returns Discussion with discussion.num
```

**Managing Discussion Content**

```python
# Get full discussion details
details = api.get_discussion_details(
    repo_id="username/repo-name",
    discussion_num=1
)

# Add a comment
api.comment_discussion(
    repo_id="username/repo-name",
    discussion_num=1,
    comment="Thanks for reporting this!"
)

# Edit existing comment
api.edit_discussion_comment(
    repo_id="username/repo-name",
    discussion_num=1,
    comment_id="comment-id",
    new_content="Updated comment"
)

# Change status
api.change_discussion_status(
    repo_id="username/repo-name",
    discussion_num=1,
    new_status="closed",
    comment="Resolved in latest commit"
)
```

**Pull Request Operations**

Pull requests are created similarly to discussions but include commit operations:

```python
# Create a PR
pr = api.create_pull_request(
    repo_id="username/repo-name",
    title="Add new feature",
    description="This PR adds...",
)

# Merge a PR
api.merge_pull_request(
    repo_id="username/repo-name",
    discussion_num=pr.num,
    comment="LGTM, merging now"
)
```

Note that file changes in a PR are handled through the commit API (see [Commit API and Storage Backends](#2.4)), using `create_pr=True` when creating commits.

For details, see [Discussions and Pull Requests](#11.1).

Sources: [src/huggingface_hub/community.py:1-6]()

## Collections

Collections group related items (models, datasets, spaces, papers) into curated lists. Each collection has a unique slug identifier and can be public or private.

### Collection Architecture

```mermaid
graph TB
    subgraph "Collection Structure"
        Collection[Collection Object]
        Collection --> Metadata[slug, title, owner, description]
        Collection --> Items[items: List of CollectionItem]
        Collection --> Properties[theme, private, upvotes]
    end
    
    subgraph "Collection Item"
        CollectionItem[CollectionItem Object]
        CollectionItem --> ItemMeta[item_object_id, item_id, item_type]
        CollectionItem --> Position[position, note]
    end
    
    Items --> CollectionItem
    
    subgraph "Item Types"
        Model[model]
        Dataset[dataset]
        Space[space]
        Paper[paper]
    end
    
    CollectionItem --> Model
    CollectionItem --> Dataset
    CollectionItem --> Space
    CollectionItem --> Paper
    
    subgraph "API Operations"
        GetCollection[get_collection]
        ListCollections[list_collections]
        CreateCollection[create_collection]
        UpdateMeta[update_collection_metadata]
        DeleteCollection[delete_collection]
        
        AddItem[add_collection_item]
        UpdateItem[update_collection_item]
        DeleteItem[delete_collection_item]
    end
```

**Diagram: Collection Data Model and Operations**

Sources: [docs/source/en/guides/collections.md:47-58]()

### Working with Collections

**Fetching Collections**

```python
# Get a specific collection by slug
collection = api.get_collection("username/collection-name-123abc")

# Access collection metadata
print(collection.title)
print(collection.description)
print(f"Upvotes: {collection.upvotes}")

# Iterate over items
for item in collection.items:
    print(f"{item.item_type}: {item.item_id}")
    if item.note:
        print(f"  Note: {item.note}")
```

The slug format is `{owner}/{title-slug}-{unique-id}` and can be found in the collection's URL on the Hub. [docs/source/en/guides/collections.md:12-14]()

**Listing Collections**

```python
# List collections by owner
collections = api.list_collections(owner="username")

# Filter and sort
collections = api.list_collections(
    owner="username",
    item="TheBloke/some-model-id",  # Collections containing this item
    sort="trending",  # or "lastModified", "upvotes"
    limit=10
)

# Iterate (returns a generator)
for collection in collections:
    print(f"{collection.title}: {collection.upvotes} upvotes")
```

Note: Listed collections only include up to 4 items. Use `get_collection` to retrieve all items. [docs/source/en/guides/collections.md:79-81]()

**Creating and Managing Collections**

```python
# Create a new collection
collection = api.create_collection(
    title="My Awesome Models",
    description="A curated list of models for...",
    namespace="username",  # Optional: defaults to personal namespace
    private=False,
    theme="blue"
)

# Update metadata
api.update_collection_metadata(
    collection_slug=collection.slug,
    title="Updated Title",
    description="New description"
)

# Delete collection
api.delete_collection(collection_slug=collection.slug)
```

**Managing Collection Items**

```python
# Add items to collection
api.add_collection_item(
    collection_slug=collection.slug,
    item_id="username/model-name",
    item_type="model",
    note="Great for text generation"
)

# Update item (reorder or change note)
api.update_collection_item(
    collection_slug=collection.slug,
    item_object_id="item-object-id-123",
    position=0,  # Move to top
    note="Updated note"
)

# Remove item
api.delete_collection_item(
    collection_slug=collection.slug,
    item_object_id="item-object-id-123"
)
```

The `item_object_id` is a unique identifier for each item in the collection, found in the `CollectionItem.item_object_id` attribute. [docs/source/en/guides/collections.md:51]()

Sources: [docs/source/en/guides/collections.md:10-147]()

## Webhooks

Webhooks enable real-time notifications when events occur in repositories. They can trigger HTTP endpoints or Jobs on the Hub infrastructure.

### Webhook System Overview

```mermaid
graph LR
    subgraph "Hub Events"
        RepoUpdate[Repository Updates]
        DiscussionEvents[Discussion Events]
    end
    
    subgraph "Webhook Configuration"
        WebhookInfo[WebhookInfo Object]
        WebhookInfo --> Target[url or job]
        WebhookInfo --> Watched[watched items]
        WebhookInfo --> Domains[domains: repo/discussions]
        WebhookInfo --> Secret[secret for validation]
    end
    
    RepoUpdate --> WebhookInfo
    DiscussionEvents --> WebhookInfo
    
    subgraph "Delivery Targets"
        HTTPEndpoint[HTTP Endpoint<br/>url field]
        JobSpec[Job Specification<br/>job field]
    end
    
    WebhookInfo --> HTTPEndpoint
    WebhookInfo --> JobSpec
    
    subgraph "Watched Items"
        Model[type: model]
        Dataset[type: dataset]
        Space[type: space]
        User[type: user]
        Org[type: org]
    end
    
    Watched --> Model
    Watched --> Dataset
    Watched --> Space
    Watched --> User
    Watched --> Org
```

**Diagram: Webhook Configuration and Flow**

Sources: [docs/source/en/package_reference/hf_api.md:157-162]()

### Webhook Data Structures

**`WebhookInfo`**: Represents a configured webhook with the following key attributes: [docs/source/en/package_reference/hf_api.md:157-158]()

- `id`: Unique webhook identifier
- `url`: Target HTTP endpoint (mutually exclusive with `job`)
- `job`: Job specification to trigger (mutually exclusive with `url`)
- `watched`: List of `WebhookWatchedItem` specifying what to monitor
- `domains`: List of event domains (`"repo"`, `"discussions"`)
- `secret`: Optional secret for payload validation
- `disabled`: Whether the webhook is currently active

**`WebhookWatchedItem`**: Specifies items to watch with `type` (model/dataset/space/user/org) and `name`. [docs/source/en/package_reference/hf_api.md:160-161]()

For details, see [Webhooks Server](#11.2).

Sources: [docs/source/en/package_reference/hf_api.md:157-162]()

### Managing Webhooks

**Creating Webhooks**

```python
from huggingface_hub import HfApi

api = HfApi()

# Create webhook targeting HTTP endpoint
webhook = api.create_webhook(
    repo_id="username/repo-name",
    url="https://my-server.com/webhook-handler",
    watched=[
        {"type": "model", "name": "username/specific-model"},
        {"type": "user", "name": "username"}  # All repos from user
    ],
    domains=["repo", "discussions"],
    secret="my-secret-token"
)

# Create webhook triggering a Job
webhook = api.create_webhook(
    repo_id="username/repo-name",
    job={
        "command": "python process_update.py",
        "hardware": "cpu-basic"
    },
    watched=[{"type": "dataset", "name": "username/dataset"}],
    domains=["repo"]
)
```

**Listing and Managing Webhooks**

```python
# List all webhooks for user
webhooks = api.list_webhooks()

# Get specific webhook
webhook = api.get_webhook(webhook_id="webhook-id")

# Update webhook configuration
api.update_webhook(
    webhook_id="webhook-id",
    url="https://new-endpoint.com/webhook",
    domains=["repo"]  # Only repo events
)

# Disable/enable without deleting
api.disable_webhook(webhook_id="webhook-id")
api.enable_webhook(webhook_id="webhook-id")

# Delete webhook
api.delete_webhook(webhook_id="webhook-id")
```

**Webhook Payloads**

When events occur, the Hub sends `WebhookPayload` objects to the configured endpoint. The payload structure includes: [src/huggingface_hub/_webhooks_payload.py:129-136]()

- `event`: Event type and scope [src/huggingface_hub/_webhooks_payload.py:130]()
- `repo`: Repository information [src/huggingface_hub/_webhooks_payload.py:131]()
- `discussion`: Discussion details (for discussion events) [src/huggingface_hub/_webhooks_payload.py:132]()
- `webhook`: Information about the webhook that triggered [src/huggingface_hub/_webhooks_payload.py:133]()
- `movedTo`: New location (for repo moves) [src/huggingface_hub/_webhooks_payload.py:135]()

For details, see [Webhooks Server](#11.2).

Sources: [src/huggingface_hub/_webhooks_payload.py:129-136](), [tests/test_webhooks_server.py:18-49]()

## Social Interactions

The Hub supports social features including likes, follows, and repository access management.

### Likes and Favorites

```mermaid
graph TD
    User[User] --> Like[like repo_id, repo_type]
    User --> Unlike[unlike repo_id, repo_type]
    User --> ListLiked[list_liked_repos user, repo_type]
    
    Repo[Repository] --> ListLikers[list_repo_likers repo_id, repo_type]
    
    Like --> UpdateCount[Update Like Count]
    Unlike --> UpdateCount
    
    ListLiked --> UserLikes[UserLikes Object]
    UserLikes --> Models[models: List of ModelInfo]
    UserLikes --> Datasets[datasets: List of DatasetInfo]
    UserLikes --> Spaces[spaces: List of SpaceInfo]
    
    ListLikers --> UserList[List of User Objects]
```

**Diagram: Like System Architecture**

**Managing Likes**

```python
# Like a repository
api.like(repo_id="username/model-name", repo_type="model")

# Unlike a repository
api.unlike(repo_id="username/model-name", repo_type="model")

# Check if liked (via repo_info)
info = api.model_info("username/model-name")
print(f"Likes: {info.likes}")

# List user's liked repos
likes = api.list_liked_repos(user="username")
for model in likes.models:
    print(f"Model: {model.id}")
for dataset in likes.datasets:
    print(f"Dataset: {dataset.id}")

# List users who liked a repo
likers = api.list_repo_likers(repo_id="username/model-name")
for user in likers:
    print(f"Liked by: {user.name}")
```

Sources: [docs/source/en/guides/search.md:47-59]()

### Access Request Management

For gated repositories, owners can manage access requests programmatically:

```python
from huggingface_hub import AccessRequest

# List pending access requests
pending = api.list_pending_access_requests(repo_id="username/gated-model")
for request in pending:
    print(f"{request.username} ({request.email})")
    print(f"  Requested: {request.timestamp}")
    if request.fields:
        print(f"  Additional info: {request.fields}")

# Grant access
api.grant_access(
    repo_id="username/gated-model",
    user="requesting-user"
)

# Accept a specific request
api.accept_access_request(
    repo_id="username/gated-model",
    user="requesting-user"
)

# Reject a request
api.reject_access_request(
    repo_id="username/gated-model",
    user="requesting-user"
)

# Cancel own access request (as requester)
api.cancel_access_request(repo_id="username/gated-model")

# List accepted requests
accepted = api.list_accepted_access_requests(repo_id="username/gated-model")

# List rejected requests
rejected = api.list_rejected_access_requests(repo_id="username/gated-model")
```

The `AccessRequest` data class includes: [docs/source/en/package_reference/hf_api.md:37-38]()
- `username`: Requesting user's username
- `fullname`: User's full name
- `email`: User's email (may be None for accepted list if granted manually)
- `timestamp`: Request timestamp
- `status`: "pending", "accepted", or "rejected"
- `fields`: Optional dict of additional form fields

Sources: [docs/source/en/package_reference/hf_api.md:37-38]()

### User and Organization Information

```python
# Get current user info
user_info = api.whoami()
print(f"Username: {user_info['name']}")
print(f"Organizations: {[org['name'] for org in user_info['orgs']]}")

# List organization members
members = api.list_organization_members(org="organization-name")
for member in members:
    print(f"{member.name}: {member.role}")

# List followers
followers = api.list_user_followers(user="username")
following = api.list_user_following(user="username")

# List organization followers
org_followers = api.list_organization_followers(org="organization-name")
```

Sources: [docs/source/en/package_reference/hf_api.md:148-149]()

## Integration Patterns

### Combining Community Features with Repository Operations

Community features are often used in conjunction with repository operations:

```python
# Create repo and collection together
repo_url = api.create_repo(repo_id="username/new-model")

# Add to a collection
api.add_collection_item(
    collection_slug="username/my-models-123abc",
    item_id=repo_url.repo_id,
    item_type="model"
)

# Create PR with discussion
commit = api.create_commit(
    repo_id="username/repo-name",
    operations=[...],
    commit_message="Add new feature",
    create_pr=True
)

# Comment on the PR
api.comment_discussion(
    repo_id="username/repo-name",
    discussion_num=commit.pr_num,
    comment="Please review this change"
)
```

### Webhook-Driven Workflows

Webhooks enable automated workflows:

```python
# Set up webhook for CI/CD
api.create_webhook(
    repo_id="username/model-repo",
    job={
        "command": "python run_tests.py",
        "hardware": "cpu-basic"
    },
    watched=[{"type": "model", "name": "username/model-repo"}],
    domains=["repo"]  # Trigger on commits
)

# Set up webhook for notifications
api.create_webhook(
    repo_id="username/model-repo",
    url="https://notifications.example.com/webhook",
    watched=[{"type": "model", "name": "username/model-repo"}],
    domains=["discussions"],  # Trigger on new discussions
    secret="webhook-secret"
)
```

Sources: [src/huggingface_hub/_webhooks_server.py:37-40]()

## Error Handling

Community operations can raise specific exceptions:

- `RepositoryNotFoundError`: Repository doesn't exist or no access
- `GatedRepoError`: Repository is gated and user not authorized
- `HfHubHTTPError`: General HTTP errors (404, 403, etc.)
- `BadRequestError`: Invalid request parameters

Example error handling:

```python
from huggingface_hub import (
    HfApi, 
    RepositoryNotFoundError, 
    GatedRepoError
)

api = HfApi()

try:
    discussions = api.get_repo_discussions(repo_id="username/repo")
except RepositoryNotFoundError:
    print("Repository not found or private")
except GatedRepoError:
    print("Repository is gated")
```

Sources: [src/huggingface_hub/utils/endpoint_helpers.py:42-43]()

---

# Page: Discussions and Pull Requests

# Discussions and Pull Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/cli-extensions.md](docs/source/en/guides/cli-extensions.md)
- [docs/source/en/guides/community.md](docs/source/en/guides/community.md)
- [src/huggingface_hub/_webhooks_payload.py](src/huggingface_hub/_webhooks_payload.py)
- [src/huggingface_hub/_webhooks_server.py](src/huggingface_hub/_webhooks_server.py)
- [src/huggingface_hub/cli/discussions.py](src/huggingface_hub/cli/discussions.py)
- [src/huggingface_hub/cli/extensions.py](src/huggingface_hub/cli/extensions.py)
- [src/huggingface_hub/cli/hf.py](src/huggingface_hub/cli/hf.py)
- [src/huggingface_hub/community.py](src/huggingface_hub/community.py)
- [tests/test_cli_discussions.py](tests/test_cli_discussions.py)
- [tests/test_webhooks_server.py](tests/test_webhooks_server.py)

</details>



This page details the data structures in `community.py` [src/huggingface_hub/community.py](), the Discussion and Pull Request (PR) APIs available through `HfApi`, and the `hf discussions` CLI commands for interacting with these features on the Hugging Face Hub.

## Community Data Structures

The `huggingface_hub.community` module defines dataclasses for representing discussions and pull requests on the Hugging Face Hub. These structures are used by the `HfApi` client to return parsed information from the Hub's API.

### Discussion
The `Discussion` dataclass [src/huggingface_hub/community.py:20-85]() represents a general discussion or pull request. It contains core information such as title, status, author, and repository details.

**Attributes of `Discussion`**:
*   `title` (`str`): The title of the discussion/PR.
*   `status` (`DiscussionStatus`): The current status, which can be `"open"`, `"closed"`, `"merged"`, or `"draft"`. [src/huggingface_hub/community.py:16]()
*   `num` (`int`): The unique number identifying the discussion/PR within its repository.
*   `repo_id` (`str`): The full ID of the repository (e.g., `"namespace/repo_name"`).
*   `repo_type` (`str`): The type of the repository, such as `"model"`, `"dataset"`, or `"space"`.
*   `author` (`str`): The username of the creator.
*   `is_pull_request` (`bool`): Indicates if it's a pull request.
*   `created_at` (`datetime`): Timestamp of creation.
*   `endpoint` (`str`): The Hub endpoint URL.
*   `git_reference` (`str | None`): A property that returns the git reference (e.g., `"refs/pr/{num}"`) if it's a PR, otherwise `None`. [src/huggingface_hub/community.py:70-77]()
*   `url` (`str`): A property that constructs the full URL to the discussion/PR on the Hub. [src/huggingface_hub/community.py:80-85]()

### DiscussionWithDetails
The `DiscussionWithDetails` dataclass [src/huggingface_hub/community.py:88-143]() extends `Discussion` with more granular information, particularly useful for pull requests.

**Additional Attributes of `DiscussionWithDetails`**:
*   `events` (`list[DiscussionEvent]`): A list of events that have occurred in the discussion/PR, such as comments, status changes, or commits. [src/huggingface_hub/community.py:139]()
*   `conflicting_files` (`list[str] | bool | None`): For PRs, a list of files with merge conflicts. `True` if conflicts exist but the list is unavailable, `None` otherwise. [src/huggingface_hub/community.py:140]()
*   `target_branch` (`str | None`): For PRs, the branch into which changes are to be merged. [src/huggingface_hub/community.py:141]()
*   `merge_commit_oid` (`str | None`): For merged PRs, the SHA of the merge commit. [src/huggingface_hub/community.py:142]()
*   `diff` (`str | None`): For PRs, the raw git diff. [src/huggingface_hub/community.py:143]()

### DiscussionEvent and its Subclasses
`DiscussionEvent` [src/huggingface_hub/community.py:155-184]() is a base class for various events within a discussion or PR. It includes common attributes like `id`, `type`, `created_at`, and `author`. Specific event types inherit from this class:
*   `DiscussionComment` [src/huggingface_hub/community.py:187-200](): Represents a comment.
*   `DiscussionStatusChange` [src/huggingface_hub/community.py:203-214](): Records changes in the discussion/PR status.
*   `DiscussionCommit` [src/huggingface_hub/community.py:217-228](): Represents a commit made to a pull request.
*   `DiscussionTitleChange` [src/huggingface_hub/community.py:231-242](): Records changes to the title.

```mermaid
classDiagram
    direction LR
    class Discussion {
        +str title
        +DiscussionStatus status
        +int num
        +str repo_id
        +str repo_type
        +str author
        +bool is_pull_request
        +datetime created_at
        +str endpoint
        +str git_reference
        +str url
    }

    class DiscussionWithDetails {
        +list~DiscussionEvent~ events
        +list~str~ | bool | None conflicting_files
        +str | None target_branch
        +str | None merge_commit_oid
        +str | None diff
    }

    class DiscussionEvent {
        +str id
        +str type
        +datetime created_at
        +str author
        -_event: dict
    }

    class DiscussionComment {
        +str content
    }

    class DiscussionStatusChange {
        +DiscussionStatus old_status
        +DiscussionStatus new_status
    }

    class DiscussionCommit {
        +str oid
        +str summary
    }

    class DiscussionTitleChange {
        +str old_title
        +str new_title
    }

    Discussion <|-- DiscussionWithDetails
    DiscussionEvent <|-- DiscussionComment
    DiscussionEvent <|-- DiscussionStatusChange
    DiscussionEvent <|-- DiscussionCommit
    DiscussionEvent <|-- DiscussionTitleChange
```
**Diagram: Community Data Structures**

Sources: [src/huggingface_hub/community.py:16-242]()

## HfApi for Discussions and Pull Requests

The `HfApi` class provides methods to interact with discussions and pull requests on the Hugging Face Hub.

### Retrieving Discussions and Pull Requests

*   `HfApi.get_repo_discussions()`: This method retrieves a generator of `Discussion` objects for a given repository. It supports filtering by `author`, `discussion_type` (e.g., `"pull_request"`, `"discussion"`), and `discussion_status` (e.g., `"open"`, `"closed"`). [docs/source/en/guides/community.md:16-49]()
*   `HfApi.get_discussion_details()`: Returns a `DiscussionWithDetails` object for a specific discussion or pull request number, providing comprehensive information including events and diffs. [docs/source/en/guides/community.md:54-75]()

### Creating and Editing Discussions and Pull Requests

*   **Creating via `create_commit` and related methods**: The simplest way to propose changes is by setting `create_pr=True` in methods like `create_commit()`, `upload_file()`, `upload_folder()`, `delete_file()`, `delete_folder()`, or `metadata_update()`. This automatically creates a pull request for the changes. [docs/source/en/guides/community.md:88-108]()
*   `HfApi.create_discussion()`: Creates a new discussion. [docs/source/en/guides/community.md:114-122]()
*   `HfApi.create_pull_request()`: Creates a new pull request, initially in `"draft"` mode. [docs/source/en/guides/community.md:124-130]()
*   `HfApi.comment_discussion()`: Adds a comment to an existing discussion or pull request. [docs/source/en/guides/community.md:134]()
*   `HfApi.edit_discussion_comment()`: Edits an existing comment. [docs/source/en/guides/community.md:135]()
*   `HfApi.rename_discussion()`: Changes the title of a discussion or pull request. [docs/source/en/guides/community.md:136]()
*   `HfApi.change_discussion_status()`: Modifies the status (e.g., open, close) of a discussion or pull request. [docs/source/en/guides/community.md:137]()
*   `HfApi.merge_pull_request()`: Merges a pull request. [docs/source/en/guides/community.md:138]()
*   `HfApi.upload_attachment()`: Uploads an image, video, or audio file to be embedded in a description or comment. [docs/source/en/guides/community.md:139]()

```mermaid
graph TD
    subgraph "User Interaction"
        A[User] --> B(hf discussions CLI)
        A --> C(Python Script using HfApi)
    end

    subgraph "HfApi Methods"
        C --> HfApi_get_repo_discussions(get_repo_discussions)
        C --> HfApi_get_discussion_details(get_discussion_details)
        C --> HfApi_create_discussion(create_discussion)
        C --> HfApi_create_pull_request(create_pull_request)
        C --> HfApi_comment_discussion(comment_discussion)
        C --> HfApi_edit_discussion_comment(edit_discussion_comment)
        C --> HfApi_rename_discussion(rename_discussion)
        C --> HfApi_change_discussion_status(change_discussion_status)
        C --> HfApi_merge_pull_request(merge_pull_request)
        C --> HfApi_upload_attachment(upload_attachment)
        C --> HfApi_create_commit(create_commit)
        C --> HfApi_upload_file(upload_file)
        C --> HfApi_upload_folder(upload_folder)
        C --> HfApi_delete_file(delete_file)
        C --> HfApi_delete_folder(delete_folder)
        C --> HfApi_metadata_update(metadata_update)
    end

    subgraph "Data Structures"
        Discussion_obj(Discussion Object)
        DiscussionWithDetails_obj(DiscussionWithDetails Object)
        DiscussionEvent_obj(DiscussionEvent Object)
    end

    HfApi_get_repo_discussions --> Discussion_obj
    HfApi_get_discussion_details --> DiscussionWithDetails_obj
    DiscussionWithDetails_obj --> DiscussionEvent_obj

    HfApi_create_discussion --> DiscussionWithDetails_obj
    HfApi_create_pull_request --> DiscussionWithDetails_obj

    HfApi_create_commit -- create_pr=True --> HfApi_create_pull_request
    HfApi_upload_file -- create_pr=True --> HfApi_create_pull_request
    HfApi_upload_folder -- create_pr=True --> HfApi_create_pull_request
    HfApi_delete_file -- create_pr=True --> HfApi_create_pull_request
    HfApi_delete_folder -- create_pr=True --> HfApi_create_pull_request
    HfApi_metadata_update -- create_pr=True --> HfApi_create_pull_request

    B --> HfApi_get_repo_discussions
    B --> HfApi_get_discussion_details
    B --> HfApi_create_discussion
    B --> HfApi_create_pull_request
    B --> HfApi_comment_discussion
    B --> HfApi_upload_attachment
```
**Diagram: HfApi and CLI Interaction with Discussions/PRs**

Sources: [docs/source/en/guides/community.md:16-140]()

## `hf discussions` CLI Commands

The `huggingface_hub` CLI provides a `discussions` subcommand for managing discussions and pull requests directly from the terminal. This is implemented in `src/huggingface_hub/cli/discussions.py`.

The `discussions_cli` is created using `typer_factory` [src/huggingface_hub/cli/discussions.py:139]().

### `hf discussions list`
Lists discussions and pull requests on a repository. [src/huggingface_hub/cli/discussions.py:142-202]()
*   **Usage**: `hf discussions list <repo_id> [OPTIONS]`
*   **Options**:
    *   `--status` (`-s`): Filter by status (`open`, `closed`, `merged`, `draft`, `all`). Note that `merged` and `draft` statuses are filtered client-side after fetching all discussions. [src/huggingface_hub/cli/discussions.py:57-61]()
    *   `--kind` (`-k`): Filter by kind (`discussion`, `pull_request`, `all`).
    *   `--author`: Filter by author.
    *   `--limit`: Maximum number of discussions to retrieve.
    *   `--type`: Repository type (`model`, `dataset`, `space`).
    *   `--token`: Hugging Face Hub token.
*   **Implementation**: Calls `HfApi.get_repo_discussions()` [src/huggingface_hub/cli/discussions.py:192]().

### `hf discussions info`
Displays detailed information about a specific discussion or pull request. [src/huggingface_hub/cli/discussions.py:205-220]()
*   **Usage**: `hf discussions info <repo_id> <discussion_num> [OPTIONS]`
*   **Implementation**: Calls `HfApi.get_discussion_details()` [src/huggingface_hub/cli/discussions.py:215]().

### `hf discussions create`
Creates a new discussion or pull request. [src/huggingface_hub/cli/discussions.py:223-260]()
*   **Usage**: `hf discussions create <repo_id> [OPTIONS]`
*   **Options**:
    *   `--title`: The title of the discussion/PR.
    *   `--body`: The content of the initial comment.
    *   `--body-file`: Path to a file containing the body content. Supports `-` for stdin. [src/huggingface_hub/cli/discussions.py:73-81]()
    *   `--pull-request`: Flag to create a pull request instead of a discussion.
    *   `--target-branch`: For PRs, the branch to merge into.
    *   `--attach`: Attach files (images, videos, audio) to the discussion/PR. Supports `FILE` or `FILE#alt text`. [src/huggingface_hub/cli/discussions.py:84-93]()
*   **Implementation**: Calls `HfApi.create_discussion()` or `HfApi.create_pull_request()` [src/huggingface_hub/cli/discussions.py:250-251](). The `_attach_files` helper [src/huggingface_hub/cli/discussions.py:110-137]() handles uploading attachments and embedding them in the body.

### `hf discussions comment`
Adds a comment to an existing discussion or pull request. [src/huggingface_hub/cli/discussions.py:263-290]()
*   **Usage**: `hf discussions comment <repo_id> <discussion_num> [OPTIONS]`
*   **Options**:
    *   `--body`: The content of the comment.
    *   `--body-file`: Path to a file containing the comment content.
    *   `--attach`: Attach files to the comment.
*   **Implementation**: Calls `HfApi.comment_discussion()` [src/huggingface_hub/cli/discussions.py:285]().

### `hf discussions edit`
Edits an existing discussion or pull request. [src/huggingface_hub/cli/discussions.py:293-326]()
*   **Usage**: `hf discussions edit <repo_id> <discussion_num> [OPTIONS]`
*   **Options**:
    *   `--title`: New title.
    *   `--status`: New status (`open`, `closed`, `merged`, `draft`).
*   **Implementation**: Calls `HfApi.rename_discussion()` [src/huggingface_hub/cli/discussions.py:319]() or `HfApi.change_discussion_status()` [src/huggingface_hub/cli/discussions.py:322]().

### `hf discussions merge`
Merges a pull request. [src/huggingface_hub/cli/discussions.py:329-340]()
*   **Usage**: `hf discussions merge <repo_id> <discussion_num> [OPTIONS]`
*   **Implementation**: Calls `HfApi.merge_pull_request()` [src/huggingface_hub/cli/discussions.py:337]().

Sources: [src/huggingface_hub/cli/hf.py:117](), [src/huggingface_hub/cli/discussions.py:16-340](), [docs/source/en/guides/community.md:144-170]()

---

# Page: Webhooks Server

# Webhooks Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/webhooks.md](docs/source/en/guides/webhooks.md)
- [src/huggingface_hub/_webhooks_payload.py](src/huggingface_hub/_webhooks_payload.py)
- [src/huggingface_hub/_webhooks_server.py](src/huggingface_hub/_webhooks_server.py)
- [src/huggingface_hub/cli/auth.py](src/huggingface_hub/cli/auth.py)
- [src/huggingface_hub/cli/collections.py](src/huggingface_hub/cli/collections.py)
- [src/huggingface_hub/cli/datasets.py](src/huggingface_hub/cli/datasets.py)
- [src/huggingface_hub/cli/models.py](src/huggingface_hub/cli/models.py)
- [src/huggingface_hub/cli/papers.py](src/huggingface_hub/cli/papers.py)
- [src/huggingface_hub/cli/webhooks.py](src/huggingface_hub/cli/webhooks.py)
- [src/huggingface_hub/community.py](src/huggingface_hub/community.py)
- [tests/test_webhooks_server.py](tests/test_webhooks_server.py)

</details>



This page details the `WebhooksServer` class, its integration with Gradio and FastAPI, the structure of webhook payloads, signature validation, and the `hf webhooks` CLI commands for managing webhooks on the Hugging Face Hub. The `WebhooksServer` provides a convenient way to create a server that listens for and processes Hugging Face webhooks, particularly useful for MLOps workflows and automation.

Sources:
- [src/huggingface_hub/_webhooks_server.py:14-17]()
- [docs/source/en/guides/webhooks.md:1-7]()

## WebhooksServer Overview

The `WebhooksServer` class [src/huggingface_hub/_webhooks_server.py:37-83]() is an experimental feature designed to simplify the creation of webhook listeners. It leverages Gradio for an optional user interface and FastAPI for handling the webhook POST requests. When initialized, it can optionally take a Gradio UI instance and a `webhook_secret` for signature validation. If no UI is provided, a default instructional UI is generated.

The core functionality revolves around the `@app.add_webhook` decorator [src/huggingface_hub/_webhooks_server.py:110-151](), which registers asynchronous functions as webhook endpoints. These functions receive a `WebhookPayload` object [src/huggingface_hub/_webhooks_payload.py:129-136]() containing the event data. The server automatically parses the incoming JSON payload into this Pydantic model.

The `launch()` method [src/huggingface_hub/_webhooks_server.py:153-171]() starts the Gradio app and registers the decorated webhook functions as POST endpoints on the underlying FastAPI application.

### WebhooksServer Architecture

The following diagram illustrates the high-level architecture of the `WebhooksServer`:

```mermaid
graph TD
    subgraph "Hugging Face Hub"
        HFHub["Hugging Face Hub Events"]
    end

    subgraph "User's Environment (e.g., Hugging Face Space)"
        HFHub -- "Sends Webhook (POST /webhooks/...)" --> WebhooksServerApp["WebhooksServer (Gradio/FastAPI App)"]

        WebhooksServerApp -- "Registers endpoints" --> FastAPIApp["FastAPI Application"]
        WebhooksServerApp -- "Serves UI" --> GradioUI["Gradio UI (Optional)"]

        FastAPIApp -- "Receives POST /webhooks/my_webhook" --> WebhookEndpointFunc["@app.add_webhook(my_webhook_func)"]
        WebhookEndpointFunc -- "Parses payload" --> WebhookPayload["WebhookPayload (Pydantic Model)"]
        WebhookEndpointFunc -- "Executes user logic" --> UserLogic["User-defined Async Function"]
    end

    style HFHub fill:#f9f,stroke:#333,stroke-width:2px
    style WebhooksServerApp fill:#bbf,stroke:#333,stroke-width:2px
    style FastAPIApp fill:#ccf,stroke:#333,stroke-width:2px
    style GradioUI fill:#cfc,stroke:#333,stroke-width:2px
    style WebhookEndpointFunc fill:#fcc,stroke:#333,stroke-width:2px
    style WebhookPayload fill:#ffc,stroke:#333,stroke-width:2px
    style UserLogic fill:#eee,stroke:#333,stroke-width:2px
```
Title: WebhooksServer High-Level Architecture

Sources:
- [src/huggingface_hub/_webhooks_server.py:37-83]()
- [src/huggingface_hub/_webhooks_server.py:110-151]()
- [src/huggingface_hub/_webhooks_server.py:153-171]()
- [src/huggingface_hub/_webhooks_payload.py:129-136]()

## Webhook Payload Dataclasses

The `huggingface_hub` library defines Pydantic models in `src/huggingface_hub/_webhooks_payload.py` to represent the structure of incoming webhook payloads. The main entry point is the `WebhookPayload` class [src/huggingface_hub/_webhooks_payload.py:129-136](). This class encapsulates all information related to a webhook event, including details about the event itself, the repository, discussions, comments, and the webhook configuration.

The `WebhookPayload` is composed of several nested Pydantic models:
- `WebhookPayloadEvent` [src/huggingface_hub/_webhooks_payload.py:85-87](): Describes the action and scope of the event (e.g., `action="create"`, `scope="discussion"`).
- `WebhookPayloadRepo` [src/huggingface_hub/_webhooks_payload.py:112-121](): Contains information about the repository where the event occurred (e.g., `type`, `name`, `owner`, `url`).
- `WebhookPayloadDiscussion` [src/huggingface_hub/_webhooks_payload.py:101-110](): (Optional) Details about a discussion or pull request, including its number, title, author, and status.
- `WebhookPayloadComment` [src/huggingface_hub/_webhooks_payload.py:94-99](): (Optional) Information about a comment, including its author and content.
- `WebhookPayloadWebhook` [src/huggingface_hub/_webhooks_payload.py:80-82](): Basic information about the webhook itself, such as its ID and version.
- `WebhookPayloadMovedTo` [src/huggingface_hub/_webhooks_payload.py:75-77](): (Optional) Used when a repository is moved.
- `WebhookPayloadUpdatedRef` [src/huggingface_hub/_webhooks_payload.py:124-127](): (Optional) Details about updated Git references, including old and new SHAs.

These dataclasses ensure that incoming webhook data is strongly typed and validated, making it easier for developers to process the information reliably.

```mermaid
classDiagram
    class WebhookPayload {
        +WebhookPayloadEvent event
        +WebhookPayloadRepo repo
        +WebhookPayloadDiscussion discussion
        +WebhookPayloadComment comment
        +WebhookPayloadWebhook webhook
        +WebhookPayloadMovedTo movedTo
        +list~WebhookPayloadUpdatedRef~ updatedRefs
    }

    class WebhookPayloadEvent {
        +WebhookEvent_T action
        +string scope
    }

    class WebhookPayloadRepo {
        +ObjectId owner
        +string name
        +RepoType_T type
        +WebhookPayloadUrl url
        +string head_sha
        +bool private
        +string subdomain
        +list~string~ tags
    }

    class WebhookPayloadDiscussion {
        +ObjectId author
        +int num
        +string title
        +bool isPullRequest
        +DiscussionStatus_T status
        +WebhookPayloadUrl url
        +WebhookPayloadDiscussionChanges changes
        +bool pinned
    }

    class WebhookPayloadComment {
        +ObjectId author
        +string content
        +bool hidden
        +WebhookPayloadUrl url
    }

    class WebhookPayloadWebhook {
        +SupportedWebhookVersion version
    }

    class WebhookPayloadMovedTo {
        +string name
        +ObjectId owner
    }

    class WebhookPayloadUpdatedRef {
        +string ref
        +string oldSha
        +string newSha
    }

    class ObjectId {
        +string id
    }

    class WebhookPayloadUrl {
        +string web
        +string api
    }

    WebhookPayload "1" *-- "1" WebhookPayloadEvent : has
    WebhookPayload "1" *-- "1" WebhookPayloadRepo : has
    WebhookPayload "1" *-- "0..1" WebhookPayloadDiscussion : has
    WebhookPayload "1" *-- "0..1" WebhookPayloadComment : has
    WebhookPayload "1" *-- "1" WebhookPayloadWebhook : has
    WebhookPayload "1" *-- "0..1" WebhookPayloadMovedTo : has
    WebhookPayload "1" *-- "0..*" WebhookPayloadUpdatedRef : has

    WebhookPayloadRepo "1" *-- "1" ObjectId : has owner
    WebhookPayloadRepo "1" *-- "1" WebhookPayloadUrl : has url

    WebhookPayloadDiscussion "1" *-- "1" ObjectId : has author
    WebhookPayloadDiscussion "1" *-- "1" WebhookPayloadUrl : has url
    WebhookPayloadDiscussion "1" *-- "0..1" WebhookPayloadDiscussionChanges : has changes

    WebhookPayloadComment "1" *-- "1" ObjectId : has author
    WebhookPayloadComment "1" *-- "1" WebhookPayloadUrl : has url

    WebhookPayloadMovedTo "1" *-- "1" ObjectId : has owner

    WebhookPayloadEvent "1" *-- "1" WebhookEvent_T : uses
    WebhookPayloadRepo "1" *-- "1" RepoType_T : uses
    WebhookPayloadDiscussion "1" *-- "1" DiscussionStatus_T : uses
    WebhookPayloadWebhook "1" *-- "1" SupportedWebhookVersion : uses
```
Title: WebhookPayload Dataclass Structure

Sources:
- [src/huggingface_hub/_webhooks_payload.py:129-136]()
- [src/huggingface_hub/_webhooks_payload.py:85-87]()
- [src/huggingface_hub/_webhooks_payload.py:112-121]()
- [src/huggingface_hub/_webhooks_payload.py:101-110]()
- [src/huggingface_hub/_webhooks_payload.py:94-99]()
- [src/huggingface_hub/_webhooks_payload.py:80-82]()
- [src/huggingface_hub/_webhooks_payload.py:75-77]()
- [src/huggingface_hub/_webhooks_payload.py:124-127]()
- [src/huggingface_hub/_webhooks_payload.py:35-64]()

## Gradio and FastAPI Integration

The `WebhooksServer` is built on top of Gradio and FastAPI, providing both a user-friendly interface and robust API capabilities.

- **Gradio Integration**: The `WebhooksServer` can be initialized with an optional `gradio.Blocks` UI [src/huggingface_hub/_webhooks_server.py:100-101](). If no UI is provided, a default instructional UI is created [src/huggingface_hub/_webhooks_server.py:158](). The `launch()` method [src/huggingface_hub/_webhooks_server.py:153-171]() starts the Gradio application, which in turn hosts the FastAPI server. This allows for easy deployment on Hugging Face Spaces, where Gradio apps are natively supported.
- **FastAPI Integration**: All webhook endpoints registered via `@app.add_webhook` [src/huggingface_hub/_webhooks_server.py:110-151]() are added as POST routes to the underlying FastAPI application. This provides a high-performance, asynchronous API for receiving webhook events. The `WebhookPayload` is automatically parsed from the incoming request body by FastAPI's Pydantic integration.

This dual integration allows developers to create interactive webhook servers with minimal boilerplate, benefiting from Gradio's ease of use for UI and FastAPI's power for backend logic.

Sources:
- [src/huggingface_hub/_webhooks_server.py:100-101]()
- [src/huggingface_hub/_webhooks_server.py:158]()
- [src/huggingface_hub/_webhooks_server.py:153-171]()
- [src/huggingface_hub/_webhooks_server.py:110-151]()

## Signature Validation

To ensure the authenticity of incoming webhook requests, the `WebhooksServer` supports signature validation. When initializing `WebhooksServer`, a `webhook_secret` can be provided [src/huggingface_hub/_webhooks_server.py:106](), either directly or via the `WEBHOOK_SECRET` environment variable.

If a secret is configured, the `_wrap_webhook_to_check_secret` function [src/huggingface_hub/_webhooks_server.py:169]() wraps the user-defined webhook function. This wrapper intercepts incoming requests and verifies the `x-webhook-secret` header against the configured secret. If the secrets do not match, the request is rejected, preventing unauthorized access.

```mermaid
sequenceDiagram
    participant H as "Hugging Face Hub"
    participant WS as "WebhooksServer"
    participant WF as "Webhook Function"

    H->>WS: POST /webhooks/my_webhook (with X-Webhook-Secret header)
    activate WS
    WS->>WS: Check X-Webhook-Secret header
    alt Secret matches
        WS->>WF: Call Webhook Function (payload: WebhookPayload)
        activate WF
        WF-->>WS: Return response
        deactivate WF
        WS-->>H: HTTP 200 OK
    else Secret mismatch
        WS-->>H: HTTP 401 Unauthorized
    end
    deactivate WS
```
Title: Webhook Signature Validation Flow

Sources:
- [src/huggingface_hub/_webhooks_server.py:106]()
- [src/huggingface_hub/_webhooks_server.py:169]()
- [src/huggingface_hub/_webhooks_server.py:209-230]()

## `hf webhooks` CLI Commands

The `huggingface_hub` CLI provides a comprehensive set of commands under `hf webhooks` [src/huggingface_hub/cli/webhooks.py:84]() to manage webhooks directly from the command line. These commands allow users to list, create, update, enable, disable, and delete webhooks.

### Listing Webhooks
The `hf webhooks ls` command [src/huggingface_hub/cli/webhooks.py:88-111]() lists all webhooks configured for the current user. It displays key information such as ID, URL, disabled status, domains, and watched items.

```bash
hf webhooks ls
```

### Getting Webhook Information
The `hf webhooks info <webhook_id>` command [src/huggingface_hub/cli/webhooks.py:114-126]() retrieves detailed information about a specific webhook.

```bash
hf webhooks info abc123
```

### Creating Webhooks
The `hf webhooks create` command [src/huggingface_hub/cli/webhooks.py:129-193]() allows creating new webhooks. It supports two main modes:
- **URL-based**: Sends payloads to a specified URL using `--url`.
- **Job-triggered**: Triggers a Hugging Face Job using `--job-id`. This can include passing secrets to the job via `--secrets` or `--secrets-file`.

The `--watch` option [src/huggingface_hub/cli/webhooks.py:140-145]() specifies the items to monitor (e.g., `model:bert-base-uncased`, `org:HuggingFace`). The `--domain` option [src/huggingface_hub/cli/webhooks.py:158-162]() filters events by domain (e.g., `repo`, `discussion`).

```bash
# Create a webhook that pings a URL
hf webhooks create --url https://example.com/hook --watch model:bert-base-uncased --domain repo

# Create a webhook that triggers a Job
hf webhooks create --job-id <job_id> --watch user:julien-c

# Create a webhook that triggers a Job with secrets
hf webhooks create --job-id <job_id> --watch bucket:my-org/my-bucket --secrets HF_TOKEN
```

### Updating Webhooks
The `hf webhooks update <webhook_id>` command [src/huggingface_hub/cli/webhooks.py:196-240]() modifies an existing webhook's configuration, such as its URL, watched items, or secrets.

```bash
hf webhooks update <webhook_id> --url https://new-url.com/hook
```

### Enabling and Disabling Webhooks
Webhooks can be temporarily disabled or re-enabled using `hf webhooks disable <webhook_id>` [src/huggingface_hub/cli/webhooks.py:243-260]() and `hf webhooks enable <webhook_id>` [src/huggingface_hub/cli/webhooks.py:263-280]().

```bash
hf webhooks disable <webhook_id>
hf webhooks enable <webhook_id>
```

### Deleting Webhooks
To permanently remove a webhook, use `hf webhooks delete <webhook_id>` [src/huggingface_hub/cli/webhooks.py:283-300]().

```bash
hf webhooks delete <webhook_id>
```

Sources:
- [src/huggingface_hub/cli/webhooks.py:84]()
- [src/huggingface_hub/cli/webhooks.py:88-111]()
- [src/huggingface_hub/cli/webhooks.py:114-126]()
- [src/huggingface_hub/cli/webhooks.py:129-193]()
- [src/huggingface_hub/cli/webhooks.py:140-145]()
- [src/huggingface_hub/cli/webhooks.py:158-162]()
- [src/huggingface_hub/cli/webhooks.py:196-240]()
- [src/huggingface_hub/cli/webhooks.py:243-260]()
- [src/huggingface_hub/cli/webhooks.py:263-280]()
- [src/huggingface_hub/cli/webhooks.py:283-300]()
- [docs/source/en/guides/webhooks.md:106-137]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-quality.yml](.github/workflows/python-quality.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/huggingface_hub/README.md](src/huggingface_hub/README.md)

</details>



This page provides an overview for contributors to the `huggingface_hub` library, covering environment setup, code quality, testing, and contribution guidelines. Detailed information on specific aspects is available in linked child pages.

## Purpose and Scope

This page documents the development infrastructure, contribution workflows, and release processes for the `huggingface_hub` library. It covers development environment setup, code quality tools, testing infrastructure, CI/CD workflows, and the release pipeline. For information about specific API usage or features, see the relevant component pages in this wiki.

---

## Development Environment Setup

### Repository Structure

The `huggingface_hub` repository follows a standard Python package structure:

| Directory/File | Purpose |
|----------------|---------|
| `src/huggingface_hub/` | Main library source code |
| `tests/` | Test suite using pytest |
| `utils/` | Development utilities and code generation scripts |
| `docs/` | Documentation source files |
| `.github/workflows/` | CI/CD workflow definitions |
| `setup.py` | Package configuration and dependencies |

### Local Development Setup

**Step 1: Fork and Clone**

```bash
git clone git@github.com:<your-handle>/huggingface_hub.git
cd huggingface_hub
git remote add upstream https://github.com/huggingface/huggingface_hub.git
```

**Step 2: Create Virtual Environment**

The project supports Python 3.10-3.15 [setup.py:130-134](). Use `uv` or standard virtual environments:

```bash
# Using uv (recommended)
pip install --upgrade uv
uv venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate      # Windows

# Install in editable mode with dev dependencies
uv pip install -e ".[dev]"
```

**Step 3: Verify Installation**

```bash
# Check library is importable
python -c "import huggingface_hub; print(huggingface_hub.__version__)"

# Verify CLI is available
hf --version
```

Sources: [CONTRIBUTING.md:129-144](), [setup.py:1-140](), [.github/workflows/python-tests.yml:75-80]()

---

## Package Dependencies

### Core Dependencies

The library has minimal runtime dependencies defined in `install_requires`:

```python
install_requires = [
    "click>=8.4.2,<9.0.0",
    "filelock>=3.10.0",
    "fsspec>=2023.5.0",
    "hf-xet>=1.6.0,<2.0.0",  # Platform-specific
    "httpx2>=2.0.0, <3",
    "packaging>=20.9",
    "pyyaml>=5.1",
    "tomli>=1.1.0; python_version<'3.11'",
    "tqdm>=4.42.1",
    "typing-extensions>=4.1.0",
]
```

### Development Extras

| Extra | Purpose | Key Packages |
|-------|---------|--------------|
| `testing` | Test infrastructure | `pytest>=8.4.2`, `pytest-cov`, `pytest-xdist`, `pytest-vcr`, `pytest-asyncio`, `pytest-rerunfailures>=16.2` |
| `quality` | Code quality tools | `ruff>=0.9.0`, `mypy==1.15.0`, `libcst>=1.4.0`, `ty` |
| `typing` | Type stubs | `typing-extensions>=4.8.0`, `types-PyYAML`, `types-tqdm`, `types-urllib3` |
| `oauth` | OAuth integration | `authlib>=1.8.0`, `fastapi`, `itsdangerous` |
| `torch` | PyTorch integration | `torch`, `safetensors[torch]` |
| `fastai` | FastAI integration | `fastai>=2.4`, `toml` |
| `mcp` | Model Context Protocol | `mcp>=1.9.4, <2.0.0` |
| `gradio` | Webhooks testing | `gradio>=5.0.0`, `requests` |
| `dev` | All development tools | Combines `testing`, `quality`, `typing` |

Sources: [setup.py:17-98]()

---

## Code Quality Infrastructure

### Quality Tools Overview

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Formatting & Linting"
        Ruff["ruff"]
        RuffFormat["ruff format"]
        RuffCheck["ruff check"]
    end
    
    subgraph "Type Checking"
        Mypy["mypy"]
        Ty["ty"]
    end
    
    subgraph "Custom Scripts"
        CheckInference["check_inference_input_params.py"]
        CheckImports["check_static_imports.py"]
        CheckAll["check_all_variable.py"]
        GenAsync["generate_async_inference_client.py"]
        GenCLI["generate_cli_reference.py"]
        GenTypes["generate_inference_types.py"]
        CheckTask["check_task_parameters.py"]
    end
    
    subgraph "Makefile Targets"
        MakeStyle["make style"]
        MakeQuality["make quality"]
    end
    
    Developer --> MakeStyle
    Developer --> MakeQuality
    
    MakeStyle --> RuffFormat
    MakeStyle --> RuffCheck
    MakeStyle --> CheckImports
    MakeStyle --> CheckAll
    MakeStyle --> GenAsync
    MakeStyle --> GenCLI
    
    MakeQuality --> RuffCheck
    MakeQuality --> RuffFormat
    MakeQuality --> CheckInference
    MakeQuality --> CheckImports
    MakeQuality --> CheckAll
    MakeQuality --> GenAsync
    MakeQuality --> GenCLI
    MakeQuality --> Ty
    MakeQuality --> Mypy
```

### Makefile Targets

The repository provides convenient `make` targets for code quality:

```bash
# Apply automatic formatting and fixes
make style

# Check code quality without modifications
make quality

# Check/update inference types
make inference_check
make inference_update

# Run tests
make test
```

**`make style` performs:**
- Format code with `ruff format` [Makefile:19]()
- Auto-fix linting issues with `ruff check --fix` [Makefile:20]()
- Update static imports with `--update` flag [Makefile:21]()
- Regenerate `__all__` variables [Makefile:22]()
- Regenerate `AsyncInferenceClient` [Makefile:23]()
- Update CLI reference documentation [Makefile:24]()

**`make quality` performs:**
- Check code formatting (no changes) [Makefile:9]()
- Check linting issues (no changes) [Makefile:8]()
- Validate inference input parameters [Makefile:10]()
- Verify static imports [Makefile:11]()
- Verify `__all__` variables [Makefile:12]()
- Verify async client is up-to-date [Makefile:13]()
- Verify CLI reference is up-to-date [Makefile:14]()
- Type check with `ty` [Makefile:16]()

Sources: [Makefile:1-40](), [.github/workflows/python-quality.yml:42-54]()

### Pre-commit Hooks

Optional pre-commit hooks apply style checks automatically:

```bash
pip install pre-commit
pre-commit install

# Temporarily disable for a commit
git commit -n
```

Sources: [.pre-commit-config.yaml:1-18]()

---

## Testing Infrastructure

For detailed information on the testing infrastructure, including `pytest` layout, fixtures, VCR cassettes, and CI test matrices, see [Testing Infrastructure](#12.1).

### Test Organization

```mermaid
graph LR
    subgraph "Test Categories"
        Api["api"]
        Transfer["transfer"]
        Inference["inference"]
        Xet["xet"]
        NoXet["no_xet"]
        Production["production"]
        Deprecated["deprecated"]
        GitLFS["git_lfs"]
    end
    
    subgraph "Test Execution"
        PyTest["pytest"]
        Coverage["--cov"]
        VCR["--vcr-record=none"]
        Xdist["-n 4 (parallel)"]
        Reruns["--reruns 3 --reruns-delay 2"]
    end
    
    Api --> PyTest
    Transfer --> PyTest
    Inference --> PyTest
    Xet --> PyTest
    NoXet --> PyTest
    Production --> PyTest
    Deprecated --> PyTest
    GitLFS --> PyTest
    
    PyTest --> Coverage
    PyTest --> VCR
    PyTest --> Xdist
    PyTest --> Reruns
```

### Running Tests Locally

**Run all tests:**
```bash
pytest ./tests
```

**Run specific test file:**
```bash
pytest ./tests/test_repository.py
```

**Run tests matching pattern:**
```bash
pytest ./tests -m api
pytest ./tests -k "test_inference"
```

**Run with coverage:**
```bash
pytest --cov=./huggingface_hub --cov-report=xml:coverage.xml ./tests
```

### Test Configuration

Tests use several `pytest` plugins and custom markers:

| Plugin/Marker | Purpose | Configuration |
|---------------|---------|---------------|
| `pytest-cov` | Code coverage | Reports to `coverage.xml` |
| `pytest-xdist` | Parallel execution | `-n 4` for 4 workers |
| `pytest-vcr` | HTTP mocking | `--vcr-record=none` in CI |
| `pytest-asyncio` | Async test support | For `AsyncInferenceClient` |
| `pytest-rerunfailures` | Retry flaky tests | `--reruns 3 --reruns-delay 2` |
| `pytest-env` | Environment variables | Test-specific env vars |
| `pytest-mock` | Mocking utilities | Mock external dependencies |
| `api` | Tests not depending on Xet | Default marker |
| `transfer` | Upload/download tests | Runs with/without `hf_xet` |
| `inference` | Inference client tests | |
| `xet` | Requires `hf_xet` | Implies `transfer` |
| `no_xet` | Must run without `hf_xet` | Implies `transfer` |
| `production` | Runs against production Hub | |
| `deprecated` | Expects `FutureWarning` | |
| `git_lfs` | Requires `git-lfs` | Enabled by `RUN_GIT_LFS_TESTS` env var |

Sources: [.github/workflows/python-tests.yml:120-143](), [setup.py:54-74](), [pyproject.toml:34-57]()

---

## Continuous Integration and Release Process

For a detailed overview of CI/CD workflows, GitHub Actions, release processes, and related tooling, see [CI/CD and Release Process](#12.2).

### CI/CD Workflows Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
        Tag["Tag push (v*)"]
        TagRC["Tag push (v*rc*)"]
        Schedule["Scheduled (daily)"]
    end
    
    subgraph "Test Workflows"
        PyTestUbuntu["python-tests.yml<br/>Ubuntu"]
        PyTestWin["python-tests.yml<br/>Windows"]
        PyQuality["python-quality.yml"]
    end
    
    subgraph "Automation Workflows"
        UpdateTypes["update-inference-types.yaml"]
        StyleBot["style-bot.yml"]
    end
    
    subgraph "Release Workflows"
        PyRelease["python-release.yml"]
        PyReleaseHF["python-release-hf.yml"]
        CondaRelease["release-conda.yml"]
        PreRelease["python-prerelease.yml"]
    end
    
    subgraph "Security & Quality"
        Trufflehog["trufflehog.yml"]
        CheckInstallers["check-installers.yml"]
    end
    
    PushMain --> PyTestUbuntu
    PushMain --> PyTestWin
    PushMain --> PyQuality
    PushMain --> Trufflehog
    
    PullRequest --> PyTestUbuntu
    PullRequest --> PyTestWin
    PullRequest --> PyQuality
    
    Tag --> PyRelease
    Tag --> PyReleaseHF
    Tag --> CondaRelease
    
    TagRC --> PreRelease
    
    Schedule --> UpdateTypes
```

### Python Tests Workflow

The main testing workflow runs on both Ubuntu and Windows with multiple Python versions and test categories:

**Matrix Strategy:**

| Python Version | Test Categories |
|----------------|-----------------|
| 3.10, 3.15 | "api", "transfer (hf_xet)", "transfer (no hf_xet)", "inference" |
| 3.10 | "Python 3.10, torch_1.11" |
| 3.12 | "torch_latest" |
| 3.13 | "gradio" |

**Test execution by category:**

```bash
# api | inference
eval "$PYTEST ../tests -m ${{ matrix.test_name }} -n 4"

# transfer (hf_xet)
eval "$PYTEST ../tests -m transfer -n 4"

# transfer (no hf_xet)
eval "$PYTEST ../tests -m 'transfer and not xet' -n 4"

# gradio
eval "$PYTEST ../tests/test_webhooks_server.py"

# Python 3.10, torch_1.11 | torch_latest
eval "$PYTEST ../tests/test_hub_mixin*"
eval "$PYTEST ../tests/test_serialization.py"
```

**Environment Variables:**

| Variable | Purpose | Platform |
|----------|---------|----------|
| `UV_HTTP_TIMEOUT` | Max time to install deps (600s) | Both |
| `DISABLE_SYMLINKS_IN_WINDOWS_TESTS` | Skip symlink tests | Windows |
| `GIT_CLONE_PROTECTION_ACTIVE` | Workaround for LFS issue | Windows |

Sources: [.github/workflows/python-tests.yml:1-202]()

### Quality Checks Workflow

Runs on every push and PR to verify code quality:

```mermaid
graph TB
    Start["python-quality.yml"]
    
    Setup["Setup Python 3.10<br/>Install dev dependencies"]
    
    RuffLint["ruff check tests src"]
    RuffFormat["ruff format --check tests src"]
    
    subgraph "Custom Validation Scripts"
        CheckInference["check_inference_input_params.py"]
        CheckImports["check_static_imports.py"]
        CheckAll["check_all_variable.py"]
        GenAsync["generate_async_inference_client.py"]
        GenCLI["generate_cli_reference.py"]
        GenTypes["generate_inference_types.py"]
        CheckTask["check_task_parameters.py"]
    end
    
    TyCheck["ty check src"]
    MypyInit["mypy __init__.py<br/>--follow-imports=silent"]
    MypyFull["mypy src"]
    
    Start --> Setup
    Setup --> RuffLint
    RuffLint --> RuffFormat
    RuffFormat --> CheckInference
    CheckInference --> CheckImports
    CheckImports --> CheckAll
    CheckAll --> GenAsync
    GenAsync --> GenCLI
    GenCLI --> GenTypes
    GenTypes --> CheckTask
    CheckTask --> TyCheck
    TyCheck --> MypyInit
    MypyInit --> MypyFull
```

The workflow ensures:
- Code follows `ruff` formatting standards
- No linting violations
- Inference parameters are consistent
- Static imports are properly managed
- `__all__` variables are complete
- `AsyncInferenceClient` is auto-generated correctly
- CLI reference documentation is up-to-date
- Inference types are current
- Task parameters are consistent
- Type annotations pass `ty` checking
- Type annotations pass `mypy` checking

Sources: [.github/workflows/python-quality.yml:1-57]()

---

## Documentation and Translations

For details on the documentation structure, build process, translation workflow, and generated CLI reference, see [Documentation and Translations](#12.3).

### Documentation Generation

```mermaid
graph TB
    subgraph "Documentation Source"
        DocsSource["docs/source/en/"]
        TOC["_toctree.yml"]
        MDFiles["*.md files"]
    end
    
    subgraph "Build Tools"
        DocBuilder["hf-doc-builder"]
        Watchdog["watchdog<br/>(live reload)"]
    end
    
    subgraph "Commands"
        Build["doc-builder build<br/>huggingface_hub<br/>docs/source/en/<br/>--build_dir ~/tmp/test-build"]
        Preview["doc-builder preview<br/>huggingface_hub<br/>docs/source/en/"]
    end
    
    subgraph "Output"
        MDX["MDX files"]
        LocalServer["http://localhost:5173"]
    end
    
    DocsSource --> Build
    TOC --> Build
    MDFiles --> Build
    
    DocBuilder --> Build
    DocBuilder --> Preview
    Watchdog --> Preview
    
    Build --> MDX
    Preview --> LocalServer
```

### Building Documentation Locally

**Installation:**

```bash
pip install -e .
pip install git+https://github.com/huggingface/doc-builder@main
pip install watchdog
```

**Build static documentation:**

```bash
doc-builder build huggingface_hub docs/source/en/ --build_dir ~/tmp/test-build
```

This generates MDX files in the build directory.

**Preview with live reload:**

```bash
doc-builder preview huggingface_hub docs/source/en/
```

Access at http://localhost:5173

**Note:** When adding new files, you must:
1. Create the `.md` file in `docs/source/en/`
2. Add it to `_toctree.yml`
3. Restart the preview command

### Documentation Standards

The documentation follows Google-style docstrings:

**Argument documentation:**
```python
Args:
    repo_id (`str`):
        The repository ID in the format `namespace/repo_name`.
    revision (`str`, *optional*):
        The git revision to fetch. Can be a branch, tag, or commit hash.
    token (`str`, *optional*, defaults to `None`):
        Authentication token. If `None`, uses cached token.
```

**Return documentation:**
```python
Returns:
    `List[RepoFile]`: A list of repository files with metadata.
```

**Example documentation:**
```python
Example:

```python
>>> from huggingface_hub import HfApi
>>> api = HfApi()
>>> files = api.list_repo_files("bert-base-uncased")
>>> print(files[0])
'README.md'
```
```

**Linking to code:**
- Classes: `` [`HfApi`] ``
- Methods: `` [`HfApi.create_repo`] ``
- Functions: `` [`snapshot_download`] ``
- Remove path: `` [`~utils.ModelOutput`] `` → displays as `ModelOutput`

**Images:**

Store images in [huggingface/documentation-images](https://huggingface.co/datasets/huggingface/documentation-images) dataset and reference by URL to avoid repository bloat.

Sources: [docs/README.md:1-274](), [CONTRIBUTING.md:239-243]()

---

## Migration and Deprecations

For information on migration guides between major versions, deprecation helpers, and policy, see [Migration and Deprecations](#12.4).

---

## Contributing Guidelines

### Pull Request Workflow

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone to local"]
    Branch["Create feature branch"]
    Develop["Implement changes"]
    
    Test["Run tests:<br/>pytest ./tests"]
    Style["Apply formatting:<br/>make style"]
    Quality["Check quality:<br/>make quality"]
    
    Commit["Commit changes"]
    Push["Push to fork"]
    PR["Create Pull Request"]
    
    subgraph "PR Checklist"
        Title["Descriptive PR title"]
        Description["Link to issue if applicable"]
        TestsPass["All tests pass"]
        Coverage["High test coverage"]
        NoLargeFiles["No large files added"]
    end
    
    Review["Code review"]
    Approved["PR approved"]
    Merge["Maintainer merges"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    
    Develop --> Test
    Test --> Style
    Style --> Quality
    
    Quality --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> Title
    PR --> Description
    PR --> TestsPass
    PR --> Coverage
    PR --> NoLargeFiles
    
    Title --> Review
    Description --> Review
    TestsPass --> Review
    Coverage --> Review
    NoLargeFiles --> Review
    
    Review --> Approved
    Approved --> Merge
```

### PR Checklist

Before submitting a pull request:

1. **Title:** Provide a clear, descriptive summary
2. **Issue Reference:** Mention issue number in description if applicable
3. **Work in Progress:** Prefix with `[WIP]` or mark as draft PR
4. **Tests:** All existing tests must pass
5. **New Tests:** Add tests with high coverage for new features
6. **Code Quality:** Run `make style` and `make quality`
7. **No Large Files:** Use [huggingface/documentation-images](https://huggingface.co/datasets/huggingface/documentation-images) for images/videos

### Testing Requirements

**Test Location:** [tests/](tests/)

**Framework:** `pytest` with `unittest` base classes

**Coverage Requirement:** High coverage expected - "No quality testing = no merge"

**Running Tests:**
```bash
# All tests
pytest ./tests

# Specific file
pytest ./tests/test_repository.py

# Pattern matching
pytest ./tests -k tag
```

Sources: [CONTRIBUTING.md:84-243]()

---

## Agent Development Conventions

The `huggingface_hub` project is designed to be agent-friendly. When using AI agents for development, ensure they adhere to the guidelines specified in `AGENTS.md`.

### Agent Setup and Commands

Agents should be run from the `huggingface_hub` root directory to automatically pick up `AGENTS.md` [CONTRIBUTING.md:45]().

| Command | Purpose |
|---------|---------|
| `make style` | Auto-format code, update generated files |
| `make quality` | Check formatting, linting, generated files, type-check |
| `pytest tests/test_<module>.py` | Run a specific test file |
| `pytest tests/test_<module>.py -k "test_name"` | Run a single test |
| `pytest tests/` | Run all tests (slow, many require network/auth) |

Agents must always run `make style` then `make quality` before committing [AGENTS.md:22]().

### Core Module Overview for Agents

Agents should be aware of the core module structure:

- `__init__.py`: Public API surface, static imports auto-generated by `utils/check_static_imports.py`.
- `hf_api.py`: Main `HfApi` class for most Hub operations.
- `file_download.py`: `hf_hub_download`, caching logic.
- `_snapshot_download.py`: `snapshot_download`.
- `_commit_api.py`: Low-level commit operations, LFS upload.
- `hf_file_system.py`: `HfFileSystem` (fsspec-based filesystem).
- `hub_mixin.py`: `ModelHubMixin` for ML framework integration.
- `repocard.py`: `RepoCard`, `ModelCard`, `DatasetCard`.
- `_inference_endpoints.py`: Inference endpoint CRUD.
- `_jobs_api.py`: Training jobs API.
- `_space_api.py`: Space runtime/hardware/storage types.
- `constants.py`: Environment-variable-driven constants.
- `errors.py`: Custom exception hierarchy.

Sources: [AGENTS.md:1-99]()

---

## Summary

The `huggingface_hub` development infrastructure provides:

1. **Comprehensive Testing:** Multi-platform, multi-Python-version test matrix with parallel execution
2. **Automated Quality Checks:** Linting, formatting, type checking, and custom validators
3. **Release Automation:** PyPI, Anaconda, and prerelease validation workflows
4. **Developer Tools:** Makefile targets, pre-commit hooks, and code generation scripts
5. **Documentation:** Live preview, automated generation, and Google-style docstrings
6. **Security:** Secret scanning and permission-based automation
7. **Collaboration:** Style bot, and comprehensive contribution guidelines

**Key Resources:**

- Contributing Guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Agent Guide: [AGENTS.md](AGENTS.md)
- Documentation Guide: [docs/README.md](docs/README.md)
- Code of Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- GitHub Issues: https://github.com/huggingface/huggingface_hub/issues
- Good First Issues: https://github.com/huggingface/huggingface_hub/contribute

Sources: [CONTRIBUTING.md:1-248](), [docs/README.md:1-274](), [AGENTS.md:1-144]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-quality.yml](.github/workflows/python-quality.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [setup.py](setup.py)
- [src/huggingface_hub/cli/_file_listing.py](src/huggingface_hub/cli/_file_listing.py)
- [src/huggingface_hub/cli/_output.py](src/huggingface_hub/cli/_output.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli_output.py](tests/test_cli_output.py)
- [tests/testing_constants.py](tests/testing_constants.py)

</details>



This page details the testing infrastructure used in the `huggingface_hub` codebase. It covers the `pytest` layout, common `conftest` fixtures, utility modules like `testing_utils` and `testing_constants`, the use of VCR cassettes for mocking HTTP requests, `coverage` configuration, and the CI test matrices defined in GitHub Actions. The goal is to provide a comprehensive understanding of how tests are structured, executed, and maintained.

## Pytest Layout and Test Suites

The `huggingface_hub` project uses `pytest` for its testing framework. Tests are organized within the `tests/` directory. A key aspect of the test organization is the use of `pytest` markers to categorize tests into different suites. This allows for selective execution of tests, particularly in the Continuous Integration (CI) environment.

The main test suites are defined in `tests/conftest.py` [tests/conftest.py:46-46]() and include:
*   `api`: Covers general `HfApi` interactions and other core functionalities. Tests without an explicit suite marker are automatically assigned to this suite [tests/conftest.py:71-71]().
*   `transfer`: Focuses on upload and download logic. This suite is further refined by `xet` and `no_xet` markers to test scenarios with and without the `hf_xet` package.
*   `inference`: Dedicated to the `InferenceClient`, providers, and related types.

Tests can be marked with `@pytest.mark.<suite_name>` to assign them to a specific suite. The `pytest_collection_modifyitems` hook [tests/conftest.py:51-79]() in `tests/conftest.py` automatically assigns tests to the `api` suite if no other suite marker is present and enforces that a test belongs to exactly one suite. Invalid marker combinations (e.g., both `xet` and `no_xet`) result in a test failure during setup [tests/conftest.py:81-84]().

### Test Execution Flow

```mermaid
graph TD
    A[pytest command] --> B{pytest_collection_modifyitems hook};
    B --> C{Iterate over test items};
    C --> D{Extract markers};
    D{Extract markers} --> E{Check for "xet" and "no_xet" conflict};
    E -- Conflict detected --> F[Mark item with _INVALID_MARKERS];
    E -- No conflict --> G{Check for "xet" or "no_xet" without "transfer"};
    G -- Found --> H[Add "transfer" marker];
    G -- Not found --> I{Check for existing suite markers};
    I -- No suite marker --> J[Add "api" marker];
    I -- One suite marker --> K[Proceed];
    I -- Multiple suite markers --> F;
    B --> L{pytest_runtest_setup hook};
    L --> M{Check for _INVALID_MARKERS};
    M -- Found --> N[pytest.fail with error];
    M -- Not found --> O[Execute test];
```
**Diagram: Pytest Collection and Setup Flow**

Sources: [tests/conftest.py:46-84]()

## Conftest Fixtures

The `tests/conftest.py` file [tests/conftest.py]() is central to the testing setup, providing various `pytest` fixtures that ensure a consistent and isolated testing environment.

### `patch_constants`

The `patch_constants` fixture [tests/conftest.py:24-34]() is an `autouse` fixture with function scope. It temporarily redirects all `huggingface_hub` cache and token paths to a `SoftTemporaryDirectory`. This ensures that tests do not interfere with a user's actual Hugging Face Hub configuration and that each test run starts with a clean state regarding cached data and authentication tokens.

### `reset_oauth_refresh_state`

This `autouse` fixture [tests/conftest.py:37-44]() resets the internal OAuth refresh state (`_auth._OAUTH_REFRESH_CACHE` and `_auth._OAUTH_REFRESH_WARNED`) between tests. This is crucial because `get_token()` caches its OAuth refresh decision globally, and without resetting, subsequent tests might behave inconsistently based on previous test outcomes.

### `xet_mode`

The `xet_mode` fixture [tests/conftest.py:87-109]() manages the behavior of the `hf_xet` package during tests. It uses `pytest.mark.xet` and `pytest.mark.no_xet` markers:
*   Tests marked with `xet` are skipped if `hf_xet` is not installed and `HF_HUB_DISABLE_XET` is explicitly set to `False`.
*   Tests marked with `no_xet` are skipped if `hf_xet` *is* installed. This is used for testing legacy LFS behavior without Xet.
*   Unmarked tests run with whatever `hf_xet` configuration is present in the environment.

This fixture is particularly important for CI, where `transfer` tests are run both with and without `hf_xet` to ensure compatibility and correct behavior in both scenarios.

### `_clean_cli_env`

This `autouse` fixture [tests/conftest.py:111-127]() sets up a deterministic environment for CLI tests:
*   It pins an empty agent registry (`_detect_agent._registry`) to disable agent detection, ensuring tests always report "no agent."
*   It sets the `NO_COLOR` environment variable to `1` to disable ANSI colors in CLI output.
*   It sets the `COLUMNS` environment variable to `200` to fix the terminal width, making adaptive truncation in CLI output deterministic.
*   It resets the output mode and truncation settings of `huggingface_hub.cli._output.out` [src/huggingface_hub/cli/_output.py:57-77]() to a clean state.

### `disable_symlinks_on_windows_ci`

This fixture [tests/conftest.py:131-145]() is specifically for Windows CI. If the `DISABLE_SYMLINKS_IN_WINDOWS_TESTS` environment variable is set, it patches the internal `_are_symlinks_supported_in_dir` function to always report that symlinks are not supported. This helps in testing scenarios where symlink creation might be problematic or disabled on Windows CI runners.

### `disable_experimental_warnings`

This `autouse` fixture [tests/conftest.py:148-149]() sets `HF_HUB_DISABLE_EXPERIMENTAL_WARNING` to `True`, preventing experimental feature warnings from cluttering test output.

### `vcr_config`

The `vcr_config` fixture [tests/conftest.py:152-157]() configures `pytest-vcr` for recording and replaying HTTP requests. It filters sensitive headers like `authorization`, `user-agent`, and `cookie`, ignores localhost requests, and transforms cassette paths to use a `.yaml` extension. This is crucial for mocking external API calls and ensuring tests are fast and reliable without relying on live network access.

### `clear_lru_cache`

This `autouse` fixture [tests/conftest.py:160-165]() clears the LRU cache of `_check_supported_task` from `huggingface_hub.inference._providers.hf_inference` before each test. This prevents cached results from one test affecting another, ensuring test isolation.

Sources: [tests/conftest.py:24-165](), [src/huggingface_hub/cli/_output.py:57-77]()

## `testing_utils` and `testing_constants`

These modules provide common utilities and constants used across the test suite.

### `testing_constants.py`

This file [tests/testing_constants.py]() defines various constants used in tests, such as:
*   `USER`, `FULL_NAME`, `PASS`: Dummy user credentials for testing.
*   `TOKEN`: A non-critical token for CI sandboxed instances.
*   `OTHER_USER`, `OTHER_TOKEN`: Credentials for testing interactions with repos not owned by the primary test user.
*   `ENTERPRISE_USER`, `ENTERPRISE_ORG`, `ENTERPRISE_TOKEN`: Credentials for testing enterprise features.
*   `ENDPOINT_PRODUCTION`, `ENDPOINT_STAGING`: URLs for the production and staging Hugging Face Hub environments.
*   `DUMMY_MODEL_ID`, `DUMMY_DATASET_ID`, `DUMMY_XET_MODEL_ID`: IDs of various dummy models and datasets used for testing different functionalities, including Xet-backed repositories and large files.

These constants allow tests to refer to consistent, known entities on the Hub without hardcoding values directly in test files.

### `testing_utils.py`

While not explicitly shown in the provided `conftest.py` snippet, `testing_utils.py` typically contains helper functions that are commonly used across multiple test files. For example, `repo_name` is imported in `conftest.py` [tests/conftest.py:21-21](), suggesting it's a utility for generating unique repository names for tests. Such utilities help in reducing boilerplate and ensuring consistency in test setup and teardown.

Sources: [tests/testing_constants.py](), [tests/conftest.py:21-21]()

## VCR Cassettes

The `huggingface_hub` project uses `pytest-vcr` to record and replay HTTP interactions. This is configured via the `vcr_config` fixture in `tests/conftest.py` [tests/conftest.py:152-157]().

### Purpose of VCR

*   **Speed:** Tests that rely on network requests can be slow. VCR replays recorded responses instantly, making tests much faster.
*   **Reliability:** External services can be flaky or unavailable. VCR ensures tests pass consistently regardless of the external service's status.
*   **Isolation:** Tests become isolated from the actual network, preventing unintended side effects or rate limiting.
*   **Offline Testing:** Tests can be run without an internet connection once cassettes are recorded.

### Configuration

The `vcr_config` fixture specifies:
*   `filter_headers`: Sensitive headers like `authorization`, `user-agent`, and `cookie` are filtered out from recordings to prevent leaking credentials or environment-specific information.
*   `ignore_localhost`: Requests to `localhost` are ignored, which is useful for testing local services or mock servers without recording them.
*   `path_transformer`: Cassette files are stored with a `.yaml` extension.

Tests that use VCR are typically marked with `@pytest.mark.vcr`. The CI configuration for `pytest` [python-tests.yml:120-120]() includes `--vcr-record=none`, meaning that in CI, VCR will only replay existing cassettes and will not record new ones. This ensures that tests are deterministic and do not accidentally record new network interactions in CI.

Sources: [tests/conftest.py:152-157](), [python-tests.yml:120-120]()

## Coverage Configuration

Code coverage is measured using `pytest-cov` and reported to Codecov.

### `pytest-cov` Integration

The `pytest` command in the CI workflow [python-tests.yml:120-120]() includes `--cov=./huggingface_hub --cov-report=xml:../coverage.xml`.
*   `--cov=./huggingface_hub`: Specifies that coverage should be collected for the `huggingface_hub` package. The `working-directory` for tests is set to `./src` [python-tests.yml:117-117](), so `huggingface_hub` refers to `src/huggingface_hub`.
*   `--cov-report=xml:../coverage.xml`: Generates an XML coverage report named `coverage.xml` in the root directory of the repository.

### Codecov Integration

After tests run, the generated `coverage.xml` report is uploaded to Codecov using the `codecov/codecov-action` GitHub Action [python-tests.yml:148-153]().

The `codecov.yml` configuration file [codecov.yml]() specifies how Codecov should behave:
*   `require_changes: true`: Codecov will require changes in coverage for pull requests.
*   `after_n_builds: 12`: The comment will be posted after 12 builds.
*   `patch: false`, `project: false`: Coverage status checks are not enabled for patch or project coverage in pull requests.
*   `annotations: false`: GitHub checks will not include annotations for coverage.

This setup ensures that code coverage is continuously monitored and reported, helping maintain code quality.

Sources: [python-tests.yml:117-117](), [python-tests.yml:120-120](), [python-tests.yml:148-153](), [codecov.yml]()

## CI Test Matrices

The `huggingface_hub` project uses GitHub Actions for Continuous Integration, with test matrices defined in `.github/workflows/python-tests.yml` [python-tests.yml](). These matrices ensure that the library is tested across different Python versions and specific dependency configurations.

### Ubuntu Build Matrix

The `build-ubuntu` job [python-tests.yml:45-153]() runs tests on `ubuntu-latest` with a matrix that includes:
*   **Python Versions:** `3.10`, `3.15`. Specific tests are also run on `3.12` and `3.13`.
*   **Test Names (Suites):** `api`, `transfer (hf_xet)`, `transfer (no hf_xet)`, `inference`.
    *   `api` and `inference` suites are run with `pytest -m <suite_name> -n 4` [python-tests.yml:125-126]().
    *   `transfer (hf_xet)` runs `pytest -m transfer -n 4` [python-tests.yml:128-128]().
    *   `transfer (no hf_xet)` runs `pytest -m 'transfer and not xet' -n 4` [python-tests.yml:131-131](), and explicitly uninstalls `hf_xet` [python-tests.yml:111-113]().
*   **Specialized Configurations:**
    *   `Python 3.10, torch_1.11`: Tests `torch~=1.11` on Python 3.10, specifically running `test_hub_mixin*` and `test_serialization.py` [python-tests.yml:62-63]().
    *   `torch_latest`: Tests the latest `torch` on Python 3.12, also running `test_hub_mixin*` and `test_serialization.py` [python-tests.yml:64-65]().
    *   `gradio`: Tests `gradio` on Python 3.13, specifically running `test_webhooks_server.py` [python-tests.yml:66-67]().

All tests are run with `--reruns 3 --reruns-delay 2 --only-rerun '(OSError|FileNotFoundError|Timeout|HTTPError.*409|HTTPError.*502|HTTPError.*504)'` [python-tests.yml:120-121]() to mitigate flakiness due to transient network or server errors.

### Windows Build Matrix

The `build-windows` job [python-tests.yml:155-202]() mirrors the Ubuntu build for core suites but runs on `windows-latest`. It includes:
*   **Python Versions:** `3.10`, `3.15`.
*   **Test Names (Suites):** `api`, `transfer (hf_xet)`, `transfer (no hf_xet)`, `inference`.
*   It sets `DISABLE_SYMLINKS_IN_WINDOWS_TESTS: 1` [python-tests.yml:162-162]() to handle Windows-specific symlink behavior.
*   It also uninstalls `hf_xet` for the `transfer (no hf_xet)` suite [python-tests.yml:190-192]().

### Quality Checks

The `python-quality.yml` workflow [python-quality.yml]() runs various quality checks, including:
*   `ruff check` and `ruff format --check` for linting and formatting [python-quality.yml:42-43]().
*   Scripts like `check_inference_input_params.py`, `check_static_imports.py`, `check_all_variable.py`, `generate_async_inference_client.py`, `generate_cli_reference.py`, `generate_inference_types.py`, and `check_task_parameters.py` to ensure consistency and correctness of generated code and internal structures [python-quality.yml:44-50]().
*   `ty check src` and `mypy` for type checking [python-quality.yml:51-57]().

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        A[python-tests.yml] --> B{build-ubuntu job};
        A --> C{build-windows job};
        D[python-quality.yml] --> E{check_code_quality job};
    end

    subgraph "build-ubuntu Matrix"
        B --> B1("Python 3.10, 3.15");
        B --> B2("Test Suites: api, transfer (hf_xet), transfer (no hf_xet), inference");
        B --> B3("Specialized: Python 3.10 + torch~=1.11, Python 3.12 + torch latest, Python 3.13 + gradio");
        B1 & B2 & B3 --> B_RUN[Run pytest with --reruns, --cov, --vcr-record=none];
        B_RUN --> B_UPLOAD[Upload coverage to Codecov];
    end

    subgraph "build-windows Matrix"
        C --> C1("Python 3.10, 3.15");
        C --> C2("Test Suites: api, transfer (hf_xet), transfer (no hf_xet), inference");
        C1 & C2 --> C_ENV[Set DISABLE_SYMLINKS_IN_WINDOWS_TESTS];
        C_ENV --> C_RUN[Run pytest with --reruns, --cov, --vcr-record=none];
    end

    subgraph "check_code_quality"
        E --> E1[ruff check/format];
        E --> E2[check_inference_input_params.py];
        E --> E3[check_static_imports.py];
        E --> E4[check_all_variable.py];
        E --> E5[generate_async_inference_client.py];
        E --> E6[generate_cli_reference.py];
        E --> E7[generate_inference_types.py];
        E --> E8[check_task_parameters.py];
        E --> E9[ty check src];
        E --> E10[mypy src];
    end
```
**Diagram: CI Test Matrices and Quality Checks**

Sources: [python-tests.yml](), [python-quality.yml]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/build_documentation.yaml](.github/workflows/build_documentation.yaml)
- [.github/workflows/build_pr_documentation.yaml](.github/workflows/build_pr_documentation.yaml)
- [.github/workflows/close-unscoped-community-prs.yml](.github/workflows/close-unscoped-community-prs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/style-bot-action.yml](.github/workflows/style-bot-action.yml)
- [.github/workflows/style-bot.yml](.github/workflows/style-bot.yml)
- [.github/workflows/trufflehog.yml](.github/workflows/trufflehog.yml)
- [.github/workflows/update-inference-types.yaml](.github/workflows/update-inference-types.yaml)
- [.github/workflows/upload_pr_documentation.yaml](.github/workflows/upload_pr_documentation.yaml)
- [.opencode/skills/hf-release-notes/SKILL.md](.opencode/skills/hf-release-notes/SKILL.md)
- [.opencode/skills/hf-release-notes/SLACK.md](.opencode/skills/hf-release-notes/SLACK.md)
- [.opencode/skills/hf-release-notes/VALIDATE.md](.opencode/skills/hf-release-notes/VALIDATE.md)
- [.opencode/skills/hf-release-notes/references/release-notes-template.md](.opencode/skills/hf-release-notes/references/release-notes-template.md)
- [.opencode/skills/hf-release-notes/references/sections.md](.opencode/skills/hf-release-notes/references/sections.md)
- [.opencode/skills/hf-release-notes/references/slack-post-template.md](.opencode/skills/hf-release-notes/references/slack-post-template.md)
- [utils/release_notes/__init__.py](utils/release_notes/__init__.py)
- [utils/release_notes/fetch_prs.py](utils/release_notes/fetch_prs.py)
- [utils/release_notes/generate_release_notes.py](utils/release_notes/generate_release_notes.py)
- [utils/release_notes/generate_slack_message.py](utils/release_notes/generate_slack_message.py)
- [utils/release_notes/opencode.py](utils/release_notes/opencode.py)
- [utils/release_notes/validate_notes.py](utils/release_notes/validate_notes.py)

</details>



This page details the Continuous Integration/Continuous Deployment (CI/CD) and release processes for the `huggingface_hub` library. It covers the various GitHub Actions workflows that ensure code quality, automate releases, manage documentation, and perform security checks.

## GitHub Actions Workflows Overview

The `huggingface_hub` repository leverages GitHub Actions for its CI/CD pipeline. These workflows automate various tasks, from code quality checks on pull requests to the full release lifecycle.

Here's a high-level overview of the key workflows:

*   **Release Workflow (`release.yml`)**: Manages the entire release process, including version bumping, PyPI publishing, GitHub release creation, AI-generated release notes, and downstream repository testing.
*   **Documentation Builds**: Workflows for building documentation for pull requests (`build_pr_documentation.yaml`, `upload_pr_documentation.yaml`) and main/release branches (`build_documentation.yaml`).
*   **Quality Checks**: Includes a style bot (`style-bot-action.yml`, `style-bot.yml`) for code formatting and linting, and security scanning with TruffleHog (`trufflehog.yml`).
*   **Automated Updates**: A workflow to keep inference types synchronized with `huggingface.js` (`update-inference-types.yaml`).
*   **Community PR Management**: A workflow to automatically close unscoped community pull requests (`close-unscoped-community-prs.yml`).

Sources:
- [.github/workflows/release.yml]()
- [.github/workflows/build_pr_documentation.yaml]()
- [.github/workflows/build_documentation.yaml]()
- [.github/workflows/upload_pr_documentation.yaml]()
- [.github/workflows/style-bot-action.yml]()
- [.github/workflows/style-bot.yml]()
- [.github/workflows/update-inference-types.yaml]()
- [.github/workflows/trufflehog.yml]()
- [.github/workflows/close-unscoped-community-prs.yml]()

## Release Workflow (`release.yml`)

The `release.yml` workflow is the central orchestrator for all `huggingface_hub` releases. It is triggered manually via `workflow_dispatch` and supports five types of releases: `minor-prerelease`, `minor-release`, `major-prerelease`, `major-release`, and `patch-release` [.github/workflows/release.yml:56-67]().

### Release Process Flow

The typical release process involves several stages, managed by distinct jobs within the workflow.

#### Release Workflow Diagram

```mermaid
graph TD
    A[Trigger workflow_dispatch] --> B{Release Type?};

    B -- "minor-prerelease" --> C1[prepare: Detect version, create branch, bump, commit, tag, push];
    B -- "major-prerelease" --> C1;
    B -- "patch-release" --> C1;

    B -- "minor-release" --> C2[prepare: Detect version, create branch, bump, commit, tag, push];
    B -- "major-release" --> C2;

    C1 --> D1[publish_prerelease: Build & Publish to PyPI (RC)];
    C2 --> D2[publish_release: Build & Publish to PyPI (Final)];

    D1 --> E1[release_notes: Generate AI Release Notes];
    D2 --> E1;

    E1 --> F1[create_github_release: Create/Update GitHub Release];
    F1 --> G1[slack_announce: Post to Slack];

    G1 --> H1[downstream_testing: Open PRs in downstream repos];
    G1 --> H2[sync_hf_cli_skill: Sync HF CLI skill];

    H1 --> I1[post_release_bump_main: Bump main to next dev version (for minor/major releases)];
    H2 --> I1[post_release_bump_main: Bump main to next dev version (for minor/major releases)];

    D1 --> J1[installers: Build & Upload Standalone Installers];
    D2 --> J1;
```

Sources:
- [.github/workflows/release.yml:73-1378]()

### Key Jobs and Their Responsibilities

1.  **`prepare`**:
    *   **Purpose**: Detects the target version, creates the release branch (e.g., `v1.6-release`), bumps the version in `src/huggingface_hub/__init__.py`, commits the changes, creates a Git tag, and pushes the branch and tag [.github/workflows/release.yml:74-76]().
    *   **Implementation Details**:
        *   Uses a GitHub App token (`huggingface-hub-bot`) for pushing to ensure downstream workflows (like documentation builds) are triggered [.github/workflows/release.yml:94-105]().
        *   Determines the `DEV_VERSION` from `__init__.py` and calculates the `BASE_VERSION` based on the `release_type` input [.github/workflows/release.yml:119-129]().
        *   Handles version bumping logic for major, minor, and patch releases, including prerelease suffixes (e.g., `.rc0`) [lines 131-250]().
        *   Creates the release branch if it doesn't exist and pushes the version bump commit and tag [lines 252-300]().
    *   **Outputs**: `version`, `tag`, `branch`, `is_prerelease`, `since_tag`, `bump_type`, `message_ts` (for Slack) [lines 81-88]().

2.  **`publish_prerelease` / `publish_release`**:
    *   **Purpose**: Builds the `huggingface_hub` and `hf` packages and publishes them to PyPI. `publish_prerelease` is for release candidates, and `publish_release` is for final versions.
    *   **Implementation Details**:
        *   Runs in the `pypi` GitHub Environment, which typically requires reviewers [lines 32-34]().
        *   Uses Trusted Publishing (OIDC) for PyPI authentication, eliminating the need for stored PyPI tokens [lines 32-34]().
        *   Builds source and wheel distributions using `python -m build` [lines 360-361, 409-410]().
        *   Publishes to PyPI using `twine upload --repository pypi` [lines 365-366, 414-415]().

3.  **`release_notes`**:
    *   **Purpose**: Generates release notes and a Slack announcement message using AI (OpenCode skills).
    *   **Implementation Details**:
        *   Uses `utils/release_notes/generate_release_notes.py` to fetch PRs merged since the last tag and generate release notes [lines 450-451]().
        *   Leverages `utils/release_notes/generate_slack_message.py` to summarize the release notes into a Slack-formatted message [lines 456-457]().
        *   Requires `RELEASE_NOTES_HF_TOKEN` and `RELEASE_NOTES_MODEL` (repository variable) [lines 38-39, 48]().
        *   The `generate_release_notes.py` script orchestrates the process:
            1.  Calls `fetch_prs_since_tag` to get PRs [utils/release_notes/generate_release_notes.py:174]().
            2.  Invokes the `hf-release-notes` OpenCode skill to generate the initial draft [utils/release_notes/generate_release_notes.py:190]().
            3.  Validates the generated notes and iteratively fixes them using the OpenCode skill if PRs are missing or extra [utils/release_notes/generate_release_notes.py:202-229]().
        *   The `generate_slack_message.py` script:
            1.  Reads the generated release notes [utils/release_notes/generate_slack_message.py:128-133]().
            2.  Invokes the `hf-release-notes:slack` OpenCode skill to summarize [utils/release_notes/generate_slack_message.py:146-149]().
            3.  Appends a "Ping" section with CI links for downstream testing [utils/release_notes/generate_slack_message.py:157-158]().

4.  **`create_github_release`**:
    *   **Purpose**: Creates a new draft GitHub release or updates an existing one.
    *   **Implementation Details**:
        *   Uses `gh release create` or `gh release edit` commands [lines 500-501, 510-511]().
        *   Attaches the generated release notes and marks the release as a prerelease if applicable [lines 500-501, 510-511]().
        *   Only minor and major releases are marked as "latest release" on GitHub [lines 22-24]().

5.  **`slack_announce`**:
    *   **Purpose**: Posts the generated Slack announcement message to a designated Slack channel.
    *   **Implementation Details**:
        *   Uses the `slackapi/slack-github-action` to post the message [lines 538-540]().
        *   Requires `SLACK_BOT_TOKEN` (secret) and `SLACK_CHANNEL_ID` (repository variable) [lines 44, 47]().

6.  **`downstream_testing`**:
    *   **Purpose**: Opens pull requests in downstream repositories (e.g., `transformers`, `datasets`, `diffusers`) to test the new release candidate.
    *   **Implementation Details**:
        *   Uses a GitHub App token to create branches and PRs in other repositories [lines 565-570]().
        *   The `HUGGINGFACE_HUB_AUTOMATIC_RC_TESTING` secret controls this behavior [line 37]().

7.  **`sync_hf_cli_skill`**:
    *   **Purpose**: Synchronizes the `hf` CLI skill to the `huggingface/skills` repository.
    *   **Implementation Details**:
        *   Uses a dedicated GitHub App token (`APP_ID_HUB_SKILLS_REPO`, `APP_SECRET_PREM_HUB_SKILLS_REPO`) to interact with the skills repository [lines 600-605]().
        *   Creates a PR to update the skill [lines 620-621]().

8.  **`installers`**:
    *   **Purpose**: Builds and uploads standalone installers for the `hf` CLI.
    *   **Implementation Details**:
        *   Builds installers for Linux, macOS, and Windows [lines 640-642]().
        *   Uploads them to the `huggingface/releases` bucket using `RELEASE_BUCKET_HF_TOKEN` [lines 650-651]().

9.  **`post_release_bump_main`**:
    *   **Purpose**: After a successful minor or major release, this job bumps the `main` branch to the next development version (e.g., `1.7.0.dev0`).
    *   **Implementation Details**:
        *   Only runs for `minor-release` and `major-release` types [line 670]().
        *   Creates a PR to update `__init__.py` on `main` [lines 680-681]().

Sources:
- [.github/workflows/release.yml:1-1378]()
- [utils/release_notes/generate_release_notes.py:1-337]()
- [utils/release_notes/generate_slack_message.py:1-223]()

## Documentation Builds

The documentation for `huggingface_hub` is built and deployed using several GitHub Actions workflows that integrate with the `huggingface/doc-builder` repository.

### Pull Request Documentation

*   **`build_pr_documentation.yaml`**: Triggered on `pull_request` events. It uses the `huggingface/doc-builder/.github/workflows/build_pr_documentation.yml` reusable workflow to build documentation for the specific PR branch [build_pr_documentation.yaml:1-17]().
*   **`upload_pr_documentation.yaml`**: Triggered when `build_pr_documentation.yaml` completes. It uses `huggingface/doc-builder/.github/workflows/upload_pr_documentation.yml` to upload the built documentation and add a comment to the PR with a link to the preview [upload_pr_documentation.yaml:1-17]().

### Main and Release Branch Documentation

*   **`build_documentation.yaml`**: Triggered on `push` events to `main`, `doc-builder*` branches, and `v*-release` branches. It uses `huggingface/doc-builder/.github/workflows/build_main_documentation.yml` to build and publish the official documentation [build_documentation.yaml:1-18](). This ensures that documentation is always up-to-date for the main development line and for each released version.

Sources:
- [.github/workflows/build_pr_documentation.yaml:1-17]()
- [.github/workflows/upload_pr_documentation.yaml:1-17]()
- [.github/workflows/build_documentation.yaml:1-18]()

## Quality Checks

### Style Bot

The `style-bot-action.yml` workflow provides a reusable action for enforcing code style and quality. It is typically triggered by a comment on a pull request (e.g., `@bot /style`).

*   **`style-bot-action.yml`**:
    *   **Trigger**: `workflow_call` [style-bot-action.yml:11-12]().
    *   **Permissions Check**: The `check-permissions` job verifies if the user who triggered the bot has write access to the repository [style-bot-action.yml:38-65](). This prevents unauthorized users from running potentially untrusted code.
    *   **Execution**: The `run-style-bot` job checks out the PR branch, verifies the SHA, and then runs the specified style command (`make style`, `make quality`, or both) [style-bot-action.yml:67-387]().
    *   **Commit and Push**: If changes are made by the style command, the bot commits them to the PR branch and pushes them [style-bot-action.yml:340-370]().
*   **`style-bot.yml`**: This workflow is the caller for `style-bot-action.yml`. It listens for `issue_comment` events and calls the reusable action with specific inputs and secrets [style-bot.yml:1-20]().

Sources:
- [.github/workflows/style-bot-action.yml:1-386]()
- [.github/workflows/style-bot.yml:1-19]()

### TruffleHog Secret Scanning

The `trufflehog.yml` workflow is responsible for scanning the repository for leaked secrets.

*   **Trigger**: `push` events [trufflehog.yml:1-2]().
*   **Job**: The `trufflehog` job checks out the code and then runs the `trufflesecurity/trufflehog` action [trufflehog.yml:9-21]().
*   **Configuration**: It uses `extra_args: --results=verified,unknown` to report both verified and unknown secrets [trufflehog.yml:21]().

Sources:
- [.github/workflows/trufflehog.yml:1-21]()

## Automated Updates

### Update Inference Types

The `update-inference-types.yaml` workflow automates the synchronization of inference types from the `huggingface.js` repository.

*   **Trigger**: `workflow_dispatch` (manual) or `schedule` (daily at 3 AM UTC) [update-inference-types.yaml:4-7]().
*   **Process**:
    1.  **Checkout Repositories**: Checks out both `huggingface/huggingface_hub` and `huggingface/huggingface.js` [update-inference-types.yaml:21-24, 37-40]().
    2.  **Setup Environments**: Sets up Python for `huggingface_hub` and Node.js/pnpm for `huggingface.js` [update-inference-types.yaml:25-34, 41-50]().
    3.  **Generate Specs**: Runs `pnpm run inference-codegen` in the `huggingface.js/packages/tasks-gen` directory to generate Python types [update-inference-types.yaml:53-54]().
    4.  **Copy Types**: Copies the generated Python types to `src/huggingface_hub/inference/_generated/types` [update-inference-types.yaml:57-58]().
    5.  **Exclude Chat Completion Types**: Explicitly checks out `chat_completion.py` to prevent it from being auto-generated, as it's now manually maintained [update-inference-types.yaml:60-61]().
    6.  **Post-process**: Runs `make inference_update` and `make style` to clean up and format the generated code [update-inference-types.yaml:64-67]().
    7.  **Create Pull Request**: Uses `peter-evans/create-pull-request` to create or update a pull request with the changes, assigning reviewers and labels [update-inference-types.yaml:74-105]().

Sources:
- [.github/workflows/update-inference-types.yaml:1-104]()

## Community PR Management

### Close Unscoped Community PRs

The `close-unscoped-community-prs.yml` workflow enforces the "open an issue first" policy for community contributions.

*   **Trigger**: Currently disabled for `pull_request_target` events, but can be triggered manually via `workflow_dispatch` for a specific PR number [close-unscoped-community-prs.yml:15-27]().
*   **Purpose**: Automatically closes pull requests from external contributors (without write access) if they do not link to an issue that a maintainer has already replied to [close-unscoped-community-prs.yml:1-4]().
*   **Implementation Details**:
    *   Uses `pull_request_target` to allow writing comments and closing PRs from forks, but does not check out untrusted code [close-unscoped-community-prs.yml:6-7]().
    *   The `check-scoped-issue` job performs the logic:
        *   Skips PRs that are already closed, opened by bots, or opened by users with write access/maintainers [close-unscoped-community-prs.yml:67-77]().
        *   Checks if a maintainer has already engaged with the PR [close-unscoped-community-prs.yml:87-92]().
        *   Parses the PR title and body for issue references (e.g., `#123`, issue URLs) [close-unscoped-community-prs.yml:99-109]().
        *   For each referenced issue, it checks if a maintainer has commented on it [close-unscoped-community-prs.yml:129-134]().
        *   If no such issue is found, it comments on the PR and closes it (unless `dry_run` is true) [close-unscoped-community-prs.yml:136-174]().

Sources:
- [.github/workflows/close-unscoped-community-prs.yml:1-173]()

---

# Page: Documentation and Translations

# Documentation and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/i18n.md](.github/ISSUE_TEMPLATE/i18n.md)
- [docs/README.md](docs/README.md)
- [docs/TRANSLATING.md](docs/TRANSLATING.md)
- [docs/source/cn/_toctree.yml](docs/source/cn/_toctree.yml)
- [docs/source/cn/guides/collections.md](docs/source/cn/guides/collections.md)
- [docs/source/cn/guides/community.md](docs/source/cn/guides/community.md)
- [docs/source/cn/guides/hf_file_system.md](docs/source/cn/guides/hf_file_system.md)
- [docs/source/cn/guides/overview.md](docs/source/cn/guides/overview.md)
- [docs/source/en/_redirects.yml](docs/source/en/_redirects.yml)
- [docs/source/hi/_toctree.yml](docs/source/hi/_toctree.yml)
- [docs/source/hi/guides/download.md](docs/source/hi/guides/download.md)
- [docs/source/hi/guides/overview.md](docs/source/hi/guides/overview.md)
- [docs/source/hi/guides/repository.md](docs/source/hi/guides/repository.md)
- [docs/source/hi/guides/search.md](docs/source/hi/guides/search.md)
- [docs/source/ko/_toctree.yml](docs/source/ko/_toctree.yml)
- [docs/source/ko/guides/collections.md](docs/source/ko/guides/collections.md)
- [docs/source/ko/guides/integrations.md](docs/source/ko/guides/integrations.md)
- [docs/source/ko/guides/manage-cache.md](docs/source/ko/guides/manage-cache.md)
- [docs/source/ko/package_reference/cards.md](docs/source/ko/package_reference/cards.md)
- [docs/source/ko/package_reference/community.md](docs/source/ko/package_reference/community.md)
- [docs/source/ko/package_reference/hf_file_system.md](docs/source/ko/package_reference/hf_file_system.md)
- [docs/source/ko/package_reference/webhooks_server.md](docs/source/ko/package_reference/webhooks_server.md)
- [docs/source/or/_toctree.yml](docs/source/or/_toctree.yml)
- [docs/source/or/index.md](docs/source/or/index.md)
- [docs/source/or/installation.md](docs/source/or/installation.md)
- [docs/source/or/quick-start.md](docs/source/or/quick-start.md)
- [docs/source/ta/_toctree.yml](docs/source/ta/_toctree.yml)
- [docs/source/ta/index.md](docs/source/ta/index.md)
- [docs/source/ta/installation.md](docs/source/ta/installation.md)
- [i18n/README_cn.md](i18n/README_cn.md)
- [i18n/README_de.md](i18n/README_de.md)
- [i18n/README_fr.md](i18n/README_fr.md)
- [i18n/README_hi.md](i18n/README_hi.md)
- [i18n/README_kn.md](i18n/README_kn.md)
- [i18n/README_ko.md](i18n/README_ko.md)
- [tests/test_generate_cli_reference.py](tests/test_generate_cli_reference.py)
- [utils/generate_cli_reference.py](utils/generate_cli_reference.py)

</details>



This page details the structure and workflow for managing the `huggingface_hub` library's documentation and its translations. It covers the `docs/source` directory layout, the role of `_toctree.yml` files, handling redirects, using `doc-builder`, the translation process, and the generation of the CLI reference.

## Documentation Structure

The documentation source files are located in the `docs/source` directory. This directory is organized by language, with each language having its own subdirectory (e.g., `en/`, `ko/`, `cn/`).

```
docs/
└── source/
    ├── en/                  # English documentation
    │   ├── _toctree.yml     # Table of contents for English
    │   ├── _redirects.yml   # Redirects for English pages
    │   ├── index.md
    │   ├── quick-start.md
    │   └── ...
    ├── ko/                  # Korean documentation
    │   ├── _toctree.yml     # Table of contents for Korean
    │   ├── index.md
    │   └── ...
    ├── cn/                  # Chinese documentation
    │   ├── _toctree.yml     # Table of contents for Chinese
    │   ├── index.md
    │   └── ...
    └── TRANSLATING.md       # Guide for translators
```

Each language subdirectory contains Markdown (`.md`) files for the actual content and a `_toctree.yml` file that defines the navigation structure.

Sources: [docs/source/ko/_toctree.yml](), [docs/source/hi/_toctree.yml](), [docs/source/cn/_toctree.yml]()

### `_toctree.yml` Files

The `_toctree.yml` files define the table of contents and navigation for each language's documentation. These YAML files specify the titles of sections and the local paths to the Markdown files within that section.

**Example `_toctree.yml` structure:**
```yaml
- title: "시작하기"
  sections:
    - local: index
      title: 홈
    - local: quick-start
      title: 둘러보기
    - local: installation
      title: 설치 방법
- title: "How-to 가이드"
  sections:
    - local: guides/overview
      title: 개요
    - local: guides/download
      title: 파일 다운로드하기
    - local: guides/upload
      title: 파일 업로드하기
    # ... more sections
```
[docs/source/ko/_toctree.yml:1-18]()

When adding a new documentation file, it must be linked in the appropriate `_toctree.yml` file by adding its filename (without the extension) to the desired section [docs/README.md:78-81]().

Sources: [docs/source/ko/_toctree.yml:1-80](), [docs/README.md:78-81]()

### Redirects

The `docs/source/en/_redirects.yml` file manages URL redirects for documentation pages. This is crucial when renaming or moving sections to ensure old links remain functional [docs/README.md:83-103](). Redirects help maintain a superior user experience by preventing broken links in external references (issues, forums, social media).

**Example `_redirects.yml` entries:**
```yaml
# Move "how-to" pages to the guides/ folder
how-to-cache: guides/manage-cache
how-to-discussions-and-pull-requests: guides/community
# ...
package_reference/inference_api: package_reference/inference_client
```
[docs/source/en/_redirects.yml:2-11]()

When renaming a section header or moving content, it's recommended to keep a map of moved sections at the end of the original document to preserve the original anchor [docs/README.md:83-103]().

Sources: [docs/source/en/_redirects.yml:1-20](), [docs/README.md:83-103]()

## Documentation Building with `doc-builder`

The `huggingface_hub` documentation is built using the `hf-doc-builder` tool. This tool converts Markdown source files into MDX files for rendering on the Hugging Face website.

### Setup

To build the documentation locally, first install the `huggingface_hub` project in editable mode and then install `hf-doc-builder` and `watchdog`:

```bash
pip install -e .
pip install git+https://github.com/huggingface/doc-builder@main
pip install watchdog
```
[docs/README.md:23-34]()

### Building

To generate the documentation, use the `doc-builder build` command:

```bash
doc-builder build huggingface_hub docs/source/en/ --build_dir ~/tmp/test-build
```
[docs/README.md:49-51]()
The `--build_dir` argument specifies a temporary folder where the generated MDX files will be placed.

### Previewing

To preview the documentation locally with live reloads, use the `doc-builder preview` command:

```bash
doc-builder preview huggingface_hub docs/source/en/
```
[docs/README.md:61-63]()
The documentation will be accessible at `http://localhost:5173`. Note that for new files, `_toctree.yml` must be updated and the preview command restarted [docs/README.md:69-73]().

Sources: [docs/README.md:17-73]()

## Translation Workflow

The translation process is guided by the `docs/TRANSLATING.md` file and involves creating language-specific directories and `_toctree.yml` files.

### Starting a New Translation

To start translating into a new language, an issue is typically opened using the `i18n.md` issue template [/.github/ISSUE_TEMPLATE/i18n.md:1-8](). This template outlines the steps:
1.  Translate files into the target language.
2.  Add translations to a new folder named `<languageCode>` within `docs/source` [/.github/ISSUE_TEMPLATE/i18n.md:23-24]().
3.  Register the translated files in `<languageCode>/_toctree.yml`, following the order of the English version [/.github/ISSUE_TEMPLATE/i18n.md:25-26]().
4.  If it's a brand new language, add it to the `languages` list in `.github/workflows/build_documentation.yaml` and `.github/workflows/build_pr_documentation.yaml` to ensure the docs are built [/.github/ISSUE_TEMPLATE/i18n.md:27-28]().
5.  Open a pull request and tag the relevant issue [/.github/ISSUE_TEMPLATE/i18n.md:29-30]().

### Translation Guidelines

Translators are encouraged to use an informal, gender-neutral tone [/.github/ISSUE_TEMPLATE/i18n.md:20-22](). The `i18n/` directory also contains translated `README.md` files for various languages, demonstrating the multilingual approach [i18n/README_cn.md:1-162](), [i18n/README_fr.md:1-150]().

### Translation Workflow Diagram

```mermaid
graph TD
    A[New Language Translation Request] --> B{Check for Existing Issue};
    B -- No --> C[Open i18n Issue with Template];
    C --> D[Create docs/source/<langCode>/ Directory];
    D --> E[Translate Markdown Files];
    E --> F[Update docs/source/<langCode>/_toctree.yml];
    F --> G{Is <langCode> New?};
    G -- Yes --> H[Update build_documentation.yaml];
    H --> I[Update build_pr_documentation.yaml];
    G -- No --> J[Open Pull Request];
    I --> J;
    J --> K[Review and Merge];
```
**Diagram: Translation Workflow**

Sources: [/.github/ISSUE_TEMPLATE/i18n.md:1-60](), [i18n/README_cn.md:1-162](), [i18n/README_fr.md:1-150]()

## Generated CLI Reference

The CLI reference documentation for the `hf` command-line tool is automatically generated. This ensures that the documentation stays in sync with the actual CLI implementation.

### Generation Script

The `utils/generate_cli_reference.py` script is responsible for generating the `docs/source/en/package_reference/cli.md` file [utils/generate_cli_reference.py:10](). It uses `click`'s introspection capabilities to extract help messages, usage patterns, arguments, options, and subcommands.

The `get_docs_for_click` function recursively traverses the `click.Command` object tree to build the Markdown content [utils/generate_cli_reference.py:23-77]().

### Normalization of Command Aliases

The generated output from `click` might include pipe-separated aliases (e.g., `list | ls`). The `_normalize_command_aliases` function post-processes this output to present aliases in a more readable format, such as `* `cmd`: Desc [alias: alias]` for command lists and stripping aliases from section headers and usage examples [utils/generate_cli_reference.py:108-138](). This function handles complex cases like nested aliases and ensures that only the leaf command's aliases are annotated in the description [utils/generate_cli_reference.py:140-168]().

### CLI Reference Generation Diagram

```mermaid
graph TD
    A["hf" CLI Application (click.Group)] --> B[utils/generate_cli_reference.py];
    B --> C[get_docs_for_click(obj, ctx)];
    C -- Recursively calls --> C;
    C -- Extracts --> D[Command Name];
    C -- Extracts --> E[Help Text];
    C -- Extracts --> F[Usage Pieces];
    C -- Extracts --> G[Arguments];
    C -- Extracts --> H[Options];
    C -- Extracts --> I[Subcommands];
    C -- Raw Markdown --> J[_normalize_command_aliases(content)];
    J -- Formatted Markdown --> K[docs/source/en/package_reference/cli.md];
```
**Diagram: CLI Reference Generation Process**

Sources: [utils/generate_cli_reference.py:1-290](), [tests/test_generate_cli_reference.py:1-59]()

---

# Page: Migration and Deprecations

# Migration and Deprecations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/concepts/migration.md](docs/source/en/concepts/migration.md)
- [src/huggingface_hub/utils/_deprecation.py](src/huggingface_hub/utils/_deprecation.py)
- [tests/test_utils_deprecation.py](tests/test_utils_deprecation.py)

</details>



This page provides a guide for migrating code between major versions of the `huggingface_hub` library, details the deprecation policy, and explains the helpers used for managing legacy signature compatibility.

## Migration to `huggingface_hub` v1.0

The v1.0 release of `huggingface_hub` introduces several breaking changes and improvements aimed at API stability and robustness. This section outlines the key changes and provides guidance for updating existing code.

Sources: [docs/source/en/concepts/migration.md:1-6]()

### Python 3.9+ Requirement

`huggingface_hub` now requires Python 3.9 or higher. Python 3.8 is no longer supported.

Sources: [docs/source/en/concepts/migration.md:7-10]()

### HTTPX Migration

The library has transitioned from `requests` to `httpx` for all HTTP requests. This change enhances performance and provides unified support for synchronous and asynchronous operations. Consequently, `requests` and `aiohttp` are no longer dependencies.

Sources: [docs/source/en/concepts/migration.md:11-15]()

#### Breaking Changes due to HTTPX

The migration to `httpx` introduces several breaking changes:

*   **Proxy Configuration**: Per-method proxy configurations are no longer supported. Proxies must be set globally using `HTTP_PROXY` and `HTTPS_PROXY` environment variables.
*   **Custom HTTP Backend**: The `configure_http_backend` function has been removed. Use `set_client_factory` and `set_async_client_factory` to configure HTTP clients.
*   **Error Handling**: HTTP errors now inherit from `httpx.HTTPError` instead of `requests.HTTPError`. It is recommended to catch `HfHubHTTPError` (from `huggingface_hub.utils`), which is compatible with both v0.x and v1.x.
*   **SSLError**: `httpx` does not have a specific `SSLError`; it is now a generic `httpx.ConnectError`.
*   **`LocalEntryNotFoundError`**: This error no longer inherits from `HTTPError`. A new `EntryNotFoundError` is introduced, which is inherited by `LocalEntryNotFoundError` (for local cache misses) and `RemoteEntryNotFoundError` (for remote repository misses). Only `RemoteEntryNotFoundError` inherits from `HTTPError`.
*   **`InferenceClient`**: Can now be used as a context manager, which is particularly useful for streaming operations to ensure proper connection closure.
*   **`AsyncInferenceClient`**: The `trust_env` parameter has been removed from its constructor. `httpx` trusts environment variables by default. To explicitly distrust them, configure via `set_async_client_factory`.

For more details, refer to [PR #3328](https://github.com/huggingface/huggingface_hub/pull/3328).

Sources: [docs/source/en/concepts/migration.md:17-27]()

#### Why HTTPX?

The adoption of `httpx` provides several advantages:

*   **Thread Safety and Connection Reuse**: `httpx` is thread-safe, allowing safe client reuse across threads, reducing connection overhead.
*   **HTTP/2 Support**: Native HTTP/2 support improves efficiency for multiple requests to the same server, leading to lower latency.
*   **Unified Sync/Async API**: Provides consistent synchronous and asynchronous clients, eliminating behavioral discrepancies between `InferenceClient` and `AsyncInferenceClient`.
*   **Improved SSL Error Handling**: More graceful SSL error handling simplifies debugging.
*   **Future-Proof Architecture**: `httpx` is actively maintained and designed for modern Python, unlike `requests` which is in maintenance mode.
*   **Better Environment Variable Handling**: Consistent handling of environment variables across sync and async contexts.

Sources: [docs/source/en/concepts/migration.md:29-47]()

### `hf_transfer` Removal

With all repositories now Xet-enabled and `hf_xet` being the default for file transfers, support for the `hf_transfer` optional package has been removed. The `HF_HUB_ENABLE_HF_TRANSFER` environment variable is ignored. Users should use `HF_XET_HIGH_PERFORMANCE` instead.

Sources: [docs/source/en/concepts/migration.md:48-52]()

### `Repository` Class Removal

The `Repository` class, a thin wrapper around the `git` CLI, has been removed in v1.0. Users can still use `git` directly, but the recommended approach is to use the HTTP-based API provided by `HfApi` for better large file handling.

Here's a mapping from `Repository` methods to `HfApi` methods:

| `Repository` method                        | `HfApi` method                                        |
| :----------------------------------------- | :---------------------------------------------------- |
| `repo.clone_from`                          | `snapshot_download`                                   |
| `repo.git_add` + `git_commit` + `git_push` | `upload_file`, `upload_folder`, `create_commit`       |
| `repo.git_tag`                             | `create_tag`                                          |
| `repo.git_branch`                          | `create_branch`                                       |

Sources: [docs/source/en/concepts/migration.md:53-64]()

### `HfFolder` Class Removal

The `HfFolder` class, used for managing user access tokens, has been removed. Use `login` to save a token, `logout` to delete it, `whoami` to check the current user, and `get_token` to retrieve the token in scripts.

Sources: [docs/source/en/concepts/migration.md:65-69]()

### `InferenceApi` Class Removal

The `InferenceApi` class has been superseded. It is now recommended to use the `InferenceClient` class for interacting with the Inference API.

Sources: [docs/source/en/concepts/migration.md:70-73]()

### Other Deprecated Features

The following methods and parameters, previously deprecated with warnings in v0.x, have been removed in v1.0:

*   `constants.hf_cache_home`: Use `HF_HOME` instead.
*   `use_auth_token` parameter: Use `token` instead in all methods.
*   `get_token_permission` method.

Sources: [docs/source/en/concepts/migration.md:74-79]()

## Deprecation Helpers and Policy

The `huggingface_hub` library uses several decorators defined in `src/huggingface_hub/utils/_deprecation.py` to manage deprecations. These helpers ensure that users are warned about upcoming breaking changes, allowing them to adapt their code proactively.

### Deprecation Helper Overview

```mermaid
graph TD
    A["User Code"] --> B{{"Function/Method Call"}}
    B --> C{"@_deprecate_positional_args"}
    B --> D{"@_deprecate_arguments"}
    B --> E{"@_deprecate_method"}

    C -- "Checks positional args" --> F["warnings.warn(FutureWarning)"]
    D -- "Checks deprecated kwargs" --> F
    E -- "Warns about method usage" --> F

    F --> G["Original Function/Method"]
```
**Diagram: Deprecation Helper Flow**

Sources: [src/huggingface_hub/utils/_deprecation.py:1-136]()

### `_deprecate_positional_args`

This decorator is used for functions or methods where arguments that were previously positional will become keyword-only in a future version. It issues a `FutureWarning` if such arguments are passed positionally.

**Implementation Details**:
The decorator inspects the function's signature to identify keyword-only arguments. If more positional arguments are provided than there are `POSITIONAL_OR_KEYWORD` parameters, it assumes the excess are intended for keyword-only parameters and issues a warning. It then updates `kwargs` with these arguments before calling the original function.

```python
# Example usage
from huggingface_hub.utils._deprecation import _deprecate_positional_args

@_deprecate_positional_args(version="1.0.0")
def my_function(a, *, b="default_b", c="default_c"):
    print(f"a={a}, b={b}, c={c}")

# This will trigger a warning
my_function("value_a", "value_b", "value_c")
```

Sources: [src/huggingface_hub/utils/_deprecation.py:7-49](), [tests/test_utils_deprecation.py:13-32]()

### `_deprecate_arguments`

This decorator warns users when they use specific arguments that are marked for deprecation. It can be configured with a custom warning message.

**Implementation Details**:
It checks both positional and keyword arguments passed to the function. If an argument listed in `deprecated_args` is used and its value is not its default, a `FutureWarning` is issued.

```python
# Example usage
from huggingface_hub.utils._deprecation import _deprecate_arguments

@_deprecate_arguments(version="1.0.0", deprecated_args={"old_param"}, custom_message="Use 'new_param' instead.")
def my_function(param_a, old_param="default_old"):
    print(f"param_a={param_a}, old_param={old_param}")

# This will trigger a warning
my_function("value_a", old_param="deprecated_value")
```

Sources: [src/huggingface_hub/utils/_deprecation.py:52-105](), [tests/test_utils_deprecation.py:34-110]()

### `_deprecate_method`

This decorator is used to mark an entire method or function as deprecated. It issues a `FutureWarning` whenever the decorated method is called.

**Implementation Details**:
It constructs a warning message indicating the method's name, module, and the version from which it will be removed. A custom message can also be appended.

```python
# Example usage
from huggingface_hub.utils._deprecation import _deprecate_method

@_deprecate_method(version="1.0.0", message="This method is no longer recommended.")
def old_method():
    print("Calling old method.")

# This will trigger a warning
old_method()
```

Sources: [src/huggingface_hub/utils/_deprecation.py:108-136](), [tests/test_utils_deprecation.py:112-126]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/buckets.md](docs/source/en/guides/buckets.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/_buckets.py](src/huggingface_hub/_buckets.py)
- [src/huggingface_hub/_snapshot_download.py](src/huggingface_hub/_snapshot_download.py)
- [src/huggingface_hub/cli/_cp.py](src/huggingface_hub/cli/_cp.py)
- [src/huggingface_hub/cli/buckets.py](src/huggingface_hub/cli/buckets.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/file_download.py](src/huggingface_hub/file_download.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [src/huggingface_hub/inference/_providers/__init__.py](src/huggingface_hub/inference/_providers/__init__.py)
- [src/huggingface_hub/inference/_providers/_common.py](src/huggingface_hub/inference/_providers/_common.py)
- [src/huggingface_hub/inference/_providers/deepinfra.py](src/huggingface_hub/inference/_providers/deepinfra.py)
- [src/huggingface_hub/inference/_providers/fal_ai.py](src/huggingface_hub/inference/_providers/fal_ai.py)
- [src/huggingface_hub/inference/_providers/hf_inference.py](src/huggingface_hub/inference/_providers/hf_inference.py)
- [src/huggingface_hub/inference/_providers/novita.py](src/huggingface_hub/inference/_providers/novita.py)
- [src/huggingface_hub/inference/_providers/replicate.py](src/huggingface_hub/inference/_providers/replicate.py)
- [src/huggingface_hub/inference/_providers/together.py](src/huggingface_hub/inference/_providers/together.py)
- [src/huggingface_hub/utils/_xet.py](src/huggingface_hub/utils/_xet.py)
- [tests/test_buckets.py](tests/test_buckets.py)
- [tests/test_buckets_cli.py](tests/test_buckets_cli.py)
- [tests/test_copy_files.py](tests/test_copy_files.py)
- [tests/test_file_download.py](tests/test_file_download.py)
- [tests/test_hf_api.py](tests/test_hf_api.py)
- [tests/test_inference_providers.py](tests/test_inference_providers.py)
- [tests/test_snapshot_download.py](tests/test_snapshot_download.py)
- [tests/test_xet_download.py](tests/test_xet_download.py)
- [tests/test_xet_upload.py](tests/test_xet_upload.py)
- [tests/test_xet_utils.py](tests/test_xet_utils.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used within the `huggingface_hub` library. It aims to clarify concepts related to repository management, file handling, caching, and the inference client, with pointers to relevant code for deeper understanding.

## repo_type

`repo_type` is a string literal used to categorize repositories on the Hugging Face Hub. It can be `"model"`, `"dataset"`, or `"space"`. This categorization helps in routing requests to the correct API endpoints and applying specific logic based on the type of content stored.

**Possible values:**
*   `"model"`: For model repositories.
*   `"dataset"`: For dataset repositories.
*   `"space"`: For Space repositories (interactive demos).
*   `"kernel"`: For kernel repositories (used internally for some compute environments).

The `REPO_TYPES` constant defines the allowed values [src/huggingface_hub/constants.py:119-119](). The `REPO_TYPES_URL_PREFIXES` dictionary maps these types to their respective URL prefixes [src/huggingface_hub/constants.py:123-127]().

**Usage Example:**
When calling `HfApi.create_repo()` or `snapshot_download()`, `repo_type` is an argument to specify the type of repository being interacted with.

Sources:
*   [src/huggingface_hub/constants.py:119-127]()
*   [src/huggingface_hub/hf_api.py:160-160]()
*   [src/huggingface_hub/_snapshot_download.py:163-164]()

## revision

A `revision` refers to a specific point in the version history of a repository. It can be a branch name (e.g., `"main"`, `"dev"`), a tag (e.g., `"v1.0.0"`), or a full Git commit hash (e.g., `"a1b2c3d4e5f6..."`). When interacting with repository files, specifying a revision ensures that a consistent version of the files is accessed.

The `DEFAULT_REVISION` is `"main"` [src/huggingface_hub/constants.py:60-60](). The `REGEX_COMMIT_OID` is used to identify commit hashes [src/huggingface_hub/constants.py:61-61]().

The `ResolvedRevision` class [src/huggingface_hub/_revision.py](), imported in `hf_api.py` [src/huggingface_hub/hf_api.py:66-66]() and `file_download.py` [src/huggingface_hub/file_download.py:20-20](), encapsulates a resolved revision, often including the full commit hash.

**Usage Example:**
When downloading a file using `hf_hub_download()`, the `revision` argument specifies which version of the file to retrieve [src/huggingface_hub/file_download.py:154-154]().

Sources:
*   [src/huggingface_hub/constants.py:60-61]()
*   [src/huggingface_hub/hf_api.py:66-66]()
*   [src/huggingface_hub/file_download.py:20-20]()
*   [src/huggingface_hub/file_download.py:154-154]()
*   [src/huggingface_hub/_snapshot_download.py:166-167]()
*   [tests/test_hf_api.py:137-137]()
*   [tests/test_snapshot_download.py:111-111]()

## LFS (Large File Storage)

LFS refers to Git Large File Storage, an open-source Git extension for versioning large files. Instead of storing large files directly in the Git repository, LFS stores pointers to the files in Git, while the actual file content is stored on a remote LFS server.

The `huggingface_hub` library integrates with LFS to handle large files on the Hub. When a file is identified as an LFS file, its metadata (like `oid` and `size`) is stored in the `lfs` field of `RepoFile` objects [tests/test_snapshot_download.py:34-34](). The actual content is downloaded separately.

Sources:
*   [tests/test_snapshot_download.py:34-34]()

## Xet

Xet is a specialized storage backend used by Hugging Face for efficient handling of very large files and datasets, particularly those with many small changes or large numbers of files. It's designed to be more performant than Git LFS for certain use cases.

The `huggingface_hub` library provides integration with Xet, allowing users to upload and download files stored using this technology. The `XetFileData` dataclass [src/huggingface_hub/file_download.py:178-178]() holds Xet-specific information for a file. The `is_xet_available()` utility function checks if the `hf_xet` package is installed [src/huggingface_hub/utils/_runtime.py]().

When Xet is enabled, the library can leverage its capabilities for faster transfers. The `snapshot_download` function, for instance, can skip per-file HEAD calls for Xet files because their metadata is rebuilt from the tree listing [tests/test_snapshot_download.py:148-154]().

Sources:
*   [src/huggingface_hub/file_download.py:178-178]()
*   [src/huggingface_hub/utils/_runtime.py]()
*   [tests/test_snapshot_download.py:148-154]()
*   [tests/test_file_download.py:74-74]()

## blobs/snapshots/refs

These terms relate to how files and repository states are managed and cached locally by `huggingface_hub`.

*   **Blobs**: In Git terminology, a "blob" refers to the content of a file. In the context of the Hub's cache, "blobs" are the actual file contents stored in the cache.
*   **Snapshots**: A "snapshot" represents the state of a repository at a particular `revision`. When `snapshot_download()` is called, it downloads all files for a given revision and stores them in a snapshot folder within the cache. This folder's name typically includes the commit hash of the revision [tests/test_snapshot_download.py:125-125]().
*   **Refs**: "Refs" (references) are symbolic names that point to specific commits, such as branch names (`main`, `dev`) or tags (`v1.0.0`). The cache stores information about which commit hash a particular ref resolves to.

The `_tree_cache` module [src/huggingface_hub/_tree_cache.py]() is responsible for managing the cached repository tree information, including snapshots. The `read_tree_cache()` function [src/huggingface_hub/_tree_cache.py:10-10]() is used to retrieve cached tree entries.

Sources:
*   [src/huggingface_hub/_tree_cache.py:10-10]()
*   [tests/test_snapshot_download.py:125-125]()

## CardData (ModelCardData, DatasetCardData, SpaceCardData)

`CardData` refers to dataclasses that represent the structured metadata found in `README.md` files (also known as "Repo Cards") on the Hugging Face Hub. These dataclasses provide a programmatic way to access and manipulate the metadata for models, datasets, and Spaces.

*   `ModelCardData` [src/huggingface_hub/repocard_data.py]() is used for model repositories.
*   `DatasetCardData` [src/huggingface_hub/repocard_data.py]() is used for dataset repositories.
*   `SpaceCardData` [src/huggingface_hub/repocard_data.py]() is used for Space repositories.

These dataclasses are imported and used by `HfApi` [src/huggingface_hub/hf_api.py:101-101]() to parse and serialize repository card metadata. They allow for validation and structured access to fields like `license`, `tags`, `model-index`, and `eval_results`.

Sources:
*   [src/huggingface_hub/hf_api.py:101-101]()
*   [src/huggingface_hub/repocard_data.py]()
*   [tests/test_hf_api.py:77-77]()

## model-index

The `model-index` is a specific section within a repository's `README.md` (Model Card) that provides structured information about the model's capabilities, evaluation results, and other key characteristics. It's typically represented as a YAML list of entries.

The `EvalResultEntry` dataclass [src/huggingface_hub/_eval_results.py]() and related functions like `parse_eval_result_entries()` [src/huggingface_hub/_eval_results.py]() are used to parse and manage the data within the `model-index` section. This allows for standardized reporting and comparison of model performance.

The `ExpandModelProperty_T` type includes `"model-index"` as a property that can be expanded when fetching model information [src/huggingface_hub/hf_api.py:178-178]().

Sources:
*   [src/huggingface_hub/hf_api.py:178-178]()
*   [src/huggingface_hub/_eval_results.py]()
*   [tests/test_hf_api.py:119-119]()

## provider helper

A `provider helper` (specifically `TaskProviderHelper`) is a class within the `inference` module that encapsulates the logic for interacting with a specific third-party inference provider (e.g., Cohere, DeepInfra, Replicate) for a given task. Each provider helper knows how to format requests, handle authentication, and parse responses for its respective provider and task.

The `TaskProviderHelper` class [src/huggingface_hub/inference/_providers/_common.py]() serves as the base for all provider-specific implementations. The `get_provider_helper()` function [src/huggingface_hub/inference/_providers/__init__.py]() is used to retrieve the appropriate helper based on the provider name and task.

**Diagram: Provider Helper Architecture**
```mermaid
graph TD
    A[InferenceClient] --> B{get_provider_helper(provider, task)}
    B --> C{Provider Registry (PROVIDERS)}
    C --> D[TaskProviderHelper (e.g., HFInferenceTask)]
    D -- "Formats requests" --> E[Third-Party Inference API]
    E -- "Returns responses" --> D
    D -- "Parses responses" --> A
```

Sources:
*   [src/huggingface_hub/inference/_providers/_common.py]()
*   [src/huggingface_hub/inference/_providers/__init__.py]()
*   [tests/test_inference_providers.py:11-11]()

## auto router

The `auto router` is a mechanism within the `inference` client that automatically selects the best available inference provider for a given task and model, based on factors like availability, cost, and performance. It abstracts away the complexity of choosing and configuring individual providers.

The `AutoRouterConversationalTask` class [src/huggingface_hub/inference/_providers/_common.py]() is an example of an auto-router implementation for conversational tasks. When `provider="auto"` is specified, the inference client uses this routing logic to determine which provider to use.

**Diagram: Auto Router Decision Flow**
```mermaid
graph TD
    A[InferenceClient Request] --> B{provider="auto"?}
    B -- Yes --> C[AutoRouterConversationalTask]
    C -- "Evaluates providers" --> D{Provider Selection Logic}
    D -- "Selects best provider" --> E[Specific TaskProviderHelper]
    B -- No --> E
    E --> F[Inference API Call]
```

Sources:
*   [src/huggingface_hub/inference/_providers/_common.py]()
*   [src/huggingface_hub/inference/_providers/__init__.py:96-96]()

## bucket

A `bucket` on the Hugging Face Hub refers to an object storage service, similar to Amazon S3, but integrated directly into the Hub ecosystem. Buckets are used for storing arbitrary files, often large datasets or artifacts, that might not fit well within a Git repository. They are backed by Xet storage.

The `huggingface_hub` library provides a dedicated API for interacting with buckets through the `HfApi` class. Key operations include `create_bucket()`, `delete_bucket()`, `bucket_info()`, `list_bucket_tree()`, and `batch_bucket_files()` [src/huggingface_hub/hf_api.py:226-227]().

The `BucketInfo`, `BucketFile`, and `BucketFolder` dataclasses [src/huggingface_hub/_buckets.py]() represent the metadata of buckets, files, and folders within a bucket, respectively. The `hf buckets` CLI command [src/huggingface_hub/cli/buckets.py]() provides command-line access to bucket operations.

Sources:
*   [src/huggingface_hub/hf_api.py:226-227]()
*   [src/huggingface_hub/_buckets.py]()
*   [src/huggingface_hub/cli/buckets.py]()
*   [tests/test_buckets.py:36-36]()

## job flavor

A `job flavor` refers to a specific hardware configuration or environment profile available for running jobs (e.g., training jobs, inference jobs) on the Hugging Face Hub's compute infrastructure. Flavors define parameters like CPU/GPU type, memory, and storage.

The `JobHardware` dataclass [src/huggingface_hub/_jobs_api.py]() represents a job flavor, containing details such as `accelerator`, `cpu`, `memory`, and `storage`. When creating or updating a job, users can specify a desired `job_flavor` to allocate appropriate resources.

Sources:
*   [src/huggingface_hub/_jobs_api.py]()
*   [src/huggingface_hub/__init__.py:90-90]()

## UV script

A `UV script` refers to a Python script that is executed within a `uv` environment on the Hugging Face Hub's compute infrastructure. `uv` is a fast Python package installer and resolver, used to manage dependencies efficiently.

When a job is created with a `uv` image (e.g., `DEFAULT_UV_IMAGE` [src/huggingface_hub/_jobs_api.py:52-52]()), the `UV script` is the entry point for the job's execution. The `_create_job_spec()` function [src/huggingface_hub/_jobs_api.py:62-62]() is responsible for building the job specification, which includes the script to be run.

Sources:
*   [src/huggingface_hub/_jobs_api.py:52-52]()
*   [src/huggingface_hub/_jobs_api.py:62-62]()

## dircache

`dircache` is a caching mechanism used by `HfFileSystem` to store directory listings (the contents of folders) from the Hugging Face Hub. This cache helps to speed up operations like `ls` (listing directory contents) by avoiding repeated API calls for frequently accessed directories.

The `_tree_cache` module [src/huggingface_hub/_tree_cache.py]() is involved in managing this cache. When `HfFileSystem` lists a directory, it first checks the `dircache` for the entry. If not found or stale, it fetches the listing from the Hub and updates the cache.

Sources:
*   [src/huggingface_hub/_tree_cache.py]()

## live-follow

`live-follow` refers to a feature, particularly relevant for Hub buckets, where changes to remote files are reflected locally in near real-time. This is achieved through Server-Sent Events (SSE) which allow the client to receive updates from the server without constantly polling.

For buckets, `live-follow` can be used to invalidate local caches when remote files are modified, ensuring that local copies are always up-to-date. This is crucial for collaborative workflows or applications that require fresh data.

Sources:
*   [docs/source/en/guides/buckets.md]()

## lazy loading

`lazy loading` is an optimization technique used in the `huggingface_hub` library to defer the import of modules and functions until they are actually needed. This significantly reduces the initial startup time of the library, as not all components are loaded into memory at once.

The `__init__.py` file [src/huggingface_hub/__init__.py:16-40]() implements lazy loading using a vendored `lazy_loader` mechanism. It defines a `_SUBMOD_ATTRS` dictionary [src/huggingface_hub/__init__.py:54-54]() that maps submodules to the attributes (classes, functions) they expose. When an attribute is accessed for the first time, its corresponding module is dynamically imported.

**Diagram: Lazy Loading Mechanism**
```mermaid
graph TD
    A["from huggingface_hub import HfApi"] --> B{Is HfApi already loaded?}
    B -- No --> C["__init__.py: _SUBMOD_ATTRS lookup for HfApi"]
    C --> D["Dynamically import hf_api module"]
    D --> E["Attach HfApi to huggingface_hub namespace"]
    E --> F[HfApi is now available]
    B -- Yes --> F
```

Sources:
*   [src/huggingface_hub/__init__.py:16-40]()
*   [src/huggingface_hub/__init__.py:54-54]()