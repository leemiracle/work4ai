<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 7 Development and Deployment · fetched 2026-11-12 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [appveyor.yml](appveyor.yml)
- [catalyst/assets/_assets.pyx](catalyst/assets/_assets.pyx)
- [catalyst/finance/performance/period.py](catalyst/finance/performance/period.py)
- [catalyst/finance/performance/position.py](catalyst/finance/performance/position.py)
- [catalyst/support/buy_and_sell_test.py](catalyst/support/buy_and_sell_test.py)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/appveyor/vcvars64.bat](ci/appveyor/vcvars64.bat)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [etc/python2.7-environment.yml](etc/python2.7-environment.yml)
- [etc/python3.6-environment-windows.yml](etc/python3.6-environment-windows.yml)
- [etc/python3.6-environment.yml](etc/python3.6-environment.yml)
- [etc/requirements.txt](etc/requirements.txt)
- [etc/requirements_dev.txt](etc/requirements_dev.txt)
- [setup.py](setup.py)

</details>



This document covers the development processes, build system, and deployment mechanisms for the Catalyst project. It serves as a guide for developers who want to contribute to Catalyst or extend its functionality. For information about using Catalyst in your algorithmic trading strategies, see [Overview](#1).

## Development Environment Setup

### Requirements

Before you can start developing Catalyst, you need to set up your development environment with the following prerequisites:

- Python (2.7, 3.4, 3.5, or 3.6)
- C compiler (for Cython extensions)
- TA-Lib (Technical Analysis Library)
- Git

The Catalyst codebase supports both Python 2.7 and Python 3.x, with continuous integration testing on Python 2.7 and 3.6. For new development, Python 3.6 is recommended.

### Setting Up Your Environment

Catalyst uses conda environments to manage dependencies. The repository includes environment definition files for different Python versions:

- Python 2.7: [etc/python2.7-environment.yml]()
- Python 3.6: [etc/python3.6-environment.yml]()
- Python 3.6 (Windows): [etc/python3.6-environment-windows.yml]()

To set up a development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/scrtlabs/catalyst
   cd catalyst
   ```

2. Create a conda environment:
   ```bash
   # For Python 3.6
   conda env create -f etc/python3.6-environment.yml
   
   # Or for Python 2.7
   conda env create -f etc/python2.7-environment.yml
   ```

3. Activate the environment:
   ```bash
   conda activate catalyst
   ```

4. Install Catalyst in development mode:
   ```bash
   pip install -e .
   ```

This will install Catalyst and its dependencies in your environment, allowing you to make changes to the code and have them reflected immediately.

Sources: [etc/python2.7-environment.yml](), [etc/python3.6-environment.yml](), [etc/python3.6-environment-windows.yml]()

## Build System

### Overview of the Build Process

Catalyst uses Python's setuptools for packaging and distribution. The build process includes compiling Cython extensions for performance-critical components.

```mermaid
flowchart TD
    subgraph "Build System"
        setup["setup.py"]
        reqs["Requirements Files"]
        ext["Cython Extensions"]
        pkg["Package Metadata"]
    end

    setup --> reqs
    setup --> ext
    setup --> pkg
    
    reqs --> reqMain["etc/requirements.txt"]
    reqs --> reqDev["etc/requirements_dev.txt"]
    reqs --> reqTalib["etc/requirements_talib.txt"]
    
    ext --> assetExt["catalyst/assets/_assets.pyx"]
    ext --> dataExt["catalyst/data/_equities.pyx"]
    ext --> simExt["catalyst/gens/sim_engine.pyx"]

    setup --> condaBuild["Conda Package Building"]
    setup --> pipBuild["Pip Package Building"]
```

The primary build configuration is defined in [setup.py](), which specifies package metadata, dependencies, and extension modules that need to be compiled.

### Cython Extensions

For performance reasons, several critical components of Catalyst are implemented in Cython:

- Asset definitions ([catalyst/assets/_assets.pyx]())
- Data access routines ([catalyst/data/_equities.pyx]())
- Simulation engine ([catalyst/gens/sim_engine.pyx]())

These extensions are compiled during installation and provide native-speed performance for core operations like data access and asset handling.

### Dependency Management

Catalyst manages dependencies through requirements files:

- [etc/requirements.txt](): Core dependencies
- [etc/requirements_dev.txt](): Development dependencies (testing, documentation)
- [etc/requirements_talib.txt](): TA-Lib specific requirements

Dependencies are carefully pinned to specific versions to ensure reproducibility and prevent compatibility issues. Key dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| numpy | 1.14.0 | Numerical operations |
| pandas | 0.19.2 | Data manipulation |
| scipy | 1.0.0 | Scientific computing |
| ccxt | 1.17.94 | Cryptocurrency exchange connectivity |
| web3 | 4.4.1 | Ethereum blockchain interaction (Python 3.x only) |
| bcolz | 1.2.1 | On-disk columnar storage |
| sqlalchemy | 1.2.2 | Database ORM |

Sources: [setup.py](), [etc/requirements.txt](), [etc/requirements_dev.txt]()

## Continuous Integration and Testing

Catalyst uses multiple CI systems to ensure code quality across different platforms and Python versions.

### CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "Source Control"
        PR["Pull Request"]
        Master["Master Branch"]
    end

    subgraph "CI Systems"
        Travis["Travis CI (Linux)"]
        Appveyor["AppVeyor (Windows)"]
    end

    subgraph "Testing"
        Lint["Flake8 Linting"]
        UnitTests["Nose Tests"]
        BuildTest["Build Package Test"]
    end

    subgraph "Deployment"
        CondaPkg["Conda Package"]
        PyPIPkg["PyPI Package"]
    end

    PR --> Travis
    PR --> Appveyor
    Master --> Travis
    Master --> Appveyor

    Travis --> Lint
    Travis --> UnitTests
    Travis --> BuildTest
    
    Appveyor --> Lint
    Appveyor --> UnitTests
    Appveyor --> BuildTest

    BuildTest --> CondaPkg
    BuildTest --> PyPIPkg
```

### Travis CI (Linux)

Travis CI runs the Linux-based CI pipeline defined in [.travis.yml](). The pipeline:

1. Sets up Python environments (2.7 and 3.6)
2. Installs TA-Lib from source
3. Installs dependencies from requirements files
4. Runs linting with flake8
5. Runs unit tests with nose
6. Reports coverage to Coveralls

### AppVeyor (Windows)

AppVeyor runs the Windows-based CI pipeline defined in [appveyor.yml](). The pipeline:

1. Sets up Python environments (2.7, 3.4, 3.5)
2. Installs dependencies using conda
3. Builds conda packages
4. Tests conda package installation
5. Runs linting and tests

### Testing Framework

Catalyst uses `nose` for running tests. The testing configuration includes:

- Unit tests in the `tests` directory
- Test coverage reporting
- Continuous testing on multiple Python versions and platforms

For local development, run tests with:
```bash
cd tests && nosetests
```

Sources: [.travis.yml](), [appveyor.yml](), [ci/make_conda_packages.py]()

## Packaging and Distribution

### Package Structure

Catalyst is distributed as the Python package `enigma-catalyst`. The package structure follows standard Python conventions.

```mermaid
graph TD
    subgraph "Package Structure"
        catalyst["catalyst/"]
        setup["setup.py"]
        reqs["etc/*.txt"]
        conda["conda/"]
    end

    subgraph "Components"
        core["core/"]
        finance["finance/"]
        data["data/"]
        assets["assets/"]
        exchange["exchange/"]
        pipeline["pipeline/"]
    end

    catalyst --> core
    catalyst --> finance
    catalyst --> data
    catalyst --> assets
    catalyst --> exchange
    catalyst --> pipeline
```

### Conda Package Building

Conda packages are built using the conda-build system. The build process is defined in [conda/zipline/meta.yaml]() and automated through [ci/make_conda_packages.py]().

The conda package building process:

1. Uses the setup.py metadata
2. Includes all requirements
3. Builds packages for multiple Python versions
4. Uploads to the Quantopian conda channel

### PyPI Distribution

The package is also distributed through PyPI, allowing installation with pip:

```bash
pip install enigma-catalyst
```

The PyPI package is built using setuptools and includes compiled extensions for the target platform.

Sources: [setup.py](), [conda/zipline/meta.yaml](), [ci/make_conda_packages.py]()

## Development Workflow

### Code Organization

The Catalyst codebase is organized into several key modules:

```mermaid
flowchart LR
    subgraph "Catalyst Codebase"
        direction TB
        Trading["TradingAlgorithm"]
        Exchange["ExchangeTradingAlgorithm"]
        DataPortal["DataPortal"]
        AssetFinder["AssetFinder"]
        Asset["Asset Classes"]
        Blotter["Blotter"]
        Performance["PerformanceTracker"]
        
        Trading --> Exchange
        Exchange --> DataPortal
        Exchange --> Blotter
        Exchange --> Performance
        DataPortal --> AssetFinder
        AssetFinder --> Asset
    end
```

### Asset Types

Catalyst includes several asset types defined in [catalyst/assets/_assets.pyx]():

- `Asset`: Base class for all tradable assets
- `Equity`: Traditional equity assets
- `Future`: Futures contracts
- `TradingPair`: Cryptocurrency trading pairs

The `TradingPair` class is particularly important for Catalyst's cryptocurrency trading functionality, handling exchange-specific details like trading fees, minimum trade sizes, and leverage.

### Development Best Practices

1. **Code Style**: Follow PEP 8 guidelines, enforced by flake8
2. **Testing**: Write unit tests for new functionality
3. **Documentation**: Document classes and functions using docstrings
4. **Type Hinting**: Use type hints in Python 3 code
5. **Backwards Compatibility**: Maintain compatibility with both Python 2.7 and 3.x

### Contributing Guidelines

To contribute to Catalyst:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure tests pass (run `flake8 catalyst tests` and `nosetests`)
5. Submit a pull request

All pull requests are tested on Travis CI and AppVeyor before merging.

Sources: [catalyst/assets/_assets.pyx](), [.travis.yml](), [appveyor.yml]()

## Release Process

### Version Management

Catalyst uses the `versioneer` package to manage version numbers automatically based on git tags. The version is extracted from git metadata and doesn't require manual updates.

### Release Steps

1. Update documentation and CHANGELOG
2. Tag a new version in git
3. Build packages (conda and PyPI)
4. Upload packages to distribution channels
5. Update documentation site

### Deployment Channels

Catalyst is deployed through multiple channels:

| Channel | Purpose | Command |
|---------|---------|---------|
| PyPI | Python package distribution | `pip install enigma-catalyst` |
| Conda (Quantopian) | Conda package distribution | `conda install -c quantopian enigma-catalyst` |
| Conda (Quantopian CI) | Development builds | `conda install -c quantopian/label/ci enigma-catalyst` |

Sources: [setup.py](), [ci/make_conda_packages.py]()

## Cython Extensions and Performance

Catalyst uses Cython to optimize performance-critical parts of the codebase. Understanding how these extensions work is important for developers.

### Key Extension Modules

| Module | Purpose | File |
|--------|---------|------|
| Asset System | Asset class definitions | [catalyst/assets/_assets.pyx]() |
| Data Access | Fast data retrieval | [catalyst/data/_equities.pyx]() |
| Simulation | Backtesting engine | [catalyst/gens/sim_engine.pyx]() |
| Adjustments | Price adjustment handling | [catalyst/lib/adjustment.pyx]() |

### Building Extensions

Cython extensions are built during installation. For development, you can rebuild extensions with:

```bash
python setup.py build_ext --inplace
```

This compiles the extensions in place, allowing you to test changes without reinstalling the package.

### Performance Considerations

When modifying Cython code:
- Profile before and after changes to ensure performance improvements
- Be aware of Python object creation overhead
- Use typed memory views and numpy arrays for numerical operations
- Consider memory usage patterns for large datasets

Sources: [setup.py](), [catalyst/assets/_assets.pyx]()

## Testing and Example Code

The Catalyst repository includes example algorithms showing how to implement trading strategies. These examples also serve as integration tests for the platform.

One simple example is the buy and sell test, which demonstrates basic order placement:

[catalyst/support/buy_and_sell_test.py]()

This example shows:
- How to create a basic algorithm with `initialize` and `handle_data` functions
- How to place orders using the Catalyst API
- How to track asset prices and portfolio positions

Testing your own algorithms during development can be done with:

```bash
catalyst run -f your_algorithm.py
```

Sources: [catalyst/support/buy_and_sell_test.py]()

---

