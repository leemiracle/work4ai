# Page: OpenROAD Overview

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

# Page: Architecture and Application Core

# Architecture and Application Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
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
- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbReadVerilog.tcl](src/dbSta/src/dbReadVerilog.tcl)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)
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



This document explains the architecture of OpenROAD, focusing on the `OpenRoad` singleton orchestrator, tool initialization, and how the main application coordinates all physical design components. OpenROAD serves as an integrated chip physical design tool that provides a complete RTL-to-GDSII flow.

For information about individual design flow stages, see [Design Flow Stages](#4). For details about the OpenDB database schema, see [Database Schema and Core API](#2.1).

## System Overview and Architecture

OpenROAD implements a three-tier architecture consisting of user interfaces, an application core singleton, and a central database. The `ord::OpenRoad` singleton (defined in [include/ord/OpenRoad.hh:17-237]()) orchestrates all design flow tools and serves as the single point of coordination for the entire system. All tools share access to `odb::dbDatabase` and `sta::dbSta` through the `ord::OpenRoad` instance.

The architecture follows a clear separation of concerns:
- **User Interface Layer**: TCL commands, Python API (`ord::Tech`, `ord::Design`, `ord::Timing`), and GUI
- **Application Core**: `ord::OpenRoad` singleton that owns and coordinates all tools
- **Database Layer**: `odb::dbDatabase` for physical data, `sta::dbSta` for timing analysis

## Three-Tier Architecture

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        TCL["TCL Commands<br/>src/OpenRoad.tcl"]
        PYTHON["Python API<br/>ord.Tech, ord.Design<br/>src/Design.cc, src/Tech.cc"]
        GUI["gui::MainWindow<br/>src/gui/"]
    end
    
    subgraph "Application_Core"
        OR["ord::OpenRoad (singleton)<br/>src/OpenRoad.cc<br/>Orchestrates all tools"]
        TECH["ord::Tech<br/>Technology wrapper"]
        DESIGN["ord::Design<br/>Design wrapper"]
    end
    
    subgraph "Central_Database"
        ODB["odb::dbDatabase<br/>src/odb/src/db/dbDatabase.cpp<br/>Physical design data"]
        DBSTA["sta::dbSta<br/>src/dbSta/src/dbSta.cc<br/>Timing analysis engine"]
        DBNETWORK["sta::dbNetwork<br/>src/dbSta/src/dbNetwork.cc<br/>Adapts OpenDB to STA"]
    end
    
    subgraph "EDA_Tools"
        GPL["gpl::Replace*<br/>replace_"]
        DPL["dpl::Opendp*<br/>opendp_"]
        GRT["grt::GlobalRouter*<br/>global_router_"]
        DRT["drt::TritonRoute*<br/>detailed_router_"]
        RSZ["rsz::Resizer*<br/>resizer_"]
        CTS["cts::TritonCTS*<br/>tritonCts_"]
    end
    
    TCL --> OR
    PYTHON --> TECH
    PYTHON --> DESIGN
    GUI --> OR
    
    TECH --> OR
    DESIGN --> OR
    
    OR --> ODB
    OR --> DBSTA
    OR --> GPL
    OR --> DPL
    OR --> GRT
    OR --> DRT
    OR --> RSZ
    OR --> CTS
    
    DBNETWORK --> ODB
    DBSTA --> DBNETWORK
    
    GPL --> ODB
    DPL --> ODB
    GRT --> ODB
    DRT --> ODB
    RSZ --> DBSTA
    CTS --> DBSTA
```

Sources: [src/OpenRoad.cc:113-152](), [include/ord/OpenRoad.hh:17-237](), [src/Design.cc:1-240](), [src/Tech.cc:1-140]()

## OpenRoad Singleton and Initialization

The `ord::OpenRoad` class ([include/ord/OpenRoad.hh:17-237]()) implements the singleton pattern through the static `openRoad()` method ([src/OpenRoad.cc:160-163]()). The singleton owns all tool instances as member pointers (e.g., `resizer_`, `global_router_`, `replace_`) and provides access methods for each tool.

### Singleton Pattern

The singleton is accessed via:
- `ord::OpenRoad::openRoad()` - Returns the global instance
- `ord::OpenRoad::setOpenRoad(app)` - Sets the singleton (called once at startup)

Tool instances are retrieved through getters:
- `getSta()` - Returns `sta_` (dbSta instance)
- `getResizer()` - Returns `resizer_` (Resizer instance)
- `getGlobalRouter()` - Returns `global_router_` (GlobalRouter instance)

Sources: [src/OpenRoad.cc:160-173](), [include/ord/OpenRoad.hh:54-115]()

## Application Initialization Flow

```mermaid
sequenceDiagram
    participant main as "main()<br/>src/Main.cc:209"
    participant tclAppInit as "ord::tclAppInit()<br/>src/Main.cc:394"
    participant initOpenRoad as "ord::initOpenRoad()<br/>src/Main.cc:177"
    participant OpenRoad as "ord::OpenRoad::init()<br/>src/OpenRoad.cc:186"
    participant db as "odb::dbDatabase::create()"
    
    main->>tclAppInit: Tcl_Main() callback
    tclAppInit->>initOpenRoad: Initialize application
    initOpenRoad->>OpenRoad: init(tcl_interp, log, metrics, batch)
    
    Note over OpenRoad: Create database
    OpenRoad->>db: dbDatabase::create()
    
    Note over OpenRoad: Create tool components
    OpenRoad->>OpenRoad: logger_ = new Logger()
    OpenRoad->>OpenRoad: sta_ = new dbSta()
    OpenRoad->>OpenRoad: resizer_ = new Resizer()
    OpenRoad->>OpenRoad: global_router_ = new GlobalRouter()
    OpenRoad->>OpenRoad: replace_ = new Replace()
    
    Note over OpenRoad: Initialize SWIG TCL commands
    OpenRoad->>OpenRoad: Ord_Init(tcl_interp)
    OpenRoad->>OpenRoad: initResizer(tcl_interp)
    OpenRoad->>OpenRoad: initReplace(tcl_interp)
    OpenRoad->>OpenRoad: initTcl(tcl_interp) for each tool
```

Sources: [src/Main.cc:209-316](), [src/OpenRoad.cc:186-310](), [include/ord/OpenRoad.hh:17-35]()

### Component Creation Order

The `OpenRoad::init()` method ([src/OpenRoad.cc:186-310]()) creates components in a specific order to satisfy dependencies:

| Order | Component | Member Variable | Dependencies |
|-------|-----------|-----------------|--------------|
| 1 | `utl::Logger` | `logger_` | None |
| 2 | `utl::CallBackHandler` | `callback_handler_` | `logger_` |
| 3 | `sta::dbSta` | `sta_` | `tcl_interp`, `db_`, `logger_` |
| 4 | `dbVerilogNetwork` | `verilog_network_` | `sta_` |
| 5 | `ppl::IOPlacer` | `ioPlacer_` | `db_`, `logger_` |
| 6 | `stt::SteinerTreeBuilder` | `stt_builder_` | `db_`, `logger_` |
| 7 | `grt::GlobalRouter` | `global_router_` | `logger_`, `callback_handler_`, `stt_builder_`, `db_`, `sta_` |
| 8 | `rsz::Resizer` | `resizer_` | `logger_`, `db_`, `sta_`, `stt_builder_`, `global_router_`, `opendp_` |

Sources: [src/OpenRoad.cc:193-258]()

### TCL Command Registration

After component creation, SWIG-generated initialization functions register TCL commands:

```mermaid
graph LR
    subgraph "SWIG_Generated"
        Ord_Init["Ord_Init(tcl_interp)<br/>Registers ord:: namespace"]
        initResizer["rsz::initResizer(tcl_interp)<br/>Registers rsz:: namespace"]
        initReplace["gpl::initReplace(tcl_interp)<br/>Registers gpl:: namespace"]
        initTcl["grt::initTcl(tcl_interp)<br/>Registers grt:: namespace"]
    end
    
    subgraph "TCL_Scripts"
        ord_tcl["ord::ord_tcl_inits<br/>OpenRoad.tcl compiled-in"]
        evalTclInit["utl::evalTclInit()<br/>Evaluates TCL scripts"]
    end
    
    subgraph "Result"
        tclCommands["TCL Commands Available:<br/>read_lef, read_def<br/>global_placement<br/>detailed_route, etc."]
    end
    
    Ord_Init --> ord_tcl
    ord_tcl --> evalTclInit
    initResizer --> tclCommands
    initReplace --> tclCommands
    initTcl --> tclCommands
    evalTclInit --> tclCommands
```

Sources: [src/OpenRoad.cc:261-297](), [src/OpenRoad.tcl:1-20](), [src/CMakeLists.txt:209-215]()

## Database Integration Architecture

The `odb::dbDatabase` ([src/odb/src/db/dbDatabase.cpp:1-800]()) serves as the root container for all physical design data. The `sta::dbNetwork` class ([src/dbSta/src/dbNetwork.cc:1-2000]()) acts as an adapter that implements the STA `Network` interface on top of OpenDB, allowing `sta::dbSta` to perform timing analysis on the physical database.

### Database Hierarchy

```mermaid
graph TB
    DB["odb::dbDatabase<br/>src/odb/src/db/dbDatabase.cpp<br/>Root container"]
    TECH["odb::dbTech<br/>Technology definition"]
    LIB["odb::dbLib<br/>Cell library"]
    CHIP["odb::dbChip<br/>Design top-level"]
    BLOCK["odb::dbBlock<br/>src/odb/src/db/dbBlock.cpp<br/>Physical implementation"]
    
    NETS["odb::dbNet<br/>src/odb/src/db/dbNet.cpp<br/>Connectivity"]
    INSTS["odb::dbInst<br/>src/odb/src/db/dbInst.cpp<br/>Cell instances"]
    BTERMS["odb::dbBTerm<br/>src/odb/src/db/dbBTerm.cpp<br/>Block terminals"]
    ITERMS["odb::dbITerm<br/>src/odb/src/db/dbITerm.cpp<br/>Instance terminals"]
    
    DB --> TECH
    DB --> LIB
    DB --> CHIP
    CHIP --> BLOCK
    BLOCK --> NETS
    BLOCK --> INSTS
    BLOCK --> BTERMS
    INSTS --> ITERMS
```

Sources: [src/odb/src/db/dbDatabase.cpp:1-800](), [src/odb/src/db/dbBlock.cpp:1-300]()

### Database-to-STA Adapter Pattern

The `sta::dbNetwork` class bridges OpenDB and OpenSTA:

```mermaid
graph LR
    subgraph "OpenSTA_Interface"
        Network["sta::Network<br/>Abstract interface"]
        Pin["sta::Pin*"]
        Net["sta::Net*"]
        Instance["sta::Instance*"]
    end
    
    subgraph "Adapter"
        dbNetwork["sta::dbNetwork<br/>src/dbSta/src/dbNetwork.cc<br/>Implements Network API"]
        dbToSta["dbToSta() methods<br/>Convert db* to sta*"]
        staToDb["staToDb() methods<br/>Convert sta* to db*"]
    end
    
    subgraph "OpenDB_Objects"
        dbITerm["odb::dbITerm*"]
        dbBTerm["odb::dbBTerm*"]
        dbNet["odb::dbNet*"]
        dbInst["odb::dbInst*"]
        dbBlock["odb::dbBlock*"]
    end
    
    Network --> dbNetwork
    dbNetwork --> dbToSta
    dbNetwork --> staToDb
    
    dbToSta --> Pin
    dbToSta --> Net
    dbToSta --> Instance
    
    staToDb --> dbITerm
    staToDb --> dbBTerm
    staToDb --> dbNet
    staToDb --> dbInst
    
    dbBlock --> dbNet
    dbBlock --> dbInst
    dbBlock --> dbITerm
    dbBlock --> dbBTerm
```

Sources: [src/dbSta/src/dbNetwork.cc:132-178](), [src/dbSta/include/db_sta/dbNetwork.hh:44-293]()

### Key Adapter Methods

The `sta::dbNetwork` class provides conversion methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `dbToSta(odb::dbITerm*)` | Convert instance pin to STA Pin | [src/dbSta/src/dbNetwork.cc:1500-1520]() |
| `dbToSta(odb::dbBTerm*)` | Convert block terminal to STA Pin | [src/dbSta/src/dbNetwork.cc:1480-1500]() |
| `dbToSta(odb::dbNet*)` | Convert net to STA Net | [src/dbSta/src/dbNetwork.cc:1580-1600]() |
| `dbToSta(odb::dbInst*)` | Convert instance to STA Instance | [src/dbSta/src/dbNetwork.cc:1540-1560]() |
| `staToDb(const Pin*)` | Extract odb::dbITerm or dbBTerm | [src/dbSta/src/dbNetwork.cc:1380-1420]() |

Sources: [src/dbSta/src/dbNetwork.cc:1380-1600](), [src/dbSta/include/db_sta/dbNetwork.hh:96-159]()

## Tool Integration Pattern

Each tool in OpenROAD follows a consistent integration pattern with three key components:

1. **Constructor/Factory**: Creates the tool instance (stored as member in `ord::OpenRoad`)
2. **SWIG Interface**: Defines TCL/Python command bindings
3. **Initialization Function**: Registers commands with TCL interpreter

### Tool Integration Example: Resizer

```mermaid
graph TB
    subgraph "Tool_Instance_Creation"
        constructor["new rsz::Resizer()<br/>src/OpenRoad.cc:217"]
        member["resizer_<br/>Member pointer in OpenRoad"]
    end
    
    subgraph "SWIG_Interface"
        swig_file["src/rsz/src/Resizer.i<br/>SWIG interface definition"]
        tcl_init["rsz::initResizer(tcl_interp)<br/>src/rsz/src/Resizer.i"]
    end
    
    subgraph "TCL_Commands"
        repair_design["repair_design<br/>Fixes DRC violations"]
        repair_timing["repair_timing<br/>Fixes timing violations"]
        buffer_ports["buffer_ports<br/>Adds port buffers"]
    end
    
    subgraph "Shared_Dependencies"
        db["odb::dbDatabase*<br/>Physical data"]
        sta["sta::dbSta*<br/>Timing analysis"]
        logger["utl::Logger*<br/>Logging"]
        stt["stt::SteinerTreeBuilder*<br/>Wire length estimation"]
    end
    
    constructor --> member
    member --> swig_file
    swig_file --> tcl_init
    tcl_init --> repair_design
    tcl_init --> repair_timing
    tcl_init --> buffer_ports
    
    repair_design --> db
    repair_design --> sta
    repair_design --> logger
    repair_timing --> stt
```

Sources: [src/OpenRoad.cc:217-223](), [src/rsz/src/Resizer.i:1-50](), [src/CMakeLists.txt:263]()

### Tool Member Variables in OpenRoad

The `ord::OpenRoad` class stores tool instances as member pointers:

| Member Variable | Type | Created At | Init Function |
|----------------|------|------------|---------------|
| `resizer_` | `rsz::Resizer*` | [src/OpenRoad.cc:217]() | `rsz::initResizer()` |
| `global_router_` | `grt::GlobalRouter*` | [src/OpenRoad.cc:204]() | `grt::initTcl()` |
| `replace_` | `gpl::Replace*` | [src/OpenRoad.cc:245]() | `gpl::initReplace()` |
| `opendp_` | `dpl::Opendp*` | [src/OpenRoad.cc:203]() | `dpl::initOpendp()` |
| `detailed_router_` | `drt::TritonRoute*` | [src/OpenRoad.cc:241]() | `drt::initTcl()` |
| `tritonCts_` | `cts::TritonCTS*` | [src/OpenRoad.cc:228]() | `cts::initTritonCts()` |
| `ioPlacer_` | `ppl::IOPlacer*` | [src/OpenRoad.cc:200]() | `ppl::initIoplacer()` |

Sources: [src/OpenRoad.cc:193-258](), [include/ord/OpenRoad.hh:142-206]()

### Tool Execution Flow

When a TCL command is invoked, it follows this execution pattern:

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant TCL as "TCL Interpreter"
    participant SWIG as "SWIG Wrapper"
    participant Tool as "Tool Instance<br/>(e.g., Resizer)"
    participant DB as "odb::dbDatabase"
    participant STA as "sta::dbSta"
    
    User->>TCL: repair_design
    TCL->>SWIG: rsz::repair_design_cmd()
    SWIG->>Tool: Resizer::repairDesign()
    
    Note over Tool: Access shared services
    Tool->>DB: Get design data
    Tool->>STA: Check timing
    Tool->>DB: Modify instances/nets
    
    Note over Tool: Return to caller
    Tool-->>SWIG: Return status
    SWIG-->>TCL: Return result
    TCL-->>User: Command complete
```

Sources: [src/rsz/src/Resizer.tcl:1-50](), [src/rsz/src/Resizer.i:1-100]()

## Multi-Interface Architecture

OpenROAD exposes functionality through three interfaces: TCL commands, Python API, and GUI. All interfaces access the same `ord::OpenRoad` singleton and shared database.

### TCL Command Interface

TCL commands are defined in SWIG `.i` files and companion `.tcl` scripts:

```mermaid
graph LR
    subgraph "SWIG_Definition"
        swig_i["OpenRoad.i<br/>src/OpenRoad.i<br/>C++ function wrappers"]
        ord_tcl["OpenRoad.tcl<br/>src/OpenRoad.tcl<br/>TCL command logic"]
    end
    
    subgraph "Generated_Code"
        ord_wrap["ord_wrap.cpp<br/>Generated C++ wrappers"]
        ord_init["Ord_Init(tcl_interp)<br/>Command registration"]
    end
    
    subgraph "Available_Commands"
        read_lef["read_lef filename<br/>Load technology"]
        read_def["read_def filename<br/>Load design"]
        write_def["write_def filename<br/>Save design"]
        read_db["read_db filename<br/>Load .odb"]
    end
    
    swig_i --> ord_wrap
    ord_tcl --> ord_init
    ord_wrap --> ord_init
    ord_init --> read_lef
    ord_init --> read_def
    ord_init --> write_def
    ord_init --> read_db
```

Sources: [src/OpenRoad.i:1-605](), [src/OpenRoad.tcl:1-503](), [src/CMakeLists.txt:209-222]()

### Python Object-Oriented Interface

The Python API provides `ord.Tech`, `ord.Design`, and `ord.Timing` classes that wrap the underlying C++ implementation:

```mermaid
graph TB
    subgraph "Python_Classes"
        Tech["ord.Tech<br/>src/Tech.cc<br/>Technology/library management"]
        Design["ord.Design<br/>src/Design.cc<br/>Design database access"]
        Timing["ord.Timing<br/>src/Timing.cc<br/>Timing analysis"]
    end
    
    subgraph "C++_Implementation"
        TechCpp["ord::Tech class<br/>Wraps dbDatabase tech"]
        DesignCpp["ord::Design class<br/>Wraps OpenRoad singleton"]
        TimingCpp["ord::Timing class<br/>Wraps dbSta"]
    end
    
    subgraph "Core_Objects"
        OpenRoad["ord::OpenRoad*<br/>Singleton instance"]
        dbDatabase["odb::dbDatabase*<br/>Database"]
        dbSta["sta::dbSta*<br/>Timing engine"]
    end
    
    Tech --> TechCpp
    Design --> DesignCpp
    Timing --> TimingCpp
    
    TechCpp --> dbDatabase
    DesignCpp --> OpenRoad
    TimingCpp --> dbSta
    
    OpenRoad --> dbDatabase
    OpenRoad --> dbSta
```

Sources: [src/Tech.cc:1-140](), [src/Design.cc:1-240](), [src/Timing.cc:1-150]()

### Python API Usage Pattern

The Python API is typically used as follows:

```python
import openroad
from openroad import Design, Tech

# Create wrappers around the C++ singleton
tech = Tech()
design = Design(tech)

# Read files through Design object
tech.readLef("technology.lef")
tech.readLiberty("cells.lib")
design.readDef("design.def")

# Access underlying database
block = design.getBlock()  # Returns odb::dbBlock*
chip = design.getChip()    # Returns odb::dbChip*
```

The `Design` class constructor ([src/Design.cc:30-50]()) retrieves or creates the `ord::OpenRoad` singleton and wraps it with a Python-friendly interface.

Sources: [src/Design.cc:30-100](), [src/Tech.cc:20-60](), [src/OpenRoad-py.i:1-87]()

### File I/O Command Implementations

| TCL Command | Python Method | Implementation |
|-------------|---------------|----------------|
| `read_lef` | `Tech.readLef()` | [src/OpenRoad.cc:314-337]() |
| `read_def` | `Design.readDef()` | [src/OpenRoad.cc:339-364]() |
| `write_def` | `Design.writeDef()` | [src/OpenRoad.cc:389-414]() |
| `read_db` | `Design.readDb()` | [src/OpenRoad.cc:537-558]() |
| `write_db` | `Design.writeDb()` | [src/OpenRoad.cc:573-583]() |
| `read_verilog` | `Design.readVerilog()` | [src/OpenRoad.cc:585-594]() |
| `link_design` | `Design.link()` | [src/OpenRoad.cc:596-624]() |

Sources: [src/OpenRoad.cc:314-624](), [src/OpenRoad.tcl:7-150]()

## Thread and Resource Management in OpenROAD

OpenROAD implements thread management and resource control through the main application class, `ord::OpenRoad`, with configurable thread pools for compute-intensive operations. This allows for efficient utilization of system resources during design flows.

## Thread and Resource Management Diagram

```mermaid
graph LR
    subgraph "Resource Management"
        THREADS["ord::OpenRoad::setThreadCount()<br/>Thread Pool Configuration"]
        LOGGER["utl::Logger<br/>Unified Logging System"]
        PROGRESS["utl::Progress<br/>Progress Reporting"]
    end
    
    subgraph "Tool Thread Usage"
        STA_THREADS["sta::Sta::setThreadCount()<br/>Timing Analysis Threads"]
        TOOL_THREADS["Tool-specific Threading<br/>Platform-dependent"]
    end
    
    subgraph "System Integration"
        HW_THREADS["std::thread::hardware_concurrency()<br/>Hardware Detection"]
        BATCH_MODE["Batch Mode Control<br/>GUI vs Command Line"]
    end
    
    THREADS --> STA_THREADS
    THREADS --> TOOL_THREADS
    HW_THREADS --> THREADS
    BATCH_MODE --> LOGGER
    BATCH_MODE --> PROGRESS
```

Sources: [src/OpenRoad.cc:548-594](), [src/Main.cc:160-162](), [Thread management in OpenRoad.cc:570-571]()

Sources: [src/OpenRoad.cc:548-594](), [src/Main.cc:160-162](), [Thread management in OpenRoad.cc:570-571]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [BUILD.bazel](BUILD.bazel)
- [CMakeGraphVizOptions.cmake](CMakeGraphVizOptions.cmake)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [README.md](README.md)
- [bazel/BUILD](bazel/BUILD)
- [bazel/InitRunFiles.cpp](bazel/InitRunFiles.cpp)
- [bazel/build_helper.bzl](bazel/build_helper.bzl)
- [bazel/python_wrap_cc.bzl](bazel/python_wrap_cc.bzl)
- [bazel/tcl_wrap_cc.bzl](bazel/tcl_wrap_cc.bzl)
- [bazel/tclreadline.BUILD](bazel/tclreadline.BUILD)
- [default.nix](default.nix)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [src/ant/BUILD](src/ant/BUILD)
- [src/cts/BUILD](src/cts/BUILD)
- [src/dbSta/BUILD](src/dbSta/BUILD)
- [src/dbSta/CMakeLists.txt](src/dbSta/CMakeLists.txt)
- [src/dpl/BUILD](src/dpl/BUILD)
- [src/drt/BUILD](src/drt/BUILD)
- [src/dst/BUILD](src/dst/BUILD)
- [src/est/BUILD](src/est/BUILD)
- [src/exa/BUILD](src/exa/BUILD)
- [src/gpl/BUILD](src/gpl/BUILD)
- [src/grt/BUILD](src/grt/BUILD)
- [src/gui/BUILD](src/gui/BUILD)
- [src/ifp/BUILD](src/ifp/BUILD)
- [src/ifp/test/init_floorplan_flip_sites.defok](src/ifp/test/init_floorplan_flip_sites.defok)
- [src/mpl/BUILD](src/mpl/BUILD)
- [src/odb/BUILD](src/odb/BUILD)
- [src/par/BUILD](src/par/BUILD)
- [src/pdn/BUILD](src/pdn/BUILD)
- [src/ppl/BUILD](src/ppl/BUILD)
- [src/psm/BUILD](src/psm/BUILD)
- [src/rcx/BUILD](src/rcx/BUILD)
- [src/rsz/BUILD](src/rsz/BUILD)
- [src/stt/BUILD](src/stt/BUILD)
- [src/upf/BUILD](src/upf/BUILD)
- [src/utl/BUILD](src/utl/BUILD)
- [tools/workspace_status.sh](tools/workspace_status.sh)

</details>



This document provides detailed instructions on how to build and install the OpenROAD codebase. It covers the build system, Docker setup, dependencies, and the compilation process. For information about the testing framework, see [Testing Framework](#1.3).

## Build System Overview

OpenROAD utilizes CMake as its primary build system. CMake allows for cross-platform builds and manages dependencies effectively. The build process involves configuring the project, compiling the source code, and generating the executable binaries.

### Key Components of the Build System

- **CMake**: The primary tool for managing the build process.
- **Source Code**: Located in the `src` directory, containing all the necessary files for compilation.
- **Dependencies**: External libraries and tools required for building OpenROAD.

### Build Process Steps

1. **Clone the Repository**: Start by cloning the OpenROAD repository from GitHub.
   ```bash
   git clone https://github.com/The-OpenROAD-Project/OpenROAD.git
   cd OpenROAD
   ```

2. **Create a Build Directory**: It is recommended to create a separate directory for the build process.
   ```bash
   mkdir build
   cd build
   ```

3. **Configure the Build**: Use CMake to configure the project.
   ```bash
   cmake ..
   ```

4. **Compile the Code**: Compile the project using the following command.
   ```bash
   make -j$(nproc)
   ```

5. **Install the Binaries**: Optionally, install the binaries to a specified location.
   ```bash
   make install
   ```

Sources: 
- `README.md` [lines 278-281]()
- `Dockerfile` [lines 36-59]()

## Docker Setup

OpenROAD can also be built and run using Docker, which simplifies the setup process by encapsulating all dependencies within a container.

### Steps to Build OpenROAD with Docker

1. **Install Docker**: Ensure that Docker is installed on your machine.

2. **Build the Docker Image**: Use the provided `Dockerfile` to build the OpenROAD image.
   ```bash
   docker build -t openroad .
   ```

3. **Run the Docker Container**: Start a container from the built image.
   ```bash
   docker run -it openroad
   ```

4. **Access OpenROAD**: Once inside the container, you can run OpenROAD commands as needed.

Sources: 
- `Dockerfile` [lines 1-81]()

## Dependencies

OpenROAD requires several dependencies to function correctly. These dependencies are managed through the build system and can be installed automatically during the build process.

### Required Dependencies

| Dependency | Description |
|------------|-------------|
| CMake      | Build system generator |
| GCC        | Compiler for C/C++ code |
| Qt         | GUI toolkit for visualization |
| OpenSTA    | Static timing analysis tool |

### Installing Dependencies Manually

If you prefer to install dependencies manually, you can do so using your package manager. For example, on Ubuntu:
```bash
sudo apt-get install cmake g++ qt5-default
```

Sources: 
- `README.md` [lines 280-281]()
- `Dockerfile` [lines 11-14]()

## Compilation Process

The compilation process involves several steps, including configuring the build environment, compiling the source code, and linking the necessary libraries.

### Compilation Steps

1. **Configuration**: CMake generates the necessary build files based on the configuration specified.
2. **Compilation**: The `make` command compiles the source files into object files and links them to create the final executable.
3. **Testing**: After compilation, it is advisable to run regression tests to ensure that the build is successful and functional.

### Diagram: Build Process Overview

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Build Directory"]
    B --> C["Configure Build with CMake"]
    C --> D["Compile Code with make"]
    D --> E["Install Binaries (optional)"]
```

Sources: 
- `README.md` [lines 278-281]()

### Diagram: Docker Build Process

```mermaid
flowchart TD
    A["Install Docker"] --> B["Build Docker Image"]
    B --> C["Run Docker Container"]
    C --> D["Access OpenROAD"]
```

Sources: 
- `Dockerfile` [lines 1-81]()

## Conclusion

This document outlines the essential steps for building and installing OpenROAD. By following the instructions provided, users can set up the OpenROAD environment on their local machines or within a Docker container. For further information on testing and usage, refer to the relevant sections in the wiki.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/dbSta/CMakeLists.txt](src/dbSta/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes OpenROAD's regression testing infrastructure, which validates the correctness and stability of the RTL-to-GDSII flow. The testing framework encompasses unit tests for individual tools, integration tests for multi-tool flows, metrics validation against reference values, and continuous integration pipelines.

For information about building OpenROAD and its dependencies, see [Building and Installation](#1.2). For details about individual tool implementations being tested, see [Design Flow Stages](#4).

---

## Test Organization Structure

The OpenROAD testing infrastructure follows a hierarchical organization with tests at multiple levels: top-level regression tests, per-tool unit tests, and flow integration tests.

### Directory Layout

```mermaid
graph TB
    ROOT["OpenROAD Repository Root"]
    TEST_DIR["./test/"]
    REGRESSION["./test/regression"]
    
    SRC["./src/"]
    TOOL1["./src/grt/"]
    TOOL2["./src/rsz/"]
    TOOL3["./src/dpl/"]
    TOOL_N["./src/{tool}/"]
    
    TOOL1_TEST["./src/grt/test/"]
    TOOL2_TEST["./src/rsz/test/"]
    TOOL3_TEST["./src/dpl/test/"]
    TOOLN_TEST["./src/{tool}/test/"]
    
    TOOL1_REG["./src/grt/test/regression"]
    TOOL2_REG["./src/rsz/test/regression"]
    TOOL3_REG["./src/dpl/test/regression"]
    TOOLN_REG["./src/{tool}/test/regression"]
    
    ROOT --> TEST_DIR
    ROOT --> SRC
    
    TEST_DIR --> REGRESSION
    
    SRC --> TOOL1
    SRC --> TOOL2
    SRC --> TOOL3
    SRC --> TOOL_N
    
    TOOL1 --> TOOL1_TEST
    TOOL2 --> TOOL2_TEST
    TOOL3 --> TOOL3_TEST
    TOOL_N --> TOOLN_TEST
    
    TOOL1_TEST --> TOOL1_REG
    TOOL2_TEST --> TOOL2_REG
    TOOL3_TEST --> TOOL3_REG
    TOOLN_TEST --> TOOLN_REG
```

**Test Directory Structure**

Sources: [README.md:285-304]()

### Test Types

The framework supports three categories of tests:

| Test Type | Location | Purpose | Execution Command |
|-----------|----------|---------|-------------------|
| **All-Tool Regression** | `./test/` | Validates all tools and flow stages | `./test/regression` |
| **Flow Tests** | `./test/` | End-to-end design flow validation with metrics | `./test/regression flow` |
| **Tool-Specific Unit Tests** | `./src/<tool>/test/` | Individual tool functionality | `cd src/<tool>; ./test/regression` |
| **Single Test** | `./src/<tool>/test/` | Specific test case | `cd src/<tool>; ./test/regression <TEST_NAME>` |

Sources: [README.md:283-304]()

### CMake Test Integration

Each tool module includes a test subdirectory through CMake configuration:

```
add_subdirectory(src)
add_subdirectory(test)
```

This pattern appears in tool CMakeLists.txt files, ensuring test compilation and registration.

Sources: [src/dbSta/CMakeLists.txt:1-6]()

---

## Test Execution System

### Regression Script Interface

The regression testing system provides a hierarchical command interface:

```mermaid
flowchart TD
    USER["User"]
    
    TOP_REG["./test/regression<br/>(Top-level script)"]
    TOOL_REG["./src/{tool}/test/regression<br/>(Tool-level script)"]
    
    ALL_TESTS["Run all tool tests"]
    FLOW_TESTS["Run flow tests only"]
    SINGLE_TOOL["Run specific tool tests"]
    SINGLE_TEST["Run single test case"]
    
    EXECUTE["Test Execution"]
    VALIDATE["Metrics Validation"]
    REPORT["Test Report"]
    
    USER -->|"./test/regression"| TOP_REG
    USER -->|"./test/regression flow"| TOP_REG
    USER -->|"./test/regression {tool}"| TOP_REG
    USER -->|"cd src/{tool}; ./test/regression"| TOOL_REG
    USER -->|"cd src/{tool}; ./test/regression {TEST_NAME}"| TOOL_REG
    
    TOP_REG --> ALL_TESTS
    TOP_REG --> FLOW_TESTS
    TOP_REG --> SINGLE_TOOL
    
    TOOL_REG --> SINGLE_TEST
    
    ALL_TESTS --> EXECUTE
    FLOW_TESTS --> EXECUTE
    SINGLE_TOOL --> EXECUTE
    SINGLE_TEST --> EXECUTE
    
    EXECUTE --> VALIDATE
    VALIDATE --> REPORT
```

**Test Execution Flow**

Sources: [README.md:285-304]()

### Test Execution Commands

The following commands are available at the repository root:

```bash
# Run all tool regression tests
./test/regression

# Run only flow integration tests
./test/regression flow

# Run tests for a specific tool (e.g., grt, rsz, dpl)
./test/regression <tool>
```

For tool-specific testing:

```bash
# Navigate to tool directory
cd src/<tool>

# Run all tests for this tool
./test/regression

# Run a specific test by name
./test/regression <TEST_NAME>
```

Sources: [README.md:285-304]()

---

## Metrics Validation System

Flow tests validate design implementation quality by comparing results against reference metrics. This ensures that code changes do not degrade physical design outcomes.

### Flow Metrics Schema

The `report_flow_metrics` command exposes the following metrics for each test:

| Metric | Description | Type |
|--------|-------------|------|
| `insts` | Total instance count | Integer |
| `area` | Total cell area | Float |
| `util` | Design utilization percentage | Float |
| `slack_min` | Minimum (worst) setup slack | Float (ns) |
| `slack_max` | Maximum setup slack | Float (ns) |
| `tns_max` | Total negative slack | Float (ns) |
| `clk_skew` | Clock skew | Float (ns) |
| `max_slew` | Maximum slew violations | Integer |
| `max_cap` | Maximum capacitance violations | Integer |
| `max_fanout` | Maximum fanout violations | Integer |
| `DPL` | Detailed placement violations | Integer |
| `ANT` | Antenna violations | Integer |
| `drv` | Design rule violations | Integer |

### Metrics Reporting

```mermaid
flowchart LR
    TEST["Flow Test Execution"]
    DB["OpenDB Database<br/>(dbDatabase)"]
    STA["Static Timing Analysis<br/>(dbSta)"]
    
    METRICS["report_flow_metrics"]
    
    INSTS["Instance Count"]
    AREA["Area/Utilization"]
    TIMING["Slack/TNS/Skew"]
    VIOLATIONS["DRC/Antenna/Placement"]
    
    OUTPUT["Metrics Table Output"]
    
    TEST --> DB
    TEST --> STA
    
    DB --> METRICS
    STA --> METRICS
    
    METRICS --> INSTS
    METRICS --> AREA
    METRICS --> TIMING
    METRICS --> VIOLATIONS
    
    INSTS --> OUTPUT
    AREA --> OUTPUT
    TIMING --> OUTPUT
    VIOLATIONS --> OUTPUT
```

**Metrics Collection and Reporting**

Example output from `report_flow_metrics`:

```text
% report_flow_metrics gcd_nangate45
                       insts    area util slack_min slack_max  tns_max clk_skew max_slew max_cap max_fanout DPL ANT drv
gcd_nangate45            368     564  8.8     0.112    -0.015     -0.1    0.004        0       0          0   0   0   0
```

Sources: [README.md:306-313]()

### Reference Files

Flow tests use reference files to validate correctness:

| File Type | Purpose | Update Command |
|-----------|---------|----------------|
| `*ok` files | Expected log output | `save_ok <TEST_NAME>` |
| `*.metrics` files | Expected metric values | `save_flow_metrics <TEST_NAME>` |
| `*.metrics_limits` files | Acceptable metric ranges | `save_flow_metrics_limits <TEST_NAME>` |

### Updating Failing Tests

When intentional code changes cause test failures, developers update reference values:

```tcl
# Update expected log output
save_ok <TEST_NAME>

# Update expected metrics for flow tests
save_flow_metrics <TEST_NAME>

# Update acceptable metric limits
save_flow_metrics_limits <TEST_NAME>
```

Sources: [README.md:315-326]()

### Metrics Validation Workflow

```mermaid
sequenceDiagram
    participant TEST as "Test Execution"
    participant FLOW as "Flow Test Script"
    participant METRICS as "report_flow_metrics"
    participant REF as "*.metrics Reference File"
    participant LIMITS as "*.metrics_limits File"
    participant RESULT as "Test Result"
    
    TEST->>FLOW: Execute design flow
    FLOW->>METRICS: Collect current metrics
    METRICS->>REF: Load reference values
    METRICS->>LIMITS: Load acceptable ranges
    
    alt Metrics within limits
        METRICS->>RESULT: PASS
    else Metrics outside limits
        METRICS->>RESULT: FAIL (show differences)
    end
    
    Note over TEST,RESULT: If test fails due to intentional change:<br/>save_flow_metrics to update reference
```

**Metrics Validation Sequence**

Sources: [README.md:306-326]()

---

## Continuous Integration

OpenROAD employs continuous integration to validate changes across multiple platforms and configurations.

### CI Infrastructure

```mermaid
graph TB
    COMMIT["Code Commit<br/>(GitHub)"]
    
    subgraph "CI Services"
        JENKINS["Jenkins CI<br/>(jenkins.openroad.tools)"]
        COVERITY["Coverity Scan<br/>(Static Analysis)"]
        RTD["Read The Docs<br/>(Documentation Build)"]
    end
    
    subgraph "Test Suites"
        BUILD["Build Tests<br/>(Multiple platforms)"]
        REGRESSION["Regression Tests<br/>(All tools)"]
        FLOW["Flow Tests<br/>(Metrics validation)"]
        TAPEOUT["Tapeout Integration<br/>(MPW designs)"]
    end
    
    subgraph "Quality Gates"
        BUILD_STATUS["Build Status Badge"]
        COVERAGE_STATUS["Coverity Badge"]
        DOC_STATUS["Documentation Badge"]
        CII_STATUS["CII Best Practices Badge"]
    end
    
    COMMIT --> JENKINS
    COMMIT --> COVERITY
    COMMIT --> RTD
    
    JENKINS --> BUILD
    JENKINS --> REGRESSION
    JENKINS --> FLOW
    JENKINS --> TAPEOUT
    
    BUILD --> BUILD_STATUS
    COVERITY --> COVERAGE_STATUS
    RTD --> DOC_STATUS
    
    BUILD_STATUS --> MERGE_DECISION
    COVERAGE_STATUS --> MERGE_DECISION
    DOC_STATUS --> MERGE_DECISION
    CII_STATUS --> MERGE_DECISION
    
    MERGE_DECISION["Merge Decision"]
```

**Continuous Integration Pipeline**

Sources: [README.md:1-7](), [README.md:269-276]()

### CI Badges and Status

OpenROAD displays real-time CI status through badges:

| Service | Badge | Purpose |
|---------|-------|---------|
| Jenkins | Build Status | Compilation and regression tests on master branch |
| Coverity Scan | Coverity Status | Static analysis for code quality issues |
| Read The Docs | Documentation Status | Documentation build verification |
| CII Best Practices | CII Badge | Open-source best practices compliance |

Sources: [README.md:3-6]()

### Tapeout Integration Testing

OpenROAD maintains a dedicated CI pipeline for validating successfully taped-out designs:

```mermaid
flowchart TD
    MPW["Efabless MPW Shuttle<br/>Tapeout Designs"]
    
    CI_REPO["OpenLane-MPW-CI<br/>Repository"]
    
    DESIGNS["Design Collection<br/>(600+ tapeouts)"]
    
    subgraph "Design Types"
        PROC["Open Processor Cores"]
        SOC["RISC-V SoCs"]
        CRYPTO["Cryptocurrency Miners"]
        ROBOT["Robotic App Processors"]
        SAT["Amateur Satellite Transceivers"]
        POWER["OpenPower Microwatt"]
    end
    
    REGRESSION["CI Regression Testing"]
    
    VERIFY["Verify against<br/>known-good results"]
    
    REPORT["Regression Report"]
    
    MPW --> DESIGNS
    DESIGNS --> PROC
    DESIGNS --> SOC
    DESIGNS --> CRYPTO
    DESIGNS --> ROBOT
    DESIGNS --> SAT
    DESIGNS --> POWER
    
    PROC --> CI_REPO
    SOC --> CI_REPO
    CRYPTO --> CI_REPO
    ROBOT --> CI_REPO
    SAT --> CI_REPO
    POWER --> CI_REPO
    
    CI_REPO --> REGRESSION
    REGRESSION --> VERIFY
    VERIFY --> REPORT
```

**Tapeout Integration CI**

The OpenROAD project maintains over 600 successfully taped-out designs in regression testing, including designs from the Google-SkyWater MPW shuttle and Efabless ChipIgnite programs. These real-world designs are continuously validated to prevent regressions that would affect production-quality flows.

Sources: [README.md:256-276]()

---

## Test Data Flow

```mermaid
flowchart TB
    subgraph "Input Artifacts"
        VERILOG["Verilog Netlist"]
        LEF["LEF/DEF Files"]
        LIB["Liberty Files"]
        SDC["SDC Constraints"]
    end
    
    subgraph "Test Execution"
        TCL_SCRIPT["Tcl Test Script"]
        OPENROAD["OpenRoad Application"]
        
        TOOLS["Design Flow Tools<br/>(GPL, DPL, CTS, GRT, DRT, etc.)"]
    end
    
    subgraph "Output Validation"
        LOG["Test Log Output"]
        ODB["Final Database State<br/>(dbDatabase)"]
        
        METRICS_CALC["Metrics Calculation"]
    end
    
    subgraph "Reference Comparison"
        OK_REF["*.ok Reference Logs"]
        METRICS_REF["*.metrics Reference"]
        LIMITS_REF["*.metrics_limits"]
    end
    
    subgraph "Test Result"
        PASS["PASS: All checks passed"]
        FAIL["FAIL: Show differences"]
    end
    
    VERILOG --> TCL_SCRIPT
    LEF --> TCL_SCRIPT
    LIB --> TCL_SCRIPT
    SDC --> TCL_SCRIPT
    
    TCL_SCRIPT --> OPENROAD
    OPENROAD --> TOOLS
    
    TOOLS --> LOG
    TOOLS --> ODB
    
    ODB --> METRICS_CALC
    LOG --> METRICS_CALC
    
    METRICS_CALC --> OK_REF
    METRICS_CALC --> METRICS_REF
    METRICS_CALC --> LIMITS_REF
    
    OK_REF --> PASS
    OK_REF --> FAIL
    METRICS_REF --> PASS
    METRICS_REF --> FAIL
    LIMITS_REF --> PASS
    LIMITS_REF --> FAIL
```

**End-to-End Test Data Flow**

Sources: [README.md:283-326]()

---

## Summary

The OpenROAD testing framework provides multi-level validation:

1. **Hierarchical Test Organization**: Top-level regression tests, per-tool unit tests, and flow integration tests organized in `./test/` and `./src/<tool>/test/` directories
2. **Regression Scripts**: Executable `regression` scripts at both repository root and tool levels for flexible test execution
3. **Metrics Validation**: Flow tests validate design quality metrics (timing, area, violations) against reference values stored in `*.metrics` and `*.metrics_limits` files
4. **Update Commands**: `save_ok`, `save_flow_metrics`, and `save_flow_metrics_limits` commands allow developers to update reference files when changes are intentional
5. **Continuous Integration**: Jenkins CI, Coverity static analysis, and documentation builds run on every commit, with additional tapeout integration testing using 600+ real-world designs

This infrastructure ensures that changes to OpenROAD tools maintain correctness and do not regress physical design quality metrics.

Sources: [README.md:283-326](), [README.md:1-7](), [README.md:269-276]()

---

# Page: OpenDB Database

# OpenDB Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)

</details>



## Purpose and Scope

OpenDB is the core physical design database for OpenROAD, serving as the central data store for all layout and netlist information. This document covers the database schema, object model, API patterns, and integration points. OpenDB provides persistent storage for design data including instances, nets, pins, wiring, technology rules, and hierarchical module structures.

For information about specific file format I/O (LEF/DEF reading/writing), see [Design I/O and File Formats](#2.3). For timing analysis integration, see [Static Timing Analysis Integration](#3.1).

## Database Architecture Overview

### Container Hierarchy

OpenDB uses a hierarchical container structure where design data is organized into nested scopes:

```mermaid
graph TB
    DB["dbDatabase<br/>_dbDatabase<br/>Top-level container"]
    CHIP["dbChip<br/>_dbChip<br/>Physical design container"]
    BLOCK["dbBlock<br/>_dbBlock<br/>Design block/module"]
    TECH["dbTech<br/>_dbTech<br/>Technology data"]
    LIB["dbLib<br/>_dbLib<br/>Cell library"]
    
    DB --> CHIP
    DB --> TECH
    DB --> LIB
    CHIP --> BLOCK
    BLOCK --> |"child blocks"| BLOCK
    
    BLOCK --> INSTS["dbInst[]<br/>Cell instances"]
    BLOCK --> NETS["dbNet[]<br/>Signal nets"]
    BLOCK --> BTERMS["dbBTerm[]<br/>Block terminals"]
    BLOCK --> MODULES["dbModule[]<br/>Hierarchical modules"]
    
    LIB --> MASTERS["dbMaster[]<br/>Cell definitions"]
    TECH --> LAYERS["dbTechLayer[]<br/>Routing layers"]
```

**Database Container Hierarchy**

Sources: [src/odb/src/db/dbDatabase.h:279-331](), [src/odb/src/db/dbBlock.h:1-531](), [src/odb/include/odb/db.h:120-177]()

The database supports two-level hierarchy: a top-level chip block and optional child blocks. Each `dbBlock` contains the physical netlist (instances, nets, terminals) and can optionally contain hierarchical modules represented by `dbModule` objects.

### Core Object Model

OpenDB implements an object-oriented schema with strongly-typed database objects:

```mermaid
graph TB
    subgraph "Design Objects"
        INST["dbInst<br/>_dbInst<br/>Cell instance"]
        NET["dbNet<br/>_dbNet<br/>Signal net"]
        BTERM["dbBTerm<br/>_dbBTerm<br/>Block terminal"]
        ITERM["dbITerm<br/>_dbITerm<br/>Instance pin"]
    end
    
    subgraph "Library Objects"
        MASTER["dbMaster<br/>_dbMaster<br/>Cell definition"]
        MTERM["dbMTerm<br/>_dbMTerm<br/>Cell terminal"]
        MPIN["dbMPin<br/>_dbMPin<br/>Pin geometry"]
    end
    
    subgraph "Hierarchical Objects"
        MODULE["dbModule<br/>_dbModule<br/>Design module"]
        MODINST["dbModInst<br/>_dbModInst<br/>Module instance"]
        MODNET["dbModNet<br/>_dbModNet<br/>Hierarchical net"]
        MODBTERM["dbModBTerm<br/>_dbModBTerm<br/>Module port"]
        MODITERM["dbModITerm<br/>_dbModITerm<br/>Module pin"]
    end
    
    subgraph "Geometry Objects"
        WIRE["dbWire<br/>_dbWire<br/>Routing wire"]
        SWIRE["dbSWire<br/>_dbSWire<br/>Special wire"]
        BOX["dbBox<br/>_dbBox<br/>Rectangle shape"]
        VIA["dbVia<br/>_dbVia<br/>Via structure"]
    end
    
    INST --> |"instantiates"| MASTER
    INST --> |"has iterms"| ITERM
    ITERM --> |"connects to"| NET
    ITERM --> |"maps to"| MTERM
    BTERM --> |"connects to"| NET
    NET --> |"has wire"| WIRE
    MASTER --> |"has mterms"| MTERM
    MTERM --> |"has geometry"| MPIN
    
    MODULE --> |"contains"| MODINST
    MODINST --> |"instantiates"| MODULE
    MODINST --> |"has moditerms"| MODITERM
    MODITERM --> |"connects to"| MODNET
    MODNET --> |"has modbterms"| MODBTERM
```

**Core Database Object Relationships**

Sources: [src/odb/include/odb/db.h:51-407](), [src/odb/src/db/dbInst.cpp:1-1000](), [src/odb/src/db/dbNet.cpp:1-356]()

Each object type is implemented with:
- A public API class (e.g., `dbInst`) defined in [src/odb/include/odb/db.h]()
- An internal implementation class (e.g., `_dbInst`) defined in [src/odb/src/db/]()
- Table-based storage using `dbTable<T>` templates

### Storage Architecture

The database uses table-based storage with efficient indexing:

```mermaid
graph LR
    subgraph "Storage Layer"
        BLOCK["_dbBlock"]
        
        INST_TBL["dbTable&lt;_dbInst&gt;<br/>inst_tbl_"]
        NET_TBL["dbTable&lt;_dbNet&gt;<br/>net_tbl_"]
        ITERM_TBL["dbTable&lt;_dbITerm&gt;<br/>iterm_tbl_"]
        BTERM_TBL["dbTable&lt;_dbBTerm&gt;<br/>bterm_tbl_"]
        
        INST_HASH["dbHashTable&lt;_dbInst&gt;<br/>inst_hash_"]
        NET_HASH["dbHashTable&lt;_dbNet&gt;<br/>net_hash_"]
        BTERM_HASH["dbHashTable&lt;_dbBTerm&gt;<br/>bterm_hash_"]
    end
    
    BLOCK --> INST_TBL
    BLOCK --> NET_TBL
    BLOCK --> ITERM_TBL
    BLOCK --> BTERM_TBL
    
    BLOCK --> INST_HASH
    BLOCK --> NET_HASH
    BLOCK --> BTERM_HASH
    
    INST_HASH -.-> |"index into"| INST_TBL
    NET_HASH -.-> |"index into"| NET_TBL
    BTERM_HASH -.-> |"index into"| BTERM_TBL
```

**Table-Based Storage Architecture**

Sources: [src/odb/src/db/dbBlock.h:29-531](), [src/odb/src/db/dbBlock.cpp:158-409](), [src/odb/src/db/dbTable.hpp]()

Key storage features:
- **dbTable<T>**: Paged vector storage for sequential object allocation at [src/odb/src/db/dbTable.hpp]()
- **dbHashTable<T>**: Hash-based name lookup at [src/odb/src/db/dbHashTable.h]()
- **dbId<T>**: Type-safe object IDs used for references between objects
- **dbSet<T>**: Iterator-based collection interface for traversing related objects

## Physical Design Objects

### Instances and Connectivity

The core physical netlist consists of instances (`dbInst`), nets (`dbNet`), and terminals:

```mermaid
graph TB
    subgraph "Instance Structure"
        INST["dbInst<br/>name_, x_, y_, flags_"]
        MASTER["dbMaster<br/>Cell template"]
        HDR["dbInstHdr<br/>master_, bbox_"]
    end
    
    subgraph "Connectivity"
        ITERM1["dbITerm<br/>inst pin 1"]
        ITERM2["dbITerm<br/>inst pin 2"]
        ITERM3["dbITerm<br/>inst pin 3"]
        NET["dbNet<br/>Signal net<br/>iterms_, bterms_"]
        BTERM["dbBTerm<br/>Block port"]
    end
    
    subgraph "Master Definition"
        MTERM1["dbMTerm<br/>pin A"]
        MTERM2["dbMTerm<br/>pin B"]
        MTERM3["dbMTerm<br/>pin Y"]
    end
    
    INST --> HDR
    HDR --> MASTER
    INST --> ITERM1
    INST --> ITERM2
    INST --> ITERM3
    
    ITERM1 --> |"connects to"| NET
    ITERM2 --> |"connects to"| NET
    ITERM3 --> |"connects to"| NET
    BTERM --> |"connects to"| NET
    
    ITERM1 -.-> |"maps to"| MTERM1
    ITERM2 -.-> |"maps to"| MTERM2
    ITERM3 -.-> |"maps to"| MTERM3
    
    MASTER --> MTERM1
    MASTER --> MTERM2
    MASTER --> MTERM3
```

**Instance and Connectivity Model**

Sources: [src/odb/src/db/dbInst.cpp:88-143](), [src/odb/src/db/dbITerm.cpp:1-500](), [src/odb/src/db/dbNet.cpp:62-122]()

Key classes:
- **dbInst**: Physical cell instance with placement coordinates and orientation at [src/odb/src/db/dbInst.cpp:88-108]()
- **dbITerm**: Instance pin/terminal connecting an instance to a net at [src/odb/src/db/dbITerm.cpp:1-50]()
- **dbNet**: Signal net with connected iterms and bterms at [src/odb/src/db/dbNet.cpp:89-122]()
- **dbBTerm**: Block-level terminal (top-level port) at [src/odb/src/db/dbBTerm.cpp:46-92]()

Instance creation and connection APIs:
- `dbInst::create(dbBlock*, dbMaster*, name)` at [src/odb/src/db/dbInst.cpp:700-800]()
- `dbITerm::connect(dbNet*)` at [src/odb/src/db/dbITerm.cpp:300-400]()
- `dbNet::create(dbBlock*, name)` at [src/odb/src/db/dbNet.cpp:800-900]()

### Geometry and Wiring

Physical layout geometry is represented through boxes, wires, and vias:

| Object Type | Purpose | Key Fields | Source |
|-------------|---------|------------|--------|
| `dbBox` | Rectangle shape | `xMin, yMin, xMax, yMax, layer` | [db.h:189-407]() |
| `dbWire` | Routing wire path | Encoded wire segments | [dbWire.cpp]() |
| `dbSWire` | Special wire (power) | `swire_tbl_` | [dbSWire.cpp]() |
| `dbSBox` | Special box shape | Inherits from `dbBox` | [db.h:414-533]() |
| `dbVia` | Via connection | Via parameters, boxes | [dbVia.cpp]() |

Sources: [src/odb/include/odb/db.h:189-533](), [src/odb/src/db/dbWire.cpp](), [src/odb/src/db/dbBox.cpp]()

Wires use an encoded representation for compact storage, with decoding APIs to extract wire segments. See `dbWire::getWire()` for accessing wire geometry.

## Hierarchical Design Support

### Module Structure

OpenDB supports hierarchical designs through the module system, which allows logical grouping and hierarchical netlists:

```mermaid
graph TB
    subgraph "Top Module"
        TOP["dbModule<br/>top_module_<br/>(Block's top module)"]
        
        MODINST1["dbModInst<br/>u1<br/>parent_: top<br/>master_: ModuleA"]
        MODINST2["dbModInst<br/>u2<br/>parent_: top<br/>master_: ModuleB"]
        
        MODNET1["dbModNet<br/>net1<br/>parent_: top"]
        
        MODBTERM1["dbModBTerm<br/>in<br/>Port of top"]
        MODBTERM2["dbModBTerm<br/>out<br/>Port of top"]
    end
    
    subgraph "Child Module Definition"
        MODA["dbModule<br/>ModuleA<br/>mod_inst_: u1"]
        
        MODA_BTERM["dbModBTerm<br/>a<br/>Port of ModuleA"]
        MODA_INST["dbInst<br/>inst_a<br/>Leaf cell"]
    end
    
    subgraph "Pins and Connectivity"
        MODITERM1["dbModITerm<br/>u1/a<br/>parent_: u1<br/>modbterm_: a"]
        MODITERM2["dbModITerm<br/>u2/b<br/>parent_: u2"]
    end
    
    TOP --> MODINST1
    TOP --> MODINST2
    TOP --> MODNET1
    TOP --> MODBTERM1
    TOP --> MODBTERM2
    
    MODINST1 --> |"instantiates"| MODA
    MODINST1 --> MODITERM1
    MODITERM1 --> |"connects to"| MODNET1
    MODITERM1 -.-> |"maps to"| MODA_BTERM
    
    MODA --> MODA_BTERM
    MODA --> MODA_INST
```

**Hierarchical Module Structure**

Sources: [src/odb/src/db/dbModule.cpp:79-139](), [src/odb/src/db/dbModInst.cpp:79-149](), [src/odb/src/db/dbModNet.cpp:78-149]()

Hierarchical design components:
- **dbModule**: Logical container grouping instances and nets at [src/odb/src/db/dbModule.cpp:79-87]()
  - Contains `dbInst` (flat instances), `dbModInst` (module instances)
  - Has `dbModBTerm` ports for external connectivity
  - Top-level module created automatically per block
- **dbModInst**: Instance of a module at [src/odb/src/db/dbModInst.cpp:79-90]()
  - References parent module and master module
  - Has `dbModITerm` pins connecting to hierarchical nets
- **dbModNet**: Hierarchical net at [src/odb/src/db/dbModNet.cpp:78-80]()
  - Connects `dbModITerm` pins across module boundary
  - Can correspond to flat `dbNet` in flattened view
- **dbModBTerm**: Module port definition at [src/odb/src/db/dbModBTerm.cpp:72-76]()
- **dbModITerm**: Pin on module instance at [src/odb/src/db/dbModITerm.cpp:31-71]()

### Hierarchy Enablement

The database supports both flat and hierarchical flows:

```mermaid
graph LR
    subgraph "Database Configuration"
        DB["dbDatabase<br/>hierarchy_: bool"]
    end
    
    subgraph "Flat Mode"
        FLAT_BLOCK["dbBlock"]
        FLAT_INST["dbInst[]<br/>All instances flat"]
        FLAT_NET["dbNet[]<br/>All nets flat"]
    end
    
    subgraph "Hierarchical Mode"
        HIER_BLOCK["dbBlock"]
        TOP_MOD["dbModule (top)"]
        MODINST["dbModInst[]"]
        MODNET["dbModNet[]"]
        FLAT_INST2["dbInst[]<br/>Leaf instances"]
        FLAT_NET2["dbNet[]<br/>Flat nets"]
    end
    
    DB --> |"hierarchy_ = false"| FLAT_BLOCK
    DB --> |"hierarchy_ = true"| HIER_BLOCK
    
    FLAT_BLOCK --> FLAT_INST
    FLAT_BLOCK --> FLAT_NET
    
    HIER_BLOCK --> TOP_MOD
    TOP_MOD --> MODINST
    TOP_MOD --> MODNET
    TOP_MOD --> FLAT_INST2
    HIER_BLOCK --> FLAT_NET2
```

**Flat vs. Hierarchical Mode**

Sources: [src/odb/src/db/dbDatabase.h:326-327](), [src/dbSta/include/db_sta/dbNetwork.hh:397-400]()

The hierarchy flag in `_dbDatabase` at [src/odb/src/db/dbDatabase.h:326]() controls whether the design uses hierarchical constructs. When enabled:
- Verilog reading creates `dbModule` hierarchy at [src/dbSta/src/dbReadVerilog.cc:200-280]()
- Tools traverse using `dbModule` APIs
- Mixed representation: some nets remain flat (`dbNet`) while others are hierarchical (`dbModNet`)

## Technology and Library Data

### Technology Database

Technology information is stored in `dbTech`:

```mermaid
graph TB
    TECH["dbTech<br/>_dbTech"]
    
    LAYER1["dbTechLayer<br/>Metal1<br/>type_: ROUTING"]
    LAYER2["dbTechLayer<br/>Metal2<br/>type_: ROUTING"]
    CUT1["dbTechLayer<br/>Via1<br/>type_: CUT"]
    
    VIA["dbTechVia<br/>VIA12<br/>Predefined via"]
    
    RULE["dbTechNonDefaultRule<br/>Custom routing rule"]
    
    SITE["dbSite<br/>FreePDK45_38x28_10R_NP_162NW_34O"]
    
    TECH --> LAYER1
    TECH --> LAYER2
    TECH --> CUT1
    TECH --> VIA
    TECH --> RULE
    TECH --> SITE
    
    LAYER1 --> |"spacing rules"| SP_RULES["dbTechLayerSpacingRule[]"]
    LAYER1 --> |"width rules"| W_RULES["Min/max width"]
```

**Technology Database Structure**

Sources: [src/odb/src/db/dbTech.cpp](), [src/odb/src/db/dbTechLayer.cpp:1-100]()

Key technology components:
- **dbTechLayer**: Routing/cut layer with design rules at [src/odb/src/db/dbTechLayer.cpp]()
- **dbTechVia**: Predefined via definitions
- **dbTechNonDefaultRule**: Custom routing rules for specific nets
- **dbSite**: Placement site definition for standard cells

### Library Database

Cell libraries are stored in `dbLib`:

```mermaid
graph TB
    LIB["dbLib<br/>_dbLib<br/>Liberty library"]
    
    MASTER1["dbMaster<br/>BUF_X1<br/>Cell definition"]
    MASTER2["dbMaster<br/>AND2_X1"]
    
    MTERM1["dbMTerm<br/>A<br/>direction: INPUT"]
    MTERM2["dbMTerm<br/>Y<br/>direction: OUTPUT"]
    
    MPIN1["dbMPin<br/>Pin geometry"]
    MPIN2["dbMPin<br/>Pin geometry"]
    
    BOX1["dbBox<br/>Pin shape<br/>Metal1"]
    BOX2["dbBox<br/>Obstruction<br/>Metal2"]
    
    LIB --> MASTER1
    LIB --> MASTER2
    
    MASTER1 --> MTERM1
    MASTER1 --> MTERM2
    MASTER1 --> BOX2
    
    MTERM1 --> MPIN1
    MTERM2 --> MPIN2
    
    MPIN1 --> BOX1
```

**Library Structure**

Sources: [src/odb/src/db/dbLib.cpp](), [src/odb/src/db/dbMaster.cpp](), [src/odb/src/db/dbMTerm.cpp]()

Library objects:
- **dbLib**: Container for cell library at [src/odb/src/db/dbLib.cpp]()
- **dbMaster**: Cell definition with terminals and geometry at [src/odb/src/db/dbMaster.cpp]()
- **dbMTerm**: Terminal/pin on master cell at [src/odb/src/db/dbMTerm.cpp]()
- **dbMPin**: Physical pin geometry for a terminal

## Database Operations and Core APIs

### Object Creation and Destruction

Database objects follow consistent creation/destruction patterns:

```cpp
// Pattern: static create methods
dbInst* inst = dbInst::create(block, master, "inst_name");
dbNet* net = dbNet::create(block, "net_name");
dbBTerm* bterm = dbBTerm::create(net, "port_name");

// Pattern: static destroy methods
dbInst::destroy(inst);  // Disconnects and removes
dbNet::destroy(net);
```

Sources: [src/odb/src/db/dbInst.cpp:700-800](), [src/odb/src/db/dbNet.cpp:800-900](), [src/odb/src/db/dbBTerm.cpp:500-600]()

All database objects support:
- Static `create()` factory methods
- Static `destroy()` methods that handle cleanup
- Iterator-based destruction: `destroy(iterator&)` advances iterator

### Object Traversal

Use `dbSet<T>` for iterating collections:

```cpp
// Iterating instances
dbSet<dbInst> insts = block->getInsts();
for (dbInst* inst : insts) {
  // Process instance
}

// Iterating nets
dbSet<dbNet> nets = block->getNets();
for (dbNet* net : nets) {
  // Get connected pins
  dbSet<dbITerm> iterms = net->getITerms();
  for (dbITerm* iterm : iterms) {
    // Process connection
  }
}
```

Sources: [src/odb/include/odb/dbSet.h](), [src/odb/src/db/dbBlock.cpp:690-864]()

Common iteration patterns:
- `block->getInsts()` - all instances at [src/odb/include/odb/db.h:690]()
- `block->getNets()` - all nets at [src/odb/include/odb/db.h:863]()
- `block->getBTerms()` - all block terminals at [src/odb/include/odb/db.h:630]()
- `net->getITerms()` - instance pins on net
- `net->getBTerms()` - block terminals on net
- `inst->getITerms()` - all pins of instance

### Object Lookup

Fast name-based lookup using hash tables:

```cpp
// Find by name
dbInst* inst = block->findInst("inst_name");
dbNet* net = block->findNet("net_name");
dbBTerm* bterm = block->findBTerm("port_name");

// Find hierarchical objects
dbModule* module = block->findModule("module_name");
dbModInst* modinst = block->findModInst("path/to/modinst");
```

Sources: [src/odb/include/odb/db.h:774-885](), [src/odb/src/db/dbBlock.cpp:900-1100]()

All lookup methods return `nullptr` if not found. The hash tables at [src/odb/src/db/dbBlock.h:335-346]() provide O(1) lookup:
- `inst_hash_` for instances
- `net_hash_` for nets
- `bterm_hash_` for block terminals
- `module_hash_` for modules

### Callbacks and Observers

Observer pattern for monitoring database changes:

```cpp
class MyCallback : public dbBlockCallBackObj {
  void inDbInstCreate(dbInst* inst) override {
    // React to instance creation
  }
  void inDbNetCreate(dbNet* net) override {
    // React to net creation
  }
};

block->addCallBack(new MyCallback());
```

Sources: [src/odb/include/odb/dbBlockCallBackObj.h](), [src/odb/src/db/dbBlock.cpp:497-521]()

Callback events include:
- Instance create/destroy/move
- Net create/destroy
- Connection changes
- Property modifications

Callbacks are invoked at [src/odb/src/db/dbInst.cpp:800-850]() during object creation/modification.

## Integration with Timing Analysis

### dbNetwork Adapter

The `dbNetwork` class in dbSta bridges OpenDB and OpenSTA:

```mermaid
graph TB
    subgraph "OpenSTA"
        STA_NET["sta::Network API"]
        STA_INST["sta::Instance*"]
        STA_PIN["sta::Pin*"]
        STA_TERM["sta::Term*"]
        STA_CELL["sta::Cell*"]
    end
    
    subgraph "dbNetwork Adapter"
        DBNET["dbNetwork<br/>Implements sta::Network"]
        
        DBTOSTAPIN["dbToSta(dbITerm*)<br/>dbToSta(dbBTerm*)<br/>dbToSta(dbModITerm*)"]
        STATODB["staToDb(Pin*)<br/>Returns dbITerm/dbBTerm/dbModITerm"]
        
        ITERATORS["DbInstanceChildIterator<br/>DbNetPinIterator<br/>DbInstancePinIterator"]
    end
    
    subgraph "OpenDB"
        DB_INST["dbInst<br/>_dbInst"]
        DB_NET["dbNet<br/>_dbNet"]
        DB_ITERM["dbITerm<br/>_dbITerm"]
        DB_BTERM["dbBTerm<br/>_dbBTerm"]
        DB_MODITERM["dbModITerm<br/>_dbModITerm"]
        DB_MASTER["dbMaster"]
    end
    
    subgraph "Liberty"
        LIB_CELL["LibertyCell<br/>Timing model"]
        LIB_PORT["LibertyPort<br/>Pin timing"]
    end
    
    STA_NET --> DBNET
    DBNET --> DBTOSTAPIN
    DBNET --> STATODB
    DBNET --> ITERATORS
    
    DBTOSTAPIN --> DB_ITERM
    DBTOSTAPIN --> DB_BTERM
    DBTOSTAPIN --> DB_MODITERM
    
    STATODB --> DB_ITERM
    STATODB --> DB_BTERM
    
    DB_INST -.-> |"getMaster()"| DB_MASTER
    DB_MASTER -.-> |"libertyCell()"| LIB_CELL
```

**dbNetwork Adapter Architecture**

Sources: [src/dbSta/include/db_sta/dbNetwork.hh:62-476](), [src/dbSta/src/dbNetwork.cc:1-2000]()

The adapter provides:

**Type Conversions**:
- `dbToSta(dbInst*)` → `sta::Instance*` at [src/dbSta/src/dbNetwork.cc:358-364]()
- `dbToSta(dbITerm*)` → `sta::Pin*` at [src/dbSta/src/dbNetwork.cc:1600-1650]()
- `dbToSta(dbNet*)` → `sta::Net*` at [src/dbSta/src/dbNetwork.cc:1720-1730]()
- `staToDb(Instance*)` → `dbInst*` at [src/dbSta/include/db_sta/dbNetwork.hh:114]()
- `staToDb(Pin*)` → `dbITerm*/dbBTerm*/dbModITerm*` at [src/dbSta/include/db_sta/dbNetwork.hh:118-122]()

**Object ID Mapping**:
Object IDs are encoded with type tags at [src/dbSta/src/dbNetwork.cc:189-234]():
- Lower 4 bits encode object type (DBITERM_ID, DBBTERM_ID, etc.)
- Upper bits contain actual database ID
- Enables unique IDs across all pin/instance/net types for STA traversal

**Iterator Implementations**:
Custom iterators at [src/dbSta/src/dbNetwork.cc:292-709]():
- `DbInstanceChildIterator`: Traverses child instances/mod instances
- `DbInstanceNetIterator`: Iterates nets in hierarchical/flat mode
- `DbInstancePinIterator`: Iterates instance/block pins
- `DbNetPinIterator`: Iterates pins connected to net
- `DbNetTermIterator`: Iterates terminals on net

**Hierarchical Support**:
- Handles both flat (`dbInst`, `dbNet`) and hierarchical (`dbModInst`, `dbModNet`) objects
- `hasHierarchy()` checks hierarchy mode at [src/dbSta/include/db_sta/dbNetwork.hh:399]()
- Separate code paths for flat vs. hierarchical traversal at [src/dbSta/src/dbNetwork.cc:314-464]()

**Liberty Integration**:
- `libertyCell(dbInst*)` returns timing model at [src/dbSta/src/dbNetwork.cc:2400-2450]()
- `libertyPort(Pin*)` returns pin timing data
- Maps OpenDB cells to Liberty timing libraries

### Pin Pointer Tagging

To avoid hash table lookups, dbNetwork uses pointer tagging for pins:

```mermaid
graph LR
    subgraph "STA Pin Representation"
        STAPIN["sta::Pin*<br/>(void*)"]
    end
    
    subgraph "Tagged Pointers"
        ITERM["dbITerm*<br/>Lower 3 bits = 001"]
        BTERM["dbBTerm*<br/>Lower 3 bits = 010"]
        MODITERM["dbModITerm*<br/>Lower 3 bits = 011"]
    end
    
    subgraph "Tag Extraction"
        MASK["kPointerTagMask = 0b111<br/>Extract type"]
        DECODE["PinPointerTags enum<br/>kDbIterm = 1<br/>kDbBterm = 2<br/>kDbModIterm = 3"]
    end
    
    STAPIN --> ITERM
    STAPIN --> BTERM
    STAPIN --> MODITERM
    
    ITERM --> MASK
    BTERM --> MASK
    MODITERM --> MASK
    
    MASK --> DECODE
```

**Pin Pointer Tagging Scheme**

Sources: [src/dbSta/src/dbNetwork.cc:242-250]()

The lower 3 bits of pointers are used to encode pin type, since all objects have 8-byte alignment. This avoids storing a separate map for pin type discrimination. Type extraction at [src/dbSta/src/dbNetwork.cc:242-250]() enables fast dispatch without virtual calls.

## Storage and Persistence

### Database Serialization

OpenDB supports writing/reading databases to/from disk:

```cpp
// Write database
dbDatabase::writeDb(db, "design.odb");

// Read database  
dbDatabase* db = dbDatabase::readDb("design.odb");
```

Sources: [src/odb/src/db/dbDatabase.cpp:500-800]()

The serialization format:
- Binary format with magic numbers `0x41544845` and `0x4E414442` at [src/odb/src/db/dbDatabase.cpp:68-69]()
- Schema versioning with major/minor version numbers at [src/odb/src/db/dbDatabase.h:48-255]()
- Stream-based I/O using `dbOStream` and `dbIStream` classes
- Each object type implements `operator<<` and `operator>>` for serialization

Schema evolution is handled through version checks:
- `isSchema(uint rev)` checks if database schema is at least `rev` at [src/odb/src/db/dbDatabase.h:294]()
- Code conditionally reads/writes fields based on schema version at [src/odb/src/db/dbBlock.cpp:736-855]()
- Current schema minor version is `kSchemaMinor = 124` at [src/odb/src/db/dbDatabase.h:51]()

### Journal and Undo

Database changes can be recorded for undo/redo:

```mermaid
graph LR
    subgraph "Journal System"
        JOURNAL["dbJournal<br/>_journal"]
        
        ACTION["Action<br/>CREATE/DELETE/UPDATE"]
        PARAMS["Parameters<br/>Object IDs, values"]
        
        STACK["Undo stack<br/>Action sequence"]
    end
    
    subgraph "Recorded Operations"
        CREATE["kCreateObject<br/>dbInst, dbNet"]
        DELETE["kDeleteObject<br/>Restore on undo"]
        UPDATE["kUpdateField<br/>Old/new values"]
        SWAP["kSwapObject<br/>Name swaps"]
    end
    
    JOURNAL --> ACTION
    ACTION --> CREATE
    ACTION --> DELETE  
    ACTION --> UPDATE
    ACTION --> SWAP
    
    ACTION --> PARAMS
    PARAMS --> STACK
```

**Journal/Undo Architecture**

Sources: [src/odb/src/db/dbJournal.h](), [src/odb/src/db/dbBlock.cpp:541-544]()

Journal operations at [src/odb/src/db/dbNet.cpp:405-447]():
- Object creation: Records type, ID, constructor params
- Object deletion: Stores object state for restoration
- Field updates: Stores old and new values
- Complex operations: Name swaps, connections

Undo is triggered by calling `undo()` on the journal, which replays actions in reverse order.

### Memory Management

Database memory is organized for efficiency:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `dbTable<T>` | Paged vector for objects | [dbTable.hpp]() |
| `dbPagedVector<T>` | Large arrays with paging | [dbPagedVector.h]() |
| `dbHashTable<T>` | Name-based lookup | [dbHashTable.h]() |
| `dbVector<T>` | Dynamic arrays | [dbVector.h]() |

Sources: [src/odb/src/db/dbTable.hpp](), [src/odb/src/db/dbPagedVector.h]()

Memory features:
- Objects allocated in pages to reduce fragmentation
- Reference counted for parasitics data (`r_val_tbl_`, `c_val_tbl_`, `cc_val_tbl_`) at [src/odb/src/db/dbBlock.cpp:305-312]()
- Object IDs (`dbId<T>`) are indices into tables, not pointers
- Stable IDs even when objects are destroyed and recreated

The `collectMemInfo()` method on database objects at [src/odb/src/db/dbDatabase.cpp:290-400]() reports memory usage by category for profiling.

---

# Page: Database Schema and Core API

# Database Schema and Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)

</details>



## Purpose and Scope

This document describes OpenDB's database schema and core API. OpenDB (`odb`) is the central physical design database that stores technology information, cell libraries, and design data (instances, nets, pins, routing, etc.). All OpenROAD tools read from and write to this unified database.

This page covers:
- **Database container hierarchy** (`dbDatabase`, `dbChip`, `dbBlock`)
- **Core design objects** (`dbInst`, `dbNet`, `dbBTerm`, `dbITerm`, `dbMaster`, etc.)
- **Storage mechanisms** (`dbTable`, `dbSet`, object IDs)
- **API patterns** for creating, accessing, and iterating over objects

For hierarchical design support using modules and module instances, see [Hierarchical Design Support](#2.2). For reading and writing LEF/DEF files, see [Design I/O and File Formats](#2.3). For integration with timing analysis, see [Static Timing Analysis Integration](#3.1).

---

## Database Container Hierarchy

OpenDB organizes data in a three-level container hierarchy, with a dual-layer architecture separating public API from internal implementation.

```mermaid
graph TB
    subgraph "Public API Layer"
        DB["dbDatabase"]
        TECH["dbTech"]
        LIBS["dbLib"]
        CHIP["dbChip"]
        BLOCK["dbBlock"]
    end
    
    subgraph "Internal Implementation Layer"
        _DB["_dbDatabase<br/>magic1_, magic2_<br/>schema_major_, schema_minor_<br/>chip_tbl_, tech_tbl_, lib_tbl_"]
        _TECH["_dbTech<br/>layers_, vias_<br/>dbu_per_micron_"]
        _CHIP["_dbChip<br/>block_, tech_<br/>chip_hash_"]
        _BLOCK["_dbBlock<br/>inst_tbl_, net_tbl_<br/>bterm_tbl_, iterm_tbl_<br/>inst_hash_, net_hash_"]
    end
    
    DB -.->|"casts to"| _DB
    TECH -.->|"casts to"| _TECH
    CHIP -.->|"casts to"| _CHIP
    BLOCK -.->|"casts to"| _BLOCK
    
    _DB -->|"chip_"| _CHIP
    _DB -->|"tech_tbl_"| _TECH
    _CHIP -->|"block_"| _BLOCK
    _BLOCK -->|"inst_tbl_"| INSTS["dbTable<_dbInst>"]
    _BLOCK -->|"net_tbl_"| NETS["dbTable<_dbNet>"]
    _BLOCK -->|"bterm_tbl_"| BTERMS["dbTable<_dbBTerm>"]
```

**Database Dual-Layer Architecture: Public API and Internal Implementation**

OpenDB uses a dual-layer design:
- **Public API classes** (`dbDatabase`, `dbBlock`, `dbInst`, etc.) provide the external interface
- **Internal implementation classes** (`_dbDatabase`, `_dbBlock`, `_dbInst`, etc.) store actual data
- Public classes are implemented as thin wrappers that cast to internal classes: `((_dbBlock*)this)`
</old_str>
<new_str>

<old_str>
### dbBlock

A `dbBlock` is the primary container for design data:
- **Design hierarchy**: Parent-child block relationships via `parent_`, `children_`, `parent_inst_`
- **Instances**: `dbInst` objects stored in `inst_tbl_`
- **Nets**: `dbNet` objects stored in `net_tbl_`
- **Terminals**: `dbBTerm` objects stored in `bterm_tbl_`
- **Physical objects**: Routing wires, obstructions, regions, rows
- **Extraction data**: Parasitic RC networks

**Internal Structure (`_dbBlock`):**

```cpp
class _dbBlock {
    char* name_;                        // Block name
    char hier_delimiter_;               // '/' or '.'
    int def_units_;                     // DEF file units
    int dbu_per_micron_;                // Database units per micron
    Rect die_area_;                     // Die boundary
    Rect core_area_;                    // Core area
    
    // Object tables
    dbTable<_dbInst>* inst_tbl_;
    dbTable<_dbNet>* net_tbl_;
    dbTable<_dbBTerm>* bterm_tbl_;
    dbTable<_dbITerm, 1024>* iterm_tbl_;
    dbTable<_dbModule>* module_tbl_;     // For hierarchy
    dbTable<_dbModInst>* modinst_tbl_;   // For hierarchy
    
    // Hash tables for name lookup
    dbHashTable<_dbNet> net_hash_;
    dbHashTable<_dbInst> inst_hash_;
    dbHashTable<_dbBTerm> bterm_hash_;
    
    // Hierarchy relationships
    dbId<_dbBlock> parent_;              // Parent block
    dbId<_dbInst> parent_inst_;          // Parent instance
    dbVector<dbId<_dbBlock>> children_;  // Child blocks
    dbId<_dbModule> top_module_;         // Root module
};
```

Block creation patterns:

```cpp
// Top block (from chip)
dbBlock* top = dbBlock::create(chip, "design_name", '/');

// Child block (hierarchical)
dbBlock* child = dbBlock::create(parent_block, "partition_name", '/');
```

Important access methods:
- `getInsts()` / `getNets()` / `getBTerms()` - Get object collections [src/odb/include/odb/db.h:689-707]()
- `findInst()` / `findNet()` / `findBTerm()` - Lookup by name using hash tables [src/odb/include/odb/db.h:774-879]()
- `getDefUnits()` / `getDbUnitsPerMicron()` - Unit conversions [src/odb/include/odb/db.h:916-951]()
- `getDieArea()` / `getCoreArea()` - Floorplan boundaries [src/odb/include/odb/db.h:1126-1156]()

Sources: [src/odb/src/db/dbBlock.cpp:158-573](), [src/odb/src/db/dbBlock.h:60-430](), [src/odb/include/odb/db.h:542-1417]()
</old_str>
<new_str>
### dbDatabase

The root container (`dbDatabase`) is created once per application and manages:
- Technology definitions (`dbTech`)
- Cell libraries (`dbLib`)
- The design chip (`dbChip`)
- Global schema versioning

**Internal Structure (`_dbDatabase`):**

```cpp
class _dbDatabase {
    uint32_t magic1_;              // 0x41544845 ("ATHE")
    uint32_t magic2_;              // 0x4E414442 ("NADB")
    uint32_t schema_major_;        // Major schema version
    uint32_t schema_minor_;        // Minor schema version (127 current)
    dbId<_dbChip> chip_;           // Reference to chip
    dbTable<_dbChip, 2>* chip_tbl_;
    dbTable<_dbTech, 2>* tech_tbl_;
    dbTable<_dbLib>* lib_tbl_;
    dbHashTable<_dbChip, 2> chip_hash_;
    bool hierarchy_;               // Hierarchical netlist mode flag
    utl::Logger* logger_;
};
```

Key methods:
- `dbDatabase::create()` - Create database instance [src/odb/src/db/dbDatabase.cpp:280-299]()
- `dbDatabase::read()` / `write()` - Serialize to/from disk [src/odb/src/db/dbDatabase.cpp:389-451]()
- `dbDatabase::getChip()` - Access the design [src/odb/src/db/dbDatabase.cpp:363-367]()
- `isSchema(uint32_t rev)` - Check schema version for compatibility [src/odb/src/db/dbDatabase.h:306]()

Sources: [src/odb/src/db/dbDatabase.cpp:1-451](), [src/odb/src/db/dbDatabase.h:291-345]()

### dbDatabase

The root container (`dbDatabase`) is created once per application and manages:
- Technology definitions (`dbTech`)
- Cell libraries (`dbLib`)
- The design chip (`dbChip`)
- Global schema versioning

Key methods:
- `dbDatabase::create()` - Create database instance [src/odb/src/db/dbDatabase.cpp:280-299]()
- `dbDatabase::read()` / `write()` - Serialize to/from disk [src/odb/src/db/dbDatabase.cpp:389-451]()
- `dbDatabase::getChip()` - Access the design [src/odb/src/db/dbDatabase.cpp:363-367]()
- `dbDatabase::getTech()` - Access technology (deprecated, use chip's tech) [src/odb/src/db/dbDatabase.cpp:369-383]()

Sources: [src/odb/src/db/dbDatabase.cpp:1-451](), [src/odb/src/db/dbDatabase.h:1-336]()

### dbChip

A `dbChip` represents a single design and contains:
- Reference to technology (`dbTech`)
- References to libraries (`dbLib`)
- Top-level block (`dbBlock`)

The chip is created from the database:

```cpp
dbChip* chip = dbChip::create(db, tech);
```

Sources: [src/odb/src/db/dbChip.cpp:1-350](), [src/odb/include/odb/db.h:4950-5000]()

## Object Storage and Access Mechanisms

```mermaid
graph TB
    subgraph "_dbBlock Storage"
        BLOCK["_dbBlock"]
        TABLE["inst_tbl_<br/>dbTable<_dbInst>"]
        HASH["inst_hash_<br/>dbHashTable<_dbInst>"]
    end
    
    subgraph "Table Storage (Array-Based)"
        ARRAY["_objects array"]
        INST1["_dbInst<br/>id=1<br/>name_='u1'<br/>x_=1000<br/>y_=2000"]
        INST2["_dbInst<br/>id=2<br/>name_='u2'<br/>x_=3000<br/>y_=4000"]
        INST3["_dbInst<br/>id=3<br/>name_='u3'<br/>x_=5000<br/>y_=6000"]
    end
    
    subgraph "Hash Table"
        H1["'u1' -> dbId<_dbInst>(1)"]
        H2["'u2' -> dbId<_dbInst>(2)"]
        H3["'u3' -> dbId<_dbInst>(3)"]
    end
    
    subgraph "Public API"
        DBSET["dbSet<dbInst><br/>block->getInsts()"]
        FIND["dbInst*<br/>block->findInst('u2')"]
    end
    
    BLOCK -->|"inst_tbl_"| TABLE
    BLOCK -->|"inst_hash_"| HASH
    
    TABLE -->|"_objects"| ARRAY
    ARRAY --> INST1
    ARRAY --> INST2
    ARRAY --> INST3
    
    HASH --> H1
    HASH --> H2
    HASH --> H3
    
    H2 -.->|"lookup returns id=2"| INST2
    
    DBSET -.->|"iterates"| TABLE
    FIND -.->|"uses"| HASH
```

**Storage and Access Architecture: Tables, Hashes, and Iteration**

The storage mechanism uses three complementary systems:
1. **dbTable** - Contiguous array storage indexed by object ID
2. **dbHashTable** - Fast name-to-ID lookup
3. **dbSet** - Iterator interface for collections

---

## Core Design Objects

```mermaid
graph TB
    BLOCK["dbBlock"]
    
    MASTER["dbMaster<br/>(Cell Definition)"]
    MTERM["dbMTerm<br/>(Master Pin)"]
    
    INST["dbInst<br/>(Cell Instance)"]
    ITERM["dbITerm<br/>(Instance Pin)"]
    
    NET["dbNet<br/>(Signal/Power Net)"]
    BTERM["dbBTerm<br/>(Block Port)"]
    
    WIRE["dbWire<br/>(Routing Geometry)"]
    SWIRE["dbSWire<br/>(Special Routing)"]
    
    BLOCK -->|"contains many"| INST
    BLOCK -->|"contains many"| NET
    BLOCK -->|"contains many"| BTERM
    
    MASTER -->|"defines structure"| INST
    MASTER -->|"has pins"| MTERM
    
    INST -->|"has pins"| ITERM
    ITERM -->|"connects to"| NET
    ITERM -->|"references"| MTERM
    
    BTERM -->|"connects to"| NET
    
    NET -->|"has routing"| WIRE
    NET -->|"has special routing"| SWIRE
    
    style INST fill:#cce5ff
    style NET fill:#ffe1e1
    style BTERM fill:#e1ffe1
    style ITERM fill:#f5e1ff
```

**Core Object Relationships**

### dbMaster (Cell Definition)

A `dbMaster` represents a cell definition from a library (e.g., AND2X1, INVX2, standard cell, macro):
- Name and type (e.g., `CORE`, `BLOCK`, `PAD`)
- Physical dimensions (width, height)
- Pins (`dbMTerm` objects)
- Obstructions and geometries

Masters are read from LEF files and stored in `dbLib`:

```cpp
dbLib* lib = block->getDataBase()->findLib("library_name");
dbMaster* master = lib->findMaster("AND2X1");
```

Key methods:
- `getMTerms()` - Get all pins [src/odb/include/odb/db.h:2644-2650]()
- `getWidth()` / `getHeight()` - Cell dimensions [src/odb/include/odb/db.h:2550-2570]()
- `getType()` - Cell type (CORE, BLOCK, etc.) [src/odb/include/odb/db.h:2472-2490]()

Sources: [src/odb/include/odb/db.h:2421-2863]()

### dbInst (Cell Instance)

A `dbInst` represents a placed or unplaced instance of a `dbMaster`:
- Instance name (unique within block)
- Master cell reference
- Location (x, y coordinates)
- Orientation (`R0`, `MX`, etc.)
- Placement status (`PLACED`, `FIXED`, `UNPLACED`)
- Pins (`dbITerm` objects, one per master pin)

Creation:

```cpp
dbInst* inst = dbInst::create(block, master, "inst_name");
inst->setLocation(x, y);
inst->setPlacementStatus(dbPlacementStatus::PLACED);
```

Key attributes and methods:
- `getName()` - Instance name [src/odb/include/odb/db.h:1784-1790]()
- `getMaster()` - Reference to cell definition [src/odb/include/odb/db.h:1798-1804]()
- `getLocation()` / `setLocation()` - Physical position [src/odb/include/odb/db.h:1854-1877]()
- `getOrientation()` / `setOrientation()` - Rotation/mirroring [src/odb/include/odb/db.h:1879-1909]()
- `getITerms()` - Get all pins [src/odb/include/odb/db.h:1825-1831]()
- `getPlacementStatus()` - PLACED, FIXED, etc. [src/odb/include/odb/db.h:1911-1942]()

Sources: [src/odb/src/db/dbInst.cpp:1-1200](), [src/odb/include/odb/db.h:1772-2127]()

### dbITerm (Instance Pin)

A `dbITerm` represents a pin on an instance (connection point):
- Reference to parent `dbInst`
- Reference to corresponding `dbMTerm` (master pin)
- Connection to `dbNet` (if connected)
- Connectivity flags

ITerms are automatically created when an instance is created (one per master pin). They connect instances to nets:

```cpp
dbITerm* iterm = inst->getITerm(0);  // Get first pin
iterm->connect(net);                 // Connect to net
```

Key methods:
- `getInst()` - Parent instance [src/odb/include/odb/db.h:2080-2086]()
- `getMTerm()` - Master pin definition [src/odb/include/odb/db.h:2088-2094]()
- `getNet()` - Connected net (or NULL) [src/odb/include/odb/db.h:2096-2102]()
- `connect()` / `disconnect()` - Change connectivity [src/odb/include/odb/db.h:2122-2132]()
- `isConnected()` - Check if connected [src/odb/include/odb/db.h:2103-2109]()

Sources: [src/odb/src/db/dbITerm.cpp:1-850](), [src/odb/include/odb/db.h:2039-2163]()

### dbNet (Net)

A `dbNet` represents electrical connectivity:
- Net name (unique within block)
- Signal type (`SIGNAL`, `POWER`, `GROUND`, `CLOCK`)
- Wire type (`ROUTED`, `COVER`, `FIXED`)
- Connected pins (`dbITerm` and `dbBTerm` collections)
- Routing geometry (`dbWire` for regular, `dbSWire` for special)
- Parasitic extraction data (`dbRSeg`, `dbCapNode`, `dbCCSeg`)

Creation:

```cpp
dbNet* net = dbNet::create(block, "net_name");
net->setSigType(dbSigType::SIGNAL);
```

Key methods:
- `getName()` - Net name [src/odb/include/odb/db.h:3182-3188]()
- `getSigType()` / `setSigType()` - Signal type [src/odb/include/odb/db.h:3242-3258]()
- `getITerms()` - Connected instance pins [src/odb/include/odb/db.h:3207-3213]()
- `getBTerms()` - Connected block terminals [src/odb/include/odb/db.h:3215-3221]()
- `getWire()` - Routing geometry [src/odb/include/odb/db.h:3282-3288]()
- `getSWires()` - Special routing [src/odb/include/odb/db.h:3290-3296]()

Sources: [src/odb/src/db/dbNet.cpp:1-2400](), [src/odb/include/odb/db.h:3141-3564]()

### dbBTerm (Block Terminal)

A `dbBTerm` represents a port/terminal on the block (top-level I/O):
- Terminal name
- Signal type and I/O type (`INPUT`, `OUTPUT`, `INOUT`)
- Connection to internal `dbNet`
- Physical pins (`dbBPin` objects with shapes)

Creation:

```cpp
dbBTerm* bterm = dbBTerm::create(net, "port_name");
bterm->setIoType(dbIoType::INPUT);
```

Key methods:
- `getName()` - Terminal name [src/odb/include/odb/db.h:1429-1436]()
- `getNet()` - Connected net [src/odb/include/odb/db.h:1584-1590]()
- `getIoType()` / `setIoType()` - I/O direction [src/odb/include/odb/db.h:1463-1478]()
- `getSigType()` / `setSigType()` - Signal type [src/odb/include/odb/db.h:1451-1461]()
- `getBPins()` - Physical pin shapes [src/odb/include/odb/db.h:1559-1565]()

Sources: [src/odb/src/db/dbBTerm.cpp:1-900](), [src/odb/include/odb/db.h:1425-1688]()

### dbMTerm (Master Pin)

A `dbMTerm` represents a pin definition in a master cell:
- Pin name
- I/O type and signal type
- Physical geometries (`dbMPin` with shapes on layers)

MTerm objects are created when reading LEF and are referenced by `dbITerm` objects.

Sources: [src/odb/include/odb/db.h:2866-3041]()

---

### dbTable - Object Storage

Objects are stored in type-specific tables (`dbTable<T>`):
- Contiguous array-based storage for cache efficiency
- Objects referenced by integer IDs (`dbId<T>`)
- Automatic memory management
- Support for object creation and deletion

**Table Structure:**

```cpp
template<class T, uint32_t page_shift = 12, uint32_t page_cnt_shift = 4>
class dbTable {
    T** _pages;                  // Array of page pointers
    uint32_t _page_mask;         // Mask for page indexing
    uint32_t _offset_mask;       // Mask for offset within page
    uint32_t _top;               // Next available ID
    dbId<T> _free_list;          // Linked list of freed slots
    
    T* getPtr(uint32_t id) {
        uint32_t page = id >> page_shift;
        uint32_t offset = id & _offset_mask;
        return &_pages[page][offset];
    }
};
```

Each block maintains separate tables for each object type:
- `inst_tbl_` - `dbTable<_dbInst>` for instances
- `net_tbl_` - `dbTable<_dbNet>` for nets
- `bterm_tbl_` - `dbTable<_dbBTerm>` for block terminals
- `iterm_tbl_` - `dbTable<_dbITerm, 1024>` for instance terminals (larger page size)
- `module_tbl_` - `dbTable<_dbModule>` for hierarchical modules
- `modinst_tbl_` - `dbTable<_dbModInst>` for module instances

Table operations:

```cpp
// Create new object - allocates from free list or extends table
_dbInst* inst = block->inst_tbl_->create();
uint32_t inst_id = inst->getOID();  // Get object ID

// Access by ID - O(1) lookup via page/offset calculation
_dbInst* inst = block->inst_tbl_->getPtr(inst_id);

// Destroy object - returns to free list
block->inst_tbl_->destroy(inst);
```

Sources: [src/odb/src/db/dbBlock.h:150-430](), [src/odb/src/db/dbTable.hpp:1-500](), [src/odb/src/db/dbCore.h:1-200]()

### dbId - Object References

Objects reference each other using `dbId<T>` typed integer IDs:
- Type-safe object references
- Persistent across serialization
- Invalid ID represented as 0
- Efficient 32-bit storage

**dbId Structure:**

```cpp
template<class T>
class dbId {
    uint32_t _id;  // Object ID (0 means null/invalid)
    
    bool operator==(const dbId<T>& rhs) const { return _id == rhs._id; }
    uint32_t id() const { return _id; }
};
```

**Example from `_dbInst` fields:**

```cpp
class _dbInst {
    char* name_;                    // Instance name
    int x_, y_;                     // Location coordinates
    dbId<_dbInstHdr> inst_hdr_;    // Reference to instance header
    dbId<_dbBox> bbox_;            // Reference to bounding box
    dbId<_dbRegion> region_;       // Reference to region (if assigned)
    dbId<_dbModule> module_;       // Reference to parent module
    uint32_t iterms_;              // Head of ITerms linked list (as ID)
    uint32_t hierarchy_;           // Hierarchical block reference
};
```

**Example from `_dbNet` fields:**

```cpp
class _dbNet {
    char* name_;                    // Net name
    uint32_t iterms_;              // Head of ITerms list
    uint32_t bterms_;              // Head of BTerms list
    dbId<_dbWire> wire_;           // Signal routing wire
    dbId<_dbWire> global_wire_;    // Global net wire
    uint32_t swires_;              // Special wires list
    uint32_t cap_nodes_;           // Capacitance nodes list
    uint32_t r_segs_;              // Resistance segments list
};
```

Sources: [src/odb/include/odb/dbId.h:1-100](), [src/odb/src/db/dbInst.h:1-150](), [src/odb/src/db/dbNet.h:1-200]()

### dbId - Object References

Objects reference each other using `dbId<T>` typed integer IDs:
- Type-safe object references
- Persistent across serialization
- Invalid ID represented as 0
- Efficient 32-bit storage

Example from `_dbInst`:

```cpp
dbId<_dbInstHdr> inst_hdr_;  // Reference to instance header
dbId<_dbBox>     bbox_;      // Reference to bounding box
dbId<_dbNet>     net_;       // Reference to connected net
```

Sources: [src/odb/include/odb/dbId.h:1-100]()

### dbSet - Collection Iteration

Collections of objects are accessed via `dbSet<T>` which provides:
- STL-style iterators (`begin()`, `end()`)
- Range-based for loop support
- Filtering during iteration

Usage patterns:

```cpp
// Iterate over all instances
dbSet<dbInst> insts = block->getInsts();
for (dbInst* inst : insts) {
    // Process instance
}

// Iterate over net's connected pins
dbSet<dbITerm> iterms = net->getITerms();
for (dbITerm* iterm : iterms) {
    // Process pin
}
```

Sources: [src/odb/include/odb/dbSet.h:1-300](), [src/odb/src/db/dbBlock.cpp:689-863]()

### Hash Tables - Name Lookup

Hash tables provide fast name-based lookup:
- `net_hash_` - Nets by name [src/odb/src/db/dbBlock.h:200-205]()
- `inst_hash_` - Instances by name [src/odb/src/db/dbBlock.h:200-205]()
- `bterm_hash_` - Block terminals by name [src/odb/src/db/dbBlock.h:200-205]()

Usage:

```cpp
dbInst* inst = block->findInst("inst_name");
dbNet* net = block->findNet("net_name");
```

Sources: [src/odb/src/db/dbHashTable.hpp:1-500](), [src/odb/src/db/dbBlock.h:200-205]()

---

## API Patterns

### Object Creation

Most objects use static `create()` methods:

```cpp
// Instance creation
dbInst* inst = dbInst::create(block, master, "inst_name");

// Net creation  
dbNet* net = dbNet::create(block, "net_name");

// Block terminal creation
dbBTerm* bterm = dbBTerm::create(net, "port_name");
```

Creation typically:
1. Allocates from appropriate table
2. Initializes fields
3. Updates hash tables/indexes
4. Triggers observer callbacks
5. Records in journal (for undo/redo)

Sources: [src/odb/src/db/dbInst.cpp:580-650](), [src/odb/src/db/dbNet.cpp:1100-1150](), [src/odb/src/db/dbBTerm.cpp:450-520]()

### Object Destruction

Static `destroy()` methods handle cleanup:

```cpp
// Destroy instance
dbInst::destroy(inst);

// Destroy net (disconnects all pins first)
dbNet::destroy(net);

// Destroy from iterator
for (auto itr = nets.begin(); itr != nets.end(); ) {
    if (should_delete) {
        itr = dbNet::destroy(itr);  // Returns next iterator
    } else {
        ++itr;
    }
}
```

Destruction:
1. Disconnects related objects
2. Removes from hash tables
3. Triggers callbacks
4. Frees from table
5. Records in journal

Sources: [src/odb/src/db/dbInst.cpp:700-850](), [src/odb/src/db/dbNet.cpp:1200-1350]()

### Object Queries

**By name (hash lookup):**

```cpp
dbInst* inst = block->findInst("instance_name");
dbNet* net = block->findNet("net_name");
dbBTerm* bterm = block->findBTerm("port_name");
```

**By relationship traversal:**

```cpp
// Instance -> pins
dbSet<dbITerm> pins = inst->getITerms();

// Net -> connected pins
dbSet<dbITerm> inst_pins = net->getITerms();
dbSet<dbBTerm> port_pins = net->getBTerms();

// Pin -> net
dbNet* net = iterm->getNet();

// Instance -> master
dbMaster* master = inst->getMaster();
```

Sources: [src/odb/include/odb/db.h:774-879](), [src/odb/src/db/dbBlock.cpp:850-1100]()

### Iteration Patterns

**Full collection iteration:**

```cpp
// Iterate all instances
for (dbInst* inst : block->getInsts()) {
    std::cout << inst->getName() << "\n";
}

// Iterate all nets
for (dbNet* net : block->getNets()) {
    if (net->getSigType() == dbSigType::SIGNAL) {
        // Process signal net
    }
}
```

**Relationship iteration:**

```cpp
// Iterate instance pins
for (dbITerm* iterm : inst->getITerms()) {
    dbNet* net = iterm->getNet();
    if (net) {
        std::cout << "Pin connected to: " << net->getName() << "\n";
    }
}

// Iterate net connections
for (dbITerm* iterm : net->getITerms()) {
    dbInst* inst = iterm->getInst();
    std::cout << "Connected to inst: " << inst->getName() << "\n";
}
```

Sources: [src/odb/include/odb/dbSet.h:1-300](), [src/odb/src/db/dbBlock.cpp:680-730]()

---

## Object Identity and Lifecycle

### Object IDs and Uniqueness

Each database object has:
- **Internal ID**: Unique within its table (`getId()`)
- **Name**: Unique within parent container for most types
- **Object pointer**: Valid only during application lifetime

```mermaid
graph LR
    PTR["dbInst* (pointer)<br/>0x7f8a4c001000"]
    ID["Object ID<br/>42"]
    NAME["Name<br/>'inst_42'"]
    TABLE["inst_tbl_[42]<br/>Actual object storage"]
    
    PTR -.->|"resolves to"| TABLE
    ID -.->|"indexes into"| TABLE
    NAME -.->|"hash lookup ->"| ID
    
    style TABLE fill:#cce5ff
```

**Object Identity Mechanisms**

**Important**: Object pointers are **not** persistent. Do not store pointers across API calls that might modify the database. Instead, use object IDs or names for stable references.

Sources: [src/odb/include/odb/dbObject.h:1-150](), [src/odb/src/db/dbObject.cpp:1-300]()

### Object Validity

Objects can become invalid if:
1. Explicitly destroyed via `destroy()`
2. Parent container is destroyed
3. Database is cleared

Check validity:

```cpp
if (inst->isValid()) {
    // Safe to use
}
```

Sources: [src/odb/include/odb/dbObject.h:40-80]()

### Observer Pattern

Register callbacks for database changes:

```cpp
class MyObserver : public dbBlockCallBackObj {
    void inDbInstCreate(dbInst* inst) override {
        // Called when instance created
    }
    
    void inDbInstDestroy(dbInst* inst) override {
        // Called before instance destroyed
    }
    
    void inDbNetCreate(dbNet* net) override {
        // Called when net created
    }
};

MyObserver* observer = new MyObserver();
block->addCallBack(observer);
```

Available callbacks:
- `inDbInstCreate` / `inDbInstDestroy`
- `inDbNetCreate` / `inDbNetDestroy`
- `inDbITermConnect` / `inDbITermDisconnect`
- Many others for different object types and actions

Sources: [src/odb/include/odb/dbBlockCallBackObj.h:1-200](), [src/odb/src/db/dbBlock.cpp:496-543]()

---

## Connectivity Representation

```mermaid
graph TB
    NET["dbNet: 'data_bus[0]'"]
    
    ITERM1["dbITerm<br/>inst1/Y"]
    ITERM2["dbITerm<br/>inst2/A"]
    ITERM3["dbITerm<br/>inst3/B"]
    BTERM["dbBTerm<br/>port: data_in[0]"]
    
    INST1["dbInst: 'inst1'<br/>AND2X1"]
    INST2["dbInst: 'inst2'<br/>BUFX2"]
    INST3["dbInst: 'inst3'<br/>INVX1"]
    
    MTERM1["dbMTerm: 'Y'<br/>(in master AND2X1)"]
    MTERM2["dbMTerm: 'A'<br/>(in master BUFX2)"]
    MTERM3["dbMTerm: 'B'<br/>(in master INVX1)"]
    
    NET -->|"connected pins"| ITERM1
    NET -->|"connected pins"| ITERM2
    NET -->|"connected pins"| ITERM3
    NET -->|"connected port"| BTERM
    
    ITERM1 -->|"on instance"| INST1
    ITERM2 -->|"on instance"| INST2
    ITERM3 -->|"on instance"| INST3
    
    ITERM1 -.->|"references"| MTERM1
    ITERM2 -.->|"references"| MTERM2
    ITERM3 -.->|"references"| MTERM3
    
    INST1 -.->|"instance of"| MTERM1
    INST2 -.->|"instance of"| MTERM2
    INST3 -.->|"instance of"| MTERM3
    
    style NET fill:#ffe1e1
    style ITERM1 fill:#e1ffe1
    style ITERM2 fill:#e1ffe1
    style ITERM3 fill:#e1ffe1
    style BTERM fill:#f5e1ff
```

**Net Connectivity Model**

### Pin Connectivity

Connectivity is established through `dbNet`:

```cpp
// Connect instance pin to net
iterm->connect(net);

// Or equivalently
net->connect(iterm);

// Disconnect
iterm->disconnect();

// Query connectivity
dbNet* net = iterm->getNet();
if (net) {
    std::cout << "Connected to: " << net->getName() << "\n";
}
```

### Net Traversal

Find all connections on a net:

```cpp
// Get all instance pins
dbSet<dbITerm> iterms = net->getITerms();
for (dbITerm* iterm : iterms) {
    dbInst* inst = iterm->getInst();
    dbMTerm* mterm = iterm->getMTerm();
    std::cout << inst->getName() << "/" << mterm->getName() << "\n";
}

// Get all port pins
dbSet<dbBTerm> bterms = net->getBTerms();
for (dbBTerm* bterm : bterms) {
    std::cout << "Port: " << bterm->getName() << "\n";
}
```

### Special Nets

Power and ground nets are handled specially:
- `net->setSigType(dbSigType::POWER)` or `dbSigType::GROUND`
- `net->setSpecial(true)` for special routing

Query:

```cpp
if (net->getSigType() == dbSigType::POWER) {
    // Power net
}
if (net->isSpecial()) {
    // Has special routing
}
```

Sources: [src/odb/src/db/dbNet.cpp:680-850](), [src/odb/src/db/dbITerm.cpp:300-450](), [src/odb/include/odb/db.h:3182-3300]()

---

## Summary of Key Classes

| Class | Purpose | Created From | Key Methods |
|-------|---------|--------------|-------------|
| `dbDatabase` | Root container | `dbDatabase::create()` | `getChip()`, `read()`, `write()` |
| `dbChip` | Design container | `dbChip::create(db, tech)` | `getBlock()`, `getTech()` |
| `dbBlock` | Design data container | `dbBlock::create(chip, name)` | `getInsts()`, `getNets()`, `findInst()` |
| `dbMaster` | Cell definition | LEF reader | `getMTerms()`, `getWidth()`, `getHeight()` |
| `dbInst` | Cell instance | `dbInst::create(block, master, name)` | `getLocation()`, `setLocation()`, `getITerms()` |
| `dbNet` | Electrical net | `dbNet::create(block, name)` | `getITerms()`, `getBTerms()`, `getSigType()` |
| `dbITerm` | Instance pin | Auto-created with `dbInst` | `getInst()`, `getNet()`, `connect()` |
| `dbBTerm` | Block port | `dbBTerm::create(net, name)` | `getNet()`, `getIoType()`, `getBPins()` |
| `dbMTerm` | Master pin definition | LEF reader | `getName()`, `getIoType()`, `getMPins()` |

Sources: [src/odb/include/odb/db.h:1-5000]()

---

## Database Units and Conversions

OpenDB uses integer coordinates internally (Database Units, DBU):

```cpp
// Get conversion factor
int dbu_per_micron = block->getDbUnitsPerMicron();  // e.g., 1000 or 2000

// Convert DBU to microns
double microns = block->dbuToMicrons(dbu_value);

// Convert microns to DBU
int dbu = block->micronsToDbu(micron_value);

// DEF units (for DEF file I/O)
int def_units = block->getDefUnits();  // e.g., 100 or 1000
```

All coordinates (instance locations, box coordinates, etc.) are in DBU.

Sources: [src/odb/include/odb/db.h:916-951](), [src/odb/src/db/dbBlock.cpp:1600-1700]()

---

## Integration with OpenSTA

The `dbNetwork` class (see [Static Timing Analysis Integration](#3.1)) bridges OpenDB objects to OpenSTA's network API:

```cpp
// Convert db objects to sta objects
Instance* sta_inst = db_network->dbToSta(db_inst);
Net* sta_net = db_network->dbToSta(db_net);
Pin* sta_pin = db_network->dbToSta(db_iterm);

// Convert sta objects to db objects
dbInst* db_inst = db_network->staToDb(sta_inst);
dbNet* db_net = db_network->staToDb(sta_net);
```

This allows timing-driven tools to work with both representations seamlessly.

Sources: [src/dbSta/include/db_sta/dbNetwork.hh:60-476](), [src/dbSta/src/dbNetwork.cc:1-2600]()

---

# Page: Hierarchical Design Support

# Hierarchical Design Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)

</details>



## Purpose and Scope

This document describes OpenDB's hierarchical design representation system, which enables the database to model Verilog-style module hierarchies. The hierarchical system allows OpenROAD to preserve the original design structure with modules, module instances, and hierarchical ports/nets, while maintaining a flattened physical representation for implementation tools.

For information about the flat database schema (dbInst, dbNet, dbBTerm, dbITerm), see [2.1](#2.1). For Static Timing Analysis integration with hierarchical designs, see [3.1](#3.1).

## Overview

OpenDB supports two parallel representations of a design:

1. **Flat Representation**: Physical instances (`dbInst`), nets (`dbNet`), and pins (`dbITerm`, `dbBTerm`) used by place-and-route tools
2. **Hierarchical Representation**: Modules (`dbModule`), module instances (`dbModInst`), hierarchical nets (`dbModNet`), and hierarchical pins (`dbModITerm`, `dbModBTerm`) that mirror the original Verilog hierarchy

The hierarchical system enables:
- Preservation of logical design structure from Verilog input
- Hierarchical timing analysis and optimization
- Module-level design manipulation and reuse
- Correspondence between logical and physical representations

**Sources**: [src/odb/include/odb/db.h:699-708](), [src/dbSta/src/dbNetwork.cc:1-85](), [src/odb/src/db/dbBlock.cpp:562-564]()

## Core Hierarchical Objects

### Object Type Mapping

The hierarchical system provides counterparts to flat design objects:

| Flat Object | Hierarchical Object | Purpose |
|-------------|---------------------|---------|
| `dbInst` | `dbModInst` | Instance of a module (not a leaf cell) |
| `dbBTerm` | `dbModBTerm` | Port/terminal on a module definition |
| `dbITerm` | `dbModITerm` | Pin on a module instance |
| `dbNet` | `dbModNet` | Net within a module's scope |
| N/A | `dbModule` | Module definition (like a Verilog module) |

**Sources**: [src/odb/include/odb/db.h:142-146](), [src/odb/src/db/dbBlock.h:1-580]()

### Hierarchical Class Relationships

```mermaid
classDiagram
    class dbBlock {
        +getTopModule() dbModule
        +getModules() dbSet~dbModule~
        +getModInsts() dbSet~dbModInst~
        +getModNets() dbSet~dbModNet~
        +findModule(name) dbModule
    }
    
    class dbModule {
        +getName() string
        +getModInst() dbModInst
        +getParentModule() dbModule
        +getInsts() dbSet~dbInst~
        +getModInsts() dbSet~dbModInst~
        +getModNets() dbSet~dbModNet~
        +getPorts() dbSet~dbModBTerm~
        +addInst(dbInst)
    }
    
    class dbModInst {
        +getName() string
        +getParent() dbModule
        +getMaster() dbModule
        +getModITerms() dbSet~dbModITerm~
    }
    
    class dbModBTerm {
        +getName() string
        +getParent() dbModule
        +getIoType() dbIoType
        +getSigType() dbSigType
        +getModNet() dbModNet
    }
    
    class dbModITerm {
        +getName() string
        +getModInst() dbModInst
        +getModBTerm() dbModBTerm
        +getModNet() dbModNet
    }
    
    class dbModNet {
        +getName() string
        +getParent() dbModule
        +getModITerms() dbSet~dbModITerm~
        +getModBTerms() dbSet~dbModBTerm~
        +getITerms() dbSet~dbITerm~
        +getBTerms() dbSet~dbBTerm~
    }
    
    dbBlock "1" --> "1" dbModule : top_module_
    dbBlock "1" --> "*" dbModule : owns
    dbModule "1" --> "*" dbModInst : contains
    dbModule "1" --> "*" dbInst : contains
    dbModule "1" --> "*" dbModNet : contains
    dbModule "1" --> "*" dbModBTerm : has ports
    dbModInst "*" --> "1" dbModule : master_
    dbModInst "1" --> "*" dbModITerm : has pins
    dbModITerm "*" --> "1" dbModBTerm : references
    dbModITerm "*" --> "0..1" dbModNet : connects to
    dbModBTerm "*" --> "0..1" dbModNet : connects to
    dbModNet "*" --> "*" dbITerm : can connect flat pins
```

**Sources**: [src/odb/src/db/dbModule.cpp:1-720](), [src/odb/src/db/dbModInst.cpp:1-540](), [src/odb/src/db/dbModNet.cpp:1-615](), [src/odb/src/db/dbModBTerm.cpp:1-465](), [src/odb/src/db/dbModITerm.cpp:1-410]()

## Hierarchical vs Flat Design Representation

### Design Structure

Every `dbBlock` contains both representations:

```mermaid
graph TB
    subgraph "Hierarchical View"
        TopMod["dbModule (top)"]
        ModInst1["dbModInst (submod1)"]
        ModInst2["dbModInst (submod2)"]
        SubMod1["dbModule (MOD_A)"]
        SubMod2["dbModule (MOD_B)"]
        ModNet["dbModNet"]
        
        TopMod -->|contains| ModInst1
        TopMod -->|contains| ModInst2
        ModInst1 -->|instantiates| SubMod1
        ModInst2 -->|instantiates| SubMod2
        TopMod -->|contains| ModNet
    end
    
    subgraph "Flat View"
        FlatInst1["dbInst (leaf1)"]
        FlatInst2["dbInst (leaf2)"]
        FlatInst3["dbInst (leaf3)"]
        FlatNet["dbNet"]
        
        FlatNet -->|connects| FlatInst1
        FlatNet -->|connects| FlatInst2
        FlatNet -->|connects| FlatInst3
    end
    
    subgraph "Mixed Connectivity"
        ModNet -.->|findRelatedNet| FlatNet
        SubMod1 -->|contains| FlatInst1
        SubMod2 -->|contains| FlatInst2
        TopMod -->|contains| FlatInst3
    end
```

**Sources**: [src/odb/src/db/dbBlock.cpp:562-573](), [src/dbSta/src/dbNetwork.cc:364-441]()

### Hierarchy Flags and Schema

The database tracks hierarchical support through flags:

```mermaid
graph LR
    dbDatabase -->|hierarchy_ flag| EnabledCheck["hasHierarchy()"]
    EnabledCheck -->|true| HierMode["Hierarchical Mode<br/>Use dbModule/dbModInst"]
    EnabledCheck -->|false| FlatMode["Flat Mode<br/>Use only dbInst/dbNet"]
    
    Schema["Schema Version<br/>kSchemaUpdateHierarchy = 81"] -.->|added hierarchy| HierObjects["dbModInst<br/>dbModNet<br/>dbModBTerm<br/>dbModITerm"]
```

**Sources**: [src/odb/src/db/dbDatabase.h:199-200](), [src/odb/src/db/dbDatabase.h:64-65](), [src/dbSta/src/dbNetwork.cc:400-402]()

## Module Hierarchy Structure

### Top Module and Module Tree

Every `dbBlock` has a top module that represents the design's root:

```mermaid
graph TB
    Block["dbBlock"]
    TopModule["dbModule (top)<br/>created automatically"]
    
    Block -->|top_module_| TopModule
    Block -->|getTopModule| TopModule
    
    TopModule -->|modinsts_| MI1["dbModInst<br/>(child_module_1)"]
    TopModule -->|modinsts_| MI2["dbModInst<br/>(child_module_2)"]
    TopModule -->|insts_| I1["dbInst<br/>(leaf_cell_1)"]
    TopModule -->|insts_| I2["dbInst<br/>(leaf_cell_2)"]
    
    MI1 -->|master_| M1["dbModule<br/>(MODULE_A)"]
    MI2 -->|master_| M2["dbModule<br/>(MODULE_B)"]
    
    M1 -->|modinsts_| MI3["dbModInst"]
    M1 -->|insts_| I3["dbInst"]
    M2 -->|insts_| I4["dbInst"]
    M2 -->|insts_| I5["dbInst"]
```

**Sources**: [src/odb/src/db/dbBlock.cpp:562-564](), [src/odb/include/odb/db.h:617-619](), [src/odb/src/db/dbModule.cpp:173-179]()

### Module Instance Creation and Master Relationship

A `dbModInst` represents an instance of a module within a parent module:

```mermaid
sequenceDiagram
    participant User
    participant ParentMod as dbModule (parent)
    participant ModInst as dbModInst
    participant MasterMod as dbModule (master)
    participant Block as dbBlock
    
    User->>Block: dbModInst::create(parent, master, name)
    Block->>ParentMod: Check if name unique
    Block->>MasterMod: Check master not already instantiated
    Block->>ModInst: Create new _dbModInst
    ModInst->>ModInst: Set parent_ = parent OID
    ModInst->>ModInst: Set master_ = master OID
    ParentMod->>ParentMod: Add to modinsts_ list
    MasterMod->>MasterMod: Set mod_inst_ = modinst OID
    ParentMod->>ParentMod: Add to modinst_hash_
```

**Sources**: [src/odb/src/db/dbModInst.cpp:192-243](), [src/odb/src/db/dbModule.cpp:1-720]()

## Hierarchical Ports and Pins

### Module Ports (dbModBTerm)

Module ports define the interface of a module, similar to Verilog module ports:

```mermaid
graph LR
    Module["dbModule<br/>(MODULE_A)"]
    
    Module -->|modbterms_| Port1["dbModBTerm<br/>(clk, INPUT)"]
    Module -->|modbterms_| Port2["dbModBTerm<br/>(data_in, INPUT)"]
    Module -->|modbterms_| Port3["dbModBTerm<br/>(data_out, OUTPUT)"]
    
    Port1 -->|modnet_| Net1["dbModNet<br/>(clk_net)"]
    Port2 -->|modnet_| Net2["dbModNet<br/>(data_net)"]
    Port3 -->|modnet_| Net2
    
    subgraph "Bus Ports"
        BusPort["dbBusPort<br/>(bus[7:0])"]
        BusPort -->|members| Port4["dbModBTerm<br/>(bus[0])"]
        BusPort -->|members| Port5["dbModBTerm<br/>(bus[1])"]
        BusPort -->|members| PortN["dbModBTerm<br/>(bus[7])"]
    end
    
    Module -->|modbterms_| BusPort
```

**Sources**: [src/odb/src/db/dbModBTerm.cpp:1-465](), [src/odb/include/odb/db.h:142](), [src/odb/src/db/dbBusPort.cpp:1-280]()

### Module Instance Pins (dbModITerm)

When a module is instantiated, `dbModITerm` objects are created to represent pins on the instance:

```mermaid
graph TB
    ModInst["dbModInst<br/>(inst_u1)"]
    Master["dbModule<br/>(MODULE_A)"]
    
    ModInst -->|master_| Master
    ModInst -->|moditerms_| MIT1["dbModITerm<br/>(inst_u1/clk)"]
    ModInst -->|moditerms_| MIT2["dbModITerm<br/>(inst_u1/data_in)"]
    ModInst -->|moditerms_| MIT3["dbModITerm<br/>(inst_u1/data_out)"]
    
    Master -->|modbterms_| MBT1["dbModBTerm<br/>(clk)"]
    Master -->|modbterms_| MBT2["dbModBTerm<br/>(data_in)"]
    Master -->|modbterms_| MBT3["dbModBTerm<br/>(data_out)"]
    
    MIT1 -.->|modbterm_| MBT1
    MIT2 -.->|modbterm_| MBT2
    MIT3 -.->|modbterm_| MBT3
    
    MIT1 -->|modnet_| Net1["dbModNet<br/>(parent_clk)"]
    MIT2 -->|modnet_| Net2["dbModNet<br/>(parent_data)"]
    MIT3 -->|modnet_| Net2
```

**Sources**: [src/odb/src/db/dbModITerm.cpp:1-410](), [src/odb/src/db/dbModInst.cpp:256-296]()

## Hierarchical Nets

### dbModNet Structure

`dbModNet` represents a net within a module's scope and can connect both hierarchical and flat pins:

```mermaid
graph TB
    Module["dbModule"]
    ModNet["dbModNet<br/>(internal_net)"]
    
    Module -->|modnets_| ModNet
    
    ModNet -->|moditerms_| MIT1["dbModITerm<br/>(submod1/out)"]
    ModNet -->|moditerms_| MIT2["dbModITerm<br/>(submod2/in)"]
    ModNet -->|modbterms_| MBT1["dbModBTerm<br/>(port_a)"]
    
    ModNet -->|iterms_| IT1["dbITerm<br/>(leaf_inst1/pin)"]
    ModNet -->|iterms_| IT2["dbITerm<br/>(leaf_inst2/pin)"]
    ModNet -->|bterms_| BT1["dbBTerm<br/>(top_port)"]
    
    ModNet -.->|findRelatedNet| FlatNet["dbNet<br/>(flattened_net)"]
    
    subgraph "Flat Connections"
        FlatNet -->|iterms_| IT1
        FlatNet -->|iterms_| IT2
        FlatNet -->|bterms_| BT1
    end
```

**Sources**: [src/odb/src/db/dbModNet.cpp:200-435](), [src/odb/src/db/dbModNet.cpp:142-198](), [src/dbSta/src/dbNetwork.cc:584-625]()

### Hierarchical to Flat Net Association

The system maintains a relationship between hierarchical and flat nets through `findRelatedNet()`:

```mermaid
flowchart LR
    ModNet["dbModNet<br/>(hierarchical)"]
    FlatNet["dbNet<br/>(flat representation)"]
    
    ModNet -->|findRelatedNet| FlatNet
    
    subgraph "Consistency Rules"
        ModNet -.->|"must have same<br/>flat connections"| FlatNet
        ModNet -.->|"can exist without"| NoFlat["No dbNet<br/>(purely hierarchical)"]
        FlatNet -.->|"can exist without"| NoHier["No dbModNet<br/>(purely flat)"]
    end
```

**Sources**: [src/odb/src/db/dbModNet.cpp:437-452](), [src/dbSta/src/dbNetwork.cc:396-430]()

## Database Schema Details

### Storage Tables in dbBlock

The hierarchical objects are stored in dedicated tables within `_dbBlock`:

| Table Name | Object Type | Purpose |
|------------|-------------|---------|
| `module_tbl_` | `_dbModule` | Module definitions |
| `modinst_tbl_` | `_dbModInst` | Module instances |
| `modnet_tbl_` | `_dbModNet` | Hierarchical nets |
| `modbterm_tbl_` | `_dbModBTerm` | Module port definitions |
| `moditerm_tbl_` | `_dbModITerm` | Module instance pins |
| `busport_tbl_` | `_dbBusPort` | Bus port containers |

**Sources**: [src/odb/src/db/dbBlock.h:201-217](), [src/odb/src/db/dbBlock.cpp:201-217]()

### Hash Tables for Fast Lookup

Each module maintains hash tables for efficient name-based lookup:

```mermaid
graph TB
    Module["_dbModule"]
    
    Module -->|dbinst_hash_| InstHash["Hash: name -> dbInst"]
    Module -->|modinst_hash_| ModInstHash["Hash: name -> dbModInst"]
    Module -->|modnet_hash_| NetHash["Hash: name -> dbModNet"]
    Module -->|modbterm_hash_| PortHash["Hash: name -> dbModBTerm"]
    
    InstHash -.->|"findInst(name)"| Inst["dbInst"]
    ModInstHash -.->|"findModInst(name)"| ModInst["dbModInst"]
    NetHash -.->|"findModNet(name)"| ModNet["dbModNet"]
    PortHash -.->|"findModBTerm(name)"| Port["dbModBTerm"]
```

**Sources**: [src/odb/src/db/dbModule.h:1-290](), [src/odb/src/db/dbModule.cpp:242-247](), [src/odb/src/db/dbModule.cpp:408-430]()

### Linked List Structure

Hierarchical objects use doubly-linked lists for parent-child relationships:

```mermaid
graph LR
    subgraph "Module's ModInst List"
        Module["_dbModule<br/>modinsts_ = OID(MI1)"]
        MI1["_dbModInst<br/>module_next_ = OID(MI2)<br/>module_prev_ = 0"]
        MI2["_dbModInst<br/>module_next_ = OID(MI3)<br/>module_prev_ = OID(MI1)"]
        MI3["_dbModInst<br/>module_next_ = 0<br/>module_prev_ = OID(MI2)"]
        
        Module --> MI1
        MI1 --> MI2
        MI2 --> MI3
    end
    
    subgraph "ModNet's ModITerm List"
        ModNet["_dbModNet<br/>moditerms_ = OID(MIT1)"]
        MIT1["_dbModITerm<br/>modnet_next_ = OID(MIT2)"]
        MIT2["_dbModITerm<br/>modnet_next_ = 0"]
        
        ModNet --> MIT1
        MIT1 --> MIT2
    end
```

**Sources**: [src/odb/src/db/dbModule.cpp:244-260](), [src/odb/src/db/dbModNet.cpp:270-342]()

## Static Timing Analysis Integration

### dbNetwork Hierarchical Support

The `dbNetwork` class provides a unified interface for both flat and hierarchical designs:

```mermaid
graph TB
    dbNetwork["dbNetwork<br/>(STA interface)"]
    
    dbNetwork -->|hasHierarchy| HierCheck{"hierarchy_<br/>flag set?"}
    
    HierCheck -->|true| HierOps["Hierarchical Operations<br/>- dbModule as Cell<br/>- dbModInst as Instance<br/>- dbModITerm as Pin"]
    HierCheck -->|false| FlatOps["Flat Operations<br/>- dbMaster as Cell<br/>- dbInst as Instance<br/>- dbITerm as Pin"]
    
    subgraph "Type Conversions"
        staToDb["staToDb(Pin)"]
        dbToSta["dbToSta(dbObject)"]
        
        staToDb -->|resolve| PinTypes["dbITerm<br/>dbBTerm<br/>dbModITerm"]
        dbToSta -->|create| STAPin["Pin*"]
    end
    
    dbNetwork -.-> staToDb
    dbNetwork -.-> dbToSta
```

**Sources**: [src/dbSta/src/dbNetwork.cc:689-722](), [src/dbSta/include/db_sta/dbNetwork.hh:399-402](), [src/dbSta/src/dbNetwork.cc:1088-1093]()

### Hierarchical Net Traversal

Network traversal handles both hierarchical and flat connections:

```mermaid
sequenceDiagram
    participant User
    participant dbNetwork
    participant ModNet as dbModNet
    participant FlatNet as dbNet
    participant Iterator as NetPinIterator
    
    User->>dbNetwork: pinIterator(net)
    dbNetwork->>dbNetwork: staToDb(net)
    
    alt Hierarchical Net
        dbNetwork->>ModNet: Create iterator
        ModNet->>Iterator: Include moditerms_
        ModNet->>Iterator: Include iterms_
    else Flat Net
        dbNetwork->>FlatNet: Create iterator
        FlatNet->>Iterator: Include iterms_
    end
    
    Iterator-->>User: Return iterator
    
    loop For each pin
        User->>Iterator: next()
        Iterator-->>User: Pin* (dbITerm or dbModITerm)
    end
```

**Sources**: [src/dbSta/src/dbNetwork.cc:584-625](), [src/dbSta/src/dbNetwork.cc:568-583]()

## Verilog Reading and Hierarchy Creation

### Verilog to Hierarchy Mapping

The `dbReadVerilog` system creates hierarchical structures from Verilog netlists:

```mermaid
flowchart TB
    VerilogFile["Verilog File<br/>module definitions"]
    
    VerilogFile -->|parse| VerilogReader["VerilogReader<br/>(STA)"]
    VerilogReader -->|linkNetwork| ConcreteCell["ConcreteCell<br/>(STA representation)"]
    
    ConcreteCell -->|Verilog2db| Process["Processing"]
    
    Process -->|for each module| CreateMod["dbModule::create<br/>(block, name)"]
    Process -->|for each instance| CreateModInst["dbModInst::create<br/>(parent, master, name)"]
    Process -->|for each port| CreatePort["dbModBTerm::create<br/>(module, name)"]
    Process -->|for each net| CreateNet["dbModNet::create<br/>(module, name)"]
    
    CreateMod --> dbModule
    CreateModInst --> dbModInst
    CreatePort --> dbModBTerm
    CreateNet --> dbModNet
    
    subgraph "Leaf Instances"
        Process -->|for leaf cells| CreateInst["dbInst::create<br/>(block, master, name)"]
        CreateInst --> dbInst
        dbModule -->|addInst| dbInst
    end
```

**Sources**: [src/dbSta/src/dbReadVerilog.cc:196-218](), [src/dbSta/src/dbReadVerilog.cc:268-282](), [src/dbSta/src/dbReadVerilog.cc:151-174]()

### Module Hierarchy Construction

During Verilog reading, the hierarchy is built recursively:

```mermaid
sequenceDiagram
    participant V2db as Verilog2db
    participant Block as dbBlock
    participant ParentMod as dbModule (parent)
    participant ChildMod as dbModule (child)
    participant ModInst as dbModInst
    
    V2db->>V2db: makeDbModule(topInstance)
    V2db->>Block: getTopModule()
    Block-->>V2db: topModule
    
    V2db->>V2db: makeChildInsts(topInstance)
    
    loop For each child instance
        alt Hierarchical module
            V2db->>ChildMod: dbModule::create(block, name)
            V2db->>ModInst: dbModInst::create(parent, child, name)
            V2db->>V2db: makeModBTerms(child)
            V2db->>V2db: makeModITerms(modInst)
            V2db->>V2db: Recurse: makeChildInsts(childInst)
        else Leaf cell
            V2db->>Block: dbInst::create(block, master, name)
            V2db->>ParentMod: addInst(inst)
        end
    end
    
    V2db->>V2db: makeModNets(topInstance)
```

**Sources**: [src/dbSta/src/dbReadVerilog.cc:273-281](), [src/dbSta/src/dbReadVerilog.cc:325-438](), [src/dbSta/src/dbReadVerilog.cc:151-169]()

## Hierarchical Design Operations

### Adding/Removing Instances from Modules

Instances can be moved between modules or assigned to modules:

```mermaid
flowchart TB
    Inst["dbInst<br/>(leaf instance)"]
    OldMod["dbModule<br/>(old parent)"]
    NewMod["dbModule<br/>(new parent)"]
    
    Start["addInst(inst)"] --> CheckPhys{"inst is<br/>physical_only?"}
    CheckPhys -->|Yes & !isTop| Error["Error:<br/>Physical instances<br/>only in top"]
    CheckPhys -->|No| CheckExist{"inst already<br/>in this module?"}
    
    CheckExist -->|Yes| Return["Return"]
    CheckExist -->|No| CheckOld{"inst in<br/>other module?"}
    
    CheckOld -->|Yes| RemoveOld["OldMod->removeInst(inst)"]
    CheckOld -->|No| SetModule["inst->module_ = newMod OID"]
    
    RemoveOld --> SetModule
    SetModule --> AddHash["Add to dbinst_hash_"]
    AddHash --> LinkList["Link into insts_ list"]
    LinkList --> Done["Done"]
```

**Sources**: [src/odb/src/db/dbModule.cpp:210-260](), [src/odb/src/db/dbModule.cpp:262-291]()

### Net Connection in Hierarchical Context

Connecting pins in hierarchical designs requires handling both flat and hierarchical nets:

```mermaid
sequenceDiagram
    participant Tool
    participant dbNetwork
    participant Pin as dbITerm/dbModITerm
    participant FlatNet as dbNet
    participant HierNet as dbModNet
    
    Tool->>dbNetwork: connectPin(pin, net)
    
    alt Hierarchical Mode
        dbNetwork->>dbNetwork: staToDb(pin) -> dbITerm/dbModITerm
        dbNetwork->>dbNetwork: staToDb(net) -> dbNet/dbModNet
        
        alt Pin is dbModITerm
            dbNetwork->>HierNet: connect(moditerm)
            HierNet->>HierNet: Add to moditerms_ list
        else Pin is dbITerm
            dbNetwork->>FlatNet: connect(iterm)
            dbNetwork->>HierNet: connect(iterm) if exists
        end
    else Flat Mode
        dbNetwork->>FlatNet: connect(iterm)
    end
```

**Sources**: [src/dbSta/src/dbNetwork.cc:1742-1843](), [src/odb/src/db/dbModNet.cpp:270-342]()

### Module Swapping

Replacing a module master on an instance:

```mermaid
flowchart TB
    Start["replaceHierModule<br/>(modInst, newMaster)"] --> CheckValid{"newMaster<br/>not instantiated?"}
    
    CheckValid -->|No| Error1["Error:<br/>Master already used"]
    CheckValid -->|Yes| SaveOld["Save oldMaster"]
    
    SaveOld --> RemovePins["Disconnect all<br/>dbModITerms"]
    RemovePins --> ClearOld["oldMaster->mod_inst_ = 0"]
    ClearOld --> SetNew["modInst->master_ = newMaster"]
    SetNew --> MarkNew["newMaster->mod_inst_ = modInst"]
    MarkNew --> CreatePins["Create new dbModITerms<br/>from newMaster ports"]
    CreatePins --> Reconnect["Reconnect matching pins<br/>by name"]
    Reconnect --> Done["Done"]
```

**Sources**: [src/dbSta/src/dbNetwork.cc:2094-2125](), [src/odb/src/db/dbModInst.cpp:308-396]()

## Object Identifiers and Type Discrimination

### Unique ID Generation

The hierarchical system uses tagged object IDs to distinguish between different types:

```mermaid
graph TB
    subgraph "ObjectId Structure"
        OID["ObjectId (32-bit)"]
        OID -->|"bits [31:4]"| DBId["Database ID<br/>(from dbObject)"]
        OID -->|"bits [3:0]"| Tag["Type Tag"]
    end
    
    subgraph "Type Tags"
        Tag --> T0["0x0: DBITERM_ID"]
        Tag --> T1["0x1: DBBTERM_ID"]
        Tag --> T2["0x2: DBINST_ID"]
        Tag --> T3["0x3: DBNET_ID"]
        Tag --> T4["0x4: DBMODITERM_ID"]
        Tag --> T5["0x5: DBMODBTERM_ID"]
        Tag --> T6["0x6: DBMODINST_ID"]
        Tag --> T7["0x7: DBMODNET_ID"]
        Tag --> T8["0x8: DBMODULE_ID"]
    end
```

**Sources**: [src/dbSta/include/db_sta/dbNetwork.hh:464-475](), [src/dbSta/src/dbNetwork.cc:198-243]()

### Pointer Tagging for Pins

The STA interface uses pointer tagging to distinguish pin types without type queries:

```mermaid
flowchart LR
    PinPtr["Pin*<br/>(void* with tag)"]
    
    PinPtr -->|"tag = 0b001"| ITermPtr["dbITerm*"]
    PinPtr -->|"tag = 0b010"| BTermPtr["dbBTerm*"]
    PinPtr -->|"tag = 0b011"| ModITermPtr["dbModITerm*"]
    
    subgraph "Tag Extraction"
        GetTag["ptr & 0b111"]
        GetPtr["ptr & ~0b111"]
    end
    
    ITermPtr -.-> GetTag
    ITermPtr -.-> GetPtr
```

**Sources**: [src/dbSta/src/dbNetwork.cc:250-259](), [src/dbSta/src/dbNetwork.cc:130-179]()

## Implementation Details

### Schema Version Support

Hierarchical features were added in schema version 81 (`kSchemaUpdateHierarchy`):

```mermaid
flowchart TB
    ReadDB["Read .odb file"] --> CheckSchema{"schema_minor_<br/>>= 81?"}
    
    CheckSchema -->|Yes| ReadHier["Read hierarchical fields:<br/>- moditerms_<br/>- modnets_<br/>- modbterms_"]
    CheckSchema -->|No| SkipHier["Skip hierarchical fields<br/>(backward compatibility)"]
    
    ReadHier --> LoadComplete["Database loaded<br/>with hierarchy"]
    SkipHier --> LoadComplete
```

**Sources**: [src/odb/src/db/dbDatabase.h:199-200](), [src/odb/src/db/dbModule.cpp:92-105](), [src/odb/src/db/dbModInst.cpp:97-112]()

### Iterator Implementation

Hierarchical objects use custom iterators for traversal:

| Iterator Class | Purpose |
|----------------|---------|
| `dbModuleModInstItr` | Iterate over `dbModInst` objects in a module |
| `dbModuleModNetItr` | Iterate over `dbModNet` objects in a module |
| `dbModuleModBTermItr` | Iterate over `dbModBTerm` ports in a module |
| `dbModuleInstItr` | Iterate over flat `dbInst` objects in a module |

**Sources**: [src/odb/src/db/dbBlock.cpp:371-384](), [src/odb/src/db/dbModule.h:273-290]()

### Journal Support

The hierarchical system supports undo/redo through the journal mechanism:

```mermaid
sequenceDiagram
    participant User
    participant API as dbModInst::create
    participant Journal as dbJournal
    participant Block as _dbBlock
    
    User->>API: create(parent, master, name)
    API->>Block: Check if journal enabled
    
    alt Journal Enabled
        Block->>Journal: beginAction(kCreateObject)
        Block->>Journal: pushParam(dbModInstObj)
        Block->>Journal: pushParam(name)
        Block->>Journal: pushParam(modinst->getId())
        Block->>Journal: pushParam(parent->getId())
        Block->>Journal: pushParam(master->getId())
        Block->>Journal: endAction()
    end
    
    API->>Block: Create _dbModInst
    API-->>User: Return dbModInst*
    
    Note over User,Block: On undo, journal replays<br/>parameters to destroy object
```

**Sources**: [src/odb/src/db/dbModInst.cpp:212-220](), [src/odb/src/db/dbModInst.cpp:301-308]()

## Summary

The hierarchical design support in OpenDB provides:

1. **Dual Representation**: Maintains both logical hierarchy (`dbModule`, `dbModInst`) and physical flat representation (`dbInst`, `dbNet`)
2. **Verilog Mirroring**: Database structure mirrors Verilog module hierarchy for seamless netlist import
3. **STA Integration**: `dbNetwork` provides unified access to hierarchical and flat designs for timing analysis
4. **Efficient Storage**: Uses hash tables and linked lists for fast lookup and traversal
5. **Tool Compatibility**: Hierarchical mode can be enabled/disabled to support different tool requirements

The system enables OpenROAD to preserve design intent from Verilog input while providing efficient access patterns for physical design tools that operate on the flattened representation.

**Sources**: [src/odb/include/odb/db.h:547-891](), [src/dbSta/src/dbNetwork.cc:1-2500](), [src/odb/src/db/dbBlock.cpp:1-2800]()

---

# Page: Design I/O and File Formats

# LEF/DEF Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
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
- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbReadVerilog.tcl](src/dbSta/src/dbReadVerilog.tcl)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)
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



## Overview

The LEF/DEF readers in OpenROAD are responsible for parsing Library Exchange Format (LEF) and Design Exchange Format (DEF) files and loading their contents into the OpenDB database. These industry-standard file formats are essential in IC design:

- **LEF (Library Exchange Format)** files contain technology information (layers, design rules) and standard cell definitions
- **DEF (Design Exchange Format)** files contain design-specific information (instances, nets, pins)

The readers create and populate database objects that represent the physical and logical elements of a design, enabling downstream tools to access and manipulate the design data. For information about the overall database structure, see [OpenDB Database](#2).

Sources: [src/odb/include/odb/lefin.h:1-40](), [src/odb/src/lefin/lefin.cpp:1-40]()

## Architecture

The LEF/DEF reader system follows a modular approach, with readers for each file format interfacing with a common database.

```mermaid
flowchart TD
    subgraph "Input Files"
        LEF["LEF Files"]
        DEF["DEF Files"]
    end
    
    subgraph "Readers"
        LR["LEF Reader\n(lefinReader)"]
        DR["DEF Reader\n(definReader)"]
    end
    
    LEF --> LR
    DEF --> DR
    
    LR --> DB[("OpenDB Database")]
    DR --> DB
    
    subgraph "Database Objects"
        Tech["Technology\n(dbTech)"]
        Lib["Library\n(dbLib)"]
        Block["Design Block\n(dbBlock)"]
    end
    
    DB --> Tech
    DB --> Lib
    DB --> Block
    
    subgraph "Observer Pattern"
        Observer["Database Observers"]
    end
    
    DB -.-> Observer
```

The system implements an observer pattern that allows OpenROAD components to be notified when LEF/DEF files are read into the database, which enables appropriate responses to design changes.

Sources: [src/odb/src/db/dbDatabase.h:455-476](), [src/odb/src/db/dbBlock.cpp:1-100]()

## LEF Reader

### Core Components

The LEF reader consists of the main `lefinReader` class and several specialized parsers for complex LEF constructs like layer spacing rules or minimum step rules.

```mermaid
classDiagram
    class lefinReader {
        +createTechAndLib(techName, libName, fileName)
        +createTech(techName, fileName)
        +updateLib(lib, fileName)
        -addGeoms(object, is_pin, geometries)
        -antenna(type, value)
        -layer(lefiLayer*)
        -via(lefiVia*)
        -macro(lefiMacro*)
        -pin(lefiPin*)
        -site(lefiSite*)
    }
    
    class "Specialized Parsers" {
        lefTechLayerSpacingEolParser
        lefTechLayerWrongDirSpacingParser
        lefTechLayerMinStepParser
        lefTechLayerCornerSpacingParser
        lefTechLayerSpacingTablePrlParser
        ...
    }
    
    class "Database Objects" {
        dbTech
        dbTechLayer
        dbTechVia
        dbLib
        dbMaster
        dbMTerm
        ...
    }
    
    lefinReader --> "Specialized Parsers" : uses
    lefinReader --> "Database Objects" : creates/updates
```

Sources: [src/odb/src/lefin/lefin.cpp:36-85](), [src/odb/src/lefin/CMakeLists.txt:4-13](), [src/odb/src/lefin/lefLayerPropParser.h:20-60]()

### LEF Reading Workflow

The LEF reading process follows a specific sequence to ensure proper database population:

```mermaid
sequenceDiagram
    participant Client
    participant LR as lefinReader
    participant Parser as LEF Parser
    participant DB as OpenDB Database
    
    Client->>LR: createTechAndLib(techName, libName, fileName)
    LR->>LR: init()
    LR->>Parser: lefin_parse(this, fileName)
    
    loop For each LEF construct
        Parser->>LR: callback methods (layer, via, macro, etc.)
        alt Layer
            LR->>DB: dbTechLayer::create()
            LR->>DB: set layer properties
        else Via
            LR->>DB: dbTechVia::create()
        else Macro
            LR->>DB: dbMaster::create()
        else Pin
            LR->>DB: dbMTerm::create()
        end
    end
    
    LR->>DB: triggerPostReadLef(tech, lib)
    LR->>Client: return success/failure
```

For technology LEF files, the reader creates technology-related objects like layers, vias, and design rules. For cell LEF files, it creates library objects like masters (cells) and pins.

The LEF reader uses a locking mechanism (`_lef_mutex`) to ensure thread safety when working with the static LEF parser.

Sources: [src/odb/src/lefin/lefin.cpp:32-117](), [src/odb/src/db/dbDatabase.h:465-476]()

### Geometry Processing

One key function of the LEF reader is processing geometric shapes defined in LEF files:

```mermaid
flowchart TD
    Geometry["LEF Geometry"] --> 
    Process["addGeoms()"] -->
    ShapeType{Shape Type}
    
    ShapeType --> Rect["Rectangle"]
    ShapeType --> Path["Path"]
    ShapeType --> Polygon["Polygon"]
    ShapeType --> Via["Via"]
    
    Rect --> CreateBox["Create dbBox"]
    Path --> CreatePath["Process Path to Boxes"]
    Polygon --> CreatePoly["Create dbPolygon"]
    Via --> CreateVia["Create Via Box"]
    
    CreateBox --> DB[(Database)]
    CreatePath --> DB
    CreatePoly --> DB
    CreateVia --> DB
```

The `addGeoms()` method handles various geometry types (rectangles, paths, polygons, vias) and creates appropriate database objects to represent them.

Sources: [src/odb/src/lefin/lefin.cpp:177-449]()

## LEF58 Properties Support

The LEF reader supports extended LEF58 format properties, which include advanced design rules and constraints. Special parsers handle these complex properties:

```mermaid
flowchart TD
    LEF58["LEF58 Property"] --> PropType{Property Type}
    
    PropType --> Spacing["LEF58_SPACING"]
    PropType --> MinStep["LEF58_MINSTEP"]
    PropType --> Corner["LEF58_CORNERSPACING"]
    PropType --> Table["LEF58_SPACINGTABLE"]
    PropType --> Grid["LEF58_RIGHTWAYONGRIDONLY"]
    PropType --> Type["LEF58_TYPE"]
    PropType --> Other["Other LEF58 Properties"]
    
    Spacing --> SpParser["lefTechLayerSpacingEolParser"]
    MinStep --> StepParser["lefTechLayerMinStepParser"]
    Corner --> CornerParser["lefTechLayerCornerSpacingParser"]
    Table --> TableParser["lefTechLayerSpacingTablePrlParser"]
    Grid --> GridParser["lefTechLayerRightWayOnGridOnlyParser"]
    Type --> TypeParser["lefTechLayerTypeParser"]
    
    SpParser --> Create["Create Rule Objects"]
    StepParser --> Create
    CornerParser --> Create
    TableParser --> Create
    GridParser --> Create
    TypeParser --> Create
    
    Create --> DB[(Database)]
```

These specialized parsers extract complex rule information and create corresponding database objects.

Sources: [src/odb/src/lefin/lefin.cpp:592-687](), [src/odb/test/cpp/TestLef58Properties.cpp:53-164]()

## Database Objects Created by LEF Reader

The LEF reader creates various types of database objects:

| LEF Construct | Database Object | Description |
|---------------|-----------------|-------------|
| LAYER         | dbTechLayer     | Routing layer, cut layer, etc. |
| VIA           | dbTechVia       | Standard via definition |
| VIARULE       | dbTechViaRule   | Rules for generating vias |
| SPACING       | dbTechLayerSpacingRule | Layer spacing rules |
| MACRO         | dbMaster        | Cell/master definition |
| PIN           | dbMTerm         | Master terminal definition |
| SITE          | dbSite          | Placement site |
| PROPERTY      | dbProperty      | Custom properties |
| UNITS         | (tech properties) | Units definition |

When the LEF reader encounters these constructs, it creates the corresponding database objects and sets their properties according to the LEF file.

Sources: [src/odb/src/lefin/lefin.cpp:590-707](), [src/odb/src/db/dbTechLayer.cpp:355-528]()

## Database Update and Notification

After reading a LEF file, the database triggers notifications to observers:

```cpp
void triggerPostReadLef(dbTech* tech, dbLib* library);
void triggerPostReadDef(dbBlock* block);
void triggerPostReadDb();
```

These notifications allow other components to respond to database changes. For example, after reading a LEF file, tools might need to update their internal data structures or perform design rule checking.

Sources: [src/odb/src/db/dbDatabase.h:465-476]()

## DEF Reader

The DEF reader works similarly to the LEF reader but focuses on design-specific information. It populates a `dbBlock` object with instances, nets, pins and other design elements.

While not as extensively covered in the provided code snippets, the DEF reader shares architectural similarities with the LEF reader, including the use of callbacks and database update notifications.

Sources: [src/odb/src/defin/defin.cpp:1-5]()

## Usage Examples

### Reading LEF Files

The LEF reader can be used to load technology and library information:

```tcl
# Create a database
set db [odb::dbDatabase_create]

# Create a LEF reader
set lefin [odb::lefin_create $db $logger]

# Read technology and library information
$lefin createTechAndLib "tech" "mylib" "tech.lef"

# Read additional cell LEF data
set lib [$db findLib "mylib"]
$lefin updateLib $lib "cells.lef"
```

After reading the LEF files, the database contains technology information (layers, vias, rules) and library information (cells, pins, sites).

Sources: [src/odb/test/cpp/TestLef58Properties.cpp:20-35](), [src/odb/src/swig/tcl/odb.tcl:1-5]()

### Configuring Pin Placement with LEF/DEF Data

OpenROAD's pin placement tool uses database information loaded by the LEF/DEF readers:

```python
def place_pins(design, hor_layers=None, ver_layers=None, ...):
    dbTech = design.getTech().getDB().getTech()
    dbBlock = design.getBlock()
    
    # Process layers from LEF
    for hor_layer_name in hor_layers.split():
        hor_layer = parse_layer_name(design, hor_layer_name)
        # Use layer information
        
    # Configure pin placement based on LEF/DEF data
    params = design.getIOPlacer().getParameters()
    params.setMinDistance(min_dist)
    # ...
```

This example shows how tools can use the technology and design information loaded by the LEF/DEF readers.

Sources: [src/ppl/test/ppl_aux.py:40-120]()

## Conclusion

The LEF/DEF readers are fundamental components of the OpenROAD system that bridge between industry-standard file formats and the internal database representation. They handle the complexity of parsing and converting these formats into structured database objects that can be used by the rest of the OpenROAD tools.

The modular architecture, with specialized parsers for complex constructs, allows for extensibility and maintainability, while the observer pattern ensures that all system components can respond appropriately to database changes.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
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



This page documents the shared infrastructure components that form the foundation of the OpenROAD application. These components provide centralized services used across all design flow stages, including application orchestration, logging, API access, and utility functions. 

For information about the database system, see [OpenDB Database](#2). For timing analysis integration, see [Static Timing Analysis Integration](#3.1). For GUI infrastructure, see [GUI System](#3.2). For command interfaces, see [TCL and Python APIs](#3.3).

## OpenRoad Application Singleton

The `ord::OpenRoad` class serves as the central orchestrator for the entire application. It manages the lifecycle of all tool components, provides unified access to shared services, and acts as the single point of integration between different subsystems.

### Architecture

```mermaid
graph TB
    subgraph "Application Entry"
        Main["main()<br/>Main.cc:209"]
        TclAppInit["ord::tclAppInit()<br/>Main.cc:590"]
        InitOpenRoad["initOpenRoad()<br/>OpenRoad.cc:177"]
    end
    
    subgraph "OpenRoad Singleton"
        OR["ord::OpenRoad*<br/>OpenRoad.hh:136"]
        ORinit["init()<br/>OpenRoad.cc:186"]
    end
    
    subgraph "Core Services"
        Logger["utl::Logger*<br/>logger_"]
        CallBack["utl::CallBackHandler*<br/>callback_handler_"]
        DB["odb::dbDatabase*<br/>db_"]
        STA["sta::dbSta*<br/>sta_"]
        VerilogNet["dbVerilogNetwork*<br/>verilog_network_"]
    end
    
    subgraph "Tool Components"
        Resizer["rsz::Resizer*<br/>resizer_"]
        IOPlacer["ppl::IOPlacer*<br/>ioPlacer_"]
        Opendp["dpl::Opendp*<br/>opendp_"]
        GlobalRouter["grt::GlobalRouter*<br/>global_router_"]
        TritonCTS["cts::TritonCTS*<br/>tritonCts_"]
        DetailRouter["drt::TritonRoute*<br/>detailed_router_"]
        Replace["gpl::Replace*<br/>replace_"]
        SttBuilder["stt::SteinerTreeBuilder*<br/>stt_builder_"]
        EstParasitics["est::EstimateParasitics*<br/>estimate_parasitics_"]
    end
    
    Main --> TclAppInit
    TclAppInit --> OR
    TclAppInit --> InitOpenRoad
    InitOpenRoad --> ORinit
    
    ORinit --> Logger
    ORinit --> CallBack
    ORinit --> DB
    ORinit --> STA
    ORinit --> VerilogNet
    
    ORinit --> Resizer
    ORinit --> IOPlacer
    ORinit --> Opendp
    ORinit --> GlobalRouter
    ORinit --> TritonCTS
    ORinit --> DetailRouter
    ORinit --> Replace
    ORinit --> SttBuilder
    ORinit --> EstParasitics
    
    OR --> Logger
    OR --> CallBack
    OR --> DB
    OR --> STA
```

**OpenRoad Singleton Pattern**

The `OpenRoad` class implements a singleton pattern with static accessor:

Sources: [include/ord/OpenRoad.hh:136-294](), [src/OpenRoad.cc:111-152]()

| Component | Type | Purpose |
|-----------|------|---------|
| `app_` | `static OpenRoad*` | Global singleton instance |
| `openRoad()` | Static method | Returns singleton instance |
| `setOpenRoad()` | Static method | Sets singleton with optional reinit |

### Component Pointers

The OpenRoad singleton maintains pointers to all major components as private member variables:

Sources: [include/ord/OpenRoad.hh:257-287]()

```mermaid
classDiagram
    class OpenRoad {
        -Tcl_Interp* tcl_interp_
        -utl::Logger* logger_
        -odb::dbDatabase* db_
        -sta::dbSta* sta_
        -rsz::Resizer* resizer_
        -ppl::IOPlacer* ioPlacer_
        -dpl::Opendp* opendp_
        -grt::GlobalRouter* global_router_
        -cts::TritonCTS* tritonCts_
        -drt::TritonRoute* detailed_router_
        -gpl::Replace* replace_
        -stt::SteinerTreeBuilder* stt_builder_
        -est::EstimateParasitics* estimate_parasitics_
        -utl::CallBackHandler* callback_handler_
        +getLogger() utl::Logger*
        +getDb() odb::dbDatabase*
        +getSta() sta::dbSta*
        +getResizer() rsz::Resizer*
        +getGlobalRouter() grt::GlobalRouter*
    }
```

Sources: [include/ord/OpenRoad.hh:136-294]()

## Logger and Error Reporting

The `utl::Logger` class provides centralized logging, error reporting, and message filtering. All tools use the logger for consistent message formatting and severity handling.

### Logger Features

| Feature | Description |
|---------|-------------|
| Tool-specific IDs | Each tool has a unique `utl::ToolId` enumeration |
| Severity levels | Report, info, warn, error, critical |
| Message suppression | Individual messages can be suppressed by tool and ID |
| Debug groups | Fine-grained debug output by tool and group name |
| Metrics output | Optional JSON metrics file generation |

### Logger Creation and Access

The logger is created during OpenRoad initialization and attached to the database:

Sources: [src/OpenRoad.cc:195-197]()

```mermaid
sequenceDiagram
    participant Init as initOpenRoad()
    participant OR as OpenRoad::init()
    participant Logger as utl::Logger
    participant DB as odb::dbDatabase
    
    Init->>OR: init(tcl_interp, log_filename, metrics_filename)
    OR->>Logger: new Logger(log_filename, metrics_filename)
    OR->>DB: setLogger(logger_)
    OR->>Logger: Passed to all tool constructors
```

Sources: [src/OpenRoad.cc:186-310]()

### Error Handling Commands

TCL commands for controlling logger behavior:

Sources: [src/OpenRoad.tcl:298-320](), [src/OpenRoad.i:444-459]()

| Command | Purpose |
|---------|---------|
| `set_debug_level tool group level` | Enable debug output for specific tool/group |
| `suppress_message tool id` | Suppress specific message by tool and ID |
| `unsuppress_message tool id` | Re-enable previously suppressed message |

## Design and Tech Classes

The `ord::Design` and `ord::Tech` classes provide object-oriented Python and C++ API access to the OpenRoad infrastructure. These classes wrap the underlying C-based singleton pattern with a more modern interface.

### Class Hierarchy

```mermaid
classDiagram
    class Tech {
        -Tcl_Interp* interp_
        -OpenRoad* app_
        +readLiberty(filename) void
        +readLef(filename) void
        +getDB() odb::dbDatabase*
        +getSta() sta::dbSta*
        +nominalProcess() float
        +nominalVoltage() float
        +nominalTemperature() float
    }
    
    class Design {
        -Tech* tech_
        -static absl::Mutex interp_mutex
        +readVerilog(filename) void
        +readDef(filename) void
        +readDb(filename) void
        +writeDb(filename) void
        +getBlock() odb::dbBlock*
        +getLogger() utl::Logger*
        +evalTclString(cmd) string
        +getAntennaChecker() ant::AntennaChecker*
        +getResizer() rsz::Resizer*
        +getGlobalRouter() grt::GlobalRouter*
    }
    
    class Timing {
        -Design* design_
        +getPinSlew(pin, minmax) float
        +getPinArrival(pin, rf, minmax) float
        +getPinSlack(pin, rf, minmax) float
        +getNetCap(net, corner, minmax) float
        +getCorners() vector~Scene*~
    }
    
    Tech "1" --> "1" OpenRoad : app_
    Design "1" --> "1" Tech : tech_
    Timing "1" --> "1" Design : design_
```

Sources: [include/ord/Design.h:126-209](), [include/ord/Timing.h:38-109](), [src/Design.cc:33-357](), [src/Timing.cc:36-407]()

### Tech Class

The `Tech` class encapsulates technology-specific data and provides methods for reading technology files:

Sources: [src/Tech.cc]() (not provided but referenced in Design.cc), [include/ord/Design.h:126-209]()

**Key Methods:**
- `readLiberty()` - Read Liberty timing libraries
- `readLef()` - Read LEF technology and cell libraries  
- `getDB()` - Access OpenDB database
- `getSta()` - Access static timing analyzer
- Process/voltage/temperature accessors for PVT corners

### Design Class

The `Design` class represents a specific design instance and provides access to all tool components:

Sources: [src/Design.cc:33-357](), [include/ord/Design.h:126-209]()

**File I/O Methods:**

| Method | Purpose |
|--------|---------|
| `readVerilog(filename)` | Read Verilog netlist |
| `readDef(filename)` | Read DEF physical design |
| `readDb(filename)` | Read OpenDB database |
| `writeDb(filename)` | Write OpenDB database |
| `writeDef(filename)` | Write DEF physical design |

**Tool Access Methods:**

Sources: [src/Design.cc:131-356]()

```cpp
ant::AntennaChecker* getAntennaChecker()
grt::GlobalRouter* getGlobalRouter()  
gpl::Replace* getReplace()
dpl::Opendp* getOpendp()
rsz::Resizer* getResizer()
cts::TritonCTS* getTritonCts()
drt::TritonRoute* getTritonRoute()
```

**TCL Interop:**

The `evalTclString()` method allows Python code to execute TCL commands with thread-safe mutual exclusion:

Sources: [src/Design.cc:136-146]()

### Timing Class

The `Timing` class wraps static timing analysis queries with a simplified API:

Sources: [src/Timing.cc:36-407](), [include/ord/Timing.h:38-109]()

**Pin Timing Queries:**

```cpp
float getPinSlew(odb::dbITerm* pin, MinMax minmax)
float getPinArrival(odb::dbITerm* pin, RiseFall rf, MinMax minmax)
float getPinSlack(odb::dbITerm* pin, RiseFall rf, MinMax minmax)
```

**Corner Management:**

```cpp
std::vector<sta::Scene*> getCorners()
sta::Scene* cmdCorner()
sta::Scene* findCorner(const char* name)
```

## Utility Services

Several utility services provide common functionality across all tools.

### CallBackHandler

The `utl::CallBackHandler` manages event callbacks for tool synchronization and GUI updates. Created during initialization:

Sources: [src/OpenRoad.cc:196]()

```cpp
callback_handler_ = new utl::CallBackHandler(logger_);
```

Tools can register callbacks to be notified of database changes, routing updates, and other events.

### SteinerTreeBuilder

The `stt::SteinerTreeBuilder` provides Steiner tree construction for net routing estimation. Used by multiple tools:

Sources: [src/OpenRoad.cc:201]()

```mermaid
graph LR
    STT["stt::SteinerTreeBuilder"]
    GRT["grt::GlobalRouter"]
    RSZ["rsz::Resizer"]
    CTS["cts::TritonCTS"]
    EST["est::EstimateParasitics"]
    
    GRT --> STT
    RSZ --> STT
    CTS --> STT
    EST --> STT
```

**Initialization:**
```cpp
stt_builder_ = new stt::SteinerTreeBuilder(db_, logger_);
```

Sources: [src/OpenRoad.cc:201](), [src/OpenRoad.cc:204-210](), [src/OpenRoad.cc:213-214](), [src/OpenRoad.cc:228-234]()

### EstimateParasitics

The `est::EstimateParasitics` class estimates parasitic resistance and capacitance for timing analysis before detailed routing:

Sources: [src/OpenRoad.cc:213-215]()

```cpp
estimate_parasitics_ = new est::EstimateParasitics(
    logger_, callback_handler_, db_, sta_, stt_builder_, global_router_);
```

**Dependencies:**

```mermaid
graph TB
    EST["est::EstimateParasitics"]
    Logger["utl::Logger"]
    CB["utl::CallBackHandler"]
    DB["odb::dbDatabase"]
    STA["sta::dbSta"]
    STT["stt::SteinerTreeBuilder"]
    GRT["grt::GlobalRouter"]
    
    EST --> Logger
    EST --> CB
    EST --> DB
    EST --> STA
    EST --> STT
    EST --> GRT
```

Sources: [src/OpenRoad.cc:213-215]()

Used by Resizer, TritonCTS, and Restructure for timing-driven optimization.

## Component Lifecycle and Initialization

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as main()
    participant TclMain as Tcl_Main()
    participant AppInit as ord::tclAppInit()
    participant Tech as ord::Tech
    participant Design as ord::Design
    participant OR as ord::OpenRoad
    participant Init as initOpenRoad()
    
    Main->>TclMain: Tcl_Main(1, argv, tclAppInit)
    TclMain->>AppInit: Callback during init
    AppInit->>Tech: new Tech(interp)
    AppInit->>Design: new Design(tech)
    AppInit->>OR: OpenRoad::setOpenRoad(design->app)
    AppInit->>Init: ord::tclInit(interp)
    Init->>OR: openRoad()->init(...)
    
    Note over OR: Create logger
    Note over OR: Create database
    Note over OR: Create dbSta
    Note over OR: Create all tool components
    Note over OR: Initialize TCL commands
    Note over OR: Initialize Python bindings
```

Sources: [src/Main.cc:209-316](), [src/Main.cc:590-604](), [src/OpenRoad.cc:177-310]()

### Tool Component Creation Order

The `OpenRoad::init()` method creates components in a specific order to satisfy dependencies:

Sources: [src/OpenRoad.cc:193-259]()

| Order | Component | Dependencies |
|-------|-----------|--------------|
| 1 | Logger | None |
| 2 | CallBackHandler | Logger |
| 3 | dbDatabase | Logger |
| 4 | dbSta | Tcl interpreter, database, logger |
| 5 | dbVerilogNetwork | dbSta |
| 6 | IOPlacer | Database, logger |
| 7 | SteinerTreeBuilder | Database, logger |
| 8 | AntennaChecker | Database, logger |
| 9 | Opendp | Database, logger |
| 10 | GlobalRouter | Logger, callback, stt_builder, db, sta, antenna, opendp |
| 11 | EstimateParasitics | Logger, callback, db, sta, stt_builder, global_router |
| 12 | Resizer | Logger, db, sta, stt_builder, global_router, opendp, estimate_parasitics |
| 13 | TritonCTS | Logger, db, network, sta, stt_builder, resizer, estimate_parasitics |
| 14-20 | Remaining tools | Various dependencies |

### TCL Command Registration

After creating components, the initialization registers TCL commands for each tool:

Sources: [src/OpenRoad.cc:261-297]()

```cpp
// Initialize TCL command interpreters
Ord_Init(tcl_interp);
utl::evalTclInit(tcl_interp, ord::ord_tcl_inits);

// Register tool-specific commands
utl::initLogger(tcl_interp);
gui::initGui(tcl_interp, db_, sta_, logger_);
odb::initOdb(tcl_interp);
sta::initDbSta(tcl_interp);
rsz::initResizer(tcl_interp);
// ... additional tools
```

### Destructor and Cleanup

The OpenRoad destructor cleans up all components in reverse order:

Sources: [src/OpenRoad.cc:118-152]()

```cpp
~OpenRoad() {
  delete verilog_network_;
  delete ioPlacer_;
  delete resizer_;
  delete opendp_;
  // ... delete all tool components
  odb::dbDatabase::destroy(db_);
  delete logger_;
}
```

## Thread Management

OpenRoad supports multi-threaded execution for parallelizable operations. Thread count management is centralized in the OpenRoad singleton.

### Thread Count Control

Sources: [src/OpenRoad.cc:642-688](), [src/OpenRoad.i:587-611]()

```mermaid
graph TB
    SetThread["setThreadCount(threads)"]
    Hardware["std::thread::hardware_concurrency()"]
    MaxThreads["max_threads"]
    ActualThreads["threads_"]
    STA["sta_->setThreadCount()"]
    
    SetThread --> Hardware
    Hardware --> MaxThreads
    MaxThreads --> ActualThreads
    ActualThreads --> STA
```

**API:**

| Function | Purpose |
|----------|---------|
| `setThreadCount(int threads)` | Set thread count (0 or negative = max) |
| `setThreadCount(const char* threads)` | Set thread count ("max" = max cores) |
| `getThreadCount()` | Get current thread count |

**TCL Commands:**

Sources: [src/OpenRoad.tcl:322-332]()

```tcl
set_thread_count count    ;# Set to specific count or "max"
thread_count              ;# Get current thread count  
cpu_count                 ;# Get hardware CPU count
```

### Thread Limit Enforcement

The implementation enforces limits based on hardware capabilities:

Sources: [src/OpenRoad.cc:642-665]()

```cpp
int max_threads = std::thread::hardware_concurrency();
if (max_threads == 0) {
  logger_->warn(ORD, 31, "Unable to determine maximum...");
  max_threads = 1;
}
if (threads <= 0) {
  threads = max_threads;  // Use max available
} else if (threads > max_threads) {
  threads = max_threads;  // Cap at max
}
```

## File I/O Operations

The OpenRoad singleton provides centralized file I/O for design data formats.

### Supported File Formats

Sources: [src/OpenRoad.cc:314-584](), [src/OpenRoad.tcl:5-266]()

| Format | Read Method | Write Method | Purpose |
|--------|-------------|--------------|---------|
| LEF | `readLef()` | `writeLef()`, `writeAbstractLef()` | Technology and cell libraries |
| DEF | `readDef()` | `writeDef()` | Physical design layout |
| Verilog | `readVerilog()` | N/A (use STA) | Netlist |
| .odb | `readDb()` | `writeDb()` | OpenDB native format |
| CDL | N/A | `writeCdl()` | Circuit netlist |

### LEF Reading

The `readLef()` method supports both technology and library LEF files:

Sources: [src/OpenRoad.cc:314-337](), [src/OpenRoad.tcl:7-39]()

```cpp
void readLef(const char* filename,
             const char* lib_name,
             const char* tech_name,
             bool make_tech,
             bool make_library)
```

**TCL Interface:**
```tcl
read_lef [-tech] [-library] [-tech_name name] filename
```

### Database Persistence

The `.odb` format provides fast binary persistence:

Sources: [src/OpenRoad.cc:537-583]()

```cpp
void readDb(std::istream& stream)   // From stream
void readDb(const char* filename)   // From file
void writeDb(std::ostream& stream)  // To stream  
void writeDb(const char* filename)  // To file
```

Supports gzip compression when filename ends with `.gz`.

## Global Functions and Helpers

SWIG interface defines global helper functions for TCL/Python access:

Sources: [src/OpenRoad.i:276-648]()

### Database Access Functions

```cpp
odb::dbDatabase* get_db()           // Get database
odb::dbTech* get_db_tech()          // Get technology
odb::dbBlock* get_db_block()        // Get current block
bool db_has_tech()                  // Check if tech loaded
odb::Rect get_db_core()             // Get core area
```

### Unit Conversion

```cpp
double dbu_to_microns(int dbu)      // Convert DBU to microns
int microns_to_dbu(double microns)  // Convert microns to DBU
```

### Validation Helpers

```cpp
bool db_has_core_rows()                        // Check for placement rows
bool db_layer_has_hor_tracks(dbTechLayer*)    // Check horizontal tracks
bool db_layer_has_ver_tracks(dbTechLayer*)    // Check vertical tracks
```

Sources: [src/OpenRoad.i:463-562]()

---

# Page: Static Timing Analysis Integration

# Static Timing Analysis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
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
- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbReadVerilog.tcl](src/dbSta/src/dbReadVerilog.tcl)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/README.md](src/rsz/README.md)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/include/rsz/Resizer.hh](src/rsz/include/rsz/Resizer.hh)
- [src/rsz/src/BufferedNet.cc](src/rsz/src/BufferedNet.cc)
- [src/rsz/src/BufferedNet.hh](src/rsz/src/BufferedNet.hh)
- [src/rsz/src/Rebuffer.cc](src/rsz/src/Rebuffer.cc)
- [src/rsz/src/Rebuffer.hh](src/rsz/src/Rebuffer.hh)
- [src/rsz/src/RecoverPower.cc](src/rsz/src/RecoverPower.cc)
- [src/rsz/src/RecoverPower.hh](src/rsz/src/RecoverPower.hh)
- [src/rsz/src/RepairDesign.cc](src/rsz/src/RepairDesign.cc)
- [src/rsz/src/RepairDesign.hh](src/rsz/src/RepairDesign.hh)
- [src/rsz/src/RepairHold.cc](src/rsz/src/RepairHold.cc)
- [src/rsz/src/RepairHold.hh](src/rsz/src/RepairHold.hh)
- [src/rsz/src/RepairSetup.cc](src/rsz/src/RepairSetup.cc)
- [src/rsz/src/RepairSetup.hh](src/rsz/src/RepairSetup.hh)
- [src/rsz/src/Resizer.cc](src/rsz/src/Resizer.cc)
- [src/rsz/src/Resizer.i](src/rsz/src/Resizer.i)
- [src/rsz/src/Resizer.tcl](src/rsz/src/Resizer.tcl)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)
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

This page documents how OpenSTA (Static Timing Analysis) is integrated with OpenROAD's physical database (OpenDB) to enable timing-driven physical design. The integration provides a unified interface for all tools to query and update timing information throughout the RTL-to-GDSII flow.

For information about specific timing-driven optimizations, see the Resizer documentation [4.5.1](#4.5.1). For parasitic extraction details, see [4.6](#4.6). For general OpenDB database architecture, see [2](#2).

**Sources:**
- [src/dbSta/src/dbNetwork.cc:1-76]()
- [src/OpenRoad.cc:1-94]()
- [src/dbSta/include/db_sta/dbNetwork.hh:1-68]()

---

## Architecture Overview

The STA integration uses an adapter pattern to bridge OpenDB's physical database with OpenSTA's timing graph. The `dbNetwork` class implements OpenSTA's `Network` API while reading data from OpenDB objects, allowing timing analysis to operate directly on the physical design without data duplication.

### Component Architecture

```mermaid
graph TB
    subgraph "Physical Design Tools"
        RSZ["rsz::Resizer<br/>Gate Sizing"]
        CTS["cts::TritonCTS<br/>Clock Tree Synthesis"]
        GRT["grt::GlobalRouter<br/>Routing"]
        GPL["gpl::Replace<br/>Global Placement"]
    end
    
    subgraph "Timing Analysis Layer"
        DBSTA["sta::dbSta<br/>Timing Engine"]
        DBNET["sta::dbNetwork<br/>Network Adapter"]
    end
    
    subgraph "Physical Database"
        ODB["odb::dbDatabase"]
        BLOCK["odb::dbBlock"]
        INST["odb::dbInst"]
        NET["odb::dbNet"]
        BTERM["odb::dbBTerm"]
        ITERM["odb::dbITerm"]
    end
    
    subgraph "Timing Database"
        GRAPH["sta::Graph<br/>Timing Graph"]
        VERTEX["sta::Vertex<br/>Timing Nodes"]
        EDGE["sta::Edge<br/>Timing Arcs"]
    end
    
    subgraph "Liberty Data"
        LIB["sta::LibertyLibrary"]
        CELL["sta::LibertyCell"]
        PORT["sta::LibertyPort"]
    end
    
    RSZ --> DBSTA
    CTS --> DBSTA
    GRT --> DBSTA
    GPL --> DBSTA
    
    DBSTA --> DBNET
    DBSTA --> GRAPH
    
    DBNET --> BLOCK
    DBNET --> LIB
    
    BLOCK --> INST
    BLOCK --> NET
    BLOCK --> BTERM
    INST --> ITERM
    
    GRAPH --> VERTEX
    GRAPH --> EDGE
    
    VERTEX -.->|references| ITERM
    VERTEX -.->|references| BTERM
    
    CELL -.->|maps to| INST
    PORT -.->|maps to| ITERM
    
    style DBNET fill:#e1f5ff,stroke:#333,stroke-width:3px
    style DBSTA fill:#ffe1f5,stroke:#333,stroke-width:3px
    style BLOCK fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:**
- [src/dbSta/src/dbNetwork.cc:712-725]()
- [src/OpenRoad.cc:199-201]()
- [src/dbSta/include/db_sta/dbNetwork.hh:62-98]()

---

## The dbNetwork Adapter

The `dbNetwork` class is the central adapter that implements OpenSTA's abstract `Network` interface using OpenDB as the backing store. It inherits from `sta::ConcreteNetwork` for Liberty library management while overriding methods to read from OpenDB for design instances.

### dbNetwork Class Hierarchy

```mermaid
classDiagram
    class Network {
        <<interface>>
        +topInstance() Instance*
        +cell(Instance*) Cell*
        +findNet(name) Net*
        +libertyCell(Cell*) LibertyCell*
    }
    
    class ConcreteNetwork {
        +ConcreteLibrary* libraries
        +readLibertyAfter() void
        +linkNetwork() bool
    }
    
    class dbNetwork {
        -dbDatabase* db_
        -dbBlock* block_
        -Logger* logger_
        -Instance* top_instance_
        +init(dbDatabase*, Logger*) void
        +setBlock(dbBlock*) void
        +staToDb(Instance*) dbInst*
        +staToDb(Pin*) dbITerm*
        +staToDb(Net*) dbNet*
        +dbToSta(dbInst*) Instance*
        +dbToSta(dbITerm*) Pin*
        +dbToSta(dbNet*) Net*
    }
    
    class dbEditHierarchy {
        +makeInstance() Instance*
        +makePins() void
        +connectPin() void
    }
    
    Network <|-- ConcreteNetwork
    ConcreteNetwork <|-- dbNetwork
    dbNetwork --> dbEditHierarchy
    
    dbNetwork --> dbDatabase
    dbNetwork --> dbBlock
```

The adapter maintains bidirectional mappings between OpenSTA objects and OpenDB objects through specialized conversion methods.

**Sources:**
- [src/dbSta/include/db_sta/dbNetwork.hh:62-68]()
- [src/dbSta/src/dbNetwork.cc:712-731]()

---

## Database-to-STA Object Mapping

The `dbNetwork` adapter provides bidirectional mapping between OpenDB physical design objects and OpenSTA timing objects. This enables tools to seamlessly work with both representations.

### Object Type Mappings

| OpenSTA Type | OpenDB Type(s) | Conversion Methods | Notes |
|--------------|----------------|-------------------|-------|
| `Instance*` | `dbInst*` or `dbModInst*` | `staToDb()`, `dbToSta()` | Top instance is special singleton |
| `Pin*` | `dbITerm*` or `dbBTerm*` or `dbModITerm*` | `staToDb()`, `dbToSta()` | Tagged pointers for type discrimination |
| `Net*` | `dbNet*` or `dbModNet*` | `staToDb()`, `dbToSta()` | Hierarchical designs use both |
| `Term*` | `dbBTerm*` or `dbModBTerm*` | `staToDb()`, `dbToStaTerm()` | Block terminals |
| `Port*` | `dbMTerm*` or `dbModBTerm*` | `staToDb()`, `dbToSta()` | Cell/Module ports |
| `Cell*` | `dbMaster*` or `dbModule*` | `staToDb()`, `dbToSta()` | Liberty or hierarchical |

### Pin Pointer Tagging

To avoid database lookups, the `dbNetwork` uses pointer tagging to encode type information in the lower 3 bits of pin pointers (which are 8-byte aligned):

```mermaid
graph LR
    subgraph "Pin Pointer Tags"
        NONE["0: None"]
        ITERM["1: dbITerm"]
        BTERM["2: dbBTerm"]
        MODITERM["3: dbModITerm"]
    end
    
    subgraph "Tag Usage"
        PIN["Pin* pointer"]
        MASK["kPointerTagMask = 0b111"]
        TAG["Tag value"]
        PTR["Actual pointer"]
    end
    
    PIN --> MASK
    MASK --> TAG
    PIN --> PTR
    
    TAG -.-> ITERM
    TAG -.-> BTERM
    TAG -.-> MODITERM
```

**Sources:**
- [src/dbSta/src/dbNetwork.cc:242-250]()
- [src/dbSta/include/db_sta/dbNetwork.hh:113-160]()
- [src/dbSta/src/dbNetwork.cc:1194-1276]()

### Hierarchical ID Encoding

For hierarchical designs, OpenDB objects need unique IDs for STA's visit patterns. The `dbNetwork` encodes both the database ID and object type into a single `ObjectId`:

```mermaid
graph TB
    subgraph "ID Encoding Scheme"
        DBID["Database ID<br/>from dbObject::getId()"]
        TYPE["Object Type Tag<br/>4 bits"]
        OBJID["ObjectId<br/>Combined value"]
    end
    
    subgraph "Type Tags"
        T1["DBITERM_ID = 1"]
        T2["DBBTERM_ID = 2"]
        T3["DBINST_ID = 3"]
        T4["DBNET_ID = 4"]
        T5["DBMODITERM_ID = 5"]
        T6["DBMODBTERM_ID = 6"]
        T7["DBMODINST_ID = 7"]
        T8["DBMODNET_ID = 8"]
        T9["DBMODULE_ID = 9"]
    end
    
    DBID --> OBJID
    TYPE --> OBJID
    
    TYPE -.-> T1
    TYPE -.-> T2
    TYPE -.-> T3
    TYPE -.-> T4
    TYPE -.-> T5
    TYPE -.-> T6
    TYPE -.-> T7
    TYPE -.-> T8
    TYPE -.-> T9
    
    OBJID -->|"(id << 4) | tag"| RESULT["Unique ObjectId"]
```

Implementation: `ObjectId = (db_id << DBIDTAG_WIDTH) | type_tag` where `DBIDTAG_WIDTH = 4`.

**Sources:**
- [src/dbSta/src/dbNetwork.cc:189-234]()
- [src/dbSta/src/dbNetwork.cc:764-816]()

---

## STA Initialization and Lifecycle

The `dbSta` instance is created during OpenROAD initialization and persists throughout the application lifecycle. The timing graph is incrementally updated as the design changes.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main
    participant OpenRoad
    participant dbSta
    participant dbNetwork
    participant dbDatabase
    participant dbBlock
    
    Main->>OpenRoad: init(tcl_interp)
    activate OpenRoad
    
    OpenRoad->>dbDatabase: create()
    OpenRoad->>dbSta: new dbSta(interp, db, logger)
    activate dbSta
    
    dbSta->>dbNetwork: constructor
    activate dbNetwork
    dbNetwork->>dbNetwork: init(db, logger)
    dbNetwork-->>dbSta: network ready
    deactivate dbNetwork
    
    dbSta-->>OpenRoad: sta ready
    deactivate dbSta
    
    Note over OpenRoad: Tools created with sta ref
    
    OpenRoad->>OpenRoad: readLef() / readDef()
    OpenRoad->>dbBlock: loaded
    OpenRoad->>dbNetwork: setBlock(block)
    activate dbNetwork
    
    dbNetwork->>dbNetwork: readDbNetlistAfter()
    dbNetwork->>dbSta: updateTiming()
    
    deactivate dbNetwork
    deactivate OpenRoad
```

**Sources:**
- [src/OpenRoad.cc:188-201]()
- [src/dbSta/src/dbNetwork.cc:720-731]()
- [src/OpenRoad.cc:256-296]()

### Key Initialization Points

1. **dbSta Creation**: Created in `OpenRoad::init()` with references to TCL interpreter, database, and logger [src/OpenRoad.cc:200]()

2. **Block Assignment**: When design is loaded, `dbNetwork::setBlock()` is called to associate the timing engine with the physical block [src/dbSta/src/dbNetwork.cc:727-731]()

3. **Liberty Loading**: Liberty libraries register cells with `dbNetwork` through `readLibertyAfter()` callback [src/dbSta/include/db_sta/dbNetwork.hh:92]()

4. **Design Linking**: Verilog netlist is linked to Liberty cells through `dbLinkDesign()` which creates dbInst objects and connects them [src/dbSta/src/dbReadVerilog.cc:1-91]()

**Sources:**
- [src/OpenRoad.cc:188-305]()
- [src/dbSta/src/dbNetwork.cc:720-731]()

---

## Observer Pattern for Database Synchronization

The `dbNetwork` uses an observer pattern to keep timing information synchronized with database changes. Observers are notified when Liberty libraries are loaded or when the database changes.

### Observer Registration

```mermaid
graph TB
    subgraph "Observer Interface"
        OBS["dbNetworkObserver<br/>Abstract Base"]
        POST_LIB["postReadLiberty() = 0"]
        POST_DB["postReadDb() = 0"]
    end
    
    subgraph "Observer Implementations"
        IMPL1["Tool Observer 1"]
        IMPL2["Tool Observer 2"]
        IMPL3["Tool Observer 3"]
    end
    
    subgraph "dbNetwork"
        OBSERVERS["observers_<br/>std::set"]
        ADD["addObserver()"]
        REM["removeObserver()"]
        NOTIFY["notify observers"]
    end
    
    subgraph "Events"
        READ_LIB["readLibertyAfter()"]
        READ_DB["readDbAfter()"]
    end
    
    OBS --> POST_LIB
    OBS --> POST_DB
    
    IMPL1 -.->|implements| OBS
    IMPL2 -.->|implements| OBS
    IMPL3 -.->|implements| OBS
    
    ADD --> OBSERVERS
    REM --> OBSERVERS
    
    READ_LIB --> NOTIFY
    READ_DB --> NOTIFY
    
    NOTIFY --> OBSERVERS
    OBSERVERS --> IMPL1
    OBSERVERS --> IMPL2
    OBSERVERS --> IMPL3
```

**Sources:**
- [src/dbSta/include/db_sta/dbNetwork.hh:47-58]()
- [src/dbSta/include/db_sta/dbNetwork.hh:94-95]()

---

## Timing-Driven Tool Integration

Multiple physical design tools access timing information through the `dbSta` interface. The adapter pattern ensures all tools work with consistent timing data.

### Tool Access Pattern

```mermaid
graph TB
    subgraph "Timing Query APIs"
        ARRIVAL["getArrival(Pin*)<br/>Arrival time"]
        REQUIRED["getRequired(Pin*)<br/>Required time"]
        SLACK["getSlack(Pin*)<br/>Slack"]
        WORST["getWorstSlack()<br/>Worst path"]
    end
    
    subgraph "Physical Design Tools"
        RSZ["rsz::Resizer"]
        CTS["cts::TritonCTS"]
        GRT["grt::GlobalRouter"]
        GPL["gpl::Replace"]
    end
    
    subgraph "dbSta Interface"
        STA["sta::dbSta"]
        UPDATE["updateTiming()"]
    end
    
    subgraph "dbNetwork Adapter"
        NET["dbNetwork"]
        CONV["Object conversions"]
    end
    
    subgraph "OpenDB"
        BLOCK["dbBlock"]
        INST["dbInst"]
        ITERM["dbITerm"]
    end
    
    RSZ --> ARRIVAL
    RSZ --> SLACK
    CTS --> ARRIVAL
    CTS --> REQUIRED
    GRT --> SLACK
    GPL --> WORST
    
    ARRIVAL --> STA
    REQUIRED --> STA
    SLACK --> STA
    WORST --> STA
    
    STA --> UPDATE
    STA --> NET
    
    NET --> CONV
    CONV --> INST
    CONV --> ITERM
    
    INST --> BLOCK
    ITERM --> BLOCK
```

**Sources:**
- [src/OpenRoad.cc:217-249]()
- [src/dbSta/include/db_sta/dbNetwork.hh:96-98]()

### Common Usage Examples

**Resizer** uses timing to identify critical paths for optimization:
- Calls `dbSta::getSlack()` to find timing-critical pins
- Uses `dbNetwork::staToDb()` to convert pins to `dbITerm*` for gate sizing
- Updates design and calls `dbSta::updateTiming()` to recompute delays

**Clock Tree Synthesis** uses timing for clock balancing:
- Queries `dbSta::getArrival()` at clock sinks
- Inserts buffers by creating `dbInst` objects
- Timing graph automatically updates through `dbNetwork` mappings

**Global Router** uses timing for critical net prioritization:
- Calls `dbSta::getSlack()` for each net
- Routes critical nets first using lower layers for better RC
- Timing updates reflect new wire parasitics after routing

**Sources:**
- [src/OpenRoad.cc:219-226]()
- [src/OpenRoad.cc:231-237]()
- [src/OpenRoad.cc:206-213]()

---

## Parasitic Integration

The STA integration includes RC parasitic extraction to enable accurate timing analysis. Parasitics can come from estimation (for early stages) or extraction (post-routing).

### Parasitic Data Flow

```mermaid
graph LR
    subgraph "Parasitic Sources"
        EST["est::EstimateParasitics<br/>Wire length estimation"]
        RCX["rcx::OpenRCX<br/>Post-route extraction"]
    end
    
    subgraph "OpenDB Parasitic Objects"
        CAPNODE["dbCapNode<br/>Capacitance nodes"]
        RSEG["dbRSeg<br/>Resistance segments"]
        CCSEG["dbCCSeg<br/>Coupling caps"]
    end
    
    subgraph "STA Parasitic Reader"
        READER["dbNetwork::readParasitics()"]
        ANNOTATE["Annotate timing graph"]
    end
    
    subgraph "Timing Graph"
        VERTEX["Vertex delays"]
        EDGE["Edge delays"]
    end
    
    EST --> CAPNODE
    EST --> RSEG
    RCX --> CAPNODE
    RCX --> RSEG
    RCX --> CCSEG
    
    CAPNODE --> READER
    RSEG --> READER
    CCSEG --> READER
    
    READER --> ANNOTATE
    ANNOTATE --> VERTEX
    ANNOTATE --> EDGE
```

**Parasitic Storage**: OpenDB stores parasitics in dedicated tables:
- `dbCapNode`: Capacitance at net nodes (pins and wire points)
- `dbRSeg`: Resistance and capacitance of wire segments
- `dbCCSeg`: Coupling capacitance between nets

**Extraction Corners**: OpenDB supports multiple extraction corners (process/voltage/temperature) with separate parasitic values for each corner [src/odb/include/odb/db.h:1015-1083]().

**Sources:**
- [src/odb/src/db/dbBlock.cpp:305-326]()
- [src/odb/include/odb/db.h:1015-1083]()
- [src/OpenRoad.cc:215-217]()

---

## Network API Implementation

The `dbNetwork` implements OpenSTA's abstract `Network` API by delegating to OpenDB for design data and `ConcreteNetwork` for Liberty library data.

### Key Method Implementations

```mermaid
graph TB
    subgraph "Instance Methods"
        TOP_INST["topInstance()<br/>Returns top_instance_ singleton"]
        CELL["cell(Instance*)<br/>Get dbMaster/dbModule"]
        PARENT["parent(Instance*)<br/>Get parent dbModInst"]
        FIND_INST["findInstance(name)<br/>Search hierarchy"]
    end
    
    subgraph "Pin Methods"
        PIN_PORT["port(Pin*)<br/>Get dbMTerm/dbModBTerm"]
        PIN_INST["instance(Pin*)<br/>Get owning Instance"]
        PIN_NET["net(Pin*)<br/>Get connected Net"]
        FIND_PIN["findPin(inst, port)<br/>Locate pin"]
    end
    
    subgraph "Net Methods"
        FIND_NET["findNet(name)<br/>Search dbBlock/dbModule"]
        NET_PINS["Net pin iterator<br/>Traverse dbITerms"]
        NET_TERMS["Net term iterator<br/>Traverse dbBTerms"]
    end
    
    subgraph "Implementation Strategy"
        DB_OBJ["Cast pointer to dbObject"]
        TYPE_CHECK["Check object type"]
        TRAVERSE["Use OpenDB iterators"]
    end
    
    TOP_INST -.-> DB_OBJ
    CELL -.-> TYPE_CHECK
    PARENT -.-> DB_OBJ
    
    PIN_PORT -.-> DB_OBJ
    PIN_NET -.-> DB_OBJ
    FIND_PIN -.-> TRAVERSE
    
    FIND_NET -.-> TRAVERSE
    NET_PINS -.-> TRAVERSE
    NET_TERMS -.-> TRAVERSE
```

**Sources:**
- [src/dbSta/src/dbNetwork.cc:739-750]()
- [src/dbSta/src/dbNetwork.cc:873-908]()
- [src/dbSta/src/dbNetwork.cc:1047-1063]()

### Iterator Implementations

The adapter provides custom iterators that wrap OpenDB's iterator types:

- **`DbInstanceChildIterator`**: Iterates over `dbInst` and `dbModInst` children [src/dbSta/src/dbNetwork.cc:291-365]()
- **`DbInstanceNetIterator`**: Iterates over `dbNet` and `dbModNet` in instance scope [src/dbSta/src/dbNetwork.cc:367-494]()
- **`DbInstancePinIterator`**: Iterates over `dbITerm`, `dbBTerm`, `dbModITerm` [src/dbSta/src/dbNetwork.cc:497-587]()
- **`DbNetPinIterator`**: Iterates over pins connected to a net [src/dbSta/src/dbNetwork.cc:591-648]()
- **`DbNetTermIterator`**: Iterates over block terminals on a net [src/dbSta/src/dbNetwork.cc:652-708]()

Each iterator filters out power/ground connections unless specifically requested.

**Sources:**
- [src/dbSta/src/dbNetwork.cc:291-708]()
- [src/dbSta/src/dbNetwork.cc:552-587]()

---

## Hierarchical Design Support

For hierarchical designs (enabled with `-hier` flag), the `dbNetwork` supports both flat physical instances (`dbInst`) and hierarchical module instances (`dbModInst`) with proper name scoping and connectivity.

### Hierarchical Object Relationships

```mermaid
graph TB
    subgraph "Top Level"
        TOP_MOD["dbModule<br/>Top module"]
        BLOCK["dbBlock<br/>Physical block"]
    end
    
    subgraph "Hierarchical Instances"
        MOD_INST["dbModInst<br/>Module instance"]
        MOD_ITERM["dbModITerm<br/>Hierarchical pin"]
        MOD_NET["dbModNet<br/>Hierarchical net"]
    end
    
    subgraph "Flat Instances"
        DB_INST["dbInst<br/>Physical instance"]
        DB_ITERM["dbITerm<br/>Physical pin"]
        DB_NET["dbNet<br/>Physical net"]
    end
    
    subgraph "Connectivity"
        CONN1["Hierarchical pins map to<br/>physical pins"]
        CONN2["Hierarchical nets map to<br/>physical nets"]
    end
    
    BLOCK --> TOP_MOD
    TOP_MOD --> MOD_INST
    TOP_MOD --> DB_INST
    TOP_MOD --> MOD_NET
    
    MOD_INST --> MOD_ITERM
    DB_INST --> DB_ITERM
    
    MOD_ITERM -.-> CONN1
    MOD_NET -.-> CONN2
    
    CONN1 -.-> DB_ITERM
    CONN2 -.-> DB_NET
```

The `dbNetwork` provides methods to navigate and query both representations:
- `hasHierarchy()`: Check if hierarchical mode is enabled
- `findRelatedDbNet(dbModNet*)`: Find corresponding flat net
- `findModNetForPin(Pin*)`: Find hierarchical net for a pin
- `getModInst(Instance*)`: Get module instance for an STA instance

**Sources:**
- [src/dbSta/include/db_sta/dbNetwork.hh:241-243]()
- [src/dbSta/src/dbNetwork.cc:1502-1553]()
- [src/dbSta/src/dbNetwork.cc:387-463]()

---

## Summary

The Static Timing Analysis integration in OpenROAD uses a clean adapter pattern to bridge OpenDB and OpenSTA:

1. **`dbNetwork`** implements OpenSTA's `Network` API using OpenDB as the data source
2. **Bidirectional mappings** convert between OpenDB objects (`dbInst`, `dbITerm`, `dbNet`) and STA objects (`Instance*`, `Pin*`, `Net*`)
3. **Pointer tagging** and **ID encoding** optimize type discrimination and uniqueness for hierarchical designs
4. **Observer pattern** keeps timing synchronized with database changes
5. **Parasitic integration** connects RC extraction to timing analysis
6. **All physical design tools** access timing through the unified `dbSta` interface

This architecture enables incremental timing analysis throughout the design flow without data duplication or complex synchronization logic.

**Sources:**
- [src/dbSta/src/dbNetwork.cc:1-2262]()
- [src/dbSta/include/db_sta/dbNetwork.hh:1-448]()
- [src/OpenRoad.cc:188-305]()

---

# Page: GUI System

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dpl/src/graphics/Graphics.cpp](src/dpl/src/graphics/Graphics.cpp)
- [src/dpl/src/graphics/Graphics.h](src/dpl/src/graphics/Graphics.h)
- [src/gui/CMakeLists.txt](src/gui/CMakeLists.txt)
- [src/gui/README.md](src/gui/README.md)
- [src/gui/doc/image/timing_report_clk_insertion.png](src/gui/doc/image/timing_report_clk_insertion.png)
- [src/gui/include/gui/gui.h](src/gui/include/gui/gui.h)
- [src/gui/src/dbDescriptors.cpp](src/gui/src/dbDescriptors.cpp)
- [src/gui/src/dbDescriptors.h](src/gui/src/dbDescriptors.h)
- [src/gui/src/displayControls.cpp](src/gui/src/displayControls.cpp)
- [src/gui/src/displayControls.h](src/gui/src/displayControls.h)
- [src/gui/src/drcWidget.cpp](src/gui/src/drcWidget.cpp)
- [src/gui/src/drcWidget.h](src/gui/src/drcWidget.h)
- [src/gui/src/gui.cpp](src/gui/src/gui.cpp)
- [src/gui/src/gui.i](src/gui/src/gui.i)
- [src/gui/src/gui.tcl](src/gui/src/gui.tcl)
- [src/gui/src/inspector.cpp](src/gui/src/inspector.cpp)
- [src/gui/src/inspector.h](src/gui/src/inspector.h)
- [src/gui/src/label.cpp](src/gui/src/label.cpp)
- [src/gui/src/label.h](src/gui/src/label.h)
- [src/gui/src/layoutViewer.cpp](src/gui/src/layoutViewer.cpp)
- [src/gui/src/layoutViewer.h](src/gui/src/layoutViewer.h)
- [src/gui/src/mainWindow.cpp](src/gui/src/mainWindow.cpp)
- [src/gui/src/mainWindow.h](src/gui/src/mainWindow.h)
- [src/gui/src/options.h](src/gui/src/options.h)
- [src/gui/src/renderThread.cpp](src/gui/src/renderThread.cpp)
- [src/gui/src/renderThread.h](src/gui/src/renderThread.h)
- [src/gui/src/ruler.cpp](src/gui/src/ruler.cpp)
- [src/gui/src/ruler.h](src/gui/src/ruler.h)
- [src/gui/src/search.cpp](src/gui/src/search.cpp)
- [src/gui/src/search.h](src/gui/src/search.h)
- [src/gui/src/selectHighlightWindow.cpp](src/gui/src/selectHighlightWindow.cpp)
- [src/gui/src/selectHighlightWindow.h](src/gui/src/selectHighlightWindow.h)
- [src/gui/src/staDescriptors.cpp](src/gui/src/staDescriptors.cpp)
- [src/gui/src/staDescriptors.h](src/gui/src/staDescriptors.h)
- [src/gui/src/stub.cpp](src/gui/src/stub.cpp)

</details>



## Purpose and Scope

The GUI System provides a graphical user interface for visualizing and interacting with OpenROAD designs. It enables users to view layout data, inspect design objects, control display options, analyze timing paths, and debug design rule violations through an interactive Qt-based interface. The GUI supports the complete RTL-to-GDSII flow by providing visualization capabilities for all major design stages.

For information about the underlying database representation, see [OpenDB Database](#2). For details about specific design flow stages, see [Design Flow Stages](#4).

## Architecture Overview

The GUI system follows a modular architecture built around Qt widgets and uses the Model-View-Controller pattern. The system is designed to be extensible through a descriptor pattern that allows new object types to be easily integrated.

**GUI System Architecture**

```mermaid
graph TB
    subgraph "Main Application"
        App["QApplication"]
        MW["MainWindow"]
    end
    
    subgraph "Central Layout Display"
        LT["LayoutTabs"]
        LV["LayoutViewer"]
        RT["RenderThread"]
    end
    
    subgraph "Control Panels"
        DC["DisplayControls"]
        INS["Inspector"] 
        SW["ScriptWidget"]
    end
    
    subgraph "Specialized Viewers"
        TW["TimingWidget"]
        DW["DRCWidget"]
        CW["ClockWidget"]
        ChW["ChartsWidget"]
    end
    
    subgraph "Core Abstractions"
        GUI["Gui (Singleton)"]
        DESC["Descriptor System"]
        SEL["Selected Objects"]
        PAINT["Painter Interface"]
    end
    
    subgraph "Data Integration"
        ODB["OpenDB Database"]
        STA["STA Engine"]
    end
    
    App --> MW
    MW --> LT
    MW --> DC
    MW --> INS
    MW --> SW
    MW --> TW
    MW --> DW
    MW --> CW
    MW --> ChW
    
    LT --> LV
    LV --> RT
    LV --> PAINT
    
    GUI --> DESC
    GUI --> SEL
    INS --> DESC
    DC --> DESC
    
    GUI --> ODB
    GUI --> STA
    
    DESC --> ODB
    SEL --> DESC
```

Sources: [src/gui/src/mainWindow.h:54-56](), [src/gui/src/gui.h:196-205](), [src/gui/src/layoutViewer.h:62-63]()

## Core Components

### MainWindow

The `MainWindow` class serves as the primary container and orchestrator for all GUI components. It manages the overall application state, coordinates between different widgets, and handles high-level user interactions.

**MainWindow Component Integration**

```mermaid
graph TB
    MW["MainWindow"]
    
    subgraph "Dock Widgets"
        DC["DisplayControls<br/>(Left Dock)"]
        INS["Inspector<br/>(Right Dock)"]
        SW["ScriptWidget<br/>(Bottom Dock)"]
        TW["TimingWidget<br/>(Right Dock)"]
        DW["DRCWidget<br/>(Right Dock)"]
        CW["ClockWidget<br/>(Right Dock)"]
        BW["BrowserWidget<br/>(Right Dock)"]
        ChW["ChartsWidget<br/>(Right Dock)"]
        HW["HelpWidget<br/>(Right Dock)"]
    end
    
    subgraph "Central Widget"
        LT["LayoutTabs"]
        LV["LayoutViewer"]
    end
    
    subgraph "Dialogs"
        FD["FindObjectDialog"]
        GD["GotoLocationDialog"]
        SHW["SelectHighlightWindow"]
    end
    
    MW --> DC
    MW --> INS
    MW --> SW
    MW --> TW
    MW --> DW
    MW --> CW
    MW --> BW
    MW --> ChW
    MW --> HW
    MW --> LT
    MW --> FD
    MW --> GD
    MW --> SHW
    
    LT --> LV
```

Sources: [src/gui/src/mainWindow.h:62-93](), [src/gui/src/mainWindow.cpp:62-133]()

### LayoutViewer

The `LayoutViewer` is the central visualization component that renders the design layout. It supports zooming, panning, object selection, and provides the primary interface for viewing design geometry.

Key responsibilities:
- Rendering design layout using threaded rendering via `RenderThread`
- Handling user interactions (zoom, pan, select)
- Managing view state (center, resolution, bounds)
- Converting between screen and database coordinates
- Supporting ruler and label annotations

**LayoutViewer Architecture**

```mermaid
graph TB
    LV["LayoutViewer"]
    
    subgraph "Rendering System"
        RT["RenderThread"]
        GP["GuiPainter"]
        REN["Renderer Objects"]
    end
    
    subgraph "View Management"
        VS["ViewState<br/>(center, zoom, bounds)"]
        COORD["Coordinate<br/>Conversion"]
        SC["LayoutScroll<br/>(scroll container)"]
    end
    
    subgraph "Interaction Handling"
        SEL["Selection<br/>Management"]
        MOUSE["Mouse Event<br/>Handling"]
        KB["Keyboard<br/>Shortcuts"]
    end
    
    subgraph "Data Sources"
        SEARCH["Search<br/>(spatial queries)"]
        OPT["Options<br/>(display settings)"]
        CACHE["Cell Geometry<br/>Cache"]
    end
    
    LV --> RT
    LV --> VS
    LV --> SEL
    LV --> SEARCH
    
    RT --> GP
    RT --> REN
    
    VS --> COORD
    VS --> SC
    
    SEL --> MOUSE
    MOUSE --> KB
    
    SEARCH --> OPT
    SEARCH --> CACHE
```

Sources: [src/gui/src/layoutViewer.h:116-130](), [src/gui/src/layoutViewer.cpp:85-151]()

### DisplayControls

The `DisplayControls` widget provides a hierarchical tree interface for managing visibility and display properties of different design elements. It implements the `Options` interface used throughout the system.

Key features:
- Layer visibility and color controls
- Instance type filtering
- Net type visibility
- Routing and special routing display options
- Site and track visibility controls

Sources: [src/gui/src/displayControls.h:135-139](), [src/gui/src/displayControls.cpp:242-255]()

### Inspector

The `Inspector` widget displays detailed properties of selected objects using the descriptor pattern. It provides both read-only information and editable properties where applicable.

**Inspector Object Introspection**

```mermaid
graph TB
    INS["Inspector"]
    
    subgraph "Selection Management"
        SS["SelectionSet"]
        SEL["Selected Object"]
        CYCLE["Selection Cycling"]
    end
    
    subgraph "Property Display"
        SIM["SelectedItemModel"]
        TV["QTreeView"]
        EDIT["EditorItemDelegate"]
    end
    
    subgraph "Descriptor System"
        DESC["Descriptor Interface"]
        PROPS["Properties"]
        ACTS["Actions"]
        EDITS["Editors"]
    end
    
    subgraph "Object Types"
        DB_DESC["Database Objects<br/>(DbInstDescriptor, etc.)"]
        STA_DESC["STA Objects<br/>(TimingPath, etc.)"]
        GUI_DESC["GUI Objects<br/>(Ruler, Label)"]
    end
    
    INS --> SS
    INS --> SIM
    SS --> SEL
    SS --> CYCLE
    
    SIM --> TV
    SIM --> EDIT
    
    SEL --> DESC
    DESC --> PROPS
    DESC --> ACTS
    DESC --> EDITS
    
    DESC --> DB_DESC
    DESC --> STA_DESC
    DESC --> GUI_DESC
```

Sources: [src/gui/src/inspector.h:188-197](), [src/gui/src/inspector.cpp:1002-1020]()

## Key Abstractions

### Descriptor Pattern

The descriptor pattern provides a uniform interface for introspecting different object types without requiring inheritance. Each object type has an associated descriptor that knows how to extract properties, provide actions, and handle editing.

**Descriptor Class Hierarchy**

```mermaid
graph TB
    DESC["Descriptor<br/>(Abstract Interface)"]
    
    subgraph "Base Descriptors"
        BASE_DB["BaseDbDescriptor&lt;T&gt;<br/>(Database Objects)"]
    end
    
    subgraph "Database Descriptors"
        INST_DESC["DbInstDescriptor"]
        NET_DESC["DbNetDescriptor"]
        MASTER_DESC["DbMasterDescriptor"]
        LAYER_DESC["DbTechLayerDescriptor"]
        BLOCK_DESC["DbBlockDescriptor"]
        TERM_DESC["DbITermDescriptor"]
    end
    
    subgraph "STA Descriptors"
        STA_INST["StaInstanceDescriptor"]
        CORNER_DESC["CornerDescriptor"]
        CLOCK_DESC["ClockDescriptor"]
        LIB_DESC["LibertyLibraryDescriptor"]
    end
    
    subgraph "GUI Descriptors"
        RULER_DESC["RulerDescriptor"]
        LABEL_DESC["LabelDescriptor"]
        BUFFER_DESC["BufferTreeDescriptor"]
    end
    
    DESC --> BASE_DB
    DESC --> STA_INST
    DESC --> RULER_DESC
    
    BASE_DB --> INST_DESC
    BASE_DB --> NET_DESC
    BASE_DB --> MASTER_DESC
    BASE_DB --> LAYER_DESC
    BASE_DB --> BLOCK_DESC
    BASE_DB --> TERM_DESC
    
    DESC --> CORNER_DESC
    DESC --> CLOCK_DESC
    DESC --> LIB_DESC
    DESC --> LABEL_DESC
    DESC --> BUFFER_DESC
```

Sources: [src/gui/src/dbDescriptors.h:29-46](), [src/gui/include/gui/gui.h:296-385]()

### Selection System

The selection system manages selected objects across the GUI using a type-erased approach with the `Selected` class and `SelectionSet` container.

**Selection System Components**

```mermaid
graph TB
    subgraph "Selection Management"
        SEL["Selected<br/>(Type-erased object wrapper)"]
        SS["SelectionSet<br/>(Set of Selected objects)"]
        HS["HighlightSet<br/>(Array of SelectionSets)"]
    end
    
    subgraph "Selection Sources"
        LV_SEL["LayoutViewer<br/>Mouse Selection"]
        INS_SEL["Inspector<br/>Property Selection"]
        SEARCH_SEL["Search Results"]
        CMD_SEL["Command Selection"]
    end
    
    subgraph "Selection Consumers"
        HIGHLIGHT["Highlight Rendering"]
        FOCUS["Focus/Zoom Operations"]
        PROPS["Property Display"]
        ACTIONS["Context Actions"]
    end
    
    subgraph "Selection Coordination"
        MW_COORD["MainWindow<br/>(Central Coordinator)"]
        SIGNALS["Qt Signals/Slots"]
    end
    
    SEL --> SS
    SS --> HS
    
    LV_SEL --> MW_COORD
    INS_SEL --> MW_COORD
    SEARCH_SEL --> MW_COORD
    CMD_SEL --> MW_COORD
    
    MW_COORD --> HIGHLIGHT
    MW_COORD --> FOCUS
    MW_COORD --> PROPS
    MW_COORD --> ACTIONS
    
    MW_COORD --> SIGNALS
```

Sources: [src/gui/include/gui/gui.h:55-60](), [src/gui/include/gui/gui.h:391-427]()

## Rendering System

The GUI uses a multi-threaded rendering architecture to maintain responsiveness during complex drawing operations.

### RenderThread Architecture

The `RenderThread` performs layout rendering in the background to avoid blocking the UI thread during complex drawings.

**Rendering Pipeline**

```mermaid
graph TB
    subgraph "UI Thread"
        LV["LayoutViewer"]
        UPDATE["Update Request"]
        DISPLAY["Display Result"]
    end
    
    subgraph "Render Thread"
        RT["RenderThread"]
        QUEUE["Render Queue"]
        RENDER["Render Loop"]
    end
    
    subgraph "Rendering Components"
        GP["GuiPainter<br/>(Qt Implementation)"]
        LAYERS["Layer Rendering"]
        INSTS["Instance Rendering"] 
        NETS["Net Rendering"]
        OVERLAYS["Overlay Rendering"]
    end
    
    subgraph "Data Sources"
        SEARCH["Spatial Search"]
        CACHE["Geometry Cache"]
        OPTIONS["Display Options"]
    end
    
    LV --> UPDATE
    UPDATE --> QUEUE
    QUEUE --> RENDER
    RENDER --> RT
    
    RT --> GP
    GP --> LAYERS
    GP --> INSTS
    GP --> NETS
    GP --> OVERLAYS
    
    LAYERS --> SEARCH
    INSTS --> CACHE
    NETS --> OPTIONS
    
    RT --> DISPLAY
    DISPLAY --> LV
```

Sources: [src/gui/src/renderThread.h:37-40](), [src/gui/src/renderThread.cpp:37-90]()

### Painter Abstraction

The `Painter` interface provides a hardware-agnostic drawing API that abstracts Qt-specific rendering details.

Key methods:
- `setPen()` / `setBrush()` - Configure drawing style
- `drawRect()` / `drawLine()` / `drawPolygon()` - Basic shape drawing
- `drawString()` - Text rendering with anchoring
- `saveState()` / `restoreState()` - State management

Sources: [src/gui/include/gui/gui.h:69-290]()

## Specialized Widgets

### TimingWidget

Provides timing analysis visualization with setup/hold path reporting, path details, and timing statistics. Integrates with the STA engine to display timing paths and allows users to explore critical paths interactively.

Sources: [src/gui/src/timingWidget.h:25-34](), [src/gui/src/staGui.h:37-107]()

### DRCWidget

Displays design rule check violations with categorization, filtering, and direct layout navigation to violation locations. Supports loading DRC results and provides detailed violation information.

Sources: [src/gui/src/drcWidget.h:68-78](), [src/gui/src/drcWidget.cpp:147-167]()

### ClockWidget

Visualizes clock tree structures, clock domains, and clock routing. Provides a hierarchical view of clock networks and supports interactive exploration of clock tree components.

Sources: [src/gui/src/clockWidget.h:358-368](), [src/gui/src/clockWidget.cpp:1841-1881]()

### ChartsWidget

Provides statistical visualization capabilities including slack histograms, timing distribution charts, and other design metrics. Supports interactive chart exploration and data export.

Sources: [src/gui/src/chartsWidget.h:167-178](), [src/gui/src/chartsWidget.cpp:167-230]()

## Integration Points

### Database Integration

The GUI integrates with OpenDB through the descriptor pattern, allowing seamless access to database objects while maintaining abstraction boundaries.

**Database Integration Flow**

```mermaid
graph TB
    subgraph "GUI Layer"
        GUI_API["Gui Interface"]
        DESC_REG["Descriptor Registry"]
        SEL_SYS["Selection System"]
    end
    
    subgraph "Descriptor Layer"
        DB_DESC["Database Descriptors"]
        PROPS["Property Extraction"]
        ACTIONS["Object Actions"]
    end
    
    subgraph "Database Layer"
        ODB["OpenDB Database"]
        OBJECTS["Database Objects<br/>(dbInst, dbNet, etc.)"]
        SPATIAL["Spatial Queries"]
    end
    
    subgraph "STA Integration"
        DB_STA["dbSta Interface"]
        TIMING["Timing Data"]
        STA_DESC["STA Descriptors"]
    end
    
    GUI_API --> DESC_REG
    DESC_REG --> DB_DESC
    DESC_REG --> STA_DESC
    
    DB_DESC --> PROPS
    DB_DESC --> ACTIONS
    
    PROPS --> OBJECTS
    ACTIONS --> OBJECTS
    OBJECTS --> ODB
    
    SEL_SYS --> SPATIAL
    SPATIAL --> ODB
    
    STA_DESC --> TIMING
    TIMING --> DB_STA
    DB_STA --> ODB
```

Sources: [src/gui/src/gui.cpp:495-592](), [src/gui/src/mainWindow.cpp:495-592]()

### Command Integration

The GUI provides both programmatic and interactive interfaces for command execution through TCL integration and the script widget.

Sources: [src/gui/src/gui.i:13-27](), [src/gui/src/scriptWidget.h:38-48]()

## Display Options System

The display options system provides fine-grained control over visualization aspects through a hierarchical configuration interface implemented in `DisplayControls`.

**Display Options Hierarchy**

```mermaid
graph TB
    subgraph "Layer Controls"
        TECH_LAYERS["Technology Layers"]
        ROUTING["Routing Layers"]
        METAL["Metal Layers"]
        VIA["Via Layers"]
        CUT["Cut Layers"]
    end
    
    subgraph "Object Controls"
        NETS["Net Types<br/>(Signal, Power, Clock)"]
        INSTS["Instance Types<br/>(StdCell, Macro, Pad)"]
        SHAPES["Shape Types<br/>(Segments, Vias, Pins)"]
        BLOCKS["Blockages<br/>(Placement, Routing)"]
    end
    
    subgraph "Visualization Controls"
        COLORS["Color Configuration"]
        PATTERNS["Fill Patterns"]
        VISIBILITY["Visibility Flags"]
        SELECTION["Selectability"]
    end
    
    subgraph "Specialized Views"
        SITES["Site/Row Display"]
        TRACKS["Track Patterns"]
        RULERS["Rulers/Labels"]
        MISC["Miscellaneous"]
    end
    
    TECH_LAYERS --> COLORS
    ROUTING --> PATTERNS
    METAL --> VISIBILITY
    VIA --> SELECTION
    
    NETS --> COLORS
    INSTS --> VISIBILITY
    SHAPES --> SELECTION
    BLOCKS --> PATTERNS
```

Sources: [src/gui/src/displayControls.h:242-255](), [src/gui/src/displayControls.cpp:278-463]()

---

# Page: TCL and Python APIs

# TCL and Python APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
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



This document covers the scripting interfaces for OpenROAD, including the TCL command-line interface and Python API. These interfaces provide programmatic access to OpenROAD's design flow tools and database operations.

For information about the GUI system, see [GUI System](#3.2). For details about the underlying database operations, see [Database Schema and API](#2.1).

## Overview

OpenROAD provides two primary scripting interfaces:

1. **TCL Interface** - The primary command-line interface used for interactive sessions and flow scripts
2. **Python API** - Object-oriented Python bindings for programmatic access (limited support)

Both interfaces are generated using SWIG from the same underlying C++ implementation, ensuring consistency between the APIs. The TCL interface is more mature and feature-complete, while the Python API focuses on database operations and basic design manipulation.

Sources: [src/Main.cc:244-293](), [src/CMakeLists.txt:155-156](), [src/OpenRoad.i:1-606]()

## API Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        TCL["TCL Commands"]
        PY["Python Classes"]
        CLI["Command Line"]
    end
    
    subgraph "SWIG Interface Layer"
        SWIG_TCL["OpenRoad.i<br/>TCL Bindings"]
        SWIG_PY["OpenRoad-py.i<br/>Python Bindings"]
    end
    
    subgraph "C++ Core Implementation"
        OR["OpenRoad Class"]
        TECH["Tech Class"]
        DESIGN["Design Class"]
        TIMING["Timing Class"]
    end
    
    subgraph "OpenROAD Tools"
        ODB["OpenDB Database"]
        STA["Static Timing Analysis"]
        TOOLS["Design Flow Tools"]
    end
    
    TCL --> SWIG_TCL
    PY --> SWIG_PY
    CLI --> TCL
    
    SWIG_TCL --> OR
    SWIG_PY --> TECH
    SWIG_PY --> DESIGN
    SWIG_PY --> TIMING
    
    OR --> ODB
    TECH --> ODB
    DESIGN --> OR
    TIMING --> STA
    
    OR --> STA
    OR --> TOOLS
```

Sources: [src/OpenRoad.i:1-50](), [src/OpenRoad-py.i:1-87](), [include/ord/OpenRoad.hh:124-265]()

## TCL Interface

### Command Structure

The TCL interface provides commands that follow OpenROAD's standard argument parsing conventions. Commands are defined using the `sta::define_cmd_args` macro and implemented in both C++ and TCL wrapper functions.

```mermaid
graph TD
    subgraph "TCL Command Flow"
        USER["User Input"]
        PARSE["sta::parse_key_args"]
        VALIDATE["Argument Validation"]
        CPP["C++ Implementation"]
        DB["Database Operations"]
    end
    
    USER --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> CPP
    CPP --> DB
    
    subgraph "Example Commands"
        READ_LEF["read_lef"]
        READ_DEF["read_def"] 
        WRITE_DB["write_db"]
        PLACE_INST["place_inst"]
    end
```

### Core TCL Commands

The primary TCL commands for design data manipulation include:

| Command | Purpose | Key Arguments |
|---------|---------|---------------|
| `read_lef` | Import LEF files | `[-tech] [-library] filename` |
| `read_def` | Import DEF files | `[-floorplan_initialize] [-incremental] filename` |
| `write_def` | Export DEF files | `[-version version] filename` |
| `read_db` | Load OpenDB database | `[-hier] filename` |
| `write_db` | Save OpenDB database | `filename` |
| `link_design` | Link Verilog design | `[-hier] top_cell_name` |

Sources: [src/OpenRoad.tcl:5-175](), [src/dbSta/src/dbReadVerilog.tcl:6-46]()

### TCL Initialization Process

```mermaid
flowchart TD
    MAIN["main()"] --> TCL_CHECK{"TCL Mode?"}
    TCL_CHECK -->|Yes| TCL_MAIN["Tcl_Main()"]
    TCL_CHECK -->|No| PYTHON["Python Mode"]
    
    TCL_MAIN --> APP_INIT["tclAppInit()"]
    APP_INIT --> TCL_INIT["Tcl_Init()"]
    APP_INIT --> READLINE["Tclreadline_Init()"]
    APP_INIT --> OR_INIT["initOpenRoad()"]
    
    OR_INIT --> SWIG_INIT["Ord_Init()"]
    OR_INIT --> TOOLS_INIT["Tool Initialization"]
    OR_INIT --> TCL_IMPORT["Import Commands"]
    
    TOOLS_INIT --> COMPONENTS["Create Components"]
    TCL_IMPORT --> NAMESPACE["sta namespace import"]
```

Sources: [src/Main.cc:372-490](), [src/OpenRoad.cc:144-265]()

### TCL Command Implementation

TCL commands are implemented through a combination of TCL procedures and C++ functions exposed via SWIG:

**TCL Wrapper Example:**
```tcl
proc read_lef { args } {
  sta::parse_key_args "read_lef" args keys {-tech_name} flags {-tech -library}
  # ... argument processing ...
  ord::read_lef_cmd $filename $lib_name $tech_name $make_tech $make_lib
}
```

**C++ Implementation:**
```cpp
void read_lef_cmd(const char *filename,
                  const char *lib_name, 
                  const char *tech_name,
                  bool make_tech,
                  bool make_library)
{
  OpenRoad *ord = getOpenRoad();
  ord->readLef(filename, lib_name, tech_name, make_tech, make_library);
}
```

Sources: [src/OpenRoad.tcl:7-39](), [src/OpenRoad.i:287-296]()

## Python API

### Python Class Hierarchy

The Python API provides an object-oriented interface through three main classes:

```mermaid
classDiagram
    class Tech {
        +readLiberty(filename)
        +readLef(filename)
        +getDB() dbDatabase
        +getSta() dbSta
        +nominalProcess() float
        +nominalVoltage() float
        +nominalTemperature() float
    }
    
    class Design {
        +Design(tech)
        +readVerilog(filename)
        +readDef(filename)
        +writeDb(filename)
        +getBlock() dbBlock
        +isSequential(master) bool
        +isBuffer(master) bool
        +getNetRoutedLength(net) uint64
    }
    
    class Timing {
        +Timing(design)
        +getPinSlack(pin, rf, minmax) float
        +getPinSlew(pin, minmax) float
        +getNetCap(net, corner, minmax) float
        +getCorners() vector~Corner~
    }
    
    Tech ||--o{ Design : creates
    Design ||--o{ Timing : analyzes
```

Sources: [include/ord/Tech.h:25-89](), [include/ord/Design.h:120-202](), [include/ord/Timing.h:38-107]()

### Python Initialization

Python integration is enabled through compile-time configuration and runtime module initialization:

```mermaid
flowchart TD
    PYTHON_FLAG["-python flag"] --> PYTHON_INIT["initPython()"]
    PYTHON_INIT --> MODULE_INIT["Initialize Python Modules"]
    
    MODULE_INIT --> FOREACH["For each tool module"]
    FOREACH --> APPEND["PyImport_AppendInittab()"]
    FOREACH --> COMPILE["Py_CompileString()"]
    FOREACH --> EXEC["PyImport_ExecCodeModule()"]
    
    subgraph "Tool Modules"
        IFP_PY["ifp_py"]
        ODB_PY["odb_py"] 
        ORD_PY["ord_py"]
        TOOLS_PY["... other tools"]
    end
    
    APPEND --> IFP_PY
    APPEND --> ODB_PY
    APPEND --> ORD_PY
```

Sources: [src/Main.cc:102-163](), [src/CMakeLists.txt:384-420]()

### Python Usage Examples

**Basic Design Flow:**
```python
from openroad import Tech, Design, Timing

# Technology setup
tech = Tech()
tech.readLiberty("library.lib")
tech.readLef("technology.lef")

# Design loading
design = Design(tech)
design.readDef("design.def")

# Timing analysis
timing = Timing(design)
for corner in timing.getCorners():
    for net in design.getBlock().getNets():
        cap = timing.getNetCap(net, corner, Timing.Max)
```

Sources: [test/timing_api.py:1-48](), [test/timing_api_4.py:1-54]()

## API Feature Comparison

| Feature | TCL Interface | Python API | Notes |
|---------|---------------|------------|-------|
| Design I/O | Full support | Limited | Python missing `read_verilog`, `write_verilog` |
| Database Operations | Full support | Full support | Both provide complete database access |
| Tool Integration | Full support | Limited | Python focuses on core analysis tools |
| Interactive Use | Primary interface | Programmatic use | TCL includes readline support |
| Scripting | Flow scripts | Analysis scripts | Different use cases |

Sources: [src/README.md:20-47](), [test/timing_api*.py]()

## SWIG Interface Implementation

### Interface File Structure

The SWIG interfaces define the binding generation for both languages:

```mermaid
graph TD
    subgraph "SWIG Interface Files"
        OR_I["OpenRoad.i<br/>Main Interface"]
        OR_PY_I["OpenRoad-py.i<br/>Python Extensions"]
        EXC_I["Exception.i<br/>Error Handling"]
    end
    
    subgraph "Generated Bindings"
        TCL_WRAP["TCL Wrapper Code"]
        PY_WRAP["Python Wrapper Code"]
    end
    
    subgraph "Runtime Libraries"
        ORD_TCL["ord (TCL module)"]
        ORD_PY["ord_py (Python module)"]
    end
    
    OR_I --> TCL_WRAP
    OR_I --> PY_WRAP
    OR_PY_I --> PY_WRAP
    
    TCL_WRAP --> ORD_TCL
    PY_WRAP --> ORD_PY
```

### Type Mapping and Conversion

SWIG handles automatic type conversion between C++ and scripting languages:

```cpp
// Vector type mapping for Python
%template(Corners) std::vector<sta::Corner*>;
%template(MTerms) std::vector<odb::dbMTerm*>;
%template(Masters) std::vector<odb::dbMaster*>;

// TCL list conversion  
%typemap(in) vector<const char*> * {
  int argc;
  Tcl_Obj **argv;
  if (Tcl_ListObjGetElements(interp, $input, &argc, &argv) == TCL_OK) {
    vector<const char*>* seq = new vector<const char*>;
    for (int i = 0; i < argc; i++) {
      const char* str = Tcl_GetStringFromObj(argv[i], &length);
      seq->push_back(str);
    }
    $1 = seq;
  }
}
```

Sources: [src/OpenRoad.i:226-253](), [src/OpenRoad-py.i:50-52]()

## Error Handling and Debugging

Both APIs provide error handling through the OpenROAD logger system:

### TCL Error Handling
```tcl
if { ![file exists $filename] } {
  utl::error "ORD" 1 "$filename does not exist."
}
```

### Python Error Handling
```python
try:
    design.readDef("missing_file.def")
except Exception as e:
    print(f"Error: {e}")
```

The underlying error system uses the `utl::Logger` class to provide consistent error reporting across both interfaces.

Sources: [src/OpenRoad.tcl:12-17](), [src/OpenRoad.i:54-67]()

---

# Page: Design Flow Stages

# Design Flow Stages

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



This page provides an overview of the sequential design flow stages in OpenROAD that transform a synthesized netlist into a manufacturable GDSII layout. Each stage progressively refines the design database, adding physical implementation details while maintaining timing and design rule constraints.

For information about the OpenROAD application architecture and tool orchestration, see [Architecture and Application Core](#1.1). For details about the central database that stores the evolving design state, see [OpenDB Database](#2).

## Purpose and Scope

The design flow stages represent the physical implementation phase of digital design, operating on a technology-mapped netlist to produce a complete physical layout. OpenROAD implements a "No-Human-In-Loop" (NHIL) autonomous flow while also supporting manual intervention at each stage through Tcl and Python APIs.

The flow consists of six major stages:

1. **Floorplanning** - Define chip boundaries, place IO pins, and establish power distribution
2. **Placement** - Position standard cells and macros on the floorplan
3. **Clock Tree Synthesis** - Build clock distribution networks
4. **Routing** - Create metal interconnections between components
5. **Design Optimization** - Repair timing, DRC, and antenna violations
6. **Finishing** - Add metal fill and perform final verification

Each stage reads and writes to the shared `odb::dbDatabase`, progressively transforming it from an unplaced netlist to a fully routed design ready for tape-out.

## Design Flow Overview

### Sequential Stage Progression

The design flow follows a structured sequence where each stage depends on the outputs of previous stages. The diagram below shows the high-level progression:

```mermaid
flowchart TD
    Input["Synthesized Netlist<br/>(Verilog + Liberty + LEF)"]
    
    subgraph Flow["OpenROAD Design Flow"]
        FP["Floorplanning<br/>ifp::InitFloorplan<br/>ppl::IOPlacer"]
        PL["Placement<br/>gpl::Replace<br/>dpl::Opendp"]
        CTS["Clock Tree Synthesis<br/>cts::TritonCTS"]
        RT["Routing<br/>grt::GlobalRouter<br/>drt::TritonRoute"]
        OPT["Optimization<br/>rsz::Resizer<br/>ant::AntennaChecker"]
        FIN["Finishing<br/>fin::Finale<br/>rcx::Ext"]
    end
    
    Output["GDSII Layout"]
    
    Input --> FP
    FP --> PL
    PL --> OPT
    OPT --> CTS
    CTS --> OPT
    OPT --> RT
    RT --> OPT
    OPT --> FIN
    FIN --> Output
    
    FP -.->|"reads/writes"| DB[(odb::dbDatabase)]
    PL -.->|"reads/writes"| DB
    CTS -.->|"reads/writes"| DB
    RT -.->|"reads/writes"| DB
    OPT -.->|"reads/writes"| DB
    FIN -.->|"reads/writes"| DB
    
    DB -.->|"timing analysis"| STA[sta::dbSta]
```

Sources: [README.md:127-195](), [src/README.md:112-162]()

### Database State Progression

The design database evolves through distinct states as it flows through each stage:

```mermaid
stateDiagram-v2
    [*] --> Unplaced: read_lef, read_def
    
    Unplaced --> Floorplanned: initialize_floorplan<br/>place_pins
    note right of Floorplanned
        dbBlock has die area,
        core area, rows,
        IO pin locations
    end note
    
    Floorplanned --> GloballyPlaced: global_placement
    note right of GloballyPlaced
        dbInst locations set,
        not legalized
    end note
    
    GloballyPlaced --> DetailedPlaced: detailed_placement
    note right of DetailedPlaced
        dbInst locations legal,
        aligned to rows
    end note
    
    DetailedPlaced --> CTSComplete: clock_tree_synthesis
    note right of CTSComplete
        Clock buffers inserted,
        clock nets routed
    end note
    
    CTSComplete --> GloballyRouted: global_route
    note right of GloballyRouted
        Routing guides created,
        congestion managed
    end note
    
    GloballyRouted --> DetailedRouted: detailed_route
    note right of DetailedRouted
        dbWire segments created,
        DRC clean
    end note
    
    DetailedRouted --> Finished: metal_fill
    DetailedRouted --> Finished: extract_parasitics
    
    Finished --> [*]: write_def, write_gds
```

Sources: [README.md:164-195](), [src/OpenRoad.tcl:1-644]()

## Tool Orchestration

### OpenRoad Application Core

The `ord::OpenRoad` singleton orchestrates all design flow tools. Each tool is instantiated once during application initialization and accesses the shared database:

```mermaid
graph TB
    subgraph "Application Layer"
        OR["ord::OpenRoad<br/>singleton instance"]
    end
    
    subgraph "Shared Services"
        DB["odb::dbDatabase<br/>shared state"]
        STA["sta::dbSta<br/>timing analysis"]
        LOG["utl::Logger<br/>reporting"]
        STT["stt::SteinerTreeBuilder<br/>routing estimation"]
        EST["est::EstimateParasitics<br/>RC calculation"]
    end
    
    subgraph "Flow Stage Tools"
        IFP["ifp::InitFloorplan"]
        PPL["ppl::IOPlacer"]
        GPL["gpl::Replace"]
        DPL["dpl::Opendp"]
        CTS_T["cts::TritonCTS"]
        GRT["grt::GlobalRouter"]
        DRT["drt::TritonRoute"]
        RSZ["rsz::Resizer"]
        ANT["ant::AntennaChecker"]
        FIN["fin::Finale"]
    end
    
    OR --> DB
    OR --> STA
    OR --> LOG
    
    IFP --> DB
    IFP --> LOG
    
    PPL --> DB
    PPL --> STA
    PPL --> STT
    
    GPL --> DB
    GPL --> STA
    GPL --> GRT
    
    DPL --> DB
    DPL --> LOG
    
    CTS_T --> DB
    CTS_T --> STA
    CTS_T --> STT
    CTS_T --> RSZ
    
    GRT --> DB
    GRT --> STA
    GRT --> STT
    GRT --> ANT
    
    DRT --> DB
    DRT --> STT
    
    RSZ --> DB
    RSZ --> STA
    RSZ --> GRT
    RSZ --> DPL
    RSZ --> EST
    
    ANT --> DB
    
    FIN --> DB
```

Sources: [src/OpenRoad.cc:186-310](), [include/ord/OpenRoad.hh:136-299]()

### Tool Initialization Sequence

All design flow tools are instantiated during the `OpenRoad::init()` method, establishing dependencies between tools:

```mermaid
sequenceDiagram
    participant Main
    participant OR as ord::OpenRoad
    participant DB as odb::dbDatabase
    participant STA as sta::dbSta
    
    Main->>OR: init(tcl_interp)
    OR->>DB: create()
    OR->>STA: new dbSta(db, logger)
    
    Note over OR: Create utility services
    OR->>OR: stt_builder = new SteinerTreeBuilder
    OR->>OR: estimate_parasitics = new EstimateParasitics
    
    Note over OR: Create flow tools in dependency order
    OR->>OR: ioPlacer = new IOPlacer(db, logger)
    OR->>OR: opendp = new Opendp(db, logger)
    OR->>OR: global_router = new GlobalRouter(..., opendp)
    OR->>OR: resizer = new Resizer(..., global_router, opendp)
    OR->>OR: tritonCts = new TritonCTS(..., resizer)
    OR->>OR: replace = new Replace(..., resizer, global_router)
    OR->>OR: detailed_router = new TritonRoute(...)
    OR->>OR: antenna_checker = new AntennaChecker(...)
    
    Note over OR: Initialize Tcl commands
    OR->>OR: initTcl() for each tool
```

Sources: [src/OpenRoad.cc:186-310]()

## Iterative Refinement

The design flow is not strictly sequential. Many stages involve iterative refinement where later stages feed back to earlier stages:

### Optimization Loops

The `rsz::Resizer` tool performs iterative optimization at multiple points in the flow:

| Stage | Resizer Operation | Purpose |
|-------|------------------|---------|
| Post-placement | `repair_design` | Fix max slew, max cap, max fanout violations |
| Post-CTS | `repair_timing -setup` | Meet setup timing by sizing/buffering |
| Post-routing | `repair_timing -hold` | Meet hold timing with delay buffers |
| Optional | `recover_power` | Reduce power by downsizing non-critical paths |

Sources: [README.md:172-195]()

### Feedback Dependencies

```mermaid
graph LR
    subgraph "Iterative Loops"
        GPL["Global Placement<br/>gpl::Replace"]
        RSZ1["Resizer<br/>repair_design"]
        CTS["Clock Tree Synthesis<br/>cts::TritonCTS"]
        RSZ2["Resizer<br/>repair_timing -setup"]
        GRT["Global Routing<br/>grt::GlobalRouter"]
        ANT["Antenna Checker<br/>ant::AntennaChecker"]
        RSZ3["Resizer<br/>repair_timing -hold"]
    end
    
    GPL --> RSZ1
    RSZ1 -.->|"resizes cells"| GPL
    
    RSZ1 --> CTS
    CTS --> RSZ2
    RSZ2 -.->|"resizes cells"| CTS
    
    RSZ2 --> GRT
    GRT --> ANT
    ANT -.->|"inserts diodes/jumpers"| GRT
    
    GRT --> RSZ3
    RSZ3 -.->|"inserts buffers"| GRT
```

Sources: [README.md:172-195](), [src/rsz/README.md]() (inferred from context)

## Command Interface

### Tcl Commands

The design flow is typically executed through Tcl commands. Each stage has dedicated commands:

| Flow Stage | Primary Commands | Defined In |
|------------|-----------------|------------|
| Floorplanning | `initialize_floorplan`, `auto_place_pins` | `ifp::initInitFloorplan()`, `ppl::initIoplacer()` |
| Placement | `global_placement`, `detailed_placement` | `gpl::initReplace()`, `dpl::initOpendp()` |
| CTS | `clock_tree_synthesis` | `cts::initTritonCts()` |
| Routing | `global_route`, `detailed_route` | `grt::initTcl()`, `drt::initTcl()` |
| Optimization | `repair_design`, `repair_timing` | `rsz::initResizer()` |
| Finishing | `filler_placement`, `metal_fill` | `fin::initFinale()` |

Sources: [src/OpenRoad.cc:261-297](), [src/OpenRoad.tcl:1-644]()

### Example Flow Script

A typical flow script demonstrates the stage ordering and command usage:

```tcl
# 1. Floorplanning
initialize_floorplan -die_area "0 0 100 100" -core_area "10 10 90 90"
auto_place_pins -layer metal3

# 2. Placement
global_placement
detailed_placement

# 3. Post-placement optimization
repair_design

# 4. Clock Tree Synthesis
clock_tree_synthesis -root_buf BUFX4 -buf_list BUFX4

# 5. Post-CTS optimization
repair_timing -setup

# 6. Routing
global_route
detailed_route

# 7. Post-routing optimization
repair_timing -hold

# 8. Finishing
metal_fill
extract_parasitics
```

Sources: [test/regression_tests.tcl:1-27](), [src/README.md:112-162]()

## Database Checkpointing

### Reading and Writing Design State

At any point in the flow, the database state can be saved and restored:

```mermaid
flowchart LR
    subgraph "Save Points"
        S1["Post-placement<br/>write_db placed.odb"]
        S2["Post-CTS<br/>write_db cts.odb"]
        S3["Post-routing<br/>write_db routed.odb"]
    end
    
    subgraph "Resume Points"
        R1["read_db placed.odb<br/>Skip to CTS"]
        R2["read_db cts.odb<br/>Skip to routing"]
        R3["read_db routed.odb<br/>Skip to finishing"]
    end
    
    S1 -.-> R1
    S2 -.-> R2
    S3 -.-> R3
```

The `.odb` file format is OpenDB's native binary format containing the complete design state including:
- Technology (LEF layers, vias, sites)
- Library cells (LEF macros)
- Design netlist (instances, nets, pins)
- Physical placement (instance locations, orientations)
- Routing (wire segments, vias)

Sources: [src/OpenRoad.cc:537-583](), [src/OpenRoad.tcl:239-266]()

### Database Access Pattern

All flow stages follow a consistent pattern of database access:

```mermaid
sequenceDiagram
    participant Tool as Flow Stage Tool
    participant DB as odb::dbDatabase
    participant Block as odb::dbBlock
    participant STA as sta::dbSta
    
    Tool->>DB: getChip()
    DB->>Tool: dbChip*
    Tool->>Tool: getBlock()
    Tool->>Block: query instances/nets
    
    Note over Tool: Perform stage algorithm
    
    Tool->>Block: modify instances/nets
    Tool->>STA: updateTiming()
    STA->>Block: read design data
    STA->>Tool: return timing metrics
    
    Tool->>Tool: iterate if needed
```

Sources: [src/OpenRoad.cc:1-749](), [include/ord/OpenRoad.hh:136-299]()

## Related Documentation

- For detailed floorplanning procedures including die initialization and pin placement, see [Floorplanning](#4.1)
- For two-phase placement algorithms (global and detailed), see [Placement](#4.2)
- For clock distribution network construction, see [Clock Tree Synthesis](#4.3)
- For global and detailed routing algorithms, see [Routing](#4.4)
- For timing repair and optimization techniques, see [Design Optimization](#4.5)
- For the application initialization and tool management, see [Architecture and Application Core](#1.1)
- For database schema and object model details, see [Database Schema and Core API](#2.1)

Sources: [README.md:1-368](), [src/README.md:1-642]()

---

# Page: Floorplanning

# Floorplanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ppl/CMakeLists.txt](src/ppl/CMakeLists.txt)
- [src/ppl/include/ppl/IOPlacer.h](src/ppl/include/ppl/IOPlacer.h)
- [src/ppl/include/ppl/MakeIoplacer.h](src/ppl/include/ppl/MakeIoplacer.h)
- [src/ppl/include/ppl/Parameters.h](src/ppl/include/ppl/Parameters.h)
- [src/ppl/src/AbstractIOPlacerRenderer.h](src/ppl/src/AbstractIOPlacerRenderer.h)
- [src/ppl/src/Core.cpp](src/ppl/src/Core.cpp)
- [src/ppl/src/Core.h](src/ppl/src/Core.h)
- [src/ppl/src/HungarianMatching.cpp](src/ppl/src/HungarianMatching.cpp)
- [src/ppl/src/HungarianMatching.h](src/ppl/src/HungarianMatching.h)
- [src/ppl/src/IOPlacer-py.i](src/ppl/src/IOPlacer-py.i)
- [src/ppl/src/IOPlacer.cpp](src/ppl/src/IOPlacer.cpp)
- [src/ppl/src/IOPlacer.i](src/ppl/src/IOPlacer.i)
- [src/ppl/src/IOPlacer.tcl](src/ppl/src/IOPlacer.tcl)
- [src/ppl/src/IOPlacerRenderer.cpp](src/ppl/src/IOPlacerRenderer.cpp)
- [src/ppl/src/IOPlacerRenderer.h](src/ppl/src/IOPlacerRenderer.h)
- [src/ppl/src/MakeIoplacer.cpp](src/ppl/src/MakeIoplacer.cpp)
- [src/ppl/src/Netlist.cpp](src/ppl/src/Netlist.cpp)
- [src/ppl/src/Netlist.h](src/ppl/src/Netlist.h)
- [src/ppl/src/SimulatedAnnealing.cpp](src/ppl/src/SimulatedAnnealing.cpp)
- [src/ppl/src/SimulatedAnnealing.h](src/ppl/src/SimulatedAnnealing.h)
- [src/ppl/src/Slots.cpp](src/ppl/src/Slots.cpp)
- [src/ppl/src/Slots.h](src/ppl/src/Slots.h)
- [src/ppl/test/annealing1.defok](src/ppl/test/annealing1.defok)
- [src/ppl/test/annealing1.ok](src/ppl/test/annealing1.ok)
- [src/ppl/test/annealing1.tcl](src/ppl/test/annealing1.tcl)
- [src/ppl/test/annealing2.defok](src/ppl/test/annealing2.defok)
- [src/ppl/test/annealing2.ok](src/ppl/test/annealing2.ok)
- [src/ppl/test/annealing2.tcl](src/ppl/test/annealing2.tcl)
- [src/ppl/test/annealing3.defok](src/ppl/test/annealing3.defok)
- [src/ppl/test/annealing3.ok](src/ppl/test/annealing3.ok)
- [src/ppl/test/annealing3.tcl](src/ppl/test/annealing3.tcl)

</details>



## Purpose and Scope

Floorplanning is the first physical design stage in the OpenROAD RTL-to-GDSII flow. This stage establishes the physical boundaries of the chip, defines the placement regions for standard cells and macros, positions I/O pins, creates the power distribution network, and inserts required physical-only cells. Floorplanning transforms a synthesized netlist into a physically-constrained design ready for placement.

This document covers the overall floorplanning stage and its constituent operations. For detailed information on specific sub-stages:
- For I/O pin placement algorithms and constraints, see [IO Placement](#4.1.1)
- For power distribution network generation, see [Power Distribution Network](#4.7)

**Sources:** [README.md:167-171]()

## Floorplanning Stage Overview

The floorplanning stage consists of four primary operations executed sequentially:

1. **Floorplan Initialization** - Defines chip dimensions, utilization, and placement boundaries
2. **I/O Pin Placement** - Positions primary input/output pins on the die boundary
3. **Power Distribution Network (PDN) Generation** - Creates power grid infrastructure
4. **Physical Cell Insertion** - Adds tapcells, welltie cells, and endcaps

The OpenROAD application orchestrates these operations through the `OpenRoad` singleton, which manages tool initialization and data flow between components. Each operation modifies the `OpenDB` database, building incrementally on previous stages.

**Sources:** [README.md:167-171](), [README.md:138-144]()

### Floorplanning Data Flow

```mermaid
graph TB
    subgraph "Inputs"
        NETLIST["Synthesized Netlist<br/>(Verilog)"]
        LIBS["Technology Libraries<br/>(LEF/Liberty)"]
        CONSTRAINTS["Design Constraints<br/>(SDC)"]
        FP_CONFIG["Floorplan Configuration<br/>(utilization, aspect ratio)"]
    end
    
    subgraph "Floorplan Initialization"
        INIT["Floorplan Init Commands<br/>(initialize_floorplan)"]
        DIE_AREA["Die Area Definition<br/>(odb::dbBlock)"]
        CORE_AREA["Core Area Definition<br/>(odb::dbRow)"]
        TRACKS["Track Grid Setup<br/>(odb::dbTech)"]
    end
    
    subgraph "IO Placement"
        PPL["ppl::IOPlacer"]
        IO_PINS["odb::dbBTerm Placement"]
    end
    
    subgraph "PDN Generation"
        PDN["pdn::PdnGen"]
        POWER_NETS["Power Grid<br/>(odb::dbSWire)"]
    end
    
    subgraph "Physical Cell Insertion"
        TAP["Tapcell Insertion<br/>(tap)"]
        ENDCAP["Endcap Insertion<br/>(tapcell)"]
        PHYS_CELLS["odb::dbInst<br/>(physical-only)"]
    end
    
    subgraph "Database"
        ODB["OpenDB<br/>(odb::dbDatabase)"]
    end
    
    NETLIST --> INIT
    LIBS --> INIT
    FP_CONFIG --> INIT
    
    INIT --> DIE_AREA
    INIT --> CORE_AREA
    INIT --> TRACKS
    
    DIE_AREA --> ODB
    CORE_AREA --> ODB
    TRACKS --> ODB
    
    ODB --> PPL
    CONSTRAINTS --> PPL
    PPL --> IO_PINS
    IO_PINS --> ODB
    
    ODB --> PDN
    LIBS --> PDN
    PDN --> POWER_NETS
    POWER_NETS --> ODB
    
    ODB --> TAP
    ODB --> ENDCAP
    TAP --> PHYS_CELLS
    ENDCAP --> PHYS_CELLS
    PHYS_CELLS --> ODB
```

**Sources:** [README.md:138-144](), [README.md:167-171]()

## Floorplan Initialization

Floorplan initialization defines the physical boundaries and grid structure for the chip design. This operation creates the foundational spatial framework that all subsequent physical design stages reference.

### Die Area and Core Area

The die area represents the total silicon area including the seal ring and I/O cells. The core area is the interior region available for standard cell placement and routing. OpenDB stores these geometries in the `odb::dbBlock` object:

- **Die Area**: Outer boundary defined by coordinates, typically specified via the `initialize_floorplan` Tcl command
- **Core Area**: Interior placement region, automatically calculated based on utilization target or explicitly specified
- **Rows**: Placement rows for standard cells created as `odb::dbRow` objects with specific site definitions from the technology LEF

### Utilization Calculation

The utilization factor determines how tightly standard cells pack into the core area:

```
core_area = (total_cell_area / utilization) + macro_area
```

Lower utilization (e.g., 30-50%) provides more whitespace for routing, while higher utilization (60-80%) maximizes area efficiency but may create congestion during routing.

### Track Grid Initialization

The track grid defines the legal routing positions on each metal layer. Track information from the technology LEF is loaded into `odb::dbTech` and instantiated in the design block. The track grid specifies:

- Pitch and offset for horizontal/vertical tracks on each layer
- Preferred routing direction per layer
- Via definitions for interlayer connections

**Sources:** [README.md:168]()

## Macro Placement

While detailed placement of standard cells occurs in the placement stage (see [Placement](#4.2)), hard macros (RAMs, analog blocks, embedded IP) are typically positioned during floorplanning. Macro placement significantly impacts routing congestion and timing, as macros create blockages and pin access constraints.

OpenROAD supports both manual macro placement through Tcl commands and automatic macro placement. The macro placer considers:

- Macro-to-macro spacing constraints
- Channel widths for routing
- Halo/keepout regions around macros
- Preferred orientations for power grid alignment

Macro placement information is stored in `odb::dbInst` objects with fixed placement status, preventing subsequent placement stages from moving these cells.

**Sources:** [README.md:173]()

## I/O Pin Placement

I/O pin placement positions the primary inputs and outputs (represented as `odb::dbBTerm` objects) on the die boundary. This operation significantly affects wirelength, timing, and routability for signals connecting to pads or chip boundaries.

The `ppl::IOPlacer` module provides multiple placement strategies:

- Random placement for initial floorplan exploration
- Timing-driven placement using connectivity and timing constraints
- Hungarian algorithm matching for optimal assignment
- Simulated annealing for global optimization
- User-specified constraints for fixed pin locations

Detailed documentation of the I/O placement algorithms, parameters, and constraint handling is provided in [IO Placement](#4.1.1).

**Sources:** [README.md:169](), [README.md:140](), [README.md:147]()

## Power Distribution Network Generation

The Power Distribution Network (PDN) creates the metal grid that distributes power (`VDD`) and ground (`VSS`) throughout the chip. The `pdn::PdnGen` module generates power stripes, rails, and vias according to technology rules and design requirements.

The PDN typically consists of:

- **Power rails**: Standard cell height rails on lower metal layers connecting to cell power pins
- **Power stripes**: Vertical and horizontal stripes on upper metal layers forming a grid
- **Power rings**: Optional rings around the die periphery or macro boundaries
- **Vias**: Connections between metal layers ensuring low-resistance power delivery

PDN generation must occur after macro placement but before standard cell placement, as the power grid interacts with both. The generated power distribution is stored as special nets with `odb::dbSWire` routing geometries.

Comprehensive documentation of PDN generation, configuration, and grid patterns is available in [Power Distribution Network](#4.7).

**Sources:** [README.md:171](), [README.md:144]()

## Tapcell and Welltie Insertion

Tapcells (substrate contacts) and welltie cells are physical-only cells required for proper substrate biasing and latch-up prevention in CMOS technology. These cells do not appear in the logical netlist but must be inserted at regular intervals across the chip.

### Tapcell Requirements

Tapcells provide a low-resistance connection from the substrate to the power rail, preventing substrate noise and ensuring proper transistor body biasing. Technology design rules specify:

- Maximum distance between tapcells (typically 10-30 µm)
- Minimum spacing to other cells
- Required power/ground connections

### Insertion Strategy

The tapcell insertion operation (`tapcell` command in OpenROAD) places physical-only instances (`odb::dbInst` with `isPhysicalOnly()` flag) in a regular pattern across the core area. The algorithm:

1. Calculates required tapcell density from technology rules
2. Creates a grid pattern respecting row structure
3. Inserts tapcells as fixed instances
4. Connects tapcell power pins to the PDN

### Endcap Cells

Endcap cells are placed at the ends of each placement row to:

- Terminate N-well and P-well regions properly
- Meet DRC requirements for row boundaries
- Prevent lithography issues at row edges

Endcap insertion typically occurs simultaneously with tapcell insertion using the same command infrastructure.

**Sources:** [README.md:170](), [README.md:143]()

## Database Representation

All floorplan data is stored in the OpenDB database (`odb::dbDatabase`), which serves as the central repository for physical design information. The floorplanning stage creates and modifies the following OpenDB objects:

| OpenDB Object | Floorplan Data |
|---------------|----------------|
| `odb::dbBlock` | Die area, core area, chip-level geometry |
| `odb::dbRow` | Standard cell placement rows with site definitions |
| `odb::dbTrackGrid` | Routing track grids per metal layer |
| `odb::dbBTerm` | I/O pin locations and orientations |
| `odb::dbInst` | Macro placements and physical-only cells (tapcells, endcaps) |
| `odb::dbSWire` | PDN routing geometry (power stripes and rails) |
| `odb::dbTech` | Technology information (LEF data, design rules) |

The database maintains referential integrity between objects. For example, `odb::dbInst` objects reference `odb::dbMaster` (cell definitions from LEF), and placement coordinates are validated against row definitions.

**Sources:** Based on OpenDB schema understanding from architectural diagrams

## Integration with Subsequent Stages

The floorplan establishes spatial and electrical constraints that subsequent stages must respect:

### To Global Placement

- Die and core boundaries define the legal placement region
- Pre-placed macros create blockages
- I/O pin locations influence wirelength optimization
- Tapcells reduce available row capacity

Global placement (see [Global Placement](#4.2.1)) reads the floorplan constraints from OpenDB and positions standard cells while respecting these boundaries and blockages.

### To Routing

- Track grid defines legal routing positions
- PDN occupies routing resources on certain layers
- Macro blockages create routing obstacles
- I/O pin positions determine routing entry/exit points

The global router (see [Global Routing](#4.4.1)) uses floorplan information to construct its routing graph and avoid conflicts with pre-existing metal.

**Sources:** [README.md:172-188]()

## Floorplan Quality Metrics

Evaluating floorplan quality helps identify potential problems before investing time in detailed placement and routing:

### Spatial Metrics

- **Utilization**: Ratio of cell area to core area (target: 40-70% for routability)
- **Aspect Ratio**: Width-to-height ratio (values near 1.0 reduce wirelength)
- **Macro Distribution**: Even spacing prevents congestion hotspots

### Electrical Metrics

- **I/O-to-Core Distance**: Average distance from I/O pins to connected logic
- **PDN Resistance**: IR drop estimates based on grid density
- **Power Domain Isolation**: Proper separation for multi-voltage designs

### Predictive Metrics

- **Estimated Wirelength**: Half-perimeter wirelength (HPWL) of nets
- **Routability Estimation**: Early congestion prediction
- **Timing Feasibility**: Rough timing analysis assuming minimum delay

These metrics can be computed after floorplan completion using OpenSTA for timing analysis and OpenDB queries for geometric properties.

**Sources:** Based on standard physical design methodology

## Tcl Command Interface

OpenROAD provides Tcl commands for floorplan operations. While specific command syntax and parameters are documented in tool-specific pages, the typical command sequence is:

1. `initialize_floorplan` - Set die/core area and utilization
2. `place_pins` or `auto_place_pins` - Position I/O pins (see [IO Placement](#4.1.1))
3. `pdngen` - Generate power distribution network (see [Power Distribution Network](#4.7))
4. `tapcell` - Insert substrate contacts and endcaps

These commands modify the OpenDB database in place, with each operation building on the previous state. The `OpenRoad` singleton coordinates command execution and maintains consistency between the database and tool states.

**Sources:** [README.md:138-144](), [README.md:346-351]()

## Floorplanning Tool Architecture

```mermaid
graph TB
    subgraph "OpenROAD Core"
        OPENROAD["OpenRoad Singleton<br/>(tool orchestrator)"]
        ODB["OpenDB Database<br/>(odb::dbDatabase)"]
    end
    
    subgraph "Floorplan Operations"
        FP_INIT["Floorplan Initialization<br/>(Tcl: initialize_floorplan)"]
        PPL_MOD["I/O Placer Module<br/>(ppl::IOPlacer)"]
        PDN_MOD["PDN Generator Module<br/>(pdn::PdnGen)"]
        TAP_MOD["Tapcell Inserter<br/>(Tcl: tapcell)"]
    end
    
    subgraph "Database Objects Created"
        BLOCK["odb::dbBlock<br/>(die/core area)"]
        ROWS["odb::dbRow<br/>(placement rows)"]
        TRACKS["odb::dbTrackGrid<br/>(routing tracks)"]
        BTERMS["odb::dbBTerm<br/>(I/O pins)"]
        SWIRES["odb::dbSWire<br/>(power grid)"]
        INSTS["odb::dbInst<br/>(macros, tapcells)"]
    end
    
    subgraph "Downstream Consumers"
        GPL["Global Placement<br/>(gpl::Replace)"]
        GRT["Global Routing<br/>(grt::GlobalRouter)"]
        DPL["Detailed Placement<br/>(dpl::Opendp)"]
    end
    
    OPENROAD --> FP_INIT
    OPENROAD --> PPL_MOD
    OPENROAD --> PDN_MOD
    OPENROAD --> TAP_MOD
    
    FP_INIT --> BLOCK
    FP_INIT --> ROWS
    FP_INIT --> TRACKS
    
    PPL_MOD --> BTERMS
    PDN_MOD --> SWIRES
    TAP_MOD --> INSTS
    
    BLOCK --> ODB
    ROWS --> ODB
    TRACKS --> ODB
    BTERMS --> ODB
    SWIRES --> ODB
    INSTS --> ODB
    
    ODB --> GPL
    ODB --> GRT
    ODB --> DPL
    
    BLOCK -.->|"defines boundaries"| GPL
    BTERMS -.->|"I/O locations"| GPL
    INSTS -.->|"macro blockages"| GPL
    TRACKS -.->|"routing grid"| GRT
    SWIRES -.->|"PDN blockages"| GRT
```

**Sources:** Based on architectural understanding from high-level diagrams, [README.md:167-171]()

## Floorplan Exploration and Iteration

Physical design often requires multiple floorplan iterations to achieve optimal quality-of-results (QoR). OpenROAD supports rapid floorplan exploration through:

### Fast Iteration Cycle

1. Modify floorplan parameters (utilization, aspect ratio, I/O positions)
2. Re-run floorplan initialization
3. Execute quick placement (global placement only)
4. Evaluate metrics (wirelength, congestion estimates)
5. Adjust and repeat

The database-centric architecture allows fast modification without re-running synthesis, enabling designers to explore the floorplan solution space efficiently.

### Hierarchical Floorplanning

For large designs, OpenROAD supports hierarchical floorplanning through `odb::dbModule` and `odb::dbModInst` (see [Hierarchical Design Support](#2.2)). This allows:

- Independent floorplanning of sub-modules
- Hierarchical macro placement
- Partition-based optimization
- Reduced runtime for large designs

### Scripting and Automation

The Tcl and Python APIs (see [TCL and Python APIs](#3.3)) enable automated floorplan generation and parameter sweeps. Scripts can:

- Read floorplan parameters from configuration files
- Generate multiple floorplan variants
- Run comparative analysis
- Select optimal configuration based on metrics

**Sources:** [README.md:114-126]()

## Summary

Floorplanning establishes the physical foundation for all subsequent physical design stages in OpenROAD. The stage encompasses die area definition, I/O pin placement, power distribution network generation, and physical cell insertion. All floorplan data is stored in the OpenDB database, providing a consistent interface for downstream tools.

The modular architecture separates concerns: floorplan initialization handles geometry, `ppl::IOPlacer` optimizes pin locations, `pdn::PdnGen` creates power infrastructure, and dedicated commands insert physical-only cells. This separation enables flexible flow control while maintaining data consistency through the central OpenDB repository.

For detailed information on specific floorplan operations:
- I/O placement algorithms and optimization: [IO Placement](#4.1.1)
- Power grid generation and configuration: [Power Distribution Network](#4.7)
- Global placement with floorplan constraints: [Global Placement](#4.2.1)

**Sources:** [README.md:167-171](), [README.md:138-144]()

---

# Page: IO Placement

# IO Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ppl/CMakeLists.txt](src/ppl/CMakeLists.txt)
- [src/ppl/include/ppl/IOPlacer.h](src/ppl/include/ppl/IOPlacer.h)
- [src/ppl/include/ppl/MakeIoplacer.h](src/ppl/include/ppl/MakeIoplacer.h)
- [src/ppl/include/ppl/Parameters.h](src/ppl/include/ppl/Parameters.h)
- [src/ppl/src/AbstractIOPlacerRenderer.h](src/ppl/src/AbstractIOPlacerRenderer.h)
- [src/ppl/src/Core.cpp](src/ppl/src/Core.cpp)
- [src/ppl/src/Core.h](src/ppl/src/Core.h)
- [src/ppl/src/HungarianMatching.cpp](src/ppl/src/HungarianMatching.cpp)
- [src/ppl/src/HungarianMatching.h](src/ppl/src/HungarianMatching.h)
- [src/ppl/src/IOPlacer-py.i](src/ppl/src/IOPlacer-py.i)
- [src/ppl/src/IOPlacer.cpp](src/ppl/src/IOPlacer.cpp)
- [src/ppl/src/IOPlacer.i](src/ppl/src/IOPlacer.i)
- [src/ppl/src/IOPlacer.tcl](src/ppl/src/IOPlacer.tcl)
- [src/ppl/src/IOPlacerRenderer.cpp](src/ppl/src/IOPlacerRenderer.cpp)
- [src/ppl/src/IOPlacerRenderer.h](src/ppl/src/IOPlacerRenderer.h)
- [src/ppl/src/MakeIoplacer.cpp](src/ppl/src/MakeIoplacer.cpp)
- [src/ppl/src/Netlist.cpp](src/ppl/src/Netlist.cpp)
- [src/ppl/src/Netlist.h](src/ppl/src/Netlist.h)
- [src/ppl/src/SimulatedAnnealing.cpp](src/ppl/src/SimulatedAnnealing.cpp)
- [src/ppl/src/SimulatedAnnealing.h](src/ppl/src/SimulatedAnnealing.h)
- [src/ppl/src/Slots.cpp](src/ppl/src/Slots.cpp)
- [src/ppl/src/Slots.h](src/ppl/src/Slots.h)
- [src/ppl/test/annealing1.defok](src/ppl/test/annealing1.defok)
- [src/ppl/test/annealing1.ok](src/ppl/test/annealing1.ok)
- [src/ppl/test/annealing1.tcl](src/ppl/test/annealing1.tcl)
- [src/ppl/test/annealing2.defok](src/ppl/test/annealing2.defok)
- [src/ppl/test/annealing2.ok](src/ppl/test/annealing2.ok)
- [src/ppl/test/annealing2.tcl](src/ppl/test/annealing2.tcl)
- [src/ppl/test/annealing3.defok](src/ppl/test/annealing3.defok)
- [src/ppl/test/annealing3.ok](src/ppl/test/annealing3.ok)
- [src/ppl/test/annealing3.tcl](src/ppl/test/annealing3.tcl)

</details>



This document covers the IO pin placement system in OpenROAD, which determines optimal positions for I/O pins on the die boundary. The system provides two primary algorithms: Hungarian matching for optimal assignment and simulated annealing for complex optimization scenarios. For information about global and detailed placement of standard cells, see [Placement](#4.2).

## System Overview

The IO placement system operates on the die boundary, placing I/O pins at valid routing track positions while minimizing wire length (HPWL) and satisfying design constraints. The system supports pin grouping, mirrored pin pairs, and both automatic and manual placement modes.

```mermaid
graph TB
    subgraph "IOPlacer System Architecture"
        IOPlacer["IOPlacer<br/>Main Controller"]
        
        subgraph "Data Structures"
            Netlist["Netlist<br/>IO pins & connectivity"]
            Core["Core<br/>Die boundary & tracks"]
            Slots["Slots<br/>Valid pin positions"]
            Sections["Sections<br/>Grouped slots"]
        end
        
        subgraph "Placement Algorithms"
            Hungarian["HungarianMatching<br/>Optimal assignment"]
            Annealing["SimulatedAnnealing<br/>Heuristic optimization"]
        end
        
        subgraph "Configuration"
            Parameters["Parameters<br/>User settings"]
            Constraints["Constraints<br/>Pin restrictions"]
        end
        
        subgraph "External Interfaces"
            TCL["TCL Commands<br/>place_pins, place_pin"]
            ODB["OpenDB<br/>Database access"]
        end
    end
    
    TCL --> IOPlacer
    IOPlacer --> Netlist
    IOPlacer --> Core
    IOPlacer --> Slots
    IOPlacer --> Sections
    IOPlacer --> Hungarian
    IOPlacer --> Annealing
    IOPlacer --> Parameters
    IOPlacer --> Constraints
    IOPlacer --> ODB
    
    Netlist --> Hungarian
    Netlist --> Annealing
    Slots --> Hungarian
    Slots --> Annealing
    Core --> Slots
    Sections --> Hungarian
```

Sources: [src/ppl/include/ppl/IOPlacer.h:83-286](), [src/ppl/src/IOPlacer.cpp:37-52]()

## Core Data Structures

### Slots and Sections

The system discretizes the die boundary into valid pin placement positions called slots. Slots are grouped into sections for efficient assignment processing.

```mermaid
graph TB
    subgraph "Slot Generation Process"
        Core["Core<br/>getBoundary(), tracks"]
        LayerInfo["Layer Information<br/>hor_layers_, ver_layers_"]
        
        FindSlots["findSlots()<br/>Generate slot positions"]
        DefineSlots["defineSlots()<br/>Create slot vector"]
        
        CreateSections["createSections()<br/>Group slots"]
        
        Slots["Slot[]<br/>pos, layer, edge, blocked"]
        Sections["Section[]<br/>pin_indices, begin_slot, end_slot"]
    end
    
    Core --> FindSlots
    LayerInfo --> FindSlots
    FindSlots --> DefineSlots
    DefineSlots --> Slots
    Slots --> CreateSections
    CreateSections --> Sections
    
    subgraph "Slot Properties"
        SlotStruct["Slot {<br/>  blocked: bool<br/>  used: bool<br/>  pos: Point<br/>  layer: int<br/>  edge: Edge<br/>}"]
    end
    
    subgraph "Section Properties" 
        SectionStruct["Section {<br/>  pin_indices: vector<int><br/>  begin_slot: int<br/>  end_slot: int<br/>  num_slots: int<br/>  edge: Edge<br/>}"]
    end
```

Sources: [src/ppl/src/Slots.h:54-80](), [src/ppl/src/IOPlacer.cpp:674-900](), [src/ppl/src/IOPlacer.cpp:1010-1019]()

### IOPin and Netlist Management

The `Netlist` class manages I/O pins and their connectivity information, which drives the HPWL optimization.

```mermaid
graph LR
    subgraph "Pin Data Flow"
        DBTerms["odb::dbBTerm*<br/>Database pins"]
        
        IOPin["IOPin<br/>pos, direction, layer"]
        InstancePin["InstancePin<br/>internal connectivity"]
        
        NetlistClass["Netlist<br/>io_pins_, inst_pins_"]
        
        HPWL["computeIONetHPWL()<br/>Wire length calculation"]
    end
    
    DBTerms --> IOPin
    IOPin --> NetlistClass
    InstancePin --> NetlistClass
    NetlistClass --> HPWL
    
    subgraph "Pin Attributes"
        PinProps["IOPin properties:<br/>• position (x,y)<br/>• direction (I/O/INOUT)<br/>• layer assignment<br/>• group membership<br/>• constraint assignment<br/>• mirrored pair"]
    end
```

Sources: [src/ppl/src/Netlist.h:50-144](), [src/ppl/src/Netlist.cpp:19-26](), [src/ppl/src/Netlist.cpp:100-122]()

## Placement Algorithms

### Hungarian Matching Algorithm

The default algorithm provides optimal pin-to-slot assignment by solving the assignment problem using the Hungarian algorithm (Munkres algorithm).

```mermaid
graph TB
    subgraph "Hungarian Matching Workflow"
        Section["Section<br/>pin_indices, slots"]
        
        CreateMatrix["createMatrix()<br/>Build cost matrix"]
        CostMatrix["hungarian_matrix_<br/>[slots][pins] = HPWL"]
        
        Solve["hungarian_solver_.solve()<br/>Munkres algorithm"]
        Assignment["assignment_<br/>slot assignments"]
        
        GetFinal["getFinalAssignment()<br/>Apply to IOPins"]
        
        section_pins["section.pin_indices"]
        slots_range["begin_slot to end_slot"]
    end
    
    Section --> CreateMatrix
    section_pins --> CreateMatrix
    slots_range --> CreateMatrix
    CreateMatrix --> CostMatrix
    CostMatrix --> Solve
    Solve --> Assignment
    Assignment --> GetFinal
    
    subgraph "Cost Calculation"
        HPWL["netlist_->computeIONetHPWL()<br/>Wire length cost"]
        Mirrored["getMirroredPinCost()<br/>Mirrored pair cost"]
        TotalCost["total_cost = HPWL + mirrored_cost"]
    end
    
    CreateMatrix --> HPWL
    CreateMatrix --> Mirrored
    HPWL --> TotalCost
    Mirrored --> TotalCost
```

Sources: [src/ppl/src/HungarianMatching.cpp:46-94](), [src/ppl/src/HungarianMatching.cpp:101-149](), [src/ppl/src/munkres/src/Hungarian.cpp:26-59]()

### Simulated Annealing Algorithm

For complex scenarios with many constraints or when seeking alternative solutions, the simulated annealing algorithm provides a heuristic approach.

```mermaid
graph TB
    subgraph "Simulated Annealing Process"
        Init["init()<br/>Set temperature, iterations"]
        RandomAssign["randomAssignment()<br/>Initial solution"]
        
        TempLoop["Temperature Loop<br/>max_iterations_"]
        PerturbLoop["Perturbation Loop<br/>perturb_per_iter_"]
        
        Perturb["perturbAssignment()<br/>• swapPins()<br/>• movePinToFreeSlot()<br/>• moveGroup()"]
        
        Accept["Accept/Reject<br/>Metropolis criterion"]
        Cool["Cool temperature<br/>T *= alpha_"]
        
        GetResult["getAssignment()<br/>Final pin positions"]
    end
    
    Init --> RandomAssign
    RandomAssign --> TempLoop
    TempLoop --> PerturbLoop
    PerturbLoop --> Perturb
    Perturb --> Accept
    Accept --> PerturbLoop
    PerturbLoop --> Cool
    Cool --> TempLoop
    TempLoop --> GetResult
    
    subgraph "Perturbation Types"
        SwapPins["swapPins()<br/>Exchange two pins"]
        MoveSingle["movePinToFreeSlot()<br/>Relocate single pin"]
        MoveGroup["moveGroup()<br/>Relocate pin group"]
        ShiftGroup["shiftGroup()<br/>Slide group position"]
    end
    
    Perturb --> SwapPins
    Perturb --> MoveSingle
    Perturb --> MoveGroup
    Perturb --> ShiftGroup
```

Sources: [src/ppl/src/SimulatedAnnealing.cpp:52-126](), [src/ppl/src/SimulatedAnnealing.cpp:363-382](), [src/ppl/src/SimulatedAnnealing.cpp:384-439]()

## Constraint Management

The system supports various constraint types to control pin placement behavior.

| Constraint Type | Description | Implementation |
|----------------|-------------|----------------|
| **Edge Constraints** | Restrict pins to specific die edges | `Interval` with `Edge` enum |
| **Position Constraints** | Define allowed coordinate ranges | `Constraint` with `interval` |
| **Pin Groups** | Keep related pins together | `PinGroupByIndex` in `Netlist` |
| **Mirrored Pairs** | Symmetric pin placement | `IOPin::mirror_pin_idx_` |
| **Layer Restrictions** | Specify routing layers | `hor_layers_`, `ver_layers_` |

```mermaid
graph TB
    subgraph "Constraint Processing"
        DBConstraints["Database Constraints<br/>dbBTerm regions"]
        
        InitConstraints["initConstraints()<br/>Parse DB constraints"]
        Constraints["constraints_<br/>vector<Constraint>"]
        
        CreateConstraintSections["createSectionsPerConstraint()<br/>Map to slots"]
        ConstraintSections["constraint.sections<br/>Valid slot ranges"]
        
        AssignConstrained["assignConstrainedPinsToSections()<br/>Apply constraints"]
    end
    
    DBConstraints --> InitConstraints
    InitConstraints --> Constraints
    Constraints --> CreateConstraintSections
    CreateConstraintSections --> ConstraintSections
    ConstraintSections --> AssignConstrained
    
    subgraph "Constraint Structure"
        ConstraintDef["Constraint {<br/>  pin_list: PinSet<br/>  direction: Direction<br/>  interval: Interval<br/>  sections: vector<Section><br/>  first_slot, last_slot: int<br/>}"]
    end
```

Sources: [src/ppl/src/Slots.h:82-111](), [src/ppl/src/IOPlacer.cpp:1049-1070](), [src/ppl/src/IOPlacer.cpp:936-990]()

## Main Execution Flow

The IO placement process follows a structured workflow from initialization to final pin commitment.

```mermaid
graph TB
    subgraph "IOPlacer Execution Flow"
        Start["place_pins command"]
        
        Init["initNetlistAndCore()<br/>Setup data structures"]
        DefineSlots["defineSlots()<br/>Generate valid positions"]
        
        InitConstraints["initConstraints()<br/>Process user constraints"]
        CreateSections["createSections()<br/>Group slots"]
        
        ChooseAlgorithm{"Algorithm Choice"}
        
        Hungarian["runHungarianMatching()<br/>Optimal assignment"]
        Annealing["runAnnealing()<br/>Heuristic optimization"]
        
        Commit["commitIOPlacementToDB()<br/>Update database"]
        Cleanup["clear()<br/>Reset state"]
    end
    
    Start --> Init
    Init --> DefineSlots
    DefineSlots --> InitConstraints
    InitConstraints --> CreateSections
    CreateSections --> ChooseAlgorithm
    
    ChooseAlgorithm -->|"-annealing flag"| Annealing
    ChooseAlgorithm -->|"default"| Hungarian
    
    Hungarian --> Commit
    Annealing --> Commit
    Commit --> Cleanup
    
    subgraph "Hungarian Details"
        HungInit["assignPinsToSections()"]
        HungGroups["findAssignmentForGroups()"]
        HungSingle["findAssignment()"]
        HungResult["getFinalAssignment()"]
    end
    
    Hungarian --> HungInit
    HungInit --> HungGroups
    HungGroups --> HungSingle
    HungSingle --> HungResult
```

Sources: [src/ppl/src/IOPlacer.tcl:222-369](), [src/ppl/src/IOPlacer.cpp:125-130](), [src/ppl/src/IOPlacer.cpp:1400-1500]()

## Configuration Parameters

The system provides extensive configuration through the `Parameters` class and TCL commands.

| Parameter | TCL Command | Purpose | Default |
|-----------|-------------|---------|---------|
| **Layer Assignment** | `-hor_layers`, `-ver_layers` | Specify routing layers | Required |
| **Minimum Distance** | `-min_distance` | Pin spacing | 2 tracks |
| **Corner Avoidance** | `-corner_avoidance` | Die corner offset | 1μm |
| **Pin Grouping** | `-group_pins` | Group related pins | None |
| **Annealing Config** | `set_simulated_annealing` | Algorithm parameters | Default values |
| **Pin Dimensions** | `set_pin_length`, `set_pin_thick_multiplier` | Physical pin size | Layer defaults |

```mermaid
graph TB
    subgraph "Parameter Flow"
        TCLCommands["TCL Commands<br/>place_pins, set_*"]
        Parameters["Parameters class<br/>Store configuration"]
        
        IOPlacerConfig["IOPlacer<br/>getParameters()"]
        AlgorithmConfig["Algorithm Configuration<br/>Hungarian vs Annealing"]
        
        SlotGeneration["Slot Generation<br/>Apply spacing, avoidance"]
        Placement["Pin Placement<br/>Execute algorithm"]
    end
    
    TCLCommands --> Parameters
    Parameters --> IOPlacerConfig
    IOPlacerConfig --> AlgorithmConfig
    IOPlacerConfig --> SlotGeneration
    AlgorithmConfig --> Placement
    SlotGeneration --> Placement
```

Sources: [src/ppl/include/ppl/Parameters.h:10-94](), [src/ppl/src/IOPlacer.tcl:209-369](), [src/ppl/src/IOPlacer.tcl:61-96]()

---

# Page: Placement

# Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dpl/CMakeLists.txt](src/dpl/CMakeLists.txt)
- [src/dpl/include/dpl/Opendp.h](src/dpl/include/dpl/Opendp.h)
- [src/dpl/src/CheckPlacement.cpp](src/dpl/src/CheckPlacement.cpp)
- [src/dpl/src/DecapPlacement.cpp](src/dpl/src/DecapPlacement.cpp)
- [src/dpl/src/FillerPlacement.cpp](src/dpl/src/FillerPlacement.cpp)
- [src/dpl/src/MakeOpendp.cpp](src/dpl/src/MakeOpendp.cpp)
- [src/dpl/src/Opendp.cpp](src/dpl/src/Opendp.cpp)
- [src/dpl/src/Opendp.i](src/dpl/src/Opendp.i)
- [src/dpl/src/Opendp.tcl](src/dpl/src/Opendp.tcl)
- [src/dpl/src/Place.cpp](src/dpl/src/Place.cpp)
- [src/dpl/src/dbToOpendp.cpp](src/dpl/src/dbToOpendp.cpp)
- [src/drt/CMakeLists.txt](src/drt/CMakeLists.txt)
- [src/gpl/CMakeLists.txt](src/gpl/CMakeLists.txt)
- [src/gpl/README.md](src/gpl/README.md)
- [src/gpl/include/gpl/Replace.h](src/gpl/include/gpl/Replace.h)
- [src/gpl/src/initialPlace.cpp](src/gpl/src/initialPlace.cpp)
- [src/gpl/src/initialPlace.h](src/gpl/src/initialPlace.h)
- [src/gpl/src/nesterovBase.cpp](src/gpl/src/nesterovBase.cpp)
- [src/gpl/src/nesterovBase.h](src/gpl/src/nesterovBase.h)
- [src/gpl/src/nesterovPlace.cpp](src/gpl/src/nesterovPlace.cpp)
- [src/gpl/src/nesterovPlace.h](src/gpl/src/nesterovPlace.h)
- [src/gpl/src/placerBase.cpp](src/gpl/src/placerBase.cpp)
- [src/gpl/src/placerBase.h](src/gpl/src/placerBase.h)
- [src/gpl/src/replace.cpp](src/gpl/src/replace.cpp)
- [src/gpl/src/replace.i](src/gpl/src/replace.i)
- [src/gpl/src/replace.tcl](src/gpl/src/replace.tcl)
- [src/gpl/src/routeBase.cpp](src/gpl/src/routeBase.cpp)
- [src/gpl/src/routeBase.h](src/gpl/src/routeBase.h)
- [src/gpl/src/solver.cpp](src/gpl/src/solver.cpp)
- [src/gpl/src/solver.h](src/gpl/src/solver.h)
- [src/gpl/src/timingBase.cpp](src/gpl/src/timingBase.cpp)
- [src/gpl/src/timingBase.h](src/gpl/src/timingBase.h)
- [src/grt/CMakeLists.txt](src/grt/CMakeLists.txt)
- [src/grt/include/grt/MakeGlobalRouter.h](src/grt/include/grt/MakeGlobalRouter.h)
- [src/grt/src/MakeGlobalRouter.cpp](src/grt/src/MakeGlobalRouter.cpp)

</details>



Placement determines the physical locations of standard cells on the chip. The placement stage minimizes wirelength while satisfying timing constraints, density requirements, and design rules. OpenROAD's placement system consists of two sequential phases: Global Placement (GPL module implementing RePlAce) and Detailed Placement (DPL module implementing OpenDP).

## Overview

The placement flow executes in two distinct phases:

1. **Global Placement** (page 4.2.1): Optimizes wirelength and density using analytic methods based on Nesterov's optimization. Produces overlapping cell positions that approximate the final solution.

2. **Detailed Placement** (page 4.2.2): Legalizes the global placement solution by aligning cells to placement rows and sites, eliminating overlaps, and minimizing displacement from the global placement positions.

**Placement Flow**

```mermaid
flowchart LR
    Input["Floorplan\nwith netlist"] --> GPL["Global Placement\ngpl::Replace"]
    GPL --> |"overlapping positions"| DPL["Detailed Placement\ndpl::Opendp"]
    DPL --> |"legal placement"| Output["CTS/Routing"]
    
    subgraph "Optional Iterations"
        RSZ["rsz::Resizer\nrepair_design"]
        DPL --> RSZ
        RSZ --> GPL
    end
```

Sources: [src/gpl/README.md:1-16](), [src/dpl/README.md:1-20]()
</thinking>

The placement stage in OpenROAD-flow-scripts typically includes resizing and buffering between global and detailed placement to fix design rule violations. The `repair_design` command from the Resizer tool may trigger re-execution of global placement if significant netlist changes occur.

Sources: [README.md:145-150]()

## Global Placement

Global placement uses the RePlAce algorithm (implemented in the `gpl::Replace` class) to determine approximate cell positions. RePlAce is an analytic placer based on Nesterov's optimization method that minimizes a combined objective function of wirelength and density.

**Global Placement Data Flow**

```mermaid
flowchart TB
    ODB["odb::dbBlock\nNetlist + Floorplan"] --> Replace["gpl::Replace\nOrchestrator"]
    Replace --> PlacerBase["PlacerBaseCommon\nInstance Management"]
    PlacerBase --> GCell["GCell\nPlacement Units"]
    PlacerBase --> GNet["GNet\nConnectivity"]
    
    Replace --> Nesterov["NesterovPlace\nOptimization Engine"]
    Nesterov --> BinGrid["BinGrid\nDensity Calculation"]
    Nesterov --> WL["WireLengthGradient\nHPWL Forces"]
    
    STA["sta::dbSta"] -.-> TimingBase["TimingBase\nNet Weighting"]
    GRT["grt::GlobalRouter"] -.-> RouteBase["RouteBase\nCongestion Analysis"]
    
    TimingBase -.-> Nesterov
    RouteBase -.-> Nesterov
    
    Nesterov --> |"updated positions"| ODB
```

Sources: [src/gpl/include/gpl/Replace.h:46-146](), [src/gpl/src/replace.cpp:34-115]()

### Key Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Orchestrator | `gpl::Replace` | Manages global placement flow, configuration |
| Optimizer | `NesterovPlace` | Implements Nesterov's accelerated gradient descent |
| Placement Units | `GCell` | Represents cells or cell clusters during placement |
| Connectivity | `GNet` | Represents nets connecting `GCell` objects |
| Density Management | `BinGrid` | Divides chip into bins for density calculations |
| Timing Integration | `TimingBase` | Weights nets by timing criticality (optional) |
| Routability Integration | `RouteBase` | Inflates cells in congested regions (optional) |

Sources: [src/gpl/src/nesterovPlace.h:33-59](), [src/gpl/src/placerBase.h:45-180](), [src/gpl/src/nesterovBase.h:47-223]()

### Placement Modes

Global placement supports multiple optimization modes:

- **Wirelength-driven**: Minimizes Half-Perimeter Wirelength (HPWL) with uniform density
- **Timing-driven**: Weights critical nets higher to reduce timing path lengths
- **Routability-driven**: Inflates cell sizes in congested areas to improve routability

The timing-driven and routability-driven modes require integration with `sta::dbSta` and `grt::GlobalRouter` respectively. See page 4.2.1 for detailed algorithm documentation.

Sources: [src/gpl/src/nesterovPlace.cpp:387-502](), [src/gpl/src/routeBase.cpp:235-316]()

## Detailed Placement

Detailed placement uses the OpenDP algorithm (implemented in the `dpl::Opendp` class) to legalize the global placement solution. OpenDP aligns cells to placement rows and sites, eliminates overlaps, and minimizes displacement from the global placement positions.

**Detailed Placement Data Flow**

```mermaid
flowchart TB
    ODB_IN["odb::dbBlock\nGlobal Placement"] --> Opendp["dpl::Opendp\nOrchestrator"]
    Opendp --> Grid["Grid\nRow/Site Structure"]
    Grid --> Pixel["Pixel\nPlacement Slots"]
    
    Opendp --> Node["Cell\nMovable Instances"]
    Opendp --> Group["Group\nRegion Constraints"]
    
    Node --> Place["place()\nLegalization"]
    Place --> Map["mapMove()\nNearest Site Search"]
    Place --> Shift["shiftMove()\nErase and Re-place"]
    
    Opendp --> Padding["Padding\nCell Spacing"]
    Opendp --> DRC["checkPlacement()\nDRC Verification"]
    
    Place --> |"legal positions"| ODB_OUT["odb::dbBlock\nLegal Placement"]
    
    Opendp --> Filler["fillerPlacement()\nGap Filling"]
    Filler --> ODB_OUT
```

Sources: [src/dpl/include/dpl/Opendp.h:85-357](), [src/dpl/src/Opendp.cpp:49-157]()

### Key Components

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Orchestrator | `dpl::Opendp` | Manages detailed placement flow |
| Placement Grid | `Grid` | Represents rows and sites from `odb::dbRow` |
| Placement Slots | `Pixel` | Individual placement locations in grid |
| Cell Representation | `Cell` | Wrapper around `odb::dbInst` with placement state |
| Region Groups | `Group` | Manages cells within `odb::dbRegion` constraints |
| Padding Manager | `Padding` | Configures cell spacing requirements |
| DRC Checker | `checkPlacement()` | Verifies placement legality |

Sources: [src/dpl/src/Grid.h:40-120](), [src/dpl/src/Opendp.cpp:47-85]()

### Legalization Process

The legalization process transforms overlapping cell positions from global placement into legal, non-overlapping positions:

1. **Grid Initialization**: Creates `Grid` with `Pixel` slots from `odb::dbRow` objects
2. **Fixed Cell Placement**: Marks positions of fixed cells (macros, pads) as unavailable
3. **Group Placement**: Places cells constrained to `odb::dbRegion` areas
4. **Cell Legalization**: Places remaining cells using `mapMove()` and `shiftMove()`
5. **Verification**: Checks placement using `checkPlacement()` for DRC compliance
6. **Filler Insertion**: Fills gaps with filler cells using `fillerPlacement()`

The legalization algorithm prioritizes minimizing cell displacement from global placement while satisfying all placement constraints. See page 4.2.2 for detailed algorithm documentation.

Sources: [src/dpl/src/Opendp.cpp:91-137](), [src/dpl/src/Place.cpp:49-72]()

### Placement Constraints

Detailed placement handles multiple types of constraints:

- **Row Alignment**: Cells must align to `odb::dbRow` Y-coordinates
- **Site Alignment**: Cell X-coordinates must align to site boundaries
- **Padding**: Minimum spacing between cells (configured per master or globally)
- **Region Constraints**: Cells in `odb::dbRegion` must remain within region boundaries
- **Multi-row Cells**: Tall cells spanning multiple rows require special handling
- **Edge Spacing**: Minimum distance from die boundaries

Sources: [src/dpl/src/CheckPlacement.cpp:26-117](), [src/dpl/src/Padding.cpp:35-80]()

## Command Interface

Placement is invoked through Tcl commands that configure and execute both global and detailed placement.

**Placement Command Flow**

```mermaid
flowchart TB
    Start["Floorplan Complete"] --> GP_CMD["global_placement\n[options]"]
    GP_CMD --> GP_EXEC["gpl::Replace::doNesterovPlace()"]
    GP_EXEC --> RSZ["repair_design\n(optional)"]
    RSZ --> DP_CMD["detailed_placement\n[options]"]
    DP_CMD --> DP_EXEC["dpl::Opendp::detailedPlacement()"]
    DP_EXEC --> CHECK["check_placement\n[options]"]
    CHECK --> FILLER["filler_placement\nfiller_masters"]
    FILLER --> End["Ready for CTS"]
    
    subgraph "Global Options"
        GP_TD["-timing_driven"]
        GP_RD["-routability_driven"]
        GP_DENS["-density target"]
    end
    
    subgraph "Detailed Options"
        DP_DISP["-max_displacement x y"]
        DP_GAP["-disallow_one_site_gaps"]
    end
```

Sources: [src/gpl/src/replace.tcl:4-39](), [src/dpl/src/Opendp.tcl:4-7]()

### Global Placement Command

```tcl
global_placement [-timing_driven] [-routability_driven] \
                [-density target_density] \
                [-init_density_penalty penalty] \
                [-overflow overflow] \
                [-initial_place_max_iter iter] \
                [-initial_place_max_fanout fanout] \
                [-bin_grid_count grid_count] \
                [-skip_initial_place] \
                [-incremental]
```

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `-timing_driven` | disabled | Enable timing-driven placement using `sta::dbSta` |
| `-routability_driven` | disabled | Enable routability-driven placement using congestion analysis |
| `-density` | 0.7 | Target density (0.0-1.0), lower values spread cells more |
| `-overflow` | 0.1 | Convergence threshold for bin overflow |
| `-bin_grid_count` | 64 | Number of bins per dimension for density calculation |

Maps to: `gpl::Replace::doNesterovPlace()` in [src/gpl/src/replace.cpp:303-389]()

Sources: [src/gpl/src/replace.tcl:4-39](), [src/gpl/src/replace.i:47-182]()

### Detailed Placement Command

```tcl
detailed_placement [-max_displacement disp|{disp_x disp_y}] \
                  [-disallow_one_site_gaps] \
                  [-report_file_name file_name]
```

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `-max_displacement` | unlimited | Maximum cell movement from global placement (in microns) |
| `-disallow_one_site_gaps` | disabled | Prevents single-site gaps that cannot fit standard cells |

Maps to: `dpl::Opendp::detailedPlacement()` in [src/dpl/src/Opendp.cpp:91-137]()

Sources: [src/dpl/src/Opendp.tcl:4-7](), [src/dpl/src/Opendp.i:29-72]()

### Filler Placement Command

```tcl
filler_placement filler_masters [-prefix prefix_name]
```

Places filler cells to fill gaps between standard cells. The `filler_masters` argument specifies a list of filler cell master names from the technology library.

Maps to: `dpl::Opendp::fillerPlacement()` in [src/dpl/src/FillerPlacement.cpp:51-78]()

Sources: [src/dpl/src/Opendp.i:60-72]()

### Placement Verification Command

```tcl
check_placement [-verbose] [-report_file_name file_name]
```

Verifies placement legality by checking row alignment, site alignment, overlaps, region constraints, and spacing rules. Returns violations found.

Maps to: `dpl::Opendp::checkPlacement()` in [src/dpl/src/CheckPlacement.cpp:27-138]()

Sources: [src/dpl/src/Opendp.i:48-58]()

## Placement Quality Metrics

The placement quality is evaluated using several metrics:

| Metric | Description | Reported By |
|--------|-------------|-------------|
| Half-Perimeter Wirelength (HPWL) | Sum of bounding box perimeters of all nets | Global & Detailed |
| Displacement | Average/maximum distance cells moved from initial positions | Detailed |
| Density Overflow | Percentage of bins exceeding target density | Global |
| Violations | Count of placement rule violations | Detailed |
| Congestion | Routing congestion estimates | Global (if routability-driven) |

Sources: [src/gpl/src/nesterovPlace.cpp:706-735](). [src/dpl/src/Opendp.cpp:146-175]().

## Conclusion

OpenROAD's placement system combines advanced algorithms for both global and detailed placement to produce high-quality legal placements that minimize wirelength while meeting density and timing constraints. The global placement engine uses a force-directed approach based on Nesterov's method to achieve good wirelength and density tradeoffs, while the detailed placement engine ensures cells are legally placed and optimized for minimum displacement.

---

# Page: Global Placement

# Global Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gpl/CMakeLists.txt](src/gpl/CMakeLists.txt)
- [src/gpl/README.md](src/gpl/README.md)
- [src/gpl/include/gpl/Replace.h](src/gpl/include/gpl/Replace.h)
- [src/gpl/src/initialPlace.cpp](src/gpl/src/initialPlace.cpp)
- [src/gpl/src/initialPlace.h](src/gpl/src/initialPlace.h)
- [src/gpl/src/nesterovBase.cpp](src/gpl/src/nesterovBase.cpp)
- [src/gpl/src/nesterovBase.h](src/gpl/src/nesterovBase.h)
- [src/gpl/src/nesterovPlace.cpp](src/gpl/src/nesterovPlace.cpp)
- [src/gpl/src/nesterovPlace.h](src/gpl/src/nesterovPlace.h)
- [src/gpl/src/placerBase.cpp](src/gpl/src/placerBase.cpp)
- [src/gpl/src/placerBase.h](src/gpl/src/placerBase.h)
- [src/gpl/src/replace.cpp](src/gpl/src/replace.cpp)
- [src/gpl/src/replace.i](src/gpl/src/replace.i)
- [src/gpl/src/replace.tcl](src/gpl/src/replace.tcl)
- [src/gpl/src/routeBase.cpp](src/gpl/src/routeBase.cpp)
- [src/gpl/src/routeBase.h](src/gpl/src/routeBase.h)
- [src/gpl/src/solver.cpp](src/gpl/src/solver.cpp)
- [src/gpl/src/solver.h](src/gpl/src/solver.h)
- [src/gpl/src/timingBase.cpp](src/gpl/src/timingBase.cpp)
- [src/gpl/src/timingBase.h](src/gpl/src/timingBase.h)

</details>



## Purpose and Scope

This document describes the **Global Placement** module (`gpl`) in OpenROAD, which implements the RePlAce algorithm for analytic global placement. Global placement determines approximate cell locations that minimize wirelength and satisfy density constraints, serving as the first phase of physical design after floorplanning and before detailed placement.

The `gpl` module uses Nesterov's nonlinear optimization method to solve electrostatic force equations, providing:
- Mixed-size placement (standard cells and macros)
- Timing-driven placement with net weighting
- Routability-driven placement with congestion-aware cell inflation
- Hierarchical placement with region constraints
- Incremental placement for ECO flows

For detailed placement and legalization, see [Detailed Placement](#4.2.2). For pin placement, see [IO Placement](#4.1.1).

---

## Architecture Overview

The global placement system consists of multiple layers: user interface, core orchestration, optimization engines, and database integration.

```mermaid
graph TB
    subgraph "User Interface"
        TCL["global_placement<br/>Tcl Command"]
        PYTHON["Replace Class<br/>Python API"]
    end
    
    subgraph "Core Orchestrator"
        REPLACE["Replace<br/>gpl::Replace<br/>Main controller"]
    end
    
    subgraph "Placement Data Structures"
        PBC["PlacerBaseCommon<br/>Instance, Pin, Net"]
        NBC["NesterovBaseCommon<br/>GCell, GPin, GNet"]
    end
    
    subgraph "Placement Engines"
        IP["InitialPlace<br/>BiCGSTAB Solver"]
        NP["NesterovPlace<br/>Nesterov Optimization"]
    end
    
    subgraph "Optimization Modules"
        TB["TimingBase<br/>Timing-Driven"]
        RB["RouteBase<br/>Routability-Driven"]
    end
    
    subgraph "Per-Region Managers"
        PB["PlacerBase<br/>Region-specific data"]
        NB["NesterovBase<br/>Region-specific bins"]
    end
    
    subgraph "Database & Analysis"
        ODB["OpenDB<br/>dbInst, dbNet"]
        STA["OpenSTA<br/>Timing Analysis"]
        GRT["GlobalRouter<br/>RUDY/FastRoute"]
        RSZ["Resizer<br/>Gate Sizing"]
    end
    
    TCL --> REPLACE
    PYTHON --> REPLACE
    
    REPLACE --> PBC
    REPLACE --> NBC
    REPLACE --> IP
    REPLACE --> NP
    REPLACE --> TB
    REPLACE --> RB
    
    PBC --> PB
    NBC --> NB
    
    IP --> PB
    NP --> NB
    NP --> TB
    NP --> RB
    
    TB --> RSZ
    TB --> STA
    RB --> GRT
    
    PBC --> ODB
    PB --> ODB
    NB --> ODB
    
    style REPLACE fill:#e1f5ff
    style NP fill:#cce5ff
    style PBC fill:#fff4e1
    style NBC fill:#ffe1f5
```

**Sources:** [src/gpl/include/gpl/Replace.h:98-182](), [src/gpl/src/replace.cpp:34-393](), [src/gpl/src/nesterovPlace.h:34-142]()

---

## Core Data Structures

### PlacerBase Layer: Physical Instances

The `PlacerBase` layer maintains the original design representation with `Instance`, `Pin`, and `Net` objects that wrap OpenDB entities.

```mermaid
classDiagram
    class PlacerBaseCommon {
        +vector~Instance*~ placeInsts()
        +vector~Instance*~ nonPlaceInsts()
        +vector~Pin*~ getPins()
        +vector~Net*~ getNets()
        +Die& getDie()
        +dbDatabase* db()
        +Instance* dbToPb(dbInst*)
    }
    
    class Instance {
        -dbInst* inst_
        -int lx_ ly_ ux_ uy_
        -vector~Pin*~ pins_
        -bool is_macro_
        -bool is_locked_
        +bool isPlaceInstance()
        +bool isMacro()
        +int cx() cy() dx() dy()
        +void setLocation(int x, int y)
    }
    
    class Pin {
        -void* term_
        -Instance* inst_
        -Net* net_
        -int cx_ cy_
        -int offsetCx_ offsetCy_
        +bool isITerm()
        +bool isBTerm()
        +dbITerm* getDbITerm()
    }
    
    class Net {
        -dbNet* net_
        -vector~Pin*~ pins_
        -int lx_ ly_ ux_ uy_
        +int64_t getHpwl()
        +void updateBox()
    }
    
    PlacerBaseCommon --> Instance
    PlacerBaseCommon --> Pin
    PlacerBaseCommon --> Net
    Instance --> Pin
    Net --> Pin
    Pin --> Instance
    Pin --> Net
```

**Key Characteristics:**

| Class | Purpose | Database Link |
|-------|---------|---------------|
| `PlacerBaseCommon` | Central repository for all design objects | `odb::dbDatabase*` |
| `Instance` | Represents physical cell with location | `odb::dbInst*` |
| `Pin` | Cell or block pin with offset from center | `odb::dbITerm*` or `odb::dbBTerm*` |
| `Net` | Connectivity with bounding box caching | `odb::dbNet*` |

**Sources:** [src/gpl/src/placerBase.h:47-269](), [src/gpl/src/placerBase.cpp:56-628]()

---

### NesterovBase Layer: Placement Cells

The `NesterovBase` layer creates `GCell`, `GPin`, and `GNet` objects that represent placement entities during optimization. A `GCell` may contain one instance (typical) or multiple clustered instances.

```mermaid
classDiagram
    class NesterovBaseCommon {
        +vector~GCell~ gCellStor_
        +vector~GPin~ gPinStor_
        +vector~GNet~ gNetStor_
        +vector~GCell*~ nbc_gcells_
        +GCell* pbToNb(Instance*)
        +GPin* pbToNb(Pin*)
        +GNet* pbToNb(Net*)
        +void updateWireLengthForceWA(float, float)
    }
    
    class GCell {
        -vector~Instance*~ insts_
        -vector~GPin*~ gPins_
        -int lx_ ly_ ux_ uy_
        -int dLx_ dLy_ dUx_ dUy_
        -float densityScale_
        -float gradientX_ gradientY_
        +void setCenterLocation(int, int)
        +void setDensityCenterLocation(int, int)
        +void setSize(int dx, int dy)
        +bool isInstance()
        +bool isFiller()
    }
    
    class GPin {
        -vector~Pin*~ pins_
        -GCell* gCell_
        -GNet* gNet_
        -int cx_ cy_
        -int offsetCx_ offsetCy_
        -float maxExpSumX_ maxExpSumY_
        -float minExpSumX_ minExpSumY_
        +void updateLocation(GCell*)
    }
    
    class GNet {
        -vector~Net*~ nets_
        -vector~GPin*~ gPins_
        -int lx_ ly_ ux_ uy_
        -float timingWeight_
        -float customWeight_
        -float waExpMinSumX_ waXExpMinSumX_
        -float waExpMaxSumX_ waXExpMaxSumX_
        +void updateBox()
        +float getTotalWeight()
    }
    
    NesterovBaseCommon --> GCell
    NesterovBaseCommon --> GPin
    NesterovBaseCommon --> GNet
    GCell --> GPin
    GNet --> GPin
    GPin --> GCell
    GPin --> GNet
```

**Density Coordinates:** `GCell` maintains two coordinate systems:
- **Regular coordinates** (`lx_`, `ly_`, `ux_`, `uy_`): Actual cell dimensions
- **Density coordinates** (`dLx_`, `dLy_`, `dUx_`, `dUy_`): Virtual coordinates for density force calculation, may differ from regular coordinates during optimization

**Sources:** [src/gpl/src/nesterovBase.h:54-521](), [src/gpl/src/nesterovBase.cpp:63-495]()

---

### Bin Grid: Density Representation

The `BinGrid` divides the placement region into uniform bins for density force calculation using FFT-based Poisson solving.

```mermaid
graph LR
    subgraph "BinGrid Structure"
        BG["BinGrid<br/>lx, ly, ux, uy<br/>binCntX, binCntY<br/>binSizeX, binSizeY"]
        
        B00["Bin(0,0)"]
        B01["Bin(0,1)"]
        B10["Bin(1,0)"]
        B11["Bin(1,1)"]
        BNN["Bin(N,M)"]
        
        BG --> B00
        BG --> B01
        BG --> B10
        BG --> B11
        BG --> BNN
    end
    
    subgraph "Bin Properties"
        BINDATA["Bin<br/>x, y, lx, ly, ux, uy<br/>density<br/>targetDensity<br/>instPlacedArea<br/>nonPlaceArea<br/>electroPhi<br/>electroForceX<br/>electroForceY"]
    end
    
    B00 -.-> BINDATA
```

**Bin Calculation:**

| Property | Formula | Purpose |
|----------|---------|---------|
| `density` | `(instPlacedArea + fillerArea + nonPlaceArea) / (binArea * targetDensity)` | Current density |
| `electroPhi` | Computed via FFT from density distribution | Electrostatic potential |
| `electroForceX/Y` | Gradient of `electroPhi` | Density-driven forces |

**Sources:** [src/gpl/src/nesterovBase.h:523-741](), [src/gpl/src/nesterovBase.cpp:532-970]()

---

## Placement Flow

### Overview

Global placement consists of two phases: initial placement for a quick starting point, and iterative Nesterov optimization for convergence to target overflow.

```mermaid
sequenceDiagram
    participant User
    participant Replace
    participant InitialPlace
    participant NesterovPlace
    participant NesterovBase
    participant BinGrid
    
    User->>Replace: doPlace()
    Replace->>InitialPlace: doBicgstabPlace()
    
    loop maxIter (default 20)
        InitialPlace->>InitialPlace: createSparseMatrix()
        InitialPlace->>InitialPlace: cpuSparseSolve(BiCGSTAB)
        InitialPlace->>InitialPlace: updateCoordi()
    end
    
    InitialPlace-->>Replace: Initial locations
    
    Replace->>NesterovPlace: doNesterovPlace()
    NesterovPlace->>NesterovBase: initDensity1()
    NesterovBase->>BinGrid: initBins()
    
    loop Until convergence
        NesterovPlace->>NesterovBase: updateDensityForceBin()
        BinGrid->>BinGrid: updateBinsGCellDensityArea()
        BinGrid->>BinGrid: FFT-based force calculation
        NesterovPlace->>NesterovPlace: updateWireLengthForceWA()
        NesterovPlace->>NesterovBase: updateGradient()
        NesterovPlace->>NesterovPlace: updateNextIter()
        
        alt overflow < target
            NesterovPlace-->>Replace: Converged
        else divergence detected
            NesterovPlace->>NesterovPlace: revertToSnapshot()
        end
    end
```

**Sources:** [src/gpl/src/replace.cpp:157-332](), [src/gpl/src/nesterovPlace.cpp:172-246]()

---

### Initial Placement: BiCGSTAB Solver

`InitialPlace` uses the Biconjugate Gradient Stabilized (BiCGSTAB) method to solve a quadratic placement problem, providing a good starting point for Nesterov optimization.

**Algorithm Steps:**

1. **Center Placement**: Place all movable cells at core center or region center
2. **Sparse Matrix Construction**: Build connectivity matrix from nets
   - For each net with pins `p1, p2, ..., pn`:
     - Add entry `A[pi][pi] += weight`
     - Add entry `A[pi][pj] -= weight` for all pairs
3. **Solve System**: `Ax = b` where `x` is cell x-coordinates, `b` includes fixed cell contributions
4. **Iteration**: Repeat for `maxIter` iterations or until residual error < 1e-5

**Sparse Matrix Structure:**

```mermaid
graph TB
    subgraph "Net Contribution"
        NET["Net with pins p1, p2, p3"]
        
        W1["Weight = 1/fanout"]
    end
    
    subgraph "Matrix Entry Updates"
        D1["Diagonal A[p1][p1] += w"]
        D2["Diagonal A[p2][p2] += w"]
        D3["Diagonal A[p3][p3] += w"]
        
        O12["Off-diag A[p1][p2] -= w"]
        O13["Off-diag A[p1][p3] -= w"]
        O21["Off-diag A[p2][p1] -= w"]
        O23["Off-diag A[p2][p3] -= w"]
        O31["Off-diag A[p3][p1] -= w"]
        O32["Off-diag A[p3][p2] -= w"]
    end
    
    NET --> W1
    W1 --> D1
    W1 --> D2
    W1 --> D3
    W1 --> O12
    W1 --> O13
    W1 --> O21
    W1 --> O23
    W1 --> O31
    W1 --> O32
```

**Sources:** [src/gpl/src/initialPlace.cpp:49-121](), [src/gpl/src/initialPlace.cpp:223-362](), [src/gpl/src/solver.cpp:12-51]()

---

### Nesterov Placement: Iterative Optimization

`NesterovPlace` implements Nesterov's accelerated gradient descent method to minimize the combined wirelength and density penalty objective.

**Objective Function:**

```
Φ(x) = λ * WL(x) + Penalty(x)
```

Where:
- `WL(x)`: Weighted Average wirelength model
- `Penalty(x)`: Density penalty from electrostatic force
- `λ`: Wirelength coefficient (dynamically adjusted)

**Nesterov Update Steps:**

```mermaid
graph TB
    INIT["Initialize:<br/>y₀ = x₀ = initial locations<br/>stepLength α"]
    
    COMPUTE_GRAD["Compute gradient at yₖ:<br/>∇Φ(yₖ) = ∇WL(yₖ) + ∇Penalty(yₖ)"]
    
    UPDATE_X["Update x:<br/>xₖ₊₁ = yₖ - α * ∇Φ(yₖ)"]
    
    COMPUTE_BETA["Compute momentum:<br/>βₖ = (k-1)/(k+2)"]
    
    UPDATE_Y["Update y (with momentum):<br/>yₖ₊₁ = xₖ₊₁ + βₖ * (xₖ₊₁ - xₖ)"]
    
    BACKTRACK["Backtracking line search:<br/>if Φ(xₖ₊₁) > Φ(xₖ) - ε<br/>reduce stepLength by 0.95"]
    
    CHECK["Check convergence:<br/>overflow < target"]
    
    INIT --> COMPUTE_GRAD
    COMPUTE_GRAD --> UPDATE_X
    UPDATE_X --> BACKTRACK
    BACKTRACK --> COMPUTE_BETA
    COMPUTE_BETA --> UPDATE_Y
    UPDATE_Y --> CHECK
    CHECK -->|Not converged| COMPUTE_GRAD
    CHECK -->|Converged| DONE["Done"]
```

**Key Functions:**

| Function | File:Line | Purpose |
|----------|-----------|---------|
| `NesterovPlace::doNesterovPlace()` | [src/gpl/src/nesterovPlace.cpp:856-1104]() | Main iteration loop |
| `NesterovPlace::updateNextIter()` | [src/gpl/src/nesterovPlace.cpp:1106-1313]() | Perform one Nesterov step |
| `NesterovPlace::npUpdateNextGradient()` | [src/gpl/src/nesterovPlace.cpp:139-170]() | Compute gradients |
| `NesterovBase::updateNextIter()` | [src/gpl/src/nesterovBase.cpp:4140-4229]() | Region-specific updates |

**Sources:** [src/gpl/src/nesterovPlace.cpp:856-1313](), [src/gpl/src/nesterovBase.cpp:3920-4229]()

---

## Wirelength Model: Weighted Average

The Weighted Average (WA) model approximates Half-Perimeter Wirelength (HPWL) using log-sum-exp functions for smooth, differentiable optimization.

**Mathematical Formulation:**

For a net with pins at locations `(x₁, y₁), (x₂, y₂), ..., (xₙ, yₙ)`:

```
WL = (1/γ) * ln(Σᵢ xᵢ * exp(-γ * xᵢ)) + (1/γ) * ln(Σᵢ xᵢ * exp(γ * xᵢ))
   + (1/γ) * ln(Σᵢ yᵢ * exp(-γ * yᵢ)) + (1/γ) * ln(Σᵢ yᵢ * exp(γ * yᵢ))
```

Where `γ = 1 / wireLengthCoef` controls approximation accuracy.

**Gradient Calculation:**

```mermaid
graph TB
    subgraph "Per-Net WA Variables"
        NET["GNet"]
        
        EXP_MIN_X["waExpMinSumX<br/>= Σ exp((netLx - pinX) * coefX)"]
        X_EXP_MIN_X["waXExpMinSumX<br/>= Σ pinX * exp((netLx - pinX) * coefX)"]
        
        EXP_MAX_X["waExpMaxSumX<br/>= Σ exp((pinX - netUx) * coefX)"]
        X_EXP_MAX_X["waXExpMaxSumX<br/>= Σ pinX * exp((pinX - netUx) * coefX)"]
    end
    
    subgraph "Per-Pin WA Variables"
        PIN["GPin"]
        
        MIN_EXP_X["minExpSumX<br/>= exp((netLx - pinX) * coefX)"]
        MAX_EXP_X["maxExpSumX<br/>= exp((pinX - netUx) * coefX)"]
    end
    
    subgraph "Gradient Computation"
        GRAD["gradientX = netWeight *<br/>(maxExpSumX / waExpMaxSumX - waXExpMaxSumX / (waExpMaxSumX)²<br/>+ waXExpMinSumX / (waExpMinSumX)² - minExpSumX / waExpMinSumX)"]
    end
    
    NET --> EXP_MIN_X
    NET --> X_EXP_MIN_X
    NET --> EXP_MAX_X
    NET --> X_EXP_MAX_X
    
    PIN --> MIN_EXP_X
    PIN --> MAX_EXP_X
    
    EXP_MIN_X --> GRAD
    X_EXP_MIN_X --> GRAD
    EXP_MAX_X --> GRAD
    X_EXP_MAX_X --> GRAD
    MIN_EXP_X --> GRAD
    MAX_EXP_X --> GRAD
```

**Implementation:**

The WA gradient is computed in two passes:
1. **Forward Pass** ([src/gpl/src/nesterovBase.cpp:1220-1315]()): Update `GNet` WA sums from `GPin` values
2. **Backward Pass** ([src/gpl/src/nesterovBase.cpp:1335-1414]()): Compute per-`GCell` gradients from `GPin` contributions

**Sources:** [src/gpl/src/nesterovBase.cpp:1220-1414](), [src/gpl/src/nesterovBase.h:235-444]()

---

## Density Force Calculation

Density forces prevent cells from overlapping by modeling them as charged particles in an electrostatic field, solved efficiently using FFT.

**Calculation Pipeline:**

```mermaid
graph TB
    UPDATE_BIN["updateBinsGCellDensityArea()<br/>Map GCells to bins<br/>Accumulate area in each bin"]
    
    COMPUTE_DENSITY["Compute bin density:<br/>density = (instArea + nonPlaceArea) / (binArea * targetDensity)"]
    
    FFT_FORWARD["FFT Forward:<br/>Transform density to frequency domain"]
    
    POISSON["Solve Poisson equation:<br/>Φ̂(k) = ρ̂(k) / (-k²)"]
    
    FFT_INVERSE["FFT Inverse:<br/>Transform potential back to spatial domain"]
    
    GRADIENT["Compute electric field:<br/>Ex = -∂Φ/∂x, Ey = -∂Φ/∂y<br/>(numerical derivatives)"]
    
    INTERPOLATE["Interpolate forces to GCell locations:<br/>Use bilinear interpolation"]
    
    UPDATE_BIN --> COMPUTE_DENSITY
    COMPUTE_DENSITY --> FFT_FORWARD
    FFT_FORWARD --> POISSON
    POISSON --> FFT_INVERSE
    FFT_INVERSE --> GRADIENT
    GRADIENT --> INTERPOLATE
```

**Key Data Flow:**

| Stage | Input | Output | Function |
|-------|-------|--------|----------|
| Bin Update | `GCell` locations | Bin densities | [src/gpl/src/nesterovBase.cpp:859-970]() |
| FFT Forward | Density grid | Frequency domain | [src/gpl/src/fft.cpp]() |
| Poisson Solve | Frequency domain | Potential (frequency) | [src/gpl/src/nesterovBase.cpp:3463-3543]() |
| FFT Inverse | Potential (frequency) | Potential grid | [src/gpl/src/fft.cpp]() |
| Force Computation | Potential grid | Force per bin | [src/gpl/src/nesterovBase.cpp:3545-3620]() |
| Interpolation | Bin forces | `GCell` forces | [src/gpl/src/nesterovBase.cpp:3711-3790]() |

**Density Penalty Adjustment:**

The density penalty coefficient `λ_penalty` increases during optimization to enforce density constraints:

```
λ_penalty(k+1) = λ_penalty(k) * φₖ
```

Where `φₖ` (phi coefficient) ranges from `minPhiCoef` (0.95) to `maxPhiCoef` (1.05), adjusted based on overflow improvement.

**Sources:** [src/gpl/src/nesterovBase.cpp:859-970](), [src/gpl/src/nesterovBase.cpp:3463-3790](), [src/gpl/src/fft.cpp:1-200]()

---

## Timing-Driven Mode

Timing-driven placement optimizes critical paths by increasing net weights for timing-critical connections, integrating with the `Resizer` tool for gate sizing.

### Net Weight Calculation

```mermaid
graph TB
    TRIGGER["Overflow reaches threshold<br/>(e.g., 64%, 20%)"]
    
    UPDATE_DB["updateDb()<br/>Write GCell locations to dbInst"]
    
    ESTIMATE_RC["Resizer::estimateWireParasitics()<br/>Estimate RC from placement"]
    
    RUN_STA["OpenSTA::updateTiming()<br/>Compute arrival times and slacks"]
    
    FIND_CRITICAL["TimingBase::getWorstSlackNets()<br/>Extract worst N% of nets"]
    
    WEIGHT["Scale net weights:<br/>weight = 1.0 + (1 - slack/worstSlack) * (maxWeight - 1)"]
    
    UPDATE_WEIGHTS["Update GNet::timingWeight_<br/>for critical nets"]
    
    RESIZE["Resizer::repairDesign()<br/>if overflow < keepResizeBelowOverflow"]
    
    UPDATE_GCELLS["Update GCell sizes<br/>from resized instances"]
    
    TRIGGER --> UPDATE_DB
    UPDATE_DB --> ESTIMATE_RC
    ESTIMATE_RC --> RUN_STA
    RUN_STA --> FIND_CRITICAL
    FIND_CRITICAL --> WEIGHT
    WEIGHT --> UPDATE_WEIGHTS
    UPDATE_WEIGHTS --> RESIZE
    RESIZE --> UPDATE_GCELLS
```

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `timingNetWeightOverflows` | `{64, 20}` | Overflow thresholds to trigger timing updates |
| `timingNetWeightMax` | `5.0` | Maximum net weight multiplier |
| `keepResizeBelowOverflow` | `1.0` | Overflow threshold to keep resize changes (non-virtual) |

**Virtual vs. Non-Virtual TD:**
- **Virtual**: When overflow is high, net weights are updated but `repairDesign` changes are discarded
- **Non-Virtual**: When overflow < `keepResizeBelowOverflow`, `repairDesign` changes (gate sizing, buffering) are kept and `GCell` sizes are updated

**Sources:** [src/gpl/src/nesterovPlace.cpp:381-565](), [src/gpl/src/timingBase.cpp:93-214]()

---

## Routability-Driven Mode

Routability-driven placement inflates cells in congested regions to reduce routing overflow, using either RUDY (fast) or FastRoute (accurate) for congestion estimation.

### Congestion Estimation and Cell Inflation

```mermaid
graph TB
    TRIGGER["Overflow < routabilityCheckOverflow<br/>(default 0.3)"]
    
    SNAPSHOT["Save snapshot if<br/>overflow < routabilitySnapshotOverflow<br/>(default 0.6)"]
    
    ESTIMATE["Estimate congestion:<br/>RUDY: Fast pin density heuristic<br/>FastRoute: Actual global routing"]
    
    TILE_GRID["TileGrid::updateGrtRoute()<br/>or calculateRudyTiles()<br/>Compute per-tile inflation ratio"]
    
    CALC_RC["Calculate RC metric:<br/>RC = k1*avgRUDY + k2*stdRUDY + k3*%overflow + k4*totalOverflow"]
    
    CHECK_TARGET["RC < targetRC?<br/>(default 1.01)"]
    
    INFLATE["For each GCell in congested tiles:<br/>newSize = oldSize * sqrt(inflationRatio)<br/>inflationRatio = (congestion)^inflationCoef"]
    
    CUT_FILLERS["cutFillerCells()<br/>Remove filler to maintain density"]
    
    UPDATE_DENSITY["updateDensitySize()<br/>Update GCell density coordinates"]
    
    REVERT_CHECK["If no improvement for 3 iterations:<br/>revertToMinCongestion()"]
    
    TRIGGER --> SNAPSHOT
    SNAPSHOT --> ESTIMATE
    ESTIMATE --> TILE_GRID
    TILE_GRID --> CALC_RC
    CALC_RC --> CHECK_TARGET
    CHECK_TARGET -->|No| INFLATE
    INFLATE --> CUT_FILLERS
    CUT_FILLERS --> UPDATE_DENSITY
    UPDATE_DENSITY --> REVERT_CHECK
    CHECK_TARGET -->|Yes| DONE["Routability Complete"]
```

**Inflation Calculation:**

For a `GCell` at tile with congestion ratio `r`:

```
inflationRatio = min(maxInflationRatio, r^inflationRatioCoef)
newDx = oldDx * sqrt(inflationRatio)
newDy = oldDy * sqrt(inflationRatio)
```

**RC Metric Formula:**

```
RC = rcK1 * avgRUDY + rcK2 * stdRUDY + rcK3 * percentOverflowTiles + rcK4 * totalOverflow
```

Default coefficients: `rcK1=1.0, rcK2=1.0, rcK3=0.0, rcK4=0.0`

**Sources:** [src/gpl/src/routeBase.cpp:534-800](), [src/gpl/src/nesterovPlace.cpp:708-832]()

---

## Per-Region Placement

OpenROAD supports hierarchical placement where different instance groups are constrained to specific regions, managed through parallel `PlacerBase` and `NesterovBase` objects.

```mermaid
graph TB
    subgraph "Global Data"
        PBC["PlacerBaseCommon<br/>All instances, pins, nets"]
        NBC["NesterovBaseCommon<br/>All GCells, GPins, GNets<br/>WL gradient computation"]
    end
    
    subgraph "Region 1: Top-Level"
        PB1["PlacerBase<br/>group = nullptr"]
        NB1["NesterovBase<br/>BinGrid for core area<br/>Density forces"]
    end
    
    subgraph "Region 2: Group A"
        PB2["PlacerBase<br/>group = A"]
        NB2["NesterovBase<br/>BinGrid for region A<br/>Density forces"]
    end
    
    subgraph "Region 3: Group B"
        PB3["PlacerBase<br/>group = B"]
        NB3["NesterovBase<br/>BinGrid for region B<br/>Density forces"]
    end
    
    PBC --> PB1
    PBC --> PB2
    PBC --> PB3
    
    NBC --> NB1
    NBC --> NB2
    NBC --> NB3
    
    PB1 --> NB1
    PB2 --> NB2
    PB3 --> NB3
```

**Region Management:**

- **PlacerBaseCommon**: Maintains all instances, computes HPWL
- **NesterovBaseCommon**: Handles WA wirelength gradient (shared across regions)
- **PlacerBase**: Filters instances belonging to each region/group
- **NesterovBase**: Maintains region-specific bin grids and density forces

**Convergence:** All regions must individually satisfy the overflow target before global placement completes.

**Sources:** [src/gpl/src/replace.cpp:218-295](), [src/gpl/src/nesterovPlace.cpp:836-851]()

---

## Key Algorithms Summary

### Gradient Computation

At each iteration, the total gradient for a `GCell` is:

```
∇Φ = wireLengthCoef * ∇WL + densityPenalty * ∇Density
```

**Wirelength Gradient:**
- Computed from Weighted Average model using pre-accumulated `GNet` WA variables
- Time complexity: O(pins) per iteration

**Density Gradient:**
- Computed via FFT-based Poisson solving on bin grid
- Interpolated to `GCell` locations using bilinear interpolation
- Time complexity: O(bins * log(bins)) per iteration

**Sources:** [src/gpl/src/nesterovBase.cpp:3920-4229]()

---

### Step Length and Backtracking

The step length `α` determines how far to move cells in the gradient direction. Backtracking line search prevents overshooting:

```mermaid
graph TB
    INIT_STEP["Initial stepLength<br/>from previous iteration"]
    
    COMPUTE_NEXT["xₖ₊₁ = yₖ - stepLength * ∇Φ(yₖ)"]
    
    EVAL["Evaluate objective:<br/>Φ(xₖ₊₁)"]
    
    CHECK["Φ(xₖ₊₁) < Φ(xₖ) - ε?"]
    
    REDUCE["stepLength *= 0.95<br/>backTrackCnt++"]
    
    ACCEPT["Accept step"]
    
    INIT_STEP --> COMPUTE_NEXT
    COMPUTE_NEXT --> EVAL
    EVAL --> CHECK
    CHECK -->|No| REDUCE
    REDUCE --> COMPUTE_NEXT
    CHECK -->|Yes| ACCEPT
```

Maximum backtrack iterations: `maxBackTrack = 10`

**Sources:** [src/gpl/src/nesterovPlace.cpp:1315-1392](), [src/gpl/src/nesterovBase.cpp:4231-4351]()

---

### Divergence Detection and Revert

To prevent divergence in difficult designs, `NesterovPlace` saves snapshots and reverts if the solution quality degrades:

**Divergence Criteria:**
1. Overflow < 0.25 (tracking minimum HPWL)
2. Current HPWL significantly worse than minimum HPWL
3. No routability improvement for multiple iterations

**Snapshot Management:**

| Snapshot Type | Trigger | Purpose |
|---------------|---------|---------|
| Min HPWL | Overflow < 0.25 and HPWL decreased | Revert if divergence detected |
| Routability | Overflow < `routabilitySnapshotOverflow` | Revert if routability worsens |

**Sources:** [src/gpl/src/nesterovPlace.cpp:567-655]()

---

## Database Callbacks for Timing-Driven Mode

During non-virtual timing-driven iterations, the `Resizer` modifies the netlist (gate sizing, buffer insertion). The `nesterovDbCbk` class intercepts OpenDB callbacks to update placement structures in real-time.

```mermaid
sequenceDiagram
    participant RSZ as Resizer
    participant ODB as OpenDB
    participant CBK as nesterovDbCbk
    participant NBC as NesterovBaseCommon
    participant NB as NesterovBase
    
    RSZ->>ODB: resizeInstance()
    ODB->>CBK: inDbInstSwapMasterAfter()
    CBK->>NBC: Look up GCell from dbInst
    CBK->>NB: Update GCell size
    
    RSZ->>ODB: insertBuffer()
    ODB->>CBK: inDbInstCreate()
    CBK->>NBC: Create new GCell
    CBK->>NBC: Create new GPins
    CBK->>NBC: Update GNets
    
    RSZ->>ODB: dbITerm::connect()
    ODB->>CBK: inDbITermPostConnect()
    CBK->>NBC: Create GPin
    CBK->>NBC: Update GNet
```

**Callback Handlers:**

| Callback | Handler | Action |
|----------|---------|--------|
| `inDbInstCreate` | [src/gpl/src/nesterovPlace.cpp:1497-1550]() | Create `GCell` for new instance |
| `inDbInstDestroy` | [src/gpl/src/nesterovPlace.cpp:1552-1609]() | Remove `GCell` and associated `GPin`s |
| `inDbInstSwapMasterAfter` | [src/gpl/src/nesterovPlace.cpp:1401-1421]() | Resize `GCell` for new master |
| `inDbITermPostConnect` | [src/gpl/src/nesterovPlace.cpp:1611-1724]() | Create `GPin` and update `GNet` |
| `inDbITermPreDisconnect` | [src/gpl/src/nesterovPlace.cpp:1726-1818]() | Remove `GPin` from `GNet` |

**Sources:** [src/gpl/src/nesterovPlace.cpp:1394-1818](), [src/gpl/src/nesterovBase.cpp:4742-5103]()

---

## Main Command Interface

The `global_placement` Tcl command provides the primary user interface:

**Basic Usage:**
```tcl
global_placement \
    -timing_driven \
    -routability_driven \
    -density 0.7 \
    -overflow 0.1
```

**Key Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-skip_initial_place` | flag | false | Skip BiCGSTAB initial placement |
| `-incremental` | flag | false | Lock placed instances, place unplaced ones |
| `-density` | float | 0.7 | Target density (0-1) |
| `-overflow` | float | 0.1 | Target overflow for convergence |
| `-timing_driven` | flag | false | Enable timing-driven mode |
| `-routability_driven` | flag | false | Enable routability-driven mode |
| `-bin_grid_count` | int | auto | Number of bins (must be power of 2) |
| `-pad_left` / `-pad_right` | int | 0 | Cell padding in sites |

**Internal Flow:**

```mermaid
graph TB
    CMD["global_placement Tcl command"]
    
    PARSE["Parse options<br/>gpl::getOptions()"]
    
    INIT["Replace::doPlace()<br/>or doIncrementalPlace()"]
    
    IP["Replace::doInitialPlace()"]
    
    NP["Replace::doNesterovPlace()"]
    
    UPDATE["updateDb()<br/>Write final locations to OpenDB"]
    
    CMD --> PARSE
    PARSE --> INIT
    INIT --> IP
    IP --> NP
    NP --> UPDATE
```

**Sources:** [src/gpl/src/replace.tcl:41-81](), [src/gpl/src/replace.i:18-192](), [src/gpl/src/replace.cpp:157-332]()

---

## Performance Considerations

### Parallelization

Global placement uses OpenMP parallelization in several hot paths:

| Operation | Parallelization | Benefit |
|-----------|----------------|---------|
| Bin density update | `#pragma omp parallel for` on bins | 30-40% speedup |
| WA gradient computation | Parallel over `GNet`s and `GPin`s | 20-30% speedup |
| Force interpolation | Parallel over `GCell`s | Minor speedup |

**Sources:** [src/gpl/src/nesterovBase.cpp:797-969]() (bin update), [src/gpl/src/nesterovBase.cpp:1224-1314]() (WA gradient)

### Memory Layout

Key data structures use contiguous storage with pointer arrays for cache efficiency:

- `gCellStor_`: `std::vector<GCell>` - contiguous storage
- `nbc_gcells_`: `std::vector<GCell*>` - pointers to active `GCell`s
- `bins_`: `std::vector<Bin>` - row-major bin grid

**Sources:** [src/gpl/src/nesterovBase.h:798-1004]()

---

## Summary

The Global Placement module implements a sophisticated analytic placement algorithm combining:

1. **Initial Placement**: BiCGSTAB quadratic placement for starting point
2. **Nesterov Optimization**: Accelerated gradient descent with momentum
3. **Weighted Average Wirelength**: Smooth, differentiable wirelength approximation
4. **FFT-Based Density Forces**: Efficient electrostatic force computation
5. **Timing Integration**: Net weighting and gate sizing for critical paths
6. **Routability Awareness**: Congestion-driven cell inflation
7. **Hierarchical Support**: Per-region density management

The combination of these techniques enables global placement to handle designs with millions of instances while maintaining solution quality for downstream detailed placement and routing.

**Primary Entry Points:**
- Tcl: `global_placement` command ([src/gpl/src/replace.tcl:41]())
- C++: `Replace::doPlace()` ([src/gpl/src/replace.cpp:157]())
- Python: `gpl.Replace` class bindings ([src/gpl/src/replace.i]())

---

# Page: Detailed Placement

# Detailed Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dpl/CMakeLists.txt](src/dpl/CMakeLists.txt)
- [src/dpl/include/dpl/Opendp.h](src/dpl/include/dpl/Opendp.h)
- [src/dpl/src/CheckPlacement.cpp](src/dpl/src/CheckPlacement.cpp)
- [src/dpl/src/DecapPlacement.cpp](src/dpl/src/DecapPlacement.cpp)
- [src/dpl/src/FillerPlacement.cpp](src/dpl/src/FillerPlacement.cpp)
- [src/dpl/src/MakeOpendp.cpp](src/dpl/src/MakeOpendp.cpp)
- [src/dpl/src/Opendp.cpp](src/dpl/src/Opendp.cpp)
- [src/dpl/src/Opendp.i](src/dpl/src/Opendp.i)
- [src/dpl/src/Opendp.tcl](src/dpl/src/Opendp.tcl)
- [src/dpl/src/Place.cpp](src/dpl/src/Place.cpp)
- [src/dpl/src/dbToOpendp.cpp](src/dpl/src/dbToOpendp.cpp)
- [src/drt/CMakeLists.txt](src/drt/CMakeLists.txt)
- [src/grt/CMakeLists.txt](src/grt/CMakeLists.txt)
- [src/grt/include/grt/MakeGlobalRouter.h](src/grt/include/grt/MakeGlobalRouter.h)
- [src/grt/src/MakeGlobalRouter.cpp](src/grt/src/MakeGlobalRouter.cpp)

</details>



The detailed placement system in OpenROAD (`dpl`) performs legalization and optimization of cell positions after global placement. This system takes a globally placed design and ensures all instances are placed in legal locations on the placement grid while minimizing displacement and optimizing various objectives like wirelength and timing. The system also handles filler cell insertion, padding management, and design rule checking for placed instances.

For information about global placement that precedes detailed placement, see [Global Placement](#4.2.1). For information about clock tree synthesis that typically follows detailed placement, see [Clock Tree Synthesis](#4.3).

## System Architecture

The detailed placement system is built around the `Opendp` class and several supporting infrastructure components:

```mermaid
graph TB
    subgraph "Detailed Placement Core"
        Opendp["Opendp<br/>Main Controller"]
        Grid["Grid<br/>Placement Grid Management"]
        Network["Network<br/>Netlist Representation"]
        Architecture["Architecture<br/>Row & Site Information"]
    end
    
    subgraph "Algorithms & Optimization"
        Place["Place.cpp<br/>Core Placement Logic"]
        CheckPlacement["CheckPlacement.cpp<br/>Legality Verification"]
        FillerPlacement["FillerPlacement.cpp<br/>Gap Filling"]
        DecapPlacement["DecapPlacement.cpp<br/>Decap Insertion"]
    end
    
    subgraph "Infrastructure & Data"
        Padding["Padding<br/>Cell Spacing Management"]
        PlacementDRC["PlacementDRC<br/>Design Rule Checking"]
        Objects["Node, Master, Group<br/>Core Data Objects"]
        Grid_Objects["Pixel, GridPt, DbuPt<br/>Grid Data Structures"]
    end
    
    subgraph "External Interfaces"
        OpenDB[("OpenDB Database<br/>odb::dbBlock, odb::dbInst")]
        TCL_API["TCL Commands<br/>detailed_placement, filler_placement"]
    end
    
    Opendp --> Grid
    Opendp --> Network
    Opendp --> Architecture
    Opendp --> Padding
    Opendp --> PlacementDRC
    
    Place --> Grid
    Place --> Network
    CheckPlacement --> Grid
    FillerPlacement --> Grid
    DecapPlacement --> Grid
    
    Grid --> Grid_Objects
    Network --> Objects
    Architecture --> Objects
    
    Opendp --> OpenDB
    TCL_API --> Opendp
    
    style Opendp fill:#e1f5fe
    style Grid fill:#f3e5f5
    style Network fill:#f3e5f5
```

**Sources:** [src/dpl/include/dpl/Opendp.h:85-357](), [src/dpl/src/Opendp.cpp:1-502](), [src/dpl/src/Place.cpp:1-1467]()

## Core Components

### Opendp Controller

The `Opendp` class serves as the main orchestrator for detailed placement operations. It manages the overall flow from database import through final legalization:

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `detailedPlacement()` | Main entry point for detailed placement | [src/dpl/src/Opendp.cpp:91-137]() |
| `importDb()` | Import design from OpenDB database | [src/dpl/src/dbToOpendp.cpp:35-48]() |
| `initGrid()` | Initialize placement grid structure | [src/dpl/src/Opendp.cpp:249-253]() |
| `place()` | Core placement algorithm | [src/dpl/src/Place.cpp:286-330]() |
| `checkPlacement()` | Verify placement legality | [src/dpl/src/CheckPlacement.cpp:27-138]() |

**Sources:** [src/dpl/include/dpl/Opendp.h:85-357](), [src/dpl/src/Opendp.cpp:42-502]()

### Grid Management

The `Grid` class manages the 2D placement grid that discretizes the placement area into sites where cells can be legally placed:

```mermaid
graph LR
    subgraph "Grid Structure"
        Grid_Class["Grid"]
        Pixel["Pixel<br/>{cell, util, is_valid, sites}"]
        GridPt["GridPt<br/>{GridX x, GridY y}"]
        DbuPt["DbuPt<br/>{DbuX x, DbuY y}"]
    end
    
    subgraph "Grid Operations"
        gridPixel["gridPixel(x, y)<br/>Access pixel at coordinates"]
        visitCellPixels["visitCellPixels()<br/>Iterate over cell footprint"]
        gridCovering["gridCovering()<br/>Get grid rectangle for cell"]
        legalGridPt["legalGridPt()<br/>Snap to legal grid position"]
    end
    
    Grid_Class --> Pixel
    Grid_Class --> GridPt
    Grid_Class --> DbuPt
    Grid_Class --> gridPixel
    Grid_Class --> visitCellPixels
    Grid_Class --> gridCovering
    Grid_Class --> legalGridPt
    
    Pixel --> Node["Node*<br/>Placed cell reference"]
```

**Sources:** [src/dpl/src/infrastructure/Grid.cpp](), [src/dpl/include/dpl/Opendp.h:330]()

### Network Representation

The `Network` class provides an abstraction layer over the OpenDB netlist, organizing instances and nets for placement operations:

```mermaid
graph TB
    Network["Network"]
    Node["Node<br/>Instance wrapper"]
    Master["Master<br/>Cell master wrapper"]
    Edge["Edge<br/>Net connection"]
    
    Network --> Node
    Network --> Master
    Network --> Edge
    
    Node --> dbInst["odb::dbInst<br/>Database instance"]
    Master --> dbMaster["odb::dbMaster<br/>Database master"]
    Edge --> dbNet["odb::dbNet<br/>Database net"]
    
    subgraph "Node Types"
        CELL["CELL<br/>Standard cell"]
        BLOCK["BLOCK<br/>Macro/blockage"]
        TERM["TERM<br/>Pin/terminal"]
    end
    
    Node --> CELL
    Node --> BLOCK
    Node --> TERM
```

**Sources:** [src/dpl/src/infrastructure/network.cxx](), [src/dpl/src/dbToOpendp.cpp:100-156]()

## Detailed Placement Flow

The detailed placement process follows a structured sequence of operations:

```mermaid
flowchart TD
    Start([Start]) --> ImportDB["importDb()<br/>Load design from OpenDB"]
    ImportDB --> AdjustOrient["adjustNodesOrient()<br/>Set initial orientations"]
    AdjustOrient --> InitGrid["initGrid()<br/>Create placement grid"]
    InitGrid --> SetFixed["setFixedGridCells()<br/>Mark fixed cell positions"]
    
    SetFixed --> HasRegions{Regions defined?}
    HasRegions -->|Yes| PlaceGroups["placeGroups()<br/>Handle constrained regions"]
    HasRegions -->|No| MainPlace["place()<br/>Main placement loop"]
    PlaceGroups --> MainPlace
    
    MainPlace --> MultiRow["Place multi-row cells first"]
    MultiRow --> SingleRow["Place single-row cells"]
    SingleRow --> UpdateDB["updateDbInstLocations()<br/>Write back to database"]
    UpdateDB --> CheckLegal["checkPlacement()<br/>Verify legality"]
    CheckLegal --> End([End])
    
    subgraph "Core Placement Algorithms"
        MapMove["mapMove()<br/>Find nearest legal site"]
        ShiftMove["shiftMove()<br/>Move nearby cells if needed"]
        RefineMove["refineMove()<br/>Local optimization"]
        SwapCells["swapCells()<br/>Cell swapping"]
    end
    
    MainPlace --> MapMove
    MapMove --> ShiftMove
    ShiftMove --> RefineMove
    RefineMove --> SwapCells
```

**Sources:** [src/dpl/src/Place.cpp:49-72](), [src/dpl/src/Place.cpp:286-330](), [src/dpl/src/Opendp.cpp:91-137]()

### Cell Placement Strategies

The system employs different strategies based on cell characteristics and placement constraints:

```mermaid
graph TB
    subgraph "Placement Decision Tree"
        CheckCell["Cell to place"]
        IsMultiRow{Multi-row cell?}
        IsInGroup{In constraint group?}
        IsFixed{Fixed cell?}
        
        CheckCell --> IsFixed
        IsFixed -->|Yes| SkipCell["Skip placement"]
        IsFixed -->|No| IsMultiRow
        IsMultiRow -->|Yes| MultiRowPlace["Multi-row placement<br/>Priority handling"]
        IsMultiRow -->|No| IsInGroup
        IsInGroup -->|Yes| GroupPlace["Group-constrained placement<br/>brickPlace1/brickPlace2"]
        IsInGroup -->|No| StandardPlace["Standard placement<br/>mapMove + shiftMove"]
    end
    
    subgraph "Search Algorithms"
        SearchNearestSite["searchNearestSite()<br/>Diamond search pattern"]
        CanBePlaced["canBePlaced()<br/>Check site availability"]
        CheckPixels["checkPixels()<br/>Verify footprint fits"]
        CheckRegionOverlap["checkRegionOverlap()<br/>Constraint compliance"]
    end
    
    StandardPlace --> SearchNearestSite
    GroupPlace --> SearchNearestSite
    MultiRowPlace --> SearchNearestSite
    SearchNearestSite --> CanBePlaced
    CanBePlaced --> CheckPixels
    CheckPixels --> CheckRegionOverlap
```

**Sources:** [src/dpl/src/Place.cpp:286-330](), [src/dpl/src/Place.cpp:686-778](), [src/dpl/src/Place.cpp:787-814]()

## Key Algorithms

### Site Search Algorithm

The `searchNearestSite()` function implements a diamond search pattern to find the closest legal placement site:

```mermaid
graph TB
    Start["Start at target position"]
    InitQueue["Initialize priority queue<br/>with center point"]
    
    Start --> InitQueue
    InitQueue --> PopQueue["Pop closest unvisited point"]
    PopQueue --> CheckLegal{"canBePlaced()?"}
    CheckLegal -->|Yes| Found["Return legal site"]
    CheckLegal -->|No| AddNeighbors["Add 4-connected neighbors<br/>to priority queue"]
    AddNeighbors --> QueueEmpty{"Queue empty?"}
    QueueEmpty -->|No| PopQueue
    QueueEmpty -->|Yes| NotFound["No legal site found"]
    
    subgraph "Displacement Constraints"
        MaxDispX["max_displacement_x_<br/>Maximum X movement"]
        MaxDispY["max_displacement_y_<br/>Maximum Y movement"]
        GroupBounds["Group boundary<br/>constraints"]
    end
    
    CheckLegal --> MaxDispX
    CheckLegal --> MaxDispY
    CheckLegal --> GroupBounds
```

**Sources:** [src/dpl/src/Place.cpp:686-778](), [src/dpl/src/Place.cpp:787-814]()

### Legality Checking

The placement legality verification involves multiple checks across different constraint types:

| Check Type | Function | Purpose |
|------------|----------|---------|
| Site Alignment | `checkInRows()` | Verify cell aligns with row sites |
| Overlap Detection | `checkOverlap()` | Detect cell-to-cell overlaps |
| Padding Compliance | `checkPadding()` | Verify spacing requirements |
| Region Constraints | `checkRegionPlacement()` | Validate group/region placement |
| Design Rules | `checkDRC()` | Technology-specific rule checking |

**Sources:** [src/dpl/src/CheckPlacement.cpp:27-138](), [src/dpl/src/CheckPlacement.cpp:324-354]()

## Integration Points

### OpenDB Interface

The detailed placement system integrates tightly with the OpenDB database through several key interfaces:

```mermaid
graph LR
    subgraph "OpenDB Entities"
        dbBlock["odb::dbBlock<br/>Design container"]
        dbInst["odb::dbInst<br/>Instance data"]
        dbMaster["odb::dbMaster<br/>Cell master"]
        dbRow["odb::dbRow<br/>Placement row"]
        dbRegion["odb::dbRegion<br/>Constraint region"]
    end
    
    subgraph "DPL Internal Objects"
        Node_Internal["Node<br/>Instance wrapper"]
        Master_Internal["Master<br/>Master wrapper"]
        Architecture_Internal["Architecture<br/>Row data"]
        Group_Internal["Group<br/>Region wrapper"]
    end
    
    dbInst --> Node_Internal
    dbMaster --> Master_Internal
    dbRow --> Architecture_Internal
    dbRegion --> Group_Internal
    
    subgraph "Data Flow"
        Import["importDb()<br/>DB → DPL objects"]
        Export["updateDbInstLocations()<br/>DPL → DB update"]
    end
    
    dbBlock --> Import
    Export --> dbInst
```

**Sources:** [src/dpl/src/dbToOpendp.cpp:35-48](), [src/dpl/src/Opendp.cpp:139-157]()

### Command Interface

The system exposes its functionality through TCL commands that provide user-friendly access to detailed placement operations:

| Command | Function | Purpose |
|---------|----------|---------|
| `detailed_placement` | `detailed_placement_cmd()` | Run detailed placement |
| `check_placement` | `check_placement_cmd()` | Verify placement legality |
| `filler_placement` | `filler_placement_cmd()` | Insert filler cells |
| `set_placement_padding` | `set_padding_*()` | Configure cell padding |
| `optimize_mirroring` | `optimize_mirroring_cmd()` | Optimize cell orientations |

**Sources:** [src/dpl/src/Opendp.tcl:9-55](), [src/dpl/src/Opendp.i:20-118]()

---

# Page: Clock Tree Synthesis

# Clock Tree Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cts/README.md](src/cts/README.md)
- [src/cts/include/cts/TritonCTS.h](src/cts/include/cts/TritonCTS.h)
- [src/cts/src/CMakeLists.txt](src/cts/src/CMakeLists.txt)
- [src/cts/src/Clock.cpp](src/cts/src/Clock.cpp)
- [src/cts/src/Clock.h](src/cts/src/Clock.h)
- [src/cts/src/Clustering.cpp](src/cts/src/Clustering.cpp)
- [src/cts/src/Clustering.h](src/cts/src/Clustering.h)
- [src/cts/src/CtsGraphics.cpp](src/cts/src/CtsGraphics.cpp)
- [src/cts/src/CtsGraphics.h](src/cts/src/CtsGraphics.h)
- [src/cts/src/CtsObserver.h](src/cts/src/CtsObserver.h)
- [src/cts/src/CtsOptions.h](src/cts/src/CtsOptions.h)
- [src/cts/src/HTreeBuilder.cpp](src/cts/src/HTreeBuilder.cpp)
- [src/cts/src/HTreeBuilder.h](src/cts/src/HTreeBuilder.h)
- [src/cts/src/SinkClustering.cpp](src/cts/src/SinkClustering.cpp)
- [src/cts/src/SinkClustering.h](src/cts/src/SinkClustering.h)
- [src/cts/src/TechChar.cpp](src/cts/src/TechChar.cpp)
- [src/cts/src/TechChar.h](src/cts/src/TechChar.h)
- [src/cts/src/TreeBuilder.cpp](src/cts/src/TreeBuilder.cpp)
- [src/cts/src/TreeBuilder.h](src/cts/src/TreeBuilder.h)
- [src/cts/src/TritonCTS.cpp](src/cts/src/TritonCTS.cpp)
- [src/cts/src/TritonCTS.i](src/cts/src/TritonCTS.i)
- [src/cts/src/TritonCTS.tcl](src/cts/src/TritonCTS.tcl)

</details>



Clock Tree Synthesis (CTS) constructs balanced buffer trees to distribute clock signals from clock sources to sequential elements (registers, macros) while minimizing skew and meeting timing constraints. This module implements TritonCTS 2.0 with on-the-fly technology characterization, H-tree topology construction, and obstruction-aware buffer placement.

For information about post-CTS timing optimization, see [Resizer and Gate Sizing](#4.5.1). For information about parasitic estimation used during CTS, see [Parasitic Estimation](#4.5.3).

---

## System Architecture

The CTS system consists of a main orchestrator (`TritonCTS`), technology characterization (`TechChar`), tree builders (`HTreeBuilder`), and sink clustering algorithms. All clock network data is stored in the central OpenDB database.

### Component Overview

```mermaid
graph TB
    User["User: clock_tree_synthesis command"]
    TritonCTS["TritonCTS<br/>Main Orchestrator<br/>runTritonCts()"]
    CtsOptions["CtsOptions<br/>Configuration Parameters"]
    TechChar["TechChar<br/>Technology Characterization<br/>WireSegment LUT"]
    HTreeBuilder["HTreeBuilder<br/>H-Tree Construction"]
    SinkClustering["SinkClustering<br/>Sink Grouping Algorithm"]
    Clock["Clock<br/>Clock Network Data<br/>ClockInst, ClockSubNet"]
    
    subgraph "External Dependencies"
        ODB["OpenDB<br/>dbBlock, dbNet, dbInst"]
        STA["dbSta<br/>Timing Analysis"]
        Resizer["Resizer<br/>Buffer Selection"]
        EstPara["EstimateParasitics<br/>Wire RC"]
        STT["SteinerTreeBuilder<br/>Steiner Trees"]
    end
    
    User --> TritonCTS
    TritonCTS --> CtsOptions
    TritonCTS --> TechChar
    TritonCTS --> HTreeBuilder
    HTreeBuilder --> SinkClustering
    HTreeBuilder --> Clock
    
    TritonCTS --> ODB
    TritonCTS --> STA
    TritonCTS --> Resizer
    TechChar --> EstPara
    TechChar --> STA
    SinkClustering --> STT
```

**Sources**: [src/cts/src/TritonCTS.cpp:62-78](), [src/cts/include/cts/TritonCTS.h:54-243]()

---

## Main Execution Flow

The `TritonCTS::runTritonCts()` method orchestrates the entire CTS process through seven major phases:

```mermaid
flowchart TD
    Start["runTritonCts()"]
    Setup["setupCharacterization()<br/>- Select root/sink buffers<br/>- Create TechChar<br/>- Initialize wire segments"]
    FindRoots["findClockRoots()<br/>- Get clock nets from SDC or user"]
    Populate["populateTritonCTS()<br/>- Build Clock objects<br/>- Separate macro/register sinks<br/>- Clone clock gaters"]
    Check["checkCharacterization()<br/>- Validate buffer masters exist"]
    Build["buildClockTrees()<br/>- For each Clock:<br/>  HTreeBuilder.run()"]
    WriteDB["writeDataToDb()<br/>- Create dbInst for buffers<br/>- Create dbNet for subnets<br/>- Report metrics"]
    SetProp["setAllClocksPropagated()<br/>- Update STA clock constraints"]
    Repair["repairClockNets()<br/>- Optional: fix long wires"]
    Balance["balanceMacroRegisterLatencies()<br/>- Insert delay buffers"]
    End["Cleanup & Reset"]
    
    Start --> Setup
    Setup --> FindRoots
    FindRoots --> Populate
    Populate --> Check
    Check --> Build
    Build --> WriteDB
    WriteDB --> SetProp
    SetProp --> Repair
    Repair --> Balance
    Balance --> End
```

**Sources**: [src/cts/src/TritonCTS.cpp:85-123]()

### Phase Details

| Phase | Purpose | Key Methods |
|-------|---------|-------------|
| Setup Characterization | Select buffers and create wire segment LUT | `setupCharacterization()`, `TechChar::create()` |
| Find Clock Roots | Identify clock source nets | `findClockRoots()` |
| Populate TritonCTS | Build `Clock` objects from database | `populateTritonCTS()`, `initOneClockTree()` |
| Check Characterization | Verify buffer masters exist in database | `checkCharacterization()` |
| Build Clock Trees | Construct H-trees for each clock | `buildClockTrees()`, `HTreeBuilder::run()` |
| Write to Database | Create physical instances and nets | `writeDataToDb()`, `writeClockNetsToDb()` |
| Set Propagated | Mark clocks as propagated in STA | `setAllClocksPropagated()` |
| Repair (Optional) | Fix long wire violations | `repairClockNets()` |
| Balance Latencies | Insert delay buffers for macro/register balance | `balanceMacroRegisterLatencies()` |

**Sources**: [src/cts/src/TritonCTS.cpp:85-123](), [src/cts/src/TritonCTS.cpp:198-255](), [src/cts/src/TritonCTS.cpp:289-298]()

---

## Technology Characterization

`TechChar` performs on-the-fly characterization of wire segments with different buffer configurations. It creates a lookup table (LUT) of `WireSegment` objects indexed by normalized length, load capacitance, and output slew.

### WireSegment Characterization Process

```mermaid
flowchart LR
    Init["initCharacterization()<br/>- Select characterization buffer<br/>- Define wire lengths to test<br/>- Define slew/cap ranges"]
    Create["createPatterns()<br/>- Pure wire<br/>- 1 buffer + wire<br/>- 2 buffers + wire<br/>..."]
    Compute["computeTopologyResults()<br/>- Set parasitics on wires<br/>- Run STA timing analysis<br/>- Extract delay, slew, power"]
    Compile["compileLut()<br/>- Normalize values to [1, 255]<br/>- Create WireSegment objects<br/>- Index by (length, load, slew)"]
    
    Init --> Create
    Create --> Compute
    Compute --> Compile
```

**Sources**: [src/cts/src/TechChar.cpp:466-687](), [src/cts/src/TechChar.h:131-289]()

### WireSegment Data Structure

Each `WireSegment` represents a characterized wire segment solution:

```mermaid
classDiagram
    class WireSegment {
        +uint8_t length
        +uint8_t load
        +uint8_t outputSlew
        +uint8_t inputCap
        +uint8_t inputSlew
        +double power
        +unsigned delay
        +vector~double~ bufferLocations
        +vector~string~ bufferMasters
        +int wl2FirstBuffer
        +int lastWl
        +getNumBuffers() unsigned
        +isBuffered() bool
    }
    
    class TechChar {
        +vector~WireSegment~ wireSegments_
        +map~unsigned, deque~unsigned~~ keyToWireSegments_
        +createWireSegment() WireSegment&
        +forEachWireSegment() void
        +getWireSegment(idx) WireSegment
        +computeKey(length, load, slew) unsigned
    }
    
    TechChar --> WireSegment : stores
```

The key is computed as: `key = length | (load << 8) | (outputSlew << 16)` allowing fast lookup of wire segments by their normalized parameters.

**Sources**: [src/cts/src/TechChar.h:55-127](), [src/cts/src/TechChar.cpp:188-209]()

---

## Clock Network Data Model

The `Clock` class represents a complete clock network, containing sinks and buffers organized into subnets.

### Clock Network Structure

```mermaid
classDiagram
    class Clock {
        +string netName_
        +string clockPin_
        +string sdcClockName_
        +deque~ClockInst~ sinks_
        +deque~ClockInst~ buffers_
        +deque~ClockSubNet~ subNets_
        +odb::dbNet* netObj_
        +addClockBuffer() ClockInst&
        +addSubNet() ClockSubNet&
        +forEachSink() void
        +computeSinkRegion() Box~int~
    }
    
    class ClockInst {
        +string name_
        +string master_
        +InstType type_
        +Point~int~ location_
        +odb::dbInst* instObj_
        +odb::dbITerm* inputPinObj_
        +float inputCap_
        +double insertionDelay_
        +float outputCap_
        +isClockBuffer() bool
    }
    
    class ClockSubNet {
        +string name_
        +deque~ClockInst*~ instances_
        +int level_
        +bool leafLevel_
        +odb::dbNet* netObj_
        +addInst() void
        +getNumSinks() unsigned
        +isLeafLevel() bool
    }
    
    Clock "1" --> "*" ClockInst : contains
    Clock "1" --> "*" ClockSubNet : contains
    ClockSubNet "1" --> "*" ClockInst : references
```

**Sources**: [src/cts/src/Clock.h:1-181](), [src/cts/src/Clock.cpp:19-33]()

### Instance Types

- **CLOCK_SINK**: Sequential elements (registers, macro clock pins) that receive the clock
- **CLOCK_BUFFER**: Inserted buffers that drive the clock tree

**Sources**: [src/cts/src/Clock.h:26-30]()

---

## H-Tree Construction

`HTreeBuilder` implements the main tree construction algorithm using an H-tree topology. The process involves sink clustering, topology computation, and buffer insertion.

### HTreeBuilder Execution Flow

```mermaid
flowchart TD
    Start["HTreeBuilder::run()"]
    InitSinkRegion["initSinkRegion()<br/>- Get sink locations<br/>- Normalize to wire segment units"]
    PreCluster["preSinkClustering()<br/>- Run SinkClustering algorithm<br/>- Create leaf buffers<br/>- Update topLevelSinksClustered_"]
    InitTopology["initTopology()<br/>- Determine number of H-tree levels<br/>- Compute segment lengths"]
    RunTopology["runTopologyRecursive()<br/>For each level:<br/>- Determine branching points<br/>- Map sinks to branches"]
    ComputeWires["computeLevelWireLengths()<br/>- Select wire segments from LUT<br/>- Compute slew/cap"]
    CreateBuffers["createClockBuffers()<br/>- Legalize buffer locations<br/>- Add to Clock object"]
    End["Return"]
    
    Start --> InitSinkRegion
    InitSinkRegion --> PreCluster
    PreCluster --> InitTopology
    InitTopology --> RunTopology
    RunTopology --> ComputeWires
    ComputeWires --> CreateBuffers
    CreateBuffers --> End
```

**Sources**: [src/cts/src/HTreeBuilder.cpp:1295-1589]()

### Level Topology

Each level of the H-tree is represented by a `LevelTopology` object:

```mermaid
classDiagram
    class LevelTopology {
        +double length_
        +unsigned outputSlew_
        +unsigned outputCap_
        +vector~unsigned~ wireSegments_
        +vector~Point~double~~ branchPointLoc_
        +vector~unsigned~ parents_
        +vector~ClockSubNet*~ branchDrivingSubNet_
        +vector~vector~Point~double~~~ branchSinkLocs_
        +addBranchingPoint() unsigned
        +addSinkToBranch() void
        +getBranchingPoint() Point~double~&
        +getWireSegments() vector~unsigned~
    }
```

The topology maintains parent-child relationships between branching points, allowing hierarchical H-tree construction from root to leaves.

**Sources**: [src/cts/src/HTreeBuilder.h:63-151]()

---

## Sink Clustering

`SinkClustering` groups sinks into clusters before H-tree construction. This reduces the number of top-level sinks and improves clock tree structure.

### Clustering Algorithm

```mermaid
flowchart TD
    AddPoints["Add sink points and capacitances"]
    Normalize["normalizePoints()<br/>- Scale to [0, 1]<br/>- Compute maxInternalDiameter_"]
    ComputeTheta["computeAllThetas()<br/>- Compute theta (space-filling curve)<br/>- For each point"]
    Sort["sortPoints()<br/>- Sort by theta value"]
    FindMatching["findBestMatching()<br/>- Create groupSize solutions<br/>- Iterate through sorted points<br/>- Group into clusters"]
    CheckCost["For each cluster:<br/>- Check max diameter constraint<br/>- Check max cap constraint<br/>- Compute cost"]
    SelectBest["Select best solution:<br/>- Minimum cost<br/>- Valid constraints"]
    CreateBuffers["Create leaf buffers at<br/>cluster centers"]
    
    AddPoints --> Normalize
    Normalize --> ComputeTheta
    ComputeTheta --> Sort
    Sort --> FindMatching
    FindMatching --> CheckCost
    CheckCost --> SelectBest
    SelectBest --> CreateBuffers
```

**Sources**: [src/cts/src/SinkClustering.cpp:166-197](), [src/cts/src/SinkClustering.cpp:199-361]()

### Theta-Based Ordering

The theta computation uses a space-filling curve to order sinks spatially. This ensures nearby sinks are grouped together:

- **Input**: Normalized (x, y) coordinates in [0, 1] × [0, 1]
- **Output**: Theta value in [0, 1]
- **Algorithm**: Recursive quadrant-based computation

**Sources**: [src/cts/src/SinkClustering.cpp:125-143]()

### Clustering Constraints

Clusters must satisfy one or both constraints:

| Constraint Type | Parameter | Purpose |
|----------------|-----------|---------|
| Max Diameter | `sink_clustering_max_diameter` | Limits physical size of cluster |
| Max Capacitance | `sink_buffer_input_cap * kMaxCapFactor` | Limits total capacitance driven by leaf buffer |

**Sources**: [src/cts/src/SinkClustering.cpp:214-251]()

---

## Buffer Placement and Legalization

Buffers must be placed at legal locations avoiding blockages and overlaps.

### Legalization Process

```mermaid
flowchart TD
    ComputeLoc["Compute ideal buffer location<br/>(e.g., H-tree branching point)"]
    CheckLegal["checkLegalityLoc()<br/>- Check if inside blockage<br/>- Check if location occupied"]
    Legal{Legal?}
    Return["Return location"]
    FindBlockage["findBlockage()<br/>- Find overlapping blockage"]
    FindLegal["findLegalLocations()<br/>- 4 blockage corners<br/>- 4 edge midpoints<br/>- 4 diagonal intersections"]
    SelectBest["findBestLegalLocation()<br/>- Minimize distance change<br/>- Minimize sink distance"]
    AdjustAlong["adjustAlongBlockage()<br/>- Move along blockage edge"]
    AdjustBeyond["adjustBeyondBlockage()<br/>- Move beyond blockage<br/>- Try 5 candidate points"]
    Collision["resolveLocationCollision()<br/>- Jitter x coordinate<br/>- Avoid duplicate locations"]
    
    ComputeLoc --> CheckLegal
    CheckLegal --> Legal
    Legal -->|Yes| Collision
    Legal -->|No| FindBlockage
    FindBlockage --> FindLegal
    FindLegal --> SelectBest
    SelectBest --> AdjustAlong
    AdjustAlong --> AdjustBeyond
    AdjustBeyond --> Collision
    Collision --> Return
```

**Sources**: [src/cts/src/HTreeBuilder.cpp:498-584](), [src/cts/src/HTreeBuilder.cpp:628-695](), [src/cts/src/HTreeBuilder.cpp:739-794]()

### Blockage Handling

The system merges hard macros and placement blockages with bloat to create unified blockage regions:

```mermaid
graph LR
    Macros["Hard Macros<br/>dbInst::isBlock()"]
    Blockages["Hard Blockages<br/>dbBlockage"]
    Merge["Merge with bloat<br/>bloat_h = bufferHeight/2<br/>bloat_w = bufferWidth/2"]
    Final["Final blockages_<br/>vector~odb::Rect~"]
    
    Macros --> Merge
    Blockages --> Merge
    Merge --> Final
```

**Sources**: [src/cts/src/TreeBuilder.cpp:25-78]()

---

## Configuration Options

`CtsOptions` manages all configuration parameters for CTS.

### Key Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `bufferList_` | `vector<string>` | List of buffers to use | Inferred from Liberty |
| `rootBuffer_` | `string` | Root buffer master | First in bufferList or inferred |
| `sinkBuffer_` | `string` | Sink clustering buffer | Inferred based on max cap |
| `wireSegmentUnit_` | `unsigned` | Wire segment characterization unit (DBU) | 10 × buffer height |
| `maxDiameter_` | `double` | Max cluster diameter (microns) | 50 |
| `sinkClustersSize_` | `unsigned` | Max sinks per cluster | 20 |
| `sinkClusteringLevels_` | `unsigned` | Number of clustering levels | 0 |
| `sinkClusteringEnable_` | `bool` | Enable sink clustering | true |
| `obsAware_` | `bool` | Obstruction-aware buffering | true |
| `insertionDelay_` | `bool` | Consider sink insertion delays | true |
| `dummyLoad_` | `bool` | Insert dummy loads for balance | true |
| `repairClockNets_` | `bool` | Repair long wires | false |

**Sources**: [src/cts/src/CtsOptions.h:28-426]()

### Buffer Selection

Buffers are selected based on maximum capacitance limits:

1. **Root Buffer**: Selected to drive long wires from root to first branching level
2. **Sink Buffer**: Selected to drive clustered sinks

The selection algorithm (`selectBestMaxCapBuffer()`) chooses the smallest buffer that can drive the estimated wire capacitance:

**Sources**: [src/cts/src/TritonCTS.cpp:805-853](), [src/cts/src/TritonCTS.cpp:722-753](), [src/cts/src/TritonCTS.cpp:764-801]()

---

## Tree Types

CTS supports three tree types for handling different sink types:

```mermaid
graph TD
    RegularTree["RegularTree<br/>- Drives both macros and registers<br/>- Default tree type"]
    MacroTree["MacroTree<br/>- Parent tree driving macro cells<br/>- Considers insertion delays<br/>- Child: RegisterTree"]
    RegisterTree["RegisterTree<br/>- Child tree driving registers only<br/>- No insertion delays"]
    
    RegularTree -.->|Alternative| MacroTree
    MacroTree -->|Parent of| RegisterTree
```

The tree type is set based on whether macro and register sinks are separated:

**Sources**: [src/cts/src/TreeBuilder.h:50-55](), [src/cts/src/TritonCTS.cpp:1900-2173]()

### Macro/Register Separation

When a clock net drives both macros (with insertion delays) and registers (without insertion delays), CTS can separate them:

1. Create a MacroTree for macro sinks
2. Insert a buffer at the macro tree root
3. Create a RegisterTree as child of MacroTree for register sinks
4. Balance latencies using delay buffers

**Sources**: [src/cts/src/TritonCTS.cpp:2066-2139]()

---

## Database Integration

CTS reads from and writes to OpenDB throughout its execution.

### Write to Database

The `writeDataToDb()` method creates physical database objects:

```mermaid
flowchart LR
    ClockData["Clock object<br/>with ClockInst buffers<br/>and ClockSubNet subnets"]
    CreateInst["Create dbInst<br/>for each ClockInst buffer"]
    CreateNet["Create dbNet<br/>for each ClockSubNet"]
    ConnectITerms["Connect dbITerms<br/>to dbNets"]
    SetLocation["Set dbInst placement<br/>status = PLACED"]
    UpdateDB["OpenDB updated"]
    
    ClockData --> CreateInst
    CreateInst --> CreateNet
    CreateNet --> ConnectITerms
    ConnectITerms --> SetLocation
    SetLocation --> UpdateDB
```

**Sources**: [src/cts/src/TritonCTS.cpp:497-558](), [src/cts/src/TritonCTS.cpp:2267-2486]()

### Instance Naming Prefixes

| Prefix | Purpose | Example |
|--------|---------|---------|
| `clkbuf_` | H-tree level buffers | `clkbuf_0_clk` |
| `clkbuf_leaf_` | First-level sink drivers | `clkbuf_leaf_0` |
| `clkbuf_leaf2_` | Second-level sink drivers | `clkbuf_leaf2_0` |
| `clkbuf_regs_` | Register tree root | `clkbuf_regs_0` |
| `clkload_` | Dummy load cells | `clkload_0_0` |
| `delaybuf_` | Delay buffers for latency balance | `delaybuf_0` |
| `clone_` | Cloned clock gaters | `clone_1_icg_name` |

**Sources**: [src/cts/src/HTreeBuilder.cpp:210-243](), [src/cts/src/TritonCTS.cpp:2861-2945]()

---

## Latency Balancing

After tree construction, `balanceMacroRegisterLatencies()` inserts delay buffers to balance latencies between macro and register paths.

### Delay Buffer Insertion

```mermaid
flowchart TD
    Compute["Compute ideal output caps<br/>for each ClockInst<br/>based on fanout"]
    Compare["Compare actual vs ideal output cap"]
    NeedDelay{Need delay<br/>buffer?}
    SelectDummy["Select dummy cell<br/>from candidates<br/>(smallest inverter/buffer)"]
    InsertDummy["Insert dummy at<br/>ClockInst location"]
    UpdateSubNet["Update ClockSubNet<br/>connections"]
    Next["Next ClockInst"]
    
    Compute --> Compare
    Compare --> NeedDelay
    NeedDelay -->|Yes| SelectDummy
    NeedDelay -->|No| Next
    SelectDummy --> InsertDummy
    InsertDummy --> UpdateSubNet
    UpdateSubNet --> Next
```

The number of dummy buffers inserted is controlled by `delay_buffer_derate` parameter (default 1.0 = insert all needed buffers).

**Sources**: [src/cts/src/TritonCTS.cpp:2827-3054]()

---

## Non-Default Rules (NDR)

CTS can apply 2× spacing NDRs to clock nets using different strategies:

| Strategy | Description |
|----------|-------------|
| `NONE` | No NDR applied |
| `ROOT_ONLY` | NDR on root level only |
| `HALF` | NDR on first half of tree levels |
| `FULL` | NDR on all levels except leaf |

**Sources**: [src/cts/src/CtsOptions.h:30-42](), [src/cts/src/TritonCTS.cpp:2522-2664]()

---

## Graphics and Debugging

`CtsGraphics` provides visualization of the clock tree construction process through the GUI:

- Draws clock sinks, buffers, and connections
- Shows sink clustering results
- Displays H-tree topology

**Sources**: [src/cts/src/CtsGraphics.cpp:1-194](), [src/cts/src/CtsGraphics.h:1-61]()

---

# Page: Routing

# Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drt/src/TritonRoute.cpp](src/drt/src/TritonRoute.cpp)
- [src/drt/src/TritonRoute.i](src/drt/src/TritonRoute.i)
- [src/drt/src/TritonRoute.tcl](src/drt/src/TritonRoute.tcl)
- [src/drt/src/db/tech/frConstraint.h](src/drt/src/db/tech/frConstraint.h)
- [src/drt/src/db/tech/frLayer.h](src/drt/src/db/tech/frLayer.h)
- [src/drt/src/db/tech/frTechObject.h](src/drt/src/db/tech/frTechObject.h)
- [src/drt/src/distributed/RoutingCallBack.h](src/drt/src/distributed/RoutingCallBack.h)
- [src/drt/src/distributed/RoutingJobDescription.h](src/drt/src/distributed/RoutingJobDescription.h)
- [src/drt/src/dr/FlexDR.cpp](src/drt/src/dr/FlexDR.cpp)
- [src/drt/src/dr/FlexDR.h](src/drt/src/dr/FlexDR.h)
- [src/drt/src/dr/FlexDR_end.cpp](src/drt/src/dr/FlexDR_end.cpp)
- [src/drt/src/dr/FlexDR_graphics.cpp](src/drt/src/dr/FlexDR_graphics.cpp)
- [src/drt/src/dr/FlexDR_init.cpp](src/drt/src/dr/FlexDR_init.cpp)
- [src/drt/src/dr/FlexDR_maze.cpp](src/drt/src/dr/FlexDR_maze.cpp)
- [src/drt/src/dr/FlexDR_rq.cpp](src/drt/src/dr/FlexDR_rq.cpp)
- [src/drt/src/dr/FlexGridGraph.cpp](src/drt/src/dr/FlexGridGraph.cpp)
- [src/drt/src/dr/FlexGridGraph.h](src/drt/src/dr/FlexGridGraph.h)
- [src/drt/src/dr/FlexGridGraph_maze.cpp](src/drt/src/dr/FlexGridGraph_maze.cpp)
- [src/drt/src/dr/FlexWavefront.h](src/drt/src/dr/FlexWavefront.h)
- [src/drt/src/frBaseTypes.h](src/drt/src/frBaseTypes.h)
- [src/drt/src/frRegionQuery.cpp](src/drt/src/frRegionQuery.cpp)
- [src/drt/src/gc/FlexGC.cpp](src/drt/src/gc/FlexGC.cpp)
- [src/drt/src/gc/FlexGC.h](src/drt/src/gc/FlexGC.h)
- [src/drt/src/gc/FlexGC_cut.cpp](src/drt/src/gc/FlexGC_cut.cpp)
- [src/drt/src/gc/FlexGC_eol.cpp](src/drt/src/gc/FlexGC_eol.cpp)
- [src/drt/src/gc/FlexGC_impl.h](src/drt/src/gc/FlexGC_impl.h)
- [src/drt/src/gc/FlexGC_inf.cpp](src/drt/src/gc/FlexGC_inf.cpp)
- [src/drt/src/gc/FlexGC_main.cpp](src/drt/src/gc/FlexGC_main.cpp)
- [src/drt/src/global.cpp](src/drt/src/global.cpp)
- [src/drt/src/global.h](src/drt/src/global.h)
- [src/drt/src/gr/FlexGR.h](src/drt/src/gr/FlexGR.h)
- [src/drt/src/gr/FlexGRCMap.h](src/drt/src/gr/FlexGRCMap.h)
- [src/drt/src/gr/FlexGRGridGraph.h](src/drt/src/gr/FlexGRGridGraph.h)
- [src/drt/src/gr/FlexGRGridGraph_maze.cpp](src/drt/src/gr/FlexGRGridGraph_maze.cpp)
- [src/drt/src/gr/FlexGRWavefront.h](src/drt/src/gr/FlexGRWavefront.h)
- [src/drt/src/gr/FlexGR_maze.cpp](src/drt/src/gr/FlexGR_maze.cpp)
- [src/drt/src/gr/FlexGR_rq.cpp](src/drt/src/gr/FlexGR_rq.cpp)
- [src/drt/src/io/io.cpp](src/drt/src/io/io.cpp)
- [src/drt/src/io/io.h](src/drt/src/io/io.h)
- [src/drt/src/io/io_parser_helper.cpp](src/drt/src/io/io_parser_helper.cpp)
- [src/drt/src/io/io_pin.cpp](src/drt/src/io/io_pin.cpp)
- [src/drt/src/rp/FlexRP.cpp](src/drt/src/rp/FlexRP.cpp)
- [src/drt/src/rp/FlexRP.h](src/drt/src/rp/FlexRP.h)
- [src/drt/src/rp/FlexRP_init.cpp](src/drt/src/rp/FlexRP_init.cpp)
- [src/drt/src/rp/FlexRP_prep.cpp](src/drt/src/rp/FlexRP_prep.cpp)
- [src/drt/src/ta/FlexTA.cpp](src/drt/src/ta/FlexTA.cpp)
- [src/drt/src/ta/FlexTA.h](src/drt/src/ta/FlexTA.h)
- [src/drt/src/ta/FlexTA_assign.cpp](src/drt/src/ta/FlexTA_assign.cpp)
- [src/drt/src/ta/FlexTA_end.cpp](src/drt/src/ta/FlexTA_end.cpp)
- [src/drt/src/ta/FlexTA_init.cpp](src/drt/src/ta/FlexTA_init.cpp)
- [src/drt/src/ta/FlexTA_rq.cpp](src/drt/src/ta/FlexTA_rq.cpp)
- [src/drt/test/fixture.cpp](src/drt/test/fixture.cpp)
- [src/drt/test/fixture.h](src/drt/test/fixture.h)
- [src/drt/test/gcTest.cpp](src/drt/test/gcTest.cpp)
- [src/grt/include/grt/GRoute.h](src/grt/include/grt/GRoute.h)
- [src/grt/include/grt/GlobalRouter.h](src/grt/include/grt/GlobalRouter.h)
- [src/grt/include/grt/RoutePt.h](src/grt/include/grt/RoutePt.h)
- [src/grt/src/GlobalRouter.cpp](src/grt/src/GlobalRouter.cpp)
- [src/grt/src/GlobalRouter.i](src/grt/src/GlobalRouter.i)
- [src/grt/src/GlobalRouter.tcl](src/grt/src/GlobalRouter.tcl)
- [src/grt/src/Grid.cpp](src/grt/src/Grid.cpp)
- [src/grt/src/Grid.h](src/grt/src/Grid.h)
- [src/grt/src/Net.cpp](src/grt/src/Net.cpp)
- [src/grt/src/Net.h](src/grt/src/Net.h)
- [src/grt/src/Pin.cpp](src/grt/src/Pin.cpp)
- [src/grt/src/Pin.h](src/grt/src/Pin.h)
- [src/grt/src/RoutingTracks.h](src/grt/src/RoutingTracks.h)
- [src/grt/src/fastroute/include/DataType.h](src/grt/src/fastroute/include/DataType.h)
- [src/grt/src/fastroute/include/FastRoute.h](src/grt/src/fastroute/include/FastRoute.h)
- [src/grt/src/fastroute/include/Graph2D.h](src/grt/src/fastroute/include/Graph2D.h)
- [src/grt/src/fastroute/src/FastRoute.cpp](src/grt/src/fastroute/src/FastRoute.cpp)
- [src/grt/src/fastroute/src/RSMT.cpp](src/grt/src/fastroute/src/RSMT.cpp)
- [src/grt/src/fastroute/src/RipUp.cpp](src/grt/src/fastroute/src/RipUp.cpp)
- [src/grt/src/fastroute/src/graph2d.cpp](src/grt/src/fastroute/src/graph2d.cpp)
- [src/grt/src/fastroute/src/maze.cpp](src/grt/src/fastroute/src/maze.cpp)
- [src/grt/src/fastroute/src/maze3D.cpp](src/grt/src/fastroute/src/maze3D.cpp)
- [src/grt/src/fastroute/src/route.cpp](src/grt/src/fastroute/src/route.cpp)
- [src/grt/src/fastroute/src/utility.cpp](src/grt/src/fastroute/src/utility.cpp)

</details>



## Purpose and Scope

This page provides an overview of the **Routing** stage in OpenROAD's physical design flow. Routing is the process of creating physical wire connections between placed cells to implement the design's logical netlist while adhering to design rules and manufacturing constraints.

The routing stage consists of three main phases:
1. **Global Routing** - creates high-level routing guides that assign nets to routing resources
2. **Detailed Routing** - generates DRC-clean wire geometries following the global routing guides
3. **Antenna Repair** - fixes antenna rule violations by inserting diodes or using layer jumping

Routing operates on a placed design from the previous flow stages (see [Placement](#4.2) and [Clock Tree Synthesis](#4.3)) and produces routed wires stored in OpenDB that can be used for parasitic extraction (see [RC Extraction](#4.6)).

For detailed information on specific routing subsystems:
- Global routing implementation: see [Global Routing](#4.4.1)
- Detailed routing implementation: see [Detailed Routing](#4.4.2)
- Pin access analysis: see [Pin Access and Track Assignment](#4.4.3)
- Antenna violation repair: see [Antenna Repair](#4.5.2)

**Sources:** [README.md:183-194]()

---

## Routing Stage Overview

The routing stage transforms a placed netlist into physical wire geometries. This is a two-phase process that separates the global resource allocation problem from the detailed geometry generation problem:

| Phase | Tool | Purpose | Output |
|-------|------|---------|--------|
| **Global Routing** | `grt::GlobalRouter` (FastRoute) | Decompose nets into routing segments, assign to routing grid cells, manage congestion | Routing guides per net segment |
| **Detailed Routing** | `drt::TritonRoute` (FlexDR) | Generate exact wire geometries on the grid graph, satisfy all design rules | DRC-clean wires and vias in OpenDB |
| **Antenna Repair** | `grt::RepairAntennas` / `ant::AntennaChecker` | Detect and fix antenna violations | Diode insertions or layer jumpers |

```mermaid
graph LR
    subgraph "Input"
        PLACED["Placed Design<br/>Cell Locations<br/>Netlist"]
        PDN["PDN Wires<br/>Power Grid"]
        TECH["Technology<br/>LEF Rules"]
    end
    
    subgraph "Global Routing"
        GR_DECOMP["Net Decomposition<br/>Steiner Trees"]
        GR_MAZE["Maze Routing<br/>Congestion-Aware"]
        GR_LAYER["Layer Assignment"]
        GR_GUIDES["Routing Guides<br/>odb::dbGuide"]
    end
    
    subgraph "Antenna Repair"
        ANT_CHECK["Antenna Detection<br/>Calculate Ratios"]
        ANT_FIX["Repair Strategy<br/>Diodes/Jumpers"]
    end
    
    subgraph "Detailed Routing"
        DR_PINACCESS["Pin Access<br/>Analysis"]
        DR_TRACK["Track Assignment"]
        DR_MAZE["Grid Graph<br/>Maze Routing"]
        DR_DRC["FlexGC<br/>DRC Checking"]
        DR_WIRES["Physical Wires<br/>odb::dbSWire"]
    end
    
    subgraph "Output"
        ROUTED["Routed Design<br/>OpenDB"]
        RCX["RC Extraction<br/>Ready"]
    end
    
    PLACED --> GR_DECOMP
    PDN --> GR_DECOMP
    TECH --> GR_DECOMP
    
    GR_DECOMP --> GR_MAZE
    GR_MAZE --> GR_LAYER
    GR_LAYER --> GR_GUIDES
    
    GR_GUIDES --> ANT_CHECK
    ANT_CHECK --> ANT_FIX
    ANT_FIX --> GR_GUIDES
    
    GR_GUIDES --> DR_PINACCESS
    DR_PINACCESS --> DR_TRACK
    DR_TRACK --> DR_MAZE
    DR_MAZE --> DR_DRC
    DR_DRC --> DR_MAZE
    DR_DRC --> DR_WIRES
    
    DR_WIRES --> ROUTED
    ROUTED --> RCX
```

**Routing Flow Diagram**

The routing stage follows this sequence:
1. **Global routing** assigns net segments to routing grid cells using maze routing algorithms, managing layer assignment and congestion
2. **Antenna repair** analyzes the global routing result and fixes violations before detailed routing
3. **Detailed routing** performs pin access analysis, track assignment, and generates actual wire geometries with iterative DRC checking

**Sources:** [README.md:183-194](), High-level diagrams (Diagram 2, Diagram 5)

---

## Routing Architecture

The routing system is organized around two main modules that operate sequentially:

```mermaid
graph TB
    subgraph "OpenROAD Core"
        OPENROAD["ord::OpenRoad"]
        ODB["odb::dbDatabase"]
        STA["sta::dbSta"]
    end
    
    subgraph "Global Routing Module (grt)"
        GRT["grt::GlobalRouter"]
        FASTROUTE["FastRouteCore*<br/>fastroute_"]
        GRID["Grid*<br/>grid_"]
        ANT_REPAIR["RepairAntennas*<br/>repair_antennas_"]
        NETROUTES["NetRouteMap<br/>routes_"]
    end
    
    subgraph "Detailed Routing Module (drt)"
        TRITONROUTE["drt::TritonRoute"]
        FLEXDR["FlexDR"]
        WORKERS["FlexDRWorker<br/>parallel workers"]
        FLEXGC["FlexGC"]
        PINACCESS["FlexPA"]
        TRACKASSIGN["FlexTA"]
    end
    
    subgraph "Support Services"
        STT["stt::SteinerTreeBuilder"]
        ANT_CHECK["ant::AntennaChecker"]
    end
    
    OPENROAD --> GRT
    OPENROAD --> TRITONROUTE
    
    ODB --> GRT
    ODB --> TRITONROUTE
    STA --> GRT
    
    GRT --> FASTROUTE
    GRT --> GRID
    GRT --> ANT_REPAIR
    GRT --> NETROUTES
    
    STT --> FASTROUTE
    ANT_CHECK --> ANT_REPAIR
    
    NETROUTES --> ODB
    
    TRITONROUTE --> FLEXDR
    TRITONROUTE --> PINACCESS
    TRITONROUTE --> TRACKASSIGN
    
    FLEXDR --> WORKERS
    WORKERS --> FLEXGC
    FLEXGC --> WORKERS
    
    WORKERS --> ODB
```

**Routing System Architecture**

The routing system has these key characteristics:

- **Independent Modules**: Global routing (`grt::GlobalRouter`) and detailed routing (`drt::TritonRoute`) are separate modules that operate sequentially
- **Sequential Execution**: Global routing must complete before detailed routing begins, with routing guides stored in OpenDB (`odb::dbGuide`) serving as the interface
- **Shared Database**: Both modules read from and write to `odb::dbDatabase`, with global routing writing guides and detailed routing writing special wires (`odb::dbSWire`)
- **Timing Integration**: `GlobalRouter` uses `sta::dbSta` for timing-driven routing decisions, storing critical net information
- **Steiner Tree Service**: `FastRouteCore` uses `stt::SteinerTreeBuilder` for net decomposition into 2-pin connections
- **Antenna Integration**: `ant::AntennaChecker` detects violations, and `grt::RepairAntennas` performs fixes via diode insertion or layer jumping

**Class Hierarchy:**
- `GlobalRouter` owns `FastRouteCore* fastroute_`, `Grid* grid_`, and `RepairAntennas* repair_antennas_`
- `TritonRoute` orchestrates `FlexPA`, `FlexTA`, and `FlexDR` in sequence
- `FlexDR` creates multiple `FlexDRWorker` instances for parallel detailed routing
- Each `FlexDRWorker` uses `FlexGC` for design rule checking

**Sources:** [src/grt/include/grt/GlobalRouter.h:113-580](), [src/drt/src/TritonRoute.cpp:68-90](), [src/drt/src/dr/FlexDR.h:1-770]()

---

## Data Flow Through Routing

Routing consumes data from previous flow stages and produces routed wire geometries:

```mermaid
graph TB
    subgraph "Input Data"
        DBINST["odb::dbInst<br/>x,y coordinates"]
        DBNET["odb::dbNet<br/>connectivity"]
        DBBTERM["odb::dbBTerm<br/>port pins"]
        DBITERM["odb::dbITerm<br/>instance pins"]
        DBTECH["odb::dbTech<br/>layers, rules"]
        DBTRACK["odb::dbTrackGrid<br/>track spacing"]
    end
    
    subgraph "Global Routing (grt::GlobalRouter)"
        INITFR["initFastRoute()<br/>setup grid"]
        FINDNETS["findNets()<br/>Net* objects"]
        STEINER["stt_builder_->buildTree()<br/>Steiner decomposition"]
        FASTRUN["fastroute_->run()<br/>maze routing"]
        NETROUTES["NetRouteMap routes_<br/>GRoute segments"]
        SAVEGUIDES["saveGuides()<br/>write to DB"]
    end
    
    subgraph "Antenna Repair"
        ANTCHECK["antenna_checker_->check()<br/>calculate ratios"]
        ANTREPAIR["repair_antennas_->repair()<br/>insert diodes"]
        JUMPERS["jumperInsertion()<br/>layer changes"]
    end
    
    subgraph "Detailed Routing (drt::TritonRoute)"
        IOPARSER["io::Parser<br/>read from DB"]
        FLEXPA["FlexPA::main()<br/>pin access"]
        FLEXTA["FlexTA::main()<br/>track assignment"]
        FLEXDR["FlexDR::main()<br/>detailed routing"]
        WORKERS["FlexDRWorker<br/>parallel routing"]
        FLEXGC["FlexGC::check()<br/>DRC checking"]
        IOWRITER["io::Writer<br/>write to DB"]
    end
    
    subgraph "Output Data"
        DBGUIDE["odb::dbGuide<br/>routing guides"]
        DBSWIRE["odb::dbSWire<br/>routed wires"]
        DIODES["odb::dbInst<br/>diode cells"]
    end
    
    DBINST --> INITFR
    DBNET --> FINDNETS
    DBBTERM --> FINDNETS
    DBITERM --> FINDNETS
    DBTECH --> INITFR
    DBTRACK --> INITFR
    
    INITFR --> FINDNETS
    FINDNETS --> STEINER
    STEINER --> FASTRUN
    FASTRUN --> NETROUTES
    NETROUTES --> SAVEGUIDES
    SAVEGUIDES --> DBGUIDE
    
    DBGUIDE --> ANTCHECK
    ANTCHECK --> ANTREPAIR
    ANTREPAIR --> DIODES
    ANTREPAIR --> JUMPERS
    JUMPERS --> DBGUIDE
    
    DBGUIDE --> IOPARSER
    IOPARSER --> FLEXPA
    FLEXPA --> FLEXTA
    FLEXTA --> FLEXDR
    FLEXDR --> WORKERS
    WORKERS --> FLEXGC
    FLEXGC --> WORKERS
    WORKERS --> IOWRITER
    IOWRITER --> DBSWIRE
```

**Data Flow Through Routing Stages**

Key data transformations:

1. **Global Routing Input**: 
   - `GlobalRouter::initFastRoute()` reads `odb::dbInst` locations, `odb::dbTrackGrid` for track spacing
   - `GlobalRouter::findNets()` creates internal `Net*` objects from `odb::dbNet`, `odb::dbBTerm`, `odb::dbITerm`
   - `FastRouteCore::run()` performs maze routing on the grid graph

2. **Global Routing Output**: 
   - `GlobalRouter::saveGuides()` writes `odb::dbGuide` objects for each net segment
   - Each guide specifies a bounding box and layer range for detailed routing

3. **Antenna Repair**: 
   - `RepairAntennas::checkAntennaViolations()` calculates metal area / gate area ratios
   - `RepairAntennas::repairAntennas()` inserts diode `odb::dbInst` cells
   - `RepairAntennas::jumperInsertion()` modifies guides to use different layers

4. **Detailed Routing Input**: 
   - `io::Parser::readGuides()` converts `odb::dbGuide` to internal structures
   - `FlexPA::main()` analyzes pin shapes to generate access patterns
   - `FlexTA::main()` pre-assigns nets to routing tracks

5. **Detailed Routing Output**: 
   - `FlexDRWorker::route_queue()` performs grid graph maze routing with DRC checking
   - `io::Writer::updateDb()` writes `odb::dbSWire` objects with exact geometries

**Sources:** [src/grt/src/GlobalRouter.cpp:151-182](), [src/grt/src/GlobalRouter.cpp:348-407](), [src/drt/src/io/io.cpp:55-212](), [src/drt/src/TritonRoute.cpp:308-459]()

---

## Global Routing

Global routing is the first phase of routing that performs high-level resource allocation. The `grt::GlobalRouter` class orchestrates the FastRoute maze routing algorithm.

**Core Classes and Methods:**

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `grt::GlobalRouter` | `globalRoute()`, `initFastRoute()`, `findRouting()` | Main orchestration and guide generation |
| `FastRouteCore` | `run()`, `mazeRouteMSMD()`, `layerAssignmentV4()` | Maze routing engine and layer assignment |
| `Grid` | `getTileSize()`, `getIdxBox()` | Routing grid representation |
| `RepairAntennas` | `checkAntennaViolations()`, `repairAntennas()` | Antenna violation detection and repair |

**Key Responsibilities:**

1. **Grid Initialization** (`initFastRoute()`):
   - Divides die area into uniform grid cells (gcells)
   - Computes edge capacities based on track counts
   - Applies layer adjustments and blockage reductions

2. **Net Decomposition** (`findNets()`, `initNetlist()`):
   - Converts `odb::dbNet` to internal `Net*` representation
   - Uses `stt::SteinerTreeBuilder` to decompose multi-pin nets into 2-pin segments
   - Identifies clock nets for special handling

3. **Maze Routing** (`FastRouteCore::run()`):
   - Routes each 2-pin segment using pattern routing (L-route, Z-route)
   - Iteratively applies maze routing (`mazeRouteMSMD()`) for congested segments
   - Uses cost functions that consider congestion, layer preference, and timing

4. **Layer Assignment** (`layerAssignmentV4()`):
   - Assigns routing segments to specific metal layers
   - Considers layer direction (horizontal/vertical), capacity, and via costs
   - Performs 3D via insertion (`threeDVIA()`, `fillVIA()`)

5. **Guide Generation** (`saveGuides()`):
   - Converts internal route representation to `odb::dbGuide` objects
   - Each guide stores a bounding box and layer for detailed routing

**Output:**
- `NetRouteMap routes_` - internal representation of routing topology
- `odb::dbGuide` - guides stored in OpenDB for each net segment

**Tcl Interface:**
```tcl
global_route \
  -guide_file <file> \
  -congestion_iterations <n> \
  -overflow_iterations <n> \
  -critical_nets_percentage <percent>
```

For detailed implementation, see [Global Routing](#4.4.1).

**Sources:** [src/grt/include/grt/GlobalRouter.h:113-580](), [src/grt/src/GlobalRouter.cpp:348-407](), [src/grt/src/fastroute/include/FastRoute.h:87-576](), [src/grt/src/fastroute/src/FastRoute.cpp:1-1047]()

---

## Antenna Repair

Antenna violations occur when long metal wires collect charge during manufacturing, potentially damaging transistor gates. The antenna repair system detects these violations and fixes them.

**Components:**
- `ant::AntennaChecker` - calculates antenna ratios for all nets
- `grt::RepairAntennas` - implements repair strategies

**Repair Strategies:**
1. **Diode Insertion**: Add protective diode cells to discharge accumulated charge
2. **Layer Jumping**: Use higher metal layers with better antenna characteristics

**Workflow:**
1. Analyze global routing guides to calculate metal area and gate area ratios
2. Identify nets exceeding antenna ratio limits from technology rules
3. Apply repair strategy based on available resources
4. Update global routing guides or insert diode cells into the netlist

**Tcl Commands:**
```tcl
check_antennas
repair_antennas
  -iterations <n>
```

For more details, see [Antenna Repair](#4.5.2).

**Sources:** [README.md:184](), High-level diagrams (Diagram 2, Diagram 5)

---

## Detailed Routing

Detailed routing is the second phase that generates exact wire geometries on the manufacturing grid. The `drt::TritonRoute` class orchestrates the FlexDR (Flexible Detailed Router) engine with integrated DRC checking.

**Core Classes and Methods:**

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `drt::TritonRoute` | `main()`, `prep()`, `prep_via_data()` | Main orchestration and preparation |
| `FlexDR` | `main()`, `initFromDb()`, `routeGuides()` | Worker management and routing control |
| `FlexDRWorker` | `route_queue()`, `routeNet()`, `mazeNetInit()` | Per-region detailed routing |
| `FlexGridGraph` | `getMazeIdx()`, `getEdge()`, `isBlocked()` | Grid graph representation |
| `FlexGC` | `main()`, `checkMetalShape()`, `checkMetalCorner()` | Design rule checking |

**Key Responsibilities:**

1. **Preparation** (`TritonRoute::prep()`):
   - Reads design from OpenDB via `io::Parser`
   - Processes `odb::dbGuide` objects into internal representation
   - Initializes technology data and via definitions

2. **Pin Access Analysis** (`FlexPA::main()`):
   - Analyzes each pin shape to determine valid access points on the routing grid
   - Generates `drAccessPattern` objects with preferred access points
   - Considers blockages, minimum area rules, and adjacent geometry

3. **Track Assignment** (`FlexTA::main()`):
   - Pre-assigns nets to specific routing tracks
   - Reduces search space for detailed routing
   - Resolves track conflicts between overlapping nets

4. **Worker-Based Routing** (`FlexDR::main()`):
   - Divides die into rectangular routing regions
   - Creates `FlexDRWorker` for each region
   - Routes regions in parallel with multi-threading

5. **Grid Graph Maze Routing** (`FlexDRWorker::route_queue()`):
   - Represents routing space as 3D grid graph (`FlexGridGraph`)
   - Routes each net segment using A* maze routing with cost functions
   - Considers congestion, DRC violations, and guide conformance

6. **DRC Checking** (`FlexGC::main()`):
   - Checks metal spacing, width, corner spacing rules
   - Uses spatial indexing for efficient violation detection
   - Iteratively fixes violations via rip-up and reroute

7. **Output Generation** (`io::Writer::updateDb()`):
   - Converts internal routing representation to `odb::dbSWire` objects
   - Writes exact wire shapes (`odb::dbShape`) and via instances

**Architecture:**

```mermaid
graph TB
    TRITONROUTE["TritonRoute::main()"]
    PREP["prep()<br/>read guides"]
    FLEXPA["FlexPA::main()<br/>pin access"]
    FLEXTA["FlexTA::main()<br/>track assign"]
    FLEXDR["FlexDR::main()<br/>routing"]
    
    FLEXDR --> WORKERS["create FlexDRWorker<br/>per region"]
    WORKERS --> W1["Worker 1<br/>route_queue()"]
    WORKERS --> W2["Worker 2<br/>route_queue()"]
    WORKERS --> W3["Worker N<br/>route_queue()"]
    
    W1 --> MAZE1["mazeNetInit()<br/>routeNet()"]
    W2 --> MAZE2["mazeNetInit()<br/>routeNet()"]
    W3 --> MAZE3["mazeNetInit()<br/>routeNet()"]
    
    MAZE1 --> GC1["FlexGC::check()"]
    MAZE2 --> GC2["FlexGC::check()"]
    MAZE3 --> GC3["FlexGC::check()"]
    
    GC1 --> MAZE1
    GC2 --> MAZE2
    GC3 --> MAZE3
    
    TRITONROUTE --> PREP
    PREP --> FLEXPA
    FLEXPA --> FLEXTA
    FLEXTA --> FLEXDR
```

**Detailed Routing Worker Flow**

**Output:**
- `odb::dbSWire` - special wires with exact geometries
- `odb::dbShape` - wire segments and via cuts
- Routing metrics (wirelength, via count, DRC violations)

**Tcl Interface:**
```tcl
detailed_route \
  -bottom_routing_layer <layer> \
  -top_routing_layer <layer> \
  -via_in_pin_bottom_layer <layer> \
  -or_seed <seed> \
  -drc_report_iter_step <n>
```

For detailed implementation, see [Detailed Routing](#4.4.2).

**Sources:** [src/drt/src/TritonRoute.cpp:308-459](), [src/drt/src/dr/FlexDR.cpp:109-290](), [src/drt/src/dr/FlexDR.h:450-770](), [src/drt/src/dr/FlexDR_maze.cpp:1-2217]()

---

## Pin Access and Track Assignment

Before detailed routing can begin, preparation stages analyze the design to constrain the routing problem:

**Pin Access Analysis (FlexPA):**

The `FlexPA` class analyzes each pin to determine valid access points on the routing grid:

- **Access Point Generation** (`FlexPA::main()`):
  - For each pin shape, identifies grid-aligned access points
  - Checks minimum area requirements and spacing to adjacent geometry
  - Generates `drAccessPattern` objects with on-grid and via-to-pin access
  
- **Cost Calculation** (`FlexPA::genPatterns()`):
  - Assigns costs to access patterns based on DRC violations
  - Prefers access points with minimal metal extension
  - Considers pin layer and preferred routing direction

- **Pattern Storage**:
  - Stores access patterns in `odb::dbAccessPoint` objects
  - Associates with `odb::dbITerm` for instance pins
  - Enables detailed router to use only validated access points

**Track Assignment (FlexTA):**

The `FlexTA` class pre-assigns nets to specific routing tracks:

- **Track Graph Construction** (`FlexTA::main()`):
  - Builds track-level routing graph for each layer
  - Nodes represent track intersections
  - Edges represent track segments

- **Net Assignment** (`FlexTA::assign()`):
  - Assigns each net to specific tracks based on pin locations
  - Resolves conflicts between overlapping nets
  - Reduces search space for detailed routing

- **Preferred Track Selection**:
  - Uses pin positions and guide constraints
  - Minimizes track crossings and layer transitions
  - Stores assignments to guide detailed router

**Impact on Detailed Routing:**

These preparation stages significantly improve detailed routing:
- **Search Space Reduction**: Track assignment eliminates many invalid routing options
- **DRC Prevention**: Pin access patterns are pre-validated for design rules
- **Runtime Improvement**: Detailed router explores fewer alternatives
- **Quality**: More predictable routing with fewer violations

For detailed implementation, see [Pin Access and Track Assignment](#4.4.3).

**Sources:** [src/drt/src/pa/FlexPA.cpp](), [src/drt/src/ta/FlexTA_init.cpp:1-1460]()

---

## Routing Metrics and Quality

The routing stage produces several metrics that indicate solution quality:

| Metric | Description | Source |
|--------|-------------|--------|
| **Wirelength** | Total length of all routed wires | Global routing report |
| **Via Count** | Number of vias used | Detailed routing report |
| **Overflow** | Unrouted segments due to congestion | Global routing iterations |
| **DRC Violations** | Design rule violations remaining | FlexGC checker |
| **Antenna Violations** | Nets exceeding antenna ratios | Antenna checker |
| **Net Routing Time** | Runtime per net | Detailed routing log |

**Quality Assessment:**
- Zero overflow indicates successful global routing
- Zero DRC violations indicates successful detailed routing
- Lower wirelength and via count generally improve timing and manufacturability
- Critical nets should have minimal detours from shortest paths

**Tcl Commands for Reporting:**
```tcl
report_global_route
report_route_guide
report_detailed_route
check_antennas
```

**Sources:** [README.md:307-313]()

---

## Integration with Other Tools

The routing stage interacts extensively with other OpenROAD tools:

**Upstream Dependencies:**
- **Placement** ([Placement](#4.2)): Provides cell locations that determine pin positions for routing
- **Clock Tree Synthesis** ([Clock Tree Synthesis](#4.3)): Creates clock network that must be routed or acts as routing blockages
- **OpenDB** ([OpenDB Database](#2)): Provides netlist, placement, and technology data
- **OpenSTA** ([Static Timing Analysis Integration](#3.1)): Provides timing information for critical net prioritization

**Downstream Consumers:**
- **RC Extraction** ([RC Extraction](#4.6)): Uses routed wire geometries to extract parasitic resistance and capacitance
- **Resizer** ([Resizer and Gate Sizing](#4.5.1)): May modify the netlist, requiring incremental rerouting
- **Finishing**: Uses final routed design for GDSII export and sign-off verification

**Feedback Loops:**
- Global routing may provide congestion feedback to placement for re-optimization
- Antenna repair modifies the netlist, affecting subsequent routing iterations
- Detailed routing DRC violations may require modification of global routing guides

**Sources:** High-level diagrams (Diagram 3, Diagram 5), [README.md:172-194]()

---

## Summary

The routing stage transforms a placed netlist into physical wire connections through a two-phase hierarchical approach:

1. **Global Routing** (`grt::GlobalRouter`) performs coarse resource allocation, creating routing guides that assign net segments to routing regions and layers
2. **Antenna Repair** (`grt::RepairAntennas`, `ant::AntennaChecker`) detects and fixes antenna violations before detailed routing
3. **Detailed Routing** (`drt::TritonRoute`) generates exact DRC-clean wire geometries following the global routing guides, using worker-based parallel routing with iterative DRC checking

The routing modules operate on OpenDB and integrate with OpenSTA for timing-driven routing. The output is a fully routed design ready for parasitic extraction and final verification.

For implementation details on specific routing subsystems, refer to:
- [Global Routing](#4.4.1) - FastRoute implementation, congestion management
- [Detailed Routing](#4.4.2) - TritonRoute/FlexDR, grid graph routing, FlexGC DRC checking
- [Pin Access and Track Assignment](#4.4.3) - FlexPA and FlexTA preparation stages

**Sources:** [README.md:154-194](), High-level diagrams (all diagrams)

---

# Page: Global Routing

# Global Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/grt/include/grt/GRoute.h](src/grt/include/grt/GRoute.h)
- [src/grt/include/grt/GlobalRouter.h](src/grt/include/grt/GlobalRouter.h)
- [src/grt/include/grt/RoutePt.h](src/grt/include/grt/RoutePt.h)
- [src/grt/src/GlobalRouter.cpp](src/grt/src/GlobalRouter.cpp)
- [src/grt/src/GlobalRouter.i](src/grt/src/GlobalRouter.i)
- [src/grt/src/GlobalRouter.tcl](src/grt/src/GlobalRouter.tcl)
- [src/grt/src/Grid.cpp](src/grt/src/Grid.cpp)
- [src/grt/src/Grid.h](src/grt/src/Grid.h)
- [src/grt/src/Net.cpp](src/grt/src/Net.cpp)
- [src/grt/src/Net.h](src/grt/src/Net.h)
- [src/grt/src/Pin.cpp](src/grt/src/Pin.cpp)
- [src/grt/src/Pin.h](src/grt/src/Pin.h)
- [src/grt/src/RoutingTracks.h](src/grt/src/RoutingTracks.h)
- [src/grt/src/fastroute/include/DataType.h](src/grt/src/fastroute/include/DataType.h)
- [src/grt/src/fastroute/include/FastRoute.h](src/grt/src/fastroute/include/FastRoute.h)
- [src/grt/src/fastroute/include/Graph2D.h](src/grt/src/fastroute/include/Graph2D.h)
- [src/grt/src/fastroute/src/FastRoute.cpp](src/grt/src/fastroute/src/FastRoute.cpp)
- [src/grt/src/fastroute/src/RSMT.cpp](src/grt/src/fastroute/src/RSMT.cpp)
- [src/grt/src/fastroute/src/RipUp.cpp](src/grt/src/fastroute/src/RipUp.cpp)
- [src/grt/src/fastroute/src/graph2d.cpp](src/grt/src/fastroute/src/graph2d.cpp)
- [src/grt/src/fastroute/src/maze.cpp](src/grt/src/fastroute/src/maze.cpp)
- [src/grt/src/fastroute/src/maze3D.cpp](src/grt/src/fastroute/src/maze3D.cpp)
- [src/grt/src/fastroute/src/route.cpp](src/grt/src/fastroute/src/route.cpp)
- [src/grt/src/fastroute/src/utility.cpp](src/grt/src/fastroute/src/utility.cpp)

</details>



## Purpose and Scope

Global routing determines approximate routing paths for all nets in a design by dividing the die area into a coarse grid of routing tiles (GCells) and assigning nets to sequences of GCells. This produces routing guides that constrain subsequent detailed routing. The global router handles net decomposition, congestion analysis, layer assignment, and antenna violation repair.

For pin placement and I/O planning, see [IO Placement](#4.1.1). For detailed routing that follows the global routing guides, see [Detailed Routing](#4.4.2). For timing-driven optimizations that interact with routing, see [Resizer and Gate Sizing](#4.5.1).

**Sources:** [src/grt/README.md:1-6]()

## System Architecture

The global routing system consists of two main components: `GlobalRouter` acts as the orchestrator that interfaces with OpenDB and OpenSTA, while `FastRouteCore` implements the core routing algorithms.

```mermaid
graph TB
    subgraph "User Interface"
        TCL["TCL Commands<br/>global_route, repair_antennas"]
        PYTHON["Python API"]
    end
    
    subgraph "GlobalRouter Orchestrator"
        GR["GlobalRouter<br/>src/grt/include/grt/GlobalRouter.h"]
        GRID["Grid<br/>GCell Management"]
        NETMAP["db_net_map_<br/>Net* instances"]
    end
    
    subgraph "FastRoute Engine"
        FR["FastRouteCore<br/>src/fastroute/include/FastRoute.h"]
        FRNET["FrNet structures<br/>nets_ vector"]
        STTREE["sttrees_<br/>Steiner Trees"]
        GRAPH2D["Graph2D<br/>2D routing graph"]
    end
    
    subgraph "Database Layer"
        ODB["OpenDB<br/>Physical Data"]
        STA["OpenSTA<br/>Timing Data"]
    end
    
    subgraph "Support Modules"
        STT["SteinerTreeBuilder<br/>stt::"]
        ANT["AntennaChecker<br/>ant::"]
        REPAIR["RepairAntennas<br/>src/grt/src/RepairAntennas.cpp"]
    end
    
    TCL --> GR
    PYTHON --> GR
    
    GR --> ODB
    GR --> STA
    GR --> GRID
    GR --> NETMAP
    GR --> FR
    GR --> STT
    GR --> ANT
    GR --> REPAIR
    
    FR --> FRNET
    FR --> STTREE
    FR --> GRAPH2D
    
    NETMAP -.->|maps to| FRNET
    STT --> STTREE
    REPAIR --> ANT
    
    style GR fill:#e1f5ff
    style FR fill:#ffe1e1
    style ODB fill:#fff4e1
```

**Diagram: Global Router System Architecture**

The `GlobalRouter` class [src/grt/include/grt/GlobalRouter.h:114-563]() manages:
- Routing grid initialization via `Grid` [src/grt/src/GlobalRouter.cpp:623-640]()
- Net-to-FrNet mapping via `db_net_map_` [src/grt/include/grt/GlobalRouter.h:503]()
- Interaction with OpenDB and OpenSTA [src/grt/include/grt/GlobalRouter.h:542-543]()
- Guide generation and saving [src/grt/src/GlobalRouter.cpp:381-388]()

The `FastRouteCore` class [src/grt/src/fastroute/include/FastRoute.h:89-593]() implements:
- Maze routing algorithms [src/grt/src/fastroute/src/maze.cpp]()
- 3D layer assignment [src/grt/src/fastroute/src/maze3D.cpp]()
- Steiner tree management via `sttrees_` [src/grt/src/fastroute/include/FastRoute.h:603]()
- 2D routing graph via `Graph2D` [src/grt/src/fastroute/include/Graph2D.h:21-112]()

**Sources:** [src/grt/include/grt/GlobalRouter.h:114-563](), [src/grt/src/fastroute/include/FastRoute.h:89-593](), [src/grt/src/GlobalRouter.cpp:66-107]()

## Routing Grid and GCells

The routing area is divided into a uniform grid of rectangular tiles called GCells (Global Cells). Each GCell boundary edge has a capacity based on the number of routing tracks that cross it.

```mermaid
graph TB
    subgraph "Grid Initialization"
        INIT["initCoreGrid()<br/>src/grt/src/GlobalRouter.cpp:623"]
        INITGRID["initGrid()<br/>Creates Grid object"]
        FINDPITCH["findTrackPitches()<br/>Extracts track info"]
        SETCAP["setCapacities()<br/>Computes edge capacities"]
    end
    
    subgraph "Grid Data Structures"
        GRID["Grid Class<br/>grid_"]
        XGRID["x_grid_, y_grid_<br/>Grid dimensions"]
        TILESIZE["tile_size_<br/>GCell size in DBU"]
        GRIDAREA["grid_area_<br/>Die bounds"]
    end
    
    subgraph "Capacity Management"
        HEDGES["h_edges_3D_[layer][y][x]<br/>Horizontal edge capacity"]
        VEDGES["v_edges_3D_[layer][y][x]<br/>Vertical edge capacity"]
        CAP["cap: routing tracks<br/>usage: nets using edge"]
        GRAPH["Graph2D<br/>2D edge aggregation"]
    end
    
    subgraph "Track System"
        TRACKS["RoutingTracks<br/>Per-layer track info"]
        TRACKINIT["routing_tracks_<br/>Vector per layer"]
        TRACKPITCH["track_pitch<br/>Spacing between tracks"]
    end
    
    INIT --> INITGRID
    INIT --> FINDPITCH
    INIT --> SETCAP
    
    INITGRID --> GRID
    GRID --> XGRID
    GRID --> TILESIZE
    GRID --> GRIDAREA
    
    SETCAP --> HEDGES
    SETCAP --> VEDGES
    HEDGES --> CAP
    VEDGES --> CAP
    
    HEDGES --> GRAPH
    VEDGES --> GRAPH
    
    FINDPITCH --> TRACKS
    TRACKS --> TRACKINIT
    TRACKINIT --> TRACKPITCH
    
    style GRID fill:#e1f5ff
    style HEDGES fill:#ffe1e1
    style VEDGES fill:#ffe1e1
```

**Diagram: GCell Grid Structure**

### Grid Initialization

The grid is initialized by `initCoreGrid()` [src/grt/src/GlobalRouter.cpp:623-640]():
1. `initGrid()` creates the `Grid` object with die bounds and tile size
2. `findTrackPitches()` extracts routing track information per layer [src/grt/src/GlobalRouter.cpp:626]()
3. `setCapacities()` computes edge capacities based on tracks [src/grt/src/GlobalRouter.cpp:696-751]()

### Capacity Calculation

Edge capacity is computed by `computeGCellCapacity()` [src/grt/src/GlobalRouter.cpp:753-783]():
```
capacity = number of routing tracks that cross the GCell boundary
```

For each GCell edge at position `(x, y)`, the capacity depends on:
- Track initialization point: `track_init`
- Track pitch: `track_pitch`
- Total track count: `track_count`
- GCell boundaries: computed by `getGCellRect()` [src/grt/src/GlobalRouter.cpp:785-803]()

The tracks within the GCell boundary are counted: [src/grt/src/GlobalRouter.cpp:766-782]()
```cpp
first_track = (min_bound <= track_init) ? 0 : ((min_bound - track_init + track_pitch - 1) / track_pitch);
last_track = (max_bound < track_init) ? -1 : ((max_bound - track_init - 1) / track_pitch);
capacity = last_track - first_track + 1;
```

### 3D Edge Structures

Capacities are stored in 3D arrays indexed by `[layer][y][x]`:
- `h_edges_3D_`: Horizontal edges [src/grt/src/fastroute/include/FastRoute.h:626]()
- `v_edges_3D_`: Vertical edges [src/grt/src/fastroute/include/FastRoute.h:627]()

Each edge tracks:
- `cap`: Maximum capacity (number of tracks)
- `usage`: Current usage by routed nets
- `red`: Capacity reduction from obstructions
- `real_cap`: Original capacity before adjustments

**Sources:** [src/grt/src/GlobalRouter.cpp:623-803](), [src/grt/src/fastroute/include/FastRoute.h:626-627](), [src/grt/src/fastroute/src/FastRoute.cpp:367-399]()

## Routing Flow

The global routing process follows a sequential flow with iterative congestion refinement.

```mermaid
graph TB
    START["global_route()<br/>src/grt/src/GlobalRouter.cpp:301"]
    
    INIT["initFastRoute()<br/>Initialize routing structures"]
    INITLAYERS["initRoutingLayers()<br/>Setup layer info"]
    INITGRID["initCoreGrid()<br/>Create GCell grid"]
    SETCAP["setCapacities()<br/>Compute edge capacities"]
    ADJUST["applyAdjustments()<br/>Handle obstructions"]
    
    FINDNETS["findNets()<br/>Create Net objects"]
    INITNETLIST["initNetlist()<br/>Convert to FrNet"]
    
    ROUTE["findRouting()<br/>or cugr_->route()"]
    FASTRUN["fastroute_->run()<br/>Execute routing"]
    
    subgraph "Routing Algorithm"
        GENRSMT["gen_brk_RSMT()<br/>Generate Steiner trees"]
        ROUTE2D["mazeRouteMSMD()<br/>2D maze routing"]
        LAYER3D["layerAssignmentV4()<br/>Assign layers"]
        ROUTE3D["mazeRouteMSMDOrder3D()<br/>3D refinement"]
        FILLVIA["fillVIA()<br/>Add via stacks"]
    end
    
    ADDGUIDES["addRemainingGuides()<br/>Handle special nets"]
    MERGE["mergeSegments()<br/>Combine segments"]
    
    SAVEGUIDES["saveGuides()<br/>Write to database"]
    CONGESTION["saveCongestion()<br/>Update congestion"]
    
    START --> INIT
    INIT --> INITLAYERS
    INITLAYERS --> INITGRID
    INITGRID --> SETCAP
    SETCAP --> ADJUST
    
    INIT --> FINDNETS
    FINDNETS --> INITNETLIST
    
    INITNETLIST --> ROUTE
    ROUTE --> FASTRUN
    
    FASTRUN --> GENRSMT
    GENRSMT --> ROUTE2D
    ROUTE2D --> LAYER3D
    LAYER3D --> ROUTE3D
    ROUTE3D --> FILLVIA
    
    FASTRUN --> ADDGUIDES
    ADDGUIDES --> MERGE
    
    MERGE --> SAVEGUIDES
    MERGE --> CONGESTION
    
    style START fill:#e1f5ff
    style FASTRUN fill:#ffe1e1
```

**Diagram: Global Routing Flow**

### Initialization Phase

1. **Layer Setup**: `initRoutingLayers()` [src/grt/src/GlobalRouter.cpp:642-675]() validates layer directions and track grids
2. **Grid Creation**: `initCoreGrid()` [src/grt/src/GlobalRouter.cpp:623-640]() sets up the GCell grid
3. **Capacity Setup**: `setCapacities()` [src/grt/src/GlobalRouter.cpp:696-751]() computes edge capacities from routing tracks
4. **Adjustments**: `applyAdjustments()` [src/grt/src/GlobalRouter.cpp:177-193]() applies:
   - Obstruction adjustments via `computeObstructionsAdjustments()` [src/grt/src/GlobalRouter.cpp:180]()
   - User global adjustments via `computeUserGlobalAdjustments()` [src/grt/src/GlobalRouter.cpp:185]()
   - User layer adjustments via `computeUserLayerAdjustments()` [src/grt/src/GlobalRouter.cpp:186]()
   - Region adjustments via `computeRegionAdjustments()` [src/grt/src/GlobalRouter.cpp:188-192]()

### Net Preparation Phase

1. **Net Discovery**: `findNets()` creates `Net` objects from `dbNet` instances [src/grt/src/GlobalRouter.cpp:148-174]()
2. **Pin Processing**: For each net, pins are located on the grid:
   - `makeItermPins()` processes instance terminal pins
   - `makeBtermPins()` processes block terminal pins
   - `findPins()` maps pins to GCell positions [src/grt/src/GlobalRouter.cpp:386]()
3. **FastRoute Conversion**: `initNetlist()` converts `Net*` to `FrNet` for routing

### Core Routing Phase

The main routing is performed by `fastroute_->run()` [src/grt/src/fastroute/src/FastRoute.cpp:851-901](), which executes:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `gen_brk_RSMT()` | Generate Rectilinear Steiner Minimal Trees |
| 2 | `convertToMazeroute()` | Convert Steiner edges to maze routes |
| 3 | `mazeRouteMSMD()` | Multi-source multi-destination maze routing (2D) |
| 4 | `layerAssignmentV4()` | Assign routing layers to 2D paths |
| 5 | `mazeRouteMSMDOrder3D()` | Refine with 3D maze routing |
| 6 | `fillVIA()` | Insert via stacks to connect layers |

### Post-Processing Phase

1. **Guide Addition**: `addRemainingGuides()` [src/grt/src/GlobalRouter.cpp:555]() handles:
   - Local nets (fully within one GCell)
   - Pad pin connections
2. **Segment Merging**: `mergeSegments()` [src/grt/src/GlobalRouter.cpp:560]() combines collinear segments
3. **Guide Saving**: `saveGuides()` writes route guides to OpenDB [src/grt/src/GlobalRouter.cpp:387]()
4. **Congestion Reporting**: `saveCongestion()` updates congestion metrics [src/grt/src/GlobalRouter.cpp:198-202]()

**Sources:** [src/grt/src/GlobalRouter.cpp:301-406](), [src/grt/src/GlobalRouter.cpp:548-565](), [src/grt/src/fastroute/src/FastRoute.cpp:851-901]()

## Net Decomposition and Steiner Trees

Nets with multiple pins are decomposed into two-pin connections using Rectilinear Steiner Minimal Trees (RSMT).

```mermaid
graph TB
    subgraph "Net to FrNet Conversion"
        NET["Net*<br/>OpenDB wrapper"]
        PINS["Pin objects<br/>getNumPins()"]
        MAKEFR["makeFastrouteNet()<br/>Create FrNet"]
        FRNET["FrNet<br/>FastRoute net"]
    end
    
    subgraph "Steiner Tree Generation"
        FLUTEAPI["stt_builder_->makeSteinerTree()<br/>External library"]
        RSMT["Tree<br/>RSMT structure"]
        COPY["copyStTree()<br/>src/fastroute/src/RSMT.cpp:61"]
        STTREE["StTree<br/>sttrees_[netID]"]
    end
    
    subgraph "StTree Components"
        NODES["nodes vector<br/>TreeNode[2*pins-2]"]
        EDGES["edges vector<br/>TreeEdge[2*pins-3]"]
        ROUTE["Route per edge<br/>route.grids, route.routelen"]
    end
    
    subgraph "TreeNode"
        NODEPOS["x, y: GCell coords"]
        NODENBR["nbr[3]: neighbor indices<br/>edge[3]: edge indices"]
        NODESTATUS["status: 0=Steiner, 2=pin"]
    end
    
    subgraph "TreeEdge"
        EDGEN["n1, n2: node indices"]
        EDGELEN["len: Manhattan distance"]
        EDGEROUTE["route: GPoint3D grids"]
    end
    
    NET --> PINS
    PINS --> MAKEFR
    MAKEFR --> FRNET
    
    FRNET --> FLUTEAPI
    FLUTEAPI --> RSMT
    RSMT --> COPY
    COPY --> STTREE
    
    STTREE --> NODES
    STTREE --> EDGES
    EDGES --> ROUTE
    
    NODES --> NODEPOS
    NODES --> NODENBR
    NODES --> NODESTATUS
    
    EDGES --> EDGEN
    EDGES --> EDGELEN
    EDGES --> EDGEROUTE
    
    style STTREE fill:#e1f5ff
    style FRNET fill:#ffe1e1
```

**Diagram: Steiner Tree Decomposition**

### Steiner Tree Construction

The process converts a multi-pin net into a tree structure:

1. **Pin Extraction**: Pins are extracted from `Net` objects with positions mapped to GCell coordinates
2. **RSMT Generation**: `stt_builder_->makeSteinerTree()` generates an RSMT using external library (FLUTE/PD)
3. **Tree Copying**: `copyStTree()` [src/grt/src/fastroute/src/RSMT.cpp:61-144]() converts to internal format:
   - Creates `TreeNode` for each pin and Steiner point
   - Creates `TreeEdge` for each tree branch
   - Builds adjacency information (`nbr[]` and `edge[]` arrays)

### StTree Data Structure

Each `StTree` [src/grt/src/fastroute/include/DataType.h:258-294]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `num_terminals` | `int` | Number of pins in the net |
| `nodes` | `std::vector<TreeNode>` | Pin nodes and Steiner points |
| `edges` | `std::vector<TreeEdge>` | Connections between nodes |
| `node_to_pin_idx` | `std::map` | Maps node index to pin index |

### TreeNode Structure

Each `TreeNode` [src/grt/src/fastroute/include/DataType.h:203-228]() represents a pin or Steiner point:
- `x, y`: GCell coordinates
- `nbr[3]`: Up to 3 neighbor node indices
- `edge[3]`: Edge indices connecting to neighbors
- `status`: 0 for Steiner point, 2 for pin
- `botL, topL`: Layer range for the node

### TreeEdge Structure

Each `TreeEdge` [src/grt/src/fastroute/include/DataType.h:230-256]() represents a two-pin connection:
- `n1, n2`: Indices of connected nodes
- `len`: Manhattan distance between nodes
- `route`: `Route` structure containing the actual path
  - `grids`: Vector of `GPoint3D` (x, y, layer) coordinates
  - `routelen`: Number of segments
  - `type`: `RouteType` (NoRoute, LRoute, ZRoute, MazeRoute)

**Sources:** [src/grt/src/fastroute/src/RSMT.cpp:61-144](), [src/grt/src/fastroute/include/DataType.h:203-294]()

## Maze Routing Algorithms

FastRoute employs maze routing algorithms to find paths through the GCell grid while respecting capacity constraints.

```mermaid
graph TB
    subgraph "2D Maze Routing"
        MAZE2D["mazeRouteMSMD()<br/>src/fastroute/src/maze.cpp"]
        CONVERT["convertToMazerouteNet()<br/>Initialize edge routes"]
        NETORDER["netpinOrderInc()<br/>Sort nets by priority"]
        
        subgraph "Per Net Routing"
            NEWROUTE["newrouteL()<br/>Initial L/Z routing"]
            RIPUP["newRipupCheck()<br/>Check overflow"]
            REROUTE["maze routing loop"]
        end
    end
    
    subgraph "2D Maze Data Structures"
        HEAP["src_heap, dest_heap<br/>Priority queues"]
        DIST["d1[y][x], d2[y][x]<br/>Distance arrays"]
        PARENT["parent_x1, parent_y1<br/>Traceback arrays"]
        INREGION["in_region_[y][x]<br/>Search bounds"]
    end
    
    subgraph "3D Layer Assignment"
        LAYER["layerAssignmentV4()<br/>src/fastroute/src/utility.cpp"]
        FIXEDGE["fixEdgeAssignment()<br/>Choose best layer"]
        LAYERGRID["layer_grid[layer][seg]<br/>Available capacity per layer"]
    end
    
    subgraph "3D Maze Routing"
        MAZE3D["mazeRouteMSMDOrder3D()<br/>src/fastroute/src/maze3D.cpp"]
        
        subgraph "3D Search"
            HEAP3D["src_heap_3D, dest_heap_3D<br/>3D priority queues"]
            DIST3D["d1_3D[l][y][x], d2_3D[l][y][x]<br/>3D distance arrays"]
            DIR3D["directions_3D[l][y][x]<br/>Direction: North/South/East/West/Up/Down"]
        end
    end
    
    MAZE2D --> CONVERT
    CONVERT --> NETORDER
    NETORDER --> NEWROUTE
    NEWROUTE --> RIPUP
    RIPUP --> REROUTE
    
    NEWROUTE --> HEAP
    NEWROUTE --> DIST
    NEWROUTE --> PARENT
    NEWROUTE --> INREGION
    
    MAZE2D --> LAYER
    LAYER --> FIXEDGE
    FIXEDGE --> LAYERGRID
    
    LAYER --> MAZE3D
    MAZE3D --> HEAP3D
    MAZE3D --> DIST3D
    MAZE3D --> DIR3D
    
    style MAZE2D fill:#e1f5ff
    style MAZE3D fill:#ffe1e1
```

**Diagram: Maze Routing Algorithm Structure**

### 2D Maze Routing (Pattern Routing)

The 2D phase routes nets in the GCell grid plane, ignoring layers initially. The main function is `mazeRouteMSMD()` [src/grt/src/fastroute/src/maze.cpp].

**Algorithm Overview:**

1. **Net Ordering**: `netpinOrderInc()` [src/grt/src/fastroute/src/utility.cpp:125-174]() sorts nets by:
   - NDR priority (NDR nets first)
   - Clock nets (when resistance-aware)
   - Resistance-aware flag
   - Worst negative slack
   - Wirelength per pin

2. **Initial Routing**: `newrouteL()` attempts simple L-routes or Z-routes [src/grt/src/fastroute/src/route.cpp:459]()

3. **Maze Routing Loop**: For nets with congestion, perform bidirectional maze search:
   - **Setup**: `setupHeap()` initializes source and destination heaps
   - **Expand**: Explore neighboring GCells using Dijkstra-style expansion
   - **Cost Function**: `getCost()` [src/grt/src/fastroute/src/maze.cpp] computes edge cost based on:
     - Current usage vs. capacity
     - Historical congestion
     - Via cost if changing layers
   - **Traceback**: When source and destination meet, reconstruct path using parent arrays

4. **Rip-up and Reroute**: If congestion remains:
   - `newRipupCheck()` identifies congested edges
   - `newRipup()` removes existing routes [src/grt/src/fastroute/src/RipUp.cpp:36-70]()
   - Re-route with updated costs

### 2D Data Structures

The 2D maze routing uses arrays indexed by `[y][x]`:

| Structure | Purpose |
|-----------|---------|
| `d1[y][x]` | Distance from source tree |
| `d2[y][x]` | Distance from destination tree |
| `parent_x1[y][x]`, `parent_y1[y][x]` | Parent pointers for traceback from source |
| `parent_x3[y][x]`, `parent_y3[y][x]` | Parent pointers for traceback from destination |
| `in_region_[y][x]` | Boolean indicating if GCell is in search region |

Priority queues store pointers to distance values, enabling efficient minimum extraction [src/grt/src/fastroute/src/maze.cpp:411-461]().

### Layer Assignment

After 2D routing, `layerAssignmentV4()` [src/grt/src/fastroute/src/utility.cpp:541]() assigns each 2D segment to a metal layer:

1. **Build Layer Grid**: For each segment, evaluate available capacity on each layer
2. **Choose Layer**: `fixEdgeAssignment()` [src/grt/src/fastroute/src/utility.cpp:455-481]() selects the layer with:
   - Matching direction (horizontal/vertical)
   - Maximum available capacity
   - Within the net's min/max layer range
3. **Update Structures**: Set `TreeEdge.route.grids[i].layer` for each grid point

### 3D Maze Routing (Refinement)

The 3D phase refines routes by searching in the layer dimension. The main function is `mazeRouteMSMDOrder3D()` [src/grt/src/fastroute/src/maze3D.cpp].

**Key Differences from 2D:**

- Search space is 3D: `[layer][y][x]`
- Distance arrays are 3D: `d1_3D[l][y][x]`, `d2_3D[l][y][x]`
- Direction tracking includes `Up` and `Down` for vias: `directions_3D[l][y][x]`
- Via cost is added when moving between layers
- Heap operations use 3D pointers: `std::vector<int*>` for `src_heap_3D` and `dest_heap_3D`

**3D Maze Expansion:**

From a GCell `(x, y, layer)`, the algorithm explores 6 neighbors:
- North: `(x, y+1, layer)`
- South: `(x, y-1, layer)`
- East: `(x+1, y, layer)`
- West: `(x-1, y, layer)`
- Up: `(x, y, layer+1)` - adds via cost
- Down: `(x, y, layer-1)` - adds via cost

The cost function `getMazeRouteCost3D()` [src/grt/src/fastroute/src/maze3D.cpp] considers:
- Edge capacity and usage on the target layer
- Via penalty for layer changes
- Resistance if resistance-aware routing is enabled

### Via Insertion

After 3D routing, `fillVIA()` [src/grt/src/fastroute/src/utility.cpp:176-341]() adds via stacks:
- At pin locations: vias from pin layer to routing layer
- At Steiner points: vias connecting edges on different layers
- Via stacks cover the full range: `botL` to `topL` for each node

**Sources:** [src/grt/src/fastroute/src/maze.cpp](), [src/grt/src/fastroute/src/maze3D.cpp](), [src/grt/src/fastroute/src/utility.cpp:176-481](), [src/grt/src/fastroute/src/RipUp.cpp:36-70]()

## Layer Assignment

Layer assignment determines which metal layer each route segment uses, respecting layer direction preferences and capacity constraints.

### Layer Assignment Process

The layer assignment process operates on 2D routes produced by the initial maze routing phase:

```mermaid
graph TB
    START["layerAssignmentV4()<br/>src/fastroute/src/utility.cpp:541"]
    
    PREPROCESS["preProcessTechLayers()<br/>Cache layer info"]
    NETORDER["netpinOrderInc()<br/>Order nets by priority"]
    
    subgraph "Per Net Processing"
        PERNETSTART["For each net in tree_order_pv_"]
        PEREDGE["For each edge in net"]
        
        subgraph "Per Segment"
            BUILDGRID["Build layer_grid[layer][segment]<br/>Evaluate capacity per layer"]
            FIXASSIGN["fixEdgeAssignment()<br/>Choose best layer"]
            ASSIGN["assignEdge()<br/>Set route.grids[].layer"]
            UPDATE["Update 3D usage<br/>incrementEdge3DUsage()"]
        end
    end
    
    POSTPROCESS["ConvertToFull3DType2()<br/>Expand via stacks"]
    
    START --> PREPROCESS
    PREPROCESS --> NETORDER
    NETORDER --> PERNETSTART
    PERNETSTART --> PEREDGE
    PEREDGE --> BUILDGRID
    BUILDGRID --> FIXASSIGN
    FIXASSIGN --> ASSIGN
    ASSIGN --> UPDATE
    UPDATE --> PEREDGE
    PERNETSTART --> POSTPROCESS
    
    style START fill:#e1f5ff
    style FIXASSIGN fill:#ffe1e1
```

**Diagram: Layer Assignment Flow**

### Layer Selection Criteria

For each 2D route segment, `fixEdgeAssignment()` [src/grt/src/fastroute/src/utility.cpp:455-481]() evaluates each candidate layer:

1. **Direction Match**: Layer direction must match segment orientation
   - Horizontal segments require horizontal layers
   - Vertical segments require vertical layers
   - Check via `layer_directions_[l]` [src/grt/src/fastroute/include/FastRoute.h:614]()

2. **Capacity Check**: Available resources = `cap - usage` on layer
   - Computed from `h_edges_3D_[k][y][x]` or `v_edges_3D_[k][y][x]`
   - Stored in `layer_grid[l][k]` for evaluation

3. **Net Layer Range**: Layer must be within `[net.min_layer, net.max_layer]`

4. **Best Fit Selection**: Choose layer with maximum available capacity that meets criteria

### Edge Assignment

Once a layer is selected, `assignEdge()` [src/grt/src/fastroute/src/utility.cpp:536]() updates the route:

1. **Set Layer**: For each grid point in `TreeEdge.route.grids[]`, set `layer` field
2. **Update Usage**: Call `incrementEdge3DUsage()` [src/grt/src/fastroute/src/FastRoute.cpp:788-805]() to:
   - Increment `h_edges_3D_[k][y][x].usage` or `v_edges_3D_[k][y][x].usage`
   - Account for edge cost multiplier if NDR or critical net

### Via Stack Expansion

After layer assignment, `ConvertToFull3DType2()` [src/grt/src/fastroute/src/utility.cpp:53-103]() expands route segments to include all intermediate layers when crossing vias:

**Example:** If a route goes from layer 2 to layer 5 at position `(x, y)`:
- Original: `[(x, y, 2), (x, y, 5)]`
- Expanded: `[(x, y, 2), (x, y, 3), (x, y, 4), (x, y, 5)]`

This ensures the via stack is properly represented for subsequent processing.

### Resistance-Aware Layer Assignment

When resistance-aware routing is enabled [src/grt/include/grt/GlobalRouter.h:514]():

1. **Net Prioritization**: Critical nets (negative slack) are routed first
2. **Layer Preference**: Lower resistance layers (typically lower metal layers) are preferred
3. **Resistance Calculation**: `getLayerResistance()` [src/grt/src/fastroute/src/utility.cpp:537]() computes:
   ```
   resistance = (layer_sheet_resistance * length) / wire_width
   ```
4. **Cost Adjustment**: Edge costs are modified based on resistance contribution

**Sources:** [src/grt/src/fastroute/src/utility.cpp:455-541](), [src/grt/src/fastroute/src/FastRoute.cpp:788-805](), [src/grt/src/fastroute/src/utility.cpp:53-103]()

## Congestion Management

The global router tracks and manages routing congestion through capacity adjustments, overflow detection, and iterative refinement.

### Congestion Data Structures

```mermaid
graph TB
    subgraph "Edge Capacity Tracking"
        EDGE3D["h_edges_3D[l][y][x]<br/>v_edges_3D[l][y][x]"]
        CAP["cap: Maximum capacity"]
        USAGE["usage: Current usage"]
        RED["red: Capacity reduction"]
        OVERFLOW["overflow = usage - cap"]
    end
    
    subgraph "2D Graph Aggregation"
        GRAPH2D["Graph2D<br/>src/fastroute/include/Graph2D.h"]
        HEDGE["h_edges_[x][y]"]
        VEDGE["v_edges_[x][y]"]
        AGGCAP["Aggregated across layers"]
        ESTUSAGE["est_usage: Estimated from Steiner"]
    end
    
    subgraph "Congestion Metrics"
        TOTALOF["total_overflow_<br/>Sum of all overflows"]
        HAS2D["has_2D_overflow_<br/>Flag for 2D congestion"]
        PERLAYER["cap_per_layer_<br/>usage_per_layer_<br/>overflow_per_layer_"]
    end
    
    subgraph "Database Updates"
        DBCONG["updateDbCongestion()<br/>src/grt/src/GlobalRouter.cpp:434"]
        ODBEDGE["odb::dbGCellGrid"]
        HEATMAP["heatmap_->update()<br/>GUI visualization"]
    end
    
    EDGE3D --> CAP
    EDGE3D --> USAGE
    EDGE3D --> RED
    CAP --> OVERFLOW
    USAGE --> OVERFLOW
    
    EDGE3D --> GRAPH2D
    GRAPH2D --> HEDGE
    GRAPH2D --> VEDGE
    HEDGE --> AGGCAP
    VEDGE --> AGGCAP
    GRAPH2D --> ESTUSAGE
    
    EDGE3D --> TOTALOF
    EDGE3D --> HAS2D
    EDGE3D --> PERLAYER
    
    TOTALOF --> DBCONG
    PERLAYER --> DBCONG
    DBCONG --> ODBEDGE
    DBCONG --> HEATMAP
    
    style EDGE3D fill:#e1f5ff
    style GRAPH2D fill:#ffe1e1
```

**Diagram: Congestion Tracking System**

### Overflow Calculation

For each GCell edge, overflow is computed as:
```
overflow = max(0, usage - capacity)
```

Total overflow across the design: `total_overflow_ = sum of all edge overflows` [src/grt/src/fastroute/include/FastRoute.h:53]()

### Capacity Adjustments

The router supports multiple types of capacity adjustments:

| Adjustment Type | Function | Purpose |
|-----------------|----------|---------|
| Global | `setAdjustment()` | Uniform reduction across all edges |
| Per-Layer | `addLayerAdjustment()` | Layer-specific capacity scaling |
| Per-Region | `addRegionAdjustment()` | Regional capacity reduction |
| Obstructions | `computeObstructionsAdjustments()` | Blockages from instances/macros |

Adjustments are applied via `addAdjustment()` [src/grt/src/fastroute/src/FastRoute.cpp:458-545]():

```cpp
// For horizontal edge at (x, y, layer)
int reduce = cap - reducedCap;
h_edges_3D_[k][y][x].cap = reducedCap;
h_edges_3D_[k][y][x].red += reduce;
graph2d_.addCapH(x, y, -reduce);
graph2d_.addRedH(x, y, reduce);
```

### Obstruction Handling

`computeObstructionsAdjustments()` [src/grt/src/GlobalRouter.cpp:180]() reduces capacity for edges blocked by:

1. **Macro Instances**: `findInstancesObstructions()` detects macro blockages
2. **Fixed Instances**: Instances with FIXED or LOCKED placement
3. **Routing Obstructions**: Special nets and blockages
4. **Placement Blockages**: Hard blockages from DEF

For each obstruction:
- Compute overlapping GCells
- Calculate blocked tracks: `track_reduce = ceil(blocked_distance / track_pitch)`
- Apply via `applyObstructionAdjustment()` [src/grt/src/GlobalRouter.cpp:363-366]()

### Iterative Congestion Refinement

The main routing loop performs congestion-driven iterations:

```mermaid
graph TB
    START["run()<br/>src/fastroute/src/FastRoute.cpp:851"]
    
    INIT["gen_brk_RSMT()<br/>Initial Steiner trees"]
    CONVERT["convertToMazeroute()<br/>2D routing"]
    
    LOOP["Iteration loop<br/>up to overflow_iterations_"]
    
    CHECK["getOverflow2Dmaze()<br/>Compute total overflow"]
    DECISION{"Overflow > 0?"}
    
    ADJUST["Adjust edge costs<br/>Based on congestion history"]
    RIPUP["Select nets to rip-up<br/>From congested edges"]
    REROUTE["mazeRouteMSMD()<br/>Re-route selected nets"]
    
    LAYER["layerAssignmentV4()<br/>Assign layers"]
    MAZE3D["mazeRouteMSMDOrder3D()<br/>3D refinement"]
    
    DONE["Return routes"]
    
    START --> INIT
    INIT --> CONVERT
    CONVERT --> LOOP
    
    LOOP --> CHECK
    CHECK --> DECISION
    DECISION -->|Yes| ADJUST
    DECISION -->|No| LAYER
    
    ADJUST --> RIPUP
    RIPUP --> REROUTE
    REROUTE --> LOOP
    
    LAYER --> MAZE3D
    MAZE3D --> DONE
    
    style LOOP fill:#e1f5ff
    style REROUTE fill:#ffe1e1
```

**Diagram: Congestion Refinement Loop**

The congestion refinement process:

1. **Overflow Detection**: `getOverflow2Dmaze()` computes total overflow
2. **Cost Adjustment**: Increase costs on congested edges using history-based weighting
3. **Net Selection**: Identify nets using congested edges
4. **Rip-up**: Remove routes of selected nets via `newRipup()` [src/grt/src/fastroute/src/RipUp.cpp:36-70]()
5. **Reroute**: Re-route nets with updated costs via `mazeRouteMSMD()`
6. **Iteration Control**: Repeat up to `overflow_iterations_` (default 50) or until no overflow

### Congestion Reporting

Congestion information is reported via:

1. **Console Output**: `reportCongestion()` prints overflow statistics [src/grt/src/GlobalRouter.cpp:374-376]()
2. **File Output**: `-congestion_report_file` saves per-iteration metrics
3. **Database Update**: `updateDbCongestion()` [src/grt/src/GlobalRouter.cpp:434-444]() writes:
   - Per-GCell congestion to `odb::dbGCellGrid`
   - Per-layer overflow statistics
4. **GUI Heatmap**: `heatmap_->update()` visualizes congestion [src/grt/src/GlobalRouter.cpp:443]()

**Sources:** [src/grt/src/fastroute/src/FastRoute.cpp:458-545](), [src/grt/src/GlobalRouter.cpp:434-444](), [src/grt/src/fastroute/src/maze.cpp](), [src/grt/src/GlobalRouter.cpp:180]()

## Guide Generation

Global routing produces routing guides that constrain detailed routing to specific regions.

### Guide Structure

A routing guide consists of:
- A rectangular region in the GCell grid
- A metal layer
- Association with a specific net

Guides are represented as:
```cpp
using Guides = std::vector<std::pair<int, odb::Rect>>;
// pair<layer, rectangle>
```

### Guide Generation Process

```mermaid
graph TB
    subgraph "Route to Guide Conversion"
        ROUTES["routes_<br/>NetRouteMap"]
        GSEGMENT["GSegment<br/>(init_x, init_y, init_layer)<br/>(final_x, final_y, final_layer)"]
        TORECT["globalRoutingToBox()<br/>Convert segment to rectangle"]
        RECT["odb::Rect<br/>Guide bounding box"]
    end
    
    subgraph "Guide Types"
        NORMAL["Normal Segments<br/>From maze routing"]
        LOCAL["Local Nets<br/>addGuidesForLocalNets()"]
        PADPIN["Pad Connections<br/>connectTopLevelPins()"]
        ANTENNA["Jumper Guides<br/>From antenna repair"]
    end
    
    subgraph "Guide Saving"
        SAVEGUIDES["saveGuides()<br/>src/grt/src/GlobalRouter.cpp:387"]
        CLEARDB["dbNet->clearGuides()"]
        CREATEGUIDE["dbGuide::create()"]
        ODBGUIDE["odb::dbGuide"]
    end
    
    subgraph "Guide Loading"
        LOADGUIDES["loadGuidesFromDB()<br/>Read existing guides"]
        READGUIDES["readGuides()<br/>From file"]
        COMPUTEGRID["computeGCellGridPatternFromGuides()<br/>Infer grid from guides"]
    end
    
    ROUTES --> GSEGMENT
    GSEGMENT --> TORECT
    TORECT --> RECT
    
    NORMAL --> ROUTES
    LOCAL --> ROUTES
    PADPIN --> ROUTES
    ANTENNA --> ROUTES
    
    RECT --> SAVEGUIDES
    SAVEGUIDES --> CLEARDB
    CLEARDB --> CREATEGUIDE
    CREATEGUIDE --> ODBGUIDE
    
    ODBGUIDE --> LOADGUIDES
    LOADGUIDES --> ROUTES
    READGUIDES --> ROUTES
    READGUIDES --> COMPUTEGRID
    
    style SAVEGUIDES fill:#e1f5ff
    style ODBGUIDE fill:#ffe1e1
```

**Diagram: Guide Generation and Storage**

### Converting Routes to Guides

The function `globalRoutingToBox()` [src/grt/src/GlobalRouter.cpp:273]() converts a `GSegment` to an `odb::Rect`:

1. **Segment Type Check**:
   - Wire segment (same layer): Rectangle spans from `(init_x, init_y)` to `(final_x, final_y)`
   - Via segment (different layers): Rectangle is a point at via location

2. **Coordinate Conversion**:
   - GCell coordinates to DBU (database units)
   - Add half tile size for centering
   - Apply grid origin offset

3. **Rectangle Construction**:
   ```cpp
   odb::Rect guide_box(
     init_x_dbu - half_tile,
     init_y_dbu - half_tile,
     final_x_dbu + half_tile,
     final_y_dbu + half_tile
   );
   ```

### Special Guide Cases

1. **Local Nets**: `addGuidesForLocalNets()` [src/grt/src/GlobalRouter.cpp:398-401]()
   - Nets entirely within one GCell
   - Single guide covering the GCell and pin layers

2. **Pad Pin Connections**: `connectTopLevelPins()` [src/grt/src/GlobalRouter.cpp:402]()
   - Connections from core to pad ring
   - Guides extend to die boundary

3. **Antenna Repair Jumpers**: From `RepairAntennas::jumperInsertion()`
   - Layer-changing segments to break antenna paths
   - Marked with `dbNet->setJumpers(true)`

### Saving Guides to Database

`saveGuides()` [src/grt/src/GlobalRouter.cpp:387]() writes guides to OpenDB:

1. **Clear Existing**: `db_net->clearGuides()` removes old guides
2. **Create Guides**: For each segment in the route:
   ```cpp
   odb::dbGuide* guide = odb::dbGuide::create(db_net, layer, guide_box);
   ```
3. **Via Handling**: For via segments, guides are created on both connecting layers

### Loading Guides

Guides can be loaded from:

1. **OpenDB**: `loadGuidesFromDB()` reads existing guides from database
   - Used for incremental routing
   - Preserves guides from previous runs

2. **File**: `readGuides()` reads guides from text file (e.g., `.guide` format)
   - Format: `net_name (x1 y1 x2 y2) layer`
   - Used for importing guides from external tools

3. **Grid Inference**: `computeGCellGridPatternFromGuides()` [src/grt/src/GlobalRouter.cpp:426]()
   - Analyzes guide rectangles to infer GCell grid
   - Used when starting from guides without explicit grid

### Guide Format

Written guides (via `-guide_file`) use the format:
```
net_name
(
  x1 y1 x2 y2 layer_name
  x1 y1 x2 y2 layer_name
  ...
)
```

Where coordinates are in microns and layer_name is the metal layer name.

**Sources:** [src/grt/src/GlobalRouter.cpp:273](), [src/grt/src/GlobalRouter.cpp:387](), [src/grt/src/GlobalRouter.cpp:398-402](), [src/grt/src/GlobalRouter.cpp:426]()

## Antenna Repair

Antenna violations occur during fabrication when metal wires accumulate charge that can damage gate oxides. The router provides antenna repair through diode insertion and jumper insertion.

### Antenna Violation Detection

```mermaid
graph TB
    subgraph "Violation Detection Flow"
        START["checkAntennaViolations()<br/>src/grt/src/RepairAntennas.cpp:57"]
        MAKEWIRES["makeNetWiresFromGuides()<br/>Create dbWire from guides"]
        INITRULES["initAntennaRules()<br/>Load antenna rules from Liberty"]
        
        PARALLEL["Parallel loop<br/>omp parallel for"]
        CHECKNET["checkNetViolations()<br/>Per net"]
        GETVIOLS["getAntennaViolations()<br/>From AntennaChecker"]
        
        VIOLS["antenna_violations_<br/>map<dbNet*, vector<Violation>>"]
    end
    
    subgraph "Violation Structure"
        VIOL["ant::Violation"]
        LAYER["routing_level: Layer with violation"]
        GATES["gates: vector<dbITerm*><br/>Gate pins with violations"]
        DIODES["diode_count_per_gate<br/>Required diodes per gate"]
    end
    
    subgraph "Routing Source"
        SOURCE["routing_source_"]
        GRSOURCE["GlobalRouting:<br/>Use routes_ from GRT"]
        DRSOURCE["DetailedRouting:<br/>Use dbWire from DRT"]
    end
    
    START --> MAKEWIRES
    MAKEWIRES --> INITRULES
    INITRULES --> PARALLEL
    
    PARALLEL --> CHECKNET
    CHECKNET --> GETVIOLS
    GETVIOLS --> VIOLS
    
    VIOLS --> VIOL
    VIOL --> LAYER
    VIOL --> GATES
    VIOL --> DIODES
    
    START --> SOURCE
    SOURCE --> GRSOURCE
    SOURCE --> DRSOURCE
    
    style START fill:#e1f5ff
    style VIOLS fill:#ffe1e1
```

**Diagram: Antenna Violation Detection**

The antenna checking process [src/grt/src/RepairAntennas.cpp:57-112]():

1. **Wire Creation**: `makeNetWiresFromGuides()` converts routing guides to `dbWire` objects
2. **Parallel Checking**: Multi-threaded violation detection using OpenMP
3. **Violation Collection**: `antenna_violations_` maps each net to its violations
4. **Source Awareness**: Checks if guides come from global or detailed routing

Each `ant::Violation` contains:
- `routing_level`: Metal layer where violation occurs
- `gates`: Gate pins that are violated
- `diode_count_per_gate`: Number of diodes needed per gate

### Diode Insertion

```mermaid
graph TB
    subgraph "Diode Insertion Process"
        REPAIR["repairAntennas()<br/>src/grt/src/RepairAntennas.cpp:144"]
        FINDDIODE["findDiodeMTerm()<br/>Find ANTENNACELL master"]
        FIXED["getFixedInstances()<br/>Build R-tree of obstacles"]
        
        LOOPNET["For each violated net"]
        LOOPVIOL["For each violation"]
        LOOPGATE["For each gate"]
        
        INSERT["insertDiode()<br/>Create and place diode"]
        CREATE["dbInst::create()<br/>ANTENNA_N instance"]
        SETLOC["setDiodeLoc()<br/>Place near gate"]
        CONNECT["diode_iterm->connect(net)"]
        
        LEGALIZE["legalizePlacedCells()<br/>opendp_->detailedPlacement()"]
    end
    
    subgraph "Placement Strategy"
        VIOLAYER["violation_layer<br/>Determines placement direction"]
        VERTICAL["Vertical layer:<br/>Place vertically from gate"]
        HORIZONTAL["Horizontal layer:<br/>Place horizontally from gate"]
        RTREE["R-tree search<br/>Find nearby obstacles"]
        SNAPROW["Snap to row<br/>diodeInRow() check"]
    end
    
    subgraph "Placement Status"
        LEGAL["Core area, not macro:<br/>FIRM placement"]
        ILLEGAL["Out of core or macro pin:<br/>PLACED (needs legalization)"]
    end
    
    REPAIR --> FINDDIODE
    REPAIR --> FIXED
    REPAIR --> LOOPNET
    
    LOOPNET --> LOOPVIOL
    LOOPVIOL --> LOOPGATE
    LOOPGATE --> INSERT
    
    INSERT --> CREATE
    CREATE --> SETLOC
    SETLOC --> CONNECT
    
    SETLOC --> VIOLAYER
    VIOLAYER --> VERTICAL
    VIOLAYER --> HORIZONTAL
    SETLOC --> RTREE
    SETLOC --> SNAPROW
    
    SNAPROW --> LEGAL
    SNAPROW --> ILLEGAL
    
    LOOPNET --> LEGALIZE
    
    style INSERT fill:#e1f5ff
    style LEGALIZE fill:#ffe1e1
```

**Diagram: Diode Insertion Strategy**

The diode insertion process [src/grt/src/RepairAntennas.cpp:144-236]():

1. **Diode Master Selection**:
   - Find `dbMTerm` with LEF class `CORE ANTENNACELL`
   - Verify `ANTENNADIFFAREA` is non-zero
   - Use user-specified diode if provided

2. **Placement Location**:
   - `setDiodeLoc()` [src/grt/src/RepairAntennas.cpp:245-261]() places diode near gate
   - Direction depends on violation layer:
     - Vertical layer: Place vertically from gate
     - Horizontal layer: Place horizontally from gate
   - Use R-tree to avoid overlapping fixed instances [src/grt/src/RepairAntennas.cpp:296-311]()

3. **Instance Creation**:
   ```cpp
   dbInst* diode_inst = dbInst::create(
     block_, 
     diode_master, 
     "ANTENNA_N"  // N is unique index
   );
   ```

4. **Connection**: Connect diode pin to violated net

5. **Legalization**: `opendp_->detailedPlacement()` legalizes all diodes [src/grt/src/RepairAntennas.cpp:238-243]()

6. **Route Update**: `addDirtyNet()` marks net for re-routing [src/grt/src/RepairAntennas.cpp:216]()

### Jumper Insertion

For violations that cannot be fixed with diodes, jumper insertion breaks the antenna path by layer jumping:

```mermaid
graph TB
    subgraph "Jumper Insertion"
        JUMPER["jumperInsertion()<br/>src/grt/src/RepairAntennas.cpp"]
        BUILDGRAPH["buildGraph()<br/>Create segment graph"]
        FINDPATH["findViolatedPath()<br/>BFS from gate to driver"]
        SELECTSEG["selectJumperSegment()<br/>Choose segment to jump"]
        UPDATELAYER["updateFastRouteGridsLayer()<br/>Change segment layer"]
    end
    
    subgraph "Segment Graph"
        NODES["SegmentNode<br/>Per route segment"]
        ADJS["adjacencies<br/>Connected segments per layer"]
        LAYERS["LayerToSegmentNodeVector<br/>Segments grouped by layer"]
    end
    
    subgraph "Path Analysis"
        BFS["BFS from gate"]
        VIOLAREAS["Violation areas<br/>Accumulated PAR per segment"]
        VIOLPATH["Violated path<br/>Segments from gate to driver"]
    end
    
    subgraph "Segment Selection"
        CRITERIA["Selection criteria:"]
        MAXPAR["Maximum PAR reduction"]
        MINAREA["Minimum segment area"]
        JUMPLAYER["Jump to higher layer"]
    end
    
    JUMPER --> BUILDGRAPH
    BUILDGRAPH --> NODES
    NODES --> ADJS
    NODES --> LAYERS
    
    BUILDGRAPH --> FINDPATH
    FINDPATH --> BFS
    BFS --> VIOLAREAS
    VIOLAREAS --> VIOLPATH
    
    VIOLPATH --> SELECTSEG
    SELECTSEG --> CRITERIA
    CRITERIA --> MAXPAR
    CRITERIA --> MINAREA
    CRITERIA --> JUMPLAYER
    
    SELECTSEG --> UPDATELAYER
    
    style JUMPER fill:#e1f5ff
    style UPDATELAYER fill:#ffe1e1
```

**Diagram: Jumper Insertion Process**

Jumper insertion [src/grt/src/RepairAntennas.cpp] when diodes are insufficient:

1. **Graph Construction**: `buildGraph()` creates a segment connectivity graph
   - Each route segment becomes a `SegmentNode`
   - Adjacencies track connections per layer
   - Grouped by layer for efficient searching

2. **Path Finding**: `findViolatedPath()` uses BFS to find antenna path
   - Start from violated gate
   - Track cumulative PAR (perimeter-to-area ratio)
   - Identify path segments contributing to violation

3. **Segment Selection**: `selectJumperSegment()` chooses segment to layer-jump
   - Maximize PAR reduction
   - Prefer smaller segments (less impact on routing)
   - Jump to higher metal layer (typically better)

4. **Layer Update**: `updateFastRouteGridsLayer()` [src/grt/src/fastroute/src/FastRoute.cpp:910-946]()
   - Updates `TreeEdge.route.grids[i].layer` for selected segment
   - Updates `updateRouteGridsLayer()` in FastRoute structures

5. **Re-routing**: Net is marked dirty and re-routed to implement jumper

### Iterative Repair

The repair process iterates until violations are resolved:

```cpp
while (violations && itr < iterations) {
  checkAntennaViolations();  // Detect violations
  
  if (grt_routing) {
    jumperInsertion();       // Try jumpers first
    checkAntennaViolations(); // Re-check after jumpers
  }
  
  if (violations) {
    repairAntennas();        // Insert diodes
    updateRoutes();          // Re-route dirty nets
  }
  
  itr++;
}
```

Multiple iterations allow fixing violations that emerge after initial repairs [src/grt/src/GlobalRouter.cpp:492-542]().

**Sources:** [src/grt/src/RepairAntennas.cpp:57-236](), [src/grt/src/GlobalRouter.cpp:446-546](), [src/grt/src/fastroute/src/FastRoute.cpp:910-946]()

## Incremental Routing

Incremental routing allows re-routing specific nets after design changes without re-routing the entire design.

### Incremental Routing Architecture

```mermaid
graph TB
    subgraph "Database Callbacks"
        DBCBK["GRouteDbCbk<br/>src/grt/include/grt/GlobalRouter.h:568"]
        INSTMOVE["inDbPostMoveInst()"]
        INSTSWAP["inDbInstSwapMasterAfter()"]
        NETCREATE["inDbNetCreate()<br/>inDbNetDestroy()"]
        NETMERGE["inDbNetPreMerge()"]
        ITERMDIS["inDbITermPreDisconnect()<br/>inDbITermPostConnect()"]
        APUPDATE["inDbITermPostSetAccessPoints()"]
    end
    
    subgraph "Dirty Net Tracking"
        DIRTYSET["dirty_nets_<br/>set<dbNet*>"]
        ADDDIRTY["addDirtyNet()<br/>Mark net for re-route"]
    end
    
    subgraph "Incremental Modes"
        START["start_incremental:<br/>Enable callbacks"]
        RUNNING["Incremental mode:<br/>Track changes"]
        END["end_incremental:<br/>Route dirty nets"]
    end
    
    subgraph "Update Process"
        UPDATE["updateDirtyRoutes()<br/>src/grt/src/GlobalRouter.cpp:445"]
        UPDATENETS["updateDirtyNets()<br/>Check pin positions"]
        CHECKPOS["pinPositionsChanged()"]
        REROUTE["findRouting()<br/>Re-route changed nets"]
        MERGE["mergeResults()<br/>Combine with existing"]
    end
    
    DBCBK --> INSTMOVE
    DBCBK --> INSTSWAP
    DBCBK --> NETCREATE
    DBCBK --> NETMERGE
    DBCBK --> ITERMDIS
    DBCBK --> APUPDATE
    
    INSTMOVE --> ADDDIRTY
    INSTSWAP --> ADDDIRTY
    NETCREATE --> ADDDIRTY
    NETMERGE --> ADDDIRTY
    ITERMDIS --> ADDDIRTY
    APUPDATE --> ADDDIRTY
    
    ADDDIRTY --> DIRTYSET
    
    START --> DBCBK
    DBCBK --> RUNNING
    RUNNING --> END
    
    END --> UPDATE
    UPDATE --> UPDATENETS
    UPDATENETS --> CHECKPOS
    CHECKPOS --> REROUTE
    REROUTE --> MERGE
    
    style DBCBK fill:#e1f5ff
    style UPDATE fill:#ffe1e1
```

**Diagram: Incremental Routing System**

### Incremental Routing Modes

Incremental routing operates in three phases controlled by flags to `global_route()`:

| Mode | Flag | Behavior |
|------|------|----------|
| Start | `-start_incremental` | Enable callbacks, initialize structures, no routing |
| Running | (implicit) | Track database changes via callbacks |
| End | `-end_incremental` | Route dirty nets, disable callbacks |

### Database Callback Monitoring

The `GRouteDbCbk` class [src/grt/include/grt/GlobalRouter.h:568-591]() monitors database changes:

**Instance Changes**:
- `inDbPostMoveInst()`: Marks all nets connected to moved instance as dirty [src/grt/src/GlobalRouter.cpp:571-573]()
- `inDbInstSwapMasterAfter()`: Marks nets when instance master changes [src/grt/src/GlobalRouter.cpp:575-577]()

**Net Changes**:
- `inDbNetCreate()`: Adds new net to dirty set [src/grt/src/GlobalRouter.cpp:579-581]()
- `inDbNetDestroy()`: Removes net from routing structures [src/grt/src/GlobalRouter.cpp:583-585]()
- `inDbNetPreMerge()`: Merges routing for combined nets [src/grt/src/GlobalRouter.cpp:587-595]()

**Pin Changes**:
- `inDbITermPreDisconnect()`: Marks net when pin disconnects [src/grt/src/GlobalRouter.cpp:597-602]()
- `inDbITermPostConnect()`: Marks net when pin connects [src/grt/src/GlobalRouter.cpp:604-609]()
- `inDbITermPostSetAccessPoints()`: Updates when pin access points change (from DRT) [src/grt/src/GlobalRouter.cpp:611-613]()

### Dirty Net Processing

When `end_incremental` is called, `updateDirtyRoutes()` [src/grt/src/GlobalRouter.cpp:445]() processes changed nets:

1. **Update Net Data**: `updateDirtyNets()` [src/grt/src/GlobalRouter.cpp:810-842]()
   - Destroy old pin positions
   - Create new pins: `makeItermPins()`, `makeBtermPins()`
   - Check if pin positions changed: `pinPositionsChanged()` [src/grt/src/GlobalRouter.cpp:348]()
   - Clear old routes: `routes_[db_net].clear()`, `db_net->clearGuides()`

2. **Position Change Detection**:
   ```cpp
   bool pinPositionsChanged(Net* net) {
     std::multiset<RoutePt> current_pos;
     for (Pin& pin : net->getPins()) {
       current_pos.insert(pin.getOnGridPosition());
     }
     return current_pos != net->getLastPinPositions();
   }
   ```

3. **Re-routing**: Only nets with changed pin positions are re-routed via `findRouting()`

4. **Result Merging**: `mergeResults()` combines new routes with unchanged routes

### IncrementalGRoute Helper

The `IncrementalGRoute` class [src/grt/include/grt/GlobalRouter.h:595-608]() provides RAII-style incremental routing:

```cpp
{
  IncrementalGRoute incr_groute(this, block_);
  // Database modifications here
  // Callbacks track changes
  incr_groute.updateRoutes();
  // Destructor disables callbacks
}
```

This pattern is used internally by:
- `repairAntennas()`: For diode insertion [src/grt/src/GlobalRouter.cpp:525-537]()
- Resizer integration: When gates are resized

### Local Net Optimization

Nets that remain fully within one GCell are marked as "local" and skip routing:
- Detected during net processing
- Single guide covers the entire GCell
- No maze routing needed
- Reduces routing runtime for dense designs

**Sources:** [src/grt/include/grt/GlobalRouter.h:568-608](), [src/grt/src/GlobalRouter.cpp:445-842](), [src/grt/src/GlobalRouter.cpp:810-842]()

---

# Page: Detailed Routing

# Detailed Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drt/src/TritonRoute.cpp](src/drt/src/TritonRoute.cpp)
- [src/drt/src/TritonRoute.i](src/drt/src/TritonRoute.i)
- [src/drt/src/TritonRoute.tcl](src/drt/src/TritonRoute.tcl)
- [src/drt/src/db/tech/frConstraint.h](src/drt/src/db/tech/frConstraint.h)
- [src/drt/src/db/tech/frLayer.h](src/drt/src/db/tech/frLayer.h)
- [src/drt/src/db/tech/frTechObject.h](src/drt/src/db/tech/frTechObject.h)
- [src/drt/src/distributed/RoutingCallBack.h](src/drt/src/distributed/RoutingCallBack.h)
- [src/drt/src/distributed/RoutingJobDescription.h](src/drt/src/distributed/RoutingJobDescription.h)
- [src/drt/src/dr/FlexDR.cpp](src/drt/src/dr/FlexDR.cpp)
- [src/drt/src/dr/FlexDR.h](src/drt/src/dr/FlexDR.h)
- [src/drt/src/dr/FlexDR_end.cpp](src/drt/src/dr/FlexDR_end.cpp)
- [src/drt/src/dr/FlexDR_graphics.cpp](src/drt/src/dr/FlexDR_graphics.cpp)
- [src/drt/src/dr/FlexDR_init.cpp](src/drt/src/dr/FlexDR_init.cpp)
- [src/drt/src/dr/FlexDR_maze.cpp](src/drt/src/dr/FlexDR_maze.cpp)
- [src/drt/src/dr/FlexDR_rq.cpp](src/drt/src/dr/FlexDR_rq.cpp)
- [src/drt/src/dr/FlexGridGraph.cpp](src/drt/src/dr/FlexGridGraph.cpp)
- [src/drt/src/dr/FlexGridGraph.h](src/drt/src/dr/FlexGridGraph.h)
- [src/drt/src/dr/FlexGridGraph_maze.cpp](src/drt/src/dr/FlexGridGraph_maze.cpp)
- [src/drt/src/dr/FlexWavefront.h](src/drt/src/dr/FlexWavefront.h)
- [src/drt/src/frBaseTypes.h](src/drt/src/frBaseTypes.h)
- [src/drt/src/frRegionQuery.cpp](src/drt/src/frRegionQuery.cpp)
- [src/drt/src/gc/FlexGC.cpp](src/drt/src/gc/FlexGC.cpp)
- [src/drt/src/gc/FlexGC.h](src/drt/src/gc/FlexGC.h)
- [src/drt/src/gc/FlexGC_cut.cpp](src/drt/src/gc/FlexGC_cut.cpp)
- [src/drt/src/gc/FlexGC_eol.cpp](src/drt/src/gc/FlexGC_eol.cpp)
- [src/drt/src/gc/FlexGC_impl.h](src/drt/src/gc/FlexGC_impl.h)
- [src/drt/src/gc/FlexGC_inf.cpp](src/drt/src/gc/FlexGC_inf.cpp)
- [src/drt/src/gc/FlexGC_main.cpp](src/drt/src/gc/FlexGC_main.cpp)
- [src/drt/src/global.cpp](src/drt/src/global.cpp)
- [src/drt/src/global.h](src/drt/src/global.h)
- [src/drt/src/gr/FlexGR.h](src/drt/src/gr/FlexGR.h)
- [src/drt/src/gr/FlexGRCMap.h](src/drt/src/gr/FlexGRCMap.h)
- [src/drt/src/gr/FlexGRGridGraph.h](src/drt/src/gr/FlexGRGridGraph.h)
- [src/drt/src/gr/FlexGRGridGraph_maze.cpp](src/drt/src/gr/FlexGRGridGraph_maze.cpp)
- [src/drt/src/gr/FlexGRWavefront.h](src/drt/src/gr/FlexGRWavefront.h)
- [src/drt/src/gr/FlexGR_maze.cpp](src/drt/src/gr/FlexGR_maze.cpp)
- [src/drt/src/gr/FlexGR_rq.cpp](src/drt/src/gr/FlexGR_rq.cpp)
- [src/drt/src/io/io.cpp](src/drt/src/io/io.cpp)
- [src/drt/src/io/io.h](src/drt/src/io/io.h)
- [src/drt/src/io/io_parser_helper.cpp](src/drt/src/io/io_parser_helper.cpp)
- [src/drt/src/io/io_pin.cpp](src/drt/src/io/io_pin.cpp)
- [src/drt/src/rp/FlexRP.cpp](src/drt/src/rp/FlexRP.cpp)
- [src/drt/src/rp/FlexRP.h](src/drt/src/rp/FlexRP.h)
- [src/drt/src/rp/FlexRP_init.cpp](src/drt/src/rp/FlexRP_init.cpp)
- [src/drt/src/rp/FlexRP_prep.cpp](src/drt/src/rp/FlexRP_prep.cpp)
- [src/drt/src/ta/FlexTA.cpp](src/drt/src/ta/FlexTA.cpp)
- [src/drt/src/ta/FlexTA.h](src/drt/src/ta/FlexTA.h)
- [src/drt/src/ta/FlexTA_assign.cpp](src/drt/src/ta/FlexTA_assign.cpp)
- [src/drt/src/ta/FlexTA_end.cpp](src/drt/src/ta/FlexTA_end.cpp)
- [src/drt/src/ta/FlexTA_init.cpp](src/drt/src/ta/FlexTA_init.cpp)
- [src/drt/src/ta/FlexTA_rq.cpp](src/drt/src/ta/FlexTA_rq.cpp)
- [src/drt/test/fixture.cpp](src/drt/test/fixture.cpp)
- [src/drt/test/fixture.h](src/drt/test/fixture.h)
- [src/drt/test/gcTest.cpp](src/drt/test/gcTest.cpp)

</details>



## Purpose and Scope

This document describes **Detailed Routing** (TritonRoute/DRT), the final routing stage that produces manufacturing-correct metal routes and vias. Detailed routing takes global routing guides as input and generates actual wire geometries that satisfy all technology design rules (DRCs). The implementation is primarily contained in the `src/drt/` directory and is organized around an iterative search-and-repair framework with parallel worker-based execution.

For global routing that precedes this stage, see [4.4.1](#4.4.1). For track assignment (an intermediate optional stage), see [4.4.3](#4.4.3). For pin access point generation, see [4.4.3](#4.4.3).

**Sources**: [src/drt/src/TritonRoute.cpp:1-100](), [src/drt/src/dr/FlexDR.cpp:1-130]()

---

## High-Level Architecture

Detailed routing is orchestrated by the `TritonRoute` class, which coordinates multiple subsystems through an iterative flow. The architecture follows a controller-worker pattern where `FlexDR` manages the overall routing process and spawns multiple `FlexDRWorker` instances to route individual tiles in parallel.

```mermaid
graph TB
    subgraph "Entry Point"
        TR["TritonRoute<br/>(src/drt/src/TritonRoute.cpp)"]
    end
    
    subgraph "Routing Controller"
        FDR["FlexDR<br/>(src/drt/src/dr/FlexDR.cpp)"]
        Flow["FlexDRFlow<br/>State Machine"]
    end
    
    subgraph "Worker Pool"
        W1["FlexDRWorker<br/>Tile 1"]
        W2["FlexDRWorker<br/>Tile 2"]
        WN["FlexDRWorker<br/>Tile N"]
    end
    
    subgraph "Core Services"
        GG["FlexGridGraph<br/>Maze Routing Grid"]
        GC["FlexGC<br/>DRC Checker"]
        RQ["RegionQuery<br/>Spatial Index"]
    end
    
    subgraph "Database"
        ODB["OpenDB<br/>frDesign"]
        Parser["io::Parser<br/>I/O Handler"]
    end
    
    TR --> FDR
    FDR --> Flow
    FDR --> W1
    FDR --> W2
    FDR --> WN
    
    W1 --> GG
    W1 --> GC
    W1 --> RQ
    
    W2 --> GG
    W2 --> GC
    
    WN --> GG
    WN --> GC
    
    FDR --> Parser
    Parser --> ODB
    GC --> ODB
    
    style FDR fill:#f9f,stroke:#333
    style W1 fill:#bbf,stroke:#333
    style GG fill:#bfb,stroke:#333
    style GC fill:#bfb,stroke:#333
```

**Diagram**: Detailed Routing System Architecture

**Sources**: [src/drt/src/TritonRoute.cpp:68-90](), [src/drt/src/dr/FlexDR.cpp:109-130](), [src/drt/src/dr/FlexDR.h:79-212]()

---

## Core Components

### TritonRoute Main Controller

The `TritonRoute` class serves as the main entry point and orchestrator for the entire detailed routing flow. It manages the design database, coordinates sub-flows, and provides the TCL/Python API interface.

**Key Methods**:
- `detailed_route()`: Main entry point from TCL command
- `initDesign()`: Initialize design from OpenDB
- `initGuide()`: Process global routing guides
- `pa()`: Run pin access generation (FlexPA)
- `ta()`: Run track assignment (FlexTA) 
- `dr()`: Run detailed routing (FlexDR)

**Sources**: [src/drt/src/TritonRoute.cpp:68-90](), [src/drt/src/TritonRoute.tcl:1-50]()

### FlexDR - Detailed Routing Controller

`FlexDR` is the main controller class that manages the iterative detailed routing process. It divides the design into tiles, spawns workers for each tile, and coordinates multiple iterations of routing and DRC repair.

**Key Responsibilities**:
- Tile generation and work unit management
- Worker creation and parallelization
- Iteration control via `FlexDRFlow` state machine
- Violation tracking and reporting
- Distributed routing coordination (optional)

**Key Data Structures**:

```mermaid
classDiagram
    class FlexDR {
        -frDesign* design_
        -FlexDRViaData via_data_
        -FlexDRFlow* flow_state_machine_
        -int iter_
        -int numWorkUnits_
        +init()
        +main() int
        +searchRepair(SearchRepairArgs)
        +createWorker() FlexDRWorker
    }
    
    class SearchRepairArgs {
        +int size
        +int offset
        +int mazeEndIter
        +frUInt4 workerDRCCost
        +frUInt4 workerMarkerCost
        +RipUpMode ripupMode
        +bool followGuide
    }
    
    class FlexDRFlow {
        -State current_state_
        -bool last_iteration_effective_
        +determineNextFlow(context) State
        +getCurrentState() State
        +getFlowName() string
    }
    
    FlexDR --> SearchRepairArgs
    FlexDR --> FlexDRFlow
```

**Diagram**: FlexDR Class Structure

**Sources**: [src/drt/src/dr/FlexDR.h:79-212](), [src/drt/src/dr/FlexDR.cpp:109-130]()

### FlexDRWorker - Tile Routing Worker

Each `FlexDRWorker` instance is responsible for routing a specific rectangular tile of the design. Workers operate independently and in parallel, performing maze routing within their assigned region.

**Key Components**:

| Component | Purpose | File |
|-----------|---------|------|
| `routeBox_` | Routing tile boundary | FlexDR.h:340 |
| `extBox_` | Extended box for context | FlexDR.h:341 |
| `drcBox_` | DRC checking region | FlexDR.h:342 |
| `gridGraph_` | Maze routing grid | FlexDR.h:331 |
| `rq_` | Worker region query | FlexDR.h:332 |
| `nets_` | Nets to route in tile | FlexDR.h:421 |
| `markers_` | DRC violations | FlexDR.h:417 |

**Worker Flow**:

```mermaid
stateDiagram-v2
    [*] --> Init
    Init --> InitMarkers: Load previous violations
    InitMarkers --> CheckSkip: drIter > 0 && markers == 0
    CheckSkip --> Route: Continue
    CheckSkip --> Cleanup: Skip routing
    Route --> Maze: For each net
    Maze --> Maze: Route segments/vias
    Maze --> DRC: After routing
    DRC --> EndRoute: Check violations
    EndRoute --> Cleanup: Done
    Cleanup --> [*]: Return markers
```

**Diagram**: FlexDRWorker State Flow

**Sources**: [src/drt/src/dr/FlexDR.h:314-450](), [src/drt/src/dr/FlexDR.cpp:208-312]()

### FlexGridGraph - Maze Routing Grid

`FlexGridGraph` implements a 3D grid graph used for maze routing. Each grid point represents a potential routing location (x, y, layer), and edges represent valid routing moves between adjacent points.

**Grid Structure**:

```mermaid
graph LR
    subgraph "Grid Coordinates"
        X["xCoords_<br/>std::vector&lt;frCoord&gt;"]
        Y["yCoords_<br/>std::vector&lt;frCoord&gt;"]
        Z["zCoords_<br/>std::vector&lt;frLayerNum&gt;"]
    end
    
    subgraph "Node Storage"
        Nodes["nodes_<br/>std::vector&lt;Node&gt;"]
        Node["Node {<br/>isBlockedEast<br/>isBlockedNorth<br/>isBlockedUp<br/>hasGridCostEast<br/>hasGridCostNorth<br/>...}"]
    end
    
    subgraph "Cost Tracking"
        SrcCost["srcs_<br/>Pin sources"]
        DstCost["dsts_<br/>Pin targets"]
        PrevCost["prevDirs_<br/>Previous direction"]
    end
    
    X --> Nodes
    Y --> Nodes
    Z --> Nodes
    Nodes --> Node
    Node --> SrcCost
    Node --> DstCost
    Node --> PrevCost
```

**Diagram**: FlexGridGraph Data Structure

**Key Operations**:
- `getIdx(x, y, z)`: Convert coordinates to linear index
- `getMazeXIdx(coord)`, `getMazeYIdx(coord)`, `getMazeZIdx(lNum)`: Get grid indices
- `isBlocked(x, y, z, dir)`: Check if edge is blocked
- `addRouteShapeCostPlanar(idx)`, `addRouteShapeCostVia(idx)`: Update routing costs
- `getEdgeLength(x, y, z, dir)`: Get physical edge length

**Sources**: [src/drt/src/dr/FlexGridGraph.h:43-300](), [src/drt/src/dr/FlexGridGraph.cpp:1-100]()

### FlexGC - Design Rule Checker

`FlexGCWorker` performs comprehensive design rule checking (DRC) on the routed geometry. It detects spacing violations, minimum area violations, and other technology constraints.

**DRC Categories**:

| Rule Type | Constraint Class | Check Method |
|-----------|-----------------|--------------|
| Metal Spacing | `frSpacingConstraint` | `checkMetalSpacing_main()` |
| EOL Spacing | `frLef58SpacingEndOfLineConstraint` | `checkMetalSpacing_eol_main()` |
| Cut Spacing | `frCutSpacingConstraint` | `checkCutSpacing_main()` |
| Minimum Area | `frAreaConstraint` | `checkMetalShape_minArea()` |
| Minimum Width | `frMinWidthConstraint` | `checkMetalShape_minWidth()` |
| Via Enclosure | `frLef58EnclosureConstraint` | `checkMetalShape_lef58Enclosure()` |

**GC Worker Architecture**:

```mermaid
graph TB
    subgraph "Input"
        Shapes["gcShape objects<br/>from routing"]
        Nets["gcNet objects"]
    end
    
    subgraph "FlexGCWorker"
        Init["init()<br/>Build spatial indices"]
        Check["Impl::check()<br/>Run all DRC checks"]
        Report["reportDRC()<br/>Generate markers"]
    end
    
    subgraph "Checking Modules"
        MetalSpc["checkMetalSpacing_main()"]
        EOL["checkMetalSpacing_eol_main()"]
        CutSpc["checkCutSpacing_main()"]
        MinArea["checkMetalShape_minArea()"]
    end
    
    subgraph "Output"
        Markers["frMarker objects<br/>DRC violations"]
    end
    
    Shapes --> Init
    Nets --> Init
    Init --> Check
    Check --> MetalSpc
    Check --> EOL
    Check --> CutSpc
    Check --> MinArea
    MetalSpc --> Report
    EOL --> Report
    CutSpc --> Report
    MinArea --> Report
    Report --> Markers
```

**Diagram**: FlexGC Design Rule Checking Flow

**Sources**: [src/drt/src/gc/FlexGC_main.cpp:1-100](), [src/drt/src/gc/FlexGC_impl.h:1-50]()

### io::Parser - Database I/O Handler

The `io::Parser` class handles reading design data from OpenDB and writing routing results back. It converts between OpenDB representations and internal DRT data structures.

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `readTechAndLibs(db)` | Load technology and standard cells |
| `readDesign(db)` | Load design netlist and routing |
| `setNets(block)` | Import net connectivity |
| `setVias(block)` | Import via definitions |
| `updateNetRouting(net, db_net)` | Read existing routing from OpenDB |
| `addNet(db_net)` | Create internal net representation |

**Wire Decoding Flow**:

The parser uses `odb::dbWireDecoder` to parse routing wires from OpenDB format:

```mermaid
sequenceDiagram
    participant Parser
    participant Decoder as odb::dbWireDecoder
    participant Net as frNet
    
    Parser->>Decoder: begin(wire)
    loop For each path segment
        Decoder->>Parser: PATH, LAYER
        Decoder->>Parser: POINT (begin)
        Decoder->>Parser: POINT (end)
        Parser->>Net: addShape(frPathSeg)
        Decoder->>Parser: VIA
        Parser->>Net: addVia(frVia)
    end
    Parser->>Decoder: END_DECODE
```

**Diagram**: Wire Parsing Sequence

**Sources**: [src/drt/src/io/io.cpp:55-100](), [src/drt/src/io/io.cpp:575-700]()

---

## Routing Flow

### Iteration Structure

Detailed routing uses an iterative search-and-repair approach controlled by the `FlexDRFlow` state machine. The flow adapts based on the number and type of violations remaining.

```mermaid
stateDiagram-v2
    [*] --> OPTIMIZATION
    
    OPTIMIZATION --> OPTIMIZATION: violations decreasing
    OPTIMIZATION --> STUBBORN: violations < 100 & stuck
    OPTIMIZATION --> GUIDES: violations not improving
    OPTIMIZATION --> SKIP: iterations exhausted
    
    STUBBORN --> STUBBORN: violations decreasing
    STUBBORN --> GUIDES: violations not improving
    STUBBORN --> SKIP: iterations exhausted
    
    GUIDES --> GUIDES: violations exist
    GUIDES --> SKIP: done
    
    SKIP --> [*]
    
    note right of OPTIMIZATION
        Default mode:
        - size=2 batches
        - ripup=ALL
        - followGuide=false
    end note
    
    note right of STUBBORN
        Focused tiles:
        - size=1 (single GCell)
        - target violation areas
        - ripup=NEARDRC
    end note
    
    note right of GUIDES
        Guide following:
        - followGuide=true
        - strict adherence
    end note
```

**Diagram**: FlexDRFlow State Machine

**Flow States**:

| State | Description | Tile Size | Ripup Mode |
|-------|-------------|-----------|------------|
| OPTIMIZATION | Normal routing with cost optimization | 2x2 GCells | ALL |
| STUBBORN | Target persistent violations in small tiles | 1x1 GCell | NEARDRC |
| GUIDES | Strict guide following mode | 2x2 GCells | ALL |
| SKIP | No more routing needed | - | - |

**Sources**: [src/drt/src/dr/FlexDR.cpp:213-252](), [src/drt/src/dr/FlexDR.h:214-252]()

### Single Iteration Execution

Each routing iteration processes the design in batches of tiles:

```mermaid
sequenceDiagram
    participant FlexDR
    participant Batch as Worker Batch
    participant Worker as FlexDRWorker
    participant GC as FlexGC
    
    FlexDR->>FlexDR: initGCell2BoundaryPin()
    loop For each batch
        FlexDR->>Batch: Create workers for tiles
        
        par Parallel routing
            Batch->>Worker: main(design)
            Worker->>Worker: init(design)
            Worker->>Worker: initNets()
            Worker->>Worker: initGridGraph()
            
            loop For each net
                Worker->>Worker: route_queue()
                Worker->>Worker: mazeNetInit()
                Worker->>Worker: routeNet()
            end
            
            Worker->>GC: check()
            GC-->>Worker: markers
            Worker->>Worker: end(design)
        end
        
        Batch-->>FlexDR: Completed workers
        FlexDR->>FlexDR: endWorkersBatch()
        FlexDR->>FlexDR: Update markers
    end
    
    FlexDR->>FlexDR: reportIterationViolations()
```

**Diagram**: Single Iteration Sequence

**Sources**: [src/drt/src/dr/FlexDR.cpp:707-728](), [src/drt/src/dr/FlexDR.cpp:208-312]()

### Worker Initialization

Before routing, each worker must initialize its local data structures:

**Initialization Steps**:

1. **Load existing routing** (`initNetObjs()`): Query design region for existing wires and vias
2. **Split geometry** (`initNetObjs_pathSeg()`): Divide routing into tile-local and external objects
3. **Build net list**: Determine which nets have pins or routing in this tile
4. **Initialize grid graph** (`initGridGraph()`): Set up maze routing grid with tracks
5. **Initialize markers** (`initMarkers()`): Load DRC violations from previous iteration
6. **Initialize costs** (`initMazeCost_()`): Set routing costs based on fixed shapes and blockages

**Sources**: [src/drt/src/dr/FlexDR_init.cpp:226-320](), [src/drt/src/dr/FlexDR_init.cpp:64-183]()

---

## Maze Routing Algorithm

### Grid Graph Representation

The maze routing operates on a 3D grid where:
- **X, Y dimensions**: Physical routing tracks on each layer
- **Z dimension**: Metal layers (routing layers only)
- **Edges**: Represent valid routing moves (horizontal, vertical, via up, via down)

**Grid Indexing**:

```cpp
// From FlexGridGraph.h
frMIdx getIdx(frMIdx xIdx, frMIdx yIdx, frMIdx zIdx) const {
    return (zIdx * yCoords_.size() + yIdx) * xCoords_.size() + xIdx;
}
```

**Cost Model**:

Each grid node and edge has associated costs:
- **Fixed shape cost**: Cost for routing near existing shapes (spacing constraints)
- **Route shape cost**: Cost for routing near other routed wires in this iteration
- **Marker cost**: High cost for areas with previous DRC violations
- **Via cost**: Cost penalty for using vias
- **Wrong-way cost**: Penalty for routing against preferred direction

**Sources**: [src/drt/src/dr/FlexGridGraph.h:150-200](), [src/drt/src/dr/FlexDR.h:82-94]()

### Path Search (A* Algorithm)

The router uses a modified A* search to find paths between pins:

```mermaid
graph TB
    subgraph "Wavefront Expansion"
        Start["Source pin<br/>FlexMazeIdx"]
        PQ["Priority Queue<br/>FlexWavefrontGrid"]
        Current["Current node"]
        Neighbors["Generate neighbors<br/>6 directions"]
        Cost["Calculate cost<br/>g + h"]
        Dest["Destination pin"]
    end
    
    Start --> PQ
    PQ --> Current
    Current --> Neighbors
    Neighbors --> Cost
    Cost -->|"Lower cost"| PQ
    Cost -->|"Reached"| Dest
    Current -->|"Not dest"| PQ
```

**Diagram**: A* Wavefront Search

**Search Process** (`FlexDRWorker::route_queue()`):

1. **Initialize sources**: Add all pin access points as sources
2. **Initialize destinations**: Mark target pins  
3. **Wavefront expansion**: 
   - Pop lowest-cost node from priority queue
   - For each of 6 directions (E, W, N, S, U, D):
     - Check if edge is blocked
     - Calculate path cost
     - Update if lower cost found
   - Add neighbors to queue
4. **Path reconstruction**: Backtrack from destination using `prevDirs_`

**Cost Calculation**:

```cpp
// Simplified from FlexDR_maze.cpp
frCost pathCost = 
    currentCost +                    // g: cost so far
    edgeLength +                     // physical wire length
    fixedShapeCost * FIXEDSHAPECOST + // spacing to fixed shapes
    routeShapeCost * ROUTESHAPECOST + // spacing to routed shapes  
    markerCost * MARKERCOST +        // previous violations
    viaCost * (isVia ? 1 : 0);       // via penalty

frCost heuristic = 
    manhattanDistance(current, dest); // h: estimated remaining

frCost totalCost = pathCost + heuristic;
```

**Sources**: [src/drt/src/dr/FlexDR_maze.cpp:1-100](), [src/drt/src/dr/FlexGridGraph_maze.cpp:1-50]()

### Rip-up and Reroute

When DRC violations occur, the router can rip up existing routing and reroute:

**Ripup Modes** (`RipUpMode` enum):

| Mode | Behavior |
|------|----------|
| `DRC` | Only rip up nets with DRC violations |
| `ALL` | Rip up all nets in the tile |
| `NEARDRC` | Rip up nets near DRC violations |
| `INCR` | Incremental mode, preserve initial routing |

**Ripup Process**:

1. **Mark nets for ripup**: Based on mode and markers
2. **Remove routing**: Delete pathsegs and vias from nets
3. **Update costs**: Remove route shape costs from grid
4. **Reroute**: Run maze routing again for affected nets

**Sources**: [src/drt/src/dr/FlexDR.cpp:196-208](), [src/drt/src/dr/FlexDR.h:358]()

---

## Design Rule Checking

### FlexGC Architecture

Design rule checking is performed by `FlexGCWorker` after routing. It builds spatial indices of all geometry and performs pairwise checks for violations.

```mermaid
graph TB
    subgraph "Geometry Collection"
        DR["Detailed routing<br/>shapes"]
        Fixed["Fixed shapes<br/>pins, blockages"]
        Polys["gcNet polygons<br/>per layer"]
    end
    
    subgraph "Spatial Indexing"
        RTree["RTree<br/>boost::geometry"]
        Edges["Polygon edges<br/>gcSegment"]
        Corners["Polygon corners<br/>gcCorner"]
    end
    
    subgraph "Rule Checking"
        MetalSpc["Metal spacing"]
        EOL["End-of-line"]
        MinArea["Minimum area"]
        CutSpc["Cut spacing"]
        Enclosure["Via enclosure"]
    end
    
    subgraph "Output"
        Markers["frMarker<br/>violations"]
    end
    
    DR --> Polys
    Fixed --> Polys
    Polys --> RTree
    Polys --> Edges
    Polys --> Corners
    
    RTree --> MetalSpc
    Edges --> EOL
    Corners --> EOL
    Polys --> MinArea
    RTree --> CutSpc
    RTree --> Enclosure
    
    MetalSpc --> Markers
    EOL --> Markers
    MinArea --> Markers
    CutSpc --> Markers
    Enclosure --> Markers
```

**Diagram**: FlexGC Architecture

**Sources**: [src/drt/src/gc/FlexGC_main.cpp:129-400](), [src/drt/src/gc/FlexGC_impl.h:1-100]()

### Constraint Classes

The DRC engine checks constraints defined in the technology:

```mermaid
classDiagram
    class frConstraint {
        <<abstract>>
        +typeId() frConstraintTypeEnum
        +report(logger)
    }
    
    class frSpacingConstraint {
        -frCoord minSpacing_
        +getMinSpacing()
    }
    
    class frLef58SpacingEndOfLineConstraint {
        -frCoord eolSpace_
        -frCoord eolWidth_
        -frCoord eolWithin_
        +getEolSpace()
    }
    
    class frAreaConstraint {
        -frUInt4 minArea_
        +getMinArea()
    }
    
    class frCutSpacingConstraint {
        -frCoord cutSpacing_
        -bool sameMask_
        +getCutSpacing()
    }
    
    class frLef58EnclosureConstraint {
        -frCoord overhang1_
        -frCoord overhang2_
        +getOverhang1()
    }
    
    frConstraint <|-- frSpacingConstraint
    frConstraint <|-- frLef58SpacingEndOfLineConstraint
    frConstraint <|-- frAreaConstraint
    frConstraint <|-- frCutSpacingConstraint
    frConstraint <|-- frLef58EnclosureConstraint
```

**Diagram**: Constraint Class Hierarchy

**Sources**: [src/drt/src/db/tech/frConstraint.h:51-250]()

### Metal Spacing Check

The most common DRC check verifies metal-to-metal spacing rules:

**Algorithm** (`checkMetalSpacing_main()`):

1. **Get max spacing**: Determine maximum spacing requirement for layer
2. **Query nearby shapes**: Use RTree to find shapes within max spacing distance
3. **For each shape pair**:
   - Check if same net (exemptions may apply)
   - Calculate actual spacing (parallel run length aware)
   - Get required spacing from table/constraint
   - If violation: create marker

**Parallel Run Length (PRL) Spacing**:

```
Shape 1: ========
         |||||||| <- PRL overlap
Shape 2: ========

Required spacing = f(width1, width2, PRL)
```

The spacing requirement increases with the parallel overlap length between shapes.

**Sources**: [src/drt/src/gc/FlexGC_main.cpp:129-155](), [src/drt/src/gc/FlexGC_main.cpp:249-327]()

---

## Data Flow Through Iteration

The following diagram shows how data flows through a single routing iteration:

```mermaid
flowchart TB
    subgraph "Input State"
        DB1["OpenDB<br/>Previous routing<br/>Markers"]
        Guides["Global routing<br/>guides"]
    end
    
    subgraph "FlexDR Initialization"
        Init["initFromTA()<br/>Load guides"]
        GCell["initGCell2BoundaryPin()<br/>Boundary analysis"]
        ViaData["init_halfViaEncArea()<br/>Via data"]
    end
    
    subgraph "Worker Creation"
        Batch["Create worker batch"]
        Args["SearchRepairArgs<br/>size, costs, mode"]
        Workers["FlexDRWorker[]<br/>One per tile"]
    end
    
    subgraph "Worker Routing"
        WInit["Worker::init()<br/>Load local geometry"]
        Grid["initGridGraph()<br/>Build maze grid"]
        Route["route_queue()<br/>Maze routing"]
        GC["Cleanup + GC check"]
    end
    
    subgraph "Batch Completion"
        End["Worker::end()<br/>Write back routes"]
        Merge["FlexDR::endWorkersBatch()<br/>Merge results"]
        Report["reportIterationViolations()"]
    end
    
    subgraph "Output State"
        DB2["OpenDB<br/>Updated routing"]
        Markers["frMarker[]<br/>New violations"]
    end
    
    DB1 --> Init
    Guides --> Init
    Init --> GCell
    GCell --> ViaData
    ViaData --> Batch
    Args --> Batch
    Batch --> Workers
    
    Workers --> WInit
    WInit --> Grid
    Grid --> Route
    Route --> GC
    GC --> End
    
    End --> Merge
    Merge --> Report
    Report --> DB2
    Report --> Markers
```

**Diagram**: Data Flow Through Routing Iteration

**Sources**: [src/drt/src/dr/FlexDR.cpp:461-523](), [src/drt/src/dr/FlexDR.cpp:707-809]()

---

## Worker Tile Organization

Workers operate on rectangular tiles that cover the design. Tiles can overlap at boundaries to ensure connectivity.

```mermaid
graph TB
    subgraph "Design Grid"
        G["GCell grid<br/>from global routing"]
    end
    
    subgraph "Worker Tiles - Size 2x2"
        T1["Worker 1<br/>routeBox: (0,0)-(2,2)<br/>extBox: (-1,-1)-(3,3)"]
        T2["Worker 2<br/>routeBox: (2,0)-(4,2)<br/>extBox: (1,-1)-(5,3)"]
        T3["Worker 3<br/>routeBox: (0,2)-(2,4)<br/>extBox: (-1,1)-(3,5)"]
        T4["Worker 4<br/>routeBox: (2,2)-(4,4)<br/>extBox: (1,1)-(5,5)"]
    end
    
    subgraph "Boxes"
        Route["routeBox:<br/>Area to route"]
        Ext["extBox:<br/>Extended for context<br/>(MTSAFEDIST)"]
        DRC["drcBox:<br/>DRC checking region<br/>(DRCSAFEDIST)"]
    end
    
    G --> T1
    G --> T2
    G --> T3
    G --> T4
    
    T1 --> Route
    T1 --> Ext
    T1 --> DRC
```

**Diagram**: Worker Tile Organization

**Tile Sizes**:
- **Normal mode**: 2x2 GCells (configurable via `SearchRepairArgs::size`)
- **Stubborn mode**: 1x1 GCell (focus on violations)

**Box Purposes**:
- `routeBox_`: Routing is performed within this area
- `extBox_`: Extended box for loading nearby routing context (avoids boundary artifacts)
- `drcBox_`: Region for DRC checking (extends beyond routing for complete checks)

**Sources**: [src/drt/src/dr/FlexDR.cpp:563-611](), [src/drt/src/dr/FlexDR.h:340-342]()

---

## Distributed Routing

TritonRoute supports distributed routing across multiple machines for large designs:

```mermaid
sequenceDiagram
    participant Master as Master Node
    participant Cloud as Cloud Balancer
    participant W1 as Worker Node 1
    participant W2 as Worker Node 2
    
    Master->>Cloud: sendGlobalsUpdates(router_cfg, via_data)
    Cloud->>W1: Broadcast globals
    Cloud->>W2: Broadcast globals
    
    loop For each worker batch
        Master->>Master: Create workers
        Master->>Master: Serialize workers
        
        par Send to cloud
            Master->>Cloud: Send worker 1 serialized
            Cloud->>W1: Route worker 1
            Master->>Cloud: Send worker 2 serialized
            Cloud->>W2: Route worker 2
        end
        
        par Execute routing
            W1->>W1: Deserialize worker
            W1->>W1: route_queue()
            W1->>W1: Serialize results
            W2->>W2: Deserialize worker
            W2->>W2: route_queue()
            W2->>W2: Serialize results
        end
        
        par Collect results
            W1->>Cloud: Return results
            Cloud->>Master: Worker 1 results
            W2->>Cloud: Return results
            Cloud->>Master: Worker 2 results
        end
        
        Master->>Master: Deserialize results
        Master->>Master: endWorkersBatch()
    end
```

**Diagram**: Distributed Routing Sequence

**Key Components**:
- **Serialization**: Workers and via data are serialized using Boost.Serialization
- **Cloud balancer**: `dst::Distributed` handles job distribution
- **Shared volume**: NFS-mounted directory for large data transfer
- **Version tracking**: Incremental updates to design state

**Methods**:
- `sendGlobalsUpdates()`: Broadcast initial configuration
- `sendDesignUpdates()`: Send design changes between iterations  
- `sendWorkers()`: Serialize and transmit worker batch
- `getWorkerResults()`: Receive routed results

**Sources**: [src/drt/src/dr/FlexDR.cpp:730-793](), [src/drt/src/TritonRoute.cpp:388-406]()

---

## Key Data Structures

### frNet Routing Representation

Each `frNet` stores its routing as a collection of shapes:

```mermaid
classDiagram
    class frNet {
        -std::vector~frShape*~ shapes_
        -std::vector~frVia*~ vias_
        -std::vector~frPatchWire*~ pwires_
        -std::vector~frInstTerm*~ instTerms_
        -std::vector~frBTerm*~ terms_
        +addShape(shape)
        +addVia(via)
        +getShapes()
        +getVias()
    }
    
    class frPathSeg {
        -odb::Point beginPt_
        -odb::Point endPt_
        -frLayerNum layerNum_
        -frSegStyle style_
        +getPoints()
        +getLayerNum()
        +getStyle()
    }
    
    class frVia {
        -frViaDef* viaDef_
        -odb::Point origin_
        +getViaDef()
        +getOrigin()
        +getLayer1BBox()
        +getLayer2BBox()
    }
    
    class frPatchWire {
        -odb::Point origin_
        -odb::Rect offsetBox_
        -frLayerNum layerNum_
        +getOrigin()
        +getOffsetBox()
    }
    
    frNet "1" --> "*" frPathSeg : shapes
    frNet "1" --> "*" frVia : vias
    frNet "1" --> "*" frPatchWire : pwires
```

**Diagram**: frNet Routing Data Structure

**Sources**: [src/drt/src/io/io.cpp:575-981]()

### FlexMazeIdx - Grid Coordinates

Grid coordinates are represented by `FlexMazeIdx`:

```cpp
class FlexMazeIdx {
    frMIdx x_;  // X grid index
    frMIdx y_;  // Y grid index  
    frMIdx z_;  // Layer index
};
```

Conversion between physical coordinates and grid indices:
- Physical → Grid: Binary search in `xCoords_`, `yCoords_`, `zCoords_` vectors
- Grid → Physical: Direct lookup in coordinate vectors

**Sources**: [src/drt/src/dr/FlexMazeTypes.h](), [src/drt/src/dr/FlexGridGraph.h:150-160]()

### Node Cost Structure

Each grid node stores routing costs as bit flags and counters:

```cpp
struct Node {
    // Blocked directions (cannot route)
    bool isBlockedEast  : 1;
    bool isBlockedNorth : 1;
    bool isBlockedUp    : 1;
    
    // Has routing cost in direction
    bool hasGridCostEast  : 1;
    bool hasGridCostNorth : 1;
    bool hasGridCostUp    : 1;
    
    // Special via at node
    bool hasSpecialVia : 1;
};
```

Additional cost arrays stored separately for memory efficiency:
- `routeShapeCostPlanar_`: Costs for routing near other wires (same iteration)
- `fixedShapeCostPlanar_`: Costs for routing near fixed shapes
- `markerCostPlanar_`: High cost for DRC violation areas

**Sources**: [src/drt/src/dr/FlexGridGraph.h:270-330]()

---

## Configuration Parameters

Key routing parameters in `RouterConfiguration`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `ROUTESHAPECOST` | 5 | Cost for routing near other shapes |
| `MARKERCOST` | 15 | Cost for routing in DRC areas |
| `FIXEDSHAPECOST` | 15 | Cost for routing near fixed shapes |
| `MARKERDECAY` | 0.95 | Decay factor for marker costs per iteration |
| `MTSAFEDIST` | tech-dependent | Safe distance for multi-threading (spacing) |
| `DRCSAFEDIST` | tech-dependent | Safe distance for DRC checking |
| `MAX_THREADS` | system | Number of parallel workers |
| `VERBOSE` | 1 | Logging verbosity |

**Adaptive Parameters**:

The router adjusts parameters between iterations:
- Increase `ROUTESHAPECOST` if violations persist
- Adjust tile size based on congestion
- Switch ripup modes based on progress

**Sources**: [src/drt/src/global.h:1-100](), [src/drt/src/global.cpp:1-100]()

---

## Violation Reporting

After each iteration, violations are categorized and reported:

```mermaid
graph TB
    subgraph "Marker Collection"
        M["frMarker[]<br/>All violations"]
    end
    
    subgraph "Categorization"
        Type["Group by<br/>constraint type"]
        Layer["Group by<br/>layer"]
    end
    
    subgraph "Output"
        Table["Violation table<br/>Type × Layer"]
        DRC["DRC report file<br/>(optional)"]
        Log["Logger output"]
    end
    
    M --> Type
    M --> Layer
    Type --> Table
    Layer --> Table
    Table --> DRC
    Table --> Log
```

**Diagram**: Violation Reporting Flow

**Report Format**:

```
Viol/Layer   M1     M2     M3     M4     ...
Spacing      150    80     45     20
EOL          20     15     10     5
MinArea      5      3      2      1
```

**Methods**:
- `reportIterationViolations()`: Print summary after iteration
- `reportDRC()`: Write detailed DRC report to file

**Sources**: [src/drt/src/dr/FlexDR.cpp:648-705](), [src/drt/src/TritonRoute.cpp:690-715]()

---

## Summary

Detailed routing in OpenROAD (TritonRoute/DRT) implements a sophisticated iterative maze routing framework:

1. **Architecture**: Controller-worker pattern with `FlexDR` managing parallel `FlexDRWorker` instances
2. **Algorithm**: A* maze routing on a 3D grid graph with cost-based path optimization
3. **DRC Integration**: Comprehensive design rule checking via `FlexGC` after each routing iteration
4. **Iterative Refinement**: Adaptive flow through OPTIMIZATION → STUBBORN → GUIDES modes
5. **Scalability**: Tile-based parallelization with optional distributed routing support

The implementation balances routing quality, runtime performance, and DRC compliance through careful cost modeling, smart ripup strategies, and efficient spatial data structures.

**Primary Source Files**:
- Controller: [src/drt/src/dr/FlexDR.cpp](), [src/drt/src/dr/FlexDR.h]()
- Worker: [src/drt/src/dr/FlexDR_init.cpp](), [src/drt/src/dr/FlexDR_maze.cpp]()
- Grid Graph: [src/drt/src/dr/FlexGridGraph.cpp](), [src/drt/src/dr/FlexGridGraph.h]()
- DRC Checking: [src/drt/src/gc/FlexGC_main.cpp](), [src/drt/src/gc/FlexGC_impl.h]()
- Database I/O: [src/drt/src/io/io.cpp](), [src/drt/src/io/io.h]()
- Main Interface: [src/drt/src/TritonRoute.cpp](), [src/drt/src/TritonRoute.tcl]()

---

# Page: Pin Access and Track Assignment

# Pin Access and Track Assignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drt/src/TritonRoute.cpp](src/drt/src/TritonRoute.cpp)
- [src/drt/src/TritonRoute.i](src/drt/src/TritonRoute.i)
- [src/drt/src/TritonRoute.tcl](src/drt/src/TritonRoute.tcl)
- [src/drt/src/db/tech/frConstraint.h](src/drt/src/db/tech/frConstraint.h)
- [src/drt/src/db/tech/frLayer.h](src/drt/src/db/tech/frLayer.h)
- [src/drt/src/db/tech/frTechObject.h](src/drt/src/db/tech/frTechObject.h)
- [src/drt/src/distributed/RoutingCallBack.h](src/drt/src/distributed/RoutingCallBack.h)
- [src/drt/src/distributed/RoutingJobDescription.h](src/drt/src/distributed/RoutingJobDescription.h)
- [src/drt/src/dr/FlexDR.cpp](src/drt/src/dr/FlexDR.cpp)
- [src/drt/src/dr/FlexDR.h](src/drt/src/dr/FlexDR.h)
- [src/drt/src/dr/FlexDR_end.cpp](src/drt/src/dr/FlexDR_end.cpp)
- [src/drt/src/dr/FlexDR_graphics.cpp](src/drt/src/dr/FlexDR_graphics.cpp)
- [src/drt/src/dr/FlexDR_init.cpp](src/drt/src/dr/FlexDR_init.cpp)
- [src/drt/src/dr/FlexDR_maze.cpp](src/drt/src/dr/FlexDR_maze.cpp)
- [src/drt/src/dr/FlexDR_rq.cpp](src/drt/src/dr/FlexDR_rq.cpp)
- [src/drt/src/dr/FlexGridGraph.cpp](src/drt/src/dr/FlexGridGraph.cpp)
- [src/drt/src/dr/FlexGridGraph.h](src/drt/src/dr/FlexGridGraph.h)
- [src/drt/src/dr/FlexGridGraph_maze.cpp](src/drt/src/dr/FlexGridGraph_maze.cpp)
- [src/drt/src/dr/FlexWavefront.h](src/drt/src/dr/FlexWavefront.h)
- [src/drt/src/frBaseTypes.h](src/drt/src/frBaseTypes.h)
- [src/drt/src/frRegionQuery.cpp](src/drt/src/frRegionQuery.cpp)
- [src/drt/src/gc/FlexGC.cpp](src/drt/src/gc/FlexGC.cpp)
- [src/drt/src/gc/FlexGC.h](src/drt/src/gc/FlexGC.h)
- [src/drt/src/gc/FlexGC_cut.cpp](src/drt/src/gc/FlexGC_cut.cpp)
- [src/drt/src/gc/FlexGC_eol.cpp](src/drt/src/gc/FlexGC_eol.cpp)
- [src/drt/src/gc/FlexGC_impl.h](src/drt/src/gc/FlexGC_impl.h)
- [src/drt/src/gc/FlexGC_inf.cpp](src/drt/src/gc/FlexGC_inf.cpp)
- [src/drt/src/gc/FlexGC_main.cpp](src/drt/src/gc/FlexGC_main.cpp)
- [src/drt/src/global.cpp](src/drt/src/global.cpp)
- [src/drt/src/global.h](src/drt/src/global.h)
- [src/drt/src/gr/FlexGR.h](src/drt/src/gr/FlexGR.h)
- [src/drt/src/gr/FlexGRCMap.h](src/drt/src/gr/FlexGRCMap.h)
- [src/drt/src/gr/FlexGRGridGraph.h](src/drt/src/gr/FlexGRGridGraph.h)
- [src/drt/src/gr/FlexGRGridGraph_maze.cpp](src/drt/src/gr/FlexGRGridGraph_maze.cpp)
- [src/drt/src/gr/FlexGRWavefront.h](src/drt/src/gr/FlexGRWavefront.h)
- [src/drt/src/gr/FlexGR_maze.cpp](src/drt/src/gr/FlexGR_maze.cpp)
- [src/drt/src/gr/FlexGR_rq.cpp](src/drt/src/gr/FlexGR_rq.cpp)
- [src/drt/src/io/io.cpp](src/drt/src/io/io.cpp)
- [src/drt/src/io/io.h](src/drt/src/io/io.h)
- [src/drt/src/io/io_parser_helper.cpp](src/drt/src/io/io_parser_helper.cpp)
- [src/drt/src/io/io_pin.cpp](src/drt/src/io/io_pin.cpp)
- [src/drt/src/rp/FlexRP.cpp](src/drt/src/rp/FlexRP.cpp)
- [src/drt/src/rp/FlexRP.h](src/drt/src/rp/FlexRP.h)
- [src/drt/src/rp/FlexRP_init.cpp](src/drt/src/rp/FlexRP_init.cpp)
- [src/drt/src/rp/FlexRP_prep.cpp](src/drt/src/rp/FlexRP_prep.cpp)
- [src/drt/src/ta/FlexTA.cpp](src/drt/src/ta/FlexTA.cpp)
- [src/drt/src/ta/FlexTA.h](src/drt/src/ta/FlexTA.h)
- [src/drt/src/ta/FlexTA_assign.cpp](src/drt/src/ta/FlexTA_assign.cpp)
- [src/drt/src/ta/FlexTA_end.cpp](src/drt/src/ta/FlexTA_end.cpp)
- [src/drt/src/ta/FlexTA_init.cpp](src/drt/src/ta/FlexTA_init.cpp)
- [src/drt/src/ta/FlexTA_rq.cpp](src/drt/src/ta/FlexTA_rq.cpp)
- [src/drt/test/fixture.cpp](src/drt/test/fixture.cpp)
- [src/drt/test/fixture.h](src/drt/test/fixture.h)
- [src/drt/test/gcTest.cpp](src/drt/test/gcTest.cpp)

</details>



This page documents the preparation stages that occur before detailed routing begins. Pin Access (PA) generates valid routing access points for circuit pins and selects optimal access patterns. Track Assignment establishes the routing grid structure by importing track patterns from the technology definition and making them available to the maze router.

These preparation stages occur after placement and before detailed routing, providing the detailed router with both connectivity information (access points) and the routing grid structure (track patterns).

For information about the broader routing flow, see [Routing](#4.4). For details about detailed routing that uses these structures, see [Detailed Routing](#4.4.2).

## System Overview

The preparation for detailed routing involves two main components:

1. **Pin Access (FlexPA)**: Analyzes pin geometries, generates candidate access points, filters them for design rule compliance, and selects optimal access patterns using dynamic programming
2. **Track Assignment**: Reads track patterns from the technology database and constructs the routing grid structure used by the maze router

```mermaid
graph TB
    subgraph "Input"
        PLACE["Placed Design"]
        LEF["LEF Pin Shapes"]
        TECH["Technology Rules"]
    end
    
    subgraph "FlexPA System"
        UNIQUE["UniqueInsts<br/>Instance Classification"]
        GENAP["Access Point Generation<br/>genAllAccessPoints()"]
        FILTER["DRC Filtering<br/>filterMultipleAPAccesses()"]
        PATTERN["Pattern Generation<br/>prepPattern()"]
        ROWOPT["Row Optimization<br/>genInstRowPattern()"]
    end
    
    subgraph "Output"
        APDATA["Pin Access Data<br/>frPinAccess"]
        PATTERNS["Access Patterns<br/>FlexPinAccessPattern"]
    end
    
    PLACE --> UNIQUE
    LEF --> GENAP
    TECH --> FILTER
    
    UNIQUE --> GENAP
    GENAP --> FILTER
    FILTER --> PATTERN
    PATTERN --> ROWOPT
    
    ROWOPT --> APDATA
    ROWOPT --> PATTERNS
    
    APDATA --> GR["Global Router"]
    PATTERNS --> DR["Detailed Router"]
```

Sources: [src/drt/src/pa/FlexPA.h:64-927](), [src/drt/src/pa/FlexPA.cpp:364-416]()

## Access Point Generation

The system generates access points by analyzing pin shapes and creating candidate locations where routing wires can legally connect. Access points are classified by cost using the `frAccessPointEnum` hierarchy.

### Access Point Types and Costs

| Type | Cost | Description |
|------|------|-------------|
| `OnGrid` | 0 | On routing tracks (preferred) |
| `HalfGrid` | 1 | Between tracks |
| `Center` | 2 | Pin center when insufficient on-grid points |
| `EncOpt` | 3 | Via-enclosed optimal positions |
| `NearbyGrid` | 4 | Near pin edge (worst case) |

```mermaid
graph TB
    subgraph "Pin Shape Analysis"
        PINSHAPE["Pin Shapes<br/>mergePinShapes()"]
        RECT["Rectangle Analysis<br/>genAPsFromRect()"]
        COORDS["Coordinate Generation<br/>genAPCosted()"]
    end
    
    subgraph "Access Point Creation"
        TRACK["Track-based Points<br/>genAPOnTrack()"]
        CENTER["Centered Points<br/>genAPCentered()"]
        ENCLOSED["Enclosed Points<br/>genAPEnclosedBoundary()"]
        NEARBY["Nearby Grid Points<br/>genAPCosted()"]
    end
    
    subgraph "Filtering"
        PLANAR["Planar Access Check<br/>filterPlanarAccess()"]
        VIA["Via Access Check<br/>filterViaAccess()"]
        DRC["DRC Validation<br/>isPlanarViolationFree()"]
    end
    
    PINSHAPE --> RECT
    RECT --> COORDS
    
    COORDS --> TRACK
    COORDS --> CENTER  
    COORDS --> ENCLOSED
    COORDS --> NEARBY
    
    TRACK --> PLANAR
    CENTER --> PLANAR
    ENCLOSED --> VIA
    NEARBY --> PLANAR
    
    PLANAR --> DRC
    VIA --> DRC
```

Sources: [src/drt/src/pa/FlexPA_acc_point.cpp:39-958](), [src/drt/src/pa/FlexPA.h:187-294]()

## Unique Instance Management

The `UniqueInsts` system groups instances into equivalence classes based on master cell, orientation, and track offset. This optimization reduces computation by analyzing only one representative instance per class.

```mermaid
graph LR
    subgraph "Instance Classification"
        MASTER["Master Cell Type"]
        ORIENT["Orientation<br/>dbOrientType"]
        TRACKS["Track Offset<br/>computeUniqueClass()"]
    end
    
    subgraph "Equivalence Classes"
        CLASS1["Class 1<br/>InstSet"]
        CLASS2["Class 2<br/>InstSet"] 
        CLASS3["Class 3<br/>InstSet"]
        UNIQUE["unique_<br/>Representative Instances"]
    end
    
    subgraph "Data Structures"
        INSTTOCLASS["inst_to_class_<br/>Instance → Class"]
        INSTTOUNIQUE["inst_to_unique_<br/>Instance → Representative"]
        UNIQUETOIDX["unique_to_idx_<br/>Representative → Index"]
    end
    
    MASTER --> CLASS1
    ORIENT --> CLASS2
    TRACKS --> CLASS3
    
    CLASS1 --> UNIQUE
    CLASS2 --> UNIQUE
    CLASS3 --> UNIQUE
    
    UNIQUE --> INSTTOCLASS
    UNIQUE --> INSTTOUNIQUE
    UNIQUE --> UNIQUETOIDX
```

Sources: [src/drt/src/pa/FlexPA_unique.h:25-173](), [src/drt/src/pa/FlexPA_unique.cpp:115-174]()

## Access Pattern Generation

Access patterns represent valid combinations of access points for all pins on an instance. The system uses dynamic programming to find optimal patterns that minimize design rule violations and routing conflicts.

### Dynamic Programming Framework

```mermaid
graph TB
    subgraph "DP Graph Structure"
        SOURCE["Source Node<br/>Virtual Start"]
        PIN1["Pin 1 Nodes<br/>FlexDPNode"]
        PIN2["Pin 2 Nodes<br/>FlexDPNode"]
        PINN["Pin N Nodes<br/>FlexDPNode"]
        SINK["Sink Node<br/>Virtual End"]
    end
    
    subgraph "Node Properties"
        NODECOST["Node Cost<br/>Access Point Cost"]
        PATHCOST["Path Cost<br/>Cumulative Cost"]
        PREVNODE["Previous Node<br/>Backtrack Pointer"]
    end
    
    subgraph "Edge Costs"
        DRCVIOL["DRC Violations<br/>getEdgeCost()"]
        CONFLICT["Usage Conflicts<br/>used_access_points"]
        BASELINE["Base AP Costs<br/>frAccessPointEnum"]
    end
    
    SOURCE --> PIN1
    PIN1 --> PIN2
    PIN2 --> PINN
    PINN --> SINK
    
    PIN1 --> NODECOST
    PIN2 --> PATHCOST
    PINN --> PREVNODE
    
    DRCVIOL --> PIN1
    CONFLICT --> PIN2
    BASELINE --> PINN
```

Sources: [src/drt/src/pa/FlexPA_acc_pattern.cpp:183-231](), [src/drt/src/pa/FlexPA.h:969-1001]()

## Row-Level Pattern Optimization

The system optimizes access patterns across rows of adjacent instances to minimize inter-instance conflicts using a second-level dynamic programming approach.

```mermaid
graph TB
    subgraph "Instance Row Processing"
        ROWS["Instance Rows<br/>computeInstRows()"]
        ADJACENT["Adjacent Instances<br/>getAdjacentInstancesCluster()"]
        ABUT["Abutment Check<br/>instancesAreAbuting()"]
    end
    
    subgraph "Row DP Optimization"
        INST1["Instance 1<br/>Pattern Options"]
        INST2["Instance 2<br/>Pattern Options"]
        INST3["Instance 3<br/>Pattern Options"]
        ROWSOURCE["Row Source<br/>Virtual Start"]
        ROWSINK["Row Sink<br/>Virtual End"]
    end
    
    subgraph "Conflict Resolution"
        BOUNDARY["Boundary AP<br/>setBoundaryAP()"]
        SPACING["Spacing Check<br/>addAccessPatternObj()"]
        GCCHECK["GC Validation<br/>genPatternsGC()"]
    end
    
    ROWS --> ADJACENT
    ADJACENT --> ABUT
    
    ROWSOURCE --> INST1
    INST1 --> INST2
    INST2 --> INST3
    INST3 --> ROWSINK
    
    INST1 --> BOUNDARY
    INST2 --> SPACING
    INST3 --> GCCHECK
```

Sources: [src/drt/src/pa/FlexPA_row_pattern.cpp:40-427](), [src/drt/src/pa/FlexPA.h:825-901]()

## Core Data Structures

### FlexPA Class Hierarchy

```mermaid
classDiagram
    class FlexPA {
        -frDesign* design_
        -UniqueInsts unique_insts_
        -unique_inst_patterns_
        +main() int
        +genAllAccessPoints()
        +prepPattern()
        +genInstAccessPoints()
    }
    
    class UniqueInsts {
        -vector~frInst*~ unique_
        -inst_to_unique_
        -inst_to_class_
        +addInst() bool
        +computeUniqueClass()
    }
    
    class FlexPinAccessPattern {
        -vector~frAccessPoint*~ pattern_
        -frAccessPoint* left_
        -frAccessPoint* right_
        -int cost_
        +getPattern()
        +updateCost()
    }
    
    class FlexDPNode {
        -int pathCost_
        -int nodeCost_
        -FlexDPNode* prev_node_
        -pair~int,int~ idx_
        +getPathCost()
        +setPrevNode()
    }
    
    FlexPA --> UniqueInsts
    FlexPA --> FlexPinAccessPattern
    FlexPinAccessPattern --> FlexDPNode
```

Sources: [src/drt/src/pa/FlexPA.h:64-1001](), [src/drt/src/pa/FlexPA_unique.h:25-173]()

### Access Point Data Model

```mermaid
classDiagram
    class frAccessPoint {
        -Point point_
        -frLayerNum layerNum_
        -vector~bool~ accesses_
        -vector~vector~frViaDef*~~ viaDefs_
        -frAccessPointEnum typeL_
        -frAccessPointEnum typeH_
        +hasAccess() bool
        +getViaDef() frViaDef*
        +getCost() frCost
    }
    
    class frPinAccess {
        -vector~unique_ptr~frAccessPoint~~ aps_
        -frPin* pin_
        +addAccessPoint()
        +getAccessPoint() frAccessPoint*
        +getNumAccessPoints() int
    }
    
    class frPin {
        -vector~unique_ptr~frPinAccess~~ pinAccesses_
        +addPinAccess()
        +getPinAccess() frPinAccess*
    }
    
    frPin --> frPinAccess
    frPinAccess --> frAccessPoint
```

Sources: [src/drt/src/db/obj/frAccess.h:20-246]()

## Track Assignment

Track assignment establishes the routing grid by importing track patterns from the technology LEF file and making them available to the detailed router's grid graph structure.

### Track Pattern Import

The `io::Parser::setTracks()` method reads track grids from OpenDB and converts them into `frTrackPattern` objects that define the routing grid structure.

Track Pattern Import Process:
```mermaid
graph TB
    subgraph "Input Sources"
        DBTECH["odb::dbBlock<br/>getTrackGrids()"]
        LEFTECH["Technology LEF<br/>Track Definitions"]
    end
    
    subgraph "Track Pattern Processing"
        PARSER["io::Parser<br/>setTracks()"]
        XPATTERN["X-direction Patterns<br/>getNumGridPatternsX()"]
        YPATTERN["Y-direction Patterns<br/>getNumGridPatternsY()"]
    end
    
    subgraph "Track Pattern Storage"
        TRACKPAT["frTrackPattern<br/>startCoord, numTracks, spacing"]
        BLOCKPAT["frBlock::trackPatterns_<br/>Indexed by layer"]
    end
    
    subgraph "Grid Graph Usage"
        GRIDGRAPH["FlexGridGraph<br/>xCoords_, yCoords_, zCoords_"]
        MAZEROUTER["Maze Router<br/>Grid-based search"]
    end
    
    DBTECH --> PARSER
    LEFTECH --> DBTECH
    
    PARSER --> XPATTERN
    PARSER --> YPATTERN
    
    XPATTERN --> TRACKPAT
    YPATTERN --> TRACKPAT
    
    TRACKPAT --> BLOCKPAT
    BLOCKPAT --> GRIDGRAPH
    GRIDGRAPH --> MAZEROUTER
```

Sources: [src/drt/src/io/io.cpp:77-123](), [src/drt/src/dr/FlexGridGraph.h:22-184]()

### Track Pattern Data Structure

Each `frTrackPattern` defines a set of parallel routing tracks on a single layer:

| Field | Type | Description |
|-------|------|-------------|
| `layerNum_` | `frLayerNum` | Routing layer for these tracks |
| `horizontal_` | `bool` | Track orientation (true = horizontal) |
| `startCoord_` | `frCoord` | First track coordinate |
| `numTracks_` | `int` | Number of parallel tracks |
| `trackSpacing_` | `frCoord` | Spacing between adjacent tracks |

The parser creates separate track patterns for horizontal and vertical tracks on each routing layer by iterating through X and Y grid patterns from the OpenDB track grid.

Sources: [src/drt/src/io/io.cpp:86-121](), [src/drt/src/db/obj/frTrackPattern.h]()

### Grid Graph Initialization

The `FlexGridGraph` uses track patterns to construct the maze routing graph with discrete grid points at track intersections:

```mermaid
graph TB
    subgraph "Track Pattern Processing"
        HPATTERNS["Horizontal Track Patterns<br/>Layer M1, M3, M5..."]
        VPATTERNS["Vertical Track Patterns<br/>Layer M2, M4, M6..."]
    end
    
    subgraph "Coordinate Generation"
        XCOORDS["xCoords_<br/>Sorted X coordinates"]
        YCOORDS["yCoords_<br/>Sorted Y coordinates"]
        ZCOORDS["zCoords_<br/>Layer numbers"]
    end
    
    subgraph "Grid Graph Structure"
        NODES["nodes_<br/>3D grid array"]
        GETIDX["getIdx(x, y, z)<br/>3D to 1D mapping"]
        GETPOINT["getPoint(x, y)<br/>Grid to coordinate"]
    end
    
    HPATTERNS --> YCOORDS
    VPATTERNS --> XCOORDS
    
    XCOORDS --> NODES
    YCOORDS --> NODES
    ZCOORDS --> NODES
    
    NODES --> GETIDX
    NODES --> GETPOINT
```

The grid graph stores routing nodes at every intersection of horizontal and vertical tracks, with edges connecting adjacent nodes for planar routing and via transitions.

Sources: [src/drt/src/dr/FlexGridGraph.h:44-184](), [src/drt/src/dr/FlexGridGraph.cpp]()

### On-Track and Off-Track Access Points

Pin access points are classified based on their alignment with the routing grid:

**On-Grid Access Points** (`frAccessPointEnum::OnGrid`):
- Located exactly on routing track intersections
- Lowest cost (0) for routing
- Generated by `genAPOnTrack()` method
- Preferred for minimal wirelength and DRC violations

**Half-Grid Access Points** (`frAccessPointEnum::HalfGrid`):
- Located between adjacent tracks
- Cost = 1
- Used when on-grid points are unavailable

**Off-Grid Access Points** (Center, NearbyGrid):
- Not aligned with routing tracks
- Higher costs (2-4)
- Require off-grid routing segments
- Used only when necessary

The track-based access point generation ensures that most routing connections can follow the regular routing grid, minimizing irregular wire segments.

Sources: [src/drt/src/pa/FlexPA_acc_point.cpp:39-186](), [src/drt/src/db/obj/frAccess.h:20-88]()

## Integration with Routing Flow

Pin access and track assignment integrate to provide the detailed router with both connectivity (access points) and routing structure (grid).

Detailed Routing Preparation Flow:
```mermaid
sequenceDiagram
    participant DB as "OpenDB"
    participant PARSER as "io::Parser"
    participant PA as "FlexPA"
    participant WORKER as "FlexDRWorker"
    participant GRID as "FlexGridGraph"
    
    DB->>PARSER: readDesign()
    PARSER->>PARSER: setTracks()<br/>Import track patterns
    PARSER->>DB: Store in frBlock
    
    DB->>PA: Placed instances
    PA->>PA: init()<br/>Setup tracks, vias
    PA->>PA: genAllAccessPoints()<br/>Use track positions
    PA->>PA: filterMultipleAPAccesses()
    PA->>PA: prepPattern()<br/>DP optimization
    PA->>DB: Store access patterns
    
    DB->>WORKER: Route region
    WORKER->>GRID: init()<br/>Build from track patterns
    GRID->>GRID: xCoords_, yCoords_ from tracks
    GRID->>GRID: nodes_ grid array
    WORKER->>WORKER: route_queue()<br/>Maze routing on grid
```

Sources: [src/drt/src/io/io.cpp:77-123](), [src/drt/src/pa/FlexPA.cpp:79-272](), [src/drt/src/dr/FlexDR_init.cpp]()

## Performance Optimizations

The system employs several optimizations to handle large designs efficiently:

- **Unique Instance Analysis**: Reduces work by analyzing representative instances only
- **Parallel Processing**: Multi-threaded access point generation and pattern optimization
- **Incremental Updates**: Support for adding/deleting instances dynamically
- **Distributed Computing**: Cloud-based processing for large instance rows

Sources: [src/drt/src/pa/FlexPA.cpp:102-141](), [src/drt/src/pa/FlexPA_row_pattern.cpp:126-223]()

---

# Page: Design Optimization

# Design Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ant/README.md](src/ant/README.md)
- [src/ant/include/ant/AntennaChecker.hh](src/ant/include/ant/AntennaChecker.hh)
- [src/ant/include/ant/MakeAntennaChecker.hh](src/ant/include/ant/MakeAntennaChecker.hh)
- [src/ant/src/AntennaChecker.cc](src/ant/src/AntennaChecker.cc)
- [src/ant/src/AntennaChecker.i](src/ant/src/AntennaChecker.i)
- [src/ant/src/AntennaChecker.tcl](src/ant/src/AntennaChecker.tcl)
- [src/ant/src/CMakeLists.txt](src/ant/src/CMakeLists.txt)
- [src/ant/src/MakeAntennaChecker.cc](src/ant/src/MakeAntennaChecker.cc)
- [src/ant/src/PinType.hh](src/ant/src/PinType.hh)
- [src/ant/src/Polygon.cc](src/ant/src/Polygon.cc)
- [src/ant/src/Polygon.hh](src/ant/src/Polygon.hh)
- [src/ant/src/WireBuilder.cc](src/ant/src/WireBuilder.cc)
- [src/ant/src/WireBuilder.hh](src/ant/src/WireBuilder.hh)
- [src/ant/test/check_grt1.tcl](src/ant/test/check_grt1.tcl)
- [src/cts/include/cts/MakeTritoncts.h](src/cts/include/cts/MakeTritoncts.h)
- [src/cts/src/MakeTritoncts.cpp](src/cts/src/MakeTritoncts.cpp)
- [src/grt/src/RepairAntennas.cpp](src/grt/src/RepairAntennas.cpp)
- [src/grt/src/RepairAntennas.h](src/grt/src/RepairAntennas.h)
- [src/rsz/README.md](src/rsz/README.md)
- [src/rsz/include/rsz/Resizer.hh](src/rsz/include/rsz/Resizer.hh)
- [src/rsz/src/BufferedNet.cc](src/rsz/src/BufferedNet.cc)
- [src/rsz/src/BufferedNet.hh](src/rsz/src/BufferedNet.hh)
- [src/rsz/src/Rebuffer.cc](src/rsz/src/Rebuffer.cc)
- [src/rsz/src/Rebuffer.hh](src/rsz/src/Rebuffer.hh)
- [src/rsz/src/RecoverPower.cc](src/rsz/src/RecoverPower.cc)
- [src/rsz/src/RecoverPower.hh](src/rsz/src/RecoverPower.hh)
- [src/rsz/src/RepairDesign.cc](src/rsz/src/RepairDesign.cc)
- [src/rsz/src/RepairDesign.hh](src/rsz/src/RepairDesign.hh)
- [src/rsz/src/RepairHold.cc](src/rsz/src/RepairHold.cc)
- [src/rsz/src/RepairHold.hh](src/rsz/src/RepairHold.hh)
- [src/rsz/src/RepairSetup.cc](src/rsz/src/RepairSetup.cc)
- [src/rsz/src/RepairSetup.hh](src/rsz/src/RepairSetup.hh)
- [src/rsz/src/Resizer.cc](src/rsz/src/Resizer.cc)
- [src/rsz/src/Resizer.i](src/rsz/src/Resizer.i)
- [src/rsz/src/Resizer.tcl](src/rsz/src/Resizer.tcl)

</details>



## Purpose and Scope

Design Optimization encompasses post-placement and post-routing optimization techniques for achieving timing closure and fixing design rule violations in OpenROAD. This page covers:

- **Resizer (rsz)**: The primary optimization engine for gate sizing, buffering, and timing repair
- **Antenna Repair**: Detection and repair of antenna rule violations
- **Parasitic Estimation**: Infrastructure for wire parasitic modeling used throughout optimization

For information about placement optimization, see [Placement](#4.2). For routing-specific optimizations, see [Routing](#4.4). For clock tree optimization, see [Clock Tree Synthesis](#4.3).

**Sources**: [src/rsz/README.md:1-8](), [src/rsz/include/rsz/Resizer.hh:183-194]()

---

## Architecture Overview

The design optimization subsystem centers around the `Resizer` class, which orchestrates multiple optimization strategies. It integrates tightly with Static Timing Analysis (STA), the OpenDB database, and the detailed placer.

### Main Component Relationships

```mermaid
graph TB
    subgraph "User Commands"
        CMD_RD["repair_design"]
        CMD_RS["repair_setup"]
        CMD_RH["repair_hold"]
        CMD_RP["recover_power"]
    end
    
    subgraph "Resizer Core"
        RESIZER["Resizer<br/>Main optimization engine<br/>[Resizer.hh:183]"]
        RD["RepairDesign<br/>[RepairDesign.hh:49]"]
        RS["RepairSetup<br/>[RepairSetup.hh:72]"]
        RH["RepairHold<br/>[RepairHold.hh:30]"]
        RC["RecoverPower<br/>[RecoverPower.hh:37]"]
        RB["Rebuffer<br/>[Rebuffer.hh:62]"]
    end
    
    subgraph "Move Strategies"
        SIZE_UP["SizeUpMove"]
        SIZE_DOWN["SizeDownMove"]
        BUFFER["BufferMove"]
        UNBUFFER["UnbufferMove"]
        CLONE["CloneMove"]
        SWAP["SwapPinsMove"]
        SPLIT["SplitLoadMove"]
        VTSWAP["VTSwapMove"]
    end
    
    subgraph "Core Services"
        DB["OpenDB<br/>Design database<br/>[odb/db.h]"]
        STA["dbSta<br/>Timing analysis<br/>[db_sta/dbSta.hh]"]
        DPL["Opendp<br/>Detailed placer<br/>[dpl/Opendp.h]"]
        EST["EstimateParasitics<br/>[EstimateParasitics.h]"]
        GRT["GlobalRouter<br/>[GlobalRouter.h]"]
    end
    
    CMD_RD --> RESIZER
    CMD_RS --> RESIZER
    CMD_RH --> RESIZER
    CMD_RP --> RESIZER
    
    RESIZER --> RD
    RESIZER --> RS
    RESIZER --> RH
    RESIZER --> RC
    RESIZER --> RB
    
    RS --> SIZE_UP
    RS --> SIZE_DOWN
    RS --> BUFFER
    RS --> UNBUFFER
    RS --> CLONE
    RS --> SWAP
    RS --> SPLIT
    RS --> VTSWAP
    
    RESIZER --> DB
    RESIZER --> STA
    RESIZER --> DPL
    RESIZER --> EST
    RESIZER --> GRT
```

**Sources**: [src/rsz/include/rsz/Resizer.hh:115-154](), [src/rsz/src/Resizer.cc:115-154](), [src/rsz/src/RepairDesign.hh:49-83](), [src/rsz/src/RepairSetup.hh:72-99](), [src/rsz/src/RepairHold.hh:30-97]()

---

## Resizer Optimization Engine

### Core Optimization Modes

The `Resizer` class provides four primary optimization modes, each addressing different design objectives:

| Mode | Command | Purpose | Key Strategy |
|------|---------|---------|--------------|
| **Design Repair** | `repair_design` | Fix DRC violations (slew, cap, fanout, wire length) | Buffering, upsizing |
| **Setup Repair** | `repair_setup` | Close setup timing violations | Multi-strategy iterative optimization |
| **Hold Repair** | `repair_hold` | Fix hold timing violations | Delay buffer insertion |
| **Power Recovery** | `recover_power` | Reduce power consumption | Downsize gates with slack |

**Sources**: [src/rsz/include/rsz/Resizer.hh:317-364](), [src/rsz/README.md:9-241]()

### Move Types and Strategies

Setup repair uses a sequence of move strategies to optimize timing. Each move type represents a distinct transformation:

```mermaid
graph LR
    subgraph "Move Types"
        BUFFER["BUFFER<br/>Insert buffer"]
        UNBUFFER["UNBUFFER<br/>Remove buffer"]
        SIZE["SIZE<br/>Resize gate"]
        CLONE["CLONE<br/>Clone driver"]
        SPLIT["SPLIT<br/>Split loads"]
        SWAP["SWAP<br/>Swap pins"]
        VTSWAP["VTSWAP<br/>Swap VT"]
    end
    
    subgraph "Implementation Classes"
        BM["BufferMove<br/>[BufferMove.hh]"]
        UM["UnbufferMove<br/>[UnbufferMove.hh]"]
        SU["SizeUpMove<br/>[SizeUpMove.hh]"]
        SD["SizeDownMove<br/>[SizeDownMove.hh]"]
        CM["CloneMove<br/>[CloneMove.hh]"]
        SL["SplitLoadMove<br/>[SplitLoadMove.hh]"]
        SW["SwapPinsMove<br/>[SwapPinsMove.hh]"]
        VT["VTSwapMove<br/>[VTSwapMove.hh]"]
    end
    
    BUFFER --> BM
    UNBUFFER --> UM
    SIZE --> SU
    SIZE --> SD
    CLONE --> CM
    SPLIT --> SL
    SWAP --> SW
    VTSWAP --> VT
```

**Sources**: [src/rsz/include/rsz/Resizer.hh:98-110](), [src/rsz/src/Resizer.cc:139-148](), [src/rsz/src/RepairSetup.cc:98-179]()

---

## Design Rule Repair (repair_design)

The `repair_design` command fixes physical design rule violations including maximum slew, capacitance, fanout, and wire length violations.

### Repair Flow

```mermaid
sequenceDiagram
    participant User
    participant RD as RepairDesign
    participant STA as Static Timing
    participant EST as EstimateParasitics
    participant DB as OpenDB
    
    User->>RD: repair_design(max_wire_length, margins)
    RD->>RD: init()
    RD->>STA: checkSlewsPreamble()
    RD->>STA: checkCapacitancesPreamble()
    RD->>STA: checkFanoutPreamble()
    
    alt early_sizing enabled
        RD->>RD: performEarlySizingRound()
        loop For each driver vertex (level order)
            RD->>STA: Get required times
            RD->>RD: performGainBuffering()
            RD->>RD: resizeToCapRatio()
        end
    end
    
    loop For each driver vertex (outputs to inputs)
        RD->>RD: repairDriver(vertex)
        RD->>STA: Check violations (slew, cap, fanout, length)
        alt Has violations
            RD->>RD: repairNet(net)
            RD->>RD: makeBufferedNetSteiner()
            RD->>RD: insertBuffers()
            RD->>DB: Update design
            RD->>EST: updateParasitics()
        end
    end
    
    RD->>User: Report violations repaired
```

**Sources**: [src/rsz/src/RepairDesign.cc:141-432](), [src/rsz/src/RepairDesign.cc:283-316]()

### Gain Buffering Strategy

Gain buffering is a key technique for reducing fanout and capacitance. It builds a buffer tree by grouping sinks based on timing criticality:

1. **Sink Collection**: All sinks are collected and sorted by required time (not slack, as required time is stable during tree construction)
2. **Grouping**: Sinks are grouped based on driver's max fanout and buffer load capacity
3. **Buffer Sizing**: The smallest buffer satisfying `buffer_input_cap > load_cap / gain_ratio` is selected
4. **Recursive Construction**: New buffer inputs are re-added to the queue, building the tree bottom-up
5. **Incremental Timing**: Timing is updated after each buffer insertion

**Sources**: [src/rsz/src/RepairDesign.cc:649-797](), [src/rsz/src/RepairDesign.cc:673-675]()

### Buffer Selection

The resizer maintains a curated set of buffer cells to reduce runtime. Buffers are selected based on:

- **VT Type**: Second-most leaky VT is preferred (balance between speed and leakage)
- **Footprint**: Dominant cell footprint to avoid delay cells
- **Site Type**: Most common site types (short/tall)
- **Drive Strength**: Divided into 5 buckets, best 2 buffers per bucket selected based on R×C product

**Sources**: [src/rsz/src/Resizer.cc:756-937](), [src/rsz/src/Resizer.cc:772-803]()

---

## Setup Timing Repair (repair_setup)

The `repair_setup` command performs iterative optimization to close setup timing violations using a sequence of move strategies.

### Iterative Optimization Algorithm

```mermaid
graph TB
    START["Start: Find violating endpoints"]
    SORT["Sort endpoints by slack"]
    SELECT["Select endpoint from worst N%"]
    
    JOURNAL_BEGIN["journalBegin()<br/>Save checkpoint"]
    PASS_START["Start optimization pass"]
    
    GET_PATH["Get worst path for endpoint"]
    REPAIR["repairPath(path, slack)"]
    
    subgraph "Move Sequence"
        TRY_UNBUFFER["Try UnbufferMove"]
        TRY_VTSWAP["Try VTSwapMove"]
        TRY_SIZEUP["Try SizeUpMove"]
        TRY_PINSWAP["Try SwapPinsMove"]
        TRY_BUFFER["Try BufferMove"]
        TRY_CLONE["Try CloneMove"]
        TRY_SPLIT["Try SplitLoadMove"]
    end
    
    UPDATE["updateParasitics()<br/>findRequireds()"]
    CHECK_SLACK["Check new slack"]
    
    BETTER{"Slack<br/>improved?"}
    JOURNAL_END["journalEnd()<br/>Save new checkpoint"]
    JOURNAL_RESTORE["journalRestore()<br/>Rollback changes"]
    
    MORE_PASSES{"More<br/>passes?"}
    NEXT_ENDPOINT{"More<br/>endpoints?"}
    
    START --> SORT
    SORT --> SELECT
    SELECT --> JOURNAL_BEGIN
    JOURNAL_BEGIN --> PASS_START
    PASS_START --> GET_PATH
    GET_PATH --> REPAIR
    
    REPAIR --> TRY_UNBUFFER
    TRY_UNBUFFER --> TRY_VTSWAP
    TRY_VTSWAP --> TRY_SIZEUP
    TRY_SIZEUP --> TRY_PINSWAP
    TRY_PINSWAP --> TRY_BUFFER
    TRY_BUFFER --> TRY_CLONE
    TRY_CLONE --> TRY_SPLIT
    
    TRY_SPLIT --> UPDATE
    UPDATE --> CHECK_SLACK
    CHECK_SLACK --> BETTER
    
    BETTER -->|Yes| JOURNAL_END
    BETTER -->|No| MORE_PASSES
    
    JOURNAL_END --> MORE_PASSES
    MORE_PASSES -->|Yes| PASS_START
    MORE_PASSES -->|No| NEXT_ENDPOINT
    
    JOURNAL_RESTORE --> NEXT_ENDPOINT
    
    NEXT_ENDPOINT -->|Yes| SELECT
    NEXT_ENDPOINT -->|No| END["End"]
```

**Sources**: [src/rsz/src/RepairSetup.cc:73-477](), [src/rsz/src/RepairSetup.cc:293-460]()

### Journaling and Rollback

Setup repair uses a journaling mechanism to save and restore design state:

- **journalBegin()**: Creates a checkpoint of the current design state
- **journalEnd()**: Commits changes and creates a new checkpoint
- **journalRestore()**: Rolls back to the last checkpoint if slack degrades

This allows the optimizer to explore transformations and backtrack if they don't improve timing.

**Sources**: [src/rsz/src/RepairSetup.cc:291-463](), [src/rsz/include/rsz/Resizer.hh:494]()

### Progress Termination Criteria

Setup repair monitors progress and terminates when:

1. **TNS Improvement Rate**: If TNS (Total Negative Slack) improvement rate falls below threshold
2. **Iteration Limit**: Maximum number of iterations reached
3. **Endpoint Limit**: Processed maximum percentage of violating endpoints
4. **Area Limit**: Design area exceeds maximum utilization

**Sources**: [src/rsz/src/RepairSetup.cc:298-322](), [src/rsz/src/RepairSetup.hh:113-118]()

---

## Hold Timing Repair (repair_hold)

The `repair_hold` command fixes hold timing violations by inserting delay buffers on paths with hold violations.

### Hold Buffer Selection

Hold buffers are selected based on delay-to-area ratio:

1. **Metric Calculation**: For each buffer, compute `delay / area` where delay is measured at typical load
2. **Sorting**: Buffers sorted by metric (higher is better)
3. **Margin Application**: Select buffer with metric within 95% of best, but smallest area
4. **Filtering**: Prefer delay cells (DEL, DLY, dlygate) and least leaky VT type

**Sources**: [src/rsz/src/RepairHold.cc:145-206](), [src/rsz/src/RepairHold.cc:213-253]()

### Parallel Hold Fixing

Hold repair operates in parallel across timing paths to maximize efficiency:

```mermaid
graph TB
    START["Start: Collect endpoints with hold violations"]
    SORT["Sort endpoints by hold slack"]
    
    FIND_BUFFER["findHoldBuffer()<br/>Select delay buffer cell"]
    
    PARALLEL_START["Process endpoints in parallel"]
    
    subgraph "For Each Endpoint"
        GET_PATH["Get worst hold path"]
        EXPAND["Expand path to find segments"]
        
        subgraph "For Each Path Segment"
            CHECK_SLACK["Check hold slack"]
            CALC_DELAY["Calculate required delay"]
            COUNT_BUFFERS["Count buffers needed"]
            FIND_LOC["Find insertion location"]
            INSERT["Insert delay buffers"]
        end
        
        UPDATE_TIMING["Update timing incrementally"]
    end
    
    LEGALIZE["Legalize with detailed placer"]
    REPORT["Report buffers inserted"]
    
    START --> SORT
    SORT --> FIND_BUFFER
    FIND_BUFFER --> PARALLEL_START
    PARALLEL_START --> GET_PATH
    GET_PATH --> EXPAND
    EXPAND --> CHECK_SLACK
    CHECK_SLACK --> CALC_DELAY
    CALC_DELAY --> COUNT_BUFFERS
    COUNT_BUFFERS --> FIND_LOC
    FIND_LOC --> INSERT
    INSERT --> UPDATE_TIMING
    UPDATE_TIMING --> LEGALIZE
    LEGALIZE --> REPORT
```

**Sources**: [src/rsz/src/RepairHold.cc:66-108](), [src/rsz/src/RepairHold.cc:256-568]()

---

## Power Recovery (recover_power)

The `recover_power` command reduces power consumption by downsizing gates that have positive slack.

### Power Recovery Strategy

```mermaid
graph LR
    subgraph "Power Recovery Flow"
        COLLECT["Collect endpoints<br/>with slack margin"]
        ANALYZE["Analyze fanin cone<br/>criticality"]
        SELECT["Select non-critical<br/>instances"]
        DOWNSIZE["Try smaller cells<br/>(lower VT/smaller size)"]
        VERIFY["Verify slack<br/>still positive"]
        COMMIT["Commit if power<br/>reduced"]
    end
    
    COLLECT --> ANALYZE
    ANALYZE --> SELECT
    SELECT --> DOWNSIZE
    DOWNSIZE --> VERIFY
    VERIFY --> COMMIT
```

The algorithm:

1. Finds endpoints with slack between `setup_slack_margin_` and `setup_slack_max_margin_`
2. Computes fanin cone criticality for each endpoint
3. Selects instances with low criticality (non-critical paths)
4. Tries downsizing to cells with lower leakage or smaller drive
5. Verifies that slack remains positive after downsizing
6. Commits change if power is reduced

**Sources**: [src/rsz/src/RecoverPower.cc:58-241](), [src/rsz/src/RecoverPower.hh:37-88]()

---

## Rebuffering

Rebuffering rebuilds buffer trees using Van Ginneken's algorithm to optimize delay and slack.

### Van Ginneken Buffering Algorithm

```mermaid
graph TB
    START["Start: makeBufferedNetSteiner()"]
    STRIP["stripTreeBuffers()<br/>Remove existing buffers"]
    ANNOTATE["annotateLoadSlacks()<br/>Get slack at each load"]
    
    BUILD["Build buffering options"]
    
    subgraph "For each Steiner point (bottom-up)"
        JUNCTION["At junction"]
        COMBINE["Combine subtree options"]
        
        WIRE["At wire segment"]
        PROPAGATE["Propagate options upstream"]
        
        BUFFER_OPT["Try buffer insertion"]
        
        subgraph "Buffer Sizing"
            FOREACH_SIZE["For each buffer size"]
            CHECK_SLEW["Check load slew constraint"]
            CHECK_CAP["Check max cap constraint"]
            EVAL_SLACK["Evaluate slack"]
            KEEP_BEST["Keep Pareto-optimal solutions"]
        end
        
        PRUNE["Prune dominated options"]
    end
    
    SELECT["Select best option at root"]
    COMMIT["Commit buffer insertions"]
    
    START --> STRIP
    STRIP --> ANNOTATE
    ANNOTATE --> BUILD
    BUILD --> JUNCTION
    JUNCTION --> COMBINE
    COMBINE --> WIRE
    WIRE --> PROPAGATE
    PROPAGATE --> BUFFER_OPT
    BUFFER_OPT --> FOREACH_SIZE
    FOREACH_SIZE --> CHECK_SLEW
    CHECK_SLEW --> CHECK_CAP
    CHECK_CAP --> EVAL_SLACK
    EVAL_SLACK --> KEEP_BEST
    KEEP_BEST --> PRUNE
    PRUNE --> SELECT
    SELECT --> COMMIT
```

**Sources**: [src/rsz/src/Rebuffer.cc:62-1189](), [src/rsz/src/Rebuffer.hh:62-287]()

### BufferedNet Data Structure

The buffering algorithm uses a tree structure (`BufferedNet`) to represent different buffering solutions:

- **load**: Sink pin with capacitance
- **wire**: Wire segment with RC parasitics
- **via**: Layer transition
- **junction**: Steiner point joining two subtrees
- **buffer**: Buffer insertion point

Each node maintains:
- `cap_`: Total capacitance seen from this point
- `slack_`: Slack to loads (annotated from timing)
- `area_`: Total buffer area
- `buffer_count_`: Number of buffers in subtree

**Sources**: [src/rsz/src/BufferedNet.hh:89-238](), [src/rsz/src/BufferedNet.cc:89-356]()

---

## Antenna Violation Detection and Repair

Antenna violations occur when the ratio of metal area to gate area exceeds limits, potentially damaging gates during manufacturing.

### Antenna Checking Process

```mermaid
graph TB
    INIT["initAntennaRules()<br/>Load antenna rules from LEF"]
    BUILD_GRAPH["Build wire graph from routing"]
    
    subgraph "For each net"
        CREATE_NODES["Create graph nodes<br/>(wires, vias)"]
        CONNECT_GATES["Connect gate pins to nodes"]
        DSU["Run DSU (Disjoint Set Union)<br/>to find connected components"]
    end
    
    CALC_AREAS["calculateAreas()<br/>Compute metal area per gate"]
    CALC_PAR["calculatePAR()<br/>Compute Partial Area Ratio"]
    CALC_CAR["calculateCAR()<br/>Compute Cumulative Area Ratio"]
    
    CHECK_VIOL["Check PAR/CAR vs limits"]
    REPORT["Generate violation report"]
    
    INIT --> BUILD_GRAPH
    BUILD_GRAPH --> CREATE_NODES
    CREATE_NODES --> CONNECT_GATES
    CONNECT_GATES --> DSU
    DSU --> CALC_AREAS
    CALC_AREAS --> CALC_PAR
    CALC_PAR --> CALC_CAR
    CALC_CAR --> CHECK_VIOL
    CHECK_VIOL --> REPORT
```

**Sources**: [src/ant/src/AntennaChecker.cc:99-573](), [src/ant/src/AntennaChecker.cc:247-375]()

### Antenna Metrics

| Metric | Formula | Description |
|--------|---------|-------------|
| **PAR** | (metal_factor × area) / gate_area | Partial Area Ratio for a single layer |
| **PSR** | (side_metal_factor × side_area) / gate_area | Partial Side area Ratio |
| **CAR** | Σ PAR (cumulative) | Cumulative Area Ratio across layers |
| **CSR** | Σ PSR (cumulative) | Cumulative Side area Ratio |

Different area factors apply for diffusion vs non-diffusion pins.

**Sources**: [src/ant/src/AntennaChecker.cc:382-463](), [src/ant/src/AntennaChecker.cc:35-43]()

### Antenna Repair Strategies

The `RepairAntennas` class in GlobalRouter implements two repair strategies:

#### 1. Diode Insertion

Diodes are inserted next to violating gates to provide discharge paths:

1. **Placement**: Diode placed near gate based on violation layer direction (vertical/horizontal)
2. **Legalization**: Detailed placer legalizes diode positions
3. **Connection**: Diode iterm connected to net
4. **Re-routing**: Net marked dirty for re-routing

**Sources**: [src/grt/src/RepairAntennas.cpp:145-237](), [src/grt/src/RepairAntennas.cpp:246-295]()

#### 2. Jumper Insertion

Jumpers break long wires by routing to higher metal layers:

1. **Segment Analysis**: Find longest wire segments causing violations
2. **Layer Jump**: Create routing jumper to upper layer
3. **Reconnection**: Route back down to continue connection
4. **Violation Reduction**: Higher layers have larger area limits

**Sources**: [src/grt/src/RepairAntennas.cpp:367-894](), [src/grt/src/RepairAntennas.h:47-206]()

---

## Integration with Core Services

### OpenDB Integration

All optimizations read from and write to the OpenDB database:

- **dbInst**: Instance transformations (resize, swap master)
- **dbNet**: Net modifications (buffer insertion, wire updates)
- **dbITerm**: Terminal connections
- **Placement Status**: Track fixed/placed/firm instances

**Sources**: [src/rsz/include/rsz/Resizer.hh:186-192](), [src/rsz/src/Resizer.cc:115-154]()

### Static Timing Analysis Integration

Timing drives all optimization decisions:

- **Slack Queries**: `sta_->slack(vertex, max_)` for setup, `min_` for hold
- **Path Expansion**: `PathExpanded` to analyze critical paths
- **Incremental Timing**: `sta_->findRequireds()` after modifications
- **Delay Calculation**: `arc_delay_calc_->gateDelay()` for gate delays

**Sources**: [src/rsz/src/RepairSetup.cc:349-382](), [src/rsz/src/RepairHold.cc:78-82]()

### Parasitic Estimation

Wire parasitics are estimated using `EstimateParasitics`:

- **Wire RC**: `wireSignalRC(corner, wire_res, wire_cap)`
- **Steiner Trees**: `makeSteinerTree(net, exclude_pins)` for routing topology
- **Incremental Updates**: `IncrementalParasiticsGuard` for batch updates
- **Elmore Delay**: RC tree traversal for delay estimation

**Sources**: [src/rsz/src/RepairDesign.cc:94-136](), [src/rsz/src/Rebuffer.cc:256-267]()

### Detailed Placer Integration

The detailed placer (`Opendp`) is used for legalization:

- **Post-buffer Legalization**: After buffer insertion, placer fixes overlaps
- **Diode Placement**: Antenna repair uses placer for diode legalization
- **Placement Status**: Firm status prevents placer from moving critical cells

**Sources**: [src/grt/src/RepairAntennas.cpp:240-244](), [src/rsz/src/Resizer.cc:125]()

### GlobalRouter Integration

Routing information is used for optimization:

- **Wire Length Estimation**: For max wire length violations
- **Antenna Guides**: Routing guides used for antenna checking
- **Dirty Nets**: Modified nets marked for re-routing

**Sources**: [src/rsz/src/Resizer.cc:119-131](), [src/grt/src/RepairAntennas.cpp:76-93]()

---

## API and TCL Commands

### Main TCL Commands

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `repair_design` | Fix DRC violations | `-max_wire_length`, `-slew_margin`, `-cap_margin` |
| `repair_timing -setup` | Fix setup violations | `-setup_margin`, `-repair_tns`, `-sequence` |
| `repair_timing -hold` | Fix hold violations | `-hold_margin`, `-max_buffer_percent` |
| `recover_power` | Reduce power | `-recover_power_percent` |
| `check_antennas` | Check antenna violations | `-verbose` |
| `repair_antennas` | Fix antenna violations | Diode master cell |

**Sources**: [src/rsz/src/Resizer.tcl:1-572](), [src/ant/src/AntennaChecker.tcl:1-65]()

### C++ API Entry Points

Key methods in `Resizer` class:

```cpp
// Design rule repair
void repairDesign(double max_wire_length, double slew_margin, 
                  double cap_margin, double buffer_gain, 
                  bool match_cell_footprint, bool verbose);

// Setup timing repair  
bool repairSetup(double setup_margin, double repair_tns_end_percent,
                 int max_passes, int max_iterations, 
                 int max_repairs_per_pass, bool match_cell_footprint,
                 bool verbose, const std::vector<MoveType>& sequence,
                 bool skip_pin_swap, bool skip_gate_cloning, ...);

// Hold timing repair
bool repairHold(double setup_margin, double hold_margin,
                bool allow_setup_violations, 
                float max_buffer_percent, int max_passes, 
                int max_iterations, bool match_cell_footprint,
                bool verbose);

// Power recovery
bool recoverPower(float recover_power_percent, 
                  bool match_cell_footprint, bool verbose);
```

**Sources**: [src/rsz/include/rsz/Resizer.hh:317-364](), [src/rsz/include/rsz/Resizer.hh:397-422]()

---

# Page: Resizer and Gate Sizing

# Resizer and Gate Sizing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rsz/README.md](src/rsz/README.md)
- [src/rsz/include/rsz/Resizer.hh](src/rsz/include/rsz/Resizer.hh)
- [src/rsz/src/BufferedNet.cc](src/rsz/src/BufferedNet.cc)
- [src/rsz/src/BufferedNet.hh](src/rsz/src/BufferedNet.hh)
- [src/rsz/src/Rebuffer.cc](src/rsz/src/Rebuffer.cc)
- [src/rsz/src/Rebuffer.hh](src/rsz/src/Rebuffer.hh)
- [src/rsz/src/RecoverPower.cc](src/rsz/src/RecoverPower.cc)
- [src/rsz/src/RecoverPower.hh](src/rsz/src/RecoverPower.hh)
- [src/rsz/src/RepairDesign.cc](src/rsz/src/RepairDesign.cc)
- [src/rsz/src/RepairDesign.hh](src/rsz/src/RepairDesign.hh)
- [src/rsz/src/RepairHold.cc](src/rsz/src/RepairHold.cc)
- [src/rsz/src/RepairHold.hh](src/rsz/src/RepairHold.hh)
- [src/rsz/src/RepairSetup.cc](src/rsz/src/RepairSetup.cc)
- [src/rsz/src/RepairSetup.hh](src/rsz/src/RepairSetup.hh)
- [src/rsz/src/Resizer.cc](src/rsz/src/Resizer.cc)
- [src/rsz/src/Resizer.i](src/rsz/src/Resizer.i)
- [src/rsz/src/Resizer.tcl](src/rsz/src/Resizer.tcl)

</details>



The Resizer is OpenROAD's gate sizing and buffering engine responsible for fixing design rule violations (DRV) and optimizing timing. It performs three primary functions: (1) repairing design violations including max slew, max capacitance, max fanout, and long wires via `repair_design`, (2) fixing setup and hold timing violations via `repair_timing`, and (3) recovering power by downsizing gates with positive slack via `recover_power`. The Resizer operates on a placed or partially-placed design and relies on parasitic estimation or extraction for accurate timing analysis.

For information about other optimization stages, see Clock Tree Synthesis [4.3](#4.3), Global Placement [4.2.1](#4.2.1), and Detailed Placement [4.2.2](#4.2.2).

## Architecture and Core Components

The Resizer system is organized around a central `Resizer` class that coordinates multiple specialized repair engines. Each repair engine implements specific optimization algorithms targeting different design objectives.

```mermaid
graph TB
    subgraph "Resizer Core"
        RESIZER[Resizer<br/>rsz::Resizer<br/>Main orchestrator]
    end
    
    subgraph "Repair Engines"
        REPAIR_DESIGN[RepairDesign<br/>rsz::RepairDesign<br/>DRV fixing]
        REPAIR_SETUP[RepairSetup<br/>rsz::RepairSetup<br/>Setup timing]
        REPAIR_HOLD[RepairHold<br/>rsz::RepairHold<br/>Hold timing]
        RECOVER_POWER[RecoverPower<br/>rsz::RecoverPower<br/>Power recovery]
        REBUFFER[Rebuffer<br/>rsz::Rebuffer<br/>Full rebuffering]
    end
    
    subgraph "Optimization Moves"
        BUFFER_MOVE[BufferMove<br/>Insert buffers]
        SIZE_UP[SizeUpMove<br/>Upsize gates]
        SIZE_DOWN[SizeDownMove<br/>Downsize gates]
        CLONE_MOVE[CloneMove<br/>Clone drivers]
        SWAP_PINS[SwapPinsMove<br/>Swap equivalent pins]
        UNBUFFER[UnbufferMove<br/>Remove buffers]
        VT_SWAP[VTSwapSpeedMove<br/>VT swapping]
        SPLIT_LOAD[SplitLoadMove<br/>Split high fanout]
    end
    
    subgraph "Data Layer"
        ODB[("OpenDB<br/>odb::dbDatabase<br/>Physical design")]
        STA[("OpenSTA<br/>sta::dbSta<br/>Timing analysis")]
        DBNET[dbNetwork<br/>ODB-STA adapter]
    end
    
    subgraph "Supporting Services"
        STT[SteinerTreeBuilder<br/>stt::SteinerTreeBuilder<br/>Wirelength estimation]
        EST[EstimateParasitics<br/>est::EstimateParasitics<br/>RC estimation]
        OPENDP[Opendp<br/>dpl::Opendp<br/>Legalization]
        GRT[GlobalRouter<br/>grt::GlobalRouter<br/>Routing info]
    end
    
    RESIZER --> REPAIR_DESIGN
    RESIZER --> REPAIR_SETUP
    RESIZER --> REPAIR_HOLD
    RESIZER --> RECOVER_POWER
    RESIZER --> REBUFFER
    
    REPAIR_DESIGN --> BUFFER_MOVE
    REPAIR_DESIGN --> SIZE_UP
    
    REPAIR_SETUP --> BUFFER_MOVE
    REPAIR_SETUP --> SIZE_UP
    REPAIR_SETUP --> SIZE_DOWN
    REPAIR_SETUP --> CLONE_MOVE
    REPAIR_SETUP --> SWAP_PINS
    REPAIR_SETUP --> UNBUFFER
    REPAIR_SETUP --> VT_SWAP
    REPAIR_SETUP --> SPLIT_LOAD
    
    REPAIR_HOLD --> BUFFER_MOVE
    RECOVER_POWER --> SIZE_DOWN
    
    RESIZER --> ODB
    RESIZER --> STA
    RESIZER --> DBNET
    RESIZER --> STT
    RESIZER --> EST
    RESIZER --> OPENDP
    RESIZER --> GRT
    
    ODB <--> DBNET
    STA <--> DBNET
    
    style RESIZER fill:#e1f5ff,stroke:#333,stroke-width:4px
    style ODB fill:#fff4e1,stroke:#333,stroke-width:3px
    style STA fill:#ffe1f5,stroke:#333,stroke-width:3px
```

**Resizer Architecture**: The central `Resizer` class coordinates specialized repair engines, each implementing different optimization strategies. All engines share access to OpenDB for physical design data and OpenSTA for timing analysis.

Sources: [src/rsz/include/rsz/Resizer.hh:1-851](), [src/rsz/src/Resizer.cc:146-185]()

### Core Classes and Responsibilities

| Class | File | Purpose |
|-------|------|---------|
| `Resizer` | [src/rsz/include/rsz/Resizer.hh:222-851]() | Main orchestrator, manages buffer/gate libraries, coordinates all repair operations |
| `RepairDesign` | [src/rsz/src/RepairDesign.hh:52-223]() | Fixes max slew, max cap, max fanout, long wire violations |
| `RepairSetup` | [src/rsz/src/RepairSetup.hh:90-172]() | Repairs setup timing violations using multiple optimization moves |
| `RepairHold` | [src/rsz/src/RepairHold.hh:39-124]() | Inserts delay buffers to fix hold timing violations |
| `RecoverPower` | [src/rsz/src/RecoverPower.hh:48-129]() | Downsizes gates on non-critical paths to reduce power |
| `Rebuffer` | [src/rsz/src/Rebuffer.hh:45-188]() | Full net rebuffering using dynamic programming |
| `BufferedNet` | [src/rsz/src/BufferedNet.hh:122-274]() | Tree representation for buffering algorithms |

Sources: [src/rsz/include/rsz/Resizer.hh:222-232](), [src/rsz/src/RepairDesign.hh:52](), [src/rsz/src/RepairSetup.hh:90](), [src/rsz/src/RepairHold.hh:39](), [src/rsz/src/RecoverPower.hh:48](), [src/rsz/src/Rebuffer.hh:45]()

## Main Operations

The Resizer provides four main user-facing operations, each addressing different design optimization goals. These operations are typically invoked in sequence during the physical design flow.

### repair_design

The `repair_design` command fixes design rule violations including max slew, max capacitance, max fanout, and excessive wire length. It operates in two phases: an optional early sizing round that uses aggressive buffering and gate sizing, followed by a DRV repair pass that fixes violations from outputs to inputs.

```mermaid
graph TB
    START[repair_design<br/>invoked]
    INIT[Initialize<br/>RepairDesign::init]
    EARLY{Pre-placement<br/>sizing enabled?}
    EARLY_SIZE[Early Sizing Round<br/>performEarlySizingRound]
    ANNOTATE[Annotate slews<br/>on load pins]
    ITERATE[Iterate drivers<br/>level order reverse]
    CHECK_DRV[Check DRV violations<br/>repairDriver]
    SLEW{Max slew<br/>violation?}
    CAP{Max cap<br/>violation?}
    FANOUT{Max fanout<br/>violation?}
    LENGTH{Wire length<br/>violation?}
    RESIZE[Resize driver<br/>resizeToTargetSlew]
    BUFFER_NET[Buffer net<br/>repairNet]
    BUFFER_INSERT[Insert buffers<br/>makeBufferedNet]
    UPDATE[Update parasitics<br/>estimate_parasitics]
    DONE[Done]
    
    START --> INIT
    INIT --> EARLY
    EARLY -->|Yes| EARLY_SIZE
    EARLY -->|No| ANNOTATE
    EARLY_SIZE --> ANNOTATE
    ANNOTATE --> ITERATE
    ITERATE --> CHECK_DRV
    CHECK_DRV --> SLEW
    SLEW -->|Yes| RESIZE
    SLEW -->|No| CAP
    CAP -->|Yes| BUFFER_NET
    CAP -->|No| FANOUT
    FANOUT -->|Yes| BUFFER_NET
    FANOUT -->|No| LENGTH
    LENGTH -->|Yes| BUFFER_NET
    LENGTH -->|No| ITERATE
    RESIZE --> UPDATE
    BUFFER_NET --> BUFFER_INSERT
    BUFFER_INSERT --> UPDATE
    UPDATE --> ITERATE
    ITERATE -->|All done| DONE
```

**repair_design Flow**: The algorithm processes drivers in reverse level order, checking for DRV violations at each driver and applying resizing or buffering as needed.

The early sizing round performs gain-based buffering where fanout exceeds limits and resizes gates to normalize slews:

```mermaid
graph LR
    DRIVER[Driver pin]
    MEASURE[Measure fanout<br/>and load cap]
    GAIN{Fanout ><br/>max_fanout or<br/>cap > gain*cin?}
    GROUP[Group loads<br/>by required time]
    SELECT_BUF[Select buffer size<br/>for each group]
    INSERT_BUFS[Insert buffers]
    RESIZE_DRV[Resize driver<br/>to cap ratio]
    DONE[Done]
    
    DRIVER --> MEASURE
    MEASURE --> GAIN
    GAIN -->|Yes| GROUP
    GAIN -->|No| RESIZE_DRV
    GROUP --> SELECT_BUF
    SELECT_BUF --> INSERT_BUFS
    INSERT_BUFS --> RESIZE_DRV
    RESIZE_DRV --> DONE
```

**Early Sizing Flow**: Gain buffering reduces fanout and load capacitance, while cap-ratio resizing normalizes driver slews.

Key implementation details:
- Buffer sizes are pre-filtered using `findFastBuffers()` to select a subset of library buffers that are Pareto-optimal for delay vs. area [src/rsz/src/Resizer.cc:678-731]()
- Wire RC factors are computed from library slew thresholds to estimate slew from RC delay [src/rsz/src/RepairDesign.cc:100-143]()
- Buffering uses Steiner tree estimation to determine buffer locations [src/rsz/src/RepairDesign.cc:656-875]()

Sources: [src/rsz/src/RepairDesign.cc:145-439](), [src/rsz/src/RepairDesign.cc:177-288](), [src/rsz/src/Resizer.cc:678-731]()

### repair_timing

The `repair_timing` command optimizes setup and hold timing. Setup repair iterates through violating endpoints in slack order, applying a sequence of optimization moves to each critical path. Hold repair inserts delay buffers on paths with hold violations.

```mermaid
graph TB
    START[repair_timing<br/>invoked]
    SETUP{-setup<br/>flag?}
    HOLD{-hold<br/>flag?}
    POWER{-recover_power<br/>specified?}
    
    SETUP_REPAIR[RepairSetup::repairSetup]
    SORT_ENDS[Sort endpoints<br/>by slack]
    SELECT_ENDS[Select worst<br/>repair_tns percent]
    ITER_END[For each endpoint]
    ITER_PASS[For each pass<br/>max_passes]
    
    GET_PATH[Get worst slack path<br/>sta_->vertexWorstSlackPath]
    EXPAND[Expand path<br/>PathExpanded]
    APPLY_MOVES[Apply move sequence<br/>repairPath]
    
    EVAL_SLACK[Evaluate new slack]
    BETTER{Slack<br/>improved?}
    CHECKPOINT[Save checkpoint<br/>journalEnd]
    RESTORE[Restore checkpoint<br/>journalRestore]
    
    HOLD_REPAIR[RepairHold::repairHold]
    FIND_BUFFER[Find hold buffer<br/>findHoldBuffer]
    ITER_HOLD[For each hold path]
    INSERT_DELAY[Insert delay buffers<br/>makeDelayBuffer]
    
    POWER_RECOVER[RecoverPower::recoverPower]
    
    START --> SETUP
    START --> HOLD
    START --> POWER
    
    SETUP -->|Yes| SETUP_REPAIR
    POWER -->|Yes| POWER_RECOVER
    HOLD -->|Yes| HOLD_REPAIR
    
    SETUP_REPAIR --> SORT_ENDS
    SORT_ENDS --> SELECT_ENDS
    SELECT_ENDS --> ITER_END
    ITER_END --> ITER_PASS
    ITER_PASS --> GET_PATH
    GET_PATH --> EXPAND
    EXPAND --> APPLY_MOVES
    APPLY_MOVES --> EVAL_SLACK
    EVAL_SLACK --> BETTER
    BETTER -->|Yes| CHECKPOINT
    BETTER -->|No| RESTORE
    CHECKPOINT --> ITER_PASS
    RESTORE --> ITER_PASS
    
    HOLD_REPAIR --> FIND_BUFFER
    FIND_BUFFER --> ITER_HOLD
    ITER_HOLD --> INSERT_DELAY
```

**repair_timing Flow**: Setup repair processes endpoints in slack order, applying optimization moves iteratively. Hold repair inserts delay buffers on violating paths.

The setup repair move sequence is configurable via the `-sequence` parameter or defaults to:
1. `UnbufferMove` - Remove unnecessary buffers
2. `VTSwapSpeedMove` - Swap to faster VT (if multiple VTs available)
3. `SizeUpMove` - Upsize gates
4. `SwapPinsMove` - Swap equivalent pins
5. `BufferMove` - Insert buffers
6. `CloneMove` - Clone high-fanout drivers
7. `SplitLoadMove` - Split loads with buffers

Each move type evaluates potential transformations and applies those that improve slack:

```mermaid
graph LR
    PATH[Critical path]
    ITER[Iterate path pins<br/>reverse order]
    PIN[Current pin]
    
    UNBUF{Can remove<br/>buffer?}
    VTSWAP{Can swap<br/>VT?}
    SIZEUP{Can upsize<br/>gate?}
    SWAP{Can swap<br/>pins?}
    BUFFER{Can insert<br/>buffer?}
    CLONE{Can clone<br/>driver?}
    SPLIT{High fanout<br/>to split?}
    
    APPLY[Apply best move]
    EVAL[Evaluate slack<br/>improvement]
    NEXT[Next pin]
    
    PATH --> ITER
    ITER --> PIN
    PIN --> UNBUF
    UNBUF -->|Try| VTSWAP
    VTSWAP -->|Try| SIZEUP
    SIZEUP -->|Try| SWAP
    SWAP -->|Try| BUFFER
    BUFFER -->|Try| CLONE
    CLONE -->|Try| SPLIT
    SPLIT --> APPLY
    APPLY --> EVAL
    EVAL --> NEXT
    NEXT --> ITER
```

**Move Sequence Evaluation**: Each move type is evaluated at each path pin, and the best improvement is applied.

Sources: [src/rsz/src/RepairSetup.cc:88-574](), [src/rsz/src/RepairSetup.cc:113-194](), [src/rsz/src/RepairHold.cc:67-109]()

### Optimization Move Types

Each optimization move is implemented as a class deriving from `BaseMove`, providing a consistent interface for evaluation and application. The move system supports journaling for backtracking when moves worsen timing.

| Move Type | Implementation | Purpose |
|-----------|---------------|---------|
| `BufferMove` | [src/rsz/src/BufferMove.cc]() | Insert buffers to reduce load, split fanout, or reduce wire delay |
| `SizeUpMove` | [src/rsz/src/SizeUpMove.cc]() | Increase gate drive strength to improve timing |
| `SizeDownMove` | [src/rsz/src/SizeDownMove.cc]() | Decrease gate size to save power/area |
| `CloneMove` | [src/rsz/src/CloneMove.cc]() | Duplicate high-fanout drivers to reduce load per driver |
| `SwapPinsMove` | [src/rsz/src/SwapPinsMove.cc]() | Swap equivalent input pins to balance input slews |
| `UnbufferMove` | [src/rsz/src/UnbufferMove.cc]() | Remove buffers that don't improve timing |
| `VTSwapSpeedMove` | [src/rsz/src/VTSwapMove.cc]() | Swap cell VT for speed vs. leakage tradeoff |
| `SplitLoadMove` | [src/rsz/src/SplitLoadMove.cc]() | Insert buffer to split high-fanout loads |
| `SizeUpMatchMove` | [src/rsz/src/SizeUpMove.cc]() | Upsize to match drive vs. previous stage |

Sources: [src/rsz/include/rsz/Resizer.hh:134-146](), [src/rsz/src/RepairSetup.cc:113-194]()

### recover_power

The `recover_power` command downsizes gates on non-critical paths to reduce leakage power. It processes endpoints with positive slack in decreasing slack order, attempting to downsize gates along each path while maintaining timing closure.

```mermaid
graph TB
    START[recover_power<br/>invoked]
    INIT[RecoverPower::init]
    COLLECT[Collect endpoints<br/>with slack > margin]
    SORT[Sort by slack<br/>descending]
    SELECT[Select top<br/>recover_power_percent]
    ITER[For each endpoint]
    JOURNAL_BEGIN[Begin journal<br/>checkpoint]
    GET_PATH[Get path to endpoint]
    EXPAND[Expand path]
    ITER_PIN[For each pin on path]
    TRY_DOWN[Try downsize<br/>downsizeDrvr]
    EVAL{Slack still<br/>positive?}
    KEEP[Keep changes<br/>journalEnd]
    REVERT[Revert changes<br/>journalRestore]
    NEXT_END[Next endpoint]
    DONE[Done]
    
    START --> INIT
    INIT --> COLLECT
    COLLECT --> SORT
    SORT --> SELECT
    SELECT --> ITER
    ITER --> JOURNAL_BEGIN
    JOURNAL_BEGIN --> GET_PATH
    GET_PATH --> EXPAND
    EXPAND --> ITER_PIN
    ITER_PIN --> TRY_DOWN
    TRY_DOWN --> EVAL
    EVAL -->|Yes| KEEP
    EVAL -->|No| REVERT
    KEEP --> ITER_PIN
    REVERT --> NEXT_END
    ITER_PIN -->|More pins| ITER_PIN
    ITER_PIN -->|Done| NEXT_END
    NEXT_END --> ITER
    ITER -->|Done| DONE
```

**recover_power Flow**: Power recovery downsizes gates on paths with positive slack, using journaling to revert changes that violate timing.

Sources: [src/rsz/src/RecoverPower.cc:60-293]()

## Gate Sizing and Buffer Selection

The Resizer maintains curated lists of library cells suitable for sizing and buffering. These lists are filtered to remove cells that are Pareto-dominated or unlikely to be useful.

### Buffer Library Management

The buffer selection process filters the full library to identify a small set of fast buffers:

```mermaid
graph TB
    START[findBuffers]
    ALL_BUFS[Get all library buffers<br/>getBufferList]
    FILTER_FP{Multiple<br/>footprints?}
    SELECT_FP[Select dominant footprint<br/>ratio > 0.5]
    FILTER_VT{Multiple<br/>VT types?}
    SELECT_VT[Select 2nd leakiest VT<br/>sorted_vt_categories]
    FILTER_SITE{Multiple<br/>sites?}
    SELECT_SITES[Select 2 dominant sites]
    
    BUCKETS[Divide into 5 buckets<br/>by drive resistance]
    SELECT_BEST[Select 2 best per bucket<br/>min drive_res * input_cap]
    MATCH_SITE[Match site requirements]
    
    FINAL[Final buffer list<br/>buffer_cells_]
    
    FAST_FILTER[findFastBuffers<br/>Pareto filter]
    COMPARE[Compare buffer pairs<br/>bufferSizeOutmatched]
    TEST_LOADS[Test at cap load points]
    ELIMINATE[Eliminate dominated buffers]
    FAST_LIST[Fast buffer list<br/>buffer_fast_sizes_]
    
    START --> ALL_BUFS
    ALL_BUFS --> FILTER_FP
    FILTER_FP -->|Yes| SELECT_FP
    FILTER_FP -->|No| FILTER_VT
    SELECT_FP --> FILTER_VT
    FILTER_VT -->|Yes| SELECT_VT
    FILTER_VT -->|No| FILTER_SITE
    SELECT_VT --> FILTER_SITE
    FILTER_SITE -->|Yes| SELECT_SITES
    FILTER_SITE -->|No| BUCKETS
    SELECT_SITES --> BUCKETS
    BUCKETS --> SELECT_BEST
    SELECT_BEST --> MATCH_SITE
    MATCH_SITE --> FINAL
    
    FINAL -.-> FAST_FILTER
    FAST_FILTER --> COMPARE
    COMPARE --> TEST_LOADS
    TEST_LOADS --> ELIMINATE
    ELIMINATE --> FAST_LIST
```

**Buffer Selection Process**: Buffers are filtered by footprint, VT, and site, then bucketed by drive strength. Fast buffers are further Pareto-filtered for timing vs. area.

The `findBuffers()` method implements the main filtering logic:
- Analyzes library cells to identify dominant footprints, VT types, and sites [src/rsz/src/Resizer.cc:786-848]()
- Divides buffers into 5 drive strength buckets and selects 2 best per bucket [src/rsz/src/Resizer.cc:882-947]()
- Typical result: ~10 buffers from potentially hundreds in the library

The `findFastBuffers()` method performs Pareto filtering:
- Compares each buffer pair across multiple capacitive load points [src/rsz/src/Resizer.cc:620-676]()
- Eliminates buffers that are strictly dominated (slower at all loads) [src/rsz/src/Resizer.cc:696-723]()
- Accounts for input cap penalty when comparing buffers

Sources: [src/rsz/src/Resizer.cc:786-965](), [src/rsz/src/Resizer.cc:620-731]()

### Gate Sizing Algorithms

Gate sizing uses two primary approaches: target slew sizing and cap ratio sizing.

**Target Slew Sizing** (`resizeToTargetSlew`): Used during `repair_design` DRV fixing, this algorithm resizes a gate to achieve a target output slew. The target slew is computed from the buffer library and represents the slew that a buffer would achieve when driving a load equal to 10× its input capacitance [src/rsz/src/Resizer.cc:1-78]().

**Cap Ratio Sizing** (`resizeToCapRatio`): Used during early sizing, this algorithm sizes a gate based on the ratio of load capacitance to input capacitance. The default ratio is 4.0 for gates and 9.0 for buffers [src/rsz/include/rsz/Resizer.hh:806-809]().

Both algorithms use `getSwappableCells()` to find alternative cell sizes:

```mermaid
graph TB
    CURRENT[Current cell]
    CACHE{In cache?}
    RETURN_CACHE[Return cached list]
    
    ANALYZE[Analyze cell properties<br/>VT, site, footprint]
    ITERATE[Iterate library cells]
    CHECK{Same function<br/>and allowed?}
    
    VT{Keep VT?}
    MATCH_VT{VT matches?}
    SITE{Keep site?}
    MATCH_SITE{Site matches?}
    FP{Match footprint?}
    MATCH_FP{Footprint matches?}
    
    AREA{Area within<br/>limits?}
    LEAK{Leakage within<br/>limits?}
    
    ADD[Add to candidate list]
    SORT[Sort by drive resistance<br/>descending]
    CACHE_RESULT[Cache result]
    RETURN[Return list]
    
    CURRENT --> CACHE
    CACHE -->|Yes| RETURN_CACHE
    CACHE -->|No| ANALYZE
    ANALYZE --> ITERATE
    ITERATE --> CHECK
    CHECK -->|Yes| VT
    CHECK -->|No| ITERATE
    VT -->|Yes| MATCH_VT
    VT -->|No| SITE
    MATCH_VT -->|Yes| SITE
    MATCH_VT -->|No| ITERATE
    SITE -->|Yes| MATCH_SITE
    SITE -->|No| FP
    MATCH_SITE -->|Yes| FP
    MATCH_SITE -->|No| ITERATE
    FP -->|Yes| MATCH_FP
    FP -->|No| AREA
    MATCH_FP -->|Yes| AREA
    MATCH_FP -->|No| ITERATE
    AREA -->|Yes| LEAK
    AREA -->|No| ITERATE
    LEAK -->|Yes| ADD
    LEAK -->|No| ITERATE
    ADD --> ITERATE
    ITERATE -->|Done| SORT
    SORT --> CACHE_RESULT
    CACHE_RESULT --> RETURN
```

**Swappable Cell Selection**: The algorithm filters library cells by function, VT, site, footprint, area, and leakage constraints, caching results for reuse.

Sizing constraints:
- `sizing_area_limit_` - default 4.0×, limits single move area increase [src/rsz/include/rsz/Resizer.hh:797-798]()
- `sizing_leakage_limit_` - default 4.0×, limits single move leakage increase [src/rsz/include/rsz/Resizer.hh:798-799]()
- `sizing_keep_site_` - when true, requires same site (row height) [src/rsz/include/rsz/Resizer.hh:801]()
- `sizing_keep_vt_` - when true, requires same VT type [src/rsz/include/rsz/Resizer.hh:802]()

Sources: [src/rsz/src/Resizer.cc:1-78](), [src/rsz/include/rsz/Resizer.hh:797-809]()

## Buffering Algorithms

The Resizer implements several buffering strategies depending on the context and optimization goal.

### Net Buffering for DRV Repair

During `repair_design`, nets requiring buffering are processed using `makeBufferedNet()`, which creates a `BufferedNet` tree structure representing the routing topology with potential buffer insertion points:

```mermaid
graph TB
    NET[Net requiring buffering]
    MODE{Use global<br/>routing?}
    GROUTE[makeBufferedNetGroute<br/>Use GR guides]
    STEINER[makeBufferedNetSteiner<br/>Build Steiner tree]
    
    TREE[BufferedNet tree<br/>wire/via/junction/load]
    EVAL[Evaluate buffering<br/>repairNet]
    
    RECURSE[Recursively process tree]
    JUNCTION{Node type?}
    LOAD[Load pin<br/>return cap/fanout]
    WIRE[Wire segment<br/>add RC delay]
    VIA[Layer transition<br/>add via RC]
    JUNC[Junction point<br/>merge branches]
    
    CHECK_SLEW{Load slew<br/>violation?}
    CHECK_LENGTH{Wire too<br/>long?}
    INSERT_BUF[Insert buffer<br/>split wire]
    
    DONE[Commit changes]
    
    NET --> MODE
    MODE -->|GR available| GROUTE
    MODE -->|No GR| STEINER
    GROUTE --> TREE
    STEINER --> TREE
    TREE --> EVAL
    EVAL --> RECURSE
    RECURSE --> JUNCTION
    JUNCTION -->|Load| LOAD
    JUNCTION -->|Wire| WIRE
    JUNCTION -->|Via| VIA
    JUNCTION -->|Junction| JUNC
    WIRE --> CHECK_SLEW
    CHECK_SLEW -->|Yes| INSERT_BUF
    CHECK_SLEW -->|No| CHECK_LENGTH
    CHECK_LENGTH -->|Yes| INSERT_BUF
    CHECK_LENGTH -->|No| RECURSE
    INSERT_BUF --> RECURSE
    LOAD --> DONE
    VIA --> RECURSE
    JUNC --> RECURSE
```

**Buffering Tree Construction**: Nets are represented as trees with wire, via, junction, and load nodes. Buffers are inserted where slew or length violations occur.

The `BufferedNet` class hierarchy:

| Type | Purpose | Fields |
|------|---------|--------|
| `load` | Sink load pin | `load_pin_`, `cap_`, `fanout_`, `max_load_slew_` |
| `wire` | Wire segment with RC | `length_`, `layer_`, `ref_` (downstream) |
| `via` | Layer transition | `from_layer_`, `to_layer_`, `ref_` |
| `junction` | Steiner point | `ref_`, `ref2_` (two branches) |
| `buffer` | Inserted buffer | `buffer_cell_`, `ref_` (downstream) |

Sources: [src/rsz/src/BufferedNet.hh:109-274](), [src/rsz/src/BufferedNet.cc:1-1052](), [src/rsz/src/RepairDesign.cc:879-1399]()

### Full Net Rebuffering

The `Rebuffer` class implements a more sophisticated buffering algorithm that performs full net rebuffering using dynamic programming. This is used during `repair_timing` via the `BufferMove` when more aggressive optimization is needed.

The algorithm:
1. Strips existing buffers from the net using `stripTreeBuffers()` [src/rsz/src/Rebuffer.cc:161-199]()
2. Rebuilds Steiner tree using `resteiner()` [src/rsz/src/Rebuffer.cc:201-233]()
3. Annotates load slacks on the tree [src/rsz/src/Rebuffer.cc:104-159]()
4. Performs bottom-up dynamic programming to find optimal buffering [src/rsz/src/Rebuffer.cc:430-1085]()

At each junction, the algorithm considers multiple options:
- No buffering (pass load through)
- Insert buffer of various sizes
- Multiple buffers in sequence

Sources: [src/rsz/src/Rebuffer.cc:1-1341](), [src/rsz/src/Rebuffer.hh:45-188]()

## Integration with OpenDB and OpenSTA

The Resizer operates at the intersection of physical design (OpenDB) and timing analysis (OpenSTA), requiring careful coordination between both domains.

```mermaid
graph TB
    subgraph "Resizer Operations"
        RSZ[Resizer<br/>Orchestration]
        REPAIR[Repair operations<br/>modify design]
    end
    
    subgraph "OpenDB Domain"
        BLOCK[dbBlock<br/>Physical design]
        INST[dbInst<br/>Instances]
        NET[dbNet<br/>Nets]
        ITERM[dbITerm<br/>Instance pins]
        MASTER[dbMaster<br/>Cell library]
        GEO[Geometry<br/>Placement/routing]
    end
    
    subgraph "OpenSTA Domain"
        GRAPH[Timing graph<br/>sta::Graph]
        VERTEX[Vertex<br/>Pin timing]
        EDGE[Edge<br/>Arc timing]
        LIBERTY[Liberty<br/>Cell models]
        PARASITIC[Parasitics<br/>RC networks]
        SEARCH[Search<br/>Path analysis]
    end
    
    subgraph "Adapter Layer"
        DBNET[dbNetwork<br/>Network adapter]
        OBSERVER[Observer callbacks<br/>Sync changes]
    end
    
    subgraph "Parasitic Estimation"
        EST[EstimateParasitics<br/>RC estimation]
        STEINER[SteinerTreeBuilder<br/>Wire estimation]
        GR[GlobalRouter<br/>Routing guides]
    end
    
    RSZ --> REPAIR
    REPAIR --> BLOCK
    REPAIR --> GRAPH
    
    BLOCK --> INST
    BLOCK --> NET
    INST --> ITERM
    INST --> MASTER
    INST --> GEO
    NET --> ITERM
    
    GRAPH --> VERTEX
    GRAPH --> EDGE
    VERTEX --> LIBERTY
    EDGE --> PARASITIC
    GRAPH --> SEARCH
    
    DBNET --> BLOCK
    DBNET --> GRAPH
    RSZ --> DBNET
    
    REPAIR -.->|triggers| OBSERVER
    OBSERVER -.->|updates| GRAPH
    
    RSZ --> EST
    EST --> STEINER
    EST --> GR
    EST --> PARASITIC
    
    style RSZ fill:#e1f5ff,stroke:#333,stroke-width:3px
    style DBNET fill:#e1e1ff,stroke:#333,stroke-width:3px
    style BLOCK fill:#fff4e1,stroke:#333,stroke-width:2px
    style GRAPH fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**OpenDB and OpenSTA Integration**: The Resizer modifies both physical design (OpenDB) and timing graph (OpenSTA) through the `dbNetwork` adapter and observer callbacks.

### Key Integration Points

**Design Modification Flow**:
1. Resizer identifies optimization opportunity from timing analysis (OpenSTA)
2. Modifies physical design through OpenDB API (swap master, create instance, etc.)
3. `dbNetwork` adapter propagates change to timing graph
4. Observer callbacks (`OdbCallBack`) update affected graph nodes [src/rsz/src/Resizer.cc:166-168]()
5. Incremental timing update via `estimate_parasitics_->updateParasitics()` [src/rsz/src/RepairDesign.cc:391-392]()

**Instance Replacement** (`replaceCell`):
- Swaps cell master using `db_inst->swapMaster(new_master)` [src/rsz/src/Resizer.cc:1-78]()
- Preserves placement and connectivity
- Automatically updates timing graph through observer

**Buffer Insertion** (`makeBuffer`):
- Creates new instance with `makeInstance()` [src/rsz/src/Resizer.cc:1-78]()
- Connects to net via `sta::connect()`
- Places at specified location
- Triggers parasitic re-estimation

**Journaling for Backtracking**:
- `journalBegin()` saves checkpoint before modifications [src/rsz/src/Resizer.cc:1-78]()
- `journalEnd()` commits changes
- `journalRestore()` reverts to checkpoint if timing worsens [src/rsz/src/RepairSetup.cc:327-335]()

Sources: [src/rsz/src/Resizer.cc:146-185](), [src/rsz/include/rsz/Resizer.hh:793](), [src/rsz/src/RepairSetup.cc:307-453]()

### Parasitic Estimation

The Resizer relies on parasitic estimation for accurate timing. The `EstimateParasitics` service provides RC values based on design stage:

```mermaid
graph LR
    STAGE{Parasitic<br/>source?}
    GLOBAL[Global placement<br/>estimate_parasitics -placement]
    PLACED[Placed design<br/>estimate_parasitics -placement]
    ROUTED[Routed design<br/>estimate_parasitics -global_routing]
    DETAILED[Detailed routing<br/>extract via RCX]
    
    WIRE_RC[Wire RC per unit<br/>from tech LEF]
    STEINER[Steiner tree<br/>wirelength]
    GR_GUIDES[Global routing<br/>guide lengths]
    SPEF[SPEF parasitics<br/>from extraction]
    
    UPDATE[Update parasitics<br/>incremental]
    STA_TIMING[STA timing update<br/>findDelays/findRequireds]
    
    STAGE -->|Pre-placement| GLOBAL
    STAGE -->|Post-placement| PLACED
    STAGE -->|Post-GR| ROUTED
    STAGE -->|Post-DR| DETAILED
    
    GLOBAL --> WIRE_RC
    GLOBAL --> STEINER
    PLACED --> WIRE_RC
    PLACED --> STEINER
    ROUTED --> WIRE_RC
    ROUTED --> GR_GUIDES
    DETAILED --> SPEF
    
    WIRE_RC --> UPDATE
    STEINER --> UPDATE
    GR_GUIDES --> UPDATE
    SPEF --> UPDATE
    
    UPDATE --> STA_TIMING
```

**Parasitic Estimation Flow**: Different estimation methods are used depending on design stage, from Steiner-based estimation pre-placement to extracted parasitics post-routing.

The `IncrementalParasiticsGuard` RAII wrapper ensures parasitic updates occur automatically after modifications [src/rsz/src/RepairDesign.cc:388-419]().

Sources: [src/rsz/src/RepairDesign.cc:82-98](), [src/rsz/src/RepairSetup.cc:84-86]()

## Configuration and Constraints

The Resizer respects various constraints and configuration settings that control its behavior.

### Liberty Cell Constraints

**Don't Use Cells**: Cells marked as don't-use are excluded from sizing/buffering:
- Set via `set_dont_use` Tcl command [src/rsz/src/Resizer.tcl:26-52]()
- Checked in `dontUse()` method [src/rsz/include/rsz/Resizer.hh:245]()
- Copied from Liberty `dont_use` attribute during initialization

**Don't Touch Instances/Nets**: Marked instances and nets are not modified:
- Set via `set_dont_touch` Tcl command [src/rsz/src/Resizer.tcl:54-77]()
- Stored in OpenDB properties
- Checked before all modifications

### Sizing Constraints

| Property | Default | Purpose | Storage |
|----------|---------|---------|---------|
| `limit_sizing_area` | 4.0 | Max area increase per move | `dbDoubleProperty` on block |
| `limit_sizing_leakage` | 4.0 | Max leakage increase per move | `dbDoubleProperty` on block |
| `keep_sizing_site` | false | Require same row height | `dbBoolProperty` on block |
| `keep_sizing_vt` | false | Require same VT type | `dbBoolProperty` on block |
| `early_sizing_cap_ratio` | 4.0 | Cap ratio for early sizing | `dbDoubleProperty` on block |
| `early_buffer_sizing_cap_ratio` | 9.0 | Cap ratio for buffer sizing | `dbDoubleProperty` on block |

These properties are persisted in the OpenDB database and retrieved in `initBlock()` [src/rsz/src/Resizer.cc:270-381]().

### Utilization Limits

The `-max_utilization` parameter limits total design area:
```cpp
max_area_ = max_utilization * coreArea()
```

Operations stop with an error if utilization exceeds this limit [src/rsz/src/Resizer.cc:206-209]().

Sources: [src/rsz/src/Resizer.cc:270-381](), [src/rsz/src/Resizer.tcl:1-673](), [src/rsz/include/rsz/Resizer.hh:797-809]()

## VT (Voltage Threshold) Analysis and Swapping

When the technology library contains cells with multiple VT flavors (HVT, RVT, LVT, SLVT), the Resizer can swap between them to optimize speed vs. power tradeoffs.

### VT Library Analysis

During initialization, the Resizer analyzes the library to categorize cells by VT type:

```mermaid
graph TB
    INIT[postReadLiberty]
    ITERATE[Iterate library cells]
    EXTRACT[Extract VT info<br/>cellVTType]
    
    PARSE_NAME[Parse cell name]
    HASH_NAME[Hash underscore-separated<br/>tokens except size]
    VT_INDEX[Assign VT index<br/>vt_hash_map_]
    
    COMPUTE_LEAK[Get cell leakage<br/>cellLeakage]
    ACCUM[Accumulate stats<br/>VTLeakageStats]
    
    SORT[Sort VT categories<br/>by average leakage]
    STORE[Store sorted list<br/>sorted_vt_categories]
    
    SELECT_BUFFER{Selecting<br/>buffers?}
    PICK_VT[Pick 2nd leakiest VT<br/>for buffer list]
    
    INIT --> ITERATE
    ITERATE --> EXTRACT
    EXTRACT --> PARSE_NAME
    PARSE_NAME --> HASH_NAME
    HASH_NAME --> VT_INDEX
    VT_INDEX --> COMPUTE_LEAK
    COMPUTE_LEAK --> ACCUM
    ACCUM --> ITERATE
    ITERATE -->|Done| SORT
    SORT --> STORE
    STORE --> SELECT_BUFFER
    SELECT_BUFFER --> PICK_VT
```

**VT Analysis Process**: Cell names are parsed to extract VT type, cells are categorized and sorted by leakage, enabling VT-aware optimization.

The VT extraction heuristic:
1. Tokenize cell name by underscores
2. Skip last token (size indicator like `_1`, `_2`, `_4`)
3. Hash remaining tokens to create VT identifier [src/rsz/src/Resizer.cc:1-78]()
4. Assign unique integer index to each hash
5. Track leakage statistics per VT category

Example: `BUF_X4_RVT` and `BUF_X8_RVT` both map to VT category "BUF_RVT" (index varies by library).

### VT Swapping During Optimization

The `VTSwapSpeedMove` attempts to swap cells to faster (leakier) VT types to improve timing:

```cpp
// Get VT equivalent cells (sorted by increasing leakage)
LibertyCellSeq vt_equiv = resizer_->getVTEquivCells(cell);

// Try faster VTs (more leakage)
for (auto equiv_cell : vt_equiv) {
  if (equiv_cell == cell) continue;  // skip same cell
  if (leakage(equiv_cell) <= leakage(cell)) continue;  // only faster
  // Evaluate timing improvement...
}
```

VT swapping is used in:
- `repair_timing -setup`: Main optimization sequence [src/rsz/src/RepairSetup.cc:173-174]()
- `repair_timing -skip_crit_vt_swap`: Special pass for most critical cells [src/rsz/src/RepairSetup.cc:495-511]()

Sources: [src/rsz/src/Resizer.cc:1-78](), [src/rsz/include/rsz/Resizer.hh:189-218](), [src/rsz/src/RepairSetup.cc:173-174]()

## Command Line Interface

The Resizer exposes its functionality through Tcl commands defined in [src/rsz/src/Resizer.tcl:1-673](). Key commands:

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `buffer_ports` | Buffer input/output ports | `-inputs`, `-outputs`, `-buffer_cell` |
| `remove_buffers` | Remove buffers | Optional instance list |
| `repair_design` | Fix DRV violations | `-max_wire_length`, `-slew_margin`, `-cap_margin`, `-pre_placement` |
| `repair_timing` | Fix timing violations | `-setup`, `-hold`, `-sequence`, `-repair_tns`, `-max_passes` |
| `repair_clock_nets` | Buffer clock nets | `-max_wire_length` |
| `repair_tie_fanout` | Replicate tie cells | `-separation`, `lib_port` |
| `set_dont_use` | Mark cells as don't use | `lib_cells` |
| `set_dont_touch` | Mark instances/nets as don't touch | `instances_nets` |

The SWIG interface file [src/rsz/src/Resizer.i:1-651]() provides the C++ to Tcl binding.

Sources: [src/rsz/src/Resizer.tcl:1-673](), [src/rsz/src/Resizer.i:1-651](), [src/rsz/README.md:1-573]()

---

# Page: Antenna Repair

# Antenna Repair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ant/README.md](src/ant/README.md)
- [src/ant/include/ant/AntennaChecker.hh](src/ant/include/ant/AntennaChecker.hh)
- [src/ant/include/ant/MakeAntennaChecker.hh](src/ant/include/ant/MakeAntennaChecker.hh)
- [src/ant/src/AntennaChecker.cc](src/ant/src/AntennaChecker.cc)
- [src/ant/src/AntennaChecker.i](src/ant/src/AntennaChecker.i)
- [src/ant/src/AntennaChecker.tcl](src/ant/src/AntennaChecker.tcl)
- [src/ant/src/CMakeLists.txt](src/ant/src/CMakeLists.txt)
- [src/ant/src/MakeAntennaChecker.cc](src/ant/src/MakeAntennaChecker.cc)
- [src/ant/src/PinType.hh](src/ant/src/PinType.hh)
- [src/ant/src/Polygon.cc](src/ant/src/Polygon.cc)
- [src/ant/src/Polygon.hh](src/ant/src/Polygon.hh)
- [src/ant/src/WireBuilder.cc](src/ant/src/WireBuilder.cc)
- [src/ant/src/WireBuilder.hh](src/ant/src/WireBuilder.hh)
- [src/ant/test/check_grt1.tcl](src/ant/test/check_grt1.tcl)
- [src/cts/include/cts/MakeTritoncts.h](src/cts/include/cts/MakeTritoncts.h)
- [src/cts/src/MakeTritoncts.cpp](src/cts/src/MakeTritoncts.cpp)
- [src/grt/include/grt/GRoute.h](src/grt/include/grt/GRoute.h)
- [src/grt/include/grt/GlobalRouter.h](src/grt/include/grt/GlobalRouter.h)
- [src/grt/include/grt/RoutePt.h](src/grt/include/grt/RoutePt.h)
- [src/grt/src/GlobalRouter.cpp](src/grt/src/GlobalRouter.cpp)
- [src/grt/src/GlobalRouter.i](src/grt/src/GlobalRouter.i)
- [src/grt/src/GlobalRouter.tcl](src/grt/src/GlobalRouter.tcl)
- [src/grt/src/Grid.cpp](src/grt/src/Grid.cpp)
- [src/grt/src/Grid.h](src/grt/src/Grid.h)
- [src/grt/src/Net.cpp](src/grt/src/Net.cpp)
- [src/grt/src/Net.h](src/grt/src/Net.h)
- [src/grt/src/Pin.cpp](src/grt/src/Pin.cpp)
- [src/grt/src/Pin.h](src/grt/src/Pin.h)
- [src/grt/src/RepairAntennas.cpp](src/grt/src/RepairAntennas.cpp)
- [src/grt/src/RepairAntennas.h](src/grt/src/RepairAntennas.h)
- [src/grt/src/RoutingTracks.h](src/grt/src/RoutingTracks.h)
- [src/grt/src/fastroute/include/DataType.h](src/grt/src/fastroute/include/DataType.h)
- [src/grt/src/fastroute/include/FastRoute.h](src/grt/src/fastroute/include/FastRoute.h)
- [src/grt/src/fastroute/include/Graph2D.h](src/grt/src/fastroute/include/Graph2D.h)
- [src/grt/src/fastroute/src/FastRoute.cpp](src/grt/src/fastroute/src/FastRoute.cpp)
- [src/grt/src/fastroute/src/RSMT.cpp](src/grt/src/fastroute/src/RSMT.cpp)
- [src/grt/src/fastroute/src/RipUp.cpp](src/grt/src/fastroute/src/RipUp.cpp)
- [src/grt/src/fastroute/src/graph2d.cpp](src/grt/src/fastroute/src/graph2d.cpp)
- [src/grt/src/fastroute/src/maze.cpp](src/grt/src/fastroute/src/maze.cpp)
- [src/grt/src/fastroute/src/maze3D.cpp](src/grt/src/fastroute/src/maze3D.cpp)
- [src/grt/src/fastroute/src/route.cpp](src/grt/src/fastroute/src/route.cpp)
- [src/grt/src/fastroute/src/utility.cpp](src/grt/src/fastroute/src/utility.cpp)

</details>



This document describes the antenna violation detection and repair system in OpenROAD's global router. Antenna violations occur during IC manufacturing when charge accumulates on long metal wires during plasma etching, potentially damaging gate oxide of transistors. The repair system addresses these violations by inserting protective diode cells or creating routing jumpers (layer transitions) to break up long antenna paths.

For information about global routing itself, see [4.4.1](#4.4.1). For post-routing optimization including gate sizing, see [4.5.1](#4.5.1).

## Overview

The antenna repair system operates on either global routing guides or detailed routing results. It identifies violations where the ratio of accumulated metal area to gate area exceeds technology-defined thresholds, then repairs them using two complementary strategies:

1. **Diode Insertion**: Physical diode cells are placed near violated gates to provide a discharge path for accumulated charge
2. **Jumper Insertion**: Routing segments are moved to different metal layers, breaking the antenna path into smaller segments

The repair process is iterative, checking for violations and applying fixes until no violations remain or a maximum iteration count is reached.

## System Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        GR["GlobalRouter::repairAntennas()"]
    end
    
    subgraph "Repair Controller"
        RA["RepairAntennas"]
        CHECK["checkAntennaViolations()"]
        REPAIR["repairAntennas()"]
        JUMPER["jumperInsertion()"]
    end
    
    subgraph "External Dependencies"
        ARC["ant::AntennaChecker"]
        OPENDP["dpl::Opendp"]
        ODB["odb::dbDatabase"]
    end
    
    subgraph "Routing Updates"
        INCR["IncrementalGRoute"]
        GUIDES["saveGuides()"]
    end
    
    subgraph "Violation Data"
        VIOL["AntennaViolations<br/>map<dbNet*, vector<Violation>>"]
        VDATA["Violation<br/>gates, diode_count, routing_level"]
    end
    
    GR --> RA
    RA --> CHECK
    RA --> REPAIR
    RA --> JUMPER
    
    CHECK --> ARC
    CHECK --> VIOL
    VIOL --> VDATA
    
    REPAIR --> VIOL
    REPAIR --> OPENDP
    REPAIR --> ODB
    
    JUMPER --> GUIDES
    JUMPER --> INCR
    
    style RA fill:#e1f5ff,stroke:#333,stroke-width:3px
    style ARC fill:#ffe1f5,stroke:#333,stroke-width:2px
    style OPENDP fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Diagram: Antenna Repair System Components**

The `RepairAntennas` class coordinates between the antenna checker (which detects violations), the detailed placer (which legalizes diode placement), and the global router (which updates routing after repairs).

Sources: [src/grt/src/RepairAntennas.h:88-104](), [src/grt/src/GlobalRouter.cpp:446-546]()

## Core Classes and Data Structures

### RepairAntennas Class

The `RepairAntennas` class is the central coordinator for antenna violation repair. It maintains state across repair iterations and manages the interaction between violation detection, diode insertion, and routing updates.

| Member | Type | Purpose |
|--------|------|---------|
| `antenna_checker_` | `ant::AntennaChecker*` | Interface to OpenROAD's antenna rule checker |
| `opendp_` | `dpl::Opendp*` | Detailed placer for diode legalization |
| `antenna_violations_` | `AntennaViolations` | Current set of detected violations per net |
| `diode_insts_` | `vector<dbInst*>` | List of inserted diode instances |
| `routing_source_` | `RoutingSource` | Whether violations are from GRT or DRT |
| `unique_diode_index_` | `int` | Counter for unique diode instance naming |

Sources: [src/grt/src/RepairAntennas.h:88-177](), [src/grt/src/RepairAntennas.cpp:32-55]()

### Violation Structure

Violations are represented by the `ant::Violation` structure from the antenna checker module:

```mermaid
classDiagram
    class Violation {
        +vector~dbITerm*~ gates
        +int diode_count_per_gate
        +int routing_level
        +float par_value
        +float required_area
    }
    
    class AntennaViolations {
        map~dbNet*, vector~Violation~~
    }
    
    class RepairAntennas {
        -AntennaViolations antenna_violations_
        -RoutingSource routing_source_
        +checkAntennaViolations()
        +repairAntennas()
        +jumperInsertion()
    }
    
    AntennaViolations --> Violation
    RepairAntennas --> AntennaViolations
```

**Diagram: Antenna Violation Data Structure**

Each violation identifies the affected gates (`dbITerm`), the number of diodes needed per gate, and the routing layer where the violation occurs.

Sources: [src/grt/src/RepairAntennas.h:50-59](), [src/grt/src/RepairAntennas.cpp:57-112]()

## Repair Workflow

```mermaid
sequenceDiagram
    participant User
    participant GR as GlobalRouter
    participant RA as RepairAntennas
    participant AC as AntennaChecker
    participant OP as Opendp
    participant DB as dbDatabase
    
    User->>GR: repairAntennas(diode_mterm, iterations)
    
    loop for each iteration
        GR->>RA: checkAntennaViolations(nets, diode_mterm)
        RA->>AC: makeNetWiresFromGuides(nets)
        RA->>AC: getAntennaViolations(net)
        AC-->>RA: vector<Violation>
        
        alt violations found
            alt using global routing
                RA->>RA: jumperInsertion(routes, nets_with_jumpers)
                RA->>GR: saveGuides(nets_with_jumpers)
                RA->>RA: checkAntennaViolations(nets, diode_mterm)
            end
            
            RA->>RA: repairAntennas(diode_mterm)
            
            loop for each violation
                loop for each gate
                    RA->>DB: dbInst::create(diode_master)
                    RA->>RA: setDiodeLoc(diode_inst, gate)
                    RA->>DB: diode_iterm->connect(net)
                end
            end
            
            RA->>OP: detailedPlacement()
            RA->>GR: addDirtyNet(net)
            GR->>GR: updateDirtyRoutes()
        end
    end
    
    GR-->>User: total_diodes_count
```

**Diagram: Antenna Repair Sequence Flow**

The repair process alternates between violation checking and fixing. After detecting violations, it first attempts jumper insertion (for global routing), then inserts diodes, legalizes their placement, and updates routing.

Sources: [src/grt/src/GlobalRouter.cpp:446-546](), [src/grt/src/RepairAntennas.cpp:144-236]()

## Violation Detection

### Integration with AntennaChecker

The antenna checker module (`ant::AntennaChecker`) performs the actual violation detection based on technology antenna rules. The `RepairAntennas` class coordinates the checking process:

```mermaid
graph LR
    subgraph "Preparation"
        NETS["nets_to_repair<br/>vector<dbNet*>"]
        WIRE["makeNetWiresFromGuides()"]
        RULES["initAntennaRules()"]
    end
    
    subgraph "Parallel Checking"
        LOOP["OpenMP parallel loop"]
        CHECK["getAntennaViolations(net)"]
        CALC["Calculate PAR ratios<br/>Check against thresholds"]
    end
    
    subgraph "Results"
        VIOL["antenna_violations_<br/>per net"]
        GATES["Violated gates<br/>diode counts"]
    end
    
    NETS --> WIRE
    WIRE --> RULES
    RULES --> LOOP
    LOOP --> CHECK
    CHECK --> CALC
    CALC --> VIOL
    VIOL --> GATES
    
    style CHECK fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Diagram: Antenna Violation Detection Process**

The checking is parallelized using OpenMP, with each thread processing a subset of nets. The `AntennaChecker` calculates the Peak Antenna Ratio (PAR) for each gate by accumulating wire areas along routing paths.

Sources: [src/grt/src/RepairAntennas.cpp:57-131]()

### Routing Source Handling

The repair system handles two routing sources differently:

| Routing Source | Wire Construction | Violation Re-checking | Diode Placement |
|----------------|-------------------|----------------------|-----------------|
| Global Routing | Converts guides to wires | After jumper insertion | Allows jumper insertion first |
| Detailed Routing | Uses existing wires | Each iteration | Direct diode insertion only |

When working with global routing, temporary wire shapes are created from routing guides for violation checking, then destroyed afterward. For detailed routing, existing wire geometries are used directly.

Sources: [src/grt/src/RepairAntennas.cpp:76-92]()

## Diode Insertion Strategy

### Diode Selection and Validation

Before repair begins, the system identifies or validates the diode cell to use:

```cpp
// From GlobalRouter.cpp:461-476
if (diode_mterm == nullptr) {
  diode_mterm = repair_antennas_->findDiodeMTerm();
  if (diode_mterm == nullptr) {
    logger_->warn(GRT, 246, "No diode with LEF class CORE ANTENNACELL found.");
    return 0;
  }
}
if (repair_antennas_->diffArea(diode_mterm) == 0.0) {
  logger_->error(GRT, 244, "Diode {}/{} ANTENNADIFFAREA is zero.",
                 diode_mterm->getMaster()->getConstName(),
                 diode_mterm->getConstName());
}
```

The diode must have:
- LEF class `CORE ANTENNACELL`
- Non-zero `ANTENNADIFFAREA` property

Sources: [src/grt/src/GlobalRouter.cpp:461-476](), [src/grt/src/RepairAntennas.cpp:689-728]()

### Diode Placement Algorithm

```mermaid
graph TB
    subgraph "For each violation"
        VIOL["Violation<br/>gates + diode_count"]
    end
    
    subgraph "For each gate"
        GATE["dbITerm* gate"]
        LAYER["violation_layer"]
    end
    
    subgraph "Placement Decision"
        CREATE["dbInst::create(diode_master)"]
        DIR["place_vertically =<br/>(layer.direction == VERTICAL)"]
        LOC["setDiodeLoc(diode, gate, place_vertically)"]
    end
    
    subgraph "Location Calculation"
        INST["gate->getInst()"]
        BBOX["inst->getBBox()"]
        OFF["Calculate offset based on:<br/>- layer direction<br/>- site_width<br/>- diode width"]
        POS["Place at gate ± offset"]
    end
    
    subgraph "Validation"
        ROW["diodeInRow()?"]
        CORE["In core area?"]
        MACRO["Near macro pin?"]
        STATUS["Set FIRM or PLACED"]
    end
    
    subgraph "Connection"
        CONNECT["diode_iterm->connect(net)"]
        RTREE["Add to fixed_insts R-tree"]
    end
    
    VIOL --> GATE
    GATE --> LAYER
    LAYER --> CREATE
    CREATE --> DIR
    DIR --> LOC
    LOC --> INST
    INST --> BBOX
    BBOX --> OFF
    OFF --> POS
    POS --> ROW
    ROW --> CORE
    CORE --> MACRO
    MACRO --> STATUS
    STATUS --> CONNECT
    CONNECT --> RTREE
    
    style LOC fill:#e1f5ff,stroke:#333,stroke-width:2px
    style STATUS fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Diagram: Diode Instance Placement Process**

For each violated gate, diodes are placed adjacent to the gate based on the violation layer direction. Vertical layers place diodes horizontally offset; horizontal layers place them vertically offset.

Sources: [src/grt/src/RepairAntennas.cpp:245-294]()

### Placement Location Selection

The `setDiodeLoc` function determines the diode placement location:

```cpp
// From RepairAntennas.cpp:340-431
bool RepairAntennas::setDiodeLoc(odb::dbInst* diode_inst,
                                 odb::dbITerm* gate,
                                 int site_width,
                                 bool place_vertically,
                                 r_tree& fixed_insts)
{
  // Get gate instance location and bounding box
  odb::dbInst* sink_inst = gate->getInst();
  int diode_width = diode_inst->getBBox()->getDX();
  
  // Calculate placement offset
  int offset_x = 0, offset_y = 0;
  if (place_vertically) {
    offset_y = calculateVerticalOffset(...);
  } else {
    offset_x = calculateHorizontalOffset(...);
  }
  
  // Check for overlaps with fixed instances
  // Try alternative positions if overlap detected
  // Set instance location and orientation
}
```

The algorithm attempts multiple placement positions, checking for overlaps with existing fixed instances using an R-tree spatial index.

Sources: [src/grt/src/RepairAntennas.cpp:340-431]()

### Legalization

After all diodes are inserted, they are legalized using the detailed placer:

```cpp
// From RepairAntennas.cpp:238-243
void RepairAntennas::legalizePlacedCells()
{
  opendp_->detailedPlacement(0, 0, "");
  // After legalize placement, diodes and violated insts don't need to be FIRM
  setDiodesAndGatesPlacementStatus(odb::dbPlacementStatus::PLACED);
}
```

During legalization, diodes are marked as `FIRM` to prevent them from moving far from their intended positions. Gates being repaired are also marked `FIRM` to maintain antenna fix validity.

Sources: [src/grt/src/RepairAntennas.cpp:238-243](), [src/grt/src/RepairAntennas.cpp:330-337]()

## Jumper Insertion Strategy

Jumper insertion is an alternative repair strategy available when working with global routing. It breaks antenna paths by moving routing segments to different metal layers.

### Segment Graph Construction

```mermaid
graph TB
    subgraph "Input"
        GUIDES["Routing Guides<br/>per net"]
    end
    
    subgraph "Graph Building"
        SEGS["buildSegmentGraph()"]
        NODES["SegmentNode per guide"]
        ADJ["Build adjacency:<br/>overlapping guides<br/>on adjacent layers"]
    end
    
    subgraph "Analysis"
        BFS["BFS from pins"]
        GROUPS["Connected components"]
        VIOLATE["Identify violating<br/>components"]
    end
    
    subgraph "Repair"
        SELECT["Select jumper positions"]
        UPDATE["Update route layer"]
        SPLIT["Split segments"]
    end
    
    GUIDES --> SEGS
    SEGS --> NODES
    NODES --> ADJ
    ADJ --> BFS
    BFS --> GROUPS
    GROUPS --> VIOLATE
    VIOLATE --> SELECT
    SELECT --> UPDATE
    UPDATE --> SPLIT
    
    style SELECT fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Diagram: Jumper Insertion Segment Graph**

The algorithm builds a graph where nodes are routing segments (guides) and edges connect overlapping segments on adjacent layers. Connected components represent antenna accumulation regions.

Sources: [src/grt/src/RepairAntennas.cpp:500-686]()

### Jumper Selection Algorithm

The jumper insertion process identifies where to add layer transitions:

1. **Build segment graph** from routing guides, grouping overlapping guides on the same layer
2. **Identify connected components** using BFS from pin positions
3. **Calculate accumulated areas** for each component
4. **Select jumper positions** where layer transitions will break the antenna path most effectively
5. **Update routing** to use the new layer assignment

```cpp
// From RepairAntennas.cpp:563-610
void RepairAntennas::buildSegmentGraph(
    odb::dbNet* db_net,
    LayerToSegmentNodeVector& layer_to_nodes,
    int max_routing_layer)
{
  // Create SegmentNode for each guide
  for (auto* guide : db_net->getGuides()) {
    odb::dbTechLayer* layer = guide->getLayer();
    odb::Rect rect = guide->getBox();
    SegmentNode node(node_id++, segment_id, rect);
    layer_to_nodes[layer].push_back(node);
  }
  
  // Build adjacency between overlapping segments on adjacent layers
  for (int layer = min_layer; layer <= max_layer - 1; layer++) {
    for (auto& node : layer_to_nodes[layer]) {
      for (auto& upper_node : layer_to_nodes[layer + 1]) {
        if (rectsOverlap(node.rect, upper_node.rect)) {
          node.adjs.push_back({upper_layer, upper_node.node_id});
          upper_node.adjs.push_back({layer, node.node_id});
        }
      }
    }
  }
}
```

Sources: [src/grt/src/RepairAntennas.cpp:563-610]()

### Layer Assignment Update

When a jumper position is selected, the routing is updated to use a different layer:

```cpp
// From GlobalRouter.cpp:507-522 and RepairAntennas.cpp
// Jumper insertion modifies the routing layer assignment
repair_antennas_->jumperInsertion(routes_,
                                  grid_->getTileSize(),
                                  getMaxRoutingLayer(),
                                  nets_with_jumpers);

// This updates the FastRoute internal routing data structures
grouter_->updateFastRouteGridsLayer(init_x, init_y, final_x, final_y,
                                    layer_level, new_layer_level, db_net);

// And saves new guides to the database
saveGuides(nets_with_jumpers);
```

The `updateFastRouteGridsLayer` function modifies the layer assignment in the internal routing tree structures maintained by FastRoute.

Sources: [src/grt/src/GlobalRouter.cpp:507-522](), [src/grt/src/fastroute/src/FastRoute.cpp:910-946]()

## Iterative Repair Process

### Main Repair Loop

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CheckViolations
    
    CheckViolations --> HasViolations: violations found
    CheckViolations --> Complete: no violations
    
    HasViolations --> JumperCheck: is global routing?
    JumperCheck --> InsertJumpers: yes
    JumperCheck --> InsertDiodes: no
    
    InsertJumpers --> RecheckAfterJumpers
    RecheckAfterJumpers --> InsertDiodes: still has violations
    RecheckAfterJumpers --> UpdateRouting: violations cleared
    
    InsertDiodes --> LegalizePlacement
    LegalizePlacement --> UpdateRouting
    UpdateRouting --> IncrementIteration
    
    IncrementIteration --> MaxIterations: itr < max_iterations
    IncrementIteration --> Complete: itr >= max_iterations
    
    MaxIterations --> CheckViolations
    Complete --> [*]
```

**Diagram: Iterative Antenna Repair State Machine**

The repair process continues until either all violations are resolved or the maximum iteration count is reached. Each iteration can insert jumpers (if using global routing) followed by diodes if needed.

Sources: [src/grt/src/GlobalRouter.cpp:492-542]()

### Iteration Control

The iteration logic ensures convergence and detects when repairs fail:

```cpp
// From GlobalRouter.cpp:478-542
int iterations = /* user specified or 1 for DRT */;
int itr = 0;
bool violations = true;

while (violations && itr < iterations) {
  // Check for violations
  violations = repair_antennas_->checkAntennaViolations(
      routes_, nets_to_repair, getMaxRoutingLayer(),
      diode_mterm, ratio_margin, num_threads);
  
  // Try jumper insertion for global routing
  if (!haveDetailedRoutes(nets_to_repair) 
      && repair_antennas_->hasNewViolations()) {
    repair_antennas_->jumperInsertion(...);
    // Recheck violations after jumper insertion
    violations = repair_antennas_->checkAntennaViolations(...);
  }
  
  // Insert diodes for remaining violations
  if (violations) {
    IncrementalGRoute incr_groute(this, block_);
    repair_antennas_->repairAntennas(diode_mterm);
    
    // Update routing for dirty nets
    incr_groute.updateRoutes();
    saveGuides(nets_to_repair);
  }
  
  repair_antennas_->clearViolations();
  itr++;
}
```

For detailed routing, only one iteration is performed since rerouting is expensive.

Sources: [src/grt/src/GlobalRouter.cpp:478-542]()

## Routing Integration

### Incremental Routing Update

After diode insertion, the global router updates routing for affected nets:

```mermaid
graph LR
    subgraph "Diode Insertion"
        INSERT["Insert diodes<br/>Connect to net"]
        DIRTY["addDirtyNet(net)"]
    end
    
    subgraph "Incremental Routing"
        INCR["IncrementalGRoute"]
        UPDATE["updateRoutes()"]
        REROUTE["Route dirty nets"]
    end
    
    subgraph "Guide Update"
        SAVE["saveGuides(nets)"]
        DB["Update dbNet guides"]
    end
    
    INSERT --> DIRTY
    DIRTY --> INCR
    INCR --> UPDATE
    UPDATE --> REROUTE
    REROUTE --> SAVE
    SAVE --> DB
    
    style UPDATE fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram: Incremental Routing Update After Repair**

The `IncrementalGRoute` class temporarily enables database callbacks to track changes, routes the modified nets, and updates the routing guides in the database.

Sources: [src/grt/src/GlobalRouter.cpp:525-538](), [src/grt/include/grt/GlobalRouter.h:595-608]()

### Guide Persistence

After repair, routing guides are saved to the database:

```cpp
// From GlobalRouter.cpp:513-538
saveGuides(nets_with_jumpers);  // After jumper insertion
// or
saveGuides(nets_to_repair);     // After diode insertion and rerouting
```

The guides are stored as `dbGuide` objects associated with each `dbNet`, preserving the layer assignment and bounding boxes for detailed routing.

Sources: [src/grt/src/GlobalRouter.cpp:513-538]()

## Key Algorithms and Data Structures

### R-tree Spatial Index

The repair system uses a Boost.Geometry R-tree to efficiently detect overlaps between diode placements and existing fixed instances:

```cpp
// Type definitions from RepairAntennas.h
using point = bg::model::point<int, 2, bg::cs::cartesian>;
using box = bg::model::box<point>;
using value = std::pair<box, int>;
using r_tree = bgi::rtree<value, bgi::quadratic<16>>;
```

The R-tree is populated with all fixed instances and placement blockages, enabling O(log n) overlap queries during diode placement.

Sources: [src/grt/src/RepairAntennas.h:41-42](), [src/grt/src/RepairAntennas.cpp:296-328]()

### Violation Tracking

The `antenna_violations_` map maintains the current set of violations:

| Key | Value | Purpose |
|-----|-------|---------|
| `odb::dbNet*` | `vector<ant::Violation>` | Multiple violations can exist per net on different layers |

After each repair iteration, nets with zero violations are removed from the map. The `has_new_violations_` flag tracks whether new violations appeared (indicating new nets need repair).

Sources: [src/grt/src/RepairAntennas.h:50-59](), [src/grt/src/RepairAntennas.cpp:94-107]()

### Diode Instance Management

Inserted diodes are tracked in `diode_insts_` vector for status management:

```cpp
// From RepairAntennas.cpp:282-285
diode_iterm->connect(net);
diode_insts_.push_back(diode_inst);
```

This enables batch operations like updating placement status:

```cpp
void RepairAntennas::setDiodesAndGatesPlacementStatus(
    odb::dbPlacementStatus placement_status)
{
  for (auto const& violation : antenna_violations_) {
    for (int i = 0; i < violation.second.size(); i++) {
      for (odb::dbITerm* gate : violation.second[i].gates) {
        gate->getInst()->setPlacementStatus(placement_status);
      }
    }
  }
  for (odb::dbInst* diode : diode_insts_) {
    diode->setPlacementStatus(placement_status);
  }
}
```

Sources: [src/grt/src/RepairAntennas.cpp:330-347]()

## TCL Command Interface

The antenna repair functionality is exposed through a TCL command:

```tcl
repair_antennas diode_cell \
    [-iterations iterations] \
    [-ratio_margin ratio_margin]
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `diode_cell` | string | required | Master cell name with LEF class CORE ANTENNACELL |
| `-iterations` | int | 1 | Maximum repair iterations (1 recommended for DRT) |
| `-ratio_margin` | float | 0.0 | Safety margin added to antenna ratio thresholds |

Example usage:
```tcl
# After global routing
global_route
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 3

# After detailed routing  
detailed_route
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 1
```

Sources: [src/grt/src/GlobalRouter.tcl:242-280]()

## Performance Considerations

### Parallelization

Antenna violation checking is parallelized using OpenMP:

```cpp
// From RepairAntennas.cpp:83-88
omp_set_num_threads(num_threads);
#pragma omp parallel for schedule(dynamic)
for (int i = 0; i < nets_to_repair.size(); i++) {
  odb::dbNet* db_net = nets_to_repair[i];
  checkNetViolations(db_net, diode_mterm, ratio_margin);
}
```

The dynamic schedule ensures load balancing when nets have varying complexity.

Sources: [src/grt/src/RepairAntennas.cpp:83-88]()

### Iteration Limits

For detailed routing, only one iteration is recommended:

```cpp
// From GlobalRouter.cpp:485-490
if (haveDetailedRoutes(nets_to_repair) && iterations != 1) {
  logger_->warn(GRT, 121,
      "repair_antennas should perform only one iteration when the "
      "routing source is detailed routing.");
}
```

This is because detailed rerouting is expensive and typically converges in a single pass.

Sources: [src/grt/src/GlobalRouter.cpp:485-490]()

## Error Handling and Edge Cases

### Missing or Invalid Diode Cell

The system validates the diode cell before attempting repairs:

```cpp
// From GlobalRouter.cpp and RepairAntennas.cpp
if (diode_mterm == nullptr) {
  diode_mterm = repair_antennas_->findDiodeMTerm();
  if (diode_mterm == nullptr) {
    logger_->warn(GRT, 246, "No diode with LEF class CORE ANTENNACELL found.");
    return 0;
  }
}

if (repair_antennas_->diffArea(diode_mterm) == 0.0) {
  logger_->error(GRT, 244, "Diode {}/{} ANTENNADIFFAREA is zero.",
                 diode_mterm->getMaster()->getConstName(),
                 diode_mterm->getConstName());
}
```

Sources: [src/grt/src/GlobalRouter.cpp:461-476]()

### Illegal Diode Placement

When diodes cannot be placed legally (e.g., outside core area or overlapping with fixed instances), they are marked for detailed placement legalization:

```cpp
// From RepairAntennas.cpp:266-280
if (!legally_placed) {
  illegal_diode_placement_count_++;
}

const odb::Rect& core_area = block_->getCoreArea();
odb::dbInst* sink_inst = gate->getInst();
if (core_area.contains(inst_rect) && !sink_inst->getMaster()->isBlock()
    && legally_placed) {
  diode_inst->setPlacementStatus(odb::dbPlacementStatus::FIRM);
} else {
  diode_inst->setPlacementStatus(odb::dbPlacementStatus::PLACED);
}
```

Illegally placed diodes use `PLACED` status, allowing the detailed placer to move them to legal positions.

Sources: [src/grt/src/RepairAntennas.cpp:266-280]()

### Unfixable Violations

Some violations cannot be repaired by diode insertion:

```cpp
// From RepairAntennas.cpp:208-220
if (violation.diode_count_per_gate > 0) {
  // Insert diodes
} else {
  repair_failures = true;
}
```

This occurs when the required discharge area exceeds what diodes can provide, indicating a fundamental routing or technology issue.

Sources: [src/grt/src/RepairAntennas.cpp:194-220]()

## Metrics and Reporting

The repair system reports key metrics:

```cpp
// From GlobalRouter.cpp
logger_->info(GRT, 15, "Inserted {} diodes.", 
              repair_antennas_->getDiodesCount());
logger_->metric("antenna_diodes_count", total_diodes_count_);
```

The total diode count accumulates across all iterations and is reported both as a log message and as a metric for automated analysis.

Sources: [src/grt/src/GlobalRouter.cpp:528-544]()

---

# Page: Parasitic Estimation

# Parasitic Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/grt/include/grt/GRoute.h](src/grt/include/grt/GRoute.h)
- [src/grt/include/grt/GlobalRouter.h](src/grt/include/grt/GlobalRouter.h)
- [src/grt/include/grt/RoutePt.h](src/grt/include/grt/RoutePt.h)
- [src/grt/src/GlobalRouter.cpp](src/grt/src/GlobalRouter.cpp)
- [src/grt/src/GlobalRouter.i](src/grt/src/GlobalRouter.i)
- [src/grt/src/GlobalRouter.tcl](src/grt/src/GlobalRouter.tcl)
- [src/grt/src/Grid.cpp](src/grt/src/Grid.cpp)
- [src/grt/src/Grid.h](src/grt/src/Grid.h)
- [src/grt/src/Net.cpp](src/grt/src/Net.cpp)
- [src/grt/src/Net.h](src/grt/src/Net.h)
- [src/grt/src/Pin.cpp](src/grt/src/Pin.cpp)
- [src/grt/src/Pin.h](src/grt/src/Pin.h)
- [src/grt/src/RoutingTracks.h](src/grt/src/RoutingTracks.h)
- [src/grt/src/fastroute/include/DataType.h](src/grt/src/fastroute/include/DataType.h)
- [src/grt/src/fastroute/include/FastRoute.h](src/grt/src/fastroute/include/FastRoute.h)
- [src/grt/src/fastroute/include/Graph2D.h](src/grt/src/fastroute/include/Graph2D.h)
- [src/grt/src/fastroute/src/FastRoute.cpp](src/grt/src/fastroute/src/FastRoute.cpp)
- [src/grt/src/fastroute/src/RSMT.cpp](src/grt/src/fastroute/src/RSMT.cpp)
- [src/grt/src/fastroute/src/RipUp.cpp](src/grt/src/fastroute/src/RipUp.cpp)
- [src/grt/src/fastroute/src/graph2d.cpp](src/grt/src/fastroute/src/graph2d.cpp)
- [src/grt/src/fastroute/src/maze.cpp](src/grt/src/fastroute/src/maze.cpp)
- [src/grt/src/fastroute/src/maze3D.cpp](src/grt/src/fastroute/src/maze3D.cpp)
- [src/grt/src/fastroute/src/route.cpp](src/grt/src/fastroute/src/route.cpp)
- [src/grt/src/fastroute/src/utility.cpp](src/grt/src/fastroute/src/utility.cpp)
- [src/rsz/README.md](src/rsz/README.md)
- [src/rsz/include/rsz/Resizer.hh](src/rsz/include/rsz/Resizer.hh)
- [src/rsz/src/BufferedNet.cc](src/rsz/src/BufferedNet.cc)
- [src/rsz/src/BufferedNet.hh](src/rsz/src/BufferedNet.hh)
- [src/rsz/src/Rebuffer.cc](src/rsz/src/Rebuffer.cc)
- [src/rsz/src/Rebuffer.hh](src/rsz/src/Rebuffer.hh)
- [src/rsz/src/RecoverPower.cc](src/rsz/src/RecoverPower.cc)
- [src/rsz/src/RecoverPower.hh](src/rsz/src/RecoverPower.hh)
- [src/rsz/src/RepairDesign.cc](src/rsz/src/RepairDesign.cc)
- [src/rsz/src/RepairDesign.hh](src/rsz/src/RepairDesign.hh)
- [src/rsz/src/RepairHold.cc](src/rsz/src/RepairHold.cc)
- [src/rsz/src/RepairHold.hh](src/rsz/src/RepairHold.hh)
- [src/rsz/src/RepairSetup.cc](src/rsz/src/RepairSetup.cc)
- [src/rsz/src/RepairSetup.hh](src/rsz/src/RepairSetup.hh)
- [src/rsz/src/Resizer.cc](src/rsz/src/Resizer.cc)
- [src/rsz/src/Resizer.i](src/rsz/src/Resizer.i)
- [src/rsz/src/Resizer.tcl](src/rsz/src/Resizer.tcl)

</details>



## Purpose and Scope

Parasitic estimation provides wire resistance and capacitance modeling throughout the OpenROAD design flow. This infrastructure estimates parasitic effects on nets before detailed routing is complete, enabling accurate timing analysis during placement, clock tree synthesis, and optimization stages. The parasitic estimates are consumed by Static Timing Analysis ([3.1](#3.1)) to calculate delays, transition times, and timing slack.

For information about parasitic extraction from detailed routing, see the OpenRCX tool. This page focuses on the estimation infrastructure used during pre-routing optimization stages.

## Architecture Overview

The parasitic estimation system is built around the `est::EstimateParasitics` class, which provides parasitic calculation services to multiple design tools. The system operates in two modes: full parasitic updates and incremental updates for modified nets.

```mermaid
graph TB
    subgraph "Tools Consuming Parasitic Estimates"
        RSZ["Resizer<br/>(rsz)"]
        CTS["TritonCTS<br/>(cts)"]
        GRT["GlobalRouter<br/>(grt)"]
    end
    
    subgraph "Parasitic Estimation Infrastructure"
        EST["EstimateParasitics<br/>est::EstimateParasitics"]
        STT["SteinerTreeBuilder<br/>stt::SteinerTreeBuilder"]
        GUARD["IncrementalParasiticsGuard<br/>est::IncrementalParasiticsGuard"]
    end
    
    subgraph "Timing Analysis"
        STA["Static Timing Analysis<br/>sta::dbSta"]
        PARASITIC["Parasitic Objects<br/>sta::Parasitics"]
    end
    
    subgraph "Database"
        ODB["OpenDB<br/>odb::dbDatabase"]
    end
    
    RSZ --> EST
    CTS --> EST
    GRT --> STT
    
    RSZ --> GUARD
    
    EST --> STT
    EST --> PARASITIC
    EST --> ODB
    
    PARASITIC --> STA
    
    STT --> ODB
```

**Sources:** [src/rsz/include/rsz/Resizer.hh:24](), [src/rsz/src/Resizer.cc:121-132](), [src/grt/src/GlobalRouter.cpp:58]()

### Core Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Parasitic Estimator | `est::EstimateParasitics` | Main parasitic calculation engine |
| Steiner Tree Builder | `stt::SteinerTreeBuilder` | Geometric routing tree construction for wire length estimation |
| Incremental Guard | `est::IncrementalParasiticsGuard` | RAII guard for managing incremental parasitic updates |

**Sources:** [src/rsz/include/rsz/Resizer.hh:24-26](), [src/grt/src/GlobalRouter.cpp:58]()

## Integration with Design Tools

### Resizer Integration

The Resizer tool performs the most intensive use of parasitic estimation, requiring frequent updates during gate sizing, buffer insertion, and timing repair operations.

```mermaid
graph LR
    subgraph "Resizer Operations"
        SIZE["Gate Sizing"]
        BUF["Buffer Insertion"]
        REPAIR["Timing Repair"]
    end
    
    subgraph "Parasitic Update Flow"
        GUARD["IncrementalParasiticsGuard<br/>RAII guard enables<br/>incremental mode"]
        MODIFY["Modify Netlist<br/>resize/insert/remove"]
        UPDATE["updateParasitics()<br/>recompute affected nets"]
        COMMIT["Guard destructor<br/>commits changes"]
    end
    
    subgraph "Timing Analysis"
        STA_CALC["STA Delay Calc<br/>uses updated parasitics"]
    end
    
    SIZE --> GUARD
    BUF --> GUARD
    REPAIR --> GUARD
    
    GUARD --> MODIFY
    MODIFY --> UPDATE
    UPDATE --> COMMIT
    COMMIT --> STA_CALC
```

The `IncrementalParasiticsGuard` follows the RAII pattern to manage incremental parasitic updates:

```cpp
// Typical usage pattern in Resizer operations
est::IncrementalParasiticsGuard guard(estimate_parasitics_);

// Perform netlist modifications (resize gates, insert buffers, etc.)
// ...

// When guard goes out of scope, parasitics are automatically updated
```

**Sources:** [src/rsz/src/Resizer.cc:369](), [src/rsz/src/RepairDesign.cc:369]()

### Clock Tree Synthesis Integration

TritonCTS uses parasitic estimation to model clock network delays during clock tree construction. This enables accurate skew balancing and buffer sizing decisions.

**Sources:** Inferred from architecture diagrams

### Global Routing Integration

While GlobalRouter primarily provides routing topology that *enables* parasitic extraction, it uses the Steiner tree builder for initial wire length estimation during congestion analysis.

**Sources:** [src/grt/src/GlobalRouter.cpp:58]()

## Parasitic Models and Calculation

### Wire Parasitic Models

The parasitic estimation system models wires using per-unit-length resistance and capacitance values obtained from the technology LEF files. The basic wire parasitic calculation follows:

```mermaid
graph TB
    subgraph "Parasitic Calculation Flow"
        NET["Net Topology<br/>from placement"]
        STEINER["Steiner Tree<br/>Construction<br/>stt::SteinerTreeBuilder"]
        LENGTH["Wire Length<br/>Calculation"]
        TECH["Technology<br/>Parameters<br/>R, C per layer"]
        CALC["RC Calculation<br/>R = length × Runit<br/>C = length × Cunit"]
        PARASITIC["Parasitic Network<br/>sta::Parasitics"]
    end
    
    NET --> STEINER
    STEINER --> LENGTH
    LENGTH --> CALC
    TECH --> CALC
    CALC --> PARASITIC
```

The wire resistance and capacitance are calculated based on:
- **Wire Length**: Estimated from Steiner tree spanning pins
- **Layer Parameters**: Per-layer resistance and capacitance from LEF
- **Via Resistance**: Included for layer transitions

**Sources:** Inferred from system architecture and typical parasitic estimation methodology

### Steiner Tree-Based Estimation

Parasitic estimation uses Steiner trees to approximate routing topology before detailed routing. The Steiner tree provides a minimum-length rectilinear spanning tree connecting all net pins, which approximates the actual wire length that will be used.

```mermaid
graph TB
    subgraph "Steiner Tree Construction"
        PINS["Net Pins<br/>physical locations"]
        BUILD["stt::SteinerTreeBuilder<br/>construct RSMT"]
        TREE["Steiner Tree<br/>rectilinear edges"]
        LENGTH["Total Wire Length<br/>sum of edge lengths"]
    end
    
    subgraph "Parasitic Network Generation"
        SEGMENT["For each tree edge"]
        RC["Calculate R, C<br/>based on length"]
        NET_MODEL["Build RC network<br/>sta::makeWireParasitics()"]
    end
    
    PINS --> BUILD
    BUILD --> TREE
    TREE --> LENGTH
    TREE --> SEGMENT
    SEGMENT --> RC
    RC --> NET_MODEL
```

The estimation process:
1. Construct Rectilinear Steiner Minimal Tree (RSMT) connecting all pins
2. Calculate wire length for each tree edge
3. Apply layer-specific resistance and capacitance parameters
4. Build lumped or distributed RC parasitic network
5. Attach parasitics to STA network

**Sources:** [src/grt/src/GlobalRouter.cpp:58](), [src/rsz/include/rsz/Resizer.hh:26]()

## Incremental Parasitic Updates

### The IncrementalParasiticsGuard Pattern

The parasitic estimation system supports incremental updates to avoid recalculating all net parasitics after small netlist changes. This is critical for interactive optimization flows where only a few nets change per iteration.

```mermaid
graph TB
    subgraph "Guard Lifecycle"
        CREATE["Create Guard<br/>est::IncrementalParasiticsGuard"]
        ENABLE["Enable Incremental Mode<br/>mark estimation as dirty"]
        MODIFY["Netlist Modifications<br/>resize, buffer, etc."]
        TRACK["Track Modified Nets<br/>automatically recorded"]
        DESTROY["Guard Destructor<br/>triggered on scope exit"]
        UPDATE["updateParasitics()<br/>recompute only dirty nets"]
    end
    
    subgraph "Optimization Context"
        REPAIR["repair_design()"]
        SETUP["repair_setup()"]
        HOLD["repair_hold()"]
    end
    
    REPAIR --> CREATE
    SETUP --> CREATE
    HOLD --> CREATE
    
    CREATE --> ENABLE
    ENABLE --> MODIFY
    MODIFY --> TRACK
    TRACK --> DESTROY
    DESTROY --> UPDATE
```

The guard ensures:
- **Automatic Tracking**: Modified nets are automatically marked as dirty
- **Deferred Updates**: Parasitic recalculation deferred until guard destruction
- **Exception Safety**: Updates occur even if exceptions are thrown
- **Batch Processing**: Multiple modifications batched into single update

Typical usage in Resizer:

```cpp
void Resizer::removeBuffers(sta::InstanceSeq insts) {
    initBlock();
    est::IncrementalParasiticsGuard guard(estimate_parasitics_);
    
    // Remove buffers - nets automatically marked dirty
    for (const sta::Instance* buffer : insts) {
        if (unbuffer_move_->removeBufferIfPossible(...)) {
            // Net modification tracked automatically
        }
    }
    
    unbuffer_move_->commitMoves();
    // Guard destructor calls estimate_parasitics_->updateParasitics()
    level_drvr_vertices_valid_ = false;
}
```

**Sources:** [src/rsz/src/Resizer.cc:369-398](), [src/rsz/src/RepairDesign.cc:369]()

## Usage Patterns in Optimization Flows

### Pre-Optimization Parasitic Estimation

Before optimization begins, initial parasitic estimates are generated for all nets to enable timing analysis:

```mermaid
sequenceDiagram
    participant Tool as "Optimization Tool"
    participant EST as "EstimateParasitics"
    participant STT as "SteinerTreeBuilder"
    participant STA as "Static Timing"
    
    Tool->>EST: Initial parasitic estimation
    EST->>STT: Build Steiner trees for all nets
    STT-->>EST: Wire length estimates
    EST->>EST: Calculate RC parasitics
    EST->>STA: Set parasitics on timing graph
    STA-->>Tool: Initial timing available
```

**Sources:** Inferred from optimization flow

### Optimization Loop with Incremental Updates

During iterative optimization, parasitics are updated incrementally:

```mermaid
sequenceDiagram
    participant OPT as "Optimization Loop"
    participant GUARD as "IncrementalParasiticsGuard"
    participant EST as "EstimateParasitics"
    participant STA as "Static Timing"
    
    OPT->>GUARD: Create guard (RAII)
    GUARD->>EST: Enable incremental mode
    
    loop Each Optimization Move
        OPT->>OPT: Evaluate move (size/buffer)
        OPT->>OPT: Apply netlist change
        OPT->>EST: Mark affected nets dirty
    end
    
    OPT->>GUARD: Guard destructor (scope exit)
    GUARD->>EST: updateParasitics()
    EST->>EST: Recalculate dirty nets only
    EST->>STA: Update timing graph
    STA-->>OPT: Updated timing for next iteration
```

**Sources:** [src/rsz/src/RepairDesign.cc:170-281](), [src/rsz/src/RepairSetup.cc:64-71]()

### Early Sizing with Slew Annotation

During early sizing phases, parasitic estimation works in conjunction with slew annotation to provide timing estimates before detailed routing guides exist:

```cpp
// From RepairDesign::performEarlySizingRound
// Annotate target slews to enable required time calculation
for (auto rf : {sta::RiseFall::rise(), sta::RiseFall::fall()}) {
    if (!drvr->slewAnnotated(rf, min_) && !drvr->slewAnnotated(rf, max_)) {
        sta_->setAnnotatedSlew(drvr, corner, ..., resizer_->tgt_slews_[...]);
    }
}

// Parasitic estimation provides load capacitance
est::IncrementalParasiticsGuard guard(estimate_parasitics_);
// ... perform sizing ...
// Guard ensures parasitics updated before timing analysis
```

**Sources:** [src/rsz/src/RepairDesign.cc:170-196]()

## Parasitic Sources and Accuracy

The parasitic estimation system provides different levels of accuracy depending on the design stage:

| Stage | Parasitic Source | Accuracy | Usage |
|-------|------------------|----------|-------|
| Early Sizing | Steiner tree + wire models | Low | Initial sizing before placement |
| Post-Placement | Steiner tree on placed locations | Medium | Optimization during placement |
| Post-Global Route | Global routing guides | Higher | Pre-detailed routing optimization |
| Post-Detail Route | Extracted parasitics (OpenRCX) | Highest | Final signoff timing |

The `EstimateParasitics` infrastructure primarily operates in the early-to-medium accuracy range, while OpenRCX provides final extraction after detailed routing.

**Sources:** Inferred from design flow architecture

## Performance Considerations

Parasitic estimation performance is critical for optimization runtime:

- **Incremental Updates**: Only recalculate changed nets (typically <1% of total)
- **Steiner Tree Caching**: Reuse geometric trees when placement unchanged
- **Deferred Calculation**: Batch multiple modifications before recalculation
- **Selective Precision**: Use simpler models during early optimization

The `IncrementalParasiticsGuard` pattern is essential for maintaining reasonable runtimes during iterative optimization, where thousands of netlist modifications may occur.

**Sources:** [src/rsz/src/Resizer.cc:369](), [src/rsz/src/RepairDesign.cc:369]()