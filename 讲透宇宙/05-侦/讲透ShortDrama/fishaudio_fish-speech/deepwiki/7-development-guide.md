<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 7 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-docker-image.yml
- .github/workflows/docs.yml
- .pre-commit-config.yaml
- dockerfile.dev
- docs/CNAME
- docs/stylesheets/extra.css
- fish_speech/datasets/protos/text-data.proto
- fish_speech/datasets/protos/text_data_pb2.py
- fish_speech/datasets/protos/text_data_stream.py
- fish_speech/utils/rich_utils.py
- pyrightconfig.json

</details>



This document provides high-level resources for developers contributing to or extending the Fish Audio S2 codebase. It covers the repository organization, automated CI/CD workflows, and the specialized development tooling used to maintain code quality across the project.

For deep dives into specific areas, refer to the following child pages:
- **[Project Structure](#7.1)**: Detailed breakdown of the repository organization, including key directories like `fish_speech/` and `tools/`, and data formats such as `.protos` and `.npy`.
- **[CI/CD and GitHub Workflows](#7.2)**: Documentation of automated pipelines for Docker image builds (CUDA/CPU) and documentation deployment.
- **[Development Tools and Workflow](#7.3)**: Guide to pre-commit hooks, configuration visualization with `rich_utils`, and logging setup.

## Development Workflow Overview

The Fish Audio S2 development environment is designed for high-performance ML workflows, utilizing `uv` for fast dependency management and `pre-commit` for code standardization. For intensive development, a `dockerfile.dev` is provided which includes a full suite of build tools, `ffmpeg`, and the `protobuf-compiler` [dockerfile.dev:6-24]().

### Code Quality and Automation

The project enforces strict standards via `.pre-commit-config.yaml`. This ensures that all contributions adhere to the same formatting and linting rules before they are committed to the repository.

**Pre-commit Pipeline Logic:**

```mermaid
graph TD
    subgraph "Local_Development"
        dev_code["Developer Code"] --> pc_run["pre-commit run"]
        pc_run --> isort_hook["isort (black profile)"]
        isort_hook --> black_hook["black formatter"]
        black_hook --> check_hooks["YAML/JSON/End-of-file Validators"]
        check_hooks --> size_hook["check-added-large-files (5MB limit)"]
    end

    subgraph "Codebase_Standards"
        isort_hook -.-> isort_cfg[".pre-commit-config.yaml:8-9"]
        black_hook -.-> black_cfg[".pre-commit-config.yaml:14"]
        size_hook -.-> size_cfg[".pre-commit-config.yaml:24-25"]
    end

    size_hook --> commit_success["Git Commit Success"]
```

Sources: [.pre-commit-config.yaml:1-26](), [dockerfile.dev:1-38]()

## Configuration and Debugging

Fish Audio S2 uses a hierarchical configuration system (Hydra) integrated with `rich` for developer-friendly console output. This allows for complex experiment tracking while maintaining readability.

### Rich Configuration Utilities

The utility module `fish_speech/utils/rich_utils.py` provides tools to visualize the active configuration tree and enforce experiment tagging, which is critical for large-scale training runs.

**Configuration Visualization Flow:**

```mermaid
graph LR
    subgraph "Hydra_Config_System"
        cfg_obj["DictConfig (OmegaConf)"]
    end

    subgraph "rich_utils.py"
        print_tree["print_config_tree()"]
        enforce_tags["enforce_tags()"]
    end

    subgraph "Output_Entities"
        console["Rich Console Tree"]
        log_file["config_tree.log"]
        tag_file["tags.log"]
    end

    cfg_obj --> print_tree
    cfg_obj --> enforce_tags
    print_tree --> console
    print_tree --> log_file
    enforce_tags --> tag_file
```

**Key Developer Functions:**
- `print_config_tree`: Recursively prints the Hydra config using `rich.tree`, following a specific order for components like `data`, `model`, and `trainer` [fish_speech/utils/rich_utils.py:16-40]().
- `enforce_tags`: Ensures that every training run has associated metadata tags to prevent "anonymous" experiments, prompting the user if none are found [fish_speech/utils/rich_utils.py:82-95]().
- `rank_zero_only`: A decorator used to ensure these utilities only run on the master process during distributed training [fish_speech/utils/rich_utils.py:15]().

Sources: [fish_speech/utils/rich_utils.py:1-101]()

## Infrastructure and Environments

The project provides multiple entry points for development, ranging from local Python environments (configured via `pyrightconfig.json` [pyrightconfig.json:1-7]()) to multi-stage Docker containers and automated documentation deployment.

### CI/CD and Dockerization
The repository uses GitHub Actions to automate image builds and documentation hosting. Docker builds support both `webui` and `server` targets across `cuda` and `cpu` backends [.github/workflows/build-docker-image.yml:13-16]().

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| **Build Docker Images** | Push to `main` or tags `v*` | Builds and pushes multi-arch images to Docker Hub [.github/workflows/build-docker-image.yml:3-8]() |
| **Docs Deployment** | Push to `docs/**` or `mkdocs.yml` | Deploys documentation to `speech.fish.audio` via `mkdocs gh-deploy` [.github/workflows/docs.yml:2-33](), [docs/CNAME:1]() |

The `build-docker-image.yml` workflow dynamically sets build arguments like `UV_EXTRA` to ensure the correct PyTorch version (e.g., `cu126` for CUDA) is installed [.github/workflows/build-docker-image.yml:56-58]().

Sources: [.github/workflows/build-docker-image.yml:1-79](), [.github/workflows/docs.yml:1-34](), [docs/CNAME:1](), [pyrightconfig.json:1-7]()

## Data Serialization

For high-speed data loading during training, the project uses Protocol Buffers (Protobuf). The schema defined in `text-data.proto` manages the relationship between raw text and semantic tokens.

**Data Entity Mapping:**

```mermaid
classDiagram
    class TextData {
        string source
        string name
        Sentence sentences
    }
    class Sentence {
        string texts
        Semantics semantics
    }
    class Semantics {
        uint32 values
    }
    class text_data_stream {
        read_pb_stream(f)
        write_pb_stream(f, text_data)
        pack_pb_stream(text_data)
        split_pb_stream(f)
    }
    TextData *-- Sentence : "repeated sentences = 4"
    Sentence *-- Semantics : "repeated semantics = 3"
    text_data_stream ..> TextData : "manages serialization"
```

The `text_data_stream.py` module provides utility functions like `read_pb_stream` and `write_pb_stream` to handle these binary objects with a 4-byte size prefix, allowing for efficient streaming of dataset shards [fish_speech/datasets/protos/text_data_stream.py:6-26](). The underlying Python classes are generated by the Protobuf compiler [fish_speech/datasets/protos/text_data_pb2.py:21-23]().

Sources: [fish_speech/datasets/protos/text-data.proto:1-25](), [fish_speech/datasets/protos/text_data_pb2.py:1-35](), [fish_speech/datasets/protos/text_data_stream.py:1-37]()

---

