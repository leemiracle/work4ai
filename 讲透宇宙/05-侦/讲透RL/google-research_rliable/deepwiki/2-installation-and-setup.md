<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rliable · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the `rliable` library for reliable evaluation of reinforcement learning algorithms. For information about using the library's statistical methods, see [Core Concepts](#3). For API details, see [API Reference](#4).

## Installation Methods

### Using pip

The recommended method for installation is using pip:

```bash
# Install the latest version
pip install rliable

# Install a specific version
pip install rliable==1.2.0
```

### Installing from Source

For the latest development version:

```bash
git clone https://github.com/google-research/rliable.git
cd rliable
pip install .
```

### Installation Process

```mermaid
flowchart TD
    User["User"] --> Installation["Installation Methods"]
    Installation --> PyPI["PyPI Package"]
    Installation --> Source["Source Repository"]
    
    PyPI --> PipCommand["pip install rliable"]
    Source --> GitCommand["git clone & pip install ."]
    
    PipCommand --> SetupProcess["setup.py install"]
    GitCommand --> SetupProcess
    
    SetupProcess --> Dependencies["Install Dependencies"]
    Dependencies --> Verification["Import Verification"]
```

Sources: [setup.py:42-84]()

## Dependencies

`rliable` requires several Python packages that are automatically installed during setup:

| Package | Version Requirement | Purpose |
|---------|---------------------|---------|
| arch | >= 5.3.1, < 8.0 | Bootstrap implementation for time-series analysis |
| scipy | >= 1.7.0 | Scientific computing and statistical functions |
| numpy | >= 1.16.4 | Numerical operations and array manipulations |
| seaborn | >= 0.11.2 | Statistical data visualization |
| pandas | >= 1.0 | Data manipulation and analysis |
| absl-py | >= 0.9.0 | Google's Python utilities for flags, logging |

```mermaid
flowchart LR
    subgraph "rliable Package Dependencies"
        rliable["rliable Package"] --> StatLibs["Statistical Libraries"]
        rliable --> DataViz["Data & Visualization"]
        rliable --> Utils["Utility Libraries"]
        
        StatLibs --> arch["arch\n(Bootstrap implementation)"]
        StatLibs --> scipy["scipy\n(Statistical functions)"]
        StatLibs --> numpy["numpy\n(Array operations)"]
        
        DataViz --> seaborn["seaborn\n(Plot styling)"]
        DataViz --> pandas["pandas\n(Data frames)"]
        
        Utils --> absl["absl-py\n(Logging & flags)"]
    end
    
    arch --> Bootstrap["library.stratified_bootstrap()"]
    scipy --> Intervals["library.get_interval_estimates()"]
    numpy --> Arrays["Array operations in metrics.py"]
    
    seaborn --> Plots["plot_utils visualization functions"]
    pandas --> DataFrames["Data handling in plot_utils.py"]
```

Sources: [setup.py:29-36]()

## Python Compatibility

`rliable` supports Python 3.5 through 3.8 as specified in the package configuration:

```mermaid
flowchart LR
    subgraph "Python Version Support"
        Python["Python Requirements"] --> PY35["Python 3.5"]
        Python --> PY36["Python 3.6"]
        Python --> PY37["Python 3.7"]
        Python --> PY38["Python 3.8"]
    end
```

Sources: [setup.py:59-64]()

## Package Structure

After installation, the `rliable` package provides the following key modules:

```mermaid
flowchart TD
    subgraph "rliable Package Structure"
        rliable["rliable Package"] --> library["library.py\n(Core statistical methods)"]
        rliable --> metrics["metrics.py\n(Aggregate metrics)"]
        rliable --> plot_utils["plot_utils.py\n(Visualization)"]
        
        library --> bootstrap["stratified_bootstrap()\nBootstrap resampling"]
        library --> independentBootstrap["stratified_independent_bootstrap()\nIndependent bootstrap"]
        library --> intervals["get_interval_estimates()\nConfidence intervals"]
        library --> profiles["create_performance_profile()\nPerformance distributions"]
        
        metrics --> iqm["aggregate_iqm()\nInterquartile Mean"]
        metrics --> mean["aggregate_mean()\nMean metrics"]
        metrics --> median["aggregate_median()\nMedian metrics"]
        metrics --> optGap["aggregate_optimality_gap()\nGap metrics"]
        
        plot_utils --> perfPlots["plot_performance_profiles()\nScore distributions"]
        plot_utils --> intervalPlots["plot_interval_estimates()\nMetric comparisons"]
        plot_utils --> efficiencyPlots["plot_sample_efficiency_curve()\nLearning curves"]
    end
```

## Verification

To verify successful installation, import the package in Python:

```python
import rliable

# For more detailed verification, check key modules
from rliable import library
from rliable import metrics
from rliable import plot_utils

# Verify key functions are available
print([f for f in dir(library) if not f.startswith('_')])
```

If no errors occur, the installation was successful.

## Virtual Environment (Recommended)

To avoid dependency conflicts, it's recommended to use a virtual environment:

```bash
# Create virtual environment
python -m venv rliable_env

# Activate on Linux/Mac
source rliable_env/bin/activate

# Activate on Windows
rliable_env\Scripts\activate

# Install rliable
pip install rliable
```

## Troubleshooting

### Common Issues

1. **Dependency Conflicts**: Use a virtual environment as described above.

2. **Installation Fails**: Verify Python version compatibility (3.5-3.8).
   ```bash
   python --version
   ```

3. **Import Errors**: Update pip before installation.
   ```bash
   pip install --upgrade pip
   ```

4. **Version Compatibility**: If you encounter issues with specific dependency versions, check the required versions in [setup.py:29-36]() and ensure they're correctly installed.

### Getting Support

For unresolved issues:
- Check existing [GitHub issues](https://github.com/google-research/rliable/issues)
- Open a new issue with details about your environment and the error encountered

Sources: [setup.py:79-81]()

---

