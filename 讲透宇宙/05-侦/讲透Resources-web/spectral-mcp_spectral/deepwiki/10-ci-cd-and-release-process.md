<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 10 CI/CD and Release Process · fetched 2026-11-16 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [install.sh](install.sh)
- [pyrightconfig.json](pyrightconfig.json)

</details>



This section describes the automated infrastructure used to version, build, and distribute the `spectral-mcp` package. The project utilizes GitHub Actions for continuous delivery, leveraging modern Python tooling like `uv` and `semantic-release` to maintain a stable and predictable release cycle.

The process is divided into two primary phases: automated versioning/tagging and the subsequent publication to the Python Package Index (PyPI).

## Release Pipeline Overview

The release process is defined in `.github/workflows/release.yml` and is triggered automatically upon every push to the `main` branch [.github/workflows/release.yml:3-5](). The pipeline uses a two-phase job structure to ensure that artifacts are only built and published after a new version has been successfully determined and tagged.

### Phase 1: Semantic Release
The `release` job is responsible for determining the next version number based on commit messages. It uses `uv run semantic-release` to analyze the repository history, generate a new git tag, and update the changelog [.github/workflows/release.yml:12-30](). This job outputs a `released` boolean and the specific `tag` to be used by the next phase [.github/workflows/release.yml:15-17]().

### Phase 2: Build and Publish
The `publish` job is gated by the success of the `release` job [.github/workflows/release.yml:33-34](). It checks out the code specifically at the newly created tag [.github/workflows/release.yml:41-43](), builds the distribution packages using `uv build` [.github/workflows/release.yml:47](), and uploads them to PyPI using the official `pypa/gh-action-pypi-publish` action [.github/workflows/release.yml:49]().

### Release Pipeline Flow
The following diagram illustrates the dependency flow between GitHub Actions jobs and the external entities they interact with.

**Release Workflow Logic**
```mermaid
graph TD
    subgraph "GitHub Actions (release.yml)"
        A["push to main"] --> B["job: release"]
        B --> C{"New Release?"}
        C -- "Yes" --> D["job: publish"]
        C -- "No" --> E["End"]
        
        subgraph "Job: release"
            B1["uv run semantic-release"]
            B1 --> B2["Generate Git Tag"]
            B2 --> B3["Set Outputs (tag, released)"]
        end

        subgraph "Job: publish"
            D1["uv build"]
            D1 --> D2["pypa/gh-action-pypi-publish"]
        end
    end

    B2 -->|push| GH["GitHub Repository"]
    D2 -->|upload| PyPI["PyPI (spectral-mcp)"]
```
Sources: [.github/workflows/release.yml:1-50]()

## Distribution and Installation

Once published to PyPI as `spectral-mcp`, the package is available for installation via standard Python package managers. The project provides a bootstrap script (`install.sh`) to streamline this for end-users.

- **Bootstrap Script**: `install.sh` automates the installation of the `uv` toolchain if missing [.sh:17-23]().
- **Tool Installation**: It uses `uv tool install spectral-mcp` to install the CLI in an isolated environment [.sh:33-41]().
- **Environment Setup**: The script handles shell completion for `bash` and `zsh` [.sh:57-79]() and verifies the installation by checking `spectral --version` [.sh:50-55]().

For details on the release job configuration and OIDC permissions, see [Release Workflow](#10.1).

## Developer Environment and Tooling

The codebase maintains strict quality standards through a combination of type checking and dependency management.

- **Type Checking**: The project uses `pyright` in `strict` mode, targeting Python 3.11 [pyrightconfig.json:1-4]().
- **Dependency Management**: Dependencies are managed via `pyproject.toml` and locked with `uv.lock`. Key dependencies include `pydantic-ai-slim` for LLM orchestration and `mitmproxy` for traffic capture.
- **Automation**: Various scripts, such as `scripts/seed_demo_app.py`, assist in creating reproducible environments for testing and development.

For details on the local development setup and configuration files, see [Developer Tooling and Configuration](#10.2).

### Environment Interaction Diagram
This diagram shows how developer tools interact with the project configuration to maintain code quality.

**Developer Tooling Integration**
```mermaid
graph LR
    subgraph "Local Environment"
        UV["uv tool"]
        PR["pyright"]
        CL["spectral CLI"]
    end

    subgraph "Configuration Files"
        PT["pyproject.toml"]
        UL["uv.lock"]
        PC["pyrightconfig.json"]
    end

    UV -->|reads| PT
    UV -->|updates| UL
    PR -->|reads| PC
    CL -->|installs via| UV
```
Sources: [pyrightconfig.json:1-7](), [install.sh:33-41]()

## Related Pages
- [Release Workflow](#10.1) — Detailed walkthrough of `release.yml` and PyPI deployment.
- [Developer Tooling and Configuration](#10.2) — Deep dive into `pyproject.toml`, `pyright`, and development scripts.

---

