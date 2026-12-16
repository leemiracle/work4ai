<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 8 Developer Guide · fetched 2026-11-12 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autohedge/__init__.py](autohedge/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides resources and guidance for developers working on or extending the AutoHedge codebase. It covers the project structure, development environment setup, build system configuration, code quality tooling, and testing strategies.

**Scope**: This page serves as an entry point for developer-focused documentation. For detailed information about:
- Project file organization and module hierarchy, see [Project Structure](#8.1)
- Dependency management and package metadata, see [Dependencies and Build System](#8.2)
- Linting, formatting, and type checking, see [Code Quality and Tooling](#8.3)
- Testing approaches and validation, see [Testing and Validation](#8.4)

For usage documentation, see [Usage Modes](#4). For system architecture details, see [Core Trading System](#3).

---

## Development Environment Setup

AutoHedge uses **Poetry** as its build system and dependency manager. The project requires Python 3.10 or higher [pyproject.toml:25]().

**Basic Setup:**

1. **Install Poetry**: Follow instructions at https://python-poetry.org/docs/#installation
2. **Clone the repository**:
   ```bash
   git clone https://github.com/The-Swarm-Corporation/AutoHedge.git
   cd AutoHedge
   ```
3. **Install dependencies**:
   ```bash
   poetry install
   ```
4. **Activate the virtual environment**:
   ```bash
   poetry shell
   ```
5. **Configure environment variables**: Create a `.env` file with required keys (see [Configuration and Environment Setup](#2.3))

**Development Dependencies**: The project includes a separate `lint` dependency group for development tooling [pyproject.toml:33-40]():
- `ruff` - Fast Python linter
- `black` - Code formatter
- `mypy-protobuf` - Type checking support
- Type stubs for various libraries (`types-toml`, `types-redis`, `types-pytz`, `types-chardet`)

Sources: [pyproject.toml:1-58]()

---

## Package Architecture Overview

AutoHedge is structured as a Python package with a clean public API surface. The main entry point exports the core `AutoHedge` class from the package root.

### Package Exports and Public API

```mermaid
graph TB
    subgraph "Public API Surface"
        Init["autohedge/__init__.py<br/>Package Entry Point"]
        Export["Exported Symbol:<br/>AutoHedge"]
    end
    
    subgraph "Internal Implementation"
        Main["autohedge/main.py<br/>AutoHedge Class Definition"]
        Director["autohedge/agents/director.py<br/>TradingDirector"]
        Quant["autohedge/agents/quant.py<br/>QuantAnalyst"]
        Risk["autohedge/agents/risk.py<br/>RiskManager"]
        Exec["autohedge/agents/execution.py<br/>ExecutionAgent"]
        Models["autohedge/schemas.py<br/>AutoHedgeOutput"]
    end
    
    subgraph "API Layer"
        APIModule["autohedge/api.py<br/>AutoHedgeAPI<br/>FastAPI Application"]
    end
    
    subgraph "Integration Tools"
        TDA["autohedge/brokerages/td_ameritrade.py<br/>TDAmeritradeClient"]
        ETrade["autohedge/brokerages/e_trade_wrapper.py<br/>ETradeClient"]
        TS["autohedge/brokerages/trade_station.py<br/>confirm_order()"]
    end
    
    subgraph "Experimental"
        MM["autohedge/market_making.py<br/>MarketMaker"]
        BTC["autohedge/btc_agent.py<br/>BTCTransactionMonitor"]
        Crypto["autohedge/crypto_agent_wrapper.py<br/>CryptoAgentWrapper"]
    end
    
    Init -->|"from autohedge.main<br/>import AutoHedge"| Main
    Init -->|"__all__ = ['AutoHedge']"| Export
    
    Main --> Director
    Main --> Quant
    Main --> Risk
    Main --> Exec
    Main --> Models
    
    APIModule --> Main
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Export fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Main fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Key Design Principle**: The package exposes a minimal public API through `__init__.py`, exporting only the `AutoHedge` class [autohedge/__init__.py:1-3](). This provides a stable interface while allowing internal implementation flexibility.

**Import Pattern for Consumers**:
```python
from autohedge import AutoHedge
```

This pattern is used in both direct library usage (example.py) and the API server (api.py).

Sources: [autohedge/__init__.py:1-3]()

---

## Build System and Tooling Configuration

AutoHedge uses **Poetry** as specified in the `[build-system]` section [pyproject.toml:1-3]().

### Build System Specification

```mermaid
graph LR
    subgraph "Build Configuration"
        Build["[build-system]<br/>pyproject.toml:1-3"]
        Requires["requires =<br/>poetry-core>=1.0.0"]
        Backend["build-backend =<br/>poetry.core.masonry.api"]
    end
    
    subgraph "Package Metadata"
        Poetry["[tool.poetry]<br/>pyproject.toml:5-22"]
        Name["name = 'autohedge'"]
        Version["version = '0.1.0'"]
        License["license = 'MIT'"]
        Python["python = '^3.10'"]
    end
    
    subgraph "Dependency Groups"
        Main["[tool.poetry.dependencies]<br/>pyproject.toml:24-30"]
        Lint["[tool.poetry.group.lint.dependencies]<br/>pyproject.toml:33-40"]
    end
    
    Build --> Requires
    Build --> Backend
    Poetry --> Name
    Poetry --> Version
    Poetry --> License
    Poetry --> Python
    
    Main --> Poetry
    Lint --> Poetry
    
    style Build fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Poetry fill:#ffe1e1,stroke:#333,stroke-width:2px
```

### Dependency Categories

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Core Runtime** | `swarms`, `tickr-agent`, `pydantic`, `loguru`, `swarm-models` | Essential libraries for agent orchestration, market data, data validation, and logging [pyproject.toml:26-30]() |
| **Lint Tools** | `ruff`, `black`, `mypy-protobuf` | Code quality enforcement [pyproject.toml:34-40]() |
| **Type Stubs** | `types-toml`, `types-redis`, `types-pytz`, `types-chardet` | Type checking support for third-party libraries [pyproject.toml:35-39]() |

**Version Constraints**: All runtime dependencies use wildcard versioning (`"*"`) to allow flexibility [pyproject.toml:26-30](), while Python requires version 3.10 or higher [pyproject.toml:25]().

For detailed dependency tree analysis, see [Dependencies and Build System](#8.2).

Sources: [pyproject.toml:1-30](), [pyproject.toml:33-40]()

---

## Code Quality Standards

The project enforces code quality through three primary tools, each configured in `pyproject.toml`:

### Tooling Configuration Matrix

| Tool | Configuration Section | Line Length | Purpose |
|------|---------------------|-------------|---------|
| **autopep8** | `[tool.autopep8]` [pyproject.toml:43-48]() | 80 characters | Automated code formatting with aggressive mode |
| **ruff** | `[tool.ruff]` [pyproject.toml:51-52]() | 70 characters | Fast linting and error detection |
| **black** | `[tool.black]` [pyproject.toml:54-57]() | 70 characters | Opinionated code formatting |

### Code Quality Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        Edit["Edit Code"]
        Commit["Commit Changes"]
    end
    
    subgraph "Automated Checks - Pre-commit"
        Ruff["ruff<br/>Linting Check<br/>line-length: 70<br/>[tool.ruff]"]
        Black["black<br/>Format Check<br/>line-length: 70<br/>target: py38<br/>[tool.black]"]
        Autopep8["autopep8<br/>Style Check<br/>max-line-length: 80<br/>aggressive: 3<br/>[tool.autopep8]"]
    end
    
    subgraph "Type Checking"
        Mypy["mypy-protobuf<br/>Type Validation<br/>with type stubs"]
    end
    
    subgraph "Results"
        Pass["✓ Pass"]
        Fail["✗ Fail - Fix Required"]
    end
    
    Edit --> Ruff
    Edit --> Black
    Edit --> Autopep8
    Ruff --> Mypy
    Black --> Mypy
    Autopep8 --> Mypy
    
    Mypy --> Pass
    Mypy --> Fail
    Pass --> Commit
    Fail --> Edit
    
    style Ruff fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Black fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Autopep8 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Mypy fill:#ffe1e1,stroke:#333,stroke-width:1px
```

**Configuration Details**:

- **autopep8** [pyproject.toml:43-48](): Configured to ignore E501 (line too long) and W6 (whitespace warnings), runs in-place with recursive mode and aggression level 3
- **ruff** [pyproject.toml:51-52](): Set to 70-character line length for consistency with black
- **black** [pyproject.toml:54-57](): Targets Python 3.8 compatibility, uses preview features

**Usage Commands**:
```bash
# Run ruff linter
poetry run ruff check .

# Format with black
poetry run black .

# Auto-fix with autopep8
poetry run autopep8 --in-place --recursive .
```

For detailed tooling configuration and best practices, see [Code Quality and Tooling](#8.3).

Sources: [pyproject.toml:43-57]()

---

## Development Workflow

The typical development cycle for AutoHedge follows this pattern:

```mermaid
graph TB
    subgraph "1. Setup"
        Clone["git clone repo"]
        Install["poetry install"]
        Activate["poetry shell"]
    end
    
    subgraph "2. Development"
        Branch["git checkout -b feature/xyz"]
        Code["Edit code in autohedge/"]
        Test["Run local tests<br/>example.py or api_tests.py"]
    end
    
    subgraph "3. Quality Checks"
        Lint["poetry run ruff check ."]
        Format["poetry run black ."]
        Type["mypy validation"]
    end
    
    subgraph "4. Integration Testing"
        Library["Test library usage:<br/>python example.py"]
        API["Test API server:<br/>python api.py<br/>python api_tests.py"]
    end
    
    subgraph "5. Documentation"
        Update["Update docstrings"]
        Wiki["Update wiki if needed"]
    end
    
    subgraph "6. Commit"
        Stage["git add ."]
        Commit["git commit -m 'message'"]
        Push["git push origin feature/xyz"]
        PR["Create Pull Request"]
    end
    
    Clone --> Install
    Install --> Activate
    Activate --> Branch
    Branch --> Code
    Code --> Test
    Test --> Lint
    Lint --> Format
    Format --> Type
    Type --> Library
    Type --> API
    Library --> Update
    API --> Update
    Update --> Wiki
    Wiki --> Stage
    Stage --> Commit
    Commit --> Push
    Push --> PR
    
    style Code fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Test fill:#e1f5ff,stroke:#333,stroke-width:2px
```

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

## Common Development Tasks

### Adding a New Agent

To add a new agent to the trading pipeline:

1. Create a new file in `autohedge/agents/` (e.g., `sentiment_agent.py`)
2. Define the agent class with a system prompt and configuration
3. Register the agent in the `AutoHedge` class pipeline in `autohedge/main.py`
4. Update the `AutoHedgeOutput` model in `autohedge/schemas.py` if needed
5. Add integration tests

### Extending the API

To add a new endpoint to the REST API:

1. Edit `autohedge/api.py`
2. Define the endpoint using FastAPI decorators
3. Add request/response models using Pydantic
4. Update `api_tests.py` with test cases
5. Document the endpoint in [API Endpoints Reference](#4.4)

### Adding a Brokerage Integration

To add a new brokerage client:

1. Create a file in `autohedge/brokerages/` (e.g., `interactive_brokers.py`)
2. Implement authentication (OAuth, API key, etc.)
3. Define methods for order placement, account queries, and position management
4. Add integration tests with mock responses
5. Document in [Brokerage Integration Tools](#6)

### Modifying Dependencies

To update or add dependencies:

1. Edit `pyproject.toml` in the appropriate section [pyproject.toml:24-30]() for runtime or [pyproject.toml:33-40]() for dev tools
2. Run `poetry lock` to update `poetry.lock`
3. Run `poetry install` to apply changes
4. Test that the package still builds correctly

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

## Project Metadata and Distribution

The package metadata is configured in the `[tool.poetry]` section [pyproject.toml:5-22]():

| Field | Value | Purpose |
|-------|-------|---------|
| **name** | `"autohedge"` | PyPI package name [pyproject.toml:6]() |
| **version** | `"0.1.0"` | Semantic version [pyproject.toml:7]() |
| **description** | `"autohedge - TGSC"` | Short package description [pyproject.toml:8]() |
| **license** | `"MIT"` | Open source license [pyproject.toml:9]() |
| **authors** | `["Kye Gomez <kye@apac.ai>"]` | Package maintainers [pyproject.toml:10]() |
| **homepage** | GitHub repository | Project homepage [pyproject.toml:11]() |
| **repository** | GitHub repository | Source code location [pyproject.toml:14]() |
| **keywords** | AI, deep learning, optimizers, prompt engineering | Search tags [pyproject.toml:15]() |

**PyPI Classifiers** [pyproject.toml:16-22]():
- Development Status: **Beta (4)**
- Intended Audience: **Developers**
- Topic: **Scientific/Engineering :: Artificial Intelligence**
- License: **OSI Approved :: MIT License**
- Programming Language: **Python :: 3.9** (minimum specified, though dependencies require 3.10+)

For detailed build system documentation, see [Dependencies and Build System](#8.2).

Sources: [pyproject.toml:5-22]()

---

## Testing and Validation Strategy

AutoHedge employs multiple testing approaches:

### Testing Categories

| Test Type | Location | Purpose |
|-----------|----------|---------|
| **Library Integration** | `example.py` | Tests direct Python library usage with the `AutoHedge` class |
| **API Integration** | `api_tests.py` | Tests REST API endpoints, authentication, and user management |
| **Unit Tests** | _(To be implemented)_ | Isolated component testing |
| **Type Validation** | Via `mypy-protobuf` | Static type checking [pyproject.toml:40]() |

### Testing Workflow

```mermaid
graph LR
    subgraph "Test Execution"
        Dev["Developer"]
        LibTest["python example.py<br/>Library Test"]
        APITest["python api_tests.py<br/>API Test"]
    end
    
    subgraph "AutoHedge System"
        Core["AutoHedge Class<br/>autohedge/main.py"]
        API["AutoHedgeAPI<br/>autohedge/api.py"]
    end
    
    subgraph "Validation"
        Output["AutoHedgeOutput<br/>Pydantic Model"]
        Logs["Log Files<br/>trading_system_*.log"]
        APIResponse["API Response<br/>JSON"]
    end
    
    Dev --> LibTest
    Dev --> APITest
    
    LibTest --> Core
    APITest --> API
    API --> Core
    
    Core --> Output
    Core --> Logs
    API --> APIResponse
    
    style Core fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Output fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Running Tests**:
```bash
# Test library usage
poetry run python example.py

# Test API server (start server first)
poetry run python api.py
# In another terminal:
poetry run python api_tests.py
```

For comprehensive testing documentation, see [Testing and Validation](#8.4).

Sources: [pyproject.toml:40]()

---

## Contributing Guidelines

When contributing to AutoHedge:

1. **Follow Code Style**: Ensure code passes `ruff`, `black`, and `autopep8` checks [pyproject.toml:43-57]()
2. **Maintain Type Safety**: Add type hints and ensure `mypy` validation passes
3. **Update Documentation**: Modify wiki pages if adding new features
4. **Test Thoroughly**: Run both library and API tests before submitting
5. **Use Semantic Versioning**: Update version in `pyproject.toml` following semver conventions [pyproject.toml:7]()
6. **Document Dependencies**: If adding new dependencies, document why they're needed

**Pull Request Checklist**:
- [ ] Code passes all linting checks
- [ ] Type hints added for new functions/classes
- [ ] Tests pass (example.py and/or api_tests.py)
- [ ] Documentation updated (wiki, docstrings, README)
- [ ] Commit messages are clear and descriptive
- [ ] No secrets or API keys in code

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

## Next Steps

For more detailed information about specific development topics:

- **[Project Structure](#8.1)**: Detailed file organization and module hierarchy
- **[Dependencies and Build System](#8.2)**: Comprehensive dependency analysis and Poetry configuration
- **[Code Quality and Tooling](#8.3)**: In-depth linting, formatting, and type checking setup
- **[Testing and Validation](#8.4)**: Testing strategies, fixtures, and validation approaches

For system architecture and usage information:
- **[Core Trading System](#3)**: Multi-agent architecture and trading pipeline
- **[Usage Modes](#4)**: Python library and REST API usage patterns
- **[External Integrations](#5)**: Market data, AI models, and logging infrastructure

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

