<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/flake8.ini](.github/flake8.ini)
- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [.github/pyinstaller/pyinstaller.spec](.github/pyinstaller/pyinstaller.spec)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [capa/features/extractors/ida/idalib.py](capa/features/extractors/ida/idalib.py)
- [capa/loader.py](capa/loader.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/detect_duplicate_features.py](scripts/detect_duplicate_features.py)
- [scripts/linter-data.json](scripts/linter-data.json)
- [scripts/setup-linter-dependencies.py](scripts/setup-linter-dependencies.py)
- [scripts/show-unused-features.py](scripts/show-unused-features.py)

</details>



This page describes the development process, tools, and infrastructure for contributing to the capa project. It covers the development environment setup, testing framework, continuous integration/deployment pipeline, and release process.

For information about creating custom rules, see [Writing Custom Rules](#2.3).

## Development Environment Setup

To begin contributing to capa, you'll need to set up your development environment:

1. Clone the repository:
   ```
   git clone https://github.com/mandiant/capa.git
   cd capa
   ```

2. Install development dependencies:
   ```
   pip install -r requirements.txt
   pip install -e ".[dev,build,scripts]"
   ```

3. Install pre-commit hooks:
   ```
   pre-commit install --hook-type pre-commit
   pre-commit install --hook-type pre-push
   ```

The pre-commit hooks automatically run code quality checks before commits and pushes, ensuring consistent code style and catching common issues early.

Sources: [pyproject.toml:118-152](), [.pre-commit-config.yaml:1-18]()

## Code Quality Tools

Capa employs several code quality tools to maintain high standards for its codebase:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| ruff | Fast Python linter | `.github/ruff.toml` |
| black | Code formatter | Line length: 120 |
| isort | Import sorter | Works with black profile |
| flake8 | Comprehensive linter | `.github/flake8.ini` |
| mypy | Type checking | `.github/mypy/mypy.ini` |
| deptry | Dependency checking | Configured in pyproject.toml |

These tools can be run manually using pre-commit:

```
# Run all tools
pre-commit run --all-files

# Run a specific tool
pre-commit run --all-files ruff
```

The configuration for these tools is defined in the project's `.pre-commit-config.yaml` file.

Sources: [.pre-commit-config.yaml:23-144](), [.github/flake8.ini:1-44](), [.github/mypy/mypy.ini:1-86](), [pyproject.toml:118-242]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to capa:

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        A["Fork Repository"] --> B["Clone Fork"]
        B --> C["Create Feature Branch"]
        C --> D["Make Changes"]
        D --> E["Run Pre-commit Hooks"]
        E --> F{Hooks Pass?}
        F -- No --> D
        F -- Yes --> G["Run Tests"]
        G --> H{Tests Pass?}
        H -- No --> D
        H -- Yes --> I["Commit and Push"]
        I --> J["Create Pull Request"]
        J --> K["Review Process"]
        K --> L{Approved?}
        L -- No --> D
        L -- Yes --> M["Merge to master"]
    end
```

### Typical Development Tasks

1. **Code changes** - Modify Python modules in the `capa/` directory
2. **Add tests** - Create or update tests in the `tests/` directory
3. **Update documentation** - Modify documentation files in `doc/` or comments
4. **Update CHANGELOG.md** - Add entries for new features or bug fixes

Sources: [.github/workflows/changelog.yml:1-48]()

## Testing Framework

Capa has a comprehensive testing framework using pytest. Tests are located in the `tests/` directory and are structured to validate different aspects of the codebase.

### Test Categories

1. **Unit tests** - Test individual components
2. **Integration tests** - Test interactions between components
3. **Feature extraction tests** - Test the extraction of features from binaries
4. **Platform-specific tests** - Test functionality on different platforms
5. **Backend-specific tests** - Test specific backends (IDA, Binary Ninja, Ghidra)

### Running Tests

```
# Run all tests
pytest -v tests/

# Run a specific test file
pytest -v tests/test_file.py

# Run fast tests (excludes slow backend-specific tests)
pre-commit run pytest-fast --all-files --hook-stage manual
```

Sources: [.github/workflows/tests.yml:118-124](), [.pre-commit-config.yaml:129-144]()

## Continuous Integration and Deployment

Capa uses GitHub Actions for CI/CD, ensuring code quality and automating the build and release process.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"] --> CS["Code Style Checks"]
        PR --> RL["Rule Linter"]
        
        CS --> Tests
        RL --> Tests
        
        Tests --> BuildCheck["Build Check"]
        
        subgraph "Tests"
            BasicTests["Basic Tests\nPython 3.10-3.12\nLinux/Windows/macOS"]
            BinjaTests["Binary Ninja Tests"]
            GhidraTests["Ghidra Tests"]
            
            BasicTests --> BinjaTests
            BasicTests --> GhidraTests
        end
        
        subgraph "Release Flow"
            TagRelease["Tag Release"] --> BuildBinaries
            TagRelease --> PublishPyPI
            BuildBinaries --> UploadBinaries["Upload Binaries to GitHub"]
        end
    end
```

### CI Workflow

The CI workflow runs on every pull request and push to the master branch, performing the following steps:

1. **Code Style** - Runs ruff, black, isort, flake8, and mypy
2. **Rule Linting** - Validates rule format and content
3. **Tests** - Runs tests across multiple platforms and Python versions
4. **Backend Tests** - Tests integration with Binary Ninja and Ghidra
5. **Build Check** - Ensures capa can be built as a standalone executable

Sources: [.github/workflows/tests.yml:27-220]()

## Build System

Capa uses PyInstaller to create standalone executables for Windows, Linux, and macOS.

```mermaid
flowchart TD
    subgraph "Build Process"
        Source["Source Code"] --> Deps["Install Dependencies"]
        Deps --> GenCache["Generate Rule Cache"]
        GenCache --> PyInstaller["Run PyInstaller"]
        PyInstaller --> Test["Test Executable"]
        Test --> Package["Package Executable"]
        Package --> Upload["Upload to GitHub Release"]
    end
```

The build process is defined in `.github/pyinstaller/pyinstaller.spec` and automated via GitHub Actions in `.github/workflows/build.yml`.

Key features of the build:

1. **Rule caching** - Pre-generates a rule cache for faster startup
2. **Dependency bundling** - Includes all required dependencies
3. **Signature bundling** - Includes FLIRT signatures
4. **Cross-platform** - Builds for Windows, Linux, and macOS

Sources: [.github/workflows/build.yml:1-139](), [.github/pyinstaller/pyinstaller.spec:1-108]()

## Development Scripts

Capa includes several development scripts to assist with common tasks:

### Rule Development Scripts

- **detect_duplicate_features.py** - Identifies overlapping features in rules
- **show-unused-features.py** - Shows features extracted from binaries but not used in rules

```mermaid
flowchart LR
    subgraph "Rule Development Tools"
        Binary["Sample Binary"] --> Extractor["Feature Extractor"]
        Rules["Rule Set"] --> RuleParser["Rule Parser"]
        
        Extractor --> FeatList["Extracted Features"]
        RuleParser --> RuleFeat["Rule Features"]
        
        FeatList --> Comparison["Feature Comparison"]
        RuleFeat --> Comparison
        
        Comparison --> Unused["Unused Features"]
        Comparison --> Duplicates["Duplicate Features"]
    end
```

### Linter Setup Scripts

- **setup-linter-dependencies.py** - Sets up the rule linter dependencies by downloading data from the MITRE ATT&CK and MBC frameworks

Sources: [scripts/setup-linter-dependencies.py:1-203](), [scripts/detect_duplicate_features.py:1-101](), [scripts/show-unused-features.py:1-207]()

## Release Process

The release process for capa involves several automated steps:

1. **Version Bump** - Update version in `capa/version/__init__.py`
2. **CHANGELOG Update** - Document changes in `CHANGELOG.md`
3. **Create GitHub Release** - Tag and create a release on GitHub
4. **Automated Actions**:
   - Build binaries for Windows, Linux, and macOS
   - Publish package to PyPI
   - Tag the capa-rules repository with the same version

```mermaid
flowchart TD
    subgraph "Release Process"
        A["Update Version"] --> B["Update CHANGELOG"]
        B --> C["Create GitHub Release"]
        C --> D["GitHub Actions Triggered"]
        
        D --> E["Build Binaries"]
        D --> F["Publish to PyPI"]
        D --> G["Tag capa-rules Repo"]
        
        E --> H["Upload Binaries to Release"]
        F --> I["Package Available on PyPI"]
    end
```

### Package Publishing

Capa uses trusted publishing for PyPI deployment, ensuring secure releases.

Sources: [.github/workflows/publish.yml:1-43](), [.github/workflows/tag.yml:1-33]()

## Project Structure and Architecture

The capa project is organized into several key components:

```mermaid
classDiagram
    class Main {
        +main()
        +handle_common_args()
        +get_extractor_from_cli()
        +get_rules_from_cli()
    }
    
    class Loader {
        +get_extractor()
        +get_workspace()
        +collect_metadata()
    }
    
    class Features {
        <<namespace>>
    }
    
    class Extractors {
        <<namespace>>
    }
    
    class Rules {
        +RuleSet
        +Rule
        +get_rules()
    }
    
    class Engine {
        +match()
        +MatchResults
    }
    
    class Render {
        +ResultDocument
        +render_default()
        +render_json()
    }
    
    Main --> Loader : uses
    Loader --> Extractors : creates
    Loader --> Rules : loads
    Main --> Engine : runs matching
    Main --> Render : displays results
    Extractors --> Features : extracts
    Engine --> Rules : applies
    Engine --> Features : against
```

The primary development entrypoints are:

1. **Feature extractors** - Add support for new file formats or analysis backends
2. **Rules** - Define patterns to detect capabilities
3. **Renderers** - Format and present results
4. **CLI enhancements** - Improve the command-line interface

Sources: [capa/loader.py:1-677](), [pyproject.toml:20-108]()

## Development Standards

When contributing to capa, follow these standards:

1. **Code Style** - Follow PEP 8 with modifications defined in the linter configurations
2. **Documentation** - Document functions and classes with docstrings
3. **Testing** - Add tests for new functionality
4. **Backwards Compatibility** - Maintain compatibility or document breaking changes
5. **CHANGELOG** - Update the changelog with significant changes

The CI pipeline enforces many of these standards automatically.

Sources: [.github/workflows/changelog.yml:1-48](), [.pre-commit-config.yaml:1-144]()

## IDE Integration Development

For developing IDE integrations (IDA Pro, Binary Ninja, Ghidra), special considerations apply:

```mermaid
flowchart TD
    subgraph "IDE Integration Development"
        CapaCore["capa Core Library"] --> Extract["Feature Extraction"]
        Extract --> Match["Rule Matching"]
        Match --> Results["Result Document"]
        
        subgraph "IDE-Specific Components"
            Results --> Render["GUI Rendering"]
            Extract --> IDEExtract["IDE-Specific Extraction"]
            Render --> Annotations["Code Annotations"]
            Annotations --> Navigation["Result Navigation"]
            Navigation --> Analysis["Interactive Analysis"]
        end
    end
```

When developing IDE integrations:

1. **Import Handling** - Handle IDE-specific imports carefully (see `.github/mypy/mypy.ini`)
2. **Testing** - Create tests that can run without the IDE (when possible)
3. **Plugin Distribution** - Consider distribution mechanisms for the IDE plugin

Sources: [.github/mypy/mypy.ini:32-86](), [capa/features/extractors/ida/idalib.py:1-125]()

---

