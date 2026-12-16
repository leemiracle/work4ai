<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/whisker · page 5 Development & Contributing · fetched 2026-11-25 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/format.yaml](.github/workflows/format.yaml)

</details>



This document provides guidance for developers who want to contribute to Whisker or understand its development workflow. It covers the repository structure, development setup, build processes, code quality standards, and contribution guidelines.

For specific build and testing instructions, see [Building & Testing](#5.1). For contribution procedures and standards, see [Contributing Guidelines](#5.2). For release management information, see [Release Process](#5.3).

## Repository Structure

Whisker is organized as a monorepo containing two primary components:

| Component | Directory | Technology Stack | Purpose |
|-----------|-----------|------------------|---------|
| WhiskerObserver | `pipecat/` | Python 3.10+, uv | Pipeline observation and WebSocket server |
| Whisker UI | `ui/` | React, TypeScript, Vite | Frontend visualization interface |

### Development Workflow Overview

```mermaid
flowchart TD
    Developer["Developer"] --> Fork["Fork Repository"]
    Fork --> Clone["git clone whisker"]
    Clone --> Setup["Development Setup"]
    
    subgraph "Setup Process"
        PythonSetup["Python Setup<br/>uv sync --group dev"] 
        UISetup["UI Setup<br/>npm install"]
    end
    
    Setup --> PythonSetup
    Setup --> UISetup
    
    PythonSetup --> Develop["Code Development"]
    UISetup --> Develop
    
    subgraph "Development Loop"
        Code["Write Code"] --> Format["Format & Lint<br/>ruff format/check<br/>prettier --check"]
        Format --> Test["Test Changes"]
        Test --> Build["Build Project<br/>uv build"]
        Build --> Code
    end
    
    Develop --> Code
    
    Build --> PR["Create Pull Request"]
    PR --> CI["CI/CD Pipeline<br/>GitHub Actions"]
    
    subgraph "CI Checks"
        BuildCheck["build.yaml<br/>uv build & install"]
        FormatCheck["format.yaml<br/>ruff & prettier"]
    end
    
    CI --> BuildCheck
    CI --> FormatCheck
    
    BuildCheck --> Review["Code Review"]
    FormatCheck --> Review
    Review --> Merge["Merge to main"]
```

**Sources:** [.github/workflows/build.yaml:1-43](), [.github/workflows/format.yaml:1-68]()

## Build System Architecture

The project uses modern tooling for both Python and TypeScript components:

```mermaid
graph TB
    subgraph "Python Build System"
        uv["uv<br/>Package Manager"] --> sync["uv sync --group dev<br/>Install dependencies"]
        sync --> build["uv build<br/>Create wheel/sdist"]
        build --> install["uv pip install --editable .<br/>Development install"]
        
        sync --> ruff_format["uv run ruff format<br/>Code formatting"]
        sync --> ruff_check["uv run ruff check<br/>Linting"]
    end
    
    subgraph "TypeScript Build System"
        npm["npm<br/>Package Manager"] --> npm_install["npm install<br/>Install dependencies"]
        npm_install --> vite_dev["npm run dev<br/>Development server"]
        npm_install --> vite_build["npm run build<br/>Production build"]
        
        npm_install --> prettier["npx prettier --check<br/>src/**/*.{css,ts,tsx}"]
    end
    
    subgraph "CI/CD Integration"
        gh_actions["GitHub Actions"] --> build_workflow["build.yaml<br/>Build & Install"]
        gh_actions --> format_workflow["format.yaml<br/>Quality Checks"]
        
        build_workflow --> uv
        format_workflow --> uv
        format_workflow --> npm
    end
    
    subgraph "Output Artifacts"
        python_wheel["Python Wheel<br/>pipecat-ai-whisker"]
        ui_bundle["UI Bundle<br/>Static Assets"]
    end
    
    build --> python_wheel
    vite_build --> ui_bundle
```

**Sources:** [.github/workflows/build.yaml:24-42](), [.github/workflows/format.yaml:34-67]()

## Development Environment Setup

### Prerequisites

- **Python**: Version 3.10 or higher
- **Node.js**: Version 20
- **uv**: Latest version for Python package management
- **Git**: For version control

### Python Component Setup

The Python component uses `uv` for dependency management and is located in the `pipecat/` directory:

```bash
# Install uv package manager
# Navigate to Python component
cd pipecat/

# Install development dependencies
uv sync --group dev

# Install project in editable mode
uv pip install --editable .
```

### UI Component Setup

The UI component uses npm and is located in the `ui/` directory:

```bash
# Navigate to UI component
cd ui/

# Install dependencies
npm install

# Start development server
npm run dev
```

**Sources:** [.github/workflows/build.yaml:32-42](), [.github/workflows/format.yaml:60-62]()

## Code Quality Standards

### Python Code Standards

The project enforces Python code quality using `ruff` for both formatting and linting:

| Tool | Command | Purpose |
|------|---------|---------|
| `ruff format` | `uv run ruff format --diff` | Code formatting |
| `ruff check` | `uv run ruff check` | Linting (all rules) |

### TypeScript Code Standards

TypeScript code uses `prettier` for formatting:

| Tool | Command | Purpose |
|------|---------|---------|
| `prettier` | `npx prettier --check "src/**/*.{css,ts,tsx}"` | Code formatting |

**Sources:** [.github/workflows/format.yaml:38-46](), [.github/workflows/format.yaml:64-67]()

## Continuous Integration Pipeline

The CI/CD system uses GitHub Actions with two primary workflows:

### Build Workflow (`build.yaml`)

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions"
    participant UV as "uv Package Manager"
    participant Python as "Python 3.10"
    
    Dev->>GH: "Push to main/PR"
    GH->>GH: "Trigger build workflow"
    GH->>UV: "Install uv latest"
    GH->>Python: "uv python install 3.10"
    GH->>UV: "uv sync --group dev"
    Note over UV: "Working directory: pipecat/"
    GH->>UV: "uv build"
    GH->>UV: "uv pip install --editable ."
    GH->>Dev: "Build status"
```

### Format Workflow (`format.yaml`)

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions"
    participant Ruff as "ruff (Python)"
    participant Prettier as "prettier (TypeScript)"
    
    Dev->>GH: "Push to main/PR"
    
    par Python Quality Checks
        GH->>Ruff: "ruff format --diff"
        GH->>Ruff: "ruff check"
        Ruff->>GH: "Format/lint results"
    and TypeScript Quality Checks
        GH->>Prettier: "prettier --check src/**/*.{css,ts,tsx}"
        Prettier->>GH: "Format results"
    end
    
    GH->>Dev: "Quality check status"
```

**Sources:** [.github/workflows/build.yaml:17-43](), [.github/workflows/format.yaml:17-68]()

## Workflow Triggers and Concurrency

### Trigger Configuration

Both workflows are triggered by:
- **Manual dispatch**: `workflow_dispatch`
- **Push to main**: Direct pushes to the main branch
- **Pull requests**: All pull requests to any branch

### Concurrency Management

The project uses concurrency groups to prevent resource conflicts:

```yaml
concurrency:
  group: build-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

This ensures that only one build runs per PR or branch at a time, canceling previous runs when new commits are pushed.

**Sources:** [.github/workflows/build.yaml:13-15](), [.github/workflows/format.yaml:14-16]()

## Development Best Practices

### Code Organization

- **Python code**: Place observer logic and WebSocket server code in `pipecat/`
- **TypeScript code**: Place React components and UI logic in `ui/src/`
- **Configuration**: Keep build and CI configuration in appropriate root-level files

### Testing Strategy

- Run format checks before committing: `uv run ruff format && uv run ruff check`
- Test UI changes: `npm run dev` for local development server
- Verify build process: `uv build` in `pipecat/` directory

### Pull Request Process

Use the provided pull request template to describe changes and reference related issues.

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1](), [.github/workflows/format.yaml:38-67]()

---

