<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 2 Core Simulation Framework · fetched 2026-11-22 -->

# Core Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/manual/ChangeLog](doc/src/manual/ChangeLog)
- [include/omnetpp/ChangeLog](include/omnetpp/ChangeLog)
- [include/omnetpp/cenvir.h](include/omnetpp/cenvir.h)
- [include/omnetpp/cnullenvir.h](include/omnetpp/cnullenvir.h)
- [include/omnetpp/csimulation.h](include/omnetpp/csimulation.h)
- [src/cmdenv/ChangeLog](src/cmdenv/ChangeLog)
- [src/cmdenv/cmdenv.cc](src/cmdenv/cmdenv.cc)
- [src/cmdenv/cmdenv.h](src/cmdenv/cmdenv.h)
- [src/common/ChangeLog](src/common/ChangeLog)
- [src/envir/ChangeLog](src/envir/ChangeLog)
- [src/envir/envirbase.cc](src/envir/envirbase.cc)
- [src/envir/envirbase.h](src/envir/envirbase.h)
- [src/envir/evmain.cc](src/envir/evmain.cc)
- [src/envir/main.cc](src/envir/main.cc)
- [src/envir/startup.cc](src/envir/startup.cc)
- [src/nedxml/ChangeLog](src/nedxml/ChangeLog)
- [src/qtenv/ChangeLog](src/qtenv/ChangeLog)
- [src/scave/ChangeLog](src/scave/ChangeLog)
- [src/sim/ChangeLog](src/sim/ChangeLog)
- [src/sim/csimulation.cc](src/sim/csimulation.cc)
- [src/sim/netbuilder/ChangeLog](src/sim/netbuilder/ChangeLog)
- [src/utils/ChangeLog](src/utils/ChangeLog)
- [test/ChangeLog](test/ChangeLog)
- [ui/ChangeLog](ui/ChangeLog)
- [ui/org.omnetpp.main/about.properties](ui/org.omnetpp.main/about.properties)
- [ui/org.omnetpp.main/plugin.properties](ui/org.omnetpp.main/plugin.properties)

</details>



The Core Simulation Framework is the C++ simulation kernel of OMNeT++ that implements discrete event simulation (DES). It provides the runtime infrastructure for executing simulation models, including event scheduling, component management, and coordination between the simulation kernel and user interfaces.

**Key components:**
- **cSimulation** - Central orchestrator managing simulation lifecycle and event processing [src/sim/csimulation.cc:116-146]().
- **cModule/cChannel** - Component model for building hierarchical network topologies [include/omnetpp/cmodule.h:48-49](), [include/omnetpp/cchannel.h:48-49]().
- **cMessage** - Events and data packets passed between modules [src/sim/csimulation.cc:30-30]().
- **cEnvir** - Environment abstraction layer separating kernel from UI implementations [src/envir/envirbase.h:28-28]().
- **cFutureEventSet** - Event queue interface implementing the Future Event Set (FES) [src/envir/envirbase.cc:38-38]().

**Related pages:**
- [Simulation Kernel and Environment](#2.1) — Explain `cSimulation` orchestration, event scheduling (Future Event Set), the `cEnvir` interface, and how `EnvirBase`/`Cmdenv`/`Qtenv` implement simulation environments. Covers logging (`cLog`), expression engine (`cDynamicExpression`), and the simulation lifecycle.
- [Component Model (cModule, cChannel, cMessage)](#2.2) — Document the hierarchical component model including modules (`cModule`, `cSimpleModule`), channels (`cChannel`, `cDatarateChannel`), gates (`cGate`), messages, and parameters (`cPar`).
- [Canvas and Graphics API (cFigure)](#2.3) — Explain the `cCanvas`/`cFigure` 2D drawing API and 3D OSG canvas (`cOsgCanvas`).
- [Result Recording and Statistics](#2.4) — Document the signal/listener mechanism, `@statistic` NED property, result filters/recorders, and output file formats (.vec, .sca, SQLite).
- [Parallel Distributed Simulation](#2.5) — Explain the parallel simulation (parsim) subsystem, partitioning, and the Null Message Algorithm.

---

## Framework Architecture

**Layered Architecture Diagram**

```mermaid
graph TB
    subgraph UI["User_Interface_Layer"]
        Qtenv["Qtenv"]
        Cmdenv["Cmdenv"]
    end
    
    subgraph Env["Environment_Layer"]
        cEnvir["cEnvir_interface"]
        EnvirBase["EnvirBase"]
    end
    
    subgraph Kernel["Simulation_Kernel_src/sim"]
        cSimulation["cSimulation"]
        cFutureEventSet["cFutureEventSet"]
        cScheduler["cScheduler"]
        cModule["cModule"]
        cChannel["cChannel"]
        cMessage["cMessage"]
    end
    
    subgraph Model["User_Model"]
        UserModules["cSimpleModule_subclasses"]
    end
    
    Qtenv --> EnvirBase
    Cmdenv --> EnvirBase
    EnvirBase -. "implements" .-> cEnvir
    cEnvir --> cSimulation
    cSimulation --> cFutureEventSet
    cSimulation --> cScheduler
    cSimulation --> cModule
    cModule --> cChannel
    cModule --> cMessage
    UserModules -. "extends" .-> cModule
```

**Sources:** [src/sim/csimulation.cc:116-146](), [src/envir/envirbase.h:123-124](), [include/omnetpp/cmodule.h:48-49]()

The architecture separates concerns into four layers:

| Layer | Location | Purpose | Key Classes |
|-------|----------|---------|-------------|
| User Interface | `src/qtenv`, `src/cmdenv` | GUI/CLI, display, interaction | `Qtenv`, `Cmdenv` |
| Environment | `src/envir` | Abstract kernel-UI interface | `cEnvir`, `EnvirBase` |
| Kernel | `src/sim` | Event processing, component management | `cSimulation`, `cFutureEventSet`, `cModule` |
| Model | User `.cc` files | Simulation logic | `cSimpleModule` subclasses |

**Sources:** [src/envir/envirbase.h:123-124](), [src/sim/csimulation.cc:116-146](), [src/cmdenv/cmdenv.cc:57-57]()

---

## Simulation Kernel Overview

The `cSimulation` class is the central manager that orchestrates the entire simulation.

**cSimulation Internal Structure**

```mermaid
graph TB
    subgraph "cSimulation_Entity_Space"
        systemModule["systemModule:_cModule*"]
        fes["fes:_cFutureEventSet*"]
        scheduler["scheduler:_cScheduler*"]
        rngManager["rngManager:_cIRngManager*"]
        envir["envir:_cEnvir*"]
    end
```

**Sources:** [src/sim/csimulation.cc:116-146](), [include/omnetpp/csimulation.h:126-144](), [src/sim/ChangeLog:27-29]()

**Key Responsibilities**

| Responsibility | Key Methods | Description |
|----------------|-------------|-------------|
| Network Setup | `setupNetwork()` | Creates module hierarchy from NED types [src/sim/csimulation.cc:138-138](). |
| Active Context | `setActiveSimulation()` | Manages the global pointer to the current simulation instance [src/sim/csimulation.cc:148-152](). |
| RNG Management | `getRngManager()` | Accesses the pluggable RNG manager mechanism (`cIRngManager`) [src/sim/ChangeLog:27-29](). |
| Event Scheduling | `setScheduler()` | Configures the strategy for selecting the next event [src/sim/csimulation.cc:128-128](). |
| Lifecycle Management | `deleteNetwork()` | Orchestrates cleanup and destruction of simulation objects [src/sim/csimulation.cc:138-138](). |

**Sources:** [src/sim/csimulation.cc:116-146](), [src/sim/csimulation.cc:148-152](), [src/sim/ChangeLog:27-29]()

### Usage Monitoring

The kernel includes monitoring features to assist in model debugging and health checks. It can track instantiated NED types via the `print-instantiated-ned-types` option and detect unused parameters via `print-unused-parameters` [src/sim/ChangeLog:197-198]().

---

## Event Processing

Discrete event simulation is implemented via the Future Event Set (FES) and event scheduler. OMNeT++ uses messages (`cMessage`) to represent events.

**Event Loop (Simplified)**

```mermaid
graph TD
    Start([Start])
    Setup["setupNetwork_build_tree"]
    Init["callInitialize_multi_stage"]
    TakeEvent["scheduler_takeNextEvent"]
    CheckNull{event_==_nullptr?}
    Execute["executeEvent_event"]
    CheckLimit{limit_reached?}
    Finish["callFinish_record_stats"]
    End([End])
    
    Start --> Setup
    Setup --> Init
    Init --> TakeEvent
    TakeEvent --> CheckNull
    CheckNull -->|exists| Execute
    CheckNull -->|empty| Finish
    Execute --> CheckLimit
    CheckLimit -->|no| TakeEvent
    CheckLimit -->|yes| Finish
    Finish --> End
```

**Sources:** [src/sim/csimulation.cc:80-90](), [src/envir/envirbase.cc:204-212]()

The FES holds all scheduled events. Events are consumed in strict timestamp order to maintain causality. Simulation time (`simtime_t`) uses a 64-bit integer with decimal fixed-point representation to avoid precision issues [src/sim/ChangeLog:212-224]().

---

## Component Model Overview

OMNeT++ simulation models are built from **components**: modules and channels [include/omnetpp/ccomponent.h:42-49]().

**Component Class Hierarchy**

```mermaid
graph TB
    cObject["cObject"]
    cNamedObject["cNamedObject"]
    cOwnedObject["cOwnedObject"]
    cComponent["cComponent"]
    cModule["cModule"]
    cChannel["cChannel"]
    
    cObject --> cNamedObject
    cNamedObject --> cOwnedObject
    cOwnedObject --> cComponent
    cComponent --> cModule
    cComponent --> cChannel
```

**Sources:** [include/omnetpp/ccomponent.h:50-50](), [include/omnetpp/cmodule.h:48-49](), [include/omnetpp/cchannel.h:48-49]()

**Key Component Types:**

| Class | Purpose | Defined In |
|-------|---------|------------|
| `cObject` | Base class for most library classes; provides names and introspection. | [include/omnetpp/cobject.h]() |
| `cComponent` | Base for modules and channels; provides parameters and signals. | [include/omnetpp/ccomponent.h]() |
| `cModule` | Active component; manages submodules and gates. | [include/omnetpp/cmodule.h]() |
| `cChannel` | Passive component; handles propagation delay and data rate. | [include/omnetpp/cchannel.h]() |
| `cMessage` | Object used to represent events and packets. | [include/omnetpp/cmessage.h]() |

**Sources:** [src/sim/ccomponent.cc:74-92](), [src/sim/cmodule.cc:54-59]()

---

## Simulation Lifecycle

The simulation lifecycle is managed through several stages, ensuring proper resource allocation and result recording [src/sim/csimulation.cc:123-124]().

| Phase | Key Methods | Purpose |
|-------|-------------|---------|
| Network Setup | `setupNetwork()` | Builds the component tree from NED [src/sim/csimulation.cc:138](). |
| Initialization | `initialize()` | User-defined setup for components [src/sim/ccomponent.cc:149-153](). |
| Execution | `simulationEvent()` | The main loop consuming events from the FES [src/envir/envirbase.cc:204-204](). |
| Finalization | `finish()` | Logic for recording final statistics [src/sim/ccomponent.cc:155-159](). |
| Cleanup | `deleteNetwork()` | Tears down the module hierarchy [src/sim/csimulation.cc:138](). |

**Sources:** [src/sim/csimulation.cc:116-146](), [src/sim/ccomponent.cc:149-159](), [src/envir/envirbase.cc:204-212]()

---

