<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 13 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_pytest.yml](.github/workflows/run_pytest.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [aisuite/framework/asr_params.py](aisuite/framework/asr_params.py)
- [aisuite/providers/inception_provider.py](aisuite/providers/inception_provider.py)
- [tests/client/test_prerelease.py](tests/client/test_prerelease.py)
- [tests/providers/test_huggingface_provider.py](tests/providers/test_huggingface_provider.py)
- [tests/providers/test_inception_provider.py](tests/providers/test_inception_provider.py)
- [tests/test-data/test_audio.mp3](tests/test-data/test_audio.mp3)

</details>



This document provides information for developers who want to contribute to the aisuite library. It covers setting up a development environment, the contribution workflow, and testing procedures. For user-facing documentation about using aisuite, see [Getting Started](#2), and for information about specific features, refer to [Core Architecture](#3).

## Development Environment Setup

```mermaid
flowchart TD
    A["Prerequisites"] --> B["Fork Repository"]
    B --> C["Clone Locally"]
    C --> D["Create Branch"]
    D --> E["Install Poetry"]
    E --> F["poetry install --with dev,test"]
    F --> G["pre-commit install"]
    G --> H["Ready to Develop"]
```

To contribute to aisuite, you'll need to set up a proper development environment.

### Prerequisites

- **Python**: 3.10, 3.11, or 3.12 (as specified in `pyproject.toml`)
- **Git**: For version control
- **Poetry**: Dependency and package management

### Setting Up Your Environment

1. **Fork and Clone the Repository**

   First, [fork](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo) the aisuite repository on GitHub, then clone your fork:

   ```bash
   git clone https://github.com/<YOUR_GITHUB_USER>/aisuite.git
   cd aisuite
   ```

2. **Create a Branch**

   Create a new branch for your changes:

   ```bash
   git checkout -B <username>/<description>
   ```

3. **Install Dependencies**

   Use Poetry to install development and test dependencies:

   ```bash
   poetry install --with dev,test
   ```

   This installs packages from the `[tool.poetry.group.dev.dependencies]` and `[tool.poetry.group.test.dependencies]` groups.

   To install optional provider dependencies:

   ```bash
   # Install all provider dependencies
   poetry install --all-extras
   
   # Or install specific provider dependencies
   poetry install -E openai -E anthropic -E deepgram
   ```

4. **Set Up Pre-commit Hooks**

   Install pre-commit hooks to ensure consistent code formatting with `black`:

   ```bash
   pre-commit install
   ```

   The pre-commit configuration automatically runs `black` on staged files before each commit.

Sources: [pyproject.toml:1-89](), [pyproject.toml:49-77]()

## Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Install Dependencies"]
    D --> E["Make Changes"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -- No --> E
    G -- Yes --> H["Commit Changes"]
    H --> I["Push to Fork"]
    I --> J["Create Pull Request"]
    J --> K["Code Review"]
    K --> L{Approved?}
    L -- No --> E
    L -- Yes --> M["Merge to Main"]
```

### Contribution Process

1. **Make Your Changes**
   - Follow the code style guidelines.
   - Add appropriate documentation.
   - Write tests for new functionality.

2. **Run Tests Locally**
   - Ensure all tests pass before submitting your changes.
   - Run pre-commit hooks to check code formatting.

3. **Commit and Push**
   - Make focused, atomic commits with clear messages.
   - Push your changes to your fork.

4. **Submit a Pull Request**
   - Provide a clear description of the changes.
   - Link to any related issues.

Sources: [CONTRIBUTING.md:195-205]()

## Code Style and Documentation

The project follows the [Google styleguide](https://github.com/google/styleguide/blob/gh-pages/pyguide.md#38-comments-and-docstrings) for code documentation. Code formatting is enforced using `black` (version 24.4.2+) via pre-commit hooks.

### Formatting Workflow

```mermaid
flowchart LR
    A["git add files"] --> B["git commit"]
    B --> C["pre-commit Hooks"]
    C --> D{"black Checks Pass?"}
    D -- No --> E["Auto-format Files"]
    E --> F["Commit Rejected"]
    F --> G["Review Changes"]
    G --> A
    D -- Yes --> H["Commit Succeeds"]
```

When you run `git commit`, pre-commit will:
1. Run `black` on staged Python files.
2. Apply automatic formatting corrections if needed.
3. Reject the commit if changes were made.
4. Require you to review, add, and re-commit the formatted files.

### Manual Formatting

Run formatters manually on all files:

```bash
pre-commit run --all-files
```

Run `black` directly on specific files:

```bash
poetry run black path/to/file.py
```

### Code Documentation Standards

Follow Google's docstring format. For example, the `transcriptions.create` method in `DeepgramProvider` uses this format: [aisuite/providers/deepgram_provider.py:68-79]().

Sources: [pyproject.toml:50-51](), [aisuite/providers/deepgram_provider.py:68-79]()

## Testing Framework

```mermaid
flowchart TD
    A["Tests"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["LLM Tests"]
    A --> E["MCP Server Tests"]
    
    B --> F["pytest -m 'not integration'"]
    C --> G["pytest -m integration"]
    D --> H["pytest -m llm"]
    E --> I["pytest -m mcp_server"]
    
    J["CI Pipeline"] --> K["GitHub Actions"]
    K --> L[".github/workflows/run_pytest.yml"]
    L --> M["Run Unit Tests Only"]
    M --> N["Python 3.10"]
    M --> O["Python 3.11"]
    M --> P["Python 3.12"]
```

The aisuite project uses `pytest` for testing. Tests are organized using pytest markers defined in `pyproject.toml` [pyproject.toml:82-88]():

| Marker | Purpose | API Keys Required | Cost |
|--------|---------|-------------------|------|
| (none) | Unit tests that don't interact with external services | No | Free |
| `integration` | Tests that interact with external services | Yes | May incur costs |
| `llm` | Tests that make real LLM API calls (subset of integration) | Yes | Incurs API costs |
| `mcp_server` | Tests requiring MCP server functionality (e.g., npx, external MCP servers) | Yes | Free/varies |

### Running Tests

To run all unit tests (excluding integration tests):

```bash
poetry run pytest -m "not integration"
```

This is what the CI pipeline runs automatically on every push [.github/workflows/run_pytest.yml:23]().

To run integration tests (requires API keys configured):

```bash
poetry run pytest -m integration
```

To run only LLM tests (subset of integration that makes API calls):

```bash
poetry run pytest -m llm
```

To run only MCP server tests:

```bash
poetry run pytest -m mcp_server
```

To run a specific test file:

```bash
poetry run pytest tests/path/to/test_file.py
```

To run tests with coverage reporting:

```bash
poetry run pytest --cov=aisuite --cov-report=html
```

Sources: [pyproject.toml:82-88](), [.github/workflows/run_pytest.yml:1-24](), [tests/client/test_prerelease.py:1-74]()

### Test Markers Usage

When writing tests, apply the appropriate markers:

```python
import pytest

# Unit test (no marker needed)
def test_provider_initialization():
    provider = SomeProvider(api_key="test")
    assert provider is not None

# Integration test
@pytest.mark.integration
def test_api_connection():
    client = ai.Client()
    # Tests that connect to external services

# LLM test (incurs costs)
@pytest.mark.llm
@pytest.mark.integration  # Also mark as integration
def test_model_response():
    client = ai.Client()
    response = client.chat.completions.create(
        model="openai:gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello"}]
    )
    assert response.choices[0].message.content
```

Sources: [pyproject.toml:82-88](), [tests/client/test_prerelease.py:41-42](), [tests/client/test_prerelease.py:84-85]()

### Writing Tests

When adding new functionality, include appropriate tests in the `tests/` directory. Tests should:

1. **Test both successful and error cases.**
2. **Mock external API calls in unit tests** - Use `unittest.mock.patch` to avoid real API calls [tests/providers/test_inception_provider.py:29-33]().
3. **Be isolated** - Tests should not depend on the results of other tests.
4. **Have clear assertions** - Verify expected behavior explicitly [tests/providers/test_inception_provider.py:46]().
5. **Use appropriate markers** - Apply `@pytest.mark.integration`, `@pytest.mark.llm`, or `@pytest.mark.mcp_server` as needed.

#### Example: Unit Test with Mocking

```python
from unittest.mock import MagicMock, patch
import pytest
from aisuite.providers.inception_provider import InceptionProvider

def test_inception_provider():
    """Test provider initialization and chat completion mocking."""
    provider = InceptionProvider()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "mocked response"
    
    with patch.object(
        provider.client.chat.completions,
        "create",
        return_value=mock_response,
    ) as mock_create:
        response = provider.chat_completions_create(
            messages=[{"role": "user", "content": "Hello"}],
            model="mercury",
            temperature=0,
        )
        
        # Verify the mock was called correctly
        mock_create.assert_called_with(
            messages=[{"role": "user", "content": "Hello"}],
            model="mercury",
            temperature=0,
        )
        
        assert response.choices[0].message.content == "mocked response"
```

Sources: [tests/providers/test_inception_provider.py:1-47]()

#### Example: Integration Test with Parametrization

```python
@pytest.mark.integration
@pytest.mark.parametrize("model_id", [
    "openai:gpt-3.5-turbo",
    "anthropic:claude-3-5-sonnet-20240620",
    "mistral:open-mistral-7b"
])
def test_model_response(model_id: str):
    """Test that each model responds appropriately."""
    client = setup_client()
    messages = [{"role": "user", "content": "Hello"}]
    
    response = client.chat.completions.create(
        model=model_id,
        messages=messages,
        temperature=0.75
    )
    
    content = response.choices[0].message.content
    assert len(content) > 0
    assert isinstance(content, str)
```

Sources: [tests/client/test_prerelease.py:41-71]()

#### Example: Provider-Specific Integration Test

```python
@pytest.mark.integration
def test_deepgram_provider_specific_feature():
    """Test Deepgram-specific parameters are passed through correctly."""
    client = setup_client()
    
    result = client.audio.transcriptions.create(
        model="deepgram:nova-2",
        file="tests/test-data/test_audio.mp3",
        language="en",      # Common parameter
        punctuate=True,     # Deepgram-specific parameter
    )
    
    assert len(result.text) > 0
    # Verify provider-specific feature executed successfully
```

Sources: [tests/client/test_prerelease.py:145-174]()

## CI/CD Pipeline

```mermaid
flowchart LR
    A["Push/PR"] --> B["GitHub Actions Trigger"]
    B --> C["run_pytest.yml Workflow"]
    C --> D["Matrix Strategy"]
    D --> E["Python 3.10 Job"]
    D --> F["Python 3.11 Job"]
    D --> G["Python 3.12 Job"]
    
    E --> H["poetry install --all-extras --with test"]
    F --> H
    G --> H
    
    H --> I["poetry run pytest -m 'not integration'"]
    I --> J{Tests Pass?}
    J -- Yes --> K["Success ✓"]
    J -- No --> L["Failure ✗"]
```

The aisuite project uses GitHub Actions for continuous integration. The workflow is defined in `.github/workflows/run_pytest.yml` [.github/workflows/run_pytest.yml:1-24]().

### Pipeline Configuration

The CI pipeline runs on:
- **Triggers**: Every push and pull request.
- **Python versions**: 3.10, 3.11, 3.12 (matrix strategy).
- **Test scope**: Unit tests only (`-m "not integration"`) [.github/workflows/run_pytest.yml:23]().
- **Dependencies**: Installs all extras and test dependencies.

**Why Integration Tests Are Excluded:**
- Integration tests require API keys from multiple providers.
- Some tests incur API costs.
- External dependencies may cause flaky test results.
- Focus CI on fast, deterministic unit tests.

### Workflow Steps

```yaml
# From .github/workflows/run_pytest.yml
steps:
  - uses: actions/checkout@v4
  - name: Set up Python ${{ matrix.python-version }}
    uses: actions/setup-python@v5
  - name: Install dependencies
    run: |
      python -m pip install --upgrade pip
      pip install poetry
      poetry install --all-extras --with test
  - name: Test with pytest
    run: poetry run pytest -m "not integration"
```

Integration tests must be run manually by developers before submitting pull requests.

Sources: [.github/workflows/run_pytest.yml:1-24]()

## Pre-Release Testing

Before releasing a new version, run the pre-release tests to ensure compatibility with all supported providers:

```bash
poetry run pytest tests/client/test_prerelease.py -v
```

The pre-release test suite (`test_prerelease.py`) verifies:

**Chat Completions Testing:**
- Tests models: `anthropic:claude-3-5-sonnet-20240620`, `aws:meta.llama3-1-8b-instruct-v1:0`, `huggingface:mistralai/Mistral-7B-Instruct-v0.3`, `groq:llama3-8b-8192`, `mistral:open-mistral-7b`, `openai:gpt-3.5-turbo`, `cohere:command-r-plus-08-2024`, `inception:mercury` [tests/client/test_prerelease.py:18-27]().
- Sends a standardized pirate-themed prompt to each model [tests/client/test_prerelease.py:30-39]().
- Verifies responses contain expected content and are properly formatted [tests/client/test_prerelease.py:61-68]().

**ASR (Audio Transcription) Testing:**
- Tests models: `openai:whisper-1`, `deepgram:nova-2`, `google:latest_long`, `huggingface:openai/whisper-large-v3` [tests/client/test_prerelease.py:76-81]().
- Uses the test audio file at `tests/test-data/test_audio.mp3` [tests/client/test_prerelease.py:102]().
- Verifies portable parameter usage (e.g., `language="en"` works across all providers) [tests/client/test_prerelease.py:109]().
- Tests provider-specific features (e.g., `punctuate=True` for Deepgram) [tests/client/test_prerelease.py:162]().

You'll need valid API keys for all providers being tested. The test uses `python-dotenv` to load credentials from `.env` files [tests/client/test_prerelease.py:12]().

Sources: [tests/client/test_prerelease.py:1-243]()

## Complete Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Environment"
    participant GitHub as "GitHub"
    participant CI as "CI/CD Pipeline"
    
    Dev->>Local: 1. Fork & clone repo
    Dev->>Local: 2. git checkout -B username/feature
    Dev->>Local: 3. poetry install --with dev,test
    Dev->>Local: 4. pre-commit install
    Dev->>Local: 5. Make code changes
    Dev->>Local: 6. Write/update tests
    Dev->>Local: 7. poetry run pytest -m "not integration"
    Local-->>Dev: Unit tests result
    Dev->>Local: 8. poetry run pytest -m integration
    Local-->>Dev: Integration tests result
    Dev->>Local: 9. git commit (triggers pre-commit)
    Local-->>Dev: pre-commit checks (black formatting)
    Dev->>Local: 10. Fix formatting if needed
    Dev->>GitHub: 11. git push origin username/feature
    GitHub->>CI: 12. Trigger run_pytest.yml workflow
    CI->>CI: 13. Matrix build (Python 3.10, 3.11, 3.12)
    CI->>CI: 14. poetry run pytest -m "not integration"
    CI->>GitHub: 15. Report test results
    Dev->>GitHub: 16. Create Pull Request
    Note over GitHub: 17. Code review by maintainers
    GitHub->>Dev: 18. Request changes if needed
    Dev->>Local: 19. Address feedback
    Dev->>GitHub: 20. Push updates
    GitHub->>GitHub: 21. Approve & merge PR
```

### Key Checkpoints

Before pushing your changes, ensure:

1. **Unit tests pass**: `poetry run pytest -m "not integration"`.
2. **Integration tests pass** (if applicable): `poetry run pytest -m integration`.
3. **Code is formatted**: Pre-commit hooks run automatically, or run `pre-commit run --all-files`.
4. **Documentation is updated**: Add/update docstrings and wiki pages if needed.
5. **Examples work** (if applicable): Test any example code you've modified.

Sources: [.github/workflows/run_pytest.yml:1-24]()

## Child Pages

For more detailed information on specific development topics, see the following child pages:

- [Testing](#13.1) — Explain test structure, pytest markers (integration, llm, mcp_server), and running tests.
- [Adding New Providers](#13.2) — Step-by-step guide to implementing a new provider with the required interface and message conversion.
- [aisuite-code CLI](#13.3) — Document the aisuite-code command-line coding agent: installation, usage, /viewer command, approval-gated shell tools, and the reviewer subagent.
- [Contributing Guidelines](#13.4) — Development setup, code style (black, pre-commit), and contribution workflow.

## License

All contributions to aisuite must be compatible with the MIT License under which the project is distributed.

Sources: [LICENSE:1-19]()

---

