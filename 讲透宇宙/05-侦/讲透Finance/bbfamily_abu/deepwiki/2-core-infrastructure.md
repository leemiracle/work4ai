<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 2 Core Infrastructure · fetched 2026-11-12 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuEnv.py](abupy/CoreBu/ABuEnv.py)
- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/UtilBu/ABuStrUtil.py](abupy/UtilBu/ABuStrUtil.py)
- [abupy/__init__.py](abupy/__init__.py)
- [abupy_ui/widget_base.py](abupy_ui/widget_base.py)

</details>



The Core Infrastructure of Abu Quantitative Trading System provides the fundamental components that power the entire framework. This document covers the system's environment configuration, directory structure, data management system, parallel processing capabilities, and core initialization processes.

For information about market data acquisition and processing, see [Market Data System](#3). For details on trading strategies and execution, see [Trading Strategy Framework](#4).

## 1. Overview

Abu's core infrastructure serves as the foundation for the entire quantitative trading system, providing essential services like:

- Environment configuration and system detection
- Data storage directory management
- Market target and data source settings
- Parallel processing coordination
- Logging and visualization setup
- Common utilities for string handling and data transformation

```mermaid
graph TB
    subgraph "Core Infrastructure Components"
        A["Environment<br>Configuration"] --> B["Directory<br>Structure"]
        A --> C["Market<br>Settings"]
        A --> D["Data Source<br>Configuration"]
        A --> E["Caching<br>System"]
        F["Initialization<br>Process"] --> G["Logging<br>System"]
        F --> H["Visualization<br>Settings"]
        I["Parallel<br>Processing"] --> J["CPU<br>Detection"]
        I --> K["Process<br>Management"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:1-542](), [abupy/__init__.py:1-31]()

## 2. Environment Configuration System

The environment configuration system (`ABuEnv`) forms the backbone of Abu, providing global settings that control the behavior of the entire framework. It handles platform detection, market settings, data sources, and various feature toggles.

### 2.1 System Environment Detection

Abu automatically detects the system environment to adapt its behavior:

```mermaid
graph TD
    A["System Environment<br>Detection"] --> B["Operating<br>System"]
    A --> C["Python<br>Version"]
    A --> D["CPU<br>Count"]
    A --> E["IPython<br>Environment"]
    B --> F["Windows/Mac<br>Handling"]
    C --> G["Python 2/3<br>Compatibility"]
    D --> H["Parallel<br>Processing"]
    E --> I["Interactive<br>Features"]
```

Key environment variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| `g_is_mac_os` | Whether running on Mac OS | Platform-dependent |
| `g_is_py3` | Whether running on Python 3 | Version-dependent |
| `g_is_ipython` | Whether running in IPython | Environment-dependent |
| `g_cpu_cnt` | Number of CPU cores | Auto-detected |
| `g_main_pid` | Main process ID | Process-dependent |

Sources: [abupy/CoreBu/ABuEnv.py:27-59]()

### 2.2 Display and Warning Settings

Abu provides control over visualization settings and warning suppression to ensure a clean environment for trading analysis:

```python
# Pandas display settings
pd.options.display.max_rows = 20
pd.options.display.max_columns = 20
pd.options.display.precision = 4

# Numpy display settings
np.set_printoptions(precision=4, suppress=True)

# Warning controls
g_ignore_all_warnings = False
g_ignore_lib_warnings = True
```

Sources: [abupy/CoreBu/ABuEnv.py:61-95]()

### 2.3 Directory Structure

Abu organizes data, logs, and cache files in a structured directory hierarchy:

```mermaid
graph TD
    A["g_project_root<br>(~/abu)"] --> B["g_project_data_dir<br>(~/abu/data)"]
    A --> C["g_project_log_dir<br>(~/abu/log)"]
    A --> D["g_project_db_dir<br>(~/abu/db)"]
    B --> E["g_project_cache_dir<br>(~/abu/data/cache)"]
    C --> F["g_project_log_info<br>(~/abu/log/info.log)"]
    B --> G["g_project_kl_df_data<br>(~/abu/data/df_kl.h5)"]
    H["g_project_rom_data_dir<br>(abupy/RomDataBu)"] --> I["Built-in<br>sample data"]
```

The system automatically handles Chinese path names by using alternative storage paths if needed, ensuring compatibility across different environments.

Sources: [abupy/CoreBu/ABuEnv.py:97-190](), [abupy/CoreBu/ABuEnv.py:425-435]()

## 3. Market Configuration System

The market configuration system defines the target markets, data sources, and related settings for trading operations.

### 3.1 Market Target Types

Abu supports multiple markets through the `EMarketTargetType` enumeration:

```mermaid
classDiagram
    class EMarketTargetType {
        E_MARKET_TARGET_US
        E_MARKET_TARGET_CN
        E_MARKET_TARGET_HK
        E_MARKET_TARGET_FUTURES_CN
        E_MARKET_TARGET_FUTURES_GLOBAL
        E_MARKET_TARGET_OPTIONS_US
        E_MARKET_TARGET_TC
    }
    
    class EMarketSubType {
        US_N
        US_OQ
        US_PINK
        US_OTC
        US_AMEX
        HK
        SH
        SZ
        DCE
        ZZCE
        SHFE
        LME
        CBOT
        NYMEX
        COIN
    }
    
    EMarketTargetType -- EMarketSubType : has
```

The default market target is set through the `g_market_target` variable, which can be changed based on trading requirements.

Sources: [abupy/CoreBu/ABuEnv.py:235-258](), [abupy/CoreBu/ABuEnv.py:260-302]()

### 3.2 Data Source Configuration

Data can be retrieved from multiple sources, defined in the `EMarketSourceType` enumeration:

| Data Source | Description |
|-------------|-------------|
| `E_MARKET_SOURCE_bd` | Baidu finance data (A-shares, US stocks, HK stocks) |
| `E_MARKET_SOURCE_tx` | Tencent finance data (A-shares, US stocks, HK stocks) |
| `E_MARKET_SOURCE_nt` | NetEase finance data (A-shares, US stocks, HK stocks) |
| `E_MARKET_SOURCE_sn_us` | Sina finance data (US stocks) |
| `E_MARKET_SOURCE_sn_futures` | Sina finance data (Chinese futures) |
| `E_MARKET_SOURCE_sn_futures_gb` | Sina finance data (Global futures) |
| `E_MARKET_SOURCE_hb_tc` | Huobi data (Bitcoin, Litecoin) |

The default data source is set through the `g_market_source` variable.

Sources: [abupy/CoreBu/ABuEnv.py:194-232](), [abupy/MarketBu/ABuDataFeed.py:85-442]()

### 3.3 Data Fetch and Cache Modes

Abu provides flexibility in data retrieval and storage through configurable modes:

```mermaid
graph TD
    A["Data Fetch Mode<br>g_data_fetch_mode"] --> B["E_DATA_FETCH_NORMAL<br>Local first, network if needed"]
    A --> C["E_DATA_FETCH_FORCE_LOCAL<br>Local only"]
    A --> D["E_DATA_FETCH_FORCE_NET<br>Network only"]
    
    E["Data Cache Type<br>g_data_cache_type"] --> F["E_DATA_CACHE_HDF5<br>Fast read/write, large storage"]
    E --> G["E_DATA_CACHE_CSV<br>Slower but smaller storage"]
    E --> H["E_DATA_CACHE_MONGODB<br>Distributed storage"]
```

These modes can be configured based on performance requirements and storage constraints.

Sources: [abupy/CoreBu/ABuEnv.py:328-431]()

## 4. Core Initialization Process

Abu's initialization process sets up the necessary environment for trading operations.

### 4.1 Logging System

The logging system is configured to provide informative messages during trading operations:

```python
def init_logging():
    # Create log directory if needed
    if not os.path.exists(g_project_log_dir):
        os.makedirs(g_project_log_dir)

    # Configure logging
    logging.basicConfig(level=logging.DEBUG,
                        format='%(asctime)s %(filename)s[line:%(lineno)d] %(levelname)s %(message)s',
                        datefmt='%a, %d %b %Y %H:%M:%S',
                        filename=g_project_log_info,
                        filemode='a')

    # Add console output handler
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)
```

Sources: [abupy/CoreBu/ABuEnv.py:491-523]()

### 4.2 Visualization Settings

Abu configures visualization settings for displaying trading results and analysis:

```python
def init_plot_set():
    import seaborn as sns
    sns.set_context('notebook', rc={'figure.figsize': g_plt_figsize})
    sns.set_style("darkgrid")

    import matplotlib
    matplotlib.rcParams['figure.figsize'] = g_plt_figsize
```

The default figure size (`g_plt_figsize`) is set to (14, 7) for optimal visualization.

Sources: [abupy/CoreBu/ABuEnv.py:527-541]()

## 5. Example Environment Configuration

Abu provides a sandbox environment for testing and learning purposes, which can be enabled with the `enable_example_env_ipython()` function:

```mermaid
flowchart TD
    A["enable_example_env_ipython()"] --> B{"Example data<br>exists?"}
    B -->|No| C["Extract sample<br>data from zip"]
    B -->|Yes| D["Set _g_enable_example_env_ipython = True"]
    C --> D
    D --> E["Set g_data_fetch_mode =<br>E_DATA_FETCH_FORCE_LOCAL"]
    E --> F["Check for Chinese<br>path names"]
    F --> G{"Has Chinese<br>path?"}
    G -->|Yes| H["Warning: Chinese paths<br>not supported"]
    G -->|No| I["Example mode<br>enabled"]
```

This feature allows users to work with a consistent dataset across different environments, facilitating learning and debugging.

Sources: [abupy/CoreBu/ABuEnv.py:356-412](), [abupy_ui/widget_base.py:1-43]()

## 6. String Handling and Utilities

Abu includes utilities for string processing, particularly for handling different encodings and character sets:

```mermaid
graph TD
    A["String Utilities"] --> B["to_unicode()<br>Convert to Unicode"]
    A --> C["to_bytes()<br>Convert to bytes"]
    A --> D["to_native_str()<br>Python version-aware conversion"]
    A --> E["str_is_cn()<br>Check for Chinese characters"]
    A --> F["random string<br>generation"]
```

These utilities ensure proper handling of text across different environments and platforms.

Sources: [abupy/CoreBu/ABuEnv.py:109-146](), [abupy/UtilBu/ABuStrUtil.py:1-190]()

## 7. Integration with Other Components

The Core Infrastructure integrates with other major components of the Abu system:

```mermaid
graph TB
    subgraph "Core Infrastructure"
        A["ABuEnv<br>Environment Configuration"]
    end
    
    subgraph "Market Data System"
        B["ABuSymbolPd<br>Price Data Management"]
        C["ABuDataFeed<br>Data Source Access"]
        D["ABuMarket<br>Market Operations"]
    end
    
    subgraph "Trading System"
        E["ABuBenchmark<br>Performance Benchmarks"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> E
    D --> B
```

This integration ensures that all components share consistent configuration and operate in a coordinated manner.

Sources: [abupy/MarketBu/__init__.py:1-45](), [abupy/TradeBu/ABuBenchmark.py:1-115](), [abupy/MarketBu/ABuMarket.py:1-446]()

## 8. Key Takeaways

Abu's Core Infrastructure provides several essential features:

1. **Flexible Environment Configuration**: Adapts to different platforms and environments
2. **Comprehensive Market Support**: Handles multiple markets and data sources
3. **Structured Data Management**: Organizes data in a clear directory structure
4. **Customizable Visualization**: Configures display settings for optimal analysis
5. **Sandbox Environment**: Provides a controlled environment for testing and learning

These components form the foundation on which the more specialized trading functionality is built, ensuring consistent behavior across the entire system.

---

