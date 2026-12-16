<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · page 3 Core Components · fetched 2026-11-19 -->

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

