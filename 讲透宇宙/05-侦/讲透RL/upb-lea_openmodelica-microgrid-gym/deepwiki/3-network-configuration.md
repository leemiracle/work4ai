<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 3 Network Configuration · fetched 2026-12-07 -->

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/network_callbacks.py](examples/network_callbacks.py)
- [net/net_singleinverter.yaml](net/net_singleinverter.yaml)
- [openmodelica_microgrid_gym/aux_ctl/base.py](openmodelica_microgrid_gym/aux_ctl/base.py)
- [openmodelica_microgrid_gym/net/base.py](openmodelica_microgrid_gym/net/base.py)
- [openmodelica_microgrid_gym/net/components.py](openmodelica_microgrid_gym/net/components.py)

</details>



## Purpose and Scope

This document covers the network configuration system in OpenModelica Microgrid Gym, which defines how microgrid topologies are structured and configured. The network configuration system provides a declarative YAML-based approach to defining component relationships, input/output mappings, and simulation parameters.

For detailed information about specific component types and their parameters, see [Component Types](#3.1). For guidance on writing network definition files, see [Network Definition](#3.2).

## System Overview

The network configuration system consists of three main elements: YAML configuration files that define network topology, the `Network` class that loads and manages components, and individual `Component` classes that implement microgrid elements like inverters and loads.

```mermaid
graph TB
    YAML["YAML Configuration Files<br/>net/*.yaml"]
    Network["Network Class<br/>openmodelica_microgrid_gym/net/base.py"]
    Components["Component Classes<br/>openmodelica_microgrid_gym/net/components.py"]
    
    YAML --> Network
    Network --> Components
    Network --> |"instantiates"| ComponentInstances["Component Instances<br/>Inverter, Load, etc."]
    Components --> ComponentInstances
    
    subgraph "Runtime Simulation"
        FMU["OpenModelica FMU<br/>grid.network.fmu"]
        ModelicaEnv["ModelicaEnv<br/>Simulation Environment"]
        
        ComponentInstances --> |"augment state"| ModelicaEnv
        ModelicaEnv --> |"simulation data"| FMU
    end
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:163-310](), [openmodelica_microgrid_gym/net/components.py:1-200](), [net/net_singleinverter.yaml:1-24]()

## Network Class Architecture

The `Network` class serves as the central orchestrator for loading component configurations and managing simulation state. It provides methods for component instantiation, parameter management, and state augmentation during simulation.

```mermaid
graph TB
    Network["Network"]
    
    subgraph "Core Methods"
        load["load(configurl)<br/>Static method for YAML loading"]
        augment["augment(state, t)<br/>State processing and augmentation"]
        params["params(actions)<br/>Parameter collection from components"]
        reset["reset()<br/>Reset all components"]
    end
    
    subgraph "Properties"
        components["components: List[Component]<br/>Managed component instances"]
        ts["ts: float<br/>Simulation timestep"]
        v_nom["v_nom: float<br/>Nominal voltage"]
        freq_nom["freq_nom: float<br/>Nominal frequency"]
    end
    
    subgraph "Internal Methods"
        validate["_validate_load_data()<br/>YAML validation"]
        in_vars["in_vars()<br/>Input variable collection"]
        out_vars["out_vars()<br/>Output variable collection"]
        getitem["__getitem__()<br/>Component access by ID"]
    end
    
    Network --> load
    Network --> augment
    Network --> params
    Network --> reset
    Network --> components
    Network --> ts
    Network --> v_nom
    Network --> freq_nom
    Network --> validate
    Network --> in_vars
    Network --> out_vars
    Network --> getitem
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:163-310]()

## Component Base Architecture

All network components inherit from the base `Component` class, which provides the interface for simulation integration. Components define input/output variables, parameter mappings, and state calculation methods.

```mermaid
graph TB
    Component["Component Base Class"]
    
    subgraph "Core Interface"
        init["__init__(net, id, in_vars, out_vars, out_calc)"]
        calculate["calculate() -> Dict[str, np.ndarray]<br/>State calculation and side effects"]
        normalize["normalize(calc_data)<br/>Data normalization"]
        augment["augment(state, t) -> Tuple[np.ndarray]<br/>State augmentation pipeline"]
    end
    
    subgraph "Variable Management"
        fill_tmpl["fill_tmpl(state)<br/>Map state to component variables"]
        get_in_vars["get_in_vars()<br/>Input variable names"]
        get_out_vars["get_out_vars()<br/>Output variable names"]
        set_outidx["set_outidx(keys)<br/>Pre-compute state indices"]
    end
    
    subgraph "Simulation Support"
        params["params(actions)<br/>Additional parameters"]
        reset["reset()<br/>Component reset"]
        risk["risk() -> float<br/>Risk assessment"]
        prefix_var["_prefix_var(strs)<br/>Variable name prefixing"]
    end
    
    Component --> init
    Component --> calculate
    Component --> normalize
    Component --> augment
    Component --> fill_tmpl
    Component --> get_in_vars
    Component --> get_out_vars
    Component --> set_outidx
    Component --> params
    Component --> reset
    Component --> risk
    Component --> prefix_var
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:10-161]()

## YAML Configuration Structure

Network configurations are defined in YAML files that specify network parameters and component definitions. The structure includes global network settings and a components section that defines individual elements.

| Section | Purpose | Example |
|---------|---------|---------|
| `v_nom` | Nominal voltage | `230` |
| `freq_nom` | Nominal frequency | `50` |
| `ts` | Simulation timestep | `.5e-4` |
| `components` | Component definitions | See component structure below |

### Component Definition Structure

Each component in the YAML file follows this structure:

```yaml
components:
  component_key:
    cls: ComponentClassName
    id: unique_identifier
    in:
      attribute_name: [variable_names]
    out:
      attribute_name: [variable_names]
    # Additional component-specific parameters
```

**Sources:** [net/net_singleinverter.yaml:1-24](), [openmodelica_microgrid_gym/net/base.py:188-244]()

## Network Lifecycle and Data Flow

The network configuration system follows a specific lifecycle during simulation, from initial loading through runtime state management.

```mermaid
sequenceDiagram
    participant YAML as "YAML Config"
    participant Network as "Network.load()"
    participant Components as "Component Classes"
    participant Simulation as "ModelicaEnv"
    
    Network->>YAML: "Read configuration"
    Network->>Network: "_validate_load_data()"
    
    loop For each component
        Network->>Components: "Instantiate component class"
        Components->>Network: "Component instance"
        Network->>Components: "set_outidx(keys)"
    end
    
    Network->>Simulation: "Network instance"
    
    loop Simulation steps
        Simulation->>Network: "augment(state, t)"
        Network->>Components: "fill_tmpl(state)"
        Network->>Components: "calculate()"
        Network->>Components: "normalize(calc_data)"
        Components->>Network: "augmented state"
        Network->>Simulation: "raw and normalized state"
    end
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:188-244](), [openmodelica_microgrid_gym/net/base.py:266-277]()

## Variable Mapping and State Management

The network system manages the mapping between FMU simulation variables and component attributes through input/output variable definitions. This enables the network to extract relevant data from the simulation state and provide augmented observations.

```mermaid
graph LR
    subgraph "FMU State Variables"
        FMU_vars["lc1.capacitor1.v<br/>lc1.inductor1.i<br/>inverter1.i_ref.0"]
    end
    
    subgraph "Component Mapping"
        in_vars["in_vars:<br/>u: [i1p1, i1p2, i1p3]"]
        out_vars["out_vars:<br/>v: [lc1.capacitor1.v, ...]<br/>i: [lc1.inductor1.i, ...]"]
    end
    
    subgraph "Component State"
        comp_attrs["Component Attributes:<br/>self.v, self.i"]
        calc_data["Calculated Data:<br/>i_ref, v_ref, phase"]
    end
    
    FMU_vars --> in_vars
    FMU_vars --> out_vars
    out_vars --> comp_attrs
    comp_attrs --> calc_data
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:49-84](), [net/net_singleinverter.yaml:12-23]()

## Component Risk Assessment

The network system includes a risk assessment mechanism that monitors component safety constraints during simulation. This is particularly important for inverter components that have current and voltage limits.

| Component | Risk Metric | Implementation |
|-----------|-------------|----------------|
| `Inverter` | Current limit violation | `LimitLoadIntegral` over frequency half-cycles |
| `MasterInverter` | Inherits inverter risk | Droop controller constraints |
| `SlaveInverter` | Inherits inverter risk | PLL and droop constraints |
| `Load` | No risk assessment | Returns 0.0 |

**Sources:** [openmodelica_microgrid_gym/net/components.py:78-80](), [openmodelica_microgrid_gym/net/base.py:246-247](), [openmodelica_microgrid_gym/aux_ctl/base.py:51-79]()

---

