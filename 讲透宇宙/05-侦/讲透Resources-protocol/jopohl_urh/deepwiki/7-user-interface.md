<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 7 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/MainController.py](src/urh/controller/MainController.py)
- [src/urh/ui/ui_main.py](src/urh/ui/ui_main.py)
- [src/urh/ui/ui_signal_frame.py](src/urh/ui/ui_signal_frame.py)
- [src/urh/ui/views/TextEditProtocolView.py](src/urh/ui/views/TextEditProtocolView.py)

</details>



This page documents the main user interface components of the Universal Radio Hacker (URH) application. It explains the structure and functionality of the primary UI elements, including the main window, tab system, and signal visualization components. For information about specific dialogs like the Send/Receive Dialog, see [Send/Receive Dialog](#7.1).

## Main Window Layout

The URH main window is organized into a flexible layout with several key areas:

```mermaid
graph TB
    subgraph "URH Main Window"
        Menubar["Menu Bar"]
        Splitter["Main Splitter"]
        StatusArea["Status Area"]
        
        Menubar --> Splitter
        Splitter --> StatusArea
        
        subgraph "Left Panel"
            FileTree["File Tree Browser"]
            ProjectTabs["Project Info Tabs"]
        end
        
        subgraph "Right Panel"
            TabWidget["Main Tab Widget"]
        end
        
        Splitter --> FileTree
        FileTree --> ProjectTabs
        Splitter --> TabWidget
    end
```

The main window uses a horizontal splitter that divides the interface into two main sections:

1. **Left Panel**: Contains a file browser and project information tabs
2. **Right Panel**: Houses the main tab widget with the four functional areas of URH

Sources: [src/urh/controller/MainController.py:29-182](), [src/urh/ui/ui_main.py:14-172]()

### File Browser and Project Panel

The left side of the main window contains:

- **File Tree Browser**: Allows navigation of the file system to open signal files
- **Project Information**: Contains tabs for:
  - Participants: List of signal participants in the current project
  - Description: Text area for project documentation

Users can show or hide the file tree panel using the "Show file tree" option in the Edit menu or by pressing F10.

Sources: [src/urh/controller/MainController.py:347-349](), [src/urh/ui/ui_main.py:42-126]()

### Main Tab Widget

The right side of the main window hosts a tab widget with four primary tabs:

```mermaid
graph LR
    subgraph "Main Tab Widget"
        InterpretationTab["Interpretation Tab"]
        AnalysisTab["Analysis Tab"]
        GeneratorTab["Generator Tab"]
        SimulatorTab["Simulator Tab"]
    end
    
    InterpretationTab -->|"Pass decoded\nsignals"| AnalysisTab
    AnalysisTab -->|"Use message\ntypes"| GeneratorTab
    GeneratorTab -->|"Configure\nsimulation"| SimulatorTab
```

Each tab represents a different stage in the signal analysis and manipulation workflow:

1. **Interpretation Tab**: For loading, viewing, and demodulating raw signals
2. **Analysis Tab**: For interpreting and analyzing protocol messages from signals
3. **Generator Tab**: For creating and modifying protocol messages
4. **Simulator Tab**: For simulating device communication using created messages

Sources: [src/urh/controller/MainController.py:57-83](), [src/urh/ui/ui_main.py:127-163]()

## Menu Structure

URH provides a comprehensive menu system with the following main menus:

### File Menu

Contains options for project management and signal acquisition:

- New/Open/Save project options
- Open files and directories
- Recent files list
- Signal recording and spectrum analysis tools
- Import options

### Edit Menu

Provides access to configuration and view options:

- Decoding settings
- Application options
- View settings (file tree, fullscreen)
- Signal detection settings

### Help Menu

Contains information about the application:

- About URH
- About Qt (framework used)

Sources: [src/urh/ui/ui_main.py:173-427](), [src/urh/controller/MainController.py:204-361]()

## Tab Controllers and Their Relationship

The URH interface is powered by a set of controllers that manage the functionality of each tab:

```mermaid
classDiagram
    class MainController {
        +ui: Ui_MainWindow
        +signal_tab_controller
        +compare_frame_controller
        +generator_tab_controller
        +simulator_tab_controller
        +undo_group
        +project_manager
    }
    
    class SignalTabController {
        +signal_frames[]
        +signal_undo_stack
        +add_signal_frame()
        +add_empty_frame()
        +close_all()
    }
    
    class CompareFrameController {
        +protocol_undo_stack
        +proto_analyzer
        +decodings
        +set_shown_protocols()
    }
    
    class GeneratorTabController {
        +generator_undo_stack
        +table_model
        +modulators
        +refresh_modulators()
    }
    
    class SimulatorTabController {
        +simulator_config
        +simulator_scene
        +simulator_message_table
    }
    
    MainController --> SignalTabController
    MainController --> CompareFrameController
    MainController --> GeneratorTabController
    MainController --> SimulatorTabController
    
    SignalTabController ..> CompareFrameController: signals_created
    CompareFrameController ..> GeneratorTabController: protocol_data
    GeneratorTabController ..> SimulatorTabController: message_data
```

This architecture follows the Model-View-Controller pattern, with each tab controller managing its specific UI components and interacting with the data models.

Sources: [src/urh/controller/MainController.py:44-96]()

## Interpretation Tab

The Interpretation tab is dedicated to viewing and manipulating raw signals. It allows users to:

- Visualize signal waveforms and spectrograms
- Demodulate signals
- Configure signal parameters (modulation type, samples per symbol, etc.)
- Extract protocol information from signals

### Signal Frame Components

Each signal in the Interpretation tab is displayed in a SignalFrame, which contains:

```mermaid
graph TB
    subgraph "SignalFrame"
        Header["Signal Header (Name, Type, Controls)"]
        Splitter["Vertical Splitter"]
        
        subgraph "Upper Area"
            SignalView["Signal View\n(EpicGraphicView)"]
            SpectrogramView["Spectrogram View"]
            YScaleSlider["Y-Scale Slider"]
        end
        
        subgraph "Lower Area"
            ProtocolView["Protocol View\n(TextEditProtocolView)"]
        end
        
        subgraph "Left Panel"
            SignalControls["Signal Parameters\nand Configuration"]
        end
        
        Header --> Splitter
        Splitter --> Upper Area
        Splitter --> Lower Area
        SignalControls --- Header
    end
```

The SignalFrame provides:

1. **Signal Visualization**: 
   - Analog view (raw signal)
   - Demodulated view (bits)
   - Spectrogram view (frequency analysis)
   - I/Q view (complex signal components)

2. **Signal Configuration**:
   - Modulation type (ASK, FSK, PSK)
   - Samples per symbol
   - Noise threshold
   - Error tolerance
   - Center/offset values

3. **Protocol Extraction**:
   - View demodulated data as bits, hex, or ASCII
   - Navigate and edit protocol data
   - Link protocol selection with signal view

Sources: [src/urh/ui/ui_signal_frame.py:13-862]()

## Analysis Tab

The Analysis tab provides tools for analyzing protocol messages extracted from signals:

- Protocol table for viewing and comparing messages
- Message type and label configuration 
- Message filtering and organization
- Protocol export and import

The tab allows users to:

- Compare multiple protocol messages
- Group messages into message types
- Define and identify field meanings within messages
- Analyze patterns in the protocol data

Sources: [src/urh/controller/MainController.py:61-66]()

## Generator Tab

The Generator tab enables users to create and modify protocol messages for transmission:

- Protocol message creation and editing
- Modulation parameter configuration
- Signal generation preview
- Message transmission to devices

This tab is useful for:
- Creating messages based on analyzed protocols
- Testing device responses to specific commands
- Fuzzing protocol fields for security testing

Sources: [src/urh/controller/MainController.py:70-74]()

## Simulator Tab

The Simulator tab provides a visual environment for creating and testing communication flows:

- Visual simulation scene for designing device interactions
- Participant configuration for multiple devices
- Message sequence definition
- Live simulation execution

The simulator allows users to:
- Create complex device interaction scenarios
- Test protocol behaviors in controlled environments
- Verify device responses to specific messages

Sources: [src/urh/controller/MainController.py:76-81]()

## TextEditProtocolView Component

The protocol view component appears in signal frames and allows viewing protocol data in different formats:

```mermaid
graph TB
    subgraph "TextEditProtocolView"
        TextView["Text Area"]
        ContextMenu["Context Menu"]
        
        TextView --- ContextMenu
        
        subgraph "View Options"
            BitsView["Bits View"]
            HexView["Hex View"]
            ASCIIView["ASCII View"]
        end
        
        subgraph "Actions"
            ParticipantAssignment["Participant Assignment"]
            ZoomToBits["Zoom to Bits in Signal"]
            LineWrap["Toggle Line Wrap"]
        end
        
        ContextMenu --> View Options
        ContextMenu --> Actions
    end
```

This component provides:
- Multiple viewing formats (bits, hex, ASCII)
- Participant assignment for messages
- Synchronization with signal selection
- Context menu for additional actions

Sources: [src/urh/ui/views/TextEditProtocolView.py:6-156]()

## User Interface Workflow

The typical workflow through the URH interface follows this progression:

1. **Signal Acquisition**: 
   - Load signals from files or record new signals using the Record Dialog
   - Signals appear in the Interpretation tab

2. **Signal Analysis**:
   - Configure signal parameters (modulation, samples per symbol, etc.)
   - Demodulate signal to extract binary data
   - Visualize signal in different views (analog, demodulated, spectrogram)

3. **Protocol Analysis**:
   - Extract protocol messages from demodulated signals
   - Compare and analyze messages in the Analysis tab
   - Identify message types and field meanings

4. **Message Generation**:
   - Create new messages based on analyzed protocols in the Generator tab
   - Configure modulation parameters for transmission
   - Test messages by sending to devices

5. **Simulation**:
   - Create communication scenarios in the Simulator tab
   - Define participant behaviors and message sequences
   - Run simulations to test protocol behaviors

This workflow represents the complete signal analysis pipeline from acquisition to simulation, with each tab representing a specific stage in the process.

Sources: [src/urh/controller/MainController.py:44-96](), [src/urh/controller/MainController.py:807-850]()

## Interface Settings and Preferences

URH provides various settings to customize the user interface:

- Default view mode (bits, hex, ASCII)
- Signal visualization preferences
- Protocol display options
- Automatic signal detection settings
- File tree visibility toggle

These settings can be configured through the Options dialog accessed from the Edit menu.

Sources: [src/urh/controller/MainController.py:600-607](), [src/urh/controller/MainController.py:246-248]()

---

