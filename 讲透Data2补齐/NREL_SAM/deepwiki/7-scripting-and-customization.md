<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 7 Scripting and Customization · fetched 2026-11-22 -->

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

