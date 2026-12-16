<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 8 FMU Models and OpenModelica · fetched 2026-12-07 -->

# FMU Models and OpenModelica

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the OpenModelica modeling framework and Functional Mock-up Unit (FMU) generation process used in the OpenModelica Microgrid Gym. It explains how physical microgrid models are created in OpenModelica, compiled into FMUs, and integrated with the Python simulation framework.

For information about how FMUs are loaded and interfaced with in Python, see [FMU Integration](#2.3). For details on specific grid model structures and components, see [Grid Models](#8.1). For the technical details of FMU compilation, see [FMU Generation](#8.2).

## OpenModelica Integration Architecture

The system uses OpenModelica as the physical modeling backend, with models compiled into FMUs that interface with Python through the PyFMI library. The FMI (Functional Mock-up Interface) standard enables co-simulation between the physical models and control algorithms.

### FMU Generation Workflow

```mermaid
graph TB
    subgraph "OpenModelica_Environment"
        GridMo["grid.mo<br/>Physical Model Library"]
        CreateScript["create_fmu.mos<br/>Compilation Script"]
        OMCompiler["OpenModelica Compiler<br/>omc"]
        
        GridMo --> CreateScript
        CreateScript --> OMCompiler
    end
    
    subgraph "FMU_Generation_Process"
        LoadModel["loadFile('grid.mo')"]
        SetOptions["setCommandLineOptions()"]
        TranslateFMU["translateModelFMU()"]
        
        LoadModel --> SetOptions
        SetOptions --> TranslateFMU
    end
    
    subgraph "Output_Artifacts"
        NetworkFMU["grid.network.fmu<br/>Compiled Model"]
        SourceCode["Generated C++ Code"]
        
        TranslateFMU --> NetworkFMU
        TranslateFMU --> SourceCode
    end
    
    subgraph "Python_Integration"
        PyFMI["PyFMI>=2.5<br/>FMI Interface"]
        PyFMIWrapper["PyFMI_Wrapper<br/>System Interface"]
        
        NetworkFMU --> PyFMI
        PyFMI --> PyFMIWrapper
    end
    
    OMCompiler --> LoadModel
    
    CreateScript -.->|"Commands"| LoadModel
    CreateScript -.->|"Configuration"| SetOptions
    CreateScript -.->|"Target Model"| TranslateFMU
```

Sources: [omg_grid/create_fmu.mos:1-7](), [requirements.txt:15]()

## FMU Compilation Process

The FMU generation is controlled by the `create_fmu.mos` script, which executes a series of OpenModelica commands to compile the physical models into a standardized FMU format.

### Compilation Command Sequence

```mermaid
sequenceDiagram
    participant Script as "create_fmu.mos"
    participant OM as "OpenModelica Compiler"
    participant GridModel as "grid.mo"
    participant FMU as "grid.network.fmu"
    
    Script->>OM: loadFile("grid.mo")
    OM->>GridModel: Load model library
    GridModel->>OM: Model definitions loaded
    
    Script->>OM: setCommandLineOptions("-d=newInst")
    Script->>OM: setCommandLineOptions("-d=initialization")
    Script->>OM: setCommandLineOptions("--simCodeTarget=Cpp")
    Script->>OM: setCommandLineOptions("-d=-disableDirectionalDerivatives")
    
    Script->>OM: translateModelFMU(grid.network, version="2.0", fmuType="me")
    OM->>FMU: Generate FMU 2.0 Model Exchange
    FMU->>Script: FMU compilation complete
    
    Script->>OM: getErrorString()
    OM->>Script: Return compilation status
```

Sources: [omg_grid/create_fmu.mos:1-7]()

## Compilation Configuration

The `create_fmu.mos` script configures the OpenModelica compiler with specific options for FMU generation:

| Configuration Option | Purpose |
|---------------------|---------|
| `loadFile("grid.mo")` | Load the physical model library |
| `-d=newInst` | Enable new instantiation algorithm |
| `-d=initialization` | Enable initialization debugging |
| `--simCodeTarget=Cpp` | Generate C++ simulation code |
| `-d=-disableDirectionalDerivatives` | Disable directional derivatives |
| `version="2.0"` | Generate FMI 2.0 compatible FMU |
| `fmuType="me"` | Model Exchange type FMU |

The target model `grid.network` is compiled into an FMU that can be loaded by PyFMI in the Python simulation framework.

Sources: [omg_grid/create_fmu.mos:1-7]()

## FMI Standard Integration

The system leverages the FMI (Functional Mock-up Interface) standard to enable seamless integration between OpenModelica models and Python control systems. The generated FMUs conform to FMI 2.0 Model Exchange specification.

### FMI Dependency Chain

```mermaid
graph LR
    subgraph "Standards_Layer"
        FMI20["FMI 2.0<br/>Standard"]
        ModelExchange["Model Exchange<br/>Interface"]
        
        FMI20 --> ModelExchange
    end
    
    subgraph "OpenModelica_Layer"
        GridNetwork["grid.network<br/>Modelica Model"]
        FMUFile["grid.network.fmu<br/>Compiled FMU"]
        
        GridNetwork --> FMUFile
    end
    
    subgraph "Python_Layer"
        PyFMILib["PyFMI>=2.5<br/>Python Library"]
        PyFMIWrapper["PyFMI_Wrapper<br/>System Interface"]
        ModelicaEnv["ModelicaEnv<br/>Gym Environment"]
        
        PyFMILib --> PyFMIWrapper
        PyFMIWrapper --> ModelicaEnv
    end
    
    ModelExchange --> FMUFile
    FMUFile --> PyFMILib
    
    FMI20 -.->|"Defines"| ModelExchange
    FMUFile -.->|"Implements"| ModelExchange
    PyFMILib -.->|"Supports"| ModelExchange
```

Sources: [omg_grid/create_fmu.mos:6](), [requirements.txt:15]()

## Error Handling and Diagnostics

The compilation script includes error checking after each critical operation using `getErrorString()` calls. This provides diagnostic information during the FMU generation process and helps identify compilation issues.

The error handling pattern follows OpenModelica's scripting conventions where each command can be followed by `getErrorString()` to capture any warnings or errors that occurred during execution.

Sources: [omg_grid/create_fmu.mos:1-7]()

---

