<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 4 Simulation Systems · fetched 2026-11-22 -->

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

