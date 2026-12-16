<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · page 1 OpenROAD Overview · fetched 2026-11-19 -->

# OpenROAD Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/ord/Design.h](include/ord/Design.h)
- [include/ord/OpenRoad.hh](include/ord/OpenRoad.hh)
- [include/ord/Timing.h](include/ord/Timing.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Design.cc](src/Design.cc)
- [src/Main.cc](src/Main.cc)
- [src/OpenRoad-py.i](src/OpenRoad-py.i)
- [src/OpenRoad.cc](src/OpenRoad.cc)
- [src/OpenRoad.i](src/OpenRoad.i)
- [src/OpenRoad.tcl](src/OpenRoad.tcl)
- [src/README.md](src/README.md)
- [src/Timing.cc](src/Timing.cc)
- [src/dbSta/CMakeLists.txt](src/dbSta/CMakeLists.txt)
- [src/dbSta/src/dbReadVerilog.tcl](src/dbSta/src/dbReadVerilog.tcl)
- [test/regression_tests.tcl](test/regression_tests.tcl)
- [test/timing_api.ok](test/timing_api.ok)
- [test/timing_api.py](test/timing_api.py)
- [test/timing_api_2.ok](test/timing_api_2.ok)
- [test/timing_api_2.py](test/timing_api_2.py)
- [test/timing_api_3.ok](test/timing_api_3.ok)
- [test/timing_api_3.py](test/timing_api_3.py)
- [test/timing_api_4.ok](test/timing_api_4.ok)
- [test/timing_api_4.py](test/timing_api_4.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the OpenROAD application as an RTL-to-GDSII physical design platform. It covers the application's purpose, design philosophy, overall architecture, supported user interfaces, flow controllers, and PDK ecosystem. For detailed information about specific subsystems:
- Application architecture and initialization: see [Architecture and Application Core](#1.1)
- Build system configuration: see [Building and Installation](#1.2)
- Testing infrastructure: see [Testing Framework](#1.3)
- Database internals: see [OpenDB Database](#2)

Sources: [README.md:8-127](), [src/OpenRoad.cc:1-749]()

## What is OpenROAD?

OpenROAD is an open-source, foundational application for semiconductor digital design that implements a complete RTL-to-GDSII flow. The platform delivers an **Autonomous, No-Human-In-Loop (NHIL)** flow with 24-hour turnaround from RTL to GDSII, enabling rapid design exploration and physical design implementation.

**Mission**: OpenROAD eliminates the barriers of cost, schedule risk, and uncertainty in hardware design to promote open access to rapid, low-cost IC design software and expertise. The platform enables flexible flow control through APIs with bindings in Tcl and Python.

**Key Characteristics**:
- Fully autonomous execution capability (no human intervention required)
- Complete physical design flow from synthesis to final layout
- Open-source with permissive BSD-3 license
- Supports both batch scripting and interactive debugging
- Production-ready: used in 600+ tapeouts (SkyWater 130nm, GlobalFoundries 180nm)
- Research and education friendly

Sources: [README.md:8-113](), [src/OpenRoad.cc:113-152]()

## RTL-to-GDSII Design Flow

OpenROAD implements a complete physical design flow with the following major stages:

```mermaid
flowchart TB
    subgraph "Input"
        RTL["Verilog RTL"]
        LEF["LEF Files<br/>(Technology + Libraries)"]
        LIB["Liberty Files<br/>(.lib)"]
        SDC["SDC Constraints"]
    end
    
    subgraph "Design Flow"
        SYN["Synthesis<br/>(Yosys)"]
        FP["Floorplanning<br/>InitFloorplan"]
        IOPL["IO Placement<br/>IOPlacer"]
        GPL["Global Placement<br/>Replace"]
        DPL["Detailed Placement<br/>Opendp"]
        CTS["Clock Tree Synthesis<br/>TritonCTS"]
        OPT["Optimization<br/>Resizer"]
        GRT["Global Routing<br/>GlobalRouter"]
        DRT["Detailed Routing<br/>TritonRoute"]
        FIN["Finishing<br/>Metal Fill, RCX"]
    end
    
    subgraph "Output"
        GDSII["GDSII Layout"]
        RPT["Timing Reports"]
    end
    
    RTL --> SYN
    LEF --> FP
    LIB --> SYN
    SDC --> OPT
    
    SYN --> FP
    FP --> IOPL
    IOPL --> GPL
    GPL --> DPL
    DPL --> OPT
    OPT --> CTS
    CTS --> OPT
    OPT --> GRT
    GRT --> DRT
    DRT --> FIN
    FIN --> GDSII
    FIN --> RPT
```

**Flow Stages**:

| Stage | Tool | Purpose |
|-------|------|---------|
| Synthesis | Yosys | Convert RTL to gate-level netlist |
| Floorplanning | `ifp` | Define die area, core area, and rows |
| IO Placement | `ppl::IOPlacer` | Place chip I/O pins |
| Macro Placement | `mpl::MacroPlacer` | Place hard macros (RAMs, etc.) |
| Global Placement | `gpl::Replace` | Initial standard cell placement |
| Detailed Placement | `dpl::Opendp` | Legalize placement to grid |
| Clock Tree Synthesis | `cts::TritonCTS` | Build clock distribution network |
| Optimization | `rsz::Resizer` | Fix timing/DRC violations |
| Global Routing | `grt::GlobalRouter` | Create routing topology |
| Detailed Routing | `drt::TritonRoute` | Generate final wires |
| Finishing | `fin::Finale`, `rcx::Ext` | Metal fill, parasitic extraction |

Sources: [README.md:129-195](), [src/CMakeLists.txt:250-290]()

## Application Architecture

### Singleton Design Pattern

OpenROAD uses a singleton architecture centered on the `OpenRoad` class. All tools and services are instantiated once and accessed through this central object.

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main()<br/>src/Main.cc"]
        TCLAPP["tclAppInit()<br/>Initialize Tcl"]
        PYINIT["initPython()<br/>Initialize Python"]
    end
    
    subgraph "Singleton Core"
        OR["OpenRoad::openRoad()<br/>Static singleton accessor<br/>src/OpenRoad.cc:160-163"]
        ORINST["OpenRoad instance<br/>Private constructor<br/>src/OpenRoad.cc:113-116"]
    end
    
    subgraph "Initialization"
        INIT["OpenRoad::init()<br/>src/OpenRoad.cc:186-310"]
        MAKECOMP["Component creation<br/>Logger, Database, STA, Tools"]
        INITTCL["Tcl command registration<br/>Ord_Init, tool init functions"]
    end
    
    subgraph "Component Access"
        GETDB["getDb() → dbDatabase*"]
        GETSTA["getSta() → dbSta*"]
        GETRSZ["getResizer() → Resizer*"]
        GETGRT["getGlobalRouter() → GlobalRouter*"]
        GETDRT["getTritonRoute() → TritonRoute*"]
    end
    
    MAIN --> TCLAPP
    MAIN --> PYINIT
    TCLAPP --> OR
    PYINIT --> OR
    OR --> ORINST
    ORINST --> INIT
    INIT --> MAKECOMP
    INIT --> INITTCL
    ORINST --> GETDB
    ORINST --> GETSTA
    ORINST --> GETRSZ
    ORINST --> GETGRT
    ORINST --> GETDRT
```

**Key Implementation Details**:
- `OpenRoad::app_` static member stores the singleton instance [include/ord/OpenRoad.hh:291]()
- `OpenRoad::openRoad()` provides global access [src/OpenRoad.cc:160-163]()
- Private constructor prevents multiple instances [src/OpenRoad.cc:113-116]()
- `init()` method creates all tools and registers Tcl commands [src/OpenRoad.cc:186-310]()

Sources: [src/OpenRoad.cc:111-174](), [include/ord/OpenRoad.hh:136-294]()

### Three-Tier Architecture

```mermaid
graph TB
    subgraph "Tier 1: User Interface Layer"
        TCL["Tcl Commands<br/>read_lef, read_def, etc.<br/>src/OpenRoad.tcl"]
        PY["Python API<br/>Tech, Design, Timing classes<br/>src/Design.cc"]
        GUI["GUI Application<br/>gui::Gui<br/>Visualization & Debug"]
    end
    
    subgraph "Tier 2: Application Orchestration"
        ORAPP["OpenRoad Singleton<br/>Tool coordination<br/>src/OpenRoad.cc"]
        ORDB["OpenDB Management<br/>db_ member<br/>dbDatabase::create()"]
        INTP["Tcl Interpreter<br/>tcl_interp_ member"]
    end
    
    subgraph "Tier 3: Tools and Services"
        TOOLS["Physical Design Tools<br/>Replace, Opendp, GlobalRouter<br/>TritonRoute, TritonCTS, etc."]
        STA["Static Timing Analysis<br/>sta::dbSta<br/>db_sta/dbSta.hh"]
        ODB["OpenDB Database<br/>odb::dbDatabase<br/>Central state repository"]
    end
    
    TCL --> ORAPP
    PY --> ORAPP
    GUI --> ORAPP
    
    ORAPP --> ORDB
    ORAPP --> INTP
    ORAPP --> TOOLS
    ORAPP --> STA
    
    TOOLS --> ODB
    STA --> ODB
    ORDB --> ODB
```

**Architecture Principles**:
1. **User interfaces converge**: Tcl, Python, and GUI all communicate through the same `OpenRoad` singleton
2. **Database-centric**: All tools share a single `odb::dbDatabase` instance created at startup [src/OpenRoad.cc:115]()
3. **Lazy initialization**: Tools created once during `init()`, reused throughout session
4. **No tool-to-tool direct coupling**: Tools interact through the database and timing analysis engine

Sources: [src/OpenRoad.cc:186-310](), [src/Main.cc:394-610]()

## User Interfaces

OpenROAD provides three user interfaces that share the same underlying implementation:

### Tcl Scripting Interface

The primary interface for batch automation and production flows. Tcl commands are defined in SWIG interfaces and Tcl scripts.

**Example Commands**:
```tcl
read_lef "tech.lef"
read_def "design.def"
global_placement
detailed_placement
global_route
detailed_route
write_def "output.def"
```

**Implementation**:
- SWIG-generated bindings: [src/OpenRoad.i:276-649]()
- Tcl command wrappers: [src/OpenRoad.tcl:1-644]()
- Command registration: [src/OpenRoad.cc:261-302]()
- Invocation: `openroad script.tcl` or `openroad -exit script.tcl`

Sources: [src/OpenRoad.tcl:1-644](), [src/OpenRoad.i:1-650]()

### Python API

Object-oriented interface for custom flows and programmatic access. Provides `Tech`, `Design`, and `Timing` classes.

**Example Usage**:
```python
from openroad import Tech, Design, Timing

tech = Tech()
tech.readLef("tech.lef")
tech.readLiberty("cells.lib")

design = Design(tech)
design.readDef("design.def")

timing = Timing(design)
for corner in timing.getCorners():
    print(corner.name())
```

**Implementation**:
- Python wrapper classes: [src/Design.cc:1-358](), [src/Timing.cc:1-387]()
- SWIG bindings: [src/OpenRoad-py.i:1-108]()
- Class definitions: [include/ord/Design.h:1-210](), [include/ord/Timing.h:1-110]()
- Module initialization: [src/Main.cc:104-174]()

Sources: [src/Design.cc:33-357](), [include/ord/Design.h:126-209]()

### GUI Interface

Interactive visualization and debugging tool with Tcl scripting capability.

**Features**:
- Design visualization (floorplan, placement, routing)
- Congestion heatmaps
- Timing path highlighting
- Interactive object inspection
- Tcl command execution

**Implementation**:
- Launch: `openroad -gui [script.tcl]`
- GUI startup: [src/Main.cc:403-410]()
- Integration: All GUI operations use the same `OpenRoad` singleton

Sources: [README.md:196-222](), [src/Main.cc:403-410]()

## Flow Controllers

OpenROAD serves as a foundational application for multiple flow controllers, each targeting different use cases:

```mermaid
graph TB
    subgraph "Flow Controllers"
        ORFS["OpenROAD-flow-scripts<br/>Native production flow<br/>Autonomous RTL-GDSII"]
        OL["OpenLane<br/>Efabless tape-out flow<br/>MPW shuttles"]
        SC["Silicon Compiler<br/>Zero ASIC framework"]
        HMR["Hammer<br/>UC Berkeley framework"]
        FASOC["OpenFASoC<br/>Mixed-signal flows"]
    end
    
    subgraph "OpenROAD Application"
        CORE["OpenRoad Core<br/>Database + Tools + STA"]
        TCLAPI["Tcl Commands"]
        PYAPI["Python API"]
    end
    
    ORFS --> TCLAPI
    OL --> TCLAPI
    SC --> PYAPI
    HMR --> TCLAPI
    FASOC --> TCLAPI
    
    TCLAPI --> CORE
    PYAPI --> CORE
```

**Flow Controller Characteristics**:

| Flow | Organization | Primary Use Case | Interface |
|------|--------------|------------------|-----------|
| OpenROAD-flow-scripts | OpenROAD Project | Native prototyping and tapeout | Tcl scripts |
| OpenLane | Efabless | Google-SkyWater MPW shuttles | Tcl scripts |
| Silicon Compiler | Zero ASIC | Commercial framework | Python API |
| Hammer | UC Berkeley | Research and education | Tcl interface |
| OpenFASoC | IDEA-FASoC | Mixed-signal design | Tcl scripts |

**Design Philosophy**:
- OpenROAD provides tools and database, not a rigid flow
- Flow controllers define:
  - Specific tool invocation sequences
  - Parameter settings and optimization strategies
  - Design rule checking and signoff procedures
  - Technology-specific customizations

Sources: [README.md:88-99](), [README.md:114-127]()

## PDK Support

OpenROAD is PDK-independent at the application level. PDK support is validated through flow controllers (primarily OpenROAD-flow-scripts and OpenLane).

### Open-Source PDKs

| PDK | Technology Node | Status | Primary Use |
|-----|----------------|--------|-------------|
| SkyWater 130 (SKY130) | 130nm | Production | Open MPW shuttles |
| GlobalFoundries 180 (GF180) | 180nm | Production | Open MPW shuttles |
| Nangate45 | 45nm | Academic | Research, benchmarking |
| ASAP7 | Predictive 7nm FinFET | Academic | Advanced node research |

### Proprietary PDKs

Supported in OpenROAD-flow-scripts for QoR validation against commercial tools:

- **GF55**: 55nm GlobalFoundries
- **GF12**: 12nm GlobalFoundries  
- **Intel22**: 22nm Intel
- **Intel16**: 16nm Intel
- **TSMC65**: 65nm TSMC

**Note**: Platform-specific files for proprietary PDKs cannot be distributed due to NDAs. Users with independent access can create necessary files.

Sources: [README.md:223-255]()

## Tapeout Record

OpenROAD has been used for physical implementation in **600+ production tapeouts**:

- **Technologies**: SkyWater 130nm, GlobalFoundries 180nm
- **Programs**: Google-sponsored Efabless MPW shuttle, ChipIgnite
- **Design Types**: 
  - Open processor cores (RISC-V, OpenPower Microwatt)
  - SoCs (OpenTitan on GF12LP)
  - Application-specific designs (crypto miners, satellite transceivers)
  
**Continuous Integration**: Successfully taped-out MPW designs are added to regression testing to ensure continued quality.

Sources: [README.md:256-277]()

## Database and Tool Integration Model

```mermaid
graph TB
    subgraph "Central State"
        DB["odb::dbDatabase<br/>Single instance<br/>db_ member<br/>src/OpenRoad.cc:115"]
        TECH["dbTech<br/>Technology rules"]
        LIBS["dbLib[]<br/>Cell libraries"]
        CHIP["dbChip<br/>Design hierarchy"]
        BLOCK["dbBlock<br/>Netlist, placement, routing"]
    end
    
    subgraph "Shared Services"
        STA["sta::dbSta<br/>Timing analysis<br/>sta_ member"]
        STT["stt::SteinerTreeBuilder<br/>Tree construction<br/>stt_builder_ member"]
        EST["est::EstimateParasitics<br/>RC estimation<br/>estimate_parasitics_ member"]
    end
    
    subgraph "Physical Design Tools"
        GPL["gpl::Replace<br/>Global placement<br/>replace_ member"]
        DPL["dpl::Opendp<br/>Legalization<br/>opendp_ member"]
        GRT["grt::GlobalRouter<br/>Routing topology<br/>global_router_ member"]
        DRT["drt::TritonRoute<br/>Detailed routing<br/>detailed_router_ member"]
        RSZ["rsz::Resizer<br/>Optimization<br/>resizer_ member"]
        CTS["cts::TritonCTS<br/>Clock trees<br/>tritonCts_ member"]
    end
    
    DB --> TECH
    DB --> LIBS
    DB --> CHIP
    CHIP --> BLOCK
    
    GPL --> DB
    DPL --> DB
    GRT --> DB
    DRT --> DB
    RSZ --> DB
    CTS --> DB
    
    GPL --> STA
    RSZ --> STA
    CTS --> STA
    
    GRT --> STT
    CTS --> STT
    RSZ --> EST
```

**Integration Principles**:

1. **Single Database Instance**: Created once in `OpenRoad` constructor [src/OpenRoad.cc:115]()
2. **Read/Write Access**: All tools directly modify the shared database
3. **Timing-Driven**: Major tools query `dbSta` for timing information
4. **Service Sharing**: Common utilities (Steiner tree, parasitics) accessed by multiple tools
5. **No File I/O Between Stages**: Data transfer happens in-memory through database

**Tool Member Variables** (excerpt from `OpenRoad` class):
```cpp
odb::dbDatabase* db_;                    // Central database
sta::dbSta* sta_;                        // Timing analysis
gpl::Replace* replace_;                  // Global placement
dpl::Opendp* opendp_;                    // Detailed placement
grt::GlobalRouter* global_router_;       // Global routing
drt::TritonRoute* detailed_router_;      // Detailed routing
rsz::Resizer* resizer_;                  // Optimization
cts::TritonCTS* tritonCts_;             // Clock tree synthesis
```

Sources: [src/OpenRoad.cc:193-310](), [include/ord/OpenRoad.hh:255-291]()

## Command-Line Invocation

```
openroad [-help] [-version] [-no_init] [-exit] [-gui]
         [-threads count|max] [-log file_name] [-db file_name] 
         [-python] cmd_file
```

**Key Options**:

| Option | Description |
|--------|-------------|
| `-exit` | Exit after executing `cmd_file` (batch mode) |
| `-gui` | Start in GUI mode |
| `-python` | Use Python interpreter instead of Tcl |
| `-threads count\|max` | Set number of parallel threads |
| `-no_init` | Skip reading `~/.openroad` initialization file |
| `-log file_name` | Write log to file |
| `-db file_name` | Load `.odb` database at startup |

**Initialization Sequence**:
1. Parse command-line arguments [src/Main.cc:228-257]()
2. Create `Tech` and `Design` objects [src/Main.cc:592-595]()
3. Set up Tcl/Python interpreter
4. Call `initOpenRoad()` to create tools [src/OpenRoad.cc:177-184]()
5. Load initialization file (if not `-no_init`)
6. Execute `cmd_file` (if provided)
7. Enter interactive mode (unless `-exit` specified)

Sources: [README.md:328-363](), [src/Main.cc:209-316]()

## Version and Build Information

**Version Access**:
- Tcl: `openroad_version`, `openroad_git_describe`
- Python: `openroad.openroad_version()`, `openroad.openroad_git_describe()`
- C++: `OpenRoad::getVersion()`, `OpenRoad::getGitDescribe()`

**Compile-time Features**:
- GPU support: `OpenRoad::getGPUCompileOption()`
- Python support: `OpenRoad::getPythonCompileOption()`  
- GUI support: `OpenRoad::getGUICompileOption()`

**Version String Format**: Git describe (e.g., `v2.0-123-gabcdef`) or release tag (e.g., `23Q4`)

Sources: [include/ord/OpenRoad.hh:244-249](), [src/OpenRoad.cc:724-747]()

---

