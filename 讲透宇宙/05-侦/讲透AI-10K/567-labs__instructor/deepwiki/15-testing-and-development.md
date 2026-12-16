<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 15 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/evals.yml](.github/workflows/evals.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_docs.yml](.github/workflows/test_docs.yml)
- [requirements-doc.txt](requirements-doc.txt)
- [tests/test_function_calls.py](tests/test_function_calls.py)
- [tests/test_multitask.py](tests/test_multitask.py)

</details>



This document provides guidance for developers contributing to the instructor library. It covers the testing strategy, CI/CD pipeline configuration, and contribution guidelines.

For architecture documentation, see [Architecture and Internals](#14). For end-user documentation, see [Overview](#1) and [Installation and Setup](#2).

## Overview

The instructor project uses a comprehensive testing strategy to ensure reliability across 15+ LLM providers. The testing infrastructure includes unit tests, integration tests, provider-specific tests, and documentation tests, all orchestrated through GitHub Actions workflows.

## Testing Strategy

The instructor testing strategy is designed to validate functionality across multiple layers: core library logic, provider integrations, and end-to-end workflows.

### Test Organization

Test Organization Diagram:

```mermaid
graph TB
    subgraph "Test_Directory_Structure"
        TESTS["tests/"]
        CORE_TESTS["Core Tests<br/>(No provider calls)"]
        LLM_TESTS["tests/llm/<br/>Provider-specific tests"]
        DOCS_TESTS["tests/docs/<br/>Documentation examples"]
        UNIT_TESTS["Unit Tests<br/>test_function_calls.py<br/>test_multitask.py"]
    end
    
    subgraph "Provider_Test_Directories"
        OPENAI_DIR["test_openai/"]
        ANTHROPIC_DIR["test_anthropic/"]
        GEMINI_DIR["test_gemini/"]
        GENAI_DIR["test_genai/"]
        VERTEXAI_DIR["test_vertexai/"]
        COHERE_DIR["test_cohere/"]
        OTHER_DIRS["test_perplexity/<br/>test_writer/<br/>test_mistral/..."]
    end
    
    subgraph "Standard_Test_Structure"
        CONFTEST["conftest.py<br/>Fixtures & API key checks"]
        UTIL["util.py<br/>models & modes lists"]
        TEST_SIMPLE["test_simple.py<br/>Basic extraction"]
        TEST_MODES["test_modes.py<br/>Mode variations"]
        TEST_STREAM["test_stream.py<br/>Streaming tests"]
        TEST_NESTED["test_nested.py<br/>Complex models"]
    end
    
    TESTS --> CORE_TESTS
    TESTS --> LLM_TESTS
    TESTS --> DOCS_TESTS
    TESTS --> UNIT_TESTS
    
    LLM_TESTS --> OPENAI_DIR
    LLM_TESTS --> ANTHROPIC_DIR
    LLM_TESTS --> GEMINI_DIR
    LLM_TESTS --> GENAI_DIR
    LLM_TESTS --> VERTEXAI_DIR
    LLM_TESTS --> COHERE_DIR
    LLM_TESTS --> OTHER_DIRS
    
    OPENAI_DIR --> CONFTEST
    OPENAI_DIR --> UTIL
    OPENAI_DIR --> TEST_SIMPLE
    OPENAI_DIR --> TEST_MODES
    OPENAI_DIR --> TEST_STREAM
    OPENAI_DIR --> TEST_NESTED
```

**Sources:** [.github/workflows/test.yml:1-201]()

### Test Categories

The instructor test suite is organized into four main categories:

#### Core Tests

Core tests validate library functionality without making actual LLM API calls. These tests use mocked responses to verify:

- Schema generation from Pydantic models
- Response parsing logic
- Exception handling
- Control character handling in different modes

Example from [tests/test_function_calls.py:81-99]():
- `test_openai_schema()` - Validates that `@openai_schema` decorator adds required methods
- `test_incomplete_output_exception()` - Tests handling of truncated responses with `finish_reason='length'`
- `test_control_characters_allowed_in_anthropic_json_non_strict_mode()` - Validates control character handling

**Sources:** [tests/test_function_calls.py:1-317](), [tests/test_multitask.py:1-18]()

#### Provider Integration Tests

Each provider has a dedicated test directory with standardized structure:

**Directory Pattern:**
```
tests/llm/test_{provider}/
├── conftest.py          # API key validation and client fixtures
├── util.py              # Supported models and modes
├── test_simple.py       # Basic functionality
├── test_modes.py        # All mode variations
├── test_stream.py       # Streaming functionality
└── test_nested.py       # Complex nested models
```

**Parametrized Testing Pattern:**

Tests use `@pytest.mark.parametrize` with `product(models, modes)` to comprehensively test all combinations:

```python
from itertools import product
from .util import models, modes

@pytest.mark.parametrize("model, mode", product(models, modes))
def test_extraction(model: str, mode: instructor.Mode, client):
    # Test logic that validates model extraction across all supported modes
```

This pattern ensures that every provider is tested with all compatible modes.

**Sources:** [.github/workflows/test.yml:133-175]()

#### Documentation Tests

Documentation tests validate that code examples in the documentation actually work. These run monthly via [.github/workflows/test_docs.yml:1-37]().

The test workflow:
1. Installs system dependencies (graphviz, libcairo2-dev)
2. Runs `pytest tests/docs --asyncio-mode=auto`
3. Validates live API calls in documentation examples

**Sources:** [.github/workflows/test_docs.yml:1-37]()

#### Core Provider Tests

Core provider tests validate the fundamental extraction capabilities for each major provider. These tests run in parallel after core tests pass.

The workflow tests:
- **OpenAI** - Via `pytest -k "openai"` in [.github/workflows/test.yml:39-59]()
- **Anthropic** - Via `pytest -k "anthropic"` in [.github/workflows/test.yml:61-81]()
- **Google** - Via `pytest -k "google"` in [.github/workflows/test.yml:83-103]()
- **Other Providers** - Cohere, xAI, Mistral, Cerebras, Fireworks, Writer, Perplexity in [.github/workflows/test.yml:105-131]()

**Sources:** [.github/workflows/test.yml:39-131]()

### Test Execution with UV

Instructor uses `uv` for fast, reliable dependency management and test execution:

**Setup Pattern:**
```bash
# Install uv
uv python install 3.11

# Install project with all extras
uv sync --all-extras

# Run tests with pytest-xdist for parallelization
uv run pytest tests/ --asyncio-mode=auto -n auto
```

The `-n auto` flag enables parallel test execution across CPU cores, significantly speeding up the test suite.

**Sources:** [.github/workflows/test.yml:16-26]()

## CI/CD Pipeline

The CI/CD pipeline uses GitHub Actions to orchestrate testing, with specialized workflows for different test categories.

### Main Test Workflow Architecture

```mermaid
graph TB
    subgraph "Workflow_Triggers"
        PR["Pull Request"]
        PUSH["Push to main"]
    end
    
    subgraph "test_yml_Execution_Flow"
        CORE["core-tests<br/>Job"]
        CORE_OPENAI["core-openai<br/>Job"]
        CORE_ANTHROPIC["core-anthropic<br/>Job"]
        CORE_GOOGLE["core-google<br/>Job"]
        CORE_OTHER["core-other<br/>Job"]
        PROVIDER_MATRIX["provider-tests<br/>Matrix Strategy"]
        AUTO_CLIENT["auto-client-test<br/>Job"]
    end
    
    subgraph "Provider_Matrix_Jobs"
        P_OPENAI["OpenAI Tests<br/>test_openai/"]
        P_ANTHROPIC["Anthropic Tests<br/>test_anthropic/"]
        P_GEMINI["Gemini Tests<br/>test_gemini/"]
        P_GENAI["GenAI Tests<br/>test_genai/"]
        P_VERTEXAI["VertexAI Tests<br/>test_vertexai/"]
        P_WRITER["Writer Tests<br/>test_writer/"]
    end
    
    subgraph "Environment_Setup"
        UV_INSTALL["Install uv<br/>astral-sh/setup-uv@v4"]
        PY_INSTALL["uv python install 3.11"]
        SYNC["uv sync --all-extras"]
        SECRETS["API Keys from<br/>GitHub Secrets"]
    end
    
    PR --> CORE
    PUSH --> CORE
    
    CORE -->|"needs: core-tests"| CORE_OPENAI
    CORE -->|"needs: core-tests"| CORE_ANTHROPIC
    CORE -->|"needs: core-tests"| CORE_GOOGLE
    CORE -->|"needs: core-tests"| CORE_OTHER
    
    CORE_OPENAI -->|"needs"| PROVIDER_MATRIX
    CORE_ANTHROPIC -->|"needs"| PROVIDER_MATRIX
    CORE_GOOGLE -->|"needs"| PROVIDER_MATRIX
    CORE_OTHER -->|"needs"| PROVIDER_MATRIX
    
    PROVIDER_MATRIX --> P_OPENAI
    PROVIDER_MATRIX --> P_ANTHROPIC
    PROVIDER_MATRIX --> P_GEMINI
    PROVIDER_MATRIX --> P_GENAI
    PROVIDER_MATRIX --> P_VERTEXAI
    PROVIDER_MATRIX --> P_WRITER
    
    CORE_OPENAI -->|"needs"| AUTO_CLIENT
    CORE_ANTHROPIC -->|"needs"| AUTO_CLIENT
    CORE_GOOGLE -->|"needs"| AUTO_CLIENT
    CORE_OTHER -->|"needs"| AUTO_CLIENT
    
    CORE --> UV_INSTALL
    UV_INSTALL --> PY_INSTALL
    PY_INSTALL --> SYNC
    SYNC --> SECRETS
```

The workflow in [.github/workflows/test.yml:1-201]() orchestrates testing through dependency chains:

**Job Dependencies:**
1. **core-tests** runs first, validating library logic without provider calls
2. **core-{provider}** jobs run in parallel after core tests pass
3. **provider-tests** matrix runs after core provider tests
4. **auto-client-test** runs after core provider tests

**Matrix Strategy:**

The provider tests use a matrix strategy for parallelization:

```yaml
strategy:
  fail-fast: false
  matrix:
    provider:
      - name: OpenAI
        env_key: OPENAI_API_KEY
        test_path: tests/llm/test_openai
      - name: Anthropic
        env_key: ANTHROPIC_API_KEY
        test_path: tests/llm/test_anthropic
      # ... more providers
```

Each matrix job runs independently with `fail-fast: false`, ensuring that a failure in one provider doesn't block others.

**Sources:** [.github/workflows/test.yml:1-201]()

### Job Configuration Details

#### Core Tests Job

The core tests job excludes provider-specific tests using pytest's `-k` filter:

```yaml
- name: Run core tests
  run: >-
    uv run pytest tests/ --asyncio-mode=auto -n auto
    -k 'not test_core_providers and not test_openai and not test_anthropic
    and not test_gemini and not test_genai and not test_writer and not
    test_vertexai and not docs'
```

This runs all tests except those requiring live provider API calls.

**Sources:** [.github/workflows/test.yml:24-29]()

#### Core Provider Tests Jobs

Each core provider job tests a specific provider in isolation:

```yaml
- name: Run core provider tests (OpenAI)
  run: uv run pytest tests/llm/test_core_providers -v --asyncio-mode=auto -n auto -k "openai"
  env:
    INSTRUCTOR_ENV: CI
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

**Sources:** [.github/workflows/test.yml:54-59]()

#### Provider Tests Matrix

The provider matrix job dynamically tests each provider:

```yaml
- name: Run ${{ matrix.provider.name }} tests
  run: uv run pytest ${{ matrix.provider.test_path }} --asyncio-mode=auto -n auto
  env:
    INSTRUCTOR_ENV: CI
    ${{ matrix.provider.env_key }}: ${{ secrets[matrix.provider.env_key] }}
```

The `${{ matrix.provider.env_key }}` syntax dynamically sets the environment variable based on the provider being tested.

**Sources:** [.github/workflows/test.yml:170-174]()

#### Auto Client Tests

The auto client tests validate the `from_provider()` factory function:

```yaml
- name: Run Auto Client tests
  run: uv run pytest tests/test_auto_client.py --asyncio-mode=auto -n auto
  env:
    INSTRUCTOR_ENV: CI
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
    GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY }}
    COHERE_API_KEY: ${{ secrets.COHERE_API_KEY }}
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
    XAI_API_KEY: ${{ secrets.XAI_API_KEY }}
```

This requires multiple API keys since it tests provider detection and routing.

**Sources:** [.github/workflows/test.yml:192-201]()

### Additional Workflows

#### Documentation Tests Workflow

The documentation tests workflow runs monthly to validate documentation examples:

```yaml
name: Test Docs
on:
  schedule:
    - cron: '0 0 1 * *'  # Runs at 00:00 on the 1st of every month
```

This workflow:
1. Installs system dependencies required for documentation tools
2. Uses Poetry for dependency management (legacy)
3. Runs `pytest tests/docs --asyncio-mode=auto`

**Sources:** [.github/workflows/test_docs.yml:1-37]()

#### Weekly Evaluation Workflow

The weekly evaluation workflow runs comprehensive tests on a schedule:

```yaml
name: Weekly Tests
on:
  workflow_dispatch:
  schedule:
    - cron: "0 0 * * 0"  # Runs at 00:00 UTC every Sunday
```

This workflow runs the entire test suite including provider tests, useful for detecting breaking changes in provider APIs.

**Sources:** [.github/workflows/evals.yml:1-34]()

### Environment Configuration

Tests use environment variables for configuration:

| Variable | Purpose |
|----------|---------|
| `INSTRUCTOR_ENV=CI` | Signals CI environment for conditional test logic |
| `{PROVIDER}_API_KEY` | Provider-specific API credentials |
| `OPENAI_API_KEY` | Required for OpenAI and OpenAI-compatible providers |
| `ANTHROPIC_API_KEY` | Required for Anthropic/Claude tests |
| `GOOGLE_API_KEY` | Required for Google GenAI and Vertex AI tests |

API keys are stored as GitHub Secrets and injected into jobs via the `env:` configuration.

**Sources:** [.github/workflows/test.yml:30-36]()

## Contributing Guidelines

Contributors to instructor should follow these guidelines to ensure smooth integration of new features and fixes.

### Development Environment Setup

**Install Dependencies:**

```bash
# Clone the repository
git clone https://github.com/567-labs/instructor.git
cd instructor

# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install Python 3.11
uv python install 3.11

# Install all dependencies including dev and test extras
uv sync --all-extras --dev
```

**Running Tests Locally:**

```bash
# Run all tests (requires API keys)
uv run pytest tests/ --asyncio-mode=auto

# Run only core tests (no API keys needed)
uv run pytest tests/ -k "not test_openai and not test_anthropic" --asyncio-mode=auto

# Run tests in parallel for faster execution
uv run pytest tests/ --asyncio-mode=auto -n auto

# Run specific provider tests
uv run pytest tests/llm/test_openai --asyncio-mode=auto
```

**Set Up API Keys:**

Create a `.env` file or set environment variables:

```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GOOGLE_API_KEY="..."
export COHERE_API_KEY="..."
```

**Sources:** [.github/workflows/test.yml:16-26]()

### Adding a New Provider

To add support for a new LLM provider, follow this structure:

**1. Create Provider Directory:**

```
instructor/providers/{provider_name}/
├── __init__.py       # Export from_* function
├── client.py         # from_{provider} implementation
└── util.py           # Provider-specific utilities
```

**2. Implement Provider Client:**

Create `client.py` with a `from_{provider}` function that:
- Accepts the provider's native client
- Sets appropriate default mode
- Wraps client with `instructor.Instructor` or `instructor.AsyncInstructor`

**3. Add Provider Tests:**

```
tests/llm/test_{provider}/
├── conftest.py       # Client fixture and API key check
├── util.py           # Supported models and modes
├── test_simple.py    # Basic extraction test
└── test_modes.py     # Mode compatibility tests
```

**Test Template:**
```python
# conftest.py
import pytest
import os

@pytest.fixture
def client():
    api_key = os.getenv("{PROVIDER}_API_KEY")
    if not api_key:
        pytest.skip("API key not found")
    
    from provider_sdk import Client
    return Client(api_key=api_key)

# test_simple.py
import instructor
from pydantic import BaseModel

def test_basic_extraction(client):
    class User(BaseModel):
        name: str
        age: int
    
    instructor_client = instructor.from_{provider}(client)
    user = instructor_client.chat.completions.create(
        model="provider-model",
        response_model=User,
        messages=[{"role": "user", "content": "Jason is 25"}]
    )
    
    assert user.name == "Jason"
    assert user.age == 25
```

**4. Update Provider Matrix:**

Add the new provider to [.github/workflows/test.yml]() in the provider matrix:

```yaml
matrix:
  provider:
    - name: {Provider Name}
      env_key: {PROVIDER}_API_KEY
      test_path: tests/llm/test_{provider}
```

**5. Document the Provider:**

Add provider documentation to the appropriate page (see [Provider Support Matrix](#4.2)).

**Sources:** [.github/workflows/test.yml:140-159]()

### Code Quality Standards

#### Type Hints

All public functions should have complete type hints:

```python
from typing import Optional
from pydantic import BaseModel

def process_response(
    response: dict,
    model: type[BaseModel],
    mode: instructor.Mode
) -> BaseModel:
    ...
```

#### Testing Standards

- Use parametrized tests for mode and model combinations
- Use fixtures for client initialization
- Skip tests gracefully if API keys are missing
- Use `@pytest.mark.asyncio` for async tests
- Use descriptive test names: `test_{functionality}_{scenario}`

#### Documentation

- Add docstrings to all public functions and classes
- Include usage examples in docstrings
- Update relevant wiki pages when adding features
- Ensure documentation examples are tested

**Sources:** [tests/test_function_calls.py:1-317]()

### Pull Request Process

**1. Create Feature Branch:**

```bash
git checkout -b feature/your-feature-name
```

**2. Make Changes:**
- Write tests first (TDD approach recommended)
- Implement functionality
- Ensure tests pass locally
- Update documentation

**3. Run Pre-commit Checks:**

```bash
# Run all tests
uv run pytest tests/ --asyncio-mode=auto -n auto

# Run type checking (if configured)
uv run mypy instructor/
```

**4. Commit and Push:**

```bash
git add .
git commit -m "Add feature: description"
git push origin feature/your-feature-name
```

**5. Create Pull Request:**
- Provide clear description of changes
- Reference any related issues
- Ensure CI passes
- Request review from maintainers

**CI Validation:**

The CI pipeline will automatically:
- Run core tests
- Run provider-specific tests
- Check for test coverage
- Validate documentation builds

All checks must pass before merge.

**Sources:** [.github/workflows/test.yml:1-201]()

### Best Practices

#### For Provider Implementations

- Use provider's native SDK types when possible
- Support both sync and async clients
- Handle provider-specific error cases
- Document provider limitations
- Test with multiple models

#### For Core Features

- Maintain backwards compatibility
- Use deprecation warnings for breaking changes
- Add hooks for observability
- Provide clear error messages
- Write comprehensive tests

#### For Documentation

- Include runnable code examples
- Show both basic and advanced usage
- Document edge cases and limitations
- Keep examples up to date with API changes

**Sources:** [.github/workflows/test.yml:1-201](), [tests/test_function_calls.py:1-317]()

## Quality Assurance

The instructor project implements multiple layers of quality assurance to maintain reliability across its extensive provider ecosystem.

### Quality Assurance Framework

```mermaid
graph TB
    subgraph "Automated Testing"
        A["Unit Tests"] --> B["pytest Framework"]
        C["Integration Tests"] --> D["Provider Testing"]
        E["Documentation Tests"] --> F["Live API Validation"]
        G["Weekly Evaluations"] --> H["Comprehensive Coverage"]
    end
    
    subgraph "Code Quality"
        I["Type Checking"] --> J["Pydantic Models"]
        K["API Validation"] --> L["OpenAI Schema"]
        M["Error Handling"] --> N["Retry Logic"]
        O["Performance"] --> P["Async Support"]
    end
    
    subgraph "Continuous Integration"
        Q["Pull Request Checks"] --> R["test_docs.yml"]
        S["Scheduled Testing"] --> T["evals.yml"]
        U["Multi-Provider Support"] --> V["Matrix Testing"]
        W["Environment Isolation"] --> X["Poetry & UV"]
    end
```

### Testing Best Practices

The codebase demonstrates several testing best practices:

1. **Parametrized Testing**: Using `@pytest.mark.parametrize` with `product(models, modes)` for comprehensive coverage
2. **Conditional Testing**: Using `@pytest.mark.skip()` for tests that need special conditions
3. **Structured Assertions**: Validating both individual fields and collection properties
4. **Environment Configuration**: Using environment variables for API keys and sensitive data

**Sources:** [tests/llm/test_perplexity/test_modes.py:1-98](), [.github/workflows/test_docs.yml:36-38](), [.github/workflows/evals.yml:32-35]()

---

