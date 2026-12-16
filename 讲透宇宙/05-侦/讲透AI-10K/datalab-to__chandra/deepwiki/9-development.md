<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 9 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/datalab-logo.png](assets/datalab-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides an overview of development resources for contributors and developers extending the Chandra OCR system. It covers the development workflow, build system, entry points, and tools used to maintain code quality.

For detailed information on specific topics, see:
- Project code organization: [Project Structure](#9.1)
- Complete dependency listing: [Dependencies](#9.2)
- Automated testing and publishing: [CI/CD Pipeline](#9.3)
- Local development setup: [Development Environment](#9.4)

For deployment-related information, see [Deployment](#8).

**Sources:** [pyproject.toml:1-60]()

---

## Development Workflow

The Chandra project follows a standard Python development workflow with modern tooling. The project uses `uv` for fast dependency resolution and `pyproject.toml` for centralized configuration.

```mermaid
graph TD
    A["Clone Repository"] --> B["Install Python 3.10+"]
    B --> C["Install uv<br/>(pip install uv)"]
    C --> D["Install Dependencies<br/>(uv sync)"]
    D --> E["Configure Environment<br/>(create local.env)"]
    E --> F["Development Ready"]
    
    F --> G["Make Changes"]
    G --> H["Run Tests<br/>(pytest)"]
    H --> I{"Tests Pass?"}
    I -->|No| G
    I -->|Yes| J["Run Pre-commit<br/>(format, lint)"]
    J --> K{"Quality Pass?"}
    K -->|No| G
    K -->|Yes| L["Commit Changes"]
    L --> M["Push to Repository"]
    
    M --> N["GitHub Actions<br/>CI Pipeline"]
    N --> O["Automated Tests"]
    N --> P["Package Publishing<br/>(on release)"]
```

**Sources:** [pyproject.toml:6-59](), [uv.lock:1-13]()

---

## Build and Package System

Chandra uses a modern Python packaging setup defined entirely in `pyproject.toml`. The build system uses `setuptools` as the backend, with all configuration consolidated in the single project file.

### Package Configuration Structure

```mermaid
graph TB
    subgraph "pyproject.toml Structure"
        Root["[project]<br/>Metadata & Dependencies"]
        Build["[build-system]<br/>setuptools backend"]
        Scripts["[project.scripts]<br/>Entry points"]
        Packages["[tool.setuptools.packages.find]<br/>Package discovery"]
        DevDeps["[dependency-groups]<br/>dev dependencies"]
        OptDeps["[project.optional-dependencies]<br/>extras (hf, app, all)"]
    end
    
    Root --> Meta["name: chandra-ocr<br/>version: 0.2.0<br/>requires-python: >=3.10"]
    Root --> License["license: Apache-2.0"]
    Root --> Deps["11 core dependencies"]
    
    Scripts --> CLI["chandra → cli:main"]
    Scripts --> WebApp["chandra_app → run_app:main"]
    Scripts --> Screenshot["chandra_screenshot → screenshot_app:main"]
    Scripts --> VLLM["chandra_vllm → vllm:main"]
    
    DevDeps --> PreCommit["pre-commit>=4.3.0"]
    DevDeps --> Pytest["pytest>=8.4.2"]
    DevDeps --> Flask["flask>=3.0.0"]
    
    OptDeps --> HFGroup["hf: torch, transformers, accelerate"]
    OptDeps --> AppGroup["app: streamlit"]
    
    Packages --> Include["include: chandra*"]
```

**Sources:** [pyproject.toml:1-60]()

---

## Entry Points

The project defines four console script entry points that provide different interfaces to the Chandra system. These are automatically installed as command-line executables when the package is installed.

| Entry Point | Command | Source Module | Purpose |
|------------|---------|---------------|---------|
| **CLI** | `chandra` | `chandra.scripts.cli:main` | Batch document processing from command line |
| **Web App** | `chandra_app` | `chandra.scripts.run_app:main` | Streamlit web interface launcher |
| **Screenshot Tool** | `chandra_screenshot` | `chandra.scripts.screenshot_app:main` | OCR visualization with layout overlays |
| **vLLM Server** | `chandra_vllm` | `chandra.scripts.vllm:main` | Docker-based vLLM server launcher |

### Entry Point Architecture

```mermaid
graph LR
    subgraph "Package Installation"
        PyProject["pyproject.toml<br/>[project.scripts]"]
    end
    
    subgraph "Installed Commands"
        ChandraCLI["chandra command"]
        ChandraApp["chandra_app command"]
        ChandraScreenshot["chandra_screenshot command"]
        ChandraVLLM["chandra_vllm command"]
    end
    
    subgraph "Code Modules"
        CLIModule["chandra/scripts/cli.py<br/>main() function"]
        AppModule["chandra/scripts/run_app.py<br/>main() function"]
        ScreenshotModule["chandra/scripts/screenshot_app.py<br/>main() function"]
        VLLMModule["chandra/scripts/vllm.py<br/>main() function"]
    end
    
    PyProject -->|defines| ChandraCLI
    PyProject -->|defines| ChandraApp
    PyProject -->|defines| ChandraScreenshot
    PyProject -->|defines| ChandraVLLM
    
    ChandraCLI -->|executes| CLIModule
    ChandraApp -->|executes| AppModule
    ChandraScreenshot -->|executes| ScreenshotModule
    ChandraVLLM -->|executes| VLLMModule
```

**Sources:** [pyproject.toml:44-48]()

---

## Dependency Categories

Chandra's dependencies are grouped by functionality. Core dependencies are required for all modes, while extras enable specific features like local HuggingFace inference or the Streamlit app.

### Runtime Dependencies

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Deep Learning (hf extra)** | `torch>=2.8.0`, `transformers>=5.2.0`, `accelerate>=1.11.0` | Local ML inference with Qwen3-VL |
| **Document Processing** | `pypdfium2>=4.30.0`, `pillow>=10.2.0`, `filetype>=1.2.0` | PDF rendering and image handling |
| **Output Transformation** | `beautifulsoup4>=4.14.2`, `markdownify==1.1.0` | HTML parsing and Markdown conversion |
| **Web Frameworks (app extra)** | `streamlit>=1.50.0` | Interactive web interface |
| **Configuration** | `pydantic>=2.12.0`, `pydantic-settings>=2.11.0`, `python-dotenv>=1.1.1` | Settings management and validation |
| **API Client** | `openai>=2.2.0` | vLLM server communication |
| **CLI** | `click>=8.0.0` | Command-line interface framework |

### Development Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `pre-commit` | `>=4.3.0` | Git hooks for automated quality checks |
| `pytest` | `>=8.4.2` | Unit and integration testing |
| `flask` | `>=3.0.0` | Backend for the screenshot tool |

**Sources:** [pyproject.toml:12-38, 53-59]()

---

## Dependency Management with uv

The project uses `uv` for fast, reliable dependency resolution. The `uv.lock` file pins exact versions of all transitive dependencies for reproducible builds across different Python versions and platforms.

```mermaid
graph TD
    PyProject["pyproject.toml<br/>Declares dependencies"] --> UV["uv sync"]
    UV --> Lock["uv.lock<br/>Locked versions"]
    Lock --> Install["Install exact versions"]
    
    Dev["Development Mode"] --> UVSync["uv sync --group dev"]
    UVSync --> DevInstall["Install with dev dependencies"]
    
    Prod["Production Mode"] --> UVSyncProd["uv sync --no-dev"]
    UVSyncProd --> ProdInstall["Install runtime only"]
```

**Sources:** [pyproject.toml:53-59](), [uv.lock:1-13]()

---

## Code Quality Tools

The project uses `pre-commit` to enforce code quality standards before commits are accepted. This ensures consistent formatting and catches common issues early in the development process.

### Pre-commit Workflow

```mermaid
graph LR
    A["git commit"] --> B["pre-commit hooks trigger"]
    B --> C["Code Formatting"]
    B --> D["Linting Checks"]
    B --> E["Type Checking"]
    
    C --> F{"All Pass?"}
    D --> F
    E --> F
    
    F -->|Yes| G["Commit Accepted"]
    F -->|No| H["Commit Rejected<br/>Fix Issues"]
    H --> A
```

**Sources:** [pyproject.toml:57]()

---

## Package Discovery

The build system automatically discovers packages using the `[tool.setuptools.packages.find]` configuration. This includes all packages matching the `chandra*` pattern.

```mermaid
graph TD
    Config["[tool.setuptools.packages.find]<br/>include = ['chandra*']"] --> Discover["Package Discovery"]
    
    Discover --> Main["chandra/<br/>Main package"]
    Discover --> Model["chandra/model/<br/>Inference backends"]
    Discover --> Scripts["chandra/scripts/<br/>Entry points"]
    
    Main --> Core["Core modules:<br/>input.py, output.py<br/>settings.py, prompts.py"]
    Model --> Backends["hf.py, vllm.py<br/>schema.py, util.py"]
    Scripts --> Entrypoints["cli.py, run_app.py<br/>screenshot_app.py, vllm.py"]
```

**Sources:** [pyproject.toml:50-51]()

---

## Getting Started as a Developer

To begin developing Chandra, follow these steps:

1. **Install Python 3.10 or later** - Required for all dependencies.
2. **Install uv** - Fast dependency management: `pip install uv`.
3. **Clone the repository** - From https://github.com/datalab-to/chandra.
4. **Install dependencies** - Run `uv sync --group dev` to install all dependencies including development tools and extras.
5. **Configure environment** - Create a `local.env` file with required settings (see [Configuration](#2.3)).
6. **Install pre-commit hooks** - Run `pre-commit install` to set up automatic quality checks.
7. **Run tests** - Execute `pytest` to verify the setup.

### Verification Commands

```bash
# Verify installation
chandra --help

# Run tests
pytest

# Check code quality
pre-commit run --all-files
```

For detailed setup instructions, see [Development Environment](#9.4).

**Sources:** [pyproject.toml:1-60]()

---

## Build and Release Process

The package is built using setuptools and follows semantic versioning. The version is defined in `pyproject.toml` and must be manually incremented for releases.

### Version Management

Current version: `0.2.0` (as defined in [pyproject.toml:3]())

### Build Commands

```bash
# Build distribution packages
uv build

# This creates:
# - dist/chandra_ocr-0.2.0-py3-none-any.whl (wheel)
# - dist/chandra-ocr-0.2.0.tar.gz (source)
```

For information on automated publishing through GitHub Actions, see [CI/CD Pipeline](#9.3).

**Sources:** [pyproject.toml:1-4, 40-42]()

---

## Project Metadata

The project includes metadata for package registries and documentation:

| Field | Value |
|-------|-------|
| **Package Name** | `chandra-ocr` |
| **Version** | `0.2.0` |
| **Python Requirement** | `>=3.10` |
| **License** | Apache-2.0 |
| **Author** | Datalab (hi@datalab.to) |
| **Keywords** | ocr, pdf, markdown, layout |

**Sources:** [pyproject.toml:1-11]()

---

## Next Steps

For more detailed information on specific development topics:

- **Code organization**: See [Project Structure](#9.1) for package layout and module purposes.
- **Dependency details**: See [Dependencies](#9.2) for complete dependency documentation.
- **CI/CD**: See [CI/CD Pipeline](#9.3) for GitHub Actions workflows.
- **Environment setup**: See [Development Environment](#9.4) for detailed setup instructions.

For deployment guidance, see [Deployment](#8).

**Sources:** [pyproject.toml:1-60]()

---

