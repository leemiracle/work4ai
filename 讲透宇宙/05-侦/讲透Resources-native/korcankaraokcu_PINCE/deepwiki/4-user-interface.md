<!-- source: DeepWiki mcp.deepwiki.com · repo korcankaraokcu/PINCE · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/Labels/FlagRegisterLabel.py](GUI/Labels/FlagRegisterLabel.py)
- [GUI/Labels/RegisterLabel.py](GUI/Labels/RegisterLabel.py)
- [GUI/MainWindow.py](GUI/MainWindow.py)
- [GUI/MainWindow.ui](GUI/MainWindow.ui)
- [GUI/MemoryViewerWindow.py](GUI/MemoryViewerWindow.py)
- [GUI/MemoryViewerWindow.ui](GUI/MemoryViewerWindow.ui)
- [GUI/Utils/guiutils.py](GUI/Utils/guiutils.py)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.py](GUI/Widgets/SessionNotes/Form/SessionNotes.py)

</details>



This document covers PINCE's graphical user interface system, including the main application windows, specialized dialogs, custom widgets, and GUI interaction patterns. The UI is built using PyQt6 and provides a comprehensive interface for memory editing, debugging, and reverse engineering tasks.

For information about the underlying core architecture that drives the UI, see [Core Architecture](#3). For details about user interaction workflows and features, see the individual subsections under [User Interface](#4).

## UI System Architecture

PINCE's user interface is organized around three primary windows, each serving distinct but interconnected purposes in the reverse engineering workflow.

```mermaid
graph TB
    subgraph "Primary Windows"
        MW["MainWindow<br/>(Ui_MainWindow)"]
        MV["MemoryViewerWindow<br/>(Ui_MainWindow_MemoryView)"]
        LE["LibpinceEngineWindow<br/>(LibpinceEngineWindow)"]
    end
    
    subgraph "Main Window Components"
        AT["treeWidget_AddressTable<br/>(QAddressTree)"]
        VST["tableWidget_valuesearchtable<br/>(QTableWidget)"]
        TB["widget_Scanbox<br/>(Scan Controls)"]
        PB["Process Controls<br/>(Attach/Open/Save buttons)"]
    end
    
    subgraph "Memory Viewer Components"
        DA["tableWidget_Disassemble<br/>(QTableWidget)"]
        REG["widget_Registers<br/>(Register display)"]
        HEX["widget_HexView<br/>(Memory hex editor)"]
        STACK["widget_StackView<br/>(Stack inspector)"]
    end
    
    subgraph "Engine Components"
        TAB["tabWidget<br/>(QTabWidget)"]
        SE["ScriptEditor<br/>(QPlainTextEdit)"]
    end
    
    MW --> AT
    MW --> VST
    MW --> TB
    MW --> PB
    MW --> MV
    
    MV --> DA
    MV --> REG
    MV --> HEX
    MV --> STACK
    
    MW --> LE
    LE --> TAB
    TAB --> SE
```

**Sources:** [GUI/MainWindow.py:12-306](), [GUI/MemoryViewerWindow.py:12-200](), [GUI/Widgets/SessionNotes/Form/SessionNotes.py:12-34]()

## Main Window Interface

The main window (`Ui_MainWindow`) serves as the primary entry point and orchestrates process attachment, memory scanning, and address management operations. For details, see [Main Window](#4.1).

```mermaid
graph TB
    subgraph "Main Window Layout Structure"
        GRID["gridLayout<br/>(Central layout)"]
        
        subgraph "Row 0: Toolbar"
            TOOLBAR["horizontalLayout_5"]
            ATTACH["pushButton_AttachProcess"]
            OPEN["pushButton_Open"]
            SAVE["pushButton_Save"]
            WIKI["pushButton_Wiki"]
            ABOUT["pushButton_About"]
            PROC_LABEL["label_SelectedProcess"]
            STATUS["label_InferiorStatus"]
            PROGRESS["progressBar"]
            CONSOLE["pushButton_Console"]
            SETTINGS["pushButton_Settings"]
        end
        
        subgraph "Row 1: Scan Area"
            SCAN_LAYOUT["horizontalLayout_9"]
            SCAN_TABLE["tableWidget_valuesearchtable"]
            SCAN_BOX["widget_Scanbox"]
        end
        
        subgraph "Row 2: Address Controls"
            ADDR_CONTROLS["horizontalLayout_8"]
            MEM_VIEW["pushButton_MemoryView"]
            COPY_BTN["pushButton_CopyToAddressTable"]
            CLEAN_BTN["pushButton_CleanAddressTable"]
            REFRESH_BTN["pushButton_RefreshAdressTable"]
            ADD_MANUAL["pushButton_AddAddressManually"]
        end
        
        subgraph "Row 3: Address Table"
            ADDR_TABLE["treeWidget_AddressTable<br/>(QAddressTree)"]
        end
    end
    
    GRID --> TOOLBAR
    GRID --> SCAN_LAYOUT
    GRID --> ADDR_CONTROLS
    GRID --> ADDR_TABLE
    
    TOOLBAR --> ATTACH
    TOOLBAR --> OPEN
    TOOLBAR --> SAVE
    TOOLBAR --> PROC_LABEL
    TOOLBAR --> PROGRESS
    TOOLBAR --> SETTINGS
    
    SCAN_LAYOUT --> SCAN_TABLE
    SCAN_LAYOUT --> SCAN_BOX
    
    ADDR_CONTROLS --> MEM_VIEW
    ADDR_CONTROLS --> ADD_MANUAL
```

**Sources:** [GUI/MainWindow.py:13-257](), [GUI/MainWindow.ui:16-578]()

### Address Table Management
The address table uses a custom `QAddressTree` widget that extends `QTreeWidget` to provide specialized functionality for managing memory addresses with hierarchical organization. For details, see [Address Management](#4.3).

| Column | Purpose | Widget Property |
|--------|---------|-----------------|
| Freeze | Toggle value freezing | `headerItem().setText(0, "Freeze")` |
| Description | Address description | `headerItem().setText(1, "Description")` |
| Address | Memory address | `headerItem().setText(2, "Address")` |
| Type | Data type | `headerItem().setText(3, "Type")` |
| Value | Current value | `headerItem().setText(4, "Value")` |

**Sources:** [GUI/MainWindow.py:51-59](), [GUI/MainWindow.ui:140-171]()

## Memory Viewer Window

The Memory Viewer (`Ui_MainWindow_MemoryView`) provides a comprehensive interface for examining memory contents, disassembly, registers, and stack data through a sophisticated splitter-based layout. For details, see [Memory Viewer](#4.2).

```mermaid
graph TB
    subgraph "Memory Viewer Layout Hierarchy"
        MAIN_SPLITTER["splitter_MainMiddle<br/>(Vertical)"]
        
        subgraph "Upper Section"
            UPPER_SPLITTER["splitter_Disassemble_Registers<br/>(Horizontal)"]
            
            subgraph "Disassembly Panel"
                DISASM_WIDGET["widget_Disassemble"]
                DISASM_TABLE["tableWidget_Disassemble"]
                DISASM_SCROLL["verticalScrollBar_Disassemble"]
            end
            
            subgraph "Registers Panel"
                REG_WIDGET["widget_Registers"]
                REG_SCROLL["scrollArea_Registers"]
                REG_STACK["stackedWidget<br/>(32/64-bit register sets)"]
                REG_64["registers_64"]
                REG_32["registers_32"]
            end
        end
        
        subgraph "Lower Section"
            LOWER_SPLITTER["splitter_HexView_StackView<br/>(Horizontal)"]
            HEX_WIDGET["widget_HexView"]
            STACK_WIDGET["widget_StackView"]
        end
    end
    
    MAIN_SPLITTER --> UPPER_SPLITTER
    MAIN_SPLITTER --> LOWER_SPLITTER
    
    UPPER_SPLITTER --> DISASM_WIDGET
    UPPER_SPLITTER --> REG_WIDGET
    
    DISASM_WIDGET --> DISASM_TABLE
    DISASM_WIDGET --> DISASM_SCROLL
    
    REG_WIDGET --> REG_SCROLL
    REG_SCROLL --> REG_STACK
    REG_STACK --> REG_64
    REG_STACK --> REG_32
```

**Sources:** [GUI/MemoryViewerWindow.py:22-120](), [GUI/MemoryViewerWindow.ui:34-235]()

### Register Display System
The register display uses a `QStackedWidget` to switch between 32-bit and 64-bit register layouts, with specialized label widgets like `QRegisterLabel` and `QFlagRegisterLabel` for interactive register editing. For details, see [Register Management](#4.8).

**Sources:** [GUI/Labels/RegisterLabel.py:26-83](), [GUI/Labels/FlagRegisterLabel.py:26-63]()

## Specialized Tools and Visualization

PINCE includes several specialized interfaces for advanced analysis:

*   **Memory Visualization**: Detailed hex and ASCII views with synchronized navigation. For details, see [Memory Visualization](#4.4).
*   **Specialized Analysis Tools**: Dialogs for instruction tracing (`TraceInstructionsPromptDialog`), code dissection, and string references. For details, see [Specialized Analysis Tools](#4.5).
*   **Pointer Scanning**: Dedicated interfaces for searching and filtering pointer chains using `.lmptr` maps. For details, see [Pointer Scanning](#4.6).
*   **Settings & Configuration**: Global application configuration, hotkeys, and theme management via `themes.py`. For details, see [Settings & Configuration](#4.7).

## GUI Utility Layer

The codebase provides a set of utilities in `guiutils.py` to maintain consistency across different windows and dialogs.

| Function | Purpose |
|----------|---------|
| `center(window)` | Centers a window on the desktop screen. |
| `fill_value_combobox(combobox)` | Populates a combobox with standard PINCE data types (Int32, Float, etc.). |
| `validator_map` | Provides `QRegularExpressionValidator` instances for hex, int, and float inputs. |

**Sources:** [GUI/Utils/guiutils.py:39-45](), [GUI/Utils/guiutils.py:57-63](), [GUI/Utils/guiutils.py:99-108]()

## Interaction Patterns

PINCE follows a specific pattern for handling user input and inferior state:
1.  **State Checking**: Before performing actions like editing registers, the UI checks `debugcore.inferior_status` to ensure the process is stopped. [GUI/Labels/RegisterLabel.py:44-51]()
2.  **Context Menus**: Most widgets provide right-click menus for common tasks like copying values or showing addresses in HexView. [GUI/Labels/RegisterLabel.py:64-83]()
3.  **Dynamic Updates**: Labels like `QRegisterLabel` change color (e.g., to red) when their value changes compared to the previous state. [GUI/Labels/RegisterLabel.py:30-37]()

---

