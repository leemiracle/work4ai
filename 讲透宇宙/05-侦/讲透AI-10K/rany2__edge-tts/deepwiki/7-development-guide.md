<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.isort.cfg](.isort.cfg)
- [build_and_publish.sh](build_and_publish.sh)
- [format.sh](format.sh)
- [setup.cfg](setup.cfg)

</details>



This guide provides high-level information for developers who want to contribute to or modify the `edge-tts` project. It covers the project structure, development environment, and the tools used to maintain code health.

For detailed documentation on specific development topics, see the following child pages:
- [Code Quality and Standards](#7.1) — Details on `black`, `isort`, `mypy`, and `pylint`.
- [Building and Publishing](#7.2) — Instructions for packaging and PyPI distribution.
- [Testing](#7.3) — Information on functional tests and CI workflows.

## Development Environment Setup

The project uses a standard `setuptools` structure with a `src` layout. Development dependencies are defined as an extra in `setup.cfg`.

```mermaid
flowchart TD
    node_repo["Clone Repository"] --> node_dev_install["pip install -e ."]
    node_dev_install --> node_deps["pip install -e '.[dev]'"]
    node_deps --> node_verify["Run format.sh"]
    node_verify --> node_ready["Ready for Development"]

    subgraph "Environment Configuration"
        setup_cfg["setup.cfg"]
        isort_cfg[".isort.cfg"]
    end

    node_deps -.->|uses| setup_cfg
    node_verify -.->|uses| isort_cfg
```

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/rany2/edge-tts.git
    cd edge-tts
    ```
2.  **Install in development mode**: This links the `src` directory to your site-packages [setup.cfg:17-21]().
3.  **Install development dependencies**: Installs tools like `black`, `isort`, `mypy`, and `pylint` [setup.cfg:32-39]().

Sources: [setup.cfg:17-39](), [format.sh:1-4]()

## Code Quality and Standards

The project enforces strict formatting and typing standards to ensure maintainability. All Python files in `src` and `examples` must pass linting and type checking.

| Tool | Purpose | Configuration |
| :--- | :--- | :--- |
| **Black** | Deterministic code formatting | Default (88 chars) |
| **isort** | Import sorting and grouping | [.isort.cfg:1-8]() |
| **mypy** | Static type checking | Project-wide types |
| **pylint** | Bug and quality linting | Project standards |

A helper script `format.sh` is provided to run `black` and `isort` sequentially across the codebase [format.sh:1-4]().

For details, see [Code Quality and Standards](#7.1).

Sources: [.isort.cfg:1-8](), [format.sh:1-4](), [setup.cfg:32-39]()

## Project Architecture

The following diagram maps the logical components of the development workflow to the physical files in the repository.

```mermaid
graph LR
    subgraph "Source Code (src/)"
        direction TB
        pkg_tts["edge_tts/"]
        pkg_pb["edge_playback/"]
    end

    subgraph "Build & Meta"
        cfg_setup["setup.cfg"]
        script_build["build_and_publish.sh"]
    end

    subgraph "Dev Tools"
        script_fmt["format.sh"]
        cfg_isort[".isort.cfg"]
    end

    cfg_setup -->|Defines Metadata| pkg_tts
    cfg_setup -->|Defines Entrypoints| pkg_pb
    script_fmt -->|Formats| pkg_tts
    script_fmt -->|Formats| pkg_pb
    script_build -->|Packages| pkg_tts
```

Sources: [setup.cfg:1-31](), [build_and_publish.sh:1-7](), [format.sh:1-4]()

## Building and Publishing

The project uses `setuptools` for building source distributions and wheels. The versioning is centralized in `edge_tts.version.__version__` and pulled into the build metadata via `attr:` [setup.cfg:3]().

A utility script `build_and_publish.sh` automates the cleanup, building with `sdist` and `bdist_wheel`, and uploading to PyPI using `twine` [build_and_publish.sh:1-7]().

For details, see [Building and Publishing](#7.2).

Sources: [setup.cfg:1-15](), [build_and_publish.sh:1-7]()

## Testing and CI

Testing ensures that the communication with the Microsoft Edge TTS WebSocket remains functional. The project utilizes GitHub Actions for automated quality gatekeeping.

- **CI Workflows**: Enforce that all PRs meet the formatting and typing requirements defined in the `dev` extras [setup.cfg:32-39]().
- **Security**: CodeQL analysis is integrated to scan for vulnerabilities.

For details, see [Testing](#7.3).

Sources: [setup.cfg:32-39](), [build_and_publish.sh:5]()

---

