<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 7 Development and Deployment · fetched 2026-11-28 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure_pipelines/README.md](.azure_pipelines/README.md)
- [.azure_pipelines/ci-docs-pr.yaml](.azure_pipelines/ci-docs-pr.yaml)
- [.azure_pipelines/ci-eval-pr.yaml](.azure_pipelines/ci-eval-pr.yaml)
- [Makefile](Makefile)
- [src/core/trulens/core/database/connector/default.py](src/core/trulens/core/database/connector/default.py)
- [src/core/trulens/core/database/exceptions.py](src/core/trulens/core/database/exceptions.py)
- [src/core/trulens/core/database/legacy/migration.py](src/core/trulens/core/database/legacy/migration.py)
- [tests/Jenkinsfile](tests/Jenkinsfile)
- [tests/e2e/golden/dummy.json](tests/e2e/golden/dummy.json)
- [tests/e2e/test_tru_session.py](tests/e2e/test_tru_session.py)

</details>



This section documents the infrastructure and workflows for developing, testing, building, and deploying TruLens itself. If you are a TruLens **user** looking to integrate TruLens into your application, see the Core Architecture documentation ([#2](#2)). If you are looking for information on using the TruLens Python SDK, see User Interfaces ([#5](#5)).

This page provides an overview of the development lifecycle, from local setup to package release. Detailed documentation for specific aspects is covered in child pages:

- Build system configuration and package management: [#7.1](#7.1)
- Testing categories, markers, and golden files: [#7.2](#7.2)
- CI/CD pipeline configuration and execution: [#7.3](#7.3)
- Documentation generation and publishing: [#7.4](#7.4)
- Deprecation policies and migration strategies: [#7.5](#7.5)

---

## Development Workflow Overview

TruLens uses a `Makefile`-based workflow for all development tasks. The development cycle follows this pattern:

**Diagram: Development Workflow**
```mermaid
graph LR
    A["Developer<br/>makes changes"]
    B["make format<br/>make lint"]
    C["make test-unit"]
    D["git commit<br/>(pre-commit hooks)"]
    E["git push"]
    F["Azure Pipelines<br/>ci-eval-pr.yaml"]
    G["Jenkins<br/>Jenkinsfile"]
    H["make build"]
    I["make upload-all"]
    J["PyPI Release"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> H
    G --> H
    H --> I
    I --> J
```

**Key Makefile Targets:**

| Target | Description | Line Reference |
|--------|-------------|----------------|
| `make env` | Create Poetry virtual environment with dev dependencies | [Makefile:30-31]() |
| `make env-tests` | Install test dependencies (pytest, ruff, etc.) | [Makefile:36-47]() |
| `make format` | Run `ruff format` on all Python files | [Makefile:124-125]() |
| `make lint` | Run `ruff check --fix` for linting | [Makefile:120-121]() |
| `make test-unit` | Run unit tests with OTEL isolation via pytest-xdist | [Makefile:274-285]() |
| `make test-e2e` | Run end-to-end tests against live APIs | [Makefile:288-289]() |
| `make test-notebook` | Execute and validate example notebooks | [Makefile:292-293]() |
| `make docs-serve` | Start local mkdocs server at 127.0.0.1:8000 | [Makefile:143-144]() |
| `make build` | Build wheels for all 15+ packages | [Makefile:312-326]() |
| `make upload-all` | Upload all packages to PyPI using twine | [Makefile:364-368]() |

**Sources:** [Makefile:1-390]()

---

## Modular Package Architecture

TruLens consists of 15+ separately installable packages, each with its own `pyproject.toml` and independent versioning.

**Diagram: Package Dependency Structure**
```mermaid
graph TB
    subgraph "Meta Package"
        META["trulens<br/>pyproject.toml:1-160"]
    end
    
    subgraph "Foundation"
        OTEL["trulens-otel-semconv<br/>src/otel/semconv/meta.yaml"]
    end
    
    subgraph "Core"
        CORE["trulens-core<br/>src/core/pyproject.toml"]
        FEEDBACK["trulens-feedback<br/>src/feedback/pyproject.toml"]
        DASH["trulens-dashboard<br/>src/dashboard/pyproject.toml"]
    end
    
    subgraph "Apps"
        LC["trulens-apps-langchain<br/>src/apps/langchain/pyproject.toml"]
        LI["trulens-apps-llamaindex<br/>src/apps/llamaindex/pyproject.toml"]
        LG["trulens-apps-langgraph<br/>src/apps/langgraph"]
    end
    
    subgraph "Providers"
        OAI["trulens-providers-openai<br/>src/providers/openai/pyproject.toml"]
        LITE["trulens-providers-litellm<br/>src/providers/litellm/pyproject.toml"]
        CORTEX["trulens-providers-cortex<br/>src/providers/cortex/pyproject.toml"]
    end
    
    subgraph "Connectors"
        SF["trulens-connectors-snowflake<br/>src/connectors/snowflake/pyproject.toml"]
    end
    
    META --> CORE
    META --> FEEDBACK
    META --> DASH
    
    CORE --> OTEL
    FEEDBACK --> CORE
    DASH --> CORE
    
    LC --> CORE
    LI --> CORE
    LG --> CORE
    
    OAI --> CORE
    OAI --> FEEDBACK
    LITE --> CORE
    LITE --> FEEDBACK
    CORTEX --> CORE
    CORTEX --> FEEDBACK
    
    SF --> CORE
```

**Package Discovery:**

The `POETRY_DIRS` variable at [Makefile:11-15]() discovers all packages by finding `pyproject.toml` files:

```makefile
POETRY_DIRS := $(shell find . \
    -not -path "./dist/*" \
    -maxdepth 4 \
    -name "*pyproject.toml" \
    -exec dirname {} \;)
```

**Build Process:**

The `make build` target at [Makefile:312-326]() iterates through all directories and builds wheels:

```bash
build: $(POETRY_DIRS)
    for dir in $(POETRY_DIRS); do
        echo "Building $$dir";
        pushd $$dir;
        if [[ "$$dir" == "." ]]; then
            pkg_name=trulens;
        else
            pkg_path=$${dir#./src/};
            pkg_name=trulens-$${pkg_path//\//-};
        fi;
        poetry build -o $(REPO_ROOT)/dist/$$pkg_name/;
        rm -rf .venv;
        popd;
    done
```

Output structure:
```
dist/
├── trulens/
│   ├── trulens-2.6.0.tar.gz
│   └── trulens-2.6.0-py3-none-any.whl
├── trulens-core/
│   ├── trulens_core-2.6.0.tar.gz
│   └── trulens_core-2.6.0-py3-none-any.whl
├── trulens-providers-openai/
│   └── ...
```

**Snowflake-Specific Artifacts:**

For Snowflake deployment, wheels are zipped via [Makefile:337-338]():

```bash
make build-with-zip-wheels  # Calls: build → zip-wheels → build
```

The `zip-wheels` target invokes `zip_wheels.sh` which creates `src/core/trulens/data/snowflake_stage_zips/` containing zipped wheels. These are embedded in the final `trulens-core` package and included via [src/connectors/snowflake/pyproject.toml:19-24]():

```toml
include = [
  { path = "trulens/data/snowflake_stage_zips/*.zip", format = [
    "sdist",
    "wheel",
  ] },
]
```

**Sources:** [Makefile:11-15](), [Makefile:312-338](), [src/core/pyproject.toml:1-68](), [src/feedback/pyproject.toml:1-41](), [src/dashboard/pyproject.toml:1-51](), [src/providers/openai/pyproject.toml:1-39](), [src/connectors/snowflake/pyproject.toml:1-43]()

---

## Testing Infrastructure

TruLens uses `pytest` with custom markers defined in [pyproject.toml:141-150]() to categorize tests into execution tiers.

**Diagram: Test Organization and Execution**
```mermaid
graph TB
    subgraph "Test Categories"
        STATIC["tests/unit/static/<br/>test_static.py<br/>test_api.py"]
        UNIT["tests/unit/<br/>test_*.py<br/>(not test_otel*.py)"]
        OTEL["tests/unit/<br/>test_otel*.py<br/>Requires pytest-xdist"]
        E2E["tests/e2e/<br/>test_*.py<br/>Golden files in tests/e2e/golden/"]
        NOTEBOOK["tests/docs_notebooks/<br/>*.ipynb execution"]
    end
    
    subgraph "Pytest Markers"
        BASIC["No marker<br/>or @pytest.mark.required_only"]
        OPT["@pytest.mark.optional"]
        SF["@pytest.mark.snowflake"]
        HF["@pytest.mark.huggingface"]
    end
    
    subgraph "Execution Environments"
        ENV_BASIC["make env-tests-basic<br/>poetry install --only required"]
        ENV_OPT["make env-tests-optional<br/>poetry install --with apps,providers"]
        ENV_SF["make env-tests-snowflake<br/>poetry install --with snowflake"]
    end
    
    BASIC --> ENV_BASIC
    OPT --> ENV_OPT
    SF --> ENV_SF
    HF --> ENV_OPT
    
    STATIC -.-> BASIC
    UNIT -.-> BASIC
    UNIT -.-> OPT
    OTEL -.-> BASIC
    E2E -.-> OPT
    E2E -.-> SF
    NOTEBOOK -.-> OPT
```

**Test Base Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `TruTestCase` | [tests/test.py:492-507]() | Base test class with JSON comparison and golden file handling |
| `WithJSONTestCase` | [tests/test.py:190-490]() | Mixin for `assertJSONEqual` and `assertGoldenJSONEqual` |
| `OtelTestCase` | [tests/util/otel_test_case.py:24-173]() | OTEL-specific tests with `setUpClass`/`tearDownClass` |

**Test Execution via Makefile:**

| Target | Environment | Tests | Line Reference |
|--------|-------------|-------|----------------|
| `make test-unit-basic` | Required deps only | `@pytest.mark.required_only` and unmarked | [Makefile:248-249]() |
| `make test-unit-optional` | Apps + providers | `@pytest.mark.optional` | [Makefile:252-253]() |
| `make test-unit-snowflake` | Snowflake connector | `@pytest.mark.snowflake` | [Makefile:260-261]() |
| `make test-e2e-stable` | Apps + providers + Snowflake | Non-HuggingFace e2e tests | [Makefile:263-264]() |
| `make test-notebook-stable` | Apps + providers + Snowflake | Example notebooks | - |

**OTEL Test Isolation:**

OTEL instrumentation tests require process isolation due to background threads in OpenTelemetry's `BatchSpanProcessor`. The [Makefile:274-285]() automatically uses `pytest-xdist` when available:

```makefile
test-unit:
    @if poetry run python -c "import xdist" 2>/dev/null; then
        echo "✅ Running OTEL tests with pytest-xdist for process isolation..."; \
        $(PYTEST_ISOLATED) tests/unit/test_otel*.py;
    else
        echo "❌ ERROR: pytest-xdist not installed!"; \
        $(PYTEST) tests/unit/test_otel*.py;
    fi
    $(PYTEST) tests/unit/test_*.py --ignore=tests/unit/test_otel*.py
```

The `PYTEST_ISOLATED` variable is defined at [Makefile:10]() as:
```makefile
PYTEST_ISOLATED := poetry run pytest --rootdir=. -s -r fex --durations=0 -n auto --dist=loadscope
```

**Golden File Testing:**

End-to-end tests use golden files in `tests/e2e/golden/` to verify deterministic output. The `TruTestCase.assertGoldenJSONEqual` method at [tests/test.py:264-333]() supports this workflow:

```bash
make test-golden-dummy      # Compare against golden/dummy.json
make write-golden-dummy     # Update golden file (WRITE_GOLDEN=1)
```

Golden file format is controlled by file extension (`.json`, `.yaml`, `.csv`) as seen in [tests/test.py:194-220]().

**Sources:** [Makefile:179-293](), [tests/test.py:1-673](), [tests/util/otel_test_case.py:1-173](), [pyproject.toml:141-150]()

---

## CI/CD Pipeline Architecture

TruLens uses two CI/CD systems: Azure Pipelines for PR validation and Jenkins for post-merge testing.

**Diagram: CI/CD Pipeline Flow**
```mermaid
graph TB
    subgraph "Pull Request Flow"
        PR["Pull Request<br/>to main"]
        AZURE["Azure Pipelines<br/>.azure_pipelines/ci-eval-pr.yaml"]
        MATRIX["Python Matrix<br/>3.10, 3.11, 3.12"]
        
        PR --> AZURE
        AZURE --> MATRIX
        
        MATRIX --> PRECOMMIT["run-precommits.yaml<br/>ruff, pre-commit"]
        MATRIX --> BASIC["test-unit<br/>pytestMarker: basic"]
        MATRIX --> OPT["test-unit<br/>pytestMarker: optional"]
        MATRIX --> SF_TEST["test-unit<br/>pytestMarker: snowflake"]
    end
    
    subgraph "Post-Merge Flow"
        MERGE["Merge to main"]
        JENKINS["Jenkins Pipeline<br/>tests/Jenkinsfile"]
        
        MERGE --> JENKINS
        
        JENKINS --> PREPARE["Stage: prepare<br/>poetry install<br/>make build-with-zip-wheels"]
        PREPARE --> E2E["Stage: e2e<br/>make test-e2e-stable"]
        PREPARE --> HF["Stage: huggingface<br/>make test-e2e-huggingface"]
        PREPARE --> NB["Stage: notebook<br/>make test-notebook-stable"]
        PREPARE --> REACT["Stage: record-viewer<br/>npm run test"]
    end
    
    subgraph "Release Flow"
        TAG["Git Tag<br/>vX.Y.Z"]
        BUILD["make build"]
        UPLOAD["make upload-all<br/>TOKEN=..."]
        PYPI["PyPI Packages"]
        
        TAG --> BUILD
        BUILD --> UPLOAD
        UPLOAD --> PYPI
    end
```

**Azure Pipelines (PR Validation):**

Configuration file: `.azure_pipelines/ci-eval-pr.yaml`
- **Trigger:** All PRs to `main` branch
- **Python Matrix:** 3.10, 3.11, 3.12
- **Docker Image:** `python:$(python.version)` from DockerHub
- **Steps:**
  1. Pre-commit hooks via `run-precommits.yaml`
  2. Basic unit tests (`pytestMarker: basic`)
  3. Optional unit tests (`pytestMarker: optional`)
  4. Snowflake unit tests (`pytestMarker: snowflake`)

**Jenkins (Post-Merge Testing):**

Configuration file: [tests/Jenkinsfile:1-200]()

**Docker Agent Configuration:**
```groovy
agent {
    docker {
        label 'regular-memory-node-c7'
        image 'python:3.11'
        reuseNode true
        alwaysPull false
        args '-u root'
    }
}
```

**Vault Integration for Secrets:**

Vault secrets are configured at [tests/Jenkinsfile:1-29]():
```groovy
def vault_settings = [
    vaultSecrets: [
        [
            path: 'ml-platform/snowml/e2etests-trulens-jenkins-credentials',
            secretValues: [
                [envVar: 'OPENAI_API_KEY', vaultKey: 'OPENAI_API_KEY'],
                [envVar: 'SNOWFLAKE_USER', vaultKey: 'SNOWFLAKE_USER'],
                // ... more credentials
            ]
        ]
    ]
]
```

**Jenkins Stages:**

1. **prepare** [tests/Jenkinsfile:68-108]()
   - Install Poetry
   - Run pre-commit hooks: `make run-precommit`
   - Build packages: `make build-with-zip-wheels`
   - Install Jupyter kernel for notebook tests

2. **e2e** [tests/Jenkinsfile:114-128]()
   ```groovy
   withVault(vault_settings) {
       sh 'make test-e2e-stable'  # TEST_OPTIONAL=1 TEST_SNOWFLAKE=1
   }
   ```

3. **huggingface** [tests/Jenkinsfile:129-142]()
   - Marked as `UNSTABLE` if fails (rate limiting issues)

4. **notebook** [tests/Jenkinsfile:143-153]()
   ```groovy
   sh 'make test-notebook-stable'
   ```

5. **record-viewer** [tests/Jenkinsfile:154-195]()
   - Conditional: only runs if `reactComponentsUpdated()`
   - Builds OTEL record viewer
   - Runs Jest tests
   - Runs Storybook tests with Playwright

**Conditional React Testing:**

The `reactComponentsUpdated()` function at [tests/Jenkinsfile:31-43]() checks for React changes:

```groovy
def reactComponentsUpdated() {
    sh(script: 'git fetch origin main:refs/remotes/origin/main', returnStdout: false)
    def changedFiles = sh(
        script: 'git diff --name-only origin/main HEAD | grep -E "^src/dashboard/react_components/" | wc -l',
        returnStdout: true
    ).trim() as Integer
    return changedFiles > 0
}
```

**Sequential Stage Execution:**

Note at [tests/Jenkinsfile:110-112](): Test suites run **sequentially** (not parallel) to avoid Poetry install race conditions (see [poetry/issues/8159](https://github.com/python-poetry/poetry/issues/8159)).

**Sources:** [tests/Jenkinsfile:1-200]()

---

## Documentation System

TruLens documentation uses `mkdocs` with multiple plugins for API reference generation and notebook rendering.

**Diagram: Documentation Build Pipeline**
```mermaid
graph LR
    subgraph "Source Files"
        MD["docs/**/*.md<br/>Markdown guides"]
        NB["examples/**/*.ipynb<br/>Example notebooks"]
        PY["src/**/**.py<br/>Python code<br/>(docstrings)"]
    end
    
    subgraph "mkdocs Plugins"
        GEN["gen-files<br/>docs/gen_ref_pages.py"]
        MKDOCSTRINGS["mkdocstrings<br/>Python handler"]
        JUPYTER["mkdocs-jupyter<br/>Notebook renderer"]
        INCLUDE["include-markdown<br/>Template expansion"]
    end
    
    subgraph "Output"
        SITE["site/<br/>Static HTML"]
        GH["GitHub Pages<br/>trulens.org"]
    end
    
    MD --> INCLUDE
    PY --> GEN
    GEN --> MKDOCSTRINGS
    NB --> JUPYTER
    
    INCLUDE --> SITE
    MKDOCSTRINGS --> SITE
    JUPYTER --> SITE
    
    SITE --> GH
```

**mkdocs Plugin Configuration:**

The `mkdocs.yml` file configures the documentation build process. Key plugins:

1. **gen-files** - Auto-generates API reference pages from Python code
2. **mkdocstrings** - Renders Python docstrings as documentation
3. **mkdocs-jupyter** - Renders Jupyter notebooks as HTML pages
4. **include-markdown** - Includes content from other markdown files

**Example mkdocstrings Configuration:**

```yaml
plugins:
  - mkdocstrings:
      handlers:
        python:
          paths:
            - src/core
            - src/feedback
            - src/apps/langchain
            - src/apps/llamaindex
            # ... (15+ package paths)
          options:
            docstring_style: google
            show_source: false
            members_order: source
            merge_init_into_class: true
```

**API Reference Generation:**

The `docs/gen_ref_pages.py` script walks the `src/` directory and automatically generates markdown files in `reference/` with mkdocstrings directives like:

```markdown
::: trulens.core.session.TruSession
    options:
      show_root_heading: true
```

**Development Workflow:**

| Command | Purpose | Line Reference |
|---------|---------|----------------|
| `make env-docs` | Install mkdocs dependencies | [Makefile:33-34]() |
| `make docs-serve` | Start local server at 127.0.0.1:8000 | [Makefile:143-144]() |
| `make docs-serve-dirty` | Faster rebuilds (may break references) | [Makefile:152-153]() |
| `make docs` | Build static site to `site/` | [Makefile:138-140]() |
| `make docs-upload` | Publish to GitHub Pages | [Makefile:155-157]() |

**Publishing Process:**

[Makefile:155-157]() runs the following:
```bash
docs-upload: clean env-docs $(shell find docs -type f) mkdocs.yml
    poetry run ggshield secret scan repo ./docs  # Secret scanning
    poetry run mkdocs gh-deploy
```

This publishes to the `gh-pages` branch, which is served at `https://www.trulens.org`.

**Dependencies:**

Documentation dependencies are defined in [pyproject.toml:53-69]():
```toml
[tool.poetry.group.docs.dependencies]
mkdocs = ">=1.6"
mkdocstrings-python = "^1.10"
mkdocs-material = "^9.5"
mkdocs-jupyter = ">=0.25"
mkdocs-include-markdown-plugin = "^6.2"
# ... more
```

**Sources:** [Makefile:138-161](), [pyproject.toml:53-69]()

---

## Dependency Management with Poetry

TruLens uses Poetry for dependency management across all packages. Each package has its own `pyproject.toml` with independent dependencies.

**Diagram: Dependency Structure**
```mermaid
graph TB
    subgraph "Root pyproject.toml"
        ROOT["pyproject.toml:1-160<br/>Dev dependencies only"]
    end
    
    subgraph "Package pyproject.toml Files"
        CORE["src/core/pyproject.toml:1-68<br/>pydantic, sqlalchemy, alembic"]
        FEEDBACK["src/feedback/pyproject.toml:1-41<br/>nltk, scikit-learn, scipy"]
        APPS_LC["src/apps/langchain/pyproject.toml:1-43<br/>langchain-core>=1.0"]
        PROVIDERS_OAI["src/providers/openai/pyproject.toml:1-39<br/>openai>=1.52.1"]
    end
    
    subgraph "Lock Files"
        ROOT_LOCK["poetry.lock<br/>(root)"]
        CORE_LOCK["src/core/poetry.lock"]
        FEEDBACK_LOCK["src/feedback/poetry.lock"]
    end
    
    ROOT --> ROOT_LOCK
    CORE --> CORE_LOCK
    FEEDBACK --> FEEDBACK_LOCK
    
    ROOT_LOCK -.-> CORE
    ROOT_LOCK -.-> FEEDBACK
    ROOT_LOCK -.-> APPS_LC
```

**Key Dependencies by Package:**

| Package | Key Dependencies | Reference |
|---------|------------------|-----------|
| `trulens-core` | `pydantic ^2.4.2`, `sqlalchemy ^2.0`, `alembic ^1.8.1`, `opentelemetry-sdk >=1.23.0` | [src/core/pyproject.toml:29-49]() |
| `trulens-feedback` | `nltk ^3.9.1`, `scikit-learn ^1.3.0`, `scipy ^1.11.1` | [src/feedback/pyproject.toml:29-37]() |
| `trulens-apps-langchain` | `langchain >=1.0.0`, `langchain-core >=1.0.0`, `langchain-community >=0.3.0` | [src/apps/langchain/pyproject.toml:29-39]() |
| `trulens-providers-openai` | `openai >=1.52.1,<2.0.0`, `langchain-community >=0.3.29` | [src/providers/openai/pyproject.toml:29-34]() |
| `trulens-providers-cortex` | `snowflake-connector-python ^3.15`, `snowflake-ml-python ^1.7.2` | [src/providers/cortex/pyproject.toml:29-36]() |
| `trulens-connectors-snowflake` | `snowflake-snowpark-python ^1.18`, `snowflake-sqlalchemy ^1.6` | [src/connectors/snowflake/pyproject.toml:35-39]() |

**Creating Lock Files:**

[Makefile:101-105]():
```bash
make lock  # Iterates through all POETRY_DIRS
# for dir in $(POETRY_DIRS); do
#     poetry lock -C $dir;
# done
```

**Poetry Dependency Groups:**

The root `pyproject.toml` defines optional dependency groups at [pyproject.toml:43-103]():

```toml
[tool.poetry.group.apps.dependencies]
trulens-apps-langchain = { path = "src/apps/langchain", develop = true }
trulens-apps-langgraph = { path = "src/apps/langgraph", develop = true }
trulens-apps-llamaindex = { path = "src/apps/llamaindex", develop = true }

[tool.poetry.group.providers.dependencies]
trulens-providers-bedrock = { path = "src/providers/bedrock", develop = true }
trulens-providers-openai = { path = "src/providers/openai", develop = true }
# ...

[tool.poetry.group.snowflake.dependencies]
trulens-connectors-snowflake = { path = "src/connectors/snowflake", develop = true, python = "<3.13" }
```

**Install Patterns:**

```bash
# Root development environment
poetry install                          # Dev dependencies only

# With specific feature groups
poetry install --with apps              # Add LangChain/LlamaIndex support
poetry install --with providers         # Add OpenAI/LiteLLM/Cortex
poetry install --with snowflake         # Add Snowflake connector

# All optional dependencies
poetry install --with apps,providers,snowflake

# Exclude deprecated packages (langchain>=1.0 branches)
poetry install --with apps --without nemo  # Excludes trulens-apps-nemo
```

**Test Environment Installation:**

[Makefile:64-91]() defines test-specific environments:
```bash
make env-tests-basic      # Required dependencies only
make env-tests-optional   # Apps + providers (excluding nemo)
make env-tests-snowflake  # Adds Snowflake connector
make env-tests-db         # Adds cryptography, psycopg2, pymysql
make env-tests-notebook   # Adds faiss-cpu, ipytree, markdown
```

**Sources:** [Makefile:100-105](), [pyproject.toml:1-160](), [src/core/pyproject.toml:1-68](), [src/feedback/pyproject.toml:1-41](), [src/apps/langchain/pyproject.toml:1-43](), [src/providers/openai/pyproject.toml:1-39](), [src/providers/cortex/pyproject.toml:1-41](), [src/connectors/snowflake/pyproject.toml:1-43]()

---

## Pre-Commit Hooks

TruLens uses `pre-commit` to enforce code quality before commits:

```bash
make precommit-hooks  # Install: poetry run pre-commit install
make run-precommit    # Manual run: poetry run pre-commit run --all-files
```

**Pre-Commit Checks:**

- `ruff format` - Code formatting
- `ruff check` - Linting
- Notebook output clearing (via `nbstripout`)
- Trailing whitespace removal
- YAML/JSON validation

**Sources:** [Makefile:127-131](), [DEVELOPMENT.md:88-96]()

---

## Release Process

The complete release workflow combines building, testing, and publishing.

**Diagram: Release Workflow**
```mermaid
sequenceDiagram
    participant D as Developer
    participant M as Makefile
    participant P as Poetry
    participant T as Tests
    participant PyPI as PyPI
    participant SF as Snowflake Stage
    
    D->>M: make clean
    M->>M: git clean -fxd
    
    D->>M: make bump-version-patch
    M->>P: poetry version patch (all packages)
    
    D->>M: make build-with-zip-wheels
    M->>M: make build
    M->>P: poetry build (15+ packages)
    M->>M: make zip-wheels
    Note over M: Creates snowflake_stage_zips/
    M->>M: make build (again)
    Note over M: Embeds zipped wheels in trulens-core
    
    D->>M: make test-unit-all
    M->>T: pytest with all markers
    
    D->>M: make upload-all TOKEN=...
    M->>P: twine upload dist/**/*.whl
    P->>PyPI: Publish 15+ packages
    
    D->>M: make update-meta-yaml
    Note over M: Updates conda/meta.yaml with PyPI SHA256
    
    M->>SF: Staged wheels available in package
```

**Step 1: Clean Repository**

[Makefile:300-309]():
```bash
make clean  # git clean --dry-run -fxd, then prompts for confirmation
```

**Step 2: Version Bumping**

[Makefile:342-348]():
```bash
make bump-version-patch   # X.Y.Z → X.Y.Z+1
make bump-version-minor   # X.Y.Z → X.Y+1.0
make bump-version-major   # X.Y.Z → X+1.0.0
```

This iterates through all packages:
```bash
for dir in $(POETRY_DIRS); do
    poetry version patch;  # or minor, or major
done
```

**Step 3: Build with Snowflake Artifacts**

[Makefile:329-334]():
```bash
make build-with-zip-wheels  # Three-step process:
    rm -rf ./dist
    rm -rf ./src/core/trulens/data/snowflake_stage_zips
    make build           # Build all wheels
    make zip-wheels      # Create zipped wheels
    make build           # Rebuild with zipped wheels embedded
    make env             # Recreate environment
```

The `zip-wheels` target at [Makefile:337-338]() runs:
```bash
zip-wheels:
    poetry run ./zip_wheels.sh
```

This creates `src/core/trulens/data/snowflake_stage_zips/` which is included in the final `trulens-core` package via [src/connectors/snowflake/pyproject.toml:19-24]().

**Step 4: Upload to PyPI**

Upload all packages at [Makefile:364-368]():
```bash
make upload-all TOKEN=pypi_token
# Runs: twine upload --skip-existing dist/**/*.whl
# Then:  twine upload --skip-existing dist/**/*.tar.gz
```

Upload individual packages at [Makefile:359-362]():
```bash
TOKEN=pypi_token make upload-trulens-core
TOKEN=pypi_token make upload-trulens-providers-openai
```

**Step 5: Update Conda Metadata**

[Makefile:351-353]():
```bash
make update-meta-yaml  # Updates meta.yaml with PyPI SHA256 checksums
# Runs: poetry run python update_meta_yaml.py
```

**TestPyPI (for testing):**

[Makefile:370-379]():
```bash
make upload-testpypi-all TOKEN=test_pypi_token
make upload-testpypi-trulens-core TOKEN=test_pypi_token
```

**Sources:** [Makefile:299-379]()

---

## Conda Package Support

TruLens packages are also distributed via Conda. Each package has a `conda/meta.yaml` file:

```bash
make conda-build         # Test build against Snowflake channel
make update-meta-yaml    # Updates meta.yaml with PyPI SHA256 checksums
```

**Conda Build Process:**

```bash
# From Makefile:113-117
for dir in $(CONDA_BUILD_DIRS); do
    conda build $dir -c https://conda.anaconda.org/sfe1ed40/
done
```

**Sources:** [Makefile:113-117](), [Makefile:351-353]()

---

## Development Environment Setup

For new contributors, the complete setup process is:

```bash
# 1. Clone repository
git clone git@github.com:truera/trulens.git
cd trulens

# 2. Install system dependencies (macOS)
brew install make node npm git-lfs
git lfs install && git lfs pull

# 3. Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 4. Create development environment
poetry install

# 5. Install pre-commit hooks
make precommit-hooks

# 6. Verify setup
make format
make lint
make test-unit-basic
```

**Optional: PyEnv for Multiple Python Versions:**

```bash
pyenv install 3.11
pyenv local 3.11
```

This allows testing across Python 3.9-3.12 as required by the CI matrix.

**Sources:** [DEVELOPMENT.md:1-251](), [docs/contributing/index.md:1-152]()

---

## Key Development Files

| File | Purpose |
|------|---------|
| `Makefile` | Task automation (build, test, docs, release) |
| `pyproject.toml` (root) | Dev dependencies and Poetry configuration |
| `src/*/pyproject.toml` | Individual package dependencies |
| `poetry.lock` (multiple) | Locked dependency versions |
| `mkdocs.yml` | Documentation site configuration |
| `.azure_pipelines/ci-eval-pr.yaml` | PR validation pipeline |
| `tests/Jenkinsfile` | Post-merge testing pipeline |
| `conftest.py` | Pytest configuration and markers |
| `.pre-commit-config.yaml` | Pre-commit hook definitions |

**Sources:** [Makefile:1-390](), [mkdocs.yml:1-312](), [conftest.py:1-105]()

---

For detailed information on specific aspects of development and deployment, refer to the child pages:

- **[#7.1](#7.1)** Build System and Dependencies
- **[#7.2](#7.2)** Testing Infrastructure  
- **[#7.3](#7.3)** CI/CD Pipelines
- **[#7.4](#7.4)** Documentation System
- **[#7.5](#7.5)** Deprecation and Migration

---

