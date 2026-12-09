<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 10 Development · fetched 2026-12-09 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/rebase.yml](.github/workflows/rebase.yml)
- [.github/workflows/test_asteroid_package.yml](.github/workflows/test_asteroid_package.yml)
- [.github/workflows/test_docs.yml](.github/workflows/test_docs.yml)
- [.github/workflows/test_formatting.yml](.github/workflows/test_formatting.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [asteroid/models/README.md](asteroid/models/README.md)
- [asteroid/scripts/__init__.py](asteroid/scripts/__init__.py)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This page provides a comprehensive overview of the development tools, processes, and resources for the Asteroid project. It covers the testing framework, continuous integration and deployment (CI/CD) pipelines, documentation system, and coding standards. For information about using Asteroid for audio source separation, see [Getting Started](#1.2).

## Development Environment Setup

Before contributing to Asteroid, you'll need to set up your development environment. This involves installing the necessary dependencies and configuring your local repository.

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure Environment"]
    
    subgraph "Install Dependencies"
        B1["pip install -r requirements/dev.txt"]
        B2["Install libsndfile"]
    end
    
    C --> D["Ready for Development"]
```

### Dependencies

Asteroid has different sets of requirements for various development aspects:

| Purpose | Requirement File | Description |
|---------|------------------|-------------|
| Development | `requirements/dev.txt` | Tools for development, testing and linting |
| Documentation | `requirements/docs.txt` | Dependencies for building docs |
| Core Requirements | `requirements.txt` | Minimal dependencies for using Asteroid |

Additionally, you'll need to install `libsndfile` for audio file handling:
- **Ubuntu/Debian**: `sudo apt install libsndfile1-dev libsndfile1`
- **macOS**: `brew install libsndfile`

Sources: [.github/workflows/test_asteroid_package.yml:25-28](), [.github/workflows/test_docs.yml:31-36]()

## Testing Framework

Asteroid uses pytest for unit testing. The testing infrastructure is designed to ensure code quality and prevent regressions.

```mermaid
flowchart TD
    A["Test Suite"] --> B["Unit Tests"]
    A --> C["Model Tests"]
    A --> D["CLI Tests"]
    
    B --> B1["Core Components Tests"]
    B --> B2["Audio Processing Tests"]
    B --> B3["Model Architecture Tests"]
    
    C --> C1["Model Publishing Tests"]
    
    D --> D1["Command Line Interface Tests"]
    
    E["Coverage Reporting"] --> F["codecov.io"]
```

### Running Tests

To run the complete test suite locally:

```bash
# Run unit tests
pytest tests --ignore tests/models/publish_test.py

# Run CLI tests
./tests/cli_test.sh

# Run model publishing tests (requires API tokens)
pytest tests/models/publish_test.py
```

### Test Coverage

Asteroid monitors test coverage using the `coverage` tool, which generates reports showing how much of the codebase is covered by tests. Coverage reports are uploaded to Codecov after CI runs.

Sources: [.github/workflows/test_asteroid_package.yml:48-70]()

## Continuous Integration and Deployment

Asteroid uses GitHub Actions for CI/CD. The workflows ensure that code quality is maintained throughout the development process.

```mermaid
flowchart TD
    A["GitHub Actions"] --> B["CI Workflow"]
    A --> C["Documentation Workflow"]
    A --> D["Linting Workflow"]
    A --> E["Automation Workflows"]
    
    B --> B1["Run Tests"]
    B --> B2["Coverage Reporting"]
    
    C --> C1["Build Documentation"]
    C --> C2["Deploy to GitHub Pages"]
    
    D --> D1["Black Code Formatting Check"]
    D --> D2["Flake8 Linting"]
    
    E --> E1["Automated Rebase"]
    E --> E2["Automated Linting"]
    
    B1 --> F["Python Matrix Tests"]
    F --> F1["Python 3.8"]
    F --> F2["PyTorch 1.8.0"]
    F --> F3["PyTorch Nightly"]
```

### CI Workflow

The main CI workflow runs on push events and pull requests, testing the codebase with different Python and PyTorch versions.

Key components:
- Unit tests execution
- Model publishing tests
- CLI tests
- Coverage reporting

### Documentation Workflow

Documentation is built and deployed using a dedicated workflow that runs on pushes to the master branch.

### Linting and Formatting

Code quality is enforced through automated linting and formatting checks:
- Black is used for code formatting
- Flake8 is used for linting

### Automation Workflows

Asteroid includes automation workflows triggered by comments on pull requests:
- `/lint` - Automatically formats code with Black
- `/rebase` - Automatically rebases a pull request

Sources: [.github/workflows/test_asteroid_package.yml:1-77](), [.github/workflows/test_docs.yml:1-80](), [.github/workflows/lint.yml:1-30](), [.github/workflows/test_formatting.yml:1-26](), [.github/workflows/rebase.yml:1-21]()

## Code Style and Standards

Asteroid follows specific coding standards to maintain consistency throughout the codebase.

```mermaid
flowchart LR
    A["Code Standards"] --> B["Black Formatting"]
    A --> C["Flake8 Linting"]
    A --> D["Code Organization"]
    
    B --> B1["pyproject.toml Configuration"]
    C --> C1[".flake8 Configuration"]
    
    D --> D1["Modular Architecture"]
    D --> D2["Logical File Structure"]
```

### Code Formatting

Black is the formatter of choice with specific configuration in `pyproject.toml`:
- Line length: 119 characters
- Target directories: `asteroid`, `tests`, `egs`

### Linting Rules

Flake8 is used with custom configuration:
- Critical rules (`F6`, `F7`, `F82`, `F52`) cause CI failure
- Other rules are warnings only

Sources: [.github/workflows/test_formatting.yml:16-25](), [.github/workflows/lint.yml:21-23]()

## Documentation System

Asteroid uses Sphinx for documentation generation with a custom theme. The documentation includes API references, guides, and examples.

```mermaid
flowchart TD
    A["Documentation System"] --> B["Sphinx"]
    A --> C["Source Files"]
    A --> D["Build Process"]
    A --> E["Deployment"]
    
    B --> B1["asteroid_sphinx_theme"]
    B --> B2["Extensions"]
    
    C --> C1["RST Files"]
    C --> C2["Markdown Files"]
    C --> C3["Jupyter Notebooks"]
    C --> C4["API Documentation"]
    
    D --> D1["make html"]
    
    E --> E1["GitHub Pages"]
    
    C4 --> F["sphinx-apidoc"]
```

### Documentation Structure

Documentation is organized in the `docs/` directory:
- `source/` - Documentation source files
- `build/` - Generated documentation
- `Makefile` - Build commands
- `source/conf.py` - Sphinx configuration

### Building Documentation

To build documentation locally:

```bash
cd docs
make html
```

The built documentation will be available in `docs/build/html/`.

### API Documentation

API documentation is generated automatically from docstrings in the source code using `sphinx-apidoc`. The configuration in `conf.py` sets up auto-generation of API docs.

### Documentation Extensions

Asteroid's documentation system uses several Sphinx extensions:
- `sphinx.ext.autodoc` - API documentation generation
- `sphinx.ext.napoleon` - Google-style docstring support
- `sphinx.ext.linkcode` - Links to source code on GitHub
- `m2r2` - Markdown support
- `nbsphinx` - Jupyter Notebook support

Sources: [docs/source/conf.py:1-419](), [docs/Makefile:1-24](), [docs/make.bat:1-35](), [.github/workflows/test_docs.yml:47-52]()

## Contributing to Asteroid

The Asteroid project welcomes contributions following the defined development workflow.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge"]
    
    C --> C1["Implement Feature/Fix"]
    C --> C2["Update Documentation"]
    C --> C3["Add Tests"]
    
    D --> D1["pytest"]
    D --> D2["Black Formatting"]
    D --> D3["Flake8 Linting"]
```

### Contribution Process

1. Fork the repository
2. Create a new branch for your feature/fix
3. Implement changes with appropriate tests and documentation
4. Ensure all tests pass and code is properly formatted
5. Submit a pull request
6. Address any review comments

### Model Publishing

If you're contributing a new model, follow the guidelines in [Model Sharing](#8) for publishing models to Zenodo and Hugging Face.

Sources: [asteroid/models/README.md:1-7]()

## License

Asteroid is licensed under the MIT License, which allows for free use, modification, and distribution of the code.

Sources: [LICENSE:1-22]()

---

