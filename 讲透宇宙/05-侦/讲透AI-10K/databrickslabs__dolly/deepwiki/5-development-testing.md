<!-- source: DeepWiki mcp.deepwiki.com · repo databrickslabs/dolly · page 5 Development & Testing · fetched 2026-11-19 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [requirements_dev.txt](requirements_dev.txt)
- [run_pytest.sh](run_pytest.sh)
- [test/test_trainer.py](test/test_trainer.py)
- [training/__init__.py](training/__init__.py)

</details>



This page provides documentation for developers who want to contribute to or extend the Dolly project. It covers setting up the development environment, running tests, and contribution guidelines.

For information about the training system implementation, see [Training System](#2). For information about the inference system, see [Inference System](#4).

## Development Environment Setup

To set up a development environment for Dolly, you need to install the required development dependencies:

```bash
pip install -r requirements.txt  # Main project dependencies
pip install -r requirements_dev.txt  # Development dependencies
```

The `requirements_dev.txt` file includes additional dependencies specifically for development:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pytest | 7.1.2 | Testing framework |
| pytest-cov | 3.0.0 | Test coverage reporting |
| torchvision | 0.14.1 | PyTorch utilities |

```mermaid
graph TD
    subgraph "Development Environment"
        A["requirements_dev.txt"] -->|includes| B["requirements.txt"]
        A -->|includes| C["pytest==7.1.2"]
        A -->|includes| D["pytest-cov==3.0.0"]
        A -->|includes| E["torchvision==0.14.1"]
    end
```

Sources: [requirements_dev.txt:1-4]()

## Testing Framework

Dolly uses pytest as its testing framework. Tests are organized in the `test/` directory and validate core functionality of the system.

### Running Tests

The repository includes a shell script that simplifies running tests with coverage reporting:

```bash
./run_pytest.sh
```

This script runs pytest with the following configuration:
- Measures code coverage for the `dolly` package
- Generates HTML coverage reports
- Outputs coverage summary to terminal
- Checks branch coverage

```mermaid
graph TD
    subgraph "Test Execution Flow"
        A["run_pytest.sh"] -->|executes| B["python -m pytest"]
        B -->|with option| C["--cov=dolly"]
        B -->|with option| D["--cov-report=html"]
        B -->|with option| E["--cov-report=term"]
        B -->|with option| F["--cov-branch"]
        B -->|runs| G["Test Files"]
        G -->|including| H["test/test_trainer.py"]
    end
```

Sources: [run_pytest.sh:5-10]()

### Test Structure

The test suite validates key components of the Dolly system. For example, `test_trainer.py` contains tests for the trainer module:

```mermaid
graph LR
    subgraph "test/test_trainer.py"
        A["test_tokenizer()"] -->|validates| B["Tokenizer Functionality"]
        C["test_load_training_dataset()"] -->|validates| D["Dataset Loading"]
    end
    
    subgraph "training/trainer.py"
        E["load_tokenizer()"] -->|implements| B
        F["load_training_dataset()"] -->|implements| D
    end
    
    A -->|imports from| E
    C -->|imports from| F
```

Sources: [test/test_trainer.py:1-11]()

The test file includes:

1. **Tokenizer Test**: Ensures the tokenizer correctly encodes and decodes text
   ```python
   def test_tokenizer():
       """Make sure we can encode and decode with the tokenizer"""
       tokenizer = load_tokenizer()
       assert tokenizer.decode(tokenizer.encode("Hello Dolly!")) == "Hello Dolly!"
   ```

2. **Dataset Loading Test**: Verifies the training dataset loads correctly and contains sufficient data
   ```python
   def test_load_training_dataset():
       """Make sure we can load the training dataset and it has records"""
       dataset = load_training_dataset()
       assert dataset.num_rows > 50_000
   ```

Sources: [test/test_trainer.py:3-11]()

## Code Coverage

The project uses pytest-cov for measuring test coverage. Coverage configuration is specified in `.coveragerc`:

```
[report]
exclude_lines =
    pragma: no cover
    if TYPE_CHECKING:
    raise NotImplementedError
    if __name__ == "__main__":
```

This configuration excludes certain patterns from coverage reporting:
- Lines marked with `# pragma: no cover`
- Type checking blocks
- Unimplemented methods raising `NotImplementedError`
- Script entry points

To view coverage reports after running tests:
- Check the terminal output for a summary
- Open `htmlcov/index.html` in a browser for detailed reports

Sources: [.coveragerc:1-6](), [run_pytest.sh:5-10]()

## Contributing Guidelines

The Dolly project welcomes community contributions. As stated in `CONTRIBUTING.md`:

> We happily welcome contributions to Dolly. We use GitHub Issues to track community reported issues and GitHub Pull Requests for accepting changes.

```mermaid
graph TD
    subgraph "Contribution Workflow"
        A["Identify Issue/Feature"] --> B["Fork Repository"]
        B --> C["Clone Fork Locally"]
        C --> D["Create Feature Branch"]
        D --> E["Implement Changes"]
        E --> F["Write/Update Tests"]
        F --> G["Run Tests with run_pytest.sh"]
        G -->|Tests Pass| H["Submit Pull Request"]
        G -->|Tests Fail| E
        H --> I["Code Review Process"]
        I -->|Changes Requested| E
        I -->|Approved| J["Merge to Main Branch"]
    end
```

Sources: [CONTRIBUTING.md:1]()

### Development Best Practices

When contributing to Dolly:

1. **Test Your Changes**: Ensure all tests pass and add tests for new functionality
2. **Maintain Code Coverage**: Use the coverage reports to ensure your code is well-tested
3. **Document Your Work**: Update documentation to reflect your changes
4. **Submit Focused PRs**: Keep pull requests focused on a single issue or feature

## Development Tools Overview

The repository includes several tools to assist with development:

| Tool | Purpose | Location |
|------|---------|----------|
| `run_pytest.sh` | Script for running tests with coverage | Root directory |
| `.coveragerc` | Configuration for code coverage reporting | Root directory |
| `requirements_dev.txt` | Specification of development dependencies | Root directory |

Sources: [run_pytest.sh:1-10](), [.coveragerc:1-6](), [requirements_dev.txt:1-4]()

These tools form an integrated development environment that helps maintain code quality through automated testing and coverage reporting.

---

