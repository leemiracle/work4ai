<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 9 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [setup.py](setup.py)

</details>



This document provides information for developers who want to contribute to TradingGym, modify existing environments, or understand the internal project structure. It covers development setup, testing procedures, continuous integration, and project organization patterns.

For information about using TradingGym environments, see [Getting Started](#2). For API documentation, see [API Reference](#7).

## Project Structure

TradingGym follows a modular architecture with clear separation between environment implementations, testing framework, and package configuration. The project uses a factory pattern to manage multiple environment versions through a centralized registry system.

### Package Organization

```mermaid
graph TD
    ROOT["TradingGym Repository Root"]
    
    subgraph "Core Package"
        TRADINGENV["trading_env/"]
        INIT["trading_env/__init__.py"]
        ENVS["Environment Modules"]
        BASE["trading_env/base.py"]
    end
    
    subgraph "Environment Implementations"
        T0["trading_env/training_v0.py"]
        T1["trading_env/training_v1.py"]
        B0["trading_env/backtest_v0.py"]
        B1["trading_env/backtest_v1.py"]
    end
    
    subgraph "Testing Framework"
        TESTDIR["trading_env/test/"]
        TESTMAIN["trading_env/test/__main__.py"]
        TESTINIT["trading_env/test/__init__.py"]
        TESTDATA["trading_env/test/data/"]
    end
    
    subgraph "Configuration Files"
        SETUP["setup.py"]
        TRAVIS[".travis.yml"]
        GIT[".gitignore"]
        LICENSE["LICENSE"]
    end
    
    ROOT --> TRADINGENV
    ROOT --> SETUP
    ROOT --> TRAVIS
    ROOT --> GIT
    ROOT --> LICENSE
    
    TRADINGENV --> INIT
    TRADINGENV --> BASE
    TRADINGENV --> T0
    TRADINGENV --> T1
    TRADINGENV --> B0
    TRADINGENV --> B1
    TRADINGENV --> TESTDIR
    
    TESTDIR --> TESTMAIN
    TESTDIR --> TESTINIT
    TESTDIR --> TESTDATA
```

The project follows Python package conventions with the main `trading_env` package containing all environment implementations and a dedicated `test` subpackage for the testing framework.

**Sources:** [setup.py:1-13](), [.travis.yml:1-7](), [.gitignore:1-90]()

### Environment Registry Pattern

```mermaid
graph LR
    subgraph "Factory Interface"
        MAKE["trading_env.make()"]
        AVAIL["trading_env.available_envs()"]
    end
    
    subgraph "Registry Implementation"
        REGISTRY["available_envs_module"]
        ENV_DICT["Environment Dictionary"]
    end
    
    subgraph "Environment Classes"
        TV0["training_v0 class"]
        TV1["training_v1 class"]
        BV0["backtest_v0 class"]
        BV1["backtest_v1 class"]
    end
    
    MAKE --> REGISTRY
    AVAIL --> REGISTRY
    REGISTRY --> ENV_DICT
    
    ENV_DICT --> TV0
    ENV_DICT --> TV1
    ENV_DICT --> BV0
    ENV_DICT --> BV1
    
    TV0 --> MAKE
    TV1 --> MAKE
    BV0 --> MAKE
    BV1 --> MAKE
```

The factory pattern allows for dynamic environment instantiation through string identifiers, making it easy to add new environment types without modifying client code.

**Sources:** [setup.py:8](), diagram references from system overview

## Development Setup

### Dependencies and Requirements

TradingGym has minimal external dependencies to maintain compatibility and ease of installation. The package requires four core dependencies as specified in the setup configuration:

| Package | Purpose | Version Requirement |
|---------|---------|-------------------|
| `pandas` | Market data manipulation and DataFrame operations | Not specified |
| `numpy` | Numerical computing for observations and calculations | Not specified |
| `matplotlib` | Visualization and rendering of trading results | Not specified |
| `colour` | Color management for visualization components | Not specified |

### Installation for Development

To set up a development environment:

1. Clone the repository
2. Install in development mode using `python setup.py install`
3. The package will be installed as `trading_env` version `0.0.1dev0`

The setup configuration uses `find_packages()` to automatically discover all Python packages in the repository, ensuring that both the main `trading_env` package and the `test` subpackage are included.

**Sources:** [setup.py:9-12](), [setup.py:3-8]()

### Python Version Support

TradingGym supports multiple Python versions as defined in the CI configuration:

- Python 3.4
- Python 3.5  
- Python 3.6

This broad compatibility ensures the package works across different Python environments and deployment targets.

**Sources:** [.travis.yml:2-4]()

## Testing Framework

### Test Organization

```mermaid
graph TD
    subgraph "Test Execution"
        MAIN["python -m trading_env/test"]
        RUNNER["trading_env/test/__main__.py"]
    end
    
    subgraph "Test Structure"
        TESTINIT["trading_env/test/__init__.py"]
        TESTDATA["trading_env/test/data/"]
        SAMPLEDATA["Sample market data files"]
    end
    
    subgraph "Test Targets"
        ENVS["Environment implementations"]
        FACTORY["Factory functions"]
        REGISTRY["Registry system"]
    end
    
    MAIN --> RUNNER
    RUNNER --> TESTINIT
    RUNNER --> TESTDATA
    TESTDATA --> SAMPLEDATA
    
    RUNNER --> ENVS
    RUNNER --> FACTORY
    RUNNER --> REGISTRY
```

The testing framework is designed as a runnable module using Python's `-m` flag, allowing tests to be executed with `python -m trading_env/test`. This pattern ensures tests can access the main package modules correctly.

**Sources:** [.travis.yml:7]()

### Test Data Management

The `trading_env/test/data/` directory contains sample market data files used for testing environment functionality. This includes sample datasets that match the expected data format for different environment types.

**Sources:** Inferred from test directory structure

## Continuous Integration

### Travis CI Configuration

```mermaid
graph LR
    subgraph "CI Pipeline"
        TRIGGER["Git Push/PR"]
        MATRIX["Python Version Matrix"]
        INSTALL["Package Installation"]
        TEST["Test Execution"]
    end
    
    subgraph "Python Versions"
        PY34["Python 3.4"]
        PY35["Python 3.5"]
        PY36["Python 3.6"]
    end
    
    subgraph "Build Steps"
        SETUP["python setup.py install"]
        RUN["python -m trading_env/test"]
    end
    
    TRIGGER --> MATRIX
    MATRIX --> PY34
    MATRIX --> PY35
    MATRIX --> PY36
    
    PY34 --> INSTALL
    PY35 --> INSTALL
    PY36 --> INSTALL
    
    INSTALL --> SETUP
    SETUP --> TEST
    TEST --> RUN
```

The CI pipeline uses Travis CI to automatically test the package across multiple Python versions. Each build performs a clean installation followed by the complete test suite execution.

**Build Process:**
1. **Installation:** `python setup.py install` - Installs package and dependencies
2. **Testing:** `python -m trading_env/test` - Runs the full test suite

**Sources:** [.travis.yml:1-7]()

### Version Control Configuration

The `.gitignore` file follows Python best practices, excluding:

- **Compiled Python files:** `__pycache__/`, `*.py[cod]`, `*$py.class`
- **Distribution artifacts:** `build/`, `dist/`, `*.egg-info/`
- **Development tools:** `.coverage`, `.tox/`, `.cache`
- **IDE configurations:** `.spyderproject`, `.ropeproject`
- **Virtual environments:** `venv/`, `ENV/`

This ensures that only source code and essential configuration files are tracked in version control.

**Sources:** [.gitignore:1-90]()

## Contributing Guidelines

### Code Organization Principles

When contributing to TradingGym, follow these organizational principles:

1. **Environment Inheritance**: New environments should inherit from base classes in `trading_env/base.py`
2. **Registry Pattern**: New environment types must be registered in the `available_envs_module` dictionary
3. **Interface Consistency**: All environments must implement the standard `reset()`, `step()`, and `render()` methods
4. **Test Coverage**: New functionality requires corresponding tests in the `trading_env/test/` directory

### Package Metadata

The package is maintained by Yvictor (`410175015@gms.ndhu.edu.tw`) under the MIT License. The current development version is `0.0.1dev0`, indicating active development status.

**Sources:** [setup.py:4-7](), [LICENSE:1-22]()

### File Exclusion Patterns

When adding new files, ensure they don't match patterns in `.gitignore`. Pay particular attention to:
- Temporary files and caches
- IDE-specific configurations  
- Build artifacts and distribution files
- Test coverage reports and logs

**Sources:** [.gitignore:1-90]()

## Package Distribution

### Setup Configuration

The `setup.py` file defines the package for distribution:

- **Package Name:** `trading_env`
- **Discovery Method:** `find_packages()` - Automatically includes all Python packages
- **Installation Dependencies:** Automatically installed via `install_requires`
- **Development Version:** `0.0.1dev0` indicates pre-release status

This configuration ensures that the package can be installed via pip and that all dependencies are resolved automatically.

**Sources:** [setup.py:1-13]()