<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 6 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI.py](GUI.py)

</details>



This document covers Virtuailor's graphical user interface components, specifically the address range selection dialog implemented in `GUI.py`. This interface provides the primary user interaction point for configuring analysis parameters before the static analysis phase begins.

For information about the main orchestration logic that calls the GUI, see [Main Orchestrator](#4.1). For details about the static analysis that follows GUI input, see [Static Analysis Phase](#4).

## Overview

Virtuailor's user interface consists of a single modal dialog implemented using PyQt5. The interface serves a focused purpose: collecting the memory address range that users want to analyze for virtual function calls. This range selection is critical because it defines the scope of the static analysis phase.

The `VirtuailorBasicGUI` class provides a simple form-based interface that integrates directly with IDA Pro's plugin architecture.

**Sources:** [GUI.py:1-63]()

## Dialog Architecture

The GUI system is built around a single dialog class with callback-based communication:

```mermaid
classDiagram
    class VirtuailorBasicGUI {
        +QtWidgets.QDialog
        -values_cb: function
        -start_line: QtWidgets.QLineEdit
        -stop_line: QtWidgets.QLineEdit
        -base_line: field
        +populate_form(defaults)
        +on_button_clicked()
        +on_button_clicked_cancel()
    }
    
    class QtWidgets.QDialog {
        <<PyQt5>>
    }
    
    class MainOrchestrator {
        +calls GUI
    }
    
    VirtuailorBasicGUI --|> QtWidgets.QDialog
    MainOrchestrator --> VirtuailorBasicGUI : "creates with callback"
    VirtuailorBasicGUI --> MainOrchestrator : "returns via callback"
```

**Sources:** [GUI.py:5-10](), [GUI.py:47-51]()

## Dialog Components

The interface consists of several key components organized in a vertical layout:

| Component | Type | Purpose |
|-----------|------|---------|
| Title Label | `QtWidgets.QLabel` | Displays application name and instructions |
| Help Text | `QtWidgets.QLabel` | Explains how to target entire binary |
| Start Address Field | `QtWidgets.QLineEdit` | Hexadecimal start address input |
| End Address Field | `QtWidgets.QLineEdit` | Hexadecimal end address input |
| OK Button | `QtWidgets.QPushButton` | Confirms selection and triggers callback |
| Cancel Button | `QtWidgets.QPushButton` | Cancels operation and closes dialog |

The dialog layout is constructed in the `populate_form` method which builds the interface programmatically:

```mermaid
flowchart TD
    VBoxLayout["QtWidgets.QVBoxLayout"]
    TitleLabel["Title Label: 'Virtuailor-'"]
    HelpLabel["Help Label: 'target all binary'"]
    StartLabel["Start Address Label"]
    StartInput["start_line: QtWidgets.QLineEdit"]
    EndLabel["End Address Label"] 
    EndInput["stop_line: QtWidgets.QLineEdit"]
    OKButton["OK Button"]
    CancelButton["Cancel Button"]
    
    VBoxLayout --> TitleLabel
    VBoxLayout --> HelpLabel
    VBoxLayout --> StartLabel
    VBoxLayout --> StartInput
    VBoxLayout --> EndLabel
    VBoxLayout --> EndInput
    VBoxLayout --> OKButton
    VBoxLayout --> CancelButton
    
    StartInput --> |"setText(defaults['start'])"| StartLabel
    EndInput --> |"setText(defaults['end'])"| EndLabel
    OKButton --> |"clicked.connect"| OKHandler["on_button_clicked()"]
    CancelButton --> |"clicked.connect"| CancelHandler["on_button_clicked_cancel()"]
```

**Sources:** [GUI.py:11-46]()

## User Interaction Flow

The dialog follows a standard modal interaction pattern with callback-based result handling:

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "Main.py"
    participant GUI as "VirtuailorBasicGUI"
    participant IDA as "IDA Pro"
    
    MainPy->>GUI: __init__(callback, defaults)
    GUI->>GUI: populate_form(defaults)
    GUI->>User: Show dialog
    
    alt User clicks OK
        User->>GUI: Enter addresses & click OK
        GUI->>GUI: on_button_clicked()
        Note over GUI: Parse hex addresses
        GUI->>GUI: int(start_line.text(), 16)
        GUI->>GUI: int(stop_line.text(), 16)
        GUI->>MainPy: values_cb(start, end)
        GUI->>GUI: close()
    else User clicks Cancel
        User->>GUI: Click Cancel
        GUI->>GUI: on_button_clicked_cancel()
        Note over GUI: Set invalid marker
        GUI->>GUI: start_line.text = "banana"
        GUI->>GUI: close()
    end
    
    MainPy->>MainPy: Continue with analysis
```

**Sources:** [GUI.py:47-62]()

## Input Validation and Processing

The dialog handles hexadecimal address input with basic parsing:

- **Input Format**: Hexadecimal addresses without `0x` prefix
- **Parsing**: Uses `int(text, 16)` for conversion from hex strings to integers
- **Default Values**: Pre-populated from `defaults` dictionary passed during initialization
- **Error Handling**: Basic parsing errors would raise exceptions during `int()` conversion

The cancel operation sets a distinctive marker (`"banana"`) in the start field, likely used by the calling code to detect cancellation.

**Sources:** [GUI.py:52-61]()

## Integration with Main System

The GUI integrates with the main system through a callback pattern:

```mermaid
graph LR
    subgraph "Static Analysis Initiation"
        MainPy["Main.py"]
        GUI["VirtuailorBasicGUI"]
        Callback["values_cb callback"]
    end
    
    subgraph "Analysis Pipeline"
        VtableAddr["vtableAddress.py"]
        AddBP["AddBP.py"]
    end
    
    MainPy --> |"create with callback"| GUI
    GUI --> |"user input"| Callback
    Callback --> |"(start, end)"| MainPy
    MainPy --> |"proceed with range"| VtableAddr
    VtableAddr --> AddBP
```

The dialog serves as the entry point for user configuration before the automated analysis begins. Once address ranges are collected, the main orchestrator proceeds with virtual call detection within the specified bounds.

**Sources:** [GUI.py:47-57]()

## Technical Implementation Details

The `VirtuailorBasicGUI` class implementation includes:

- **Inheritance**: Extends `QtWidgets.QDialog` with specific window flags (`QtCore.Qt.WindowSystemMenuHint | QtCore.Qt.WindowTitleHint`)
- **State Management**: Stores callback reference and UI elements as instance variables
- **Modal Behavior**: Dialog blocks execution until user interaction completes
- **Memory Management**: Dialog closes and releases resources after callback execution

The interface uses standard PyQt5 patterns with signal-slot connections for button handling and programmatic layout construction.

**Sources:** [GUI.py:5-10](), [GUI.py:47-51]()

---

