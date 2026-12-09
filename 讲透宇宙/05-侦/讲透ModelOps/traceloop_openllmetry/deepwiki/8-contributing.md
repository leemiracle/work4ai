<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 8 Contributing · fetched 2026-11-28 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/poetry.lock](packages/opentelemetry-instrumentation-anthropic/poetry.lock)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-chromadb/poetry.lock](packages/opentelemetry-instrumentation-chromadb/poetry.lock)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-cohere/poetry.lock](packages/opentelemetry-instrumentation-cohere/poetry.lock)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-haystack/poetry.lock](packages/opentelemetry-instrumentation-haystack/poetry.lock)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/poetry.lock](packages/opentelemetry-instrumentation-langchain/poetry.lock)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-llamaindex/poetry.lock](packages/opentelemetry-instrumentation-llamaindex/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/poetry.lock](packages/opentelemetry-instrumentation-openai/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/poetry.lock](packages/opentelemetry-instrumentation-pinecone/poetry.lock)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/poetry.lock](packages/opentelemetry-instrumentation-weaviate/poetry.lock)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/sample-app/poetry.lock](packages/sample-app/poetry.lock)
- [packages/sample-app/pyproject.toml](packages/sample-app/pyproject.toml)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/poetry.lock](packages/traceloop-sdk/poetry.lock)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document provides technical guidance for contributing to the OpenLLMetry project, including development environment setup, testing practices, code quality standards, and the process for adding new instrumentation packages. For an overview of the project architecture, see [Architecture](#1.2). For usage examples, see [Getting Started](#2).

---

## Development Environment Setup

OpenLLMetry uses Poetry for dependency management across all packages in the monorepo. The development environment requires Python 3.10+ and Poetry 2.0+.

### Prerequisites and Installation

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Clone repository
git clone https://github.com/traceloop/openllmetry
cd openllmetry

# Install SDK with all development dependencies
cd packages/traceloop-sdk
poetry install --with dev,test
```

Each instrumentation package can be developed independently with its own virtual environment:

```bash
cd packages/opentelemetry-instrumentation-openai
poetry install --with dev,test
```

### Path Dependencies for Development

The monorepo uses path dependencies with `develop=true` to enable cross-package development. This allows changes in one package to be immediately reflected in dependent packages without reinstallation.

Example from [packages/traceloop-sdk/pyproject.toml:39-68]():
```toml
opentelemetry-instrumentation-openai = { path = "../opentelemetry-instrumentation-openai", develop = true }
opentelemetry-instrumentation-anthropic = { path = "../opentelemetry-instrumentation-anthropic", develop = true }
```

When working on an instrumentation package, changes are live-reloaded in the SDK or sample app without requiring `poetry install`.

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/sample-app/pyproject.toml

---

## Monorepo Structure and Package Organization

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        CHANGELOG["CHANGELOG.md"]
        CONTRIBUTING["CONTRIBUTING.md"]
    end
    
    subgraph "packages/ Directory"
        SDK["traceloop-sdk/"]
        SampleApp["sample-app/"]
        
        subgraph "Instrumentation Packages (40+)"
            OpenAI["opentelemetry-instrumentation-openai/"]
            Anthropic["opentelemetry-instrumentation-anthropic/"]
            LangChain["opentelemetry-instrumentation-langchain/"]
            Pinecone["opentelemetry-instrumentation-pinecone/"]
            OtherInst["... 36 more packages"]
        end
    end
    
    subgraph "Standard Package Structure"
        PyProject["pyproject.toml<br/>- dependencies<br/>- dev dependencies<br/>- entry points"]
        PoetryLock["poetry.lock<br/>- locked dependencies"]
        SourceCode["opentelemetry/instrumentation/X/<br/>- __init__.py<br/>- instrumentor.py<br/>- version.py"]
        Tests["tests/<br/>- test_*.py<br/>- cassettes/ (vcrpy)"]
        PackageREADME["README.md"]
    end
    
    SDK --> OpenAI
    SDK --> Anthropic
    SDK --> LangChain
    SampleApp --> SDK
    SampleApp --> OpenAI
    
    OpenAI --> PyProject
    OpenAI --> PoetryLock
    OpenAI --> SourceCode
    OpenAI --> Tests
    OpenAI --> PackageREADME
```

### Package Versioning

All packages in the monorepo share the same version number, synchronized across releases. The current version is `0.50.1` as defined in [packages/traceloop-sdk/pyproject.toml:11]().

Version files are maintained at `opentelemetry/instrumentation/X/version.py` for each package:
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/version.py]()
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py]()

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/opentelemetry-instrumentation-*/pyproject.toml, CHANGELOG.md

---

## Testing Infrastructure

### Testing Stack

OpenLLMetry uses a comprehensive testing infrastructure:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **pytest** | Test runner | [packages/traceloop-sdk/pyproject.toml:80]() |
| **pytest-sugar** | Enhanced test output | [packages/traceloop-sdk/pyproject.toml:81]() |
| **pytest-asyncio** | Async test support | [packages/traceloop-sdk/pyproject.toml:93]() |
| **pytest-recording** | HTTP interaction recording | [packages/traceloop-sdk/pyproject.toml:91]() |
| **vcrpy** | HTTP cassette recording | [packages/traceloop-sdk/pyproject.toml:90]() |
| **coverage.py** | Code coverage analysis | [packages/traceloop-sdk/pyproject.toml:1-7]() |

### Coverage Configuration

Branch coverage is required for all packages. Configuration from [packages/traceloop-sdk/pyproject.toml:1-7]():

```toml
[tool.coverage.run]
branch = true
source = ["traceloop/sdk"]

[tool.coverage.report]
exclude_lines = ["if TYPE_CHECKING:"]
show_missing = true
```

Type checking blocks are excluded from coverage as they only run during static analysis.

### HTTP Recording with VCRpy

Tests use VCRpy to record and replay HTTP interactions, avoiding the need for live API keys during CI/CD:

```mermaid
sequenceDiagram
    participant Test as "Test Suite"
    participant VCRpy as "VCRpy"
    participant Cassette as "cassettes/*.yaml"
    participant API as "External API"
    
    Test->>VCRpy: @pytest.mark.vcr()
    
    alt First Run (Recording Mode)
        VCRpy->>API: Make real HTTP request
        API-->>VCRpy: Real response
        VCRpy->>Cassette: Save request/response
        VCRpy-->>Test: Return response
    else Subsequent Runs (Replay Mode)
        VCRpy->>Cassette: Load recorded interaction
        VCRpy-->>Test: Return cached response
        Note over API: No network call made
    end
    
    Test->>Test: Assert on response
```

Cassette files are stored in `tests/cassettes/` directories within each instrumentation package.

### Running Tests

```bash
# Run all tests for a package
cd packages/opentelemetry-instrumentation-openai
poetry run pytest

# Run with coverage
poetry run pytest --cov=opentelemetry/instrumentation/openai --cov-report=html

# Run in recording mode (requires API keys)
poetry run pytest --record-mode=rewrite

# Run async tests
poetry run pytest -v  # pytest-asyncio handles async automatically
```

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/opentelemetry-instrumentation-*/pyproject.toml, packages/opentelemetry-instrumentation-*/tests/

---

## Code Quality Standards

### Formatting and Linting

Code quality is enforced through automated tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **autopep8** | Auto-formatting | [packages/traceloop-sdk/pyproject.toml:78]() |
| **flake8** | Linting | [packages/traceloop-sdk/pyproject.toml:79]() |
| **mypy** | Type checking | [packages/traceloop-sdk/pyproject.toml:102-140]() |

### MyPy Configuration

Type checking is configured with strict settings in [packages/traceloop-sdk/pyproject.toml:102-128]():

```toml
[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
check_untyped_defs = true
strict_equality = true
namespace_packages = true
explicit_package_bases = true
plugins = ["pydantic.mypy"]
```

Certain directories are excluded from type checking as legacy code is gradually migrated to full type coverage.

### Pre-Commit Workflow

```mermaid
graph LR
    Edit["Edit Code"]
    Format["autopep8<br/>Auto-format"]
    Lint["flake8<br/>Check Style"]
    TypeCheck["mypy<br/>Type Check"]
    Test["pytest<br/>Run Tests"]
    Coverage["coverage<br/>Check Coverage"]
    Commit["git commit"]
    
    Edit --> Format
    Format --> Lint
    Lint --> TypeCheck
    TypeCheck --> Test
    Test --> Coverage
    Coverage --> Commit
    
    Lint -->|Errors| Edit
    TypeCheck -->|Errors| Edit
    Test -->|Failures| Edit
    Coverage -->|Insufficient| Edit
```

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/opentelemetry-instrumentation-*/pyproject.toml

---

## Adding New Instrumentation Packages

### Package Structure Template

New instrumentation packages follow a standard structure:

```
packages/opentelemetry-instrumentation-{target}/
├── pyproject.toml
├── poetry.lock
├── README.md
└── opentelemetry/
    └── instrumentation/
        └── {target}/
            ├── __init__.py
            ├── instrumentor.py
            ├── version.py
            └── (implementation files)
└── tests/
    ├── test_*.py
    └── cassettes/
        └── *.yaml
```

### Creating pyproject.toml

Standard configuration for new instrumentations:

```toml
[tool.poetry]
name = "opentelemetry-instrumentation-{target}"
version = "0.50.1"  # Match current version
description = "OpenTelemetry {Target} instrumentation"
authors = [
  "Gal Kleinman <gal@traceloop.com>",
  "Nir Gazit <nir@traceloop.com>",
  "Tomer Friedman <tomer@traceloop.com>",
]
repository = "https://github.com/traceloop/openllmetry/tree/main/packages/opentelemetry-instrumentation-{target}"
license = "Apache-2.0"
readme = "README.md"

[tool.poetry.dependencies]
python = ">=3.9,<4"
opentelemetry-api = "^1.38.0"
opentelemetry-instrumentation = ">=0.59b0"
opentelemetry-semantic-conventions = ">=0.59b0"
opentelemetry-semantic-conventions-ai = "^0.4.13"

[tool.poetry.group.dev.dependencies]
autopep8 = "^2.2.0"
flake8 = "7.0.0"
pytest = "^8.2.2"
pytest-sugar = "1.0.0"

[tool.poetry.group.test.dependencies]
pytest = "^8.2.2"
vcrpy = "^6.0.1"
pytest-recording = "^0.13.1"
opentelemetry-sdk = "^1.38.0"
# Add target library dependency here

[tool.poetry.extras]
instruments = ["{target-library}"]

[tool.poetry.plugins."opentelemetry_instrumentor"]
{target_library} = "opentelemetry.instrumentation.{target}:{Target}Instrumentor"
```

Key elements:
- **Entry point plugin**: Registers instrumentor in `opentelemetry_instrumentor` group [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54]()
- **Extras group**: Allows `pip install package[instruments]` to install target library
- **Consistent dependencies**: All instrumentations use same OpenTelemetry version constraints

### Implementing the Instrumentor

Create `instrumentor.py` implementing `BaseInstrumentor`:

```mermaid
graph TB
    BaseInstrumentor["opentelemetry.instrumentation.instrumentor.BaseInstrumentor"]
    CustomInstrumentor["{Target}Instrumentor"]
    
    instrument_method["instrumentation_dependencies()<br/>returns target library version"]
    instrument_impl["_instrument(kwargs)<br/>patches target library"]
    uninstrument_impl["_uninstrument(kwargs)<br/>removes patches"]
    
    BaseInstrumentor --> CustomInstrumentor
    CustomInstrumentor --> instrument_method
    CustomInstrumentor --> instrument_impl
    CustomInstrumentor --> uninstrument_impl
    
    instrument_impl --> wrap["wrapt.wrap_function_wrapper()"]
    instrument_impl --> patch["Patch target methods"]
    
    patch --> create_span["Create OpenTelemetry span"]
    patch --> set_attributes["Set semantic convention attributes"]
    patch --> handle_errors["Handle exceptions"]
    patch --> end_span["End span"]
```

Required methods:
- `instrumentation_dependencies()`: Returns target library version requirement
- `_instrument(kwargs)`: Patches target library methods
- `_uninstrument(kwargs)`: Removes patches

### Registering in Traceloop SDK

Add path dependency to [packages/traceloop-sdk/pyproject.toml]():

```toml
opentelemetry-instrumentation-{target} = { path = "../opentelemetry-instrumentation-{target}", develop = true }
```

Add enum entry to SDK's instruments system for selective instrumentation control.

**Sources:** packages/opentelemetry-instrumentation-*/pyproject.toml, packages/traceloop-sdk/pyproject.toml

---

## Release Process

### Version Synchronization

```mermaid
graph LR
    ChangeCode["Code Changes"]
    UpdateVersion["Update version.py<br/>in all packages"]
    UpdateChangelog["Update CHANGELOG.md"]
    Commit["Commit & Tag"]
    Build["poetry build<br/>for each package"]
    Publish["poetry publish<br/>to PyPI"]
    
    ChangeCode --> UpdateVersion
    UpdateVersion --> UpdateChangelog
    UpdateChangelog --> Commit
    Commit --> Build
    Build --> Publish
```

### Changelog Format

The changelog follows conventional commit format, categorized by change type:

- **Feat**: New features
- **Fix**: Bug fixes
- **Breaking**: Breaking changes

Example from [CHANGELOG.md:1-12]():

```markdown
## v0.50.1 (2025-12-16)

### Fix

- **sample-app**: lint fix (#3522)

## v0.50.0 (2025-12-15)

### Feat

- **guardrail**: Add guardrail decorator (#3521)
```

Each entry includes:
- Scope (package name)
- Description
- Pull request number

### Building and Publishing

```bash
# Build all packages
for dir in packages/opentelemetry-instrumentation-*/; do
  cd "$dir"
  poetry build
  cd ../..
done

cd packages/traceloop-sdk
poetry build

# Publish (requires PyPI credentials)
poetry publish
```

All 40+ packages are published to PyPI with synchronized version numbers, allowing users to install:
- Individual instrumentations: `pip install opentelemetry-instrumentation-openai`
- SDK with all instrumentations: `pip install traceloop-sdk`
- With extras: `pip install opentelemetry-instrumentation-openai[instruments]`

**Sources:** CHANGELOG.md, packages/*/pyproject.toml

---

## Development Workflow Diagram

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork"]
    Branch["Create Feature Branch"]
    
    Setup["poetry install<br/>Setup Environment"]
    
    subgraph "Development Loop"
        Code["Write Code"]
        Format["autopep8 format"]
        Lint["flake8 lint"]
        Type["mypy type check"]
        Test["pytest with coverage"]
        Record["pytest --record-mode<br/>Update cassettes if needed"]
    end
    
    Commit["git commit"]
    Push["git push"]
    PR["Create Pull Request"]
    
    subgraph "CI/CD Pipeline"
        CILint["CI: Linting"]
        CIType["CI: Type Checking"]
        CITest["CI: Tests (all Python versions)"]
        CICoverage["CI: Coverage Report"]
    end
    
    Review["Code Review"]
    Merge["Merge to main"]
    Release["Release Process"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Setup
    Setup --> Code
    
    Code --> Format
    Format --> Lint
    Lint --> Type
    Type --> Test
    Test --> Record
    Record --> Commit
    
    Commit --> Code
    Commit --> Push
    
    Push --> PR
    PR --> CILint
    CILint --> CIType
    CIType --> CITest
    CITest --> CICoverage
    CICoverage --> Review
    
    Review -->|Changes Requested| Code
    Review -->|Approved| Merge
    Merge --> Release
```

**Sources:** README.md, packages/*/pyproject.toml, .github/ (implied CI/CD)

---

## Community and Support

For questions and discussions:
- **Slack**: Join the [Traceloop Slack](https://traceloop.com/slack) community
- **GitHub Issues**: Report bugs at [GitHub Issues](https://github.com/traceloop/openllmetry/issues)
- **GitHub Discussions**: Ask questions at [GitHub Discussions](https://github.com/traceloop/openllmetry/discussions)
- **Pairing Sessions**: Book a pairing session via email to learn the codebase

As noted in [README.md:176-181](), the project welcomes contributions of all sizes and offers pairing sessions for new contributors.

**Sources:** README.md