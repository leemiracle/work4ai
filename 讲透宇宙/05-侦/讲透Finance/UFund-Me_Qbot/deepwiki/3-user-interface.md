<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 3 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [env_setup.sh](env_setup.sh)
- [main.py](main.py)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



The Qbot User Interface provides a comprehensive environment for quantitative trading research, strategy backtesting, and trading execution. This document describes the main components and functionality of the Qbot graphical user interface, which is built using the wxPython framework.

For configuration options and system setup information, see [Installation & Setup](#2).

## Overview

The Qbot GUI is designed as a multi-panel application where users can switch between different functional areas. It provides tools for accessing research resources, configuring and running strategy backtests, and executing trades.

```mermaid
graph TD
    Main["MainFrame"] --> Panels
    
    subgraph "Panel System"
        Panels --> BacktestPanel["PanelBacktest (Backtesting)"]
        Panels --> ZhikuPanel["ZhikuPanel (Research)"]
        Panels --> WebPanel["WebPanel (Web Content)"]
        Panels --> TradePanel["TradePanel (Trading)"]
    end
    
    BacktestPanel --> ParamNotebook["Parameter Notebook"]
    BacktestPanel --> ResultsViewer["Backtest Results Viewer"]
    
    ZhikuPanel --> ZhikuTabs["Notebook Tabs"]
    ZhikuTabs --> QbotHomePanel["Qbot Website"]
    ZhikuTabs --> YanbaoPanel["Research Reports"]
    ZhikuTabs --> NotebookPanel["Online Code Notebook"]
```

Sources: [main.py:8-13](), [qbot/gui/panels/panel_backtest.py:31-66](), [qbot/gui/panels/panel_zhiku.py:148-162]()

## Main Interface Components

The main interface consists of the following key components:

1. **Main Frame** - The primary application window which hosts all panels
2. **Panel System** - A set of panels for different functionality areas
3. **Web Integration** - Browser-like capabilities for displaying content
4. **Configuration Dialogs** - For setting up trading parameters

The application is launched through `main.py`, which creates the `MainFrame` and initializes the application loop:

```mermaid
sequenceDiagram
    participant User
    participant App as "wx.App"
    participant MainFrame as "MainFrame"
    participant Panels as "Specialized Panels"
    
    User->>App: Start Application
    App->>MainFrame: Create (title="AI智能量化投研平台")
    MainFrame->>Panels: Initialize
    MainFrame->>App: Show()
    App->>User: Display GUI
    User->>Panels: Interact with panels
```

Sources: [main.py:8-13]()

## Panel System

The Qbot interface is organized into specialized panels, each dedicated to specific functionality:

| Panel | Purpose | Key Features |
|-------|---------|--------------|
| PanelBacktest | Strategy backtesting | Parameter configuration, result visualization |
| ZhikuPanel | Research resources | Research reports, website access, code notebooks |
| TradePanel | Trading execution | Account management, order placement |
| WebPanel | Web content display | Embedded browser functionality |

Each panel can be accessed through the main application window, allowing users to switch between different workflows.

Sources: [qbot/gui/panels/panel_backtest.py:31-42](), [qbot/gui/panels/panel_zhiku.py:148-162]()

## Backtesting Interface

The backtesting interface (`PanelBacktest`) is one of the core components of the Qbot UI. It allows users to configure and run strategy backtests against historical market data.

```mermaid
graph TD
    PanelBacktest["PanelBacktest"] --> Layout["Layout Components"]
    
    Layout --> ParaNotebook["Parameter Notebook"]
    Layout --> BackWebPanel["Web Results Panel"]
    
    ParaNotebook --> StockPanel["Stock Parameters Tab"]
    ParaNotebook --> BacktestPanel["Backtest Parameters Tab"]
    
    StockPanel --> StartDate["Start Date Picker (dpc_start_time)"]
    StockPanel --> EndDate["End Date Picker (dpc_end_time)"]
    StockPanel --> StockCode["Stock Code Input (stock_code_input)"]
    StockPanel --> Period["Period Selection (stock_period_cbox)"]
    StockPanel --> Authority["Authority Selection (stock_authority_cbox)"]
    StockPanel --> LoadData["Load Data Button (load_data_but)"]
    
    BacktestPanel --> Benchmark["Benchmark Selection (stock_benchmark_cbox)"]
    BacktestPanel --> InitCash["Initial Cash (init_cash_input)"]
    BacktestPanel --> TradeSize["Trade Size (init_stake_input)"]
    BacktestPanel --> Slippage["Slippage (init_slippage_input)"]
    BacktestPanel --> Commission["Commission (init_commission_input)"]
    BacktestPanel --> StampDuty["Stamp Duty (init_tax_input)"]
    BacktestPanel --> Strategy["Strategy Selection (stock_strategy_cbox)"]
    BacktestPanel --> StartBacktest["Start Backtest Button (start_back_but)"]
```

The backtesting interface is divided into two main sections:

1. **Parameter Configuration** - A notebook with tabs for:
   - Stock Parameters - Configure the stock selection, time period, and data options
   - Backtest Parameters - Set up the backtest conditions including initial capital, fees, and strategy

2. **Results Visualization** - A web panel that displays backtest results in a graphical format

The interface maintains configuration state in two dictionaries:
- `backtest_opts` - Stores options like time range, benchmark, and selected strategy
- `backtest_config` - Stores trading parameters like initial cash, commission rates, and slippage

Sources: [qbot/gui/panels/panel_backtest.py:31-96](), [qbot/gui/panels/panel_backtest.py:123-144](), [qbot/gui/panels/panel_backtest.py:145-346](), [qbot/gui/panels/panel_backtest.py:348-539]()

## Research & Knowledge Base (Zhiku)

The Zhiku Panel provides access to research resources and knowledge tools. It's organized as a tabbed interface with several components:

```mermaid
graph TD
    ZhikuPanel["ZhikuPanel"] --> Tabs["Notebook Tabs (wx.Notebook)"]
    
    Tabs --> QbotHome["QbotHomePanel"]
    Tabs --> Yanbao["YanbaoPanel (Research Reports)"]
    Tabs --> Notebook["NotebookPanel (Online Code)"]
    
    QbotHome --> QbotWebsite["Qbot Website WebPanel (show_url)"]
    
    Yanbao --> ReportSelection["Report Selection Combo (combo_yanbao)"]
    Yanbao --> ReportViewer["Report Viewer WebPanel (page_view)"]
    Yanbao --> HttpServer["HTTP Server (init_reports_httpserver)"]
    
    Notebook --> RunButton["Run Notebook Button (start_btn)"]
    Notebook --> NotebookViewer["Notebook Viewer WebPanel (notebook_page)"]
    Notebook --> JupyterProcess["Jupyter Process (start_online_notebook)"]
```

The three main tabs in the Zhiku Panel are:

1. **Qbot Official Website** - Displays the Qbot project website at https://ufund-me.github.io/Qbot
2. **Research Reports** - Provides access to a library of securities investment research reports in PDF format
3. **Online Notebook** - Allows running code in a Jupyter notebook environment

The Research Reports tab uses a local HTTP server (running on port 9080) to serve PDF files from the research reports directory. The Online Notebook tab launches a Jupyter notebook server on port 8800 to provide an interactive coding environment.

Sources: [qbot/gui/panels/panel_zhiku.py:15-42](), [qbot/gui/panels/panel_zhiku.py:44-104](), [qbot/gui/panels/panel_zhiku.py:107-146](), [qbot/gui/panels/panel_zhiku.py:148-162]()

## Web Integration

A key feature of the Qbot interface is its integration of web content through the `WebPanel` component. This component is used in multiple panels to display:

- Backtest results in interactive charts
- Research reports in PDF format
- The Qbot official website
- Jupyter notebooks for code execution

```mermaid
graph TD
    WebPanel["WebPanel (widget_web.py)"] --> Methods["Key Methods"]
    
    Methods --> ShowURL["show_url(url)"]
    Methods --> ShowFile["show_file(file_path)"]
    Methods --> ShowHTML["show_html(html_content)"]
    
    WebPanel --> UsedIn["Used In Components"]
    
    UsedIn --> BacktestResults["Backtest Results (BackWebPanel)"]
    UsedIn --> QbotSite["Qbot Website (homepage)"]
    UsedIn --> ResearchPDFs["Research PDFs (page_view)"]
    UsedIn --> JupyterNotebook["Jupyter Notebook (notebook_page)"]
```

The `WebPanel` provides browser-like functionality, enabling the application to display rich web content without requiring an external browser. It's used extensively throughout the application to create a seamless experience between native UI components and web-based content.

Sources: [qbot/gui/panels/panel_backtest.py:67](), [qbot/gui/panels/panel_zhiku.py:38-41](), [qbot/gui/panels/panel_zhiku.py:78-80](), [qbot/gui/panels/panel_zhiku.py:125-126]()

## Event Handling

The Qbot UI implements an event-driven architecture where user interactions trigger events that are processed by the application. The system uses wxPython's event handling mechanisms and a custom `GlobalEvent` system for application-wide events.

```mermaid
flowchart LR
    User["User"] --> |"Interacts with"| UI["UI Components"]
    UI --> |"Generates"| WxEvents["wxPython Events"]
    UI --> |"Publishes to"| GlobalEvent["GlobalEvent System"]
    
    WxEvents --> |"Handled by"| EventHandlers["Event Handler Methods"]
    GlobalEvent --> |"Notifies"| Observers["Observer Components"]
    
    EventHandlers --> |"Updates"| UIState["UI State"]
    Observers --> |"Updates"| AppState["Application State"]
    
    UIState --> |"Refreshes"| UI
    AppState --> |"Refreshes"| UI
```

The `GlobalEvent` system allows components to publish events that can be observed by other parts of the application, enabling loose coupling between UI components. The system is implemented in `global_event.py` and provides:

1. `add_observer(msg_type, observer)` - Registers an observer for a specific message type
2. `notify(msg_type, data)` - Notifies all observers of a specific message type with data

This pattern allows different parts of the UI to communicate without direct dependencies, making the system more modular and maintainable.

Sources: [qbot/gui/global_event.py:4-24]()

## Date Handling and Utilities

The UI system includes utilities for handling date conversions between wxPython's date format and Python's native date objects. These utilities are used in the backtesting interface for setting date ranges.

```mermaid
graph TD
    DateConversion["Date Conversion Utilities"] --> PyToWx["_pydate2wxdate()"]
    DateConversion --> WxToPy["_wxdate2pydate()"]
    
    PyToWx --> |"Input"| PythonDate["Python datetime.date"]
    PyToWx --> |"Output"| WxDate1["wx.DateTime"]
    
    WxToPy --> |"Input"| WxDate2["wx.DateTime"]
    WxToPy --> |"Output"| PythonDate2["Python datetime.date"]
    
    WxDate1 --> |"Used in"| DatePickers["Date Pickers (dpc_start_time, dpc_end_time)"]
    PythonDate2 --> |"Used in"| BacktestConfig["Backtest Configuration"]
```

These utility functions are essential for the backtesting interface, where date ranges need to be converted between wxPython's date picker controls and Python's date objects for processing. The functions handle the conversion seamlessly, allowing the UI to work with dates in the appropriate format for each context.

Sources: [qbot/gui/gui_utils.py:4-21](), [qbot/gui/panels/panel_backtest.py:151-186](), [qbot/gui/panels/panel_backtest.py:549-561]()

## Configuration & Dialog System

The Qbot UI provides dialog components for displaying messages and collecting user input. These components are used throughout the application to interact with the user for configuration and notification purposes.

```mermaid
graph TD
    DialogSystem["Dialog System"] --> MessageDialog["MessageDialog"]
    DialogSystem --> ConfigDialogs["Configuration Dialogs"]
    
    MessageDialog --> |"Used for"| Notifications["User Notifications"]
    MessageDialog --> |"Used for"| Errors["Error Messages"]
    MessageDialog --> |"Used for"| Confirmations["Confirmation Prompts"]
    
    ConfigDialogs --> |"Used for"| BacktestConfig["Backtest Configuration"]
    ConfigDialogs --> |"Used for"| TradeSetup["Trading Setup"]
    
    Notifications --> |"Example"| PremiumFeature["Premium Feature Messages"]
    BacktestConfig --> |"Example"| StrategyParams["Strategy Parameters"]
```

The dialog system provides a consistent way to interact with users across the application. The `MessageDialog` component is used for simple notifications, while more complex configuration dialogs are used for collecting structured input for backtesting and trading operations.

In the backtesting panel, dialogs are used to notify users about premium features and to collect configuration parameters for strategy execution. This provides a clean separation between the UI components and the business logic of the application.

Sources: [qbot/gui/panels/panel_backtest.py:22](), [qbot/gui/panels/panel_backtest.py:607-617]()

## User Interface Navigation Flow

The following diagram illustrates how users typically navigate through the Qbot interface:

```mermaid
flowchart TD
    Start["Start Qbot (main.py)"] --> MainInterface["Main Interface (MainFrame)"]
    
    MainInterface --> ResearchPanel["Research Panel (ZhikuPanel)"]
    MainInterface --> BacktestPanel["Backtest Panel (PanelBacktest)"]
    MainInterface --> TradePanel["Trading Panel"]
    
    ResearchPanel --> ViewWebsite["View Qbot Website (QbotHomePanel)"]
    ResearchPanel --> AccessReports["Access Research Reports (YanbaoPanel)"]
    ResearchPanel --> RunCode["Run Code in Notebook (NotebookPanel)"]
    
    BacktestPanel --> ConfigStockParams["Configure Stock Parameters (ParaStPanel)"]
    BacktestPanel --> ConfigBtParams["Configure Backtest Parameters (ParaBtPanel)"]
    ConfigStockParams --> LoadMarketData["Load Market Data (LoadData)"]
    ConfigBtParams --> RunBacktest["Run Backtest (StartBacktest)"]
    LoadMarketData --> ViewResults["View Results (BackWebPanel)"]
    RunBacktest --> ViewResults
    
    TradePanel --> SetupAccount["Setup Trading Account"]
    TradePanel --> PlaceOrders["Place Orders"]
    TradePanel --> MonitorPositions["Monitor Positions"]
    
    ViewWebsite --> |"URL"| QbotSite["https://ufund-me.github.io/Qbot"]
    AccessReports --> |"Select"| ReportCombo["combo_yanbao"]
    AccessReports --> |"View"| PDFViewer["page_view"]
    RunCode --> |"Launch"| JupyterServer["Jupyter Server (port 8800)"]
```

This navigation flow shows how different panels support the complete workflow from research to backtesting to trading execution. The interface is designed to guide users through a logical progression of activities:

1. Research and knowledge gathering in the ZhikuPanel
2. Strategy configuration and backtesting in the PanelBacktest
3. Trading execution in the TradePanel

Each panel provides specialized tools and interfaces for its specific purpose, while maintaining a consistent look and feel across the application.

Sources: [main.py:8-13](), [qbot/gui/panels/panel_backtest.py:607-617](), [qbot/gui/panels/panel_zhiku.py:132-134](), [qbot/gui/panels/panel_zhiku.py:38-41](), [qbot/gui/panels/panel_zhiku.py:78-80]()

## Summary

The Qbot User Interface provides a comprehensive environment for quantitative trading research, backtesting, and execution. Built with wxPython, it offers a panel-based architecture with:

1. Research tools for accessing market information and investment reports
2. Backtest configuration and visualization capabilities
3. Web integration for rich content display
4. Event-driven architecture for responsive user interactions

The interface is designed to support the complete workflow of a quantitative trader, from research and strategy development to backtesting and live trading.

For detailed information about using the backtesting interface, see [Backtesting Interface](#3.1).
For more about the research and knowledge base functionality, see [Research & Knowledge Base](#3.2).
For information about the trading interface, see [Trading Interface](#3.3).

---

