<!-- source: DeepWiki mcp.deepwiki.com · repo activeloopai/deeplake · page 8 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the development practices, contributing standards, and testing infrastructure for the Deep Lake codebase. It serves as a guide for developers who want to contribute to Deep Lake by explaining coding standards, testing procedures, and documentation requirements.

## Overview

The Deep Lake project follows established software development practices to maintain code quality and consistency. This includes code formatting standards, documentation conventions, static typing, comprehensive testing, and automated documentation generation.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        CodeChanges["Code Changes"] --> Formatting["Code Formatting<br/>(black)"]
        Formatting --> Typing["Static Typing<br/>(mypy)"]
        Typing --> Docstrings["Documentation<br/>(Google Docstrings)"]
        Docstrings --> Testing["Testing<br/>(pytest)"]
        Testing --> PRReview["Pull Request<br/>Review"]
        PRReview --> Merge["Merge to Main"]
    end
```

Sources: [CONTRIBUTING.md:3-14]()

## Code Standards

### Linting and Formatting

Deep Lake uses the [black](https://pypi.org/project/black/) Python formatter to maintain consistent code style. Contributors should format their code using black before submitting pull requests.

To format your code:
1. Install black: `pip install black`
2. Run black on your code: `black .` (in the directory you want to format)

Sources: [CONTRIBUTING.md:3-6]()

### Docstrings

All code should be documented using Google Docstrings format. This provides a consistent way to document function parameters, return values, exceptions, and examples.

Example Google Docstring format:
```python
def function_with_types_in_docstring(param1, param2):
    """Example function with types documented in the docstring.
    
    Args:
        param1 (int): The first parameter.
        param2 (str): The second parameter.
    
    Returns:
        bool: The return value. True for success, False otherwise.
    
    Raises:
        ValueError: If param1 is equal to param2.
    
    Examples:
        >>> function_with_types_in_docstring(1, '2')
        True
    """
    if param1 == param2:
        raise ValueError('param1 may not be equal to param2')
    return True
```

Sources: [CONTRIBUTING.md:8-11]()

### Static Typing

Deep Lake uses static typing to improve code readability and allow for type checking. Type annotations should be added to function arguments and return values.

```python
def example_function(arg1: str, arg2: int) -> bool:
    """Example function with static typing.
    
    Args:
        arg1: A string argument
        arg2: An integer argument
        
    Returns:
        A boolean result
    """
    return len(arg1) > arg2
```

The project uses `mypy` for static type checking, which is automatically run in GitHub Actions CI workflows.

Sources: [CONTRIBUTING.md:13-14]()

## Testing Infrastructure

Deep Lake has a comprehensive testing framework built with pytest. The test suite is designed to test functionality across different storage backends, including in-memory, local filesystem, S3, GCS, and Activeloop Cloud.

```mermaid
flowchart LR
    subgraph "Testing Infrastructure"
        pytest["pytest"] --> TestFixtures["Test Fixtures"]
        
        TestFixtures --> Decorators["Decorators:<br/>@enabled_datasets<br/>@enabled_storages<br/>@enabled_cache_chains"]
        
        TestFixtures --> StorageProviders["Storage Providers"]
        
        StorageProviders --> MemoryTests["Memory Tests"]
        StorageProviders --> LocalTests["Local Storage Tests"]
        StorageProviders --> S3Tests["S3 Tests"]
        StorageProviders --> GCSTests["GCS Tests"]
        StorageProviders --> HubCloudTests["Hub Cloud Tests"]
    end
```

Sources: [CONTRIBUTING.md:16-17](), [CONTRIBUTING.md:28-50]()

### Installation of Testing Dependencies

To run tests, you need to install the required dependencies:

```bash
pip3 install -r deeplake/requirements/common.txt
pip3 install -r deeplake/requirements/plugins.txt
pip3 install -r deeplake/requirements/tests.txt
```

Sources: [CONTRIBUTING.md:19-25]()

### Running Tests

Deep Lake tests can be configured to run against different storage backends. Some basic test commands:

| Command | Description |
|---------|-------------|
| `pytest .` | Run all tests with memory storage only |
| `pytest . --local` | Run all tests with memory and local storage |
| `pytest . --s3` | Run all tests with memory and S3 storage |
| `pytest . --gcs` | Run all tests with memory and GCS storage |
| `pytest . --memory-skip --hub-cloud` | Run all tests with Hub Cloud only |

Sources: [CONTRIBUTING.md:30-37]()

### Test Fixtures and Options

Deep Lake provides various pytest fixtures and options to customize test execution:

```mermaid
flowchart TD
    subgraph "Test Fixtures and Options"
        Options["pytest Options"] --> StorageOptions["Storage Options:<br/>--local<br/>--s3<br/>--gcs<br/>--hub-cloud<br/>--memory-skip"]
        
        Options --> UtilityOptions["Utility Options:<br/>--s3-path<br/>--keep-storage"]
        
        Fixtures["Test Fixtures"] --> DatasetFixtures["Dataset Fixtures:<br/>ds<br/>local_ds"]
        
        Fixtures --> StorageFixtures["Storage Fixtures:<br/>storage<br/>memory_storage"]
        
        Fixtures --> CacheFixtures["Cache Fixtures:<br/>cache_chain"]
    end
```

Sources: [CONTRIBUTING.md:40-50](), [CONTRIBUTING.md:60-100]()

#### Fixture Usage Examples

Dataset fixtures:

```python
@enabled_datasets
def test_dataset(ds: Dataset):
    # This test will run once per enabled storage provider
    # If no providers are explicitly enabled, only memory will be used
    pass


def test_local_dataset(local_ds: Dataset):
    # This test will run only once with a local dataset
    # If the `--local` option is not provided, this test will be skipped
    pass
```

Storage fixtures:

```python
@enabled_storages
def test_storage(storage: StorageProvider):
    # This test will run once per enabled storage provider
    # If no providers are explicitly enabled, only memory will be used
    pass


def test_memory_storage(memory_storage: StorageProvider):
    # This test will run only once with a memory storage provider
    # If the `--memory-skip` option is provided, this test will be skipped
    pass
```

Cache fixtures:

```python
@enabled_cache_chains
def test_cache(cache_chain: StorageProvider):
    # This test runs for every cache chain that contains all enabled storage providers
    # If only memory is enabled (no providers are explicitly enabled), this test will be skipped
    pass
```

Sources: [CONTRIBUTING.md:63-100]()

### Backwards Compatibility Testing

Deep Lake uses a separate GitHub repository ([buH](https://github.com/activeloopai/buH)) for backwards compatibility tests.

Sources: [CONTRIBUTING.md:37-38]()

## API Documentation Generation

Deep Lake uses pdoc3 to generate API documentation. The documentation is hosted at https://api-docs.activeloop.ai/

To generate API documentation locally:

```bash
pdoc3 --html --output-dir api_docs --template-dir pdoc/templates hub
```

Sources: [CONTRIBUTING.md:102-110]()

## Contribution Workflow

The typical workflow for contributing to Deep Lake follows these steps:

```mermaid
sequenceDiagram
    participant Developer
    participant Repository as "Deep Lake Repository"
    participant CI as "CI/GitHub Actions"
    participant Maintainer

    Developer->>Developer: Fork repository
    Developer->>Developer: Create feature branch
    Developer->>Developer: Make code changes
    Developer->>Developer: Run black formatter
    Developer->>Developer: Add type annotations
    Developer->>Developer: Add Google Docstrings
    Developer->>Developer: Run tests locally
    Developer->>Repository: Create pull request
    Repository->>CI: Trigger CI checks
    CI->>CI: Run black check
    CI->>CI: Run mypy check
    CI->>CI: Run tests
    CI-->>Repository: Report status
    Repository-->>Developer: Request changes (if needed)
    Developer->>Repository: Address feedback
    Repository->>Maintainer: Review PR
    Maintainer->>Repository: Approve changes
    Repository->>Repository: Merge PR
```

Sources: [CONTRIBUTING.md]()

## GitHub Actions CI Pipeline

The project uses GitHub Actions for continuous integration, which automatically runs:

1. Code formatting check with black
2. Type checking with mypy
3. Unit tests with pytest across different storage configurations
4. Documentation generation

Each pull request must pass these checks before being merged into the main branch.

## Additional Resources

For contributors who are new to the tools and practices used in Deep Lake, the following resources may be helpful:

- [pytest documentation](https://docs.pytest.org/en/6.2.x/)
- [pytest fixtures](https://docs.pytest.org/en/6.2.x/fixture.html)
- [pytest parametrization](https://docs.pytest.org/en/6.2.x/parametrize.html)
- [Google Docstrings example](https://sphinxcontrib-napoleon.readthedocs.io/en/latest/example_google.html)
- [mypy documentation](https://mypy.readthedocs.io/en/stable/)
- [black documentation](https://black.readthedocs.io/en/stable/)

Sources: [CONTRIBUTING.md:52-58]()

---

