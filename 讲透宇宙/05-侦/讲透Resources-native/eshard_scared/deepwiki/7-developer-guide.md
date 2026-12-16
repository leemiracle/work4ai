<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 7 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/CONTRIBUTING.md](docs/source/CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers who want to contribute to the `scared` framework. It covers development setup, contribution workflow, code standards, and the CI/CD pipeline. For information about the architecture and components of the framework, see [Architecture](#3), and for details about specific components, refer to the corresponding pages in [Core Components](#4).

## Development Environment Setup

### Requirements

To contribute to `scared`, you need:

- Python 3.6 or higher
- setuptools 0.40 or greater
- Git for version control

### Installation for Development

To set up your development environment:

1. Clone the repository
2. Install in development mode:

```bash
pip install -e .
```

This allows you to modify the code and see changes immediately without reinstalling.

Sources: [CONTRIBUTING.md:125-129]()

## Contributing Process

The contribution workflow follows a standard GitHub/GitLab flow:

```mermaid
flowchart TD
    A["Create Issue"] --> B["Fork Repository"]
    B --> C["Create Branch"]
    C --> D["Implement Changes"]
    D --> E["Run Tests"]
    E --> F["Update Documentation"]
    F --> G["Submit Merge Request"]
    G --> H["Code Review"]
    H --> I["Apply Feedback"]
    I --> J["Merge"]

    style A stroke-width:2px
    style J stroke-width:2px
```

### Key Steps in the Contribution Process

1. **Issue Creation**: All development should relate to an existing issue
2. **Branch Creation**: Create a branch that references the issue number
3. **Implementation**: Make changes with frequent small commits
4. **Testing**: Ensure all tests pass, including new tests for your changes
5. **Documentation**: Update docstrings and documentation as needed
6. **Merge Request**: Submit a merge request to the main repository's master branch

Sources: [CONTRIBUTING.md:67-77](), [CONTRIBUTING.md:105-111]()

### Merge Request Checklist

For a merge request to be accepted:

- [ ] Related issue is documented and qualified
- [ ] Development is finished (pipeline passing) with tests
- [ ] Docstrings are updated if needed
- [ ] Documentation is updated if relevant
- [ ] Commit message follows conventional commit format
- [ ] Approval by a maintainer is obtained

Sources: [CONTRIBUTING.md:78-87]()

## Code Standards

### Style Guidelines

The project follows the Python standards defined by PEP8 with some exceptions:

- Maximum line length is 160 characters
- Code should be linted with `flake8`, `pep8-naming`, and `flake8-docstrings`
- The linter configuration is in the `.flake8` file

Sources: [CONTRIBUTING.md:155-158]()

### Docstrings

All public APIs must be documented following PEP257 and Google style conventions:

```python
def example_function(param1, param2):
    """Short description of the function.
    
    Longer description explaining details.
    
    Args:
        param1 (type): Description of param1.
        param2 (type): Description of param2.
        
    Returns:
        type: Description of return value.
        
    Raises:
        ExceptionType: When and why exception is raised.
    """
```

Documentation is generated using Sphinx, which supports Google-style docstrings.

Sources: [CONTRIBUTING.md:161-171]()

## Testing Framework

The project uses pytest for testing. To run the test suite:

```bash
pytest
```

### Testing Guidelines

- Tests should reflect the organization of the source code
- New features require corresponding tests
- Tests should be comprehensive and cover edge cases
- Use numpy compressed array files (.npz) for test data when appropriate

```mermaid
flowchart LR
    A["Write Tests"] --> B["Implement Feature"]
    B --> C["Run Tests"]
    C --> D{Tests Pass?}
    D -->|Yes| E["Submit Code"]
    D -->|No| B
    
    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: [CONTRIBUTING.md:132-152]()

## CI/CD Pipeline

The `scared` framework uses a GitLab CI/CD pipeline for continuous integration and deployment.

### Pipeline Stages

```mermaid
flowchart LR
    A["Lint"] --> B["Test"]
    B --> C["Build"]
    C --> D["Deploy"]
    
    subgraph "Test Stage"
    B1["Python 3.6"]
    B2["Python 3.7"]
    B3["Python 3.8"]
    B4["Python 3.9"]
    end
    
    subgraph "Build Stage"
    C1["PyPI Source"]
    C2["PyPI Wheel"]
    C3["Conda Package"]
    C4["Documentation"]
    end
    
    subgraph "Deploy Stage"
    D1["PyPI Upload"]
    D2["Conda Upload"]
    D3["Pages Deployment"]
    end
    
    B --> B1 & B2 & B3 & B4
    C --> C1 & C2 & C3 & C4
    D --> D1 & D2 & D3
    
    style A stroke-width:2px
    style D stroke-width:2px
```

### CI/CD Components

| Stage | Purpose | Scripts | Trigger |
|-------|---------|---------|---------|
| Lint | Code quality checks | flake8, pep8-naming, flake8-docstrings | Every commit |
| Test | Run tests on multiple Python versions | pytest | Every commit |
| Build | Create distribution packages | sdist, bdist_wheel, conda build | Tags only |
| Deploy | Publish to PyPI and Conda | twine upload, anaconda upload | Manual on tags |

Sources: [.gitlab-ci.yml:3-7](), [.gitlab-ci.yml:9-16](), [.gitlab-ci.yml:18-52](), [.gitlab-ci.yml:54-124]()

## Documentation

Documentation for `scared` is built using Sphinx with support for Markdown through myst-parser.

### Building Documentation

To build the documentation locally:

1. Install required dependencies:
   ```bash
   conda install -c conda-forge myst-parser
   ```

2. Navigate to the docs directory and run the build script:
   ```bash
   cd docs
   ./build_doc.sh
   ```

The documentation will be generated in the `public` directory.

Sources: [.gitlab-ci.yml:125-138]()

### Documentation Structure

The documentation is organized in the `docs/` directory:
- Source files in `docs/source/`
- Markdown files for general guides
- API documentation generated from docstrings

## Building and Distribution

### Building for PyPI

To build the package for PyPI:

1. Install build requirements:
   ```bash
   pip install -U pip setuptools wheel
   ```

2. Build the package:
   ```bash
   python setup.py bdist_wheel
   ```

3. The built packages will be in the `dist/` directory

Sources: [CONTRIBUTING.md:173-179](), [pyproject.toml:1-7]()

### Building for Conda

To build the package for Conda:

1. Create a build environment:
   ```bash
   conda create -n buildenv python=3.6 conda-build conda-verify
   ```

2. Configure and build:
   ```bash
   conda config --add channels eshard
   conda build --output_folder out .recipe
   ```

3. The built packages will be in the `out/` directory

Sources: [CONTRIBUTING.md:181-188]()

## Code Organization

The `scared` framework is organized into several key modules:

```mermaid
graph TD
    A["scared"] --> B["container"]
    A --> C["distinguishers"]
    A --> D["selection_functions"]
    A --> E["preprocesses"]
    A --> F["analysis"]
    A --> G["crypta"]
    A --> H["signal_processing"]
    
    C --> C1["dpa"]
    C --> C2["cpa"]
    C --> C3["partitioned"]
    C --> C4["mia"]
    C --> C5["template"]
    
    G --> G1["aes"]
    G --> G2["des"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Understanding this structure is essential for contributions as it helps locate the appropriate module for modifications.

Sources: [MANIFEST.in:1-2]()

## Getting Help

If you have questions or need help, you can reach out to the core contributors at scared@eshard.com.

For bug reports or feature requests, use the issue tracker on the repository, following the guidelines in the contribution guide.

Sources: [CONTRIBUTING.md:30-32](), [CONTRIBUTING.md:47-57]()

---

