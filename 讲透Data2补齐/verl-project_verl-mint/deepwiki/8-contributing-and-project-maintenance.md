<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 8 Contributing and Project Maintenance · fetched 2026-11-22 -->

# Contributing and Project Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [uv.lock](uv.lock)
- [uv.toml](uv.toml)

</details>



This page documents the guidelines, workflows, and project configurations required for maintaining and contributing to the `verl-mint` codebase. As an alpha-stage project, maintenance focuses on stable dependency management via `uv`, rigorous smoke testing for multi-backend compatibility, and clear versioning for the REST API and SDK integration.

## Development Workflow and Environment

The project uses `uv` for dependency management and environment isolation. This ensures that the `uv.lock` file remains stable across different developer environments [uv.toml:1-3]().

### Dependency Groups and Installation
The environment is partitioned into several logical groups to minimize the footprint for CPU-only development while supporting heavy GPU/Ray workloads.

| Group | Purpose | Installation Command |
|:---|:---|:---|
| **Core** | Minimal runtime for API and routing. | `uv sync` |
| **Dev** | Testing, linting, and build tools. | `uv sync --extra dev` [CONTRIBUTING.md:12-12]() |
| **Smoke** | Dependencies for local server/client smoke tests. | `uv run --extra smoke ...` [CONTRIBUTING.md:54-56]() |
| **SDK** | Remote client communication (MindLab Toolkit). | `uv pip install "git+https://github.com/MindLab-Research/mindlab-toolkit.git"` [CONTRIBUTING.md:33-34]() |

### Manual Dependency Overrides
Because `verl-mint` supports multiple backends (Qwen SFT, veRL, Fake), certain heavy dependencies like `torch` and `transformers` are often installed manually to target specific hardware (e.g., CPU for unit tests, GPU for production) [CONTRIBUTING.md:13-18]().

### Repository Configuration Entities
The following diagram maps the project configuration files to their roles in the build and development lifecycle.

**Project Configuration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Package Metadata"]
        B["Dependency Locking"]
        C["Build Inclusions"]
        D["Environment Isolation"]
    end

    subgraph "Code Entity Space"
        A --> PYP["pyproject.toml"]
        B --> UVL["uv.lock"]
        B --> UVT["uv.toml"]
        C --> MAN["MANIFEST.in"]
        D --> GIT[".gitignore"]
        D --> ENV[".env.example"]
    end

    PYP -- "Defines project.version" --> VER["Version Tracking"]
    UVL -- "Ensures reproducible installs" --> SYNC["uv sync"]
    MAN -- "Includes README/CHANGELOG" --> DIST["uv build"]
```
Sources: [uv.lock:1-17](), [uv.toml:1-3](), [MANIFEST.in:1-9](), [.gitignore:1-12](), [CONTRIBUTING.md:72-80]()

## Testing Standards

Contributors must validate changes across two tiers: CPU-safe unit tests and backend-specific smoke tests.

### 1. Unit Testing
Unit tests cover the `BackendRouter`, session management, and `MintService` logic using fake backends. These must be run before any PR submission [CONTRIBUTING.md:45-49]().
*   **Command**: `uv run --env-file /dev/null pytest -q` [CONTRIBUTING.md:48-48]()

### 2. Smoke Testing
Smoke tests are used for end-to-end validation of specific backends.
*   **Local Smoke**: Validates the server and backend logic in a single process (e.g., `smoke_fake_backend.py`) [CONTRIBUTING.md:54-56]().
*   **Client Smoke**: Validates the `mindlab-toolkit` SDK's ability to communicate with a running `verl-mint` server [CHANGELOG.md:13-15]().

### Test Execution Flow
```mermaid
graph LR
    subgraph "Local Development"
        PR["Pull Request"]
        UT["Unit Tests (CPU)"]
        ST["Smoke Scripts"]
    end

    subgraph "Backend Environments"
        FAKE["Fake Backend"]
        QWEN["Qwen SFT (GPU)"]
        VERL["veRL (Ray/GPU)"]
    end

    PR --> UT
    UT --> FAKE
    PR --> ST
    ST --> QWEN
    ST --> VERL
```
Sources: [CONTRIBUTING.md:43-58](), [CHANGELOG.md:13-15]()

## Release and Versioning

The project follows **PEP 440-compatible semantic versioning** during the `0.x` alpha series [CONTRIBUTING.md:74-75]().

### Versioning Rules
*   **Patch (`0.1.x`)**: Bug fixes and documentation updates [CONTRIBUTING.md:76-76]().
*   **Minor (`0.x.0`)**: New features or breaking API changes [CONTRIBUTING.md:77-77]().
*   **Tags**: Release tags use the `vX.Y.Z` format and must match the `project.version` in `pyproject.toml` [CONTRIBUTING.md:78-78]().

### Release Checklist for Maintainers
1.  **Sync**: Ensure the environment is clean using `uv sync --extra dev` [CONTRIBUTING.md:88-88]().
2.  **SDK Alignment**: Install the specific `mindlab-toolkit` reference required for the release [CONTRIBUTING.md:87-94]().
3.  **Verify**: Run the full unit test suite [CONTRIBUTING.md:95-95]().
4.  **Changelog**: Update `CHANGELOG.md` following the "Keep a Changelog" format [CHANGELOG.md:1-5](), [CONTRIBUTING.md:80-80]().
5.  **Build**: Execute `uv build` to generate distributable artifacts [CONTRIBUTING.md:96-96]().
6.  **Tag**: Create a GitHub Release and attach built artifacts [CONTRIBUTING.md:99-99]().

## Project Maintenance Files

| File | Description |
|:---|:---|
| `CHANGELOG.md` | Chronological record of all notable changes, including additions, changes, and sanitization of artifact paths [CHANGELOG.md:1-42](). |
| `MANIFEST.in` | Controls which non-Python files are included in the source distribution, such as `LICENSE`, `.env.example`, and JSONL data files [MANIFEST.in:1-9](). |
| `.gitignore` | Prevents local artifacts, virtual environments (`.venv/`), and local non-shared storage (`/local-nonshared-storage/`) from being committed [.gitignore:1-12](). |
| `CONTRIBUTING.md` | Detailed setup instructions, PR requirements, and release checklists [CONTRIBUTING.md:1-100](). |

Sources: [CHANGELOG.md:1-42](), [MANIFEST.in:1-9](), [.gitignore:1-12](), [CONTRIBUTING.md:1-100]()

---

