<!-- source: DeepWiki mcp.deepwiki.com · repo ainfosec/FISSURE · page 4 Dashboard · fetched 2026-11-16 -->

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Archive/TPMS_Good_315_1MSps_padding.iq](Archive/TPMS_Good_315_1MSps_padding.iq)
- [UI/FissureDashboard.ui](UI/FissureDashboard.ui)
- [UI/options.ui](UI/options.ui)
- [YAML/User Configs/default.yaml](YAML/User Configs/default.yaml)
- [docs/RTD/_build/doctrees/environment.pickle](docs/RTD/_build/doctrees/environment.pickle)
- [docs/RTD/_build/doctrees/pages/operation.doctree](docs/RTD/_build/doctrees/pages/operation.doctree)
- [docs/RTD/_build/html/_sources/pages/operation.rst.txt](docs/RTD/_build/html/_sources/pages/operation.rst.txt)
- [docs/RTD/_build/html/pages/operation.html](docs/RTD/_build/html/pages/operation.html)
- [docs/RTD/_build/html/searchindex.js](docs/RTD/_build/html/searchindex.js)
- [docs/RTD/pages/operation.rst](docs/RTD/pages/operation.rst)
- [fissure/Dashboard/Frontend.py](fissure/Dashboard/Frontend.py)
- [fissure/Dashboard/Slots/MenuBarSlots.py](fissure/Dashboard/Slots/MenuBarSlots.py)
- [fissure/Dashboard/UI_Components/Qt5.py](fissure/Dashboard/UI_Components/Qt5.py)

</details>



The Dashboard is the primary user interface for the FISSURE framework. It provides a centralized graphical environment that allows users to interact with all aspects of the system, from configuring sensor nodes and hardware to performing signal analysis, protocol discovery, and attack execution. This document describes the Dashboard's architecture, user interface components, and core functionality.

## 1. Dashboard Architecture

The Dashboard follows a Model-View-Controller (MVC) architecture with clear separation between UI components, application logic, and event handling.

### Diagram: Dashboard Architecture

```mermaid
graph TD
    subgraph "Dashboard"
        FE["Frontend (UI)"]
        BE["Backend (Logic)"]
        SIG["Signals"]
        SLOT["Slots"]
    end
    
    USER["User"] --> FE
    FE <--> SIG
    SIG --> SLOT
    SLOT --> BE
    BE <--> HIPRFISR["HIPRFISR Server"]
    HIPRFISR <--> SN["Sensor Nodes"]
    
    BE <--> DB[(Library Database)]
    
    FE --> UICOMP["UI Components"]
    UICOMP --> MPL["MPL Canvas"]
    UICOMP --> QT["Qt Widgets"]
    
    SLOT --> TAB["Tab-Specific Slots"]
    TAB --> TSI["TSITabSlots"]
    TAB --> PD["PDTabSlots"]
    TAB --> ATTACK["AttackTabSlots"]
    TAB --> IQ["IQDataTabSlots"]
    TAB --> ARCHIVE["ArchiveTabSlots"]
    TAB --> SN_SLOTS["SensorNodesTabSlots"]
    TAB --> LIB["LibraryTabSlots"]
    TAB --> LOG["LogTabSlots"]
    TAB --> MENU["MenuBarSlots"]
    TAB --> STATUS["StatusBarSlots"]
    TAB --> TOP["TopBarSlots"]
```

Sources: [fissure/Dashboard/Frontend.py:1-192](), [fissure/Dashboard/Slots/MenuBarSlots.py:1-26]()

### Key Components

1. **Frontend**: The main UI class that creates and manages all visual elements
2. **Backend**: Handles application logic, data processing, and system communication
3. **Signals**: Manages signal propagation for asynchronous events
4. **Slots**: Event handlers that respond to user interactions and system events
5. **UI Components**: Specialized widgets and canvases for data visualization
6. **Tab-Specific Slots**: Dedicated event handlers for each functional tab

## 2. Dashboard Initialization Process

When the Dashboard launches, it follows a structured initialization sequence to set up the UI, establish connections, and prepare the system for operation.

### Diagram: Dashboard Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant HIPRFISR
    participant SensorNodes
    
    User->>Frontend: Launch Dashboard
    Frontend->>Frontend: Display Splash Screen
    Frontend->>Frontend: Initialize UI
    Frontend->>Frontend: Initialize Signals
    Frontend->>Backend: Create Backend
    Backend->>Backend: Load Settings
    Backend->>Backend: Set Logging Levels
    Frontend->>Frontend: Setup Status Bar
    
    alt Auto Connect Enabled
        Frontend->>HIPRFISR: Connect to HIPRFISR
        HIPRFISR->>SensorNodes: Get Available Nodes
        SensorNodes-->>HIPRFISR: Return Node List
        HIPRFISR-->>Frontend: Return Node Info
        Frontend->>Frontend: Initialize Tabs
    else Manual Connect
        Frontend->>Frontend: Initialize Tabs (Limited)
        User->>Frontend: Connect to HIPRFISR
        Frontend->>HIPRFISR: Connect Request
    end
    
    Frontend->>Frontend: Apply Color Mode
    Frontend->>User: Show Dashboard
```

Sources: [fissure/Dashboard/Frontend.py:66-191]()

## 3. User Interface Components

The Dashboard UI is organized into several key areas that provide access to different functionalities of the FISSURE framework.

### Diagram: Dashboard UI Structure

```mermaid
graph TD
    Dashboard["Dashboard Window"]
    
    Dashboard --> MenuBar["Menu Bar"]
    Dashboard --> TopBar["Top Bar"]
    Dashboard --> TabWidget["Tab Widget"]
    Dashboard --> StatusBar["Status Bar"]
    
    MenuBar --> FileMenu["File Menu"]
    MenuBar --> ViewMenu["View Menu"]
    MenuBar --> OptionsMenu["Options Menu"]
    MenuBar --> StandaloneMenu["Standalone Menu"]
    MenuBar --> ToolsMenu["Tools Menu"]
    MenuBar --> HelpMenu["Help Menu"]
    
    TopBar --> SensorButtons["Sensor Node Buttons"]
    TopBar --> SystemButton["System Button"]
    
    TabWidget --> AutomationTab["Automation Tab"]
    TabWidget --> TSITab["TSI Tab"]
    TabWidget --> PDTab["PD Tab"]
    TabWidget --> AttackTab["Attack Tab"]
    TabWidget --> IQTab["IQ Data Tab"]
    TabWidget --> ArchiveTab["Archive Tab"]
    TabWidget --> SensorNodesTab["Sensor Nodes Tab"]
    TabWidget --> LibraryTab["Library Tab"]
    TabWidget --> LogTab["Log Tab"]
    
    StatusBar --> StatusInfo["Status Information"]
    StatusBar --> NodeInfo["Node Information"]
    StatusBar --> HWInfo["Hardware Information"]
```

Sources: [fissure/Dashboard/Frontend.py:100-121](), [UI/FissureDashboard.ui:1-60]()

### Window Layout and Components

The Dashboard window has a default size of 1280x1024 pixels and consists of these main components:

1. **Menu Bar**: Provides access to various tools, options, and configurations
2. **Top Bar**: Contains sensor node buttons for configuring and selecting hardware
3. **Tab Widget**: Organizes functionality into specialized tabs
4. **Status Bar**: Displays system status and information

## 4. Dashboard Tabs

The Dashboard organizes its functionality into specialized tabs, each providing access to different capabilities of the FISSURE framework.

| Tab Name | Purpose | Key Features |
|----------|----------|-------------|
| Automation | Controls system automation | Manual mode, Discovery mode, Target mode, Custom mode |
| TSI | Target Signal Identification | Signal detection, conditioning, feature extraction, classification |
| PD | Protocol Discovery | Demodulation, bit slicing, data viewing, dissection, sniffing |
| Attack | Attack execution | Single-stage attacks, multi-stage attacks, packet crafting, fuzzing |
| IQ Data | IQ data management | Recording, playback, inspection, manipulation, analysis |
| Archive | Archive management | Downloading datasets, replaying archived signals |
| Sensor Nodes | Sensor node management | Node configuration, file management, autorun playlists |
| Library | Resource management | Browsing, searching, and managing system resources |
| Log | System logging | Displaying system logs and messages |

Sources: [fissure/Dashboard/Frontend.py:192-882]()

## 5. Tabs Initialization

Each tab is initialized separately with specific configurations and components. The initialization happens in the `__init2__` method after a connection to HIPRFISR is established.

### Tab Initialization Process

```mermaid
flowchart TD
    Init2["__init2__()"] --> CheckLib{{"Library Available?"}}
    
    CheckLib -->|Yes| InitTabs["Initialize All Tabs"]
    CheckLib -->|No| Skip["Skip Tab Initialization"]
    
    InitTabs --> InitAuto["__init_Automation__()"]
    InitTabs --> InitTSI["__init_TSI__()"]
    InitTabs --> InitPD["__init_PD__()"]
    InitTabs --> InitAttack["__init_Attack__()"]
    InitTabs --> InitIQ["__init_IQ__()"]
    InitTabs --> InitArchive["__init_Archive__()"]
    InitTabs --> InitSensorNodes["__init_Sensor_Nodes__()"]
    InitTabs --> InitLibrary["__init_Library__()"]
    
    InitAuto --> SetupUI["Set up tab-specific UI components"]
    InitTSI --> LoadDefaults["Load default values"]
    InitPD --> ConfigureTables["Configure tables and widgets"]
    InitAttack --> SetupAttackList["Set up attack list and templates"]
    InitIQ --> ConfigureCanvases["Configure Matplotlib canvases"]
    InitArchive --> PopulateArchive["Populate archive data"]
    InitSensorNodes --> SetupTreeViews["Set up file tree views"]
    InitLibrary --> LoadProtocols["Load protocols and resources"]
```

Sources: [fissure/Dashboard/Frontend.py:169-192](), [fissure/Dashboard/Frontend.py:193-882]()

## 6. Style and Appearance

The Dashboard supports different color modes and styling options to customize the user interface.

### Style Sheet Management

The Dashboard uses CSS-like style sheets to define its appearance. The style sheet management is primarily handled by the `MenuBarSlots.py` module, which provides functions for setting light mode, dark mode, or custom color schemes.

```mermaid
flowchart TD
    setStyleSheet["setStyleSheet()"] --> Mode{{"Style Mode?"}}
    
    Mode -->|"light"| LightMode["__lightMode__()"]
    Mode -->|"dark"| DarkMode["__darkMode__()"]
    Mode -->|"custom"| CustomMode["__customMode__()"]
    Mode -->|"random"| RandomMode["__customMode__(random=True)"]
    
    LightMode --> UpdateSettings["Update Settings Dictionary"]
    DarkMode --> UpdateSettings
    CustomMode --> Dialog["Show CustomColor Dialog"]
    RandomMode --> GenerateRandom["Generate Random Colors"]
    
    Dialog -->|"Apply"| UpdateSettings
    Dialog -->|"Cancel"| Return["Return without changes"]
    
    GenerateRandom --> UpdateSettings
    
    UpdateSettings --> UpdateStylesheet["Update Stylesheet with Settings"]
    UpdateStylesheet --> ApplyStylesheet["Apply Stylesheet to UI"]
    ApplyStylesheet --> RefreshWidgets["Refresh Custom Widgets"]
```

Sources: [fissure/Dashboard/Slots/MenuBarSlots.py:36-313]()

The style system supports:
- Light mode (default)
- Dark mode
- Custom color schemes
- Random color generation

## 7. Sensor Node Management

The Dashboard allows configuration and management of sensor nodes, which are responsible for interfacing with hardware devices and executing operations.

### Sensor Node Configuration

The top bar of the Dashboard contains buttons for configuring and selecting sensor nodes. These buttons provide access to the sensor node configuration window, which allows users to:

1. Configure local or remote sensor nodes
2. Scan for connected hardware
3. Assign hardware to components
4. Set up network connections
5. Manage files on sensor nodes
6. Configure autorun playlists

Sources: [fissure/Dashboard/Frontend.py:106-120]()

## 8. Settings and Configuration

The Dashboard uses a settings dictionary to store and manage configuration options. These settings are loaded from and saved to YAML files.

### Key Settings

The default settings are stored in the `YAML/User Configs/default.yaml` file and include:

| Setting Category | Description | Example Settings |
|-----------------|-------------|------------------|
| Appearance | UI appearance settings | color_mode, color1-13, icon_style |
| Communication | Communication ports and addresses | dashboard_hiprfisr_dealer_port, dashboard_pub_port |
| Hardware | Hardware configurations | sensor_node1, sensor_node2, etc. |
| Automation | Automation settings | startup_automation_mode, SOI_trigger_mode |
| Logging | Logging levels and options | console_logging_level, file_logging_level |
| UI | UI settings | qt_scale_factor, remember_configuration |

Sources: [YAML/User Configs/default.yaml:1-180]()

### Options Dialog

The Dashboard provides an Options dialog for configuring various aspects of the system. The dialog is accessible from the Menu Bar and displays tab-specific settings.

![Options Dialog UI](UI/options.ui)

Sources: [UI/options.ui:1-100](), [fissure/Dashboard/Slots/MenuBarSlots.py:321-345]()

## 9. Communication and Integration

The Dashboard communicates with other components of the FISSURE framework using ZeroMQ (ZMQ) messaging.

### Communication Architecture

```mermaid
flowchart TD
    Dashboard --> HIPRFISR["HIPRFISR Server"]
    HIPRFISR --> TSI["Target Signal Identifier"]
    HIPRFISR --> PD["Protocol Discovery"]
    HIPRFISR --> SensorNode1["Sensor Node 1"]
    HIPRFISR --> SensorNode2["Sensor Node 2"]
    HIPRFISR --> SensorNodeN["Sensor Node N"]
    
    subgraph "Communication Channels"
        direction LR
        D_H["Dashboard-HIPRFISR"]
        H_SN["HIPRFISR-Sensor Node"]
        H_TSI["HIPRFISR-TSI"]
        H_PD["HIPRFISR-PD"]
    end
    
    Dashboard -.-> D_H
    HIPRFISR -.-> D_H
    HIPRFISR -.-> H_SN
    SensorNode1 -.-> H_SN
    SensorNode2 -.-> H_SN
    SensorNodeN -.-> H_SN
    HIPRFISR -.-> H_TSI
    TSI -.-> H_TSI
    HIPRFISR -.-> H_PD
    PD -.-> H_PD
    
    subgraph "Message Types"
        CMD["Commands"]
        DATA["Data"]
        STATUS["Status"]
        HB["Heartbeat"]
    end
    
    D_H -.-> CMD
    D_H -.-> STATUS
    H_SN -.-> CMD
    H_SN -.-> DATA
    H_SN -.-> STATUS
    H_SN -.-> HB
    H_TSI -.-> DATA
    H_PD -.-> DATA
```

Sources: [fissure/Dashboard/Frontend.py:39-42](), [YAML/User Configs/default.yaml:44-52]()

## 10. Custom UI Components

The Dashboard uses various custom UI components to enhance user interaction and data visualization.

### MPL Canvas

The Dashboard utilizes Matplotlib canvases for data visualization, embedded within the Qt interface. These canvases provide interactive plotting capabilities for signal data.

```python
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT
from fissure.Dashboard.UI_Components.MPL import MPL_IQCanvas, MPLCanvas, MPLTuningCanvas
```

Sources: [fissure/Dashboard/Frontend.py:21-22](), [fissure/Dashboard/Frontend.py:96-99]()

### Custom Dialogs

The Dashboard implements several custom dialog classes for various purposes:

1. `MyMessageBox`: A customizable message box with scrollable content
2. `CustomColor`: A dialog for configuring custom color schemes
3. `MiscChooser`: A multi-purpose combobox for selecting items
4. `NewSOI`: A dialog for creating new Signals of Interest

Sources: [fissure/Dashboard/UI_Components/Qt5.py:110-591]()

## Conclusion

The Dashboard is the central interface component of the FISSURE framework, providing access to all its capabilities through an intuitive graphical interface. Its modular architecture allows for easy extension and customization, while its communication infrastructure enables seamless integration with other system components.

For information about the HiprFisr server that the Dashboard communicates with, see the HiprFisr page. For details about Sensor Nodes that the Dashboard configures and manages, see the Sensor Nodes documentation.

---

