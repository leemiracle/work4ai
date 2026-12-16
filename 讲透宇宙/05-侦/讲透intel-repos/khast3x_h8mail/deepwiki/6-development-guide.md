<!-- source: DeepWiki mcp.deepwiki.com · repo khast3x/h8mail · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [h8mail/utils/version.py](h8mail/utils/version.py)
- [tests/test_h8mail.py](tests/test_h8mail.py)

</details>



This guide is intended for developers who want to contribute to the h8mail project. It covers the development environment setup, code organization, testing procedures, and the build and package process. For user documentation and installation instructions, see the [Installation](#2) page.

## Getting Started

This section covers the necessary steps to set up a development environment for h8mail.

### Prerequisites

Before you begin, make sure you have the following installed:

- Python 3.6 or higher
- pip (Python package manager)
- git

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/khast3x/h8mail.git
   cd h8mail
   ```

2. Install h8mail in development mode:
   ```bash
   pip install -e .
   ```

This installs h8mail in "editable" mode, allowing you to modify the code without reinstalling the package.

### Project Structure

```mermaid
graph TD
    Root["h8mail Repository"] --> h8mail["h8mail/"]
    Root --> tests["tests/"]
    Root --> docs["docs/"]
    Root --> setup["setup.py"]
    Root --> makefiles["Makefile"]
    Root --> ci[".travis.yml"]
    
    h8mail --> utils["utils/"]
    h8mail --> main["__main__.py"]
    h8mail --> init["__init__.py"]
    
    utils --> run["run.py"]
    utils --> classes["classes.py"]
    utils --> helpers["helpers.py"]
    utils --> localsearch["localsearch.py"]
    utils --> localgzipsearch["localgzipsearch.py"]
    utils --> version["version.py"]
```

Sources: [h8mail/utils/version.py](), [tests/test_h8mail.py]()

## Development Workflow

The typical development workflow for contributing to h8mail involves:

```mermaid
flowchart TD
    subgraph "Development Cycle"
        direction LR
        setup["1. Setup Environment"] --> feature["2. Implement Feature/Fix"]
        feature --> test["3. Write/Run Tests"]
        test --> lint["4. Code Formatting"]
        lint --> pr["5. Submit Pull Request"]
    end
    
    test --> |"Tests Fail"| feature
    lint --> |"Formatting Issues"| feature
```

### Coding Standards

h8mail follows these coding standards:

1. **Code Formatting**: The project uses Black for code formatting
2. **Editor Configuration**: Use the provided .editorconfig file
3. **Indentation**: 4 spaces (as defined in .editorconfig)
4. **Line Endings**: LF (Unix-style)
5. **Character Encoding**: UTF-8

Sources: [.editorconfig]()

## Testing

Testing is a crucial part of the development process. h8mail uses Python's unittest framework.

### Test Structure

```mermaid
graph TD
    Tests["TestH8mail Class"] --> Setup["setUp()"]
    Tests --> TearDown["tearDown()"]
    Tests --> Simple["test_000_simple()"]
    Tests --> LocalFiles["test_002_local_files_txt_gz()"]
    Tests --> Url["test_003_url()"]
    
    Setup --> MakeTempDir["make_temp_directory()"]
    TearDown --> CleanFiles["Clean temp files"]
    
    LocalFiles --> TxtLocal["TXT LOCAL Test"]
    LocalFiles --> TxtSingleFile["TXT LOCAL-SINGLFILE Test"]
    LocalFiles --> GzLocal["GZ LOCAL Test"]
    LocalFiles --> GzSingleFile["GZ LOCAL-SINGLEFILE Test"]
```

Sources: [tests/test_h8mail.py:64-119]()

### Running Tests

You can run tests using different methods:

1. Using Python's setup.py:
   ```bash
   python setup.py test
   ```

2. Using Make:
   ```bash
   make test
   ```

3. Running a specific test:
   ```bash
   python -m unittest tests.test_h8mail.TestH8mail.test_000_simple
   ```

### Adding New Tests

When adding new features, you should also add corresponding tests:

1. Add a new test method to the `TestH8mail` class in `tests/test_h8mail.py`
2. Follow the naming convention `test_XXX_description()`
3. Use the `print_test_banner()` function to make test output readable
4. Create test data using the existing helper functions or add new ones as needed

Sources: [tests/test_h8mail.py:23-28](), [tests/test_h8mail.py:31-62]()

## Building and Packaging

This section covers how to build and package h8mail for distribution.

### Version Management

The version number is stored in `h8mail/utils/version.py`. Update this file when preparing a new release.

```python
__version__ = "2.5.6"  # Current version
```

Sources: [h8mail/utils/version.py:1-2]()

### Build Process

```mermaid
flowchart LR
    Update["Update Version"] --> Clean["Clean Build Artifacts"]
    Clean --> Test["Run Tests"]
    Test --> Build["Build Packages"]
    Build --> Release["Upload to PyPI"]
    
    subgraph "Build Steps"
        Build --> Source["Source Distribution"]
        Build --> Wheel["Wheel Distribution"]
    end
```

### Building Packages

You can build distribution packages using Make:

```bash
make dist
```

This command:
1. Cleans old build artifacts
2. Builds a source distribution (sdist)
3. Builds a wheel distribution (bdist_wheel)

The resulting packages will be in the `dist/` directory.

Sources: [Makefile:69-72]()

### Releasing a New Version

To release a new version:

1. Update the version in `h8mail/utils/version.py`
2. Run tests to ensure everything works
3. Build distribution packages
4. Release to PyPI using:
   ```bash
   make release
   ```

This will upload the distribution packages to PyPI using twine.

Sources: [Makefile:66-67]()

## Development Commands

The Makefile provides several useful commands for development:

| Command | Description |
|---------|-------------|
| `make clean` | Remove all build, test, coverage, and Python artifacts |
| `make lint` | Format code with Black |
| `make test` | Run tests |
| `make coverage` | Check code coverage and generate a report |
| `make dist` | Build source and wheel packages |
| `make install` | Install the package to the active Python's site-packages |

Use `make help` to see all available commands.

Sources: [Makefile:29-75]()

## Continuous Integration

h8mail uses Travis CI for continuous integration. The CI process:

1. Sets up a Python 3.6 environment
2. Installs h8mail in development mode
3. Runs the tests

```mermaid
flowchart TD
    Push["Push to GitHub"] --> Travis["Travis CI"]
    Travis --> Setup["Setup Python 3.6"]
    Setup --> Install["pip install -e ."]
    Install --> Test["python setup.py test"]
    Test --> |"Success"| Success["Build Passed"]
    Test --> |"Failure"| Failure["Build Failed"]
```

Sources: [.travis.yml:1-15]()

## Submitting Issues and Pull Requests

When submitting issues, please use the provided issue template and ensure that:

1. You have checked the wiki for answers to your question
2. You include your h8mail version, Python version, and OS
3. You provide a clear description of the issue
4. You include the commands you ran and the output/error messages

For pull requests:

1. Make sure all tests pass
2. Format your code with Black
3. Update documentation if necessary
4. Follow the existing code style

Sources: [.github/ISSUE_TEMPLATE.md:1-24]()

## Next Steps

For more specific information about the testing framework, see [Testing](#6.1), and for further details on building and packaging, see [Building and Packaging](#6.2).

---

