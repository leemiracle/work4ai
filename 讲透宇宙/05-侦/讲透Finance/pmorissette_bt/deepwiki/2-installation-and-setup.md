<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/__init__.py](bt/__init__.py)
- [docs/source/install.rst](docs/source/install.rst)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up the bt backtesting framework. For information about the general architecture and core components, see [Core Architecture](#3).

## Overview

The bt package is a flexible Python framework for backtesting trading strategies. This document covers:
- Standard installation methods
- Package dependencies
- Development setup
- Building from source
- Recommended environment

## Standard Installation Methods

There are two primary methods to install bt: using pip or using conda.

### Using pip

The most straightforward way to install bt is using pip:

```bash
pip install bt
```

This will install bt and all required dependencies.

### Using conda

If you're using the Anaconda distribution, you can install bt from the conda-forge channel:

```bash
conda install bt --channel conda-forge
```

Sources: [docs/source/install.rst:11-13](), [docs/source/install.rst:19-23]()

## System Requirements

bt has the following system requirements:

- Python 3.9 or higher
- Operating System: Cross-platform (Windows, macOS, Linux)

```mermaid
graph TD
    subgraph "bt System Requirements"
        Python["Python Runtime ≥ 3.9"]
        OS["Operating System"]
    end
    
    OS --> Windows["Windows"]
    OS --> MacOS["macOS"]
    OS --> Linux["Linux"]
    
    Python --> bt["bt Package"]
```

Sources: [setup.py:68]()

## Dependencies

### Required Dependencies

bt depends on the following Python packages, which will be automatically installed when installing bt:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| ffn     | 1.1.2          | Financial function utilities |
| pyprind | 2.11           | Progress indicators |
| tqdm    | 4              | Progress bars |

### Optional Dependencies

For development or advanced usage, additional packages may be required:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| cython | 0.29.25 | Performance optimization |
| matplotlib | 2 | Visualization |
| numpy | 1 | Numerical computation |
| pandas | 0.19 | Data manipulation |

```mermaid
graph TD
    subgraph "bt Package Dependencies"
        bt["bt Package"]
        
        subgraph "Required Dependencies"
            ffn["ffn ≥ 1.1.2"]
            pyprind["pyprind ≥ 2.11"]
            tqdm["tqdm ≥ 4"]
        end
        
        subgraph "Optional Dependencies"
            cython["cython ≥ 0.29.25"]
            matplotlib["matplotlib ≥ 2"]
            numpy["numpy ≥ 1"]
            pandas["pandas ≥ 0.19"]
        end
    end
    
    bt --> ffn
    bt --> pyprind
    bt --> tqdm
    
    bt -.-> cython
    bt -.-> matplotlib
    bt -.-> numpy
    bt -.-> pandas
```

Sources: [setup.py:35-51]()

## Installing for Development

If you want to contribute to bt or modify the code, you'll need to set up a development environment.

### Cloning the Repository

First, clone the repository from GitHub:

```bash
git clone https://github.com/pmorissette/bt.git
cd bt
```

### Development Installation

Install bt in development mode with all development dependencies:

```bash
python -m pip install -e .[dev]
```

Alternatively, if you're using the Makefile:

```bash
make develop
```

This installs bt in "editable" mode, so changes to the source code will be immediately reflected without needing to reinstall.

Sources: [Makefile:7-8](), [setup.py:36-51]()

## Building from Source

bt uses Cython to optimize performance of critical components. To build the Cython extensions:

```bash
make build_dev
```

This command compiles the Cython modules in-place for testing and development.

For a complete build (for distribution):

```bash
python setup.py build_ext
```

```mermaid
flowchart LR
    subgraph "bt Build Process"
        Code["Source Code"]
        Cython["Cython Compilation"]
        CPython["CPython Extension"]
        Package["Package"]
        
        Code --> HasCython{{"Has Cython?"}}
        HasCython -->|"Yes"| Cython
        HasCython -->|"No"| UseC["Use Pre-compiled C"]
        
        Cython --> CPython
        UseC --> CPython
        
        CPython --> Package
    end
```

Sources: [setup.py:12-24](), [Makefile:46-47]()

## Testing and Quality Assurance

### Running Tests

To run the test suite with coverage reporting:

```bash
make test
```

This command executes pytest with coverage measurement.

### Code Quality

To check code style and formatting:

```bash
make lint
```

To automatically fix code style issues:

```bash
make fix
```

Sources: [Makefile:10-19]()

## Cleaning the Build

To remove build artifacts and clean the repository:

```bash
make clean
```

This removes build directories, distribution files, compiled extensions, and other artifacts.

Sources: [Makefile:49-54]()

## Recommended Development Environment

The recommended environment for developing with bt is Jupyter Notebook (formerly IPython Notebook), which allows for:

- Interactive code execution
- In-line visualization of backtesting results
- Rich text with Markdown
- Sharing complete analyses with colleagues

```mermaid
flowchart TD
    subgraph "bt Development Environment"
        Jupyter["Jupyter Notebook"]
        bt["bt Package"]
        Data["Market Data"]
        Strategy["Trading Strategy"]
        Results["Visualization & Analysis"]
        
        Jupyter --> bt
        bt --> Strategy
        Data --> Strategy
        Strategy --> Results
        Results --> Jupyter
    end
```

Sources: [docs/source/install.rst:28-42]()

## Importing bt in Your Code

Once installed, you can import bt and its components in your Python code:

```python
import bt

# Import specific components
from bt import Strategy, Backtest, AlgoStack
from bt import algos
```

The main modules available for import are:
- `bt.core` - Core classes like Strategy, Security, and AlgoStack
- `bt.algos` - Trading algorithms for selection, weighting, and rebalancing
- `bt.backtest` - Backtest engine and result analysis

Sources: [bt/__init__.py:1-8]()

## Troubleshooting Installation

### Common Issues

1. **Missing Dependencies**: If you encounter missing dependency errors, try installing the complete development environment:
   ```bash
   pip install -e .[dev]
   ```

2. **Compilation Issues**: If you have problems with Cython compilation:
   - Ensure you have a C compiler installed (GCC, MSVC, Clang)
   - Try installing without Cython optimization with `pip install --no-binary bt`

3. **Version Conflicts**: If you experience package version conflicts, consider using a virtual environment:
   ```bash
   python -m venv bt_env
   source bt_env/bin/activate  # On Windows: bt_env\Scripts\activate
   pip install bt
   ```

---

