# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [samples/CSP/sco2_analysis_python_V2/core/ssc.dll](samples/CSP/sco2_analysis_python_V2/core/ssc.dll)
- [samples/CSP/sco2_analysis_python_V2/core/ssc_dll_tag.txt](samples/CSP/sco2_analysis_python_V2/core/ssc_dll_tag.txt)
- [samples/CSP/sco2_analysis_python_V2/example/User_Guide.pdf](samples/CSP/sco2_analysis_python_V2/example/User_Guide.pdf)
- [samples/CSP/sco2_analysis_python_V2/sco2_sam_python_environment.yml](samples/CSP/sco2_analysis_python_V2/sco2_sam_python_environment.yml)
- [samples/SAM Sample Files/parametric-quick-setup-examples.sam](samples/SAM Sample Files/parametric-quick-setup-examples.sam)
- [samples/SAM Sample Files/sample-pv-microinverters.sam](samples/SAM Sample Files/sample-pv-microinverters.sam)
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



The System Advisor Model (SAM) is a comprehensive simulation environment designed for modeling and analyzing renewable energy systems. This document provides a high-level introduction to the SAM codebase, explaining its core architecture, key components, and how they interact to deliver SAM's modeling capabilities.

SAM integrates technology performance models with financial models to help users evaluate renewable energy projects across various technologies including photovoltaics, concentrated solar power, wind power, biomass, geothermal, and more. The software calculates performance, cost, and financial metrics through detailed simulation of physical processes and economic conditions.

## System Architecture

The SAM codebase is organized around a central case-based architecture, where each case represents a specific technology and financing combination. The system follows a layered approach with distinct components handling UI, simulation, data management, and results visualization.

```mermaid
graph TD
    subgraph "User Interface"
        MW["MainWindow"]
        CW["CaseWindow"]
        IPG["Input Pages"]
        RV["ResultsViewer"]
    end
    
    subgraph "Core Model"
        Case["Case"] 
        Sim["Simulation"]
        VT["VarTable"]
        EQ["Equations"]
    end
    
    subgraph "External Systems"
        SSC["SSC Compute Modules"]
        LK["LK Scripting Engine"]
        WX["wxWidgets Framework"]
    end
    
    MW --> CW
    CW --> IPG
    CW --> RV
    CW --> Case
    
    Case --> VT
    Case --> EQ
    Case --> Sim
    
    Sim --> SSC
    RV --> Sim
    
    LK -.- Case
    LK -.- RV
    WX -.- MW
    WX -.- CW
```

Sources: [src/main.cpp:164-279](), [src/casewin.cpp:166-345](), [src/case.cpp:307-366](), [src/simulation.cpp:83-89](), [src/results.cpp:410-551]()

## Data Flow and Process Model

The following diagram illustrates how data flows through the SAM system during a typical simulation process:

```mermaid
flowchart LR
    User["User"] --> UI["User Interface\n(CaseWindow)"]
    UI --> Inputs["Input Variables\n(VarTable)"]
    Inputs --> Equations["Equation System\n(EqnEvaluator)"]
    Inputs --> Sim["Simulation"]
    Equations --> Inputs
    
    Sim --> SSC["SSC Modules"]
    SSC --> Results["Simulation Results\n(VarTable)"]
    Results --> RV["ResultsViewer"]
    
    RV --> Graphs["Graph Visualizations"]
    RV --> Tables["Data Tables"]
    RV --> Loss["Loss Diagrams"]
    RV --> CF["Cash Flow"]
    RV --> TS["Time Series"]
```

Sources: [src/case.cpp:135-198](), [src/simulation.cpp:569-613](), [src/results.cpp:552-837]()

## Key Concepts and Components

### Project and Case Management

SAM organizes work around projects and cases:

- **Project**: A collection of cases stored in a .sam file
- **Case**: A specific technology and financing combination with its inputs, equations, and results

The `MainWindow` class handles project operations like creating, opening, and saving projects, while managing the collection of cases within a project.

```mermaid
classDiagram
    class MainWindow {
        -ProjectFile m_project
        -wxString m_projectFileName
        +CreateProject()
        +LoadProject()
        +SaveProject()
        +CreateNewCase()
        +GetCaseWindow()
    }
    
    class ProjectFile {
        +AddCase()
        +GetCase()
        +GetCaseNames()
    }
    
    class Case {
        -ConfigInfo* m_config
        -vector~VarTable~ m_vals
        -Simulation m_baseCase
        +SetConfiguration()
        +Values()
        +BaseCase()
    }
    
    class CaseWindow {
        -Case* m_case
        -ResultsViewer* m_baseCaseResults
        +RunBaseCase()
        +UpdateResults()
    }
    
    MainWindow --> ProjectFile : manages
    MainWindow --> CaseWindow : creates
    ProjectFile --> Case : contains
    CaseWindow --> Case : references
    CaseWindow --> ResultsViewer : contains
```

Sources: [src/main.cpp:395-432](), [src/main.h:84-146](), [src/case.h:168-221](), [src/casewin.h:97-170]()

### Variable System

The variable system is central to SAM's operation, providing storage and management for all inputs and outputs:

- **VarTable**: Collection of named variables
- **VarValue**: Individual variable that can hold different types of data (number, string, array, matrix, table)
- **VarInfo**: Metadata about variables (label, units, constraints, etc.)

```mermaid
classDiagram
    class VarTable {
        +Set()
        +Get()
        +ListAll()
        +Clear()
    }
    
    class VarValue {
        -int m_type
        -matrix_t~double~ m_val
        -wxString m_str
        -VarTable m_tab
        +Type()
        +Set()
        +Value()
        +String()
        +Array()
        +Matrix()
    }
    
    class Case {
        -vector~VarTable~ m_vals
        +Values(size_t ndxHybrid)
        +Variables(size_t ndxHybrid)
        +Equations(size_t ndxHybrid)
    }
    
    Case --> VarTable : contains
    VarTable --> VarValue : contains
```

Sources: [src/variables.h:100-138](), [src/variables.h:140-228](), [src/variables.cpp:324-367]()

### Simulation Process

The simulation process involves these key steps:

1. Preparing inputs from the Case's variables
2. Running SSC compute modules
3. Capturing outputs and storing them in the Simulation object

```mermaid
sequenceDiagram
    participant CW as CaseWindow
    participant Case
    participant Sim as Simulation
    participant Eq as Equations
    participant SSC
    
    CW->>Case: RunBaseCase()
    Case->>Sim: Prepare()
    Sim->>Eq: CalculateAll()
    Sim->>SSC: InvokeWithHandler()
    SSC-->>Sim: Return outputs
    Sim-->>Case: Store results
    Case-->>CW: UpdateResults()
    CW->>CW: Switch to results view
```

Sources: [src/casewin.cpp:383-454](), [src/simulation.cpp:569-613](), [src/simulation.cpp:679-883]()

### Results Visualization

The `ResultsViewer` provides multiple ways to visualize simulation results:

- Summary tables with key metrics
- Detailed data tables
- Graphs and plots
- Time series visualizations
- Cash flow tables
- Loss diagrams

```mermaid
graph TD
    RV["ResultsViewer"] --> Summary["Summary Metrics"]
    RV --> DataTables["Data Tables"]
    RV --> Loss["Loss Diagrams"]
    RV --> Graphs["Graphs"]
    RV --> CF["Cash Flow Tables"]
    RV --> TS["Time Series"]
    RV --> Profiles["Profiles"]
    RV --> Stats["Statistics"]
    RV --> HeatMap["Heat Maps"]
    RV --> PDFCDF["PDF/CDF Analysis"]
    
    Sim["Simulation"] --> |"Setup()"| RV
```

Sources: [src/results.cpp:410-551](), [src/results.h:162-227]()

## Core Data Types

SAM uses several specialized data structures to manage information:

| Data Type | Description | Purpose |
|-----------|-------------|---------|
| `Case` | Central model for a renewable energy system | Stores configuration, variables, and simulation results |
| `VarTable` | Named collection of variables | Manages inputs and outputs for simulations |
| `VarValue` | Multi-type variable storage | Stores different types of values (numbers, arrays, strings, etc.) |
| `Simulation` | Runs models and stores results | Handles the simulation process and captures outputs |
| `ConfigInfo` | Configuration details | Defines technology and financing combination |
| `Graph` | Plot configuration | Stores settings for visualizing data |

Sources: [src/case.h:168-221](), [src/variables.h:100-228](), [src/simulation.h:77-146](), [src/main.h:272-297](), [src/graph.h:36-95]()

## Configuration and Input System

SAM uses a flexible configuration system to support different technologies and financing models:

```mermaid
graph TD
    subgraph "Configuration System"
        Config["ConfigInfo"] --> Tech["Technology Model"]
        Config --> Fin["Financing Model"]
        Config --> Pages["Input Pages"]
        Config --> Vars["Variables"]
        Config --> Eqns["Equations"]
        Config --> Sims["Simulation Models"]
    end
    
    subgraph "Case Setup"
        Case --> |"SetConfiguration()"| Config
        Config --> |"defines"| InputPages["Input Page Groups"]
        InputPages --> |"organized as"| UI["UI Forms"]
        UI --> |"connected to"| VarTable["Variable Tables"]
    end
```

Sources: [src/main.h:272-350](), [src/case.cpp:446-564]()

## Scripting and Extension Capabilities

SAM integrates the LK scripting engine to enable automation and customization:

- Equation calculations in input pages
- Callback functions for UI behaviors
- Custom scripts for advanced analysis
- Report generation

The scripting system connects to all major components through callback contexts that provide access to case data and functions.

```mermaid
graph TD
    LK["LK Scripting Engine"] --> |"CaseCallbackContext"| Case["Case Data"]
    LK --> |"UICallbackContext"| UI["User Interface"]
    LK --> |"ResultsCallbackContext"| Results["Results Visualization"]
    
    LK --> EqnSystem["Equation System"]
    LK --> Reports["Report Generation"]
    LK --> Macros["User Macros"]
```

Sources: [src/case.cpp:55-132](), [src/script.cpp:51-112](), [src/results.cpp:363-381]()

## Advanced Analysis Features

Beyond basic simulation, SAM provides several advanced analysis capabilities:

- **Parametric Analysis**: Runs multiple simulations with varying inputs
- **Stochastic Analysis**: Performs statistical analysis with uncertain inputs
- **P50/P90 Analysis**: Evaluates probabilistic outcomes for energy production
- **Uncertainty Analysis**: Specialized analysis for PV systems

These features build on the core simulation engine but add specialized UI and analysis algorithms.

Sources: [src/casewin.cpp:279-291](), [src/main.cpp:228-246](), [src/parametric.h](), [src/stochastic.h](), [src/p50p90.h](), [src/pvuncertainty.h]()

## Integration with External Systems

SAM connects with several external data sources and services:

- **SSC Library**: Core computation modules for simulations
- **NSRDB**: National Solar Radiation Database for weather data
- **URDB**: Utility Rate Database for electricity rates
- **Code Generation**: Creates code for external interfaces (Python, MATLAB, etc.)

These integrations allow SAM to access up-to-date data and connect with other software tools.

Sources: [src/simulation.cpp:679-883](), [README.md:10-30]()

## Summary

The SAM (System Advisor Model) codebase implements a sophisticated renewable energy modeling system with a flexible architecture that supports multiple technologies and financing models. Built around a case-based structure, it combines technology performance simulation with financial analysis through a modular design that separates UI, data management, simulation, and results visualization components.

The system is designed for extensibility, with a scripting engine for customization and specialized modules for advanced analyses like parametric studies and uncertainty analysis. The connection to external data sources and simulation modules enables SAM to provide comprehensive, accurate modeling capabilities for renewable energy systems.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lgtm.yml](.lgtm.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/CMakeLists.txt](api/CMakeLists.txt)
- [api/api_autogen/CMakeLists.txt](api/api_autogen/CMakeLists.txt)
- [api/include/SAM_Grid.h](api/include/SAM_Grid.h)
- [api/include/SAM_MsptSfAndRecIsolated.h](api/include/SAM_MsptSfAndRecIsolated.h)
- [api/modules/SAM_MsptSfAndRecIsolated.cpp](api/modules/SAM_MsptSfAndRecIsolated.cpp)
- [api/test/CMakeLists.txt](api/test/CMakeLists.txt)
- [api/test/GenericSystem-External.h](api/test/GenericSystem-External.h)
- [api/test/SystemLoader.h](api/test/SystemLoader.h)
- [api/test/test.cpp](api/test/test.cpp)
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
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/main.cpp](test/main.cpp)
- [test/variables_test.cpp](test/variables_test.cpp)

</details>



This document describes the high-level architecture of the System Advisor Model (SAM), including the main software components and their interactions. It provides a technical overview of how SAM is structured to support renewable energy modeling and simulation.

## Purpose and Scope

The purpose of this architecture overview is to explain the core components of SAM, their relationships, and how data flows through the system during the modeling and simulation process. This document focuses on the overall system design rather than implementation details of specific algorithms or models. For information about specific analysis capabilities, see [Core System Components](#2).

## Core Architecture Components

SAM is designed around a case-centric architecture where a "Case" represents a complete renewable energy system model with its specific technology, financing options, inputs, and simulation results.

```mermaid
graph TD
    subgraph "Application Structure"
        MainWindow["MainWindow"] --> ProjectFile["ProjectFile"]
        ProjectFile --> Case["Case"]
        MainWindow --> CaseWindow["CaseWindow"]
        
        CaseWindow --> Case
        CaseWindow --> InputPages["Input Pages"]
        CaseWindow --> ResultsViewer["Results Viewer"]
        
        Case --> ConfigInfo["Configuration Info"]
        Case --> VarTable["Variable Tables"]
        Case --> Simulation["Simulation Engine"]
        Case --> ParametricData["Parametric Data"]
        Case --> Equations["Equations System"]
        
        style Case fill:#f5f5f5,stroke:#333,stroke-width:2px
        style Simulation fill:#f5f5f5,stroke:#333,stroke-width:2px
        style ResultsViewer fill:#f5f5f5,stroke:#333,stroke-width:2px
    end
```

Sources: [src/main.cpp:165-280](). [src/casewin.cpp:166-175](). [src/case.cpp:307-345]().

### MainWindow

The `MainWindow` class is the top-level container of the application UI. It manages the project file and provides navigation between cases. It handles operations like creating, opening, saving, and closing projects, as well as managing cases within projects.

Key responsibilities:
- Project management (create, open, save, close)
- Case management (create, delete, switch between cases)
- Navigation between welcome screen and case windows

Sources: [src/main.cpp:165-280](). [src/main.h:84-145]().

### ProjectFile

The `ProjectFile` class manages the persistence of SAM projects, including all cases and their data. It handles file I/O operations and version management for project files.

Sources: [src/main.cpp:326-394](). [src/project.cpp]().

### Case

The `Case` class is the central component of SAM's architecture. It encapsulates all information related to a specific simulation scenario, including:

- Technology and financing configuration
- Input variables through one or more `VarTable` instances
- Equation system for calculated variables
- Simulation data and results
- Parametric and stochastic analysis data

A case maintains its own variable values, handles variable changes, and manages the recalculation of dependent variables through equations.

Sources: [src/case.cpp:307-345](). [src/case.h:127-254]().

### CaseWindow

The `CaseWindow` class provides the user interface for interacting with a specific case. It contains:

- Navigation menu for input pages
- Input pages for modifying variables
- Simulation controls
- Results viewer
- Specialized analysis tools (Parametric, Stochastic, P50/P90, etc.)

Sources: [src/casewin.cpp:166-356](). [src/casewin.h:166-297]().

### Variable System

The variable system manages data storage and transformation in SAM. It includes:

```mermaid
classDiagram
    class VarValue {
        +int Type()
        +Set(value)
        +Value()
        +Array()
        +Matrix()
        +String()
        +Table()
        +AsSSCVar()
    }
    
    class VarTable {
        +Create(name, type)
        +Set(name, value)
        +Get(name)
        +Delete(name)
        +AsSSCData()
    }
    
    class VarInfo {
        +Label
        +Units
        +Type
        +Flags
        +Default
    }
    
    class VarInfoLookup {
        +Add(info)
        +Lookup(name)
        +Label(name)
        +Units(name)
    }
    
    VarTable -- VarValue : contains
    VarInfoLookup -- VarInfo : contains
```

- `VarValue`: Encapsulates a value of various types (number, array, matrix, string, table)
- `VarTable`: Stores a collection of named variables
- `VarInfo`: Contains metadata about variables (labels, units, types, etc.)
- `VarInfoLookup`: Provides a lookup table for variable metadata

Sources: [src/variables.cpp:324-367](). [src/variables.h:100-229]().

### Simulation Engine

The `Simulation` class manages the execution of simulations. It:

- Prepares input data from the case's variables
- Interfaces with the SSC (SAM Simulation Core) library to run compute modules
- Collects and organizes simulation results
- Manages simulation errors, warnings, and notices

Sources: [src/simulation.cpp:83-223](). [src/simulation.h:55-185]().

## Data Flow in the Simulation Process

```mermaid
flowchart LR
    subgraph "User Input"
        UI["User Interface"] --> CaseWin["CaseWindow"]
        CaseWin --> InputPage["Input Pages"]
        InputPage --> UIObjects["UI Control Objects"]
    end
    
    subgraph "Data Processing"
        UIObjects -->|"Data Exchange"| VarTable["Variable Tables"]
        VarTable -->|"Recalculate"| Equations["Equation System"]
        Equations -->|"Update Dependent Variables"| VarTable
        VarTable --> Simulation["Simulation"]
    end
    
    subgraph "Execution"
        Simulation -->|"Prepare"| SSC_Data["SSC Data"]
        SSC_Data -->|"Execute"| SSC_Modules["SSC Modules"]
        SSC_Modules -->|"Results"| SSC_Output["SSC Output Data"]
        SSC_Output -->|"Process"| OutputData["Output Variable Table"]
    end
    
    subgraph "Results Visualization"
        OutputData --> Results["Results Viewer"]
        Results -->|"Display"| Metrics["Summary Metrics"]
        Results -->|"Display"| Graphs["Graphs"]
        Results -->|"Display"| CashFlow["Cash Flow Tables"]
        Results -->|"Display"| TimeSeries["Time Series Plots"]
    end
```

Sources: [src/casewin.cpp:450-490](). [src/simulation.cpp:471-520](). [src/results.cpp:410-550]().

### Input Processing

1. When a user modifies a value in the UI, the change is propagated to the appropriate `VarTable` in the `Case`.
2. The case detects the change and triggers the equation system to recalculate any dependent variables.
3. Input pages may also have callback scripts that execute when certain variables change.

Sources: [src/casewin.cpp:682-705](). [src/case.cpp:185-250]().

### Simulation Execution

1. When a simulation is run:
   - The `CaseWindow` creates or retrieves a `Simulation` object from the case
   - Input values (including calculated values) are prepared for the simulation
   - Simulation modules are executed through the SSC API
   - Results are collected and stored in a results `VarTable`

2. The simulation process involves:
   - Converting SAM variables to SSC data
   - Setting up the appropriate SSC compute modules based on the case configuration
   - Running the modules in the proper sequence
   - Converting SSC outputs back to SAM variables

Sources: [src/casewin.cpp:383-454](). [src/simulation.cpp:471-616]().

### Results Handling

After a simulation completes:
1. The `ResultsViewer` is updated with the new results
2. Results can be displayed in various formats:
   - Summary metrics
   - Graphs and charts
   - Cash flow tables
   - Time series data
   - Heat maps and other visualizations

Sources: [src/results.cpp:410-550](). [src/results.h:162-191]().

## Configuration System

SAM uses a flexible configuration system to support different renewable energy technologies and financing models.

```mermaid
graph TD
    subgraph "Configuration Management"
        StartupLK["startup.lk"] -->|"defines"| AddConfig["addconfig function"]
        AddConfig -->|"creates"| TechFinConfig["Technology + Financing Configurations"]
        StartupLK -->|"defines"| ConfigOpt["configopt function"]
        ConfigOpt -->|"configures"| TechFinConfig
        
        TechFinConfig -->|"used by"| Case["Case"]
        Case -->|"sets up"| InputPages["Input Pages"]
        TechFinConfig -->|"determines"| SSCModules["SSC Modules"]
        TechFinConfig -->|"configures"| ResultsViewer["Results Viewer"]
    end
```

Sources: [src/main.h:272-306](). [src/case.cpp:542-626]().

The configuration system includes:
- `ConfigInfo`: Contains information about a specific technology and financing combination
- `ConfigDatabase`: Manages all available technology and financing configurations
- Input page organization based on configuration
- Simulation module selection based on configuration

Sources: [src/main.h:272-350](). [src/case.cpp:542-626]().

## Extension Mechanisms

SAM provides several mechanisms for extending its functionality:

### LK Scripting

The LK scripting engine is integrated throughout SAM and enables:
- Customization of input page behavior
- Implementation of complex calculations
- Creation of custom reports
- Automation of simulations and analysis

Sources: [src/script.cpp:51-89](). [src/case.cpp:76-132]().

### SSC Integration

The SSC (SAM Simulation Core) library provides the computational engine for simulations:
- Modular design with specialized compute modules for different technologies
- Standard interface for passing data between modules
- Extensible with new modules for additional technologies or analysis methods

Sources: [src/simulation.cpp:471-616](). [src/simulation.h:56-103]().

### API and Code Generation

SAM includes code generation capabilities for creating external interfaces:
- Generated C API for programmatic access
- Interfaces for Python, MATLAB, and C#
- Support for integration with other software

Sources: [src/main.cpp:542-585](). [api/CMakeLists.txt:31-40]().

## Architecture Principles

SAM's architecture follows several key principles:

1. **Case-Centric Design**: The `Case` object is central to the architecture, encapsulating all information for a specific simulation scenario.

2. **Modular Simulation Engine**: SAM delegates core simulation to the SSC library, which provides specialized compute modules.

3. **Strong UI/Logic Separation**: Input pages define the UI while variable tables and equations handle the underlying logic.

4. **Flexible Configuration System**: The system supports different technology and financing combinations using the same core codebase.

5. **Integrated Scripting**: The LK scripting engine provides customization capabilities throughout the system.

Sources: [src/case.h:55-76](). [src/simulation.h:55-103](). [src/casewin.cpp:166-200]().

---

# Page: Project File Structure

# Project File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/quickstart/Mini-grid example.lk](deploy/runtime/quickstart/Mini-grid example.lk)
- [deploy/runtime/quickstart/mini-grid-example.sam](deploy/runtime/quickstart/mini-grid-example.sam)
- [deploy/runtime/quickstart/puerto_rico_weather/puerto_rico_18.215692_-66.414655_psm3-tmy_60_tmy.csv](deploy/runtime/quickstart/puerto_rico_weather/puerto_rico_18.215692_-66.414655_psm3-tmy_60_tmy.csv)
- [deploy/runtime/quickstart/puerto_rico_weather/san_juan_puerto_rico_psm3_60_2016.csv](deploy/runtime/quickstart/puerto_rico_weather/san_juan_puerto_rico_psm3_60_2016.csv)
- [deploy/runtime/versions.lk](deploy/runtime/versions.lk)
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
- [src/main_add.h](src/main_add.h)
- [src/object.cpp](src/object.cpp)
- [src/object.h](src/object.h)
- [src/project.cpp](src/project.cpp)
- [src/project.h](src/project.h)
- [src/results.cpp](src/results.cpp)
- [src/results.h](src/results.h)
- [src/script.cpp](src/script.cpp)
- [src/simulation.cpp](src/simulation.cpp)
- [src/simulation.h](src/simulation.h)
- [src/variables.cpp](src/variables.cpp)
- [src/variables.h](src/variables.h)

</details>



This document explains the format, structure, and versioning system of SAM project files. It covers how project data is saved, organized, and loaded, focusing on the binary format used by default in SAM.

## Project File Format Overview

SAM project files (.sam) are essentially ZIP archives containing structured data that define renewable energy system models. Each project file can contain multiple case studies, with each case representing a different configuration or scenario.

```mermaid
graph TD
    SAMProject["SAM Project File (.sam)"] --> VersionInfo["Version Information (ver)"]
    SAMProject --> SaveOptions["Save Options (saveopt)"]
    SAMProject --> Cases["Case Data (sam_*)"]

    Cases --> Case1["Case 1 (sam_case1)"]
    Cases --> Case2["Case 2 (sam_case2)"]
    Cases --> CaseN["Case N (sam_caseN)"]

    Case1 --> TechConfig["Technology & Financing Configuration"]
    Case1 --> InputValues["Input Values"]
    Case1 --> SimResults["Simulation Results"]
    Case1 --> Graphs["Graphs"]
    Case1 --> OtherData["Other Case Data"]
```

Sources: [src/project.cpp:191-269](), [src/project.cpp:282-340]()

## Project File Entries

Each SAM project file contains the following entries in the ZIP archive:

| Entry Name | Purpose |
|------------|---------|
| `ver` | Contains SAM version information (major.minor.build) |
| `saveopt` | Contains save options flags (e.g., whether to save hourly data) |
| `sam_[casename]` | Contains serialized data for a case |

When saving a project file, invalid characters in case names (`\`, `/`, `:`) are replaced with underscores to ensure valid filenames within the archive.

Sources: [src/project.cpp:191-340]()

## Case Data Structure

Each case entry in the project file contains comprehensive information about a specific system configuration, including:

```mermaid
graph TD
    CaseData["Case Data"] --> Config["Technology & Financing Configuration"]
    CaseData --> Values["Input Values (m_vals)"]
    CaseData --> BaseCase["Base Case Simulation (m_baseCase)"]
    CaseData --> Properties["Properties (m_properties)"]
    CaseData --> Notes["Notes (m_notes)"]
    CaseData --> ExcelExch["Excel Exchange Data (m_excelExch)"]
    CaseData --> Graphs["Graphs (m_graphs)"]
    CaseData --> Perspective["UI Perspective (m_perspective)"]
    CaseData --> Parametric["Parametric Analysis (m_parametric)"]
    CaseData --> Stochastic["Stochastic Analysis (m_stochastic)"]
    CaseData --> PVUncertainty["PV Uncertainty (m_pvuncertainty)"]
```

The specific structure is defined in the `Case::Write` and `Case::Read` methods, which serialize and deserialize all case data.

Sources: [src/case.cpp:362-401](), [src/case.cpp:405-563]()

## Variable Storage System

SAM uses a sophisticated variable storage system to maintain all the input and output data for simulations:

```mermaid
graph TD
    Case["Case"] --> VarTables["VarTables (m_vals)"]
    VarTables --> VT1["VarTable 1"]
    VarTables --> VT2["VarTable 2 (for hybrids)"]
    
    VT1 --> Var1["VarValue 1 (name: value)"]
    VT1 --> Var2["VarValue 2 (name: value)"]
    VT1 --> VarN["VarValue N (name: value)"]
    
    VarValue["VarValue Types"] --> Number["Number (VV_NUMBER)"]
    VarValue --> String["String (VV_STRING)"]
    VarValue --> Array["Array (VV_ARRAY)"]
    VarValue --> Matrix["Matrix (VV_MATRIX)"]
    VarValue --> Table["Table (VV_TABLE)"]
    VarValue --> Binary["Binary (VV_BINARY)"]
    VarValue --> DataArr["Data Array (VV_DATARR)"]
    VarValue --> DataMat["Data Matrix (VV_DATMAT)"]
```

The `VarTable` class is a specialized hash table that stores variable values, while the `VarValue` class is a polymorphic type that can hold different kinds of data.

Sources: [src/variables.h:100-138](), [src/variables.h:140-198](), [src/case.cpp:307-313]()

## Project File Versioning

SAM includes a robust versioning system to handle project files created with older versions of the software. This ensures backward compatibility as SAM evolves.

```mermaid
flowchart TD
    LoadFile["Load Project File"] --> CheckVersion["Check File Version"]
    CheckVersion --> NeedsUpgrade{"Version < Current?"}
    NeedsUpgrade -- Yes --> UpgradeFile["Run Version Upgrade Scripts"]
    NeedsUpgrade -- No --> LoadData["Load Data Directly"]
    UpgradeFile --> LoadData
    
    subgraph "Version Upgrade Process"
        UpgradeFile --> UpgradeSequentially["Apply Version Upgrades Sequentially"]
        UpgradeSequentially --> OldVar["Access Old Variables using oldvalue()"]
        OldVar --> NewVar["Set New Variables using value()"]
        NewVar --> VariableRename["Handle Variable Name Changes"]
        VariableRename --> DataTypeChanges["Handle Data Type Changes"]
    end
```

The version upgrade system is implemented in the `versions.lk` script, which contains functions for each version of SAM. When loading an old project file, the appropriate upgrade functions are called to update the file format to the current version.

Sources: [deploy/runtime/versions.lk:1-48](), [src/main.cpp:335-366]()

## JSON Project File Support

In addition to the standard binary format, SAM supports exporting and importing project data in JSON format, providing an alternative for data interchange and interoperability.

```mermaid
graph TD
    Case["Case"] --> BinarySave["Binary Save (.sam)"]
    Case --> JSONSave["JSON Save (.json)"]
    
    JSONSave --> FullJSON["Full Case JSON"]
    JSONSave --> SSCJSON["SSC Input JSON"]
    
    subgraph "JSON Types"
        FullJSON["Full Case JSON (ID_SAVE_CASE_AS_JSON)"]
        SSCJSON["SSC Input JSON (ID_SAVE_CASE_AS_SSC_JSON)"]
    end
    
    JSONLoad["Load from JSON"] --> Case
```

JSON support includes both full case serialization and SSC-specific JSON formats. The latter focuses on simulation input parameters compatible with the SSC computation engine.

Sources: [src/main.cpp:616-623](), [src/main.cpp:625-684](), [src/main.cpp:685-770]()

## Project File Operations

SAM provides several operations for managing project files:

1. **Save Project**: Saves all cases in the current project to a .sam file
2. **Save As**: Saves the project to a new file with a different name
3. **Save with Hourly Results**: Special save option that includes hourly simulation data
4. **Open Project**: Opens an existing .sam file
5. **Import Cases**: Imports specific cases from another .sam file
6. **Load from JSON**: Loads a case from a JSON file
7. **Save as JSON**: Saves a case to a JSON file

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant ProjectFile
    participant Case
    participant ZipStream
    
    User->>MainWindow: Save Project
    MainWindow->>ProjectFile: SaveProject(file)
    ProjectFile->>ZipStream: CreateStream
    ProjectFile->>ZipStream: WriteVersionInfo
    ProjectFile->>ZipStream: WriteSaveOptions
    
    loop For Each Case
        ProjectFile->>Case: Write(zipStream)
        Case->>Case: SerializeAllData
    end
    
    ZipStream->>ProjectFile: CloseArchive
    ProjectFile->>MainWindow: Success
    MainWindow->>User: Show Success
```

Sources: [src/main.cpp:394-432](), [src/project.cpp:282-340](), [src/script.cpp:57-96]()

## Project File Version Upgrade Example

When loading an older project file, SAM automatically upgrades its format using version-specific logic. For example, when upgrading to version 2023.12.17, variables for the Physical Trough model might be updated:

```
version_upgrade{'2023.12.17'} = define() {
    // Check if this is a Physical Trough model
    if(cfg.tech == 'Physical Trough') {
        // Update field sizing calculations
        message('We improved the calculations that size the field to achieve a target solar multiple...');
        
        // Update installation cost defaults
        value('csp.dtr.cost.site_improvements.cost_per_m2', 25, 'Installation costs default.');
        value('csp.dtr.cost.solar_field.cost_per_m2', 150, 'Installation costs default.');
        // More default values...
    }
}
```

Each version upgrade function contains technology-specific logic to handle changes in variable names, data types, and default values.

Sources: [deploy/runtime/versions.lk:283-348]()

## Summary

SAM's project file structure is a comprehensive, well-organized system that:

1. Uses a ZIP archive format (.sam) to efficiently store multiple case configurations
2. Maintains version compatibility through a structured upgrade system
3. Stores detailed information for each case, including inputs, results, and analysis configurations
4. Supports both binary and JSON serialization formats
5. Provides mechanisms for importing, exporting, and managing project data

This structured approach ensures that complex renewable energy models can be saved, shared, and reloaded consistently, while maintaining backward compatibility as the software evolves.

Sources: [src/project.cpp:191-340](), [src/case.cpp:362-563](), [src/variables.h:100-198]()

---

# Page: Core System Components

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

# Page: Case and Simulation

# Case and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Sandia/COPYRIGHT.txt](Sandia/COPYRIGHT.txt)
- [Sandia/LICENSE.txt](Sandia/LICENSE.txt)
- [deploy/test_script_ow.lk](deploy/test_script_ow.lk)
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
- [test_results_linux64.csv](test_results_linux64.csv)
- [test_results_osx64.csv](test_results_osx64.csv)
- [test_results_win64.csv](test_results_win64.csv)

</details>



The Case and Simulation system forms the core model within SAM, representing both the setup parameters and the execution machinery for renewable energy system simulations. This page explains the structure, relationships, and operations of these key components that connect user inputs to simulation results. For information about how variables are stored and manipulated, see [Variable System](#2.2).

## Purpose and Role

The Case and Simulation classes work together to:

1. Store all configuration information for a specific technology and financing combination
2. Manage input variables and their dependencies
3. Execute simulations through SSC (System Simulation Core) modules 
4. Process and store simulation results
5. Provide notifications about simulation progress and issues

```mermaid
flowchart TD
    subgraph "Core System Components"
        Case["Case"] --> |"contains"| ConfigInfo["Configuration Info"]
        Case --> |"manages"| Variables["Input Variables"]
        Case --> |"owns"| Simulation["Base Simulation"]
        Case --> |"evaluates"| Equations["Variable Equations"]
        
        Simulation --> |"processes inputs via"| SSC["SSC Modules"]
        Simulation --> |"collects"| Results["Simulation Results"]
        Simulation --> |"captures"| Messages["Errors, Warnings, Notices"]
    end
    
    UI["User Interface"] --> |"interacts with"| Case
    Results --> |"displayed in"| ResultsViewer["Results Viewer"]
```

Sources: [src/case.h](), [src/simulation.h](), [src/main.h]()

## Class Structure and Relationships

The Case and Simulation classes have a closely connected relationship, with Case owning a base Simulation instance and Simulation maintaining a reference back to its parent Case.

```mermaid
classDiagram
    class Case {
        +ConfigInfo* m_config
        +vector~VarTable~ m_vals
        +Simulation m_baseCase
        +VarTable m_properties
        +int m_analysis_period
        +SetConfiguration()
        +GetValue()
        +Values()
        +Variables()
        +RunBaseCase()
        +EvaluateEquations()
    }
    
    class Simulation {
        +Case* m_case
        +string m_name
        +vector~VarTable~ m_inputs
        +VarTable m_outputs
        +StringHash m_outputLabels
        +ArrayString m_errors
        +ArrayString m_warnings
        +ArrayString m_notices
        +Prepare()
        +Invoke()
        +InvokeSSC()
        +GetInput()
        +GetOutput()
    }
    
    class ConfigInfo {
        +string TechnologyFullName
        +ArrayString Technology
        +string Financing
        +ArrayString Simulations
        +vector~InputPageGroup*~ InputPageGroups
        +StringHash Settings
    }
    
    class VarTable {
        +Create()
        +Set()
        +Get()
        +Write()
        +Read()
        +AsSSCData()
    }
    
    Case "1" o-- "1" ConfigInfo : contains
    Case "1" *-- "1" Simulation : owns BaseCase
    Case "1" *-- "n" VarTable : contains values
    Simulation "1" o-- "1" Case : references
    Simulation "1" *-- "n" VarTable : manages inputs/outputs
```

Sources: [src/case.h:307-360](), [src/simulation.h:65-197]()

## Case Class

The Case class represents a complete configuration of a renewable energy system, including all input parameters, technology choices, and financing options.

### Key Components

1. **Configuration Information** (`m_config`): Contains technology and financing settings along with other configuration details.
2. **Variable Tables** (`m_vals`): Stores all input variables (one VarTable for each technology in hybrid cases).
3. **Base Simulation** (`m_baseCase`): The primary simulation for this case.
4. **Properties** (`m_properties`): Stores case-specific properties.
5. **Notes** (`m_notes`): Stores user notes for the case.
6. **Analysis Period** (`m_analysis_period`): The period over which the simulation is analyzed.

### Primary Responsibilities

- **Configuration Management**: Setting and retrieving technology and financing options
- **Variable Management**: Storing and accessing input variables
- **Equation Evaluation**: Processing equations to update dependent variables
- **Simulation Control**: Running the base case simulation
- **Storage**: Saving/loading case data to/from files

Sources: [src/case.h:54-364](), [src/case.cpp:306-349]()

## Simulation Class

The Simulation class handles the actual execution of simulations using the SSC (System Simulation Core) library.

### Key Components

1. **Case Reference** (`m_case`): Pointer to the parent Case object.
2. **Input Tables** (`m_inputs`): Variables used as inputs to the simulation.
3. **Output Table** (`m_outputs`): Variables containing simulation results.
4. **Labels and Units** (`m_outputLabels`, `m_outputUnits`): Human-readable labels and units for outputs.
5. **Message Arrays**: Collections of errors, warnings, and notices.

### Primary Responsibilities

- **Preparation**: Setting up input data for simulation
- **Execution**: Running the simulation through SSC modules
- **Results Processing**: Storing and providing access to simulation outputs
- **Message Management**: Collecting and reporting simulation messages

Sources: [src/simulation.h:65-197](), [src/simulation.cpp:83-98]()

## Data Flow in Simulation Process

The simulation process involves several steps that transform user inputs into actionable results:

```mermaid
sequenceDiagram
    participant CaseWin as CaseWindow
    participant Case as Case
    participant Sim as Simulation
    participant Eqn as Equations
    participant SSC as SSC Library
    
    CaseWin->>Case: RunBaseCase()
    Case->>Sim: Clear()
    
    Note over Case,Eqn: Prepare inputs
    Case->>Eqn: EvaluateEquations()
    
    Case->>Sim: Prepare()
    Sim->>Sim: Setup()
    
    Note over Sim,SSC: Execute simulation
    Sim->>SSC: Initialize SSC Data Tables
    Sim->>SSC: Create and Run Modules
    SSC-->>Sim: Return Outputs and Messages
    
    Sim-->>Case: Store Results
    Case-->>CaseWin: Update Results View
```

Sources: [src/casewin.cpp:383-453](), [src/simulation.cpp:525-704]()

## Input Variable Management

Case and Simulation classes work together to manage input variables across various stages:

1. **Initial Values**: Loaded from defaults when a Case is created
2. **User Modifications**: Stored in the Case's VarTable
3. **Equation Processing**: Dependent variables are updated through equations
4. **Simulation Preparation**: Variables are mapped to SSC inputs
5. **Overrides**: Simulation can override specific values for specialized analysis

```mermaid
flowchart LR
    UI[User Interface] --> |"modifies"| CaseVars[Case Variables]
    Defaults[Default Values] --> |"initialize"| CaseVars
    CaseVars --> |"evaluated by"| Equations
    Equations --> |"update"| DependentVars[Dependent Variables]
    
    subgraph "Simulation Input Preparation"
        CaseVars --> SimInputs[Simulation Inputs]
        DependentVars --> SimInputs
        Override[Parametric/Stochastic Overrides] --> |"modify"| SimInputs
    end
    
    SimInputs --> |"converted to"| SSCData[SSC Data Tables]
    SSCData --> |"processed by"| SSCModules[SSC Computation Modules]
```

Sources: [src/case.cpp:185-214](), [src/simulation.cpp:215-223](), [src/simulation.cpp:590-625]()

## Simulation Execution

### Preparation

Before running a simulation, several preparation steps occur:

1. **Clear Previous Results**: Old outputs and messages are cleared
2. **Set Up Models**: The appropriate SSC modules are determined
3. **Map Variables**: Input variables are mapped to SSC data tables
4. **Initialize Handlers**: Progress and message handlers are set up

### Running the Simulation

The actual simulation execution involves:

1. **Creating SSC Data**: Input data is converted to SSC data tables
2. **Module Selection**: Appropriate SSC computation modules are selected
3. **Module Execution**: Each module runs with the prepared inputs
4. **Results Collection**: Outputs from SSC are stored in the Simulation's output table
5. **Message Processing**: Errors, warnings, and notices are captured

### Result Processing

After simulation:

1. **Data Conversion**: SSC outputs are converted to SAM variable types
2. **Storage**: Results are stored in the Simulation's output table
3. **UI Update**: Results are displayed in the Results Viewer
4. **Error Handling**: Any simulation errors are reported to the user

Sources: [src/simulation.cpp:525-704](), [src/casewin.cpp:383-453]()

## Integration with SSC Library

The Simulation class serves as the bridge between SAM's high-level abstractions and the computational core in the SSC library:

```mermaid
flowchart TD
    subgraph "SAM Framework"
        Case["Case"]
        Sim["Simulation"]
        VarVal["VarValue"]
    end
    
    subgraph "SSC Interface Layer"
        SSCData["ssc_data_t"]
        SSCVar["ssc_var_t"]
        SSCMod["ssc_module_t"]
    end
    
    subgraph "SSC Library"
        ComputeModules["Computation Modules"]
    end
    
    Case --> Sim
    Sim --> |"AsSSCData()"| VarVal
    VarVal --> |"converts to"| SSCVar
    Sim --> |"creates"| SSCData
    SSCVar --> SSCData
    Sim --> |"invokes"| SSCMod
    SSCMod --> |"runs"| ComputeModules
    ComputeModules --> |"output to"| SSCData
    SSCData --> |"converts back to"| VarVal
    VarVal --> |"results stored in"| Sim
```

Key functions for SSC integration:

- `VarValueToSSC()`: Converts VarValue objects to SSC variables
- `AsSSCVar()`: Converts a SAM variable to an SSC variable
- `lkvar_to_sscvar()`: Converts LK script variables to SSC variables
- `sscvar_to_lkvar()`: Converts SSC variables back to LK variables

Sources: [src/simulation.cpp:68-80](), [src/variables.cpp:110-199](), [src/variables.cpp:235-310]()

## Error Handling and Message System

The Simulation class implements a robust message system to track issues during simulation:

1. **Error Types**:
   - **Errors**: Critical issues that prevent successful simulation
   - **Warnings**: Non-critical issues that might affect results
   - **Notices**: Informational messages about the simulation

2. **Message Collection**:
   - Messages are collected in arrays during simulation
   - Messages from SSC are captured via callback handlers

3. **Message Reporting**:
   - Messages are displayed in the Results Viewer
   - Critical errors trigger failure notifications

Sources: [src/simulation.h:85-113](), [src/simulation.cpp:446-479]()

## Case Configuration

The Case's configuration (`m_config`) defines the combination of technology and financing options that determine:

1. Which input pages are shown to the user
2. Which variables are available and required
3. Which SSC computation modules are used
4. Which equations are evaluated

Setting a configuration involves:
- Loading the appropriate technology and financing options
- Setting up input pages and variables
- Loading default values
- Setting up equations

Sources: [src/case.cpp:761-810](), [src/case.cpp:1290-1340]()

## File Operations

Cases can be saved to and loaded from files to preserve user inputs and configurations:

1. **Saving**:
   - Case configuration, variables, and properties are saved
   - Base case simulation results can optionally be saved
   - Parametric and stochastic settings are saved

2. **Loading**:
   - Configuration is restored
   - Variables are loaded and validated
   - Results are loaded if available

Sources: [src/case.cpp:361-565](), [src/case.cpp:837-902]()

## Key Methods

### Case Methods
- `SetConfiguration()`: Sets the technology and financing options
- `EvaluateEquations()`: Updates dependent variables based on equations
- `RunBaseCase()`: Runs the base case simulation
- `Write()/Read()`: Saves/loads the case to/from a file

### Simulation Methods
- `Prepare()`: Sets up the simulation inputs
- `Invoke()`: Runs the simulation through SSC
- `GetOutput()`: Retrieves a specific output variable
- `GetErrors()/GetWarnings()/GetNotices()`: Retrieves simulation messages

Sources: [src/case.h:146-229](), [src/simulation.h:98-163]()

## Usage in the SAM Interface

The Case and Simulation system interacts with the SAM user interface through several components:

1. **CaseWindow**: Manages the UI for a specific Case
2. **ResultsViewer**: Displays the results of a Simulation
3. **MainWindow**: Manages multiple Cases within a project

```mermaid
flowchart LR
    MainWin["MainWindow"] --> |"manages"| Cases["Multiple Cases"]
    Cases --> |"displayed in"| CaseWin["CaseWindow"]
    CaseWin --> |"runs"| Case
    Case --> |"executes"| Sim["Simulation"]
    Sim --> |"results shown in"| Results["ResultsViewer"]
```

Sources: [src/main.cpp:483-525](), [src/casewin.cpp:383-453](), [src/results.cpp:410-601]()

## Conclusion

The Case and Simulation classes form the core data and execution model of SAM. The Case class manages all the inputs, configuration, and settings needed for a renewable energy system simulation, while the Simulation class handles the actual execution of simulations through the SSC library. Together, they provide a bridge between the user interface and the computational engine, ensuring that user inputs are properly translated into simulation parameters and that results are accurately captured and presented.

---

# Page: Variable System

# Variable System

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



The Variable System in SAM is a core component that manages how data values are stored, accessed, calculated, and shared throughout the application. It provides a flexible framework for handling different variable types, automatic equation calculations, and data flow between the user interface and simulation components.

This page focuses on the internal architecture of the variable storage and calculation system. For information about how variables are displayed in the user interface, see [Input Pages](#5.1). For details on simulation results, see [Results System](#2.3).

## Key Components of the Variable System

The variable system consists of several key classes that work together to store, manage, and process variables:

```mermaid
graph TD
    VarValue["VarValue"] --> |"stored in"| VarTable["VarTable"]
    VarTable --> |"contained by"| Case["Case"]
    VarInfo["VarInfo"] --> |"stored in"| VarInfoLookup["VarInfoLookup"]
    VarInfoLookup --> |"referenced by"| Case
    Case --> |"uses"| CaseEvaluator["CaseEvaluator"]
    CaseEvaluator --> |"uses"| EqnFastLookup["EqnFastLookup"]
    CaseEvaluator --> |"updates"| VarTable
    VarTable --> |"used by"| Simulation["Simulation"]
```

Sources: [src/variables.h:34-127](src/variables.h:34-127), [src/case.h:34-135](src/case.h:34-135), [src/case.cpp:55-184](src/case.cpp:55-184)

### Variable Storage Classes

The variable system uses these primary classes to store and manage data:

- **VarValue**: A polymorphic class that can store values of different types (number, string, array, matrix, table)
- **VarTable**: A hash map container that stores VarValue objects indexed by their name
- **VarInfo**: Contains metadata about variables such as labels, units, and constraints
- **VarInfoLookup**: A hash map container for VarInfo objects

```mermaid
classDiagram
    class VarValue {
        +int Type
        +double Value()
        +wxString String()
        +Set(double)
        +Set(wxString)
        +Set(float* array, size_t len)
        +Set(matrix_t~float~ mat)
        +Read(stream)
        +Write(stream)
        +AsString()
        +Copy(VarValue)
    }
    
    class VarTable {
        +Create(name, type)
        +Set(name, value)
        +Get(name)
        +size()
        +empty()
        +clear()
    }
    
    class VarInfo {
        +Type
        +Label
        +Units
        +Group
        +IndexLabels
        +Flags
        +UIObject
        +DefaultValue
    }
    
    class VarInfoLookup {
        +Add(name, info)
        +Lookup(name)
        +Label(name)
        +Units(name)
    }
```

Sources: [src/variables.cpp:68-200](src/variables.cpp:68-200), [src/variables.h:73-340](src/variables.h:73-340)

### Variable Types and Flags

The system supports multiple variable types and flags that control variable behavior:

| Variable Types | Description |
|----------------|-------------|
| VV_NUMBER      | Single numeric value |
| VV_STRING      | Text value |
| VV_ARRAY       | One-dimensional array of numbers |
| VV_MATRIX      | Two-dimensional array of numbers |
| VV_TABLE       | Hash table of name-value pairs |

| Variable Flags | Description |
|----------------|-------------|
| VF_NONEG       | Value cannot be negative |
| VF_NOPOS       | Value cannot be positive |
| VF_NOTEQUAL    | Value cannot equal a specific value |
| VF_NOTZERO     | Value cannot be zero |
| VF_CALCULATED  | Value is calculated from an equation |
| VF_INDICATOR   | Variable is an indicator (not directly editable) |
| VF_INTEGRAL    | Value must be a whole number |
| VF_LIBRARY     | Value comes from a library reference |

Sources: [src/variables.h:47-58](src/variables.h:47-58)

## Case and Variable Tables

The `Case` class is central to the variable system. It maintains:

1. A vector of `VarTable` instances to store values
2. A vector of `VarInfoLookup` objects for variable metadata
3. A `CaseEvaluator` instance for calculating equations

For non-hybrid configurations, there is typically one `VarTable`. For hybrid configurations (e.g., a system with multiple technologies), there are multiple `VarTable` instances.

```mermaid
graph TD
    Case["Case"] --> |"contains"| VarTables["VarTable[]"]
    Case --> |"contains"| VarInfoLookups["VarInfoLookup[]"]
    Case --> |"contains"| BaseCase["BaseCase Simulation"]
    Case --> |"contains"| Parametric["ParametricData"]
    
    subgraph "Hybrid System Support"
        VarTables --> VT1["VarTable 0 (Tech 1)"]
        VarTables --> VT2["VarTable 1 (Tech 2)"]
        VarTables --> VT3["VarTable n (Hybrid)"]
        
        VarInfoLookups --> VIL1["VarInfoLookup 0 (Tech 1)"]
        VarInfoLookups --> VIL2["VarInfoLookup 1 (Tech 2)"]
        VarInfoLookups --> VIL3["VarInfoLookup n (Hybrid)"]
    end
```

Sources: [src/case.cpp:307-354](src/case.cpp:307-354), [src/case.h:131-160](src/case.h:131-160)

## Equation Evaluation System

The equation system automatically recalculates dependent variables when their input values change:

```mermaid
sequenceDiagram
    participant UI as UI Component
    participant Case
    participant VarTable
    participant CaseEvaluator
    participant EqnFastLookup
    
    UI->>Case: SetValue(name, value)
    Case->>VarTable: Set(name, value)
    Case->>Case: VariableChanged(name)
    Case->>CaseEvaluator: Changed(name)
    CaseEvaluator->>EqnFastLookup: GetDependents(name)
    EqnFastLookup-->>CaseEvaluator: dependent variables
    loop For each dependent variable
        CaseEvaluator->>EqnFastLookup: Evaluate(equation)
        EqnFastLookup-->>CaseEvaluator: result
        CaseEvaluator->>VarTable: Set(dependent, result)
    end
    Case-->>UI: NotifyListeners (CaseEvent)
```

The `CaseEvaluator` class extends `EqnEvaluator` to work with the Case class. It:

1. Identifies variables that depend on a changed variable
2. Evaluates equations in the correct order
3. Updates calculated variables
4. Handles library references

Sources: [src/case.cpp:165-304](src/case.cpp:165-304), [src/equations.cpp:1-100](src/equations.cpp:1-100)

## Library Integration

The variable system includes special handling for library variables:

```mermaid
graph TD
    LibraryVar["Library Variable"] --> |"changes"| CaseEvaluator["CaseEvaluator::UpdateLibrary"]
    CaseEvaluator --> |"looks up in"| Library["Library::Find"]
    Library --> |"provides"| EntryValues["Library Entry Values"]
    EntryValues --> |"updates"| DependentVars["Dependent Variables"]
```

When a library variable changes:
1. `UpdateLibrary` is called with the variable name
2. The associated library is found using the Library name in VarInfo.IndexLabels[0]
3. The selected entry is looked up
4. All dependent variables are updated with the entry values

Sources: [src/case.cpp:252-304](src/case.cpp:252-304)

## Variable System in Simulation

The `Simulation` class uses the variable system for inputs and outputs:

```mermaid
graph TD
    Case["Case"] --> |"referenced by"| Simulation["Simulation"]
    Case --> |"provides default values"| Simulation
    Simulation --> |"contains"| InputsTables["Input VarTables[]"]
    Simulation --> |"contains"| OutputsTable["Output VarTable"]
    Simulation --> |"has"| Overrides["Variable Overrides"]
    
    InputsTables --> |"used in"| SSC["SSC Modules"]
    SSC --> |"generates"| OutputsTable
    OutputsTable --> |"displayed in"| ResultsViewer["ResultsViewer"]
```

For each simulation:
1. Values from the Case are used as default inputs
2. Any overrides are applied
3. Input variables are passed to the SSC modules
4. Output variables are collected and stored in the Output VarTable
5. Results are displayed using the ResultsViewer

Sources: [src/simulation.cpp:83-257](src/simulation.cpp:83-257), [src/simulation.h:40-120](src/simulation.h:40-120)

## Parametric and Advanced Analysis

The variable system supports parametric analysis through the `ParametricData` class:

```mermaid
graph TD
    ParametricData["ParametricData"] --> |"references"| Case["Case"]
    ParametricData --> |"contains"| Setup["Setup Variables"]
    ParametricData --> |"contains"| Runs["Simulation Runs"]
    
    Setup --> |"has"| Var1["Var: name, values, isInput"]
    Setup --> |"has"| Var2["Var: name, values, isInput"]
    
    Runs --> |"contains"| Sim1["Simulation 1"]
    Runs --> |"contains"| Sim2["Simulation 2"]
    Runs --> |"contains"| SimN["Simulation N"]
```

Each parametric variable can have multiple values, and a simulation is run for each combination of variable values. Both input and output variables can be tracked in parametric analysis.

Sources: [src/parametric.cpp:60-225](src/parametric.cpp:60-225), [src/parametric.h:50-81](src/parametric.h:50-81)

## Variable Conversion to/from SSC

The variable system includes functions to convert between SAM's VarValue objects and SSC (Simulation Core) data structures:

| SAM Type | SSC Type |
|----------|----------|
| VV_NUMBER | SSC_NUMBER |
| VV_STRING | SSC_STRING |
| VV_ARRAY | SSC_ARRAY |
| VV_MATRIX | SSC_MATRIX |
| VV_TABLE | SSC_TABLE |

These conversion functions ensure seamless integration between SAM's variable system and the underlying simulation engine.

Sources: [src/variables.cpp:68-275](src/variables.cpp:68-275), [src/simulation.cpp:68-80](src/simulation.cpp:68-80)

## Variable System in the User Interface

The variable system interfaces with the UI through several mechanisms:

1. **Input Pages**: Display and edit variables using UI widgets
2. **VariableGrid**: A tabular view of all variables in a case
3. **CaseCallbackContext**: Provides script access to variables
4. **UICallbackContext**: Handles UI event callbacks

```mermaid
graph TD
    UI["UI Components"] --> |"get/set values"| Case["Case"]
    Case --> |"notifies"| UIListeners["UI Listeners"]
    Case --> |"provides variables to"| InputPages["Input Pages"]
    InputPages --> |"display"| UIWidgets["UI Widgets"]
    UIWidgets --> |"edit"| VarValue["VarValue"]
    
    Case --> |"provides callback context"| Scripts["LK Scripts"]
    Scripts --> |"can modify"| Variables["Variables"]
```

When a variable changes:
1. The Case updates the VarTable
2. Dependent variables are recalculated
3. UI components are notified of changes
4. The UI is updated to reflect new values

Sources: [src/inputpage.cpp:68-84](src/inputpage.cpp:68-84), [src/variablegrid.cpp:58-190](src/variablegrid.cpp:58-190)

## Summary

The SAM Variable System provides a comprehensive framework for managing data throughout the application. Its key features include:

1. Support for multiple variable types (numbers, strings, arrays, matrices, tables)
2. Automatic equation evaluation and dependency tracking
3. Library integration for predefined sets of values
4. Hybrid technology support through multiple variable tables
5. Integration with the simulation engine and UI components
6. Support for advanced analyses like parametric studies

This flexible system allows SAM to model a wide range of renewable energy technologies and financial scenarios while maintaining a consistent architecture.

---

# Page: Results System

# Results System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/reports/basic.samreport](deploy/runtime/reports/basic.samreport)
- [deploy/runtime/reports/mewave.samreport](deploy/runtime/reports/mewave.samreport)
- [deploy/runtime/reports/pv.samreport](deploy/runtime/reports/pv.samreport)
- [deploy/runtime/reports/pvbattery.samreport](deploy/runtime/reports/pvbattery.samreport)
- [deploy/runtime/ui/Electric Load Data.json](deploy/runtime/ui/Electric Load Data.json)
- [deploy/runtime/ui/Grid Outage.json](deploy/runtime/ui/Grid Outage.json)
- [deploy/runtime/ui/Utility Rate - Demand Charge.json](deploy/runtime/ui/Utility Rate - Demand Charge.json)
- [deploy/runtime/ui/Utility Rate - Energy Charge.json](deploy/runtime/ui/Utility Rate - Energy Charge.json)
- [deploy/runtime/ui/Utility Rate - Flat.json](deploy/runtime/ui/Utility Rate - Flat.json)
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
- [src/p50p90.cpp](src/p50p90.cpp)
- [src/p50p90.h](src/p50p90.h)
- [src/reports.cpp](src/reports.cpp)
- [src/reports.h](src/reports.h)
- [src/results.cpp](src/results.cpp)
- [src/results.h](src/results.h)
- [src/script.cpp](src/script.cpp)
- [src/simulation.cpp](src/simulation.cpp)
- [src/simulation.h](src/simulation.h)
- [src/stochastic.cpp](src/stochastic.cpp)
- [src/stochastic.h](src/stochastic.h)
- [src/variables.cpp](src/variables.cpp)
- [src/variables.h](src/variables.h)

</details>



The Results System in SAM processes, stores, and visualizes simulation outputs. It provides comprehensive analysis tools to help users understand and interpret their renewable energy system models through various visualization types, including summary views, tabular data, time-series plots, cash flow tables, and statistical analyses. This page documents how simulation results are processed and displayed within the SAM application.

## Purpose and Architecture

The Results System is responsible for:
1. Receiving and organizing data from completed simulations
2. Categorizing output variables by type and size 
3. Providing various visualization methods for different output types
4. Enabling export of results to external formats

The system acts as the bridge between SAM's simulation engine and the user interface, presenting complex simulation data in an accessible way.

```mermaid
graph TD
    User["User"] --> CaseWindow["CaseWindow"]
    CaseWindow --> Simulation["Simulation"]
    Simulation -->|"Produces"| Results["Simulation Outputs (m_outputs)"]
    Results -->|"Visualized by"| ResultsViewer["ResultsViewer"]
    ResultsViewer -->|"Displays"| Visualizations["Visualization Tabs"]
    
    subgraph "Results System Core"
        ResultsViewer
        Results
        Visualizations
    end
    
    Visualizations --> Summary["Summary"]
    Visualizations --> DataTables["Data Tables"]
    Visualizations --> Graphs["Graphs"]
    Visualizations --> CashFlow["Cash Flow"]
    Visualizations --> TimeSeries["Time Series"]
    Visualizations --> Profiles["Profiles"]
    Visualizations --> Statistics["Statistics"]
    Visualizations --> HeatMap["Heat Map"]
    Visualizations --> PDFCDF["PDF/CDF"]
    Visualizations --> Losses["Loss Diagram"]
    Visualizations --> Notices["Notices"]
```

Sources: [src/results.cpp:387-407](), [src/results.cpp:410-550](), [src/casewin.cpp:410-508]()

## Results Data Storage and Organization

### Output Variable Storage

Simulation results are stored in a `VarTable` called `m_outputs` within the `Simulation` class. This table contains all the calculated output values from a completed simulation run, along with metadata about each variable.

```mermaid
classDiagram
    class Simulation {
        -VarTable m_outputs
        -wxArrayString m_outputList
        -StringHash m_outputLabels
        -StringHash m_outputUnits
        -StringHash m_uiHints
        +VarValue* GetOutput(wxString)
        +wxArrayString ListOutputs()
        +wxString GetLabel(wxString)
        +wxString GetUnits(wxString)
        +StringHash GetUIHints(wxString)
    }
    
    class VarTable {
        +VarValue* Get(wxString)
        +VarValue* Create(wxString, int)
        +wxArrayString ListAll()
    }
    
    Simulation --> VarTable
```

Sources: [src/simulation.cpp:305-375](), [src/variables.cpp:323-367]()

### Output Variable Categorization

When populating the Results Viewer, the system organizes variables into categories based on their dimensions and types:

| Category | Description |
|----------|-------------|
| Single Values | Individual scalar values (e.g., annual energy production) |
| Monthly Data | Arrays with 12 values (one per month) |
| Hourly Data | Arrays with 8,760 values (one per hour of year) |
| Three Hour Data | Arrays with 2,920 values (one per 3-hour period) |
| Minute Data | High-resolution time series (e.g., 15-minute data) |
| Annual Data | Arrays with values for each year of analysis period |
| Lifetime Data | Various types aggregated over system lifetime |
| Matrix Data | Two-dimensional data structures |

The categorization logic is implemented in the `PopulateSelectionList` function, which analyzes the size of each output variable and assigns it to the appropriate group.

Sources: [src/results.cpp:111-360]()

## ResultsViewer Component

The `ResultsViewer` class is the central UI component for displaying simulation results. It inherits from `wxMetroNotebook` to provide a tabbed interface with different visualization types.

```mermaid
classDiagram
    class ResultsViewer {
        +ResultsViewer(wxWindow*, int)
        +Setup(Simulation*)
        +Clear()
        +wxDVPlotCtrlSettings GetDViewState()
        +void SetDViewState(wxDVPlotCtrlSettings&)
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
    }
    
    ResultsViewer --|> wxMetroNotebook
```

Sources: [src/results.cpp:410-550](), [src/results.h:191-260]()

### Integration with Case Window

The `ResultsViewer` is instantiated as part of the `CaseWindow` and displays results for a specific case's simulation. When a simulation is run, the `CaseWindow` updates the `ResultsViewer` with the new simulation results.

```mermaid
sequenceDiagram
    participant User
    participant CaseWindow
    participant Simulation
    participant ResultsViewer
    
    User->>CaseWindow: Click "Simulate" button
    CaseWindow->>Simulation: RunBaseCase()
    Simulation-->>CaseWindow: Simulation completed
    CaseWindow->>ResultsViewer: Setup(&m_case->BaseCase())
    ResultsViewer->>Simulation: Access result data
    CaseWindow->>CaseWindow: Switch to Results tab
```

Sources: [src/casewin.cpp:410-508](), [src/casewin.cpp:501-509]()

## Visualization Tab Types

The `ResultsViewer` creates a series of tabs, each providing a different way to visualize and analyze the simulation results:

### 1. Summary View

Displays key metrics and overview of simulation results in a customizable layout. Summary content is generated based on configuration and includes the most important outputs for quick reference.

Sources: [src/results.cpp:415-416]()

### 2. Data Tables

Provides a tabular browser interface for exploring all simulation result variables, organized by category. Users can search, filter, and select variables to view their values.

Sources: [src/results.cpp:423-424]()

### 3. Loss Diagram

Visualizes energy losses through the system with a graphical flow diagram. Shows the progression of energy from input to output with losses at each conversion step.

Sources: [src/results.cpp:426-429](), [src/lossdiag.cpp]()

### 4. Graphs

Displays predefined graphs that are specific to the technology and financing model. These graphs are configured through the SAM scripting system and provide standard visualizations for each technology.

Sources: [src/results.cpp:431-432](), [src/graph.cpp]()

### 5. Cash Flow

Shows detailed financial projections over the project lifetime in tabular format. Includes year-by-year breakdown of costs, revenues, and financial metrics.

```
+-------------------------------------------+
| Year | Revenue | Expenses | Net Cash Flow |
|------|---------|----------|---------------|
|   1  |  $XXX   |   $XXX   |     $XXX      |
|   2  |  $XXX   |   $XXX   |     $XXX      |
|  ... |   ...   |    ...   |      ...      |
+-------------------------------------------+
```

Sources: [src/results.cpp:435-500]()

### 6. Time Series

Visualizes hourly or sub-hourly data over time with interactive line plots. Supports multiple variables on the same chart, zooming, and time range selection.

Sources: [src/results.cpp:506-507]()

### 7. Profiles

Shows time-of-day profiles averaged by month, useful for understanding patterns in generation, consumption, or other time-dependent variables.

Sources: [src/results.cpp:512-513]()

### 8. Statistics

Provides statistical analysis of simulation results with measures like minimum, maximum, mean, median, and standard deviation.

Sources: [src/results.cpp:515-516]()

### 9. Heat Map

Visualizes data over a 2D grid, typically showing time-of-day on one axis and day-of-year on the other, with color indicating the value. Useful for identifying patterns in hourly data.

Sources: [src/results.cpp:518-519]()

### 10. PDF/CDF

Displays probability distribution functions and cumulative distribution functions for selected variables, particularly useful for stochastic analyses.

Sources: [src/results.cpp:524-526]()

### 11. Notices

Shows detailed messages from the simulation process, including warnings, errors, and informational notices.

Sources: [src/results.cpp:549-550]()

## Data Export Capabilities

The Results System provides multiple ways to export simulation data for external use:

### Export Methods

1. **Copy to Clipboard**: Copies selected data to the system clipboard for pasting into other applications.
2. **Save as CSV**: Exports data to a comma-separated values file that can be opened in spreadsheet software.
3. **Send to Excel**: On Windows systems, directly sends data to Microsoft Excel through COM automation.
4. **Send to Excel with Equations**: Exports not just values but also calculation formulas to Excel.

Sources: [src/results.cpp:384-391](), [src/results.cpp:479-485]()

### Export Implementation

The export functionality is implemented with buttons in the interface, particularly for tabular data like cash flow tables. Export options are context-sensitive and appear only for relevant data types.

```mermaid
graph LR
    ExportOptions["Export Options"] --> CopyClipboard["Copy to Clipboard"]
    ExportOptions --> SaveCSV["Save as CSV"]
    ExportOptions --> SendExcel["Send to Excel"]
    ExportOptions --> SendExcelEqn["Send to Excel with Equations"]
    
    CopyClipboard --> Clipboard["System Clipboard"]
    SaveCSV --> CSVFile["CSV File"]
    SendExcel --> Excel["Microsoft Excel"]
    SendExcelEqn --> ExcelFormulas["Excel with Formulas"]
```

Sources: [src/results.cpp:479-485]()

## Integration with SAM Simulation Process

The Results System is tightly integrated with SAM's simulation workflow:

1. When a simulation is run, the `Simulation` class populates its `m_outputs` table with results
2. The `CaseWindow` calls `UpdateResults()` which sets up the `ResultsViewer` with the simulation results
3. The `ResultsViewer` formats and displays these results in its various tabs
4. Users can then interact with the `ResultsViewer` to explore the results

This integration ensures that simulation results are immediately available for analysis as soon as a simulation completes.

Sources: [src/casewin.cpp:504-508](), [src/results.cpp:553-618]()

## Customization and State Persistence

The Results System maintains the user's view preferences (selected variables, zoom levels, etc.) between sessions through state serialization. This functionality is implemented in the `GetDViewState` and `SetDViewState` methods of the `ResultsViewer` class.

Key state items that are preserved:
- Selected tab index
- Time series axis limits and selected variables
- Heat map settings (color map, axis limits, selected variable)
- Profile plot selected months and variables
- PDF/CDF settings (normalization, bins, selected variable)

Sources: [src/results.cpp:553-836]()

## Conclusion

The Results System is a sophisticated component of SAM that transforms raw simulation data into meaningful visualizations and analyses. Through its various specialized views, it provides users with powerful tools to understand the technical and financial performance of their renewable energy systems.

---

# Page: Configuration and Financial Models

# Configuration and Financial Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/autographs.lk](deploy/runtime/autographs.lk)
- [deploy/runtime/cashflow.lk](deploy/runtime/cashflow.lk)
- [deploy/runtime/lossdiag.lk](deploy/runtime/lossdiag.lk)
- [deploy/runtime/metrics.lk](deploy/runtime/metrics.lk)
- [deploy/runtime/spreadsheets/community_solar.xlsx](deploy/runtime/spreadsheets/community_solar.xlsx)
- [deploy/runtime/spreadsheets/host_developer.xlsx](deploy/runtime/spreadsheets/host_developer.xlsx)
- [deploy/runtime/spreadsheets/merchant_plant.xlsx](deploy/runtime/spreadsheets/merchant_plant.xlsx)
- [deploy/runtime/spreadsheets/partnership_flip.xlsx](deploy/runtime/spreadsheets/partnership_flip.xlsx)
- [deploy/runtime/spreadsheets/residential_commercial.xlsx](deploy/runtime/spreadsheets/residential_commercial.xlsx)
- [deploy/runtime/spreadsheets/sale_leaseback.xlsx](deploy/runtime/spreadsheets/sale_leaseback.xlsx)
- [deploy/runtime/spreadsheets/single_owner.xlsx](deploy/runtime/spreadsheets/single_owner.xlsx)
- [deploy/runtime/startup.lk](deploy/runtime/startup.lk)
- [deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json](deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json)
- [deploy/runtime/ui/Financial Cost of Financing Single Owner.json](deploy/runtime/ui/Financial Cost of Financing Single Owner.json)
- [src/lossdiag.cpp](src/lossdiag.cpp)
- [src/lossdiag.h](src/lossdiag.h)

</details>



This page documents the configuration system in SAM and how it establishes the connection between renewable energy technology models and financial models. It explains how SAM defines available technology and financing combinations, sets up financial calculations, and generates financial metrics and reports.

For information about specific financial models and calculations, see [Financial Metrics and Cash Flow](#3.2). For details on technology models and their parameters, see [Core System Components](#2).

## Configuration System Overview

SAM uses a flexible configuration system to connect technology models (like PV, wind, etc.) with compatible financial models (like Residential, Commercial, Single Owner, etc.). This enables modular design where technology models can be paired with appropriate financial models.

The following diagram illustrates the high-level organization of SAM's configuration system:

```mermaid
graph TD
    subgraph "Configuration Management"
        startup["startup.lk Script"]
        addconfig["addconfig() Function"]
        configopt["configopt() Function"]
        
        startup --> addconfig
        startup --> configopt
        
        addconfig --> |"Defines Valid\nCombinations"| TechFinCombo["Technology-Finance Configurations"]
        configopt --> |"Sets Properties"| TechOptions["Technology Options"]
        configopt --> |"Sets Properties"| FinOptions["Financing Options"]
        
        TechOptions --> TechMenu["Technology Menu Tree"]
        FinOptions --> FinMenu["Financing Menu Tree"]
        
        TechFinCombo --> |"Restricts Choices"| ValidCombos["Valid Combinations"]
    end
    
    subgraph "Simulation and UI"
        Case["Case Object"]
        InputPages["Input Pages"]
        SimEngine["Simulation Engine"]
        Results["Results"]
        
        ValidCombos --> |"Configures"| Case
        Case --> InputPages
        Case --> SimEngine
        SimEngine --> Results
    end
    
    subgraph "Financial Processing"
        Metrics["metrics.lk"]
        CashFlow["cashflow.lk"]
        Spreadsheets["Financial Spreadsheets"]
        LossDiagram["lossdiag.lk"]
        AutoGraphs["autographs.lk"]
        
        Case --> Metrics
        Case --> CashFlow
        Case --> Spreadsheets
        Results --> LossDiagram
        Results --> AutoGraphs
    end
```

Sources: [deploy/runtime/startup.lk:1-151](), [deploy/runtime/metrics.lk:1-20](), [deploy/runtime/cashflow.lk:1-30]()

## Technology and Financing Configuration Definitions

The core of SAM's configuration system resides in the `startup.lk` script, which defines all valid technology and financing model combinations.

### Technology-Finance Combinations

SAM uses the `addconfig()` function to define which technology models can be paired with which financial models. Each technology can support multiple financing options.

```mermaid
classDiagram
    class TechnologyModel {
        +String name
        +String[] financingOptions
        +String treeParent
        +String longName
        +String shortName
        +String description
    }
    
    class FinancingModel {
        +String name
        +String treeParent
        +String longName
        +String shortName
        +String description
    }
    
    class ConfigSystem {
        +addconfig(techName, finOptions[])
        +configopt(name, properties{})
    }
    
    ConfigSystem --> TechnologyModel : creates
    ConfigSystem --> FinancingModel : creates
    TechnologyModel "1" --> "*" FinancingModel : supports
```

Example of how technologies and financing options are defined:

```
addconfig('Flat Plate PV', ['Residential', 'Commercial', 'Third Party', 'Host Developer', 'Single Owner', 'Merchant Plant', 'Leveraged Partnership Flip', 'All Equity Partnership Flip', 'Sale Leaseback', 'LCOE Calculator', 'None']);
configopt('Flat Plate PV', { 'tree_parent'='Photovoltaic', 'long_name'='Detailed PV Model', 'short_name'='Photovoltaic', 'description'='Photovoltaic system using detailed photovoltaic model with separate module and inverter component models' });
```

Sources: [deploy/runtime/startup.lk:7-15](), [deploy/runtime/startup.lk:64-70]()

### Technology Configuration Tree

Technologies are organized into groups using the `tree_parent` property:

```mermaid
graph TD
    Root["Technologies"] --> PV["Photovoltaic"]
    Root --> Storage["Energy Storage"]
    Root --> Hybrid["Hybrid"]
    Root --> CSP["Concentrating Solar Power"]
    Root --> IPH["Industrial Process Heat"]
    Root --> Marine["Marine Energy"]
    Root --> Wind["Wind"]
    Root --> FuelCell["Fuel Cell - PV - Battery"]
    Root --> Geo["Geothermal"]
    Root --> SWH["Solar Water Heating"]
    Root --> Biomass["Biomass Combustion"]
    Root --> Custom["Custom Generation Profile"]
    
    PV --> FlatPlatePV["Flat Plate PV"]
    PV --> PVWatts["PVWatts"]
    PV --> HCPV["High-X Concentrating PV"]
    
    Storage --> PVBatt["PV Battery"]
    Storage --> PVWattsBatt["PVWatts Battery"]
    Storage --> CustomBatt["Custom Generation Battery"]
    Storage --> Standalone["Standalone Battery"]
    Storage --> ETES["ETES"]
    Storage --> PTES["PTES"]
    
    CSP --> PT["Physical Trough"]
    CSP --> ET["Empirical Trough"]
    CSP --> MSPT["MSPT"]
    CSP --> MSLF["MSLF"]
    CSP --> DSLF["DSLF"]
    CSP --> GenCSP["Generic CSP System"]
```

Sources: [deploy/runtime/startup.lk:65](), [deploy/runtime/startup.lk:68-107]()

### Financial Model Tree

Financial models are organized into groups:

```mermaid
graph TD
    Root["Financial Models"] --> Distributed["DISTRIBUTED"]
    Root --> PPA["PPA"]
    Root --> Merchant["Merchant Plant"]
    Root --> Community["Community Solar"]
    Root --> LCOE["LCOE Calculator"]
    Root --> None["No Financial Model"]
    
    Distributed --> Residential["Residential"]
    Distributed --> Commercial["Commercial"]
    Distributed --> TPO["Third Party"]
    Distributed --> HostDev["Host Developer"]
    
    PPA --> SingleOwner["Single Owner"]
    PPA --> LevPartnership["Leveraged Partnership Flip"]
    PPA --> AllEqPartnership["All Equity Partnership Flip"]
    PPA --> SaleLeaseback["Sale Leaseback"]
```

Sources: [deploy/runtime/startup.lk:109-121]()

## Financial Models System

SAM offers multiple financial models that serve different project types and ownership structures. Each financial model has its own calculation logic, metrics, and cash flow structure.

### Financial Model Categories

SAM financial models fall into several major categories:

1. **Behind-the-Meter (BTM) Models**
   - Residential
   - Commercial
   - Third Party
   - Host Developer

2. **Front-of-Meter (FOM) Models**
   - Single Owner
   - Partnership Flip (Leveraged or All Equity)
   - Sale Leaseback
   - Merchant Plant
   - Community Solar

3. **Simplified Models**
   - LCOE Calculator
   - None (performance only)

Each model has specific input pages, metrics, and output calculations:

```mermaid
graph TD
    subgraph "Financial Model Setup"
        StartupLK["startup.lk"] --> ModelDef["Model Definitions"]
        StartupLK --> PageSetup["Input Page Setup"]
        ModelDef --> BTM["Behind-the-Meter Models"]
        ModelDef --> FOM["Front-of-Meter Models"]
        ModelDef --> Simplified["Simplified Models"]
        
        BTM --> |"setup_residential_pages()"| ResPgs["Residential Pages"]
        BTM --> |"setup_commercial_pages()"| ComPgs["Commercial Pages"]
        BTM --> |"setup_thirdparty_pages()"| TPOPgs["Third Party Pages"]
        BTM --> |"setup_host_developer_pages()"| HDPgs["Host Developer Pages"]
        
        FOM --> |"setup_single_owner_pages()"| SOPgs["Single Owner Pages"]
        FOM --> |"setup_partnership_pages()"| PFPgs["Partnership Flip Pages"]
        FOM --> |"setup_sale_leaseback_pages()"| SLBPgs["Sale Leaseback Pages"]
        FOM --> |"setup_merchant_pages()"| MPPgs["Merchant Plant Pages"]
        FOM --> |"setup_community_solar_pages()"| CSPgs["Community Solar Pages"]
        
        Simplified --> |"setup_lcoefcr_pages()"| LCOEPgs["LCOE Calculator Pages"]
    end
    
    subgraph "Financial Calculations"
        MetricsLK["metrics.lk"] --> MetricDefs["Metric Definitions"]
        MetricDefs --> |"rescom_metrics()"| ResComMetrics["Residential/Commercial Metrics"]
        MetricDefs --> |"third_party_metrics()"| TPOMetrics["Third Party Metrics"]
        MetricDefs --> |"host_developer_metrics()"| HDMetrics["Host Developer Metrics"]
        MetricDefs --> |"so_metrics()"| SOMetrics["Single Owner Metrics"]
        MetricDefs --> |"lpf_metrics()"| LPFMetrics["Leveraged Flip Metrics"]
        MetricDefs --> |"aepf_metrics()"| AEPFMetrics["All Equity Flip Metrics"]
        MetricDefs --> |"sl_metrics()"| SLBMetrics["Sale Leaseback Metrics"]
        MetricDefs --> |"mp_metrics()"| MPMetrics["Merchant Plant Metrics"]
        MetricDefs --> |"cs_metrics()"| CSMetrics["Community Solar Metrics"]
        MetricDefs --> |"lcoefcr_metrics()"| LCOEMetrics["LCOE Calculator Metrics"]
    end
    
    subgraph "Cash Flow Reporting"
        CashflowLK["cashflow.lk"] --> CFDefs["Cash Flow Definitions"]
        CFDefs --> |"cf_revenue()"| Revenue["Revenue Section"]
        CFDefs --> |"cf_operating_expenses()"| OpEx["Operating Expenses Section"]
        CFDefs --> |"cf_debt_repayment()"| Debt["Debt Repayment Section"]
        CFDefs --> |"cf_incentives()"| Incentives["Incentives Section"]
        CFDefs --> |"cf_income_tax_savings()"| TaxSavings["Tax Savings Section"]
        CFDefs --> |"cf_after_tax_cash_flow()"| ATCF["After-Tax Cash Flow Section"]
    end
```

Sources: [deploy/runtime/startup.lk:323-496](), [deploy/runtime/metrics.lk:11-253](), [deploy/runtime/cashflow.lk:117-729]()

### Financial Input Pages and Setup

Each financial model has a dedicated setup function in `startup.lk` that defines which input pages should be displayed. For example, the Residential model setup:

```
function setup_residential_pages( mode )
{
  setting( { 'analysis_period_var'='cf_length' } );
  addpage( [[ 'Financial Debt Residential',
              'Financial Analysis Parameters',
              'Financial Tax and Insurance Rates',
              'Financial Salvage Value' ]],
           { 'sidebar'='Financial Parameters', 'help'='fin_residential'} );
  addpage( [[ 'Financial DSIRE Download',
              { 'name'='Financial Tax Credits','caption'='Tax Credits','collapsible'=true,'collapsible_var'='show_tax_credits', 'collapsed_by_default'=false },
              { 'name'='Financial Cash Incentives','caption'='Direct Cash Incentives','collapsible'=true,'collapsible_var'='show_cash_incentives', 'collapsed_by_default'=false } ]],
           { 'sidebar'='Incentives','help'='incentives' } );
  setup_utility_rate();
  setup_elec_load_page( mode );
}
```

Sources: [deploy/runtime/startup.lk:323-338]()

## Financial Metrics and Reporting System

SAM defines financial metrics and reporting differently for each financial model, providing appropriate outputs based on the project type and financing structure.

### Financial Metrics Definition

The `metrics.lk` script defines which financial metrics to display for each model type:

```mermaid
flowchart TD
    subgraph "Financial Model Selection"
        Financing{{"financing()"}}
        Financing --> |"Residential/Commercial"| ResComMetrics["rescom_metrics()"]
        Financing --> |"Third Party"| TPOMetrics["third_party_metrics()"]
        Financing --> |"Host Developer"| HDMetrics["host_developer_metrics()"]
        Financing --> |"Single Owner"| SOMetrics["so_metrics()"]
        Financing --> |"Merchant Plant"| MPMetrics["mp_metrics()"]
        Financing --> |"Partnership Flip"| PFMetrics["lpf_metrics()/aepf_metrics()"]
        Financing --> |"Sale Leaseback"| SLBMetrics["sl_metrics()"]
        Financing --> |"Community Solar"| CSMetrics["cs_metrics()"]
        Financing --> |"LCOE Calculator"| LCOEMetrics["lcoefcr_metrics()"]
    end
    
    subgraph "Metric Definition System"
        metric["metric() Function"]
        metric_table["metric_table() Function"]
        metric_row["metric_row() Function"]
        
        ResComMetrics --> metric
        TPOMetrics --> metric
        HDMetrics --> metric_table
        HDMetrics --> metric_row
        SOMetrics --> metric
        MPMetrics --> metric
        PFMetrics --> metric
        SLBMetrics --> metric
        CSMetrics --> metric_table
        CSMetrics --> metric_row
        LCOEMetrics --> metric
    end
    
    subgraph "Metric Examples"
        lcoe["LCOE: Levelized Cost of Energy"]
        npv["NPV: Net Present Value"]
        payback["Payback Period"]
        irr["IRR: Internal Rate of Return"]
        dscr["DSCR: Debt Service Coverage Ratio"]
        
        metric --> lcoe
        metric --> npv
        metric --> payback
        metric --> irr
        metric --> dscr
    end
```

Sources: [deploy/runtime/metrics.lk:11-253]()

### Cash Flow Reporting

The `cashflow.lk` script defines how financial cash flows are organized and displayed:

```mermaid
flowchart TD
    subgraph "Cash Flow Organization"
        direction TB
        CFMain["Cash Flow Report"]
        
        CFMain --> Energy["Energy Production"]
        CFMain --> Revenue["Revenue"]
        CFMain --> OpEx["Operating Expenses"]
        CFMain --> EBITDA["EBITDA"]
        CFMain --> Debt["Debt Service"]
        CFMain --> Taxes["Income Taxes"]
        CFMain --> ATCF["After-Tax Cash Flow"]
        
        Energy --> |"cf_production()"| EnergyCalc["Energy Calculation"]
        Revenue --> |"cf_revenue()"| RevenueCalc["Revenue Calculation"]
        OpEx --> |"cf_operating_expenses()"| OpExCalc["OpEx Calculation"]
        EBITDA --> |"cf_earnings()"| EBITDACalc["EBITDA Calculation"]
        Debt --> |"cf_debt_repayment()"| DebtCalc["Debt Calculation"]
        Taxes --> |"cf_income_tax_savings()"| TaxCalc["Tax Calculation"]
        ATCF --> |"cf_after_tax_cash_flow()"| ATCFCalc["ATCF Calculation"]
    end
    
    subgraph "Cash Flow Display Functions"
        cfline["cfline() Function"]
        cfline_order{{"Order of cfline() calls"}}
        
        EnergyCalc --> cfline
        RevenueCalc --> cfline
        OpExCalc --> cfline
        EBITDACalc --> cfline
        DebtCalc --> cfline
        TaxCalc --> cfline
        ATCFCalc --> cfline
        
        cfline --> cfline_order
    end
```

Sources: [deploy/runtime/cashflow.lk:117-729](), [deploy/runtime/cashflow.lk:1-45]()

### Financial Model Excel Spreadsheets

The core financial calculations for each financial model are contained in Excel spreadsheets that are integrated into SAM:

1. **Residential/Commercial**: [deploy/runtime/spreadsheets/residential_commercial.xlsx]()
2. **Single Owner**: [deploy/runtime/spreadsheets/single_owner.xlsx]()
3. **Host Developer**: [deploy/runtime/spreadsheets/host_developer.xlsx]()
4. **Partnership Flip**: [deploy/runtime/spreadsheets/partnership_flip.xlsx]()
5. **Sale Leaseback**: [deploy/runtime/spreadsheets/sale_leaseback.xlsx]()
6. **Community Solar**: [deploy/runtime/spreadsheets/community_solar.xlsx]()
7. **Merchant Plant**: [deploy/runtime/spreadsheets/merchant_plant.xlsx]()

Sources: [deploy/runtime/spreadsheets/residential_commercial.xlsx](), [deploy/runtime/spreadsheets/single_owner.xlsx](), [deploy/runtime/spreadsheets/host_developer.xlsx](), [deploy/runtime/spreadsheets/partnership_flip.xlsx](), [deploy/runtime/spreadsheets/sale_leaseback.xlsx](), [deploy/runtime/spreadsheets/community_solar.xlsx](), [deploy/runtime/spreadsheets/merchant_plant.xlsx]()

## Financial Model Visualization System

SAM includes automated visualization systems for financial results.

### Automatic Graphs

The `autographs.lk` script defines standard graphs to be displayed for each technology and financing combination:

```mermaid
flowchart LR
    subgraph "Graph Definition System"
        autographs["autographs{} Dictionary"]
        tech_fin["Technology + Financing Key"]
        define["define() Function"]
        agraph["agraph() Function"]
        
        autographs --> tech_fin
        tech_fin --> define
        define --> agraph
    end
    
    subgraph "Graph Categories"
        base["base_technology_graphs()"]
        heatmap["heatmap_graphs()"]
        financial["Financial Graphs"]
        
        financial --> rescom["rescom_financial_graphs()"]
        financial --> tpo["third_party_graphs()"]
        financial --> hostdev["host_developer_graphs()"]
        financial --> ppa["ppa_financial_graphs()"]
        financial --> partnership["ppa_partnership_graphs()"]
        financial --> salelease["ppa_sale_leaseback_graphs()"]
        
        agraph --> base
        agraph --> heatmap
        agraph --> financial
    end
    
    subgraph "Graph Examples"
        monthly["Monthly Energy"]
        cashflow["After-Tax Cash Flow"]
        lcoe["LCOE"]
        npv["NPV"]
        
        base --> monthly
        financial --> cashflow
        financial --> lcoe
        financial --> npv
    end
```

Sources: [deploy/runtime/autographs.lk:1-73](), [deploy/runtime/autographs.lk:155-307]()

### Loss Diagrams

The `lossdiag.lk` script defines loss diagrams for different technology types:

```mermaid
flowchart LR
    subgraph "Loss Diagram Definition"
        loss_diagram["loss_diagram{} Dictionary"]
        tech["Technology Key"]
        define["define() Function"]
        new_baseline["new_baseline() Function"]
        add_loss_term["add_loss_term() Function"]
        add_gain_term["add_gain_term() Function"]
        
        loss_diagram --> tech
        tech --> define
        define --> new_baseline
        define --> add_loss_term
        define --> add_gain_term
    end
    
    subgraph "Loss Categories"
        irradiance["Irradiance Losses"]
        dc["DC Losses"]
        ac["AC Losses"]
        grid["Grid Losses"]
        
        new_baseline --> irradiance
        irradiance --> dc
        dc --> ac
        ac --> grid
    end
    
    subgraph "Loss Diagram Display"
        LossDiagObj["LossDiagramObject Class"]
        SetupFromCase["SetupFromCase() Method"]
        RenderDiagram["Render() Method"]
        
        loss_diagram --> LossDiagObj
        LossDiagObj --> SetupFromCase
        LossDiagObj --> RenderDiagram
    end
```

Sources: [deploy/runtime/lossdiag.lk:1-154](), [src/lossdiag.cpp:49-86]()

## Integration with SAM's Core Architecture

The configuration and financial models system integrates with SAM's overall architecture as follows:

```mermaid
graph TD
    subgraph "User Interface Layer"
        MainWindow["MainWindow"]
        CaseWindow["CaseWindow"]
        CaseTab["CaseTabWindow"]
        ConfigSelector["Configuration Selector"]
        InputPages["Input Pages"]
        ResultsViewer["Results Viewer"]
    end
    
    subgraph "Core Configuration & Financial System"
        StartupLK["startup.lk"]
        ConfigDef["Configuration Definitions"]
        FinModels["Financial Models"]
        MetricsLK["metrics.lk"]
        CashflowLK["cashflow.lk"]
        SpreadSheets["Financial Spreadsheets"]
    end
    
    subgraph "Simulation and Results"
        Case["Case Object"]
        VarTable["Variable Tables"]
        Simulation["Simulation"]
        Results["Results Data"]
        LossDiagram["Loss Diagrams"]
        Graphs["Auto Graphs"]
    end
    
    MainWindow --> CaseWindow
    CaseWindow --> CaseTab
    CaseTab --> ConfigSelector
    CaseTab --> InputPages
    CaseTab --> ResultsViewer
    
    StartupLK --> ConfigDef
    ConfigDef --> ConfigSelector
    ConfigDef --> FinModels
    FinModels --> MetricsLK
    FinModels --> CashflowLK
    FinModels --> SpreadSheets
    
    ConfigSelector --> Case
    InputPages --> VarTable
    VarTable --> Case
    Case --> Simulation
    Simulation --> Results
    Results --> ResultsViewer
    Results --> LossDiagram
    Results --> Graphs
    
    MetricsLK --> ResultsViewer
    CashflowLK --> ResultsViewer
    SpreadSheets --> Results
```

Sources: [deploy/runtime/startup.lk:1-20](), [deploy/runtime/metrics.lk:1-15](), [deploy/runtime/cashflow.lk:1-15](), [deploy/runtime/autographs.lk:1-15](), [deploy/runtime/lossdiag.lk:1-15]()

---

# Page: Technology and Financing Configurations

# Technology and Financing Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Sandia/COPYRIGHT.txt](Sandia/COPYRIGHT.txt)
- [Sandia/LICENSE.txt](Sandia/LICENSE.txt)
- [deploy/runtime/autographs.lk](deploy/runtime/autographs.lk)
- [deploy/runtime/cashflow.lk](deploy/runtime/cashflow.lk)
- [deploy/runtime/lossdiag.lk](deploy/runtime/lossdiag.lk)
- [deploy/runtime/metrics.lk](deploy/runtime/metrics.lk)
- [deploy/runtime/spreadsheets/community_solar.xlsx](deploy/runtime/spreadsheets/community_solar.xlsx)
- [deploy/runtime/spreadsheets/host_developer.xlsx](deploy/runtime/spreadsheets/host_developer.xlsx)
- [deploy/runtime/spreadsheets/merchant_plant.xlsx](deploy/runtime/spreadsheets/merchant_plant.xlsx)
- [deploy/runtime/spreadsheets/partnership_flip.xlsx](deploy/runtime/spreadsheets/partnership_flip.xlsx)
- [deploy/runtime/spreadsheets/residential_commercial.xlsx](deploy/runtime/spreadsheets/residential_commercial.xlsx)
- [deploy/runtime/spreadsheets/sale_leaseback.xlsx](deploy/runtime/spreadsheets/sale_leaseback.xlsx)
- [deploy/runtime/spreadsheets/single_owner.xlsx](deploy/runtime/spreadsheets/single_owner.xlsx)
- [deploy/runtime/startup.lk](deploy/runtime/startup.lk)
- [deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json](deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json)
- [deploy/runtime/ui/Financial Cost of Financing Single Owner.json](deploy/runtime/ui/Financial Cost of Financing Single Owner.json)
- [deploy/test_script_ow.lk](deploy/test_script_ow.lk)
- [src/lossdiag.cpp](src/lossdiag.cpp)
- [src/lossdiag.h](src/lossdiag.h)
- [test_results_linux64.csv](test_results_linux64.csv)
- [test_results_osx64.csv](test_results_osx64.csv)
- [test_results_win64.csv](test_results_win64.csv)

</details>



This page documents how different renewable energy technologies and financial models are defined and configured in SAM. It covers the configuration system architecture, how technology and financing options are organized, and how they're combined to create the simulation scenarios available in SAM. For information about how these configurations are used in simulations, see [Case and Simulation](#2.1). For details on financial metrics and cash flow calculations, see [Financial Metrics and Cash Flow](#3.2).

## Configuration System Architecture

SAM's configuration system allows it to model a diverse range of renewable energy systems and financial arrangements using a unified core codebase. The system is built around technology-financing pairs, where each pair represents a specific type of renewable energy system (e.g., PV, wind, CSP) combined with a specific financing arrangement (e.g., residential, commercial, PPA).

### Configuration Definition Flow

**Configuration Architecture**
```mermaid
graph TB
    StartupLK["startup.lk Script"] -->|defines| AddConfig["addconfig() Function"]
    StartupLK -->|defines| ConfigOpt["configopt() Function"]
    AddConfig -->|creates| TechFinPairs["Technology-Financing Pairs"]
    ConfigOpt -->|configures| TechDetails["Technology Details<br>(name, description, group)"]
    ConfigOpt -->|configures| FinDetails["Financing Details<br>(name, description, group)"]
    ConfigOpt -->|orders| TechGroups["Technology Group Hierarchy"]
    ConfigOpt -->|orders| FinGroups["Financing Group Hierarchy"]
    TechDetails -->|associated with| TechFinPairs
    FinDetails -->|associated with| TechFinPairs
    TechFinPairs -->|determines| PageSetup["Input Page Setup Functions<br>(e.g., setup_residential_pages())"]
    TechFinPairs -->|determines| SimModules["Simulation Module Selection"]
    TechFinPairs -->|determines| FinCalcs["Financial Calculation Selection<br>(in metrics.lk and cashflow.lk)"]
    PageSetup -->|creates| InputPages["Input Pages in UI"]
    SimModules -->|drives| Simulation["Simulation Execution"]
    FinCalcs -->|produces| Results["Financial Results & Reports"]
```

Sources: [deploy/runtime/startup.lk:1-122]()

### Key Configuration Functions

The configuration system is primarily driven by two key functions:

1. `addconfig(technology, financing_array)`: Defines a technology and specifies which financing options can be used with it.
2. `configopt(name, options)`: Sets additional properties for a technology or financing option, such as its display name, description, and which group it belongs to.

These functions are defined in `startup.lk` and are used to configure all available technology and financing options in SAM.

Sources: [deploy/runtime/startup.lk:14-61](), [deploy/runtime/startup.lk:65-121]()

## Technology Configurations

Technologies in SAM represent different types of renewable energy systems, such as photovoltaic systems, wind power systems, and concentrating solar power systems. Each technology has specific input parameters, simulation algorithms, and output calculations.

### Technology Definition

Technologies are defined using the `addconfig()` function, which specifies the technology name and an array of compatible financing options:

```javascript
// Example: Define Flat Plate PV technology with compatible financing options
addconfig( 'Flat Plate PV', ['Residential', 'Commercial', 'Third Party', 'Host Developer', 
  'Single Owner', 'Merchant Plant', 'Leveraged Partnership Flip', 
  'All Equity Partnership Flip', 'Sale Leaseback', 'LCOE Calculator', 'None'] );
```

Additional properties for each technology are set using the `configopt()` function:

```javascript
// Example: Set properties for Flat Plate PV technology
configopt( 'Flat Plate PV', { 'tree_parent'='Photovoltaic', 
  'long_name'='Detailed PV Model', 
  'short_name'='Photovoltaic', 
  'description'='Photovoltaic system using detailed photovoltaic model with separate module and inverter component models' } );
```

Sources: [deploy/runtime/startup.lk:14-61](), [deploy/runtime/startup.lk:68-86]()

### Technology Groups

Technologies are organized into groups for better categorization in the user interface. The order and names of these groups are defined using the `configopt()` function with the "TechnologyTreeOrder" option:

```javascript
// Define technology group order and names
configopt("TechnologyTreeOrder", {'description' = 'Photovoltaic,Energy Storage,Hybrid,Concentrating Solar Power,Industrial Process Heat,Marine Energy,Wind,Fuel Cell - PV - Battery, Geothermal, Solar Water Heating, Biomass Combustion, Custom Generation Profile'});
```

Each technology is assigned to a group using the 'tree_parent' parameter in its `configopt()` call.

Sources: [deploy/runtime/startup.lk:65](), [deploy/runtime/startup.lk:68-105]()

### Technology Group Hierarchy

**Technology Group Hierarchy**
```mermaid
graph TB
    subgraph "Technology Group Hierarchy"
        TechGroups["Technology Groups<br>(defined via TechnologyTreeOrder)"] -->|contains| PV["Photovoltaic"]
        TechGroups -->|contains| Storage["Energy Storage"]
        TechGroups -->|contains| Hybrid["Hybrid"]
        TechGroups -->|contains| CSP["Concentrating Solar Power"]
        TechGroups -->|contains| IPH["Industrial Process Heat"]
        TechGroups -->|contains| Marine["Marine Energy"]
        TechGroups -->|contains| Wind["Wind"]
        TechGroups -->|contains| FC["Fuel Cell - PV - Battery"]
        TechGroups -->|contains| Geo["Geothermal"]
        TechGroups -->|contains| SWH["Solar Water Heating"]
        TechGroups -->|contains| Biomass["Biomass Combustion"]
        TechGroups -->|contains| Custom["Custom Generation Profile"]
    end
    
    PV -->|technology| FlatPlatePV["Flat Plate PV"]
    PV -->|technology| PVWatts["PVWatts"]
    PV -->|technology| HCPV["High-X Concentrating PV"]
    
    Storage -->|technology| PVBattery["PV Battery"]
    Storage -->|technology| PVWattsBattery["PVWatts Battery"]
    Storage -->|technology| CustomGenBattery["Custom Generation Battery"]
    Storage -->|technology| StandaloneBattery["Standalone Battery"]
    Storage -->|technology| ETES["ETES"]
    Storage -->|technology| PTES["PTES"]
    
    CSP -->|technology| PhysicalTrough["Physical Trough"]
    CSP -->|technology| EmpiricalTrough["Empirical Trough"]
    CSP -->|technology| MSPT["MSPT"]
    CSP -->|technology| MSLF["MSLF"]
    CSP -->|technology| DSLF["DSLF"]
    CSP -->|technology| GenericCSP["Generic CSP System"]
```

Sources: [deploy/runtime/startup.lk:65-105](), [test_results_win64.csv:1-93]()

## Financing Configurations

Financing options in SAM represent different financial arrangements for renewable energy projects, such as residential, commercial, power purchase agreements (PPAs), etc. Each financing option has specific cash flow calculations, financial metrics, and output reports.

### Financing Definition

Financing options are defined implicitly when they are included in the array of compatible financing options for a technology in an `addconfig()` call. Properties for each financing option are set using the `configopt()` function:

```javascript
// Example: Set properties for Residential financing option
configopt( 'Residential', { 'tree_parent'='DISTRIBUTED', 
  'long_name'='Residential Owner', 
  'short_name'='Residential', 
  'description'='Renewable energy system displaces residential home electric load' } );
```

Sources: [deploy/runtime/startup.lk:110-121]()

### Financing Groups

Financing options are organized into groups for better categorization. Each financing option is assigned to a group using the 'tree_parent' parameter in its `configopt()` call.

**Financing Group Hierarchy**
```mermaid
graph TB
    subgraph "Financing Group Hierarchy"
        FinGroups["Financing Groups"] -->|contains| Distributed["DISTRIBUTED"]
        FinGroups -->|contains| PPA["PPA"]
        FinGroups -->|contains| Standalone["Standalone Options"]
    end
    
    Distributed -->|financing option| Residential["Residential"]
    Distributed -->|financing option| Commercial["Commercial"]
    Distributed -->|financing option| ThirdParty["Third Party"]
    Distributed -->|financing option| HostDeveloper["Host Developer"]
    
    PPA -->|financing option| SingleOwner["Single Owner"]
    PPA -->|financing option| LeveragedFlip["Leveraged Partnership Flip"]
    PPA -->|financing option| AllEquityFlip["All Equity Partnership Flip"]
    PPA -->|financing option| SaleLeaseback["Sale Leaseback"]
    
    Standalone -->|financing option| MerchantPlant["Merchant Plant"]
    Standalone -->|financing option| CommunitySolar["Community Solar"]
    Standalone -->|financing option| LCOECalculator["LCOE Calculator"]
    Standalone -->|financing option| None["None"]
```

Sources: [deploy/runtime/startup.lk:110-121](), [test_results_win64.csv:1-93]()

## Configuration Implementation Details

### Input Page Setup

For each technology-financing combination, specific input pages are added to the SAM interface using setup functions defined in `startup.lk`. These functions are called based on the selected configuration:

```javascript
// Example: Setup function for residential financing
function setup_residential_pages( mode )
{
  setting( { 'analysis_period_var'='cf_length' } );
  addpage( [[ 'Financial Debt Residential',
              'Financial Analysis Parameters',
              'Financial Tax and Insurance Rates',
              'Financial Salvage Value' ]],
           { 'sidebar'='Financial Parameters', 'help'='fin_residential'} );
  // ... more pages
}
```

Different setup functions are defined for different financing options:
- `setup_residential_pages()` for Residential financing
- `setup_commercial_pages()` for Commercial financing
- `setup_thirdparty_pages()` for Third Party financing
- `setup_host_developer_pages()` for Host Developer financing
- `setup_single_owner_pages()` for Single Owner financing
- And other specialized setup functions for additional financing options

Sources: [deploy/runtime/startup.lk:324-450]()

### Financial Metrics and Reporting

Financial metrics are defined for each financing option in `metrics.lk`. These functions define which metrics are calculated and displayed for each financing option:

```javascript
// Example: Metrics for residential/commercial financing
function rescom_metrics()
{
  metric( 'lcoe_nom',{'label'='LCOE Levelized cost of energy nominal', 'post'=' \u00A2/kWh', 'mode'='f', 'deci'='2' } );
  metric( 'lcoe_real',{'label'='LCOE Levelized cost of energy real', 'post'=' \u00A2/kWh', 'mode'='f', 'deci'='2' } );
  // ... more metrics
}
```

Different metric functions are defined for different financing options:
- `rescom_metrics()` for Residential and Commercial financing
- `third_party_metrics()` for Third Party financing
- `host_developer_metrics()` for Host Developer financing
- `so_metrics()` for Single Owner financing
- `mp_metrics()` for Merchant Plant financing
- `aepf_metrics()` for All Equity Partnership Flip financing
- `lpf_metrics()` for Leveraged Partnership Flip financing
- `sl_metrics()` for Sale Leaseback financing
- `cs_metrics()` for Community Solar financing

Sources: [deploy/runtime/metrics.lk:11-254]()

### Cash Flow Reports

Cash flow reports are defined for each financing option in `cashflow.lk`. These functions define how cash flows are calculated and displayed for each financing option:

```javascript
// Example: Cash flow savings for residential/commercial financing
function cf_savings()
{
  tech = technology();
  fin = financing();
  cfline( 'SAVINGS', -1 );
  cfline( 'utility_bill_wo_sys', 0);
  cfline('minus:', -1, 0);
  cfline( 'utility_bill_w_sys', 0);
  cfline('equals:', -1, 0);
  // ... more cash flow lines
}
```

Cash flow reports typically include sections for:
- Production (energy generation)
- Savings (for distributed financing options)
- Revenue (for PPA financing options)
- Operating expenses
- Debt repayment (where applicable)
- Tax incentives and credits
- After-tax cash flow

Sources: [deploy/runtime/cashflow.lk:167-214](), [deploy/runtime/cashflow.lk:216-285]()

### Loss Diagrams

For applicable technologies, loss diagrams are defined in `lossdiag.lk`. These diagrams visually represent the energy losses in the system:

```javascript
// Example: Loss diagram for Flat Plate PV
loss_diagram{'Flat Plate PV'} = define() {
  new_baseline( 'annual_glob_horiz_rad', 'Global horizontal irradiance (kWh/m2)' );
  new_baseline( 'annual_poa_nom', 'Nominal POA irradiance (kWh)' );
  add_loss_term( 'annual_poa_shading_loss_percent', 'Shading' );
  // ... more loss terms
};
```

Sources: [deploy/runtime/lossdiag.lk:1-72]()

### Graph Definitions

The automatic graphs displayed for each technology-financing combination are defined in `autographs.lk`. These definitions specify which variables to plot and how to format the graphs:

```javascript
// Example: Graphs for residential/commercial financing
function rescom_financial_graphs()
{
  agraph( 'monthly_energy,year1_monthly_load', 'Monthly AC Energy and Load in Year 1', '', 'kWh', -1, true, true, 'bottom' );
  agraph( 'cf_after_tax_cash_flow', 'After Tax Cash Flow- System Lifetime', '', '$' );
  agraph( 'cf_energy_net', 'Electricity Net Generation', 'Year', 'kWh', -1, true, false, 'bottom' );
}
```

Sources: [deploy/runtime/autographs.lk:56-73]()

## Technology-Financing Compatibility Matrix

Not all financing options are compatible with all technologies. The compatibility is defined in the `addconfig()` calls in `startup.lk`. The table below shows a subset of these compatibilities:

| Technology | Residential | Commercial | Single Owner | Merchant Plant | LCOE Calculator | None |
|------------|:----------:|:----------:|:------------:|:--------------:|:---------------:|:----:|
| Flat Plate PV | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| PVWatts | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Wind Power | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MSPT | - | - | ✓ | ✓ | - | ✓ |
| Physical Trough | - | ✓ | ✓ | ✓ | ✓ | ✓ |
| Geothermal Power | - | - | ✓ | ✓ | ✓ | ✓ |
| Solar Water Heating | ✓ | ✓ | - | - | ✓ | ✓ |
| Standalone Battery | ✓ | ✓ | ✓ | ✓ | - | - |

Sources: [deploy/runtime/startup.lk:14-61](), [test_results_win64.csv:1-93]()

## Configuration System Workflow

The following diagram illustrates how the configuration system processes a technology-financing selection to set up the appropriate input pages and calculation methods:

```mermaid
sequenceDiagram
    participant User
    participant Main as Main Interface
    participant Config as Configuration System
    participant UI as Input Pages
    participant Sim as Simulation Engine
    participant Results as Results System

    User->>Main: Selects technology
    Main->>Config: Request compatible financing options
    Config->>Main: Return list of compatible financing options
    User->>Main: Selects financing option
    Main->>Config: Request configuration setup
    Config->>UI: Setup appropriate input pages
    Config->>Sim: Configure simulation parameters
    Config->>Results: Setup metrics and cash flow reports
    User->>UI: Inputs parameters
    UI->>Sim: Pass input parameters
    Sim->>Results: Run simulation and pass results
    Results->>Main: Display formatted results
    Main->>User: Show simulation results
```

Sources: [deploy/runtime/startup.lk:1-122](), [deploy/runtime/metrics.lk:1-254](), [deploy/runtime/cashflow.lk:1-214]()

## Conclusion

The technology and financing configuration system in SAM provides a flexible framework for modeling diverse renewable energy systems with various financial arrangements. By separating the definition of technologies and financing options, and then combining them as needed, SAM achieves a modular architecture that can support a wide range of analysis scenarios without duplicating code.

This system allows SAM to be extended with new technologies and financing options simply by adding new configuration entries in the `startup.lk` script, without having to modify the core simulation or UI code. Each technology-financing combination uses specialized input pages, financial metrics, cash flow reports, and result visualizations tailored to the specific analysis needs.

Sources: [deploy/runtime/startup.lk:1-122](), [deploy/runtime/metrics.lk:1-254](), [deploy/runtime/cashflow.lk:1-214](), [deploy/runtime/autographs.lk:1-309]()

---

# Page: Financial Metrics and Cash Flow

# Financial Metrics and Cash Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/autographs.lk](deploy/runtime/autographs.lk)
- [deploy/runtime/cashflow.lk](deploy/runtime/cashflow.lk)
- [deploy/runtime/lossdiag.lk](deploy/runtime/lossdiag.lk)
- [deploy/runtime/metrics.lk](deploy/runtime/metrics.lk)
- [deploy/runtime/reports/basic.samreport](deploy/runtime/reports/basic.samreport)
- [deploy/runtime/reports/mewave.samreport](deploy/runtime/reports/mewave.samreport)
- [deploy/runtime/reports/pv.samreport](deploy/runtime/reports/pv.samreport)
- [deploy/runtime/reports/pvbattery.samreport](deploy/runtime/reports/pvbattery.samreport)
- [deploy/runtime/spreadsheets/community_solar.xlsx](deploy/runtime/spreadsheets/community_solar.xlsx)
- [deploy/runtime/spreadsheets/host_developer.xlsx](deploy/runtime/spreadsheets/host_developer.xlsx)
- [deploy/runtime/spreadsheets/merchant_plant.xlsx](deploy/runtime/spreadsheets/merchant_plant.xlsx)
- [deploy/runtime/spreadsheets/partnership_flip.xlsx](deploy/runtime/spreadsheets/partnership_flip.xlsx)
- [deploy/runtime/spreadsheets/residential_commercial.xlsx](deploy/runtime/spreadsheets/residential_commercial.xlsx)
- [deploy/runtime/spreadsheets/sale_leaseback.xlsx](deploy/runtime/spreadsheets/sale_leaseback.xlsx)
- [deploy/runtime/spreadsheets/single_owner.xlsx](deploy/runtime/spreadsheets/single_owner.xlsx)
- [deploy/runtime/startup.lk](deploy/runtime/startup.lk)
- [deploy/runtime/ui/Electric Load Data.json](deploy/runtime/ui/Electric Load Data.json)
- [deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json](deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json)
- [deploy/runtime/ui/Financial Cost of Financing Single Owner.json](deploy/runtime/ui/Financial Cost of Financing Single Owner.json)
- [deploy/runtime/ui/Grid Outage.json](deploy/runtime/ui/Grid Outage.json)
- [deploy/runtime/ui/Utility Rate - Demand Charge.json](deploy/runtime/ui/Utility Rate - Demand Charge.json)
- [deploy/runtime/ui/Utility Rate - Energy Charge.json](deploy/runtime/ui/Utility Rate - Energy Charge.json)
- [deploy/runtime/ui/Utility Rate - Flat.json](deploy/runtime/ui/Utility Rate - Flat.json)
- [src/lossdiag.cpp](src/lossdiag.cpp)
- [src/lossdiag.h](src/lossdiag.h)
- [src/p50p90.cpp](src/p50p90.cpp)
- [src/p50p90.h](src/p50p90.h)
- [src/reports.cpp](src/reports.cpp)
- [src/reports.h](src/reports.h)
- [src/stochastic.cpp](src/stochastic.cpp)
- [src/stochastic.h](src/stochastic.h)

</details>



This page documents the financial metrics and cash flow calculations in SAM, explaining how these values are calculated, structured, and displayed for different financing models. It covers the core functions that generate financial metrics, structure cash flow tables, and create visualizations of financial results.

For information about specific financial models, see [Configuration and Financial Models](#3). For details about technology-specific performance models, see [Core System Components](#2).

## Financial Metrics Overview

SAM calculates a set of financial metrics for each project based on the selected technology and financing model. These metrics provide a summary of the project's financial performance and are displayed in the Results page.

The financial metrics system is implemented through a set of functions in the metrics.lk script that define which metrics to display based on the selected financing model.

```mermaid
flowchart LR
    Tech["Technology Model"]
    Fin["Financing Model"]
    VT["Variable Tables"]
    MetricsFunc["Metrics Functions"]
    MetricsDisplay["Metrics Display"]
    
    Tech --> VT
    Fin --> VT
    VT --> MetricsFunc
    MetricsFunc --> MetricsDisplay
    
    subgraph "metrics.lk"
        MetricsFunc
    end
    
    subgraph "Financing Types"
        BTM["Behind-the-meter (BTM)
        - Residential
        - Commercial
        - Third Party
        - Host Developer"]
        
        FOM["Front-of-meter (FOM)
        - Single Owner
        - Merchant Plant
        - Partnership Flip
        - Sale Leaseback
        - Community Solar"]
        
        Simple["Simplified
        - LCOE Calculator
        - None"]
    end
    
    BTM -.-> Fin
    FOM -.-> Fin
    Simple -.-> Fin
```

Sources: [deploy/runtime/metrics.lk:1-256](). 

### Metric Definition Functions

Each financing model has a corresponding function in metrics.lk that defines the metrics to be displayed. The main functions include:

- `rescom_metrics()` - For Residential and Commercial models
- `third_party_metrics()` - For Third Party model
- `host_developer_metrics()` - For Host Developer model
- `so_metrics()` - For Single Owner model
- `mp_metrics()` - For Merchant Plant model
- `lpf_metrics()` - For Leveraged Partnership Flip model
- `aepf_metrics()` - For All Equity Partnership Flip model
- `sl_metrics()` - For Sale Leaseback model
- `cs_metrics()` - For Community Solar model
- `lcoefcr_metrics()` - For LCOE Calculator model

Each function calls the `metric()` function with specific parameters to define each metric to be displayed.

```mermaid
flowchart TD
    Financing["Financing Model"] --> MetricsFunction["Select Metrics Function"]
    
    MetricsFunction --> ResComMetrics["rescom_metrics()"]
    MetricsFunction --> ThirdPartyMetrics["third_party_metrics()"]
    MetricsFunction --> HostDevMetrics["host_developer_metrics()"]
    MetricsFunction --> SingleOwnerMetrics["so_metrics()"]
    MetricsFunction --> PartnershipMetrics["lpf_metrics(), aepf_metrics()"]
    MetricsFunction --> SaleLeasebackMetrics["sl_metrics()"]
    MetricsFunction --> LCOEMetrics["lcoefcr_metrics()"]
    
    ResComMetrics --> CommonMetrics["Common Metrics:
    - LCOE (nominal/real)
    - NPV
    - Payback period"]
    
    ResComMetrics --> BTMMetrics["BTM-specific Metrics:
    - Utility bills w/wo system
    - Savings"]
    
    SingleOwnerMetrics --> PPAMetrics["PPA-specific Metrics:
    - PPA price (Year 1)
    - PPA escalation
    - LPPA (nominal/real)"]
    
    SingleOwnerMetrics --> ProjectMetrics["Project Metrics:
    - IRR
    - NPV
    - Capital costs
    - Debt metrics"]
```

Sources: [deploy/runtime/metrics.lk:11-102](). 

### Key Financial Metrics

The key financial metrics calculated by SAM include:

| Metric | Definition | Financing Models |
|--------|------------|------------------|
| LCOE (Nominal) | Levelized cost of energy in nominal terms | All |
| LCOE (Real) | Levelized cost of energy in real terms | All |
| NPV | Net present value | All except LCOE Calculator |
| IRR | Internal rate of return | All PPA models |
| Payback Period | Years to recover investment | Residential, Commercial |
| PPA Price | Power purchase agreement price in Year 1 | All PPA models |
| LPPA | Levelized PPA price | All PPA models |
| DSCR | Debt service coverage ratio | Models with debt |
| Capacity Factor | Ratio of actual output to potential output | All |

Sources: [deploy/runtime/metrics.lk:11-254]().

## Cash Flow Structure

The cash flow calculations in SAM provide a detailed year-by-year breakdown of all financial aspects of the project. The cash flow structure varies by financing model but generally follows a standard accounting format.

The cash flow system is implemented through a set of functions in the cashflow.lk script that define the structure of the cash flow table based on the selected financing model.

```mermaid
flowchart TD
    Tech["Technology Model"]
    Fin["Financing Model"]
    VT["Variable Tables"]
    CFFunc["Cash Flow Functions"]
    CFTable["Cash Flow Table"]
    
    Tech --> VT
    Fin --> VT
    VT --> CFFunc
    CFFunc --> CFTable
    
    subgraph "cashflow.lk"
        CFFunc
    end
    
    subgraph "Cash Flow Sections"
        Production["Energy Production"]
        Revenue["Revenue or Savings"]
        OpEx["Operating Expenses"]
        Debt["Debt Service"]
        Incentives["Incentives & Tax Credits"]
        Taxes["Income Taxes"]
        CashFlow["After-Tax Cash Flow"]
    end
    
    Production --> CFTable
    Revenue --> CFTable
    OpEx --> CFTable
    Debt --> CFTable
    Incentives --> CFTable
    Taxes --> CFTable
    CashFlow --> CFTable
```

Sources: [deploy/runtime/cashflow.lk:1-116]().

### Cash Flow Functions

The cash flow table is constructed using a series of function calls to `cfline()` which adds lines to the cash flow table. The main functions that structure the cash flow include:

- `cf_production()` - Energy production section
- `cf_savings()` - Energy savings for behind-the-meter models
- `cf_revenue()` - Revenue for front-of-meter models
- `cf_operating_expenses()` - Operating expenses section
- `cf_earnings()` - Earnings calculations
- `cf_debt_repayment()` - Debt repayment section
- `cf_debt_sizing()` - Debt sizing calculations
- `cf_incentives()` - Incentives and tax credits section
- `cf_income_tax_savings()` - Income tax savings for Residential/Commercial
- `cf_after_tax_cash_flow()` - After-tax cash flow calculations
- `cf_project_cash_flows()` - Project cash flow sections for PPA models

The functions are called in a specific order to build the cash flow table, and the specific functions called depend on the financing model.

```mermaid
flowchart LR
    Financing["Financing Model"] --> CFStructure["Cash Flow Structure"]
    
    CFStructure --> BTM["Behind-the-meter
    (Residential, Commercial)"]
    CFStructure --> FOM["Front-of-meter
    (PPA models)"]
    
    BTM --> BTMSections["- Energy Production
    - Energy Savings
    - Operating Expenses
    - Income Tax Savings
    - After-Tax Cash Flow"]
    
    FOM --> FOMSections["- Energy Production
    - Revenue
    - Operating Expenses
    - Debt Service
    - Incentives & Tax Credits
    - Operating Activities
    - Investing Activities
    - Financing Activities"]
    
    subgraph "Cash Flow Line Types"
        Header["Header (-1)"]
        Spacer["Spacer ('')"]
        Variable["Variable (default)"]
        Generic["Generic Format (-2)"]
        Integer["Integer (-3)"]
        DecimalPlaces["Decimal Places (0-n)"]
        Scale["Scale Factor"]
        ColumnOffset["Column Offset"]
    end
```

Sources: [deploy/runtime/cashflow.lk:116-696]().

### Cash Flow Formatting

The `cfline()` function in cashflow.lk is used to add lines to the cash flow table. It takes several parameters to control the formatting of each line:

- **Type**: Header, Variable, or Spacer
- **Name**: The variable name or header text
- **Digit**: Decimal places or special format codes
- **Scale**: Multiplier for the values
- **Column offset**: Shift columns to the right

Examples of formatting options:

```
cfline('header with shading', -1);          // Header with shading
cfline('header no shading', -1, 0);         // Header with no shading
cfline('');                                 // Spacer line
cfline('cf_ppa_price', -2);                // Generic format
cfline('cf_ppa_price', -3);                // Integer format
cfline('cf_ppa_price', 2);                 // 2 decimal places
cfline('cf_ppa_price', 2, 2);              // 2 decimal places, multiplied by 2
cfline('cf_ppa_price', 2, 2, 3);           // 2 decimal places, multiplied by 2, shifted 3 columns
```

Sources: [deploy/runtime/cashflow.lk:1-43]().

## Financial Visualizations

SAM provides several ways to visualize financial results, including graphs and reports. The graphs are defined in autographs.lk and the reports are defined in template files like pv.samreport.

```mermaid
flowchart TD
    Results["Simulation Results"]
    
    Results --> Metrics["Financial Metrics"]
    Results --> CashFlow["Cash Flow Table"]
    Results --> Graphs["Financial Graphs"]
    Results --> Reports["Financial Reports"]
    Results --> Spreadsheets["Excel Spreadsheets"]
    
    subgraph "Visualization Sources"
        MetricsLK["metrics.lk"]
        CashflowLK["cashflow.lk"]
        AutographsLK["autographs.lk"]
        ReportTemplates["*.samreport files"]
        ExcelFiles["*.xlsx files"]
    end
    
    MetricsLK --> Metrics
    CashflowLK --> CashFlow
    AutographsLK --> Graphs
    ReportTemplates --> Reports
    ExcelFiles --> Spreadsheets
```

Sources: [deploy/runtime/autographs.lk:1-118](), [deploy/runtime/reports/pv.samreport:1-50]().

### Financial Graphs

Different financing models have different sets of graphs to visualize their financial results. The main graph functions include:

- `rescom_financial_graphs()` - For Residential and Commercial models
- `third_party_graphs()` - For Third Party model
- `host_developer_graphs()` - For Host Developer model
- `ppa_revenue_graphs()` - For PPA models (revenue breakdown)
- `ppa_financial_graphs()` - For PPA models (cash flow)
- `ppa_partnership_graphs()` - For Partnership Flip models
- `cs_graphs()` - For Community Solar model

Common financial graphs include:

- Monthly energy and load
- After-tax cash flow
- Annual energy generation
- PPA price and indifference point (for Host Developer)
- Partner cash flows (for Partnership Flip models)
- NPV of revenue components (for PPA models)

Sources: [deploy/runtime/autographs.lk:55-184]().

### Financial Reports and Spreadsheets

SAM provides detailed financial reports and spreadsheets for further analysis:

- **Reports**: Generated from template files like pv.samreport, providing a formatted PDF report with financial summary.
- **Spreadsheets**: Excel files like single_owner.xlsx, residential_commercial.xlsx, and partnership_flip.xlsx, providing detailed financial calculations that can be customized.

The reports include financial metrics tables, cash flow summaries, and graphs. The spreadsheets provide all the detailed calculations used to derive the financial results.

Sources: [deploy/runtime/reports/pv.samreport:1-540](), [deploy/runtime/spreadsheets/single_owner.xlsx](), [deploy/runtime/spreadsheets/residential_commercial.xlsx]().

## Stochastic Analysis of Financial Metrics

SAM includes tools for stochastic analysis of financial metrics, allowing users to quantify the uncertainty in financial outcomes based on variable inputs.

```mermaid
flowchart TD
    Inputs["Input Variables with Distributions"]
    LHS["Latin Hypercube Sampling (LHS)"]
    Simulations["Multiple Simulations"]
    Outputs["Output Distributions"]
    Stepwise["Stepwise Regression Analysis"]
    Results["Sensitivity Results"]
    
    Inputs --> LHS
    LHS --> Simulations
    Simulations --> Outputs
    Outputs --> Stepwise
    Stepwise --> Results
    
    subgraph "Stochastic Analysis"
        direction LR
        LHS
        Simulations
        Stepwise
    end
```

Sources: [src/stochastic.cpp:1-115](), [src/stochastic.h:1-115]().

### Latin Hypercube Sampling (LHS)

The LHS class in stochastic.cpp implements Latin Hypercube Sampling, a statistical method for generating a near-random sample of parameter values from a multidimensional distribution. It supports various probability distributions:

- Uniform
- Normal
- Lognormal
- Triangular
- Gamma
- Poisson
- Binomial
- Exponential
- Weibull
- User-defined CDF

The results of the LHS sampling are used to run multiple simulations with different input values to quantify the uncertainty in financial metrics.

Sources: [src/stochastic.cpp:50-115](), [src/stochastic.h:55-68]().

### Stepwise Regression Analysis

The Stepwise class in stochastic.cpp implements Stepwise Regression Analysis, a statistical method for identifying the input variables that have the most significant impact on the output variables.

The results of the Stepwise analysis include:
- R² values indicating how much of the output variance is explained by each input
- Standardized Regression Coefficients (SRC) indicating the direction and strength of each input's influence

This analysis helps identify which uncertain inputs have the greatest impact on financial metrics like NPV, IRR, or LCOE.

Sources: [src/stochastic.cpp:437-460]().

## P50/P90 Analysis

SAM includes P50/P90 analysis for quantifying the uncertainty in energy production and financial metrics, particularly important for project financing.

- **P50**: The value with a 50% probability of being exceeded
- **P90**: The value with a 90% probability of being exceeded (only a 10% chance of falling below this value)

This analysis is particularly important for financial metrics like LCOE, NPV, and IRR, as it helps quantify the risk associated with the project.

Sources: [src/p50p90.cpp:1-30]().

## Loss Diagrams for Financial Analysis

SAM includes loss diagram functionality in lossdiag.lk and lossdiag.cpp, which can be used to visualize the impacts of various losses on financial metrics like LCOE.

The loss diagrams provide a waterfall chart showing how various factors affect the financial metrics, helping users understand the main drivers of financial performance.

Sources: [deploy/runtime/lossdiag.lk:1-56](), [src/lossdiag.cpp:1-30]().

## Relationship to Other Systems

The Financial Metrics and Cash Flow system is closely related to other systems in SAM:

1. **Core System Components**: The financial calculations use outputs from the technology performance models.
2. **Configuration and Financial Models**: The financial metrics and cash flow are structured based on the selected financial model.
3. **Results System**: The financial metrics and cash flow are displayed in the Results system.
4. **Parametric Analysis**: Financial metrics can be varied in parametric analyses.
5. **Stochastic Analysis**: Financial metrics can be analyzed with uncertainty in stochastic analyses.

These relationships ensure that the financial results accurately reflect the technical performance of the system and the selected financing structure.

Sources: [deploy/runtime/startup.lk:1-123]().

---

# Page: Loss Diagrams

# Loss Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/autographs.lk](deploy/runtime/autographs.lk)
- [deploy/runtime/cashflow.lk](deploy/runtime/cashflow.lk)
- [deploy/runtime/lossdiag.lk](deploy/runtime/lossdiag.lk)
- [deploy/runtime/metrics.lk](deploy/runtime/metrics.lk)
- [deploy/runtime/spreadsheets/community_solar.xlsx](deploy/runtime/spreadsheets/community_solar.xlsx)
- [deploy/runtime/spreadsheets/host_developer.xlsx](deploy/runtime/spreadsheets/host_developer.xlsx)
- [deploy/runtime/spreadsheets/merchant_plant.xlsx](deploy/runtime/spreadsheets/merchant_plant.xlsx)
- [deploy/runtime/spreadsheets/partnership_flip.xlsx](deploy/runtime/spreadsheets/partnership_flip.xlsx)
- [deploy/runtime/spreadsheets/residential_commercial.xlsx](deploy/runtime/spreadsheets/residential_commercial.xlsx)
- [deploy/runtime/spreadsheets/sale_leaseback.xlsx](deploy/runtime/spreadsheets/sale_leaseback.xlsx)
- [deploy/runtime/spreadsheets/single_owner.xlsx](deploy/runtime/spreadsheets/single_owner.xlsx)
- [deploy/runtime/startup.lk](deploy/runtime/startup.lk)
- [deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json](deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json)
- [deploy/runtime/ui/Financial Cost of Financing Single Owner.json](deploy/runtime/ui/Financial Cost of Financing Single Owner.json)
- [src/lossdiag.cpp](src/lossdiag.cpp)
- [src/lossdiag.h](src/lossdiag.h)

</details>



## Purpose and Scope

Loss diagrams in SAM provide a visual representation of energy flow through renewable energy systems, helping users understand where energy is lost and converted throughout the system. These diagrams track the energy from its initial source (such as solar irradiance) through various conversion steps and losses until it reaches its final form as usable electricity delivered to the grid or load.

Loss diagrams are an important analytical tool that complements the financial metrics (discussed in [Financial Metrics and Cash Flow](#3.2)) by visualizing the technical performance of the energy system.

## Overview

The loss diagram system in SAM calculates and visualizes the progression of energy through a renewable energy system, showing both the absolute values at key points in the energy conversion process and the percentage losses between these points.

```mermaid
flowchart TD
    A["Initial Resource Input"] --> B["Conversion Steps"]
    B --> C["Losses"]
    B --> D["Final Energy Output"]
    
    C -->|"Affects"| E["Financial Performance"]
    D -->|"Determines"| E
```

Sources: [deploy/runtime/lossdiag.lk:1-154]()

## Loss Diagram Structure

A loss diagram consists of three main components:

1. **Baselines**: Key measurement points in the energy flow (e.g., "Global horizontal irradiance", "Nominal DC electricity")
2. **Loss Terms**: Factors that reduce energy (e.g., shading, soiling, inverter losses)
3. **Gain Terms**: Factors that add energy (e.g., ground reflected light for bifacial panels)

```mermaid
flowchart TD
    subgraph "Loss Diagram Components"
        A["Baseline (Starting Energy)"] -->|"Energy Flow"| B["Loss Term 1"]
        B -->|"Reduced Energy"| C["Loss Term 2"]
        C -->|"Reduced Energy"| D["Gain Term 1"]
        D -->|"Increased Energy"| E["Baseline (Net Energy)"]
    end
```

Sources: [deploy/runtime/lossdiag.lk:3-10](), [src/lossdiag.cpp:49-86]()

## Implementation in SAM

The loss diagram system is implemented using two key components:

1. **Definition Scripts**: LK scripts that define the structure and content of loss diagrams for different technologies
2. **Rendering Engine**: C++ code that renders the diagrams based on the definitions and system data

```mermaid
flowchart LR
    subgraph "Loss Diagram Implementation"
        A["LK Definition Scripts"] -->|"Defines diagram structure"| B["Loss Diagram Object"]
        C["System Simulation Results"] -->|"Provides values"| B
        B -->|"Renders"| D["Visual Diagram"]
    end
```

Sources: [deploy/runtime/lossdiag.lk:1-154](), [src/lossdiag.cpp:49-86]()

## Loss Diagram Definition

Loss diagrams are defined in the `lossdiag.lk` file using a series of function calls that build up the diagram structure. The main functions used are:

- `new_baseline()`: Establishes a new measurement point in the energy flow
- `add_loss_term()`: Adds a factor that reduces energy
- `add_gain_term()`: Adds a factor that increases energy

Each technology in SAM has a specific loss diagram definition tailored to its energy conversion process.

```mermaid
flowchart TD
    subgraph "Loss Diagram Definition Functions"
        A["loss_diagram{'Technology'} = define()"] -->|"Contains"| B["new_baseline()"]
        A -->|"Contains"| C["add_loss_term()"]
        A -->|"Contains"| D["add_gain_term()"]
    end
```

Sources: [deploy/runtime/lossdiag.lk:1-154]()

## Example: PV System Loss Diagram

Below is an example of how a loss diagram for a PV system is defined in SAM, showing the flow from solar irradiance to AC electricity delivered to the grid:

```mermaid
flowchart TD
    A["Global horizontal irradiance (kWh/m2)"] --> B["Nominal POA irradiance (kWh)"]
    B -->|"- Shading"| C1
    C1[" "] -->|"- Soiling"| C2
    C2[" "] -->|"- Reflection (IAM)"| D["Nominal DC electricity (kWh)"]
    
    D -->|"- Snow"| E1
    E1[" "] -->|"- Module deviation from STC"| E2
    E2[" "] -->|"- Mismatch"| E3
    E3[" "] -->|"- Wiring losses"| F["Net DC electricity (kWh)"]
    
    F -->|"- Inverter losses"| G["Gross AC electricity (kWh)"]
    
    G -->|"- AC wiring"| H1
    H1[" "] -->|"- Transformer loss"| H2
    H2[" "] -->|"- Availability & curtailment"| I["Net AC electricity to grid (kWh)"]
```

Sources: [deploy/runtime/lossdiag.lk:1-72]()

## Technical Implementation Details

### LossDiagramObject Class

The `LossDiagramObject` class in the SAM codebase provides the core functionality for creating and rendering loss diagrams:

```mermaid
classDiagram
    class LossDiagramObject {
        -bool m_createFromCase
        -bool m_scaleToGeometry
        -list m_list
        +LossDiagramObject()
        +LossDiagramObject(bool fromcase, bool scale)
        +wxPageObject* Duplicate()
        +bool Copy(wxPageObject* obj)
        +bool EditObject(wxPageLayoutCtrl*)
        +wxRealPoint EstimateSize(double height_char)
        +SetupFromCase()
    }
```

This class is responsible for:
1. Creating loss diagrams from case data
2. Rendering the diagram visually
3. Handling user interactions with the diagram

Sources: [src/lossdiag.cpp:49-86]()

### Integration with SAM Results

Loss diagrams are integrated with the SAM results system and can be accessed from the Results page. They use the same underlying data as other metrics and graphs in SAM, ensuring consistency across different visualizations.

The system uses variables with specific naming conventions to identify loss factors:
- `annual_*_loss_percent`: Represents percentage loss for a specific factor
- `annual_*_nominal`: Represents baseline values at different stages

Sources: [deploy/runtime/metrics.lk:1-458](), [deploy/runtime/lossdiag.lk:1-154]()

## Available Loss Diagrams

SAM currently provides predefined loss diagrams for:

1. **Flat Plate PV**: Standard PV system loss diagram
2. **PV Battery**: PV system with battery storage loss diagram

Each diagram is tailored to the specific technology's energy conversion process and includes the relevant losses for that system.

```mermaid
flowchart LR
    A["SAM Configuration"] -->|"Identifies technology"| B{"Technology Type"}
    B -->|"Flat Plate PV"| C["PV Loss Diagram"]
    B -->|"PV Battery"| D["PV+Battery Loss Diagram"]
    B -->|"Other Technologies"| E["Technology-specific Loss Diagram"]
```

Sources: [deploy/runtime/lossdiag.lk:1-154](), [deploy/runtime/startup.lk:1-108]()

## Special Cases: Bifacial PV Modules

For bifacial PV modules (which capture light from both sides), the loss diagram includes additional gain and loss terms specific to rear-side irradiance:

- Ground reflected light to rear
- Rear rack shading
- Rear soiling
- Bifacial electrical mismatch

These additional terms provide a more complete picture of energy conversion in bifacial systems.

Sources: [deploy/runtime/lossdiag.lk:11-21](), [deploy/runtime/lossdiag.lk:84-93]()

## Integration with Financial Analysis

Loss diagrams help users understand the technical performance of their system, which directly impacts financial performance. By visualizing where energy is lost in the system, users can:

1. Identify opportunities for system optimization
2. Understand the impact of technical parameters on financial outcomes
3. Compare different system configurations

Loss diagrams complement other SAM visualizations such as cash flow reports and performance graphs, providing a comprehensive view of both technical and financial performance.

Sources: [deploy/runtime/metrics.lk:1-458](), [deploy/runtime/cashflow.lk:1-100](), [deploy/runtime/autographs.lk:1-150]()

## Using Loss Diagrams in SAM

Loss diagrams are automatically generated during simulation and can be viewed on the Results page. Users can:

1. View loss diagrams for their specific system configuration
2. Export diagrams for reports and presentations
3. Use diagrams to understand the impact of different parameters on system performance

The loss diagrams update automatically when the system configuration changes, allowing users to immediately see the impact of design decisions on energy flow and losses.

Sources: [src/lossdiag.cpp:80-86]()

---

# Page: Simulation Systems

# Simulation Systems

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



The Simulation Systems in SAM comprise the components responsible for executing technical and financial calculations across various renewable energy technologies. This document explains the core simulation architecture and the different simulation modes available in SAM, including single-run simulations, parametric analysis, stochastic analysis, and specialized uncertainty modules.

For information about the results visualization system that displays simulation outputs, see [Results System](#2.3).

## Core Simulation Architecture

SAM's simulation architecture is built around the `Simulation` class that serves as a bridge between SAM's user interface and SSC (System Simulation Core) computation modules. Each simulation is associated with a case and manages inputs, outputs, and execution of the underlying computational models.

```mermaid
flowchart TD
    subgraph "SAM Framework"
        Case["Case"] --> |"owns"| BaseCase["BaseCase Simulation"]
        Case --> |"owns"| ParametricData["ParametricData"]
        Case --> |"owns"| StochasticData["StochasticData"]
        Case --> |"owns"| Variables["VarTable"]
        
        CaseWindow["CaseWindow"] --> |"manages UI for"| Case
        CaseWindow --> |"creates"| SimulationDialog["SimulationDialog"]
        
        BaseCase --> |"executes"| Invoke["Simulation::Invoke()"]
        
        SimulationDialog --> |"displays progress"| User["User"]
    end
    
    subgraph "Computational Core"
        Invoke --> |"prepares input"| SSC_Data["SSC Data Tables"]
        SSC_Data --> |"runs"| SSC_Modules["SSC Compute Modules"]
        SSC_Modules --> |"generates"| Results["Simulation Results"]
        Results --> |"stored in"| BaseCase
    end
```

Sources: [src/simulation.cpp:180-551](), [src/casewin.cpp:383-500](), [src/main.cpp:435-564]()

### Simulation Class Structure

The `Simulation` class is the central component that manages simulation execution and data.

```mermaid
classDiagram
    class Simulation {
        -Case* m_case
        -wxString m_name
        -std::vector<VarTable> m_inputs
        -VarTable m_outputs
        -wxArrayString m_errors
        -wxArrayString m_warnings
        -wxArrayString m_notices
        -std::vector<wxArrayString> m_overrides
        +Simulation(Case* cc, const wxString& name)
        +bool Prepare()
        +bool Invoke(ISimulationHandler*)
        +VarTable& Outputs()
        +VarValue* GetOutput(const wxString& var)
        +bool Ok()
    }
    
    class ISimulationHandler {
        <<interface>>
        +void Update(float percent, const wxString& status)
        +bool IsCancelled()
        +void Error(const wxString& text)
        +void Warn(const wxString& text)
        +void Notice(const wxString& text)
    }
    
    Simulation --> ISimulationHandler: uses
```

Sources: [src/simulation.h:60-195](), [src/simulation.cpp:83-134]()

### Simulation Execution Flow

When a simulation is executed, it follows this sequence:

1. Prepare the simulation by collecting input values
2. Create SSC data tables from the input values
3. Execute the required SSC computational modules
4. Process the outputs from the SSC modules
5. Store the results in the simulation's output variable table

```mermaid
sequenceDiagram
    participant CW as CaseWindow
    participant Sim as Simulation
    participant SSC as SSC API
    participant VT as VarTable
    
    CW->>Sim: RunBaseCase()
    Sim->>Sim: Prepare()
    Sim->>SSC: ssc_data_create()
    
    loop For each input variable
        Sim->>VT: GetInput(var)
        VT-->>Sim: VarValue
        Sim->>SSC: VarValueToSSC()
    end
    
    loop For each SSC module
        Sim->>SSC: ssc_module_exec()
        SSC-->>Sim: Execution results
    end
    
    loop For each output variable
        SSC->>Sim: Output values
        Sim->>VT: Store result
    end
    
    Sim-->>CW: Success/failure
    CW->>CW: UpdateResults()
```

Sources: [src/simulation.cpp:405-551](), [src/casewin.cpp:401-456]()

## Simulation Modes

SAM provides several simulation modes to accommodate different analysis needs:

| Simulation Mode | Purpose | Implementation Class |
|-----------------|---------|----------------------|
| Base Case | Single run with fixed inputs | `Simulation` |
| Parametric | Multiple runs varying selected inputs | `ParametricData`, `ParametricViewer` |
| Stochastic | Monte Carlo simulation with probabilistic inputs | `StochasticPanel` |
| P50/P90 | Statistical analysis for renewable energy weather uncertainty | `P50P90Form` |
| PV Uncertainty | Specialized uncertainty analysis for PV systems | `PVUncertaintyForm` |

Sources: [src/casewin.cpp:164-292](), [src/parametric.h:50-106]()

### Base Case Simulation

The base case simulation represents a single run with fixed input values. It's the foundation for all other simulation types.

```mermaid
flowchart TD
    subgraph "Base Case Simulation"
        RunBaseCase["CaseWindow::RunBaseCase()"] --> |"calls"| PrepareBaseCase["Simulation::Prepare()"]
        PrepareBaseCase --> |"creates"| SimDialog["SimulationDialog"]
        
        SimDialog --> |"dispatches"| DispatchThreads["Simulation::DispatchThreads()"]
        DispatchThreads --> |"executes"| Invoke["Simulation::Invoke()"]
        
        Invoke --> |"creates data tables"| SSCData["SSC Data"]
        SSCData --> |"runs modules"| SSCModules["SSC Modules"]
        SSCModules --> |"generates"| SSCOutput["SSC Output"]
        
        SSCOutput --> |"processed by"| ResultsSetup["ResultsViewer::Setup()"]
        ResultsSetup --> |"displays"| ResultsUI["Results Viewer UI"]
    end
```

Sources: [src/casewin.cpp:383-456](), [src/simulation.cpp:479-551]()

### Parametric Analysis

Parametric analysis allows users to define multiple values for selected inputs and run simulations for all combinations.

```mermaid
flowchart TD
    subgraph "Parametric Analysis System"
        ParViewer["ParametricViewer"] --> |"contains"| ParGrid["ParametricGrid"]
        ParViewer --> |"contains"| ParLayout["wxSnapLayout (graphs)"]
        
        ParViewer --> |"uses"| ParData["ParametricData"]
        ParData --> |"owns"| Setup["std::vector<Var> Setup"]
        ParData --> |"owns"| Runs["std::vector<Simulation*> Runs"]
        
        ParViewer --> |"calls"| RunSims["RunSimulations()"]
        RunSims --> |"creates simulations with"| GridData["ParametricGridData"]
        GridData --> |"manages"| SimList["Simulation instances"]
        
        RunSims --> |"updates"| ParGrid
        RunSims --> |"creates"| Graphs["GraphCtrl instances"]
        Graphs --> |"added to"| ParLayout
    end
```

Sources: [src/parametric.cpp:60-136](), [src/parametric.cpp:451-593](), [src/parametric.cpp:615-629]()

#### Parametric Execution Process

The parametric analysis creates and runs multiple simulations with different input configurations:

```mermaid
sequenceDiagram
    participant PV as ParametricViewer
    participant PGD as ParametricGridData
    participant PD as ParametricData
    participant Sim as Simulation
    
    PV->>PV: OnCommand(ID_RUN)
    PV->>PV: RunSimulations()
    PV->>PGD: RunSimulations_multi()
    
    PGD->>PGD: ClearResults()
    
    loop For each row in grid
        PGD->>PD: GetCase()
        PGD->>Sim: new Simulation()
        
        loop For each input column
            PGD->>Sim: Override(name, value)
        end
        
        PGD->>Sim: Prepare()
        PGD->>Sim: Invoke()
        
        loop For each output column
            Sim->>PGD: GetOutput(name)
            PGD->>PGD: StoreResult()
        end
    end
    
    PV->>PV: AddAllPlots()
    PV->>PV: UpdateGrid()
```

Sources: [src/parametric.cpp:768-797](), [src/parametric.cpp:2198-2365]()

### Stochastic and Uncertainty Analysis

SAM provides specialized systems for uncertainty analysis:

```mermaid
flowchart TD
    subgraph "Uncertainty Analysis Systems"
        CaseWindow["CaseWindow"] --> |"contains"| Stochastic["StochasticPanel"]
        CaseWindow --> |"contains"| P50P90["P50P90Form"]
        CaseWindow --> |"contains"| PVUncertainty["PVUncertaintyForm"]
        
        Stochastic --> |"uses"| LHS["Latin Hypercube Sampling"]
        Stochastic --> |"uses"| Stepwise["Stepwise Regression"]
        
        Stochastic --> |"generates"| SampleInputs["Sample Input Values"]
        SampleInputs --> |"used in"| MultipleSims["Multiple Simulations"]
        MultipleSims --> |"produces"| SampleOutputs["Sample Output Values"]
        SampleOutputs --> |"analyzed by"| Stepwise
        
        P50P90 --> |"analyzes"| WeatherUncertainty["Weather Uncertainty"]
        PVUncertainty --> |"analyzes"| ModuleUncertainty["PV Module Uncertainty"]
    end
```

Sources: [src/casewin.cpp:282-292](), [src/simulation.cpp:1268-1320]()

## Integration with UI and Results System

The simulation systems are tightly integrated with the user interface and results visualization system.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        CaseWindow["CaseWindow"] --> |"contains"| InputPages["Input Pages"]
        CaseWindow --> |"contains"| ResultsViewer["ResultsViewer"]
        CaseWindow --> |"contains"| ParViewer["ParametricViewer"]
        CaseWindow --> |"contains"| StochViewer["StochasticPanel"]
    end
    
    subgraph "Simulation Layer"
        InputPages --> |"provides inputs to"| BaseCase["BaseCase Simulation"]
        ParViewer --> |"manages"| ParRuns["Parametric Runs"]
        StochViewer --> |"manages"| StochRuns["Stochastic Runs"]
        
        BaseCase --> |"outputs to"| ResultsViewer
        ParRuns --> |"outputs to"| ParViewer
        StochRuns --> |"outputs to"| StochViewer
    end
    
    subgraph "Computational Core"
        BaseCase --> |"uses"| SSC["SSC Compute Modules"]
        ParRuns --> |"uses"| SSC
        StochRuns --> |"uses"| SSC
    end
```

Sources: [src/casewin.cpp:166-292](), [src/casewin.cpp:383-456](), [src/results.cpp:383-460]()

### ResultsViewer Integration

After a simulation completes, results are displayed through the ResultsViewer:

```mermaid
flowchart TD
    subgraph "Results Integration"
        Simulation["Simulation"] --> |"populates"| OutputVarTable["Output VarTable"]
        
        CaseWindow["CaseWindow"] --> |"calls"| UpdateResults["UpdateResults()"]
        UpdateResults --> |"calls"| ResultsSetup["ResultsViewer::Setup()"]
        
        ResultsSetup --> |"accesses"| OutputVarTable
        ResultsSetup --> |"populates"| Displays["Data Tables, Graphs, etc."]
        
        Displays --> |"shown in"| ResultsViewer["ResultsViewer"]
        ResultsViewer --> |"tabbed interface"| ResultsTabs["Summary, Data, Graphs, TimeSeries, etc."]
    end
```

Sources: [src/casewin.cpp:503-508](), [src/results.cpp:410-507]()

## Simulation Data Flow and Execution Model

The overall data flow in the simulation systems follows this pattern:

```mermaid
flowchart LR
    subgraph "Input Data"
        UI["UI Controls"] --> |"set values in"| VarTable["Variable Tables"]
        Scripts["LK Scripts"] --> |"modify"| VarTable
        Files["Input Files"] --> |"load into"| VarTable
    end
    
    subgraph "Simulation Processing"
        VarTable --> |"provides inputs to"| Simulation["Simulation"]
        Simulation --> |"converted to"| SSCData["SSC Data Tables"]
        SSCData --> |"processed by"| SSCModules["SSC Compute Modules"]
        SSCModules --> |"generate"| SSCOutput["SSC Output Data"]
        SSCOutput --> |"converted to"| OutputVarTable["Output Variable Table"]
    end
    
    subgraph "Results Display"
        OutputVarTable --> |"visualized in"| ResultsViewer["Results Viewer"]
        ResultsViewer --> |"shows"| DataTables["Data Tables"]
        ResultsViewer --> |"displays"| Graphs["Graphs"]
        ResultsViewer --> |"renders"| TimeSeries["Time Series"]
        ResultsViewer --> |"presents"| StatTables["Statistical Tables"]
    end
```

Sources: [src/simulation.cpp:479-551](), [src/results.cpp:111-360](), [src/casewin.cpp:383-456]()

## Multi-threading and Performance

SAM's simulation systems support multi-threaded execution for improved performance, particularly for parametric and stochastic simulations.

```mermaid
flowchart TD
    subgraph "Multi-threaded Execution"
        SimulationDialog["SimulationDialog"] --> |"creates"| ThreadPool["Thread Pool"]
        
        ThreadPool --> |"dispatches"| Thread1["Simulation Thread 1"]
        ThreadPool --> |"dispatches"| Thread2["Simulation Thread 2"]
        ThreadPool --> |"dispatches"| ThreadN["Simulation Thread N..."]
        
        Thread1 --> |"executes"| Sim1["Simulation 1"]
        Thread2 --> |"executes"| Sim2["Simulation 2"]
        ThreadN --> |"executes"| SimN["Simulation N"]
        
        Sim1 --> |"updates"| Progress["Simulation Progress"]
        Sim2 --> |"updates"| Progress
        SimN --> |"updates"| Progress
        
        Progress --> |"displayed in"| UI["User Interface"]
    end
```

Sources: [src/simulation.cpp:1268-1320](), [src/parametric.cpp:2198-2365]()

## Summary

SAM's simulation systems provide a flexible framework for performing technical and financial analysis of renewable energy systems. The core components are:

1. **Base Case Simulation** - Single-run simulation with fixed inputs
2. **Parametric Analysis** - Multiple simulations with systematically varied inputs
3. **Stochastic Analysis** - Statistical simulations with probabilistic inputs
4. **Specialized Analysis Tools** - P50/P90 and PV Uncertainty modules for dedicated analysis

These systems integrate with SAM's user interface to provide input data collection, simulation execution, and results visualization. All simulation modes ultimately rely on the SSC computation modules for the underlying calculations.

---

# Page: Parametric Analysis

# Parametric Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gridsupport.cpp](src/gridsupport.cpp)
- [src/gridsupport.h](src/gridsupport.h)
- [src/inputpage.cpp](src/inputpage.cpp)
- [src/inputpage.h](src/inputpage.h)
- [src/lossadj.cpp](src/lossadj.cpp)
- [src/lossadj.h](src/lossadj.h)
- [src/materials.h](src/materials.h)
- [src/parametric.cpp](src/parametric.cpp)
- [src/parametric.h](src/parametric.h)
- [src/shadingfactors.cpp](src/shadingfactors.cpp)
- [src/shadingfactors.h](src/shadingfactors.h)
- [src/uiobjects.cpp](src/uiobjects.cpp)
- [src/variablegrid.cpp](src/variablegrid.cpp)
- [src/variablegrid.h](src/variablegrid.h)
- [src/widgets.cpp](src/widgets.cpp)
- [src/widgets.h](src/widgets.h)

</details>



The Parametric Analysis system in SAM allows users to perform multiple simulations by systematically varying selected input variables, enabling sensitivity analysis, optimization studies, and comparative evaluation of design alternatives. This document details the architecture, data structures, workflows, and user interface components of SAM's parametric analysis system.

For information about other simulation capabilities such as stochastic analysis and uncertainty modeling, see [Stochastic Analysis](#4.2).

## System Architecture

The parametric analysis system is structured around several key components that work together to manage data, user interactions, simulation execution, and results visualization.

```mermaid
graph TD
    User["User"] --> ParametricViewer["ParametricViewer"]
    
    subgraph "User Interface Components"
        ParametricViewer --> ParametricGrid["ParametricGrid"]
        ParametricViewer --> ResultsArea["Results Area (Graphs)"]
        ParametricViewer --> QuickSetupBtn["Quick Setup"]
        ParametricViewer --> InputsBtn["Inputs Selection"]
        ParametricViewer --> OutputsBtn["Outputs Selection"]
        ParametricViewer --> RunBtn["Run Simulations"]
    end
    
    subgraph "Data Management"
        ParametricGrid --> ParametricGridData["ParametricGridData"]
        ParametricGridData --> ParametricData["ParametricData"]
        ParametricData --> Setup["Setup (Variables)"]
        ParametricData --> Runs["Simulation Runs"]
    end
    
    subgraph "Simulation Processing"
        RunBtn --> RunSimulations["RunSimulations_multi()"]
        RunSimulations --> Simulation["Simulation"]
        Simulation --> Results["Results"]
        Results --> UpdateGrid["Update Grid Display"]
        Results --> GraphCtrl["Update Graphs"]
    end
    
    subgraph "Import/Export"
        ParametricViewer --> ImportData["Import (CSV/Excel)"]
        ParametricViewer --> ExportData["Export (CSV/Excel/LK)"]
    end
```

Sources: [src/parametric.h:50-81](), [src/parametric.cpp:84-225](), [src/parametric.cpp:398-488]()

## Core Data Structures

### ParametricData

The `ParametricData` class is the central data store that maintains all information related to a parametric analysis:

```mermaid
classDiagram
    class ParametricData {
        +vector~Var~ Setup
        +vector~Simulation*~ Runs
        +vector~wxArrayString~ QuickSetup
        +size_t QuickSetupMode
        +FindSetup(name, IsInput)
        +RemoveSetup(name, IsInput)
        +Write(wxOutputStream)
        +Read(wxInputStream)
        +Case* GetCase()
    }
    
    class Var {
        +wxString Name
        +vector~VarValue~ Values
        +bool IsInput
        +int ndxHybrid
        +wxString varName
    }
    
    ParametricData "1" --* "many" Var : contains
    ParametricData "1" --* "many" Simulation : contains
```

- **Setup**: Vector of `Var` objects that define which variables to analyze and their values
- **Runs**: Vector of `Simulation` objects that store execution results
- **QuickSetup**: Configuration data for the Quick Setup mode
- **QuickSetupMode**: Indicator of which setup mode is active

Sources: [src/parametric.h:50-81](), [src/parametric.cpp:60-225]()

### ParametricGridData

The `ParametricGridData` class serves as the data model for the grid interface:

- Manages the data displayed in the parametric grid
- Handles data exchange between the UI and the underlying `ParametricData`
- Controls running simulations and updating results
- Implements sorting, filtering, and data manipulation

Sources: [src/parametric.h:84-183]()

## User Interface Components

### ParametricViewer

The `ParametricViewer` class is the main UI panel that integrates all parametric analysis components:

```mermaid
graph TD
    subgraph "ParametricViewer"
        TopPanel["Top Panel"] --> Toolbar["Toolbar Controls"]
        TopPanel --> Grid["Parametric Grid"]
        BottomPanel["Bottom Panel"] --> Layout["Layout Manager"]
        Layout --> Graphs["Graph Controls"]
    end
    
    subgraph "Toolbar Components"
        Toolbar --> QuickSetup["Quick Setup Button"]
        Toolbar --> InputsButton["Inputs Button"]
        Toolbar --> OutputsButton["Outputs Button"]
        Toolbar --> RunButton["Run Simulations Button"]
        Toolbar --> NumRuns["Number of Runs Control"]
        Toolbar --> ImportButton["Import Button"]
        Toolbar --> ExportButton["Export Button"]
    end
    
    subgraph "Grid Functionality"
        Grid --> InputCols["Input Variable Columns"]
        Grid --> OutputCols["Output Variable Columns"]
        Grid --> ContextMenu["Right-Click Menu"]
        ContextMenu --> FillDown["Fill Down Options"]
        ContextMenu --> AddPlot["Add Plot"]
        ContextMenu --> Filter["Filter Column"]
    end
```

Key methods include:
- `SelectInputs()`: Displays a dialog to choose input variables
- `SelectOutputs()`: Displays a dialog to choose output variables
- `RunSimulations()`: Executes parametric simulations
- `AddPlot()`: Creates visualizations of results
- `ImportData()`/`ExportData()`: Handles data import/export

Sources: [src/parametric.cpp:451-540](), [src/parametric.cpp:710-797]()

### ParametricGrid

A specialized grid control (derived from `wxExtGridCtrl`) that displays parametric data with:
- Custom cell renderers for different variable types
- Column sorting capabilities
- Cell validation
- Context menu for data manipulation

Sources: [src/parametric.h:187-198](), [src/parametric.cpp:227-317]()

### Quick Setup Dialog

The `Parametric_QS` dialog provides a streamlined interface for setting up parametric runs:

- Simplified selection of variables to analyze
- Definition of values for each variable
- Automatic creation of simulation runs

Sources: [src/parametric.h:314-366]()

## Workflow

The typical workflow for performing parametric analysis in SAM follows these steps:

```mermaid
flowchart TD
    Start([Start]) --> Configure["Configure Analysis"]
    Configure --> SelectInputs["Select Input Variables"]
    SelectInputs --> QuickSetup{"Use Quick Setup?"}
    
    QuickSetup -->|Yes| QSDialog["Define Variables & Values"]
    QSDialog --> AutoGenerate["Auto-generate Runs"]
    
    QuickSetup -->|No| ManualInputs["Manually Configure Grid"]
    ManualInputs --> EditValues["Set Input Values"]
    AutoGenerate --> SelectOutputs["Select Output Variables"]
    EditValues --> SelectOutputs
    
    SelectOutputs --> Run["Run Simulations"]
    Run --> Execute["Execute Simulations"]
    Execute --> StoreResults["Store Results"]
    StoreResults --> UpdateDisplay["Update Grid Display"]
    
    UpdateDisplay --> AnalyzeResults["Analyze Results"]
    AnalyzeResults --> CreateGraphs["Create Graphs/Visualizations"]
    CreateGraphs --> Export{"Export Results?"}
    
    Export -->|Yes| ExportFormat["Choose Format (CSV/Excel/LK)"]
    ExportFormat --> SaveToFile["Save to File"]
    SaveToFile --> End([End])
    
    Export -->|No| End
```

Sources: [src/parametric.cpp:710-797](), [src/parametric.cpp:838-886]()

## Setting Up a Parametric Analysis

### Selecting Input Variables

Input variables can be selected through two methods:

1. **Standard Selection**: The "Inputs..." button displays a dialog showing all available input variables that can be varied parametrically.

2. **Quick Setup**: The "Quick setup..." button provides a simplified interface for common parametric analysis scenarios.

Once variables are selected, they appear as columns in the parametric grid.

Sources: [src/parametric.cpp:754-762](), [src/parametric.cpp:779-797]()

### Setting Input Values

Values for input variables can be set using several methods:

1. **Manual Entry**: Directly edit cells in the grid
2. **Fill Down**: Right-click on a column and select:
   - "Fill down with one value"
   - "Fill down with sequence"
   - "Fill evenly between min and max"
3. **Import**: Import values from CSV or Excel files

Sources: [src/parametric.cpp:847-852](), [src/parametric.cpp:982-1035]()

### Setting the Number of Runs

The "Number of runs" control determines how many simulation runs to execute. Changing this value automatically updates the grid to add or remove rows.

Sources: [src/parametric.cpp:764-768]()

## Running Simulations

When the "Run simulations" button is clicked, the system:

1. Creates a `Simulation` object for each row in the grid
2. Configures each simulation with the specified input values
3. Executes simulations (multi-threaded if enabled)
4. Stores results in the `ParametricData.Runs` collection
5. Updates the grid to display output values

The `RunSimulations_multi()` method in `ParametricGridData` handles this process.

Sources: [src/parametric.cpp:770-772](), [src/parametric.cpp:134-136]()

## Visualizing Results

### Grid Display

After simulations complete, results are displayed in the parametric grid:
- Input columns show the values used for each run
- Output columns show the resulting values from each simulation
- Columns can be sorted by clicking headers
- Filtering can be applied to focus on specific data ranges

Sources: [src/parametric.cpp:800-840]()

### Graphs and Plots

Results can be visualized by right-clicking on output columns and selecting "Add plot". This creates graphical representations in the lower panel of the parametric viewer.

Multiple graph types are supported:
- Line plots (when varying one input)
- Bar charts
- Scatter plots (when varying multiple inputs)

Sources: [src/parametric.cpp:538-593](), [src/parametric.cpp:805-810]()

## Importing and Exporting Data

### Importing Data

Data can be imported from:
- CSV files
- Excel spreadsheets

The import functionality parses column headers to identify variables and maps values to the appropriate data types.

Sources: [src/parametric.cpp:714-733](), [src/parametric.cpp:1196-1394]()

### Exporting Data

Results can be exported in several formats:
- Copy to clipboard (for pasting into other applications)
- Save as CSV file
- Send to Excel (on Windows)
- Generate LK script for SDK tool

The export functionality preserves column headers and formats data appropriately for each output format.

Sources: [src/parametric.cpp:816-828](), [src/parametric.cpp:930-974]()

## Column Filtering

The system provides filtering capabilities to focus on specific data ranges:

```mermaid
graph TD
    subgraph "Column Filtering"
        RightClick["Right-Click Column Header"]
        FilterDialog["Filter Dialog"]
        Criteria["Filter Criteria:<br>- Less Than<br>- Greater Than<br>- Equal To"]
        Apply["Apply Filter"]
        Results["Filtered Results Display"]
    end
    
    RightClick --> FilterDialog
    FilterDialog --> Criteria
    Criteria --> Apply
    Apply --> Results
```

Filters can be:
- Applied to multiple columns simultaneously
- Cleared individually or all at once

Sources: [src/parametric.cpp:829-833](), [src/parametric.cpp:904-926]()

## Implementation Notes

### Data Exchange

The system uses a clear data flow path:
1. UI controls → `ParametricGridData`
2. `ParametricGridData` → `ParametricData`
3. `ParametricData` → `Simulation` objects (during execution)
4. Results flow back through the same path

Sources: [src/parametric.cpp:276-275]()

### Error Handling

The system includes validation for:
- Variable types (ensuring correct data types)
- Value ranges (validating within acceptable bounds)
- Special handling for library variable selections

Sources: [src/parametric.cpp:248-273]()

## Practical Usage Examples

A typical parametric analysis might involve:

1. Selecting module tilt and azimuth as input variables
2. Setting up a range of values for each (e.g., tilts from 0-45° in 5° increments)
3. Selecting annual energy and LCOE as output variables
4. Running simulations for all combinations
5. Creating plots showing how energy yield varies with tilt and azimuth
6. Exporting results to Excel for further analysis

This allows users to quickly identify optimal configurations and understand performance sensitivity to design parameters.

## Integration with Other SAM Systems

The parametric analysis system integrates with other SAM components:
- Uses the same `Case` and `Simulation` objects as the main simulation system
- Shares variable definitions with the input page system
- Supports visualization through the same graphing framework used elsewhere in SAM

Sources: [src/parametric.h:50-80](), [src/parametric.cpp:538-593]()

---

# Page: Stochastic Analysis

# Stochastic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json](api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json)
- [api/api_autogen/ui_form_extractor.cpp](api/api_autogen/ui_form_extractor.cpp)
- [api/api_autogen/ui_form_extractor.h](api/api_autogen/ui_form_extractor.h)
- [deploy/dummy.sam](deploy/dummy.sam)
- [deploy/runtime/reports/basic.samreport](deploy/runtime/reports/basic.samreport)
- [deploy/runtime/reports/mewave.samreport](deploy/runtime/reports/mewave.samreport)
- [deploy/runtime/reports/pv.samreport](deploy/runtime/reports/pv.samreport)
- [deploy/runtime/reports/pvbattery.samreport](deploy/runtime/reports/pvbattery.samreport)
- [deploy/runtime/ui/Electric Load Data.json](deploy/runtime/ui/Electric Load Data.json)
- [deploy/runtime/ui/Grid Outage.json](deploy/runtime/ui/Grid Outage.json)
- [deploy/runtime/ui/Utility Rate - Demand Charge.json](deploy/runtime/ui/Utility Rate - Demand Charge.json)
- [deploy/runtime/ui/Utility Rate - Energy Charge.json](deploy/runtime/ui/Utility Rate - Energy Charge.json)
- [deploy/runtime/ui/Utility Rate - Flat.json](deploy/runtime/ui/Utility Rate - Flat.json)
- [src/p50p90.cpp](src/p50p90.cpp)
- [src/p50p90.h](src/p50p90.h)
- [src/pvuncertainty.cpp](src/pvuncertainty.cpp)
- [src/pvuncertainty.h](src/pvuncertainty.h)
- [src/reports.cpp](src/reports.cpp)
- [src/reports.h](src/reports.h)
- [src/stochastic.cpp](src/stochastic.cpp)
- [src/stochastic.h](src/stochastic.h)
- [test/Run defaults diff.ipynb](test/Run defaults diff.ipynb)
- [test/requirements.txt](test/requirements.txt)
- [test/run_defaults_diff.py](test/run_defaults_diff.py)

</details>



## Purpose and Scope

The Stochastic Analysis system in SAM provides capabilities for uncertainty analysis through Monte Carlo simulation using Latin Hypercube Sampling (LHS). This enables users to define probability distributions for input variables, generate statistically significant samples, run multiple simulations, and analyze the sensitivity of outputs to inputs. 

This page documents the stochastic analysis system architecture, its components, and workflows. For information about specific uncertainty analysis implementations that build on this foundation, see:
- PV Uncertainty Analysis
- P50/P90 Analysis

Sources: [src/stochastic.h:33-301](), [src/stochastic.cpp:31-130]()

## System Architecture

The stochastic analysis system consists of several core components that work together to provide uncertainty and sensitivity analysis capabilities.

```mermaid
classDiagram
    class StochasticPanel {
        -Case* m_case
        -StochasticData m_sd
        -matrix_t~double~ m_input_data
        -matrix_t~stepresult~ m_regressions
        +UpdateFromSimInfo()
        +Simulate()
        +ComputeSamples()
    }
    
    class LHS {
        -std::vector~DistInfo~ m_dist
        -std::vector~CorrInfo~ m_corr
        -int m_npoints
        -int m_seedval
        +Reset()
        +Exec()
        +Distribution(type, name, params)
        +Correlate(name1, name2, corr)
        +Retrieve(name, values)
    }
    
    class Stepwise {
        -std::vector~datavec~ m_inputs
        -std::vector~double~ m_output_vec
        +Reset()
        +Exec()
        +SetInputVector(name, data)
        +SetOutputVector(data)
        +GetStatistics(name, R2, R2inc, SRC)
    }
    
    class StochasticData {
        +int Seed
        +int N
        +wxArrayString Outputs
        +wxArrayString InputDistributions
        +wxArrayString Correlations
        +Copy(StochasticData&)
        +Write(wxOutputStream&)
        +Read(wxInputStream&)
    }
    
    class InputDistDialog {
        +wxChoice* cboDistribution
        +wxNumericCtrl* nums[4]
        +wxStaticBitmap* pngDistribution
        +Setup(name, value, DistType, p0, p1, p2, p3)
    }
    
    StochasticPanel --> LHS : uses
    StochasticPanel --> Stepwise : uses
    StochasticPanel --> StochasticData : contains
    StochasticPanel ..> InputDistDialog : creates
    StochasticPanel --> "Case" : references
```

Sources: [src/stochastic.h:65-296](), [src/stochastic.cpp:60-296]()

## Workflow

The stochastic analysis workflow follows these key steps, from defining distributions to analyzing results:

```mermaid
flowchart TD
    A["User defines input distributions"] --> B["User selects output variables"]
    B --> C["LHS generates samples"]
    C --> D["Multiple simulations run with sample inputs"]
    D --> E["Stepwise regression analyzes results"]
    E --> F["Results displayed in data grid and graphs"]
    
    subgraph "Sample Generation"
        C --> C1["Apply correlation matrix"]
        C1 --> C2["Generate random samples"]
        C2 --> C3["Transform to target distributions"]
    end
    
    subgraph "Analysis"
        E --> E1["Calculate R² values"]
        E1 --> E2["Calculate incremental R² contributions"]
        E2 --> E3["Calculate standardized regression coefficients"]
    end
```

Sources: [src/stochastic.cpp:86-394](), [src/stochastic.cpp:446-634]()

## Core Components

### Latin Hypercube Sampling (LHS)

The `LHS` class implements the Latin Hypercube Sampling algorithm, which provides an efficient method for sampling from input distributions while ensuring good coverage of the probability space.

The sampler supports the following distribution types:

| ID | Distribution Type | Parameters |
|---|---|---|
| 0 | Uniform | Min, Max |
| 1 | Normal | Mean (μ), Std. Dev. (σ) |
| 2 | Lognormal | Mean, ErrorF |
| 3 | Lognormal-N | Mean, Std. Dev. |
| 4 | Triangular | A, B, C |
| 5 | Gamma | Alpha, Beta |
| 6 | Poisson | Lambda |
| 7 | Binomial | P, N |
| 8 | Exponential | Lambda |
| 9 | Weibull | Alpha (shape), Beta (scale) |
| 10 | UserCDF | N (number of points) |

Key features:
- Sample generation using Latin Hypercube Sampling
- Support for multiple distribution types
- Correlation between input variables
- Configurable number of samples
- Random seed control

Sources: [src/stochastic.h:65-115](), [src/stochastic.cpp:50-62](), [src/stochastic.cpp:66-344]()

### Stepwise Regression Analysis

The `Stepwise` class implements stepwise regression to analyze the sensitivity of output variables to input variables. It calculates several statistical metrics to quantify the impact of each input on the outputs:

- R² - Coefficient of determination
- R² incremental - The incremental contribution to R²
- SRC - Standardized Regression Coefficient

The stepwise regression process:
1. Collects all input and output variable data from simulations
2. Starts with the variable that explains the most variance
3. Progressively adds variables that explain the most remaining variance
4. Calculates statistics to quantify importance of each variable

Sources: [src/stochastic.h:117-147](), [src/stochastic.cpp:446-634]()

### Data Storage

The `StochasticData` class stores configuration and results for stochastic analysis:

- Sample size (N)
- Random seed value
- Output variable names
- Input distribution specifications
- Correlation specifications

All stochastic analysis settings can be saved and loaded through serialization methods.

Sources: [src/stochastic.h:149-165](), [src/stochastic.cpp:690-734]()

## User Interface

The `StochasticPanel` class provides the user interface for stochastic analysis, allowing users to:

1. Define input variables and their probability distributions
2. Select which output variables to analyze
3. Set correlations between input variables
4. Configure sample size and random seed
5. Run simulations and view results

The interface consists of:
- Lists for inputs, outputs, and correlations
- Controls for sample size and seed value
- Buttons for adding, editing, and removing variables
- Results display with data grid and statistics

```mermaid
flowchart TB
    UI["StochasticPanel UI"]
    
    subgraph "Input Configuration"
        I1["Input Variables List"]
        I2["Add Input Button"]
        I3["Edit Input Button"]
        I4["Remove Input Button"]
        I5["InputDistDialog"]
    end
    
    subgraph "Output Configuration"
        O1["Output Variables List"]
        O2["Add Output Button"]
        O3["Remove Output Button"]
    end
    
    subgraph "Correlation Configuration"
        C1["Correlations List"]
        C2["Add Correlation Button"]
        C3["Edit Correlation Button"]
        C4["Remove Correlation Button"]
    end
    
    subgraph "Simulation Controls"
        S1["Sample Size Control"]
        S2["Random Seed Control"]
        S3["Compute Samples Button"]
        S4["Run Simulations Button"]
    end
    
    subgraph "Results Display"
        R1["Data Grid"]
        R2["Statistics Grid"]
    end
    
    UI --> I1
    UI --> I2
    UI --> I3
    UI --> I4
    I2 --> I5
    I3 --> I5
    
    UI --> O1
    UI --> O2
    UI --> O3
    
    UI --> C1
    UI --> C2
    UI --> C3
    UI --> C4
    
    UI --> S1
    UI --> S2
    UI --> S3
    UI --> S4
    
    UI --> R1
    UI --> R2
```

Sources: [src/stochastic.cpp:207-296](), [src/stochastic.cpp:738-863]()

## Integration with SAM

The stochastic analysis system integrates with the broader SAM architecture in several ways:

```mermaid
flowchart LR
    subgraph "Core SAM Framework"
        Case["Case"]
        VarTable["Variable Tables"]
        Simulation["Simulation Engine"]
    end
    
    subgraph "Stochastic Analysis"
        StochasticPanel["StochasticPanel"]
        LHS["Latin Hypercube\nSampling"]
        Stepwise["Stepwise\nRegression"]
        
        StochasticPanel --> LHS
        StochasticPanel --> Stepwise
    end
    
    StochasticPanel --> Case : "accesses variables"
    Case --> VarTable : "contains"
    StochasticPanel --> Simulation : "creates and runs"
    
    subgraph "Related Analysis Tools"
        PVUncertainty["PV Uncertainty"]
        P50P90["P50/P90 Analysis"]
    end
    
    PVUncertainty --> StochasticPanel : "uses core functionality"
    P50P90 -.-> StochasticPanel : "similar approach"
```

Key integration points:
1. The `StochasticPanel` works with the `Case` object to access variable values and metadata
2. It creates and runs multiple `Simulation` instances with different input values
3. Results from simulations are collected and analyzed
4. Other specialized analysis tools build on the foundation provided by the stochastic system

Sources: [src/stochastic.cpp:207-246](), [src/stochastic.cpp:1165-1343]()

## Sample Generation Process

The sample generation process is a key part of the stochastic analysis system:

```mermaid
sequenceDiagram
    participant User
    participant StochasticPanel
    participant LHS
    participant Simulation
    participant Stepwise
    
    User->>StochasticPanel: Define input distributions
    User->>StochasticPanel: Select output variables
    User->>StochasticPanel: Set sample size
    User->>StochasticPanel: Click "Compute Samples"
    
    StochasticPanel->>LHS: Initialize with distributions
    StochasticPanel->>LHS: Set sample size
    StochasticPanel->>LHS: Set correlations
    StochasticPanel->>LHS: Execute()
    
    LHS-->>StochasticPanel: Return sample values
    
    User->>StochasticPanel: Click "Simulate"
    
    loop For each sample
        StochasticPanel->>Simulation: Create simulation
        StochasticPanel->>Simulation: Set input values from sample
        StochasticPanel->>Simulation: Run simulation
        Simulation-->>StochasticPanel: Return results
    end
    
    StochasticPanel->>Stepwise: Set input vectors
    StochasticPanel->>Stepwise: Set output vector
    StochasticPanel->>Stepwise: Execute regression
    
    Stepwise-->>StochasticPanel: Return sensitivity statistics
    StochasticPanel-->>User: Display results
```

Sources: [src/stochastic.cpp:1165-1343](), [src/stochastic.cpp:446-634]()

## External Tools

The stochastic analysis system uses external binary tools for sampling and regression analysis:

1. **LHS Binary** - Sandia's Latin Hypercube Sampling program
   - Located in the SAM runtime bin directory (`lhs.exe` on Windows, `lhs.bin` on other platforms)
   - Reads input files in a specific format
   - Generates sample values according to specified distributions
   - Supports correlations between variables

2. **Stepwise Binary** - Statistical regression analysis tool
   - Located in the SAM runtime bin directory (`stepwise.exe` on Windows, `stepwise.bin` on other platforms)
   - Takes input and output data files
   - Performs stepwise regression
   - Outputs statistical metrics

These tools are executed as separate processes and communicate through files.

Sources: [src/stochastic.cpp:47-52](), [src/stochastic.cpp:90-246](), [src/stochastic.cpp:441-458]()

## Implementation Details

### Distribution Management

The `LHS` class manages distributions through these key methods:

- `Distribution(type, name, params)` - Defines a distribution type and parameters
- `Correlate(name1, name2, corr)` - Sets correlations between variables
- `Remove(name)` - Removes a distribution
- `RemoveCorrelation(name1, name2)` - Removes a correlation
- `Retrieve(name, values)` - Gets the generated sample values

Sources: [src/stochastic.h:84-86](), [src/stochastic.cpp:358-397]()

### Statistics Calculation

The `Stepwise` class calculates key statistics:

- R² (coefficient of determination) - Measures the proportion of variance in the output that can be explained by input variables
- Incremental R² - The additional variance explained by each input variable
- SRC (Standardized Regression Coefficient) - The standardized impact of input variables on output

Sources: [src/stochastic.h:130-131](), [src/stochastic.cpp:674-686]()

## Usage Workflow

A typical workflow for using stochastic analysis in SAM:

1. Open the Stochastic Analysis tab for a case
2. Add input variables and define their probability distributions
3. Add output variables to analyze
4. Set correlations between inputs if needed
5. Set the number of samples (higher is more accurate but slower)
6. Click "Compute Samples" to generate input values
7. Click "Run Simulations" to execute all simulations
8. View results in the data grid and statistics grid
9. Interpret which inputs have the most impact on outputs based on the regression statistics

Sources: [src/stochastic.cpp:207-246](), [src/stochastic.cpp:1165-1343]()

## Development Considerations

When extending or modifying the stochastic analysis system, consider:

1. The external tools (LHS and Stepwise) have specific input/output file formats
2. The distribution types are fixed and defined in `lhs_dist_names`
3. The UI components rely on the underlying statistical functions
4. The system manages potentially large datasets (samples × variables)
5. Simulation runs can be time-consuming for large sample sizes

Sources: [src/stochastic.cpp:50-62](), [src/stochastic.cpp:86-394]()

---

# Page: Automated Testing System

# Automated Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Sandia/COPYRIGHT.txt](Sandia/COPYRIGHT.txt)
- [Sandia/LICENSE.txt](Sandia/LICENSE.txt)
- [api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json](api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json)
- [api/api_autogen/ui_form_extractor.cpp](api/api_autogen/ui_form_extractor.cpp)
- [api/api_autogen/ui_form_extractor.h](api/api_autogen/ui_form_extractor.h)
- [deploy/dummy.sam](deploy/dummy.sam)
- [deploy/test_script_ow.lk](deploy/test_script_ow.lk)
- [src/pvuncertainty.cpp](src/pvuncertainty.cpp)
- [src/pvuncertainty.h](src/pvuncertainty.h)
- [test/Run defaults diff.ipynb](test/Run defaults diff.ipynb)
- [test/requirements.txt](test/requirements.txt)
- [test/run_defaults_diff.py](test/run_defaults_diff.py)
- [test_results_linux64.csv](test_results_linux64.csv)
- [test_results_osx64.csv](test_results_osx64.csv)
- [test_results_win64.csv](test_results_win64.csv)

</details>



The SAM Automated Testing System is a comprehensive framework designed to validate SAM's functionality across different technology models, financial configurations, and operating systems. This system ensures consistent behavior across platforms, detects regressions during development, and verifies that changes to one component don't adversely affect others.

## Overview of the Testing Architecture

SAM's automated testing system consists of several integrated components that work together to validate the software across Linux, macOS, and Windows platforms. This cross-platform approach ensures that SAM behaves consistently regardless of the user's operating system.

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        GHA["GitHub Actions\nWorkflow"]
        CI{{"CI Triggers"}}
        CI -->|"Push/PR"| GHA
    end
    
    subgraph "Test Execution"
        TestScript["LK Test Script\n(test_script_ow.lk)"]
        GHA --> |"Run on all\nplatforms"| TestScript
        TestScript --> ResultsFiles["Platform-specific\nResults Files\n(.csv)"]
    end
    
    subgraph "Results Validation"
        ResultsFiles --> CompareScript["Comparison Script\n(compare_lk_test_output.py)"]
        CompareScript --> CompResults["Cross-platform\nResults Comparison"]
        
        ResultsFiles --> DefaultsDiff["Defaults Difference Check\n(run_defaults_diff.py)"]
        DefaultsDiff --> VersionDiff["Version Difference\nJSON Report"]
    end
```

Sources: [.github/workflows/ci.yml:1-583](), [deploy/test_script_ow.lk:1-113]()

## Core Testing Components

### Test Script Execution

The primary test script (`test_script_ow.lk`) is a LK script that methodically tests all technology and financing combinations. For each valid combination, it:

1. Creates a case with the specified technology and financing options
2. Loads default values for the configuration
3. Runs a simulation
4. Records key performance metrics (annual energy output, LCOE, etc.)
5. Captures any warning or error messages

```mermaid
flowchart TB
    Start["Start Testing"] --> LoadConfig["Load Technology/\nFinancing Configuration"]
    LoadConfig --> LoadDefaults["Load Default Values"]
    LoadDefaults --> CheckDefaults{"Defaults\nOK?"}
    CheckDefaults -->|"No"| HandleDefaults["Log Default\nError"]
    CheckDefaults -->|"Yes"| RunSim["Run Simulation"]
    HandleDefaults --> NextConfig
    RunSim --> CheckSim{"Simulation\nOK?"}
    CheckSim -->|"No"| LogError["Log Simulation\nError"]
    CheckSim -->|"Yes"| RecordResults["Record Results\n(energy, LCOE, etc.)"]
    LogError --> NextConfig
    RecordResults --> NextConfig["Move to Next\nConfiguration"]
    NextConfig --> CheckMoreConfigs{"More\nConfigs?"}
    CheckMoreConfigs -->|"Yes"| LoadConfig
    CheckMoreConfigs -->|"No"| WriteEOF["Write EOF Marker"]
    WriteEOF --> End["End Testing"]
```

Sources: [deploy/test_script_ow.lk:1-113]()

### Platform-Specific Results

The test script generates a CSV file containing test results for each platform. The naming convention follows `test_results_[platform].csv`, where platform can be:
- `win64` for Windows
- `linux64` for Linux
- `osx64` for macOS

Each results file contains the following columns:

| Column | Description |
|--------|-------------|
| TECHNOLOGY | The technology model being tested (e.g., "Flat Plate PV", "PVWatts") |
| FINANCING | The financing model being tested (e.g., "Residential", "Commercial") |
| ANNUAL_OUTPUT | Annual energy output from the simulation |
| LCOE_NOM | Nominal Levelized Cost of Energy |
| LPPA_NOM | Nominal Levelized PPA price |
| MESSAGES | Warning or error messages from the simulation |

Sources: [test_results_win64.csv:1-10](), [test_results_linux64.csv:1-10](), [test_results_osx64.csv:1-10]()

## Continuous Integration Workflow

The automated testing system is integrated with GitHub Actions to run tests automatically on code changes. The CI workflow is defined in `.github/workflows/ci.yml` and performs the following steps:

1. **Setup Build Environment** - Configures the build environment for each platform
2. **Build Dependencies** - Builds LK, WEX, and SSC libraries
3. **Build SAM** - Compiles SAM with the built dependencies
4. **Run Tests** - Executes the test script (`test_script_ow.lk`)
5. **Compare Results** - Compares test results against reference values and across platforms
6. **Generate Reports** - Creates detailed reports highlighting any discrepancies

```mermaid
flowchart TD
    PR["Push or PR\nTriggered"] --> |"Start CI"| Setup

    subgraph "For Each Platform (Linux, macOS, Windows)"
        Setup["Setup Build\nEnvironment"] --> BuildDeps["Build Dependencies\n(LK, WEX, SSC)"]
        BuildDeps --> BuildSAM["Build SAM"]
        BuildSAM --> RunTests["Run Test Script"]
        RunTests --> GenResults["Generate\nResults File"]
    end

    GenResults --> CompareResults["Compare Results\nAcross Platforms"]
    CompareResults --> RunDiffChecker["Run Defaults\nDifference Checker"]
    RunDiffChecker --> UploadArtifacts["Upload Results\nas Artifacts"]
    UploadArtifacts --> ReportStatus["Report CI Status"]
```

Sources: [.github/workflows/ci.yml:1-583]()

### Cross-Platform Result Comparison

The system includes a Python script (`compare_lk_test_output.py`) that compares test results across platforms to ensure consistent behavior. This comparison is crucial for detecting platform-specific issues.

Key aspects of the comparison:
- Verifies that all technology/financing combinations produce similar results
- Checks for platform-specific failures or warnings
- Tolerates small numerical differences due to platform-specific floating-point implementations
- Flags significant discrepancies for developer attention

Sources: [.github/workflows/ci.yml:180-185]()

## Testing for Default Value Changes

The system includes a specialized testing component that compares SAM defaults with SSC variables between versions. This helps track changes that might affect users upgrading from previous versions.

The `run_defaults_diff.py` script performs the following checks:

1. Downloads the previous SAM release for comparison
2. Extracts default configuration files from both versions
3. Identifies added, removed, or modified default configurations
4. Detects changes to default values
5. Generates a JSON report documenting all changes

```mermaid
flowchart TD
    Start["Start Defaults\nDiff Check"] --> GetOldRelease["Get Previous\nSAM Release"]
    GetOldRelease --> ExtractDefaults["Extract Default\nConfiguration Files"]
    ExtractDefaults --> CompareConfigs["Compare Default\nConfigurations"]
    CompareConfigs --> CheckAddedConfigs["Check for New\nConfigurations"]
    CompareConfigs --> CheckRemovedConfigs["Check for Removed\nConfigurations"]
    CompareConfigs --> CompareValues["Compare Default\nValues"]
    CheckAddedConfigs --> GenerateReport["Generate JSON\nReport"]
    CheckRemovedConfigs --> GenerateReport
    CompareValues --> GenerateReport
    GenerateReport --> End["End Defaults\nDiff Check"]
```

Sources: [test/run_defaults_diff.py:1-328]()

## Uncertainty Analysis Testing

The system also includes specialized testing for uncertainty analysis in PV systems. The `PVUncertainty` module tests the stochastic simulation capabilities, which are important for assessing the impact of various uncertainties on PV system performance.

Key aspects tested include:
- Source uncertainty distributions
- Interannual variability
- Combined uncertainty effects
- P-value calculations

Sources: [src/pvuncertainty.cpp:272-330](), [src/pvuncertainty.h:127-181]()

## Test Coverage and Configuration

The automated testing system covers a comprehensive matrix of technology models and financing options:

| Technology Category | Models Tested |
|---------------------|---------------|
| Photovoltaic | Flat Plate PV, PVWatts, HCPV, PV Battery |
| Energy Storage | Standalone Battery, ETES, PTES |
| Concentrating Solar Power | Physical Trough, Empirical Trough, MSPT, MSLF |

Each technology model is tested with all compatible financing options, creating a comprehensive test matrix that ensures broad coverage of SAM's functionality.

Sources: [test_results_win64.csv:1-87](), [test_results_linux64.csv:1-87](), [test_results_osx64.csv:1-87]()

## PR Testing Checklist

The pull request template includes a testing-related checklist that maintainers should complete when submitting changes:

- Whether new tests have been written
- Expected changes in unit tests or test speed
- Expected changes in test results files

This ensures that testing implications are considered for every code change.

Sources: [.github/pull_request_template.md:17-23]()

## Extending the Testing System

To add new tests to the system, developers should:

1. Update the test script to include the new technology or financing option
2. Create reference result files for each platform
3. Update the test comparison scripts if necessary
4. Document expected test results in pull requests

When adding a new compute module or modifying an existing one, changes to the defaults difference checker may also be required.

Sources: [.github/pull_request_template.md:25-31]()

## Integration with the SAM Development Process

The automated testing system is a critical component of SAM's development process. All pull requests must pass the automated tests before they can be merged, ensuring that code changes don't introduce regressions.

The system also helps maintain compatibility between SAM and its dependencies (LK, WEX, and SSC) by testing with matching branches of these repositories.

Sources: [.github/workflows/ci.yml:69-88]()

---

# Page: User Interface Components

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

# Page: Input Pages

# Input Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/geotools.cpp](src/geotools.cpp)
- [src/gridsupport.cpp](src/gridsupport.cpp)
- [src/gridsupport.h](src/gridsupport.h)
- [src/inputpage.cpp](src/inputpage.cpp)
- [src/inputpage.h](src/inputpage.h)
- [src/lossadj.cpp](src/lossadj.cpp)
- [src/lossadj.h](src/lossadj.h)
- [src/materials.h](src/materials.h)
- [src/parametric.cpp](src/parametric.cpp)
- [src/parametric.h](src/parametric.h)
- [src/shadingfactors.cpp](src/shadingfactors.cpp)
- [src/shadingfactors.h](src/shadingfactors.h)
- [src/uiobjects.cpp](src/uiobjects.cpp)
- [src/urdb.cpp](src/urdb.cpp)
- [src/urdb.h](src/urdb.h)
- [src/variablegrid.cpp](src/variablegrid.cpp)
- [src/variablegrid.h](src/variablegrid.h)
- [src/widgets.cpp](src/widgets.cpp)
- [src/widgets.h](src/widgets.h)

</details>



## Purpose and Scope

Input Pages in SAM serve as the interactive interface allowing users to configure simulation parameters. These pages present related variables for specific aspects of a simulation model (such as weather data, module specifications, financing options) through appropriate UI controls that handle data validation, formatting, and dependencies.

This document explains how the Input Pages system is implemented, including how UI controls connect to the variable system, how user inputs trigger recalculations, and how the system handles different types of variables and specialized controls.

For information about the overall variable system, see [Variable System](#2.2). For details on how simulation results are displayed, see [Results System](#2.3).

## Input Page Architecture

The core class for input pages is `ActiveInputPage`, which extends `wxPanel`. Each input page loads a form definition that specifies the UI controls and their layout.

```mermaid
classDiagram
    class ActiveInputPage {
        -wxUIFormData* m_formData
        -CaseWindow* m_cwin
        -Case* m_case
        -size_t m_ndxHybrid
        +Initialize()
        +OnNativeEvent()
        +DataExchange()
        +FindActiveObject()
    }
    
    ActiveInputPage --> "1" wxUIFormData : "contains"
    ActiveInputPage --> "1" Case : "updates"
    ActiveInputPage --> "1" CaseWindow : "belongs to"
    
    class wxUIFormData {
        +GetObjects()
        +Find(name)
        +Attach(window)
    }
    
    wxUIFormData --> "*" wxUIObject : "contains"
    
    class wxUIObject {
        +GetName()
        +GetTypeName()
        +IsNativeObject()
        +GetNative()
        +OnNativeEvent()
    }
    
    class Case {
        +Values(ndx)
        +Variables(ndx)
        +Equations(ndx)
        +Recalculate()
    }
```

Sources: [src/inputpage.h:34-70](), [src/inputpage.cpp:114-149]()

## Data Flow and Synchronization

When a user interacts with an input page control, a sophisticated data flow ensures the simulation model is updated and any dependent calculations are performed:

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Control"
    participant IP as "ActiveInputPage"
    participant Var as "Variable System"
    participant Eqn as "Equation System"
    participant Sim as "Simulation"
    
    User->>UI: "Changes value"
    UI->>IP: "wxEvent"
    IP->>IP: "OnNativeEvent()"
    IP->>IP: "DataExchange(OBJ_TO_VAR)"
    IP->>Var: "Update variable value"
    IP->>Eqn: "Recalculate()"
    Eqn->>Var: "Update dependent variables"
    Var-->>Sim: "Variables ready for simulation"
    Eqn->>IP: "Notify calculated values changed"
    IP->>UI: "Update UI controls"
```

The `DataExchange` method is central to this process, handling bidirectional transfer of data between UI controls and variables based on their types.

Sources: [src/inputpage.cpp:381-412](), [src/variablegrid.cpp:468-492]()

## UI Controls and Variable Types

SAM provides a variety of specialized UI controls to edit different types of variables:

| Variable Type | UI Controls | Purpose |
|---------------|-------------|---------|
| VV_NUMBER | Numeric, Choice, Slider | Simple numeric inputs |
| VV_STRING | TextEntry, SearchListBox, Library | Text and selection inputs |
| VV_ARRAY | DataArray, MonthlyFactor, SchedNumeric | 1D array inputs |
| VV_MATRIX | DataMatrix, ShadingFactors | 2D array inputs |
| VV_TABLE | TableData, LossAdjustment | Key-value collections |

The `ActiveInputPage::Initialize` method sets up UI controls based on variable metadata, including:
- Setting choice/list options from variable IndexLabels
- Configuring calculated variables as read-only with distinctive styling
- Setting up library-based search lists
- Transferring initial values from variables to controls

Sources: [src/inputpage.cpp:199-288](), [src/widgets.h:34-580]()

## Specialized Input Controls

SAM implements numerous specialized input controls to handle complex data types:

### SchedNumeric

The `AFSchedNumeric` control allows switching between a single value and a schedule of values (an array):

```mermaid
graph TB
    SN["SchedNumeric Control"]
    SN --> Fixed["Fixed Value Mode"]
    SN --> Schedule["Schedule Mode"]
    Schedule --> Editor["Schedule Editor Dialog"]
    Editor --> Grid["Data Grid"]
    Editor --> CopyPaste["Copy/Paste Functions"]
```

Sources: [src/widgets.h:63-109](), [src/widgets.cpp:57-413]()

### MonthlyFactor

The `AFMonthlyFactorCtrl` presents 12 monthly values through a grid-based editor:

```mermaid
graph TB
    MF["MonthlyFactor Control"]
    MF --> Button["Edit Button"]
    Button --> Dialog["Monthly Factor Dialog"]
    Dialog --> Grid["Month/Value Grid"]
    Dialog --> ApplyValue["Single Value Apply"]
```

Sources: [src/widgets.h:143-158](), [src/widgets.cpp:548-712]()

### ShadingFactors

The `ShadingButton` provides editors for PV system shading factors with multiple formats:

```mermaid
graph TB
    SF["ShadingFactors Control"]
    SF --> Button["Edit Button"]
    Button --> Dialog["Shading Editor Dialog"]
    Dialog --> Tab1["Month-by-Hour Table"]
    Dialog --> Tab2["Azimuth/Altitude Table"]
    Dialog --> Tab3["Diffuse Shading"]
    Dialog --> Tab4["Hourly Shading"]
    Tab4 --> Import["Import/Export Functions"]
```

Sources: [src/shadingfactors.h:54-100](), [src/shadingfactors.cpp:55-237]()

## Event Handling and Callbacks

The input page system supports an event handling and callback mechanism. When a variable changes, SAM can execute custom logic defined in LK scripts:

```mermaid
sequenceDiagram
    participant UI as "UI Control"
    participant IP as "ActiveInputPage"
    participant Case as "Case"
    participant LK as "LK Script Engine"
    
    UI->>IP: "wxEvent"
    IP->>Case: "VariableChanged()"
    Case->>Case: "Recalculate()"
    Case->>LK: "Execute on_change callback"
    LK->>IP: "Query/update other variables"
    LK->>UI: "Update UI elements"
```

The `UICallbackContext` class provides the environment for these callbacks, giving scripts access to the input page and case. Callbacks can validate inputs, set related variables, show/hide UI elements, perform calculations, and provide user feedback.

Sources: [src/inputpage.cpp:482-504](), [src/inputpage.h:50-57]()

## UI Object System

The UI controls in SAM are built using a custom object system that extends wxWidgets. Each control is represented by a `wxUIObject` that can create native wxWidgets controls:

```mermaid
graph TD
    subgraph "UI Object System"
        UIBase["wxUIObject Base Class"]
        UIForm["wxUIFormData"]
        
        UIBase --> Numeric["wxUINumericObject"]
        UIBase --> Text["wxUITextObject"]
        UIBase --> Check["wxUICheckBoxObject"]
        UIBase --> Choice["wxUIChoiceObject"]
        UIBase --> SchedNum["wxUISchedNumericObject"]
        UIBase --> MonthFac["wxUIMonthlyFactorObject"]
        UIBase --> DataArr["wxUIDataArrayObject"]
        UIBase --> Shading["wxUIShadingFactorsObject"]
        
        UIForm --> "*" UIBase
    end
```

This system allows for:
1. Serialization of UI forms to/from files
2. Dynamic creation of UI controls
3. Customized drawing and behavior for specialized controls
4. Consistent handling of properties and events

Sources: [src/uiobjects.cpp:61-131](), [src/widgets.h:33-580]()

## Variable Grid Integration

In addition to the primary input pages, SAM provides a tabular view of variables through the `VariableGrid` system. This allows for:
1. Viewing all variables in a case
2. Comparing variables across multiple cases
3. Bulk editing of variables
4. Sorting and filtering variables

The `VariableGridData` class handles data exchange between the grid and the underlying variables, using the same principles as the input page system.

Sources: [src/variablegrid.h:68-105](), [src/variablegrid.cpp:58-110]()

## Input Pages in the SAM Architecture

Input pages are part of the core application framework, serving as the primary interface between users and the simulation model:

```mermaid
graph TB
    User --> MainWindow["Main Window"]
    MainWindow --> CaseWindow["Case Window"]
    
    subgraph "Case Window Components"
        CaseWindow --> InputPages["Input Pages\n(ActiveInputPage)"]
        CaseWindow --> ResultsViewer["Results Viewer"]
        
        InputPages --> UIControls["UI Controls\n(wxUIObject)"]
        UIControls --> Variables["Variable System\n(VarTable)"]
        Variables --> Equations["Equation System\n(EqnFastLookup)"]
        Equations --> Variables
        
        Variables --> Simulation["Simulation Engine"]
        Simulation --> Results["Simulation Results"]
        Results --> ResultsViewer
    end
```

Input pages provide an intuitive interface to the underlying variable system, which powers the simulation engine.

Sources: [src/inputpage.cpp:114-137](), [src/inputpage.h:34-70]()

## Hybrid System Support

SAM supports "hybrid" systems that combine multiple technology components (e.g., PV + battery storage). The input page system handles this through the `m_ndxHybrid` parameter, which identifies which set of variables a particular input page affects.

When a variable changes on an input page:
1. The appropriate variable table is updated based on `m_ndxHybrid`
2. Related variables in other tables may be updated through dependency tracking
3. UI objects on multiple input pages may be refreshed to show updated values

Sources: [src/inputpage.cpp:381-474](), [src/variablegrid.cpp:227-264]()

## Conclusion

The Input Pages system is the foundation of SAM's user interface, allowing complex simulation models to be configured through intuitive controls. It handles data validation, formatting, and dependencies, ensuring the simulation model is always in a consistent state. The system is highly extensible, supporting a wide variety of input types and custom logic through callbacks.

Sources: [src/inputpage.cpp:114-149](), [src/inputpage.h:34-70]()

---

# Page: Results Viewer

# Results Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/reports/basic.samreport](deploy/runtime/reports/basic.samreport)
- [deploy/runtime/reports/mewave.samreport](deploy/runtime/reports/mewave.samreport)
- [deploy/runtime/reports/pv.samreport](deploy/runtime/reports/pv.samreport)
- [deploy/runtime/reports/pvbattery.samreport](deploy/runtime/reports/pvbattery.samreport)
- [deploy/runtime/ui/Electric Load Data.json](deploy/runtime/ui/Electric Load Data.json)
- [deploy/runtime/ui/Grid Outage.json](deploy/runtime/ui/Grid Outage.json)
- [deploy/runtime/ui/Utility Rate - Demand Charge.json](deploy/runtime/ui/Utility Rate - Demand Charge.json)
- [deploy/runtime/ui/Utility Rate - Energy Charge.json](deploy/runtime/ui/Utility Rate - Energy Charge.json)
- [deploy/runtime/ui/Utility Rate - Flat.json](deploy/runtime/ui/Utility Rate - Flat.json)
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
- [src/p50p90.cpp](src/p50p90.cpp)
- [src/p50p90.h](src/p50p90.h)
- [src/reports.cpp](src/reports.cpp)
- [src/reports.h](src/reports.h)
- [src/results.cpp](src/results.cpp)
- [src/results.h](src/results.h)
- [src/script.cpp](src/script.cpp)
- [src/simulation.cpp](src/simulation.cpp)
- [src/simulation.h](src/simulation.h)
- [src/stochastic.cpp](src/stochastic.cpp)
- [src/stochastic.h](src/stochastic.h)
- [src/variables.cpp](src/variables.cpp)
- [src/variables.h](src/variables.h)

</details>



The Results Viewer is a central component of SAM that enables users to visualize, analyze, and export simulation results in various formats. It presents all the data generated from running a simulation through an organized, tabbed interface with multiple specialized views.

## Architecture Overview

The Results Viewer is implemented as a tabbed interface component that provides various views of simulation results. It's designed to display the outputs of simulation runs in different formats for easy analysis.

```mermaid
classDiagram
    direction TB
    
    class "ResultsViewer" {
        -Simulation* m_sim
        -wxArrayString m_outputList
        -std::vector<wxDVTimeSeriesDataSet*> m_tsDataSets
        +Setup(Simulation* sim)
        +Clear()
        +GetDViewState()
        +SetDViewState()
    }
    
    class "Case" {
        -Simulation m_baseCase
        +BaseCase(): Simulation&
    }
    
    class "CaseWindow" {
        -ResultsViewer* m_baseCaseResults
        -Case* m_case
        +RunBaseCase(): bool
        +UpdateResults()
    }
    
    class "Simulation" {
        -VarTable m_outputs
        -wxArrayString m_outputList
        -Case* m_case
        +GetOutput(wxString): VarValue*
        +Clear()
        +ListOutputs(): wxArrayString
    }
    
    class "VarTable" {
        +Get(wxString): VarValue*
        +ListAll(): wxArrayString
    }
    
    class "VarValue" {
        +Type(): int
        +AsString(): wxString
        +Value(): double
    }
    
    CaseWindow --> "1" ResultsViewer: contains
    CaseWindow --> "1" Case: references
    ResultsViewer --> "1" Simulation: references
    Case --> "1" Simulation: contains base case
    Simulation --> "1" VarTable: has outputs
    VarTable --> "*" VarValue: contains
```

Sources: [src/results.cpp:410-551](), [src/results.h:98-167](), [src/casewin.cpp:166-546]()

The Results Viewer integrates with the broader SAM application through these key relationships:
- It receives data from a `Simulation` object which contains the results of model calculations
- It's housed within a `CaseWindow` which represents a complete SAM case
- It organizes variables based on their data type and structure for presentation

## User Interface Components

The Results Viewer contains multiple tabs, each specializing in a different way of viewing or analyzing results:

```mermaid
graph TB
    RV["ResultsViewer"]
    
    RV --> Summary["Summary View<br>(Metrics and Key Results)"]
    RV --> DataTables["Data Tables<br>(Tabular Browser)"]
    RV --> Losses["Loss Diagram<br>(Energy Flow Visualization)"]
    RV --> Graphs["Graphs<br>(Custom Plot Viewer)"]
    RV --> CashFlow["Cash Flow<br>(Financial Tables)"]
    RV --> TimeSeries["Time Series<br>(Temporal Data)"]
    RV --> Profiles["Profiles<br>(Daily/Monthly Patterns)"]
    RV --> Statistics["Statistics<br>(Statistical Analysis)"]
    RV --> HeatMap["Heat Map<br>(2D Visualization)"]
    RV --> PdfCdf["PDF/CDF<br>(Probability Distributions)"]
    RV --> Messages["Notices<br>(Simulation Messages)"]
    
    classDef viewTab fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Summary,DataTables,Losses,Graphs,CashFlow,TimeSeries,Profiles,Statistics,HeatMap,PdfCdf,Messages viewTab
```

Sources: [src/results.cpp:410-550](). [src/results.cpp:393-408]()

The individual pages are implemented as specialized controls:

| Tab | Control Type | Purpose |
|-----|--------------|---------|
| Summary | `wxSnapLayout` | Displays key performance metrics and summary data |
| Data Tables | `TabularBrowser` | Shows data in a customizable tabular format |
| Losses | `LossDiagramCtrl` | Visualizes energy flow and losses through the system |
| Graphs | `GraphViewer` | Shows custom-defined graphs from simulation results |
| Cash Flow | Panel with grid controls | Displays financial cashflows and depreciation tables |
| Time Series | `wxDVTimeSeriesCtrl` | Shows time-dependent data in line chart format |
| Profiles | `wxDVProfileCtrl` | Displays daily and monthly data profiles |
| Statistics | `wxDVStatisticsTableCtrl` | Provides statistical analysis of results |
| Heat Map | `wxDVDMapCtrl` | Shows data in a 2D color-mapped visualization |
| PDF/CDF | `wxDVPnCdfCtrl` | Displays probability distribution functions |
| Messages | `wxTextCtrl` | Shows notices and messages from the simulation |

Sources: [src/results.cpp:415-550]()

## Data Flow

The Results Viewer relies on data from the simulation system, which it then processes and displays across its various views.

```mermaid
flowchart TB
    subgraph "Simulation Process"
        Case["Case<br>(Model Configuration)"] --> RunSim["Run Simulation"]
        RunSim --> SimData["Simulation Object<br>(Output Data)"]
    end
    
    SimData --> |"Setup()"| ResultsViewer["Results Viewer"]
    
    subgraph "Data Processing"
        ResultsViewer --> PopulateList["Populate Selection List<br>(Variable Organization)"]
        PopulateList --> SetupViews["Setup View Components"]
    end
    
    subgraph "User Interaction"
        SetupViews --> UserSelect["User Selects Variables"]
        UserSelect --> DisplayData["Display Data in Views"]
        DisplayData --> ExportOptions["Export Data (CSV/Excel/Clipboard)"]
    end
```

Sources: [src/results.cpp:553-618](). [src/casewin.cpp:502-508](), [src/results.cpp:111-360]()

The key steps in the data flow process:

1. A simulation is run through the `Case` object, generating result data
2. The `ResultsViewer` is updated via its `Setup()` method with the simulation results
3. Variables from the simulation are organized into groups based on their structure (single values, time series, matrix data, etc.)
4. The various view components are populated with the available data
5. Users can select specific variables to view in each component
6. Data can be exported to various formats

## Variable Selection and Organization

The Results Viewer organizes variables into logical groups to help users navigate the large number of outputs from a simulation.

### Variable Grouping Logic

Variables are primarily organized by their data structure:

- **Single Values**: Individual numeric values like total annual energy or LCOE
- **Monthly Data**: Values with 12 data points (one per month)
- **Hourly Data**: Values with 8,760 data points (one per hour of year)
- **Annual Data**: Year-by-year values for multi-year analyses
- **Matrix Data**: Two-dimensional data sets
- **Other time intervals**: 15-minute data, sub-hourly data, etc.

Special groups can also be defined with UI hints in the variable metadata for domain-specific organization, such as:
- Electricity Rate Data by Tier and Period
- Electricity Rate Data by Year
- Wind Turbine Power Curve Data

Sources: [src/results.cpp:111-205](). [src/results.cpp:205-360]()

### Selection Mechanism

The Results Viewer provides a hierarchical selection interface that allows users to:

1. Browse variables by group
2. Search for specific variables
3. Select multiple variables for comparison
4. Change variable selections dynamically

The selection interface is implemented through the `wxDVSelectionListCtrl` class and populated by the `PopulateSelectionList()` function.

Sources: [src/results.cpp:111-360]()

## Result Views in Detail

### Summary View

The Summary view displays key performance metrics and project overview information. It's implemented as a flexible layout that can be customized for different technology types.

Sources: [src/results.cpp:415-416]()

### Data Tables

The Data Tables view (`TabularBrowser`) provides a tabular representation of simulation variables. It allows users to:
- Select variables to view
- View data in a spreadsheet-like interface
- Sort and filter data
- Export data to external formats

Sources: [src/results.cpp:423-424]()

### Loss Diagram

The Loss Diagram visualizes energy flows and losses through the system. It's particularly useful for PV and CSP systems to understand where energy is lost in the conversion process.

Sources: [src/results.cpp:426-429]()

### Graphs

The Graphs view displays predefined and custom graphs created from simulation variables. It's implemented through the `GraphViewer` class which enables interactive plot manipulation.

Sources: [src/results.cpp:431-432]()

### Cash Flow

The Cash Flow view provides detailed financial tables showing:
- Annual cash flows
- Depreciation schedules
- Financial metrics over the project lifetime

It includes export options to:
- Copy to clipboard
- Save as CSV
- Send to Excel (with or without equations)

Sources: [src/results.cpp:435-500]()

### Time Series

The Time Series view displays time-dependent data in line chart format. It's particularly useful for visualizing:
- Hourly energy production
- Resource availability
- System performance over time
- Battery state of charge for storage systems

The view supports:
- Multiple variables on the same plot
- Y-axis scaling
- Zooming and panning
- Stacked area plots for energy flow visualization

Sources: [src/results.cpp:504-507](), [src/results.cpp:627-734]()

### Other Specialized Views

- **Profiles**: Shows daily and monthly data patterns
- **Statistics**: Provides statistical analysis of data
- **Heat Map**: Displays data as a 2D color-mapped visualization (e.g., hourly data by month and hour)
- **PDF/CDF**: Shows probability distribution functions, useful for stochastic analyses
- **Technology-specific views**: Special views for specific technologies (e.g., Uncertainties for PV)

Sources: [src/results.cpp:512-545]()

## State Management

The Results Viewer implements a state management system that allows view preferences to be saved and restored. This includes:

- Selected variables in each view
- Axis ranges and zoom levels
- Display options
- Other user preferences

The state is captured through the `GetDViewState()` method and can be restored using `SetDViewState()`. This allows for persistence of user preferences between sessions.

Sources: [src/results.cpp:553-837]()

## Export Capabilities

The Results Viewer provides multiple ways to export data for external analysis:

### Cash Flow Export

- **Copy to clipboard**: Copy formatted table data for pasting into other applications
- **Save as CSV**: Export data in comma-separated values format
- **Send to Excel**: Direct export to Microsoft Excel (Windows only)
- **Send to Excel with Equations**: Export with formulas intact (Windows only)

Sources: [src/results.cpp:479-485]()

### Table Data Export

The tabular browser provides similar export capabilities for all tabular data:
- Copy to clipboard
- Export to CSV
- Send to Excel

### Integration with Reports

The Results Viewer data can also be used in SAM's reporting system to generate PDF reports based on templates, which incorporate key data and visualizations.

Sources: [src/casewin.cpp:531-636]()

## Conclusion

The Results Viewer is a comprehensive system for visualizing and analyzing simulation results in SAM. It provides a wide range of visualization types optimized for different kinds of data, from single values to complex time series. Its flexible architecture allows for customization and extension to support different technology models, while maintaining a consistent user experience.

The component works closely with the Simulation and Case systems to ensure that users have access to all relevant output data in formats that facilitate analysis and decision-making.

---

# Page: 3D Shading Tool

# 3D Shading Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shadecalc/shade.cpp](shadecalc/shade.cpp)
- [src/s3engine.cpp](src/s3engine.cpp)
- [src/s3engine.h](src/s3engine.h)
- [src/s3objects.cpp](src/s3objects.cpp)
- [src/s3objects.h](src/s3objects.h)
- [src/s3tool.cpp](src/s3tool.cpp)
- [src/s3tool.h](src/s3tool.h)
- [src/s3view.cpp](src/s3view.cpp)
- [src/s3view.h](src/s3view.h)
- [src/script.h](src/script.h)

</details>



The 3D Shading Tool is a component of the System Advisor Model (SAM) that allows users to create and analyze 3D scenes to calculate shading impacts on photovoltaic (PV) arrays. This document describes the architecture and functionality of the 3D Shading Tool, focusing on its core components, object system, and analysis capabilities.

## 1. Overview

The 3D Shading Tool enables users to:
- Create 3D scenes with PV arrays and shading objects (trees, buildings, etc.)
- Import map imagery to accurately position objects based on real-world locations
- Perform detailed shading analyses including time series, diurnal, and diffuse shading calculations
- Export shading data for use in SAM's performance models

Sources: [src/s3tool.h:270-311](). [src/s3tool.cpp:125-188]().

## 2. System Architecture

### Component Overview

The 3D Shading Tool is organized into several interacting components that manage different aspects of the shading analysis workflow.

```mermaid
graph TD
    User[User] --> ShadeTool[ShadeTool]
    
    subgraph "3D Shading Tool Components"
        ShadeTool --> LocationSetup["LocationSetup\n(Address & Map Management)"]
        ShadeTool --> View3D["View3D\n(3D Scene Rendering & Interaction)"]
        ShadeTool --> ObjectEditor["ObjectEditor\n(Object Properties)"]
        ShadeTool --> ShadeAnalysis["ShadeAnalysis\n(Shading Calculations)"]
        ShadeTool --> ShadeScripting["ShadeScripting\n(Scripting Interface)"]
        
        View3D --> Scene["s3d::scene\n(3D Geometry & Shading Engine)"]
        View3D --> Objects["VObject Hierarchy\n(3D Object Types)"]
    end
    
    LocationSetup --> GeoServices["Geocoding & Map Services"]
    ShadeAnalysis --> Results["Shading Results\n(CSV Export)"]
    
    style ShadeTool fill:#f9f,stroke:#333,stroke-width:4px
    style View3D fill:#f9f,stroke:#333,stroke-width:4px
    style ShadeAnalysis fill:#f9f,stroke:#333,stroke-width:4px
```

Sources: [src/s3tool.h:270-311](). [src/s3view.h:66-219]().

### Core Classes and Relationships

The 3D Shading Tool is built around these main classes that handle different aspects of the shading analysis workflow:

```mermaid
classDiagram
    class ShadeTool {
        +LocationSetup* m_location
        +View3D* m_view
        +ObjectEditor* m_sceneParams
        +ShadeAnalysis* m_analysis
        +ShadeScripting* m_scripting
        +SimulateTimeseries()
        +SimulateDiurnal()
        +SimulateDiffuse()
    }
    
    class View3D {
        +s3d::scene m_scene
        +std::vector<VObject*> m_objects
        +CreateObject()
        +AddObject()
        +DeleteObject()
        +UpdateModel()
        +Render()
    }
    
    class VObject {
        +BuildModel()
        +SetupHandles()
        +OnHandleMoved()
        +IsWithin()
        +DrawOnPlane()
    }
    
    class LocationSetup {
        +GetLocation()
        +SetLocation()
        +DownloadMap()
        +GetMap()
    }
    
    class ShadeAnalysis {
        +SimulateDiurnal()
        +SimulateTimeseries()
        +SimulateDiffuse()
    }
    
    class s3d_scene {
        +build()
        +shade()
        +box()
        +cylinder()
        +poly()
    }
    
    ShadeTool --> LocationSetup
    ShadeTool --> View3D
    ShadeTool --> ObjectEditor
    ShadeTool --> ShadeAnalysis
    
    View3D --> s3d_scene
    View3D --> VObject
    
    VObject <|-- VActiveSurfaceObject
    VObject <|-- VBoxObject
    VObject <|-- VCylinderObject
    VObject <|-- VTreeObject
    VObject <|-- VRoofObject
```

Sources: [src/s3tool.h:270-346](). [src/s3view.h:66-219](). [src/s3objects.h:136-175]().

## 3. Location Setup

The `LocationSetup` component manages geographic information and map imagery for the 3D scene.

### Functionality

- Address geocoding using map services
- Setting latitude, longitude, and time zone
- Downloading and displaying map imagery
- Setting the map scale in meters per pixel
- Providing map imagery as an underlay for the 3D scene

### Key Components

```mermaid
graph TD
    LocationSetup["LocationSetup"] --> Address["Address Input"]
    LocationSetup --> Geocoding["Geocoding Service"]
    LocationSetup --> MapDownload["Map Download"]
    LocationSetup --> Scale["Map Scale Setting"]
    LocationSetup --> Underlay["Scene Underlay"]
    
    Geocoding --> GeoCoordinates["Latitude, Longitude, Timezone"]
    MapDownload --> BingMaps["Bing Maps API"]
    MapDownload --> LocalImage["Local Image Import"]
    Scale --> MPP["Meters Per Pixel"]
    
    GeoCoordinates --> View3D["View3D\n(3D Scene)"]
    Underlay --> View3D
```

Sources: [src/s3tool.cpp:126-186](). [src/s3tool.cpp:187-245]().

## 4. 3D Scene Editor (View3D)

The `View3D` class is the central component for 3D scene visualization and interaction.

### View Modes

The scene editor supports three view modes:

| Mode | Description |
|------|-------------|
| Spin View | Interactive 3D view with rotation, pan, and zoom |
| Top View | Top-down (XY plane) view of the scene |
| Z View | Side (XZ plane) view of the scene |

### Object Management

- Object creation, selection, duplication, and deletion
- Transformation and manipulation via handles
- Support for different object types (panels, trees, buildings, etc.)
- Property editing via the Object Editor

### Rendering and Shading

- 3D scene rendering using a custom rendering engine
- BSP tree for visibility determination
- Real-time shading visualization
- Map underlay support for accurate positioning

Sources: [src/s3view.h:66-219](). [src/s3view.cpp:157-219](). [src/s3view.cpp:675-716]().

## 5. Object Types

The 3D Shading Tool includes several pre-defined object types to represent PV arrays and shading obstacles.

```mermaid
graph TD
    VObject["VObject\n(Base Class)"] --> VActiveSurface["VActiveSurfaceObject\n(PV Arrays)"]
    VObject --> VBox["VBoxObject\n(Buildings, Walls)"]
    VObject --> VCylinder["VCylinderObject\n(Poles, Columns)"]
    VObject --> VTree["VTreeObject\n(Trees, Vegetation)"]
    VObject --> VRoof["VRoofObject\n(Pitched Roofs)"]
    
    VObject --> Properties["Properties:\n- Name\n- Visibility"]
    
    VActiveSurface --> PVProps["PV Properties:\n- Width, Length\n- Tilt, Azimuth\n- Position (X,Y,Z)\n- Subarray, String"]
    
    VBox --> BoxProps["Box Properties:\n- Width, Length, Height\n- Position, Rotation"]
    
    VTree --> TreeProps["Tree Properties:\n- Height, Diameter\n- Shape (Rounded, Conical)\n- Trunk Height\n- Position"]
```

Sources: [src/s3objects.h:136-175](). [src/s3objects.h:178-196](). [src/s3objects.h:199-215](). [src/s3objects.h:218-237](). [src/s3objects.h:240-254](). [src/s3objects.h:256-271]().

### Interactive Editing

Each object type provides:
- Custom handles for interactive editing in both top and side views
- Property editing through a property grid
- Methods to build 3D geometry based on its properties
- Visual representation in both 2D views and 3D rendering

Sources: [src/s3view.cpp:454-557](). [src/s3objects.cpp:275-285](). [src/s3objects.cpp:547-571]().

## 6. Shading Analysis Methods

The `ShadeAnalysis` class implements several methods for calculating shading impacts on PV arrays.

### Analysis Types

1. **Diurnal Analysis**
   - Calculates shading by hour of day and month of year
   - Produces a 12x24 matrix (months × hours) of shading percentages
   - Useful for visualizing seasonal and daily shading patterns

2. **Time Series Analysis**
   - Provides shading factors at a specified time step (1-60 minutes)
   - Calculates shading for every time step of the year (8760 hours)
   - Can be exported as CSV for use in detailed performance simulations

3. **Diffuse Analysis**
   - Calculates sky dome diffuse shading factor
   - Accounts for obstruction of the entire sky hemisphere
   - Considers angular distribution of diffuse radiation

Sources: [src/s3tool.cpp:750-797](). [src/s3tool.cpp:974-1163](). [src/s3tool.cpp:780-960]().

### Shade Calculation Process

```mermaid
flowchart TD
    PVArray["Active Surface Objects\n(PV Arrays)"] --> GroupsIds["Group PV Arrays\nby Subarray/String"]
    
    GroupsIds --> PrepareScene["Prepare Analysis:\nInitialize Sections/Groups"]
    Obstructions["Shading Objects\n(Trees, Buildings, etc.)"] --> PrepareScene
    
    PrepareScene --> LoopOverTimes["Loop Over Analysis Times\n(Hours, Minutes, Solar Angles)"]
    
    LoopOverTimes --> SunPosition["Calculate Sun Position\n(Azimuth, Altitude)"]
    SunPosition --> Transform["Transform Scene\n(Rotate to Sun Position)"]
    Transform --> BSPBuild["Build BSP Tree for\nObject Visibility"]
    BSPBuild --> ShadeCalc["Calculate Shade Areas\nfor Each Active Surface"]
    
    ShadeCalc --> ShadeTotal["Calculate Total Shaded Area\nfor Each Group"]
    ShadeTotal --> ShadePercent["Compute Shading Percentage\nfor Each Group"]
    
    ShadePercent --> OutputData["Output Data\n(Matrix, Time Series, Diffuse Factor)"]
    OutputData --> Export["Export to CSV"]
    OutputData --> Visualization["Visualization\n(Charts, Diagrams)"]
```

Sources: [src/s3tool.cpp:780-960](). [src/s3tool.cpp:974-1163](). [src/s3engine.cpp:348-354]().

## 7. Integration with SAM

The 3D Shading Tool integrates with the broader SAM application to provide shading factors for performance calculations.

### Data Flow

- Shading calculations produce time series, monthly-by-hour, or diffuse shading factors
- These factors are passed to SAM's PV performance models
- The shading factors reduce the beam and diffuse components of solar radiation
- The reduced radiation is used in performance calculations

### File Formats and Export

- 3D scenes can be saved and loaded as binary files
- Shading results can be exported to CSV format for external use
- The tool supports import/export of map imagery and scene configurations

Sources: [src/s3tool.cpp:282-311](). [src/s3tool.cpp:1099-1161]().

## 8. Scene Rendering and Shade Calculation Engine

At the core of the 3D Shading Tool is the `s3d::scene` class and related components that handle 3D geometry creation, transformation, and shading calculations.

### Key Classes

- `s3d::point3d` - 3D point representation
- `s3d::polygon3d` - Polygon with properties (color, ID, type)
- `s3d::transform` - 3D transformations (rotation, scale, etc.)
- `s3d::scene` - Scene management and shading calculation
- `s3d::BSPTree` - Binary Space Partitioning for visibility determination

### Shading Calculation Process

1. The scene is prepared with all active surfaces (PV arrays) and obstacles
2. For each analysis time point:
   - Calculate sun position (azimuth, altitude)
   - Rotate the scene so the view direction matches the sun direction
   - Build a BSP tree to determine visibility
   - Calculate shaded areas for each active surface
   - Compute shading percentages for each group

Sources: [src/s3engine.h:219-247](). [src/s3engine.h:282-292](). [src/s3engine.cpp:683-696]().

## 9. User Interface Elements

The 3D Shading Tool includes several specialized UI components for different aspects of the workflow.

### Key UI Components

1. **Location Setup Panel** - Address search, coordinates, and map display
2. **3D Scene Editor** - Interactive 3D view with object manipulation
3. **Object Editor** - List of objects and property grid
4. **Analysis Panel** - Controls for running different types of analyses

### Property Editing System

The tool uses a property system for object configuration:

```mermaid
graph TD
    VObject["VObject"] --> Properties["Property Management"]
    Properties --> PropTypes["Property Types:\n- Double\n- Integer\n- Boolean\n- String\n- Color"]
    
    Properties --> PropertyUI["Property Grid UI"]
    PropertyUI --> UIControls["UI Controls\n(Text, Spinners, Color Pickers)"]
    
    VObject --> Handles["Handle System"]
    Handles --> HandleTypes["Handle Types:\n- Move\n- Resize\n- Rotate"]
    Handles --> HandleInteraction["Interactive Manipulation"]
    
    HandleInteraction --> PropertyUpdates["Update Properties"]
    PropertyUpdates --> RebuildModel["Rebuild 3D Model"]
```

Sources: [src/s3objects.h:47-93](). [src/s3tool.cpp:477-520](). [src/s3objects.cpp:42-245]().

## 10. Conclusion

The 3D Shading Tool is a sophisticated component of SAM that provides detailed shading analysis capabilities for PV systems. By allowing users to create accurate 3D scenes with PV arrays and shading obstacles, it enables precise calculation of shading impacts on system performance. The tool's multiple analysis methods and integration with SAM's performance models make it a valuable resource for solar energy system design and analysis.

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/ui/Battery Model Simple with REopt.json](deploy/runtime/ui/Battery Model Simple with REopt.json)
- [deploy/runtime/ui/Battery REopt Optimization.json](deploy/runtime/ui/Battery REopt Optimization.json)
- [deploy/runtime/ui/Utility Rate - Billing Demand.json](deploy/runtime/ui/Utility Rate - Billing Demand.json)
- [deploy/runtime/webapis.conf](deploy/runtime/webapis.conf)
- [src/geotools.cpp](src/geotools.cpp)
- [src/nsrdb.cpp](src/nsrdb.cpp)
- [src/nsrdb.h](src/nsrdb.h)
- [src/troughloop.h](src/troughloop.h)
- [src/urdb.cpp](src/urdb.cpp)
- [src/urdb.h](src/urdb.h)
- [src/wavetoolkit.cpp](src/wavetoolkit.cpp)
- [src/wavetoolkit.h](src/wavetoolkit.h)

</details>



This document details how SAM interacts with external data sources, web services, and APIs. SAM employs various external integrations to access real-world data for simulations, including utility rates, weather information, and optimization services. For information about SAM's code generation and API interfaces for external software integration, see [Code Generation and API](#6.3).

## Web API Configuration Framework

SAM uses a centralized configuration file to manage its interactions with external web services. This configuration allows for flexible endpoint management without hardcoding URLs in the source code.

```mermaid
flowchart TB
    subgraph "SAM Application"
        Code[SAM Application Code]
        APIManager["SamApp::WebApi() Method"]
        Conf["webapis.conf File"]
    end
    
    subgraph "External Services"
        URDB["OpenEI Utility Rate Database"]
        NSRDB["NREL National Solar Radiation Database"]
        WAVE["NREL Wave Database"]
        GEO["Geocoding Services\n(NREL, Google, Bing)"]
        REopt["NREL REopt API"]
    end
    
    Code --> APIManager
    APIManager --> Conf
    Conf -- "urdb_*" --> URDB
    Conf -- "nsrdb_*" --> NSRDB
    Conf -- "wave_query_*" --> WAVE
    Conf -- "google_*/bing_*/nrel_*" --> GEO
    Conf -- "reopt_*" --> REopt
```

The web API configuration system defines service endpoints and placeholders for API keys, user credentials, and query parameters. The configuration is stored in `webapis.conf` and accessed through the `SamApp::WebApi()` method.

Sources: [deploy/runtime/webapis.conf](), [src/urdb.cpp:213-214](), [src/nsrdb.cpp:586-590]()

## Utility Rate Database Integration

SAM integrates with the OpenEI Utility Rate Database (URDB) to provide users with access to electricity rate structures across the United States.

```mermaid
sequenceDiagram
    participant User
    participant SAM as "SAM Application"
    participant URDB as "OpenEI URDB API"
    
    User->>SAM: Search for utility companies
    SAM->>URDB: QueryUtilityCompanies() or QueryUtilityCompaniesbyZipcode()
    URDB-->>SAM: Return list of utility companies
    SAM-->>User: Display utility companies
    
    User->>SAM: Select utility company
    SAM->>URDB: QueryUtilityRates()
    URDB-->>SAM: Return available rate structures
    SAM-->>User: Display rate options
    
    User->>SAM: Select rate structure
    SAM->>URDB: RetrieveUtilityRateData()
    URDB-->>SAM: Return detailed rate data
    SAM-->>User: Configure electricity rate inputs
```

The OpenEI URDB integration is implemented through the `OpenEI` class, which provides methods for querying utilities, rates, and retrieving detailed rate data. The main components include:

| Component | Description |
|-----------|-------------|
| `OpenEI` | Core class that handles API interactions with URDB |
| `OpenEI::RateData` | Structure that holds detailed rate information |
| `OpenEI::QueryUtilityCompanies` | Lists utility companies available in OpenEI |
| `OpenEI::QueryUtilityCompaniesbyZipcode` | Finds utility companies serving a specific zip code |
| `OpenEI::QueryUtilityRates` | Lists available rate structures for a utility |
| `OpenEI::RetrieveUtilityRateData` | Retrieves detailed rate structure data |
| `OpenEIUtilityRateDialog` | UI dialog for searching and selecting rate data |

Rate data is structured hierarchically to represent complex electricity billing components, including time-of-use periods, tiered rates, demand charges, and fixed charges.

Sources: [src/urdb.cpp](), [src/urdb.h]()

## Weather and Resource Data Integration

SAM connects to various NREL data services to provide users with location-specific weather and resource data for renewable energy simulations.

### National Solar Radiation Database (NSRDB)

```mermaid
flowchart TD
    User["User"] --> NSRDBDialog["NSRDBDialog"]
    NSRDBDialog --> GeoTools["GeoTools::GeocodeDeveloper()"]
    NSRDBDialog --> WebAPI["NSRDB Data Query API"]
    
    GeoTools --> LatLon["Latitude/Longitude"]
    LatLon --> WebAPI
    
    WebAPI --> ResourceList["Available Resource Data Files"]
    NSRDBDialog --> DownloadSelection["File Selection & Download"]
    ResourceList --> DownloadSelection
    DownloadSelection --> WeatherFiles["Downloaded Weather Files"]
    WeatherFiles --> SAM["SAM Simulation"]
```

The NSRDB integration allows users to:
1. Search for a location by address or coordinates
2. View available solar resource data for that location
3. Filter by data resolution (5, 10, 15, 30, or 60-minute intervals) and type (TMY, TGY, TDY)
4. Download selected files for use in SAM simulations

Key components:
- `NSRDBDialog`: UI dialog for searching and downloading NSRDB data
- `NSRDBDialog::GetResources()`: Queries NSRDB API for available data
- `GeoTools::GeocodeDeveloper()`: Converts addresses to coordinates
- `LinkInfo`: Structure that stores metadata about available resources

Sources: [src/nsrdb.cpp](), [src/nsrdb.h](), [src/geotools.cpp]()

### Wave Resource Data

SAM also integrates with NREL's wave resource database for marine energy simulations, implemented through the `WaveDownloadDialog` class. This integration allows users to:

1. Select a dataset (U.S. West Coast, U.S. Atlantic Coast, Hawaii, or Alaska)
2. Specify coordinates
3. Select years of data to download
4. Obtain wave resource data for marine energy simulations

Sources: [src/wavetoolkit.cpp](), [src/wavetoolkit.h]()

## Geocoding Services

SAM uses external geocoding services to convert addresses to geographical coordinates, which are essential for location-specific data retrieval.

```mermaid
flowchart LR
    subgraph "SAM Geocoding"
        UserInput["User Address Input"]
        GeoTools["GeoTools Class"]
        GeocodeDeveloper["GeocodeDeveloper()"]
        GeocodeGoogle["GeocodeGoogle()"]
        StaticMap["StaticMap()"]
    end
    
    subgraph "External Services"
        NREL["NREL Developer API\n(MapQuest)"]
        Google["Google Maps API"]
        Bing["Bing Maps API"]
    end
    
    UserInput --> GeoTools
    GeoTools --> GeocodeDeveloper
    GeoTools --> GeocodeGoogle
    GeoTools --> StaticMap
    
    GeocodeDeveloper --> NREL
    NREL -- "Latitude/Longitude" --> GeocodeDeveloper
    GeocodeDeveloper --> Bing
    Bing -- "Timezone Information" --> GeocodeDeveloper
    
    GeocodeGoogle --> Google
    Google -- "Latitude/Longitude/Timezone" --> GeocodeGoogle
    
    StaticMap --> Google
    StaticMap --> Bing
    Google -- "Map Imagery" --> StaticMap
    Bing -- "Map Imagery" --> StaticMap
```

Key components:
- `GeoTools::GeocodeDeveloper()`: Primary geocoding method using NREL's API (powered by MapQuest)
- `GeoTools::GeocodeGoogle()`: Alternative geocoding using Google Maps API
- `GeoTools::StaticMap()`: Retrieves map imagery for visualization

The geocoding services are used by multiple components in SAM, including the NSRDB dialog, URDB zipcode search, and wave resource data retrieval.

Sources: [src/geotools.cpp](), [src/nsrdb.cpp:560-568](), [src/urdb.cpp:285-290]()

## REopt Integration

SAM integrates with NREL's REopt API to optimize battery sizing and dispatch for maximizing project net present value.

```mermaid
sequenceDiagram
    participant User
    participant SAM as "SAM Application"
    participant REopt as "NREL REopt API"
    
    User->>SAM: Request battery optimization
    SAM->>SAM: Validate inputs (time step, etc.)
    SAM->>SAM: Prepare system data for REopt
    SAM->>REopt: POST job request with system data
    REopt-->>SAM: Return job UUID
    
    loop Until Complete
        SAM->>REopt: Poll job status
        REopt-->>SAM: Return current status
    end
    
    REopt-->>SAM: Return optimization results
    SAM->>User: Display optimized battery size
    User->>SAM: Confirm application of results
    SAM->>SAM: Update battery capacity, power, and dispatch
```

The REopt integration provides:
1. Optimal battery sizing (capacity in kWh and power in kW)
2. Optimal battery dispatch schedule for maximizing economic value
3. Optional consideration of grid outage resilience

The integration is implemented through UI-level callbacks that:
1. Validate simulation inputs
2. Create a REopt API request with system data
3. Send data to the REopt API and poll for results
4. Apply the optimized battery size and dispatch to the SAM model

Sources: [deploy/runtime/ui/Battery REopt Optimization.json](), [deploy/runtime/ui/Battery Model Simple with REopt.json]()

## API Key Management

SAM uses a secure approach to manage API keys for external services. The keys are stored in the application and replaced at runtime in API requests.

```mermaid
flowchart TD
    APIRequest["API Request URL with\nPlaceholders"] 
    APIKeys["API Keys in SAM\n(Protected)"]
    ReplaceFn["URL Placeholder\nReplacement"]
    FinalRequest["Final API Request URL"]
    
    APIRequest --> ReplaceFn
    APIKeys --> ReplaceFn
    ReplaceFn --> FinalRequest
    FinalRequest --> ExternalService["External Web Service"]
```

Common placeholders in the `webapis.conf` file include:
- `<SAMAPIKEY>`: SAM's API key for NREL services
- `<GOOGLEAPIKEY>`: Google Maps API key
- `<BINGAPIKEY>`: Bing Maps API key
- `<GEOCODEAPIKEY>`: Geocoding service API key
- `<USEREMAIL>`: User's email for services requiring identification

This approach allows SAM to manage API access without exposing keys in configuration files or source code.

Sources: [deploy/runtime/webapis.conf](), [src/urdb.cpp:405](), [src/nsrdb.cpp:682-683]()

---

# Page: Utility Rate Database

# Utility Rate Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/geotools.cpp](src/geotools.cpp)
- [src/urdb.cpp](src/urdb.cpp)
- [src/urdb.h](src/urdb.h)

</details>



The Utility Rate Database (URDB) integration in SAM provides access to the OpenEI Utility Rate Database, allowing users to download and apply electric utility rate structures to their simulation projects. This system enables SAM to accurately model electricity bills using actual utility tariffs from across the United States.

This page documents the technical implementation of the URDB integration, including its data structures, API connections, and user interface components.

## Overview

```mermaid
flowchart TD
    subgraph "External Services"
        URDB_API["OpenEI URDB API"]
        GEO_API["Mapping/Geocoding APIs"]
    end
    
    subgraph "SAM URDB Integration"
        OpenEI_Class["OpenEI Class"]
        URDB_Dialog["OpenEIUtilityRateDialog"]
        RateData["Rate Data Structures"]
    end
    
    subgraph "SAM Core"
        Case["Case"]
        VarTable["Variable Tables"]
        UI["User Interface"]
    end
    
    User["User"] --> UI
    UI --> URDB_Dialog
    URDB_Dialog --> OpenEI_Class
    OpenEI_Class --> URDB_API
    OpenEI_Class --> GEO_API
    URDB_Dialog --> RateData
    RateData --> Case
    Case --> VarTable
```

Sources: [src/urdb.h:46-149](), [src/urdb.cpp:209-489]()

The URDB integration consists of the following key components:

1. **OpenEI Class**: Core class implementing API calls to the OpenEI URDB and processing JSON responses
2. **Rate Data Structures**: Several structures for storing utility rate information
3. **URDB Dialog**: UI component allowing users to search for and select utility rates

## Data Structures

The URDB system uses several data structures to represent utility rate information:

```mermaid
classDiagram
    class OpenEI {
        +QueryUtilityCompanies()
        +QueryUtilityCompaniesbyZipcode()
        +QueryUtilityRates()
        +RetrieveUtilityRateData()
        +RetrieveDiurnalData()
    }
    
    class RateInfo {
        +wxString GUID
        +wxString Name
        +wxString Utility
        +wxString Sector
        +wxString Description
        +wxString Source
        +wxString StartDate
        +wxString EndDate
    }
    
    class RateData {
        +RateInfo Header
        +ApplicabilityInfo Applicability
        +UnusedItems Unused
        +bool HasEnergyCharge
        +bool HasDemandCharge
        +matrix_t<double> EnergyStructure
        +matrix_t<double> DemandFlatStructure
        +matrix_t<double> DemandTOUStructure
        +double EnergyWeekdaySchedule[12][24]
        +double EnergyWeekendSchedule[12][24]
        +double DemandWeekdaySchedule[12][24]
        +double DemandWeekendSchedule[12][24]
    }
    
    class ApplicabilityInfo {
        +double peakkwcapacitymin
        +double peakkwcapacitymax
        +double peakkwhusagemin
        +double peakkwhusagemax
        +double voltageminimum
        +double voltagemaximum
    }
    
    class UnusedItems {
        +bool HasUnusedItems
        +double FuelAdjustmentsMonthly[12]
        +matrix_t<double> CoincidentRateStructure
        +double CoincidentSchedule[12][24]
    }
    
    OpenEI --> RateInfo : contains
    OpenEI --> RateData : manages
    RateData *-- RateInfo : contains
    RateData *-- ApplicabilityInfo : contains
    RateData *-- UnusedItems : contains
```

Sources: [src/urdb.h:50-141]()

### Key Data Structures

1. **RateInfo**: Basic information about a utility rate tariff including name, utility, and sector
2. **RateData**: Complete rate structure information including energy charges, demand charges, and time-of-use schedules
3. **ApplicabilityInfo**: Constraints on when the rate applies (capacity limits, usage limits, etc.)
4. **UnusedItems**: Additional rate information that SAM reads but doesn't currently use in calculations

The `RateData` structure is the central data container for utility rate information. It contains hourly schedules for both weekdays and weekends, across all 12 months of the year, for both energy charges and demand charges. These schedules are represented as arrays where each value corresponds to a specific rate period.

## API Integration

SAM connects to the OpenEI URDB using a series of API calls:

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "OpenEIUtilityRateDialog"
    participant OpenEI as "OpenEI Class"
    participant URDB as "OpenEI URDB API"
    participant Geo as "Geocoding API"
    
    User->>Dialog: Open URDB dialog
    Dialog->>OpenEI: QueryUtilityCompanies()
    OpenEI->>URDB: Request utility list
    URDB-->>OpenEI: Return utility companies
    OpenEI-->>Dialog: Display utilities
    
    alt Search by Zip Code
        User->>Dialog: Enter zip code
        Dialog->>OpenEI: QueryUtilityCompaniesbyZipcode()
        OpenEI->>Geo: Geocode zip code to lat/lon
        Geo-->>OpenEI: Return lat/lon
        OpenEI->>URDB: Request utilities by location
        URDB-->>OpenEI: Return filtered utilities
        OpenEI-->>Dialog: Display filtered utilities
    end
    
    User->>Dialog: Select utility
    Dialog->>OpenEI: QueryUtilityRates()
    OpenEI->>URDB: Request rates for utility
    URDB-->>OpenEI: Return available rates
    OpenEI-->>Dialog: Display rates
    
    User->>Dialog: Select rate
    Dialog->>OpenEI: RetrieveUtilityRateData()
    OpenEI->>URDB: Request detailed rate data
    URDB-->>OpenEI: Return complete rate structure
    OpenEI-->>Dialog: Display rate details
    
    User->>Dialog: Download and apply
    Dialog-->>User: Return rate data to SAM
```

Sources: [src/urdb.cpp:209-487](), [src/urdb.cpp:1096-1504]()

### Key API Functions

1. **QueryUtilityCompanies**: Retrieves the list of all utility companies from OpenEI
2. **QueryUtilityCompaniesbyZipcode**: Uses geocoding to find utilities serving a specific zip code
3. **QueryUtilityRates**: Retrieves available rate tariffs for a selected utility
4. **RetrieveUtilityRateData**: Gets complete rate structure details for a selected rate tariff

The system handles JSON parsing using the RapidJSON library, which processes the complex rate structures returned by the OpenEI API.

## User Interface

The URDB integration provides a dialog interface for users to search, view, and select utility rates:

```mermaid
flowchart TD
    subgraph "OpenEIUtilityRateDialog"
        direction LR
        subgraph "Left Panel"
            ZipSearch["Zip Code Search"]
            UtilityList["Utility Company List"]
        end
        
        subgraph "Right Panel"
            RateFilter["Rate Filters"]
            RateList["Available Rates List"]
            RateDetails["Rate Details View"]
            DownloadApply["Download and Apply Button"]
        end
    end
    
    Start["User Opens Dialog"] --> UtilityList
    UtilityList --> |"Select Utility"| RateList
    ZipSearch --> |"Filter by Location"| UtilityList
    RateFilter --> |"Filter by Sector/Status"| RateList
    RateList --> |"Select Rate"| RateDetails
    RateDetails --> |"Review Details"| DownloadApply
    DownloadApply --> |"Apply to Case"| End["Return Rate to SAM"]
```

Sources: [src/urdb.cpp:1110-1239](), [src/urdb.h:155-213]()

The dialog interface provides several key features:

1. **Utility search**: Users can browse the complete list of utilities or filter by zip code
2. **Rate filtering**: Rates can be filtered by sector (Residential, Commercial) and active status
3. **Rate details**: Selected rates display comprehensive information including description, start/end dates, and GUID
4. **Web links**: Links to view the rate on the OpenEI website or get the raw JSON

## Rate Data Processing

When a rate is selected and downloaded, SAM performs extensive processing of the rate data:

```mermaid
flowchart LR
    JSON["JSON Response"] --> |"Parse"| RateData["RateData Structure"]
    
    subgraph "Rate Components"
        Header["Basic Information"]
        Fixed["Fixed Charges"]
        Energy["Energy Charge Structure"]
        Demand["Demand Charge Structure"]
        TOU["Time-of-Use Schedules"]
    end
    
    RateData --> Header
    RateData --> Fixed
    RateData --> Energy
    RateData --> Demand
    RateData --> TOU
    
    Energy --> |"EnergyStructure Matrix"| EnergyTiers["Tiered Energy Rates"]
    Energy --> |"EnergyWeekdaySchedule"| WeekdayTOU["Weekday TOU Periods"]
    Energy --> |"EnergyWeekendSchedule"| WeekendTOU["Weekend TOU Periods"]
    
    Demand --> |"DemandFlatStructure"| FlatDemand["Monthly Demand Charges"]
    Demand --> |"DemandTOUStructure"| TOUDemand["TOU Demand Charges"]
    Demand --> |"DemandWeekdaySchedule"| DemandWeekday["Demand Weekday Schedule"]
    Demand --> |"DemandWeekendSchedule"| DemandWeekend["Demand Weekend Schedule"]
```

Sources: [src/urdb.cpp:489-1042]()

### Key Processing Steps

1. **JSON Parsing**: Processes the complex JSON structure returned by the OpenEI API
2. **Rate Structure Construction**: Builds matrices representing tiered rate structures for both energy and demand charges
3. **TOU Schedule Processing**: Constructs 12×24 matrices (12 months × 24 hours) for both weekday and weekend schedules
4. **Validation**: Performs various checks to ensure the rate data is complete and valid

## Time-of-Use Schedule Representation

Time-of-Use (TOU) rates are represented using a matrix-based approach:

```mermaid
flowchart TD
    subgraph "Rate Period Assignment"
        MontlySchedules["12 Monthly Schedules (Jan-Dec)"]
        HourlyPeriods["24 Hourly Period Assignments (0-23h)"]
        PeriodRates["Rate Periods (1-n)"]
    end
    
    subgraph "Period Rate Structure"
        Period["Period (1-n)"]
        Tier["Tier (1-m)"]
        Rate["Rate Value ($)"]
    end
    
    MontlySchedules --> HourlyPeriods
    HourlyPeriods --> PeriodRates
    PeriodRates --> Period
    Period --> Tier
    Tier --> Rate
```

Sources: [src/urdb.cpp:1045-1065](), [src/urdb.h:137-140]()

The TOU schedule is represented using multidimensional arrays:
- Each month (0-11) has its own schedule
- Each hour (0-23) is assigned a period number
- Each period number maps to a rate structure with potentially multiple tiers
- Weekend and weekday schedules are maintained separately

## Integration with SAM

The URDB functionality integrates with the rest of SAM through the case and variable system:

```mermaid
flowchart LR
    subgraph "URDB Integration"
        Dialog["OpenEIUtilityRateDialog"]
        RateData["RateData Structure"]
    end
    
    subgraph "SAM Core"
        Case["Case"]
        UtilityRateVariables["Utility Rate Variables"]
        Simulation["Simulation Engine"]
        CashFlow["Cash Flow Calculations"]
    end
    
    Dialog --> |"GetCurrentRateData()"| RateData
    RateData --> |"Transform to Variables"| UtilityRateVariables
    UtilityRateVariables --> Case
    Case --> Simulation
    Simulation --> CashFlow
```

Sources: [src/urdb.cpp:1464-1492]()

When a user selects a rate in the URDB dialog, the complete `RateData` structure is returned to SAM. This rate data is then transformed into SAM variables that can be used in simulations and financial models.

## Conclusion

The URDB integration in SAM provides a crucial link to actual utility rate structures, enabling accurate electricity bill calculations within the simulation. The system handles the complexity of modern utility tariffs including:

- Tiered rate structures
- Time-of-Use periods
- Demand charges
- Fixed monthly charges
- Seasonal variations

The implementation manages both the technical challenges of processing complex rate structures and the usability aspects needed to help users find and apply the appropriate rates for their projects.

---

# Page: Weather and Resource Data

# Weather and Resource Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/libraries/SRCC Collectors.csv](deploy/libraries/SRCC Collectors.csv)
- [deploy/runtime/ui/Battery Model Simple with REopt.json](deploy/runtime/ui/Battery Model Simple with REopt.json)
- [deploy/runtime/ui/Battery REopt Optimization.json](deploy/runtime/ui/Battery REopt Optimization.json)
- [deploy/runtime/ui/Utility Rate - Billing Demand.json](deploy/runtime/ui/Utility Rate - Billing Demand.json)
- [deploy/runtime/webapis.conf](deploy/runtime/webapis.conf)
- [src/nsrdb.cpp](src/nsrdb.cpp)
- [src/nsrdb.h](src/nsrdb.h)
- [src/troughloop.h](src/troughloop.h)
- [src/wavetoolkit.cpp](src/wavetoolkit.cpp)
- [src/wavetoolkit.h](src/wavetoolkit.h)

</details>



## Purpose and Scope

This document describes the weather and resource data systems in SAM that enable users to download meteorological data from online databases and use this data in simulations. The system primarily interfaces with the National Solar Radiation Database (NSRDB) for solar resource data and the NREL Wave Database for marine energy resources. This page explains the dialog interfaces for data retrieval, the API connections, and how weather and resource data is managed within SAM.

## Weather Data Retrieval System Overview

```mermaid
flowchart TD
    User["User"] --> Location["Location Input\n(Address or Lat/Lon)"]
    Location --> |"Query"| NSRDB["NSRDB API"]
    Location --> |"Query"| Wave["Wave Database API"]
    
    NSRDB --> |"JSON Response"| FileList["Available Files List"]
    Wave --> |"JSON Response"| WaveFileList["Available Wave Data Files"]
    
    FileList --> |"Filter/Select"| Download["Download Selected Files"]
    WaveFileList --> |"Filter/Select"| WaveDownload["Download Selected Wave Files"]
    
    Download --> Library["SAM Solar Resource Library"]
    WaveDownload --> WaveLibrary["SAM Wave Resource Library"]
    
    Library --> Simulation["SAM Simulation Engine"]
    WaveLibrary --> Simulation
```

Sources: [src/nsrdb.cpp:33-739](), [src/wavetoolkit.cpp:33-491](), [deploy/runtime/webapis.conf:1-27]()

## NSRDB Data Download Interface

The NSRDBDialog class provides a user interface for searching, filtering, selecting, and downloading weather files from the National Solar Radiation Database (NSRDB).

```mermaid
classDiagram
    class NSRDBDialog {
        -wxTextCtrl* m_txtAddress
        -wxTextCtrl* m_txtFolder
        -wxCheckListBox* m_chlResources
        -wxCheckBox* m_chk60
        -wxCheckBox* m_chk30
        -wxCheckBox* m_chk15
        -wxCheckBox* m_chk10
        -wxCheckBox* m_chk5
        -wxCheckBox* m_chkTmy
        -wxCheckBox* m_chkTgy
        -wxCheckBox* m_chkTdy
        -std::vector<LinkInfo> m_links
        +GetResources()
        +SelectItems()
        +RefreshList()
        +ResetAll()
    }
    
    class LinkInfo {
        +wxString name
        +wxString displayName
        +wxString year
        +wxString URL
        +wxString interval
        +wxString location
        +wxString display
        +bool is_selected
        +bool is_visible
    }
    
    NSRDBDialog -- LinkInfo : contains
```

Sources: [src/nsrdb.h:47-149](), [src/nsrdb.cpp:83-180]()

### Location Input and Resource Query

The NSRDB download process begins with the user entering either an address or latitude/longitude coordinates. The system then:

1. Geocodes addresses to latitude/longitude if needed
2. Constructs an API request to the NSRDB data query service
3. Processes the JSON response to display available weather files
4. Allows users to filter and select files for download

```mermaid
sequenceDiagram
    participant User
    participant NSRDBDialog
    participant GeoTools
    participant NSRDB_API
    participant FileSystem
    
    User->>NSRDBDialog: Enter location
    User->>NSRDBDialog: Click "Find"
    
    alt is address
        NSRDBDialog->>GeoTools: GeocodeDeveloper(address)
        GeoTools-->>NSRDBDialog: Return lat/lon
    else is lat/lon
        NSRDBDialog->>NSRDBDialog: Parse coordinates
    end
    
    NSRDBDialog->>NSRDB_API: Query available files
    NSRDB_API-->>NSRDBDialog: Return JSON response
    NSRDBDialog->>NSRDBDialog: Process file list
    NSRDBDialog-->>User: Display available files
    
    User->>NSRDBDialog: Select files
    User->>NSRDBDialog: Click "OK"
    NSRDBDialog->>NSRDB_API: Download selected files
    NSRDB_API-->>NSRDBDialog: Return file data
    NSRDBDialog->>FileSystem: Save files to folder
    NSRDBDialog->>NSRDBDialog: Update solar_data_paths
```

Sources: [src/nsrdb.cpp:538-739](), [src/nsrdb.cpp:182-464]()

### File Filtering Options

The NSRDBDialog provides multiple filtering options for weather files:

| Filter Type | Description | Implementation |
|-------------|-------------|----------------|
| Time Interval | 60, 30, 15, 10, or 5 minute data | Checkbox filters in UI |
| Data Type | TMY (Typical Meteorological Year), TGY (Typical GHI Year), TDY (Typical DNI Year) | Checkbox filters in UI |
| Text Search | Free-text search within file names | Search control in UI |
| Selection Actions | Select/clear all, show selected, show all | Button controls |

Sources: [src/nsrdb.cpp:98-110](), [src/nsrdb.cpp:467-487]()

## Wave Data Download Interface

The wave data download system provides similar functionality for marine energy resource data through the WaveDownloadDialog class.

```mermaid
classDiagram
    class WaveDownloadDialog {
        -wxTextCtrl* m_txtFolder
        -wxTextCtrl* txtLat
        -wxTextCtrl* txtLon
        -wxComboBox* cboEndpoint
        -wxRadioButton* radSingleYear
        -wxRadioButton* radMultiYear
        -wxRadioButton* radAllYear
        +GetWeatherFolder()
        +GetEndpoint()
        +GetMultiYear()
        +GetLatitude()
        +GetLongitude()
    }
    
    class LinkInfo {
        +wxString name
        +wxString displayName
        +wxString year
        +wxString URL
        +wxString interval
        +wxString location
        +wxString display
        +bool is_selected
        +bool is_visible
    }
    
    WaveDownloadDialog -- LinkInfo : contains
```

Sources: [src/wavetoolkit.h:50-168](), [src/wavetoolkit.cpp:76-196]()

### Wave Database Endpoints

SAM can retrieve wave resource data from multiple regional datasets:

| Dataset | API Configuration |
|---------|------------------|
| U.S. West Coast | wave_query_west |
| U.S. Atlantic Coast | wave_query_atlantic |
| Hawaii | wave_query_hawaii |
| Alaska | wave_query_alaska |

Sources: [deploy/runtime/webapis.conf:21-24]()

## Weather API Configuration

SAM connects to various web APIs to retrieve resource data. These API endpoints are configured in the webapis.conf file:

```mermaid
flowchart LR
    subgraph "SAM Weather Data APIs"
        NSRDB["NSRDB API\nnsrdb_query"]
        Wave["Wave Database APIs"]
        Wind["Wind Toolkit API\nwindtoolkit"]
    end
    
    subgraph "Wave Database Endpoints"
        WestCoast["US West Coast\nwave_query_west"]
        Atlantic["US Atlantic Coast\nwave_query_atlantic"]
        Hawaii["Hawaii\nwave_query_hawaii"] 
        Alaska["Alaska\nwave_query_alaska"]
    end
    
    NSRDB -->|"Solar Resource Data"| SAM["SAM Weather Library"]
    Wave --- WestCoast
    Wave --- Atlantic
    Wave --- Hawaii
    Wave --- Alaska
    Wave -->|"Wave Resource Data"| SAM
    Wind -->|"Wind Resource Data"| SAM
```

Sources: [deploy/runtime/webapis.conf:11](), [deploy/runtime/webapis.conf:21-26]()

## Data Integration with SAM

Weather and resource data downloaded through these interfaces are stored in user-defined folders and added to SAM's resource libraries. The download system automatically adds these folders to the appropriate path lists (solar_data_paths or wave_data_paths) in SAM's settings.

When files are downloaded, they are:

1. Saved to the specified download folder
2. Automatically added to SAM's resource libraries
3. Made available for selection in simulation configurations

The download system handles validation of downloaded files and provides error messages for various failure scenarios (connection issues, invalid locations, etc.).

Sources: [src/nsrdb.cpp:357-462](), [src/wavetoolkit.cpp:219-239]()

## Data Format and Processing

Weather files downloaded from the NSRDB are in CSV format and contain multiple data columns depending on the dataset type. SAM processes these files based on their format and time interval. The download system ensures compatibility with SAM's simulation engine by filtering out datasets that don't provide sufficient parameters for specific model types.

### Weather File Time Intervals

The NSRDB system supports multiple time intervals for weather data:

| Interval | Description | Support |
|----------|-------------|---------|
| 60-minute | Hourly data (all datasets) | Universal support |
| 30-minute | Half-hourly data | PSM3, GOES-aggregated, PSM3-5min, SUNY-India, MSG datasets |
| 15-minute | Quarter-hourly data | PSM3-5min, SUNY-India, MSG datasets |
| 10-minute | 10-minute interval data | Himawari dataset |
| 5-minute | 5-minute interval data | PSM3-5min dataset |

Sources: [src/nsrdb.cpp:685-698](), [src/nsrdb.cpp:709-735]()

## System Integration with Other SAM Components

The weather data system integrates with other SAM components, particularly the simulation engine which consumes the weather data for energy production calculations. Weather data is also utilized in analysis features like REopt for battery sizing optimization.

Sources: [deploy/runtime/ui/Battery Model Simple with REopt.json:1-810](), [deploy/runtime/ui/Battery REopt Optimization.json:1-452]()

---

# Page: Code Generation and API

# Code Generation and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lgtm.yml](.lgtm.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/CMakeLists.txt](api/CMakeLists.txt)
- [api/api_autogen/CMakeLists.txt](api/api_autogen/CMakeLists.txt)
- [api/include/SAM_Grid.h](api/include/SAM_Grid.h)
- [api/include/SAM_MsptSfAndRecIsolated.h](api/include/SAM_MsptSfAndRecIsolated.h)
- [api/modules/SAM_MsptSfAndRecIsolated.cpp](api/modules/SAM_MsptSfAndRecIsolated.cpp)
- [api/test/CMakeLists.txt](api/test/CMakeLists.txt)
- [api/test/GenericSystem-External.h](api/test/GenericSystem-External.h)
- [api/test/SystemLoader.h](api/test/SystemLoader.h)
- [api/test/test.cpp](api/test/test.cpp)
- [deploy/runtime/sscapi.h](deploy/runtime/sscapi.h)
- [src/codegenerator.cpp](src/codegenerator.cpp)
- [src/codegenerator.h](src/codegenerator.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/main.cpp](test/main.cpp)
- [test/variables_test.cpp](test/variables_test.cpp)

</details>



## Overview

The Code Generation and API system in SAM provides a framework for exporting simulation models to multiple programming languages and creating standardized application programming interfaces (APIs) for external applications. This system enables developers to interact with SAM's simulation capabilities programmatically without using the graphical user interface.

This page documents how the code generation system works, how the SAM API is structured and generated, and how external applications can interact with SAM through these interfaces. For information about the underlying simulation engine (SSC), see [Simulation Systems](#4).

Sources: [src/codegenerator.cpp:33-152](), [api/CMakeLists.txt:1-31]()

## Architecture

### Code Generation System

The code generation system is designed to export SAM simulation cases to various programming languages. It provides a flexible framework where language-specific implementations can be added while sharing a common workflow.

```mermaid
classDiagram
    class CodeGen_Base {
        +Case* m_case
        +FILE* m_fp
        +ConfigInfo* m_cfg
        +GenerateCode()
        +SupportingFiles()
        +Header()
        +Inputs()
        +RunSSCModules()
        +Outputs()
        +Footer()
    }
    
    CodeGen_Base <|-- CodeGen_lk
    CodeGen_Base <|-- CodeGen_c
    CodeGen_Base <|-- CodeGen_csharp
    CodeGen_Base <|-- CodeGen_matlab
    CodeGen_Base <|-- CodeGen_java
    CodeGen_Base <|-- CodeGen_vba
    CodeGen_Base <|-- CodeGen_json
    
    class CodeGen_lk {
        +SupportingFiles()
        +Header()
        +Input()
        +Output()
        +RunSSCModule()
        +Footer()
    }
    
    class Case {
        +GetConfiguration()
        +Values()
        +Equations()
    }
    
    class VarTable {
        +Get()
        +Set()
        +AsSSCData()
    }
    
    CodeGen_Base --> Case : references
    Case --> VarTable : contains
```

Sources: [src/codegenerator.h:66-116](), [src/codegenerator.cpp:159-242]()

The code generation system centers around the `CodeGen_Base` class, which defines the common interface for all language-specific generators. Each derived class implements language-specific methods to produce code that can run SAM simulations in that language.

Key components of the system include:

1. **Base Code Generator** - `CodeGen_Base` provides the overall structure and workflow for generating code for any supported language.

2. **Language-Specific Generators** - Classes like `CodeGen_c`, `CodeGen_matlab`, etc., implement language-specific code generation methods.

3. **Case Interface** - The code generator works with a SAM `Case` object, which contains the simulation configuration and variables.

4. **SSC Interface** - Generated code communicates with the SAM Simulation Core (SSC) to perform actual simulations.

Sources: [src/codegenerator.h:118-343](), [src/codegenerator.cpp:159-805]()

### Code Generation Process

The code generation process follows a consistent workflow regardless of the target language:

```mermaid
flowchart TD
    start["ShowCodeGenDialog()"] --> selectLang["Select Language"]
    selectLang --> selectFolder["Select Output Folder"]
    selectFolder --> gen["Generate JSON Data"]
    gen --> platform["Copy Platform Files"]
    platform --> support["Copy Supporting Files"]
    support --> header["Generate Header"]
    header --> inputs["Generate Inputs"]
    inputs --> cmModules["Run SSC Modules"]
    cmModules --> outputs["Generate Outputs"]
    outputs --> footer["Generate Footer"]
    footer --> end["End"]
```

Sources: [src/codegenerator.cpp:591-794]()

1. **User Initiates** - The user selects a case and chooses to generate code through the `ShowCodeGenDialog` function.

2. **Language Selection** - The user selects a target language (C, MATLAB, Java, etc.).

3. **Data Preparation** - The system prepares all variable data from the case and handles equations.

4. **Code Generation** - The system generates code in a sequence:
   - Platform-specific files are copied
   - Language-specific supporting files are added
   - Header code is generated
   - Input variables code is generated
   - SSC module execution code is generated
   - Output variables code is generated
   - Footer code is generated

5. **Output** - The complete code is written to the specified directory.

Sources: [src/codegenerator.cpp:476-579](), [src/codegenerator.cpp:591-794]()

## SAM API Generation

The SAM API provides a standardized interface for externally accessing SAM's simulation capabilities. Unlike the code generation system, which creates standalone code specific to a particular case, the API provides a consistent interface that can be used with any inputs.

### API Generation Process

```mermaid
flowchart TD
    samapi["SAM_api Project"] --> autogen["api_autogen"]
    autogen --> export["export_config"]
    export --> c_api["C API Headers/Implementation"]
    export --> py_api["Python API (PySAM)"]
    
    subgraph "API Structure"
        c_api --> mod_headers["Technology Module Headers"]
        c_api --> err_handler["Error Handler"]
        c_api --> sam_api["SAM_api.cpp"]
    end
    
    subgraph "Generated Files"
        mod_headers --> pv["SAM_Pvsamv1.h"]
        mod_headers --> csp["SAM_TcsmoltenSalt.h"]
        mod_headers --> battery["SAM_Battery.h"]
        mod_headers --> grid["SAM_Grid.h"]
        mod_headers --> financial["SAM_HostDeveloper.h"]
    end
```

Sources: [api/CMakeLists.txt:25-84](), [api/api_autogen/CMakeLists.txt:22-102]()

The API generation process involves several steps:

1. **Configuration Extraction** - The `export_config` tool analyzes SAM's configuration, extracting information about modules, their inputs, outputs, and equations.

2. **Code Generation** - Based on the extracted configuration, the tool generates C API headers and implementation files for each technology module.

3. **API Organization** - The generated API is organized by technology modules, each containing groups of related parameters.

4. **Library Building** - The generated code is compiled into the `SAM_api` shared library, which can be linked by external applications.

Sources: [api/CMakeLists.txt:77-167](), [api/api_autogen/CMakeLists.txt:103-206]()

### API Structure

The generated API follows a consistent structure across all technology modules:

```mermaid
classDiagram
    class SAM_table {
        +SAM_table_construct()
        +SAM_table_destruct()
        +SAM_table_get_num()
        +SAM_table_get_array()
        +SAM_table_set_num()
        +SAM_table_set_array()
    }
    
    class SAM_TechnologyModule {
        +SAM_TechnologyModule_execute()
        +SAM_TechnologyModule_Group1_param1_nset()
        +SAM_TechnologyModule_Group1_param1_nget()
        +SAM_TechnologyModule_Group1_param2_aset()
        +SAM_TechnologyModule_Group1_param2_aget()
    }
    
    SAM_TechnologyModule --> SAM_table : uses
```

Sources: [api/include/SAM_Grid.h:14-364](), [api/modules/SAM_MsptSfAndRecIsolated.cpp:13-477]()

Each technology module in the API has:

1. **Module Structure** - A `SAM_[ModuleName]` opaque type that represents the technology module.

2. **Execution Function** - A `SAM_[ModuleName]_execute()` function that runs the simulation.

3. **Parameter Groups** - Parameters organized into logical groups (e.g., "Weather", "PVArray", "Lifetime").

4. **Parameter Setters/Getters** - Type-specific functions to set and get parameters, following naming conventions:
   - `_nset` and `_nget` for numbers
   - `_aset` and `_aget` for arrays
   - `_mset` and `_mget` for matrices
   - `_sset` and `_sget` for strings

Sources: [api/include/SAM_Grid.h:14-364](), [api/include/SAM_MsptSfAndRecIsolated.h:14-467]()

## Supported Languages

The code generation system supports multiple programming languages, each with its own specialized generator class.

| Language | Generator Class    | File Extension | Primary Use Cases                         |
|----------|-------------------|----------------|------------------------------------------|
| JSON     | `CodeGen_json`    | .json          | Input data storage, PySAM integration    |
| LK       | `CodeGen_lk`      | .lk            | SAM's internal scripting language (SDKtool) |
| C        | `CodeGen_c`       | .c             | Compiled language integration            |
| C#       | `CodeGen_csharp`  | .cs            | .NET integration                         |
| MATLAB   | `CodeGen_matlab`  | .m             | Scientific computing, research           |
| Java     | `CodeGen_java`    | .java          | Cross-platform applications              |
| VBA      | `CodeGen_vba`     | .bas           | Microsoft Office integration             |

Sources: [src/codegenerator.h:118-343](), [src/codegenerator.cpp:596-757]()

Each language generator creates code that:

1. Initializes SSC data structures
2. Sets input parameters
3. Executes SSC compute modules
4. Retrieves and processes outputs
5. Handles language-specific idioms and conventions

The system also handles language-specific considerations such as memory management, data type conversions, and API calling conventions.

Sources: [src/codegenerator.cpp:806-1006](), [src/codegenerator.cpp:1010-1188]()

## PySAM Integration

PySAM is a Python package that provides Python bindings to SAM's simulation capabilities. The SAM code generation and API system includes specific support for PySAM through the `CodeGen_pySAM` class and specialized JSON output.

```mermaid
flowchart TD
    samapi["SAM API Generation"] --> pysam_json["PySAM JSON Generator"]
    pysam_json --> json_output["Generated JSON File"]
    json_output --> pysam["PySAM Package"]
    pysam --> python_user["Python Application"]
    
    subgraph "PySAM Structure"
        pysam --> pv["PySAM.Pvsamv1"]
        pysam --> csp["PySAM.TcsmoltenSalt"]
        pysam --> battery["PySAM.Battery"]
        pysam --> grid["PySAM.Grid"]
        pysam --> financial["PySAM.HostDeveloper"]
    end
```

Sources: [src/codegenerator.h:347-383](), [src/codegenerator.cpp:673-716]()

The PySAM integration works through:

1. **JSON Generation** - SAM can export case data to a JSON format specifically designed for PySAM.

2. **API Generation** - The `export_config` tool generates Python-compatible API definitions.

3. **Shared Library Interface** - PySAM uses the `SAM_api` shared library through Python's foreign function interface (ctypes).

4. **Module Structure** - PySAM mirrors the structure of the C API, with Python classes corresponding to technology modules and groups.

Sources: [api/api_autogen/CMakeLists.txt:148-206](), [api/CMakeLists.txt:148-167]()

## Usage Examples

### Using the Code Generator

The code generator is typically accessed through the SAM user interface:

1. Open a case in SAM
2. Select "Generate Code" from the File menu
3. Choose the target language and output directory
4. Review and use the generated code

Programmatically, the code generator can be invoked with:

```cpp
CodeGen_Base::ShowCodeGenDialog(caseWindow);
```

Sources: [src/codegenerator.cpp:591-794]()

### Using the SAM API

The SAM API can be used from C/C++ applications by:

1. Including the appropriate header files
2. Creating a SAM_table
3. Setting input parameters
4. Executing the simulation
5. Retrieving outputs

Example pattern (C):

```c
#include "SAM_api.h"
#include "SAM_Pvsamv1.h"

// Create a new PV model
SAM_table pvsamv1 = SAM_table_construct(NULL);

// Set module parameters
SAM_Pvsamv1_PVWatts_system_capacity_nset(pvsamv1, 100.0, NULL);

// Run simulation
SAM_Pvsamv1_execute(pvsamv1, 0, NULL);

// Get results
double annual_energy;
SAM_Pvsamv1_Outputs_annual_energy_nget(pvsamv1, &annual_energy, NULL);

// Free resources
SAM_table_destruct(pvsamv1, NULL);
```

Sources: [api/test/GenericSystem-External.h:52-147](), [api/test/test.cpp:44-56]()

## Advanced Features

### Hybrid System Support

The code generation system includes specialized support for hybrid systems (configurations with multiple technologies) through the `GenerateCodeHybrids` method.

```mermaid
flowchart TD
    case["SAM Case"] --> config["Check Configuration"]
    config --> hybrid{"Is Hybrid?"}
    
    hybrid -->|Yes| hybridGen["GenerateCodeHybrids()"]
    hybrid -->|No| normalGen["GenerateCode()"]
    
    hybridGen --> jsonData["Create JSON Data"]
    jsonData --> hybridModule["Run 'hybrid' Module"]
    
    normalGen --> jsonDataNormal["Create JSON Data"]
    jsonDataNormal --> runModules["Run Individual Modules"]
```

Sources: [src/codegenerator.cpp:333-474]()

Hybrid systems require special handling because:

1. They involve multiple compute modules working together
2. Variables may need to be shared between modules
3. Special "hybrid" inputs and outputs must be managed

The system handles these challenges by:

1. Identifying which inputs belong to which compute module
2. Setting up the appropriate module sequence
3. Ensuring proper data flow between modules

Sources: [src/codegenerator.cpp:333-440]()

### SSC Data Handling

The code generation system provides utilities for handling SSC data types, which is crucial for properly transferring data between SAM and external code:

| SSC Type    | Description                          | Handling Considerations             |
|-------------|--------------------------------------|-------------------------------------|
| SSC_STRING  | Text strings                         | Memory management, encoding         |
| SSC_NUMBER  | Numeric values (double precision)    | Precision, type conversion          |
| SSC_ARRAY   | 1D arrays of numbers                 | Size tracking, memory allocation    |
| SSC_MATRIX  | 2D matrices of numbers               | Dimensions, row-major ordering      |
| SSC_TABLE   | Hierarchical data structures         | Nested data, variable types         |

Sources: [src/codegenerator.cpp:92-149](), [deploy/runtime/sscapi.h:76-88]()

When large arrays or matrices exceed a threshold size (default: 288 elements), they are automatically written to separate CSV files to avoid generating excessively large code files.

Sources: [src/codegenerator.cpp:1083-1171]()

## Conclusion

The Code Generation and API system is a powerful feature of SAM that enables programmatic access to its simulation capabilities. Through code generation, developers can export specific cases to multiple programming languages, while the SAM API provides a standardized interface for building applications that leverage SAM's simulation engine.

Whether you're integrating SAM into a research workflow, building a web application, or creating custom analysis tools, the Code Generation and API system provides flexible options for accessing SAM's capabilities programmatically.

---

# Page: Scripting and Customization

# Scripting and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/libraries/Tidal Energy Converters.csv](deploy/libraries/Tidal Energy Converters.csv)
- [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk](deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk)
- [deploy/runtime/macros/Host Developer/tpo_sample_plot.png](deploy/runtime/macros/Host Developer/tpo_sample_plot.png)
- [deploy/runtime/macros/Solar Resource Interpolation.lk](deploy/runtime/macros/Solar Resource Interpolation.lk)
- [deploy/runtime/quickstart/Wind Wizard.lk](deploy/runtime/quickstart/Wind Wizard.lk)
- [deploy/runtime/quickstart/windwizard.samreport](deploy/runtime/quickstart/windwizard.samreport)
- [resource/exception.cpng](resource/exception.cpng)
- [resource/exception.png](resource/exception.png)
- [src/invoke.cpp](src/invoke.cpp)
- [src/library.cpp](src/library.cpp)
- [src/library.h](src/library.h)

</details>



The SAM (System Advisor Model) application provides extensive scripting and customization capabilities that allow users to extend its functionality, automate processes, create custom analyses, and generate specialized reports. This document details the LK scripting system integrated within SAM, available interface functions, special purpose scripts, and report generation capabilities.

For information about the variable system that scripts interact with, see [Variable System](#2.2). For details on code generation and external API integration, see [Code Generation and API](#6.3).

## LK Scripting Architecture

The LK (Lk) scripting language is the primary mechanism for extending and customizing SAM. It is a lightweight, procedural scripting language designed for scientific and engineering applications, with syntax similar to C/JavaScript.

```mermaid
graph TD
    User["User"] --> ScriptFile["LK Script Files"]
    User --> ScriptEditor["Script Editor"]
    ScriptEditor --> ScriptFile
    
    subgraph "SAM Application"
        ScriptFile --> LKEngine["LK Scripting Engine"]
        ScriptEditor --> LKEngine
        
        LKEngine --> InvokeAPI["SAM Script API Functions"]
        InvokeAPI --> CaseInt["Case Interface"]
        InvokeAPI --> VariableInt["Variable Interface"]
        InvokeAPI --> SimulationInt["Simulation Interface"]
        InvokeAPI --> VisualizationInt["Visualization Interface"]
        InvokeAPI --> ReportInt["Report Generation Interface"]
        
        CaseInt --> Case["Case Object"]
        VariableInt --> VarTable["Variable Tables"]
        SimulationInt --> Simulation["Simulation Engine"]
        VisualizationInt --> Graphs["Graphing System"]
        ReportInt --> Reports["Report Templates"]
    end
    
    subgraph "File System"
        MacroDir["Macros Directory"]
        ReportDir["Report Templates Directory"]
        RunScriptDir["Runtime Scripts Directory"]
    end
    
    MacroDir --> ScriptFile
    ReportDir --> Reports
    RunScriptDir --> LKEngine
```

Sources: [src/invoke.cpp:43-47](). [src/invoke.cpp:97-98]()

## LK Scripting Interface

The LK scripting interface exposes numerous functions that allow scripts to interact with SAM's core systems, including:

### System Information Functions

| Function | Description | Example Usage |
|----------|-------------|---------------|
| `samver()` | Returns SAM version string | `version = samver()` |
| `appdir()` | Returns application directory | `app_path = appdir()` |
| `runtimedir()` | Returns runtime data directory | `runtime_path = runtimedir()` |
| `userlocaldatadir()` | Returns user's local data directory | `user_data = userlocaldatadir()` |
| `webapi()` | Returns URL for SAM web API | `api_url = webapi("nsrdb_query")` |

Sources: [src/invoke.cpp:101-105](). [src/invoke.cpp:411-421](). [src/invoke.cpp:401-405]()

### Variable Access and Configuration

```mermaid
flowchart LR
    Script["LK Script"] --> Interface["SAM Script Interface"]
    
    subgraph "Variable Access"
        Interface --> Get["get()"] 
        Interface --> Set["set()"]
        Interface --> VarInfo["varinfo()"]
        Interface --> Output["output()"]
    end
    
    subgraph "Configuration"
        Interface --> Technology["technology()"]
        Interface --> Financing["financing()"]
        Interface --> AddConfig["addconfig()"]
        Interface --> SetConfig["setconfig()"]
        Interface --> ConfigOpt["configopt()"]
        Interface --> SetModules["setmodules()"]
    end
    
    Get --> VarTable["Variable Table"]
    Set --> VarTable
    VarInfo --> VarTable
    Output --> SimResults["Simulation Results"]
    
    Technology --> Config["Configuration System"]
    Financing --> Config
    AddConfig --> Config
    SetConfig --> Config
    ConfigOpt --> Config
    SetModules --> Config
```

Sources: [src/invoke.cpp:696-703](). [src/invoke.cpp:423-471](). [src/invoke.cpp:1167-1174]()

### Visualization Functions

| Function | Description |
|----------|-------------|
| `dview()` | Creates a separate data viewer for viewing datasets |
| `dview_wave()` | View wave weather data file |
| `dview_tidal()` | View tidal weather data file |
| `dview_solar()` | View solar weather data file |
| `agraph()` | Create an autograph for results visualization |
| `logmsg()` | Output a message to the SAM log |

Sources: [src/invoke.cpp:108-161](). [src/invoke.cpp:169-308](). [src/invoke.cpp:1058-1092]()

### Results Processing Functions

| Function | Description |
|----------|-------------|
| `metric()` | Add an output metric to the current configuration |
| `metric_table()` | Add an output metric table |
| `metric_row()` | Add an output metric row |
| `cfline()` | Add cash flow line items |
| `cfrow()` | Add cash flow row with cell items |
| `new_baseline()` | Create a new baseline section in loss diagram |
| `add_loss_term()` | Add a loss to the loss diagram |
| `add_gain_term()` | Add a gain to the loss diagram |

Sources: [src/invoke.cpp:964-1007](). [src/invoke.cpp:1009-1056](). [src/invoke.cpp:1094-1165]()

## Data Flow in Script Execution

The following diagram illustrates how data flows when executing a script in SAM:

```mermaid
flowchart TD
    ScriptFile["LK Script File"] --> LkParser["LK Parser"]
    LkParser --> LkExecutor["LK Executor"]
    
    subgraph "Script Execution Environment"
        LkExecutor --> FunctionCalls["SAM API Function Calls"]
        LkExecutor --> DataAccess["Data Access Operations"]
        LkExecutor --> Calculations["Script Calculations"]
        LkExecutor --> ControlFlow["Control Flow Logic"]
    end
    
    FunctionCalls --> FunctionRegistry["SAM Function Registry"]
    FunctionRegistry --> CoreFunctions["Core SAM Functions"]
    DataAccess --> VarGet["get() Operations"]
    DataAccess --> VarSet["set() Operations"]
    
    VarGet --> VarTable["Variable Tables"]
    VarSet --> VarTable
    VarTable --> Case["Case Object"]
    
    FunctionCalls --> SimulationAPI["Simulation API"]
    SimulationAPI --> Simulation["Simulation Engine"]
    Simulation --> SimResults["Simulation Results"]
    SimResults --> VarTable
    
    FunctionCalls --> VisualizationAPI["Visualization API"]
    VisualizationAPI --> PlotSystem["Plotting System"]
    VisualizationAPI --> TableSystem["Table Generation"]
    
    FunctionCalls --> UIInteraction["UI Interaction"]
    UIInteraction --> MessageBoxes["Message Boxes"]
    UIInteraction --> InputDialogs["Input Dialogs"]
    UIInteraction --> FileDialogs["File Dialogs"]
```

Sources: [src/invoke.cpp:97-100](). [src/invoke.cpp:33-47]()

## Macro System

Macros are LK scripts that can be run from within SAM to perform specific tasks or analyses. They are stored in the `deploy/runtime/macros` directory and can be accessed through the Macros menu in SAM.

### Example Macro: Solar Resource Interpolation

This specialized script interpolates solar resource data from hourly, 30-minute, or 5-minute data to sub-hourly data. It demonstrates many aspects of SAM scripting:

1. Script documentation with `/*@...@*/` for display in the UI
2. Parameter definition with `//@ name=...` syntax
3. Functions for data processing and calculations
4. File I/O operations
5. Integration with SAM variables

```mermaid
flowchart TB
    subgraph "Solar Resource Interpolation Macro"
        UserInput["User Input Parameters"] --> ReadFile["Read Input File"]
        ReadFile --> IdentifyCase["Identify Data Structure"]
        IdentifyCase --> Interpolate["Interpolate Data"]
        Interpolate --> SunRiseCheck["Check Sunrise/Sunset"]
        SunRiseCheck --> OutputFile["Write Output File"]
        OutputFile --> SetInSAM["Set in SAM Application"]
    end
    
    subgraph "Main Functions"
        Linear["linear_interpolate()"] 
        SunPosition["sun_over_horizon()"]
        ShiftForward["shift_forward()"]
        ResourceInterpolate["solar_resource_interpolate()"]
    end
    
    Interpolate --> Linear
    SunRiseCheck --> SunPosition
    Interpolate --> ShiftForward
    Interpolate --> ResourceInterpolate
    
    subgraph "SAM Integration"
        SetInSAM --> WeatherFile["Weather File Variable"]
        WeatherFile --> Simulation["Simulation"]
    end
```

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk:1-36](). [deploy/runtime/macros/Solar Resource Interpolation.lk:37-48](). [deploy/runtime/macros/Solar Resource Interpolation.lk:47-105]()

### Example Macro: Wind Wizard

The Wind Wizard is a guided setup tool for wind power models that demonstrates UI interaction, simulation control, and visualization:

1. User Interface Interaction:
   - Location selection
   - Turbine selection
   - Farm layout
   - Loss settings
   - Financial parameters

2. Highlights UI elements in the main application to guide users
3. Runs simulation and displays results
4. Optionally generates a report and tornado chart

Sources: [deploy/runtime/quickstart/Wind Wizard.lk:15-39](). [deploy/runtime/quickstart/Wind Wizard.lk:86-123](). [deploy/runtime/quickstart/Wind Wizard.lk:324-350]()

## Special Purpose Scripts

SAM includes special purpose scripts for specific tasks. These scripts are accessible through the UI or can be run programmatically.

### Solar Resource Interpolation

This script allows users to interpolate solar resource data to different time intervals, making it useful for sub-hourly simulations:

- Supports interpolation from hourly, 30-minute, or 5-minute data
- Handles sunrise/sunset transitions correctly
- Properly interpolates different data types (irradiance, wind, temperature)
- Works with different data measurement regimes

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk:47-105](). [deploy/runtime/macros/Solar Resource Interpolation.lk:301-393](). [deploy/runtime/macros/Solar Resource Interpolation.lk:554-644]()

### PPA Price Analysis

The "Indifference vs PPA Price" script calculates the host indifference point over a range of system sizes for Third Party Ownership models:

- Analyzes PPA prices and host indifference points across system sizes
- Runs multiple simulations for parametric analysis
- Generates visualizations of results
- Optionally saves results to CSV and PNG files

Sources: [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk:152-181](). [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk:90-130]()

## Report Generation

SAM's report generation system uses templates with embedded LK scripts to create customized reports based on simulation results.

```mermaid
flowchart TD
    subgraph "Report Generation Process"
        Template["Report Template (.samreport)"] --> ReportGenerator["Report Generator"]
        SimulationResults["Simulation Results"] --> ReportGenerator
        ScriptData["Script-Generated Data"] --> ReportGenerator
        ReportGenerator --> PDFReport["PDF Report"]
    end
    
    subgraph "Report Template Components"
        SamReportScriptObject["SamReportScriptObject"] --> TemplateSections["Template Sections"]
        TemplateSections --> HeaderSection["Header Section"]
        TemplateSections --> DataSection["Data Processing Section"]
        TemplateSections --> ResultsSection["Results Visualization Section"]
        TemplateSections --> SummarySection["Summary Section"]
    end
    
    subgraph "LK Script Integration"
        DataSection --> VariableAccess["Variable Access (var())"]
        DataSection --> Formatting["Data Formatting (sprintf())"]
        DataSection --> Calculations["Custom Calculations"]
        ResultsSection --> Tables["Table Generation"]
        ResultsSection --> Graphs["Graph Generation"]
    end
```

The report templates can include:

1. Static text and formatting
2. Dynamic content based on simulation results
3. Tables generated from simulation data
4. Graphs and charts visualizing results
5. Embedded LK scripts for calculations and conditional content
6. Styling information

Sources: [deploy/runtime/quickstart/windwizard.samreport:2-76](). [deploy/runtime/quickstart/windwizard.samreport:76-145](). [deploy/runtime/quickstart/windwizard.samreport:304-358]()

## Creating and Managing Libraries

SAM supports creating and managing libraries of components through both the API and scripting interface.

```mermaid
flowchart LR
    subgraph "Library System"
        LibraryFiles["Library Files (.csv)"] --> LibraryManager["Library Manager"]
        LibraryManager --> LibraryCtrl["Library Control UI"]
        LibraryManager --> ScriptingInterface["Scripting Interface"]
    end
    
    subgraph "Library Operations"
        ScriptingInterface --> Load["library() - Load Library"]
        ScriptingInterface --> Find["Library::Find() - Find Library"]
        ScriptingInterface --> ListAll["Library::ListAll() - List Libraries"]
        ScriptingInterface --> Apply["ApplyEntry() - Apply Entry to Variables"]
    end
    
    LibraryCtrl --> LibraryListView["Library List View"]
    LibraryListView --> EntrySelection["Entry Selection"]
    EntrySelection --> Apply
    
    subgraph "Library Content"
        LibraryFiles --> Fields["Field Definitions"]
        LibraryFiles --> Entries["Library Entries"]
        LibraryFiles --> VariableMappings["Variable Mappings"]
    end
```

The library system allows:

1. Loading libraries from CSV files
2. Mapping library entries to SAM variables
3. Searching and filtering library entries
4. Applying library entries to SAM cases
5. Creating custom libraries

Sources: [src/library.h:56-89](). [src/library.cpp:146-215](). [src/library.cpp:334-370]()

## Conclusion

SAM's scripting and customization capabilities provide a powerful way to extend its functionality, automate workflows, perform custom analyses, and generate specialized outputs. The LK scripting interface allows users to interact with all aspects of SAM, from variables and simulations to visualizations and reports.

By leveraging these features, users can create custom tools tailored to their specific needs, automating repetitive tasks, implementing new analysis methods, and creating specialized reports. The scripting system makes SAM an extensible platform that can adapt to various renewable energy modeling and analysis requirements.

---

# Page: LK Scripting Interface

# LK Scripting Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/libraries/Tidal Energy Converters.csv](deploy/libraries/Tidal Energy Converters.csv)
- [src/invoke.cpp](src/invoke.cpp)
- [src/library.cpp](src/library.cpp)
- [src/library.h](src/library.h)

</details>



The LK Scripting Interface provides the foundation for extending and customizing SAM through its embedded scripting language. This document covers the functions, architecture, and usage patterns of the LK scripting system in SAM. For information about specific scripts and how they configure SAM for different technologies, see [Special Purpose Scripts](#7.2). For details on report generation using LK, see [Report Generation](#7.3).

## Overview of LK in SAM

LK is a lightweight scripting language embedded in SAM that allows users and developers to:

1. Define technology and financing configurations
2. Control UI behavior
3. Create custom visualizations and reports
4. Extend SAM's functionality with custom calculations
5. Automate workflows

SAM provides numerous built-in functions that allow LK scripts to interact with the core application framework and modify SAM's behavior without changing the underlying C++ code.

```mermaid
graph TD
    LKScript["LK Script (.lk file)"] --> |"executed by"| LKEngine["LK Scripting Engine"]
    LKEngine --> |"calls SAM-specific\nfunctions"| SAMInterface["SAM LK Interface Functions"]
    
    SAMInterface --> CaseFunctions["Case Functions 
    (value, output, etc.)"]
    SAMInterface --> UIFunctions["UI Functions
    (property, enable, etc.)"]
    SAMInterface --> VisFunctions["Visualization Functions
    (metric, agraph, etc.)"]
    SAMInterface --> ConfigFunctions["Configuration Functions
    (addconfig, setconfig, etc.)"]
    
    CaseFunctions --> |"read/modify"| CaseData["Case Data"]
    UIFunctions --> |"control"| UserInterface["User Interface"]
    VisFunctions --> |"create"| Results["Results & Reports"]
    ConfigFunctions --> |"define"| Configuration["SAM Configuration"]
```

Sources: [src/invoke.cpp:100-1166](src/invoke.cpp:100-1166)

## Core Architecture

The LK interface in SAM operates through a system of callback contexts that provide scripts with access to different parts of the application:

```mermaid
graph TD
    LKInvoke["lk::invoke_t
    (function call context)"] --> |"user_data contains"| Contexts["Callback Contexts"]
    
    Contexts --> CaseContext["CaseCallbackContext
    (access to Case)"]
    Contexts --> UIContext["UICallbackContext
    (access to UI)"]
    Contexts --> ResultsContext["ResultsCallbackContext
    (access to Results)"]
    Contexts --> LossContext["LossDiagCallbackContext
    (access to Loss Diagrams)"]
    Contexts --> CodeGenContext["CodeGenCallbackContext
    (access to Code Generation)"]
    
    CaseContext --> |"GetCase()"| Case["Case Object"]
    CaseContext --> |"GetValues()"| VarTable["Variable Tables"]
    
    UIContext --> |"InputPage()"| InputPage["ActiveInputPage"]
    UIContext --> |"FindActiveObject()"| UIObjects["UI Objects"]
    
    ResultsContext --> |"GetResultsViewer()"| ResultsViewer["ResultsViewer"]
    
    LossContext --> |"GetDiagram()"| LossDiag["LossDiagramObject"]
    LossContext --> |"GetSimulation()"| Simulation["Simulation"]
```

Sources: [src/invoke.cpp:1176-1262](src/invoke.cpp:1176-1262)

## System Functions

These functions provide access to SAM system information and resources.

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `samver()` | Get SAM version | none | string |
| `appdir()` | Get application directory | none | string |
| `runtimedir()` | Get runtime data directory | none | string |
| `userlocaldatadir()` | Get user's local data directory | none | string |
| `webapi([name])` | Get URL for SAM web API | string:name (optional) | string |
| `logmsg(...)` | Output message to SAM log | any | none |

Sources: [src/invoke.cpp:101-421](src/invoke.cpp:101-421)

## Configuration Functions

These functions are used to define SAM's technology and financing options, primarily in the startup.lk script.

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `addconfig(tech, financings)` | Add technology+financing configuration | string:tech, array:financings | none |
| `setconfig(tech, financing)` | Set active configuration | string:tech, string:financing | none |
| `configopt(config_name, options)` | Set configuration options | string:config_name, table:options | none |
| `setmodules(module_names)` | Set simulation models | array:module_names | none |
| `sethybridvariabledependencies(deps)` | Set hybrid variable dependencies | table:dependencies | none |
| `addpage(pages, properties)` | Add input pages | array:pages, table:properties | none |
| `setting(name, value)` | Set configuration setting | string:name, string/table:value | none |

Sources: [src/invoke.cpp:423-642](src/invoke.cpp:423-642)

## Case and Variable Functions

These functions access and manipulate case data.

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `value(name [,value, trigger])` | Get or set variable value | string:name, variant:value (optional), bool:trigger (optional) | variant |
| `is_assigned(name)` | Check if variable exists | string:name | boolean |
| `output(name)` | Get output variable value | string:name | variant |
| `varinfo(name)` | Get variable metadata | string:name | table |
| `technology()` | Get current technology | none | string |
| `financing()` | Get current financing | none | string |
| `analysis_period()` | Get current analysis period | none | number |
| `analysis_period_old()` | Get previous analysis period | none | number |

Sources: [src/invoke.cpp:1228-1262](src/invoke.cpp:1228-1262)

## UI Interaction Functions

These functions allow scripts to interact with the SAM user interface.

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `property(name, property [,value])` | Get/set widget property | string:name, string:property, variant:value (optional) | variant |
| `enable(name, enable)` | Enable/disable widget | string:name, boolean:enable | none |
| `show(name, show)` | Show/hide widget | string:name, boolean:show | none |
| `refresh([name])` | Refresh UI element | string:name (optional) | none |
| `setplot(name)` | Set plot target | string:name | boolean |
| `clearplot([name])` | Clear plot | string:name (optional) | none |

Sources: [src/invoke.cpp:1355-1470](src/invoke.cpp:1355-1470)

## Visualization Functions

These functions create data visualizations and result displays.

### Data Viewing Functions

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `dview(num_datasets, timestep, window_name, ...)` | Create data viewer | number:num_datasets, number:timestep, string:window_name, ... | none |
| `dview_wave(filename)` | View wave data file | string:filename | boolean |
| `dview_tidal(filename)` | View tidal data file | string:filename | boolean |
| `dview_solar(filename)` | View solar data file | string:filename | boolean |

Sources: [src/invoke.cpp:108-390](src/invoke.cpp:108-390)

### Results and Metrics Functions

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `agraph(Y, title, xlabel, ylabel, ...)` | Create auto graph | string:Y, string:title, string:xlabel, string:ylabel, ... | none |
| `metric(variable [,options])` | Add output metric | string:variable, table:options (optional) | none |
| `metric_table(tableName [,options])` | Add metric table | string:tableName, table:options (optional) | none |
| `metric_row(variables [,options])` | Add metric row | string:variables, table:options (optional) | none |
| `cfline(names [,digits, scale, col_offset])` | Add cash flow line | string:names, number:digits (optional), number:scale (optional), number:column_offset (optional) | none |
| `cfrow(names [,digits, scale])` | Add cash flow row | string:names, number:digits (optional), number:scale (optional) | none |

Sources: [src/invoke.cpp:962-1166](src/invoke.cpp:962-1166)

### Loss Diagram Functions

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `new_baseline(variable, text)` | Create baseline section | string:variable, string:text | none |
| `add_loss_term(variable, text)` | Add loss term | string:variable, string:text | none |
| `add_gain_term(variable, text)` | Add gain term | string:variable, string:text | none |

Sources: [src/invoke.cpp:1009-1056](src/invoke.cpp:1009-1056)

## Settings Functions

These functions provide access to SAM application settings.

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| `get_settings(name)` | Get setting value | string:name | string |
| `set_settings(name, value)` | Set setting value | string:name, string:value | none |

Sources: [src/invoke.cpp:645-669](src/invoke.cpp:645-669)

## Library Functions

SAM provides functions for working with component and resource libraries.

| Function | Description | Arguments | Return Value |
|----------|-------------|-----------|-------------|
| Various library functions | Access component libraries | varies | varies |

Sources: [src/library.cpp:165-202](src/library.cpp:165-202), [src/library.h:56-202](src/library.h:56-202)

## Usage Patterns

### Technology Configuration

LK scripts (primarily startup.lk) define SAM's technology and financing configurations. Here's a typical pattern:

```
// Add a new technology with financing options
addconfig('Photovoltaic', ['Residential', 'Commercial', 'Third-Party']);

// Set configuration metadata
configopt('Photovoltaic', {
    'long_name': 'Photovoltaic System',
    'short_name': 'PV',
    'description': 'Grid-connected photovoltaic system',
    'tree_parent': 'Renewable Energy'
});

// Set simulation modules
setmodules(['pvsamv1']);

// Add input pages
addpage([
    ['Location and Resource', 'Solar Resource'],
    ['System Design', 'Module', 'Inverter']
], {
    'sidebar': 'System Design',
    'help': 'pv_system',
    'exclusive_var': 'system_design_mode',
    'exclusive_tabs': true
});
```

### UI Interaction

LK scripts can dynamically control UI behavior:

```
// Show/hide UI elements based on conditions
value('ui_option', option);
show('detailed_inputs', value('show_details') == 1);
enable('calculate_button', value('inputs_valid') == 1);

// Set properties
property('chart', 'background_color', [240, 240, 240]);
```

### Results Visualization

LK scripts define how results are displayed:

```
// Create metrics for results summary
metric('lcoe_nom', {
    'mode': 'f',
    'deci': 3,
    'thousep': true,
    'pre': '$',
    'post': '/kWh',
    'label': 'LCOE (nominal)'
});

// Create a graph
agraph('annual_energy', 'Annual Energy Production', 'Year', 'kWh');

// Add cash flow table items
cfline('cf_operating_expenses', 2, 1000);
```

### Loss Diagrams

LK scripts create loss diagrams:

```
// Define loss diagram
new_baseline('gross_energy', 'Gross Energy Production');
add_loss_term('dc_losses', 'DC Losses');
add_loss_term('ac_losses', 'AC Losses');
```

## Internal Implementation

The LK Scripting Interface is implemented in `invoke.cpp`, which defines numerous `fcall_*` functions that handle script requests. These functions:

1. Parse arguments from the LK script
2. Extract the appropriate callback context
3. Perform the requested operation using SAM's C++ internals
4. Return results to the script

Each function includes documentation using the `LK_DOC` macro, which defines the function's name, purpose, and parameter signature.

Sources: [src/invoke.cpp:100-1166](src/invoke.cpp:100-1166)

## Integration with SAM Architecture

The LK Scripting Interface is a central part of SAM's architecture, bridging between configuration scripts and the core application framework.

```mermaid
flowchart LR
    subgraph "Script System"
        StartupLK["startup.lk"] -->|"defines\nconfigurations"| ConfigSystem["SAM.Config()"]
        MetricsLK["metrics.lk"] -->|"defines\nmetrics"| ResultsSystem["ResultsViewer"]
        CashflowLK["cashflow.lk"] -->|"defines\ncash flow"| ResultsSystem
        LossdiagLK["lossdiag.lk"] -->|"defines\nloss diagrams"| ResultsSystem
    end
    
    subgraph "Core System"
        ConfigSystem -->|"creates"| Case["Case Object"]
        Case -->|"runs"| Simulation["Simulation"]
        Simulation -->|"produces"| OutputData["Output Data"]
        OutputData -->|"displayed in"| ResultsSystem
    end
    
    subgraph "UI System"
        Case -->|"populates"| InputPages["Input Pages"]
        InputPages -->|"user input"| Case
    end
    
    subgraph "LK Interface"
        LKFunctions["LK Interface Functions"] -->|"access"| Case
        LKFunctions -->|"modify"| InputPages
        LKFunctions -->|"configure"| ResultsSystem
        LKFunctions -->|"configure"| ConfigSystem
    end
```

Sources: [src/invoke.cpp:33-95](src/invoke.cpp:33-95)

---

# Page: Special Purpose Scripts

# Special Purpose Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk](deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk)
- [deploy/runtime/macros/Host Developer/tpo_sample_plot.png](deploy/runtime/macros/Host Developer/tpo_sample_plot.png)
- [deploy/runtime/macros/Solar Resource Interpolation.lk](deploy/runtime/macros/Solar Resource Interpolation.lk)
- [deploy/runtime/quickstart/Wind Wizard.lk](deploy/runtime/quickstart/Wind Wizard.lk)
- [deploy/runtime/quickstart/windwizard.samreport](deploy/runtime/quickstart/windwizard.samreport)
- [resource/exception.cpng](resource/exception.cpng)
- [resource/exception.png](resource/exception.png)

</details>



Special Purpose Scripts in the SAM (System Advisor Model) are specialized LK scripts that extend the functionality of the base application by providing targeted tools for specific analysis tasks, data processing, and visualization. These scripts are distinct from the core simulation engine and the general LK scripting interface covered in [LK Scripting Interface](#7.1), as they are purpose-built to solve particular problems or automate complex workflows.

## Overview of Special Purpose Scripts

Special purpose scripts in SAM are typically implemented as `.lk` files located in the `deploy/runtime/macros` directory. These scripts leverage the LK scripting engine to provide specialized functionality that includes:

- Data processing and conversion
- Guided workflows (wizards)
- Advanced analyses not included in the base application
- Custom visualization and reporting

The scripts are designed to run from within SAM and are usually accessible through the Macros menu or specific UI elements in the application.

```mermaid
flowchart TD
    User["User"] --> SAM["SAM Application"]
    SAM --> MacrosMenu["Macros Menu"]
    MacrosMenu --> SpecialScripts["Special Purpose Scripts"]
    
    SpecialScripts --> SolarInterp["Solar Resource Interpolation"]
    SpecialScripts --> WindWizard["Wind Wizard"]
    SpecialScripts --> HostDev["Host Developer Tools"]
    SpecialScripts --> OtherScripts["Other Specialized Scripts"]
    
    SolarInterp --> Results["Visualization/Results"]
    WindWizard --> Results
    HostDev --> Results
    OtherScripts --> Results
```

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk](), [deploy/runtime/quickstart/Wind Wizard.lk](), [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk]()

## Key Examples of Special Purpose Scripts

### Solar Resource Interpolation

The Solar Resource Interpolation script provides functionality to interpolate hourly, 30-minute, or 5-minute solar resource data to sub-hourly intervals. This is particularly useful for matching solar resource data with load profiles or for more detailed simulations.

```mermaid
flowchart LR
    InputSelection["Input Selection"] --> InputProcessing["Input Processing"]
    InputProcessing --> Identification["Data Regime Identification"]
    Identification --> Interpolation["Linear Interpolation"]
    Interpolation --> SunriseSunset["Sunrise/Sunset Correction"]
    SunriseSunset --> OutputGeneration["Interpolated File Generation"]
    OutputGeneration --> ResourceUpdate["Update SAM Resource"]
    
    subgraph "User Options"
        IntervalOptions["Interval Length Options"]
        FileSelection["File Selection Methods"]
    end
    
    IntervalOptions --> InputSelection
    FileSelection --> InputSelection
```

The script supports several key features:
- Interval options including matching to load data or specific minute intervals (5, 10, 15, 30 min)
- Automatic detection of input data formats and sampling regimes
- Special handling for wind direction (periodic interpolation)
- Prevention of irradiance interpolation across sunrise/sunset boundaries
- Integration with SAM's weather data system

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk:1-819]()

#### Technical Implementation

The Solar Resource Interpolation script uses several specialized functions:

| Function | Purpose |
|----------|---------|
| `linear_interpolate` | Performs linear interpolation between two values with special handling for wind direction and other data types |
| `extrapolate` | Extrapolates values beyond the existing data points |
| `identify_case` | Determines the type of input data (instantaneous vs. averaged, measurement interval) |
| `sun_over_horizon` | Calculates sunrise and sunset times for a given location and date |
| `check_sunup` | Ensures interpolated irradiance values are zero during nighttime hours |
| `solar_resource_interpolate` | Main function that orchestrates the interpolation process |

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk:47-678]()

### Wind Wizard

The Wind Wizard is a guided tutorial script that walks users through setting up a wind power project in SAM. It provides step-by-step instructions and highlights relevant UI elements to help users learn how to use the wind power capabilities of SAM.

```mermaid
flowchart TD
    Welcome["Welcome Screen"] --> CaseManagement["Case Management"]
    CaseManagement --> ResourceSelection["Wind Resource Selection"]
    ResourceSelection --> TurbineSelection["Wind Turbine Selection"]
    TurbineSelection --> FarmLayout["Wind Farm Layout"]
    FarmLayout --> Losses["Set Losses"]
    Losses --> Finances["Financial Parameters"]
    Finances --> RunSimulation["Run Simulation"]
    RunSimulation --> ReportGeneration["Report Generation"]
    
    subgraph "Interactive Elements"
        UIHighlighting["UI Element Highlighting"]
        UserInputPrompts["User Input Prompts"]
        ValidationChecks["Input Validation Checks"]
    end
    
    UIHighlighting --- ResourceSelection
    UIHighlighting --- TurbineSelection
    UIHighlighting --- FarmLayout
    UIHighlighting --- Finances
    
    UserInputPrompts --- CaseManagement
    UserInputPrompts --- FarmLayout
    UserInputPrompts --- Finances
    
    ValidationChecks --- FarmLayout
```

Key features of the Wind Wizard include:
- Interactive UI element highlighting to guide users
- Input validation and constraints
- Automatic configuration of system parameters
- Generation of summary reports and visualizations
- Optional tornado chart analysis for sensitivity studies

Sources: [deploy/runtime/quickstart/Wind Wizard.lk:1-492]()

### Host Developer Tools

SAM includes specialized scripts for analyzing third-party ownership arrangements, such as the "Indifference vs PPA Price" script. This script calculates the host indifference point over a range of system sizes for the Third Party Ownership - Host / Developer model.

```mermaid
flowchart TD
    InputParameters["Input Parameters"] --> ParametricSimulation["Parametric Simulation"]
    ParametricSimulation --> ResultsCollection["Results Collection"]
    ResultsCollection --> Visualization["Visualization"]
    ResultsCollection --> TableGeneration["Table Generation"]
    
    subgraph "Input Parameters"
        MinCapacity["Minimum DC Capacity"]
        Increment["Capacity Increment"]
        NumSteps["Number of Sizes"]
    end
    
    subgraph "Collected Results"
        PPA["PPA Price"]
        IndifferencePoint["Host Indifference Point"]
        DevNPV["Developer NPV"]
        HostNPV["Host NPV"]
        DevIRR["Developer IRR"]
    end
    
    MinCapacity --> InputParameters
    Increment --> InputParameters
    NumSteps --> InputParameters
    
    ResultsCollection --> PPA
    ResultsCollection --> IndifferencePoint
    ResultsCollection --> DevNPV
    ResultsCollection --> HostNPV
    ResultsCollection --> DevIRR
```

The script provides valuable insights by:
- Running multiple simulations across a range of system sizes
- Calculating both PPA prices and host indifference points
- Generating visualizations comparing these metrics
- Creating detailed results tables for further analysis
- Identifying economically beneficial system sizes

Sources: [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk:1-181]()

## Technical Architecture of Special Purpose Scripts

SAM's special purpose scripts follow a common architecture pattern that leverages the LK scripting engine to extend SAM's capabilities.

```mermaid
flowchart TD
    subgraph "Script Components"
        Header["Documentation Header"]
        Params["UI Parameters"]
        Validation["Input Validation"]
        Computation["Computational Logic"]
        Visualization["Results Visualization"]
        FileSaving["File Output"]
    end
    
    subgraph "SAM Integration Points"
        LKEngine["LK Scripting Engine"]
        CaseAccess["Case/Variable Access"]
        UIFunctions["UI Functions"]
        SimulationAPI["Simulation API"]
        PlottingEngine["Plotting Engine"]
    end
    
    Header --> Params
    Params --> Validation
    Validation --> Computation
    Computation --> Visualization
    Visualization --> FileSaving
    
    LKEngine --- Header
    LKEngine --- Params
    LKEngine --- Computation
    
    CaseAccess --- Validation
    CaseAccess --- Computation
    
    UIFunctions --- Params
    UIFunctions --- Validation
    
    SimulationAPI --- Computation
    
    PlottingEngine --- Visualization
```

### Common Implementation Patterns

Special purpose scripts typically share several implementation patterns:

1. **Documentation Header**: Scripts begin with a detailed documentation header enclosed in `/*@` and `@*/` that describes the script's purpose and usage.

2. **UI Parameter Definitions**: Parameters for user interaction are defined using special comments like `//@ name=param;type=type;label=Label;value=value`.

3. **Function-Based Structure**: Scripts are organized into specialized functions that handle specific aspects of the task.

4. **SAM API Integration**: Scripts interact with SAM's core functionality through specific API functions:
   - `get()/set()` for accessing and modifying variables
   - `simulate()` for running simulations
   - `csvread()/csvwrite()` for file I/O
   - `plot()/newplot()` for visualization

5. **Main Function Pattern**: Many scripts include a `main()` function that orchestrates the overall script execution.

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk:1-36](), [deploy/runtime/macros/Solar Resource Interpolation.lk:766-819]()

## Using Special Purpose Scripts

Special purpose scripts are designed to be executed from within SAM through one of several methods:

1. **Macros Menu**: Most special purpose scripts are accessible through the Macros menu in SAM.

2. **Context-Specific UI Elements**: Some scripts may be accessible through specific buttons or menu items in relevant parts of the SAM interface.

3. **Script Library**: Scripts can be browsed and executed from SAM's script library interface.

When a script is executed, it typically:

1. Presents a user interface for configuring script-specific parameters
2. Validates inputs and provides feedback on invalid configurations
3. Performs the specialized processing or analysis
4. Generates visual outputs (plots, tables) and/or file outputs
5. Updates SAM variables when appropriate

## Extending Special Purpose Scripts

The SAM framework allows for the creation of custom special purpose scripts to address specific analysis needs. New scripts can be developed by:

1. Creating a new `.lk` file with appropriate documentation and parameter definitions
2. Implementing the specialized functionality using the LK scripting language and SAM APIs
3. Adding the script to the appropriate location in the `deploy/runtime/macros` directory structure

Custom scripts can leverage all the capabilities of the LK scripting engine, including access to SAM's internal variables, simulation capabilities, and visualization tools.

Sources: [deploy/runtime/macros/Solar Resource Interpolation.lk](), [deploy/runtime/quickstart/Wind Wizard.lk](), [deploy/runtime/macros/Host Developer/Indifference vs PPA Price.lk]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/reports/basic.samreport](deploy/runtime/reports/basic.samreport)
- [deploy/runtime/reports/mewave.samreport](deploy/runtime/reports/mewave.samreport)
- [deploy/runtime/reports/pv.samreport](deploy/runtime/reports/pv.samreport)
- [deploy/runtime/reports/pvbattery.samreport](deploy/runtime/reports/pvbattery.samreport)
- [deploy/runtime/ui/Electric Load Data.json](deploy/runtime/ui/Electric Load Data.json)
- [deploy/runtime/ui/Grid Outage.json](deploy/runtime/ui/Grid Outage.json)
- [deploy/runtime/ui/Utility Rate - Demand Charge.json](deploy/runtime/ui/Utility Rate - Demand Charge.json)
- [deploy/runtime/ui/Utility Rate - Energy Charge.json](deploy/runtime/ui/Utility Rate - Energy Charge.json)
- [deploy/runtime/ui/Utility Rate - Flat.json](deploy/runtime/ui/Utility Rate - Flat.json)
- [src/p50p90.cpp](src/p50p90.cpp)
- [src/p50p90.h](src/p50p90.h)
- [src/reports.cpp](src/reports.cpp)
- [src/reports.h](src/reports.h)
- [src/stochastic.cpp](src/stochastic.cpp)
- [src/stochastic.h](src/stochastic.h)

</details>



This document describes the report generation system in SAM, which allows users to create, customize, and export formatted reports of simulation results and system configuration. The reporting system uses templates with scriptable components to dynamically create PDF reports based on case data.

## Overview

SAM's report generation system provides a way to create standardized, presentation-quality documentation of simulation setups and results. The system consists of several key components:

1. **Report Templates**: Predefined `.samreport` files with layouts, formatting, and scripts
2. **Report Objects**: Specialized components that render text, tables, graphs, and other visual elements
3. **LK Scripting**: A scripting language that processes simulation data into formatted output
4. **Report Editor**: UI tools for creating and customizing report templates

The report system allows both the use of predefined templates and creation of custom templates to meet specific reporting needs.

```mermaid
flowchart TD
    User["User"] --> ReportWindow["Report Editor Window"]
    ReportWindow --> TemplateOps["Template Operations"]
    ReportWindow --> ObjectOps["Object Operations"]
    
    TemplateOps --> |"Load"| LoadTemplate["Load Template"]
    TemplateOps --> |"Save"| SaveTemplate["Save Template"]
    TemplateOps --> |"Export"| ExportPdf["Export PDF"]
    
    ObjectOps --> |"Add/Edit"| ReportObjects["Report Objects"]
    
    ReportObjects --> TextObj["Text Objects"]
    ReportObjects --> GraphObj["Graph Objects"]
    ReportObjects --> TableObj["Table Objects"]
    ReportObjects --> ScriptObj["Script Objects"]
    
    LoadTemplate --> SamReportTemplate["SamReportTemplate"]
    SaveTemplate --> SamReportTemplate
    ExportPdf --> SamReportTemplate
    
    SamReportTemplate --> |"Contains"| ReportPages["Report Pages"]
    ReportPages --> |"Contains"| ReportObjects
    
    Case["SAM Case"] --> |"Data Source"| ReportObjects
```

Sources: [src/reports.h:60-104](), [src/reports.cpp:68-104]()

## Report Template System

A report template in SAM defines the structure, content, and formatting of a report. Templates are stored in `.samreport` files and consist of pages, each containing various report objects.

### Template Structure

The core template class is `SamReportTemplate`, which manages:

- Multiple report pages (`wxPageLayout` objects)
- Template metadata (description, author)
- Technology model compatibility
- Header and footer templates
- Report rendering to PDF

```mermaid
classDiagram
    class SamReportTemplate {
        -std::vector~wxPageLayout*~ m_pages
        -wxString m_description
        -wxString m_author
        -wxString m_meta1
        -wxString m_meta2
        -bool m_specificModelsOnly
        -wxArrayString m_techModels
        -wxArrayString m_finModels
        -wxString m_header
        -wxString m_footer
        +AddPage(wxPageLayout*)
        +DeletePage(wxPageLayout*)
        +GetPage(size_t)
        +GetPageCount()
        +Write(wxString)
        +Read(wxString)
        +RenderPdf(wxString, Case*, VarValue*)
    }
    
    SamReportTemplate "1" o-- "many" wxPageLayout
    
    class wxPageLayout {
        +AddObject(wxPageObject*)
        +DeleteObject(wxPageObject*)
    }
    
    wxPageLayout "1" o-- "many" wxPageObject
    
    class wxPageObject {
        +Render(wxPageOutputDevice&)
    }
    
    wxPageObject <|-- SamReportObject
    
    class SamReportObject {
        -wxString m_caseName
        -VarValue* m_metaData
        +SetCaseName(wxString)
        +GetCaseName()
        +GetCase()
    }
    
    SamReportObject <|-- SamReportTextObject
    SamReportObject <|-- SamReportGraphObject
    SamReportObject <|-- SamReportTableObject
    SamReportObject <|-- SamReportScriptObject
```

Sources: [src/reports.h:60-104](), [src/reports.cpp:68-245]()

### Template File Format

The `.samreport` files are binary files with a specific format that includes:

1. A header section with metadata and compatibility information
2. Page data sections
3. Object data for each page

The template system supports serialization through `Write()` and `Read()` methods, handling all the complex object hierarchies and their specific properties.

Sources: [src/reports.cpp:184-245]()

### Template Compatibility

Templates can be restricted to specific technology and financing models:

```
tech = technology();
fin = financing();

if ( tech == 'Flat Plate PV' || tech == 'PVWatts' || tech == 'High-X Concentrating PV') {
  tech_pv = true;
}
```

This code from the PV report template checks if the current technology is a type of PV, and conditionally executes certain report sections.

Sources: [deploy/runtime/reports/pv.samreport:73-76]()

## Report Objects

Report objects are the building blocks of a report. Each object type renders a specific kind of content.

### Types of Report Objects

1. **Text Objects** (`SamReportTextObject`): Display text with variable substitution
2. **Graph Objects** (`SamReportGraphObject`): Display graphs of simulation data
3. **Table Objects** (`SamReportTableObject`): Display tabular data
4. **Script Objects** (`SamReportScriptObject`): Execute LK scripts to generate dynamic content
5. **Image Objects** (`wxPageImageObject`): Display static images
6. **Loss Diagram Objects** (`LossDiagramObject`): Display specialized loss diagrams

### Report Object Registration

Report object types are registered in the system at startup:

```mermaid
sequenceDiagram
    participant App as Application
    participant Register as RegisterReportObjectTypes()
    participant Types as wxPageObjectTypes
    
    App->>Register: Call on startup
    Register->>Types: Register(new SamReportTextObject)
    Register->>Types: Register(new SamReportGraphObject)
    Register->>Types: Register(new SamReportTableObject)
    Register->>Types: Register(new SamReportScriptObject)
    Register->>Types: Register(new wxPageImageObject)
    Register->>Types: Register(new LossDiagramObject)
```

Sources: [src/reports.cpp:319-333]()

### How Objects Access Data

All report objects inherit from `SamReportObject`, which provides methods to:

1. Get the associated case (`GetCase()`)
2. Get case name (`GetCaseName()`)
3. Access metadata (`GetMetaData()`)

When a report is rendered, these methods provide access to the simulation data needed for content generation.

Sources: [src/reports.h:150-164](), [src/reports.cpp:704-708]()

## Script-Based Report Generation

The most powerful feature of SAM's report system is script-based content generation using the LK scripting language.

### SamReportScriptObject

The `SamReportScriptObject` class embeds an LK script within a report template. When the report is rendered, the script executes and generates dynamic content.

```mermaid
flowchart LR
    ScriptObj["SamReportScriptObject"] --> Script["LK Script"]
    Script --> Execution["Execution Engine"]
    Execution --> |"var() function"| CaseData["Case Data"]
    Execution --> |"style() function"| Styling["Styling"]
    Execution --> |"table() function"| Table["Table Output"]
    Execution --> |"graph() function"| Graph["Graph Output"]
    Execution --> |"out() function"| Text["Text Output"]
    
    Table --> RenderOutput["Rendered Output"]
    Graph --> RenderOutput
    Text --> RenderOutput
    Styling --> RenderOutput
```

Sources: [src/reports.cpp:1409-1511](), [deploy/runtime/reports/pv.samreport:1-723]()

### Key Script Functions

Scripts use several specialized functions to control output:

1. `var(name)`: Retrieves a variable value from the current case
2. `style(styleObject)`: Sets styling properties for subsequent output
3. `table(tableArray)`: Renders a table from a 2D array
4. `graph(data, labels, properties)`: Renders a graph
5. `out(text)` and `outln(text)`: Output text, with or without line break
6. `move_to(x, y)` and `line_to(x, y)`: Control positioning of elements

These functions allow scripts to create rich, dynamic report content based on simulation data.

Sources: [deploy/runtime/reports/pv.samreport:1-723](), [deploy/runtime/reports/basic.samreport:1-533]()

### Example Script

Here's a simplified excerpt from a PV report template showing script-based content generation:

```
// Calculate performance metrics
capacity_factor = var('capacity_factor');
annual_energy = var('annual_energy');

// Format and display in a table
tbl_perf[0][0] = 'Annual Results (in Year 1)';
tbl_perf[0][1] = '';
tbl_perf[1][0] = 'Capacity factor';
tbl_perf[1][1] = sprintf('%.1f%',capacity_factor);
tbl_perf[2][0] = 'Annual Energy';
tbl_perf[2][1] = sprintf('%,', annual_energy) + ' kWh';

// Style and render the table
style(styTable);
table(tbl_perf);
```

This script retrieves simulation results, formats them, and outputs a nicely formatted table.

Sources: [deploy/runtime/reports/pv.samreport:322-336]()

## Creating and Editing Reports

SAM provides a report editor interface through the `SamReportWindow` class, which allows users to create, edit, and export report templates.

### Report Editor Interface

The report editor interface includes:

1. Command buttons for file operations (New, Open, Save, Export)
2. A page list showing all pages in the template
3. A layout editor for the current page
4. Tools for adding and editing report objects

Sources: [src/reports.cpp:335-402]()

### Report Generation Process

The process of generating a report involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant ReportWindow as SamReportWindow
    participant Template as SamReportTemplate
    participant PDF as wxPagePdfRenderer
    
    User->>ReportWindow: Select case
    ReportWindow->>Template: SetCaseName(caseName)
    User->>ReportWindow: Click "Export PDF"
    ReportWindow->>Template: RenderPdf(filename, case, metadata)
    Template->>Template: SetCaseName(caseName)
    Template->>Template: SetMetaData(metadata)
    Template->>PDF: AddPage(page, header, footer)
    Template->>PDF: Render(filename)
    PDF-->>User: Open PDF in browser
```

Sources: [src/reports.cpp:578-607]()

## Predefined Report Templates

SAM includes several predefined report templates for different technologies:

1. **PV Report Template**: For photovoltaic systems
2. **Basic Report**: A simple report for all technologies
3. **PV Battery Report**: For PV systems with battery storage
4. **Marine Energy Report**: For wave and tidal energy systems

Each template includes specialized scripts and formatting for the specific technology.

Sources: [deploy/runtime/reports/pv.samreport](), [deploy/runtime/reports/basic.samreport](), [deploy/runtime/reports/pvbattery.samreport](), [deploy/runtime/reports/mewave.samreport]()

## Advanced Topics

### P50/P90 Analysis Reports

SAM includes specialized reporting capabilities for P50/P90 analysis, which is important for understanding the probability distribution of project outcomes:

```mermaid
flowchart TD
    P50Form["P50P90Form"] --> SimulateButton["Run P50/P90 simulations"]
    SimulateButton --> WeatherFiles["Process Weather Files"]
    WeatherFiles --> RunSims["Run Multiple Simulations"]
    RunSims --> ProcessResults["Process Statistical Results"]
    ProcessResults --> DisplayGrid["Display Results Grid"]
    ProcessResults --> GenerateGraphs["Generate CDF/PDF Graphs"]
```

The P50/P90 analysis creates reports showing the statistical distribution of project outcomes based on weather variability.

Sources: [src/p50p90.cpp:61-631](), [src/p50p90.h:46-68]()

### Stochastic Analysis Reports

The stochastic analysis system can also generate specialized reports showing sensitivity analysis and uncertainty quantification:

```mermaid
flowchart TD
    StochasticPanel["StochasticPanel"] --> LHS["Latin Hypercube Sampling"]
    StochasticPanel --> Stepwise["Stepwise Regression"]
    LHS --> GenerateSamples["Generate Input Samples"]
    GenerateSamples --> RunSimulations["Run Simulations"]
    RunSimulations --> CollectResults["Collect Results"]
    CollectResults --> Stepwise
    Stepwise --> RegressionStats["Generate Regression Statistics"]
    RegressionStats --> DisplayResults["Display Statistical Results"]
```

This system helps users understand which input parameters have the most significant impact on project outcomes.

Sources: [src/stochastic.cpp:50-957](), [src/stochastic.h:33-301]()

## Conclusion

SAM's report generation system provides a powerful and flexible way to create professional-quality reports of simulation results. By combining predefined templates with customization options and script-based content generation, the system accommodates a wide range of reporting needs for renewable energy projects.

For further information about other visualization capabilities, see [Results System](#2.3).

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.lgtm.yml](.lgtm.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/CMakeLists.txt](api/CMakeLists.txt)
- [api/api_autogen/CMakeLists.txt](api/api_autogen/CMakeLists.txt)
- [api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json](api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json)
- [api/api_autogen/ui_form_extractor.cpp](api/api_autogen/ui_form_extractor.cpp)
- [api/api_autogen/ui_form_extractor.h](api/api_autogen/ui_form_extractor.h)
- [api/include/SAM_Grid.h](api/include/SAM_Grid.h)
- [api/include/SAM_MsptSfAndRecIsolated.h](api/include/SAM_MsptSfAndRecIsolated.h)
- [api/modules/SAM_MsptSfAndRecIsolated.cpp](api/modules/SAM_MsptSfAndRecIsolated.cpp)
- [api/test/CMakeLists.txt](api/test/CMakeLists.txt)
- [api/test/GenericSystem-External.h](api/test/GenericSystem-External.h)
- [api/test/SystemLoader.h](api/test/SystemLoader.h)
- [api/test/test.cpp](api/test/test.cpp)
- [deploy/dummy.sam](deploy/dummy.sam)
- [src/pvuncertainty.cpp](src/pvuncertainty.cpp)
- [src/pvuncertainty.h](src/pvuncertainty.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/Run defaults diff.ipynb](test/Run defaults diff.ipynb)
- [test/main.cpp](test/main.cpp)
- [test/requirements.txt](test/requirements.txt)
- [test/run_defaults_diff.py](test/run_defaults_diff.py)
- [test/variables_test.cpp](test/variables_test.cpp)

</details>



This document explains how to build the SAM (System Advisor Model) project from source code and deploy it across different platforms. The build system uses CMake to manage the build process across Windows, macOS, and Linux platforms. This page covers the build dependencies, compilation process, and continuous integration system.

For information about the SAM architecture and core components, see [Architecture Overview](#1.1). For information about API generation, see [Code Generation and API](#6.3).

## Table of Contents
- [Build Dependencies](#build-dependencies)
- [Build System Overview](#build-system-overview)
- [Building on Different Platforms](#building-on-different-platforms)
- [Continuous Integration](#continuous-integration)
- [Automated Testing](#automated-testing)
- [Deployment Process](#deployment-process)

## Build Dependencies

Before building SAM, you'll need to ensure you have the following dependencies installed:

### Required Tools
- **CMake** (minimum version 3.24)
- **C++ Compiler** (supporting C++11)
  - Windows: Visual Studio 2017 or newer
  - macOS: Xcode Command Line Tools
  - Linux: GCC or Clang

### External Libraries
- **wxWidgets** (version 3.2.6 recommended)
- **cURL** development libraries
- **OpenGL** development libraries
- **GTK2** development libraries (Linux only)
- **Mesa** development libraries (Linux only)
- **Google Test** (for running unit tests)

### SAM Component Dependencies
SAM requires three sibling repositories:

1. **LK**: The scripting language engine
2. **WEX**: User interface components and extensions to wxWidgets
3. **SSC**: SAM Simulation Core (computational engine)

These components must be built and available before building the main SAM application.

Sources: [CMakeLists.txt:30-31](), [.github/workflows/ci.yml:26-32]()

## Build System Overview

SAM uses CMake as its build system. The CMake configuration is organized into several files that manage different aspects of the build process.

```mermaid
flowchart TD
    subgraph "Main Build Configuration"
        CMakeLists["CMakeLists.txt"] --> API_CMake["api/CMakeLists.txt"]
        CMakeLists --> Test_CMake["test/CMakeLists.txt"]
        API_CMake --> AutoGen_CMake["api/api_autogen/CMakeLists.txt"]
    end

    subgraph "External Dependencies"
        Ext_Deps["External Libraries"]
        LK["LK Repository"]
        WEX["WEX Repository"]
        SSC["SSC Repository"]
    end

    CMakeLists -->|"depends on"| Ext_Deps
    CMakeLists -->|"depends on"| LK
    CMakeLists -->|"depends on"| WEX
    CMakeLists -->|"depends on"| SSC
    
    subgraph "Build Outputs"
        SAM_App["SAM Application"]
        SAM_API["SAM API"]
        Tests["Test Executables"]
    end
    
    CMakeLists -->|"generates"| SAM_App
    API_CMake -->|"generates"| SAM_API
    Test_CMake -->|"generates"| Tests
```

The build system is organized into several key components:

1. **Main CMakeLists.txt**: Defines the main SAM application build
2. **api/CMakeLists.txt**: Builds the SAM API library
3. **api/api_autogen/CMakeLists.txt**: Generates API code based on SAM components
4. **test/CMakeLists.txt**: Builds test executables

Sources: [CMakeLists.txt:6-26](), [api/CMakeLists.txt:5-26](), [api/api_autogen/CMakeLists.txt:5-23](), [test/CMakeLists.txt:5-22]()

### CMake Options

The SAM build system provides several CMake options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `SAMAPI_EXPORT` | Export SSC binaries to the SAM_api directory | ON |
| `SAM_SKIP_AUTOGEN` | Skip automatic regeneration of SAMAPI files | ON |
| `CMAKE_BUILD_TYPE` | Build type (Release, Debug, RelWithDebInfo) | Release |
| `CMAKE_OSX_DEPLOYMENT_TARGET` | Minimum macOS version (macOS only) | 12 |

Sources: [CMakeLists.txt:20-22](), [api/CMakeLists.txt:11]()

## Building on Different Platforms

### Directory Structure Setup

Before building, set up your directory structure as follows:

```
parent_directory/
├── lk/             # LK scripting engine repository
├── wex/            # WEX UI components repository 
├── ssc/            # SAM Simulation Core repository
└── sam/            # SAM main repository (this repository)
```

Set environment variables to point to these repositories:

```
LKDIR=/path/to/lk
WEXDIR=/path/to/wex
SSCDIR=/path/to/ssc
SAMNTDIR=/path/to/sam
```

Sources: [.github/workflows/ci.yml:26-36]()

### Building on Linux

1. **Install dependencies**:
   ```bash
   sudo apt-get update --fix-missing
   sudo apt-get install -y \
     freeglut3-dev \
     libcurl4-openssl-dev \
     libfontconfig-dev \
     libgl1-mesa-dev \
     libgtk2.0-dev \
     mesa-common-dev
   ```

2. **Install wxWidgets**:
   ```bash
   curl -L https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.6/wxWidgets-3.2.6.tar.bz2 -o wxWidgets-3.2.6.tar.bz2
   tar jxf wxWidgets-3.2.6.tar.bz2
   cd wxWidgets-3.2.6
   ./configure --prefix=$HOME/wx-3.2.6 --enable-shared=no --enable-debug=no --with-gtk=2 --with-libjpeg=builtin --with-libpng=builtin --with-regex=builtin --with-libtiff=builtin --with-zlib=builtin --with-expat=builtin --without-libjbig --without-liblzma --without-gtkprint --with-libnotify=no --with-libmspack=no --with-gnomevfs=no --with-opengl=yes --with-sdl=no --with-cxx=11
   make -j4
   make install
   ```

3. **Build LK, WEX, and SSC**:
   ```bash
   cd $LKDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $WEXDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $SSCDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAM_SKIP_TESTS=1 -DSAM_SKIP_TOOLS=1 -DSAMAPI_EXPORT=0
   cmake --build build -j4 --target ssc
   ```

4. **Build SAM**:
   ```bash
   cd $SAMNTDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAMAPI_EXPORT=0
   cmake --build build -j4
   ```

Sources: [.github/workflows/ci.yml:39-52](), [.github/workflows/ci.yml:138-165]()

### Building on Windows

1. **Install wxWidgets**:
   ```cmd
   curl -L https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.6/wxWidgets-3.2.6.tar.bz2 -o wxWidgets-3.2.6.tar.bz2
   tar jxf wxWidgets-3.2.6.tar.bz2
   cd wxWidgets-3.2.6
   msbuild build/msw/wx_vc17.sln /t:Build /p:Configuration=Release /p:Platform=x64
   mkdir %WXMSW3%
   cp -r include %WXMSW3%
   cp -r lib %WXMSW3%
   ```

2. **Build LK, WEX, and SSC**:
   ```cmd
   cd %LKDIR%
   mkdir build
   cd build
   cmake .. -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release;Debug" -DCMAKE_SYSTEM_VERSION=10 -DSAM_SKIP_TOOLS=1
   MSBuild.exe .\lk.sln /t:Build /p:Configuration=Release
   MSBuild.exe .\lk.sln /t:Build /p:Configuration=Debug
   
   cd %WEXDIR%
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release;Debug" -DCMAKE_SYSTEM_VERSION=10 -DSAM_SKIP_TOOLS=1 ..
   MSBuild.exe .\wex.sln /t:Build /p:Configuration=Release
   MSBuild.exe .\wex.sln /t:Build /p:Configuration=Debug
   
   cd %SSCDIR%
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release;Debug" -DCMAKE_SYSTEM_VERSION=10 -DSAM_SKIP_TESTS=1 -DSAM_SKIP_TOOLS=1 -DSAMAPI_EXPORT=0 ..
   MSBuild.exe .\sam_simulation_core.sln /t:Build /p:Configuration=Release
   MSBuild.exe .\sam_simulation_core.sln /t:Build /p:Configuration=Debug
   ```

3. **Build SAM**:
   ```cmd
   cd %SAMNTDIR%
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release" -DCMAKE_SYSTEM_VERSION=10 -DSAMAPI_EXPORT=0 ..
   MSBuild.exe .\samos.sln /t:Build /p:Configuration=Release
   ```

Sources: [.github/workflows/ci.yml:236-243](), [.github/workflows/ci.yml:322-368]()

### Building on macOS

1. **Install wxWidgets**:
   ```bash
   curl -L https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.6/wxWidgets-3.2.6.tar.bz2 -o wxWidgets-3.2.6.tar.bz2
   tar jxf wxWidgets-3.2.6.tar.bz2
   cd wxWidgets-3.2.6
   ./configure --prefix=$HOME/wx-3.2.6 --enable-stl=yes --enable-shared=no --disable-debug_flag --with-cocoa --enable-universal_binary=x86_64,arm64 --enable-unicode --enable-webview --disable-mediactrl --with-cxx=11 --with-macosx-version-min=10.15 --with-libjpeg=builtin --with-libpng=builtin --with-regex=builtin --with-libtiff=builtin --with-zlib=builtin --with-expat=builtin
   make -j3
   make install
   ```

2. **Build LK, WEX, and SSC**:
   ```bash
   cd $LKDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $WEXDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $SSCDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAM_SKIP_TESTS=1 -DSAM_SKIP_TOOLS=1 -DSAMAPI_EXPORT=0
   cmake --build build -j4 --target ssc
   ```

3. **Build SAM**:
   ```bash
   cd $SAMNTDIR
   mkdir build
   cd build
   cmake .. -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAMAPI_EXPORT=0 && make -j4
   ```

Sources: [.github/workflows/ci.yml:455-462](), [.github/workflows/ci.yml:535-562]()

## Continuous Integration

SAM uses GitHub Actions for continuous integration. The CI workflow builds and tests the project on Ubuntu, Windows, and macOS.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        direction LR
        Start["GitHub Push/PR"] --> Checkout["Checkout Code"]
        Checkout --> SetupEnvironment["Setup Build Environment"]
        SetupEnvironment --> BuildDependencies["Build Dependencies\n(LK, WEX, SSC)"]
        BuildDependencies --> BuildSAM["Build SAM"]
        BuildSAM --> RunTests["Run Tests"]
        RunTests --> CheckDefaults["Check SSC Variable\nand SAM Defaults"]
        CheckDefaults --> PublishArtifacts["Publish Test Results"]
    end

    subgraph "Build Platforms"
        Ubuntu["Ubuntu Latest"]
        Windows["Windows Latest"]
        MacOS["macOS (Intel & ARM)"]
    end

    SetupEnvironment -.- Ubuntu
    SetupEnvironment -.- Windows
    SetupEnvironment -.- MacOS
```

The CI workflow performs the following steps:

1. **Checkout Code**: Gets the SAM code and dependent repositories
2. **Setup Environment**: Installs dependencies and sets up build environment
3. **Build Dependencies**: Builds LK, WEX, and SSC libraries
4. **Build SAM**: Builds the main SAM application
5. **Run Tests**: Executes test scripts
6. **Check Defaults**: Compares SSC variables and SAM defaults between versions
7. **Publish Results**: Uploads test results and artifacts

Sources: [.github/workflows/ci.yml:1-196](), [.github/workflows/ci.yml:199-419](), [.github/workflows/ci.yml:420-582]()

### Branch Management

The CI system automatically determines which branches to use for dependent repositories. If a matching branch (same name as the SAM branch) exists in LK, WEX, or SSC, it will be used. Otherwise, it falls back to the default branch (specified as `patch`).

```mermaid
flowchart TD
    subgraph "Branch Selection Logic"
        SAMBranch["SAM Branch"] --> CheckLK["Check for matching\nbranch in LK"]
        SAMBranch --> CheckWEX["Check for matching\nbranch in WEX"]
        SAMBranch --> CheckSSC["Check for matching\nbranch in SSC"]
        
        CheckLK --> BranchExists{"Branch\nExists?"}
        BranchExists -->|"Yes"| UseSameBranch["Use same branch name"]
        BranchExists -->|"No"| UseDefaultBranch["Use default branch"]
    end
```

This allows coordinated development across all repositories when making changes that affect multiple components.

Sources: [.github/workflows/ci.yml:69-80](), [.github/workflows/ci.yml:251-271](), [.github/workflows/ci.yml:467-485]()

## Automated Testing

SAM includes an automated testing system that is run as part of the CI pipeline. The tests verify that the system works correctly across all supported platforms.

### Test System Components

1. **Unit Tests**: Tests for individual components using Google Test
2. **Integration Tests**: Tests for component interactions
3. **Default Comparison Tests**: Compares SSC variables and SAM defaults between versions

### Running the Default Comparison Tests

The default comparison test script (`run_defaults_diff.py`) checks for any changes in default values or configuration files between the current version and the last release. This helps track API changes that might affect users when upgrading.

The script:
1. Downloads the previous release
2. Extracts default configuration files
3. Compares them with the current default files
4. Reports new, removed, or modified variables and configurations

The output is saved as `version_diff.json` and uploaded as an artifact from the CI process.

Sources: [test/run_defaults_diff.py:1-328](), [.github/workflows/ci.yml:187-196]()

## Deployment Process

The deployment process involves packaging the built application and its dependencies for distribution.

### Runtime Dependencies

SAM bundles the following dependencies at runtime:

1. **Libraries**: SSC, wxWidgets, cURL
2. **Runtime Files**: Help documentation, resource files
3. **External Tools**: Sandia's LHS and stepwise binaries

### Platform-Specific Deployment

#### Linux Deployment

For Linux, the deployment process:
1. Creates a `linux_64` directory
2. Copies runtime files and libraries
3. Packages everything into a self-extracting installer

Sources: [CMakeLists.txt:330-370]()

#### macOS Deployment

For macOS, the deployment process:
1. Creates a macOS .app bundle
2. Copies runtime files into the app bundle
3. Sets up appropriate bundle information (Info.plist)
4. Uses `install_name_tool` to adjust library paths

Sources: [CMakeLists.txt:299-328]()

#### Windows Deployment

For Windows, the deployment process:
1. Copies DLLs to the deployment directory
2. Ensures all runtime dependencies are available
3. Copies necessary Visual C++ runtime files

Sources: [CMakeLists.txt:372-412]()

### API Generation and Deployment

The SAM API is generated by the `export_config` tool in the `api/api_autogen` directory. This tool:

1. Parses SAM configuration files
2. Extracts variable definitions
3. Generates C, C#, Python, and MATLAB API files

The generated files are used by external applications to interface with SAM.

When `SAMAPI_EXPORT` is enabled, the build system:
1. Builds the `export_config` tool
2. Runs it to generate API files
3. Copies the generated libraries to the appropriate locations

Sources: [api/api_autogen/CMakeLists.txt:186-206](), [api/CMakeLists.txt:148-167]()

## Conclusion

This document has covered the build and deployment process for SAM across multiple platforms. By following these instructions, you should be able to build SAM from source and deploy it for testing or distribution.

For more information about the SAM architecture, see [Architecture Overview](#1.1). For information about using the SAM API, see [Code Generation and API](#6.3).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lgtm.yml](.lgtm.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/CMakeLists.txt](api/CMakeLists.txt)
- [api/api_autogen/CMakeLists.txt](api/api_autogen/CMakeLists.txt)
- [api/include/SAM_Grid.h](api/include/SAM_Grid.h)
- [api/include/SAM_MsptSfAndRecIsolated.h](api/include/SAM_MsptSfAndRecIsolated.h)
- [api/modules/SAM_MsptSfAndRecIsolated.cpp](api/modules/SAM_MsptSfAndRecIsolated.cpp)
- [api/test/CMakeLists.txt](api/test/CMakeLists.txt)
- [api/test/GenericSystem-External.h](api/test/GenericSystem-External.h)
- [api/test/SystemLoader.h](api/test/SystemLoader.h)
- [api/test/test.cpp](api/test/test.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/main.cpp](test/main.cpp)
- [test/variables_test.cpp](test/variables_test.cpp)

</details>



This document describes the CMake-based build configuration for the System Advisor Model (SAM), covering the structures, dependencies, and processes for building SAM on different platforms. For information about automated building and testing, see [Continuous Integration](#8.2).

## Overview

SAM uses CMake (minimum version 3.24) as its build system to enable cross-platform compilation on Windows, macOS, and Linux. The build system manages compilation of the main SAM executable, the SAM API library for external interfaces, automated code generation, and test frameworks.

```mermaid
graph TD
    subgraph "SAM Build System"
        Root["Root CMakeLists.txt"] --> MainExe["SAMOS Executable"]
        Root --> API["API CMakeLists.txt"]
        API --> SAM_api["SAM_api Library"]
        API --> APIGEN["API Autogen CMakeLists.txt"]
        APIGEN --> CodeGen["export_config Utility"]
        Root --> Test["Test CMakeLists.txt"]
        Test --> TestExe["SAMTest Executable"]
    end
    
    subgraph "External Dependencies"
        SSC["SSC Library"]
        WEX["WEX Library"]
        LK["LK Scripting Engine"]
        WX["wxWidgets"]
        CURL["libcurl"]
    end
    
    MainExe --> SSC
    MainExe --> WEX
    MainExe --> LK
    MainExe --> WX
    MainExe --> CURL
    SAM_api --> SSC
```

Sources: [CMakeLists.txt:1-414](), [api/CMakeLists.txt:1-168](), [api/api_autogen/CMakeLists.txt:1-207](), [test/CMakeLists.txt:1-196]()

## Project Configuration

### Core Settings

The main project configuration in the root CMakeLists.txt defines two key build options:

- `SAMAPI_EXPORT`: Controls whether to export SSC binaries to the SAM_api directory (ON by default)
- `SAM_SKIP_AUTOGEN`: Controls whether to skip automatic regeneration of SAM API files (ON by default)

The project name is defined as `samos`, and includes the main SAM source files for compilation.

```mermaid
flowchart LR
    subgraph "Project Configuration"
        options["Build Options:
        - SAMAPI_EXPORT=ON
        - SAM_SKIP_AUTOGEN=ON"]
        proj["Project(samos LANGUAGES CXX C)"]
        src["Main SAM Source Files"]
    end

    options --> proj
    proj --> src
    proj --> conditions["Conditional Components"]
    conditions --> api_build["API Build"]
    conditions --> test_build["Test Build"]
```

Sources: [CMakeLists.txt:7-84]()

### Platform-Specific Compilation Options

The build system applies different compiler flags and preprocessor definitions based on the target platform:

| Platform | Compiler Flags | Preprocessor Definitions | Notes |
|----------|---------------|-------------------------|-------|
| Windows (MSVC) | `/W4 /MP` | `_CRT_SECURE_NO_WARNINGS`, `_MBCS`, `__WXMSW__`, `__64BIT__` | Multi-processor compilation enabled |
| macOS | `-Wall`, `-Wno-unknown-pragmas`, `-Wno-overloaded-virtual`, `-std=c++11` | `WX_PRECOMP` | OS X deployment target set to 12 |
| Linux | `-Wall`, `-Wno-unknown-pragmas`, `-Wno-overloaded-virtual`, `-std=c++11` | | Additional flags for warnings |

Build modes are also configured differently:
- Debug: Adds `_DEBUG` definition
- Release: Adds `-O3` and `NDEBUG` optimizations (non-MSVC platforms)

Sources: [CMakeLists.txt:92-119](), [api/CMakeLists.txt:46-67](), [api/api_autogen/CMakeLists.txt:36-54](), [test/CMakeLists.txt:42-69]()

## Build Targets and Libraries

### Main Executable

The main SAM executable (`SAMOS` for release, `SAMOSd` for debug) is created with platform-specific settings:

```mermaid
flowchart TD
    subgraph "Main Executable Configuration"
        condition["Build Type?"]
        condition -->|Debug| debug["SAMOSd Target"]
        condition -->|Release| release["SAMOS Target"]
        
        subgraph "Platform Configuration"
            platform["Target Platform?"]
            platform -->|Windows| win["Output to deploy/x64"]
            platform -->|macOS| mac["Create .app bundle"]
            platform -->|Linux| linux["Output to deploy/linux_64"]
        end
    end
    
    debug --> platform
    release --> platform
```

Sources: [CMakeLists.txt:154-181]()

### SAM API Library

The SAM API (`SAM_api` library) provides interfaces for external language bindings. It's built from:

1. Core API source files (ErrorHandler.cpp, SAM_api.cpp, etc.)
2. Module-specific API files from the modules directory

```mermaid
flowchart LR
    subgraph "SAM_api Library"
        core["Core API Sources:
        - ErrorHandler.cpp
        - SAM_api.cpp
        - SAM_AdjustmentFactors.cpp
        - SAM_eqns.cpp"]
        
        modules["Module API Sources:
        - SAM_Grid.h/cpp
        - SAM_MsptSfAndRecIsolated.h/cpp
        - Other technology modules"]
        
        build["add_library(SAM_api SHARED ...)"]
    end
    
    core --> build
    modules --> build
    build --> dependencies["Link with SSC Library"]
```

Sources: [api/CMakeLists.txt:31-37](), [api/CMakeLists.txt:77-84](), [api/include/SAM_Grid.h:1-366](), [api/include/SAM_MsptSfAndRecIsolated.h:1-542](), [api/modules/SAM_MsptSfAndRecIsolated.cpp:1-776]()

### Export Config Tool

The `export_config` utility is a crucial component that:
1. Analyzes SAM source code to extract UI forms, variables, and configurations
2. Generates language-specific API bindings (C, C#, Python, MATLAB)

```mermaid
flowchart LR
    subgraph "export_config Utility"
        source["Source Files:
        - export_config.cpp
        - startup_extractor.cpp
        - ui_form_extractor.cpp
        - equation_extractor.cpp
        - Other utilities"]
        
        target["add_executable(export_config ...)"]
        
        run["Post-build:
        Run export_config to generate:
        - API headers
        - PySAM bindings"]
    end
    
    source --> target
    target --> run
```

Sources: [api/api_autogen/CMakeLists.txt:86-107](), [api/api_autogen/CMakeLists.txt:189-206]()

### Test Framework

The `SAMtest` executable uses Google Test to run unit tests against SAM components:

```mermaid
flowchart LR
    subgraph "SAMtest Framework"
        test_source["Test Sources:
        - variables_test.cpp
        - Other test files"]
        
        sam_source["SAM Sources Under Test:
        - variables.cpp
        - Other components"]
        
        target["add_executable(SAMtest ...)"]
    end
    
    test_source --> target
    sam_source --> target
    target --> gtest["Link with Google Test"]
```

Sources: [test/CMakeLists.txt:34-105](), [test/variables_test.cpp:1-501](), [test/main.cpp:1-50]()

## Dependencies Management

The build system handles dependencies in two main ways:

1. **For standalone builds**: Finds dependencies using environment variables and `find_library`
2. **For integrated builds**: Uses targets from the combined build

### External Library Dependencies

SAM depends on several external libraries:

| Library | Purpose | How Referenced |
|---------|---------|---------------|
| wxWidgets | UI framework | Found via `find_package(wxWidgets ...)` |
| SSC | Simulation engine | Found via `find_library(SSC_LIB ...)` |
| WEX | UI extensions | Found via `find_library(WEX_LIB ...)` |
| LK | Scripting engine | Found via `find_library(LK_LIB ...)` |
| libcurl | Web services | Found via `find_library(CURL_LIB ...)` |

Debug/Release variants of libraries are handled separately (e.g., `SSC_LIB` vs `SSCD_LIB`).

Sources: [CMakeLists.txt:126-144](), [CMakeLists.txt:219-281]()

## Build Process Flow

The build process follows these general steps:

```mermaid
flowchart TD
    subgraph "Environment Setup"
        env["Set Environment Variables:
        - WEXDIR: WEX library path
        - LKDIR: LK scripting engine path
        - SSCDIR: SSC library path
        - WXMSW3: wxWidgets path (Windows)"]
    end
    
    subgraph "CMake Configuration"
        cmake["Run CMake:
        cmake -S . -B build -DSAMAPI_EXPORT=ON/OFF -DSAM_SKIP_AUTOGEN=ON/OFF"]
    end
    
    subgraph "Build Process"
        build["Build SAM:
        cmake --build build --config Release/Debug"]
        
        targets["Main Targets:
        - SAMOS/SAMOSd: Main executable
        - SAM_api: API library
        - export_config: Code generator
        - SAMtest: Test suite"]
    end
    
    subgraph "Post-Build Steps"
        deploy["Deployment:
        - Copy DLLs/shared libraries
        - Bundle resources
        - Generate API bindings"]
    end
    
    env --> cmake
    cmake --> build
    build --> targets
    targets --> deploy
```

Sources: [CMakeLists.txt:284-413](), [api/api_autogen/CMakeLists.txt:177-206]()

## Platform-Specific Deployment

The build system handles platform-specific deployment requirements:

### Windows
- Copies required DLLs (SSC, libcurl, etc.) to the output directory
- Sets Visual Studio-specific options

### macOS
- Creates an application bundle (.app)
- Fixes library paths using `install_name_tool`
- Bundles required frameworks and resources

### Linux
- Creates deployment directories
- Copies runtime components and libraries
- Handles test binaries and configuration

Sources: [CMakeLists.txt:298-392](), [api/CMakeLists.txt:139-166]()

## API Generation and Export

When `SAMAPI_EXPORT` is enabled and `SAM_SKIP_AUTOGEN` is disabled, the build system:

1. Builds the `export_config` utility
2. Runs it to generate API bindings for various languages
3. Copies the generated files to appropriate locations

For PySAM integration, when `PYSAMDIR` is defined, the build system copies the SAM API library to the PySAM directory.

Sources: [api/CMakeLists.txt:148-166](), [api/api_autogen/CMakeLists.txt:181-206]()

## Continuous Integration Support

The SAM repository includes configuration for CI/CD in the `.lgtm.yml` file. This defines the build process for automated testing and analysis, including:

- Setting up required packages
- Installing wxWidgets from source
- Building dependencies (LK, WEX, SSC)
- Building SAM with specific configuration options

For more details, see the [Continuous Integration](#8.2) page.

Sources: [.lgtm.yml:1-43]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json](api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json)
- [api/api_autogen/ui_form_extractor.cpp](api/api_autogen/ui_form_extractor.cpp)
- [api/api_autogen/ui_form_extractor.h](api/api_autogen/ui_form_extractor.h)
- [deploy/dummy.sam](deploy/dummy.sam)
- [src/pvuncertainty.cpp](src/pvuncertainty.cpp)
- [src/pvuncertainty.h](src/pvuncertainty.h)
- [test/Run defaults diff.ipynb](test/Run defaults diff.ipynb)
- [test/requirements.txt](test/requirements.txt)
- [test/run_defaults_diff.py](test/run_defaults_diff.py)

</details>



This document describes the continuous integration (CI) pipeline used in the SAM repository to automatically build and test code changes across multiple platforms. The CI system leverages GitHub Actions to ensure changes work correctly on Linux, Windows, and macOS operating systems.

## Overview

SAM uses a CI system that automatically triggers when code is pushed to the repository or when a pull request is created. This ensures that all code changes are built and tested across multiple platforms before being merged into the main codebase.

```mermaid
flowchart TB
    subgraph "CI Workflow"
        direction TB
        Push["Push to Repository"] --> Trigger
        PR["Create Pull Request"] --> Trigger
        Trigger["Trigger CI Workflow"] --> Jobs["Run Jobs in Parallel"]
        Jobs --> Ubuntu["build-ubuntu"]
        Jobs --> Windows["build-windows"] 
        Jobs --> Mac["build-mac"]
        Ubuntu --> Results["Collect and Upload Results"]
        Windows --> Results
        Mac --> Results
    end
```

Sources: [.github/workflows/ci.yml:3-6]()

## CI Workflow Structure

The CI workflow consists of three parallel jobs that build and test the codebase on Ubuntu, Windows, and macOS. Each job follows a similar structure but with platform-specific commands and configurations.

```mermaid
flowchart TB
    subgraph "Job Structure"
        Setup["Setup Environment"] --> Cache["Check/Update Cache"]
        Cache --> Dependencies["Handle Dependencies"]
        Dependencies --> Build["Build SAM"]
        Build --> Test["Run Tests"]
        Test --> Artifacts["Upload Artifacts"]
    end
```

Sources: [.github/workflows/ci.yml:14-197](), [.github/workflows/ci.yml:199-419](), [.github/workflows/ci.yml:420-582]()

## Environment Setup and Dependency Management

Each job begins by setting up the required environment and managing dependencies. This includes:

1. Setting up CMake (version 3.24.x)
2. Configuring relative paths for dependencies
3. Installing required system packages (platform-specific)
4. Caching and building wxWidgets (UI framework)
5. Managing sibling repositories (LK, WEX, SSC)

```mermaid
flowchart TB
    subgraph "Dependency Management"
        CheckCache["Check Cache for Dependencies"] -->|"Cache Hit"| UseCached["Use Cached Dependencies"]
        CheckCache -->|"Cache Miss"| Clone["Clone Repository"]
        Clone --> Build["Build Dependency"]
        Build --> UpdateCache["Cache Build Results"]
        
        subgraph "Core Dependencies"
            wxWidgets["wxWidgets v3.2.6"]
            LK["LK (Scripting Engine)"]
            WEX["WEX (UI Components)"]
            SSC["SSC (Simulation Core)"]
        end
        
        UseCached --> CoreDependencies["Use Dependencies"]
        UpdateCache --> CoreDependencies
        CoreDependencies --> BuildSAM["Build SAM"]
    end
```

Sources: [.github/workflows/ci.yml:21-68](), [.github/workflows/ci.yml:98-156](), [.github/workflows/ci.yml:206-248](), [.github/workflows/ci.yml:427-466]()

### Branch Alignment Strategy

The CI system is designed to align branches across related repositories. When a branch is pushed or a PR is created, the system:

1. Identifies the current branch name
2. Checks if branches with the same name exist in related repositories (LK, WEX, SSC)
3. Uses matching branches if they exist, or falls back to the default branch (patch)

This allows coordinated changes across multiple repositories to be tested together.

```mermaid
flowchart TB
    GetBranch["Get Current Branch Name"] --> CheckBranches["Check Branch in Other Repos"]
    CheckBranches -->|"Branch Exists"| UseSameBranch["Use Same Branch"]
    CheckBranches -->|"Branch Doesn't Exist"| UseDefault["Use Default Branch (patch)"]
    UseSameBranch --> Checkout["Checkout Repositories"]
    UseDefault --> Checkout
```

Sources: [.github/workflows/ci.yml:70-96](), [.github/workflows/ci.yml:250-280](), [.github/workflows/ci.yml:467-493]()

## Build Process

The build process follows these steps for each platform, with platform-specific commands:

1. Build LK library (scripting engine)
2. Build WEX library (UI components)
3. Build SSC library (simulation core)
4. Build SAM

Each build step depends on the previous one being completed successfully.

```mermaid
flowchart TB
    subgraph "Build Process"
        BuildLK["Build LK Library"] --> BuildWEX["Build WEX Library"]
        BuildWEX --> BuildSSC["Build SSC Library"]
        BuildSSC --> BuildSAM["Build SAM"]
    end
```

Sources: [.github/workflows/ci.yml:138-165](), [.github/workflows/ci.yml:322-368](), [.github/workflows/ci.yml:535-562]()

## Testing and Validation

After building SAM, the CI system performs automated testing and validation:

1. Generates test files by running SAM with a test script
2. Compares test results against reference files
3. Evaluates differences to determine if tests pass
4. Runs additional validation to check for default value changes

```mermaid
flowchart TB
    subgraph "Testing Process"
        GenerateTests["Generate Test Files"] --> UploadResults["Upload Test Results"]
        UploadResults --> CompareLinux["Compare with Linux Reference"]
        UploadResults --> CompareWindows["Compare with Windows Reference"]
        CompareLinux --> DefaultsDiff["Check for Default Value Changes"]
        CompareWindows --> DefaultsDiff
        DefaultsDiff --> UploadDiff["Upload Differences Report"]
    end
```

Sources: [.github/workflows/ci.yml:167-182](), [.github/workflows/ci.yml:564-582](), [test/run_defaults_diff.py:14-39]()

### Default Values Comparison

A key part of the testing process is comparing the default values used in the current build with those from the previous release. This helps identify:

1. New default configurations
2. Removed default configurations
3. Modified variables (new, removed, or type-changed)
4. Changed default values

This information is exported to a JSON file for review.

Sources: [test/run_defaults_diff.py:119-189](), [test/run_defaults_diff.py:190-243]()

## Artifact Collection

The CI system uploads several artifacts for each build:

1. Test results for each platform
2. SSC Variable & SAM Defaults Difference report

These artifacts help developers identify and understand issues when they occur.

```mermaid
flowchart LR
    subgraph "Artifacts Generated"
        TestResults["Test Results (.csv files)"] 
        DefaultsDiff["Default Value Changes (version_diff.json)"]
    end
```

Sources: [.github/workflows/ci.yml:174-196](), [.github/workflows/ci.yml:572-575]()

## Pull Request Integration

The CI system integrates with GitHub's pull request workflow. The repository includes a pull request template that guides contributors to provide necessary information about their changes, including:

1. Description of changes
2. Corresponding branches in related repositories
3. Impact on unit tests
4. Checklist for potential effects (help text, variables, defaults)

This helps reviewers understand the changes and potential impacts.

Sources: [.github/pull_request_template.md:1-37]()

## Conclusion

The SAM Continuous Integration system ensures code quality by automatically building and testing changes across multiple platforms. It efficiently manages dependencies, aligns branches across repositories, and provides detailed reports on test results and changes to default values.

By catching build and test issues early, the CI system helps maintain the reliability and quality of the SAM codebase across all supported platforms.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/help/html/settings.js](deploy/runtime/help/html/settings.js)
- [deploy/runtime/help/html/zoom_index.js](deploy/runtime/help/html/zoom_index.js)
- [deploy/runtime/help/html/zoom_pageinfo.js](deploy/runtime/help/html/zoom_pageinfo.js)

</details>



## Purpose and Scope

The Documentation System in SAM provides comprehensive help documentation to users through an integrated, searchable help system. This page explains how the documentation system is structured, how it is indexed for search, and how it functions within the SAM application. This documentation focuses on the technical implementation of the help system rather than the creation or maintenance of help content.

For information about building and deploying SAM, see [Build System](#8.1) and [Continuous Integration](#8.2).

## Documentation Architecture

The SAM documentation system uses a combination of HTML files organized in a hierarchical structure, along with JavaScript-based search indexing. The system is built using Zoom Search Engine, a documentation indexing tool that provides search capabilities for the help content.

### System Components

```mermaid
flowchart TD
    subgraph "Documentation System"
        HTMLFiles["HTML Help Files"]
        ZoomIndexer["Zoom Indexer Application"]
        SearchIndex["Search Index Files"]
        HTMLFiles --> ZoomIndexer
        ZoomIndexer --> SearchIndex
        SAMApp["SAM Application"]
        SearchIndex --> SAMApp
        User["User"] --> SAMApp
        SAMApp --> "Help Viewer"
    end
```

Sources: [deploy/runtime/help/html/zoom_index.js:1-71](), [deploy/runtime/help/html/settings.js:2-5]()

### Documentation Files Organization

```mermaid
flowchart TD
    subgraph "Help System File Structure"
        RuntimeDir["runtime/help/"]
        HTMLDir["html/"]
        ImagesDir["images/"]
        RuntimeDir --> HTMLDir
        RuntimeDir --> ImagesDir
        HTMLDir --> ContentFiles["Content Files (.html)"]
        HTMLDir --> IndexFiles["Index Files (.js)"]
        ImagesDir --> ZoomImages["zoomimage.jpg"]
        
        subgraph "Index Files"
            ZoomIndex["zoom_index.js"]
            ZoomPageInfo["zoom_pageinfo.js"]
            Settings["settings.js"]
        end
        
        IndexFiles --> ZoomIndex
        IndexFiles --> ZoomPageInfo
        IndexFiles --> Settings
    end
```

Sources: [deploy/runtime/help/html/zoom_index.js:1-15](), [deploy/runtime/help/html/zoom_pageinfo.js:1-10](), [deploy/runtime/help/html/settings.js:1-10]()

## Search Index System

The documentation system includes a search capability powered by the Zoom Search Engine. This system preprocesses all help documentation into JavaScript files that enable quick search within the application.

### Search Index Components

The search indexing system consists of three primary JavaScript files:

1. **zoom_index.js**: Contains the dictionary of indexed words and their locations in the documentation
2. **zoom_pageinfo.js**: Contains metadata about each page, including timestamps and file paths
3. **settings.js**: Contains configuration settings for the search functionality

```mermaid
flowchart LR
    subgraph "Search System"
        User["User"] --> SearchInput["Search Input"]
        SearchInput --> SearchProcessor["Search Processor"]
        
        subgraph "Search Index Files"
            Dictionary["Dictionary (zoom_index.js)"]
            PageInfo["Page Information (zoom_pageinfo.js)"]
            Config["Search Configuration (settings.js)"]
        end
        
        SearchProcessor --> Dictionary
        SearchProcessor --> PageInfo
        SearchProcessor --> Config
        
        SearchProcessor --> ResultsList["Results List"]
        ResultsList --> HelpPage["Load Selected Help Page"]
    end
```

Sources: [deploy/runtime/help/html/zoom_index.js:1-71](), [deploy/runtime/help/html/zoom_pageinfo.js:1-15](), [deploy/runtime/help/html/settings.js:1-86]()

## Dictionary Structure

The search dictionary in `zoom_index.js` is organized as a large JavaScript array of strings that contain indexed words along with their page IDs and positions. Each entry is structured to enable efficient search functionality.

```mermaid
flowchart TD
    subgraph "Dictionary Structure"
        Word["Word"] --> PageReferences["Page References"]
        PageReferences --> "Page ID" & "Occurrence Count" & "Position Data"
    end
```

An excerpt of the dictionary structure:

```
dictwords = ["scene 0 94 236 1 51 110 2 23 104 3 23 112 4 58 124...",
    "view 0 50 236 1 18 12 3 51 248 4 39 188 5 15 96...",
    "gives 0 15 96 3 15 96 9 15 96 74 10 8 154 10 8..."]
```

The structure follows a pattern where each word is followed by triplets of numbers: page ID, occurrence count, and position data.

Sources: [deploy/runtime/help/html/zoom_index.js:1-13]()

## Page Information Structure

The `zoom_pageinfo.js` file contains metadata about each help page, organized as arrays of page information. The data includes:

1. Timestamps
2. Page metadata flags
3. File paths to the HTML content
4. Page titles
5. Page descriptions
6. Image paths

```
pageinfo = [[1625159706,0,0,0,null],
    [1625159706,0,0,0,null],
    ...
pagedata = [ ["./3dshad-3d-scene.html","3D scene view","The 3D scene view gives you...",
    ["./3dshad-active-surface.html","Add active surface objects","An active surface object is...",
    ...
```

Sources: [deploy/runtime/help/html/zoom_pageinfo.js:1-348]()

## Search Configuration

The `settings.js` file contains configuration parameters for the search functionality. Some key settings include:

| Setting | Value | Description |
|---------|-------|-------------|
| UseUTF8 | 1 | Use UTF-8 encoding for text |
| Charset | "UTF-8" | Character encoding |
| UseStemming | 0 | Word stemming disabled |
| MinWordLen | 3 | Minimum word length to index |
| Highlighting | 1 | Highlight search terms in results |
| MaxMatches | 1000 | Maximum search results |
| DefaultToAnd | 1 | Default to AND search operation |
| SearchAsSubstring | 1 | Search for substrings |

Sources: [deploy/runtime/help/html/settings.js:11-86]()

## Documentation Generation Process

The help documentation files are prepared in HTML format and then processed by the Zoom Indexer application to generate the search index files. This is a pre-deployment step, as indicated by the warning in `settings.js`:

```
// WARNING: DO NOT EDIT THIS FILE.
// This file is automatically generated by the Zoom Indexer application
// and will be updated each time you re-index your site. You should make all
// setting changes directly from the Indexer, via the Configuration window.
```

```mermaid
sequenceDiagram
    participant "Documentation Author" as Author
    participant "HTML Files" as HTML
    participant "Zoom Indexer" as Indexer
    participant "Index Files" as Index
    participant "SAM Application" as SAM
    
    Author->>HTML: Create/Edit HTML Content
    HTML->>Indexer: Process Content
    Indexer->>Index: Generate Search Index Files
    Note over Index: zoom_index.js<br/>zoom_pageinfo.js<br/>settings.js
    Index->>SAM: Include in SAM build
    SAM->>User: Provide help documentation
```

Sources: [deploy/runtime/help/html/settings.js:2-5]()

## Documentation Access in SAM

Users access the documentation system through the SAM application's help menu or by pressing the F1 key. The documentation viewer displays the HTML content and provides search functionality using the indexed files.

When a user searches for help on a specific topic:

1. The search term is processed against the dictionary in `zoom_index.js`
2. Matching pages are identified using page IDs referenced in the dictionary
3. Page metadata is retrieved from `zoom_pageinfo.js`
4. Results are displayed according to settings in `settings.js`
5. Selecting a result displays the corresponding HTML help file

Sources: [deploy/runtime/help/html/zoom_index.js:1-5](), [deploy/runtime/help/html/zoom_pageinfo.js:1-5](), [deploy/runtime/help/html/settings.js:1-10]()

## Documentation Content Organization

The help content is organized into topics that match SAM's functional areas. Based on the file paths in `zoom_pageinfo.js`, the content covers:

1. Performance models (PV, CSP, Wind, etc.)
2. Financial models
3. Input parameters
4. Results interpretation
5. Tools and utilities (3D shading, etc.)

Each help page is typically structured with:
- Title
- Description
- Content sections
- Related images

Sources: [deploy/runtime/help/html/zoom_pageinfo.js:349-628]()

## Technical Implementation Notes

The search mechanism is implemented as a client-side JavaScript solution that doesn't require server interaction after deployment. This allows the help system to function even when SAM is run offline.

The search index is optimized for speed with configuration parameters like:
- `MaxKeyWordLineLen`: Controls line length of keyword entries
- `OutputBasewordBufferSize`: Controls buffer size for base words
- `DictIDLen`: Controls the ID length for dictionary entries

The help system also supports highlighting search terms in results (`Highlighting` and `GotoHighlight` settings), improving the user experience by making it easier to locate relevant information within help pages.

Sources: [deploy/runtime/help/html/settings.js:18-26]()