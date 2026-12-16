<!-- source: DeepWiki mcp.deepwiki.com · repo EpistasisLab/tpot · page 2 Installation & Setup · fetched 2026-11-19 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_package.yml](.github/workflows/publish_package.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tutorial/3_Feature_Set_Selector.ipynb](Tutorial/3_Feature_Set_Selector.ipynb)
- [setup.py](setup.py)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This guide provides comprehensive instructions for installing and setting up TPOT (Tree-based Pipeline Optimization Tool) on various platforms. It covers different installation methods, dependency management, and environment configuration. For information about how to use TPOT after installation, see [Basic Usage](#4).

## Prerequisites

Before installing TPOT, ensure your system meets the following requirements:

- **Python**: Version 3.10 or higher, but lower than 3.12 (compatibility with configspace)
- **Operating System**: Windows, macOS, or Linux
- **RAM**: Minimum 4GB recommended, more for larger datasets

Sources: [setup.py:16]()

## Installation Options Overview

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    
    Start --> Standard["Standard Installation"]
    Start --> Conda["Conda Environment"]
    Start --> Developer["Developer Installation"]
    
    Standard --> PipStandard["pip install TPOT"]
    
    Conda --> CreateEnv["Create Conda Environment"]
    CreateEnv --> ActivateEnv["Activate Environment"]
    ActivateEnv --> PipConda["pip install TPOT"]
    
    Developer --> Clone["Clone Repository"]
    Clone --> DevInstall["pip install -e /path/to/repo"]
    
    PipStandard --> Features{"Need Extra Features?"}
    PipConda --> Features
    
    Features -- "Yes" --> ExtraFeatures["pip install tpot[feature_name]"]
    Features -- "No" --> Complete["Installation Complete"]
    
    ExtraFeatures --> Complete
    DevInstall --> Complete
```

Sources: [README.md:63-139]()

## Standard Installation

The simplest way to install TPOT is using pip:

```
pip install TPOT
```

This will install TPOT and all its required dependencies.

### Dependencies

TPOT relies on several Python packages that will be automatically installed:

```mermaid
graph TD
    TPOT["TPOT"] --> Core["Core Dependencies"]
    TPOT --> Optional["Optional Dependencies"]
    
    Core --> NumPy["numpy==1.26.4"]
    Core --> SciPy["scipy>=1.3.1"]
    Core --> ScikitLearn["scikit-learn>=1.4.2,<1.6"]
    Core --> Pandas["pandas>=2.2.0"]
    Core --> Dask["dask>=2024.4.2"]
    Core --> DaskDistributed["distributed>=2024.4.2"]
    Core --> Optimization["optuna>=3.0.5"]
    Core --> ConfigSpace["configspace>=1.1.1"]
    Core --> ML["xgboost>=1.7.0\nlightgbm>=3.3.3"]
    Core --> Utils["update_checker>=0.16\ntqdm>=4.36.1\nstopit>=1.1.1\njoblib>=1.1.1"]
    
    Optional --> SkRebate["skrebate>=0.3.4"]
    Optional --> MDR["scikit-mdr>=0.4.4"]
    Optional --> SklearnEx["scikit-learn-intelex>=2023.2.1"]
    Optional --> AMLTK["amltk>=1.12.1"]
```

Sources: [setup.py:30-52](), [setup.py:53-58]()

## Installation with Conda Environment (Recommended)

Using a conda environment is recommended for isolating TPOT and its dependencies:

1. Create a new conda environment:
   ```
   conda create --name tpotenv python=3.10
   ```

2. Activate the environment:
   ```
   conda activate tpotenv
   ```

3. Install TPOT:
   ```
   pip install TPOT
   ```

Sources: [README.md:63-77]()

## Special Installation Cases

### Installation on M1 Mac or ARM-based CPUs

For M1 Mac or other ARM-based CPU users, you need to install the LightGBM package directly from conda before installing TPOT:

```
conda install --yes -c conda-forge 'lightgbm>=3.3.3'
pip install TPOT
```

This ensures you get the version of LightGBM that is compatible with your system architecture.

Sources: [README.md:105-113]()

### Installing Extra Features

TPOT offers additional optional features that can be installed using the following syntax:

```
pip install tpot[feature_name]
```

Available feature options:

| Feature Name | Description | Packages Added |
|--------------|-------------|----------------|
| skrebate | Relief-based feature selection algorithms | skrebate>=0.3.4 |
| mdr | Multifactor Dimensionality Reduction | scikit-mdr>=0.4.4 |
| sklearnex | Intel-optimized scikit-learn | scikit-learn-intelex>=2023.2.1 |
| amltk | AutoML Toolkit integration | amltk>=1.12.1 |

For example, to install TPOT with Intel-optimized scikit-learn extensions:

```
pip install tpot[sklearnex]
```

Note: These extensions may not be fully developed and tested on ARM-based CPUs, such as M1 Macs.

Sources: [setup.py:53-58](), [README.md:115-128]()

## Developer Installation

If you want to install the latest development version of TPOT or contribute to the project:

1. Clone the repository or download the source code:
   ```
   git clone https://github.com/EpistasisLab/tpot.git
   ```

2. Install in development mode:
   ```
   pip install -e /path/to/tpot
   ```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and have the changes reflected immediately.

Sources: [README.md:130-139]()

## Verifying Installation

After installation, you can verify that TPOT is working correctly by running a simple test:

```python
import tpot
print(tpot.__version__)

# Create a simple classifier
from tpot import TPOTClassifier
tpot_clf = TPOTClassifier(generations=2, population_size=5, verbosity=2, random_state=42)
```

If no errors occur, the installation is successful.

## TPOT Dependency Structure

```mermaid
graph TD
    User["User Code"] --> TPOT["TPOT Package"]
    
    TPOT --> Estimators["TPOTEstimator\nTPOTClassifier\nTPOTRegressor"]
    TPOT --> SearchSpaces["Search Spaces"]
    TPOT --> Config["Configuration Templates"]
    TPOT --> GA["Genetic Algorithm"]
    
    Estimators --> ScikitLearn["scikit-learn"]
    SearchSpaces --> Configspace["ConfigSpace"]
    GA --> DaskParallel["Dask Parallel Processing"]
    
    DaskParallel --> LocalParallel["Local Execution"]
    DaskParallel --> ClusterParallel["Cluster Execution"]
    
    ScikitLearn --> NumPySciPy["NumPy/SciPy"]
    ScikitLearn --> ML["ML Algorithms\n(XGBoost, LightGBM)"]
    
    subgraph "External Dependencies"
        NumPySciPy
        ML
        Configspace
    end
```

Sources: [setup.py:30-52]()

## Common Installation Issues

### Package Conflicts

If you encounter dependency conflicts, try installing TPOT in a fresh virtual environment:

```
python -m venv tpot_env
source tpot_env/bin/activate  # On Windows: tpot_env\Scripts\activate
pip install TPOT
```

### LightGBM Installation Issues on Mac

If you're having trouble with LightGBM on macOS, ensure you have the required compilers:

```
brew install cmake libomp
```

Then install LightGBM separately before installing TPOT:

```
pip install lightgbm
pip install TPOT
```

### Intel Extension (sklearnex) Compatibility

The Intel extension for scikit-learn may not be compatible with all versions of Python or all hardware. If you encounter issues, try the standard installation without this extension:

```
pip install TPOT
```

## Licensing

TPOT is licensed under the GNU Lesser General Public License version 3 (LGPLv3). By installing and using TPOT, you agree to the terms of this license.

Sources: [LICENSE:1-166](), [README.md:39-56]()

## Next Steps

After successfully installing TPOT, you can:

- Read the [Basic Usage](#4) guide to learn how to use TPOT
- Explore the [Core Concepts](#3) to understand how TPOT works
- Check out the [Advanced Features](#5) for more complex use cases

The full documentation is available at the [TPOT documentation website](https://epistasislab.github.io/tpot/).

---

