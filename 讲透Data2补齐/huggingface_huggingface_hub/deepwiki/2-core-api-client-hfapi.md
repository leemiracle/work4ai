<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 2 Core API Client (HfApi) · fetched 2026-11-22 -->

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

