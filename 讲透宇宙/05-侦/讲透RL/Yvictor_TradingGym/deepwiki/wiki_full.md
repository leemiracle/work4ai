# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trading_env/__init__.py](trading_env/__init__.py)

</details>



This document provides an introduction to TradingGym, a reinforcement learning framework for trading simulation and backtesting. It covers the system's purpose, high-level architecture, and core concepts that form the foundation for using and understanding the framework.

For detailed installation instructions, see [Installation](#2.1). For hands-on examples and tutorials, see [Getting Started](#2) and [Examples and Use Cases](#8).

## What is TradingGym

TradingGym is a Python toolkit designed for training and backtesting reinforcement learning algorithms in financial trading environments. Inspired by OpenAI Gym, it provides a standardized interface for creating trading simulations where agents can learn to make buy, sell, or hold decisions based on market data.

The framework supports both training scenarios for developing trading algorithms and backtesting scenarios for evaluating their performance on historical data. Originally designed for tick-level market data, it also accommodates OHLC (Open, High, Low, Close) data formats.

Sources: [README.md:1-7]()

## System Architecture Overview

TradingGym follows a factory pattern architecture with an environment registry system that manages different trading environment implementations. The system is built around a central `make()` function that serves as the primary entry point for creating trading environments.

### Factory Pattern and Environment Registry

```mermaid
graph TB
    subgraph "Public Interface"
        make["trading_env.make()"]
        available_envs["available_envs()"]
    end
    
    subgraph "Environment Registry"
        registry["available_envs_module"]
        registry --> training_v0["training_v0"]
        registry --> training_v1["training_v1"] 
        registry --> backtest_v0["backtest_v0"]
        registry --> backtest_v1["backtest_v1"]
    end
    
    subgraph "Environment Creation"
        validation["Parameter Validation"]
        instantiation["Environment Instantiation"]
    end
    
    subgraph "Data Requirements"
        dataframe["pandas DataFrame"]
        serial_number["serial_number column"]
        deal_col["deal_col_name column"]
        features["feature_names columns"]
    end
    
    make --> validation
    make --> registry
    available_envs --> registry
    validation --> instantiation
    instantiation --> training_v1
    instantiation --> backtest_v1
    
    dataframe --> validation
    serial_number --> validation
    deal_col --> validation
    features --> validation
```

The `make()` function in [trading_env/__init__.py:8-26]() serves as the environment factory, accepting an `env_id` parameter to specify which environment type to create and validating all required parameters before instantiation.

Sources: [trading_env/__init__.py:1-27]()

### Core Environment Interface

```mermaid
sequenceDiagram
    participant User
    participant Factory as "trading_env.make"
    participant Environment as "Trading Environment"
    participant Agent
    
    User->>Factory: "make(env_id, obs_data_len, df, ...)"
    Factory->>Factory: "Validate parameters"
    Factory->>Environment: "Instantiate environment"
    Factory-->>User: "Return environment instance"
    
    User->>Environment: "reset()"
    Environment-->>User: "initial observation"
    
    loop Training/Trading Loop
        User->>Agent: "Get action for observation"
        Agent-->>User: "action (0=hold, 1=buy, 2=sell)"
        User->>Environment: "step(action)"
        Environment->>Environment: "Process action & update state"
        Environment-->>User: "(observation, reward, done, info)"
        
        opt Visualization
            User->>Environment: "render()"
        end
    end
```

All trading environments implement the standard reinforcement learning interface with `reset()`, `step()`, and `render()` methods, following the OpenAI Gym convention.

Sources: [README.md:32-45](), [trading_env/__init__.py:8-26]()

## Core Concepts

### Environment Types

TradingGym provides two main categories of environments:

| Environment Type | Purpose | Key Features |
|------------------|---------|--------------|
| **Training Environments** | Algorithm development and training | Episode-based learning, configurable observation windows |
| **Backtesting Environments** | Performance evaluation on historical data | Sequential data processing, transaction tracking |

The current implementations include `training_v0`, `training_v1`, `backtest_v0`, and `backtest_v1`, with version 1 environments being the recommended implementations.

### Action Space

All environments use a discrete action space with three possible actions:

- **Action 0**: Hold (do nothing)
- **Action 1**: Buy/Long (purchase one share)  
- **Action 2**: Sell/Short (sell one share)

### Data Requirements

Trading environments require market data as a pandas DataFrame with specific mandatory columns:

- `serial_number`: Identifies trading day boundaries for episode segmentation
- `deal_col_name` (configurable): Price column used for profit/loss calculations
- `feature_names` (configurable): Columns used as input features for observations

Sources: [trading_env/__init__.py:14-17](), [README.md:58-64]()

### Key Parameters

The `make()` function accepts several critical parameters that configure the trading environment:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `env_id` | Specifies environment type | `'training_v1'`, `'backtest_v1'` |
| `obs_data_len` | Length of observation window | `256` |
| `step_len` | Rolling window step size | `128` |
| `df` | Market data DataFrame | Historical price/volume data |
| `fee` | Transaction fee per trade | `0.1` |
| `max_position` | Maximum position size | `5` |
| `deal_col_name` | Price column for P&L calculation | `'Price'` |
| `feature_names` | Input feature columns | `['Price', 'Volume']` |

Sources: [trading_env/__init__.py:8-11](), [README.md:47-64]()

## Data Flow and Processing

```mermaid
flowchart TD
    subgraph "Data Input"
        raw_data["Historical Market Data"]
        dataframe["pandas DataFrame"]
    end
    
    subgraph "Environment Factory"
        make_func["trading_env.make()"]
        validation["Parameter Validation"]
        env_selection["Environment Selection"]
    end
    
    subgraph "Environment Processing"
        obs_window["Observation Window"]
        feature_extraction["Feature Extraction"]
        state_management["State Management"]
    end
    
    subgraph "Agent Interface"
        observations["Observations"]
        actions["Actions (0,1,2)"]
        rewards["Rewards"]
        info["Transaction Info"]
    end
    
    raw_data --> dataframe
    dataframe --> make_func
    make_func --> validation
    validation --> env_selection
    env_selection --> obs_window
    obs_window --> feature_extraction
    feature_extraction --> state_management
    
    state_management --> observations
    observations --> actions
    actions --> state_management
    state_management --> rewards
    state_management --> info
```

The system processes historical market data through configurable observation windows and feature extraction pipelines, providing structured observations to reinforcement learning agents while tracking positions, rewards, and transaction details.

Sources: [README.md:47-64](), [trading_env/__init__.py:8-26]()

## Integration with External Systems

TradingGym is designed to integrate with:

- **Machine Learning Frameworks**: Compatible with TensorFlow, PyTorch, and other RL libraries
- **Data Sources**: Supports HDF5 files, CSV files, and pandas DataFrames
- **Visualization Tools**: Built-in matplotlib rendering for trade visualization
- **Backtesting Workflows**: Seamless transition from training to backtesting environments

The modular architecture allows for easy extension to support additional data sources, environment types, and integration patterns.

Sources: [README.md:1-337]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/__init__.py](trading_env/__init__.py)
- [trading_env/envs/__init__.py](trading_env/envs/__init__.py)

</details>



This document explains the overall system architecture of TradingGym, focusing on the factory pattern implementation, environment registry system, and how different components interact to create trading environments. The architecture is designed around a central factory function that dynamically instantiates different environment types based on configuration parameters.

For detailed information about specific environment implementations, see [Training Environments](#4.1) and [Backtesting Environments](#4.2). For API usage details, see [trading_env.make()](#7.1).

## Factory Pattern Architecture

TradingGym implements a factory pattern centered around the `make()` function in [trading_env/__init__.py:8-26](). This function serves as the single entry point for creating all types of trading environments, abstracting the complexity of environment selection and instantiation.

```mermaid
graph TD
    User["User Code"]
    make_func["make()"]
    available_envs_func["available_envs()"]
    registry["available_envs_module"]
    
    subgraph "Environment Modules"
        training_v0["training_v0"]
        training_v1["training_v1"] 
        backtest_v0["backtest_v0"]
        backtest_v1["backtest_v1"]
    end
    
    User --> make_func
    make_func --> available_envs_func
    available_envs_func --> registry
    registry --> training_v0
    registry --> training_v1
    registry --> backtest_v0
    registry --> backtest_v1
    
    make_func --> training_v0
    make_func --> training_v1
    make_func --> backtest_v0
    make_func --> backtest_v1
```

**Factory Function Interface**

The `make()` function accepts the following core parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_id` | str | Identifies which environment type to create |
| `obs_data_len` | int | Length of observation window |
| `step_len` | int | Number of steps per episode |
| `df` | DataFrame | Market data with required columns |
| `fee` | float | Transaction fee rate |
| `deal_col_name` | str | Column name for price calculations |
| `feature_names` | list | List of feature column names |

The function performs validation on required DataFrame columns and feature names before instantiating the requested environment type.

**Sources:** [trading_env/__init__.py:8-26]()

## Environment Registry System

The environment registry is implemented through a simple but effective module-based approach. The `available_envs_module` list in [trading_env/envs/__init__.py:6]() contains references to all available environment modules.

```mermaid
graph LR
    subgraph "Registry Module"
        init_file["envs/__init__.py"]
        available_envs_module["available_envs_module"]
    end
    
    subgraph "Environment Imports"
        import_v0["from . import training_v0"]
        import_v1["from . import training_v1"] 
        import_b0["from . import backtest_v0"]
        import_b1["from . import backtest_v1"]
    end
    
    subgraph "Module References"
        mod_v0["training_v0"]
        mod_v1["training_v1"]
        mod_b0["backtest_v0"] 
        mod_b1["backtest_v1"]
    end
    
    init_file --> import_v0
    init_file --> import_v1
    init_file --> import_b0
    init_file --> import_b1
    
    import_v0 --> mod_v0
    import_v1 --> mod_v1
    import_b0 --> mod_b0
    import_b1 --> mod_b1
    
    available_envs_module --> mod_v0
    available_envs_module --> mod_v1
    available_envs_module --> mod_b0
    available_envs_module --> mod_b1
```

**Registry Lookup Process**

1. `available_envs()` extracts module names from `available_envs_module` [trading_env/__init__.py:3-6]()
2. `make()` validates the requested `env_id` against available environments [trading_env/__init__.py:12-13]()
3. Environment index lookup retrieves the correct module [trading_env/__init__.py:19]()
4. The module's `trading_env` class is instantiated with provided parameters [trading_env/__init__.py:20-25]()

**Sources:** [trading_env/envs/__init__.py:1-6](), [trading_env/__init__.py:3-6](), [trading_env/__init__.py:19]()

## Component Interaction Flow

The following diagram illustrates how components interact during environment creation and usage:

```mermaid
sequenceDiagram
    participant User
    participant make_func as "make()"
    participant available_envs_func as "available_envs()"
    participant registry as "available_envs_module"
    participant env_module as "Environment Module"
    participant trading_env as "trading_env Class"
    
    User->>make_func: "make(env_id, obs_data_len, df, ...)"
    make_func->>available_envs_func: "available_envs()"
    available_envs_func->>registry: "Extract module names"
    registry-->>available_envs_func: "List of env names"
    available_envs_func-->>make_func: "Available environments"
    
    make_func->>make_func: "Validate env_id, df columns, features"
    make_func->>registry: "Get module by env_id index"
    registry-->>make_func: "Environment module reference"
    make_func->>env_module: "Access trading_env class"
    env_module-->>make_func: "trading_env class"
    make_func->>trading_env: "Instantiate with parameters"
    trading_env-->>make_func: "Environment instance"
    make_func-->>User: "Configured environment"
```

**Data Validation Pipeline**

The `make()` function implements several validation steps:

1. **Environment ID Validation**: Ensures `env_id` exists in available environments [trading_env/__init__.py:13]()
2. **Deal Column Validation**: Verifies `deal_col_name` exists in DataFrame [trading_env/__init__.py:14]()
3. **Serial Number Validation**: Confirms `serial_number` column presence [trading_env/__init__.py:15]()
4. **Feature Validation**: Checks all `feature_names` exist in DataFrame [trading_env/__init__.py:16-17]()

**Sources:** [trading_env/__init__.py:8-26]()

## Module Organization Structure

TradingGym follows a hierarchical module structure that separates concerns and enables easy extensibility:

| Module Path | Purpose | Key Components |
|-------------|---------|----------------|
| `trading_env/__init__.py` | Public API and factory functions | `make()`, `available_envs()` |
| `trading_env/envs/__init__.py` | Environment registry | `available_envs_module` list |
| `trading_env/envs/training_v0.py` | Basic training environment | `trading_env` class |
| `trading_env/envs/training_v1.py` | Advanced training environment | `trading_env` class |
| `trading_env/envs/backtest_v0.py` | Basic backtesting environment | `trading_env` class |
| `trading_env/envs/backtest_v1.py` | Advanced backtesting environment | `trading_env` class |

**Extension Points**

The architecture supports easy extension through:
- **Adding new environments**: Import new modules in [trading_env/envs/__init__.py]() and add to `available_envs_module`
- **Environment versioning**: Follow the `{type}_v{number}` naming convention
- **Parameter flexibility**: The `*args, **kwargs` pattern in `make()` allows environment-specific parameters

**Sources:** [trading_env/__init__.py:8-26](), [trading_env/envs/__init__.py:1-6]()

## Design Principles

The architecture implements several key design principles:

**Separation of Concerns**: The factory pattern separates environment creation logic from environment implementation details.

**Registry Pattern**: The module-based registry enables dynamic environment discovery without hard-coded references.

**Validation at Boundaries**: Input validation occurs at the factory level, ensuring all environments receive valid data.

**Extensibility**: New environment types can be added without modifying existing code, following the Open/Closed Principle.

**Consistent Interface**: All environment modules must implement a `trading_env` class with consistent constructor parameters.

**Sources:** [trading_env/__init__.py:8-26](), [trading_env/envs/__init__.py:1-6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [trading_env/test/__main__.py](trading_env/test/__main__.py)

</details>



This document guides you through installing TradingGym and creating your first reinforcement learning trading environment. You'll learn how to set up the basic dependencies, load market data, create a trading environment, and run your first trading simulation.

For detailed information about the different types of environments available, see [Environment Types](#4). For comprehensive API documentation, see [API Reference](#7).

## Installation Process

TradingGym can be installed directly from the source repository. The installation process involves cloning the repository and installing the package along with its dependencies.

### Installation Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to Directory"]
    B --> C["Run setup.py install"]
    C --> D["Dependencies Installed"]
    
    D --> E["pandas"]
    D --> F["numpy"] 
    D --> G["matplotlib"]
    D --> H["colour"]
    
    E --> I["trading_env Package Ready"]
    F --> I
    G --> I  
    H --> I
    
    I --> J["Import trading_env"]
    J --> K["Ready to Create Environments"]
```

### Installation Commands

```bash
git clone https://github.com/Yvictor/TradingGym.git
cd TradingGym
python setup.py install
```

The `setup.py` file defines the core dependencies that will be automatically installed:

| Dependency | Purpose |
|------------|---------|
| `pandas` | Market data manipulation and DataFrame operations |
| `numpy` | Numerical computations and array operations |
| `matplotlib` | Rendering trading charts and visualizations |
| `colour` | Color management for visualization components |

Sources: [setup.py:9-12](), [README.md:9-14]()

## Basic Usage Workflow

The core workflow involves importing the `trading_env` module, preparing market data, creating an environment instance, and interacting with it through the standard reinforcement learning interface.

### Environment Creation and Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant trading_env as "trading_env.make()"
    participant Environment as "TradingEnvironment"
    participant Data as "pandas.DataFrame"
    
    User->>Data: "Load market data (CSV/HDF5)"
    User->>trading_env: "make(env_id='training_v1', df=data, ...)"
    trading_env->>Environment: "Create environment instance"
    trading_env-->>User: "Return env object"
    
    User->>Environment: "reset()"
    Environment-->>User: "initial_observation"
    
    loop "Trading Steps"
        User->>Environment: "step(action)"
        Environment->>Environment: "Process action, update position"
        Environment->>Environment: "Calculate rewards"
        Environment-->>User: "(observation, reward, done, info)"
        
        alt "Visualization"
            User->>Environment: "render()"
            Environment-->>User: "Display trading chart"
        end
    end
```

Sources: [README.md:17-46](), [trading_env/test/__main__.py:9-28]()

## Your First Trading Environment

Here's a complete example that demonstrates the essential steps to create and use a trading environment:

### Data Preparation

First, load your market data into a pandas DataFrame. TradingGym expects specific column formats:

```python
import pandas as pd
import trading_env
import numpy as np

# Load market data (CSV or HDF5 format)
df = pd.read_csv('trading_env/test/data/SGXTWsample.csv', 
                 index_col=0, parse_dates=['datetime'])
```

The DataFrame should contain these essential columns:
- `datetime`: Timestamp for each data point
- `Price`: Primary price column for reward calculations  
- `Volume`: Trading volume
- Market microstructure data: `Ask_price`, `Bid_price`, `Ask_deal_vol`, `Bid_deal_vol`
- Additional features: `Bid/Ask_deal`, `Updown`

### Environment Configuration

Create a trading environment using the `trading_env.make()` factory function:

```python
env = trading_env.make(
    env_id='training_v1',           # Environment type
    obs_data_len=256,               # Observation window length
    step_len=128,                   # Step size for rolling window
    df=df,                          # Market data DataFrame
    fee=0.1,                        # Transaction fee per trade
    max_position=5,                 # Maximum position size
    deal_col_name='Price',          # Column for reward calculation
    feature_names=['Price', 'Volume',   # Features for observations
                   'Ask_price', 'Bid_price',
                   'Ask_deal_vol', 'Bid_deal_vol',
                   'Bid/Ask_deal', 'Updown'],
    fluc_div=100.0                  # Normalization factor (optional)
)
```

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_id` | str | Environment version ('training_v1', 'backtest_v1', etc.) |
| `obs_data_len` | int | Length of observation window (number of data points) |
| `step_len` | int | Rolling window step size |
| `df` | DataFrame | Market data with required columns |
| `fee` | float | Transaction fee charged per trade |
| `max_position` | int | Maximum allowed position size |
| `deal_col_name` | str | Column name used for reward calculations |
| `feature_names` | list | List of column names to include in observations |

### Running the Environment

Once created, interact with the environment using the standard RL interface:

```python
# Initialize the environment
obs = env.reset()

# Run trading steps
for i in range(500):
    # Choose action: 0=hold, 1=buy, 2=sell
    action = np.random.randint(3)  # Random action for demo
    
    # Take step in environment
    observation, reward, done, info = env.step(action)
    
    # Optional: render trading chart
    env.render()
    
    # Check if episode is complete
    if done:
        break

# Access transaction details
transaction_details = env.transaction_details
```

### Action Space and Rewards

The environment uses a discrete action space with three actions:

| Action | Value | Description |
|--------|-------|-------------|
| Hold | 0 | No position change |
| Buy | 1 | Increase position by 1 share |
| Sell | 2 | Decrease position by 1 share |

Rewards are calculated based on:
- **Fluctuating rewards**: Unrealized P&L from position changes
- **Realized rewards**: P&L from closing positions
- **Transaction fees**: Deducted from rewards when trading

Sources: [README.md:17-46](), [trading_env/test/__main__.py:9-28](), [README.md:99-101]()

## Environment State and Observations

The environment provides observations as numpy arrays containing the selected features over the specified observation window. Each observation represents a sliding window of historical market data.

### Observation Structure

```mermaid
flowchart LR
    subgraph "Market Data"
        A["DataFrame with all columns"]
    end
    
    subgraph "Feature Selection"
        B["feature_names filter"]
        C["Selected columns only"]
    end
    
    subgraph "Window Processing"
        D["obs_data_len window"]
        E["Rolling window of size obs_data_len"]
    end
    
    subgraph "Agent Observation"
        F["numpy array shape: (obs_data_len, num_features)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The observation array dimensions are:
- **Rows**: `obs_data_len` (time steps in the window)
- **Columns**: Number of features specified in `feature_names`

Sources: [README.md:47-48](), [README.md:58-64]()

## Next Steps

After completing this basic setup, you can:

1. **Explore different environment types**: See [Environment Types](#4) for training vs backtesting environments
2. **Implement your own agent**: Replace random actions with your trading strategy
3. **Analyze results**: Use the `transaction_details` DataFrame and `render()` method
4. **Work with your own data**: See [Working with Data](#6) for data requirements and preparation

For comprehensive examples including backtesting workflows and advanced usage patterns, see [Examples and Use Cases](#8).

Sources: [README.md:79-122](), [README.md:312-331]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [setup.py](setup.py)

</details>



This document covers the installation requirements, dependencies, and setup procedures for TradingGym. It provides step-by-step instructions to get the trading environment framework installed and ready for use.

For information about creating your first trading environment after installation, see [Quick Start Example](#2.2). For details about the overall system architecture, see [Architecture Overview](#1.1).

## System Requirements

TradingGym is a Python package that requires Python 3.6 or higher. The package is designed to work across platforms (Windows, macOS, Linux) and integrates with standard scientific Python libraries.

### Python Version Compatibility

| Python Version | Status |
|---------------|--------|
| 3.6+ | Supported |
| 3.5 and below | Not supported |

## Dependencies

TradingGym relies on several core Python packages for data manipulation, numerical computing, and visualization. The dependency structure is defined in [setup.py:9-12]().

```mermaid
graph TD
    TradingGym["trading_env package"]
    
    subgraph "Core Dependencies"
        pandas["pandas<br/>Data manipulation & analysis"]
        numpy["numpy<br/>Numerical computing"]
        matplotlib["matplotlib<br/>Plotting & visualization"]
        colour["colour<br/>Color management"]
    end
    
    TradingGym --> pandas
    TradingGym --> numpy
    TradingGym --> matplotlib
    TradingGym --> colour
    
    subgraph "Transitive Dependencies"
        pytz["pytz<br/>(via pandas)"]
        dateutil["python-dateutil<br/>(via pandas)"]
        setuptools_scm["setuptools-scm<br/>(via matplotlib)"]
    end
    
    pandas --> pytz
    pandas --> dateutil
    matplotlib --> setuptools_scm
```

**Dependency Installation Flow**

Sources: [setup.py:9-12]()

### Required Dependencies

| Package | Purpose | Minimum Version |
|---------|---------|----------------|
| `pandas` | DataFrame operations, time series data handling | Latest stable |
| `numpy` | Numerical arrays, mathematical operations | Latest stable |
| `matplotlib` | Environment rendering, trading visualization | Latest stable |
| `colour` | Color management for plotting | Latest stable |

Sources: [setup.py:9-12]()

## Installation Methods

### Method 1: Install from Source (Recommended)

Since TradingGym is currently in development version `0.0.1dev0`, installation from source is the primary method.

```mermaid
flowchart TD
    clone["git clone https://github.com/Yvictor/TradingGym"]
    navigate["cd TradingGym"]
    install["pip install -e ."]
    verify["python -c 'import trading_env'"]
    
    clone --> navigate
    navigate --> install
    install --> verify
    
    subgraph "setup.py execution"
        setuptools["setuptools.setup()"]
        find_packages["find_packages()"]
        install_deps["Install dependencies:<br/>pandas, numpy, matplotlib, colour"]
    end
    
    install --> setuptools
    setuptools --> find_packages
    setuptools --> install_deps
    install_deps --> verify
```

**Installation Command Sequence**

#### Prerequisites
Ensure you have Python 3.6+ and pip installed:
```bash
python --version
pip --version
```

#### Step-by-step Installation
1. **Clone the repository:**
   ```bash
   git clone https://github.com/Yvictor/TradingGym.git
   cd TradingGym
   ```

2. **Install in development mode:**
   ```bash
   pip install -e .
   ```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and see changes without reinstalling.

#### Alternative: Direct pip install
```bash
pip install git+https://github.com/Yvictor/TradingGym.git
```

Sources: [setup.py:1-13]()

### Method 2: Virtual Environment Setup (Recommended)

For isolation and dependency management:

```bash
# Create virtual environment
python -m venv trading_gym_env

# Activate virtual environment
# On Windows:
trading_gym_env\Scripts\activate
# On macOS/Linux:
source trading_gym_env/bin/activate

# Install TradingGym
pip install -e .
```

Sources: [.gitignore:82-83]()

## Package Structure and Installation Verification

After installation, the package structure follows the pattern defined by `setuptools.find_packages()`:

```mermaid
graph LR
    subgraph "Installed Package Structure"
        trading_env["trading_env/"]
        init_py["__init__.py<br/>Factory functions"]
        env_modules["Environment modules<br/>training_v0, training_v1, etc."]
    end
    
    subgraph "Installation Verification"
        import_test["import trading_env"]
        make_test["trading_env.make"]
        available_test["trading_env.available_envs()"]
    end
    
    trading_env --> init_py
    trading_env --> env_modules
    
    init_py --> import_test
    init_py --> make_test
    init_py --> available_test
```

**Package Installation Verification**

### Verification Steps

1. **Basic import test:**
   ```python
   import trading_env
   print("TradingGym installed successfully")
   ```

2. **Factory function test:**
   ```python
   import trading_env
   
   # Check available environments
   envs = trading_env.available_envs()
   print("Available environments:", envs)
   ```

3. **Dependency verification:**
   ```python
   import pandas as pd
   import numpy as np
   import matplotlib.pyplot as plt
   import colour
   print("All dependencies imported successfully")
   ```

Sources: [setup.py:8](), [setup.py:9-12]()

## Troubleshooting Common Installation Issues

### Issue: Missing Dependencies

**Symptom:** `ModuleNotFoundError` for pandas, numpy, matplotlib, or colour

**Solution:**
```bash
pip install pandas numpy matplotlib colour
```

### Issue: Python Version Incompatibility

**Symptom:** Installation fails with version-related errors

**Solution:** Verify Python version and upgrade if necessary:
```bash
python --version
# If < 3.6, upgrade Python
```

### Issue: Permission Errors

**Symptom:** Permission denied during installation

**Solution:** Use user installation or virtual environment:
```bash
pip install --user -e .
# OR use virtual environment (recommended)
```

### Issue: Git Clone Fails

**Symptom:** Cannot clone repository

**Solution:** 
1. Verify internet connection
2. Check Git installation: `git --version`
3. Try HTTPS clone: `git clone https://github.com/Yvictor/TradingGym.git`

## Development Installation

For contributors or advanced users who want to modify the codebase:

1. **Fork and clone your fork**
2. **Install development dependencies:**
   ```bash
   pip install -e .[dev]  # If dev dependencies are defined
   ```
3. **Run tests to verify installation:**
   ```bash
   python -m pytest  # If tests are available
   ```

The development version identifier `0.0.1dev0` indicates this is pre-release software under active development.

Sources: [setup.py:5]()

## Next Steps

After successful installation:
1. Try the [Quick Start Example](#2.2) to create your first trading environment
2. Explore [Working with Data](#6) to understand data requirements
3. Review [Environment Types](#4) to choose the right environment for your use case

Sources: [setup.py:1-13](), [.gitignore:1-90](), [LICENSE:1-22]()

---

# Page: Quick Start Example

# Quick Start Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trading_env/test/__main__.py](trading_env/test/__main__.py)

</details>



This page provides a hands-on walkthrough for creating and using your first TradingGym environment. You'll learn to load market data, create a trading environment, and run basic trading interactions to understand the system's core functionality.

For detailed API documentation, see [API Reference](#7). For information about different environment types and their specific use cases, see [Environment Types](#4).

## Data Preparation

TradingGym requires market data in a pandas DataFrame format with specific columns. The system supports both CSV and HDF5 data sources.

### Required Data Format

Your market data must include these essential columns:

| Column | Description |
|--------|-------------|
| `datetime` | Timestamp for each data point |
| `Price` (or your deal_col_name) | Price used for reward calculations |
| `serial_number` | Sequential numbering reset daily |

Additional feature columns depend on your trading strategy requirements.

### Loading Sample Data

```mermaid
flowchart TD
    CSV["SGXTWsample.csv"] --> PANDAS["pd.read_csv()"]
    HDF5["SGXTW.h5"] --> PANDAS2["pd.read_hdf()"]
    PANDAS --> DF["DataFrame with datetime index"]
    PANDAS2 --> DF
    DF --> VALIDATE["Data validation check"]
    VALIDATE --> ENV["trading_env.make()"]
```

The sample data follows this structure from [README.md:50-56]():

```
|index|datetime|bid|ask|price|volume|serial_number|dealin|
|-----|--------|---|---|-----|------|-------------|------|
|0|2010-05-25 08:45:00|7188.0|7188.0|7188.0|527.0|0.0|0.0|
|1|2010-05-25 08:45:00|7188.0|7189.0|7189.0|1.0|1.0|1.0|
```

Sources: [README.md:49-60](), [trading_env/test/__main__.py:9]()

## Creating Your First Environment

The `trading_env.make()` function serves as the main factory for creating trading environments. Here's how to create a basic training environment:

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "trading_env.make()"
    participant Registry as "available_envs"
    participant Env as "training_v1 instance"
    
    User->>Factory: "make(env_id='training_v1', df=data, ...)"
    Factory->>Registry: "lookup environment class"
    Registry-->>Factory: "return training_v1 class"
    Factory->>Env: "instantiate with parameters"
    Env-->>Factory: "configured environment"
    Factory-->>User: "ready trading environment"
```

### Key Parameters

The environment creation requires several important parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `env_id` | Specifies environment type | `'training_v1'` |
| `obs_data_len` | Observation window size | `256` |
| `step_len` | Data points to advance per step | `128` |
| `df` | Market data DataFrame | `loaded_dataframe` |
| `fee` | Transaction fee per trade | `0.1` |
| `max_position` | Maximum position size | `5` |
| `deal_col_name` | Price column for calculations | `'Price'` |
| `feature_names` | List of feature columns | `['Price', 'Volume']` |

### Example Environment Creation

From [README.md:25-30]():

```python
env = trading_env.make(env_id='training_v1', obs_data_len=256, step_len=128,
                       df=df, fee=0.1, max_position=5, deal_col_name='Price', 
                       feature_names=['Price', 'Volume', 
                                      'Ask_price','Bid_price', 
                                      'Ask_deal_vol','Bid_deal_vol',
                                      'Bid/Ask_deal', 'Updown'])
```

Sources: [README.md:25-30](), [trading_env/test/__main__.py:11-17]()

## Basic Training Loop

Once you have a trading environment, you can interact with it using the standard reinforcement learning interface.

### RL Interface Methods

```mermaid
stateDiagram-v2
    [*] --> Reset: "env.reset()"
    Reset --> Step: "env.step(action)"
    Step --> Render: "env.render() [optional]"
    Render --> Step: "continue episode"
    Step --> Done: "done=True"
    Done --> Reset: "start new episode"
    Done --> [*]: "training complete"
```

### Action Space

TradingGym uses a discrete action space with three possible actions:

| Action | Value | Description |
|--------|-------|-------------|
| Hold | `0` | Do nothing, maintain current position |
| Buy/Long | `1` | Buy one share, increase position |
| Sell/Short | `2` | Sell one share, decrease position |

### Complete Training Loop Example

From [README.md:32-45]():

```python
env.reset()
env.render()

state, reward, done, info = env.step(random.randrange(3))

# Random choice action and show transaction details
for i in range(500):
    print(i)
    state, reward, done, info = env.step(random.randrange(3))
    print(state, reward)
    env.render()
    if done:
        break
```

### Step Return Values

Each `env.step(action)` call returns a tuple:

| Return Value | Type | Description |
|--------------|------|-------------|
| `state` | numpy.ndarray | Current market observations |
| `reward` | float | Reward for the action taken |
| `done` | bool | Whether episode has terminated |
| `info` | dict | Additional debugging information |

Sources: [README.md:32-45](), [trading_env/test/__main__.py:19-27]()

## Understanding Results

### Transaction Details

After running your trading loop, you can access detailed transaction information:

```python
env.transaction_details
```

This returns a DataFrame containing:
- Transaction timestamps
- Buy/sell actions
- Prices and positions
- Rewards and cumulative returns

### Visualization

The `env.render()` method provides real-time visualization of:
- Price movements
- Trading positions
- Portfolio performance
- Transaction markers

### Reward Structure

TradingGym calculates rewards based on:
- **Fluctuating rewards**: Unrealized gains/losses from position changes
- **Realized rewards**: Actual profits/losses when positions are closed
- **Transaction fees**: Deducted from each trade

Sources: [README.md:45](), [README.md:66]()

## Complete Working Example

Here's a minimal working example that combines all the concepts:

```mermaid
flowchart TD
    START["Start"] --> LOAD["Load market data"]
    LOAD --> CREATE["Create environment with trading_env.make()"]
    CREATE --> RESET["env.reset()"]
    RESET --> LOOP["Trading loop"]
    
    subgraph LOOP["Trading Loop"]
        ACTION["Choose action (0,1,2)"]
        STEP["env.step(action)"]
        REWARD["Receive state, reward, done, info"]
        CHECK{"done?"}
    end
    
    ACTION --> STEP
    STEP --> REWARD
    REWARD --> CHECK
    CHECK -->|No| ACTION
    CHECK -->|Yes| RESULTS["Analyze transaction_details"]
    RESULTS --> END["End"]
```

This basic example from [trading_env/test/__main__.py:9-27]() demonstrates the complete workflow:

1. Load data using `pd.read_csv()`
2. Create environment with `trading_env.make()`
3. Reset environment to start episode
4. Run trading loop with random actions
5. Monitor rewards and episode completion

Sources: [trading_env/test/__main__.py:1-28](), [README.md:17-46]()

## Next Steps

Now that you understand the basic workflow:

- Explore different environment types in [Environment Types](#4)
- Learn about reward calculations in [Actions and Rewards](#3.3)  
- Understand data requirements in [Working with Data](#6)
- See advanced examples in [Examples and Use Cases](#8)
- Review the complete API in [API Reference](#7)

---

# Page: Core Trading Environment

# Core Trading Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/__init__.py](trading_env/__init__.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document covers the main trading environment implementation that forms the heart of the TradingGym framework. It focuses on the `trading_env` class and its core mechanisms for processing market data, managing positions, and providing a reinforcement learning interface.

For information about different environment types and their specific use cases, see [Environment Types](#4). For details on the factory system and environment registry, see [Architecture Overview](#1.1).

## Environment Class Structure

The core trading environment is implemented in the `trading_env` class located in [trading_env/envs/training_v1.py:12-384](). This class provides the standard reinforcement learning interface while managing complex trading logic internally.

```mermaid
classDiagram
    class trading_env {
        +__init__(env_id, obs_data_len, step_len, df, fee, max_position, deal_col_name, feature_names)
        +reset() observation
        +step(action) observation, reward, done, info
        +render(save=False)
        -_random_choice_section() df_section
        -_long(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_short(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_long_cover(current_price_mean, current_mkt_position)
        -_short_cover(current_price_mean, current_mkt_position)
        -_stayon(current_price_mean, current_mkt_position)
        -_gen_trade_color(ind) color_tuple
        -_plot_trading()
        
        +action_space: int
        +action_describe: dict
        +observation_space: ndarray
        +df: DataFrame
        +price: ndarray
        +obs_features: ndarray
        +posi_arr: ndarray
        +reward_arr: ndarray
        +transaction_details: DataFrame
    }
    
    class make_function {
        +make(env_id, obs_data_len, step_len, df, fee, deal_col_name, feature_names) trading_env
    }
    
    make_function --> trading_env : creates
```

**Sources:** [trading_env/envs/training_v1.py:12-384](), [trading_env/__init__.py:8-26]()

## Data Flow and Processing Pipeline

The trading environment processes market data through a structured pipeline that transforms raw DataFrame input into observations suitable for reinforcement learning agents.

```mermaid
flowchart TD
    subgraph "Input Processing"
        DF["pandas DataFrame<br/>with price, volume, datetime, serial_number"]
        SECTION["_random_choice_section()"]
        SAMPLE["df_sample<br/>single day segment"]
    end
    
    subgraph "Feature Extraction"
        PRICE["price array<br/>from deal_col_name"]
        OBS_FEAT["obs_features array<br/>from feature_names"]
        ARRAYS["Internal State Arrays<br/>posi_arr, reward_arr, etc."]
    end
    
    subgraph "Observation Window"
        WINDOW["step_st:step_st+obs_len<br/>sliding window"]
        OBS_STATE["obs_state"]
        OBS_POSI["obs_posi"]
        OBS_REWARD["obs_reward"]
        CONCAT["np.concatenate()<br/>if return_transaction=True"]
        OBS_RETURN["final observation"]
    end
    
    DF --> SECTION
    SECTION --> SAMPLE
    SAMPLE --> PRICE
    SAMPLE --> OBS_FEAT
    PRICE --> ARRAYS
    OBS_FEAT --> ARRAYS
    
    ARRAYS --> WINDOW
    WINDOW --> OBS_STATE
    WINDOW --> OBS_POSI
    WINDOW --> OBS_REWARD
    OBS_STATE --> CONCAT
    OBS_POSI --> CONCAT
    OBS_REWARD --> CONCAT
    CONCAT --> OBS_RETURN
```

The environment extracts features from specified columns using the `feature_names` parameter and maintains multiple parallel arrays tracking positions, rewards, and price information. The observation window slides forward by `step_len` positions on each step.

**Sources:** [trading_env/envs/training_v1.py:78-126](), [trading_env/envs/training_v1.py:185-269]()

## Action Space and Position Management

The trading environment implements a discrete action space with three possible actions, processed through a sophisticated position management system.

```mermaid
flowchart TD
    subgraph "Action Space"
        A0["Action 0<br/>'do nothing'"]
        A1["Action 1<br/>'long'"]
        A2["Action 2<br/>'short'"]
    end
    
    subgraph "Position State Checks"
        CURR_POS["current_mkt_position<br/>from posi_arr"]
        MAX_CHECK["position vs max_position"]
        SIGN_CHECK["position sign check"]
    end
    
    subgraph "Position Actions"
        LONG["_long()<br/>open/increase long position"]
        SHORT["_short()<br/>open/increase short position"]
        LONG_COVER["_long_cover()<br/>close long position"]
        SHORT_COVER["_short_cover()<br/>close short position"]
        STAYON["_stayon()<br/>maintain position"]
    end
    
    subgraph "State Updates"
        POSI_UPD["posi_arr update"]
        PRICE_MEAN["price_mean_arr update"]
        REWARD_UPD["reward_arr calculation"]
        VAR_UPD["posi_variation_arr update"]
        ENTRY_UPD["posi_entry_cover_arr update"]
    end
    
    A0 --> CURR_POS
    A1 --> CURR_POS
    A2 --> CURR_POS
    
    CURR_POS --> MAX_CHECK
    CURR_POS --> SIGN_CHECK
    
    A1 --> LONG
    A1 --> SHORT_COVER
    A2 --> SHORT
    A2 --> LONG_COVER
    A0 --> STAYON
    
    LONG --> POSI_UPD
    SHORT --> POSI_UPD
    LONG_COVER --> POSI_UPD
    SHORT_COVER --> POSI_UPD
    STAYON --> POSI_UPD
    
    POSI_UPD --> PRICE_MEAN
    POSI_UPD --> REWARD_UPD
    POSI_UPD --> VAR_UPD
    POSI_UPD --> ENTRY_UPD
```

The action processing logic implements several key rules:
- Actions are constrained by `max_position` limits
- Action 1 (long) on a short position triggers short covering
- Action 2 (short) on a long position triggers long covering
- Position entry vs. increase is tracked separately
- All position changes update multiple parallel tracking arrays

**Sources:** [trading_env/envs/training_v1.py:177-256](), [trading_env/envs/training_v1.py:129-176]()

## Reward Calculation System

The environment implements a dual reward system combining fluctuating (unrealized) and realized rewards with transaction fees.

| Reward Component | Description | Calculation |
|------------------|-------------|-------------|
| `reward_fluctuant_arr` | Unrealized P&L from position changes | `(price - price_mean) * position - abs(position) * fee` |
| `reward_makereal_arr` | Realized P&L flag | Set to 1 when positions are closed |
| `reward_arr` | Final reward | `reward_fluctuant * reward_makereal` |

```mermaid
flowchart TD
    subgraph "Price Tracking"
        CURR_PRICE["current price<br/>from price array"]
        PRICE_MEAN["price_mean_arr<br/>average entry price"]
        PRICE_DIFF["price - price_mean"]
    end
    
    subgraph "Position Tracking"
        POSITION["current position<br/>from posi_arr"]
        POS_SIGN["position direction<br/>long: +1, short: -1"]
    end
    
    subgraph "Reward Components"
        FLUC_CALC["fluctuant reward<br/>(price_diff * position) - (abs(position) * fee)"]
        REAL_FLAG["makereal flag<br/>1 when position closed"]
        FINAL_REWARD["final reward<br/>fluctuant * makereal"]
    end
    
    subgraph "Fee Application"
        FEE["transaction fee<br/>applied on all position changes"]
        FEE_CALC["fee * abs(position_change)"]
    end
    
    CURR_PRICE --> PRICE_DIFF
    PRICE_MEAN --> PRICE_DIFF
    PRICE_DIFF --> FLUC_CALC
    POSITION --> FLUC_CALC
    POS_SIGN --> FLUC_CALC
    
    FEE --> FEE_CALC
    FEE_CALC --> FLUC_CALC
    
    FLUC_CALC --> FINAL_REWARD
    REAL_FLAG --> FINAL_REWARD
```

The reward system tracks both unrealized profits (fluctuating rewards) and realized profits when positions are closed. Fees are deducted from all position changes, making the reward calculation realistic for trading scenarios.

**Sources:** [trading_env/envs/training_v1.py:93-96](), [trading_env/envs/training_v1.py:256-257](), [trading_env/envs/training_v1.py:161-171]()

## Episode Management and Termination

The environment manages episode boundaries based on data availability and provides comprehensive transaction details upon completion.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "trading_env"
    participant Data as "df_sample"
    
    Agent->>Env: "reset()"
    Env->>Env: "_random_choice_section()"
    Env->>Data: "select random day segment"
    Env->>Agent: "initial observation"
    
    loop "Episode Steps"
        Agent->>Env: "step(action)"
        Env->>Env: "check step_st + obs_len + step_len >= len(price)"
        
        alt "Episode Continues"
            Env->>Env: "process action"
            Env->>Env: "update observations"
            Env->>Agent: "obs, reward, False, info"
        else "Episode Done"
            Env->>Env: "force close all positions"
            Env->>Env: "create transaction_details DataFrame"
            Env->>Env: "join df_sample with transaction_details"
            Env->>Agent: "obs, reward, True, full_info"
        end
    end
```

When an episode terminates, the environment automatically closes all open positions and creates a comprehensive `transaction_details` DataFrame containing position history, price means, rewards, and other trading metadata.

**Sources:** [trading_env/envs/training_v1.py:206-228](), [trading_env/envs/training_v1.py:68-76]()

## Visualization and Rendering System

The environment provides a sophisticated matplotlib-based rendering system that visualizes price action, positions, rewards, and trading signals in real-time.

```mermaid
flowchart TD
    subgraph "Render Setup"
        RENDER_CALL["render()"]
        STYLE["matplotlib dark_background"]
        SUBPLOTS["3 subplot layout<br/>price, positions/rewards, features"]
    end
    
    subgraph "Plot Components"
        PRICE_PLOT["price line plot<br/>ax.plot()"]
        TRADE_SCATTER["trade entry/exit markers<br/>ax.scatter()"]
        OBS_BOX["observation window rectangle<br/>patches.Rectangle()"]
        REWARD_FILL["reward fill areas<br/>ax2.fill_between()"]
        POSI_FILL["position fill areas<br/>ax2.fill_between()"]
        FEAT_PLOT["feature plots<br/>ax3.plot()"]
    end
    
    subgraph "Color System"
        TRADE_COLORS["_gen_trade_color()<br/>entry vs cover colors"]
        FEAT_COLORS["feature color gradient<br/>yellow to cyan"]
        REWARD_COLORS["positive/negative reward colors"]
    end
    
    RENDER_CALL --> STYLE
    STYLE --> SUBPLOTS
    SUBPLOTS --> PRICE_PLOT
    SUBPLOTS --> TRADE_SCATTER
    SUBPLOTS --> OBS_BOX
    SUBPLOTS --> REWARD_FILL
    SUBPLOTS --> POSI_FILL
    SUBPLOTS --> FEAT_PLOT
    
    TRADE_SCATTER --> TRADE_COLORS
    FEAT_PLOT --> FEAT_COLORS
    REWARD_FILL --> REWARD_COLORS
```

The rendering system uses a three-panel layout displaying price action with trade markers, position/reward overlays, and feature visualizations. The system supports both interactive display and file saving for analysis.

**Sources:** [trading_env/envs/training_v1.py:333-382](), [trading_env/envs/training_v1.py:284-331](), [trading_env/envs/training_v1.py:273-283]()

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document covers the standard reinforcement learning interface provided by TradingGym environments. It explains the core methods (`reset()`, `step()`, `render()`) that agents use to interact with trading environments, their parameters, return values, and expected usage patterns.

For details about observation structure and market data processing, see [Market Data and Observations](#3.2). For information about action spaces and reward calculation, see [Actions and Rewards](#3.3). For specifics about different environment versions, see [Training Environments](#4.1).

## Standard RL Interface Methods

TradingGym implements the standard reinforcement learning environment interface with three primary methods that agents interact with during training and evaluation.

### Method Overview

| Method | Purpose | Returns | Required Parameters |
|--------|---------|---------|-------------------|
| `reset()` | Initialize new episode | Initial observation | None |
| `step(action)` | Execute action, advance environment | `(observation, reward, done, info)` | `action`: int (0, 1, or 2) |
| `render(save)` | Visualize current state | None | `save`: bool (optional) |

**Environment Interface Lifecycle**
```mermaid
sequenceDiagram
    participant Agent
    participant Env as "trading_env"
    participant Data as "Market Data"
    
    Note over Agent,Data: Episode Initialization
    Agent->>Env: "reset()"
    Env->>Data: "_random_choice_section()"
    Data-->>Env: "df_sample"
    Env->>Env: "Initialize arrays and state"
    Env-->>Agent: "obs_return (initial observation)"
    
    Note over Agent,Data: Episode Loop
    loop Until done=True
        Agent->>Env: "step(action)"
        Env->>Env: "Process action logic"
        Env->>Env: "Update positions and rewards"
        Env->>Env: "Calculate new observation"
        Env-->>Agent: "(obs_return, reward, done, info)"
        
        opt Visualization
            Agent->>Env: "render(save=False)"
            Env->>Env: "_plot_trading()"
            Env-->>Agent: "Display plots"
        end
    end
```

Sources: [trading_env/envs/training_v1.py:78-126](), [trading_env/envs/training_v1.py:177-271](), [trading_env/envs/training_v1.py:333-381]()

## reset() Method

The `reset()` method initializes a new trading episode by selecting a random data segment and resetting all internal state arrays.

**Method Signature**
```python
def reset(self) -> np.ndarray
```

**Return Value**
- `obs_return`: NumPy array containing the initial observation window

**Key Operations**
1. Selects random data segment via `_random_choice_section()`
2. Initializes position tracking arrays (`posi_arr`, `posi_variation_arr`, `posi_entry_cover_arr`)
3. Sets up price and reward calculation arrays
4. Creates initial observation window of length `obs_data_len`
5. Returns formatted observation based on `return_transaction` flag

**Code Entity Mapping for reset()**
```mermaid
flowchart TD
    reset["reset()"] --> random["_random_choice_section()"]
    reset --> init_arrays["Initialize State Arrays"]
    reset --> obs_window["Create Observation Window"]
    
    random --> df_sample["self.df_sample"]
    
    init_arrays --> posi_arr["self.posi_arr"]
    init_arrays --> posi_var["self.posi_variation_arr"] 
    init_arrays --> entry_cover["self.posi_entry_cover_arr"]
    init_arrays --> price_mean["self.price_mean_arr"]
    init_arrays --> reward_arrays["Reward Arrays"]
    
    obs_window --> obs_state["self.obs_state"]
    obs_window --> obs_features["self.obs_features"]
    obs_window --> obs_return["self.obs_return"]
    
    obs_return --> agent_observation["Return to Agent"]
```

Sources: [trading_env/envs/training_v1.py:78-126](), [trading_env/envs/training_v1.py:68-76]()

## step(action) Method

The `step()` method processes an agent's action, updates the environment state, and returns the next observation along with reward and termination information.

**Method Signature**
```python
def step(self, action: int) -> tuple[np.ndarray, float, bool, dict]
```

**Parameters**
- `action`: Integer action (0=hold, 1=long/buy, 2=short/sell)

**Return Values**
- `obs_return`: Next observation array
- `reward`: Sum of rewards for the current observation window (`obs_reward.sum()`)
- `done`: Boolean indicating episode termination
- `info`: Transaction details DataFrame (when episode ends)

**Action Processing Logic**
```mermaid
graph TD
    step_input["step(action)"] --> current_state["Extract Current State"]
    current_state --> action_logic["Action Processing Logic"]
    
    action_logic --> hold["action == 0<br/>Hold Position"]
    action_logic --> long["action == 1<br/>Long/Buy"]
    action_logic --> short["action == 2<br/>Short/Sell"]
    
    long --> long_conditions{{"Position Conditions"}}
    long_conditions -->|"current_mkt_position >= 0<br/>and < max_position"| long_action["_long()"]
    long_conditions -->|"current_mkt_position < 0"| short_cover["_short_cover()"]
    long_conditions -->|"current_mkt_position == max_position"| force_hold["Force Hold"]
    
    short --> short_conditions{{"Position Conditions"}}
    short_conditions -->|"current_mkt_position <= 0<br/>and > -max_position"| short_action["_short()"]
    short_conditions -->|"current_mkt_position > 0"| long_cover["_long_cover()"]
    short_conditions -->|"current_mkt_position == -max_position"| force_hold
    
    hold --> stayon["_stayon()"]
    
    long_action --> update_state["Update State Arrays"]
    short_action --> update_state
    short_cover --> update_state
    long_cover --> update_state
    stayon --> update_state
    force_hold --> update_state
    
    update_state --> check_done["Check Episode Done"]
    check_done --> return_values["Return (obs, reward, done, info)"]
```

**Episode Termination**
Episodes terminate when `step_st + obs_len + step_len >= len(price)`, automatically closing any open positions and generating transaction details.

Sources: [trading_env/envs/training_v1.py:177-271](), [trading_env/envs/training_v1.py:129-176](), [trading_env/envs/training_v1.py:206-228]()

## render(save) Method

The `render()` method provides real-time visualization of trading activity, market data, and agent performance using matplotlib.

**Method Signature**
```python
def render(self, save: bool = False) -> None
```

**Parameters**
- `save`: Optional boolean to save plots as PNG files in `fig/` directory

**Visualization Components**
1. **Price Chart** (`ax`): Market price with trade markers and observation window
2. **Position & Rewards** (`ax2`): Position sizes, fluctuating rewards, and cumulative PnL
3. **Features** (`ax3`): Technical indicators and feature values

**Rendering State Management**
```mermaid
stateDiagram-v2
    [*] --> render_off : "render_on = 0"
    render_off --> first_render : "render() called"
    first_render --> setup_plots : "Initialize matplotlib"
    setup_plots --> render_on : "render_on = 1"
    
    render_on --> update_plots : "render() called again"
    update_plots --> cleanup : "Remove old plot elements"
    cleanup --> redraw : "_plot_trading()"
    redraw --> render_on : "Update display"
    
    render_on --> save_fig : "save=True"
    save_fig --> render_on : "Save PNG file"
```

**Plot Elements Generated**
- Price line with color coding
- Trade markers (triangles for buy/long, inverted triangles for sell/short)
- Observation window highlighting 
- Position size areas (positive/negative)
- Reward accumulation curves
- Feature overlay plots

Sources: [trading_env/envs/training_v1.py:333-381](), [trading_env/envs/training_v1.py:284-331](), [trading_env/envs/training_v1.py:273-283]()

## Interface Implementation Details

The `trading_env` class in `training_v1.py` implements these interface methods with specific architectural choices:

**Key Instance Variables**
- `action_space`: Integer value 3 (representing 3 discrete actions)
- `observation_space`: Array shape `[obs_len * feature_len]`
- `step_len`: Number of time steps to advance per `step()` call
- `obs_len`: Length of observation window (lookback period)
- `return_transaction`: Flag controlling observation format complexity

**State Tracking Arrays**
- `posi_arr`: Market position at each time step
- `posi_variation_arr`: Position changes 
- `posi_entry_cover_arr`: Entry/exit action types
- `price_mean_arr`: Average entry prices
- `reward_fluctuant_arr`: Unrealized PnL
- `reward_makereal_arr`: Realized PnL flags
- `reward_arr`: Combined reward calculations

Sources: [trading_env/envs/training_v1.py:12-67](), [trading_env/envs/training_v1.py:86-96]()

---

# Page: Market Data and Observations

# Market Data and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/SGXTWsample.h5](dataset/SGXTWsample.h5)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document explains how TradingGym processes market data and constructs observations for reinforcement learning agents. It covers data requirements, feature extraction, observation windows, and the data flow pipeline that transforms raw market data into structured observations that agents can consume.

For information about how these observations are used in action processing and reward calculation, see [Actions and Rewards](#3.3). For details about environment initialization and the overall interface, see [Environment Interface](#3.1).

## Data Requirements and Format

TradingGym expects market data as a pandas DataFrame with specific required columns and structure. The data must be properly formatted with datetime indexing and sequential numbering for daily sessions.

### Required DataFrame Columns

| Column | Type | Purpose |
|--------|------|---------|
| `price` (or custom `deal_col_name`) | float | Price data used for reward calculations |
| `datetime` | datetime | Timestamp for each data point |
| `serial_number` | int | Sequential number that resets to 0 at the start of each trading day |
| Feature columns | float | Additional market data columns specified in `feature_names` |

The `serial_number` column is crucial for the environment's ability to segment data by trading days and randomly select training episodes from different dates.

```mermaid
graph TD
    subgraph "Raw Market Data"
        CSV["CSV/HDF5 Files"]
        COLS["Required Columns:<br/>- price<br/>- datetime<br/>- serial_number<br/>- feature columns"]
    end
    
    subgraph "DataFrame Processing"
        DF["pandas DataFrame"]
        VALIDATE["Data Validation"]
        INDEX["datetime indexing"]
    end
    
    subgraph "Daily Segmentation"
        SERIAL["serial_number column"]
        DAYS["Daily segments"]
        BEGIN_FS["begin_fs: serial_number==0"]
    end
    
    CSV --> DF
    COLS --> VALIDATE
    DF --> VALIDATE
    VALIDATE --> INDEX
    INDEX --> SERIAL
    SERIAL --> DAYS
    DAYS --> BEGIN_FS
    
    style DF fill:#e3f2fd
    style SERIAL fill:#f3e5f5
    style BEGIN_FS fill:#e8f5e8
```

**Data Format Requirements**
*Sources: [trading_env/envs/training_v1.py:13-66]()*

## Observation Window Mechanics

The observation system uses a sliding window approach controlled by the `obs_data_len` parameter. This creates a fixed-size window of historical data that moves forward with each environment step.

### Window Parameters

- `obs_data_len`: Size of the observation window (number of time steps)
- `step_len`: Number of time steps the window advances with each `step()` call
- `feature_names`: List of column names to include in observations

```mermaid
graph LR
    subgraph "Sliding Window Process"
        T0["t=0<br/>step_st=0"]
        T1["t=1<br/>step_st+=step_len"]
        T2["t=2<br/>step_st+=step_len"]
    end
    
    subgraph "Window Content at t=0"
        W0["obs_features[0:obs_len]<br/>obs_price[0:obs_len]<br/>obs_posi[0:obs_len]"]
    end
    
    subgraph "Window Content at t=1" 
        W1["obs_features[step_len:step_len+obs_len]<br/>obs_price[step_len:step_len+obs_len]<br/>obs_posi[step_len:step_len+obs_len]"]
    end
    
    T0 --> W0
    T1 --> W1
    T2 --> W1
    
    style T0 fill:#e3f2fd
    style W0 fill:#f3e5f5
    style W1 fill:#f3e5f5
```

**Sliding Window Implementation**
*Sources: [trading_env/envs/training_v1.py:102-110](), [trading_env/envs/training_v1.py:185-195]()*

## Feature Extraction Process

The environment extracts features from the DataFrame based on the `feature_names` parameter and constructs multi-dimensional observations that include both market data and position information.

### Feature Selection and Processing

The `using_feature` attribute stores the list of feature column names, and `obs_features` contains the numpy array of feature data for the current observation window.

```mermaid
flowchart TD
    subgraph "Feature Configuration"
        NAMES["feature_names parameter<br/>['price', 'volume']"]
        USING["self.using_feature"]
        LEN["self.feature_len"]
    end
    
    subgraph "Data Extraction"
        DF_SAMPLE["self.df_sample"]
        OBS_FEATURES["self.obs_features<br/>numpy array"]
        PRICE_DATA["self.price<br/>deal_col_name column"]
    end
    
    subgraph "Window Application"
        CURRENT_WINDOW["obs_features[step_st:step_st+obs_len]"]
        OBS_STATE["self.obs_state"]
    end
    
    NAMES --> USING
    USING --> LEN
    DF_SAMPLE --> OBS_FEATURES
    DF_SAMPLE --> PRICE_DATA
    OBS_FEATURES --> CURRENT_WINDOW
    CURRENT_WINDOW --> OBS_STATE
    
    style USING fill:#e3f2fd
    style OBS_FEATURES fill:#f3e5f5
    style OBS_STATE fill:#e8f5e8
```

**Feature Extraction Code Flow**
*Sources: [trading_env/envs/training_v1.py:45-49](), [trading_env/envs/training_v1.py:82-84](), [trading_env/envs/training_v1.py:102]()*

## Observation Construction

TradingGym constructs comprehensive observations that include market features, position information, and reward components. The `return_transaction` parameter controls whether additional transaction-related features are included.

### Observation Components

The environment creates multiple observation arrays that track different aspects of the trading state:

| Component | Variable | Description |
|-----------|----------|-------------|
| Market Features | `obs_state` | Raw market data features from `feature_names` |
| Position | `obs_posi` | Current market position at each time step |
| Position Variation | `obs_posi_var` | Changes in position (+1 for buy, -1 for sell) |
| Entry/Cover Flags | `obs_posi_entry_cover` | Position entry (1,2) or cover (-1,-2) indicators |
| Price Data | `obs_price` | Price values for the observation window |
| Average Price | `obs_price_mean` | Position-weighted average entry price |
| Fluctuating Rewards | `obs_reward_fluctuant` | Unrealized P&L based on current prices |
| Realized Rewards | `obs_makereal` | Indicators for realized P&L events |
| Total Rewards | `obs_reward` | Combined fluctuating and realized rewards |

```mermaid
graph TD
    subgraph "Base Observations"
        STATE["obs_state<br/>Market features"]
        POSI["obs_posi<br/>Position array"]
        PRICE["obs_price<br/>Price array"]
    end
    
    subgraph "Position Tracking"
        PVAR["obs_posi_var<br/>Position changes"]
        ENTRY["obs_posi_entry_cover<br/>Entry/cover flags"]
        PMEAN["obs_price_mean<br/>Average entry price"]
    end
    
    subgraph "Reward Components"
        FLUC["obs_reward_fluctuant<br/>Unrealized P&L"]
        REAL["obs_makereal<br/>Realization flags"]
        REWARD["obs_reward<br/>Total rewards"]
    end
    
    subgraph "Final Observation"
        CONCAT["np.concatenate()"]
        OBS_RETURN["self.obs_return"]
    end
    
    STATE --> CONCAT
    POSI --> CONCAT
    PVAR --> CONCAT
    ENTRY --> CONCAT
    PRICE --> CONCAT
    PMEAN --> CONCAT
    FLUC --> CONCAT
    REAL --> CONCAT
    REWARD --> CONCAT
    CONCAT --> OBS_RETURN
    
    style STATE fill:#e3f2fd
    style CONCAT fill:#f3e5f5
    style OBS_RETURN fill:#e8f5e8
```

**Observation Construction Logic**
*Sources: [trading_env/envs/training_v1.py:112-126](), [trading_env/envs/training_v1.py:258-270]()*

### Transaction Return Mode

When `return_transaction=True`, the environment concatenates all observation components into a comprehensive feature vector. When `False`, only the basic market features (`obs_state`) are returned.

```python
# Full observation mode (return_transaction=True)
obs_return = np.concatenate((
    obs_state,                    # Market features
    obs_posi[:, np.newaxis],      # Position
    obs_posi_var[:, np.newaxis],  # Position variation
    obs_posi_entry_cover[:, np.newaxis],  # Entry/cover flags
    obs_price[:, np.newaxis],     # Price
    obs_price_mean[:, np.newaxis], # Average price
    obs_reward_fluctuant[:, np.newaxis], # Fluctuating rewards
    obs_makereal[:, np.newaxis],  # Realization flags
    obs_reward[:, np.newaxis]     # Total rewards
), axis=1)
```

## Data Flow Pipeline

The complete data processing pipeline transforms raw market data into structured observations through several stages during environment operation.

```mermaid
sequenceDiagram
    participant ENV as "trading_env"
    participant DATA as "DataFrame Processing"
    participant WINDOW as "Window Management"
    participant OBS as "Observation Builder"
    participant AGENT as "Agent"
    
    Note over ENV,AGENT: Environment Reset
    ENV->>DATA: "_random_choice_section()"
    DATA->>DATA: "Select daily segment"
    DATA-->>ENV: "df_sample"
    
    ENV->>DATA: "Extract price and features"
    DATA-->>ENV: "self.price, self.obs_features"
    
    ENV->>WINDOW: "Initialize observation window"
    WINDOW->>WINDOW: "step_st = 0"
    WINDOW-->>ENV: "Window position set"
    
    ENV->>OBS: "Build initial observations"
    OBS->>OBS: "Extract window slices"
    OBS->>OBS: "Concatenate components"
    OBS-->>ENV: "obs_return"
    ENV-->>AGENT: "Initial observation"
    
    Note over ENV,AGENT: Environment Step
    AGENT->>ENV: "step(action)"
    ENV->>WINDOW: "Advance window"
    WINDOW->>WINDOW: "step_st += step_len"
    
    ENV->>OBS: "Update observations"
    OBS->>OBS: "Extract new window slices"
    OBS->>OBS: "Process action effects"
    OBS->>OBS: "Concatenate updated components"
    OBS-->>ENV: "Updated obs_return"
    ENV-->>AGENT: "(obs, reward, done, info)"
```

**Pipeline Implementation Details**
*Sources: [trading_env/envs/training_v1.py:68-76](), [trading_env/envs/training_v1.py:78-126](), [trading_env/envs/training_v1.py:177-271]()*

## Episode Management and Data Segmentation

The environment uses the `serial_number` column to identify daily boundaries and randomly select training episodes. The `begin_fs` attribute contains all rows where `serial_number==0`, representing the start of each trading day.

The `_random_choice_section()` method selects a random daily segment for each episode, ensuring diverse training data exposure across different market conditions and dates.

*Sources: [trading_env/envs/training_v1.py:59-61](), [trading_env/envs/training_v1.py:68-76]()*

---

# Page: Actions and Rewards

# Actions and Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document explains the action space and reward structure in TradingGym's core trading environment. It covers the discrete action space (hold, buy, sell), how actions are processed into position changes, and the dual reward system that includes both fluctuating (unrealized) and realized rewards.

For information about position management mechanics, see [Position Management](#3.4). For details about the environment interface, see [Environment Interface](#3.1).

## Action Space

The trading environment uses a discrete action space with three possible actions:

| Action Value | Description | Code Symbol |
|--------------|-------------|-------------|
| 0 | Hold/Do Nothing | `'do nothing'` |
| 1 | Buy/Long | `'long'` |
| 2 | Sell/Short | `'short'` |

The action space is defined in the environment initialization with `self.action_space = 3` and described through the `self.action_describe` dictionary.

### Action Processing Flow

```mermaid
flowchart TD
    ACTION["Agent Action (0, 1, or 2)"]
    POSITION["Current Market Position"]
    MAXPOS["Max Position Limit"]
    
    ACTION --> CHECK{"Action Valid?"}
    POSITION --> CHECK
    MAXPOS --> CHECK
    
    CHECK -->|Action 0| HOLD["_stayon()"]
    CHECK -->|Action 1 & pos >= 0| LONG["_long()"]
    CHECK -->|Action 1 & pos < 0| SHORTCOVER["_short_cover()"]
    CHECK -->|Action 2 & pos <= 0| SHORT["_short()"]
    CHECK -->|Action 2 & pos > 0| LONGCOVER["_long_cover()"]
    CHECK -->|At position limit| FORCE0["Force Action = 0"]
    
    HOLD --> NEWPOS["Updated Position"]
    LONG --> NEWPOS
    SHORT --> NEWPOS
    SHORTCOVER --> NEWPOS
    LONGCOVER --> NEWPOS
    FORCE0 --> NEWPOS
    
    NEWPOS --> REWARD["Reward Calculation"]
```

Sources: [trading_env/envs/training_v1.py:40-43](), [trading_env/envs/training_v1.py:233-255]()

## Action Processing Logic

Actions are processed differently based on the current market position:

### Buy Action (Action 1)
- **When position >= 0**: Opens new long position or increases existing long position via `_long()`
- **When position < 0**: Covers short position via `_short_cover()`
- **When at max long position**: Action is forced to 0 (hold)

### Sell Action (Action 2)  
- **When position <= 0**: Opens new short position or increases existing short position via `_short()`
- **When position > 0**: Covers long position via `_long_cover()`
- **When at max short position**: Action is forced to 0 (hold)

### Hold Action (Action 0)
- Maintains current position via `_stayon()`
- No position changes, but fluctuating rewards continue to accumulate

Sources: [trading_env/envs/training_v1.py:233-255]()

## Reward Structure

The environment implements a dual reward system:

```mermaid
flowchart TD
    PRICE["Current Price"]
    MEANPRICE["Position Mean Entry Price"]
    POSITION["Current Position Size"]
    FEE["Transaction Fee"]
    
    PRICE --> FLUC["Fluctuating Reward"]
    MEANPRICE --> FLUC
    POSITION --> FLUC
    POSITION --> FEE_CALC["Fee Calculation"]
    FEE --> FEE_CALC
    
    FLUC --> TOTAL["Total Reward"]
    
    COVER{"Position Cover?"}
    COVER -->|Yes| REALIZED["Realized Reward"]
    COVER -->|No| UNREALIZED["Unrealized P&L"]
    
    REALIZED --> TOTAL
    UNREALIZED --> TOTAL
    FEE_CALC --> TOTAL
    
    TOTAL --> AGENT["Agent Receives Reward"]
```

### Fluctuating Rewards (Unrealized P&L)
Calculated continuously based on current position and price movements:

```
fluctuating_reward = (current_price - position_mean_price) * position_size - abs(position_size) * fee
```

### Realized Rewards
Generated when positions are closed or covered:

**Long Position Cover:**
```
realized_reward = ((exit_price - entry_price) * 1 - fee) * makereal_flag
```

**Short Position Cover:**
```
realized_reward = ((exit_price - entry_price) * (-1) - fee) * makereal_flag
```

Sources: [trading_env/envs/training_v1.py:94-96](), [trading_env/envs/training_v1.py:256](), [trading_env/envs/training_v1.py:161](), [trading_env/envs/training_v1.py:169]()

## Position Mean Price Calculation

When opening or adding to positions, the mean entry price is updated:

### New Position
```python
price_mean = enter_price
```

### Adding to Existing Position
```python
price_mean = (current_price_mean * current_position + enter_price) / after_action_position
```

This ensures accurate P&L calculations for positions built over multiple transactions.

Sources: [trading_env/envs/training_v1.py:131](), [trading_env/envs/training_v1.py:137-138]()

## Reward Components in Observations

The environment returns detailed reward information through observation arrays:

| Component | Array Name | Description |
|-----------|------------|-------------|
| Fluctuating Rewards | `obs_reward_fluctuant` | Unrealized P&L based on current prices |
| Realized Flags | `obs_makereal` | Indicates when profits/losses are realized |
| Combined Rewards | `obs_reward` | Total reward including both types |

The final reward returned by `step()` is the sum of rewards in the observation window: `self.obs_reward.sum()`.

Sources: [trading_env/envs/training_v1.py:108-110](), [trading_env/envs/training_v1.py:271]()

## Position Constraints and Fees

### Position Limits
- Maximum long position: `max_position` (default: 5)
- Maximum short position: `-max_position` 
- Actions attempting to exceed limits are converted to hold (action 0)

### Transaction Fees
- Applied on every position change
- Deducted from both fluctuating and realized rewards
- Fee structure: `abs(position_size) * fee_rate`

### End-of-Episode Handling
When an episode ends (`done = True`), any remaining open positions are automatically closed:
- Position is set to 0
- Final realized rewards are calculated including fees
- Transaction details are compiled for analysis

Sources: [trading_env/envs/training_v1.py:52-53](), [trading_env/envs/training_v1.py:207-228](), [trading_env/envs/training_v1.py:247-250]()

---

# Page: Position Management

# Position Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document covers the position management system in TradingGym's core trading environment. Position management handles position tracking, position limits enforcement, transaction processing, and fee calculations. This is a critical component that maintains the trading state and ensures realistic trading constraints.

For information about the reward calculation system that uses position data, see [Actions and Rewards](#3.3). For details about the broader environment interface, see [Environment Interface](#3.1).

## Position Tracking System

The trading environment maintains several parallel arrays to track position state throughout an episode. These arrays form the foundation of the position management system and are updated synchronously during each trading action.

### Core Position Arrays

| Array Name | Purpose | Data Type | Range |
|------------|---------|-----------|--------|
| `posi_arr` | Current market position | numpy array | -max_position to +max_position |
| `posi_variation_arr` | Position change amount | numpy array | -max_position to +max_position |
| `posi_entry_cover_arr` | Entry/cover action type | numpy array | -2, -1, 0, 1, 2 |
| `price_mean_arr` | Average entry price | numpy array | Market price values |

The position tracking arrays are initialized during `reset()` and updated during each `step()` call based on the action taken.

```mermaid
graph TD
    subgraph "Position State Arrays"
        PA["posi_arr"] 
        PVA["posi_variation_arr"]
        PECA["posi_entry_cover_arr"] 
        PMA["price_mean_arr"]
    end
    
    subgraph "Position Actions"
        LONG["_long()"]
        SHORT["_short()"] 
        LCOVER["_long_cover()"]
        SCOVER["_short_cover()"]
        STAY["_stayon()"]
    end
    
    subgraph "Action Processing"
        ACT1["action == 1"]
        ACT2["action == 2"] 
        ACT0["action == 0"]
    end
    
    ACT1 --> LONG
    ACT1 --> SCOVER
    ACT2 --> SHORT
    ACT2 --> LCOVER
    ACT0 --> STAY
    
    LONG --> PA
    LONG --> PVA
    LONG --> PECA
    LONG --> PMA
    
    SHORT --> PA
    SHORT --> PVA  
    SHORT --> PECA
    SHORT --> PMA
    
    LCOVER --> PA
    LCOVER --> PVA
    LCOVER --> PECA
    
    SCOVER --> PA
    SCOVER --> PVA
    SCOVER --> PECA
    
    STAY --> PA
    STAY --> PMA
```

Sources: [trading_env/envs/training_v1.py:86-96]()

### Position Entry and Cover Codes

The `posi_entry_cover_arr` uses specific integer codes to track the type of position action:

| Code | Meaning | Description |
|------|---------|-------------|
| 1 | New entry | Opening a new position |
| 2 | Increase | Adding to existing position |
| -1 | Cover | Closing a position |
| -2 | Decrease | Reducing position size |
| 0 | No action | Maintaining current position |

Sources: [trading_env/envs/training_v1.py:89-90](), [trading_env/envs/training_v1.py:134](), [trading_env/envs/training_v1.py:141](), [trading_env/envs/training_v1.py:163](), [trading_env/envs/training_v1.py:171](), [trading_env/envs/training_v1.py:214]()

## Position Limits and Constraints

The trading environment enforces position limits to ensure realistic trading constraints and prevent unlimited position accumulation.

### Maximum Position Enforcement

The `max_position` parameter defines the maximum absolute position size allowed in either direction. Position limits are enforced during action processing in the `step()` method.

```mermaid
flowchart TD
    subgraph "Position Limit Logic"
        START["Action Input"]
        CHECK_LONG["current_mkt_position >= 0<br/>AND action == 1"]
        CHECK_SHORT["current_mkt_position <= 0<br/>AND action == 2"]
        CHECK_MAX_LONG["current_mkt_position == max_position"]
        CHECK_MAX_SHORT["current_mkt_position == -max_position"]
        
        EXECUTE_LONG["Execute Long Action"]
        EXECUTE_SHORT["Execute Short Action"]
        CONVERT_HOLD["Convert to Hold (action = 0)"]
        COVER_SHORT["Execute Short Cover"]
        COVER_LONG["Execute Long Cover"]
    end
    
    START --> CHECK_LONG
    START --> CHECK_SHORT
    
    CHECK_LONG --> |"Yes"| CHECK_MAX_LONG
    CHECK_SHORT --> |"Yes"| CHECK_MAX_SHORT
    
    CHECK_MAX_LONG --> |"No"| EXECUTE_LONG
    CHECK_MAX_SHORT --> |"No"| EXECUTE_SHORT
    CHECK_MAX_LONG --> |"Yes"| CONVERT_HOLD
    CHECK_MAX_SHORT --> |"Yes"| CONVERT_HOLD
    
    CHECK_LONG --> |"current_mkt_position < 0"| COVER_SHORT
    CHECK_SHORT --> |"current_mkt_position > 0"| COVER_LONG
```

Sources: [trading_env/envs/training_v1.py:233-250]()

## Transaction Processing Methods

The position management system implements five core methods for processing different types of trading actions. Each method updates the position tracking arrays appropriately.

### Long Position Processing

The `_long()` method handles buying actions, distinguishing between opening new positions and adding to existing long positions.

**New Long Position (Open Position):**
- Sets `chg_price_mean` to entry price
- Sets `chg_posi` to 1
- Sets `chg_posi_var` to 1 (increase by 1)
- Sets `chg_posi_entry_cover` to 1 (new entry)

**Add to Long Position:**
- Calculates weighted average entry price
- Updates position size by +1
- Marks as position increase (code 2)

Sources: [trading_env/envs/training_v1.py:129-142]()

### Short Position Processing

The `_short()` method handles selling actions for opening short positions or adding to existing short positions.

**New Short Position (Open Position):**
- Sets `chg_price_mean` to entry price
- Sets `chg_posi` to -1
- Sets `chg_posi_var` to -1 (decrease by 1)
- Sets `chg_posi_entry_cover` to 1 (new entry)

**Add to Short Position:**
- Calculates weighted average entry price
- Updates position size by -1
- Marks as position increase (code 2)

Sources: [trading_env/envs/training_v1.py:143-156]()

### Position Covering Methods

Position covering methods handle closing positions and realizing profits/losses.

**Short Cover (`_short_cover()`):**
- Reduces short position by +1
- Sets `chg_makereal` to 1 for reward calculation
- Calculates realized reward: `(chg_price - chg_price_mean) * (-1) - fee`
- Marks as cover action (code -1)

**Long Cover (`_long_cover()`):**
- Reduces long position by -1
- Sets `chg_makereal` to 1 for reward calculation
- Calculates realized reward: `(chg_price - chg_price_mean) * (1) - fee`
- Marks as cover action (code -1)

Sources: [trading_env/envs/training_v1.py:157-172]()

## Fee Calculation and Application

Transaction fees are applied consistently across all trading actions to simulate realistic trading costs.

### Fee Structure

The `fee` parameter represents the fixed cost per unit traded. Fees are applied in the following scenarios:

| Scenario | Fee Application | Formula |
|----------|----------------|---------|
| Position covering | Subtracted from realized reward | `reward - fee` |
| Fluctuating rewards | Applied to current positions | `price_diff * position - abs(position) * fee` |
| Episode termination | Applied to forced position closure | `reward - abs(position) * fee` |

```mermaid
graph TD
    subgraph "Fee Application Points"
        COVER["Position Cover"]
        FLUC["Fluctuating Reward"]
        TERM["Episode Termination"]
    end
    
    subgraph "Fee Calculations"
        COVER_FEE["reward - fee"]
        FLUC_FEE["price_diff * position - abs(position) * fee"]
        TERM_FEE["reward - abs(position) * fee"]
    end
    
    COVER --> COVER_FEE
    FLUC --> FLUC_FEE
    TERM --> TERM_FEE
    
    subgraph "Code Locations"
        LINE161["Line 161: _short_cover"]
        LINE169["Line 169: _long_cover"]  
        LINE216["Line 216: Episode termination"]
        LINE256["Line 256: Fluctuating rewards"]
    end
    
    COVER_FEE --> LINE161
    COVER_FEE --> LINE169
    TERM_FEE --> LINE216
    FLUC_FEE --> LINE256
```

Sources: [trading_env/envs/training_v1.py:161](), [trading_env/envs/training_v1.py:169](), [trading_env/envs/training_v1.py:216](), [trading_env/envs/training_v1.py:256]()

## Episode Termination and Position Closure

When an episode ends (either by reaching the end of data or other termination conditions), the position management system automatically closes all open positions.

### Forced Position Closure

During episode termination, if `current_mkt_position != 0`, the system:

1. Sets final position to 0
2. Calculates position variation as `-current_mkt_position`
3. Marks action as decrease (code -2)
4. Realizes final reward with fees: `(price - price_mean) * position - abs(position) * fee`
5. Creates transaction details DataFrame

The transaction details capture the complete trading history including position arrays, price means, and reward calculations.

Sources: [trading_env/envs/training_v1.py:210-228]()

## Transaction Details Recording

The position management system maintains a comprehensive record of all trading activity through the `transaction_details` DataFrame.

### Transaction Details Structure

| Column | Source Array | Description |
|--------|--------------|-------------|
| `position` | `posi_arr` | Position size at each step |
| `position_variation` | `posi_variation_arr` | Position change amount |
| `entry_cover` | `posi_entry_cover_arr` | Action type code |
| `price_mean` | `price_mean_arr` | Average entry price |
| `reward_fluctuant` | `reward_fluctuant_arr` | Unrealized P&L |
| `reward_makereal` | `reward_makereal_arr` | Realized P&L flag |
| `reward` | `reward_arr` | Total reward |

The transaction details are generated at episode completion and joined with the original market data to provide a complete trading record.

Sources: [trading_env/envs/training_v1.py:217-228]()

---

# Page: Environment Types

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/__init__.py](trading_env/envs/__init__.py)
- [trading_env/envs/backtest_v1.py](trading_env/envs/backtest_v1.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document describes the different types of trading environments available in TradingGym and their intended use cases. The system provides four distinct environment implementations designed for different phases of reinforcement learning development: training and backtesting, each with version variants.

For detailed information about the environment interface methods, see [Environment Interface](#3.1). For data requirements and preparation, see [Working with Data](#6).

## Environment Registry System

TradingGym uses a registry pattern to manage different environment types through the `available_envs_module` list. All environment types are registered in [trading_env/envs/__init__.py:6]() and can be instantiated using the factory function `trading_env.make()`.

```mermaid
graph TD
    Factory["trading_env.make()"] 
    Registry["available_envs_module"]
    
    Registry --> TrainingV0["training_v0"]
    Registry --> TrainingV1["training_v1"] 
    Registry --> BacktestV0["backtest_v0"]
    Registry --> BacktestV1["backtest_v1"]
    
    Factory --> Registry
    
    subgraph "Training Environments"
        TrainingV0
        TrainingV1
    end
    
    subgraph "Backtesting Environments" 
        BacktestV0
        BacktestV1
    end
```

**Available Environment Types:**

| Environment ID | Purpose | Data Selection | Episode Management |
|---------------|---------|----------------|-------------------|
| `training_v0` | RL Training | Random sections | Episodic |
| `training_v1` | RL Training | Random sections | Episodic |
| `backtest_v0` | Strategy Testing | Sequential sections | Continuous |
| `backtest_v1` | Strategy Testing | Sequential sections | Continuous |

Sources: [trading_env/envs/__init__.py:1-6]()

## Training vs Backtesting Paradigms

The fundamental distinction between environment types lies in their data selection strategy and episode management approach.

### Training Environments

Training environments are designed for reinforcement learning agent development. They implement random data section selection to provide diverse training experiences across different market conditions.

```mermaid
flowchart TD
    Reset["env.reset()"]
    RandomSelect["_random_choice_section()"]
    DataPool["Historical Data Pool<br/>Multiple Days"]
    
    Episode["Episode Execution"]
    Step["env.step(action)"]
    Done["Episode Done"]
    
    Reset --> RandomSelect
    RandomSelect --> DataPool
    DataPool --> Episode
    Episode --> Step
    Step --> Step
    Step --> Done
    Done --> Reset
    
    subgraph "Random Selection Logic"
        RandomInt["np.random.randint(date_leng)"]
        BeginPoint["begin_fs.index[random_int]"]
        SectionData["df_section = df.iloc[begin:end]"]
        
        RandomInt --> BeginPoint
        BeginPoint --> SectionData
    end
    
    RandomSelect --> RandomInt
```

Key characteristics of training environments:
- Use `_random_choice_section()` method for data selection
- Each `reset()` call selects a random trading day section
- Episodes terminate when data section is exhausted
- Designed for episodic RL training loops

Sources: [trading_env/envs/training_v1.py:68-76]()

### Backtesting Environments

Backtesting environments process historical data sequentially to evaluate trading strategies across complete datasets. They maintain state between data sections and provide comprehensive transaction analysis.

```mermaid
flowchart TD
    BacktestStart["Backtesting Start"]
    Sequential["_choice_section()"]
    DateRecord["date_record counter"]
    
    SectionProcess["Process Data Section"]
    Step["env.step(action)"]
    SectionDone["Section Complete"]
    
    CheckMore{"More Sections?"}
    BacktestDone["backtest_done = True"]
    Results["Final Results"]
    
    BacktestStart --> Sequential
    Sequential --> DateRecord
    DateRecord --> SectionProcess
    SectionProcess --> Step
    Step --> Step
    Step --> SectionDone
    SectionDone --> CheckMore
    CheckMore -->|Yes| Sequential
    CheckMore -->|No| BacktestDone
    BacktestDone --> Results
    
    subgraph "Sequential Selection Logic"
        SectionInt["section_int = date_record"]
        BeginPoint["begin_fs.index[section_int]"]
        Increment["date_record += 1"]
        
        SectionInt --> BeginPoint
        BeginPoint --> Increment
    end
    
    Sequential --> SectionInt
```

Key characteristics of backtesting environments:
- Use `_choice_section()` method for sequential data processing
- Maintain `date_record` counter to track processing progress
- Set `backtest_done` flag when all data sections are processed
- Provide comprehensive transaction history for analysis

Sources: [trading_env/envs/backtest_v1.py:72-84]()

## Core Environment Interface

Despite their different data selection strategies, all environment types implement the same core interface and trading mechanics.

### Common Class Structure

All environments share the same `trading_env` class structure with identical initialization parameters:

```mermaid
classDiagram
    class trading_env {
        +__init__(env_id, obs_data_len, step_len, df, fee, max_position, deal_col_name, feature_names, return_transaction, fluc_div, gameover_limit)
        +reset() : observations
        +step(action) : observations, reward, done, info
        +render(save) : void
        
        -action_space : 3
        -action_describe : dict
        -obs_len : int
        -feature_len : int
        -observation_space : array
        
        -_long(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_short(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_long_cover(current_price_mean, current_mkt_position)
        -_short_cover(current_price_mean, current_mkt_position)
        -_stayon(current_price_mean, current_mkt_position)
    }
```

### Action Space

All environments use the same discrete action space with three possible actions:

| Action | Value | Description | Implementation |
|--------|-------|-------------|----------------|
| Hold | 0 | Do nothing | `_stayon()` method |
| Long | 1 | Buy/Increase long position | `_long()` method |
| Short | 2 | Sell/Increase short position | `_short()` method |

Sources: [trading_env/envs/training_v1.py:40-43](), [trading_env/envs/backtest_v1.py:40-43]()

### Position Management

Both environment types implement identical position management logic:

```mermaid
stateDiagram-v2
    [*] --> NoPosition : "Initial State"
    
    NoPosition --> LongPosition : "Action 1 (Long)"
    NoPosition --> ShortPosition : "Action 2 (Short)"
    
    LongPosition --> LongPosition : "Action 1 (Increase)"
    LongPosition --> NoPosition : "Action 2 (Cover)"
    LongPosition --> LongPosition : "Action 0 (Hold)"
    
    ShortPosition --> ShortPosition : "Action 2 (Increase)"  
    ShortPosition --> NoPosition : "Action 1 (Cover)"
    ShortPosition --> ShortPosition : "Action 0 (Hold)"
    
    state "Long Position" as LongPosition {
        [*] --> OpenLong : "_long(open_posi=True)"
        OpenLong --> IncreaseLong : "_long(open_posi=False)"
        IncreaseLong --> IncreaseLong : "Repeat Action 1"
        IncreaseLong --> [*] : "_long_cover()"
    }
    
    state "Short Position" as ShortPosition {
        [*] --> OpenShort : "_short(open_posi=True)"
        OpenShort --> IncreaseShort : "_short(open_posi=False)"
        IncreaseShort --> IncreaseShort : "Repeat Action 2"
        IncreaseShort --> [*] : "_short_cover()"
    }
```

Sources: [trading_env/envs/training_v1.py:129-176](), [trading_env/envs/backtest_v1.py:138-184]()

## Version Differences

The codebase includes both v0 and v1 versions of training and backtesting environments. Based on the registry system, all versions are maintained for backward compatibility and potential feature differentiation.

### Environment Selection Guidelines

| Use Case | Recommended Environment | Reason |
|----------|-------------------------|---------|
| RL Agent Training | `training_v1` | Latest training implementation |
| Strategy Backtesting | `backtest_v1` | Latest backtesting implementation |
| Legacy Compatibility | `training_v0`, `backtest_v0` | Backward compatibility |

### Environment Instantiation

```python
# Training environment for RL development
env = trading_env.make(
    env_id='training_v1',
    df=market_data,
    obs_data_len=30,
    step_len=1,
    fee=0.01
)

# Backtesting environment for strategy evaluation  
env = trading_env.make(
    env_id='backtest_v1',
    df=complete_dataset,
    obs_data_len=30,
    step_len=1,
    fee=0.01
)
```

Sources: [trading_env/envs/__init__.py:6]()

## Data Requirements

All environment types require market data in a standardized pandas DataFrame format with specific columns:

### Required Columns

| Column | Type | Description | Usage |
|--------|------|-------------|--------|
| `price` | float | Market price for reward calculation | `deal_col_name` parameter |
| `datetime` | datetime | Timestamp for each data point | Episode identification |
| `serial_number` | int | Daily sequence identifier (0-based) | Day boundary detection |

### Feature Columns

Additional columns specified in `feature_names` parameter are used for agent observations. Common feature columns include:

- `volume`: Trading volume
- Technical indicators
- Market microstructure features

The `serial_number` column is critical for both environment types as it enables day boundary detection used in [trading_env/envs/training_v1.py:59-60]() and [trading_env/envs/backtest_v1.py:60-61]().

Sources: [trading_env/envs/training_v1.py:19-34](), [trading_env/envs/backtest_v1.py:19-34]()

---

# Page: Training Environments

# Training Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/training_v0.py](trading_env/envs/training_v0.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document covers the training-specific environment implementations in TradingGym, focusing on `training_v0` and `training_v1`. These environments are designed for reinforcement learning model training with features like random episode sampling, reward calculation, and visualization capabilities.

For information about backtesting environments, see [Backtesting Environments](#4.2). For general environment interface details, see [Environment Interface](#3.1).

## Overview

TradingGym provides two training environment versions that implement the standard reinforcement learning interface for training trading agents. Both environments randomly sample trading sessions from historical data to create diverse training episodes.

```mermaid
graph TB
    subgraph "Training Environment Ecosystem"
        FACTORY["trading_env.make()"]
        
        subgraph "Training Versions"
            V0["training_v0.py<br/>trading_env class"]
            V1["training_v1.py<br/>trading_env class"]
        end
        
        subgraph "Core Methods"
            RESET["reset()"]
            STEP["step(action)"]
            RENDER["render()"]
        end
        
        subgraph "Key Features"
            RANDOM["Random Episode Sampling"]
            REWARDS["Reward Calculation"]
            POSITION["Position Tracking"]
            VIZ["Visualization"]
        end
    end
    
    FACTORY --> V0
    FACTORY --> V1
    
    V0 --> RESET
    V0 --> STEP
    V0 --> RENDER
    
    V1 --> RESET
    V1 --> STEP
    V1 --> RENDER
    
    RESET --> RANDOM
    STEP --> REWARDS
    STEP --> POSITION
    RENDER --> VIZ
```

**Sources:** [trading_env/envs/training_v0.py:11-61](), [trading_env/envs/training_v1.py:12-66]()

## Environment Comparison

| Feature | training_v0 | training_v1 |
|---------|-------------|-------------|
| **Implementation Maturity** | Basic | Advanced |
| **Pandas Methods** | `as_matrix()` (deprecated) | `to_numpy()` (modern) |
| **Observation Return** | Basic features only | Rich transaction details optional |
| **Reward Structure** | Simple fluctuant + realized | Multi-component reward arrays |
| **Position Tracking** | List-based (`posi_l`) | Array-based with metadata |
| **Visualization** | Basic 3-panel layout | Enhanced multi-feature rendering |
| **Transaction Details** | DataFrame with basic info | Comprehensive transaction arrays |
| **Configuration Options** | Limited | Extensive (`return_transaction`, `fluc_div`, etc.) |

**Sources:** [trading_env/envs/training_v0.py:1-473](), [trading_env/envs/training_v1.py:1-384]()

## Training Environment v0

The original training environment provides basic reinforcement learning functionality with straightforward reward calculation and position management.

### Class Structure and Initialization

```mermaid
graph TB
    subgraph "training_v0 Initialization"
        INIT["__init__(env_id, obs_data_len, step_len, df, fee, max_position, deal_col_name, feature_names, fluc_div, gameover_limit)"]
        
        subgraph "Core Attributes"
            DF["self.df - Market data"]
            ACTION["self.action_space = [3,]"]
            OBS["self.observation_space"]
            FEATURES["self.using_feature"]
        end
        
        subgraph "Episode Management"
            BEGIN["self.begin_fs - Day start points"]
            DATE["self.date_leng - Number of days"]
            RENDER["self.render_on = 0"]
        end
    end
    
    INIT --> DF
    INIT --> ACTION
    INIT --> OBS
    INIT --> FEATURES
    INIT --> BEGIN
    INIT --> DATE
    INIT --> RENDER
```

The `trading_env` class in v0 initializes with basic configuration and sets up episode sampling from daily market sessions using the `serial_number` column to identify day boundaries.

**Sources:** [trading_env/envs/training_v0.py:11-61]()

### Episode Reset and Sampling

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "training_v0"
    participant Data as "Market Data"
    
    Agent->>Env: "reset()"
    Env->>Env: "np.random.randint(self.date_leng)"
    Env->>Data: "Select random day segment"
    Data-->>Env: "df_sample"
    Env->>Env: "Initialize arrays: price, obs_features, posi_l"
    Env->>Env: "Reset tracking: reward_sum=0, transaction_details=empty"
    Env-->>Agent: "obs_res (observation features)"
```

The `reset()` method randomly selects a trading day from available sessions and initializes the environment state for a new episode.

**Sources:** [trading_env/envs/training_v0.py:63-90]()

### Action Processing and Rewards

The environment processes three actions with position-aware logic:

| Action | Value | Behavior |
|--------|-------|----------|
| Hold | 0 | Maintain current position, calculate unrealized P&L |
| Long/Buy | 1 | Open long position or cover short position |
| Short/Sell | 2 | Open short position or cover long position |

```mermaid
graph TD
    subgraph "Action Processing Flow"
        ACTION["action input"]
        
        subgraph "Position Checks"
            LONG_CHECK["action==1 & position constraints"]
            SHORT_CHECK["action==2 & position constraints"]
            COVER_CHECK["Opposite position exists"]
        end
        
        subgraph "Reward Calculation"
            FLUC["reward_fluctuant - Unrealized P&L"]
            REAL["reward - Realized P&L"]
            SUM["reward_sum - Cumulative"]
        end
        
        subgraph "State Updates"
            POSI["posi_l - Position tracking"]
            TRANS["transaction_details - Trade records"]
            OBS["obs_res - Next observation"]
        end
    end
    
    ACTION --> LONG_CHECK
    ACTION --> SHORT_CHECK
    ACTION --> COVER_CHECK
    
    LONG_CHECK --> FLUC
    SHORT_CHECK --> FLUC
    COVER_CHECK --> REAL
    
    FLUC --> SUM
    REAL --> SUM
    
    SUM --> POSI
    POSI --> TRANS
    TRANS --> OBS
```

**Sources:** [trading_env/envs/training_v0.py:92-340]()

## Training Environment v1

The advanced training environment provides sophisticated reward structures, enhanced observation capabilities, and improved position tracking.

### Enhanced Architecture

```mermaid
graph TB
    subgraph "training_v1 Architecture"
        INIT["__init__ with extended parameters"]
        
        subgraph "Advanced Features"
            RETURN_TRANS["return_transaction - Rich observations"]
            FLUC_DIV["fluc_div - Reward scaling"]
            GAMEOVER["gameover_limit - Episode termination"]
        end
        
        subgraph "Array-Based Tracking"
            POSI_ARR["posi_arr - Position array"]
            POSI_VAR["posi_variation_arr - Position changes"]
            ENTRY_COVER["posi_entry_cover_arr - Entry/cover flags"]
            PRICE_MEAN["price_mean_arr - Average entry prices"]
            REWARD_ARRAYS["Multiple reward component arrays"]
        end
        
        subgraph "Structured Methods"
            LONG["_long() - Long position logic"]
            SHORT["_short() - Short position logic"]
            LONG_COVER["_long_cover() - Close long"]
            SHORT_COVER["_short_cover() - Close short"]
            STAYON["_stayon() - Hold position"]
        end
    end
    
    INIT --> RETURN_TRANS
    INIT --> FLUC_DIV
    INIT --> GAMEOVER
    
    RETURN_TRANS --> POSI_ARR
    POSI_ARR --> POSI_VAR
    POSI_VAR --> ENTRY_COVER
    ENTRY_COVER --> PRICE_MEAN
    PRICE_MEAN --> REWARD_ARRAYS
    
    REWARD_ARRAYS --> LONG
    REWARD_ARRAYS --> SHORT
    REWARD_ARRAYS --> LONG_COVER
    REWARD_ARRAYS --> SHORT_COVER
    REWARD_ARRAYS --> STAYON
```

**Sources:** [trading_env/envs/training_v1.py:12-66]()

### Multi-Component Observation System

Training v1 provides rich observations that can include transaction details alongside market features:

```mermaid
graph LR
    subgraph "Observation Components"
        MARKET["obs_state<br/>(market features)"]
        POSITION["obs_posi<br/>(current positions)"]
        VAR["obs_posi_var<br/>(position changes)"]
        ENTRY["obs_posi_entry_cover<br/>(entry/cover flags)"]
        PRICE["obs_price<br/>(current prices)"]
        MEAN["obs_price_mean<br/>(average entry prices)"]
        FLUC["obs_reward_fluctuant<br/>(unrealized P&L)"]
        REAL["obs_makereal<br/>(realization flags)"]
        REWARD["obs_reward<br/>(realized rewards)"]
    end
    
    subgraph "Output Modes"
        SIMPLE["return_transaction=False<br/>obs_state only"]
        RICH["return_transaction=True<br/>concatenated arrays"]
    end
    
    MARKET --> SIMPLE
    MARKET --> RICH
    POSITION --> RICH
    VAR --> RICH
    ENTRY --> RICH
    PRICE --> RICH
    MEAN --> RICH
    FLUC --> RICH
    REAL --> RICH
    REWARD --> RICH
```

The `return_transaction` parameter controls whether observations include only market features or comprehensive trading state information.

**Sources:** [trading_env/envs/training_v1.py:112-124](), [trading_env/envs/training_v1.py:258-269]()

### Structured Action Processing

Training v1 refactors action logic into dedicated methods for cleaner code organization:

```mermaid
graph TD
    subgraph "Action Method Delegation"
        STEP["step(action)"]
        
        subgraph "Position Logic Methods"
            LONG_METHOD["_long(open_posi, enter_price, current_mkt_position, current_price_mean)"]
            SHORT_METHOD["_short(open_posi, enter_price, current_mkt_position, current_price_mean)"]
            LONG_COVER_METHOD["_long_cover(current_price_mean, current_mkt_position)"]
            SHORT_COVER_METHOD["_short_cover(current_price_mean, current_mkt_position)"]
            STAYON_METHOD["_stayon(current_price_mean, current_mkt_position)"]
        end
        
        subgraph "Array Updates"
            CHG_POSI["chg_posi - Position changes"]
            CHG_VAR["chg_posi_var - Variation flags"]
            CHG_ENTRY["chg_posi_entry_cover - Entry/cover signals"]
            CHG_PRICE["chg_price_mean - Price averages"]
            CHG_REWARD["chg_reward - Reward calculations"]
        end
    end
    
    STEP --> LONG_METHOD
    STEP --> SHORT_METHOD
    STEP --> LONG_COVER_METHOD
    STEP --> SHORT_COVER_METHOD
    STEP --> STAYON_METHOD
    
    LONG_METHOD --> CHG_POSI
    SHORT_METHOD --> CHG_POSI
    LONG_COVER_METHOD --> CHG_VAR
    SHORT_COVER_METHOD --> CHG_VAR
    STAYON_METHOD --> CHG_ENTRY
    
    CHG_POSI --> CHG_PRICE
    CHG_VAR --> CHG_REWARD
```

**Sources:** [trading_env/envs/training_v1.py:129-176](), [trading_env/envs/training_v1.py:177-271]()

## Key Differences and Usage Guidelines

### When to Use training_v0

- **Prototyping**: Quick setup for initial algorithm testing
- **Simple strategies**: Basic buy/hold/sell logic without complex state tracking
- **Educational purposes**: Understanding core RL trading concepts
- **Legacy compatibility**: Working with older pandas versions

### When to Use training_v1

- **Production training**: Robust implementation for serious model development
- **Complex strategies**: Strategies requiring detailed transaction state
- **Research applications**: Advanced reward engineering and state representation
- **Modern environments**: Leveraging current pandas APIs and best practices

### Technical Implementation Differences

| Aspect | training_v0 | training_v1 |
|--------|-------------|-------------|
| **State Management** | `self.posi_l` list | `self.posi_arr` numpy arrays |
| **Reward Storage** | `self.reward_sum`, `self.reward_fluctuant` | Multiple dedicated arrays |
| **Transaction Records** | Single DataFrame | Arrays + final DataFrame compilation |
| **Method Organization** | Monolithic `step()` method | Delegated action methods |
| **Episode Termination** | Data end + gameover logic | Enhanced with position closing |
| **Rendering** | Basic visualization | Multi-feature color-coded plots |

**Sources:** [trading_env/envs/training_v0.py:92-340](), [trading_env/envs/training_v1.py:177-271]()

Both environments support the same action space (0: hold, 1: long, 2: short) and provide compatible interfaces for most reinforcement learning frameworks. The choice between versions depends on the complexity requirements and desired feature set for your specific trading algorithm development needs.

---

# Page: Backtesting Environments

# Backtesting Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/backtest_v0.py](trading_env/envs/backtest_v0.py)
- [trading_env/envs/backtest_v1.py](trading_env/envs/backtest_v1.py)

</details>



This document covers the backtesting environments in TradingGym, which are specialized implementations designed for systematic evaluation of trading strategies across historical market data. Backtesting environments differ from training environments in their data handling, transaction reporting, and evaluation workflows.

For information about training environments, see [Training Environments](#4.1). For general environment interface details, see [Environment Interface](#3.1).

## Overview

Backtesting environments provide systematic evaluation capabilities for trading strategies by processing complete historical datasets in a controlled manner. Unlike training environments that focus on episodic learning, backtesting environments emphasize comprehensive transaction tracking, data segmentation, and detailed reporting.

```mermaid
graph TD
    subgraph "Backtesting Workflow"
        DATA["Historical Market Data"]
        SEGMENT["Data Segmentation<br/>by trading days"]
        EVAL["Strategy Evaluation<br/>step-by-step processing"]
        REPORT["Transaction Reporting<br/>detailed analysis"]
    end
    
    subgraph "Key Capabilities"
        TRACK["Transaction Tracking<br/>transaction_details DataFrame"]
        VIZ["Advanced Visualization<br/>render() with plots"]
        METRICS["Performance Metrics<br/>reward tracking"]
    end
    
    DATA --> SEGMENT
    SEGMENT --> EVAL
    EVAL --> REPORT
    
    EVAL --> TRACK
    EVAL --> VIZ
    EVAL --> METRICS
    
    TRACK --> REPORT
    VIZ --> REPORT
    METRICS --> REPORT
```

**Sources:** [trading_env/envs/backtest_v0.py:1-444](), [trading_env/envs/backtest_v1.py:1-390]()

## Environment Versions

TradingGym provides two backtesting environment implementations with different capabilities and complexity levels.

| Feature | backtest_v0 | backtest_v1 |
|---------|-------------|-------------|
| Data Processing | Single dataset processing | Segmented data processing |
| Position Tracking | Transaction-based | Array-based comprehensive |
| Observation Data | Basic market features | Extended with position info |
| Transaction Reporting | DataFrame records | Full array-based tracking |
| Complexity | Moderate | Advanced |

**Sources:** [trading_env/envs/backtest_v0.py:11-61](), [trading_env/envs/backtest_v1.py:13-70]()

## backtest_v0 Implementation

The `backtest_v0` environment provides fundamental backtesting capabilities with transaction-level tracking and visualization.

### Core Architecture

```mermaid
graph LR
    subgraph "backtest_v0 Components"
        INIT["__init__()<br/>setup parameters"]
        RESET["reset()<br/>initialize state"]
        STEP["step(action)<br/>process trades"]
        RENDER["render()<br/>visualize results"]
    end
    
    subgraph "State Management"
        PRICE["price array<br/>market data"]
        POSI["posi_l list<br/>position tracking"]
        TRANS["transaction_details<br/>DataFrame"]
        REWARD["reward tracking<br/>fluctuant + realized"]
    end
    
    INIT --> RESET
    RESET --> STEP
    STEP --> RENDER
    
    STEP --> PRICE
    STEP --> POSI
    STEP --> TRANS
    STEP --> REWARD
```

The environment initializes with market data and maintains position tracking through a list structure. Each trading action generates detailed transaction records.

**Sources:** [trading_env/envs/backtest_v0.py:11-85]()

### Action Processing

The `step()` method in `backtest_v0` handles three action types with position-aware logic:

- **Action 0 (Hold):** Maintains current position, calculates fluctuating rewards
- **Action 1 (Buy/Long):** Opens long positions or covers short positions  
- **Action 2 (Sell/Short):** Opens short positions or covers long positions

```mermaid
flowchart TD
    ACTION["step(action)"]
    
    ACTION --> CHECK_BUY{"action == 1"}
    ACTION --> CHECK_SELL{"action == 2"}
    ACTION --> CHECK_HOLD{"action == 0"}
    
    CHECK_BUY -->|"max_position > position >= 0"| NEW_LONG["Open/Increase Long<br/>lines 92-117"]
    CHECK_BUY -->|"position < 0"| COVER_SHORT["Cover Short Position<br/>lines 147-171"]
    
    CHECK_SELL -->|"-max_position < position <= 0"| NEW_SHORT["Open/Increase Short<br/>lines 119-145"]
    CHECK_SELL -->|"position > 0"| COVER_LONG["Cover Long Position<br/>lines 173-197"]
    
    CHECK_HOLD --> MAINTAIN["Maintain Position<br/>lines 204-215"]
    
    NEW_LONG --> RECORD["Record Transaction<br/>transaction_details"]
    COVER_SHORT --> RECORD
    NEW_SHORT --> RECORD
    COVER_LONG --> RECORD
    MAINTAIN --> UPDATE["Update Rewards"]
    
    RECORD --> DONE_CHECK{"Check if Done<br/>lines 220-316"}
    UPDATE --> DONE_CHECK
```

**Sources:** [trading_env/envs/backtest_v0.py:86-334]()

## backtest_v1 Implementation

The `backtest_v1` environment provides advanced backtesting with array-based tracking and segmented data processing.

### Advanced Data Management

```mermaid
graph TB
    subgraph "Data Segmentation"
        DF["Input DataFrame<br/>df parameter"]
        BEGIN["begin_fs<br/>serial_number==0 records"]
        CHOICE["_choice_section()<br/>lines 72-84"]
        SEGMENT["df_section<br/>daily data segment"]
    end
    
    subgraph "Array-Based Tracking"
        POSI_ARR["posi_arr<br/>position array"]
        VAR_ARR["posi_variation_arr<br/>position changes"]
        ENTRY_ARR["posi_entry_cover_arr<br/>entry/cover flags"]
        PRICE_ARR["price_mean_arr<br/>average prices"]
        REWARD_ARR["reward_arr<br/>reward calculations"]
    end
    
    DF --> BEGIN
    BEGIN --> CHOICE
    CHOICE --> SEGMENT
    
    SEGMENT --> POSI_ARR
    SEGMENT --> VAR_ARR
    SEGMENT --> ENTRY_ARR
    SEGMENT --> PRICE_ARR
    SEGMENT --> REWARD_ARR
```

The environment segments data by trading days using `serial_number` fields and maintains comprehensive arrays for all trading metrics.

**Sources:** [trading_env/envs/backtest_v1.py:72-84](), [trading_env/envs/backtest_v1.py:95-105]()

### Enhanced Observation Space

The `backtest_v1` environment provides extended observations including position and transaction information:

```python
# Observation components from reset() method
obs_return = np.concatenate((
    obs_state,                    # market features
    obs_posi[:, np.newaxis],      # current positions
    obs_posi_var[:, np.newaxis],  # position variations
    obs_posi_entry_cover[:, np.newaxis],  # entry/cover flags
    obs_price[:, np.newaxis],     # current prices
    obs_price_mean[:, np.newaxis], # average prices
    obs_reward_fluctuant[:, np.newaxis], # fluctuating rewards
    obs_makereal[:, np.newaxis],  # realized reward flags
    obs_reward[:, np.newaxis]     # actual rewards
), axis=1)
```

**Sources:** [trading_env/envs/backtest_v1.py:121-132](), [trading_env/envs/backtest_v1.py:267-278]()

## Backtesting Workflow

The typical backtesting workflow involves systematic data processing with comprehensive reporting:

```mermaid
sequenceDiagram
    participant User
    participant Factory as "trading_env.make"
    participant BacktestEnv as "backtest_v1"
    participant Agent as "Trading Strategy"
    
    User->>Factory: "make(env_id='backtest_v1', df=data, ...)"
    Factory->>BacktestEnv: "Create backtest environment"
    Factory-->>User: "Return env"
    
    loop "For each trading day segment"
        User->>BacktestEnv: "reset()"
        BacktestEnv->>BacktestEnv: "_choice_section()"
        BacktestEnv-->>User: "initial_observation"
        
        loop "Process segment data"
            User->>Agent: "Get action for observation"
            Agent-->>User: "action (0/1/2)"
            User->>BacktestEnv: "step(action)"
            BacktestEnv->>BacktestEnv: "Update arrays and tracking"
            BacktestEnv-->>User: "(obs, reward, done, info)"
            
            alt "Visualization needed"
                User->>BacktestEnv: "render()"
                BacktestEnv-->>User: "Display plots"
            end
        end
        
        alt "Segment complete"
            BacktestEnv->>BacktestEnv: "Generate transaction_details"
            BacktestEnv-->>User: "Complete segment info"
        end
    end
    
    Note over User,BacktestEnv: "All segments processed<br/>backtest_done = True"
```

**Sources:** [trading_env/envs/backtest_v1.py:63-84](), [trading_env/envs/backtest_v1.py:186-280]()

## Key Differences from Training Environments

Backtesting environments are optimized for evaluation rather than learning:

| Aspect | Training Environments | Backtesting Environments |
|--------|----------------------|--------------------------|
| **Data Usage** | Episodic sampling | Systematic full-dataset processing |
| **Tracking** | Basic reward tracking | Comprehensive transaction records |
| **Segmentation** | Random episodes | Structured by trading days |
| **Reporting** | Minimal | Detailed DataFrame outputs |
| **Visualization** | Optional rendering | Advanced multi-panel plots |
| **Performance Focus** | Learning efficiency | Evaluation accuracy |

**Sources:** [trading_env/envs/backtest_v0.py:60-85](), [trading_env/envs/backtest_v1.py:226-237]()

## Transaction Detail Recording

Both backtesting environments maintain detailed transaction records, with `backtest_v1` providing more comprehensive tracking:

```mermaid
graph LR
    subgraph "Transaction Fields"
        STEP["step index"]
        TIME["datetime"]
        ACTION["transact type"]
        PRICE["execution price"]
        POSITION["position size"]
        REWARD["reward calculation"]
    end
    
    subgraph "backtest_v0 Records"
        TD0["transaction_details<br/>DataFrame"]
        TD0 --> STEP
        TD0 --> TIME
        TD0 --> ACTION
        TD0 --> PRICE
        TD0 --> POSITION
        TD0 --> REWARD
    end
    
    subgraph "backtest_v1 Arrays"
        ARR["Comprehensive Arrays"]
        ARR --> POSI["posi_arr"]
        ARR --> VAR["posi_variation_arr"]
        ARR --> ENTRY["posi_entry_cover_arr"]
        ARR --> MEAN["price_mean_arr"]
        ARR --> FLUC["reward_fluctuant_arr"]
        ARR --> REAL["reward_makereal_arr"]
    end
```

**Sources:** [trading_env/envs/backtest_v0.py:106-117](), [trading_env/envs/backtest_v1.py:226-237]()

---

# Page: Visualization and Rendering

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fig/render.gif](fig/render.gif)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This page covers the visualization and rendering capabilities of TradingGym environments, focusing on how trading data, positions, rewards, and market actions are displayed through interactive matplotlib plots. The rendering system provides real-time visual feedback during training and backtesting to help understand agent behavior and market dynamics.

For information about the core trading mechanics being visualized, see [Core Trading Environment](#3). For details about environment types and their specific rendering behaviors, see [Environment Types](#4).

## Rendering System Overview

The TradingGym rendering system is built around matplotlib and provides multi-panel visualizations that display:
- Price movements and market data
- Agent positions and position changes  
- Reward calculations (both fluctuating and realized)
- Trading signals with buy/sell markers
- Feature data used by the agent

```mermaid
graph TD
    subgraph "Render System Architecture"
        RENDER["render()"] --> INIT_CHECK["render_on == 0?"]
        INIT_CHECK -->|Yes| SETUP["Setup matplotlib figures"]
        INIT_CHECK -->|No| UPDATE["Update existing plots"]
        
        SETUP --> STYLE["matplotlib.style.use('dark_background')"]
        STYLE --> CREATE_FIGS["Create figure with 3 axes"]
        CREATE_FIGS --> PLOT_INIT["_plot_trading()"]
        
        UPDATE --> REMOVE_OLD["Remove previous plot elements"]
        REMOVE_OLD --> PLOT_UPDATE["_plot_trading()"]
        
        PLOT_INIT --> DISPLAY["plt.show()"]
        PLOT_UPDATE --> DISPLAY
        
        DISPLAY --> SAVE_CHECK["save parameter?"]
        SAVE_CHECK -->|Yes| SAVE_FILE["fig.savefig()"]
        SAVE_CHECK -->|No| END_RENDER["End"]
        SAVE_FILE --> END_RENDER
    end
    
    subgraph "Plot Generation"
        PLOT_TRADING["_plot_trading()"] --> PRICE_PLOT["Plot price line"]
        PLOT_TRADING --> FEATURE_PLOTS["Plot feature data"]
        PLOT_TRADING --> POSITION_PLOTS["Plot position areas"]
        PLOT_TRADING --> REWARD_PLOTS["Plot reward areas"]
        PLOT_TRADING --> TRADE_MARKERS["Generate trade markers"]
        
        TRADE_MARKERS --> COLOR_GEN["_gen_trade_color()"]
        COLOR_GEN --> BUY_MARKERS["Buy markers (^)"]
        COLOR_GEN --> SELL_MARKERS["Sell markers (v)"]
    end
```

Sources: [trading_env/envs/training_v1.py:333-381]()

## Render Method Implementation

The `render()` method in the `trading_env` class handles both initial setup and dynamic updates of the visualization. It uses a state-based approach with the `render_on` flag to distinguish between first-time initialization and subsequent updates.

### Initial Setup Process

On first call (`render_on == 0`), the method:
1. Sets matplotlib to dark background style
2. Creates a figure with three vertically-stacked axes
3. Configures subplot positioning and grid styling
4. Generates color schemes for features
5. Calls `_plot_trading()` to create initial plots

```mermaid
graph LR
    subgraph "Figure Layout Structure"
        FIG["plt.figure(figsize=(15,8))"] --> AX1["ax (rect1): Price & Trading Signals"]
        FIG --> AX2["ax2 (rect2): Positions & Rewards"] 
        FIG --> AX3["ax3 (rect3): Feature Data"]
        
        AX1 --> RECT1["[0.1, 0.4, 0.8, 0.55]"]
        AX2 --> RECT2["[0.1, 0.2, 0.8, 0.2]"]
        AX3 --> RECT3["[0.1, 0.05, 0.8, 0.15]"]
    end
    
    subgraph "Axis Content"
        AX1 --> PRICE_LINE["Price plot (blue line)"]
        AX1 --> OBS_BOX["Observation window (yellow box)"]
        AX1 --> BUY_SCATTER["Buy signals (^ markers)"]
        AX1 --> SELL_SCATTER["Sell signals (v markers)"]
        
        AX2 --> POSITION_FILL["Position areas (long/short)"]
        AX2 --> REWARD_FILL["Reward areas (profit/loss)"]
        AX2 --> FLUC_REWARD["Fluctuating reward areas"]
        
        AX3 --> FEATURE_LINES["Feature plots (gradient colors)"]
    end
```

Sources: [trading_env/envs/training_v1.py:334-361]()

### Dynamic Update Process  

For subsequent calls (`render_on == 1`), the method:
1. Removes all existing plot elements from previous frames
2. Regenerates plots with current data through `_plot_trading()`
3. Updates axis limits and redraws the display
4. Optionally saves the frame to file

Sources: [trading_env/envs/training_v1.py:363-381]()

## Plot Components and Data Visualization

The `_plot_trading()` method creates multiple visualization layers that work together to provide comprehensive market and trading state information.

### Price and Market Data Visualization

The main price plot displays:
- **Price Line**: Current market price as a blue line `(0, 0.68, 0.95, 0.9)`
- **Observation Window**: Yellow rectangular overlay showing the current observation window used by the agent
- **Feature Data**: Multiple colored lines in the bottom panel showing additional market features

| Plot Element | Location | Data Source | Visual Style |
|--------------|----------|-------------|--------------|
| Price Line | Top panel (ax) | `self.price[:self.step_st+self.obs_len]` | Blue line, zorder=1 |
| Observation Box | Top panel (ax) | `self.obs_price` min/max | Yellow rectangle overlay |
| Feature Lines | Bottom panel (ax3) | `self.obs_features` columns | Gradient colors yellow→cyan |

Sources: [trading_env/envs/training_v1.py:285-298](), [trading_env/envs/training_v1.py:352]()

### Position and Reward Visualization

The middle panel shows position and reward information through filled areas:

```mermaid
graph TD
    subgraph "Middle Panel (ax2) Components"
        MIDDLE["Middle Panel Visualization"] --> POS_LONG["Long Position Areas"]
        MIDDLE --> POS_SHORT["Short Position Areas"] 
        MIDDLE --> REWARD_POS["Positive Reward Areas"]
        MIDDLE --> REWARD_NEG["Negative Reward Areas"]
        MIDDLE --> FLUC_POS["Positive Fluctuating Rewards"]
        MIDDLE --> FLUC_NEG["Negative Fluctuating Rewards"]
        
        POS_LONG --> LONG_COLOR["Orange (1, 0.5, 0, 0.2/0.9)"]
        POS_SHORT --> SHORT_COLOR["Blue (0, 0.5, 1, 0.2/0.9)"]
        REWARD_POS --> RED_COLOR["Red (1, 0, 0, 0.2/0.9)"]
        REWARD_NEG --> GREEN_COLOR["Green (0, 1, 0, 0.2/0.9)"]
        FLUC_POS --> YELLOW_COLOR["Yellow (1, 0.8, 0, 0.2/0.9)"]
        FLUC_NEG --> CYAN_COLOR["Cyan (0, 1, 0.8, 0.2/0.9)"]
    end
    
    subgraph "Data Sources"
        POSI_ARR["self.posi_arr"] --> POS_LONG
        POSI_ARR --> POS_SHORT
        REWARD_ARR["self.reward_arr.cumsum()"] --> REWARD_POS
        REWARD_ARR --> REWARD_NEG
        FLUC_ARR["self.reward_fluctuant_arr"] --> FLUC_POS
        FLUC_ARR --> FLUC_NEG
    end
```

Sources: [trading_env/envs/training_v1.py:299-318]()

### Trading Signal Markers

Buy and sell signals are displayed as scatter plot markers with context-aware coloring:

- **Buy Signals**: Upward triangles (`^`) with red edge colors
- **Sell Signals**: Downward triangles (`v`) with green edge colors  
- **Marker Colors**: Determined by `_gen_trade_color()` based on entry/cover status

The color coding system differentiates between:
- **Long Entry**: `(1, 0, 0, 0.5)` - Red fill for new long positions
- **Long Cover**: `(1, 1, 1, 0.5)` - White fill for closing long positions  
- **Short Entry**: `(0, 1, 0, 0.5)` - Green fill for new short positions
- **Short Cover**: `(1, 1, 1, 0.5)` - White fill for closing short positions

Sources: [trading_env/envs/training_v1.py:320-330](), [trading_env/envs/training_v1.py:273-282]()

## Interactive Features and Controls

The rendering system provides several interactive capabilities:

### Real-time Updates
- Uses `plt.ion()` for interactive mode enabling dynamic plot updates
- `plt.pause(0.0001)` provides minimal delay between frame updates
- Automatic axis limit adjustment to accommodate new data points

### File Output Options
The `save` parameter enables frame-by-frame image output:
- Saves PNG files to `fig/` directory with sequential naming based on `self.t_index`
- Filename format: `fig/{t_index}.png`
- Compatible with creating animation sequences from saved frames

```mermaid
sequenceDiagram
    participant ENV as "trading_env"
    participant RENDER as "render()"
    participant PLT as "matplotlib"
    participant FILE as "File System"
    
    ENV->>RENDER: render(save=True)
    
    alt First call (render_on == 0)
        RENDER->>PLT: style.use('dark_background')
        RENDER->>PLT: figure(figsize=(15,8))
        RENDER->>RENDER: _plot_trading()
        RENDER->>PLT: show()
    else Update call (render_on == 1)
        RENDER->>PLT: remove previous elements
        RENDER->>RENDER: _plot_trading()
        RENDER->>PLT: pause(0.0001)
    end
    
    alt save=True
        RENDER->>FILE: fig.savefig(f'fig/{t_index}.png')
    end
```

Sources: [trading_env/envs/training_v1.py:357](), [trading_env/envs/training_v1.py:361](), [trading_env/envs/training_v1.py:380](), [trading_env/envs/training_v1.py:381]()

## Integration with Environment State

The rendering system is tightly integrated with the environment's internal state tracking:

### State Variables Used for Visualization
- `self.price`: Market price data for the main price line
- `self.posi_arr`: Position array for position visualization  
- `self.reward_arr`: Realized rewards for cumulative reward plots
- `self.reward_fluctuant_arr`: Unrealized P&L for fluctuating reward areas
- `self.obs_features`: Feature data for the bottom panel plots
- Date information from `self.df_sample['datetime']` for plot titles

### Observation Window Highlighting
The yellow observation box visually indicates the current data window being used by the agent for decision making, calculated from:
- X-position: `self.step_st` to `self.step_st + self.obs_len`  
- Y-position: `self.obs_price.min()` to `self.obs_price.max()`

This provides immediate visual feedback about which portion of the historical data the agent can currently observe.

Sources: [trading_env/envs/training_v1.py:291-297](), [trading_env/envs/training_v1.py:344]()

---

# Page: Working with Data

# Working with Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/SGXTWsample.h5](dataset/SGXTWsample.h5)
- [trading_env/test/data/SGXTWsample.csv](trading_env/test/data/SGXTWsample.csv)

</details>



This document covers data requirements, formats, and preprocessing for TradingGym environments. It explains how to work with the provided sample datasets and how to prepare your own market data for training and backtesting. For information about the actual trading environment interface and observations, see [Core Trading Environment](#3). For API details on data-related parameters, see [trading_env.make()](#7.1).

## Data Requirements and Formats

TradingGym accepts market data in two primary formats: CSV files and HDF5 files. The data must be structured as time-series market data with specific required columns.

### Required Data Structure

The trading environments expect pandas DataFrames with datetime indexing and specific column requirements:

| Column Type | Description | Required |
|-------------|-------------|----------|
| Price data | OHLC (Open, High, Low, Close) prices | Yes |
| Volume data | Trading volume information | Yes |
| Timestamp | Datetime index for time-series alignment | Yes |
| Serial number | Day segmentation identifier | For backtesting |

### Data Processing Pipeline

```mermaid
flowchart TD
    RAW["Raw Data Sources"] --> LOAD["Data Loading"]
    SAMPLE["Sample Datasets<br/>SGXTWsample.*"] --> LOAD
    
    LOAD --> PANDAS["pandas DataFrame<br/>datetime indexing"]
    PANDAS --> VALIDATE["Data Validation<br/>required columns check"]
    VALIDATE --> SEGMENT["Data Segmentation<br/>serial_number for days"]
    
    SEGMENT --> WINDOW["Sliding Window<br/>obs_data_len parameter"]
    WINDOW --> FEATURES["Feature Selection<br/>feature_names list"]
    FEATURES --> NORMALIZE["Optional Normalization<br/>fluc_div scaling"]
    
    NORMALIZE --> STATE["Agent Observations<br/>feature arrays"]
    
    subgraph "Configuration"
        PARAMS["Environment Parameters<br/>obs_data_len, feature_names"]
        SCALING["Scaling Parameters<br/>fluc_div"]
    end
    
    PARAMS --> WINDOW
    PARAMS --> FEATURES
    SCALING --> NORMALIZE
```

**Data Processing Pipeline Overview**

Sources: Based on system architecture diagrams showing data flow from raw sources through preprocessing to agent observations.

## Sample Datasets

TradingGym includes sample datasets for getting started and testing. These datasets follow the naming pattern `SGXTWsample.*` and contain preprocessed market data.

### Sample Data Characteristics

The sample datasets demonstrate the expected data format and structure:

- **Time-series format**: Datetime-indexed pandas DataFrames
- **Market data columns**: Price and volume information
- **Segmentation**: Day-based segmentation using serial numbers
- **Feature compatibility**: Compatible with default feature extraction

### Using Sample Data

```mermaid
graph LR
    SAMPLE["Sample Data Files<br/>SGXTWsample.*"] --> FACTORY["trading_env.make()"]
    FACTORY --> ENV["Trading Environment"]
    
    subgraph "Environment Types"
        TRAIN["training_v0/v1"]
        BACKTEST["backtest_v0/v1"]
    end
    
    ENV --> TRAIN
    ENV --> BACKTEST
    
    TRAIN --> AGENT["RL Agent Training"]
    BACKTEST --> RESULTS["Backtesting Results"]
```

**Sample Data Usage Flow**

Sources: Based on system architecture diagrams showing sample data integration with environment factory.

## Data Preprocessing

### Validation and Quality Checks

The system performs several validation steps on input data:

1. **Column Validation**: Checks for required price and volume columns
2. **Index Validation**: Ensures proper datetime indexing
3. **Data Integrity**: Validates numerical data types and ranges
4. **Temporal Consistency**: Verifies chronological ordering

### Segmentation System

Data segmentation enables day-based processing for backtesting:

```mermaid
graph TD
    TIMESERIES["Time Series Data<br/>continuous timestamps"] --> SEGMENT["Day Segmentation"]
    
    SEGMENT --> DAY1["Day 1<br/>serial_number=1"]
    SEGMENT --> DAY2["Day 2<br/>serial_number=2"]
    SEGMENT --> DAYN["Day N<br/>serial_number=N"]
    
    DAY1 --> BACKTEST1["Backtest Segment 1"]
    DAY2 --> BACKTEST2["Backtest Segment 2"]
    DAYN --> BACKTESTN["Backtest Segment N"]
    
    subgraph "Segmentation Logic"
        SERIAL["serial_number column"]
        GROUPBY["DataFrame groupby operations"]
    end
    
    SERIAL --> SEGMENT
    GROUPBY --> SEGMENT
```

**Data Segmentation for Backtesting**

Sources: Based on system architecture diagrams showing data segmentation using serial_number for days.

## Feature Engineering

### Sliding Window Processing

Feature extraction uses configurable sliding windows:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `obs_data_len` | Window size for observations | Environment-specific |
| `feature_names` | List of columns to include as features | All numeric columns |
| `fluc_div` | Normalization scaling factor | Optional |

### Feature Selection and Normalization

```mermaid
flowchart LR
    INPUT["Raw Market Data<br/>OHLC, Volume, etc."] --> WINDOW["Sliding Window<br/>obs_data_len rows"]
    
    WINDOW --> SELECT["Feature Selection<br/>feature_names filter"]
    SELECT --> SCALE["Optional Scaling<br/>fluc_div normalization"]
    
    SCALE --> OUTPUT["Feature Arrays<br/>for agent observations"]
    
    subgraph "Configuration"
        OBSLEN["obs_data_len parameter"]
        FEATURES["feature_names list"]
        SCALING["fluc_div scaling"]
    end
    
    OBSLEN --> WINDOW
    FEATURES --> SELECT
    SCALING --> SCALE
```

**Feature Engineering Pipeline**

Sources: Based on system architecture diagrams showing feature extraction process with sliding windows and normalization.

## Preparing Your Own Data

### Data Format Requirements

To use custom market data with TradingGym:

1. **File Formats**: CSV or HDF5 files
2. **DataFrame Structure**: pandas DataFrame with datetime index
3. **Required Columns**: Price data (OHLC) and volume information
4. **Optional Columns**: Additional market indicators or features

### Data Preparation Checklist

| Requirement | Description | Validation |
|-------------|-------------|------------|
| Datetime Index | Proper timestamp indexing | `df.index.dtype` |
| Numeric Columns | Price and volume as numeric types | `df.dtypes` |
| No Missing Values | Handle NaN values appropriately | `df.isnull().sum()` |
| Chronological Order | Time-series sorted by datetime | `df.index.is_monotonic_increasing` |
| Consistent Frequency | Regular time intervals (optional) | `df.index.freq` |

### Integration with Environments

```mermaid
graph TD
    CUSTOM["Custom Data<br/>CSV/HDF5"] --> LOAD["pandas.read_csv()<br/>pandas.read_hdf5()"]
    
    LOAD --> VALIDATE["Data Validation<br/>check requirements"]
    VALIDATE --> PREPARE["Data Preparation<br/>format alignment"]
    
    PREPARE --> FACTORY["trading_env.make()<br/>df parameter"]
    FACTORY --> ENV["Trading Environment<br/>ready for training"]
    
    subgraph "Data Sources"
        CSV["CSV Files"]
        HDF5["HDF5 Files"]
        DF["pandas DataFrame"]
    end
    
    CSV --> CUSTOM
    HDF5 --> CUSTOM
    DF --> FACTORY
```

**Custom Data Integration Process**

Sources: Based on system architecture diagrams showing data sources and environment factory integration.

The data preparation process ensures compatibility with TradingGym's feature extraction and environment initialization systems, enabling seamless integration of custom market data for both training and backtesting scenarios.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/__init__.py](trading_env/__init__.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document provides complete API documentation for all public functions, classes, and methods in TradingGym. This reference covers the factory functions for creating environments and the core trading environment interface that implements the standard reinforcement learning environment protocol.

For getting started guides and examples, see [Getting Started](#2). For detailed explanations of environment behavior and concepts, see [Core Trading Environment](#3).

## Factory Functions

### trading_env.make()

Creates and returns a trading environment instance based on the specified environment ID and configuration parameters.

```python
def make(env_id, obs_data_len, step_len, df, fee, 
         deal_col_name='price', feature_names=['price', 'volume'], 
         *args, **kwargs)
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `env_id` | str | Yes | - | Environment identifier (e.g., 'training_v1', 'backtest_v1') |
| `obs_data_len` | int | Yes | - | Length of observation window in timesteps |
| `step_len` | int | Yes | - | Number of timesteps to advance on each step |
| `df` | pandas.DataFrame | Yes | - | Market data with required columns |
| `fee` | float | Yes | - | Transaction fee per trade |
| `deal_col_name` | str | No | 'price' | Column name for calculating rewards |
| `feature_names` | list[str] | No | ['price', 'volume'] | List of column names to use as features |
| `max_position` | int | No | 5 | Maximum position size (long or short) |
| `return_transaction` | bool | No | True | Whether to include transaction details in observations |
| `fluc_div` | float | No | 100.0 | Scaling factor for fluctuation rewards |
| `gameover_limit` | int | No | 5 | Limit for gameover conditions |

**Returns:**
- `trading_env`: Configured trading environment instance

**Raises:**
- `AssertionError`: If `env_id` is not available, or required DataFrame columns are missing

**Data Requirements:**
The DataFrame `df` must contain:
- `serial_number`: Integer column identifying trading days (resets to 0 each day)
- Column specified by `deal_col_name`: Price data for reward calculation
- All columns listed in `feature_names`: Feature data for observations

```mermaid
graph TD
    MAKE["make()"] --> VALIDATE["Validate Parameters"]
    VALIDATE --> CHECK_ENV["Check env_id in available_envs()"]
    VALIDATE --> CHECK_COLS["Check DataFrame columns"]
    CHECK_ENV --> GET_CLASS["Get environment class"]
    CHECK_COLS --> GET_CLASS
    GET_CLASS --> INSTANTIATE["Instantiate trading_env"]
    INSTANTIATE --> RETURN["Return environment"]
    
    CHECK_ENV --> ERROR1["AssertionError: Invalid env_id"]
    CHECK_COLS --> ERROR2["AssertionError: Missing columns"]
```

**Example:**
```python
import pandas as pd
import trading_env

# Load data with required columns
df = pd.read_csv('market_data.csv')

# Create training environment
env = trading_env.make(
    env_id='training_v1',
    obs_data_len=60,
    step_len=1,
    df=df,
    fee=0.01,
    max_position=3
)
```

Sources: [trading_env/__init__.py:8-26]()

### trading_env.available_envs()

Returns a list of available environment identifiers that can be used with `make()`.

```python
def available_envs()
```

**Returns:**
- `list[str]`: List of available environment IDs

**Example:**
```python
import trading_env

envs = trading_env.available_envs()
print(envs)  # ['training_v0', 'training_v1', 'backtest_v0', 'backtest_v1']
```

Sources: [trading_env/__init__.py:3-6]()

## Trading Environment Interface

### trading_env Class

The core trading environment class that implements the standard reinforcement learning environment interface. All environment versions follow this interface pattern.

```mermaid
graph TD
    INIT["__init__()"] --> RESET["reset()"]
    RESET --> STEP["step(action)"]
    STEP --> DONE{Episode Done?}
    DONE -->|No| STEP
    DONE -->|Yes| RESET
    STEP --> RENDER["render()"]
    
    subgraph "Internal State"
        POSITION["position tracking"]
        REWARDS["reward calculation"] 
        TRANSACTIONS["transaction recording"]
    end
    
    STEP --> POSITION
    STEP --> REWARDS
    STEP --> TRANSACTIONS
```

Sources: [trading_env/envs/training_v1.py:12-67]()

### \_\_init\_\_()

Initializes a new trading environment instance with specified configuration.

```python
def __init__(self, env_id, obs_data_len, step_len, df, fee, 
             max_position=5, deal_col_name='price', 
             feature_names=['price', 'volume'], 
             return_transaction=True, fluc_div=100.0, 
             gameover_limit=5, *args, **kwargs)
```

**Key Instance Variables:**
- `action_space`: Integer (3) - Number of available actions
- `action_describe`: Dict mapping actions to descriptions (0:'do nothing', 1:'long', 2:'short')
- `observation_space`: numpy.ndarray - Shape of observation space
- `using_feature`: List of feature column names
- `max_position`: Maximum position size in either direction

Sources: [trading_env/envs/training_v1.py:13-66]()

### reset()

Resets the environment to initial state and returns the first observation.

```python
def reset()
```

**Returns:**
- `numpy.ndarray`: Initial observation array

**Behavior:**
1. Randomly selects a trading day segment from the data
2. Initializes all position and reward tracking arrays to zero
3. Sets up observation window at the beginning of the selected segment
4. Returns concatenated observation features based on `return_transaction` setting

**Observation Structure:**
When `return_transaction=True`, observations include:
- Market features (specified by `feature_names`)
- Current position
- Position variation
- Position entry/cover status
- Current price
- Average price
- Fluctuation rewards
- Realized rewards
- Total rewards

```mermaid
graph TD
    RESET["reset()"] --> SELECT["_random_choice_section()"]
    SELECT --> INIT_ARRAYS["Initialize tracking arrays"]
    INIT_ARRAYS --> ZERO_POS["Set positions to zero"]
    ZERO_POS --> CALC_OBS["Calculate initial observations"]
    CALC_OBS --> CONCAT{return_transaction?}
    CONCAT -->|True| FULL_OBS["Concatenate all features"]
    CONCAT -->|False| BASIC_OBS["Return basic features only"]
    FULL_OBS --> RETURN_OBS["Return observation"]
    BASIC_OBS --> RETURN_OBS
```

Sources: [trading_env/envs/training_v1.py:78-126]()

### step()

Executes one step in the environment using the provided action.

```python
def step(action)
```

**Parameters:**
- `action` (int): Action to take (0=hold, 1=long/buy, 2=short/sell)

**Returns:**
- `tuple`: (observation, reward, done, info)
  - `observation` (numpy.ndarray): Next state observation
  - `reward` (float): Sum of rewards for the current step
  - `done` (bool): Whether the episode has ended
  - `info` (pandas.DataFrame or None): Transaction details if episode ended

**Action Processing Logic:**

| Current Position | Action | Result |
|------------------|--------|--------|
| 0 (neutral) | 1 (long) | Open long position |
| 0 (neutral) | 2 (short) | Open short position |
| > 0 (long) | 1 (long) | Increase long position (if under max) |
| > 0 (long) | 2 (short) | Close long position |
| < 0 (short) | 1 (long) | Close short position |
| < 0 (short) | 2 (short) | Increase short position (if under max) |
| Any | 0 (hold) | Maintain current position |

**Episode Termination:**
Episode ends when there are insufficient timesteps remaining for the next observation window. At termination, all positions are automatically closed and final transaction details are recorded.

```mermaid
graph TD
    STEP_START["step(action)"] --> UPDATE_OBS["Update observations"]
    UPDATE_OBS --> CHECK_DONE{Sufficient data remaining?}
    CHECK_DONE -->|No| FORCE_CLOSE["Close all positions"]
    CHECK_DONE -->|Yes| PROCESS_ACTION["Process action"]
    
    PROCESS_ACTION --> ACTION_TYPE{Action type}
    ACTION_TYPE -->|0| HOLD["_stayon()"]
    ACTION_TYPE -->|1| LONG_LOGIC["Long logic"]
    ACTION_TYPE -->|2| SHORT_LOGIC["Short logic"]
    
    LONG_LOGIC --> CUR_POS{Current position}
    CUR_POS -->|0| OPEN_LONG["_long() - open"]
    CUR_POS -->|>0| INC_LONG["_long() - increase"]
    CUR_POS -->|<0| COVER_SHORT["_short_cover()"]
    
    SHORT_LOGIC --> CUR_POS2{Current position}
    CUR_POS2 -->|0| OPEN_SHORT["_short() - open"]
    CUR_POS2 -->|<0| INC_SHORT["_short() - increase"]
    CUR_POS2 -->|>0| COVER_LONG["_long_cover()"]
    
    HOLD --> CALC_REWARD["Calculate rewards"]
    OPEN_LONG --> CALC_REWARD
    INC_LONG --> CALC_REWARD
    COVER_SHORT --> CALC_REWARD
    OPEN_SHORT --> CALC_REWARD
    INC_SHORT --> CALC_REWARD
    COVER_LONG --> CALC_REWARD
    FORCE_CLOSE --> CALC_REWARD
    
    CALC_REWARD --> RETURN_STEP["Return (obs, reward, done, info)"]
```

Sources: [trading_env/envs/training_v1.py:177-271]()

### render()

Visualizes the current trading state using matplotlib.

```python
def render(save=False)
```

**Parameters:**
- `save` (bool): Whether to save the plot as PNG file

**Visualization Components:**
1. **Price Chart**: Main candlestick/line plot of market prices
2. **Observation Window**: Highlighted rectangle showing current observation range
3. **Position Tracking**: Area plots showing long/short positions over time
4. **Reward Visualization**: Cumulative reward progression
5. **Trade Markers**: Scatter points indicating buy/sell transactions
6. **Feature Plots**: Additional subplot showing feature data

**Display Setup:**
- Uses dark background matplotlib style
- Three subplots: main price chart, position/rewards, features
- Interactive display with real-time updates during training
- Optional PNG export to 'fig/' directory

```mermaid
graph TD
    RENDER["render(save)"] --> FIRST_CALL{First render call?}
    FIRST_CALL -->|Yes| SETUP_PLOT["Setup matplotlib figures"]
    FIRST_CALL -->|No| UPDATE_PLOT["Remove previous plots"]
    
    SETUP_PLOT --> DARK_STYLE["Set dark_background style"]
    DARK_STYLE --> CREATE_SUBPLOTS["Create 3 subplots"]
    CREATE_SUBPLOTS --> PLOT_COMPONENTS["_plot_trading()"]
    
    UPDATE_PLOT --> REMOVE_OLD["Remove old plot elements"]
    REMOVE_OLD --> PLOT_COMPONENTS
    
    PLOT_COMPONENTS --> PRICE_PLOT["Plot price line"]
    PLOT_COMPONENTS --> POSITION_PLOT["Plot positions"]
    PLOT_COMPONENTS --> REWARD_PLOT["Plot rewards"]
    PLOT_COMPONENTS --> TRADE_MARKERS["Plot trade markers"]
    PLOT_COMPONENTS --> OBSERVATION_BOX["Highlight observation window"]
    
    PRICE_PLOT --> SAVE_CHECK{save parameter?}
    POSITION_PLOT --> SAVE_CHECK
    REWARD_PLOT --> SAVE_CHECK
    TRADE_MARKERS --> SAVE_CHECK
    OBSERVATION_BOX --> SAVE_CHECK
    
    SAVE_CHECK -->|True| SAVE_PNG["Save to fig/ directory"]
    SAVE_CHECK -->|False| DISPLAY["Show interactive plot"]
    
    SAVE_PNG --> DISPLAY
```

Sources: [trading_env/envs/training_v1.py:333-381]()

## Internal Methods

The trading environment includes several internal methods that handle position management and reward calculation. These are not part of the public API but are important for understanding environment behavior.

### Position Management

- `_long()`: Opens or increases long positions
- `_short()`: Opens or increases short positions  
- `_long_cover()`: Closes long positions
- `_short_cover()`: Closes short positions
- `_stayon()`: Maintains current position without changes

### Visualization Helpers

- `_plot_trading()`: Creates all plot components for rendering
- `_gen_trade_color()`: Generates colors for trade markers based on trade type
- `_random_choice_section()`: Randomly selects a trading day segment for episodes

Sources: [trading_env/envs/training_v1.py:68-77](), [trading_env/envs/training_v1.py:129-176](), [trading_env/envs/training_v1.py:273-331]()

## Usage Patterns

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "trading_env.make" as Factory
    participant "Environment" as Env
    
    User->>Factory: make(env_id, params...)
    Factory->>Env: __init__(params...)
    Factory-->>User: env instance
    
    User->>Env: reset()
    Env-->>User: initial_observation
    
    loop "Training Episode"
        User->>Env: step(action)
        Env->>Env: Process action & update state
        Env-->>User: (obs, reward, done, info)
        
        opt "Visualization"
            User->>Env: render()
        end
        
        alt "Episode continues"
            Note over User,Env: Continue loop
        else "Episode done"
            User->>Env: reset()
            Env-->>User: new_initial_observation
        end
    end
```

Sources: [trading_env/__init__.py:8-26](), [trading_env/envs/training_v1.py:78-271]()

---

# Page: trading_env.make()

# trading_env.make()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/__init__.py](trading_env/__init__.py)

</details>



This document provides complete reference documentation for the `trading_env.make()` factory function, which serves as the primary entry point for creating trading environment instances in TradingGym. This function implements a registry pattern to instantiate different environment types based on the provided `env_id` parameter.

For information about specific environment types and their behavior, see [Environment Types](#4). For details about environment methods after creation, see [Environment Methods](#7.2).

## Function Overview

The `make()` function is the main factory method that creates and configures trading environment instances. It validates input parameters, resolves the appropriate environment class from the registry, and returns a configured environment ready for use.

### Factory Pattern Architecture

```mermaid
graph TD
    subgraph "Factory Function Flow"
        MAKE["make()"]
        VALIDATE["Input Validation"]
        REGISTRY["available_envs_module"]
        RESOLVE["Environment Class Resolution"]
        INSTANTIATE["Environment Instantiation"]
    end
    
    subgraph "Input Parameters"
        ENV_ID["env_id"]
        OBS_LEN["obs_data_len"]
        STEP_LEN["step_len"]
        DF["df (DataFrame)"]
        FEE["fee"]
        DEAL_COL["deal_col_name"]
        FEATURES["feature_names"]
        ARGS["*args, **kwargs"]
    end
    
    subgraph "Environment Registry"
        T0["training_v0"]
        T1["training_v1"] 
        B0["backtest_v0"]
        B1["backtest_v1"]
    end
    
    subgraph "Output"
        ENV_INSTANCE["Trading Environment Instance"]
    end
    
    ENV_ID --> MAKE
    OBS_LEN --> MAKE
    STEP_LEN --> MAKE
    DF --> MAKE
    FEE --> MAKE
    DEAL_COL --> MAKE
    FEATURES --> MAKE
    ARGS --> MAKE
    
    MAKE --> VALIDATE
    VALIDATE --> REGISTRY
    REGISTRY --> T0
    REGISTRY --> T1
    REGISTRY --> B0
    REGISTRY --> B1
    REGISTRY --> RESOLVE
    RESOLVE --> INSTANTIATE
    INSTANTIATE --> ENV_INSTANCE
```

Sources: [trading_env/__init__.py:8-26]()

## Function Signature

```python
def make(env_id, obs_data_len, step_len, df, fee, deal_col_name='price', 
         feature_names=['price', 'volume'], *args, **kwargs)
```

## Parameter Reference

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `env_id` | str | Yes | - | Environment identifier (e.g., 'training_v1', 'backtest_v0') |
| `obs_data_len` | int | Yes | - | Number of time steps in observation window |
| `step_len` | int | Yes | - | Number of time steps to advance per environment step |
| `df` | pandas.DataFrame | Yes | - | Market data with required columns |
| `fee` | float | Yes | - | Transaction fee rate (e.g., 0.001 for 0.1%) |
| `deal_col_name` | str | No | 'price' | Column name for transaction price calculation |
| `feature_names` | list[str] | No | ['price', 'volume'] | List of column names to use as features |
| `*args` | - | No | - | Additional positional arguments passed to environment |
| `**kwargs` | - | No | - | Additional keyword arguments passed to environment |

### Parameter Validation Process

```mermaid
graph TD
    subgraph "Validation Sequence"
        START["Parameter Input"]
        CHECK_ENV["Check env_id in available_envs()"]
        CHECK_DEAL["Check deal_col_name in df.columns"]
        CHECK_SERIAL["Check 'serial_number' in df.columns"]
        CHECK_FEATURES["Check all feature_names in df.columns"]
        SUCCESS["Validation Success"]
        ERROR["AssertionError Raised"]
    end
    
    START --> CHECK_ENV
    CHECK_ENV -->|"env_id not found"| ERROR
    CHECK_ENV -->|"env_id valid"| CHECK_DEAL
    CHECK_DEAL -->|"deal_col_name missing"| ERROR
    CHECK_DEAL -->|"deal_col_name exists"| CHECK_SERIAL
    CHECK_SERIAL -->|"serial_number missing"| ERROR
    CHECK_SERIAL -->|"serial_number exists"| CHECK_FEATURES
    CHECK_FEATURES -->|"feature missing"| ERROR
    CHECK_FEATURES -->|"all features exist"| SUCCESS
```

Sources: [trading_env/__init__.py:12-17]()

## Environment Resolution and Instantiation

The function uses a registry-based approach to resolve environment classes:

### Registry Resolution Process

```mermaid
graph LR
    subgraph "Environment Resolution"
        ENVS_LIST["available_envs()"]
        INDEX_LOOKUP["envs.index(env_id)"]
        MODULE_ACCESS["available_envs_module[index]"]
        CLASS_ACCESS["module.trading_env"]
        INSTANTIATION["trading_env(parameters)"]
    end
    
    ENVS_LIST --> INDEX_LOOKUP
    INDEX_LOOKUP --> MODULE_ACCESS
    MODULE_ACCESS --> CLASS_ACCESS
    CLASS_ACCESS --> INSTANTIATION
```

The resolution follows these steps:

1. **Available Environments List**: Calls `available_envs()` to get list of environment names
2. **Index Resolution**: Finds the index of the requested `env_id` in the list
3. **Module Access**: Uses the index to access the corresponding module from `available_envs_module`
4. **Class Access**: Retrieves the `trading_env` class from the resolved module
5. **Instantiation**: Creates instance with all provided parameters

Sources: [trading_env/__init__.py:12-13,19-25]()

## Required DataFrame Structure

The input DataFrame must contain specific columns for the environment to function properly:

| Column | Required | Purpose |
|--------|----------|---------|
| `serial_number` | Yes | Identifies day boundaries in the data |
| `deal_col_name` | Yes | Price column for profit/loss calculations (default: 'price') |
| `feature_names[0]` | Yes | First feature column (default: 'price') |
| `feature_names[1]` | Yes | Second feature column (default: 'volume') |
| `...` | Yes | Additional feature columns as specified |

### DataFrame Validation Flow

```mermaid
graph TD
    subgraph "DataFrame Column Validation"
        DF_INPUT["Input DataFrame"]
        CHECK_DEAL_COL["Validate deal_col_name exists"]
        CHECK_SERIAL["Validate 'serial_number' exists"]
        CHECK_FEATURES["Validate each feature_name exists"]
        VALID_DF["DataFrame Valid"]
    end
    
    DF_INPUT --> CHECK_DEAL_COL
    CHECK_DEAL_COL --> CHECK_SERIAL
    CHECK_SERIAL --> CHECK_FEATURES
    CHECK_FEATURES --> VALID_DF
```

Sources: [trading_env/__init__.py:14-17]()

## Return Value

The function returns a configured trading environment instance that implements the standard reinforcement learning interface:

- **Type**: Trading environment instance (specific class depends on `env_id`)
- **Interface**: Provides `reset()`, `step()`, `render()` methods
- **State**: Initialized but not reset (call `reset()` before first use)

## Error Conditions

The function raises `AssertionError` in the following cases:

| Condition | Error Message |
|-----------|---------------|
| Invalid `env_id` | `"env_id: {env_id} not exist. try one of {available_envs}"` |
| Missing deal column | `"deal_col not in Dataframe please define the correct column name of which column want to calculate the profit."` |
| Missing serial_number | `"need serial_number columns to know where the day start."` |
| Missing feature column | `"feature name: {feature_name} not in Dataframe."` |

## Usage Examples

### Basic Environment Creation

```python
import trading_env
import pandas as pd

# Create environment with minimal parameters
env = trading_env.make(
    env_id='training_v1',
    obs_data_len=30,
    step_len=1,
    df=market_data_df,
    fee=0.001
)
```

### Custom Feature Configuration

```python
# Create environment with custom features
env = trading_env.make(
    env_id='backtest_v1',
    obs_data_len=50,
    step_len=5,
    df=market_data_df,
    fee=0.0015,
    deal_col_name='close',
    feature_names=['open', 'high', 'low', 'close', 'volume']
)
```

Sources: [trading_env/__init__.py:8-26]()

---

# Page: Environment Methods

# Environment Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document provides a complete API reference for all methods available on TradingGym environment instances. These methods implement the standard reinforcement learning interface and provide additional functionality for trading simulation, visualization, and data access.

For information about creating environment instances, see [trading_env.make()](#7.1). For general environment concepts and usage patterns, see [Core Trading Environment](#3).

## Core RL Interface Methods

TradingGym environments implement the standard reinforcement learning interface with three primary methods that agents interact with during training and backtesting.

### Method Lifecycle Overview

```mermaid
graph TD
    START["Environment Created"] --> RESET["reset()"]
    RESET --> OBS["Return Initial Observation"]
    OBS --> STEP["step(action)"]
    STEP --> PROCESS["Process Action & Update State"]
    PROCESS --> REWARD["Calculate Rewards"]
    REWARD --> CHECK{"Episode Done?"}
    CHECK -->|No| STEP
    CHECK -->|Yes| RESET
    STEP --> RENDER["render()"]
    RENDER --> STEP
```

Sources: [trading_env/envs/training_v1.py:78-126](), [trading_env/envs/training_v1.py:177-271](), [trading_env/envs/training_v1.py:333-381]()

## reset()

Initializes a new trading episode by selecting a random data segment and resetting all internal state variables.

**Signature:**
```python
def reset(self) -> numpy.ndarray
```

**Returns:**
- `numpy.ndarray`: Initial observation array containing market features and position information

**Behavior:**
- Randomly selects a data segment using `_random_choice_section()` from available trading days
- Initializes all position arrays (`posi_arr`, `posi_variation_arr`, `posi_entry_cover_arr`) to zeros
- Resets price tracking arrays and reward calculation arrays
- Sets initial observation window based on `obs_data_len` parameter
- Clears transaction details DataFrame

**Observation Structure:**
When `return_transaction=True` (default), the returned observation contains:

| Component | Shape | Description |
|-----------|-------|-------------|
| Market Features | `(obs_data_len, len(feature_names))` | Price, volume, and other market data |
| Position | `(obs_data_len, 1)` | Current market position (-max to +max) |
| Position Variation | `(obs_data_len, 1)` | Change in position (+1/-1/0) |
| Entry/Cover Flag | `(obs_data_len, 1)` | Position entry (1,2) or cover (-1,-2) indicators |
| Price | `(obs_data_len, 1)` | Current market price |
| Price Mean | `(obs_data_len, 1)` | Average entry price for position |
| Fluctuant Reward | `(obs_data_len, 1)` | Unrealized P&L |
| Realized Flag | `(obs_data_len, 1)` | Indicator for realized trades |
| Total Reward | `(obs_data_len, 1)` | Combined realized and unrealized rewards |

Sources: [trading_env/envs/training_v1.py:78-126]()

## step(action)

Executes one trading action and advances the environment by `step_len` time periods.

**Signature:**
```python
def step(self, action: int) -> tuple[numpy.ndarray, float, bool, pandas.DataFrame]
```

**Parameters:**
- `action` (int): Trading action to execute
  - `0`: Hold/do nothing
  - `1`: Buy/long (or cover short position)
  - `2`: Sell/short (or cover long position)

**Returns:**
- `observation` (numpy.ndarray): Updated observation array
- `reward` (float): Sum of rewards for the observation window
- `done` (bool): Whether the episode has ended
- `info` (pandas.DataFrame): Transaction details when episode ends, None otherwise

**Action Processing Logic:**

```mermaid
graph TD
    ACTION["action input"] --> VALIDATE{"Validate Action"}
    VALIDATE --> HOLD["action == 0"]
    VALIDATE --> BUY["action == 1"]
    VALIDATE --> SELL["action == 2"]
    
    BUY --> BUYCHECK{"current_position >= 0?"}
    BUYCHECK -->|Yes| BUYVALID{"position < max_position?"}
    BUYCHECK -->|No| SHORTCOVER["_short_cover()"]
    BUYVALID -->|Yes| LONG["_long()"]
    BUYVALID -->|No| NOACTION1["Set action = 0"]
    
    SELL --> SELLCHECK{"current_position <= 0?"}
    SELLCHECK -->|Yes| SELLVALID{"position > -max_position?"}
    SELLCHECK -->|No| LONGCOVER["_long_cover()"]
    SELLVALID -->|Yes| SHORT["_short()"]
    SELLVALID -->|No| NOACTION2["Set action = 0"]
    
    HOLD --> STAYON["_stayon()"]
    LONG --> UPDATESTATE["Update State Arrays"]
    SHORT --> UPDATESTATE
    SHORTCOVER --> UPDATESTATE  
    LONGCOVER --> UPDATESTATE
    STAYON --> UPDATESTATE
    NOACTION1 --> UPDATESTATE
    NOACTION2 --> UPDATESTATE
    
    UPDATESTATE --> CALCREWARD["Calculate Rewards"]
    CALCREWARD --> CHECKDONE{"Episode Done?"}
    CHECKDONE -->|Yes| CLOSEPOS["Force Close Positions"]
    CHECKDONE --> RETURN["Return (obs, reward, done, info)"]
```

**Episode Termination:**
Episode ends when `step_st + obs_len + step_len >= len(price)`. Upon termination:
- All open positions are forcibly closed
- Final transaction costs are applied
- Complete transaction details are returned in `info`

Sources: [trading_env/envs/training_v1.py:177-271]()

## render(save=False)

Visualizes the current trading state with price charts, position indicators, and reward tracking.

**Signature:**
```python
def render(self, save: bool = False) -> None
```

**Parameters:**
- `save` (bool): Whether to save the rendered figure to `fig/{t_index}.png`

**Behavior:**
- First call initializes matplotlib figure with dark background style
- Creates three subplots: price chart, position/rewards, and features
- Subsequent calls update existing plots with current state
- Shows observation window as highlighted rectangle on price chart

**Visualization Components:**

```mermaid
graph TB
    RENDER["render()"] --> INIT{"First Call?"}
    INIT -->|Yes| SETUP["Setup matplotlib figure"]
    INIT -->|No| UPDATE["Update existing plots"]
    
    SETUP --> SUBPLOT1["Price Chart (rect1)"]
    SETUP --> SUBPLOT2["Position/Rewards (rect2)"]  
    SETUP --> SUBPLOT3["Features (rect3)"]
    
    SUBPLOT1 --> PRICELINE["Price line plot"]
    SUBPLOT1 --> TRADEMARKERS["Buy/sell scatter markers"]
    SUBPLOT1 --> OBSWINDOW["Observation window rectangle"]
    
    SUBPLOT2 --> POSITIONFILL["Position fill areas (long/short)"]
    SUBPLOT2 --> REWARDFILL["Reward fill areas (positive/negative)"]
    SUBPLOT2 --> FLUCTFILL["Fluctuant reward areas"]
    
    SUBPLOT3 --> FEATURELINES["Feature line plots (colored)"]
    
    UPDATE --> REMOVE["Remove old plot elements"]
    REMOVE --> REDRAW["Redraw with current state"]
    
    REDRAW --> SAVE{"save=True?"}
    SAVE -->|Yes| SAVEFIG["Save to fig/ directory"]
    SAVE -->|No| DISPLAY["Display interactive plot"]
```

Sources: [trading_env/envs/training_v1.py:333-381]()

## Internal Trading Methods

The environment uses several internal methods to process different types of trading actions. These methods are called automatically by `step()` and should not be invoked directly.

### Position Management Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `_long()` | Open or increase long position | `open_posi`, `enter_price`, `current_mkt_position`, `current_price_mean` |
| `_short()` | Open or increase short position | `open_posi`, `enter_price`, `current_mkt_position`, `current_price_mean` |
| `_long_cover()` | Close long position | `current_price_mean`, `current_mkt_position` |
| `_short_cover()` | Close short position | `current_price_mean`, `current_mkt_position` |
| `_stayon()` | Maintain current position | `current_price_mean`, `current_mkt_position` |

### Data Selection Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `_random_choice_section()` | Select random trading day segment | `pandas.DataFrame` |
| `_gen_trade_color()` | Generate colors for trade markers | `tuple` (RGBA color) |

### Method Dependencies

```mermaid
graph TD
    STEP["step()"] --> GETSTATE["Get current state"]
    GETSTATE --> ACTIONSWITCH{"Action Type"}
    
    ACTIONSWITCH --> ACTION0["action == 0"]
    ACTIONSWITCH --> ACTION1["action == 1"] 
    ACTIONSWITCH --> ACTION2["action == 2"]
    
    ACTION0 --> STAYON["_stayon()"]
    
    ACTION1 --> POSCHECK1{"Position Check"}
    POSCHECK1 --> LONG["_long()"]
    POSCHECK1 --> SHORTCOVER["_short_cover()"]
    
    ACTION2 --> POSCHECK2{"Position Check"}
    POSCHECK2 --> SHORT["_short()"]
    POSCHECK2 --> LONGCOVER["_long_cover()"]
    
    LONG --> UPDATEARRAYS["Update State Arrays"]
    SHORT --> UPDATEARRAYS
    LONGCOVER --> UPDATEARRAYS
    SHORTCOVER --> UPDATEARRAYS
    STAYON --> UPDATEARRAYS
    
    UPDATEARRAYS --> CALCFLUC["Calculate Fluctuant Rewards"]
    CALCFLUC --> BUILDOBS["Build Observation"]
```

Sources: [trading_env/envs/training_v1.py:129-175](), [trading_env/envs/training_v1.py:68-76](), [trading_env/envs/training_v1.py:273-282]()

## State Arrays and Data Flow

The environment maintains several parallel arrays that track different aspects of the trading state:

```mermaid
graph LR
    INPUT["Market Data"] --> ARRAYS["State Arrays"]
    
    ARRAYS --> POSI["posi_arr<br/>Position levels"]
    ARRAYS --> POSIVAR["posi_variation_arr<br/>Position changes"]
    ARRAYS --> POSIENTRY["posi_entry_cover_arr<br/>Entry/cover flags"]
    ARRAYS --> PRICEMEAN["price_mean_arr<br/>Average entry prices"]
    ARRAYS --> REWFLUC["reward_fluctuant_arr<br/>Unrealized P&L"]
    ARRAYS --> REWREAL["reward_makereal_arr<br/>Realization flags"]
    ARRAYS --> REWTOTAL["reward_arr<br/>Total rewards"]
    
    POSI --> OBS["Observation Window"]
    POSIVAR --> OBS
    POSIENTRY --> OBS
    PRICEMEAN --> OBS
    REWFLUC --> OBS
    REWREAL --> OBS
    REWTOTAL --> OBS
    
    OBS --> AGENT["Agent Interface"]
```

**Array Synchronization:**
All arrays have the same length as the price data and are updated simultaneously during each `step()` call. The observation window slides across these arrays as the episode progresses.

Sources: [trading_env/envs/training_v1.py:86-96](), [trading_env/envs/training_v1.py:185-204]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trading_env/test/__main__.py](trading_env/test/__main__.py)

</details>



This page provides practical examples demonstrating how to use TradingGym for different trading scenarios. It covers basic training setups, backtesting workflows, rule-based agents, and advanced integration patterns. For installation and setup details, see [Getting Started](#2). For detailed API documentation, see [API Reference](#7).

## Basic Training Environment

The most common use case involves creating a training environment for reinforcement learning agents. This example shows the fundamental workflow using the `training_v1` environment.

### Simple Random Agent Training

```mermaid
flowchart TD
    DATA["`Market Data DataFrame
    (CSV/HDF5 source)`"] --> MAKE["`trading_env.make()
    env_id='training_v1'`"]
    MAKE --> ENV["`Training Environment
    Instance`"]
    ENV --> RESET["`env.reset()
    Initialize episode`"]
    RESET --> LOOP{"`Training Loop
    Until done=True`"}
    LOOP --> ACTION["`Generate Action
    0=hold, 1=buy, 2=sell`"]
    ACTION --> STEP["`env.step(action)
    Returns obs, reward, done, info`"]
    STEP --> RENDER["`env.render()
    Optional visualization`"]
    RENDER --> LOOP
    STEP --> DONE["`Episode Complete
    Extract transaction_details`"]
```

The basic training pattern follows the standard reinforcement learning interface:

**Environment Creation:**
- Load market data into a pandas DataFrame
- Call `trading_env.make()` with training parameters
- Specify observation window, features, and trading constraints

**Training Loop:**
- Reset environment to start new episode
- Generate actions (0=hold, 1=buy, 2=sell) 
- Execute actions using `env.step()`
- Process rewards and observations
- Render trading visualization (optional)

**Key Parameters:**
- `obs_data_len`: Length of observation window (e.g., 256 ticks)
- `step_len`: Number of ticks to advance per step (e.g., 128)
- `feature_names`: List of columns to include in observations
- `max_position`: Maximum position size allowed
- `fee`: Transaction cost per trade

Sources: [README.md:17-46](), [trading_env/test/__main__.py:9-28]()

## Backtesting Environment

Backtesting environments enable systematic evaluation of trading strategies across historical data segments. Unlike training environments, backtesting processes data in sequential chunks representing trading days.

### Backtesting Workflow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "trading_env.make"
    participant BacktestEnv as "backtest_v1"
    participant Agent as "Custom Agent"
    
    User->>Factory: "make(env_id='backtest_v1', ...)"
    Factory->>BacktestEnv: "Create backtest environment"
    Factory-->>User: "Return env instance"
    
    loop "Until env.backtest_done"
        User->>BacktestEnv: "env.backtest()"
        BacktestEnv-->>User: "segment_state"
        
        loop "Process segment until done"
            User->>Agent: "choice_action(state)"
            Agent-->>User: "action (0/1/2)"
            User->>BacktestEnv: "env.step(action)"
            BacktestEnv-->>User: "(state, reward, done, info)"
            
            alt "Episode done"
                User->>User: "transactions.append(info)"
            end
        end
    end
    
    User->>User: "pd.concat(transactions)"
```

**Agent Implementation Pattern:**
The backtesting workflow requires a custom agent class with a `choice_action()` method:

```python
class YourAgent:
    def __init__(self):
        # Initialize model, parameters, etc.
        pass
    
    def choice_action(self, state):
        # Implement trading logic
        # Return 0 (hold), 1 (buy), or 2 (sell)
        return action
```

**Transaction Recording:**
Backtesting automatically collects detailed transaction records including:
- Timestamp and step number
- Transaction type (buy/sell, new/cover)
- Price, volume, and position changes
- Reward calculations (fluctuating and realized)
- Position tracking metrics

Sources: [README.md:82-122]()

## Rule-Based Agent Example

Rule-based agents implement deterministic trading strategies using technical indicators. This example demonstrates a moving average crossover strategy.

### Moving Average Crossover Strategy

```mermaid
flowchart TD
    STATE["`Observation State
    [Price, MA] features`"] --> CHECK{"`Compare MA Values
    state[-1] vs state[-2]`"}
    
    CHECK --> CROSSOVER{"`Price > MA?
    (Current vs Previous)`"}
    CHECK --> CROSSUNDER{"`Price < MA?
    (Current vs Previous)`"}
    CHECK --> NOCHANGE["`No Signal
    Return action=0`"]
    
    CROSSOVER --> BUY["`Generate Buy Signal
    Return action=1`"]
    CROSSUNDER --> SELL["`Generate Sell Signal
    Return action=2`"]
    
    BUY --> EXECUTE["`env.step(action)
    Execute trade`"]
    SELL --> EXECUTE
    NOCHANGE --> EXECUTE
```

**Implementation Pattern:**
```python
class MaAgent:
    def choice_action(self, state):
        # Crossover: price moves above MA
        if state[-1][0] > state[-1][1] and state[-2][0] <= state[-2][1]:
            return 1  # Buy
        # Crossunder: price moves below MA  
        elif state[-1][0] < state[-1][1] and state[-2][0] >= state[-2][1]:
            return 2  # Sell
        else:
            return 0  # Hold
```

**Environment Configuration:**
Rule-based strategies typically use shorter observation windows and single-step advances for precise signal detection:

- `obs_data_len=10`: Short window for indicator calculation
- `step_len=1`: Single-tick advancement for signal precision
- `feature_names=['Price', 'MA']`: Minimal feature set

Sources: [README.md:312-331]()

## Advanced Use Cases

### Multi-Feature Technical Analysis

For complex technical analysis, configure environments with comprehensive feature sets:

**Feature Configuration Examples:**
- Price data: `['Price', 'Volume']`
- Order book: `['Ask_price', 'Bid_price', 'Ask_deal_vol', 'Bid_deal_vol']`
- Market microstructure: `['Bid/Ask_deal', 'Updown']`
- Technical indicators: Custom calculated columns

### Performance Optimization

**Training Optimization:**
- Use longer `step_len` values (e.g., 128) for faster training
- Reduce rendering frequency during batch training
- Configure appropriate `obs_data_len` based on strategy requirements

**Memory Management:**
- Process large datasets in segments using backtesting mode
- Limit observation window size for memory efficiency
- Use appropriate data types in DataFrame preprocessing

### Integration Patterns

```mermaid
graph TB
    subgraph "Data Pipeline"
        SOURCE["`Data Sources
        CSV/HDF5/Real-time`"] --> PREPROCESS["`Data Preprocessing
        Feature engineering`"]
        PREPROCESS --> VALIDATE["`Data Validation
        Required columns`"]
    end
    
    subgraph "Environment Layer"
        VALIDATE --> FACTORY["`trading_env.make()
        Environment factory`"]
        FACTORY --> TRAIN["`training_v1
        RL training`"]
        FACTORY --> BACKTEST["`backtest_v1
        Strategy evaluation`"]
    end
    
    subgraph "Agent Layer"
        TRAIN --> RLAGENT["`RL Agent
        Neural networks`"]
        BACKTEST --> RULEAGENT["`Rule Agent
        Technical analysis`"]
        BACKTEST --> HYBRIDAGENT["`Hybrid Agent
        Combined approaches`"]
    end
    
    subgraph "Analysis Layer"
        RLAGENT --> METRICS["`Performance Metrics
        Sharpe, returns, etc.`"]
        RULEAGENT --> METRICS
        HYBRIDAGENT --> METRICS
        METRICS --> VISUALIZATION["`Results Visualization
        matplotlib plots`"]
    end
```

**Common Integration Patterns:**

1. **Pipeline Integration:** Chain data preprocessing, training, and evaluation
2. **A/B Testing:** Compare multiple agents using identical backtesting setups
3. **Parameter Sweeping:** Test different environment configurations systematically
4. **Cross-Validation:** Use temporal splits for robust strategy validation

### Error Handling and Debugging

**Common Issues:**
- Data format validation: Ensure required columns exist
- Position limits: Monitor `max_position` constraints
- Feature alignment: Verify `feature_names` match DataFrame columns
- Episode termination: Handle `done=True` conditions properly

**Debugging Tools:**
- Use `env.render()` for visual inspection
- Examine `env.transaction_details` for trade analysis
- Monitor reward components (fluctuating vs realized)
- Validate data ranges and distributions

Sources: [README.md:17-337](), [trading_env/test/__main__.py:1-28]()

---

# Page: Development Guide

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