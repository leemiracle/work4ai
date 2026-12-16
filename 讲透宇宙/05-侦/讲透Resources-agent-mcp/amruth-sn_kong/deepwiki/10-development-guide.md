<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 10 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [ROADMAP.md](ROADMAP.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides information for developers who want to contribute to Kong or extend its functionality. It covers development environment setup, dependency management, build processes, and development workflows.

For detailed information on specific development topics, see:
- Project code organization and module structure: [Project Structure](#10.1)
- Running tests and test conventions: [Testing](#10.2)  
- Configuration system internals: [Configuration Management](#10.3)

---

## Development Environment Setup

Kong requires Python 3.11 or higher and several external dependencies. The project uses modern Python packaging standards and supports multiple package managers.

### Prerequisites

| Component | Requirement | Detection Method |
|-----------|-------------|------------------|
| Python | ≥3.11 | `python --version` [pyproject.toml:7]() |
| JDK | ≥21 | Auto-detected via `JAVA_HOME` or system paths |
| Ghidra | 11.x | Required for `pyghidra` integration |
| API Key | Anthropic | `ANTHROPIC_API_KEY` environment variable |

### Installation for Development

Kong supports multiple package managers for development installations. The project uses `uv` for lightning-fast dependency resolution and workspace management [uv.lock:1-13]().

**Using UV (recommended):**
```bash
uv sync --all-extras
```

**Using pip:**
```bash
pip install -e ".[dev]"
```

The `dev` optional dependency group includes testing frameworks: `pytest>=8.0` and `pytest-asyncio>=0.24` [pyproject.toml:44-47]().

**Sources:** [pyproject.toml:7, 44-47](), [uv.lock:1-13]()

---

## Package Metadata and Build System

Kong is distributed as `kong-re` on PyPI and uses the `hatchling` build backend for PEP 517 compliant packaging [pyproject.toml:2, 50-51]().

### Project Configuration

```mermaid
graph TB
    subgraph "Package Metadata"
        ProjectToml["pyproject.toml"]
        PackageName["name: kong-re"]
        Version["version: 0.2.2"]
        EntryPoint["scripts:<br/>kong = kong.__main__:cli"]
    end
    
    subgraph "Build System"
        BuildBackend["build-backend:<br/>hatchling.build"]
        BuildRequires["requires: [hatchling]"]
        WheelTarget["targets.wheel:<br/>packages = [kong]"]
    end
    
    subgraph "Python Package"
        MainModule["kong/__main__.py<br/>cli() function"]
    end
    
    ProjectToml --> PackageName
    ProjectToml --> Version
    ProjectToml --> EntryPoint
    ProjectToml --> BuildBackend
    
    BuildBackend --> BuildRequires
    BuildBackend --> WheelTarget
    
    EntryPoint --> MainModule
    WheelTarget --> MainModule
```

The `kong` command-line tool is registered as an entry point that invokes `kong.__main__:cli` [pyproject.toml:40-41](). The package version is managed in [pyproject.toml:3]().

**Sources:** [pyproject.toml:1-51]()

---

## Dependency Architecture

Kong's dependency stack is organized into layers that separate concerns between binary analysis, LLM interaction, and specialized tasks.

```mermaid
graph TB
    subgraph "Core Dependencies"
        Click["click >= 8.1<br/>CLI framework"]
        Rich["rich >= 13.0<br/>Terminal formatting"]
    end
    
    subgraph "Binary Analysis Stack"
        PyGhidra["pyghidra >= 2.2.1<br/>Ghidra Python bindings"]
        JPype["jpype1 >= 1.6.0<br/>Java-Python bridge"]
        LIEF["lief >= 0.15<br/>Binary parsing"]
    end
    
    subgraph "LLM Integration"
        Anthropic["anthropic >= 0.40<br/>Claude API client"]
        OpenAI["openai >= 1.0<br/>OpenAI API client"]
        JSONRepair["json-repair >= 0.58.5<br/>Malformed JSON recovery"]
    end
    
    subgraph "Deobfuscation"
        Z3["z3-solver >= 4.12<br/>SMT solver"]
    end
    
    subgraph "Test Dependencies"
        Pytest["pytest >= 8.0"]
        PytestAsync["pytest-asyncio >= 0.24"]
    end
    
    subgraph "Kong Entry Points"
        CLI["kong.__main__:cli"]
    end
    
    CLI --> Click
    CLI --> Rich
    CLI --> PyGhidra
    CLI --> Anthropic
    CLI --> OpenAI
    CLI --> Z3
    PyGhidra --> JPype
```

### Core Production Dependencies

All production dependencies are specified in [pyproject.toml:22-33]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `click` | ≥8.1 | CLI framework [pyproject.toml:23]() |
| `rich` | ≥13.0 | Terminal formatting [pyproject.toml:24]() |
| `anthropic` | ≥0.40 | Anthropic API client [pyproject.toml:25]() |
| `openai` | ≥1.0 | OpenAI API client [pyproject.toml:26]() |
| `textual` | ≥1.0 | TUI framework [pyproject.toml:27]() |
| `lief` | ≥0.15 | Binary format parsing [pyproject.toml:28]() |
| `z3-solver` | ≥4.12 | Symbolic execution [pyproject.toml:29]() |
| `pyghidra` | ≥2.2.1 | Ghidra Python bindings [pyproject.toml:30]() |
| `json-repair` | ≥0.58.5 | Recovery of malformed LLM JSON [pyproject.toml:32]() |

**Sources:** [pyproject.toml:22-33]()

---

## Build and Package Management

### Building Distributions

Kong uses Hatchling as its build backend [pyproject.toml:50-51]().

```bash
# Using uv to build
uv build
```

The wheel target explicitly specifies that only the `kong` package should be included [pyproject.toml:53-54]().

### CI/CD and Automation

Kong uses GitHub Actions for continuous integration and deployment:
- **CI Workflow**: Runs tests across Python versions 3.11 through 3.14 using `uv` [.github/workflows/ci.yml:8-28]().
- **Publish Workflow**: Automatically builds and publishes to PyPI when a version tag (e.g., `v*`) is pushed [.github/workflows/publish.yml:3-42]().

**Sources:** [pyproject.toml:49-54](), [.github/workflows/ci.yml:1-29](), [.github/workflows/publish.yml:1-43]()

---

## Development Workflow

### Testing Changes Locally

After making code changes, test them using the editable installation:

```bash
# Run full analysis on a test binary
kong analyze /path/to/binary

# Verify environment setup
kong setup
```

### Running Tests

Kong uses `pytest` for its test suite. Test configuration is defined in [pyproject.toml:56-57]():

```bash
# Run all tests using uv
uv run pytest
```

The CI pipeline automatically runs `uv run pytest` on every pull request to the `main` branch [.github/workflows/ci.yml:4-28]().

**Sources:** [pyproject.toml:56-57](), [.github/workflows/ci.yml:4-28]()

---

## Roadmap and Future Contributions

The `ROADMAP.md` file tracks planned features and improvements. Contributions are particularly welcome in these areas:

- **LLM Support**: OpenAI SDK support is currently planned [ROADMAP.md:2]().
- **Disassemblers**: Future support for IDA Pro, Radare2, and Hopper [ROADMAP.md:7-9]().
- **Analysis Engine**: Support for Capstone disassembler and VEX lifting (angr stack) [ROADMAP.md:4]().
- **UI/UX**: Web-based GUI and TUI upgrades [ROADMAP.md:10-11]().

**Sources:** [ROADMAP.md:1-14]()

---

## Licensing

Kong is licensed under the **Apache-2.0** license [pyproject.toml:6](). This permissive license allows for broad use and modification while providing an express grant of patent rights from contributors to users.

**Sources:** [pyproject.toml:6]()

---

