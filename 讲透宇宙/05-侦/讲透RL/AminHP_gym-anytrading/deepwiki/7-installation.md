<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 7 Installation · fetched 2026-12-07 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing the gym-anytrading package, a collection of environments for reinforcement learning-based trading algorithms built on the Gymnasium framework. For an overview of the package and its core architecture, see [Overview](#1) and [Core Architecture](#2).

## Prerequisites

Before installing gym-anytrading, ensure you have:

1. Python 3.6 or later installed
2. Pip package manager
3. (Optional) A virtual environment for isolation

## Installation Methods

There are two primary methods to install the gym-anytrading package:

### Via Pip

The simplest way to install the package is directly from PyPI:

```bash
pip install gym-anytrading
```

This will install the stable release version along with all required dependencies.

Sources: [README.md:14-16]()

### From Repository

For the latest development version or to contribute to the project, you can install directly from the repository:

```bash
git clone https://github.com/AminHP/gym-anytrading
cd gym-anytrading
pip install -e .
```

Alternatively, you can install directly from GitHub without cloning:

```bash
pip install --upgrade --no-deps --force-reinstall https://github.com/AminHP/gym-anytrading/archive/master.zip
```

Sources: [README.md:18-27]()

## Dependencies

The gym-anytrading package has the following dependencies, which will be automatically installed when using pip:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| gymnasium  | 0.29.1          | Base framework for reinforcement learning environments |
| numpy      | 1.16.4          | Numerical operations and data structures |
| pandas     | 0.24.2          | Data manipulation and analysis |
| matplotlib | 3.1.1           | Visualization of trading environments |

Sources: [setup.py:12-17]()

## Dependency Structure

The following diagram illustrates the dependency structure of gym-anytrading:

```mermaid
flowchart TD
    subgraph "gym-anytrading"
        A["gym_anytrading package"]
        B["Environments"]
        C["Datasets"]
        D["Utilities"]
    end
    
    subgraph "Dependencies"
        E["gymnasium >= 0.29.1"]
        F["numpy >= 1.16.4"]
        G["pandas >= 0.24.2"]
        H["matplotlib >= 3.1.1"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    B --> F
    B --> G
    B --> H
    
    C --> G
    D --> F
```

Sources: [setup.py:12-17]()

## Package Structure

This diagram shows the main components included in the gym-anytrading package and their relationships:

```mermaid
graph TD
    subgraph "gym_anytrading"
        A["__init__.py"]
        
        subgraph "envs"
            B["trading_env.py"]
            C["forex_env.py"]
            D["stocks_env.py"]
            E["__init__.py"]
        end
        
        subgraph "datasets"
            F["__init__.py"]
            G["data/*.csv"]
        end
    end
    
    A --> E
    E --> B
    E --> C
    E --> D
    B <-- "inherits" --> C
    B <-- "inherits" --> D
    A --> F
    F --> G
```

Sources: [setup.py:19-21]()

## Verifying Installation

To verify that gym-anytrading has been installed correctly, you can run the following Python code:

```python
import gymnasium as gym
import gym_anytrading

# Try to create an environment
env = gym.make('forex-v0')
# or
env = gym.make('stocks-v0')

# Print some information
print("Environment created successfully!")
print(f"Observation space: {env.observation_space}")
print(f"Action space: {env.action_space}")
```

If the code runs without errors, the installation is successful. For more detailed usage examples, see [Usage Examples](#6).

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, consider using a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install gym-anytrading
   ```

2. **ImportError**: If you get an ImportError when trying to use gym-anytrading, ensure all dependencies are correctly installed:
   ```bash
   pip install -U gymnasium numpy pandas matplotlib
   ```

3. **Version Incompatibility**: If you experience issues with newer versions of dependencies, you can install specific versions:
   ```bash
   pip install gymnasium==0.29.1 numpy==1.16.4 pandas==0.24.2 matplotlib==3.1.1
   ```

## Package Metadata

The package is maintained by AminHP (mdan.hagh@gmail.com) and distributed under the MIT license. The current version is 2.0.0.

Sources: [setup.py:3-11]()

---

