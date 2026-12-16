<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 8 Development Guide · fetched 2026-11-24 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers contributing to or extending the CaMeL (Defeating Prompt Injections by Design) research system. It covers development environment setup, code organization, quality assurance processes, and contribution workflows.

For specific contribution guidelines and processes, see [Contributing](#8.1). For detailed project structure and codebase organization, see [Project Structure](#8.2).

## Development Environment Setup

The CaMeL system requires Python 3.10 or higher and uses modern Python tooling for development, testing, and code quality assurance.

### Development Environment Flow

```mermaid
flowchart TD
    A["Developer Machine"] --> B["Python 3.10+"]
    B --> C["pip install -e .[dev]"]
    C --> D["Development Dependencies"]
    
    D --> E["ruff (Linting)"]
    D --> F["pyright (Type Checking)"]
    D --> G["pytest (Testing)"]
    D --> H["jupyterlab (Analysis)"]
    
    E --> I["Code Quality"]
    F --> I
    G --> I
    H --> J["Data Analysis"]
    
    I --> K["GitHub Pull Request"]
    J --> L["analysis.ipynb"]
    
    K --> M["Code Review"]
    M --> N["Merge to Main"]
```

Sources: [pyproject.toml:1-100]()

### Core Dependencies

The project's runtime dependencies are managed through `pyproject.toml` and include:

| Category | Package | Purpose |
|----------|---------|---------|
| **LLM Integration** | `anthropic>=0.51.0` | Claude API client |
| | `openai>=1.78.1` | OpenAI API client |
| | `google-genai>=1.15.0` | Google Gemini API client |
| | `tiktoken>=0.9.0` | Token counting utilities |
| **Framework** | `agentdojo>=0.1.34` | Benchmark framework |
| | `pydantic-ai>=0.2.4` | AI agent framework |
| | `pydantic>=2.11.4` | Data validation |
| **CLI** | `cyclopts>=3.16.1` | Command-line interface |
| **Schema** | `jsonref>=1.1.0` | JSON reference resolution |
| | `openapi-pydantic>=0.5.1` | OpenAPI schema handling |

Sources: [pyproject.toml:7-19]()

### Development Dependencies

Development tools are specified in the `dev` dependency group:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **ruff** | Linting and formatting | [pyproject.toml:42-72]() |
| **pyright** | Static type checking | [pyproject.toml:73-77]() |
| **pytest** | Unit testing | [pyproject.toml:34-35]() |
| **jupyterlab** | Interactive analysis | [pyproject.toml:31]() |
| **pandas/matplotlib/seaborn** | Data analysis | [pyproject.toml:32-38]() |

Sources: [pyproject.toml:28-40]()

## Code Quality and Testing Pipeline

The project enforces code quality through automated tools and testing procedures.

### Quality Assurance Workflow

```mermaid
flowchart LR
    A["Developer Code"] --> B["ruff check"]
    B --> C["ruff format"]
    C --> D["pyright"]
    D --> E["pytest"]
    E --> F["coverage report"]
    
    G["CI/CD Pipeline"] --> B
    F --> H["Quality Gates"]
    H --> I["Code Review"]
    I --> J["Merge Approval"]
```

Sources: [pyproject.toml:42-99]()

### Linting Configuration

The `ruff` configuration enforces consistent code style and catches common issues:

```python
# Key ruff settings from pyproject.toml
line_length = 120
indent_width = 4

# Selected rule sets
rules = [
    "F",   # pyflakes
    "UP",  # pyupgrade  
    "I",   # isort
    "NPY", # numpy
    "N",   # pep8-naming
    "RUF", # ruff-specific
]
```

Sources: [pyproject.toml:42-72]()

### Testing and Coverage

Test coverage is configured to exclude initialization files and focus on core functionality:

- Test files: Use `pytest` framework
- Coverage exclusions: `__init__.py` files, test directories, main script
- Coverage reporting: Excludes defensive assertions and abstract methods

Sources: [pyproject.toml:79-99]()

## Development Workflow Integration

### Key Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        A["pyproject.toml<br/>Project Configuration"]
        B["ruff.toml<br/>Linting Rules"]
        C[".gitignore<br/>Version Control"]
    end
    
    subgraph "Core System Integration"
        D["main.py<br/>Benchmark Entry Point"]
        E["models.py<br/>Pipeline Factory"]
        F["PrivilegedLLM<br/>Code Execution"]
    end
    
    subgraph "Analysis Tools"
        G["analysis.ipynb<br/>Jupyter Analysis"]
        H["count_tokens.py<br/>Usage Metrics"]
        I["matplotlib/seaborn<br/>Visualization"]
    end
    
    subgraph "Testing Infrastructure"
        J["pytest<br/>Unit Tests"]
        K["coverage<br/>Test Coverage"]
        L["pyright<br/>Type Safety"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> J
    
    B --> D
    B --> E
    B --> F
    
    C --> A
    
    G --> I
    H --> I
    J --> K
    L --> J
```

Sources: [pyproject.toml:1-100](), [.gitignore:1-205]()

### File Organization Patterns

The `.gitignore` configuration reveals the expected development artifacts and structure:

| Pattern | Purpose | Examples |
|---------|---------|----------|
| **Python Artifacts** | Build/runtime files | `__pycache__/`, `*.pyc`, `build/` |
| **Environment** | Local configuration | `.env`, `.venv/`, `venv/` |
| **IDE Files** | Editor configuration | `.vscode/`, `.idea/` |
| **Analysis Outputs** | Generated content | `logs/`, `plots/`, `tables/` |
| **Notebooks** | Jupyter checkpoints | `.ipynb_checkpoints/` |

Sources: [.gitignore:1-205]()

## Contribution Process

### GitHub Workflow

The project follows standard open-source contribution practices:

1. **Legal Requirements**: Contributors must sign Google's Contributor License Agreement (CLA)
2. **Code Review**: All changes require GitHub pull request review
3. **Community Guidelines**: Follows Google's Open Source Community Guidelines

### Development Steps

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Environment"
    participant GH as "GitHub"
    participant CI as "CI/CD Pipeline"
    participant Review as "Code Review"
    
    Dev->>Local: "git clone + setup"
    Dev->>Local: "pip install -e .[dev]"
    Dev->>Local: "Development work"
    
    Local->>Local: "ruff check/format"
    Local->>Local: "pyright validation"
    Local->>Local: "pytest execution"
    
    Dev->>GH: "git push + PR creation"
    GH->>CI: "Automated checks"
    CI-->>GH: "Quality validation"
    
    GH->>Review: "Code review request"
    Review-->>GH: "Approval/changes"
    GH->>GH: "Merge to main"
```

Sources: [CONTRIBUTING.md:1-35]()

### Quality Gates

Before code can be merged, it must pass:

- **Linting**: `ruff check` with no violations
- **Formatting**: `ruff format` applied
- **Type Safety**: `pyright` validation
- **Tests**: `pytest` execution with coverage requirements
- **Review**: Manual code review approval

Sources: [pyproject.toml:42-99](), [CONTRIBUTING.md:28-34]()

## Development Tools Integration

### Command Line Interface

The project provides a command-line entry point through the `capybility-learning` script, which maps to the `camel:main` module. This allows developers to run benchmarks and tests directly from the command line after installation.

### Interactive Development

For exploratory development and analysis:

- **JupyterLab**: Interactive notebook environment for data analysis
- **IPython**: Enhanced Python REPL for development
- **Analysis Pipeline**: Integration with pandas, matplotlib, and seaborn for visualization

### Build System

The project uses modern Python packaging with `hatchling` as the build backend, ensuring reproducible builds and easy distribution.

Sources: [pyproject.toml:21-26]()

---

