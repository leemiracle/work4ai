<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 3 Graphical User Interface · fetched 2026-11-16 -->

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk_gui.py](mtk_gui.py)
- [mtkclient/gui/collapsible_splitter.py](mtkclient/gui/collapsible_splitter.py)
- [mtkclient/gui/connect_info.py](mtkclient/gui/connect_info.py)
- [mtkclient/gui/main_gui.py](mtkclient/gui/main_gui.py)
- [mtkclient/gui/main_gui.ui](mtkclient/gui/main_gui.ui)
- [mtkclient/gui/readFlashPartitions.py](mtkclient/gui/readFlashPartitions.py)
- [mtkclient/gui/themes.py](mtkclient/gui/themes.py)
- [mtkclient/gui/toolkit.py](mtkclient/gui/toolkit.py)
- [mtkclient/gui/toolsMenu.py](mtkclient/gui/toolsMenu.py)

</details>



## Purpose and Scope

The MTKClient Graphical User Interface (GUI) provides a user-friendly alternative to the command-line interface for performing flash operations, partition management, bootloader unlocking, and key generation on MediaTek devices. Built with PySide6/Qt6, the GUI application handles device connection, real-time progress tracking, and logging through an event-driven architecture.

This page documents the complete GUI application implemented in [mtk_gui.py:1-211](). For command-line operations, see page 2. For underlying DA protocol details, see page 4.4.

**Sources:** [mtk_gui.py:1-211]()

---

## Application Architecture

The GUI application consists of four major components that work together through Qt's signal/slot mechanism to provide a responsive, thread-safe interface:

```mermaid
graph TB
    subgraph "Application Layer"
        Main["main()<br/>[mtk_gui.py:1-41]"]
        App["QApplication<br/>PySide6 Event Loop"]
    end
    
    subgraph "UI Layer"
        MainWindow["MainWindow<br/>[mtk_gui.py:234-635]"]
        UiMainWindow["Ui_MainWindow<br/>[mtkclient/gui/main_gui.py:29-850]"]
        Dialogs["SerialPortDialog<br/>[mtk_gui.py:51-147]"]
    end
    
    subgraph "Backend Layer"
        DevHandler["DeviceHandler<br/>[mtk_gui.py:148-171]"]
        DaHandler["DaHandler<br/>[mtkclient/Library/DA/mtk_da_handler.py:4]"]
        MtkClass["Mtk<br/>[mtkclient/Library/mtk_class.py:17]"]
    end
    
    subgraph "Operation Windows"
        ReadFlash["ReadFlashWindow<br/>[mtkclient/gui/readFlashPartitions.py:10]"]
        WriteFlash["WriteFlashWindow<br/>[mtkclient/gui/writeFlashPartitions.py:1]"]
        EraseFlash["EraseFlashWindow<br/>[mtkclient/gui/eraseFlashPartitions.py:1]"]
        ToolsMenu["generateKeysMenu<br/>UnlockMenu<br/>[mtkclient/gui/toolsMenu.py:12-51]"]
    end
    
    subgraph "Threading"
        AsyncThread["asyncThread<br/>[mtkclient/gui/toolkit.py:103-122]"]
        GetDevInfo["getDevInfo()<br/>[mtk_gui.py:173-211]"]
    end
    
    Main --> App
    Main --> MainWindow
    Main --> DevHandler
    Main --> AsyncThread
    
    App --> MainWindow
    
    MainWindow --> UiMainWindow
    MainWindow --> Dialogs
    MainWindow --> ReadFlash
    MainWindow --> WriteFlash
    MainWindow --> EraseFlash
    MainWindow --> ToolsMenu
    
    DevHandler --> DaHandler
    DaHandler --> MtkClass
    
    AsyncThread --> GetDevInfo
    GetDevInfo --> DevHandler
    
    ReadFlash -.Signals.-> MainWindow
    WriteFlash -.Signals.-> MainWindow
    EraseFlash -.Signals.-> MainWindow
    ToolsMenu -.Signals.-> MainWindow
    
    DevHandler -.Signals.-> MainWindow
    AsyncThread -.Signals.-> MainWindow
```

**Sources:** [mtk_gui.py:1-211](), [mtkclient/gui/toolkit.py:103-122](), [mtkclient/gui/toolsMenu.py:12-108]()

---

## MainWindow Class

The `MainWindow` class ([mtk_gui.py:234-635]()) extends `QMainWindow` and serves as the primary container for the GUI application. It manages the UI state, coordinates between operation windows, and handles device connection status.

### Initialization and Structure

```mermaid
graph TB
    subgraph "MainWindow Components"
        UI["self.ui: Ui_MainWindow<br/>[mtkclient/gui/main_gui.py:29]"]
        FDialog["self.fdialog: FDialog<br/>[mtkclient/gui/toolkit.py:124]"]
        TimeEst["self.timeEst: TimeEstim<br/>[mtkclient/gui/toolkit.py:12]"]
        TimeEstTotal["self.timeEstTotal: TimeEstim<br/>[mtkclient/gui/toolkit.py:12]"]
        Status["self.Status: dict<br/>Progress tracking state"]
    end
    
    subgraph "Operation Windows"
        ReadFlashWin["self.readflash: ReadFlashWindow"]
        WriteFlashWin["self.writeflash: WriteFlashWindow"]
        EraseFlashWin["self.eraseflash: EraseFlashWindow"]
        GenKeys["self.genkeys: generateKeysMenu"]
        Unlock["self.unlock: UnlockMenu"]
    end
    
    subgraph "Backend Connection"
        DevHandler["self.devhandler: DeviceHandler"]
        Thread["self.thread: asyncThread"]
    end
    
    UI --> ReadFlashWin
    UI --> WriteFlashWin
    UI --> EraseFlashWin
    UI --> GenKeys
    UI --> Unlock
    
    DevHandler -.Signal.-> UI
    Thread -.Signal.-> UI
    
    Status --> TimeEst
    Status --> TimeEstTotal
```

| Component | Type | Definition | Purpose |
|-----------|------|----------------|---------|
| `ui` | `Ui_MainWindow` | [mtkclient/gui/main_gui.py:29]() | Qt Designer UI definition |
| `fdialog` | `FDialog` | [mtkclient/gui/toolkit.py:124]() | File open/save dialogs |
| `Status` | `dict` | [mtkclient/gui/readFlashPartitions.py:19]() | Shared progress state |
| `timeEst` | `TimeEstim` | [mtkclient/gui/toolkit.py:12]() | Partition-level ETA |
| `timeEstTotal` | `TimeEstim` | [mtkclient/gui/toolkit.py:12]() | Total operation ETA |
| `readflash` | `ReadFlashWindow` | [mtkclient/gui/readFlashPartitions.py:10]() | Read operations handler |
| `genkeys` | `generateKeysMenu` | [mtkclient/gui/toolsMenu.py:51]() | Key generation handler |
| `unlock` | `UnlockMenu` | [mtkclient/gui/toolsMenu.py:12]() | Unlock/lock handler |

**Sources:** [mtk_gui.py:234-266](), [mtkclient/gui/toolkit.py:12-171](), [mtkclient/gui/toolsMenu.py:12-108]()

---

## DeviceHandler Class

The `DeviceHandler` class ([mtk_gui.py:148-171]()) serves as a bridge between the GUI and the MTKClient core library. It wraps the `DaHandler` and `Mtk` classes with GUI-specific signal emission.

### Signal Interface

```mermaid
graph LR
    DevHandler["DeviceHandler<br/>[mtk_gui.py:148]"]
    
    subgraph "Qt Signals"
        LogSig["sendToLogSignal(str)<br/>[mtk_gui.py:149]"]
        StatusSig["update_status_text(str)<br/>[mtk_gui.py:150]"]
        ProgSig["sendToProgressSignal(object)<br/>[mtk_gui.py:151]"]
    end
    
    subgraph "Backend"
        DaHandler["self.da_handler: DaHandler"]
        MtkConfig["MtkConfig<br/>gui=sendToLogSignal<br/>guiprogress=sendToProgressSignal"]
    end
    
    DevHandler --> LogSig
    DevHandler --> StatusSig
    DevHandler --> ProgSig
    
    DevHandler --> DaHandler
    MtkConfig -.Injected.-> DaHandler
```

### Initialization Parameters

The `DeviceHandler.__init__()` method ([mtk_gui.py:154-171]()) configures the MTK client for GUI operation:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `gui` | `self.sendToLogSignal` | Redirect logs to GUI log window |
| `guiprogress` | `self.sendToProgressSignal` | Progress callbacks for bars |
| `update_status_text` | `self.update_status_text` | Text status updates |
| `reconnect` | `True` | Auto-reconnect on disconnect |
| `gpt_settings` | `GptSettings` | Initialize GPT parameters [mtk_gui.py:158-159]() |

**Sources:** [mtk_gui.py:148-171]()

---

## Device Connection Flow

Device connection and initialization is handled asynchronously through the `getDevInfo()` function ([mtk_gui.py:173-211]()) running in a background thread.

```mermaid
sequenceDiagram
    participant Thread as asyncThread
    participant GetDev as getDevInfo()
    participant Mtk as mtk_class
    participant DaH as da_handler
    
    Thread->>GetDev: Execute run() [toolkit.py:117]
    
    GetDev->>Mtk: port.cdc.connect() [mtk_gui.py:181]
    
    alt CDC Connection Success
        Mtk-->>GetDev: Connected via CDC
    else CDC Failed
        Mtk-->>GetDev: CDC failed
        GetDev->>Mtk: preloader.init() [mtk_gui.py:182]
    end
    
    GetDev->>DaH: connect() [mtk_gui.py:202]
    
    opt DA Connected
        GetDev->>DaH: configure_da() [mtk_gui.py:204]
    end
```

### Connection States

The connection process tracks several critical markers:
- **cdcInit**: Set to `True` if CDC connection is successful [mtk_gui.py:185]().
- **daInit**: Set to `True` if the Download Agent is successfully loaded and configured [mtk_gui.py:205]().
- **bootMode**: Set to "DA mode" once initialized [mtk_gui.py:206]().

**Sources:** [mtk_gui.py:173-211]()

---

## ReadFlashWindow Class

The `ReadFlashWindow` ([mtkclient/gui/readFlashPartitions.py:10-200]()) handles data extraction from the device.

### Operation Logic

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `selectAll()` | Toggles all partition checkboxes | [readFlashPartitions.py:27-33]() |
| `dumpPartition()` | Starts async thread for partition dump | [readFlashPartitions.py:35-49]() |
| `dumpPartitionAsync()` | Executes the `handle_da_cmds` with "r" | [readFlashPartitions.py:50-101]() |
| `dumpFlash()` | Prepares full flash/RPMB/Boot dump | [readFlashPartitions.py:102-135]() |

### Progress Tracking Implementation

The progress is calculated in `dumpPartitionAsync` ([mtkclient/gui/readFlashPartitions.py:63-67]()):
1. Calculates `totalsize` by summing checked partition sizes.
2. Updates `self.parent.Status["totalsize"]`.
3. Iterates through partitions, calling `da_handler.handle_da_cmds(mtkClass, "r", variables)` [mtkclient/gui/readFlashPartitions.py:84]().

**Sources:** [mtkclient/gui/readFlashPartitions.py:10-145]()

---

## Security Features (toolsMenu)

Security and key operations are handled by two primary classes in `mtkclient/gui/toolsMenu.py`.

### UnlockMenu

Handles bootloader unlocking and locking by modifying the `seccfg` partition.

- **`unlock(unlockflag)`**: Disables UI buttons and starts `UnlockAsync` thread [mtkclient/gui/toolsMenu.py:32-40]().
- **`UnlockAsync()`**: Calls `mtkClass.daloader.seccfg(parameters[0])` [mtkclient/gui/toolsMenu.py:46]().
- **`updateLock()`**: Slot that updates the UI with the result (e.g., "Success") [mtkclient/gui/toolsMenu.py:25-30]().

### generateKeysMenu

Extracts hardware-specific keys and saves them to a local JSON file.

- **`generateKeys()`**: Opens a directory dialog via `FDialog.opendir` [mtkclient/gui/toolsMenu.py:84]().
- **`generateKeysAsync()`**: Calls `mtkClass.daloader.keys()` [mtkclient/gui/toolsMenu.py:101]().
- **`updateKeys()`**: Populates `self.ui.keytable` with the resulting key-value pairs [mtkclient/gui/toolsMenu.py:65-80]().

**Sources:** [mtkclient/gui/toolsMenu.py:12-108]()

---

## UI Toolkit and Utilities

The `mtkclient/gui/toolkit.py` file provides shared components for the GUI.

### asyncThread

A `QThread` subclass used to run blocking MTK operations without freezing the UI [mtkclient/gui/toolkit.py:103-122]().
- **Signals**: `sendToLogSignal`, `sendUpdateSignal`, `sendToProgressSignal`, `update_status_text`.
- **`run()`**: Executes the passed `function` with `parameters` [mtkclient/gui/toolkit.py:115-117]().

### TimeEstim

Calculates Estimated Time of Arrival (ETA) for flash operations [mtkclient/gui/toolkit.py:12-51]().
- **`calcProcessTime()`**: Static method calculating elapsed and remaining seconds [mtkclient/gui/toolkit.py:13-22]().
- **`update()`**: Returns a formatted string like `02dm:05ds` [mtkclient/gui/toolkit.py:30-51]().

### FDialog

Wraps `QFileDialog` for consistent file/directory selection [mtkclient/gui/toolkit.py:124-171]().
- **`save()`**: Selects output `.bin` file [mtkclient/gui/toolkit.py:132-143]().
- **`open()`**: Selects input `.bin` file [mtkclient/gui/toolkit.py:145-157]().
- **`opendir()`**: Selects existing directory, with special handling for Linux/FreeBSD native dialogs [mtkclient/gui/toolkit.py:159-171]().

**Sources:** [mtkclient/gui/toolkit.py:1-171]()

---

## Visual Themes

The GUI supports two themes defined in `mtkclient/gui/themes.py`.

| Theme | Implementation | Description |
|-------|----------------|-------------|
| **LIGHT_THEME** | [themes.py:5-25]() | Custom blue buttons over Qt's native light style. |
| **DARK_THEME** | [themes.py:27-213]() | Full QSS override with dark gray backgrounds (#2b2b2b) and blue highlights (#4a86c8). |

The `DARK_THEME` specifically targets:
- `QMainWindow`, `QDialog`, `QWidget` [themes.py:29]()
- `QProgressBar` and its `chunk` [themes.py:127-138]()
- `QTableWidget` and `QHeaderView` [themes.py:183-195]()

**Sources:** [mtkclient/gui/themes.py:1-213]()

---

