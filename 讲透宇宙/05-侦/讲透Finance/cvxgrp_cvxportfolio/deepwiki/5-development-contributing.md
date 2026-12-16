<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · page 5 Development & Contributing · fetched 2026-11-12 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [cvxportfolio/__init__.py](cvxportfolio/__init__.py)
- [docs/conf.py](docs/conf.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to the cvxportfolio project. It covers setting up a development environment, code quality standards, testing framework, CI/CD pipeline, and contribution workflow. For information about planned features and improvements, see [Roadmap & Future Development](#5.3).

## Setting Up a Development Environment

To set up a local development environment for cvxportfolio, follow these steps:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/cvxgrp/cvxportfolio.git
   cd cvxportfolio
   ```

2. **Set up a development environment** using the provided Makefile:
   ```bash
   make env
   ```

   This creates a virtual environment (`env` directory) with all the necessary dependencies installed in development mode.

3. **Activate the environment**:
   - On Unix/macOS: `source env/bin/activate`
   - On Windows: `env\Scripts\activate`

4. **Run tests** to verify your setup:
   ```bash
   make test
   ```

The Makefile provides several useful targets for development:

| Target | Description |
|--------|-------------|
| `env` | Create a development environment |
| `clean` | Clean build artifacts and environment |
| `update` | Update development environment |
| `test` | Run tests with coverage report |
| `lint` | Run linter (pylint) |
| `docs` | Build documentation |
| `opendocs` | Open built documentation |
| `coverage` | Generate and open coverage report |
| `fix` | Auto-fix code style issues |
| `release` | Tag a new release |
| `publish` | Publish to PyPI |

Sources: [Makefile:1-92](), [README.rst:204-246](), [pyproject.toml:38-43]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to cvxportfolio:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        FORK["Fork Repository"] --> CLONE["Clone Repository"]
        CLONE --> ENV["Set Up Environment <br> make env"]
        ENV --> CHANGE["Make Changes"]
        CHANGE --> TEST["Run Tests <br> make test"]
        TEST -->|"Tests Pass"| LINT["Run Linter <br> make lint"]
        TEST -->|"Tests Fail"| CHANGE
        LINT -->|"Linting OK"| PR["Submit Pull Request"]
        LINT -->|"Linting Errors"| FIX["Fix Code <br> make fix"]
        FIX --> TEST
        PR --> REVIEW["Code Review"]
        REVIEW -->|"Approved"| MERGE["Merge to Master"]
        REVIEW -->|"Changes Requested"| CHANGE
    end
```

Sources: [README.rst:195-202](), [Makefile:30-84]()

## Code Style and Quality

Cvxportfolio follows strict code quality standards enforced through automated tools:

1. **Code Style**: The project follows [PEP 8](https://peps.python.org/pep-0008/) guidelines
2. **Linting**: Uses [pylint](https://pylint.readthedocs.io/) with a minimum score requirement (9.75/10)
3. **Documentation**: Follows Sphinx style for docstrings
4. **Auto-formatting**: Several tools are configured to help maintain code style:
   - `autopep8` for PEP 8 compliance
   - `isort` for proper import ordering
   - `docformatter` for documentation formatting

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        CODE["Code Changes"] --> PYLINT["pylint <br> Code Quality Check"]
        CODE --> AUTOPEP["autopep8 <br> PEP8 Formatting"]
        CODE --> ISORT["isort <br> Import Ordering"]
        CODE --> DOCFMT["docformatter <br> Docstring Formatting"]
        PYLINT --> SCORE["Score >= 9.75"]
        AUTOPEP --> FIXED["Fixed Code"]
        ISORT --> FIXED
        DOCFMT --> FIXED
    end
```

Run code quality checks using:
```bash
make lint
```

Fix style issues automatically with:
```bash
make fix
```

Sources: [pyproject.toml:64-118](), [README.rst:261-275](), [Makefile:50-51](), [Makefile:63-68]()

## Testing Framework

The cvxportfolio package includes a comprehensive test suite to ensure functionality works correctly across different environments.

### Running Tests

The test suite can be run with:
```bash
make test
```

Or directly with:
```bash
python -m cvxportfolio.tests
```

For environments without internet access, use:
```bash
python -m cvxportfolio.tests --ignore-download-errors
```

### Test Coverage

The project maintains high test coverage (>99%) which is verified in the CI pipeline. Coverage reports can be generated with:
```bash
make coverage
```

```mermaid
flowchart TD
    subgraph "Testing System"
        RUN["Run Tests"] --> COV["Generate Coverage Report"]
        COV --> DIFF["Check Coverage Diff <br> Against Master"]
        DIFF --> CHECK["Ensure >= 99% Coverage"]
    end
```

Sources: [pyproject.toml:93-102](), [README.rst:80-103](), [.github/workflows/test.yml:72-107]()

## CI/CD Pipeline

Cvxportfolio uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline runs on every push to the master branch and on pull requests.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        TRIGGER["Push/PR to Master"] --> JOBS["GitHub Actions Jobs"]
        
        JOBS --> PYLINT["pylint <br> Code Quality Check"]
        JOBS --> TESTPKG["Test Packaging <br> Build & Test Installation"]
        JOBS --> COVER["Coverage <br> Test Coverage Report"]
        JOBS --> MATRIX["Matrix Tests <br> Multiple Python Versions & OS"]
        
        PYLINT --> PKG["Package Job"]
        TESTPKG --> PKG
        COVER --> PKG 
        MATRIX --> PKG
        
        PKG -->|"Tagged Release"| PYPI["Publish to PyPI"]
        PKG -->|"Not Tagged"| END["End"]
    end
```

The pipeline includes:

1. **Code Quality**: Runs pylint to ensure code meets quality standards
2. **Test Packaging**: Verifies the package can be built and installed correctly
3. **Test Coverage**: Ensures code coverage remains high
4. **Matrix Testing**: Tests across multiple operating systems and Python versions (3.8-3.13)
5. **Automatic Publishing**: When a version tag is pushed, the package is automatically published to PyPI

The matrix test configuration ensures compatibility across:

| Python Versions | Operating Systems |
|-----------------|-------------------|
| 3.8, 3.9, 3.10, 3.11, 3.12, 3.13 | Ubuntu, Windows, macOS (amd64, aarch64) |

Sources: [.github/workflows/test.yml:1-213](), [README.rst:91-94]()

## Documentation

Cvxportfolio uses Sphinx for documentation, hosted on Read the Docs.

### Building Documentation

To build the documentation locally:
```bash
make docs
```

To view the built documentation:
```bash
make opendocs
```

### Documentation Structure

The documentation is configured in `docs/conf.py` and uses the PyData Sphinx theme with GitHub integration for editing.

```mermaid
flowchart TD
    subgraph "Documentation System"
        RST["ReStructuredText Files"] --> SPHINX["Sphinx Build"]
        SPHINX --> HTML["HTML Output"]
        SPHINX --> RTD["ReadTheDocs <br> www.cvxportfolio.com"]
        
        CODE["Code Docstrings"] --> API["API Documentation"]
        API --> SPHINX
    end
```

Sources: [docs/conf.py:1-221](), [.readthedocs.yaml:1-37]()

## Release Process

Cvxportfolio follows semantic versioning (MAJOR.MINOR.PATCH) and uses git tags for releases.

### Creating a Release

1. Ensure all tests pass and documentation is up-to-date
2. Run the release process:
   ```bash
   make release
   ```
3. Enter the version tag when prompted (e.g., v1.2.0)
4. The CI pipeline will build and publish the package to PyPI automatically

```mermaid
flowchart LR
    subgraph "Release Process"
        PREP["Prepare Release"] --> TESTS["Run Tests <br> make test"]
        TESTS --> LINT["Run Linter <br> make lint"]
        LINT --> REL["make release"]
        REL --> TAG["Enter Version Tag <br> vX.Y.Z"]
        TAG --> PUSH["Git Tag Pushed"]
        PUSH --> CI["CI Pipeline Triggered"]
        CI --> PYPI["Published to PyPI"]
    end
```

Sources: [Makefile:70-78](), [README.rst:278-293](), [.github/workflows/test.yml:172-214]()

## Contributing Guidelines

Contributions to cvxportfolio are welcome and don't require a CLA (Contributor License Agreement).

### Types of Contributions

Good contributions include:
- Bug fixes
- Documentation improvements
- New constraints or cost objects
- Examples
- Performance optimizations

### Pull Request Process

1. Fork the repository
2. Create a branch for your changes
3. Make your changes
4. Ensure tests pass (`make test`)
5. Ensure code quality (`make lint`)
6. Submit a pull request to the master branch

### Git Hooks (Optional)

To match the CI/CD pipeline locally, you can set up git hooks:

```bash
echo "make lint" > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "make test" > .git/hooks/pre-push
chmod +x .git/hooks/pre-push
```

Sources: [README.rst:195-259]()

## License

Cvxportfolio is licensed under the GNU General Public License v3.0 (GPLv3), which is a free software license. This means:

- You can use, modify, and distribute the software
- If you distribute modified versions, they must also be under GPLv3
- You must include the original copyright notice
- There is no warranty for the software

Sources: [LICENSE:1-676](), [cvxportfolio/__init__.py:1-34](), [README.rst:341-347]()

---

