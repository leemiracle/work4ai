<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 1 GridLAB-D Overview · fetched 2026-11-22 -->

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

