<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 1 OMNeT++ Overview · fetched 2026-11-22 -->

# OMNeT++ Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/README.md](.github/README.md)
- [.gitignore](.gitignore)
- [README](README)
- [Version](Version)
- [doc/.gitignore](doc/.gitignore)
- [doc/src/Makefile](doc/src/Makefile)
- [doc/src/_extensions/omnetpp/sphinx/__init__.py](doc/src/_extensions/omnetpp/sphinx/__init__.py)
- [doc/src/_extensions/omnetpp/sphinx/audio.py](doc/src/_extensions/omnetpp/sphinx/audio.py)
- [doc/src/_extensions/omnetpp/sphinx/builders.py](doc/src/_extensions/omnetpp/sphinx/builders.py)
- [doc/src/_extensions/omnetpp/sphinx/highlighters.py](doc/src/_extensions/omnetpp/sphinx/highlighters.py)
- [doc/src/_extensions/omnetpp/sphinx/preprocessor.py](doc/src/_extensions/omnetpp/sphinx/preprocessor.py)
- [doc/src/_extensions/omnetpp/sphinx/video.py](doc/src/_extensions/omnetpp/sphinx/video.py)
- [doc/src/_static/omnetpp.css](doc/src/_static/omnetpp.css)
- [doc/src/conf.py](doc/src/conf.py)
- [doc/src/manual/ChangeLog](doc/src/manual/ChangeLog)
- [doc/src/manual/appendix-config-options.tex](doc/src/manual/appendix-config-options.tex)
- [doc/src/manual/appendix-eventlog-file-format.tex](doc/src/manual/appendix-eventlog-file-format.tex)
- [doc/src/manual/appendix-msg-grammar.tex](doc/src/manual/appendix-msg-grammar.tex)
- [doc/src/manual/appendix-msg-properties.tex](doc/src/manual/appendix-msg-properties.tex)
- [doc/src/manual/appendix-ned-dtd.tex](doc/src/manual/appendix-ned-dtd.tex)
- [doc/src/manual/appendix-ned-functions.tex](doc/src/manual/appendix-ned-functions.tex)
- [doc/src/manual/appendix-ned-grammar.tex](doc/src/manual/appendix-ned-grammar.tex)
- [doc/src/manual/appendix-ned-ref.tex](doc/src/manual/appendix-ned-ref.tex)
- [doc/src/manual/appendix-result-file-formats.tex](doc/src/manual/appendix-result-file-formats.tex)
- [doc/src/manual/ch-ana-sim.tex](doc/src/manual/ch-ana-sim.tex)
- [doc/src/manual/ch-build-sim-progs.tex](doc/src/manual/ch-build-sim-progs.tex)
- [doc/src/manual/ch-config-sim.tex](doc/src/manual/ch-config-sim.tex)
- [doc/src/manual/ch-embedding.tex](doc/src/manual/ch-embedding.tex)
- [doc/src/manual/ch-message-definitions.tex](doc/src/manual/ch-message-definitions.tex)
- [doc/src/manual/ch-messages.tex](doc/src/manual/ch-messages.tex)
- [doc/src/manual/ch-ned-lang.tex](doc/src/manual/ch-ned-lang.tex)
- [doc/src/manual/ch-overview.tex](doc/src/manual/ch-overview.tex)
- [doc/src/manual/ch-plugin-exts.tex](doc/src/manual/ch-plugin-exts.tex)
- [doc/src/manual/ch-run-sim.tex](doc/src/manual/ch-run-sim.tex)
- [doc/src/manual/ch-sim-lib.tex](doc/src/manual/ch-sim-lib.tex)
- [doc/src/manual/ch-simple-modules.tex](doc/src/manual/ch-simple-modules.tex)
- [doc/src/manual/ch-testing.tex](doc/src/manual/ch-testing.tex)
- [doc/src/manual/figures/ana-barplot.svg](doc/src/manual/figures/ana-barplot.svg)
- [doc/src/manual/tools/processnedfuncs.pl](doc/src/manual/tools/processnedfuncs.pl)
- [doc/src/manual/tools/run](doc/src/manual/tools/run)
- [doc/src/manual/tools/stripeventlog.pl](doc/src/manual/tools/stripeventlog.pl)
- [doc/src/prolog.rst](doc/src/prolog.rst)
- [include/omnetpp/ChangeLog](include/omnetpp/ChangeLog)
- [include/omnetpp/simkerneldefs.h](include/omnetpp/simkerneldefs.h)
- [python/omnetpp/test.py](python/omnetpp/test.py)
- [src/cmdenv/ChangeLog](src/cmdenv/ChangeLog)
- [src/common/ChangeLog](src/common/ChangeLog)
- [src/envir/ChangeLog](src/envir/ChangeLog)
- [src/nedxml/ChangeLog](src/nedxml/ChangeLog)
- [src/qtenv/ChangeLog](src/qtenv/ChangeLog)
- [src/scave/ChangeLog](src/scave/ChangeLog)
- [src/sim/ChangeLog](src/sim/ChangeLog)
- [src/sim/netbuilder/ChangeLog](src/sim/netbuilder/ChangeLog)
- [src/utils/ChangeLog](src/utils/ChangeLog)
- [test/ChangeLog](test/ChangeLog)
- [ui/ChangeLog](ui/ChangeLog)
- [ui/org.omnetpp.cdt/META-INF/MANIFEST.MF](ui/org.omnetpp.cdt/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.common.core/META-INF/MANIFEST.MF](ui/org.omnetpp.common.core/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.common/META-INF/MANIFEST.MF](ui/org.omnetpp.common/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.doc/.gitignore](ui/org.omnetpp.doc/.gitignore)
- [ui/org.omnetpp.doc/META-INF/MANIFEST.MF](ui/org.omnetpp.doc/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.doc/content/toc.xml](ui/org.omnetpp.doc/content/toc.xml)
- [ui/org.omnetpp.doc/plugin.xml](ui/org.omnetpp.doc/plugin.xml)
- [ui/org.omnetpp.eventlogtable/META-INF/MANIFEST.MF](ui/org.omnetpp.eventlogtable/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.figures/META-INF/MANIFEST.MF](ui/org.omnetpp.figures/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ide.nativelibs/META-INF/MANIFEST.MF](ui/org.omnetpp.ide.nativelibs/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.inifile.editor/META-INF/MANIFEST.MF](ui/org.omnetpp.inifile.editor/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.launch/META-INF/MANIFEST.MF](ui/org.omnetpp.launch/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.main.omnetpp/META-INF/MANIFEST.MF](ui/org.omnetpp.main.omnetpp/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.main/META-INF/MANIFEST.MF](ui/org.omnetpp.main/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.msg.editor/META-INF/MANIFEST.MF](ui/org.omnetpp.msg.editor/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.core/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.core/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.editor/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.editor/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.model/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.model/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.neddoc/META-INF/MANIFEST.MF](ui/org.omnetpp.neddoc/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave.builder/META-INF/MANIFEST.MF](ui/org.omnetpp.scave.builder/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave.model/META-INF/MANIFEST.MF](ui/org.omnetpp.scave.model/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave/META-INF/MANIFEST.MF](ui/org.omnetpp.scave/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.sequencechart/META-INF/MANIFEST.MF](ui/org.omnetpp.sequencechart/META-INF/MANIFEST.MF)

</details>



## Purpose and Scope

This page provides a high-level introduction to the OMNeT++ discrete event simulation framework. It covers the framework's architecture, major components, and design philosophy. OMNeT++ is primarily used for building network simulations, but its generic component model makes it suitable for queueing networks and other complex discrete event systems.

For detailed information about specific subsystems, see:

*   **Installation and setup**: [Getting Started and Installation](#1.1)
*   **Learning resources**: [Sample Simulations and Tutorials](#1.2)
*   **Core simulation mechanics**: [Core Simulation Framework](#2)
*   **NED and MSG domain-specific languages**: [NED and MSG Languages](#5)
*   **Result collection and analysis**: [Result Analysis and Visualization](#6)
*   **Building simulation models**: [Build System and Environment Setup](#3)

**Sources:** [include/omnetpp/simkerneldefs.h:25-32](), [Version:1-1]()

## What is OMNeT++

OMNeT++ is a C++-based discrete event simulation (DES) framework. In a discrete event system, state changes (events) happen at discrete instances in time. Between events, the system state remains constant [doc/src/manual/ch-simple-modules.tex:26-34]().

The framework provides:
- A **simulation kernel** (simkernel) for event scheduling, component management, and message delivery [doc/src/manual/ch-simple-modules.tex:70-72]().
- **Domain-specific languages**: **NED** (Network Description) for defining model topology and **MSG** (Message Definition) for message/packet structures [doc/src/manual/ch-ned-lang.tex:1-3](), [doc/src/manual/ch-message-definitions.tex:1-3]().
- **Execution Environments**: **Qtenv** (Qt-based graphical interface) for debugging/animation and **Cmdenv** (command-line) for high-performance batch runs [doc/src/manual/ch-run-sim.tex:1-3]().
- **Result Analysis**: A combination of C++ recording backends and a Python-based analysis API for processing simulation outputs [doc/src/manual/ch-ana-sim.tex:1-3]().
- **IDE**: An Eclipse-based environment with specialized editors for NED, MSG, and INI configuration files [ui/ChangeLog:30-64]().

**Sources:** [doc/src/manual/ch-simple-modules.tex:26-34](), [doc/src/manual/ch-ned-lang.tex:1-3](), [doc/src/manual/ch-message-definitions.tex:1-3](), [doc/src/manual/ch-run-sim.tex:1-3](), [doc/src/manual/ch-ana-sim.tex:1-3](), [ui/ChangeLog:30-64]()

## Core Architecture

OMNeT++ follows a layered architecture where models are defined through a mix of NED, MSG, and C++ code, which are then compiled into a simulation executable.

### Natural Language to Code Entity Space: Architecture Map

```mermaid
graph TB
    subgraph "Model Definition (NED/MSG/C++)"
        NED["NED Files (.ned)<br/>(NedResourceCache)"]
        MSG["MSG Files (.msg)<br/>(opp_msgc)"]
        CPP["C++ Implementation<br/>(cSimpleModule)"]
    end
    
    subgraph "Build & Generation (opp_msgc/opp_makemake)"
        MSGC["opp_msgc<br/>(MsgCodeGenerator)"]
        MK["opp_makemake<br/>(Makefile.inc)"]
    end
    
    subgraph "Execution (Sim Kernel & Envir)"
        KERNEL["Simulation Kernel<br/>(cSimulation)"]
        FES["Future Event Set<br/>(cFutureEventSet)"]
        ENV["Environment Interface<br/>(cEnvir)"]
    end
    
    subgraph "User Interfaces (Qtenv/Cmdenv)"
        QT["Qtenv<br/>(MainWindow)"]
        CMD["Cmdenv<br/>(Cmdenv::doRun)"]
    end

    NED --> KERNEL
    MSG --> MSGC
    MSGC --> CPP
    CPP --> KERNEL
    KERNEL <--> ENV
    ENV --> QT
    ENV --> CMD
```
**Sources:** [src/nedxml/ChangeLog:156-161](), [src/nedxml/ChangeLog:18-22](), [src/utils/ChangeLog:29-31](), [src/qtenv/ChangeLog:194-206](), [src/cmdenv/ChangeLog:1-10]()

## Major Components

### Simulation Kernel
The kernel manages the simulation lifecycle and the hierarchy of components. Most library classes derive from `cObject` for basic services like name storage and metadata [doc/src/manual/ch-sim-lib.tex:55-59]().

| Class | Purpose |
|-------|---------|
| `cSimulation` | The central object that owns the network and the Future Event Set (FES) [doc/src/manual/ch-simple-modules.tex:70-72](). |
| `cModule` | Base class for hierarchical components; simple modules contain C++ logic, compound modules contain submodules [doc/src/manual/ch-simple-modules.tex:6-11](). |
| `cMessage` | Represents events. It is sent between modules and scheduled in the FES [doc/src/manual/ch-simple-modules.tex:120-125](). |
| `SimTime` | A 64-bit integer based decimal fixed-point representation for simulation time [doc/src/manual/ch-simple-modules.tex:154-156](). |
| `cIRngManager` | Pluggable Random Number Generator manager mechanism [include/omnetpp/ChangeLog:31-34](). |

**Sources:** [doc/src/manual/ch-simple-modules.tex:6-11](), [doc/src/manual/ch-simple-modules.tex:70-72](), [doc/src/manual/ch-simple-modules.tex:120-125](), [doc/src/manual/ch-simple-modules.tex:154-156](), [doc/src/manual/ch-sim-lib.tex:55-59](), [include/omnetpp/ChangeLog:31-34]()

### Component Model and NED
OMNeT++ models are hierarchical. The **Network Description (NED)** language is used to declare:
- **Modules**: Types and their parameters/gates [doc/src/manual/ch-ned-lang.tex:1-3]().
- **Channels**: Links between gates (e.g., `cDatarateChannel`, `cDelayChannel`) that define delay, loss, and datarate [src/nedxml/ChangeLog:13-14]().
- **Submodules**: Instances of other modules inside a compound module.

### Natural Language to Code Entity Space: Component Lifecycle

```mermaid
graph LR
    subgraph "Component Setup"
        BUILD["cNedNetworkBuilder<br/>(instantiates NED)"]
        INIT["cComponent::initialize()<br/>(multi-stage)"]
    end
    
    subgraph "Runtime Execution"
        EV_LOOP["cSimulation::takeNextEvent()"]
        HANDLE["cSimpleModule::handleMessage()"]
        REFRESH["cModule::refreshDisplay()"]
    end
    
    subgraph "Teardown"
        FINISH["cComponent::finish()"]
        CLEAN["cSimulation::deleteNetwork()"]
    end

    BUILD --> INIT
    INIT --> EV_LOOP
    EV_LOOP --> HANDLE
    HANDLE -.-> REFRESH
    HANDLE --> EV_LOOP
    EV_LOOP --> FINISH
    FINISH --> CLEAN
```
**Sources:** [doc/src/manual/ch-simple-modules.tex:76-87](), [src/sim/ChangeLog:176-180](), [src/sim/ChangeLog:182-183](), [src/qtenv/ChangeLog:112-118](), [src/envir/ChangeLog:163-165]()

### User Interfaces
The kernel is decoupled from the UI via the `cEnvir` interface.
- **Qtenv**: Provides a rich graphical environment for inspecting objects, viewing logs, and visualizing the simulation on a 2D `cCanvas` or 3D `cOsgCanvas`. It features a **Generic Object Inspector** with "Children" and "Details" modes [src/qtenv/ChangeLog:40-52](), [include/omnetpp/ChangeLog:199-205]().
- **Cmdenv**: Optimized for batch execution, supporting parallel simulation (parsim) and fingerprint-based regression testing [src/cmdenv/ChangeLog:1-10](), [src/utils/ChangeLog:5-12]().

**Sources:** [src/qtenv/ChangeLog:1-30](), [src/envir/ChangeLog:91-104](), [src/cmdenv/ChangeLog:1-10](), [src/utils/ChangeLog:5-12]()

### Result Recording and Analysis
Simulation results are collected using a signal-based mechanism.
- **Signals & Statistics**: Modules `emit()` signals. The `@statistic` property in NED defines how these signals are recorded into result filters and recorders [src/sim/ChangeLog:117-124](), [include/omnetpp/ChangeLog:118-120]().
- **Storage**: Data is written to `.vec` (vector) and `.sca` (scalar) files, supporting both text and SQLite formats [src/envir/ChangeLog:98-104]().
- **Analysis**: The **Scave** toolset allows users to process these files. It includes an Eclipse-based editor and a Python API (`omnetpp.scave`) for high-level data manipulation [ui/ChangeLog:177-183](), [src/scave/ChangeLog:125-127]().

**Sources:** [src/sim/ChangeLog:14-23](), [src/envir/ChangeLog:5-8](), [ui/ChangeLog:85-93](), [src/scave/ChangeLog:125-127]()

## Key Design Principles

1.  **Modular Structure**: Behavior is implemented in C++ simple modules, while topology is defined in NED [doc/src/manual/ch-simple-modules.tex:6-11]().
2.  **Simulation Time Integrity**: Uses fixed-point `SimTime` to prevent rounding errors common with floating-point types [doc/src/manual/ch-simple-modules.tex:154-156]().
3.  **Extensibility**: Users can plug in custom RNG managers (`cIRngManager`), configuration providers, or event schedulers [include/omnetpp/ChangeLog:31-34](), [src/envir/ChangeLog:183-185]().
4.  **Introspection**: Every object supports metadata via `cClassDescriptor`, enabling runtime inspection in Qtenv [include/omnetpp/ChangeLog:69-72]().

**Sources:** [doc/src/manual/ch-simple-modules.tex:6-11](), [doc/src/manual/ch-simple-modules.tex:154-156](), [include/omnetpp/ChangeLog:31-34](), [include/omnetpp/ChangeLog:69-72](), [src/envir/ChangeLog:183-185]()

## Next Steps

For detailed information, please refer to the following child pages:
*   [Getting Started and Installation](#1.1) — Platform-specific setup (Linux, macOS, Windows, NixOS) and environment configuration using `setenv` and `install.sh` [src/utils/ChangeLog:16-18]().
*   [Sample Simulations and Tutorials](#1.2) — Learning from the bundled examples like TicToc, Aloha, FIFO, and OSG demos [.gitignore:82-126]().

**Sources:** [src/utils/ChangeLog:16-18](), [.gitignore:82-126]()

---

