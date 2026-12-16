<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/alphalens · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/plotting.py](alphalens/plotting.py)
- [alphalens/tests/__init__.py](alphalens/tests/__init__.py)
- [alphalens/tests/matplotlibrc](alphalens/tests/matplotlibrc)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document provides comprehensive instructions for installing and setting up Alphalens, a Python library designed for analyzing the performance of alpha factors in quantitative trading strategies. For information about using Alphalens after installation, see [Basic Usage Workflow](#4.1).

## Prerequisites

Before installing Alphalens, ensure your system meets the following requirements:

- Python (supported versions: 2.7, 3.4, 3.5, 3.7, 3.8)
- Pip package manager (latest version recommended)

```mermaid
flowchart TD
    A["Python Environment"]
    B["Compatible Python Version"]
    C["Package Manager"]
    
    A --> B
    A --> C
    
    B --> B1["Python 2.7"]
    B --> B2["Python 3.4/3.5"]
    B --> B3["Python 3.7/3.8"]
    
    C --> C1["pip"]
    C --> C2["conda (alternative)"]
```

Sources: [.github/workflows/main.yml:19-40](), [setup.py:51-54]()

## Installation Methods

### Method 1: Installing with pip

The recommended method for installing Alphalens is using pip:

```bash
pip install alphalens
```

For development purposes, you can install the testing requirements as well:

```bash
pip install alphalens[test]
```

### Method 2: Installing from source

To install from source, clone the repository and install using pip:

```bash
git clone https://github.com/quantopian/alphalens.git
cd alphalens
pip install -e .
```

To include test dependencies:

```bash
pip install -e .[test]
```

```mermaid
flowchart TD
    A["Installation Methods"]
    A --> B["Method 1: Using pip"]
    A --> C["Method 2: From Source"]
    
    B --> B1["pip install alphalens"]
    B --> B2["pip install alphalens[test]"]
    
    C --> C1["git clone repository"]
    C1 --> C2["cd alphalens"]
    C2 --> C3["pip install -e ."]
    C2 --> C4["pip install -e .[test]"]
```

Sources: [setup.py:32-62]()

## Dependencies

Alphalens requires the following dependencies, which will be automatically installed by pip:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| matplotlib | 1.4.0 | Data visualization |
| numpy | 1.9.1 | Numerical computations |
| pandas | 0.18.0 | Data manipulation and analysis |
| scipy | 0.14.0 | Scientific computing |
| seaborn | 0.6.0 | Statistical data visualization |
| statsmodels | 0.6.1 | Statistical models |
| IPython | 3.2.3 | Interactive computing |
| empyrical | 0.5.0 | Financial risk and performance analytics |

### Dependency Version Compatibility

For optimal compatibility, specific version combinations are recommended:

```mermaid
flowchart TD
    subgraph "Python2.7/3.5"
        A1["pandas 0.18.1"]
        B1["numpy 1.11.3"]
        C1["scipy 0.17.1"]
        D1["statsmodels 0.6.1"]
    end
    
    subgraph "Python3.7/3.8"
        A2["pandas 1.0.1"]
        B2["numpy 1.18.1"]
        C2["scipy 1.4.1"]
        D2["statsmodels 0.11.1"]
    end
    
    E["Python Version"]
    E --> F["Python 2.7/3.5"]
    E --> G["Python 3.7/3.8"]
    
    F --> A1
    F --> B1
    F --> C1
    F --> D1
    
    G --> A2
    G --> B2
    G --> C2
    G --> D2
```

Sources: [setup.py:12-21](), [.github/workflows/main.yml:21-40]()

## Environment Setup

### Setting Up for Development

To set up a development environment for Alphalens:

1. Install the package with development dependencies:
   ```bash
   pip install -e .[test]
   ```

2. Configure your environment for testing:
   ```bash
   export MATPLOTLIBRC=alphalens/tests/matplotlibrc
   ```

### Testing Your Installation

To run tests and ensure your installation is working correctly:

```bash
nosetests alphalens/tests
```

For linting:

```bash
flake8
```

```mermaid
flowchart TD
    A["Development Environment Setup"]
    A --> B["Install with Development Dependencies"]
    B --> B1["pip install -e .[test]"]
    
    A --> C["Configure Testing Environment"]
    C --> C1["Set MATPLOTLIBRC"]
    
    A --> D["Verification"]
    D --> D1["Run Tests (nosetests)"]
    D --> D2["Run Linting (flake8)"]
    
    subgraph "Test Dependencies"
        E1["nose >= 1.3.7"]
        E2["parameterized >= 0.5.0"]
        E3["tox >= 2.3.1"]
        E4["flake8 >= 3.7.9"]
    end
```

Sources: [.github/workflows/main.yml:48-61](), [setup.py:23-30](), [tox.ini:5-15]()

## Using Plotting Features

Alphalens includes extensive plotting capabilities through its integration with matplotlib and seaborn. To use these features effectively, you may want to customize the plotting context:

```python
import alphalens as al

# Use default plotting context
al.create_full_tear_sheet(factor_data)

# Use custom plotting context
with al.plotting.plotting_context(font_scale=2):
    al.create_full_tear_sheet(factor_data, set_context=False)

# Use custom axes style
with al.plotting.axes_style(style='whitegrid'):
    al.create_full_tear_sheet(factor_data, set_context=False)
```

```mermaid
flowchart TD
    A["Alphalens Plotting Setup"]
    
    A --> B["Default Plotting Context"]
    A --> C["Custom Plotting Context"]
    A --> D["Custom Axes Style"]
    
    B --> B1["create_full_tear_sheet(factor_data)"]
    
    C --> C1["plotting_context()"]
    C1 --> C2["context parameter"]
    C1 --> C3["font_scale parameter"]
    C1 --> C4["rc parameter"]
    
    D --> D1["axes_style()"]
    D1 --> D2["style parameter"]
    D1 --> D3["rc parameter"]
```

Sources: [alphalens/plotting.py:34-131]()

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, try creating a fresh virtual environment:
   ```bash
   python -m venv alphalens_env
   source alphalens_env/bin/activate  # On Windows: alphalens_env\Scripts\activate
   pip install alphalens
   ```

2. **Matplotlib Backend Issues**: If you encounter matplotlib backend errors, particularly in headless environments, set the backend to 'Agg':
   ```bash
   export MATPLOTLIBRC=alphalens/tests/matplotlibrc
   ```

3. **Python Version Compatibility**: Ensure you're using a compatible Python version. For the best experience:
   - Use Python 2.7 or 3.5 with pandas 0.18.1, numpy 1.11.3, scipy 0.17.1
   - Use Python 3.7 or 3.8 with pandas 1.0.1, numpy 1.18.1, scipy 1.4.1

Sources: [alphalens/tests/matplotlibrc:1](), [.github/workflows/main.yml:21-40]()

## Next Steps

After successfully installing Alphalens, you can proceed to learn about the core components of the library and how to use them for alpha factor analysis. Refer to [Core Components](#3) for an overview of the main functional modules that make up Alphalens.

---

