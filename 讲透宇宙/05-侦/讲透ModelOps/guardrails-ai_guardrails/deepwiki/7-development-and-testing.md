<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 7 Development and Testing · fetched 2026-11-28 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)
- [tests/integration_tests/applications/test_text2sql.py](tests/integration_tests/applications/test_text2sql.py)
- [tests/unit_tests/test_async_guard.py](tests/unit_tests/test_async_guard.py)
- [tests/unit_tests/test_guard.py](tests/unit_tests/test_guard.py)
- [tests/unit_tests/test_llm_providers.py](tests/unit_tests/test_llm_providers.py)

</details>



This document provides technical information for contributors about the Guardrails AI development workflow, testing practices, and release processes. It covers project structure, dependency management, testing frameworks, CI/CD pipelines, and contribution guidelines.

For information about the system architecture, see [Architecture Overview](#1.2). For API documentation, see [API Reference](#9).

## Project Structure and Dependencies

The Guardrails AI project is structured as a modern Python package using Poetry for dependency management and build orchestration. The codebase follows standard Python packaging conventions with comprehensive tooling for testing and development.

### Repository Structure

**Directory Layout**
```mermaid
graph TD
    subgraph "Root Configuration"
        pyproject["pyproject.toml<br/>Package metadata & dependencies"]
        poetry_lock["poetry.lock<br/>Dependency lock file"]
        makefile["Makefile<br/>Development commands"]
    end
    
    subgraph "Source Code: guardrails/"
        guard_module["guard.py<br/>Guard class"]
        async_guard["async_guard.py<br/>AsyncGuard class"]
        validators_dir["validators/<br/>Built-in validators"]
        llm_providers["llm_providers.py<br/>LLM integrations"]
        cli_module["cli/<br/>CLI commands"]
        hub_dir["hub/<br/>Validator hub"]
    end
    
    subgraph "Tests: tests/"
        unit_tests["unit_tests/<br/>Unit test suite"]
        integration_tests["integration_tests/<br/>Integration test suite"]
        test_assets["test_assets/<br/>Test fixtures & mocks"]
    end
    
    subgraph "CI/CD: .github/workflows/"
        ci_workflow["ci.yml<br/>Main CI pipeline"]
        cli_compat["cli-compatibility.yml<br/>CLI version testing"]
        examples_check["examples_check.yml<br/>Notebook validation"]
    end
    
    pyproject --> poetry_lock
    makefile --> pyproject
```

**Sources:** [pyproject.toml:1-201](), [Makefile:1-73](), [.github/workflows/ci.yml:1-156](), [.github/workflows/cli-compatibility.yml:1-80]()

### Dependency Management

The project uses Poetry for dependency management with multiple optional extras for different use cases. Dependencies are declared in [pyproject.toml:17-114]() with exact versions locked in [poetry.lock]().

**Package Configuration**

| Configuration | Value |
|--------------|-------|
| Package Name | `guardrails-ai` |
| Python Version | `>=3.10,<4.0` |
| Build Backend | `poetry.core.masonry.api` |
| CLI Entry Point | `guardrails = "guardrails.cli:cli"` |
| License | Apache License 2.0 |

**Core Dependencies**
```mermaid
graph LR
    subgraph "Required Dependencies"
        lxml["lxml>=4.9.3<br/>XML parsing for RAIL"]
        openai["openai>=1.30.1<br/>OpenAI integration"]
        pydantic["pydantic>=2.0<br/>Schema validation"]
        typer["typer>=0.9.0<br/>CLI framework"]
        litellm["litellm>=1.37.14<br/>Multi-LLM support"]
        langchain["langchain-core>=1.0<br/>LangChain integration"]
        opentelemetry["opentelemetry-sdk>=1.24<br/>Telemetry"]
    end
```

**Optional Dependency Groups**

| Extra | Dependencies | Use Case |
|-------|-------------|----------|
| `dev` | pytest, pytest-asyncio, pytest-cov, pyright, ruff, pre-commit | Development and testing |
| `sql` | sqlvalidator, sqlalchemy, sqlglot | SQL validation features |
| `vectordb` | faiss-cpu, numpy | Vector database validators |
| `manifest` | manifest-ml | Manifest LLM integration |
| `anthropic` | anthropic | Anthropic/Claude support |
| `huggingface` | transformers, torch, guardrails-jsonformer | HuggingFace models |
| `api` | guardrails-api, boto3 | Server deployment |
| `docs` | mkdocs, mkdocstrings, mkdocs-material | Documentation building |

**Installing Dependencies**

```bash
# Core dependencies only
poetry install

# Development dependencies
make dev  # Equivalent to: poetry install --extras "dev"

# All dependencies including optional extras
make full  # Equivalent to: poetry install --all-extras
```

**Sources:** [pyproject.toml:1-49](), [pyproject.toml:51-114](), [Makefile:39-44]()

## Testing Framework

The Guardrails test suite is organized into unit tests and integration tests, with comprehensive mocking patterns and fixtures. Tests are executed using pytest with support for async testing, coverage reporting, and parameterization.

### Test Organization

**Test Directory Structure**
```mermaid
graph TD
    subgraph "tests/"
        unit_tests_dir["unit_tests/"]
        integration_tests_dir["integration_tests/"]
        test_assets_dir["test_assets/"]
    end
    
    subgraph "Unit Tests: tests/unit_tests/"
        test_guard["test_guard.py<br/>Guard class tests"]
        test_async_guard["test_async_guard.py<br/>AsyncGuard tests"]
        test_llm_providers["test_llm_providers.py<br/>LLM provider mocking"]
        test_validators["test_validators.py<br/>Validator logic"]
    end
    
    subgraph "Integration Tests: tests/integration_tests/"
        test_assets_validators["test_assets/validators.py<br/>Test validator implementations"]
        test_assets_custom_llm["test_assets/custom_llm.py<br/>Mock LLM implementations"]
        test_applications["applications/<br/>End-to-end scenarios"]
    end
    
    subgraph "Test Configuration"
        pytest_ini["pyproject.toml<br/>[tool.pytest.ini_options]"]
        conftest["conftest.py<br/>Shared fixtures"]
    end
    
    unit_tests_dir --> test_guard
    unit_tests_dir --> test_async_guard
    unit_tests_dir --> test_llm_providers
    integration_tests_dir --> test_assets_validators
    integration_tests_dir --> test_assets_custom_llm
    test_assets_dir --> conftest
```

**Sources:** [tests/unit_tests/test_guard.py:1-619](), [tests/unit_tests/test_async_guard.py:1-576](), [tests/unit_tests/test_llm_providers.py:1-514](), [tests/integration_tests/applications/test_text2sql.py:1-47]()

### Test Configuration

The pytest configuration is defined in [pyproject.toml:140-147]():

```toml
[tool.pytest.ini_options]
python_classes = ["Test"]
python_functions = ["test_"]
python_files = ["test_*.py"]
testpaths = ["tests"]
markers = [
    "no_hub_telemetry_mock"
]
```

**Key Testing Patterns**

| Pattern | Implementation | Example |
|---------|---------------|----------|
| **Unit Tests** | Test individual classes/functions in isolation | [tests/unit_tests/test_guard.py:195-246]() |
| **Async Testing** | Use `@pytest.mark.asyncio` decorator | [tests/unit_tests/test_async_guard.py:448-465]() |
| **Mocking** | Use `pytest-mock` for external dependencies | [tests/unit_tests/test_llm_providers.py:23-37]() |
| **Fixtures** | Use `@pytest.fixture` for reusable test data | [tests/unit_tests/test_llm_providers.py:56-82]() |
| **Parameterization** | Use `@pytest.mark.parametrize` for test variations | [tests/unit_tests/test_guard.py:37-92]() |

### Mocking Patterns

**LLM Provider Mocking**

The test suite provides mock implementations for LLM providers to enable testing without real API calls:

```mermaid
graph LR
    subgraph "Mock LLM Implementations"
        MockOpenAILlm["MockOpenAILlm<br/>tests/unit_tests/mocks.py"]
        MockAsyncOpenAILlm["MockAsyncOpenAILlm<br/>Async variant"]
        mock_llm["mock_llm()<br/>Synchronous mock"]
        mock_async_llm["mock_async_llm()<br/>Async mock"]
    end
    
    subgraph "Test Usage"
        test_guard["test_guard.py"]
        test_async_guard["test_async_guard.py"]
        test_llm_providers["test_llm_providers.py"]
    end
    
    MockOpenAILlm --> test_llm_providers
    MockAsyncOpenAILlm --> test_llm_providers
    mock_llm --> test_guard
    mock_async_llm --> test_async_guard
```

**Example: Mocking OpenAI Responses**
```python
# From tests/unit_tests/test_llm_providers.py:23-37
def test_openai_callable_does_not_retry_on_success(mocker):
    llm = MockOpenAILlm()
    succeed_spy = mocker.spy(llm, "succeed")
    
    arbitrary_callable = ArbitraryCallable(
        llm.succeed, messages=[{"role": "user", "content": "Hello"}]
    )
    response = arbitrary_callable()
    
    assert succeed_spy.call_count == 1
    assert isinstance(response, LLMResponse) is True
    assert response.output == "Hello world!"
```

**Validator Mocking**

Custom test validators are defined in [tests/integration_tests/test_assets/validators.py]() for testing validation logic:

- `EndsWith` - Validates string endings
- `LowerCase` - Validates lowercase text
- `OneLine` - Validates single-line strings
- `TwoWords` - Validates two-word strings
- `ValidLength` - Validates string length

**Sources:** [tests/unit_tests/test_llm_providers.py:20-54](), [tests/unit_tests/test_guard.py:11-18](), [tests/unit_tests/test_async_guard.py:9-17]()

### Running Tests

**Makefile Targets**

The [Makefile:16-31]() provides convenient test commands:

```bash
# Run all tests
make test

# Run tests with coverage reporting
make test-cov

# View coverage report in browser
make view-test-cov

# Run basic import tests
make test-basic
```

**Direct pytest Commands**

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/unit_tests/test_guard.py

# Run with coverage
pytest tests/ --cov=./guardrails/ --cov-report=xml

# Run async tests only
pytest tests/ -k "async"

# Run with verbose output
pytest tests/ -v
```

**Test Markers**

Use pytest markers to control test execution:
```bash
# Skip tests marked with no_hub_telemetry_mock
pytest tests/ -m "not no_hub_telemetry_mock"
```

**Sources:** [Makefile:16-31](), [pyproject.toml:140-147](), [.github/workflows/ci.yml:138-147]()

## CI/CD and Release Process

The project implements comprehensive CI/CD pipelines using GitHub Actions with multiple workflows for quality assurance, testing, and release management. All workflows use Poetry for dependency management and run across multiple Python versions.

### CI Pipeline Overview

**Main CI Workflow Architecture**
```mermaid
graph TB
    subgraph "Triggers: .github/workflows/ci.yml"
        push_trigger["Push to main/dev"]
        pr_trigger["Pull Request"]
        manual_trigger["workflow_dispatch"]
    end
    
    subgraph "Quality Jobs (Python 3.10-3.13)"
        license_job["LicenseChecks<br/>liccheck"]
        lint_job["Linting<br/>ruff check/format"]
        type_job["Typing<br/>pyright"]
    end
    
    subgraph "Test Job (Python 3.10-3.13)"
        pytest_job["Pytests<br/>pytest with coverage"]
        codecov_upload["Upload to codecov.io"]
    end
    
    push_trigger --> license_job
    push_trigger --> lint_job
    push_trigger --> type_job
    push_trigger --> pytest_job
    
    pytest_job --> codecov_upload
```

**Sources:** [.github/workflows/ci.yml:1-17](), [.github/workflows/ci.yml:18-156]()

### Quality Gates

The CI system runs four parallel jobs for each Python version (3.10, 3.11, 3.12, 3.13):

**1. License Checks**

Validates that all dependencies use approved licenses:

```yaml
# From .github/workflows/ci.yml:19-46
LicenseChecks:
  runs-on: ubuntu-latest
  strategy:
    matrix:
      python-version: ["3.10", "3.11", "3.12", "3.13"]
  steps:
    - uses: actions/checkout@v4
    - name: Set up Python
    - name: Install Poetry
    - name: Install Dependencies
      run: make dev
    - name: Check license
      run: .venv/bin/liccheck
```

License configuration in [pyproject.toml:154-194]() defines authorized licenses (Apache, MIT, BSD, etc.) and unauthorized licenses (GPL v3).

**2. Linting**

Uses Ruff for code quality and formatting checks:

```yaml
# From .github/workflows/ci.yml:47-72
Linting:
  runs-on: ubuntu-latest
  steps:
    - name: Install Dependencies
      run: make dev
    - name: Lint with ruff
      run: make lint
```

Ruff configuration in [pyproject.toml:133-138]() selects specific error codes:
```toml
[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "E501"]
ignore = ["E731", "E203", "E741"]
```

**3. Type Checking**

Uses Pyright for static type analysis:

```yaml
# From .github/workflows/ci.yml:74-100
Typing:
  runs-on: ubuntu-latest
  steps:
    - name: Install Dependencies
      run: make full
    - name: Static analysis with pyright
      run: make type
```

**4. Test Suite**

Runs comprehensive test suite with coverage reporting:

```yaml
# From .github/workflows/ci.yml:101-156
Pytests:
  runs-on: LargeBois
  steps:
    - name: Create .guardrailsrc
      run: |
        echo 'id="SYSTEM TESTING"' > ~/.guardrailsrc
        echo 'enable_metrics=false' >> ~/.guardrailsrc
    
    - name: Install Dependencies
      run: make full
    
    - name: Run Pytests
      run: make test-cov
    
    - name: Upload to codecov.io
      uses: codecov/codecov-action@v3
      with:
        token: ${{ secrets.CODECOV_TOKEN }}
        file: ./coverage.xml
```

**Sources:** [.github/workflows/ci.yml:19-156](), [pyproject.toml:133-147](), [pyproject.toml:154-194]()

### CLI Compatibility Testing

A dedicated workflow tests CLI commands across different dependency versions to ensure backward compatibility:

**CLI Compatibility Matrix**
```mermaid
graph TD
    subgraph "Test Matrix: .github/workflows/cli-compatibility.yml"
        python_versions["Python: 3.10, 3.11, 3.12, 3.13"]
        typer_versions["Typer: 0.16.0, 0.17.0, 0.18.0, 0.19.2"]
        click_versions["Click: 8.1.0, 8.2.0"]
    end
    
    subgraph "Tested CLI Commands"
        help_cmd["guardrails --help"]
        validate_help["guardrails validate --help"]
        hub_help["guardrails hub --help"]
        configure_help["guardrails configure --help"]
        hub_list["guardrails hub list"]
        validate_rail["guardrails validate spec.rail"]
    end
    
    python_versions --> help_cmd
    typer_versions --> help_cmd
    click_versions --> help_cmd
```

The workflow creates a test RAIL spec and validates it end-to-end:

```bash
# From .github/workflows/cli-compatibility.yml:64-77
cat > test_spec.rail << 'EOF'
<rail version="0.1">
<output>
    <string name="answer" description="A simple answer"/>
</output>
<prompt>
Answer the question: What is 2+2?
</prompt>
</rail>
EOF

echo '{"answer": "4"}' | guardrails validate test_spec.rail -
```

**Sources:** [.github/workflows/cli-compatibility.yml:1-80](), [test_spec.rail:1-8]()

### Example Notebook Validation

A daily workflow validates all example notebooks to ensure they remain functional:

**Notebook Validation Pipeline**
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Matrix as Dynamic Matrix Generator
    participant Notebooks as Example Notebooks
    participant APIs as External APIs
    
    GHA->>Matrix: Run update_notebook_matrix.sh
    Matrix->>Matrix: Scan docs/examples/*.ipynb
    Matrix->>GHA: Generate test matrix (23+ notebooks)
    
    loop For each notebook
        GHA->>Notebooks: jupyter nbconvert --execute
        Notebooks->>APIs: Call OpenAI, Cohere, etc.
        APIs->>Notebooks: Return responses
        Notebooks->>GHA: Report success/failure
    end
```

**Environment Setup**

The notebook validation workflow sets up comprehensive environment:

```yaml
# From .github/workflows/examples_check.yml:19-25
env:
  COHERE_API_KEY: ${{ secrets.COHERE_API_KEY }}
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  HUGGINGFACE_API_KEY: ${{ secrets.HUGGINGFACE_API_KEY }}
  MISTRAL_API_KEY: ${{ secrets.MISTRAL_API_KEY }}
  GUARDRAILS_API_KEY: ${{ secrets.GUARDRAILS_API_KEY }}
  NLTK_DATA: /tmp/nltk_data
```

**Sources:** [.github/workflows/examples_check.yml:1-70](), [.github/workflows/examples_check.yml:17-18]()

### Development Commands

The [Makefile:1-73]() provides standardized development commands:

**Code Quality Commands**
```bash
# Auto-format code with ruff and docformatter
make autoformat

# Run linting checks
make lint

# Run type checking with pyright
make type
```

**Testing Commands**
```bash
# Run all tests
make test

# Run tests with coverage
make test-cov

# View coverage in browser
make view-test-cov

# Run basic import tests
make test-basic
```

**Environment Setup**
```bash
# Install dev dependencies
make dev

# Install all dependencies including extras
make full

# Create fresh environment
make refresh

# Update lock file
make update-lock
```

**Documentation Commands**
```bash
# Serve documentation locally
make docs-serve

# Deploy documentation
make docs-deploy

# Generate API documentation
make docs-gen
```

**Pre-commit Workflow**
```bash
# Run all pre-commit checks
make precommit
# Runs: pyright, make lint, update_notebook_matrix.sh
```

**Sources:** [Makefile:3-73]()

### Release Process

The release process is automated through GitHub Actions when version tags are pushed:

```mermaid
graph LR
    subgraph "Release Trigger"
        tag_push["Push version tag<br/>(e.g., v0.7.2)"]
    end
    
    subgraph "Build Process"
        poetry_build["poetry build<br/>Create wheel & sdist"]
    end
    
    subgraph "Publish"
        poetry_publish["poetry publish<br/>Upload to PyPI"]
        pypi["PyPI Package<br/>guardrails-ai"]
    end
    
    tag_push --> poetry_build
    poetry_build --> poetry_publish
    poetry_publish --> pypi
```

Version number is maintained in [pyproject.toml:3]():
```toml
version = "0.7.2"
```

**Sources:** [pyproject.toml:1-6](), [Makefile:51-52]()

## Documentation and Example Management

The project maintains comprehensive documentation with executable examples that are automatically validated through CI processes.

### Documentation System Architecture

```mermaid
graph TB
    subgraph "Documentation Infrastructure"
        docs_dir["docs/"]
        examples_dir["docs/examples/"]
        overrides_dir["docs/overrides/"]
        main_html["main.html"]
    end
    
    subgraph "Example Notebooks"
        notebook_files["*.ipynb files"]
        competitors_check["competitors_check.ipynb"]
        check_pii["check_for_pii.ipynb"]
        other_examples["22+ other example notebooks"]
    end
    
    subgraph "Automation Scripts"
        run_notebooks["run_notebooks.sh"]
        update_matrix["update_notebook_matrix.sh"]
        notebook_validation["Notebook Execution Validation"]
    end
    
    subgraph "Documentation Tools"
        mkdocs_config["MkDocs configuration"]
        jupyter_integration["Jupyter notebook integration"]
        material_theme["Material theme customization"]
    end
    
    docs_dir --> examples_dir
    docs_dir --> overrides_dir
    overrides_dir --> main_html
    
    examples_dir --> notebook_files
    notebook_files --> competitors_check
    notebook_files --> check_pii
    notebook_files --> other_examples
    
    run_notebooks --> notebook_validation
    update_matrix --> notebook_validation
    
    mkdocs_config --> jupyter_integration
    mkdocs_config --> material_theme
```

**Sources:** [docs/examples/competitors_check.ipynb:1-343](), [docs/examples/check_for_pii.ipynb:1-343](), [docs/overrides/main.html:1-25](), [.github/workflows/scripts/run_notebooks.sh:1-26](), [.github/workflows/scripts/update_notebook_matrix.sh:1-19]()

### Example Notebook Validation Pipeline

The system automatically validates all example notebooks to ensure they remain functional as the codebase evolves. This process uses dynamic matrix generation and comprehensive environment setup.

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant UpdateScript as "update_notebook_matrix.sh"
    participant RunScript as "run_notebooks.sh"
    participant JupyterNB as "Jupyter Notebooks"
    participant GuardrailsAPI as "Guardrails API"
    
    GHA->>UpdateScript: "Generate notebook matrix"
    UpdateScript->>UpdateScript: "Scan docs/examples/*.ipynb"
    UpdateScript->>GHA: "Update workflow matrix"
    
    GHA->>RunScript: "Execute notebook validation"
    RunScript->>JupyterNB: "jupyter nbconvert --execute"
    JupyterNB->>GuardrailsAPI: "Execute validation examples"
    GuardrailsAPI->>JupyterNB: "Return validation results"
    JupyterNB->>RunScript: "Execution status"
    RunScript->>GHA: "Success/failure status"
```

**Sources:** [.github/workflows/examples_check.yml:16-18](), [.github/workflows/scripts/update_notebook_matrix.sh:5-12](), [.github/workflows/scripts/run_notebooks.sh:10-24]()

## Observability and Monitoring

The Guardrails system implements comprehensive observability through context management, telemetry collection, and integration with standard observability tools.

### Telemetry and Tracing Integration

```mermaid
graph TB
    subgraph "Telemetry Collection"
        telemetry_utils_mod["telemetry_utils.py"]
        otel_collector["default_otel_collector_tracer"]
        otlp_tracer["default_otlp_tracer"]
    end
    
    subgraph "Context Tracking"
        context_vars["Context Variables"]
        guard_context["Guard Name Context"]
        tracer_context["Tracer Context"]
        call_context["Call Arguments Context"]
    end
    
    subgraph "OpenTelemetry Integration"
        otel_sdk["opentelemetry-sdk"]
        otlp_grpc["opentelemetry-exporter-otlp-proto-grpc"]
        otlp_http["opentelemetry-exporter-otlp-proto-http"]
    end
    
    subgraph "Documentation Utilities"
        docs_utils_mod["docs_utils.py"]
        text_splitter_cls["TextSplitter class"]
        tiktoken_integration["tiktoken integration"]
        nltk_integration["NLTK integration"]
    end
    
    telemetry_utils_mod --> otel_collector
    telemetry_utils_mod --> otlp_tracer
    
    context_vars --> guard_context
    context_vars --> tracer_context
    context_vars --> call_context
    
    otel_sdk --> otlp_grpc
    otel_sdk --> otlp_http
    
    docs_utils_mod --> text_splitter_cls
    text_splitter_cls --> tiktoken_integration
    docs_utils_mod --> nltk_integration
```

**Sources:** [guardrails/utils/telemetry_utils.py:2-7](), [guardrails/stores/context.py:4-6](), [pyproject.toml:52-54](), [guardrails/utils/docs_utils.py:7-22](), [guardrails/utils/docs_utils.py:41-88]()

---

