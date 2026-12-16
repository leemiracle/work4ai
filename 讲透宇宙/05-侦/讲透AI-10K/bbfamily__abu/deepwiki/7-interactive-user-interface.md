<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 7 Interactive User Interface · fetched 2026-11-19 -->

# Interactive User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuStore.py](abupy/CoreBu/ABuStore.py)
- [abupy/TradeBu/ABuKLManager.py](abupy/TradeBu/ABuKLManager.py)
- [abupy/WidgetBu/ABuWGBFBase.py](abupy/WidgetBu/ABuWGBFBase.py)
- [abupy/WidgetBu/ABuWGBRun.py](abupy/WidgetBu/ABuWGBRun.py)
- [abupy/WidgetBu/ABuWGBRunBase.py](abupy/WidgetBu/ABuWGBRunBase.py)
- [abupy/WidgetBu/ABuWGBase.py](abupy/WidgetBu/ABuWGBase.py)
- [abupy/WidgetBu/ABuWGBuyFactor.py](abupy/WidgetBu/ABuWGBuyFactor.py)
- [abupy/WidgetBu/ABuWGSMTool.py](abupy/WidgetBu/ABuWGSMTool.py)
- [abupy/WidgetBu/ABuWGToolBase.py](abupy/WidgetBu/ABuWGToolBase.py)
- [abupy/WidgetBu/ABuWGUpdate.py](abupy/WidgetBu/ABuWGUpdate.py)

</details>



The Abu Quantitative Trading System provides a comprehensive interactive user interface built on top of Jupyter's ipywidgets, enabling users to configure, execute, and analyze backtests without writing code. This document covers the architecture, components, and workflow of Abu's GUI system.

For information about executing the specific backtesting logic, see [Order Management and Execution](#5).

## Architecture Overview

The interactive UI is organized as a hierarchical widget system where specialized components handle different aspects of strategy configuration. All components are integrated through a main container class that coordinates their interactions and executes the backtesting process.

```mermaid
graph TD
    A["WidgetRunLoopBack"] --> B["WidgetRunTT (Basic Settings)"]
    A --> C["WidgetSymbolChoice (Symbol Selection)"]
    A --> D["BuyFactorWGManager (Buy Strategies)"]
    A --> E["SellFactorWGManager (Sell Strategies)"]
    A --> F["PickStockWGManager (Stock Picking)"]
    A --> G["PosWGManager (Position Management)"]
    A --> H["WidgetUmp (Umpire System)"]
    
    I["Run Backtest Button"] --> A
    
    A --> J["run_loop_back Execution"]
    J --> K["AbuResultTuple (Results)"]
    K --> L["Metrics Visualization"]
    K --> M["Data Tables Output"]
    K --> N["Optional File Storage"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-197]()

## UI Class Hierarchy

The Abu interactive interface uses a carefully designed class hierarchy with mixins to promote code reuse across different UI components.

```mermaid
classDiagram
    class WidgetBase {
        <<abstract>>
        +widget
        +display()
        +__call__()
    }
    
    class WidgetEnvSetMixin {
        +init_env_set_ui()
        +on_data_mode_change()
        +on_data_store_change()
    }
    
    class WidgetTimeModeMixin {
        +init_time_mode_ui()
        +on_time_mode_change()
        +time_mode_str()
    }
    
    class WidgetMetricsSet {
        +init_metrics_ui()
    }
    
    class WidgetFactorBase {
        <<abstract>>
        +wg_manager
        +_init_widget()
        +delegate_class()
    }
    
    class WidgetFactorManagerBase {
        <<abstract>>
        +factor_dict
        +factor_wg_array
        +add_factor()
        +remove_factor()
        +refresh_factor()
    }
    
    class WidgetRunLoopBack {
        +tt: WidgetRunTT
        +sc: WidgetSymbolChoice
        +bf: BuyFactorWGManager
        +sf: SellFactorWGManager
        +ps: PickStockWGManager
        +pos: PosWGManager
        +ump: WidgetUmp
        +run_loop_back()
        +_metrics_out_put()
    }
    
    class WidgetRunTT {
        +cash
        +time_mode_str()
    }
    
    class BuyFactorWGManager {
        +bf_array
        +_init_widget()
    }
    
    class WidgetFactorBuyBase {
        +make_buy_factor_unique()
        +add_buy_factor()
    }
    
    WidgetBase <|-- WidgetFactorBase
    WidgetBase <|-- WidgetFactorManagerBase
    WidgetBase <|-- WidgetRunLoopBack
    
    WidgetBase <|-- WidgetRunTT
    WidgetEnvSetMixin <-- WidgetRunTT
    WidgetTimeModeMixin <-- WidgetRunTT
    WidgetMetricsSet <-- WidgetRunTT
    
    WidgetFactorManagerBase <|-- BuyFactorWGManager
    WidgetFactorBase <|-- WidgetFactorBuyBase
```

Sources: [abupy/WidgetBu/ABuWGBase.py:40-146](), [abupy/WidgetBu/ABuWGBRunBase.py:20-333](), [abupy/WidgetBu/ABuWGBFBase.py:95-175]()

## Main Components

### WidgetRunLoopBack

The main container widget that integrates all UI components and manages the backtest execution workflow. It creates a tabbed interface with sections for different aspects of strategy configuration.

```python
# Key components of WidgetRunLoopBack
self.tt = WidgetRunTT()                  # Basic settings
self.sc = WidgetSymbolChoice()           # Symbol selection
self.bf = BuyFactorWGManager()           # Buy strategies
self.sf = SellFactorWGManager()          # Sell strategies
self.ps = PickStockWGManager()           # Stock picking strategies
self.pos = PosWGManager()                # Position management
self.ump = WidgetUmp()                   # Umpire system
```

It also provides the `run_loop_back` method which is triggered when the user clicks the "Run Backtest" button. This method:
1. Collects settings from all UI components
2. Validates inputs
3. Executes the backtest
4. Processes and displays results

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-197]()

### Basic Settings (WidgetRunTT)

Handles fundamental backtest configuration including:

1. Initial capital
2. Time settings:
   - Backtesting by years (e.g., 2 years)
   - Backtesting by specific date range (start date to end date)
3. Environment settings:
   - Data mode (sandbox vs open data)
   - Storage mode (CSV vs HDF5)
   - Network mode (local, combined, force network)
   - Data source (various providers)
4. Result output settings:
   - Metrics display mode
   - Output content selection
   - Display format settings
   - Output file saving options

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:311-333]()

### Strategy Configuration

The interface provides specialized widgets for configuring various strategy components:

| Component | Description | Interface Class |
|-----------|-------------|-----------------|
| Buy Strategies | Configure entry signals | BuyFactorWGManager |
| Sell Strategies | Configure exit signals | SellFactorWGManager |
| Stock Picking | Select universe of tradable securities | PickStockWGManager |
| Position Management | Set position sizing rules | PosWGManager |
| Umpire System | Configure ML-based decision refinement | WidgetUmp |

Each component manager creates and organizes individual strategy widgets, manages their state, and provides methods for adding/removing strategies from the configuration.

Sources: [abupy/WidgetBu/ABuWGBFBase.py:95-175]()

## Backtest Execution Flow

The following diagram illustrates the execution flow when a user runs a backtest:

```mermaid
flowchart TD
    A["User clicks 'Run Backtest' button"] --> B["Retrieve settings from all widgets"]
    B --> C["Validate inputs and settings"]
    C --> D{"Are inputs valid?"}
    D -->|No| E["Display error message"]
    D -->|Yes| F["Build strategy components"]
    
    F --> G1["Buy Factors"]
    F --> G2["Sell Factors"]
    F --> G3["Stock Picking"]
    F --> G4["Position Management"]
    F --> G5["Umpire Settings"]
    
    G1 & G2 & G3 & G4 & G5 --> H["Execute run_loop_back"]
    H --> I["Generate AbuResultTuple"]
    I --> J["Calculate performance metrics"]
    
    J --> K1["Display performance charts"]
    J --> K2["Display trade tables"]
    J --> K3["Optional: Save results to files"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:111-197]()

## Result Structure and Output

The backtest results are returned as an `AbuResultTuple` object, which contains:

1. `orders_pd`: DataFrame of trade orders
2. `action_pd`: DataFrame of trading actions
3. `capital`: AbuCapital object tracking capital changes
4. `benchmark`: AbuBenchmark object for performance comparison

The UI system provides options to display these results in various formats and can save the results to files if requested.

The performance metrics are calculated using `AbuMetricsBase` which analyzes the backtest results and generates performance statistics and visualizations.

```python
# Output options in the UI
# 1. Display modes
metrics_mode:
    # 0: Consider initial capital + benchmark comparison
    # 1: Ignore initial capital + no benchmark comparison

# 2. Output content selection
metrics_out_put:
    # 0: Only show orders_pd
    # 1: Only show action_pd
    # 2: Only show capital_pd
    # 3: Show all three tables

# 3. Optional file saving
save_out_put:
    # True: Save results to files
    # False: Don't save
```

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:240-301](), [abupy/CoreBu/ABuStore.py:17-304]()

## Integration with Data Management

The UI system integrates with Abu's data management system through environment settings:

1. **Data Mode**:
   - Sandbox mode: Uses included example data
   - Open data mode: Uses externally sourced data

2. **Storage Mode**:
   - CSV mode: Stores data in CSV files
   - HDF5 mode: Stores data in HDF5 format

3. **Network Mode**:
   - Local data mode: Only uses locally stored data
   - Combined mode: Uses local data when available, downloads when needed
   - Force network mode: Always downloads fresh data

4. **Data Source**:
   - Various market data providers can be selected

These settings affect how the UI retrieves and manages market data during backtesting.

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:20-146]()

## Typical Usage Workflow

1. **Basic Configuration**:
   - Set initial capital
   - Choose backtest time period
   - Configure environment settings

2. **Symbol Selection**:
   - Search and select trading symbols
   - Configure market settings

3. **Strategy Configuration**:
   - Add buy strategies
   - Add sell strategies
   - Configure stock picking (optional)
   - Set position sizing rules
   - Configure umpire settings (optional)

4. **Backtest Execution**:
   - Review settings
   - Click "Run Backtest" button

5. **Result Analysis**:
   - Examine performance metrics
   - Review trade details
   - Save results if needed

This interactive workflow allows users to iteratively develop and refine trading strategies without programming.

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-197]()

## Data Flow Between Components

The following diagram illustrates the data flow between UI components and Abu's core systems:

```mermaid
flowchart LR
    UI["UI Components"] --> Config["Strategy Configuration"]
    Config --> Runner["run_loop_back"]
    
    Runner --> DataSystem["Market Data System"]
    DataSystem --> KLData["Price Data (kl_pd)"]
    
    Runner --> StrategySystem["Strategy Execution System"]
    KLData --> StrategySystem
    
    StrategySystem --> Orders["Trade Orders"]
    Orders --> ResultTuple["AbuResultTuple"]
    
    ResultTuple --> MetricsSystem["Performance Metrics System"]
    MetricsSystem --> Visualization["Results Visualization"]
    
    ResultTuple --> Storage["Optional File Storage"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:111-197](), [abupy/CoreBu/ABuStore.py:274-303]()

## Component Registration and Notification

The UI system implements an observer pattern for inter-component communication:

1. Strategy managers can register to receive notifications from other managers
2. When one component changes, it notifies registered observers
3. This enables dynamic UI updates based on user interactions

For example, the sell strategy manager registers with the buy strategy manager to receive updates when buy strategies change, allowing it to adapt its options accordingly.

```python
# Registration example
self.sf.register(self.bf)  # Sell manager registers with buy manager
self.ps.register(self.bf)  # Stock picking manager registers with buy manager
self.pos.register(self.bf) # Position manager registers with buy manager
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:50-59](), [abupy/WidgetBu/ABuWGBase.py:116-146]()

Through this interactive interface, Abu enables users to configure complex quantitative trading strategies, execute backtests, and analyze results all within a graphical environment, making algorithmic trading accessible to users who may not have programming experience.

---

