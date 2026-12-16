<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 1 Overview · fetched 2026-11-22 -->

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

