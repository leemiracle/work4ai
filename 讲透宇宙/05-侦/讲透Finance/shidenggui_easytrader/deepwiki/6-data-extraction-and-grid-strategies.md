<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 6 Data Extraction and Grid Strategies · fetched 2026-11-12 -->

# Data Extraction and Grid Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easytrader/clienttrader.py](easytrader/clienttrader.py)
- [easytrader/grid_strategies.py](easytrader/grid_strategies.py)
- [easytrader/utils/win_gui.py](easytrader/utils/win_gui.py)

</details>



## Overview

This document describes how easytrader extracts data from trading client applications, particularly focusing on grid data extraction methods. The grid strategies system provides a flexible way to read tabular data from trading interfaces by leveraging different extraction techniques.

In the context of easytrader, "grid data" refers to tabular information displayed in the trading client application such as positions, balances, entrusts, and transaction records. These are typically displayed in grid controls (tables) in the trading client's GUI.

Sources: [easytrader/clienttrader.py:489-490](), [easytrader/grid_strategies.py:22-35]()

## Grid Strategy Architecture

The grid strategy system is designed using a combination of the Strategy Pattern and Dependency Injection to make the data extraction mechanism customizable and extensible.

### Class Hierarchy

```mermaid
classDiagram
    class IGridStrategy {
        <<interface>>
        +get(control_id: int): List[Dict]
        +set_trader(trader: IClientTrader)
    }
    
    class BaseStrategy {
        -_trader: IClientTrader
        +set_trader(trader: IClientTrader)
        +get(control_id: int)*: List[Dict]
        #_get_grid(control_id: int)
        #_set_foreground(grid)
    }
    
    class Copy {
        -_need_captcha_reg: bool
        +get(control_id: int): List[Dict]
        -_format_grid_data(data: str): List[Dict]
        -_get_clipboard_data(): str
    }
    
    class WMCopy {
        +get(control_id: int): List[Dict]
    }
    
    class Xls {
        -tmp_folder: str
        +get(control_id: int): List[Dict]
        -_format_grid_data(data: str): List[Dict]
    }
    
    IGridStrategy <|.. BaseStrategy
    BaseStrategy <|-- Copy
    Copy <|-- WMCopy
    BaseStrategy <|-- Xls
```

Sources: [easytrader/grid_strategies.py:22-35](), [easytrader/grid_strategies.py:38-69](), [easytrader/grid_strategies.py:71-151](), [easytrader/grid_strategies.py:153-163](), [easytrader/grid_strategies.py:166-216]()

### Grid Strategy Integration with Client Trader

```mermaid
flowchart TB
    subgraph "Client Trader"
        ClientTrader["ClientTrader"]
        GridStrategyProperty["grid_strategy property"]
        GridInstance["grid_strategy_instance"]
        GetGridData["_get_grid_data()"]
    end
    
    subgraph "Grid Strategy System"
        IGridStrategy["IGridStrategy interface"]
        Copy["Copy strategy"]
        WMCopy["WMCopy strategy"]
        Xls["Xls strategy"]
    end
    
    ClientTrader --> GridStrategyProperty
    GridStrategyProperty --> |"default"| Copy
    GridStrategyProperty --> |"can be set to"| WMCopy
    GridStrategyProperty --> |"can be set to"| Xls
    
    ClientTrader --> GridInstance
    GridInstance --> |"creates/uses"| IGridStrategy
    
    ClientTrader --> GetGridData
    GetGridData --> |"calls"| GridInstance
    
    IGridStrategy --> Copy
    IGridStrategy --> WMCopy
    IGridStrategy --> Xls
```

Sources: [easytrader/clienttrader.py:64-66](), [easytrader/clienttrader.py:75-84](), [easytrader/clienttrader.py:489-490]()

## Grid Strategy Interface

All grid strategies implement the `IGridStrategy` interface, which defines two key methods:

| Method | Description |
|--------|-------------|
| `get(control_id: int)` | Extracts data from the grid control with the specified ID and returns it as a list of dictionaries |
| `set_trader(trader: IClientTrader)` | Sets the client trader instance that the strategy will work with |

The base implementation, `BaseStrategy`, provides common functionality like getting a reference to the grid control and setting it as the foreground window.

Sources: [easytrader/grid_strategies.py:22-35](), [easytrader/grid_strategies.py:38-69]()

## Available Grid Strategies

### Copy Strategy

The `Copy` strategy is the default approach used by easytrader. It works by:

1. Sending Ctrl+A keyboard shortcut to select all data in the grid
2. Sending Ctrl+C to copy the selected data to clipboard
3. Reading the clipboard content
4. Parsing the tab-delimited data into a structured format

This strategy also includes captcha handling logic for cases where the trading client shows a verification code before allowing data to be copied.

Sources: [easytrader/grid_strategies.py:71-151](), [easytrader/clienttrader.py:65]()

### WMCopy Strategy

The `WMCopy` strategy is a variation of the `Copy` strategy that uses Windows messages instead of keyboard shortcuts to trigger the copy operation. It sends the `WM_COMMAND` message with specific parameters to the grid control, which simulates selecting the "Copy" command from a context menu.

This approach can be more reliable in some scenarios as it doesn't depend on keyboard focus.

Sources: [easytrader/grid_strategies.py:153-163]()

### Xls Strategy

The `Xls` strategy takes a different approach by:

1. Sending Ctrl+S keyboard shortcut to trigger the save dialog
2. Setting a temporary file path in the save dialog
3. Saving the grid data as an XLS file
4. Reading and parsing the saved file

This strategy is useful when clipboard operations might be unreliable or when the grid data is complex.

Sources: [easytrader/grid_strategies.py:166-216]()

## Data Extraction Process

The following diagram illustrates how data is extracted from trading client grids:

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant ClientTrader as "ClientTrader"
    participant GridStrategy as "Grid Strategy"
    participant Parser as "Data Parser"
    
    Note over App: Displays grid with trading data
    
    ClientTrader->>ClientTrader: _get_grid_data(control_id)
    ClientTrader->>GridStrategy: get(control_id)
    
    alt Copy Strategy
        GridStrategy->>App: Send Ctrl+A, Ctrl+C
        App->>App: Copy data to clipboard
        GridStrategy->>GridStrategy: Read clipboard data
    else WMCopy Strategy
        GridStrategy->>App: Send WM_COMMAND message
        App->>App: Copy data to clipboard
        GridStrategy->>GridStrategy: Read clipboard data
    else Xls Strategy
        GridStrategy->>App: Send Ctrl+S
        App->>App: Show save dialog
        GridStrategy->>App: Set file path and save
        GridStrategy->>GridStrategy: Read saved file
    end
    
    GridStrategy->>Parser: Format data (pandas)
    Parser->>GridStrategy: Return structured data
    GridStrategy->>ClientTrader: Return list of dictionaries
```

Sources: [easytrader/grid_strategies.py:78-83](), [easytrader/grid_strategies.py:158-163](), [easytrader/grid_strategies.py:178-204]()

## How Grid Strategies Are Used in ClientTrader

The `ClientTrader` class is configured with a grid strategy through its `grid_strategy` class attribute. By default, it uses the `Copy` strategy:

```
grid_strategy: Union[IGridStrategy, Type[IGridStrategy]] = grid_strategies.Copy
```

When the trader needs to extract grid data, it calls its `_get_grid_data` method, which delegates to the grid strategy:

```
def _get_grid_data(self, control_id):
    return self.grid_strategy_instance.get(control_id)
```

The grid strategy instance is lazily created and cached when first accessed.

Sources: [easytrader/clienttrader.py:65](), [easytrader/clienttrader.py:489-490](), [easytrader/clienttrader.py:75-84]()

## Data Extraction Scenarios

The easytrader system uses grid strategies to extract various types of data from the trading client:

| Method | Description | Grid Strategy Usage |
|--------|-------------|---------------------|
| `position` | Gets current stock positions | Extracts data from the position grid |
| `balance` | Gets account balance information | Uses grid data combined with static text elements |
| `today_entrusts` | Gets today's order records | Extracts data from the entrusts grid |
| `today_trades` | Gets today's completed trades | Extracts data from the trades grid |
| `cancel_entrusts` | Gets cancellable orders | Extracts data from the cancel orders grid |

The control IDs for these grids are defined in the broker-specific configuration files.

Sources: [easytrader/clienttrader.py:144-148](), [easytrader/clienttrader.py:150-154](), [easytrader/clienttrader.py:156-160](), [easytrader/clienttrader.py:162-167]()

## Data Format and Conversion

Grid data is formatted into a structured format using pandas:

1. The raw text data (tab-delimited) is read into a pandas DataFrame
2. Data types are converted according to the configuration (`GRID_DTYPE`)
3. The DataFrame is converted to a list of dictionaries where each dictionary represents a row in the grid

```mermaid
flowchart LR
    RawText["Raw Text\n(Tab-delimited)"]
    DataFrame["Pandas DataFrame"]
    ListDict["List of Dictionaries"]
    
    RawText -->|"pd.read_csv(delimiter='\t')"| DataFrame
    DataFrame -->|"df.to_dict('records')"| ListDict
```

Sources: [easytrader/grid_strategies.py:85-93](), [easytrader/grid_strategies.py:206-216]()

## Customizing Grid Strategies

To use a different grid strategy with a client trader, you can either:

1. Set the `grid_strategy` class attribute to a different strategy class:
   ```python
   YourTraderClass.grid_strategy = grid_strategies.WMCopy
   ```

2. Create a strategy instance and assign it:
   ```python
   trader = YourTraderClass()
   trader.grid_strategy = grid_strategies.Xls(tmp_folder="/path/to/tmp")
   ```

This flexibility allows adapting to different trading clients which may have different behaviors or limitations.

Sources: [easytrader/clienttrader.py:64-66](), [easytrader/clienttrader.py:75-84]()

## Handling Special Cases

### Captcha Recognition

The `Copy` strategy includes logic to handle captcha challenges that may appear when attempting to copy data. It:

1. Detects if a captcha dialog appears
2. Captures the captcha image
3. Uses OCR to recognize the captcha
4. Inputs the recognized text
5. Attempts multiple times if recognition fails

This ensures the data extraction can continue even when security measures are in place.

Sources: [easytrader/grid_strategies.py:98-142]()

### Window Focus and Foreground Setting

Grid strategies need to ensure the trading client window is in the foreground to send keyboard shortcuts or messages. The `_set_foreground` method handles:

1. Restoring minimized windows
2. Bringing windows to the foreground
3. Ensuring the grid control has focus

Sources: [easytrader/grid_strategies.py:59-68](), [easytrader/utils/win_gui.py:1-3]()

---

