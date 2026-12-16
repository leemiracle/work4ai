<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 2 Power Flow Module · fetched 2026-11-22 -->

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

