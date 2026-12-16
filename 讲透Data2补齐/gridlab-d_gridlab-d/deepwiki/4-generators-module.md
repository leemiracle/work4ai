<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 4 Generators Module · fetched 2026-11-22 -->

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

