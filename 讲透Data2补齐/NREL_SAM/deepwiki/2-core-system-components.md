<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 2 Core System Components · fetched 2026-11-22 -->

# Core System Components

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
- [src/ide.h](src/ide.h)
- [src/main.cpp](src/main.cpp)
- [src/main.h](src/main.h)
- [src/results.cpp](src/results.cpp)
- [src/results.h](src/results.h)
- [src/script.cpp](src/script.cpp)
- [src/simulation.cpp](src/simulation.cpp)
- [src/simulation.h](src/simulation.h)
- [src/variables.cpp](src/variables.cpp)
- [src/variables.h](src/variables.h)

</details>



This page documents the foundational software components that make up the SAM (System Advisor Model) architecture. The core system components are the central building blocks that enable renewable energy modeling, simulation, data manipulation, and results visualization.

This documentation focuses on the architectural elements that form SAM's backbone: the Case system, Variable system, Simulation system, and Results system. For information about specific technologies or financial models, see [Configuration and Financial Models](#3).

## Case System

The Case class serves as the central data model in SAM's architecture, representing a complete modeling scenario with all its inputs, configuration settings, and results.

```mermaid
classDiagram
    Case --> ConfigInfo: "references"
    Case --> "1..*" VarTable: "contains"
    Case --> Simulation: "contains"
    Case --> ParametricData: "contains"
    Case --> StochasticData: "contains"
    CaseWindow --> Case: "displays"
    
    class Case {
        +VarTable[] m_vals
        +Simulation m_baseCase
        +ConfigInfo* m_config
        +SetConfiguration()
        +EvaluateEquations()
        +Values(size_t)
        +Variables(size_t)
        +Equations(size_t)
    }
    
    class ConfigInfo {
        +string TechnologyFullName
        +array Technology
        +string Financing
        +array Simulations
        +InputPageGroups
        +Variables
        +Equations
        +Settings
    }
    
    class Simulation {
        +Execute()
        +Prepare()
        +GetOutput()
    }
```

A Case maintains:

1. **Configuration Information (`m_config`)**: Defines the technology and financing models
2. **Variable Tables (`m_vals`)**: One or more `VarTable` objects storing all input and internal variables
3. **Base Case Simulation (`m_baseCase`)**: A `Simulation` object to run calculations
4. **Analysis Data**: Information for parametric, stochastic, and other specialized analyses
5. **Equations**: References to equations for calculating dependent variables

For hybrid configurations (multiple technologies), the Case maintains multiple VarTables, one for each technology component.

Key methods:
- `SetConfiguration()`: Configures technology and financing models
- `EvaluateEquations()`: Updates all calculated variables based on equations
- `Values()`: Access to variable tables
- `Variables()`: Access to variable metadata
- `BaseCase()`: Access to the simulation object

Sources: [src/case.h:302-385](), [src/case.cpp:307-313]()

## Variable System

SAM implements a type-safe variable system for storing and manipulating model data. This system centers around three core classes:

```mermaid
classDiagram
    VarTable --> "many" VarValue: "contains"
    VarInfoLookup --> "many" VarInfo: "contains"
    
    class VarTable {
        +map variables
        +VarValue* Get(string)
        +VarValue* Set(string, VarValue)
        +VarValue* Create(string, int)
        +Delete(string)
        +ListAll()
    }
    
    class VarValue {
        +int Type()
        +double Value()
        +double* Array(size_t*)
        +matrix_t<double> Matrix()
        +wxString String()
        +VarTable Table()
        +wxString AsString()
        +AsSSCVar()
    }
    
    class VarInfo {
        +string Label
        +string Units
        +int Type
        +int Flags
        +array IndexLabels
    }
    
    class VarInfoLookup {
        +map info
        +VarInfo* Lookup(string)
        +string Label(string)
        +string Units(string)
    }
```

### VarTable

`VarTable` is a hash map that stores variable names and their corresponding `VarValue` objects. It provides methods to:

- Get, set, and create variables
- Delete variables
- List all variables
- Read/write to streams for file I/O
- Convert to/from SSC data structures

### VarValue

`VarValue` provides a flexible typed variable storage system supporting:

- Numbers (double precision)
- Arrays (vector of doubles)
- Matrices (2D arrays)
- Strings
- Tables (nested VarTables)
- Binary data

It includes methods for type conversion, data access, and serialization.

### VarInfo and VarInfoLookup

These classes provide metadata about variables:
- `VarInfo`: Holds labels, units, types, and flags for a variable
- `VarInfoLookup`: A map that allows looking up variable information by name

Variable flags include:
- `VF_HIDE_LABELS`: Hide variable labels in UI
- `VF_PARAMETRIC`: Variable can be parametrically varied
- `VF_INDICATOR`: Output indicator variable
- `VF_CALCULATED`: Calculated by equations
- `VF_LIBRARY`: Value comes from a library

Sources: [src/variables.h:94-230](), [src/variables.cpp:323-380](), [src/variables.cpp:140-217]()

## Simulation System

The Simulation class handles the execution of model calculations, bridging SAM's data structures and the SSC (System Simulation Core) computation modules.

```mermaid
flowchart TD
    Case[Case] --> |"provides inputs"| Simulation["Simulation"]
    Simulation --> |"prepares"| SSCData["SSC Data"]
    Simulation --> |"calls"| SSCModules["SSC Modules"]
    SSCModules --> |"writes"| OutputData["Output Data"]
    OutputData --> |"stored in"| Simulation
    Simulation --> |"updates"| Case
    
    subgraph "Simulation Process"
        Prepare["Prepare()"] --> |"copies variables"| Inputs["m_inputs[]"]
        Prepare --> |"evaluates equations"| CalculateAll["CalculateAll()"]
        Inputs --> Invoke["Invoke()"]
        Invoke --> |"creates"| SSCData
        Invoke --> |"executes"| SSCCompute["SSC Compute()"]
        SSCCompute --> |"extracts results"| ExtractOutputs["Extract Outputs"]
    end
```

### Simulation Process

1. **Preparation Phase**: 
   - `Prepare()` copies all input variables from the Case to the Simulation
   - Equations are calculated to ensure dependent variables are up-to-date
   - Builds a list of SSC modules to execute based on technology configuration

2. **Execution Phase**:
   - `Invoke()` converts SAM variable structures to SSC data structures
   - Calls the SSC compute modules in sequence
   - Processes messages and handles errors
   - Extracts outputs from SSC and stores them in the output variable table

3. **Data Structures**:
   - `m_inputs[]`: Array of VarTables containing all input variables
   - `m_outputs`: VarTable storing all outputs from the simulation
   - `m_errors`, `m_warnings`, `m_notices`: Arrays storing messages from the simulation

The Simulation class provides a bridge between SAM's variable system and the SSC library's computation modules, handling conversion between data types and routing log messages to the appropriate handlers.

Sources: [src/simulation.h:57-151](), [src/simulation.cpp:83-217](), [src/simulation.cpp:467-560]()

## Results System

The ResultsViewer class processes and displays simulation results through various visualization methods.

```mermaid
classDiagram
    ResultsViewer --> Simulation: "gets data from"
    ResultsViewer --> TabularBrowser: "contains"
    ResultsViewer --> GraphViewer: "contains"
    ResultsViewer --> LossDiagramCtrl: "contains"
    ResultsViewer --> "many" wxDVTimeSeriesDataSet: "manages"
    
    class ResultsViewer {
        +Simulation* m_sim
        +wxSnapLayout* m_summaryLayout
        +TabularBrowser* m_tables
        +GraphViewer* m_graphViewer
        +wxPanel* m_cf_panel
        +wxDVTimeSeriesCtrl* m_timeSeries
        +wxDVDMapCtrl* m_dMap
        +wxDVProfileCtrl* m_profilePlots
        +wxDVStatisticsTableCtrl* m_statTable
        +Setup(Simulation*)
        +GetDViewState()
    }
    
    class TabularBrowser {
        +SelectVariables()
        +GetSelectedVariables()
    }
    
    class GraphViewer {
        +AddGraph()
        +RemoveGraph()
        +SetCurrentGraph()
    }
```

### ResultsViewer Components

The ResultsViewer is implemented as a tabbed interface with specialized viewers:

1. **Summary Tab**: Displays key metrics and summary information
2. **Data Tables Tab**: Shows tabular data through the TabularBrowser
3. **Losses Tab**: Displays energy flow visualization diagrams
4. **Graphs Tab**: Shows customizable graphs via the GraphViewer
5. **Cash Flow Tab**: Displays financial cash flow tables
6. **Time Series Tab**: Shows time series data
7. **Profiles Tab**: Displays daily/monthly profiles
8. **Statistics Tab**: Shows statistical analysis of results
9. **Heat Map Tab**: Displays data as heat maps
10. **PDF/CDF Tab**: Shows probability distributions

The ResultsViewer uses the `PopulateSelectionList` function to organize simulation outputs by type (single values, monthly, hourly, etc.) and group (energy output, financial metrics, etc.).

Sources: [src/results.h:163-227](), [src/results.cpp:410-560](), [src/results.cpp:110-128]()

## Core Data Flow

The following diagram illustrates how data flows through SAM's core components:

```mermaid
flowchart TD
    UI["User Interface"] --> CW["CaseWindow"]
    CW --> InputForm["Input Form"]
    InputForm --> |"sets values"| Case["Case"]
    
    Case --> |"triggers"| CaseEval["CaseEvaluator"]
    CaseEval --> |"updates calculated variables"| Case
    
    Case --> |"provides inputs"| Sim["Simulation"]
    Sim --> |"prepares data for"| SSC["SSC Modules"]
    SSC --> |"returns results to"| Sim
    Sim --> |"stores results in"| Case
    
    Case --> |"provides outputs to"| RV["ResultsViewer"]
    RV --> |"displays"| Graphs["Graphs"]
    RV --> |"displays"| Tables["Tables"]
    RV --> |"displays"| TimeSeries["Time Series"]
```

### Key Interactions

1. **User Input Processing**:
   - UI components in `CaseWindow` update values in the Case's `VarTable`
   - `CaseEvaluator` uses equation system to update dependent variables
   - `CaseEvent` notifications propagate changes through the system

2. **Simulation Process**:
   - `Case` provides inputs to `Simulation`
   - `Simulation.Prepare()` formats data for SSC modules
   - `Simulation.Invoke()` executes calculations via SSC
   - Results are stored back in the Case

3. **Results Visualization**:
   - `ResultsViewer` accesses output data from the Simulation
   - Specialized display components format data appropriately
   - User can interact with results and export them

4. **Configuration-Based UI**:
   - `ConfigInfo` determines available input pages and variables
   - Input page structure is defined by the configuration
   - Result displays are customized based on technology and financing models

Sources: [src/casewin.cpp:164-230](), [src/case.cpp:184-213](), [src/simulation.cpp:560-615](), [src/results.cpp:353-407]()

## System Event Handling

SAM uses an event system to coordinate updates between components:

```mermaid
flowchart TD
    CW["CaseWindow"] --> |"implements"| Listener["CaseEventListener"]
    Case["Case"] --> |"sends"| Events["CaseEvent"]
    Events --> VarsChanged["VARS_CHANGED"]
    Events --> ConfigChanged["CONFIG_CHANGED"]
    Events --> UserInput["VALUE_USER_INPUT"]
    
    VarsChanged --> |"triggers UI update"| Listener
    ConfigChanged --> |"triggers reconfiguration"| Listener
    UserInput --> |"triggers specific update"| Listener
```

### Event Types

1. **VARS_CHANGED**: Notifies that variables have been updated (typically through equations)
2. **CONFIG_CHANGED**: Indicates that the configuration has changed
3. **VALUE_USER_INPUT**: Indicates a user input change that may require UI updates
4. **SAVE_NOTIFICATION**: Sent before saving the case

The Case implements an Observer pattern with the `CaseEventListener` interface. Components like `CaseWindow` register as listeners to receive case events, which trigger specific updates in the UI and other components.

Sources: [src/case.h:77-105](), [src/case.cpp:56-132]()

## Integration with External Systems

SAM's core components integrate with several external systems:

```mermaid
flowchart TD
    Case["Case"] --> SSC["SSC Library"]
    Case --> URDB["Utility Rate Database"]
    Case --> WeatherData["Weather Data"]
    Case --> Libraries["Component Libraries"]
    
    SSC --> ComputeModules["Compute Modules"]
    WeatherData --> NSRDB["NSRDB API"]
    Libraries --> LibraryFiles["Library Files"]
    
    CodeGen["Code Generator"] --> Case
    CodeGen --> GeneratedAPIs["Generated APIs"]
    GeneratedAPIs --> Python["Python API"]
    GeneratedAPIs --> MATLAB["MATLAB API"]
    GeneratedAPIs --> CSharp["C# API"]
```

### Key External Integrations

1. **SSC Library**: 
   - Core calculation engine used by SAM
   - Provides specialized compute modules for different technologies
   - Accessed through the `Simulation` class

2. **Data Sources**:
   - Utility Rate Database (URDB) for electricity rate structures
   - Weather data sources including NSRDB
   - Component libraries (e.g., PV modules and inverter databases)

3. **Code Generation**:
   - Creates APIs for external access to SAM functionality
   - Generates Python, MATLAB, C#, and other language bindings
   - Uses the Case structure as the template for API functionality

Sources: [src/simulation.cpp:467-531](), [src/case.cpp:630-701]()

## Key Classes Reference Table

| Class | Purpose | Key Methods | File Location |
|-------|---------|-------------|--------------|
| `Case` | Central data model | `SetConfiguration()`, `EvaluateEquations()`, `Values()` | src/case.cpp |
| `Simulation` | Runs calculations | `Prepare()`, `Invoke()`, `GetOutput()` | src/simulation.cpp |
| `VarTable` | Stores variables | `Get()`, `Set()`, `Create()` | src/variables.cpp |
| `VarValue` | Type-safe variable | `Type()`, `Value()`, `AsString()` | src/variables.cpp |
| `ConfigInfo` | Configuration data | N/A | src/main.h |
| `ResultsViewer` | Displays results | `Setup()`, `GetGraphs()` | src/results.cpp |
| `CaseWindow` | UI container | `SwitchToInputPage()`, `RunBaseCase()` | src/casewin.cpp |
| `CaseEvaluator` | Equation processor | `CalculateAll()`, `Changed()` | src/case.cpp |

Sources: [src/case.h:55-389](), [src/simulation.h:57-402](), [src/variables.h:100-229](), [src/results.h:163-325]()

---

