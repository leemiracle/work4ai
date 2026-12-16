# Page: GridLAB-D Overview

# GridLAB-D Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [assert/CMakeLists.txt](assert/CMakeLists.txt)
- [climate/CMakeLists.txt](climate/CMakeLists.txt)
- [commercial/CMakeLists.txt](commercial/CMakeLists.txt)
- [connection/CMakeLists.txt](connection/CMakeLists.txt)
- [generators/CMakeLists.txt](generators/CMakeLists.txt)
- [generators/battery.cpp](generators/battery.cpp)
- [generators/battery.h](generators/battery.h)
- [generators/central_dg_control.cpp](generators/central_dg_control.cpp)
- [generators/controller_dg.cpp](generators/controller_dg.cpp)
- [generators/controller_dg.h](generators/controller_dg.h)
- [generators/diesel_dg.cpp](generators/diesel_dg.cpp)
- [generators/diesel_dg.h](generators/diesel_dg.h)
- [generators/generators.h](generators/generators.h)
- [generators/init.cpp](generators/init.cpp)
- [generators/inverter.cpp](generators/inverter.cpp)
- [generators/inverter.h](generators/inverter.h)
- [generators/inverter_dyn.cpp](generators/inverter_dyn.cpp)
- [generators/inverter_dyn.h](generators/inverter_dyn.h)
- [generators/solar.cpp](generators/solar.cpp)
- [generators/solar.h](generators/solar.h)
- [generators/windturb_dg.cpp](generators/windturb_dg.cpp)
- [generators/windturb_dg.h](generators/windturb_dg.h)
- [market/CMakeLists.txt](market/CMakeLists.txt)
- [market/auction.cpp](market/auction.cpp)
- [market/auction.h](market/auction.h)
- [market/bid.cpp](market/bid.cpp)
- [market/bid.h](market/bid.h)
- [market/controller.cpp](market/controller.cpp)
- [market/controller.h](market/controller.h)
- [market/controller2.cpp](market/controller2.cpp)
- [market/controller2.h](market/controller2.h)
- [market/double_controller.cpp](market/double_controller.cpp)
- [market/double_controller.h](market/double_controller.h)
- [market/generator_controller.cpp](market/generator_controller.cpp)
- [market/generator_controller.h](market/generator_controller.h)
- [market/market.h](market/market.h)
- [market/passive_controller.cpp](market/passive_controller.cpp)
- [market/passive_controller.h](market/passive_controller.h)
- [market/stub_bidder.cpp](market/stub_bidder.cpp)
- [market/stub_bidder.h](market/stub_bidder.h)
- [market/stubauction.cpp](market/stubauction.cpp)
- [market/stubauction.h](market/stubauction.h)
- [mysql/CMakeLists.txt](mysql/CMakeLists.txt)
- [optimize/CMakeLists.txt](optimize/CMakeLists.txt)
- [powerflow/CMakeLists.txt](powerflow/CMakeLists.txt)
- [powerflow/fault_check.cpp](powerflow/fault_check.cpp)
- [powerflow/fault_check.h](powerflow/fault_check.h)
- [powerflow/init.cpp](powerflow/init.cpp)
- [powerflow/link.cpp](powerflow/link.cpp)
- [powerflow/link.h](powerflow/link.h)
- [powerflow/load.cpp](powerflow/load.cpp)
- [powerflow/load.h](powerflow/load.h)
- [powerflow/meter.cpp](powerflow/meter.cpp)
- [powerflow/meter.h](powerflow/meter.h)
- [powerflow/node.cpp](powerflow/node.cpp)
- [powerflow/node.h](powerflow/node.h)
- [powerflow/powerflow.h](powerflow/powerflow.h)
- [powerflow/restoration.cpp](powerflow/restoration.cpp)
- [powerflow/restoration.h](powerflow/restoration.h)
- [powerflow/solver_nr.cpp](powerflow/solver_nr.cpp)
- [powerflow/solver_nr.h](powerflow/solver_nr.h)
- [powerflow/switch_object.cpp](powerflow/switch_object.cpp)
- [powerflow/switch_object.h](powerflow/switch_object.h)
- [powerflow/triplex_load.cpp](powerflow/triplex_load.cpp)
- [powerflow/triplex_meter.cpp](powerflow/triplex_meter.cpp)
- [powerflow/triplex_meter.h](powerflow/triplex_meter.h)
- [powerflow/triplex_node.cpp](powerflow/triplex_node.cpp)
- [reliability/CMakeLists.txt](reliability/CMakeLists.txt)
- [residential/CMakeLists.txt](residential/CMakeLists.txt)
- [residential/autotest/test_commercial_meters.glm](residential/autotest/test_commercial_meters.glm)
- [residential/autotest/test_external_voltage.glm](residential/autotest/test_external_voltage.glm)
- [residential/house_a.cpp](residential/house_a.cpp)
- [residential/house_a.h](residential/house_a.h)
- [residential/house_e.cpp](residential/house_e.cpp)
- [residential/house_e.h](residential/house_e.h)
- [residential/init.cpp](residential/init.cpp)
- [residential/residential.h](residential/residential.h)
- [residential/residential.vcproj](residential/residential.vcproj)
- [residential/zipload.cpp](residential/zipload.cpp)
- [residential/zipload.h](residential/zipload.h)
- [tape/CMakeLists.txt](tape/CMakeLists.txt)

</details>



GridLAB-D is an open-source power distribution system simulation and analysis tool developed by the Pacific Northwest National Laboratory (PNNL). It provides a comprehensive platform for modeling and simulating electrical distribution systems, markets, buildings, and their interactions. This document provides a high-level overview of the GridLAB-D architecture, core components, and how they interact to enable power system simulations.

For detailed information about building GridLAB-D from source, see [Build System](#1.1). For information about extending GridLAB-D with new modules, see [Module Architecture](#1.2).

## System Architecture

GridLAB-D is designed as a modular, agent-based simulation platform that can model complex power systems with high temporal resolution. The core architecture consists of a central simulation engine that coordinates various domain-specific modules.

```mermaid
graph TD
    subgraph "Core Framework"
        GLD["GridLAB-D Core"]
        EXEC["Execution Engine"]
        OBJ["Object Management"]
        PROP["Property System"]
        SCHED["Scheduler"]
        DELTA["Deltamode Engine"]
    end
    
    subgraph "Domain Modules"
        PF["Powerflow"]
        RES["Residential"]
        GEN["Generators"]
        MKT["Market"]
        CLIM["Climate"]
        COMM["Commercial"]
        REL["Reliability"]
    end
    
    subgraph "I/O and Integration"
        TAPE["Tape"]
        CONN["Connection"]
        MYSQL["MySQL"]
        ASSERT["Assert"]
    end
    
    GLD --> EXEC
    GLD --> OBJ
    GLD --> PROP
    GLD --> SCHED
    GLD --> DELTA
    
    GLD --> PF
    GLD --> RES
    GLD --> GEN
    GLD --> MKT
    GLD --> CLIM
    GLD --> COMM
    GLD --> REL
    
    GLD --> TAPE
    GLD --> CONN
    GLD --> MYSQL
    GLD --> ASSERT
    
    PF <--> DELTA
    GEN <--> DELTA
    RES <--> PF
    GEN <--> PF
    MKT <--> RES
    CLIM <--> RES
    COMM <--> PF
    REL <--> PF
    
    TAPE <--> PF
    TAPE <--> RES
    TAPE <--> GEN
    CONN <--> PF
    MYSQL <--> TAPE
```

Sources: [CMakeLists.txt:169-186](), [powerflow/init.cpp:49-55]()

## Core Components

The GridLAB-D core provides the fundamental infrastructure for simulation, including:

1. **Object Management System**: Handles the creation, initialization, and synchronization of simulation objects.
2. **Property System**: Manages object properties, their publication, and access.
3. **Scheduler**: Coordinates the timing of events and object updates during simulation.
4. **Execution Engine**: Controls the simulation flow and manages the execution of module-specific code.
5. **Deltamode Engine**: Enables sub-second resolution simulations for transient analysis.

```mermaid
graph TD
    subgraph "Object Management"
        CLASS["Class Registration"]
        OBJECT["Object Creation"]
        INIT["Object Initialization"]
        SYNC["Object Synchronization"]
    end
    
    subgraph "Property System"
        PUBLISH["Property Publication"]
        ACCESS["Property Access"]
        CONVERT["Type Conversion"]
    end
    
    subgraph "Scheduler"
        EVENTS["Event Queue"]
        CLOCK["Global Clock"]
        RANK["Object Ranking"]
        PASS["Pass Configuration"]
    end
    
    subgraph "Execution Engine"
        PREUPDATE["Pre-Update Pass"]
        SYNC_PASS["Synchronization Pass"]
        POSTUPDATE["Post-Update Pass"]
    end
    
    CLASS --> OBJECT
    OBJECT --> INIT
    INIT --> SYNC
    
    PUBLISH --> ACCESS
    ACCESS --> CONVERT
    
    EVENTS --> CLOCK
    CLOCK --> RANK
    RANK --> PASS
    
    PASS --> PREUPDATE
    PREUPDATE --> SYNC_PASS
    SYNC_PASS --> POSTUPDATE
```

Sources: [powerflow/node.cpp:93-252](), [powerflow/link.cpp:108-208](), [residential/house_e.cpp:196-559]()

## Module System

GridLAB-D's functionality is organized into domain-specific modules that implement various aspects of power system simulation:

1. **Powerflow**: Models the electrical distribution network, including nodes, lines, transformers, and other power system components.
2. **Residential**: Simulates residential buildings, appliances, and their energy consumption patterns.
3. **Generators**: Models distributed energy resources such as solar panels, wind turbines, and diesel generators.
4. **Market**: Implements transactive energy markets and economic dispatch mechanisms.
5. **Climate**: Provides weather data and solar radiation models for environmental conditions.
6. **Commercial**: Simulates commercial buildings and their energy systems.
7. **Reliability**: Analyzes system reliability and handles fault scenarios.

Each module registers its classes with the core framework and implements the necessary functions for simulation.

```mermaid
graph TD
    subgraph "Module Registration"
        INIT["Module Init Function"]
        REG_CLASS["Register Classes"]
        REG_FUNC["Register Functions"]
        PUB_VAR["Publish Variables"]
    end
    
    subgraph "Module Classes"
        CLASS_DEF["Class Definition"]
        CONSTRUCTOR["Constructor"]
        CREATE["Create Method"]
        INIT_OBJ["Init Method"]
        PRECOMMIT["Precommit Method"]
        SYNC_OBJ["Sync Method"]
        COMMIT["Commit Method"]
    end
    
    subgraph "Module Interaction"
        FIND_OBJ["Find Objects"]
        GET_PROP["Get Properties"]
        SET_PROP["Set Properties"]
        PUBLISH["Publish Values"]
        SUBSCRIBE["Subscribe to Values"]
    end
    
    INIT --> REG_CLASS
    REG_CLASS --> REG_FUNC
    REG_FUNC --> PUB_VAR
    
    CLASS_DEF --> CONSTRUCTOR
    CONSTRUCTOR --> CREATE
    CREATE --> INIT_OBJ
    INIT_OBJ --> PRECOMMIT
    PRECOMMIT --> SYNC_OBJ
    SYNC_OBJ --> COMMIT
    
    FIND_OBJ --> GET_PROP
    GET_PROP --> SET_PROP
    SET_PROP --> PUBLISH
    PUBLISH --> SUBSCRIBE
```

Sources: [powerflow/init.cpp:49-55](), [residential/house_e.cpp:196-559](), [market/auction.cpp:75-203]()

## Powerflow Module

The Powerflow module is the core component for modeling electrical distribution networks. It implements a variety of power flow solution methods, including Forward-Backward Sweep and Newton-Raphson.

### Key Classes

- **Node**: Base class for all electrical connection points in the network
- **Link**: Base class for all components that connect nodes
- **Load**: Represents electrical loads in the system
- **Line**: Models overhead and underground distribution lines
- **Transformer**: Models power transformers
- **Switch**: Represents switchable connections
- **Regulator**: Models voltage regulators
- **Capacitor**: Models shunt capacitor banks
- **Meter**: Measures and records electrical quantities

```mermaid
graph TD
    subgraph "Node Hierarchy"
        NODE["node"]
        TNODE["triplex_node"]
        LOAD["load"]
        METER["meter"]
        TMETER["triplex_meter"]
        TLOAD["triplex_load"]
        
        NODE --> TNODE
        NODE --> LOAD
        NODE --> METER
        TNODE --> TMETER
        TNODE --> TLOAD
    end
    
    subgraph "Link Hierarchy"
        LINK["link"]
        LINE["line"]
        TRANS["transformer"]
        SWITCH["switch"]
        REG["regulator"]
        FUSE["fuse"]
        RECT["series_reactor"]
        
        LINK --> LINE
        LINK --> TRANS
        LINK --> SWITCH
        LINK --> REG
        LINK --> FUSE
        LINK --> RECT
    end
    
    subgraph "Solvers"
        NR["Newton-Raphson"]
        FBS["Forward-Backward Sweep"]
        
        NR --> NODE
        NR --> LINK
        FBS --> NODE
        FBS --> LINK
    end
```

Sources: [powerflow/node.cpp:93-252](), [powerflow/link.cpp:108-208](), [powerflow/solver_nr.cpp:319-607]()

### Power Flow Solvers

GridLAB-D implements multiple power flow solution methods:

1. **Newton-Raphson (NR)**: An iterative method that can handle meshed networks and is suitable for large systems.
2. **Forward-Backward Sweep (FBS)**: A method optimized for radial distribution systems.

The Newton-Raphson solver is the most commonly used and supports advanced features like:
- Multi-island operation
- Deltamode (sub-second) simulations
- Fault analysis
- Generator integration

```mermaid
graph TD
    subgraph "Newton-Raphson Solver"
        ADMITTANCE["Build Admittance Matrix"]
        CURRENT["Calculate Current Injections"]
        JACOBIAN["Form Jacobian Matrix"]
        SOLVE["Solve Linear System"]
        UPDATE["Update Voltages"]
        CONVERGE["Check Convergence"]
        
        ADMITTANCE --> CURRENT
        CURRENT --> JACOBIAN
        JACOBIAN --> SOLVE
        SOLVE --> UPDATE
        UPDATE --> CONVERGE
        CONVERGE -->|Not Converged| CURRENT
    end
    
    subgraph "Forward-Backward Sweep"
        FORWARD["Forward Sweep"]
        BACKWARD["Backward Sweep"]
        CONV_FBS["Check Convergence"]
        
        FORWARD --> BACKWARD
        BACKWARD --> CONV_FBS
        CONV_FBS -->|Not Converged| FORWARD
    end
```

Sources: [powerflow/solver_nr.cpp:319-607](), [powerflow/solver_nr.h:11-19]()

## Residential Module

The Residential module simulates residential buildings, their thermal characteristics, and various appliances. It models energy consumption patterns and responses to environmental conditions.

### House Model

The house model is the central component of the Residential module. It implements the Equivalent Thermal Parameter (ETP) approach to model building thermal dynamics.

```mermaid
graph TD
    subgraph "House Model"
        HOUSE["house_e"]
        THERMAL["Thermal Model"]
        PANEL["Electrical Panel"]
        HVAC["HVAC System"]
        ENDUSES["End-Uses"]
        
        HOUSE --> THERMAL
        HOUSE --> PANEL
        HOUSE --> HVAC
        HOUSE --> ENDUSES
    end
    
    subgraph "Thermal Model"
        ETP["ETP Model"]
        AIR["Air Temperature"]
        MASS["Mass Temperature"]
        GAIN["Heat Gains"]
        LOSS["Heat Losses"]
        
        ETP --> AIR
        ETP --> MASS
        AIR <--> MASS
        GAIN --> AIR
        GAIN --> MASS
        AIR --> LOSS
    end
    
    subgraph "End-Uses"
        WH["Water Heater"]
        LIGHTS["Lights"]
        PLUGS["Plug Loads"]
        RANGE["Range"]
        REFRIG["Refrigerator"]
        DRYER["Dryer"]
        WASHER["Washer"]
        
        ENDUSES --> WH
        ENDUSES --> LIGHTS
        ENDUSES --> PLUGS
        ENDUSES --> RANGE
        ENDUSES --> REFRIG
        ENDUSES --> DRYER
        ENDUSES --> WASHER
    end
    
    CLIMATE["Climate"]
    MARKET["Market"]
    
    CLIMATE --> THERMAL
    CLIMATE --> SOLAR["Solar Gains"]
    SOLAR --> THERMAL
    MARKET --> HVAC
    MARKET --> WH
```

Sources: [residential/house_e.cpp:7-109](), [residential/house_e.h:68-234]()

### Key Features

- **Thermal Modeling**: Uses a two-mass ETP model to simulate building thermal dynamics
- **HVAC Systems**: Models heating and cooling systems with various control strategies
- **Appliances**: Simulates major residential appliances and their energy consumption
- **Demand Response**: Supports price-responsive behavior for smart grid applications
- **Implicit Enduses**: Models background loads like lights and plug loads

## Generators Module

The Generators module models various distributed energy resources (DERs) and their integration with the power system.

### Key Components

- **Inverter**: Models grid-connected inverters for renewable energy sources
- **Solar**: Simulates photovoltaic systems with various panel types
- **Wind Turbine**: Models wind power generation
- **Diesel Generator**: Simulates diesel-powered generators
- **Battery**: Models energy storage systems

```mermaid
graph TD
    subgraph "Generators Module"
        INV["inverter"]
        SOLAR["solar"]
        WIND["windturb_dg"]
        DIESEL["diesel_dg"]
        BATT["battery"]
        
        SOLAR --> INV
        WIND --> INV
        BATT --> INV
        INV --> GRID["Power Grid"]
        DIESEL --> GRID
    end
    
    subgraph "Inverter Models"
        FOUR_QUAD["Four Quadrant"]
        VOLT_VAR["Volt-VAR Control"]
        VOLT_WATT["Volt-Watt Control"]
        LOAD_FOLLOW["Load Following"]
        VSI["Voltage Source"]
        
        INV --> FOUR_QUAD
        FOUR_QUAD --> VOLT_VAR
        FOUR_QUAD --> VOLT_WATT
        FOUR_QUAD --> LOAD_FOLLOW
        FOUR_QUAD --> VSI
    end
    
    subgraph "Solar Models"
        PV_PANEL["PV Panel"]
        EFFICIENCY["Efficiency Model"]
        ORIENTATION["Panel Orientation"]
        TEMPERATURE["Temperature Effects"]
        
        SOLAR --> PV_PANEL
        PV_PANEL --> EFFICIENCY
        PV_PANEL --> ORIENTATION
        PV_PANEL --> TEMPERATURE
    end
    
    CLIMATE["Climate"]
    CLIMATE --> SOLAR
    CLIMATE --> WIND
```

Sources: [generators/inverter.cpp:25-203](), [generators/solar.cpp:40-107](), [generators/diesel_dg.cpp:24-56]()

## Market Module

The Market module implements transactive energy markets and economic dispatch mechanisms for demand response and distributed resource coordination.

### Auction System

The central component is the auction class, which implements a double-auction market where buyers and sellers submit bids.

```mermaid
graph TD
    subgraph "Market Module"
        AUCTION["auction"]
        CONTROLLER["controller"]
        PASSIVE["passive_controller"]
        STUBAUCTION["stubauction"]
        
        AUCTION --> CONTROLLER
        AUCTION --> PASSIVE
        STUBAUCTION --> CONTROLLER
    end
    
    subgraph "Auction Process"
        COLLECT["Collect Bids"]
        SORT["Sort Bids"]
        CLEAR["Clear Market"]
        PUBLISH["Publish Clearing Price"]
        SETTLE["Settle Transactions"]
        
        COLLECT --> SORT
        SORT --> CLEAR
        CLEAR --> PUBLISH
        PUBLISH --> SETTLE
    end
    
    subgraph "Controller Types"
        PRICE_RESP["Price-Responsive"]
        RAMP["Ramp Control"]
        DOUBLE_RAMP["Double Ramp"]
        DEV_LEVEL["Device Level"]
        
        CONTROLLER --> PRICE_RESP
        CONTROLLER --> RAMP
        CONTROLLER --> DOUBLE_RAMP
        CONTROLLER --> DEV_LEVEL
    end
    
    LOADS["Controllable Loads"]
    DERS["Distributed Resources"]
    
    CONTROLLER --> LOADS
    CONTROLLER --> DERS
    LOADS --> AUCTION
    DERS --> AUCTION
```

Sources: [market/auction.cpp:75-203](), [market/controller.cpp:13-156]()

### Key Features

- **Double Auction**: Implements a double-auction market mechanism
- **Controllers**: Various control strategies for responsive loads and generators
- **Price Discovery**: Determines clearing prices based on supply and demand
- **Transactive Control**: Enables market-based coordination of distributed resources
- **Demand Response**: Supports price-responsive behavior for loads

## Integration and Co-Simulation

GridLAB-D supports integration with other simulation tools through various mechanisms:

1. **Connection Module**: Enables co-simulation with tools like HELICS and FNCS
2. **Tape Module**: Provides data input/output capabilities for time series data
3. **MySQL Module**: Supports database integration for data storage and retrieval

```mermaid
graph TD
    subgraph "GridLAB-D"
        GLD["Core"]
        CONN["Connection Module"]
        TAPE["Tape Module"]
        MYSQL["MySQL Module"]
    end
    
    subgraph "External Tools"
        HELICS["HELICS"]
        FNCS["FNCS"]
        EXT_DB["External Databases"]
        ANALYSIS["Analysis Tools"]
    end
    
    GLD --> CONN
    GLD --> TAPE
    GLD --> MYSQL
    
    CONN --> HELICS
    CONN --> FNCS
    MYSQL --> EXT_DB
    TAPE --> ANALYSIS
    
    HELICS --> OTHER["Other Simulators"]
    FNCS --> OTHER
```

Sources: [CMakeLists.txt:56-64](), [powerflow/init.cpp:49-55]()

## Simulation Modes

GridLAB-D supports different simulation modes to handle various time scales and phenomena:

1. **Steady-State**: Traditional power flow analysis at discrete time steps
2. **Quasi-Static Time Series (QSTS)**: Sequential steady-state solutions over time
3. **Deltamode**: Sub-second resolution for dynamic and transient analysis

```mermaid
graph TD
    subgraph "Simulation Modes"
        STEADY["Steady-State"]
        QSTS["Quasi-Static Time Series"]
        DELTA["Deltamode"]
    end
    
    subgraph "Time Scales"
        SECONDS["Seconds to Hours"]
        SUBSECOND["Sub-Second"]
    end
    
    subgraph "Applications"
        PLANNING["Planning Studies"]
        OPERATIONS["Operational Analysis"]
        TRANSIENT["Transient Analysis"]
        DER["DER Integration"]
        DR["Demand Response"]
    end
    
    STEADY --> SECONDS
    QSTS --> SECONDS
    DELTA --> SUBSECOND
    
    SECONDS --> PLANNING
    SECONDS --> OPERATIONS
    SECONDS --> DR
    SUBSECOND --> TRANSIENT
    SUBSECOND --> DER
```

Sources: [powerflow/solver_nr.cpp:319-607](), [generators/inverter_dyn.cpp:9-56]()

## Build System and Dependencies

GridLAB-D uses CMake as its build system and has several dependencies:

1. **Xerces-C**: XML parsing library
2. **SuperLU**: Linear algebra library for matrix operations
3. **HELICS** (optional): Co-simulation framework
4. **FNCS** (optional): Framework for Network Co-Simulation
5. **MySQL** (optional): Database connectivity
6. **HDF5** (optional): High-performance data storage

```mermaid
graph TD
    subgraph "Build System"
        CMAKE["CMake"]
        MAKE["Make/Ninja"]
        COMPILER["C++ Compiler"]
    end
    
    subgraph "Core Dependencies"
        XERCES["Xerces-C"]
        SUPERLU["SuperLU"]
        JSONCPP["JsonCpp"]
    end
    
    subgraph "Optional Dependencies"
        HELICS["HELICS"]
        FNCS["FNCS"]
        MYSQL["MySQL"]
        HDF5["HDF5"]
    end
    
    CMAKE --> MAKE
    MAKE --> COMPILER
    
    COMPILER --> XERCES
    COMPILER --> SUPERLU
    COMPILER --> JSONCPP
    
    COMPILER -->|Optional| HELICS
    COMPILER -->|Optional| FNCS
    COMPILER -->|Optional| MYSQL
    COMPILER -->|Optional| HDF5
```

Sources: [CMakeLists.txt:21-64](), [CMakeLists.txt:283-322]()

## Conclusion

GridLAB-D is a comprehensive power distribution system simulation platform with a modular architecture that enables detailed modeling of electrical networks, buildings, distributed energy resources, and markets. Its flexible design allows for various simulation approaches, from steady-state power flow to dynamic transient analysis, making it suitable for a wide range of applications in power system planning, operation, and research.

The core framework provides the foundation for simulation management, while domain-specific modules implement the various aspects of power system modeling. The integration capabilities allow GridLAB-D to participate in co-simulation with other specialized tools, creating a powerful ecosystem for comprehensive system analysis.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [Resources/License.rtf](Resources/License.rtf)
- [Resources/Welcome.rtf](Resources/Welcome.rtf)
- [VS2005/gridlabd-64.iss](VS2005/gridlabd-64.iss)
- [VS2005/gridlabd-debug.iss](VS2005/gridlabd-debug.iss)
- [VS2005/gridlabd.iss](VS2005/gridlabd.iss)
- [VS2005/gridlabd2.iss](VS2005/gridlabd2.iss)
- [VS2005/update_sourceforge.py](VS2005/update_sourceforge.py)
- [assert/CMakeLists.txt](assert/CMakeLists.txt)
- [climate/CMakeLists.txt](climate/CMakeLists.txt)
- [commercial/CMakeLists.txt](commercial/CMakeLists.txt)
- [connection/CMakeLists.txt](connection/CMakeLists.txt)
- [connection/helics_msg.cpp](connection/helics_msg.cpp)
- [connection/helics_msg.h](connection/helics_msg.h)
- [generators/CMakeLists.txt](generators/CMakeLists.txt)
- [m4/ax_lib_superlu.m4](m4/ax_lib_superlu.m4)
- [m4/ax_lib_xerces.m4](m4/ax_lib_xerces.m4)
- [market/CMakeLists.txt](market/CMakeLists.txt)
- [mysql/CMakeLists.txt](mysql/CMakeLists.txt)
- [optimize/CMakeLists.txt](optimize/CMakeLists.txt)
- [powerflow/CMakeLists.txt](powerflow/CMakeLists.txt)
- [reliability/CMakeLists.txt](reliability/CMakeLists.txt)
- [reliability/external_events_handler.h](reliability/external_events_handler.h)
- [residential/CMakeLists.txt](residential/CMakeLists.txt)
- [tape/CMakeLists.txt](tape/CMakeLists.txt)
- [utilities/cleanwc](utilities/cleanwc)
- [utilities/copy.bat](utilities/copy.bat)

</details>



This document describes the build system used by GridLAB-D, including the configuration options, dependencies, and build process. It explains how to build GridLAB-D from source code using CMake on different platforms.

## Overview

GridLAB-D uses CMake as its primary build system. CMake is a cross-platform build system generator that creates native build files for various platforms, including Makefiles for Unix-like systems and Visual Studio project files for Windows.

The build system handles:
- Configuration of compiler options
- Management of dependencies
- Module compilation
- Installation of binaries and supporting files

Sources: [CMakeLists.txt:1-104](), [README.md:1-20]()

## Build Requirements

### Prerequisites

To build GridLAB-D, you need:

- CMake (minimum version 3.13)
- C++ compiler with C++17 support (GCC, Clang, or MSVC)
- Required dependencies:
  - Xerces-C (version 3.2.0 or newer) for XML support
  - Threads library (preferably pthreads)
  - SuperLU (if enabled)

Optional tools:
- CCMake or CMake-GUI for interactive configuration
- Git for obtaining the source code

Sources: [CMakeLists.txt:1-20](), [README.md:5-8]()

## Build Process

### Getting the Source Code

Clone the repository and update submodules:

```bash
git clone https://github.com/gridlab-d/gridlab-d.git
cd gridlab-d
git submodule update --init
```

Sources: [README.md:12-19]()

### Creating a Build Directory

It's recommended to use an out-of-source build:

```bash
mkdir cmake-build
cd cmake-build
```

Sources: [README.md:21-28]()

### Configuring the Build

Run CMake to generate the build system:

```bash
cmake -DCMAKE_INSTALL_PREFIX=~/software/GridLAB-D -DCMAKE_BUILD_TYPE=Release ..
```

Sources: [README.md:30-42]()

### Building and Installing

Build and install GridLAB-D:

```bash
cmake --build . -j8 --target install
```

Sources: [README.md:44-52]()

## Build System Architecture

The build system is organized around a main CMakeLists.txt file in the root directory, with additional CMakeLists.txt files in each module directory.

```mermaid
graph TD
    subgraph "Main Build System"
        ROOT["Root CMakeLists.txt"]
        CMAKE_DIR["cmake/ Directory"]
        CLEANUP["Cleanup.cmake"]
        VERSION["SetVersion.cmake"]
        DEPS["CheckDependencies.cmake"]
        BUILD_NUM["BuildNumber.cmake"]
        PATHS["SanitizePaths.cmake"]
        WARNINGS["Warnings.cmake"]
        CPACK["CPackConfig.cmake"]
    end

    subgraph "Module Build Files"
        MOD_PF["powerflow/CMakeLists.txt"]
        MOD_RES["residential/CMakeLists.txt"]
        MOD_MARKET["market/CMakeLists.txt"]
        MOD_CLIMATE["climate/CMakeLists.txt"]
        MOD_TAPE["tape/CMakeLists.txt"]
        MOD_GEN["generators/CMakeLists.txt"]
        MOD_CONN["connection/CMakeLists.txt"]
        MOD_MYSQL["mysql/CMakeLists.txt"]
        MOD_ASSERT["assert/CMakeLists.txt"]
        MOD_COMM["commercial/CMakeLists.txt"]
        MOD_REL["reliability/CMakeLists.txt"]
        MOD_OPT["optimize/CMakeLists.txt"]
    end

    subgraph "Third-Party Libraries"
        SUPERLU["SuperLU"]
        JSONCPP["JsonCpp"]
        XERCES["Xerces-C"]
        HELICS["HELICS (Optional)"]
        MYSQL_LIB["MySQL (Optional)"]
        HDF5["HDF5 (Optional)"]
    end

    ROOT --> CMAKE_DIR
    CMAKE_DIR --> CLEANUP
    CMAKE_DIR --> VERSION
    CMAKE_DIR --> DEPS
    CMAKE_DIR --> BUILD_NUM
    CMAKE_DIR --> PATHS
    CMAKE_DIR --> WARNINGS
    CMAKE_DIR --> CPACK

    ROOT --> MOD_PF
    ROOT --> MOD_RES
    ROOT --> MOD_MARKET
    ROOT --> MOD_CLIMATE
    ROOT --> MOD_TAPE
    ROOT --> MOD_GEN
    ROOT --> MOD_CONN
    ROOT --> MOD_MYSQL
    ROOT --> MOD_ASSERT
    ROOT --> MOD_COMM
    ROOT --> MOD_REL
    ROOT --> MOD_OPT

    ROOT --> SUPERLU
    ROOT --> JSONCPP
    ROOT --> XERCES
    ROOT --> HELICS
    ROOT --> MYSQL_LIB
    ROOT --> HDF5
```

Sources: [CMakeLists.txt:1-104](), [CMakeLists.txt:280-341]()

## Configuration Options

GridLAB-D's build system provides several configuration options that can be set using CMake's `-D` flag.

### Core Build Options

| Option | Description | Default |
|--------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Build type (Debug, Release, RelWithDebInfo, MinSizeRel) | Debug |
| `CMAKE_INSTALL_PREFIX` | Installation directory | /usr/local (Linux/Mac), %ProgramFiles% (Windows) |
| `GLD_DO_CLEANUP` | Remove files from old build processes | OFF |
| `CMAKE_VERBOSE_MAKEFILE` | Output all build commands | OFF |
| `GLD_EXTRA_WARNINGS` | Enable additional compiler warnings | OFF |
| `GLD_CI_BUILD` | Indicates build is being performed by CI platform | OFF |

Sources: [CMakeLists.txt:5-29](), [README.md:54-68]()

### External Library Options

| Option | Description | Default |
|--------|-------------|---------|
| `GLD_USE_SUPERLU` | Use SuperLU for matrix operations | ON |
| `GLD_USE_EIGEN` | Use Eigen for matrix operations (not fully supported) | OFF |
| `GLD_USE_HELICS` | Enable HELICS co-simulation support | OFF |
| `GLD_HELICS_DIR` | Path to HELICS installation | "" |
| `GLD_USE_FNCS` | Enable FNCS co-simulation support | OFF |
| `GLD_FNCS_DIR` | Path to FNCS installation | "" |
| `GLD_USE_HDF5` | Enable HDF5 support | OFF |
| `GLD_USE_MYSQL` | Enable MySQL support | OFF |
| `GLD_MYSQL_DIR` | Path to MySQL installation | "" |

Sources: [CMakeLists.txt:54-64](), [README.md:69-77]()

## Module System

The build system compiles each module as a separate shared library. The main CMakeLists.txt file defines the list of modules to build:

```mermaid
graph TD
    subgraph "Core"
        CORE["gridlabd (Executable)"]
        SOLVERS["glsolvers"]
        ENGINE["glxengine"]
    end

    subgraph "Modules"
        ASSERT["assert"]
        CLIMATE["climate"]
        COMMERCIAL["commercial"]
        CONNECTION["connection"]
        GENERATORS["generators"]
        MARKET["market"]
        MYSQL["mysql"]
        OPTIMIZE["optimize"]
        POWERFLOW["powerflow"]
        RELIABILITY["reliability"]
        RESIDENTIAL["residential"]
        TAPE["tape"]
        TAPE_FILE["tape_file"]
        TAPE_PLOT["tape_plot"]
    end

    CORE --> ASSERT
    CORE --> CLIMATE
    CORE --> COMMERCIAL
    CORE --> CONNECTION
    CORE --> GENERATORS
    CORE --> MARKET
    CORE --> MYSQL
    CORE --> OPTIMIZE
    CORE --> POWERFLOW
    CORE --> RELIABILITY
    CORE --> RESIDENTIAL
    CORE --> TAPE
    CORE --> TAPE_FILE
    CORE --> TAPE_PLOT
    CORE --> SOLVERS
    CORE --> ENGINE
```

Sources: [CMakeLists.txt:169-186](), [CMakeLists.txt:324-367]()

Each module has its own CMakeLists.txt file that defines the source files and dependencies for that module. The module build files follow a common pattern:

1. Set the module name
2. Define the source files
3. Set compiler options
4. Link against required libraries
5. Set installation properties

Sources: [powerflow/CMakeLists.txt:1-156](), [residential/CMakeLists.txt:1-59](), [market/CMakeLists.txt:1-40]()

## Dependency Management

GridLAB-D has several dependencies that are managed by the build system:

### Required Dependencies

- **Xerces-C**: XML parsing library
- **SuperLU**: Sparse matrix solver (unless Eigen is used)
- **JsonCpp**: JSON parsing library (included as a submodule)

### Optional Dependencies

- **HELICS**: Co-simulation framework
- **FNCS**: Framework for Network Co-Simulation
- **MySQL**: Database connectivity
- **HDF5**: Hierarchical Data Format support

The build system checks for these dependencies and configures the build accordingly:

```mermaid
flowchart TD
    subgraph "Dependency Resolution"
        START["CMake Configuration"]
        CHECK_XERCES["Check for Xerces-C"]
        CHECK_SUPERLU["Check for SuperLU"]
        CHECK_HELICS["Check for HELICS"]
        CHECK_FNCS["Check for FNCS"]
        CHECK_MYSQL["Check for MySQL"]
        CHECK_HDF5["Check for HDF5"]
        CONFIG["Configure Build"]
    end

    START --> CHECK_XERCES
    START --> CHECK_SUPERLU
    START --> CHECK_HELICS
    START --> CHECK_FNCS
    START --> CHECK_MYSQL
    START --> CHECK_HDF5
    
    CHECK_XERCES --> |"Found"| CONFIG
    CHECK_XERCES --> |"Not Found"| DISABLE_XML["Disable XML Loading"]
    DISABLE_XML --> CONFIG
    
    CHECK_SUPERLU --> |"Enabled"| USE_SUPERLU["Use SuperLU"]
    CHECK_SUPERLU --> |"Disabled"| CHECK_EIGEN["Check for Eigen"]
    USE_SUPERLU --> CONFIG
    
    CHECK_EIGEN --> |"Found"| USE_EIGEN["Use Eigen"]
    CHECK_EIGEN --> |"Not Found"| ERROR["Build Error"]
    USE_EIGEN --> CONFIG
    
    CHECK_HELICS --> |"Enabled & Found"| USE_HELICS["Enable HELICS Support"]
    CHECK_HELICS --> |"Disabled or Not Found"| CONFIG
    USE_HELICS --> CONFIG
    
    CHECK_FNCS --> |"Enabled & Found"| USE_FNCS["Enable FNCS Support"]
    CHECK_FNCS --> |"Disabled or Not Found"| CONFIG
    USE_FNCS --> CONFIG
    
    CHECK_MYSQL --> |"Enabled & Found"| USE_MYSQL["Enable MySQL Support"]
    CHECK_MYSQL --> |"Disabled or Not Found"| CONFIG
    USE_MYSQL --> CONFIG
    
    CHECK_HDF5 --> |"Enabled & Found"| USE_HDF5["Enable HDF5 Support"]
    CHECK_HDF5 --> |"Disabled or Not Found"| CONFIG
    USE_HDF5 --> CONFIG
```

Sources: [CMakeLists.txt:54-76](), [CMakeLists.txt:284-313](), [connection/CMakeLists.txt:1-94](), [mysql/CMakeLists.txt:1-49](), [tape/CMakeLists.txt:1-71]()

## Platform-Specific Configuration

The build system includes platform-specific configurations for Windows, macOS, and Linux:

### Windows

For Windows builds, the system:
- Uses dlfcn-win32 for dynamic library loading
- Adds static linking flags
- Sets up Windows-specific libraries (ws2_32, wsock32)

### macOS and Linux

For Unix-like systems, the build system:
- Uses the system's dynamic library loading facilities
- Sets appropriate RPATH settings for shared libraries

Sources: [CMakeLists.txt:113-136]()

## Installation

The build system installs the following components:

1. **Binaries**: The main executable and module libraries
2. **Headers**: Core header files for module development
3. **Configuration files**: Runtime configuration files
4. **Sample models**: Example GLM files
5. **Documentation**: License and other documentation

The installation paths are configured based on the `CMAKE_INSTALL_PREFIX` variable.

Sources: [CMakeLists.txt:389-430]()

## Packaging

GridLAB-D includes support for creating installation packages using CPack:

### Windows Installer

For Windows, the build system can generate an installer using Inno Setup:

```mermaid
flowchart TD
    subgraph "Windows Packaging"
        ISS["gridlabd.iss / gridlabd-64.iss"]
        CPACK["CPackConfig.cmake"]
        INSTALLER["Windows Installer (.exe)"]
    end

    CPACK --> ISS
    ISS --> INSTALLER
```

Sources: [VS2005/gridlabd.iss:1-431](), [VS2005/gridlabd-64.iss:1-414](), [CMakeLists.txt:431]()

### Linux Packages

For Linux, the build system can generate:
- DEB packages for Debian-based distributions
- RPM packages for Red Hat-based distributions
- TGZ archives for generic installation

## Runtime Wrapper Scripts

The build system generates wrapper scripts that set up the environment for running GridLAB-D:

- **Linux/macOS**: A shell script (`gridlabd.sh`)
- **Windows**: A batch file (`gridlabd.bat`)

These scripts set up the necessary environment variables and paths to find libraries and resources.

Sources: [CMakeLists.txt:342-347](), [CMakeLists.txt:389-402]()

## Conclusion

The GridLAB-D build system provides a flexible and cross-platform way to build and install the software. By using CMake, it supports a wide range of platforms and configurations, making it easy to adapt to different environments and requirements.

For information about the module architecture that this build system compiles, see [Module Architecture](#1.2).

---

# Page: Module Architecture

# Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doxygen/doxygen-doc.vcproj](doxygen/doxygen-doc.vcproj)
- [doxygen/footer.html](doxygen/footer.html)
- [doxygen/gridlabd.conf](doxygen/gridlabd.conf)
- [gldcore/class.cpp](gldcore/class.cpp)
- [gldcore/class.h](gldcore/class.h)
- [gldcore/enduse.cpp](gldcore/enduse.cpp)
- [gldcore/enduse.h](gldcore/enduse.h)
- [gldcore/globals.h](gldcore/globals.h)
- [gldcore/gridlabd.h](gldcore/gridlabd.h)
- [gldcore/lock.cpp](gldcore/lock.cpp)
- [gldcore/object.h](gldcore/object.h)
- [gldcore/property.cpp](gldcore/property.cpp)
- [gldcore/property.h](gldcore/property.h)
- [gldcore/rt/about.htm](gldcore/rt/about.htm)
- [gldcore/rt/gridlabd.h](gldcore/rt/gridlabd.h)

</details>



This document describes the module architecture of GridLAB-D, which enables the core system to be extended with domain-specific functionality. The module system is the foundation for GridLAB-D's extensibility, allowing new simulation capabilities to be added without modifying the core codebase.

For information about specific modules like the Power Flow Module, see [Power Flow Module](#2).

## Overview of Module Architecture

GridLAB-D uses a modular architecture where the core framework provides fundamental services like object management, property handling, scheduling, and execution control. Domain-specific modules like Powerflow, Residential, Generators, and Market implement specialized functionality while adhering to common interfaces defined by the core.

The module architecture consists of several key components:
- Module registration and loading mechanism
- Class registration system
- Property publishing framework
- Object creation and management
- Synchronization interface

Sources: [gldcore/gridlabd.h:1-50](), [gldcore/gridlabd.h:80-120]()

## Module Registration and Loading

```mermaid
flowchart TD
    subgraph "Module Loading Process"
        A["Module File (.dll/.so)"] --> B["dlopen/LoadLibrary"]
        B --> C["Find init() function"]
        C --> D["Call init() with callbacks"]
        D --> E["Register classes"]
        E --> F["Define properties"]
    end

    subgraph "Core Components"
        CB["Callback Table"] --- D
        MM["Module Manager"] --- B
    end
```

When GridLAB-D loads a module, it:

1. Dynamically loads the module file (.dll on Windows, .so on Linux)
2. Locates the module's `init()` function
3. Calls the `init()` function, passing a callback table
4. The module registers its classes and their properties
5. The module becomes available for use in simulations

The callback table (`CALLBACKS` structure) provides the module with access to core functions, allowing it to interact with the simulation environment.

Sources: [gldcore/gridlabd.h:113-116](), [gldcore/gridlabd.h:340-341]()

## Class Registration System

```mermaid
flowchart TD
    subgraph "Class Registration"
        A["Module init()"] --> B["gl_register_class()"]
        B --> C["Create CLASS structure"]
        C --> D["Set class properties"]
        D --> E["Register class functions"]
    end

    subgraph "Class Structure"
        CS["CLASS"] --- |"contains"| PM["Property Map"]
        CS --- |"contains"| FM["Function Map"]
        CS --- |"contains"| PC["Pass Configuration"]
    end
```

Modules register classes using the `gl_register_class()` function. Each class is represented by a `CLASS` structure that contains:

- Class name and size
- Module reference
- Property map
- Function map
- Pass configuration (when the class's sync method is called)
- Parent class (for inheritance)

The class registration system enables the core to manage objects of different types uniformly while allowing specialized behavior for each class.

Sources: [gldcore/class.h:90-124](), [gldcore/class.cpp:427-482]()

## Property Publishing Framework

```mermaid
flowchart TD
    subgraph "Property Publishing"
        A["Class Registration"] --> B["PUBLISH_CLASS macros"]
        B --> C["gl_publish_variable()"]
        C --> D["Create PROPERTY structure"]
        D --> E["Add to class property map"]
    end

    subgraph "Property Structure"
        PS["PROPERTY"] --- |"contains"| PT["Property Type"]
        PS --- |"contains"| PA["Property Access"]
        PS --- |"contains"| PO["Property Offset"]
        PS --- |"contains"| PU["Property Unit"]
    end
```

Modules publish properties using macros like `PUBLISH_CLASS()` which ultimately call `gl_publish_variable()`. Each property is represented by a `PROPERTY` structure that contains:

- Property name and type
- Memory offset within the object
- Access flags (read/write/save/load)
- Unit information
- Description and keywords

The property publishing framework enables the core to access and manipulate object data without knowing the specific structure of each class.

Sources: [gldcore/gridlabd.h:159-176](), [gldcore/property.h:52-658]()

## Object Creation and Management

```mermaid
flowchart TD
    subgraph "Object Lifecycle"
        A["gl_create_object()"] --> B["Allocate memory"]
        B --> C["Initialize object header"]
        C --> D["Call class create()"]
        D --> E["Call class init()"]
        E --> F["Object synchronization"]
        F --> G["Object commit"]
        G --> H["Object finalize"]
    end

    subgraph "Object Structure"
        OH["OBJECT Header"] --- |"followed by"| OD["Object Data"]
        OH --- |"contains"| OC["Class pointer"]
        OH --- |"contains"| OR["Rank"]
        OH --- |"contains"| OT["Clock"]
    end
```

Objects in GridLAB-D consist of an `OBJECT` header followed by class-specific data. The object creation process involves:

1. Allocating memory for the object header and data
2. Initializing the object header (class, ID, name, etc.)
3. Calling the class's create function (if any)
4. Initializing the object with property values
5. Calling the class's init function

The object management system provides a uniform way to create, initialize, and manipulate objects of different classes.

Sources: [gldcore/object.h:73-100](), [gldcore/gridlabd.h:422-428]()

## Synchronization Interface

```mermaid
flowchart TD
    subgraph "Simulation Passes"
        PC["PASSCONFIG"] --> P1["PC_PRETOPDOWN"]
        PC --> P2["PC_BOTTOMUP"]
        PC --> P3["PC_POSTTOPDOWN"]
    end

    subgraph "Object Synchronization"
        S1["Core calls object_sync()"] --> S2["Determine pass type"]
        S2 --> S3["Call class sync() method"]
        S3 --> S4["Return next sync time"]
    end

    P1 --- S2
    P2 --- S2
    P3 --- S2
```

The synchronization interface is how modules participate in the simulation. Each class can specify which simulation passes it needs to be called on using the `PASSCONFIG` parameter:

- `PC_PRETOPDOWN`: First top-down pass
- `PC_BOTTOMUP`: Bottom-up pass
- `PC_POSTTOPDOWN`: Second top-down pass

During simulation, the core calls each object's sync method on the appropriate passes. The sync method returns the next time the object needs to be synchronized.

Sources: [gldcore/class.h:34-45](), [gldcore/gridlabd.h:28-31]()

## Module Communication

```mermaid
flowchart TD
    subgraph "Inter-Module Communication"
        A["Module A"] --> |"gl_get_object()"| B["Find object"]
        B --> C["gl_get_property()"]
        C --> D["gl_get_value()"]
        D --> E["Access object data"]
    end

    subgraph "Global Variables"
        GV["Global Variables"] --- |"gl_global_create()"| A
        GV --- |"gl_global_getvar()"| A
    end
```

Modules can communicate with each other through:

1. **Object References**: A module can find objects created by other modules using `gl_get_object()` and access their properties using `gl_get_property()` and `gl_get_value()`.

2. **Global Variables**: Modules can create and access global variables using `gl_global_create()` and `gl_global_getvar()`.

3. **Function Calls**: Modules can register functions that can be called by other modules using `gl_publish_function()`.

This communication framework allows modules to interact while maintaining loose coupling.

Sources: [gldcore/gridlabd.h:675-687](), [gldcore/globals.h:69-78]()

## Module Development Process

```mermaid
flowchart LR
    subgraph "Module Development"
        A["Create module source files"] --> B["Implement init() function"]
        B --> C["Register classes"]
        C --> D["Publish properties"]
        D --> E["Implement sync() method"]
        E --> F["Compile as shared library"]
    end
```

To develop a new module for GridLAB-D:

1. Create module source files
2. Implement the `init()` function that will be called when the module is loaded
3. Register classes using `gl_register_class()`
4. Publish properties using `PUBLISH_CLASS()` macros
5. Implement the sync method for each class
6. Compile the module as a shared library (.dll or .so)

A typical module init function looks like:

```c
EXPORT CLASS *init(CALLBACKS *fntable, MODULE *module, int argc, char *argv[])
{
    if (set_callback(fntable)==NULL)
    {
        errno = EINVAL;
        return NULL;
    }

    // Register classes
    my_class = gl_register_class(module, "my_class", sizeof(MY_CLASS), PC_BOTTOMUP);
    
    // Publish properties
    PUBLISH_CLASS(my_class, double, property1);
    PUBLISH_CLASS(my_class, complex, property2);
    
    // Return the first class registered
    return my_class;
}
```

Sources: [gldcore/gridlabd.h:139-154](), [gldcore/class.cpp:427-482]()

## Exception Handling

```mermaid
flowchart TD
    subgraph "Exception Handling"
        A["GL_TRY"] --> B["Protected code block"]
        B --> C{"Error?"}
        C -->|"Yes"| D["GL_THROW()"]
        C -->|"No"| E["Continue execution"]
        D --> F["GL_CATCH"]
        F --> G["Exception handler"]
        G --> H["GL_ENDCATCH"]
    end
```

GridLAB-D provides an exception handling mechanism for modules:

- `GL_TRY`: Begins a protected code block
- `GL_THROW()`: Throws an exception with a formatted message
- `GL_CATCH`: Catches an exception and provides access to the exception message
- `GL_ENDCATCH`: Ends the exception handling block

This mechanism allows modules to handle errors gracefully and provide meaningful error messages.

Sources: [gldcore/gridlabd.h:226-274]()

## Module Callbacks

The core provides a comprehensive set of callbacks that modules can use to interact with the simulation environment. These callbacks are organized into categories:

| Category | Description | Example Functions |
|----------|-------------|------------------|
| Output | Message output functions | `gl_output()`, `gl_error()`, `gl_warning()` |
| Object Management | Object creation and manipulation | `gl_create_object()`, `gl_set_value()` |
| Property Management | Property access and conversion | `gl_get_property()`, `gl_convert()` |
| Time Management | Time manipulation and conversion | `gl_parsetime()`, `gl_printtime()` |
| Random Number Generation | Random number generators | `gl_random_uniform()`, `gl_random_normal()` |
| Global Variables | Global variable access | `gl_global_create()`, `gl_global_getvar()` |
| Exception Handling | Exception management | `GL_TRY`, `GL_THROW()`, `GL_CATCH` |

These callbacks are provided to the module through the `CALLBACKS` structure passed to the module's `init()` function.

Sources: [gldcore/gridlabd.h:106-340](), [gldcore/object.h:106-339]()

## Module Inheritance

```mermaid
flowchart TD
    subgraph "Class Inheritance"
        A["Parent Class"] --> |"inherits"| B["Child Class"]
        B --> C["class_find_property_rec()"]
        C --> D["Search parent class properties"]
    end
```

GridLAB-D supports class inheritance, allowing a class to inherit properties from a parent class. When a class is registered, it can specify a parent class:

```c
child_class = gl_register_class(module, "child_class", sizeof(CHILD_CLASS), PC_BOTTOMUP);
child_class->parent = parent_class;
```

When a property is requested from an object, if the property is not found in the object's class, the system will search for the property in the parent class hierarchy using `class_find_property_rec()`.

Sources: [gldcore/class.cpp:151-175](), [gldcore/class.cpp:188-227]()

## Module Lifecycle

```mermaid
flowchart TD
    subgraph "Module Lifecycle"
        A["Load Module"] --> B["Call init()"]
        B --> C["Register classes"]
        C --> D["Create objects"]
        D --> E["Initialize objects"]
        E --> F["Simulation loop"]
        F --> G["Finalize objects"]
        G --> H["Unload module"]
    end

    subgraph "Simulation Loop"
        F1["Pretopdown pass"] --> F2["Bottomup pass"]
        F2 --> F3["Posttopdown pass"]
        F3 --> F4["Advance time"]
        F4 --> F1
    end
```

The lifecycle of a module in GridLAB-D consists of:

1. **Loading**: The module is dynamically loaded
2. **Initialization**: The module's `init()` function is called
3. **Class Registration**: The module registers its classes
4. **Object Creation**: Objects of the module's classes are created
5. **Object Initialization**: Objects are initialized with property values
6. **Simulation**: Objects participate in the simulation through their sync methods
7. **Finalization**: Objects are finalized when the simulation ends
8. **Unloading**: The module is unloaded

During the simulation, objects are synchronized according to their class's pass configuration.

Sources: [gldcore/gridlabd.h:10-33]()

## Conclusion

The module architecture of GridLAB-D provides a flexible and extensible framework for power system simulation. By defining clear interfaces for module registration, class definition, property publishing, and object synchronization, it enables the development of specialized modules that can work together seamlessly.

This architecture has allowed GridLAB-D to support a wide range of simulation capabilities, from power flow analysis to market simulation, residential load modeling, and more, all within a unified framework.

---

# Page: Power Flow Module

# Power Flow Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [powerflow/autotest/test_transformer_losses_FBS.glm](powerflow/autotest/test_transformer_losses_FBS.glm)
- [powerflow/autotest/test_transformer_losses_NR.glm](powerflow/autotest/test_transformer_losses_NR.glm)
- [powerflow/capacitor.cpp](powerflow/capacitor.cpp)
- [powerflow/capacitor.h](powerflow/capacitor.h)
- [powerflow/fault_check.cpp](powerflow/fault_check.cpp)
- [powerflow/fault_check.h](powerflow/fault_check.h)
- [powerflow/fuse.cpp](powerflow/fuse.cpp)
- [powerflow/fuse.h](powerflow/fuse.h)
- [powerflow/init.cpp](powerflow/init.cpp)
- [powerflow/line.cpp](powerflow/line.cpp)
- [powerflow/link.cpp](powerflow/link.cpp)
- [powerflow/link.h](powerflow/link.h)
- [powerflow/load.cpp](powerflow/load.cpp)
- [powerflow/load.h](powerflow/load.h)
- [powerflow/meter.cpp](powerflow/meter.cpp)
- [powerflow/meter.h](powerflow/meter.h)
- [powerflow/node.cpp](powerflow/node.cpp)
- [powerflow/node.h](powerflow/node.h)
- [powerflow/overhead_line.cpp](powerflow/overhead_line.cpp)
- [powerflow/powerflow.h](powerflow/powerflow.h)
- [powerflow/regulator.cpp](powerflow/regulator.cpp)
- [powerflow/regulator.h](powerflow/regulator.h)
- [powerflow/regulator_configuration.cpp](powerflow/regulator_configuration.cpp)
- [powerflow/regulator_configuration.h](powerflow/regulator_configuration.h)
- [powerflow/restoration.cpp](powerflow/restoration.cpp)
- [powerflow/restoration.h](powerflow/restoration.h)
- [powerflow/solver_nr.cpp](powerflow/solver_nr.cpp)
- [powerflow/solver_nr.h](powerflow/solver_nr.h)
- [powerflow/switch_object.cpp](powerflow/switch_object.cpp)
- [powerflow/switch_object.h](powerflow/switch_object.h)
- [powerflow/transformer.cpp](powerflow/transformer.cpp)
- [powerflow/transformer.h](powerflow/transformer.h)
- [powerflow/transformer_configuration.cpp](powerflow/transformer_configuration.cpp)
- [powerflow/transformer_configuration.h](powerflow/transformer_configuration.h)
- [powerflow/triplex_line.cpp](powerflow/triplex_line.cpp)
- [powerflow/triplex_load.cpp](powerflow/triplex_load.cpp)
- [powerflow/triplex_meter.cpp](powerflow/triplex_meter.cpp)
- [powerflow/triplex_meter.h](powerflow/triplex_meter.h)
- [powerflow/triplex_node.cpp](powerflow/triplex_node.cpp)
- [powerflow/underground_line.cpp](powerflow/underground_line.cpp)
- [powerflow/volt_var_control.cpp](powerflow/volt_var_control.cpp)
- [powerflow/volt_var_control.h](powerflow/volt_var_control.h)

</details>



The Power Flow Module is the core simulation engine for electrical distribution networks in GridLAB-D. It provides a comprehensive framework for modeling and analyzing power distribution systems, including components such as nodes, lines, transformers, loads, capacitors, regulators, and switches. This module implements multiple power flow solution methods and supports both steady-state and dynamic simulations.

## Purpose and Scope

This document covers the architecture, components, and functionality of the Power Flow Module. It explains how the module models electrical networks, solves power flow equations, and interacts with other GridLAB-D modules. For information about specific power flow components like transformers or capacitors, see their respective wiki pages.

## Architecture Overview

The Power Flow Module is structured around a network model consisting of nodes and links. Nodes represent connection points in the network where voltage and power are calculated, while links represent the connections between nodes, such as lines and transformers.

```mermaid
graph TD
    subgraph "Power Flow Module Core"
        PF["Power Flow Module"]
        SOLVERS["Solver Methods"]
        COMP["Network Components"]
    end

    PF --> SOLVERS
    PF --> COMP

    subgraph "Solver Methods"
        FBS["Forward-Backward Sweep"]
        NR["Newton-Raphson"]
    end

    subgraph "Network Components"
        NODES["Nodes"]
        LINKS["Links"]
    end

    SOLVERS --> FBS
    SOLVERS --> NR
    COMP --> NODES
    COMP --> LINKS

    subgraph "Node Types"
        NODE["Node"]
        TNODE["Triplex Node"]
        LOAD["Load"]
        CAP["Capacitor"]
        METER["Meter"]
        TMETER["Triplex Meter"]
    end

    subgraph "Link Types"
        LINK["Link"]
        LINE["Line"]
        TRANS["Transformer"]
        REG["Regulator"]
        SWITCH["Switch"]
        FUSE["Fuse"]
    end

    NODES --> NODE
    NODES --> TNODE
    NODES --> LOAD
    NODES --> CAP
    NODES --> METER
    NODES --> TMETER

    LINKS --> LINK
    LINKS --> LINE
    LINKS --> TRANS
    LINKS --> REG
    LINKS --> SWITCH
    LINKS --> FUSE
```

Sources: [powerflow/node.cpp:1-48](), [powerflow/link.cpp:1-88](), [powerflow/init.cpp:1-48]()

## Core Classes

The Power Flow Module is built around two primary abstract classes:

1. **Node** - Represents points in the network where voltage and power are calculated
2. **Link** - Represents connections between nodes with specific electrical characteristics

### Node Class

The `node` class is the base class for all node objects in the power flow module. It represents a point in the electrical network where voltage and power are calculated.

```mermaid
classDiagram
    class node {
        +voltage[3]
        +current[3]
        +power[3]
        +shunt[3]
        +bustype
        +phases
        +nominal_voltage
        +create()
        +init()
        +isa()
    }
    
    class triplex_node {
        +voltage1
        +voltage2
        +voltageN
        +current1
        +current2
        +currentN
    }
    
    class load {
        +constant_power[3]
        +constant_current[3]
        +constant_impedance[3]
    }
    
    class capacitor {
        +phases_connected
        +switchA_state
        +switchB_state
        +switchC_state
        +control
    }
    
    node <|-- triplex_node
    node <|-- load
    node <|-- capacitor
    node <|-- meter
    triplex_node <|-- triplex_meter
    triplex_node <|-- triplex_load
```

Sources: [powerflow/node.cpp:88-258](), [powerflow/node.h:1-46]()

The `node` class maintains the following key properties:

- **Voltage** - Complex voltage for each phase
- **Current** - Complex current injection for each phase
- **Power** - Complex power injection for each phase
- **Shunt** - Complex shunt admittance for each phase
- **Bustype** - Type of bus (PQ, PV, SWING, or SWING_PQ)
- **Phases** - Phases present at this node

Sources: [powerflow/node.cpp:116-236]()

### Link Class

The `link_object` class is the base class for all link objects in the power flow module. It represents a connection between two nodes with specific electrical characteristics.

```mermaid
classDiagram
    class link_object {
        +from
        +to
        +status
        +power_in
        +power_out
        +power_losses
        +create()
        +init()
        +isa()
    }
    
    class transformer {
        +configuration
        +tap[3]
    }
    
    class line {
        +length
        +configuration
    }
    
    class switch_object {
        +phase_A_state
        +phase_B_state
        +phase_C_state
    }
    
    class regulator {
        +configuration
        +tap_A
        +tap_B
        +tap_C
    }
    
    link_object <|-- transformer
    link_object <|-- line
    link_object <|-- switch_object
    link_object <|-- regulator
    link_object <|-- fuse
```

Sources: [powerflow/link.cpp:101-209](), [powerflow/link.h:1-27]()

The `link_object` class maintains the following key properties:

- **From** - Reference to the "from" node
- **To** - Reference to the "to" node
- **Status** - Link status (OPEN or CLOSED)
- **Power_in** - Complex power flowing into the link
- **Power_out** - Complex power flowing out of the link
- **Power_losses** - Complex power losses in the link

Sources: [powerflow/link.cpp:120-196]()

## Power Flow Solvers

The Power Flow Module implements multiple solver methods to calculate the voltage and power flow in the network.

```mermaid
graph TD
    subgraph "Solver Methods"
        SM["solver_method"]
        SM --> FBS["Forward-Backward Sweep (FBS)"]
        SM --> NR["Newton-Raphson (NR)"]
    end

    subgraph "NR Solver Algorithm"
        NRA["NR_solver_algorithm"]
        NRA --> TCIM["Traditional Current Injection Method (TCIM)"]
        NRA --> FPI["Fixed-Point Iteration (FPI)"]
    end

    subgraph "Matrix Solver Method"
        MSM["matrix_solver_method"]
        MSM --> SLU["SuperLU"]
        MSM --> EXT["External"]
    end

    NR --> NRA
    NR --> MSM
```

Sources: [powerflow/init.cpp:70-78](), [powerflow/solver_nr.cpp:1-33]()

### Newton-Raphson Solver

The Newton-Raphson (NR) solver is the most robust solver method in the Power Flow Module. It uses an iterative approach to solve the nonlinear power flow equations.

Key features of the NR solver:

1. **Current Injection Method** - Formulates the power flow problem in terms of current injections
2. **Jacobian Matrix** - Builds and updates the Jacobian matrix at each iteration
3. **SuperLU Integration** - Uses SuperLU for efficient sparse matrix operations
4. **Multi-Island Support** - Can handle multiple electrically isolated networks

The NR solver algorithm can be configured to use either:
- **Traditional Current Injection Method (TCIM)** - The default method
- **Fixed-Point Iteration (FPI)** - An alternative method that may converge faster in some cases

Sources: [powerflow/solver_nr.cpp:312-587](), [powerflow/init.cpp:75-78]()

### Forward-Backward Sweep Solver

The Forward-Backward Sweep (FBS) solver is a simpler solver method that works well for radial distribution networks. It uses an iterative approach that alternates between:

1. **Forward Sweep** - Updates voltages from the source to the end nodes
2. **Backward Sweep** - Updates currents from the end nodes back to the source

The FBS solver is faster than the NR solver for radial networks but may not converge for meshed networks.

Sources: [powerflow/init.cpp:70-74]()

## Network Components

### Nodes and Buses

Nodes represent connection points in the network where voltage and power are calculated. The Power Flow Module includes several specialized node types:

1. **Node** - Basic node with three-phase support
2. **Triplex Node** - Specialized node for single-phase center-tapped transformers
3. **Load** - Node with constant power, current, and impedance loads
4. **Capacitor** - Node with switchable capacitor banks
5. **Meter** - Node with metering capabilities

Each node has a bustype that determines how it's treated in the power flow solution:

- **PQ** - Constant power node (most common)
- **PV** - Constant voltage magnitude node (typically generators)
- **SWING** - Reference node with fixed voltage magnitude and angle
- **SWING_PQ** - Swing bus that can transition to PQ mode

Sources: [powerflow/node.cpp:106-112](), [powerflow/node.h:31-46]()

### Links

Links represent connections between nodes with specific electrical characteristics. The Power Flow Module includes several specialized link types:

1. **Line** - Overhead or underground line with distributed parameters
2. **Transformer** - Two-winding transformer with various connection types
3. **Regulator** - Voltage regulator with tap changing capabilities
4. **Switch** - Switchable connection between nodes
5. **Fuse** - Protective device that opens when current exceeds a threshold

Each link connects two nodes and has specific electrical parameters that determine its behavior in the power flow solution.

Sources: [powerflow/link.cpp:120-146](), [powerflow/link.h:15-26]()

## Transformer Modeling

Transformers are modeled as links with complex admittance matrices that represent the electrical characteristics of the transformer.

```mermaid
graph TD
    subgraph "Transformer Components"
        TRANS["transformer"]
        TCONF["transformer_configuration"]
    end

    TRANS --> TCONF

    subgraph "Configuration Parameters"
        CONN["connect_type"]
        KVA["kVA_rating"]
        VPRI["V_primary"]
        VSEC["V_secondary"]
        IMP["impedance"]
        SHUNT["shunt_impedance"]
    end

    TCONF --> CONN
    TCONF --> KVA
    TCONF --> VPRI
    TCONF --> VSEC
    TCONF --> IMP
    TCONF --> SHUNT

    subgraph "Connection Types"
        WYE["WYE_WYE"]
        DELTA["DELTA_DELTA"]
        DGWYE["DELTA_GWYE"]
        SPLIT["SINGLE_PHASE_CENTER_TAPPED"]
    end

    CONN --> WYE
    CONN --> DELTA
    CONN --> DGWYE
    CONN --> SPLIT
```

Sources: [powerflow/transformer.cpp:33-87](), [powerflow/transformer_configuration.cpp:1-22]()

The transformer model supports various connection types:

1. **WYE_WYE** - Wye-wye connected transformer
2. **DELTA_DELTA** - Delta-delta connected transformer
3. **DELTA_GWYE** - Delta-grounded wye connected transformer
4. **SINGLE_PHASE_CENTER_TAPPED** - Single-phase center-tapped transformer (triplex)

For each connection type, the transformer model builds appropriate admittance matrices that represent the electrical characteristics of the transformer.

Sources: [powerflow/transformer.cpp:218-510]()

## Voltage Regulation

The Power Flow Module includes several components for voltage regulation:

1. **Capacitor** - Switchable capacitor banks for reactive power compensation
2. **Regulator** - Voltage regulator with tap changing capabilities
3. **Volt-VAR Control** - Integrated voltage and reactive power control

### Capacitor Control

Capacitors can be controlled in several ways:

1. **MANUAL** - Manual switching
2. **VOLT** - Voltage-based control
3. **VAR** - Reactive power-based control
4. **CURRENT** - Current-based control
5. **VARVOLT** - Combined voltage and reactive power control

```mermaid
graph TD
    subgraph "Capacitor Control"
        CAP["capacitor"]
        CTRL["control"]
    end

    CAP --> CTRL

    subgraph "Control Modes"
        MAN["MANUAL"]
        VOLT["VOLT"]
        VAR["VAR"]
        CURR["CURRENT"]
        VARVOLT["VARVOLT"]
    end

    CTRL --> MAN
    CTRL --> VOLT
    CTRL --> VAR
    CTRL --> CURR
    CTRL --> VARVOLT

    subgraph "Control Parameters"
        VHI["voltage_set_high"]
        VLO["voltage_set_low"]
        VARHI["VAr_set_high"]
        VARLO["VAr_set_low"]
        DELAY["time_delay"]
        DWELL["dwell_time"]
    end

    VOLT --> VHI
    VOLT --> VLO
    VAR --> VARHI
    VAR --> VARLO
    CTRL --> DELAY
    CTRL --> DWELL
```

Sources: [powerflow/capacitor.cpp:30-111](), [powerflow/capacitor.h:1-14]()

### Regulator Control

Regulators use tap changing transformers to maintain voltage within specified limits. They can be controlled in several ways:

1. **MANUAL** - Manual tap changing
2. **OUTPUT_VOLTAGE** - Control based on the regulator's output voltage
3. **REMOTE_NODE** - Control based on the voltage at a remote node
4. **LINE_DROP_COMP** - Line drop compensation control

```mermaid
graph TD
    subgraph "Regulator Control"
        REG["regulator"]
        RCONF["regulator_configuration"]
    end

    REG --> RCONF

    subgraph "Control Modes"
        MAN["MANUAL"]
        OUT["OUTPUT_VOLTAGE"]
        REM["REMOTE_NODE"]
        LDC["LINE_DROP_COMP"]
    end

    RCONF --> MAN
    RCONF --> OUT
    RCONF --> REM
    RCONF --> LDC

    subgraph "Control Parameters"
        BAND["band_width"]
        VREG["regulation"]
        DELAY["time_delay"]
        CT["CT_ratio"]
        PT["PT_ratio"]
    end

    RCONF --> BAND
    RCONF --> VREG
    RCONF --> DELAY
    RCONF --> CT
    RCONF --> PT
```

Sources: [powerflow/regulator.cpp:23-72]()

## Fault Handling and Reliability

The Power Flow Module includes components for fault handling and reliability analysis:

1. **Fault Check** - Identifies and handles faults in the network
2. **Switch** - Can be used to isolate faulted sections
3. **Fuse** - Opens when current exceeds a threshold
4. **Recloser** - Automatically recloses after a fault

```mermaid
graph TD
    subgraph "Fault Handling"
        FC["fault_check"]
        SW["switch_object"]
        FUSE["fuse"]
        REC["recloser"]
    end

    FC --> SW
    FC --> FUSE
    FC --> REC

    subgraph "Fault Check Modes"
        SINGLE["SINGLE"]
        ONCHANGE["ONCHANGE"]
        ALL["ALL"]
        DEBUG["SINGLE_DEBUG"]
    end

    FC --> SINGLE
    FC --> ONCHANGE
    FC --> ALL
    FC --> DEBUG
```

Sources: [powerflow/fault_check.cpp:18-52](), [powerflow/switch_object.cpp:25-86]()

## Deltamode and Dynamic Simulation

The Power Flow Module supports dynamic simulation through the "deltamode" feature, which allows for sub-second time steps and detailed transient analysis.

Key features of deltamode:

1. **Inrush Calculations** - Models inrush currents in transformers and lines
2. **Frequency Dependence** - Models frequency-dependent impedances
3. **Generator Dynamics** - Interfaces with generator dynamic models
4. **Fault Analysis** - Detailed fault analysis with sub-second resolution

```mermaid
graph TD
    subgraph "Deltamode Features"
        DM["enable_subsecond_models"]
        INRUSH["enable_inrush"]
        FREQ["enable_frequency_dependence"]
        TS["deltamode_timestep"]
    end

    DM --> INRUSH
    DM --> FREQ
    DM --> TS

    subgraph "Integration Methods"
        TRAP["TRAPEZOIDAL"]
        BE["BACKWARD_EULER"]
    end

    INRUSH --> TRAP
    INRUSH --> BE
```

Sources: [powerflow/init.cpp:98-111]()

## Initialization and Configuration

The Power Flow Module is initialized through the `init.cpp` file, which registers all the module's classes and global variables.

Key global variables:

1. **solver_method** - Specifies the solver method (FBS, NR)
2. **NR_solver_algorithm** - Specifies the NR solver algorithm (TCIM, FPI)
3. **nominal_frequency** - Specifies the nominal system frequency
4. **require_voltage_control** - Enables voltage control requirements
5. **enable_subsecond_models** - Enables deltamode for dynamic simulation

Sources: [powerflow/init.cpp:57-120]()

## Conclusion

The Power Flow Module is the core simulation engine for electrical distribution networks in GridLAB-D. It provides a comprehensive framework for modeling and analyzing power distribution systems, with support for both steady-state and dynamic simulations. The module's flexible architecture allows for various solver methods and component models, making it suitable for a wide range of power system studies.

---

# Page: Network Model

# Network Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [powerflow/autotest/data_SPIM_Vset.player](powerflow/autotest/data_SPIM_Vset.player)
- [powerflow/autotest/test_SPIM.glm](powerflow/autotest/test_SPIM.glm)
- [powerflow/autotest/test_SPIM_triplex.glm](powerflow/autotest/test_SPIM_triplex.glm)
- [powerflow/autotest/test_transformer_losses_FBS.glm](powerflow/autotest/test_transformer_losses_FBS.glm)
- [powerflow/autotest/test_transformer_losses_NR.glm](powerflow/autotest/test_transformer_losses_NR.glm)
- [powerflow/fault_check.cpp](powerflow/fault_check.cpp)
- [powerflow/fault_check.h](powerflow/fault_check.h)
- [powerflow/fuse.cpp](powerflow/fuse.cpp)
- [powerflow/fuse.h](powerflow/fuse.h)
- [powerflow/init.cpp](powerflow/init.cpp)
- [powerflow/line.cpp](powerflow/line.cpp)
- [powerflow/link.cpp](powerflow/link.cpp)
- [powerflow/link.h](powerflow/link.h)
- [powerflow/load.cpp](powerflow/load.cpp)
- [powerflow/load.h](powerflow/load.h)
- [powerflow/meter.cpp](powerflow/meter.cpp)
- [powerflow/meter.h](powerflow/meter.h)
- [powerflow/motor.cpp](powerflow/motor.cpp)
- [powerflow/motor.h](powerflow/motor.h)
- [powerflow/node.cpp](powerflow/node.cpp)
- [powerflow/node.h](powerflow/node.h)
- [powerflow/overhead_line.cpp](powerflow/overhead_line.cpp)
- [powerflow/powerflow.h](powerflow/powerflow.h)
- [powerflow/restoration.cpp](powerflow/restoration.cpp)
- [powerflow/restoration.h](powerflow/restoration.h)
- [powerflow/solver_nr.cpp](powerflow/solver_nr.cpp)
- [powerflow/solver_nr.h](powerflow/solver_nr.h)
- [powerflow/switch_object.cpp](powerflow/switch_object.cpp)
- [powerflow/switch_object.h](powerflow/switch_object.h)
- [powerflow/transformer.cpp](powerflow/transformer.cpp)
- [powerflow/transformer.h](powerflow/transformer.h)
- [powerflow/transformer_configuration.cpp](powerflow/transformer_configuration.cpp)
- [powerflow/transformer_configuration.h](powerflow/transformer_configuration.h)
- [powerflow/triplex_line.cpp](powerflow/triplex_line.cpp)
- [powerflow/triplex_load.cpp](powerflow/triplex_load.cpp)
- [powerflow/triplex_meter.cpp](powerflow/triplex_meter.cpp)
- [powerflow/triplex_meter.h](powerflow/triplex_meter.h)
- [powerflow/triplex_node.cpp](powerflow/triplex_node.cpp)
- [powerflow/underground_line.cpp](powerflow/underground_line.cpp)

</details>



## Purpose and Scope

This document describes the network model used in GridLAB-D's powerflow module, focusing on the core components that represent the electrical distribution system. The network model is built around nodes and links, which form the foundation of the power flow calculations. This page covers the structure and relationships of these components, their properties, and how they interact to model electrical networks.

For information about power flow solvers that operate on this network model, see [Power Flow Solvers](#2.2).

## Network Model Overview

The GridLAB-D powerflow module represents electrical distribution networks as a collection of interconnected nodes and links. This graph-based representation allows for modeling complex electrical networks with various components.

```mermaid
graph TD
    subgraph "Network Model Core Components"
        N["Node"] --- L["Link"]
        N --- SN["Specialized Nodes"]
        L --- SL["Specialized Links"]
        
        SN --- M["Meter"]
        SN --- L1["Load"]
        SN --- TN["Triplex_Node"]
        
        SL --- T["Transformer"]
        SL --- OL["Overhead_Line"]
        SL --- UL["Underground_Line"]
        SL --- SW["Switch"]
        SL --- F["Fuse"]
        
        TN --- TM["Triplex_Meter"]
        TN --- TL["Triplex_Load"]
    end
```

Sources: [powerflow/node.cpp:1-48](), [powerflow/link.cpp:1-88](), [powerflow/init.cpp:122-169]()

## Node Class

The node class is one of the fundamental building blocks of the powerflow network model. Nodes represent connection points in the electrical network where voltage and current values are calculated.

### Node Properties and Functions

Nodes have the following key properties:

- **Voltage**: Complex voltages for each phase (A, B, C)
- **Current**: Complex current injections for each phase
- **Power**: Complex power injections for each phase
- **Shunt**: Complex shunt admittance values
- **Bustype**: Defines the node type (PQ, PV, SWING, or SWING_PQ)
- **Phases**: Defines which phases are present at the node

```mermaid
classDiagram
    class node {
        +bustype: enum
        +phases: set
        +nominal_voltage: double
        +voltage[3]: complex
        +current[3]: complex
        +power[3]: complex
        +shunt[3]: complex
        +isa(char* classname): int
        +create(): int
        +init(OBJECT* parent): int
    }
```

Sources: [powerflow/node.cpp:87-407](), [powerflow/node.h:1-47]()

### Node Types

Nodes are classified into different types based on their role in power flow calculations:

| Node Type | Description | Power Flow Role |
|-----------|-------------|----------------|
| PQ | Load bus | Fixed real and reactive power |
| PV | Generator bus | Fixed real power and voltage magnitude |
| SWING | Reference bus | Fixed voltage magnitude and angle |
| SWING_PQ | Hybrid bus | Can switch between SWING and PQ modes |

Sources: [powerflow/node.cpp:105-111](), [powerflow/node.h:34-39]()

### Specialized Node Types

Several specialized node types inherit from the base node class:

1. **Load**: Represents static loads with constant power, constant current, and constant impedance components
2. **Meter**: Extends node functionality to measure and record power flow values
3. **Triplex_Node**: Specialized node for single-phase center-tapped (split-phase) connections

```mermaid
graph TD
    subgraph "Node Inheritance Hierarchy"
        N["node"] --> L["load"]
        N --> M["meter"]
        N --> TN["triplex_node"]
        
        TN --> TM["triplex_meter"]
        TN --> TL["triplex_load"]
        
        M --> SM["substation"]
    end
```

Sources: [powerflow/node.cpp:87-89](), [powerflow/load.cpp:22-23](), [powerflow/meter.cpp:44-51](), [powerflow/triplex_node.cpp:20-25]()

## Link Class

The link class represents connections between nodes in the electrical network. Links model various types of equipment that connect nodes, such as lines, transformers, and switches.

### Link Properties and Functions

Links have the following key properties:

- **From/To**: Pointers to the connected nodes
- **Status**: Defines whether the link is open or closed
- **Power**: Complex power flow through the link
- **Current**: Complex current flow through the link
- **Configuration**: Link-specific configuration parameters

```mermaid
classDiagram
    class link_object {
        +status: enumeration
        +from: object
        +to: object
        +power_in: complex
        +power_out: complex
        +current_in[3]: complex
        +current_out[3]: complex
        +isa(char* classname): int
        +create(): int
        +init(OBJECT* parent): int
    }
```

Sources: [powerflow/link.cpp:108-209](), [powerflow/link.h:15-26]()

### Specialized Link Types

Several specialized link types inherit from the base link class:

1. **Transformer**: Models voltage transformation between different voltage levels
2. **Overhead_Line**: Models overhead transmission and distribution lines
3. **Underground_Line**: Models underground cables
4. **Switch**: Models switchable connections that can be opened or closed
5. **Fuse**: Models protective devices that open when current exceeds a threshold

```mermaid
graph TD
    subgraph "Link Inheritance Hierarchy"
        L["link_object"] --> T["transformer"]
        L --> OL["overhead_line"]
        L --> UL["underground_line"]
        L --> SW["switch_object"]
        L --> F["fuse"]
        L --> TL["triplex_line"]
        L --> R["regulator"]
        L --> SR["series_reactor"]
    end
```

Sources: [powerflow/link.cpp:101-102](), [powerflow/transformer.cpp:33-38](), [powerflow/switch_object.cpp:25-30](), [powerflow/init.cpp:122-169]()

## Network Connectivity

The network model establishes connectivity through the from/to relationship between links and nodes. Each link connects two nodes, creating a graph structure that represents the electrical network.

```mermaid
graph LR
    subgraph "Network Connectivity"
        N1["Node 1"] --- L1["Link 1"] --- N2["Node 2"]
        N2 --- L2["Link 2"] --- N3["Node 3"]
        N2 --- L3["Link 3"] --- N4["Node 4"]
        N4 --- L4["Link 4"] --- N5["Node 5"]
    end
```

Sources: [powerflow/link.cpp:292-307](), [powerflow/node.cpp:559-560]()

### Phase Connectivity

The powerflow module supports multi-phase modeling with phases A, B, C, and S (for split-phase connections). Phase connectivity is tracked at both nodes and links to ensure proper power flow calculations.

```mermaid
graph TD
    subgraph "Phase Connectivity"
        N1["Node (ABC)"] --- L1["Link (ABC)"] --- N2["Node (ABC)"]
        N2 --- L2["Link (A)"] --- N3["Node (A)"]
        N2 --- L3["Link (BC)"] --- N4["Node (BC)"]
        N4 --- L4["Link (BC)"] --- N5["Node (BC)"]
    end
```

Sources: [powerflow/link.cpp:479-556](), [powerflow/node.cpp:416-429]()

## Special Network Components

### Triplex Systems

Triplex systems model single-phase center-tapped (split-phase) connections commonly used in residential distribution systems. They consist of:

- **Triplex_Node**: Node with phases 1, 2, and N (neutral)
- **Triplex_Meter**: Specialized meter for triplex connections
- **Triplex_Load**: Specialized load for triplex connections
- **Triplex_Line**: Specialized link for triplex connections

```mermaid
graph TD
    subgraph "Triplex System"
        TN["triplex_node"] --- TL["triplex_line"] --- TN2["triplex_node"]
        TN --- TM["triplex_meter"] --- TLD["triplex_load"]
    end
```

Sources: [powerflow/triplex_node.cpp:20-25](), [powerflow/triplex_meter.cpp:46-52](), [powerflow/triplex_load.cpp:19-21](), [powerflow/triplex_line.cpp:9-13]()

### Transformers

Transformers are specialized links that model voltage transformation between different voltage levels. They support various connection types:

- **Wye-Wye**: Standard three-phase transformer
- **Delta-Wye**: Three-phase transformer with delta primary and wye secondary
- **Delta-Delta**: Three-phase transformer with delta connections on both sides
- **Split-Phase**: Single-phase center-tapped transformer for residential connections

```mermaid
graph TD
    subgraph "Transformer Types"
        T["transformer"] --- WY["Wye-Wye"]
        T --- DY["Delta-Wye"]
        T --- DD["Delta-Delta"]
        T --- SP["Split-Phase"]
    end
```

Sources: [powerflow/transformer.cpp:164-170](), [powerflow/transformer_configuration.cpp:23-32]()

## Network Model in Solvers

The network model interacts with different solver methods in the powerflow module:

1. **Forward-Backward Sweep (FBS)**: For radial networks
2. **Newton-Raphson (NR)**: For meshed networks

### Newton-Raphson Solver Integration

For the Newton-Raphson solver, the network model is converted into matrices for power flow calculations:

```mermaid
graph TD
    subgraph "NR Solver Integration"
        NM["Network Model"] --> BD["BUSDATA Array"]
        NM --> BRD["BRANCHDATA Array"]
        BD --> YM["Y-Matrix Construction"]
        BRD --> YM
        YM --> NRS["NR Solver Calculations"]
    end
```

Sources: [powerflow/solver_nr.cpp:319-587](), [powerflow/solver_nr.h:11-56]()

### Bus Data Structure

The Newton-Raphson solver uses a BUSDATA structure to represent nodes:

```
typedef struct {
    int type;                  // bus type (PQ, PV, SWING)
    unsigned char phases;      // phases present
    complex *V;                // bus voltage
    complex *S;                // constant power
    complex *Y;                // constant admittance
    complex *I;                // constant current
    unsigned int Matrix_Loc;   // location in the matrix
    double max_volt_error;     // convergence criteria
    char *name;                // original name
    OBJECT *obj;               // link to original object
    int island_number;         // island this bus belongs to
} BUSDATA;
```

Sources: [powerflow/solver_nr.h:11-56]()

### Branch Data Structure

The Newton-Raphson solver uses a BRANCHDATA structure to represent links:

```
typedef struct {
    complex *Yfrom;            // branch admittance of from side
    complex *Yto;              // branch admittance of to side
    int from;                  // index into bus data
    int to;                    // index into bus data
    unsigned char phases;      // phases present
    OBJECT *obj;               // link to original object
    int island_number;         // island this branch belongs to
} BRANCHDATA;
```

Sources: [powerflow/solver_nr.h:58-73]()

## Multi-Island Support

The network model supports multiple electrical islands (separate electrical networks) through island detection and tracking:

```mermaid
graph TD
    subgraph "Multi-Island Support"
        FC["fault_check"] --> ID["Island Detection"]
        ID --> I1["Island 1"]
        ID --> I2["Island 2"]
        ID --> I3["Island 3"]
        I1 --> S1["Solver for Island 1"]
        I2 --> S2["Solver for Island 2"]
        I3 --> S3["Solver for Island 3"]
    end
```

Sources: [powerflow/fault_check.cpp:109-177](), [powerflow/solver_nr.cpp:410-574]()

## Conclusion

The network model in GridLAB-D's powerflow module provides a flexible framework for representing electrical distribution systems. The node-link structure allows for modeling various components and configurations, from simple radial systems to complex meshed networks. The model supports both balanced and unbalanced systems, as well as specialized components like triplex systems for residential distribution.

---

# Page: Power Flow Solvers

# Power Flow Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS2005/CBLAS.vcproj](VS2005/CBLAS.vcproj)
- [VS2005/gridlabd.sln](VS2005/gridlabd.sln)
- [VS2005/superLU_MT.vcproj](VS2005/superLU_MT.vcproj)
- [powerflow/autotest/test_powerflow_triplex_load.glm](powerflow/autotest/test_powerflow_triplex_load.glm)
- [powerflow/fault_check.cpp](powerflow/fault_check.cpp)
- [powerflow/fault_check.h](powerflow/fault_check.h)
- [powerflow/init.cpp](powerflow/init.cpp)
- [powerflow/link.cpp](powerflow/link.cpp)
- [powerflow/link.h](powerflow/link.h)
- [powerflow/load.cpp](powerflow/load.cpp)
- [powerflow/load.h](powerflow/load.h)
- [powerflow/meter.cpp](powerflow/meter.cpp)
- [powerflow/meter.h](powerflow/meter.h)
- [powerflow/node.cpp](powerflow/node.cpp)
- [powerflow/node.h](powerflow/node.h)
- [powerflow/powerflow.h](powerflow/powerflow.h)
- [powerflow/powerflow.vcproj](powerflow/powerflow.vcproj)
- [powerflow/restoration.cpp](powerflow/restoration.cpp)
- [powerflow/restoration.h](powerflow/restoration.h)
- [powerflow/solver_nr.cpp](powerflow/solver_nr.cpp)
- [powerflow/solver_nr.h](powerflow/solver_nr.h)
- [powerflow/switch_object.cpp](powerflow/switch_object.cpp)
- [powerflow/switch_object.h](powerflow/switch_object.h)
- [powerflow/triplex_load.cpp](powerflow/triplex_load.cpp)
- [powerflow/triplex_meter.cpp](powerflow/triplex_meter.cpp)
- [powerflow/triplex_meter.h](powerflow/triplex_meter.h)
- [powerflow/triplex_node.cpp](powerflow/triplex_node.cpp)

</details>



This document describes the power flow solvers implemented in GridLAB-D's powerflow module. These solvers are responsible for calculating the steady-state voltage and current values throughout the electrical distribution system being simulated. For information about the network model itself, see [Network Model](#2.1).

## Overview

GridLAB-D supports three different power flow solution methods, each with different characteristics, capabilities, and limitations:

1. **Forward-Backward Sweep (FBS)** - A simple, fast solver for radial distribution systems
2. **Gauss-Seidel (GS)** - A deprecated solver that is no longer supported
3. **Newton-Raphson (NR)** - A robust solver that can handle both radial and meshed networks

The solver method is selected using the global variable `solver_method` which can be set in the GLM file:

```
#set solver_method=NR
```

Sources: [powerflow/init.cpp:70-74]()

## Solver Selection

The following table summarizes the key characteristics of each solver:

| Solver | Network Types | Convergence | Speed | Complexity | Status |
|--------|---------------|-------------|-------|------------|--------|
| Forward-Backward Sweep (FBS) | Radial only | Good for radial systems | Fast | Low | Supported |
| Gauss-Seidel (GS) | Any | Slow | Moderate | Moderate | Deprecated |
| Newton-Raphson (NR) | Any | Excellent | Moderate | High | Supported |

The Newton-Raphson solver is the most versatile and robust, supporting both radial and meshed networks, and is the recommended solver for most applications. It also supports advanced features like fault analysis, island detection, and deltamode (dynamic) simulations.

Sources: [powerflow/init.cpp:70-74](), [powerflow/solver_nr.cpp:312-318]()

## Newton-Raphson Solver

The Newton-Raphson solver is the most advanced power flow solver in GridLAB-D. It uses an iterative approach to solve the nonlinear power flow equations.

### NR Solver Algorithms

The Newton-Raphson solver supports two different algorithms:

1. **Traditional Current Injection Method (TCIM)** - The default algorithm
2. **Fixed-Point Iteration (FPI)** - An alternative algorithm that may be more efficient for certain types of systems

The algorithm can be selected using the global variable `NR_solver_algorithm`:

```
#set NR_solver_algorithm=FPI
```

Sources: [powerflow/init.cpp:75-78](), [powerflow/solver_nr.cpp:561-583]()

### Diagram: Newton-Raphson Solver Process

```mermaid
flowchart TD
    Start["Start NR Solver"] --> Init["Initialize voltages and admittance matrix"]
    Init --> AdmitUpdate["Update admittance matrix (NR_admittance_update)"]
    AdmitUpdate --> ComputeLoad["Compute load values"]
    ComputeLoad --> CalcCurrInj["Calculate current injections"]
    CalcCurrInj --> FormJacobian["Form Jacobian matrix"]
    FormJacobian --> SolveLinear["Solve linear system (SuperLU)"]
    SolveLinear --> UpdateVoltage["Update voltage values"]
    UpdateVoltage --> CheckConv{"Check convergence"}
    CheckConv -->|"Not converged"| ComputeLoad
    CheckConv -->|"Converged"| End["End NR Solver"]
```

Sources: [powerflow/solver_nr.cpp:319-607]()

### Matrix Structure

The Newton-Raphson solver builds and solves a system of linear equations in each iteration. The structure of these matrices depends on the network topology and the types of components in the system.

```mermaid
flowchart LR
    subgraph "Matrix Structure"
        Y["Y-bus Matrix\n(Admittance)"] --> J["Jacobian Matrix"]
        J --> dV["Voltage Update\n(ΔV)"]
        I["Current Injections"] --> RHS["Right-Hand Side\n(Current Mismatch)"]
        RHS --> dV
    end
```

Sources: [powerflow/solver_nr.cpp:285-310](), [powerflow/solver_nr.h:11-86]()

### Implementation Details

The Newton-Raphson solver is implemented in the `solver_nr.cpp` file. The main function is `solver_nr()` which takes the bus and branch data structures as input and returns the number of iterations required for convergence.

Key components of the NR solver include:

1. **Admittance Matrix Construction** - The system admittance matrix is built based on the network topology and component parameters
2. **Current Injection Calculation** - Current injections are calculated for each bus based on the load models
3. **Jacobian Matrix Formation** - The Jacobian matrix is formed for each iteration
4. **Linear System Solution** - The linear system is solved using SuperLU, an external sparse matrix solver
5. **Convergence Check** - The solution is checked for convergence based on voltage and power mismatches

Sources: [powerflow/solver_nr.cpp:319-607](), [powerflow/solver_nr.h:11-86]()

### Multi-Island Support

The Newton-Raphson solver supports multiple electrical islands within a single simulation. Islands are detected and solved separately, which allows for more efficient computation and handling of disconnected portions of the network.

```mermaid
flowchart TD
    subgraph "Multi-Island Solver Process"
        Start["Start NR Solver"] --> DetectIslands["Detect Islands"]
        DetectIslands --> IslandLoop["For each island"]
        IslandLoop --> SolveIsland["Solve power flow for island"]
        SolveIsland --> NextIsland{"More islands?"}
        NextIsland -->|"Yes"| IslandLoop
        NextIsland -->|"No"| End["End NR Solver"]
    end
```

Sources: [powerflow/solver_nr.cpp:410-606](), [powerflow/fault_check.cpp:140-166]()

## Forward-Backward Sweep Solver

The Forward-Backward Sweep (FBS) solver is a simpler alternative to the Newton-Raphson solver, designed specifically for radial distribution systems. It cannot handle meshed networks or systems with multiple sources.

### FBS Algorithm

The FBS algorithm works by alternating between forward sweeps (from the source to the loads) and backward sweeps (from the loads to the source):

1. **Forward Sweep** - Update voltages at each node based on the current flowing through the branches
2. **Backward Sweep** - Update currents at each branch based on the load at each node and the downstream currents

```mermaid
flowchart TD
    Start["Start FBS Solver"] --> Init["Initialize voltages"]
    Init --> BackwardSweep["Backward Sweep\n(Calculate currents)"]
    BackwardSweep --> ForwardSweep["Forward Sweep\n(Update voltages)"]
    ForwardSweep --> CheckConv{"Check convergence"}
    CheckConv -->|"Not converged"| BackwardSweep
    CheckConv -->|"Converged"| End["End FBS Solver"]
```

Sources: [powerflow/link.cpp:352-421](), [powerflow/node.cpp:1-48]()

### Limitations of FBS

The FBS solver has several limitations:

1. **Radial Networks Only** - Cannot handle meshed networks or loops
2. **Single Source** - Assumes a single source (swing bus) in the network
3. **No PV Buses** - Cannot handle voltage-controlled (PV) buses
4. **Limited Component Models** - Some complex component models may not work correctly with FBS

Sources: [powerflow/link.cpp:175-183]()

## Solver Integration with Network Components

The power flow solvers interact with the network components through a well-defined interface. Each component type (node, link, etc.) implements specific methods that are called by the solver during the solution process.

### Node Components

Nodes represent connection points in the network where voltage is calculated. They implement methods for:

1. **Current Injection** - Calculate the current injected at the node based on the load model
2. **Voltage Update** - Update the node voltage based on the solver results
3. **Convergence Check** - Check if the voltage change is within tolerance

Sources: [powerflow/node.cpp:1-48](), [powerflow/node.h:21-25]()

### Link Components

Links represent branches in the network (lines, transformers, switches, etc.). They implement methods for:

1. **Admittance Calculation** - Calculate the branch admittance matrix
2. **Current Flow** - Calculate the current flowing through the branch
3. **Power Flow** - Calculate the power flowing through the branch

```mermaid
flowchart LR
    subgraph "Component Interaction with Solver"
        Solver["Power Flow Solver"] -->|"Get admittance"| Link["Link Components"]
        Solver -->|"Get current injection"| Node["Node Components"]
        Solver -->|"Update voltage"| Node
        Link -->|"Update current flow"| Solver
        Node -->|"Update power"| Solver
    end
```

Sources: [powerflow/link.cpp:89-209](), [powerflow/link.h:15-27]()

## Solver Configuration and Options

The power flow solvers can be configured through various global variables:

### Common Options

- `solver_method` - Select the solver method (FBS, GS, NR)
- `maximum_voltage_error` - Maximum voltage error for convergence
- `nominal_frequency` - System nominal frequency

### Newton-Raphson Options

- `NR_solver_algorithm` - Select the NR algorithm (TCIM, FPI)
- `NR_iteration_limit` - Maximum number of iterations
- `NR_matrix_file` - File to dump the matrix for debugging
- `NR_matrix_output_interval` - When to output the matrix (NEVER, ONCE, PER_CALL, ALL)
- `NR_matrix_output_references` - Whether to output matrix references
- `NR_island_failure_handled` - How to handle island failures

Sources: [powerflow/init.cpp:57-120](), [powerflow/powerflow.h:73-97]()

## Advanced Features

### Deltamode Integration

The Newton-Raphson solver supports deltamode, which allows for dynamic simulations with sub-second time steps. This is particularly useful for studying transient phenomena and dynamic behavior of the system.

```mermaid
flowchart TD
    subgraph "Deltamode Integration"
        Start["Start Deltamode"] --> PreUpdate["Pre-update (preupdate)"]
        PreUpdate --> InterUpdate["Inter-update (interupdate_link, interupdate_node)"]
        InterUpdate --> PostUpdate["Post-update"]
        PostUpdate --> End["End Deltamode"]
    end
```

Sources: [powerflow/init.cpp:175-268](), [powerflow/node.cpp:238-252](), [powerflow/link.cpp:198-205]()

### Fault Analysis

The Newton-Raphson solver supports fault analysis through the `fault_check` object, which can detect and handle various types of faults in the system.

Sources: [powerflow/fault_check.cpp:1-193](), [powerflow/fault_check.h:1-7]()

## Performance Considerations

### Matrix Solver Methods

The Newton-Raphson solver uses SuperLU as the default matrix solver, but can also use external solvers. The matrix solver method can be selected using the global variable `matrix_solver_method`:

```
#set matrix_solver_method=EXTERN
#set lu_solver=KLU
```

Sources: [powerflow/init.cpp:84-85](), [powerflow/solver_nr.cpp:490-507]()

### Convergence Parameters

The convergence of the power flow solvers can be controlled through various parameters:

- `maximum_voltage_error` - Maximum voltage error for convergence
- `default_maximum_voltage_error` - Default maximum voltage error
- `default_maximum_power_error` - Default maximum power error
- `NR_iteration_limit` - Maximum number of iterations for NR solver

Sources: [powerflow/init.cpp:69-96](), [powerflow/powerflow.h:73-97]()

## Troubleshooting

Common issues with power flow solvers include:

1. **Convergence Problems** - The solver may fail to converge if the system is ill-conditioned or has unrealistic parameters
2. **Singular Matrix** - The admittance matrix may become singular if there are isolated nodes or other topological issues
3. **Oscillations** - The solution may oscillate between different states without converging
4. **Performance Issues** - Large systems may require significant computational resources

Sources: [powerflow/solver_nr.cpp:214-229](), [powerflow/switch_object.cpp:217-239]()

---

# Page: Voltage Control

# Voltage Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [network/network.cpp](network/network.cpp)
- [network/network.h](network/network.h)
- [network/network.vcproj](network/network.vcproj)
- [network/pw_load.cpp](network/pw_load.cpp)
- [network/pw_load.h](network/pw_load.h)
- [network/pw_model.cpp](network/pw_model.cpp)
- [network/pw_model.h](network/pw_model.h)
- [network/pw_recorder.cpp](network/pw_recorder.cpp)
- [network/pw_recorder.h](network/pw_recorder.h)
- [powerflow/capacitor.cpp](powerflow/capacitor.cpp)
- [powerflow/capacitor.h](powerflow/capacitor.h)
- [powerflow/regulator.cpp](powerflow/regulator.cpp)
- [powerflow/regulator.h](powerflow/regulator.h)
- [powerflow/regulator_configuration.cpp](powerflow/regulator_configuration.cpp)
- [powerflow/regulator_configuration.h](powerflow/regulator_configuration.h)
- [powerflow/substation.cpp](powerflow/substation.cpp)
- [powerflow/substation.h](powerflow/substation.h)
- [powerflow/volt_var_control.cpp](powerflow/volt_var_control.cpp)
- [powerflow/volt_var_control.h](powerflow/volt_var_control.h)

</details>



This document describes the voltage control mechanisms in GridLAB-D's powerflow module, focusing on capacitors, regulators, and integrated volt-var control systems. These components work together to maintain voltage levels within acceptable ranges throughout a distribution system.

For information about power flow solvers, see [Power Flow Solvers](#2.2).

## Overview of Voltage Control in GridLAB-D

Voltage control in power distribution systems is essential for maintaining service quality and preventing equipment damage. GridLAB-D implements several voltage control devices and strategies:

1. **Capacitors** - Provide reactive power compensation to raise voltage levels
2. **Voltage Regulators** - Adjust voltage through tap changing transformers
3. **Integrated Volt-VAr Control (IVVC)** - Coordinated control of capacitors and regulators

These components can operate independently or in coordination to maintain system voltages within acceptable ranges.

Sources: [powerflow/capacitor.h:1-118](), [powerflow/regulator.h:1-94](), [powerflow/volt_var_control.h:1-88]()

## Voltage Control Components

The following diagram shows the main voltage control components in GridLAB-D and their relationships:

```mermaid
graph TD
    subgraph "Voltage Control Components"
        CAP["capacitor"]
        REG["regulator"]
        VVC["volt_var_control"]
        REGCONF["regulator_configuration"]
    end
    
    subgraph "Network Components"
        NODE["node"]
        LINK["link_object"]
        SUBSTATION["substation"]
    end
    
    subgraph "External Integration"
        PWLOAD["pw_load"]
        PWMODEL["pw_model"]
    end
    
    NODE --> CAP
    LINK --> REG
    REGCONF --> REG
    VVC --> CAP
    VVC --> REG
    SUBSTATION --> PWLOAD
    PWLOAD --> PWMODEL
    
    classDef component fill:white,stroke:black;
    class CAP,REG,VVC,REGCONF,NODE,LINK,SUBSTATION,PWLOAD,PWMODEL component;
```

Sources: [powerflow/capacitor.h:1-118](), [powerflow/regulator.h:1-94](), [powerflow/volt_var_control.h:1-88](), [powerflow/regulator_configuration.h:1-94]()

## Capacitor Control

Capacitors in GridLAB-D provide reactive power compensation to help maintain voltage levels. They can be controlled through various methods defined in the `capacitor` class.

### Capacitor Class Structure

The `capacitor` class inherits from the `node` class and implements voltage control through capacitor switching.

```mermaid
classDiagram
    node <|-- capacitor
    
    class capacitor {
        +enum CAPCONTROL {MANUAL, VAR, VOLT, VARVOLT, CURRENT}
        +enum CAPSWITCH {OPEN, CLOSED}
        +enum CAPCONTROL2 {BANK, INDIVIDUAL}
        +set pt_phase
        +set phases_connected
        +double voltage_set_high
        +double voltage_set_low
        +double VAr_set_high
        +double VAr_set_low
        +double current_set_high
        +double current_set_low
        +double capacitor_A/B/C
        +enumeration control
        +enumeration control_level
        +enumeration switchA/B/C_state
        +OBJECT *RemoteSensor
        +OBJECT *SecondaryRemote
        +double time_delay
        +double dwell_time
        +double lockout_time
        +bool cap_sync_fxn()
    }
    
    class node {
        +complex voltage[3]
        +complex current_inj[3]
        +set phases
        +double nominal_voltage
    }
```

Sources: [powerflow/capacitor.h:15-116]()

### Capacitor Control Modes

Capacitors in GridLAB-D can operate in several control modes:

| Control Mode | Description | Parameters |
|--------------|-------------|------------|
| MANUAL | Manual control of capacitor switches | None |
| VAR | Control based on reactive power measurements | VAr_set_high, VAr_set_low |
| VOLT | Control based on voltage measurements | voltage_set_high, voltage_set_low |
| VARVOLT | Combined VAR and voltage control | VAr_set_high, VAr_set_low, voltage_set_high |
| CURRENT | Control based on current measurements | current_set_high, current_set_low |

The capacitor control logic is implemented in the `cap_sync_fxn()` method, which evaluates conditions based on the selected control mode and determines whether to open or close the capacitor switches.

Sources: [powerflow/capacitor.cpp:762-935](), [powerflow/capacitor.h:18-20]()

### Capacitor Control Flow

The following diagram illustrates the control flow for capacitor switching decisions:

```mermaid
flowchart TD
    START["Capacitor Sync"] --> CHECK_MODE{"Control Mode?"}
    
    CHECK_MODE -->|"MANUAL"| MANUAL["Process manual switch commands"]
    CHECK_MODE -->|"VOLT"| VOLT["Check voltage against thresholds"]
    CHECK_MODE -->|"VAR"| VAR["Check reactive power against thresholds"]
    CHECK_MODE -->|"VARVOLT"| VARVOLT["Check VAR and voltage thresholds"]
    CHECK_MODE -->|"CURRENT"| CURRENT["Check current against thresholds"]
    
    VOLT --> COMPARE_V{"Voltage outside\ndeadband?"}
    VAR --> COMPARE_VAR{"VAR outside\ndeadband?"}
    VARVOLT --> COMPARE_VARVOLT{"VAR or voltage\noutside deadband?"}
    CURRENT --> COMPARE_I{"Current outside\ndeadband?"}
    
    COMPARE_V -->|"Yes"| TIME_DELAYS_V["Apply time delays\n(dwell_time, time_delay)"]
    COMPARE_VAR -->|"Yes"| TIME_DELAYS_VAR["Apply time delays\n(dwell_time, time_delay)"]
    COMPARE_VARVOLT -->|"Yes"| TIME_DELAYS_VARVOLT["Apply time delays\n(dwell_time, time_delay, lockout_time)"]
    COMPARE_I -->|"Yes"| TIME_DELAYS_I["Apply time delays\n(dwell_time, time_delay)"]
    
    TIME_DELAYS_V --> SWITCH_V["Switch capacitor if\ntime delays satisfied"]
    TIME_DELAYS_VAR --> SWITCH_VAR["Switch capacitor if\ntime delays satisfied"]
    TIME_DELAYS_VARVOLT --> SWITCH_VARVOLT["Switch capacitor if\ntime delays satisfied"]
    TIME_DELAYS_I --> SWITCH_I["Switch capacitor if\ntime delays satisfied"]
    
    MANUAL --> UPDATE["Update capacitor states"]
    SWITCH_V --> UPDATE
    SWITCH_VAR --> UPDATE
    SWITCH_VARVOLT --> UPDATE
    SWITCH_I --> UPDATE
    
    UPDATE --> END["End Sync"]
```

Sources: [powerflow/capacitor.cpp:694-758](), [powerflow/capacitor.cpp:762-935]()

### Capacitor Implementation Details

Capacitors in GridLAB-D can be controlled at the individual phase level or as a bank. The control logic includes:

1. **Time Delays**:
   - `time_delay`: Mechanical time delay between switch operations
   - `dwell_time`: Time system must remain in a state before action is taken
   - `lockout_time`: Time capacitor remains locked out from further switching (VARVOLT control)

2. **Remote Sensing**:
   - Capacitors can monitor voltage, current, or VAR at remote nodes or links
   - `RemoteSensor`: Primary remote object for sensing
   - `SecondaryRemote`: Secondary remote object (used in VARVOLT control)

3. **Control Levels**:
   - `INDIVIDUAL`: Each phase controlled independently
   - `BANK`: All phases switched together

Sources: [powerflow/capacitor.cpp:180-178](), [powerflow/capacitor.cpp:305-336](), [powerflow/capacitor.h:60-66]()

## Voltage Regulator Control

Voltage regulators in GridLAB-D are implemented as tap-changing transformers that adjust voltage by changing the turns ratio.

### Regulator Class Structure

The `regulator` class inherits from `link_object` and works with a `regulator_configuration` object to define its behavior.

```mermaid
classDiagram
    link_object <|-- regulator
    regulator --> regulator_configuration: configuration
    
    class regulator {
        +double VtapChange
        +double tapChangePer
        +double Vlow
        +double Vhigh
        +complex V2[3]
        +complex Vcomp[3]
        +int16 tap[3]
        +OBJECT *RemoteNode
        +double tap_A/B/C_change_count
        +enumeration msgmode
        +double regulator_resistance
        +void reg_prePre_fxn()
        +void reg_postPre_fxn()
        +double reg_postPost_fxn()
    }
    
    class regulator_configuration {
        +enum connect_type_enum
        +enum Control_enum
        +enum control_level_enum
        +enum Type_enum
        +enum reverse_flow_control_enum
        +enumeration Control
        +enumeration control_level
        +enumeration Type
        +enumeration connect_type
        +enumeration reverse_flow_control
        +double band_center
        +double band_width
        +double time_delay
        +double dwell_time
        +int16 raise_taps
        +int16 lower_taps
        +double regulation
        +int16 tap_pos[3]
    }
    
    class link_object {
        +OBJECT *from
        +OBJECT *to
        +complex power_in[3]
        +complex power_out[3]
    }
```

Sources: [powerflow/regulator.h:16-92](), [powerflow/regulator_configuration.h:10-91]()

### Regulator Control Modes

Regulators in GridLAB-D support several control modes defined in the `regulator_configuration` class:

| Control Mode | Description | Parameters |
|--------------|-------------|------------|
| MANUAL | Manual control of tap positions | None |
| OUTPUT_VOLTAGE | Control based on regulator output voltage | band_center, band_width |
| LINE_DROP_COMP | Line drop compensation control | band_center, band_width, R and X settings |
| REMOTE_NODE | Control based on voltage at a remote node | band_center, band_width, RemoteNode |

Sources: [powerflow/regulator_configuration.cpp:73-77](), [powerflow/regulator_configuration.h:22-27]()

### Regulator Control Flow

The following diagram illustrates the control flow for regulator tap changing decisions:

```mermaid
flowchart TD
    START["Regulator Presync"] --> CHECK_MODE{"Control Mode?"}
    
    CHECK_MODE -->|"MANUAL"| MANUAL["Use specified tap positions"]
    CHECK_MODE -->|"OUTPUT_VOLTAGE\nor REMOTE_NODE"| VOLTAGE["Get monitored voltage"]
    CHECK_MODE -->|"LINE_DROP_COMP"| LDC["Calculate compensated voltage"]
    
    VOLTAGE --> CHECK_V{"Voltage outside\nband?"}
    LDC --> CHECK_V
    
    CHECK_V -->|"Too Low"| RAISE["Raise tap position\nif within limits"]
    CHECK_V -->|"Too High"| LOWER["Lower tap position\nif within limits"]
    CHECK_V -->|"Within Band"| NO_CHANGE["No tap change needed"]
    
    RAISE --> TIME_DELAYS_R["Apply time delays\n(dwell_time, time_delay)"]
    LOWER --> TIME_DELAYS_L["Apply time delays\n(dwell_time, time_delay)"]
    
    TIME_DELAYS_R --> CHANGE_TAP_R["Change tap if\ntime delays satisfied"]
    TIME_DELAYS_L --> CHANGE_TAP_L["Change tap if\ntime delays satisfied"]
    
    MANUAL --> UPDATE["Update tap positions\nand A matrix"]
    NO_CHANGE --> UPDATE
    CHANGE_TAP_R --> UPDATE
    CHANGE_TAP_L --> UPDATE
    
    UPDATE --> END["End Presync"]
```

Sources: [powerflow/regulator.cpp:440-507](), [powerflow/regulator.cpp:510-713]()

### Regulator Implementation Details

Regulators in GridLAB-D include several important features:

1. **Tap Control**:
   - `raise_taps`: Maximum number of tap positions above neutral
   - `lower_taps`: Maximum number of tap positions below neutral
   - `tap[3]`: Current tap position for each phase
   - `regulation`: Percentage voltage change per tap

2. **Time Delays**:
   - `time_delay`: Mechanical time delay between tap changes
   - `dwell_time`: Time voltage must remain outside band before action is taken

3. **Control Levels**:
   - `INDIVIDUAL`: Each phase controlled independently
   - `BANK`: All phases controlled together

4. **Reverse Flow Control**:
   - `LOCK_NONE`: No special action during reverse flow
   - `LOCK_NEUTRAL`: Lock taps to neutral position during reverse flow
   - `LOCK_CURRENT`: Lock taps to current position during reverse flow

Sources: [powerflow/regulator_configuration.cpp:46-81](), [powerflow/regulator.cpp:510-713]()

## Integrated Volt-VAr Control (IVVC)

The `volt_var_control` class implements an integrated approach to voltage and VAr control by coordinating the operation of capacitors and regulators.

### Volt-VAr Control Class Structure

```mermaid
classDiagram
    powerflow_object <|-- volt_var_control
    volt_var_control --> regulator: pRegulator_list
    volt_var_control --> capacitor: pCapacitor_list
    
    class volt_var_control {
        +enumeration control_method
        +double cap_time_delay
        +double reg_time_delay
        +double desired_pf
        +double d_max
        +double d_min
        +OBJECT *substation_lnk_obj
        +char1024 regulator_list
        +char1024 capacitor_list
        +char1024 measurement_list
        +set pf_phase
        +bool pf_signed
        +VOLTVARSTATE prev_mode
        +regulator **pRegulator_list
        +capacitor **pCapacitor_list
        +double *minimum_voltage
        +double *maximum_voltage
        +double *desired_voltage
    }
    
    class powerflow_object {
        +set phases
        +enumeration solver_method
    }
```

Sources: [powerflow/volt_var_control.h:16-86]()

### IVVC Control Strategy

The Integrated Volt-VAr Control (IVVC) system in GridLAB-D implements a coordinated control strategy based on the following principles:

1. **Power Factor Control**:
   - Monitors power factor at a substation or other reference point
   - Adjusts capacitors to maintain power factor within desired range
   - Can operate in signed mode or deadband mode around unity

2. **Voltage Control**:
   - Maintains voltages within specified minimum and maximum limits
   - Uses regulators as primary voltage control devices
   - Coordinates with capacitor switching to optimize voltage profile

3. **Coordinated Operation**:
   - Prioritizes regulator operations for voltage control
   - Uses capacitors primarily for reactive power compensation
   - Prevents conflicting operations between devices

Sources: [powerflow/volt_var_control.cpp:1-12](), [powerflow/volt_var_control.cpp:36-59]()

### IVVC Implementation Details

The IVVC implementation includes several key components:

1. **Control Parameters**:
   - `desired_pf`: Target power factor at the substation
   - `d_max`: Scaling constant for capacitor switching on (typically 0.3-0.6)
   - `d_min`: Scaling constant for capacitor switching off (typically 0.1-0.4)
   - `minimum_voltage`, `maximum_voltage`, `desired_voltage`: Voltage constraints

2. **Device Lists**:
   - `regulator_list`: Comma-separated list of regulators under IVVC control
   - `capacitor_list`: Comma-separated list of capacitors under IVVC control
   - `measurement_list`: Voltage measurement points for monitoring

3. **Control States**:
   - `ACTIVE`: IVVC control is enabled
   - `STANDBY`: IVVC control is disabled (devices operate in their native modes)

Sources: [powerflow/volt_var_control.cpp:22-117](), [powerflow/volt_var_control.h:11-14]()

## Integration with External Systems

GridLAB-D's voltage control components can integrate with external systems, particularly through the network module's PowerWorld interface.

### PowerWorld Integration

The network module provides interfaces to PowerWorld for co-simulation capabilities:

```mermaid
graph TD
    subgraph "GridLAB-D"
        SUBSTATION["substation"]
        CAP["capacitor"]
        REG["regulator"]
        VVC["volt_var_control"]
    end
    
    subgraph "Network Module"
        PWLOAD["pw_load"]
        PWMODEL["pw_model"]
        PWREC["pw_recorder"]
    end
    
    subgraph "PowerWorld"
        PWSIM["PowerWorld SimAuto"]
    end
    
    SUBSTATION --> PWLOAD
    PWLOAD --> PWMODEL
    PWREC --> PWMODEL
    PWMODEL --> PWSIM
    
    classDef component fill:white,stroke:black;
    class SUBSTATION,CAP,REG,VVC,PWLOAD,PWMODEL,PWREC,PWSIM component;
```

This integration allows:
1. Transmission-level voltage information to flow to distribution systems
2. Distribution-level load aggregation to be represented in transmission models
3. Coordinated voltage control across transmission and distribution systems

Sources: [network/pw_load.cpp:1-19](), [network/pw_model.cpp:1-19](), [powerflow/substation.cpp:1-19]()

## Voltage Control Interactions

The following diagram illustrates how the different voltage control components interact in a typical distribution system:

```mermaid
graph TD
    subgraph "Substation"
        SUB["substation"]
        XFMR["transformer"]
    end
    
    subgraph "Feeder"
        REG["regulator"]
        CAP1["capacitor (VAR control)"]
        CAP2["capacitor (VOLT control)"]
        NODE1["node"]
        NODE2["node"]
        NODE3["node"]
    end
    
    subgraph "Control System"
        VVC["volt_var_control"]
    end
    
    SUB --> XFMR
    XFMR --> REG
    REG --> NODE1
    NODE1 --> CAP1
    CAP1 --> NODE2
    NODE2 --> CAP2
    CAP2 --> NODE3
    
    VVC -->|"controls"| REG
    VVC -->|"controls"| CAP1
    VVC -->|"controls"| CAP2
    VVC -->|"monitors"| SUB
    
    classDef component fill:white,stroke:black;
    class SUB,XFMR,REG,CAP1,CAP2,NODE1,NODE2,NODE3,VVC component;
```

In this system:
1. The regulator provides primary voltage control near the substation
2. Capacitors provide reactive power compensation and voltage support along the feeder
3. The volt_var_control system coordinates operations to maintain system-wide voltage profile and power factor

Sources: [powerflow/capacitor.cpp:1-19](), [powerflow/regulator.cpp:1-19](), [powerflow/volt_var_control.cpp:1-19]()

## Summary

GridLAB-D's voltage control capabilities include:

1. **Capacitors** with multiple control modes (MANUAL, VAR, VOLT, VARVOLT, CURRENT)
2. **Voltage Regulators** with tap-changing control (MANUAL, OUTPUT_VOLTAGE, LINE_DROP_COMP, REMOTE_NODE)
3. **Integrated Volt-VAr Control** for coordinated operation of capacitors and regulators
4. **Integration with transmission systems** through PowerWorld co-simulation

These components work together to maintain voltage levels within acceptable ranges throughout a distribution system, providing realistic simulation of utility voltage control practices.

Sources: [powerflow/capacitor.h:1-118](), [powerflow/regulator.h:1-94](), [powerflow/volt_var_control.h:1-88]()

---

# Page: Residential Module

# Residential Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [residential/autotest/data_hpwh_temp.csv](residential/autotest/data_hpwh_temp.csv)
- [residential/autotest/test_commercial_meters.glm](residential/autotest/test_commercial_meters.glm)
- [residential/autotest/test_external_voltage.glm](residential/autotest/test_external_voltage.glm)
- [residential/autotest/test_heatpump_waterheater.glm](residential/autotest/test_heatpump_waterheater.glm)
- [residential/clotheswasher.cpp](residential/clotheswasher.cpp)
- [residential/dishwasher.cpp](residential/dishwasher.cpp)
- [residential/dryer.cpp](residential/dryer.cpp)
- [residential/evcharger.cpp](residential/evcharger.cpp)
- [residential/freezer.cpp](residential/freezer.cpp)
- [residential/house_a.cpp](residential/house_a.cpp)
- [residential/house_a.h](residential/house_a.h)
- [residential/house_e.cpp](residential/house_e.cpp)
- [residential/house_e.h](residential/house_e.h)
- [residential/init.cpp](residential/init.cpp)
- [residential/lights.cpp](residential/lights.cpp)
- [residential/microwave.cpp](residential/microwave.cpp)
- [residential/occupantload.cpp](residential/occupantload.cpp)
- [residential/plugload.cpp](residential/plugload.cpp)
- [residential/range.cpp](residential/range.cpp)
- [residential/refrigerator.cpp](residential/refrigerator.cpp)
- [residential/residential.h](residential/residential.h)
- [residential/residential.vcproj](residential/residential.vcproj)
- [residential/waterheater.cpp](residential/waterheater.cpp)
- [residential/waterheater.h](residential/waterheater.h)
- [residential/zipload.cpp](residential/zipload.cpp)
- [residential/zipload.h](residential/zipload.h)

</details>



The Residential Module in GridLAB-D provides a comprehensive framework for modeling residential buildings and their associated electrical loads. This module simulates various household appliances, HVAC systems, and other residential end-uses to accurately represent residential energy consumption patterns and their impact on the power distribution system.

This page focuses on the core components and functionality of the residential module, including the house model, appliance models, and how they interact with each other and the power system. For information about specific power flow calculations, see [Power Flow Module](#2).

## Overview

The Residential Module consists of several key components:

1. **House Model** - Simulates the thermal characteristics of residential buildings
2. **End-Use Appliances** - Models specific appliances like water heaters, refrigerators, and HVAC systems
3. **Load Profiles** - Represents typical usage patterns for residential loads
4. **Thermal Models** - Calculates heating and cooling requirements based on building characteristics

These components work together to create a realistic representation of residential energy consumption that responds to environmental conditions, occupant behavior, and grid conditions.

Sources: [residential/house_e.h:1-524](), [residential/house_e.cpp:1-559](), [residential/init.cpp:1-100]()

## Module Architecture

```mermaid
graph TD
    subgraph "Residential Module Core"
        ResidentialEnduse["residential_enduse"]
        HouseE["house_e"]
        ImplicitEnduses["implicit_enduses"]
    end
    
    subgraph "Appliance Models"
        WaterHeater["waterheater"]
        Lights["lights"]
        Refrigerator["refrigerator"]
        Freezer["freezer"]
        Microwave["microwave"]
        Range["range"]
        Dryer["dryer"]
        ClothesWasher["clotheswasher"]
        DishWasher["dishwasher"]
        PlugLoad["plugload"]
        ZIPload["zipload"]
        EVCharger["evcharger"]
    end
    
    subgraph "External Interfaces"
        Climate["climate"]
        PowerFlow["powerflow"]
        TripMeter["triplex_meter"]
    end
    
    ResidentialEnduse --> HouseE
    ResidentialEnduse --> WaterHeater
    ResidentialEnduse --> Lights
    ResidentialEnduse --> Refrigerator
    ResidentialEnduse --> Freezer
    ResidentialEnduse --> Microwave
    ResidentialEnduse --> Range
    ResidentialEnduse --> Dryer
    ResidentialEnduse --> ClothesWasher
    ResidentialEnduse --> DishWasher
    ResidentialEnduse --> PlugLoad
    ResidentialEnduse --> ZIPload
    ResidentialEnduse --> EVCharger
    
    HouseE --> ImplicitEnduses
    HouseE --> Climate
    HouseE --> TripMeter
    TripMeter --> PowerFlow
```

Sources: [residential/init.cpp:39-80](), [residential/house_e.h:68-520](), [residential/residential_enduse.h:1-100]()

## Core Classes

### Residential Enduse

The `residential_enduse` class serves as the base class for all residential loads. It provides common functionality for power consumption, voltage sensitivity, and thermal characteristics.

Key properties:
- Power consumption (real and reactive)
- Power factor
- Heat gain fraction
- Voltage sensitivity (ZIP coefficients)
- Circuit connection information

Sources: [residential/residential_enduse.h:1-100](), [residential/residential_enduse.cpp:1-100]()

### House Model

The `house_e` class is the primary building model in the residential module. It simulates the thermal behavior of a residential building and serves as a container for various end-use loads.

```mermaid
graph TD
    subgraph "house_e Class"
        ThermalModel["Thermal Model"]
        Panel["Electrical Panel"]
        HVAC["HVAC System"]
        ImplicitEnduses["Implicit Enduses"]
        ExplicitEnduses["Explicit Enduses"]
    end
    
    subgraph "External Inputs"
        Weather["Weather Data"]
        Voltage["Grid Voltage"]
    end
    
    subgraph "Thermal Calculations"
        EnvelopeUA["Envelope UA"]
        AirchangeUA["Airchange UA"]
        SolarGain["Solar Gain"]
        InternalGain["Internal Gain"]
        HVACGain["HVAC Gain"]
    end
    
    Weather --> ThermalModel
    Voltage --> Panel
    
    ThermalModel --> EnvelopeUA
    ThermalModel --> AirchangeUA
    ThermalModel --> SolarGain
    ThermalModel --> InternalGain
    ThermalModel --> HVACGain
    
    Panel --> HVAC
    Panel --> ImplicitEnduses
    Panel --> ExplicitEnduses
    
    HVAC --> HVACGain
    ImplicitEnduses --> InternalGain
    ExplicitEnduses --> InternalGain
```

Key features:
- Equivalent Thermal Parameter (ETP) model for thermal calculations
- Electrical panel with circuit breakers
- HVAC system with various heating/cooling modes
- Support for implicit and explicit end-uses
- Integration with climate data

Sources: [residential/house_e.h:68-520](), [residential/house_e.cpp:1-559]()

## Thermal Model

The house thermal model uses the Equivalent Thermal Parameter (ETP) approach to simulate the thermal behavior of residential buildings. This model considers:

1. Conduction through exterior walls, roof, and fenestration
2. Air infiltration
3. Solar radiation
4. Internal gains from occupants, lighting, and appliances

The ETP model solves for air temperature and mass temperature simultaneously:

```
dTair/dt = (UAenv * (Tout - Tair) + UAm * (Tm - Tair) + Qgain) / Ca
dTm/dt = (UAm * (Tair - Tm)) / Cm
```

Where:
- Tair = Air temperature
- Tm = Mass temperature
- Tout = Outdoor temperature
- UAenv = Envelope UA value
- UAm = Mass-air heat transfer coefficient
- Qgain = Heat gains (solar, internal, HVAC)
- Ca = Air heat capacity
- Cm = Mass heat capacity

Sources: [residential/house_e.cpp:32-81](), [residential/house_e.cpp:400-487]()

## Appliance Models

The residential module includes models for various household appliances. Each appliance inherits from the `residential_enduse` class and implements specific behavior.

### Water Heater

The water heater model simulates a residential electric or gas water heater. It can use one of several modeling approaches:

1. **One-Node Model** - Treats the tank as a single thermal mass
2. **Two-Node Model** - Models the tank with separate hot and cold water layers
3. **Multi-Layer Model** - Divides the tank into multiple thermal layers for more accurate modeling

```mermaid
graph TD
    subgraph "waterheater Class"
        TankModel["Tank Model"]
        HeatingElement["Heating Element"]
        Thermostat["Thermostat"]
        WaterDraw["Water Draw"]
    end
    
    subgraph "Tank Models"
        OneNode["ONENODE"]
        TwoNode["TWONODE"]
        MultiLayer["MULTILAYER"]
    end
    
    subgraph "Heat Sources"
        Electric["ELECTRIC"]
        GasHeat["GASHEAT"]
        HeatPump["HEAT_PUMP"]
    end
    
    TankModel --> OneNode
    TankModel --> TwoNode
    TankModel --> MultiLayer
    
    HeatingElement --> Electric
    HeatingElement --> GasHeat
    HeatingElement --> HeatPump
    
    Thermostat --> HeatingElement
    WaterDraw --> TankModel
```

Key features:
- Multiple tank models with varying complexity
- Support for electric, gas, and heat pump water heaters
- Thermostatic control
- Water draw profiles
- Heat loss to environment

Sources: [residential/waterheater.h:172-442](), [residential/waterheater.cpp:81-167]()

### HVAC System

The HVAC system is integrated into the house model and provides heating and cooling to maintain the indoor temperature within the thermostat setpoints.

Key features:
- Multiple system types (gas, electric, heat pump)
- Thermostatic control with deadband
- Capacity and COP adjustments based on outdoor temperature
- Fan modeling
- Auxiliary heating for heat pumps

Sources: [residential/house_e.cpp:297-373](), [residential/house_e.h:236-268]()

### Other Appliances

The residential module includes models for various other appliances:

| Appliance | Description | Key Features |
|-----------|-------------|--------------|
| Lights | Lighting loads | Multiple types (incandescent, fluorescent, CFL, SSL) |
| Refrigerator | Refrigerator with freezer | Thermostatic control, defrost cycles |
| Freezer | Standalone freezer | Thermostatic control |
| Range | Electric or gas range | Cooking cycles, thermal model |
| Microwave | Microwave oven | Duty cycle operation |
| Clothes Washer | Clothes washing machine | Multi-state operation, water usage |
| Dryer | Clothes dryer | Heating element, motor model |
| Dishwasher | Dishwashing machine | Multi-state operation, water usage |
| Plug Load | Miscellaneous plug loads | ZIP load model |
| ZIP Load | Generic ZIP load | Adjustable Z, I, P components |
| EV Charger | Electric vehicle charger | Charging profiles, vehicle state model |

Sources: [residential/lights.cpp:29-90](), [residential/refrigerator.cpp:62-167](), [residential/freezer.cpp:62-166](), [residential/range.cpp:25-71](), [residential/microwave.cpp:23-56](), [residential/clotheswasher.cpp:31-47](), [residential/dryer.cpp:32-96](), [residential/dishwasher.cpp:20-39](), [residential/plugload.cpp:23-67](), [residential/zipload.cpp:31-86](), [residential/evcharger.cpp:1-33]()

## Implicit Enduses

The house model can include implicit enduses, which are loads that are automatically created based on statistical data rather than explicitly modeled. These enduses represent background loads like small appliances, entertainment systems, and other miscellaneous loads.

```mermaid
flowchart TD
    subgraph "Implicit Enduse System"
        House["house_e"]
        ImplicitEnduses["implicit_enduses_active"]
        EnduseSources["implicit_enduse_source"]
        
        subgraph "Available Sources"
            ELCAP1990["ELCAP1990"]
            ELCAP2010["ELCAP2010"]
            RBSA2014["RBSA2014"]
        end
        
        subgraph "Available Enduses"
            Lights["LIGHTS"]
            Plugs["PLUGS"]
            Occupancy["OCCUPANCY"]
            Dishwasher["DISHWASHER"]
            Microwave["MICROWAVE"]
            Freezer["FREEZER"]
            Refrigerator["REFRIGERATOR"]
            Range["RANGE"]
            EVCharger["EVCHARGER"]
            WaterHeater["WATERHEATER"]
            ClothesWasher["CLOTHESWASHER"]
            Dryer["DRYER"]
        end
    end
    
    House --> ImplicitEnduses
    ImplicitEnduses --> Lights
    ImplicitEnduses --> Plugs
    ImplicitEnduses --> Occupancy
    ImplicitEnduses --> Dishwasher
    ImplicitEnduses --> Microwave
    ImplicitEnduses --> Freezer
    ImplicitEnduses --> Refrigerator
    ImplicitEnduses --> Range
    ImplicitEnduses --> EVCharger
    ImplicitEnduses --> WaterHeater
    ImplicitEnduses --> ClothesWasher
    ImplicitEnduses --> Dryer
    
    EnduseSources --> ELCAP1990
    EnduseSources --> ELCAP2010
    EnduseSources --> RBSA2014
```

The implicit enduses are configured using global variables:
- `residential::implicit_enduses` - Set of active implicit enduses
- `residential::implicit_enduse_source` - Data source for implicit enduse profiles

Sources: [residential/house_e.cpp:516-535](), [residential/house_e.h:73-76](), [residential/house_e.cpp:161-164]()

## Electrical Panel

The house model includes an electrical panel that connects the house to the power system and distributes power to the various end-uses. The panel supports:

- 120V/240V split-phase service
- Circuit breakers with overcurrent protection
- Automatic reclosing of tripped breakers
- Voltage-dependent load models

```mermaid
graph TD
    subgraph "Electrical Panel"
        Panel["Panel"]
        Circuit1["Circuit 1-3 (120V)"]
        Circuit2["Circuit 2-3 (120V)"]
        Circuit12["Circuit 1-2 (240V)"]
    end
    
    subgraph "Power System"
        TripMeter["triplex_meter"]
        Line1["Line 1"]
        Line2["Line 2"]
        LineN["Line N"]
    end
    
    subgraph "End-Uses"
        HVAC["HVAC (240V)"]
        WaterHeater["Water Heater (240V)"]
        Range["Range (240V)"]
        Dryer["Dryer (240V)"]
        Lights["Lights (120V)"]
        Plugs["Plug Loads (120V)"]
    end
    
    TripMeter --> Line1
    TripMeter --> Line2
    TripMeter --> LineN
    
    Line1 --> Panel
    Line2 --> Panel
    LineN --> Panel
    
    Panel --> Circuit1
    Panel --> Circuit2
    Panel --> Circuit12
    
    Circuit12 --> HVAC
    Circuit12 --> WaterHeater
    Circuit12 --> Range
    Circuit12 --> Dryer
    
    Circuit1 --> Lights
    Circuit2 --> Plugs
```

Sources: [residential/house_e.cpp:12-30](), [residential/house_e.h:71-72]()

## Integration with Other Modules

### Climate Integration

The residential module integrates with the climate module to obtain weather data for thermal calculations:

- Outdoor temperature
- Relative humidity
- Solar radiation

This data is used to calculate:
- Envelope heat transfer
- Solar gains
- HVAC performance adjustments

Sources: [residential/house_e.cpp:467-471](), [residential/house_e.h:467-476]()

### Power Flow Integration

The residential module integrates with the power flow module through:

- Triplex meters for residential service connections
- Voltage-dependent load models
- Circuit breaker models for protection

This integration allows the residential loads to respond to grid conditions such as voltage variations.

Sources: [residential/house_e.cpp:492-506](), [residential/house_e.h:432-454]()

## Usage Examples

### Creating a Basic House

```
object house_e {
    floor_area 2000;
    ceiling_height 8;
    thermal_integrity_level NORMAL;
    heating_setpoint 70;
    cooling_setpoint 75;
    air_temperature 72;
    mass_temperature 72;
}
```

### Adding Appliances

```
object waterheater {
    parent house_1;
    tank_volume 50;
    tank_setpoint 120;
    location INSIDE;
    heat_mode ELECTRIC;
}

object refrigerator {
    parent house_1;
    size 25;
    rated_capacity 800;
}
```

## Conclusion

The Residential Module in GridLAB-D provides a comprehensive framework for modeling residential buildings and their associated electrical loads. By combining detailed thermal models with realistic appliance models, it enables accurate simulation of residential energy consumption patterns and their impact on the power distribution system.

The module's modular design allows for flexible configuration of houses and appliances, making it suitable for a wide range of simulation scenarios, from individual building performance to large-scale distribution system analysis.

---

# Page: House Model

# House Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [residential/autotest/test_commercial_meters.glm](residential/autotest/test_commercial_meters.glm)
- [residential/autotest/test_external_voltage.glm](residential/autotest/test_external_voltage.glm)
- [residential/house_a.cpp](residential/house_a.cpp)
- [residential/house_a.h](residential/house_a.h)
- [residential/house_e.cpp](residential/house_e.cpp)
- [residential/house_e.h](residential/house_e.h)
- [residential/init.cpp](residential/init.cpp)
- [residential/residential.h](residential/residential.h)
- [residential/residential.vcproj](residential/residential.vcproj)
- [residential/zipload.cpp](residential/zipload.cpp)
- [residential/zipload.h](residential/zipload.h)

</details>



## Purpose and Scope

This document describes the house model in GridLAB-D's residential module, focusing on the `house_e` class which implements a single-family home with heating/cooling systems and a power panel. The house model serves as a container for various residential end-uses and provides thermal modeling capabilities using the Equivalent Thermal Parameter (ETP) approach. For information about specific appliance models that can be attached to houses, see [Appliance Models](#3.2).

## Overview

The house model in GridLAB-D simulates the thermal characteristics and electrical behavior of residential buildings. It models the building envelope, internal thermal mass, HVAC systems, and electrical panel. The model calculates heating and cooling loads based on outdoor conditions, internal gains, and solar radiation, then determines the resulting electrical load.

```mermaid
graph TD
    subgraph "House Model Components"
        HOUSE["house_e"]
        THERMAL["Thermal Model"]
        HVAC["HVAC System"]
        PANEL["Electrical Panel"]
        ENDUSES["End-Use Loads"]
    end
    
    HOUSE --> THERMAL
    HOUSE --> HVAC
    HOUSE --> PANEL
    PANEL --> ENDUSES
    
    subgraph "External Interfaces"
        CLIMATE["Climate"]
        METER["Triplex Meter/Load"]
    end
    
    CLIMATE --> THERMAL
    PANEL --> METER
```

Sources: [residential/house_e.h:67-121](), [residential/house_e.cpp:7-39]()

## Electrical System

The house model connects to the power system through either a triplex meter (residential service) or a regular load (commercial service). It includes a panel with circuit breakers that can be used to attach various end-use loads.

### Panel and Circuit Model

The electrical panel in the house model uses a split secondary transformer configuration:

```
    -----)||(------------------ 1    <-- 120V
         )||(      120V         ^
    1puV )||(----------- 3(N)  240V  <-- 0V
         )||(      120V         v
    -----)||(------------------ 2    <-- 120V
```

End-use loads can be attached to the panel on either 120V circuits (between lines 1-3 or 2-3) or 240V circuits (between lines 1-2). The model includes circuit breaker protection that will open on over-current conditions.

```mermaid
graph TD
    subgraph "Electrical Panel"
        PANEL["Panel"]
        CIRCUIT1["Circuit 1-3 (120V)"]
        CIRCUIT2["Circuit 2-3 (120V)"]
        CIRCUIT3["Circuit 1-2 (240V)"]
        BREAKER1["Breaker"]
        BREAKER2["Breaker"]
        BREAKER3["Breaker"]
    end
    
    PANEL --> BREAKER1
    PANEL --> BREAKER2
    PANEL --> BREAKER3
    BREAKER1 --> CIRCUIT1
    BREAKER2 --> CIRCUIT2
    BREAKER3 --> CIRCUIT3
    
    subgraph "End-Use Loads"
        LOAD1["120V Load"]
        LOAD2["120V Load"]
        LOAD3["240V Load"]
    end
    
    CIRCUIT1 --> LOAD1
    CIRCUIT2 --> LOAD2
    CIRCUIT3 --> LOAD3
```

Sources: [residential/house_e.cpp:12-28](), [residential/house_e.h:52-64](), [residential/residential.h:42-64]()

### Commercial Building Connections

The house model can also represent commercial building zones. Commercial buildings are typically connected to three-phase transformers at 208V or 480V. The model handles voltage transformations to present the appropriate voltage to internal loads while maintaining balanced power flow to the external grid.

Sources: [residential/house_e.cpp:40-67](), [residential/house_e.h:425-466]()

## Thermal Model

The house thermal model uses the Equivalent Thermal Parameter (ETP) approach to simulate the thermal behavior of the building. This model solves for air temperature and mass temperature simultaneously to determine heating and cooling loads.

### ETP Model Structure

```mermaid
graph TD
    subgraph "Thermal Model Components"
        TAIR["Air Temperature"]
        TMASS["Mass Temperature"]
        UA["Envelope UA"]
        CM["Mass Heat Capacity"]
        CA["Air Heat Capacity"]
        HM["Mass-Air Heat Transfer"]
    end
    
    TAIR <--> HM
    TMASS <--> HM
    TAIR <--> UA
    
    subgraph "External Factors"
        TOUT["Outdoor Temperature"]
        QSOLAR["Solar Gain"]
        QINTERNAL["Internal Gain"]
        QHVAC["HVAC Heat/Cool"]
    end
    
    TOUT --> UA
    QSOLAR --> TAIR
    QSOLAR --> TMASS
    QINTERNAL --> TAIR
    QINTERNAL --> TMASS
    QHVAC --> TAIR
```

The ETP model considers four major heat gains/losses:

1. Conduction through exterior walls, roof, and windows (based on envelope UA)
2. Air infiltration (based on specified air change rate)
3. Solar radiation (based on window properties and orientation)
4. Internal gains from occupants, lighting, appliances, and other end-uses

Sources: [residential/house_e.h:78-105](), [residential/house_e.h:329-338](), [residential/house_e.cpp:32-39]()

### Building Envelope Properties

The house model includes detailed parameters for the building envelope:

- Floor area
- Ceiling height
- Aspect ratio
- Wall, roof, floor, window, and door R-values
- Window-to-wall ratio
- Glazing properties (SHGC, layers, treatment)
- Air infiltration rate

These parameters can be set individually or derived from a thermal integrity level that provides reasonable defaults.

Sources: [residential/house_e.h:78-105](), [residential/house_e.h:396-404]()

## HVAC System

The HVAC system in the house model can represent various heating and cooling equipment types with different performance characteristics.

### System Types and Modes

```mermaid
graph TD
    subgraph "HVAC System Types"
        HEAT_TYPES["Heating System Types"]
        COOL_TYPES["Cooling System Types"]
        AUX_TYPES["Auxiliary System Types"]
        FAN_TYPES["Fan Types"]
    end
    
    HEAT_TYPES --> HT_NONE["None"]
    HEAT_TYPES --> HT_GAS["Gas"]
    HEAT_TYPES --> HT_HEAT_PUMP["Heat Pump"]
    HEAT_TYPES --> HT_RESISTANCE["Resistance"]
    
    COOL_TYPES --> CT_NONE["None"]
    COOL_TYPES --> CT_ELECTRIC["Electric/Heat Pump"]
    
    AUX_TYPES --> AT_NONE["None"]
    AUX_TYPES --> AT_ELECTRIC["Electric"]
    
    FAN_TYPES --> FT_NONE["None"]
    FAN_TYPES --> FT_ONE_SPEED["One Speed"]
    FAN_TYPES --> FT_TWO_SPEED["Two Speed"]
    
    subgraph "System Modes"
        SM_UNKNOWN["Unknown"]
        SM_HEAT["Heating"]
        SM_COOL["Cooling"]
        SM_OFF["Off"]
        SM_AUX["Auxiliary Heat"]
    end
```

The HVAC system can operate in different modes (heating, cooling, auxiliary heating, or off) based on the thermostat settings and indoor temperature.

Sources: [residential/house_e.h:236-373]()

### Thermostat Control

The thermostat controls the HVAC system based on setpoints, deadband, and control strategy:

```mermaid
graph TD
    subgraph "Thermostat Control"
        TSTAT["Thermostat"]
        HEAT_SP["Heating Setpoint"]
        COOL_SP["Cooling Setpoint"]
        DEADBAND["Deadband"]
        CONTROL["Control Strategy"]
    end
    
    TSTAT --> HEAT_SP
    TSTAT --> COOL_SP
    TSTAT --> DEADBAND
    TSTAT --> CONTROL
    
    subgraph "HVAC System"
        SYSTEM["HVAC System"]
        MODE["System Mode"]
    end
    
    TSTAT --> MODE
    MODE --> SYSTEM
```

The thermostat can operate in different control modes:
- FULL: Uses setpoints and deadband to control HVAC
- BAND: Uses explicit temperature thresholds
- NONE: Direct system mode control

Sources: [residential/house_e.h:159-167](), [residential/house_e.h:507-510]()

### Performance Characteristics

The HVAC system's performance is modeled with:

- Design heating and cooling capacities
- Heating and cooling COPs (Coefficient of Performance)
- Performance curves that adjust capacity and efficiency based on outdoor temperature
- Fan power consumption and airflow characteristics

Sources: [residential/house_e.h:170-197](), [residential/house_e.h:253-272]()

## Implicit End-Uses

The house model can include implicit end-uses that represent common household loads without requiring explicit modeling of each device. These implicit loads follow predefined schedules based on historical data.

```mermaid
graph TD
    subgraph "Implicit End-Uses"
        LIGHTS["Lights"]
        PLUGS["Plugs"]
        OCCUPANCY["Occupancy"]
        DISHWASHER["Dishwasher"]
        MICROWAVE["Microwave"]
        FREEZER["Freezer"]
        REFRIGERATOR["Refrigerator"]
        RANGE["Range"]
        EVCHARGER["EV Charger"]
        WATERHEATER["Water Heater"]
        CLOTHESWASHER["Clothes Washer"]
        DRYER["Dryer"]
    end
    
    subgraph "Data Sources"
        ELCAP1990["ELCAP 1990"]
        ELCAP2010["ELCAP 2010"]
        RBSA2014["RBSA 2014"]
    end
    
    ELCAP1990 --> LIGHTS
    ELCAP1990 --> PLUGS
    ELCAP1990 --> OCCUPANCY
    ELCAP1990 --> DISHWASHER
    ELCAP1990 --> MICROWAVE
    ELCAP1990 --> FREEZER
    ELCAP1990 --> REFRIGERATOR
    ELCAP1990 --> RANGE
    ELCAP1990 --> EVCHARGER
    ELCAP1990 --> WATERHEATER
    ELCAP1990 --> CLOTHESWASHER
    ELCAP1990 --> DRYER
```

Implicit end-uses can be enabled globally and are based on load profiles from studies like ELCAP 1990, ELCAP 2010, or RBSA 2014.

Sources: [residential/house_e.cpp:69-108](), [residential/house_e.cpp:146-164](), [residential/house_e.h:26-55]()

## Class Structure

The `house_e` class inherits from `residential_enduse` and contains numerous properties and methods for modeling the house's thermal and electrical behavior.

```mermaid
classDiagram
    residential_enduse <|-- house_e
    house_e -- CIRCUIT
    house_e -- PANEL
    house_e -- enduse
    
    class residential_enduse {
        +enduse load
        +CIRCUIT *pCircuit
        +gld_property *pMeterStatus
        +gld_property *pFrequency
    }
    
    class house_e {
        +object weather
        +PANEL panel
        +IMPLICITENDUSE *implicit_enduse_list
        +double floor_area
        +double envelope_UA
        +double window_wall_ratio
        +double air_temperature
        +double mass_temperature
        +enumeration system_mode
        +enumeration heating_system_type
        +enumeration cooling_system_type
        +double heating_setpoint
        +double cooling_setpoint
        +CIRCUIT *attach()
        +TIMESTAMP sync_thermostat()
        +void update_system()
        +void update_model()
    }
    
    class CIRCUIT {
        +CIRCUITTYPE type
        +enduse *pLoad
        +gld::complex *pV
        +double max_amps
        +BREAKERSTATUS status
    }
    
    class PANEL {
        +double max_amps
        +BREAKERSTATUS status
        +CIRCUIT *circuits
    }
    
    class enduse {
        +gld::complex power
        +gld::complex current
        +gld::complex admittance
        +gld::complex total
        +double heatgain
    }
```

Sources: [residential/house_e.h:68-520]()

## Simulation Process

The house model follows a specific sequence during simulation to update its state and calculate loads.

```mermaid
flowchart TD
    START["Start Timestep"] --> PRESYNC["presync():\nReset accumulators"]
    PRESYNC --> SYNC["sync():\nProcess house"]
    SYNC --> SYNC_THERM["sync_thermostat():\nUpdate thermostat state"]
    SYNC_THERM --> SYNC_PANEL["sync_panel():\nUpdate panel and circuits"]
    SYNC_PANEL --> UPDATE_SYS["update_system():\nUpdate HVAC system"]
    UPDATE_SYS --> UPDATE_MOD["update_model():\nUpdate thermal model"]
    UPDATE_MOD --> POSTSYNC["postsync():\nFinalize state"]
    POSTSYNC --> END["End Timestep"]
```

The simulation process includes:

1. Resetting accumulators for the next timestep
2. Updating the thermostat state based on indoor temperature
3. Processing the electrical panel and attached circuits
4. Updating the HVAC system based on thermostat commands
5. Solving the thermal model to determine new temperatures
6. Finalizing the house state for the current timestep

Sources: [residential/house_e.cpp:561-513]()

## Usage Example

Here's an example of how to define a house in a GridLAB-D model:

```
object house {
    name "single_family_home";
    floor_area 2500 sf;
    ceiling_height 8 ft;
    thermal_integrity_level NORMAL;
    air_temperature 72 degF;
    mass_temperature 72 degF;
    heating_setpoint 68 degF;
    cooling_setpoint 76 degF;
    heating_system_type HEAT_PUMP;
    cooling_system_type ELECTRIC;
    thermostat_deadband 2 degF;
    object ZIPload {
        name "miscellaneous_load";
        base_power 0.5 kW;
        heat_fraction 0.9;
        power_fraction 0.3;
        current_fraction 0.3;
        impedance_fraction 0.4;
    };
}
```

This example creates a 2,500 square foot house with normal thermal integrity, heat pump heating, and electric cooling. It also attaches a ZIP load to represent miscellaneous electrical usage.

Sources: [residential/autotest/test_commercial_meters.glm:173-196](), [residential/autotest/test_external_voltage.glm:28-61]()

## Integration with Other Systems

The house model integrates with other GridLAB-D modules:

```mermaid
graph TD
    subgraph "Residential Module"
        HOUSE["house_e"]
        APPLIANCES["Appliances"]
        WATERHEATER["Water Heater"]
        HVAC["HVAC System"]
    end
    
    subgraph "Climate Module"
        CLIMATE["climate"]
        TEMPERATURE["Temperature"]
        HUMIDITY["Humidity"]
        SOLAR["Solar Radiation"]
    end
    
    subgraph "Powerflow Module"
        METER["triplex_meter/load"]
        VOLTAGE["Voltage"]
        CURRENT["Current"]
    end
    
    CLIMATE --> HOUSE
    TEMPERATURE --> HVAC
    SOLAR --> HOUSE
    HOUSE --> METER
    APPLIANCES --> HOUSE
    WATERHEATER --> HOUSE
    HVAC --> HOUSE
```

The house model receives weather data from the climate module, connects to the power system through the powerflow module, and can contain various appliance models from the residential module.

Sources: [residential/house_e.h:70-77](), [residential/house_e.cpp:253-301](), [residential/init.cpp:39-80]()

## Advanced Features

### Deltamode Support

The house model supports deltamode operation for sub-second simulations, allowing it to participate in fast-timescale phenomena like motor starting dynamics or rapid voltage changes.

Sources: [residential/house_e.h:421-425](), [residential/init.cpp:54-56]()

### External Voltage Control

Houses can receive voltage inputs from external sources rather than from a connected meter, which is useful for co-simulation with other power system tools.

Sources: [residential/house_e.h:447-453](), [residential/autotest/test_external_voltage.glm:40-42]()

### Thermal Storage

The model supports thermal storage capabilities, which can be used to simulate load shifting and demand response strategies.

Sources: [residential/house_e.h:232-234](), [residential/house_e.cpp:605-607]()

---

# Page: Appliance Models

# Appliance Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [residential/autotest/data_hpwh_temp.csv](residential/autotest/data_hpwh_temp.csv)
- [residential/autotest/test_heatpump_waterheater.glm](residential/autotest/test_heatpump_waterheater.glm)
- [residential/clotheswasher.cpp](residential/clotheswasher.cpp)
- [residential/dishwasher.cpp](residential/dishwasher.cpp)
- [residential/dryer.cpp](residential/dryer.cpp)
- [residential/evcharger.cpp](residential/evcharger.cpp)
- [residential/freezer.cpp](residential/freezer.cpp)
- [residential/lights.cpp](residential/lights.cpp)
- [residential/microwave.cpp](residential/microwave.cpp)
- [residential/occupantload.cpp](residential/occupantload.cpp)
- [residential/plugload.cpp](residential/plugload.cpp)
- [residential/range.cpp](residential/range.cpp)
- [residential/refrigerator.cpp](residential/refrigerator.cpp)
- [residential/waterheater.cpp](residential/waterheater.cpp)
- [residential/waterheater.h](residential/waterheater.h)

</details>



This page documents the residential appliance models in GridLAB-D, focusing on how various household appliances are simulated within the residential module. These models represent the electrical behavior, energy consumption patterns, and thermal characteristics of common household appliances.

For information about the overall residential module architecture, see [Residential Module](#3).

## Overview

The residential module includes several detailed appliance models that simulate the behavior of common household devices. Each appliance is implemented as a C++ class that inherits from the `residential_enduse` base class, which provides common functionality for all residential loads.

The appliance models simulate:
- Power consumption patterns
- Thermal characteristics (where applicable)
- Operational states and cycles
- Response to voltage conditions
- Heat gain to the building

These models can be used to study load profiles, demand response, and the impact of appliances on the distribution system.

Sources: [residential/waterheater.cpp:1-167](), [residential/lights.cpp:1-47](), [residential/microwave.cpp:1-22]()

## Common Appliance Model Structure

All appliance models in GridLAB-D share a common structure through inheritance from the `residential_enduse` class.

```mermaid
classDiagram
    class residential_enduse {
        +gld::complex load.power
        +gld::complex load.current
        +gld::complex load.admittance
        +gld::complex load.total
        +double load.heatgain_fraction
        +double load.power_factor
        +loadshape shape
        +create()
        +init()
        +sync()
    }
    
    residential_enduse <|-- waterheater
    residential_enduse <|-- lights
    residential_enduse <|-- plugload
    residential_enduse <|-- refrigerator
    residential_enduse <|-- freezer
    residential_enduse <|-- microwave
    residential_enduse <|-- range
    residential_enduse <|-- dryer
    residential_enduse <|-- clotheswasher
    residential_enduse <|-- dishwasher
    residential_enduse <|-- evcharger
    residential_enduse <|-- occupantload
    
    class waterheater {
        +double tank_volume
        +double tank_setpoint
        +double temperature
        +enumeration current_model
        +enumeration heat_mode
        +sync()
        +presync()
        +postsync()
    }
    
    class lights {
        +enumeration type
        +enumeration placement
        +double power_density
        +double installed_power
        +sync()
    }
    
    class plugload {
        +double demand
        +double installed_power
        +sync()
    }
```

Each appliance model implements:
1. A `create()` method to initialize default values
2. An `init()` method to set up the model based on user parameters
3. A `sync()` method to update the model state at each timestep
4. Various state variables specific to the appliance type

Sources: [residential/waterheater.h:172-446](), [residential/lights.cpp:49-91](), [residential/plugload.cpp:26-66]()

## Water Heater Model

The water heater model is one of the most complex appliance models, supporting multiple modeling approaches including single-node, two-node, and multi-layer thermal models, as well as different heating technologies.

### Model Types

```mermaid
flowchart TD
    subgraph "Water Heater Models"
        ONE["ONENODE Model"] --> |"Simple single-mass"| THERMAL["Thermal Model"]
        TWO["TWONODE Model"] --> |"Thermocline model"| THERMAL
        MULTI["MULTILAYER Model"] --> |"Detailed stratification"| THERMAL
        FORTRAN["FORTRAN Model"] --> |"External model"| THERMAL
    end
    
    THERMAL --> MODES["Heating Modes"]
    
    subgraph "Heating Modes"
        ELEC["ELECTRIC"]
        GAS["GASHEAT"]
        HP["HEAT_PUMP"]
    end
    
    THERMAL --> LOCATION["Location"]
    
    subgraph "Location"
        IN["INSIDE"]
        GAR["GARAGE"]
    end
```

### Key Properties

The water heater model includes the following key properties:

| Property | Description | Default |
|----------|-------------|---------|
| `tank_volume` | Volume of water in gallons | 50 gal |
| `tank_setpoint` | Desired water temperature | 120-130°F |
| `thermostat_deadband` | Temperature range for control | 2-5°F |
| `heating_element_capacity` | Power rating of heating element | 4.5 kW |
| `tank_UA` | Heat loss coefficient | ~2.0 Btu/hr·°F |
| `location` | Installation location | INSIDE or GARAGE |
| `heat_mode` | Heating technology | ELECTRIC, GASHEAT, or HEAT_PUMP |

### Thermal Model

The water heater model uses differential equations to simulate the temperature dynamics:

For the one-node model:
- Single mass of water with uniform temperature
- Heat loss to ambient based on tank_UA
- Heat input from heating element when active

For the two-node model:
- Separate hot and cold water layers with a thermocline
- Thermocline height changes with water draws
- Different heat loss rates for each layer

For the multi-layer model:
- Multiple layers with heat transfer between layers
- Detailed modeling of stratification effects
- More accurate for heat pump water heaters

### Operational States

The water heater cycles through different states based on temperature:

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> ON: Temperature < Tset - deadband/2
    ON --> OFF: Temperature > Tset + deadband/2
    
    state "Heat Pump Mode" as HP {
        HP_OFF --> HP_ON: EnergyTake > compressor_min_threshold
        HP_ON --> HP_OFF: EnergyTake < heating_element_min_threshold
        HP_ON --> ELEMENT: EnergyTake > compressor_max_threshold
        ELEMENT --> HP_ON: EnergyTake < heating_element_min_threshold
    }
```

Sources: [residential/waterheater.cpp:73-777](), [residential/waterheater.h:172-446]()

## Lighting Model

The lighting model simulates different types of residential lighting technologies with varying power factors and ZIP load compositions.

### Light Types

The model supports five lighting technologies:

| Type | Power Factor | ZIP Composition (Z,I,P) |
|------|--------------|-------------------------|
| INCANDESCENT | 1.00 | (1, 0, 0) |
| FLUORESCENT | 0.95 | (0.4, 0, 0.6) |
| CFL | 0.92 | (0.4, 0, 0.6) |
| SSL | 0.90 | (0.8, 0.1, 0.1) |
| HID | 0.97 | (0.8, 0.1, 0.1) |

### Key Properties

| Property | Description |
|----------|-------------|
| `type` | Lighting technology type |
| `placement` | INDOOR or OUTDOOR (affects heat gain) |
| `installed_power` | Total lighting capacity in kW |
| `power_density` | Installed power per floor area (W/sf) |
| `demand` | Current usage as fraction of capacity |

### Operation

The lighting model calculates power consumption based on:
- Installed capacity
- Current demand (from schedule or direct input)
- Voltage conditions (for voltage-dependent loads)
- Power factor and ZIP composition based on light type

Heat gain to the building is calculated as 90% of power consumption for indoor lighting and 0% for outdoor lighting.

Sources: [residential/lights.cpp:26-134](), [residential/lights.cpp:209-252]()

## Refrigerator and Freezer Models

The refrigerator and freezer models simulate the thermal and electrical behavior of these appliances using a simplified thermal model.

### Thermal Model

Both models use a differential equation approach:

```
dT/dt = (Tout - T - Qr/UA) / (Cf/(UA))
```

Where:
- T is the internal temperature
- Tout is the ambient temperature
- Qr is the cooling rate when the compressor is on
- UA is the heat transfer coefficient
- Cf is the thermal mass of the contents

### Operational States

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> ON: Temperature > Tset + deadband/2
    ON --> OFF: Temperature < Tset - deadband/2
    ON --> STALLED: Voltage < stall_voltage
    STALLED --> TRIPPED: Time > trip_delay
    TRIPPED --> OFF: Time > reset_delay
```

### Key Properties

| Property | Description | Default |
|----------|-------------|---------|
| `size` | Volume in cubic feet | 20-40 cf |
| `rated_capacity` | Cooling capacity | ~700 BTU/h |
| `temperature` | Current internal temperature | - |
| `setpoint` | Target temperature | 35-39°F (refrigerator), 10-20°F (freezer) |
| `deadband` | Thermostat deadband | 2-3°F |
| `UA` | Heat transfer coefficient | ~0.6 BTU/h·°F |

Sources: [residential/refrigerator.cpp:50-763](), [residential/freezer.cpp:50-368]()

## Cooking Appliances

### Microwave Model

The microwave model simulates the operation of a microwave oven with simple on/off cycles.

Key properties:
- `installed_power`: Rated power (typically 700-1800W)
- `standby_power`: Power draw when not operating
- `cycle_length`: Duration of operation cycles
- `state`: ON or OFF

The model can operate in either a scheduled mode using a loadshape or an explicit mode with random operation cycles.

Sources: [residential/microwave.cpp:22-127](), [residential/microwave.cpp:161-271]()

### Range Model

The range model simulates electric ranges and ovens with multiple heating elements and operational modes.

Key components:
- Cooktop with multiple power settings
- Oven with thermal model similar to water heater
- Multiple operational states for different cooking modes

The model tracks:
- Energy consumption for different cooking modes
- Thermal behavior of the oven
- Heat gain to the building

Sources: [residential/range.cpp:10-135](), [residential/range.cpp:155-221]()

## Laundry Appliances

### Clothes Washer Model

The clothes washer model simulates the different operational cycles of a washing machine:

- PREWASH: Initial water filling and agitation
- WASH: Main washing cycle
- SPIN cycles: Multiple spin cycles with different speeds

The model includes:
- Different power levels for each operational state
- Water usage modeling
- Heat gain to the building

Sources: [residential/clotheswasher.cpp:19-142](), [residential/clotheswasher.cpp:143-185]()

### Dryer Model

The dryer model simulates the operation of an electric clothes dryer with the following states:

```mermaid
stateDiagram-v2
    [*] --> STOPPED
    STOPPED --> CONTROL_ONLY: Queue > threshold
    CONTROL_ONLY --> MOTOR_ONLY: Control cycle complete
    MOTOR_ONLY --> MOTOR_COIL_ONLY: Motor cycle complete
    MOTOR_COIL_ONLY --> MOTOR_ONLY: Heating cycle complete
    MOTOR_ONLY --> STOPPED: Drying complete
    
    state "Fault States" as FAULT {
        STALLED --> TRIPPED: Time > trip_delay
        TRIPPED --> STOPPED: Time > reset_delay
    }
    
    MOTOR_ONLY --> STALLED: Voltage < stall_voltage
    MOTOR_COIL_ONLY --> STALLED: Voltage < stall_voltage
```

Key properties:
- `motor_power`: Power consumption of the motor
- `dryer_coil_power`: Power consumption of the heating element
- `controls_power`: Power consumption of the controls
- `queue`: Accumulated laundry load
- `state`: Current operational state

Sources: [residential/dryer.cpp:19-148](), [residential/dryer.cpp:155-221]()

## Dishwasher Model

The dishwasher model simulates the operation of an electric dishwasher with multiple operational cycles:

- CONTROL_ONLY: Initial control cycle
- MOTOR_ONLY: Water circulation cycles
- MOTOR_COIL_ONLY: Wash cycles with heated water
- COIL_ONLY: Water heating cycles
- HEATEDDRY_ONLY: Heated drying cycle

The model includes:
- Different power levels for each operational state
- Multiple pulse intervals for different cycles
- Heat gain to the building

Sources: [residential/dishwasher.cpp:10-147](), [residential/dishwasher.cpp:155-190]()

## Plug Loads

The plug load model represents miscellaneous electric loads in a residence that are not explicitly modeled by other appliance models.

Key properties:
- `installed_power`: Total capacity of plug loads
- `demand`: Current usage as fraction of capacity
- `power_factor`: Power factor of the load (default 0.90)
- `heat_gain_fraction`: Fraction of power that becomes heat (default 0.90)

The model can use a loadshape to define the demand profile over time.

Sources: [residential/plugload.cpp:10-66](), [residential/plugload.cpp:92-134]()

## EV Charger Model

The EV charger model simulates the charging behavior of electric vehicles based on trip patterns and charging levels.

```mermaid
stateDiagram-v2
    [*] --> HOME_IDLE
    HOME_IDLE --> WORK_TRIP: Work departure probability
    HOME_IDLE --> SHORT_TRIP: Short trip departure probability
    HOME_IDLE --> LONG_TRIP: Long trip departure probability (hybrid only)
    
    WORK_TRIP --> WORK_CHARGING: Charge at work enabled
    WORK_TRIP --> WORK_IDLE: Charge at work disabled
    WORK_CHARGING --> WORK_IDLE: Fully charged
    WORK_IDLE --> HOME_CHARGING: Return home probability
    
    SHORT_TRIP --> HOME_CHARGING: Return home probability
    LONG_TRIP --> HOME_CHARGING: Return home probability
    
    HOME_CHARGING --> HOME_IDLE: Fully charged
```

Key properties:
- `vehicle_type`: ELECTRIC or HYBRID
- `charger_type`: LOW, MEDIUM, or HIGH power
- `state`: Current vehicle state (HOME, WORK, TRIP)
- `charge_at_work`: Whether workplace charging is available
- `battery_capacity`: Vehicle battery capacity

The model uses probability distributions for trip departures and returns based on time of day and day of week.

Sources: [residential/evcharger.cpp:7-73](), [residential/evcharger.cpp:86-246]()

## Occupant Load Model

The occupant load model simulates the internal heat gain from occupants in a residence.

Key properties:
- `number_of_occupants`: Number of people in the residence
- `occupancy_fraction`: Fraction of occupants present at any time
- `heatgain_per_person`: Heat gain per person (default 400 BTU/h)

The model calculates the total heat gain as:
```
load.heatgain = number_of_occupants * occupancy_fraction * heatgain_per_person
```

This heat gain is added to the building's internal gains but does not consume electricity.

Sources: [residential/occupantload.cpp:10-47](), [residential/occupantload.cpp:54-120]()

## Heat Pump Water Heater Model

The heat pump water heater (HPWH) is a specialized version of the water heater model that uses a heat pump to heat water more efficiently than resistance elements.

```mermaid
flowchart TD
    subgraph "Heat Pump Water Heater"
        HP["Heat Pump"] -->|"Primary heating"| TANK["Water Tank"]
        ELEMENT["Resistance Element"] -->|"Backup heating"| TANK
        CONTROL["Control Logic"] --> HP
        CONTROL --> ELEMENT
        AMBIENT["Ambient Air"] -->|"Heat source"| HP
    end
    
    subgraph "Control Logic"
        ENERGY["Energy Take"] -->|"Determines mode"| MODE["Operating Mode"]
        TEMP["Water Temperature"] --> ENERGY
        MODE -->|"< min threshold"| HPMODE["Heat Pump Mode"]
        MODE -->|"> max threshold"| ELEMMODE["Element Mode"]
    end
```

Key properties specific to HPWH:
- `heat_mode`: Set to HEAT_PUMP
- `HP_COP`: Coefficient of Performance (efficiency ratio)
- `energytake`: Amount of energy needed to reach setpoint
- `compressor_max_threshold`: Threshold to switch to resistance element
- `compressor_min_threshold`: Threshold to activate heat pump
- `heating_element_min_threshold`: Threshold to switch back to heat pump

The HPWH model calculates the COP based on ambient temperature and adjusts energy consumption accordingly. It switches between the heat pump and resistance element based on the energy needed to reach the setpoint.

Sources: [residential/waterheater.cpp:234-245](), [residential/waterheater.h:231-237](), [residential/autotest/test_heatpump_waterheater.glm:194-227]()

---

# Page: Generators Module

# Generators Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generators/Makefile.mk](generators/Makefile.mk)
- [generators/battery.cpp](generators/battery.cpp)
- [generators/battery.h](generators/battery.h)
- [generators/central_dg_control.cpp](generators/central_dg_control.cpp)
- [generators/controller_dg.cpp](generators/controller_dg.cpp)
- [generators/controller_dg.h](generators/controller_dg.h)
- [generators/diesel_dg.cpp](generators/diesel_dg.cpp)
- [generators/diesel_dg.h](generators/diesel_dg.h)
- [generators/generators.h](generators/generators.h)
- [generators/init.cpp](generators/init.cpp)
- [generators/inverter.cpp](generators/inverter.cpp)
- [generators/inverter.h](generators/inverter.h)
- [generators/inverter_dyn.cpp](generators/inverter_dyn.cpp)
- [generators/inverter_dyn.h](generators/inverter_dyn.h)
- [generators/solar.cpp](generators/solar.cpp)
- [generators/solar.h](generators/solar.h)
- [generators/sync_ctrl.cpp](generators/sync_ctrl.cpp)
- [generators/sync_ctrl.h](generators/sync_ctrl.h)
- [generators/windturb_dg.cpp](generators/windturb_dg.cpp)
- [generators/windturb_dg.h](generators/windturb_dg.h)
- [powerflow/Makefile.mk](powerflow/Makefile.mk)
- [powerflow/series_compensator.cpp](powerflow/series_compensator.cpp)
- [powerflow/series_compensator.h](powerflow/series_compensator.h)
- [powerflow/sync_check.cpp](powerflow/sync_check.cpp)
- [powerflow/sync_check.h](powerflow/sync_check.h)
- [powerflow/vfd.cpp](powerflow/vfd.cpp)
- [powerflow/vfd.h](powerflow/vfd.h)

</details>



The Generators Module in GridLAB-D provides a comprehensive framework for modeling distributed energy resources (DERs) including solar panels, wind turbines, batteries, diesel generators, and inverters. This module enables the simulation of power generation, energy storage, and grid integration capabilities of these resources within power distribution systems.

This page focuses on the core components and functionality of the Generators Module. For information about specific power flow calculations, see [Power Flow Module](#2).

## Overview

The Generators Module contains various generator models that can be connected to the power flow network to simulate distributed generation. These models include both conventional generators (diesel, synchronous) and renewable energy sources (solar, wind), along with power electronic interfaces (inverters) and energy storage systems (batteries).

```mermaid
graph TD
    subgraph "Generators Module"
        GEN["generators.h"]
        
        subgraph "Generation Sources"
            DIESEL["diesel_dg.h/.cpp"]
            WIND["windturb_dg.h/.cpp"]
            SOLAR["solar.h/.cpp"]
        end
        
        subgraph "Power Electronics"
            INV["inverter.h/.cpp"]
            INV_DYN["inverter_dyn.h/.cpp"]
            RECT["rectifier.h/.cpp"]
        end
        
        subgraph "Energy Storage"
            BATT["battery.h/.cpp"]
            ES["energy_storage.h/.cpp"]
        end
        
        subgraph "Control Systems"
            SYNC_CTRL["sync_ctrl.h/.cpp"]
            CTRL_DG["controller_dg.h/.cpp"]
            CENTRAL["central_dg_control.h/.cpp"]
        end
    end
    
    GEN --> DIESEL
    GEN --> WIND
    GEN --> SOLAR
    GEN --> INV
    GEN --> INV_DYN
    GEN --> RECT
    GEN --> BATT
    GEN --> ES
    GEN --> SYNC_CTRL
    GEN --> CTRL_DG
    GEN --> CENTRAL
```

Sources: [generators/init.cpp:15-26](), [generators/generators.h:1-18]()

## Key Components

### Generation Sources

#### Solar Panel

The `solar` class models photovoltaic panels that convert solar radiation into DC electricity. It supports multiple panel types and solar radiation models.

```mermaid
classDiagram
    class solar {
        +enum PANEL_TYPE
        +enum SOLAR_TILT_MODEL
        +enum SOLAR_POWER_MODEL
        +double efficiency
        +double area
        +double Insolation
        +double P_Out
        +double V_Out
        +double I_Out
        +create()
        +init()
        +presync()
        +sync()
        +postsync()
    }
```

Key features:
- Multiple panel types (single/multi-crystal silicon, amorphous silicon, thin film)
- Various solar tilt models (Liu-Jordan, SOLPOS, player value)
- Power output models (base efficiency, flat plate, PV curve)
- Temperature effects on panel efficiency
- Shading and soiling factors

Sources: [generators/solar.h:11-205](), [generators/solar.cpp:15-144]()

#### Wind Turbine

The `windturb_dg` class models wind turbines that convert wind energy into electrical power.

Key features:
- Multiple turbine models (generic, manufacturer-specific)
- Power curve or coefficient of performance implementations
- Wind speed sources (built-in, climate data, user-specified)
- Synchronous or induction generator types

Sources: [generators/windturb_dg.h:21-50](), [generators/windturb_dg.cpp:26-67]()

#### Diesel Generator

The `diesel_dg` class models diesel-powered synchronous generators with detailed dynamics.

Key features:
- Dynamic synchronous machine model
- Governor control systems (DEGOV1, GAST, GGOV1)
- Automatic voltage regulator (AVR)
- Constant power or droop control modes
- Subtransient, transient, and steady-state dynamics

Sources: [generators/diesel_dg.h:148-213](), [generators/diesel_dg.cpp:24-33]()

### Power Electronics

#### Inverter

The `inverter` class models power electronic devices that convert DC to AC power, with various control modes.

```mermaid
classDiagram
    class inverter {
        +enum INVERTER_TYPE
        +enum FOUR_QUADRANT_CONTROL_MODE
        +double V_In
        +double I_In
        +double P_In
        +complex VA_Out
        +double P_Out
        +double Q_Out
        +double inverter_efficiency
        +create()
        +init()
        +presync()
        +sync()
        +postsync()
    }
```

Key features:
- Multiple inverter types (two-pulse, six-pulse, PWM, four-quadrant)
- Various control modes (constant PQ, constant PF, volt-var, volt-watt)
- IEEE 1547 compliance checks
- Efficiency models
- Ramp rate controls

Sources: [generators/inverter.h:91-99](), [generators/inverter.cpp:25-43]()

#### Dynamic Inverter

The `inverter_dyn` class provides a more detailed model of inverters with grid-forming and grid-following capabilities.

Key features:
- Grid-forming mode (voltage source)
- Grid-following mode (current source)
- Detailed control loops (PLL, current control)
- Frequency-watt and volt-var droop control
- Current limiting and protection functions

Sources: [generators/inverter_dyn.h:106-124](), [generators/inverter_dyn.cpp:9-37]()

### Energy Storage

#### Battery

The `battery` class models energy storage devices with charging and discharging capabilities.

Key features:
- State of charge tracking
- Charging/discharging efficiency
- Temperature effects
- Multiple battery chemistries
- Cycle life tracking

Sources: [generators/battery.h:21-29](), [generators/battery.cpp:26-46]()

### Control Systems

#### Synchronization Control

The `sync_ctrl` class implements synchronization control functionality for connecting generators to the grid.

```mermaid
classDiagram
    class sync_ctrl {
        +bool sct_armed_flag
        +double sct_freq_tol_ub_hz
        +double sct_freq_tol_lb_hz
        +double sct_volt_mag_tol_pu
        +double pp_t_ctrl_sec
        +double pp_t_mon_sec
        +create()
        +init()
        +presync()
        +sync()
        +postsync()
    }
```

Key features:
- Frequency and voltage synchronization checks
- PI controllers for frequency and voltage matching
- Mode transitions between monitoring and control
- Integration with synchronization check functionality

Sources: [generators/sync_ctrl.h:15-32](), [generators/sync_ctrl.cpp:26-39]()

## Module Architecture

The Generators Module integrates with the Power Flow Module through a well-defined interface. Generator objects connect to nodes in the power flow network and inject power or current based on their operating characteristics.

```mermaid
graph TD
    subgraph "Power Flow Module"
        NODE["node.h/.cpp"]
        LINK["link.h/.cpp"]
        SYNC_CHECK["sync_check.h/.cpp"]
    end
    
    subgraph "Generators Module"
        GEN_OBJ["generators.h"]
        
        DIESEL["diesel_dg.h/.cpp"]
        WIND["windturb_dg.h/.cpp"]
        SOLAR["solar.h/.cpp"]
        INV["inverter.h/.cpp"]
        INV_DYN["inverter_dyn.h/.cpp"]
        BATT["battery.h/.cpp"]
        SYNC_CTRL["sync_ctrl.h/.cpp"]
    end
    
    NODE --> DIESEL
    NODE --> WIND
    NODE --> INV
    NODE --> INV_DYN
    
    SOLAR --> INV
    SOLAR --> INV_DYN
    
    BATT --> INV
    BATT --> INV_DYN
    
    SYNC_CHECK --> SYNC_CTRL
    
    GEN_OBJ --> DIESEL
    GEN_OBJ --> WIND
    GEN_OBJ --> SOLAR
    GEN_OBJ --> INV
    GEN_OBJ --> INV_DYN
    GEN_OBJ --> BATT
    GEN_OBJ --> SYNC_CTRL
```

Sources: [generators/init.cpp:44-55](), [powerflow/sync_check.cpp:28-39]()

### Simulation Modes

The Generators Module supports two main simulation modes:

1. **Quasi-Steady State (QSTS)**: Traditional time-series simulation with discrete time steps
2. **Deltamode**: High-resolution dynamic simulation for transient analysis

Many generator objects implement both modes, with deltamode providing more detailed dynamics for fast transient events.

```mermaid
sequenceDiagram
    participant Core as GridLAB-D Core
    participant Gen as Generators Module
    participant PF as Power Flow Module
    
    Core->>Gen: init()
    Gen->>PF: Register with nodes
    
    loop QSTS Simulation
        Core->>Gen: presync()
        Core->>Gen: sync()
        Gen->>PF: Inject power/current
        PF->>Gen: Update voltages
        Core->>Gen: postsync()
    end
    
    alt Deltamode Triggered
        Core->>Gen: preupdate()
        loop Deltamode Iterations
            Core->>Gen: interupdate()
            Gen->>PF: Update current injections
            PF->>Gen: Update voltages
        end
        Core->>Gen: postupdate()
    end
```

Sources: [generators/solar.cpp:137-141](), [generators/inverter_dyn.cpp:137-142](), [generators/diesel_dg.cpp:137-142]()

## Inverter Models

Inverters are a critical component in the Generators Module, serving as the interface between DC sources (solar, batteries) and the AC grid.

### Inverter Types and Control Modes

The module supports several inverter types and control modes:

| Inverter Type | Description | Control Modes |
|---------------|-------------|--------------|
| Two-Pulse | Simple two-pulse inverter | Constant V, Constant PQ |
| Six-Pulse | Six-pulse inverter | Constant V, Constant PQ |
| PWM | Pulse-width modulation inverter | Constant V, Constant PQ, Constant PF |
| Four-Quadrant | Advanced four-quadrant inverter | Constant PQ, Constant PF, Volt-VAR, Volt-Watt, Load Following |

Sources: [generators/inverter.cpp:37-54]()

### Dynamic Inverter Control Modes

The dynamic inverter model (`inverter_dyn`) supports more advanced control modes:

| Control Mode | Description |
|--------------|-------------|
| Grid-Forming | Acts as a voltage source, can operate in islanded mode |
| Grid-Following | Acts as a current source, requires grid connection |
| GFL Current Source | Simplified grid-following model using current source representation |

Sources: [generators/inverter_dyn.cpp:20-27]()

```mermaid
graph TD
    subgraph "Inverter Models"
        INV["inverter.h/.cpp"]
        INV_DYN["inverter_dyn.h/.cpp"]
    end
    
    subgraph "DC Sources"
        SOLAR["solar.h/.cpp"]
        BATT["battery.h/.cpp"]
    end
    
    subgraph "Grid Interface"
        NODE["node (from powerflow)"]
    end
    
    SOLAR -->|"DC Power"| INV
    BATT -->|"DC Power"| INV
    INV -->|"AC Power/Current"| NODE
    
    SOLAR -->|"DC Power"| INV_DYN
    BATT -->|"DC Power"| INV_DYN
    INV_DYN -->|"AC Power/Current"| NODE
```

Sources: [generators/inverter.h:91-99](), [generators/inverter_dyn.h:106-124]()

## Synchronization Control

The synchronization control functionality enables safe connection of generators to the grid by ensuring voltage, frequency, and phase angle are within acceptable limits.

### Sync Check and Control

The `sync_check` object (in the Power Flow Module) monitors the voltage and frequency differences across an open switch, while the `sync_ctrl` object (in the Generators Module) actively controls a generator to match grid conditions.

```mermaid
graph TD
    subgraph "Power Flow Module"
        SWITCH["switch"]
        SYNC_CHECK["sync_check"]
    end
    
    subgraph "Generators Module"
        SYNC_CTRL["sync_ctrl"]
        GEN["diesel_dg/inverter_dyn"]
    end
    
    SWITCH -->|"parent"| SYNC_CHECK
    SYNC_CHECK -->|"monitors"| SWITCH
    SYNC_CTRL -->|"references"| SYNC_CHECK
    SYNC_CTRL -->|"controls"| GEN
    GEN -->|"adjusts output"| SWITCH
```

Sources: [generators/sync_ctrl.cpp:26-39](), [powerflow/sync_check.cpp:28-39]()

### Synchronization Process

The synchronization process involves two main modes:

1. **Mode A**: Active control mode where the generator parameters are adjusted to match grid conditions
2. **Mode B**: Monitoring mode where the system checks if synchronization conditions are maintained

```mermaid
stateDiagram-v2
    [*] --> "Mode A"
    "Mode A" --> "Mode B": Metrics satisfied for pp_t_ctrl_sec
    "Mode B" --> "Mode A": Metrics violated
    "Mode B" --> "Switch Closed": Metrics satisfied for pp_t_mon_sec
    "Switch Closed" --> [*]
```

Sources: [generators/sync_ctrl.cpp:142-186]()

## Solar Panel Model

The solar panel model converts solar radiation into DC electricity based on panel characteristics and environmental conditions.

### Solar Power Models

The module supports three power calculation models:

1. **Base Efficiency**: Simple efficiency-based model
2. **Flat Plate**: Temperature-adjusted flat plate model
3. **PV Curve**: Detailed I-V curve model based on panel characteristics

```mermaid
graph TD
    subgraph "Solar Model"
        SOLAR["solar.h/.cpp"]
        
        subgraph "Inputs"
            INSOLATION["Insolation"]
            TEMP["Temperature"]
            WIND["Wind Speed"]
        end
        
        subgraph "Parameters"
            AREA["Area"]
            EFF["Efficiency"]
            PANEL["Panel Type"]
            TILT["Tilt Angle"]
            AZIMUTH["Orientation Azimuth"]
        end
        
        subgraph "Outputs"
            P_OUT["P_Out"]
            V_OUT["V_Out"]
            I_OUT["I_Out"]
        end
    end
    
    INSOLATION --> SOLAR
    TEMP --> SOLAR
    WIND --> SOLAR
    
    AREA --> SOLAR
    EFF --> SOLAR
    PANEL --> SOLAR
    TILT --> SOLAR
    AZIMUTH --> SOLAR
    
    SOLAR --> P_OUT
    SOLAR --> V_OUT
    SOLAR --> I_OUT
```

Sources: [generators/solar.h:76-99](), [generators/solar.cpp:186-204]()

### Solar-Inverter Integration

Solar panels typically connect to inverters to convert DC output to AC for grid connection:

```mermaid
sequenceDiagram
    participant Climate as Climate Module
    participant Solar as solar
    participant Inverter as inverter/inverter_dyn
    participant Grid as Power Flow Module
    
    Climate->>Solar: Insolation, Temperature, Wind
    Solar->>Solar: Calculate DC output
    Solar->>Inverter: DC voltage and current
    Inverter->>Inverter: Convert DC to AC
    Inverter->>Grid: Inject AC power/current
```

Sources: [generators/solar.cpp:165-181](), [generators/inverter.cpp:165-181]()

## Diesel Generator Model

The diesel generator model provides a detailed representation of synchronous generators driven by diesel engines.

### Generator Types

The module supports two main types of diesel generators:

1. **Non-Dynamic Constant PQ**: Simplified model with constant power output
2. **Dynamic Synchronous**: Detailed model with machine dynamics, governor, and exciter

```mermaid
graph TD
    subgraph "Diesel Generator"
        DG["diesel_dg.h/.cpp"]
        
        subgraph "Machine Model"
            SYNC["Synchronous Machine"]
            GOV["Governor"]
            AVR["Automatic Voltage Regulator"]
        end
        
        subgraph "Governor Types"
            DEGOV1["DEGOV1"]
            GAST["GAST"]
            GGOV1["GGOV1"]
        end
        
        subgraph "Exciter Types"
            SEXS["Simplified Excitation System"]
        end
    end
    
    DG --> SYNC
    DG --> GOV
    DG --> AVR
    
    GOV --> DEGOV1
    GOV --> GAST
    GOV --> GGOV1
    
    AVR --> SEXS
```

Sources: [generators/diesel_dg.h:148-213](), [generators/diesel_dg.cpp:36-43]()

### Dynamic Model

The dynamic model includes detailed representations of:

- Subtransient, transient, and steady-state machine dynamics
- Governor control for frequency/power regulation
- Exciter control for voltage regulation
- Mechanical-electrical power conversion

Sources: [generators/diesel_dg.cpp:60-79]()

## Module Integration

The Generators Module integrates with other GridLAB-D modules to create comprehensive power system simulations.

### Climate Integration

Many generator models (especially solar and wind) depend on climate data:

```mermaid
graph TD
    subgraph "Climate Module"
        CLIMATE["climate"]
        SOLAR_RAD["Solar Radiation"]
        TEMP["Temperature"]
        WIND["Wind Speed"]
    end
    
    subgraph "Generators Module"
        SOLAR["solar"]
        WIND_TURB["windturb_dg"]
    end
    
    SOLAR_RAD -->|"Insolation"| SOLAR
    TEMP -->|"Ambient Temperature"| SOLAR
    WIND -->|"Wind Speed"| WIND_TURB
```

Sources: [generators/solar.cpp:242-299](), [generators/windturb_dg.cpp:242-299]()

### Power Flow Integration

Generator objects connect to the power flow network through nodes:

```mermaid
graph TD
    subgraph "Generators Module"
        DIESEL["diesel_dg"]
        WIND["windturb_dg"]
        INV["inverter"]
        INV_DYN["inverter_dyn"]
    end
    
    subgraph "Power Flow Module"
        NODE["node"]
        METER["meter"]
    end
    
    DIESEL -->|"Current Injection"| NODE
    WIND -->|"Current Injection"| NODE
    INV -->|"Current Injection"| NODE
    INV_DYN -->|"Current Injection"| NODE
    
    INV -->|"Power Measurement"| METER
    INV_DYN -->|"Power Measurement"| METER
```

Sources: [generators/inverter.cpp:135-142](), [generators/diesel_dg.cpp:135-142]()

## Conclusion

The Generators Module provides a comprehensive framework for modeling distributed energy resources in GridLAB-D. It supports a wide range of generator types, power electronic interfaces, and control systems, enabling detailed simulation of modern power distribution systems with high penetration of renewable energy and storage.

Key features include:
- Detailed models for solar, wind, and diesel generation
- Advanced inverter models with various control modes
- Energy storage models
- Synchronization control for grid connection
- Support for both quasi-steady state and dynamic simulations

This module is essential for studying the integration of distributed energy resources into the power grid and evaluating their impact on system operation and stability.

---

# Page: Inverter Models

# Inverter Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generators/battery.cpp](generators/battery.cpp)
- [generators/battery.h](generators/battery.h)
- [generators/central_dg_control.cpp](generators/central_dg_control.cpp)
- [generators/controller_dg.cpp](generators/controller_dg.cpp)
- [generators/controller_dg.h](generators/controller_dg.h)
- [generators/diesel_dg.cpp](generators/diesel_dg.cpp)
- [generators/diesel_dg.h](generators/diesel_dg.h)
- [generators/generators.h](generators/generators.h)
- [generators/init.cpp](generators/init.cpp)
- [generators/inverter.cpp](generators/inverter.cpp)
- [generators/inverter.h](generators/inverter.h)
- [generators/inverter_dyn.cpp](generators/inverter_dyn.cpp)
- [generators/inverter_dyn.h](generators/inverter_dyn.h)
- [generators/solar.cpp](generators/solar.cpp)
- [generators/solar.h](generators/solar.h)
- [generators/windturb_dg.cpp](generators/windturb_dg.cpp)
- [generators/windturb_dg.h](generators/windturb_dg.h)

</details>



## Purpose and Scope

This document describes the inverter models available in GridLAB-D's generators module. Inverters are power electronic devices that convert DC power to AC power, enabling the integration of renewable energy sources and energy storage systems with the electric grid. This page focuses on the implementation details, configuration options, and operational modes of inverter models in GridLAB-D. For information about synchronization control mechanisms, see [Synchronization Control](#4.2).

## Overview of Inverter Models

GridLAB-D provides two main inverter classes:
1. `inverter` - The original inverter model with various control modes
2. `inverter_dyn` - A more advanced dynamic inverter model with grid-forming and grid-following capabilities

Both models can be connected to DC sources such as solar panels, batteries, or other DC generators to convert their output to AC power for grid connection.

```mermaid
graph TD
    subgraph "Inverter Models"
        INV["inverter"]
        INV_DYN["inverter_dyn"]
    end
    
    subgraph "DC Sources"
        SOLAR["solar"]
        BATTERY["battery"]
        WIND["windturb_dg"]
    end
    
    subgraph "Grid Connection"
        NODE["node"]
        METER["meter"]
    end
    
    SOLAR --> INV
    BATTERY --> INV
    SOLAR --> INV_DYN
    BATTERY --> INV_DYN
    WIND --> INV
    
    INV --> NODE
    INV --> METER
    INV_DYN --> NODE
    INV_DYN --> METER
```

Sources: [generators/inverter.cpp:1-40](), [generators/inverter_dyn.cpp:1-40](), [generators/solar.cpp:1-40](), [generators/battery.cpp:1-40]()

## Basic Inverter Model (`inverter`)

The basic inverter model (`inverter` class) provides several operational modes and control strategies for grid-connected inverters.

### Inverter Types

The `inverter` class supports several inverter types, defined by the `inverter_type_v` enumeration:

| Type | Description |
|------|-------------|
| TWO_PULSE | Two-pulse inverter |
| SIX_PULSE | Six-pulse inverter |
| TWELVE_PULSE | Twelve-pulse inverter |
| PWM | Pulse-width modulation inverter |
| FOUR_QUADRANT | Four-quadrant inverter (can operate in all four quadrants of the P-Q plane) |

Sources: [generators/inverter.cpp:36-42]()

### Four-Quadrant Control Modes

When using the FOUR_QUADRANT inverter type, several control modes are available through the `four_quadrant_control_mode` parameter:

| Mode | Description |
|------|-------------|
| NONE | No specific control mode |
| CONSTANT_PQ | Maintains constant real and reactive power output |
| CONSTANT_PF | Maintains constant power factor |
| VOLT_VAR | Adjusts reactive power based on voltage (volt-var curve) |
| VOLT_WATT | Adjusts real power based on voltage (volt-watt curve) |
| VOLT_VAR_FREQ_PWR | Combined volt-var and frequency-watt control |
| LOAD_FOLLOWING | Adjusts output to follow a specific load |
| GROUP_LOAD_FOLLOWING | Coordinates with other inverters to follow a load |
| VOLTAGE_SOURCE | Operates as a voltage source inverter (VSI) |

Sources: [generators/inverter.cpp:44-54]()

### Generator Modes

The inverter can operate in different generator modes, which determine how the inverter interacts with the grid:

| Mode | Description |
|------|-------------|
| CONSTANT_V | Maintains constant voltage at the terminals |
| CONSTANT_PQ | Maintains constant real and reactive power output |
| CONSTANT_PF | Maintains constant power factor |
| SUPPLY_DRIVEN | Output is determined by the connected DC source |

Sources: [generators/inverter.cpp:65-70]()

### Dynamic Control Modes

For dynamic simulations (deltamode), the inverter can use either PI or PID controllers:

| Mode | Description |
|------|-------------|
| PI_CONTROLLER | Proportional-Integral controller |
| PID_CONTROLLER | Proportional-Integral-Derivative controller |

Sources: [generators/inverter.cpp:206-208]()

### Inverter Architecture

```mermaid
graph TD
    subgraph "Inverter Class"
        INV_TYPE["inverter_type_v"]
        CTRL_MODE["four_quadrant_control_mode"]
        GEN_MODE["gen_mode_v"]
        DYN_MODE["inverter_dyn_mode"]
        
        DC_IN["DC Input (V_In, I_In, P_In)"]
        AC_OUT["AC Output (VA_Out, power_A/B/C)"]
        
        CTRL_PARAMS["Control Parameters
        - P_Out, Q_Out
        - power_factor
        - Volt-VAR curve
        - Volt-Watt curve"]
        
        IEEE1547["IEEE 1547 Compliance
        - Voltage/frequency limits
        - Reconnect timing"]
    end
    
    DC_IN --> INV_TYPE
    INV_TYPE --> CTRL_MODE
    CTRL_MODE --> CTRL_PARAMS
    CTRL_PARAMS --> AC_OUT
    IEEE1547 --> AC_OUT
    GEN_MODE --> CTRL_MODE
    DYN_MODE --> CTRL_PARAMS
```

Sources: [generators/inverter.cpp:25-140](), [generators/inverter.cpp:210-256]()

## Advanced Dynamic Inverter Model (`inverter_dyn`)

The `inverter_dyn` class provides more advanced modeling capabilities, particularly for grid-forming and grid-following inverters in dynamic simulations.

### Control Modes

The `inverter_dyn` class supports two main control modes:

| Mode | Description |
|------|-------------|
| GRID_FORMING | Operates as a grid-forming inverter, establishing voltage and frequency |
| GRID_FOLLOWING | Operates as a grid-following inverter, synchronizing to the grid |
| GFL_CURRENT_SOURCE | Grid-following inverter represented as a current source |

Sources: [generators/inverter_dyn.cpp:20-23]()

### Grid-Following Modes

For grid-following operation, two modes are available:

| Mode | Description |
|------|-------------|
| BALANCED_POWER | Balanced three-phase power output |
| POSITIVE_SEQUENCE | Positive sequence control |

Sources: [generators/inverter_dyn.cpp:25-27]()

### Grid-Forming Modes

For grid-forming operation, two modes are available:

| Mode | Description |
|------|-------------|
| CONSTANT_DC_BUS | Assumes a constant DC bus voltage |
| DYNAMIC_DC_BUS | Models dynamic changes in DC bus voltage |

Sources: [generators/inverter_dyn.cpp:29-31]()

### Advanced Control Features

The `inverter_dyn` class includes several advanced control features:

1. **Frequency-Watt Control**: Adjusts real power output based on grid frequency
2. **Volt-VAR Control**: Adjusts reactive power output based on grid voltage
3. **Current Limiting**: Prevents overcurrent conditions
4. **Droop Control**: Provides frequency and voltage droop characteristics for grid-forming inverters

Sources: [generators/inverter_dyn.cpp:144-167](), [generators/inverter_dyn.cpp:177-206]()

### Dynamic Inverter Architecture

```mermaid
graph TD
    subgraph "inverter_dyn Class"
        CTRL_MODE["control_mode
        - GRID_FORMING
        - GRID_FOLLOWING
        - GFL_CURRENT_SOURCE"]
        
        subgraph "Grid-Following Components"
            PLL["Phase-Locked Loop (PLL)"]
            CURR_CTRL["Current Controller"]
            FREQ_WATT["Frequency-Watt Control"]
            VOLT_VAR["Volt-VAR Control"]
        end
        
        subgraph "Grid-Forming Components"
            DROOP["P-f and Q-V Droop Control"]
            VOLT_CTRL["Voltage Controller"]
            CURR_LIM["Current Limiting"]
            DC_BUS["DC Bus Model"]
        end
        
        DC_IN["DC Input"]
        AC_OUT["AC Output"]
        FILTER["Filter (Rfilter, Xfilter)"]
    end
    
    DC_IN --> CTRL_MODE
    
    CTRL_MODE -- "GRID_FOLLOWING" --> PLL
    PLL --> CURR_CTRL
    FREQ_WATT --> CURR_CTRL
    VOLT_VAR --> CURR_CTRL
    CURR_CTRL --> FILTER
    
    CTRL_MODE -- "GRID_FORMING" --> DROOP
    DROOP --> VOLT_CTRL
    VOLT_CTRL --> CURR_LIM
    DC_BUS --> CURR_LIM
    CURR_LIM --> FILTER
    
    FILTER --> AC_OUT
```

Sources: [generators/inverter_dyn.cpp:20-31](), [generators/inverter_dyn.cpp:87-142](), [generators/inverter_dyn.cpp:177-206]()

## IEEE 1547 Compliance

Both inverter models support IEEE 1547 compliance checking, which monitors voltage and frequency conditions and disconnects the inverter when violations occur.

### IEEE 1547 Versions

The inverter models support different versions of IEEE 1547:

| Version | Description |
|---------|-------------|
| NONE | No IEEE 1547 compliance checking |
| IEEE1547 | IEEE 1547-2003 standard |
| IEEE1547A | IEEE 1547a-2014 standard |

Sources: [generators/inverter.cpp:216-221]()

### Voltage and Frequency Trip Settings

The IEEE 1547 compliance feature includes configurable trip settings for voltage and frequency:

1. **Frequency Trip Settings**:
   - Over-frequency high/low cutout and disconnect time
   - Under-frequency high/low cutout and disconnect time

2. **Voltage Trip Settings**:
   - Under-voltage low/middle/high cutout and disconnect time
   - Over-voltage low/high cutout and disconnect time

Sources: [generators/inverter.cpp:224-243]()

### IEEE 1547 Trip Reasons

When an inverter trips due to IEEE 1547 compliance, the trip reason is recorded:

| Trip Reason | Description |
|-------------|-------------|
| NONE | No trip |
| OVER_FREQUENCY_HIGH | High over-frequency level trip (OF2) |
| OVER_FREQUENCY_LOW | Low over-frequency level trip (OF1) |
| UNDER_FREQUENCY_HIGH | High under-frequency level trip (UF2) |
| UNDER_FREQUENCY_LOW | Low under-frequency level trip (UF1) |
| UNDER_VOLTAGE_LOW | Lowest under-voltage level trip |
| UNDER_VOLTAGE_MID | Middle under-voltage level trip |
| UNDER_VOLTAGE_HIGH | High under-voltage level trip |
| OVER_VOLTAGE_LOW | Low over-voltage level trip |
| OVER_VOLTAGE_HIGH | High over-voltage level trip |

Sources: [generators/inverter.cpp:246-256]()

## Multipoint Efficiency Model

The inverter model includes a multipoint efficiency curve feature that can model the efficiency of the inverter more accurately than a simple constant efficiency value.

### Manufacturer Presets

The model includes efficiency curve presets for several manufacturers:

| Manufacturer | Description |
|--------------|-------------|
| NONE | No specific manufacturer (custom parameters) |
| FRONIUS | Fronius inverter efficiency curve |
| SMA | SMA inverter efficiency curve |
| XANTREX | Xantrex inverter efficiency curve |

Sources: [generators/inverter.cpp:266-270]()

### Efficiency Parameters

The multipoint efficiency model uses the following parameters:

| Parameter | Description |
|-----------|-------------|
| maximum_dc_power | Maximum DC power point for the efficiency curve |
| maximum_dc_voltage | Maximum DC voltage point for the efficiency curve |
| minimum_dc_power | Minimum DC power point for the efficiency curve |
| c_0, c_1, c_2, c_3 | Coefficients for the efficiency curve |

Sources: [generators/inverter.cpp:271-277]()

## Load Following Mode

The load following mode allows the inverter to adjust its output to follow a specific load profile.

### Load Following Parameters

| Parameter | Description |
|-----------|-------------|
| sense_object | Object the inverter is trying to mitigate the load on |
| max_charge_rate | Maximum rate the battery can be charged |
| max_discharge_rate | Maximum rate the battery can be discharged |
| charge_on_threshold | Power level at which charging should begin |
| charge_off_threshold | Power level at which charging should stop |
| discharge_on_threshold | Power level at which discharging should begin |
| discharge_off_threshold | Power level at which discharging should stop |
| charge_lockout_time | Lockout time after charging before another operation |
| discharge_lockout_time | Lockout time after discharging before another operation |

Sources: [generators/inverter.cpp:279-288]()

## Volt-VAR Control

The Volt-VAR control mode adjusts reactive power output based on grid voltage according to a configurable curve.

### Volt-VAR Parameters

| Parameter | Description |
|-----------|-------------|
| V_base | Base voltage on the grid side of the inverter |
| V1, Q1 | First point on the volt-var curve |
| V2, Q2 | Second point on the volt-var curve |
| V3, Q3 | Third point on the volt-var curve |
| V4, Q4 | Fourth point on the volt-var curve |
| volt_var_control_lockout | Lockout time between volt-var actions |

Sources: [generators/inverter.cpp:316-325]()

### Volt-VAR Curve

```mermaid
graph LR
    subgraph "Volt-VAR Curve"
        V1Q1["(V1,Q1)"]
        V2Q2["(V2,Q2)"]
        V3Q3["(V3,Q3)"]
        V4Q4["(V4,Q4)"]
    end
    
    V["Voltage (pu)"] --> Q["Reactive Power (pu)"]
    
    V1Q1 --> V2Q2 --> V3Q3 --> V4Q4
```

Sources: [generators/inverter.cpp:316-325]()

## Volt-Watt Control

The Volt-Watt control mode adjusts real power output based on grid voltage according to a configurable curve.

### Volt-Watt Parameters

| Parameter | Description |
|-----------|-------------|
| VW_V1 | Voltage at which power limiting begins |
| VW_V2 | Voltage at which power limiting ends |
| VW_P1 | Power limit at VW_V1 |
| VW_P2 | Power limit at VW_V2 |

Sources: [generators/inverter.cpp:332-335]()

### Volt-Watt Curve

```mermaid
graph LR
    subgraph "Volt-Watt Curve"
        V1P1["(VW_V1,VW_P1)"]
        V2P2["(VW_V2,VW_P2)"]
    end
    
    V["Voltage (pu)"] --> P["Real Power (pu)"]
    
    V1P1 --> V2P2
```

Sources: [generators/inverter.cpp:332-335]()

## Integration with Solar Panels

Inverters can be connected to solar panels to convert DC power from the panels to AC power for the grid.

### Solar-Inverter Connection

When a solar panel is connected to an inverter, the solar object maps to the inverter's DC input properties:

```mermaid
graph TD
    subgraph "Solar Panel"
        SOLAR_OUT["DC Output
        - V_Out
        - I_Out
        - P_Out"]
    end
    
    subgraph "Inverter"
        INV_IN["DC Input
        - V_In
        - I_In
        - P_In"]
        
        INV_OUT["AC Output
        - VA_Out
        - power_A/B/C"]
    end
    
    SOLAR_OUT --> INV_IN
    INV_IN --> INV_OUT
```

Sources: [generators/solar.cpp:649-680]()

### Efficiency Considerations

The overall efficiency of the solar-inverter system depends on:

1. **Solar Panel Efficiency**: Affected by temperature, insolation, and panel type
2. **Inverter Efficiency**: Either a constant value or a multipoint efficiency curve
3. **Derating Factors**: Soiling, manufacturing variations, etc.

Sources: [generators/solar.cpp:547-585](), [generators/inverter.cpp:266-277]()

## Integration with Batteries

Inverters can also be connected to batteries to enable energy storage and discharge.

### Battery-Inverter Connection

When a battery is connected to an inverter, the battery object maps to the inverter's DC input properties:

```mermaid
graph TD
    subgraph "Battery"
        BATT_OUT["DC Output
        - V_Out
        - I_Out
        - power_transferred"]
        
        SOC["State of Charge"]
    end
    
    subgraph "Inverter"
        INV_IN["DC Input
        - V_In
        - I_In
        - P_In"]
        
        INV_OUT["AC Output
        - VA_Out
        - power_A/B/C"]
        
        BATT_CTRL["Battery Control
        - b_soc
        - soc_reserve
        - bp_rated"]
    end
    
    BATT_OUT --> INV_IN
    SOC --> BATT_CTRL
    INV_IN --> INV_OUT
    BATT_CTRL --> INV_IN
```

Sources: [generators/battery.cpp:642-680](), [generators/inverter.cpp:120-122]()

### Battery Control Modes

When connected to a battery, the inverter can operate in several modes:

1. **CONSTANT_PQ**: Fixed power output until battery is depleted
2. **LOAD_FOLLOWING**: Adjusts output based on a monitored load
3. **GROUP_LOAD_FOLLOWING**: Coordinates with other inverters to follow a load

Sources: [generators/inverter.cpp:44-54](), [generators/inverter.cpp:279-288]()

## Deltamode Operation

Both inverter models support deltamode operation for dynamic simulations with sub-second time steps.

### Deltamode Functions

The inverter models implement several functions for deltamode operation:

1. **preupdate_inverter**: Prepares the inverter for deltamode simulation
2. **interupdate_inverter**: Updates the inverter state during deltamode simulation
3. **postupdate_inverter**: Finalizes the inverter state after deltamode simulation

Sources: [generators/inverter.cpp:20-23](), [generators/inverter_dyn.cpp:9-13]()

### Convergence Criteria

The inverter models use several convergence criteria to determine when to exit deltamode:

| Parameter | Description |
|-----------|-------------|
| inverter_convergence_criterion | Maximum change in error threshold |
| current_convergence | Convergence criterion for current changes |
| frequency_convergence_criterion | Maximum frequency update for grid-forming inverters |
| voltage_convergence_criterion | Maximum voltage update for grid-forming inverters |

Sources: [generators/inverter.cpp:72-73](), [generators/inverter_dyn.cpp:169-172]()

## Configuration Examples

### Basic Four-Quadrant Inverter

```
object inverter {
    name "inverter_1";
    phases "ABCN";
    inverter_type FOUR_QUADRANT;
    four_quadrant_control_mode CONSTANT_PQ;
    generator_mode SUPPLY_DRIVEN;
    generator_status ONLINE;
    rated_power 10000.0;
    inverter_efficiency 0.95;
    P_Out 8000.0;
    Q_Out 0.0;
}
```

### Grid-Following Inverter with Volt-VAR Control

```
object inverter {
    name "inverter_2";
    phases "ABCN";
    inverter_type FOUR_QUADRANT;
    four_quadrant_control_mode VOLT_VAR;
    generator_mode SUPPLY_DRIVEN;
    generator_status ONLINE;
    rated_power 10000.0;
    V_base 240.0;
    V1 0.92;
    Q1 1.0;
    V2 0.98;
    Q2 0.0;
    V3 1.02;
    Q3 0.0;
    V4 1.08;
    Q4 -1.0;
}
```

### Dynamic Grid-Forming Inverter

```
object inverter_dyn {
    name "inverter_3";
    phases "ABCN";
    control_mode GRID_FORMING;
    grid_forming_mode CONSTANT_DC_BUS;
    rated_power 50000.0;
    rated_DC_Voltage 600.0;
    Vset 1.0;
    fset 60.0;
    P_f_droop 0.05;
    Q_V_droop 0.05;
    Imax 1.2;
}
```

### Solar-Connected Inverter

```
object solar {
    name "solar_panel";
    phases "ABCN";
    rated_power 10000.0;
    efficiency 0.15;
}

object inverter {
    name "solar_inverter";
    phases "ABCN";
    parent "solar_panel";
    inverter_type FOUR_QUADRANT;
    four_quadrant_control_mode CONSTANT_PF;
    generator_mode SUPPLY_DRIVEN;
    generator_status ONLINE;
    rated_power 10000.0;
    power_factor 1.0;
}
```

Sources: [generators/inverter.cpp:36-54](), [generators/inverter.cpp:316-325](), [generators/inverter_dyn.cpp:20-31](), [generators/solar.cpp:1-40]()

## Summary

GridLAB-D provides two inverter models with different capabilities:

1. **Basic Inverter (`inverter`)**: Supports various control modes including constant power, constant power factor, volt-var, and volt-watt control.

2. **Dynamic Inverter (`inverter_dyn`)**: Provides advanced grid-forming and grid-following capabilities for dynamic simulations.

Both models can be connected to DC sources such as solar panels and batteries, and both support IEEE 1547 compliance checking. The choice between the two models depends on the specific requirements of the simulation, with the dynamic inverter model being more suitable for detailed studies of grid dynamics and stability.

---

# Page: Synchronization Control

# Synchronization Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generators/Makefile.mk](generators/Makefile.mk)
- [generators/sync_ctrl.cpp](generators/sync_ctrl.cpp)
- [generators/sync_ctrl.h](generators/sync_ctrl.h)
- [powerflow/Makefile.mk](powerflow/Makefile.mk)
- [powerflow/series_compensator.cpp](powerflow/series_compensator.cpp)
- [powerflow/series_compensator.h](powerflow/series_compensator.h)
- [powerflow/sync_check.cpp](powerflow/sync_check.cpp)
- [powerflow/sync_check.h](powerflow/sync_check.h)
- [powerflow/vfd.cpp](powerflow/vfd.cpp)
- [powerflow/vfd.h](powerflow/vfd.h)

</details>



## Purpose and Scope

This document describes the synchronization control functionality in GridLAB-D, which enables controlled connection of distributed generation units to the grid. The synchronization control system ensures that voltage and frequency differences between a generator and the grid are within acceptable tolerances before closing a switch to connect them. This functionality is critical for safely integrating distributed energy resources into the power system.

This page focuses on the `sync_ctrl` class in the generators module, which works in conjunction with the `sync_check` class in the powerflow module. For information about the synchronization check mechanism itself, see [Synchronization Check](#2.3).

Sources: [generators/sync_ctrl.h:1-15](), [generators/sync_ctrl.cpp:1-7]()

## System Overview

The synchronization control system consists of two main components:

1. **Synchronization Check (`sync_check`)**: Monitors voltage and frequency differences between two sides of a switch
2. **Synchronization Control (`sync_ctrl`)**: Controls a generation unit to adjust its output to match grid conditions

Together, these components form a closed-loop control system that enables safe connection of distributed generators to the grid.

```mermaid
graph TD
    subgraph "Synchronization System"
        SC["sync_check"]
        SCT["sync_ctrl"]
        SW["switch_object"]
        CGU["controlled_generation_unit<br>(diesel_dg/inverter_dyn)"]
    end

    SC -- "monitors" --> SW
    SCT -- "arms/disarms" --> SC
    SCT -- "controls" --> CGU
    SC -- "provides metrics" --> SCT
    SW -- "parent of" --> SC
    
    subgraph "Grid Side"
        GN["Grid Node"]
    end
    
    subgraph "Generator Side"
        GEN["Generator Node"]
    end
    
    SW -- "connects" --> GN
    SW -- "connects" --> GEN
    CGU -- "connected to" --> GEN
```

Sources: [generators/sync_ctrl.h:42-45](), [powerflow/sync_check.cpp:1-7]()

## Operating Modes

The synchronization control operates in two distinct modes:

1. **Mode A**: Active control mode where the controller adjusts generator parameters to match grid conditions
2. **Mode B**: Monitoring mode where the controller verifies conditions remain within tolerance

```mermaid
stateDiagram-v2
    [*] --> "MODE_A"
    "MODE_A" --> "MODE_B": "Metrics satisfied for controlling_period"
    "MODE_B" --> "MODE_A": "Metrics violated OR monitoring_period elapsed"
    "MODE_B" --> "DISARMED": "Switch closed"
    "MODE_A" --> "DISARMED": "Switch closed"
    "DISARMED" --> [*]
```

Sources: [generators/sync_ctrl.cpp:144-185](), [generators/sync_ctrl.h:136-140]()

## Key Components

### Synchronization Control Class

The `sync_ctrl` class is the main controller that adjusts generator parameters to achieve synchronization.

```mermaid
classDiagram
    class sync_ctrl {
        +bool sct_armed_flag
        +OBJECT* sync_check_object
        +OBJECT* controlled_generation_unit
        +double frequency_tolerance_ub_hz
        +double frequency_tolerance_lb_hz
        +double voltage_magnitude_tolerance_pu
        +double controlling_period
        +double monitoring_period
        +double pi_freq_kp
        +double pi_freq_ki
        +double pi_volt_mag_kp
        +double pi_volt_mag_ki
        +SCT_MODE_ENUM mode_status
        +create()
        +init()
        +inter_deltaupdate_sync_ctrl()
        -cgu_ctrl()
        -mode_transition()
        -sct_metrics_check_mode_A()
        -sct_metrics_check_mode_B()
    }
```

Sources: [generators/sync_ctrl.h:15-206](), [generators/sync_ctrl.cpp:28-82]()

### PI Controller

The synchronization control uses PI (Proportional-Integral) controllers to adjust the generator's voltage and frequency settings.

```mermaid
classDiagram
    class pid_ctrl {
        -double kp
        -double ki
        -double kd
        -double dt
        -double cv_max
        -double cv_min
        -double cv_init
        -double pre_ev
        -double integral
        +pid_ctrl(kp, ki, kd, dt, cv_max, cv_min, cv_init)
        +set_cv_init()
        +step_update()
    }
```

Sources: [generators/sync_ctrl.h:211-245]()

## Control Flow

### Initialization

1. The `sync_ctrl` object is created and initialized
2. It maps to a `sync_check` object and a controlled generation unit (either `diesel_dg` or `inverter_dyn`)
3. PI controllers are initialized for voltage and frequency control
4. The controller starts in Mode A (active control)

Sources: [generators/sync_ctrl.cpp:90-109](), [generators/sync_ctrl.cpp:474-937]()

### Deltamode Operation

The synchronization control operates in GridLAB-D's deltamode for sub-second precision. The main control loop is executed in the `inter_deltaupdate_sync_ctrl` function:

```mermaid
flowchart TD
    A["inter_deltaupdate_sync_ctrl()"] --> B{"Is controller armed?"}
    B -->|"No"| Z["Return SM_EVENT"]
    B -->|"Yes"| C["Update measurements"]
    C --> D{"Is switch closed?"}
    D -->|"Yes"| E["Disarm controller<br>Reset after disarmed"]
    D -->|"No"| F{"Current mode?"}
    F -->|"MODE_A"| G["Check metrics for Mode A"]
    F -->|"MODE_B"| L["Check metrics for Mode B"]
    G -->|"Metrics satisfied"| H["Transition to MODE_B"]
    G -->|"Metrics not satisfied"| I["Disarm sync_check<br>Run PI controllers"]
    L -->|"Metrics satisfied"| M["Arm sync_check<br>Increment timer"]
    L -->|"Metrics not satisfied"| O["Transition to MODE_A"]
    M --> N{"Timer >= monitoring_period?"}
    N -->|"Yes"| O
    N -->|"No"| Z
    H --> Z
    I --> Z
    O --> Z
    E --> Z
```

Sources: [generators/sync_ctrl.cpp:130-189]()

### Metrics Checking

The controller continuously checks if voltage and frequency differences are within tolerance:

1. **Frequency Difference**: Must be between lower and upper bounds
2. **Voltage Magnitude Difference**: Must be within tolerance for all phases

```
bool sync_ctrl::sct_metrics_check_mode_A(unsigned long dt)
{
    bool freq_diff_flag = ((sck_freq_diff_hz - sct_freq_tol_lb_hz) * (sck_freq_diff_hz - sct_freq_tol_ub_hz) <= 0);
    if (freq_diff_flag &&
        (abs(sck_volt_A_mag_diff_pu) <= sct_volt_mag_tol_pu) &&
        (abs(sck_volt_B_mag_diff_pu) <= sct_volt_mag_tol_pu) &&
        (abs(sck_volt_C_mag_diff_pu) <= sct_volt_mag_tol_pu))
    {
        double dt_dm_sec = (double)dt / (double)DT_SECOND;
        timer_mode_A_sec += dt_dm_sec;
    }
    else
    {
        timer_mode_A_sec = 0;
    }

    if (timer_mode_A_sec >= pp_t_ctrl_sec)
    {
        return true;
    }
    else
    {
        return false;
    }
}
```

Sources: [generators/sync_ctrl.cpp:206-231](), [generators/sync_ctrl.cpp:233-243]()

### Generator Control

The controller adjusts the generator's voltage and frequency settings using PI controllers:

```mermaid
flowchart TD
    A["cgu_ctrl()"] --> B{"Generator type?"}
    B -->|"DG or INV"| C["Initialize controllers if first run"]
    C --> D["Calculate frequency error"]
    D --> E["Run PI controller for frequency"]
    E --> F["Apply frequency control variable"]
    F --> G["Calculate voltage magnitude error"]
    G --> H["Run PI controller for voltage"]
    H --> I["Apply voltage control variable"]
    B -->|"Unknown"| J["Throw error"]
```

Sources: [generators/sync_ctrl.cpp:267-327]()

## Configuration Parameters

The following table lists the key configuration parameters for the synchronization control:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `armed` | Flag to arm the synchronization control functionality | `false` |
| `sync_check_object` | Reference to the sync_check object | Required |
| `controlled_generation_unit` | Reference to the generator to control | Required |
| `frequency_tolerance_ub_hz` | Upper bound tolerance for frequency difference | 1.1% of nominal |
| `frequency_tolerance_lb_hz` | Lower bound tolerance for frequency difference | 0.2% of nominal |
| `voltage_magnitude_tolerance_pu` | Tolerance for voltage magnitude difference | 0.01 pu |
| `controlling_period` | Period when metrics must be satisfied in Mode A | 1 second |
| `monitoring_period` | Maximum monitoring period in Mode B | 10 seconds |
| `pi_freq_kp` | Proportional gain for frequency controller | 1 |
| `pi_freq_ki` | Integral gain for frequency controller | 0.1 |
| `pi_volt_mag_kp` | Proportional gain for voltage controller | 1 |
| `pi_volt_mag_ki` | Integral gain for voltage controller | 0.1 |

Sources: [generators/sync_ctrl.cpp:40-77](), [generators/sync_ctrl.cpp:616-647]()

## Integration with Synchronization Check

The `sync_ctrl` object works closely with a `sync_check` object:

1. It reads metrics (frequency and voltage differences) from the `sync_check` object
2. It arms or disarms the `sync_check` object based on the current mode
3. When the `sync_check` object closes the switch, the `sync_ctrl` object disarms itself

```mermaid
sequenceDiagram
    participant SC as sync_ctrl
    participant SCK as sync_check
    participant SW as switch_object
    participant CGU as controlled_generation_unit
    
    SC->>SCK: Read frequency and voltage differences
    SC->>CGU: Adjust voltage and frequency settings
    
    loop Until synchronized
        SC->>SCK: Read metrics
        alt Metrics satisfied for controlling_period
            SC->>SC: Transition to Mode B
            SC->>SCK: Arm sync_check
        else Metrics not satisfied
            SC->>CGU: Continue adjusting settings
        end
    end
    
    SCK->>SW: Close switch when conditions met
    SW->>SC: Notify switch closed
    SC->>SC: Disarm
```

Sources: [generators/sync_ctrl.cpp:191-204](), [generators/sync_ctrl.cpp:245-265]()

## Error Handling and Safety Features

The synchronization control includes several safety features:

1. **Parameter Validation**: Checks that all parameters are within valid ranges during initialization
2. **Mode Transition Validation**: Prevents invalid mode transitions
3. **Controller Reset**: Resets controllers when transitioning between modes or when disarmed
4. **Switch Status Monitoring**: Automatically disarms when the switch closes

Sources: [generators/sync_ctrl.cpp:670-782](), [generators/sync_ctrl.cpp:336-355]()

## Example Usage

To use the synchronization control in a GridLAB-D model:

```
object sync_check {
    name sync_check_1;
    parent switch_1;
    frequency_tolerance 0.1;
    voltage_tolerance_pu 0.02;
    metrics_period 1.0;
}

object sync_ctrl {
    name sync_ctrl_1;
    sync_check_object sync_check_1;
    controlled_generation_unit diesel_gen_1;
    frequency_tolerance_ub_hz 0.1;
    frequency_tolerance_lb_hz 0.05;
    voltage_magnitude_tolerance_pu 0.02;
    controlling_period 2.0;
    monitoring_period 15.0;
    armed true;
}
```

Sources: [generators/sync_ctrl.cpp:40-77]()

## Limitations and Considerations

1. **Generator Types**: Currently supports only `diesel_dg` and `inverter_dyn` objects as controlled generation units
2. **Deltamode Required**: Operates only in GridLAB-D's deltamode for sub-second precision
3. **Three-Phase Operation**: Designed primarily for three-phase systems
4. **PI Controller Tuning**: May require tuning of PI controller parameters for specific applications

Sources: [generators/sync_ctrl.cpp:712-722](), [generators/sync_ctrl.cpp:783-823]()

---

# Page: Market Module

# Market Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/auction.cpp](market/auction.cpp)
- [market/auction.h](market/auction.h)
- [market/bid.cpp](market/bid.cpp)
- [market/bid.h](market/bid.h)
- [market/controller.cpp](market/controller.cpp)
- [market/controller.h](market/controller.h)
- [market/controller2.cpp](market/controller2.cpp)
- [market/controller2.h](market/controller2.h)
- [market/double_controller.cpp](market/double_controller.cpp)
- [market/double_controller.h](market/double_controller.h)
- [market/generator_controller.cpp](market/generator_controller.cpp)
- [market/generator_controller.h](market/generator_controller.h)
- [market/market.h](market/market.h)
- [market/passive_controller.cpp](market/passive_controller.cpp)
- [market/passive_controller.h](market/passive_controller.h)
- [market/stub_bidder.cpp](market/stub_bidder.cpp)
- [market/stub_bidder.h](market/stub_bidder.h)
- [market/stubauction.cpp](market/stubauction.cpp)
- [market/stubauction.h](market/stubauction.h)

</details>



The Market Module in GridLAB-D provides a framework for implementing transactive energy systems through market-based mechanisms. It enables the simulation of energy markets where various entities (such as generators, loads, and controllers) can participate by submitting bids to buy or sell energy. This module is essential for studying price-responsive demand, distributed energy resource integration, and market-based grid operations.

## Overview

The Market Module consists of several key components that work together to simulate market operations:

1. **Auction** - The core market clearing mechanism that collects bids, determines clearing prices, and manages market periods
2. **Controllers** - Entities that respond to price signals and submit bids to the market
3. **Bidding System** - Infrastructure for submitting and processing bids

```mermaid
graph TD
    subgraph "Market Module Components"
        A["Auction"] --> |"clears market"| B["Bid Collection"]
        B --> |"processes"| C["Bid Curves"]
        D["Controllers"] --> |"submit bids"| B
        E["Stub Auction"] --> |"simplified version of"| A
        F["Bidding System"] --> |"supports"| D
        F --> |"enables"| B
    end
```

Sources: [market/auction.h:54-178](), [market/controller.h:17-272](), [market/bid.h:12-54]()

## Auction Class

The `auction` class is the central component of the Market Module. It implements a market clearing mechanism that collects bids from buyers and sellers, constructs supply and demand curves, and determines the market clearing price and quantity.

### Key Properties

| Property | Description |
|----------|-------------|
| `unit` | Unit of quantity for the market (e.g., kW, kWh) |
| `period` | Time interval between market clearings (seconds) |
| `latency` | Delay after clearing before unit commitment (seconds) |
| `market_id` | Unique identifier for each market clearing |
| `pricecap` | Maximum price allowed in the market |
| `clearing_price` | The current market clearing price |
| `clearing_quantity` | The current market clearing quantity |
| `clearing_type` | The type of clearing (marginal seller, marginal buyer, etc.) |

Sources: [market/auction.h:85-153](), [market/auction.cpp:85-153]()

### Market Clearing Process

The auction class implements a market clearing process that occurs at regular intervals defined by the `period` property. The process involves:

1. Collecting bids from buyers and sellers
2. Constructing supply and demand curves
3. Finding the intersection of these curves to determine the clearing price and quantity
4. Communicating results to market participants

```mermaid
sequenceDiagram
    participant A as "Auction"
    participant C as "Controllers"
    participant B as "Bid Collection"
    
    A->>A: Initialize market period
    C->>B: Submit bids
    B->>A: Collect bids
    A->>A: Sort bids
    A->>A: Construct curves
    A->>A: Find clearing point
    A->>A: Update market state
    A->>C: Publish clearing results
```

Sources: [market/auction.cpp:866-1100](), [market/auction.cpp:750-800]()

### Bid Curves

The auction constructs supply and demand curves from the submitted bids. The supply curve represents sell bids sorted by increasing price, while the demand curve represents buy bids sorted by decreasing price.

```mermaid
graph LR
    subgraph "Bid Curve Construction"
        A["Collect Bids"] --> B["Sort Bids"]
        B --> C["Create Supply Curve"]
        B --> D["Create Demand Curve"]
        C --> E["Find Intersection"]
        D --> E
        E --> F["Determine Clearing Price/Quantity"]
    end
```

Sources: [market/auction.cpp:866-900](), [market/curve.cpp]()

## Controller Classes

The Market Module includes several controller classes that enable devices to participate in markets by submitting bids based on their operating conditions and constraints.

### Controller Types

| Controller Type | Description |
|-----------------|-------------|
| `controller` | Basic controller that responds to price signals |
| `passive_controller` | Controller that responds to price without bidding |
| `double_controller` | Controller for devices with both heating and cooling modes |
| `generator_controller` | Controller for generators with bidding capabilities |

Sources: [market/controller.h:17-272](), [market/passive_controller.h:17-233](), [market/double_controller.h:17-126](), [market/generator_controller.h:14-146]()

### Controller Operation

Controllers operate by:
1. Monitoring device state (e.g., temperature, power output)
2. Calculating bid prices and quantities based on device constraints
3. Submitting bids to the market
4. Adjusting device operation based on market clearing results

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> Monitor: "Read device state"
    Monitor --> CalculateBid: "Determine bid parameters"
    CalculateBid --> SubmitBid: "Send bid to market"
    SubmitBid --> WaitForClearing: "Wait for market to clear"
    WaitForClearing --> AdjustOperation: "Receive clearing results"
    AdjustOperation --> Monitor: "Update device state"
```

Sources: [market/controller.cpp:252-450](), [market/passive_controller.cpp:290-410]()

## Bidding System

The bidding system provides the infrastructure for submitting and processing bids in the market.

### Bid Structure

A bid in the Market Module consists of:

| Field | Description |
|-------|-------------|
| `from` | Object from which the bid was received |
| `bid_id` | Unique identifier for the bid |
| `quantity` | Bid quantity (negative for sell, positive for buy) |
| `price` | Bid price |
| `state` | State of the bidder (unknown, off, on) |

Sources: [market/bid.h:12-20](), [market/bid.cpp:3-14]()

### Bid Submission Process

```mermaid
flowchart TD
    A["Controller"] -->|"submit_bid_state()"| B["Bid Submission"]
    B -->|"validate bid"| C["Auction"]
    C -->|"add to bid collection"| D["Bid Storage"]
    D -->|"wait for clearing"| E["Market Clearing"]
    E -->|"determine if bid accepted"| F["Bid Results"]
    F -->|"notify controller"| A
```

Sources: [market/bid.cpp:15-65](), [market/auction.cpp:159-200]()

## Market Clearing Types

The Market Module supports several types of market clearing:

| Clearing Type | Description |
|---------------|-------------|
| `CT_SELLER` | Clearing at the marginal seller's price |
| `CT_BUYER` | Clearing at the marginal buyer's price |
| `CT_PRICE` | Clearing at a specific price point |
| `CT_EXACT` | Exact match between supply and demand |
| `CT_FAILURE` | Market failed to clear |

Sources: [market/market.h:30-37](), [market/auction.cpp:830-865]()

## Integration with Other Modules

The Market Module integrates with other GridLAB-D modules to enable comprehensive transactive energy simulations:

```mermaid
graph TD
    subgraph "Market Module"
        A["Auction"]
        C["Controllers"]
    end
    
    subgraph "Powerflow Module"
        D["Nodes/Loads"]
        E["Generators"]
    end
    
    subgraph "Residential Module"
        F["Houses"]
        G["HVAC Systems"]
        H["Water Heaters"]
    end
    
    A <-->|"price signals"| C
    C <-->|"control signals"| D
    C <-->|"control signals"| E
    C <-->|"control signals"| F
    C <-->|"control signals"| G
    C <-->|"control signals"| H
```

Sources: [market/controller.cpp:324-350](), [market/generator_controller.cpp:73-110]()

## Special Market Modes

The Market Module supports several special operating modes:

| Mode | Description |
|------|-------------|
| `MD_NONE` | Standard market operation |
| `MD_SELLERS` | Market with only sellers |
| `MD_BUYERS` | Market with only buyers |
| `MD_FIXED_BUYER` | Market with a fixed buyer quantity |
| `MD_FIXED_SELLER` | Market with a fixed seller quantity |

Sources: [market/market.h:17-23](), [market/auction.cpp:94-97]()

## Stub Auction

The `stubauction` class provides a simplified version of the auction mechanism for testing and development purposes. It implements basic market clearing functionality without the full complexity of the `auction` class.

Sources: [market/stubauction.h:17-61](), [market/stubauction.cpp:25-57]()

## Example Usage

To create a market in a GridLAB-D model, you would define an auction object and controllers that interact with it:

```
// Define an auction
object auction {
    name "day_ahead_market";
    unit "kWh";
    period 3600;  // 1-hour market
    latency 300;  // 5-minute delay
    pricecap 100.0;
}

// Define a controller
object controller {
    name "hvac_controller";
    market "day_ahead_market";
    bid_mode ON;
    control_mode RAMP;
    range_low -5;
    range_high 5;
    ramp_low -0.5;
    ramp_high 0.5;
    target "air_temperature";
    setpoint "cooling_setpoint";
    demand "cooling_demand";
    load "hvac_load";
    total "total_load";
}
```

## Market Statistics

The Market Module includes functionality for calculating and tracking market statistics, such as average prices and standard deviations over various time periods (24 hours, 72 hours, 168 hours).

Sources: [market/auction.cpp:456-530](), [market/auction.cpp:532-624]()

## Data Collection

The Market Module can record transaction and curve data to log files for analysis:

| Log Type | Description |
|----------|-------------|
| `transaction_log_file` | Records all market transactions |
| `curve_log_file` | Records supply and demand curves |

Sources: [market/auction.cpp:261-290](), [market/auction.cpp:807-864]()

## Conclusion

The Market Module provides a flexible framework for simulating transactive energy systems in GridLAB-D. By implementing auction mechanisms, controller logic, and bidding infrastructure, it enables the study of market-based approaches to grid management and optimization.

---

# Page: Auction Mechanism

# Auction Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/auction.cpp](market/auction.cpp)
- [market/auction.h](market/auction.h)
- [market/bid.cpp](market/bid.cpp)
- [market/bid.h](market/bid.h)
- [market/controller.cpp](market/controller.cpp)
- [market/controller.h](market/controller.h)
- [market/controller2.cpp](market/controller2.cpp)
- [market/controller2.h](market/controller2.h)
- [market/double_controller.cpp](market/double_controller.cpp)
- [market/double_controller.h](market/double_controller.h)
- [market/generator_controller.cpp](market/generator_controller.cpp)
- [market/generator_controller.h](market/generator_controller.h)
- [market/market.h](market/market.h)
- [market/passive_controller.cpp](market/passive_controller.cpp)
- [market/passive_controller.h](market/passive_controller.h)
- [market/stub_bidder.cpp](market/stub_bidder.cpp)
- [market/stub_bidder.h](market/stub_bidder.h)
- [market/stubauction.cpp](market/stubauction.cpp)
- [market/stubauction.h](market/stubauction.h)

</details>



The auction mechanism in GridLAB-D provides a market-based framework for transactive energy systems. It enables the simulation of price-based coordination between power system components through a bidding and clearing process. This document describes the core auction mechanism, its components, and how it facilitates market-based interactions between various GridLAB-D objects.

For information about market controllers that respond to auction signals, see [Controllers](#5.2).

## Overview of the Auction Mechanism

The auction mechanism implements a double-auction market where both buyers and sellers submit bids. The market clears at regular intervals, determining a clearing price and quantity based on the intersection of supply and demand curves. This clearing process establishes a uniform price for all transactions in that market period.

```mermaid
flowchart TD
    subgraph "Auction Mechanism"
        A["auction"] --> |"clears at"| CP["clearing_price"]
        A --> |"determines"| CQ["clearing_quantity"]
        A --> |"processes"| B["bids"]
        B --> |"from"| S["sellers"]
        B --> |"from"| BU["buyers"]
        A --> |"generates"| SC["supply curve"]
        A --> |"generates"| DC["demand curve"]
        SC --> |"intersects with"| DC
        SC --> |"determines"| CP
        DC --> |"determines"| CP
    end
```

Sources: [market/auction.h:55-178](), [market/auction.cpp:7-178]()

## Key Components

### Auction Class

The `auction` class is the central component of the market mechanism. It manages the bidding process, constructs supply and demand curves, and determines market clearing conditions.

```mermaid
classDiagram
    class auction {
        +submit(from, quantity, price, key, state, rebid, mkt_id)
        +clear_market()
        +nextclear()
        +presync()
        +postsync()
        -curve asks
        -curve offers
        -MARKETFRAME current_frame
        -MARKETFRAME next_frame
        -MARKETFRAME past_frame
        -int64 market_id
        -double period
        -double latency
        -TIMESTAMP clearat
    }
```

Sources: [market/auction.h:55-178](), [market/auction.cpp:75-204]()

### Market Frames

The auction mechanism uses a series of market frames to track market state across different time periods. Each frame contains information about clearing prices, quantities, and other market statistics.

```mermaid
classDiagram
    class MARKETFRAME {
        +int64 market_id
        +TIMESTAMP start_time
        +TIMESTAMP end_time
        +enumeration clearing_type
        +double clearing_price
        +double clearing_quantity
        +double marginal_quantity
        +double total_marginal_quantity
        +double marginal_frac
        +double seller_total_quantity
        +double buyer_total_quantity
        +double seller_min_price
        +MARKETFRAME* next
        +double* statistics
    }
```

Sources: [market/auction.h:20-47]()

### Bid Structure

Bids in the auction mechanism contain information about the bidder, quantity, price, and state. The state can indicate whether a device is currently ON, OFF, or in an UNKNOWN state.

```mermaid
classDiagram
    class BID {
        +char* from
        +KEY bid_id
        +double quantity
        +double price
        +BIDDERSTATE state
    }
    
    class BIDDERSTATE {
        <<enumeration>>
        BS_UNKNOWN
        BS_OFF
        BS_ON
    }
```

Sources: [market/bid.h:12-19](), [market/market.h:11-15]()

## Auction Process

### Bid Submission

Controllers and other objects submit bids to the auction using the `submit()` method. Bids include a quantity (positive for buying, negative for selling), a price, and optionally a state (ON, OFF, or UNKNOWN).

```mermaid
sequenceDiagram
    participant C as Controller
    participant A as Auction
    
    C->>A: submit(from, quantity, price, key, state, rebid, mkt_id)
    A->>A: store bid in appropriate curve
    A-->>C: return success/failure
```

Sources: [market/auction.cpp:159-162](), [market/bid.cpp:3-14](), [market/bid.cpp:15-65]()

### Market Clearing

The auction clears at regular intervals defined by the `period` property. The clearing process involves:

1. Sorting bids to construct supply and demand curves
2. Finding the intersection of these curves
3. Determining the clearing price and quantity
4. Recording the results in the appropriate market frame

```mermaid
flowchart TD
    subgraph "Market Clearing Process"
        A["clear_market()"] --> B["Sort bids"]
        B --> C["Construct supply/demand curves"]
        C --> D["Find intersection point"]
        D --> E["Determine clearing price/quantity"]
        E --> F["Record results in market frame"]
        F --> G["Update statistics"]
    end
```

Sources: [market/auction.cpp:866-1100]()

### Latency Handling

The auction mechanism supports a latency period between market clearing and when the results take effect. This is managed through a queue of market frames.

```mermaid
flowchart LR
    subgraph "Latency Handling"
        A["Market clears"] --> B["Push results to frame queue"]
        B --> C["Wait for latency period"]
        C --> D["Pop frame from queue"]
        D --> E["Apply market results"]
    end
```

Sources: [market/auction.cpp:626-748]()

## Data Structures

### Supply and Demand Curves

The auction uses two curve objects to represent the supply and demand curves:
- `offers`: Contains all sell bids, sorted by price (ascending)
- `asks`: Contains all buy bids, sorted by price (descending)

These curves are used to determine the market clearing price and quantity.

| Curve Type | Bid Direction | Price Sorting | Represented By |
|------------|---------------|---------------|----------------|
| Supply     | Sell (negative quantity) | Ascending | offers |
| Demand     | Buy (positive quantity) | Descending | asks |

Sources: [market/auction.h:79-80](), [market/auction.cpp:866-900]()

### Market Statistics

The auction can calculate and store various statistics about market performance, such as mean prices and standard deviations over different time periods.

```mermaid
classDiagram
    class STATISTIC {
        +char32 statname
        +STATMODE stat_mode
        +STATTYPE stat_type
        +TIMESTAMP interval
        +double value
        +PROPERTY* prop
        +STATISTIC* next
    }
    
    class STATMODE {
        <<enumeration>>
        ST_CURR
        ST_NEXT
        ST_PAST
    }
    
    class STATTYPE {
        <<enumeration>>
        SY_NONE
        SY_MEAN
        SY_STDEV
    }
```

Sources: [market/auction.h:20-28](), [market/auction.cpp:456-530](), [market/auction.cpp:532-624]()

## Clearing Types

The auction can clear in several different ways, depending on the structure of the bids:

| Clearing Type | Description |
|---------------|-------------|
| CT_SELLER | Marginal seller sets the price |
| CT_BUYER | Marginal buyer sets the price |
| CT_PRICE | Price point between marginal buyer and seller |
| CT_EXACT | Exact intersection of supply and demand |
| CT_FAILURE | Market failed to clear |
| CT_NULL | No clearing occurred |

Sources: [market/auction.h:30-37](), [market/auction.cpp:118-146]()

## Special Modes

The auction supports several special operating modes:

```mermaid
flowchart TD
    subgraph "Special Modes"
        A["special_mode"] --> B["MD_NONE"]
        A --> C["MD_SELLERS"]
        A --> D["MD_BUYERS"]
        A --> E["MD_FIXED_BUYER"]
        A --> F["MD_FIXED_SELLER"]
    end
```

| Mode | Description |
|------|-------------|
| MD_NONE | Normal double auction with both buyers and sellers |
| MD_SELLERS | Only seller bids are considered (demand is fixed) |
| MD_BUYERS | Only buyer bids are considered (supply is fixed) |
| MD_FIXED_BUYER | Fixed buyer with specified quantity |
| MD_FIXED_SELLER | Fixed seller with specified quantity |

Sources: [market/market.h:17-23](), [market/auction.cpp:94-97](), [market/auction.cpp:866-1100]()

## Integration with Controllers

The auction mechanism is designed to work with various controller objects that submit bids based on their internal logic. Controllers can be attached to devices like thermostats, water heaters, or generators, allowing them to participate in the market.

```mermaid
flowchart TD
    subgraph "Market Integration"
        A["auction"] <--> |"submit_bid_state()"| C1["controller"]
        A <--> |"submit_bid_state()"| C2["passive_controller"]
        A <--> |"submit_bid_state()"| C3["double_controller"]
        A <--> |"submit_bid_state()"| C4["generator_controller"]
        
        C1 --> |"controls"| D1["house/appliance"]
        C2 --> |"controls"| D2["responsive load"]
        C3 --> |"controls"| D3["dual-setpoint device"]
        C4 --> |"controls"| D4["generator"]
    end
```

Sources: [market/controller.cpp:197-199](), [market/passive_controller.cpp:191-192](), [market/double_controller.cpp:218-222](), [market/generator_controller.cpp:61-62]()

## Key Methods

### submit()

The `submit()` method is used to submit bids to the auction. It takes parameters for the bidder name, quantity, price, bid ID, state, whether it's a rebid, and the market ID.

```
int auction::submit(char *from, double quantity, double real_price, KEY key, BIDDERSTATE state, bool rebid, int64 mkt_id)
```

Sources: [market/auction.cpp:159-162]()

### clear_market()

The `clear_market()` method is called at regular intervals to clear the market. It sorts the bids, constructs the supply and demand curves, finds the intersection, and determines the clearing price and quantity.

```
void auction::clear_market(void)
```

Sources: [market/auction.cpp:866-1100]()

### nextclear()

The `nextclear()` method calculates the next time the market should clear based on the current time and the market period.

```
TIMESTAMP auction::nextclear() const
```

Sources: [market/auction.cpp:184-187]()

## Configuration Parameters

The auction object has several key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| unit | Unit of quantity | "" |
| period | Interval between market clearings (seconds) | 300 |
| latency | Delay between clearing and delivery (seconds) | 0 |
| price_cap | Maximum allowed price magnitude | 9999.0 |
| special_mode | Operating mode (NONE, SELLERS_ONLY, etc.) | NONE |
| fixed_price | Fixed price for special modes | 0.0 |
| fixed_quantity | Fixed quantity for special modes | 0.0 |
| init_price | Initial price | 0.0 |
| init_stdev | Initial standard deviation | 0.0 |

Sources: [market/auction.cpp:85-111](), [market/auction.cpp:292-304]()

## Market Frames and Time Periods

The auction mechanism maintains three main market frames:

```mermaid
flowchart LR
    subgraph "Market Frames"
        A["past_frame"] --> B["current_frame"]
        B --> C["next_frame"]
    end
```

| Frame | Description |
|-------|-------------|
| past_frame | Results from the previous market period |
| current_frame | Results for the current market period |
| next_frame | Anticipated results for the next market period |

Sources: [market/auction.h:130-134](), [market/auction.cpp:114-171]()

## Example Usage

A typical usage of the auction mechanism involves:

1. Creating an auction object with appropriate parameters
2. Controllers submitting bids to the auction
3. The auction clearing at regular intervals
4. Controllers responding to the clearing price

```mermaid
sequenceDiagram
    participant A as Auction
    participant C1 as Controller 1
    participant C2 as Controller 2
    
    A->>A: Initialize with period, latency
    loop Every market period
        C1->>A: submit_bid(quantity1, price1)
        C2->>A: submit_bid(quantity2, price2)
        A->>A: clear_market()
        A-->>C1: clearing_price
        A-->>C2: clearing_price
        C1->>C1: Adjust setpoint based on price
        C2->>C2: Adjust setpoint based on price
    end
```

Sources: [market/auction.cpp:752-806](), [market/controller.cpp:415-469]()

## Conclusion

The auction mechanism in GridLAB-D provides a flexible framework for implementing transactive energy systems. By enabling price-based coordination between power system components, it allows for the simulation of market-based approaches to grid management. The mechanism supports various bidding strategies, clearing methods, and special operating modes, making it adaptable to a wide range of market designs.

---

# Page: Controllers

# Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/auction.cpp](market/auction.cpp)
- [market/auction.h](market/auction.h)
- [market/bid.cpp](market/bid.cpp)
- [market/bid.h](market/bid.h)
- [market/controller.cpp](market/controller.cpp)
- [market/controller.h](market/controller.h)
- [market/controller2.cpp](market/controller2.cpp)
- [market/controller2.h](market/controller2.h)
- [market/double_controller.cpp](market/double_controller.cpp)
- [market/double_controller.h](market/double_controller.h)
- [market/generator_controller.cpp](market/generator_controller.cpp)
- [market/generator_controller.h](market/generator_controller.h)
- [market/market.h](market/market.h)
- [market/passive_controller.cpp](market/passive_controller.cpp)
- [market/passive_controller.h](market/passive_controller.h)
- [market/stub_bidder.cpp](market/stub_bidder.cpp)
- [market/stub_bidder.h](market/stub_bidder.h)
- [market/stubauction.cpp](market/stubauction.cpp)
- [market/stubauction.h](market/stubauction.h)

</details>



This document describes the controller classes in the GridLAB-D market module, which are responsible for responding to market price signals and managing device behavior based on market conditions. Controllers act as intermediaries between market objects (auctions) and physical devices, enabling transactive energy systems.

For information about the market module's auction mechanisms, see [Auction Mechanism](#5.1).

## Purpose and Scope

Controllers in GridLAB-D's market module enable devices to participate in transactive energy markets by:

1. Monitoring market price signals
2. Determining appropriate device responses based on price
3. Submitting bids to markets on behalf of devices
4. Adjusting device setpoints or states based on market clearing results

This document covers the various controller types, their configuration parameters, and how they interact with markets and physical devices.

## Controller Architecture Overview

The market module provides several controller classes that implement different bidding strategies and control approaches. All controllers share a common pattern of connecting to a market, monitoring prices, and adjusting device behavior.

```mermaid
graph TD
    subgraph "Market Module"
        A["auction"] -- "price signals" --> C["controllers"]
        C -- "bids" --> A
    end
    
    subgraph "Physical Devices"
        C -- "control signals" --> D["device objects"]
        D -- "state/measurements" --> C
    end
```

Sources: [market/controller.h:17-272](), [market/auction.h:55-178]()

## Controller Types

The market module provides several controller classes, each designed for different control strategies:

```mermaid
classDiagram
    class controller {
        +bidmode: enumeration
        +control_mode: enumeration
        +resolve_mode: enumeration
        +market: char32
        +target: char32
        +setpoint: char32
        +demand: char32
        +state: char32
        +bid_price: double
        +bid_quantity: double
        +presync()
        +sync()
        +postsync()
    }
    
    class passive_controller {
        +control_mode: enumeration
        +distribution_type: enumeration
        +observation: double
        +expectation: double
        +setpoint: double
        +output_state: int32
        +presync()
        +sync()
        +postsync()
    }
    
    class double_controller {
        +thermostat_mode: enumeration
        +resolve_mode: enumeration
        +bid_mode: enumeration
        +cool_setpoint: double
        +heat_setpoint: double
        +temperature: double
        +bid_price: double
        +bid_quant: double
        +presync()
        +sync()
        +postsync()
    }
    
    class generator_controller {
        +gen_state: enumeration
        +amortization_type: enumeration
        +generator_rating: double
        +startup_cost: double
        +shutdown_cost: double
        +bid_price: double
        +bid_quantity: double
        +presync()
        +sync()
        +postsync()
    }
```

Sources: [market/controller.h:17-272](), [market/passive_controller.h:17-233](), [market/double_controller.h:17-126](), [market/generator_controller.h:14-142]()

### Primary Controller

The `controller` class is the main transactive controller in GridLAB-D, designed primarily for HVAC control based on market prices. It implements a bidding strategy that adjusts thermostat setpoints based on market clearing prices.

Key features:
- Supports both heating and cooling control
- Can operate in various control modes (ramp, double ramp, etc.)
- Implements different resolution modes for conflicting setpoints
- Supports predictive bidding

```mermaid
graph TD
    subgraph "controller"
        B["bid_mode"] --> |"determines if"| BD["bidding enabled"]
        CM["control_mode"] --> |"determines"| CS["control strategy"]
        CS --> RM["RAMP"]
        CS --> DR["DOUBLE_RAMP"]
        CS --> DL["DEV_LEVEL"]
        CS --> DP["DOUBLE_PRICE"]
        RM["resolve_mode"] --> |"handles conflicts"| RMD["DEADBAND/SLIDING"]
    end
    
    subgraph "Market Interface"
        controller -- "submits bids to" --> M["market object"]
        M -- "provides prices to" --> controller
    end
    
    subgraph "Device Interface"
        controller -- "adjusts" --> S["setpoint"]
        controller -- "monitors" --> T["target (temperature)"]
        controller -- "reads" --> D["demand"]
        controller -- "controls" --> ST["state"]
    end
```

Sources: [market/controller.cpp:13-172](), [market/controller.h:17-272]()

### Passive Controller

The `passive_controller` class provides a simpler control approach that doesn't actively bid into markets but still responds to price signals. It's useful for devices that need to react to market prices without participating in the bidding process.

Key features:
- Multiple control modes (ramp, duty cycle, probability off, etc.)
- Can implement probabilistic control based on price
- Supports direct load control
- Implements primary frequency control

```mermaid
graph TD
    subgraph "passive_controller"
        CM["control_mode"] --> |"determines"| CS["control strategy"]
        CS --> RM["RAMP"]
        CS --> DC["DUTYCYCLE"]
        CS --> PO["PROBABILITY_OFF"]
        CS --> EM["ELASTICITY_MODEL"]
        CS --> DLC["DIRECT_LOAD_CONTROL"]
        CS --> PFC["PRIMARY_FREQUENCY_CONTROL"]
    end
    
    subgraph "Market Interface"
        passive_controller -- "observes prices from" --> M["market object"]
    end
    
    subgraph "Device Interface"
        passive_controller -- "adjusts" --> S["setpoint"]
        passive_controller -- "controls" --> ST["state"]
        passive_controller -- "monitors" --> O["observation"]
    end
```

Sources: [market/passive_controller.cpp:80-196](), [market/passive_controller.h:17-233]()

### Double Controller

The `double_controller` class is specialized for managing both heating and cooling setpoints simultaneously. It's particularly useful for thermostat control in buildings with both heating and cooling systems.

Key features:
- Manages both heating and cooling setpoints
- Implements different resolution modes for conflicting setpoints
- Can bid into markets for both heating and cooling

```mermaid
graph TD
    subgraph "double_controller"
        TM["thermostat_mode"] --> |"can be"| TMH["HEAT"]
        TM --> |"can be"| TMC["COOL"]
        TM --> |"can be"| TMO["OFF"]
        RM["resolve_mode"] --> |"handles conflicts"| RMD["DEADBAND/STICKY"]
        BM["bid_mode"] --> |"determines if"| BD["bidding enabled"]
    end
    
    subgraph "Market Interface"
        double_controller -- "submits bids to" --> M["market object"]
        M -- "provides prices to" --> double_controller
    end
    
    subgraph "Device Interface"
        double_controller -- "adjusts" --> HS["heat_setpoint"]
        double_controller -- "adjusts" --> CS["cool_setpoint"]
        double_controller -- "monitors" --> T["temperature"]
        double_controller -- "reads" --> HD["heat_demand"]
        double_controller -- "reads" --> CD["cool_demand"]
    end
```

Sources: [market/double_controller.cpp:14-85](), [market/double_controller.h:17-126]()

### Generator Controller

The `generator_controller` class is specialized for managing distributed generation resources in market environments. It handles bidding strategies for generators, considering startup costs, shutdown costs, and operational constraints.

Key features:
- Manages generator state (off, active, startup)
- Handles bidding curves for generators
- Accounts for startup and shutdown costs
- Supports different amortization methods for costs
- Can operate in standalone or building-attached modes

```mermaid
graph TD
    subgraph "generator_controller"
        GS["gen_state"] --> |"can be"| GSO["OFF"]
        GS --> |"can be"| GSA["ACTIVE"]
        GS --> |"can be"| GSS["STARTUP"]
        AT["amortization_type"] --> |"determines"| ATC["cost recovery method"]
        GM["generator_mode"] --> |"can be"| GMS["STANDALONE"]
        GM --> |"can be"| GMB["BUILDING"]
    end
    
    subgraph "Market Interface"
        generator_controller -- "submits bids to" --> M["market object"]
        M -- "provides prices to" --> generator_controller
    end
    
    subgraph "Generator Interface"
        generator_controller -- "controls" --> GR["generator_rating"]
        generator_controller -- "monitors" --> GO["generator_output"]
        generator_controller -- "calculates" --> BC["bid_curve"]
    end
```

Sources: [market/generator_controller.cpp:14-63](), [market/generator_controller.h:14-142]()

## Controller Bidding Process

Controllers interact with markets through a bidding process. The following diagram illustrates the typical bidding sequence:

```mermaid
sequenceDiagram
    participant C as Controller
    participant M as Market (auction)
    participant D as Device
    
    C->>D: Read device state/parameters
    D-->>C: Return current values
    C->>C: Calculate bid price and quantity
    C->>M: Submit bid (submit_bid_state)
    M->>M: Clear market
    M-->>C: Return clearing price
    C->>C: Calculate new setpoint/state
    C->>D: Update device setpoint/state
```

Sources: [market/controller.cpp:309-346](), [market/auction.cpp:61-72](), [market/bid.cpp:15-38]()

### Bid Submission

Controllers submit bids to markets using the `submit_bid_state` function. The bid includes:
- Bid price
- Bid quantity
- Device state (ON, OFF, UNKNOWN)
- Bid ID
- Market ID
- Rebid flag

```mermaid
graph TD
    subgraph "Bid Submission Process"
        C["Controller"] -- "creates" --> BI["BIDINFO structure"]
        BI -- "contains" --> BP["bid_price"]
        BI -- "contains" --> BQ["bid_quantity"]
        BI -- "contains" --> BS["state (ON/OFF/UNKNOWN)"]
        BI -- "contains" --> BID["bid_id"]
        BI -- "contains" --> MID["market_id"]
        BI -- "contains" --> RB["rebid flag"]
        C -- "calls" --> SBS["submit_bid_state()"]
        SBS -- "passes" --> BI
        SBS -- "sends to" --> M["Market (auction)"]
    end
```

Sources: [market/bid.cpp:15-38](), [market/controller.cpp:403-419]()

## Controller Configuration

Controllers require configuration to connect to markets and devices. The following table shows key configuration parameters for the main controller class:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `market` | Name of the market object to bid into | `"Market_1"` |
| `target` | Property to monitor (e.g., temperature) | `"air_temperature"` |
| `setpoint` | Property to control (e.g., thermostat setpoint) | `"heating_setpoint"` |
| `demand` | Property indicating device demand | `"heating_demand"` |
| `state` | Property indicating device state | `"power_state"` |
| `ramp_low` | Price sensitivity below setpoint | `-2.0` |
| `ramp_high` | Price sensitivity above setpoint | `2.0` |
| `range_low` | Maximum setpoint decrease | `-5.0` |
| `range_high` | Maximum setpoint increase | `5.0` |
| `control_mode` | Control strategy | `"RAMP"` |
| `resolve_mode` | How to resolve conflicting setpoints | `"DEADBAND"` |
| `bid_mode` | Whether to submit bids | `"ON"` |

Sources: [market/controller.cpp:22-170](), [market/controller.h:17-272]()

## Control Modes

Controllers support various control modes that determine how they respond to market prices:

### RAMP Mode

In RAMP mode, the controller adjusts the setpoint linearly based on the difference between the market price and the average price.

```mermaid
graph LR
    subgraph "RAMP Mode"
        P["Market Price"] --> |"compared to"| AP["Average Price"]
        AP --> |"difference"| PD["Price Delta"]
        PD --> |"scaled by"| R["Ramp (sensitivity)"]
        R --> |"produces"| SD["Setpoint Delta"]
        SD --> |"added to"| BS["Base Setpoint"]
        BS --> |"becomes"| NS["New Setpoint"]
    end
```

Sources: [market/controller.cpp:213-268]()

### DOUBLE_RAMP Mode

DOUBLE_RAMP mode manages both heating and cooling setpoints with separate ramp parameters for each.

```mermaid
graph TD
    subgraph "DOUBLE_RAMP Mode"
        P["Market Price"] --> |"compared to"| AP["Average Price"]
        AP --> |"difference"| PD["Price Delta"]
        
        PD --> |"scaled by"| HR["Heat Ramp"]
        PD --> |"scaled by"| CR["Cool Ramp"]
        
        HR --> |"produces"| HSD["Heat Setpoint Delta"]
        CR --> |"produces"| CSD["Cool Setpoint Delta"]
        
        HSD --> |"added to"| HBS["Heat Base Setpoint"]
        CSD --> |"added to"| CBS["Cool Base Setpoint"]
        
        HBS --> |"becomes"| HNS["New Heat Setpoint"]
        CBS --> |"becomes"| CNS["New Cool Setpoint"]
    end
```

Sources: [market/controller.cpp:282-306](), [market/double_controller.cpp:282-306]()

### DEV_LEVEL Mode

DEV_LEVEL mode is used for direct device control based on price thresholds, typically for ON/OFF control.

```mermaid
graph TD
    subgraph "DEV_LEVEL Mode"
        P["Market Price"] --> |"compared to"| T["Price Thresholds"]
        T --> |"determines"| DS["Device State"]
        DS --> |"can be"| ON["ON"]
        DS --> |"can be"| OFF["OFF"]
    end
```

Sources: [market/controller.cpp:227-228]()

### PROBOFF Mode (Passive Controller)

PROBOFF mode uses probability to determine if a device should turn off based on price.

```mermaid
graph TD
    subgraph "PROBOFF Mode"
        P["Market Price"] --> |"compared to"| AP["Average Price"]
        AP --> |"difference"| PD["Price Delta"]
        PD --> |"determines"| PO["Probability of OFF"]
        PO --> |"random check"| DS["Device State"]
    end
```

Sources: [market/passive_controller.cpp:347-394]()

## Controller Interaction with Markets

Controllers interact with markets through a well-defined interface:

```mermaid
graph TD
    subgraph "Controller-Market Interface"
        C["Controller"] -- "reads" --> MP["market_period"]
        C -- "reads" --> MCP["current_market.clearing_price"]
        C -- "reads" --> MA["avg24 (price average)"]
        C -- "reads" --> MS["std24 (price standard deviation)"]
        C -- "reads" --> MID["market_id"]
        
        C -- "calls" --> SBS["submit_bid_state()"]
        SBS -- "creates" --> B["Bid"]
        B -- "sent to" --> M["Market (auction)"]
    end
```

Sources: [market/controller.cpp:334-419](), [market/auction.cpp:61-72]()

## Bid Calculation

Controllers calculate bids based on device state, market conditions, and control parameters:

```mermaid
graph TD
    subgraph "Bid Calculation"
        T["Target (e.g., temperature)"] --> |"compared to"| S["Setpoint"]
        S --> |"difference"| D["Delta"]
        D --> |"scaled by"| R["Ramp"]
        R --> |"and"| STD["Price Standard Deviation"]
        R --> |"produces"| BP["Bid Price"]
        
        DM["Demand"] --> |"becomes"| BQ["Bid Quantity"]
    end
```

Sources: [market/controller.cpp:750-800](), [market/double_controller.cpp:282-306]()

## Setpoint Adjustment

After market clearing, controllers adjust device setpoints based on the clearing price:

```mermaid
graph TD
    subgraph "Setpoint Adjustment"
        CP["Clearing Price"] --> |"compared to"| AP["Average Price"]
        AP --> |"difference"| PD["Price Delta"]
        PD --> |"scaled by"| R["Ramp"]
        R --> |"and"| STD["Price Standard Deviation"]
        R --> |"produces"| SD["Setpoint Delta"]
        SD --> |"added to"| BS["Base Setpoint"]
        BS --> |"becomes"| NS["New Setpoint"]
    end
```

Sources: [market/controller.cpp:750-800](), [market/double_controller.cpp:446-477]()

## Example Controller Configuration

Here's an example of how a controller might be configured in a GridLAB-D model:

```
object controller {
    name "house_controller";
    parent "house_1";
    market "Market_1";
    bid_mode "ON";
    control_mode "RAMP";
    resolve_mode "DEADBAND";
    target "air_temperature";
    setpoint "heating_setpoint";
    demand "heating_demand";
    state "power_state";
    ramp_low -2.0;
    ramp_high -2.0;
    range_low -5.0;
    range_high 3.0;
}
```

This controller would:
1. Monitor the air temperature of house_1
2. Adjust the heating setpoint based on market prices
3. Submit bids to Market_1 based on the heating demand
4. Use a deadband to resolve any conflicting setpoints

Sources: [market/controller.cpp:213-268]()

## Conclusion

Controllers in GridLAB-D's market module provide a flexible framework for implementing transactive energy systems. They enable devices to participate in markets by submitting bids and adjusting their behavior based on market clearing prices. The various controller types support different control strategies and device types, allowing for a wide range of transactive energy applications.

---

# Page: Data I/O and Integration

# Data I/O and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/License.rtf](Resources/License.rtf)
- [Resources/Welcome.rtf](Resources/Welcome.rtf)
- [connection/helics_msg.cpp](connection/helics_msg.cpp)
- [connection/helics_msg.h](connection/helics_msg.h)
- [m4/ax_lib_hdf5.m4](m4/ax_lib_hdf5.m4)
- [m4/ax_lib_superlu.m4](m4/ax_lib_superlu.m4)
- [m4/ax_lib_xerces.m4](m4/ax_lib_xerces.m4)
- [reliability/external_events_handler.h](reliability/external_events_handler.h)
- [tape/Makefile.mk](tape/Makefile.mk)
- [tape/autotest/test_metrics_collector.glm](tape/autotest/test_metrics_collector.glm)
- [tape/histogram.cpp](tape/histogram.cpp)
- [tape/histogram.h](tape/histogram.h)
- [tape/metrics_collector.cpp](tape/metrics_collector.cpp)
- [tape/metrics_collector.h](tape/metrics_collector.h)
- [tape/metrics_collector_writer.cpp](tape/metrics_collector_writer.cpp)
- [tape/metrics_collector_writer.h](tape/metrics_collector_writer.h)
- [tape/multi_recorder.h](tape/multi_recorder.h)
- [tape/tape.h](tape/tape.h)
- [tape_file/tape_file.cpp](tape_file/tape_file.cpp)
- [tape_file/tape_file.h](tape_file/tape_file.h)
- [tape_plot/tape_plot.cpp](tape_plot/tape_plot.cpp)
- [utilities/cleanwc](utilities/cleanwc)

</details>



This page documents the data input/output and integration capabilities of GridLAB-D, focusing on how the system reads data from external sources, writes simulation results to various formats, and integrates with other simulation tools. These capabilities are essential for importing real-world data, exporting simulation results for analysis, and participating in co-simulation with other tools.

For information about the core simulation engine, see [Power Flow Module](#2). For information about specific domain modules, see [Residential Module](#3), [Generators Module](#4), and [Market Module](#5).

## Overview of Data I/O Architecture

GridLAB-D provides several mechanisms for data input and output, organized into a modular architecture that allows for different file formats and integration methods.

```mermaid
flowchart TD
    subgraph "GridLAB-D Core"
        CORE["Core Simulation Engine"]
    end
    
    subgraph "Tape Module"
        PLAYER["Player"]
        RECORDER["Recorder"]
        MULTI["Multi-Recorder"]
        COLLECTOR["Collector"]
        METRICS["Metrics Collector"]
        HISTOGRAM["Histogram"]
    end
    
    subgraph "Connection Module"
        HELICS["HELICS Interface"]
        FNCS["FNCS Interface"]
    end
    
    subgraph "External Data Sources/Sinks"
        FILES["Files (CSV, JSON, etc.)"]
        DATABASES["Databases (MySQL, etc.)"]
        COSIM["Co-Simulation Tools"]
    end
    
    CORE <--> PLAYER
    CORE <--> RECORDER
    CORE <--> MULTI
    CORE <--> COLLECTOR
    CORE <--> METRICS
    CORE <--> HISTOGRAM
    
    CORE <--> HELICS
    CORE <--> FNCS
    
    PLAYER <--> FILES
    RECORDER <--> FILES
    MULTI <--> FILES
    COLLECTOR <--> FILES
    METRICS <--> FILES
    HISTOGRAM <--> FILES
    
    RECORDER <--> DATABASES
    COLLECTOR <--> DATABASES
    
    HELICS <--> COSIM
    FNCS <--> COSIM
```

Sources: [tape/tape.h:1-71](), [connection/helics_msg.h:1-238]()

## Tape Module Components

The Tape module provides the primary mechanisms for reading input data and recording output data in GridLAB-D. It includes several key components:

### Player

The Player object reads time-series data from files and applies the values to specified properties of objects in the simulation. This allows for importing real-world data such as load profiles, weather data, or price signals.

### Recorder

The Recorder object captures the values of specified properties at each timestep and writes them to output files. This is useful for tracking the behavior of individual objects over time.

### Multi-Recorder

The Multi-Recorder extends the Recorder functionality to record multiple properties from multiple objects in a single output file, making it easier to analyze related data.

### Collector

The Collector aggregates data from multiple objects and records summary statistics, useful for analyzing system-wide behavior.

### Metrics Collector

The Metrics Collector specializes in gathering performance metrics from various GridLAB-D objects, particularly useful for analyzing power system performance indicators.

### Histogram

The Histogram object collects statistical distributions of property values, useful for analyzing the frequency distribution of values over time.

Sources: [tape/tape.h:15-41](), [tape/histogram.h:1-76](), [tape/metrics_collector.h:1-321](), [tape/metrics_collector_writer.h:1-465](), [tape/multi_recorder.h:1-15]()

## Data Formats and Storage

GridLAB-D supports multiple data formats for both input and output:

```mermaid
flowchart TD
    subgraph "Data Formats"
        CSV["CSV (Comma-Separated Values)"]
        JSON["JSON (JavaScript Object Notation)"]
        HDF5["HDF5 (Hierarchical Data Format)"]
        CUSTOM["Custom Formats"]
    end
    
    subgraph "Storage Mechanisms"
        FILES["File System"]
        MEMORY["In-Memory"]
        MYSQL["MySQL Database"]
        ODBC["ODBC Connections"]
    end
    
    subgraph "Tape Objects"
        PLAYER["Player"]
        RECORDER["Recorder"]
        MULTI["Multi-Recorder"]
        COLLECTOR["Collector"]
        METRICS["Metrics Collector"]
        HISTOGRAM["Histogram"]
    end
    
    PLAYER --> CSV
    PLAYER --> CUSTOM
    
    RECORDER --> CSV
    RECORDER --> JSON
    RECORDER --> HDF5
    
    MULTI --> CSV
    MULTI --> JSON
    
    COLLECTOR --> CSV
    COLLECTOR --> JSON
    
    METRICS --> JSON
    METRICS --> HDF5
    
    CSV --> FILES
    JSON --> FILES
    HDF5 --> FILES
    CUSTOM --> FILES
    
    CSV --> MEMORY
    JSON --> MEMORY
    
    JSON --> MYSQL
    CSV --> MYSQL
    
    CSV --> ODBC
```

Sources: [tape/metrics_collector_writer.cpp:1-384](), [tape_file/tape_file.cpp:1-323](), [tape_plot/tape_plot.cpp:1-339]()

### CSV Format

CSV (Comma-Separated Values) is the most basic and widely used format in GridLAB-D. It's supported by all tape objects and is ideal for simple time-series data.

Example CSV output from a Recorder:
```
# file...... output.csv
# date...... Mon Jan 10 12:00:00 2022
# user...... jsmith
# host...... server1
# target.... house 1234
# trigger... (none)
# interval.. 3600
# limit..... 8760
# timestamp,air_temperature
2022-01-01 00:00:00,68.5
2022-01-01 01:00:00,68.2
2022-01-01 02:00:00,67.9
...
```

### JSON Format

JSON (JavaScript Object Notation) is supported for more complex data structures, particularly by the Metrics Collector. It allows for hierarchical organization of data and is more suitable for complex object relationships.

### HDF5 Format

HDF5 (Hierarchical Data Format) is supported by the Metrics Collector for storing large datasets efficiently. It provides better performance for large simulations and supports complex data structures.

Sources: [tape/metrics_collector_writer.cpp:201-236](), [tape/metrics_collector_writer.h:151-313]()

## Integration with External Tools

GridLAB-D provides mechanisms for integrating with other simulation tools through co-simulation interfaces:

### HELICS Integration

The Hierarchical Engine for Large-scale Infrastructure Co-Simulation (HELICS) interface allows GridLAB-D to participate in co-simulation with other tools. This is implemented through the `helics_msg` class in the connection module.

Key features of HELICS integration:

1. **Value Publications**: GridLAB-D can publish property values to other simulators
2. **Value Subscriptions**: GridLAB-D can subscribe to values from other simulators
3. **Endpoints**: For message-based communication between simulators
4. **Time Synchronization**: Ensures all simulators advance time consistently

```mermaid
flowchart TD
    subgraph "GridLAB-D"
        GLD["GridLAB-D Core"]
        HELICS_MSG["helics_msg Object"]
    end
    
    subgraph "HELICS Federation"
        BROKER["HELICS Broker"]
        SIM1["Other Simulator 1"]
        SIM2["Other Simulator 2"]
    end
    
    GLD <--> HELICS_MSG
    HELICS_MSG <--> BROKER
    BROKER <--> SIM1
    BROKER <--> SIM2
    
    subgraph "Communication Types"
        PUB["Value Publications"]
        SUB["Value Subscriptions"]
        EP["Message Endpoints"]
    end
    
    HELICS_MSG --> PUB
    HELICS_MSG --> SUB
    HELICS_MSG --> EP
```

Sources: [connection/helics_msg.h:1-238](), [connection/helics_msg.cpp:1-100]()

### FNCS Integration

The Framework for Network Co-Simulation (FNCS) provides another co-simulation interface, similar to HELICS but with a different API.

## Metrics Collection System

The Metrics Collection system is a specialized subsystem for gathering, processing, and storing performance metrics from various GridLAB-D objects. It consists of two main components:

1. **Metrics Collector**: Attached to individual objects to collect metrics
2. **Metrics Collector Writer**: Aggregates data from multiple collectors and writes to output files

```mermaid
flowchart TD
    subgraph "GridLAB-D Objects"
        METER["Meter/Triplex_Meter"]
        HOUSE["House"]
        WH["Water Heater"]
        INV["Inverter"]
        CAP["Capacitor"]
        REG["Regulator"]
        TRANS["Transformer"]
        LINE["Line"]
        SWING["Swing Bus"]
    end
    
    subgraph "Metrics Collection"
        MC_METER["Metrics Collector\n(for Meter)"]
        MC_HOUSE["Metrics Collector\n(for House)"]
        MC_WH["Metrics Collector\n(for Water Heater)"]
        MC_INV["Metrics Collector\n(for Inverter)"]
        MC_CAP["Metrics Collector\n(for Capacitor)"]
        MC_REG["Metrics Collector\n(for Regulator)"]
        MC_TRANS["Metrics Collector\n(for Transformer)"]
        MC_LINE["Metrics Collector\n(for Line)"]
        MC_SWING["Metrics Collector\n(for Swing Bus)"]
        
        MCW["Metrics Collector Writer"]
    end
    
    subgraph "Output Files"
        JSON_METER["billing_meter.json"]
        JSON_HOUSE["house.json"]
        JSON_INV["inverter.json"]
        JSON_CAP["capacitor.json"]
        JSON_REG["regulator.json"]
        JSON_TRANS["transformer.json"]
        JSON_LINE["line.json"]
        JSON_FEEDER["feeder.json"]
        
        HDF5["*.h5 (HDF5 files)"]
    end
    
    METER --> MC_METER
    HOUSE --> MC_HOUSE
    WH --> MC_WH
    INV --> MC_INV
    CAP --> MC_CAP
    REG --> MC_REG
    TRANS --> MC_TRANS
    LINE --> MC_LINE
    SWING --> MC_SWING
    
    MC_METER --> MCW
    MC_HOUSE --> MCW
    MC_WH --> MCW
    MC_INV --> MCW
    MC_CAP --> MCW
    MC_REG --> MCW
    MC_TRANS --> MCW
    MC_LINE --> MCW
    MC_SWING --> MCW
    
    MCW --> JSON_METER
    MCW --> JSON_HOUSE
    MCW --> JSON_INV
    MCW --> JSON_CAP
    MCW --> JSON_REG
    MCW --> JSON_TRANS
    MCW --> JSON_LINE
    MCW --> JSON_FEEDER
    
    MCW --> HDF5
```

The Metrics Collector system is designed to collect a wide range of metrics from different object types:

| Object Type | Metrics Collected |
|-------------|-------------------|
| Meter/Triplex Meter | Real/reactive power, energy, voltage, bill amount, voltage violations |
| House | Total load, HVAC load, air temperature, setpoints, system mode |
| Water Heater | Load, setpoint, demand, temperature |
| Inverter | Real/reactive power |
| Capacitor | Operation count |
| Regulator | Operation count |
| Transformer | Overload percentage |
| Line | Overload percentage |
| Swing Bus | Feeder-level metrics: power, energy, losses |

Sources: [tape/metrics_collector.h:16-139](), [tape/metrics_collector_writer.h:56-149](), [tape/metrics_collector.cpp:1-200](), [tape/metrics_collector_writer.cpp:177-381]()

## Usage Examples

### Basic Data Recording

To record the voltage of a meter over time:

```
object recorder {
    parent my_meter;
    property voltage_A;
    interval 300;
    file "voltage_data.csv";
}
```

### Metrics Collection

To collect metrics from multiple objects and write to JSON files:

```
object metrics_collector_writer {
    interval 3600;
    filename "simulation_metrics";
    extension "json";
}

object metrics_collector {
    parent my_meter;
    interval 3600;
}

object metrics_collector {
    parent my_house;
    interval 3600;
}
```

### HELICS Co-Simulation

To set up a HELICS co-simulation:

```
object helics_msg {
    configure "helics_config.json";
    message_type GENERAL;
}
```

## Implementation Details

### Tape Module Structure

The Tape module is implemented as a set of C++ classes that inherit from a common base class. The module uses a plugin architecture to support different file formats and storage mechanisms.

```mermaid
classDiagram
    class TAPEOPS {
        +open()
        +read()
        +write()
        +rewind()
        +close()
        +flush()
    }
    
    class TAPEFUNCS {
        +mode
        +player
        +shaper
        +recorder
        +collector
        +histogram
    }
    
    class player {
        +open()
        +read()
        +rewind()
        +close()
    }
    
    class recorder {
        +open()
        +write()
        +close()
        +flush()
    }
    
    class collector {
        +open()
        +write()
        +close()
        +flush()
    }
    
    class histogram {
        +open()
        +write()
        +close()
    }
    
    class metrics_collector {
        +create()
        +init()
        +postsync()
        +commit()
    }
    
    class metrics_collector_writer {
        +create()
        +init()
        +postsync()
        +commit()
        +write_line()
    }
    
    TAPEOPS <|-- player
    TAPEOPS <|-- recorder
    TAPEOPS <|-- collector
    TAPEOPS <|-- histogram
    
    TAPEFUNCS --> TAPEOPS
    
    metrics_collector --> metrics_collector_writer
```

Sources: [tape/tape.h:22-41](), [tape/metrics_collector.h:152-314](), [tape/metrics_collector_writer.h:319-458]()

### HELICS Integration Implementation

The HELICS integration is implemented through the `helics_msg` class, which manages the communication between GridLAB-D and other simulators through the HELICS interface.

```mermaid
classDiagram
    class helics_msg {
        +create()
        +init()
        +precommit()
        +presync()
        +sync()
        +postsync()
        +commit()
        +publishVariables()
        +subscribeVariables()
        +publishJsonVariables()
        +subscribeJsonVariables()
    }
    
    class helics_value_publication {
        +string objectName
        +string propertyName
        +string name
        +gld_property* pObjectProperty
        +helicscpp::Publication HelicsPublication
    }
    
    class helics_value_subscription {
        +string objectName
        +string propertyName
        +string target
        +gld_property* pObjectProperty
        +helicscpp::Input HelicsSubscription
    }
    
    class helics_endpoint_publication {
        +string objectName
        +string propertyName
        +string name
        +gld_property* pObjectProperty
        +string destination
        +helicscpp::Endpoint HelicsPublicationEndpoint
    }
    
    class helics_endpoint_subscription {
        +string objectName
        +string propertyName
        +string name
        +gld_property* pObjectProperty
        +helicscpp::Endpoint HelicsSubscriptionEndpoint
    }
    
    helics_msg --> helics_value_publication
    helics_msg --> helics_value_subscription
    helics_msg --> helics_endpoint_publication
    helics_msg --> helics_endpoint_subscription
```

Sources: [connection/helics_msg.h:84-169](), [connection/helics_msg.cpp:48-169]()

## Best Practices

1. **Choose the Right Tool**: Use Player for input data, Recorder for simple output, Multi-Recorder for related outputs, and Metrics Collector for performance analysis.

2. **File Format Selection**: 
   - CSV for simple time-series data and compatibility with other tools
   - JSON for complex data structures
   - HDF5 for large datasets and high-performance requirements

3. **Sampling Intervals**: Choose appropriate sampling intervals to balance data resolution and file size.

4. **Co-Simulation Configuration**: When using HELICS or FNCS, carefully configure the time synchronization to ensure consistent results.

5. **Performance Considerations**: For large simulations, consider using HDF5 format and appropriate sampling intervals to manage file size and I/O performance.

## Conclusion

GridLAB-D provides a comprehensive set of tools for data input/output and integration with other simulation tools. The Tape module offers flexible mechanisms for reading and writing data in various formats, while the Connection module enables co-simulation with other tools through standardized interfaces like HELICS and FNCS. The Metrics Collection system provides specialized capabilities for gathering and analyzing performance metrics from different types of GridLAB-D objects.

These capabilities make GridLAB-D a powerful platform for power system simulation that can easily integrate with real-world data and other simulation tools.

---

# Page: Tape Module

# Tape Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m4/ax_lib_hdf5.m4](m4/ax_lib_hdf5.m4)
- [tape/Makefile.mk](tape/Makefile.mk)
- [tape/autotest/test_metrics_collector.glm](tape/autotest/test_metrics_collector.glm)
- [tape/histogram.cpp](tape/histogram.cpp)
- [tape/histogram.h](tape/histogram.h)
- [tape/metrics_collector.cpp](tape/metrics_collector.cpp)
- [tape/metrics_collector.h](tape/metrics_collector.h)
- [tape/metrics_collector_writer.cpp](tape/metrics_collector_writer.cpp)
- [tape/metrics_collector_writer.h](tape/metrics_collector_writer.h)
- [tape/multi_recorder.h](tape/multi_recorder.h)
- [tape/tape.h](tape/tape.h)
- [tape_file/tape_file.cpp](tape_file/tape_file.cpp)
- [tape_file/tape_file.h](tape_file/tape_file.h)
- [tape_plot/tape_plot.cpp](tape_plot/tape_plot.cpp)

</details>



The Tape Module in GridLAB-D provides data input/output capabilities for simulations, allowing users to record simulation data, play back pre-recorded data, and collect metrics. This module serves as the primary interface for getting data in and out of GridLAB-D simulations.

## Overview

The Tape Module contains several key components that handle different aspects of data I/O:

```mermaid
graph TD
    subgraph "Tape Module"
        TAPE["Tape Core"]
        PLAYER["Player"]
        RECORDER["Recorder"]
        MULTI["Multi-Recorder"]
        COLLECTOR["Collector"]
        HIST["Histogram"]
        METRICS["Metrics Collector"]
        WRITER["Metrics Collector Writer"]
    end
    
    TAPE --> PLAYER
    TAPE --> RECORDER
    TAPE --> MULTI
    TAPE --> COLLECTOR
    TAPE --> HIST
    TAPE --> METRICS
    METRICS --> WRITER
    
    PLAYER -->|"Inputs data"| SIM["Simulation"]
    RECORDER -->|"Records data"| SIM
    MULTI -->|"Records multiple properties"| SIM
    COLLECTOR -->|"Aggregates data"| SIM
    HIST -->|"Creates histograms"| SIM
    METRICS -->|"Collects metrics"| SIM
```

Sources: [tape/tape.h:1-71](), [tape/metrics_collector.h:1-321](), [tape/metrics_collector_writer.h:1-465]()

## Core Components

### Player

The Player component reads data from files and injects it into the simulation. It's typically used to provide time-series input data such as load profiles or weather data.

### Recorder

The Recorder component captures the value of a specific property over time and writes it to a file. It's the most basic way to extract data from a simulation.

### Multi-Recorder

An extension of the Recorder that can record multiple properties simultaneously, potentially from different objects.

### Collector

The Collector aggregates data from multiple sources and can perform basic statistical operations before recording.

### Histogram

The Histogram component collects data and organizes it into bins to create frequency distributions.

### Metrics Collector

The Metrics Collector is a specialized component that collects performance metrics from various GridLAB-D objects and calculates statistical values.

### Metrics Collector Writer

Works with the Metrics Collector to output collected metrics to files in various formats.

Sources: [tape/tape.h:15-21](), [tape/metrics_collector.h:16-139]()

## Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Input"
        CSV["CSV Files"]
        SHAPE["Shape Files"]
        MEM["Memory"]
    end
    
    subgraph "Tape Module"
        PLAYER["Player"]
        RECORDER["Recorder"]
        METRICS["Metrics Collector"]
        WRITER["Metrics Collector Writer"]
    end
    
    subgraph "Output"
        OUT_CSV["CSV Files"]
        OUT_JSON["JSON Files"]
        OUT_H5["HDF5 Files"]
        PLOT["Plot Files"]
    end
    
    CSV --> PLAYER
    SHAPE --> PLAYER
    MEM --> PLAYER
    
    PLAYER --> TAPE_OPS["Tape Operations"]
    RECORDER --> TAPE_OPS
    METRICS --> WRITER
    
    TAPE_OPS --> OUT_CSV
    WRITER --> OUT_JSON
    WRITER --> OUT_H5
    TAPE_OPS --> PLOT
```

Sources: [tape/tape.h:23-41](), [tape/metrics_collector_writer.h:34-149]()

## Metrics Collector System

The Metrics Collector system is a specialized part of the Tape Module designed to collect and process metrics from various GridLAB-D objects. It consists of two main components:

1. **Metrics Collector**: Attaches to GridLAB-D objects and collects metrics at specified intervals
2. **Metrics Collector Writer**: Processes and writes the collected metrics to output files

### Supported Object Types

The Metrics Collector can attach to and collect metrics from the following object types:

| Object Type | Metrics Collected |
|-------------|-------------------|
| triplex_meter | Power, voltage, energy, bill |
| meter | Power, voltage, energy, bill |
| house | Load, temperature, HVAC status |
| waterheater | Load, temperature, setpoint |
| inverter | Power output |
| capacitor | Operation count |
| regulator | Operation count |
| transformer | Overload status |
| line | Overload status |
| evcharger_det | Charge rate, battery SOC |
| swingbus | Power, losses |

Sources: [tape/metrics_collector.cpp:156-266](), [tape/metrics_collector.h:16-139]()

### Metrics Collection Process

```mermaid
sequenceDiagram
    participant Object as "GridLAB-D Object"
    participant Collector as "Metrics Collector"
    participant Writer as "Metrics Collector Writer"
    participant File as "Output File"
    
    Object->>Collector: Attach collector
    Collector->>Collector: Initialize arrays
    loop Every interval
        Collector->>Object: Sample property values
        Collector->>Collector: Store in arrays
        Collector->>Collector: Calculate statistics
    end
    Writer->>Collector: Request metrics
    Collector->>Writer: Return metrics
    Writer->>Writer: Format data
    Writer->>File: Write JSON/HDF5
```

Sources: [tape/metrics_collector.cpp:415-507](), [tape/metrics_collector_writer.cpp:447-732]()

### Data Structure

The Metrics Collector uses arrays to store sampled data and calculates various statistics:

```mermaid
graph TD
    subgraph "Metrics Collector"
        PROPS["Property Pointers"]
        ARRAYS["Data Arrays"]
        STATS["Statistics"]
    end
    
    subgraph "Property Pointers"
        PROP1["propTriplexP"]
        PROP2["propHouseLoad"]
        PROP3["propWaterTemp"]
        PROP4["propInverterS"]
    end
    
    subgraph "Data Arrays"
        ARR1["real_power_array"]
        ARR2["voltage_vll_array"]
        ARR3["total_load_array"]
        ARR4["air_temperature_array"]
    end
    
    subgraph "Statistics"
        STAT1["Min/Max/Avg"]
        STAT2["Energy"]
        STAT3["Duration"]
        STAT4["Count"]
    end
    
    PROPS --> ARRAYS
    ARRAYS --> STATS
```

Sources: [tape/metrics_collector.h:188-244](), [tape/metrics_collector.cpp:439-507]()

## Metrics Collector Writer

The Metrics Collector Writer component is responsible for gathering data from all Metrics Collector objects and writing it to output files. It supports multiple output formats:

1. **JSON**: Default output format with human-readable structure
2. **HDF5**: Optional binary format for large datasets (requires HDF5 library)

### Output File Organization

The Metrics Collector Writer creates separate output files for different object types:

| File Suffix | Object Type |
|-------------|-------------|
| billing_meter | triplex_meter, meter |
| house | house, waterheater |
| inverter | inverter |
| capacitor | capacitor |
| regulator | regulator |
| substation | swingbus |
| transformer | transformer |
| line | line |
| evchargerdet | evcharger_det |

Sources: [tape/metrics_collector_writer.cpp:180-199](), [tape/metrics_collector_writer.h:37-45]()

### JSON Output Format

The JSON output is structured as follows:

```
{
  "StartTime": "YYYY-MM-DD HH:MM:SS",
  "Metadata": {
    "property_name": {
      "index": n,
      "units": "unit"
    },
    ...
  },
  "timestamp1": {
    "object_name1": [value1, value2, ...],
    "object_name2": [value1, value2, ...],
    ...
  },
  "timestamp2": {
    ...
  }
}
```

Sources: [tape/metrics_collector_writer.cpp:388-414](), [tape/metrics_collector_writer.cpp:668-677]()

## File Handling

The Tape Module supports several file formats and access methods:

```mermaid
graph TD
    subgraph "File Types"
        CSV["CSV Files"]
        JSON["JSON Files"]
        HDF5["HDF5 Files"]
        PLOT["Plot Files"]
    end
    
    subgraph "Access Methods"
        FILE["File I/O"]
        MEM["Memory"]
        ODBC["ODBC"]
    end
    
    subgraph "Tape Operations"
        OPEN["open()"]
        READ["read()"]
        WRITE["write()"]
        REWIND["rewind()"]
        CLOSE["close()"]
        FLUSH["flush()"]
    end
    
    CSV --- FILE
    JSON --- FILE
    HDF5 --- FILE
    PLOT --- FILE
    
    FILE --> OPEN
    FILE --> READ
    FILE --> WRITE
    FILE --> REWIND
    FILE --> CLOSE
    FILE --> FLUSH
    
    MEM --> OPEN
    MEM --> READ
    MEM --> WRITE
    MEM --> REWIND
    MEM --> CLOSE
    
    ODBC --> OPEN
    ODBC --> READ
    ODBC --> WRITE
    ODBC --> CLOSE
```

Sources: [tape/tape.h:23-41](), [tape_file/tape_file.cpp:43-70](), [tape_file/tape_file.cpp:330-393]()

## Histogram Component

The Histogram component collects data samples and organizes them into bins to create frequency distributions. It's useful for analyzing the distribution of values over time.

### Bin Configuration

Bins can be configured in two ways:

1. **Auto-sized bins**: Specify a range (min/max) and number of bins
2. **Custom bins**: Define specific bin ranges with inclusive/exclusive boundaries

```mermaid
graph TD
    subgraph "Histogram Configuration"
        PROP["property"]
        GROUP["group"]
        BINS["bins"]
        MIN["min_val"]
        MAX["max_val"]
        COUNT["bin_count"]
        SAMPLE["sampling_interval"]
        COUNT_INT["counting_interval"]
    end
    
    subgraph "Bin Types"
        AUTO["Auto-sized Bins"]
        CUSTOM["Custom Bins"]
    end
    
    MIN --> AUTO
    MAX --> AUTO
    COUNT --> AUTO
    
    BINS --> CUSTOM
    
    AUTO --> HIST["Histogram"]
    CUSTOM --> HIST
    PROP --> HIST
    GROUP --> HIST
    SAMPLE --> HIST
    COUNT_INT --> HIST
    
    HIST --> OUTPUT["Output File"]
```

Sources: [tape/histogram.cpp:284-357](), [tape/histogram.h:38-52]()

### Sampling Process

The Histogram component samples data at specified intervals and counts occurrences in each bin:

```mermaid
sequenceDiagram
    participant Obj as "GridLAB-D Object"
    participant Hist as "Histogram"
    participant File as "Output File"
    
    Hist->>Hist: Initialize bins
    loop Every sampling_interval
        Hist->>Obj: Sample property value
        Hist->>Hist: Determine bin
        Hist->>Hist: Increment bin counter
    end
    loop Every counting_interval
        Hist->>File: Write bin counts
        Hist->>Hist: Reset bin counters
    end
```

Sources: [tape/histogram.cpp:466-535]()

## Usage Examples

### Recording Object Properties

To record a property of an object to a CSV file:

```
object recorder {
    parent my_object;
    property my_property;
    interval 3600;
    file "output.csv";
}
```

### Collecting Metrics

To collect metrics from multiple objects:

```
object metrics_collector_writer {
    interval 300;
    interim 3600;
    filename "metrics_output";
    extension json;
}

object house {
    name house1;
    // house properties...
    object metrics_collector {
        interval 300;
    };
}
```

### Creating a Histogram

To create a histogram of a property's distribution:

```
object histogram {
    parent my_object;
    property my_property;
    min 0;
    max 100;
    bin_count 10;
    sampling_interval 60;
    counting_interval 3600;
    file "histogram.csv";
}
```

Sources: [tape/autotest/test_metrics_collector.glm:22-28](), [tape/autotest/test_metrics_collector.glm:224-227]()

## Integration with Other Modules

The Tape Module integrates with other GridLAB-D modules to provide data I/O capabilities:

```mermaid
graph TD
    subgraph "Tape Module"
        PLAYER["Player"]
        RECORDER["Recorder"]
        METRICS["Metrics Collector"]
    end
    
    subgraph "Powerflow Module"
        NODE["Node"]
        METER["Meter"]
        TNODE["Triplex Node"]
        TMETER["Triplex Meter"]
        TRANS["Transformer"]
        LINE["Line"]
    end
    
    subgraph "Residential Module"
        HOUSE["House"]
        WH["Water Heater"]
        HVAC["HVAC System"]
    end
    
    subgraph "Generators Module"
        INV["Inverter"]
        SOLAR["Solar Panel"]
        BATT["Battery"]
    end
    
    PLAYER --> NODE
    PLAYER --> HOUSE
    PLAYER --> INV
    
    RECORDER --> NODE
    RECORDER --> METER
    RECORDER --> HOUSE
    RECORDER --> INV
    
    METRICS --> TMETER
    METRICS --> METER
    METRICS --> HOUSE
    METRICS --> WH
    METRICS --> INV
    METRICS --> TRANS
    METRICS --> LINE
```

Sources: [tape/metrics_collector.cpp:156-266](), [tape/metrics_collector_writer.cpp:486-663]()

## Conclusion

The Tape Module is a critical component of GridLAB-D that enables data input/output for simulations. It provides various tools for recording, playing back, and analyzing simulation data, making it essential for both running simulations and analyzing results. The Metrics Collector system extends these capabilities with specialized metrics collection and processing for different types of GridLAB-D objects.

---

# Page: Co-Simulation

# Co-Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/License.rtf](Resources/License.rtf)
- [Resources/Welcome.rtf](Resources/Welcome.rtf)
- [connection/fncs_msg.cpp](connection/fncs_msg.cpp)
- [connection/fncs_msg.h](connection/fncs_msg.h)
- [connection/helics_msg.cpp](connection/helics_msg.cpp)
- [connection/helics_msg.h](connection/helics_msg.h)
- [connection/varmap.cpp](connection/varmap.cpp)
- [connection/varmap.h](connection/varmap.h)
- [m4/ax_lib_superlu.m4](m4/ax_lib_superlu.m4)
- [m4/ax_lib_xerces.m4](m4/ax_lib_xerces.m4)
- [powerflow/jsondump.cpp](powerflow/jsondump.cpp)
- [powerflow/jsondump.h](powerflow/jsondump.h)
- [reliability/external_events_handler.h](reliability/external_events_handler.h)
- [utilities/cleanwc](utilities/cleanwc)

</details>



This document describes the co-simulation capabilities of GridLAB-D, which allow it to interact with other simulation tools during runtime. Co-simulation enables GridLAB-D to exchange data with external simulators, creating integrated multi-domain simulations.

## Purpose and Scope

The co-simulation functionality in GridLAB-D provides interfaces for data exchange with external simulation tools. This page covers:

1. The architecture of GridLAB-D's co-simulation interfaces
2. Available co-simulation connectors (HELICS and FNCS)
3. Configuration and usage of co-simulation objects
4. Data exchange mechanisms and message formats

For information about general data I/O capabilities, see [Data I/O and Integration](#6).

## Co-Simulation Architecture

GridLAB-D implements co-simulation through the Connection module, which provides a standardized interface for external communications. The module includes specialized message objects for different co-simulation frameworks.

### High-Level Architecture

```mermaid
graph TD
    subgraph "GridLAB-D"
        GLD["GridLAB-D Core"]
        CONN["Connection Module"]
        HELICS["HELICS Message Interface"]
        FNCS["FNCS Message Interface"]
        VARMAP["Variable Mapping"]
    end
    
    subgraph "External Simulators"
        SIM1["External Simulator 1"]
        SIM2["External Simulator 2"]
        SIM3["External Simulator 3"]
    end
    
    subgraph "Co-Simulation Middleware"
        HELICS_BUS["HELICS Bus"]
        FNCS_BUS["FNCS Bus"]
    end
    
    GLD --> CONN
    CONN --> HELICS
    CONN --> FNCS
    HELICS --> VARMAP
    FNCS --> VARMAP
    
    HELICS --> HELICS_BUS
    FNCS --> FNCS_BUS
    
    HELICS_BUS --> SIM1
    HELICS_BUS --> SIM2
    FNCS_BUS --> SIM3
```

Sources: [connection/helics_msg.h:1-238](), [connection/fncs_msg.h:1-173](), [connection/varmap.h:1-136]()

### Connection Module Components

The Connection module provides the infrastructure for co-simulation through several key components:

```mermaid
classDiagram
    class gld_object {
        +create()
        +init()
        +precommit()
        +sync()
        +commit()
    }
    
    class varmap {
        -map: VARMAP*
        +add(char* spec, COMMUNICATIONTYPE comtype)
        +resolve()
        +getfirst()
        +getnext()
    }
    
    class VARMAP {
        +char* local_name
        +char* remote_name
        +DATAEXCHANGEDIRECTION dir
        +gld_property* obj
        +COMMUNICATIONTYPE ctype
        +char threshold[1024]
        +last_value_buffer* last_value
    }
    
    class helics_msg {
        +string* federate_configuration_file
        +vector~helics_value_subscription*~ subscriptions
        +vector~helics_value_publication*~ publications
        +configure(char* value)
        +publishVariables()
        +subscribeVariables()
        +publishJsonVariables()
        +subscribeJsonVariables()
    }
    
    class fncs_msg {
        +string* port
        +string* hostname
        +char1024 configFile
        +configure(char* value)
        +publishVariables(varmap* wmap)
        +subscribeVariables(varmap* rmap)
        +publishJsonVariables()
        +subscribeJsonVariables()
    }
    
    gld_object <|-- helics_msg
    gld_object <|-- fncs_msg
    helics_msg --> varmap
    fncs_msg --> varmap
    varmap --> VARMAP
```

Sources: [connection/helics_msg.h:176-235](), [connection/fncs_msg.h:92-170](), [connection/varmap.h:108-119]()

## Co-Simulation Frameworks

GridLAB-D currently supports two co-simulation frameworks:

1. **HELICS (Hierarchical Engine for Large-scale Infrastructure Co-Simulation)**: A newer, more feature-rich co-simulation framework developed by PNNL, LLNL, and NREL.
2. **FNCS (Framework for Network Co-Simulation)**: An earlier co-simulation framework developed by PNNL.

### HELICS Integration

HELICS provides a flexible, scalable co-simulation framework that supports multiple message types and communication patterns. GridLAB-D integrates with HELICS through the `helics_msg` object.

```mermaid
graph TD
    subgraph "GridLAB-D"
        GLD["GridLAB-D Core"]
        HELICS_MSG["helics_msg Object"]
        PROPS["GridLAB-D Properties"]
    end
    
    subgraph "HELICS"
        FEDERATE["HELICS Federate"]
        subgraph "Communication Interfaces"
            PUB["Publications"]
            SUB["Subscriptions"]
            EP["Endpoints"]
        end
        BROKER["HELICS Broker"]
    end
    
    subgraph "External Federates"
        FED1["External Federate 1"]
        FED2["External Federate 2"]
    end
    
    GLD --> HELICS_MSG
    HELICS_MSG --> PROPS
    HELICS_MSG --> FEDERATE
    FEDERATE --> PUB
    FEDERATE --> SUB
    FEDERATE --> EP
    PUB --> BROKER
    SUB --> BROKER
    EP --> BROKER
    BROKER --> FED1
    BROKER --> FED2
```

Sources: [connection/helics_msg.cpp:49-721](), [connection/helics_msg.h:83-169]()

#### HELICS Message Types

HELICS supports two primary message types in GridLAB-D:

1. **GENERAL**: Simple topic/value pairs for direct property mapping
2. **JSON**: Bundled JSON-formatted messages for more complex data structures

#### HELICS Data Exchange Classes

The HELICS integration uses several specialized classes to manage different types of data exchange:

| Class | Purpose |
|-------|---------|
| `helics_value_publication` | Manages outgoing value publications |
| `helics_value_subscription` | Manages incoming value subscriptions |
| `helics_endpoint_publication` | Manages outgoing endpoint messages |
| `helics_endpoint_subscription` | Manages incoming endpoint messages |
| `json_helics_value_publication` | Manages outgoing JSON publications |
| `json_helics_value_subscription` | Manages incoming JSON subscriptions |

Sources: [connection/helics_msg.h:84-168]()

### FNCS Integration

FNCS provides a simpler co-simulation framework focused on power system simulations. GridLAB-D integrates with FNCS through the `fncs_msg` object.

```mermaid
graph TD
    subgraph "GridLAB-D"
        GLD["GridLAB-D Core"]
        FNCS_MSG["fncs_msg Object"]
        PROPS["GridLAB-D Properties"]
        VARMAP["Variable Mapping"]
    end
    
    subgraph "FNCS"
        BROKER["FNCS Broker"]
        ZPL["ZPL Configuration"]
    end
    
    subgraph "External Simulators"
        SIM1["External Simulator 1"]
        SIM2["External Simulator 2"]
    end
    
    GLD --> FNCS_MSG
    FNCS_MSG --> PROPS
    FNCS_MSG --> VARMAP
    FNCS_MSG --> ZPL
    ZPL --> BROKER
    BROKER --> SIM1
    BROKER --> SIM2
```

Sources: [connection/fncs_msg.cpp:49-553](), [connection/fncs_msg.h:92-170]()

#### FNCS Message Types

FNCS supports two message types in GridLAB-D:

1. **GENERAL**: Simple topic/value pairs for direct property mapping
2. **JSON**: Bundled JSON-formatted messages for more complex data structures

## Co-Simulation Lifecycle

The co-simulation process follows a specific lifecycle that integrates with GridLAB-D's simulation phases.

```mermaid
sequenceDiagram
    participant GLD as GridLAB-D Core
    participant MSG as Message Object
    participant FED as Co-Sim Federate
    participant EXT as External Simulator
    
    GLD->>MSG: create()
    GLD->>MSG: init()
    MSG->>FED: Initialize
    FED->>EXT: Register
    
    loop Simulation Time Steps
        GLD->>MSG: precommit()
        MSG->>FED: Publish Data
        MSG->>FED: Request Time
        FED->>EXT: Exchange Data
        FED->>MSG: Return Approved Time
        MSG->>GLD: Return Next Time Step
        
        GLD->>MSG: sync()
        MSG->>FED: Publish Data
        
        GLD->>MSG: commit()
        MSG->>FED: Publish Data
    end
    
    GLD->>MSG: finalize()
    MSG->>FED: Finalize
    FED->>EXT: Disconnect
```

Sources: [connection/helics_msg.cpp:130-756](), [connection/fncs_msg.cpp:320-902]()

### Time Synchronization

Co-simulation requires careful time synchronization between GridLAB-D and external simulators. Both HELICS and FNCS implement time synchronization through their respective APIs:

1. **HELICS Time Synchronization**:
   - Uses `requestTime()` to coordinate with other federates
   - Supports both event-based and time-step-based synchronization
   - Handles deltamode (sub-second) time steps

2. **FNCS Time Synchronization**:
   - Uses `time_request()` to coordinate with other simulators
   - Supports time-step-based synchronization
   - Also handles deltamode time steps

Sources: [connection/helics_msg.cpp:803-842](), [connection/fncs_msg.cpp:837-902]()

## Configuring Co-Simulation

### HELICS Configuration

To use HELICS co-simulation, you need to:

1. Create a `helics_msg` object in your GLM file
2. Configure it with a HELICS JSON configuration file
3. Set the message type (GENERAL or JSON)

Example configuration:

```
object helics_msg {
    name "helics_interface";
    configure "helics_config.json";
    message_type GENERAL;
}
```

The HELICS configuration file specifies the federate properties, publications, and subscriptions.

Sources: [connection/helics_msg.cpp:81-92](), [connection/helics_msg.cpp:130-479]()

### FNCS Configuration

To use FNCS co-simulation, you need to:

1. Create a `fncs_msg` object in your GLM file
2. Configure it with an FNCS configuration file or use direct configuration methods
3. Set the message type (GENERAL or JSON)

Example configuration:

```
object fncs_msg {
    name "fncs_interface";
    configure "fncs_config.txt";
    message_type GENERAL;
}
```

The FNCS configuration file contains publish/subscribe mappings and other options.

Sources: [connection/fncs_msg.cpp:212-304](), [connection/fncs_msg.cpp:320-553]()

## Data Exchange Mechanisms

### Variable Mapping

Both HELICS and FNCS use a variable mapping system to connect GridLAB-D properties to external variables. The mapping specifies:

1. The local GridLAB-D property
2. The direction of data flow (read or write)
3. The external variable name or topic

```mermaid
graph LR
    subgraph "GridLAB-D"
        PROP1["meter_1.voltage_A"]
        PROP2["inverter_1.power_out"]
        PROP3["controller.setpoint"]
    end
    
    subgraph "Co-Simulation Interface"
        MAP["Variable Mapping"]
    end
    
    subgraph "External Topics"
        TOPIC1["GridLAB-D/meter_1/voltage_A"]
        TOPIC2["GridLAB-D/inverter_1/power_out"]
        TOPIC3["Controller/setpoint"]
    end
    
    PROP1 -->|"->"|MAP
    PROP2 -->|"->"|MAP
    MAP -->|"<-"|PROP3
    
    MAP -->|"publish"|TOPIC1
    MAP -->|"publish"|TOPIC2
    MAP -->|"subscribe"|TOPIC3
```

Sources: [connection/varmap.cpp:13-81](), [connection/varmap.h:97-119]()

### Message Formats

GridLAB-D supports different message formats for co-simulation:

1. **Simple Value Exchange**: Direct exchange of property values
2. **JSON-Formatted Messages**: Bundled data in JSON format for more complex exchanges

#### JSON Message Format

JSON messages allow bundling multiple values in a single message, which can be more efficient for large-scale co-simulations.

Example JSON message structure:

```json
{
  "simulator_name": {
    "object1": {
      "property1": value1,
      "property2": value2
    },
    "object2": {
      "property1": value1
    }
  }
}
```

Sources: [connection/helics_msg.cpp:398-473](), [connection/fncs_msg.cpp:266-290]()

## Deltamode Co-Simulation

GridLAB-D supports sub-second (deltamode) simulations, which can also be coordinated with external simulators through co-simulation.

```mermaid
sequenceDiagram
    participant GLD as GridLAB-D Core
    participant DM as Deltamode Engine
    participant MSG as Message Object
    participant FED as Co-Sim Federate
    
    GLD->>DM: Enter Deltamode
    DM->>MSG: deltaInterUpdate(0)
    MSG->>FED: Publish Variables
    MSG->>FED: Subscribe Variables
    
    DM->>MSG: deltaInterUpdate(1)
    MSG->>FED: Publish Variables
    MSG->>FED: Subscribe Variables
    
    DM->>MSG: deltaInterUpdate(2)
    MSG->>FED: Publish Variables
    MSG->>FED: Subscribe Variables
    
    DM->>MSG: deltaInterUpdate(3)
    MSG->>FED: Publish Variables
    MSG->>FED: Subscribe Variables
    
    DM->>MSG: deltaInterUpdate(4)
    MSG->>FED: Publish Variables
    
    DM->>MSG: deltaClockUpdate()
    MSG->>FED: Request Time
    FED->>MSG: Return Approved Time
    
    DM->>GLD: Exit Deltamode
```

Sources: [connection/helics_msg.cpp:758-842](), [connection/fncs_msg.cpp:738-865]()

## Error Handling and Cleanup

Both HELICS and FNCS implementations include error handling and cleanup mechanisms to ensure proper termination of co-simulation.

```mermaid
graph TD
    subgraph "Normal Termination"
        END["Simulation End"]
        FINAL["finalize()"]
        CLEAN["Cleanup Resources"]
    end
    
    subgraph "Error Termination"
        ERR["Error Detected"]
        DIE["send_die()"]
        ERR_MSG["Send Error Message"]
        ERR_CLEAN["Emergency Cleanup"]
    end
    
    END --> FINAL
    FINAL --> CLEAN
    
    ERR --> DIE
    DIE --> ERR_MSG
    ERR_MSG --> ERR_CLEAN
```

Sources: [connection/helics_msg.cpp:96-128](), [connection/fncs_msg.cpp:306-318]()

## Comparison of HELICS and FNCS

| Feature | HELICS | FNCS |
|---------|--------|------|
| Configuration | JSON-based | Text-based |
| Message Types | Value, Endpoint | Value |
| JSON Support | Yes | Yes |
| Deltamode Support | Yes | Yes |
| Time Synchronization | Hierarchical | Centralized |
| Scalability | Higher | Lower |
| Complexity | More complex | Simpler |

Sources: [connection/helics_msg.h:171-174](), [connection/fncs_msg.h:66-77]()

## Conclusion

GridLAB-D's co-simulation capabilities enable integration with a wide range of external simulators through either HELICS or FNCS. This allows for complex multi-domain simulations that can model interactions between power systems and other domains such as communication networks, markets, or building systems.

The choice between HELICS and FNCS depends on the specific requirements of your simulation, with HELICS offering more features and scalability, while FNCS provides a simpler interface for basic co-simulation needs.

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mysql/Makefile.mk](mysql/Makefile.mk)
- [mysql/autotest/test_mysql_recorder_properties.glm](mysql/autotest/test_mysql_recorder_properties.glm)
- [mysql/collector.cpp](mysql/collector.cpp)
- [mysql/collector.h](mysql/collector.h)
- [mysql/database.cpp](mysql/database.cpp)
- [mysql/database.h](mysql/database.h)
- [mysql/group_recorder.cpp](mysql/group_recorder.cpp)
- [mysql/group_recorder.h](mysql/group_recorder.h)
- [mysql/init.cpp](mysql/init.cpp)
- [mysql/main.cpp](mysql/main.cpp)
- [mysql/player.cpp](mysql/player.cpp)
- [mysql/player.h](mysql/player.h)
- [mysql/query_engine.cpp](mysql/query_engine.cpp)
- [mysql/query_engine.h](mysql/query_engine.h)
- [mysql/recorder.cpp](mysql/recorder.cpp)
- [mysql/recorder.h](mysql/recorder.h)
- [mysql/table_manager.cpp](mysql/table_manager.cpp)
- [tape/autotest/test_group_recorder_1.glm](tape/autotest/test_group_recorder_1.glm)
- [tape/autotest/test_group_recorder_1_err.glm](tape/autotest/test_group_recorder_1_err.glm)
- [tape/autotest/test_group_recorder_2_err.glm](tape/autotest/test_group_recorder_2_err.glm)

</details>



This document describes the MySQL database integration capabilities in GridLAB-D, which allow simulation data to be stored in and retrieved from MySQL databases. For information about other data I/O methods, see [Data I/O and Integration](#6).

## Overview

The MySQL module provides database connectivity for GridLAB-D, enabling:

1. Recording simulation data to MySQL tables
2. Reading simulation inputs from MySQL tables
3. Collecting aggregate data from object groups
4. Managing database connections and transactions

The module supports both individual object recording and group-based recording with flexible configuration options for data formatting, table management, and query optimization.

```mermaid
graph TD
    subgraph "GridLAB-D Core"
        CORE["GridLAB-D Core"]
    end
    
    subgraph "MySQL Module"
        DB["database"]
        REC["recorder"]
        GREC["group_recorder"]
        PLAY["player"]
        COLL["collector"]
        QE["query_engine"]
        TM["table_manager"]
    end
    
    subgraph "External Database"
        MYSQL["MySQL Server"]
    end
    
    CORE --> DB
    DB --> MYSQL
    REC --> DB
    GREC --> DB
    PLAY --> DB
    COLL --> DB
    REC --> QE
    GREC --> QE
    QE --> TM
    TM --> DB
```

Sources: [mysql/database.h](), [mysql/recorder.h](), [mysql/group_recorder.h](), [mysql/player.h](), [mysql/collector.h](), [mysql/query_engine.h]()

## Key Components

### Database Connection

The `database` class is the core component that establishes and manages connections to MySQL servers. It handles schema creation, query execution, and data type conversions.

```mermaid
classDiagram
    class database {
        +char256 hostname
        +char32 username
        +char32 password
        +char256 schema
        +int32 port
        +char1024 socketname
        +int64 clientflags
        +set options
        +char1024 on_init
        +char1024 on_sync
        +char1024 on_term
        +double sync_interval
        +int32 tz_offset
        +bool uses_dst
        +bool db_initialized
        +MYSQL* get_handle()
        +bool table_exists(char* table)
        +bool query(char* query, ...)
        +MYSQL_RES* select(char* query, ...)
        +const char* get_sqltype(gld_property& p)
        +char* get_sqldata(char* buffer, size_t size, gld_property& p, gld_unit* unit)
    }
```

Sources: [mysql/database.h:62-135](), [mysql/database.cpp:33-84](), [mysql/database.cpp:106-177]()

### Data Recording

The module provides two main classes for recording data:

1. `recorder` - Records properties from a single object to a database table
2. `group_recorder` - Records properties from multiple objects (a group) to database tables

Both recorders support:
- Configurable recording intervals
- Property selection with unit conversion
- Table creation and management
- Complex number handling
- Query buffering for performance

```mermaid
classDiagram
    class recorder {
        +char1024 property
        +char32 trigger
        +char1024 table
        +char1024 group
        +char1024 recorder_name
        +char32 mode
        +int32 limit
        +double interval
        +object connection
        +set options
        +set sql_options
        +char32 datetime_fieldname
        +char32 recordid_fieldname
        +char1024 header_fieldnames
        +int32 query_buffer_limit
        +bool minified
        +char1024 custom_sql
        +int create()
        +int init(OBJECT* parent)
        +TIMESTAMP commit(TIMESTAMP t0, TIMESTAMP t1)
    }
    
    class group_recorder {
        +char1024 table
        +char1024 group_def
        +bool strict
        +bool print_units
        +bool legacy_mode
        +char256 property_name
        +int32 limit
        +bool format
        +object connection
        +set options
        +char32 mode
        +int32 query_buffer_limit
        +char32 datetime_fieldname
        +char32 recordid_fieldname
        +char1024 header_fieldnames
        +char256 complex_part
        +char256 data_type
        +int32 column_limit
        +double dInterval
        +int create()
        +int init(OBJECT* parent)
        +TIMESTAMP postsync(TIMESTAMP t0, TIMESTAMP t1)
        +int commit(TIMESTAMP t1)
    }
```

Sources: [mysql/recorder.h:51-103](), [mysql/recorder.cpp:36-103](), [mysql/group_recorder.h:40-102](), [mysql/group_recorder.cpp:38-93]()

### Query Engine

The `query_engine` and `table_manager` classes provide infrastructure for efficient database operations:

- Query buffering to reduce database round-trips
- Table splitting for handling large numbers of columns
- SQL statement construction
- Transaction management

```mermaid
classDiagram
    class query_engine {
        +query_engine(database*, int, int)
        +int query_immediate(string)
        +void set_threshold(int)
        +void set_columns(set)
        +database* get_database()
        +void set_table_root(char1024)
        +void next_table()
        +void init_tables(char32, char32, bool)
        +void inc_table_count()
        +table_manager* get_table_path()
        +char1024 get_table()
        +char1024 get_table_references()
        +void build_table_references(bool)
        +int get_table_count()
        +void set_tables_done()
    }
    
    class table_manager {
        +table_manager(database*, int, int, int, char1024*, char32, char32, bool)
        +void init_table(table_manager*)
        +bool query_table(string*)
        +table_manager* get_next_table()
        +char1024 get_table_name()
        +int add_table_header(query_engine*, stringstream&, string*, char*)
        +int add_table_header(string*, string*)
        +void flush_value_row(TIMESTAMP*)
        +void commit_state()
        +void set_done()
        +ostringstream& get_table_header_buffer()
        +ostringstream& get_insert_values_buffer()
        +vector<string*>* get_table_headers()
        +vector<char*>* get_table_units()
        +int add_insert_values(query_engine*, string*, string)
        +void set_custom_sql(string)
        +string get_custom_sql_columns()
    }
    
    query_engine --> table_manager
```

Sources: [mysql/query_engine.h:21-62](), [mysql/query_engine.h:64-114](), [mysql/query_engine.cpp:19-111](), [mysql/table_manager.cpp:17-246]()

### Data Input

The `player` class reads data from MySQL tables and applies it to object properties during simulation:

```mermaid
classDiagram
    class player {
        +char256 property
        +char1024 table
        +char32 mode
        +char8 filetype
        +object connection
        +set options
        +int create()
        +int init(OBJECT* parent)
        +int precommit(TIMESTAMP t0)
        +TIMESTAMP commit(TIMESTAMP t0, TIMESTAMP t1)
    }
```

Sources: [mysql/player.h:9-40](), [mysql/player.cpp:18-44](), [mysql/player.cpp:47-173]()

### Data Aggregation

The `collector` class aggregates data from multiple objects and stores the results in a database table:

```mermaid
classDiagram
    class collector {
        +char1024 property
        +char1024 group
        +char1024 table
        +char32 mode
        +int32 limit
        +double interval
        +object connection
        +set options
        +TIMESTAMP next_t
        +int create()
        +int init(OBJECT* parent)
        +TIMESTAMP commit(TIMESTAMP t0, TIMESTAMP t1)
    }
```

Sources: [mysql/collector.h:10-36](), [mysql/collector.cpp:17-46](), [mysql/collector.cpp:50-237]()

## Database Configuration

### Connection Parameters

The database connection is configured using the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| hostname | MySQL server hostname | 127.0.0.1 |
| username | MySQL username | gridlabd |
| password | MySQL password | (empty) |
| schema | MySQL database schema | gridlabd |
| port | MySQL server port | 3306 |
| socketname | Unix socket name (Unix only) | /var/run/mysqld/mysqld.sock |
| clientflags | MySQL client flags | CLIENT_LOCAL_FILES |
| options | Database options | (none) |
| tz_offset | Timezone offset for timestamps | 0 |
| uses_dst | Whether timestamps include DST | false |

Sources: [mysql/database.h:47-54](), [mysql/database.cpp:86-102]()

### Database Options

The following options can be set for database operations:

| Option | Description |
|--------|-------------|
| SHOWQUERY | Show SQL queries when verbose mode is on |
| NOCREATE | Prevent automatic creation of non-existent schemas |
| DROPSCHEMA | Destroy existing schemas before using them (risky) |
| OVERWRITE | Destroy existing files before output dump/backup results (risky) |

Sources: [mysql/database.h:58-61]()

## Recorder Configuration

### Basic Recorder Setup

To record data from a single object to a MySQL database:

```
object recorder {
    parent <object_name>;
    property "<property1>, <property2>, ...";
    table "<table_name>";
    connection <database_object>;
    interval <seconds>;
    mode "w";  // "w" to create new table, "a" to append
    options UNITS;  // Include units in column names
}
```

Sources: [mysql/recorder.cpp:46-70](), [mysql/recorder.cpp:89-168]()

### Group Recorder Setup

To record data from multiple objects to a MySQL database:

```
object group_recorder {
    group "groupid=<group_id>";
    property "<property_name>";
    table "<table_name>";
    connection <database_object>;
    interval <seconds>;
    mode "w";  // "w" to create new table, "a" to append
    print_units TRUE;  // Include units in output
}
```

Sources: [mysql/group_recorder.cpp:47-70](), [mysql/group_recorder.cpp:95-218]()

## Data Flow

The following diagram illustrates the data flow from GridLAB-D objects to MySQL database tables:

```mermaid
sequenceDiagram
    participant Obj as GridLAB-D Object
    participant Rec as recorder/group_recorder
    participant QE as query_engine
    participant TM as table_manager
    participant DB as database
    participant SQL as MySQL Server
    
    Obj->>Rec: Property values
    Rec->>QE: Format data
    QE->>TM: Manage tables
    TM->>DB: Buffer queries
    DB->>SQL: Execute SQL
    
    Note over Rec,QE: At each interval
    Note over QE,TM: Handles column limits
    Note over TM,DB: Buffers for performance
    Note over DB,SQL: Manages connection
```

Sources: [mysql/recorder.cpp:384-575](), [mysql/group_recorder.cpp:526-665](), [mysql/query_engine.cpp:44-76](), [mysql/table_manager.cpp:175-245]()

## Table Structure

### Standard Table Format

Tables created by recorders have the following structure:

| Column | Type | Description |
|--------|------|-------------|
| id | INT AUTO_INCREMENT | Primary key |
| t | DATETIME | Timestamp of the recorded data |
| property1 | DOUBLE/VARCHAR/etc. | Value of the first property |
| property1_units | CHAR(10) | Units of the first property (if UNITS option is used) |
| property2 | DOUBLE/VARCHAR/etc. | Value of the second property |
| ... | ... | ... |

Sources: [mysql/recorder.cpp:317-338](), [mysql/group_recorder.cpp:459-474]()

### Complex Number Handling

Complex properties can be recorded with different components:

| Component | Description |
|-----------|-------------|
| REAL | Real part of the complex number |
| IMAG | Imaginary part of the complex number |
| MAG | Magnitude of the complex number |
| ANG | Angle in degrees |
| ANG_RAD | Angle in radians |

Sources: [mysql/group_recorder.cpp:310-326](), [mysql/group_recorder.cpp:356-405]()

## Performance Considerations

### Query Buffering

Both recorder types use query buffering to improve performance:

1. Data is collected at each interval
2. Values are stored in memory buffers
3. When the buffer reaches a threshold, data is written to the database
4. All remaining data is flushed at the end of the simulation

The `query_buffer_limit` parameter controls the number of queries to buffer before writing to the database.

Sources: [mysql/recorder.cpp:384-425](), [mysql/table_manager.cpp:175-245]()

### Column Limits

MySQL has a limit on the number of columns per table. The `group_recorder` class handles this by:

1. Automatically splitting tables when the column limit is reached
2. Creating reference tables to track which properties are in which tables
3. Managing queries across multiple tables

The `column_limit` parameter controls the maximum number of columns per table (default 200).

Sources: [mysql/group_recorder.cpp:57-58](), [mysql/table_manager.cpp:92-96]()

## Error Handling

The MySQL module provides several error handling mechanisms:

1. Exception throwing for critical errors
2. Warning messages for non-critical issues
3. Strict mode option for group recorders to stop simulation on errors
4. Verbose logging of SQL operations when enabled

Sources: [mysql/database.cpp:412-416](), [mysql/group_recorder.cpp:130-139](), [mysql/group_recorder.cpp:157-166]()

## Example Usage

### Basic Database Connection

```
object database {
    hostname "localhost";
    username "gridlabd";
    password "mypassword";
    schema "simulation_results";
    port 3306;
}
```

### Single Object Recorder

```
object recorder {
    parent meter_1;
    property "voltage_A.real, voltage_A.imag, voltage_B, voltage_C";
    table "meter_voltages";
    interval 60;
    mode "w";
    options UNITS;
    query_buffer_limit 500;
}
```

### Group Recorder

```
object group_recorder {
    group "groupid=meter_group";
    property "measured_voltage_A";
    table "group_voltages";
    interval 300;
    mode "w";
    print_units TRUE;
    complex_part "REAL|IMAG|MAG";
    query_buffer_limit 1000;
    column_limit 200;
}
```

Sources: [mysql/autotest/test_mysql_recorder_properties.glm:6-227]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assert/autotest/test_assert.glm](assert/autotest/test_assert.glm)
- [assert/complex_assert.cpp](assert/complex_assert.cpp)
- [assert/complex_assert.h](assert/complex_assert.h)
- [assert/double_assert.cpp](assert/double_assert.cpp)
- [assert/double_assert.h](assert/double_assert.h)
- [assert/enum_assert.cpp](assert/enum_assert.cpp)
- [assert/enum_assert.h](assert/enum_assert.h)
- [powerflow/autotest/test_capacitor_default_remote_sense_node.glm](powerflow/autotest/test_capacitor_default_remote_sense_node.glm)
- [python/gridspice/__init__.py](python/gridspice/__init__.py)
- [python/gridspice/element/__init__.py](python/gridspice/element/__init__.py)
- [python/gridspice/element/elementBase.py](python/gridspice/element/elementBase.py)
- [python/gridspice/element/powerflow/__init__.py](python/gridspice/element/powerflow/__init__.py)
- [validate.py](validate.py)
- [validate_dev.py](validate_dev.py)

</details>



This document describes the testing and validation framework in GridLAB-D, which is used to ensure model correctness and verify simulation results. The framework includes both automated testing tools and assertion mechanisms that can be embedded within simulation models.

## Overview

The GridLAB-D testing and validation framework consists of two main components:

1. **Validation Scripts** - Python scripts that automate the execution of test cases and validate their results
2. **Assertion Module** - A module that provides objects for validating simulation values during runtime

Together, these components enable both automated regression testing and in-simulation validation of model behavior.

Sources: [validate.py:1-344](), [assert/double_assert.cpp:1-335](), [assert/complex_assert.cpp:1-619]()

## Validation Framework Architecture

The validation framework is designed to automatically locate and run test files, then report on their success or failure. It works by searching for test files in designated directories and executing them with GridLAB-D.

```mermaid
flowchart TD
    subgraph "Validation System"
        VS["Validation Script"]
        AT["Autotest Directories"]
        TF["Test Files"]
        GLD["GridLAB-D Executable"]
        RES["Results Analysis"]
        REP["Report Generation"]
    end

    subgraph "Assert Module"
        AM["Assert Module"]
        DA["Double Assert"]
        CA["Complex Assert"]
        EA["Enum Assert"]
    end

    VS --> AT
    AT --> TF
    VS --> GLD
    TF --> GLD
    GLD --> RES
    RES --> REP
    
    GLD --> AM
    AM --> DA
    AM --> CA
    AM --> EA
```

Sources: [validate.py:41-338](), [assert/double_assert.cpp:16-19](), [assert/complex_assert.cpp:17-20](), [assert/enum_assert.cpp:17-19]()

## Validation Scripts

GridLAB-D includes Python scripts that automate the testing process. The primary script is `validate.py`, which:

1. Searches for directories named "autotest"
2. Locates test files within these directories (files starting with "test_" and ending with ".glm")
3. Executes each test file with GridLAB-D
4. Analyzes the results to determine success or failure
5. Generates a report of passing and failing tests

### Test File Naming Conventions

Test files follow specific naming conventions to indicate expected behavior:

| Pattern | Expected Behavior |
|---------|------------------|
| test_*.glm | Normal test, expected to converge |
| test_*_err*.glm or test_err_*.glm | Expected to fail to converge |
| test_*_exc*.glm or test_exc_*.glm | Expected to cause an exception |
| test_*_opt*.glm or test_opt_*.glm | Optional test, failures not counted |

Sources: [validate.py:25-30](), [validate.py:151-300]()

### Validation Process Flow

The validation script follows this process:

```mermaid
flowchart TD
    A["Start Validation"] --> B["Parse Command Line Arguments"]
    B --> C["Find Autotest Directories"]
    C --> D["Locate Test Files"]
    D --> E["For Each Test File"]
    E --> F["Create Test Directory"]
    F --> G["Copy Test File"]
    G --> H["Run GridLAB-D"]
    H --> I["Analyze Results"]
    I --> J["Check Naming Convention"]
    J --> K{"Test Passed?"}
    K -->|"Yes"| L["Record Success"]
    K -->|"No"| M["Record Failure"]
    L --> N["Next Test File"]
    M --> N
    N --> O{"More Files?"}
    O -->|"Yes"| E
    O -->|"No"| P["Generate Report"]
    P --> Q["Exit with Error Count"]
```

Sources: [validate.py:42-241](), [validate.py:312-337]()

### Command Line Options

The validation script supports several command line options:

| Option | Description |
|--------|-------------|
| --32 | Run 32-bit build of executable (Windows only) |
| -c, --clean | Remove test directories without running tests |
| -d, --debug | Use debug build of GridLAB-D |
| -h, --help | Display help message |
| -i=DIR, --idir=DIR | Set installation directory (Linux only) |
| -r, --recompile-dll | Force recompilation of DLLs |
| -s, --suppress-opt | Suppress output of failing optional tests |
| -v, --verbose | Display additional messages for passing tests |
| -T=N | Use N threads for testing |

Sources: [validate.py:11-38](), [validate.py:65-90]()

## Assert Module

The Assert module provides objects that can be embedded within GridLAB-D models to validate simulation results during runtime. These objects monitor specified properties and compare them against expected values, failing the simulation if the validation fails.

### Assert Types

The module includes several types of assertion objects:

| Assert Type | Description |
|-------------|-------------|
| double_assert | Validates double (floating point) values |
| complex_assert | Validates complex values (magnitude, angle, real, imaginary) |
| enum_assert | Validates enumeration values |

Sources: [assert/double_assert.cpp:1-6](), [assert/complex_assert.cpp:1-7](), [assert/enum_assert.cpp:1-6]()

### Assert Object Structure

```mermaid
classDiagram
    class gld_object {
        <<base class>>
    }
    
    class double_assert {
        +enum status
        +char1024 target
        +double value
        +enum once
        +double once_value
        +enum within_mode
        +double within
        +create()
        +init()
        +commit()
    }
    
    class complex_assert {
        +enum status
        +char1024 target
        +complex value
        +enum operation
        +enum once
        +complex once_value
        +double within
        +create()
        +init()
        +commit()
    }
    
    class enum_assert {
        +enum status
        +char1024 target
        +int32 value
        +create()
        +init()
        +commit()
    }
    
    gld_object <|-- double_assert
    gld_object <|-- complex_assert
    gld_object <|-- enum_assert
```

Sources: [assert/double_assert.h:15-40](), [assert/complex_assert.h:16-42](), [assert/enum_assert.h:15-33]()

### Double Assert

The `double_assert` object validates double-precision floating point values. It compares a target property against an expected value with a specified tolerance.

Key properties include:

| Property | Description |
|----------|-------------|
| status | ASSERT_TRUE, ASSERT_FALSE, or ASSERT_NONE |
| target | Property to validate |
| value | Expected value |
| within | Tolerance for comparison |
| within_mode | WITHIN_VALUE (absolute) or WITHIN_RATIO (relative) |
| once | Flag to perform assertion only once |

Sources: [assert/double_assert.cpp:35-62](), [assert/double_assert.cpp:139-167]()

### Complex Assert

The `complex_assert` object validates complex values. It can compare the real part, imaginary part, magnitude, or angle of a complex value.

Key properties include:

| Property | Description |
|----------|-------------|
| status | ASSERT_TRUE, ASSERT_FALSE, or ASSERT_NONE |
| target | Property to validate |
| value | Expected complex value |
| operation | FULL, REAL, IMAGINARY, MAGNITUDE, or ANGLE |
| within | Tolerance for comparison |
| once | Flag to perform assertion only once |

Sources: [assert/complex_assert.cpp:36-67](), [assert/complex_assert.cpp:127-225]()

### Enum Assert

The `enum_assert` object validates enumeration values. It compares a target enumeration property against an expected value.

Key properties include:

| Property | Description |
|----------|-------------|
| status | ASSERT_TRUE, ASSERT_FALSE, or ASSERT_NONE |
| target | Property to validate |
| value | Expected enumeration value |

Sources: [assert/enum_assert.cpp:35-52](), [assert/enum_assert.cpp:84-117]()

## Using Assertions in Models

Assertions can be embedded directly in GridLAB-D model files to validate simulation results. Here's an example of how to use assertions in a model:

```
object capacitor {
    phases ABC;
    name CAP1;
    parent load4;
    control VAR;
    // ... other properties ...
    
    object enum_assert {
        in '2000-01-01 00:00:02';
        target "switchA";
        value 1;
        status ASSERT_TRUE;
    };
}
```

This example validates that the `switchA` property of the capacitor object equals 1 at the specified time.

Sources: [powerflow/autotest/test_capacitor_default_remote_sense_node.glm:152-158](), [assert/autotest/test_assert.glm:41-75]()

### Assertion Behavior

When an assertion fails, it triggers an error that halts the simulation. The error message includes:

1. The name of the object being validated
2. The property being checked
3. The actual value
4. The expected value
5. The tolerance (for double and complex assertions)

For example:

```
ERROR: Assert failed on load4: switchA 0 did not match 1
```

Sources: [assert/double_assert.cpp:144-146](), [assert/complex_assert.cpp:138-148](), [assert/enum_assert.cpp:103-105]()

## Automated Testing Process

The automated testing process in GridLAB-D follows these steps:

1. **Test Discovery**: The validation script searches for test files in autotest directories
2. **Test Execution**: Each test file is copied to a temporary directory and executed
3. **Result Analysis**: The script analyzes the exit code and output of GridLAB-D
4. **Reporting**: A summary of passing and failing tests is generated

```mermaid
sequenceDiagram
    participant VS as "Validation Script"
    participant FS as "File System"
    participant GLD as "GridLAB-D"
    participant AM as "Assert Module"
    
    VS->>FS: Search for autotest directories
    FS-->>VS: Return directory list
    VS->>FS: Find test_*.glm files
    FS-->>VS: Return file list
    
    loop For each test file
        VS->>FS: Create test directory
        VS->>FS: Copy test file
        VS->>GLD: Execute test file
        
        alt Test contains assertions
            GLD->>AM: Initialize assertions
            GLD->>AM: Check assertions during simulation
            AM-->>GLD: Return assertion results
        end
        
        GLD-->>VS: Return exit code and output
        VS->>VS: Analyze results
    end
    
    VS->>VS: Generate report
```

Sources: [validate.py:134-304](), [validate.py:312-337]()

## Integration with CI/CD

The validation framework is designed to be integrated with continuous integration and continuous deployment (CI/CD) pipelines. The script returns a non-zero exit code if any non-optional tests fail, making it suitable for automated testing in CI/CD environments.

Key features for CI/CD integration:

1. **Exit Code**: The script returns the count of failing tests as its exit code
2. **Structured Output**: The script generates structured output that can be parsed by CI/CD tools
3. **Optional Tests**: Tests marked as optional do not affect the exit code, allowing for experimental features

Sources: [validate.py:326-337]()

## Best Practices for Testing

When creating tests for GridLAB-D, follow these best practices:

1. **Use Naming Conventions**: Follow the naming conventions to indicate expected behavior
2. **Include Assertions**: Embed assertions in models to validate specific behaviors
3. **Test Edge Cases**: Create tests for boundary conditions and edge cases
4. **Isolate Tests**: Each test should focus on a specific feature or behavior
5. **Document Tests**: Include comments explaining the purpose and expected behavior of each test

Sources: [powerflow/autotest/test_capacitor_default_remote_sense_node.glm:1-193](), [assert/autotest/test_assert.glm:1-401]()

## Conclusion

The testing and validation framework in GridLAB-D provides robust tools for ensuring model correctness and verifying simulation results. By combining automated testing scripts with in-simulation assertions, developers and users can have confidence in the accuracy and reliability of their models.

For more information about specific assertion types and their usage, see the [Assertion Framework](#7.1) page. For details on validation scripts and automated testing, see the [Validation Scripts](#7.2) page.

---

# Page: Assertion Framework

# Assertion Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assert/autotest/test_assert.glm](assert/autotest/test_assert.glm)
- [assert/complex_assert.cpp](assert/complex_assert.cpp)
- [assert/complex_assert.h](assert/complex_assert.h)
- [assert/double_assert.cpp](assert/double_assert.cpp)
- [assert/double_assert.h](assert/double_assert.h)
- [assert/enum_assert.cpp](assert/enum_assert.cpp)
- [assert/enum_assert.h](assert/enum_assert.h)
- [powerflow/autotest/test_capacitor_default_remote_sense_node.glm](powerflow/autotest/test_capacitor_default_remote_sense_node.glm)

</details>



The Assertion Framework in GridLAB-D provides a mechanism for validating simulation results against expected values. It allows users to define assertions that compare properties of objects during simulation to specified values, ensuring that the simulation behaves as expected. This framework is particularly useful for testing and validation purposes, helping to identify when simulation results deviate from expected outcomes.

## Overview

The Assertion Framework consists of three primary assertion types that can be used to validate different data types in GridLAB-D:

1. Double assertions - for validating double-precision floating-point values
2. Complex assertions - for validating complex number values
3. Enumeration assertions - for validating enumeration values

Each assertion type monitors a specified property of an object and compares it to a reference value using defined criteria. If the assertion fails, the simulation can be halted with an error message, allowing users to identify and address issues in their models.

```mermaid
graph TD
    subgraph "Assertion Framework"
        ASSERT["Assert Module"]
        DOUBLE["double_assert"]
        COMPLEX["complex_assert"]
        ENUM["enum_assert"]
    end
    
    subgraph "GridLAB-D Core"
        CORE["Core Framework"]
        PROP["Property System"]
        OBJ["Object Management"]
        EXEC["Execution Engine"]
    end
    
    ASSERT --> DOUBLE
    ASSERT --> COMPLEX
    ASSERT --> ENUM
    
    DOUBLE --> PROP
    COMPLEX --> PROP
    ENUM --> PROP
    
    PROP --> OBJ
    OBJ --> EXEC
```

Sources: [assert/double_assert.cpp](), [assert/complex_assert.cpp](), [assert/enum_assert.cpp]()

## Assertion Types

### Double Assert

The `double_assert` class provides functionality to validate double-precision floating-point values. It compares a target property value to a specified reference value within a given tolerance.

Key properties of `double_assert`:

| Property | Type | Description |
|----------|------|-------------|
| `status` | enumeration | Determines whether the assertion should be true, false, or not checked |
| `target` | char1024 | The property to perform the assertion on |
| `value` | double | The reference value to compare against |
| `within` | double | Tolerance for the comparison |
| `within_mode` | enumeration | Method of applying tolerance (absolute or ratio) |
| `once` | enumeration | Controls whether the assertion is checked once or continuously |

The `double_assert` can operate in two modes for tolerance:
- `WITHIN_VALUE` (absolute) - The difference between the actual and expected values must be less than the `within` value
- `WITHIN_RATIO` (ratio) - The difference must be less than the `within` value multiplied by the expected value

```mermaid
flowchart TD
    START["Start double_assert check"]
    GET_TARGET["Get target property value"]
    CALC_RANGE["Calculate tolerance range"]
    CHECK_MODE{"Check assertion mode"}
    CHECK_TRUE["Check if value is within range"]
    CHECK_FALSE["Check if value is outside range"]
    PASS["Assert passed"]
    FAIL["Assert failed - halt simulation"]
    SKIP["Skip assertion check"]
    
    START --> GET_TARGET
    GET_TARGET --> CALC_RANGE
    CALC_RANGE --> CHECK_MODE
    
    CHECK_MODE -->|"ASSERT_TRUE"| CHECK_TRUE
    CHECK_MODE -->|"ASSERT_FALSE"| CHECK_FALSE
    CHECK_MODE -->|"ASSERT_NONE"| SKIP
    
    CHECK_TRUE -->|"Within range"| PASS
    CHECK_TRUE -->|"Outside range"| FAIL
    
    CHECK_FALSE -->|"Outside range"| PASS
    CHECK_FALSE -->|"Within range"| FAIL
```

Sources: [assert/double_assert.cpp:67-169](), [assert/double_assert.h:15-40]()

### Complex Assert

The `complex_assert` class validates complex number values. It can check the real part, imaginary part, magnitude, or angle of a complex value against a reference value.

Key properties of `complex_assert`:

| Property | Type | Description |
|----------|------|-------------|
| `status` | enumeration | Determines whether the assertion should be true, false, or not checked |
| `target` | char1024 | The property to perform the assertion on |
| `value` | complex | The reference complex value to compare against |
| `within` | double | Tolerance for the comparison |
| `operation` | enumeration | Which aspect of the complex value to check (FULL, REAL, IMAGINARY, MAGNITUDE, ANGLE) |
| `once` | enumeration | Controls whether the assertion is checked once or continuously |

The `operation` property allows for different types of comparisons:
- `FULL` - Check both real and imaginary parts
- `REAL` - Check only the real part
- `IMAGINARY` - Check only the imaginary part
- `MAGNITUDE` - Check the magnitude (absolute value)
- `ANGLE` - Check the angle (in radians)

```mermaid
flowchart TD
    START["Start complex_assert check"]
    GET_TARGET["Get target property value"]
    CHECK_MODE{"Check assertion mode"}
    CHECK_OP{"Check operation type"}
    
    CHECK_REAL["Check real part"]
    CHECK_IMAG["Check imaginary part"]
    CHECK_MAG["Check magnitude"]
    CHECK_ANG["Check angle"]
    
    PASS["Assert passed"]
    FAIL["Assert failed - halt simulation"]
    SKIP["Skip assertion check"]
    
    START --> GET_TARGET
    GET_TARGET --> CHECK_MODE
    
    CHECK_MODE -->|"ASSERT_TRUE"| CHECK_OP
    CHECK_MODE -->|"ASSERT_FALSE"| CHECK_OP
    CHECK_MODE -->|"ASSERT_NONE"| SKIP
    
    CHECK_OP -->|"FULL/REAL"| CHECK_REAL
    CHECK_OP -->|"FULL/IMAGINARY"| CHECK_IMAG
    CHECK_OP -->|"MAGNITUDE"| CHECK_MAG
    CHECK_OP -->|"ANGLE"| CHECK_ANG
    
    CHECK_REAL --> PASS
    CHECK_REAL --> FAIL
    CHECK_IMAG --> PASS
    CHECK_IMAG --> FAIL
    CHECK_MAG --> PASS
    CHECK_MAG --> FAIL
    CHECK_ANG --> PASS
    CHECK_ANG --> FAIL
```

Sources: [assert/complex_assert.cpp:67-226](), [assert/complex_assert.h:16-42]()

### Enum Assert

The `enum_assert` class validates enumeration values. It compares a target enumeration property to a specified reference value.

Key properties of `enum_assert`:

| Property | Type | Description |
|----------|------|-------------|
| `status` | enumeration | Determines whether the assertion should be true, false, or not checked |
| `target` | char1024 | The property to perform the assertion on |
| `value` | int32 | The reference enumeration value to compare against |

The `enum_assert` is simpler than the other assertion types as it performs an exact match comparison without tolerance settings.

```mermaid
flowchart TD
    START["Start enum_assert check"]
    GET_TARGET["Get target property value"]
    CHECK_MODE{"Check assertion mode"}
    
    CHECK_TRUE{"Check if values match"}
    CHECK_FALSE{"Check if values differ"}
    
    PASS["Assert passed"]
    FAIL["Assert failed - halt simulation"]
    SKIP["Skip assertion check"]
    
    START --> GET_TARGET
    GET_TARGET --> CHECK_MODE
    
    CHECK_MODE -->|"ASSERT_TRUE"| CHECK_TRUE
    CHECK_MODE -->|"ASSERT_FALSE"| CHECK_FALSE
    CHECK_MODE -->|"ASSERT_NONE"| SKIP
    
    CHECK_TRUE -->|"Match"| PASS
    CHECK_TRUE -->|"No match"| FAIL
    
    CHECK_FALSE -->|"No match"| PASS
    CHECK_FALSE -->|"Match"| FAIL
```

Sources: [assert/enum_assert.cpp:55-118](), [assert/enum_assert.h:15-33]()

## Assertion Status and Behavior

All assertion types share common status values that control their behavior:

| Status | Description |
|--------|-------------|
| `ASSERT_TRUE` | The assertion passes if the condition is true |
| `ASSERT_FALSE` | The assertion passes if the condition is false |
| `ASSERT_NONE` | The assertion is not checked |

When an assertion fails, it triggers an error message and halts the simulation, allowing users to identify the specific condition that was violated.

```mermaid
graph TD
    subgraph "Assertion Lifecycle"
        CREATE["Create assertion object"]
        INIT["Initialize assertion parameters"]
        COMMIT["Commit function called during simulation"]
        CHECK["Check assertion condition"]
        RESULT{"Assertion result"}
        PASS["Continue simulation"]
        FAIL["Halt simulation with error"]
    end
    
    CREATE --> INIT
    INIT --> COMMIT
    COMMIT --> CHECK
    CHECK --> RESULT
    RESULT -->|"Passed"| PASS
    RESULT -->|"Failed"| FAIL
```

Sources: [assert/double_assert.cpp:87-169](), [assert/complex_assert.cpp:91-226](), [assert/enum_assert.cpp:68-118]()

## Integration with Simulation

Assertions are integrated into the GridLAB-D simulation framework through the commit function, which is called during each timestep of the simulation. For deltamode simulations, special update functions are provided to handle the smaller timesteps.

```mermaid
graph TD
    subgraph "GridLAB-D Simulation"
        INIT["Initialize simulation"]
        PRECOMMIT["Pre-commit phase"]
        COMMIT["Commit phase"]
        POSTCOMMIT["Post-commit phase"]
        NEXT["Next timestep"]
        END["End simulation"]
    end
    
    subgraph "Assertion Framework"
        ASSERT_INIT["Initialize assertions"]
        ASSERT_CHECK["Check assertions"]
        ASSERT_RESULT{"Assertion results"}
        ASSERT_PASS["Continue simulation"]
        ASSERT_FAIL["Halt simulation"]
    end
    
    INIT --> PRECOMMIT
    PRECOMMIT --> COMMIT
    COMMIT --> POSTCOMMIT
    POSTCOMMIT --> NEXT
    NEXT -->|"More timesteps"| PRECOMMIT
    NEXT -->|"Simulation complete"| END
    
    INIT --> ASSERT_INIT
    COMMIT --> ASSERT_CHECK
    ASSERT_CHECK --> ASSERT_RESULT
    ASSERT_RESULT -->|"All passed"| ASSERT_PASS
    ASSERT_RESULT -->|"Any failed"| ASSERT_FAIL
    
    ASSERT_PASS --> POSTCOMMIT
    ASSERT_FAIL --> END
```

Sources: [assert/double_assert.cpp:181-335](), [assert/complex_assert.cpp:237-619](), [assert/enum_assert.cpp:121-251]()

## Using Assertions in Models

Assertions can be added to GridLAB-D models as objects that reference a parent object whose property needs to be validated. Here's an example of how to use each assertion type:

### Double Assert Example

```
object load {
    name load1;
    phases ABC;
    voltage_A 2400.0+0.0j;
    constant_power_A 1000.0+400.0j;
    object double_assert {
        target "voltage_A.real";
        value 2395.0;
        within 10.0;
        within_mode WITHIN_VALUE;
        status ASSERT_TRUE;
    };
}
```

### Complex Assert Example

```
object node {
    name node1;
    phases ABCN;
    voltage_A 7200+0j;
    voltage_B -3600-6235j;
    voltage_C -3600+6235j;
    object complex_assert {
        target "voltage_A";
        value 7200+0j;
        within 1.0;
        operation MAGNITUDE;
        status ASSERT_TRUE;
    };
}
```

### Enum Assert Example

```
object capacitor {
    name cap1;
    phases ABC;
    switchA CLOSED;
    object enum_assert {
        target "switchA";
        value 1; // CLOSED
        status ASSERT_TRUE;
    };
}
```

Sources: [assert/autotest/test_assert.glm:37-400](), [powerflow/autotest/test_capacitor_default_remote_sense_node.glm:152-189]()

## Deltamode Support

The Assertion Framework includes special support for deltamode simulations, which operate at much smaller timesteps than the standard GridLAB-D simulation. Each assertion type has a corresponding update function for deltamode:

- `update_double_assert`
- `update_complex_assert`
- `update_enum_assert`

These functions perform the same validation as their standard counterparts but are designed to work with the deltamode timing system.

```mermaid
graph TD
    subgraph "Standard Mode"
        STD_INIT["Initialize simulation"]
        STD_COMMIT["Commit function"]
        STD_NEXT["Next timestep"]
    end
    
    subgraph "Deltamode"
        DELTA_INIT["Enter deltamode"]
        DELTA_UPDATE["Update function"]
        DELTA_ITER["Next iteration"]
        DELTA_EXIT["Exit deltamode"]
    end
    
    subgraph "Assertion Framework"
        ASSERT_STD["Standard assertion check"]
        ASSERT_DELTA["Deltamode assertion check"]
    end
    
    STD_INIT --> STD_COMMIT
    STD_COMMIT --> STD_NEXT
    STD_NEXT --> DELTA_INIT
    
    DELTA_INIT --> DELTA_UPDATE
    DELTA_UPDATE --> DELTA_ITER
    DELTA_ITER -->|"More iterations"| DELTA_UPDATE
    DELTA_ITER -->|"Deltamode complete"| DELTA_EXIT
    
    DELTA_EXIT --> STD_COMMIT
    
    STD_COMMIT --> ASSERT_STD
    DELTA_UPDATE --> ASSERT_DELTA
```

Sources: [assert/double_assert.cpp:181-335](), [assert/complex_assert.cpp:237-619](), [assert/enum_assert.cpp:121-251]()

## "Once" Mode for Assertions

Both `double_assert` and `complex_assert` support a "once" mode that allows the assertion to be checked only once or to be reset when the reference value changes. This is controlled by the `once` property:

| Once Value | Description |
|------------|-------------|
| `ONCE_FALSE` | The assertion is checked every timestep |
| `ONCE_TRUE` | The assertion is checked once, then marked as done |
| `ONCE_DONE` | The assertion has been checked and will be skipped unless the reference value changes |

This feature is useful for validating conditions that only need to be checked at specific points in the simulation rather than continuously.

Sources: [assert/double_assert.cpp:90-106](), [assert/complex_assert.cpp:94-110]()

## Summary

The Assertion Framework in GridLAB-D provides a powerful mechanism for validating simulation results against expected values. By using the three assertion types (`double_assert`, `complex_assert`, and `enum_assert`), users can define precise conditions that must be met during simulation. When these conditions are violated, the simulation halts with an error message, allowing users to identify and address issues in their models.

This framework is particularly valuable for:
- Validating model behavior during development
- Creating automated tests for GridLAB-D modules
- Ensuring that simulation results remain consistent across different versions of GridLAB-D
- Detecting unexpected changes in simulation behavior due to model modifications

The Assertion Framework integrates seamlessly with both standard simulation mode and deltamode, providing consistent validation capabilities across all simulation contexts.

---

# Page: Validation Scripts

# Validation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/gridspice/__init__.py](python/gridspice/__init__.py)
- [python/gridspice/element/__init__.py](python/gridspice/element/__init__.py)
- [python/gridspice/element/elementBase.py](python/gridspice/element/elementBase.py)
- [python/gridspice/element/powerflow/__init__.py](python/gridspice/element/powerflow/__init__.py)
- [validate.py](validate.py)
- [validate_dev.py](validate_dev.py)

</details>



## Purpose and Scope

This document describes the validation scripts used in GridLAB-D for automated testing of model files. These scripts are designed to verify that GridLAB-D models behave as expected by running test files and checking their convergence status. The validation framework helps ensure that changes to the codebase do not break existing functionality and that models continue to work correctly.

For information about the assertion framework used within models for validation, see [Assertion Framework](#7.1).

Sources: [validate.py:1-39]()

## Overview of Validation Framework

The validation framework in GridLAB-D consists of Python scripts that automatically locate and run test files, then report on their success or failure. The primary script is `validate.py`, which searches for test files in directories named "autotest" and runs GridLAB-D on each file to verify its behavior.

### Validation Process Flow

```mermaid
flowchart TD
    A["Find 'autotest' directories"] --> B["Locate test files"]
    B --> C["Create temporary directories"]
    C --> D["Copy test files to temp dirs"]
    D --> E["Run GridLAB-D on each test file"]
    E --> F["Check return values"]
    F --> G["Report results"]
    
    subgraph "Test File Types"
        H["Normal test files\n(expected to converge)"]
        I["Error test files\n(expected to fail)"]
        J["Exception test files\n(expected to not load)"]
        K["Optional test files\n(failures not counted)"]
    end
```

Sources: [validate.py:41-338]()

## Test File Naming Conventions

Test files follow specific naming conventions that determine their expected behavior:

| Prefix/Suffix | Expected Behavior | Description |
|---------------|-------------------|-------------|
| `test_*.glm` | Convergence | File should run successfully and converge |
| `*_err*.glm` or `*err_*.glm` | Non-convergence | File should run but fail to converge |
| `*_exc*.glm` or `*exc_*.glm` | Exception | File should fail to load |
| `*_opt*.glm` or `*opt_*.glm` | Optional | Failures are reported but not counted in the final error count |

The validation script uses these naming conventions to determine whether a test file behaves as expected.

Sources: [validate.py:25-30]()

## Validation Script Architecture

```mermaid
classDiagram
    class "validate.py" {
        +run_tests(argv)
        -do_help()
    }
    
    class "TestFile" {
        +path: string
        +filename: string
        +expected_behavior: string
        +is_optional: boolean
    }
    
    class "TestResult" {
        +return_value: int
        +execution_time: float
        +passed: boolean
    }
    
    "validate.py" --> "TestFile" : processes
    "TestFile" --> "TestResult" : produces
```

Sources: [validate.py:1-344]()

## Command Line Interface

The validation script provides several command-line options to control its behavior:

| Option | Description |
|--------|-------------|
| `--32` | Run 32-bit build of executable (Windows only) |
| `-c, --clean` | Remove all test directories without running tests |
| `-d, --debug` | Use debug build of GridLAB-D |
| `-h, --help` | Display help message |
| `-i=DIR, --idir=DIR` | Set installation directory (Linux only) |
| `-r, --recompile-dll` | Delete all DLLs to force recompilation |
| `-s, --suppress-opt` | Suppress output of failing optional tests |
| `-v, --verbose` | Display additional messages for passing files |
| `-T=N` | Use N threads for testing |

Sources: [validate.py:11-38]()

## Validation Process Details

### Directory Structure

The validation script searches for test files in a specific directory structure:

```mermaid
graph TD
    A["Root Directory"] --> B["Any Subdirectory"]
    B --> C["autotest/"]
    C --> D["test_*.glm"]
```

For each test file found, the script creates a temporary directory with the same name as the test file (minus the `.glm` extension) and copies the test file into it. This isolation ensures that each test runs in a clean environment.

Sources: [validate.py:134-140](), [validate.py:166-172]()

### Test Execution

The script executes GridLAB-D on each test file and captures the return value:

- Return value 0: GridLAB-D converged successfully
- Return value 1: GridLAB-D failed to load the model
- Return value 2: GridLAB-D failed to converge

Additionally, the script checks for the existence and modification time of `gridlabd.xml` to determine if an error occurred during execution.

Sources: [validate.py:194-215]()

### Result Interpretation

The script interprets the results based on the test file naming convention and the return value:

```mermaid
flowchart TD
    A["Run test file"] --> B{"Check file name"}
    
    B -->|"Normal test"| C{"Return value?"}
    C -->|"0"| D["SUCCESS: Converged as expected"]
    C -->|"2"| E["ERROR: Failed to converge"]
    C -->|"1"| F["EXCEPTION: Failed to load"]
    
    B -->|"Error test"| G{"Return value?"}
    G -->|"0"| H["ERROR: Converged when it shouldn't"]
    G -->|"2"| I["SUCCESS: Failed to converge as expected"]
    G -->|"1"| J["EXCEPTION: Failed to load"]
    
    B -->|"Exception test"| K{"Return value?"}
    K -->|"0"| L["ERROR: Loaded when it shouldn't"]
    K -->|"1"| M["SUCCESS: Failed to load as expected"]
    
    N["Optional flag modifies error reporting"]
```

Sources: [validate.py:216-300]()

## Return Values and Error Reporting

The validation script returns the total number of non-optional test files that did not behave as expected. This includes both errors (unexpected convergence or non-convergence) and exceptions (unexpected loading failures).

The script provides detailed output about which files failed and why, including:
- The file path and name
- The expected behavior
- The actual behavior
- The execution time

Sources: [validate.py:313-337]()

## Integration with Build System

The validation script is designed to work with different build configurations and platforms:

- On Windows, it can use either 32-bit or 64-bit builds, and either debug or release configurations
- On Linux, it requires specifying the installation directory containing the GridLAB-D executable and library files

The script sets the appropriate environment variables (`PATH` and `GLPATH`) based on the platform and configuration.

Sources: [validate.py:102-127]()

## Example Usage

To run validation tests on all test files in the current directory and its subdirectories:

```
python validate.py
```

To run validation tests on a specific directory:

```
python validate.py /path/to/directory
```

To clean up all test directories without running tests:

```
python validate.py --clean
```

To use the debug build and run with verbose output:

```
python validate.py --debug --verbose
```

Sources: [validate.py:11-38]()

## Legacy Validation Script

There is also a legacy validation script called `validate_dev.py` that provides similar functionality but with fewer options and different output formatting. This script is maintained for backward compatibility but new development should use `validate.py`.

Sources: [validate_dev.py:1-248]()

## Best Practices for Creating Test Files

When creating test files for validation:

1. Place test files in a directory named "autotest"
2. Name test files with the prefix "test_" and the extension ".glm"
3. Use the appropriate naming convention to indicate expected behavior:
   - Normal test files: `test_name.glm`
   - Error test files: `test_err_name.glm` or `test_name_err.glm`
   - Exception test files: `test_exc_name.glm` or `test_name_exc.glm`
   - Optional test files: `test_opt_name.glm` or `test_name_opt.glm`
4. Keep test files focused on testing specific functionality
5. Include comments in the test file explaining what is being tested

Sources: [validate.py:25-30]()

## Conclusion

The validation scripts provide an automated way to test GridLAB-D models and ensure they behave as expected. By following the naming conventions and directory structure, developers can create test files that are automatically discovered and run by the validation framework. This helps maintain the quality and reliability of the GridLAB-D codebase as it evolves.

---

# Page: Climate Module

# Climate Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [climate/autotest/test_csvreader_elev.glm](climate/autotest/test_csvreader_elev.glm)
- [climate/autotest/weather_elev.csv](climate/autotest/weather_elev.csv)
- [climate/climate.cpp](climate/climate.cpp)
- [climate/climate.h](climate/climate.h)
- [climate/csv_reader.cpp](climate/csv_reader.cpp)
- [climate/csv_reader.h](climate/csv_reader.h)
- [climate/init.cpp](climate/init.cpp)
- [climate/solar_angles.h](climate/solar_angles.h)
- [climate/weather.cpp](climate/weather.cpp)
- [climate/weather.h](climate/weather.h)
- [climate/weather_reader.cpp](climate/weather_reader.cpp)
- [climate/weather_reader.h](climate/weather_reader.h)

</details>



The Climate Module in GridLAB-D provides weather data and solar calculations for power distribution simulations. It handles weather data input from various sources, calculates solar radiation on different surfaces, and supports cloud modeling for more realistic solar generation scenarios.

## Purpose and Scope

This document describes the Climate Module's architecture, components, and functionality. It covers:
- Weather data sources and formats (TMY2, TMY3, CSV)
- Solar position and radiation calculations
- Cloud modeling capabilities
- Integration with other GridLAB-D modules

For information about how the Climate Module interacts with the Residential Module, see [Residential Module](#3).

## Architecture Overview

The Climate Module consists of several key components that work together to provide weather data and solar calculations to other modules in GridLAB-D.

```mermaid
graph TD
    subgraph "Climate Module"
        Climate["climate class"]
        TMY2["tmy2_reader"]
        CSV["csv_reader"]
        Weather["weather class"]
        SolarAngles["SolarAngles"]
        CloudModel["Cloud Model"]
    end

    subgraph "External Interfaces"
        PowerFlow["Powerflow Module"]
        Residential["Residential Module"]
        Generators["Generators Module"]
    end

    Climate --> TMY2
    Climate --> CSV
    Climate --> SolarAngles
    Climate --> CloudModel
    CSV --> Weather
    
    Climate --> PowerFlow
    Climate --> Residential
    Climate --> Generators
    
    TMY2 -.-> Climate
    CSV -.-> Climate
    SolarAngles -.-> Climate
```

Sources: [climate/climate.h:9-272](), [climate/climate.cpp:514-972]()

## Core Components

### Climate Class

The `climate` class is the primary interface for the module. It manages weather data, calculates solar radiation, and provides weather information to other modules.

Key properties include:
- Temperature, humidity, pressure
- Solar radiation (direct, diffuse, global)
- Wind speed and direction
- Cloud model parameters

Key methods include:
- Solar radiation calculations
- Weather data retrieval
- Cloud pattern generation and application

```mermaid
classDiagram
    class climate {
        +double temperature
        +double humidity
        +double solar_flux[9]
        +double solar_direct
        +double solar_diffuse
        +double solar_global
        +double wind_speed
        +double wind_dir
        +double pressure
        +double rainfall
        +double snowdepth
        +char32 city
        +char1024 tmyfile
        +int create()
        +int init(OBJECT *parent)
        +TIMESTAMP presync(TIMESTAMP t0)
        +int get_solar_for_location()
    }
```

Sources: [climate/climate.h:179-272](), [climate/climate.cpp:514-972]()

### Weather Data Sources

The Climate Module supports multiple weather data sources:

1. **TMY2/TMY3 Files**: Typical Meteorological Year data from the National Renewable Energy Laboratory (NREL)
2. **CSV Files**: Custom CSV format for weather data
3. **Manual Control**: Direct setting of weather parameters

```mermaid
graph TD
    subgraph "Weather Data Sources"
        TMY2["TMY2 Files"]
        TMY3["TMY3 Files"]
        CSV["CSV Files"]
        Manual["Manual Control"]
    end

    subgraph "Readers"
        TMY2Reader["tmy2_reader"]
        CSVReader["csv_reader"]
    end

    Climate["climate class"]

    TMY2 --> TMY2Reader
    TMY3 --> TMY2Reader
    CSV --> CSVReader
    Manual --> Climate
    
    TMY2Reader --> Climate
    CSVReader --> Climate
```

Sources: [climate/climate.cpp:252-478](), [climate/csv_reader.cpp:1-587]()

## Weather Data Processing

### TMY2/TMY3 Reader

The `tmy2_reader` class reads and parses TMY2 and TMY3 weather data files. It extracts:
- Location information (city, state, latitude, longitude)
- Temperature, humidity, pressure
- Solar radiation (direct normal, diffuse horizontal, global horizontal)
- Wind speed and direction
- Precipitation data

```mermaid
sequenceDiagram
    participant Climate as climate
    participant TMY as tmy2_reader
    participant File as TMY File
    
    Climate->>TMY: open(filename)
    TMY->>File: fopen()
    File-->>TMY: file handle
    TMY->>File: read header
    File-->>TMY: header data (location, lat/long)
    
    loop For each hour in year
        TMY->>File: next()
        File-->>TMY: raw data line
        TMY->>TMY: read_data()
        TMY-->>Climate: processed weather data
    end
```

Sources: [climate/climate.cpp:252-478](), [climate/climate.h:89-163]()

### CSV Reader

The `csv_reader` class provides a flexible way to import weather data from CSV files. It supports:
- Custom column mapping
- Time format specification
- Property-based configuration

```mermaid
classDiagram
    class csv_reader {
        +char256 filename
        +char256 columns_str
        +char32 timefmt
        +double lat_deg
        +double long_deg
        +int open(const char *file)
        +TIMESTAMP get_data(TIMESTAMP t0, ...)
    }
    
    class weather {
        +double temperature
        +double humidity
        +double solar_dir
        +double solar_diff
        +double solar_global
        +double wind_speed
        +int16 month, day, hour, minute, second
    }
    
    csv_reader --> weather : "creates"
```

Sources: [climate/csv_reader.h:9-74](), [climate/csv_reader.cpp:1-587](), [climate/weather.h:9-42]()

## Solar Calculations

### Solar Position Algorithms

The Climate Module implements two solar position algorithms:

1. **Basic Algorithm**: Calculates solar position based on day of year, latitude, and solar time
2. **SOLPOS Algorithm**: More accurate algorithm from NREL that accounts for atmospheric refraction, pressure, and temperature

```mermaid
graph TD
    subgraph "Solar Position Algorithms"
        Basic["Basic Algorithm"]
        SOLPOS["SOLPOS Algorithm"]
    end
    
    subgraph "Inputs"
        Time["Time (day, hour)"]
        Location["Location (lat, long)"]
        Atmosphere["Atmospheric Conditions"]
    end
    
    subgraph "Outputs"
        Zenith["Solar Zenith Angle"]
        Azimuth["Solar Azimuth"]
        Elevation["Solar Elevation"]
    end
    
    Time --> Basic
    Location --> Basic
    
    Time --> SOLPOS
    Location --> SOLPOS
    Atmosphere --> SOLPOS
    
    Basic --> Zenith
    Basic --> Azimuth
    Basic --> Elevation
    
    SOLPOS --> Zenith
    SOLPOS --> Azimuth
    SOLPOS --> Elevation
```

Sources: [climate/climate.cpp:74-215](), [climate/solar_angles.h:1-254]()

### Solar Radiation Calculation

The module provides several functions to calculate solar radiation on surfaces with different orientations and tilts:

1. `calculate_solar_radiation_degrees/radians`: Basic calculation
2. `calculate_solar_radiation_shading_degrees/radians`: Includes shading factor
3. `calc_solar_solpos_shading_rad`: Uses SOLPOS algorithm with Perez tilt model

```mermaid
sequenceDiagram
    participant User as External Module
    participant Climate as climate
    participant SolarAngles as SolarAngles
    
    User->>Climate: calculate_solar_radiation_shading_degrees(obj, tilt, orientation, shading, &value)
    Climate->>Climate: calculate_solar_radiation_shading_radians(obj, RAD(tilt), RAD(orientation), shading, &value)
    Climate->>Climate: get_solar_for_location(lat, long, &dnr, &ghr, &dhr)
    Climate->>SolarAngles: solar_time(std_time, doy, meridian, longitude)
    Climate->>SolarAngles: cos_incident(latitude, tilt, orientation, solar_time, doy)
    Climate->>Climate: value = (shading*dnr*cos_incident) + dhr*(1+cos(tilt))/2 + ghr*(1-cos(tilt))*ground_reflectivity/2
    Climate-->>User: return value
```

Sources: [climate/climate.cpp:74-215](), [climate/climate.h:70-78]()

## Cloud Modeling

The Climate Module includes a cloud model that simulates the effect of clouds on solar radiation. This is particularly important for realistic modeling of solar generation.

### Cloud Pattern Generation

The cloud model generates a 2D pattern representing cloud cover. Key features:

- Configurable cloud opacity
- Cloud speed and movement
- Multiple cloud layers for realistic effects

```mermaid
graph TD
    subgraph "Cloud Model Parameters"
        Opacity["cloud_opacity"]
        Speed["cloud_speed_factor"]
        Layers["cloud_num_layers"]
        Alpha["cloud_alpha"]
    end
    
    subgraph "Cloud Pattern Generation"
        Init["init_cloud_pattern()"]
        Convert["convert_to_binary_cloud()"]
        Fuzzy["convert_to_fuzzy_cloud()"]
    end
    
    subgraph "Solar Modification"
        GetCloud["get_fuzzy_cloud_value_for_location()"]
        ModifySolar["Modify solar radiation"]
    end
    
    Opacity --> ModifySolar
    Speed --> Init
    Layers --> Fuzzy
    Alpha --> Fuzzy
    
    Init --> Convert
    Convert --> Fuzzy
    Fuzzy --> GetCloud
    GetCloud --> ModifySolar
```

Sources: [climate/climate.cpp:46-71](), [climate/climate.cpp:987-1000](), [climate/climate.h:190-198]()

### Solar Radiation Modification

The cloud model modifies the solar radiation values based on the cloud pattern:

1. Determine cloud value at specific location
2. Apply cloud opacity to direct normal radiation
3. Adjust diffuse radiation based on cloud cover
4. Calculate global radiation as sum of direct and diffuse components

Sources: [climate/climate.cpp:987-1000]()

## Integration with Other Modules

The Climate Module provides weather and solar data to other modules in GridLAB-D:

### Residential Module Integration

The Residential Module uses climate data for:
- Building thermal calculations
- Solar panel generation
- HVAC load modeling

### Generators Module Integration

The Generators Module uses climate data for:
- Solar PV generation
- Wind turbine output calculation
- Temperature effects on generation efficiency

### Published Functions

The Climate Module publishes several functions that can be called by other modules:

| Function | Description |
|----------|-------------|
| `calculate_solar_radiation_degrees` | Calculate solar radiation on a surface with given tilt and orientation (in degrees) |
| `calculate_solar_radiation_radians` | Calculate solar radiation on a surface with given tilt and orientation (in radians) |
| `calculate_solar_radiation_shading_degrees` | Include shading factor in calculation (degrees) |
| `calculate_solar_radiation_shading_radians` | Include shading factor in calculation (radians) |
| `calc_solar_solpos_shading_rad` | Use SOLPOS algorithm with Perez tilt model |

Sources: [climate/climate.cpp:591-598](), [climate/climate.h:70-78]()

## Usage Examples

### Basic Climate Object Configuration

```
object climate {
  name "weather";
  tmyfile "USA_CA_San.Francisco.Intl.AP.724940_TMY3.csv";
  interpolate QUADRATIC;
}
```

### Using CSV Weather Data

```
object csv_reader {
  name "csv_reader";
  filename "weather_data.csv";
}

object climate {
  name "weather";
  reader "csv_reader";
  interpolate LINEAR;
}
```

### Cloud Model Configuration

```
object climate {
  name "weather";
  tmyfile "USA_CA_San.Francisco.Intl.AP.724940_TMY3.csv";
  cloud_model CUMULUS;
  cloud_opacity 0.7;
  cloud_speed_factor 1.2;
  cloud_num_layers 40;
  cloud_alpha 400;
}
```

Sources: [climate/autotest/test_csvreader_elev.glm:1-27]()

## Implementation Details

### Weather Data Structure

The `TMYDATA` structure stores weather data for each hour:

```mermaid
classDiagram
    class TMYDATA {
        +double temp
        +double temp_raw
        +double rh
        +double dnr
        +double dhr
        +double ghr
        +double solar[9]
        +double solar_raw
        +double direct_normal_extra
        +double pressure
        +double windspeed
        +double rainfall
        +double snowdepth
        +double solar_azimuth
        +double solar_elevation
        +double solar_zenith
    }
```

Sources: [climate/climate.h:46-67]()

### Initialization Process

The Climate Module initialization process:

1. Read weather data file (TMY2, TMY3, or CSV)
2. Extract location information (latitude, longitude)
3. Initialize solar angle calculations
4. Set up cloud model if enabled
5. Pre-calculate solar positions for the simulation period

```mermaid
sequenceDiagram
    participant Main as GridLAB-D
    participant Climate as climate
    participant Reader as tmy2_reader/csv_reader
    
    Main->>Climate: init(parent)
    
    alt TMY file specified
        Climate->>Reader: open(tmyfile)
        Reader-->>Climate: location data
        
        loop For each hour in year
            Climate->>Reader: next()
            Reader-->>Climate: weather data
            Climate->>Climate: Calculate solar positions
        end
    else CSV reader specified
        Climate->>Reader: open(filename)
        Reader-->>Climate: location data
    else Manual control
        Climate->>Climate: Set default values
    end
    
    alt Cloud model enabled
        Climate->>Climate: init_cloud_pattern()
        Climate->>Climate: convert_to_binary_cloud()
        Climate->>Climate: convert_to_fuzzy_cloud()
    end
    
    Climate->>Climate: presync(gl_globalclock)
    Climate-->>Main: return 1 (success)
```

Sources: [climate/climate.cpp:602-972]()

## Conclusion

The Climate Module provides essential weather data and solar calculations for GridLAB-D simulations. It supports multiple weather data sources, accurate solar position algorithms, and realistic cloud modeling. These capabilities enable more accurate modeling of weather-dependent systems such as solar generation, building thermal behavior, and HVAC loads.

---

# Page: Commercial Module

# Commercial Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GldEditor/GldEditor.vcproj](GldEditor/GldEditor.vcproj)
- [GldEditor/GldEditorDoc.cpp](GldEditor/GldEditorDoc.cpp)
- [GldEditor/GldEditorView.cpp](GldEditor/GldEditorView.cpp)
- [GldEditor/GldEditorView.h](GldEditor/GldEditorView.h)
- [GldEditor/LeftView.cpp](GldEditor/LeftView.cpp)
- [commercial/hvac.cpp](commercial/hvac.cpp)
- [commercial/init.cpp](commercial/init.cpp)
- [commercial/multizone.cpp](commercial/multizone.cpp)
- [commercial/office.cpp](commercial/office.cpp)
- [commercial/office.h](commercial/office.h)

</details>



The Commercial Module in GridLAB-D provides simulation capabilities for commercial buildings, focusing on thermal modeling, HVAC systems, and electrical loads. This module implements a single-zone equivalent thermal parameter (ETP) model to simulate the thermal behavior of commercial office spaces and their energy consumption patterns.

For residential building simulation, see the [Residential Module](#3).

## Overview

The Commercial Module implements a physics-based model for commercial buildings that captures thermal dynamics, HVAC operation, and electrical loads. The primary class in this module is `office`, which represents a single-zone commercial office space with associated thermal properties, HVAC systems, lighting, and plug loads.

```mermaid
graph TD
    subgraph "Commercial Module"
        OFFICE["office"]
        MULTIZONE["multizone"]
        HVAC["hvac"]
        
        subgraph "Office Components"
            ZONE["ZONEDATA"]
            ENDUSE["ENDUSE"]
            HVACCOMP["HVAC"]
            LIGHTS["LIGHTS"]
            PLUGS["PLUGS"]
            CONDITIONS["CONDITIONS"]
            CONTROLS["CONTROLS"]
        end
        
        OFFICE --> ZONE
        ZONE --> ENDUSE
        ZONE --> HVACCOMP
        ZONE --> LIGHTS
        ZONE --> PLUGS
        ZONE --> CONDITIONS
        ZONE --> CONTROLS
        
        MULTIZONE --> OFFICE
    end
    
    subgraph "External Interfaces"
        CLIMATE["Climate Module"]
        POWERFLOW["Powerflow Module"]
    end
    
    CLIMATE --> CONDITIONS
    OFFICE --> POWERFLOW
```

Sources: [commercial/office.h:1-171](), [commercial/office.cpp:1-844](), [commercial/multizone.cpp:1-187]()

## Thermal Model

The Commercial Module uses a second-order equivalent thermal parameter (ETP) model to simulate the thermal behavior of a commercial building. This model represents the building as two thermal masses: the indoor air and the building's internal mass (furniture, interior walls, etc.).

### Mathematical Foundation

The thermal model is based on first-order ordinary differential equations (ODEs):

```mermaid
graph LR
    subgraph "Thermal Model"
        AIR["Indoor Air\nTemperature (Ti)"]
        MASS["Building Mass\nTemperature (Tm)"]
        OUTDOOR["Outdoor\nTemperature (To)"]
        
        QHVAC["HVAC Heat (Qh)"]
        QINTERNAL["Internal Gains (Qi)"]
        QSOLAR["Solar Gains (Qs)"]
        QZONE["Multizone Heat (Qz)"]
        
        OUTDOOR -- "Ua" --> AIR
        AIR -- "Um" --> MASS
        MASS -- "Um" --> AIR
        
        QHVAC --> AIR
        QINTERNAL --> AIR
        QSOLAR --> AIR
        QZONE --> AIR
    end
```

The governing equations for this model are:

- Air temperature: dTi/dt = (1/Ca) × [Um×(Tm-Ti) - Ua×(Ti-To) + Qh + Qi + Qs + Qz]
- Mass temperature: dTm/dt = (Um/Cm) × (Ti-Tm)

Where:
- Ti = indoor air temperature
- Tm = mass temperature
- To = outdoor temperature
- Ua = building envelope UA value (heat transfer coefficient × area)
- Um = internal mass UA value
- Ca = air heat capacity
- Cm = mass heat capacity
- Qh = HVAC heat gain/loss
- Qi = internal heat gains (lights, plugs, people)
- Qs = solar heat gains
- Qz = heat transfer with other zones

Sources: [commercial/office.cpp:7-64](), [commercial/office.cpp:446-583]()

## Office Class

The `office` class is the primary class in the Commercial Module, representing a single-zone commercial office space.

### Properties

The office class has numerous properties organized into several categories:

1. **Design Parameters**:
   - `floor_area` - Floor area in square feet
   - `floor_height` - Floor-to-ceiling height in feet
   - `exterior_ua` - Exterior wall UA value in BTU/°F/h
   - `interior_ua` - Interior mass UA value in BTU/°F/h
   - `interior_mass` - Interior mass heat capacity in BTU/°F
   - `glazing` - Window areas by orientation in square feet
   - `glazing.coefficient` - Solar heat gain coefficient

2. **Thermal State**:
   - `air_temperature` - Indoor air temperature in °F
   - `mass_temperature` - Mass temperature in °F
   - `temperature_change` - Rate of temperature change in °F/h
   - `outdoor_temperature` - Outdoor temperature in °F

3. **HVAC System**:
   - `hvac_mode` - Operating mode (HEAT, AUX, COOL, ECON, VENT, OFF)
   - `hvac.cooling.capacity` - Cooling capacity in BTU/h
   - `hvac.heating.capacity` - Heating capacity in BTU/h
   - `hvac.cooling.cop` - Cooling coefficient of performance
   - `hvac.heating.cop` - Heating coefficient of performance

4. **Electrical Loads**:
   - `lights.capacity` - Lighting capacity in kW
   - `lights.fraction` - Fraction of lighting capacity in use
   - `plugs.capacity` - Plug load capacity in kW
   - `plugs.fraction` - Fraction of plug load capacity in use

5. **Controls**:
   - `cooling_setpoint` - Cooling setpoint in °F
   - `heating_setpoint` - Heating setpoint in °F
   - `thermostat_deadband` - Thermostat deadband in °F
   - `control.ventilation_fraction` - Ventilation rate as fraction of maximum

6. **End-use Data**:
   - `demand` - Total electrical demand in kW
   - `total_load` - Total electrical load in kW
   - `energy` - Total energy consumption in kWh
   - `power_factor` - Power factor of total load

Sources: [commercial/office.h:17-127](), [commercial/office.cpp:103-203]()

### Initialization and Default Values

The `office` class initializes with default values for various parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Floor Area | 10,000 sq ft | Default commercial office size |
| Floor Height | 9 ft | Default ceiling height |
| Interior Mass | 40,000 BTU/°F | Thermal mass of interior elements |
| Interior UA | 1 BTU/°F/h | Heat transfer coefficient for interior mass |
| Exterior UA | 0.375 BTU/°F/h | Heat transfer coefficient for building envelope |
| Cooling Design Temp | 93°F | Design temperature for cooling system sizing |
| Heating Design Temp | -6°F | Design temperature for heating system sizing |
| Minimum ACH | 1.5 | Minimum air changes per hour |
| Heating Setpoint | 70°F | Default heating setpoint |
| Cooling Setpoint | 75°F | Default cooling setpoint |
| Setpoint Deadband | 1°F | Default thermostat deadband |

The HVAC system is automatically sized based on these parameters and the design conditions.

Sources: [commercial/office.cpp:323-419]()

## HVAC System

The HVAC system in the Commercial Module operates in several modes and is modeled with varying efficiency based on outdoor temperature.

### Operating Modes

```mermaid
stateDiagram-v2
    [*] --> OFF
    
    OFF --> HEAT: Ti <= TheatOn
    OFF --> COOL: Ti >= TcoolOn
    
    HEAT --> OFF: Ti >= TheatOff
    HEAT --> AUX: Ti <= Taux
    
    AUX --> HEAT: Ti > Taux
    
    COOL --> OFF: Ti <= TcoolOff
    COOL --> ECON: Tout < Tecon
    
    ECON --> COOL: Tout >= Tecon
    ECON --> OFF: Ti <= TcoolOff
    
    state VENT {
        [*] --> VENT_ACTIVE: Occupied
        VENT_ACTIVE --> [*]: Unoccupied
    }
    
    OFF --> VENT: Occupied
    VENT --> OFF: Unoccupied
    VENT --> HEAT: Ti <= TheatOn
    VENT --> COOL: Ti >= TcoolOn
```

Where:
- `Ti` = Indoor air temperature
- `Tout` = Outdoor temperature
- `TheatOn` = Heating activation temperature (setpoint - deadband)
- `TheatOff` = Heating deactivation temperature (setpoint + deadband)
- `TcoolOn` = Cooling activation temperature (setpoint + deadband)
- `TcoolOff` = Cooling deactivation temperature (setpoint - deadband)
- `Taux` = Auxiliary heating activation temperature
- `Tecon` = Economizer activation temperature

Sources: [commercial/office.h:33-40](), [commercial/office.cpp:696-779](), [commercial/office.cpp:781-842]()

### HVAC Performance

The HVAC system's performance varies with outdoor temperature:

1. **Heating Mode**:
   - Capacity decreases as outdoor temperature decreases
   - COP varies linearly with outdoor temperature
   - Auxiliary heating has fixed COP of 1.0

2. **Cooling Mode**:
   - Capacity decreases as outdoor temperature increases
   - COP decreases as outdoor temperature increases

3. **Economizer Mode**:
   - Uses outdoor air for cooling when temperature is below cutoff
   - Ventilation rate varies based on cooling demand

Sources: [commercial/office.cpp:696-779]()

## Electrical Loads

The Commercial Module models three types of electrical loads:

1. **HVAC Loads**:
   - Power consumption based on heating/cooling capacity and COP
   - Fan power added when ventilation is active

2. **Lighting Loads**:
   - Capacity specified in kW
   - Actual power consumption based on fraction in use
   - Heat gain from lights contributes to internal heat gains

3. **Plug Loads**:
   - Capacity specified in kW
   - Actual power consumption based on fraction in use
   - Heat gain from equipment contributes to internal heat gains

All loads include power factor, energy consumption tracking, and heat gain calculations.

Sources: [commercial/office.cpp:663-693](), [commercial/office.h:17-27]()

## Occupancy and Scheduling

The Commercial Module includes an occupancy scheduling system that affects HVAC operation and internal gains.

### Schedule Syntax

Occupancy schedules use a simple syntax:
```
DAYS HOURS; DAYS HOURS; ...
```

Where:
- `DAYS` is a range of day numbers (0=Sunday, 1=Monday, ..., 7=Holiday)
- `HOURS` is a range of hours (0=midnight to 1am, etc.)

Example: `1-5 8-17` means Monday through Friday, 8am to 5pm

The occupancy state affects:
- Ventilation requirements
- HVAC operating mode
- Internal heat gains

Sources: [commercial/office.cpp:238-320](), [commercial/office.cpp:434-448]()

## Multizone Modeling

The `multizone` class enables heat transfer between multiple office objects, allowing for more complex building simulations.

```mermaid
graph LR
    OFFICE1["office (zone 1)"]
    OFFICE2["office (zone 2)"]
    MULTIZONE["multizone"]
    
    OFFICE1 -- "from" --> MULTIZONE
    MULTIZONE -- "to" --> OFFICE2
    
    MULTIZONE -- "ua" --> HEAT["Heat Transfer"]
    HEAT --> OFFICE1
    HEAT --> OFFICE2
```

The multizone object calculates heat transfer between zones based on:
- Temperature difference between zones
- UA value of the connection
- Rate of temperature change in each zone

Sources: [commercial/multizone.cpp:1-187]()

## Integration with Other Modules

The Commercial Module integrates with other GridLAB-D modules:

1. **Climate Module**:
   - Provides outdoor temperature, humidity, and solar radiation data
   - Used for thermal calculations and HVAC performance

2. **Powerflow Module**:
   - Receives electrical load information from the commercial building
   - Enables analysis of building impacts on the distribution system

Sources: [commercial/office.cpp:377-390](), [commercial/office.cpp:432-433]()

## Simulation Process

The simulation process for the Commercial Module follows these steps:

```mermaid
sequenceDiagram
    participant Core as GridLAB-D Core
    participant Office as office object
    participant Climate as Climate Module
    participant Powerflow as Powerflow Module
    
    Core->>Office: create()
    Core->>Office: init()
    
    loop Simulation
        Core->>Office: presync()
        Office->>Climate: Get weather data
        Office->>Office: Update occupancy
        
        Core->>Office: sync()
        Office->>Office: Update lighting loads
        Office->>Office: Update plug loads
        Office->>Office: Calculate thermal dynamics
        Office->>Office: Update HVAC operation
        Office->>Office: Calculate electrical loads
        Office->>Powerflow: Report electrical loads
        
        Core->>Office: plc()
        Office->>Office: Update control setpoints
        Office->>Office: Determine HVAC mode
    end
```

The simulation uses a second-order ODE solver to calculate the thermal response of the building over time. The solver determines the next event time based on when the system will reach a state change (e.g., HVAC mode change).

Sources: [commercial/office.cpp:422-651](), [commercial/office.cpp:781-842]()

## Usage Example

A typical usage of the Commercial Module involves defining an office object with appropriate parameters and connecting it to climate data:

```
module commercial;
module climate;

object climate {
    name weather;
    tmyfile "CA-San_Francisco.tmy3";
}

object office {
    floor_area 50000 sf;
    floor_height 12 ft;
    exterior_ua 5000 Btu/degF/h;
    interior_ua 2000 Btu/degF/h;
    interior_mass 100000 Btu/degF;
    
    cooling_setpoint 74.0;
    heating_setpoint 70.0;
    thermostat_deadband 1.0;
    
    lights.capacity 50 kW;
    lights.fraction 0.8;
    
    plugs.capacity 75 kW;
    plugs.fraction 0.5;
    
    schedule "1-5 8-18";
}
```

This example creates a 50,000 square foot office building with specified thermal properties, setpoints, and electrical loads. The building is occupied Monday through Friday from 8am to 6pm.

Sources: [commercial/office.cpp:103-203](), [commercial/office.cpp:323-419]()

## Limitations and Considerations

When using the Commercial Module, consider these limitations:

1. **Single-Zone Model**: Each `office` object represents a single thermal zone. Complex buildings require multiple objects connected with `multizone`.

2. **Simplified HVAC**: The HVAC model is simplified and does not include detailed equipment models or air distribution systems.

3. **Default Parameters**: Many parameters have default values that may need adjustment for specific building types or climates.

4. **Thermal Warnings**: The module generates warnings for temperature excursions and undersized equipment, which should be monitored.

Sources: [commercial/office.cpp:486-625]()

## Implementation Details

The Commercial Module is implemented in C++ and follows the GridLAB-D module architecture. Key implementation files include:

- `commercial/office.h` - Header file defining the office class and related structures
- `commercial/office.cpp` - Implementation of the office class
- `commercial/multizone.cpp` - Implementation of the multizone class
- `commercial/init.cpp` - Module initialization

The module uses a combination of explicit and implicit methods to solve the thermal equations, with adaptive time steps based on the rate of temperature change and upcoming events.

Sources: [commercial/office.cpp:1-844](), [commercial/office.h:1-171](), [commercial/multizone.cpp:1-187](), [commercial/init.cpp:1-42]()