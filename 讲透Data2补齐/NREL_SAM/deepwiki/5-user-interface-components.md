<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 5 User Interface Components · fetched 2026-11-22 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/case.cpp](src/case.cpp)
- [src/case.h](src/case.h)
- [src/casewin.cpp](src/casewin.cpp)
- [src/casewin.h](src/casewin.h)
- [src/equations.cpp](src/equations.cpp)
- [src/equations.h](src/equations.h)
- [src/graph.cpp](src/graph.cpp)
- [src/graph.h](src/graph.h)
- [src/gridsupport.cpp](src/gridsupport.cpp)
- [src/gridsupport.h](src/gridsupport.h)
- [src/ide.h](src/ide.h)
- [src/inputpage.cpp](src/inputpage.cpp)
- [src/inputpage.h](src/inputpage.h)
- [src/lossadj.cpp](src/lossadj.cpp)
- [src/lossadj.h](src/lossadj.h)
- [src/main.cpp](src/main.cpp)
- [src/main.h](src/main.h)
- [src/materials.h](src/materials.h)
- [src/parametric.cpp](src/parametric.cpp)
- [src/parametric.h](src/parametric.h)
- [src/results.cpp](src/results.cpp)
- [src/results.h](src/results.h)
- [src/script.cpp](src/script.cpp)
- [src/shadingfactors.cpp](src/shadingfactors.cpp)
- [src/shadingfactors.h](src/shadingfactors.h)
- [src/simulation.cpp](src/simulation.cpp)
- [src/simulation.h](src/simulation.h)
- [src/uiobjects.cpp](src/uiobjects.cpp)
- [src/variablegrid.cpp](src/variablegrid.cpp)
- [src/variablegrid.h](src/variablegrid.h)
- [src/variables.cpp](src/variables.cpp)
- [src/variables.h](src/variables.h)
- [src/widgets.cpp](src/widgets.cpp)
- [src/widgets.h](src/widgets.h)

</details>



This document provides a technical overview of the user interface (UI) components in the System Advisor Model (SAM) software. It covers the core UI framework, user interface hierarchy, and how different components interact to create the user experience. For information about specific simulation systems, see [Simulation Systems](#4).

## UI Component Architecture Overview

SAM's user interface is built on wxWidgets, with a hierarchical structure of custom components that facilitate renewable energy system modeling and analysis. The UI provides interactive elements for input configuration, results visualization, and various analysis modes.

```mermaid
graph TD
    subgraph "Main Application Frame"
        MainWindow["MainWindow"] --> WelcomeScreen["WelcomeScreen"]
        MainWindow --> CaseTabPanel["CaseTabPanel"]
        CaseTabPanel --> CaseNotebook["CaseNotebook"]
        CaseTabPanel --> CaseTabList["CaseTabList"]
    end
    
    subgraph "Case Containers"
        CaseNotebook --> CaseWindow["CaseWindow"]
        CaseWindow --> LeftPanel["NavigationPanel"]
        CaseWindow --> PageFlipper["PageFlipper"]
    end
    
    subgraph "Content Pages"
        PageFlipper --> InputPages["InputPageScrollWin"]
        PageFlipper --> ResultsViewer["ResultsViewer"]
        PageFlipper --> ParametricViewer["ParametricViewer"]
        PageFlipper --> StochasticPanel["StochasticPanel"]
        PageFlipper --> P50P90Form["P50P90Form"]
        PageFlipper --> PVUncertainty["PVUncertaintyForm"]
        PageFlipper --> MacroPanel["MacroPanel"]
    end
    
    subgraph "Input Page System"
        InputPages --> ActiveInputPage["ActiveInputPage"]
        ActiveInputPage --> UIControls["UI Controls"]
    end
    
    style MainWindow fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CaseWindow fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ActiveInputPage fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ResultsViewer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/main.cpp:164-279]()), [src/casewin.cpp:166-345]()), [src/inputpage.cpp:85-472]())

## Main Window Framework

The `MainWindow` class serves as the top-level container for the application. It provides the application menu system, case management functionality, and contains the main UI components.

Key components of the main window include:

- **Welcome Screen**: Displayed when the application is first launched
- **Case Tab Panel**: Contains the case tabs and navigation controls
- **Case Notebook**: Holds the individual case windows

Navigation between cases is handled through the `CaseTabList` control, which is a custom `wxMetroTabList` implementation that displays available cases and allows the user to switch between them.

```mermaid
classDiagram
    class MainWindow {
        -wxSimplebook* m_topBook
        -WelcomeScreen* m_welcomeScreen
        -wxPanel* m_caseTabPanel
        -wxMetroTabList* m_caseTabList
        -wxSimplebook* m_caseNotebook
        -ProjectFile m_project
        +CreateProject() bool
        +CloseProject() bool
        +CreateNewCase() bool
        +CreateCaseWindow() CaseWindow*
        +GetCurrentCase() Case*
    }
    
    class wxFrame {
    }
    
    wxFrame <|-- MainWindow
```

The main window provides methods for:
- Creating, opening, and saving project files
- Adding, deleting, and renaming cases
- Managing case windows
- Handling menu commands and keyboard shortcuts

Sources: [src/main.cpp:164-279]()), [src/main.cpp:384-452]()), [src/main.cpp:445-487]())

## Case Window System

The `CaseWindow` class represents a single analysis case and serves as the primary container for both inputs and results. It's implemented as a `wxSplitterWindow` with two main sections:

1. **Left Panel**: Contains navigation controls, technology/financing labels, and buttons for simulation and analysis modes
2. **Right Panel (PageFlipper)**: Displays the current active page, which can be input forms, results, or analysis tools

```mermaid
classDiagram
    class CaseWindow {
        -wxPanel* m_left_panel
        -wxSimplebook* m_pageFlipper
        -wxScrolledWindow* m_inputPageScrollWin
        -ResultsViewer* m_baseCaseResults
        -ParametricViewer* m_parametrics
        -StochasticPanel* m_stochastic
        -P50P90Form* m_p50p90
        -PVUncertaintyForm* m_pvuncertainty
        -MacroPanel* m_macros
        -wxMetroDataViewTreeCtrl* m_navigationMenu
        -Case* m_case
        +RunBaseCase() bool
        +UpdateResults() void
        +SwitchToInputPage() bool
    }
    
    class wxSplitterWindow {
    }
    
    wxSplitterWindow <|-- CaseWindow
```

### Navigation System

The navigation system in the case window consists of:

1. **Technology and Financing Labels**: Displays the currently selected technology and financing model
2. **Navigation Tree**: A hierarchical list of input pages grouped by category
3. **Action Buttons**: Controls for simulation, results viewing, and accessing analysis tools

When a user selects an item in the navigation tree, the case window switches to the corresponding input page in the page flipper.

Sources: [src/casewin.cpp:166-345]()), [src/casewin.cpp:532-634]())

## Input Page System

Input pages are the primary interface for users to configure simulation parameters. The system consists of:

1. **InputPageScrollWin**: A scrollable container for input pages
2. **ActiveInputPage**: The core class that renders UI controls based on page definitions
3. **UI Controls**: Various input widgets mapped to variables in the case

```mermaid
graph TD
    subgraph "Input Page Framework"
        ActiveInputPage["ActiveInputPage"]
        UIForm["UI Form Definition"]
        VarTable["Variable Table"]
        
        ActiveInputPage --> UIForm
        ActiveInputPage --> VarTable
        
        UIForm --> CreateControls["CreateControls()"]
        CreateControls --> UIControls["UI Controls"]
        
        UIControls --> Variables["Case Variables"]
        UIControls --> EventHandlers["Event Handlers"]
        
        EventHandlers --> OnNativeEvent["OnNativeEvent()"]
        OnNativeEvent --> VarChangeCallback["Variable Change Callback"]
        VarChangeCallback --> UpdateDependencies["Update Dependencies"]
    end
    
    style ActiveInputPage fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UIControls fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The `ActiveInputPage` class loads UI form definitions and creates the appropriate controls, binding them to variables in the case. When a user interacts with a control, the corresponding variable is updated, and any dependent calculations are performed automatically.

Key UI control types include:

| Control Type | Class | Description |
|--------------|-------|-------------|
| Numeric | `wxNumericCtrl` | Input control for numeric values |
| Text | `wxExtTextCtrl` | Enhanced text input control |
| Choice | `wxChoice`, `wxRadioChoice` | Selection from predefined options |
| CheckBox | `wxCheckBox` | Boolean input control |
| Button | `wxMetroButton` | Command button with metro styling |
| Grid | `wxExtGridCtrl` | Table-based data entry |
| Scheduled Numeric | `AFSchedNumeric` | Numeric input with scheduling capabilities |
| Library | `LibraryCtrl` | Selection from library entries |
| Specialized | Various | Domain-specific controls (e.g., `ShadingButtonCtrl`) |

Sources: [src/inputpage.cpp:85-472]()), [src/widgets.cpp:57-172]()), [src/uiobjects.cpp:1-100]())

## Results Viewer System

The `ResultsViewer` class provides a comprehensive interface for viewing simulation results in various formats. It's implemented as a `wxMetroNotebook` with multiple pages for different visualization types.

```mermaid
classDiagram
    class ResultsViewer {
        -wxSnapLayout* m_summaryLayout
        -TabularBrowser* m_tables
        -LossDiagramCtrl* m_lossDiagram
        -GraphViewer* m_graphViewer
        -wxExtGridCtrl* m_cashFlowTable
        -wxDVTimeSeriesCtrl* m_timeSeries
        -wxDVProfileCtrl* m_profilePlots
        -wxDVStatisticsTableCtrl* m_statTable
        -wxDVDMapCtrl* m_dMap
        -wxDVPnCdfCtrl* m_pnCdf
        -wxTextCtrl* m_messages
        +Setup(Simulation*) void
        +GetDViewState() wxDVPlotCtrlSettings
        +SetDViewState() void
    }
    
    class wxMetroNotebook {
    }
    
    wxMetroNotebook <|-- ResultsViewer
```

The results viewer includes the following visualization pages:

| Page | Purpose |
|------|---------|
| Summary | Overview of key simulation results |
| Data Tables | Tabular display of simulation data |
| Losses | Loss diagram visualization |
| Graphs | Predefined graphs of simulation results |
| Cash Flow | Financial cash flow tables |
| Time Series | Time-based data visualization |
| Profiles | Profile data visualization |
| Statistics | Statistical analysis of results |
| Heat Map | Heat map visualization |
| PDF/CDF | Probability distribution functions |
| Notices | Simulation messages and notifications |

The results viewer retrieves data from the simulation outputs and formats it appropriately for each visualization type. It supports user customization of the visualizations and provides export capabilities for data and graphs.

Sources: [src/results.cpp:410-551]()), [src/results.cpp:553-837]())

## Parametric Analysis Interface

The `ParametricViewer` class provides a UI for parametric analysis, allowing users to vary input parameters systematically and analyze the results. It consists of:

1. **Parameter Grid**: Configurable grid for specifying parameter variations
2. **Simulation Controls**: Buttons and controls for setting up and running simulations
3. **Results Display**: Graphical and tabular display of parametric results

```mermaid
graph TD
    subgraph "Parametric Viewer Components"
        ParametricViewer["ParametricViewer"]
        ParamGrid["ParametricGrid"]
        GridData["ParametricGridData"]
        RunButton["Run Simulations Button"]
        GraphLayout["Graph Layout"]
        
        ParametricViewer --> ParamGrid
        ParametricViewer --> RunButton
        ParametricViewer --> GraphLayout
        
        ParamGrid --> GridData
        GridData --> SetupData["Parametric Setup Data"]
        GridData --> RunData["Simulation Run Data"]
        
        RunButton --> RunSimulations["RunSimulations()"]
        RunSimulations --> SimulationEngine["Simulation Engine"]
        SimulationEngine --> RunResults["Simulation Results"]
        
        RunResults --> GraphLayout
        GraphLayout --> GraphCtrl["GraphCtrl"]
    end
    
    style ParametricViewer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ParamGrid fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GraphLayout fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The parametric viewer allows users to:
- Select input variables to vary
- Select outputs to monitor
- Set up parameter variations (sequences, evenly spaced values, etc.)
- Run multiple simulations with different parameter sets
- Visualize and compare results

Sources: [src/parametric.cpp:451-594]()), [src/parametric.cpp:616-707]())

## Custom UI Controls

SAM implements several custom UI controls to handle specialized input requirements:

### AFSchedNumeric Control

The `AFSchedNumeric` control combines a numeric input with a scheduling capability, allowing users to switch between a single value and a schedule of values.

```mermaid
classDiagram
    class AFSchedNumeric {
        -wxNumericCtrl* mFixedValue
        -wxButton* mBtnEditSched
        -std::vector<double> mSchedValues
        -bool bUseSchedule
        -bool bScheduleOnly
        +UseSchedule() bool
        +SetValue() void
        +GetSchedule() std::vector<double>
        +SetSchedule() void
    }
    
    class wxWindow {
    }
    
    wxWindow <|-- AFSchedNumeric
```

### LibraryCtrl Control

The `LibraryCtrl` provides an interface for selecting items from predefined libraries, such as PV modules, inverters, or other components. It connects to the library system and allows filtering and searching for items.

Other notable custom controls include:
- `ShadingButtonCtrl` for configuring shading factors
- `MonthByHourFactorCtrl` for month-by-hour data entry
- `LossAdjustmentCtrl` for loss factor configuration
- `MaterialDbCtrl` for material selection and configuration

These custom controls enhance the user experience by providing specialized interfaces for domain-specific data entry and configuration tasks.

Sources: [src/widgets.cpp:57-257]()), [src/widgets.cpp:264-371]()), [src/shadingfactors.cpp:1-100]())

## UI Event Flow

User interactions trigger events that flow through the UI system to update the underlying data model and regenerate results when needed:

```mermaid
sequenceDiagram
    participant User
    participant UIControl
    participant ActiveInputPage
    participant Case
    participant Equations
    participant Simulation
    
    User->>UIControl: Modifies value
    UIControl->>ActiveInputPage: OnNativeEvent()
    ActiveInputPage->>Case: SetVariable()
    Case->>Case: VariableChanged()
    Case->>Equations: Changed(variable)
    Equations->>Case: Update dependent variables
    User->>CaseWindow: Click Simulate
    CaseWindow->>Simulation: RunBaseCase()
    Simulation->>CaseWindow: Return results
    CaseWindow->>ResultsViewer: UpdateResults()
    ResultsViewer->>User: Display updated results
```

The UI event flow demonstrates how user actions propagate through the system:
1. User modifies a control value
2. The control triggers an event handled by the input page
3. The input page updates the corresponding variable in the case
4. The case notifies the equation system to recalculate dependent variables
5. When the user runs a simulation, results are generated and displayed

This event flow ensures that the UI remains responsive while maintaining consistency between user inputs, internal calculations, and simulation results.

Sources: [src/casewin.cpp:532-634]()), [src/inputpage.cpp:239-414]()), [src/case.cpp:97-132]())

## Interactive UI Components

SAM's UI employs a variety of interactive components to enhance usability:

### TabularBrowser

The `TabularBrowser` component provides tabular display of data with features for searching, filtering, and exporting data. It's used in the Results Viewer to display simulation data in a table format.

### GraphViewer and Plotting Components

The GraphViewer combines multiple plotting capabilities to visualize simulation results:
- Line plots for time-series data
- Bar charts for comparative data
- Heat maps for spatial or multi-dimensional data
- Distribution plots for statistical analysis

### MetroStyle UI Elements

SAM uses a custom "Metro" style UI framework with components like:
- `wxMetroButton`: Enhanced buttons with consistent styling
- `wxMetroTabList`: Tab controls with modern appearance
- `wxMetroNotebook`: Notebook control with Metro styling

These Metro-style components provide a consistent and modern user experience throughout the application.

Sources: [src/results.cpp:410-551]()), [src/graph.cpp:1-100]()), [src/casewin.cpp:166-234]())

## Linking UI to Underlying Data

All UI components connect to the underlying data model through the case and variable system:

```mermaid
graph TD
    subgraph "UI-Data Connection"
        UIControls["UI Controls"]
        Variables["Case Variables"]
        VarTable["VarTable"]
        VarInfo["VarInfoLookup"]
        Simulation["Simulation"]
        
        UIControls -->|"Get/Set"| Variables
        Variables -->|"Stored in"| VarTable
        Variables -->|"Defined by"| VarInfo
        VarTable -->|"Input to"| Simulation
        Simulation -->|"Outputs to"| VarTable
    end
    
    style UIControls fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Variables fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Simulation fill:#f9f9f9,stroke:#333,stroke-width:2px
```

This architecture ensures that UI components remain synchronized with the underlying data model, providing a consistent and responsive user experience.

Sources: [src/variables.cpp:1-100]()), [src/case.cpp:307-457]()), [src/simulation.cpp:83-213]())

---

