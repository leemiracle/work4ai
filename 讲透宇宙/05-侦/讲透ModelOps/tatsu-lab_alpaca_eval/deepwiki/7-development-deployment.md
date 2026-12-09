<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 7 Development & Deployment · fetched 2026-11-28 -->

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration_tests.yml](.github/workflows/integration_tests.yml)
- [.github/workflows/set_version.py](.github/workflows/set_version.py)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.github/workflows/update_pypi.yml](.github/workflows/update_pypi.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/alpaca_eval/decoders/__init__.py](src/alpaca_eval/decoders/__init__.py)
- [src/alpaca_eval/decoders/bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py)
- [tests/integration_tests/test_decoders_integration.py](tests/integration_tests/test_decoders_integration.py)

</details>



This document serves as a comprehensive guide for developers working on the AlpacaEval project. It covers setting up a development environment, understanding the system architecture, contributing new functionality, testing processes, and deploying new releases. For information about using AlpacaEval for model evaluation, see [Examples & Usage](#8).

## Development Environment Setup

### Installation Options

AlpacaEval uses a modular dependency system to minimize unnecessary installations. There are several installation options depending on your development needs:

```bash
# Basic installation (core functionality only)
pip install -e .

# Development installation (includes testing tools, linting, etc.)
pip install -e .[dev]

# Complete installation (all dependencies)
pip install -e .[all]

# API-only installation (for working with remote models)
pip install -e .[api]

# Local models installation (for running models locally)
pip install -e .[local]
```

The package uses Python 3.10 or higher as specified in [setup.py:71](). Different dependency groups are defined as follows:

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| Core | Basic functionality | datasets, openai, pandas, tiktoken, fire, scipy |
| dev | Development tools | pre-commit, black, isort, pytest |
| analysis | Data visualization | seaborn, matplotlib, jupyterlab |
| local | Local model inference | transformers, torch, vllm, peft |
| api | API integrations | anthropic, cohere, replicate, boto3 |

Sources: [setup.py:14-43](), [setup.py:52-69](), [requirements.txt:1-9]()

### Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Setup Environment"]
    C --> D["Install Dependencies"]
    D --> E["Create Feature Branch"]
    E --> F["Implement Changes"]
    F --> G["Run Tests"]
    G --> |"Tests Pass"| H["Create Pull Request"]
    G --> |"Tests Fail"| F
    H --> I["Code Review"]
    I --> |"Approved"| J["Merge to Main"]
    I --> |"Changes Requested"| F
    J --> K["Release"]
```

Sources: [.github/workflows/unit_tests.yml:1-35]()

## Adding New Model Integrations

AlpacaEval is designed to be extended with new model integrations. The decoder system uses a registry pattern to manage different model completion functions.

### Decoder Architecture

```mermaid
classDiagram
    class "get_fn_completions()" {
        +Returns completion function based on name
        +Handles import errors
        +Provides helpful error messages
    }
    
    class "BaseDecoder" {
        <<interface>>
        +completions(prompts, **kwargs): dict
    }
    
    class "openai_completions()" {
        +Implements OpenAI API
    }
    
    class "anthropic_completions()" {
        +Implements Anthropic API
    }
    
    class "huggingface_local_completions()" {
        +Implements HuggingFace local
    }
    
    class "vllm_local_completions()" {
        +Implements VLLM local
    }
    
    class "YourNewDecoder()" {
        +Implement your new model
    }
    
    "get_fn_completions()" --> "openai_completions()"
    "get_fn_completions()" --> "anthropic_completions()" 
    "get_fn_completions()" --> "huggingface_local_completions()"
    "get_fn_completions()" --> "vllm_local_completions()"
    "get_fn_completions()" --> "YourNewDecoder()"
    
    "BaseDecoder" <|.. "openai_completions()"
    "BaseDecoder" <|.. "anthropic_completions()"
    "BaseDecoder" <|.. "huggingface_local_completions()" 
    "BaseDecoder" <|.. "vllm_local_completions()"
    "BaseDecoder" <|.. "YourNewDecoder()"
```

Sources: [src/alpaca_eval/decoders/__init__.py:1-116]()

### Adding a New Decoder

To add a new model integration, follow these steps:

1. Create a new Python file in the `src/alpaca_eval/decoders/` directory
2. Implement a completion function that takes prompts and returns a dictionary with completions
3. Add the new function to the `get_fn_completions` registry

Example decoder implementation pattern (based on the [bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py) decoder):

```python
def your_model_completions(
    prompts: Sequence[str],
    max_tokens: int = 2048,
    model_name: str = "your-model-name",
    num_procs: int = 3,
    **decoding_kwargs,
) -> dict[str, list]:
    """
    Decode with Your Model API.
    
    Parameters
    ----------
    prompts : list of str
        Prompts to get completions for.
    
    model_name : str, optional
        Name of the model to use.
        
    ... other parameters ...
    
    Returns
    -------
    dict with keys:
        - completions: list of generation outputs
        - price_per_example: list of costs
        - time_per_example: list of generation times
    """
    # Implementation details
    # ...
    
    return dict(
        completions=completions, 
        price_per_example=prices, 
        time_per_example=times
    )
```

Then add your decoder to the registry in `get_fn_completions`:

```python
elif name == "your_model_completions":
    try:
        from .your_model import your_model_completions
    except ImportError as e:
        packages = ["required-package"]
        logging.exception(f"You need {packages} to use your_model_completions. Error:")
        raise e
    
    return your_model_completions
```

Sources: [src/alpaca_eval/decoders/__init__.py:5-116](), [src/alpaca_eval/decoders/bedrock_anthropic.py:1-123]()

## Testing

AlpacaEval uses pytest for both unit and integration testing. The repository has a structured approach to testing with separate workflows for different types of tests.

### Testing Structure

```mermaid
graph TD
    subgraph "Test Types"
        A["Unit Tests"]
        B["Integration Tests"]
        C["Doctests"]
    end
    
    subgraph "CI Pipeline"
        D["GitHub Actions"]
        E["Unit Test Workflow"]
        F["Integration Test Workflow"]
    end
    
    subgraph "Local Testing"
        G["pytest"]
        H["pytest --slow"]
        I["pytest --doctest-modules"]
    end
    
    A --> E
    B --> F
    C --> E
    
    E --> D
    F --> D
    
    G --> A
    H --> B
    I --> C
```

Sources: [.github/workflows/unit_tests.yml:1-35](), [.github/workflows/integration_tests.yml:1-33](), [tests/integration_tests/test_decoders_integration.py:1-86]()

### Running Tests Locally

To run the different test suites locally:

```bash
# Run unit tests only
pytest tests/ --ignore=tests/integration_tests

# Run integration tests (requires API keys)
pytest --slow tests/integration_tests

# Run doctests
pytest --doctest-modules --ignore=src/alpaca_eval/decoders src/alpaca_eval/
```

Integration tests require API keys for various services (OpenAI, Anthropic, etc.) set as environment variables. These tests are marked with `@pytest.mark.slow` to avoid running them during regular development.

Sources: [.github/workflows/unit_tests.yml:30-35](), [.github/workflows/integration_tests.yml:23-33](), [tests/integration_tests/test_decoders_integration.py:22-85]()

## Deployment Process

AlpacaEval uses GitHub Actions for automated deployment to PyPI. The process involves versioning, tagging, and publishing.

### Release Workflow

```mermaid
stateDiagram-v2
    [*] --> TriggerRelease
    TriggerRelease --> UpdateVersion: Manual trigger with version
    UpdateVersion --> CommitVersionChange: set_version.py
    CommitVersionChange --> CreateGitTag: "v{version}"
    CreateGitTag --> CreateGitHubRelease
    CreateGitHubRelease --> BuildPackage: Python build
    BuildPackage --> PublishToPyPI: twine upload
    PublishToPyPI --> [*]
```

Sources: [.github/workflows/update_pypi.yml:1-72](), [.github/workflows/set_version.py:1-25]()

### Version Management

Versions are managed in the `src/alpaca_eval/__init__.py` file. The CI/CD pipeline updates this file automatically when a new release is triggered. The version number follows semantic versioning (MAJOR.MINOR.PATCH).

To trigger a new release:

1. Go to the GitHub repository
2. Click on "Actions"
3. Select the "Python package release" workflow
4. Click "Run workflow"
5. Enter the new version number (e.g., "1.2.3")
6. Click "Run workflow"

The workflow will:
1. Update the version in `__init__.py`
2. Commit and push the change
3. Create a Git tag for the version
4. Create a GitHub release
5. Build and publish the package to PyPI

Sources: [.github/workflows/update_pypi.yml:1-72](), [.github/workflows/set_version.py:1-25]()

## Continuous Integration

AlpacaEval uses GitHub Actions for CI/CD. There are several workflows:

1. **Unit Tests**: Run on every push to main and pull requests
2. **Integration Tests**: Run manually (requires API keys)
3. **PyPI Release**: Run manually to release new versions

These workflows ensure code quality and automate the deployment process.

### Unit Test Workflow

The unit test workflow runs on every push to main and pull request. It:
1. Sets up Python 3.10
2. Installs all dependencies
3. Runs pytest on all non-integration tests
4. Runs doctests on the codebase

Sources: [.github/workflows/unit_tests.yml:1-35]()

### Integration Test Workflow

The integration test workflow can be triggered manually. It:
1. Sets up Python 3.10
2. Installs all dependencies
3. Runs pytest on integration tests with API credentials

Sources: [.github/workflows/integration_tests.yml:1-33]()

## Best Practices

### Code Style

- Use black for code formatting
- Use isort for import sorting
- Follow PEP 8 guidelines for naming and style

### Documentation

- Document all public functions and classes with docstrings
- Use NumPy docstring format
- Include examples in docstrings where appropriate
- Keep the README.md up to date

### Pull Requests

- Create feature branches for new work
- Write descriptive commit messages
- Ensure all tests pass before submitting
- Link to relevant issues
- Request reviews from appropriate team members

Sources: [setup.py:14-19]()

---

