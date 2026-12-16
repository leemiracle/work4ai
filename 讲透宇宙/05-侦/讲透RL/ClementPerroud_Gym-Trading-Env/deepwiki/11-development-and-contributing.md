<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 11 Development and Contributing · fetched 2026-11-13 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides guidance for developers who want to contribute to the Gym-Trading-Env project. It covers development environment setup, workflow, contribution guidelines, and the package build system. For detailed information about specific aspects, see:
- Project file structure and organization: [Project Structure](#11.1)
- Documentation system architecture and building docs: [Documentation System](#11.2)
- Package building and release process: [Build and Release](#11.3)

## Development Environment Setup

### Prerequisites

The project requires Python 3.7 or higher as specified in [pyproject.toml:14](). All development dependencies are managed through the project's dependency specification.

### Installing from Source

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/ClementPerroud/Gym-Trading-Env.git
cd Gym-Trading-Env

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with dependencies
pip install -e .
```

Installing in editable mode (`-e` flag) allows you to make changes to the source code and immediately test them without reinstalling the package.

**Sources:** [pyproject.toml:1-24]()

### Development Dependencies

The core runtime dependencies are specified in [pyproject.toml:20]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pandas` | >=1.5.3 | DataFrame operations for market data |
| `numpy` | >=1.21.1 | Numerical array operations |
| `gymnasium` | >=0.28.1 | RL environment base classes |
| `flask` | >=2.2.3 | Web server for rendering system |
| `pyecharts` | >=2.0.2 | Interactive chart generation |
| `ccxt` | ==3.0.59 | Exchange API integration |
| `nest_asyncio` | (latest) | Async support in Jupyter notebooks |

**Sources:** [pyproject.toml:20]()

## Development Workflow

### Development Workflow Diagram

```mermaid
flowchart TD
    FORK["Fork Repository<br/>github.com/ClementPerroud/Gym-Trading-Env"]
    CLONE["Clone Forked Repo<br/>git clone"]
    BRANCH["Create Feature Branch<br/>git checkout -b feature/xyz"]
    
    SETUP["Install Editable<br/>pip install -e ."]
    
    CODE["Modify Source Code<br/>src/gym_trading_env/"]
    TEST["Test Changes<br/>Manual testing"]
    
    DOCS["Update Documentation<br/>docs/*.rst"]
    VERSION["Update Version<br/>pyproject.toml"]
    
    COMMIT["Commit Changes<br/>git commit -m"]
    PUSH["Push to Fork<br/>git push origin"]
    
    PR["Create Pull Request<br/>GitHub UI"]
    REVIEW["Code Review<br/>Maintainer feedback"]
    
    MERGE["Merge to Main<br/>By maintainer"]
    RELEASE["Release to PyPI<br/>By maintainer"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> SETUP
    
    SETUP --> CODE
    CODE --> TEST
    TEST -->|Issues found| CODE
    TEST -->|Tests pass| DOCS
    
    DOCS --> VERSION
    VERSION --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> REVIEW
    REVIEW -->|Changes requested| CODE
    REVIEW -->|Approved| MERGE
    
    MERGE --> RELEASE
```

**Sources:** [pyproject.toml:1-24](), [.gitignore:1-12]()

### Making Changes

1. **Source Code Modifications**: The main source code is located in `src/gym_trading_env/`. Key modules include:
   - Core environment classes
   - Data management utilities
   - Rendering system
   - Portfolio management

2. **Testing Changes**: After modifying code, test your changes by:
   - Running existing example scripts
   - Creating test trading environments
   - Verifying backward compatibility with existing code

3. **Documentation Updates**: If your changes affect the public API or add new features, update the corresponding `.rst` files in the `docs/` directory.

**Sources:** [pyproject.toml:5-7]()

## Project Organization Overview

### High-Level Repository Structure

```mermaid
graph TB
    ROOT["Repository Root<br/>Gym-Trading-Env/"]
    
    subgraph "Source Code"
        SRC["src/gym_trading_env/"]
        ENV_FILES["Environment classes<br/>TradingEnv, MultiDatasetTradingEnv"]
        RENDER_FILES["Rendering system<br/>Renderer class"]
        DATA_FILES["Data utilities<br/>download function"]
    end
    
    subgraph "Documentation"
        DOCS["docs/"]
        RST_FILES["*.rst files<br/>Sphinx source"]
        CONF["conf.py<br/>Sphinx configuration"]
        RTD_YAML[".readthedocs.yaml<br/>Build config"]
    end
    
    subgraph "Configuration Files"
        PYPROJECT["pyproject.toml<br/>Package metadata"]
        GITIGNORE[".gitignore<br/>VCS exclusions"]
        LICENSE["LICENSE.txt<br/>MIT License"]
        README["README.md<br/>Project overview"]
    end
    
    subgraph "Build Artifacts"
        DIST["dist/<br/>Built packages"]
        EGG["*.egg-info<br/>Package metadata"]
        PYCACHE["__pycache__<br/>Python bytecode"]
    end
    
    ROOT --> SRC
    ROOT --> DOCS
    ROOT --> PYPROJECT
    ROOT --> GITIGNORE
    ROOT --> LICENSE
    ROOT --> README
    
    SRC --> ENV_FILES
    SRC --> RENDER_FILES
    SRC --> DATA_FILES
    
    DOCS --> RST_FILES
    DOCS --> CONF
    DOCS --> RTD_YAML
    
    GITIGNORE -.->|Excludes| DIST
    GITIGNORE -.->|Excludes| EGG
    GITIGNORE -.->|Excludes| PYCACHE
```

**Sources:** [.gitignore:1-12](), [pyproject.toml:1-24]()

For detailed information about the source code structure, see [Project Structure](#11.1).

## Package Configuration

### pyproject.toml Structure

The `pyproject.toml` file follows the PEP 517/518 standard for Python package configuration. It defines three main sections:

#### Build System Configuration

```mermaid
graph LR
    BUILDSYS["[build-system]<br/>pyproject.toml:1-3"]
    SETUPTOOLS["setuptools>=61.0<br/>Build backend"]
    META["setuptools.build_meta<br/>Build entry point"]
    
    BUILDSYS --> SETUPTOOLS
    BUILDSYS --> META
    
    SETUPTOOLS --> WHEEL["Wheel creation<br/>.whl files"]
    SETUPTOOLS --> SDIST["Source distribution<br/>.tar.gz files"]
```

The build system uses `setuptools` as specified in [pyproject.toml:1-3](). This is the modern Python packaging standard that replaced `setup.py`.

#### Project Metadata

Key metadata fields defined in [pyproject.toml:5-19]():

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "gym-trading-env" | PyPI package name |
| `version` | "0.3.2" | Current package version |
| `license` | {file = "LICENSE.txt"} | MIT License reference |
| `authors` | Clement Perroud | Package maintainer |
| `description` | Short project description | PyPI summary |
| `readme` | "README.md" | Long description source |
| `requires-python` | ">=3.7" | Minimum Python version |

#### Project URLs

URLs defined in [pyproject.toml:22-24]():
- **Homepage**: https://github.com/ClementPerroud/Gym-Trading-Env
- **Bug Tracker**: https://github.com/ClementPerroud/Gym-Trading-Env/issues

**Sources:** [pyproject.toml:1-24]()

## Version Control

### Ignored Files

The `.gitignore` configuration excludes the following from version control:

```mermaid
graph TB
    GIT[".gitignore"]
    
    subgraph "Build Artifacts"
        PYCACHE["__pycache__<br/>Compiled Python"]
        DIST["dist/<br/>Distribution packages"]
        EGG["*.egg-info<br/>Package metadata"]
    end
    
    subgraph "Development Files"
        VENV["venv/<br/>Virtual environment"]
        VSCODE[".vscode/<br/>Editor settings"]
        EXAMPLE["my_example.py<br/>Personal test files"]
    end
    
    subgraph "Runtime/Data Files"
        JUPYTER[".ipynbcheckpoints<br/>Notebook state"]
        RENDER["render_logs/<br/>Episode logs"]
        PKL["*.pkl<br/>Serialized data"]
        AI["*.ai<br/>Adobe Illustrator"]
    end
    
    subgraph "Credentials"
        PYPIRC[".pypirc<br/>PyPI credentials"]
    end
    
    GIT --> PYCACHE
    GIT --> DIST
    GIT --> EGG
    GIT --> VENV
    GIT --> VSCODE
    GIT --> EXAMPLE
    GIT --> JUPYTER
    GIT --> RENDER
    GIT --> PKL
    GIT --> AI
    GIT --> PYPIRC
```

**Important exclusions:**
- **`render_logs/`**: Directory where episode logs are saved by `env.save_for_render()`. These can be large and are environment-specific.
- **`*.pkl`**: Pickle files containing downloaded market data or episode logs. These should be generated locally.
- **`.pypirc`**: Contains PyPI credentials and should never be committed.
- **`my_example.py`**: Personal test scripts that aren't part of the project.

**Sources:** [.gitignore:1-12]()

## Contributing Guidelines

### Contribution Process

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub
    participant M as Maintainer
    participant PYPI as PyPI
    
    C->>GH: Fork repository
    C->>C: Clone & create branch
    C->>C: Make changes
    C->>C: Test locally
    C->>C: Update docs (if needed)
    C->>GH: Push to fork
    C->>GH: Create Pull Request
    
    GH->>M: Notify of PR
    M->>GH: Review code
    
    alt Changes Needed
        M->>C: Request modifications
        C->>C: Make updates
        C->>GH: Push updates
    else Approved
        M->>GH: Merge PR
        M->>M: Update version in pyproject.toml
        M->>M: Build package
        M->>PYPI: Release new version
    end
```

**Sources:** [pyproject.toml:1-24]()

### Types of Contributions

The project welcomes several types of contributions:

1. **Bug Fixes**: Report issues at https://github.com/ClementPerroud/Gym-Trading-Env/issues
2. **Feature Enhancements**: New capabilities that align with the project's goals
3. **Documentation Improvements**: Clarifications, examples, or corrections
4. **Performance Optimizations**: Speed or memory efficiency improvements
5. **Test Coverage**: Additional test cases or testing infrastructure

### Contribution Best Practices

When contributing code:

- **Maintain Backward Compatibility**: Existing user code should continue to work unless absolutely necessary to break it
- **Follow Existing Patterns**: Match the code style and architecture of the existing codebase
- **Update Version**: If your contribution will be included in a release, the maintainer will update the version in [pyproject.toml:7]()
- **Document Changes**: Update relevant `.rst` files in the `docs/` directory
- **Test Thoroughly**: Ensure your changes work with common RL frameworks like Stable-Baselines3

**Sources:** [pyproject.toml:7](), [pyproject.toml:22-24]()

## Package Building

### Build System Architecture

```mermaid
graph TB
    subgraph "Source"
        PYPROJECT["pyproject.toml<br/>[build-system]<br/>[project]"]
        SRC["src/gym_trading_env/<br/>Source code"]
        README["README.md<br/>Long description"]
        LICENSE["LICENSE.txt<br/>License text"]
    end
    
    subgraph "Build Process"
        SETUPTOOLS["setuptools>=61.0<br/>Build backend"]
        BUILD_CMD["python -m build<br/>or pip install"]
    end
    
    subgraph "Output Artifacts"
        WHEEL["*.whl<br/>Binary distribution"]
        SDIST["*.tar.gz<br/>Source distribution"]
        EGG["*.egg-info<br/>Metadata"]
    end
    
    subgraph "Distribution"
        DIST_DIR["dist/<br/>Build output"]
        PYPI_REPO["PyPI<br/>pypi.org"]
    end
    
    PYPROJECT --> SETUPTOOLS
    SRC --> SETUPTOOLS
    README --> SETUPTOOLS
    LICENSE --> SETUPTOOLS
    
    SETUPTOOLS --> BUILD_CMD
    
    BUILD_CMD --> WHEEL
    BUILD_CMD --> SDIST
    BUILD_CMD --> EGG
    
    WHEEL --> DIST_DIR
    SDIST --> DIST_DIR
    
    DIST_DIR --> PYPI_REPO
```

The build system uses the modern `pyproject.toml`-based approach defined in [pyproject.toml:1-3]():

- **Build Backend**: `setuptools.build_meta` handles the actual package building
- **Requirements**: `setuptools>=61.0` provides PEP 517/518 support
- **Output**: Creates both wheel (`.whl`) and source distribution (`.tar.gz`) files

For detailed build and release procedures, see [Build and Release](#11.3).

**Sources:** [pyproject.toml:1-3](), [.gitignore:4](), [.gitignore:10]()

## Code Organization Principles

The codebase follows several organizational principles:

### Package Structure

The source code is organized as a proper Python package:
- Main package: `gym_trading_env` (note the underscore, while PyPI name uses hyphen)
- Located in: `src/gym_trading_env/` directory
- Follows the `src/` layout pattern for better isolation during development

### Module Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        NUMPY["numpy>=1.21.1<br/>Arrays & math"]
        PANDAS["pandas>=1.5.3<br/>DataFrames"]
    end
    
    subgraph "RL Framework"
        GYMNASIUM["gymnasium>=0.28.1<br/>Env base classes"]
    end
    
    subgraph "Data Acquisition"
        CCXT["ccxt==3.0.59<br/>Exchange APIs"]
        NEST["nest_asyncio<br/>Jupyter async"]
    end
    
    subgraph "Visualization"
        FLASK["flask>=2.2.3<br/>Web server"]
        PYECHARTS["pyecharts>=2.0.2<br/>Charts"]
    end
    
    subgraph "Gym-Trading-Env"
        TRADING_ENV["TradingEnv<br/>MultiDatasetTradingEnv"]
        DOWNLOADER["download()<br/>function"]
        RENDERER["Renderer<br/>class"]
    end
    
    GYMNASIUM --> TRADING_ENV
    NUMPY --> TRADING_ENV
    PANDAS --> TRADING_ENV
    
    CCXT --> DOWNLOADER
    NEST --> DOWNLOADER
    PANDAS --> DOWNLOADER
    
    FLASK --> RENDERER
    PYECHARTS --> RENDERER
    PANDAS --> RENDERER
```

Note the specific version pinning:
- `ccxt==3.0.59`: Pinned to specific version for API stability
- Other packages use minimum version constraints (`>=`) for flexibility

**Sources:** [pyproject.toml:20]()

## Documentation Contributions

Documentation is maintained using the Sphinx system with ReadTheDocs hosting. Key points:

- **Source Format**: reStructuredText (`.rst`) files in `docs/` directory
- **Configuration**: `docs/conf.py` contains Sphinx settings
- **Build Configuration**: `.readthedocs.yaml` specifies ReadTheDocs build process
- **Hosting**: Automatically deployed to gym-trading-env.readthedocs.io

When contributing documentation:
1. Edit the relevant `.rst` file in the `docs/` directory
2. Follow existing formatting conventions
3. Test locally by building the docs (see [Documentation System](#11.2))
4. Submit changes via pull request

**Sources:** [pyproject.toml:13]()

## Release Process Overview

The release process is handled by the maintainer and includes:

1. **Version Update**: Increment version in [pyproject.toml:7]()
2. **Documentation Update**: Ensure all changes are documented
3. **Package Build**: Generate wheel and source distributions
4. **PyPI Upload**: Publish to https://pypi.org/project/gym-trading-env/
5. **GitHub Release**: Tag the release on GitHub

The current version is `0.3.2` as specified in [pyproject.toml:7](). The project follows semantic versioning principles.

For detailed release procedures, see [Build and Release](#11.3).

**Sources:** [pyproject.toml:7](), [pyproject.toml:22-24]()

## Contact and Support

- **Maintainer**: Clement Perroud (clement.perroud.pro@gmail.com)
- **Issues**: https://github.com/ClementPerroud/Gym-Trading-Env/issues
- **Repository**: https://github.com/ClementPerroud/Gym-Trading-Env

When reporting issues or suggesting features, provide:
- Clear description of the problem or enhancement
- Minimal reproducible example (if applicable)
- Environment details (Python version, OS, dependencies)
- Expected vs actual behavior

**Sources:** [pyproject.toml:9-11](), [pyproject.toml:22-24]()

---

