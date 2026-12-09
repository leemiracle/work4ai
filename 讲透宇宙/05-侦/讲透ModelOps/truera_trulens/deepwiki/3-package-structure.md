<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 3 Package Structure · fetched 2026-11-28 -->

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/meta.yaml](src/apps/langchain/meta.yaml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/langgraph/meta.yaml](src/apps/langgraph/meta.yaml)
- [src/apps/langgraph/pyproject.toml](src/apps/langgraph/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/meta.yaml](src/connectors/snowflake/meta.yaml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/meta.yaml](src/core/meta.yaml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/dashboard/meta.yaml](src/dashboard/meta.yaml)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/meta.yaml](src/feedback/meta.yaml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/otel/semconv/meta.yaml](src/otel/semconv/meta.yaml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/meta.yaml](src/providers/cortex/meta.yaml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)

</details>



This document describes the modular package architecture of TruLens, including the meta package aggregation strategy, dependency management with Poetry, and the organization of core and extension packages. For details on specific framework integrations, see [Framework Integration Packages](#3.3). For provider-specific implementations, see [LLM Provider Packages](#3.4). For information about Snowflake-specific features, see [Snowflake Integration](#4).

## Modular Architecture Overview

TruLens employs a layered package architecture where each component is distributed as an independent package. This allows users to install only the components they need while maintaining clean dependency boundaries. All packages share a common version number and are managed within a Poetry workspace.

**Package Structure Diagram**

```mermaid
graph TB
    subgraph "Meta Package Layer"
        trulens["trulens<br/>Meta Package"]
    end
    
    subgraph "Core Layer"
        trulens-core["trulens-core<br/>Instrumentation & DB"]
        trulens-otel-semconv["trulens-otel-semconv<br/>OTEL Conventions"]
        trulens-feedback["trulens-feedback<br/>Evaluation Functions"]
        trulens-dashboard["trulens-dashboard<br/>Streamlit UI"]
    end
    
    subgraph "Framework Integration Layer"
        langchain["trulens-apps-langchain"]
        langgraph["trulens-apps-langgraph"]
        llamaindex["trulens-apps-llamaindex"]
        nemo["trulens-apps-nemo<br/>DEPRECATED"]
    end
    
    subgraph "Provider Integration Layer"
        openai["trulens-providers-openai"]
        bedrock["trulens-providers-bedrock"]
        cortex["trulens-providers-cortex"]
        huggingface["trulens-providers-huggingface"]
        litellm["trulens-providers-litellm"]
        langchain-prov["trulens-providers-langchain"]
        google["trulens-providers-google"]
    end
    
    subgraph "Connector Layer"
        snowflake["trulens-connectors-snowflake"]
    end
    
    trulens --> trulens-core
    trulens --> trulens-feedback
    trulens --> trulens-dashboard
    trulens --> trulens-otel-semconv
    
    trulens-feedback --> trulens-core
    trulens-dashboard --> trulens-core
    trulens-core --> trulens-otel-semconv
    
    langchain --> trulens-core
    langgraph --> trulens-core
    langgraph --> langchain
    llamaindex --> trulens-core
    llamaindex --> langchain
    nemo --> trulens-core
    nemo --> langchain
    
    openai --> trulens-core
    openai --> trulens-feedback
    bedrock --> trulens-core
    bedrock --> trulens-feedback
    cortex --> trulens-core
    cortex --> trulens-feedback
    huggingface --> trulens-core
    huggingface --> trulens-feedback
    litellm --> trulens-core
    litellm --> trulens-feedback
    langchain-prov --> trulens-core
    langchain-prov --> trulens-feedback
    google --> trulens-core
    
    snowflake --> trulens-core
```

Sources: [pyproject.toml:1-160](), [Diagram 2 from context]()

The dependency graph above shows that:
- All packages ultimately depend on `trulens-core`
- Provider packages additionally depend on `trulens-feedback`
- Framework integration packages may depend on other framework packages (e.g., `trulens-apps-langgraph` depends on `trulens-apps-langchain`)
- The meta package `trulens` aggregates core functionality

## Meta Package: trulens

The `trulens` meta package serves as an aggregator that pulls together the essential components for most users. It is defined in the root `pyproject.toml` and includes required dependencies plus optional dependency groups.

**Required Dependencies**

The meta package always installs:
- `trulens-core` (^2.0.0)
- `trulens-feedback` (^2.0.0)
- `trulens-dashboard` (^2.0.0) with `full` extras
- `trulens-otel-semconv` (^2.0.0)
- `trulens_eval` (^2.0.0) for backward compatibility (to be removed)

**Optional Dependency Groups**

The meta package defines Poetry dependency groups for extended functionality:

| Group | Packages Included | Purpose |
|-------|------------------|---------|
| `apps` | `trulens-apps-langchain`<br/>`trulens-apps-langgraph`<br/>`trulens-apps-llamaindex` | Framework integrations |
| `providers` | `trulens-providers-openai`<br/>`trulens-providers-bedrock`<br/>`trulens-providers-cortex`<br/>`trulens-providers-huggingface`<br/>`trulens-providers-litellm`<br/>`trulens-providers-langchain`<br/>`trulens-providers-google` | LLM provider integrations |
| `connectors` | `trulens-connectors-snowflake` | Data platform connectors |
| `snowflake` | `trulens-connectors-snowflake` | Snowflake-specific functionality |
| `dev` | `pre-commit`, `ruff`, `mypy`, `pytest-*` | Development tools |
| `docs` | `mkdocs`, `mkdocstrings`, `mkdocs-jupyter` | Documentation generation |

Sources: [pyproject.toml:29-93]()

Users can install the meta package with specific groups:

```bash
# Base installation (core + feedback + dashboard + otel-semconv)
pip install trulens

# With all providers
poetry install --with providers

# With Snowflake support
poetry install --with snowflake

# Development environment
poetry install --with dev,docs,apps,providers,connectors
```

## Poetry Workspace Structure

The repository uses Poetry workspaces to manage multiple packages in a monorepo. The root `poetry.lock` file provides unified dependency resolution across all packages.

**Workspace Layout**

```mermaid
graph TB
    root["Root pyproject.toml<br/>trulens meta package"]
    
    subgraph src["src/ directory"]
        core["core/pyproject.toml<br/>trulens-core"]
        feedback["feedback/pyproject.toml<br/>trulens-feedback"]
        dashboard["dashboard/pyproject.toml<br/>trulens-dashboard"]
        otel["otel/semconv/pyproject.toml<br/>trulens-otel-semconv"]
        
        subgraph apps["apps/"]
            langchain-app["langchain/pyproject.toml"]
            langgraph-app["langgraph/pyproject.toml"]
            llamaindex-app["llamaindex/pyproject.toml"]
            nemo-app["nemo/pyproject.toml"]
        end
        
        subgraph providers["providers/"]
            openai-prov["openai/pyproject.toml"]
            bedrock-prov["bedrock/pyproject.toml"]
            cortex-prov["cortex/pyproject.toml"]
            huggingface-prov["huggingface/pyproject.toml"]
            litellm-prov["litellm/pyproject.toml"]
            langchain-prov["langchain/pyproject.toml"]
            google-prov["google/pyproject.toml"]
        end
        
        subgraph connectors["connectors/"]
            snowflake-conn["snowflake/pyproject.toml"]
        end
    end
    
    lock["poetry.lock<br/>Unified lock file"]
    
    root --> core
    root --> feedback
    root --> dashboard
    root --> otel
    root --> langchain-app
    root --> langgraph-app
    root --> llamaindex-app
    root --> lock
```

Sources: [pyproject.toml:1-160]()

Each package directory contains:
- `pyproject.toml`: Package metadata and dependencies
- Package source code in a `trulens/` subdirectory
- Optional `meta.yaml` for Conda distribution

**Development Dependencies**

Development dependencies use `path` references with `develop = true` to enable local editable installs:

```toml
[tool.poetry.group.required.dependencies]
trulens-core = { path = "src/core", develop = true }
trulens-feedback = { path = "src/feedback", develop = true }
trulens-dashboard = { path = "src/dashboard", develop = true }
trulens-otel-semconv = { path = "src/otel/semconv", develop = true }

[tool.poetry.group.apps.dependencies]
trulens-apps-langchain = { path = "src/apps/langchain", develop = true }
trulens-apps-langgraph = { path = "src/apps/langgraph", develop = true }
trulens-apps-llamaindex = { path = "src/apps/llamaindex", develop = true }
```

This allows changes to propagate immediately during development without reinstallation.

Sources: [pyproject.toml:97-104](), [pyproject.toml:71-77]()

## Package Naming Convention

All TruLens packages follow a consistent naming pattern that maps to Python module structure:

| Package Name (PyPI) | Python Import | Purpose |
|---------------------|---------------|---------|
| `trulens-core` | `import trulens.core` | Core instrumentation and database |
| `trulens-otel-semconv` | `import trulens.otel.semconv` | OpenTelemetry semantic conventions |
| `trulens-feedback` | `import trulens.feedback` | Evaluation function implementations |
| `trulens-dashboard` | `import trulens.dashboard` | Streamlit dashboard UI |
| `trulens-apps-langchain` | `import trulens.apps.langchain` | LangChain integration |
| `trulens-apps-langgraph` | `import trulens.apps.langgraph` | LangGraph integration |
| `trulens-apps-llamaindex` | `import trulens.apps.llamaindex` | LlamaIndex integration |
| `trulens-providers-openai` | `import trulens.providers.openai` | OpenAI provider |
| `trulens-providers-bedrock` | `import trulens.providers.bedrock` | AWS Bedrock provider |
| `trulens-providers-cortex` | `import trulens.providers.cortex` | Snowflake Cortex provider |
| `trulens-providers-huggingface` | `import trulens.providers.huggingface` | HuggingFace provider |
| `trulens-providers-litellm` | `import trulens.providers.litellm` | LiteLLM provider |
| `trulens-providers-langchain` | `import trulens.providers.langchain` | LangChain models provider |
| `trulens-providers-google` | `import trulens.providers.google` | Google APIs provider |
| `trulens-connectors-snowflake` | `import trulens.connectors.snowflake` | Snowflake connector |

All packages use the `trulens` namespace, enabling a consistent import structure. Package distribution names use hyphens (`-`) while Python modules use dots (`.`).

Sources: [src/core/pyproject.toml:16-18](), [src/feedback/pyproject.toml:16-18](), [src/dashboard/pyproject.toml:16-18]()

## Version Strategy and Python Support

All packages in the TruLens ecosystem share the same version number (`2.7.0` as of this documentation). This unified versioning simplifies dependency management and ensures compatibility across packages.

**Version Constraints Table**

```mermaid
graph LR
    subgraph "Version 2.7.0"
        all["All Packages"]
    end
    
    subgraph "Python Support"
        py39["Python 3.9"]
        py310["Python 3.10"]
        py311["Python 3.11"]
        py312["Python 3.12"]
        py313["Python 3.13"]
    end
    
    subgraph "Restrictions"
        cortex["trulens-providers-cortex<br/><3.13"]
        snowflake["trulens-connectors-snowflake<br/><3.13"]
        google["trulens-providers-google<br/>>3.9"]
        dashboard["trulens-dashboard<br/>!=3.9.7"]
        meta["trulens (meta)<br/>>=3.10"]
    end
    
    all --> py39
    all --> py310
    all --> py311
    all --> py312
    
    cortex -.->|excluded| py313
    snowflake -.->|excluded| py313
    google -.->|excluded| py39
    meta -.->|excluded| py39
```

**Python Version Support by Package**

| Package | Minimum | Maximum | Notes |
|---------|---------|---------|-------|
| `trulens` (meta) | 3.10 | — | Meta package requires 3.10+ |
| `trulens-core` | 3.9 | — | Broadest compatibility |
| `trulens-otel-semconv` | 3.9 | — | |
| `trulens-feedback` | 3.9 | — | |
| `trulens-dashboard` | 3.9 | — | Excludes 3.9.7 |
| `trulens-apps-*` | 3.9 | — | |
| `trulens-providers-openai` | 3.9 | — | |
| `trulens-providers-bedrock` | 3.9 | — | |
| `trulens-providers-cortex` | 3.9 | <3.13 | Snowflake SDK limitation |
| `trulens-providers-huggingface` | 3.9 | — | |
| `trulens-providers-litellm` | 3.9 | — | |
| `trulens-providers-langchain` | 3.9 | — | |
| `trulens-providers-google` | >3.9 | — | Requires 3.10+ |
| `trulens-connectors-snowflake` | 3.9 | <3.13 | Snowflake SDK limitation |

Sources: [pyproject.toml:30](), [src/core/pyproject.toml:30](), [src/providers/cortex/pyproject.toml:30](), [src/connectors/snowflake/pyproject.toml:36]()

**Dependency Version Patterns**

TruLens uses caret (`^`) version constraints for most dependencies, which allow compatible updates:

```toml
# Core dependencies use caret constraints
trulens-core = { version = "^2.0.0" }      # Allows 2.0.0 to <3.0.0
trulens-feedback = { version = "^2.0.0" }
pydantic = "^2.4.2"                        # Allows 2.4.2 to <3.0.0
sqlalchemy = "^2.0"                        # Allows 2.0.x to <3.0.0

# External frameworks use explicit ranges
langchain = ">=1.0.0"                      # Minimum version only
langchain-core = ">=1.0.0"
openai = ">=1.52.1,<2.0.0"                # Explicit upper bound
```

Sources: [src/core/pyproject.toml:29-49](), [src/apps/langchain/pyproject.toml:36-38](), [src/providers/openai/pyproject.toml:33]()

## Core Package Dependency Chain

Each package in the core layer has specific external dependencies beyond its TruLens dependencies:

**trulens-otel-semconv Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9"
opentelemetry-semantic-conventions = ">=0.36b0"
```

This is the foundational package with minimal external dependencies, providing OpenTelemetry semantic conventions.

Sources: [src/otel/semconv/meta.yaml:28-30]()

**trulens-core Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-otel-semconv = { version = "^2.0.0" }
opentelemetry-api = ">=1.23.0"
opentelemetry-sdk = ">=1.23.0"
opentelemetry-proto = ">=1.23.0"
numpy = ">=1.23.0"
munch = ">=2.5.0,<5.0.0"
dill = "^0.3.8"
typing_extensions = "^4.9"
pydantic = "^2.4.2"
pandas = ">=1.0.0"
rich = "^13.6.0"
sqlalchemy = "^2.0"
alembic = "^1.8.1"
nest-asyncio = "^1.5"
python-dotenv = ">=0.21,<2.0"
requests = "^2.31"
packaging = ">=23.0"
importlib-resources = "^6.0"
wrapt = ">=1.17.0"
```

Core provides instrumentation, database abstraction, schema definitions, and serialization utilities.

Sources: [src/core/pyproject.toml:29-49]()

**trulens-feedback Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-core = { version = "^2.0.0" }
nltk = "^3.9.1"
pydantic = "^2.4.2"
numpy = ">=1.23.0"
scikit-learn = "^1.3.0"
scipy = "^1.11.1"
requests = "^2.31"
```

Feedback implements evaluation functions and includes NLP and ML libraries.

Sources: [src/feedback/pyproject.toml:29-37]()

**trulens-dashboard Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9,!=3.9.7"
trulens-core = { version = "^2.0.0" }
ipywidgets = ">=7.1.2"
jupyter = "^1"
pandas = ">=1.0.0"
psutil = "^5.9"
rich = "^13.6"
plotly = "^6.0.0"
streamlit = "^1.35"
traitlets = "^5.0.5"
packaging = ">=23.0"

streamlit-aggrid = { version = ">=1.0.5,<1.1.8", optional = true }

[tool.poetry.extras]
full = ["streamlit-aggrid"]
```

Dashboard provides the Streamlit UI with visualization dependencies. The `full` extra adds `streamlit-aggrid` for enhanced table display.

Sources: [src/dashboard/pyproject.toml:29-47]()

## Extension Package Patterns

Extension packages follow consistent patterns in their dependencies:

**Framework Integration Pattern**

Framework integration packages depend on:
1. `trulens-core` (^2.0.0)
2. The target framework with appropriate version constraints
3. `pydantic` for schema validation

Example for `trulens-apps-langchain`:

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-core = { version = "^2.0.0" }
langchain = ">=1.0.0"
langchain-core = ">=1.0.0"
langchain-community = ">=0.3.0"
pydantic = "^2.4.2"
```

Sources: [src/apps/langchain/pyproject.toml:29-39]()

**Provider Integration Pattern**

Provider packages depend on:
1. `trulens-core` (^2.0.0)
2. `trulens-feedback` (^2.0.0)
3. Provider-specific SDK

Example for `trulens-providers-openai`:

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-core = { version = "^2.0.0" }
trulens-feedback = { version = "^2.0.0" }
openai = ">=1.52.1,<2.0.0"
langchain-community = ">=0.3.29"
```

Sources: [src/providers/openai/pyproject.toml:29-34]()

**Connector Pattern**

Connector packages depend on:
1. `trulens-core` (^2.0.0)
2. Platform-specific SDKs

Example for `trulens-connectors-snowflake`:

```toml
[tool.poetry.dependencies]
python = "^3.9,<3.13"
trulens-core = { version = "^2.0.0" }
snowflake-snowpark-python = { version = "^1.18" }
snowflake-sqlalchemy = { version = "^1.6" }
```

Sources: [src/connectors/snowflake/pyproject.toml:35-39]()

## Conda Package Distribution

In addition to PyPI distribution, TruLens packages are distributed via Conda. Each package directory contains a `meta.yaml` file defining the Conda recipe.

**meta.yaml Structure Example**

```yaml
{% set name = "trulens-core" %}
{% set pyname = name.replace('-', '.') %}
{% set version = "2.7.0" %}

package:
  name: {{ name|lower }}
  version: {{ version }}

source:
  {% if environ.get('CONDA_SOURCE_USE_PATH') == '1' %}
  path: ./
  {% else %}
  url: https://pypi.io/packages/source/{{ name[0] }}/{{ name }}/{{ name.replace('-', '_') }}-{{ version }}.tar.gz
  sha256: e26f4668557268cbc14fe03c3a7bb9f7f4ea49871ea89d3f05355b085458cca3
  {% endif %}

build:
  noarch: python
  script: {{ PYTHON }} -m pip install . -vv --no-deps --no-build-isolation
  number: 0

requirements:
  host:
    - python >=3.9,<3.13
    - poetry-core <2.0.0
    - pip
  run:
    - python >=3.9,<3.13
    - trulens-otel-semconv >=2.0.0, <3.0.0
    - opentelemetry-api >=1.23.0
    # ... additional dependencies
```

Sources: [src/core/meta.yaml:1-73]()

**Conda Build Process**

The `meta.yaml` files support two build modes:
1. **Local Development**: Set `CONDA_SOURCE_USE_PATH=1` to build from local sources
2. **Release Build**: Fetch from PyPI using URL and SHA256 hash

All Conda packages are `noarch: python`, meaning they are platform-independent Python packages.

**Conda vs PyPI Dependency Differences**

Conda recipes use slightly different version constraint syntax:

| PyPI (pyproject.toml) | Conda (meta.yaml) |
|-----------------------|-------------------|
| `^2.0.0` | `>=2.0.0, <3.0.0` |
| `^1.23.0` | `>=1.23.0` |
| `>=1.0.0` | `>=1.0.0` |

Conda recipes explicitly spell out version ranges that Poetry's caret syntax implies.

Sources: [src/core/meta.yaml:28-53](), [src/feedback/meta.yaml:28-36](), [src/dashboard/meta.yaml:28-44]()

## Special Package: trulens-connectors-snowflake

The Snowflake connector package has unique packaging requirements due to server-side evaluation support. It includes pre-built ZIP files containing staged dependencies.

**Package Includes**

```toml
packages = [
  { include = "trulens" },
]
include = [
  { path = "trulens/data/snowflake_stage_zips/*.zip", format = ["sdist", "wheel"] },
]
```

The `include` directive ensures that ZIP files in `trulens/data/snowflake_stage_zips/` are bundled in both source distributions and wheels. These ZIPs contain packages needed for server-side evaluation within Snowflake stored procedures.

Sources: [src/connectors/snowflake/pyproject.toml:16-24]()

## Deprecated Package: trulens-apps-nemo

The `trulens-apps-nemo` package for NeMo Guardrails integration has been deprecated and removed from the main branch due to dependency conflicts:

```toml
# NOTE: trulens-apps-nemo has been DEPRECATED and removed from this branch
# due to incompatibility with langchain>=1.0.0
# nemoguardrails requires langchain<0.4.0 which conflicts with langgraph's requirement of langchain>=1.0.0
```

The package still exists in the repository for historical compatibility but is not included in the meta package's `apps` group. It requires `langchain<0.4.0`, which conflicts with LangGraph's requirement of `langchain>=1.0.0`.

Sources: [pyproject.toml:75-77](), [src/apps/nemo/pyproject.toml:29-41]()

## Development vs. Production Dependencies

Each package separates development dependencies into optional groups:

```toml
[tool.poetry.group.dev]
optional = true

[tool.poetry.group.dev.dependencies]
trulens-core = { path = "../core" }
trulens-feedback = { path = "../feedback" }
```

In production (PyPI/Conda), packages depend on published versions. In development, they use local path references. This is managed by the `dev` group being optional and only used during development.

The pattern ensures:
- **Development**: Local changes propagate immediately via editable installs
- **Production**: Published versions with proper version constraints

Sources: [src/providers/openai/pyproject.toml:36-38](), [src/apps/langchain/pyproject.toml:41-42]()

## Package Publication Workflow

The unified version strategy simplifies releases:

1. **Version Bump**: Update version in all `pyproject.toml` and `meta.yaml` files
2. **Lock File Update**: Run `poetry lock` to update `poetry.lock`
3. **Build Packages**: Use `poetry build` for each package
4. **Publish to PyPI**: Use `poetry publish` or `twine`
5. **Build Conda Packages**: Use `conda build` with each `meta.yaml`
6. **Publish to Conda**: Upload to Anaconda channel

The root `pyproject.toml` version serves as the source of truth for all packages.

Sources: [pyproject.toml:9](), [src/core/pyproject.toml:9](), [src/core/meta.yaml:3]()

---

